"""Checks on AP (M7) and Forbes-via-Wikipedia (M3 partial) extracts. Skipped if not yet built."""
import pandas as pd
import pytest

from src.utils.io import PROCESSED


def _load(name):
    f = PROCESSED / name
    if not f.exists():
        pytest.skip(f"{name} not built (run run_all.py)")
    return pd.read_csv(f)


def test_ap_averages_cover_2017_2026():
    a = _load("ap_league_averages.csv").set_index("season")
    assert set(range(2017, 2027)) <= set(a.index)
    assert a.loc[2026, "ap_opening_day_avg_usd"] == 5335966
    assert a.loc[2020, "notes"].startswith("2020")  # flagged non-comparable


def test_ap_team_tables_complete():
    t = _load("ap_team_payrolls.csv")
    assert t.groupby("season").franch.nunique().eq(30).all()
    assert t[t.season == 2024].payroll_usd.sum() == 5_158_238_370


def test_forbes_values_and_2025_financials_labeled():
    f = _load("forbes_valuations.csv")
    assert f.groupby("season").franch.nunique().eq(30).all()
    other = f[f.season != 2025]
    assert other.forbes_revenue_musd.isna().all() and other.forbes_operating_income_musd.isna().all()
    assert f[f.season == 2025].forbes_revenue_musd.notna().all()
    assert f.label.str.contains("Forbes").all()
    assert (f.forbes_release_year == f.season + 1).all()
