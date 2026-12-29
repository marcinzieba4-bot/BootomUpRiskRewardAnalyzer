# AT&T retrospective

The [builder](../../build_t.py) and [r2 engine](../../templates/t_engine.py.tmpl) use the committed [T ledger](../../facts/T.json) and daily T and S&P 500 series. No return labels enter generation. The five periods cover 991 weeks from January 4, 2008 through December 24, 2026. A trading week with an earnings release takes the first session after the release becomes usable if one remains that week.

## Reproduction

From the repository root with the original Yahoo caches in place, run these commands to rebuild the models. Use the same five boundaries to preserve short weeks at period ends.

```sh
python3 retro/build_t.py --weekly 2008-01-01 2009-12-31
python3 retro/build_t.py --weekly 2010-01-04 2013-12-31
python3 retro/build_t.py --weekly 2014-01-06 2017-12-29
python3 retro/build_t.py --weekly 2018-01-01 2021-12-31
python3 retro/build_t.py --weekly 2022-01-03 2026-12-24
```

The next commands reproduce the source extraction separately. Use an empty working directory outside the repository. The submissions and converted filings need several GB. The download resumes from existing files. Investor relations and action tables can change format over time.

```sh
scratch=$(mktemp -d)
python3 -I retro/tools/edgar.py --sleep 0.85 index 732717 "$scratch"
python3 -I retro/generators/t/download.py "$scratch"
python3 -I retro/generators/t/gen_t.py "$scratch"
python3 -I retro/tools/verbatim.py "$scratch/checklist.json"
python3 retro/tools/forward_refs.py T
```

[gen_t_2026div.py](gen_t_2026div.py) then appends the dividend declared on 2026-12-14 from AT&T's release on PR Newswire. Its docstring lists the inputs.

The SEC search includes 10-Ks from 2001, 8-Ks, 10-Qs and amendments from 2007, through December 11, 2026. The generator selects the issuer’s financial tables, release text, reconciliations, outlooks and transaction exhibits. Each filing carries the exact EDGAR document URL, acceptance time and first usable day. Filings accepted from 16:00 Eastern move to the next trading session. The source checks matched 1,295 passages and rows, including cash tables. The ledger cites 164 SEC documents in 117 submissions. The self-text check used those SEC documents in date batches. The forward-reference scan covered 504 dated facts.

## Statement basis and decisions

- **History.** FY2006 supplies the starting vintage. The 19 Q4 releases through FY2025 extend the series on publication. Twenty annual filings and four intervening recasts make 43 vintages. Each annual table updates only the fields and years it carries. The 78 quarterly comparisons run from Q2 FY2007 through Q3 FY2026. Q2 supplies the first sequential comparison. Matched quarterly data come from one release, with dated revisions where disclosed. Figures are USD millions except per-share amounts and percentages. Diluted shares are in millions and wireless customers in thousands.
- **Earnings.** Use company-adjusted figures for identified special items when that is all the reconciliation removes. The January 2011 pension recast turns FY2008 into a loss and cuts the earnings and P/E history to FY2009. The next release supplies $2.07 for FY2009 and $2.29 for FY2010 excluding significant items. FY2011 starts at $2.20 and later enters at $2.13 excluding the advertising disposition. FY2012–14 use $2.31, $2.50 and $2.51. The August 2015 installation-cost revision changes FY2014 reported EPS to $1.24. Retain the prior special-item measure because the new adjusted comparative also removes intangible amortization.
- **Recurring exclusions.** Adjustments from FY2015 include recurring intangible amortization, including the DIRECTV venture share in later years, or equity income. Use reported diluted EPS for those years, from continuing operations when supplied. Apply the r2 benefit test to FY2017, when the $3.16 tax benefit exceeded half of $4.76 reported EPS. That year and FY2020 and FY2022 losses leave gaps in EPS and P/E. Each gap excludes that year’s trading days. Carry the last usable year as the current earnings anchor. The FY2025 sale gain stays in reported EPS because the adjusted number also excludes venture earnings and the gain falls below the distortion threshold.
- **Operating margins.** The margin signal and annual operating cross-check use comparable special-item adjustments when available from FY2010 through the first half of FY2015. The August 2015 recast supersedes the older quarterly margins. Reported costs supply the expense gap throughout. The two signals overlap and can differ when a margin strips special items. The operating cross-check excludes financing, equity income and other nonoperating items. Omit it for nonpositive operating margins or tax rates outside 0–100%.
- **Growth.** The 38 outlook entries include qualifying guidance, qualitative statements, adjusted targets and withdrawals. A numeric consolidated revenue outlook supplies the forward growth rate. Use explicit lower bounds at the stated bound. FY2013 uses 2% on the $126.412B base excluding Advertising Solutions. FY2014 moves from 2–3% to at least 4%, then around 5% and finally 3–4%. FY2020 uses 1–2% until the April 22 withdrawal. FY2021 moves from around 1% to 2–3% excluding the DIRECTV deal. Apply the separate $9B reduction to the revenue bridge only. Adjusted margin and EPS targets are on a different basis from reported earnings and remain context. No inferred percentage replaces an outlook phrased only in words. Other dates use the latest quarterly revenue change.
- **Comparability.** Acquisitions make the initial reported changes unusually large. Q3 and Q4 FY2007 show +92.7% and +91.0% versus +3.2% and +2.9% with BellSouth and Cingular in both periods. The main rule uses reported growth and shows both comparisons. The bridge splits the current revenue estimate using the latest quarter’s domestic wireless service and the consolidated residual, including eliminations. These components span changing segment structures.
- **Thresholds.** Rule T uses the most recent pre-start annual table reporting both sides of each change. Revenue, subscriber volume, operating expense growth less revenue growth and operating margin have ten comparisons for FY1997–2006. Cingular service revenue has five for FY2002–06. Each threshold set uses the adverse extrapolation, worst, median and best changes, rounded to one point or ten basis points. The expense gap is lower-is-better. Combinations and changes in consolidation widen the ranges. Subscriber counts exclude connected devices from Q1 FY2024, then use retail wireless from Q1 FY2026. Each comparison uses the matching year-ago definition.
- **Durability.** Annual disclosures identify wireline substitution, video competition and legacy service declines. The recurring network franchise supports DURABLE, risk 2. Streaming enters the watch list once the theme is live on August 4, 2015, following the DIRECTV acquisition. Time Warner adds content exposure in 2018. The 2021 venture retains 70% common ownership in DIRECTV. After the separation, that stake remains on watch until AT&T reports selling the remainder in its July 23, 2025 release. The sale closed July 2, so the filing rule carries the watch for three extra weekly dates. There is no separate AT&T market-pricing inference. The fixed theme signal remains neutral.

