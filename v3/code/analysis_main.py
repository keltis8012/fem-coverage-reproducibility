
"""Main analysis of the v3 architecture-family predictions.

Reads E1/E2/E1b prediction archives and the Mechanical MNIST / Darcy data,
recomputes every coverage quantity used in the manuscript, and writes

  results/curves_long.csv    per run, functional, alpha: field/joint/prop/direct/width
  results/summary.csv        per arch x target x functional: alpha=0.05 metrics, alpha*, kappa
  results/model_quality.csv  per run: RMSE, R2, per-entry scale ratio

This is the reference implementation for the manuscript numbers. It is written
independently of the experiment scripts so that it can serve as their check.
"""
import argparse, json, math, os, glob
import numpy as np

ALPHAS = [0.08, 0.06, 0.05, 0.01, 1e-3, 5e-4, 1e-4]
EXT = [0.50, 0.40, 0.30, 0.25, 0.20, 0.15, 0.125, 0.10] + ALPHAS
ALPHA_Q = 0.10
TARGET = 1.0 - ALPHA_Q
DEF_DATA = os.environ.get("FEM_DATA", r"D:\Paper\FEM\04_prototype\cache")


def load_npz(name, data=DEF_DATA):
    return dict(np.load(os.path.join(data, name)))


def raw_target(target, pool, data=DEF_DATA):
    if target == "psi":
        d = load_npz("mechmnist_psi.npz", data)
        return d["train"].astype(np.float32), d["test"].astype(np.float32)
    if target == "darcy":
        d = load_npz("darcy32.npz", data)
        X, Y = d["X"], d["Y"]
        return Y[:6000], Y[6000:8000]  # overridden by runs json split if present
    d = load_npz("mechmnist_disp.npz", data)
    def poolf(Y, f):
        n = len(Y); h = 28 // f
        a = Y.reshape(n, h, f, h, f).mean(axis=(2, 4))
        return a.reshape(n, h * h).astype(np.float32)
    return poolf(d["y_train"], pool), poolf(d["y_test"], pool)


def split_idx(n, n_cal=20000, n_val=5000, seed=0):
    idx = np.random.RandomState(seed).permutation(n)
    return idx[n_cal + n_val:], idx[n_cal:n_cal + n_val], idx[:n_cal]


def cp_quantile(scores, alpha):
    s = np.sort(np.asarray(scores, dtype=np.float64).ravel()); n = s.size
    k = int(math.ceil((n + 1) * (1.0 - alpha)))
    return float("inf") if k > n else float(s[k - 1])


def crossing(alphas, ps, target=TARGET):
    pts = sorted(zip(alphas, ps), key=lambda t: -t[0])
    for (a1, p1), (a2, p2) in zip(pts, pts[1:]):
        if not (np.isfinite(p1) and np.isfinite(p2)):
            continue
        if (p1 - target) * (p2 - target) <= 0 and p1 != p2:
            x1, y1 = math.log(1 - a1), math.log(max(p1, 1e-300))
            x2, y2 = math.log(1 - a2), math.log(max(p2, 1e-300))
            t = (math.log(target) - y1) / (y2 - y1)
            return 1.0 - math.exp(x1 + t * (x2 - x1))
    return float("nan")


def kappa(a):
    return math.log(TARGET) / math.log(1 - a) if np.isfinite(a) and a < 1 else float("nan")


