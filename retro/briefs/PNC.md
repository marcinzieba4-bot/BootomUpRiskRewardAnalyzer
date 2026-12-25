Find newest code. Do retrospective analysis for PNC (PNC Financial Services), 2008-2009. Same rules as before.

Notes from the coordinating session (session_01XUZFMmdg6TZRBnKDMYcJis). The owner asked there for the stocks the history lacks ("in 2008 there should be other stocks set than we are having now") and for sessions that generate their analyses. The coordinator took them from the holdings lists the SPDR S&P 500 ETF Trust filed with the SEC: the 50 largest holdings at 30 September 2007, 2009, 2013, 2017 or 2021 that the repository lacked were built first (GE, DIS, AIG, HPQ, MDT, CVS, USB, FNMA); these are the next, among the 100 largest at one of those dates and still priced by Yahoo (MET, BNY, PNC, EBAY, BIIB, APA, FDX, TRV; see retro/HISTORICAL_UNIVERSE.md). That list is how the ticker was chosen and nothing more: no weight, rank or holding of it enters a model. The work is split by years, at the same quality as the existing series; the coordinator starts the range sessions and merges their branches.

BASE
- The newest code is claude/practical-bohr-alyc6t, checked out here: the default branch claude/worst-case-valuation-analysis-5owe6 at 4cb65d5236 with GE, DIS, AIG, HPQ, MDT, CVS, USB and FNMA merged in (185 stocks, merged and checked) plus reserved places for the eight new ones. Build on it. Don't merge other branches in and don't open a pull request; the coordinator merges.
- The checkout is sparse: retro/, data/, scripts/, reports/, routines/ and staging/retrospective/PNC/. Read any other path with `git show HEAD:<path>`; don't widen the checkout.
- Read CLAUDE.md, then in retro/README.md only the sections you need (it is over 10 MB; find lines with grep -n "^##* " and read by line range): "The one rule", "Retro method r2", "Adding dates (the per-year procedure)" including "A new ticker", then the method parts of the precedents below. Ticker notes are in retro/TICKERS.md, one paragraph per ticker; don't load that file whole either.

TICKER
- PNC is a new ticker, the hundred-and-ninetieth.
- The PNC Financial Services Group, Inc., NYSE: PNC, SEC CIK 0000713676. SEC served edgar.py's generic client name on 2026-12-25 (data.sec.gov and www.sec.gov answered). The fiscal year is the calendar year. Prices: Yahoo PNC, with no split booked.
- The window holds restatements of 2001-2002 and, in 2006, a very large gain when an asset manager it controlled merged and left the consolidated accounts (test 2006 with the AAPL FY2002 test's logic for one-off gains, every year on its own report; the stake stays as an equity investment: that company is another ticker and its facts are not PNC's). Banks bought in 2007 and a much larger one on 2008-12-31 (shares and government preferred stock issued, conforming provision): each from the filing that makes it public. There is no EPS guide in numbers; outlook words and percentage ranges for revenue or expenses are read by the existing rules.
- Net interest margin, net charge-offs and non-performing assets, the provision, loans and deposits, fee revenue, the efficiency ratio and capital ratios are published every quarter: decide by the existing rules which are signals.
- Precedents for method encodings: USB, WFC, JPM, BAC and C first (banks through the crisis, provisions, government capital, dividend cuts), then SCHW and MS. For set-ups: HAL, ENI and TGT (recent new tickers: fact sheet, generator, builder, engine template, firewall entries, controls). Their facts are not PNC's.
- These notes come from a session that knows later years: treat them as pointers to check in the filings, never as a source for a model or a fact.
- Look for guided figures in the filings themselves; a conference call that is not filed or published is not a source.
- A guide of consolidated net income in currency sets current-FY EPS over the release's diluted shares (the KMI, OKE, TRGP, VMC and IBE rule; minorities not stated in the guide are not deducted, the VST rule). Guides in another form (EBIT, sales growth, cash flow) are text.
- Prove early that Yahoo's series is the priced share for the whole window: compare closes with prices printed in the annual reports for each stretch, not only for the range. If that fails, or if the rules or missing documents would refuse more than about 30 dates that could be priced (a new listing's loss years aside), message me with the evidence before you settle for it, and go on by the rules meanwhile.
- Never use another ticker's facts, outcomes or findings (CLAUDE.md, "Tickers are separate").
- Use figures as published and the existing rules for distorted or loss years, one-offs and discontinued operations. If the rules leave too few usable years for a date, refuse it and say so.
- Range: weekly dates from 2008-01-04 to 2009-12-31. Later ranges (2010-2013, 2014-2017, 2018-2021, 2022-2026) come in later sessions, so leave the fact sheet and generator ready to extend.

