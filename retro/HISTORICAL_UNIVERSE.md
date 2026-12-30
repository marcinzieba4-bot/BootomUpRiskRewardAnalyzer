# Which stocks the history needs, by year (2026-12-25)

**The question (owner, 2026-12-25):** the staged tickers were chosen from today's market. A history that starts in 2008 should
also hold the stocks that mattered then.

**The rule:** a company belongs if it was among the 50 largest holdings of the SPDR S&P 500 ETF Trust in the annual report
filed just before a range starts. The lists are filings (form N-30D, SEC CIK 0000884394), so the choice uses nothing later
than its own date. The list chooses tickers only: no rank or weight enters a model.

| Range | Holdings as of | Filed | Accession |
|---|---|---|---|
| 2008-2009 | 2007-09-30 | 2007-12-04 | 0000950135-07-007280 |
| 2010-2013 | 2009-09-30 | 2009-11-30 | 0000950123-09-066888 |
| 2014-2017 | 2013-09-30 | 2013-11-29 | 0001193125-13-457894 |
| 2018-2021 | 2017-09-30 | 2017-11-29 | 0001193125-17-355427 |
| 2022-2026 | 2021-09-30 | 2021-11-29 | 0001193125-21-342303 |

## Top-50 names the repository lacked (rank at each snapshot; "-" = outside the top 100)

| Company | 2007 | 2009 | 2013 | 2017 | 2021 | Yahoo prices | State |
|---|---|---|---|---|---|---|---|
| General Electric (GE) | 2 | 3 | 6 | 16 | 73 | yes | batch of 2026-12-25 |
| American International Group (AIG) | 11 | - | 44 | 90 | - | yes | batch of 2026-12-25 |
| Hewlett-Packard (HPQ) | 20 | 16 | 89 | - | - | yes | batch of 2026-12-25 |
| Walt Disney (DIS) | 39 | 39 | 31 | 30 | 16 | yes | batch of 2026-12-25 |
| Medtronic (MDT) | 43 | 48 | 66 | 45 | 46 | yes | batch of 2026-12-25 |
| Fannie Mae (FNMA; FNM until 2010) | 49 | - | - | - | - | yes (over the counter today) | batch of 2026-12-25 |
| CVS Caremark (CVS) | 50 | 37 | 48 | 58 | 74 | yes | batch of 2026-12-25 |
| U.S. Bancorp (USB) | 51 | 47 | 50 | 54 | 95 | yes | batch of 2026-12-25 |
| DowDuPont (now DD) | 69 (DuPont) | 74 | 64 | 28 | - | yes, a spliced series | open: three registrants, DOW is already a ticker |
| Wachovia (WB) | 28 | gone | | | | no | blocked: no price series |
| Time Warner (TWX) | 38 | 59 | 58 | 60 | gone | no | blocked: no price series |
| Dell (the company taken private in 2013) | 45 | 80 | gone | | | no | blocked: no price series |
| Merrill Lynch (MER) | 46 | gone | | | | no | blocked: no price series |
| Wyeth (WYE) | 48 | 30 | gone | | | no | blocked: no price series |
| Schering-Plough (SGP) | 61 | 41 | gone | | | no | blocked: no price series |
| Monsanto (MON) | 68 | 44 | 62 | 98 | gone | no | blocked: no price series |
| Celgene (CELG) | - | 83 | 57 | 41 | gone | no | blocked: no price series |

**Blocked names.** Yahoo's chart API, the only price source of `retro_tool.py`, returns nothing for a delisted symbol
(checked 2026-12-25: LEH, WB, MER, WYE, MON, EMC, TWX and the old DELL and GM). Their filings are on EDGAR, so a daily price
file for the delisted share is the one thing missing. Until the owner supplies one, the history holds the large companies of
2008 that survived or still trade (Fannie Mae, AIG) and lacks those that were absorbed.

## Next in line (ranks 51-100 at some snapshot, not in the repository)

