# Referee Report

**Manuscript:** "Expansion as the Launch Pad: Can a 32-Team MLB With a Salary Cap and Floor Leave Both Owners and Players Better Off?" (working paper, December 2026)
**Materials reviewed:** `paper/paper.md` and its template, `EXECUTIVE_SUMMARY.md`, `README.md`, `LINKEDIN_POST.md`, `src/`, `config/`, `outputs/tables/`, and the Monte Carlo draws file `data/processed/p4_mc_draws.csv.gz`. Every check below was a read-only recomputation. I made no changes to any repository file except this one.

## Summary and recommendation

The paper asks a good question: does any package of expansion and payroll rules leave both MLB owners and the MLBPA better off than the status quo? The engineering is unusually careful. Numbers are templated from output tables, labels are explicit, there is a "Where the Thesis Breaks" section, and the code is readable. But most of the headline results are properties of the accounting, not findings:

- "30-club regimes are pure transfers" is an identity.
- "Expansion with no cap helps both sides 99%" is close to assumed on the players' side.
- "MLB's package is a coin flip" is very sensitive to evaluation choices that the paper treats as uncertainty about the world: the asymmetric prior boxes, the horizon, and the carryover lag mechanics.

The new endogenous-fee/WTP block uses a valuation logic that conflicts with the Forbes market values it is calibrated to. It also lets expansion happen when no buyer exists. The historical econometrics is reported selectively in places. Several statements in the paper, executive summary, README and LinkedIn post are not supported by the output tables, and one claim is the opposite of what the tables say. The number audit checks values, not meanings, so it cannot catch these errors.

**Recommendation: Major revision.** The paper could become a useful policy-simulation piece if it reframes its probabilities as sensitivity shares over assumed ranges, fixes the structural problems in comments M1–M5, and corrects the inconsistencies listed in M6.

---

## MAJOR comments (ranked by severity)

### M1. The "coin flip" and the other headline probabilities come from asymmetric, arbitrary prior boxes and from mixing evaluation choices into "uncertainty"

*Where:* `paper.md:14, 26, 37, 174`; `EXECUTIVE_SUMMARY.md:11, 16`; `LINKEDIN_POST.md` takeaways 1 and 3; `config/assumptions.yaml` ranges; `src/sim/params.py:draws`.

**Asymmetric revenue priors.** Both revenue priors are lopsided around the paper's own point estimates:

- League revenue is drawn U(12.1, 13.3) around a $12.9B point. The lower bound is the 2024 figure (`sources.yaml: league_revenue_2024`), not a 2026 figure.
- The revenue-definition ratio is drawn U(0.90, 1.05) around 1.0.

As a result, the Monte Carlo median of today's player share is 49.4%, while the base case is 48.7% (`p4_payroll_paths_base.csv`: 6.28/12.9). The base case itself is a raise for players: CF_30 dP = +$1.91B. The Monte Carlo median is a cut: -$0.41B.

I recomputed P(50/50 is a raise) = P(0.5·R·ratio > $6.28B):

| Priors | P(50/50 is a raise) |
|---|---|
| Paper's priors | 40.2% (matches the paper) |
| Symmetric around the paper's point estimates: R ~ U(12.5, 13.3), ratio ~ U(0.95, 1.05) | 75.8% |

With those symmetric revenue priors, a 3,000-draw rerun gives P(both better) of 57.7% for CF_32 and 52.8% for CFE_32, against 49.7% and 38.5% under the paper's priors on the same draws.

**Horizon drawn as if it were uncertain.** The horizon is drawn uniform on 10–30 years, but it is an evaluation choice, not a state of the world. CF_32 both-better falls monotonically with the horizon: 62.8% at 10–14 years, 51.8% at 15–19, 46.0% at 20–24 and 40.8% at 25–30 (my tabulation of the draws). With the horizon fixed at 30, CF_32 is 38.6%.

**Consequence.** The "49.9%" headline can be moved anywhere from about 39% to about 63% by defensible choices, yet it is reported to one decimal place and described as "about half of plausible worlds" (`paper.md:26`) and "worked for both sides only 49.9% of the time" (`EXECUTIVE_SUMMARY.md:11`). These are shares of a box of mostly ASSUMED uniform ranges, not probabilities of real-world outcomes.

