# Batch QCOM, TXN, PLTR, MRVL, ASML: state of the coordinating session

Coordinator: session_01XUZFMhsRy4f8rMax7qenU6, branch claude/funny-galileo-x5owzh. Temporary folder: retro/briefs/ leaves the repository before the merge.

- **Base:** the default branch claude/worst-case-valuation-analysis-5owe6 at 1e9843b65c (172 stocks with models, ACN included; 156,026 models). No branch of the repository held
  work on the five tickers on 2026-12-24 13:20 UTC, and no session on them was listed.
- **Each finished range:** SCRATCH=<dir> chk.sh T RANGE BASE_REF, read its log, terms.sh T, then step.sh (state row, merge, push). The next range starts from this branch,
  with LATER_RANGES.md, T's LATER_POINTERS (prepare_batch.py) and the closing notes of the session before.
- **Ranges:** 2008-2009, 2010-2013, 2014-2017, 2018-2021, 2022-2026. PLTR: one session, 2008-2026 (first usable year 2023).
- **Final step:** all_years_summary --check for the five, rebuild the index, status lines, remove retro/briefs, merge the default branch if it moved, pull request
  into claude/worst-case-valuation-analysis-5owe6, merge (the owner asked for the merge on 2026-12-24).
- **Shared code changed before the batch:** retro_tool.py, UNLISTED_DIVIDENDS: ASML's EUR 9.18 a share of 2012-11-26 (scoring only; SHEL unchanged).

