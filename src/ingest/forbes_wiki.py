"""Forbes MLB franchise VALUES (M3, partial) from Wikipedia, where Wikipedia cites Forbes.

Page: https://en.wikipedia.org/wiki/Forbes_list_of_the_most_valuable_MLB_teams
  * "Historical valuations (in US$ millions)" table, columns 2012-2022, cited to Forbes team profiles.
    Column year = the SEASON valued; Forbes publishes it the following spring. Checks: Yankees col 2022 = 7,100
    = Forbes March-2023 list; col 2021 = 6,000 = Forbes March-2022 list ($6B, per USA Today, cited on the page).
  * "Ranking" table, cited to Forbes' "Most Valuable MLB Teams 2026" list (release 2026 -> season 2025).
Values for all years. Revenue and operating income (EBITDA) only for the Forbes 2026 list (season 2025), taken
per author decision 2026-12-09 and labelled ESTIMATED; other years' revenue/OI stay MISSING until M3. Label: SOURCED third-party estimate (Forbes); verification PARTIAL
(read via Wikipedia, not forbes.com, which is not reachable without its bot wall).
Gap: Forbes releases 2024 and 2025 (seasons 2023, 2024) are not on the page.
"""
from __future__ import annotations

import io
import re

import numpy as np
import pandas as pd

from src.ingest.payrolls import team_to_franch
from src.utils.io import PROCESSED, get

URL = "https://en.wikipedia.org/wiki/Forbes_list_of_the_most_valuable_MLB_teams"


def _musd(x) -> float:
    s = str(x).replace(",", "")
    m = re.search(r"([\d.]+)\s*(billion|million)?", s)
    if not m:
        return float("nan")
    v = float(m.group(1))
    return v * 1000 if m.group(2) == "billion" else v


def main(offline: bool = False):
    html = get(URL, offline=offline)
    tabs = pd.read_html(io.StringIO(html))
    hist = next(t for t in tabs if "Team" in t.columns and "2012" in [str(c) for c in t.columns])
    rank = next(t for t in tabs if any(str(c).startswith("Operating income") for c in t.columns))
    rows = []
    for _, r in hist.iterrows():
        fr = team_to_franch(r["Team"])
        for c in hist.columns[1:]:
            rows.append(dict(season=int(c), forbes_release_year=int(c) + 1, franch=fr, team=r["Team"],
                             forbes_value_musd=_musd(r[c]), table="historical (US$ millions)"))
    vcol = next(c for c in rank.columns if str(c).startswith("Value"))
    rcol = next(c for c in rank.columns if str(c).startswith("Revenue"))
    ocol = next(c for c in rank.columns if str(c).startswith("Operating income"))
    for _, r in rank.iterrows():
        oi = str(r[ocol]).replace("\u2013", "-").replace("\u2212", "-")
        rows.append(dict(season=2025, forbes_release_year=2026, franch=team_to_franch(r["Team"]), team=r["Team"],
                         forbes_value_musd=_musd(r[vcol]), forbes_revenue_musd=_musd(r[rcol]),
                         forbes_operating_income_musd=(-1 if oi.strip().startswith("-") else 1) * _musd(oi),
                         table="ranking (Forbes 2026 list)"))
    d = pd.DataFrame(rows)
    assert d.groupby("season").franch.nunique().eq(30).all(), d.groupby("season").franch.nunique()
    assert d.forbes_value_musd.notna().all()
    chk = d.set_index(["season", "franch"]).forbes_value_musd
    assert chk[(2022, "NYY")] == 7100 and chk[(2021, "NYY")] == 6000 and chk[(2025, "NYY")] == 8500
    assert d[d.season == 2025].forbes_revenue_musd.notna().all()
    assert d.set_index(["season", "franch"]).forbes_operating_income_musd[(2025, "NYY")] == -53
    d["source"] = URL + " (cites Forbes)"
    d["label"] = "SOURCED (third-party estimate: Forbes)"
    d["verification"] = "PARTIAL (via Wikipedia)"
    d["revenue_oi_status"] = np.where(d.season == 2025, "ESTIMATED (Forbes 2026 list via Wikipedia)",
                                      "MISSING (M3 manual)")
    d.sort_values(["season", "franch"]).to_csv(PROCESSED / "forbes_valuations.csv", index=False)
    print(d.groupby("season").forbes_value_musd.agg(["count", "sum", "median", "max"]).round(0))


if __name__ == "__main__":
    main()
