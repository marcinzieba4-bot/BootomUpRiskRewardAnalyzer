Find newest code. Do retrospective analysis for TXN (Texas Instruments), 2008-2009. Same rules as before.

Notes from the coordinating session (session_01XUZFMhsRy4f8rMax7qenU6). The owner asked there for "QCOM, TXN, PLTR, MRVL, ASML", split by years, at the same quality as the existing series (MU was named), to be merged into the repository; it starts the range sessions and merges their branches.

BASE
- The newest code is claude/funny-galileo-x5owzh, checked out here: the default branch claude/worst-case-valuation-analysis-5owe6 at 1e9843b65c (172 stocks, merged and checked) plus reserved places for the five new ones. Build on it. Don't merge other branches in and don't open a pull request; the coordinator merges.
- The checkout is sparse: retro/, data/, scripts/, reports/, routines/ and staging/retrospective/TXN/. Read any other path with `git show HEAD:<path>`; don't widen the checkout.
- Read CLAUDE.md, then in retro/README.md only the sections you need (it is over 10 MB; find lines with grep -n "^##* " and read by line range): "The one rule", "Retro method r2", "Adding dates (the per-year procedure)" including "A new ticker", then the method parts of the precedents below. Ticker notes are in retro/TICKERS.md, one paragraph per ticker; don't load that file whole either.

TICKER
- TXN is a new ticker, the hundred-and-seventy-sixth.
- Texas Instruments Incorporated, SEC CIK 0000097476. SEC served edgar.py's generic client name on 2026-12-24 (data.sec.gov answered for this CIK). In this range the shares trade on the New York Stock Exchange as TXN: each model prints the exchange of its own date, from the filings. The fiscal year is the calendar year. Prices: Yahoo TXN. Yahoo books splits inside the ten-year window on 1999-08-17 (2:1) and 2000-05-23 (2:1): split records for per-share figures printed before them (the 2:1 of 1997-11-24 lies before it). No factor follows.
- 2001 and 2002 look like loss years inside the window: apply the existing rules for loss years, one-offs and the anchor to each year on its own report. The Sensors & Controls business was sold in 2006 (discontinued operations with a large gain): continuing operations where the filings report them, each year from the latest filing public on the date.
- The releases guide the next quarter in ranges (revenue and EPS at GAAP), and a mid-quarter 8-K (item 7.01, around the tenth of March, June, September and December) narrows them: read every 8-K, not only the quarterly results. Late 2008 and 2009 bring restructuring charges: the company states their effect per share. Yearly guidance is limited to items such as R&D, capital spending, depreciation and the tax rate (text).
- Orders, book-to-bill, segment revenue (segments were recast inside or near this range: find the filing and its day), gross margin, inventory days and buybacks are published every quarter: decide by the existing rules which are signals. Dividends are paid every quarter through the whole window and rise in this range: each increase from the filing that announces it.
- Precedents for method encodings: MU first (a cyclical chip company, loss years, the quality the owner named), then INTC (guides, large chip maker, buybacks), LRCX, AMD, NVDA and CAT (orders). For set-ups: HAL, ENI and TGT (recent new tickers: fact sheet, generator, builder, engine template, firewall entries, controls). Their facts are not TXN's.
- These notes come from a session that knows later years: treat them as pointers to check in the filings, never as a source for a model or a fact.
- Look for guided figures in the filings themselves; a conference call that is not filed or published is not a source.
- A guide of consolidated net income in currency sets current-FY EPS over the release's diluted shares (the KMI, OKE, TRGP, VMC and IBE rule; minorities not stated in the guide are not deducted, the VST rule). Guides in another form (EBIT, sales growth, cash flow) are text.
- Prove early that Yahoo's series is the priced share for the whole window: compare closes with prices printed in the annual reports for each stretch, not only for the range. If that fails, or if the rules or missing documents would refuse more than about 30 dates that could be priced (a new listing's loss years aside), message me with the evidence before you settle for it, and go on by the rules meanwhile.
- Never use another ticker's facts, outcomes or findings (CLAUDE.md, "Tickers are separate").
- Use figures as published and the existing rules for distorted or loss years, one-offs and discontinued operations. If the rules leave too few usable years for a date, refuse it and say so.
- Range: weekly dates from 2008-01-04 to 2009-12-31. Later ranges (2010-2013, 2014-2017, 2018-2021, 2022-2026) come in later sessions, so leave the fact sheet and generator ready to extend.

FILES (4 other sessions edit the shared files at the same time)
- Your own: retro/facts/TXN.json, retro/generators/txn/, retro/build_txn.py, retro/templates/txn_engine.py.tmpl, staging/retrospective/TXN/.
- retro/README.md: replace only the placeholder comment inside the "## TXN (" section, and extend that heading with the range. Keep the "<!-- end of TXN -->" line.
- retro/TICKERS.md: replace only the line between the "TXN notes" markers: at most 11 lines, details in the README. Add nothing to CLAUDE.md.
- retro/tools/firewall.py: the usage line and the OUTDIR entry for TXN are already there. Put your PLANT entry between the "<TXN plant>" and "</TXN plant>" comments, a GUIDE_PLANT entry (if the builder reads guides) between the "<TXN guide plant>" comments, and your `if TICKER == "TXN":` block between the "<TXN firewall block>" comments. Keep the comment lines, and touch nothing else in the file.
- retro/taxonomy_eras.json: add your anachronism entries directly after the entry whose term is "NVLink" (not at the end of the list), and change nothing else. Every new term is scanned against all tickers, so check with `git grep -lF "<term>" HEAD -- 'staging/retrospective/*/20*/model.py'` that no earlier model holds it before its first_seen date.
- Change no other ticker's text and no shared decision rule. If shared code seems wrong, message me first.
- Don't commit staging/retrospective/index.json: run `git checkout -- staging/retrospective/index.json` before each commit and each firewall run. The coordinator rebuilds it. Don't commit downloaded filings or PDFs.

RUNNING
- `python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/TXN/20*/ --no-index` takes many folders in one call; so does `outcome`. Cache the price files (TXN, ^GSPC, SPY) with one single run and one single outcome before any parallel part: parallel first downloads corrupt retro/.cache.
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
- When everything is committed and pushed, the LAST commit's subject must contain DONE in capitals ("TXN 2008-2009 DONE: ..."); use that word in no other subject. If you must stop early, push what you have with "DONE (stopped)" in the last subject and the reason in its body.
- Then send the coordinating session (session_01XUZFMhsRy4f8rMax7qenU6) one short message with send_message: branch, last commit, first and last date built, dates refused, class counts, checks passed or failed, whether all is pushed, and notes for the session that builds the next range.
- End with a short summary of the same, plus the judgement calls that could carry hindsight.
