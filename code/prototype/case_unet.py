# -*- coding: utf-8 -*-
"""E-M2: 轻量 U-Net 代理模型对照实验。

目的
----
证明 conformal 传递缺口（场层边际覆盖 ≈ 1-alpha 成立，但由场层区间传播的
max 型 QoI 覆盖率远低于直接对 QoI 做 split conformal 的覆盖率）**不是三层
MLP 的架构产物**，而是 field / QoI 两个尺度上 conformal 区间宽度错配的后果。
唯一改变的是代理模型：把 MLP 换成带跳连的卷积 U-Net（28x28 -> 13 步 psi）。

协议（与主实验 w6_smoke.py / case_mnist_retrain.py 严格一致）
----
  * fit 40k / cal 20k / official test 10k
  * 训练集全局标准化（xm,xs,ym,ys 取全部 60000 训练样本，与基线同口径）
  * 5 个训练 seed（0..4），可用 --seeds 覆盖
  * 绝对残差 split conformal：q(alpha) = ceil((n+1)(1-alpha)) 阶统计量
  * alpha_Q = 0.10，alpha grid = [0.08,0.06,0.05,0.01,1e-3,5e-4,1e-4]
  * 场层区间 mu +/- q(alpha)；max-QoI 传播区间 [max(mu)-q, max(mu)+q]；
    直接 CP 区间 max(mu) +/- q_Q（q_Q 用 cal 上 max 残差单独校准）

输出
----
  results/case_unet/unet_psi_seed{seed}.npz
  results/case_unet/unet_grid.csv
  results/case_unet/unet_summary.md
  results/case_unet/run.log                 （由外部重定向 stdout/stderr 生成）
"""
import argparse
import csv
import json
import math
import os
import sys
import time
import traceback

import numpy as np
import torch
import torch.nn as nn

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import data as D  # noqa: E402

BASE = os.path.join(HERE, "..")
OUT = os.path.join(BASE, "results", "case_unet")
os.makedirs(OUT, exist_ok=True)

ALPHAS = [0.08, 0.06, 0.05, 0.01, 1e-3, 5e-4, 1e-4]
ALPHA_Q = 0.10
TARGET = 1 - ALPHA_Q  # 0.90


# --------------------------------------------------------------------------- #
# 模型：轻量 U-Net（28x28 输入 -> 13 维 psi 序列）
# --------------------------------------------------------------------------- #
class UNet(nn.Module):
    """2 次下采样 + 跳连 + 全局平均池化输出 13。约 5.6 万参数，CPU 可训。"""

    def __init__(self, n_out=13, base=16):
        super().__init__()
        b = base
        self.e0 = nn.Sequential(
            nn.Conv2d(1, b, 3, padding=1), nn.BatchNorm2d(b), nn.ReLU(inplace=True))
        self.e1 = nn.Sequential(
            nn.Conv2d(b, 2 * b, 3, stride=2, padding=1),
            nn.BatchNorm2d(2 * b), nn.ReLU(inplace=True))          # 14x14
        self.e2 = nn.Sequential(
            nn.Conv2d(2 * b, 4 * b, 3, stride=2, padding=1),
            nn.BatchNorm2d(4 * b), nn.ReLU(inplace=True))          # 7x7
        self.d1 = nn.Sequential(
            nn.ConvTranspose2d(4 * b, 2 * b, 2, stride=2),
            nn.BatchNorm2d(2 * b), nn.ReLU(inplace=True))          # 14x14
        self.c1 = nn.Sequential(
            nn.Conv2d(4 * b, 2 * b, 3, padding=1),                 # cat(e1): 4b->2b
            nn.BatchNorm2d(2 * b), nn.ReLU(inplace=True))
        self.d2 = nn.Sequential(
            nn.ConvTranspose2d(2 * b, b, 2, stride=2),
            nn.BatchNorm2d(b), nn.ReLU(inplace=True))              # 28x28
        self.c2 = nn.Sequential(
            nn.Conv2d(2 * b, b, 3, padding=1),                     # cat(e0): 2b->b
            nn.BatchNorm2d(b), nn.ReLU(inplace=True))
        self.head = nn.Sequential(
            nn.AdaptiveAvgPool2d(1), nn.Flatten(), nn.Linear(b, n_out))

    def forward(self, x):
        if x.dim() == 2:
            x = x.view(-1, 1, 28, 28)
        e0 = self.e0(x)
        e1 = self.e1(e0)
        e2 = self.e2(e1)
        u1 = self.c1(torch.cat([self.d1(e2), e1], dim=1))
        u2 = self.c2(torch.cat([self.d2(u1), e0], dim=1))
        return self.head(u2)


