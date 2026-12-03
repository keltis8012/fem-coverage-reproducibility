
"""Build fig04 (mechanism) from psi_profile.csv + mech.csv, and convert the
E2/E1b agent figures to the manuscript figure names."""
import csv, os, statistics as st
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.image as mpimg

def _first(*ps):
    for _p in ps:
        if os.path.exists(_p):
            return _p
    return ps[0]



HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
V3 = os.path.dirname(HERE)
OUT = _first(os.path.join(V3, "results", "lead"), OUT)
FIGS = os.path.join(V3, "figs")
C = dict(blue="#1f4e79", red="#b2182b", green="#2166ac", orange="#d6604d", grey="#666666")
plt.rcParams.update({"font.size": 8.5, "axes.titlesize": 8.5, "axes.labelsize": 8.5,
                     "xtick.labelsize": 7.5, "ytick.labelsize": 7.5, "legend.fontsize": 7.5,
                     "axes.linewidth": 0.6, "legend.frameon": False,
                     "savefig.bbox": "tight", "savefig.dpi": 300, "savefig.pad_inches": 0.02})


def rd(p):
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main():
    prof = rd(os.path.join(OUT, "psi_profile.csv"))
    mech = rd(os.path.join(OUT, "mech.csv"))
    fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.5), gridspec_kw={"width_ratios": [1, 1, 0.9]})
    ax = axes[0]
    steps = sorted(set(int(r["step"]) for r in prof if int(r["step"]) >= 0))
    for key, c, lab, mk in (("sd", C["blue"], "residual s.d.", "o"), ("q95", C["red"], "95% quantile", "s")):
        ms = [st.mean(float(r[key]) for r in prof if int(r["step"]) == j) for j in steps]
        ax.plot(steps, ms, mk + "-", color=c, label=lab, ms=3)
    pooled = [float(r["q95"]) for r in prof if int(r["step"]) == -1]
    ax.axhline(st.mean(pooled), ls="--", color="#444444", lw=0.9, label="pooled 95% half-width")
    ax.set_xlabel("loading step"); ax.set_ylabel("residual scale (dataset units)")
    ax.legend(loc="upper left"); ax.text(-0.16, 1.04, "(a)", transform=ax.transAxes, fontsize=9, fontweight="bold")
    ax = axes[1]
    psi = [r for r in mech if r["target"] == "psi"]
    disp = [r for r in mech if r["target"] == "dispY"]
    ax.plot([float(r["p"]) for r in psi], [float(r["ub"]) for r in psi], "o", color=C["blue"], label="psi")
    ax.plot([float(r["p"]) for r in disp], [float(r["ub"]) for r in disp], "s", color=C["red"], label="dispY")
    ax.plot([0, 1], [0, 1], "k--", lw=0.7)
    ax.set_xlabel("propagated coverage $p$"); ax.set_ylabel("bound UB")
    ax.legend(loc="upper left"); ax.text(-0.18, 1.04, "(b)", transform=ax.transAxes, fontsize=9, fontweight="bold")
    ax = axes[2]
    archs = sorted(set(r["arch"] for r in mech))
    vals = []
    for a in archs:
        v = [float(r["ratio"]) for r in mech if r["arch"] == a and r["target"] == "psi"]
        vals.append(v)
    ax.boxplot(vals, widths=0.5, showfliers=False)
    ax.set_xticks(range(1, len(archs) + 1))
    ax.set_xticklabels([a.split("_")[0] for a in archs], rotation=0)
    ax.axhline(1.0, ls="--", color="#444444", lw=0.8)
    ax.set_ylabel("$q_{j^*}/q_{\\rm pool}$")
    ax.text(-0.2, 1.04, "(c)", transform=ax.transAxes, fontsize=9, fontweight="bold")
    fig.tight_layout()
    fig.savefig(os.path.join(FIGS, "fig04_mechanism.pdf"))
    fig.savefig(os.path.join(FIGS, "fig04_mechanism.png"))
    plt.close(fig)
    print("wrote fig04_mechanism")

    # figures 09-14 are drawn natively by make_figs_layout.py


if __name__ == "__main__":
    main()
