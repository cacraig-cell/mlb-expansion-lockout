---
title: "Expansion as the Launch Pad: Can a 32-Team MLB With a Salary Cap and Floor Leave Both Owners and Players Better Off?"
subtitle: "Evidence from payroll data, historical stoppages and a 20,000-draw bargaining simulation of the 2026–27 lockout"
author: "Cullen Craig — independent personal research; views are my own and do not represent my employer"
date: "December 2026 — working paper; numbers regenerate with `python run_all.py`"
bibliography: references.bib
link-citations: true
---

**Reading the numbers.** Every number in this paper is one of three kinds. SOURCED means taken from a published primary or third-party record. ESTIMATED means computed by our models from sourced inputs. ASSUMED means a modelling choice, with a range and rationale in `config/assumptions.yaml`. Results in Sections 6–9 are ESTIMATED unless marked otherwise. Appendix A lists every assumption, and Appendix D lists every headline number with its label and source table. A script (`src/paper/audit.py`) fails the build if any number here is not traceable to an output table, the configuration or the fact check. It checks values, not meanings: it cannot tell whether a sentence describes a number correctly, which is why an independent referee report and our response are in `paper/`. Present values (PV) are in 2026 nominal dollars, cover 2027–2046, and are measured against today's system with 30 clubs.

# Abstract

On December 2, 2026, Major League Baseball's owners locked out the players. Their Nov 3 proposal would replace the luxury tax with a salary cap of $258.2M and a floor of $180.2M from 2028 (SOURCED), tied to a 50% player share of revenue. Separately, the league intends to expand from 30 to 32 clubs. We ask whether any package of expansion and payroll rules leaves *both* owners and players better off than the status quo. We combine 2026 luxury-tax payrolls for all 30 clubs, historical evidence on caps, expansions and stoppages, and a {{n_draws}}-draw Monte Carlo of a bargaining model. The expansion fee is set endogenously: the asked {{a_fee}}, capped at what a buyer would rationally pay at recent (2016–25) franchise appreciation. The answer is yes for expansion, and uncertain for MLB's actual package. Because we assume league revenue does not depend on the payroll regime, every 30-club payroll system is a pure transfer by construction. Expansion with no cap leaves both sides better off in {{sq_32_both_r}} of the simulated parameter space. MLB's cap-and-floor design plus expansion does so in {{cf_32_both_r}}, and with escrow instead of carryover in {{cfe_32_both_r}}. These are shares of an assumed parameter space, not forecasts. Across alternative prior and horizon specifications the cap-and-floor figure ranges from {{ps_cf_32_min}} to {{ps_cf_32_max}}. With an exogenous $2.5B fee it would be {{v_exo_cf_32_both}}. The cap is not what creates the gains. Expansion creates the surplus, and the cap and floor mostly decide how it is split. Whether that split helps players depends on an undisclosed number, how MLB defines "revenue". Players' 2026 payroll is already about {{s0_base}} of the $12.9B revenue estimate, so whether a 50/50 split is a raise turns on a few percentage points of definition. Under our revenue priors it is a raise in only {{p_split_raise}} of draws, and in {{ps_cen_cf_32_pgain}} of draws players gain from the package when those priors are centred on the point estimates. Several of our priors were contradicted. Competitive-balance gains from a cap are small and fragile. Evidence that the NHL's 2005 cap improved balance depends on the comparison league and is inconclusive. Lockout losses fall evenly as a share of pay but very unevenly on cash buffers: the union's stipend more than replaces the lost pay of 40-man minor leaguers but covers almost none of veterans'. At recent appreciation rates buyers would pay at most about {{b_fee_club}} per club under the cap and floor, not $2.5B. The asked fee is rational for a buyer in only {{cf_32_ask_rational}} of draws, so owners' side payment, and with it the case for MLB's package, is weaker than the headline fee suggests.

# 1. Introduction

The 2026–27 lockout is the tenth work stoppage in MLB since 1972 and the first since 2021–22 (SOURCED). As usual, the public argument is framed as owners against players, and the proposal on the table is a salary cap and floor that the commissioner says owners require and that the union says it will not accept. This paper asks a narrower and, we think, more useful question: **is there a package that both sides should prefer to the status quo, and what role does the cap play in it?**

We take the package seriously because MLB has paired two separable things. The first is a new payroll system: a hard cap of $258.2M and floor of $180.2M in 2028, measured on the competitive-balance-tax (CBT) basis. It comes with a 50% share of baseball revenue for players, enforced by carrying any shortfall or excess into future cap and floor levels (SOURCED, MLB.com; Section 2). The second is expansion to 32 clubs, which the commissioner hopes to complete before his term ends in January 2029 (SOURCED). Expansion brings two fees that go to incumbent owners, and 52 major-league active-roster jobs and 80 40-man spots for players (SOURCED arithmetic: 2 × 26 and 2 × 40). The 2022–26 Basic Agreement's expansion clause (Art. XV(G)) let owners add two clubs during its term, with only an effects-reopener for the union. That term ended on Dec 1, 2026 (SOURCED). A 2030 expansion will therefore be bargained inside the successor agreement. We call it the **launch pad**: a source of new surplus that can be split to bring a deal within reach.

**Headline.** Expansion, not the cap, is what creates gains for both sides (Figure 1).

- **With 30 clubs, there is nothing to share, by assumption.** We hold league revenue fixed across payroll regimes, so every regime we model (cap only, cap and floor with carryover, cap and floor with escrow) is a zero-sum transfer: each dollar one side gains, the other loses. This restates the assumption; it is not separate evidence. Owners' case for a cap rests on channels it rules out (cost certainty, balance-driven demand), which Section 8 discusses.
- **Expansion alone leaves both sides better off** in {{sq_32_both_r}} of draws. Owners collect fees and new-market revenue. Players gain jobs and, by assumption, keep their share of a larger revenue base, so they gain in every draw; the figure is in effect the share in which owners gain.
- **Adding MLB's cap and floor to expansion lowers that share to {{cf_32_both_r}}** (carryover, MLB's current design) or {{cfe_32_both_r}} (escrow). The figure depends on how the ranges are set: {{ps_cen_cf_32_both}} with revenue priors centred on our point estimates, {{ps_h10_cf_32_both}} with a 10-year horizon and {{ps_h30_cf_32_both}} with a 30-year one (Appendix B). We read it as "well short of reliable", not as a precise probability. With side payments allowed, a deal both sides prefer exists in {{cf_32_joint}} of draws. Without them, the cap-and-floor package is individually rational for both sides against continued disagreement in {{cf_32_selfenf}}.
- **The fee is the weak link.** These figures cap the fee at buyers' willingness to pay. At the 2016–25 appreciation rate ({{fa_16_total}} a year), a buyer would pay at most {{b_fee_club}} per club under cap and floor and {{no_sq_g72_wtp}} with no cap. Both are below the {{a_fee}} asked. With an exogenous {{a_fee}} fee the CF_32 figure would be {{v_exo_cf_32_both}}. At the 2012–25 appreciation rate ({{fa_12_total}}) it is {{v_g111_cf_32_both}}. Our WTP omits returns that real buyers value (consumption value, tax amortisation, real estate, public subsidies), so it understates what observed buyers pay; the exogenous-fee row is the bound on the other side.

The cap and floor are therefore a *distributive overlay* on a surplus that expansion creates. That is Rottenberg's [-@rottenberg1956] invariance principle applied to a bargaining table, and it is the frame for the rest of the paper.

**What contradicted our hypotheses.** We set out five hypotheses (H1–H5, Section 5), and the evidence pushed back on several of them. We report those results first.

