# AT&T retrospective

The [builder](../../build_t.py) and the [r2 engine](../../templates/t_engine.py.tmpl) read the committed
[T ledger](../../facts/T.json) and daily T and S&P 500 prices. No return label enters generation. There are 989 weekly
models from January 4, 2008 to December 11, 2026. In a week with an earnings release, the model date is the first session
after the release becomes usable, if one remains that week.

## Reproduction

From the repository root, with the original Yahoo caches in place, these commands rebuild the models. Keep the five
boundaries: they preserve the short weeks at period ends.

```sh
python3 retro/build_t.py --weekly 2008-01-01 2009-12-31
python3 retro/build_t.py --weekly 2010-01-04 2013-12-31
python3 retro/build_t.py --weekly 2014-01-06 2017-12-29
python3 retro/build_t.py --weekly 2018-01-01 2021-12-31
python3 retro/build_t.py --weekly 2022-01-03 2026-12-11
```

The next commands repeat the source extraction. Run them in an empty directory outside the repository. The downloads need
several GB and resume from existing files. Investor-relations pages can change format.

```sh
scratch=$(mktemp -d)
python3 -I retro/tools/edgar.py --sleep 0.85 index 732717 "$scratch"
python3 -I retro/generators/t/download.py "$scratch"
python3 -I retro/generators/t/gen_t.py "$scratch"
python3 -I retro/tools/verbatim.py "$scratch/checklist.json"
python3 retro/tools/forward_refs.py T
```

The SEC search covers 10-Ks from 2001 and 8-Ks, 10-Qs and amendments from 2007 to December 11, 2026. Each filing carries its
EDGAR document URL, acceptance time and first usable day. A filing accepted at or after 16:00 Eastern is usable the next
trading session. The source checks matched 1,295 passages and table rows. The ledger cites 164 SEC documents in 117
submissions. The forward-reference scan covered 504 dated facts.

## Decisions, one per topic

Each item says what the model does and since when. Dates are publication dates.

- **Annual history.** FY2006 is the first vintage (10-K, 2007-02-27). Each Q4 release, 10-K and recast adds a vintage:
  43 in all. Each table updates only the years and fields it reports.
- **Quarterly prints.** 78 releases, Q2 FY2007 to Q3 FY2026. The signals compare the two columns of one release. Later
  restatements apply from their own publication date.
- **EPS, FY2009-FY2014.** AT&T's adjusted EPS removes one-off items only, so it is used (the ACN rule): FY2009 $2.07,
  FY2010 $2.29 (2011-01-27); FY2011 $2.20, then $2.13 without Advertising Solutions (2013-01-25); FY2012 $2.31; FY2013
  $2.50; FY2014 $2.51. The FY2015 release restates FY2014 adjusted EPS to $2.56, but that figure also removes $0.02 of
  amortization, so $2.51 stays (the AVGO rule; deriving a one-offs-only figure is not allowed, the NKE 2008 rule).
- **FY2008.** The pension recast published 2011-01-13 turns FY2008 into a loss of $(0.44), and AT&T published no adjusted
  FY2008 figure. FY2008 leaves the history as a gap: its own trading days leave the P/E window ("10-yr ex-FY08") and
  earlier years stay as published (owner decision 4, 2026-12-22; see judgement call 1). FY2006 and FY2007 take the FY2010
  10-K's recast $3.22 and $2.76 from 2011-03-01; FY2001-FY2005 keep the old basis.
- **EPS from FY2015.** AT&T's adjusted EPS now removes recurring intangible amortization (later the DIRECTV share of it, and
  in FY2025 DIRECTV equity income). It stays out (the AVGO rule), so reported diluted EPS is used, from continuing operations
  when supplied. FY2017 fails the r2 benefit test: its $3.16 tax-reform benefit exceeds half of its $4.76 EPS. FY2020 and
  FY2022 are losses. These three years leave gaps; their own trading days leave the P/E window. The last year in the
  history anchors EPS. The FY2025 gain on the DIRECTV sale ($0.80 of $3.04) stays: it is below the distortion threshold.
  See judgement call 2.
- **Revenue growth for BASE.** A numeric consolidated revenue outlook sets BASE growth: FY2014 "2 to 3 percent"
  (2014-01-29), "5 percent range" (2014-06-03 and 2014-07-24), "3 to 4 percent" (2014-10-23); FY2020 "1% to 2%" until the
  withdrawal on 2020-04-22; FY2021 "1%" (2021-01-27), then "2% to 3%" excluding the DIRECTV deal (2021-07-22), whose
  separate $9 billion revenue reduction enters the revenue split only. A lower bound alone ("exceeding 2 percent",
  2013-01-25; "4 percent or greater", 2014-04-23) gives no revenue figure: BASE takes the latest quarter's revenue growth
  (the UNP and LOW rule; changed in the Claude review, below). Outlooks in words, adjusted-EPS targets and margin targets
  are shown in the report but are not inputs. All other dates use the latest quarter's revenue growth.
