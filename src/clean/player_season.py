"""Build the MLB player-season panel (1990-2026) from Baseball-Reference WAR files + Lahman salaries.

One row per player-season (stints combined). Columns: player_ID, mlb_ID, season, team (stint-1 franch),
G, PA, IPouts, WAR (bat+pitch), salary (Lahman <=2016 preferred, else B-Ref), salary_source,
service_proxy (ESTIMATED), tier (ESTIMATED), salary_2026usd.
Player-level data are NOT committed (Sports-Reference terms); rebuild with run_all.py.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.ingest import bref, lahman
from src.ingest.payrolls import BREF2FR
from src.utils.config import assumptions
from src.utils.io import PROCESSED


def build() -> pd.DataFrame:
    b, p = bref.load("bat"), bref.load("pitch")
    keys = ["player_ID", "year_ID"]
    bat = b.groupby(keys).agg(name=("name_common", "first"), mlb_ID=("mlb_ID", "first"), age=("age", "first"),
                              G_bat=("G", "sum"), PA=("PA", "sum"), WAR_bat=("WAR", "sum"),
                              salary_bref=("salary", "max"))
    pit = p.groupby(keys).agg(G_pit=("G", "sum"), IPouts=("IPouts", "sum"), WAR_pit=("WAR", "sum"),
                              salary_bref_p=("salary", "max"))
    team = (pd.concat([b[keys + ["stint_ID", "team_ID"]], p[keys + ["stint_ID", "team_ID"]]])
            .sort_values("stint_ID").groupby(keys).team_ID.first())
    d = bat.join(pit, how="outer").join(team).reset_index().rename(columns={"year_ID": "season"})
    d["salary_bref"] = d.salary_bref.fillna(d.salary_bref_p)
    d["WAR"] = d.WAR_bat.fillna(0) + d.WAR_pit.fillna(0)
    d["G"] = d[["G_bat", "G_pit"]].max(axis=1)
    d = d.sort_values(["player_ID", "season"])
    d["service_proxy"] = d.groupby("player_ID").cumcount()  # prior seasons with an appearance
    d["first_season"] = d.groupby("player_ID").season.transform("min")
    d = d[d.season >= 1990].copy()
    d["franch"] = d.team_ID.map(BREF2FR)

    # Lahman salaries (official, <=2016) take precedence
    ppl = lahman.table("People")[["playerID", "bbrefID"]].dropna()
    sal = lahman.table("Salaries").merge(ppl, on="playerID")
    sal = sal.groupby(["bbrefID", "yearID"]).salary.sum().rename("salary_lahman").reset_index()
    d = d.merge(sal, left_on=["player_ID", "season"], right_on=["bbrefID", "yearID"], how="left") \
         .drop(columns=["bbrefID", "yearID", "salary_bref_p"])
    d["salary"] = d.salary_lahman.fillna(d.salary_bref)
    d["salary_source"] = np.select([d.salary_lahman.notna(), d.salary_bref.notna()], ["LAHMAN", "BREF"], "NONE")
    cpi = pd.read_csv(PROCESSED / "cpi_annual.csv").set_index("year").to_2026_usd
    d["salary_2026usd"] = d.salary * d.season.map(cpi)

    a = assumptions()["player_tiers"]
    pre, arb, star = a["pre_arb_max_service"]["value"], a["arb_max_service"]["value"], a["star_salary_2026usd"]["value"]
    d["tier"] = np.select(
        [d.service_proxy <= pre, d.service_proxy <= arb, d.salary_2026usd >= star],
        ["pre_arb", "arb", "star"], "fa_mid")
    d["tier_label"] = "ESTIMATED"
    d["level"] = "MLB"
    return d


def main(offline: bool = False):
    d = build()
    d.to_csv(PROCESSED / "player_season.csv", index=False)
    print(f"player_season: {len(d):,} rows; salary coverage by source:\n"
          f"{d.groupby(pd.cut(d.season, [1989, 2016, 2026])).salary_source.value_counts(normalize=True).round(3)}")


if __name__ == "__main__":
    main()
