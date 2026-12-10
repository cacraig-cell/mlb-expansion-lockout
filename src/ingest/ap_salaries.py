"""AP salary studies (M7), read from ESPN's syndicated reprints of the Associated Press stories.

apnews.com is not reachable from this environment; ESPN (www.espn.com, allowlisted) republishes the AP
stories verbatim with bylines "Associated Press". We read the printer-friendly page (/espn/print?id=...).
No bot wall is involved. Outputs (all SOURCED, verification VERIFIED = page text read and parsed):
  data/processed/ap_league_averages.csv  season, AP opening-day average (and season-end MLBPA/MLB averages)
  data/processed/ap_team_payrolls.csv    team-level AP payroll tables found: 2021 OD, 2023 OD, 2024 final
Coverage gaps (no syndicated team table found): opening-day team tables 2017-20, 2022, 2024-26.
"""
from __future__ import annotations

import re

import pandas as pd
from bs4 import BeautifulSoup

from src.utils.io import PROCESSED, get

PRINT = "https://www.espn.com/espn/print?id={}"
STORIES = {
    # id: (date, what)
    "36070487": ("2023-04-04", "AP 2023 opening-day study; contains AP historical average table 1989-2023 + 2023 team table"),
    "31270164": ("2021-04-16", "AP 2021 opening-day study; 2021 team table"),
    "33739094": ("2022-04-14", "AP 2022 opening-day study"),
    "44502095": ("2025-04-02", "AP 2025 opening-day study"),
    "48437380": ("2026-04-09", "AP 2026 opening-day study"),
    "29633356": ("2020-08-10", "AP 2020 opening-day study (prorated, 60 games)"),
    "44118589": ("2025-03-05", "AP final 2024 payrolls (MLB-finalized regular payroll); team table"),
    "22962311": ("2018-03-29", "AP 2018 opening-day study; MLBPA/MLB 2017 season-end averages"),
    "26361979": ("2019-03-26", "AP 2019 preview; MLBPA/MLB 2018 season-end averages"),
    "28341983": ("2019-12-20", "AP: MLBPA 2019 season-end average"),
}
TEAM = {"Dodgers": "LAD", "LA Dodgers": "LAD", "Yankees": "NYY", "N.Y. Yankees": "NYY", "Mets": "NYM",
        "N.Y. Mets": "NYM", "Angels": "ANA", "LA Angels": "ANA", "Nationals": "WSN", "Washington": "WSN",
        "Red Sox": "BOS", "Boston": "BOS", "Astros": "HOU", "Houston": "HOU", "Padres": "SDP", "San Diego": "SDP",
        "Phillies": "PHI", "Philadelphia": "PHI", "Cardinals": "STL", "St. Louis": "STL", "Cubs": "CHC",
        "Chicago Cubs": "CHC", "Giants": "SFG", "San Francisco": "SFG", "Blue Jays": "TOR", "Toronto": "TOR",
        "Braves": "ATL", "Atlanta": "ATL", "White Sox": "CHW", "Chi. White Sox": "CHW", "Twins": "MIN",
        "Minnesota": "MIN", "Reds": "CIN", "Cincinnati": "CIN", "Rockies": "COL", "Colorado": "COL",
        "Rangers": "TEX", "Texas": "TEX", "Diamondbacks": "ARI", "Arizona": "ARI", "Brewers": "MIL",
        "Milwaukee": "MIL", "Royals": "KCR", "Kansas City": "KCR", "Mariners": "SEA", "Seattle": "SEA",
        "Athletics": "OAK", "Oakland": "OAK", "Tigers": "DET", "Detroit": "DET", "Rays": "TBD", "Tampa Bay": "TBD",
        "Marlins": "FLA", "Miami": "FLA", "Orioles": "BAL", "Baltimore": "BAL", "Indians": "CLE",
        "Guardians": "CLE", "Cleveland": "CLE", "Pirates": "PIT", "Pittsburgh": "PIT"}
TEAM_TABLES = {"31270164": (2021, "opening_day", "2021 Opening Day Payrolls"),
               "36070487": (2023, "opening_day", "2023 Opening Day Payrolls"),
               "44118589": (2024, "final_regular", "Final 2024 MLB payrolls")}
MONEY = re.compile(r"^\$([\d,]+)$")


def lines(story_id: str, offline: bool = False) -> list[str]:
    html = get(PRINT.format(story_id), offline=offline)
    s = BeautifulSoup(html, "lxml")
    for t in s(["script", "style"]):
        t.decompose()
    return [x.strip() for x in s.get_text("\n").splitlines() if x.strip()]


def team_table(ls: list[str], header: str) -> list[tuple[str, int]]:
    i = ls.index(header)
    out = []
    j = i + 1
    while j < len(ls) - 1 and len(out) < 30:
        name, val = ls[j], ls[j + 1]
        m = MONEY.match(val)
        if name in TEAM and m:
            out.append((name, int(m.group(1).replace(",", ""))))
            j += 2
        else:
            j += 1
    return out