- **Mergers in growth.** BellSouth and Cingular make Q3 and Q4 FY2007 revenue growth +92.7% and +91.0%; AT&T's combined
  basis gives +3.2% and +2.9%. The model uses reported growth, as r2 does for acquisitions, and the report shows both.
  See judgement call 4.
- **Revenue split.** The fact sheet has U.S. wireless service and total revenue only, not AT&T's reported segments. The
  report therefore splits the current-year revenue estimate into two lines, U.S. wireless service and all other revenue
  (including eliminations), in the latest quarter's proportions, and labels the table that way.
- **Operating margin signal.** It uses AT&T's adjusted operating margin where the release gives one (FY2010 to the first
  half of FY2015); the August 2015 recast supersedes those older margins. Expense growth is always as reported. The expense
  gap and the margin change both measure costs and carry 15% each; the report says so with the date's two values.
- **EPS check (display only).** Current-year revenue x pre-tax margin x (1 - tax rate) / diluted shares, using the margin
  and tax rate of the year that anchors EPS. For a company-adjusted anchor the margin is AT&T's adjusted operating margin
  plus reported net nonoperating items. The check is omitted when that year's tax rate is outside 0-100% (FY2010, -6.4%).
- **Rule T.** Thresholds come from the FY2006 10-K's FY1997-2006 annual changes (service revenue: FY2002-06): the adverse
  extrapolation, worst, median and best change, rounded to 1 point or 10 bp. The expense gap is lower-is-better.
  Subscribers exclude connected devices from Q1 FY2024 and are retail wireless from Q1 FY2026, each against the matching
  year-ago definition. See judgement call 5.
- **Durability and theme.** The network subscription base is DURABLE, risk 2. STREAMING is on watch from 2015-08-04 (after
  DIRECTV) until the 2025-07-23 release reports the DIRECTV stake sold (the sale closed on July 2, so three extra weekly
  dates keep the watch). From 2018-06-22 to 2022-04-08 the fact sheet quotes both sides of the theme: the Time Warner 8-K
  (2018-06-18) and the 10-K's streaming wording (FY2017-FY2021 10-Ks). On those 199 dates the report shows the Claude
  series' theme pair (+0.20 x 10% and -0.20 x 10%), which nets to exactly zero. Other watch dates have no quote for one side
  and show no pair. The theme signal stays at 2/4.

## Cash and WarnerMedia

