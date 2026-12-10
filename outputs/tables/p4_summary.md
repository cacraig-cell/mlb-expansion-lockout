# Phase 4 summary: economic models and Monte Carlo

> **UPDATE 2026-12-10 (P5 revision): the baseline changed, and the tables below are the original exogenous-$2.5B-fee results.**
> - The expansion fee is now endogenous: min($2.5B, buyer WTP). Base franchise appreciation is 7.2% (2016–25), drawn from 3–11.1%.
> - New baseline (`p4_mc_summary.csv`):

> | Scenario | Both better vs status quo |
> |---|---|
> | CF_32 | **45.5%** (was 61.8%; 49.9% before the carryover settlement fix) |
> | CFE_32 | 38.4% (was 48.5%) |
> | SQ_32 | 99.0% (was 99.9%) |
> | Every 30-club regime | 0% (unchanged) |
>
> - The asked $2.5B is rational for a buyer in 28% of draws under CF_32. Median WTP is $1.64B.
> - Referee round: carryover true-ups are now settled at the horizon. Prior and horizon specifications are in `p4_mc_prior_specs.csv` (CF_32 38–57%).
> - All fee-rule variants are in `p4_mc_fee_variants.csv`. The current numbers are in `paper/paper.md` (Appendix D ledger).

**Settings.**
- 20,000 draws, seed 20261202. PVs are 2026 dollars (nominal), versus the status quo with 30 clubs (SQ_30), over 20 years from 2027.
- Payroll base: M2 CBT payrolls for 2026 (SOURCED).
- Revenue base: $12.9B for 2026 (ESTIMATED). The Forbes 2026 list gives revenue and operating income (via Wikipedia, ESTIMATED).
- Every other input is ASSUMED, with its range in `config/assumptions.yaml`.
- MLB's other offers ($900K/$1M minimum, earlier free agency) are held fixed across scenarios (ASSUMED).
- Rebuild: `python run_all.py --offline --only p4_labor_demand p4_payroll_sim p4_liquidity p4_owner_npv p4_bargaining p4_monte_carlo p4_sensitivity`.

Scenario codes: SQ = status quo (CBT), CAP = cap only, CF = cap + floor with carryover (base case), CFE = cap + floor with escrow. The suffix _30 or _32 is the number of clubs.

## Headline: does any scenario make BOTH owners and players better off?

| Scenario | Both better vs status quo | Both better vs cap-only (30) | Joint gain (side payments allowed) | Players gain | Owners gain |
|---|---|---|---|---|---|
| Cap + floor + 32 (CF_32, base case) | **61.8%** | 52.6% | 100% | 70.1% | 91.8% |
| Cap + floor + 32, escrow (CFE_32) | 48.5% | 51.4% | 100% | 58.1% | 90.5% |
| Status quo + 32 (SQ_32) | **99.9%** | 50.5% | 100% | 100% | 99.9% |
| Cap only + 32 (CAP_32) | 0.1% | 99.8% | 100% | 0.1% | 100% |
| Cap + floor, 30 clubs (CF_30) | **0%** | 0% | 0% (zero-sum) | 44.4% | 55.6% |
| Cap only, 30 clubs (CAP_30) | 0% | n/a | 0% (zero-sum) | 0% | 100% |

## What contradicts the hypotheses (lead with these)
1. **Without expansion, no payroll system makes both sides better off, in any draw.** Cap/floor and cap-only regimes with 30 clubs are pure transfers: players' gain equals owners' loss, to the dollar (invariance; tested).
2. **Expansion, not the cap/floor, creates the surplus.** Expansion alone (SQ_32) leaves both sides better off in 99.9% of draws. Adding the cap and floor (CF_32) *lowers* that to 61.8%. The cap/floor is a distributive overlay on an expansion surplus.
3. **The sign of the cap/floor deal for players depends on how "revenue" is defined.**
   - The status-quo player share is s0 = 49.4% (median; 90% interval 47.4–51.7%).
   - A 50% share of MLB-defined revenue is a *cut* for players in 60% of draws.
   - In the base case, both sides gain only when MLB-defined revenue is 0.93–1.03× the $12.9B estimate ($12.0–13.3B).
   - This is the dominant driver (Spearman 0.48 on the both-better margin) and the largest tornado swing.
4. **Escrow is worse for players than carryover** (48.5% vs. 61.8% both-better). The aggregates are the same in the long run; the difference comes from timing and from the CF clamp interacting with the true-up. Escrow also withholds ~10% of in-season pay (H3).
5. **The floor's on-field effect is modest.** The 12 below-floor clubs gain 1.9 wins/season (90%: 0.9–2.8; triangular sensitivities give medians of 1.4 and 2.3). Noll-Scully moves only −0.02, because several cheap clubs were already good in 2026 (Milwaukee, Tampa Bay). This number is on the CBT basis; P3c's 4.5 wins used salary basis with more dispersion.
6. **Player pay inequality barely moves under a cap and floor.** Team payroll Gini falls from 0.23 to 0.085, but player Gini only from 0.670 to 0.663. Stars lose about 11% and mid-tier free agents gain about 14%. Pre-arbitration pay is set by the CBA and unchanged (H2).

