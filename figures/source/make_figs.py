# -*- coding: utf-8 -*-
"""Generate the rebuilt main-text figures (Fig. 1--Fig. 10)."""
import math

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch

import data as D
import style as S

S.apply_style()
MM = 1 / 25.4
W2 = 190 * MM
W1 = 90 * MM

STYLE = {
    ("mechmnist_psi", "max"): dict(color=S.BLUE, ls="-", marker="o", label=r"max psi"),
    ("mechmnist_dispY", "max"): dict(color=S.ORANGE, ls=(0, (4, 2)), marker="s", label=r"max dispY"),
    ("mechmnist_psi", "integral"): dict(color=S.BLUE, ls=(0, (1, 1.5)), marker="^", label=r"mean psi"),
    ("mechmnist_dispY", "integral"): dict(color=S.ORANGE, ls=(0, (5, 1.3, 1, 1.3)), marker="D", label=r"mean dispY"),
}


def fmt_alpha_axis(ax, which="x"):
    # Keep only ticks that cannot collide at single-column width; 0.06/0.05 stay minor.
    ticks = [0.08, 0.01, 1e-3, 1e-4]
    labels = ["0.08", "0.01", r"$10^{-3}$", r"$10^{-4}$"]
    if which == "x":
        ax.set_xscale("log")
        ax.set_xlim(0.105, 6.5e-5)
        ax.set_xticks(ticks)
        ax.set_xticklabels(labels)
        ax.set_xticks([0.06, 0.05], minor=True)
        ax.set_xlabel(r"field level $\alpha$  (tighter $\rightarrow$)")
    else:
        ax.set_yscale("log")
        ax.set_ylim(0.4, 20)
        ax.set_yticks([0.5, 1, 2, 5, 10])
        ax.set_yticklabels(["0.5", "1", "2", "5", "10"])


def target_line(ax):
    ax.axhline(0.90, color=S.INK, lw=0.65, ls=(0, (1, 2)), zorder=0)


# --------------------------------------------------------------------------
# Figure 1 -- study design: real fields + two calibration targets
# --------------------------------------------------------------------------
def fig1():
    z = D.load_psi_case("case_mnist", 0)
    mu, Y, mc, Yc = z["mu_te"], z["Y_te"], z["mu_cal"], z["Y_cal"]
    q = float(np.quantile(np.abs(Yc - mc), 0.95, method="higher"))
    qq = float(np.quantile(np.abs(Yc.max(1) - mc.max(1)), 0.90, method="higher"))
    # Representative failing case: propagated interval misses the true peak while
    # the directly calibrated interval covers it. Median QoI residual among such cases.
    fail = np.where(Y.max(1) > mu.max(1) + q)[0]
    cover = [k for k in fail if Y[k].max() <= mu[k].max() + qq]
    i = int(cover[len(cover) // 2]) if cover else int(fail[len(fail) // 2])

    digit, field = D.load_fig1_example()
    

    fig = plt.figure(figsize=(W2, 86 * MM))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.85, 1.0], wspace=0.22,
                          left=0.035, right=0.985, bottom=0.11, top=0.93)

    # (a) field prediction chain
    ax = fig.add_subplot(gs[0, 0])
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4)
    ax.axis("off")
    S.panel_label(ax, "a", x=-0.02, y=0.98)

    axin = ax.inset_axes([0.01, 0.30, 0.155, 0.58])
    axin.imshow(digit, cmap="Greys", interpolation="nearest")
    axin.set_axis_off()

    axf = ax.inset_axes([0.205, 0.30, 0.155, 0.58])
    axf.imshow(field, cmap="RdBu_r", interpolation="nearest")
    axf.set_axis_off()

    S.isometric_stack(ax, x=4.25, y=1.20, w=1.55, h=0.55, depth=0.35,
                      colors=(S.GREEN, S.BLUE, S.ORANGE), n=3)
    ax.text(5.10, 0.18, "surrogate", ha="center", va="top", fontsize=7, color=S.INK)

    axp = ax.inset_axes([0.660, 0.22, 0.320, 0.68])
    steps = np.arange(mu.shape[1])
    axp.fill_between(steps, mu[i] - q, mu[i] + q, color=S.BLUE, alpha=0.16, lw=0)
    axp.plot(steps, mu[i], color=S.BLUE, lw=1.0, marker="o", ms=2.2,
             mfc=S.BLUE, mec=S.BLUE)
    axp.plot(steps, Y[i], color=S.GREY, lw=0.8, ls=(0, (3, 2)))
    axp.plot([steps[-1]], [mu[i, -1]], marker="o", ms=3.0, mfc=S.ORANGE,
             mec=S.ORANGE, zorder=5)
    axp.set_xlim(-0.5, 12.5)
    axp.set_ylim(min(mu[i] - q) - 0.12, max(Y[i].max(), mu[i].max() + q) + 0.12)
    axp.set_xticks([0, 6, 12])
    axp.set_yticks([-0.5, 0.5, 1.5, 2.5])
    axp.tick_params(labelsize=7.0, length=2.0, pad=1.5)
    axp.set_xlabel("loading step", fontsize=7.4, labelpad=1.0)
    axp.set_ylabel(r"psi", fontsize=7.4, labelpad=1.5)
    for s in axp.spines.values():
        s.set_linewidth(0.5)
    ax.text(8.20, 0.18, r"psi(t) $\pm$ q", ha="center", va="top", fontsize=7, color=S.INK)

    for x0, x1 in [(1.56, 1.98), (3.65, 4.05), (6.00, 6.42)]:
        ax.add_patch(FancyArrowPatch((x0, 2.15), (x1, 2.15), arrowstyle="-|>",
                                     mutation_scale=8, lw=0.7, color=S.INK))

    # (b) same predicted maximum, two intervals
    axb = fig.add_subplot(gs[0, 1])
    pm = mu[i].max()
    yt = Y[i].max()
    prop = (pm - q, pm + q)
    direct = (pm - qq, pm + qq)
    axb.hlines(1.0, *prop, color=S.BLUE, lw=4.0, alpha=0.85, zorder=2)
    axb.hlines(0.0, *direct, color=S.ORANGE, lw=4.0, alpha=0.85, zorder=2)
    axb.plot([pm, pm], [-0.35, 1.35], color=S.GREY, lw=0.6, ls=(0, (2, 2)), zorder=1)
    axb.plot([yt, yt], [-0.35, 1.35], color=S.INK, lw=0.8, ls="-", zorder=1)
    axb.set_yticks([0, 1])
    axb.set_yticklabels(["direct", "propagated"])
    axb.set_ylim(-0.45, 1.45)
    lo = min(prop[0], direct[0]) - 0.08
    hi = max(prop[1], direct[1]) + 0.08
    axb.set_xlim(lo, hi)
    axb.set_xticks(np.linspace(np.ceil(lo * 10) / 10, np.floor(hi * 10) / 10, 5))
    axb.set_xlabel(r"peak of psi")
    S.panel_label(axb, "b", x=-0.24, y=1.02)
    axb.spines["left"].set_visible(False)
    axb.tick_params(axis="y", length=0, pad=4)

    S.save(fig, "fig01_study_design")


