
"""Journal-style redraw of the composite figures (09, 10, 11, 12, 14).

All panels are drawn natively from the archived result tables so that fonts,
line widths and panel tags match the rest of the paper.
"""
import csv, math, os, statistics as st
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

def _first(*ps):
    for _p in ps:
        if os.path.exists(_p):
            return _p
    return ps[0]



HERE = os.path.dirname(os.path.abspath(__file__))
V3 = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(V3, "..", ".."))
FIG = os.path.join(V3, "figs")
E = os.path.join(ROOT, "04_prototype", "v3_experiments")
E2DIR = _first(os.path.join(V3, "results", "e2"), os.path.join(E, "E2_resolution", "results"))
E3DIR = _first(os.path.join(V3, "results", "e3_v3"), os.path.join(E, "E3_localindex", "results_v3"))
E1BDIR = _first(os.path.join(V3, "results", "e1b"), os.path.join(E, "E1b_ext", "results"))
E4DIR = _first(os.path.join(V3, "results", "e4"), os.path.join(E, "E4_fe_case", "results"))
E6DIR = _first(os.path.join(V3, "results", "e6_v3"), os.path.join(E, "E6_stats", "results_v3"))

C = dict(blue="#1f4e79", red="#b2182b", green="#2166ac", orange="#d6604d",
         purple="#5aae61", grey="#666666", gold="#e08214", teal="#35978f")
plt.rcParams.update({
    "font.size": 8.5, "axes.titlesize": 8.5, "axes.labelsize": 8.5,
    "xtick.labelsize": 7.5, "ytick.labelsize": 7.5, "legend.fontsize": 7.5,
    "axes.linewidth": 0.6, "legend.frameon": False,
    "lines.linewidth": 1.0, "lines.markersize": 3.0,
    "axes.spines.top": False, "axes.spines.right": False,
    "savefig.bbox": "tight", "savefig.dpi": 300, "savefig.pad_inches": 0.02,
})


def rd(p):
    if not os.path.exists(p):
        print("MISSING", p)
        return []
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def fl(x):
    try:
        return float(x)
    except Exception:
        return float("nan")


def tag(ax, s):
    ax.text(-0.16, 1.04, s, transform=ax.transAxes, fontsize=9, fontweight="bold", va="bottom")


def save(fig, name):
    fig.savefig(os.path.join(FIG, name + ".pdf"))
    fig.savefig(os.path.join(FIG, name + ".png"))
    plt.close(fig)
    print("wrote", name)


def group(rows, key):
    d = {}
    for r in rows:
        d.setdefault(r[key], []).append(r)
    return d


