# XEL (Xcel Energy Inc.): notes for the sessions that finish the series

Temporary file of the coordinating session session_01XUZFMj4sa6tAsR1jb1heXM; it leaves the repository before the merge. The owner asked there on
2026-12-23 to "Finish XEL": 2014-2017 (built, not written up), 2018-2021 and 2022-2026, by the same rules and at the same quality as the other
tickers (MU was named). Read retro/briefs/LATER_RANGES.md first; this file adds to it.

STATE. 522 dates, 2008-01-04 to 2017-12-29. The 208 models of 2014-2017 come from an earlier session (branch claude/xel-retro-2014-2017,
e580cb6e85) and are merged here: every model of the series rebuilds byte for byte, all 208 pass retro_tool run, 0 forward references, no
leak-scan hit from 2014 on. All 208 read RICH. Missing for 2014-2017: the README part, the ticker note, outcomes, SERIES.md, findings.
An automatic safety check stopped that session twice, the second time while it wrote the README part.

IF A SAFETY CHECK STOPS YOU: do not produce that content again, reworded or split up. Commit and push what is finished, message the
coordinator which step was stopped, and go on only with steps that don't need it.

PLACES. The shared files hold a comment line for each range; replace only your own:
- retro/README.md, end of the XEL section: `<!-- XEL RANGE part goes here -->`; the section ends at `<!-- end of XEL -->` (keep it). Leave the
  "## XEL (" heading as it is; the coordinator updates it.
- retro/TICKERS.md: `<!-- XEL RANGE notes go here -->`, at most 6 lines, indented like the paragraph above it.
- staging/retrospective/XEL/FINDINGS.md: `<!-- XEL RANGE findings go here -->`; only the last range's session fills "all years".
- retro/tools/firewall.py: the usage lines, PLANT entry and `if TICKER == "XEL":` block of XEL exist; change only those.

METHOD (as set in 2008-2017; README, "XEL"). Diluted EPS from continuing operations, each year from the latest filing that reports it; the
company's ongoing EPS for a year whose reconciling items are all one-offs, tested year by year on its own Q4 release or 10-K; the "ongoing
earnings guidance" midpoint as the current-year EPS; no revenue or margin guide so far. Every live theme needs the vintage's own reading of its
10-K (`theme_reads`). Every earnings 8-K from January 2014 was accepted after the close and counts from the next trading day: check each
one's acceptance time, don't assume it. The listing moved to Nasdaq on 2018-01-02 (8-K of 2017-12-19): name each date's exchange as the filings
of that day do.

TO CHECK IN THE FILINGS, each by the existing rules and only from the day a filing makes it public (a list of subjects, not of answers): the tax
act of December 2017 in the Q4 2017 release; rate-case and refund items; new or renamed guidance measures and long-term growth ranges; equity
issues and at-the-market programmes; dividends; plant retirements and write-downs; wildfire and other litigation charges and how the
company treats them in ongoing EPS; workforce charges; recast or renamed segments. The anachronism list already holds "Steel for Fuel", "Rush Creek",
"Marshall Fire" and "Smokehouse Creek": each may be named only from its first filing on, so lift it by the existing mechanism, not by hand.

SPEED. Split long runs into 3-4 parallel parts where the brief allows it (never two firewall runs at once, nothing beside a firewall run). Skip no
check for speed.
