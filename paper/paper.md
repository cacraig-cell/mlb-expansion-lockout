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

On December 2, 2026, Major League Baseball's owners locked out the players. Their Nov 3 proposal would replace the luxury tax with a salary cap of $258.2M and a floor of $180.2M from 2028 (SOURCED), tied to a 50% player share of revenue. Separately, the league intends to expand from 30 to 32 clubs. We ask whether any package of expansion and payroll rules leaves *both* owners and players better off than the status quo. We combine 2026 luxury-tax payrolls for all 30 clubs, historical evidence on caps, expansions and stoppages, and a 20,000-draw Monte Carlo of a bargaining model. The expansion fee is set endogenously: the asked $2.5B, capped at what a buyer would rationally pay at recent (2016–25) franchise appreciation. The answer is yes for expansion, and uncertain for MLB's actual package. Because we assume league revenue does not depend on the payroll regime, every 30-club payroll system is a pure transfer by construction. Expansion with no cap leaves both sides better off in 99% of the simulated parameter space. MLB's cap-and-floor design plus expansion does so in 46%, and with escrow instead of carryover in 38%. These are shares of an assumed parameter space, not forecasts. Across alternative prior and horizon specifications the cap-and-floor figure ranges from 38% to 57%. With an exogenous $2.5B fee it would be 57.1%. The cap is not what creates the gains. Expansion creates the surplus, and the cap and floor mostly decide how it is split. Whether that split helps players depends on an undisclosed number, how MLB defines "revenue". Players' 2026 payroll is already about 48.7% of the $12.9B revenue estimate, so whether a 50/50 split is a raise turns on a few percentage points of definition. Under our revenue priors it is a raise in only 40% of draws, and in 97% of draws players gain from the package when those priors are centred on the point estimates. Several of our priors were contradicted. Competitive-balance gains from a cap are small and fragile. Evidence that the NHL's 2005 cap improved balance depends on the comparison league and is inconclusive. Lockout losses fall evenly as a share of pay but very unevenly on cash buffers: the union's stipend more than replaces the lost pay of 40-man minor leaguers but covers almost none of veterans'. At recent appreciation rates buyers would pay at most about $1.84B per club under the cap and floor, not $2.5B. The asked fee is rational for a buyer in only 28% of draws, so owners' side payment, and with it the case for MLB's package, is weaker than the headline fee suggests.

# 1. Introduction

The 2026–27 lockout is the tenth work stoppage in MLB since 1972 and the first since 2021–22 (SOURCED). As usual, the public argument is framed as owners against players, and the proposal on the table is a salary cap and floor that the commissioner says owners require and that the union says it will not accept. This paper asks a narrower and, we think, more useful question: **is there a package that both sides should prefer to the status quo, and what role does the cap play in it?**

We take the package seriously because MLB has paired two separable things. The first is a new payroll system: a hard cap of $258.2M and floor of $180.2M in 2028, measured on the competitive-balance-tax (CBT) basis. It comes with a 50% share of baseball revenue for players, enforced by carrying any shortfall or excess into future cap and floor levels (SOURCED, MLB.com; Section 2). The second is expansion to 32 clubs, which the commissioner hopes to complete before his term ends in January 2029 (SOURCED). Expansion brings two fees that go to incumbent owners, and 52 major-league active-roster jobs and 80 40-man spots for players (SOURCED arithmetic: 2 × 26 and 2 × 40). The 2022–26 Basic Agreement's expansion clause (Art. XV(G)) let owners add two clubs during its term, with only an effects-reopener for the union. That term ended on Dec 1, 2026 (SOURCED). A 2030 expansion will therefore be bargained inside the successor agreement. We call it the **launch pad**: a source of new surplus that can be split to bring a deal within reach.

**Headline.** Expansion, not the cap, is what creates gains for both sides (Figure 1).

- **With 30 clubs, there is nothing to share, by assumption.** We hold league revenue fixed across payroll regimes, so every regime we model (cap only, cap and floor with carryover, cap and floor with escrow) is a zero-sum transfer: each dollar one side gains, the other loses. This restates the assumption; it is not separate evidence. Owners' case for a cap rests on channels it rules out (cost certainty, balance-driven demand), which Section 8 discusses.
- **Expansion alone leaves both sides better off** in 99% of draws. Owners collect fees and new-market revenue. Players gain jobs and, by assumption, keep their share of a larger revenue base, so they gain in every draw; the figure is in effect the share in which owners gain.
- **Adding MLB's cap and floor to expansion lowers that share to 46%** (carryover, MLB's current design) or 38% (escrow). The figure depends on how the ranges are set: 56% with revenue priors centred on our point estimates, 57% with a 10-year horizon and 38% with a 30-year one (Appendix B). We read it as "well short of reliable", not as a precise probability. With side payments allowed, a deal both sides prefer exists in 100% of draws. Without them, the cap-and-floor package is individually rational for both sides against continued disagreement in 63.4%.
- **The fee is the weak link.** These figures cap the fee at buyers' willingness to pay. At the 2016–25 appreciation rate (7.2% a year), a buyer would pay at most $1.84B per club under cap and floor and $2.29B with no cap. Both are below the $2.5B asked. With an exogenous $2.5B fee the CF_32 figure would be 57.1%. At the 2012–25 appreciation rate (11.1%) it is 56.2%. Our WTP omits returns that real buyers value (consumption value, tax amortisation, real estate, public subsidies), so it understates what observed buyers pay; the exogenous-fee row is the bound on the other side.

The cap and floor are therefore a *distributive overlay* on a surplus that expansion creates. That is Rottenberg's [-@rottenberg1956] invariance principle applied to a bargaining table, and it is the frame for the rest of the paper.

**What contradicted our hypotheses.** We set out five hypotheses (H1–H5, Section 5), and the evidence pushed back on several of them. We report those results first.

1. *Competitive balance.* A floor lifts the 12 clubs below it by about 1.9 wins a season (90% interval 0.9–2.8). League-wide dispersion barely moves (Noll–Scully -0.02). Within teams, +10% relative payroll is associated with about 1.0 extra win, but none of our payroll-to-wins estimates is causal. Payroll is chosen on expected wins, and the estimate depends on timing: 0.27 wins per 10% with payroll lagged a year (1990–2016, p = 0.14), 0.50 in a dynamic specification (p = 0.002). We treat the floor's wins effect as an assumption bounded by these estimates.
2. *The NHL cap.* The answer depends on the comparison league. Against MLB, the NHL's relative balance was already trending before 2005 (pre-trend t = -3.6), and adjusting for the trend reverses the sign. Against the NBA there is no pre-trend (t = 0.4) and the trend-adjusted change is an improvement (-0.44). With only 10–14 placebo years, the permutation test has little power (p = 0.20–0.71). The NHL is inconclusive evidence either way.
3. *Lockout incidence.* Lost games cost every player the same share of pay (18.5% per 30 games). Who suffers depends instead on cash buffers. Only a minimum-salary rookie in New York runs out of cash, and only in a full lost season without the union stipend.
4. *Stipend coverage.* The stipend ($30K a month, April–September; PARTIAL) replaces 3.32–6.24 times the after-tax pay a 40-man minor leaguer loses. For a minimum-salary rookie it replaces 0.42–0.79; for an arbitration-eligible player at most 0.15; for a star about 0.02. It is insurance for the bottom of the roster, not a strike fund for veterans.
5. *Who gains from the cap and floor.* Players' 2026 CBT payroll is already about 49.4% of estimated revenue. On MLB's definition it may be higher (median 50.8%). A 50/50 split is therefore a pay cut in 60% of draws. Whether cap and floor helps players turns on a revenue definition that is not public.
6. *The expansion fee as owners' side payment (H4).* At recent appreciation rates, buyers would not pay the reported $2.5B. Capping the fee at their willingness to pay ($1.84B per club in the base case) cuts incumbent owners' gain under cap and floor to $0.71B. It also lowers the share of draws in which MLB's package helps both sides from 57.1% (exogenous fee) to 45.5%.

The paper proceeds as follows. Section 2 describes the lockout and the proposal, and Section 3 the literature. Section 4 covers the data and Section 5 the methods. Section 6 reports results by hypothesis, and Sections 7–10 discuss them, where they break, what follows for each side, and the limits. Appendices give assumptions, robustness checks, an illustrative competitive-balance cost scenario, and a ledger of every number.

# 2. Background

**The lockout.** Owners voted unanimously to lock out the players at 12:01 a.m. ET on Dec 2, 2026 (SOURCED). The first post-lockout bargaining session was scheduled for Dec 10 (PARTIAL). The commissioner has said owners will not ratify an agreement without a cap and floor. The union's position is that it will not accept any cap (SOURCED).

**The Nov 3 proposal.** MLB's revised offer keeps the current luxury tax and revenue sharing for 2027. From 2028 it sets a cap of $258.2M and a floor of $180.2M on CBT payroll (average annual value plus benefits), with players guaranteed 50% of baseball revenue (SOURCED, MLB.com). The floor phases in at 90% in 2028 (PARTIAL). An earlier version (May/July 2026) proposed $245.3M and $171.2M from 2027. Using end-of-2026 payrolls, MLB says 12 clubs would have to add $636M to reach the floor and 8 would have to cut $528M to get under the cap (SOURCED). The offer also raises the minimum salary to $900K–$1.0M and moves free agency earlier (SOURCED). We hold these non-cap terms fixed across all scenarios (ASSUMED), so every comparison isolates the payroll system and expansion.

**Escrow versus carryover.** Early coverage described an escrow that would withhold part of each paycheck in-season. MLB has reportedly replaced it with carryover (PARTIAL): any aggregate gap between payroll and the 50% share is added to or subtracted from future cap and floor levels, with up to a two-year lag. Because carryover is the reported current design, it is our base case, with escrow as an alternative (ASSUMED). In our implementation each season's gap is paid two years later, and the gaps of the last two seasons are settled at the horizon. The two designs therefore pay players the same nominal amount; carryover pays it later, which lowers players' PV and raises owners'.

**Expansion and Art. XV(G).** The 2022–26 Basic Agreement let clubs add up to two expansion clubs during its term. The union could reopen the agreement "solely" as to the effect on players, and had no veto (SOURCED, Art. XV(G), p. 77). That term has expired. Any 2030 expansion will be priced into the new agreement rather than handled by an effects-only reopener, which makes it available as bargaining currency in a way it was not before. Reported fee estimates range from the commissioner's 2021 "lodestar" of average franchise value, $2.2B, to insider figures of $2.5–3B (SOURCED/PARTIAL). We treat $2.5B per club as the *asked* fee, with a $1.5B–$3.5B range, and first play in 2030 (ASSUMED). The fee actually paid is capped at what a buyer would rationally pay (Section 5).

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
- *External checks.* Against the AP's published team payroll tables, CBT payroll is 1.15–1.21 times AP salary payroll, with team-level correlations of 0.97–0.98. The gap is a known difference of basis: CBT counts average annual value, benefits and bonuses, while the AP counts cash salary.
- *Against MLB's own figures.* The file places exactly the same 12 clubs below the floor and 8 above the cap as MLB does. Our implied gaps are $662M and $508M, against MLB's $636M and $528M.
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

**Accounting frame.** All flows run from 2027 to 2046 and are discounted at 8% for owners (ASSUMED; 6–12% in sensitivity). League revenue grows at a nominal 3% (ASSUMED; 0–5%). Each scenario produces two numbers relative to the 30-club status quo (SQ_30): the PV change in players' aggregate compensation (dP), and the PV change in incumbent owners' net revenue plus fees (dO). With expansion, dP also subtracts the minor-league pay the 80 new 40-man players would have earned anyway.

**Payroll regimes.**

- *Status quo (SQ).* Payroll keeps its 2026 ratio to revenue, s0 (CBT payroll ÷ revenue). Players keep that same share of new clubs' revenue. The share-preserving parameter φ is 1 in the base case and ranges 0.5–1 (ASSUMED).
- *Cap only (CAP).* Clubs above the cap shed payroll, and a share of it (0–50%) is re-spent by clubs with room.
- *Cap and floor (CF).* Each club's payroll is clamped between the floor and cap, both indexed to revenue. Aggregate payroll is then trued up to 50% of MLB-defined revenue. Under carryover (CF), each season's gap between the target and the clamped payroll is paid (or recovered) two seasons later, which is the same as a lagged cumulative true-up; gaps still outstanding at the horizon are settled then, discounted from their due date. Under escrow (CFE), it is applied in-year.

**Expansion.** New clubs earn 85% of median club revenue (ASSUMED; 60–110%). Central revenue (35% of the total) is split 32 ways, plus 0–6% of incremental national revenue from new markets (ASSUMED). The fee is paid two years before first play. Under the status quo, expansion clubs start at the 25th percentile of payroll.

