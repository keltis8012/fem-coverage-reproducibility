
"""Generate the v3 manuscript figures from the archived analysis CSVs.

Every figure is regenerated from results/out/*.csv (analysis_main.py,
analysis_adaptive.py, diag_and_bound.py) and from the E3/E4/E6 result CSVs.
Usage:  python make_figs.py [--only fig03 fig05]
"""
import argparse, csv, glob, math, os
from collections import defaultdict

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
V3 = os.path.dirname(HERE)
FIGS = os.path.join(V3, "figs")
E1 = os.path.join(V3, "..", "..", "04_prototype", "v3_experiments", "E1_arch", "results")
E2 = os.path.join(V3, "..", "..", "04_prototype", "v3_experiments", "E2_resolution", "results")
E1B = os.path.join(V3, "..", "..", "04_prototype", "v3_experiments", "E1b_ext", "results")
E3 = os.path.join(V3, "..", "..", "04_prototype", "v3_experiments", "E3_localindex", "results_v3")
E4 = os.path.join(V3, "..", "..", "04_prototype", "v3_experiments", "E4_fe_case", "results")
E6 = os.path.join(V3, "..", "..", "04_prototype", "v3_experiments", "E6_stats", "results_v3")

C = dict(blue="#1f4e79", red="#b2182b", green="#2166ac", orange="#d6604d",
         purple="#5aae61", grey="#666666", gold="#e08214", teal="#35978f")
plt.rcParams.update({
    "font.size": 8, "axes.titlesize": 8, "axes.labelsize": 8,
    "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 7,
    "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
    "xtick.major.size": 2.5, "ytick.major.size": 2.5,
    "lines.linewidth": 1.1, "lines.markersize": 3.2,
    "figure.dpi": 300, "savefig.bbox": "tight", "savefig.pad_inches": 0.02,
    "axes.spines.top": False, "axes.spines.right": False,
    "legend.frameon": False,
})


def read_csv(path):
    if not os.path.exists(path):
        print("MISSING", path)
        return []
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _fl(x):
    try:
        return float(x)
    except Exception:
        return float("nan")


def fl(x):
    try:
        return float(x)
    except Exception:
        return float("nan")


def panel(ax, tag):
    ax.text(-0.14, 1.04, tag, transform=ax.transAxes, fontsize=9, fontweight="bold", va="bottom")


def save(fig, name):
    os.makedirs(FIGS, exist_ok=True)
    p = os.path.join(FIGS, name + ".pdf")
    fig.savefig(p)
    fig.savefig(p.replace(".pdf", ".png"))
    plt.close(fig)
    print("wrote", p)


def load_main():
    rows = read_csv(os.path.join(OUT, "curves_long.csv"))
    for r in rows:
        for k in ("alpha", "field_cov", "joint", "prop", "direct", "width_ratio", "gap_pp"):
            r[k] = fl(r[k])
    return rows


def group(rows, keys):
    d = defaultdict(list)
    for r in rows:
        d[tuple(r[k] for k in keys)].append(r)
    return d


def mean_sd(vals):
    v = np.array(vals, float)
    return float(np.nanmean(v)), float(np.nanstd(v, ddof=1)) if len(v) > 1 else 0.0


# --------------------------------------------------------------------------- #
def fig02_calibration(rows):
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 2.5))
    nom = np.array([1 - a for a in sorted(set(r["alpha"] for r in rows))])
    ax = axes[0]
    alphas = sorted(set(r["alpha"] for r in rows))
    for tgt, c, lab in (("psi", C["blue"], "psi model"), ("dispY", C["red"], "displacement model")):
        xs, ys = [], []
        for a in alphas:
            sel = [r for r in rows if r["target"] == tgt and abs(r["alpha"] - a) < 1e-12]
            if not sel:
                continue
            m, _ = mean_sd([r["field_cov"] for r in sel])
            xs.append(a); ys.append(m)
        ax.plot(xs, ys, "o-", color=c, label=lab, ms=3.2)
    aa = np.array([1e-4, 0.09])
    ax.plot(aa, 1 - aa, "--", color="#999999", lw=0.8, label="nominal")
    ax.set_xscale("log"); ax.invert_xaxis(); ax.set_xlim(0.09, 8e-5)
    ax.set_xlabel("field level $\\alpha$ (tighter to the right)"); ax.set_ylabel("empirical coverage")
    ax.legend(loc="lower left"); panel(ax, "(a)")
    ax = axes[1]
    for tgt, c, lab in (("psi", C["blue"], "psi"), ("dispY", C["red"], "disp")):
        xs, ys = [], []
        for a in alphas:
            sel = [r for r in rows if r["target"] == tgt and abs(r["alpha"] - a) < 1e-12]
            if not sel: continue
            m, _ = mean_sd([r["field_cov"] for r in sel])
            xs.append(a); ys.append(100 * (m - (1 - a)))
        ax.plot(xs, ys, "o-", color=c, label=lab, ms=3.2)
    ax.axhline(0, color="#999999", lw=0.8)
    ax.axhspan(-0.6, 0.6, color="#dddddd", alpha=0.5, lw=0)
    ax.set_xscale("log"); ax.invert_xaxis(); ax.set_xlim(0.09, 8e-5)
    ax.set_xlabel("field level $\\alpha$ (tighter to the right)"); ax.set_ylabel("deviation (pp)")
    ax.legend(loc="lower left"); panel(ax, "(b)")
    fig.tight_layout(); save(fig, "fig02_calibration")


