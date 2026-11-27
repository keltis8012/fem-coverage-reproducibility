"""W1 冒烟测试: 点预测 MLP / MC Dropout / Split CP。

按 team-lead 规格:
  输出 = psi 的 13 维（默认, 最便宜）; 也可切换 --data disp 跑空间场
  α_field = 0.05 (场层 95%), α_Q = 0.10 (QoI 90%)  —— 必须 α_Q > α_field
  10 epoch, batch 128, 单种子, 日志落盘

核心产出: "场层覆盖 vs QoI 覆盖"的第一组数字。
QoI 定义: 沿场轴取 max（psi: 13 个加载步的最大值; disp: dispY 全场最大竖向位移）。
传导方式: 把逐点区间 [lo_j, hi_j] 用区间算术传播到 max -> [max_j lo_j, max_j hi_j]。
"""
import argparse
import json
import os
import sys
import time

import numpy as np
import torch
import torch.nn as nn

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import data as D  # noqa: E402


class MLP(nn.Module):
    def __init__(self, n_out, hidden=256, p_drop=0.1):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(784, hidden), nn.ReLU(), nn.Dropout(p_drop),
            nn.Linear(hidden, hidden), nn.ReLU(), nn.Dropout(p_drop),
            nn.Linear(hidden, n_out),
        )

    def forward(self, x):
        return self.net(x)


def cp_quantile(scores, alpha):
    """split conformal 有限样本修正分位数"""
    s = np.sort(np.asarray(scores).ravel())
    n = len(s)
    k = int(np.ceil((n + 1) * (1 - alpha)))
    if k > n:
        return float("inf")
    return float(s[k - 1])


def field_and_qoi(lo, hi, y, qoi_mask=None):
    """返回场层边际覆盖、QoI(传播)覆盖、平均宽度。

    lo/hi/y: (N, m)。qoi_mask: 对 disp 只取 dispY 通道; 缺省全部列。
    QoI = max over columns; 传播区间 = [max lo, max hi]。
    """
    lo, hi, y = lo.reshape(len(y), -1), hi.reshape(len(y), -1), y.reshape(len(y), -1)
    if qoi_mask is not None:
        lo_q, hi_q, y_q = lo[:, qoi_mask], hi[:, qoi_mask], y[:, qoi_mask]
    else:
        lo_q, hi_q, y_q = lo, hi, y
    cov_field = float(((y >= lo) & (y <= hi)).mean())
    width_field = float((hi - lo).mean())
    lo_max, hi_max, y_max = lo_q.max(1), hi_q.max(1), y_q.max(1)
    cov_qoi = float(((y_max >= lo_max) & (y_max <= hi_max)).mean())
    width_qoi = float((hi_max - lo_max).mean())
    return dict(cov_field=cov_field, cov_qoi_prop=cov_qoi,
                width_field=width_field, width_qoi=width_qoi)


@torch.no_grad()
def predict_point(model, X, bs, dev):
    model.eval()
    out = []
    for i in range(0, len(X), bs):
        out.append(model(torch.from_numpy(X[i:i + bs]).to(dev)).cpu().numpy())
    return np.concatenate(out)


