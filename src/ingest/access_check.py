"""Phase 0: test network access to every planned data source.

Writes outputs/tables/data_access.csv. Re-run any time the network policy changes:

    python -m src.ingest.access_check

Status codes:
  OK            HTTP 200 with usable (non-challenge) content
  SITE_BLOCKED  the site itself refused us (HTTP 403/202/challenge page)
  PROXY_BLOCKED the environment's egress proxy refused the host
  NOT_FOUND     HTTP 404 (resource moved/removed)
  ERROR         other failure
"""
from __future__ import annotations

import csv
import datetime as dt
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "outputs" / "tables" / "data_access.csv"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"

# (source, purpose, url)
SOURCES = [
    ("Lahman (Chadwick GitHub mirror)", "team/player history 1871-2025",
     "https://raw.githubusercontent.com/chadwickbureau/baseballdatabank/master/core/Teams.csv"),
    ("Lahman (seanlahman.com)", "team/player history", "https://www.seanlahman.com/baseball-archive/statistics/"),
    ("Lahman (SABR)", "team/player history", "https://sabr.org/lahman-database/"),
    ("MLB Stats API", "standings, rosters, MLB+MiLB stats 2026",
     "https://statsapi.mlb.com/api/v1/teams?sportId=1&season=2026"),
    ("MLB Stats API (AAA stats)", "AAA player stats for replacement frontier",
     "https://statsapi.mlb.com/api/v1/stats?stats=season&group=hitting&sportId=11&season=2025&limit=1&playerPool=ALL"),
    ("Baseball-Reference WAR (batting)", "player-season WAR + salary",
     "https://www.baseball-reference.com/data/war_daily_bat.txt"),
    ("Baseball-Reference WAR (pitching)", "player-season WAR + salary",
     "https://www.baseball-reference.com/data/war_daily_pitch.txt"),
    ("Baseball-Reference league pages", "standings/run environment", "https://www.baseball-reference.com/leagues/majors/2025.shtml"),
    ("FanGraphs (pybaseball)", "WAR, AAA leaderboards",
     "https://www.fangraphs.com/api/leaders/major-league/data?pos=all&stats=bat&lg=all&qual=0&season=2025&season1=2025&ind=0&pageitems=10"),
    ("Cot's Baseball Contracts", "team payrolls, CBT payrolls", "https://legacy.baseballprospectus.com/compensation/cots/"),
    ("Spotrac", "team payrolls", "https://www.spotrac.com/mlb/payroll/"),
    ("Forbes", "franchise valuations/revenue (third-party estimates)", "https://www.forbes.com/mlb-valuations/list/"),
    ("Retrosheet", "game logs", "https://www.retrosheet.org/gamelogs/index.html"),
    ("NHL API", "NHL standings", "https://api-web.nhle.com/v1/standings/2024-04-18"),
    ("Hockey-Reference", "NHL standings 1990-2026", "https://www.hockey-reference.com/leagues/NHL_2004.html"),
    ("Basketball-Reference", "NBA standings", "https://www.basketball-reference.com/leagues/NBA_2024.html"),
    ("Pro-Football-Reference", "NFL standings", "https://www.pro-football-reference.com/years/2024/"),
    ("nflverse (GitHub raw)", "NFL game results",
     "https://raw.githubusercontent.com/nflverse/nfldata/master/data/games.csv"),
    ("Wikipedia", "league/season tables, event timelines",
     "https://en.wikipedia.org/wiki/2026_Major_League_Baseball_lockout"),
    ("MLB.com news", "proposal details", "https://www.mlb.com/news/mlb-increases-cap-and-floor-in-latest-proposal-sets-2028-target"),
    ("ESPN", "news, stipend details", "https://www.espn.com/mlb/story/_/id/50682472/mlbpa-start-stipend-payments-amid-lockout-2028"),
    ("Census (MSA population)", "market size", "https://www2.census.gov/programs-surveys/popest/datasets/"),
    ("FRED (CPI-U)", "deflator", "https://fred.stlouisfed.org/graph/fredgraph.csv?id=CPIAUCSL"),
    ("PyPI", "package installs", "https://pypi.org/simple/pybaseball/"),
]

CHALLENGE_MARKERS = ("Making sure you're not a bot", "Just a moment...", "cf-challenge", "Anubis")


def probe(url: str) -> tuple[str, str]:
    try:
        r = requests.get(url, headers={"User-Agent": UA}, timeout=30, stream=True)
        head = next(r.iter_content(4096), b"").decode("utf-8", "ignore")
        r.close()
    except requests.exceptions.ProxyError as e:
        return "PROXY_BLOCKED", str(e)[:120]
    except Exception as e:  # noqa: BLE001 - record any failure
        return "ERROR", f"{type(e).__name__}: {str(e)[:100]}"
    if r.status_code == 200 and not any(m in head for m in CHALLENGE_MARKERS) and head.strip():
        return "OK", "200"
    if r.status_code == 404:
        return "NOT_FOUND", "404"
    if r.status_code in (202, 403, 429) or any(m in head for m in CHALLENGE_MARKERS) or not head.strip():
        return "SITE_BLOCKED", f"HTTP {r.status_code} (bot protection / challenge page)"
    return "ERROR", f"HTTP {r.status_code}"


def main(offline: bool = False) -> Path:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    today = dt.date.today().isoformat()
    rows = []
    for name, purpose, url in SOURCES:
        status, detail = probe(url)
        rows.append({"source": name, "purpose": purpose, "url": url, "status": status,
                     "detail": detail, "tested": today})
        print(f"{status:14s} {name}")
        time.sleep(3.5)  # respect Crawl-delay (Sports-Reference asks for 3s)
    with OUT.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    return OUT


if __name__ == "__main__":
    print(main())