def fig03_curves(rows):
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 2.6))
    ax = axes[0]
    for tgt, c, lab in (("psi", C["blue"], "max over loading steps (psi)"),
                        ("dispY", C["red"], "max over sites (dispY)")):
        xs, ms, los, his = [], [], [], []
        for a in sorted(set(r["alpha"] for r in rows), reverse=True):
            sel = [r for r in rows if r["target"] == tgt and r["functional"] == "max" and abs(r["alpha"] - a) < 1e-12]
            if not sel: continue
            m, s = mean_sd([r["prop"] for r in sel])
            xs.append(a); ms.append(m)
            los.append(m - s); his.append(m + s)
        ax.plot(xs, ms, "o-", color=c, label=lab)
        ax.fill_between(xs, los, his, color=c, alpha=0.18, lw=0)
    ax.axhline(0.90, ls="--", color="#444444", lw=0.8)
    ax.set_xscale("log"); ax.invert_xaxis(); ax.set_xlim(0.6, 1.2e-4)
    ax.set_xlabel("field level $\\alpha$ (tighter to the right)")
    ax.set_ylabel("coverage of the maximum")
    ax.legend(loc="upper left"); panel(ax, "(a)")
    ax = axes[1]
    sel = [r for r in rows if r["target"] == "psi" and r["functional"] == "max"]
    for seed in sorted(set(r["seed"] for r in sel)):
        cur = sorted([r for r in sel if r["seed"] == seed], key=lambda r: -r["alpha"])
        xs = [r["alpha"] for r in cur]; ys = [r["prop"] for r in cur]
        ax.plot(xs, ys, "-", color=C["blue"], alpha=0.35, lw=0.8)
        for r1, r2 in zip(cur, cur[1:]):
            a1, p1, a2, p2 = r1["alpha"], r1["prop"], r2["alpha"], r2["prop"]
            if (p1 - 0.9) * (p2 - 0.9) <= 0 and p1 != p2:
                t = (0.9 - p1) / (p2 - p1)
                ax.plot(a1 + t * (a2 - a1), 0.9, "|", color=C["red"], ms=7, mew=1.1)
    ax.axhline(0.90, ls="--", color="#444444", lw=0.8)
    ax.set_xscale("log"); ax.invert_xaxis(); ax.set_xlim(3e-2, 7e-3)
    ax.set_xlabel("$\\alpha$ (zoom on the crossing)"); ax.set_ylabel("coverage of the maximum")
    panel(ax, "(b)")
    fig.tight_layout(); save(fig, "fig03_coverage_crossing")


def fig05_width(rows):
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 2.6))
    ax = axes[0]
    styles = [("psi", "max", C["blue"], "max psi"), ("dispY", "max", C["red"], "max dispY"),
              ("psi", "mean", C["green"], "mean psi"), ("dispY", "mean", C["orange"], "mean dispY")]
    for tgt, f, c, lab in styles:
        xs, ms, ss = [], [], []
        for a in sorted(set(r["alpha"] for r in rows)):
            sel = [r for r in rows if r["target"] == tgt and r["functional"] == f and abs(r["alpha"] - a) < 1e-12]
            if not sel: continue
            m, s = mean_sd([r["width_ratio"] for r in sel])
            xs.append(a); ms.append(m); ss.append(s)
        ax.errorbar(xs, ms, yerr=ss, fmt="o-", color=c, label=lab, capsize=1.5, elinewidth=0.7)
    ax.axhline(1.0, ls="--", color="#444444", lw=0.8)
    ax.set_xscale("log"); ax.invert_xaxis(); ax.set_xlim(0.09, 8e-5); ax.set_xlabel("field level $\\alpha$ (tighter to the right)"); ax.set_ylabel("width ratio (propagated / direct)")
    ax.legend(loc="upper right", ncol=2); panel(ax, "(a)")
    ax = axes[1]
    for tgt, c, lab in (("psi", C["blue"], "max psi"), ("dispY", C["red"], "max dispY")):
        xs, ys = [], []
        for a in sorted(set(r["alpha"] for r in rows)):
            sel = [r for r in rows if r["target"] == tgt and r["functional"] == "max" and abs(r["alpha"] - a) < 1e-12]
            if not sel: continue
            xs.append(np.mean([r["width_ratio"] for r in sel])); ys.append(np.mean([r["prop"] for r in sel]))
        ax.plot(xs, ys, "o-", color=c, label=lab)
    ax.axhline(0.90, ls="--", color="#444444", lw=0.8)
    ax.set_xlabel("width ratio"); ax.set_ylabel("coverage of the maximum")
    ax.legend(loc="lower right"); panel(ax, "(b)")
    fig.tight_layout(); save(fig, "fig05_width_frontier")


