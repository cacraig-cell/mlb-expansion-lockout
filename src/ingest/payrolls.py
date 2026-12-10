"""Team payrolls 1990-2026 from three sources, with per-season coverage ratios.

Priority (best available per team-season):
  1. MANUAL (M2): any CSV dropped into data/raw/payrolls/ or data/manual/ named payroll*.csv
     (Cot's / Spotrac / AP exports). Picked up automatically on every `python run_all.py`.
  2. LAHMAN Salaries (1990-2016): near-complete official salary records -> label SOURCED.
  3. B-REF reconstruction (sum of player salaries in B-Ref WAR files, opening-day team = stint 1)
     -> label ESTIMATED; coverage is incomplete, so we quantify it.

Coverage ratios (outputs/tables/payroll_coverage.csv), per season:
  cov_dollars_vs_lahman    = B-Ref league total / Lahman league total            (1990-2016: validates the method)
  cov_dollars_vs_published = series league total / (AP avg salary x AP player count)  (2017-2026)
  cov_players              = share of MLB players (G>0) with a B-Ref salary
The chosen series' coverage is attached to each team-season as `payroll_coverage`, and
`payroll_rel_unc` = max(0, 1 - coverage) is carried into downstream error bands (author decision 2026-12-09).
"""
from __future__ import annotations

import re
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from src.ingest import bref, lahman
from src.utils.io import MANUAL, PROCESSED, RAW, ROOT, TABLES

CFG = yaml.safe_load((ROOT / "config" / "franchises.yaml").read_text())["franchises"]
PUB = yaml.safe_load((ROOT / "config" / "published_totals.yaml").read_text())
BREF2FR = {b: fr for fr, v in CFG.items() for b in v["bref"]}
ALIASES = {  # lower-case substrings -> franch (for manual CSV team names)
    "angels": "ANA", "diamondbacks": "ARI", "d-backs": "ARI", "braves": "ATL", "orioles": "BAL",
    "red sox": "BOS", "cubs": "CHC", "white sox": "CHW", "reds": "CIN", "guardians": "CLE",
    "indians": "CLE", "rockies": "COL", "tigers": "DET", "marlins": "FLA", "astros": "HOU",
    "royals": "KCR", "dodgers": "LAD", "brewers": "MIL", "twins": "MIN", "mets": "NYM",
    "yankees": "NYY", "athletics": "OAK", "a's": "OAK", "phillies": "PHI", "pirates": "PIT",
    "padres": "SDP", "mariners": "SEA", "giants": "SFG", "cardinals": "STL", "rays": "TBD",
    "rangers": "TEX", "blue jays": "TOR", "nationals": "WSN", "expos": "WSN"}
ABBR = {**{fr: fr for fr in CFG}, **BREF2FR, "LAA": "ANA", "AZ": "ARI", "CWS": "CHW", "KC": "KCR",
        "SD": "SDP", "SF": "SFG", "TB": "TBD", "WSH": "WSN", "WAS": "WSN", "ATH": "OAK", "MIA": "FLA"}
SEASONS = range(1990, 2027)


def team_to_franch(x) -> str | None:
    s = str(x).strip()
    if s.upper() in ABBR:
        return ABBR[s.upper()]
    low = s.lower()
    # check longer aliases first so 'red sox'/'white sox' resolve before shorter keys
    for k in sorted(ALIASES, key=len, reverse=True):
        if k in low:
            return ALIASES[k]
    return None


def _money(v) -> float:
    if pd.isna(v):
        return np.nan
    s = re.sub(r"[,$\s]", "", str(v))
    try:
        return float(s)
    except ValueError:
        return np.nan


# ---------- sources ----------
def from_lahman() -> pd.DataFrame:
    sal, teams = lahman.table("Salaries"), lahman.table("Teams")
    m = teams[["yearID", "teamID", "franchID"]].drop_duplicates()
    s = sal.merge(m, on=["yearID", "teamID"], how="left")
    s.loc[s.franchID.isna() & (s.teamID == "ARI"), "franchID"] = "ARI"
    out = s.groupby(["yearID", "franchID"]).agg(payroll_lahman=("salary", "sum"),
                                                n_lahman=("salary", "size")).reset_index()
    return out.rename(columns={"yearID": "season", "franchID": "franch"})


