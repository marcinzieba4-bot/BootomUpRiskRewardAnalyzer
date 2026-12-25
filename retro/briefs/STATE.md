# Batch PRU, GD, BAX, GLW, AMAT, STT, TJX, ALL: state of the coordinating session

Coordinator: session_01XUZFMmdg6TZRBnKDMYcJis, branch claude/practical-bohr-alyc6t. Temporary folder: retro/briefs/ leaves the repository before the merge.

- **Why these:** retro/HISTORICAL_UNIVERSE.md, "Next in line" (the owner asked on 2026-12-25 for the stocks the history lacks and then "Look for other stocks like this and do the same"). Third group of eight; the two real-estate trusts (SPG, AMT), EOG, CME, GM and MSI wait for the fourth.
- **Base:** the default branch claude/worst-case-valuation-analysis-5owe6 at 4cb65d5236 plus the first two batches: 193 stocks with models; 174,989 staged index entries.
- **Each finished range:** SCRATCH=<dir> all.sh T RANGE CUTOFF, read its log, then step.sh (state row, merge, push). The next range starts from this branch,
  with LATER_RANGES.md, T's LATER_POINTERS (prepare_batch.py) and the closing notes of the session before.
- **Ranges:** 2008-2009, 2010-2013, 2014-2017, 2018-2021, 2022-2026 (to 2026-12-18, as the other tickers).
- **Final step:** fincheck.sh for the eight, final_index.py, status lines, a Built section and open calls in retro/HISTORICAL_UNIVERSE.md, CLAUDE.md, remove retro/briefs. No pull request unless the owner asks.