def fig06_twodef(rows):
    fig, ax = plt.subplots(figsize=(3.4, 2.6))
    sel = [r for r in rows if r["target"] == "dispY" and r["functional"] == "max"]
    for key, c, lab in (("prop", C["blue"], "QoI, propagated"), ("joint", C["orange"], "simultaneous, all sites")):
        xs, ms, ss = [], [], []
        for a in sorted(set(r["alpha"] for r in sel), reverse=True):
            v = [r[key] for r in sel if abs(r["alpha"] - a) < 1e-12]
            m, s = mean_sd(v); xs.append(a); ms.append(m); ss.append(s)
        ax.plot(xs, ms, "o-", color=c, label=lab)
        ax.fill_between(xs, np.array(ms) - ss, np.array(ms) + ss, color=c, alpha=0.18, lw=0)
    ax.axhline(0.90, ls="--", color="#444444", lw=0.8)
    ax.set_xscale("log"); ax.invert_xaxis(); ax.set_xlim(0.09, 8e-5); ax.set_xlabel("field level $\\alpha$ (tighter to the right)"); ax.set_ylabel("coverage")
    ax.legend(loc="center right"); fig.tight_layout(); save(fig, "fig06_two_definitions")


def fig07_kappa(rows):
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 2.6))
    ax = axes[0]
    sel = [r for r in rows if r["target"] == "psi" and r["functional"] == "max"]
    xs, ms, ss = [], [], []
    for a in sorted(set(r["alpha"] for r in sel), reverse=True):
        v = [math.log(r["prop"]) / math.log(1 - r["alpha"]) for r in sel if abs(r["alpha"] - a) < 1e-12 and 0 < r["prop"] < 0.999]
        if not v: continue
        m, s = mean_sd(v); xs.append(a); ms.append(m); ss.append(s)
    ax.errorbar(xs, ms, yerr=ss, fmt="o-", color=C["blue"], capsize=1.5)
    kref = 6.4736
    ax.axhline(kref, ls="--", color=C["red"], lw=0.9, label="$\\kappa_{\\rm ideal}=6.47$")
    ax.set_xscale("log"); ax.invert_xaxis(); ax.set_xlim(0.09, 8e-5); ax.set_xlabel("field level $\\alpha$ (tighter to the right)"); ax.set_ylabel("$m_{\\rm eff}(\\alpha)$")
    ax.legend(loc="lower right"); panel(ax, "(a)")
    ax = axes[1]
    sel = [r for r in rows if r["target"] == "dispY" and r["functional"] == "max"]
    xs, ms, ss = [], [], []
    for a in sorted(set(r["alpha"] for r in sel), reverse=True):
        v = [math.log(r["prop"]) / math.log(1 - r["alpha"]) for r in sel if abs(r["alpha"] - a) < 1e-12 and 0 < r["prop"] < 0.999]
        if not v: continue
        m, s = mean_sd(v); xs.append(a); ms.append(m); ss.append(s)
    if xs:
        ax.errorbar(xs, ms, yerr=ss, fmt="o-", color=C["red"], capsize=1.5)
        ax.set_xscale("log"); ax.invert_xaxis(); ax.set_xlim(0.09, 8e-5); ax.set_xlabel("field level $\\alpha$ (tighter to the right)"); ax.set_ylabel("$m_{\\rm eff}(\\alpha)$")
    else:
        ax.text(0.5, 0.5, "no level below the saturation cut", ha="center", va="center", transform=ax.transAxes)
    panel(ax, "(b)")
    fig.tight_layout(); save(fig, "fig07_kappa")


