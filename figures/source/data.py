"""Data access for the rebuilt figures. All values come from archived CSV/NPZ."""
import csv
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT / "data" / "results"
CACHE = ROOT / "data" / "cache"

GROUPS = [
    ("mechmnist_psi", "max", r"psi | max"),
    ("mechmnist_dispY", "max", r"dispY | max"),
    ("mechmnist_psi", "integral", r"psi | mean"),
    ("mechmnist_dispY", "integral", r"dispY | mean"),
]
GROUP_LABEL = {(d, f): lab for d, f, lab in GROUPS}


def read_csv(path, encoding="utf-8-sig"):
    with open(path, newline="", encoding=encoding) as fh:
        return list(csv.DictReader(fh))


def load_seeds():
    rows = []
    for s in range(5):
        for r in read_csv(RES / f"w6_seed{s}.csv"):
            r["seed"] = s
            rows.append(r)
    out = {}
    for ds, ft, _ in GROUPS:
        per = {}
        for r in rows:
            if r["dataset"] != ds or r["functional_type"] != ft:
                continue
            a = float(r["alpha_field"])
            d = per.setdefault(a, {"cov": [], "wr": [], "cov_dir": [], "cov_sim": [],
                                   "p_field": [], "gap": []})
            d["cov"].append(float(r["cov_qoi_propagated"]))
            d["wr"].append(float(r["q_halfwidth"]) / float(r["q_qoi_direct"]))
            d["cov_dir"].append(float(r["cov_qoi_direct"]))
            d["cov_sim"].append(float(r["cov_simultaneous_allpix"]))
            d["p_field"].append(float(r["marginal_cov_after_calib"]))
            d["gap"].append(float(r["gap_pp"]))
        out[(ds, ft)] = {a: {k: np.asarray(v, float) for k, v in d.items()}
                         for a, d in sorted(per.items(), reverse=True)}
    return out


def load_final():
    return read_csv(RES / "w6_final.csv")


def load_mechanism():
    return read_csv(RES / "mechanism_diagnostics.csv")


def load_bootstrap_cov():
    return read_csv(RES / "bootstrap" / "bootstrap_coverage.csv")


def load_bootstrap_cross():
    return read_csv(RES / "bootstrap" / "bootstrap_crossing.csv")


def load_adaptive():
    return read_csv(RES / "adaptive" / "adaptive_scores.csv")


def load_unet():
    return read_csv(RES / "case_unet" / "unet_grid.csv")


def load_darcy():
    return read_csv(RES / "case_darcy" / "darcy_grid.csv")


def load_variants():
    return read_csv(RES / "case_variants" / "variants_grid.csv")


def load_kappa_threshold():
    return read_csv(RES / "kappa_threshold_sensitivity.csv")


def rows_where(rows, **kw):
    out = []
    for r in rows:
        ok = True
        for k, v in kw.items():
            rv = r.get(k)
            if isinstance(v, float):
                try:
                    if abs(float(rv) - v) > 1e-10:
                        ok = False
                except Exception:
                    ok = False
            elif rv != v:
                ok = False
        if ok:
            out.append(r)
    return out


def alpha_array(seeds, key):
    return np.array(sorted(seeds[key].keys(), reverse=True), float)


def mean_band(seeds, key, field):
    a = alpha_array(seeds, key)
    m = np.array([seeds[key][x][field].mean() for x in a])
    lo = np.array([seeds[key][x][field].min() for x in a])
    hi = np.array([seeds[key][x][field].max() for x in a])
    return a, m, lo, hi


def crossing(alphas, cov, target=0.90):
    """Log-linear interpolation in (ln(1-alpha), ln p), tight -> loose."""
    order = np.argsort(np.asarray(alphas, float))[::-1]
    a = np.asarray(alphas, float)[order]
    p = np.asarray(cov, float)[order]
    for i in range(len(a) - 1):
        p1, p2 = p[i], p[i + 1]
        if not (math.isfinite(p1) and math.isfinite(p2)):
            continue
        if p1 <= target < p2:
            a1, a2 = a[i], a[i + 1]
            x1, y1 = math.log(1 - a1), math.log(p1)
            x2, y2 = math.log(1 - a2), math.log(p2)
            if y2 == y1:
                continue
            x = x1 + (math.log(target) - y1) * (x2 - x1) / (y2 - y1)
            return 1 - math.exp(x)
    return None


def load_psi_case(which="case_mnist", seed=0):
    return np.load(RES / which / f"psi_seed{seed}.npz")


def load_darcy_case(seed=0):
    return np.load(RES / "case_darcy" / f"pred_seed{seed}.npz")


def load_fig1_example():
    z = np.load(CACHE / "fig1_examples.npz")
    return z["digit"], z["dispY"]


def load_unet_adaptive_curves():
    """Return {method: {alpha: [seed coverages]}} for U-Net psi max."""
    sys.path.insert(0, str(ROOT / "code" / "prototype"))
    import case_adaptive_scores as cas
    paths = [RES / "case_unet" / f"unet_psi_seed{s}.npz" for s in range(5)]
    out = {}
    for method in cas.METHODS:
        d = {}
        for p in paths:
            z = np.load(p)
            muc, yc = z["mu_cal"].astype(float), z["Y_cal"].astype(float)
            mut, yt = z["mu_te"].astype(float), z["Y_te"].astype(float)
            for a in cas.GRID:
                lo, hi, q, sig, eps = cas.field_intervals(method, muc, yc, mut, a)
                cov = float(np.mean((cas.fvec(yt, "max") >= cas.fvec(lo, "max")) &
                                    (cas.fvec(yt, "max") <= cas.fvec(hi, "max"))))
                d.setdefault(a, []).append(cov)
        out[method] = {a: np.asarray(v) for a, v in sorted(d.items(), reverse=True)}
    return out
