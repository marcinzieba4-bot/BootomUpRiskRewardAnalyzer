# VRTX 2012-2013: what happened after each call (HINDSIGHT)

Labels only. Nothing here may feed a fact sheet, a builder or a rule. Computed on 2026-12-22 from Yahoo prices, after the models, the README
section and the firewall result were committed. Tables: `python3 retro/generators/vrtx/findings_tables.py 2012,2013`.

**All 101 dates rest on the owner's exception:** 2011's $0.14 is used although the one-off test excludes it (retro/README.md, "VRTX
2008-2013"). By the unamended rule none of them would exist.

## Result: the classes did not separate good dates from bad ones

Two-year total return from each date, against a 15%-a-year hurdle (32.2% over two years) and SPY:

| Class | Dates | Median | Range | Cleared the hurdle | Beat SPY | Call held |
| --- | ---: | ---: | --- | ---: | ---: | ---: |
| CHEAP | 43 | +95.6% | +29.0% to +203.4% | 41 | 41 | 41 |
| FAIR | 7 | +9.5% | +4.9% to +66.4% | 2 | 2 | 0 |
| RICH | 51 | +70.0% | +35.7% to +158.7% | 51 | 51 | 0 |
| All | 101 | +78.1% | +4.9% to +203.4% | 94 | 94 | 41 |

- **RICH was wrong on all 51 dates.** Two are from autumn 2012. From 2013-01-31 on, every date is RICH and AVOID, on a falling revenue
  guide and a P/E of 320 to 632. The stock returned between 35.7% and 158.7% over the next two years.
- **CHEAP looks good only because almost everything rose.** It cleared the hurdle on 41 of 43 dates, against 94 of 101 for all dates and 51 of
  51 for RICH.
- **The misses are clustered.** All seven dates below the hurdle are from May and June 2012, just after the stock rose from about $37 to about
  $60: five FAIR and two CHEAP.
- **Three years on, 2013 looks different.** All 48 dates of 2012 cleared the three-year hurdle, but only 13 of the 53 dates of 2013 did.

## How much this is worth

Very little as evidence about the method.

- The dates overlap: 101 weekly starts in under two years of one stock are close to one observation.
- One $0.14 year carries every P/E, so the classes follow the price and the revenue guide, not earnings.
- Drug development results moved this stock, and the method does not read them.

Hypothesis for other tickers, not a rule: a company priced on its pipeline, with one small positive year, may be outside what a P/E method can
classify. That is also what the refusal rule says.
