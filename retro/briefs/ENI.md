Find newest code. Do retrospective analysis for ENI (Eni, Borsa Italiana Milan, in euro), 2008-2009. Same rules as before.

Notes from the coordinating session (session_01XUZFMk8foSzEzpJCdiqAjY). The owner asked there for "HAL,OXY,VLO,MPC,ENI,SHEL,NOT,RHO", split by years, at the same quality as the existing series (MU was named), to be merged into the repository; it starts the range sessions and merges their branches.

BASE
- The newest code is claude/stoic-bardeen-64ss7j, checked out here: the collection branch claude/peaceful-feynman-bldrsl at 2685df8710 (132 tickers, merged and checked) plus reserved places for the eight new ones. Build on it. Don't merge other branches in and don't open a pull request; the coordinator merges.
- The checkout is sparse: retro/, data/, scripts/, reports/, routines/ and staging/retrospective/ENI/. Read any other path with `git show HEAD:<path>`; don't widen the checkout.
- Read CLAUDE.md, then in retro/README.md only the sections you need (it is over 9 MB; find lines with grep -n "^##* " and read by line range): "The one rule", "Retro method r2", "Adding dates (the per-year procedure)" including "A new ticker", then the method parts of the precedents below. Ticker notes are in retro/TICKERS.md, one paragraph per ticker; don't load that file whole either.

TICKER
- ENI is a new ticker, the hundred-and-thirty-seventh.
- Eni S.p.A., Milan. Prices: Yahoo ENI.MI (Borsa Italiana, euros, from 1995-11-29), the primary listing in the reporting currency. Yahoo lists a 1:2 factor on 2001-06-18, inside the ten-year window. Confirm closes against the share prices printed in the 20-Fs and annual reports, and look for factors Yahoo doesn't list (SNW and OR had such cases). The US line (E, one ADS to two shares) is not needed.
- Eni files forms 20-F and 6-K with the SEC (CIK 0001002242; the index starts on 2002-01-03). SEC served edgar.py's generic client name on 2026-12-23 (data.sec.gov answered for this CIK). A 6-K may collect a month's releases and arrive days or weeks later: the release's own date and hour count (the SNW, AZN and NOV rule), and the later acceptance time stays out of the models. For what EDGAR lacks (years before 2002, the exact release hour) use eni.com, which answers, with the exact URL in the README; don't work around any robot protection.
- The accounts moved from Italian GAAP to IFRS with FY2005 (FY2004 restated); the 20-Fs before that also carry a US GAAP reconciliation. Eni publishes adjusted net profit (without inventory holding gains and special items) beside reported net profit: decide by the existing rules which EPS each year of the series uses, before any model is built, and show the seam.
- Quarterly reports carry hydrocarbon production, realized prices, gas sales, refining and chemicals; sales include excise duties only as the company states. Dividends are paid twice a year (interim and balance).
- Precedents for method encodings: SNW, SGO, IBE and BAS first (IFRS, euros, own trading days and closing time), XOM, CVX and COP (integrated oil: volumes, prices, special items), then MRK, JNJ and DVN (recent new-ticker set-ups: fact sheet, generator, builder, engine template, firewall entries, controls). Their facts are not ENI's. The root's eni_signal_model.py is a 2026 analysis and never an input.
- Look for guided figures in the filings themselves; a conference call that is not filed or published is not a source.
- Never use another ticker's facts, outcomes or findings (CLAUDE.md, "Tickers are separate").
- The ten-year history may hold large purchases, sales of businesses, accounting changes and impairments: use figures as published and the existing rules for distorted or loss years, one-offs and discontinued operations. If the rules leave too few usable years for a date, refuse it and say so.
- Range: weekly dates from 2008-01-04 to 2009-12-31 on Milan trading days. Later ranges (2010-2013, 2014-2017, 2018-2021, 2022-2026) come in later sessions, so leave the fact sheet and generator ready to extend.