**New owners.** Each expansion owner pays the fee, earns operating cash flow (revenue minus payroll minus non-player costs, which are 50% of revenue on Forbes data), and holds a club whose value appreciates. The club's market value in 2046 is the median 2025 Forbes club value, scaled by the new club's relative revenue and compounded at the franchise appreciation rate (ESTIMATED). It does not depend on the price paid. The buyer's **willingness to pay (WTP)** is the PV, at the 8% discount rate, of operating cash flow plus that 2046 value, expressed in fee-year dollars. **The fee paid is the lower of the $2.5B asked and WTP** (zero if WTP ≤ 0; ASSUMED). In the baseline the two clubs are still added when no buyer exists; Appendix B adds a participation constraint (expansion only if WTP > 0 and incumbents gain), which changes the headline by less than one point. Two caveats apply. First, this WTP values a typical existing club below its Forbes value, so it omits returns that buyers evidently pay for. Second, it includes the club's resale value at the horizon, while incumbents' dilution and players' gains are cut off there, so longer horizons favour the buyer side of the ledger (Section 8). Our base appreciation rate is 7.2%, the 2016–2025 growth of total Forbes values. We chose it as the conservative case after seeing the 11.1% results, so we report both throughout. The Monte Carlo draws it from 3% (nominal revenue growth with no further rise in valuation multiples) to 11.1% (the 2012–2025 rate), and we report the 2012–25 rate as a named sensitivity. We report the WTP distribution, how often the asked fee is rational, and the headline with and without the fee cap.

**H1: labor demand.** We rank 2022–25 major-league players by WAR and compare the clubs' marginal jobs (ranks 729–780) with the next 52 (ranks 781–832). We count optioned 40-man players and AAA qualifiers as supply. The pay gain is the major-league minimum minus AAA pay (ASSUMED $40K; $30–60K).

**H3: liquidity.** We track the monthly cash flow from October 2026 to December 2027 of four representative players (ASSUMED balance sheets): a 40-man minor leaguer ($65K), a minimum-salary rookie living in New York, a mid-market arbitration player, and a $30M star. The model applies the 2025 federal tax brackets (ASSUMED, recalled rather than fetched), FICA, state and local tax, and a 4–5% agent fee. Scenarios are an offseason-only lockout and 30, 60 or 162 games lost, each with and without the stipend.

**H5: bargaining.** Disagreement losses for 2027 come from the games-lost prior: 35% chance of none, then 25% for 1–30, 20% for 31–60 and 20% for 61–162 (ASSUMED). Players lose pro-rata pay. Owners lose revenue net of payroll and avoidable costs, plus a post-stoppage revenue hit. The generalized Nash solution with players' weight β = 0.5 (0.3–0.7) splits each scenario's joint surplus. A deal is *individually rational* (IR) if both sides prefer it to continued disagreement without side payments. This is not self-enforcement in the game-theoretic sense. The disagreement point assumes the expired agreement's terms resume after a one-season stoppage. Players' PVs use the owners' 8% discount rate; at the 15% rate used in the Rubinstein check, players' back-loaded expansion gains would be worth less relative to 2027 lockout losses. A Rubinstein alternating-offers check (monthly rounds) uses annual discount rates of 8% for owners and 15% for players (ASSUMED; players 8–30%).

**Monte Carlo and sensitivity.** We draw 20,000 parameter vectors (seed 20261202), uniform over each range in `config/assumptions.yaml`. The shares we report are fractions of this assumed parameter space, not probabilities of real-world outcomes. Monte Carlo error is about ±0.35 points (one standard error at 50%), far smaller than the effect of choosing the ranges, so headline shares are rounded to whole percentages. The floor's on-field effect uses a uniform prior over the range from our Phase 3 lagged and fixed-effects estimates, with triangular priors as sensitivity. One-at-a-time tornado charts vary each input across its range, and Spearman rank correlations rank their importance.

**Historical econometrics (Phase 3).** Four strands:

- *Balance.* Noll–Scully, title concentration and persistence for all four leagues.
- *NHL cap.* An event study and difference-in-differences against MLB, the NBA and the NFL, with placebo dates, placebo leagues, a synthetic control and a wild cluster bootstrap.
- *Payroll and wins.* Within-team regressions of win percentage on log relative payroll, 1990–2016, with team and season fixed effects and wild-cluster-bootstrap p-values, plus lagged and CBT-basis variants for 2017–26.
- *Expansion and stoppages.* Event windows around the eight league-level expansion events since 1961 (AL and NL counted separately, so 1969 and 1998 contribute overlapping units), with placebo-in-time permutation; and descriptive comparisons for the 1994–95 and 2021–22 stoppages.

Short seasons (1994–95, 2020) are handled explicitly.

# 6. Results

## 6.1 Headline: who is better off, and how often

Figure 1 is the central result. No 30-club regime leaves both sides better off in any draw. Cap only moves $4.54B PV from players to owners in the base case. Cap and floor with 30 clubs shifts $1.92B the other way, and across draws players gain in only 42.7%. Both are exact transfers. This follows from holding league revenue fixed across regimes (dO = −dP in every draw); it is an assumption, not a finding.

Expansion changes the picture.

- **Expansion with no cap (SQ_32)** leaves both sides better off in 99.0% of draws. The medians are $1.25B for players and $2.48B for owners. Players gain in every draw by construction, because they keep a share φ ≥ 0.5 of new clubs' revenue, so this is in effect owners' probability of gaining.
- **Cap and floor plus expansion, carryover (CF_32)** does so in 45.5%. Players gain in 65.6% of draws and owners in 79.9%. The median player gain is $1.23B (90% interval -$3.32B to $6.85B), and the median owner gain $2.66B.
- **The escrow variant (CFE_32)** reaches 38.4%.
- **Cap only plus expansion (CAP_32)** almost never helps players (0.1%).

