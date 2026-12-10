# Manual downloads (not committed)

See `DATA_ACCESS.md` §3 for what to download. Payroll files (M2) are picked up automatically by
`python run_all.py` from either:
- `data/raw/payrolls/*.csv`
- `data/manual/payroll*.csv`
- `data/manual/payrolls/*.csv`

Each payroll CSV needs:
- a team column (`team`/`tm`/`club`; abbreviations or names both work);
- a payroll column (`payroll_usd`/`payroll`/`total`), in dollars or $ millions;
- the season, as a `season`/`year` column or a 4-digit year in the filename.

Optional column: `cbt_payroll_usd` / `cbt_payroll`. Multiple files are fine; for duplicate team-seasons, the last file wins.
