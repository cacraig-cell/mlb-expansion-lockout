"""Phase 4 (H2): payroll system x league size simulation, calibrated to M2 2026 CBT payrolls (SOURCED).

Regimes (start 2028; 2027 = status-quo terms in every scenario):
  SQ   status quo (CBT system). Players' aggregate = s0 x league revenue, s0 = 2026 CBT payroll / revenue
       (ESTIMATED). With 32 clubs the same share applies to the larger league revenue ("share-preserving",
       ASSUMED: two more bidders keep labour's share constant); the two new clubs spend at a percentile of
       incumbents' payrolls.
  CAP  cap only ($258.2M, 2028, indexed to revenue per club). Payroll above the cap is shed; a share `realloc`
       is re-spent by uncapped clubs. No floor, no share guarantee.
  CF   cap + floor ($258.2M / $180.2M; 90% floor phase-in in 2028) with the 50% players' share of MLB-defined
       revenue. True-up: CARRYOVER (base case, over/under-payment corrected 2 seasons later) or
       ESCROW (alternative: exact 50% within the season via withholding).
Revenue: league revenue R30_t = R_2026 x (1+g)^(t-2026). Expansion (from first_season) adds two clubs with revenue
`new_rev_rel_median` x the median club (Forbes 2026 list: median/mean = 0.872) and raises the central pool by
`new_national_incr`; incumbents now share the central pool (share `central_share` of revenue) 32 ways.
All dollar outputs nominal $M. Labels: payroll base SOURCED (M2); all projections ESTIMATED; parameters ASSUMED.
"""
from __future__ import annotations

from functools import lru_cache

import numpy as np
import pandas as pd

from src.utils.io import PROCESSED

CAP28, FLOOR28 = 258.2, 180.2          # $M, SOURCED (MLB proposal 2026-11-03)
REGIMES = ["SQ", "CAP", "CF", "CFE"]   # CFE = cap+floor with escrow true-up
SIZES = [30, 32]


@lru_cache(maxsize=1)
def data() -> dict:
    c = pd.read_csv(PROCESSED / "cbt_payroll.csv")
    c26 = c[c.season == 2026].sort_values("franch")
    f = pd.read_csv(PROCESSED / "forbes_valuations.csv")
    f25 = f[f.season == 2025]
    ts = pd.read_csv(PROCESSED / "team_season.csv")
    w26 = ts[ts.season == 2026].set_index("franch").win_pct.reindex(c26.franch).to_numpy()
    rev = f25.forbes_revenue_musd
    oi = f25.forbes_operating_income_musd.sum()
    cbt25 = c[c.season == 2025].cbt_payroll.sum() / 1e6
    return dict(franch=c26.franch.to_numpy(), pay26=c26.cbt_payroll.to_numpy() / 1e6,
                win26=w26, median_to_mean_rev=float(rev.median() / rev.mean()),
                nonplayer_cost_share=float((rev.sum() - oi - cbt25) / rev.sum()),
                forbes_rev_total=float(rev.sum()), forbes_oi_total=float(oi))


def gini(x) -> float:
    x = np.sort(np.asarray(x, float))
    n = len(x)
    return float((2 * np.arange(1, n + 1) - n - 1) @ x / (n * x.sum()))


