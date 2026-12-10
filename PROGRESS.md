# PROGRESS.md: single source of truth
_Last updated: 2026-12-10 (final round) · Branch: `claude/mlb-expansion-lockout-model-puybhb`_

**Resuming in a new session?** Read this file first, then `paper/fact_check.md`, `DATA_ACCESS.md` and `config/*.yaml`. The network profile is the cloud environment **`mlb_expansion_cba`**, which allows MLB Stats API, Sports-Reference, Retrosheet, Wikipedia, mlb.com, NHL API and Census.

## Phase status
- [x] **P0** Fact check, environment, data access, scaffold
- [x] **P1** Literature review: `paper/literature_review.md` (~1,500 words + hypothesis-prior table), 27 verified refs in `paper/references.bib`, `paper/citation_log.md`
- [x] **P2** Data pipeline + validation: `run_all.py` (11 stages, offline rebuild ~20 s), panels in `data/processed/` (dictionary in its README), `outputs/tables/validation_report.csv` (0 FAIL), 28 tests pass
- [x] **P3** Econometrics (a)–(e): `src/models/{balance,did_nhl,payroll_wins,expansion_dilution,lockout_history,inference}.py`, 16 tables `outputs/tables/p3*.csv`, fragility summary `outputs/tables/p3_summary.md`, 35 tests pass
- [x] **P4** Models H1–H5 (`src/models/{labor_demand,payroll_sim,liquidity,owner_npv,bargaining}.py`), Monte Carlo (20k draws, seed 20261202, `src/sim/monte_carlo.py`), tornado + rank correlation (`src/sim/sensitivity.py`); summary `outputs/tables/p4_summary.md`; 61 tests pass; full offline rebuild ~2 min
- [x] **P5** Paper `paper/paper.md` → `paper.html` + `paper.pdf` (6,461-word body + appendices A–D), 13 figures `outputs/figures/fig01–13.png` (data in `outputs/figures/data/`), `EXECUTIVE_SUMMARY.md`, `LINKEDIN_POST.md` (290 words) + 6 charts `outputs/linkedin/`, README front page; number audit `src/paper/audit.py` (0 failures); 67 tests pass

## PAPER FRAMING (author decision 2026-12-09): carry into the P5 outline
- **Launch pad (author note, P4):** Art. XV(G) (the expansion clause) expired with the 2022–26 CBA. Any new deal must therefore address expansion, so frame expansion as the **launch pad** of the negotiation.
- **P4 result for the framing:**
  - Expansion creates the surplus.
  - The cap/floor is a zero-sum overlay whose sign for players depends on MLB's revenue definition.
  - Both sides gain only when MLB-defined revenue is 0.93–1.03× the $12.9B estimate.
**Lead with invariance.** Treat cap/floor + expansion **primarily as a rent-distribution question** (who captures the surplus: owners vs. players, and which player tiers), with **competitive balance as secondary**.

Outline implications:
- **Intro/Background:** open with Rottenberg/Fort–Quirk invariance → the lockout is a fight over surplus division.
- **Results order:** H1/H2/H4 (rents and distribution) → H3 (incidence) → H5 (bargaining zone) → balance evidence (Phase 3a–b) as supporting/secondary.
- **"Where the Thesis Breaks":** must address whether a floor changes on-field outcomes at all (Phase 3c payroll→wins).

## Key numbers so far (label · verification)