FILES (seven other sessions edit the shared files at the same time)
- Your own: retro/facts/ENI.json, retro/generators/eni/, retro/build_eni.py, retro/templates/eni_engine.py.tmpl, staging/retrospective/ENI/.
- retro/README.md: replace only the placeholder comment inside the "## ENI (" section, and extend that heading with the range. Keep the "<!-- end of ENI -->" line. List the exact document URLs the build needs, so a later session can fetch them again.
- retro/TICKERS.md: replace only the line between the "ENI notes" markers: at most 11 lines, details in the README. Add nothing to CLAUDE.md.
- retro/tools/firewall.py: the usage line and the OUTDIR entry for ENI are already there. Put your PLANT entry between the "<ENI plant>" and "</ENI plant>" comments, a GUIDE_PLANT entry (if the builder reads guides) between the "<ENI guide plant>" comments, and your `if TICKER == "ENI":` block between the "<ENI firewall block>" comments. Keep the comment lines, and touch nothing else in the file: eight branches merge into it.
- retro/taxonomy_eras.json: add your anachronism entries directly after the entry whose term is "THATIC" (not at the end of the list), and change nothing else. Every new term is scanned against all tickers, so check with `git grep -lF "<term>" HEAD -- 'staging/retrospective/*/20*/model.py'` that no earlier model holds it before its first_seen date.
- Change no other ticker's text and no shared decision rule. If shared code seems wrong, message me first.
- Don't commit staging/retrospective/index.json: run `git checkout -- staging/retrospective/index.json` before each commit and each firewall run. The coordinator rebuilds it. Don't commit downloaded filings or PDFs.

RUNNING
- `python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/ENI/20*/ --no-index` takes many folders in one call; so does `outcome`. Cache the price files (ENI.MI, ^GSPC, SPY) with one single run and one single outcome before any parallel part: parallel first downloads corrupt retro/.cache.
- Wait for long tests in the foreground, a few minutes at a time, and don't end your turn while one runs: a session that waits in the background looks idle and may be closed. One firewall run at a time, with no git command or other test beside it.
- Use edgar.py's default generic client name; never put the owner's email in a request header. On HTTP 429 pause and retry.
- The 2026 analyses in the repository (data/business_profiles.json; reports/; scripts/quality_classify.py's profiles; any signal model in the root) are never inputs.
- Read filings in short, targeted excerpts and let scripts extract and assert the figures; don't print long filing tables.
- Commit and push after each step (first facts, set-up, build, validation, README section, firewall result, then outcomes and findings). Use this session's own Claude-Session link in commit trailers.

ALSO
- Let each vintage's sentences and the engine template's comments (copied into every model) speak only for reports public on the date: no "from the later 10-K", no hint of a later restatement, sale, split or name. A sentence about a run of reports ends at the vintage's own year ("no 10-K to date", not "no 10-K of FY2006-FY2008" in a 2008 model), and a quotation names the report it comes from, not the newest fiscal-year label that a Q4 release moves on. 1,715 older models had to be corrected for this; leak_scan and forward_refs don't catch it, and the older templates you copy may still carry such sentences, so read a few models of each vintage by eye.
- In the loop where a Q4 release extends the annual history, a year older than the vintage's ten years must stay out: test `a["fy"] > max(reported(h))`, not only "not in the history".
- Only days to the last complete week are built, and validation outputs that change only in the "generated" day stamp are not committed.

FINISHING
- No one is watching live. Where a judgement call is needed, follow CLAUDE.md and the README, decide, and disclose it in the README section with the number of classes it moves. Stop only if the owner truly has to decide, and say why.
- Run leak_scan with --show 9999 and read every hit. Compute outcomes only after the models, README section and firewall result are committed. Then write SERIES.md and FINDINGS.md (hindsight labels, never inputs).
- When everything is committed and pushed, the LAST commit's subject must contain DONE in capitals ("ENI 2008-2009 DONE: ..."); use that word in no other subject. If you must stop early, push what you have with "DONE (stopped)" in the last subject and the reason in its body.
- Then send the coordinating session (session_01XUZFMk8foSzEzpJCdiqAjY) one short message with send_message: branch, last commit, first and last date built, dates refused, class counts, checks passed or failed, whether all is pushed, and notes for the session that builds the next range.
- End with a short summary of the same, plus the judgement calls that could carry hindsight.