| Ticker | Range | Session | Started (UTC) | State |
|---|---|---|---|---|
| PRU | 2008-2009 | session_01XUZFMmbWMj78qHg6uHkHP1 | 12-25 20:49 | merged: 105 dates, CHEAP 105, BUY 105; no tested call moves more than 3 classes (GAAP diluted EPS of the Common Stock, continuing operations; adjusted operating income and all 15 guides are text; FY2001 and FY2008 out, anchors $6.36 then $7.58; quarters count from the 10-Q, the AIG rule; the 2009 dividend is not in a filing read: models keep $0.58) |
| GD | 2008-2009 | session_01XUZFMmKUTZ1ob3dGQAaW3n | 12-25 20:49 | merged: 105 dates, CHEAP 105; BUY 104, ACCUMULATE 1 (guide midpoints as current EPS: 11 classes without them; 1999-2001 EPS before tax benefits 2; every signal at BEAR 29; kind CYCLICAL from the 10-K's word, label only) |
| BAX | 2008-2009 | session_01XUZFMmautw5R6xiyrwEVPv | 12-25 20:49 | merged: 105 dates, CHEAP 96, FAIR 7, RICH 2; BUY 90, ACCUMULATE 13, WATCHLIST 2 (EPS without special items: reported EPS 9 classes; current EPS at the guide's midpoint: the last full year instead 38; a 5-year P/E window 37, a 3-year one 32; the history stays at ten years at a Q4 release where MDT's builder keeps eleven) |
| GLW | 2008-2009 | session_01XUZFMjDYhvjmch6eaqpEke | 12-25 20:49 | merged: 105 dates, CHEAP 100, FAIR 2, RICH 3, BUY 105 (GAAP EPS: the company's figure also removes the asbestos-settlement change, 5 classes; FY2005 out at 44% of the one-off test, 53% on another reading, 5; FY2008 out by the mirror test, 5-10; history is 2006-2007 only, $1.34 the anchor to the end of 2009) |
| AMAT | 2008-2009 | session_01XUZFMjgB6w19oK4ycRXZYZ | 12-25 20:49 | merged: 105 dates, CHEAP 105, BUY 105 (the company's 'ongoing' EPS for FY2002-FY2004 keeps the ten-year history: GAAP throughout with history from FY2004 moves 45 classes, 41 to RICH; FY2009 out as a loss, $0.70 stands; the releases print no outlook; one display sentence differs in AMAT's own engine) |
| STT | 2008-2009 | session_01XUZFMis9sPZ3zUvUX22yyk | 12-25 20:49 | merged: 105 dates, CHEAP 105, BUY 105; no sensitivity tried moves a class (EPS on the company's operating basis, one-offs only in this range: FY07 $4.57, FY08 $5.21, then $5.61; the yearly goals are numeric guides on that basis; price under the EPP floor on 92 dates) |
| TJX | 2008-2009 | session_01XUZFMi41TPgTEYRdikbZkK | 12-25 20:49 | merged: 105 dates, CHEAP 86, FAIR 6, RICH 13; BUY 89, ACCUMULATE 9, WATCHLIST 7 (the fiscal year ends on the last Saturday of January, as the 10-Ks say; the 2002 option-expense seam sets BEAR; only comparable sales are guided, so BASE takes the latest quarter's growth) |
| ALL | 2008-2009 | session_01XUZFMjD4gxDRPd3HVyqHVx | 12-25 20:49 | merged: 105 dates, CHEAP 105, BUY 105 (FY2008 a loss and out, FY07's $7.77 stands for all of 2009: the label does not discriminate; a three-year P/E window 16 classes; FY2008 at the company's $3.22 6; operating income basis 4) |
| ALL | 2010-2013 | session_01XUZFMmeDpwi4tMT9WRTBuB | 12-25 21:11 | merged: 209 dates, RICH 156, CHEAP 35, FAIR 18; AVOID 140 (the class follows the EPS year in force: catastrophe years FY09-FY11 at about $1.50-1.70 give RICH, FY12 $4.68 from 2013-02-07 CHEAP; catastrophe years kept as recurring: all out instead moves 204 of 209; GAAP rather than operating EPS 115-129; FY2008 at the company's $3.21 20; no anachronism terms added) |
| GLW | 2010-2013 | session_01XUZFMnLq6dNrBmZ3fHwzWm | 12-25 21:13 | merged: 209 dates, CHEAP 171, FAIR 13, RICH 25 (every FAIR and RICH from 2013-04-12); BUY 170, AVOID 25 (GAAP EPS: the company's basis 38 classes and decides every FAIR/RICH date; 'core' of 2013 also removes currency and hedges: display only; 2008 stays a gap, at $1.53 16; the pension recast of 2013-04-05 its own vintage, 1; BASE in 2013 from core net sales growth, 11) |
| GD | 2010-2013 | session_01XUZFMkvbJQzEgcG9XtXF9h | 12-25 21:15 | merged: 209 dates, CHEAP 159, RICH 49 (all from 2013-01-24), FAIR 1; BUY 190 (2012 a loss as reported, in at the release's $6.48 without its charges: out instead 20 classes; BASE is the latest quarter's sales growth, Q4 2012 -11.7% causes the switch to RICH: group growth summed 11; P/E window of 5 / 3 years 59 / 118; DURABLE from the FY2009 10-K, label only) |
| TJX | 2010-2013 | session_01XUZFMhagPvCk1SRkyjeXMa | 12-25 21:17 | merged: 209 dates, CHEAP 133, FAIR 40, RICH 36; BUY 123, WATCHLIST 43, AVOID 16 (the year-end rule changes with the FY2010 10-K to the Saturday nearest 31 January; the split of 2012 encoded from its announcement of 2012-01-06; the company's EPS without the 53rd week not used; unfiled monthly sales releases not used; no new term) |
| STT | 2010-2013 | session_01XUZFMiVGjScb5aifM2iL3B | 12-25 21:20 | merged: 209 dates, CHEAP 121, FAIR 39, RICH 49; BUY 101, WATCHLIST 48, AVOID 34 (EPS seam: FY2009 at the operating $4.11 of its own release, FY2010-12 GAAP because the operating basis then also leaves out the recurring discount accretion; the seam moves the class on 2011-01-20 from CHEAP to RICH with the price 5% lower; company basis 46 classes, GAAP every year 39, one-offs out and accretion in 35; 5-year P/E window 97, 3-year 143; no goal in numbers, last year's EPS stands in) |
| PRU | 2010-2013 | session_01XUZFMjYjsSgraUPNMBNWzi | 12-25 21:20 | running |
| AMAT | 2010-2013 | session_01XUZFMkxnGSPuAjk535aBvA | 12-25 21:20 | running |
| BAX | 2010-2013 | session_01XUZFMkPsqq8K37kmNaDZBD | 12-25 21:22 | merged: 209 dates, CHEAP 206, FAIR 1, RICH 2; BUY 208 (EPS without special items: reported EPS 11 classes; last full year's EPS as anchor 11; a 5-year P/E window 60, a 3-year one 116; the 2013 sales guides include the acquired dialysis company as published; no anachronism terms added, the acquired company's name among them) |
| ALL | 2014-2017 | session_01XUZFMkRV5eH58hdA7Si75y | 12-25 21:29 | running |
| GD | 2014-2017 | session_01XUZFMmbdosgc4aR4hJZ6Nb | 12-25 21:40 | running |
| GLW | 2014-2017 | session_01XUZFMmvrhBnqnkB72rhoTV | 12-25 21:41 | running |
| BAX | 2014-2017 | session_01XUZFMk4dTQVWTWhc8AJ9Bz | 12-25 21:43 | running |
| STT | 2014-2017 | session_01XUZFMmB9txkbARfEGQc7uz | 12-25 21:45 | running |
| TJX | 2014-2017 | session_01XUZFMiEcvNDn1uLoxU5fxd | 12-25 21:48 | running |

## Decisions given to sessions

- Queue after these eight: SPG, EOG, CME, GM, MSI, AMT; last and doubtful: Marathon Oil (delisted 2024), Freddie Mac (FNMA's limits).
