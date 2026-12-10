"""One chart style for every paper and LinkedIn figure.

Palette: the validated reference categorical palette (dataviz skill, light mode), used in fixed slot order:
  slot 1 blue  #257de0  -> 32-club / "with expansion" / players
  slot 2 orange #f47230 -> 30-club / "without expansion" / owners
  slot 3 aqua  #00b894  -> a third series only where needed
Slots 1-3 validate all-pairs for colour-vision deficiency. Orange and aqua are below 3:1 contrast on white, so
(relief rule) every figure carries direct value labels and its data are written to outputs/figures/data/*.csv.
Text never wears a series colour. No dual axes. Titles state the takeaway; sources and labels go in the caption
line at the bottom of each figure.
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
INK, INK2, GRID, MUTED = "#191919", "#666666", "#e6e6e6", "#b3b3b3"
SURFACE = "#ffffff"


def setup():
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": MUTED, "axes.labelcolor": INK2,
        "axes.titlecolor": INK, "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False,
        "axes.spines.right": False, "axes.grid": False, "grid.color": GRID, "grid.linewidth": 0.6,
        "legend.frameon": False, "legend.fontsize": 8, "figure.facecolor": SURFACE, "axes.facecolor": SURFACE,
        "savefig.facecolor": SURFACE, "lines.linewidth": 2, "axes.titlesize": 10.5, "axes.titleweight": "bold",
        "axes.titlelocation": "left", "axes.labelsize": 8.5, "xtick.labelsize": 8, "ytick.labelsize": 8,
    })


def esc(t: str) -> str:
    """Escape $ so matplotlib never reads dollar amounts as mathtext."""
    return t.replace("$", r"\$")


def title(fig, text: str, sub: str | None = None, size: float = 11.5):
    """Takeaway title (and optional subtitle) pinned to the top-left, positioned in inches so it scales."""
    h = fig.get_figheight()
    text, sub = esc(text), esc(sub) if sub else sub
    fig.text(0.02, 1 - 0.12 / h, text, ha="left", va="top", fontsize=size, fontweight="bold", color=INK)
    if sub:
        fig.text(0.02, 1 - (0.16 + size / 72 * 1.35) / h, sub, ha="left", va="top", fontsize=size * 0.74,
                 color=INK2)


def caption(fig, text: str, size: float = 6.6):
    text = esc(text)
    fig.text(0.02, 0.012, text, ha="left", va="bottom", fontsize=size, color=INK2, wrap=True)


def ygrid(ax):
    ax.yaxis.grid(True, color=GRID, lw=0.6)
    ax.set_axisbelow(True)


def xgrid(ax):
    ax.xaxis.grid(True, color=GRID, lw=0.6)
    ax.set_axisbelow(True)
