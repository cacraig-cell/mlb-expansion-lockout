# Pre-publication checklist (repo going public)

Status as of 2026-12-10. The working tree contains only code, the author's text and figures, model outputs, and aggregated tables. Third-party data that may not be redistributed is untracked and listed in `.gitignore`. The pipeline rebuilds it locally.

| Item | Status |
|---|---|
| 2022–26 Basic Agreement PDF | Never committed (`data/manual/`, gitignored) |
| Player-level Sports-Reference / MLB Stats API data | Never committed (gitignored since P2) |
| AP team payroll tables | `ap_team_payrolls.csv` never committed. `outputs/tables/p2_payroll_vs_ap_teams.csv` and `data/processed/ap_league_averages.csv` were committed earlier and are **untracked now**. Single AP figures cited in `config/published_totals.yaml` remain, with attribution. |
| Luxury-tax payroll CSV (M2) | **Never published.** Source confirmed: Spotrac MLB Luxury Tax tracker (proprietary). Rebuild steps are in `DATA_ACCESS.md`. |
| Team-level panels (standings, payrolls, Forbes values) | **Untracked now** (rebuildable) |
| `outputs/figures/fig08` (2026 CBT payroll by club, as a chart) | Kept (author decision 2026-12-10), captioned "Source: Spotrac". Its data CSV is never published. |
| Code licence | MIT (`LICENSE`), with a third-party data carve-out |
| Disclaimer | README, paper byline, executive summary and LinkedIn post |

## Done 2026-12-10
The public copy is https://github.com/cacraig-cell/mlb-expansion-lockout: a single fresh commit exported from `main`, with every item above excluded. The private repo's history was not rewritten.

## Original checklist (kept for the record)

1. **Git history still contains the untracked files.** The raw payroll CSV (commit 7a8c8d6 onward), the team-level panels and the AP comparison table are in history, which becomes public with the repo. Choose one of these:
   - **(a) Simplest: publish a fresh repository with a single clean commit.**
     ```bash
     git clone https://github.com/cacraig-cell/mlb_expansion_cba.git clean && cd clean
     git checkout claude/mlb-expansion-lockout-model-puybhb
     git checkout --orphan public && git add -A && git commit -m "Public release"
     # create a NEW empty repo on GitHub, e.g. mlb_expansion_cba_public, then:
     git push https://github.com/cacraig-cell/<new-repo>.git public:main
     ```
     Make the new repo public and keep this one private.
   - **(b) Rewrite this repo's history** with `git filter-repo --path <file> --invert-paths` for each untracked file, then force-push every branch. This is irreversible, and any open forks or PRs keep the old objects.
2. **Confirm the payroll source** (`config/sources.yaml` → `m2_cbt_payrolls`; both replies so far were placeholders). Name the website in the paper's Data section.
3. **Read the paper once as a reader would**, especially Sections 8–9, and `paper/response_to_referee.md`.
4. Merge or choose the branch to publish. All work is on `claude/mlb-expansion-lockout-model-puybhb`.
