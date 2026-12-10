"""M2: CBT (luxury-tax) payrolls 2017-2026, all 30 clubs. Author-supplied CSV (see config/sources.yaml: m2_cbt_payrolls).

Reads data/raw/payrolls/mlb_cbt_payrolls_2017_2026.csv, maps team codes to franchise IDs (OAK/ATH -> OAK),
validates it, and writes:
  data/processed/cbt_payroll.csv              tidy team-season CBT payroll + components + quirk flags
  outputs/tables/m2_validation.csv            one row per check (PASS / FLAG / FAIL)
  outputs/tables/m2_basis_gap_vs_ap.csv       CBT basis vs AP salary-basis team tables
  outputs/tables/m2_vs_mlb_2026_groups.csv    vs MLB's Nov-2026 floor/cap group statements
Known source quirks are FLAGGED, not "fixed":
  * 2020: clubs over the $208M threshold show Status "Non-Tax" (the 60-game season prorated tax payrolls).
  * 2026 SF: Active $10.8M / Injured $149.6M look swapped; SF-2026 component columns set to NaN in the tidy file.
"""
from __future__ import annotations

import re

import numpy as np
import pandas as pd
import yaml

from src.ingest.payrolls import team_to_franch
from src.utils.io import PROCESSED, RAW, ROOT, TABLES

FILE = RAW / "payrolls" / "mlb_cbt_payrolls_2017_2026.csv"
COLS = {"Season": "season", "Tax Threshold": "threshold", "Rank": "rank", "Team": "team", "Record": "record",
        "Roster": "roster", "Status": "status", "Tax Payroll": "cbt_payroll", "Tax Space": "tax_space",
        "Estimated Tax Bill": "est_tax_bill", "Total Tax Payroll + Est. Bill": "total_with_bill",
        "Active": "active", "Injured": "injured", "Retained": "retained", "Minor": "minor"}
COMPONENTS = ["active", "injured", "retained", "minor"]


def load() -> pd.DataFrame:
    d = pd.read_csv(FILE)
    assert list(d.columns) == list(COLS), f"unexpected columns: {list(d.columns)}"
    d = d.rename(columns=COLS)
    d["franch"] = d.team.map(team_to_franch)
    return d


def checks(d: pd.DataFrame) -> list[dict]:
    out = []

    def add(name, ok, detail, status_if_bad="FAIL"):
        out.append(dict(check=name, status="PASS" if ok else status_if_bad, detail=detail))

    add("all_team_codes_mapped", d.franch.notna().all(), f"unmapped: {sorted(d[d.franch.isna()].team.unique())}")
    g = d.groupby("season")
    add("30_unique_franchises_x_10_seasons",
        d.season.nunique() == 10 and g.franch.nunique().eq(30).all() and len(d) == 300,
        f"seasons={d.season.nunique()}, rows={len(d)}, per-season franchises={sorted(g.franch.nunique().unique())}")
    add("oak_ath_single_franchise", set(d[d.team.isin(["OAK", "ATH"])].franch) == {"OAK"},
        f"OAK seasons {sorted(d[d.team == 'OAK'].season)}; ATH seasons {sorted(d[d.team == 'ATH'].season)}")
    add("ranks_1_to_30", g["rank"].apply(lambda r: sorted(r) == list(range(1, 31))).all(), "each season ranks 1..30")
    mono = g.apply(lambda x: x.sort_values("rank").cbt_payroll.is_monotonic_decreasing, include_groups=False)
    add("payroll_descending_by_rank", mono.all(), f"violations: {list(mono[~mono].index)}")
    add("one_threshold_per_season", g.threshold.nunique().eq(1).all(), "")
    cbt = yaml.safe_load((ROOT / "config" / "sources.yaml").read_text())["cbt"]["thresholds_musd"]
    bad = [s for s, v in cbt.items() if s in set(d.season) and d[d.season == s].threshold.iloc[0] != v * 1e6]
    add("thresholds_match_cba_2022_26", not bad, f"mismatched seasons {bad} (CBA Art. XXIII(B)(2) 2022-26)")
    tot = d.cbt_payroll + d.est_tax_bill.fillna(0)
    err = (tot - d.total_with_bill).abs()
    add("payroll_plus_bill_equals_total", (err <= 1).all(), f"max abs error ${err.max():,.0f}")
    d26 = d[d.season == 2026]
    e = (d26.threshold - d26.cbt_payroll - d26.tax_space).abs()
    add("2026_tax_space_equals_threshold_minus_payroll", (e <= 1).all(), f"max abs error ${e.max():,.0f}")
    over = d[(d.cbt_payroll > d.threshold) & (d.season != 2020)]
    add("payers_have_tax_status_ex2020", (over.status != "Non-Tax").all(),
        f"{len(over)} club-seasons over threshold outside 2020")
    q20 = d[(d.season == 2020) & (d.cbt_payroll > d.threshold)]
    add("QUIRK_2020_over_threshold_but_non_tax", False,
        f"{', '.join(q20.team)} > $208M yet 'Non-Tax': consistent with the prorated 60-game tax computation; "
        "source behaviour kept as-is", status_if_bad="FLAG")
    sf = d[(d.season == 2026) & (d.team == "SF")].iloc[0]
    add("QUIRK_2026_SF_active_injured_swapped", False,
        f"SF 2026 Active ${sf.active / 1e6:.1f}M vs Injured ${sf.injured / 1e6:.1f}M: suspect swap; component "
        "columns not used for SF 2026 (total unaffected)", status_if_bad="FLAG")
    comp = d[COMPONENTS].fillna(0).sum(axis=1)
    share = (comp / d.cbt_payroll).describe()
    add("components_le_total", (comp <= d.cbt_payroll + 1).all(),
        f"components/total share median {share['50%']:.2f} (non-roster items such as benefits make up the rest; "
        "Active column blank in 2017-18)", status_if_bad="FLAG")
    return out


