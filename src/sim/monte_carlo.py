"""Phase 4 Monte Carlo: 20,000 draws (config meta.monte_carlo_draws), seed 20261202.

For each draw: payroll/revenue paths for 8 scenarios, PVs vs SQ_30, disagreement losses for the drawn games lost,
Nash/ZOPA tests, per-owner NPV, break-even balance loss, and the floor's on-field effect (P3c beta range).
Floor beta: uniform baseline; triangular (mode at lagged / at FE) as sensitivity re-draws of that one parameter.
Outputs:
  outputs/tables/p4_mc_summary.csv          probabilities + quantiles by scenario (ESTIMATED)
  outputs/tables/p4_mc_by_games_lost.csv    P(both better) by games-lost band
  outputs/tables/p4_mc_floor_wins.csv       floor on-field effect under the three beta distributions
  data/processed/p4_mc_draws.csv.gz         every draw (inputs + outputs); gitignored, rebuilt by run_all.py
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.models.bargaining import evaluate
from src.models.owner_npv import SCEN, breakeven, pv_table, with_balance_cost
from src.sim.params import P4
from src.models.payroll_sim import paths, snapshot
from src.sim.params import draws
from src.utils.io import PROCESSED, TABLES


def run(n: int | None = None, seed: int | None = None, overrides: dict | None = None) -> pd.DataFrame:
    d = draws(n, seed)
    for k, v in (overrides or {}).items():
        d[k] = v
    rows = []
    for rec in d.to_dict("records"):
        out = evaluate(rec)
        pa = paths(rec)
        pv = pv_table(rec, pa)
        be = breakeven(rec, pa, pv)
        for ell in P4["balance_cost_appendix_losses"]:
            for k, (dp, do) in with_balance_cost(rec, pa, pv, ell, P4["balance_cost_appendix_years"]).items():
                out[f"bc{int(ell * 100)}_{k}_both"] = (dp > 0) and (do > 0)
        out.update(be_SQ_share=be["SQ"]["breakeven_share_of_revenue"], be_CF_share=be["CF"]["breakeven_share_of_revenue"],
                   be_CF_musd=be["CF"]["breakeven_musd_first_season"],
                   exp_gain_owner_CF=be["CF"]["expansion_gain_per_owner_musd"],
                   exp_gain_owner_SQ=be["SQ"]["expansion_gain_per_owner_musd"])
        sn = snapshot(rec, "CF", 30, with_tiers=False)
        out.update(floor_wins_below=sn["wins_gained_below_floor_mean"],
                   ns_change_CF=sn["noll_scully_new"] - sn["noll_scully_2026"])
        rows.append(out)
    return pd.concat([d.reset_index(drop=True), pd.DataFrame(rows)], axis=1)


def summarize(m: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for k in SCEN[1:]:
        q = lambda c, x: float(m[f"{k}_{c}"].quantile(x))  # noqa: E731
        rows.append(dict(scenario=k, n_draws=len(m),
                         p_both_better_vs_SQ30=m[f"{k}_both_vs_SQ"].mean(),
                         p_both_better_vs_CAP30=m[f"{k}_both_vs_CAP30"].mean(),
                         p_joint_gain_vs_SQ30_with_transfers=m[f"{k}_transferable_vs_SQ"].mean(),
                         p_self_enforcing_vs_disagreement=m[f"{k}_self_enforcing"].mean(),
                         p_players_gain=(m[f"{k}_dP"] > 0).mean(), p_owners_gain=(m[f"{k}_dO"] > 0).mean(),
                         dP_p05=q("dP", .05), dP_p50=q("dP", .5), dP_p95=q("dP", .95),
                         dO_p05=q("dO", .05), dO_p50=q("dO", .5), dO_p95=q("dO", .95),
                         per_owner_p50=q("per_owner", .5),
                         wtp_p05=q("wtp", .05) if k.endswith("_32") else np.nan,
                         wtp_p50=q("wtp", .5) if k.endswith("_32") else np.nan,
                         wtp_p95=q("wtp", .95) if k.endswith("_32") else np.nan,
                         p_ask_rational=(m[f"{k}_wtp"] >= m.fee_busd * 1000).mean() if k.endswith("_32") else np.nan,
                         p_no_buyer=(m[f"{k}_wtp"] <= 0).mean() if k.endswith("_32") else np.nan,
                         fee_paid_p50=q("fee_paid", .5) if k.endswith("_32") else np.nan,
                         npv_at_ask_p50=q("npv_at_ask", .5) if k.endswith("_32") else np.nan,
                         be_g_at_ask_p50=q("be_g", .5) if k.endswith("_32") else np.nan, side_payment_p50=q("side_payment", .5),
                         units="PV 2026 $M nominal vs SQ_30", seed=20261202, label="ESTIMATED"))
    return pd.DataFrame(rows)


def by_games(m: pd.DataFrame) -> pd.DataFrame:
    bands = pd.cut(m.games_lost, [-0.1, 0.5, 30, 60, 162], labels=["0 (offseason only)", "1-30", "31-60", "61-162"])
    rows = []
    for b, g in m.groupby(bands, observed=True):
        for k in ("CF_32", "SQ_32", "CF_30", "CAP_30"):
            rows.append(dict(games_lost_band=b, scenario=k, n=len(g), p_both_vs_SQ30=g[f"{k}_both_vs_SQ"].mean(),
                             p_self_enforcing=g[f"{k}_self_enforcing"].mean(),
                             L_players_p50=g.L_players.median(), L_owners_p50=g.L_owners.median(), label="ESTIMATED"))
    return pd.DataFrame(rows)


def floor_wins(n: int = 20000) -> pd.DataFrame:
    rows = []
    for dist in ("uniform", "tri_low", "tri_high"):
        d = draws(n, beta_wins_dist=dist)
        w = np.array([snapshot(r, "CF", 30, with_tiers=False)["wins_gained_below_floor_mean"]
                      for r in d[["floor_wins_beta", "new_pay_pctile", "central_share", "new_national_incr",
                                  "new_rev_rel_median", "floor_phase"]].to_dict("records")])
        rows.append(dict(beta_dist=dist, wins_p05=np.quantile(w, .05), wins_p50=np.median(w),
                         wins_p95=np.quantile(w, .95), mean=w.mean(), label="ESTIMATED",
                         note="mean wins/season gained by the 12 clubs below the floor, cap+floor, 30 clubs"))
    return pd.DataFrame(rows)


def _spec_rows(name: str, mm: pd.DataFrame) -> list[dict]:
    rows = []
    for k in ("SQ_32", "CF_32", "CFE_32", "CAP_32", "CF_30"):
        both = mm[f"{k}_both_vs_SQ"]
        if k.endswith("_32"):
            # participation constraint: expansion happens only if a buyer exists (WTP > 0) and incumbents gain;
            # otherwise the league stays at 30 clubs under the same payroll rules (never both-better: identity)
            joined = (mm[f"{k}_wtp"] > 0) & (mm[f"{k}_dO"] > 0)
            both_pc = both & joined
        else:
            both_pc = both
        rows.append(dict(spec=name, scenario=k, n_draws=len(mm), p_both_better_vs_SQ30=both.mean(),
                         p_both_with_participation=both_pc.mean(), p_players_gain=(mm[f"{k}_dP"] > 0).mean(),
                         p_owners_gain=(mm[f"{k}_dO"] > 0).mean(), dP_p50=mm[f"{k}_dP"].median(),
                         dO_p50=mm[f"{k}_dO"].median(), label="ESTIMATED (share of assumed parameter space)"))
    return rows


def prior_specs(m: pd.DataFrame) -> pd.DataFrame:
    """Headline shares under alternative prior boxes / evaluation horizons (referee M1, M3). Same seed; the centred
    specification redraws revenue and the definition ratio symmetrically around the point estimates."""
    n = len(m)
    rng = np.random.default_rng(20261211)
    cen = dict(revenue_2026_busd=rng.uniform(12.5, 13.3, n), rev_def_ratio=rng.uniform(0.95, 1.05, n))
    specs = [("paper priors (baseline)", None),
             ("revenue priors centred on point estimates", cen),
             ("horizon fixed at 10 years", dict(horizon=10.0)),
             ("horizon fixed at 20 years", dict(horizon=20.0)),
             ("horizon fixed at 30 years", dict(horizon=30.0)),
             ("centred revenue priors, horizon 20", {**cen, "horizon": 20.0})]
    rows = []
    for name, ov in specs:
        rows += _spec_rows(name, m if ov is None else run(overrides=ov))
    return pd.DataFrame(rows)


def main(offline: bool = False):
    m = run()
    m.to_csv(PROCESSED / "p4_mc_draws.csv.gz", index=False)
    s = summarize(m)
    s.to_csv(TABLES / "p4_mc_summary.csv", index=False)
    g = by_games(m)
    g.to_csv(TABLES / "p4_mc_by_games_lost.csv", index=False)
    fw = floor_wins()
    fw.to_csv(TABLES / "p4_mc_floor_wins.csv", index=False)
    bc = pd.DataFrame([dict(loss_first_season=ell, phase_out_years=P4["balance_cost_appendix_years"], scenario=k,
                            p_both_better_vs_SQ30=m[f"bc{int(ell * 100)}_{k}_both"].mean(),
                            p_both_better_no_cost=m[f"{k}_both_vs_SQ"].mean(), label="ESTIMATED (appendix)")
                       for ell in [0.0] + P4["balance_cost_appendix_losses"] if ell > 0
                       for k in ("SQ_32", "CAP_32", "CF_32", "CFE_32")])
    bc.to_csv(TABLES / "p4_mc_balance_cost_appendix.csv", index=False)
    print(bc.round(3).to_string(index=False))
    # fee-rule / appreciation variants (same seed; only the named inputs change)
    var = [("endogenous fee, appreciation drawn 3-11.1% (BASELINE)", m)]
    for name, ov in (("exogenous $2.5B fee (previous baseline)", dict(endogenous_fee=0.0)),
                     ("endogenous fee, appreciation fixed 7.2% (2016-25)", dict(franchise_g=0.072)),
                     ("endogenous fee, appreciation fixed 11.1% (2012-25)", dict(franchise_g=0.111))):
        var.append((name, run(overrides=ov)))
    vrows = []
    for name, mm in var:
        for k in ("SQ_32", "CF_32", "CFE_32", "CAP_32"):
            vrows.append(dict(variant=name, scenario=k, p_both_better_vs_SQ30=mm[f"{k}_both_vs_SQ"].mean(),
                              p_players_gain=(mm[f"{k}_dP"] > 0).mean(), p_owners_gain=(mm[f"{k}_dO"] > 0).mean(),
                              p_self_enforcing=mm[f"{k}_self_enforcing"].mean(),
                              dO_p50=mm[f"{k}_dO"].median(), fee_paid_p50=mm[f"{k}_fee_paid"].median(),
                              wtp_p50=mm[f"{k}_wtp"].median(),
                              p_ask_rational=(mm[f"{k}_wtp"] >= mm.fee_busd * 1000).mean(), label="ESTIMATED"))
    pd.DataFrame(vrows).to_csv(TABLES / "p4_mc_fee_variants.csv", index=False)
    prior_specs(m).to_csv(TABLES / "p4_mc_prior_specs.csv", index=False)
    print(pd.DataFrame(vrows).round(3).to_string(index=False))
    wq = np.quantile(m.CF_32_wtp, [0.05, .1, .25, .5, .75, .9, .95])
    pd.DataFrame(dict(quantile=[0.05, .1, .25, .5, .75, .9, .95], CF_32_wtp_musd=wq,
                      SQ_32_wtp_musd=np.quantile(m.SQ_32_wtp, [0.05, .1, .25, .5, .75, .9, .95]),
                      label="ESTIMATED")).to_csv(TABLES / "p4_mc_wtp_quantiles.csv", index=False)
    extra = pd.DataFrame([dict(
        s0_p05=m.s0.quantile(.05), s0_p50=m.s0.median(), s0_p95=m.s0.quantile(.95),
        p_50pct_share_above_s0=(m.rev_def_ratio * 0.5 > m.s0).mean(),
        s0_mlb_def_p50=(m.s0 / m.rev_def_ratio).median(),
        be_CF_share_p05=m.be_CF_share.quantile(.05), be_CF_share_p50=m.be_CF_share.median(),
        be_CF_share_p95=m.be_CF_share.quantile(.95), be_CF_musd_p50=m.be_CF_musd.median(),
        exp_gain_owner_CF_p50=m.exp_gain_owner_CF.median(), p_exp_gain_owner_CF_pos=(m.exp_gain_owner_CF > 0).mean(),
        ns_change_CF_p50=m.ns_change_CF.median(), rubinstein_share_p50=m.rubinstein_player_share.median(),
        p_franchise_g_gt_discount=(m.franchise_g > m.discount).mean(),
        mc_se_pp_at_50pct=100 * np.sqrt(0.25 / len(m)),
        label="ESTIMATED")])
    extra.to_csv(TABLES / "p4_mc_extra.csv", index=False)
    print(s[["scenario", "p_both_better_vs_SQ30", "p_both_better_vs_CAP30", "p_joint_gain_vs_SQ30_with_transfers",
             "p_self_enforcing_vs_disagreement", "p_players_gain", "p_owners_gain", "dP_p50", "dO_p50"]]
          .round(3).to_string(index=False))
    print(g.round(3).to_string(index=False))
    print(fw.round(2).to_string(index=False))
    print(extra.T.round(4).to_string())


if __name__ == "__main__":
    main()
