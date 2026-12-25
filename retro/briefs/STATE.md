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
| MET | 2008-2009 | session_01XUZFMj2rXDAVMwSQ7FyQgj | 12-25 17:53 | merged: 105 dates, CHEAP 101, FAIR 4 (GAAP EPS from continuing operations: net income per share 74 classes, operating earnings 42; history and window from 2002, from 2003 18; a benefit ratio in place of the combined ratio) |
| BNY | 2008-2009 | session_01XUZFMiaT2kY8Uk8hizJDHJ | 12-25 17:53 | merged: 105 dates, CHEAP 55, RICH 49, FAIR 1 (FY2008 EPS $2.38 in the Q4 release, $1.47 from the 10-K of 2009-03-02: keeping $2.38 moves 14 classes; 199 of 200 printed prices match Yahoo across the 0.9434 exchange ratio) |
| PNC | 2008-2009 | session_01XUZFMmugFf4zX9F2Y3t78Y | 12-25 17:53 | merged: 105 dates, CHEAP 67, RICH 29, FAIR 9 (the company's adjusted EPS for 1999 and 2006-2008: GAAP throughout 47 classes; National City left in 2009 revenue growth as published, BASE +94 to +143%: 31 at 0% growth; 2001 excluded 21; revenue words kept as text 14) |
| EBAY | 2008-2009 | session_01XUZFMnBsbMdmabRPoStVcq | 12-25 17:53 | merged: 105 dates, CHEAP 102, RICH 3 (1997-2001 stay in at cents a share, so the ten-year median multiple is 63-84x: a three-year window moves 21 classes to FAIR; FY2007 excluded for the Skype impairment; no yearly EPS range in 2009, FY2008's $1.36 stands) |
| BIIB | 2008-2009 | session_01XUZFMjNu2QhRnxUY2Mu6rr | 12-25 17:53 | merged: 100 dates, CHEAP 99, RICH 1; 5 refused (2008-01-04 to 02-01: 2003 a loss, 2004-2006 fail the one-off test, so no usable year before the Q4 2007 print; 2005 a near call at 49.8%); GATE.md missing, asked of the next session |
| APA | 2008-2009 | session_01XUZFMkrU1Kovpoq6ggWhDS | 12-25 17:53 | merged: 105 dates, RICH 50, CHEAP 37, FAIR 18 (FY2008 excluded as distorted by its write-down, FY07's $8.39 stands through 2009: 44 classes on the company's $11.22, 46 without the write-down; BASE on revenue growth, 54 on production growth; history from FY1999 13) |
| FDX | 2008-2009 | session_01XUZFMhdYYBvM14q6fXp2Vp | 12-25 17:53 | merged: 105 dates, CHEAP 61, FAIR 4, RICH 40 (fiscal 2008 and 2009 at the company's $5.83 and $3.76 without impairments instead of GAAP $3.60 and $0.31: 22 classes; signals all at BEAR 22; three-year window 14; RICH on every date from 2009-04-03) |
| TRV | 2008-2009 | session_01XUZFMmJ7cBxLVJjZFoPGW1 | 12-25 17:53 | merged: 105 dates, CHEAP 66, RICH 34, FAIR 5 (FY2004 excluded for merger charges, history and P/E window from FY2005: kept 36 classes, FY2005 out 33; GAAP continuing EPS, guides on operating income display only: operating basis 20; no price before 2004-04-01, Yahoo's is St. Paul's share) |
| APA | 2010-2013 | session_01XUZFMkSdJ9hVhJ2Uq6hGpX | 12-25 18:11 | merged: 209 dates, CHEAP 112, RICH 76, FAIR 21 (FY2012 passes the one-off test at 52% against the 50% line: all 47 dates from 2013-02-15 are RICH on it, CHEAP without it; GAAP rather than adjusted earnings 102 classes; BASE on revenue rather than production 85; FY2009 a loss, FY07's $8.39 stands to the Q4 2010 print 42) |
| BNY | 2010-2013 | session_01XUZFMkPhSDdfowqX2YD67E | 12-25 18:15 | merged: 209 dates, CHEAP 158, RICH 34, FAIR 17 (FY2009 a loss, FY08's $1.47 stands for 52 dates; 2003-2008 at the company's figures without merger expense: GAAP 38 classes; Q3 2010 nine-month growth of +132.6% stands, 13 dates CHEAP for that alone) |
| EBAY | 2010-2013 | session_01XUZFMjDNY3HUv56U68hofK | 12-25 18:17 | merged: 209 dates, CHEAP 206, FAIR 3 (the old multiples of 2001-2006 decide the picture: a five-year P/E window moves 135 classes, a three-year window 190; FY2009 and FY2011 kept at GAAP with the Skype gains 3) |
| PNC | 2010-2013 | session_01XUZFMk9cbpLn2rLp6VvcYH | 12-25 18:17 | merged: 209 dates, CHEAP 108, RICH 84, FAIR 17 (the company's own EPS on net income kept for 2006-2010 after the servicing business moved to discontinued operations: the UNP trucking reading of JPM, BAC and USB 67 classes, all dearer; 2011 and 2012 at GAAP 62; National City in growth 15) |
| TRV | 2010-2013 | session_01XUZFMk2SzUunpkCU1oCNb6 | 12-25 18:20 | merged: 209 dates, RICH 131, CHEAP 46, FAIR 32 (FY2011 kept with its catastrophe losses 14 classes; FY2005 excluded would move 75, FY2004 kept 69; GAAP EPS, not the operating guides 37-48) |
| MET | 2010-2013 | session_01XUZFMhptfmYgC8vjFoMwmx | 12-25 18:20 | merged: 209 dates, CHEAP 197, RICH 12 (FY2012 out as distorted at 47% against the 50% line: kept, 47 classes CHEAP to RICH; FY2009 out as a loss 41; GAAP continuing EPS: net income per share 58, operating earnings 69) |
| BIIB | 2010-2013 | session_01XUZFMhw2WCTZ3r36SZJwcb | 12-25 18:22 | merged: 209 dates, RICH 151 (every date from 2011-04-15), CHEAP 55, FAIR 3; GATE.md added for the five refused 2008 dates (2004-2006 out by the one-off test, 2005 at 49.8%: keeping one or more of them moves 140-154 of 209 classes, all cheaper; EPS floors as text 27) |
| FDX | 2010-2013 | session_01XUZFMjNv1sEZPwBry7xDJr | 12-25 18:22 | merged: 209 dates, CHEAP 97, FAIR 46, RICH 66 (EPS at the company's figures without one-offs for FY2011-13: at GAAP 5 classes, FY2008-09 at GAAP 22, every year at GAAP 53; EPS ranges without the announced items 29) |
| APA | 2014-2017 | session_01XUZFMn1Af5FRhi1Tsi7TKr | 12-25 18:38 | running |
| BNY | 2014-2017 | session_01XUZFMiQobfkA2WqjNCDkd7 | 12-25 18:41 | running |
| TRV | 2014-2017 | session_01XUZFMkamvnsS2997CrbrTg | 12-25 18:41 | merged: 208 dates, RICH 176 (every date from 2014-10-22), FAIR 29, CHEAP 3 (FY2004 out 46 classes; FY2005 kept 21; FY2011 kept 11; GAAP rather than core EPS 10) |
| PNC | 2014-2017 | session_01XUZFMmZdVn8JYANfLdcfMA | 12-25 18:43 | running |
| FDX | 2014-2017 | session_01XUZFMhsf6kVNo8MniSuWPC | 12-25 18:46 | running |
| BIIB | 2014-2017 | session_01XUZFMi6T3XD1VcPDkx3GvR | 12-25 18:48 | running |
| EBAY | 2014-2017 | session_01XUZFMk1eNMaKKwkXQ5QLoz | 12-25 18:52 | running |
| MET | 2014-2017 | session_01XUZFMkrdvCDzfUHTMkyyBG | 12-25 18:52 | running |
| TRV | 2018-2021 | session_01XUZFMn9FpxwK7xEJG9RSnk | 12-25 18:58 | running |

## Decisions given to sessions

- Queue after these eight (from retro/HISTORICAL_UNIVERSE.md, next in line): PRU, GD, BAX, GLW, AMAT, STT, SPG, EOG, TJX, ALL, CME, GM, MSI, AMT; last and doubtful: Marathon Oil (delisted 2024), Freddie Mac (FNMA's limits).
- 2026-12-25, APA FY2012 (open, for the owner): $1,790M of listed one-offs against $1,925M of income leaves 52% of the year, the line is 50%; all 47 dates from 2013-02-15 are RICH on it and CHEAP without it. With BIIB FY2005 (49.8%, out) the second near call at the one-off test's threshold in this batch.
- 2026-12-25, PNC 2006-2010 EPS (open, for the owner; the session asked for a check): the company's figures on net income stay after the FY2009 10-K moved the servicing business to discontinued operations, because the company printed 2008 and 2009 unchanged after that day. JPM, BAC and USB follow the UNP trucking rule there (restated GAAP from continuing operations; 2006 then leaves by the mirror test): 67 classes, all dearer; for 2006 and 2007 alone, which no later document reprints, 11. Decided before any class was seen; merged as built, but it is not the peers' treatment.
- 2026-12-25, BIIB 2004-2006 (open, for the owner): the three years are out by the one-off test, 2005 at 49.8% against the 50% line, so the history starts in 2007. In 2010-2013 keeping one or more of them moves 140-154 of 209 classes, all cheaper. Kept as the frozen rule. Also: the haemophilia distribution of early 2017 has no Yahoo factor or dividend, a scoring matter for windows that cross it.
- 2026-12-25, MET FY2012 (open, for the owner; the session asked for a look): reported EPS is 47% of EPS without the goodwill impairment and tax benefit, under the 50% line, so the year is out as distorted; kept, 47 classes go CHEAP to RICH. Third call within three points of the one-off test's line in this batch (APA FY2012 52% in, BIIB FY2005 49.8% out).