| Item | Value | Label |
|---|---|---|
| MLB Nov 3 2026 proposal: 2028 cap / floor (CBT payroll basis) | $258.2M / $180.2M | SOURCED · VERIFIED |
| Clubs below floor / above cap (end-2026) | 12 (+$636M) / 8 (−$528M) | SOURCED · VERIFIED (MLB's own calc) |
| Initial proposal (2027) | $245.3M / $171.2M | SOURCED · VERIFIED |
| 2026 minimum salary | $780,000 | SOURCED · VERIFIED |
| MLB 2027 minimum offer | $1.0M (2+ yrs) / $900K (<2 yrs) | SOURCED · VERIFIED |
| 2026 CBT threshold | $244M | SOURCED · VERIFIED |
| League revenue 2026 | ~$12.9B (unaudited) | ESTIMATED · PARTIAL |
| 2026 avg salary (AP) | $5.34M | SOURCED · PARTIAL |
| MLBPA stipend | ≤$225K (2027), $30K/mo Apr–Sep | SOURCED · PARTIAL |
| Expansion fee | $2.2B (Manfred 2021 lodestar) to ~$2.5–3B (reports) | SOURCED · VERIFIED/PARTIAL |
| Expansion target | 32 teams before Manfred's term ends, Jan 2029 | SOURCED · VERIFIED |

## Findings that change the brief
0. **Brief premise updated:** the base case is MLB's **carryover** true-up; **escrow** is an alternative scenario.
1. **MLB reportedly dropped escrow.** The over/underpayment true-up now happens through a carry-forward into future cap/floor levels (PARTIAL).
2. **The CBA gives the MLBPA only an "effects" reopener on expansion.** It can't veto, but it can bargain over the impacts (PARTIAL; primary text pending).
3. **40-man players optioned to the minors are locked out, while the MiLB season goes ahead.** The liquidity model adds this group.
4. **Cap/floor is measured on CBT payroll (AAV + benefits).** H2 needs CBT-basis payroll data.

## Phase 3 results (all ESTIMATED; details + fragility flags in `outputs/tables/p3_summary.md`)
**Contradicting / complicating the hypotheses (lead with these)**
- **Expansion hurts balance.** Noll-Scully rises +0.42 in the 3 seasons after 8 league expansions (placebo p<0.001).
  - ~2/3 of that is the new clubs themselves being weak; among incumbents it's +0.14–0.21 (p≈0.06–0.12, ⚠).
- **Payroll→wins is partly reverse causality.**
  - Contemporaneous, within-team (1990–2016): +10% relative payroll ≈ +1.0 win (wild-bootstrap p<0.001).
  - Lagged payroll alone: 0.27 wins (p=0.14) ⚠.
  - The floor's on-field bite is therefore between ~1 and ~4.5 wins per below-floor club.
- **The NHL cap→balance effect is not robust.**
  - Raw effect: −0.19 to −0.31.
  - Pre-trend vs. MLB: t=−3.6. Placebo-time p=0.21–0.71. The MLB-vs-NFL placebo is just as large (−0.37).
- **A stoppage's lost-game share is identical by tier** (29.5% in 1994). Incidence differences must come from liquidity buffers (P4), not from pay mechanics.

**Supporting**
- MLB balance has worsened: Noll-Scully 1.67 (2006–16) → 2.05 (2017–26).
- Hitter talent dilution is small: the SD of OPS barely moves (p 0.11–0.34). Pitcher ERA spread does widen (p≤0.02).
- The 1994–95 strike had persistent costs: next-season real salary growth was −24 log pts vs. adjacent years, worst for veteran FAs (−31). This supports H3 at the career-earnings margin.
- Short-season handling (drop / weight / G-normalize) never changes a conclusion.

**For P4 calibration**
- Floor = 0.86 × 2026 mean CBT payroll [0.81, 0.91]; cap = 1.23 × mean.
- Payroll→wins β ∈ [0.018 (lagged), 0.064 (FE)] per log-point of relative payroll.

## Phase 4 results (ESTIMATED; full detail in `outputs/tables/p4_summary.md`)
**Both better off vs. status quo (share of 20k draws):**

| Scenario | Both better |
|---|---|
| Cap+floor+32 (carryover) | **61.8%** |
| Escrow variant | 48.5% |
| Expansion without cap/floor | 99.9% |
| Any 30-club regime | **0%** (pure transfer) |

With side payments, every expansion package has positive joint surplus (100%).

**Results that contradict the hypotheses:**
- Expansion, not the cap/floor, makes the deal positive-sum.
- The 50% share is a *cut* for players in 60% of draws: the status-quo share s0 has a median of 49.4%.
- The floor adds only ~1.9 wins to each below-floor club, and Noll-Scully moves −0.02.
- Player Gini barely moves: 0.670 → 0.663.

**H3:** pay is pro-rata, and an offseason-only lockout costs no salary. The stipend over-insures 40-man minor leaguers (3–6×) and under-insures veterans (<15%).

**H4:**
- Per-owner expansion gain: +$118M (median).
- Break-even balance-related revenue loss: 6.8% of league revenue a year.
- New owners' NPV before terminal value is about −$2B per club.
- Expansion clubs needed a median 9 seasons to reach a median record.

**H5:**
- ZOPA always exists.
- The Nash split needs ~+$1B PV to players in CF_32.
- Rubinstein share at the base discount rates: 0.36.

## Publishing round (2026-12-10)
- **Payroll source confirmed:** Spotrac MLB Luxury Tax tracker. It is cited in `sources.yaml`, the paper, Figure 8 and the README. The raw CSV is never published, and rebuild steps are in `DATA_ACCESS.md`.
- **Repos:** `claude/mlb-expansion-lockout-model-puybhb` merged into `main` (private repo, no history rewrite). The public copy is https://github.com/cacraig-cell/mlb-expansion-lockout: a single clean commit, private until the author reviews it.
- **Links:** the README, LinkedIn post and LinkedIn charts point to the new repo.

## Final round (2026-12-10, after the P5 review)
**Author decisions:**
- Byline: Cullen Craig.
- Repo: private working repo https://github.com/cacraig-cell/mlb_expansion_cba; public copy https://github.com/cacraig-cell/mlb-expansion-lockout (single clean commit; private until the author reviews).
- Franchise appreciation base: 7.2% (2016–25), with 11.1% as a sensitivity.
- **Endogenous fee:** min($2.5B, buyer WTP).

**Result: the headline survives in direction but weakens.**

| | Endogenous fee (baseline) | Exogenous $2.5B (previous) |
|---|---|---|
| CF_32 both better | **45.5%** (49.9% before the referee's carryover fix) | 61.8% |
| CFE_32 both better | 38.4% | 48.5% |
| SQ_32 both better | 99.0% | 99.9% |
| 30-club regimes | 0% | 0% |

- **Buyer WTP:**
  - CF_32 median $1.64B; 90% interval $0.22–4.33B; no buyer in 2.3% of draws.
  - Base case: $1.84B under CF_32 and $2.29B under SQ_32.
  - $2.5B is rational in 28% of draws under CF_32 and 34% under SQ_32.
- **Fixed-appreciation runs:**
  - At 7.2%: CF_32 51.1%.
  - At 11.1%: CF_32 61.0% (the fee cap rarely binds).
- **Incumbent owners, base CF_32:** $0.65B ($21.8M per owner), down from $1.79B.
- **Terminal value:** the club's 2046 market value is the median 2025 Forbes value × relative revenue, compounded at g. It no longer depends on the fee, which made WTP circular.
- **Pre-publication data clean-up:**
  - Untracked: the raw payroll CSV, team-level panels, AP team comparison, Forbes/Stats API/Sports-Reference panels, and fig08's data.
  - Added: MIT `LICENSE` with a third-party carve-out, and `PUBLISHING.md` covering history and must-do items.
  - Fresh-clone test: 33 pass, 34 skip, 0 fail.
- **Payroll source:** still a placeholder after two replies, so the raw file is not redistributed.
- **Independent referee** (fresh-context subagent; recommended a major revision). Response in `paper/response_to_referee.md`. What changed:
  - **Carryover fix (M4):** true-ups due after the horizon used to be dropped; they are now settled at the horizon. CF_32 falls 49.9% → **45.5%**. CFE_32 is 38.4%, unchanged; SQ_32 99.0%, unchanged.
  - **New `p4_mc_prior_specs.csv` (M1/M3):** centred revenue priors, horizon fixed at 10/20/30 years, and a participation constraint. CF_32 spans **38–57%**; at 30 years the base-case owner package is negative (−$11M per owner).
  - **Headline reframed:** "share of assumed parameter space", rounded to whole percentages (46%). The 30-club zero-sum result and players' SQ_32 gains are stated as assumptions.
  - **Text fixes:** all 13 inconsistencies in M6 fixed; historical results reported for every comparator and specification (NHL now "inconclusive"); "self-enforcing" → "individually rational"; loaded phrasing removed.
  - **Tests:** 3 new, 70 pass. Audit: 582 facts, 0 failures.

## Phase 5 (2026-12-10)
**Author answers to the P4 questions:**
1. Payroll source: the reply was the literal placeholder "[WEBSITE NAME + URL]", so it's **still unconfirmed**. Recorded in `config/sources.yaml`, with the Spotrac printed-export note to apply if it's Spotrac.
2. Competitive-balance cost: kept as discussion plus the break-even. One illustrative appendix scenario added (1/2/3% first-season loss fading over 9 seasons). It is **not in the baseline**.
3. φ = 1 accepted as the baseline; 0.5–1.0 is kept as sensitivity.

**Fixes made before writing:**
- New-owner terminal value: the 2046 resale value compounds the fee at the Forbes 2012–25 appreciation rate of 11.1% (ESTIMATED; range 3–11.9%).
  - CF_32 base: −$2.34B without terminal value, +$1.23B with it; break-even appreciation 8.5%.
  - Monte Carlo: rational in 28% of draws, median −$0.48B. Uniform draws over 3–11.9% put the median below the base rate.
  - 2016–25 appreciation was only 7.2%.
- The Monte Carlo was rerun and **the headline is unchanged**: CF_32 61.8%, CFE_32 48.5%, SQ_32 99.9%, every 30-club regime 0%.
- Balance-cost appendix: CF_32 falls to 57.6% / 53.6% / 49.3% at 1/2/3%; SQ_32 to 91.3% at 3%.

**Build and audit:**
- Every model number in the paper and executive summary is a `{{fact}}` read from `outputs/tables` (`src/paper/facts.py`, 355 facts).
- `src/paper/audit.py` fails the run if a rendered document is stale, or if a literal number can't be traced to tables, config or the fact-check ledger.

## M2 (2026-12-09)
- **Ingested and validated** CBT payrolls, all 30 clubs × 2017–26.
- Every arithmetic identity holds to $1. Thresholds match the CBA.
- MLB's 2026 floor and cap groups are the same 12 and 8 clubs, with dollar gaps within 4%.
- CBT runs 15–21% above AP's salary basis (team median +$21–33M).
- Quirks are flagged, not fixed: the 2020 prorated tax status, and SF 2026 components.
- **H2 now runs on SOURCED CBT payroll** (the "pending M2" caveat is removed).
- **Author to supply:** the source website's name and URL for sources.yaml.

## Manual-data fill (2026-12-09, between P3 and P4; reachable hosts only, no bot walls bypassed)
- **M7 (AP), mostly filled** via ESPN reprints:
  - Exact Opening Day (OD) averages for 2017–19 and 2021–26. 2024 is rounded ($4.98M). 2020 is prorated and flagged.
  - AP player counts.
  - MLBPA season-end averages, 2017–19 and 2024.
  - **30-team tables** for 2021 OD, 2023 OD and 2024 final (MLB-finalized, $5.158B).
- **M5 (CBA), resolved:**
  - Art. XV(G) text is VERIFIED: up to 2 clubs, and the union may reopen "solely" over effects, with no veto.
  - The Uniform Player's Contract pays salary semi-monthly **in season only**, so an offseason lockout withholds no salary (H3).
  - The PDF comes from a GitHub mirror, cross-checked against minimum-salary and CBT terms.
- **M3 (Forbes), partial:** values for seasons 2012–22 and 2025 come from Wikipedia citing Forbes. Revenue and operating income are MISSING, as are seasons 2023–24.
- **Payroll-bias correction:** vs. AP team tables, the reconstruction is unbiased by payroll level (bottom-10 ratio 1.02–1.12, team MAPE 9–11%). The earlier floor-team under-coverage was mostly the CBT-vs-salary **basis** gap.
- **Still manual:** M2 (CBT payrolls 2017–26: author uploading), M3 (revenue/OI for all years; values for 2023–24), M6 (optional FanGraphs).

## Data status (after P2)
**Panels.**
- `team_season.csv`: 1,088 MLB team-seasons 1990–2026. Zero nulls in results/payroll/market.
- `player_season.csv`: 46.9K player-seasons (local only).
- `other_leagues_team_season.csv`: NHL/NBA 1991–2026, NFL 1999–2025.
- AAA 2021–26 stats; 40-man snapshots (mid-2025, mid-2026, lockout day).

**Validation highlights.**
- Lahman vs. Stats API wins agree on 938/938 team-seasons.
- Playoff counts and champions are correct in every season.
- 2026 WS champion: Brewers.

**Payroll (biggest data risk), by period.**
- **1990–2016:** Lahman (SOURCED). The B-Ref reconstruction reproduces Lahman league totals at **95–103%**, which validates the method.
- **2017–2026:** B-Ref reconstruction + minimum-salary imputation for players with no salary (ESTIMATED), with per-team `payroll_coverage` and `payroll_rel_unc`. League totals run 98–107% of AP opening-day totals.
- **⚠ Team-level bias:** B-Ref lacks most pre-arb/arb salaries after 2016, so low-payroll teams are under-covered. **2026 vs. MLB's CBT-basis totals:** floor teams 72%, cap teams 81% (min-imputed). Part of the gap is basis (AAV + benefits).
  - **→ P4 will calibrate the 2026 payroll simulation to MLB's SOURCED group aggregates** ($1,526M for the 12 floor teams; $2,594M for the 8 cap teams).
  - **→ M2 was decisive for H2: received and validated 2026-12-09; H2 now uses SOURCED CBT payroll.**

**M2 drop-in.**
- Put CSVs in `data/raw/payrolls/` or `data/manual/`; `run_all.py` auto-detects them, relabels them SOURCED, and updates coverage (tested).
- Formats: `data/manual/README.md`.

**Stats API.**
- 40-man by date: yes. ~300–320 "Reassigned to Minors" 40-man players at midseason = the H3 4th player type.
- AAA rosters/stats: yes.
- Service time: **no** (proxy = prior MLB seasons, ESTIMATED).

**Still manual (author, later):** M3 Forbes revenue/OI for years other than 2025 + 2023–24 values; M2 source name/URL. M2, M5, M7 resolved 2026-12-09.

## Decisions made (author, 2026-12-09)
- Baseline: fee $2.5B [$1.5–3.5B], first season 2030, owner discount rate 8%, Nash β = 0.5.
- Phase 4 sensitivity: β ∈ [0.3, 0.7], discount rate ∈ [6%, 12%].
- MLB's other 2027 offers (a $1M minimum, earlier free agency, etc.) are **held fixed** across scenarios. Recorded as ASSUMED.
- Revenue true-up: **carryover = base case**, escrow = alternative scenario.

## Literature-review takeaways (P1)
- **Invariance** (Rottenberg 1956; Fort & Quirk 1995): the cap/floor fight is mainly distributive. Phase 3c (payroll→wins) tests whether a floor has on-field bite.
- **Floors** (Dietl, Lang & Rathke 2011): on their own, floors raise talent costs and cut profits. Paired with revenue sharing, as MLB proposes, they raise balance. The H2 prior is ambiguous.
- **NHL 2005 cap:** balance rose on all measures (York & Miree 2018), and salaries fell once without a trend change (Depken & Lureman 2018). Identification is weak (one treated league).
- **Expansion:** reduced balance in MLB 1950–2004 (Quinn & Bursik 2007). The labor-pool-growth counterweight comes from Schmidt & Berri 2003 and Gould 1996.
- **Gap:** no verified peer-reviewed study of lockout/strike incidence by player tier. H3 is a genuine contribution.
- **Corrections caught:** Scully (1974) is AER 64(6), not 64(5). The Noll–Scully ratio origin is not yet verified, so it isn't attributed.

## Open questions
- None blocking.
- Note for P3c (payroll→wins): use the Lahman era (1990–2016) as the primary estimation sample (SOURCED payroll), and 2017–26 as robustness with `payroll_rel_unc` weights.

## Next step
Done, pending the author's final review. The hand steps before going public are in `PUBLISHING.md`:
1. Git history still contains the untracked third-party files. Publish a fresh single-commit repo, or rewrite history.
2. Confirm the payroll source.
3. Read the referee report and response.
4. Choose the branch to publish.

## Log
- 2026-12-10 Publishing: Spotrac source confirmed; merged to main; clean public copy pushed to mlb-expansion-lockout.
- 2026-12-10 Final round: endogenous fee (WTP), base g 7.2%; referee report + response (carryover settlement fix, prior-spec table); CF_32 both-better 45.5% (38–57% across specs; was 61.8% with exogenous fee); data untracked for publication; MIT licence; disclaimer.
- 2026-12-10 P5: terminal value + balance-cost appendix; MC rerun (headline unchanged); 13 figures, paper (HTML+PDF), exec summary, LinkedIn post + 6 charts, README; number audit 0 failures; 67 tests.
- 2026-12-09 M2 + P4: CBT payrolls validated; H1–H5 models, 20k-draw Monte Carlo, tornado; both-better 61.8% (CF_32), 0% without expansion.
- 2026-12-09 M-fill: AP averages + 3 team tables (ESPN reprints), CBA Art. XV(G) + UPC pay schedule verified, Forbes values via Wikipedia; payroll team-level validation vs. AP.
- 2026-12-09 P3: balance, NHL cap event study + synth + placebos, payroll→wins (wild cluster bootstrap), expansion dilution (8 events, placebo years), stoppage incidence by tier; p3_summary.md with fragility flags.
- 2026-12-09 P2: pipeline + validation; payroll coverage protocol; M2 auto-pickup; invariance-first framing recorded.
- 2026-12-09 P1: decisions recorded; Lahman + CPI resolved via GitHub mirrors; lit review + 27 verified refs.
- 2026-12-09 P0: plan approved; environment created; facts verified; access tested; scaffold, tests (5 pass), DATA_ACCESS.md, fact_check.md.
