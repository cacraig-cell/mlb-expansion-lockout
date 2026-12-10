"""Baseball-Reference WAR daily files (player-season-stint WAR and partial salaries, 1871-present).

Polite access: two files, cached in data/raw/bref/. Not redistributed (gitignored).
"""
from __future__ import annotations

import pandas as pd

from src.utils.io import RAW, get

FILES = {"bat": "https://www.baseball-reference.com/data/war_daily_bat.txt",
         "pitch": "https://www.baseball-reference.com/data/war_daily_pitch.txt"}
DEST = RAW / "bref"


def fetch(offline: bool = False):
    DEST.mkdir(parents=True, exist_ok=True)
    for k, url in FILES.items():
        f = DEST / f"war_daily_{k}.txt"
        if not f.exists():
            f.write_text(get(url, offline=offline, timeout=180), encoding="utf-8")


def load(kind: str) -> pd.DataFrame:
    return pd.read_csv(DEST / f"war_daily_{kind}.txt", na_values=["NULL"], low_memory=False)


def main(offline: bool = False):
    fetch(offline)
    b = load("bat")
    print(f"B-Ref WAR bat rows {len(b):,}, seasons {b.year_ID.min()}-{b.year_ID.max()}")


if __name__ == "__main__":
    main()