**Fix:**
- Call them "share of the assumed parameter space".
- Center the ranges on the point estimates, or justify each asymmetry.
- Report the horizon as a named sensitivity rather than a drawn parameter.
- Present headline results as ranges across prior specifications.
- Drop the decimal place.

### M2. The 30-club zero-sum result is an accounting identity, and SQ_32 player gains are assumed

*Where:* `paper.md:24, 134`; `EXECUTIVE_SUMMARY.md:10`; `src/models/owner_npv.py:37–53`; `src/models/payroll_sim.py:91–110`.

**30 clubs.** League revenue `R30` is the same in every regime. For n = 30, `dO = labor = -(Pinc - ref.Pinc)` and `dP = P - ref.P` with `Pinc = P`. So `dO ≡ -dP` holds by construction: the maximum |dP + dO| across all 20,000 draws is exactly 0.0 for both CF_30 and CAP_30. "None of 20,000 draws" is therefore not evidence. It restates the assumption that payroll rules cannot affect revenue (balance, demand, cost certainty, small-market investment), the timing of costs, or deadweight loss. Ironically, the paper's own floor-wins and Noll–Scully results are never allowed to feed back into revenue.

**32 clubs, no cap.** Players' SQ_32 gain is `s0·φ·(new clubs' revenue) − AAA outside option`, with φ ≥ 0.5. The minimum SQ_32 dP across draws is +$147M, so players gain in 100.0% of draws by construction. The "99.0%" is really the owners' probability.

**Fix:** state plainly that the 30-club result is an assumption ("we assume revenue is invariant to payroll regime"). Add at least one channel through which the regime affects revenue, such as the paper's own payroll→wins→demand link. Explain that player gains under SQ_32 follow from the share-preservation assumption.

### M3. The endogenous fee and terminal value are internally inconsistent, and the horizon drives the owners' result

*Where:* `paper.md:111, 208–210, 350`; `src/models/owner_npv.py:40–48, 73–79`; `config/assumptions.yaml` (franchise_appreciation, endogenous_fee, horizon).

1. **The valuation logic contradicts its calibration target.** WTP is the PV of operating cash flow plus resale value in 2046, where the resale value is the Forbes median value ($2.25B) compounded at g and discounted at r = 8%. With OCF ≈ 0 and g < r, this rule values every existing franchise below its Forbes value (median operating income is $24M against a $2.25B value). If the rule is right, the market overprices all 30 clubs. If the market is right, the rule omits what buyers actually pay for: consumption value, tax amortization, real-estate development, public stadium subsidies, and a lower cost of capital for the marginal billionaire bidder. The finding that "buyers would pay at most $1.84B" depends entirely on this unresolved inconsistency.
2. **Bubble region.** In 27% of draws g > r, so WTP is unbounded as the horizon grows: the transversality condition fails.
3. **Asymmetric horizon.** The buyer is valued to infinity through the resale price, but incumbents' central-revenue dilution and players' gains are cut off at 2046. Expansion is permanent, so the truncation flatters incumbents, who receive the fee up front and bear the dilution forever. In the base-case tornado (`p4_tornado.csv`), a 30-year horizon turns the CF_32 owner package negative (−$12M per owner; both-margin −$359M). Section 8 never mentions this. The config rationale still says "Terminal value ignored (conservative for fees)" (`paper.md:318`, `assumptions.yaml:109`), which is now stale and wrong in direction.
4. **No participation constraint.** If WTP ≤ 0, the code sets the fee to 0 but the new clubs still play, dilute revenue and hire players (2.3% of CF_32 draws). Expansion is also imposed in the roughly 20% of draws where incumbents lose (owners gain in only 79.8% of CF_32 draws), although a three-quarters owner vote would not approve it.
5. **Base rate changed after results.** The base appreciation rate moved from 11.1% to 7.2% in the uncommitted working tree ("author decision 2026-12-10"). The paper also narrates its own revision history ("Before the fee was capped…", `paper.md:14, 27`; `EXECUTIVE_SUMMARY.md:12`). Readers will read this as specification search.

**Fix:**
- Value buyers and incumbents over the same horizon, or use a perpetuity with g < r imposed.
- Calibrate WTP to observed transaction multiples, or add the omitted return components.
- Drop expansion when WTP ≤ 0 or when incumbents' dO < 0.
- Move the revision narrative into a changelog.

### M4. Escrow versus carryover differs because of the lag mechanics, not the mechanism

*Where:* `paper.md:48, 140, 347`; `src/models/payroll_sim.py:134–145`.

The carryover correction adds only the gap from two years earlier. It never feeds back into the cap and floor levels, so the clamped payroll diverges from target again every year. In steady state, P_t ≈ target_{t−2} + clamp_{t−2}·((1+g)² − 1), so players' share never converges to 50%. Corrections from 2045–46 are also dropped at the end of the horizon.

The base-case CF−CFE gap is small ($123M, concentrated in 2028–31). In the Monte Carlo the median gap is $682M, and it rises to $1.35B when the revenue ratio is in 0.90–0.95: the narrower the definition, the more carryover overpays players relative to the 50% target. The paper says the difference "matters mostly for timing and liquidity" (`paper.md:48`) but then reports 49.9% against 38.4% as a substantive design result.

**Fix:** model carryover as an adjustment to next period's cap and floor, carry the true-up past the horizon (or settle it at the end), and re-report.

### M5. Identification: the historical evidence is reported selectively, and the bargaining layer is mislabeled

*Where:* `paper.md:33, 34, 223, 225, 229`; `p3c_payroll_wins.csv`; `p3b_nhl_cap_event_study.csv`; `p3d_expansion_pooled.csv`; `src/models/bargaining.py`.

**Payroll→wins.** The introduction's "with lagged payroll, the effect is −0.24 wins per 10% (p = 0.63)" (`paper.md:33`) is the 2017–26 CBT-lagged regression (R7, N = 270). The 1990–2016 lagged estimate is +0.27 (p = 0.14), and the paper itself reports it at line 223. The dynamic specification M7 (0.50 wins, p = 0.002) and current+lag M4 (1.33, p < 0.001) are never mentioned. Calling a within-team elasticity of about 1 win per 10% payroll (p < 0.001) "only weakly" predictive is spin. Lagging payroll does not identify a causal effect either: payroll is chosen on expected wins. None of these estimates is causal, and the floor's wins effect (a uniform prior between M3 and M2) should be labeled an assumption.

**NHL.** The pre-trend (t = −3.6) and the sign reversal (+0.77) hold only against MLB. Against the NBA, the pre-trend t is 0.39 and the trend-adjusted effect is −0.44, an improvement. Against the NFL it is −0.12. With 10–14 placebo years, the permutation test cannot reject anything (minimum attainable p is about 0.07–0.10). "Not distinguishable" means no power; it is not evidence of no effect. The headline "the NHL's improvement had started before the cap" (`EXECUTIVE_SUMMARY.md:22`, `README.md:58`, `LINKEDIN_POST.md` takeaway 4) picks one comparator out of three. Extrapolating a linear 13-year pre-trend 21 years forward is also not credible.

**Expansion.** The "8 events" include overlapping league units (1969 AL, NL and MLB; 1998 AL, NL and MLB), so the placebo p < 0.001 overstates precision. "Most of that comes from new clubs being weak" is a decomposition, not a causal statement. The code docstring concedes confounding (the 1969 mound, the 1973 DH, Coors Field); the paper should say so where it states the result.

**Bargaining.** "Self-enforcing" in the paper means individual rationality against disagreement. It is not self-enforcement in the game-theoretic sense; rename it. The disagreement point assumes the expired CBA resumes forever after a one-season lockout. That is a strong assumption, given that the paper itself says the agreement has lapsed. Players' PVs use the owners' 8% discount rate, while the Rubinstein check gives players a 15% rate. If players discount at 15%, their back-loaded expansion gains (from 2030) shrink sharply relative to the 2027 lockout losses. Finally, "the ranking is robust to how many games are lost" (`paper.md:158`) holds by construction, because games lost never enter dP or dO against SQ_30.

### M6. Internal inconsistencies and unsupported claims

1. **`EXECUTIVE_SUMMARY.md:30`:** "*Players* gain from expansion with or without a cap." This is false per `p4_mc_summary.csv`: CAP_32 players gain in 0.1% of draws, and CF_32 in 70.1%.
2. **`paper.md:174`:** "The revenue definition is the input most correlated with whether both sides gain (Spearman 0.20)." `p4_rank_correlation.csv` ranks franchise appreciation (0.222) and horizon (−0.203) at least as high (rev_def is 0.201). This text dates from before the fee was endogenized.
3. **`paper.md:350`:** "a longer horizon raises WTP when appreciation is close to the discount rate." The base case shows the opposite (WTP $2.10B at 10 years, $1.84B at 20, $1.62B at 30), and so does the Monte Carlo (median CF_32 WTP $1.90B at 10–14 years, $1.34B at 25–30).
4. **`paper.md:33`:** the lagged estimate is mislabeled (see M5). It conflicts with `paper.md:223`.
5. **`paper.md:235`:** "a guaranteed 50% share sits above today's 49.4%" explains a base-case number with a Monte Carlo median. The base-case share is 48.7%.
6. **`paper.md:237`:** "A package with expansion, an auditable revenue definition, and a floor … without the cap binding hard on stars is within the zone in most of our simulations." No such scenario exists (`SCEN` has 8 entries, none floor-only or soft-cap). This claim is unbacked.
7. **Per-owner gain under MLB's package.** The paper reports three different numbers without reconciling them: $21.8M (base case, `paper.md:204`, `EXECUTIVE_SUMMARY.md:17`), $67M (median expansion gain against CF_30, `paper.md:210`) and $82M (MC median against SQ_30, ledger `cf_32_perowner50`). The executive summary uses the smallest.
8. **`paper.md:208`:** the components "−$0.19B" and "$1.77B PV" are in 2026 dollars, while "$1.84B" is in 2028 fee-year dollars. They do not add up as written (−0.19 + 1.77 = 1.58). This conflicts with the units statement at `paper.md:10`.
9. **`paper.md:143`:** cap-only with 30 clubs is called "the owners' own opening position". MLB's proposal is cap *and* floor (`paper.md:46`). The same framing appears at `README.md:3`.
10. **`README.md:52`:** "The author-supplied luxury-tax payroll file is committed at the author's request." This contradicts `README.md:57, 64`, the modified `.gitignore` (which now ignores `data/raw/payrolls/` and `cbt_payroll.csv`) and `sources.yaml: m2_cbt_payrolls.author_answer_2026_12_10b` ("NOT committed").
11. **`LINKEDIN_POST.md` (line "Every number … the code reproduces everything"):** this is false while the payroll file, team panels and Forbes extract are not distributed.
12. **`paper.md:10`:** "`audit.py` fails the build if any number here disagrees with the output tables." By its own docstring the audit "matches values, not meanings". Items 1–6 all pass it. Soften the claim, or add semantic checks for the key sentences.
13. **`paper.md:225`:** "improved by −0.31 to −0.11" combines a double negative with a range built from the extreme comparator columns.

---

## MINOR comments

1. **Unconfirmed payroll source labeled SOURCED (`paper.md:76`, Appendix A).** The author twice replied to the source question with a literal placeholder (`sources.yaml:236–237`). Until the source is confirmed, label the file "transcribed, source unverified" and treat its reliability as an open limitation. The external validation (r = 0.97–0.98 against AP; same 12/8 club split as MLB) is good, but the $662M/$508M gaps differ from MLB's $636M/$528M by about 4%. Discuss why.
2. **Revenue provenance.** The $12.9B figure was "seen via search summaries only" (`sources.yaml:123`), yet it anchors the paper's most important input. Report the primary article and the definition it uses (gross or net of revenue sharing, postseason, MLBAM, local media). Forbes revenue is a different concept (net of stadium-debt-related revenue and revenue sharing in Forbes' methodology), so the "0.96x" comparison and the 50% non-player cost share, computed as Forbes revenue minus Forbes operating income minus *CBT* payroll, mix three bases.
3. **Forbes via Wikipedia** is a secondary transcription of proprietary estimates. Cite the Forbes lists directly and note the known valuation errors.
4. **Constant s0 under the status quo for 20 years** (`assumptions.yaml: sq_player_share`) drives every comparison. Each side's economists will contest it: the union will cite the falling payroll share since 2017, and owners will cite payroll growth. Show the 2017–26 trend and test a trended s0.
5. **Players as one agent.** The union's objective is aggregate PV, but the tier results (stars −11%, mid-tier FA +14%) show a cap redistributes *within* the union. Discuss the median voter in the union or the distribution of welfare across tiers, rather than aggregate dollars only.
6. **Fee as surplus.** Much of expansion's "surplus" is a transfer from a third party (buyers, and implicitly host-city subsidies), extracted through the league's market power. "Expansion creates the surplus" should say "expansion extracts rents from entrants". The welfare framing matters for antitrust-aware readers.
7. **Liquidity (H3).** The results rest on four assumed balance sheets and tax brackets "recalled rather than fetched". "Contradicted our priors" (`paper.md:35–36`) overstates what is arithmetic: pro-rata pay loss is 30/162 = 18.5% by definition, and stipend coverage is a ratio of assumed numbers. Owners' liquidity (debt-service rule, regional sports network losses) is not modeled at all, so only one side's impatience is represented. That asymmetry favors owners in the Rubinstein calculation.
8. **Player discount rate (15%)** is justified by liquidity constraints, but the paper's own H3 says the stipend protects the constrained players and veterans have large buffers. Reconcile this, or use 8%, which gives a Rubinstein share of 0.50.
9. **Cap-only (CAP) regime.** Its losses come from shed payroll times (1 − realloc). There is no share guarantee and no demand response, so "players gain in 0.1%" is again assumed.
10. **Outside option for new jobs.** $40K of AAA pay is subtracted for all 80 new 40-man players, although the 40-man split salary in the config is $57–120K.
11. **Games-lost prior** (35/25/20/20) is subjective. Fig. 9's per-band results are conditional and should not be read as forecasts.
12. **Precision.** "95.95%" (`paper.md:210`) and "100.0%" imply accuracy the model cannot have. Monte Carlo standard error is about ±0.35 pp; prior uncertainty is an order of magnitude larger.
13. **Process language** ("As instructed", `paper.md:360`; "Following the author's design decision", `paper.md:48`; "approved by author" in Appendix A) does not belong in a journal manuscript. Replace it with economic justifications.
14. **Loaded or asymmetric phrasing:**
    - "The union's war chest" (`paper.md:52`) should be "the MLBPA stipend".
    - "whose market the union exists to protect" (`paper.md:260`) characterizes the union's purpose.
    - "For owners, insisting on a cap without expansion is a demand for a transfer" (`paper.md:237`) is the model's assumption presented as a verdict.
    - "the proposal … the union has rejected outright" (`paper.md:18`) is not paired with owners' equally categorical stance until Section 2.
    - Treating fees as "owners' property" (`paper.md:258`) is presented without the counter-view.
15. **Owners' own interests.** In the base case, owners do better with expansion and *no* cap (SQ_32 $2.81B against CF_32 $0.65B). An MLB economist will read this as evidence that the model omits what owners value: cost certainty, balance-driven demand and the trend in small-market viability. Say so explicitly, rather than implying that owners are bargaining against their own interest.
16. **Tier decomposition.** The tier changes (−$199M, +$242M, +$35M; net +$78M) do not obviously reconcile with the team-level clamp (+$662M / −$508M on the CBT basis). Document the basis conversion and the effect of the $0.78M minimum clip in `_apply_delta`.
17. **Figure 12** was renamed in the working tree (`fig12_new_owner_npv.png` deleted, `fig12_buyer_wtp.png` added). Confirm that the committed HTML and PDF match. The paper's outputs, config and code all sit in uncommitted changes against HEAD (`c48f658`), so the replication package is not at a tagged state.
18. **Section 6.5:** "owners keep only 21% of the fees" is the base case. Give the Monte Carlo distribution alongside it.

---

*Overall:* the infrastructure is better than most working papers in this area. The economics, however, presents assumptions as findings and assumed-range shares as probabilities. Fix M1–M4 before the headline numbers can be trusted, and M6 before any public communication.
