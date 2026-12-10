"""Checks added in response to the independent referee report (paper/response_to_referee.md)."""
import numpy as np
import pandas as pd

from tests.test_phase5_paper import ROOT, needs_data

TABLES = ROOT / "outputs" / "tables"


@needs_data
def test_carryover_settles_to_target_within_discounting():
    """Carryover pays each season's gap two seasons later and settles the rest at the horizon, so cumulative
    payments equal the cumulative 50% target up to the discounting of the final true-ups (referee M4)."""
    from src.models.payroll_sim import paths
    from src.sim.params import base
    p = base()
    a = paths(p)
    on = a["years"] >= p["regime_start"]
    target = p["share_players"] * p["rev_def_ratio"] * a["R32"][on]
    paid = a["CF_32"]["P"][on]
    assert abs(paid.sum() - target.sum()) / target.sum() < 0.01


@needs_data
def test_thirty_club_regimes_are_exact_transfers():
    """Referee M2: dO = -dP for 30-club regimes holds by construction (revenue fixed across regimes)."""
    from src.models.owner_npv import pv_table
    from src.models.payroll_sim import paths
    from src.sim.params import base
    p = base()
    pv = pv_table(p, paths(p))
    for k in ("CAP_30", "CF_30", "CFE_30"):
        assert abs(pv[k]["dP"] + pv[k]["dO"]) < 1e-6


def test_prior_spec_table_present_and_consistent():
    ps = pd.read_csv(TABLES / "p4_mc_prior_specs.csv")
    assert {"paper priors (baseline)", "horizon fixed at 30 years"} <= set(ps.spec)
    base = ps[ps.spec.str.startswith("paper priors")].set_index("scenario")
    summ = pd.read_csv(TABLES / "p4_mc_summary.csv").set_index("scenario")
    assert np.isclose(base.loc["CF_32", "p_both_better_vs_SQ30"], summ.loc["CF_32", "p_both_better_vs_SQ30"])
    assert (ps.p_both_with_participation <= ps.p_both_better_vs_SQ30 + 1e-12).all()
    assert (ps[ps.scenario == "CF_30"].p_both_better_vs_SQ30 == 0).all()