# --------------------------------------------------------------------------
# Figure 2 -- calibration identity
# --------------------------------------------------------------------------
def fig2():
    rows = D.load_final()
    fig, axes = plt.subplots(1, 2, figsize=(W2, 64 * MM),
                             gridspec_kw=dict(width_ratios=[1.15, 1], wspace=0.26,
                                              left=0.08, right=0.985, bottom=0.16, top=0.90))
    ax, axd = axes
    S.panel_label(ax, "a", x=-0.14, y=1.02)
    S.panel_label(axd, "b", x=-0.18, y=1.02)

    for ds, color, marker, lab in [("mechmnist_psi", S.BLUE, "o", "psi model"),
                                   ("mechmnist_dispY", S.ORANGE, "s", "displacement model")]:
        rr = [r for r in rows if r["dataset"] == ds and r["functional_type"] == "max"]
        rr = sorted(rr, key=lambda r: float(r["alpha_field"]), reverse=True)
        nom = np.array([1 - float(r["alpha_field"]) for r in rr])
        cov = np.array([float(r["marginal_cov_after_calib"]) for r in rr])
        x = -np.log10(1 - nom)
        ax.plot(x, -np.log10(1 - cov), ls="none", marker=marker, ms=3.6,
                mfc=color, mec=color, mew=0.7, label=lab)
        axd.plot(x, 100 * (cov - nom), ls="none", marker=marker, ms=3.4,
                 mfc=color, mec=color, mew=0.7, label=lab)

    lim = (0.92, 4.2)
    ax.plot(lim, lim, color=S.GREY, lw=0.7, ls=(0, (3, 2)), zorder=0)
    ax.set_xlim(lim); ax.set_ylim(lim)
    ticks = [-np.log10(1 - v) for v in [0.92, 0.99, 0.999, 0.9999]]
    labels = ["0.92", "0.99", "0.999", "0.9999"]
    ax.set_xticks(ticks); ax.set_xticklabels(labels)
    ax.set_yticks(ticks); ax.set_yticklabels(labels)
    ax.set_xlabel(r"nominal coverage $1-\alpha$")
    ax.set_ylabel("empirical coverage")
    ax.legend(loc="upper left", bbox_to_anchor=(0.02, 0.98))

    axd.axhspan(-0.6, 0.6, color=S.LIGHT_GREY, alpha=0.55, lw=0, zorder=0)
    axd.axhline(0, color=S.GREY, lw=0.6, ls=(0, (3, 2)))
    axd.set_xlim(lim)
    axd.set_ylim(-0.75, 0.75)
    axd.set_xticks(ticks); axd.set_xticklabels(labels)
    axd.set_yticks([-0.6, 0, 0.6])
    axd.set_yticklabels(["-0.6", "0", "0.6"])
    axd.set_xlabel(r"nominal coverage $1-\alpha$")
    axd.set_ylabel("empirical $-$ nominal (pp)")
    S.save(fig, "fig02_calibration")


