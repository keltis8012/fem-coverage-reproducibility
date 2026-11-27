"""Diagnose what the propagated max interval actually covers.

For a constant field half-width q, interval arithmetic gives
    [max_j (mu_j - q), max_j (mu_j + q)] = [max_j mu_j - q, max_j mu_j + q].
The propagated coverage is therefore the coverage of the scalar residual of
the maximum, not necessarily a joint event over all m entries.  This script
computes, for every case and seed:

  q_pool       pooled split-conformal half-width on all entries;
  q_site_max   largest site-wise half-width;
  prop         coverage of max residual by q_pool;
  joint        coverage of all entries by q_pool;
  arg          coverage of the error at the predicted maximiser by q_pool;
  local        coverage of max residual by the site-wise half-width at the
               predicted maximiser;
  gap2_med     median gap between the two largest predicted values.

Outputs a CSV under 04_prototype/results/mechanism_diagnostics.csv.
"""
import csv
import os

import numpy as np

BASE = r"D:\Paper\FEM\04_prototype"
OUT = os.path.join(BASE, "results", "mechanism_diagnostics.csv")
ALPHA = 0.05

CASES = [
    ("psi", os.path.join(BASE, "results", "case_mnist"), "psi_seed{}.npz"),
    ("confined", os.path.join(BASE, "results", "case_variants"), "confined_seed{}.npz"),
    ("equibiaxial", os.path.join(BASE, "results", "case_variants"), "equibiaxial_seed{}.npz"),
    ("shear", os.path.join(BASE, "results", "case_variants"), "shear_seed{}.npz"),
    ("darcy", os.path.join(BASE, "results", "case_darcy"), "pred_seed{}.npz"),
]


def cp_q(scores, alpha=ALPHA):
    s = np.sort(np.asarray(scores).ravel())
    n = len(s)
    k = int(np.ceil((n + 1) * (1 - alpha)))
    return float("inf") if k > n else float(s[k - 1])


def diagnose(name, path):
    z = np.load(path)
    mu_c = z["mu_cal"].astype(np.float64)
    y_c = z["Y_cal"].astype(np.float64)
    mu = z["mu_te"].astype(np.float64)
    y = z["Y_te"].astype(np.float64)

    q_pool = cp_q(np.abs(y_c - mu_c), ALPHA)
    q_site = np.array([cp_q(np.abs(y_c[:, j] - mu_c[:, j]), ALPHA)
                       for j in range(mu_c.shape[1])])

    err = y - mu
    d_max = np.abs(y.max(axis=1) - mu.max(axis=1))
    j_star = mu.argmax(axis=1)

    prop = float(np.mean(d_max <= q_pool))
    joint = float(np.mean(np.all(np.abs(err) <= q_pool, axis=1)))
    arg = float(np.mean(np.abs(err[np.arange(len(err)), j_star]) <= q_pool))
    local = float(np.mean(d_max <= q_site[j_star]))

    sorted_mu = np.sort(mu, axis=1)
    gap2 = float(np.median(sorted_mu[:, -1] - sorted_mu[:, -2]))
    stem = os.path.splitext(os.path.basename(path))[0]
    return dict(case=name, seed=int(stem.split("seed")[-1]),
                q_pool=q_pool, q_site_max=float(q_site.max()),
                q_ratio=float(q_site.max() / q_pool),
                prop=prop, joint=joint, arg=arg, local=local, gap2_med=gap2)


def main():
    rows = []
    for name, folder, template in CASES:
        for seed in range(5):
            rows.append(diagnose(name, os.path.join(folder, template.format(seed))))
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print("written", OUT)
    for name in [c[0] for c in CASES]:
        grp = [r for r in rows if r["case"] == name]
        mean = {k: float(np.mean([r[k] for r in grp]))
                for k in ["q_pool", "q_site_max", "q_ratio", "prop", "joint", "arg", "local", "gap2_med"]}
        print(name, " ".join(f"{k}={v:.4f}" for k, v in mean.items()))


if __name__ == "__main__":
    main()
