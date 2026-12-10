import pandas as pd
import pytest
import yaml

from src.ingest import payrolls
from src.utils.io import ROOT


@pytest.mark.parametrize("raw,exp", [
    ("NYY", "NYY"), ("New York Yankees", "NYY"), ("Chicago White Sox", "CHW"), ("Boston Red Sox", "BOS"),
    ("CWS", "CHW"), ("Miami Marlins", "FLA"), ("MIA", "FLA"), ("Tampa Bay Rays", "TBD"), ("ATH", "OAK"),
    ("Athletics", "OAK"), ("Washington Nationals", "WSN"), ("Cleveland Indians", "CLE"), ("KC", "KCR"),
    ("Los Angeles Angels", "ANA"), ("Los Angeles Dodgers", "LAD"), ("Toronto Blue Jays", "TOR")])
def test_team_to_franch(raw, exp):
    assert payrolls.team_to_franch(raw) == exp


def test_manual_loader_formats(tmp_path):
    # $-strings with season column
    a = tmp_path / "payrolls_cots.csv"
    pd.DataFrame({"Season": [2025, 2025], "Team": ["New York Yankees", "Tampa Bay Rays"],
                  "Payroll": ["$301,234,567", "$81,000,000"], "CBT Payroll": ["", ""]}).to_csv(a, index=False)
    # $ millions with year in filename, no season column
    b = tmp_path / "payrolls_spotrac_2024.csv"
    pd.DataFrame({"Tm": ["LAD", "MIA"], "total": [310.5, 75.2]}).to_csv(b, index=False)
    d = payrolls.from_manual([a, b]).set_index(["season", "franch"])
    assert d.loc[(2025, "NYY"), "payroll_manual"] == 301234567
    assert d.loc[(2024, "LAD"), "payroll_manual"] == pytest.approx(310.5e6)
    assert d.loc[(2024, "FLA"), "payroll_manual"] == pytest.approx(75.2e6)


def test_manual_loader_empty():
    assert payrolls.from_manual([]).empty


def test_crosswalk_unique_ids():
    fr = yaml.safe_load((ROOT / "config" / "franchises.yaml").read_text())["franchises"]
    ids = [v["statsapi"] for v in fr.values()]
    assert len(fr) == 30 and len(set(ids)) == 30
    brefs = [b for v in fr.values() for b in v["bref"]]
    assert len(brefs) == len(set(brefs))


def test_min_salary_series():
    assert payrolls.min_salary(2026) == 780000
    assert payrolls.min_salary(2022) == 700000