1. *Competitive balance.* A floor lifts the 12 clubs below it by about {{floorwins_p50}} wins a season (90% interval {{floorwins_p05}}–{{floorwins_p95}}). League-wide dispersion barely moves (Noll–Scully {{ns_change_cf}}). Within teams, +10% relative payroll is associated with about {{p3_main_wins}} extra win, but none of our payroll-to-wins estimates is causal. Payroll is chosen on expected wins, and the estimate depends on timing: {{p3_lag_wins}} wins per 10% with payroll lagged a year (1990–2016, p = {{p3_lag_p}}), {{p3_m7_wins}} in a dynamic specification (p = {{p3_m7_p}}). We treat the floor's wins effect as an assumption bounded by these estimates.
2. *The NHL cap.* The answer depends on the comparison league. Against MLB, the NHL's relative balance was already trending before 2005 (pre-trend t = {{nhl_pretrend_t}}), and adjusting for the trend reverses the sign. Against the NBA there is no pre-trend (t = {{nhl_pretrend_t_nba}}) and the trend-adjusted change is an improvement ({{nhl_trendadj_nba}}). With only 10–14 placebo years, the permutation test has little power (p = {{nhl_placebo_lo}}–{{nhl_placebo_hi}}). The NHL is inconclusive evidence either way.
3. *Lockout incidence.* Lost games cost every player the same share of pay ({{h3_paylost30}} per 30 games). Who suffers depends instead on cash buffers. Only a minimum-salary rookie in New York runs out of cash, and only in a full lost season without the union stipend.
4. *Stipend coverage.* The stipend ($30K a month, April–September; PARTIAL) replaces {{h3_minor_lo}}–{{h3_minor_hi}} times the after-tax pay a 40-man minor leaguer loses. For a minimum-salary rookie it replaces {{h3_rookie_lo}}–{{h3_rookie_hi}}; for an arbitration-eligible player at most {{h3_arb_hi}}; for a star about {{h3_star_hi}}. It is insurance for the bottom of the roster, not a strike fund for veterans.
5. *Who gains from the cap and floor.* Players' 2026 CBT payroll is already about {{s0_p50}} of estimated revenue. On MLB's definition it may be higher (median {{s0_mlbdef_p50}}). A 50/50 split is therefore a pay cut in {{p_split_cut}} of draws. Whether cap and floor helps players turns on a revenue definition that is not public.
6. *The expansion fee as owners' side payment (H4).* At recent appreciation rates, buyers would not pay the reported $2.5B. Capping the fee at their willingness to pay ({{b_fee_club}} per club in the base case) cuts incumbent owners' gain under cap and floor to {{b_cf_32_do}}. It also lowers the share of draws in which MLB's package helps both sides from {{v_exo_cf_32_both}} (exogenous fee) to {{cf_32_both}}.

The paper proceeds as follows. Section 2 describes the lockout and the proposal, and Section 3 the literature. Section 4 covers the data and Section 5 the methods. Section 6 reports results by hypothesis, and Sections 7–10 discuss them, where they break, what follows for each side, and the limits. Appendices give assumptions, robustness checks, an illustrative competitive-balance cost scenario, and a ledger of every number.

# 2. Background

**The lockout.** Owners voted unanimously to lock out the players at 12:01 a.m. ET on Dec 2, 2026 (SOURCED). The first post-lockout bargaining session was scheduled for Dec 10 (PARTIAL). The commissioner has said owners will not ratify an agreement without a cap and floor. The union's position is that it will not accept any cap (SOURCED).

**The Nov 3 proposal.** MLB's revised offer keeps the current luxury tax and revenue sharing for 2027. From 2028 it sets a cap of $258.2M and a floor of $180.2M on CBT payroll (average annual value plus benefits), with players guaranteed 50% of baseball revenue (SOURCED, MLB.com). The floor phases in at 90% in 2028 (PARTIAL). An earlier version (May/July 2026) proposed $245.3M and $171.2M from 2027. Using end-of-2026 payrolls, MLB says 12 clubs would have to add $636M to reach the floor and 8 would have to cut $528M to get under the cap (SOURCED). The offer also raises the minimum salary to $900K–$1.0M and moves free agency earlier (SOURCED). We hold these non-cap terms fixed across all scenarios (ASSUMED), so every comparison isolates the payroll system and expansion.

**Escrow versus carryover.** Early coverage described an escrow that would withhold part of each paycheck in-season. MLB has reportedly replaced it with carryover (PARTIAL): any aggregate gap between payroll and the 50% share is added to or subtracted from future cap and floor levels, with up to a two-year lag. Because carryover is the reported current design, it is our base case, with escrow as an alternative (ASSUMED). In our implementation each season's gap is paid two years later, and the gaps of the last two seasons are settled at the horizon. The two designs therefore pay players the same nominal amount; carryover pays it later, which lowers players' PV and raises owners'.

**Expansion and Art. XV(G).** The 2022–26 Basic Agreement let clubs add up to two expansion clubs during its term. The union could reopen the agreement "solely" as to the effect on players, and had no veto (SOURCED, Art. XV(G), p. 77). That term has expired. Any 2030 expansion will be priced into the new agreement rather than handled by an effects-only reopener, which makes it available as bargaining currency in a way it was not before. Reported fee estimates range from the commissioner's 2021 "lodestar" of average franchise value, $2.2B, to insider figures of $2.5–3B (SOURCED/PARTIAL). We treat {{a_fee}} per club as the *asked* fee, with a {{a_fee_lo}}–{{a_fee_hi}} range, and first play in {{a_first}} (ASSUMED). The fee actually paid is capped at what a buyer would rationally pay (Section 5).

**The MLBPA stipend.** The MLBPA offers an opt-in stipend of up to $225K in 2027: about $15K a month January–March and $30K a month April–September. Union reserves reportedly fund it through 2028 (PARTIAL). Players are paid only during the season, in semi-monthly installments under the Uniform Player's Contract (SOURCED). An offseason-only lockout therefore withholds no salary at all.

# 3. Literature Review

*Every work cited here was verified to exist (details in `paper/citation_log.md`). Characterizations rest on abstracts and publisher records.*

**Invariance.** Rottenberg [-@rottenberg1956] argued that talent flows to where it is most valuable whoever holds the property right to it. Restrictions like the reserve clause therefore move rents more than players. Fort and Quirk [-@fortquirk1995] formalized this for cross-subsidies in league cartels, singling out salary caps and revenue sharing as exceptions. Vrooman [-@vrooman1995] asked whether institutional features could offset large-market dominance. Invariance is our null hypothesis: under it, payroll rules mainly decide *who captures surplus*.

**Caps and floors.** Késenne [-@kesenne2000] shows that a salary cap can improve both competitive balance and salary distribution, the theoretical core of the owners' case. Dietl, Lang and Rathke [-@dietl2011] give the first theoretical analysis of salary floors. Invariance fails when revenue sharing is combined with a cap or floor, and a floor alone reduces balance and profits. Paired with revenue sharing, though, a floor that binds on small clubs tends to raise balance. MLB's proposal pairs a floor with centralized revenue. Szymanski and Késenne [-@szymanskikesenne2004] show that gate sharing can *reduce* balance under non-cooperative conduct, and Szymanski's survey [-@szymanski2003] treats league design as contest design, with results that hinge on club objectives. Vrooman [-@vrooman2009] argues revenue sharing raises balance with or without a cap.

