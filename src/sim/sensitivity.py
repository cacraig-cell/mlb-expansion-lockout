"""Phase 4 one-at-a-time sensitivity (tornado) for the headline package: cap + floor + expansion (CF_32, carryover).

Each ranged parameter in config is moved to its low and high end with all others at base; games lost is moved
0 -> 162. Outcomes (PV 2026 $M vs status quo, 30 clubs):
  * players_nash   players' gain under generalized Nash bargaining (depends on beta and the disagreement point)
  * owner_package  per-incumbent-owner NPV of the package as proposed (no side payments)
  * both_margin    min(players' gain, owners' gain) of the package as proposed (> 0 = both better off)
Also writes a rank-correlation (Spearman) table from the Monte Carlo draws (a Sobol-lite global check).
Figures (static PNG, P4 working style; P5 restyles): outputs/figures/p4_tornado_*.png.
Colours: categorical slots 1-2 of the validated default palette (low end blue, high end orange); orange is < 3:1
on white, so every bar carries a direct value label and the numbers are in the CSV (relief rule).
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from src.models.bargaining import evaluate  # noqa: E402
from src.sim.params import RANGES, base  # noqa: E402
from src.utils.io import FIGURES, PROCESSED, TABLES  # noqa: E402

LOW, HIGH, INK, INK2 = "#257de0", "#f47230", "#191919", "#666666"
KEY = "CF_32"
LABELS = {"fee_busd": "Expansion fee per club ($B)", "first_season": "First expansion season",
          "central_share": "Central revenue share", "new_rev_rel_median": "New-club revenue vs median",
          "new_national_incr": "Incremental national revenue", "discount": "Discount rate",
          "growth": "Revenue growth", "revenue_2026_busd": "2026 league revenue ($B)",
          "beta_nash": "Players' bargaining power (beta)", "rev_def_ratio": "MLB revenue definition / $12.9B",
          "realloc": "Cap-only re-spend share", "phi_new_rev": "Players' share on new-club revenue",
          "new_pay_pctile": "New-club payroll percentile", "arb_share": "Arb share of payroll change",
          "floor_wins_beta": "Floor win effect (beta)", "var_cost_share": "Owner avoidable cost share",
          "post_stop_hit": "Post-stoppage revenue hit", "owner_rev_loss_share": "Revenue lost per lost game",
          "aaa_salary": "AAA salary", "forty_minor_salary": "40-man minor salary",
          "player_discount": "Players' discount rate", "horizon": "Horizon (years)",
          "escrow_rate": "Escrow withholding", "fixed_cost_scale": "Fixed-cost scale",
          "savings_scale": "Savings scale", "franchise_g": "Franchise appreciation", "games_lost": "Games lost in 2027 (0 / 162)"}
NO_MONEY_EFFECT = {"floor_wins_beta", "escrow_rate", "fixed_cost_scale", "savings_scale", "player_discount",
                   "arb_share", "realloc", "franchise_g"}   # do not affect CF_32 incumbent/player money outcomes


def outcomes(p: dict) -> dict:
    e = evaluate(p)
    nash_dP = e[f"{KEY}_dP"] + e[f"{KEY}_side_payment"]
    return dict(players_nash=nash_dP, owner_package=e[f"{KEY}_per_owner"],
                both_margin=min(e[f"{KEY}_dP"], e[f"{KEY}_dO"]))


def tornado() -> pd.DataFrame:
    b = base()
    b0 = outcomes(b)
    rows = []
    items = [(k, lo, hi) for k, lo, hi in RANGES if k not in NO_MONEY_EFFECT] + [("games_lost", 0, 162)]
    for k, lo, hi in items:
        res = {}
        for end, v in (("low", lo), ("high", hi)):
            p = dict(b)
            p[k] = v
            res[end] = outcomes(p)
        for o in b0:
            rows.append(dict(parameter=k, label=LABELS.get(k, k), low_value=lo, high_value=hi, outcome=o,
                             base=b0[o], at_low=res["low"][o], at_high=res["high"][o],
                             swing=max(res["high"][o], res["low"][o], b0[o]) - min(res["high"][o], res["low"][o], b0[o]), units="PV 2026 $M (owner: per owner)",
                             tag="ESTIMATED"))
    return pd.DataFrame(rows)


def plot(t: pd.DataFrame, outcome: str, title: str, fname: str, top: int = 10):
    d = t[t.outcome == outcome].sort_values("swing", ascending=False).head(top).iloc[::-1]
    base_ = d.base.iloc[0]
    fig, ax = plt.subplots(figsize=(7.2, 0.42 * len(d) + 1.4), dpi=200)
    y = np.arange(len(d))
    for i, r in enumerate(d.itertuples()):
        for val, col, inp in ((r.at_low, LOW, r.low_value), (r.at_high, HIGH, r.high_value)):
            ax.barh(i + (0.2 if col == LOW else -0.2), val - base_, left=base_, height=0.36, color=col,
                    edgecolor="white", linewidth=1)
            ax.text(val, i + (0.2 if col == LOW else -0.2), f" {val:,.0f} ", va="center",
                    ha="left" if val >= base_ else "right", fontsize=6.5, color=INK)
    ax.axvline(base_, color=INK2, lw=0.8)
    if outcome == "both_margin":
        ax.axvline(0, color=INK, lw=0.8, ls=(0, (3, 2)))
    ax.set_yticks(y, d.label, fontsize=7.5, color=INK)
    ax.tick_params(axis="x", labelsize=7, colors=INK2)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color("#cccccc")
    ax.grid(axis="x", color="#eeeeee", lw=0.6)
    ax.set_axisbelow(True)
    ax.set_title(title, fontsize=9, loc="left", color=INK)
    ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=LOW), plt.Rectangle((0, 0), 1, 1, color=HIGH)],
              labels=["input at low end of range", "input at high end of range"], fontsize=6.5, frameon=False,
              loc="lower right")
    fig.text(0.01, 0.01, f"Base = {base_:,.0f}. One-at-a-time; all other inputs at base. ESTIMATED from ASSUMED "
             "ranges (config/assumptions.yaml).", fontsize=6, color=INK2)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(FIGURES / fname)
    plt.close(fig)


def revenue_definition_window(lo=0.85, hi=1.10, n=251) -> pd.DataFrame:
    """Scan MLB's revenue definition (ratio to $12.9B): where does the package leave BOTH sides better off?"""
    b = base()
    rows = []
    for v in np.linspace(lo, hi, n):
        p = dict(b, rev_def_ratio=v)
        e = evaluate(p)
        rows.append(dict(rev_def_ratio=v, players_gain=e[f"{KEY}_dP"], owners_gain=e[f"{KEY}_dO"],
                         both_better=(e[f"{KEY}_dP"] > 0) and (e[f"{KEY}_dO"] > 0), tag="ESTIMATED"))
    return pd.DataFrame(rows)


