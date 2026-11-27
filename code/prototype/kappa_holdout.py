# -*- coding: utf-8 -*-
"""Out-of-sample test of the effective-count predictor.

kappa is estimated from CALIBRATION data only: for each field level alpha the
calibration set gives the joint coverage p(alpha) = P(all units inside mu +- q(alpha)),
and kappa(alpha) = ln p / ln(1 - alpha).  The crossing that the test set would show is
then predicted as  alpha* = 1 - (1 - alpha_Q)^(1/kappa),  with kappa taken at a level
away from the crossing.  The prediction is compared with the crossing measured on the
held-out test set.  No test quantity enters the prediction.
"""
import os, json
import numpy as np
import pandas as pd

BASE = r"D:\Paper\FEM\04_prototype\results"
ALPHA_Q = 0.10
GRID = [0.08, 0.06, 0.05, 0.01, 1e-3, 5e-4, 1e-4]
ALPHA_REF = 0.05          # level at which kappa is read off the calibration set


def cp_q(scores, alpha):
    s = np.sort(np.asarray(scores).ravel()); n = len(s)
    k = int(np.ceil((n + 1) * (1 - alpha)))
    return float("inf") if k > n else float(s[k - 1])


def functional(Y, name):
    if name == "max":
        return Y.max(1)
    if name == "mean":
        return Y.mean(1)
    if name == "p90":
        return np.quantile(Y, 0.90, axis=1)
    raise ValueError(name)


def crossing(alphas, cov, target=1 - ALPHA_Q):
    """Interpolate in log10(alpha) where coverage crosses the target."""
    a = np.asarray(alphas, float); c = np.asarray(cov, float)
    order = np.argsort(np.log10(a))
    la, c = np.log10(a)[order], c[order]
    for i in range(len(la) - 1):
        if (c[i] - target) * (c[i + 1] - target) <= 0 and c[i] != c[i + 1]:
            t = (target - c[i]) / (c[i + 1] - c[i])
            return 10 ** (la[i] + t * (la[i + 1] - la[i]))
    return np.nan


def corr_meff(R):
    """Effective count from the calibration residual correlation (design effect)."""
    Rc = R - R.mean(0, keepdims=True)
    sd = Rc.std(0) + 1e-12
    Z = Rc / sd
    C = np.corrcoef(Z, rowvar=False)
    m = C.shape[0]
    off = (C.sum() - np.trace(C)) / (m * (m - 1))
    return m / (1 + (m - 1) * max(off, 1e-6)), off


def analyse(npz_path, func, tag):
    d = np.load(npz_path)
    mu_c, Y_c, mu_t, Y_t = d["mu_cal"], d["Y_cal"], d["mu_te"], d["Y_te"]
    res = np.abs(Y_c - mu_c)
    rows = []
    for a in GRID:
        q = cp_q(res, a)
        lo_c, hi_c = mu_c - q, mu_c + q
        # propagated functional coverage ON THE CALIBRATION SET (no test data)
        yq_c, lq_c, hq_c = functional(Y_c, func), functional(lo_c, func), functional(hi_c, func)
        p_func = float(((yq_c >= lq_c) & (yq_c <= hq_c)).mean())
        p_all = float(((Y_c >= lo_c) & (Y_c <= hi_c)).all(1).mean())
        lo_t, hi_t = mu_t - q, mu_t + q
        yq, lq, hq = functional(Y_t, func), functional(lo_t, func), functional(hi_t, func)
        cov = float(((yq >= lq) & (yq <= hq)).mean())
        rows.append(dict(tag=tag, alpha=a, p_func_cal=p_func, p_all_cal=p_all, cov_test=cov,
                         k_func=(np.log(p_func) / np.log(1 - a)) if 0 < p_func < 1 else np.nan,
                         k_all=(np.log(p_all) / np.log(1 - a)) if 0 < p_all < 1 else np.nan))
    df = pd.DataFrame(rows)
    a_test = crossing(df.alpha.values, df.cov_test.values)
    k_func = df.loc[df.alpha == ALPHA_REF, "k_func"].iloc[0]
    a_pred = 1 - (1 - ALPHA_Q) ** (1 / k_func) if k_func > 0 else np.nan
    meff, rho = corr_meff(res)
    a_pred_corr = 1 - (1 - ALPHA_Q) ** (1 / meff)
    return dict(tag=tag, functional=func, kappa_func_cal=float(k_func),
                alpha_pred_cal=float(a_pred), alpha_test=float(a_test),
                ratio_cal=float(a_pred / a_test) if np.isfinite(a_test) and a_test > 0 else np.nan,
                meff_corr=float(meff), rho_bar=float(rho), alpha_pred_corr=float(a_pred_corr),
                ratio_corr=float(a_pred_corr / a_test) if np.isfinite(a_test) and a_test > 0 else np.nan,
                cov_at_005=float(df.loc[df.alpha == 0.05, "cov_test"].iloc[0]))


def main():
    jobs = []
    for seed in range(5):
        jobs.append((os.path.join(BASE, "case_mnist", f"psi_seed{seed}.npz"), "max", f"mnist-max-s{seed}"))
        jobs.append((os.path.join(BASE, "case_mnist", f"psi_seed{seed}.npz"), "mean", f"mnist-mean-s{seed}"))
        for case in ["confined", "equibiaxial", "shear"]:
            for func in ["max", "mean"]:
                jobs.append((os.path.join(BASE, "case_variants", f"{case}_seed{seed}.npz"),
                             func, f"{case}-{func}-s{seed}"))
        for func in ["max", "mean", "p90"]:
            jobs.append((os.path.join(BASE, "case_darcy", f"pred_seed{seed}.npz"),
                         func, f"darcy-{func}-s{seed}"))
    rows = []
    for path, func, tag in jobs:
        if not os.path.exists(path):
            continue
        rows.append(analyse(path, func, tag))
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(BASE, "kappa_holdout.csv"), index=False)
    print(df.to_string(index=False, float_format=lambda x: f"{x:.4g}"))


if __name__ == "__main__":
    main()
