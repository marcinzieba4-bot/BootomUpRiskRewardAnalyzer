Find newest code. Do retrospective analysis for AMZN (Amazon), 2008-2009. Same rules as before.

Notes from the coordinating session (session_01XUZFMjDXUJ2hFYyFgeHeq9). The owner asked there for "TSLA,HD,MCD,ABNB,AMZN,HLT,BKNG,CMG", split by years, at the same quality as the existing series (MU was named), to be merged into the repository; it starts the range sessions and merges their branches.

BASE
- The newest code is claude/amazing-davinci-w7667s, checked out here: the collection branch claude/peaceful-feynman-bldrsl at d806c81435 (140 stocks, merged and checked) plus reserved places for the eight new ones. Build on it. Don't merge other branches in and don't open a pull request; the coordinator merges.
- The checkout is sparse: retro/, data/, scripts/, reports/, routines/ and staging/retrospective/AMZN/. Read any other path with `git show HEAD:<path>`; don't widen the checkout.
- Read CLAUDE.md, then in retro/README.md only the sections you need (it is over 10 MB; find lines with grep -n "^##* " and read by line range): "The one rule", "Retro method r2", "Adding dates (the per-year procedure)" including "A new ticker", then the method parts of the precedents below. Ticker notes are in retro/TICKERS.md, one paragraph per ticker; don't load that file whole either.

TICKER
- AMZN is a new ticker, the hundred-and-forty-fifth. Amazon.com, Inc., SEC CIK 0001018724. SEC served edgar.py's generic client name on 2026-12-23 (data.sec.gov answered for this CIK, www.sec.gov served EDGAR pages).
- Amazon.com, Inc., Nasdaq: AMZN. Prices: Yahoo AMZN. Yahoo books splits on 1998-06-02 (2:1), 1999-01-05 (3:1) and 1999-09-02 (2:1), inside the ten-year window for early dates (split records for figures printed before them), and one factor after this range (2022-06-06). A later factor only scales Yahoo's series back to the price as traded: undo it by the existing rule (NOV, AZN, LMT, NFLX), let no model or fact mention it, and prove the closes against the price tables in the 10-Ks.
- The early years of the window are losses and at least one later year holds large tax benefits: apply the existing rules (loss years, the AAPL FY2002 test and its mirror) to each year on its own filing, and say which year the history and the P/E window start with (the NFLX, AMD, CRM and MU precedents: an excluded year inside a short history). The company reports GAAP and shows figures that exclude stock-based compensation, which recurs: those are not an EPS basis.
- The quarterly release (8-K, after the close) guides next-quarter net sales and operating income in dollars, with the currency effect in words or basis points. Net sales growth is also given without currency effects. There is no dividend. CLOUD needs a reading from the company's own words once it is live, in a later range: the company sells the service.
- Precedents for method encodings: NFLX first (loss years, dollar guides in the release, no dividend, later splits), then GOOG and CRM (internet and cloud), WMT, COST and TGT (retail signals), then HAL, COST and TGT (recent new-ticker set-ups: fact sheet, generator, builder, engine template, firewall entries, controls). Their facts are not AMZN's.
- These notes come from a session that knows later years: treat them as pointers to check in the filings, never as a source for a model or a fact.
- Look for guided figures in the filings themselves; a conference call that is not filed or published is not a source.
- Never use another ticker's facts, outcomes or findings (CLAUDE.md, "Tickers are separate").
- Use figures as published and the existing rules for distorted or loss years, one-offs and discontinued operations. If the rules leave too few usable years for a date, refuse it and say so.
- Range: weekly dates from 2008-01-04 to 2009-12-31. Later ranges (2010-2013, 2014-2017, 2018-2021, 2022-2026) come in later sessions, so leave the fact sheet and generator ready to extend.

FILES (seven other sessions edit the shared files at the same time)
- Your own: retro/facts/AMZN.json, retro/generators/amzn/, retro/build_amzn.py, retro/templates/amzn_engine.py.tmpl, staging/retrospective/AMZN/.
- retro/README.md: replace only the placeholder comment inside the "## AMZN (" section, and extend that heading with the range. Keep the "<!-- end of AMZN -->" line.
- retro/TICKERS.md: replace only the line between the "AMZN notes" markers: at most 11 lines, details in the README. Add nothing to CLAUDE.md.
- retro/tools/firewall.py: the usage line and the OUTDIR entry for AMZN are already there. Put your PLANT entry between the "<AMZN plant>" and "</AMZN plant>" comments, a GUIDE_PLANT entry (if the builder reads guides) between the "<AMZN guide plant>" comments, and your `if TICKER == "AMZN":` block between the "<AMZN firewall block>" comments. Keep the comment lines, and touch nothing else in the file: eight branches merge into it.
- retro/taxonomy_eras.json: add your anachronism entries directly after the entry whose term is "Trifecta" (not at the end of the list), and change nothing else. Every new term is scanned against all tickers, so check with `git grep -lF "<term>" HEAD -- 'staging/retrospective/*/20*/model.py'` that no earlier model holds it before its first_seen date.
- Change no other ticker's text and no shared decision rule. If shared code seems wrong, message me first.
- Don't commit staging/retrospective/index.json: run `git checkout -- staging/retrospective/index.json` before each commit and each firewall run. The coordinator rebuilds it. Don't commit downloaded filings or PDFs.

RUNNING
- `python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/AMZN/20*/ --no-index` takes many folders in one call; so does `outcome`. Cache the price files (AMZN, ^GSPC, SPY) with one single run and one single outcome before any parallel part: parallel first downloads corrupt retro/.cache.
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

FINISHING
- No one is watching live. Where a judgement call is needed, follow CLAUDE.md and the README, decide, and disclose it in the README section with the number of classes it moves. Stop only if the owner truly has to decide, and say why.
- Run leak_scan with --show 9999 and read every hit. Compute outcomes only after the models, README section and firewall result are committed. Then write SERIES.md and FINDINGS.md (hindsight labels, never inputs).
- When everything is committed and pushed, the LAST commit's subject must contain DONE in capitals ("AMZN 2008-2009 DONE: ..."); use that word in no other subject. If you must stop early, push what you have with "DONE (stopped)" in the last subject and the reason in its body.
- Then send the coordinating session (session_01XUZFMjDXUJ2hFYyFgeHeq9) one short message with send_message: branch, last commit, first and last date built, dates refused, class counts, checks passed or failed, whether all is pushed, and notes for the session that builds the next range.
- End with a short summary of the same, plus the judgement calls that could carry hindsight.