## What supports them
- **H1 (jobs):** 52 active and 80 40-man jobs.
  - The new marginal players are near replacement level (mean bWAR 0.08 vs. 0.15 for today's marginal jobs).
  - Supply isn't binding: 296 optioned 40-man players at mid-2026.
  - Minimum-salary jobs add about $45M a season over AAA pay. The new clubs' full payroll (PV about $2.7–3.5B) is the larger effect.
- **H3 (liquidity):** pay is pro-rata, so the shares lost are identical across tiers (−18.5% of pay per 30 games). Incidence comes from buffers:
  - An offseason-only lockout costs no salary (the Uniform Player's Contract pays in season only; VERIFIED).
  - The stipend replaces 3–6× the lost pay of 40-man minor leaguers and 42–79% for minimum-salary rookies, but under 15% for arbitration players and stars.
  - Only the minimum-salary rookie in New York runs out of cash, and only in the full-season scenario without the stipend.
  - **40-man minor leaguers are liquidity-constrained even without a lockout** (ASSUMED inputs).
- **H4 (owners):**
  - Expansion gain per incumbent owner: median $118M PV under CF ($106M in the base case under SQ), positive in 99.97% of draws.
  - Base-case components: fee +$4.29B, central-revenue dilution −$1.53B, and labor cost −$0.96B under CF (+$0.42B under SQ).
  - **New owners' 20-year NPV:** −$2.34B per club before terminal value; +$1.23B including 2046 resale value at 11.1%/yr appreciation (Forbes 2012–25, ESTIMATED). Break-even appreciation is 8.5% (base). Across the Monte Carlo (appreciation 3–11.9%), it is rational in 28% of draws. Recent (2016–25) appreciation was 7.2%: `p4_new_owner_npv_base.csv`, `p4_franchise_appreciation.csv`.
- **Competitive-balance break-even:** expansion's owner gain is erased only by a permanent revenue loss of 6.8% of league revenue a year (median; 90%: 2.7–14.4%), about $1.0B in the first season.
  - Past expansion clubs took a median 9 seasons to reach a median record (11 on a 3-year rolling basis).
  - Their deficit shrinks from −.10 win% (years 1–5) to −.04 (years 6–10) to −.02 (years 11–20). That makes it a long transitional cost rather than a permanent one.
- **H5 (bargaining):**
  - Every expansion package has a positive joint surplus. With side payments, a ZOPA exists in 100% of draws.
  - Without side payments, CF_32 is self-enforcing against the drawn disagreement in 76.0% of draws, rising from 61% with no games lost to 96% at 61–162 games.
  - The Nash split in CF_32 needs a median transfer of +$0.97B PV to players.
  - Rubinstein check: with owners at 8% and players at 15%, players' equilibrium share is 0.36, not 0.5. Impatience costs players more than β does.
  - Lost-game costs: players lose more per game lost than owners. At the median for 61–162 games, that's $4.2B vs. $2.1B, because owners avoid payroll and some costs.

## Tornado (one at a time; `p4_tornado.csv`, figures `outputs/figures/p4_tornado_*.png`)
- **Both-better margin (CF_32):** revenue definition (non-monotone; negative at both ends), fee ($1.5B → margin ≈ 0), 2026 revenue, new-club revenue, incremental national revenue, horizon, growth, first season, discount rate.
- **Players' Nash gain:** β 0.3–0.7 is the largest swing ($1.9–4.4B), then the fee, then incremental national revenue, then games lost.
- **Per-owner package NPV:** revenue definition (+$255M to −$38M), then 2026 revenue, then the fee.

## Caveats (for "Where the Thesis Breaks")
- s0, and so the sign of every cap/floor transfer, rests on comparing CBT payroll with a press-reported revenue figure. MLB's revenue definition is not public.
- Uncapped regimes assume players' share is preserved on new-club revenue (φ ∈ [0.5, 1]). SQ_32's player gain holds even at φ = 0.5.
- Competitive balance enters only through the break-even calculation, not as a revenue channel. The exception is the illustrative appendix scenario (`p4_mc_balance_cost_appendix.csv`): a 1/2/3% first-season loss fading over 9 seasons gives CF_32 57.6/53.6/49.3% both-better.
- Player balance sheets are ASSUMED, so the H3 numbers are illustrative.
- Federal tax brackets were recalled (2025), not fetched.
