"""MLB Stats API (statsapi.mlb.com): standings, postseason, 40-man rosters, AAA rosters & stats.

Findings (2026-12-09 probe):
  * 40-man rosters are available by DATE (rosterType=40Man&date=YYYY-MM-DD). In-season snapshots carry
    status codes, e.g. 'A' Active, 'RM' Reassigned to Minors (= optioned 40-man players: the H3
    "4th player type"), 'D10'/'D15'/'D60' injured lists.
  * AAA (sportId=11) teams, rosters and full season stats are available (2021+ under the AAA label).
  * NO service-time endpoint. `people` gives mlbDebutDate only -> service time is ESTIMATED from
    debut date / MLB seasons played (documented in src/clean/player_season.py).
Usage is subject to MLBAM terms (non-commercial research use). Raw responses are cached, not committed.
"""
from __future__ import annotations

import pandas as pd
import yaml

from src.utils.io import PROCESSED, ROOT, get

B = "https://statsapi.mlb.com/api/v1"
FR = yaml.safe_load((ROOT / "config" / "franchises.yaml").read_text())["franchises"]
ID2FR = {v["statsapi"]: k for k, v in FR.items()}
SNAPSHOT_DATES = {"2025-07-15": "midseason_2025", "2026-07-15": "midseason_2026"}


def api(path: str, offline: bool = False, **params):
    return get(B + path, params=params or None, as_json=True, offline=offline)


def standings(seasons, offline=False) -> pd.DataFrame:
    rows = []
    for s in seasons:
        j = api("/standings", offline, leagueId="103,104", season=s, standingsTypes="regularSeason")
        for rec in j["records"]:
            for t in rec["teamRecords"]:
                rows.append(dict(season=s, statsapi_id=t["team"]["id"], team_name=t["team"]["name"],
                                 W=t["wins"], L=t["losses"], R=t.get("runsScored"), RA=t.get("runsAllowed"),
                                 league_id=rec["league"]["id"], division_id=rec.get("division", {}).get("id")))
    d = pd.DataFrame(rows)
    d["franch"] = d.statsapi_id.map(ID2FR)
    return d


def postseason(seasons, offline=False) -> pd.DataFrame:
    """Teams appearing in postseason games; league pennant & World Series winners."""
    rows = []
    for s in seasons:
        teams, ws_wins, lcs_wins = set(), {}, {}
        for gt in ("F", "D", "L", "W"):
            j = api("/schedule", offline, sportId=1, season=s, gameType=gt)
            for d in j.get("dates", []):
                for g in d["games"]:
                    if g.get("status", {}).get("abstractGameState") != "Final":
                        continue
                    for side in ("home", "away"):
                        tid = g["teams"][side]["team"]["id"]
                        teams.add(tid)
                        if g["teams"][side].get("isWinner"):
                            if gt == "W":
                                ws_wins[tid] = ws_wins.get(tid, 0) + 1
                            if gt == "L":
                                lcs_wins[tid] = lcs_wins.get(tid, 0) + 1
        ws_champ = max(ws_wins, key=ws_wins.get) if ws_wins and max(ws_wins.values()) >= 4 else None
        for tid in teams:
            rows.append(dict(season=s, franch=ID2FR.get(tid), playoff=1,
                             lg_champ=int(lcs_wins.get(tid, 0) >= 4), ws_champ=int(tid == ws_champ)))
    return pd.DataFrame(rows)


def forty_man(date: str, offline=False) -> pd.DataFrame:
    rows = []
    for fr, v in FR.items():
        j = api(f"/teams/{v['statsapi']}/roster", offline, rosterType="40Man", date=date)
        for x in j.get("roster", []):
            rows.append(dict(date=date, franch=fr, mlb_id=x["person"]["id"], name=x["person"]["fullName"],
                             pos=x["position"]["abbreviation"], status_code=x["status"]["code"],
                             status=x["status"]["description"]))
    return pd.DataFrame(rows)


def aaa_stats(season: int, offline=False) -> pd.DataFrame:
    out = []
    for grp in ("hitting", "pitching"):
        j = api("/stats", offline, stats="season", group=grp, sportId=11, season=season, limit=5000,
                playerPool="ALL")
        for sp in j["stats"][0]["splits"]:
            r = {"season": season, "group": grp, "mlb_id": sp["player"]["id"], "name": sp["player"]["fullName"],
                 "aaa_team": sp.get("team", {}).get("name"), "age": sp["stat"].get("age")}
            keep = (["gamesPlayed", "plateAppearances", "atBats", "hits", "doubles", "triples", "homeRuns",
                     "baseOnBalls", "hitByPitch", "sacFlies", "strikeOuts", "stolenBases", "obp", "slg", "ops"]
                    if grp == "hitting" else
                    ["gamesPlayed", "gamesStarted", "inningsPitched", "earnedRuns", "homeRuns", "baseOnBalls",
                     "hitByPitch", "strikeOuts", "battersFaced", "era", "whip"])
            r.update({k: sp["stat"].get(k) for k in keep})
            out.append(r)
    return pd.DataFrame(out)


def people(ids, offline=False) -> pd.DataFrame:
    ids = sorted(set(int(i) for i in ids if pd.notna(i)))
    rows = []
    for i in range(0, len(ids), 150):
        chunk = ",".join(map(str, ids[i:i + 150]))
        j = api("/people", offline, personIds=chunk)
        for p in j["people"]:
            rows.append(dict(mlb_id=p["id"], birth_date=p.get("birthDate"), mlb_debut=p.get("mlbDebutDate"),
                             pos=p.get("primaryPosition", {}).get("abbreviation")))
    return pd.DataFrame(rows)


def main(offline: bool = False):
    seasons = range(2020, 2027)  # 2020-21 used to cross-check/patch Lahman postseason flags
    standings(range(1990, 2027), offline).to_csv(PROCESSED / "statsapi_standings.csv", index=False)
    postseason(seasons, offline).to_csv(PROCESSED / "statsapi_postseason.csv", index=False)
    fm = pd.concat([forty_man(d, offline).assign(snapshot=lab) for d, lab in SNAPSHOT_DATES.items()]
                   + [forty_man("2026-12-09", offline).assign(snapshot="lockout_2026")])
    fm.to_csv(PROCESSED / "forty_man_snapshots.csv", index=False)
    aaa = pd.concat([aaa_stats(s, offline) for s in range(2021, 2027)])
    aaa.to_csv(PROCESSED / "aaa_player_season.csv", index=False)
    ppl = people(pd.concat([fm.mlb_id, aaa.mlb_id]), offline)
    ppl.to_csv(PROCESSED / "statsapi_people.csv", index=False)
    print(f"statsapi: 40-man rows {len(fm):,}; AAA rows {len(aaa):,}; people {len(ppl):,}")


if __name__ == "__main__":
    main()