def team_vector(p: dict, regime: str, n: int, year_full_floor: bool = True) -> dict:
    """Club payrolls in a steady-state regime year, expressed in 2026-relative units (2026 $M x revenue index).
    Returns incumbents (30) and new clubs (n-30) before any aggregate true-up."""
    d = data()
    inc = d["pay26"].copy()
    new = np.full(n - 30, np.quantile(inc, p["new_pay_pctile"])) if n > 30 else np.zeros(0)
    # per-club revenue index: cap/floor indexed to revenue per club
    per_club_idx = 1.0
    if n > 30:
        r32_over_r30 = 1 + p["central_share"] * p["new_national_incr"] + 2 * p["new_rev_rel_median"] * \
            d["median_to_mean_rev"] / 30
        per_club_idx = r32_over_r30 * 30 / n
    fl = FLOOR28 * per_club_idx * (1.0 if year_full_floor else p["floor_phase"])
    cap = CAP28 * per_club_idx
    if regime == "SQ":
        return dict(inc=inc, new=new, excess=0.0, cap=cap, floor=fl)
    excess = float(np.clip(inc - cap, 0, None).sum() + np.clip(new - cap, 0, None).sum())
    inc_c, new_c = np.minimum(inc, cap), np.minimum(new, cap)
    if regime == "CAP":
        # reallocated spending goes to uncapped clubs pro rata to their payroll (cannot push them over the cap)
        room = np.r_[cap - inc_c, cap - new_c]
        base_ = np.r_[inc_c, new_c] * (room > 1e-9)
        add = p["realloc"] * excess * base_ / base_.sum()
        add = np.minimum(add, room)
        allp = np.r_[inc_c, new_c] + add
        return dict(inc=allp[:30], new=allp[30:], excess=excess, cap=cap, floor=0.0)
    inc_c, new_c = np.maximum(inc_c, fl), np.maximum(new_c, fl)
    return dict(inc=inc_c, new=new_c, excess=excess, cap=cap, floor=fl)


def paths(p: dict) -> dict:
    """Yearly aggregates for every (regime, size). Keys: years, R30, R32, I (incumbent revenue),
    and for each scenario 'REG_n': P (players total), Pinc (paid by incumbents)."""
    d = data()
    start, H = int(p["start"]), int(p["horizon"])
    years = np.arange(start, start + H)
    R30 = p["revenue_2026_busd"] * 1000 * (1 + p["growth"]) ** (years - 2026)
    on = years >= p["first_season"]
    c, inc_, rel = p["central_share"], p["new_national_incr"], p["new_rev_rel_median"]
    newrev = rel * d["median_to_mean_rev"] * R30 / 30                    # per new club
    I32 = R30 * (1 - c + (30 / 32) * c * (1 + inc_))
    # new clubs' total revenue (local + their 2/32 of the central pool) = newrev each, calibrated on Forbes club revenue
    R32 = np.where(on, I32 + 2 * newrev, R30)
    I = np.where(on, I32, R30)
    s0 = d["pay26"].sum() / (p["revenue_2026_busd"] * 1000)
    out = dict(years=years, R30=R30, R32=R32, I30=R30, I32=I, s0=s0, newrev=newrev)
    idx = R30 / R30[0] * (1 + p["growth"]) ** (start - 2026)            # 2026-relative revenue index
    reg_on = years >= p["regime_start"]
    for n in SIZES:
        Rn = R32 if n == 32 else R30
        live = on if n == 32 else np.zeros_like(on)
        sq = team_vector(p, "SQ", n)
        # SQ: share-preserving aggregate; new clubs' payroll from percentile rule
        PN_sq = np.where(live, sq["new"].sum() * idx, 0.0)
        P_sq = s0 * (R30 + p["phi_new_rev"] * (Rn - R30))
        out[f"SQ_{n}"] = dict(P=P_sq, Pinc=P_sq - PN_sq, PN=PN_sq)
        for reg in ("CAP", "CF", "CFE"):
            tv_full = team_vector(p, "CAP" if reg == "CAP" else "CF", n, True)
            tv_ph = team_vector(p, "CAP" if reg == "CAP" else "CF", n, False)
            tv30_full = team_vector(p, "CAP" if reg == "CAP" else "CF", 30, True)
            tv30_ph = team_vector(p, "CAP" if reg == "CAP" else "CF", 30, False)
            P, PN, CL = np.zeros(H), np.zeros(H), np.zeros(H)
            for i, y in enumerate(years):
                if not reg_on[i]:
                    P[i] = s0 * Rn[i]
                    PN[i] = PN_sq[i]
                    continue
                tv = (tv_ph if y == p["regime_start"] else tv_full) if live[i] else \
                     (tv30_ph if y == p["regime_start"] else tv30_full)
                scale = idx[i]
                inc_pay = tv["inc"].sum() * scale
                new_pay = tv["new"].sum() * scale if live[i] else 0.0
                if reg == "CAP":
                    # share-preserving baseline minus shed payroll not re-spent (relative to SQ aggregate)
                    sq_total = P_sq[i]
                    raw_sq = (sq["inc"].sum() + (sq["new"].sum() if live[i] else 0)) * scale
                    P[i] = sq_total - (raw_sq - inc_pay - new_pay)
                    PN[i] = new_pay * (sq_total / raw_sq)
                else:
                    target = p["share_players"] * p["rev_def_ratio"] * Rn[i]
                    clamp = CL[i] = inc_pay + new_pay
                    if reg == "CFE":
                        P[i] = target
                    else:
                        # carryover: the gap between the 50% target and clamped payrolls in season t-lag is
                        # added to (or taken from) payrolls in season t. Paying each season's gap `lag` years later is
                        # algebraically the same as a cumulative true-up of the running balance (corr_t =
                        # D_{t-lag} - sum of corrections paid since), so undiscounted payments equal the target; the
                        # gaps of the final `lag` seasons are settled at the horizon (below).
                        j = i - int(p["lag"])
                        corr = (p["share_players"] * p["rev_def_ratio"] * Rn[j] - CL[j]) \
                            if j >= 0 and reg_on[j] else 0.0
                        P[i] = clamp + corr
                    PN[i] = P[i] * new_pay / clamp
            if reg == "CF" and int(p["lag"]) > 0:
                # settle the true-ups that fall due after the horizon (gaps of the last `lag` seasons) in the final
                # season, discounted back from their due date, so the horizon cut does not drop them
                L, last = int(p["lag"]), H - 1
                for j in range(max(H - L, 0), H):
                    if reg_on[j]:
                        due = j + L
                        gap = p["share_players"] * p["rev_def_ratio"] * Rn[j] - CL[j]
                        add = gap / (1 + p["discount"]) ** (due - last)
                        sh = PN[last] / P[last] if P[last] else 0.0
                        P[last] += add
                        PN[last] = P[last] * sh
            out[f"{reg}_{n}"] = dict(P=P, Pinc=P - PN, PN=PN)
    return out