def fig08_arch(rows):
    archs = sorted(set(r["arch"] for r in rows))
    cmap = [C["blue"], C["red"], C["green"], C["orange"], C["purple"], C["teal"]]
    fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.6), gridspec_kw={"width_ratios": [1, 1, 0.9]})
    for k, (tgt, ax) in enumerate((("psi", axes[0]), ("dispY", axes[1]))):
        for i, a_ in enumerate(archs):
            sel = [r for r in rows if r["target"] == tgt and r["functional"] == "max" and r["arch"] == a_]
            if not sel: continue
            xs, ms = [], []
            for al in sorted(set(r["alpha"] for r in sel), reverse=True):
                v = [r["prop"] for r in sel if abs(r["alpha"] - al) < 1e-12]
                xs.append(al); ms.append(np.mean(v))
            ax.plot(xs, ms, "o-", color=cmap[i % len(cmap)], label=a_.replace("A", "").replace("_", " "), ms=2.4)
        ax.axhline(0.90, ls="--", color="#444444", lw=0.8)
        ax.set_xscale("log"); ax.invert_xaxis(); ax.set_xlim(0.09, 8e-5)
        ax.set_xlabel("field level $\\alpha$ (tighter to the right)")
        ax.set_ylabel("coverage of the maximum")
        ax.set_ylim(0.86, 1.005) if tgt == "dispY" else ax.set_ylim(0.0, 1.02)
        ax.set_title("psi axis" if tgt == "psi" else "dispY axis", fontsize=8)
        panel(ax, "(a)" if tgt == "psi" else "(b)")
    ax = axes[2]
    q = read_csv(os.path.join(OUT, "model_quality.csv"))
    ss = read_csv(os.path.join(OUT, "summary.csv"))
    import statistics as _st
    for i, a_ in enumerate(archs):
        for tgt, mk in (("psi", "o"), ("dispY", "s")):
            rm = [_fl(x["rmse"]) for x in q if x["arch"] == a_ and x["target"] == tgt]
            g = [x for x in ss if x["arch"] == a_ and x["target"] == tgt and x["functional"] == "max"]
            if not rm or not g: continue
            ax.plot(_st.mean(rm), _fl(g[0]["gap05"]), mk, color=cmap[i % len(cmap)], ms=4.5,
                    markeredgecolor="white", markeredgewidth=0.4)
    ax.axhline(0, color="#999999", lw=0.6)
    ax.set_xscale("log"); ax.set_xlabel("test RMSE (standardised)")
    ax.set_ylabel("gap at $\\alpha=0.05$ (pp)")
    from matplotlib.lines import Line2D
    ax.legend(handles=[Line2D([], [], marker="o", ls="", color="#444444", label="psi"),
                       Line2D([], [], marker="s", ls="", color="#444444", label="dispY")],
              loc="center right", handletextpad=0.2)
    axes[0].legend(loc="lower right", ncol=1, handlelength=1.3)
    panel(ax, "(c)")
    fig.tight_layout(); save(fig, "fig08_architecture")


def fig14_uncertainty():
    rows = read_csv(os.path.join(E6, "e6_gap_ci.csv"))
    if not rows:
        rows = read_csv(os.path.join(OUT, "gap_ci.csv"))
    if not rows:
        print("no gap CI csv; skipping fig14"); return
    cases = []
    for r in rows:
        c = r.get("case") or r.get("run") or ""
        if c and c not in cases:
            cases.append(c)
    fig, ax = plt.subplots(figsize=(3.6, 2.5))
    for i, c in enumerate(cases):
        sel = [r for r in rows if (r.get("case") or r.get("run")) == c]
        r = sel[0]
        pt = fl(r.get("gap", r.get("gap_pp", "nan")))
        lo, hi = fl(r.get("test_lo", r.get("ci_lo", "nan"))), fl(r.get("test_hi", r.get("ci_hi", "nan")))
        lo2, hi2 = fl(r.get("total_lo", "nan")), fl(r.get("total_hi", "nan"))
        ax.plot([lo2, hi2], [i, i], "-", color="#333333", lw=1.0)
        ax.plot([lo, hi], [i, i], "-", color=C["red"], lw=2.2)
        ax.plot(pt, i, "o", color="#333333", ms=3)
    ax.axvline(0, ls=":", color="#999999", lw=0.8)
    ax.set_yticks(range(len(cases))); ax.set_yticklabels(cases)
    ax.set_xlabel("coverage gap (pp)")
    fig.tight_layout(); save(fig, "fig14_uncertainty")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", default=None)
    a = ap.parse_args()
    rows = load_main()
    want = set(a.only) if a.only else None

    def run(name, fn):
        if want is None or name in want:
            try:
                fn(rows) if fn.__code__.co_argcount else fn()
            except Exception as e:
                print("FAILED", name, repr(e))
    run("fig02_calibration", fig02_calibration)
    run("fig03_coverage_crossing", fig03_curves)
    run("fig05_width_frontier", fig05_width)
    run("fig06_two_definitions", fig06_twodef)
    run("fig07_kappa", fig07_kappa)
    run("fig08_architecture", fig08_arch)
    run("fig14_uncertainty", fig14_uncertainty)


if __name__ == "__main__":
    main()
