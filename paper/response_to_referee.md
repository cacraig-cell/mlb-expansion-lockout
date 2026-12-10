# Response to the Referee

*Response to `paper/referee_report.md` (independent referee, December 2026). The referee was given only the repository and had not seen the drafting conversation. Every point is listed below, marked **FIXED** (the code or text changed), **PARTLY FIXED** or **REBUTTED** (with reasons). Numbers come from the rebuilt `outputs/tables/` and are in the paper's Appendix D ledger.*

## Summary of what changed

1. **A model fix (M4) lowered the headline.** Carryover true-ups that fell due after the horizon used to be dropped. They are now settled at the horizon. MLB's package (CF_32) now leaves both sides better off in **45.5%** of draws, down from 49.9%. The escrow variant (CFE_32) stays at 38.4%. Expansion without a cap (SQ_32) stays at 99.0%.
2. **New robustness table (M1, M3): `p4_mc_prior_specs.csv`.**
   - It covers centred revenue priors, the horizon fixed at 10, 20 and 30 years, and a participation constraint.
   - Across these, CF_32 runs from **38% to 57%**.
   - The paper now calls these shares "of an assumed parameter space", not probabilities, and rounds the headline to whole percentages.
3. **The 30-club zero-sum result and players' gains under SQ_32 are now stated as assumptions everywhere (M2).** This covers the paper, executive summary, README and LinkedIn post.
4. **All 13 inconsistencies in M6 are corrected.** "Self-enforcing" is renamed "individually rational". The historical results now report every comparator and specification.

## Major comments

**M1. The prior boxes and the horizon drive the headline. — FIXED (reframing + new analysis).**
- **New table.** Section 6.1 now has "How much the ranges matter". It uses the same seed, and its values are:

  | Specification | CF_32 both better |
  |---|---|
  | Our priors (baseline) | 46% |
  | Revenue and definition centred on the point estimates | 56% |
  | Horizon fixed at 10 years | 57% |
  | Horizon fixed at 20 years | 44% |
  | Horizon fixed at 30 years | 38% |
  | Centred revenue, horizon 20 | 53% |

- **What stays stable** across every row: no 30-club regime helps both sides, and SQ_32 does in 96–100%.
- **Language.**
  - "Coin flip", "about half of plausible worlds" and "worked … of the time" are gone from every document.
  - The abstract, introduction, conclusion, executive summary and LinkedIn post now give the rounded share together with the 38–57% range.
  - Methods says the shares are fractions of an assumed parameter space, and that the Monte Carlo error (±0.35 pp) is small next to the choice of ranges.
- **Why we did not re-centre the baseline.** The asymmetry is deliberate. The low end of the revenue range ($12.1B) is the last published league figure. The $12.9B point estimate is unaudited press reporting. The definition ratio is skewed below 1 because a contractual "baseball revenue" definition is more likely to exclude items (stadium-related income, some MLBAM lines) than to add any.
- We now say this openly and report the centred version alongside. Readers can see that centring moves the gains from owners to players: players gain in 97% of draws, owners in 59%. It does not make the package reliable for both sides.
- **The horizon** stays drawn in the baseline, for comparability with the earlier draft. It is now reported as a named sensitivity, and the config rationale calls it an evaluation choice.

**M2. The 30-club zero-sum result is an identity, and players' SQ_32 gains are assumed. — FIXED (text); one point PARTLY REBUTTED.**
- **The identity.** The paper now says plainly that league revenue is held fixed across payroll regimes, so dO = −dP in every 30-club draw, and that this "restates the assumption; it is not separate evidence".
  - We say the same in the introduction, Section 6.1, Section 8 (item 5), the conclusion, the executive summary, the README table and the LinkedIn post.
  - A new test (`tests/test_referee_fixes.py`) asserts the identity, so it cannot be mistaken for a finding.
- **SQ_32.** The paper now says players gain in every SQ_32 draw by construction, because of share preservation with φ ≥ 0.5, so the 99% is in effect owners' probability of gaining.
- **Adding a regime-to-revenue channel: partly rebutted.**
  - The only revenue channel we can discipline with our own evidence is balance → demand. Phase 3 finds the balance effects of a cap small and statistically fragile.
  - Appendix C already adds an illustrative balance-cost channel for expansion.
  - A cost-certainty or small-market-investment channel would need parameters we cannot source.
  - Instead, Section 7 now states the implication. Owners do better in the base case under SQ_32 ($2.81B) than under CF_32 ($0.71B). So if owners insist on the cap, they presumably value something the model omits. We say this is consistent with owners' own argument.

