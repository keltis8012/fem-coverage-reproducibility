"""W6-lite: α 网格 × 两类 QoI（max / integral）+ ℓ/m_eff 估计。

回答三个问题:
  Q1 场层边际校准是否成立(iid)?          -> marginal 应 ≈ 1-α
  Q2 同时覆盖 / QoI 传导是否随 α 收紧而恢复? -> 给出 (m_eff, coverage) 的 α 曲线
  Q3 max 型与 integral 型的差距有多大?     -> margin = m_eff/κ

协议: fit 40k / cal 20k / test 10k（cal 20k 是为支持 α=1e-4，需 ≥1/α 个校准点）
模型: 单次训练, 之后只在 cal/test 上重算分位数（多 α 不重训, 成本几乎为零）
"""
import argparse
import json
import os
import sys

import numpy as np
import torch
import torch.nn as nn

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import data as D  # noqa: E402

ALPHAS = [0.08, 0.06, 0.05, 0.01, 1e-3, 5e-4, 1e-4]
ALPHA_Q = 0.10


class MLP(nn.Module):
    def __init__(self, n_out, hidden=256, p_drop=0.1):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(784, hidden), nn.ReLU(), nn.Dropout(p_drop),
            nn.Linear(hidden, hidden), nn.ReLU(), nn.Dropout(p_drop),
            nn.Linear(hidden, n_out))

    def forward(self, x):
        return self.net(x)


def cp_q(scores, alpha):
    s = np.sort(np.asarray(scores).ravel())
    n = len(s)
    k = int(np.ceil((n + 1) * (1 - alpha)))
    return float("inf") if k > n else float(s[k - 1])


@torch.no_grad()
def predict(model, X, bs, dev):
    model.eval()
    out = [model(torch.from_numpy(X[i:i + bs]).to(dev)).cpu().numpy()
           for i in range(0, len(X), bs)]
    return np.concatenate(out)


def corr_len(field2d, thresh=1 / np.e):
    """2D 自相关降到 1/e 的半径（像素）。field2d: (n, g, g) 已中心化。"""
    f = field2d - field2d.mean(axis=(1, 2), keepdims=True)
    sd = f.std(axis=(1, 2), keepdims=True) + 1e-12
    f = f / sd
    F = np.fft.rfft2(f, axes=(1, 2))
    ac = np.fft.irfft2(F * np.conj(F), s=f.shape[1:], axes=(1, 2)).real
    ac = np.fft.fftshift(ac, axes=(1, 2))
    c = f.shape[1] // 2
    ac = ac / (ac[:, c, c][:, None, None] + 1e-12)
    g = np.arange(f.shape[1]) - c
    Y, X = np.meshgrid(g, g, indexing="ij")
    rad = np.sqrt(X ** 2 + Y ** 2).astype(int).ravel()
    out = []
    for i in range(len(ac)):
        v = ac[i].ravel()
        prof = np.bincount(rad, weights=v)[: c + 1]
        cnt = np.bincount(rad)[: c + 1]
        prof = prof / np.maximum(cnt, 1)
        idx = np.where(prof < thresh)[0]
        out.append(float(idx[0]) if len(idx) else float(c))
    return np.array(out)


