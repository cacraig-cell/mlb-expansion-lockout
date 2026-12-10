"""Phase 5 paper figures (outputs/figures/fig01..fig13.png) plus the data behind each (outputs/figures/data/).

Every figure reads finished tables in outputs/tables (and, for fig03, the Monte Carlo draws), so figures never
recompute results. One style (src/viz/style.py). All plotted values are ESTIMATED unless the caption says
SOURCED.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.viz.style import AQUA, BLUE, GRID, INK, INK2, MUTED, ORANGE, caption, plt, setup, title, xgrid, ygrid
from src.utils.io import FIGURES, PROCESSED, TABLES

DATA = FIGURES / "data"
W, H = 7.0, 4.3
SEED_NOTE = "Monte Carlo: 20,000 draws, seed 20261202"
NAMES = {"SQ_32": "Status quo + expansion", "CF_32": "Cap + floor + expansion (carryover)",
         "CFE_32": "Cap + floor + expansion (escrow)", "CAP_32": "Cap only + expansion",
         "CF_30": "Cap + floor, 30 clubs", "CFE_30": "Cap + floor (escrow), 30 clubs", "CAP_30": "Cap only, 30 clubs"}


def _t(name):
    return pd.read_csv(TABLES / name)


def frame(w=W, h=H, top=0.78, bottom=0.62, left=0.75, right=0.25, ncols=1, nrows=1, **kw):
    fig, ax = plt.subplots(nrows, ncols, figsize=(w, h), **kw)
    fig.subplots_adjust(top=1 - top / h, bottom=bottom / h, left=left / w, right=1 - right / w)
    return fig, ax


def save(fig, name, data: pd.DataFrame | None = None, out=None):
    out = out or FIGURES
    fig.savefig(out / f"{name}.png", dpi=200)
    plt.close(fig)
    if data is not None:
        DATA.mkdir(parents=True, exist_ok=True)
        data.to_csv(DATA / f"{name}.csv", index=False)


# ---------------------------------------------------------------- fig01 headline probability
def both_better_data():
    s = _t("p4_mc_summary.csv").set_index("scenario")
    order = ["SQ_32", "CF_32", "CFE_32", "CAP_32", "CF_30", "CFE_30", "CAP_30"]
    return pd.DataFrame(dict(scenario=order, name=[NAMES[k] for k in order],
                             clubs=[int(k[-2:]) for k in order],
                             p_both_better=[s.loc[k, "p_both_better_vs_SQ30"] for k in order],
                             label="ESTIMATED"))


def fig_both_better(w=W, h=H, name="fig01_both_better", out=None, big=False):
    d = both_better_data()
    fs = 1.45 if big else 1.0
    fig, ax = frame(w, h, top=0.8 * fs, left=2.55 * (1.1 if big else 1), bottom=0.95 * fs)
    y = np.arange(len(d))[::-1]
    cols = [BLUE if c == 32 else ORANGE for c in d.clubs]
    ax.barh(y, d.p_both_better * 100, color=cols, height=0.62, edgecolor="white", linewidth=2)
    for yi, v in zip(y, d.p_both_better * 100):
        ax.text(v + 1.5, yi, f"{v:.1f}%" if 0 < v < 99.95 else f"{v:.0f}%", va="center", fontsize=8.5 * fs,
                color=INK)
    ax.set_yticks(y, d.name, fontsize=8.2 * fs, color=INK)
    ax.set_xlim(0, 112)
    ax.set_xticks([0, 25, 50, 75, 100], ["0%", "25%", "50%", "75%", "100%"], fontsize=8 * fs)
    ax.set_xlabel("Share of simulations in which BOTH players and owners beat the status quo", fontsize=8 * fs)
    xgrid(ax)
    ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=BLUE), plt.Rectangle((0, 0), 1, 1, color=ORANGE)],
              labels=["32 clubs (expansion)", "30 clubs"], loc="lower right", fontsize=8 * fs)
    title(fig, "Expansion, not the cap, is what lets both sides win",
          "Probability both sides gain vs. today's luxury-tax system (PV 2027-46; fee capped at buyers' WTP)",
          size=11.5 * fs)
    caption(fig, f"ESTIMATED. {SEED_NOTE}; payroll base SOURCED (2026 CBT payrolls), revenue ESTIMATED ($12.9B), "
            "other inputs ASSUMED (config/assumptions.yaml).\nSource: author's model, outputs/tables/p4_mc_summary.csv.",
            size=6.6 * fs)
    save(fig, name, d, out)


# ---------------------------------------------------------------- fig02 owner waterfall
def waterfall_data():
    t = _t("p4_h4_pv_by_scenario_base.csv").set_index("scenario").loc["CF_32"]
    return pd.DataFrame(dict(step=[f"Expansion fees\n(2 x ${t.fee_per_club_musd / 1000:.2f}B)", "Shared revenue\nsplit 32 ways",
                                   "Extra player pay\n(cap + floor)", "Net gain,\n30 owners"],
                             value_musd=[t.fee_pv, t.dilution_pv, t.labor_pv, t.dO],
                             per_owner_musd=[t.fee_pv / 30, t.dilution_pv / 30, t.labor_pv / 30, t.per_owner],
                             label="ESTIMATED"))


def fig_waterfall(w=W, h=H, name="fig02_owner_waterfall", out=None, big=False):
    d = waterfall_data()
    fs = 1.45 if big else 1.0
    fig, ax = frame(w, h, top=0.95 * fs, left=0.75 * fs, bottom=0.95 * fs)
    v = d.value_musd.values / 1000
    starts = [0, v[0], v[0] + v[1], 0]
    heights = [v[0], v[1], v[2], v[3]]
    cols = [BLUE, ORANGE, ORANGE, INK2]
    x = np.arange(4)
    ax.bar(x, heights, bottom=starts, color=cols, width=0.6, edgecolor="white", linewidth=2)
    for i in range(3):
        top_ = starts[i] + heights[i]
        ax.plot([i + 0.3, i + 0.7], [top_, top_], color=MUTED, lw=0.8)
    for i, (s, hgt) in enumerate(zip(starts, heights)):
        ypos = s + hgt if hgt > 0 else s
        ax.text(i, ypos + 0.08, f"{'+' if hgt > 0 else '-'}${abs(hgt):.2f}B", ha="center", va="bottom",
                fontsize=9 * fs, color=INK, fontweight="bold" if i == 3 else None)
    ax.text(3, v[3] / 2, f"${d.per_owner_musd.iloc[3]:.0f}M\nper owner", ha="center", va="center",
            fontsize=8 * fs, color="white")
    ax.set_xticks(x, d.step, fontsize=8 * fs, color=INK)
    ax.set_ylabel("Present value, 2026 $B", fontsize=8 * fs)
    ax.set_ylim(0, v[0] * 1.18)
    ax.axhline(0, color=MUTED, lw=0.8)
    ygrid(ax)
    eaten = -(v[1] + v[2]) / v[0] * 100
    title(fig, f"Owners keep {100 - eaten:.0f}% of the fees after revenue sharing and extra pay",
          "Incumbent owners' gain from cap + floor + expansion vs. status quo, base case", size=11.5 * fs)
    caption(fig, "ESTIMATED. Fee = min($2.5B asked, buyer's willingness to pay at 7.2% appreciation); 8% discount and first "
            "season 2030 ASSUMED. PV 2027-46.\n"
            "Source: author's model, outputs/tables/p4_h4_pv_by_scenario_base.csv.", size=6.6 * fs)
    save(fig, name, d, out)


# ---------------------------------------------------------------- fig03 players' share vs 50/50
def share_data():
    m = pd.read_csv(PROCESSED / "p4_mc_draws.csv.gz", usecols=["s0", "rev_def_ratio"])
    m["s0_mlb_def"] = m.s0 / m.rev_def_ratio   # today's payroll as a share of revenue as MLB would define it
    bins = np.arange(0.44, 0.6001, 0.0025)
    c, e = np.histogram(m.s0_mlb_def, bins)
    return m, pd.DataFrame(dict(bin_lo=e[:-1], bin_hi=e[1:], share_of_draws=c / len(m), label="ESTIMATED"))


def fig_share(w=W, h=H, name="fig03_players_share", out=None, big=False):
    m, d = share_data()
    fs = 1.45 if big else 1.0
    fig, ax = frame(w, h, top=0.95 * fs, left=0.6 * fs, bottom=0.95 * fs)
    ax.bar((d.bin_lo + d.bin_hi) / 2 * 100, d.share_of_draws * 100, width=0.25 * 0.92, color=BLUE)
    ax.axvline(50, color=INK, lw=1.4, ls=(0, (4, 2)))
    ymax = d.share_of_draws.max() * 100
    med = m.s0_mlb_def.median() * 100
    p_raise = (m.s0_mlb_def < 0.5).mean() * 100
    ax.text(50.15, ymax * 1.12, "50/50 split\n(MLB proposal)", fontsize=8.5 * fs, color=INK, va="top")
    ax.text(44.6, ymax * 1.12, f"Median today: {med:.1f}%\nBelow 50% (split = raise): {p_raise:.0f}%",
            fontsize=8.5 * fs, color=INK, va="top")
    ax.set_xlim(44.5, 58.5)
    ax.set_ylim(0, ymax * 1.18)
    ax.set_xlabel("2026 CBT payroll as % of revenue as MLB would define it", fontsize=8 * fs)
    ax.set_ylabel("% of simulations", fontsize=8 * fs)
    ygrid(ax)
    title(fig, f"Players already get about half: a 50/50 split is a raise in only {p_raise:.0f}% of draws",
          "Uncertainty in today's share comes from the unaudited revenue figure and MLB's revenue definition",
          size=(10.5 if not big else 13.5))
    caption(fig, "ESTIMATED. 2026 CBT payroll SOURCED (author-supplied transcription); revenue $12.9B ESTIMATED "
            "(range $12.1-13.3B); MLB revenue definition ASSUMED 0.90-1.05x.\n"
            f"{SEED_NOTE}. Source: outputs/tables/p4_mc_extra.csv.", size=6.6 * fs)
    save(fig, name, d, out)


# ---------------------------------------------------------------- fig04 revenue-definition window
def fig_revenue_window(name="fig04_revenue_definition_window"):
    d = _t("p4_revenue_definition_window.csv")
    fig, ax = frame(top=0.95, bottom=0.8)
    x = d.rev_def_ratio * 12.9
    win = d[d.both_better]
    ax.axvspan(win.rev_def_ratio.min() * 12.9, win.rev_def_ratio.max() * 12.9, color=GRID, lw=0)
    ax.plot(x, d.players_gain / 1000, color=BLUE)
    ax.plot(x, d.owners_gain / 1000, color=ORANGE)
    ax.axhline(0, color=INK2, lw=0.8)
    ax.axvline(12.9, color=MUTED, lw=0.8, ls=(0, (3, 2)))
    ax.text(x.iloc[-1] + 0.03, d.players_gain.iloc[-1] / 1000, "Players", color=INK, va="center", fontsize=8.5)
    ax.text(x.iloc[-1] + 0.03, d.owners_gain.iloc[-1] / 1000, "Owners", color=INK, va="center", fontsize=8.5)
    mid = (win.rev_def_ratio.min() + win.rev_def_ratio.max()) / 2 * 12.9
    ax.text(mid, ax.get_ylim()[1] * 0.92, f"Both gain:\n${win.rev_def_ratio.min() * 12.9:.1f}-"
            f"{win.rev_def_ratio.max() * 12.9:.1f}B", ha="center", va="top", fontsize=8.5, color=INK)
    ax.set_xlabel(r"Revenue as MLB would define it for the 50% split, 2026 \$B (press estimate: \$12.9B)")
    ax.set_ylabel("Gain vs. status quo, PV 2026 $B")
    ax.set_xlim(x.min(), x.max() + 0.6)
    ygrid(ax)
    title(fig, "Whether cap + floor helps players turns on one undisclosed number",
          "Cap + floor + expansion, base case: gains by MLB's revenue definition")
    caption(fig, "ESTIMATED. Other inputs at base values. MLB's revenue definition is not public (ASSUMED range "
            "0.90-1.05x of $12.9B).\nSource: outputs/tables/p4_revenue_definition_window.csv.")
    d2 = d.assign(revenue_busd=x)
    save(fig, name, d2)


# ---------------------------------------------------------------- fig05 tornado
def fig_tornado(name="fig05_tornado", n=10):
    t = _t("p4_tornado.csv")
    t = t[t.outcome == "both_margin"].sort_values("swing", ascending=False).head(n).iloc[::-1]
    base_ = t.base.iloc[0] / 1000
    fig, ax = frame(h=4.6, top=1.05, left=2.75, bottom=0.8)
    y = np.arange(len(t))
    for yi, (_, r) in zip(y, t.iterrows()):
        lo, hi = r.at_low / 1000, r.at_high / 1000
        ax.barh(yi + 0.18, lo - base_, left=base_, height=0.34, color=BLUE)
        ax.barh(yi - 0.18, hi - base_, left=base_, height=0.34, color=ORANGE)
        for v, dy in ((lo, 0.18), (hi, -0.18)):
            ax.text(v + (0.06 if v >= base_ else -0.06), yi + dy, f"{v:.1f}", va="center",
                    ha="left" if v >= base_ else "right", fontsize=7, color=INK)
    ax.axvline(base_, color=INK2, lw=0.8)
    ax.axvline(0, color=INK, lw=1, ls=(0, (3, 2)))
    lab = [f"{r.label} [{r.low_value:g} to {r.high_value:g}]" for _, r in t.iterrows()]
    ax.set_yticks(y, lab, fontsize=7.5, color=INK)
    ax.set_xlabel("Smaller of players' and owners' gain, PV 2026 $B (below 0 = one side loses)")
    xgrid(ax)
    ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=BLUE), plt.Rectangle((0, 0), 1, 1, color=ORANGE)],
              labels=["Low end of range", "High end of range"], loc="lower left", bbox_to_anchor=(0, 1.0),
              ncols=2)
    title(fig, "MLB's revenue definition matters most for whether both sides win",
          f"Cap + floor + expansion; one input at a time from base (${base_:.2f}B)")
    caption(fig, "ESTIMATED. Ranges ASSUMED/ESTIMATED as in config/assumptions.yaml; non-monotone inputs plotted at "
            "both ends.\nSource: outputs/tables/p4_tornado.csv.")
    save(fig, name, t)


# ---------------------------------------------------------------- fig06 liquidity
def fig_liquidity(name="fig06_lockout_liquidity"):
    d = _t("p4_h3_liquidity.csv")
    d = d[d.stipend & d.scenario.str.startswith("games")].copy()
    types = ["forty_man_minor", "rookie_min_nyc", "arb_mid_market", "star_30m"]
    tl = {"forty_man_minor": "40-man minor leaguer\n($65K)", "rookie_min_nyc": "Minimum-salary rookie,\nNYC",
          "arb_mid_market": "Arbitration player,\nmid-market", "star_30m": "$30M star"}
    scen = [("games_30", "30 games lost", BLUE), ("games_60", "60 games", ORANGE), ("games_162", "Full season", AQUA)]
    fig, ax = frame(h=4.5, top=0.95, bottom=1.05, left=0.75)
    x = np.arange(len(types))
    for j, (s, lab, col) in enumerate(scen):
        v = [d[(d.player_type == t) & (d.scenario == s)].stipend_replacement_rate.iloc[0] for t in types]
        ax.bar(x + (j - 1) * 0.26, v, width=0.24, color=col, label=lab, edgecolor="white", linewidth=1)
        for xi, vi in zip(x + (j - 1) * 0.26, v):
            ax.text(xi, vi * 1.12, f"{vi:.2f}x" if vi < 1 else f"{vi:.1f}x", ha="center", fontsize=6.8, color=INK)
    ax.set_yscale("log")
    ax.axhline(1, color=INK, lw=1, ls=(0, (3, 2)))
    ax.text(3.45, 1.1, "stipend = lost pay", fontsize=7.5, color=INK, ha="right")
    ax.set_xticks(x, [tl[t] for t in types], fontsize=8, color=INK)
    ax.set_ylabel("Union stipend / after-tax pay lost (log scale)")
    ax.set_ylim(0.004, 20)
    ax.set_yticks([0.01, 0.1, 1, 10], ["0.01x", "0.1x", "1x", "10x"])
    ygrid(ax)
    ax.legend(loc="upper right", ncols=3)
    title(fig, "The stipend more than covers minor leaguers' lost pay; veterans bear their own",
          "Opt-in MLBPA stipend ($30K/month Apr-Sep) relative to after-tax salary lost, by player type", size=10.5)
    caption(fig, "ESTIMATED from ASSUMED player balance sheets (config p4.liquidity_types), 2025 tax brackets "
            "(ASSUMED), agent fee 4-5% (ASSUMED);\nstipend schedule PARTIAL (press reports); pay schedule VERIFIED "
            "(Uniform Player's Contract). Source: outputs/tables/p4_h3_liquidity.csv.")
    save(fig, name, d)


# ---------------------------------------------------------------- fig07 Gini
def fig_gini(name="fig07_payroll_gini"):
    d = _t("p4_payroll_distribution_base.csv")
    regs = ["SQ", "CAP", "CF"]
    rl = {"SQ": "Status quo\n(luxury tax)", "CAP": "Cap only", "CF": "Cap + floor"}
    fig, axs = frame(h=4.3, top=0.95, bottom=0.95, left=0.6, ncols=2, gridspec_kw=dict(wspace=0.3))
    for ax, col, lab in ((axs[0], "team_gini", "Team payrolls"), (axs[1], "player_gini", "Individual player pay")):
        x = np.arange(3)
        for j, (n, c) in enumerate(((30, ORANGE), (32, BLUE))):
            v = [d[(d.regime == r) & (d.n_clubs == n)][col].iloc[0] for r in regs]
            ax.bar(x + (j - 0.5) * 0.36, v, width=0.34, color=c, label=f"{n} clubs", edgecolor="white", linewidth=1)
            for xi, vi in zip(x + (j - 0.5) * 0.36, v):
                ax.text(xi, vi + 0.008, f"{vi:.3f}", ha="center", fontsize=6.8, color=INK)
        ax.set_xticks(x, [rl[r] for r in regs], fontsize=8, color=INK)
        ax.set_title(lab, fontsize=9.5, color=INK)
        ax.set_ylim(0, 0.75)
        ygrid(ax)
    axs[0].set_ylabel("Gini coefficient (0 = equal)")
    axs[0].legend(loc="upper right")
    title(fig, "Cap + floor equalizes team payrolls, not individual player pay",
          "Gini coefficients, 2028 regime applied to 2026 payrolls", size=10.2)
    caption(fig, "ESTIMATED. Team payrolls SOURCED (2026 CBT, M2); player salaries from B-Ref + Stats API with "
            "minimum imputed (ESTIMATED);\nexpansion-club payroll ASSUMED (25th percentile). Source: "
            "outputs/tables/p4_payroll_distribution_base.csv.")
    save(fig, name, d)


# ---------------------------------------------------------------- fig08 2026 payrolls vs proposed cap/floor
def fig_payrolls(name="fig08_cbt_payrolls_2026"):
    c = pd.read_csv(PROCESSED / "cbt_payroll.csv")
    c = c[c.season == 2026].sort_values("cbt_payroll", ascending=False)
    v = c.cbt_payroll / 1e6
    fig, ax = frame(h=4.4, top=0.95, bottom=0.95, left=0.65)
    x = np.arange(len(c))
    cols = [ORANGE if p > 258.2 else (BLUE if p < 180.2 else MUTED) for p in v]
    ax.bar(x, v, color=cols, width=0.72)
    for lvl, lab in ((258.2, "Proposed 2028 cap $258.2M"), (180.2, "Proposed 2028 floor $180.2M")):
        ax.axhline(lvl, color=INK, lw=1, ls=(0, (4, 2)))
        ax.text(len(c) - 0.5, lvl + 5, lab, ha="right", fontsize=8, color=INK)
    ax.set_xticks(x, c.team, rotation=90, fontsize=7, color=INK)
    ax.set_ylabel("2026 CBT payroll, $M")
    ygrid(ax)
    n_cap, n_floor = int((v > 258.2).sum()), int((v < 180.2).sum())
    title(fig, f"{n_cap} clubs sit above the proposed cap and {n_floor} below the floor",
          "End-of-2026 luxury-tax (CBT) payroll by club vs. MLB's Nov 3 proposal for 2028")
    caption(fig, "Source: Spotrac (MLB Luxury Tax tracker, spotrac.com/mlb/tax; transcribed by the author). Cap and "
            "floor SOURCED (MLB.com, Nov 3 2026).\nGrey = between floor and cap. Underlying payroll data not "
            "redistributed; rebuild per DATA_ACCESS.md.")
    save(fig, name, c[["team", "cbt_payroll", "label"]])


# ---------------------------------------------------------------- fig09 games lost
def fig_games(name="fig09_games_lost"):
    g = _t("p4_mc_by_games_lost.csv")
    g = g[g.scenario == "CF_32"]
    fig, ax = frame(h=4.2, top=0.95, bottom=0.85)
    x = np.arange(len(g))
    ax.bar(x - 0.19, g.p_both_vs_SQ30 * 100, width=0.36, color=BLUE, label="Both beat the status quo")
    ax.bar(x + 0.19, g.p_self_enforcing * 100, width=0.36, color=ORANGE,
           label="Both beat continuing the lockout (no side payment)")
    for xi, a, b in zip(x, g.p_both_vs_SQ30 * 100, g.p_self_enforcing * 100):
        ax.text(xi - 0.19, a + 1.5, f"{a:.0f}%", ha="center", fontsize=7.5, color=INK)
        ax.text(xi + 0.19, b + 1.5, f"{b:.0f}%", ha="center", fontsize=7.5, color=INK)
    ax.set_xticks(x, [f"{b}\n(n={n:,})" for b, n in zip(g.games_lost_band, g.n)], fontsize=8, color=INK)
    ax.set_xlabel("Regular-season games lost in 2027 (simulated)")
    ax.set_ylabel("% of simulations")
    ax.set_ylim(0, 110)
    ygrid(ax)
    ax.legend(loc="upper left")
    title(fig, "Lost games make the deal easier to accept, not better than the status quo",
          "Cap + floor + expansion (carryover), by games lost")
    caption(fig, f"ESTIMATED. Games-lost prior ASSUMED (35% none, 25% 1-30, 20% 31-60, 20% 61-162). {SEED_NOTE}.\n"
            "Source: outputs/tables/p4_mc_by_games_lost.csv.")
    save(fig, name, g)


# ---------------------------------------------------------------- fig10 NHL
def fig_nhl(name="fig10_nhl_cap"):
    g = _t("p3b_nhl_gap_series.csv")
    fig, ax = frame(h=4.2, top=0.95, bottom=0.85)
    for col, c in (("MLB", BLUE), ("NBA", ORANGE), ("NFL", AQUA)):
        s = g[["season", col]].dropna()
        ax.plot(s.season, s[col], color=c, lw=1.8, marker="o", ms=3)
        ax.text(s.season.iloc[-1] + 0.4, s[col].iloc[-1], f"NHL - {col}", fontsize=8, va="center", color=INK)
    ax.axvline(2005, color=INK, lw=1, ls=(0, (3, 2)))
    ax.text(2005.3, ax.get_ylim()[1] * 0.95, "2005 cap\n(season canceled)", fontsize=7.5, color=INK, va="top")
    ax.axhline(0, color=MUTED, lw=0.8)
    ax.set_xlim(1990, 2031)
    ax.set_ylabel("NHL Noll-Scully minus comparison league\n(lower = NHL relatively more balanced)")
    ygrid(ax)
    title(fig, "Whether the NHL's 2005 cap helped depends on the comparison league",
          "Noll-Scully gap, NHL vs. MLB, NBA and NFL, 1991-2026")
    caption(fig, "ESTIMATED from SOURCED standings (Lahman, Hockey/Basketball-Reference, nflverse). Pre-trend t=-3.6 "
            "vs. MLB, 0.4 vs. NBA; placebo-date p=0.20-0.71 (10-14 placebo years: low power).\nSource: outputs/tables/p3b_nhl_gap_series.csv, "
            "p3b_nhl_cap_event_study.csv.")
    save(fig, name, g)


# ---------------------------------------------------------------- fig11 expansion catch-up
def fig_catchup(name="fig11_expansion_catchup"):
    c = _t("p4_expansion_catchup.csv")
    cols = [("gap_yrs_1_5", "Years 1-5"), ("gap_yrs_6_10", "Years 6-10"), ("gap_yrs_11_20", "Years 11-20")]
    fig, ax = frame(h=4.2, top=0.95, bottom=0.85)
    rng = np.random.default_rng(1)
    for i, (col, lab) in enumerate(cols):
        v = c[col].dropna() * 100
        ax.scatter(i + rng.uniform(-0.12, 0.12, len(v)), v, s=36, color=BLUE, edgecolor="white", linewidth=1,
                   zorder=3)
        ax.plot([i - 0.25, i + 0.25], [v.mean()] * 2, color=INK, lw=2)
        ax.text(i + 0.28, v.mean(), f"mean {v.mean():+.1f} pts", va="center", fontsize=8, color=INK)
    ax.axhline(0, color=INK2, lw=0.8)
    ax.set_xticks(range(3), [lab for _, lab in cols], color=INK)
    ax.set_ylabel("Win% minus league median, percentage points")
    ax.set_xlim(-0.5, 2.9)
    ygrid(ax)
    title(fig, f"Past expansion clubs took a median {c.seasons_to_median.median():.0f} seasons to reach a median "
          "record", f"Each dot = one of {len(c)} expansion clubs since 1961, average gap over the period")
    caption(fig, "ESTIMATED from SOURCED standings (Lahman 1961-2021, MLB Stats API 2022-26).\n"
            "Source: outputs/tables/p4_expansion_catchup.csv.")
    save(fig, name, c)


# ---------------------------------------------------------------- fig12 buyer WTP vs appreciation
def new_owner_curve():
    from src.models.owner_npv import pv_table
    from src.models.payroll_sim import paths
    from src.sim.params import base
    p = base()
    pa = paths(p)
    rows = []
    for g in np.round(np.arange(0.03, 0.1301, 0.0025), 4):
        q = dict(p, franchise_g=float(g))
        pv = pv_table(q, pa)
        rows.append(dict(appreciation=g, wtp_CF_32=pv["CF_32"]["buyer_wtp_musd"],
                         wtp_SQ_32=pv["SQ_32"]["buyer_wtp_musd"], label="ESTIMATED"))
    return pd.DataFrame(rows), p


def fig_new_owner(name="fig12_buyer_wtp"):
    d, p = new_owner_curve()
    fig, ax = frame(h=4.3, top=0.95, bottom=0.85)
    ax.plot(d.appreciation * 100, d.wtp_SQ_32 / 1000, color=BLUE)
    ax.plot(d.appreciation * 100, d.wtp_CF_32 / 1000, color=ORANGE)
    ax.text(13.1, d.wtp_SQ_32.iloc[-1] / 1000 + 0.15, "No cap", fontsize=8, color=INK, va="center")
    ax.text(13.1, d.wtp_CF_32.iloc[-1] / 1000 - 0.15, "Cap + floor", fontsize=8, color=INK, va="center")
    ask = p["fee_busd"]
    ax.axhline(ask, color=INK, lw=1.2, ls=(0, (4, 2)))
    ax.text(3.2, ask + 0.12, f"Asked fee ${ask:.1f}B", fontsize=8, color=INK)
    ax.axhline(0, color=INK2, lw=0.8)
    for xv, lab in ((7.2, "2016-25: 7.2%\n(base)"), (11.1, "2012-25: 11.1%")):
        ax.axvline(xv, color=MUTED, lw=0.9, ls=(0, (3, 2)))
        ax.text(xv, ax.get_ylim()[1] * 0.97, lab, fontsize=7.2, color=INK, ha="center", va="top",
                bbox=dict(fc="white", ec="none", pad=1))
    ax.set_xlim(3, 14.5)
    ax.set_xlabel("Annual franchise appreciation, % (nominal)")
    ax.set_ylabel("Most a buyer would pay per club, $B (fee year)")
    ygrid(ax)
    title(fig, "At recent appreciation rates, buyers would not pay $2.5B",
          "Expansion buyer's willingness to pay: PV of operating cash flow + 2046 club value, 8% discount", size=10.5)
    caption(fig, "ESTIMATED. Club value = median 2025 Forbes value (via Wikipedia, ESTIMATED) x new-club relative revenue, "
            "compounded at the rate shown; discount ASSUMED.\nSource: outputs/tables/p4_new_owner_npv_base.csv, "
            "outputs/figures/data/fig12_buyer_wtp.csv.")
    save(fig, name, d)


# ---------------------------------------------------------------- fig13 balance-cost appendix
def fig_balance_cost(name="fig13_balance_cost_appendix"):
    b = _t("p4_mc_balance_cost_appendix.csv")
    fig, ax = frame(h=4.2, top=0.95, bottom=1.0)
    for k, c in (("SQ_32", BLUE), ("CF_32", ORANGE), ("CFE_32", AQUA)):
        s = b[b.scenario == k].sort_values("loss_first_season")
        x = np.r_[0, s.loss_first_season * 100]
        y = np.r_[s.p_both_better_no_cost.iloc[0], s.p_both_better_vs_SQ30] * 100
        ax.plot(x, y, color=c, marker="o", ms=5)
        ax.text(3.08, y[-1], f"{NAMES[k]}: {y[-1]:.0f}%", fontsize=8, va="center", color=INK)
        ax.text(-0.08, y[0], f"{y[0]:.0f}%", fontsize=7.5, va="center", ha="right", color=INK)
    ax.set_xlim(-0.4, 5.4)
    ax.set_ylim(0, 105)
    ax.set_xticks([0, 1, 2, 3], ["None\n(baseline)", "1%", "2%", "3%"])
    ax.set_xlabel("Revenue lost to weaker balance in the first expansion season, fading to 0 over 9 seasons")
    ax.set_ylabel("% of simulations both sides gain")
    ygrid(ax)
    title(fig, "Appendix: a temporary balance cost leaves expansion intact but weakens MLB's package",
          "Illustrative scenario only; not part of the baseline")
    caption(fig, "ESTIMATED; loss sizes ASSUMED for illustration (config p4.balance_cost_appendix_*). "
            f"{SEED_NOTE}.\nSource: outputs/tables/p4_mc_balance_cost_appendix.csv.")
    save(fig, name, b)


ALL = [fig_both_better, fig_waterfall, fig_share, fig_revenue_window, fig_tornado, fig_liquidity, fig_gini,
       fig_payrolls, fig_games, fig_nhl, fig_catchup, fig_new_owner, fig_balance_cost]


def main(offline: bool = False):
    setup()
    for f in ALL:
        f()
    print(f"{len(ALL)} figures -> {FIGURES}")


if __name__ == "__main__":
    main()
