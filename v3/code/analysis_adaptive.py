
"""Adaptive-score controls (site-standardised RMS and MAD) on archived predictions.

Produces results/adaptive.csv with, per run x functional x alpha x method,
the propagated coverage, width and gap of the three interval constructions:
  pooled  : mu +- q(alpha)                     (constant width, the main rule)
  rms     : mu +- q_s sigma_j, sigma_j = RMS calibration residual at entry j
  mad     : mu +- q_s sigma_j, sigma_j = 1.4826 * median |e_ij - median e_j|
For the max the propagated interval is [max_j(mu_j - w_j), max_j(mu_j + w_j)];
for the mean it is mean(mu) +- mean(w).
"""
import argparse, json, math, os, glob
import numpy as np
import analysis_main as A


def scales(Ec):
    sig_rms = np.maximum(np.sqrt((Ec ** 2).mean(0)), 1e-12)
    med = np.median(Ec, axis=0)
    sig_mad = np.maximum(1.4826 * np.median(np.abs(Ec - med), axis=0), 1e-12)
    return {"rms": sig_rms, "mad": sig_mad}


def run(rdir, results_dir):
    info = json.load(open(os.path.join(results_dir, "runs", rdir + ".json")))
    target = info["target"]; pool = info.get("pool", 1)
    Ytr_raw, Yte_raw = A.raw_target(target, pool, info.get("data_dir", A.DEF_DATA))
    ym, ys = float(Ytr_raw.mean()), float(Ytr_raw.std() + 1e-8)
    Ytr = (Ytr_raw - ym) / ys; Yte = (Yte_raw - ym) / ys
    if "cal_idx" in info:
        cal = np.array(info["cal_idx"], dtype=int)
    else:
        _, _, cal = A.split_idx(len(Ytr), info.get("n_cal", 20000), info.get("n_val", 5000), info.get("split_seed", 0))
    pz = np.load(os.path.join(results_dir, "preds", rdir + ".npz"))
    muc, mut = pz["mu_cal"].astype(np.float64), pz["mu_test"].astype(np.float64)
    if "Y_cal" in pz and "Y_test" in pz:
        Yc, Yt = pz["Y_cal"].astype(np.float64), pz["Y_test"].astype(np.float64)
    else:
        Yc, Yt = Ytr[cal].astype(np.float64), Yte.astype(np.float64)
    Ec, Et = Yc - muc, Yt - mut
    sig = scales(Ec)
    rows = []
    for ftype in ("max", "mean"):
        yq_cal = Yc.max(1) if ftype == "max" else Yc.mean(1)
        muq_cal = muc.max(1) if ftype == "max" else muc.mean(1)
        yq_te = Yt.max(1) if ftype == "max" else Yt.mean(1)
        muq_te = mut.max(1) if ftype == "max" else mut.mean(1)
        q_q = A.cp_quantile(np.abs(yq_cal - muq_cal), A.ALPHA_Q)
        direct = float((np.abs(yq_te - muq_te) <= q_q).mean())
        for method in ("pooled", "rms", "mad"):
            for a in A.ALPHAS:
                q = A.cp_quantile(np.abs(Ec), a)
                if method == "pooled":
                    w = np.full(Ec.shape[1], q)
                else:
                    z = np.abs(Ec) / sig[method]
                    qs = A.cp_quantile(z, a)
                    w = qs * sig[method]
                lo = mut - w; hi = mut + w
                inside = (Yt >= lo) & (Yt <= hi)
                if ftype == "max":
                    prop = float(((Yt >= lo).all(1) & (Yt <= hi).all(1)).mean()) if False else float(
                        ((Yt.max(1) >= lo.max(1)) & (Yt.max(1) <= hi.max(1))).mean())
                    width = float((hi.max(1) - lo.max(1)).mean())
                else:
                    prop = float(((yq_te >= lo.mean(1)) & (yq_te <= hi.mean(1))).mean())
                    width = float((hi.mean(1) - lo.mean(1)).mean())
                rows.append(dict(run=rdir, arch=info["arch"], target=target, seed=info["seed"],
                                 functional=ftype, m=int(Ec.shape[1]), alpha=a, method=method,
                                 field_cov=float(inside.mean()), prop=prop, direct=direct,
                                 gap_pp=100 * (direct - prop), width=width,
                                 width_ratio=width / (2 * q_q)))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", action="append", required=True)
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"))
    a = ap.parse_args()
    rows = []
    for rd in a.results:
        for rj in sorted(glob.glob(os.path.join(rd, "runs", "*.json"))):
            rdir = os.path.splitext(os.path.basename(rj))[0]
            rows += run(rdir, rd)
            print("adaptive", rdir, flush=True)
    import csv, os as _os
    out = _os.path.join(a.out, "adaptive.csv")
    if rows:
        with open(out, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
        print("wrote", out, len(rows))


if __name__ == "__main__":
    main()