def stats_row(dataset, ftype, fname, alpha, kappa_type, mu, Y, mu_cal, Y_cal, qoi_mask):
    """单 (dataset, functional, alpha) 的完整一行。

    mu / Y: (N, m) 归一化空间。场层区间 = mu ± q(α)，q 由 cal 上 |y−mu| 的分位数给出；
    QoI 直接 CP = 对 QoI 残差单独做 conformal（α_Q）。
    """
    n, mflat = mu.shape
    Y = Y.reshape(n, -1)

    # ---- 场层：split conformal（α） ----
    q = cp_q(np.abs(Y_cal - mu_cal), alpha)
    lo, hi = mu - q, mu + q
    inside = (Y >= lo) & (Y <= hi)

    row = dict(dataset=dataset, functional_type=ftype, functional_name=fname,
               alpha_field=alpha, alpha_Q=ALPHA_Q, method="split_cp",
               kappa_type=kappa_type, m_eff_grid=mflat, m_eff=np.nan,
               f_form="", monotone_ok="", kappa_hat="", kappa_ci_lo="", kappa_ci_hi="",
               kappa_extrapolated="", kappa_ub_analytic=np.nan, kappa_ratio="",
               calib_stage="recalibrated",
               marginal_cov_after_calib=float(inside.mean()),
               meff_over_kappa="", split_scheme="heldout_alpha",
               pp_mae="", pp_worst="", rel_err_rms="",
               n_heldout=int(n), seed=0,
               q_halfwidth=q,
               cov_simultaneous_allpix=float(inside.all(1).mean()),
               cov_sample_mean=float(inside.mean(1).mean()),
               width_field=float((hi - lo).mean()))

    # ---- QoI 通道 ----
    if qoi_mask is not None:
        lo_q, hi_q, y_q = lo[:, qoi_mask], hi[:, qoi_mask], Y[:, qoi_mask]
        cal_q, mu_cal_q = Y_cal[:, qoi_mask], mu_cal[:, qoi_mask]
    else:
        lo_q, hi_q, y_q = lo, hi, Y
        cal_q, mu_cal_q = Y_cal, mu_cal

    # ---- 传播 ----
    if ftype == "max":
        y_l, lo_l, hi_l = y_q.max(1), lo_q.max(1), hi_q.max(1)
    else:                                   # integral = 空间均值（线性, 区间算术精确）
        y_l, lo_l, hi_l = y_q.mean(1), lo_q.mean(1), hi_q.mean(1)
    row["cov_qoi_propagated"] = float(((y_l >= lo_l) & (y_l <= hi_l)).mean())
    row["width_qoi"] = float((hi_l - lo_l).mean())

    # ---- 直接 CP（α_Q, 同一 cal 集, 同一模型）：对 QoI 残差单独校准 ----
    qoi_cal = cal_q.max(1) if ftype == "max" else cal_q.mean(1)
    qoi_pred_cal = mu_cal_q.max(1) if ftype == "max" else mu_cal_q.mean(1)
    q_q = cp_q(np.abs(qoi_cal - qoi_pred_cal), ALPHA_Q)
    mu_q_te = mu[:, qoi_mask] if qoi_mask is not None else mu
    center = mu_q_te.max(1) if ftype == "max" else mu_q_te.mean(1)
    row["cov_qoi_direct"] = float((np.abs(y_l - center) <= q_q).mean())
    row["q_qoi_direct"] = q_q
    if ftype == "integral":
        row["rel_err_rms"] = float(np.sqrt(((qoi_cal - qoi_pred_cal) ** 2).mean()) /
                                   (abs(qoi_cal).mean() + 1e-12))
    row["gap_pp"] = float(100 * (row["cov_qoi_direct"] - row["cov_qoi_propagated"]))
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n-cal", type=int, default=20000)
    ap.add_argument("--epochs", type=int, default=10)
    ap.add_argument("--batch", type=int, default=128)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--datasets", default="disp,psi")
    a = ap.parse_args()

    torch.manual_seed(a.seed); np.random.seed(a.seed)
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    rows, meta = [], {}

    for ds in a.datasets.split(","):
        if ds == "disp":
            Xtr, Xte, Ytr, Yte = D.load_disp(1)
            qoi_mask = np.zeros(Ytr.shape[1] * Ytr.shape[2], bool)
            qoi_mask[Ytr.shape[2]:] = True
            name, fname_i = "mechmnist_dispY", "mean(u_y)"
        else:
            Xtr, Xte = D.load_images()
            Ytr, Yte = D.load_psi()
            qoi_mask, name, fname_i = None, "mechmnist_psi", "mean(psi)"

        rng = np.random.RandomState(a.seed)
        idx = rng.permutation(len(Xtr))
        cal_idx = idx[:a.n_cal]
        fit_idx = idx[a.n_cal:]
        m = int(np.prod(Ytr.shape[1:]))

        xm, xs = float(Xtr.mean()), float(Xtr.std() + 1e-8)
        ym, ys = float(Ytr.mean()), float(Ytr.std() + 1e-8)
        Xtr_n = ((Xtr - xm) / xs).astype(np.float32)
        Xte_n = ((Xte - xm) / xs).astype(np.float32)
        Ytr_n = ((Ytr - ym) / ys).astype(np.float32).reshape(len(Ytr), -1)
        Yte_n = ((Yte - ym) / ys).astype(np.float32).reshape(len(Yte), -1)

        dsx = torch.utils.data.TensorDataset(torch.from_numpy(Xtr_n[fit_idx]),
                                             torch.from_numpy(Ytr_n[fit_idx]))
        dl = torch.utils.data.DataLoader(dsx, batch_size=a.batch, shuffle=True)
        model = MLP(m).to(dev)
        opt = torch.optim.Adam(model.parameters(), lr=1e-3)
        lossf = nn.MSELoss()
        for ep in range(a.epochs):
            model.train(); tot = 0.0
            for xb, yb in dl:
                xb, yb = xb.to(dev), yb.to(dev)
                opt.zero_grad(set_to_none=True)
                lossf(model(xb), yb).backward(); opt.step()
            print(f"[{name}] ep{ep+1}/{a.epochs} done", flush=True)
        peak = torch.cuda.max_memory_allocated() / 1e9 if dev.type == "cuda" else 0.0

        mu_cal = predict(model, Xtr_n[cal_idx], 512, dev).astype(np.float64)
        mu_te = predict(model, Xte_n, 512, dev).astype(np.float64)

        # --- ℓ 与 m_eff（仅场量可估） ---
        if ds == "disp":
            g = 28
            fld = Yte[:, 1, :].reshape(-1, g, g)[:200].astype(np.float64)
            ell = corr_len(fld)
            ell_med = float(np.median(ell))
            m_sites = g * g
            m_eff = m_sites / max(ell_med ** 2, 1e-9)
            meta[name] = dict(ell_median_px=ell_med,
                              ell_q25=float(np.percentile(ell, 25)),
                              ell_q75=float(np.percentile(ell, 75)),
                              m_sites_per_channel=m_sites, m_eff=m_eff,
                              peak_gpu_GB=peak, n_fit=len(fit_idx), n_cal=len(cal_idx))
        else:
            meta[name] = dict(peak_gpu_GB=peak, n_fit=len(fit_idx), n_cal=len(cal_idx),
                              note="加载步轴 13, 不用空间 ℓ")

        # --- α 网格 × 两类 QoI ---
        for alpha in ALPHAS:
            for ftype, fname in [("max", "max"), ("integral", fname_i)]:
                r = stats_row(name, ftype, fname, alpha,
                              "union_bound_max" if ftype == "max" else "variance_integral",
                              mu_te, Yte_n, mu_cal, Ytr_n[cal_idx], qoi_mask)
                r["qoi_mask_n"] = int(qoi_mask.sum()) if qoi_mask is not None else m
                if ftype == "max":
                    r["kappa_ub_analytic"] = ALPHA_Q / alpha
                    if ds == "disp":
                        r["m_eff"] = meta[name]["m_eff"]
                        r["meff_over_kappa"] = meta[name]["m_eff"] / (ALPHA_Q / alpha)
                        r["alpha_needed"] = ALPHA_Q / max(meta[name]["m_eff"], 1e-9)
                rows.append(r)
                print(f"[{name}] a={alpha:g} {ftype:8s} marg={r['marginal_cov_after_calib']:.4f} "
                      f"simul={r['cov_simultaneous_allpix']:.4f} qoi={r['cov_qoi_propagated']:.4f} "
                      f"direct={r['cov_qoi_direct']:.4f}", flush=True)

    out_csv = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "w6_smoke.csv")
    import csv
    keys = list(rows[0].keys())
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        for r in rows:
            w.writerow(r)
    out_meta = out_csv.replace(".csv", "_meta.json")
    with open(out_meta, "w", encoding="utf-8") as f:
        json.dump(dict(meta=meta, alphas=ALPHAS, alpha_q=ALPHA_Q,
                       n_cal=a.n_cal, epochs=a.epochs, seed=a.seed), f,
                  ensure_ascii=False, indent=2)
    print(f"[done] {out_csv}\n       {out_meta}", flush=True)


if __name__ == "__main__":
    main()