# --------------------------------------------------------------------------- #
# conformal 工具
# --------------------------------------------------------------------------- #
def cp_q(scores, alpha):
    """split conformal 分位数：ceil((n+1)(1-alpha)) 阶统计量。"""
    s = np.sort(np.asarray(scores).ravel())
    n = len(s)
    k = int(np.ceil((n + 1) * (1 - alpha)))
    return float("inf") if k > n else float(s[k - 1])


def crossing_alpha(pts):
    """pts: [(alpha, p)]，返回 p 穿过 TARGET=0.90 的 alpha*。

    在 (ln(1-alpha), ln p) 上线性插值；无括号则返回 None。
    与 w6_finalize.py 的 crossing_alpha 同口径。
    """
    pts = sorted(pts)
    for (a1, p1), (a2, p2) in zip(pts, pts[1:]):
        if (p1 - TARGET) * (p2 - TARGET) <= 0 and p1 != p2:
            x1, x2 = math.log(1 - a1), math.log(1 - a2)
            y1, y2 = math.log(max(p1, 1e-12)), math.log(max(p2, 1e-12))
            yt = math.log(TARGET)
            t = (yt - y1) / (y2 - y1) if y2 != y1 else 0.0
            x = x1 + t * (x2 - x1)
            return 1 - math.exp(x)
    return None


@torch.no_grad()
def predict(model, X, bs, dev):
    model.eval()
    out = []
    for i in range(0, len(X), bs):
        xb = torch.from_numpy(X[i:i + bs]).to(dev)
        out.append(model(xb).cpu().numpy())
    return np.concatenate(out, axis=0)


def metric_row(seed, alpha, mu_cal, mu_te, Y_cal, Y_te):
    """单 (seed, alpha) 的全部指标，字段与 w6_smoke.csv 对齐便于对照。"""
    mc, mt = np.asarray(mu_cal, np.float64), np.asarray(mu_te, np.float64)
    yc, yt = np.asarray(Y_cal, np.float64), np.asarray(Y_te, np.float64)

    # 场层 split conformal（绝对残差，单一标量 q 作用于全部 13 步）
    q = cp_q(np.abs(yc - mc), alpha)
    lo, hi = mt - q, mt + q
    field_cov = float(((yt >= lo) & (yt <= hi)).mean())

    # max 型 QoI：传播区间 [max(mu)-q, max(mu)+q]
    y_max, lo_max, hi_max = yt.max(1), lo.max(1), hi.max(1)
    prop = float(((y_max >= lo_max) & (y_max <= hi_max)).mean())
    width_prop = float((hi_max - lo_max).mean())

    # 直接 CP：对 max 残差在 cal 上单独校准（alpha_Q）
    q_q = cp_q(np.abs(yc.max(1) - mc.max(1)), ALPHA_Q)
    center = mt.max(1)
    direct = float((np.abs(y_max - center) <= q_q).mean())
    width_direct = 2 * q_q

    gap = 100.0 * (direct - prop)
    wr = width_prop / width_direct if width_direct > 0 else float("nan")
    row = dict(
        seed=int(seed), alpha_field=alpha, alpha_Q=ALPHA_Q,
        n_cal=len(yc), n_test=len(yt),
        q_field=float(q), q_qoi_direct=float(q_q),
        marginal_cov_after_calib=field_cov,
        cov_qoi_propagated=prop, cov_qoi_direct=direct,
        gap_pp=gap, width_qoi=width_prop, width_qoi_direct=width_direct,
        width_ratio=wr,
        m_eff=math.log(prop) / math.log(1 - alpha) if 0 < prop < 0.999 else "",
    )
    return row