# ---------------------------------------------------------------- fig 09
def fig09():
    e2 = rd(os.path.join(E2DIR, "metrics.csv"))
    fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.4), gridspec_kw={"width_ratios": [0.85, 1.0, 1.0]})
    # (a) gap vs m
    ax = axes[0]
    for arch, c, lab in (("A1_MLP", C["blue"], "MLP"), ("A2_CNN", C["red"], "CNN")):
        ms, gs, es = [], [], []
        for mm in (784, 196, 49):
            v = [fl(r["gap_pp_max"]) for r in e2 if r["panel"] == "dispy_resolution" and r["arch"] == arch
                 and r["m"] == str(mm) and abs(fl(r["alpha_field"]) - 0.05) < 1e-9]
            if v:
                ms.append(mm); gs.append(st.mean(v)); es.append(st.stdev(v) if len(v) > 1 else 0)
        ax.errorbar(ms, gs, yerr=es, fmt="o-", color=c, label=lab, capsize=1.5)
    ax.set_xscale("log"); ax.invert_xaxis()
    ax.set_xticks([784, 196, 49]); ax.set_xticklabels(["784", "196", "49"])
    ax.axhline(0, color="#999999", lw=0.6)
    ax.set_xlabel("entries $m$"); ax.set_ylabel("gap at $\\alpha=0.05$ (pp)")
    ax.legend(loc="upper right"); tag(ax, "(a)")
    # (b) coverage vs alpha at three resolutions (MLP)
    ax = axes[1]
    for mm, c, lab in ((784, C["blue"], "784"), (196, C["green"], "196"), (49, C["orange"], "49")):
        aa, pp, jj = [], [], []
        for r in e2:
            if r["panel"] == "dispy_resolution" and r["arch"] == "A1_MLP" and r["m"] == str(mm):
                aa.append(fl(r["alpha_field"])); pp.append(fl(r["cov_qoi_prop_max"])); jj.append(fl(r["cov_simul"]))
        if aa:
            order = np.argsort(aa)
            aa = np.array(aa)[order]; pp = np.array(pp)[order]; jj = np.array(jj)[order]
            ax.plot(aa, pp, "o-", color=c, label="prop. $m=%d$" % mm, ms=2.4)
            ax.plot(aa, jj, "s--", color=c, alpha=0.65, ms=2.0, lw=0.7)
    ax.axhline(0.90, color="#444444", ls=":", lw=0.8)
    ax.set_xscale("log"); ax.invert_xaxis(); ax.set_ylim(-0.02, 1.02)
    ax.set_xlabel("field level $\\alpha$"); ax.set_ylabel("coverage")
    ax.legend(loc="lower right", ncol=1, handlelength=1.0); tag(ax, "(b)")
    # (c) psi thinning
    ax = axes[2]
    for mm, c, lab in ((13, C["blue"], "$m=13$"), (7, C["red"], "$m=7$")):
        aa, pp = [], []
        for r in e2:
            if r["panel"] == "psi_axis" and r["arch"] == "A1_MLP" and r["m"] == str(mm):
                aa.append(fl(r["alpha_field"])); pp.append(fl(r["cov_qoi_prop_max"]))
        if aa:
            order = np.argsort(aa)
            ax.plot(np.array(aa)[order], np.array(pp)[order], "o-", color=c, label=lab, ms=2.4)
    ax.axhline(0.90, color="#444444", ls=":", lw=0.8)
    ax.set_xscale("log"); ax.invert_xaxis(); ax.set_ylim(0.4, 1.02)
    ax.set_xlabel("field level $\\alpha$"); ax.set_ylabel("coverage of the maximum")
    ax.legend(loc="lower right"); tag(ax, "(c)")
    fig.tight_layout(); save(fig, "fig09_resolution")


# ---------------------------------------------------------------- fig 10
def fig10():
    e3 = rd(os.path.join(E3DIR, "e3_main_table.csv"))
    ladder = rd(os.path.join(E3DIR, "e3_cal_ladder.csv"))
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 2.5))
    ax = axes[0]
    xs, ys, cs, ls = [], [], [], []
    for r in e3:
        if abs(fl(r["alpha"]) - 0.05) > 1e-9:
            continue
        m = int(r["m"])
        thr = 1 / 0.05 - 1
        xs.append(fl(r["med_nJt"]) / thr); ys.append(fl(r["finite_mass"]))
    for r in ladder:
        if abs(fl(r["alpha"]) - 0.05) > 1e-9:
            continue
        xs.append(fl(r["med_nJt"]) / thr); ys.append(fl(r["finite_mass"]))
    ax.plot(xs, ys, "o", color=C["blue"], ms=3.5)
    ax.axvline(1.0, color=C["red"], ls="--", lw=0.8)
    ax.axhline(1.0, color="#999999", ls=":", lw=0.6)
    ax.set_xscale("log")
    ax.set_xlabel("median stratum size / feasibility threshold")
    ax.set_ylabel("finite mass")
    tag(ax, "(a)")
    ax = axes[1]
    ms = sorted(set(int(r["m"]) for r in e3))
    for key, c, lab, mk in (("loc_const", C["red"], "constant width", "s"),
                            ("loc_strat_fin", C["blue"], "stratified", "o")):
        v = []
        for m in ms:
            vv = [fl(r[key]) for r in e3 if int(r["m"]) == m and abs(fl(r["alpha"]) - 0.05) < 1e-9 and math.isfinite(fl(r[key]))]
            v.append(st.mean(vv) if vv else float("nan"))
        ax.plot(ms, v, mk + "-", color=c, label=lab)
    ax.axhline(0.95, color="#444444", ls=":", lw=0.8)
    ax.set_xscale("log"); ax.invert_xaxis()
    ax.set_xticks(ms); ax.set_xticklabels([str(m) for m in ms])
    ax.set_ylim(0.88, 0.99)
    ax.set_xlabel("sites $m$"); ax.set_ylabel("coverage of $|e_J|$")
    ax.legend(loc="lower left"); tag(ax, "(b)")
    fig.tight_layout(); save(fig, "fig10_localindex")


