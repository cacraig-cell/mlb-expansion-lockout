"""Phase 4 (H5): disagreement points, generalized Nash bargaining with transferable utility, agreement zone (ZOPA),
and a Rubinstein patience check.

Disagreement = the lockout lasts D games of 2027, then status-quo terms resume (SQ_30).
  Players lose pro-rata 2027 pay: P_2027 x D/162 (stipends are paid from players' own union funds: a transfer
  among players, zero for players as a group).
  Owners lose (f x R_2027 - P_2027 - v x non-player costs_2027) x D/162: revenue lost net of payroll and avoidable
  costs (non-player cost share from Forbes 2026 list, ESTIMATED; f, v ASSUMED).
  If D > 0, a post-stoppage revenue hit h x R_2028 is split by the status-quo labour share.
Package X (vs SQ_30): gains (gP, gO). Joint surplus over disagreement S = gP + gO + L_P + L_O.
  ZOPA exists iff S > 0. Package is self-enforcing (inside the ZOPA without side payments) iff gP >= -L_P and
  gO >= -L_O. Nash: players get -L_P + beta x S; T = Nash share - gP is the side payment owners would owe players
  (negative: players owe owners, e.g. via a lower revenue share or smaller minimum-salary increase).
Rubinstein: player share = (1 - dO)/(1 - dP dO) with monthly discount factors from the two discount rates.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.models.owner_npv import SCEN, pv_table
from src.models.payroll_sim import data, paths
from src.utils.io import TABLES


def disagreement(p: dict, pa: dict, D: float) -> tuple[float, float]:
    yrs = pa["years"]
    d = (1 + p["discount"]) ** -(yrs - 2026)
    i27, i28 = 0, 1
    R27, P27 = pa["R30"][i27], pa["SQ_30"]["P"][i27]
    npc = data()["nonplayer_cost_share"] * R27
    frac = D / 162
    LP = P27 * frac * d[i27]
    LO = max(p["owner_rev_loss_share"] * R27 - P27 - p["var_cost_share"] * npc, 0) * frac * d[i27]
    if D > 0:
        hit = p["post_stop_hit"] * pa["R30"][i28] * d[i28]
        LP += pa["s0"] * hit
        LO += (1 - pa["s0"]) * hit
    return float(LP), float(LO)


def nash(gP, gO, LP, LO, beta):
    S = gP + gO + LP + LO
    nP = -LP + beta * S
    return dict(joint_surplus=S, zopa_exists=S > 0, self_enforcing=(gP >= -LP) and (gO >= -LO),
                nash_dP=nP, nash_dO=-LO + (1 - beta) * S, side_payment_to_players=nP - gP)


def rubinstein(r_owner: float, r_player: float) -> float:
    dO, dP = (1 + r_owner) ** (-1 / 12), (1 + r_player) ** (-1 / 12)
    return (1 - dO) / (1 - dP * dO)


def evaluate(p: dict) -> dict:
    """All bargaining outcomes for one parameter vector (used by Monte Carlo)."""
    pa = paths(p)
    pv = pv_table(p, pa)
    LP, LO = disagreement(p, pa, p["games_lost"])
    out = dict(L_players=LP, L_owners=LO)
    capP, capO = pv["CAP_30"]["dP"], pv["CAP_30"]["dO"]
    for k in SCEN[1:]:
        gP, gO = pv[k]["dP"], pv[k]["dO"]
        nb = nash(gP, gO, LP, LO, p["beta_nash"])
        out.update({f"{k}_dP": gP, f"{k}_dO": gO, f"{k}_per_owner": pv[k]["per_owner"],
                    f"{k}_both_vs_SQ": (gP > 0) and (gO > 0),
                    f"{k}_both_vs_CAP30": (gP > capP) and (gO > capO),
                    f"{k}_transferable_vs_SQ": gP + gO > 0,
                    f"{k}_self_enforcing": nb["self_enforcing"], f"{k}_S": nb["joint_surplus"],
                    f"{k}_side_payment": nb["side_payment_to_players"]})
        if k.endswith("_32"):
            out.update({f"{k}_wtp": pv[k]["buyer_wtp_musd"], f"{k}_fee_paid": pv[k]["fee_per_club_musd"],
                        f"{k}_npv_at_ask": pv[k]["new_owner_npv_at_ask"],
                        f"{k}_be_g": pv[k]["new_owner_breakeven_g"]})
    out["rubinstein_player_share"] = rubinstein(p["discount"], p["player_discount"])
    out["s0"] = pa["s0"]
    return out


def main(offline: bool = False):
    from src.sim.params import base
    p = base()
    pa = paths(p)
    pv = pv_table(p, pa)
    rows = []
    for D in (0, 30, 60, 162):
        LP, LO = disagreement(p, pa, D)
        for k in SCEN[1:]:
            nb = nash(pv[k]["dP"], pv[k]["dO"], LP, LO, p["beta_nash"])
            rows.append(dict(games_lost=D, scenario=k, gP=pv[k]["dP"], gO=pv[k]["dO"], L_players=LP, L_owners=LO,
                             zopa_players_min=-LP, zopa_players_max=-LP + nb["joint_surplus"], **nb,
                             label="ESTIMATED"))
    t = pd.DataFrame(rows)
    t.to_csv(TABLES / "p4_h5_bargaining_base.csv", index=False)
    rb = pd.DataFrame([dict(r_owner=ro, r_player=rp, player_share=rubinstein(ro, rp))
                       for ro in (0.06, 0.08, 0.12) for rp in (0.08, 0.15, 0.30)])
    rb["label"] = "ESTIMATED"
    rb.to_csv(TABLES / "p4_h5_rubinstein.csv", index=False)
    print(t[t.scenario.isin(["CF_32", "SQ_32", "CF_30", "CAP_30"])]
          [["games_lost", "scenario", "gP", "gO", "L_players", "L_owners", "joint_surplus", "self_enforcing",
            "side_payment_to_players"]].round(0).to_string(index=False))
    print(rb.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