Against cap only with 30 clubs (a reference point; MLB's actual proposal is cap and floor), CF_32 leaves both sides better off in 34.8% of draws.

**How much the fee rule matters.** Capping the fee at buyers' willingness to pay is the most consequential modelling choice in this revision. Every row below uses the same draws:

| Fee rule and appreciation | SQ_32 both better | CF_32 both better | CFE_32 both better | CF_32: owners gain |
|---|---|---|---|---|
| Endogenous fee, appreciation 3–11.1% (**baseline**) | 99.0% | 45.5% | 38.4% | 79.9% |
| Endogenous fee, appreciation fixed at 7.2% | 99.8% | 46.7% | 39.2% | 81.1% |
| Endogenous fee, appreciation fixed at 11.1% | 99.9% | 56.2% | 47.6% | 90.6% |
| Exogenous $2.5B fee (previous version) | 99.9% | 57.1% | 48.5% | 91.5% |

The fee cap leaves the no-cap expansion result intact but takes MLB's package from 57.1% to 45.5%. Players' outcomes do not depend on the fee. What changes is owners' gain: owners gain from CF_32 in 79.9% of draws with the fee cap, against 91.5% without it.

**How much the ranges matter.** The shares above depend on how the parameter ranges are set. Our revenue ranges are not centred on our point estimates (the low end is the 2024 revenue figure), and the 10–30-year horizon is an evaluation choice that we drew as if it were uncertain. Every row below uses the same seed:

| Specification | SQ_32 both better | CF_32 both better | CFE_32 both better | CF_32: players gain | CF_32: owners gain |
|---|---|---|---|---|---|
| Our priors (**baseline**) | 99% | 46% | 38% | 66% | 80% |
| Revenue and definition centred on point estimates | 99% | 56% | 53% | 97% | 59% |
| Horizon fixed at 10 years | 100% | 57% | 49% | 62% | 94% |
| Horizon fixed at 20 years | 100% | 44% | 37% | 66% | 78% |
| Horizon fixed at 30 years | 96% | 38% | 32% | 67% | 71% |
| Centred revenue, horizon 20 | 100% | 53% | 49% | 98% | 55% |

Two things are stable across every specification: no 30-club regime helps both sides, and expansion without a cap almost always does. MLB's package ranges from 38% to 57%. Centring the revenue priors moves the gains from owners to players without making the package reliably good for both, because the revenue definition decides *who* gains. Longer horizons lower the package's share, because expansion's dilution of incumbents is permanent while the fee is paid once.

![Share of simulated draws in which both players and owners gain relative to the status quo, by scenario. ESTIMATED; 20,000 draws over assumed ranges.](../outputs/figures/fig01_both_better.png)

Games lost do not enter the comparison with the status quo, so the both-better share does not depend on them by construction (Figure 9: 46% with no games lost and 45% with 61–162 lost; the difference is sampling). What lost games change is the alternative each side faces. Continuing the lockout is costly for both: at the median for 61–162 lost games, players lose $4.2B and owners $2.1B. So the share of draws in which CF_32 is individually rational against disagreement rises from 46% to 91%. A long lockout does not make the deal better. It makes refusing it worse. The games-lost prior is ASSUMED, so these bands are conditional comparisons, not forecasts of how long the lockout will last.

![Cap + floor + expansion by games lost: both better than the status quo versus both better than continued disagreement. ESTIMATED.](../outputs/figures/fig09_games_lost.png)

## 6.2 H1: labor demand

Expansion adds 52 active-roster jobs and 80 40-man spots (SOURCED arithmetic). These are marginal jobs. Across 2022–25, the 52 players just beyond today's marginal major-league jobs averaged 0.09 WAR, against 0.15 for the 52 who hold the last jobs now. About 39% of players who appear in a season produce zero or negative WAR. Supply is not binding: 296 40-man players were on optional assignment at mid-2026. Moving 52 players from AAA to the major-league minimum is worth about $45.4M a year, small next to the new clubs' full payrolls. **H1 is supported in sign and quantity, but it is the least important channel in money terms.**

## 6.3 H2: the payroll distribution

Applied to 2026 payrolls, MLB's cap and floor would raise 12 clubs and cut 8. The team payroll Gini falls from 0.229 under the status quo to 0.167 under cap only and 0.085 under cap and floor (Figure 7). Expansion clubs barely move these figures (0.085 with 32 clubs).

**The cap and floor do much less to the distribution of individual pay.** The player-level Gini moves from 0.670 to 0.663. Stars lose -$199M (-11%). Mid-tier free agents gain $242M (+14%) because floor clubs spend on them. Pre-arbitration pay is set by the CBA and does not change ($0M). **H2 holds for teams but is largely contradicted for players.**

![Gini coefficients of team and player pay by regime, 30 vs 32 clubs. ESTIMATED.](../outputs/figures/fig07_payroll_gini.png)

**The players' share.** The 2026 CBT payroll is 48.7% of the $12.9B estimate in the base case, and 49.4% at the Monte Carlo median (90%: 47.4%–51.7%), because our revenue range sits mostly below the point estimate. By 2032, cap and floor fixes players' share at 50.0% of MLB-defined revenue, against 48.7% under the status quo and 45.7% under cap only. Whether 50% is a raise depends on what "revenue" means. Measured against MLB's definition, today's payroll is a median 50.8%, so the 50/50 split is a cut in 60% of draws (Figure 3). In the base case, both sides gain only if MLB-defined revenue is between 0.93 and 1.01 times the $12.9B estimate, that is $12.0B–$13.0B (Figure 4). Below that window players lose; above it owners do. Across draws, the revenue definition has the largest rank correlation with the both-better margin, the smaller of the two gains (Spearman 0.26), followed by franchise appreciation (0.20). The margin is non-monotone in the definition, so rank correlations understate its role (Appendix B).

![Players' current pay as a share of MLB-defined revenue vs the 50/50 line. ESTIMATED.](../outputs/figures/fig03_players_share.png)

![Players' and owners' gains by the revenue definition; the shaded window is where both gain. ESTIMATED.](../outputs/figures/fig04_revenue_definition_window.png)

## 6.4 H3: lockout liquidity

MLB pay is pro-rata, so a 30-game loss costs every player 18.5% of salary, from a minor leaguer to a star. How much that hurts depends on buffers (Figure 6).

- The stipend replaces 3.32–6.24 times the after-tax pay a 40-man minor leaguer loses (that player is locked out of minor-league pay as well).
- It replaces 0.42–0.79 of a minimum-salary rookie's loss, 0.08–0.15 of an arbitration player's, and 0.01–0.02 of a star's.

In our scenarios, only the New York rookie runs out of cash, in month 12 of a full lost season without the stipend. Two further points.

- **The 40-man minor leaguer is liquidity-constrained even without a lockout** (on ASSUMED balance sheets). The stipend leaves them better off than a normal season.
- Historically, the 1994 strike took the same share of pay from every tier (29.4%). In dollars, 74% of the loss fell on mid-tier free agents.

**H3 is supported in its incidence logic but contradicted in its emphasis**: the stipend protects the most vulnerable players almost completely. Veterans have the most at stake but also the largest buffers.

![Union stipend relative to after-tax pay lost, by player type and games lost. ESTIMATED.](../outputs/figures/fig06_lockout_liquidity.png)

## 6.5 H4: owners' side payment and new owners

In the base case, incumbent owners' gain from CF_32 breaks down as follows (Figure 2):

- $3.15B PV of expansion fees;
- -$1.53B from splitting central revenue 32 ways (net of new-market national revenue);
- -$0.91B in extra player pay.

That nets to $0.71B, or $23.5M per owner. The fee paid is $1.84B per club, 26% below the asked $2.5B, because it is capped at buyers' willingness to pay. Without the cap and floor, the labor line becomes a gain of $0.42B, so owners do better under SQ_32 ($2.81B) than under CF_32.

![Incumbent owners' PV gain from cap + floor + expansion: fees, dilution and labor cost. ESTIMATED.](../outputs/figures/fig02_owner_waterfall.png)

**What will a buyer pay?** On operating cash flow alone, almost nothing. Under CF_32, the PV of a new club's operating cash flow is -$0.19B (it is $0.20B with no cap, because the floor raises new clubs' payrolls). Buyers pay for the asset. At the base appreciation rate (7.2%), the club's 2046 value is worth $1.77B PV. Both of these are in 2026 dollars; their sum, carried forward to the 2028 fee year, means a buyer would pay at most **$1.84B** per club under CF_32 and $2.29B under SQ_32. At the asked $2.5B, the buyer's NPV is -$0.57B. Break-even appreciation is 8.6%, above the 7.2% of 2016–25 and below the 11.1% of 2012–25. At 11.1% a buyer would pay up to $4.14B, and the fee cap does not bind (Figure 12).

Across the Monte Carlo, the median WTP under CF_32 is $1.65B (90% interval $0.22B–$4.34B; quartiles $0.96B and $2.55B). The asked $2.5B is rational in 28% of draws (34% with no cap), and in 2.2% no buyer exists at any price. The median fee actually paid is $1.59B. **In this valuation, a $2.5B fee is a bet that franchise values keep outrunning the cost of capital, as they did in 2012–19 but not since.** The caveat runs the other way too: the same rule values today's clubs below their Forbes values, so real buyers evidently count returns it omits. With the fee capped, the base-case incumbent gain under CF_32 falls to $0.71B ($23.5M per owner), and in the base case owners keep only 22% of the fees after dilution and extra pay. Three per-owner figures appear in this paper and measure different things. $23.5M is the base case against SQ_30. $89M is the Monte Carlo median against SQ_30; it is higher because the distribution is skewed and our revenue priors sit below the point estimate. $69M is the median gain from expansion alone, holding the cap and floor fixed (CF_32 against CF_30). **H4 survives, but narrowly**: the per-owner expansion gain under cap and floor has a median of $69M and is positive in 96% of draws.

![Expansion buyer's willingness to pay by franchise appreciation, against the asked fee. ESTIMATED.](../outputs/figures/fig12_buyer_wtp.png)

## 6.6 H5: the bargaining zone

Every expansion package has positive joint surplus: $5.10B PV for CF_32 in the base case. So with transfers, an agreement zone exists in 100% of draws. In the base case the Nash split (β = 0.5) gives players $2.55B. That is less than the $4.40B the cap and floor deliver directly, so the Nash split would move $1.85B back to owners. Across draws the median transfer to players is $0.41B, and its sign depends on the revenue definition. β is the biggest driver of players' Nash gain: from $1.53B at β = 0.3 to $3.57B at 0.7. Patience matters as much as formal power. With owners discounting at 8% and players at 15%, the Rubinstein share for players is 0.36, not 0.5. **H5 is supported within the model: expansion turns a zero-sum fight into a positive-sum one**, although the zero-sum baseline is itself an assumption. Much of the surplus is a rent paid by entrants (buyers and, implicitly, host cities) for access to a closed league, not new value created at the bargaining table. But the zone is wide, so where the deal lands depends on bargaining strength and on the revenue definition.

## 6.7 Competitive balance

Balance is secondary here but central to the owners' public case. Four findings:

- **MLB's balance has worsened recently.** Noll–Scully averaged 1.67 in 2006–16 and 2.05 in 2017–26.
- **Payroll is associated with wins, but its causal effect is not identified.** Within teams, 1990–2016, +10% relative payroll is associated with about 1.0 extra win (N = 788 team-seasons, team and season fixed effects, wild-cluster-bootstrap inference; p < 0.001). On the CBT basis for 2017–26 the figure is 1.5. The estimate is sensitive to timing: 0.27 with payroll lagged a year (p = 0.14), 1.3 for current payroll controlling for the lag, 0.50 with lagged win% (p = 0.002), and -0.24 lagged on the 2017–26 CBT basis (p = 0.63). Payroll is chosen on expected wins and adjusted in-season, so none of these is causal.
- **The floor's on-field effect is modest.** Treating the range between the lagged and fixed-effects estimates as the prior, it lifts below-floor clubs by 1.9 wins a season (1.4–2.3 under triangular priors). League Noll–Scully moves from 1.70 to 1.69.
- **The NHL evidence is inconclusive.** After 2005, the NHL-minus-comparison Noll–Scully gap changed by -0.31 to -0.11 points depending on the comparison league (negative means the NHL became relatively more balanced). Against MLB the gap was already trending (t = -3.6), and adjusting for that trend reverses the sign (+0.77). Against the NBA there is no pre-trend (t = 0.4), and the trend-adjusted change remains an improvement (-0.44; NFL -0.12). With 10–14 placebo years, the permutation test cannot reject much, so "not distinguishable from placebo dates" reflects low power, not evidence of no effect (Figure 10).

![NHL minus comparison-league Noll–Scully, 1991–2026. ESTIMATED.](../outputs/figures/fig10_nhl_cap.png)

**Expansion's own balance cost.** Across eight league-level expansion events, Noll–Scully rose by +0.42 in the three seasons after expansion (placebo p < 0.001). The units overlap (1969 and 1998 enter for both leagues) and coincide with other changes (the 1969 mound, the 1973 DH, altitude in 1993), so the p-value overstates precision. Excluding the new clubs, the rise is +0.14 (p = 0.10): most of the measured rise is a composition effect from weak new clubs, not evidence about causes. Past expansion clubs needed a median 9 seasons to reach a median record (11 on a three-year rolling basis). Their average win-percentage gap shrank from -8.3 points in years 1–5 to -3.7 in years 6–10 and -1.0 in years 11–20 (Figure 11). How costly would that have to be to matter? Under cap and floor, expansion's gain to incumbent owners is erased only by a *permanent* revenue loss from weaker balance of 4.0% of league revenue a year (median; 90%: 0.2%–10.6%), about $0.6B in the first expansion season. Appendix C shows that a temporary loss of 1–3% fading over nine seasons leaves the no-cap expansion result intact (87.2% at 3%) but pushes MLB's package down to 31.8%.

![Expansion clubs' win% gap to the league median, by years since entry. ESTIMATED.](../outputs/figures/fig11_expansion_catchup.png)

# 7. Discussion

The results fit a simple story. Payroll systems among 30 clubs are fights over a fixed pie. Their effect on who wins on the field is small and statistically fragile, and their effect on who gets paid is large and exact. Expansion is the only lever in the package that enlarges the pie, through fees paid by new owners and revenue from new markets, while also adding jobs. Once it is on the table, the question is no longer whether both sides can gain but how to split a positive surplus. The cap and floor are one way to split it, and not obviously the one that matters most. In the base case the cap and floor *raise* players' PV relative to expansion alone ($4.40B against $2.29B), because a guaranteed 50% share sits above today's 48.7% (base case). That conclusion flips if MLB's revenue definition is narrower than the press figure.

This reframes each side's position, within the model's assumptions. A cap without expansion, in a model where revenue is fixed, can only move money from players to owners. Owners would answer that the model omits what they want from a cap: cost certainty, competitive balance that supports demand, and the viability of small-market clubs. Our results are consistent with that answer. In the base case owners do better with expansion and *no* cap ($2.81B) than with MLB's package ($0.71B), so if owners still insist on the cap, they presumably value something we do not model. For the union, rejecting any cap still leaves the expansion gain available: SQ_32 is better for players than the status quo in 100.0% of draws, though that follows from our share-preservation assumption. We have not modelled softer variants, such as a floor without a hard cap or a cap with exceptions. They are natural next scenarios.

The most useful practical lesson may be the role of information. Because the revenue definition matters so much, auditing it is not a technicality. It largely determines which side gains. A deal that makes it transparent, for example by tying the cap and floor to audited revenue with a reconciliation mechanism, would let both sides see whether 50% is a raise or a cut.

# 8. Where the Thesis Breaks

We list the conditions under which our headline fails, starting with the most likely.

1. **Revenue definition.** If MLB-defined revenue is below $12.0B (about 7% below the press figure), cap and floor plus expansion makes players worse off than the status quo in the base case. Above $13.0B, owners lose. This window is narrow, and the true value is not public.
2. **Fee, appreciation and horizon.** This is where the thesis is weakest, and it is already in the baseline. At post-2016 appreciation (7.2%), buyers would pay about $1.84B, not $2.5B. That alone takes MLB's package from 57.1% to 45.5% both-better. At a $1.5B fee, the base-case both-better margin falls to $0.13B. If franchise appreciation falls toward revenue growth (3%), WTP under cap and floor collapses toward $0.46B (10th percentile), and the owners' side of the deal largely disappears. The horizon matters in the same direction. Expansion's dilution of incumbents is permanent but the fee is paid once, and our 20-year window cuts dilution off while the buyer's valuation includes resale value. At a 30-year horizon the base-case owner package under cap and floor turns negative (-$11M per owner; both-better margin -$0.33B), and the both-better share falls to 38%.
3. **The ranges themselves.** Our headline shares are fractions of an assumed parameter space. Plausible alternative ranges move MLB's package between 38% and 57% (Section 6.1).
4. **Players' share on new revenue.** Without a cap, we assume players keep their share of new clubs' revenue. If they keep only half of it (φ = 0.5), SQ_32 still helps both sides, but players' gain falls from $2.29B to $1.13B.
5. **Competitive balance as a revenue channel.** We do not model balance, or any other effect of the payroll regime, as affecting revenue except in Appendix C. This is what makes every 30-club regime zero-sum. If expansion clubs depress league revenue by more than 4.0% a year *permanently*, owners would lose from expansion. History suggests the cost is transitional.
6. **The payroll-to-wins link.** Our floor effects rest on associations. If payroll does not cause wins (the lagged estimates are near zero), the floor buys no balance at all, and it is a pure transfer to players employed by low-payroll clubs.
7. **The NHL analogy.** The evidence that caps improve balance is inconclusive. Owners should not expect better balance alone to raise revenue.
8. **Data transcription and basis.** Our payrolls are the author's transcription of Spotrac's luxury-tax tables, and our revenue from press figures and Forbes (via Wikipedia). The payroll file matches MLB's 12/8 club split, and its implied gaps differ from MLB's by about 4%, which is consistent with a difference in date or basis. Neither source is audited.
9. **Things held fixed.** We hold the minimum salary, free-agency timing and the 154-game proposal fixed. These would change the size of the transfers, though not the zero-sum result for 30-club regimes.

# 9. Policy Implications

We set out the strongest case each side could make from these results, without endorsing either.

**The owners' strongest argument.** Owners can argue that expansion fees are theirs: under the expired agreement they could add clubs without the union's consent, and without a cap they would be committing to share new revenue with players on today's terms. (The union would answer that the fee is paid for access to a league whose value players help create.) Under SQ_32, players gain in 100.0% of draws without giving anything up. Owners could argue that cost certainty is worth paying for. A cap and floor convert an uncertain payroll into a fixed share of revenue, which protects small-market clubs from bidding wars. The floor itself is a concession to players: it moves money to mid-tier free agents ($242M a year). The recent worsening of balance (Noll–Scully 2.05) gives owners a product argument too, even if the evidence that a cap fixes it is weak. And if MLB's revenue definition is close to the press figure, players gain from the cap-and-floor package anyway.

**The union's strongest argument.** Every 30-club cap regime is a transfer, so a cap is a demand for concessions, not a mutual gain. The surplus comes from expansion, which owners need the union to price in the new agreement now that Art. XV(G) has expired. The 50% guarantee is defined on a revenue measure the union cannot audit, and in 60% of our draws it is a cut. The cap binds on stars (-$199M), the tier whose pay it compresses most. The NHL precedent is a lost season and a pay cut, with weak evidence of better balance. And the union's stipend means its most vulnerable members are well protected, so the lockout pressures veterans, who have the largest buffers.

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

Can expansion plus a cap and floor leave both owners and players better off? Sometimes, and not reliably. With the expansion fee capped at what buyers would rationally pay, it happens in 46% of our simulated parameter space, and in 38%–57% across reasonable alternative ranges and horizons. It happens for a different reason than either side's rhetoric suggests. Expansion creates the gains. The cap and floor mostly divide them, and whether that division favors players depends on a revenue definition only the league knows. In a model where revenue does not depend on the payroll system, a 30-club cap cannot make both sides better off. A 32-club league with no cap almost always does. MLB's own package does so in 46% of our simulations (57.1% if buyers really pay $2.5B), and longer lockouts make it more acceptable without making it better. For analysts, the practical takeaway is to watch three numbers rather than the word "cap": the expansion fee, the players' share of expansion revenue, and the audited definition of baseball revenue.

# References

::: {#refs}
:::

# Appendix A. Assumptions

All values live in `config/assumptions.yaml` (rationale text truncated here). Liquidity player types are listed in full in the config.

| Block | Parameter | Value | Range | Label | Rationale / source |
|---|---|---|---|---|---|
| roster | active_roster_per_team | 26 |  | SOURCED | '26-man roster' throughout the 2022-26 Basic Agreement (e.g. Art. XX); AP 2021 'start of 26-man rosters' |
| roster | forty_man_per_team | 40 |  | SOURCED | '40-man roster' in the 2022-26 Basic Agreement; Stats API 40Man rosters (P2) |
| roster | new_teams | 2 |  | ASSUMED | Manfred's stated 30->32 plan |
| expansion | fee_per_team_busd | 2.5 | 1.5 to 3.5 | ASSUMED | Center on Passan ~$2.5B (PARTIAL); low = below Manfred's 2021 $2.2B lodestar to allow weak bids; high = above $3B insider talk. Approved by author 2026-12-09 |
| expansion | first_season | 2030 | 2029 to 2032 | ASSUMED | Manfred wants approval before Jan 2029; reports suggest play 2030-2032. Baseline approved by author 2026-12-09 |
| expansion | fee_payment_schedule | lump sum at approval |  | ASSUMED | Simplification; tested with 3-year installments in sensitivity |
| expansion | central_revenue_share_of_total | 0.35 | 0.25 to 0.45 | ASSUMED | Share of league revenue distributed equally (national media, MLBAM, licensing). No audited figure; refine from Forbes/Fitch in Phase 2. |
| expansion | new_team_revenue_relative_to_median | 0.85 | 0.6 to 1.1 | ASSUMED | New markets (SLC, Nashville) smaller than median MLB market; honeymoon attendance offsets |
| expansion | new_market_incremental_national_revenue_share | 0.03 | 0 to 0.06 | ASSUMED | Incremental national media value of 2 new markets as share of central revenue |
| finance | owner_discount_rate | 0.08 | 0.06 to 0.12 | ASSUMED | Approx. cost of equity for franchise ownership. Baseline and sensitivity range (6-12%) approved by author 2026-12-09 |
| finance | revenue_growth_nominal | 0.03 | 0 to 0.05 | ASSUMED | Nominal (all PVs discount nominal flows). Recent nominal growth ~3% (2025->26 Forbes +3.2%, PARTIAL). Renamed from revenue_growth_real in P4: the 8% discount rate is nominal. |
| finance | league_revenue_2026_busd | 12.9 | 12.1 to 13.3 | ESTIMATED | Press-reported unaudited figure (sources.yaml league_revenue_2026); range spans 2024 report to $13.3B Yahoo figure |
| finance | horizon_years | 20 | 10 to 30 | ASSUMED |  |
| lockout | games_lost_distribution | mixture: P(0)=0.35, P(1-30)=0.25, P(31-60)=0.20, P(61-162)=0.20 |  | ASSUMED | Subjective prior; 1994-95 lost 948 games, 2021-22 lost 0 after rescheduling. Will be stress-tested. |
| lockout | owner_revenue_loss_per_lost_game_share | 1 | 0.8 to 1 | ASSUMED | Fraction of per-game revenue lost (some media rights fees may be deferred, not lost) |
| players | stipend_total_usd | 225000 |  | SOURCED | see sources.yaml mlbpa_stipend (PARTIAL) |
| players | stipend_taxable | True |  | ASSUMED | Treated as taxable income; verify |
| players | agent_fee | 0.04 | 0.03 to 0.05 | ASSUMED | MLBPA caps agent fees at 5%; 4% typical |
| players | union_dues_annual_usd | 0 |  | ASSUMED | Placeholder; refine |
| players | crra_risk_aversion | 2 | 1 to 4 | ASSUMED | Standard macro/household-finance range |
| players | pay_periods_in_season | 13 |  | ASSUMED | Semi-monthly paychecks Apr-Sep (approx.); verify against CBA Article VI |
| bargaining | nash_beta_players | 0.5 | 0.3 to 0.7 | ASSUMED | Symmetric Nash baseline; sensitivity 0.3-0.7 (approved by author 2026-12-09) |
| scenarios | hold_fixed_non_cap_terms | True |  | ASSUMED | MLB's other 2027 offers ($1.0M/$0.9M minimum + >=$100K pre-arb bonus, pre-arb pool $65M, earlier free agency at 5 yrs for age-30 players, QO elimination) are held FIXED across status quo / cap-only / cap+floor so comp... |
| scenarios | revenue_trueup_mechanism | carryover |  | ASSUMED | Base case = MLB's reported current mechanism: aggregate over/under-payment vs. the 50% share is carried forward into future cap/floor levels (up to 2-year lag), no in-season withholding (sources.yaml escrow_status, PA... |
| scenarios | escrow_withholding_rate | 0.1 | 0 to 0.2 | ASSUMED | Escrow-scenario only. NHL's post-2013 escrow rates varied roughly 10-20%+ (to be sourced in P1/P2); used only in the alternative scenario. |
| player_tiers | service_proxy | prior MLB seasons with an appearance |  | ESTIMATED | No service-time data source reachable; documented bias: upward for shuttle players |
| player_tiers | pre_arb_max_service | 2 |  | ASSUMED | <3 years -> pre-arbitration (ignores Super Two, ~22% of 2-3 yr class) |
| player_tiers | arb_max_service | 5 |  | ASSUMED | 3-5 years -> arbitration; >=6 -> free-agent eligible |
| player_tiers | star_salary_2026usd | 20000000 | 15000000 to 30000000 | ASSUMED | Star tier = free agents (or extended players) earning >= $20M in 2026 dollars; MLB average ~$5.3M |
| p4 | horizon_start | 2027 |  | ASSUMED | First season under any new CBA; PV base year = 2026 (cash flows discounted from 2027) |
| p4 | horizon_years | 20 | 10 to 30 | ASSUMED | Expansion is permanent; 20 years ~ three CBA cycles. An evaluation choice, not a state of the world: drawn 10-30 in the baseline and reported fixed at 10/20/30 (p4_mc_prior_specs.csv). Incumbent dilution and player ga... |
| p4 | regime_start | 2028 |  | SOURCED | MLB Nov-3 proposal sets cap/floor from 2028 (sources.yaml mlb_proposal_2026_11_03); 2027 treated as status-quo terms in every scenario |
| p4 | cap_floor_indexing | indexed to league revenue after 2028 |  | ASSUMED | Consistent with a 50/50 revenue share; MLB has not published the escalator |
| p4 | floor_phase_in_2028 | 0.9 |  | SOURCED | Clubs may be at 90% of floor in 2028 (sources.yaml floor_phase_in_90pct, PARTIAL); full floor from 2029 |
| p4 | revenue_share_players | 0.5 |  | SOURCED | 50/50 split in MLB proposal (sources.yaml) |
| p4 | revenue_definition_ratio | 1 | 0.9 to 1.05 | ASSUMED | MLB's 'defined baseball revenue' relative to the ~$12.9B league revenue estimate. Unknown; Forbes' 2025-season total is $12.35B (0.96x). Critical: it decides whether 50% is a raise or a cut versus today's ~48.7% CBT/r... |
| p4 | sq_player_share | derived |  | ESTIMATED | Status-quo players' share = 2026 CBT payroll (M2, SOURCED, $6.28B) / league revenue draw. Held constant over the horizon (no trend in 2017-26 is assumed). |
| p4 | sq_share_on_new_revenue | 1 | 0.5 to 1 | ASSUMED | Uncapped regimes with 32 clubs: fraction of the status-quo labour share s0 that players capture on the revenue the 2 new clubs add. 1.0 = share-preserving (more bidders keep labour's share); 0.5 = players get half the... |
| p4 | carryover_lag_years | 2 |  | SOURCED | Over/under-payment vs 50% carried into cap/floor 2 years later (sources.yaml escrow_status, PARTIAL) |
| p4 | cap_only_reallocation_share | 0.25 | 0 to 0.5 | ASSUMED | Cap-only: share of payroll that capped clubs must shed which is re-spent by uncapped clubs (talent moves, some salary follows). 0 = pure transfer to owners; 0.5 = half re-spent. |
| p4 | new_club_payroll_percentile_sq | 0.25 | 0.1 to 0.5 | ASSUMED | Expansion clubs' payroll in an uncapped world = this percentile of incumbents' CBT payrolls (past expansion clubs started with low payrolls) |
| p4 | arb_share_of_payroll_change | 0.15 | 0 to 0.3 | ASSUMED | Of any change in a club's payroll, the share borne by arbitration-eligible players; the rest falls on free-agent-eligible players. Pre-arb pay is CBA-set (held fixed). |
| p4 | fee_years_before_first_season | 2 |  | ASSUMED | Fee paid at approval, two seasons before play (expansion draft + construction lead time) |
| p4 | floor_wins_beta | 0.0405 | 0.0175 to 0.0635 | ESTIMATED | Win% per log-point of relative payroll: P3c lagged spec (M3, 0.0175) to within-team FE (M2, 0.0635), 1990-2016 Lahman. Author decision: carry the range, uniform baseline. |
| p4 | games_lost_draw | mixture P(0)=0.35, U(1,30)=0.25, U(31,60)=0.20, U(61,162)=0.20 |  | ASSUMED | Same subjective prior as lockout.games_lost_distribution; scenarios 0/30/60/162 reported separately |
| p4 | owner_variable_cost_share | 0.3 | 0.1 to 0.5 | ASSUMED | Share of non-player operating costs avoided per game not played (game-day staff, travel). Non-player costs from Forbes 2026 list: revenue $12.35B - OI $0.08B - CBT payroll $6.06B ~ $6.2B. |
| p4 | post_stoppage_revenue_hit | 0.02 | 0 to 0.05 | ASSUMED | Fraction of next-season league revenue lost to fan backlash after a stoppage with games lost. No sourced estimate in this repo; 1995 attendance fell after the strike (to be sourced). Applied only in the disagreement p... |
| p4 | mlb_min_new_players_usd | 900000 |  | ASSUMED | MLB offer for <2 yrs service (SOURCED offer, held FIXED across scenarios per author decision) |
| p4 | aaa_salary_usd | 40000 | 30000 to 60000 | ASSUMED | Annual pay of a non-40-man Triple-A player (2023 MiLB CBA scale, not verified in this environment). Outside option of new MLB job holders. |
| p4 | forty_man_minor_salary_usd | 65000 | 57000 to 120000 | ASSUMED | Minor-league split salary of a 40-man player on an optional assignment (first vs later 40-man contract; MiLB CBA, not verified here) |
| p4 | liquidity_fixed_cost_scale | 1 | 0.6 to 1.5 | ASSUMED | Scales all fixed costs in sensitivity |
| p4 | liquidity_savings_scale | 1 | 0.5 to 1.5 | ASSUMED | Scales all savings rates in sensitivity |
| p4 | franchise_appreciation_nominal | 0.072 | 0.03 to 0.111 | ESTIMATED | Annual nominal appreciation of an expansion club's market value (terminal/resale value at the horizon end). BASE (author decision 2026-12-10, conservative) = 2016->2025 CAGR of the summed Forbes values of all 30 clubs... |
| p4 | endogenous_fee | True |  | ASSUMED | Author decision 2026-12-10: fee per club = min($2.5B, buyer's maximum willingness to pay), WTP = PV at the 8% discount rate of the new club's operating cash flow plus its 2046 market value, expressed in fee-year dolla... |
| p4 | new_club_value_basis | median 2025 Forbes club value x new-club revenue relative to median |  | ESTIMATED | Terminal value must not depend on the price paid (else WTP is circular). The club's 2025-equivalent market value is the median Forbes value (2025 season; Manfred's 'lodestar' is average franchise value) scaled by new_... |
| p4 | player_discount_rate | 0.15 | 0.08 to 0.3 | ASSUMED | Players' effective annual discount rate in the Rubinstein check: short careers + liquidity constraints (H3) make the median player less patient than owners |

# Appendix B. Robustness

- **Escrow vs carryover.** Both-better share is 38.4% under escrow vs 45.5% under carryover. With outstanding true-ups settled at the horizon, the two pay players the same nominal amount, and carryover pays later. The remaining gap is the time value of the two-year lag, which favours owners, so it is larger when the revenue definition is narrow and the gaps are large. Escrow also withholds pay in-season (H3). The previous version of this paper dropped the last two seasons' true-ups, which overstated the carryover share.
- **Participation constraint.** If expansion happens only when a buyer exists and incumbents gain (otherwise the league stays at 30 clubs), CF_32's both-better share is 45% (baseline 46%) and SQ_32's is 98%. Draws with no buyer are almost never both-better anyway.
- **Prior specifications and horizon.** See the table in Section 6.1.
- **Floor-effect prior.** Median wins gained per below-floor club: 1.9 (uniform), 1.4 (triangular, mode at the lagged estimate), 2.3 (mode at the fixed-effects estimate).
- **Share-preservation φ.** At φ = 0.5, SQ_32 gives players $1.13B and owners $3.97B.
- **Tornado (Figure 5).** The revenue definition is non-monotone. At both ends of its range the both-better margin is negative (-$2.26B at 0.90 and -$2.62B at 1.05). With the fee now capped at buyers' willingness to pay, the next most important inputs are the horizon, the 2026 revenue level and the discount rate. All three move the buyer's valuation, and with it the fee. They are followed by new-club revenue, growth and incremental national revenue. The asked fee itself matters only when it falls below willingness to pay (at $1.5B the margin is $0.13B). The horizon effect is partly mechanical. A longer horizon *lowers* WTP when appreciation is below the discount rate, because the resale value is discounted further, and it adds years of permanent dilution for incumbents. At 30 years the both-better margin is -$0.33B, against $2.23B at 10. In the 27% of draws where appreciation exceeds the discount rate, WTP would grow without bound as the horizon lengthens. A perpetuity valuation with appreciation below the discount rate would avoid this, at the cost of more assumptions. For the owner package per club, the revenue definition swings from $245M to -$87M.
- **Nash base.** Players' Nash gain in the base case is $2.55B. The Rubinstein median is 0.33.
- **Games lost.** At 162 games lost, the base-case both-better margin is $0.71B. Games lost shift the disagreement point, not the comparison with the status quo.

![Tornado: smaller of players' and owners' gain under CF_32, one input at a time. ESTIMATED.](../outputs/figures/fig05_tornado.png)

![End-of-2026 CBT payroll by club vs proposed 2028 cap and floor. SOURCED; source: Spotrac.](../outputs/figures/fig08_cbt_payrolls_2026.png)

# Appendix C. Illustrative Competitive-Balance Cost (not in the baseline)

The baseline does not model a revenue cost of weaker balance; Section 6.7 reports the break-even instead. Here we add one illustrative scenario. League revenue falls by 1%, 2% or 3% in the first expansion season, and the loss fades linearly to zero over nine seasons, the median time past expansion clubs took to reach a median record. Players bear their revenue share of the loss and owners the rest.

| First-season revenue loss | SQ_32 both better | CF_32 both better | CFE_32 both better |
|---|---|---|---|
| none (baseline) | 99.0% | 45.5% | 38.4% |
| 1% | 98.1% | 41.1% | 34.7% |
| 2% | 95.2% | 36.6% | 30.8% |
| 3% | 87.2% | 31.8% | 27.1% |

In the base case, a 3% first-season loss lowers CF_32's gains to $3.66B for players and -$0.03B for owners. **The expansion result survives; MLB's package weakens further.** Expansion without a cap still leaves both sides better off in 87.2% of draws. Cap and floor plus expansion falls from 45.5% to 31.8%.

![Illustrative balance-cost scenario. ESTIMATED; loss sizes ASSUMED.](../outputs/figures/fig13_balance_cost_appendix.png)

# Appendix D. Number Ledger

Every number substituted into this paper from the model outputs, with its label and source table. Literal numbers in the text (e.g. the $258.2M cap) are SOURCED facts from `config/sources.yaml` and `paper/fact_check.md` or ASSUMED values from `config/assumptions.yaml`; `src/paper/audit.py` checks both.

| Key | Value | Label | Source (outputs/tables unless noted) |
|---|---|---|---|
| `sq_32_both` | 99.0% | ESTIMATED | p4_mc_summary.csv |
| `sq_32_both_vs_cap30` | 22.5% | ESTIMATED | p4_mc_summary.csv |
| `sq_32_joint` | 100% | ESTIMATED | p4_mc_summary.csv |
| `sq_32_selfenf` | 99.6% | ESTIMATED | p4_mc_summary.csv |
| `sq_32_pgain` | 100.0% | ESTIMATED | p4_mc_summary.csv |
| `sq_32_ogain` | 99.0% | ESTIMATED | p4_mc_summary.csv |
| `sq_32_dp50` | $1.25B | ESTIMATED | p4_mc_summary.csv |
| `sq_32_dp05` | $0.49B | ESTIMATED | p4_mc_summary.csv |
| `sq_32_dp95` | $2.82B | ESTIMATED | p4_mc_summary.csv |
| `sq_32_do50` | $2.48B | ESTIMATED | p4_mc_summary.csv |
| `sq_32_do05` | $0.62B | ESTIMATED | p4_mc_summary.csv |
| `sq_32_do95` | $4.76B | ESTIMATED | p4_mc_summary.csv |
| `sq_32_perowner50` | $83M | ESTIMATED | p4_mc_summary.csv |
| `sq_32_side50` | $0.30B | ESTIMATED | p4_mc_summary.csv |
| `sq_32_wtp05` | $0.37B | ESTIMATED | p4_mc_summary.csv |
| `sq_32_wtp50` | $1.87B | ESTIMATED | p4_mc_summary.csv |
| `sq_32_wtp95` | $4.62B | ESTIMATED | p4_mc_summary.csv |
| `sq_32_ask_rational` | 34% | ESTIMATED | p4_mc_summary.csv |
| `sq_32_nobuyer` | 1.5% | ESTIMATED | p4_mc_summary.csv |
| `sq_32_feepaid50` | $1.71B | ESTIMATED | p4_mc_summary.csv |
| `sq_32_npvask50` | -$0.46B | ESTIMATED | p4_mc_summary.csv |
| `sq_32_beg50` | 8.7% | ESTIMATED | p4_mc_summary.csv |
| `cap_30_both` | 0.0% | ESTIMATED | p4_mc_summary.csv |
| `cap_30_both_vs_cap30` | 0.0% | ESTIMATED | p4_mc_summary.csv |
| `cap_30_joint` | 0% | ESTIMATED | p4_mc_summary.csv |
| `cap_30_selfenf` | 11.6% | ESTIMATED | p4_mc_summary.csv |
| `cap_30_pgain` | 0.0% | ESTIMATED | p4_mc_summary.csv |
| `cap_30_ogain` | 100.0% | ESTIMATED | p4_mc_summary.csv |
| `cap_30_dp50` | -$3.72B | ESTIMATED | p4_mc_summary.csv |
| `cap_30_dp05` | -$6.59B | ESTIMATED | p4_mc_summary.csv |
| `cap_30_dp95` | -$2.18B | ESTIMATED | p4_mc_summary.csv |
| `cap_30_do50` | $3.72B | ESTIMATED | p4_mc_summary.csv |
| `cap_30_do05` | $2.18B | ESTIMATED | p4_mc_summary.csv |
| `cap_30_do95` | $6.59B | ESTIMATED | p4_mc_summary.csv |
| `cap_30_perowner50` | $124M | ESTIMATED | p4_mc_summary.csv |
| `cap_30_side50` | $3.47B | ESTIMATED | p4_mc_summary.csv |
| `cap_32_both` | 0.1% | ESTIMATED | p4_mc_summary.csv |
| `cap_32_both_vs_cap30` | 99.3% | ESTIMATED | p4_mc_summary.csv |
| `cap_32_joint` | 100% | ESTIMATED | p4_mc_summary.csv |
| `cap_32_selfenf` | 23.0% | ESTIMATED | p4_mc_summary.csv |
| `cap_32_pgain` | 0.1% | ESTIMATED | p4_mc_summary.csv |
| `cap_32_ogain` | 100.0% | ESTIMATED | p4_mc_summary.csv |
| `cap_32_dp50` | -$2.43B | ESTIMATED | p4_mc_summary.csv |
| `cap_32_dp05` | -$4.87B | ESTIMATED | p4_mc_summary.csv |
| `cap_32_dp95` | -$0.98B | ESTIMATED | p4_mc_summary.csv |
| `cap_32_do50` | $6.31B | ESTIMATED | p4_mc_summary.csv |
| `cap_32_do05` | $3.95B | ESTIMATED | p4_mc_summary.csv |
| `cap_32_do95` | $10.10B | ESTIMATED | p4_mc_summary.csv |
| `cap_32_perowner50` | $210M | ESTIMATED | p4_mc_summary.csv |
| `cap_32_side50` | $4.12B | ESTIMATED | p4_mc_summary.csv |
| `cap_32_wtp05` | $0.37B | ESTIMATED | p4_mc_summary.csv |
| `cap_32_wtp50` | $1.85B | ESTIMATED | p4_mc_summary.csv |
| `cap_32_wtp95` | $4.58B | ESTIMATED | p4_mc_summary.csv |
| `cap_32_ask_rational` | 33% | ESTIMATED | p4_mc_summary.csv |
| `cap_32_nobuyer` | 1.5% | ESTIMATED | p4_mc_summary.csv |
| `cap_32_feepaid50` | $1.70B | ESTIMATED | p4_mc_summary.csv |
| `cap_32_npvask50` | -$0.47B | ESTIMATED | p4_mc_summary.csv |
| `cap_32_beg50` | 8.7% | ESTIMATED | p4_mc_summary.csv |
| `cf_30_both` | 0.0% | ESTIMATED | p4_mc_summary.csv |
| `cf_30_both_vs_cap30` | 0.0% | ESTIMATED | p4_mc_summary.csv |
| `cf_30_joint` | 0% | ESTIMATED | p4_mc_summary.csv |
| `cf_30_selfenf` | 24.9% | ESTIMATED | p4_mc_summary.csv |
| `cf_30_pgain` | 42.7% | ESTIMATED | p4_mc_summary.csv |
| `cf_30_ogain` | 57.3% | ESTIMATED | p4_mc_summary.csv |
| `cf_30_dp50` | -$0.56B | ESTIMATED | p4_mc_summary.csv |
| `cf_30_dp05` | -$5.36B | ESTIMATED | p4_mc_summary.csv |
| `cf_30_dp95` | $4.21B | ESTIMATED | p4_mc_summary.csv |
| `cf_30_do50` | $0.56B | ESTIMATED | p4_mc_summary.csv |
| `cf_30_do05` | -$4.21B | ESTIMATED | p4_mc_summary.csv |
| `cf_30_do95` | $5.36B | ESTIMATED | p4_mc_summary.csv |
| `cf_30_perowner50` | $19M | ESTIMATED | p4_mc_summary.csv |
| `cf_30_side50` | $0.25B | ESTIMATED | p4_mc_summary.csv |
| `cf_32_both` | 45.5% | ESTIMATED | p4_mc_summary.csv |
| `cf_32_both_vs_cap30` | 34.8% | ESTIMATED | p4_mc_summary.csv |
| `cf_32_joint` | 100% | ESTIMATED | p4_mc_summary.csv |
| `cf_32_selfenf` | 63.4% | ESTIMATED | p4_mc_summary.csv |
| `cf_32_pgain` | 65.6% | ESTIMATED | p4_mc_summary.csv |
| `cf_32_ogain` | 79.9% | ESTIMATED | p4_mc_summary.csv |
| `cf_32_dp50` | $1.23B | ESTIMATED | p4_mc_summary.csv |
| `cf_32_dp05` | -$3.32B | ESTIMATED | p4_mc_summary.csv |
| `cf_32_dp95` | $6.85B | ESTIMATED | p4_mc_summary.csv |
| `cf_32_do50` | $2.66B | ESTIMATED | p4_mc_summary.csv |
| `cf_32_do05` | -$2.62B | ESTIMATED | p4_mc_summary.csv |
| `cf_32_do95` | $8.01B | ESTIMATED | p4_mc_summary.csv |
| `cf_32_perowner50` | $89M | ESTIMATED | p4_mc_summary.csv |
| `cf_32_side50` | $0.41B | ESTIMATED | p4_mc_summary.csv |
| `cf_32_wtp05` | $0.22B | ESTIMATED | p4_mc_summary.csv |
| `cf_32_wtp50` | $1.65B | ESTIMATED | p4_mc_summary.csv |
| `cf_32_wtp95` | $4.34B | ESTIMATED | p4_mc_summary.csv |
| `cf_32_ask_rational` | 28% | ESTIMATED | p4_mc_summary.csv |
| `cf_32_nobuyer` | 2.2% | ESTIMATED | p4_mc_summary.csv |
| `cf_32_feepaid50` | $1.59B | ESTIMATED | p4_mc_summary.csv |
| `cf_32_npvask50` | -$0.64B | ESTIMATED | p4_mc_summary.csv |
| `cf_32_beg50` | 9.1% | ESTIMATED | p4_mc_summary.csv |
| `cfe_30_both` | 0.0% | ESTIMATED | p4_mc_summary.csv |
| `cfe_30_both_vs_cap30` | 0.0% | ESTIMATED | p4_mc_summary.csv |
| `cfe_30_joint` | 0% | ESTIMATED | p4_mc_summary.csv |
| `cfe_30_selfenf` | 22.0% | ESTIMATED | p4_mc_summary.csv |
| `cfe_30_pgain` | 40.0% | ESTIMATED | p4_mc_summary.csv |
| `cfe_30_ogain` | 60.0% | ESTIMATED | p4_mc_summary.csv |
| `cfe_30_dp50` | -$0.91B | ESTIMATED | p4_mc_summary.csv |
| `cfe_30_dp05` | -$6.56B | ESTIMATED | p4_mc_summary.csv |
| `cfe_30_dp95` | $4.68B | ESTIMATED | p4_mc_summary.csv |
| `cfe_30_do50` | $0.91B | ESTIMATED | p4_mc_summary.csv |
| `cfe_30_do05` | -$4.68B | ESTIMATED | p4_mc_summary.csv |
| `cfe_30_do95` | $6.56B | ESTIMATED | p4_mc_summary.csv |
| `cfe_30_perowner50` | $30M | ESTIMATED | p4_mc_summary.csv |
| `cfe_30_side50` | $0.60B | ESTIMATED | p4_mc_summary.csv |
| `cfe_32_both` | 38.4% | ESTIMATED | p4_mc_summary.csv |
| `cfe_32_both_vs_cap30` | 35.7% | ESTIMATED | p4_mc_summary.csv |
| `cfe_32_joint` | 100% | ESTIMATED | p4_mc_summary.csv |
| `cfe_32_selfenf` | 55.4% | ESTIMATED | p4_mc_summary.csv |
| `cfe_32_pgain` | 58.1% | ESTIMATED | p4_mc_summary.csv |
| `cfe_32_ogain` | 80.3% | ESTIMATED | p4_mc_summary.csv |
| `cfe_32_dp50` | $0.77B | ESTIMATED | p4_mc_summary.csv |
| `cfe_32_dp05` | -$4.65B | ESTIMATED | p4_mc_summary.csv |
| `cfe_32_dp95` | $7.13B | ESTIMATED | p4_mc_summary.csv |
| `cfe_32_do50` | $3.15B | ESTIMATED | p4_mc_summary.csv |
| `cfe_32_do05` | -$2.92B | ESTIMATED | p4_mc_summary.csv |
| `cfe_32_do95` | $9.27B | ESTIMATED | p4_mc_summary.csv |
| `cfe_32_perowner50` | $105M | ESTIMATED | p4_mc_summary.csv |
| `cfe_32_side50` | $0.88B | ESTIMATED | p4_mc_summary.csv |
| `cfe_32_wtp05` | $0.23B | ESTIMATED | p4_mc_summary.csv |
| `cfe_32_wtp50` | $1.65B | ESTIMATED | p4_mc_summary.csv |
| `cfe_32_wtp95` | $4.34B | ESTIMATED | p4_mc_summary.csv |
| `cfe_32_ask_rational` | 28% | ESTIMATED | p4_mc_summary.csv |
| `cfe_32_nobuyer` | 2.1% | ESTIMATED | p4_mc_summary.csv |
| `cfe_32_feepaid50` | $1.59B | ESTIMATED | p4_mc_summary.csv |
| `cfe_32_npvask50` | -$0.64B | ESTIMATED | p4_mc_summary.csv |
| `cfe_32_beg50` | 9.1% | ESTIMATED | p4_mc_summary.csv |
| `n_draws` | 20,000 | ASSUMED (design) | p4_mc_summary.csv |
| `seed` | 20261202 | ASSUMED (design) | p4_mc_summary.csv |
| `cf32_both_g0` | 46% | ESTIMATED | p4_mc_by_games_lost.csv |
| `cf32_selfenf_g0` | 46% | ESTIMATED | p4_mc_by_games_lost.csv |
| `Lp_g0` | $0.0B | ESTIMATED | p4_mc_by_games_lost.csv |
| `Lo_g0` | $0.0B | ESTIMATED | p4_mc_by_games_lost.csv |
| `cf32_both_g30` | 45% | ESTIMATED | p4_mc_by_games_lost.csv |
| `cf32_selfenf_g30` | 59% | ESTIMATED | p4_mc_by_games_lost.csv |
| `Lp_g30` | $0.7B | ESTIMATED | p4_mc_by_games_lost.csv |
| `Lo_g30` | $0.4B | ESTIMATED | p4_mc_by_games_lost.csv |
| `cf32_both_g60` | 45% | ESTIMATED | p4_mc_by_games_lost.csv |
| `cf32_selfenf_g60` | 73% | ESTIMATED | p4_mc_by_games_lost.csv |
| `Lp_g60` | $1.8B | ESTIMATED | p4_mc_by_games_lost.csv |
| `Lo_g60` | $1.0B | ESTIMATED | p4_mc_by_games_lost.csv |
| `cf32_both_g162` | 45% | ESTIMATED | p4_mc_by_games_lost.csv |
| `cf32_selfenf_g162` | 91% | ESTIMATED | p4_mc_by_games_lost.csv |
| `Lp_g162` | $4.2B | ESTIMATED | p4_mc_by_games_lost.csv |
| `Lo_g162` | $2.1B | ESTIMATED | p4_mc_by_games_lost.csv |
| `s0_p50` | 49.4% | ESTIMATED | p4_mc_extra.csv |
| `s0_p05` | 47.4% | ESTIMATED | p4_mc_extra.csv |
| `s0_p95` | 51.7% | ESTIMATED | p4_mc_extra.csv |
| `s0_mlbdef_p50` | 50.8% | ESTIMATED | p4_mc_extra.csv |
| `p_g_gt_r` | 27% | ESTIMATED | p4_mc_extra.csv |
| `mc_se` | 0.35 | ESTIMATED | p4_mc_extra.csv |
| `p_split_raise` | 40% | ESTIMATED | p4_mc_extra.csv |
| `p_split_cut` | 60% | ESTIMATED | p4_mc_extra.csv |
| `be_cf_p50` | 4.0% | ESTIMATED | p4_mc_extra.csv |
| `be_cf_p05` | 0.2% | ESTIMATED | p4_mc_extra.csv |
| `be_cf_p95` | 10.6% | ESTIMATED | p4_mc_extra.csv |
| `be_cf_musd_p50` | $0.6B | ESTIMATED | p4_mc_extra.csv |
| `expgain_cf_p50` | $69M | ESTIMATED | p4_mc_extra.csv |
| `expgain_cf_pos` | 96% | ESTIMATED | p4_mc_extra.csv |
| `ns_change_cf` | -0.02 | ESTIMATED | p4_mc_extra.csv |
| `rubinstein_p50` | 0.33 | ESTIMATED | p4_mc_extra.csv |
| `floorwins_p50` | 1.9 | ESTIMATED | p4_mc_floor_wins.csv |
| `floorwins_p05` | 0.9 | ESTIMATED | p4_mc_floor_wins.csv |
| `floorwins_p95` | 2.8 | ESTIMATED | p4_mc_floor_wins.csv |
| `floorwins_trilow` | 1.4 | ESTIMATED | p4_mc_floor_wins.csv |
| `floorwins_trihigh` | 2.3 | ESTIMATED | p4_mc_floor_wins.csv |
| `bc1_sq_32` | 98.1% | ESTIMATED (appendix; loss ASSUMED) | p4_mc_balance_cost_appendix.csv |
| `bc1_cap_32` | 0.0% | ESTIMATED (appendix; loss ASSUMED) | p4_mc_balance_cost_appendix.csv |
| `bc1_cf_32` | 41.1% | ESTIMATED (appendix; loss ASSUMED) | p4_mc_balance_cost_appendix.csv |
| `bc1_cfe_32` | 34.7% | ESTIMATED (appendix; loss ASSUMED) | p4_mc_balance_cost_appendix.csv |
| `bc2_sq_32` | 95.2% | ESTIMATED (appendix; loss ASSUMED) | p4_mc_balance_cost_appendix.csv |
| `bc2_cap_32` | 0.0% | ESTIMATED (appendix; loss ASSUMED) | p4_mc_balance_cost_appendix.csv |
| `bc2_cf_32` | 36.6% | ESTIMATED (appendix; loss ASSUMED) | p4_mc_balance_cost_appendix.csv |
| `bc2_cfe_32` | 30.8% | ESTIMATED (appendix; loss ASSUMED) | p4_mc_balance_cost_appendix.csv |
| `bc3_sq_32` | 87.2% | ESTIMATED (appendix; loss ASSUMED) | p4_mc_balance_cost_appendix.csv |
| `bc3_cap_32` | 0.0% | ESTIMATED (appendix; loss ASSUMED) | p4_mc_balance_cost_appendix.csv |
| `bc3_cf_32` | 31.8% | ESTIMATED (appendix; loss ASSUMED) | p4_mc_balance_cost_appendix.csv |
| `bc3_cfe_32` | 27.1% | ESTIMATED (appendix; loss ASSUMED) | p4_mc_balance_cost_appendix.csv |
| `b_sq_30_dp` | $0.00B | ESTIMATED | p4_h4_pv_by_scenario_base.csv |
| `b_sq_30_do` | $0.00B | ESTIMATED | p4_h4_pv_by_scenario_base.csv |
| `b_sq_30_perowner` | $0.0M | ESTIMATED | p4_h4_pv_by_scenario_base.csv |
| `b_sq_32_dp` | $2.29B | ESTIMATED | p4_h4_pv_by_scenario_base.csv |
| `b_sq_32_do` | $2.81B | ESTIMATED | p4_h4_pv_by_scenario_base.csv |
| `b_sq_32_perowner` | $93.8M | ESTIMATED | p4_h4_pv_by_scenario_base.csv |
| `b_cap_30_dp` | -$4.54B | ESTIMATED | p4_h4_pv_by_scenario_base.csv |
| `b_cap_30_do` | $4.54B | ESTIMATED | p4_h4_pv_by_scenario_base.csv |
| `b_cap_30_perowner` | $151.2M | ESTIMATED | p4_h4_pv_by_scenario_base.csv |
| `b_cap_32_dp` | -$2.27B | ESTIMATED | p4_h4_pv_by_scenario_base.csv |
| `b_cap_32_do` | $7.37B | ESTIMATED | p4_h4_pv_by_scenario_base.csv |
| `b_cap_32_perowner` | $245.8M | ESTIMATED | p4_h4_pv_by_scenario_base.csv |
| `b_cf_30_dp` | $1.92B | ESTIMATED | p4_h4_pv_by_scenario_base.csv |
| `b_cf_30_do` | -$1.92B | ESTIMATED | p4_h4_pv_by_scenario_base.csv |
| `b_cf_30_perowner` | -$64.0M | ESTIMATED | p4_h4_pv_by_scenario_base.csv |
| `b_cf_32_dp` | $4.40B | ESTIMATED | p4_h4_pv_by_scenario_base.csv |
| `b_cf_32_do` | $0.71B | ESTIMATED | p4_h4_pv_by_scenario_base.csv |
| `b_cf_32_perowner` | $23.5M | ESTIMATED | p4_h4_pv_by_scenario_base.csv |
| `b_cfe_30_dp` | $1.97B | ESTIMATED | p4_h4_pv_by_scenario_base.csv |
| `b_cfe_30_do` | -$1.97B | ESTIMATED | p4_h4_pv_by_scenario_base.csv |
| `b_cfe_30_perowner` | -$65.8M | ESTIMATED | p4_h4_pv_by_scenario_base.csv |
| `b_cfe_32_dp` | $4.33B | ESTIMATED | p4_h4_pv_by_scenario_base.csv |
| `b_cfe_32_do` | $0.78B | ESTIMATED | p4_h4_pv_by_scenario_base.csv |
| `b_cfe_32_perowner` | $25.9M | ESTIMATED | p4_h4_pv_by_scenario_base.csv |
| `b_fee` | $3.15B | ESTIMATED | p4_h4_pv_by_scenario_base.csv |
| `b_dilution` | -$1.53B | ESTIMATED | p4_h4_pv_by_scenario_base.csv |
| `b_labor_cf` | -$0.91B | ESTIMATED | p4_h4_pv_by_scenario_base.csv |
| `b_labor_sq` | $0.42B | ESTIMATED | p4_h4_pv_by_scenario_base.csv |
| `b_keep` | 22% | ESTIMATED | p4_h4_pv_by_scenario_base.csv |
| `b_fee_club` | $1.84B | ESTIMATED | p4_h4_pv_by_scenario_base.csv |
| `b_fee_drop` | 26% | ESTIMATED | p4_h4_pv_by_scenario_base.csv |
| `no_cf_g72_wtp` | $1.84B | ESTIMATED | p4_new_owner_npv_base.csv |
| `no_cf_g72_fee` | $1.84B | ESTIMATED | p4_new_owner_npv_base.csv |
| `no_cf_g72_ocf` | -$0.19B | ESTIMATED | p4_new_owner_npv_base.csv |
| `no_cf_g72_tv` | $1.77B | ESTIMATED | p4_new_owner_npv_base.csv |
| `no_cf_g72_npvask_ex` | -$2.33B | ESTIMATED | p4_new_owner_npv_base.csv |
| `no_cf_g72_npvask` | -$0.57B | ESTIMATED | p4_new_owner_npv_base.csv |
| `no_cf_g72_beg` | 8.6% | ESTIMATED | p4_new_owner_npv_base.csv |
| `no_cf_g72_do` | $0.71B | ESTIMATED | p4_new_owner_npv_base.csv |
| `no_sq_g72_wtp` | $2.29B | ESTIMATED | p4_new_owner_npv_base.csv |
| `no_sq_g72_fee` | $2.29B | ESTIMATED | p4_new_owner_npv_base.csv |
| `no_sq_g72_ocf` | $0.20B | ESTIMATED | p4_new_owner_npv_base.csv |
| `no_sq_g72_tv` | $1.77B | ESTIMATED | p4_new_owner_npv_base.csv |
| `no_sq_g72_npvask_ex` | -$1.95B | ESTIMATED | p4_new_owner_npv_base.csv |
| `no_sq_g72_npvask` | -$0.18B | ESTIMATED | p4_new_owner_npv_base.csv |
| `no_sq_g72_beg` | 7.7% | ESTIMATED | p4_new_owner_npv_base.csv |
| `no_sq_g72_do` | $2.81B | ESTIMATED | p4_new_owner_npv_base.csv |
| `no_cf_g111_wtp` | $4.14B | ESTIMATED | p4_new_owner_npv_base.csv |
| `no_cf_g111_fee` | $2.50B | ESTIMATED | p4_new_owner_npv_base.csv |
| `no_cf_g111_ocf` | -$0.19B | ESTIMATED | p4_new_owner_npv_base.csv |
| `no_cf_g111_tv` | $3.74B | ESTIMATED | p4_new_owner_npv_base.csv |
| `no_cf_g111_npvask_ex` | -$2.33B | ESTIMATED | p4_new_owner_npv_base.csv |
| `no_cf_g111_npvask` | $1.41B | ESTIMATED | p4_new_owner_npv_base.csv |
| `no_cf_g111_beg` | 8.6% | ESTIMATED | p4_new_owner_npv_base.csv |
| `no_cf_g111_do` | $1.84B | ESTIMATED | p4_new_owner_npv_base.csv |
| `no_sq_g111_wtp` | $4.60B | ESTIMATED | p4_new_owner_npv_base.csv |
| `no_sq_g111_fee` | $2.50B | ESTIMATED | p4_new_owner_npv_base.csv |
| `no_sq_g111_ocf` | $0.20B | ESTIMATED | p4_new_owner_npv_base.csv |
| `no_sq_g111_tv` | $3.74B | ESTIMATED | p4_new_owner_npv_base.csv |
| `no_sq_g111_npvask_ex` | -$1.95B | ESTIMATED | p4_new_owner_npv_base.csv |
| `no_sq_g111_npvask` | $1.80B | ESTIMATED | p4_new_owner_npv_base.csv |
| `no_sq_g111_beg` | 7.7% | ESTIMATED | p4_new_owner_npv_base.csv |
| `no_sq_g111_do` | $3.17B | ESTIMATED | p4_new_owner_npv_base.csv |
| `v_exo_sq_32_both` | 99.9% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_exo_sq_32_ogain` | 99.9% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_exo_sq_32_rational` | 34% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_exo_sq_32_selfenf` | 100.0% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_exo_cf_32_both` | 57.1% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_exo_cf_32_ogain` | 91.5% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_exo_cf_32_rational` | 28% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_exo_cf_32_selfenf` | 72.4% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_exo_cfe_32_both` | 48.5% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_exo_cfe_32_ogain` | 90.5% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_exo_cfe_32_rational` | 28% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_exo_cfe_32_selfenf` | 63.7% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_exo_cap_32_both` | 0.1% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_exo_cap_32_ogain` | 100.0% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_exo_cap_32_rational` | 33% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_exo_cap_32_selfenf` | 23.0% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_g72_sq_32_both` | 99.8% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_g72_sq_32_ogain` | 99.8% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_g72_sq_32_rational` | 30% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_g72_sq_32_selfenf` | 99.9% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_g72_cf_32_both` | 46.7% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_g72_cf_32_ogain` | 81.1% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_g72_cf_32_rational` | 23% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_g72_cf_32_selfenf` | 64.5% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_g72_cfe_32_both` | 39.2% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_g72_cfe_32_ogain` | 81.2% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_g72_cfe_32_rational` | 23% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_g72_cfe_32_selfenf` | 56.3% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_g72_cap_32_both` | 0.1% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_g72_cap_32_ogain` | 100.0% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_g72_cap_32_rational` | 30% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_g72_cap_32_selfenf` | 23.0% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_g111_sq_32_both` | 99.9% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_g111_sq_32_ogain` | 99.9% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_g111_sq_32_rational` | 82% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_g111_sq_32_selfenf` | 100.0% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_g111_cf_32_both` | 56.2% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_g111_cf_32_ogain` | 90.6% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_g111_cf_32_rational` | 78% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_g111_cf_32_selfenf` | 71.8% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_g111_cfe_32_both` | 47.6% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_g111_cfe_32_ogain` | 89.6% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_g111_cfe_32_rational` | 78% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_g111_cfe_32_selfenf` | 63.1% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_g111_cap_32_both` | 0.1% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_g111_cap_32_ogain` | 100.0% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_g111_cap_32_rational` | 82% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_g111_cap_32_selfenf` | 23.0% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_base_sq_32_both` | 99.0% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_base_sq_32_ogain` | 99.0% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_base_sq_32_rational` | 34% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_base_sq_32_selfenf` | 99.6% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_base_cf_32_both` | 45.5% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_base_cf_32_ogain` | 79.9% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_base_cf_32_rational` | 28% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_base_cf_32_selfenf` | 63.4% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_base_cfe_32_both` | 38.4% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_base_cfe_32_ogain` | 80.3% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_base_cfe_32_rational` | 28% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_base_cfe_32_selfenf` | 55.4% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_base_cap_32_both` | 0.1% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_base_cap_32_ogain` | 100.0% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_base_cap_32_rational` | 33% | ESTIMATED | p4_mc_fee_variants.csv |
| `v_base_cap_32_selfenf` | 23.0% | ESTIMATED | p4_mc_fee_variants.csv |
| `ps_base_sq_32_both` | 99% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_base_sq_32_pc` | 98% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_base_sq_32_pgain` | 100% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_base_sq_32_ogain` | 99% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_base_cf_32_both` | 46% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_base_cf_32_pc` | 45% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_base_cf_32_pgain` | 66% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_base_cf_32_ogain` | 80% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_base_cfe_32_both` | 38% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_base_cfe_32_pc` | 38% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_base_cfe_32_pgain` | 58% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_base_cfe_32_ogain` | 80% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_base_cf_30_both` | 0% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_base_cf_30_pc` | 0% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_base_cf_30_pgain` | 43% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_base_cf_30_ogain` | 57% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_cen_sq_32_both` | 99% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_cen_sq_32_pc` | 98% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_cen_sq_32_pgain` | 100% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_cen_sq_32_ogain` | 99% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_cen_cf_32_both` | 56% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_cen_cf_32_pc` | 56% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_cen_cf_32_pgain` | 97% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_cen_cf_32_ogain` | 59% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_cen_cfe_32_both` | 53% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_cen_cfe_32_pc` | 52% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_cen_cfe_32_pgain` | 94% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_cen_cfe_32_ogain` | 59% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_cen_cf_30_both` | 0% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_cen_cf_30_pc` | 0% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_cen_cf_30_pgain` | 80% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_cen_cf_30_ogain` | 20% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_h10_sq_32_both` | 100% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_h10_sq_32_pc` | 100% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_h10_sq_32_pgain` | 100% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_h10_sq_32_ogain` | 100% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_h10_cf_32_both` | 57% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_h10_cf_32_pc` | 57% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_h10_cf_32_pgain` | 62% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_h10_cf_32_ogain` | 94% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_h10_cfe_32_both` | 49% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_h10_cfe_32_pc` | 49% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_h10_cfe_32_pgain` | 56% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_h10_cfe_32_ogain` | 93% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_h10_cf_30_both` | 0% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_h10_cf_30_pc` | 0% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_h10_cf_30_pgain` | 43% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_h10_cf_30_ogain` | 57% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_h20_sq_32_both` | 100% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_h20_sq_32_pc` | 99% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_h20_sq_32_pgain` | 100% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_h20_sq_32_ogain` | 100% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_h20_cf_32_both` | 44% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_h20_cf_32_pc` | 44% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_h20_cf_32_pgain` | 66% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_h20_cf_32_ogain` | 78% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_h20_cfe_32_both` | 37% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_h20_cfe_32_pc` | 37% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_h20_cfe_32_pgain` | 58% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_h20_cfe_32_ogain` | 79% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_h20_cf_30_both` | 0% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_h20_cf_30_pc` | 0% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_h20_cf_30_pgain` | 43% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_h20_cf_30_ogain` | 57% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_h30_sq_32_both` | 96% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_h30_sq_32_pc` | 92% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_h30_sq_32_pgain` | 100% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_h30_sq_32_ogain` | 96% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_h30_cf_32_both` | 38% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_h30_cf_32_pc` | 37% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_h30_cf_32_pgain` | 67% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_h30_cf_32_ogain` | 71% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_h30_cfe_32_both` | 32% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_h30_cfe_32_pc` | 31% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_h30_cfe_32_pgain` | 59% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_h30_cfe_32_ogain` | 73% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_h30_cf_30_both` | 0% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_h30_cf_30_pc` | 0% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_h30_cf_30_pgain` | 43% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_h30_cf_30_ogain` | 57% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_cenh20_sq_32_both` | 100% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_cenh20_sq_32_pc` | 99% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_cenh20_sq_32_pgain` | 100% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_cenh20_sq_32_ogain` | 100% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_cenh20_cf_32_both` | 53% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_cenh20_cf_32_pc` | 52% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_cenh20_cf_32_pgain` | 98% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_cenh20_cf_32_ogain` | 55% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_cenh20_cfe_32_both` | 49% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_cenh20_cfe_32_pc` | 49% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_cenh20_cfe_32_pgain` | 94% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_cenh20_cfe_32_ogain` | 55% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_cenh20_cf_30_both` | 0% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_cenh20_cf_30_pc` | 0% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_cenh20_cf_30_pgain` | 80% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_cenh20_cf_30_ogain` | 20% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_cf_32_min` | 38% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_cf_32_max` | 57% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_cfe_32_min` | 32% | ESTIMATED | p4_mc_prior_specs.csv |
| `ps_cfe_32_max` | 53% | ESTIMATED | p4_mc_prior_specs.csv |
| `sq_32_both_r` | 99% | ESTIMATED | p4_mc_summary.csv |
| `cf_32_both_r` | 46% | ESTIMATED | p4_mc_summary.csv |
| `cfe_32_both_r` | 38% | ESTIMATED | p4_mc_summary.csv |
| `wtp_cf_q10` | $0.46B | ESTIMATED | p4_mc_wtp_quantiles.csv |
| `wtp_cf_q25` | $0.96B | ESTIMATED | p4_mc_wtp_quantiles.csv |
| `wtp_cf_q75` | $2.55B | ESTIMATED | p4_mc_wtp_quantiles.csv |
| `wtp_cf_q90` | $3.60B | ESTIMATED | p4_mc_wtp_quantiles.csv |
| `fa_12_total` | 11.1% | ESTIMATED | p4_franchise_appreciation.csv |
| `fa_12_median` | 10.5% | ESTIMATED | p4_franchise_appreciation.csv |
| `fa_16_total` | 7.2% | ESTIMATED | p4_franchise_appreciation.csv |
| `fa_19_total` | 7.7% | ESTIMATED | p4_franchise_appreciation.csv |
| `be_b_sq` | 4.15% | ESTIMATED | p4_balance_breakeven_base.csv |
| `be_b_cf` | 3.97% | ESTIMATED | p4_balance_breakeven_base.csv |
| `be_b_sq_musd` | $624M | ESTIMATED | p4_balance_breakeven_base.csv |
| `be_b_cf_musd` | $598M | ESTIMATED | p4_balance_breakeven_base.csv |
| `bcb1_sq_32_dp` | $2.05B | ESTIMATED (appendix) | p4_balance_cost_appendix_base.csv |
| `bcb1_sq_32_do` | $2.56B | ESTIMATED (appendix) | p4_balance_cost_appendix_base.csv |
| `bcb1_cap_32_dp` | -$2.51B | ESTIMATED (appendix) | p4_balance_cost_appendix_base.csv |
| `bcb1_cap_32_do` | $7.12B | ESTIMATED (appendix) | p4_balance_cost_appendix_base.csv |
| `bcb1_cf_32_dp` | $4.15B | ESTIMATED (appendix) | p4_balance_cost_appendix_base.csv |
| `bcb1_cf_32_do` | $0.46B | ESTIMATED (appendix) | p4_balance_cost_appendix_base.csv |
| `bcb1_cfe_32_dp` | $4.08B | ESTIMATED (appendix) | p4_balance_cost_appendix_base.csv |
| `bcb1_cfe_32_do` | $0.53B | ESTIMATED (appendix) | p4_balance_cost_appendix_base.csv |
| `bcb2_sq_32_dp` | $1.81B | ESTIMATED (appendix) | p4_balance_cost_appendix_base.csv |
| `bcb2_sq_32_do` | $2.31B | ESTIMATED (appendix) | p4_balance_cost_appendix_base.csv |
| `bcb2_cap_32_dp` | -$2.75B | ESTIMATED (appendix) | p4_balance_cost_appendix_base.csv |
| `bcb2_cap_32_do` | $6.87B | ESTIMATED (appendix) | p4_balance_cost_appendix_base.csv |
| `bcb2_cf_32_dp` | $3.91B | ESTIMATED (appendix) | p4_balance_cost_appendix_base.csv |
| `bcb2_cf_32_do` | $0.21B | ESTIMATED (appendix) | p4_balance_cost_appendix_base.csv |
| `bcb2_cfe_32_dp` | $3.84B | ESTIMATED (appendix) | p4_balance_cost_appendix_base.csv |
| `bcb2_cfe_32_do` | $0.29B | ESTIMATED (appendix) | p4_balance_cost_appendix_base.csv |
| `bcb3_sq_32_dp` | $1.57B | ESTIMATED (appendix) | p4_balance_cost_appendix_base.csv |
| `bcb3_sq_32_do` | $2.06B | ESTIMATED (appendix) | p4_balance_cost_appendix_base.csv |
| `bcb3_cap_32_dp` | -$2.99B | ESTIMATED (appendix) | p4_balance_cost_appendix_base.csv |
| `bcb3_cap_32_do` | $6.62B | ESTIMATED (appendix) | p4_balance_cost_appendix_base.csv |
| `bcb3_cf_32_dp` | $3.66B | ESTIMATED (appendix) | p4_balance_cost_appendix_base.csv |
| `bcb3_cf_32_do` | -$0.03B | ESTIMATED (appendix) | p4_balance_cost_appendix_base.csv |
| `bcb3_cfe_32_dp` | $3.59B | ESTIMATED (appendix) | p4_balance_cost_appendix_base.csv |
| `bcb3_cfe_32_do` | $0.04B | ESTIMATED (appendix) | p4_balance_cost_appendix_base.csv |
| `cu_n` | 14 | ESTIMATED | p4_expansion_catchup.csv |
| `cu_med` | 9 | ESTIMATED | p4_expansion_catchup.csv |
| `cu_med3` | 11 | ESTIMATED | p4_expansion_catchup.csv |
| `cu_g15` | -8.3 | ESTIMATED | p4_expansion_catchup.csv |
| `cu_g610` | -3.7 | ESTIMATED | p4_expansion_catchup.csv |
| `cu_g1120` | -1.0 | ESTIMATED | p4_expansion_catchup.csv |
| `tg_sq` | 0.229 | ESTIMATED | p4_payroll_distribution_base.csv |
| `pg_sq` | 0.670 | ESTIMATED | p4_payroll_distribution_base.csv |
| `tg_sq32` | 0.230 | ESTIMATED | p4_payroll_distribution_base.csv |
| `pg_sq32` | 0.667 | ESTIMATED | p4_payroll_distribution_base.csv |
| `tg_cap` | 0.167 | ESTIMATED | p4_payroll_distribution_base.csv |
| `pg_cap` | 0.657 | ESTIMATED | p4_payroll_distribution_base.csv |
| `tg_cap32` | 0.168 | ESTIMATED | p4_payroll_distribution_base.csv |
| `pg_cap32` | 0.653 | ESTIMATED | p4_payroll_distribution_base.csv |
| `tg_cf` | 0.085 | ESTIMATED | p4_payroll_distribution_base.csv |
| `pg_cf` | 0.663 | ESTIMATED | p4_payroll_distribution_base.csv |
| `tg_cf32` | 0.085 | ESTIMATED | p4_payroll_distribution_base.csv |
| `pg_cf32` | 0.660 | ESTIMATED | p4_payroll_distribution_base.csv |
| `tier_star_chg` | -$199M | ESTIMATED | p4_payroll_distribution_base.csv |
| `tier_star_pct` | -11% | ESTIMATED | p4_payroll_distribution_base.csv |
| `tier_fa_mid_chg` | $242M | ESTIMATED | p4_payroll_distribution_base.csv |
| `tier_fa_mid_pct` | +14% | ESTIMATED | p4_payroll_distribution_base.csv |
| `tier_arb_chg` | $35M | ESTIMATED | p4_payroll_distribution_base.csv |
| `tier_arb_pct` | +5% | ESTIMATED | p4_payroll_distribution_base.csv |
| `tier_pre_arb_chg` | $0M | ESTIMATED | p4_payroll_distribution_base.csv |
| `tier_pre_arb_pct` | +0% | ESTIMATED | p4_payroll_distribution_base.csv |
| `cf_raised` | 12 | ESTIMATED | p4_payroll_distribution_base.csv |
| `cf_cut` | 8 | ESTIMATED | p4_payroll_distribution_base.csv |
| `ns_2026` | 1.70 | ESTIMATED | p4_payroll_distribution_base.csv |
| `ns_cf` | 1.69 | ESTIMATED | p4_payroll_distribution_base.csv |
| `sh32_sq_30` | 48.7% | ESTIMATED | p4_payroll_paths_base.csv |
| `sh32_cap_30` | 45.7% | ESTIMATED | p4_payroll_paths_base.csv |
| `sh32_cf_30` | 50.0% | ESTIMATED | p4_payroll_paths_base.csv |
| `sh32_cfe_30` | 50.0% | ESTIMATED | p4_payroll_paths_base.csv |
| `sh32_sq_32` | 48.7% | ESTIMATED | p4_payroll_paths_base.csv |
| `sh32_cap_32` | 45.8% | ESTIMATED | p4_payroll_paths_base.csv |
| `sh32_cf_32` | 50.0% | ESTIMATED | p4_payroll_paths_base.csv |
| `sh32_cfe_32` | 50.0% | ESTIMATED | p4_payroll_paths_base.csv |
| `rdw_lo` | 0.93 | ESTIMATED | p4_revenue_definition_window.csv |
| `rdw_hi` | 1.01 | ESTIMATED | p4_revenue_definition_window.csv |
| `rdw_lo_b` | $12.0B | ESTIMATED | p4_revenue_definition_window.csv |
| `rdw_hi_b` | $13.0B | ESTIMATED | p4_revenue_definition_window.csv |
| `tor_fee_lo` | $0.13B | ESTIMATED | p4_tornado.csv |
| `tor_fee_hi` | $0.71B | ESTIMATED | p4_tornado.csv |
| `tor_rd_lo` | -$2.26B | ESTIMATED | p4_tornado.csv |
| `tor_rd_hi` | -$2.62B | ESTIMATED | p4_tornado.csv |
| `tor_rev_hi` | -$1.31B | ESTIMATED | p4_tornado.csv |
| `tor_g162` | $0.71B | ESTIMATED | p4_tornado.csv |
| `tor_beta_lo` | $1.53B | ESTIMATED | p4_tornado.csv |
| `tor_beta_hi` | $3.57B | ESTIMATED | p4_tornado.csv |
| `tor_nash_base` | $2.55B | ESTIMATED | p4_tornado.csv |
| `tor_own_rd_lo` | $245M | ESTIMATED | p4_tornado.csv |
| `tor_own_rd_hi` | -$87M | ESTIMATED | p4_tornado.csv |
| `tor_hor_hi` | -$0.33B | ESTIMATED | p4_tornado.csv |
| `tor_hor_lo` | $2.23B | ESTIMATED | p4_tornado.csv |
| `tor_own_hor_hi` | -$11M | ESTIMATED | p4_tornado.csv |
| `s0_base` | 48.7% | ESTIMATED | p4_payroll_paths_base.csv |
| `rc_rd` | 0.26 | ESTIMATED | p4_rank_correlation.csv |
| `rc_top1_name` | rev_def_ratio | ESTIMATED | p4_rank_correlation.csv |
| `rc_top1` | 0.26 | ESTIMATED | p4_rank_correlation.csv |
| `rc_top2_name` | franchise_g | ESTIMATED | p4_rank_correlation.csv |
| `rc_top2` | 0.20 | ESTIMATED | p4_rank_correlation.csv |
| `rc_top3_name` | new_rev_rel_median | ESTIMATED | p4_rank_correlation.csv |
| `rc_top3` | 0.17 | ESTIMATED | p4_rank_correlation.csv |
| `rub_base` | 0.36 | ESTIMATED | p4_h5_rubinstein.csv |
| `nash_side_b` | -$1.85B | ESTIMATED | p4_h5_bargaining_base.csv |
| `nash_dp_b` | $2.55B | ESTIMATED | p4_h5_bargaining_base.csv |
| `nash_side_b_abs` | $1.85B | ESTIMATED | p4_h5_bargaining_base.csv |
| `nonplayer_share` | 50% | ESTIMATED (Forbes 2025 season) | src/models/payroll_sim.py data() |
| `nash_S_b` | $5.10B | ESTIMATED | p4_h5_bargaining_base.csv |
| `phi05_sq32_dp` | $1.13B | ESTIMATED | p4_phi_sensitivity.csv |
| `phi05_sq32_do` | $3.97B | ESTIMATED | p4_phi_sensitivity.csv |
| `h1_optioned` | 296 | ESTIMATED | p4_h1_labor_demand.csv |
| `h1_active` | 52 | SOURCED (2 x 26) | p4_h1_labor_demand.csv |
| `h1_forty` | 80 | SOURCED (2 x 40) | p4_h1_labor_demand.csv |
| `h1_gain` | $45.4M | ESTIMATED | p4_h1_labor_demand.csv |
| `h1_war_new` | 0.09 | ESTIMATED | p4_h1_frontier.csv |
| `h1_war_cur` | 0.15 | ESTIMATED | p4_h1_frontier.csv |
| `h1_war0` | 39% | ESTIMATED | p4_h1_frontier.csv |
| `h3_minor_lo` | 3.32 | ESTIMATED | p4_h3_liquidity.csv |
| `h3_minor_hi` | 6.24 | ESTIMATED | p4_h3_liquidity.csv |
| `h3_rookie_lo` | 0.42 | ESTIMATED | p4_h3_liquidity.csv |
| `h3_rookie_hi` | 0.79 | ESTIMATED | p4_h3_liquidity.csv |
| `h3_arb_lo` | 0.08 | ESTIMATED | p4_h3_liquidity.csv |
| `h3_arb_hi` | 0.15 | ESTIMATED | p4_h3_liquidity.csv |
| `h3_star_lo` | 0.01 | ESTIMATED | p4_h3_liquidity.csv |
| `h3_star_hi` | 0.02 | ESTIMATED | p4_h3_liquidity.csv |
| `h3_paylost30` | 18.5% | ESTIMATED | p4_h3_liquidity.csv |
| `m2_ratio_lo` | 1.15 | ESTIMATED | m2_basis_gap_vs_ap.csv |
| `m2_ratio_hi` | 1.21 | ESTIMATED | m2_basis_gap_vs_ap.csv |
| `m2_corr_lo` | 0.97 | ESTIMATED | m2_basis_gap_vs_ap.csv |
| `m2_corr_hi` | 0.98 | ESTIMATED | m2_basis_gap_vs_ap.csv |
| `m2_floor_gap` | $662M | ESTIMATED | m2_vs_mlb_2026_groups.csv |
| `m2_cap_gap` | $508M | ESTIMATED | m2_vs_mlb_2026_groups.csv |
| `p3_main_wins` | 1.0 | ESTIMATED | p3c_payroll_wins.csv |
| `p3_lag_wins` | 0.27 | ESTIMATED | p3c_payroll_wins.csv |
| `p3_lag_p` | 0.14 | ESTIMATED | p3c_payroll_wins.csv |
| `p3_cbt_wins` | 1.5 | ESTIMATED | p3c_payroll_wins.csv |
| `p3_cbt_coef` | 0.098 | ESTIMATED | p3c_payroll_wins.csv |
| `p3_cbtlag_coef` | -0.016 | ESTIMATED | p3c_payroll_wins.csv |
| `p3_cbtlag_p` | 0.63 | ESTIMATED | p3c_payroll_wins.csv |
| `p3_cbtlag_wins` | -0.24 | ESTIMATED | p3c_payroll_wins.csv |
| `p3_n` | 788 | ESTIMATED | p3c_payroll_wins.csv |
| `p3_m4_wins` | 1.3 | ESTIMATED | p3c_payroll_wins.csv |
| `p3_m7_wins` | 0.50 | ESTIMATED | p3c_payroll_wins.csv |
| `p3_m7_p` | 0.002 | ESTIMATED | p3c_payroll_wins.csv |
| `nhl_eff_lo` | -0.31 | ESTIMATED | p3b_nhl_cap_event_study.csv |
| `nhl_eff_hi` | -0.11 | ESTIMATED | p3b_nhl_cap_event_study.csv |
| `nhl_pretrend_t` | -3.6 | ESTIMATED | p3b_nhl_cap_event_study.csv |
| `nhl_placebo_lo` | 0.20 | ESTIMATED | p3b_nhl_cap_event_study.csv |
| `nhl_placebo_hi` | 0.71 | ESTIMATED | p3b_nhl_cap_event_study.csv |
| `nhl_trendadj_mlb` | +0.77 | ESTIMATED | p3b_nhl_cap_event_study.csv |
| `nhl_pretrend_t_nba` | 0.4 | ESTIMATED | p3b_nhl_cap_event_study.csv |
| `nhl_trendadj_nba` | -0.44 | ESTIMATED | p3b_nhl_cap_event_study.csv |
| `nhl_pretrend_t_nfl` | -1.2 | ESTIMATED | p3b_nhl_cap_event_study.csv |
| `nhl_trendadj_nfl` | -0.12 | ESTIMATED | p3b_nhl_cap_event_study.csv |
| `ns_mlb_0616` | 1.67 | ESTIMATED | p3a_balance_summary.csv |
| `ns_mlb_1726` | 2.05 | ESTIMATED | p3a_balance_summary.csv |
| `ns_nhl_9104` | 1.81 | ESTIMATED | p3a_balance_summary.csv |
| `ns_nhl_0616` | 1.50 | ESTIMATED | p3a_balance_summary.csv |
| `ns_nhl_1726` | 1.75 | ESTIMATED | p3a_balance_summary.csv |
| `exp_ns` | +0.42 | ESTIMATED | p3d_expansion_pooled.csv |
| `exp_ns_n` | 8 | ESTIMATED | p3d_expansion_pooled.csv |
| `exp_ns_exnew` | +0.14 | ESTIMATED | p3d_expansion_pooled.csv |
| `exp_ns_exnew_p` | 0.10 | ESTIMATED | p3d_expansion_pooled.csv |
| `strike94_share` | 29.4% | ESTIMATED | p3e_strike_lost_pay_by_tier.csv |
| `strike94_fa` | 74% | ESTIMATED | p3e_strike_lost_pay_by_tier.csv |
| `a_fee` | $2.5B | ASSUMED | config/assumptions.yaml |
| `a_fee_lo` | $1.5B | ASSUMED | config/assumptions.yaml |
| `a_fee_hi` | $3.5B | ASSUMED | config/assumptions.yaml |
| `a_disc` | 8% | ASSUMED | config/assumptions.yaml |
| `a_first` | 2030 | ASSUMED | config/assumptions.yaml |
| `a_fg` | 7.2% | ESTIMATED | config/assumptions.yaml |
| `a_fg_lo` | 3% | ASSUMED | config/assumptions.yaml |
| `a_fg_hi` | 11.1% | ESTIMATED | config/assumptions.yaml |
