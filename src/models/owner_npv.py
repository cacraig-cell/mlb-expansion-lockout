"""Phase 4 (H4): owners' and players' present values by scenario, per-owner NPV components, break-even balance loss,
and how long past expansion clubs took to reach the league-median record.

Reference = SQ_30 (status quo, 30 clubs, no further games lost). PV at 2026, nominal, owners' discount rate.
Players' PV = aggregate compensation (CBT basis) minus, with expansion, the outside option of the 80 new 40-man
players (AAA pay). Incumbent owners' PV = incumbents' revenue - incumbents' payroll + expansion fees received.
Other costs are identical across scenarios and cancel.
Labels: ESTIMATED (model outputs from SOURCED payroll/revenue bases and ASSUMED parameters).
"""
from __future__ import annotations

from functools import lru_cache

import numpy as np
import pandas as pd

from src.models.payroll_sim import data, paths
from src.utils.io import PROCESSED, TABLES

SCEN = ["SQ_30", "SQ_32", "CAP_30", "CAP_32", "CF_30", "CF_32", "CFE_30", "CFE_32"]


def pv_table(p: dict, pa: dict | None = None) -> dict:
    pa = pa or paths(p)
    yrs = pa["years"]
    d = (1 + p["discount"]) ** -(yrs - 2026)
    on = yrs >= p["first_season"]
    ref = pa["SQ_30"]
    out = {}
    d_fy = (1 + p["discount"]) ** -(_fee_year(p) - 2026)
    fee_ask = p["fee_busd"] * 1000
    outside = np.where(on, p["new_teams"] * p["forty"] * p["aaa_salary"] / 1e6 * (1 + p["growth"]) ** (yrs - 2026), 0)
    for k in SCEN:
        s = pa[k]
        n = int(k.split("_")[1])
        inc_rev = pa["I32"] if n == 32 else pa["R30"]
        dP = float(((s["P"] - ref["P"]) * d).sum() - ((outside * d).sum() if n == 32 else 0))
        dilution = float(((inc_rev - pa["R30"]) * d).sum())
        labor = float(-((s["Pinc"] - ref["Pinc"]) * d).sum())
        if n == 32:
            # one new club: operating cash flow (revenue - payroll - non-player costs) and 2046 market value
            nc = (pa["newrev"] * (1 - data()["nonplayer_cost_share"]) - s["PN"] / 2) * np.where(on, 1, 0)
            ocf = float((nc * d).sum())
            tv = terminal_value(p, yrs)
            wtp = (ocf + tv) / d_fy                      # max fee per club, fee-year $M
            fee_club = min(fee_ask, max(wtp, 0.0)) if p.get("endogenous_fee", 1.0) else fee_ask
            fee = 2 * fee_club * d_fy
            new_owner = ocf - fee_club * d_fy
            be_g = breakeven_g(p, yrs, ocf, fee_ask * d_fy)
        else:
            ocf = tv = wtp = fee_club = new_owner = be_g = np.nan
            fee = 0.0
        out[k] = dict(dP=dP, dO=fee + dilution + labor, fee_pv=fee, dilution_pv=dilution, labor_pv=labor,
                      per_owner=(fee + dilution + labor) / 30, fee_per_club_musd=fee_club,
                      buyer_wtp_musd=wtp, wtp_ge_ask=(wtp >= fee_ask) if n == 32 else np.nan,
                      new_owner_ocf_pv=ocf, new_owner_npv_ex_terminal=new_owner, new_owner_terminal_pv=tv,
                      new_owner_npv_with_terminal=new_owner + tv, new_owner_breakeven_g=be_g,
                      new_owner_npv_at_ask=ocf + tv - fee_ask * d_fy)
    return out


def _fee_year(p):
    return p["first_season"] - p["fee_lead"]


@lru_cache(maxsize=1)
def club_value_2025() -> float:
    """Median Forbes club value for the 2025 season ($M; Forbes via Wikipedia, ESTIMATED)."""
    f = pd.read_csv(PROCESSED / "forbes_valuations.csv")
    return float(f[f.season == 2025].forbes_value_musd.median())


def terminal_value(p: dict, yrs, g: float | None = None) -> float:
    """PV (2026) of one expansion club's market value at the horizon end: the median 2025 Forbes club value scaled
    by the new club's relative revenue, compounded at the franchise appreciation rate. Independent of the fee paid."""
    g = p["franchise_g"] if g is None else g
    t_end = int(yrs.max())
    v0 = club_value_2025() * p["new_rev_rel_median"]
    return float(v0 * (1 + g) ** (t_end - 2025) * (1 + p["discount"]) ** -(t_end - 2026))


def breakeven_g(p: dict, yrs, ocf_pv: float, fee_pv_one: float) -> float:
    """Appreciation rate at which a buyer paying the asked fee exactly breaks even (NPV incl. terminal value = 0)."""
    t_end = int(yrs.max())
    need = (fee_pv_one - ocf_pv) * (1 + p["discount"]) ** (t_end - 2026)
    v0 = club_value_2025() * p["new_rev_rel_median"]
    if need <= 0:
        return -1.0
    return float((need / v0) ** (1 / (t_end - 2025)) - 1)


