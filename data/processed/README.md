# Processed data dictionary
Rebuild everything with `python run_all.py` (or `--offline` to use cached raw data).

**Committed vs. not.** Committed: the team/league aggregates. Not committed (gitignored): player-level files, under Sports-Reference/MLBAM terms.

| File | Grain | Key columns | Provenance |
|---|---|---|---|
| `team_season.csv` | MLB team-season 1990–2026 (1,088 rows) | `season, franch, lg, W, L, win_pct, R, RA, playoff, lg_champ, ws_champ, payroll, payroll_source, payroll_label, payroll_coverage, payroll_rel_unc, payroll_2026usd, rel_payroll, market, market_pop, forbes_*` | Results SOURCED (Lahman ≤2021, Stats API 2022–26). Payroll SOURCED (Lahman ≤2016, manual M2) or ESTIMATED (B-Ref reconstruction). Market SOURCED (Census 2024 / StatCan 2021) |
| `team_payroll.csv` | team-season | `payroll_lahman, payroll_bref, payroll_bref_minimp, n_bref_missing, payroll_manual, cbt_payroll_manual` | See `src/ingest/payrolls.py` |
| `other_leagues_team_season.csv` | NHL/NBA 1991–2026, NFL 1999–2025 | `league, season, team, W, L, G, win_pct, playoff, champion` | SOURCED (Hockey-/Basketball-Reference, nflverse) |
| `statsapi_standings.csv`, `statsapi_postseason.csv` | team-season | W/L/R/RA; postseason flags | SOURCED (MLB Stats API) |
| `market_population.csv` | CBSA/CMA | `market, market_name, pop_2024, pop_year` | SOURCED |
| `cpi_annual.csv` | year | `cpi, to_2026_usd` (2026 = Jan–Oct avg) | SOURCED (BLS CPI-U) |
| *`player_season.csv`* (not committed) | MLB player-season 1990–2026 | `WAR, PA, IPouts, salary, salary_source, service_proxy, tier, salary_2026usd` | WAR/salary SOURCED. `service_proxy`/`tier` ESTIMATED |
| *`aaa_player_season.csv`* (not committed) | AAA player-season 2021–2026 | Hitting and pitching counting stats | SOURCED (Stats API) |
| *`forty_man_snapshots.csv`* (not committed) | player × snapshot (mid-2025, mid-2026, lockout 2026-12-09) | `status` (Active / Reassigned to Minors / IL…) | SOURCED |

**Payroll basis caveat.**
- Lahman and B-Ref salaries are *salary* figures. They are not the CBT/AAV + benefits basis used for MLB's cap/floor.
- For 2026, our reconstruction reaches 72% (floor teams) and 81% (cap teams) of MLB's CBT-basis group totals.
- Phase 4 therefore calibrates to MLB's sourced aggregates.
