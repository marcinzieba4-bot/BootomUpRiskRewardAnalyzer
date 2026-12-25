# Batch GE, DIS, AIG, HPQ, MDT, CVS, USB, FNMA: state of the coordinating session

Coordinator: session_01XUZFMmdg6TZRBnKDMYcJis, branch claude/practical-bohr-alyc6t. Temporary folder: retro/briefs/ leaves the repository before the merge.

- **Why these:** retro/HISTORICAL_UNIVERSE.md (the owner asked on 2026-12-25 for the stocks the history lacks, "in 2008 there should be other stocks set").
- **Base:** the default branch claude/worst-case-valuation-analysis-5owe6 at 4cb65d5236 (177 stocks with models, ACN included; 159,154 staged models).
- **Each finished range:** SCRATCH=<dir> chk.sh T RANGE BASE_REF, read its log, terms.sh T, then step.sh (state row, merge, push). The next range starts from this branch,
  with LATER_RANGES.md, T's LATER_POINTERS (prepare_batch.py) and the closing notes of the session before.
- **Ranges:** 2008-2009, 2010-2013, 2014-2017, 2018-2021, 2022-2026 (to 2026-12-18, as the other tickers).
- **Final step:** all_years_summary --check for the eight, rebuild the index, status lines, remove retro/briefs. No pull request unless the owner asks.

