"""Phase 3 unit tests on synthetic / hand-computable inputs (no network, no data files)."""
import numpy as np
import pandas as pd
import pytest

from src.models.balance import gini, season_measures
from src.models.did_nhl import gap_effect
from src.models.expansion_dilution import window_effect
from src.models.inference import ols_fe, wild_cluster_bootstrap


def _panel(beta, G=30, T=20, seed=1):
    rng = np.random.default_rng(seed)
    rows = []
    for g in range(G):
        a = rng.normal()
        for t in range(T):
            x = rng.normal()
            rows.append(dict(g=g, t=t, x=x, y=a + 0.3 * t + beta * x + rng.normal(scale=1.0)))
    return pd.DataFrame(rows)


def test_ols_fe_recovers_slope():
    fit = ols_fe(_panel(0.5), "y", ["x"], ["g", "t"], cluster="g")
    b = fit["table"].loc["x"]
    assert abs(b.coef - 0.5) < 3 * b.se
    assert fit["n"] == 600 and fit["n_clusters"] == 30


def test_wild_bootstrap_rejects_true_effect_and_accepts_null():
    fit1 = ols_fe(_panel(0.5), "y", ["x"], ["g", "t"], cluster="g")
    r1 = wild_cluster_bootstrap(fit1, "x", "g", B=199, seed=1)
    assert r1["p_wcr"] < 0.05 and r1["ci_lo"] < 0.5 < r1["ci_hi"]
    fit0 = ols_fe(_panel(0.0, seed=2), "y", ["x"], ["g", "t"], cluster="g")
    r0 = wild_cluster_bootstrap(fit0, "x", "g", B=199, seed=1)
    assert r0["p_wcr"] > 0.01


def test_wild_bootstrap_deterministic():
    fit = ols_fe(_panel(0.2), "y", ["x"], ["g", "t"], cluster="g")
    a = wild_cluster_bootstrap(fit, "x", "g", B=99, seed=7)
    b = wild_cluster_bootstrap(fit, "x", "g", B=99, seed=7)
    assert a == b


def test_noll_scully_known_value():
    # 4 teams, 100 games, win% .4,.45,.55,.6 -> sd(pop)=0.0791; ideal 0.05 -> NS = 1.581
    p = pd.DataFrame(dict(league="X", season=2000, team=list("abcd"), G=100, win_pct=[.4, .45, .55, .6]))
    ns = season_measures(p).noll_scully.iloc[0]
    assert ns == pytest.approx(np.std([.4, .45, .55, .6]) / 0.05)


def test_gini_bounds():
    assert gini([1, 1, 1, 1]) == pytest.approx(0)
    assert gini([0, 0, 0, 4]) == pytest.approx(0.75)


def test_gap_effect_step():
    idx = range(1990, 2011)
    w = pd.DataFrame({"T": [1.0 if y < 2000 else 0.5 for y in idx], "C": 1.0}, index=list(idx))
    r = gap_effect(w, "T", "C", (1990, 1999), (2000, 2010), exclude=set())
    assert r["effect"] == pytest.approx(-0.5) and r["effect_trend_adj"] == pytest.approx(-0.5)


def test_window_effect_trend_removes_linear_drift():
    s = pd.Series([0.1 * y for y in range(1950, 1980)], index=range(1950, 1980), dtype=float)
    raw, trend = window_effect(s, 1965)
    assert raw == pytest.approx(0.3) and trend == pytest.approx(0, abs=1e-9)