def snapshot(p: dict, regime: str, n: int, with_tiers: bool = True) -> dict:
    """Distribution in a steady-state year: team Gini, wins, Noll-Scully (30 incumbents), tier payroll, player Gini."""
    d = data()
    reg = "CF" if regime in ("CF", "CFE") else regime
    tv = team_vector(p, reg, n)
    sq = team_vector(p, "SQ", 30)
    teams = np.r_[tv["inc"], tv["new"]]
    out = dict(team_gini=gini(teams), max_min_ratio=teams.max() / teams.min(),
               clubs_raised=int((tv["inc"] > sq["inc"] + 1e-9).sum()),
               clubs_cut=int((tv["inc"] < sq["inc"] - 1e-9).sum()),
               raised_musd=float(np.clip(tv["inc"] - sq["inc"], 0, None).sum()),
               cut_musd=float(np.clip(sq["inc"] - tv["inc"], 0, None).sum()))
    # on-field: win% shift of incumbents from relative-payroll changes (P3c beta), 2026 standings as base
    lr_old = np.log(sq["inc"] / sq["inc"].mean())
    lr_new = np.log(tv["inc"] / teams.mean())
    dw = p["floor_wins_beta"] * (lr_new - lr_old)
    w = d["win26"] + dw - dw.mean()
    low = sq["inc"] < FLOOR28
    out.update(wins_gained_below_floor_mean=float((dw - dw.mean())[low].mean() * 162) if regime != "SQ" else 0.0,
               noll_scully_2026=float(d["win26"].std() / (0.5 / np.sqrt(162))),
               noll_scully_new=float(w.std() / (0.5 / np.sqrt(162))))
    if with_tiers:
        out.update(tiers(p, tv, sq))
    return out