# --------------------------------------------------------------------------
# Figure 3 -- coverage curves and crossing
# --------------------------------------------------------------------------
def fig3():
    seeds = D.load_seeds()
    fig, axes = plt.subplots(1, 2, figsize=(W2, 72 * MM),
                             gridspec_kw=dict(width_ratios=[1.45, 1], wspace=0.24,
                                              left=0.075, right=0.985, bottom=0.17, top=0.90))
    ax, axz = axes
    S.panel_label(ax, "a", x=-0.12, y=1.02)
    S.panel_label(axz, "b", x=-0.18, y=1.02)

    for key in [("mechmnist_psi", "max"), ("mechmnist_dispY", "max")]:
        st = STYLE[key]
        a, m, lo, hi = D.mean_band(seeds, key, "cov")
        ax.fill_between(a, lo, hi, color=st["color"], alpha=0.14, lw=0)
        ax.plot(a, m, color=st["color"], ls=st["ls"], lw=1.1, marker=st["marker"],
                ms=3.2, mfc=st["color"], mec=st["color"], mew=0.7, label=st["label"])
        axz.fill_between(a, lo, hi, color=st["color"], alpha=0.14, lw=0)
        axz.plot(a, m, color=st["color"], ls=st["ls"], lw=1.1, marker=st["marker"],
                 ms=3.4, mfc=st["color"], mec=st["color"], mew=0.7)

    target_line(ax); target_line(axz)
    fmt_alpha_axis(ax, "x"); fmt_alpha_axis(axz, "x")
    ax.set_ylabel("coverage of the maximum")
    ax.set_ylim(0.32, 1.03)
    axz.set_ylim(0.70, 0.95)
    axz.set_xlim(0.025, 3.5e-3)
    axz.set_xticks([0.02, 0.01, 0.006, 0.004])
    axz.set_xticklabels([r"$2\times10^{-2}$", r"$10^{-2}$", r"$6\times10^{-3}$", r"$4\times10^{-3}$"])
    ax.legend(loc="lower right", bbox_to_anchor=(0.99, 0.03))

    # per-seed crossings in the zoom panel; mean is the dashed vertical line
    a_psi = D.alpha_array(seeds, ("mechmnist_psi", "max"))
    summ = D.read_csv(D.RES / "w6_seeds.csv")
    astar = float(np.mean([float(r["psi_alpha_star"]) for r in summ if r["seed"].isdigit()]))
    axz.axvline(astar, color=S.INK, lw=0.55, ls=(0, (3, 2)), zorder=1)
    for s in range(5):
        cov = np.array([seeds[("mechmnist_psi", "max")][x]["cov"][s] for x in a_psi])
        ast = D.crossing(a_psi, cov)
        if ast is not None:
            axz.plot([ast], [0.90 + (s - 2) * 0.004], marker="|", ms=4.2,
                     mew=0.8, color=S.BLUE, zorder=6)
    axz.set_ylabel("coverage of the maximum")
    S.save(fig, "fig03_coverage_crossing")