def ap_basis_gap(d: pd.DataFrame) -> pd.DataFrame:
    f = PROCESSED / "ap_team_payrolls.csv"
    if not f.exists():
        return pd.DataFrame()
    ap = pd.read_csv(f).merge(d[["season", "franch", "cbt_payroll"]], on=["season", "franch"])
    rows = []
    for (s, b), x in ap.groupby(["season", "basis"]):
        r = x.cbt_payroll / x.payroll_usd
        diff = (x.cbt_payroll - x.payroll_usd) / 1e6
        rows.append(dict(season=s, ap_basis=b, n=len(x), corr=np.corrcoef(x.cbt_payroll, x.payroll_usd)[0, 1],
                         league_cbt_musd=x.cbt_payroll.sum() / 1e6, league_ap_musd=x.payroll_usd.sum() / 1e6,
                         ratio_league=x.cbt_payroll.sum() / x.payroll_usd.sum(), ratio_team_median=r.median(),
                         gap_team_median_musd=diff.median(), gap_team_p10_musd=diff.quantile(.1),
                         gap_team_p90_musd=diff.quantile(.9), label="ESTIMATED",
                         note="CBT = AAV (+ benefits, bonuses) vs AP = cash salary + prorated bonuses"))
    return pd.DataFrame(rows)


def mlb_groups(d: pd.DataFrame) -> pd.DataFrame:
    pub = yaml.safe_load((ROOT / "config" / "published_totals.yaml").read_text())["mlbcom_2026_cbt_aggregates"][
        "end_of_season_2026"]
    d26 = d[d.season == 2026].set_index("franch").cbt_payroll / 1e6
    rows = []
    for grp, teams, level, mlb_gap, sign in (("floor", pub["floor_teams"], 180.2, 636.0, 1),
                                             ("cap", pub["cap_teams"], 258.2, 528.0, -1)):
        m2_set = set(d26[d26 < 180.2].index) if grp == "floor" else set(d26[d26 > 258.2].index)
        tot = d26.loc[teams].sum()
        gap = sign * (len(teams) * level - tot)
        rows.append(dict(group=grp, n_mlb=len(teams), n_m2_by_level=len(m2_set), same_clubs=set(teams) == m2_set,
                         m2_total_musd=tot, mlb_implied_total_musd=pub[f"{grp}_teams_total_musd"],
                         m2_gap_to_level_musd=gap, mlb_stated_gap_musd=mlb_gap, gap_ratio=gap / mlb_gap,
                         label="ESTIMATED"))
    return pd.DataFrame(rows)


def main(offline: bool = False):
    if not FILE.exists():
        print(f"[cbt_payrolls] {FILE} not present; skipping (M2 manual download)")
        return
    d = load()
    v = pd.DataFrame(checks(d))
    v.to_csv(TABLES / "m2_validation.csv", index=False)
    tidy = d.copy()
    sf = (tidy.season == 2026) & (tidy.team == "SF")
    tidy.loc[sf, COMPONENTS] = np.nan
    tidy["flag"] = ""
    tidy.loc[sf, "flag"] = "components_suspect_swap"
    tidy.loc[(tidy.season == 2020) & (tidy.cbt_payroll > tidy.threshold), "flag"] = "2020_prorated_tax_status"
    tidy["label"] = "SOURCED"
    tidy["source"] = "M2 author-supplied CSV (see config/sources.yaml m2_cbt_payrolls)"
    tidy.drop(columns=["rank"]).to_csv(PROCESSED / "cbt_payroll.csv", index=False)
    gap = ap_basis_gap(d)
    gap.to_csv(TABLES / "m2_basis_gap_vs_ap.csv", index=False)
    grp = mlb_groups(d)
    grp.to_csv(TABLES / "m2_vs_mlb_2026_groups.csv", index=False)
    print(v.to_string(index=False, max_colwidth=120))
    print(gap.round(3).to_string(index=False))
    print(grp.round(3).to_string(index=False))
    if (v.status == "FAIL").any():
        raise SystemExit("M2 validation FAILED")


if __name__ == "__main__":
    main()
