# Claude review of the six Codex-built series (2026-12-21)

TTWO, TMUS, VZ, T, DTEGY and EA were built by Codex. This review checks them against method r2, the filings and the
precedents set in the Claude-built series (XOM, MSFT, PEP, AAPL, UNP, NKE, LOW, AVGO). One auditor per ticker did the
review, and then the same auditor fixed what the rules allow. No auditor, fixer or the coordinator opened an outcome
file to decide anything (see "Hindsight disclosure").

## Verdict

**The data is as good as the Claude-built series:**
- More than 500 sampled values (EPS, revenue, shares, guidance ranges, dividends, dates) were checked against the original
  filings, and none was wrong.
- Every filing timestamp matches EDGAR, and the after-close rule is applied correctly.
- Point-in-time lint is clean on all 5,492 dates, and rebuilds were byte-identical before any change.
- The second review (made after outcome scoring) changed report wording only: no metric, class or tier.

**Three things were weaker:**
1. **Report text.** Reports had internal fact IDs in the prose and builder instructions printed as text. Boilerplate
   such as the list of themes a business "falls outside" was repeated on every date. Triggers and catalysts were
   generic, a quality note ended in "..", and a "balance" row had no balance sheet.
2. **Disclosure.** There was no list of judgement calls that could carry hindsight (CLAUDE.md requires one), and no
   record that each call was decided before outcomes. Each series was frozen in a single commit just before scoring.
3. **A few builder deviations from r2 as the Claude series apply it.** These are fixed below.

The largest remaining weaknesses belong to method r2 itself, on histories it handles badly: launch-driven quarter
guides, years of losses or distorted EPS, and merger years. Those need owner decisions and are listed below with
measured impacts.

## What changed

