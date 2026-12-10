"""Data validation: row counts, nulls, accounting identities, payroll totals vs published benchmarks.

Writes outputs/tables/validation_report.csv (check, status PASS/WARN/FAIL, detail).
tests/test_data_checks.py asserts there are no FAILs.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import yaml

from src.utils.io import PROCESSED, ROOT, TABLES

PUB = yaml.safe_load((ROOT / "config" / "published_totals.yaml").read_text())


def expected_teams(y):
    return 26 if y <= 1992 else 28 if y <= 1997 else 30


def expected_playoff(y):
    if y == 1994:
        return 0
    if y <= 1993:
        return 4
    if y <= 2011:
        return 8
    if y == 2020:
        return 16
    if y <= 2021:
        return 10
    return 12


def checks() -> list[dict]:
    out = []
    add = lambda name, ok, detail, warn=False: out.append(  # noqa: E731
        dict(check=name, status="PASS" if ok else ("WARN" if warn else "FAIL"), detail=detail))
    t = pd.read_csv(PROCESSED / "team_season.csv")
    g = t.groupby("season")

    bad = [y for y, n in g.size().items() if n != expected_teams(y)]
    add("team_count_per_season", not bad, f"mismatched seasons: {bad}")
    bad = [y for y, d in g if d.W.sum() != d.L.sum()]
    add("total_W_equals_total_L", not bad, f"seasons: {bad}")
    gp = g.apply(lambda d: (d.W + d.L).median())
    odd = {y: v for y, v in gp.items() if y not in (1994, 1995, 2020) and not 161 <= v <= 163}
    add("games_per_team_162", not odd, f"odd medians: {odd}; 1994={gp.get(1994)}, 1995={gp.get(1995)}, 2020={gp.get(2020)}")
    bad = {y: int(d.playoff.sum()) for y, d in g if d.playoff.sum() != expected_playoff(y)}
    add("playoff_team_count", not bad, f"mismatch: {bad}")
    bad = {y: int(d.ws_champ.sum()) for y, d in g if d.ws_champ.sum() != (0 if y == 1994 else 1)}
    add("one_ws_champion", not bad, f"mismatch: {bad}")
    nulls = t[["W", "L", "win_pct", "payroll", "market_pop", "payroll_coverage"]].isna().sum()
    add("no_nulls_key_columns", nulls.sum() == 0, nulls.to_dict())

    # cross-source: Lahman vs Stats API W for 1990-2021
    st = pd.read_csv(PROCESSED / "statsapi_standings.csv")
    m = t[t.results_source == "LAHMAN"].merge(st[["season", "franch", "W"]], on=["season", "franch"],
                                               suffixes=("", "_api"))
    diff = m[m.W != m.W_api]
    add("lahman_vs_statsapi_wins", len(diff) == 0, f"{len(m)} matched team-seasons; {len(diff)} differ "
        f"{diff[['season', 'franch', 'W', 'W_api']].head(5).to_dict('records')}", warn=len(diff) <= 5)

    # payroll coverage
    cov = pd.read_csv(TABLES / "payroll_coverage.csv")
    early = cov[cov.season <= 2016]
    rng = (early.cov_bref_vs_lahman.min(), early.cov_bref_vs_lahman.max())
    add("bref_vs_lahman_payroll_1990_2016", rng[0] > 0.9 and rng[1] < 1.1,
        f"B-Ref reconstruction / Lahman official total ranges {rng[0]:.3f}-{rng[1]:.3f}")
    late = cov[cov.season >= 2017]
    rng = (late.cov_bref_dollars_interp.min(), late.cov_bref_dollars_interp.max())
    add("bref_vs_AP_payroll_2017_2026", rng[0] > 0.8 and rng[1] < 1.15,
        f"B-Ref reconstruction / (AP avg x count) ranges {rng[0]:.3f}-{rng[1]:.3f}", warn=True)

    # 2026 calibration vs MLB.com CBT aggregates (different basis: CBT = AAV + ~benefits)
    agg = PUB["mlbcom_2026_cbt_aggregates"]["end_of_season_2026"]
    pay = pd.read_csv(PROCESSED / "team_payroll.csv")
    p26 = pay[pay.season == 2026].set_index("franch")
    for grp in ("floor", "cap"):
        teams = agg[f"{grp}_teams"]
        missing = set(teams) - set(p26.index)
        ref = agg[f"{grp}_teams_total_musd"]
        cap_ = p26.loc[list(set(teams) & set(p26.index)), "payroll_bref"].sum() / 1e6
        imp = p26.loc[list(set(teams) & set(p26.index)), "payroll_bref_minimp"].sum() / 1e6
        add(f"calibration_2026_{grp}_teams", not missing,
            f"captured {cap_:,.0f}M / min-imputed {imp:,.0f}M vs MLB CBT-basis {ref:,.0f}M "
            f"(ratios {cap_ / ref:.2f} / {imp / ref:.2f}); gap = CBT basis (AAV + benefits) + end-of-season "
            f"moves + missing salaries. Unmapped teams: {missing or 'none'}", warn=not missing)

    # player panel
    p = pd.read_csv(PROCESSED / "player_season.csv", usecols=["player_ID", "season", "WAR", "salary", "tier"])
    add("player_season_unique", not p.duplicated(["player_ID", "season"]).any(), f"{len(p):,} rows")
    war = p.groupby("season").WAR.sum()
    full = war[~war.index.isin([1994, 1995, 2020])]
    add("league_WAR_per_season_plausible", full.between(900, 1150).all(),
        f"bWAR per full season {full.min():.0f}-{full.max():.0f} (B-Ref scale ~1000 per 2430 games)", warn=True)

    # 40-man snapshots
    f = pd.read_csv(PROCESSED / "forty_man_snapshots.csv")
    counted = f[f.status != "Injured 60-Day"]  # 60-day IL players do not count against the 40-man limit
    mx = counted.groupby(["snapshot", "franch"]).size().max()
    add("forty_man_le_40_excl_60day_IL", mx <= 41, f"max per team {mx} (41 = same-day transaction timing)",
        warn=mx == 41)
    rm = f[f.status == "Reassigned to Minors"].groupby("snapshot").size().to_dict()
    add("forty_man_optioned_count", True, f"'Reassigned to Minors' (optioned 40-man): {rm}", warn=True)

    # other leagues
    o_path = PROCESSED / "other_leagues_team_season.csv"
    if o_path.exists():
        o = pd.read_csv(o_path)
        for lg, d in o.groupby("league"):
            ch = d.groupby("season").champion.sum()
            add(f"{lg}_one_champion", (ch == 1).all(), f"seasons without exactly 1: {ch[ch != 1].to_dict()}",
                warn=True)
            n = d.groupby("season").size()
            lo, hi = {"NHL": (21, 32), "NBA": (27, 30), "NFL": (31, 32)}[lg]
            add(f"{lg}_team_counts", n.between(lo, hi).all(), f"range {n.min()}-{n.max()} (expected {lo}-{hi})")
            wp = d.groupby("season").win_pct.mean()
            add(f"{lg}_mean_win_pct", True, f"mean win% range {wp.min():.3f}-{wp.max():.3f} "
                "(NHL points% > .5 by design: OT-loss points)", warn=True)
    else:
        add("other_leagues_present", False, "other_leagues_team_season.csv missing", warn=True)
    return out


def payroll_vs_ap_teams() -> pd.DataFrame:
    """Team-level check of the payroll series against AP's 30-team tables (salary basis, SOURCED)."""
    f = PROCESSED / "ap_team_payrolls.csv"
    if not f.exists():
        return pd.DataFrame()
    ap = pd.read_csv(f)
    tp = pd.read_csv(PROCESSED / "team_payroll.csv")
    m = ap.merge(tp[["season", "franch", "payroll", "payroll_source"]], on=["season", "franch"])
    rows = []
    for (season, basis), d in m.groupby(["season", "basis"]):
        d = d.sort_values("payroll_usd")
        lo, hi = d.head(10), d.tail(10)
        r = d.payroll / d.payroll_usd
        rows.append(dict(season=season, ap_basis=basis, our_source=",".join(sorted(d.payroll_source.unique())),
                         n_teams=len(d), corr=np.corrcoef(d.payroll, d.payroll_usd)[0, 1],
                         ratio_total=d.payroll.sum() / d.payroll_usd.sum(),
                         ratio_bottom10=lo.payroll.sum() / lo.payroll_usd.sum(),
                         ratio_top10=hi.payroll.sum() / hi.payroll_usd.sum(),
                         team_ratio_min=r.min(), team_ratio_median=r.median(), team_ratio_max=r.max(),
                         mean_abs_pct_err=(r - 1).abs().mean() * 100, label="ESTIMATED"))
    return pd.DataFrame(rows)


def main(offline: bool = False):
    pv = payroll_vs_ap_teams()
    if len(pv):
        pv.to_csv(TABLES / "p2_payroll_vs_ap_teams.csv", index=False)
        print(pv.round(3).to_string(index=False))
    r = pd.DataFrame(checks())
    r.to_csv(TABLES / "validation_report.csv", index=False)
    print(r.to_string(index=False, max_colwidth=110))
    if (r.status == "FAIL").any():
        raise SystemExit("validation FAILED")


if __name__ == "__main__":
    main()
