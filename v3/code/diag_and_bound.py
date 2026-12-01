
"""Independent diagnostic + bound validation on the E1/E2 archived predictions.

Produces:
  out/diag.csv   : per (run, seed) measured vs calibration-only predicted coverage curve
                   and crossings (the calibration-only diagnostic of Section 4.11)
  out/mech.csv   : per (run, seed) pooled half-width, half-width at the governing entry,
                   propagated / joint coverage, shielded-entry bound and its slack
                   (the mechanism table of Section 4.9)

Run:  python diag_and_bound.py --results <E1 results dir> [--results <E2 dir>]
"""
import argparse, json, math, os, glob
import numpy as np

ALPHAS_EXT = [0.50, 0.40, 0.30, 0.25, 0.20, 0.15, 0.125, 0.10, 0.08, 0.07, 0.06, 0.05,
              0.04, 0.03, 0.02, 0.015, 0.01, 0.008, 0.006, 0.005, 0.003, 0.002,
              0.001, 5e-4, 2e-4, 1e-4]
ALPHA_Q = 0.10
TARGET = 1.0 - ALPHA_Q
DATA = os.environ.get("FEM_DATA", r"D:\Paper\FEM\04_prototype\cache")


def load_npz(name):
    return dict(np.load(os.path.join(DATA, name)))


def raw_target(target, pool):
    if target == "psi":
        d = load_npz("mechmnist_psi.npz")
        return d["train"].astype(np.float32), d["test"].astype(np.float32)
    d = load_npz("mechmnist_disp.npz")
    def poolf(Y, f):
        n = len(Y); h = 28 // f
        a = Y.reshape(n, h, f, h, f).mean(axis=(2, 4))
        return a.reshape(n, h * h).astype(np.float32)
    return poolf(d["y_train"], pool), poolf(d["y_test"], pool)


def fixed_split(n, n_cal, n_val, split_seed=0):
    idx = np.random.RandomState(split_seed).permutation(n)
    cal = idx[:n_cal]; pool = idx[n_cal:]
    val = pool[:n_val]; fit = pool[n_val:]
    return fit, val, cal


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


def kappa(a_star):
    if not np.isfinite(a_star) or a_star >= 1:
        return float("nan")
    return math.log(TARGET) / math.log(1 - a_star)


def predict_curve(Yc, muc, mut, alphas, rng, n_draw=None):
    """Calibration-only predicted propagated coverage of the maximum."""
    Ec = Yc - muc
    sig = np.maximum(np.sqrt((Ec ** 2).mean(0)), 1e-12)
    Z = Ec / sig
    Dprof = mut.max(1, keepdims=True) - mut
    idx = rng.integers(0, len(Z), size=Dprof.shape[0])
    e = sig[None, :] * Z[idx, :]
    D = (e - Dprof).max(1)
    out = {}
    for a in alphas:
        q = cp_quantile(np.abs(Ec), a)
        out[a] = float(((D <= q) & (D >= -q)).mean())
    return out


def analyse(results_dir, out_dir):
    runs = sorted(glob.glob(os.path.join(results_dir, "runs", "*.json")))
    rows_diag, rows_mech = [], []
    cache = {}
    for rj in runs:
        info = json.load(open(rj))
        rid = info["run_id"]; target = info["target"]; pool = info.get("pool", 1)
        key = (target, pool)
        if key not in cache:
            Ytr_raw, Yte_raw = raw_target(target, pool)
            ym, ys = float(Ytr_raw.mean()), float(Ytr_raw.std() + 1e-8)
            cache[key] = ((Ytr_raw - ym) / ys, (Yte_raw - ym) / ys, ym, ys)
        Ytr_n, Yte_n, ym, ys = cache[key]
        fit, val, cal = fixed_split(len(Ytr_n), 20000, 5000)
        Yc, Yt = Ytr_n[cal], Yte_n
        pz = np.load(os.path.join(results_dir, "preds", rid + ".npz"))
        muc, mut = pz["mu_cal"].astype(np.float64), pz["mu_test"].astype(np.float64)
        Ec, Et = Yc - muc, Yt - mut
        Dte = mut.max(1, keepdims=True) - mut
        # measured curve
        meas = {}
        for a in ALPHAS_EXT:
            q = cp_quantile(np.abs(Ec), a)
            D = (Et - Dte).max(1)
            meas[a] = float(((D <= q) & (D >= -q)).mean())
        rng = np.random.default_rng(12345)
        pred = predict_curve(Yc, muc, mut, ALPHAS_EXT, rng)
        am, ap = crossing(ALPHAS_EXT, [meas[a] for a in ALPHAS_EXT]), \
                 crossing(ALPHAS_EXT, [pred[a] for a in ALPHAS_EXT])
        mae = float(np.mean([abs(pred[a] - meas[a]) for a in ALPHAS_EXT]) * 100)
        rows_diag.append(dict(run=rid, arch=info["arch"], target=target, pool=pool,
                              seed=info["seed"], m=int(Ec.shape[1]),
                              alpha_meas=am, alpha_pred=ap,
                              ratio=(ap / am if (np.isfinite(am) and np.isfinite(ap) and am > 0) else np.nan),
                              p05_meas=meas[0.05], p05_pred=pred[0.05], mae_pp=mae,
                              kappa_meas=kappa(am), kappa_pred=kappa(ap)))
        # mechanism / bound
        a = 0.05
        q = cp_quantile(np.abs(Ec), a)
        qj = np.quantile(np.abs(Et), 1 - a, axis=0)
        D = (Et - Dte).max(1)
        p = float(((D <= q) & (D >= -q)).mean())
        cjoint = float((np.abs(Et) <= q).all(1).mean())
        ub_j = np.array([(Et[:, j] <= q + Dte[:, j]).mean() for j in range(Et.shape[1])])
        jmin = int(ub_j.argmin())
        hit = float((Yt.argmax(1) == mut.argmax(1)).mean())
        rows_mech.append(dict(run=rid, arch=info["arch"], target=target, pool=pool,
                              seed=info["seed"], m=int(Et.shape[1]), q_pool=q,
                              q_jstar=float(qj[jmin]), ratio=float(qj[jmin] / q),
                              p=p, c_joint=cjoint, ub=float(ub_j.min()),
                              ub_slack_pp=(float(ub_j.min()) - p) * 100,
                              argmin=jmin, hit_true_argmax=hit,
                              rmse=float(np.sqrt(((Et) ** 2).mean()))))
        print(rid, 'm=', Ec.shape[1], 'p05=%.3f pred=%.3f a*=%.5f/%.5f' % (meas[0.05], pred[0.05], am, ap), flush=True)
    import csv
    os.makedirs(out_dir, exist_ok=True)
    for name, rows in (("diag.csv", rows_diag), ("mech.csv", rows_mech)):
        if not rows:
            continue
        with open(os.path.join(out_dir, name), "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
        print("wrote", os.path.join(out_dir, name), len(rows))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", action="append", required=True)
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"))
    a = ap.parse_args()
    for rd in a.results:
        if os.path.isdir(os.path.join(rd, "runs")):
            analyse(rd, a.out)