def history_table(ls: list[str]) -> pd.DataFrame:
    i = ls.index("MLB Average Salaries")
    rows = []
    for j in range(i, min(i + 200, len(ls) - 1)):
        m = re.match(r"^((19|20)\d{2})(-[a-c])?$", ls[j])
        if m and MONEY.match(ls[j + 1]):
            rows.append(dict(season=int(m.group(1)), note_flag=(m.group(3) or "").strip("-"),
                             ap_opening_day_avg_usd=int(ls[j + 1][1:].replace(",", ""))))
    return pd.DataFrame(rows)


def main(offline: bool = False):
    txt = {k: lines(k, offline) for k in STORIES}
    # 1) AP historical average table (1989-2023) from the 2023 story
    h = history_table(txt["36070487"])
    h["source"] = "AP via ESPN print id 36070487 (2023-04-04), historical table"
    # 2) later years quoted in 2025 and 2026 stories (exact figures)
    later = []
    for sid, season, pat in (("44502095", 2025, r"\$5,160,245"), ("48437380", 2026, r"\$5,335,966")):
        assert any(re.search(pat, x) for x in txt[sid]), (sid, pat)
        later.append(dict(season=season, note_flag="", ap_opening_day_avg_usd=int(re.sub(r"\D", "", pat)),
                          source=f"AP via ESPN print id {sid} ({STORIES[sid][0]})"))
    # 2024: AP gives only a rounded figure ("$4.98 million at the start of last season") in the 2025 story
    assert any("98 million at the start of last season" in x for x in txt["44502095"])
    later.append(dict(season=2024, note_flag="r", ap_opening_day_avg_usd=4_980_000,
                      source="AP via ESPN print id 44502095 (2025-04-02): rounded '$4.98 million'"))
    avg = pd.concat([h, pd.DataFrame(later)], ignore_index=True)
    # 3) players counted (opening day + IL), where stated
    counts = {2021: ("31270164", 902), 2022: ("33739094", 975), 2023: ("36070487", 943),
              2025: ("44502095", 953), 2026: ("48437380", 942)}
    for season, (sid, n) in counts.items():
        assert any(f"{n} players" in x for x in txt[sid]), (sid, n)
        avg.loc[avg.season == season, "ap_player_count"] = n
    # 4) season-end averages (MLBPA / MLB), 2017-2019
    se = {2017: ("22962311", 4097122, 3955920), 2018: ("26361979", 4095686, 4007987), 2019: ("28341983", 4051490, None)}
    for season, (sid, pa, mlb) in se.items():
        joined = " ".join(txt[sid])
        assert f"{pa:,}" in joined, (sid, pa)
        avg.loc[avg.season == season, "mlbpa_season_end_avg_usd"] = pa
        if mlb:
            avg.loc[avg.season == season, "mlb_season_end_avg_usd"] = mlb
    assert any("final average at $4.59 million and the players' association at $4.66 million" in x
               for x in txt["44502095"])
    avg.loc[avg.season == 2024, ["mlb_season_end_avg_usd", "mlbpa_season_end_avg_usd"]] = [4_590_000, 4_660_000]
    avg["notes"] = avg.note_flag.map({"r": "rounded to $10K in source","a": "25-man adjusted, 1995 post-strike; no 144-game reduction",
                                      "b": "2020: 30-man rosters, prorated for 60 games; NOT comparable",
                                      "c": "first 26-man roster season"}).fillna("")
    avg["label"], avg["verification"] = "SOURCED", "VERIFIED (AP text via ESPN reprint)"
    avg.sort_values("season").to_csv(PROCESSED / "ap_league_averages.csv", index=False)

    rows = []
    for sid, (season, basis, header) in TEAM_TABLES.items():
        tt = team_table(txt[sid], header)
        assert len(tt) == 30, (sid, len(tt))
        for name, v in tt:
            rows.append(dict(season=season, basis=basis, team_name=name, franch=TEAM[name], payroll_usd=v,
                             source=f"AP via ESPN print id {sid} ({STORIES[sid][0]})", label="SOURCED",
                             verification="VERIFIED (AP table via ESPN reprint)"))
    tp = pd.DataFrame(rows)
    assert tp.groupby("season").franch.nunique().eq(30).all()
    tot24 = tp[tp.season == 2024].payroll_usd.sum()
    assert abs(tot24 - 5_158_238_370) < 10, tot24  # AP printed total
    tp.to_csv(PROCESSED / "ap_team_payrolls.csv", index=False)
    print(avg[avg.season >= 2015][["season", "ap_opening_day_avg_usd", "ap_player_count", "mlbpa_season_end_avg_usd"]]
          .to_string(index=False))
    print(tp.groupby(["season", "basis"]).payroll_usd.agg(["count", "sum", "min", "max"]))


if __name__ == "__main__":
    main()