**Pay and marginal revenue product.** Scully [-@scully1974] estimated that reserve-era players earned a small fraction of their marginal revenue product. Krautmann [-@krautmann1999] argued such estimates overstate underpayment and inferred MRP from free-agent pay instead. Kahn [-@kahn2000] explains why sports labor markets are useful laboratories. For our purposes, the key fact is that pre-arbitration players are paid far below MRP and free agents close to it. A cap compresses the top of the distribution and a floor lifts teams at the bottom, and the net effect by tier is an empirical question.

**Measuring balance.** We use the ratio of actual to idealized standard deviation of win percentage (Noll–Scully), title concentration, and persistence. Humphreys [-@humphreys2002] shows that turnover-based measures explain more of baseball attendance than static ones. Fort and Lee [-@fortlee2007] find few structural breaks in balance across North American leagues; some coincide with expansions.

**Caps in practice.** For the NFL, Larsen, Fenn and Spenner [-@larsen2006] find free agency and the cap promoted balance. The NHL's 2004–05 lockout cancelled a season and ended in a hard cap that Staudohar [-@staudohar2005] judges favored owners. York and Miree [-@yorkmiree2018] report greater NHL balance after 2005 on every measure they examine. Depken and Lureman [-@depken2018] find salaries fell immediately but their trajectory and within-team disparity did not change.

**Stoppages.** The stoppage literature is mostly about demand. Schmidt and Berri [-@schmidtberri2004] and Coates and Harrison [-@coatesharrison2005] study attendance, and Coates and Humphreys [-@coateshumphreys2001] find no measurable harm to host-city economies. Staudohar's case studies [-@staudohar1997; -@staudohar1999] give institutional detail. We found no verified peer-reviewed study of how MLB stoppages affect players by tier. Our liquidity analysis aims at that gap, and we state its novelty cautiously.

**Expansion and talent.** The dilution argument says more teams spread a fixed talent pool more thinly. Gould [-@gould1996] argues that dispersion reflects the depth of the pool. Schmidt and Berri [-@schmidtberri2003] argue the effective lever for balance is a larger labor pool. Quinn and Bursik [-@quinnbursik2007] find that MLB expansion in 1950–2004 reduced balance and slowed incumbents' attendance growth, with no net effect on average attendance.

**Bargaining.** Nash [-@nash1950] gives the axiomatic solution: maximize the product of each side's gain over its disagreement payoff. Rubinstein [-@rubinstein1982] gives the strategic foundation, in which the more patient side gets more. Expansion enters as something that may *enlarge* the surplus, while liquidity shapes patience.

# 4. Data

**Luxury-tax payrolls (M2).** Our payroll base is a 300-row file of CBT payroll, tax threshold, tax status, estimated tax bill and roster components for all 30 clubs, 2017–2026. The source is Spotrac's MLB Luxury Tax tracker (https://www.spotrac.com/mlb/tax/), one table per season; the author exported and transcribed it (SOURCED: Spotrac). Spotrac's data is proprietary, so we publish only derived tables, figures and summary statistics, not the file itself; `DATA_ACCESS.md` explains how to rebuild it. Transcription is a limitation. We mitigate it by validating:

- *Structure and arithmetic.* The file has 30 clubs in each of 10 seasons. Ranks run 1–30 and payroll descends with rank. Thresholds match the CBA. Payroll plus estimated tax equals the stated total, and 2026 tax space equals the threshold minus payroll, both to the dollar.
- *External checks.* Against the AP's published team payroll tables, CBT payroll is {{m2_ratio_lo}}–{{m2_ratio_hi}} times AP salary payroll, with team-level correlations of {{m2_corr_lo}}–{{m2_corr_hi}}. The gap is a known difference of basis: CBT counts average annual value, benefits and bonuses, while the AP counts cash salary.
- *Against MLB's own figures.* The file places exactly the same 12 clubs below the floor and 8 above the cap as MLB does. Our implied gaps are {{m2_floor_gap}} and {{m2_cap_gap}}, against MLB's $636M and $528M.
- *Known quirks, flagged rather than fixed.* In 2020, three clubs (NYY, HOU, CHC) are labelled "Non-Tax" above the threshold, consistent with the prorated pandemic season. In 2026, San Francisco's Active and Injured columns appear swapped, so we do not use SF's components.

Figure 8 shows 2026 payrolls against the proposed 2028 levels.

**Revenue.** League revenue of about $12.9B in 2026 is press-reported and unaudited (ESTIMATED; range $12.1–13.3B). Team revenue and operating income for the 2025 season come from Forbes's 2026 list, via Wikipedia (ESTIMATED; total $12.35B revenue). Franchise values for 2012–2025 come from the same source and set the appreciation rate used for new owners' resale value. **MLB's contractual definition of "baseball revenue" is not public.** We model it as a ratio to the $12.9B figure, 0.90–1.05 (ASSUMED). It turns out to be the most important input in the paper.

**Player and team panels.** Standings, rosters, minor-league levels and WAR come from the Lahman database (1871–2025), the MLB Stats API (2022–26), Baseball-Reference WAR files and Retrosheet. For other leagues we use Hockey-, Basketball- and Pro-Football-Reference and nflverse. Individual salaries come from Lahman to 2016 and a Baseball-Reference reconstruction after that, which under-covers pre-arbitration players. We impute the minimum salary where it is missing and label the result ESTIMATED.

**What we could not get.** Club-level local media revenue, MLB's revenue definition and audited financials are not public. Where the analysis needs them, we use ranges and say so (Section 8).

# 5. Methods

**Hypotheses.**

- H1: expansion raises labor demand by 52 active and 80 40-man jobs, at near-replacement quality.
- H2: a cap and floor compress the payroll distribution.
- H3: lockout costs fall hardest on players with thin buffers, and the stipend offsets this.
- H4: expansion fees can serve as owners' side payment, net of revenue dilution.
- H5: expansion widens the bargaining zone.

**Accounting frame.** All flows run from 2027 to 2046 and are discounted at {{a_disc}} for owners (ASSUMED; 6–12% in sensitivity). League revenue grows at a nominal 3% (ASSUMED; 0–5%). Each scenario produces two numbers relative to the 30-club status quo (SQ_30): the PV change in players' aggregate compensation (dP), and the PV change in incumbent owners' net revenue plus fees (dO). With expansion, dP also subtracts the minor-league pay the 80 new 40-man players would have earned anyway.

**Payroll regimes.**

- *Status quo (SQ).* Payroll keeps its 2026 ratio to revenue, s0 (CBT payroll ÷ revenue). Players keep that same share of new clubs' revenue. The share-preserving parameter φ is 1 in the base case and ranges 0.5–1 (ASSUMED).
- *Cap only (CAP).* Clubs above the cap shed payroll, and a share of it (0–50%) is re-spent by clubs with room.
- *Cap and floor (CF).* Each club's payroll is clamped between the floor and cap, both indexed to revenue. Aggregate payroll is then trued up to 50% of MLB-defined revenue. Under carryover (CF), each season's gap between the target and the clamped payroll is paid (or recovered) two seasons later, which is the same as a lagged cumulative true-up; gaps still outstanding at the horizon are settled then, discounted from their due date. Under escrow (CFE), it is applied in-year.

**Expansion.** New clubs earn 85% of median club revenue (ASSUMED; 60–110%). Central revenue (35% of the total) is split 32 ways, plus 0–6% of incremental national revenue from new markets (ASSUMED). The fee is paid two years before first play. Under the status quo, expansion clubs start at the 25th percentile of payroll.

