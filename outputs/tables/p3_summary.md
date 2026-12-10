# Phase 3 summary: historical and econometric evidence

All estimates are **ESTIMATED** from SOURCED inputs: Lahman, B-Ref WAR files, Stats API, Sports-Reference and nflverse. The exception is post-2016 MLB payroll, which is itself ESTIMATED (a B-Ref reconstruction). Rebuild with `python run_all.py --offline --only p3a_balance p3b_nhl_cap p3c_payroll_wins p3d_expansion_dilution p3e_lockout_history`.

**Fragility flags:**
- ⚠ = the sign or significance changes across reasonable specifications.
- ✓ = robust across the variants shown.

## Hypotheses: what supports vs. contradicts

| Finding | Bears on | Direction | Robust? |
|---|---|---|---|
| Expansion lowers competitive balance: Noll-Scully +0.42 over 3 seasons (placebo p<0.001) | balance secondary to H4 | **contradicts** "expansion is costless for the product" | ✓ for all clubs; ⚠ for incumbents only |
| ~2/3 of that drop is the expansion clubs themselves being weak; incumbents only +0.14–0.21 (p 0.06–0.12) | H4 framing | mild: dilution of incumbents is small | ⚠ |
| Player-level spread (SD OPS, P90–P10) barely moves (p 0.11–0.34); ERA spread rises (p≤0.02) | H1 | mixed: hitter talent is not measurably diluted; pitching is | ⚠ hitters / ✓ pitchers |
| Payroll→wins (within-team, 1990–2016): +10% relative payroll ≈ +1.0 win | H2, "Where the thesis breaks" | supports a floor having some on-field bite | ✓ for contemporaneous payroll |
| Lagged payroll alone: 0.27 wins (p=0.14); 2017–26 lagged: ~0. **M2 CBT basis (SOURCED), 2017–26:** contemporaneous +1.5 wins/10% (p=0.001), lagged −0.24 (p=0.63) | H2 | **contradicts** a causal reading: the contemporaneous link is partly reverse causality (in-season buying/selling) | ⚠ |
| Floor illustration (2026): 14 below-floor clubs gain ~4.5 wins each (CI 3.0–6.0) under the main spec; 1.3 (CI −0.5 to 2.9) under the lagged spec | H2 | supports only if the main spec is causal | ⚠ |
| NHL 2005 cap: Noll-Scully −0.19 to −0.31 vs. MLB/NBA/NFL | balance | weakly supports a cap improving balance | ⚠ not robust: pre-trend t=−3.6 vs. MLB; placebo-time p=0.21–0.71; MLB-vs-NFL placebo −0.37; synth gap −0.23 with RMSPE ratio 1.2 |
| MLB balance worsened recently: Noll-Scully 1.67 (2006–16) → 2.05 (2017–26) | motivation | supports the owners' balance argument | ✓ |
| 1994 strike: 29.5% of 1994 pay lost at every tier; dollars are 74% fa_mid, 5% pre-arb | H3 | same *share* for all; the liquidity incidence comes from buffers (P4) | ✓ (pro-rata ESTIMATED) |
| 1994→95 real salary growth −24 log pts vs. adjacent years, all tiers (fa_mid −31) | H3 | stoppage costs persist past lost games; **veterans hit hardest in growth** | ✓ for direction |
| Continuation after a stoppage: −3 to −5 pp (1993 base); 2021 lockout −3 pp, but the 2019 pandemic base is similar | H3 | no distinct lockout effect on careers | ⚠ (2021 vs. 2019 indistinguishable) |

## Tables (each has N, FE, SE type, sample, label columns)
- **3a.** `p3a_balance_by_season.csv`, `p3a_balance_rolling10.csv`, `p3a_balance_summary.csv`.
  - Short seasons (1994–95, 2020, NHL 1995/2013) are excluded from era means.
  - Noll-Scully is G-normalized.
- **3b.** `p3b_nhl_cap_event_study.csv` (gap effects, pre-trend t, trend-adjusted, placebo-time p), `p3b_nhl_placebo_space.csv`, `p3b_nhl_synth*.csv`, `p3b_nhl_gap_series.csv`.
  - The 2005 season was canceled. The 1995 48-game season is excluded.
  - A win-based NHL variant gives the same conclusion.
- **3c.** `p3c_payroll_wins.csv`, with 11 specs:
  - Team + season FE.
  - CR1 clustered by franchise (30 clusters), plus a wild cluster bootstrap (Rademacher, B=999, WCR p, WCU CI).
  - Handling of short and strike seasons:
    - drop 1994–95 (M5)
    - weight by games (M6)
    - drop 2020 (R2)
    - all three leave the coefficient at 0.063 ± 0.001 (1990–2016).
  - `p3c_floor_win_illustration.csv` and `p3c_floor_cap_relative_bounds.csv`:
    - floor = 0.86 × league mean CBT payroll (range 0.81–0.91);
    - cap = 1.23 × league mean.
- **3d.** `p3d_league_season_dispersion.csv`, `p3d_expansion_events.csv` and `p3d_expansion_pooled.csv`.
  - Windows run t−3..t−1 vs. t..t+2. The trend variant uses t−5..t−1.
  - Placebo years have no expansion within ±3 years. There are 62 AL/NL league-seasons, with 5,000 resamples.
  - The "ex_short" variant drops 1972/81/94/95/2020. The conclusions are unchanged.
- **3e.** `p3e_stoppage_continuation_salary.csv` and `p3e_strike_lost_pay_by_tier.csv` are descriptive. They use independent-proportion and Welch SEs.

## Identification caveats (for "Where the Thesis Breaks")
1. **Payroll is endogenous.** There's no defensible instrument: market size is absorbed by team FE, and local media revenue isn't public. Read 3c as associational. The gap between the contemporaneous and lagged results is the honest range.
2. **Only 8 expansion events, each confounded.** Examples are the 1969 mound lowering, the 1973 DH, 1993 Coors Field and the late-1990s offense boom. The 2030 expansion is +6.7% in teams, smaller than any past league-level event except 1998 MLB-wide (+7.1%).
3. **There's one treated league for the cap (the NHL).** It changed several rules at once (shootouts, ties abolished, the loser point), so the cap's effect can't be separated from them.
4. **Tiers use a service-time proxy** (prior MLB seasons), not official service time. "Star" (≥$20M in 2026 USD) is nearly empty before 2000.
5. **B-Ref salary coverage after 2016 is partial.** The 2021→22 pre-arb salary-growth cell has only 8 pairs, so it's uninformative.
