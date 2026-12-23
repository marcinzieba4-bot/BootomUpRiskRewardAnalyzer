Find newest code. Do retrospective analysis for TDG (TransDigm), 2008-2009. Same rules as before.

Notes from the coordinating session (session_01XUZFMiYafPFa3Qa6CJ9EdW). The owner asked there for "DE,UBER,DSV,FER,EMR,TDG,PH,TT,GEV", split by years, at the same quality as the existing series (MU was named), to be merged into the repository; it starts the range sessions and merges their branches.

BASE
- The newest code is claude/relaxed-faraday-qj3vi4, checked out here: the collection branch claude/peaceful-feynman-bldrsl at dafb92a214 (148 stocks, merged and checked) plus reserved places for the nine new ones. Build on it. Don't merge other branches in and don't open a pull request; the coordinator merges.
- The checkout is sparse: retro/, data/, scripts/, reports/, routines/ and staging/retrospective/TDG/. Read any other path with `git show HEAD:<path>`; don't widen the checkout.
- Read CLAUDE.md, then in retro/README.md only the sections you need (it is over 10 MB; find lines with grep -n "^##* " and read by line range): "The one rule", "Retro method r2", "Adding dates (the per-year procedure)" including "A new ticker", then the method parts of the precedents below. Ticker notes are in retro/TICKERS.md, one paragraph per ticker; don't load that file whole either.

TICKER
- TDG is a new ticker, the hundred-and-fifty-fourth. TransDigm Group Incorporated, SEC CIK 0001260221. SEC served edgar.py's generic client name on 2026-12-23 (data.sec.gov answered for this CIK).
- TransDigm Group Incorporated, NYSE: TDG. Prices: Yahoo TDG, whose series starts on 2006-03-15, the listing: the window runs from there (method r2, 'A listing inside the window'). No split since. EDGAR's former name is TD HOLDING CORP (to 2005-12-20). The fiscal year ends on 30 September.
- The prospectus and the 10-Ks print the registrant's own figures from before the listing, across a change of owner in 2003 (predecessor and successor periods): apply the existing rules (loss years, one-offs, a listing inside the window, a short history and its bounds) to each year on its own filing, and say which year the history starts with. TransDigm Inc., the subsidiary, is another registrant.
- The company publishes 'adjusted' EPS that also removes stock-based compensation and deal costs, which recur: decide the EPS basis by the existing rules (AVGO, PFE, V, NFLX, MRNA) before any model is built.
- Yahoo lists a special dividend of $7.65 on 2009-10-14: it enters only from the company's announcement, it is not a regular dividend (the COST special-dividend rule), and dividend equivalents paid on options can lower EPS under the two-class method: read how the 10-K reports it. Debt is high by design: show it as published.
- Guides for sales, EBITDA As Defined and EPS for the fiscal year are in the releases. Precedents for method encodings: AVGO, MA and V first (a listing inside the window, a short history), then LMT and HON (aerospace, defence and commercial aftermarket), COST (special dividends), then HAL, COST and TGT (recent new-ticker set-ups: fact sheet, generator, builder, engine template, firewall entries, controls). Their facts are not TDG's.
- These notes come from a session that knows later years: treat them as pointers to check in the filings, never as a source for a model or a fact.
- Look for guided figures in the filings themselves; a conference call that is not filed or published is not a source.
- Never use another ticker's facts, outcomes or findings (CLAUDE.md, "Tickers are separate").
- Use figures as published and the existing rules for distorted or loss years, one-offs and discontinued operations. If the rules leave too few usable years for a date, refuse it and say so.
- Range: weekly dates from 2008-01-04 to 2009-12-31. Later ranges (2010-2013, 2014-2017, 2018-2021, 2022-2026) come in later sessions, so leave the fact sheet and generator ready to extend.

