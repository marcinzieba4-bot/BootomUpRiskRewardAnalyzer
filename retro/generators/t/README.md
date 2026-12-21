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
  FY2008 figure. FY2008 leaves the history, and the history and P/E window restart in FY2009. See judgement call 1.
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
WarnerMedia); volatility, beta and the trading range stay on the adjusted basis. The first post-distribution week still uses
the consolidated FY2021 EPS ($2.76). From 2022-04-18 the supplemental comparison gives continuing FY2021 EPS of $3.05 (later
$3.02 in the Q4 FY2022 release), so 2021 P/E readings divide a price with WarnerMedia by EPS without it. See judgement call 3.
On April 21 the Q1 release reports $38.105B revenue; the continuing table gives $29.713B against $35.878B, and the model uses
that pair. No EPS is synthesized from the standalone pro forma.

## Judgement calls that could carry hindsight

These calls were made by the builder (Codex) and reviewed in the Claude review of 2026-12-21. None was changed: each would
need an owner decision. Counts compare price state (CHEAP/FAIR/RICH) and tier only, never returns.

1. **FY2008 cuts the history (2011-01-13 to 2018-11).** r2 says a distorted year with no adjusted figure is excluded "and the
   P/E window starts after it" (retro/README.md, ACN FY02). T applies that literally to a year that was neither first nor
   latest when the recast made it a loss, so 411 dates use a P/E window of 2 to 8 years. The Claude builders read the clause
   as "the excluded year's own days leave the window" for a year that is not the first (build_xom.py, build_avgo.py,
   build_nke.py) and keep earlier years. Under that reading (pre-2008 years on the old basis, then the FY2010 10-K's recast
   FY2006 $3.22 and FY2007 $2.76 from 2011-03-01), 51 price states (RICH to FAIR 40, CHEAP to FAIR 8, RICH to CHEAP 3; 31
   in 2011) and 98 tiers change on 421 dates. The recast earlier years carry actuarial gains, so that alternative imports a
   seam. Owner proposal: state in r2 which reading governs a mid-history recast.
2. **Reported EPS from FY2015.** Follows the AVGO rule. Its effect: BEAR is -33.7% a year on 359 dates (2020-01-30 to
   2026-12-11), the FY2018 $2.85 to FY2019 $1.89 step, of which $0.94 is the pension actuarial swing ($0.38 gain in FY2018,
   $0.56 loss in FY2019). Anchors include one-offs: FY2021 continuing $3.02 (a $0.43 actuarial gain, $0.56 impairments),
   FY2024 $1.49 ($0.72 restructuring and impairments), FY2025 $3.04 ($0.80 DIRECTV gain). None meets the r2 distortion
   test. The existing sensitivities measure the alternatives: issuer-adjusted EPS 226 states and 333 tiers; positive GAAP
   EPS 329 and 355. Owner question: whether r2 should treat mark-to-market pension charges separately.
3. **Mixed perimeter after the separation.** Reversing the 1.324 factor for every pre-April-11 day keeps the price that
   traded, but from 2022-04-18 the 2021 and early-2022 readings divide it by continuing EPS. No r2 rule or Claude precedent
   covers a spin-off. Using the adjusted price only for days whose EPS is on the continuing basis changes 6 price states
   and 21 tiers of 243 dates (2022-04-22 on). The existing "Yahoo P/E after separation" sensitivity (no reversal at all)
   changes 64 and 73. Owner proposal: one perimeter for each P/E reading.
4. **Mergers in growth.** Reported growth stays (r2; AVGO and PEP keep acquisitions in). BASE is +84% to +91% on 16 dates
   (2008-01-04 to 2008-04-18), below -15% on 26 dates after the separation (2022-04-22 to 2022-10-14) and 12-30% on 106
   dates (DIRECTV, Time Warner). The "combined growth in FY07" sensitivity changes 16 states and 16 tiers.
5. **Rule T calibrated on merger years.** The FY1997-2006 changes include Cingular's formation (subscribers +76.5% in
   2000), AT&T Wireless (+104.5% in 2004, service +74% in 2005) and AT&T Corp (revenue +44% in 2006). Over 989 dates the
   subscriber signal is BASE 943 times and BEAR 46, never BULL; service is never XBULL; revenue reaches XBULL only on the 16
   merger dates. r2 takes the filed values; an alternative calibration was not measured.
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

## Independent tests

[The sensitivity helper](sensitivity.py) matches the staged P/E calculation before each intervention. It tests a five-year P/E
window, positive GAAP EPS including the FY2017 gain, company-adjusted EPS even where recurring items are removed, Yahoo's
multiples without reversing the distribution, quarterly growth without full-year guidance, the combined FY2007 growth rates,
and "Skip one-sided revenue floors". Since the review the base model already skips them, so that last case now differs from
the base only on 2014-04-24 to 2014-05-30, where it keeps the January 2014 range. The shared harness tests shares, dividends
and signal extremes.

## Reading the operating and downside lines

The two dollar reconciliations use the current quarter and its year-ago column from the same release, with revisions public by
the model date. The first splits the revenue change into U.S. wireless service and everything else (equipment, businesses
entering or leaving consolidation, other revenue and eliminations). The second splits the pre-tax change into operating
income and net nonoperating items, both as reported; financing is one part of the latter.

When BASE is below BEAR, the report shows a second downside-to-upside ratio using the lower price. The published tier, price
state and scenario prices still use the r2 rules.