def balance_cost_pv(p: dict, pa: dict, loss: float, years: int) -> float:
    """APPENDIX ONLY (not in the baseline). PV of league revenue lost if worse competitive balance costs `loss`
    of 32-club league revenue in the first expansion season, phasing out linearly to zero over `years` seasons
    (the median catch-up time of past expansion clubs)."""
    yrs = pa["years"]
    d = (1 + p["discount"]) ** -(yrs - 2026)
    k = yrs - p["first_season"]
    w = np.where((k >= 0) & (k < years), loss * (1 - k / years), 0.0)
    return float((w * pa["R32"] * d).sum())


def with_balance_cost(p: dict, pa: dict, pv: dict, loss: float, years: int) -> dict:
    """dP, dO for the 32-club scenarios after the appendix balance cost. Players bear their revenue share
    (s0 under SQ; the negotiated share under cap+floor; cap-only: s0 as an approximation), owners the rest,
    as in breakeven()."""
    L = balance_cost_pv(p, pa, loss, years)
    share = {"SQ": pa["s0"], "CAP": pa["s0"], "CF": p["share_players"] * p["rev_def_ratio"],
             "CFE": p["share_players"] * p["rev_def_ratio"]}
    return {k: (pv[k]["dP"] - share[k.split("_")[0]] * L, pv[k]["dO"] - (1 - share[k.split("_")[0]]) * L)
            for k in SCEN if k.endswith("_32")}


def breakeven(p: dict, pa: dict | None = None, pv: dict | None = None) -> dict:
    """Annual league revenue loss (share of revenue, from first season) from worse competitive balance that would
    erase incumbent owners' gain from expansion within a regime. Owners bear (1 - players' share) of lost revenue."""
    pa = pa or paths(p)
    pv = pv or pv_table(p, pa)
    yrs = pa["years"]
    d = (1 + p["discount"]) ** -(yrs - 2026)
    on = yrs >= p["first_season"]
    out = {}
    for reg, share in (("SQ", pa["s0"]), ("CF", p["share_players"] * p["rev_def_ratio"])):
        gain = pv[f"{reg}_32"]["dO"] - pv[f"{reg}_30"]["dO"]
        base_ = float(((1 - share) * pa["R32"] * d * on).sum())
        ell = gain / base_ if base_ > 0 else np.nan
        r_first = float(pa["R32"][on][0]) if on.any() else np.nan
        out[reg] = dict(expansion_gain_per_owner_musd=gain / 30, breakeven_share_of_revenue=ell,
                        breakeven_musd_first_season=ell * r_first)
    return out


def catch_up() -> pd.DataFrame:
    """Seasons for each post-1960 expansion club to first reach the league-median win% and a 3-season rolling
    median-or-better record (Lahman 1961-2021 + Stats API standings 2022-26 via team_season)."""
    from src.ingest.lahman import table
    t = table("Teams")[["yearID", "lgID", "franchID", "W", "L"]].rename(columns={"yearID": "season"})
    t["wpct"] = t.W / (t.W + t.L)
    ts = pd.read_csv(PROCESSED / "team_season.csv")
    late = ts[ts.season >= 2022][["season", "franch", "win_pct"]].rename(columns={"franch": "franchID",
                                                                                   "win_pct": "wpct"})
    t = pd.concat([t[t.season >= 1961][["season", "franchID", "wpct"]], late], ignore_index=True)
    t["median"] = t.groupby("season").wpct.transform("median")
    first = {"LAA": 1961, "ANA": 1961, "TEX": 1961, "NYM": 1962, "HOU": 1962, "KCR": 1969, "MIL": 1969,
             "WSN": 1969, "SDP": 1969, "SEA": 1977, "TOR": 1977, "COL": 1993, "FLA": 1993, "ARI": 1998, "TBD": 1998}
    rows = []
    for fr, y0 in first.items():
        d = t[(t.franchID == fr) & (t.season >= y0)].sort_values("season")
        if d.empty:
            continue
        d = d.assign(k=d.season - y0 + 1, gap=d.wpct - d["median"])
        hit = d[d.gap >= 0]
        roll = d.gap.rolling(3).mean()
        hit3 = d[roll >= 0]
        rows.append(dict(franch=fr, first_season=y0, seasons_to_median=int(hit.k.iloc[0]) if len(hit) else np.nan,
                         seasons_to_3yr_median=int(hit3.k.iloc[0]) if len(hit3) else np.nan,
                         gap_yrs_1_5=d[d.k <= 5].gap.mean(), gap_yrs_6_10=d[d.k.between(6, 10)].gap.mean(),
                         gap_yrs_11_20=d[d.k.between(11, 20)].gap.mean(), label="ESTIMATED"))
    return pd.DataFrame(rows).drop_duplicates("first_season" if False else "franch")


