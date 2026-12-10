"""Phase 3e: work-stoppage incidence by player tier (DESCRIPTIVE).

Episodes:
  1994-95 strike (Aug 12 1994 - Apr 2 1995): 1994 season truncated (~113-117 of 162 games); 1995 = 144 games.
  2021-22 lockout (Dec 2 2021 - Mar 10 2022): offseason only; 2022 played 162 games -> no regular-season pay lost.
Measures by tier (pre_arb / arb / fa_mid / star, service proxy from Phase 2, ESTIMATED):
  (1) lost regular-season pay = salary x (162 - team games played)/162 (pro-rata; ESTIMATED),
  (2) continuation: share of base-year players appearing in MLB next season,
  (3) next-season real salary growth (log, 2026 USD) among stayers with salaries in both years.
Comparison cohorts: adjacent non-stoppage base years. Base year 2019 (-> 2020 pandemic) reported separately.
Caveats: 1994 was a players' strike, not a lockout; B-Ref salary coverage after 2016 is partial (2020-22 ~37-45%
of player-seasons), so salary growth for 2021->22 is fragile. Continuation does not need salaries.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.ingest.lahman import table
from src.utils.io import PROCESSED, TABLES

EPISODES = {
    "strike_1994": dict(base=[1993, 1994], comp=[1989, 1990, 1991, 1992, 1996, 1997, 1998]),
    "lockout_2021": dict(base=[2021], comp=[2015, 2016, 2017, 2018, 2022, 2023, 2024]),
    "pandemic_2019": dict(base=[2019], comp=[2015, 2016, 2017, 2018, 2022, 2023, 2024]),
}
TIERS = ["pre_arb", "arb", "fa_mid", "star"]


def transitions(p: pd.DataFrame) -> pd.DataFrame:
    p = p[p.level.eq("MLB") | p.level.isna()] if "level" in p else p
    nxt = p[["player_ID", "season", "salary_2026usd"]].copy()
    nxt["season"] -= 1
    d = p.merge(nxt.rename(columns={"salary_2026usd": "sal_next"}).assign(present_next=1),
                on=["player_ID", "season"], how="left")
    d["present_next"] = d.present_next.fillna(0)
    ok = (d.sal_next > 0) & (d.salary_2026usd > 0)
    d["dlog_sal"] = np.where(ok, np.log(d.sal_next.where(ok)) - np.log(d.salary_2026usd.where(ok)), np.nan)
    return d


def compare(d: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for ep, cfg in EPISODES.items():
        for base in cfg["base"]:
            for tier in TIERS + ["all"]:
                sel = d if tier == "all" else d[d.tier == tier]
                a = sel[sel.season == base]
                c = sel[sel.season.isin(cfg["comp"])]
                if len(a) == 0 or len(c) == 0:
                    continue
                pa, pc = a.present_next.mean(), c.present_next.mean()
                se = np.sqrt(pa * (1 - pa) / len(a) + pc * (1 - pc) / len(c))
                ga, gc = a.dlog_sal.dropna(), c.dlog_sal.dropna()
                se_g = np.sqrt(ga.var() / max(len(ga), 1) + gc.var() / max(len(gc), 1))
                rows.append(dict(episode=ep, base_season=base, tier=tier, n_base=len(a), n_comp=len(c),
                                 cont_rate_base=pa, cont_rate_comp=pc, cont_diff=pa - pc, cont_diff_se=se,
                                 n_sal_pairs_base=len(ga), sal_growth_base=ga.mean(), sal_growth_comp=gc.mean(),
                                 sal_growth_diff=ga.mean() - gc.mean(), sal_growth_diff_se=se_g,
                                 comp_seasons=",".join(map(str, cfg["comp"])),
                                 se_type="independent-proportions / Welch (descriptive; no clustering)",
                                 fragile=bool(base >= 2017 and tier != "all") or ep == "pandemic_2019",
                                 label="ESTIMATED"))
    return pd.DataFrame(rows)


def lost_pay(p: pd.DataFrame) -> pd.DataFrame:
    t = table("Teams")
    games = t[t.yearID.isin([1994, 1995])][["yearID", "franchID", "G"]].rename(columns={"yearID": "season", "franchID": "franch", "G": "team_G"})
    d = p[p.season.isin([1994, 1995])].merge(games, on=["season", "franch"], how="left")
    d = d[d.salary_2026usd.notna() & d.team_G.notna()]
    d["share_lost"] = (162 - d.team_G).clip(lower=0) / 162
    d["lost_2026usd"] = d.salary_2026usd * d.share_lost
    out = (d.groupby(["season", "tier"])
           .agg(n=("lost_2026usd", "size"), median_salary_2026usd=("salary_2026usd", "median"),
                median_lost_2026usd=("lost_2026usd", "median"), total_lost_2026usd_m=("lost_2026usd", lambda x: x.sum() / 1e6),
                mean_share_lost=("share_lost", "mean"))
           .reset_index())
    tot = out.groupby("season").total_lost_2026usd_m.transform("sum")
    out["share_of_total_lost"] = out.total_lost_2026usd_m / tot
    out["method"] = "pro-rata salary x games not played / 162; Lahman salaries (SOURCED) x CPI"
    out["label"] = "ESTIMATED"
    return out


def main(offline: bool = False):
    p = pd.read_csv(PROCESSED / "player_season.csv")
    d = transitions(p)
    cmp_ = compare(d)
    cmp_.to_csv(TABLES / "p3e_stoppage_continuation_salary.csv", index=False)
    lp = lost_pay(p)
    lp.to_csv(TABLES / "p3e_strike_lost_pay_by_tier.csv", index=False)
    print(cmp_[["episode", "base_season", "tier", "n_base", "cont_rate_base", "cont_diff", "cont_diff_se",
                "n_sal_pairs_base", "sal_growth_diff", "sal_growth_diff_se"]].round(3).to_string(index=False))
    print(lp.round(3).drop(columns=["method"]).to_string(index=False))


if __name__ == "__main__":
    main()
