# -*- coding: utf-8 -*-
"""Second case study: 2-D Darcy flow (PDEBench), field-level conformal calibration.

Protocol mirrors the Mechanical MNIST study: one architecture, one split, five
seeds, split-conformal on absolute residuals; only the calibration target varies.
Fields are mean-pooled from 128x128 to 32x32 so that a plain MLP is a fair
surrogate (same modelling class as the first case).
"""
import os, sys, json, time
import numpy as np

os.environ.setdefault("OMP_NUM_THREADS", "8")
import torch
import torch.nn as nn

BASE = r"D:\Paper\FEM\04_prototype"
OUT = os.path.join(BASE, "results", "case_darcy")
os.makedirs(OUT, exist_ok=True)
SRC = r"D:\Paper\FEM\03_data\downloads\pdebench_darcy2d"
ALPHA_Q = 0.10
GRID = [0.08, 0.06, 0.05, 0.01, 1e-3, 5e-4, 1e-4]


def pool4(a):
    """(n,128,128) -> (n,32,32) by 4x4 mean pooling."""
    n = a.shape[0]
    return a.reshape(n, 32, 4, 32, 4).mean(axis=(2, 4))


def load_darcy(cache=os.path.join(BASE, "cache", "darcy32.npz")):
    if os.path.exists(cache):
        d = np.load(cache)
        return d["X"], d["Y"]
    import pyarrow.parquet as pq, glob
    Xs, Ys = [], []
    for f in sorted(glob.glob(os.path.join(SRC, "*.parquet"))):
        t = pq.read_table(f).to_pandas()
        k = np.stack([np.asarray(v, dtype=np.float32) for v in t.iloc[:, 0]]).reshape(-1, 128, 128)
        p = np.stack([np.asarray(v, dtype=np.float32) for v in t.iloc[:, 1]]).reshape(-1, 128, 128)
        Xs.append(pool4(k).reshape(len(k), -1))
        Ys.append(pool4(p).reshape(len(p), -1))
        print("  loaded", os.path.basename(f), k.shape, flush=True)
    X = np.concatenate(Xs); Y = np.concatenate(Ys)
    np.savez_compressed(cache, X=X, Y=Y)
    return X, Y


class MLP(nn.Module):
    def __init__(self, d_in, n_out, hidden=512, p_drop=0.1):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(d_in, hidden), nn.ReLU(), nn.Dropout(p_drop),
            nn.Linear(hidden, hidden), nn.ReLU(), nn.Dropout(p_drop),
            nn.Linear(hidden, n_out))

    def forward(self, x):
        return self.net(x)


def cp_q(scores, alpha):
    s = np.sort(np.asarray(scores).ravel()); n = len(s)
    k = int(np.ceil((n + 1) * (1 - alpha)))
    return float("inf") if k > n else float(s[k - 1])


@torch.no_grad()
def predict(model, X, bs=512):
    model.eval()
    return np.concatenate([model(torch.from_numpy(X[i:i + bs])).numpy()
                           for i in range(0, len(X), bs)])


def fit(Xtr, Ytr, seed, epochs=60, bs=128, lr=1e-3):
    torch.manual_seed(seed); np.random.seed(seed)
    m = MLP(Xtr.shape[1], Ytr.shape[1])
    opt = torch.optim.Adam(m.parameters(), lr=lr, weight_decay=1e-6)
    sch = torch.optim.lr_scheduler.CosineAnnealingLR(opt, epochs)
    Xt = torch.from_numpy(Xtr); Yt = torch.from_numpy(Ytr)
    n = len(Xt)
    for ep in range(epochs):
        m.train()
        perm = torch.randperm(n)
        for i in range(0, n, bs):
            idx = perm[i:i + bs]
            opt.zero_grad()
            loss = ((m(Xt[idx]) - Yt[idx]) ** 2).mean()
            loss.backward(); opt.step()
        sch.step()
    return m


def functionals(Y, mu, lo, hi):
    """Return dict functional -> (truth, propagated interval, centre)."""
    out = {}
    for name, f in [("max", lambda a: a.max(1)),
                    ("mean", lambda a: a.mean(1)),
                    ("p90", lambda a: np.quantile(a, 0.90, axis=1))]:
        out[name] = (f(Y), (f(lo), f(hi)), f(mu))
    return out


def main():
    t0 = time.time()
    X, Y = load_darcy()
    print("data", X.shape, Y.shape, flush=True)
    rng = np.random.default_rng(0)
    idx = rng.permutation(len(X))
    ntr, ncal = 6000, 2000
    tr, cal, te = idx[:ntr], idx[ntr:ntr + ncal], idx[ntr + ncal:]

    xm, xs = float(X[tr].mean()), float(X[tr].std() + 1e-8)
    Xn = ((X - xm) / xs).astype(np.float32)
    rows = []
    for seed in range(5):
        model = fit(Xn[tr], Y[tr], seed)
        mu_cal, mu_te = predict(model, Xn[cal]), predict(model, Xn[te])
        Y_cal, Y_te = Y[cal], Y[te]
        res_cal = np.abs(Y_cal - mu_cal)
        np.savez_compressed(os.path.join(OUT, f"pred_seed{seed}.npz"),
                            mu_cal=mu_cal, mu_te=mu_te, Y_cal=Y_cal, Y_te=Y_te)
        for a in GRID:
            q = cp_q(res_cal, a)
            lo_c, hi_c = mu_cal - q, mu_cal + q
            lo_t, hi_t = mu_te - q, mu_te + q
            field_ok = ((Y_te >= lo_t) & (Y_te <= hi_t)).mean()
            fcal = functionals(Y_cal, mu_cal, lo_c, hi_c)
            fte = functionals(Y_te, mu_te, lo_t, hi_t)
            for name in fcal:
                yq_cal, (lq_cal, hq_cal), cq_cal = fcal[name]
                yq, (lq, hq), cq = fte[name]
                q_q = cp_q(np.abs(yq_cal - cq_cal), ALPHA_Q)
                cov_prop = float(((yq >= lq) & (yq <= hq)).mean())
                cov_dir = float((np.abs(yq - cq) <= q_q).mean())
                rows.append(dict(seed=seed, alpha=a, functional=name,
                                 field_cov=float(field_ok),
                                 cov_prop=cov_prop, cov_dir=cov_dir,
                                 gap_pp=100 * (cov_dir - cov_prop),
                                 width_ratio=float((hq - lq).mean() / (2 * q_q))))
        print(f"seed {seed} done  q(0.05)={cp_q(res_cal,0.05):.4f}  "
              f"max cov@0.05={[r['cov_prop'] for r in rows if r['seed']==seed and r['alpha']==0.05 and r['functional']=='max']}",
              flush=True)
    import pandas as pd
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(OUT, "darcy_grid.csv"), index=False)
    print(df.groupby(["functional", "alpha"])[["cov_prop", "cov_dir", "gap_pp"]].mean().to_string(), flush=True)
    print("elapsed", round(time.time() - t0), "s")


if __name__ == "__main__":
    main()
