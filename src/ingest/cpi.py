"""CPI-U (all items, U.S. city average, NSA, 1982-84=100) from BLS via the datahub mirror datasets/cpi-us."""
from __future__ import annotations

import pandas as pd

from src.utils.io import PROCESSED, RAW, git_mirror

URL = "https://github.com/datasets/cpi-us"
COMMIT = "4db01b6695c5ee792884b5ddb7e8b49a409fca32"
DEST = RAW / "cpi_mirror"


def build(offline: bool = False) -> pd.DataFrame:
    if not offline:
        git_mirror(URL, COMMIT, DEST)
    m = pd.read_csv(DEST / "data" / "cpiai.csv", parse_dates=["Date"])
    m["year"] = m.Date.dt.year
    a = m.groupby("year").agg(cpi=("Index", "mean"), months=("Index", "size")).reset_index()
    a["complete_year"] = a.months == 12
    base = a.loc[a.year == 2026, "cpi"].iloc[0]  # 2026 = Jan-Oct average (partial year)
    a["to_2026_usd"] = base / a.cpi
    a["label"] = "SOURCED"
    a.to_csv(PROCESSED / "cpi_annual.csv", index=False)
    return a


def main(offline: bool = False):
    a = build(offline)
    print(f"CPI {a.year.min()}-{a.year.max()} (2026 partial: {a.loc[a.year == 2026, 'months'].iloc[0]} months)")


if __name__ == "__main__":
    main()