def rank_corr() -> pd.DataFrame:
    f = PROCESSED / "p4_mc_draws.csv.gz"
    if not f.exists():
        return pd.DataFrame()
    m = pd.read_csv(f).copy()
    m["both_margin"] = np.minimum(m[f"{KEY}_dP"], m[f"{KEY}_dO"])
    ins = [k for k, *_ in RANGES] + ["games_lost"]
    rows = []
    for o in (f"{KEY}_dP", f"{KEY}_dO", "both_margin"):
        r = m[ins + [o]].rank().corr().loc[ins, o]
        for k, v in r.items():
            rows.append(dict(outcome=o, parameter=k, spearman=v, tag="ESTIMATED"))
    out = pd.DataFrame(rows)
    out["abs"] = out.spearman.abs()
    return out.sort_values(["outcome", "abs"], ascending=[True, False]).drop(columns="abs")


def main(offline: bool = False):
    t = tornado()
    t.to_csv(TABLES / "p4_tornado.csv", index=False)
    plot(t, "both_margin", "Cap + floor + 32 clubs: smaller of players' and owners' gain vs status quo ($M PV)",
         "p4_tornado_both_margin.png")
    plot(t, "players_nash", "Cap + floor + 32 clubs: players' gain under Nash bargaining ($M PV)",
         "p4_tornado_players_nash.png")
    plot(t, "owner_package", "Cap + floor + 32 clubs: NPV per incumbent owner, package as proposed ($M PV)",
         "p4_tornado_owner_package.png")
    w = revenue_definition_window()
    w.to_csv(TABLES / "p4_revenue_definition_window.csv", index=False)
    ok = w[w.both_better]
    print(f"both better off for revenue-definition ratio in [{ok.rev_def_ratio.min():.3f}, {ok.rev_def_ratio.max():.3f}]"
          if len(ok) else "no window")
    rc = rank_corr()
    rc.to_csv(TABLES / "p4_rank_correlation.csv", index=False)
    for o in ("both_margin", "players_nash", "owner_package"):
        print(o)
        print(t[t.outcome == o].sort_values("swing", ascending=False).head(8)
              [["parameter", "base", "at_low", "at_high", "swing"]].round(0).to_string(index=False))
    if len(rc):
        print(rc[rc.outcome == "both_margin"].head(8).round(3).to_string(index=False))


if __name__ == "__main__":
    main()
