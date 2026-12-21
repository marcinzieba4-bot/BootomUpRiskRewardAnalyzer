# Electronic Arts source ledger

Use the repository root as the working directory. Keep downloaded filings in a scratch directory. The generator needs a complete SPY daily price cache for the SEC acceptance calendar. The builder also uses the S&P 500 cache and the EA history from `retro/ea_prices.py`. No XBRL time series or contemporary issuer profile is needed.

## Reproduction

```bash
D=/path/to/ea-scratch
python3 retro/tools/edgar.py --sleep 1 index 712515 "$D"
python3 retro/tools/edgar.py --sleep 1 fetch 712515 "$D" --from 2001-01-01 --to 2026-08-04 --forms 10-K
python3 retro/tools/edgar.py --sleep 1 fetch 712515 "$D" --from 2007-02-01 --to 2026-08-04 --forms 8-K 8-K/A
python3 retro/tools/edgar.py --sleep 1 fetch 712515 "$D" --from 2007-07-01 --to 2026-08-04 --forms 10-Q 10-Q/A 10-K/A
python3 retro/generators/ea/gen_ea.py "$D" "$D/EA.json"
cmp "$D/EA.json" retro/facts/EA.json
python3 -I retro/tools/verbatim.py "$D/checklist.json"
python3 retro/tools/forward_refs.py EA
python3 retro/tools/leak_scan.py EA
```

The optional second generator argument sets the destination. Without it, the generator writes `retro/facts/EA.json`. This batch read full submissions for the annual reports, earnings and event filings, and the final quarter. Other quarterly filings used EDGAR's primary HTML document with the same conversion and filename. Electronic Arts is SEC CIK 712515. The generator reads the original fixed-width 2001 and 2002 statements directly and uses the repository's `html2rows.py` output for the later tables.

The 173 cited filings supply 2,637 distinct checked fragments within their respective documents. Each source carries the acceptance timestamp in New York time and a separate eligibility date. At or after 16:00 ET, the next trading session is the first eligible day. Sources, raw rows, anchors, forecasts and revisions are separate in the ledger. The generator writes a verification checklist to the scratch directory and produces `review.json` there to screen additional filings for guidance changes. Use the original accession folders for review, particularly when extending the series.

## Coverage and controls

- The generator matches 78 earnings exhibits from Q3 FY2007 through Q4 FY2026 and the Form 10-Q for Q1 FY2027. Three initial prints supply prior periods. All 57 Form 10-Qs from Q1 FY2008 through Q3 FY2026 agree with their respective releases on both quarters and the year-to-date fields read. Q1 FY2027 came directly from the 10-Q accepted August 3, 2026 after the close. A combined loss row reports basic and diluted shares together. The Q2 FY2013 and Q2 FY2014 release tables spell the share-count label “Diulted”.
- Each Q4 release supplies the full fiscal year and its comparison. Each 10-K replaces the years it reports. Item 6 provides five-year coverage through FY2020, then the financial statements provide three years. All other years retain their latest published amounts. Financial data were unchanged in the 2010 10-Q/A and 2014 10-K/A. The 2013 8-K/A corrected the iOS publisher rank, the 2016 8-K/A corrected the bylaws, and the July 2026 10-K/A supplied Part III information.
- Of 250 current reports and amendments from July 2007 through August 4, 2026, 81 had Item 2.02 on the original 8-K. The 169 additional filings are screened separately. Dated updates include the December 2008 warning, January 2010 guidance cut, July 2011 PopCap revision, March 2013 warning, August 2018 bookings revision and January 2025 preliminary figures. The February 2010 and November 2010 outlooks also identify quarters beyond the immediately following one. A preliminary estimate of a quarter already ended does not displace a completed print. The September 2021 release reaffirmed bookings. The December 2025 merger proxy supplement concerns transaction forecasts and supplies no replacement for withdrawn operating guidance.
- GAAP net revenue drives the growth and valuation rules. A next-quarter level compares to the year-ago quarter's release. A fiscal-year level compares to the last annual actual. Both forecast endpoints are converted to year-on-year percentages with one decimal place before taking the midpoint. For 839 dates the next quarter applies, for 91 the annual range applies, and for 41 the last reported growth rate applies. Net bookings appear as context from the October 2017 release. Their treatment of deferrals and platform fees changes across reports. Comparisons always use the current release's own columns.
- Current-year GAAP EPS guidance supplies 690 positive midpoints. A zero or negative midpoint has no P/E. On the other 281 dates the latest usable annual EPS stands, including 240 dates with the FY2007 figure. Stock compensation, amortization and changes in deferred revenue are recurring. The company's broader non-GAAP EPS is therefore unsuitable for a one-off adjustment.
- From the August 2016 release, annual GAAP revenue less cost of revenue and operating expense, each at the midpoint, gives implied operating income. Divide by the revenue midpoint for the margin. The issuer's explicit GAAP operating margin range takes precedence from July 2024. The margin step is measured from the prior year's reported operating margin. A total of 417 models use a derived margin and 65 use the issuer's explicit range. The rest use no forward step and score reported quarterly margin change. The October 2025 guidance withdrawal cancels outstanding ranges.
- The revenue bridge uses the latest quarter's published GAAP mix. The lines are North America, Europe and Asia through Q4 FY2012, product and service through Q3 FY2018, digital and packaged goods through Q4 FY2020, then full game and live services. Each quarter's components add to consolidated revenue for both years. The mix is a display allocation and inherits seasonal variation.