**New owners.** Each expansion owner pays the fee, earns operating cash flow (revenue minus payroll minus non-player costs, which are {{nonplayer_share}} of revenue on Forbes data), and holds a club whose value appreciates. The club's market value in 2046 is the median 2025 Forbes club value, scaled by the new club's relative revenue and compounded at the franchise appreciation rate (ESTIMATED). It does not depend on the price paid. The buyer's **willingness to pay (WTP)** is the PV, at the {{a_disc}} discount rate, of operating cash flow plus that 2046 value, expressed in fee-year dollars. **The fee paid is the lower of the {{a_fee}} asked and WTP** (zero if WTP ≤ 0; ASSUMED). In the baseline the two clubs are still added when no buyer exists; Appendix B adds a participation constraint (expansion only if WTP > 0 and incumbents gain), which changes the headline by less than one point. Two caveats apply. First, this WTP values a typical existing club below its Forbes value, so it omits returns that buyers evidently pay for. Second, it includes the club's resale value at the horizon, while incumbents' dilution and players' gains are cut off there, so longer horizons favour the buyer side of the ledger (Section 8). Our base appreciation rate is {{a_fg}}, the 2016–2025 growth of total Forbes values. We chose it as the conservative case after seeing the 11.1% results, so we report both throughout. The Monte Carlo draws it from {{a_fg_lo}} (nominal revenue growth with no further rise in valuation multiples) to {{a_fg_hi}} (the 2012–2025 rate), and we report the 2012–25 rate as a named sensitivity. We report the WTP distribution, how often the asked fee is rational, and the headline with and without the fee cap.

**H1: labor demand.** We rank 2022–25 major-league players by WAR and compare the clubs' marginal jobs (ranks 729–780) with the next 52 (ranks 781–832). We count optioned 40-man players and AAA qualifiers as supply. The pay gain is the major-league minimum minus AAA pay (ASSUMED $40K; $30–60K).

**H3: liquidity.** We track the monthly cash flow from October 2026 to December 2027 of four representative players (ASSUMED balance sheets): a 40-man minor leaguer ($65K), a minimum-salary rookie living in New York, a mid-market arbitration player, and a $30M star. The model applies the 2025 federal tax brackets (ASSUMED, recalled rather than fetched), FICA, state and local tax, and a 4–5% agent fee. Scenarios are an offseason-only lockout and 30, 60 or 162 games lost, each with and without the stipend.

**H5: bargaining.** Disagreement losses for 2027 come from the games-lost prior: 35% chance of none, then 25% for 1–30, 20% for 31–60 and 20% for 61–162 (ASSUMED). Players lose pro-rata pay. Owners lose revenue net of payroll and avoidable costs, plus a post-stoppage revenue hit. The generalized Nash solution with players' weight β = 0.5 (0.3–0.7) splits each scenario's joint surplus. A deal is *individually rational* (IR) if both sides prefer it to continued disagreement without side payments. This is not self-enforcement in the game-theoretic sense. The disagreement point assumes the expired agreement's terms resume after a one-season stoppage. Players' PVs use the owners' 8% discount rate; at the 15% rate used in the Rubinstein check, players' back-loaded expansion gains would be worth less relative to 2027 lockout losses. A Rubinstein alternating-offers check (monthly rounds) uses annual discount rates of 8% for owners and 15% for players (ASSUMED; players 8–30%).

**Monte Carlo and sensitivity.** We draw {{n_draws}} parameter vectors (seed {{seed}}), uniform over each range in `config/assumptions.yaml`. The shares we report are fractions of this assumed parameter space, not probabilities of real-world outcomes. Monte Carlo error is about ±{{mc_se}} points (one standard error at 50%), far smaller than the effect of choosing the ranges, so headline shares are rounded to whole percentages. The floor's on-field effect uses a uniform prior over the range from our Phase 3 lagged and fixed-effects estimates, with triangular priors as sensitivity. One-at-a-time tornado charts vary each input across its range, and Spearman rank correlations rank their importance.

**Historical econometrics (Phase 3).** Four strands:

- *Balance.* Noll–Scully, title concentration and persistence for all four leagues.
- *NHL cap.* An event study and difference-in-differences against MLB, the NBA and the NFL, with placebo dates, placebo leagues, a synthetic control and a wild cluster bootstrap.
- *Payroll and wins.* Within-team regressions of win percentage on log relative payroll, 1990–2016, with team and season fixed effects and wild-cluster-bootstrap p-values, plus lagged and CBT-basis variants for 2017–26.
- *Expansion and stoppages.* Event windows around the eight league-level expansion events since 1961 (AL and NL counted separately, so 1969 and 1998 contribute overlapping units), with placebo-in-time permutation; and descriptive comparisons for the 1994–95 and 2021–22 stoppages.

Short seasons (1994–95, 2020) are handled explicitly.

# 6. Results

## 6.1 Headline: who is better off, and how often

Figure 1 is the central result. No 30-club regime leaves both sides better off in any draw. Cap only moves {{b_cap_30_do}} PV from players to owners in the base case. Cap and floor with 30 clubs shifts {{b_cf_30_dp}} the other way, and across draws players gain in only {{cf_30_pgain}}. Both are exact transfers. This follows from holding league revenue fixed across regimes (dO = −dP in every draw); it is an assumption, not a finding.

Expansion changes the picture.

- **Expansion with no cap (SQ_32)** leaves both sides better off in {{sq_32_both}} of draws. The medians are {{sq_32_dp50}} for players and {{sq_32_do50}} for owners. Players gain in every draw by construction, because they keep a share φ ≥ 0.5 of new clubs' revenue, so this is in effect owners' probability of gaining.
- **Cap and floor plus expansion, carryover (CF_32)** does so in {{cf_32_both}}. Players gain in {{cf_32_pgain}} of draws and owners in {{cf_32_ogain}}. The median player gain is {{cf_32_dp50}} (90% interval {{cf_32_dp05}} to {{cf_32_dp95}}), and the median owner gain {{cf_32_do50}}.
- **The escrow variant (CFE_32)** reaches {{cfe_32_both}}.
- **Cap only plus expansion (CAP_32)** almost never helps players ({{cap_32_pgain}}).

