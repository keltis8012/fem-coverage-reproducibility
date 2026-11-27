# -*- coding: utf-8 -*-
"""Retrain the first case (Mechanical MNIST, psi over 13 steps) and save per-sample
predictions, so that kappa can be predicted from calibration data only."""
import os, time
import numpy as np
import torch
import torch.nn as nn

BASE = r"D:\Paper\FEM\04_prototype"
OUT = os.path.join(BASE, "results", "case_mnist")
os.makedirs(OUT, exist_ok=True)


class MLP(nn.Module):
    def __init__(self, n_in, n_out, hidden=256, p_drop=0.1):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(n_in, hidden), nn.ReLU(), nn.Dropout(p_drop),
            nn.Linear(hidden, hidden), nn.ReLU(), nn.Dropout(p_drop),
            nn.Linear(hidden, n_out))

    def forward(self, x):
        return self.net(x)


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
    psi = np.load(os.path.join(BASE, "cache", "mechmnist_psi.npz"))
    Xtr, Xte = img["train"], img["test"]
    Ytr_raw, Yte_raw = psi["train"], psi["test"]
    xm, xs = float(Xtr.mean()), float(Xtr.std() + 1e-8)
    ym, ys = float(Ytr_raw.mean()), float(Ytr_raw.std() + 1e-8)
    Xn = ((Xtr - xm) / xs).astype(np.float32)
    Xte_n = ((Xte - xm) / xs).astype(np.float32)
    Ytr = ((Ytr_raw - ym) / ys).astype(np.float32)
    Yte = ((Yte_raw - ym) / ys).astype(np.float32)
    for seed in range(5):
        rng = np.random.RandomState(seed)
        idx = rng.permutation(len(Xn))
        cal_idx, fit_idx = idx[:20000], idx[20000:]
        Xf, Yf = Xn[fit_idx], Ytr[fit_idx]
        Xc, Yc = Xn[cal_idx], Ytr[cal_idx]
        m = fit(Xf, Yf, seed)
        mu_c, mu_t = predict(m, Xc), predict(m, Xte_n)
        np.savez_compressed(os.path.join(OUT, f"psi_seed{seed}.npz"),
                            mu_cal=mu_c, mu_te=mu_t, Y_cal=Yc, Y_te=Yte)
        print(f"seed {seed} done  {round(time.time()-t0)} s", flush=True)


if __name__ == "__main__":
    main()