def bref_player_salaries() -> pd.DataFrame:
    """One row per player-season: salary (if any), opening-day team (stint 1), games."""
    frames = []
    for kind in ("bat", "pitch"):
        d = bref.load(kind)
        d = d[(d.year_ID >= 1990)]
        frames.append(d[["player_ID", "mlb_ID", "year_ID", "team_ID", "stint_ID", "G", "salary"]])
    d = pd.concat(frames)
    g = d.groupby(["player_ID", "year_ID"])
    out = pd.DataFrame({
        "salary": g.salary.max(),
        "G": g.G.max(),
        "team_ID": d.sort_values("stint_ID").groupby(["player_ID", "year_ID"]).team_ID.first(),
        "mlb_ID": g.mlb_ID.first()}).reset_index()
    out["franch"] = out.team_ID.map(BREF2FR)
    return out.rename(columns={"year_ID": "season"})


def min_salary(season: int) -> float:
    src = yaml.safe_load((ROOT / "config" / "sources.yaml").read_text())
    return src["minimum_salary_by_season_usd"]["values"].get(season, np.nan)


def from_bref(ps: pd.DataFrame) -> pd.DataFrame:
    """Two ESTIMATED variants per team-season:
    payroll_bref          = sum of captured B-Ref salaries (misses most pre-arb/arb players post-2016)
    payroll_bref_minimp   = captured + league minimum x (players who appeared with no salary) [2017+].
    Neither is a strict bound: missing call-ups earn < a full minimum; missing arb players earn > it."""
    ps = ps[ps.G.fillna(0) > 0]
    out = ps.groupby(["season", "franch"]).agg(
        payroll_bref=("salary", "sum"), n_bref_salaried=("salary", "count"),
        n_bref_players=("player_ID", "size")).reset_index()
    out["n_bref_missing"] = out.n_bref_players - out.n_bref_salaried
    out["payroll_bref_minimp"] = out.payroll_bref + out.season.map(min_salary) * out.n_bref_missing
    return out


def manual_files() -> list[Path]:
    return sorted(set((RAW / "payrolls").glob("*.csv")) | set(MANUAL.glob("payroll*.csv"))
                  | set((MANUAL / "payrolls").glob("*.csv")))


def from_manual(files: list[Path] | None = None) -> pd.DataFrame:
    files = manual_files() if files is None else files
    rows = []
    for f in files:
        d = pd.read_csv(f)
        cols = {re.sub(r"[^a-z0-9]+", "_", c.lower()).strip("_"): c for c in d.columns}
        pick = lambda *names: next((cols[n] for n in names if n in cols), None)  # noqa: E731
        sc = pick("season", "year", "yearid")
        tc = pick("team", "tm", "club", "franchise", "team_name")
        pc = pick("payroll_usd", "payroll", "opening_day_payroll", "total_payroll", "total")
        cc = pick("cbt_payroll_usd", "cbt_payroll", "cbt", "tax_payroll", "luxury_tax_payroll")
        m = re.search(r"(19|20)\d{2}", f.stem)
        if tc is None or (pc is None and cc is None) or (sc is None and not m):
            print(f"[payrolls] skip {f.name}: need team + payroll or CBT payroll (+ season col or year in filename)")
            continue
        for _, r in d.iterrows():
            fr = team_to_franch(r[tc])
            if fr is None:
                continue
            p = _money(r[pc]) if pc else np.nan
            c = _money(r[cc]) if cc else np.nan
            if p == p and p < 10_000:      # given in $ millions
                p *= 1e6
            if c == c and c < 10_000:
                c *= 1e6
            rows.append(dict(season=int(r[sc]) if sc else int(m.group(0)), franch=fr, payroll_manual=p,
                             cbt_payroll_manual=c, manual_file=f.name))
    if not rows:
        return pd.DataFrame(columns=["season", "franch", "payroll_manual", "cbt_payroll_manual", "manual_file"])
    return pd.DataFrame(rows).drop_duplicates(["season", "franch"], keep="last")


# ---------- assembly ----------
def published_total(season: int) -> float:
    avg = PUB["ap_opening_day_avg_salary_usd"].get(season)
    if not avg:
        return np.nan
    n = PUB["ap_player_count"].get(season, PUB["ap_player_count"]["default_assumed"])["value"]
    return avg["value"] * n