- **Priced by Yahoo, not yet built:** Simon Property, EOG, CME, General Motors (from 2010), Motorola Solutions, American Tower
  (the two property trusts and EOG fit the earnings-multiple method poorly); last and doubtful: Marathon Oil (to 2024),
  Freddie Mac (FNMA's limits). Built on 2026-12-25 (below): MetLife, Bank of New York Mellon (folder BNY), PNC, eBay, Biogen, Apache (APA),
  FedEx, Travelers; then Prudential, General Dynamics, Baxter, Corning, Applied Materials, State Street, TJX, Allstate.
- **No price series:** Sprint Nextel, News Corp / Twenty-First Century Fox, Walgreen, EMC, Anadarko, Anheuser-Busch,
  Yahoo!, Alcoa (the old company), Lehman Brothers, Washington Mutual, Transocean (old), Medco, XTO, Express Scripts,
  Allergan, Aetna, Viacom.

**Limits.** The rule ranks S&P 500 members only (no European names), counts share classes once, and uses five snapshots,
so a company large only between two of them is missed. The tables were read from the filings by script on 2026-12-25.

## Built on 2026-12-25: GE, DIS, AIG, HPQ, MDT, CVS, USB, FNMA

Each had 990 weekly dates in `staging/retrospective/` when built, 2008-01-04 to 2026-12-18, none refused (one more, 2026-12-24, since the gap fills of 2026-12-29 and 30). Classes over all years:

| Ticker | CHEAP | FAIR | RICH |
|---|---|---|---|
| GE | 539 | 47 | 404 |
| DIS | 354 | 75 | 561 |
| AIG | 417 | 30 | 543 |
| HPQ | 673 | 118 | 199 |
| MDT | 362 | 27 | 601 |
| CVS | 649 | 15 | 326 |
| USB | 264 | 100 | 626 |
| FNMA | 478 | 67 | 445 |

Checked on the merged branch: every date rebuilds byte for byte, the point-in-time run changes nothing beside the day stamp, the all-years tables match,
the firewall at each range's cutoff changes no file, and each new anachronism term is in no earlier model of any ticker. Method notes are in each
ticker's paragraph of `retro/TICKERS.md` and its section of `retro/README.md`. The `FINDINGS.md` files and outcomes are hindsight, never inputs.

### Open calls for the owner (each accepted under an existing rule; a change is a new method version and a full re-run)

- 2026-12-25, FNMA (its own answer to the first question, accepted): usable years 1998-2006; FY2007 and FY2008 are losses, so FY2006's EPS of 3.64 anchors every date of 2008-2009; 105 dates, none refused. From September 2008 the P/E is about 0.2-0.5x a 2006 EPS: the classes say little there. Tell the owner.
- 2026-12-25, AIG (its own answer to the first question, accepted): 105 dates, none refused; FY2008 out as a loss, FY2007 kept at GAAP 2.39 (47.80 after the 1:20 split) and anchors every date from the Q4 2007 print. Same limit as FNMA: a pre-collapse anchor. Tell the owner.
- 2026-12-25, HPQ scoring note (open, for the owner): Yahoo books the November 2015 separation as a 2202:1000 factor, so outcome windows that cross it count the separated business as reinvested in HPQ (two-year windows of the last 9 dates of 2013, three-year windows from November 2012). No shared code changed.
- 2026-12-25, AIG scoring note (open, for the owner): Yahoo books the warrant distribution of January 2011 as an 8.70 dividend on 2011-01-20 and the scoring counts it; no filing read gives that value. Without it 10 CHEAP calls that held would not (2009-08-07, 2009-08-14, 2010-01-15 to 2010-03-05). No shared code changed.
- 2026-12-25, HPQ 2015 separation (open, for the owner): encoded as a distribution with the history kept until the recast of 2016-04-27, the rule of ABT and COP. It decides every class from 2015-11-06: 85 CHEAP and 28 FAIR as built, all RICH if read as a split, 55 classes with MO's linked bases. Accepted as the existing rule; a change is a method decision.
- 2026-12-25, DIS FY2020 (open, for the owner): reported loss of $1.57, the company's figure $2.02 also strips recurring deal amortization; the session reads the figure without one-offs alone as a loss and leaves the year out (13 classes, Aug-Nov 2021, if kept at $2.02). Accepted as the CMCSA rule applied to the loss rule.
- 2026-12-25, DIS FY2023 (open, for the owner, with the FY2020 note): reported $1.29 is 0.44 times the EPS without one-offs (amortization aside), so the year fails the one-off test and is excluded; kept instead it moves 4 to 11 classes. The last three dates of 2026 are CHEAP only with the 53rd week in published growth (FAIR without it).
- 2026-12-25, GE FY2022 (open, for the owner): the FY2024 10-K restates 2022 to a profit of $0.97; the session keeps it out because it was excluded as a distorted year and $0.97 still fails that test ($1.34 of listed charges). Read as 'a restated profit returns, however small', 69 classes move to CHEAP from 2025-05-16. Accepted as the distorted-year rule.
- Patterns across the eight (hindsight about the method, hypotheses only): a stale anchor year sets the class for years where later years are losses or
  distorted (FNMA throughout, AIG 2008-2021, GE 2018-2025, HPQ 2012); the ten-year P/E window is the largest sensitivity for DIS, MDT, CVS and GE;
  the reported-or-company EPS basis is the largest for HPQ, AIG, DIS and USB after 2021.
- Small items: USB's revenue guides have no field in `controls.py` (it skips them; the session tested them with a script it did not commit);
  HPQ 2022-2026 has 63 selftext misses its session read but did not trace one by one; the USB term dates "Durbin Amendment" and "CCAR" rest on the
  session's own knowledge; FNMA's nine months of 2026 print $0.21, so the FY2026 10-K would probably replace the one-cent anchor.

## Built on 2026-12-25, second batch: MET, BNY, PNC, EBAY, BIIB, APA, FDX, TRV

Each had 990 weekly dates in `staging/retrospective/` when built, 2008-01-04 to 2026-12-18, none refused (one more, 2026-12-24, since the gap fills of 2026-12-29 and 30); BIIB has 985 from 2008-02-07 (five dates of
January 2008 are refused for want of usable years, `GATE.md`). The folder BNY is Yahoo's symbol; its models print BK until 2026-06-18. Classes over all years:

| Ticker | CHEAP | FAIR | RICH |
|---|---|---|---|
| MET | 608 | 45 | 337 |
| BNY | 423 | 32 | 535 |
| PNC | 361 | 176 | 453 |
| EBAY | 655 | 65 | 270 |
| BIIB | 586 | 55 | 344 |
| APA | 472 | 83 | 435 |
| FDX | 395 | 156 | 439 |
| TRV | 154 | 161 | 675 |

Checked on the merged branch (906bddd90b): every date rebuilds byte for byte, the point-in-time run changes nothing beside the day stamp, the all-years
tables match, the firewall at each range's cutoff changes no file, and each new anachronism term is in no earlier model of any ticker. Method notes are
in each ticker's paragraph of `retro/TICKERS.md` and its section of `retro/README.md`. The `FINDINGS.md` files and outcomes are hindsight, never inputs.

### Open calls for the owner, second batch (each accepted under an existing rule; a change is a new method version and a full re-run)

- 2026-12-25, APA FY2012 (open, for the owner): $1,790M of listed one-offs against $1,925M of income leaves 52% of the year, the line is 50%; all 47 dates from 2013-02-15 are RICH on it and CHEAP without it. With BIIB FY2005 (49.8%, out) the second near call at the one-off test's threshold in this batch.
- 2026-12-25, PNC 2006-2010 EPS (open, for the owner; the session asked for a check): the company's figures on net income stay after the FY2009 10-K moved the servicing business to discontinued operations, because the company printed 2008 and 2009 unchanged after that day. JPM, BAC and USB follow the UNP trucking rule there (restated GAAP from continuing operations; 2006 then leaves by the mirror test): 67 classes, all dearer; for 2006 and 2007 alone, which no later document reprints, 11. Decided before any class was seen; merged as built, but it is not the peers' treatment.
- 2026-12-25, BIIB 2004-2006 (open, for the owner): the three years are out by the one-off test, 2005 at 49.8% against the 50% line, so the history starts in 2007. In 2010-2013 keeping one or more of them moves 140-154 of 209 classes, all cheaper. Kept as the frozen rule. Also: the haemophilia distribution of early 2017 has no Yahoo factor or dividend, a scoring matter for windows that cross it.
- 2026-12-25, MET FY2012 (open, for the owner; the session asked for a look): reported EPS is 47% of EPS without the goodwill impairment and tax benefit, under the 50% line, so the year is out as distorted; kept, 47 classes go CHEAP to RICH. Third call within three points of the one-off test's line in this batch (APA FY2012 52% in, BIIB FY2005 49.8% out).
- 2026-12-25, APA 2014-2017 (open, for the owner; the session asked for a look): (1) the recast 8-K of 2016-08-05 (successful efforts) restates FY2012 to $1.00 and makes FY2013 a loss; FY2012 becomes the anchor of the last 74 dates at 39-67x. No filing lists one-offs on the new basis, so the year's earlier narrow pass (52%) stands; the old item list against the new income fails at 21%, FY11's $4.48 would stand and 45 classes go to CHEAP, all from 2017-02-24. The printed $1.00 against $1.24 implied by its own table: 6. (2) Disclosed by the session: its download held filings of January to March 2018 and it saw the Q4 2017 release's adjusted-earnings table while locating rows; nothing cites it, and my leak scan finds 0 hits and no 2018 date in the fact sheet.
- 2026-12-25, PNC 2006-2010 EPS, continued: in 2014-2017 the UNP trucking reading moves 63 of 208 classes for all five years (all FAIR to RICH) and 79 for 2006-2007 alone (all cheaper): the two readings pull in opposite directions. Merged basis kept.
- 2026-12-25, EBAY 2014-2017 (open, for the owner): (1) the PayPal distribution of 2015-07-17 is encoded by the spin-off rule and decides every class from August 2015: 96 of 208 classes if Yahoo's 2376:1000 is read as a split, 94 with a P/E window starting after it, 76 with FY2011-FY2015 priced without PayPal. Scoring (retro_tool.py outcome) treats the factor as a split, so returns across 2015-07-20 put PayPal's value back into eBay, as for HPQ. (2) The 2014 GAAP ranges hold the $3,039M tax charge and are used as published: $0.065, 738-879x, 38 RICH dates. (3) GAAP over non-GAAP: 105. (4) Disclosed by the session: its first scan printed the outlook lines of the Q4 FY17 release (2018-01-31); nothing of it is used, and the fact sheet holds no 2018 date (my check).
- 2026-12-25, MET 2014-2017 (open, for the owner): (1) FY2016 is kept at $0.63 (listed one-offs $636M after tax against $697M of income: 52%), giving 74-89x and 39 RICH dates; a $257M charge for modeling improvements is not counted as a one-off because it sits in the yearly assumption-review line, and counting it would exclude the year (13 classes). Fourth call within three points of the one-off test's line in this batch. (2) Scoring: retro_tool.py outcome treats Yahoo's 1122:1000 of 2017-08-07 (Brighthouse) as a split, so the distributed value goes back into MET; two-year windows cross it from August 2015, three-year ones from August 2014. Same matter as EBAY/PayPal and HPQ.
- 2026-12-25, BIIB scoring (open, for the owner): the Bioverativ distribution (8-K 0000875045-17-000007, accepted 2017-02-02 07:46 ET; one share for every two Biogen shares, distributed 2017-02-01) has no Yahoo factor or dividend and Yahoo has no BIVV series, so its value is not established (BIIB closed $281.69 on 02-01 and $264.23 on 02-02, the day's market move included). Every return window crossing 2017-02-02 is too low: 104 two-year windows (2015-02-06 to 2017-01-27) by about 4 to 8 points, about 6 more CHEAP calls would hold; three-year windows of earlier dates too. Outcomes are labels; no shared code changed.
- 2026-12-25, APA 2018-2021 (open, for the owner): every one of the 209 dates is anchored on FY2012's restated $1.00, six to nine years old, because FY2013-16, FY2019 and FY2020 are losses, FY2017 fails the mirror test ($1,251M of benefits in $1,304M of income) and FY2018 the one-off test ($721M of charges against $40M). Usable years per vintage fall from 4 to 2 and nothing is refused. Sensitivities: FY2011's $4.48 as the anchor 73 classes; FY2017 and/or FY2018 kept 37 to 138; a five-year window 94; BASE on production 68. All robustness variants agree on only 79 of 209 dates. The stale-anchor case of this batch, as FNMA and AIG in the first.
- 2026-12-25, BIIB scoring, continued: the FY2017 10-K adjusts its Q1 2017 prices for the Bioverativ distribution; its low of $254.15 against the traded low of $271.43 on 2017-01-25 implies a factor of about 0.9363 (the 2018-2021 session's inference, not stated in the filing). No outcome window of 2018-2021 crosses 2017-02-02.
- 2026-12-25, APA 2022-2026 (open, for the owner): FY2023 passes the mirror test by a hair: income is 1.985 times the year without its net one-off benefits, the line is 2. With the unrealized derivative line counted it is 2.042 and out; counted gross it is also out. If out: 10 classes and 29 tiers move and the last date (2026-12-18) goes from RICH to FAIR. Also: Callon's revenue is in BASE from Q2 2024 but its shares are not (the DVN and Coterra flaw): 23 classes on revenue a diluted share. FINDINGS.md says CHEAP began to clear the hurdle from May 2024; one date in March (2024-03-28) did too, the tables are right.
- 2026-12-25, EBAY 2022-2026 (open, for the owner): FY2021, FY2022 and FY2023 are out (marks on the Adevinta stake and other investments) and the 2022 GAAP ranges are guided losses, so FY2020's $3.46 is the anchor on 121 dates to October 2024, up to four years old (the FCX and GE precedent: no limit). FY2020 out too: 121 classes; FY2021 kept at $0.38: 150; a three-year window 108. A stale-anchor case like APA 2018-2021.
- 2026-12-25, FDX scoring (for the owner): retro_tool.py outcome multiplies closes after 2026-06-01 by Yahoo's 1.241 for earlier as-of dates, crediting the freight shares as if swapped for FDX shares that day. Here the factor fits the distribution's value (FDXF's when-issued close of $160.37 on 2026-05-29, half a share, implies 1.242), so the credit looks right, unlike BIIB (no factor at all). Of the 29 dates whose two years cross the day the median return is +40% with it and +13% without; 2 of 27 RICH calls hold with it, 24 without. So for spin-offs the split-style credit is the better scoring where Yahoo's factor exists (HPQ, EBAY, MET, FDX); BIIB alone lacks one.
- 2026-12-25, BIIB 2022-2026 (open, for the owner): every release guides non-GAAP EPS only, so the rollover rule keeps the last full year's GAAP EPS ($10.40, $20.87, $7.97, $11.18, $8.79) and the class flips with the anchor year on each 10-K's day: 2022, 2024 and 2026 RICH, 2023 and most of 2025 CHEAP. The non-GAAP ranges on the GAAP history would move 168 of 259 classes, EPS without listed one-offs 104. FY2022 is kept (listed items net to a $662.8M gain, 127.8% on the test); its gains alone, losses left in, would fail the mirror test (262%): 57.
- Patterns across the eight (hindsight about the method, hypotheses only): (1) years within a few points of the one-off test's line decide about 300 dates
  (APA FY2012 52% in, BIIB FY2005 49.8% out, MET FY2012 47% out, MET FY2016 52% in, EBAY FY2018 and APA FY2023 on the mirror side); (2) a stale anchor
  year sets the class where later years are losses or excluded (APA 2016-2021 on a restated FY2012, EBAY mid-2022 to October 2024 on FY2020);
  (3) how the ten-year window treats a distribution decides EBAY from August 2015 and MET in 2018-2021; (4) growth as reported includes acquired revenue
  (PNC 2009, FDX FY2017, APA 2024) and one-off gains (BNY Q3 2014, Q4 2019); (5) the reported-or-company EPS basis is the largest call for BIIB 2022-2026,
  MET, EBAY and BNY; (6) PNC keeps the company's figures for 2006-2010 where JPM, BAC and USB take restated GAAP: the one inconsistency between peers.
- Small items: several sessions searched new anachronism terms only in fact sheets and builders (the coordinator searched all models each time);
  picture decks were read by eye for PNC (2017, 2018, 2022, 2025-09-08); the APA 2014-2017 and EBAY 2014-2017 sessions saw one release each from just
  after their range and disclosed it (no fact cites it; no later date in either sheet); 'Versant' is an anachronism term of another ticker but also the name
  of an insurer MetLife bought in December 2020, so MET's models leave the name out: the term list has no ticker scope.

## Built on 2026-12-25, third batch: PRU, GD, BAX, GLW, AMAT, STT, TJX, ALL

Each had 990 weekly dates in `staging/retrospective/` when built, 2008-01-04 to 2026-12-18, none refused (one more, 2026-12-24, since the gap fills of 2026-12-29 and 30). Classes over all years:

| Ticker | CHEAP | FAIR | RICH |
|---|---|---|---|
| PRU | 568 | 128 | 294 |
| GD | 316 | 14 | 660 |
| BAX | 840 | 44 | 106 |
| GLW | 300 | 94 | 596 |
| AMAT | 534 | 116 | 340 |
| STT | 445 | 86 | 459 |
| TJX | 325 | 89 | 576 |
| ALL | 546 | 110 | 334 |

Checked on the merged branch (5e160cda1c): every date rebuilds byte for byte, the point-in-time run changes nothing beside the day stamp, the all-years
tables match, the firewall at each range's cutoff changes no file, and each new anachronism term is in no earlier model of any ticker. Some sessions
added no term, judging that their models print no new name; that judgement was not re-checked. Method notes are in each ticker's paragraph of
`retro/TICKERS.md` and its section of `retro/README.md`. The `FINDINGS.md` files and outcomes are hindsight, never inputs.

### Open calls for the owner, third batch (each accepted under an existing rule; a change is a new method version and a full re-run)

- 2026-12-25, age of the anchor year (open, for the owner): where later years are refused as losses or as distorted, an old year stays in force.
  BAX: fiscal 2021 on 193 dates to 2026-12-18, almost five years old, CHEAP/BUY on all 259 dates of 2022-2026 while the price fell to $25.75.
  ALL: FY2021 to 2025-01-31, 37 months. GLW: 2015 to 2019-01-25 and FY2022 to 2026-01-23, 37 months each. AMAT: the FY2011 anchor, 26-36 months,
  in 2014. PRU: FY2012's $0.91 up to 26 months, FY2019 24 months. TJX: $2.67, 24 months. With APA and EBAY of the second batch.
- 2026-12-25, uncapped growth from one quarter in BASE (open, for the owner): PRU 2012-13 (+358% on ten dates), 2021 (33 of 34 CHEAP dates) and
  2024-11-01 to 2025-02-07 (+136%, 15 dates); TJX May 2020 to November 2022 (growth against quarters with closed stores, about 90 dates over two
  ranges); AMAT's last six dates (FAIR/BUY at +58%, RICH capped at +20%).
- 2026-12-25, a distribution in the ten-year window (open, for the owner): BAX from 2015-07-01 compares prices that held the distributed business
  with restated EPS; in 2018-2021 one footing, or the distribution read as a split, moves 136 of 209 classes. With EBAY, MET and HPQ.
- 2026-12-25, EPS basis of the financials (open, for the owner): STT changes basis twice (operating to FY2009, GAAP FY2010-16, the company's figure
  from FY2017 with repositioning read as one-off in six years of eight; GAAP moves 52 and 60 classes in the last two ranges). PRU on adjusted
  operating income moves 30, 197, 136 and 120 classes by range. ALL on adjusted net income 74 to 129. With MET of the second batch.
- 2026-12-25, the one-off test's threshold (open, for the owner): near misses GLW FY2005 (44%), AMAT FY2013 (46%); PRU keeps FY2017 with its tax
  benefit and FY2018 with its long-term care charge (28 and 88 classes); GLW FY2023-24 are out with constant currency counted among the listed
  items, in on the plain one-offs (10 classes); BAX fiscal 2023, restated to a small profit, stays out (96 dates CHEAP to RICH if kept).
- 2026-12-25, acquired or consolidated revenue in growth (open, for the owner): GLW 2014-2017 (52 classes), GD 2018-2021 (36, among them all 28
  CHEAP dates of 2018-10 to 2019-07). The filings print pro forma growth.
- 2026-12-25, the ten-year P/E window on steady growers (open, for the owner): GD is RICH on 660 dates, almost all from January 2013, GLW on every
  date from 2016 to early 2025, TJX on most dates from 2014, as TRV was; a three-year window moves 20 to 123 classes by range.
- 2026-12-25, 2008-2009 (note): 96% of this batch's dates are CHEAP; the class follows the market cycle there.
- 2026-12-25, filings not made (note): GLW's updates of 2019-09-16, September 2022, March 2025 and May 2026 were never filed under its CIK; the
  models know them from the next release.