Against cap only with 30 clubs (a reference point; MLB's actual proposal is cap and floor), CF_32 leaves both sides better off in {{cf_32_both_vs_cap30}} of draws.

**How much the fee rule matters.** Capping the fee at buyers' willingness to pay is the most consequential modelling choice in this revision. Every row below uses the same draws:

| Fee rule and appreciation | SQ_32 both better | CF_32 both better | CFE_32 both better | CF_32: owners gain |
|---|---|---|---|---|
| Endogenous fee, appreciation 3–11.1% (**baseline**) | {{v_base_sq_32_both}} | {{v_base_cf_32_both}} | {{v_base_cfe_32_both}} | {{v_base_cf_32_ogain}} |
| Endogenous fee, appreciation fixed at 7.2% | {{v_g72_sq_32_both}} | {{v_g72_cf_32_both}} | {{v_g72_cfe_32_both}} | {{v_g72_cf_32_ogain}} |
| Endogenous fee, appreciation fixed at 11.1% | {{v_g111_sq_32_both}} | {{v_g111_cf_32_both}} | {{v_g111_cfe_32_both}} | {{v_g111_cf_32_ogain}} |
| Exogenous $2.5B fee (previous version) | {{v_exo_sq_32_both}} | {{v_exo_cf_32_both}} | {{v_exo_cfe_32_both}} | {{v_exo_cf_32_ogain}} |

The fee cap leaves the no-cap expansion result intact but takes MLB's package from {{v_exo_cf_32_both}} to {{cf_32_both}}. Players' outcomes do not depend on the fee. What changes is owners' gain: owners gain from CF_32 in {{cf_32_ogain}} of draws with the fee cap, against {{v_exo_cf_32_ogain}} without it.

**How much the ranges matter.** The shares above depend on how the parameter ranges are set. Our revenue ranges are not centred on our point estimates (the low end is the 2024 revenue figure), and the 10–30-year horizon is an evaluation choice that we drew as if it were uncertain. Every row below uses the same seed:

| Specification | SQ_32 both better | CF_32 both better | CFE_32 both better | CF_32: players gain | CF_32: owners gain |
|---|---|---|---|---|---|
| Our priors (**baseline**) | {{ps_base_sq_32_both}} | {{ps_base_cf_32_both}} | {{ps_base_cfe_32_both}} | {{ps_base_cf_32_pgain}} | {{ps_base_cf_32_ogain}} |
| Revenue and definition centred on point estimates | {{ps_cen_sq_32_both}} | {{ps_cen_cf_32_both}} | {{ps_cen_cfe_32_both}} | {{ps_cen_cf_32_pgain}} | {{ps_cen_cf_32_ogain}} |
| Horizon fixed at 10 years | {{ps_h10_sq_32_both}} | {{ps_h10_cf_32_both}} | {{ps_h10_cfe_32_both}} | {{ps_h10_cf_32_pgain}} | {{ps_h10_cf_32_ogain}} |
| Horizon fixed at 20 years | {{ps_h20_sq_32_both}} | {{ps_h20_cf_32_both}} | {{ps_h20_cfe_32_both}} | {{ps_h20_cf_32_pgain}} | {{ps_h20_cf_32_ogain}} |
| Horizon fixed at 30 years | {{ps_h30_sq_32_both}} | {{ps_h30_cf_32_both}} | {{ps_h30_cfe_32_both}} | {{ps_h30_cf_32_pgain}} | {{ps_h30_cf_32_ogain}} |
| Centred revenue, horizon 20 | {{ps_cenh20_sq_32_both}} | {{ps_cenh20_cf_32_both}} | {{ps_cenh20_cfe_32_both}} | {{ps_cenh20_cf_32_pgain}} | {{ps_cenh20_cf_32_ogain}} |

Two things are stable across every specification: no 30-club regime helps both sides, and expansion without a cap almost always does. MLB's package ranges from {{ps_cf_32_min}} to {{ps_cf_32_max}}. Centring the revenue priors moves the gains from owners to players without making the package reliably good for both, because the revenue definition decides *who* gains. Longer horizons lower the package's share, because expansion's dilution of incumbents is permanent while the fee is paid once.

![Share of simulated draws in which both players and owners gain relative to the status quo, by scenario. ESTIMATED; {{n_draws}} draws over assumed ranges.](../outputs/figures/fig01_both_better.png)

Games lost do not enter the comparison with the status quo, so the both-better share does not depend on them by construction (Figure 9: {{cf32_both_g0}} with no games lost and {{cf32_both_g162}} with 61–162 lost; the difference is sampling). What lost games change is the alternative each side faces. Continuing the lockout is costly for both: at the median for 61–162 lost games, players lose {{Lp_g162}} and owners {{Lo_g162}}. So the share of draws in which CF_32 is individually rational against disagreement rises from {{cf32_selfenf_g0}} to {{cf32_selfenf_g162}}. A long lockout does not make the deal better. It makes refusing it worse. The games-lost prior is ASSUMED, so these bands are conditional comparisons, not forecasts of how long the lockout will last.

![Cap + floor + expansion by games lost: both better than the status quo versus both better than continued disagreement. ESTIMATED.](../outputs/figures/fig09_games_lost.png)

## 6.2 H1: labor demand

Expansion adds {{h1_active}} active-roster jobs and {{h1_forty}} 40-man spots (SOURCED arithmetic). These are marginal jobs. Across 2022–25, the 52 players just beyond today's marginal major-league jobs averaged {{h1_war_new}} WAR, against {{h1_war_cur}} for the 52 who hold the last jobs now. About {{h1_war0}} of players who appear in a season produce zero or negative WAR. Supply is not binding: {{h1_optioned}} 40-man players were on optional assignment at mid-2026. Moving 52 players from AAA to the major-league minimum is worth about {{h1_gain}} a year, small next to the new clubs' full payrolls. **H1 is supported in sign and quantity, but it is the least important channel in money terms.**

## 6.3 H2: the payroll distribution

Applied to 2026 payrolls, MLB's cap and floor would raise {{cf_raised}} clubs and cut {{cf_cut}}. The team payroll Gini falls from {{tg_sq}} under the status quo to {{tg_cap}} under cap only and {{tg_cf}} under cap and floor (Figure 7). Expansion clubs barely move these figures ({{tg_cf32}} with 32 clubs).

**The cap and floor do much less to the distribution of individual pay.** The player-level Gini moves from {{pg_sq}} to {{pg_cf}}. Stars lose {{tier_star_chg}} ({{tier_star_pct}}). Mid-tier free agents gain {{tier_fa_mid_chg}} ({{tier_fa_mid_pct}}) because floor clubs spend on them. Pre-arbitration pay is set by the CBA and does not change ({{tier_pre_arb_chg}}). **H2 holds for teams but is largely contradicted for players.**

![Gini coefficients of team and player pay by regime, 30 vs 32 clubs. ESTIMATED.](../outputs/figures/fig07_payroll_gini.png)

**The players' share.** The 2026 CBT payroll is {{s0_base}} of the $12.9B estimate in the base case, and {{s0_p50}} at the Monte Carlo median (90%: {{s0_p05}}–{{s0_p95}}), because our revenue range sits mostly below the point estimate. By 2032, cap and floor fixes players' share at {{sh32_cf_32}} of MLB-defined revenue, against {{sh32_sq_30}} under the status quo and {{sh32_cap_30}} under cap only. Whether 50% is a raise depends on what "revenue" means. Measured against MLB's definition, today's payroll is a median {{s0_mlbdef_p50}}, so the 50/50 split is a cut in {{p_split_cut}} of draws (Figure 3). In the base case, both sides gain only if MLB-defined revenue is between {{rdw_lo}} and {{rdw_hi}} times the $12.9B estimate, that is {{rdw_lo_b}}–{{rdw_hi_b}} (Figure 4). Below that window players lose; above it owners do. Across draws, the revenue definition has the largest rank correlation with the both-better margin, the smaller of the two gains (Spearman {{rc_rd}}), followed by franchise appreciation ({{rc_top2}}). The margin is non-monotone in the definition, so rank correlations understate its role (Appendix B).

![Players' current pay as a share of MLB-defined revenue vs the 50/50 line. ESTIMATED.](../outputs/figures/fig03_players_share.png)

![Players' and owners' gains by the revenue definition; the shaded window is where both gain. ESTIMATED.](../outputs/figures/fig04_revenue_definition_window.png)

## 6.4 H3: lockout liquidity

MLB pay is pro-rata, so a 30-game loss costs every player {{h3_paylost30}} of salary, from a minor leaguer to a star. How much that hurts depends on buffers (Figure 6).

- The stipend replaces {{h3_minor_lo}}–{{h3_minor_hi}} times the after-tax pay a 40-man minor leaguer loses (that player is locked out of minor-league pay as well).
- It replaces {{h3_rookie_lo}}–{{h3_rookie_hi}} of a minimum-salary rookie's loss, {{h3_arb_lo}}–{{h3_arb_hi}} of an arbitration player's, and {{h3_star_lo}}–{{h3_star_hi}} of a star's.

In our scenarios, only the New York rookie runs out of cash, in month 12 of a full lost season without the stipend. Two further points.

- **The 40-man minor leaguer is liquidity-constrained even without a lockout** (on ASSUMED balance sheets). The stipend leaves them better off than a normal season.
- Historically, the 1994 strike took the same share of pay from every tier ({{strike94_share}}). In dollars, {{strike94_fa}} of the loss fell on mid-tier free agents.

**H3 is supported in its incidence logic but contradicted in its emphasis**: the stipend protects the most vulnerable players almost completely. Veterans have the most at stake but also the largest buffers.

![Union stipend relative to after-tax pay lost, by player type and games lost. ESTIMATED.](../outputs/figures/fig06_lockout_liquidity.png)

## 6.5 H4: owners' side payment and new owners

In the base case, incumbent owners' gain from CF_32 breaks down as follows (Figure 2):

- {{b_fee}} PV of expansion fees;
- {{b_dilution}} from splitting central revenue 32 ways (net of new-market national revenue);
- {{b_labor_cf}} in extra player pay.

That nets to {{b_cf_32_do}}, or {{b_cf_32_perowner}} per owner. The fee paid is {{b_fee_club}} per club, {{b_fee_drop}} below the asked {{a_fee}}, because it is capped at buyers' willingness to pay. Without the cap and floor, the labor line becomes a gain of {{b_labor_sq}}, so owners do better under SQ_32 ({{b_sq_32_do}}) than under CF_32.

![Incumbent owners' PV gain from cap + floor + expansion: fees, dilution and labor cost. ESTIMATED.](../outputs/figures/fig02_owner_waterfall.png)

**What will a buyer pay?** On operating cash flow alone, almost nothing. Under CF_32, the PV of a new club's operating cash flow is {{no_cf_g72_ocf}} (it is {{no_sq_g72_ocf}} with no cap, because the floor raises new clubs' payrolls). Buyers pay for the asset. At the base appreciation rate ({{a_fg}}), the club's 2046 value is worth {{no_cf_g72_tv}} PV. Both of these are in 2026 dollars; their sum, carried forward to the 2028 fee year, means a buyer would pay at most **{{no_cf_g72_wtp}}** per club under CF_32 and {{no_sq_g72_wtp}} under SQ_32. At the asked {{a_fee}}, the buyer's NPV is {{no_cf_g72_npvask}}. Break-even appreciation is {{no_cf_g72_beg}}, above the {{fa_16_total}} of 2016–25 and below the {{fa_12_total}} of 2012–25. At 11.1% a buyer would pay up to {{no_cf_g111_wtp}}, and the fee cap does not bind (Figure 12).

Across the Monte Carlo, the median WTP under CF_32 is {{cf_32_wtp50}} (90% interval {{cf_32_wtp05}}–{{cf_32_wtp95}}; quartiles {{wtp_cf_q25}} and {{wtp_cf_q75}}). The asked {{a_fee}} is rational in {{cf_32_ask_rational}} of draws ({{sq_32_ask_rational}} with no cap), and in {{cf_32_nobuyer}} no buyer exists at any price. The median fee actually paid is {{cf_32_feepaid50}}. **In this valuation, a $2.5B fee is a bet that franchise values keep outrunning the cost of capital, as they did in 2012–19 but not since.** The caveat runs the other way too: the same rule values today's clubs below their Forbes values, so real buyers evidently count returns it omits. With the fee capped, the base-case incumbent gain under CF_32 falls to {{b_cf_32_do}} ({{b_cf_32_perowner}} per owner), and in the base case owners keep only {{b_keep}} of the fees after dilution and extra pay. Three per-owner figures appear in this paper and measure different things. {{b_cf_32_perowner}} is the base case against SQ_30. {{cf_32_perowner50}} is the Monte Carlo median against SQ_30; it is higher because the distribution is skewed and our revenue priors sit below the point estimate. {{expgain_cf_p50}} is the median gain from expansion alone, holding the cap and floor fixed (CF_32 against CF_30). **H4 survives, but narrowly**: the per-owner expansion gain under cap and floor has a median of {{expgain_cf_p50}} and is positive in {{expgain_cf_pos}} of draws.

![Expansion buyer's willingness to pay by franchise appreciation, against the asked fee. ESTIMATED.](../outputs/figures/fig12_buyer_wtp.png)

## 6.6 H5: the bargaining zone

Every expansion package has positive joint surplus: {{nash_S_b}} PV for CF_32 in the base case. So with transfers, an agreement zone exists in {{cf_32_joint}} of draws. In the base case the Nash split (β = 0.5) gives players {{nash_dp_b}}. That is less than the {{b_cf_32_dp}} the cap and floor deliver directly, so the Nash split would move {{nash_side_b_abs}} back to owners. Across draws the median transfer to players is {{cf_32_side50}}, and its sign depends on the revenue definition. β is the biggest driver of players' Nash gain: from {{tor_beta_lo}} at β = 0.3 to {{tor_beta_hi}} at 0.7. Patience matters as much as formal power. With owners discounting at 8% and players at 15%, the Rubinstein share for players is {{rub_base}}, not 0.5. **H5 is supported within the model: expansion turns a zero-sum fight into a positive-sum one**, although the zero-sum baseline is itself an assumption. Much of the surplus is a rent paid by entrants (buyers and, implicitly, host cities) for access to a closed league, not new value created at the bargaining table. But the zone is wide, so where the deal lands depends on bargaining strength and on the revenue definition.

## 6.7 Competitive balance

Balance is secondary here but central to the owners' public case. Four findings:

- **MLB's balance has worsened recently.** Noll–Scully averaged {{ns_mlb_0616}} in 2006–16 and {{ns_mlb_1726}} in 2017–26.
- **Payroll is associated with wins, but its causal effect is not identified.** Within teams, 1990–2016, +10% relative payroll is associated with about {{p3_main_wins}} extra win (N = {{p3_n}} team-seasons, team and season fixed effects, wild-cluster-bootstrap inference; p < 0.001). On the CBT basis for 2017–26 the figure is {{p3_cbt_wins}}. The estimate is sensitive to timing: {{p3_lag_wins}} with payroll lagged a year (p = {{p3_lag_p}}), {{p3_m4_wins}} for current payroll controlling for the lag, {{p3_m7_wins}} with lagged win% (p = {{p3_m7_p}}), and {{p3_cbtlag_wins}} lagged on the 2017–26 CBT basis (p = {{p3_cbtlag_p}}). Payroll is chosen on expected wins and adjusted in-season, so none of these is causal.
- **The floor's on-field effect is modest.** Treating the range between the lagged and fixed-effects estimates as the prior, it lifts below-floor clubs by {{floorwins_p50}} wins a season ({{floorwins_trilow}}–{{floorwins_trihigh}} under triangular priors). League Noll–Scully moves from {{ns_2026}} to {{ns_cf}}.
- **The NHL evidence is inconclusive.** After 2005, the NHL-minus-comparison Noll–Scully gap changed by {{nhl_eff_lo}} to {{nhl_eff_hi}} points depending on the comparison league (negative means the NHL became relatively more balanced). Against MLB the gap was already trending (t = {{nhl_pretrend_t}}), and adjusting for that trend reverses the sign ({{nhl_trendadj_mlb}}). Against the NBA there is no pre-trend (t = {{nhl_pretrend_t_nba}}), and the trend-adjusted change remains an improvement ({{nhl_trendadj_nba}}; NFL {{nhl_trendadj_nfl}}). With 10–14 placebo years, the permutation test cannot reject much, so "not distinguishable from placebo dates" reflects low power, not evidence of no effect (Figure 10).

![NHL minus comparison-league Noll–Scully, 1991–2026. ESTIMATED.](../outputs/figures/fig10_nhl_cap.png)

**Expansion's own balance cost.** Across eight league-level expansion events, Noll–Scully rose by {{exp_ns}} in the three seasons after expansion (placebo p < 0.001). The units overlap (1969 and 1998 enter for both leagues) and coincide with other changes (the 1969 mound, the 1973 DH, altitude in 1993), so the p-value overstates precision. Excluding the new clubs, the rise is {{exp_ns_exnew}} (p = {{exp_ns_exnew_p}}): most of the measured rise is a composition effect from weak new clubs, not evidence about causes. Past expansion clubs needed a median {{cu_med}} seasons to reach a median record ({{cu_med3}} on a three-year rolling basis). Their average win-percentage gap shrank from {{cu_g15}} points in years 1–5 to {{cu_g610}} in years 6–10 and {{cu_g1120}} in years 11–20 (Figure 11). How costly would that have to be to matter? Under cap and floor, expansion's gain to incumbent owners is erased only by a *permanent* revenue loss from weaker balance of {{be_cf_p50}} of league revenue a year (median; 90%: {{be_cf_p05}}–{{be_cf_p95}}), about {{be_cf_musd_p50}} in the first expansion season. Appendix C shows that a temporary loss of 1–3% fading over nine seasons leaves the no-cap expansion result intact ({{bc3_sq_32}} at 3%) but pushes MLB's package down to {{bc3_cf_32}}.

![Expansion clubs' win% gap to the league median, by years since entry. ESTIMATED.](../outputs/figures/fig11_expansion_catchup.png)

# 7. Discussion

The results fit a simple story. Payroll systems among 30 clubs are fights over a fixed pie. Their effect on who wins on the field is small and statistically fragile, and their effect on who gets paid is large and exact. Expansion is the only lever in the package that enlarges the pie, through fees paid by new owners and revenue from new markets, while also adding jobs. Once it is on the table, the question is no longer whether both sides can gain but how to split a positive surplus. The cap and floor are one way to split it, and not obviously the one that matters most. In the base case the cap and floor *raise* players' PV relative to expansion alone ({{b_cf_32_dp}} against {{b_sq_32_dp}}), because a guaranteed 50% share sits above today's {{s0_base}} (base case). That conclusion flips if MLB's revenue definition is narrower than the press figure.

This reframes each side's position, within the model's assumptions. A cap without expansion, in a model where revenue is fixed, can only move money from players to owners. Owners would answer that the model omits what they want from a cap: cost certainty, competitive balance that supports demand, and the viability of small-market clubs. Our results are consistent with that answer. In the base case owners do better with expansion and *no* cap ({{b_sq_32_do}}) than with MLB's package ({{b_cf_32_do}}), so if owners still insist on the cap, they presumably value something we do not model. For the union, rejecting any cap still leaves the expansion gain available: SQ_32 is better for players than the status quo in {{sq_32_pgain}} of draws, though that follows from our share-preservation assumption. We have not modelled softer variants, such as a floor without a hard cap or a cap with exceptions. They are natural next scenarios.

The most useful practical lesson may be the role of information. Because the revenue definition matters so much, auditing it is not a technicality. It largely determines which side gains. A deal that makes it transparent, for example by tying the cap and floor to audited revenue with a reconciliation mechanism, would let both sides see whether 50% is a raise or a cut.

# 8. Where the Thesis Breaks

We list the conditions under which our headline fails, starting with the most likely.

1. **Revenue definition.** If MLB-defined revenue is below {{rdw_lo_b}} (about 7% below the press figure), cap and floor plus expansion makes players worse off than the status quo in the base case. Above {{rdw_hi_b}}, owners lose. This window is narrow, and the true value is not public.
2. **Fee, appreciation and horizon.** This is where the thesis is weakest, and it is already in the baseline. At post-2016 appreciation ({{fa_16_total}}), buyers would pay about {{b_fee_club}}, not $2.5B. That alone takes MLB's package from {{v_exo_cf_32_both}} to {{cf_32_both}} both-better. At a $1.5B fee, the base-case both-better margin falls to {{tor_fee_lo}}. If franchise appreciation falls toward revenue growth (3%), WTP under cap and floor collapses toward {{wtp_cf_q10}} (10th percentile), and the owners' side of the deal largely disappears. The horizon matters in the same direction. Expansion's dilution of incumbents is permanent but the fee is paid once, and our 20-year window cuts dilution off while the buyer's valuation includes resale value. At a 30-year horizon the base-case owner package under cap and floor turns negative ({{tor_own_hor_hi}} per owner; both-better margin {{tor_hor_hi}}), and the both-better share falls to {{ps_h30_cf_32_both}}.
3. **The ranges themselves.** Our headline shares are fractions of an assumed parameter space. Plausible alternative ranges move MLB's package between {{ps_cf_32_min}} and {{ps_cf_32_max}} (Section 6.1).
4. **Players' share on new revenue.** Without a cap, we assume players keep their share of new clubs' revenue. If they keep only half of it (φ = 0.5), SQ_32 still helps both sides, but players' gain falls from {{b_sq_32_dp}} to {{phi05_sq32_dp}}.
5. **Competitive balance as a revenue channel.** We do not model balance, or any other effect of the payroll regime, as affecting revenue except in Appendix C. This is what makes every 30-club regime zero-sum. If expansion clubs depress league revenue by more than {{be_cf_p50}} a year *permanently*, owners would lose from expansion. History suggests the cost is transitional.
6. **The payroll-to-wins link.** Our floor effects rest on associations. If payroll does not cause wins (the lagged estimates are near zero), the floor buys no balance at all, and it is a pure transfer to players employed by low-payroll clubs.
7. **The NHL analogy.** The evidence that caps improve balance is inconclusive. Owners should not expect better balance alone to raise revenue.
8. **Data transcription and basis.** Our payrolls are the author's transcription of Spotrac's luxury-tax tables, and our revenue from press figures and Forbes (via Wikipedia). The payroll file matches MLB's 12/8 club split, and its implied gaps differ from MLB's by about 4%, which is consistent with a difference in date or basis. Neither source is audited.
9. **Things held fixed.** We hold the minimum salary, free-agency timing and the 154-game proposal fixed. These would change the size of the transfers, though not the zero-sum result for 30-club regimes.

# 9. Policy Implications

We set out the strongest case each side could make from these results, without endorsing either.

**The owners' strongest argument.** Owners can argue that expansion fees are theirs: under the expired agreement they could add clubs without the union's consent, and without a cap they would be committing to share new revenue with players on today's terms. (The union would answer that the fee is paid for access to a league whose value players help create.) Under SQ_32, players gain in {{sq_32_pgain}} of draws without giving anything up. Owners could argue that cost certainty is worth paying for. A cap and floor convert an uncertain payroll into a fixed share of revenue, which protects small-market clubs from bidding wars. The floor itself is a concession to players: it moves money to mid-tier free agents ({{tier_fa_mid_chg}} a year). The recent worsening of balance (Noll–Scully {{ns_mlb_1726}}) gives owners a product argument too, even if the evidence that a cap fixes it is weak. And if MLB's revenue definition is close to the press figure, players gain from the cap-and-floor package anyway.

**The union's strongest argument.** Every 30-club cap regime is a transfer, so a cap is a demand for concessions, not a mutual gain. The surplus comes from expansion, which owners need the union to price in the new agreement now that Art. XV(G) has expired. The 50% guarantee is defined on a revenue measure the union cannot audit, and in {{p_split_cut}} of our draws it is a cut. The cap binds on stars ({{tier_star_chg}}), the tier whose pay it compresses most. The NHL precedent is a lost season and a pay cut, with weak evidence of better balance. And the union's stipend means its most vulnerable members are well protected, so the lockout pressures veterans, who have the largest buffers.

**What follows.** The analysis points to three levers more than to any particular regime: expansion's terms (fee, timing, the players' share of new revenue), the revenue definition and audit, and the stiffness of the cap relative to the floor. On each, our model can show how a proposed term moves the probability that both sides gain. It cannot say which split is fair.

# 10. Limitations

- **Partial equilibrium.** Payrolls are clamped mechanically, and clubs do not re-optimize rosters or tanking incentives.
- **Assumed inputs.** Revenue growth, new-market revenue and the games-lost prior are assumptions. The Monte Carlo spreads them over ranges but does not make them data.
- **Illustrative players.** The liquidity results rest on four representative players with assumed savings and costs, not survey data, and federal tax brackets were recalled rather than fetched.
- **No demand side.** We do not model fan demand responses to a stoppage beyond a 0–5% post-stoppage revenue hit.
- **Weak historical identification.** There are only eight (overlapping) expansion events and one capped league, and both are confounded by contemporaneous rule changes.
- **Players as one agent.** We measure players' aggregate PV. A cap redistributes within the union (stars lose, mid-tier free agents gain), and the union's position depends on how it weighs those tiers.
- **Owners' liquidity.** We model players' cash buffers but not owners' (debt service, regional sports network losses), so only one side's impatience is represented.
- **Third-party data.** Forbes figures are estimates. Our payroll file is a transcription of Spotrac's proprietary tables and cannot be redistributed, so outside replication requires rebuilding it from Spotrac.

# 11. Conclusion

Can expansion plus a cap and floor leave both owners and players better off? Sometimes, and not reliably. With the expansion fee capped at what buyers would rationally pay, it happens in {{cf_32_both_r}} of our simulated parameter space, and in {{ps_cf_32_min}}–{{ps_cf_32_max}} across reasonable alternative ranges and horizons. It happens for a different reason than either side's rhetoric suggests. Expansion creates the gains. The cap and floor mostly divide them, and whether that division favors players depends on a revenue definition only the league knows. In a model where revenue does not depend on the payroll system, a 30-club cap cannot make both sides better off. A 32-club league with no cap almost always does. MLB's own package does so in {{cf_32_both_r}} of our simulations ({{v_exo_cf_32_both}} if buyers really pay $2.5B), and longer lockouts make it more acceptable without making it better. For analysts, the practical takeaway is to watch three numbers rather than the word "cap": the expansion fee, the players' share of expansion revenue, and the audited definition of baseball revenue.

# References

::: {#refs}
:::

# Appendix A. Assumptions

{{APPENDIX_ASSUMPTIONS}}

# Appendix B. Robustness

- **Escrow vs carryover.** Both-better share is {{cfe_32_both}} under escrow vs {{cf_32_both}} under carryover. With outstanding true-ups settled at the horizon, the two pay players the same nominal amount, and carryover pays later. The remaining gap is the time value of the two-year lag, which favours owners, so it is larger when the revenue definition is narrow and the gaps are large. Escrow also withholds pay in-season (H3). The previous version of this paper dropped the last two seasons' true-ups, which overstated the carryover share.
- **Participation constraint.** If expansion happens only when a buyer exists and incumbents gain (otherwise the league stays at 30 clubs), CF_32's both-better share is {{ps_base_cf_32_pc}} (baseline {{ps_base_cf_32_both}}) and SQ_32's is {{ps_base_sq_32_pc}}. Draws with no buyer are almost never both-better anyway.
- **Prior specifications and horizon.** See the table in Section 6.1.
- **Floor-effect prior.** Median wins gained per below-floor club: {{floorwins_p50}} (uniform), {{floorwins_trilow}} (triangular, mode at the lagged estimate), {{floorwins_trihigh}} (mode at the fixed-effects estimate).
- **Share-preservation φ.** At φ = 0.5, SQ_32 gives players {{phi05_sq32_dp}} and owners {{phi05_sq32_do}}.
- **Tornado (Figure 5).** The revenue definition is non-monotone. At both ends of its range the both-better margin is negative ({{tor_rd_lo}} at 0.90 and {{tor_rd_hi}} at 1.05). With the fee now capped at buyers' willingness to pay, the next most important inputs are the horizon, the 2026 revenue level and the discount rate. All three move the buyer's valuation, and with it the fee. They are followed by new-club revenue, growth and incremental national revenue. The asked fee itself matters only when it falls below willingness to pay (at $1.5B the margin is {{tor_fee_lo}}). The horizon effect is partly mechanical. A longer horizon *lowers* WTP when appreciation is below the discount rate, because the resale value is discounted further, and it adds years of permanent dilution for incumbents. At 30 years the both-better margin is {{tor_hor_hi}}, against {{tor_hor_lo}} at 10. In the {{p_g_gt_r}} of draws where appreciation exceeds the discount rate, WTP would grow without bound as the horizon lengthens. A perpetuity valuation with appreciation below the discount rate would avoid this, at the cost of more assumptions. For the owner package per club, the revenue definition swings from {{tor_own_rd_lo}} to {{tor_own_rd_hi}}.
- **Nash base.** Players' Nash gain in the base case is {{tor_nash_base}}. The Rubinstein median is {{rubinstein_p50}}.
- **Games lost.** At 162 games lost, the base-case both-better margin is {{tor_g162}}. Games lost shift the disagreement point, not the comparison with the status quo.

![Tornado: smaller of players' and owners' gain under CF_32, one input at a time. ESTIMATED.](../outputs/figures/fig05_tornado.png)

![End-of-2026 CBT payroll by club vs proposed 2028 cap and floor. SOURCED; source: Spotrac.](../outputs/figures/fig08_cbt_payrolls_2026.png)

# Appendix C. Illustrative Competitive-Balance Cost (not in the baseline)

The baseline does not model a revenue cost of weaker balance; Section 6.7 reports the break-even instead. Here we add one illustrative scenario. League revenue falls by 1%, 2% or 3% in the first expansion season, and the loss fades linearly to zero over nine seasons, the median time past expansion clubs took to reach a median record. Players bear their revenue share of the loss and owners the rest.

| First-season revenue loss | SQ_32 both better | CF_32 both better | CFE_32 both better |
|---|---|---|---|
| none (baseline) | {{sq_32_both}} | {{cf_32_both}} | {{cfe_32_both}} |
| 1% | {{bc1_sq_32}} | {{bc1_cf_32}} | {{bc1_cfe_32}} |
| 2% | {{bc2_sq_32}} | {{bc2_cf_32}} | {{bc2_cfe_32}} |
| 3% | {{bc3_sq_32}} | {{bc3_cf_32}} | {{bc3_cfe_32}} |

In the base case, a 3% first-season loss lowers CF_32's gains to {{bcb3_cf_32_dp}} for players and {{bcb3_cf_32_do}} for owners. **The expansion result survives; MLB's package weakens further.** Expansion without a cap still leaves both sides better off in {{bc3_sq_32}} of draws. Cap and floor plus expansion falls from {{cf_32_both}} to {{bc3_cf_32}}.

![Illustrative balance-cost scenario. ESTIMATED; loss sizes ASSUMED.](../outputs/figures/fig13_balance_cost_appendix.png)

# Appendix D. Number Ledger

{{APPENDIX_LEDGER}}
