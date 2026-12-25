# Batch MET, BNY, PNC, EBAY, BIIB, APA, FDX, TRV: state of the coordinating session

Coordinator: session_01XUZFMmdg6TZRBnKDMYcJis, branch claude/practical-bohr-alyc6t. Temporary folder: retro/briefs/ leaves the repository before the merge.

- **Why these:** retro/HISTORICAL_UNIVERSE.md (the owner asked on 2026-12-25 for the stocks the history lacks, "in 2008 there should be other stocks set"; and then, of the first eight, "Look for other stocks like this and do the same": the next-in-line list).
- **Base:** the default branch claude/worst-case-valuation-analysis-5owe6 at 4cb65d5236 plus the first batch (GE, DIS, AIG, HPQ, MDT, CVS, USB, FNMA): 185 stocks with models, ACN included; 167,074 staged models.
- **Each finished range:** SCRATCH=<dir> chk.sh T RANGE BASE_REF, read its log, terms.sh T, then step.sh (state row, merge, push). The next range starts from this branch,
  with LATER_RANGES.md, T's LATER_POINTERS (prepare_batch.py) and the closing notes of the session before.
- **Ranges:** 2008-2009, 2010-2013, 2014-2017, 2018-2021, 2022-2026 (to 2026-12-18, as the other tickers).
- **Final step:** all_years_summary --check for the eight, rebuild the index, status lines, remove retro/briefs. No pull request unless the owner asks.

| Ticker | Range | Session | Started (UTC) | State |
|---|---|---|---|---|

## Decisions given to sessions

- Queue after these eight (from retro/HISTORICAL_UNIVERSE.md, next in line): PRU, GD, BAX, GLW, AMAT, STT, SPG, EOG, TJX, ALL, CME, GM, MSI, AMT; last and doubtful: Marathon Oil (delisted 2024), Freddie Mac (FNMA's limits).