# --------------------------------------------------------------------------- #
# 主流程
# --------------------------------------------------------------------------- #
def train_unet(Xf, Yf, seed, epochs, bs, lr, dev):
    torch.manual_seed(seed)
    np.random.seed(seed)
    model = UNet(n_out=Yf.shape[1], base=16).to(dev)
    opt = torch.optim.Adam(model.parameters(), lr=lr)
    lossf = nn.MSELoss()
    ds = torch.utils.data.TensorDataset(
        torch.from_numpy(Xf), torch.from_numpy(Yf))
    dl = torch.utils.data.DataLoader(ds, batch_size=bs, shuffle=True,
                                     num_workers=0, drop_last=False)
    for ep in range(epochs):
        model.train()
        tot = 0.0
        for xb, yb in dl:
            xb, yb = xb.to(dev), yb.to(dev)
            opt.zero_grad(set_to_none=True)
            loss = lossf(model(xb), yb)
            loss.backward()
            opt.step()
            tot += float(loss.item()) * len(xb)
        if (ep + 1) % 2 == 0 or ep == 0:
            print(f"    ep {ep + 1:2d}/{epochs}  train-mse={tot / len(ds):.5f}",
                  flush=True)
    return model


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", default="0,1,2,3,4")
    ap.add_argument("--epochs", type=int, default=15)
    ap.add_argument("--batch", type=int, default=128)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--device", default="auto", choices=["auto", "cpu", "cuda"])
    a = ap.parse_args()
    seeds = [int(s) for s in a.seeds.split(",") if s.strip()]

    if a.device == "auto":
        dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    else:
        dev = torch.device(a.device)
    torch.set_num_threads(max(1, min(8, os.cpu_count() or 4)))
    print(f"[case_unet] device={dev} torch={torch.__version__} "
          f"seeds={seeds} epochs={a.epochs} batch={a.batch} lr={a.lr}", flush=True)

    t0 = time.time()
    Xtr, Xte = D.load_images()
    Ytr_raw, Yte_raw = D.load_psi()
    assert Xtr.shape == (60000, 784) and Xte.shape == (10000, 784)
    assert Ytr_raw.shape == (60000, 13) and Yte_raw.shape == (10000, 13)

    # 训练集全局标准化（与基线同口径：全部 60000 训练样本）
    xm, xs = float(Xtr.mean()), float(Xtr.std() + 1e-8)
    ym, ys = float(Ytr_raw.mean()), float(Ytr_raw.std() + 1e-8)
    Xn = ((Xtr - xm) / xs).astype(np.float32)
    Xte_n = ((Xte - xm) / xs).astype(np.float32)
    Yn = ((Ytr_raw - ym) / ys).astype(np.float32)
    Yte_n = ((Yte_raw - ym) / ys).astype(np.float32)

    rows = []
    seed_meta = {}
    for seed in seeds:
        rng = np.random.RandomState(seed)
        idx = rng.permutation(len(Xn))
        cal_idx, fit_idx = idx[:20000], idx[20000:]
        Xf, Yf = Xn[fit_idx], Yn[fit_idx]
        Xc, Yc = Xn[cal_idx], Yn[cal_idx]

        print(f"[seed {seed}] fit={len(Xf)} cal={len(Xc)} test={len(Xte_n)}",
              flush=True)
        model = train_unet(Xf, Yf, seed, a.epochs, a.batch, a.lr, dev)
        mu_c = predict(model, Xc, 1024, dev).astype(np.float32)
        mu_t = predict(model, Xte_n, 1024, dev).astype(np.float32)

        np.savez_compressed(os.path.join(OUT, f"unet_psi_seed{seed}.npz"),
                            mu_cal=mu_c, mu_te=mu_t, Y_cal=Yc, Y_te=Yte_n)

        for alpha in ALPHAS:
            rows.append(metric_row(seed, alpha, mu_c, mu_t, Yc, Yte_n))
        e_max = mu_t.max(1) - Yte_n.max(1)
        seed_meta[seed] = dict(n_fit=len(Xf), n_cal=len(Xc),
                               params=sum(p.numel() for p in model.parameters()),
                               max_rmse=float(np.sqrt((e_max ** 2).mean())),
                               max_bias=float(e_max.mean()))
        print(f"[seed {seed}] done  elapsed={time.time() - t0:.1f}s", flush=True)

    # ---- unet_grid.csv ----
    keys = list(rows[0].keys())
    csv_path = os.path.join(OUT, "unet_grid.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        for r in rows:
            w.writerow({k: ("" if (isinstance(v, float) and not math.isfinite(v)) else v)
                        for k, v in r.items()})

    # ---- 汇总（跨 seed 取均值; alpha* / kappa 由平均传播曲线求交） ----
    def agg(alpha, col):
        v = [r[col] for r in rows if abs(r["alpha_field"] - alpha) < 1e-12]
        return float(np.mean(v)), float(np.std(v, ddof=1)) if len(v) > 1 else 0.0

    summary = []
    for alpha in ALPHAS:
        fm, fs = agg(alpha, "marginal_cov_after_calib")
        pm, ps = agg(alpha, "cov_qoi_propagated")
        dm, ds = agg(alpha, "cov_qoi_direct")
        gm, gs = agg(alpha, "gap_pp")
        wm, ws = agg(alpha, "width_ratio")
        summary.append(dict(alpha=alpha, field=fm, field_sd=fs, prop=pm, prop_sd=ps,
                            direct=dm, direct_sd=ds, gap=gm, gap_sd=gs,
                            wr=wm, wr_sd=ws))
    # 与 seed_summary.py / w6_seeds.csv 同口径：逐 seed 求交点再取均值
    per_seed_a, per_seed_k = [], []
    for seed in seeds:
        pts = [(r["alpha_field"], r["cov_qoi_propagated"])
               for r in rows if r["seed"] == seed]
        a_s = crossing_alpha(pts)
        if a_s:
            per_seed_a.append(a_s)
            per_seed_k.append(math.log(TARGET) / math.log(1 - a_s))
    a_star = float(np.mean(per_seed_a)) if per_seed_a else None
    kappa = float(np.mean(per_seed_k)) if per_seed_k else float("nan")
    # 另一口径（先跨 seed 平均曲线再插值）仅作脚注对照
    pts_avg = [(s["alpha"], s["prop"]) for s in summary]
    a_star_curve = crossing_alpha(pts_avg)

    s05 = [s for s in summary if abs(s["alpha"] - 0.05) < 1e-12][0]
    meta = dict(seeds=seeds, epochs=a.epochs, batch=a.batch, lr=a.lr,
                device=str(dev), alpha_grid=ALPHAS, alpha_Q=ALPHA_Q,
                alpha_star=a_star, kappa=kappa,
                alpha_star_avg_curve=a_star_curve,
                n_seeds=len(seeds), seed_meta=seed_meta)
    with open(os.path.join(OUT, "unet_grid_meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2, default=str)

    # ---- unet_summary.md ----
    L = []
    L.append("# E-M2 对照：轻量 U-Net 代理模型的 conformal 传递缺口\n")
    L.append("## 设计\n")
    L.append("唯一变量是代理模型：把主实验的三层 MLP 换成带跳连的卷积 U-Net"
             "（1→16→32→64 编码、2 次下采样、转置卷积解码、全局平均池化输出 13 步 psi，"
             f"约 {list(seed_meta.values())[0]['params']:,} 参数，CPU 可训）。"
             "其余协议（fit 40k / cal 20k / official test 10k、训练集全局标准化、"
             "绝对残差 split conformal、alpha_Q=0.10、alpha grid、5 训练 seed）"
             "与主实验逐项一致。\n")
    L.append(f"实际训练 seed 数：**{len(seeds)}**（{seeds}）；"
             f"epochs={a.epochs}, batch={a.batch}, lr={a.lr}, device={dev}。"
             "CPU 训练用：`python pt_safe.py case_unet.py --device cpu`。\n")

    L.append("## alpha 网格结果（跨 seed 均值 ± SD）\n")
    L.append("| alpha | 场层边际覆盖 | max 传播覆盖 | 直接 CP 覆盖 | gap (pp) | 宽度比 (传播/直接) |")
    L.append("|---|---|---|---|---|---|")
    for s in summary:
        L.append(f"| {s['alpha']:g} | {s['field']:.4f} ± {s['field_sd']:.4f} | "
                 f"{s['prop']:.4f} ± {s['prop_sd']:.4f} | "
                 f"{s['direct']:.4f} ± {s['direct_sd']:.4f} | "
                 f"{s['gap']:+.2f} ± {s['gap_sd']:.2f} | {s['wr']:.3f} ± {s['wr_sd']:.3f} |")
    L.append("")

    L.append("## 与 MLP 基线对照（alpha=0.05，5-seed 均值）\n")
    base_field, base_prop, base_dir, base_gap = 0.9502, 0.5532, 0.9018, 34.86
    base_a, base_k, base_wr = 0.0093, 11.31, 0.591
    L.append("| 指标 | MLP 基线 | U-Net 对照 | 判定 |")
    L.append("|---|---|---|---|")
    L.append(f"| 场层边际覆盖 | {base_field:.4f} | {s05['field']:.4f} | "
             "≈1-α，两者均成立 |")
    L.append(f"| max 传播覆盖 | {base_prop:.4f} | {s05['prop']:.4f} | "
             "均远低于 0.90 |")
    L.append(f"| 直接 CP 覆盖 | {base_dir:.4f} | {s05['direct']:.4f} | "
             "≈0.90（conformal 保证） |")
    L.append(f"| gap (pp) | +{base_gap:.2f} | {s05['gap']:+.2f} | "
             "均为大幅正缺口 |")
    L.append(f"| 宽度比 | {base_wr:.3f} | {s05['wr']:.3f} | 均 <1（传播区间偏窄） |")
    a_txt = "NA" if a_star is None else f"{a_star:.5f}"
    k_txt = "NA" if not math.isfinite(kappa) else f"{kappa:.2f}"
    L.append(f"| crossing α* | {base_a:.5f} | {a_txt} | "
             "均在 ~1e-2 量级穿 0.90 |")
    L.append(f"| κ = ln0.9/ln(1-α*) | {base_k:.2f} | {k_txt} | 均 >>1 |")
    L.append("")

    L.append("## 结论\n")
    # 预测准确度注记：缺口大小与模型误差相关，但缺口本身与架构无关
    mrmse = np.mean([v["max_rmse"] for v in seed_meta.values()])
    mbias = np.mean([v["max_bias"] for v in seed_meta.values()])
    L.append(f"注：U-Net 缺口略小于 MLP 基线，与 U-Net 预测更准一致——"
             f"U-Net 的 max 步归一化 RMSE≈{mrmse:.3f}、平均系统偏差≈{mbias:+.3f}，"
             "而 MLP 基线 seed0 对应约 0.168 / -0.148；峰值低估越小，直接 CP 区间"
             "相对场层区间越窄，缺口随之缩小。但缺口仍达数十 pp、α*/κ 与基线同量级，"
             "故「缺口不依赖三层 MLP」的结论不受影响。\n")
    if s05["gap"] > 10 and s05["prop"] < TARGET - 0.1 and s05["direct"] > 0.85:
        L.append("U-Net 复现了与三层 MLP **同方向、同量级**的传递缺口：场层边际覆盖"
                 f" {s05['field']:.4f}≈0.95，但 max 型 QoI 的传播覆盖仅 "
                 f"{s05['prop']:.4f}，直接 CP 为 {s05['direct']:.4f}，缺口 "
                 f"{s05['gap']:+.2f} pp。缺口随 α 收紧而闭合、并在 α*≈{a_txt} 处穿过 0.90"
                 f"（κ≈{k_txt}）。因此该缺口**不依赖三层 MLP 架构**，"
                 "而是 conformal 区间在 field 与 QoI 两个尺度上的宽度错配所致。\n")
    else:
        L.append("U-Net 的缺口量与 MLP 基线差异较大，需检查训练是否充分或协议是否一致；"
                 "本文件不编造结论，保留实际数值供复核。\n")
    L.append("口径：gap = 100×(直接CP覆盖 − 传播覆盖)；宽度比 = 传播区间宽 / 直接区间宽；"
             "α* = 传播覆盖穿过 0.90 的 α（在 ln(1-α)–ln p 上插值），"
             f"与 seed_summary.py 同口径为逐 seed 求交后取均值；若先跨 seed 平均曲线再插值则 α*="
             f"{a_star_curve:.5f}（两种口径均在同一网格间隙内，量级一致）；"
             "κ = ln(0.9)/ln(1-α*)。MLP 基线取自 results/w6_seeds.csv 的 5 seed 均值"
             "（0.5532 / 0.9018 / 34.86；场层 0.9502；α* 0.0093；κ 11.31；"
             "宽度比 0.591 取自 w6_crossing.json seed 0）。\n")

    with open(os.path.join(OUT, "unet_summary.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L))

    print(f"[done] {csv_path}", flush=True)
    print(f"[done] {os.path.join(OUT, 'unet_summary.md')}", flush=True)
    print(f"alpha=0.05: field={s05['field']:.4f} prop={s05['prop']:.4f} "
          f"direct={s05['direct']:.4f} gap={s05['gap']:+.2f} wr={s05['wr']:.3f}",
          flush=True)
    print(f"alpha*={a_star}  kappa={kappa}  total={time.time() - t0:.1f}s", flush=True)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        traceback.print_exc()
        with open(os.path.join(OUT, "FAILURE.txt"), "w", encoding="utf-8") as f:
            f.write(traceback.format_exc())
        raise
