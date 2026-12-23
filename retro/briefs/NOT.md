Find newest code. Do retrospective analysis for NOT (Novartis; NOT is its Xetra symbol; the US line in dollars), 2008-2009. Same rules as before.

Notes from the coordinating session (session_01XUZFMk8foSzEzpJCdiqAjY). The owner asked there for "HAL,OXY,VLO,MPC,ENI,SHEL,NOT,RHO", split by years, at the same quality as the existing series (MU was named), to be merged into the repository; it starts the range sessions and merges their branches.

BASE
- The newest code is claude/stoic-bardeen-64ss7j, checked out here: the collection branch claude/peaceful-feynman-bldrsl at 2685df8710 (132 tickers, merged and checked) plus reserved places for the eight new ones. Build on it. Don't merge other branches in and don't open a pull request; the coordinator merges.
- The checkout is sparse: retro/, data/, scripts/, reports/, routines/ and staging/retrospective/NOT/. Read any other path with `git show HEAD:<path>`; don't widen the checkout.
- Read CLAUDE.md, then in retro/README.md only the sections you need (it is over 9 MB; find lines with grep -n "^##* " and read by line range): "The one rule", "Retro method r2", "Adding dates (the per-year procedure)" including "A new ticker", then the method parts of the precedents below. Ticker notes are in retro/TICKERS.md, one paragraph per ticker; don't load that file whole either.

TICKER
- NOT is a new ticker, the hundred-and-thirty-ninth.
- Novartis AG, Basel (NOT is its Xetra symbol and only the series key: models print Novartis AG and the symbol of the line they price). SEC CIK 0001114448. SEC served edgar.py's generic client name on 2026-12-23 (data.sec.gov answered for this CIK).
- Prices: the company reports in dollars, so use the US line, as AZN does: Yahoo NVS (NYSE ADSs, one ADS to one share, dollars, from 1996-11-07). Check the ADS ratio in every 20-F used: Yahoo books a 2:1 factor on 2000-05-11 for the ADS, while the Swiss share was split 40:1 in 2001. It also books a factor after this range (2019-04-09). A later factor only scales Yahoo's series back to the price as traded: undo it by the existing rule (NOV, AZN, LMT), let no model or fact mention it, and look for later factors Yahoo doesn't list (SNW had one). Prove the closes against the ADS price tables in the 20-Fs. Swiss prices in francs would need a currency conversion: don't mix them in.
- Novartis files forms 20-F and 6-K. Results come out at about 07:00 in Basel, before New York opens; the release's own date and hour count (the SNW, AZN and NOV rule). The accounts moved from Swiss francs to dollars and from IAS to IFRS inside the ten-year window, and businesses were sold (discontinued operations): use figures as published, each year from the latest filing public on the date, and the existing rules for a short or recast history.
- NOT is also an ordinary English word: make sure scans for the ticker don't trip on it, and quote it in shell and SQL-like searches.
- Precedents for method encodings: AZN first (the US line of a foreign drug maker, 20-F and 6-K dating), SNW and NOV (IFRS drug makers), PFE, MRK and JNJ (health care, several divisions, reported against core EPS), then MRK, JNJ and DVN (recent new-ticker set-ups: fact sheet, generator, builder, engine template, firewall entries, controls). Their facts are not NOT's.
- Look for guided figures in the filings themselves; a conference call that is not filed or published is not a source.
- Never use another ticker's facts, outcomes or findings (CLAUDE.md, "Tickers are separate").
- The ten-year history may hold large purchases, sales of businesses, accounting changes and impairments: use figures as published and the existing rules for distorted or loss years, one-offs and discontinued operations. If the rules leave too few usable years for a date, refuse it and say so.
- Range: weekly dates from 2008-01-04 to 2009-12-31. Later ranges (2010-2013, 2014-2017, 2018-2021, 2022-2026) come in later sessions, so leave the fact sheet and generator ready to extend.

FILES (seven other sessions edit the shared files at the same time)
- Your own: retro/facts/NOT.json, retro/generators/not/, retro/build_not.py, retro/templates/not_engine.py.tmpl, staging/retrospective/NOT/.
- retro/README.md: replace only the placeholder comment inside the "## NOT (" section, and extend that heading with the range. Keep the "<!-- end of NOT -->" line.
- retro/TICKERS.md: replace only the line between the "NOT notes" markers: at most 11 lines, details in the README. Add nothing to CLAUDE.md.
- retro/tools/firewall.py: the usage line and the OUTDIR entry for NOT are already there. Put your PLANT entry between the "<NOT plant>" and "</NOT plant>" comments, a GUIDE_PLANT entry (if the builder reads guides) between the "<NOT guide plant>" comments, and your `if TICKER == "NOT":` block between the "<NOT firewall block>" comments. Keep the comment lines, and touch nothing else in the file: eight branches merge into it.
- retro/taxonomy_eras.json: add your anachronism entries directly after the entry whose term is "Kincade Fire" (not at the end of the list), and change nothing else. Every new term is scanned against all tickers, so check with `git grep -lF "<term>" HEAD -- 'staging/retrospective/*/20*/model.py'` that no earlier model holds it before its first_seen date.
- Change no other ticker's text and no shared decision rule. If shared code seems wrong, message me first.
- Don't commit staging/retrospective/index.json: run `git checkout -- staging/retrospective/index.json` before each commit and each firewall run. The coordinator rebuilds it. Don't commit downloaded filings or PDFs.

RUNNING
- `python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/NOT/20*/ --no-index` takes many folders in one call; so does `outcome`. Cache the price files (NVS, ^GSPC, SPY) with one single run and one single outcome before any parallel part: parallel first downloads corrupt retro/.cache.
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
- When everything is committed and pushed, the LAST commit's subject must contain DONE in capitals ("NOT 2008-2009 DONE: ..."); use that word in no other subject. If you must stop early, push what you have with "DONE (stopped)" in the last subject and the reason in its body.
- Then send the coordinating session (session_01XUZFMk8foSzEzpJCdiqAjY) one short message with send_message: branch, last commit, first and last date built, dates refused, class counts, checks passed or failed, whether all is pushed, and notes for the session that builds the next range.
- End with a short summary of the same, plus the judgement calls that could carry hindsight.
