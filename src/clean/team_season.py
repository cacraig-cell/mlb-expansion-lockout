"""Build the MLB team-season panel, 1990-2026.

Columns: season, franch, lg, G, W, L, win_pct, R, RA, playoff, lg_champ, ws_champ,
payroll (+source/label/coverage/rel_unc), payroll_2026usd, rel_payroll, market, market_pop,
forbes_* (if manual M3 present), and provenance labels.
Sources: Lahman Teams (<=2021), MLB Stats API standings/postseason (2022-2026).
"""
from __future__ import annotations

import re

import numpy as np
import pandas as pd
import yaml

from src.ingest import lahman
from src.utils.io import MANUAL, PROCESSED, ROOT

CFG = yaml.safe_load((ROOT / "config" / "franchises.yaml").read_text())["franchises"]


def market_for(franch: str, season: int) -> str:
    eras = CFG[franch]["cbsa"]
    keys = sorted(int(k) for k in eras)
    k = max([y for y in keys if y <= season], default=keys[0])
    return str(eras[k])


def results() -> pd.DataFrame:
    t = lahman.table("Teams")
    t = t[t.yearID.between(1990, 2021)]
    lah = pd.DataFrame(dict(
        season=t.yearID, franch=t.franchID, lg=t.lgID, G=t.G, W=t.W, L=t.L, R=t.R, RA=t.RA,
        playoff=((t.DivWin == "Y") | (t.WCWin == "Y")).astype(int),
        lg_champ=(t.LgWin == "Y").astype(int), ws_champ=(t.WSWin == "Y").astype(int),
        results_source="LAHMAN"))
    # 2020 expanded postseason (16 teams): Lahman DivWin/WCWin may not flag all; patch from LgWin flags not
    # possible -> use Stats API postseason for 2020 too where available (see below).
    st = pd.read_csv(PROCESSED / "statsapi_standings.csv")
    ps = pd.read_csv(PROCESSED / "statsapi_postseason.csv")
    # 2020 (16-team expanded postseason): take playoff flags from the Stats API schedule
    p20 = set(ps.loc[ps.season == 2020, "franch"])
    if p20:
        lah.loc[lah.season == 2020, "playoff"] = lah.loc[lah.season == 2020, "franch"].isin(p20).astype(int)
    new = st[st.season >= 2022].copy()
    new["lg"] = new.league_id.map({103: "AL", 104: "NL"})
    new["G"] = new.W + new.L
    new = new.merge(ps, on=["season", "franch"], how="left")
    for c in ("playoff", "lg_champ", "ws_champ"):
        new[c] = new[c].fillna(0).astype(int)
    new["results_source"] = "STATSAPI"
    cols = ["season", "franch", "lg", "G", "W", "L", "R", "RA", "playoff", "lg_champ", "ws_champ", "results_source"]
    d = pd.concat([lah[cols], new[cols]], ignore_index=True)
    d["win_pct"] = d.W / (d.W + d.L)
    return d


def forbes() -> pd.DataFrame:
    """Forbes valuations keyed by the SEASON valued (Forbes list released in spring of season+1).
    Base: Wikipedia-cited values (src/ingest/forbes_wiki.py; revenue/OI missing). Manual M3 files
    data/manual/forbes_mlb_<RELEASE YEAR>.csv override them and add revenue / operating income."""
    cols = ["season", "franch", "forbes_value_busd", "forbes_revenue_musd", "forbes_operating_income_musd",
            "forbes_source"]
    base = pd.DataFrame(columns=cols)
    f0 = PROCESSED / "forbes_valuations.csv"
    if f0.exists():
        w = pd.read_csv(f0)
        base = pd.DataFrame(dict(season=w.season, franch=w.franch, forbes_value_busd=w.forbes_value_musd / 1000,
                                 forbes_revenue_musd=w.forbes_revenue_musd,
                                 forbes_operating_income_musd=w.forbes_operating_income_musd,
                                 forbes_source="WIKIPEDIA_CITING_FORBES"))
    rows = []
    from src.ingest.payrolls import team_to_franch
    for f in sorted(MANUAL.glob("forbes_mlb_*.csv")):
        release = int(re.search(r"(\d{4})", f.stem).group(1))
        d = pd.read_csv(f)
        d.columns = [c.lower().strip() for c in d.columns]
        for _, r in d.iterrows():
            rows.append(dict(season=release - 1, franch=team_to_franch(r.get("team")),
                             forbes_value_busd=r.get("value_busd"), forbes_revenue_musd=r.get("revenue_musd"),
                             forbes_operating_income_musd=r.get("operating_income_musd"), forbes_source="MANUAL_M3"))
    man = pd.DataFrame(rows, columns=cols)
    out = pd.concat([man, base], ignore_index=True).drop_duplicates(["season", "franch"], keep="first")
    return out[cols]


def build() -> pd.DataFrame:
    d = results()
    pay = pd.read_csv(PROCESSED / "team_payroll.csv")
    d = d.merge(pay[["season", "franch", "payroll", "payroll_source", "payroll_label", "payroll_coverage",
                     "payroll_rel_unc", "payroll_basis", "cbt_payroll_manual"]], on=["season", "franch"], how="left")
    cpi = pd.read_csv(PROCESSED / "cpi_annual.csv").set_index("year").to_2026_usd
    d["payroll_2026usd"] = d.payroll * d.season.map(cpi)
    d["rel_payroll"] = d.payroll / d.groupby("season").payroll.transform("mean")
    d["market"] = [market_for(f, s) for f, s in zip(d.franch, d.season)]
    mp = pd.read_csv(PROCESSED / "market_population.csv", dtype={"market": str})
    d = d.merge(mp[["market", "market_name", "pop_2024"]].rename(columns={"pop_2024": "market_pop"}),
                on="market", how="left")
    d = d.merge(forbes(), on=["season", "franch"], how="left")
    d["results_label"] = "SOURCED"
    d["market_label"] = "SOURCED (time-invariant 2024/2021 population)"
    d["forbes_label"] = np.where(d.forbes_value_busd.notna(), "ESTIMATED (Forbes third-party)", "MISSING")
    return d.sort_values(["season", "franch"]).reset_index(drop=True)


def main(offline: bool = False):
    d = build()
    d.to_csv(PROCESSED / "team_season.csv", index=False)
    print(f"team_season: {len(d)} rows, {d.season.min()}-{d.season.max()}; payroll missing {d.payroll.isna().sum()}")


if __name__ == "__main__":
    main()
