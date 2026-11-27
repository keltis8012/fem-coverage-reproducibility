# -*- coding: utf-8 -*-
"""Data checks for every numeric claim drawn in Fig. 1--Fig. 10."""
import math

import numpy as np

import data as D

ok = True


def check(name, value, target, tol):
    global ok
    good = abs(float(value) - float(target)) <= tol
    ok = ok and good
    print(f"{'PASS' if good else 'FAIL':4s} {name:42s} value={float(value):.6g} target={target:.6g} tol={tol:g}")


# Fig. 2 calibration
final = D.load_final()
for ds, target in [("mechmnist_psi", 0.052), ("mechmnist_dispY", 0.228)]:
    rr = [r for r in final if r["dataset"] == ds and r["functional_type"] == "max"]
    dev = max(abs(100 * (float(r["marginal_cov_after_calib"]) - (1 - float(r["alpha_field"])))) for r in rr)
    check(f"Fig2 max |dev| {ds} (pp, seed 0)", dev, target, 0.01)

# Fig. 3 main gap and crossing
seeds = D.load_seeds()
for key, target in [(("mechmnist_psi", "max"), 34.86), (("mechmnist_dispY", "max"), -8.73)]:
    rows = seeds[key][0.05]
    check(f"Fig3 gap {key[0]} at .05", 100 * (rows["cov_dir"].mean() - rows["cov"].mean()), target, 0.06)
a_psi = D.alpha_array(seeds, ("mechmnist_psi", "max"))
cross = [D.crossing(a_psi, np.array([seeds[("mechmnist_psi", "max")][a]["cov"][s] for a in a_psi]))
         for s in range(5)]
check("Fig3 mean per-seed crossing x1e3", np.mean(cross) * 1e3, 9.3, 0.15)

# Fig. 5 width ratios at alpha=.05
for key, target in [(("mechmnist_psi", "max"), 0.60), (("mechmnist_dispY", "max"), 1.77),
                    (("mechmnist_psi", "integral"), 4.40), (("mechmnist_dispY", "integral"), 3.01)]:
    check(f"Fig5 width ratio {key} at .05", seeds[key][0.05]["wr"].mean(), target, 0.03)

# Fig. 6 dispY QoI and simultaneous at alpha=.08
check("Fig6 dispY QoI at .08", seeds[("mechmnist_dispY", "max")][0.08]["cov"].mean(), 0.972, 0.002)
check("Fig6 dispY simultaneous at .08", seeds[("mechmnist_dispY", "max")][0.08]["cov_sim"].mean(), 0.0, 0.02)

# Fig. 7 kappa range ratio
th = D.load_kappa_threshold()
r = [x for x in th if abs(float(x["saturation_cut"]) - 0.999) < 1e-12][0]
check("Fig7 kappa range ratio at cut .999", float(r["range_ratio"]), 1.094, 0.002)

# Fig. 8 external gap at alpha=.05
darcy = D.load_darcy()
var = D.load_variants()
for case, target in [("confined", 31.31), ("equibiaxial", 37.62), ("shear", 32.54)]:
    vals = [float(x["gap_pp"]) for x in var if x.get("case") == case and x["functional"] == "max"
            and abs(float(x["alpha"]) - 0.05) < 1e-12]
    check(f"Fig8 gap {case} at .05", np.mean(vals), target, 0.06)
vals = [float(x["gap_pp"]) for x in darcy if x["functional"] == "max" and abs(float(x["alpha"]) - 0.05) < 1e-12]
check("Fig8 Darcy gap at .05", np.mean(vals), -0.30, 0.06)

# Fig. 9 adaptive gaps at alpha=.05
ad = D.load_adaptive()
for case, method, target in [("mnist_psi", "pooled_const", 32.39),
                             ("mnist_psi", "adaptive_mad", -8.42),
                             ("mnist_psi", "adaptive_rms", -2.87)]:
    vals = [float(x["gap_pp_aq10"]) for x in ad if x["case"] == case and x["method"] == method
            and x["functional"] == "max" and abs(float(x["alpha"]) - 0.05) < 1e-12]
    check(f"Fig9 gap {case}/{method}", np.mean(vals), target, 0.06)

# Fig. 10 bootstrap gap CI (second implementation)
bc = D.load_bootstrap_cov()
for case, target in [("psi", 31.82), ("psi", 32.97), ("darcy", -0.43), ("darcy", -0.19)]:
    rows = [x for x in bc if x["case"] == case and x["metric"] == "gap_pp"
            and x["functional"] == "max" and abs(float(x["alpha"]) - 0.05) < 1e-12]
    x = rows[0]
    target_is_lo = target < float(x["point_estimate"])
    val = float(x["ci_lo"] if target_is_lo else x["ci_hi"])
    check(f"Fig10 bootstrap {case} ci {'lo' if target_is_lo else 'hi'}", val, target, 0.01)

print("ALL_PASS" if ok else "HAS_FAIL")
raise SystemExit(0 if ok else 1)
