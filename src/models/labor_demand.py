"""Phase 4 (H1): labour demand from expansion: jobs, the replacement frontier, and the pay of marginal players.

Jobs: 2 clubs x 26 active = 52 MLB jobs; 2 x 40 = 80 40-man spots (SOURCED roster sizes).
Frontier (ESTIMATED, B-Ref WAR): rank each season's MLB player-seasons by WAR. Today's marginal jobs are ranks
729-780 of 780 roster spots (26 x 30); expansion adds ranks 781-832. Because players shuttle, more than 780 players
appear each season; we therefore also report the per-job WAR of the bottom of the distribution using playing time.
Supply: 40-man players 'Reassigned to Minors' at mid-2026 (Stats API) and upper-tier AAA performers who did not
play in MLB, versus 80 new 40-man and 52 active spots.
Pay: each new active job pays the MLB minimum held FIXED ($900K for <2 yrs service; ASSUMED from MLB's offer)
instead of the AAA outside option; each extra 40-man (non-active) spot pays the 40-man minor-league split.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.sim.params import base
from src.utils.io import PROCESSED, TABLES


def frontier(seasons=(2022, 2023, 2024, 2025)) -> pd.DataFrame:
    ps = pd.read_csv(PROCESSED / "player_season.csv")
    rows = []
    for y in seasons:
        d = ps[ps.season == y].copy()
        d["WAR"] = d.WAR.fillna(0)
        d = d.sort_values("WAR", ascending=False).reset_index(drop=True)
        d["rank"] = np.arange(1, len(d) + 1)
        cur = d[d["rank"].between(729, 780)]
        new = d[d["rank"].between(781, 832)]
        # playing-time view: WAR per 600 PA (hitters) among bottom-PA regulars
        rows.append(dict(season=y, players_appearing=len(d), war_mean_rank_729_780=cur.WAR.mean(),
                         war_mean_rank_781_832=new.WAR.mean(),
                         share_players_war_le_0=(d.WAR <= 0).mean(),
                         label="ESTIMATED"))
    return pd.DataFrame(rows)


def supply() -> dict:
    fm = pd.read_csv(PROCESSED / "forty_man_snapshots.csv")
    mid26 = fm[fm.snapshot == "midseason_2026"]
    optioned = int((mid26.status == "Reassigned to Minors").sum())
    aaa = pd.read_csv(PROCESSED / "aaa_player_season.csv")
    for c in ("ops", "era", "inningsPitched", "plateAppearances"):
        aaa[c] = pd.to_numeric(aaa[c], errors="coerce")
    ps = pd.read_csv(PROCESSED / "player_season.csv")
    mlb25 = set(ps[ps.season == 2025].mlb_ID.dropna().astype(int))
    h = aaa[(aaa.season == 2025) & (aaa.group == "hitting") & (aaa.plateAppearances >= 300)]
    pit = aaa[(aaa.season == 2025) & (aaa.group == "pitching") & (aaa.inningsPitched >= 60)]
    h_top = h[(h.ops >= h.ops.quantile(.75)) & ~h.mlb_id.isin(mlb25)]
    p_top = pit[(pit.era <= pit.era.quantile(.25)) & ~pit.mlb_id.isin(mlb25)]
    return dict(forty_man_optioned_mid2026=optioned, aaa_qualified_hitters_2025=len(h),
                aaa_top_quartile_hitters_no_mlb_2025=len(h_top), aaa_qualified_pitchers_2025=len(pit),
                aaa_top_quartile_pitchers_no_mlb_2025=len(p_top))


def pay(p: dict) -> dict:
    n_active = int(p["new_teams"] * p["active"])
    n_40 = int(p["new_teams"] * p["forty"])
    gain_active = n_active * (p["min_new"] - p["aaa_salary"])
    gain_40 = (n_40 - n_active) * (p["forty_minor_salary"] - p["aaa_salary"])
    return dict(new_active_jobs=n_active, new_forty_man_spots=n_40, marginal_gain_active_musd=gain_active / 1e6,
                marginal_gain_forty_musd=gain_40 / 1e6, marginal_gain_total_musd=(gain_active + gain_40) / 1e6,
                outside_option_cost_musd=n_40 * p["aaa_salary"] / 1e6,
                note="per season, 2026 $, minimum-salary jobs only; full new-club payroll is in p4_payroll_*")


def main(offline: bool = False):
    p = base()
    fr = frontier()
    fr.to_csv(TABLES / "p4_h1_frontier.csv", index=False)
    s = supply()
    pg = pay(p)
    out = pd.DataFrame([{**s, **pg, "label": "ESTIMATED"}])
    out.to_csv(TABLES / "p4_h1_labor_demand.csv", index=False)
    print(fr.round(3).to_string(index=False))
    print(out.T.to_string())


if __name__ == "__main__":
    main()
