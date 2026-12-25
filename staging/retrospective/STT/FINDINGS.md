# STT retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 105 STT weekly dates from 2008-01-04 to 2009-12-31 (State Street Corporation, NYSE: STT). They are **labels and
hypotheses**: never feed them back into the method or the fact sheet, and never into another ticker's. The batch was scored only after its point-in-time
build, validation outputs, README section and firewall result were committed and pushed (3b61bcd71, 350846744, 31c411d84, c7de471f4), on 2026-12-25. Every date has its 6-month,
1-, 2- and 3-year horizons, dividends included. The 15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat
the benchmark (SPY). The tables come from `retro/generators/stt/findings_tables.py 2008,2009`.

## 2008 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-31) | 53 | -41.7% | -46.7% to +37.7% | 2 | 0 | -35.8% | 2 |
| FY07E $4.55 (2008-01-04 to 2008-01-11) | 2 | -44.5% | -45.2% to -44.5% | 0 | 0 | -49.9% | 0 |
| FY08E $5.14 (2008-01-16 to 2008-12-31) | 51 | -41.6% | -46.7% to +37.7% | 2 | 0 | -34.8% | 2 |
| latest print Q3 2007 (2008-01-04 to 2008-01-11) | 2 | -44.5% | -45.2% to -44.5% | 0 | 0 | -49.9% | 0 |
| latest print Q4 2007 (2008-01-16 to 2008-04-11) | 13 | -42.8% | -46.7% to -38.8% | 0 | 0 | -46.4% | 0 |
| latest print Q1 2008 (2008-04-16 to 2008-07-11) | 13 | -42.1% | -46.2% to -31.7% | 0 | 0 | -33.8% | 0 |
| latest print Q2 2008 (2008-07-16 to 2008-10-10) | 13 | -43.6% | -46.3% to -9.0% | 0 | 0 | -36.0% | 0 |
| latest print Q3 2008 (2008-10-16 to 2008-12-31) | 12 | +13.7% | -10.5% to +37.7% | 2 | 0 | +5.9% | 2 |

3-year: none of 53 cleared the hurdle, none beat SPY; -53.5% to +19.7%. 1-year total returns: -75.2% to +29.2%. 2-year return less SPY: -45.8 to -16.6 points.
Deepest fall inside the two years: -82.5% to -66.4%.

## 2009 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-09 to 2009-12-31) | 52 | -2.1% | -41.7% to +183.1% | 15 | 7 | +0.4% | 15 |
| FY08E $5.14 (2009-01-09 to 2009-01-16) | 2 | +37.7% | +12.4% to +37.7% | 1 | 0 | +15.0% | 1 |
| FY09E $5.21 (2009-01-21 to 2009-01-30) | 2 | +183.1% | +99.8% to +183.1% | 2 | 2 | +145.2% | 2 |
| FY09E $4.82 (2009-02-06 to 2009-10-16) | 37 | -2.2% | -41.7% to +144.1% | 12 | 5 | -8.4% | 12 |
| FY09E $4.15 (2009-10-21 to 2009-12-31) | 11 | -2.7% | -14.2% to +5.4% | 0 | 0 | +1.2% | 0 |
| latest print Q3 2008 (2009-01-09 to 2009-01-16) | 2 | +37.7% | +12.4% to +37.7% | 1 | 0 | +15.0% | 1 |
| latest print Q4 2008 (2009-01-21 to 2009-04-17) | 13 | +77.6% | +27.5% to +183.1% | 12 | 7 | +66.4% | 12 |
| latest print Q1 2009 (2009-04-22 to 2009-07-17) | 13 | +0.3% | -9.9% to +37.0% | 2 | 0 | -6.9% | 2 |
| latest print Q2 2009 (2009-07-22 to 2009-10-16) | 13 | -35.0% | -41.7% to -9.1% | 0 | 0 | -18.1% | 0 |
| latest print Q3 2009 (2009-10-21 to 2009-12-31) | 11 | -2.7% | -14.2% to +5.4% | 0 | 0 | +1.2% | 0 |

3-year: 7 of 52 cleared, 4 beat SPY; -22.1% to +147.8%. 1-year total returns: -32.3% to +166.6%. 2-year return less SPY: -54.7 to +125.1 points.
Deepest fall inside the two years: -64.2% to -39.3%.

## What the labels suggest (hypotheses only)

- **One call on 105 dates, and it held on 17.** All 17 lie between 2008-11-21 and 2009-05-01. Seven beat SPY, all between 2009-01-21 and 2009-03-20. A series that never
  changes its mind says nothing about timing: the class carried no information here.
- **The distance under the floor did carry some.** Its rank correlation with the two-year return is -0.93, but the price's alone is -0.94, so the floor adds nothing the price does not show.

  | Price against the EPP floor | Dates | Median 2-yr return | Cleared the hurdle | Beat SPY |
  |---|---|---|---|---|
  | above it | 13 | -44.1% | 0 | 0 |
  | 0-20% under | 25 | -43.3% | 0 | 0 |
  | 20-40% under | 36 | -9.1% | 0 | 0 |
  | 40-60% under | 23 | +18.9% | 9 | 0 |
  | more than 60% under | 8 | +95.7% | 8 | 7 |

- **The floor was set too high for the times.** It rested on earlier lows of 13-19x and on operating EPS goals. The stock traded at 3-5x in the worst weeks and at about 10x in late 2009.
- **The composites pointed the wrong way.** Rank correlation with the two-year return: proxy composite -0.60, adjusted gap -0.43. The gap was widest in 2008, when revenue still carried
  the acquisition, and narrow at the January 2009 low.
- **The conservative case ranked the dates best among the model's outputs (+0.70),** because it is mostly the price over an anchor that moved slowly.
- **The best date was 2009-01-21** ($17.07, +183%, 125 points ahead of SPY), the day after the Q4 2008 release, on a goal of flat EPS that the company cut two weeks later. The worst was
  2008-02-08 ($82.54, -47%).
- **BEAR was the scenario nearest to what happened on 104 of 105 dates.** Its EPS never falls, because operating EPS had not fallen in the ten years behind it.
- **The operating basis did not cause the misses.** At GAAP, with the goals unused, every class would have been the same.

**What could be used from this, once tested elsewhere:** treat "under the floor" as a scale, not a switch. Only prices 40% or more under it paid, and beating the benchmark took more than
60%. When a class has read the same for months, size by that distance and by whether the company's own goals are still being cut. These are one stock's results over two years with overlapping
windows, through one crisis, so they are weak evidence.