# ---------------------------------------------------------------- fig 11
def fig11():
    e1b = rd(os.path.join(E1BDIR, "metrics.csv"))
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 2.5))
    ax = axes[0]
    for case, c, lab in (("confined_psi", C["blue"], "confined"), ("equibiaxial_psi", C["green"], "equibiaxial"),
                         ("shear_psi", C["orange"], "shear")):
        aa, pp, dd = [], [], []
        for a in sorted(set(fl(r["alpha_field"]) for r in e1b if r["case"] == case)):
            v = [fl(r["cov_prop_max"]) for r in e1b if r["case"] == case and abs(fl(r["alpha_field"]) - a) < 1e-12]
            w = [fl(r["cov_direct_max"]) for r in e1b if r["case"] == case and abs(fl(r["alpha_field"]) - a) < 1e-12]
            if v:
                aa.append(a); pp.append(st.mean(v)); dd.append(st.mean(w))
        ax.plot(aa, pp, "o-", color=c, label=lab, ms=2.4)
    ax.plot(aa, dd, "k--", lw=0.8, label="direct")
    ax.axhline(0.90, color="#444444", ls=":", lw=0.8)
    ax.set_xscale("log"); ax.invert_xaxis(); ax.set_ylim(0.4, 1.02)
    ax.set_xlabel("field level $\\alpha$"); ax.set_ylabel("coverage of the maximum")
    ax.legend(loc="lower right"); tag(ax, "(a)")
    ax = axes[1]
    for fn, c, lab in (("max", C["blue"], "maximum"), ("mean", C["green"], "mean")):
        aa, pp = [], []
        for a in sorted(set(fl(r["alpha_field"]) for r in e1b if r["case"] == "darcy_max")):
            v = [fl(r["cov_prop_" + fn]) for r in e1b if r["case"] == "darcy_max" and abs(fl(r["alpha_field"]) - a) < 1e-12]
            if v and not all(np.isnan(v)):
                aa.append(a); pp.append(st.mean(v))
        if aa:
            ax.plot(aa, pp, "o-", color=c, label=lab, ms=2.4)
    ax.axhline(0.90, color="#444444", ls=":", lw=0.8)
    ax.set_xscale("log"); ax.invert_xaxis()
    ax.set_xlabel("field level $\\alpha$ (Darcy)"); ax.set_ylabel("coverage")
    ax.legend(loc="lower right"); tag(ax, "(b)")
    fig.tight_layout(); save(fig, "fig11_external")