| Ticker | Range | Session | Started (UTC) | State |
|---|---|---|---|---|
| QCOM | 2008-2009 | session_01XUZFMn9r3LrcpS8DfK7vBk | 12-24 13:24 | merged: 105 dates, CHEAP 96, FAIR 9 (FY2002 out 15, FY2009 at $0.95 9, year ranges as margin 9, GAAP instead of pro forma EPS 9, FY08's $1.90 on 40 dates without a guide 3) |
| TXN | 2008-2009 | session_01XUZFMjTbJWT81EtjzutSRq | 12-24 13:24 | merged: 105 dates, CHEAP 105 (BULL at BASE 38, last four quarters 34, signals at BEAR 27, two-year window 26) |
| PLTR | 2008-2026 | session_01XUZFMk4Yk2tvEtxbcifCUb | 12-24 13:24 | merged, PLTR complete (150 dates from 2024-02-07, 840 refused): RICH 92, FAIR 57, CHEAP 1; three usable years ($0.09, $0.19, $0.63); FY2024 without its one-time costs 13 classes, adjusted EPS 12, BULL at BASE 12 |
| MRVL | 2008-2009 | session_01XUZFMmGz8fAdgukG2jkmnN | 12-24 13:24 | merged: 105 dates, CHEAP 94, FAIR 6, RICH 5; two usable years ($0.11, $0.32) until FY2009's $0.23 joins on 2009-03-06 (window from FY2006 44 classes, three-year window 39, BULL at BASE 39) |
| ASML | 2008-2009 | session_01XUZFMm2Q3fnZrMTdfCSfe9 | 12-24 13:24 | merged: 105 dates, CHEAP 54, RICH 51 (FY2008 left out 40, BULL/XBULL growth at BASE 18, history from FY2006 14, FY2008 without charges 7); outcomes rescored with the gross dividends |
| TXN | 2010-2013 | session_01XUZFMk7kyTzZHRaPZ5gXra | 12-24 13:47 | merged: 209 dates, CHEAP 129, FAIR 20, RICH 60 (all 2013 dates from 01-24 RICH; two-year window 73, last four quarters 55, BULL at BASE 50, history from 2004 48, years without charges 28) |
| MRVL | 2010-2013 | session_01XUZFMiDViNg1Gz5MNCx17z | 12-24 13:50 | merged: 209 dates, CHEAP 198, RICH 7, FAIR 4 (three-year window 56, signals at BEAR 43, FY2005 out 22, last four quarters 15, BULL at BASE 14, non-GAAP EPS 11); BULL exits at 60x or more on every date; XBULL +141% a year uncapped |
| QCOM | 2010-2013 | session_01XUZFMiY5ALgu37HdaJdxfo | 12-24 13:50 | merged: 209 dates, CHEAP 206, FAIR 1, RICH 2 (three-year window 34, FY2002 out 28, BULL at BASE 26, signals at BEAR 26, FY2009 out 11, GAAP instead of non-GAAP EPS 3) |
| ASML | 2010-2013 | session_01XUZFMmW1U78mgGvXdYBK7E | 12-24 13:52 | merged: 209 dates, CHEAP 113, FAIR 55, RICH 41 (two-year window 110, three-year 70, outlook capped at +30% 64, FY2009 kept 56, FY2008 out 52, last four quarters 49, BULL at BASE 46); FY2009 a loss, EUR 0.74 stands through 2010; quarterly outlooks up to +281% uncapped |
| TXN | 2014-2017 | session_01XUZFMi61zfVYoTdV5PsCxw | 12-24 14:14 | merged: 208 dates, RICH 208, all AVOID (last four quarters plus two-year window 13, two-year window 4, three-year window 3, BULL at BASE 0); hindsight: every date beat SPY over two years |
| QCOM | 2014-2017 | session_01XUZFMkxMCxTJzAiHqpsPZu | 12-24 14:15 | merged: 208 dates, CHEAP 105, FAIR 70, RICH 33 (three-year window 142, signals at BEAR 137, BULL at BASE 93, non-GAAP EPS 92, FY2009 out 50, last four quarters 47, NDRC charge out of the FY2015 ranges 35); FY2017 kept at $1.65, 52.5% of the year without its items |
| MRVL | 2014-2017 | session_01XUZFMnK4BFzmZPFbBqcz9h | 12-24 14:15 | merged: 208 dates, CHEAP 160, FAIR 32, RICH 16 (BULL at BASE 153, history from FY2010 146, three-year window 114, signals at BEAR 110, non-GAAP EPS 75, last four quarters 68, FY2016 or FY2017 in at a derived figure 62); FY2016 a loss and FY2017 distorted, so FY2015 anchors from 2015-02-20 through 2017 |
| ASML | 2014-2017 | session_01XUZFMmAPWctLZ7W72wmmsy | 12-24 14:23 | merged: 208 dates, RICH 189, FAIR 17, CHEAP 2 (two-year window 71, three-year 59, exchange of 2012 left in 31, FY2009 kept 25, signals at BEAR 19, FY2013 without Cymer 18, last four quarters 14); hindsight: RICH failed on 185 of 189 |
| MRVL | 2018-2021 | session_01XUZFMjwz78i64ygUHM8hvN | 12-24 14:39 | merged: 209 dates, RICH 185, FAIR 19, CHEAP 5 (three-year window 74, last four quarters 36, FY2016 and FY2017 at derived figures 21, signals at BEAR or XBULL 19 each, FY2020 kept at $2.34 18); FY2018's $0.85 anchors from 2018-03-09 to the end, FY2019 and FY2021 losses, FY2020 distorted |
| QCOM | 2018-2021 | session_01XUZFMiDGKeASdDUnF4dEJ8 | 12-24 14:40 | merged: 209 dates, RICH 199, FAIR 10 (FY2017 out 93 or at $3.13 53, the February 2018 estimate as a guide 48, non-GAAP EPS 47, three-year window 46, BASE on the latest quarter 44, FY2018 in at a derived figure 28, last four quarters 34); FY2018 left out as a distorted year; hindsight: 61 of 209 calls held |
| TXN | 2018-2021 | session_01XUZFMkMJZUfYrgZJzGVziL | 12-24 14:42 | merged: 209 dates, RICH 208, FAIR 1 (last four quarters plus two-year window 69, two-year window 52, three-year 27, last four quarters 12, signals at XBULL 35, 2017 without the tax charge 1) |
| ASML | 2018-2021 | session_01XUZFMj7T6gRGotdrNMnug4 | 12-24 14:51 | merged: 209 dates, RICH 198, FAIR 11 (two-year window 61, three-year 45, FY2009 kept 30, history from FY2013 27, outlooks as words 25, last four quarters 11, signals at BEAR 11); guidance withheld on 2020-04-15; FY2016 and FY2017 restated from 2019-01-23 |
| TXN | 2022-2026 | session_01XUZFMnEgW7SxhbRfh9qy7Q | 12-24 15:03 | merged, series complete (990 dates): 259 dates, RICH 182, CHEAP 66, FAIR 11; last date 2026-12-18 RICH, AVOID, $299.90, 55.0x $5.45 (last four quarters with a two-year window 85, two-year window 64, BULL at BASE's rate 61, three-year window 46, without the listed charges 31, last four quarters 25, signals at BEAR 75) |
| MRVL | 2022-2026 | session_01XUZFMhgc6Jwu5UvrMxLNgm | 12-24 15:06 | merged, series complete (990 dates): 259 dates, RICH 259; last date 2026-12-18 RICH, tier BUY (artefact of a one-year window), $175.20, 206x $0.85; FY2022-FY2025 losses, FY2026 distorted by a gain, FY2018 anchors every date (three-year window 130, FY2020 kept 83, non-GAAP EPS 60, FY2016 and FY2017 at derived figures 53, last four quarters 11); GENAI out of scope as for AVGO and AMD |
| QCOM | 2022-2026 | session_01XUZFMkGkiNJ8nwDARrW1vu | 12-24 15:11 | running |
| ASML | 2022-2026 | session_01XUZFMkgWDEsaeKrvRY7ZiY | 12-24 15:16 | merged, series complete (990 dates): 259 dates, RICH 157, CHEAP 54, FAIR 48; last date 2026-12-18 FAIR, BUY, EUR 1,322.60, 53.5x EUR 24.71 (P/E windows of 2 / 3 / 5 years 117 / 116 / 87, signals at BEAR 89, outlooks as words 83, last four quarters 70, the year's outlook first 55, BULL at BASE 31, capped at +30% 21); Q3 2024 counted from 2024-10-15 |

## Decisions given to sessions

- 2026-12-24, MRVL (its own answer to the first question, accepted): two usable years, FY2005 $0.11 and FY2006 $0.32 as restated in the FY2007 10-K; FY2004 (restated), FY2007 and FY2008 are losses; the P/E window starts 2004-02-01; FY2009 joins from the 2009-03-06 print. All 105 dates of 2008-2009 can be built, resting on two small EPS figures: tell the owner.
- TXN and PLTR: final check done on 3072337f62 (rebuild, run, all-years tables)