**M3. The endogenous fee and terminal value are inconsistent, and the horizon drives the owners' result. — PARTLY FIXED.**
1. **The valuation logic contradicts the Forbes calibration.**
   - **Acknowledged.** Methods, Section 6.5, the introduction and the executive summary now say that the WTP rule values a typical existing club below its Forbes value. That means it omits returns buyers evidently pay for: consumption value, tax amortisation, real estate and public subsidies. It therefore probably understates what buyers would pay.
   - **Not changed.** We kept the rule because the author specified this WTP definition. We report the exogenous $2.5B fee as the bound on the other side (57.1% for CF_32).
   - **Why not calibrate to transaction multiples?** There have been no MLB expansion sales since 1998, and recent control sales are few and not public in detail. Calibrating to them would mostly reproduce the asked fee.
2. **Bubble region (g > r in 27% of draws).**
   - **Acknowledged.** The paper (Appendix B) now states that in 27% of draws WTP would grow without bound as the horizon lengthens. It names the perpetuity-with-g < r alternative.
   - Within the fixed 20-year window, WTP is finite in every draw.
3. **Asymmetric horizon.**
   - **Acknowledged and quantified.** Section 8 item 2 now reports the base case at 30 years: the CF_32 owner package is −$11M per owner and the both-better margin is −$0.33B. The both-better share falls to 38%.
   - The stale config rationale ("Terminal value ignored (conservative for fees)") is replaced in `config/assumptions.yaml` (and so in Appendix A).
   - We did not add a terminal value for incumbents' dilution. That would need a perpetuity assumption on the national-revenue split, and the horizon table already brackets it.
4. **No participation constraint. — FIXED as a robustness check.**
   - Appendix B reports a version where expansion happens only if a buyer exists (WTP > 0) and incumbents gain; otherwise the league stays at 30 clubs.
   - CF_32 is 45.2% against 45.5% in the baseline; SQ_32 is 97.5% against 99.0%.
   - The baseline is unchanged because draws with no buyer are almost never both-better anyway. The three-quarters owner vote is the same constraint as dO > 0 at the league level.
5. **Base rate changed after results. — Acknowledged, not reversed.**
   - The author chose 7.2% (2016–25) as the base after seeing the 11.1% results. Methods now says exactly that.
   - Both rates are reported throughout (Section 6.1 table), and 11.1% gives a *higher* CF_32 share (56.2%). The change made the headline less favourable to the thesis, which is the opposite of specification search for a result.
   - The revision narrative ("Before the fee was capped…", "our previous draft") is removed from the abstract and the executive summary. Comparisons now read "with an exogenous $2.5B fee, X". The full history lives in `PROGRESS.md`.

**M4. Escrow versus carryover is driven by the lag mechanics. — FIXED (end-of-horizon truncation); main mechanism REBUTTED.**
- **The referee's claim.** The correction never feeds back into the cap and floor levels, so the players' share never settles at 50%.
- **Rebuttal: the lag rule is already a cumulative true-up.** Paying each season's gap two seasons later (`corr_t = target_{t−2} − clamp_{t−2}`) is algebraically identical to a lagged cumulative true-up of the running balance: corr_t = D_{t−2} − Σ corrections paid since. Undiscounted payments therefore equal the 50% target. The existing test `test_carryover_and_escrow_converge_to_50pct` confirms that, in the base case, the carryover share sits within 0.1 percentage point of 50% from 2032 on.
- **The real defect was truncation.** The gaps of the final two seasons were never paid, and the referee was right that this inflated the CF–CFE gap.
- **The fix.** These true-ups are now settled in the final season, discounted from their due date (`src/models/payroll_sim.py`). A new test checks that cumulative CF_32 payments equal the cumulative target within 1%.
- **Effect.** CF_32 fell from 49.9% to 45.5%. CFE_32 is unchanged at 38.4%.
- **What the remaining gap is.** It is the time value of the two-year lag, which is a real property of the design. It is larger when the revenue definition is narrow, because the gaps are then larger.
- The paper now describes it that way (Section 2, Methods and Appendix B) and no longer presents the gap as a substantive design result.

