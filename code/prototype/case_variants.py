# -*- coding: utf-8 -*-
"""Second case study, sequence axis: three boundary conditions of Mechanical MNIST.

Same inputs (MNIST digits), three loading protocols (confined, equibiaxial, shear),
eleven loading steps each. Protocol identical to the main study: one architecture,
one split, five seeds, split-conformal on absolute residuals, only the target varies.
"""
import os, sys, time, zipfile
import numpy as np
import torch
import torch.nn as nn
import pandas as pd

BASE = r"D:\Paper\FEM\04_prototype"
SRC = r"D:\Paper\FEM\03_data\downloads\mechanical_mnist_variants"
OUT = os.path.join(BASE, "results", "case_variants")
os.makedirs(OUT, exist_ok=True)
ALPHA_Q = 0.10
GRID = [0.08, 0.06, 0.05, 0.01, 1e-3, 5e-4, 1e-4]
CASES = {"confined": "confined_FEA_psi_results.zip",
         "equibiaxial": "equibiaxial_FEA_psi_results.zip",
         "shear": "shear_FEA_psi_results.zip"}


def read_txt(zpath, member):
    with zipfile.ZipFile(zpath) as z:
        with z.open(member) as f:
            arr = np.loadtxt(f, dtype=np.float32)
    return arr


class MLP(nn.Module):
    def __init__(self, n_in, n_out, hidden=256, p_drop=0.1):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(n_in, hidden), nn.ReLU(), nn.Dropout(p_drop),
            nn.Linear(hidden, hidden), nn.ReLU(), nn.Dropout(p_drop),
            nn.Linear(hidden, n_out))

    def forward(self, x):
        return self.net(x)


def cp_q(scores, alpha):
    s = np.sort(np.asarray(scores).ravel()); n = len(s)
    k = int(np.ceil((n + 1) * (1 - alpha)))
    return float("inf") if k > n else float(s[k - 1])


@torch.no_grad()
def predict(model, X, bs=1024):
    model.eval()
    return np.concatenate([model(torch.from_numpy(X[i:i + bs])).numpy()
                           for i in range(0, len(X), bs)])


def fit(Xtr, Ytr, seed, epochs=10, bs=128, lr=1e-3):
    torch.manual_seed(seed); np.random.seed(seed)
    m = MLP(Xtr.shape[1], Ytr.shape[1])
    opt = torch.optim.Adam(m.parameters(), lr=lr)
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
    return m


def main():
    t0 = time.time()
    img = np.load(os.path.join(BASE, "cache", "mechmnist_img.npz"))
    Xtr_all, Xte = img["train"], img["test"]
    rows = []
    for name, fn in CASES.items():
        Ytr_all = read_txt(os.path.join(SRC, fn), "summary_psi_train_all.txt")
        Yte = read_txt(os.path.join(SRC, fn), "summary_psi_test_all.txt")
        ym, ys = float(Ytr_all.mean()), float(Ytr_all.std() + 1e-8)
        xm, xs = float(Xtr_all.mean()), float(Xtr_all.std() + 1e-8)
        Ytr_n = ((Ytr_all - ym) / ys).astype(np.float32)
        Yte_n = ((Yte - ym) / ys).astype(np.float32)
        Xn = ((Xtr_all - xm) / xs).astype(np.float32)
        Xte_n = ((Xte - xm) / xs).astype(np.float32)
        print(f"{name}: train {Ytr_n.shape} test {Yte_n.shape}", flush=True)
        for seed in range(5):
            rng = np.random.RandomState(seed)
            idx = rng.permutation(len(Xn))
            cal_idx, fit_idx = idx[:20000], idx[20000:]
            Xf, Yf = Xn[fit_idx], Ytr_n[fit_idx]
            Xc, Yc = Xn[cal_idx], Ytr_n[cal_idx]
            model = fit(Xf, Yf, seed)
            mu_c, mu_t = predict(model, Xc), predict(model, Xte_n)
            np.savez_compressed(os.path.join(OUT, f"{name}_seed{seed}.npz"),
                                mu_cal=mu_c, mu_te=mu_t, Y_cal=Yc, Y_te=Yte_n)
            res = np.abs(Yc - mu_c)
            for a in GRID:
                q = cp_q(res, a)
                lo_t, hi_t = mu_t - q, mu_t + q
                field_cov = float(((Yte_n >= lo_t) & (Yte_n <= hi_t)).mean())
                for fname, f in [("max", lambda z: z.max(1)), ("mean", lambda z: z.mean(1))]:
                    yq, lq, hq, cq = f(Yte_n), f(lo_t), f(hi_t), f(mu_t)
                    yq_c, lq_c, hq_c, cq_c = f(Yc), f(mu_c - q), f(mu_c + q), f(mu_c)
                    q_q = cp_q(np.abs(yq_c - cq_c), ALPHA_Q)
                    rows.append(dict(case=name, seed=seed, alpha=a, functional=fname,
                                     field_cov=field_cov,
                                     cov_prop=float(((yq >= lq) & (yq <= hq)).mean()),
                                     cov_dir=float((np.abs(yq - cq) <= q_q).mean()),
                                     width_ratio=float((hq - lq).mean() / (2 * q_q))))
            print(f"  seed {seed} q(.05)={cp_q(res,0.05):.4f}", flush=True)
    df = pd.DataFrame(rows)
    df["gap_pp"] = 100 * (df.cov_dir - df.cov_prop)
    df.to_csv(os.path.join(OUT, "variants_grid.csv"), index=False)
    print(df[df.alpha == 0.05].groupby(["case", "functional"])[
        ["cov_prop", "cov_dir", "gap_pp"]].mean().to_string(), flush=True)
    print("elapsed", round(time.time() - t0), "s")


if __name__ == "__main__":
    main()
