"""M2 CBT payroll file: structure, arithmetic, known quirks, and automatic pickup by the payroll pipeline."""
import pandas as pd
import pytest

from src.ingest import cbt_payrolls as m2
from src.ingest.payrolls import from_manual

pytestmark = pytest.mark.skipif(not m2.FILE.exists(), reason="M2 file not present")


@pytest.fixture(scope="module")
def d():
    return m2.load()


@pytest.fixture(scope="module")
def checks(d):
    return {c["check"]: c for c in m2.checks(d)}


@pytest.mark.parametrize("name", ["all_team_codes_mapped", "30_unique_franchises_x_10_seasons",
                                  "oak_ath_single_franchise", "ranks_1_to_30", "payroll_descending_by_rank",
                                  "one_threshold_per_season", "thresholds_match_cba_2022_26",
                                  "payroll_plus_bill_equals_total", "2026_tax_space_equals_threshold_minus_payroll",
                                  "payers_have_tax_status_ex2020"])
def test_hard_checks_pass(checks, name):
    assert checks[name]["status"] == "PASS", checks[name]["detail"]


def test_2020_quirk_flagged_not_fixed(d, checks):
    q = d[(d.season == 2020) & (d.cbt_payroll > d.threshold)]
    assert set(q.team) == {"NYY", "HOU", "CHC"} and (q.status == "Non-Tax").all()
    assert checks["QUIRK_2020_over_threshold_but_non_tax"]["status"] == "FLAG"


def test_sf_2026_components_flagged(d, checks):
    sf = d[(d.season == 2026) & (d.team == "SF")].iloc[0]
    assert sf.injured > 10 * sf.active
    assert checks["QUIRK_2026_SF_active_injured_swapped"]["status"] == "FLAG"


def test_mlb_2026_groups_match(d):
    g = m2.mlb_groups(d).set_index("group")
    assert g.same_clubs.all()
    assert g.gap_ratio.between(0.9, 1.1).all()


def test_pipeline_picks_up_m2_as_cbt_only():
    man = from_manual()
    sel = man[man.manual_file == m2.FILE.name]
    assert len(sel) == 300 and sel.cbt_payroll_manual.notna().all() and sel.payroll_manual.isna().all()