The [issuer table](https://investors.att.com/stock-information/historical-stock-information/historical-common-dividends/ATT-Inc)
verifies all 76 quarterly cash amounts for 2008-26. The December 11, 2007 announcement is confirmed in the next earnings
bulletin. The 2008 increase uses a conservative public-by date of December 14. Dated contemporary reports document the
2009-11 increases; the [declaration history](https://www.dividendmax.com/united-states/nyse/telecomms/atandt-inc/dividends)
supplies the announcements from March 2012; the October 2016 increase uses AT&T's dated announcement. A declaration enters
the next session. The March 25, 2022 release cuts the quarterly rate from $0.52 to $0.2775, usable March 28.

The [April 8, 2022 joint announcement](https://www.sec.gov/Archives/edgar/data/732717/000119312522101751/d315217dex991.htm)
gives the closing, 0.241917 WBD per T share and first trading on April 11. The SEC copy arrived after the April 11 close; the
original release supports April 11. April 14 is the first affected weekly model.

Yahoo applies a 1324:1000 adjustment on April 11. It does not change AT&T's diluted shares or EPS. Before the event, each
snapshot undoes Yahoo's future adjustment. After it, P/E readings before April 11 use the price as traded (with
WarnerMedia) while their year's EPS includes WarnerMedia; volatility, beta and the trading range stay on the adjusted basis.
The first post-distribution week still uses the consolidated FY2021 EPS ($2.76). From 2022-04-18 the supplemental comparison
gives continuing FY2021 EPS of $3.05 (later $3.02 in the Q4 FY2022 release). Since owner decision 6 the 2021 and early-2022
readings then use the distribution-adjusted price, so neither side includes WarnerMedia; FY2019 and earlier keep the price
as traded. See judgement call 3 and "Decision 6".
On April 21 the Q1 release reports $38.105B revenue; the continuing table gives $29.713B against $35.878B, and the model uses
that pair. No EPS is synthesized from the standalone pro forma.

## Judgement calls that could carry hindsight

These calls were made by the builder (Codex) and reviewed in the Claude review of 2026-12-21. Call 1 was changed by owner
decision 4 the next day, call 5 was kept by owner decision 5, and owner decision 6 kept call 2 and changed call 3; the others
would each need an owner decision. Counts compare price state (CHEAP/FAIR/RICH) and
tier only, never returns.

1. **FY2008 as a gap, not a cut (owner decision 4, 2026-12-22).** The builder applied r2's "the P/E window starts after it"
   (retro/README.md, ACN FY02) literally to a year that was neither first nor latest when the recast made it a loss, so 411
   dates used a P/E window of 2 to 8 years. The owner chose the reading of the Claude builders (build_xom.py, build_avgo.py,
   build_nke.py), now stated in r2 ("A year inside the history"): only FY2008 leaves the history, its own days leave the P/E
   window, and earlier years stay as published. T stays on r2.
   - **Effect** against the earlier build: see "Decision 4" below.
   - **What remains a judgement.** Earlier years are kept as published, as the owner ruled for DTEGY's 2002 seam the same
     week. From 2011-03-01 FY2006 and FY2007 are on the recast basis, which carries actuarial gains, while FY2001-FY2005 keep
     the old basis and FY2009-FY2014 are AT&T's adjusted figures. Two seams result: XBULL's best two-year run is FY2004
     $1.50 to FY2006 $3.22 (+46.5%/yr), then FY2005 to FY2007 (+39.4%/yr), and BEAR's worst step includes FY2006 to FY2007
     (-14.3%). Starting the history at FY2006, the first recast year, would change 44 price states (FAIR to RICH 41, CHEAP to
     RICH 3) and 50 tiers against the new build; r2 has no rule for that, so it is not applied.
2. **Reported EPS from FY2015.** Follows the AVGO rule. Its effect: BEAR is -33.7% a year on 359 dates (2020-01-30 to
   2026-12-11), the FY2018 $2.85 to FY2019 $1.89 step, of which $0.94 is the pension actuarial swing ($0.38 gain in FY2018,
   $0.56 loss in FY2019). Anchors include one-offs: FY2021 continuing $3.02 (a $0.43 actuarial gain, $0.56 impairments),
   FY2024 $1.49 ($0.72 restructuring and impairments), FY2025 $3.04 ($0.80 DIRECTV gain). None meets the r2 distortion
   test. The existing sensitivities measure the alternatives (re-measured after decision 6): issuer-adjusted EPS 224 states
   and 311 tiers; positive GAAP EPS 324 and 383. Owner question: whether r2 should treat mark-to-market pension charges separately.
   **Owner decision 6 (2026-12-22): kept reported.** Pension marks stay in GAAP EPS, as the AVGO rule and the other seam
   rulings keep company figures as published.
3. **One perimeter after the separation (owner decision 6, 2026-12-22).** Reversing the 1.324 factor for every
   pre-April-11 day kept the price that traded, but from 2022-04-18 the 2021 and early-2022 readings divided it by
   continuing EPS. The owner adopted one perimeter for each P/E reading, now an r2 note ("A distribution of a business"):
   a pre-distribution day whose EPS already excludes WarnerMedia uses the distribution-adjusted price. See "Decision 6"
   below. What remains a judgement: which figures exclude the business is read from the source date (every AT&T figure
   published from April 11, 2022 is on the continuing basis), and the price adjustment is Yahoo's 1.324, not a value
   derived from WBD's first trade. The "Yahoo P/E after separation" sensitivity (no reversal at all) measures the other end.
4. **Mergers in growth.** Reported growth stays (r2; AVGO and PEP keep acquisitions in). BASE is +84% to +91% on 16 dates
   (2008-01-04 to 2008-04-18), below -15% on 26 dates after the separation (2022-04-22 to 2022-10-14) and 12-30% on 106
   dates (DIRECTV, Time Warner). The "combined growth in FY07" sensitivity changes 16 states and 16 tiers.
5. **Rule T calibrated on merger years.** The FY1997-2006 changes include Cingular's formation (subscribers +76.5% in
   2000), AT&T Wireless (+104.5% in 2004, service +74% in 2005) and AT&T Corp (revenue +44% in 2006). Over 989 dates the
   subscriber signal is BASE 943 times and BEAR 46, never BULL; service is never XBULL; revenue reaches XBULL only on the 16
   merger dates. r2 takes the filed values; an alternative calibration was not measured.
   **Owner decision 5 (2026-12-22): kept as is.** The filed values stand, merger years included, as XOM's do.
6. **One-sided outlook in April-May 2014.** After the one-sided-bound fix below, the "4 percent or greater" statement gives no figure and BASE
   takes Q1 FY2014 growth. Keeping the superseded January "2 to 3 percent" range instead (what the existing sensitivity does)
   changes no state or tier.
7. **Smaller timing calls.** The 2008 dividend is dated by a public-by date; the DIRECTV watch ends with the 2025-07-23
   release; adjusted operating margins are not used after the August 2015 recast vintage.

## Changes in the Claude review (2026-12-21)

Decided from r2, the filings and the Claude precedents, without consulting outcomes: no outcome.json, SERIES.md, FINDINGS.md
or DIAGNOSTICS.md was opened, and no return was computed. During the review the "Dividend units and rounding" paragraph of
retro/extended_checks.md (under "Hindsight checks") was read; it gives counts of changed two-year verdicts from the dividend
conversion and no per-date results, and no change below touches dividends.

- **One-sided revenue bound (builder fix, metrics move).** `revenue_floor()` guides used the lower bound as a point. The UNP
  ("below 80%") and LOW ("tracking ahead of") rules give a one-sided bound no field, so BASE now takes the latest quarter's
  revenue growth. 59 dates change BASE, the growth score and the composites: 2013-01-25 to 2014-01-24 (FY2013 "exceeding 2
  percent") and 2014-04-24 to 2014-05-30 (FY2014 "4 percent or greater"). Price states, quality classes and tiers: 0 changes.
- **Report text (display only, no metric moves on any other date).** A pre-tax EPS check on the anchor year's basis (it
  ignored about $8 billion of interest before, and is now omitted on 52 dates instead of 208); the revenue table relabelled as a
  two-line split with each line's growth; the STREAMING theme pair on 199 dates (net zero by construction) and, on all 520
  watch dates, the date's own P/E percentile in the watch line instead of a fixed sentence; dated structural
  rows (franchise figures; the dividend as a share of EPS, flagged above 100%); a KEY TRIGGER that names the signals at BEAR
  and the year behind the BEAR rate; five catalysts from the fact sheet (the next release with the prior year's date, the
  outlook, service revenue, subscribers, costs, dividend and the pending DIRECTV sale); exclusion notes with their figures;
  no "-0.0", "$-2.87" or "(1 -0.6%" forms; fewer repeated sentences. The "BASE falls below BEAR" lines are unchanged.

## Decision 4: FY2008 as a gap (2026-12-22)

Decided from the r2 text and the XOM, AVGO and NKE precedents. No outcome.json, SERIES.md, FINDINGS.md or DIAGNOSTICS.md
was opened, and no return was computed.

- **Rule.** r2 now states the reading for a year that a restatement makes distorted inside the history ("A year inside
  the history", retro/README.md): only that year leaves. `gen_t.py` no longer clears FY2000-FY2007 when the recast turns
  FY2008 into a loss, and the report's note says that FY2008's own days leave the P/E window. T stays on r2.
- **What the weeks use** (model constants, 2011-01-14 to 2018-01-26):
  - The P/E window is ten years without FY2008's days ("10-yr ex-FY08"; 9.0-9.1 years in January 2018, when FY2008's days
    open the range). Before, it ran from FY2009 and was 2.0 to 9.1 years long.
  - XBULL: +16.9%/yr (FY2005-FY2007, old basis) to 2011-02-25; +46.5%/yr (FY2004 old basis to FY2006 recast) from
    2011-03-04 to 2015-01-23; +39.4%/yr (FY2005 to FY2007) to 2016-01-22; then +8.3%/yr (FY2011-FY2013), as before.
  - BEAR: -20.0%/yr (FY2002-FY2003) to 2013-01-18; -14.8% (FY2003-FY2004) to 2014-01-24; -14.3% (FY2006-FY2007, both
    recast) to 2017-01-20.
  - From 2018-02-02 the ten-year range starts after FY2008, so nothing differs.
- **Effect against the earlier build** (price state and tier only, never returns):
  - Metrics change on 368 weeks (2011-01-14 to 2018-01-26); 52 later weeks, to 2019-01-25, change only the FY2008 note.
  - 51 price states: RICH to FAIR 40, CHEAP to FAIR 8, RICH to CHEAP 3 (31 in 2011, 7 in 2014, 10 in 2015, 3 in 2016).
  - 98 tiers: WATCHLIST to AVOID 40, BUY to WATCHLIST 31, BUY to ACCUMULATE 7, ACCUMULATE to AVOID 8, ACCUMULATE to
    WATCHLIST 8, AVOID to WATCHLIST 2, BUY to AVOID 2.
  - These equal the review's measurement of the alternative.
- **Not applied:** starting the history at FY2006, the first recast year (judgement call 1). It would change 44 price states
  and 50 tiers against this build.
- **Regeneration.** The SEC filings were downloaded afresh and `gen_t.py` was re-run. AT&T's investor-relations dividend page
  now answers 403, so `download.py` stops at that step and the generator was run without its dividend step. Every other part
  of the fact sheet matched the committed one except the 16 changed history vintages, and those changed only in the FY2008
  rule's fields (`eps_normalized`, `eps_sources`, the exclusion note). The dividend records and their sources are carried
  over unchanged; the change does not touch them.

## Decision 6: one perimeter after the separation (2026-12-22)

Decided from the r2 text and the measured counts. No outcome.json, SERIES.md, FINDINGS.md or DIAGNOSTICS.md was opened, and
no return was computed.

- **Rule.** A new r2 note ("A distribution of a business", retro/README.md): each P/E reading uses one perimeter. A day
  before a distribution keeps the price as traded while its year's EPS includes the distributed business, and uses the
  distribution-adjusted price once that EPS excludes it. In `build_t.py`, `perimeter()` lists the fiscal years whose EPS in
  force comes from a filing published on or after April 11, 2022 (FY2021 from the 2022-04-18 supplemental comparison);
  days in the current year use the anchor's year. T stays on r2: no earlier T output changes; VZ, the only other ticker
  with distribution factors, follows the same rule (below).
- **What the weeks use.** From 2022-04-22, readings from 2021 and from 2022 before April 11 divide the adjusted price by
  continuing EPS. Example, 2022-04-22: P/E 10th percentile 7.0x (9.3x before), 5th 6.3x (8.3x); the median is unchanged.
- **Effect against the earlier build** (price state and tier only, never returns):
  - All 243 weeks from 2022-04-22 change their metrics.
  - 6 price states: FAIR to RICH 3, CHEAP to FAIR 3.
  - 21 tiers: BUY to ACCUMULATE 12, ACCUMULATE to WATCHLIST 5, WATCHLIST to AVOID 4.
  - These equal the review's measurement of the alternative.
- **Kept by the same decision:** reported EPS with pension marks (judgement call 2).
- **VZ.** The owner applied the rule to VZ the same day, from dated recasts of its Idearc (FY2005-06) and Frontier
  (FY2010) figures: 652 weeks, 16 price states and 13 tiers (retro/generators/vz/README.md, "Decision 6").
- **Regeneration.** No fact changed, so `gen_t.py` was not re-run. All 989 models were rebuilt; the 243 changed outcome files
  were re-scored unread, and the index, SERIES.md, the FINDINGS tables and DIAGNOSTICS.md were regenerated unread.

## Independent tests

[The sensitivity helper](sensitivity.py) matches the staged P/E calculation before each intervention. It tests a five-year P/E
window, positive GAAP EPS including the FY2017 gain, company-adjusted EPS even where recurring items are removed, Yahoo's
multiples without reversing the distribution, the price as traded on every pre-distribution day (the rule before decision
6), quarterly growth without full-year guidance, the combined FY2007 growth rates,
and "Skip one-sided revenue floors". Since the review the base model already skips them, so that last case now differs from
the base only on 2014-04-24 to 2014-05-30, where it keeps the January 2014 range. The shared harness tests shares, dividends
and signal extremes.

## Reading the operating and downside lines

The two dollar reconciliations use the current quarter and its year-ago column from the same release, with revisions public by
the model date. The first splits the revenue change into U.S. wireless service and everything else (equipment, businesses
entering or leaving consolidation, other revenue and eliminations). The second splits the pre-tax change into operating
income and net nonoperating items, both as reported; financing is one part of the latter.

When BASE is below BEAR, the report shows a second downside-to-upside ratio using the lower price. The published tier, price
state and scenario prices still use the r2 rules. No current week has BASE below BEAR (owner decision 4).

Both reconciliations and the second ratio were added after scoring. Owner decision 7 (2026-12-22) leaves them out of
training exports (marked in the engine; `retro/tools/export_training.py`); the staged reports keep them. The warning that
BASE is below BEAR describes the scored scenarios and stays.
