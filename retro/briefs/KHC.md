Find newest code. Do retrospective analysis for KHC (Kraft Heinz), 2008-2017. Same rules as before.

Notes from the coordinating session (session_01XUZFMj4sa6tAsR1jb1heXM). The owner asked there for "COST,KO,KMB,CL,KHC,TGT,MO,MDLZ,OR", split by years, at the same quality as the existing series (MU was named), to be merged into the repository; it starts the range sessions and merges their branches.

BASE
- The newest code is claude/peaceful-davinci-c5bicu, checked out here (6ca2108c74 or later): 123 tickers, merged and checked, with reserved places for the nine new ones. Build on it. Don't merge other branches in and don't open a pull request; the coordinator merges.
- The checkout is sparse: retro/, data/, scripts/, reports/, routines/ and staging/retrospective/KHC/. Read any other path with `git show HEAD:<path>`; don't widen the checkout.
- Read CLAUDE.md, then in retro/README.md only the sections you need (it is over 9 MB; find lines with grep -n "^##* " and read by line range): "The one rule", "Retro method r2", "Adding dates (the per-year procedure)" including "A new ticker", then the method parts of the precedents below. Ticker notes are in retro/TICKERS.md, one paragraph per ticker; don't load that file whole either.

TICKER
- KHC is a new ticker, the hundred-and-twenty-eighth: The Kraft Heinz Company, SEC CIK 0001637459, Nasdaq. Prices: Yahoo KHC, first close 2015-07-06.
- The owner asked for every year from 2008. The stock lists on 2015-07-06, the first trading day after H.J. Heinz Holding and Kraft Foods Group merged, so every date before it is refused. Kraft Foods Inc. (KFT, later MDLZ), Kraft Foods Group (KRFT) and the old H.J. Heinz Company (HNZ) are other listings: don't graft their prices or earnings on. Record the refusal the way KMI, CTVA, PSX, DOW and PYPL do.
- From the listing, build the series from the first weekly date on which the frozen method has a usable history (the "listing inside the window" and "history too short to measure a rule" rules), to the last week of 2017. FY2015 has a loss to common shareholders after the preferred dividends and deemed dividends, split accounting periods (successor and predecessor) and pro forma figures: decide by the existing rules (ABBV's pro forma decision, PYPL, DOW and CTVA) whether any published figure can anchor it, before any model is built. The FY2017 result carries the December 2017 tax law; its release comes in 2018, outside this range.
- Say in the README which dates are refused, why, and what the first buildable date is.
- Precedents for method encodings: PYPL, DOW, CTVA, KMI and PSX (series from a listing), PEP and PG (packaged food and household goods), then MRK, JNJ and DVN (recent new-ticker set-ups: fact sheet, generator, builder, engine template, firewall entries, controls).
- Never use another ticker's facts, outcomes or findings (CLAUDE.md, "Tickers are separate").
- The ten-year history may hold large purchases, sales of businesses, accounting changes and impairments: use figures as published and the existing rules for distorted or loss years, one-offs and discontinued operations. If the rules leave too few usable years for a date, refuse it and say so.
- Range: every weekly date that can be built from 2008-01-04 to 2017-12-29 (none before the 2015 listing). Later ranges (2018-2021, 2022-2026) come in later sessions, so leave the fact sheet and generator ready to extend.

FILES (eight other sessions edit the shared files at the same time)
- Your own: retro/facts/KHC.json, retro/generators/khc/, retro/build_khc.py, retro/templates/khc_engine.py.tmpl, staging/retrospective/KHC/.
- retro/README.md: replace only the placeholder comment inside the "## KHC (" section, and extend that heading with the range. Keep the "<!-- end of KHC -->" line.
- retro/TICKERS.md: replace only the line between the "KHC notes" markers: at most 11 lines, details in the README. Add nothing to CLAUDE.md.
- retro/tools/firewall.py: the usage line and the OUTDIR entry for KHC are already there. Put your PLANT entry between the "<KHC plant>" and "</KHC plant>" comments, a GUIDE_PLANT entry (if the builder reads guides) between the "<KHC guide plant>" comments, and your `if TICKER == "KHC":` block between the "<KHC firewall block>" comments. Keep the comment lines, and touch nothing else in the file: nine branches merge into it.
- retro/taxonomy_eras.json: add your anachronism entries directly after the entry whose term is "WhatsApp" (not at the end of the list), and change nothing else.
- Change no other ticker's text and no shared decision rule. If shared code seems wrong, message me first.
- Don't commit staging/retrospective/index.json: run `git checkout -- staging/retrospective/index.json` before each commit and each firewall run. The coordinator rebuilds it.

RUNNING
- `python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/KHC/20*/ --no-index` takes many folders in one call; so does `outcome`. Cache the price files (KHC, ^GSPC, SPY) with one single run and one single outcome before any parallel part: parallel first downloads corrupt retro/.cache.
- Wait for long tests in the foreground, a few minutes at a time, and don't end your turn while one runs: a session that waits in the background looks idle and may be closed. One firewall run at a time, with no git command or other test beside it.
- Use edgar.py's default generic client name; never put the owner's email in a request header. On HTTP 429 pause and retry.
- The 2026 analyses in the repository (data/business_profiles.json; reports/; scripts/quality_classify.py's profiles; any signal model in the root) are never inputs.
- Read filings in short, targeted excerpts and let scripts extract and assert the figures; don't print long filing tables.
- Commit and push after each step (first facts, set-up, build, validation, README section, firewall result, then outcomes and findings). Use this session's own Claude-Session link in commit trailers.

ALSO
- Let each vintage's sentences and the engine template's comments (copied into every model) speak only for reports public on the date: no "from the later 10-K", no hint of a later restatement, sale or split. A sentence about a run of reports ends at the vintage's own year ("no 10-K to date", not "no 10-K of FY2006-FY2008" in a 2008 model), and a quotation names the 10-K it comes from, not the newest fiscal-year label that a Q4 release moves on. 1,715 older models had to be corrected for this on 2026-12-23; leak_scan and forward_refs don't catch it, and the older templates you copy may still carry such sentences, so read a few models of each vintage by eye.
- In the loop where a Q4 release extends the annual history, a year older than the vintage's ten years must stay out: test `a["fy"] > max(reported(h))`, not only "not in the history".
- Only days to the last complete week are built, and validation outputs that change only in the "generated" day stamp are not committed.

FINISHING
- No one is watching live. Where a judgement call is needed, follow CLAUDE.md and the README, decide, and disclose it in the README section with the number of classes it moves. Stop only if the owner truly has to decide, and say why.
- Run leak_scan with --show 9999 and read every hit. Compute outcomes only after the models, README section and firewall result are committed. Then write SERIES.md and FINDINGS.md (hindsight labels, never inputs).
- When everything is committed and pushed, the LAST commit's subject must contain DONE in capitals ("KHC 2008-2017 DONE: ..."); use that word in no other subject. If you must stop early, push what you have with "DONE (stopped)" in the last subject and the reason in its body.
- Then send the coordinating session (session_01XUZFMj4sa6tAsR1jb1heXM) one short message with send_message: branch, last commit, first and last date built, dates refused, class counts, checks passed or failed, whether all is pushed, and notes for the session that builds the next range.
- End with a short summary of the same, plus the judgement calls that could carry hindsight.
