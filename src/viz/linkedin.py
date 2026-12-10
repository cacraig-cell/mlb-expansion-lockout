"""Three LinkedIn headline charts, each at 1200x1200 (square feed) and 1200x627 (link-preview landscape).

Same palette, data and labels as paper figures 1-3 (src/viz/figures.py), redrawn with shorter titles and larger
type so they read on a phone. Written to outputs/linkedin/ (data in outputs/figures/data/fig01-03*.csv).
"""
from __future__ import annotations

import numpy as np

from src.utils.io import ROOT
from src.viz.figures import both_better_data, share_data, waterfall_data
from src.viz.style import BLUE, GRID, INK, INK2, MUTED, ORANGE, esc, plt, setup

OUT = ROOT / "outputs" / "linkedin"
SIZES = {"1200x1200": (6.0, 6.0), "1200x627": (6.0, 3.135)}
SRC = "Source: author's model (ESTIMATED), 20,000 simulations; github.com/cacraig-cell/mlb-expansion-lockout"


def _fig(w, h, sq, top_in, bottom_in, left_in, right_in=0.25):
    fig, ax = plt.subplots(figsize=(w, h))
    fig.subplots_adjust(top=1 - top_in / h, bottom=bottom_in / h, left=left_in / w, right=1 - right_in / w)
    return fig, ax


def _head(fig, t, sub, sq):
    h = fig.get_figheight()
    ts = 17 if sq else 12.5
    fig.text(0.04, 1 - 0.18 / h, esc(t), ha="left", va="top", fontsize=ts, fontweight="bold", color=INK,
             linespacing=1.15)
    nlines = t.count("\n") + 1
    fig.text(0.04, 1 - (0.26 + nlines * ts / 72 * 1.25) / h, esc(sub), ha="left", va="top",
             fontsize=ts * 0.66, color=INK2)
    fig.text(0.04, 0.12 / h, esc(SRC), ha="left", va="bottom", fontsize=7.5 if sq else 6, color=INK2)


def li_both(w, h, sq):
    d = both_better_data().set_index("scenario")
    rows = [("Expansion, no cap", d.loc["SQ_32", "p_both_better"], BLUE),
            ("Expansion + cap + floor", d.loc["CF_32", "p_both_better"], BLUE),
            ("Same, with escrow", d.loc["CFE_32", "p_both_better"], BLUE),
            ("Expansion + cap only", d.loc["CAP_32", "p_both_better"], BLUE),
            ("Any 30-club deal", d.loc[["CF_30", "CFE_30", "CAP_30"], "p_both_better"].max(), ORANGE)]
    fs = 1.35 if sq else 0.95
    fig, ax = _fig(w, h, sq, 1.55 if sq else 0.95, 0.75 if sq else 0.42, 2.65 if sq else 1.75)
    y = np.arange(len(rows))[::-1]
    ax.barh(y, [r[1] * 100 for r in rows], color=[r[2] for r in rows], height=0.62)
    for yi, (lab, v, _) in zip(y, rows):
        ax.text(v * 100 + 2, yi, f"{v * 100:.1f}%" if 0 < v < 0.9995 else f"{v * 100:.0f}%", va="center",
                fontsize=10 * fs, color=INK, fontweight="bold")
    ax.set_yticks(y, [r[0] for r in rows], fontsize=9.5 * fs, color=INK)
    ax.set_xlim(0, 118)
    ax.set_xticks([0, 50, 100], ["0%", "50%", "100%"], fontsize=8 * fs)
    ax.xaxis.grid(True, color=GRID)
    ax.set_axisbelow(True)
    _head(fig, "Expansion, not the cap,\ncreates gains for both sides" if sq else
          "Expansion, not the cap, creates gains for both sides",
          "Share of simulations where players AND owners beat today's system", sq)
    return fig


def li_waterfall(w, h, sq):
    d = waterfall_data()
    v = d.value_musd.values / 1000
    fs = 1.35 if sq else 0.95
    fig, ax = _fig(w, h, sq, 1.55 if sq else 0.95, 1.05 if sq else 0.62, 0.7 if sq else 0.5)
    starts, hts = [0, v[0], v[0] + v[1], 0], list(v)
    ax.bar(range(4), hts, bottom=starts, color=[BLUE, ORANGE, ORANGE, INK2], width=0.62)
    for i, (s, hgt) in enumerate(zip(starts, hts)):
        ax.text(i, (s + hgt if hgt > 0 else s) + 0.1, f"{'+' if hgt > 0 else '-'}${abs(hgt):.1f}B", ha="center",
                va="bottom", fontsize=10.5 * fs, color=INK, fontweight="bold")
    ax.set_xticks(range(4), ["Expansion\nfees", "Revenue\nsplit 32 ways", "Extra\nplayer pay", "Owners'\nnet gain"],
                  fontsize=9 * fs, color=INK)
    ax.set_ylim(0, v[0] * 1.2)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.axhline(0, color=MUTED, lw=0.8)
    keep = v[3] / v[0] * 100
    _head(fig, f"Owners keep {keep:.0f}% of the\nexpansion fees" if sq else
          f"Owners keep {keep:.0f}% of the expansion fees",
          "Owners' gain from cap + floor + expansion, present value, base case", sq)
    return fig


def li_share(w, h, sq):
    m, d = share_data()
    fs = 1.35 if sq else 0.95
    fig, ax = _fig(w, h, sq, 1.55 if sq else 0.95, 0.95 if sq else 0.68, 0.35 if sq else 0.3)
    ax.bar((d.bin_lo + d.bin_hi) / 2 * 100, d.share_of_draws * 100, width=0.23, color=BLUE)
    ax.axvline(50, color=INK, lw=1.6, ls=(0, (4, 2)))
    ymax = d.share_of_draws.max() * 100
    ax.text(50.3, ymax * 1.17, "50/50 split", fontsize=10 * fs, color=INK, va="top", fontweight="bold")
    p_raise = (m.s0_mlb_def < 0.5).mean() * 100
    ax.text(44.7, ymax * 1.17, f"Raise:\n{p_raise:.0f}%", fontsize=10 * fs, color=INK, va="top")
    ax.text(58.3, ymax * 1.17, f"Cut:\n{100 - p_raise:.0f}%", fontsize=10 * fs, color=INK, va="top", ha="right")
    ax.set_xlim(44.5, 58.5)
    ax.set_ylim(0, ymax * 1.22)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.set_xticks([46, 48, 50, 52, 54, 56, 58], [f"{x}%" for x in (46, 48, 50, 52, 54, 56, 58)],
                  fontsize=8.5 * fs)
    ax.set_xlabel("Players' pay today as a share of revenue (simulated range)", fontsize=8.5 * fs, color=INK2)
    _head(fig, "Players already earn about half:\na 50/50 split is often a pay cut" if sq else
          "Players already earn about half; 50/50 is often a pay cut",
          "Depends on how MLB defines revenue, which is not public", sq)
    return fig


def main(offline: bool = False):
    setup()
    OUT.mkdir(parents=True, exist_ok=True)
    for tag, (w, h) in SIZES.items():
        sq = tag == "1200x1200"
        for i, (nm, f) in enumerate((("both_better", li_both), ("owner_waterfall", li_waterfall),
                                     ("players_share", li_share)), start=1):
            fig = f(w, h, sq)
            fig.savefig(OUT / f"li{i}_{nm}_{tag}.png", dpi=200)
            plt.close(fig)
    print(f"6 LinkedIn charts -> {OUT}")


if __name__ == "__main__":
    main()
