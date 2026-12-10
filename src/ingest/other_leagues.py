"""NHL / NBA / NFL team-season standings and champions for competitive-balance comparisons.

NHL: Hockey-Reference season pages (1990-91..2025-26; 2004-05 canceled).
NBA: Basketball-Reference season pages (1990-91..2025-26).
NFL: nflverse games.csv (1999-2025; Pro-Football-Reference blocks automated access).
Playoff teams are marked with '*' on Sports-Reference standings tables.
Win measure: NBA W/(W+L); NFL (W+0.5T)/G; NHL points% (PTS / 2GP), the league's own standings metric.
"""
from __future__ import annotations

import io
import re

import pandas as pd

from src.utils.io import PROCESSED, get

SEASONS = range(1991, 2027)  # season labelled by ending year


def _sr_page(url: str, offline: bool):
    html = get(url, offline=offline).replace("<!--", "").replace("-->", "")
    m = re.search(r"League Champion</strong>:?\s*<a[^>]*>([^<]+)</a>", html)
    return html, (m.group(1).strip() if m else None)


def nba(offline=False) -> pd.DataFrame:
    frames = []
    for y in SEASONS:
        html, champ = _sr_page(f"https://www.basketball-reference.com/leagues/NBA_{y}.html", offline)
        rows = []
        for t in pd.read_html(io.StringIO(html)):
            first = str(t.columns[0])
            if not (first.endswith("Conference") or first.endswith("Division")) or "W" not in t.columns:
                continue
            t = t.rename(columns={t.columns[0]: "team"})
            t = t[pd.to_numeric(t["W"], errors="coerce").notna()]
            for _, r in t.iterrows():
                raw = re.sub(r"\s*\(\d+\)", "", str(r.team))
                rows.append(dict(league="NBA", season=y, team=raw.rstrip("*").strip(),
                                 playoff=int("*" in raw), W=int(r.W), L=int(r.L)))
        df = pd.DataFrame(rows).drop_duplicates("team")
        df["champion"] = (df.team == champ).astype(int)
        frames.append(df)
    d = pd.concat(frames, ignore_index=True)
    d["G"] = d.W + d.L
    d["win_pct"] = d.W / d.G
    return d


def nhl(offline=False) -> pd.DataFrame:
    rows = []
    for y in SEASONS:
        if y == 2005:
            continue  # 2004-05 season canceled (lockout)
        html, champ = _sr_page(f"https://www.hockey-reference.com/leagues/NHL_{y}.html", offline)
        seen = set()
        for t in pd.read_html(io.StringIO(html)):
            if not {"GP", "W", "L", "PTS"}.issubset(map(str, t.columns)):
                continue
            t = t.rename(columns={t.columns[0]: "team"})
            t = t[pd.to_numeric(t["GP"], errors="coerce").notna()]
            for _, r in t.iterrows():
                name = str(r.team).rstrip("*").strip()
                if name in seen:
                    continue
                seen.add(name)
                gp, pts = int(r.GP), int(r.PTS)
                rows.append(dict(league="NHL", season=y, team=name, playoff=int("*" in str(r.team)),
                                 W=int(r.W), L=int(r.L), G=gp, PTS=pts, win_pct=pts / (2 * gp),
                                 champion=int(champ is not None and name == champ)))
    return pd.DataFrame(rows)


def nfl(offline=False) -> pd.DataFrame:
    g = pd.read_csv(io.StringIO(get("https://raw.githubusercontent.com/nflverse/nfldata/master/data/games.csv",
                                    offline=offline)))
    g = g[g.result.notna()]
    reg = g[g.game_type == "REG"]
    long = pd.concat([
        pd.DataFrame(dict(season=reg.season, team=reg.home_team, margin=reg.result)),
        pd.DataFrame(dict(season=reg.season, team=reg.away_team, margin=-reg.result))])
    long["W"], long["L"], long["T"] = (long.margin > 0).astype(int), (long.margin < 0).astype(int), (long.margin == 0).astype(int)
    d = long.groupby(["season", "team"])[["W", "L", "T"]].sum().reset_index()
    post = g[g.game_type != "REG"]
    pteams = set(zip(post.season, post.home_team)) | set(zip(post.season, post.away_team))
    d["playoff"] = [int((s, t) in pteams) for s, t in zip(d.season, d.team)]
    sb = g[g.game_type == "SB"]
    champs = {(r.season, r.home_team if r.result > 0 else r.away_team) for r in sb.itertuples()}
    d["champion"] = [int((s, t) in champs) for s, t in zip(d.season, d.team)]
    d["G"] = d.W + d.L + d["T"]
    d["win_pct"] = (d.W + 0.5 * d["T"]) / d.G
    d["league"] = "NFL"
    # nflverse 'season' is the starting year; label by ending year for comparability is NOT applied
    # (NFL seasons finish in Jan/Feb of the next calendar year). Kept as start-year; documented.
    return d[d.season <= 2025]


def main(offline: bool = False):
    out = pd.concat([nhl(offline), nba(offline), nfl(offline)], ignore_index=True)
    out.to_csv(PROCESSED / "other_leagues_team_season.csv", index=False)
    print(out.groupby("league").season.agg(["min", "max", "count"]))


if __name__ == "__main__":
    main()
