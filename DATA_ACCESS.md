# DATA_ACCESS.md: what we can fetch, what's blocked, and what you need to download

Tested on **2026-12-09** from the cloud build environment (`mlb_expansion_cba` network profile).
To reproduce, run `python -m src.ingest.access_check`, which writes `outputs/tables/data_access.csv`.

How to read the statuses:
- **SITE_BLOCKED**: the website itself refuses automated clients (Cloudflare, Anubis or ESPN bot walls). We do **not** try to get around these.
- **PROXY_BLOCKED**: our sandbox's network policy refuses the host.

## 1. Works (automated)

| Source | Use in project | Notes |
|---|---|---|
| MLB Stats API (`statsapi.mlb.com`) | 2026 rosters (26/40-man), standings, MLB **and AAA** player stats (sportId=11), transactions | Main source for the replacement-level frontier and 2026 rosters |
| Baseball-Reference WAR files (`/data/war_daily_bat.txt`, `war_daily_pitch.txt`) | Player-season WAR 1871–2026, and a **salary** column | Salary coverage is uneven (≈55% of player-seasons in 2015–19; ≈30% in 2020–22 and 2025–26). It's a supplement, not a payroll source |
| Baseball-Reference league/team pages | Standings, run environment, league batting/pitching for expansion event studies | Rate-limited to 1 request per 3.5 s, per their `Crawl-delay` |
| Retrosheet | Game logs 1871–2025 | Free, with an attribution notice |
| NHL API + Hockey-Reference | NHL standings 1990–2026 (Noll-Scully, NHL 2005 cap study) | |
| Basketball-Reference | NBA standings | |
| nflverse `games.csv` (GitHub raw) | NFL game results → standings | |
| Wikipedia | Event timelines, season tables (as a citable fallback) | |
| MLB.com news / glossary | Proposal text, CBT rules | Published by MLB, an interested party; labeled as such |
| Census (`www2.census.gov`) | MSA population (market size) | |
| PyPI | Python packages | |

### MLB Stats API: capabilities checked for H1/H3 (2026-12-09)
| Need | Available? | Notes |
|---|---|---|
| 40-man rosters | **Yes, by date** | `rosterType=40Man&date=`. Status codes include *Reassigned to Minors* (optioned 40-man players: 322 mid-2025, 296 mid-2026), plus 10/15/60-day IL |
| Triple-A rosters and stats | **Yes** | 30 AAA clubs; full season hitting/pitching 2021–2026 (~920 hitters, ~1,260 pitchers per season) |
| Service time | **No** | No endpoint; only `mlbDebutDate`. Service time is an ESTIMATED proxy (prior MLB seasons with an appearance) |

## 2. Blocked, and what we do instead

| Source | Status | Effect | Plan |
|---|---|---|---|
| Lahman database (Chadwick GitHub, seanlahman.com) | Original repo deleted; `sabr.org` PROXY_BLOCKED | — | **RESOLVED 2026-12-09.** `git clone` of the community mirror `xorq-labs/baseballdatabank` (CC BY-SA 3.0, Chadwick Baseball Bureau), pinned to commit `7c6d48b`. It holds Teams 1871–2021 and Salaries 1985–2016. Teams 2022–2026 come from the MLB Stats API / B-Ref |
| FanGraphs (incl. pybaseball leaderboards) | SITE_BLOCKED (Cloudflare) | No fWAR, no FanGraphs AAA leaderboards | Use bWAR (B-Ref) for MLB. For AAA, use MLB Stats API rate stats plus our own WAR-like proxy (**ESTIMATED**, documented). Optional manual export (M6) |
| Cot's Baseball Contracts | SITE_BLOCKED (Anubis anti-AI-scraper wall) | No automated team payroll / CBT payroll series 2017–2026 | **Manual download (M2)**. This is the most important gap |
| Spotrac | SITE_BLOCKED | Same | Alternative to M2 |
| Forbes valuations | SITE_BLOCKED | No revenue/valuation estimates | **Manual (M3)**. Labeled third-party ESTIMATES everywhere |
| ESPN | SITE_BLOCKED | Can't quote stipend/escrow articles verbatim | Facts marked PARTIAL in `config/sources.yaml` |
| Pro-Football-Reference | SITE_BLOCKED | | nflverse replaces it |
| FRED (CPI-U) | FRED proxy-refused/timeout; `api.bls.gov` PROXY_BLOCKED | — | **RESOLVED 2026-12-09.** `git clone` of `datasets/cpi-us` (BLS CPI-U all items, 1982–84=100, monthly through Oct 2026), pinned to commit `4db01b6` |
| `mlbplayers.com` (2022–26 CBA PDF), `apnews.com` | PROXY_BLOCKED (adding them to the allowlist was rejected) | Primary CBA expansion clause unread; AP 30-team payroll table unread | **Manual (M5, M7)** |

