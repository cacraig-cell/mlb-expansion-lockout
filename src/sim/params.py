"""Parameters for Phase 4 models: base case from config/assumptions.yaml, and Monte Carlo draws.

Every model function takes a flat dict `p`. `base()` returns central values; `draws(n, seed)` returns a
DataFrame of n parameter vectors (uniform over each `range` unless the YAML says otherwise).
`RANGES` lists (name, low, high) for one-at-a-time sensitivity (tornado).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.utils.config import assumptions

A = assumptions()
P4 = A["p4"]


def _v(block, key):
    return block[key]["value"]


# name -> (yaml block, key)
RANGED = {
    "fee_busd": (A["expansion"], "fee_per_team_busd"),
    "first_season": (A["expansion"], "first_season"),
    "central_share": (A["expansion"], "central_revenue_share_of_total"),
    "new_rev_rel_median": (A["expansion"], "new_team_revenue_relative_to_median"),
    "new_national_incr": (A["expansion"], "new_market_incremental_national_revenue_share"),
    "discount": (A["finance"], "owner_discount_rate"),
    "growth": (A["finance"], "revenue_growth_nominal"),
    "revenue_2026_busd": (A["finance"], "league_revenue_2026_busd"),
    "beta_nash": (A["bargaining"], "nash_beta_players"),
    "rev_def_ratio": (P4, "revenue_definition_ratio"),
    "realloc": (P4, "cap_only_reallocation_share"),
    "phi_new_rev": (P4, "sq_share_on_new_revenue"),
    "new_pay_pctile": (P4, "new_club_payroll_percentile_sq"),
    "arb_share": (P4, "arb_share_of_payroll_change"),
    "floor_wins_beta": (P4, "floor_wins_beta"),
    "var_cost_share": (P4, "owner_variable_cost_share"),
    "post_stop_hit": (P4, "post_stoppage_revenue_hit"),
    "owner_rev_loss_share": (A["lockout"], "owner_revenue_loss_per_lost_game_share"),
    "aaa_salary": (P4, "aaa_salary_usd"),
    "forty_minor_salary": (P4, "forty_man_minor_salary_usd"),
    "player_discount": (P4, "player_discount_rate"),
    "horizon": (P4, "horizon_years"),
    "escrow_rate": (A["scenarios"], "escrow_withholding_rate"),
    "fixed_cost_scale": (P4, "liquidity_fixed_cost_scale"),
    "savings_scale": (P4, "liquidity_savings_scale"),
    "franchise_g": (P4, "franchise_appreciation_nominal"),
}
INTEGER = {"first_season", "horizon"}


def base() -> dict:
    p = {k: _v(b, key) for k, (b, key) in RANGED.items()}
    p.update(games_lost=0.0, share_players=_v(P4, "revenue_share_players"), start=_v(P4, "horizon_start"),
             regime_start=_v(P4, "regime_start"), floor_phase=_v(P4, "floor_phase_in_2028"),
             lag=_v(P4, "carryover_lag_years"), fee_lead=_v(P4, "fee_years_before_first_season"),
             min_new=_v(P4, "mlb_min_new_players_usd"), active=_v(A["roster"], "active_roster_per_team"),
             forty=_v(A["roster"], "forty_man_per_team"), new_teams=_v(A["roster"], "new_teams"),
             endogenous_fee=float(bool(_v(P4, "endogenous_fee"))))
    return p


RANGES = [(k, *b[key]["range"]) for k, (b, key) in RANGED.items() if "range" in b[key]]


def games_lost(rng: np.random.Generator, n: int) -> np.ndarray:
    """Mixture prior: P(0)=.35, U(1,30)=.25, U(31,60)=.20, U(61,162)=.20 (ASSUMED)."""
    u = rng.random(n)
    g = np.zeros(n)
    m1, m2, m3 = (u >= .35) & (u < .60), (u >= .60) & (u < .80), u >= .80
    g[m1] = rng.uniform(1, 30, m1.sum())
    g[m2] = rng.uniform(31, 60, m2.sum())
    g[m3] = rng.uniform(61, 162, m3.sum())
    return g


def draws(n: int | None = None, seed: int | None = None, beta_wins_dist: str = "uniform") -> pd.DataFrame:
    n = n or A["meta"]["monte_carlo_draws"]
    seed = A["meta"]["random_seed"] if seed is None else seed
    rng = np.random.default_rng(seed)
    b = base()
    out = {k: np.full(n, v, dtype=float) if isinstance(v, (int, float)) else [v] * n for k, v in b.items()}
    for k, lo, hi in RANGES:
        if k == "floor_wins_beta" and beta_wins_dist != "uniform":
            mode = lo if beta_wins_dist == "tri_low" else hi
            out[k] = rng.triangular(lo, mode, hi, n)
        elif k in INTEGER:
            out[k] = rng.integers(int(lo), int(hi) + 1, n).astype(float)
        else:
            out[k] = rng.uniform(lo, hi, n)
    out["games_lost"] = games_lost(rng, n)
    return pd.DataFrame(out)
