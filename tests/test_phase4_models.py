"""Phase 4 unit tests: accounting identities, hand-checkable cases, determinism."""
import numpy as np
import pytest

from src.models import bargaining as bg
from src.models import liquidity as lq
from src.models.owner_npv import pv_table
from src.models.payroll_sim import gini, paths, team_vector
from src.sim.params import base, draws

pytestmark = pytest.mark.skipif(not __import__("src.ingest.cbt_payrolls", fromlist=["FILE"]).FILE.exists(),
                                reason="M2 file absent")


def test_draws_deterministic_and_in_range():
    a, b = draws(500), draws(500)
    assert a.equals(b)
    assert a.fee_busd.between(1.5, 3.5).all() and a.beta_nash.between(0.3, 0.7).all()
    assert a.discount.between(0.06, 0.12).all() and (a.games_lost == 0).mean() > 0.25


def test_cap_floor_clamp_reproduces_mlb_groups():
    tv, sq = team_vector(base(), "CF", 30), team_vector(base(), "SQ", 30)
    raised = np.clip(tv["inc"] - sq["inc"], 0, None)
    cut = np.clip(sq["inc"] - tv["inc"], 0, None)
    assert (raised > 0).sum() == 12 and (cut > 0).sum() == 8
    assert abs(raised.sum() / 636 - 1) < 0.06 and abs(cut.sum() / 528 - 1) < 0.06


def test_carryover_and_escrow_converge_to_50pct():
    p = base()
    pa = paths(p)
    # the final season also carries the end-of-horizon settlement of outstanding carryover true-ups
    late = (pa["years"] >= 2032) & (pa["years"] < pa["years"][-1])
    for k in ("CF_30", "CFE_30"):
        share = pa[k]["P"][late] / pa["R30"][late]
        assert np.allclose(share, 0.5 * p["rev_def_ratio"], atol=1e-3)


def test_30_club_regimes_are_zero_sum():
    pv = pv_table(base())
    for k in ("CAP_30", "CF_30", "CFE_30"):
        assert pv[k]["dP"] + pv[k]["dO"] == pytest.approx(0, abs=1e-6)


def test_nash_split_hand_case():
    r = bg.nash(gP=100, gO=-40, LP=30, LO=10, beta=0.5)
    assert r["joint_surplus"] == 100 and r["nash_dP"] == 20 and r["nash_dO"] == 40
    assert r["side_payment_to_players"] == -80 and not r["self_enforcing"]


def test_rubinstein_symmetric_is_half():
    assert bg.rubinstein(0.08, 0.08) == pytest.approx(0.5, abs=0.01)


def test_gini_known():
    assert gini([1, 1, 1, 1]) == pytest.approx(0) and gini([0, 0, 0, 4]) == pytest.approx(0.75)


def test_offseason_lockout_costs_no_salary():
    for t in lq.TYPES.values():
        r = lq.simulate(t, 0, stipend=False)
        r0 = lq.simulate(t, None, stipend=False)
        assert r["after_tax_pay_lost"] == 0 and r["end_balance_dec2027"] == pytest.approx(r0["end_balance_dec2027"])


def test_federal_tax_monotone_and_bounded():
    xs = [0, 50_000, 780_000, 30_000_000]
    taxes = [lq.federal_tax(x) for x in xs]
    assert taxes == sorted(taxes) and taxes[-1] / xs[-1] < 0.37
