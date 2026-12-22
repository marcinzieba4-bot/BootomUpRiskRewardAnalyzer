# Verizon Communications, NYSE VZ

The [dated ledger](../../facts/VZ.json) feeds the [builder](../../build_vz.py) and the [r2 engine](../../templates/vz_engine.py.tmpl). There are 989 weekly snapshots, from January 4, 2008 to December 11, 2026. The five house windows hold 105, 209, 208, 209 and 258 dates. The fiscal year ends in December. The ledger uses USD millions and millions of weighted diluted shares. Earnings and cash are in dollars per share. Models show revenue and diluted shares in billions.

Before using these results, read [Judgement calls that could carry hindsight](#judgement-calls-that-could-carry-hindsight), [Changes in the Claude review (2026-12-21)](#changes-in-the-claude-review-2026-12-21) and [Decision 6: one EPS basis from 2022 (2026-12-22)](#decision-6-one-eps-basis-from-2022-2026-12-22).

## Rebuild the source ledger

Use Python 3 with lxml. Run from the repository root, with a scratch directory outside the checkout. The Yahoo VZ trading calendar gives the next session for late filings. The EDGAR index, the full submissions and the issuer's dividend page are not kept in version control. The SEC helper sends the project's plain client name and no email address.

```sh
scratch=$(mktemp -d)
python3 retro/tools/edgar.py --sleep 1 index 732712 "$scratch"
python3 - "$scratch" <<'PY'
import csv, hashlib, sys
from pathlib import Path
sys.path.insert(0, 'retro/tools')
import edgar
scratch = Path(sys.argv[1])
with open('retro/generators/vz/submissions.csv') as manifest:
    for row in csv.DictReader(manifest):
        folder = scratch / edgar.sub(row['form'])
        folder.mkdir(exist_ok=True)
        path = folder / (row['accession'] + '.txt')
        data = path.read_bytes() if path.exists() else edgar.get(row['url'], edgar.UA, 1)
        if hashlib.sha256(data).hexdigest() != row['sha256']:
            raise ValueError(f'Check original filing {path.name} before proceeding')
        if not path.exists():
            path.write_bytes(data)
PY
curl --fail --location https://www.verizon.com/about/investors/dividend-history --output "$scratch/div.html"
python3 retro/generators/vz/gen_vz.py "$scratch" "$scratch/VZ.json"
cmp "$scratch/VZ.json" retro/facts/VZ.json
python3 -I retro/tools/verbatim.py "$scratch/checklist.json"
python3 retro/tools/forward_refs.py VZ
```

**Not yet re-run.** The Claude review changed `gen_vz.py` and `evidence.py` to emit the dividend timing and the FY2010 record described below. `VZ.json` was edited to match, but the full generator has not been run again since. Until it is, the `cmp` line above is unverified for the new fields.

[The manifest](submissions.csv) fixes 490 filings: accession numbers, forms, filing dates, UTC acceptance times, 8-K items, full-submission URLs and SHA-256 digests. It covers 380 8-Ks, 16 amendments, 60 quarterly reports and 20 annual reports filed from 2007 to the cutoff, plus 14 earlier filings. The 282 rows marked `screen` record the rest of the 8-K review. They supply no model figures. One of them, the 8-K of March 3, 2017, now supplies the time of a dividend declaration. The generator checks every hash, reads the selected filings again and compares the acceptance header with the index. It applies the [house clock](../../tools/edgar.py) in New York time: a filing accepted at or after 4 p.m. enters the next session, and a record with a date but no time enters before the open. All 80 earnings releases came before the open. Of these, 78 form the quarterly panel. It starts in Q2 FY2007, which is the prior quarter for the first active report, Q3 FY2007.

[filings.py](filings.py) reads text, tables and exhibits. [statements.py](statements.py) takes the quarterly and annual columns. Where subtotals exist, it checks operating income against revenue less expenses, and it matches repeated selected data. The six fields are revenue, operating income, depreciation and amortization (D&A), interest expense, diluted EPS and diluted shares. For both periods in each of 59 later 10-Qs, **all 708 cells agree** with the release. A later filing becomes a source only once it is public.

The [issuer's dividend history](https://www.verizon.com/about/investors/dividend-history) gives 77 declaration dates and amounts. The first is $0.43 on December 6, 2007. The last is $0.7075 on December 3, 2026. The page gives no time of day. A declaration therefore enters the next trading session, as for MRSH. The two exceptions have an 8-K accepted before the close on the day: March 3, 2017 (12:42 p.m.) and January 30, 2026 (8:35 a.m.). Annual cash is four times the latest rate.

The generator finds [management outlooks, transaction evidence and annual risks](evidence.py) in their own filings. Before the review, the word-for-word check found 4,225 of 4,225 strings in the normalized rows. The review added 10 strings from four filings and checked them separately with `verbatim.py` (10 of 10). This shows the quotes were copied correctly. Choosing which measure or guide applies is still a judgement. The forward-reference scan now covers 672 dated facts with no hits (669 before the review). A separate scan of the company's own text used 201 dated filings. Its 13 flags were the source label MERGER, editorial words and joined capitalized fragments such as “EPS. Service” and “The Frontier”. No figure or date was flagged.

## Accounting and guidance

The 62 historical releases, annual reports and recasts replace only the fields they republish. Each annual price uses the earnings for that fiscal year known on the valuation date, with the current anchor for later dates. The company's EPS before special items survives updates to the reported figure. FY1997 has only the selected EPS and condensed merger-era data. FY1998 through FY2009 use the company's adjustments as they were published, including later changes to comparatives. The January 21, 2011 pension recast changes FY2009 reported EPS from $1.29 to $1.72 and Q3 FY2010 from $0.31 to $0.23. Adjusted FY2009 stays $2.40.

FY2010 reported EPS of $0.90 arrives on January 25, 2011. The company's $2.08 figure and the FY2011 outlook enter on January 28, the date of the filing. Only the January 26, 2011 snapshot falls in between. On that date FY2010 is excluded as distorted: the special items Verizon had listed for its four quarters total $1.31 a share, more than the $0.90 reported. The snapshot carries FY2009's $2.40 forward and leaves FY2010's days out of the P/E window (“10-yr ex-FY10”). See [the review changes](#changes-in-the-claude-review-2026-12-21).

FY2011–15 use the company's reconciliations, which remove pension remeasurement. FY2016 uses reported $3.21 until Verizon publishes a comparable $3.87 on January 23, 2018. FY2017–21 again use adjusted EPS, which removes the FY2017 tax benefit. From FY2022, management also excludes recurring acquisition amortization. The history therefore keeps reported EPS from FY2022. That keeps the FY2023 Business goodwill impairment in the history. Since owner decision 6 (2026-12-22), an EPS outlook published from January 25, 2022 excludes the same amortization and so gives no EPS value; the last full year carries forward, and the anchor and the P/E history stay on one basis. From 2024-01-24 to 2025-01-17 that anchor is FY2023's reported $2.75, impairment included: the year does not meet the distortion test, because its items ($1.96 a share) are less than reported EPS.

There are 36 outlook records. Some only explain why a partial target or a comment in words cannot fill a model field. Until January 25, 2022 the model uses the midpoint of a numeric full-year EPS range, or applies a stated growth rate to the named base. Without either, and for every EPS outlook from that date (decision 6), it carries the last full fiscal year forward; the revenue outlook still sets BASE. Without a numeric revenue outlook, BASE uses the latest quarter's year-on-year revenue growth, rounded to one decimal. No outlook gives an operating margin. Wireless service, service and other, mobility and broadband, adjusted EBITDA and deal accretion all cover less than the whole company or measure something else.

| Fiscal year | Outlook used |
|---|---|
| 2008–10 | FY2009 preliminary $2.39–2.41 from January 8, 2010. The FY2010 outlook covers only the second half. |
| 2011–12 | FY2011 EPS growth 5–8% on $2.08 and comparable revenue growth 4–8% on $104.426 billion. FY2012 EPS $2.40–2.61. |
| 2013–19 | No numeric full-year EPS outlook. Revenue growth target 4% from February 24, 2014. FY2015 at least 4%, then at least 3% excluding AOL from July 21. The minimum is used as a point. |
| 2020 | EPS growth on $4.81: 2–4%, then −2% to +2% in April, then 0–2% in October. |
| 2021–22 | FY2021 $5.00–5.15, then $5.25–5.35 and $5.35–5.40. FY2022 $5.40–5.55, kept through April's “lower end” comment, then $5.10–5.25 from July 22; the FY2022 ranges exclude acquisition amortization and are shown, not used (decision 6). |
| 2023–25 | Shown, not used (decision 6): FY2023 $4.55–4.85. FY2024 $4.50–4.70. FY2025 growth 0–3%, then 1–3%, on adjusted $4.59. |
| 2026 | Shown, not used (decision 6): $4.90–4.95, $4.95–4.99, $4.99–5.04 and $5.04–5.06. The outlook includes Frontier from closing. |

## Ownership and valuation inputs

Verizon consolidated all wireless revenue while Vodafone held 45% of Verizon Wireless. The buyout closed on February 21, 2014 and issued 1,274,764,121 shares. The model uses the reported diluted average as it changes, including 3.430 billion in Q1 FY2014. The display check approximates net margin as EPS times diluted shares divided by revenue. It can lag a change of ownership and it includes dilution. Annual segment weights include the corporate and eliminations line. The segment recasts of 2010 and 2016 and the move to Consumer and Business on June 19, 2019 enter when published.

Yahoo shows three non-cash distributions as price factors. The builder restores the series to the units of the valuation date, then removes earlier factors on dates before each event. Verizon's share count and EPS units are not affected. Since owner decision 6 (2026-12-22), a P/E reading whose year's EPS already excludes the distributed business uses the adjusted price instead: FY2005–06 days before Idearc and FY2010 days before Frontier, from the dated recasts in the fact sheet ([details](#decision-6-one-eps-basis-from-2022-2026-12-22)). The older two-for-one split stays in historical prices and the merger-era comparatives.

| Distribution | Trading date | Yahoo factor |
|---|---|---|
| Idearc | 2006-11-20 | 100000 / 96334 |
| FairPoint | 2008-04-01 | 100000 / 99537 |
| Frontier | 2010-07-02 | 1000000 / 937889 |

The April 2016 landline sale and the January 2026 Frontier acquisition changed the business. Neither creates another price factor. Reported growth can include changes in scope. The 2011 comparable outlook and the 2015 AOL exclusion are the only explicit adjustments to the revenue forecast.

## Rule T and evidence

Each signal's bands use the comparable pairs available before the first valuation, across FY1997–06. That gives nine annual changes, or eight for D&A, which starts in FY1998. Rule T rounds percentage changes to whole points and spreads to tens of basis points. BASE, BULL and XBULL are the worst, median and best years. BEAR extends the median-to-worst gap once more.

| Quarterly signal, year over year | BEAR | BASE | BULL | XBULL |
|---|---:|---:|---:|---:|
| Revenue growth, % | −4 | 1 | 6 | 27 |
| D&A share of revenue, bp change | 410 | 200 | −20 | −310 |
| Interest share of revenue, bp change | 220 | 90 | −40 | −80 |
| Diluted share growth, % | 8 | 4 | 1 | −1 |
| Operating margin, bp change | −660 | −340 | −10 | 680 |

The quarterly margin uses operating income before special items through Q4 FY2009 and the adjusted reconciliation in Q4 FY2013. Other quarters use reported operating income; the report says which. D&A and interest always use reported revenue.

The latest annual Item 1A supplies the risk quote and the question to watch. The franchise is DURABLE, risk 2: monthly billing for connections and a network that is costly to copy, against price competition and changes in technology. Streaming goes on watch when the taxonomy adds it in August 2015. At first the risk to bundled video is an inference from what Verizon says about video on its networks. From the February 2018 10-K, Verizon names the shift away from linear video. No dated evidence shows the market repricing Verizon for it. While streaming is on watch, the report shows an opportunity and a risk of equal size (+0.20 and −0.20 at 10% each), so the net effect is zero.

## Weekly operating and valuation comparisons

The weekly multiple names the fiscal year and the EPS basis it uses. Without a numeric outlook it names the year carried forward. The floor (EPP) and the scenarios keep the original r2 calculations. Two added checks run the same engine and thresholds on inputs public on the same day. Each shows the P/E, floor, BASE price, price state and tier for both cases. These lines were added after the series had been scored; see the judgement calls below.

* **Amortization-excluding guidance.** The [January 25, 2022 release](https://www.sec.gov/Archives/edgar/data/732712/000073271222000004/0000732712-22-000004.txt) says adjusted EPS will exclude acquisition amortization from 2022. After that, the check compares the anchor, the last annual EPS that still includes this cost, with the numeric outlook. Before decision 6 the two cases were the other way round, and the check was called “Comparable annual EPS”. All past earnings and revenue inputs stay fixed. The P/E range, percentile and calendar lows are recomputed. The comparison also carries any impairment in the annual base, so the difference cannot be put down to amortization alone.
* **Quarter growth for revenue floors.** Only a consolidated outlook phrased as “at least” triggers this check. It applies the latest quarter's year-on-year growth to the prior year's revenue and leaves EPS alone. The FY2014 point target and the FY2011 range are unchanged. In the second half of FY2015 the minimum excluded AOL while quarterly growth could include it.

Each release's wireless line has one of four scopes: retail postpaid churn, phone-only churn, Consumer retail postpaid churn and postpaid phone net additions. The report compares a quarter with the prior quarter and the year-ago quarter only when both releases use the same scope. Churn changes are in basis points and net additions in lines. Each figure stays tied to its own release, even if a later statement changes. Scope changes rule out a long calibration, so these lines are context for the franchise factor and carry no score.

## Offline verification

```sh
python3 -I retro/generators/vz/check_vz.py
python3 retro/tools/extended_review.py VZ replay --cache retro/.cache
```

The first command reads the constants in each staged model. It rebuilds the annual series, quarterly signals, outlook, segments, ownership and cash on its own, and tests the disclosure dates, wireless scope, dividend timing, the FY2010 exclusion and the P/E basis. The second needs the same Yahoo cache. It rebuilt all 989 models byte for byte with later facts and prices removed. Changing one active input changed the output in all 77 quarterly, 48 annual and 77 dividend controls.

[sensitivity.py](sensitivity.py) holds one-change tests: a five-year P/E window, reported EPS for the history while keeping numeric outlooks, no numeric outlooks, vendor-adjusted chart prices, the later EPS definition without acquisition amortization, and the two weekly comparisons above. Each test recomputes the P/E percentiles and calendar lows and keeps the day's price fixed.

## Judgement calls that could carry hindsight

These choices were made by people (or by Codex) who knew later history. None was changed in the Claude review, except where the next section says so. Counts are dates out of 989 and were measured without outcomes. “States” are CHEAP/FAIR/RICH changes and “tiers” are legacy Ratio B changes.

1. **BEAR steps that join two EPS bases.** BEAR repeats the worst annual EPS step in the history. On 682 dates that step joins two different measures:
   * FY2004 to FY2005 (−17.5%) on 368 dates, 2008-01-04 to 2015-01-16. FY2005 excludes directories, Verizon Dominicana and PRT; FY2004 does not.
   * FY2009 to FY2010 (−13.3%) on 210 dates, 2015-01-23 to 2020-01-24, except January 2017 to January 2018. FY2010's $2.08 removes businesses divested in 2010; FY2009's $2.40 does not.
   * FY2015 to FY2016 (−19.5%) on 52 dates, 2017-01-25 to 2018-01-19. FY2016 is reported; FY2015 is before special items.
   * FY2021 to FY2022 (−6.1%) on 52 dates, 2023-01-25 to 2024-01-19. FY2022 is reported; FY2021 is before special items.

   The report names the change of basis each time, as the PEP and MSFT series do. Dropping these steps would change BEAR on those 682 dates, 26 states and 133 tiers (measured in the audit before this review). The FY2010 step alone accounts for 21 states and 69 tiers; the FY2005 step for 3 states and 22 tiers. The steps stay because the company's figures are used as published. Claude UNP did the opposite for trucking: it refused company figures on a different perimeter. The same-basis steps are FY2016 to FY2017 (−3.4%, 156 dates) and FY2022 to FY2023 (−45.7%, 151 dates, which includes the FY2023 goodwill impairment). **Owner decision 6 (2026-12-22): kept as published**, as the earlier seam rulings (XOM, LOW, AVGO, DTEGY) keep company figures.
2. **Outlook basis from 2022.** The history drops adjusted EPS from FY2022 because it removes amortization, as the PEP 2008 core rule and the AVGO rule require. But the outlook, which also excludes amortization, still sets the anchor. So the anchor and the P/E history sit on different bases from 2022-01-26. Under PEP and AVGO such an outlook would give no guide value. Claude LOW (FY2026) instead uses adjusted figures on both sides and says so. The comparable-EPS test changes 87 states and 82 tiers. Excluding amortization from the history changes 48 states and 151 tiers. **Owner decision 6 (2026-12-22): reported on both sides**, as PEP and AVGO; implemented, see [the decision 6 section](#decision-6-one-eps-basis-from-2022-2026-12-22).
3. **Operating margin signal on reported income.** From Q1 FY2010, apart from Q4 FY2013, the margin signal uses reported operating income, because Verizon published no consolidated adjusted figure. This follows the ACN and XOM fallback. Pension remeasurement and severance swing it by more than 1,000 bp on 138 dates (113 after a Q4 print, 25 after a Q2 print). Scoring those dates at BASE would change 13 states (8 in 2015, 1 in 2019, 1 in 2024 and 3 in 2025). The bands were calibrated mostly on adjusted figures.
4. **Rule T bands set by merger years.** The FY2006 MCI merger sets the revenue XBULL (27%), the share dilution bands (4% and 8%) and the D&A XBULL (−310 bp). FY2000 (Bell Atlantic and GTE) sets the D&A BASE. FY1999 against FY1998 reported margin sets the margin XBULL (+680 bp). Revenue growth never reaches XBULL in the series. Calibration years are taken as published, as in XOM. Excluding merger years would be a method change. **Owner decision 5 (2026-12-22): kept as is.**
5. **Pension remeasurement in adjusted EPS, FY2010–21.** The company's adjusted figures remove the yearly mark-to-market of pensions and benefits, a recurring item. That is close to PEP's commodity mark-to-market, which the PEP 2008 core rule refuses. Using reported EPS instead changes 404 states and 427 tiers (367 and 370 after decision 6).
6. **FY1997 at GAAP $1.89.** It is used on 4 dates in January 2008. It was not tested for distortion because no list of special items was found.
7. **Text added after scoring.** Commits f6bf70c1b7 and 130ed64f53 came after the scoring commit ff505b1f. They added the comparable-EPS and revenue-floor lines (on 307 reports), the wireless line, the churn franchise text, the P/E basis label and the revenue label. These do not change scores, but their choice could reflect outcomes. The staged reports keep them. Owner decision 7 (2026-12-22) leaves the wireless line and the "Additional sensitivity" block out of training exports (marked in the engine; `retro/tools/export_training.py`). The churn franchise text and the two labels were reworded in place and stay.
8. **Dividend timing.** A declaration with no time of day enters the next session (the MRSH rule). Only the two 8-Ks named above give a time before the close. The other declarations were checked against the 8-Ks filed on the same day; none carried the dividend before the close.

## Changes in the Claude review (2026-12-21)

All changes were decided from r2, the filings and earlier Claude series, without looking at outcomes, returns, SERIES.md or FINDINGS.md. In the first audit pass the reviewer saw about 24 SERIES.md rows for 2008 once, before being told the file was off limits. Nothing in these changes used them. Class and tier counts across the 989 dates are unchanged: RICH 405, FAIR 61, CHEAP 523; AVOID 347, WATCHLIST 155, ACCUMULATE 61, BUY 426.

* **FY2010 excluded on 2011-01-26 (distorted latest year).** This follows the AAPL FY2002 test and the NKE FY2018 rule for a latest year. The special items Verizon listed for the four quarters of 2010 total $1.31 a share: $0.39, $0.99 and $0.32 in the recast 8-K of January 21, 2011, and net gains of $0.39 in the Q4 release of January 25. That is more than reported EPS of $0.90, and no full-year figure before items was public until January 28. FY2010 leaves the EPS history and its days leave the P/E window. FY2009's $2.40 becomes the anchor. On that date Ratio B goes from inf to 10.72, the floor from $12.60 to $31.20, the adjusted gap from −1.82 to −1.34 and the conservative return from −51.9% to +9.9%. The call stays AVOID and RICH. No other date changes.
* **Dividend timing.** 75 of 77 declarations now enter the next trading session instead of the declaration day. Two stay on the day, backed by the 8-Ks named above. One metric changes: on 2025-09-05 the $0.69 declaration of that day now enters on 2025-09-08, and the conservative return moves from 35.6% to 35.3%. No class or tier changes.
* **Report text.** Internal source labels were replaced by the filing name and date. Instructions written for the builder were reworded as statements. The fixed “growth comparison unavailable” line for corporate and eliminations now shows the figures. The repeated theme list was removed. The key trigger, catalysts and balance line now carry the quarter, figures and EPS basis for each date. The outlook line says what the outlook measures. The display check states its margin and, when it is far from the anchor, explains why. The streaming opportunity and risk pair was added while streaming is on watch; it nets to zero on every date. None of these changes moves a score.
* **Validation after the changes.** Point-in-time lint: 0 errors and 0 warnings on 989 dates. `check_vz.py` passes on 989 dates. Replay: byte-identical with later facts removed; 77, 48 and 77 controls respond. Later-token scan: 0 hits in 1,102,631 pairs across 672 dated facts. The sensitivity counts are unchanged except two: Flat shares now changes prices on 950 dates (949 before) and the five-year P/E changes the floor on 567 dates (566 before), both from the 2011-01-26 change.

## Decision 6: one EPS basis from 2022 (2026-12-22)

The owner ruled on judgement calls 1 and 2 and on T's spin-off perimeter. No outcome, return, SERIES.md or FINDINGS.md was consulted; the owner chose from the class and tier counts above.

* **Anchor from 2022-01-26 (call 2): reported on both sides.** Verizon's adjusted EPS excludes acquisition amortization from FY2022, and the history keeps reported EPS from FY2022 for that reason. The PEP 2008 core rule and the AVGO rule now apply to the outlook too: an EPS outlook that excludes the amortization gives no EPS value, so the anchor is the last full year in the history (FY2021's $5.39 before special items through January 2023, then reported FY2022 $5.06, FY2023 $2.75, FY2024 and FY2025). The revenue outlook still sets BASE. The builder change is `usable_eps_guide` in `build_vz.py`; VZ stays on method r2, because this is how r2 applies the PEP and AVGO rules.
* **Effect.** 255 dates change, from 2022-01-26 to 2026-12-11. 87 price states move (CHEAP to RICH 83, FAIR to RICH 4) and 82 tiers (WATCHLIST to AVOID 81, ACCUMULATE to WATCHLIST 1), exactly the review's measurement. The supplementary check now shows the outlook as the alternative (“Amortization-excluding guidance” in the sensitivity table).
* **Sensitivity after the decision.** Adjusted figures on both sides (“Exclude amortization”, the LOW approach) would move 129 states and 151 tiers; dropping all guidance 10 and 2; the five-year P/E 184 and 176 (measured with the spin-off rule below) ([table](../../extended_checks.md#how-sensitive-are-the-calls), VZ rows).
* **BEAR steps across a change of basis (call 1): kept as published.** No change.
* **Regeneration.** All 989 models were rebuilt; the 734 analysis files whose only change was the build date were restored. The 255 changed outcome files were re-scored unread, and the index, SERIES.md, the FINDINGS tables and DIAGNOSTICS.md were regenerated unread. `check_vz.py` now expects the new anchor and the swapped check; it passes on 989 dates.
* **Spin-off perimeter: applied the same day.** The owner adopted one perimeter for each P/E reading for T (r2, "A distribution of a business"): a pre-distribution day whose EPS already excludes the distributed business uses the distribution-adjusted price. After seeing VZ's measured counts, the owner applied it to VZ too:
  * **Facts.** Each distribution record in `VZ.json` now carries `recasts`, the dated filings that restate earlier years without the business. Idearc: the [Q4 FY2006 release](https://www.sec.gov/Archives/edgar/data/732712/000119312507014634/0001193125-07-014634.txt) (2007-01-29) says “Verizon’s adjusted earnings from continuing operations (non-GAAP) exclude income from directories publishing”, with $2.06 for FY2006 and $2.07 for FY2005 in its diluted adjusted table. Frontier: the [January 27, 2011 8-K](https://www.sec.gov/Archives/edgar/data/732712/000119312511015961/0001193125-11-015961.txt) (usable 2011-01-28) gives 2010 EPS of $2.08 “removing impacts from businesses since divested”, naming “the spinoff to Frontier of local exchange and related landline assets in 14 states”. FairPoint has none: Verizon never recast earlier years for it. The five quotes were checked word for word against the hash-verified filings; `evidence.py` and `gen_vz.py` emit the same records, but the generator was not re-run (it needs the full EDGAR download).
  * **Builder.** `perimeter()` in `build_vz.py` returns the days before a distribution whose year (the anchor's year for days after the history) is in a recast public on the valuation date. Only the P/E window divides those days' prices by Yahoo's factor; volatility, beta and the trading range keep VZ's existing prices. The report's revenue note names the recast years and cites the filings.
  * **Effect.** 652 models change, from 2008-01-04 (the Idearc recast precedes the series) to 2020-06-26 (when FY2010's days leave the ten-year window). 16 price states move (CHEAP to FAIR 10, FAIR to RICH 5, CHEAP to RICH 1) and 13 tiers (BUY to ACCUMULATE 5, WATCHLIST to AVOID 5, ACCUMULATE to WATCHLIST 3), the counts measured before the decision. Measured separately, Idearc alone moves 12 states and Frontier alone 5; counting FY2008 for FairPoint changes nothing.
  * **What remains a judgement.** The recast test reads the issuer's own words on its adjusted figures; FY2004 and earlier keep the price as traded because their adjusted figures, published before the spin-off, include directories. The adjustment is Yahoo's factor, not a value derived from the distributed shares' first trades.
  * **Regeneration.** The 644 changed outcome files were re-scored unread, and the index, SERIES.md, the FINDINGS tables and DIAGNOSTICS.md were regenerated unread. `check_vz.py` pins the new note on 2008-01-04 and 2011-03-04 and the moved 2015-02-06 sales-floor example (both cases now RICH); it passes on 989 dates.
