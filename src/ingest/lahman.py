"""Lahman / Baseball Databank via a pinned public GitHub mirror (CC BY-SA 3.0, Chadwick Baseball Bureau).

The original chadwickbureau/baseballdatabank repo was deleted; xorq-labs maintains a mirror of the
community fork. Coverage: Teams 1871-2021, Salaries 1985-2016 (contrib/), People, Batting, Pitching.
"""
from __future__ import annotations

import pandas as pd

from src.utils.io import RAW, git_mirror

URL = "https://github.com/xorq-labs/baseballdatabank"
COMMIT = "7c6d48bae384c0b2669d0ee1133b99ed083dace6"
DEST = RAW / "lahman_mirror"


def fetch(offline: bool = False):
    if offline and not (DEST / "core").exists():
        raise FileNotFoundError("Lahman mirror not cached; run without --offline once")
    if not offline:
        git_mirror(URL, COMMIT, DEST)
    return DEST


def table(name: str) -> pd.DataFrame:
    for sub in ("core", "contrib"):
        f = DEST / sub / f"{name}.csv"
        if f.exists():
            return pd.read_csv(f, low_memory=False)
    raise FileNotFoundError(name)


def main(offline: bool = False):
    fetch(offline)
    t = table("Teams")
    print(f"Lahman Teams {t.yearID.min()}-{t.yearID.max()}; Salaries {table('Salaries').yearID.max()}")


if __name__ == "__main__":
    main()