## Reading the weekly checks

The dollar bridge reconciles the year-on-year change using both columns of the current disclosure. The featured line progresses from North America to service and other, digital, then live services and other as the issuer changes its breakdown. Divide its dollar change by prior-year consolidated quarterly sales for its contribution in percentage points. The report also gives its share of each quarter's sales. R&D divided by quarterly gross profit measures the burden of development spending before other overhead. These comparisons leave the fixed franchise score intact.

The operating check compares net bookings growth with GAAP revenue growth when both booking amounts appear in the same print. Gaps use unrounded growth rates. The `Bookings growth signal` sensitivity changes just the 20% dashboard observation, retaining the original revenue thresholds, expense gaps, sales outlook and valuation inputs. Before paired bookings are available the helper leaves the observation unchanged and the weekly report omits the comparison. The sales thresholds have no independent calibration on bookings.

The P/E count distinguishes days using the current estimate or its carried substitute from days using historical annual results. Both the multiple label and the earnings power floor identify the actual denominator. A long reporting span can conceal a short usable history.

Between April 8 and July 29, 2022, the calendar scan flags the first value in `PE_SAMPLE` on 17 dates. Those integers range from 2,023 to 2,099 and count eligible trading days. All are reproduced with prices cut off at the respective decision dates. The scan remains enabled.

When BASE falls below BEAR, the weekly check substitutes BASE in the downside numerator and keeps the original BULL upside. A nonpositive upside still gives an infinite ratio. The report and summary label this separate tier alongside the archived r2 call. Trading levels are omitted during this inversion, when the latest fiscal year is ineligible for historical EPS or while a sale is pending. These display changes leave the scored scenarios, price state and legacy tier unchanged.

## Valuation history and risk

FY2001 was a loss in the FY2005 selected data. History starts with FY2002. The fiscal year ended on the final Saturday in March through FY2005 and the Saturday nearest March 31 thereafter. The fiscal labels on the income statements conventionally say March 31. P/E follows the actual Saturday boundary and the current estimate remains in force between year-end and the new Q4 print. The 2003 two-for-one split is already reflected in the per-share history and prices.

| Fiscal year | Normalization |
|---|---|
| 2008–2011 | GAAP losses. Keep sales and diluted share counts. Omit these years from EPS and their trading days from P/E. |
| 2012 | The Q3 10-Q had already identified a $58M acquisition-related valuation allowance release. This exceeds half the $76M full-year profit. Exclude. |
| 2013 | The $64M acquisition contingency credit and $39M strategic investment gain exceed half the $98M profit. Exclude. |
| 2014 | The $48M college football settlement exceeds the $8M profit. Exclude. |
| 2016 and 2018 | The $453M deferred-tax benefit and $235M tax-law charge respectively fall below the applicable distortion tests. Retain GAAP. |
| 2020 | Guidance includes the tax benefit. A per-share effect alone does not supply an alternative EPS. The $1.705B tax benefit already recognized in the interim report exceeded half the $3.039B full-year profit. Exclude until the 10-K explicitly supplies $4.33 excluding the one-time benefit, versus GAAP $10.30. Retain this company figure in later histories. |

The initial Rule T uses FY1998–FY2007, each annual pair from the latest 10-K already available that gives both years. Percentages and points round to integers and margin changes to ten basis points. The worse direction for cost growth less revenue is up. Development expense can also indicate future growth, so interpreting a high gap as adverse is a judgment. Both cost measures overlap with operating margin.

| Signal | BEAR | BASE | BULL | XBULL |
|---|---:|---:|---:|---:|
| Net revenue growth, % | -31 | -7 | 18 | 44 |
| Gross margin change, bp | -930 | -410 | 120 | 590 |
| Development growth less revenue growth, pp | 97 | 54 | 11 | -39 |
| Marketing growth less revenue growth, pp | 32 | 16 | -1 | -9 |
| Operating margin change, bp | -2590 | -1310 | -40 | 1050 |

The annual reports explicitly describe the seasonal and cyclical nature of the business. CYCLICAL risk 2 applies for 926 weeks. The filings discuss their own development tools. There is no dated evidence of a registered substitution risk to the core games. SPECIAL risk 3 applies for 45 weeks from the first close selected after the September 29, 2025 cash agreement. The spread to the $210 cash offer is separate from the unchanged standalone house scenarios. The latter cannot estimate merger completion probability or the return to a particular closing date.

[The completion 8-K](https://www.sec.gov/Archives/edgar/data/712515/000114036126031157/ef20079099_8k.htm) states that trading was halted after the August 4, 2026 close. It establishes the calendar endpoint only. The last model knows only the July 30 clearance announcement, the August 3 quarterly report and earlier filings. It does not assert completion. There is no synthetic $210 closing quotation. The archived and current price sources overlap on 342 sessions in `retro/ea_prices.py`. Declared dividends come directly from the filings and are independent of any ex-date cash series.

The sensitivity helper supplies five-year P/E, all positive GAAP EPS, last usable EPS in place of guidance, reported revenue growth in place of guidance, no margin guide and the bookings comparison above. The last three alter the operating assumptions separately and preserve the original EPS anchor. Run `retro/tools/extended_review.py EA replay` for the dated truncation and controls, and its `sensitivity` mode for these comparisons.