FILES (7 other sessions edit the shared files at the same time)
- Your own: retro/facts/PNC.json, retro/generators/pnc/, retro/build_pnc.py, retro/templates/pnc_engine.py.tmpl, staging/retrospective/PNC/.
- retro/README.md: replace only the placeholder comment inside the "## PNC (" section, and extend that heading with the range. Keep the "<!-- end of PNC -->" line.
- retro/TICKERS.md: replace only the line between the "PNC notes" markers: at most 11 lines, details in the README. Add nothing to CLAUDE.md.
- retro/tools/firewall.py: the usage line and the OUTDIR entry for PNC are already there. Put your PLANT entry between the "<PNC plant>" and "</PNC plant>" comments, a GUIDE_PLANT entry (if the builder reads guides) between the "<PNC guide plant>" comments, and your `if TICKER == "PNC":` block between the "<PNC firewall block>" comments. Keep the comment lines, and touch nothing else in the file.
- retro/taxonomy_eras.json: add your anachronism entries directly after the entry whose term is "Kombiglyze" (not at the end of the list), and change nothing else. Every new term is scanned against all tickers, so check with `git grep -lF "<term>" HEAD -- 'staging/retrospective/*/20*/model.py'` that no earlier model holds it before its first_seen date.
- Change no other ticker's text and no shared decision rule. If shared code seems wrong, message me first.
- Don't commit staging/retrospective/index.json: run `git checkout -- staging/retrospective/index.json` before each commit and each firewall run. The coordinator rebuilds it. Don't commit downloaded filings or PDFs.

RUNNING
- `python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/PNC/20*/ --no-index` takes many folders in one call; so does `outcome`. Cache the price files (PNC, ^GSPC, SPY) with one single run and one single outcome before any parallel part: parallel first downloads corrupt retro/.cache.
- Split long test runs into 3-4 parallel parts. Wait for them in the foreground, a few minutes at a time, and don't end your turn while one runs: a session that waits in the background looks idle and may be closed. One firewall run at a time, with no git command or other test beside it.
- Use edgar.py's default generic client name; never put the owner's email in a request header. On HTTP 429 pause and retry.
- The 2026 analyses in the repository (data/business_profiles.json; reports/; scripts/quality_classify.py's profiles; any signal model in the root) are never inputs.
- Read filings in short, targeted excerpts and let scripts extract and assert the figures; don't print long filing tables.
- Commit and push after each step (first facts, set-up, build, validation, README section, firewall result, then outcomes and findings). Use this session's own Claude-Session link in commit trailers.

ALSO
- Let each vintage's sentences and the engine template's comments (copied into every model) speak only for reports public on the date: no "from the later 10-K", no hint of a later restatement, sale, split or name. A sentence about a run of reports ends at the vintage's own year ("no 10-K to date", not "no 10-K of FY2006-FY2008" in a 2008 model), and a quotation names the report it comes from, not the newest fiscal-year label that a Q4 release moves on. 1,715 older models had to be corrected for this; leak_scan and forward_refs don't catch it, and the older templates you copy may still carry such sentences, so read a few models of each vintage by eye.
- In the loop where a Q4 release extends the annual history, a year older than the vintage's ten years must stay out: test `a["fy"] > max(reported(h))`, not only "not in the history".
- Only days to the last complete week are built, and validation outputs that change only in the "generated" day stamp are not committed.
- Outcomes use completed closes only: a price cache written while the market is open holds an unfinished bar of that day. Drop it from the cache before scoring dates whose windows are still open.
- Before the last commit, list the date folders that do not hold exactly the four files of the others, and explain or remove your own stray ones. Never run two firewall cutoffs in one checkout at the same time: they pollute the price cache.

FINISHING
- No one is watching live. Where a judgement call is needed, follow CLAUDE.md and the README, decide, and disclose it in the README section with the number of classes it moves. Stop only if the owner truly has to decide, and say why.
- Run leak_scan with --show 9999 and read every hit. Compute outcomes only after the models, README section and firewall result are committed. Then write SERIES.md and FINDINGS.md (hindsight labels, never inputs).
- When everything is committed and pushed, the LAST commit's subject must contain DONE in capitals ("PNC 2008-2009 DONE: ..."); use that word in no other subject. If you must stop early, push what you have with "DONE (stopped)" in the last subject and the reason in its body.
- Then send the coordinating session (session_01XUZFMmdg6TZRBnKDMYcJis) one short message with send_message: branch, last commit, first and last date built, dates refused, class counts, checks passed or failed, whether all is pushed, and notes for the session that builds the next range.
- End with a short summary of the same, plus the judgement calls that could carry hindsight.
