"""Phase 3d: expansion talent dilution: league-season event study around MLB expansions.

Units: AL, NL (league-seasons 1950-2021, Lahman) and MLB pooled. Events (expansion seasons):
  1961 AL (+LAA, WS2), 1962 NL (+NYM, HOU), 1969 AL & NL (+KCR, SEP / +MON, SDP),
  1977 AL (+SEA, TOR), 1993 NL (+COL, FLA), 1998 AL/NL/MLB (+TBD, ARI; MIL moved AL->NL).
Outcomes per league-season (all computed from Lahman box totals; label ESTIMATED):
  sd_wpct, noll_scully (= sd_wpct / (0.5/sqrt(G))), noll_scully_ex_new (drops expansion clubs' first 3 seasons), runs/game, SD and P90-P10 of OPS (qualified batters:
  PA >= 3.1 x team games), SD of ERA (qualified pitchers: IP >= 1 x team games).
Effect = mean(post: t..t+2) - mean(pre: t-3..t-1) ["raw"], and post minus a linear trend fitted on t-5..t-1
["trend"]. Inference: placebo years (no expansion within +/-3 years in either league), empirical
percentile of each event; pooled mean vs. resampled placebo means. Short seasons (1972, 1981, 1994, 1995,
2020) are handled by Noll-Scully's G-normalisation; variant "ex_short" drops them from windows.
Descriptive, not causal: expansions coincide with rule changes (1969 mound lowered; 1973 DH; 1993 Coors;
1998 high-offence era).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.ingest.lahman import table
from src.utils.io import TABLES

YEARS = (1950, 2021)
EVENTS = [("AL", 1961), ("NL", 1962), ("AL", 1969), ("NL", 1969), ("MLB", 1969),
          ("AL", 1977), ("NL", 1993), ("AL", 1998), ("NL", 1998), ("MLB", 1998)]
EXP_YEARS = sorted({y for _, y in EVENTS})
SHORT = {1972, 1981, 1994, 1995, 2020}
OUTCOMES = ["sd_wpct", "noll_scully", "noll_scully_ex_new", "runs_per_game", "sd_ops", "ops_p90_p10", "sd_era"]
SEED = 20261202


def league_measures() -> pd.DataFrame:
    t = table("Teams")
    t = t[t.yearID.between(*YEARS) & t.lgID.isin(["AL", "NL"])].copy()
    t["wpct"] = t.W / (t.W + t.L)
    first = table("Teams").groupby("franchID").yearID.min()
    t["new_club"] = t.franchID.map(first).isin(EXP_YEARS) & (t.yearID - t.franchID.map(first) < 3)
    bat = table("Batting")
    bat = bat[bat.yearID.between(*YEARS) & bat.lgID.isin(["AL", "NL"])]
    pit = table("Pitching")
    pit = pit[pit.yearID.between(*YEARS) & pit.lgID.isin(["AL", "NL"])]
    rows = []
    for unit in ("AL", "NL", "MLB"):
        lg = ["AL", "NL"] if unit == "MLB" else [unit]
        for y, d in t[t.lgID.isin(lg)].groupby("yearID"):
            g = d.G.mean()
            sd = d.wpct.std(ddof=0)
            old = d[~d.new_club]
            sd_old = old.wpct.std(ddof=0)
            b = bat[(bat.yearID == y) & bat.lgID.isin(lg)].fillna(0)
            b = b.groupby("playerID")[["AB", "H", "2B", "3B", "HR", "BB", "HBP", "SF", "SH"]].sum()
            b["PA"] = b.AB + b.BB + b.HBP + b.SF + b.SH
            b = b[b.PA >= 3.1 * g]
            obp = (b.H + b.BB + b.HBP) / (b.AB + b.BB + b.HBP + b.SF)
            slg = (b.H + b["2B"] + 2 * b["3B"] + 3 * b.HR) / b.AB
            ops = obp + slg
            p = pit[(pit.yearID == y) & pit.lgID.isin(lg)].groupby("playerID")[["IPouts", "ER"]].sum()
            p = p[p.IPouts / 3 >= g]
            era = 27 * p.ER / p.IPouts
            rows.append(dict(unit=unit, season=y, n_teams=len(d), G=g, sd_wpct=sd, noll_scully=sd / (0.5 / np.sqrt(g)),
                             noll_scully_ex_new=sd_old / (0.5 / np.sqrt(old.G.mean())), n_new_clubs=int(d.new_club.sum()),
                             runs_per_game=d.R.sum() / d.G.sum(), sd_ops=ops.std(), n_qual_bat=len(b),
                             ops_p90_p10=ops.quantile(.9) - ops.quantile(.1), sd_era=era.std(), n_qual_pit=len(p),
                             label="ESTIMATED"))
    return pd.DataFrame(rows)


def window_effect(s: pd.Series, t0: int, drop_short: bool = False) -> tuple[float, float]:
    s = s.copy()
    if drop_short:
        s = s[~s.index.isin(SHORT)]
    pre, post = s[(s.index >= t0 - 3) & (s.index < t0)], s[(s.index >= t0) & (s.index <= t0 + 2)]
    raw = post.mean() - pre.mean()
    pre5 = s[(s.index >= t0 - 5) & (s.index < t0)]
    if len(pre5) >= 3 and len(post):
        b = np.polyfit(pre5.index.values, pre5.values, 1)
        trend = (post.values - np.polyval(b, post.index.values)).mean()
    else:
        trend = np.nan
    return raw, trend


def placebo_years(unit: str) -> list[int]:
    out = []
    for y in range(YEARS[0] + 5, YEARS[1] - 1):
        if all(abs(y - e) > 3 for e in EXP_YEARS):
            out.append(y)
    return out


def event_study(m: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    rows, pooled = [], []
    rng = np.random.default_rng(SEED)
    for variant, drop in (("all_seasons", False), ("ex_short", True)):
        for out in OUTCOMES:
            plac = {}
            for unit in ("AL", "NL", "MLB"):
                s = m[m.unit == unit].set_index("season")[out]
                plac[unit] = np.array([window_effect(s, y, drop) for y in placebo_years(unit)])
            pl_all = np.vstack([plac["AL"], plac["NL"]])
            ev = []
            for unit, y in EVENTS:
                s = m[m.unit == unit].set_index("season")[out]
                raw, trend = window_effect(s, y, drop)
                pl = plac[unit]
                pre_n = m[(m.unit == unit) & (m.season == y - 1)].n_teams.iloc[0]
                post_n = m[(m.unit == unit) & (m.season == y)].n_teams.iloc[0]
                r = dict(variant=variant, outcome=out, unit=unit, event=y, teams_pre=pre_n, teams_post=post_n,
                         pct_team_increase=100 * (post_n / pre_n - 1), effect_raw=raw, effect_trend=trend,
                         placebo_sd_raw=np.nanstd(pl[:, 0]),
                         pctile_raw=(pl[:, 0] < raw).mean(), pctile_trend=np.nanmean(pl[:, 1] < trend),
                         p_two_sided_raw=2 * min((pl[:, 0] <= raw).mean(), (pl[:, 0] >= raw).mean()),
                         n_placebo=len(pl), label="ESTIMATED")
                rows.append(r)
                if unit != "MLB":
                    ev.append((raw, trend))
            ev = np.array(ev)
            k = len(ev)
            draws = np.array([pl_all[rng.choice(len(pl_all), k, replace=False)].mean(0) for _ in range(5000)])
            for j, kind in enumerate(("raw", "trend")):
                mu = ev[:, j].mean()
                d = draws[:, j][~np.isnan(draws[:, j])]
                pooled.append(dict(variant=variant, outcome=out, kind=kind, n_events=k, mean_event_effect=mu,
                                   placebo_mean=d.mean(), placebo_sd=d.std(),
                                   p_two_sided=2 * min((d <= mu).mean(), (d >= mu).mean()),
                                   n_placebo_years=len(pl_all), resamples=5000,
                                   se_type="placebo-in-time permutation (AL+NL league-seasons)",
                                   sample=f"{YEARS[0]}-{YEARS[1]}", fe="none", label="ESTIMATED"))
    return pd.DataFrame(rows), pd.DataFrame(pooled)


def main(offline: bool = False):
    m = league_measures()
    m.to_csv(TABLES / "p3d_league_season_dispersion.csv", index=False)
    ev, pooled = event_study(m)
    ev.to_csv(TABLES / "p3d_expansion_events.csv", index=False)
    pooled.to_csv(TABLES / "p3d_expansion_pooled.csv", index=False)
    print(pooled.round(4).to_string(index=False))
    print(ev[(ev.variant == "all_seasons") & ev.outcome.isin(["noll_scully", "sd_ops"])]
          [["outcome", "unit", "event", "pct_team_increase", "effect_raw", "effect_trend", "pctile_raw"]]
          .round(3).to_string(index=False))


if __name__ == "__main__":
    main()