@torch.no_grad()
def predict_mc(model, X, bs, dev, T):
    model.train()                     # dropout 保持开启
    acc = sq = None
    for _ in range(T):
        parts = []
        for i in range(0, len(X), bs):
            parts.append(model(torch.from_numpy(X[i:i + bs]).to(dev)).cpu().numpy())
        o = np.concatenate(parts).astype(np.float64)
        acc = o.copy() if acc is None else acc + o
        sq = o * o if sq is None else sq + o * o
    mu = acc / T
    var = np.maximum(sq / T - mu * mu, 0.0)
    model.eval()
    return mu.astype(np.float32), np.sqrt(var).astype(np.float32)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", choices=["psi", "disp"], default="psi")
    ap.add_argument("--downsample", type=int, default=1, help="disp 用: 1 或 2")
    ap.add_argument("--epochs", type=int, default=10)
    ap.add_argument("--batch", type=int, default=128)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--alpha-field", type=float, default=0.05)
    ap.add_argument("--alpha-q", type=float, default=0.10)
    ap.add_argument("--mc-T", type=int, default=20)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    assert a.alpha_q > a.alpha_field, "必须 α_Q > α_field, 否则 κ_UB=α_Q/α ≤ 1 退化"

    torch.manual_seed(a.seed); np.random.seed(a.seed)
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    # ---------- 数据 ----------
    t0 = time.time()
    Xtr, Xte = D.load_images()
    if a.data == "psi":
        Ytr, Yte = D.load_psi()
        qoi_mask, tag = None, "psi13"
    else:
        Xtr, Xte, Ytr, Yte = D.load_disp(a.downsample)
        qoi_mask = np.zeros(Ytr.shape[1] * Ytr.shape[2], bool)
        qoi_mask[Ytr.shape[2]:] = True        # 只用 dispY 通道
        tag = f"disp_m{Ytr.shape[1]*Ytr.shape[2]}"
    fit_i, val_i, cal_i = D.split_indices(len(Xtr), seed=a.seed)
    m = int(np.prod(Ytr.shape[1:]))
    print(f"[data] {tag} Xtr={Xtr.shape} Y={Ytr.shape} m={m} "
          f"fit/val/cal={len(fit_i)}/{len(val_i)}/{len(cal_i)} test={len(Xte)} "
          f"({time.time()-t0:.1f}s)", flush=True)

    xm, xs = float(Xtr.mean()), float(Xtr.std() + 1e-8)
    ym, ys = float(Ytr.mean()), float(Ytr.std() + 1e-8)
    def nx(v): return ((v - xm) / xs).astype(np.float32)
    def ny(v): return ((v - ym) / ys).astype(np.float32)
    Xtr_n, Xte_n = nx(Xtr), nx(Xte)
    Ytr_n, Yte_n = ny(Ytr), ny(Yte)

    Ytr_f = Ytr_n.reshape(len(Ytr_n), -1)
    Yte_f = Yte_n.reshape(len(Yte_n), -1)

    ds = torch.utils.data.TensorDataset(torch.from_numpy(Xtr_n[fit_i]),
                                        torch.from_numpy(Ytr_f[fit_i]))
    loader = torch.utils.data.DataLoader(ds, batch_size=a.batch, shuffle=True)

    model = MLP(m).to(dev)
    npar = sum(p.numel() for p in model.parameters())
    opt = torch.optim.Adam(model.parameters(), lr=a.lr)
    lossf = nn.MSELoss()

    # ---------- 训练 ----------
    times = []
    for ep in range(a.epochs):
        t1 = time.time()
        model.train(); tot = 0.0
        for xb, yb in loader:
            xb, yb = xb.to(dev, non_blocking=True), yb.to(dev, non_blocking=True)
            opt.zero_grad(set_to_none=True)
            loss = lossf(model(xb), yb)
            loss.backward(); opt.step()
            tot += loss.item() * len(xb)
        times.append(time.time() - t1)
        print(f"[train] ep{ep+1}/{a.epochs} mse={tot/len(fit_i):.4e} {times[-1]:.2f}s", flush=True)
    peak = torch.cuda.max_memory_allocated() / 1e9 if dev.type == "cuda" else 0.0

    res = dict(data=tag, m=m, params_M=npar / 1e6, seed=a.seed, epochs=a.epochs,
               batch=a.batch, alpha_field=a.alpha_field, alpha_q=a.alpha_q,
               device=str(dev), torch=torch.__version__,
               epoch_s_mean=float(np.mean(times[1:]) if len(times) > 1 else times[0]),
               train_s=float(sum(times)), peak_gpu_GB=float(peak),
               n_fit=len(fit_i), n_cal=len(cal_i), n_test=len(Xte))

    # ---------- 点预测 + Split CP（场层 α_field） ----------
    t2 = time.time()
    mu_cal = predict_point(model, Xtr_n[cal_i], 512, dev)
    mu_te = predict_point(model, Xte_n, 512, dev)
    res["infer_s"] = time.time() - t2
    res["point_mse_norm"] = float(((mu_te - Yte_f) ** 2).mean())

    q_f = cp_quantile(np.abs(Ytr_f[cal_i] - mu_cal), a.alpha_field)
    lo = mu_te - q_f; hi = mu_te + q_f
    r = field_and_qoi(lo, hi, Yte_f, qoi_mask); r["q"] = q_f
    res["splitcp_field_cal"] = r        # 用 α_field 校准 -> 场层达标, 看 QoI 是否达标
    print(f"[splitcp] q={q_f:.4f} field_cov={r['cov_field']:.4f} "
          f"qoi_prop_cov={r['cov_qoi_prop']:.4f}", flush=True)

    # ---------- 对照: 直接对 QoI 做 conformal（α_Q 参考线, 应 ≈ 1-α_Q） ----------
    lo_q = mu_cal[:, qoi_mask] if qoi_mask is not None else mu_cal
    hi_q = mu_te[:, qoi_mask] if qoi_mask is not None else mu_te
    y_cal_q = (Ytr_f[cal_i][:, qoi_mask] if qoi_mask is not None else Ytr_f[cal_i])
    y_te_q = (Yte_f[:, qoi_mask] if qoi_mask is not None else Yte_f)
    q_q = cp_quantile(np.abs(y_cal_q.max(1) - lo_q.max(1)), a.alpha_q)
    lo_d = hi_q.max(1) - q_q
    hi_d = hi_q.max(1) + q_q
    ymax = y_te_q.max(1)
    res["qoi_direct_cp"] = dict(cov_qoi_direct=float(((ymax >= lo_d) & (ymax <= hi_d)).mean()),
                                q=q_q, alpha_q=a.alpha_q)
    print(f"[qoi-direct] q={q_q:.4f} cov={res['qoi_direct_cp']['cov_qoi_direct']:.4f} "
          f"(target {1-a.alpha_q:.2f})", flush=True)

    # ---------- MC Dropout ----------
    t3 = time.time()
    mu_mc, sd_mc = predict_mc(model, Xte_n, 512, dev, a.mc_T)
    mu_mc_cal, sd_mc_cal = predict_mc(model, Xtr_n[cal_i], 512, dev, a.mc_T)
    res["mc_infer_s"] = time.time() - t3
    # (a) 高斯区间，未校准
    r = field_and_qoi(mu_mc - 1.96 * sd_mc, mu_mc + 1.96 * sd_mc, Yte_f, qoi_mask)
    res["mc_gauss95"] = r
    # (b) 归一化分数 + conformal 校准到 α_field
    sc = np.abs(Ytr_f[cal_i] - mu_mc_cal) / (sd_mc_cal + 1e-6)
    q_mc = cp_quantile(sc, a.alpha_field)
    r = field_and_qoi(mu_mc - q_mc * sd_mc, mu_mc + q_mc * sd_mc, Yte_f, qoi_mask)
    r["q"] = q_mc
    res["mc_plus_cp"] = r
    print(f"[mc] gauss95 field={res['mc_gauss95']['cov_field']:.4f} | "
          f"+cp field={r['cov_field']:.4f} qoi={r['cov_qoi_prop']:.4f}", flush=True)

    # ---------- 记录判别性检查 ----------
    res["coverage_transfer_gap_pp"] = float(
        100 * (res["qoi_direct_cp"]["cov_qoi_direct"] - res["splitcp_field_cal"]["cov_qoi_prop"]))
    res["kappa_ub_alpha_ratio"] = float(a.alpha_q / a.alpha_field)

    out = a.out or os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "results", f"smoke_{tag}.json")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    print(json.dumps(res, ensure_ascii=False, indent=2), flush=True)
    print(f"[done] {os.path.abspath(out)}", flush=True)


if __name__ == "__main__":
    main()
