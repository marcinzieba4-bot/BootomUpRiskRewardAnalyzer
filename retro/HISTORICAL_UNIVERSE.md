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

- **Priced by Yahoo:** MetLife, Bank of New York Mellon, eBay, Biogen, American Tower, Apache (APA), Prudential, Travelers,
  PNC, General Dynamics, FedEx, Baxter, Corning, Applied Materials, Marathon Oil (to 2024), State Street, Simon Property,
  EOG, TJX, Allstate, CME, General Motors (from 2010), Motorola Solutions, Freddie Mac.
- **No price series:** Sprint Nextel, News Corp / Twenty-First Century Fox, Walgreen, EMC, Anadarko, Anheuser-Busch,
  Yahoo!, Alcoa (the old company), Lehman Brothers, Washington Mutual, Transocean (old), Medco, XTO, Express Scripts,
  Allergan, Aetna, Viacom.

**Limits.** The rule ranks S&P 500 members only (no European names), counts share classes once, and uses five snapshots,
so a company large only between two of them is missed. The tables were read from the filings by script on 2026-12-25.

## Built on 2026-12-25: GE, DIS, AIG, HPQ, MDT, CVS, USB, FNMA

Each has 990 weekly dates in `staging/retrospective/`, 2008-01-04 to 2026-12-18, none refused. Classes over all years:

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