# --------------------------------------------------------------------------
# Figure 4 -- mechanism: pooled scale vs governing-site scale
# --------------------------------------------------------------------------
def fig4():
    z = D.load_psi_case("case_mnist", 0)
    mu, Y, mc, Yc = z["mu_te"], z["Y_te"], z["mu_cal"], z["Y_cal"]
    res = np.abs(Y.max(1) - mu.max(1))
    i = int(np.argsort(res)[len(res) // 2])
    e = Y[i] - mu[i]
    q_pool = float(np.quantile(np.abs(Yc - mc), 0.95, method="higher"))
    q_site = np.quantile(np.abs(Yc - mc), 0.95, axis=0, method="higher")
    j = int(np.argmax(mu[i]))

    mech = D.load_mechanism()
    fig, axes = plt.subplots(1, 3, figsize=(W2, 74 * MM),
                             gridspec_kw=dict(width_ratios=[1.12, 1.0, 0.92], wspace=0.42,
                                              left=0.065, right=0.975, bottom=0.24, top=0.90))
    ax, axf, axb = axes
    S.panel_label(ax, "a", x=-0.15, y=1.02)
    S.panel_label(axf, "b", x=-0.12, y=1.02)
    S.panel_label(axb, "c", x=-0.22, y=1.02)

    steps = np.arange(e.size)
    ax.axhline(q_pool, color=S.BLUE, lw=0.8, ls=(0, (4, 2)), label=r"$q_{\rm pool}$")
    ax.axhline(q_site[j], color=S.ORANGE, lw=0.8, ls=(0, (2, 1.5)), label=r"$q_j$ at $j^*$")
    ax.plot(steps, e, color=S.INK, lw=0.9, marker="o", ms=2.2, mfc=S.INK, mec=S.INK)
    ax.plot([j], [e[j]], marker="o", ms=4.2, mfc=S.ORANGE, mec=S.ORANGE, zorder=5)
    ax.set_xlim(-0.4, 12.4)
    ax.set_xticks([0, 6, 12])
    ax.set_xlabel("loading step")
    ax.set_ylabel(r"residual $y-\hat y$")
    ax.legend(loc="lower right", bbox_to_anchor=(0.99, 0.02))

    dz = D.load_darcy_case(0)
    mud, Yd = dz["mu_te"], dz["Y_te"]
    rd = (Yd[0] - mud[0]).reshape(32, 32)
    vmax = float(np.max(np.abs(rd)))
    im = axf.imshow(rd, cmap="RdBu_r", vmin=-vmax, vmax=vmax, interpolation="nearest")
    px, py = np.unravel_index(int(np.argmax(mud[0])), (32, 32))
    axf.plot([py], [px], marker="o", ms=5.0, mfc="none", mec=S.INK, mew=0.9)
    axf.set_xticks([]); axf.set_yticks([])
    for s in axf.spines.values():
        s.set_visible(False)
    cb = fig.colorbar(im, ax=axf, orientation="horizontal",
                      fraction=0.075, pad=0.13, aspect=28)
    cb.ax.tick_params(labelsize=7, length=2, width=0.4)
    cb.outline.set_linewidth(0.4)
    cb.set_label(r"residual", fontsize=7.2, labelpad=1)

    cases = ["psi", "confined", "equibiaxial", "shear", "darcy"]
    labels = ["psi", "conf.", "equi.", "shear", "Darcy"]
    ratios = []
    for c in cases:
        rr = [float(r["q_ratio"]) for r in mech if r["case"] == c]
        ratios.append(np.array(rr))
    means = np.array([x.mean() for x in ratios])
    axb.bar(np.arange(len(cases)), means, color=S.GREEN, width=0.58, alpha=0.85, zorder=2)
    for k, x in enumerate(ratios):
        axb.plot(np.full(x.size, k) + np.linspace(-0.10, 0.10, x.size), x,
                 ls="none", marker="o", ms=2.6, mfc="white", mec=S.INK, mew=0.55, zorder=3)
    axb.axhline(1.0, color=S.INK, lw=0.6, ls=(0, (1, 2)))
    axb.set_xticks(range(len(cases)))
    axb.set_xticklabels(labels, rotation=35, ha="right")
    axb.set_ylabel(r"$q_{\rm site,max}/q_{\rm pool}$")
    axb.set_ylim(0.9, 2.45)
    S.save(fig, "fig04_mechanism")


# --------------------------------------------------------------------------
# Figure 5 -- width cost and coverage-width frontier
# --------------------------------------------------------------------------
def fig5():
    seeds = D.load_seeds()
    fig, axes = plt.subplots(1, 2, figsize=(W2, 78 * MM),
                             gridspec_kw=dict(width_ratios=[1.1, 1.0], wspace=0.27,
                                              left=0.075, right=0.985, bottom=0.17, top=0.90))
    ax, axf = axes
    S.panel_label(ax, "a", x=-0.12, y=1.02)
    S.panel_label(axf, "b", x=-0.15, y=1.02)

    for key in [("mechmnist_psi", "max"), ("mechmnist_dispY", "max"),
                ("mechmnist_psi", "integral"), ("mechmnist_dispY", "integral")]:
        st = STYLE[key]
        a = D.alpha_array(seeds, key)
        w = np.array([seeds[key][x]["wr"].mean() for x in a])
        sd = np.array([seeds[key][x]["wr"].std(ddof=1) for x in a])
        ax.errorbar(a, w, yerr=sd, color=st["color"], ls=st["ls"], lw=1.0,
                    marker=st["marker"], ms=3.0, mfc=st["color"], mec=st["color"],
                    mew=0.6, ecolor=st["color"], elinewidth=0.45, capsize=1.2,
                    label=st["label"])
    ax.axhline(1.0, color=S.INK, lw=0.65, ls=(0, (1, 2)))
    fmt_alpha_axis(ax, "x"); fmt_alpha_axis(ax, "y")
    ax.set_ylabel("width ratio, propagated / direct")
    ax.legend(loc="upper left", bbox_to_anchor=(0.02, 0.98), ncol=1)

    for key in [("mechmnist_psi", "max"), ("mechmnist_dispY", "max")]:
        st = STYLE[key]
        a = D.alpha_array(seeds, key)
        cov = np.array([seeds[key][x]["cov"].mean() for x in a])
        wr = np.array([seeds[key][x]["wr"].mean() for x in a])
        axf.plot(wr, cov, color=st["color"], ls=st["ls"], lw=1.0,
                 marker=st["marker"], ms=3.0, mfc=st["color"], mec=st["color"], mew=0.6)
        if key == ("mechmnist_psi", "max"):
            k = int(np.argmin(np.abs(a - 0.05)))
            axf.plot([wr[k]], [cov[k]], marker="o", ms=7.0, mfc="none", mec=S.BLUE,
                     mew=1.0, zorder=5)
    target_line(axf)
    axf.set_xscale("log")
    axf.set_xlim(0.45, 2.4)
    axf.set_ylim(0.32, 1.03)
    axf.set_xticks([0.5, 0.7, 1.0, 1.5, 2.0])
    axf.set_xticklabels(["0.5", "0.7", "1", "1.5", "2"])
    axf.xaxis.set_minor_locator(mticker.NullLocator())
    axf.xaxis.set_minor_formatter(mticker.NullFormatter())
    axf.set_xlabel("width ratio")
    axf.set_ylabel("coverage of the maximum")
    handles = [
        Line2D([], [], color=S.BLUE, lw=1.0, marker="o", ms=3.0, label=r"psi | max"),
        Line2D([], [], color=S.ORANGE, lw=1.0, ls=(0, (4, 2)), marker="s", ms=3.0,
               mfc="white", mec=S.ORANGE, mew=0.7, label=r"dispY | max"),
    ]
    axf.legend(handles=handles, loc="lower right", bbox_to_anchor=(0.98, 0.03))
    S.save(fig, "fig05_width_frontier")


# --------------------------------------------------------------------------
# Figure 6 -- two coverage definitions on identical predictions
# --------------------------------------------------------------------------
def fig6():
    seeds = D.load_seeds()
    key = ("mechmnist_dispY", "max")
    a = D.alpha_array(seeds, key)
    qoi = np.array([seeds[key][x]["cov"].mean() for x in a])
    sim = np.array([seeds[key][x]["cov_sim"].mean() for x in a])
    qlo = np.array([seeds[key][x]["cov"].min() for x in a])
    qhi = np.array([seeds[key][x]["cov"].max() for x in a])
    slo = np.array([seeds[key][x]["cov_sim"].min() for x in a])
    shi = np.array([seeds[key][x]["cov_sim"].max() for x in a])

    fig, ax = plt.subplots(figsize=(W1, 72 * MM),
                           gridspec_kw=dict(left=0.20, right=0.97, bottom=0.19, top=0.81))
    ax.fill_between(a, qlo, qhi, color=S.BLUE, alpha=0.15, lw=0)
    ax.fill_between(a, slo, shi, color=S.ORANGE, alpha=0.15, lw=0)
    ax.plot(a, qoi, color=S.BLUE, lw=1.1, marker="o", ms=3.2, mfc=S.BLUE,
            mec=S.BLUE, mew=0.6, label="QoI, propagated")
    ax.plot(a, sim, color=S.ORANGE, lw=1.1, ls=(0, (4, 2)), marker="s", ms=3.2,
            mfc="white", mec=S.ORANGE, mew=0.8, label="simultaneous, 784 sites")
    target_line(ax)
    fmt_alpha_axis(ax, "x")
    ax.set_ylim(-0.04, 1.04)
    ax.set_ylabel("coverage")
    ax.legend(loc="lower left", bbox_to_anchor=(0.0, 1.01), ncol=2, fontsize=6.8)
    S.save(fig, "fig06_two_definitions")


# --------------------------------------------------------------------------
# Figure 7 -- kappa identifiability and threshold sensitivity
# --------------------------------------------------------------------------
def fig7():
    final = D.load_final()
    rr = [r for r in final if r["dataset"] == "mechmnist_psi" and r["functional_type"] == "max"]
    rr = sorted(rr, key=lambda r: float(r["alpha_field"]), reverse=True)
    keep = [r for r in rr if float(r["alpha_field"]) >= 5e-4]
    a = np.array([float(r["alpha_field"]) for r in keep])
    p = np.array([float(r["cov_qoi_propagated"]) for r in keep])
    n = np.array([float(r["n_heldout"]) for r in keep])
    me = np.log(p) / np.log(1 - a)
    se = np.sqrt(p * (1 - p) / n) / (p * np.abs(np.log(1 - a)))
    summ = D.read_csv(D.RES / "w6_seeds.csv")
    kval = np.array([float(r["psi_kappa"]) for r in summ if r["seed"].isdigit()])
    kappa, ksd = float(kval.mean()), float(kval.std(ddof=1))

    th = D.load_kappa_threshold()
    fig, axes = plt.subplots(1, 2, figsize=(W2, 72 * MM),
                             gridspec_kw=dict(width_ratios=[1.2, 1.0], wspace=0.28,
                                              left=0.075, right=0.985, bottom=0.17, top=0.90))
    ax, axr = axes
    S.panel_label(ax, "a", x=-0.13, y=1.02)
    S.panel_label(axr, "b", x=-0.20, y=1.02)
    ax.axhspan(kappa - ksd, kappa + ksd, color=S.LIGHT_GREY, alpha=0.65, lw=0)
    ax.axhline(kappa, color=S.GREY, lw=0.6, ls=(0, (4, 2)))
    ax.errorbar(a, me, yerr=2 * se, fmt="o", ms=3.4, mfc=S.BLUE, mec=S.BLUE,
                mew=0.6, ecolor=S.BLUE, elinewidth=0.6, capsize=1.5, capthick=0.5)
    ax.plot(a, me, color=S.BLUE, lw=0.8)
    ax.set_xscale("log"); ax.set_xlim(0.21, 3.0e-4); ax.set_ylim(7.2, 13.8)
    ax.set_xticks([0.1, 0.05, 0.01, 1e-3])
    ax.set_xticklabels(["0.1", "0.05", "0.01", r"$10^{-3}$"])
    ax.set_xlabel(r"field level $\alpha$")
    ax.set_ylabel(r"$m_{\rm eff}=\ln p/\ln(1-\alpha)$")

    cut = np.array([float(r["saturation_cut"]) for r in th])
    ratio = np.array([float(r["range_ratio"]) for r in th])
    axr.plot(cut, ratio, color=S.GREEN, lw=1.0, marker="o", ms=3.4, mfc=S.GREEN, mec=S.GREEN)
    axr.axhline(1.3, color=S.ORANGE, lw=0.7, ls=(0, (3, 2)))
    axr.set_xlabel("saturation cut")
    axr.set_ylabel(r"range ratio of $m_{\rm eff}$")
    axr.set_ylim(1.0, 1.72)
    axr.set_xlim(0.978, 1.002)
    S.save(fig, "fig07_kappa")


# --------------------------------------------------------------------------
# Figure 8 -- external cases and sign flip
# --------------------------------------------------------------------------
def fig8():
    darcy = D.load_darcy()
    var = D.load_variants()
    fig, axes = plt.subplots(1, 2, figsize=(W2, 72 * MM),
                             gridspec_kw=dict(width_ratios=[1.0, 1.15], wspace=0.27,
                                              left=0.075, right=0.985, bottom=0.17, top=0.90))
    axd, axv = axes
    S.panel_label(axd, "a", x=-0.16, y=1.02)
    S.panel_label(axv, "b", x=-0.14, y=1.02)

    def curve(rows, case, func="max", field="cov_prop"):
        aa = sorted(set(float(r["alpha"]) for r in rows
                        if (case is None or r.get("case") == case) and r["functional"] == func),
                    reverse=True)
        out = []
        for a in aa:
            vals = [float(r[field]) for r in rows
                    if (case is None or r.get("case") == case)
                    and r["functional"] == func and abs(float(r["alpha"]) - a) < 1e-12]
            out.append((a, np.mean(vals), np.std(vals, ddof=1)))
        return np.array(out)

    c = curve(darcy, None, field="gap_pp")
    axd.fill_between(c[:, 0], c[:, 1] - c[:, 2], c[:, 1] + c[:, 2],
                     color=S.ORANGE, alpha=0.14, lw=0)
    axd.plot(c[:, 0], c[:, 1], color=S.ORANGE, lw=1.1, marker="s", ms=3.2,
             mfc=S.ORANGE, mec=S.ORANGE, label="Darcy")
    axd.axhline(0, color=S.INK, lw=0.6, ls=(0, (1, 2)))

    for case, color, marker, lab in [("confined", S.BLUE, "o", "confined"),
                                     ("equibiaxial", S.GREEN, "^", "equibiaxial"),
                                     ("shear", S.PURPLE, "D", "shear")]:
        c = curve(var, case)
        axv.fill_between(c[:, 0], c[:, 1] - c[:, 2], c[:, 1] + c[:, 2],
                         color=color, alpha=0.14, lw=0)
        axv.plot(c[:, 0], c[:, 1], color=color, lw=1.1, marker=marker, ms=3.2,
                 mfc=color, mec=color, label=lab)

    fmt_alpha_axis(axd, "x")
    axd.set_ylim(-7.0, 6.0)
    axd.set_ylabel("gap (pp), direct $-$ propagated")
    axd.legend(loc="upper right")
    target_line(axv)
    fmt_alpha_axis(axv, "x")
    axv.set_ylim(0.30, 1.03)
    axv.set_ylabel("coverage of the maximum")
    axv.legend(loc="lower right")
    S.save(fig, "fig08_external")


# --------------------------------------------------------------------------
# Figure 9 -- adaptive repair and failure modes
# --------------------------------------------------------------------------
def fig9():
    ad = D.load_adaptive()
    unet = D.load_unet_adaptive_curves()
    fig = plt.figure(figsize=(W2, 98 * MM))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.0, 0.72],
                          wspace=0.28, hspace=0.38,
                          left=0.075, right=0.985, bottom=0.09, top=0.94)
    axm = fig.add_subplot(gs[0, 0])
    axu = fig.add_subplot(gs[0, 1])
    axc = fig.add_subplot(gs[1, :])
    S.panel_label(axm, "a", x=-0.14, y=1.02)
    S.panel_label(axu, "b", x=-0.14, y=1.02)
    S.panel_label(axc, "c", x=-0.065, y=1.02)

    methods = [("pooled_const", S.GREY, "-", "o", "pooled"),
               ("adaptive_mad", S.GREEN, (0, (4, 2)), "s", "MAD"),
               ("adaptive_rms", S.BLUE, (0, (1, 1.5)), "^", "RMS")]

    for ax, case in [(axm, "mnist_psi"), (axu, None)]:
        for method, color, ls, mk, lab in methods:
            if case is not None:
                aa = sorted(set(float(r["alpha"]) for r in ad
                                if r["case"] == case and r["method"] == method and r["functional"] == "max"),
                            reverse=True)
                m = np.array([np.mean([float(r["qoi_cov_prop"]) for r in ad
                                       if r["case"] == case and r["method"] == method
                                       and r["functional"] == "max" and abs(float(r["alpha"]) - a) < 1e-12])
                              for a in aa])
                s = np.array([np.std([float(r["qoi_cov_prop"]) for r in ad
                                      if r["case"] == case and r["method"] == method
                                      and r["functional"] == "max" and abs(float(r["alpha"]) - a) < 1e-12], ddof=1)
                              for a in aa])
            else:
                aa = sorted(unet[method].keys(), reverse=True)
                m = np.array([unet[method][a].mean() for a in aa])
                s = np.array([unet[method][a].std(ddof=1) for a in aa])
            ax.fill_between(aa, m - s, m + s, color=color, alpha=0.13, lw=0)
            ax.plot(aa, m, color=color, ls=ls, lw=1.0, marker=mk, ms=2.9,
                    mfc=color, mec=color, mew=0.5, label=lab)
        target_line(ax); fmt_alpha_axis(ax, "x")
        ax.set_ylim(0.30, 1.03)
        ax.set_ylabel("coverage of the maximum")
        ax.legend(loc="lower right", ncol=1)

    counts = {}
    for label, case, method in [("MLP pooled", "mnist_psi", "pooled_const"),
                                ("MLP MAD", "mnist_psi", "adaptive_mad"),
                                ("MLP RMS", "mnist_psi", "adaptive_rms"),
                                ("U-Net pooled", None, "pooled_const"),
                                ("U-Net MAD", None, "adaptive_mad"),
                                ("U-Net RMS", None, "adaptive_rms")]:
        if case is not None:
            aa = sorted(set(float(r["alpha"]) for r in ad
                            if r["case"] == case and r["method"] == method and r["functional"] == "max"),
                        reverse=True)
            sub = [r for r in ad if r["case"] == case and r["method"] == method
                   and r["functional"] == "max"]
            cnt = 0
            for s in range(5):
                cov = np.array([float(next(r["qoi_cov_prop"] for r in sub
                                           if int(r["seed"]) == s
                                           and abs(float(r["alpha"]) - a) < 1e-12))
                                for a in aa])
                cnt += D.crossing(aa, cov) is not None
        else:
            aa = sorted(unet[method].keys(), reverse=True)
            cnt = 0
            for s in range(5):
                cov = np.array([unet[method][a][s] for a in aa])
                cnt += D.crossing(aa, cov) is not None
        counts[label] = cnt

    labels = list(counts)
    vals = [counts[k] / 5 for k in labels]
    axc.bar(range(len(labels)), vals, color=[S.BLUE] * 3 + [S.ORANGE] * 3, alpha=0.85)
    for k, (n, v) in enumerate(zip(labels, vals)):
        axc.text(k, v + 0.025, f"{counts[n]}/5", ha="center", va="bottom", fontsize=7)
    short = ["MLP\npooled", "MLP\nMAD", "MLP\nRMS",
             "U-Net\npooled", "U-Net\nMAD", "U-Net\nRMS"]
    axc.set_xticks(range(len(labels)))
    axc.set_xticklabels(short, fontsize=7.2)
    axc.set_ylabel("fraction of seeds\nwith crossing")
    axc.set_ylim(0, 1.18)
    S.save(fig, "fig09_adaptive_controls")


