# MS, BRK.B and MRSH retrospective checks

These checks cover the 989 ISO weeks per stock from January 4, 2008 through December 11, 2026. They measure how much a choice matters to the valuation. They supply no evidence that one choice predicted returns better. For realized returns and individual episodes see the separate [MS](../staging/retrospective/MS/FINDINGS.md), [BRK.B](../staging/retrospective/BRK.B/FINDINGS.md) and [MRSH](../staging/retrospective/MRSH/FINDINGS.md) findings.

## Effect of the corrections

We held the calendar, prices, Rule T calibration and method r2 constant and compared the regenerated analyses to the [first merged set](https://github.com/marcinzieba4-bot/BootomUpRiskRewardAnalyzer/tree/0e00786577d5a7096424eb241179eddc224690fc/staging/retrospective). The counts below are **weeks with a changed value**. A week can appear in several columns. The inputs come from the respective versions of `analysis.json`. The scenario column counts weeks where at least one of the four target prices changed. It ignores changes to descriptions. EPP and Ratio B use the precision stored by the model. The tier is the legacy signal, separate from the CHEAP, FAIR or RICH price state.

| Stock | Scenarios | EPP floor | Ratio B | Adjusted gap | Conservative 2y return | Tier | Price state |
|---|---:|---:|---:|---:|---:|---:|---:|
| MS | 282 | 0 | 84 | 257 | 46 | 1 | 1 |
| BRK.B | 42 | 42 | 12 | 1 | 42 | 0 | 0 |
| MRSH | 9 | 0 | 0 | 6 | 128 | 0 | 2 |

* **MS** keeps fiscal revenue, shares and the segment bridge through an EPS loss. The earnings history still omits losses. The FY2009 10-K revises FY2008 Asset Management to $548 million. Including eliminations gives exactly $22.111 billion in net revenue. A figure carried over from the earlier vintage had overstated that sum by $741 million.
* **BRK.B** incorporates the long-duration insurance revision in [Item 5, p. 49 of the first-quarter report](https://www.berkshirehathaway.com/qtrly/1stqtr23.pdf) on May 8, 2023. FY2021 Class A EPS rises from $59,460 to $59,554 and the FY2022 loss narrows from $15,535 to $15,494 per Class A share. The FY2022 loss stays outside P/E. The first affected week is May 9 and the last before the next annual report is February 23, 2024.
* **MRSH** uses the Q4 FY2009 operating loss of $10 million and diluted EPS of $0.01 once the [annual filing](https://www.sec.gov/Archives/edgar/data/62709/000119312510042765/d10k.htm) is available. The FY2010 10-K also revises its own prior-year revenue comparison. The [issuer's dividend history](https://www.marsh.com/en/corp/investors/stocks-dividend-information.html) dates rate changes to the first trading day after declaration. This convention avoids guessing the hour of announcement. Modeled income uses the known regular rate. Realized cash still uses ex-dates.

### Which calls changed?

| Snapshot | Earlier state | Corrected state | Change |
|---|---|---|---|
| MS 2013-01-25 | CHEAP | FAIR | The FY2012 release showed a loss. Keeping that year's revenue and shares moved the adjusted gap from 1.27 to 1.25, Ratio B from 1.25× to 1.28× and the conservative return from +13.0% to +11.7%. |
| MRSH 2013-07-05 | FAIR | CHEAP | The higher dividend lifted the projected two-year return from −5.2% to −4.8%. |
| MRSH 2015-06-12 | RICH | FAIR | The dividend revision moved the same measure from −15.0% to −14.6%. |

The only legacy tier change was MS on September 3, 2010, from BUY to ACCUMULATE. BRK.B's 42 corrected floors produced no new price state or legacy tier. All stock and benchmark returns, measured dividends and two-year paths remained unchanged. The closest scenario to the realized two-year price changed for one MS start on March 4, 2022.

### When the hurdle cannot be matched

The model tries 301 possible composite scores from 1.00 through 4.00. It picks the probability-weighted price closest to the price needed for a 15% annual return. On March 16, 2018, MS needed $76.06. The closest weighted price was $2,209.80 because even a small probability assigned to the extreme upside scenario dominated the average. The fitted score cannot establish the market's expectations on dates like that.

| Diagnostic | MS | BRK.B | MRSH |
|---|---:|---:|---:|
| Closest weighted price misses the hurdle price by over 1% | 498 | 279 | 170 |
| BASE below BEAR | 11 | 14 | 0 |
| No upside to BULL, so Ratio B is infinite | 175 | 101 | 140 |

Warnings in the reports identify large misses and inverted scenarios. The scenario probabilities use normalized exponential weights based on the distance to each of four centers. For scores from 1.00 to 1.25, or from 3.75 to 4.00, all four distances change together. Probabilities are constant within each of those two ranges. Floating-point rounding can choose between effectively tied scores. Treat the second decimal of those extreme composites with caution. The archive retains the house method and its original tie handling.

## Sensitivities

Each row changes one assumption at a time. Columns headed by years count price-state changes out of **105, 209, 208, 209 and 258** observations. The total includes all 989 dates, even those before a particular input became available. The final two columns count changes to the legacy tier and the EPP floor over the full series. Counts describe exposure to a modeling choice. Many adjacent weeks share the same underlying filing and price history.

The five-year test shortens only the P/E window. The flat-shares test sets historical net buybacks or issuance to zero. The two signal tests set all five business signals to the named threshold while holding the theme score and raw scenario prices fixed. In the EPS tests the earnings history, P/E, percentile, growth rates and latest eligible EPS are updated together. Actual revenue and shares stay in place.

### MS

| Change | 2008–09 | 2010–13 | 2014–17 | 2018–21 | 2022–26 | Total | Tier | Floor |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Five-year P/E | 6 | 42 | 83 | 137 | 69 | 337 | 459 | 902 |
| Flat shares | 0 | 5 | 28 | 4 | 0 | 37 | 59 | 0 |
| Signals at BEAR | 5 | 41 | 42 | 70 | 30 | 188 | 0 | 0 |
| Signals at XBULL | 1 | 7 | 0 | 0 | 28 | 36 | 0 | 0 |
| Skip the two-cent year | 0 | 23 | 60 | 34 | 1 | 118 | 172 | 344 |
| FY2012 excluding DVA | 0 | 45 | 74 | 66 | 7 | 192 | 229 | 401 |
| Positive GAAP EPS only | 0 | 0 | 0 | 43 | 10 | 53 | 69 | 313 |
| Annual growth after negative revenue | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

The two FY2012 variants start only when the 10-K reports $0.02 of diluted continuing EPS. One removes FY2012 from the EPS and P/E series. The other uses the issuer's figure excluding the debt valuation adjustment (DVA). On dates with negative quarterly net revenue, the annual test uses then-available full-year revenue growth in the projection and leaves the quarterly signals alone. This isolates the effect of extrapolating a decline greater than 100%.

### BRK.B

| Change | 2008–09 | 2010–13 | 2014–17 | 2018–21 | 2022–26 | Total | Tier | Floor |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Five-year P/E | 9 | 20 | 16 | 19 | 107 | 171 | 188 | 505 |
| Flat shares | 0 | 6 | 4 | 2 | 0 | 12 | 12 | 0 |
| Signals at BEAR | 31 | 55 | 16 | 7 | 26 | 135 | 0 | 0 |
| Signals at XBULL | 18 | 36 | 14 | 21 | 10 | 99 | 0 | 0 |
| Operating earnings | 48 | 123 | 20 | 72 | 182 | 445 | 517 | 989 |
| Operating from FY2018 | 0 | 0 | 0 | 72 | 197 | 269 | 263 | 407 |
| Keep the FY2017 tax benefit | 0 | 0 | 0 | 68 | 17 | 85 | 113 | 294 |
| Net margin at BASE | 0 | 9 | 0 | 0 | 10 | 19 | 0 | 0 |

The operating test uses opening comparatives and each subsequent year's original earnings and equivalent shares, with dollars per Class A equivalent converted to the Class B units trading on each date. It removes investment marks and follows the issuer's additional exclusions where available. It can restore years missing from the GAAP window. The second version changes only FY2018 and later, after unrealized equity gains and losses began entering net income. The FY2017 test separately restores that year's GAAP result including the tax benefit. A neutral net-margin score does not change the EPS basis.

### MRSH

| Change | 2008–09 | 2010–13 | 2014–17 | 2018–21 | 2022–26 | Total | Tier | Floor |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Five-year P/E | 0 | 65 | 121 | 40 | 63 | 289 | 353 | 635 |
| Flat shares | 11 | 6 | 1 | 0 | 3 | 21 | 22 | 0 |
| Signals at BEAR | 37 | 123 | 121 | 27 | 75 | 383 | 0 | 0 |
| Signals at XBULL | 24 | 22 | 14 | 41 | 32 | 133 | 0 | 0 |
| Positive GAAP EPS only | 45 | 111 | 143 | 30 | 28 | 357 | 345 | 804 |
| Use GAAP when positive | 0 | 106 | 143 | 30 | 28 | 307 | 299 | 780 |
| Expense gap at BASE | 0 | 1 | 1 | 0 | 2 | 4 | 0 | 0 |
| Redistribute expense weight | 2 | 1 | 4 | 0 | 2 | 9 | 0 | 0 |

The first GAAP test excludes years with nonpositive continuing EPS. The second retains adjusted EPS in those years. The expense and margin signals both respond to operating leverage. If revenue grows by g and expense by h, the change in operating margin is the previous expense-to-revenue ratio times (g − h) / (1 + g). The expense gap is h − g. Thus their opposite signs can reward the same improvement twice. The neutral test sets the 15% expense slot to BASE. The removal test distributes its weight proportionally across the remaining slots. Both preserve the original signal thresholds.
The Pearson correlation between the unrounded expense gap and the margin change is -0.9896 over the 79 original quarterly releases, including the two earlier comparisons used at the start of the series.

## Reproduce the checks

Run from the root with Python 3.10 or later. The accounting check reads staged literals offline. The replay removes future records and prices, compares the rebuilt model byte for byte and changes one active fact at the first week using each quarter, annual vintage and Marsh dividend rate. The sensitivity script first verifies the original model and report. It accepts `--json` for aggregate counts or `--details` for individual dates. None of these commands uses realized returns.

```sh
python3 retro/tools/check_financial_vintages.py
for ticker in MS BRK.B MRSH; do
    python3 retro/tools/replay_staged.py "$ticker" --cache retro/.cache
    python3 retro/tools/financial_sensitivity.py "$ticker" --cache retro/.cache
done
```

The cache is local to the build. With `--cache`, missing prices cause a failure and the tools never refresh them. Without that option the house Yahoo cache policy applies. A later download can include revised history. These SHA-256 digests identify the original Yahoo responses through December 16, 2026, including metadata. A metadata change alone can produce a different digest. SPY is used only for outcome comparisons.

```text
7d9a6dcbc795612662c5e86b2acdd05c5ff9855a0b7cab21d940cc938a008b64  retro/.cache/BRK-B.json
0f792a62cda5f93d3a67888706b7ed8fb9060c26dc9fa9ff23cb18b84192b760  retro/.cache/MRSH.json
def4c24e909d2c3651bd207f77e4658f449cb50c33da9eed440b0c0e446ff3ae  retro/.cache/MS.json
ada4e783e74fc76a054be6d5378c2e524978332abd11d25811c8ab9d937960f1  retro/.cache/SPY.json
0753aa8ab72e5aafa033cda769df7c798fa3dff38a61d7469fc0ad088d6b8ca4  retro/.cache/_GSPC.json
```
