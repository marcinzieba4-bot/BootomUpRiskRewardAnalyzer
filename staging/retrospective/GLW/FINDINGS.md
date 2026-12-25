# GLW retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 105 GLW weekly dates from 2008-01-04 to 2009-12-31 (Corning Incorporated, NYSE: GLW). They are **labels and hypotheses**: never feed them back into the method or the fact sheet.
The dates were scored only after the point-in-time build (b629e65b0d), its README section and sensitivities (58066a0793) and the firewall result (afadf33d5d) were committed and pushed; the outcomes were computed on 2026-12-25. Every date has a two-year and a three-year result.
Total returns include dividends. The 15%/yr hurdle is 32.2% over two years. "Call held" means: a CHEAP call cleared the hurdle or beat the benchmark (SPY); a RICH call did neither. Medians of an even count take the upper middle value.
The tables come from `python3 retro/generators/glw/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | -14.5% | -37.4% to +127.6% | 12 | 22 | -22.1% | 22 |
| FY07E $1.16 (2008-01-04 to 2008-01-25) | 4 | -9.6% | -14.5% to -7.5% | 0 | 3 | -32.1% | 3 |
| FY08E $1.34 (2008-01-29 to 2008-12-26) | 48 | -17.4% | -37.4% to +127.6% | 12 | 19 | -16.8% | 19 |
| latest print Q3 FY07 (2008-01-04 to 2008-01-25) | 4 | -9.6% | -14.5% to -7.5% | 0 | 3 | -32.1% | 3 |
| latest print Q4 FY07 (2008-01-29 to 2008-04-25) | 13 | -20.8% | -23.2% to -16.3% | 0 | 0 | -32.9% | 0 |
| latest print Q1 FY08 (2008-04-30 to 2008-07-25) | 13 | -26.4% | -37.4% to -10.2% | 0 | 0 | -34.5% | 0 |
| latest print Q2 FY08 (2008-07-31 to 2008-10-24) | 13 | +1.8% | -23.1% to +78.4% | 3 | 10 | +5.8% | 10 |
| latest print Q3 FY08 (2008-10-30 to 2008-12-26) | 9 | +120.6% | +85.1% to +127.6% | 9 | 9 | +106.0% | 9 |

- **CHEAP held on 22 of 52 dates.** Only 12 cleared the hurdle, all from 2008-10-10 on ($8-12). The 30 misses run from 2008-01-25 to 08-29 ($20-28): -10% to -37% in two years, and behind SPY on each.
- **The class did not see the fall coming.** From January to July the model said CHEAP and BUY at 15 to 21 times the last full year's EPS, with all eight variants agreeing, before a drawdown of up to 72%.
- **The short window is why.** Its earnings were those of 2006 and 2007 alone, two good years at 14 to 25 times earnings, so nothing in it said what a bad year looks like: BEAR was flat EPS at the tenth percentile of those multiples.
- **Within the year the price ranked the outcomes:** the entry price ranks the two-year return at Spearman -0.92, Ratio B at -0.85 and the EPP gap at -0.84. The adjusted gap has the right sign (+0.43); the proxy composite (-0.54) and BASE growth (-0.74) have the wrong one.
- Over three years 7 of 52 cleared the hurdle and 9 beat SPY (-32.4% to +88.5%).

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 48 | +23.7% | -30.6% to +140.9% | 20 | 11 | +25.2% | 20 |
| class FAIR, legacy tier BUY (2009-06-05 to 2009-06-12) | 2 | +24.7% | +18.1% to +24.7% | 0 | 0 | +22.9% | 0 |
| class RICH, legacy tier BUY (2009-06-26 to 2009-07-24) | 3 | +3.2% | +3.1% to +9.7% | 0 | 0 | +15.4% | 3 |
| FY08E $1.34 (2009-01-02 to 2009-01-23) | 4 | +97.3% | +85.6% to +108.4% | 4 | 4 | +82.5% | 4 |
| FY09E $1.34 (2009-01-28 to 2009-12-31) | 49 | +4.8% | -30.6% to +140.9% | 16 | 7 | +22.9% | 19 |
| latest print Q3 FY08 (2009-01-02 to 2009-01-23) | 4 | +97.3% | +85.6% to +108.4% | 4 | 4 | +82.5% | 4 |
| latest print Q4 FY08 (2009-01-28 to 2009-04-24) | 13 | +85.4% | +31.6% to +140.9% | 11 | 7 | +56.7% | 11 |
| latest print Q1 FY09 (2009-04-28 to 2009-07-24) | 13 | +24.7% | +3.1% to +52.2% | 5 | 0 | +26.7% | 8 |
| latest print Q2 FY09 (2009-07-28 to 2009-10-23) | 13 | -8.5% | -14.1% to -2.8% | 0 | 0 | +19.0% | 0 |
| latest print Q3 FY09 (2009-10-27 to 2009-12-31) | 10 | -13.3% | -30.6% to +4.8% | 0 | 0 | +8.1% | 0 |

- **CHEAP held on 20 of 48 dates,** every one of them an entry to 2009-05-29. Of the 22 entries to that day 20 cleared the hurdle; the other two (2009-04-03 and 04-17) returned 31.6% and 32.1%, just under it.
- **No entry after 2009-05-29 cleared the hurdle or beat SPY.** From 2009-07-28 the 23 CHEAP calls returned -30.6% to +4.8% while SPY returned 10% to 38%.
- **RICH held on its 3 dates** (2009-06-26, 07-17 and 07-24: +3.1% to +9.7%). It came from BASE at -39.6% a year, the first quarter's growth taken for a year, not from a high multiple; the CHEAP calls around it did little better.
- The entry price and the EPP gap rank the two-year return at -0.85 and Ratio B at -0.77; the adjusted gap (-0.26) and BASE growth (-0.63) have the wrong sign.
- Over three years none of the 53 dates cleared the hurdle or beat SPY (-31.6% to +50.8%).

## Across 2008-2009

- **The EPP floor split the dates; the tier could not,** since it was BUY on all 105. At or under the floor: 65 dates, median two-year return +32.1%, 32 cleared the hurdle and 28 beat SPY. Above it: 40 dates, median -21.0%, none cleared and 5 beat SPY.
- **The scenarios were too high throughout.** The price two years on landed nearest BEAR on 103 dates and BASE on 2.
- **A low multiple was not enough.** The 23 entries from 2009-07-28 stood at 11 to 14 times 2007's EPS, and 22 of them lost money in two years.
- **The large encoding call would have changed little:** the company's EPS excluding special items moves 5 classes, all in June and July 2009.
- One stock through one crash and recovery: weekly entries overlap, so 105 dates hold far fewer independent observations, and any rule that favours a low price looks good on entries of late 2008.
- Hypotheses to test on other tickers and periods, not to adopt: (1) with a P/E window under about four years, CHEAP says little unless the price is also under the EPP floor; (2) a history without a bad year makes BEAR too mild for a company with recent losses outside its window;
  (3) a FAIR or RICH call that rests on one quarter's growth is about the growth input and not the price.
