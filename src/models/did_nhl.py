"""Phase 3b: the NHL's 2005 hard cap as a (weak) natural experiment.

Outcome: league-season Noll-Scully ratio (NHL measured on points% [main] and wins/GP [alt]).
Design (one treated league -> no conventional DiD SEs):
  1. Event study: gap_t = NS_NHL,t - NS_comparison,t ; effect = mean(post) - mean(pre); pre-trend slope test.
     Comparisons: MLB (uncapped; main), NBA (soft cap), NFL (hard cap since 1994; data from 1999).
  2. Placebo-in-time permutation: the same statistic at every fake break year T* (windows not touching 2005).
  3. Placebo-in-space: the 2006 break applied to MLB/NBA/NFL vs the remaining non-NHL leagues.
  4. Demeaned synthetic control (convex weights on MLB, NBA; pre 1991-2004).
Confounds (cannot be separated): 2004-05 lost season, shootout/ties abolished, OT-loss points, rule
changes (obstruction crackdown), revenue sharing introduced in the same CBA, 2017/2021 NHL expansion.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.optimize import minimize

from src.utils.io import TABLES

T0 = 2006            # first capped season (2005-06)
PRE = (1991, 2004)
POST_MAIN = (2006, 2016)
POST_LONG = (2006, 2026)
EXCLUDE = {1995}     # 1994-95 NHL lockout-shortened 48-game season handled by dropping; see sensitivity


def series() -> pd.DataFrame:
    s = pd.read_csv(TABLES / "p3a_balance_by_season.csv")
    return s.pivot(index="season", columns="league", values="noll_scully")


def gap_effect(w: pd.DataFrame, treat: str, comp: str, pre, post, exclude=EXCLUDE):
    g = (w[treat] - w[comp]).dropna()
    g = g[~g.index.isin(exclude)]
    pre_g, post_g = g.loc[pre[0]:pre[1]], g.loc[post[0]:post[1]]
    if len(pre_g) < 3 or len(post_g) < 3:
        return None
    eff = post_g.mean() - pre_g.mean()
    se_naive = np.sqrt(pre_g.var(ddof=1) / len(pre_g) + post_g.var(ddof=1) / len(post_g))
    slope, intercept = np.polyfit(pre_g.index, pre_g.values, 1)
    resid = np.asarray(pre_g.values - (slope * pre_g.index.values + intercept))
    se_slope = np.sqrt(resid.var(ddof=2) / ((pre_g.index.values - pre_g.index.values.mean()) ** 2).sum())
    # trend-adjusted effect: extrapolate pre-trend into post period
    eff_trend = float(np.mean(post_g.values - (slope * post_g.index.values + intercept)))
    return dict(effect=eff, se_naive=se_naive, pre_slope=slope, pre_slope_t=slope / se_slope,
                effect_trend_adj=eff_trend, n_pre=len(pre_g), n_post=len(post_g))


def placebo_time(w, treat, comp, width=6):
    """Fake breaks T*: pre [T*-width, T*-1], post [T*, T*+width-1]; skip windows containing 2005."""
    out = []
    for T in range(w.index.min() + width, w.index.max() - width + 2):
        pre, post = (T - width, T - 1), (T, T + width - 1)
        if pre[0] <= 2005 <= post[1]:
            continue
        r = gap_effect(w, treat, comp, pre, post, exclude=EXCLUDE | {2005})
        if r:
            out.append(dict(T=T, effect=r["effect"]))
    return pd.DataFrame(out)


def synth(w, treat, donors, pre=PRE):
    d = w[[treat, *donors]].loc[pre[0]:].dropna()
    d = d[~d.index.isin(EXCLUDE)]
    p = d.loc[:pre[1]]
    Y1, Y0 = p[treat] - p[treat].mean(), p[donors] - p[donors].mean()
    k = len(donors)
    obj = lambda v: ((Y1 - Y0.values @ v) ** 2).sum()  # noqa: E731
    res = minimize(obj, np.ones(k) / k, bounds=[(0, 1)] * k,
                   constraints=({"type": "eq", "fun": lambda v: v.sum() - 1},))
    wts = res.x
    synth_series = p[treat].mean() + (d[donors] - p[donors].mean()).values @ wts
    gap = d[treat] - synth_series
    pre_rmspe = np.sqrt((gap.loc[:pre[1]] ** 2).mean())
    post_main = gap.loc[POST_MAIN[0]:POST_MAIN[1]]
    return dict(weights=dict(zip(donors, [round(float(x), 3) for x in wts])), pre_rmspe=pre_rmspe,
                post_gap_main=post_main.mean(), rmspe_ratio=np.sqrt((post_main ** 2).mean()) / pre_rmspe,
                gap_series=gap)


def main(offline: bool = False):
    w = series()
    rows, plac = [], []
    for treat in ("NHL", "NHL_wins"):
        for comp in ("MLB", "NBA", "NFL"):
            for post_lab, post in (("2006-2016", POST_MAIN), ("2006-2026", POST_LONG)):
                pre = PRE if comp != "NFL" else (1999, 2004)
                r = gap_effect(w, treat, comp, pre, post)
                if not r:
                    continue
                pt = placebo_time(w, treat, comp)
                actual6 = gap_effect(w, treat, comp, (1999, 2004), (2006, 2011))["effect"]
                p_perm = float(np.mean(np.abs(pt.effect) >= abs(actual6))) if len(pt) else np.nan
                rows.append(dict(treated=treat, comparison=comp, pre=f"{pre[0]}-{pre[1]}", post=post_lab, **r,
                                 effect_6yr_window=actual6, n_placebo_years=len(pt), p_placebo_time=p_perm,
                                 exclusions="1995 (48-game season); 2005 canceled",
                                 se_type="naive two-sample (illustrative only); inference = placebo permutation",
                                 label="ESTIMATED"))
    tab = pd.DataFrame(rows)
    # placebo-in-space: pretend another league was treated in 2006 (comparisons exclude NHL)
    for fake in ("MLB", "NBA", "NFL"):
        for comp in ("MLB", "NBA", "NFL"):
            if comp == fake:
                continue
            pre = PRE if "NFL" not in (fake, comp) else (1999, 2004)
            r = gap_effect(w, fake, comp, pre, POST_MAIN, exclude=set())
            if r:
                plac.append(dict(placebo_treated=fake, comparison=comp, effect=r["effect"],
                                 pre_slope_t=r["pre_slope_t"]))
    plac = pd.DataFrame(plac)
    sc = synth(w, "NHL", ["MLB", "NBA"])
    sc_w = synth(w, "NHL_wins", ["MLB", "NBA"])
    sc_tab = pd.DataFrame([dict(treated="NHL", **{k: v for k, v in sc.items() if k != "gap_series"}),
                           dict(treated="NHL_wins", **{k: v for k, v in sc_w.items() if k != "gap_series"})])
    sc_tab["weights"] = sc_tab.weights.astype(str)
    tab.to_csv(TABLES / "p3b_nhl_cap_event_study.csv", index=False)
    plac.to_csv(TABLES / "p3b_nhl_placebo_space.csv", index=False)
    sc_tab.to_csv(TABLES / "p3b_nhl_synth.csv", index=False)
    pd.DataFrame({"NHL": sc["gap_series"], "NHL_wins": sc_w["gap_series"]}).to_csv(TABLES / "p3b_nhl_synth_gap.csv")
    pd.DataFrame({c: w["NHL"] - w[c] for c in ("MLB", "NBA", "NFL")}).to_csv(TABLES / "p3b_nhl_gap_series.csv")
    cols = ["treated", "comparison", "post", "effect", "effect_trend_adj", "pre_slope_t", "effect_6yr_window",
            "p_placebo_time"]
    print(tab[cols].round(3).to_string(index=False))
    print("\nplacebo-in-space (fake 2006 treatment):\n", plac.round(3).to_string(index=False))
    print("\nsynthetic control:\n", sc_tab.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
