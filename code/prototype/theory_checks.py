"""Checks for the theory addendum: kappa thresholds and local-index selection bias.

Outputs:
  04_prototype/results/kappa_threshold_sensitivity.csv
  04_prototype/results/local_index_selection.csv
"""
import csv
import math
import os
from pathlib import Path

import numpy as np

BASE = Path(r"D:\Paper\FEM\04_prototype")
OUT = BASE / "results"
Q_TARGET = 0.90
N_TEST = 10000

# ---------------- kappa threshold sensitivity, seed 0 reference curve ----------------
rows = list(csv.DictReader(open(OUT / "w6_final.csv", encoding="utf-8-sig")))
curve = sorted(
    [(float(r["alpha_field"]), float(r["cov_qoi_propagated"]))
     for r in rows
     if r["dataset"] == "mechmnist_psi" and r["functional_type"] == "max"],
    key=lambda x: x[0], reverse=True,
)

def meff(a, p):
    return math.log(p) / math.log(1 - a)

def se_meff(a, p, n=N_TEST):
    sp = math.sqrt(p * (1 - p) / n)
    return sp / (p * abs(math.log(1 - a)))

def summary(cut):
    keep = [(a, p) for a, p in curve if p < cut]
    vals = [meff(a, p) for a, p in keep]
    if len(vals) < 2:
        return None
    ratio = max(vals) / min(vals)
    pairs = []
    for i in range(len(vals)):
        for j in range(i + 1, len(vals)):
            ai, pi = keep[i]
            aj, pj = keep[j]
            lo_i, hi_i = vals[i] - 2 * se_meff(ai, pi), vals[i] + 2 * se_meff(ai, pi)
            lo_j, hi_j = vals[j] - 2 * se_meff(aj, pj), vals[j] + 2 * se_meff(aj, pj)
            pairs.append(not (hi_i < lo_j or hi_j < lo_i))
    return dict(saturation_cut=cut, levels=len(vals), meff_min=min(vals), meff_max=max(vals),
                range_ratio=ratio, two_se_all_overlap=all(pairs), pairs_overlap=sum(pairs),
                pairs_total=len(pairs))

sens = [summary(c) for c in [0.980, 0.990, 0.995, 0.999, 0.9995, 0.9999]]
sens = [d for d in sens if d]
p1 = OUT / "kappa_threshold_sensitivity.csv"
with open(p1, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(sens[0]))
    w.writeheader()
    w.writerows(sens)
print("written", p1)
for d in sens:
    print("sat %.4f levels %d ratio %.3f overlap %d/%d" %
          (d["saturation_cut"], d["levels"], d["range_ratio"],
           d["pairs_overlap"], d["pairs_total"]))

# ---------------- local-index selection bias check ----------------
def cpq(scores, alpha=0.05):
    s = np.sort(np.asarray(scores).ravel())
    k = int(np.ceil((len(s) + 1) * (1 - alpha)))
    return float(s[k - 1])

CASES = [
    ("psi", OUT / "case_mnist", "psi_seed{}.npz"),
    ("confined", OUT / "case_variants", "confined_seed{}.npz"),
    ("equibiaxial", OUT / "case_variants", "equibiaxial_seed{}.npz"),
    ("shear", OUT / "case_variants", "shear_seed{}.npz"),
    ("darcy", OUT / "case_darcy", "pred_seed{}.npz"),
]

local_rows = []
for name, folder, template in CASES:
    acc = []
    for seed in range(5):
        z = np.load(folder / template.format(seed))
        mu_c, y_c, mu_t, y_t = [z[k].astype(np.float64)
                                for k in ["mu_cal", "Y_cal", "mu_te", "Y_te"]]
        jc, jt = mu_c.argmax(1), mu_t.argmax(1)
        rc = np.abs(y_c - mu_c)
        dmax = np.abs(y_t.max(1) - mu_t.max(1))

        q_all = np.array([cpq(rc[:, j]) for j in range(mu_c.shape[1])])
        q_strat = np.array([
            cpq(rc[jc == j, j]) if np.sum(jc == j) >= 50 else q_all[j]
            for j in range(mu_c.shape[1])
        ])
        sel_counts = np.array([np.sum(jc == j) for j in range(mu_c.shape[1])])
        acc.append((np.mean(dmax <= q_all[jt]),
                    np.mean(dmax <= q_strat[jt]),
                    np.median(sel_counts[sel_counts > 0]),
                    np.mean(sel_counts[jt] >= 50)))
    a = np.array(acc)
    local_rows.append(dict(case=name, local_all=float(a[:, 0].mean()),
                           local_strat=float(a[:, 1].mean()),
                           median_stratum_n=float(a[:, 2].mean()),
                           frac_test_stratum_ge50=float(a[:, 3].mean())))

p2 = OUT / "local_index_selection.csv"
with open(p2, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(local_rows[0]))
    w.writeheader()
    w.writerows(local_rows)
print("written", p2)
for r in local_rows:
    print(r["case"], "all %.4f strat %.4f median_n %.0f frac_ge50 %.3f" %
          (r["local_all"], r["local_strat"], r["median_stratum_n"],
           r["frac_test_stratum_ge50"]))
