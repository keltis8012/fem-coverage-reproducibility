"""Shared publication style for the rebuilt CMAME figures."""
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon

# Okabe-Ito, colour-blind safe; every series is also coded by marker/line style.
BLUE = "#0072B2"
ORANGE = "#D55E00"
GREEN = "#009E73"
PURPLE = "#CC79A7"
SKY = "#56B4E9"
YELLOW = "#E69F00"
GREY = "#666666"
LIGHT_GREY = "#D9D9D9"
INK = "#1A1A1A"

PALETTE = [BLUE, ORANGE, GREEN, PURPLE, SKY, YELLOW]

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out"
ASSETS = ROOT / "assets"
OUT.mkdir(exist_ok=True)
ASSETS.mkdir(exist_ok=True)


def apply_style():
    mpl.rcParams.update({
        "font.family": "Arial",
        "font.size": 8,
        "axes.labelsize": 8,
        "axes.titlesize": 8,
        "axes.linewidth": 0.6,
        "axes.labelpad": 2.4,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "xtick.labelsize": 7,
        "ytick.labelsize": 7,
        "xtick.direction": "in",
        "ytick.direction": "in",
        "xtick.major.width": 0.6,
        "ytick.major.width": 0.6,
        "xtick.minor.width": 0.45,
        "ytick.minor.width": 0.45,
        "xtick.major.size": 3.0,
        "ytick.major.size": 3.0,
        "xtick.minor.size": 1.5,
        "ytick.minor.size": 1.5,
        "xtick.major.pad": 2.8,
        "ytick.major.pad": 2.8,
        "legend.fontsize": 7,
        "legend.frameon": False,
        "legend.handlelength": 2.1,
        "legend.handletextpad": 0.5,
        "legend.labelspacing": 0.35,
        "legend.borderaxespad": 0.3,
        "lines.dash_capstyle": "butt",
        "lines.solid_capstyle": "round",
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "savefig.dpi": 600,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "mathtext.fontset": "custom",
        "mathtext.rm": "Arial",
        "mathtext.it": "Arial:italic",
        "mathtext.bf": "Arial:bold",
    })


def panel_label(ax, letter, x=-0.12, y=1.04):
    ax.text(x, y, f"({letter})", transform=ax.transAxes, ha="left", va="bottom",
            fontsize=8, fontweight="bold", color=INK, clip_on=False)


def isometric_stack(ax, x=0.0, y=0.0, w=1.0, h=0.28, depth=0.12,
                    colors=(BLUE, GREEN, ORANGE), n=3, alpha=0.92):
    """Draw a compact isometric stack; used only for the surrogate node."""
    for k in range(n):
        yy = y + k * (h * 0.72)
        dx, dy = depth, depth * 0.55
        front = [(x, yy), (x + w, yy), (x + w, yy + h), (x, yy + h)]
        top = [(x, yy + h), (x + w, yy + h), (x + w + dx, yy + h + dy), (x + dx, yy + h + dy)]
        side = [(x + w, yy), (x + w + dx, yy + dy), (x + w + dx, yy + h + dy), (x + w, yy + h)]
        ax.add_patch(Polygon(front, closed=True, facecolor=colors[k % len(colors)],
                             edgecolor="white", lw=0.45, alpha=alpha, zorder=3 + k))
        ax.add_patch(Polygon(top, closed=True, facecolor=colors[k % len(colors)],
                             edgecolor="white", lw=0.45, alpha=0.72, zorder=3 + k))
        ax.add_patch(Polygon(side, closed=True, facecolor=colors[k % len(colors)],
                             edgecolor="white", lw=0.45, alpha=0.55, zorder=3 + k))


def save(fig, name):
    fig.savefig(OUT / f"{name}.pdf", format="pdf", bbox_inches="tight", pad_inches=0.02)
    fig.savefig(OUT / f"{name}.png", dpi=600, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)
    print("wrote", name)
