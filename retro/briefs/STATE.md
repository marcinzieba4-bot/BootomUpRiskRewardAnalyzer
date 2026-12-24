# Batch LRCX, ORCL, PANW, SAP, CSCO, NOW, INTU: state of the coordinating session

Coordinator: session_01XUZFMiFRoC8r7xupCdm9cp, branch claude/wonderful-planck-lci8zu. Temporary folder: retro/briefs/ leaves the repository before the merge.

- **Base:** the collection branch claude/peaceful-feynman-bldrsl at 2a51a455e73 (165 stocks with models, ACN included; 150,145 models). No branch of the repository held work on
  the seven tickers on 2026-12-24 10:00 UTC, and no session on them was running.
- **Each finished range:** SCRATCH=<dir> chk.sh T RANGE BASE_REF, read its log, terms.sh T, then fin.sh (merge and push). The next range starts from this branch,
  with LATER_RANGES.md, T's LATER_POINTERS (prepare_batch.py) and the closing notes of the session before.
- **Ranges:** 2008-2009, 2010-2013, 2014-2017, 2018-2021, 2022-2026. PANW: one session, 2008-2026 (first usable year FY2023). NOW: a first session to
  2017 or 2021, whichever its gate allows, then the rest.
- **Final step:** all_years_summary --check for the seven, rebuild the index, status lines, remove retro/briefs, merge the collection branch if it moved, pull request
  into claude/peaceful-feynman-bldrsl, merge (the owner asked for the merge on 2026-12-24).