**M5. Identification and selective reporting. — FIXED.**
- **Payroll → wins.**
  - The introduction now gives the within-team estimate (1.0 win per 10%, p < 0.001) and states that none of the estimates is causal.
  - It reports the timing sensitivity: lagged 1990–2016 is 0.27 (p = 0.14); dynamic M7 is 0.50 (p = 0.002).
  - Section 6.7 adds M4 (1.3) and the CBT lag, with its own p-value.
  - The mislabelled CBT-lag figure in the introduction is gone.
  - The heading "Payroll predicts wins only weakly" becomes "associated with wins, but its causal effect is not identified".
  - The floor's wins effect is described as an assumption bounded by these estimates.
- **NHL.**
  - The paper now reports all three comparators. Against MLB, the pre-trend t is −3.6 and the trend-adjusted change is +0.77. Against the NBA, t is 0.4 and the trend-adjusted change is −0.44. Against the NFL, it is −0.12.
  - It states that 10–14 placebo years give the test little power.
  - The headline wording "the improvement predates the cap" is replaced by "inconclusive; depends on the comparison league" in the paper, executive summary, README, LinkedIn post and the Figure 10 title and caption.
  - The confusing "improved by −0.31 to −0.11" is rewritten with its sign convention explained.
- **Expansion events.**
  - The paper now says the 8 units overlap (1969 and 1998 count for both leagues) and coincide with the 1969 mound change, the DH and Coors Field, so p < 0.001 overstates precision.
  - It reports the effect excluding new clubs (+0.14, p = 0.10) and calls the decomposition a composition effect, not a causal one.
- **Bargaining.**
  - "Self-enforcing" is renamed "individually rational (IR)", with a note that it is not self-enforcement in the game-theoretic sense.
  - Methods now states the disagreement-point assumption (the expired terms resume after a one-season stoppage).
  - It also states the discount-rate inconsistency: players' PVs are at 8%, and at 15% their back-loaded gains are worth less.
  - "Robust to games lost" is replaced by "does not depend on games lost by construction".
  - We kept 8% for players' PVs so that the dP and dO columns stay comparable. We flag it rather than re-running at 15%, which would only lower CF_32's share for players.

**M6. Internal inconsistencies.**

| # | Point | Response |
|---|---|---|
| 1 | Exec summary: "players gain with or without a cap" | FIXED. Now: players gain without a cap in every draw (by assumption); under cap and floor in 65.6%, depending on the revenue definition. |
| 2 | "Revenue definition most correlated" | FIXED. After the M4 fix it does rank first on the both-better margin (0.26), ahead of franchise appreciation (0.20). The text now names both, says the measure is the margin and notes non-monotonicity. The referee's ranking came from the pre-fix tables. |
| 3 | "A longer horizon raises WTP" | FIXED. Now: a longer horizon *lowers* WTP when g < r, with the 10- and 30-year both-better margins. |
| 4 | Lagged estimate mislabelled | FIXED (see M5). |
| 5 | Base-case vs MC-median share | FIXED. New fact `s0_base` (48.7%) is used for base-case arguments; the MC median (49.4%) is labelled as such, with the reason it differs. |
| 6 | Unmodelled floor-only package claimed "within the zone" | FIXED. Sentence removed; the paper now says softer variants were *not* modelled and are natural next scenarios. |
| 7 | Three per-owner numbers | FIXED. Section 6.5 reconciles them: $23.5M base case vs SQ_30; $89M MC median vs SQ_30; $69M expansion-only gain vs CF_30. The exec summary gives the base case and the median. |
| 8 | 2026 vs 2028 dollars don't add | FIXED. The text now says both components are in 2026 dollars and WTP is their sum carried to the 2028 fee year. |
| 9 | "Owners' own opening position" | FIXED. Now "a reference point; MLB's actual proposal is cap and floor". |
| 10 | README says payroll file committed | FIXED. Removed; the README now says it is not committed. |
| 11 | LinkedIn "code reproduces everything" | FIXED. Now: "the code rebuilds every result once you supply the licensed payroll data". "Paper, data and code" becomes "Paper and code". |
| 12 | Audit overclaim | FIXED. The paper and README now say the audit checks traceability of values, not meanings, and point to this referee exchange. |
| 13 | "Improved by −0.31 to −0.11" | FIXED (see M5). |

## Minor comments