FILES (eight other sessions edit the shared files at the same time)
- Your own: retro/facts/TDG.json, retro/generators/tdg/, retro/build_tdg.py, retro/templates/tdg_engine.py.tmpl, staging/retrospective/TDG/.
- retro/README.md: replace only the placeholder comment inside the "## TDG (" section, and extend that heading with the range. Keep the "<!-- end of TDG -->" line.
- retro/TICKERS.md: replace only the line between the "TDG notes" markers: at most 11 lines, details in the README. Add nothing to CLAUDE.md.
- retro/tools/firewall.py: the usage line and the OUTDIR entry for TDG are already there. Put your PLANT entry between the "<TDG plant>" and "</TDG plant>" comments, a GUIDE_PLANT entry (if the builder reads guides) between the "<TDG guide plant>" comments, and your `if TICKER == "TDG":` block between the "<TDG firewall block>" comments. Keep the comment lines, and touch nothing else in the file: nine branches merge into it.
- retro/taxonomy_eras.json: add your anachronism entries directly after the entry whose term is "Power Innovation" (not at the end of the list), and change nothing else. Every new term is scanned against all tickers, so check with `git grep -lF "<term>" HEAD -- 'staging/retrospective/*/20*/model.py'` that no earlier model holds it before its first_seen date.
- Change no other ticker's text and no shared decision rule. If shared code seems wrong, message me first.
- Don't commit staging/retrospective/index.json: run `git checkout -- staging/retrospective/index.json` before each commit and each firewall run. The coordinator rebuilds it. Don't commit downloaded filings or PDFs.

RUNNING
- `python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/TDG/20*/ --no-index` takes many folders in one call; so does `outcome`. Cache the price files (TDG, ^GSPC, SPY) with one single run and one single outcome before any parallel part: parallel first downloads corrupt retro/.cache.
- Split long test runs into 3-4 parallel parts. Wait for them in the foreground, a few minutes at a time, and don't end your turn while one runs: a session that waits in the background looks idle and may be closed. One firewall run at a time, with no git command or other test beside it.
- Use edgar.py's default generic client name; never put the owner's email in a request header. On HTTP 429 pause and retry.
- The 2026 analyses in the repository (data/business_profiles.json; reports/; scripts/quality_classify.py's profiles; any signal model in the root) are never inputs.
- Read filings in short, targeted excerpts and let scripts extract and assert the figures; don't print long filing tables.
- Commit and push after each step (first facts, set-up, build, validation, README section, firewall result, then outcomes and findings). Use this session's own Claude-Session link in commit trailers.

ALSO
- Let each vintage's sentences and the engine template's comments (copied into every model) speak only for reports public on the date: no "from the later 10-K", no hint of a later restatement, sale, split or name. A sentence about a run of reports ends at the vintage's own year ("no 10-K to date", not "no 10-K of FY2006-FY2008" in a 2008 model), and a quotation names the report it comes from, not the newest fiscal-year label that a Q4 release moves on. 1,715 older models had to be corrected for this; leak_scan and forward_refs don't catch it, and the older templates you copy may still carry such sentences, so read a few models of each vintage by eye.
- In the loop where a Q4 release extends the annual history, a year older than the vintage's ten years must stay out: test `a["fy"] > max(reported(h))`, not only "not in the history".
- Only days to the last complete week are built, and validation outputs that change only in the "generated" day stamp are not committed.
- A rebuild across the seam between two ranges can leave a stray `model.py` in a date folder (that happened in the last batch): before the last commit, list the date folders that do not hold exactly the four files of the others, and explain or remove your own stray ones. Never run two firewall cutoffs in one checkout at the same time: they pollute the price cache.
- Outcomes use completed closes only: a price cache written while the market is open holds an unfinished bar of that day. Drop it from the cache before scoring dates whose windows are still open.

FINISHING
- No one is watching live. Where a judgement call is needed, follow CLAUDE.md and the README, decide, and disclose it in the README section with the number of classes it moves. Stop only if the owner truly has to decide, and say why.
- Run leak_scan with --show 9999 and read every hit. Compute outcomes only after the models, README section and firewall result are committed. Then write SERIES.md and FINDINGS.md (hindsight labels, never inputs).
- When everything is committed and pushed, the LAST commit's subject must contain DONE in capitals ("TDG 2008-2009 DONE: ..."); use that word in no other subject. If you must stop early, push what you have with "DONE (stopped)" in the last subject and the reason in its body.
- Then send the coordinating session (session_01XUZFMiYafPFa3Qa6CJ9EdW) one short message with send_message: branch, last commit, first and last date built, dates refused, class counts, checks passed or failed, whether all is pushed, and notes for the session that builds the next range.
- End with a short summary of the same, plus the judgement calls that could carry hindsight.
