"""Facts registry for the paper: every headline number is read here from outputs/tables (or config), formatted
once, and carries its label and source. paper/paper.template.md refers to facts as {{key}}; src/paper/render.py
substitutes them into paper/paper.md and EXECUTIVE_SUMMARY.md; src/paper/audit.py fails if any number drifts.
"""
from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from src.utils.config import assumptions
from src.utils.io import TABLES


@dataclass
class Fact:
    text: str
    label: str
    source: str


def _t(n):
    return pd.read_csv(TABLES / n)


def pct(x, d=1):
    return f"{x * 100:.{d}f}%"


def pp(x, d=1):
    return f"{x * 100:.{d}f}"


def bn(musd, d=2):
    v = round(musd / 1000, d)
    return f"{'-' if v < 0 else ''}${abs(v):.{d}f}B"


def mn(musd, d=0):
    v = round(musd, d)
    return f"{'-' if v < 0 else ''}${abs(v):,.{d}f}M"


def build() -> dict[str, Fact]:
    F: dict[str, Fact] = {}

    def add(k, text, label="ESTIMATED", source=""):
        F[k] = Fact(text, label, source)

    # ---------------- Monte Carlo headline
    s = _t("p4_mc_summary.csv").set_index("scenario")
    src = "p4_mc_summary.csv"
    for k in s.index:
        r = s.loc[k]
        kk = k.lower()
        add(f"{kk}_both", pct(r.p_both_better_vs_SQ30), source=src)
        add(f"{kk}_both_vs_cap30", pct(r.p_both_better_vs_CAP30), source=src)
        add(f"{kk}_joint", pct(r.p_joint_gain_vs_SQ30_with_transfers, 0), source=src)
        add(f"{kk}_selfenf", pct(r.p_self_enforcing_vs_disagreement), source=src)
        add(f"{kk}_pgain", pct(r.p_players_gain), source=src)
        add(f"{kk}_ogain", pct(r.p_owners_gain), source=src)
        add(f"{kk}_dp50", bn(r.dP_p50), source=src)
        add(f"{kk}_dp05", bn(r.dP_p05), source=src)
        add(f"{kk}_dp95", bn(r.dP_p95), source=src)
        add(f"{kk}_do50", bn(r.dO_p50), source=src)
        add(f"{kk}_do05", bn(r.dO_p05), source=src)
        add(f"{kk}_do95", bn(r.dO_p95), source=src)
        add(f"{kk}_perowner50", mn(r.per_owner_p50), source=src)
        add(f"{kk}_side50", bn(r.side_payment_p50), source=src)
        if k.endswith("_32"):
            add(f"{kk}_wtp05", bn(r.wtp_p05), source=src)
            add(f"{kk}_wtp50", bn(r.wtp_p50), source=src)
            add(f"{kk}_wtp95", bn(r.wtp_p95), source=src)
            add(f"{kk}_ask_rational", pct(r.p_ask_rational, 0), source=src)
            add(f"{kk}_nobuyer", pct(r.p_no_buyer, 1), source=src)
            add(f"{kk}_feepaid50", bn(r.fee_paid_p50), source=src)
            add(f"{kk}_npvask50", bn(r.npv_at_ask_p50), source=src)
            add(f"{kk}_beg50", pct(r.be_g_at_ask_p50), source=src)
    add("n_draws", f"{int(s.n_draws.iloc[0]):,}", "ASSUMED (design)", src)
    add("seed", str(int(s.seed.iloc[0])), "ASSUMED (design)", src)

    # games-lost bands
    g = _t("p4_mc_by_games_lost.csv")
    g = g[g.scenario == "CF_32"].reset_index(drop=True)
    for i, tag in enumerate(["g0", "g30", "g60", "g162"]):
        add(f"cf32_both_{tag}", pct(g.p_both_vs_SQ30[i], 0), source="p4_mc_by_games_lost.csv")
        add(f"cf32_selfenf_{tag}", pct(g.p_self_enforcing[i], 0), source="p4_mc_by_games_lost.csv")
        add(f"Lp_{tag}", bn(g.L_players_p50[i], 1), source="p4_mc_by_games_lost.csv")
        add(f"Lo_{tag}", bn(g.L_owners_p50[i], 1), source="p4_mc_by_games_lost.csv")

    ex = _t("p4_mc_extra.csv").iloc[0]
    src = "p4_mc_extra.csv"
    add("s0_p50", pct(ex.s0_p50), source=src)
    add("s0_p05", pct(ex.s0_p05), source=src)
    add("s0_p95", pct(ex.s0_p95), source=src)
    add("s0_mlbdef_p50", pct(ex.s0_mlb_def_p50), source=src)
    add("p_g_gt_r", pct(ex.p_franchise_g_gt_discount, 0), source=src)
    add("mc_se", f"{ex.mc_se_pp_at_50pct:.2f}", source=src)
    add("p_split_raise", pct(ex.p_50pct_share_above_s0, 0), source=src)
    add("p_split_cut", pct(1 - ex.p_50pct_share_above_s0, 0), source=src)
    add("be_cf_p50", pct(ex.be_CF_share_p50), source=src)
    add("be_cf_p05", pct(ex.be_CF_share_p05), source=src)
    add("be_cf_p95", pct(ex.be_CF_share_p95), source=src)
    add("be_cf_musd_p50", bn(ex.be_CF_musd_p50, 1), source=src)
    add("expgain_cf_p50", mn(ex.exp_gain_owner_CF_p50), source=src)
    add("expgain_cf_pos", pct(ex.p_exp_gain_owner_CF_pos, 0), source=src)
    add("ns_change_cf", f"{ex.ns_change_CF_p50:+.2f}", source=src)
    add("rubinstein_p50", f"{ex.rubinstein_share_p50:.2f}", source=src)

    fw = _t("p4_mc_floor_wins.csv").set_index("beta_dist")
    src = "p4_mc_floor_wins.csv"
    add("floorwins_p50", f"{fw.loc['uniform', 'wins_p50']:.1f}", source=src)
    add("floorwins_p05", f"{fw.loc['uniform', 'wins_p05']:.1f}", source=src)
    add("floorwins_p95", f"{fw.loc['uniform', 'wins_p95']:.1f}", source=src)
    add("floorwins_trilow", f"{fw.loc['tri_low', 'wins_p50']:.1f}", source=src)
    add("floorwins_trihigh", f"{fw.loc['tri_high', 'wins_p50']:.1f}", source=src)

    bc = _t("p4_mc_balance_cost_appendix.csv")
    for _, r in bc.iterrows():
        add(f"bc{int(round(r.loss_first_season * 100))}_{r.scenario.lower()}", pct(r.p_both_better_vs_SQ30),
            "ESTIMATED (appendix; loss ASSUMED)", "p4_mc_balance_cost_appendix.csv")

    # ---------------- base-case PVs
    pv = _t("p4_h4_pv_by_scenario_base.csv").set_index("scenario")
    src = "p4_h4_pv_by_scenario_base.csv"
    for k in pv.index:
        kk = k.lower()
        add(f"b_{kk}_dp", bn(pv.loc[k, "dP"]), source=src)
        add(f"b_{kk}_do", bn(pv.loc[k, "dO"]), source=src)
        add(f"b_{kk}_perowner", mn(pv.loc[k, "per_owner"], 1), source=src)
    cf = pv.loc["CF_32"]
    add("b_fee", bn(cf.fee_pv), source=src)
    add("b_dilution", bn(cf.dilution_pv), source=src)
    add("b_labor_cf", bn(cf.labor_pv), source=src)
    add("b_labor_sq", bn(pv.loc["SQ_32", "labor_pv"]), source=src)
    add("b_keep", pct(cf.dO / cf.fee_pv, 0), source=src)
    add("b_fee_club", bn(cf.fee_per_club_musd), source=src)
    add("b_fee_drop", pct(1 - cf.fee_per_club_musd / 2500, 0), source=src)

    no = _t("p4_new_owner_npv_base.csv")
    src = "p4_new_owner_npv_base.csv"
    for g, gt in ((0.072, "g72"), (0.111, "g111")):
        for k in ("CF_32", "SQ_32"):
            r = no[(no.scenario == k) & (no.appreciation.round(3) == g) & (no.fee_rule == "endogenous")].iloc[0]
            t = f"no_{k[:2].lower()}_{gt}"
            add(f"{t}_wtp", bn(r.buyer_wtp_musd), source=src)
            add(f"{t}_fee", bn(r.fee_paid_musd), source=src)
            add(f"{t}_ocf", bn(r.ocf_pv), source=src)
            add(f"{t}_tv", bn(r.terminal_pv), source=src)
            add(f"{t}_npvask_ex", bn(r.npv_at_ask_ex_terminal), source=src)
            add(f"{t}_npvask", bn(r.npv_at_ask_with_terminal), source=src)
            add(f"{t}_beg", pct(r.breakeven_appreciation_at_ask), source=src)
            add(f"{t}_do", bn(r.dO), source=src)
    fv = _t("p4_mc_fee_variants.csv")
    src = "p4_mc_fee_variants.csv"
    for vk, vt in (("exogenous", "exo"), ("fixed 7.2%", "g72"), ("fixed 11.1%", "g111"), ("BASELINE", "base")):
        for k in ("SQ_32", "CF_32", "CFE_32", "CAP_32"):
            r = fv[fv.variant.str.contains(vk, regex=False) & (fv.scenario == k)].iloc[0]
            add(f"v_{vt}_{k.lower()}_both", pct(r.p_both_better_vs_SQ30), source=src)
            add(f"v_{vt}_{k.lower()}_ogain", pct(r.p_owners_gain), source=src)
            add(f"v_{vt}_{k.lower()}_rational", pct(r.p_ask_rational, 0), source=src)
            add(f"v_{vt}_{k.lower()}_selfenf", pct(r.p_self_enforcing), source=src)
    ps = _t("p4_mc_prior_specs.csv")
    src = "p4_mc_prior_specs.csv"
    tags = {"paper priors": "base", "revenue priors centred on point estimates": "cen", "horizon fixed at 10": "h10",
            "horizon fixed at 20": "h20", "horizon fixed at 30": "h30", "centred revenue priors, horizon 20": "cenh20"}
    for sk, st in tags.items():
        for k in ("SQ_32", "CF_32", "CFE_32", "CF_30"):
            r = ps[ps.spec.str.startswith(sk) & (ps.scenario == k)].iloc[0]
            add(f"ps_{st}_{k.lower()}_both", pct(r.p_both_better_vs_SQ30, 0), source=src)
            add(f"ps_{st}_{k.lower()}_pc", pct(r.p_both_with_participation, 0), source=src)
            add(f"ps_{st}_{k.lower()}_pgain", pct(r.p_players_gain, 0), source=src)
            add(f"ps_{st}_{k.lower()}_ogain", pct(r.p_owners_gain, 0), source=src)
    for k in ("CF_32", "CFE_32"):
        v = ps[ps.scenario == k].p_both_better_vs_SQ30
        add(f"ps_{k.lower()}_min", pct(v.min(), 0), source=src)
        add(f"ps_{k.lower()}_max", pct(v.max(), 0), source=src)
    for k in ("SQ_32", "CF_32", "CFE_32"):
        add(f"{k.lower()}_both_r", pct(s.loc[k, "p_both_better_vs_SQ30"], 0), source="p4_mc_summary.csv")
    wq = _t("p4_mc_wtp_quantiles.csv").set_index("quantile")
    for q in (0.1, 0.25, 0.75, 0.9):
        add(f"wtp_cf_q{int(q * 100)}", bn(wq.loc[q, "CF_32_wtp_musd"]), source="p4_mc_wtp_quantiles.csv")
    fa = _t("p4_franchise_appreciation.csv").set_index("start")
    src = "p4_franchise_appreciation.csv"
    add("fa_12_total", pct(fa.loc[2012, "cagr_league_total"]), source=src)
    add("fa_12_median", pct(fa.loc[2012, "cagr_median_club"]), source=src)
    add("fa_16_total", pct(fa.loc[2016, "cagr_league_total"]), source=src)
    add("fa_19_total", pct(fa.loc[2019, "cagr_league_total"]), source=src)

    be = _t("p4_balance_breakeven_base.csv").set_index("regime")
    src = "p4_balance_breakeven_base.csv"
    add("be_b_sq", pct(be.loc["SQ", "breakeven_share_of_revenue"], 2), source=src)
    add("be_b_cf", pct(be.loc["CF", "breakeven_share_of_revenue"], 2), source=src)
    add("be_b_sq_musd", mn(be.loc["SQ", "breakeven_musd_first_season"]), source=src)
    add("be_b_cf_musd", mn(be.loc["CF", "breakeven_musd_first_season"]), source=src)

    bcb = _t("p4_balance_cost_appendix_base.csv")
    for _, r in bcb.iterrows():
        add(f"bcb{int(round(r.loss_first_season * 100))}_{r.scenario.lower()}_dp", bn(r.dP),
            "ESTIMATED (appendix)", "p4_balance_cost_appendix_base.csv")
        add(f"bcb{int(round(r.loss_first_season * 100))}_{r.scenario.lower()}_do", bn(r.dO),
            "ESTIMATED (appendix)", "p4_balance_cost_appendix_base.csv")

    cu = _t("p4_expansion_catchup.csv")
    src = "p4_expansion_catchup.csv"
    add("cu_n", str(len(cu)), source=src)
    add("cu_med", f"{cu.seasons_to_median.median():.0f}", source=src)
    add("cu_med3", f"{cu.seasons_to_3yr_median.median():.0f}", source=src)
    add("cu_g15", f"{cu.gap_yrs_1_5.mean() * 100:+.1f}", source=src)
    add("cu_g610", f"{cu.gap_yrs_6_10.mean() * 100:+.1f}", source=src)
    add("cu_g1120", f"{cu.gap_yrs_11_20.mean() * 100:+.1f}", source=src)

    # ---------------- distribution
    d = _t("p4_payroll_distribution_base.csv").set_index(["regime", "n_clubs"])
    src = "p4_payroll_distribution_base.csv"
    for r in ("SQ", "CAP", "CF"):
        add(f"tg_{r.lower()}", f"{d.loc[(r, 30), 'team_gini']:.3f}", source=src)
        add(f"pg_{r.lower()}", f"{d.loc[(r, 30), 'player_gini']:.3f}", source=src)
        add(f"tg_{r.lower()}32", f"{d.loc[(r, 32), 'team_gini']:.3f}", source=src)
        add(f"pg_{r.lower()}32", f"{d.loc[(r, 32), 'player_gini']:.3f}", source=src)
    for tier in ("star", "fa_mid", "arb", "pre_arb"):
        a, b = d.loc[("SQ", 30), f"tier_{tier}_musd"], d.loc[("CF", 30), f"tier_{tier}_musd"]
        add(f"tier_{tier}_chg", mn(b - a), source=src)
        add(f"tier_{tier}_pct", f"{(b / a - 1) * 100:+.0f}%", source=src)
    add("cf_raised", f"{int(d.loc[('CF', 30), 'clubs_raised'])}", source=src)
    add("cf_cut", f"{int(d.loc[('CF', 30), 'clubs_cut'])}", source=src)
    add("ns_2026", f"{d.loc[('CF', 30), 'noll_scully_2026']:.2f}", source=src)
    add("ns_cf", f"{d.loc[('CF', 30), 'noll_scully_new']:.2f}", source=src)

    pth = _t("p4_payroll_paths_base.csv").set_index("scenario")
    for k in pth.index:
        add(f"sh32_{k.lower()}", pct(pth.loc[k, "players_share_2032"]), source="p4_payroll_paths_base.csv")

    w = _t("p4_revenue_definition_window.csv")
    ww = w[w.both_better]
    add("rdw_lo", f"{ww.rev_def_ratio.min():.2f}", source="p4_revenue_definition_window.csv")
    add("rdw_hi", f"{ww.rev_def_ratio.max():.2f}", source="p4_revenue_definition_window.csv")
    add("rdw_lo_b", f"${ww.rev_def_ratio.min() * 12.9:.1f}B", source="p4_revenue_definition_window.csv")
    add("rdw_hi_b", f"${ww.rev_def_ratio.max() * 12.9:.1f}B", source="p4_revenue_definition_window.csv")

    t = _t("p4_tornado.csv")
    tm = t[t.outcome == "both_margin"].set_index("parameter")
    src = "p4_tornado.csv"
    add("tor_fee_lo", bn(tm.loc["fee_busd", "at_low"]), source=src)
    add("tor_fee_hi", bn(tm.loc["fee_busd", "at_high"]), source=src)
    add("tor_rd_lo", bn(tm.loc["rev_def_ratio", "at_low"]), source=src)
    add("tor_rd_hi", bn(tm.loc["rev_def_ratio", "at_high"]), source=src)
    add("tor_rev_hi", bn(tm.loc["revenue_2026_busd", "at_high"]), source=src)
    add("tor_g162", bn(tm.loc["games_lost", "at_high"]), source=src)
    tp = t[t.outcome == "players_nash"].set_index("parameter")
    add("tor_beta_lo", bn(tp.loc["beta_nash", "at_low"]), source=src)
    add("tor_beta_hi", bn(tp.loc["beta_nash", "at_high"]), source=src)
    add("tor_nash_base", bn(tp.base.iloc[0]), source=src)
    to = t[t.outcome == "owner_package"].set_index("parameter")
    add("tor_own_rd_lo", mn(to.loc["rev_def_ratio", "at_low"]), source=src)
    add("tor_own_rd_hi", mn(to.loc["rev_def_ratio", "at_high"]), source=src)
    add("tor_hor_hi", bn(tm.loc["horizon", "at_high"]), source=src)
    add("tor_hor_lo", bn(tm.loc["horizon", "at_low"]), source=src)
    add("tor_own_hor_hi", mn(to.loc["horizon", "at_high"]), source=src)
    from src.models.payroll_sim import paths as _paths
    from src.sim.params import base as _base
    add("s0_base", pct(_paths(_base())["s0"]), source="p4_payroll_paths_base.csv")
    rc = _t("p4_rank_correlation.csv")
    rcb = rc[rc.outcome == "CF_32_both_margin"].set_index("parameter") if "CF_32_both_margin" in set(rc.outcome) \
        else rc[rc.outcome.str.contains("margin")].set_index("parameter")
    add("rc_rd", f"{rcb.loc['rev_def_ratio', 'spearman']:.2f}", source="p4_rank_correlation.csv")
    rcs = rcb.reindex(rcb.spearman.abs().sort_values(ascending=False).index)
    for i in range(3):
        add(f"rc_top{i + 1}_name", str(rcs.index[i]), label="ESTIMATED", source="p4_rank_correlation.csv")
        add(f"rc_top{i + 1}", f"{rcs.spearman.iloc[i]:.2f}", source="p4_rank_correlation.csv")

    rb = _t("p4_h5_rubinstein.csv")
    add("rub_base", f"{rb[(rb.r_owner == 0.08) & (rb.r_player == 0.15)].player_share.iloc[0]:.2f}",
        source="p4_h5_rubinstein.csv")
    hb = _t("p4_h5_bargaining_base.csv")
    r0 = hb[(hb.games_lost == 0) & (hb.scenario == "CF_32")].iloc[0]
    add("nash_side_b", bn(r0.side_payment_to_players), source="p4_h5_bargaining_base.csv")
    add("nash_dp_b", bn(r0.nash_dP), source="p4_h5_bargaining_base.csv")
    add("nash_side_b_abs", bn(abs(r0.side_payment_to_players)), source="p4_h5_bargaining_base.csv")
    from src.models.payroll_sim import data as _psd
    add("nonplayer_share", pct(_psd()["nonplayer_cost_share"], 0), "ESTIMATED (Forbes 2025 season)",
        "src/models/payroll_sim.py data()")
    add("nash_S_b", bn(r0.joint_surplus), source="p4_h5_bargaining_base.csv")

    ph = _t("p4_phi_sensitivity.csv").set_index("phi")
    add("phi05_sq32_dp", bn(ph.loc[0.5, "SQ_32_dP"]), source="p4_phi_sensitivity.csv")
    add("phi05_sq32_do", bn(ph.loc[0.5, "SQ_32_dO"]), source="p4_phi_sensitivity.csv")

    # ---------------- H1, H3
    ld = _t("p4_h1_labor_demand.csv").iloc[0]
    src = "p4_h1_labor_demand.csv"
    add("h1_optioned", f"{int(ld.forty_man_optioned_mid2026)}", source=src)
    add("h1_active", f"{int(ld.new_active_jobs)}", "SOURCED (2 x 26)", src)
    add("h1_forty", f"{int(ld.new_forty_man_spots)}", "SOURCED (2 x 40)", src)
    add("h1_gain", mn(ld.marginal_gain_active_musd + ld.marginal_gain_forty_musd, 1), source=src)
    fr = _t("p4_h1_frontier.csv")
    add("h1_war_new", f"{fr.war_mean_rank_781_832.mean():.2f}", source="p4_h1_frontier.csv")
    add("h1_war_cur", f"{fr.war_mean_rank_729_780.mean():.2f}", source="p4_h1_frontier.csv")
    add("h1_war0", pct(fr.share_players_war_le_0.mean(), 0), source="p4_h1_frontier.csv")

    lq = _t("p4_h3_liquidity.csv")
    lq = lq[lq.stipend & lq.scenario.str.startswith("games")]
    src = "p4_h3_liquidity.csv"
    for typ, tag in (("forty_man_minor", "minor"), ("rookie_min_nyc", "rookie"), ("arb_mid_market", "arb"),
                     ("star_30m", "star")):
        v = lq[lq.player_type == typ].stipend_replacement_rate
        add(f"h3_{tag}_lo", f"{v.min():.2f}", source=src)
        add(f"h3_{tag}_hi", f"{v.max():.2f}", source=src)
    add("h3_paylost30", f"{lq[lq.scenario == 'games_30'].pay_lost_pct.iloc[0]:.1f}%", source=src)

    # ---------------- validation (M2)
    bg = _t("m2_basis_gap_vs_ap.csv").set_index("season")
    src = "m2_basis_gap_vs_ap.csv"
    add("m2_ratio_lo", f"{bg.ratio_league.min():.2f}", source=src)
    add("m2_ratio_hi", f"{bg.ratio_league.max():.2f}", source=src)
    add("m2_corr_lo", f"{bg["corr"].min():.2f}", source=src)
    add("m2_corr_hi", f"{bg["corr"].max():.2f}", source=src)
    mg = _t("m2_vs_mlb_2026_groups.csv").set_index("group")
    src = "m2_vs_mlb_2026_groups.csv"
    add("m2_floor_gap", mn(mg.loc["floor", "m2_gap_to_level_musd"]), source=src)
    add("m2_cap_gap", mn(mg.loc["cap", "m2_gap_to_level_musd"]), source=src)

    # ---------------- Phase 3
    pw = _t("p3c_payroll_wins.csv").set_index("spec")
    src = "p3c_payroll_wins.csv"
    add("p3_main_wins", f"{pw.loc['M2_teamFE', 'wins_per_10pct_payroll']:.1f}", source=src)
    add("p3_lag_wins", f"{pw.loc['M3_lag', 'wins_per_10pct_payroll']:.2f}", source=src)
    add("p3_lag_p", f"{pw.loc['M3_lag', 'p_wcr']:.2f}", source=src)
    add("p3_cbt_wins", f"{pw.loc['R5_2017_26_CBT', 'wins_per_10pct_payroll']:.1f}", source=src)
    add("p3_cbt_coef", f"{pw.loc['R5_2017_26_CBT', 'coef']:.3f}", source=src)
    lagcbt = [k for k in pw.index if k.startswith("R7")]
    if lagcbt:
        add("p3_cbtlag_coef", f"{pw.loc[lagcbt[0], 'coef']:.3f}", source=src)
        add("p3_cbtlag_p", f"{pw.loc[lagcbt[0], 'p_wcr']:.2f}", source=src)
        add("p3_cbtlag_wins", f"{pw.loc[lagcbt[0], 'wins_per_10pct_payroll']:.2f}", source=src)
    add("p3_n", f"{int(pw.loc['M2_teamFE', 'n'])}", source=src)
    add("p3_m4_wins", f"{pw.loc['M4_cur+lag', 'wins_per_10pct_payroll']:.1f}", source=src)
    add("p3_m7_wins", f"{pw.loc['M7_dynamic', 'wins_per_10pct_payroll']:.2f}", source=src)
    add("p3_m7_p", f"{pw.loc['M7_dynamic', 'p_wcr']:.3f}", source=src)

    es = _t("p3b_nhl_cap_event_study.csv")
    src = "p3b_nhl_cap_event_study.csv"
    e16 = es[es.post == "2006-2016"]
    add("nhl_eff_lo", f"{e16.effect.min():.2f}", source=src)
    add("nhl_eff_hi", f"{e16.effect.max():.2f}", source=src)
    mlb = es[(es.comparison == "MLB")].iloc[0]
    add("nhl_pretrend_t", f"{mlb.pre_slope_t:.1f}", source=src)
    add("nhl_placebo_lo", f"{es.p_placebo_time.min():.2f}", source=src)
    add("nhl_placebo_hi", f"{es.p_placebo_time.max():.2f}", source=src)
    add("nhl_trendadj_mlb", f"{mlb.effect_trend_adj:+.2f}", source=src)
    for lg in ("NBA", "NFL"):
        rr = es[(es.treated == "NHL") & (es.comparison == lg)].iloc[0]
        add(f"nhl_pretrend_t_{lg.lower()}", f"{rr.pre_slope_t:.1f}", source=src)
        add(f"nhl_trendadj_{lg.lower()}", f"{rr.effect_trend_adj:+.2f}", source=src)

    bs = _t("p3a_balance_summary.csv").set_index(["league", "era"])
    src = "p3a_balance_summary.csv"
    add("ns_mlb_0616", f"{bs.loc[('MLB', '2006-2016'), 'noll_scully_mean']:.2f}", source=src)
    add("ns_mlb_1726", f"{bs.loc[('MLB', '2017-2026'), 'noll_scully_mean']:.2f}", source=src)
    add("ns_nhl_9104", f"{bs.loc[('NHL', '1991-2004'), 'noll_scully_mean']:.2f}", source=src)
    add("ns_nhl_0616", f"{bs.loc[('NHL', '2006-2016'), 'noll_scully_mean']:.2f}", source=src)
    add("ns_nhl_1726", f"{bs.loc[('NHL', '2017-2026'), 'noll_scully_mean']:.2f}", source=src)

    xp = _t("p3d_expansion_pooled.csv")
    r = xp[(xp.variant == "all_seasons") & (xp.outcome == "noll_scully") & (xp.kind == "raw")].iloc[0]
    add("exp_ns", f"{r.mean_event_effect:+.2f}", source="p3d_expansion_pooled.csv")
    add("exp_ns_n", f"{int(r.n_events)}", source="p3d_expansion_pooled.csv")
    ep = _t("p3d_expansion_pooled.csv")
    rx = ep[(ep.variant == "all_seasons") & (ep.outcome == "noll_scully_ex_new") & (ep.kind == "raw")].iloc[0]
    add("exp_ns_exnew", f"{rx.mean_event_effect:+.2f}", source="p3d_expansion_pooled.csv")
    add("exp_ns_exnew_p", f"{rx.p_two_sided:.2f}", source="p3d_expansion_pooled.csv")
    st = _t("p3e_strike_lost_pay_by_tier.csv")
    add("strike94_share", pct(st[st.season == 1994].mean_share_lost.mean()), source="p3e_strike_lost_pay_by_tier.csv")
    add("strike94_fa", pct(st[(st.season == 1994) & (st.tier == "fa_mid")].share_of_total_lost.iloc[0], 0),
        source="p3e_strike_lost_pay_by_tier.csv")

    # ---------------- config (ASSUMED) and sourced levels
    A = assumptions()
    add("a_fee", f"${A['expansion']['fee_per_team_busd']['value']:.1f}B", "ASSUMED", "config/assumptions.yaml")
    add("a_fee_lo", f"${A['expansion']['fee_per_team_busd']['range'][0]:.1f}B", "ASSUMED", "config/assumptions.yaml")
    add("a_fee_hi", f"${A['expansion']['fee_per_team_busd']['range'][1]:.1f}B", "ASSUMED", "config/assumptions.yaml")
    add("a_disc", pct(A["finance"]["owner_discount_rate"]["value"], 0), "ASSUMED", "config/assumptions.yaml")
    add("a_first", str(A["expansion"]["first_season"]["value"]), "ASSUMED", "config/assumptions.yaml")
    add("a_fg", pct(A["p4"]["franchise_appreciation_nominal"]["value"]), "ESTIMATED", "config/assumptions.yaml")
    add("a_fg_lo", pct(A["p4"]["franchise_appreciation_nominal"]["range"][0], 0), "ASSUMED", "config/assumptions.yaml")
    add("a_fg_hi", pct(A["p4"]["franchise_appreciation_nominal"]["range"][1]), "ESTIMATED", "config/assumptions.yaml")
    return F


if __name__ == "__main__":
    for k, f in build().items():
        print(f"{k:24s} {f.text:>12s}  {f.label:30s} {f.source}")