## Cash and WarnerMedia

The [issuer table](https://investors.att.com/stock-information/historical-stock-information/historical-common-dividends/ATT-Inc) verifies all 76 quarterly cash amounts for 2008–26. The first five records track the annual rate changes. The December 11, 2007 announcement is confirmed in the subsequent earnings bulletin. The 2008 action uses a conservative December 14 public-by date. Dated contemporary reports document the 2009–11 increases. The [declaration history](https://www.dividendmax.com/united-states/nyse/telecomms/atandt-inc/dividends) supplies the regular announcements from March 2012. Use the cash column and the dated AT&T announcement for the October 2016 increase. Only the declaration and rate enter valuation, effective the next session. The March 25, 2022 release reduces the quarterly rate from $0.52 to $0.2775, eligible March 28.

The [April 8 joint announcement](https://www.sec.gov/Archives/edgar/data/732717/000119312522101751/d315217dex991.htm) establishes closing, 0.241917 WBD per T and first trading on April 11. The linked SEC copy arrived after the April 11 close. The original release supports the April 11 effective date. April 14 is the first affected weekly model.

Yahoo applies a 1324:1000 distribution adjustment on April 11. This does not multiply the issuer’s diluted shares or restate its EPS. Earlier snapshots undo the future adjustment on the full as-of price series. Later snapshots reverse that factor on pre-distribution observations for P/E only. The volatility, beta and trading range series stay on a consistent distribution-adjusted basis across the event. The change in business mix still limits historical comparisons.

The first post-distribution week uses the last available consolidated earnings. The April 18 supplemental comparison puts FY2021 continuing EPS at $3.05 before the assumed share-settlement change. The Q4 FY2022 comparative later supplies $3.02. On April 21, the Q1 release reports $38.105B revenue and the supplemental continuing table gives $29.713B against $35.878B. Use the latter pair and the corresponding operating results. The release’s Q1 EPS still includes WarnerMedia. Avoid synthesizing EPS from the separate standalone pro forma.

## Independent tests

[The sensitivity helper](sensitivity.py) matches the staged P/E calculation before each intervention. It tests a five-year P/E window, positive GAAP EPS including the FY2017 gain, company-adjusted EPS even when recurring items are removed, Yahoo historical multiples without reversing the distribution after separation, quarterly growth without full-year guidance, and the two combined-company growth rates for FY2007. The last two change only the forward growth input. The original signal readings remain in place. The adjusted history does not bring back obsolete pre-separation earnings for FY2020–21 after the continuing recast. The shared harness separately tests shares, dividends and signal extremes.

## Reading the operating and downside checks

The two dollar reconciliations use the current quarter and the prior-year comparison from the same release, incorporating only revisions available by the weekly date. In the first, the residual equals the change in consolidated sales less the change in U.S. wireless service revenue. It includes equipment, businesses entering or leaving consolidation, other revenue and eliminations. The two FY2007 prints use the company's combined growth comparison separately because the historical group did not consolidate Cingular. In the second, the nonoperating change equals the change in pretax income less the change in operating income, both on the reported basis even when the margin signal uses adjusted figures. Financing is only one part of that residual.

The structural section now identifies the share of sales from service and the annual dividend rate divided by the carried annual EPS. These describe the business at entry. The franchise and balance sheet scores remain fixed under r2. A payout calculated on a stale earnings year can diverge from current cash coverage. Both the multiple label and the summary name the actual year and basis of the earnings used.

The additional sensitivity `Skip one-sided revenue floors` changes the forward growth rate alone. Where a guide states only a lower bound, it uses the most recent numeric point or range in the same fiscal year that predates the lower bound and survives withdrawals. With no such range it uses the latest quarterly revenue growth. This leaves FY2013 on quarterly growth and April–May 2014 on the earlier 2–3% range. The original model keeps the disclosed bound as a point assumption.

When BASE is cheaper than BEAR, the weekly report shows a second downside-to-upside ratio. It keeps BULL fixed and uses the lower price for downside, applying the same ratio rounding and tier thresholds. The main tier, price state, forecast prices and outcome labels still use the published r2 rules.
