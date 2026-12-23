Find newest code. Do retrospective analysis for SHEL (Royal Dutch Shell, later Shell plc; the US line in dollars), 2008-2009. Same rules as before.

Notes from the coordinating session (session_01XUZFMk8foSzEzpJCdiqAjY). The owner asked there for "HAL,OXY,VLO,MPC,ENI,SHEL,NOT,RHO", split by years, at the same quality as the existing series (MU was named), to be merged into the repository; it starts the range sessions and merges their branches.

BASE
- The newest code is claude/stoic-bardeen-64ss7j, checked out here: the collection branch claude/peaceful-feynman-bldrsl at 2685df8710 (132 tickers, merged and checked) plus reserved places for the eight new ones. Build on it. Don't merge other branches in and don't open a pull request; the coordinator merges.
- The checkout is sparse: retro/, data/, scripts/, reports/, routines/ and staging/retrospective/SHEL/. Read any other path with `git show HEAD:<path>`; don't widen the checkout.
- Read CLAUDE.md, then in retro/README.md only the sections you need (it is over 9 MB; find lines with grep -n "^##* " and read by line range): "The one rule", "Retro method r2", "Adding dates (the per-year procedure)" including "A new ticker", then the method parts of the precedents below. Ticker notes are in retro/TICKERS.md, one paragraph per ticker; don't load that file whole either.

TICKER
- SHEL is a new ticker, the hundred-and-thirty-eighth.
- Royal Dutch Shell plc in this range (Shell plc is a later name: no model of these years may print it, nor the symbol SHEL as if it traded then; each model prints the name and symbol of its own date, from the filings). SEC CIK 0001306965; before the 2005 unification the filers were Royal Dutch Petroleum Company and The Shell Transport and Trading Company, under CIKs of their own (find them in EDGAR). SEC served edgar.py's generic client name on 2026-12-23 (data.sec.gov answered for this CIK).
- Prices: use the US line in dollars, the reporting currency, as AZN does: Yahoo SHEL, a series from 1984 that runs through the Royal Dutch New York shares and the Class A ADSs. Check from the filings how one Royal Dutch share became Class A ADSs in 2005 and that one ADS is two ordinary shares; then put EPS, dividends and share counts on the ADS with the ratio recorded once, and prove the closes against the price tables in the 20-Fs, on both sides of the unification. If the series can't be proven before 2005, use the existing rules for a short history and say so.
- Shell files forms 20-F and 6-K. The quarterly results are released in London at about 07:00, before New York opens; the release's own date and hour count (the SNW, AZN and NOV rule). Results are IFRS from 2004-2005 (Dutch and US GAAP before), and the company also publishes earnings on a current-cost-of-supplies basis and lists identified items: decide by the existing rules which EPS each year of the series uses, before any model is built, and show the seam. The reserves recategorisation of 2004 restated earlier years: each year from the latest filing public on the date.
- Precedents for method encodings: AZN first (the US line of a foreign filer, 20-F and 6-K dating), then XOM, CVX and COP (integrated oil: volumes, prices, identified items), SNW and NOV (IFRS filers), then MRK, JNJ and DVN (recent new-ticker set-ups: fact sheet, generator, builder, engine template, firewall entries, controls). Their facts are not SHEL's.
- Look for guided figures in the filings themselves; a conference call that is not filed or published is not a source.
- Never use another ticker's facts, outcomes or findings (CLAUDE.md, "Tickers are separate").
- The ten-year history may hold large purchases, sales of businesses, accounting changes and impairments: use figures as published and the existing rules for distorted or loss years, one-offs and discontinued operations. If the rules leave too few usable years for a date, refuse it and say so.
- Range: weekly dates from 2008-01-04 to 2009-12-31. Later ranges (2010-2013, 2014-2017, 2018-2021, 2022-2026) come in later sessions, so leave the fact sheet and generator ready to extend.

FILES (seven other sessions edit the shared files at the same time)
- Your own: retro/facts/SHEL.json, retro/generators/shel/, retro/build_shel.py, retro/templates/shel_engine.py.tmpl, staging/retrospective/SHEL/.
- retro/README.md: replace only the placeholder comment inside the "## SHEL (" section, and extend that heading with the range. Keep the "<!-- end of SHEL -->" line.
- retro/TICKERS.md: replace only the line between the "SHEL notes" markers: at most 11 lines, details in the README. Add nothing to CLAUDE.md.
- retro/tools/firewall.py: the usage line and the OUTDIR entry for SHEL are already there. Put your PLANT entry between the "<SHEL plant>" and "</SHEL plant>" comments, a GUIDE_PLANT entry (if the builder reads guides) between the "<SHEL guide plant>" comments, and your `if TICKER == "SHEL":` block between the "<SHEL firewall block>" comments. Keep the comment lines, and touch nothing else in the file: eight branches merge into it.
- retro/taxonomy_eras.json: add your anachronism entries directly after the entry whose term is "Dry Max" (not at the end of the list), and change nothing else. Every new term is scanned against all tickers, so check with `git grep -lF "<term>" HEAD -- 'staging/retrospective/*/20*/model.py'` that no earlier model holds it before its first_seen date.
- Change no other ticker's text and no shared decision rule. If shared code seems wrong, message me first.
- Don't commit staging/retrospective/index.json: run `git checkout -- staging/retrospective/index.json` before each commit and each firewall run. The coordinator rebuilds it. Don't commit downloaded filings or PDFs.

RUNNING
- `python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/SHEL/20*/ --no-index` takes many folders in one call; so does `outcome`. Cache the price files (SHEL, ^GSPC, SPY) with one single run and one single outcome before any parallel part: parallel first downloads corrupt retro/.cache.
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
- When everything is committed and pushed, the LAST commit's subject must contain DONE in capitals ("SHEL 2008-2009 DONE: ..."); use that word in no other subject. If you must stop early, push what you have with "DONE (stopped)" in the last subject and the reason in its body.
- Then send the coordinating session (session_01XUZFMk8foSzEzpJCdiqAjY) one short message with send_message: branch, last commit, first and last date built, dates refused, class counts, checks passed or failed, whether all is pushed, and notes for the session that builds the next range.
- End with a short summary of the same, plus the judgement calls that could carry hindsight.
