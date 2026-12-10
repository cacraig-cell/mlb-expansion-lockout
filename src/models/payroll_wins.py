"""Phase 3c: payroll -> wins in MLB (ASSOCIATIONAL: payroll is endogenous).

y = win% ; x = log(relative payroll) where relative payroll = team payroll / season league mean.
Main sample 1990-2016 (official Lahman payrolls). 2017-2026 (B-Ref reconstruction, ESTIMATED) = robustness.
SEs: CR1 clustered by franchise (30 clusters) + wild cluster bootstrap (WCR p-value, WCU bootstrap-t CI).
No defensible instrument is available (market size is time-invariant -> absorbed by team FE, and plausibly
affects wins through channels other than payroll; local media revenue data are not public). Lagged payroll
reduces, but does not remove, reverse causality (good teams retain/extend stars).
Illustration: implied win change if every team below MLB's proposed floor were raised to it.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import yaml

from src.models.inference import ols_fe, wild_cluster_bootstrap
from src.utils.io import PROCESSED, ROOT, TABLES

B_BOOT = 999
STRIKE_PANDEMIC = [1994, 1995, 2020]


def panel() -> pd.DataFrame:
    t = pd.read_csv(PROCESSED / "team_season.csv").sort_values(["franch", "season"])
    t["lrp"] = np.log(t.rel_payroll)
    t["lrp_lag"] = t.groupby("franch").lrp.shift()
    t["win_lag"] = t.groupby("franch").win_pct.shift()
    t["post2016"] = (t.season >= 2017).astype(int)
    t["lrp_x_post2016"] = t.lrp * t.post2016
    t["w_cov"] = t.payroll_coverage ** 2
    cbt = t.cbt_payroll_manual
    t["lcbt"] = np.log(cbt / cbt.groupby(t.season).transform("mean"))
    t["lcbt_lag"] = t.groupby("franch").lcbt.shift()
    t["G"] = t.W + t.L
    return t


SPECS = [
    # id, sample, x vars, fe, weights, note
    ("M1_pooled", (1990, 2016), ["lrp"], ["season"], None, "between+within; season FE"),
    ("M2_teamFE", (1990, 2016), ["lrp"], ["franch", "season"], None, "MAIN: within-team"),
    ("M3_lag", (1990, 2016), ["lrp_lag"], ["franch", "season"], None, "lagged payroll only"),
    ("M4_cur+lag", (1990, 2016), ["lrp", "lrp_lag"], ["franch", "season"], None, "current + lagged"),
    ("M5_ex_strike", (1990, 2016), ["lrp"], ["franch", "season"], None, "drop 1994-95 (strike)"),
    ("M6_wtG", (1990, 2016), ["lrp"], ["franch", "season"], "G", "weighted by games"),
    ("M7_dynamic", (1990, 2016), ["lrp", "win_lag"], ["franch", "season"], None, "lagged win% (Nickell bias ~1/T)"),
    ("R1_2017_26", (2017, 2026), ["lrp"], ["franch", "season"], None, "B-Ref payroll (ESTIMATED)"),
    ("R2_2017_26_ex2020", (2017, 2026), ["lrp"], ["franch", "season"], None, "drop 2020 (60 games)"),
    ("R3_2017_26_lag", (2017, 2026), ["lrp_lag"], ["franch", "season"], None, "lagged, B-Ref payroll"),
    ("R5_2017_26_CBT", (2017, 2026), ["lcbt"], ["franch", "season"], None, "M2 CBT payroll (SOURCED)"),
    ("R6_2017_26_CBT_ex2020", (2017, 2026), ["lcbt"], ["franch", "season"], None, "M2 CBT, drop 2020"),
    ("R7_2017_26_CBT_lag", (2017, 2026), ["lcbt_lag"], ["franch", "season"], None, "M2 CBT, lagged"),
    ("R4_full_covwt", (1990, 2026), ["lrp", "lrp_x_post2016"], ["franch", "season"], "w_cov",
     "full sample, coverage^2 weights, slope shift post-2016"),
]


def run_specs(t: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for sid, (a, b), x, fe, w, note in SPECS:
        d = t[t.season.between(a, b)]
        if "ex_strike" in sid:
            d = d[~d.season.isin([1994, 1995])]
        if "ex2020" in sid:
            d = d[d.season != 2020]
        fit = ols_fe(d, "win_pct", x, fe, cluster="franch", weights=w)
        key = x[0]
        wcb = wild_cluster_bootstrap(fit, key, "franch", B=B_BOOT)
        rows.append(dict(spec=sid, sample=f"{a}-{b}", note=note, key_var=key, coef=wcb["coef"], se_cr1=wcb["se_cr1"],
                         p_wcr=wcb["p_wcr"], ci95_lo=wcb["ci_lo"], ci95_hi=wcb["ci_hi"],
                         wins_per_10pct_payroll=wcb["coef"] * np.log(1.1) * 162,
                         other_coefs="; ".join(f"{k}={v:.4f} (se {s:.4f})" for k, v, s in
                                               zip(fit["table"].index[1:], fit["table"].coef[1:], fit["table"].se[1:])),
                         n=fit["n"], n_clusters=fit["n_clusters"], fe="+".join(fe), weights=w or "none",
                         se_type=f"CR1 cluster(franch); wild cluster bootstrap Rademacher B={B_BOOT}",
                         r2=fit["r2"], payroll_label="SOURCED" if (b <= 2016 or key.startswith("lcbt")) else "ESTIMATED",
                         interpretation="associational", label="ESTIMATED"))
    return pd.DataFrame(rows)


def floor_bounds() -> dict:
    """Floor/cap relative to 2026 league-mean CBT payroll, derived from MLB's SOURCED aggregates.
    Middle 10 clubs lie between floor and cap -> bounds on the league mean."""
    agg = yaml.safe_load((ROOT / "config" / "published_totals.yaml").read_text())["mlbcom_2026_cbt_aggregates"][
        "end_of_season_2026"]
    lo_total = agg["floor_teams_total_musd"] + agg["cap_teams_total_musd"] + 10 * 180.2
    hi_total = agg["floor_teams_total_musd"] + agg["cap_teams_total_musd"] + 10 * 258.2
    mean_mid = (lo_total + hi_total) / 2 / 30
    return dict(mean_cbt_2026_musd=mean_mid, mean_lo=lo_total / 30, mean_hi=hi_total / 30,
                r_floor=180.2 / mean_mid, r_floor_lo=180.2 / (hi_total / 30), r_floor_hi=180.2 / (lo_total / 30),
                r_cap=258.2 / mean_mid)


def floor_illustration(t: pd.DataFrame, res: pd.DataFrame) -> pd.DataFrame:
    fb = floor_bounds()
    rows = []
    for spec in ("M1_pooled", "M2_teamFE", "M3_lag"):
        beta = res.loc[res.spec == spec, "coef"].iloc[0]
        lo, hi = res.loc[res.spec == spec, ["ci95_lo", "ci95_hi"]].iloc[0]
        for season in (2016, 2026):
            d = t[t.season == season]
            for rf_lab, rf in (("central", fb["r_floor"]), ("low", fb["r_floor_lo"]), ("high", fb["r_floor_hi"])):
                below = d[d.rel_payroll < rf]
                dlog = np.log(rf) - below.lrp
                gain = beta * dlog * 162
                capped = d[d.rel_payroll > fb["r_cap"]]
                loss = beta * (np.log(fb["r_cap"]) - capped.lrp) * 162
                rows.append(dict(spec=spec, season=season, floor_rel=rf, floor_case=rf_lab,
                                 n_teams_below_floor=len(below), mean_win_gain_below_floor=gain.mean(),
                                 max_win_gain=gain.max(), gain_ci_lo=(lo * dlog * 162).mean(),
                                 gain_ci_hi=(hi * dlog * 162).mean(),
                                 n_teams_above_cap=len(capped), mean_win_change_capped=loss.mean(),
                                 payroll_label="SOURCED" if season <= 2016 else "ESTIMATED (B-Ref, under-covers low payrolls)",
                                 note="partial equilibrium; ignores zero-sum talent reallocation & endogeneity",
                                 label="ESTIMATED"))
    out = pd.DataFrame(rows)
    out.attrs["bounds"] = fb
    return out


def main(offline: bool = False):
    t = panel()
    res = run_specs(t)
    res.to_csv(TABLES / "p3c_payroll_wins.csv", index=False)
    fl = floor_illustration(t, res)
    fl.to_csv(TABLES / "p3c_floor_win_illustration.csv", index=False)
    pd.DataFrame([fl.attrs["bounds"]]).to_csv(TABLES / "p3c_floor_cap_relative_bounds.csv", index=False)
    print(res[["spec", "sample", "coef", "se_cr1", "p_wcr", "ci95_lo", "ci95_hi", "wins_per_10pct_payroll", "n"]]
          .round(4).to_string(index=False))
    print(fl[fl.floor_case == "central"][["spec", "season", "n_teams_below_floor", "mean_win_gain_below_floor",
                                          "gain_ci_lo", "gain_ci_hi", "n_teams_above_cap", "mean_win_change_capped"]]
          .round(2).to_string(index=False))
    print(fl.attrs["bounds"])


if __name__ == "__main__":
    main()