| Ticker | Fixes that move metrics (rule or precedent) | Dates with metric changes | Price-state changes | Tier changes |
| --- | --- | ---: | ---: | ---: |
| TTWO | Each Rule T change is now taken from one filing (the AAPL/LOW rule). The December 2009 guide is read on the same perimeter as its base. | 264 | 16 | 0 |
| TMUS | none (text only) | 0 | 0 | 0 |
| VZ | FY2010 is excluded as a distorted latest year on 2011-01-26 (the AAPL FY2002 / NKE FY2018 rule). A dividend declaration with no time enters the next session (MRSH). | 2 | 0 | 0 |
| T | A one-sided revenue floor ("exceeding 2 percent") gives no figure (the UNP/LOW rule). | 59 | 0 | 0 |
| DTEGY | none (text only) | 0 | 0 | 0 |
| EA | No operating-margin step is derived from guided cost and expense dollars (the AAPL "no figure derived from others" rule, and r2's "No margin guide"). The FY2020 outlook fails the one-off-benefit test that the builder already applied to FY2020 itself, so FY2019's $3.33 anchors those dates. | 417 | 133 | 144 |

**Every series also got the same text and documentation changes:**
- **Report wording:**
  - Filings are cited by name and date, and no internal IDs remain.
  - Builder instructions and boilerplate are gone.
  - Triggers, catalysts and structural rows are specific to the date.
  - When a taxonomy theme is on watch with dated evidence, the theme opportunity/risk pair is added. It nets to zero.
- **Display bugs:** fixed.
- **The ".." join:** fixed in `scripts/quality_classify.py`. This changes no Claude ticker, whose profile texts do not
  end in a full stop.
- **Theme watch:** GENAI comes off TTWO's watch list by the taxonomy's scope (the AVGO precedent). DTEGY drops a watch
  theme on the dates where its annual report has no matching sentence (GENAI 211, OFFSHORE 156). Neither moves a class.
- **Generator READMEs:** each now has a "Judgement calls that could carry hindsight" list with measured counts, and a
  "Changes in the Claude review" section.

Details are in the generator READMEs: [TTWO](generators/ttwo/README.md), [TMUS](generators/tmus/README.md),
[VZ](generators/vz/README.md), [T](generators/t/README.md), [DTEGY](generators/dtegy/README.md) and
[EA](generators/ea/README.md).

## Owner decisions

Decisions 1 and 2 were approved and implemented the same day, as methods r3 and r4, decision 3 as a correction to DTEGY's builder, and decision 4 the next day as a correction to T's builder with a clarifying note in r2. Decision 5 was decided the same day with no change, and decision 6 the same day as corrections to VZ's and T's builders
with a new note in r2. Decision 7 was decided the same day as an export rule that changes no staged result, so all seven
are now decided. The counts are class or tier moves measured by rebuilding with one change. No returns were consulted.

1. **BASE for game publishers.** TTWO and EA follow r2: the next-quarter revenue guide feeds BASE even when the same
   release guides the full year. On 2020-06-05 that gives TTWO +44.9%/yr, while its own full-year guide was -13%.
   BASE is above +25%/yr on 27% of TTWO dates and below -10% on 39%. *Proposal:* when a release guides the full year
   on the same basis, that growth sets BASE. For TTWO this moves 144 price states and 153 tiers.
   **Implemented as [method r3](README.md#method-r3-frozen-2026-12-21-the-full-year-revenue-guide-for-base).**
   - The full-year guide, as growth on the latest full year on the same measure, sets BASE and the growth factor
     wherever it is in force. Otherwise r2's input stands, on mechanical tests.
   - Against r2, TTWO changes on 936 of 989 dates: 159 price states and 153 tiers. The 144 above came from a draft
     measurement.
   - EA changes on 839 of 971 dates: 63 states and 101 tiers.
   - TTWO's BASE-below-BEAR dates fall from 78 to 40.
   - Every other series stays on r2 until the owner decides to re-run it under r3. **New decision:** whether to extend r3
     to them. ACN, for one, guides both the quarter and the year in local currency.
2. **Stale or tiny EPS anchors.** r2 carries the last usable EPS with no age limit:
   - EA carries FY2007's $0.24 on 240 dates. Dropping the years before the gap once usable years resume would move 76
     classes.
   - DTEGY's anchor is out of date on 418 dates, including FY2010's €0.39 on 157.
   - TTWO's anchor is a past year on 645 dates.

   *Options:* cap the anchor's age, or flag those dates in the header.
   **Implemented as [method r4](README.md#method-r4-frozen-2026-12-21-a-two-year-cap-on-the-eps-anchors-age).** The
   owner chose to cap the age at two fiscal years (the AVGO and XOM precedents) and to drop the weeks beyond it.
   - Each week's anchor must be its current year's guide, the latest full year, or a year carried across one excluded
     year.
   - TTWO loses 241 of 989 weeks, DTEGY 208 of 989 and EA 194 of 971. EA's FY2007 anchor stops at 2014-05-02.
   - The remaining weeks keep every number. VZ, T and TMUS never carry an anchor over two years.
   - EA's other part, dropping the years before the gap from the P/E history (76 classes), was not part of this
     decision and stays open.
3. **DTEGY Rule T on three years (FY03-06).** The bands are degenerate: revenue never scores BASE on any date.
   Deutsche Telekom's 2002-2004 20-F filings give ten pre-2008 years under HGB. The revenue band alone would move 26
   classes. This also needs a ruling on the 2002 write-down seam.
   **Implemented (owner's ruling: keep the seam as published, as XOM, LOW and AVGO do).** The decade calibration is r2's
   own Rule T, so DTEGY stays on r4 and every week was re-run ([details](generators/dtegy/README.md#decade-rule-t-owner-decision-3-2026-12-21)).
   - The ten changes FY1997-FY2006 come from Deutsche Telekom's annual reports (2002-2004 for HGB, 2006 for IFRS), each
     from the latest report published by 2008-01-04 that reports both years. The 20-Fs repeat the same figures.
   - Bands: revenue [-2, 1, 4, 18]%, EBITDA [-40, -19, 2, 43]%, EBIT margin [-8810, -4510, -210, 4910] bp, cash margin
     [-2130, -1140, -150, 480] bp, profit [-1209, -603, 3, 354]%. Revenue now scores BASE on 104 weeks.
   - Against r4: the proxy changes on 702 of 781 weeks and the price state on 70; no tier moves.
4. **T's P/E window after the 2011 pension recast.** The recast made FY2008 a loss, and the builder starts the window
   after it, as r2's wording says. That leaves 2 to 8 years of P/E history on 411 dates. Dropping only that year's own
   days, as XOM, AVGO and NKE do, would move 51 classes and 98 tiers.
   **Implemented (2026-12-22): FY2008 is a gap, and earlier years stay as published.** r2 gains a note, "A year inside the
   history", and T stays on r2. Every week was re-run ([details](generators/t/README.md#decision-4-fy2008-as-a-gap-2026-12-22)).
   - The P/E window is ten years without FY2008's days on 2011-01-14 to 2018-01-26. Metrics change on 368 weeks, with 51
     price states and 98 tiers, exactly as measured in the review.
   - The seam the review noted is kept, as the owner ruled for DTEGY: from 2011-03-01 FY2006-07 are on the recast basis
     and FY2001-05 on the old one. XBULL is +46.5%/yr (FY2004 to FY2006) to 2015-01-23 and +39.4%/yr to 2016-01-22.
     Starting at FY2006 instead would move 44 states and 50 tiers; r2 has no rule for it.
5. **Merger years:**
   - TMUS BASE includes Sprint in 2020-21: +60% to +73%/yr on 51 dates, and flat sales would change all 51.
   - TMUS FY2021-22 at GAAP with the merger costs: the published per-share costs would move 81 classes, against the ACN
     FY22 precedent.
   - The TMUS start could move back 104 weeks on FY2010's predecessor EPS. Not recommended.
   - T and VZ have Rule T bands set by merger years.
   **Decided (2026-12-22): no change.** The owner kept all four as they are, each on its existing rule, so no model was
   rebuilt and no metric moved:
   - TMUS BASE keeps the Sprint-swollen quarter as published (the AVGO and LOW rule).
   - TMUS FY2020-21 stay at GAAP, and FY2022 stays excluded: a per-share cost is not an adjusted EPS (the ACN FY22
     precedent; XOM's "nothing is derived").
   - TMUS keeps its 2016-02-18 start; the predecessor FY2010 EPS stays out.
   - T and VZ keep the filed FY1997-2006 changes, merger years included, as XOM does and as the owner ruled for DTEGY.
   The owner chose from the counts above, which compare classes and tiers only. No outcome was consulted.
6. **VZ and T EPS-basis seams.** VZ's BEAR step crosses a change of EPS basis on 682 dates (26 states and 133 tiers if
   excluded). From 2022 VZ uses an adjusted anchor against a reported P/E history (87 states). T's GAAP BEAR is driven
   by pension marks, and its pre-spin prices include WarnerMedia (6 classes, 21 tiers).
   **Decided (2026-12-22).** Two changes, two kept; VZ and T stay on r2:
   - VZ's anchor is reported on both sides from 2022-01-26: an EPS outlook that excludes acquisition amortization gives no
     EPS value (the PEP 2008 core rule and the AVGO rule), so the last full year carries forward. 255 dates change, 87
     price states (CHEAP to RICH 83, FAIR to RICH 4) and 82 tiers, exactly as measured. From 2024-01-24 to 2025-01-17 the
     anchor is FY2023's reported $2.75, which keeps the goodwill impairment; the year does not meet r2's distortion test.
   - T's P/E readings use one perimeter (new r2 note, "A distribution of a business"): pre-April-11, 2022 days whose EPS
     is on the continuing basis use the distribution-adjusted price. 243 weeks change, 6 price states and 21 tiers, exactly
     as measured.
   - VZ's BEAR steps across a change of basis and T's pension marks stay as published.
   - VZ follows the same perimeter rule (the owner's follow-up the same day, after seeing these counts): its Idearc
     (FY2005-06) and Frontier (FY2010) figures exclude the distributed businesses, as dated recasts now added to its fact
     sheet show. 652 VZ models change, with 16 price states and 13 tiers, as measured. FairPoint was never recast. No other
     ticker carries a distribution factor.
7. **The second-review text.** Lines added to report.txt after outcome scoring (stress lines, "Additional
   sensitivity" blocks) are point-in-time facts. But choosing which alternatives to display was done after returns were
   seen. Keep them, as now with disclosure, or strip them from training exports.
   - **Decided 2026-12-22: strip them from exports.** The staged reports keep the lines. Each engine marks the second
     review's post-scoring display between `# [post-scoring display: start]` and `# [post-scoring display: end]`.
     `retro/tools/export_training.py` writes exports without those blocks or the header constants that only they read
     (retro/README.md, "Exporting as training data").
   - Marked: whole lines that show an alternative calculation or an unscored operating comparison.
     - TTWO: the release-timing comparisons (the quarter's share of the annual plan, quarter against year guide, the
       bookings gap, recurrent spending, the Grand Theft Auto mix), the P/E carry and BULL-loss margin checks, and the
       lowest-price Ratio B.
     - TMUS: the revenue-change mix with the service-margin and share lines, the Sprint flat-sales stress and the
       four-quarter EPS check.
     - VZ: the wireless line and the "Additional sensitivity" block.
     - T: the two dollar reconciliations, and the lowest-scenario Ratio B, which prints on no current week.
     - DTEGY: the sales-mix, cash and year-to-date lines, the group-versus-parent lines, the parent-margin EPS and the
       stress table.
     - EA: the dollar bridge with bookings, the bookings substitution, and the lowest-price Ratio B, which prints on
       no current week.
   - Kept, a judgement call: text the second review reworded in place, such as EPS-basis labels, factor and catalyst
     wording (VZ's churn headline, EA's R&D share, TMUS's financing row) and DTEGY's FX factor. Removing them would
     restore the frozen wording rather than leave a line out. Also kept are lines that describe a scored input: what feeds
     TTWO's BASE (including r3's line), the BASE-below-BEAR warnings, EA's P/E count and the TMUS summary's note that the
     year-ago quarter excludes Sprint.
   - Effect, measured by exporting every date: all 4,849 weeks lose lines, 31,445 in all (TTWO 748 weeks and 8,982
     lines, TMUS 565 and 4,775, VZ 989 and 2,779, T 989 and 2,862, DTEGY 781 and 8,990, EA 777 and 3,057). Every exported
     date passes point-in-time validation and reproduces its staged metrics, classes, tiers and robustness rows, and
     its report and summary only lose words. Dates without markers export unchanged (MSFT and ACN checked).

## Hindsight disclosure

**Who could see what:**
- The auditors and fixers were told never to open `outcome.json`, `SERIES.md`, `FINDINGS.md`, `DIAGNOSTICS.md` or the
  hindsight sections of `extended_checks.md`, and never to compute returns.
- The first brief wrongly listed `SERIES.md` as readable. Before the correction, the TTWO, VZ, EA and TMUS auditors saw
  between 7 and 24 of its first rows (2008 only), including return columns.
- During the fixes, three paragraphs of `extended_checks.md` were printed by mistake (one T fixer, one DTEGY fixer, one
  TMUS fixer).
- Each slip is recorded in its ticker's README. None shaped a fix: every fix rests on the r2 text, a filing or a
  Claude precedent named above.

**What was regenerated after the fixes, unread:**
- `outcome.json` on the dates whose metrics changed, the staging index and the series tables. These were regenerated
  mechanically, with their output sent to files that were not read.
- `FINDINGS.md` for TTWO, VZ and EA: the computed tables were spliced in from `extended_findings.py`, and the prose was
  left alone. A note at the top says that the prose describes the earlier series. `extended_findings.py --check` now
  passes for all six tickers.
- `DIAGNOSTICS.md` for TTWO and VZ was regenerated with `extended_review.py sensitivity --details` and
  `extended_scorecard.py`. The same commands reproduce the unchanged TMUS file byte for byte, and T's file came out
  unchanged. EA's could not be regenerated because its prices answered 403, so a note at its top says that it
  describes the series before this review.

**Method r3 (decision 1), the same day:**
- TTWO and EA were rebuilt on every date, and the same files were regenerated unread. TTWO's `DIAGNOSTICS.md` was
  regenerated again. EA's was not (prices 403), and its note says so. The FINDINGS notes now mention r3.
- The hindsight tables in `extended_checks.md` ("How much did valuation add?", "Hindsight checks") were not
  recomputed. A note under each heading says so.
- Slip: while documenting r3, a search printed three TTWO rows of those tables (return figures, without headers) and the
  opening of one sentence of "What was investable" (no figures). This happened after the rule was built and measured,
  and nothing was changed because of it.
- The r2 series carried a "Full-year revenue growth" sensitivity whose two-year scores were in TTWO's `DIAGNOSTICS.md`.
  The reviewers did not read it, but the owner may have seen it before approving decision 1. The rule compares two
  figures from the same release and has no parameter to tune.

**Method r4 (decision 2), the same day:**
- Decision 2 as first written named no cap value. Claude proposed two fiscal years, from the AVGO and XOM precedents
  and the anchor age of each staged week read from model constants. The owner chose between dropping the stale weeks
  and keeping them flagged. No value or option was compared on outcomes.
- The proposal came after the r3 slip above, so Claude had seen three TTWO rows of return figures when it chose the
  value. The value comes from the precedents and not from those rows.
- The 643 dropped weeks were removed with their outcome files, unread. The kept weeks' metrics did not change, so no
  outcome was re-scored. The index, series tables and FINDINGS tables for TTWO, DTEGY and EA were regenerated unread.
  The DIAGNOSTICS files for TTWO and DTEGY were also regenerated unread; EA's note now names r4.
- The FINDINGS notes name r4. The hindsight tables in `extended_checks.md` were not recomputed, and their notes say so.
- The FINDINGS prose, unread, links to dropped weeks: 24 links in TTWO's, 15 in DTEGY's and 10 in EA's (counted by path
  only). They were left as they are, and the notes point to commit 85e267a991, which still has those reports.

**DTEGY Rule T (decision 3), the same day:**
- The owner chose between keeping the 2002 seam and starting at FY2003 after seeing the bands each would give, measured
  from the filings. No outcome was consulted, and the bands were not compared on returns.
- The bands as built differ from those shown in one cutoff: EBIT BULL is -210 bp, not -220 bp. Applying the rule
  mechanically found that the 2006 report restates FY2003 under IFRS, so it supplies the FY2004 change.
- Claude had seen the three TTWO return rows of the r3 slip before this work. The calibration rule comes from the r2
  text and the XOM and LOW precedents, not from those rows.
- The outcome files of the 702 changed weeks were re-scored unread. The index, DTEGY's series table, its FINDINGS
  tables and its `DIAGNOSTICS.md` were regenerated unread. The FINDINGS note names the recalibration.
- The hindsight tables in `extended_checks.md` were not recomputed, and their notes now say so.

**T's FY2008 gap (decision 4), 2026-12-22:**
- The decision text named the alternative and its measured counts. The seam it brings was in T's judgement-call list. The
  owner approved "Implement decision 4" with the decision-3 ruling (keep seams as published) already given.
- The implementation reproduced the review's 51 states and 98 tiers before anything was written. The FY2006-start
  alternative was measured afterwards on class and tier only, as a disclosure.
- Slip: while finding T's rows in `extended_checks.md`, a search printed the opening words of two lines in "How much did
  valuation add?". One names which tickers exceeded constant labels, the other describes the scorecard method. The rule
  was already built and measured, and nothing was changed because of it.
- The outcome files of the 368 changed weeks were re-scored unread. The index, T's series table, its FINDINGS tables and
  its `DIAGNOSTICS.md` were regenerated unread, and the FINDINGS note names the change.
- The hindsight tables in `extended_checks.md` were not recomputed, and their notes now say so.

**VZ's anchor and T's perimeter (decision 6), 2026-12-22:**
- The owner chose from the class and tier counts in the decision text and the ledgers; no outcome was consulted. Both
  changes reproduced the review's measurements (87 states and 82 tiers; 6 states and 21 tiers) before anything else was
  written.
- The VZ spin-off counts were measured on class and tier only. The owner then applied the rule to VZ from those counts,
  and the rebuild reproduced them (16 states, 13 tiers). The five recast quotes were checked word for word
  against hash-verified copies of the filings, as the review's earlier VZ quotes were.
- `extended_checks.md` was read only through a filter that hides its hindsight sections.
- The outcome files of VZ's 255 and T's 243 changed weeks, then VZ's 644 for the spin-off rule, were re-scored unread. The index, both series tables, their
  FINDINGS tables and their `DIAGNOSTICS.md` were regenerated unread, and the FINDINGS notes name the change.
- The hindsight tables in `extended_checks.md` were not recomputed, and their notes now say so.

**Training exports (decision 7), 2026-12-22:**
- The owner chose from the decision text; no outcome was consulted. The lines to mark were read from the second
  review's engine and builder changes (each series' freeze commit to 130ed64f53) and from the ledgers' lists, never by
  comparing reports with returns.
- The staged `model.py` files gained comment lines only: every report reproduced byte for byte, every `analysis.json`
  apart from its build date, and each builder reproduced the marked model on a sample week. No outcome was re-scored
  and no hindsight file changed.
- The export copies each `outcome.json` unread, as the label. The test exports were written outside the repository.

**Residual risk:** every reviewer is a model that knows what happened after 2008. The protection is the rule-based
justification for each change and the measured counts above, not ignorance.

## Not done

- **EA:**
  - The EA sensitivity table in `extended_checks.md` was not re-run. The recent EA price source (Stock Analysis)
    answered 403, and the section says so.
  - EA dates from 2021-08-04 kept their staged market blocks. This method was byte-identical on 657 earlier dates.
- **VZ:** `gen_vz.py` was updated but not re-run, because that needs the full EDGAR download. `VZ.json` was patched to
  the same layout, and its 10 new quotes were checked word for word. Decision 6 changed only the builder, so no fact was
  regenerated. The spin-off rule added dated `recasts` to the three distribution records, patched by hand in the same
  layout that `gen_vz.py` now emits.
- **T:** for decision 4, `gen_t.py` was re-run on a fresh SEC download without its dividend step, because AT&T's
  investor-relations dividend page now answers 403. Every fact outside the dividend records matched, apart from the
  intended FY2008 fields; the dividend records were carried over unchanged.
- **r3 and r4 on the other series:** only TTWO and EA use r3's rule, and only TTWO, EA and DTEGY use r4. Re-running
  the others is an owner decision.
- **EA under r3 and r4:** EA's replay, sensitivity and diagnostics were not re-run, because the recent prices answer 403.
  The rebuild reused each date's staged market block and asserted that its market inputs were unchanged. Under r4 the
  194 dropped weeks were checked a different way: each raises the cap before any price is read, and the set equals the
  weeks whose committed model carried an anchor over two years old.
- **Decision 7:** the TTWO goodwill add-back note that the second review added to the builder prints on no current week,
  so nothing marks it. The export keeps SOURCES whole, so release ids cited only by stripped lines (VZ's earlier wireless
  quarters) stay in the export's source list.
- **Price caches:** the ignored price caches were refreshed during the review, so the fingerprints in
  `extended_checks.md` no longer match the local files. Replays rebuilt every unchanged model byte for byte from the
  refreshed files.
