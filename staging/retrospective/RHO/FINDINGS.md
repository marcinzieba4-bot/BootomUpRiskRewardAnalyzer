# RHO 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 79 models were built, validated, firewalled, committed and pushed (retro/README.md, "RHO"). These are hypotheses for the
live model, to be tested on other tickers and periods; none may feed `retro/facts/RHO.json`, `retro/build_rho.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are
separate"). Tables: `python3 retro/generators/rho/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`, in Swiss francs, dividends in; "call held" is
`call_check_2y`). The benchmark is SPY in dollars, so the excess returns mix the franc-dollar rate into the comparison (the owner's open question, as for BMW, IBE and SNW).
`SERIES.md` prints "$" before franc prices (the shared table's fixed sign). Weekly dates overlap heavily: 79 dates are far fewer independent observations, and 26 dates (April to July
2008, July to October 2009) are missing because two company releases could not be reached, so compare hit rates with other tickers' only on the same dates.

## What happened, in one paragraph

The bearer share closed at CHF 206.50 on 2008-01-04, 130.30 at its low (2009-03-04) and 181.00 on 2009-12-30. The models said CHEAP and BUY on all 79 dates. Over two years, dividends in, the
39 dates of 2008 returned -23.4% to +3.7% (median -9.7%) and the 40 of 2009 -13.6% to +18.0% (median +1.6%). No date cleared the 15%/yr hurdle. The call check held on 12 of 79, all
between January and April 2008, and only because SPY fell more.

## Observations (hypotheses)

1. **The series' one message was wrong for a buyer.** CHEAP and BUY on every date, a gap of about +0.9 to +2 on the composite, and not one date that earned the hurdle over two or three years.
   The robustness block agreed with itself throughout: eight variants of one input each do not test the shared assumption behind them, the return of the multiple to its own median.
2. **The own-history multiple was the weak link.** The window's median (33x falling to 27x) comes from 1998-2003, on the bearer share, at a premium to the other line of up to 82%. The multiple
   went on falling instead. Hypothesis: when the first half of a ten-year window trades at about twice the second half, its median is no estimate of normal. Before any outcome a three- or
   five-year window moved no class here, so a shorter window alone would not have helped.
3. **Good results did not rescue the price.** Sales grew 4% to 12% in local currencies on every print and Diagnostics scored BULL on most. Hypothesis: for a drug maker the signals of this engine
   say little about the multiple.
4. **All 79 dates landed nearest BEAR at two years,** though BEAR assumes EPS falling 16.5% a year: the BEAR multiple (the 10th percentile), not its EPS, was the realistic part.
5. **The franc and pandemic orders sit inside BASE.** Growth in local currencies was 8 points above growth in francs in 2008. Before any outcome, using francs moved no class.
6. **The better entries were at the lows of February to June 2009** (+1% to +18% over two years on most of them), and even they missed the hurdle. The class did not separate them.
7. No conclusion here can say which EPS basis is better: Core EPS would have changed no class.

## Tables

### 2008 (39 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-30) | 39 | -9.7% | -23.4% to +3.7% | 0 | 12 | -14.9% | 12 |
| FY07E CHF 9.03 (2008-01-04 to 2008-01-25) | 4 | -6.1% | -12.2% to -5.9% | 0 | 3 | -21.1% | 3 |
| FY08E CHF 11.16 (2008-01-31 to 2008-12-30) | 35 | -9.7% | -23.4% to +3.7% | 0 | 9 | -12.2% | 9 |
| latest print Q3 2007 (2008-01-04 to 2008-01-25) | 4 | -6.1% | -12.2% to -5.9% | 0 | 3 | -21.1% | 3 |
| latest print Q4 2007 (2008-01-31 to 2008-04-11) | 11 | -9.4% | -13.5% to -4.3% | 0 | 9 | -20.0% | 9 |
| latest print Q2 2008 (2008-07-22 to 2008-10-17) | 13 | -19.0% | -23.4% to +0.4% | 0 | 0 | -12.2% | 0 |
| latest print Q3 2008 (2008-10-22 to 2008-12-30) | 11 | -8.2% | -11.3% to +3.7% | 0 | 0 | -3.0% | 0 |

3y (39 dates with one): 0 of 39 cleared, 0 beat SPY; range -29.0% to +11.7%

1y range -37.4 13.7 excess 2y -58.8 10.4

drawdown -43.3 -29.9

### 2009 (40 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-09 to 2009-12-30) | 40 | +1.6% | -13.6% to +18.0% | 0 | 0 | -4.7% | 0 |
| FY08E CHF 11.16 (2009-01-09 to 2009-01-30) | 4 | -9.7% | -13.6% to -7.2% | 0 | 0 | -8.8% | 0 |
| FY09E CHF 10.28 (2009-02-05 to 2009-12-30) | 36 | +2.3% | -6.8% to +18.0% | 0 | 0 | -4.3% | 0 |
| latest print Q3 2008 (2009-01-09 to 2009-01-30) | 4 | -9.7% | -13.6% to -7.2% | 0 | 0 | -8.8% | 0 |
| latest print Q4 2008 (2009-02-05 to 2009-04-09) | 10 | +2.3% | -2.9% to +18.0% | 0 | 0 | +2.1% | 0 |
| latest print Q1 2009 (2009-04-17 to 2009-07-17) | 14 | +9.1% | -1.4% to +15.3% | 0 | 0 | -3.7% | 0 |
| latest print Q3 2009 (2009-10-16 to 2009-12-30) | 12 | -2.3% | -6.8% to +1.0% | 0 | 0 | -13.9% | 0 |

3y (40 dates with one): 0 of 40 cleared, 0 beat SPY; range +5.2% to +36.3%

1y range -17.8 48.5 excess 2y -80.7 -14.4

drawdown -35.4 -29.9

Landing at two years: BEAR 79.