## 3. Manual downloads: put files exactly here

Phone-friendly tip: if any step is a pain on a phone, skip it and tell me. Each item lists the fallback I'll use and how it weakens the paper.

| # | Priority | What | Where to get it | Save as |
|---|---|---|---|---|
| ~~M2~~ | resolved 2026-12-09 | ~~Team CBT payrolls 2017–2026~~: author-supplied CSV in `data/raw/payrolls/`, validated (`outputs/tables/m2_validation.csv`). Source: Spotrac MLB Luxury Tax tracker | — | `data/raw/payrolls/mlb_cbt_payrolls_2017_2026.csv` (**not published**: proprietary) |
| ~~M1~~ | resolved | ~~Lahman database~~ (GitHub mirror found; optional: the SABR 2025 release would add 2022–2025 Teams rows) | <https://sabr.org/lahman-database/>, "Download the CSV version" | Unzip into `data/manual/lahman/` (must contain `Teams.csv`, `Salaries.csv`, `People.csv`) |
| **M3** | MEDIUM (reduced) | **Partly filled 2026-12-09:** Forbes franchise *values* for seasons 2012–2022 and 2025 come from Wikipedia citing Forbes (`src/ingest/forbes_wiki.py`). **Still needed:** values for seasons 2023–2024 (Forbes 2024 and 2025 lists), plus **revenue and operating income for every year** | <https://www.forbes.com/mlb-valuations/list/> (copy table) | `data/manual/forbes_mlb_<FORBES RELEASE YEAR>.csv` with `team, value_busd, revenue_musd, operating_income_musd`. Manual rows override the Wikipedia values; season = release year − 1 |
| ~~M4~~ | resolved | ~~CPI-U~~ (GitHub BLS mirror) | <https://fred.stlouisfed.org/series/CPIAUCSL>, Download → CSV | `data/manual/CPIAUCSL.csv` |
| ~~M5~~ | resolved 2026-12-09 | ~~2022–26 Basic Agreement~~: read from a public GitHub mirror (sha256 recorded in `config/sources.yaml`), cross-checked against independently sourced terms. Optional: replace it with the official MLBPA copy to confirm the hash | <https://www.mlbplayers.com/cba> | `data/manual/cba_2022_2026.pdf` (present, gitignored) |
| **M7** | LOW (mostly resolved) | **Filled 2026-12-09** from ESPN reprints of AP (`src/ingest/ap_salaries.py`): exact OD averages for 2017–2019 and 2021–2026 (2024 rounded to $4.98M); 30-team tables for 2021 OD, 2023 OD and 2024 final. **Optional:** OD team tables for 2017–2020, 2022 and 2024–2026, plus the exact 2024 average | AP News "Opening Day payrolls" stories | `data/manual/ap_opening_day_<year>.csv` (`team, payroll_usd`) |
| **M6** | LOW | FanGraphs: (a) MLB WAR leaderboard 2015–2026; (b) AAA leaderboard 2023–2026 | <https://www.fangraphs.com/leaders/major-league> and `/leaders/minor-league` → Export Data | `data/manual/fg_mlb_war.csv`, `data/manual/fg_aaa.csv` |
| M8 | LOW | NHL team payrolls 2000–2012 (NHL cap study on payroll dispersion) | e.g. USA Today salary database archive, or a published table | `data/manual/nhl_payrolls.csv` |