@lru_cache(maxsize=1)
def rosters() -> pd.DataFrame:
    """2026 rosters for player-level distribution: per club the 40 players with most games (B-Ref), salaries from
    B-Ref with the 2026 minimum ($780K) imputed where missing (ESTIMATED)."""
    ps = pd.read_csv(PROCESSED / "player_season.csv")
    r = ps[(ps.season == 2026) & ps.franch.notna()].sort_values("G", ascending=False)
    r = r.groupby("franch").head(40).copy()
    r["sal"] = r.salary.fillna(780000).clip(lower=780000) / 1e6
    return r[["franch", "player_ID", "tier", "sal"]]


def tiers(p: dict, tv: dict, sq: dict) -> dict:
    r = rosters()
    d = data()
    pos = {f: i for i, f in enumerate(d["franch"])}
    tot = {"pre_arb": 0.0, "arb": 0.0, "fa_mid": 0.0, "star": 0.0}
    sal_all = []
    for f, g in r.groupby("franch"):
        i = pos[f]
        delta = tv["inc"][i] - sq["inc"][i]                         # CBT-basis $M change
        s = g.sal.to_numpy().copy()
        t = g.tier.to_numpy()
        s = _apply_delta(s, t, delta * s.sum() / sq["inc"][i], p["arb_share"])
        for k in tot:
            tot[k] += s[t == k].sum()
        sal_all.append(s)
    if len(tv["new"]):
        # new clubs: clone the incumbent roster closest to the SQ percentile payroll, then move to target
        tgt = np.quantile(sq["inc"], p["new_pay_pctile"])
        j = int(np.argmin(np.abs(sq["inc"] - tgt)))
        g = r[r.franch == d["franch"][j]]
        for k_new in tv["new"]:
            s = g.sal.to_numpy().copy()
            s = _apply_delta(s, g.tier.to_numpy(), (k_new - sq["inc"][j]) * s.sum() / sq["inc"][j], p["arb_share"])
            for k in tot:
                tot[k] += s[g.tier.to_numpy() == k].sum()
            sal_all.append(s)
    allsal = np.concatenate(sal_all)
    out = {f"tier_{k}_musd": v for k, v in tot.items()}
    out["player_gini"] = gini(allsal)
    out["n_players"] = len(allsal)
    return out


def _apply_delta(s, t, delta, arb_share):
    fa = np.isin(t, ["fa_mid", "star"])
    arb = t == "arb"
    for mask, share in ((fa, 1 - arb_share), (arb, arb_share)):
        if mask.any() and s[mask].sum() > 0:
            s[mask] = s[mask] + delta * share * s[mask] / s[mask].sum()
    return np.maximum(s, 0.78)


def main(offline: bool = False):
    from src.sim.params import base
    from src.utils.io import TABLES
    p = base()
    pa = paths(p)
    rows = []
    disc = (1 + p["discount"]) ** -(pa["years"] - 2026)
    for k, v in pa.items():
        if isinstance(v, dict):
            reg, n = k.split("_")
            rows.append(dict(scenario=k, regime=reg, n_clubs=int(n),
                             players_share_2032=v["P"][pa["years"] == 2032][0] / (pa["R32"] if n == "32" else pa["R30"])[pa["years"] == 2032][0],
                             players_pv_musd=float((v["P"] * disc).sum()),
                             incumbent_payroll_pv_musd=float((v["Pinc"] * disc).sum()),
                             new_club_payroll_pv_musd=float((v["PN"] * disc).sum()), label="ESTIMATED"))
    agg = pd.DataFrame(rows)
    snaps = []
    for reg in ("SQ", "CAP", "CF"):
        for n in SIZES:
            snaps.append(dict(regime=reg, n_clubs=n, **snapshot(p, reg, n), label="ESTIMATED"))
    sn = pd.DataFrame(snaps)
    agg.to_csv(TABLES / "p4_payroll_paths_base.csv", index=False)
    sn.to_csv(TABLES / "p4_payroll_distribution_base.csv", index=False)
    print(f"s0 (2026 CBT / revenue) = {pa['s0']:.4f}; Forbes non-player cost share = {data()['nonplayer_cost_share']:.3f}")
    print(agg.round(3).to_string(index=False))
    print(sn.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