# ---------------------------------------------------------------- fig 12
def fig12():
    cov = rd(os.path.join(E4DIR, "e4_coverage_curve.csv"))
    dec = rd(os.path.join(E4DIR, "e4_decision.csv"))
    fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.4))
    ax = axes[0]
    for key, c, lab, mk in (("cov_field", C["grey"], "field marginal", "s"),
                            ("cov_propagated", C["red"], "propagated peak", "o")):
        aa, vv = [], []
        for a in sorted(set(fl(r["alpha"]) for r in cov)):
            v = [fl(r[key]) for r in cov if abs(fl(r["alpha"]) - a) < 1e-12]
            aa.append(a); vv.append(st.mean(v))
        ax.plot(aa, vv, mk + "-", color=c, label=lab, ms=2.4)
    direct = 0.9028  # directly calibrated peak coverage, E4 summary
    ax.axhline(0.90, color="#444444", ls=":", lw=0.8)
    ax.set_xscale("log"); ax.invert_xaxis()
    ax.set_xlabel("field level $\\alpha$"); ax.set_ylabel("coverage")
    ax.set_ylim(0.3, 1.02)
    ax.legend(loc="lower right"); tag(ax, "(a)")
    ax = axes[1]
    q_field = st.mean([fl(r["q_field_005"]) for r in dec])
    q_direct = st.mean([fl(r["q_direct"]) for r in dec])
    ax.bar([0, 1], [q_field, q_direct], color=[C["grey"], C["blue"]], width=0.55)
    ax.set_xticks([0, 1]); ax.set_xticklabels(["pooled\nfield", "direct\npeak"])
    ax.set_ylabel("half-width (MPa)")
    ax.text(0, q_field * 1.02, "%.1f" % q_field, ha="center", va="bottom", fontsize=7)
    ax.text(1, q_direct * 1.02, "%.1f" % q_direct, ha="center", va="bottom", fontsize=7)
    tag(ax, "(b)")
    ax = axes[2]
    def m(k):
        return st.mean([fl(r[k]) for r in dec])
    vals = [(m("far_prop"), m("far_direct"), m("far_point")),
            (m("frr_prop"), m("frr_direct"), 0.0)]
    x = np.arange(2); w = 0.26
    for i, (c, lab) in enumerate(((C["red"], "propagated"), (C["blue"], "direct"), (C["grey"], "point"))):
        h = [vals[0][i] * 100, vals[1][i] * 100]
        ax.bar(x + (i - 1) * w, h, width=w, color=c, label=lab)
    ax.set_xticks(x); ax.set_xticklabels(["false accept", "false reject"])
    ax.set_ylabel("rate (\\%)"); ax.set_ylim(0, 11)
    ax.legend(loc="upper left", fontsize=6.0, ncol=3, columnspacing=0.6, handlelength=0.9)
    tag(ax, "(c)")
    fig.tight_layout(); save(fig, "fig12_decision")


# ---------------------------------------------------------------- fig 14
def fig14():
    e6 = rd(os.path.join(E6DIR, "e6_v3_gap_ci.csv"))
    rows = []
    for r in e6:
        if r["functional"] != "max" or abs(fl(r["alpha"]) - 0.05) > 1e-9:
            continue
        lab = r["target"].replace("ext:", "")
        if r["target"] in ("psi", "dispY"):
            if r["arch"] not in ("A1_MLP",):
                continue
        rows.append((lab if r["target"].startswith("ext:") else r["target"], fl(r["gap_pp"]),
                     fl(r["gap_ci_lo"]), fl(r["gap_ci_hi"]), fl(r["gap_total_ci_lo"]), fl(r["gap_total_ci_hi"]),
                     fl(r["gap_seed_sd"]), fl(r["gap_seed_ci_hw"])))
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 2.5), gridspec_kw={"width_ratios": [1.3, 0.7]})
    ax = axes[0]
    for i, (lab, g, lo, hi, tlo, thi, sd, hw) in enumerate(rows):
        ax.plot([tlo, thi], [i, i], "-", color="#333333", lw=1.0)
        ax.plot([lo, hi], [i, i], "-", color=C["red"], lw=2.4)
        ax.plot(g, i, "o", color="#333333", ms=3)
    ax.axvline(0, color="#999999", ls=":", lw=0.8)
    ax.set_yticks(range(len(rows))); ax.set_yticklabels([r[0] for r in rows])
    ax.set_xlabel("coverage gap at $\\alpha=0.05$ (pp)")
    ax.text(-0.28, 1.04, "(a)", transform=ax.transAxes, fontsize=9, fontweight="bold")
    ax = axes[1]
    labs = [r[0] for r in rows][:8]
    ratios = [(r[7] / max((r[3] - r[2]) / 2, 1e-9)) for r in rows][:8]
    ax.barh(range(len(ratios)), ratios, color=C["blue"], height=0.55)
    ax.set_yticks(range(len(labs))); ax.set_yticklabels(labs)
    ax.set_xlabel("seed / test-point width")
    ax.text(-0.3, 1.04, "(b)", transform=ax.transAxes, fontsize=9, fontweight="bold")
    fig.tight_layout(); save(fig, "fig14_uncertainty")


if __name__ == "__main__":
    fig09(); fig10(); fig11(); fig12(); fig14()
