"""Market size: US Census CBSA population estimates (Vintage 2024) + Statistics Canada 2021 CMA
populations (via Wikipedia's table of StatCan census figures, cited)."""
from __future__ import annotations

import io

import pandas as pd

from src.utils.io import PROCESSED, get

CBSA_URL = "https://www2.census.gov/programs-surveys/popest/datasets/2020-2024/metro/totals/cbsa-est2024-alldata.csv"
CMA_URL = "https://en.wikipedia.org/wiki/List_of_census_metropolitan_areas_and_agglomerations_in_Canada"
CMAS = {"Toronto": "CA:Toronto", "Montreal": "CA:Montreal", "Vancouver": "CA:Vancouver"}


def build(offline=False) -> pd.DataFrame:
    txt = get(CBSA_URL, offline=offline)
    c = pd.read_csv(io.StringIO(txt), dtype={"CBSA": str}, encoding_errors="ignore")
    c = c[c.LSAD == "Metropolitan Statistical Area"]
    us = pd.DataFrame(dict(market=c.CBSA.astype(str), market_name=c.NAME, pop_2024=c.POPESTIMATE2024,
                           pop_year=2024, source="US Census Vintage 2024 CBSA estimates", label="SOURCED"))
    html = get(CMA_URL, offline=offline)
    rows = []
    for t in pd.read_html(io.StringIO(html)):
        cols = [" ".join(map(str, x)) if isinstance(x, tuple) else str(x) for x in t.columns]
        t.columns = cols
        namecol = next((x for x in cols if "name" in x.lower()), None)
        popcol = next((x for x in cols if x.lower().startswith("population") and "2021" in x), None)
        if not namecol or not popcol:
            continue
        for _, r in t.iterrows():
            for city, code in CMAS.items():
                if str(r[namecol]).startswith(city):
                    pop = pd.to_numeric(str(r[popcol]).replace(",", ""), errors="coerce")
                    rows.append(dict(market=code, market_name=str(r[namecol]), pop_2024=pop, pop_year=2021,
                                     source="Statistics Canada 2021 census CMA (via Wikipedia table)",
                                     label="SOURCED"))
        if rows:
            break
    ca = pd.DataFrame(rows).drop_duplicates("market")
    out = pd.concat([us, ca], ignore_index=True)
    out.to_csv(PROCESSED / "market_population.csv", index=False)
    return out


def main(offline: bool = False):
    d = build(offline)
    print(f"markets: {len(d)} (Canadian: {d.market.str.startswith('CA:').sum()})")


if __name__ == "__main__":
    main()
