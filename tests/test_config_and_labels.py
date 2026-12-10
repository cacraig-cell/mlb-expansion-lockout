import pandas as pd
import pytest

from src.utils import config, labels


def test_assumptions_have_labels_and_ranges():
    a = config.assumptions()
    def walk(d, path=""):
        for k, v in d.items():
            if isinstance(v, dict) and "value" in v:
                assert "label" in v, f"{path}{k} missing label"
                labels.check_label(v["label"])
                if "range" in v:
                    lo, hi = v["range"]
                    assert lo <= v["value"] <= hi, f"{path}{k} value outside range"
            elif isinstance(v, dict):
                walk(v, f"{path}{k}.")
    walk(a)


def test_sources_have_urls_or_source():
    s = config.sources()
    for k, v in s.items():
        if isinstance(v, dict):
            assert any(x in v for x in ("url", "urls", "source")), k


def test_key_sourced_numbers():
    s = config.sources()
    p = s["mlb_proposal_2026_11_03"]
    assert (p["cap_2028_musd"], p["floor_2028_musd"]) == (258.2, 180.2)
    assert s["cbt"]["thresholds_musd"][2026] == 244
    assert s["minimum_salary_2026"]["value_usd"] == 780000


def test_stipend_schedule_consistent():
    # $15K x 3 (Jan-Mar) + $30K x 6 (Apr-Sep) = $225K
    assert 3 * 15_000 + 6 * 30_000 == config.sources()["mlbpa_stipend"]["max_total_usd"]


def test_label_tagging():
    df = labels.tag(pd.DataFrame({"x": [1]}), "ASSUMED")
    labels.validate_table(df)
    with pytest.raises(ValueError):
        labels.tag(df, "GUESSED")
