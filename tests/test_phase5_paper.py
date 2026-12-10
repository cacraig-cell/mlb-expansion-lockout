"""Phase 5: terminal value, balance-cost appendix, figures, paper render and number audit."""
import re

import numpy as np
import pytest

from src.utils.io import FIGURES, ROOT, TABLES


def test_terminal_value_wtp_and_breakeven_g(monkeypatch):
    import src.models.owner_npv as on
    monkeypatch.setattr(on, "club_value_2025", lambda: 2000.0)
    p = dict(fee_busd=2.5, franchise_g=0.07, discount=0.08, first_season=2030, fee_lead=2, new_rev_rel_median=0.85)
    yrs = np.arange(2027, 2047)
    tv = on.terminal_value(p, yrs)
    assert tv == pytest.approx(2000 * 0.85 * 1.07 ** (2046 - 2025) / 1.08 ** (2046 - 2026))
    # break-even g makes NPV at the asked fee zero: ocf + TV(g*) = fee discounted to 2026
    ocf, fee_pv1 = -150.0, 2500 * 1.08 ** -(2028 - 2026)
    g = on.breakeven_g(p, yrs, ocf, fee_pv1)
    assert ocf + on.terminal_value(p, yrs, g) == pytest.approx(fee_pv1)


needs_data = pytest.mark.skipif(
    not (ROOT / "data" / "raw" / "payrolls" / "mlb_cbt_payrolls_2017_2026.csv").exists()
    or not (ROOT / "data" / "processed" / "forbes_valuations.csv").exists(),
    reason="third-party data not redistributed: run run_all.py and supply the M2 payroll file (see README)")


@needs_data
def test_balance_cost_zero_and_monotone():
    from src.models.owner_npv import balance_cost_pv
    from src.models.payroll_sim import paths
    from src.sim.params import base
    p = base()
    pa = paths(p)
    assert balance_cost_pv(p, pa, 0.0, 9) == 0
    a, b = balance_cost_pv(p, pa, 0.01, 9), balance_cost_pv(p, pa, 0.02, 9)
    assert 0 < a < b and b == pytest.approx(2 * a)


@needs_data
def test_new_owner_tables_exist():
    import pandas as pd
    t = pd.read_csv(TABLES / "p4_new_owner_npv_base.csv")
    assert {"buyer_wtp_musd", "fee_paid_musd", "npv_at_ask_with_terminal", "breakeven_appreciation_at_ask"} <= set(t.columns)
    endo = t[t.fee_rule == "endogenous"]
    assert (endo.fee_paid_musd <= endo.fee_asked_musd + 1e-9).all()
    assert (endo.fee_paid_musd <= endo.buyer_wtp_musd.clip(lower=0) + 1e-9).all()


@needs_data
def test_figures_and_linkedin_sizes():
    from PIL import Image
    figs = sorted(FIGURES.glob("fig*.png"))
    assert 10 <= len(figs) <= 14
    for f in figs:
        assert (FIGURES / "data" / f"{f.stem}.csv").exists(), f"no data file behind {f.name}"
    li = sorted((ROOT / "outputs" / "linkedin").glob("li*.png"))
    assert len(li) == 6
    for f in li:
        w, h = Image.open(f).size
        assert (w, h) == ((1200, 1200) if "1200x1200" in f.name else (1200, 627))


@needs_data
def test_paper_render_and_lengths():
    from src.paper.render import linkedin_words, render_text
    tpl = (ROOT / "paper" / "paper.template.md").read_text()
    txt = render_text(tpl)
    assert "{{" not in txt
    body = txt.split("# References")[0]
    assert 6000 <= len(re.findall(r"\S+", body)) <= 9000
    for sec in ("Where the Thesis Breaks", "Policy Implications", "Limitations", "Appendix A", "Literature Review"):
        assert sec in txt
    li = render_text((ROOT / "LINKEDIN_POST.template.md").read_text())
    assert 250 <= linkedin_words(li) <= 300


@needs_data
def test_audit_passes_and_catches_untraced_numbers():
    from src.paper.audit import NUM, allowed_values, check
    assert check() == 0
    allowed = allowed_values()
    m = NUM.search("players lost $987.65M in the scenario")
    intpart, dec = m.group(2), m.group(3)
    assert f"{float(intpart + dec):.2f}" not in allowed[2]