1. **Payroll source labelled SOURCED. — PARTLY FIXED.** Section 8 and the limitations now say the source website is unconfirmed, and discuss the ~4% gap to MLB's $636M/$528M as consistent with a difference in date or basis. The file is no longer redistributed. The label stays SOURCED in Appendix A because the figures are a transcription of a published tracker. Update: the author has since confirmed the source as Spotrac's MLB Luxury Tax tracker. The paper, Figure 8 and `sources.yaml` now cite it, and the file stays unpublished because Spotrac's data is proprietary.
2. **Revenue provenance and the mixed bases. — ACKNOWLEDGED.** Already flagged as ESTIMATED with a press-only provenance in `sources.yaml` and Section 4. The mixed-basis issue (Forbes revenue vs CBT payroll) is real. The non-player cost share only affects new-club operating cash flow, which is near zero in either case. Not changed.
3. **Forbes via Wikipedia. — FIXED (text).** Section 8 now says "via Wikipedia". Forbes's own pages block automated access, and we did not bypass that.
4. **Constant s0. — REBUTTED (scope).** A trended s0 would need a view on whether the 2017–26 decline continues, which is exactly what is being bargained over. A constant share is the neutral status-quo benchmark. Listed as a limitation.
5. **Players as one agent. — FIXED (text).** New limitation bullet on within-union redistribution and the union's weighting of tiers.
6. **Fee as a rent, not surplus. — FIXED (text).** Section 6.6 now says much of the surplus is a rent paid by entrants (and implicitly host cities) for access to a closed league.
7. **Liquidity overstated; owners' liquidity not modelled. — PARTLY FIXED.**
   - New limitation bullet on owners' liquidity.
   - We keep "contradicted our priors". The point is not the 18.5% pro-rata arithmetic but the *incidence*: the stipend over-covers minor leaguers and barely touches veterans. That is what H3 got wrong.
8. **Player discount rate of 15%. — ACKNOWLEDGED.** The 15% applies to the union's collective impatience, not to the stipend-protected players. At 8% the Rubinstein share is 0.50, as the referee notes, and the β range 0.3–0.7 already spans it.
9. **CAP regime: "players gain in 0.1%" is assumed. — ACKNOWLEDGED.** Cap-only has no share guarantee by design (that is MLB's distinction between the two proposals). The result is reported as a consequence of the reallocation assumption.
10. **$40K outside option for all 80 new 40-man players. — REBUTTED.** The 40-man split salary ($57–120K) applies only while on the 40-man roster. The outside option is the pay these players would earn *without* the new 40-man spots, which is ordinary AAA pay.
11. **Games-lost prior. — ACKNOWLEDGED.** The Figure 9 caption already labels the prior ASSUMED. The text now says the bands are conditional.
12. **Spurious precision. — FIXED.** Headlines are rounded to whole percentages; "95.95%" is now "96%"; the MC standard error is stated.
13. **Process language. — FIXED.** "As instructed" and "Following the author's design decision" are replaced with economic justifications. "Author decision" remains only in Appendix A's rationale column, where provenance belongs.
14. **Loaded phrasing. — FIXED.**
    - "The union's war chest" → "The MLBPA stipend". Also "strike fund" → "stipend" in the exec summary.
    - "Whose market the union exists to protect" → "the tier whose pay it compresses most".
    - "A demand for a transfer" is rewritten as a model implication paired with owners' answer.
    - The introduction now pairs the union's rejection with the commissioner's stance.
    - "Owners' property" becomes "owners can argue…", with the union's counter-argument.
15. **Owners do better with no cap. — FIXED.** Section 7 now says this explicitly and reads it as evidence that the model omits what owners value.
16. **Tier decomposition vs team-level clamp. — ACKNOWLEDGED, not changed.** The tiers are computed on the cash-salary basis from the player panel, and the clamp on the CBT basis. The bases differ by the 1.15–1.21× ratio in Section 4, and the $0.78M minimum clip removes some cuts. Documenting the reconciliation in full is left to the replication notes.
17. **Figure 12 rename and committed state. — FIXED.** The working tree is committed. The HTML and PDF are rebuilt from the same tree, and the audit STALE check verifies that the rendered paper matches a fresh render.
18. **"Owners keep 21% of fees" is a base-case figure (22% after the M4 fix). — FIXED.** The text now says "in the base case" and gives the MC per-owner distribution alongside.

## What we did not change, and why

- **The baseline priors.** Kept (M1), with the centred version reported. We say why they are skewed.
- **The WTP definition.** Kept (M3.1), because it is the author's specification. Its bias is stated, and both bounds are reported.
- **A payroll-regime revenue channel.** Not added (M2), because we cannot source its parameters; the implication is stated instead.
- **Owners' liquidity, trended s0 and full tier reconciliation.** Listed as limitations.