def franchise_appreciation() -> pd.DataFrame:
    """CAGR of Forbes franchise values (via Wikipedia; ESTIMATED) used to set config p4.franchise_appreciation_nominal."""
    f = pd.read_csv(PROCESSED / "forbes_valuations.csv").pivot(index="franch", columns="season",
                                                                 values="forbes_value_musd")
    rows = []
    for a, b in ((2012, 2025), (2016, 2025), (2019, 2025)):
        club = (f[b] / f[a]) ** (1 / (b - a)) - 1
        rows.append(dict(start=a, end=b, cagr_league_total=(f[b].sum() / f[a].sum()) ** (1 / (b - a)) - 1,
                         cagr_median_club=club.median(), cagr_club_p25=club.quantile(.25),
                         cagr_club_p75=club.quantile(.75), label="ESTIMATED (Forbes via Wikipedia)"))
    return pd.DataFrame(rows)


def main(offline: bool = False):
    from src.sim.params import base
    p = base()
    pa = paths(p)
    pv = pv_table(p, pa)
    t = pd.DataFrame(pv).T.reset_index().rename(columns={"index": "scenario"})
    t["both_better_vs_SQ30"] = (t.dP > 0) & (t.dO > 0)
    t["label"] = "ESTIMATED"
    t.to_csv(TABLES / "p4_h4_pv_by_scenario_base.csv", index=False)
    be = pd.DataFrame(breakeven(p, pa, pv)).T.reset_index().rename(columns={"index": "regime"})
    be["label"] = "ESTIMATED"
    be.to_csv(TABLES / "p4_balance_breakeven_base.csv", index=False)
    rows = []
    for g in (p["franchise_g"], 0.111):
        for endo in (1.0, 0.0):
            q = dict(p, franchise_g=g, endogenous_fee=endo)
            pq = pv_table(q)
            for k in SCEN:
                if not k.endswith("_32"):
                    continue
                r = pq[k]
                rows.append(dict(scenario=k, appreciation=g, fee_rule="endogenous" if endo else "exogenous",
                                 fee_asked_musd=p["fee_busd"] * 1000, buyer_wtp_musd=r["buyer_wtp_musd"],
                                 fee_paid_musd=r["fee_per_club_musd"], ocf_pv=r["new_owner_ocf_pv"],
                                 terminal_pv=r["new_owner_terminal_pv"],
                                 npv_at_ask_ex_terminal=r["new_owner_ocf_pv"] - p["fee_busd"] * 1000 * (
                                     1 + p["discount"]) ** -(_fee_year(p) - 2026),
                                 npv_at_ask_with_terminal=r["new_owner_npv_at_ask"],
                                 breakeven_appreciation_at_ask=r["new_owner_breakeven_g"],
                                 dP=r["dP"], dO=r["dO"], both_better=(r["dP"] > 0) and (r["dO"] > 0),
                                 label="ESTIMATED"))
    tv = pd.DataFrame(rows)
    tv.to_csv(TABLES / "p4_new_owner_npv_base.csv", index=False)
    print(tv.round(3).to_string(index=False))
    from src.sim.params import P4
    rows = []
    for ell in P4["balance_cost_appendix_losses"]:
        r = with_balance_cost(p, pa, pv, ell, P4["balance_cost_appendix_years"])
        for k, (dp, do) in r.items():
            rows.append(dict(loss_first_season=ell, phase_out_years=P4["balance_cost_appendix_years"], scenario=k,
                             dP=dp, dO=do, both_better_vs_SQ30=(dp > 0) and (do > 0), label="ESTIMATED (appendix)"))
    pd.DataFrame(rows).to_csv(TABLES / "p4_balance_cost_appendix_base.csv", index=False)
    phi = []
    for f in (0.5, 0.75, 1.0):
        q = dict(p, phi_new_rev=f)
        pq = pv_table(q)
        phi.append(dict(phi=f, SQ_32_dP=pq["SQ_32"]["dP"], SQ_32_dO=pq["SQ_32"]["dO"], CF_32_dP=pq["CF_32"]["dP"],
                        CF_32_dO=pq["CF_32"]["dO"], label="ESTIMATED"))
    pd.DataFrame(phi).to_csv(TABLES / "p4_phi_sensitivity.csv", index=False)
    franchise_appreciation().to_csv(TABLES / "p4_franchise_appreciation.csv", index=False)
    cu = catch_up()
    cu.to_csv(TABLES / "p4_expansion_catchup.csv", index=False)
    print(t.round(1).to_string(index=False))
    print(be.round(4).to_string(index=False))
    print(cu.round(3).to_string(index=False))
    print(cu[["seasons_to_median", "seasons_to_3yr_median", "gap_yrs_1_5", "gap_yrs_6_10", "gap_yrs_11_20"]]
          .describe().round(3))


if __name__ == "__main__":
    main()
