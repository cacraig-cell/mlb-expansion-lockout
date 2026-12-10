"""Reproduce the entire project: `python run_all.py` (add --offline to skip network steps).

Pipeline stages are filled in phase by phase; see PROGRESS.md.
"""
from __future__ import annotations

import argparse
import importlib
import time

# (stage name, module, needs_network_always). Every stage's main(offline=...) uses the on-disk cache,
# so --offline rebuilds everything from data/raw without touching the network.
STAGES = [
    ("access_check", "src.ingest.access_check", True),
    # Phase 2: ingest
    ("lahman", "src.ingest.lahman", False),
    ("cpi", "src.ingest.cpi", False),
    ("bref", "src.ingest.bref", False),
    ("census", "src.ingest.census", False),
    ("statsapi", "src.ingest.statsapi", False),
    ("other_leagues", "src.ingest.other_leagues", False),
    ("ap_salaries", "src.ingest.ap_salaries", False),
    ("forbes_wiki", "src.ingest.forbes_wiki", False),
    # Phase 2: clean + validate (manual M2/M3 CSVs are picked up automatically here)
    ("payrolls", "src.ingest.payrolls", False),
    ("cbt_payrolls", "src.ingest.cbt_payrolls", False),   # M2 (skips if the file is absent)
    ("player_season", "src.clean.player_season", False),
    ("team_season", "src.clean.team_season", False),
    ("validate", "src.clean.validate", False),
    # Phase 3: econometrics (outputs/tables/p3*.csv)
    ("p3a_balance", "src.models.balance", False),
    ("p3b_nhl_cap", "src.models.did_nhl", False),
    ("p3c_payroll_wins", "src.models.payroll_wins", False),
    ("p3d_expansion_dilution", "src.models.expansion_dilution", False),
    ("p3e_lockout_history", "src.models.lockout_history", False),
    # Phase 4: models -> monte carlo -> sensitivity (outputs/tables/p4*.csv, outputs/figures/p4*.png)
    ("p4_labor_demand", "src.models.labor_demand", False),
    ("p4_payroll_sim", "src.models.payroll_sim", False),
    ("p4_liquidity", "src.models.liquidity", False),
    ("p4_owner_npv", "src.models.owner_npv", False),
    ("p4_bargaining", "src.models.bargaining", False),
    ("p4_monte_carlo", "src.sim.monte_carlo", False),
    ("p4_sensitivity", "src.sim.sensitivity", False),
    # Phase 5: figures -> paper build -> number audit (fails the run on any mismatch)
    ("p5_figures", "src.viz.figures", False),
    ("p5_linkedin", "src.viz.linkedin", False),
    ("p5_render", "src.paper.render", False),
    ("p5_audit", "src.paper.audit", False),
]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true", help="skip stages that need network access")
    ap.add_argument("--only", nargs="*", help="run only these stage names")
    args = ap.parse_args()
    for name, mod, needs_net in STAGES:
        if args.only and name not in args.only:
            continue
        if args.offline and needs_net:
            print(f"[skip offline] {name}")
            continue
        t = time.time()
        print(f"[run] {name}")
        m = importlib.import_module(mod)
        m.main() if needs_net else m.main(offline=args.offline)
        print(f"[done] {name} ({time.time() - t:.1f}s)")


if __name__ == "__main__":
    main()
