# DUK retrospective findings (hindsight)

Patterns seen in `outcome.json` for the DUK weekly dates: 105 from 2008-01-04 to 2009-12-31, all Duke Energy Corporation (NYSE: DUK). They
are **labels and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored only after its point-in-time
build, validation outputs, README section and firewall result were committed and pushed (4a74335643, 9ad423bd62, e8dbfea1f5, d1f56ac8d9),
on 2026-12-16. The one-line 2026 profile that `retro_tool outcome` copies into each `outcome.json` (`profile_drift`, from
`data/business_profiles.json`: today DURABLE, risk 1) was first seen there, after every model had been built, validated and committed.
Every date has its 6-month, 1-, 2- and 3-year horizons (the last ends 2012-12-31; Yahoo's 2012 reverse split is inside some horizons and
the returns are computed on the split-adjusted series). Total returns include the quarterly dividends. Medians of an even count take the
upper middle value. The 15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the
benchmark (SPY), RICH should miss the hurdle and lag the benchmark. Tables: `python3 retro/generators/duk/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | +6.1% | -6.6% to +35.4% | 4 | 40 | -7.8% | 44 |
| FY07E $1.15 (2008-01-04 to 2008-02-01) | 5 | -2.2% | -6.6% to +3.1% | 0 | 5 | -21.0% | 5 |
| FY08E $1.27 (2008-02-06 to 2008-04-25) | 12 | +0.8% | -3.6% to +6.9% | 0 | 12 | -13.9% | 12 |
| FY08E $1.24 (2008-05-02 to 2008-12-26) | 35 | +10.3% | -3.5% to +35.4% | 4 | 23 | -5.5% | 27 |
| latest print Q3 2007 (2008-01-04 to 2008-02-01) | 5 | -2.2% | -6.6% to +3.1% | 0 | 5 | -21.0% | 5 |
| latest print Q4 2007 (2008-02-06 to 2008-04-25) | 12 | +0.8% | -3.6% to +6.9% | 0 | 12 | -13.9% | 12 |
| latest print Q1 2008 (2008-05-02 to 2008-08-01) | 14 | +4.8% | -3.5% to +10.5% | 0 | 14 | -8.8% | 14 |
| latest print Q2 2008 (2008-08-06 to 2008-10-31) | 13 | +10.7% | +6.1% to +35.4% | 1 | 9 | -5.5% | 10 |
| latest print Q3 2008 (2008-11-06 to 2008-12-26) | 8 | +31.9% | +24.9% to +35.3% | 3 | 0 | +13.5% | 3 |

- **The CHEAP calls of January-September 2008 "held" only by beating a falling SPY**: -6.6% to +10.5% over two years, none over the
  hurdle, every one ahead of SPY (+6.9pp to +17.4pp), with 36-42% drawdowns inside the two years. The class rests on a window whose
  2004-2006 days are priced with Spectra Energy against Spectra-free EPS (a median of 29-31x against 14-17x on the dates): on a post-spin
  window the README's sensitivity turns 58 dates RICH. That the CHEAP label carried no absolute return here is a hypothesis about that
  reading's cost, never an input: changing the rule would be a new method version and a full re-run, with the reason recorded.
- **The 8 CHEAP dates of 2008-10-17 to 2008-12-05 failed**: +22.7% to +31.9% (none over the hurdle, by 0.3pp to 9.5pp) while SPY recovered
  faster from its lows (-2.5pp to -27.2pp).
- Over three years 6 of the 52 dates of 2008 cleared the hurdle (+1.3% to +70.4%) and 49 beat SPY.

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-24) | 52 | +38.5% | +27.0% to +63.8% | 39 | 23 | +17.6% | 47 |
| class RICH, legacy tier BUY (2009-12-31 to 2009-12-31) | 1 | +39.2% | +39.2% to +39.2% | 1 | 1 | +10.3% | 0 |
| FY08E $1.24 (2009-01-02 to 2009-01-30) | 5 | +31.2% | +28.1% to +34.7% | 1 | 0 | +12.6% | 1 |
| FY09E $1.01 (2009-02-06 to 2009-12-31) | 48 | +39.8% | +27.0% to +63.8% | 39 | 24 | +17.9% | 46 |
| latest print Q3 2008 (2009-01-02 to 2009-01-30) | 5 | +31.2% | +28.1% to +34.7% | 1 | 0 | +12.6% | 1 |
| latest print Q4 2008 (2009-02-06 to 2009-05-01) | 13 | +45.7% | +27.0% to +63.8% | 12 | 0 | +23.9% | 12 |
| latest print Q1 2009 (2009-05-06 to 2009-07-31) | 13 | +44.3% | +32.7% to +55.2% | 13 | 2 | +24.4% | 13 |
| latest print Q2 2009 (2009-08-05 to 2009-10-23) | 12 | +34.8% | +28.5% to +42.7% | 8 | 12 | +17.1% | 12 |
| latest print Q3 2009 (2009-10-30 to 2009-12-31) | 10 | +38.1% | +28.1% to +41.7% | 6 | 10 | +11.9% | 9 |

- **The CHEAP calls of 2009 held on 47 of 52 dates**: +27.0% to +63.8% over two years, 39 over the hurdle, 23 ahead of SPY; the 5 misses
  are the dates of January to early February 2009 (+27.0% to +32.0%, just under the hurdle, behind SPY's rebound).
- **The one RICH call failed** (2009-12-31, the window's median having fallen to 20.3x as the post-spin days accumulated): +39.2% over two
  years, over the hurdle and 22.3pp ahead of SPY.
- Over three years 43 of the 53 dates of 2009 cleared the hurdle (+37.0% to +97.0%) and 41 beat SPY.

Scenario landing over two years (the price against the model's four scenario prices): BEAR 69, BASE 36.

What this batch does not show: one utility over one cycle, with one class on 104 of 105 dates. The class is almost wholly the Spectra
pricing of the window (the README's largest calls, 45-58 classes), so the batch tests that reading, not the stock selection: a CHEAP label
from a pre-spin window was worth only relative returns in 2008 and the market's rebound in 2009. A test of it needs other spin-offs and
other years, never this archive.
