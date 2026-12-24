# SAP: findings (HINDSIGHT), 2008-2009

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed (retro/README.md, "SAP"). These are hypotheses for the live model, to be
tested on other tickers and periods. None may feed `retro/facts/SAP.json`, `retro/build_sap.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate"). Tables:
`python3 retro/generators/sap/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`, in euros, dividends in; "call held" is `call_check_2y`). The benchmark is SPY in dollars, so the
excess returns mix the euro-dollar rate into the comparison. `SERIES.md` prints "$" before euro prices. Weekly dates overlap heavily: 105 dates are far fewer independent observations.

## What happened, in one paragraph

On the weekly dates the share went from €34.12 (2008-01-04) to a high of €39.93 (2008-09-19), a low of €23.80 (2008-11-21) and €33.00 at the end of 2009. Over two years, dividends in, the 52 dates of
2008 returned -7.2% to +63.3% and the 53 of 2009 +6.0% to +80.2%. 51 of the 105 cleared the 15%/yr hurdle (12 in 2008, 39 in 2009), 71 beat SPY and 11 lost money. The call check held on 96.

## Observations (hypotheses)

1. **The class carried no information.** CHEAP and BUY on every date covers -7% and +80% alike. The call check's 96 of 105 is the record of "always buy" in a period that ended higher, not of a skill.
2. **The entry price did the work.** The rank correlation between Ratio B and the two-year return is -0.83 in 2008 and -0.90 in 2009, but that of the price alone is -0.83 and -0.92: with the standing EPS nearly
   constant (€1.52 to €1.62), Ratio B only restates the price. All 26 dates from 2008-10-29 to 2009-04-24, bought at the crisis multiples, cleared the hurdle.
3. **The adjusted gap misled across the two years.** It was widest (+2.4) on 2008-05-09 and 2008-09-19. The second is the highest weekly close of the range, and its two-year return was -4.9%. Business Objects lifted the
   guided growth to +24-27%, and BASE carried that purchased growth forward as if it recurred. Over both years the gap's rank correlation with the return is -0.30 (-0.12 in 2008, +0.86 in 2009). Hypothesis: a guide that
   contains an acquisition should not be carried two years ahead at full rate.
4. **The October 2008 warning came with a good entry.** The first model after it (2008-10-10, €24.97) still showed July's outlook, as that release gave no new one. The share already stood at 15.6x, and the two-year return
   was +51.1%. The model had no way to know; its growth inputs were too high that day and the call held anyway.
5. **The nine dates where the call failed** are 2008-09-26 and the eight from 2009-08-07 to 2009-09-25: small gains (+6% to +21% in 2009) that lagged SPY. A three-year window would have called those of 2009 RICH, but
   it would also have called the later dates of 2009 RICH, which returned +17% to +47%.
6. **Ten-year medians after a bubble.** A 29-36x median that holds 1998-2002 made any price look cheap. The conservative case, which exits at that median, showed gains near +100% that two years did not bring:
   57 of the 105 dates landed in the BEAR band and 48 in BASE, none in BULL.

One fall and one recovery: one cycle, not evidence for a rule.

## Tables

### 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-23) | 52 | +10.7% | -7.2% to +63.3% | 12 | 50 | -0.9% | 51 |
| FY07E €1.52 (2008-01-04 to 2008-01-25) | 4 | +7.1% | -0.5% to +8.7% | 0 | 4 | -7.0% | 4 |
| FY08E €1.6 (2008-01-31 to 2008-12-23) | 48 | +12.0% | -7.2% to +63.3% | 12 | 46 | -0.3% | 47 |
| latest print Q3 FY07 (2008-01-04 to 2008-01-25) | 4 | +7.1% | -0.5% to +8.7% | 0 | 4 | -7.0% | 4 |
| latest print Q4 FY07 (2008-01-31 to 2008-04-25) | 13 | +10.7% | -0.2% to +15.4% | 0 | 13 | -1.6% | 13 |
| latest print Q1 FY08 (2008-05-02 to 2008-07-25) | 13 | +11.1% | +0.5% to +17.9% | 0 | 13 | -0.1% | 13 |
| latest print Q2 FY08 (2008-07-30 to 2008-10-24) | 13 | -3.3% | -7.2% to +51.1% | 3 | 12 | -8.5% | 12 |
| latest print Q3 FY08 (2008-10-29 to 2008-12-23) | 9 | +48.3% | +35.0% to +63.3% | 9 | 8 | +39.1% | 9 |

3y (52 dates with one): 12 of 52 cleared, 49 beat SPY; range -4.6% to +86.8%

1-year total returns, lowest and highest, and 2-year excess over SPY: -22.6 40.1 excess 2y -8.9 29.5

Largest fall within two years, deepest and mildest (%): -41.3 -15.6

### 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-30) | 53 | +45.4% | +6.0% to +80.2% | 39 | 21 | +29.3% | 45 |
| FY08E €1.6 (2009-01-02 to 2009-01-23) | 4 | +53.0% | +42.4% to +58.7% | 4 | 1 | +37.8% | 4 |
| FY09E €1.62 (2009-01-29 to 2009-12-30) | 49 | +43.6% | +6.0% to +80.2% | 35 | 20 | +28.7% | 41 |
| latest print Q3 FY08 (2009-01-02 to 2009-01-23) | 4 | +53.0% | +42.4% to +58.7% | 4 | 1 | +37.8% | 4 |
| latest print Q4 FY08 (2009-01-29 to 2009-04-24) | 13 | +58.8% | +49.8% to +80.2% | 13 | 0 | +36.9% | 13 |
| latest print Q1 FY09 (2009-04-30 to 2009-07-24) | 13 | +49.7% | +37.3% to +55.0% | 13 | 5 | +32.3% | 13 |
| latest print Q2 FY09 (2009-07-30 to 2009-10-23) | 13 | +16.4% | +6.0% to +35.9% | 1 | 5 | +18.5% | 5 |
| latest print Q3 FY09 (2009-10-29 to 2009-12-30) | 10 | +40.7% | +27.1% to +47.3% | 8 | 10 | +28.3% | 10 |

3y (53 dates with one): 53 of 53 cleared, 52 beat SPY; range +53.6% to +114.1%

1-year total returns, lowest and highest, and 2-year excess over SPY: 2.9 38.3 excess 2y -20.2 30.6

Largest fall within two years, deepest and mildest (%): -25.4 -14.7
