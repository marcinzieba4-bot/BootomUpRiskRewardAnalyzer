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
