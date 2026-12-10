"""Phase 3a: competitive balance, MLB vs NHL/NBA/NFL.

Per league-season:
  noll_scully = SD(win%) / (0.5 / sqrt(G_median))   [idealized SD for equal-strength teams]
  Note NHL: points% includes OT-loss points and (pre-2005) ties -> idealized-SD benchmark is approximate;
  we also report NHL on wins/GP (W_share). NFL ties counted as half wins.
Rolling windows (10 seasons):
  title_hhi_norm   = normalized HHI of championships: (sum s_i^2 - 1/N) / (1 - 1/N), s_i = titles share
  playoff_gini     = Gini of playoff appearances across franchises
  persistence      = OLS slope of win%_t on win%_{t-1} (pooled within window)
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.utils.io import PROCESSED, TABLES

WINDOW = 10


def league_panel() -> pd.DataFrame:
    m = pd.read_csv(PROCESSED / "team_season.csv")
    mlb = pd.DataFrame(dict(league="MLB", season=m.season, team=m.franch, W=m.W, L=m.L, G=m.W + m.L,
                            win_pct=m.win_pct, playoff=m.playoff, champion=m.ws_champ))
    o = pd.read_csv(PROCESSED / "other_leagues_team_season.csv")
    o = o[["league", "season", "team", "W", "L", "G", "win_pct", "playoff", "champion"]].copy()
    nhl_w = o[o.league == "NHL"].copy()
    nhl_w["league"], nhl_w["win_pct"] = "NHL_wins", nhl_w.W / nhl_w.G
    return pd.concat([mlb, o, nhl_w], ignore_index=True)


def gini(x) -> float:
    x = np.sort(np.asarray(x, float))
    n = len(x)
    if n == 0 or x.sum() == 0:
        return np.nan
    return float((2 * np.arange(1, n + 1) - n - 1) @ x / (n * x.sum()))


def season_measures(p: pd.DataFrame) -> pd.DataFrame:
    g = p.groupby(["league", "season"])
    out = g.agg(n_teams=("team", "size"), G=("G", "median"), sd_win=("win_pct", lambda s: s.std(ddof=0)),
                mean_win=("win_pct", "mean")).reset_index()
    out["ideal_sd"] = 0.5 / np.sqrt(out.G)
    out["noll_scully"] = out.sd_win / out.ideal_sd
    return out


def rolling_measures(p: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for lg, d in p.groupby("league"):
        d = d.sort_values(["team", "season"]).copy()
        d["win_lag"] = d.groupby("team").win_pct.shift()
        d["season_lag"] = d.groupby("team").season.shift()
        seasons = sorted(d.season.unique())
        for end in seasons:
            win = d[(d.season > end - WINDOW) & (d.season <= end)]
            if win.season.nunique() < WINDOW - 1:  # allow one missing season (e.g. NHL 2005)
                continue
            titles = win.groupby("team").champion.sum()
            n = win.team.nunique()
            s = titles / titles.sum() if titles.sum() else titles
            hhi = (s ** 2).sum()
            pp = win[win.win_lag.notna() & ((win.season - win.season_lag) <= 2)]
            slope = np.polyfit(pp.win_lag, pp.win_pct, 1)[0] if len(pp) > 20 else np.nan
            rows.append(dict(league=lg, window_end=end, n_franchises=n,
                             title_hhi_norm=(hhi - 1 / n) / (1 - 1 / n), distinct_champions=int((titles > 0).sum()),
                             playoff_gini=gini(win.groupby("team").playoff.sum()), persistence=slope))
    return pd.DataFrame(rows)


def summary(sm: pd.DataFrame, rm: pd.DataFrame) -> pd.DataFrame:
    eras = [(1991, 2004), (2006, 2016), (2017, 2026)]
    rows = []
    for lg in sm.league.unique():
        for a, b in eras:
            s = sm[(sm.league == lg) & sm.season.between(a, b) & ~sm.season.isin([1994, 1995, 2020])]
            r = rm[(rm.league == lg) & (rm.window_end == min(b, rm[rm.league == lg].window_end.max()))]
            rows.append(dict(league=lg, era=f"{a}-{b}", n_seasons=len(s), noll_scully_mean=s.noll_scully.mean(),
                             noll_scully_sd=s.noll_scully.std(),
                             title_hhi_norm_window_end=r.title_hhi_norm.mean(),
                             persistence_window_end=r.persistence.mean(), label="ESTIMATED"))
    return pd.DataFrame(rows)


def main(offline: bool = False):
    p = league_panel()
    sm, rm = season_measures(p), rolling_measures(p)
    sm.to_csv(TABLES / "p3a_balance_by_season.csv", index=False)
    rm.to_csv(TABLES / "p3a_balance_rolling10.csv", index=False)
    s = summary(sm, rm)
    s.to_csv(TABLES / "p3a_balance_summary.csv", index=False)
    print(s.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