# --------------------------------------------------------------------------
# Figure 10 -- uncertainty and two implementations
# --------------------------------------------------------------------------
def fig10():
    bc = D.load_bootstrap_cov()
    rows = [r for r in bc if r["metric"] == "gap_pp" and abs(float(r["alpha"]) - 0.05) < 1e-12]
    loading = ["psi", "confined", "equibiaxial", "shear"]
    fig, axes = plt.subplots(1, 3, figsize=(W2, 72 * MM),
                             gridspec_kw=dict(width_ratios=[1.30, 0.62, 0.95], wspace=0.40,
                                              left=0.085, right=0.985, bottom=0.20, top=0.90))
    ax, axd, axr = axes
    S.panel_label(ax, "a", x=-0.18, y=1.02)
    S.panel_label(axd, "b", x=-0.30, y=1.02)
    S.panel_label(axr, "c", x=-0.18, y=1.02)

    for k, case in enumerate(loading):
        rr = [r for r in rows if r["case"] == case and r["functional"] == "max"][0]
        y = len(loading) - 1 - k
        lo, hi = float(rr["ci_lo"]), float(rr["ci_hi"])
        pt = float(rr["point_estimate"])
        ax.hlines(y, lo, hi, color=S.BLUE, lw=2.0)
        ax.plot([pt], [y], marker="o", ms=2.4, mfc="white", mec=S.BLUE, mew=0.8, zorder=4)
    ax.set_yticks(range(len(loading)))
    ax.set_yticklabels(list(reversed(loading)))
    ax.set_xlim(30.0, 40.0)
    ax.set_xlabel("gap (pp), bootstrap 95% CI")
    ax.set_ylim(-0.6, len(loading) - 0.4)

    rr = [r for r in rows if r["case"] == "darcy" and r["functional"] == "max"][0]
    lo, hi = float(rr["ci_lo"]), float(rr["ci_hi"])
    pt = float(rr["point_estimate"])
    axd.hlines(0, lo, hi, color=S.ORANGE, lw=2.0)
    axd.plot([pt], [0], marker="o", ms=2.4, mfc="white", mec=S.ORANGE, mew=0.8, zorder=4)
    axd.axvline(0, color=S.INK, lw=0.6, ls=(0, (1, 2)))
    axd.set_yticks([0]); axd.set_yticklabels(["darcy"])
    axd.set_xlim(-0.6, 0.05)
    axd.set_ylim(-0.6, 0.6)
    axd.set_xlabel("gap (pp)")

    vals1, vals2 = [], []
    for s in range(5):
        rows1 = D.read_csv(D.RES / f"w6_seed{s}.csv")
        for r in rows1:
            if (r["dataset"] == "mechmnist_psi" and r["functional_type"] == "max"
                    and abs(float(r["alpha_field"]) - 0.05) < 1e-12):
                vals1.append(float(r["cov_qoi_propagated"]))
                break
        z = np.load(D.RES / "case_mnist" / f"psi_seed{s}.npz")
        Yc, mc, Yt, mt = z["Y_cal"], z["mu_cal"], z["Y_te"], z["mu_te"]
        q = np.quantile(np.abs(Yc - mc).ravel(), 0.95, method="higher")
        vals2.append(float(((Yt.max(1) >= (mt - q).max(1)) & (Yt.max(1) <= (mt + q).max(1))).mean()))
    vals1, vals2 = np.array(vals1), np.array(vals2)
    xs = np.arange(5) + 1
    axr.plot(xs - 0.07, vals1 * 100, ls="none", marker="o", ms=3.8, mfc=S.BLUE, mec=S.BLUE)
    axr.plot(xs + 0.07, vals2 * 100, ls="none", marker="s", ms=3.8, mfc="white", mec=S.ORANGE, mew=0.8)
    for v, c in [(vals1, S.BLUE), (vals2, S.ORANGE)]:
        axr.axhline(v.mean() * 100, color=c, lw=0.65, ls=(0, (4, 2)))
    axr.set_xlim(0.5, 5.5)
    axr.set_ylim(50.5, 63.5)
    axr.set_xticks(xs)
    axr.set_xlabel("training seed")
    axr.set_ylabel("coverage of the peak (%)")
    handles = [
        Line2D([], [], ls="none", marker="o", ms=3.8, mfc=S.BLUE, mec=S.BLUE,
               label="first implementation"),
        Line2D([], [], ls="none", marker="s", ms=3.8, mfc="white", mec=S.ORANGE,
               mew=0.8, label="second implementation"),
    ]
    axr.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.02, 0.98))
    S.save(fig, "fig10_uncertainty")


if __name__ == "__main__":
    fig1()
    fig2()
    fig3()
    fig4()
    fig5()
    fig6()
    fig7()
    fig8()
    fig9()
    fig10()
