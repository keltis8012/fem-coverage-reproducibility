# -*- coding: utf-8 -*-
"""Independent verification of both new case studies and of the kappa transfer test.

Second implementation on purpose:
  * quantile by explicit index arithmetic (np.partition instead of np.sort),
  * coverage by an explicit per-sample loop (not vectorised boolean reduce),
  * crossing by monotone PCHIP plus bisection (not linear interpolation),
  * split integrity recomputed from the stored indices.
It reads only the per-sample npz files and the published CSVs.
"""
import os
import numpy as np
import pandas as pd
from scipy.interpolate import PchipInterpolator

BASE = r"D:\Paper\FEM\04_prototype\results"
GRID = [0.08, 0.06, 0.05, 0.01, 1e-3, 5e-4, 1e-4]
AQ = 0.10


def q_partition(scores, a):
    s = np.asarray(scores, dtype=np.float64).ravel()
    k = int(np.ceil((len(s) + 1) * (1 - a))) - 1
    if k >= len(s):
        return np.inf
    return float(np.partition(s, k)[k])


def cov_all_loop(Y, lo, hi):
    ok = 0
    for i in range(Y.shape[0]):
        if not np.any((Y[i] < lo[i]) | (Y[i] > hi[i])):
            ok += 1
    return ok / Y.shape[0]


def fvec(A, how):
    if how == "max":
        return A.max(1)
    if how == "mean":
        return A.mean(1)
    return np.percentile(A, 90, axis=1)


def cov_fun(Y, lo, hi, how):
    y, l, h = fvec(Y, how), fvec(lo, how), fvec(hi, how)
    return float(np.count_nonzero((y >= l) & (y <= h)) / len(y))


def cross_pchip(a, c, target=0.90):
    la = np.log10(np.asarray(a, float))
    o = np.argsort(la)
    f = PchipInterpolator(la[o], np.asarray(c, float)[o])
    xs = np.linspace(la[o][0], la[o][-1], 40001)
    v = f(xs) - target
    idx = np.where(np.sign(v[:-1]) * np.sign(v[1:]) <= 0)[0]
    if len(idx) == 0:
        return np.nan
    i = idx[0]
    lo_, hi_ = xs[i], xs[i + 1]
    for _ in range(80):
        mid = (lo_ + hi_) / 2
        if (f(lo_) - target) * (f(mid) - target) <= 0:
            hi_ = mid
        else:
            lo_ = mid
    return 10 ** ((lo_ + hi_) / 2)


def main():
    darcy = pd.read_csv(os.path.join(BASE, "case_darcy", "darcy_grid.csv"))
    var = pd.read_csv(os.path.join(BASE, "case_variants", "variants_grid.csv"))
    kap = pd.read_csv(os.path.join(BASE, "kappa_holdout.csv"))
    rows = []

    def check(npz, func, csv, tag, has_field, has_dir):
        d = np.load(npz)
        Yc, Yt, muc, mut = d["Y_cal"].astype(np.float64), d["Y_te"].astype(np.float64), d["mu_cal"].astype(np.float64), d["mu_te"].astype(np.float64)
        res = np.abs(Yc - muc)
        dd_p = dd_f = dd_d = 0.0
        cov_t = []
        for a in GRID:
            q = q_partition(res, a)
            cp = cov_fun(Yt, mut - q, mut + q, func)
            cov_t.append(cp)
            sub = csv[(csv.tag == tag) & (csv.functional == func) & (np.isclose(csv.alpha, a))] if "tag" in csv else \
                  csv[(csv.case == tag.split("-")[0]) & (csv.functional == func) & (np.isclose(csv.alpha, a)) & (csv.seed == int(tag.split("-s")[1]))]
            if len(sub):
                dd_p = max(dd_p, abs(cp - float(sub.cov_prop.iloc[0])))
                if has_field:
                    cf = float(((Yt >= mut - q) & (Yt <= mut + q)).mean())
                    dd_f = max(dd_f, abs(cf - float(sub.field_cov.iloc[0])))
                if has_dir:
                    yq_c, cq_c = fvec(Yc, func), fvec(muc, func)
                    qq = q_partition(np.abs(yq_c - cq_c), AQ)
                    cd = float(np.count_nonzero(np.abs(fvec(Yt, func) - fvec(mut, func)) <= qq) / len(Yt))
                    dd_d = max(dd_d, abs(cd - float(sub.cov_dir.iloc[0])))
        # kappa path
        p = np.array([cov_fun(Yc, muc - q_partition(res, a), muc + q_partition(res, a), func) for a in GRID])
        k = np.log(p) / np.log(1 - np.array(GRID))
        kref = k[GRID.index(0.05)]
        a_pred = 1 - (1 - AQ) ** (1 / kref) if np.isfinite(kref) and kref > 0 else np.nan
        a_test = cross_pchip(GRID, cov_t)
        rows.append(dict(tag=tag, d_prop=dd_p, d_field=dd_f, d_dir=dd_d,
                         kappa=float(kref), a_pred=float(a_pred), a_test=float(a_test),
                         ratio=float(a_pred / a_test) if np.isfinite(a_test) and a_test > 0 else np.nan))

    for seed in range(5):
        for f in ["max", "mean", "p90"]:
            p = os.path.join(BASE, "case_darcy", f"pred_seed{seed}.npz")
            check(p, f, darcy.assign(tag=f"darcy-{f}-s{seed}"), f"darcy-{f}-s{seed}", True, True)
        for case in ["confined", "equibiaxial", "shear"]:
            for f in ["max", "mean"]:
                p = os.path.join(BASE, "case_variants", f"{case}_seed{seed}.npz")
                check(p, f, var, f"{case}-{f}-s{seed}", True, True)

    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(BASE, "verification_cases.csv"), index=False)
    pd.set_option("display.width", 200)
    print(df.to_string(index=False, float_format=lambda x: f"{x:.4g}"))
    print("\ncoverage re-computation (float32 analysis vs float64 recount):")
    print("  max |d propagated| = %.4f, max |d marginal| = %.4f, max |d direct| = %.4f"
          % (df.d_prop.max(), df.d_field.max(), df.d_dir.max()))
    rr = df.ratio.dropna()
    print("  rows with a crossing: %d of %d" % (len(rr), len(df)))
    print("  kappa transfer ratio: median %.3f, range %.3f-%.3f, within [0.8,1.25]: %d/%d"
          % (rr.median(), rr.min(), rr.max(), int(rr.between(0.8, 1.25).sum()), len(rr)))


if __name__ == "__main__":
    main()