**Payroll coverage protocol (author decision 2026-12-09).** Every season's reconstructed B-Ref payroll is reported with its **coverage ratio**: the sum of player salaries we capture divided by the published league total (AP Opening Day totals, or the MLB.com 2026 aggregates). Model outputs that use reconstructed payrolls carry that coverage into their error bands. One option is to scale the uncertainty in payroll inputs by (1 − coverage).

**Update 2026-12-09 (AP team tables):** compared with AP's salary-basis team payrolls (2021 OD, 2023 OD, 2024 final), the B-Ref + minimum-imputation reconstruction has correlation 0.96–0.98 and a mean absolute team error of 9–11%. It shows **no** under-coverage of low-payroll clubs (bottom-10 ratio 1.02–1.12). The 72%-vs-81% gap below is therefore mostly a **basis** gap (CBT = AAV + benefits), not missing salaries. M2 is still needed for the CBT basis the cap and floor use. See `outputs/tables/p2_payroll_vs_ap_teams.csv`.

**Why M2 matters most (Phase 2 finding).** League-wide, the B-Ref reconstruction looks good: 88–101% of AP totals for 2017–26. That hides **team-level bias**. B-Ref lacks most 2017+ pre-arb and arbitration salaries, so low-payroll teams are under-covered. In 2026, captured salaries are 50% of MLB's CBT-basis total for the 12 floor teams vs. 75% for the 8 cap teams; with the minimum-salary imputation, 72% vs. 81%. Payroll inequality would be overstated.

**Drop-in.** Put M2 CSVs in `data/raw/payrolls/` (or `data/manual/`). `python run_all.py` picks them up, labels them SOURCED, and updates coverage. See `data/manual/README.md` for formats.

**If M2 never arrives**, here's the fallback. For 2017–2026 I'll reconstruct team payrolls by summing B-Ref player salaries. Those are incomplete, so the sums would be labeled ESTIMATED with documented coverage. For 2026 I'll also use the MLB.com-sourced aggregates ($636M below the floor, $528M above the cap, 12 and 8 clubs) as calibration targets. The payroll simulation (H2) would then have wider error bands.

## 4. Licensing and commit policy
- Not committed (`.gitignore`): `data/raw/` and `data/manual/`, which hold third-party content (Sports-Reference, Cot's, Spotrac, Forbes, AP). The fetch scripts *are* committed.
- Derived, aggregated tables in `data/processed/` and `outputs/` are committed when small.
- Sources are credited in figure captions and the References section.

## Pre-publication note (2026-12-10)
These files are no longer tracked in git (see `.gitignore` and `PUBLISHING.md`):
- the raw payroll CSV;
- the team-level processed panels: payroll, team_season, statsapi_*, other_leagues, forbes_valuations, ap_league_averages;
- `p2_payroll_vs_ap_teams.csv`;
- fig08's data CSV.

To rebuild them, follow the source-by-source steps above and then run `python run_all.py`. On a fresh clone, the tests that need these files are skipped.

## Rebuilding the luxury-tax payroll file (M2, Source: Spotrac)
Spotrac's data is proprietary, and its terms likely do not allow redistribution. This repository therefore publishes only derived tables, figures and summary statistics. To rebuild the file:

1. Open Spotrac's MLB Luxury Tax tracker at https://www.spotrac.com/mlb/tax/ and select each season from 2017 to 2026, one table per season. Use your own account, and follow Spotrac's terms.
2. Transcribe or export each season's table into a single CSV with one row per club-season (300 rows). The header must be exactly as follows (checked by `src/ingest/cbt_payrolls.py`):
   `Season, Tax Threshold, Rank, Team, Record, Roster, Status, Tax Payroll, Tax Space, Estimated Tax Bill, Total Tax Payroll + Est. Bill, Active, Injured, Retained, Minor`.
3. Save it as `data/raw/payrolls/mlb_cbt_payrolls_2017_2026.csv`, then run `python run_all.py --offline`.
4. The `cbt_payrolls` stage validates the file. It checks for 30 clubs per season, the arithmetic identities and the CBA thresholds, and writes `outputs/tables/m2_validation.csv`.

Spotrac updates figures over time, so a rebuilt file may differ slightly from the author's December 2026 transcription. The SHA-256 of the author's file is recorded in `config/sources.yaml`.