def ideal_alpha_star(m, alpha_q=ALPHA_Q):
    lo, hi = 1e-10, 0.5
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if (1 - mid / 2) ** m - (mid / 2) ** m > 1 - alpha_q:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def analyse_run(rdir, results_dir):
    info = json.load(open(os.path.join(results_dir, "runs", rdir + ".json")))
    target = info["target"]; pool = info.get("pool", 1); arch = info["arch"]; seed = info["seed"]
    Ytr_raw, Yte_raw = raw_target(target, pool, info.get("data_dir", DEF_DATA))
    ym, ys = float(Ytr_raw.mean()), float(Ytr_raw.std() + 1e-8)
    Ytr = (Ytr_raw - ym) / ys; Yte = (Yte_raw - ym) / ys
    if "cal_idx" in info:
        cal = np.array(info["cal_idx"], dtype=int)
    else:
        _, _, cal = split_idx(len(Ytr), info.get("n_cal", 20000), info.get("n_val", 5000), info.get("split_seed", 0))
    Yc = Ytr[cal].astype(np.float64)
    pz_path = os.path.join(results_dir, "preds", rdir + ".npz")
    if not os.path.exists(pz_path):
        return None, None
    try:
        pz = np.load(pz_path)
        _ = pz["mu_cal"]
    except Exception as e:
        print("SKIP corrupt", rdir, repr(e)[:80], flush=True)
        return None, None
    muc, mut = pz["mu_cal"].astype(np.float64), pz["mu_test"].astype(np.float64)
    if "Y_cal" in pz and "Y_test" in pz:
        Yc = pz["Y_cal"].astype(np.float64); Yt = pz["Y_test"].astype(np.float64)
    else:
        Yt = Yte.astype(np.float64)
    Ec, Et = Yc - muc, Yt - mut
    Dte = mut.max(1, keepdims=True) - mut
    rows = []
    for ftype in ("max", "mean"):
        if ftype == "max":
            D = (Et - Dte).max(1)
            yq_te = Yt.max(1); muq_te = mut.max(1)
            yq_cal = Yc.max(1); muq_cal = muc.max(1)
        else:
            D = Et.mean(1)
            yq_te = Yt.mean(1); muq_te = mut.mean(1)
            yq_cal = Yc.mean(1); muq_cal = muc.mean(1)
        q_q = cp_quantile(np.abs(yq_cal - muq_cal), ALPHA_Q)
        direct = float((np.abs(yq_te - muq_te) <= q_q).mean())
        for a in EXT:
            q = cp_quantile(np.abs(Ec), a)
            inside = (np.abs(Et) <= q)
            row = dict(run=rdir, arch=arch, target=target, seed=seed, pool=pool,
                       functional=ftype, m=int(Ec.shape[1]), alpha=a,
                       field_cov=float(inside.mean()),
                       joint=float(inside.all(1).mean()),
                       prop=float(((D <= q) & (D >= -q)).mean()),
                       direct=direct, direct_width=float(2 * q_q),
                       prop_width=(float(2 * q) if ftype == "max" else float(2 * q)))
            row["width_ratio"] = row["prop_width"] / row["direct_width"]
            row["gap_pp"] = 100 * (direct - row["prop"])
            rows.append(row)
    # model quality
    qq = dict(run=rdir, arch=arch, target=target, seed=seed, m=int(Ec.shape[1]),
              rmse=float(np.sqrt((Et ** 2).mean())),
              r2=float(1 - (Et ** 2).mean() / (Yt ** 2).mean()),
              sigma_ratio=float(np.sqrt((Ec ** 2).mean(0)).max() / np.sqrt((Ec ** 2).mean())),
              n=int(Et.shape[0]))
    return rows, qq


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", action="append", required=True)
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    all_rows, all_q = [], []
    for rd in a.results:
        for rj in sorted(glob.glob(os.path.join(rd, "runs", "*.json"))):
            rdir = os.path.splitext(os.path.basename(rj))[0]
            rows, q = analyse_run(rdir, rd)
            if rows is None:
                continue
            all_rows += rows; all_q.append(q)
            print('analysed', rdir, flush=True)
    import csv
    def write(name, rows):
        if not rows: return
        with open(os.path.join(a.out, name), "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
        print('wrote', name, len(rows))
    write("curves_long.csv", all_rows)
    write("model_quality.csv", all_q)
    # summary per arch/target/functional
    summ = []
    keys = sorted(set((r["arch"], r["target"], r["functional"]) for r in all_rows))
    for arch, target, ftype in keys:
        sel = [r for r in all_rows if (r["arch"], r["target"], r["functional"]) == (arch, target, ftype)]
        if not sel: continue
        m = sel[0]["m"]
        a05 = [r for r in sel if abs(r["alpha"] - 0.05) < 1e-12]
        a_star = []
        for seed in sorted(set(r["seed"] for r in sel)):
            cur = sorted([r for r in sel if r["seed"] == seed], key=lambda r: -r["alpha"])
            a_star.append(crossing([r["alpha"] for r in cur], [r["prop"] for r in cur]))
        a_star = np.array(a_star, dtype=float)
        ok = np.isfinite(a_star)
        summ.append(dict(arch=arch, target=target, functional=ftype, m=m, n_seeds=len(a_star),
                         prop05=float(np.mean([r["prop"] for r in a05])),
                         prop05_sd=float(np.std([r["prop"] for r in a05], ddof=1)) if len(a05) > 1 else 0.0,
                         direct05=float(np.mean([r["direct"] for r in a05])),
                         gap05=float(np.mean([r["gap_pp"] for r in a05])),
                         gap05_sd=float(np.std([r["gap_pp"] for r in a05], ddof=1)) if len(a05) > 1 else 0.0,
                         width05=float(np.mean([r["width_ratio"] for r in a05])),
                         width05_sd=float(np.std([r["width_ratio"] for r in a05], ddof=1)) if len(a05) > 1 else 0.0,
                         alpha_star=float(np.nanmean(a_star)) if ok.any() else float("nan"),
                         alpha_star_sd=float(np.nanstd(a_star, ddof=1)) if ok.sum() > 1 else float("nan"),
                         kappa=float(kappa(np.nanmean(a_star))) if ok.any() else float("nan"),
                         kappa_mean_seed=float(np.nanmean([kappa(x) for x in a_star])) if ok.any() else float("nan"),
                         kappa_ideal=float(kappa(ideal_alpha_star(m))),
                         crossing_frac=float(ok.mean())))
    write("summary.csv", summ)


if __name__ == "__main__":
    main()