| Ticker | Range | Session | Started (UTC) | State |
|---|---|---|---|---|
| LRCX | 2008-2009 | session_01XUZFMiQTmVrunop1kFD1kV | 12-24 10:06 | merged: 105 dates, CHEAP 105 (BULL at BASE's rate would move 76, a history from FY2005 40) |
| ORCL | 2008-2009 | session_01XUZFMizHjvruhP5g16MSpb | 12-24 10:06 | merged |
| PANW | 2008-2026 | session_01XUZFMmUqWytSpDvCH2CZXr | 12-24 10:06 | merged: 174 dates from 2023-08-22, 816 refused; FY2024 out (79 classes), FY2026 out (3) |
| SAP | 2008-2009 | session_01XUZFMiycoezpBaq5d9PJjC | 12-24 10:06 | merged |
| CSCO | 2008-2009 | session_01XUZFMi8ruJZHDKFUdKiEkK | 12-24 10:06 | merged 12-24: 105 dates, CHEAP 105 (every signal at BEAR would move 22, a five-year window 18) |
| NOW | 2008-2021 | session_01XUZFMkyiZUnab7ScbkTahm | 12-24 10:06 | merged as 2008-2017: 288 dates from 2012-06-29, 234 refused; CHEAP 197, FAIR 66, RICH 25, all on fiscal 2011's $0.08 |
| INTU | 2008-2009 | session_01XUZFMmbsw2t18Qo54Dgthm | 12-24 10:06 | merged 12-24: 105 dates, CHEAP 105 (every signal at BEAR would move 25; FY2002 kept 0) |
| CSCO | 2010-2013 | session_01XUZFMk9bMnWtpVAGWQmniB | 12-24 10:29 | merged: 209 dates, CHEAP 207, FAIR 2 (signals at BEAR 31, five-year window 30, FY2002 out 16) |
| INTU | 2010-2013 | session_01XUZFMmpQVqWRohAy2KCgps | 12-24 10:31 | merged: 209 dates, CHEAP 177, FAIR 7, RICH 25 (signals at BEAR 151, five-year window 77, FY2002 kept 21) |
| SAP | 2010-2013 | session_01XUZFMjrL3TnBRG12e1B48E | 12-24 10:36 | merged: 209 dates, CHEAP 149, FAIR 44, RICH 16 (five-year window 98, non-IFRS EPS 60, TomorrowNow out 30) |
| ORCL | 2010-2013 | session_01XUZFMmT8pgsFY13y4n9sha | 12-24 10:36 | merged: 209 dates, CHEAP 204, FAIR 5 (Sun's hardware out of BASE 36, signals at BEAR 132, five-year window 53) |
| LRCX | 2010-2013 | session_01XUZFMmcf4vMtH6ooagGyNL | 12-24 10:37 | merged: 209 dates, CHEAP 123, FAIR 10, RICH 76 (last four quarters' EPS 48, three-year window 35) |
| NOW | 2018-2021 | session_01XUZFMiVHyWnxwXCdRvJ4nD | 12-24 10:40 | merged: 209 dates, CHEAP 89, FAIR 64, RICH 56 ($0.08 to 2021-01-22, then $0.59; frozen margin step 39, pre-conversion shares 110) |
| CSCO | 2014-2017 | session_01XUZFMkQzpZ1KAT6np6ytAa | 12-24 10:57 | merged: 208 dates, CHEAP 41, FAIR 85, RICH 82 (signals at BEAR 108, five-year window 101, listed one-offs out 85) |
| INTU | 2014-2017 | session_01XUZFMnBiAPp2Gm3c41b4AY | 12-24 11:04 | merged: 208 dates, RICH 208 (three-year window 113, derived margin step 30, signals at XBULL 26) |
| LRCX | 2014-2017 | session_01XUZFMmoEZej2rYCe39dkCX | 12-24 11:07 | merged: 208 dates, CHEAP 28, FAIR 24, RICH 156 (five-year window 130, FY2009 as a new start 79, one-quarter guide capped at 20% 43) |
| ORCL | 2014-2017 | session_01XUZFMnD8EpZqbSyFeTb5Wg | 12-24 11:08 | merged: 209 dates, RICH 170, CHEAP 29, FAIR 10 (non-GAAP EPS 139, signals at XBULL 133, five-year window 39) |
| NOW | 2022-2026 | session_01XUZFMnCY2XiskEyJBRVtfi | 12-24 11:09 | merged, NOW complete (756 dates): 259 dates, CHEAP 238, FAIR 18, RICH 3 (last year's days only 56, no margin step 19, 2023 kept 18) |
| SAP | 2014-2017 | session_01XUZFMid2KHiMwoKBvMxuRN | 12-24 11:09 | merged: 208 dates, RICH 150, FAIR 42, CHEAP 16 (non-IFRS EPS 99, litigation out 60, five-year window 43) |
| CSCO | 2018-2021 | session_01XUZFMhr3sK5Wm23hTzY5GT | 12-24 11:28 | merged: 209 dates, RICH 193, FAIR 16 (quarterly margin guides as a step 18, signals at BEAR 16, non-GAAP EPS 15, five-year window 11) |
| ORCL | 2018-2021 | session_01XUZFMkGaYgGvwtNhTz8xio | 12-24 11:28 | merged: 209 dates, RICH 208, CHEAP 1 (non-GAAP EPS 76, signals at XBULL 59, FY2018 kept 1 class and 50 tiers) |
| INTU | 2018-2021 | session_01XUZFMhd8VKecYFJRCWv159 | 12-24 11:29 | merged: 209 dates, RICH 196, CHEAP 12, FAIR 1 (non-GAAP ranges 29, signals at BEAR 13, last year's growth where no range stands 12: the CHEAP dates of August to November 2020 come from the no-guide rule) |
| LRCX | 2018-2021 | session_01XUZFMmC5D6FaGcNdtk2cTk | 12-24 11:37 | merged: 209 dates, RICH 105, CHEAP 63, FAIR 41 (growth capped with BULL and XBULL at BASE 103, three-year window 91, signals at BEAR 82, FY2013 out 68; robust on 30 dates only) |
| SAP | 2018-2021 | session_01XUZFMjqLWL2v2uXJ71coGK | 12-24 11:39 | merged: 209 dates, RICH 209 (three-year window 17, signals at XBULL 7, five-year window 1, non-IFRS EPS 0 classes and 56 tiers) |
| ORCL | 2022-2026 | session_01XUZFMiVRQebD64ADZLxMXf | 12-24 11:53 | merged, ORCL complete (991 dates): 259 dates, RICH 219, CHEAP 34, FAIR 6 (non-GAAP EPS 76, FY2022 out 44, five-year window 18) |
| INTU | 2022-2026 | session_01XUZFMjSnwd7KQYSUcXL9LD | 12-24 11:55 | merged, INTU complete (990 dates): 259 dates, RICH 135, CHEAP 81, FAIR 43 (non-GAAP ranges 167, three-year window 91, five-year window 47, FY2015's fall kept a year longer 50) |
| CSCO | 2022-2026 | session_01XUZFMmS4bR7AdizreJq8gY | 12-24 11:56 | merged, CSCO complete (990 dates): 259 dates, RICH 208, FAIR 50, CHEAP 1 (five-year window 88, non-GAAP EPS 73, signals at XBULL 72 and at BEAR 51, margin guides as a step 68) |
| LRCX | 2022-2026 | session_01XUZFMjo5LBRFj5juDpp2ct | 12-24 12:05 | merged, LRCX complete (990 dates): 259 dates, RICH 196, CHEAP 39, FAIR 24 (three-year window 93, five-year window 50, the last four quarters' EPS 38) |
| SAP | 2022-2026 | session_01XUZFMihzTs1whWdnMq3v7K | 12-24 12:10 | merged, SAP complete (990 dates): 259 dates, RICH 180, CHEAP 51, FAIR 28 (FY2021 without its net equity gains 58, non-IFRS EPS 56, five-year window 35) |

## Decisions given to sessions

- 2026-12-24, NOW: the year to June 2011 (diluted $0.08, audited, in the S-1/A) is a usable year, so dates run from the listing, 2012-06-29; the first session builds to 2017-12-29 and 2018-2021 is a session of its own. The coordinating session checked the rules text: the mirror test speaks of listed one-off benefits, and accounting changes (ASU 2009-13, +$6.39M of revenue in that year) stay in. Every date to 2017 rests on that one year: tell the owner.
- 2026-12-24, ORCL: 2014-2017 starts on 2014-01-03, a day of the week that 2013-12-31 already covers (LATER_RANGES says the Monday after). Accepted: 53 stocks of the collection hold both dates. ORCL ends with 991 dates; the ORCL section must say so.
