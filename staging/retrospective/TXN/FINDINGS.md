# TXN retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 105 TXN weekly dates from 2008-01-04 to 2009-12-31 (Texas Instruments Incorporated, NYSE: TXN). They are **labels and hypotheses**: never feed them back into the method or the fact sheet.
The dates were scored only after the point-in-time build (366a223721), its controls, sensitivities and firewall entries (ea3741c9e8) and the README section with the firewall result (1ca561a970) were committed and pushed; the outcomes were
computed on 2026-12-24. Every date has its 6-month, 1-, 2- and 3-year horizons. Total returns include dividends. The 15%/yr hurdle is +32.2% over two years and +52.1% over three. "Call held" is `call_check_2y`: CHEAP should clear the hurdle
or beat the benchmark (SPY). Medians of an even count take the upper middle value. The tables come from `python3 retro/generators/txn/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | -7.7% | -24.1% to +132.1% | 13 | 33 | -14.2% | 33 |
| FY07E $1.69 (2008-01-04 to 2008-01-18) | 3 | -12.0% | -13.9% to -10.2% | 0 | 2 | -29.9% | 2 |
| FY08E $1.83 (2008-01-24 to 2008-12-26) | 49 | -7.2% | -24.1% to +132.1% | 13 | 31 | -10.8% | 31 |
| latest print Q3 FY07 (2008-01-04 to 2008-01-18) | 3 | -12.0% | -13.9% to -10.2% | 0 | 2 | -29.9% | 2 |
| latest print Q4 FY07 (2008-01-24 to 2008-04-18) | 13 | -14.7% | -24.1% to -7.2% | 0 | 1 | -23.9% | 1 |
| latest print Q1 FY08 (2008-04-23 to 2008-07-18) | 13 | -12.5% | -22.0% to -5.2% | 0 | 7 | -19.4% | 7 |
| latest print Q2 FY08 (2008-07-23 to 2008-10-17) | 13 | +11.2% | -1.3% to +67.9% | 3 | 13 | +4.6% | 13 |
| latest print Q3 FY08 (2008-10-22 to 2008-12-26) | 10 | +116.4% | +56.0% to +132.1% | 10 | 10 | +66.6% | 10 |

- **CHEAP held on 33 of 52 dates, mostly by falling no further than the market.** Only 13 cleared the hurdle, all from 2008-10-03. SPY's own two-year return from these dates was -18.7% to +56.9%. The 19 misses run from 2008-01-18 to 06-27 ($28-32).
- **The class did not see the fall coming.** Entries to June sat through a drawdown of up to 58% (the lowest close is $13.77 on 2009-03-02), while the model said CHEAP and BUY, robust 8 of 8, throughout.
- **The anchor was the peak.** 2007's $1.83 was the highest EPS of the history. On it the price read as 15-18 times earnings to July 2008, close to the EPP floor, and the median two-year return of those entries was negative.
- **Within the year the price ranked the outcomes:** the entry price ranks the two-year return at Spearman -0.95, the EPP gap at -0.94 and Ratio B at -0.93. The adjusted gap (+0.05) says nothing, and the proxy composite has the wrong sign (-0.52): it was
  highest on the Q4 2007 results, before the fall.
- Over three years all 52 dates beat SPY and 12 cleared the hurdle (+7.3% to +117.9%).

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +51.6% | +4.9% to +154.9% | 34 | 42 | +44.2% | 44 |
| FY08E $1.83 (2009-01-02 to 2009-01-23) | 4 | +132.5% | +108.5% to +132.9% | 4 | 4 | +77.5% | 4 |
| FY09E $1.45 (2009-01-28 to 2009-12-31) | 49 | +40.5% | +4.9% to +154.9% | 30 | 38 | +42.0% | 40 |
| latest print Q3 FY08 (2009-01-02 to 2009-01-23) | 4 | +132.5% | +108.5% to +132.9% | 4 | 4 | +77.5% | 4 |
| latest print Q4 FY08 (2009-01-28 to 2009-04-17) | 12 | +117.5% | +100.1% to +154.9% | 12 | 12 | +73.7% | 12 |
| latest print Q1 FY09 (2009-04-22 to 2009-07-17) | 13 | +75.2% | +38.2% to +109.3% | 13 | 12 | +55.0% | 13 |
| latest print Q2 FY09 (2009-07-22 to 2009-10-16) | 13 | +19.8% | +4.9% to +40.5% | 2 | 5 | +32.4% | 6 |
| latest print Q3 FY09 (2009-10-21 to 2009-12-31) | 11 | +20.9% | +14.2% to +38.8% | 3 | 9 | +26.0% | 9 |

- **CHEAP held on 44 of 53 dates.** All 30 entries to 2009-07-22 cleared the hurdle; of the 23 after, four did (2009-10-16 to 11-06). The 9 misses are 2009-07-31 to 09-11, 12-04 and 12-31 ($23-27).
- **BASE was at its lowest near the best entries.** It read -37% to -22% a year from January to July 2009, on revenue guides against the year before, while those entries returned +38% to +155% in two years. The Q4 2009 guide lifted it to
  +22% to +25%; the entries on it returned +14% to +39%.
- The entry price ranks the two-year return at -0.96, the EPP gap at -0.95 and Ratio B at -0.97; the adjusted gap (+0.11) says nothing and the proxy composite again has the wrong sign (-0.63).
- Over three years 22 of 53 cleared the hurdle and 23 beat SPY (+16.9% to +141.6%).

## Across the two years

- **The EPP floor split the dates; the class and the tier could not,** since both were the same on all 105. At or under the floor: 63 dates, median two-year return +75.2%, 44 cleared the hurdle. Above it: 42 dates, median +4.9%, 3 cleared.
- **The scenarios were too high.** The price two years on landed nearest BEAR on 58 dates, BASE on 30, BULL on 17 and XBULL on none. BULL's rate starts from 2003, a low year.
- One stock through one crash and recovery: weekly entries overlap, so 105 dates hold far fewer independent observations, and any rule that favours a low price would look good here.
- Hypotheses to test on other tickers and periods, not to adopt: (1) the EPP gap says more than Ratio B's tier when the history starts in a trough; (2) a peak-year anchor makes CHEAP unreliable for a cyclical company before its first revenue decline;
  (3) BASE from a year-on-year guide is lowest just after the low.
