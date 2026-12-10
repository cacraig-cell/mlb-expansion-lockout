# Phase 0 Fact Check (as of 2026-12-09)

Each line carries a verification level:
- **VERIFIED**: we read the page text directly.
- **PARTIAL**: seen only in search-result summaries, because the page blocks automated reads, or from secondary outlets.
- **UNVERIFIED / CONTRADICTED**: the project brief's claim couldn't be confirmed, or the evidence says otherwise.

The full ledger, with URLs and verbatim quotes, is in `config/sources.yaml`.

## Corrections to the project brief (read first)

1. **Escrow has reportedly been dropped.** The brief describes "escrow tied to players' 50% share of defined revenue." Since then, ESPN, AP/ABC and Front Office Sports have reported that MLB **dropped the individual-contract escrow**. Under the replacement, any aggregate over- or under-payment relative to the 50% share is **carried forward into future cap and floor calculations**, with up to a 2-year revenue lag. [PARTIAL]
   - *Modelling consequence:* players' revenue-share risk shows up as future cap/floor adjustments, not in-season withholding. That softens the liquidity channel of the cap proposal itself.
   - **Premise update (author decision 2026-12-09):** the paper's **base case is MLB's carryover mechanism**. **Escrow is modelled as an alternative scenario** (`config/assumptions.yaml: scenarios.revenue_trueup_mechanism`, `escrow_withholding_rate`). The paper's framing will say "a 50% revenue guarantee enforced by carry-forward adjustments to future cap/floor levels" rather than "escrow."
2. **The ~$12.9B revenue figure is reported, but unaudited.** Several outlets attribute it to AP, and the Deseret News attributes it to clubs' Financial Information Questionnaires. Forbes reports 2026 revenue +3.2% vs. 2025. Fitch notes local media revenue is down $575M since 2023. [PARTIAL]
   - We treat it as **ESTIMATED**, with a range of $12.1B (the 2024 reported figure) to $13.3B (a figure reported by Yahoo).
3. **The cap/floor figures were revised, not new.** The initial proposal (dated May 2026 by Wikipedia; MLB.com explainer July 31, 2026) was a **$245.3M cap / $171.2M floor for 2027**. The Nov 3 revision raised them to **$258.2M / $180.2M and delayed the start to 2028**. [VERIFIED, MLB.com]

## Confirmed facts

| Item | Finding | Level |
|---|---|---|
| Lockout start | 12:01 a.m. ET, Dec 2, 2026, by unanimous owner vote; 10th work stoppage since 1972 | VERIFIED (Wikipedia citing AP/BBC) |
| Nov 3, 2026 MLB proposal | 2028 cap **$258.2M**, floor **$180.2M**, measured on **CBT payroll** (AAV + benefits). Status quo CBT and revenue sharing for 2027. 50/50 split of baseball revenue plus centralized media from 2028 | VERIFIED (MLB.com, published 2026-11-04 00:33 UTC) |
| Clubs affected (end-of-2026 payrolls) | 12 clubs must add **$636M** to reach the floor; 8 clubs must cut **$528M** to reach the cap | VERIFIED (MLB.com; league's own calculation) |
| Floor phase-in | 90% of floor ($162.18M) allowed in 2028, with the full floor averaged over 3 years | PARTIAL (AP via WTAE/MPR) |
| 2026 minimum salary | **$780,000** | VERIFIED (MLB.com) |
| MLB 2027 offer | Minimum $1.0M (2+ yrs service) and $900K (<2 yrs) plus ≥$100K pre-arb bonus; pre-arb pool $50M→$65M; 2026 CBT proceeds paid out as a service bonus ($285K for a full year) | VERIFIED (MLB.com) |
| CBT thresholds | 2022 $230M, 2023 $233M, 2024 $237M, 2025 $241M, **2026 $244M**. Base rates 20/30/50%; surcharges 12% ($20–40M over), 42.5%/45% ($40–60M over), 60% ($60M+ over) | VERIFIED (MLB.com glossary) |
| 2026 payrolls | AP: average salary a record **$5.34M** (+3.4%); Mets highest (~$358M); 942 players counted. **30-team table not yet retrieved** | PARTIAL |
| Payroll disparity | MLB: top-to-bottom gap >$400M; 2025 Dodgers' payroll >7× the Marlins' | VERIFIED (MLB.com; interested party) |
| Revenue growth | Manfred: "Since 2003, revenues have grown $9.2 billion" | VERIFIED (MLB.com) |
| CBA expansion clause | A short "Future Expansion" section in the 2022–26 Basic Agreement. Owners must notify the MLBPA; the union may reopen the agreement **only as to effects on players**, on 10 days' written notice | PARTIAL (Forbes/Maury Brown 2023, via search). **Primary text not read** (manual item M5) |
| Expansion timeline | Manfred hopes to reach 32 teams before his term ends in **January 2029**. Expansion was conditioned on a Rays stadium deal, which Wikipedia reports was later reached with Tampa | VERIFIED (Wikipedia) |
| Candidate cities | Salt Lake City and Nashville reported as front-runners. Also named: Portland, Montreal, Charlotte, Raleigh, Orlando, Austin, Sacramento, Vancouver | List VERIFIED; front-runner status PARTIAL |
| Expansion fee | Manfred's 2021 "lodestar" was the average franchise value, **$2.2B** (Sportico). Passan estimates **~$2.5B**; insiders float **$3B** | $2.2B VERIFIED; others PARTIAL |
| MLBPA stipend | Opt-in, up to **$225K** in 2027: ~$15K/month Jan–Mar, then **$30K/month Apr–Sep**. A union memo says reserves can fund stipends **through 2028**, but the board reconvenes if there's no deal by end-Sep 2027. Reported union assets conflict ($519M vs. $415M). Many veterans reportedly not opting in | PARTIAL (ESPN/MLBTR/The Athletic via search) |
| MiLB | Separate MiLB CBA, expiring after 2027; MiLB season goes ahead. **MiLB players on 40-man rosters are locked out** | VERIFIED (Wikipedia) |
| Latest news (Dec 8–9) | First post-lockout bargaining session **Thu Dec 10** at the commissioner's office, with another planned for Dec 17. MLB portion of the Winter Meetings canceled. Manfred: owners won't ratify a deal without a cap and floor. MLBPA (interim ED Bruce Meyer) rejects any cap | PARTIAL (AP/WaPo via search); stance VERIFIED (MLB.com 2026-11-19) |
| Context | Owners also propose a 154-game season by 2029 and earlier free agency (5 years for age-30 players). Wikipedia reports the 2026 World Series was **Brewers vs. Rays**, two low-payroll clubs; the union uses this in its argument. Wikipedia also reports >$3.1B in free-agent contracts signed before the lockout | VERIFIED (MLB.com, Wikipedia) |

## Implications for the research design
- **H2:** the cap/floor binds on **CBT payroll** (AAV basis), not cash payroll. The payroll data has to be on the CBT basis, or the gap has to be documented.
- **H3:** 40-man players optioned to AAA lose MiLB pay during the lockout. They belong in the liquidity model as a fourth representative player.
- **H4:** the clause gives the MLBPA only an *effects* reopener. The union can't block expansion through the CBA, but it can bargain over its effects. That shapes how we model expansion as a bargaining chip.
- **H5:** MLB's offer bundles a higher minimum salary and earlier free agency. "Cap-only" vs. "cap+floor" scenarios should hold those non-cap items fixed, so comparisons stay apples to apples.
- **Data:** all league-provided numbers (MLB.com) come from an interested party. We use them as stated, flag them, and cross-check against independent data wherever we can.
