# Expansion as the Launch Pad: MLB's 2026–27 Lockout, a Salary Cap and Floor, and a 32-Team League

**Question.** Owners locked players out on Dec 2, 2026. Their offer is a $258.2M salary cap and a $180.2M floor from 2028, with players guaranteed 50% of revenue. Could that offer, paired with expansion from 30 to 32 teams, leave **both** owners and players better off than (a) today's luxury-tax system or (b) a cap-only deal?

**Headline finding.** Expansion, not the cap, creates gains for both sides, and the cap and floor mainly decide how those gains are split. But MLB's actual package (cap, floor and expansion) leaves both sides better off in fewer than half of simulations, **{{cf_32_both_r}}**. Depending on how the uncertain inputs' ranges and the horizon are set, it is {{ps_cf_32_min}}–{{ps_cf_32_max}}. These are shares of an assumed parameter space, not forecasts. The reason is that buyers would not rationally pay the reported $2.5B expansion fee at recent franchise-appreciation rates: our estimate is about {{b_fee_club}} per club. Assuming they pay $2.5B, the figure would be {{v_exo_cf_32_both}}.

| Scenario (vs. today's system, PV 2027–46; fee capped at buyers' willingness to pay) | Both owners and players better off |
|---|---|
| Expansion with no cap | **{{sq_32_both}}** of {{n_draws}} simulations |
| Cap + floor + expansion (MLB's carryover design) | **{{cf_32_both}}** |
| Cap + floor + expansion (escrow variant) | {{cfe_32_both}} |
| Cap only + expansion | {{cap_32_both}} |
| Any cap or floor regime with 30 teams | **0%** (pure transfers by assumption: revenue does not depend on the payroll system) |

*ESTIMATED. Seed {{seed}}. Payroll base SOURCED, revenue ESTIMATED, other inputs ASSUMED (see `config/assumptions.yaml`).*

![Probability both sides gain, by scenario](outputs/figures/fig01_both_better.png)

**Hypotheses the evidence contradicted:**
- At 2016–25 appreciation ({{fa_16_total}} a year), a $2.5B fee is rational for a buyer in only {{cf_32_ask_rational}} of simulations. So expansion fees are a smaller side payment for owners than assumed.
- A cap does little for competitive balance. The floor adds about {{floorwins_p50}} wins per season to low-payroll clubs.
- Evidence on the NHL's 2005 cap is inconclusive: against MLB the gain predates the cap, but against the NBA it does not.
- Lockout losses are the same share of pay for every player. Who hurts depends on savings.
- The union stipend more than covers the lost pay of 40-man minor leaguers but almost none of veterans' losses.
- Players already earn about {{s0_base}} of revenue. So whether a 50/50 split helps them depends on MLB's undisclosed revenue definition: it is a cut in {{p_split_cut}} of simulations.

![Owners' gain from fees, net of revenue dilution and extra pay](outputs/figures/fig02_owner_waterfall.png)

![Players' share of revenue vs. the 50/50 line](outputs/figures/fig03_players_share.png)

## Read first
| File | What it is |
|---|---|
| [`EXECUTIVE_SUMMARY.md`](EXECUTIVE_SUMMARY.md) | One-page plain-English summary |
| [`paper/paper.pdf`](paper/paper.pdf) / [`paper/paper.html`](paper/paper.html) | Full paper (6,000+ words, 13 figures, appendices) |
| [`paper/paper.md`](paper/paper.md) | Paper source, rendered from `paper/paper.template.md` |
| [`outputs/figures/`](outputs/figures) | All figures, with the data behind each in `outputs/figures/data/` |
| [`LINKEDIN_POST.md`](LINKEDIN_POST.md) + [`outputs/linkedin/`](outputs/linkedin) | Post draft and 3 charts at 1200×1200 and 1200×627 |
| [`paper/referee_report.md`](paper/referee_report.md), [`paper/response_to_referee.md`](paper/response_to_referee.md) | Independent referee report and point-by-point response |
| [`PROGRESS.md`](PROGRESS.md) | Status, decisions and key numbers (single source of truth) |
| [`DATA_ACCESS.md`](DATA_ACCESS.md), [`paper/fact_check.md`](paper/fact_check.md) | Data sources and verification |
| `config/sources.yaml`, `config/assumptions.yaml` | Every SOURCED fact and every ASSUMED input, with ranges and rationale |

## Reproduce
```bash
pip install -r requirements.txt   # Python 3.11+; pandoc for HTML; Node + Playwright Chromium for the PDF
python run_all.py --offline       # rebuild every table, figure and the paper from cached data (~25 min; the Monte Carlo variants dominate)
python run_all.py                 # same, re-fetching public data (network)
pytest                            # 70 tests
python -m src.paper.audit         # number audit: fails if any number is untraceable to outputs/tables (checks values, not meanings)
```

The pipeline runs ingest → clean → validate → econometrics (P3) → models and 20,000-draw Monte Carlo (P4) → figures → paper render → number audit. Every model number in the paper is a `{{ fact }}` placeholder read from `outputs/tables` (`src/paper/facts.py`). Licensed or large raw data is not committed, including the author-supplied luxury-tax payroll file (see below).

## Data and licence
- **Code:** MIT licence (`LICENSE`).
- **Third-party data keeps its original terms**, so this repo does not redistribute it:
  - the luxury-tax payroll file (Source: Spotrac, MLB Luxury Tax tracker; proprietary, so only derived tables and figures are published);
  - the CBA PDF;
  - player-level Sports-Reference and MLB data;
  - AP payroll tables;
  - team-level standings and payroll panels.
- **To rebuild:**
  - Run `python run_all.py`. It re-fetches the public sources (Lahman, MLB Stats API, Sports-Reference, Wikipedia/Forbes, FRED, Census) into local caches.
  - Rebuild the payroll file from Spotrac (https://www.spotrac.com/mlb/tax/) and save it at `data/raw/payrolls/mlb_cbt_payrolls_2017_2026.csv`; steps and column layout in `DATA_ACCESS.md`.
  - Committed outputs are model results and aggregated tables. See `DATA_ACCESS.md`.

## Integrity rules
- Every number is labeled **SOURCED / ESTIMATED / ASSUMED** (inline, or in the paper's Appendix D ledger).
- No fabricated data and no invented citations: all 27 references were verified (`paper/citation_log.md`).
- Results that contradict the hypotheses are reported first. The paper has a "Where the Thesis Breaks" section.
- Neutral between owners and the union. MLB and MLBPA statements are treated as coming from interested parties.

*Repository: https://github.com/cacraig-cell/mlb-expansion-lockout. By Cullen Craig. Independent personal research; views are my own and do not represent my employer. Not affiliated with MLB or the MLBPA.*
