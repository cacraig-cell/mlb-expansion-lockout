"""Data checks on built panels. Skipped if the pipeline has not been run (python run_all.py)."""
import pandas as pd
import pytest

from src.utils.io import PROCESSED, TABLES

needs = pytest.mark.skipif(not (PROCESSED / "team_season.csv").exists(), reason="run pipeline first")


@needs
def test_validation_report_has_no_failures():
    from src.clean import validate
    r = pd.DataFrame(validate.checks())
    assert not (r.status == "FAIL").any(), r[r.status == "FAIL"].to_dict("records")


@needs
def test_team_panel_shape_and_labels():
    t = pd.read_csv(PROCESSED / "team_season.csv")
    assert t.season.min() == 1990 and t.season.max() == 2026
    assert (t.groupby("season").size().loc[1998:] == 30).all()
    assert set(t.payroll_label.unique()) <= {"SOURCED", "ESTIMATED"}
    assert t.payroll_coverage.between(0, 1).all()
    # Lahman-era payrolls must be SOURCED; post-2016 without manual data must be ESTIMATED
    assert (t.loc[t.season <= 2016, "payroll_label"] == "SOURCED").all()


@needs
def test_payroll_coverage_table():
    c = pd.read_csv(TABLES / "payroll_coverage.csv")
    assert set(range(1990, 2027)) <= set(c.season)
    assert c.loc[c.season <= 2016, "cov_bref_vs_lahman"].between(0.9, 1.1).all()