| Ticker | Range | Session | Started (UTC) | State |
|---|---|---|---|---|
| GE | 2008-2009 | session_01XUZFMmSwvATaVehvLg8xMR | 12-25 12:52 | merged: 105 dates, CHEAP 105, all BUY (FY08's 1.78 stands through 2009 without a guide: last four quarters would turn 12 dates RICH, a three-year window 13) |
| DIS | 2008-2009 | session_01XUZFMj1URrdBXKuzt27qjb | 12-25 12:52 | merged: 105 dates, CHEAP 105, all BUY (three-year window 52 classes, five-year 16); Yahoo's 2007 factor undone as a distribution |
| AIG | 2008-2009 | session_01XUZFMmEHfecEvckzoJVsnk | 12-25 12:52 | merged: 105 dates, CHEAP 87, RICH 16, FAIR 2 (FY2007 kept at GAAP 2.39: excluding it turns 18 dates of spring 2008 CHEAP) |
| HPQ | 2008-2009 | session_01XUZFMmUCL8FCgM3omdtsW7 | 12-25 12:52 | merged: 105 dates, CHEAP 105, all BUY (GAAP EPS, history from FY2003 after the FY2002 loss; signals at BEAR 20 classes, three-year window 10, FY2005 out 2) |
| MDT | 2008-2009 | session_01XUZFMks1z8ZvHWRZ1EWs72 | 12-25 12:52 | merged: 105 dates, CHEAP 105, all BUY (EPS without special charges; reported EPS moves no class) |
| CVS | 2008-2009 | session_01XUZFMiLVQ7WwmB575rz3NB | 12-25 12:52 | merged: 105 dates, CHEAP 103, FAIR 2 (Caremark kept in reported growth: 27-29 of the first 30 dates would change class without it, mostly to RICH) |
| USB | 2008-2009 | session_01XUZFMhe72aKRpJD2ZJREoA | 12-25 12:52 | merged: 105 dates, CHEAP 48, FAIR 33, RICH 24 (company EPS for 1999-2002 instead of GAAP would move 43 classes); Yahoo's series is the Firstar line |
| FNMA | 2008-2009 | session_01XUZFMj1Myj3VXNeg8E8vAA | 12-25 12:52 | merged: 105 dates, CHEAP 105 (FY2006's 3.64 anchors every date, 69 of them in conservatorship) |
| FNMA | 2010-2013 | session_01XUZFMn6pEPPVZrHFN3j3t2 | 12-25 13:16 | merged: 209 dates, CHEAP 197, RICH 12 (FY2006's 3.64 anchors to 2013-03-28, then FY2012's 0.24, which the 10-K says is not available to common stockholders; FY2012 out moves 12 classes) |
| USB | 2010-2013 | session_01XUZFMj7MtNosBqerWUkPS9 | 12-25 13:18 | merged: 209 dates, RICH 184, FAIR 19, CHEAP 6 (FY2008 and FY2009 excluded 82 classes, FY2009 alone 23, the 2010 slides' growth words as a guide 23, FY1999-2002 basis 13, FY2001 out 12) |
| MDT | 2010-2013 | session_01XUZFMkyJ2JWk1f53ckrt11 | 12-25 13:18 | merged: 209 dates, CHEAP 191, FAIR 2, RICH 16, all BUY (five-year window 83 classes, three-year 144; convertible interest kept in 5; reported EPS 3) |
| HPQ | 2010-2013 | session_01XUZFMiL4MJ4Boz2AY8Eoat | 12-25 13:21 | merged: 209 dates, CHEAP 209, all BUY (three-year window 38 classes, five-year 13; FY2012 a loss and a gap, FY2011's 3.32 stands; a fresh start from FY2013 moves 6) |
| DIS | 2010-2013 | session_01XUZFMmDMMe8ZEFuh8o8ikq | 12-25 13:21 | merged: 209 dates, CHEAP 132, FAIR 42, RICH 35 (five-year window 163 classes, three-year 165, last four quarters 33, every year as reported 22); corrected the buyback sentence in 48 models of 2009 (display only, 0 classes, outcomes untouched) |
| CVS | 2010-2013 | session_01XUZFMjB7s3FvMay9NnJUfy | 12-25 13:21 | merged: 209 dates, CHEAP 190, RICH 14, FAIR 5 (five-year window 96 classes, growth at same-store sales 70, reported EPS for 2001-2006 24, adjusted EPS 9) |
| GE | 2010-2013 | session_01XUZFMhiddTLqgnifEnM8QC | 12-25 13:21 | merged: 209 dates, RICH 166, CHEAP 36, FAIR 7 (FY2009's 42% EPS fall as BEAR 56 classes, five/three-year window 42/43, BASE flat 28, last four quarters 24) |
| AIG | 2010-2013 | session_01XUZFMj7ZnXmkQhjQ1uLXoP | 12-25 13:31 | merged: 209 dates, CHEAP 163, RICH 46 (FY2007's 22.75 anchors 163 dates until the FY2012 10-K brings 4.44; the company's normalized 2010 EPS would move 41 classes, operating EPS 52, a flat share count 36) |
| USB | 2014-2017 | session_01XUZFMi8YoGTcK7LCjNEzjx | 12-25 13:37 | merged: 208 dates, RICH 208, all AVOID (no encoding choice moves more than 3 classes); the 2013 investor-day slide (6-8% growth, a picture) is missing from the words of the models of 2013-09-13 to 2016-09-09: text only, left as is |
| MDT | 2014-2017 | session_01XUZFMjg4AEwtYAusS148L5 | 12-25 13:41 | merged: 208 dates, RICH 208 (reported EPS from fiscal 2015, when the company's figure starts to leave out amortization; the seam sets BEAR at -36.9% a year from 2015-06-03; no encoding call moves a class, signals at XBULL 57) |
| FNMA | 2014-2017 | session_01XUZFMitG6jxHEXQrhKwrpa | 12-25 13:42 | merged: 208 dates, RICH 206, CHEAP 1, FAIR 1 (FY2012's 0.24 anchors to 2017-02-10, then FY2016's 0.01 at 226x-415x; FY2013-FY2015 are losses per share after Treasury's dividends; FY2012 out moves 141 classes, EPS before Treasury's dividends 116) |
| CVS | 2014-2017 | session_01XUZFMjdUd7UfxzQfRmvQG1 | 12-25 13:46 | merged: 208 dates, RICH 163, CHEAP 41, FAIR 4 (Omnicare and Target kept in growth 38 classes and 34 of the 41 CHEAP dates; five-year window 44; EPS without one-offs 21, adjusted 25; share-count term 15) |
| GE | 2014-2017 | session_01XUZFMnLUkmS4UNjpJipi1p | 12-25 13:46 | merged: 208 dates, RICH 197, CHEAP 7, FAIR 4 (the 2017 target of 1.60-1.70 is on the company's operating basis and not used: 37 classes at 1.65; FY2015 excluded for the GE Capital exit charges; no filing of the range states the November 2017 dividend cut, so 0.24 a quarter stands) |
| DIS | 2014-2017 | session_01XUZFMhtFL1ZkViDSC3HeVu | 12-25 13:48 | merged: 208 dates, RICH 204, FAIR 4 (five-year window 42 classes, three-year 68, last four quarters 25); STREAMING in scope from the releases' own subscriber words, labels only |
| HPQ | 2014-2017 | session_01XUZFMihLGy1ukE1VebMseC | 12-25 13:54 | merged: 208 dates, CHEAP 117, FAIR 52, RICH 39 (the 2015 separation as a distribution, the ABT and COP rule: read as a split all 113 later dates turn RICH; linked bases, the MO encoding, 55; window without HPE 83; non-GAAP EPS 83) |
| AIG | 2014-2017 | session_01XUZFMiD5enAksP8S4gRgYt | 12-25 13:57 | merged: 208 dates, RICH 180, CHEAP 28 (2011 share exchange as a yearly trend in BASE 43 classes, 67 measured from 2011; operating EPS unused 28; FY2010-11 excluded 28; FY2016 out as a loss) |
| USB | 2018-2021 | session_01XUZFMjxcp3pqnSMxmd4LyW | 12-25 14:05 | merged: 209 dates, RICH 117, CHEAP 85, FAIR 7 (FY2017 EPS the company's $3.42 without notable items 2 classes; FY2020 reserve build kept 5; FY2008-09 kept 24; 2019 expectations as BASE 15) |
| FNMA | 2018-2021 | session_01XUZFMjxkVxHfXRNZ8KTvrz | 12-25 14:10 | merged: 209 dates, RICH 73, FAIR 63, CHEAP 73 (anchors of $0.01, $0.57, $0.03 as filed; FY2020 $0.00 out as no P/E 45 classes; FY2018 $0.57 kept 72; the class follows the anchor, all dates in conservatorship) |
| MDT | 2018-2021 | session_01XUZFMm99bRpHA5iWBZZYVG | 12-25 14:13 | merged: 209 dates, RICH 209 (EPS as reported; company's own EPS basis 0 classes, 12 tiers; FY18 kept with the tax charge 0; three/five-year P/E window 2/1 classes) |
| DIS | 2018-2021 | session_01XUZFMn1T25LUqS8i5QN6WV | 12-25 14:15 | merged: 209 dates, RICH 121, CHEAP 59, FAIR 29 (EPS as reported from FY2019 since the company's figure also strips recurring amortization, the CMCSA rule: company's figures 26 classes; FY2020 out as a loss, kept at $2.02 13; growth as published through the 21CF deal 43) |
| CVS | 2018-2021 | session_01XUZFMi8R7AvJQTWqDytzBg | 12-25 14:17 | running |
| GE | 2018-2021 | session_01XUZFMjZuoykyzb58nGN4Cz | 12-25 14:20 | running |
| HPQ | 2018-2021 | session_01XUZFMkWWCq1rQkosKa4WAr | 12-25 14:24 | merged: 209 dates, CHEAP 181, FAIR 28 (the 2015 separation encoding: read as a split 187 classes move, window after it 161; FY2018 $3.26 kept on the net tax test, out on the gross figure 22; withdrawn FY2020 guide encoded 0) |
| USB | 2022-2026 | session_01XUZFMjFBBUcBu4XQXEoLY2 | 12-25 14:27 | merged, complete to 2026-12-18 (990 dates): 259 dates, CHEAP 125, RICH 93, FAIR 41 (FY2020+FY2021 out 67 classes; FY2022-24 at GAAP instead of the company's figures without notable items 51; revenue guides encoded, without them 5) |
| AIG | 2018-2021 | session_01XUZFMjVBJfWMW9wEmYXNBR | 12-25 14:27 | merged: 209 dates, RICH 160, CHEAP 31, FAIR 18 (FY2017, FY2018, FY2020 out as distorted; FY2015 kept with its reserve charge is the largest call, 106 classes; years let in at cents of EPS 66; company adjusted figures 54) |
| FNMA | 2022-2026 | session_01XUZFMjdNvpYDiPGqizB9Vg | 12-25 14:30 | merged, complete to 2026-12-18 (990 dates): 259 dates, RICH 154, CHEAP 102, FAIR 3 (one cent of FY2021 is the anchor on 253 dates: left out 70 classes; $0.00 years FY2022-25 out 53; the class is the share price in other words, caution on every model) |
| MDT | 2022-2026 | session_01XUZFMiGeiGBs375Hf9oFFa | 12-25 14:43 | running |
| HPQ | 2022-2026 | session_01XUZFMix2ZawjfT14QQtpVm | 12-25 14:55 | running |
| DIS | 2022-2026 | session_01XUZFMj1asXDmUmdx9gmmeV | 12-25 14:55 | running |
| AIG | 2022-2026 | session_01XUZFMhkv3Nasqv1oAota7y | 12-25 14:59 | running |

## Decisions given to sessions

- 2026-12-25, FNMA (its own answer to the first question, accepted): usable years 1998-2006; FY2007 and FY2008 are losses, so FY2006's EPS of 3.64 anchors every date of 2008-2009; 105 dates, none refused. From September 2008 the P/E is about 0.2-0.5x a 2006 EPS: the classes say little there. Tell the owner.
- 2026-12-25, AIG (its own answer to the first question, accepted): 105 dates, none refused; FY2008 out as a loss, FY2007 kept at GAAP 2.39 (47.80 after the 1:20 split) and anchors every date from the Q4 2007 print. Same limit as FNMA: a pre-collapse anchor. Tell the owner.
- 2026-12-25, HPQ scoring note (open, for the owner): Yahoo books the November 2015 separation as a 2202:1000 factor, so outcome windows that cross it count the separated business as reinvested in HPQ (two-year windows of the last 9 dates of 2013, three-year windows from November 2012). No shared code changed.
- 2026-12-25, AIG scoring note (open, for the owner): Yahoo books the warrant distribution of January 2011 as an 8.70 dividend on 2011-01-20 and the scoring counts it; no filing read gives that value. Without it 10 CHEAP calls that held would not (2009-08-07, 2009-08-14, 2010-01-15 to 2010-03-05). No shared code changed.
- 2026-12-25, HPQ 2015 separation (open, for the owner): encoded as a distribution with the history kept until the recast of 2016-04-27, the rule of ABT and COP. It decides every class from 2015-11-06: 85 CHEAP and 28 FAIR as built, all RICH if read as a split, 55 classes with MO's linked bases. Accepted as the existing rule; a change is a method decision.
- 2026-12-25, DIS FY2020 (open, for the owner): reported loss of $1.57, the company's figure $2.02 also strips recurring deal amortization; the session reads the figure without one-offs alone as a loss and leaves the year out (13 classes, Aug-Nov 2021, if kept at $2.02). Accepted as the CMCSA rule applied to the loss rule.