def build() -> tuple[pd.DataFrame, pd.DataFrame]:
    ps = bref_player_salaries()
    grid = pd.DataFrame([(s, fr) for s in SEASONS for fr in CFG], columns=["season", "franch"])
    t = (grid.merge(from_lahman(), how="left").merge(from_bref(ps), how="left")
         .merge(from_manual(), how="left"))
    # drop franchise-seasons that did not exist
    exist = {"COL": 1993, "FLA": 1993, "ARI": 1998, "TBD": 1998}
    t = t[[s >= exist.get(fr, 0) for s, fr in zip(t.season, t.franch)]]

    # coverage by season
    cov = t.groupby("season").agg(total_lahman=("payroll_lahman", "sum"), total_bref=("payroll_bref", "sum"),
                                  total_manual=("payroll_manual", "sum"), n_manual=("payroll_manual", "count"),
                                  n_teams=("franch", "size")).reset_index()
    cov.loc[cov.total_lahman == 0, "total_lahman"] = np.nan
    cov.loc[cov.total_manual == 0, "total_manual"] = np.nan
    pl = ps[ps.G.fillna(0) > 0].groupby("season").salary.apply(lambda s: s.notna().mean())
    cov["cov_players_bref"] = cov.season.map(pl)
    cov["published_total"] = cov.season.map(published_total)
    cov["cov_bref_vs_lahman"] = cov.total_bref / cov.total_lahman
    cov["cov_bref_vs_published"] = cov.total_bref / cov.published_total
    cov["cov_manual_vs_published"] = np.where(cov.n_manual == cov.n_teams, cov.total_manual / cov.published_total,
                                              np.nan)
    cov["total_bref_minimp"] = cov.season.map(t.groupby("season").payroll_bref_minimp.sum(min_count=1))
    cov["cov_bref_minimp_vs_published"] = cov.total_bref_minimp / cov.published_total
    # seasons with no published denominator (2020): interpolate dollar coverage between neighbours
    post = cov.season >= 2017
    cov["cov_bref_dollars_interp"] = np.where(
        post, cov.cov_bref_vs_published.where(post).interpolate(limit_area="inside"), np.nan)
    cov["cov_interpolated"] = post & cov.cov_bref_vs_published.isna() & cov.cov_bref_dollars_interp.notna()

    def choose(r):
        if pd.notna(r.payroll_manual):
            return r.payroll_manual, "MANUAL(M2)", "SOURCED"
        if pd.notna(r.payroll_lahman):
            return r.payroll_lahman, "LAHMAN", "SOURCED"
        if pd.notna(r.payroll_bref_minimp) and r.payroll_bref_minimp > 0:
            return r.payroll_bref_minimp, "BREF_RECON_MINIMP", "ESTIMATED"
        return np.nan, "NONE", "MISSING"
    t[["payroll", "payroll_source", "payroll_label"]] = t.apply(lambda r: pd.Series(choose(r)), axis=1)

    c = cov.set_index("season")
    def coverage(r):
        if r.payroll_source == "LAHMAN":
            return 1.0
        if r.payroll_source == "MANUAL(M2)":
            # team-level published figure = fully covered. (League-level manual coverage vs AP is reported in
            # payroll_coverage.csv only when every team in the season has a manual figure.)
            return 1.0
        if r.payroll_source == "BREF_RECON_MINIMP":
            # team-level: share of the min-imputed estimate that is directly observed salary
            return r.payroll_bref / r.payroll_bref_minimp
        return np.nan
    t["payroll_coverage"] = t.apply(coverage, axis=1)
    t["payroll_rel_unc"] = (1 - t.payroll_coverage).clip(lower=0)
    t["payroll_basis"] = np.where(t.payroll_source == "MANUAL(M2)", "per manual file",
                                  "salary sum (approx. opening-day/season salaries; NOT CBT/AAV basis)")
    t["cbt_payroll_label"] = np.where(t.cbt_payroll_manual.notna(), "SOURCED (M2, CBT basis)", "MISSING")
    cov["series_used"] = cov.season.map(t.groupby("season").payroll_source.agg(lambda s: s.value_counts().idxmax()))
    cov["label"] = "ESTIMATED"
    return t, cov


def main(offline: bool = False):
    t, cov = build()
    t.to_csv(PROCESSED / "team_payroll.csv", index=False)
    cov.to_csv(TABLES / "payroll_coverage.csv", index=False)
    show = cov[["season", "series_used", "cov_bref_vs_lahman", "cov_bref_dollars_interp",
                "cov_bref_minimp_vs_published", "cov_players_bref"]]
    print(show.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
