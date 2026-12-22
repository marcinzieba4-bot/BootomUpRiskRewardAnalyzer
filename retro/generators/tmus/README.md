# T-Mobile US retrospective

The [dated ledger](../../facts/TMUS.json) holds the following:
- 89 sources
- 45 earnings releases
- 18 annual history vintages
- 14 common dividend declarations
- seven capital authorizations

Each source record gives the filing, accession, acceptance time, URL and the exhibits used. For a dividend notice it gives the issuer announcement and its original date.

Units:
- Amounts are US dollars in millions, except per-share figures, guides and authorizations. Guides and authorizations are in billions.
- Diluted shares are in millions.
- Churn is monthly, in percent.

## Eligibility and the FY2015 start

The [FY2013 Form 10-K](https://www.sec.gov/Archives/edgar/data/1283699/000128369914000012/tmus12312013form10k.htm) records three facts about the issuer:
- The MetroPCS combination was a reverse acquisition, with T-Mobile USA as the accounting acquirer.
- The listed issuer's CIK 1283699 also covers MetroPCS.
- The combined company's stock first traded as TMUS on the NYSE on May 1, 2013.

The [FY2015 Form 10-K](https://www.sec.gov/Archives/edgar/data/1283699/000128369916000073/tmus12312015form10-k.htm) records the move to Nasdaq on October 27, 2015. The builder never uses a MetroPCS-era price.

**The EPS history starts in FY2015. This is a judgement about the reverse acquisition, not a gap in the filings.** The FY2013 10-K prints diluted EPS for the predecessor, T-Mobile USA, on its 535,286,077 shares:

| Year | Predecessor diluted EPS | Status |
| --- | ---: | --- |
| FY2009 | $2.75 | Usable |
| FY2010 | $2.53 | Usable; the FY2014 10-K repeats it |
| FY2011 | $(8.81) | Loss year (impairment) |
| FY2012 | $(13.70) | Loss year (impairment) |

Two later years fail the exceptional-item screen:
- **FY2013:** diluted EPS was $0.05. MetroPCS transaction and integration costs plus restructuring were $162 million, against $51 million of pretax profit.
- **[FY2014](https://www.sec.gov/Archives/edgar/data/1283699/000128369915000010/tmus12312014form10-k.htm):** EPS was $0.30. An $840 million spectrum gain exceeded pretax profit of $413 million.

Neither release published an EPS figure excluding these items.

Under method r2, a series could take each year from the latest filing that reports it and could include pre-listing years (the AVGO precedent). The loss years and the two screened years would then be gaps. From 2014-02-28, 104 weekly dates (to 2016-02-12) could have been valued on FY2010's $2.53. The 43 weeks before that have no annual per-share history on the accounting acquirer's basis and could not be built.

The builder does not use the predecessor EPS, for three reasons:
- It is four or more years stale.
- It predates MetroPCS.
- It rests on a share count that no longer existed.

The builder keeps that decision with an assertion in `build_tmus.py` (no EPS year before the listing year) and a filter in `gen_tmus.py` (annual EPS from FY2015). Predecessor operating figures still calibrate Rule T, because those are ratios and growth rates, not per-share values. This start date is a judgement call. The Claude review of 2026-12-21 kept the FY2015 start; extending the series is an owner decision. See the judgement list below.

FY2015 diluted EPS of $0.82 became public on February 17, 2016. The first weekly comparison uses that release and the Q3 2015 print, and the P/E history begins in FY2015.

| Requested dates | Available weeks | Excluded |
| --- | ---: | ---: |
| 2008-01-01 to 2009-12-31 | 0 | 105 |
| 2010-01-04 to 2013-12-31 | 0 | 209 |
| 2014-01-06 to 2017-12-29 | 98 | 110 |
| 2018-01-01 to 2021-12-31 | 209 | 0 |
| 2022-01-03 to 2026-12-11 | 258 | 0 |
| **February 18, 2016 to December 11, 2026** | **565** | **424** |

## Filing chronology

The generator selects Item 2.02 results from the SEC submissions index. Each release works as follows:
- Exhibit 99.2 supplies the consolidated statement and the churn table. The current quarter and the year-ago quarter come from the same statement.
- The preceding print supplies the sequential comparison.
- The script checks header dates, statement balances and weighted average diluted shares.

A Q4 release supplies the annual figures until the 10-K is public. The 10-K then replaces the three years it covers. Each full-year release is checked against its own 10-K. The latest annual filing also supplies the quotations on competition and debt.

Dating rules:
- EDGAR acceptance times are converted to Eastern time. A release accepted at or after 4 p.m. first counts on the next trading day, which can lag an earlier press wire.
- A dividend notice on the issuer's site with no time of day also counts from the next trading day.
- The September 2023 first dividend and the September 2024 increase use timed 8-Ks.

Capital return inputs:
- Only declared common cash dividends enter the return calculation.
- Authorizations are context only.
- The share-count term uses reported weighted average diluted shares, so issuance counts as well as repurchases.

The review of business updates and corrections covers May 1, 2013 to December 11, 2026: 274 Forms 8-K and five amendments. Their text and Exhibit 99 were searched for guidance, targets, expectations, reclassifications and restatements. Events that bear on the modeled series or on how to read guidance are in the ledger. A filing-based search can miss remarks made outside filings.

| Date or period | Effect |
| --- | --- |
| Q1 2017 / January 22, 2018 | Interest on installment receivables moves into other revenue. A dated 8-K then revises FY2015 revenue from $32,053m to $32,467m and FY2016 from $37,242m to $37,490m. The FY2017 10-K confirms both. A June 2018 cash-flow recast leaves the income statement unchanged. |
| Q1 2018 | The new revenue standard changes that year's results. Quarterly comparisons keep the issuer's basis. The FY2018 EBITDA outlook is stated before the standard. The first FY2019 outlook excludes the new lease standard. |
| April 1, 2020 | At the [Sprint closing](https://www.sec.gov/Archives/edgar/data/1283699/000119312520093622/d886127d8k.htm) T-Mobile withdrew its standalone guidance. The [Q1 results](https://www.sec.gov/Archives/edgar/data/1283699/000128369920000104/tmus03312020form8-k.htm) still exclude Sprint and guide Q2 Adjusted EBITDA to $6.2–6.5 billion. The June update keeps that range. Q2 and Q3 give second-half outlooks. |
| Q2 2020 onward | Reported results include Sprint. The prepaid business sold to DISH is a discontinued operation. Q2 continuing diluted EPS is −$0.17 and FY2020 continuing EPS is $2.37. The Q2 10-Q moves some advertising and search revenue into service revenue. Comparisons through Q1 2021 span the merger. |
| August–September 2025 | The purchase of UScellular assets closed on August 1. In September management estimated Q3 service revenue of $400m and Core Adjusted EBITDA of $125m from the acquired business. Reported results include the acquisition once published. |
| February 2026 | The $77 billion service revenue target excludes equipment and other revenue. The issuer moved its churn disclosure to postpaid accounts. The Q1 2026 release is the first without phone churn. |

Exhibit 99.1 supplies the outlook values. Adjusted EBITDA, later Core Adjusted EBITDA, is neither revenue nor an operating margin. Multi-year service targets and the pro forma figures for the proposed Sprint merger are not a full-year guide either. With no revenue or EPS guide, BASE carries the latest quarter's total revenue growth with no margin step, under the UNP fallback rule. A merger can move both growth and the share count sharply, and the series keeps that behaviour (see the judgement list).

## EPS, risks and signals

The charge screen tests each year's annual earnings reconciliation:
- **Rows counted:** merger, disposal, impairment, legal and "other" rows, plus spectrum gains from the income statement. The rows include "Other expense (income), net", which is a nonoperating line and not a one-off.
- **Rows left in earnings:** recurring stock compensation, financing expense, depreciation and amortization.
- **Trigger:** expenses above pretax earnings, or gains above half of them. This is the pretax form of the AAPL FY2002 one-off test and the AVGO mirror test.

Separate after-tax disclosures provide a cross-check. Which rows count is a judgement. `gen_tmus.py` asserts the screen's result (only FY2022 is distorted), so a change to the rows fails loudly rather than silently.

Results by year:
- **[FY2017](https://www.sec.gov/Archives/edgar/data/1283699/000128369918000010/tmus12312017form8-k.htm):** uses the company's $2.29, which excludes tax-reform and other net tax benefits, spectrum gains and hurricane impacts. GAAP EPS was $5.20.
  - This follows the ACN company-figure rule. GAAP is more than twice the company figure, so it fails the AVGO mirror test.
  - The r2 alternative would be to exclude FY2017, not to use GAAP.
  - The $2.29 also strips spectrum gains, which FY2016 GAAP keeps. This is a basis seam between the two years.
- **FY2020 and FY2021:** remain at GAAP continuing EPS, $2.37 and $2.41.
  - The identified rows total $3,227m and $3,327m against pretax income of $3,530m and $3,351m. Those totals include "Other expense, net" of $405m and $199m, which is nonoperating. Merger-related costs alone were $1,915m and $3,107m.
  - After tax, the company put FY2021 merger costs at $2.3 billion, or $1.86 per share, against $3,024m of net income. That does not meet the AAPL FY2002 test.
  - A published per-share cost is not a published adjusted EPS (the ACN FY22 precedent), so GAAP stands.
- **[FY2022](https://www.sec.gov/Archives/edgar/data/1283699/000128369923000007/tmus-20230201.htm):** merger-related costs of $4,969m pretax exceeded pretax income of $3,146m. After tax they were $3.7 billion against $2.59 billion of net income. The company published no full-year EPS excluding them.
  - Once the release was public, the model dropped FY2022's $2.06 and that calendar year's P/E observations.
  - It kept revenue and shares, and carried FY2021's $2.41 until the FY2023 release (the NKE latest-year rule).
  - Nothing is interpolated across the gap.

**Durability:** the assessment is DURABLE, risk 2. Service revenue recurs. Competition, churn and debt can erode earnings. No annual review found evidence that the market prices a substitution theme for wireless access, so the theme signal stays at 2/4 and there is no theme pair among the structural factors.

**Rule T** was frozen at the first qualifying print, using annual rows then public in the FY2013–15 10-Ks. How the bands are set:
- Each pair of years gives one year-over-year change.
- BASE, BULL and XBULL are the worst, median and best changes.
- BEAR extends the worst by its distance to the median.
- Changes are rounded to whole percentage points or ten basis points.
- Costs and churn score better when lower.

| Signal | Years of levels | BEAR | BASE | BULL | XBULL |
| --- | --- | ---: | ---: | ---: | ---: |
| Service revenue growth, % | 2009–15 | −19 | −7 | 5 | 17 |
| Total revenue growth, % | 2009–15 | −13 | −4 | 4 | 24 |
| Postpaid phone churn change, bp | 2012–15 | 0 | −10 | −20 | −60 |
| Cost of services / service revenue change, bp | 2011–15 | 200 | 60 | −80 | −350 |
| Operating margin change, bp | 2009–15 | −6,640 | −3,340 | −40 | 3,650 |

The 2011–12 impairments and the MetroPCS combination widen the margin and growth bands. The phone churn history has only three changes. The cost measure excludes depreciation. Account churn has a different denominator from phone churn, so the reports show it separately. From Q1 2026 the phone churn signal has no reading and scores BASE, as AAPL's Mac units and NKE's futures did.

The [sensitivity helper](sensitivity.py) runs these tests:
- shortens the multiple window to five years;
- restores GAAP FY2017, an alternative r2 does not allow (see above);
- keeps FY2022;
- uses service growth for BASE;
- tests account churn against the phone thresholds.

Each EPS test recomputes both the anchor and the multiples. The last two tests measure imperfect substitutes and leave the baseline inputs unchanged.

## Judgement calls that could carry hindsight

None of these changes a metric. Each was measured by Claude on 2026-12-21 with patched copies of the staged models. Only classes and tiers were compared; no returns were computed.

1. **FY2015 start (reverse acquisition).** The predecessor EPS of FY2009–10 is left out. Under the AVGO pre-listing precedent, 104 more weekly dates (2014-02-28 to 2016-02-12) could be built on FY2010's $2.53. The series was not extended; that is an owner decision.
   - **Owner decision 5 (2026-12-22): kept as is.** The predecessor EPS is stale (pre-MetroPCS, a different share count), so the series still starts on 2016-02-18.
2. **BASE across the Sprint closing.** On the 51 dates from 2020-08-07 to 2021-07-23, the latest-quarter fallback (UNP rule) carries growth of +61% to +78%, which includes Sprint, against a standalone year-ago quarter. BASE is +59.7% to +73.0%/yr.
   - Flat sales would change the class on all 51 dates: CHEAP→RICH 18, CHEAP→FAIR 8 and FAIR→RICH 25.
   - Service growth as BASE would change 24 of them, all FAIR→RICH.
   - This follows AVGO, which kept acquisition-swollen guides as published (+112% to +123% BASE on 44 dates), and the LOW rule. A scope-change rule would need a new method version.
   - **Owner decision 5 (2026-12-22): kept as is.** BASE keeps the quarter as published.
3. **GAAP FY2020 and FY2021, with FY2022 excluded.** These merger-depressed years put the P/E at 31–63x in 2021 and 43–67x in 2022–23. Every date in 2022–2023 (104) is RICH. BEAR is −41.0%/yr (FY2019 $4.02 to FY2020 $2.37) on the 306 dates from 2021-02-05.
   - The alternative would add the published per-share merger costs: FY2021 at $2.41 + $1.86 = $4.27, and FY2022 kept at $2.06 + $2.97 = $5.03 ([Q4 2022 release](https://www.sec.gov/Archives/edgar/data/1283699/000128369923000007/tmus12312022ex991.htm)).
   - That would change 81 classes: RICH→FAIR 47, RICH→CHEAP 29, FAIR→CHEAP 4 and CHEAP→FAIR 1. By year: 2022 25, 2023 48, 2024 3, 2025 4, 2026 1.
   - It departs from the ACN FY22 precedent and XOM's "nothing is derived", so it would need an r2 change for every ticker.
   - **Owner decision 5 (2026-12-22): kept as is.** FY2020-21 stay at GAAP and FY2022 stays excluded.
4. **The FY2015 trough as the base of BULL and XBULL.** BULL, the decade EPS CAGR, is 106%/yr in 2017, 67% in 2018, 60% in 2019, 49% in 2020 and 30–31% in 2024–25.
   - BULL is above 30%/yr on 339 dates, and XBULL is above 50%/yr on 513.
   - The tier is BUY on 203 of the 209 dates in 2017–2020, with a median Ratio B of 0.09.
   - This is r2 applied as written: there is no floor on the base year.
5. **Rule T calibrated on impairment years.** Because the bands are wide, some readings never occur:
   - Operating margin change never scores BEAR or XBULL on any of the 565 dates.
   - Service revenue growth never scores BEAR.
   - Flat phone churn scores BEAR on 354 of the 532 dates with a phone churn reading.
   - This follows the AVGO bounds rule (GAAP impairment years stay in). Recalibrating would be a method change.
6. **The 2026 service revenue guide is not used.** The 2026-02-11 update guides service revenue to about $77.0 billion, +8.0% on FY2025. BASE keeps total revenue growth, because the history and the growth factor are on total revenue. Using the service guide changes 0 classes and 0 tiers on its 44 dates.
7. **The share-count term.** The decade net-buyback term includes the stock issued for Sprint. It reaches −6.8 pp/yr and is still −3.3 to −3.9 pp in 2026, even though Q3 2026 diluted shares were 4.9% lower than a year earlier. This is r2's rule, and AVGO shows the same pattern.
8. **Which reconciliation rows the charge screen counts**, and **FY2017's company figure in place of exclusion** (see above).

## Reading the operating and earnings checks

**Revenue bridge.** The weekly report splits the year-over-year dollar change in revenue into service, equipment and other revenue. It subtracts the change in service costs from the change in service revenue to show the dollars left before depreciation and other expenses. The current release's two columns supply all six revenue values and both share counts. Revenue per diluted share divides each quarter's revenue by its own weighted average diluted shares, so it shows the effect of issuance or repurchases. It cannot show customer growth or organic growth.

**Structural factors.** The multiple names the fiscal year and basis of the EPS carried forward. The franchise row gives service revenue, its growth, its share of revenue and churn. The financing row comes from the income statement: the ledger has no balance-sheet figures. It shows how much interest and other nonoperating items took from pretax income, against operating income. The catalysts name the next release, the company's outlook in force, churn, service costs, margin and capital return for that date.

**EPS checks.** The earnings check sums the last four releases' originally reported continuing diluted EPS, exceptional items included. Each release has its own share count and rounding, so the sum can differ from a full year's EPS even at year-end. The check needs four releases, so it starts with the Q2 2016 print.

The bridge checks use the prior year's GAAP pretax margin and tax rate. FY2017's rate is a benefit of −43.5% (tax reform). On the 52 dates from 2018-02-09 to 2019-02-01 the reports say that this overstates the checks (about $5.2 to $5.7 against the $2.29 anchor). AVGO also keeps negative rates as published, display only.

**Second-review tests.** Two tests added after scoring separate the acquisition comparison from earnings timing. Neither changes the r2 forecast.

* **Flat sales across the Sprint closing.** For Q2 2020 through Q1 2021 the current quarter includes Sprint and the year-ago quarter does not.
  - The test sets projected revenue growth to zero, in both the growth factor and the revenue bridge.
  - It keeps both observed growth signals, the annual share term and all earnings inputs.
  - The weekly report shows the resulting BASE EPS and price.
  - A flat path is a reference point. It does not estimate how the combined business would have done a year earlier.
* **Trailing four quarterly EPS.** With four releases and a positive sum, the test puts the sum in place of the EPS carried into the open fiscal year.
  - It recomputes that period's P/E observations, the whole distribution, the current percentile and the annual lows.
  - Prior-year EPS, excluded years and the historical EPS growth rates stay fixed. Everything else in the baseline stands.
  - A change can reflect special items or dilution as well as a shift in profitability.

## Changes in the Claude review (2026-12-21)

There are no data fixes (F1) and no builder fixes (F3). Every metric, class, price state and tier is unchanged on all 565 dates. The check compares each date's `analysis.json` metrics with the baseline saved before the change.

The review changed only display text, in `build_tmus.py` and `templates/tmus_engine.py.tmpl`:

- **Cited filings and wording:**
  - Filings are named as a reader would, for example "Q4 2017 release, 2018-02-08" or "FY2025 10-K (2026-02-12)".
  - The normalization notes now state facts ("FY2022 is left out of the EPS history…") instead of builder instructions ("Exclude year.", "Use issuer EPS…").
- **Removed text:**
  - "Fixed house score."
  - The streaming and substitution-theme boilerplate that appeared on every date.
  - "Recurring connectivity demand supports durability."
  - The identical line "Higher churn or rising service costs could weaken operating leverage."
  - A Q1 2021 note that repeated the Sprint flat-sales line.
- **New dated content:**
  - The financing row says plainly that it comes from the income statement, because the ledger has no balance-sheet figures. Signed dollar amounts carry their "$".
  - A dated KEY TRIGGER states the change in service and total revenue growth and the year that sets BEAR.
  - Catalysts name the next release, the outlook in force, churn, service costs, margin, and dividends, authorizations and the share change.
  - The franchise row gives service revenue, its growth and share, and churn.
- **Display fixes:**
  - From Q1 2026 the reports say that the company reports account churn instead of phone churn.
  - A one-year history reads "no prior-year comparison" instead of "growth comparison unavailable".
  - The bridge flags FY2017's negative tax rate.
  - The 52-week-low line and the conservative-case note no longer break mid-phrase.
  - The share-count term names its FY span.

The second-review lines (the Sprint flat-sales stress, the trailing EPS check and the revenue bridge) are kept word for word. The reports add no new stress test.

These changes were decided from r2, the filings and the Claude reports for XOM, MSFT and PEP, without consulting outcomes. During the audit, the first rows of the TMUS SERIES.md, which carry hindsight columns, were seen; nothing here relies on them.

**Disclosure.** Codex built the whole TMUS series in one commit, "Freeze TMUS weekly models…" (a12415b2a0, 2026-12-21 14:09 +0100). Outcome scoring followed 12 minutes later (ff505b1f55, 14:21). No record shows each judgement call being decided before outcomes existed.

After scoring, the second review added these display lines to `report.txt`, which is a training input:
- the revenue mix;
- the trailing EPS check;
- the Sprint flat-sales line;
- the EPS basis label;
- the earlier financing text.

Those additions changed no metric, but choosing which stresses to show after seeing outcomes is a possible hindsight channel. Owner decision 7 (2026-12-22) leaves the revenue mix (with the service-margin and share lines beside it), the trailing EPS check and the Sprint flat-sales line out of training exports (marked in the engine; `retro/tools/export_training.py`). The EPS basis label and the financing text were reworded in place and stay, as does the summary's note that the year-ago quarter excludes Sprint, which describes the scored growth input.

## Reproduction

Run from the repository root with the usual retro price caches. Keep the downloaded corpus outside the repository. The ledger's direct links identify each document. Investor relations URLs and markup may change.

```sh
D=$(mktemp -d)
python3 retro/tools/edgar.py --sleep 1 index 1283699 "$D"
python3 retro/tools/edgar.py --sleep 1 fetch 1283699 "$D" --from 2013-05-01 --to 2026-12-11 --forms 10-K 8-K 8-K/A
python3 retro/tools/edgar.py --sleep 1 fetch 1283699 "$D" --acc 0001283699-20-000165
python3 -I retro/generators/tmus/fetch_dividends.py --filings "$D"
python3 -I retro/generators/tmus/gen_tmus.py --filings "$D" --out "$D/TMUS.json"
cmp "$D/TMUS.json" retro/facts/TMUS.json
python3 -I retro/tools/verbatim.py "$D/checklist_tmus.json"
python3 retro/tools/forward_refs.py TMUS
python3 -I retro/tools/selftext.py TMUS --filings "$D"
curl --fail --user-agent 'BottomUpRiskReward Research' https://data.sec.gov/api/xbrl/companyfacts/CIK0001283699.json -o "$D/companyfacts.json"
python3 -I retro/generators/tmus/verify_xbrl.py "$D/companyfacts.json"
```

Results of the reproduction checks:
- The ledger regenerated byte for byte, and all 967 checklist strings matched.
- The forward-reference scan found none in 214 facts.
- All 355 self-text tokens passed, on a corpus that also included other 10-Qs.
- [The independent XBRL check](verify_xbrl.py) matched 272 interim and 88 annual figures. It uses the original filing's accession for both the current and comparative columns, and checks Q4 releases against their full-year statements. It never supplies values to a model.

```sh
python3 retro/build_tmus.py --out "$D/models" --weekly 2008-01-01 2009-12-31
python3 retro/build_tmus.py --out "$D/models" --weekly 2010-01-04 2013-12-31
python3 retro/build_tmus.py --out "$D/models" --weekly 2014-01-06 2017-12-29
python3 retro/build_tmus.py --out "$D/models" --weekly 2018-01-01 2021-12-31
python3 retro/build_tmus.py --out "$D/models" --weekly 2022-01-03 2026-12-11
python3 retro/tools/extended_review.py TMUS replay --cache retro/.cache
python3 retro/tools/leak_scan.py TMUS
```

The last two commands check the staged archive. The leak scan reports 16 numeric matches, and none of them is a leak:
- **3 are counts of P/E observations:** 1,164 on August 16, 2019, 1,806 on March 4, 2022 and 1,927 on August 26, 2022. They happen to equal later accounting figures. Each comes from that day's price history and then-public EPS alone.
- **13 are the equipment revenue change of −$1,085 million** in the reports from July 28 to October 21, 2022. Both $4,130 million and the prior $5,215 million appear in the [July 27 financial supplement](https://www.sec.gov/Archives/edgar/data/1283699/000128369922000111/tmus06302022ex992.htm). The difference happens to match a Q3 2026 tax figure. Rebuilding with all later releases removed reproduces each change.
