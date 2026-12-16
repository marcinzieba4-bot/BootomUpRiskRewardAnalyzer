# VST 2020-02-28 to 2023-12-29: findings (HINDSIGHT)

**Hindsight.** Everything below comes from `outcome.json` (labels), computed after the build, validation, README section and firewall
were committed and pushed. These are hypotheses for the live model, never inputs: nothing here may feed `retro/facts/VST.json`,
`retro/build_vst.py`, the engine or any rule (retro/README.md, "The one rule"). Tables: `retro/generators/vst/findings_tables.py
2020,2021,2022,2023`. Every date has a 2-year horizon; 199 of 201 have a 3-year one. One stock's point returns depend on where the price
happened to be; read the m12-24 average-price column first. Vistra's stock rose several-fold from 2022 to 2025, so almost every date of
the range cleared the hurdle whatever its class: the series tests the calls' direction far more weakly than its returns suggest.

## What the series says

- **2020 (CHEAP 19, RICH 26).** The two classes returned about the same over two years (median +35.4% and +34.5%), and the dates after
  the Q4 2019 print (CHEAP, FY20E $1.76 at 10-11x) beat SPY on none of 10. CHEAP held the call on 17 of 19; RICH on 5 of 26.
- **2021 (RICH on 50 of 52 dates): every RICH call after the Q4 2020 print missed.** From the 2021-04-26 loss guide the anchor fell back to
  FY20's $1.30, and with the 2021 prints' signals at BEAR (Q1 2021's Uri quarter) the class stayed RICH; the 44 RICH dates from 2021-02-26
  returned +27.6% to +105.7% over two years (median +71.0% on the 37 legacy-AVOID dates), cleared the hurdle on 43 and held the call on
  none.
- **2022 (RICH 27, CHEAP 19, FAIR 6).** CHEAP sat on the FY22E guide's first dates (2022-02-25 to 2022-04-29, $2.16) and on the dates after
  the Q3 2022 loss guide ($1.30 again); the call held on all 19. The 27 RICH dates (January-February 2022 on $1.30, May to October on
  FY22E $2.15-2.27) returned a median +247.0% and held on none.
- **2023 (CHEAP 47, RICH 5).** CHEAP on every date to 2023-11-24 (FY23E $2.36 to $5.88), median +554% over two years, held on all 47; the 5
  RICH dates of December 2023 (FY23E $4.68 after the Q3 2023 range) returned +351%.
- **Scenario landings** (2-year): XBULL 137, BASE 34, BULL 18, BEAR 12.
- **Profile drift:** the live profile today reads Vistra as CYCLICAL (merchant power and nuclear); every built date read DURABLE, as no
  filing of the range called the business cyclical.

## Hypotheses (to test on other tickers and periods, never to fold back here)

1. **An excluded one-off loss year plus loss guides pins the anchor to a stale year.** Winter Storm Uri made FY2021 and its guides losses, so
   FY20's $1.30 stood for 2021 and parts of 2022 while the business recovered; RICH missed on every such date. A test: on other tickers
   with a single event-driven loss year (excluded, no adjusted figure), compare the stale-anchor dates' calls with the rest.
2. **GAAP net income guides of a heavy hedger move with hedge marks.** Vistra's guidance reconciliations carry unrealized hedging results
   (2023's range rose from $870-1,430M to $2,170-2,560M, then fell to $1,790-1,990M), so FY23E jumped from $2.58 to $5.88 and back to $4.68
   within a year. The earnings-guide rule worked as written; whether it suits hedgers (KMI, TRGP, OKE, VMC have smaller marks) is a
   cross-ticker question.
3. **Rule T on two merger-year changes scores most quarters BEAR.** Revenue's BEAR threshold at +10% and generation's BASE at +31% came from
   the Dynegy year; at the XBULL values 45 classes move, 30 of them RICH to CHEAP, which these outcomes would have favoured. That reading
   is hindsight and is not adopted; a minimum number of annual changes for rule T would be a method change, with a full re-run.

## Tables

```

## 2020 (45 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2020-02-28 to 2020-12-31) | 19 | +35.4% | +15.2% to +66.3% | 12 | 9 | +19.8% | 17 |
| class RICH, legacy tier BUY (2020-05-06 to 2020-10-30) | 19 | +34.5% | +18.3% to +52.5% | 11 | 12 | +14.2% | 4 |
| class RICH, legacy tier ACCUMULATE (2020-06-05 to 2020-10-16) | 3 | +29.5% | +19.3% to +43.0% | 1 | 2 | +20.7% | 1 |
| class RICH, legacy tier WATCHLIST (2020-08-14 to 2020-08-21) | 2 | +42.2% | +38.6% to +42.2% | 2 | 2 | +15.6% | 0 |
| class RICH, legacy tier AVOID (2020-08-28 to 2020-10-23) | 2 | +35.5% | +19.4% to +35.5% | 1 | 2 | +19.3% | 0 |
| FY20E $1.76 (guide) (2020-02-28 to 2020-05-01) | 10 | +45.9% | +15.2% to +66.3% | 8 | 0 | +12.5% | 8 |
| FY20E $1.79 (guide) (2020-05-06 to 2020-09-25) | 21 | +35.7% | +18.3% to +52.5% | 14 | 13 | +14.2% | 5 |
| FY20E $1.82 (guide) (2020-10-02 to 2020-12-31) | 14 | +30.4% | +19.3% to +42.8% | 5 | 14 | +25.8% | 9 |
| latest print Q4 2019 (2020-02-28 to 2020-05-01) | 10 | +45.9% | +15.2% to +66.3% | 8 | 0 | +12.5% | 8 |
| latest print Q1 2020 (2020-05-06 to 2020-07-31) | 13 | +31.8% | +18.3% to +52.5% | 6 | 5 | +9.8% | 5 |
| latest print Q2 2020 (2020-08-06 to 2020-10-30) | 13 | +37.1% | +19.3% to +45.7% | 9 | 13 | +21.1% | 0 |
| latest print Q3 2020 (2020-11-05 to 2020-12-31) | 9 | +31.9% | +24.7% to +42.8% | 4 | 9 | +25.0% | 9 |
3y (45 dates with one): 29 of 45 cleared, 29 beat SPY; range +24.0% to +124.9%
1y range -18.2 26.8 excess 2y -37.2 35.7
drawdown -40.1 -33.2

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2021-01-08 to 2021-02-19) | 6 | +13.5% | +6.0% to +15.0% | 0 | 5 | +10.7% | 1 |
| class CHEAP, legacy tier BUY (2021-01-29 to 2021-01-29) | 1 | +20.2% | +20.2% to +20.2% | 0 | 1 | +18.1% | 1 |
| class RICH, legacy tier AVOID (2021-02-26 to 2021-12-31) | 37 | +71.0% | +27.6% to +105.7% | 36 | 37 | +32.8% | 0 |
| class RICH, legacy tier ACCUMULATE (2021-05-05 to 2021-05-21) | 3 | +55.2% | +52.5% to +58.1% | 3 | 3 | +44.8% | 0 |
| class FAIR, legacy tier ACCUMULATE (2021-05-28 to 2021-05-28) | 1 | +59.7% | +59.7% to +59.7% | 1 | 1 | +46.4% | 0 |
| class RICH, legacy tier WATCHLIST (2021-06-04 to 2021-06-25) | 4 | +50.0% | +40.6% to +50.4% | 4 | 4 | +35.4% | 0 |
| FY20E $1.82 (guide) (2021-01-08 to 2021-02-19) | 7 | +13.5% | +6.0% to +20.2% | 0 | 6 | +10.7% | 2 |
| FY21E $1.41 (guide) (2021-02-26 to 2021-04-23) | 9 | +43.4% | +27.6% to +50.4% | 8 | 9 | +36.0% | 0 |
| FY21E $1.30 (last full year) (2021-04-30 to 2021-12-31) | 36 | +71.6% | +40.6% to +105.7% | 36 | 36 | +32.8% | 0 |
| latest print Q3 2020 (2021-01-08 to 2021-02-19) | 7 | +13.5% | +6.0% to +20.2% | 0 | 6 | +10.7% | 2 |
| latest print Q4 2020 (2021-02-26 to 2021-04-30) | 10 | +45.3% | +27.6% to +50.4% | 9 | 10 | +36.0% | 0 |
| latest print Q1 2021 (2021-05-05 to 2021-07-30) | 13 | +50.4% | +40.6% to +59.7% | 13 | 13 | +28.8% | 0 |
| latest print Q2 2021 (2021-08-06 to 2021-10-29) | 13 | +73.8% | +61.5% to +105.7% | 13 | 13 | +33.7% | 0 |
| latest print Q3 2021 (2021-11-05 to 2021-12-31) | 9 | +81.3% | +76.0% to +83.8% | 9 | 9 | +30.2% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +92.3% to +718.5%
1y range -3.8 66.5 excess 2y -1.5 104.3
drawdown -33.2 -23.3

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-10-28) | 27 | +247.0% | +76.7% to +525.2% | 27 | 27 | +108.3% | 0 |
| class CHEAP, legacy tier BUY (2022-02-25 to 2022-12-30) | 19 | +220.1% | +129.1% to +549.3% | 19 | 19 | +53.6% | 19 |
| class FAIR, legacy tier WATCHLIST (2022-06-17 to 2022-07-22) | 6 | +284.2% | +251.3% to +328.0% | 6 | 6 | +129.4% | 0 |
| FY21E $1.30 (last full year) (2022-01-07 to 2022-02-18) | 7 | +95.3% | +76.7% to +119.7% | 7 | 7 | +35.5% | 0 |
| FY22E $2.16 (guide) (2022-02-25 to 2022-04-29) | 10 | +196.8% | +129.1% to +220.1% | 10 | 10 | +47.7% | 10 |
| FY22E $2.15 (guide) (2022-05-06 to 2022-07-29) | 13 | +273.3% | +181.9% to +328.0% | 13 | 13 | +107.0% | 0 |
| FY22E $2.27 (guide) (2022-08-05 to 2022-10-28) | 13 | +259.7% | +192.0% to +525.2% | 13 | 13 | +138.8% | 0 |
| FY22E $1.30 (last full year) (2022-11-04 to 2022-12-30) | 9 | +512.2% | +413.8% to +549.3% | 9 | 9 | +239.1% | 9 |
| latest print Q3 2021 (2022-01-07 to 2022-02-18) | 7 | +95.3% | +76.7% to +119.7% | 7 | 7 | +35.5% | 0 |
| latest print Q4 2021 (2022-02-25 to 2022-04-29) | 10 | +196.8% | +129.1% to +220.1% | 10 | 10 | +47.7% | 10 |
| latest print Q1 2022 (2022-05-06 to 2022-07-29) | 13 | +273.3% | +181.9% to +328.0% | 13 | 13 | +107.0% | 0 |
| latest print Q2 2022 (2022-08-05 to 2022-10-28) | 13 | +259.7% | +192.0% to +525.2% | 13 | 13 | +138.8% | 0 |
| latest print Q3 2022 (2022-11-04 to 2022-12-30) | 9 | +512.2% | +413.8% to +549.3% | 9 | 9 | +239.1% | 9 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +327.0% to +871.4%
1y range -9.2 69.6 excess 2y 73.6 497.7
drawdown -35.0 -19.9

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2023-01-06 to 2023-11-03) | 44 | +553.9% | +314.6% to +689.7% | 44 | 44 | +382.0% | 44 |
| class CHEAP, legacy tier WATCHLIST (2023-11-08 to 2023-11-24) | 3 | +407.5% | +407.1% to +456.0% | 3 | 3 | +381.1% | 3 |
| class RICH, legacy tier AVOID (2023-12-01 to 2023-12-29) | 5 | +351.2% | +324.8% to +383.5% | 5 | 5 | +348.2% | 0 |
| FY22E $1.30 (last full year) (2023-01-06 to 2023-02-24) | 8 | +637.6% | +512.2% to +689.7% | 8 | 8 | +340.8% | 8 |
| FY23E $2.36 (guide) (2023-03-02 to 2023-05-05) | 10 | +415.2% | +314.6% to +535.8% | 10 | 10 | +382.0% | 10 |
| FY23E $2.58 (guide) (2023-05-10 to 2023-08-04) | 13 | +612.9% | +445.1% to +656.1% | 13 | 13 | +397.3% | 13 |
| FY23E $5.88 (guide) (2023-08-10 to 2023-11-03) | 13 | +536.9% | +456.7% to +572.1% | 13 | 13 | +377.7% | 13 |
| FY23E $4.68 (guide) (2023-11-08 to 2023-12-29) | 8 | +383.5% | +324.8% to +456.0% | 8 | 8 | +363.5% | 3 |
| latest print Q3 2022 (2023-01-06 to 2023-02-24) | 8 | +637.6% | +512.2% to +689.7% | 8 | 8 | +340.8% | 8 |
| latest print Q4 2022 (2023-03-02 to 2023-05-05) | 10 | +415.2% | +314.6% to +535.8% | 10 | 10 | +382.0% | 10 |
| latest print Q1 2023 (2023-05-10 to 2023-08-04) | 13 | +612.9% | +445.1% to +656.1% | 13 | 13 | +397.3% | 13 |
| latest print Q2 2023 (2023-08-10 to 2023-11-03) | 13 | +536.9% | +456.7% to +572.1% | 13 | 13 | +377.7% | 13 |
| latest print Q3 2023 (2023-11-08 to 2023-12-29) | 8 | +383.5% | +324.8% to +456.0% | 8 | 8 | +363.5% | 3 |
3y (50 dates with one): 50 of 52 cleared, 50 beat SPY; range +250.6% to +691.9%
1y range 75.1 367.0 excess 2y 277.0 635.3
drawdown -48.9 -35.0
landing {'BEAR': 12, 'BASE': 34, 'XBULL': 137, 'BULL': 18}
drift {'{"then": {"kind": "DURABLE", "risk": 2}, "today": {"kind": "CYCLICAL", "reviewed": "2026-09-22", "risk": 2, "why": "Vistra: merchant power + nuclear; earnings r'}
no 2-year horizon yet: 0 [] []
1y 2020 CHEAP: 19 dates, median +11.2%, beat SPY 0
1y 2020 RICH: 26 dates, median +1.5%, beat SPY 0
1y 2021 CHEAP: 1 dates, median +11.5%, beat SPY 0
1y 2021 FAIR: 1 dates, median +66.5%, beat SPY 1
1y 2021 RICH: 50 dates, median +29.7%, beat SPY 44
1y 2022 CHEAP: 19 dates, median +14.1%, beat SPY 17
1y 2022 FAIR: 6 dates, median +20.1%, beat SPY 3
1y 2022 RICH: 27 dates, median +10.4%, beat SPY 20
1y 2023 CHEAP: 47 dates, median +198.6%, beat SPY 47
1y 2023 RICH: 5 dates, median +286.8%, beat SPY 5
```

---

# VST 2024-01-05 to 2026-12-11: findings (HINDSIGHT)

**Hindsight.** Everything below comes from `outcome.json` (labels), computed on 2026-12-16 after the 2024-2026 build, validation outputs,
README section and firewall result were committed and pushed. These are hypotheses for the live model, never inputs: nothing here may feed
`retro/facts/VST.json`, `retro/build_vst.py`, the engine or any rule (retro/README.md, "The one rule"). Tables:
`retro/generators/vst/findings_tables.py 2024,2025,2026`. Only the 50 dates to 2024-12-13 have a 2-year horizon; 104 (2024-12-20 to
2026-12-11) do not, so 2025 is read on one year and 2026 on six months at most (and the last 24 dates on nothing yet). The 2020-2023
outcomes above were not recomputed. Vistra's stock went from about $39 (January 2024) to about $218 (September 2025) and back to about $113
(November 2026), so the range holds both a run that cleared every hurdle and a fall that cleared none.

## What the series says

- **2024 (RICH 40, FAIR 12): the RICH calls missed, as in 2021-2023.** Every class returned far above the hurdle over one and two years;
  the 33 RICH-AVOID dates returned a median +92.2% over two years (+2.5% to +344.6%) and held the call on 7 (every RICH hold of 2024
  falls on the FY24E $5.57 and $7.23 dates, September to December 2024). The guided EPS rose faster than the stock until mid-2024 (FY24E $4.57 to $7.23), yet the price stayed
  above the band of a ten-year window whose median (12.7-14.2x) holds the 2019-2020 and 2023 days.
- **2025 (RICH 48 of 52): the RICH calls held on a one-year view.** The 46 RICH dates with a one-year horizon returned a median -15.7%
  and beat SPY on 3; from the Q1 2025 print (FY25E $6.42-6.65, then $4.71 on the narrowed range) every RICH date's one-year return is
  negative against the benchmark. The FAIR and CHEAP dates of March-April 2025 returned +39.6% to +55.1%.
- **2026 (RICH 29, CHEAP 19, FAIR 2): too early.** Six-month returns exist only to June; the CHEAP dates of May 2026 (FY26E $9.06, the
  stock at $148) fell a median -14.9% over six months, RICH -6.7%; none beat SPY. Nothing about the 2026 calls can be read yet.
- **Scenario landings** (2-year, 50 dates): XBULL 42, BEAR 5, BULL 2, BASE 1.
- **Profile drift:** the live profile reads Vistra as CYCLICAL ("merchant power + nuclear; earnings ride power prices and AI-load PPAs");
  every built date read DURABLE, as no 10-K of the range calls the business cyclical (its only "countercyclical" is its own hedge).

## Hypotheses (to test on other tickers and periods, never to fold back here)

1. **A trailing window anchored on depressed years reads a re-rating as RICH for years.** The window's median stayed 13-14x while the
   market moved Vistra to 20-40x the guided EPS on the data-center load story; RICH missed through 2024 and held through 2025. Whether the
   window should weight recent regimes is a method question (untested here).
2. **The 10-Ks' AI words came before the multiple.** The FY2024 10-K (2025-02-28) ties load growth to AI data centers, by which time the
   stock had already re-rated; GENAI as scoped (a substitute for the product) cannot see a theme that raises demand. A demand-side theme
   would be a taxonomy change, with its own live date and a full re-run.
3. **GAAP guides of a hedger swing with marks in both directions.** FY25E fell from $6.65 to $4.71 on the narrowed 2025 range (unrealized
   hedging losses), FY26E rose from $9.15 to $11.62; the class moved with them (RICH to CHEAP in November 2026). The 2020-2023 hypothesis 2
   holds again.

## Tables

```
## 2024 (50 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2024-01-05 to 2024-11-01) | 33 | +92.2% | +2.5% to +344.6% | 26 | 26 | +107.0% | 7 |
| class FAIR, legacy tier ACCUMULATE (2024-02-29 to 2024-12-13) | 5 | -5.2% | -12.2% to +222.1% | 2 | 2 | +9.8% | 0 |
| class RICH, legacy tier WATCHLIST (2024-03-08 to 2024-12-06) | 7 | +107.1% | -27.7% to +165.2% | 4 | 4 | +136.4% | 3 |
| class FAIR, legacy tier WATCHLIST (2024-08-09 to 2024-09-13) | 5 | +75.5% | +60.9% to +88.9% | 5 | 5 | +95.6% | 0 |
| FY23E $4.68 (guide) (2024-01-05 to 2024-02-23) | 8 | +293.8% | +248.8% to +344.6% | 8 | 8 | +315.5% | 0 |
| FY24E $4.57 (guide) (2024-02-29 to 2024-05-03) | 10 | +128.5% | +92.7% to +222.1% | 10 | 10 | +150.3% | 0 |
| FY24E $5.30 (guide) (2024-05-09 to 2024-08-02) | 13 | +75.9% | +50.4% to +132.3% | 13 | 13 | +100.5% | 0 |
| FY24E $5.57 (guide) (2024-08-09 to 2024-11-01) | 13 | +31.9% | +2.5% to +105.0% | 6 | 6 | +51.6% | 7 |
| FY24E $7.23 (guide) (2024-11-08 to 2024-12-13) | 6 | -12.2% | -27.7% to -5.2% | 0 | 0 | +4.6% | 3 |
| latest print Q3 2023 (2024-01-05 to 2024-02-23) | 8 | +293.8% | +248.8% to +344.6% | 8 | 8 | +315.5% | 0 |
| latest print Q4 2023 (2024-02-29 to 2024-05-03) | 10 | +128.5% | +92.7% to +222.1% | 10 | 10 | +150.3% | 0 |
| latest print Q1 2024 (2024-05-09 to 2024-08-02) | 13 | +75.9% | +50.4% to +132.3% | 13 | 13 | +100.5% | 0 |
| latest print Q2 2024 (2024-08-09 to 2024-11-01) | 13 | +31.9% | +2.5% to +105.0% | 6 | 6 | +51.6% | 7 |
| latest print Q3 2024 (2024-11-08 to 2024-12-13) | 6 | -12.2% | -27.7% to -5.2% | 0 | 0 | +4.6% | 3 |
3y: none yet
1y range 4.7 370.8 excess 2y -46.0 295.7
drawdown -48.9 -48.9
1y 2024 FAIR: 12 dates, median +123.1%, beat SPY 11
1y 2024 RICH: 40 dates, median +90.4%, beat SPY 37
1y 2025 CHEAP: 1 dates, median +55.1%, beat SPY 1
1y 2025 FAIR: 3 dates, median +39.6%, beat SPY 3
1y 2025 RICH: 46 dates, median -15.7%, beat SPY 3
6m 2024 FAIR: 12 dates, median +55.8%, range -0.4% to +112.8%, beat SPY 12
6m 2024 RICH: 40 dates, median +63.6%, range -28.8% to +169.3%, beat SPY 36
6m 2025 CHEAP: 1 dates, median +106.4%, range +106.4% to +106.4%, beat SPY 1
6m 2025 FAIR: 3 dates, median +74.8%, range +64.8% to +76.6%, beat SPY 3
6m 2025 RICH: 48 dates, median -9.8%, range -26.3% to +74.4%, beat SPY 14
6m 2026 CHEAP: 6 dates, median -14.9%, range -26.0% to -4.4%, beat SPY 0
6m 2026 FAIR: 2 dates, median -3.5%, range -7.1% to -3.5%, beat SPY 0
6m 2026 RICH: 16 dates, median -6.7%, range -19.3% to +5.8%, beat SPY 0
```
