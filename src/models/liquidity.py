"""Phase 4 (H3): lockout liquidity by player type. Monthly cash flow from Oct 2026 to Dec 2027.

Key SOURCED fact: under the Uniform Player's Contract (2022-26 Basic Agreement, para. 2), salary is paid semi-monthly
during the championship season only. So pay is proportional across tiers and an OFFSEASON-ONLY lockout withholds no
MLB salary; it bites only through lost games (and, for 40-man minor leaguers, lost MiLB pay). Incidence therefore
comes from buffers: liquid savings vs fixed monthly costs (high-cost cities), taxes and agent fees, and the timing of
the MLBPA stipend ($15K/month Jan-Mar, $30K/month Apr-Sep for players who opt in; SOURCED, PARTIAL).
All player-type inputs are ASSUMED (config p4.liquidity_types); taxes use approximate 2025 federal single brackets.
Outputs per type x scenario: months until cash runs out (from Oct 1 2026), minimum balance, after-tax pay lost,
stipend replacement rate. Scenarios: no lockout, offseason only, 30 / 60 / 162 games lost.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.utils.config import assumptions
from src.utils.io import TABLES

TYPES = assumptions()["p4"]["liquidity_types"]
SCENARIOS = {"no_lockout": None, "offseason_only": 0, "games_30": 30, "games_60": 60, "games_162": 162}
BRACKETS = [(11925, .10), (48475, .12), (103350, .22), (197300, .24), (250525, .32), (626350, .35), (np.inf, .37)]
STD_DED, SS_BASE = 15000, 176100
SEASON_MONTHS = 6                                  # Apr-Sep paychecks (semi-monthly)
MONTHS = pd.period_range("2026-10", "2027-12", freq="M")


def federal_tax(income: float) -> float:
    taxable, tax, lo = max(income - STD_DED, 0), 0.0, 0.0
    for hi, r in BRACKETS:
        tax += max(min(taxable, hi) - lo, 0) * r
        lo = hi
    return tax


def net_rate(gross: float, state_local: float) -> float:
    if gross <= 0:
        return 0.0
    fica = 0.062 * min(gross, SS_BASE) + 0.0145 * gross + 0.009 * max(gross - 200000, 0)
    return (federal_tax(gross) + fica + state_local * gross) / gross


def simulate(t: dict, games_lost: float | None, stipend: bool, fixed_scale: float = 1.0,
             savings_scale: float = 1.0, escrow_rate: float = 0.0) -> dict:
    sal = t["salary"]
    tax = net_rate(sal, t["state_local_tax"])
    net_annual = sal * (1 - tax - t["agent_fee"])
    savings = savings_scale * t["savings_rate"] * net_annual * min(t["prior_years"], 3)
    fixed = fixed_scale * t["months_fixed_cost"]
    lockout = games_lost is not None
    lost_frac = (games_lost or 0) / 162
    months_lost = lost_frac * SEASON_MONTHS
    bal, path, cash_out, stip_total = savings, [], None, 0.0
    for m in MONTHS:
        inc = 0.0
        in_season = m.year == 2027 and 4 <= m.month <= 9
        if in_season:
            k = m.month - 4                                  # 0..5
            paid_share = np.clip((k + 1) - months_lost, 0, 1)  # fraction of this month's pay received
            inc += net_annual / SEASON_MONTHS * paid_share * (1 - escrow_rate)
            locked_this_month = paid_share < 1
        else:
            locked_this_month = lockout and (m.year == 2027 and m.month <= 3 or (m.year == 2026 and m.month == 12))
        if stipend and lockout:
            if m.year == 2027 and 1 <= m.month <= 3:
                inc += 15000 * (1 - 0.25)                   # stipend treated as taxable (ASSUMED ~25% withholding)
                stip_total += 15000
            elif in_season and locked_this_month:
                share_locked = 1 - paid_share if in_season else 1
                inc += 30000 * share_locked * (1 - 0.25)
                stip_total += 30000 * share_locked
        bal += inc - fixed
        path.append(bal)
        if bal < 0 and cash_out is None:
            cash_out = (m - MONTHS[0]).n + 1
    lost_net = net_annual * lost_frac
    return dict(liquid_savings_oct2026=savings, monthly_fixed=fixed, net_annual_pay=net_annual,
                months_covered_by_savings=savings / fixed, end_balance_dec2027=path[-1],
                effective_tax_rate=tax, months_until_cash_out=cash_out if cash_out else np.nan,
                runs_out_by_dec2027=cash_out is not None, min_balance=min(path),
                after_tax_pay_lost=lost_net, pay_lost_pct=100 * lost_frac,
                stipend_gross=stip_total,
                stipend_replacement_rate=(stip_total * 0.75 / lost_net) if lost_net > 0 else np.nan)


def table(fixed_scale=1.0, savings_scale=1.0, escrow_rate=0.0) -> pd.DataFrame:
    rows = []
    for name, t in TYPES.items():
        for sc, g in SCENARIOS.items():
            for st in (False, True):
                if sc == "no_lockout" and st:
                    continue
                r = simulate(t, g, st, fixed_scale, savings_scale, escrow_rate)
                r0 = simulate(t, None, False, fixed_scale, savings_scale, escrow_rate)
                r["cash_vs_no_lockout_dec2027"] = r["end_balance_dec2027"] - r0["end_balance_dec2027"]
                r["cash_vs_no_lockout_pct_net_pay"] = 100 * r["cash_vs_no_lockout_dec2027"] / r["net_annual_pay"]
                rows.append(dict(player_type=name, scenario=sc, stipend=st, **r, label="ESTIMATED (ASSUMED inputs)"))
    return pd.DataFrame(rows)


def main(offline: bool = False):
    t = table()
    t.to_csv(TABLES / "p4_h3_liquidity.csv", index=False)
    sens = []
    for lab, kw in (("fixed_costs_x0.6", dict(fixed_scale=.6)), ("fixed_costs_x1.5", dict(fixed_scale=1.5)),
                    ("savings_x0.5", dict(savings_scale=.5)), ("savings_x1.5", dict(savings_scale=1.5)),
                    ("escrow_10pct", dict(escrow_rate=.10))):
        x = table(**kw)
        x["sensitivity"] = lab
        sens.append(x)
    pd.concat(sens).to_csv(TABLES / "p4_h3_liquidity_sensitivity.csv", index=False)
    show = t[["player_type", "scenario", "stipend", "months_covered_by_savings", "months_until_cash_out",
              "cash_vs_no_lockout_pct_net_pay", "stipend_replacement_rate"]]
    print(show.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
