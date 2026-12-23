Find newest code. Do retrospective analysis for TSLA (Tesla), 2008-2021. Same rules as before.

Notes from the coordinating session (session_01XUZFMjDXUJ2hFYyFgeHeq9). The owner asked there for "TSLA,HD,MCD,ABNB,AMZN,HLT,BKNG,CMG", split by years, at the same quality as the existing series (MU was named), to be merged into the repository; it starts the range sessions and merges their branches.

BASE
- The newest code is claude/amazing-davinci-w7667s, checked out here: the collection branch claude/peaceful-feynman-bldrsl at d806c81435 (140 stocks, merged and checked) plus reserved places for the eight new ones. Build on it. Don't merge other branches in and don't open a pull request; the coordinator merges.
- The checkout is sparse: retro/, data/, scripts/, reports/, routines/ and staging/retrospective/TSLA/. Read any other path with `git show HEAD:<path>`; don't widen the checkout.
- Read CLAUDE.md, then in retro/README.md only the sections you need (it is over 10 MB; find lines with grep -n "^##* " and read by line range): "The one rule", "Retro method r2", "Adding dates (the per-year procedure)" including "A new ticker", then the method parts of the precedents below. Ticker notes are in retro/TICKERS.md, one paragraph per ticker; don't load that file whole either.

TICKER
- TSLA is a new ticker, the hundred-and-forty-first. Tesla Motors, Inc., later Tesla, Inc., SEC CIK 0001318605. SEC served edgar.py's generic client name on 2026-12-23 (data.sec.gov answered for this CIK, www.sec.gov served EDGAR pages).
- Tesla, Inc., Nasdaq: TSLA. Prices: Yahoo TSLA, whose series starts on 2010-06-29, the first trading day. EDGAR's former name TESLA MOTORS INC ran to 2017-01-27: each model prints the name of its own date, from the filings.
- The owner asked for every year from 2008. Every date before the first close is refused, and so is every date until the frozen method has a usable year of positive EPS. Record it with a gate and GATE.md, as MRNA, PYPL and KHC do. No pre-listing price stands in.
- Test every full year the filings report by the existing rules (a loss even on the company's figure without its one-offs; the non-GAAP figures also remove stock-based compensation and other recurring items: the AVGO, PFE, V, NFLX and MRNA rule). Say in the README which years fail and why, which release prints the first usable one, and what the first buildable date is. The VRTX owner exception is for VRTX alone and never carries over.
- Yahoo books two factors, 2020-08-31 (5:1) and 2022-08-25 (3:1, after this range). A later factor only scales Yahoo's series back to the price as traded: undo it by the existing rule (NOV, AZN, LMT, NFLX), let no model or fact mention a split before the company announces it, and prove closes against prices printed in the filings.
- Results come as a shareholder letter or update deck in an 8-K, usually after the close; deliveries and production are published days after the quarter ends in their own release. Decide by the closest precedents (F for vehicles and automotive margins, NVDA and AMD for a fast grower, NFLX for a letter with guidance) which published volumes, margins and prices are the signals. Regulatory credits are revenue as published. EV and CRYPTO need a reading from the company's own words, like every era theme.
- Precedents for method encodings: MRNA first (listing, loss years, the gate), then PYPL, KHC and CEG (series from a first full year), F (vehicles), NFLX and AMD (loss years, one year of history and the bounds rules), then HAL, COST and TGT (recent new-ticker set-ups: fact sheet, generator, builder, engine template, firewall entries, controls). Their facts are not TSLA's.
- These notes come from a session that knows later years: treat them as pointers to check in the filings, never as a source for a model or a fact.
- Look for guided figures in the filings themselves; a conference call that is not filed or published is not a source.
- Never use another ticker's facts, outcomes or findings (CLAUDE.md, "Tickers are separate").
- Use figures as published and the existing rules for distorted or loss years, one-offs and discontinued operations. If the rules leave too few usable years for a date, refuse it and say so.
- Range: every weekly date that can be built from 2008-01-04 to 2021-12-31 (none before the 2010 listing) (dates before the first buildable one go to GATE.md). Later ranges (2022-2026) come in later sessions, so leave the fact sheet and generator ready to extend.

FILES (seven other sessions edit the shared files at the same time)
- Your own: retro/facts/TSLA.json, retro/generators/tsla/, retro/build_tsla.py, retro/templates/tsla_engine.py.tmpl, staging/retrospective/TSLA/.
- retro/README.md: replace only the placeholder comment inside the "## TSLA (" section, and extend that heading with the range. Keep the "<!-- end of TSLA -->" line.
- retro/TICKERS.md: replace only the line between the "TSLA notes" markers: at most 11 lines, details in the README. Add nothing to CLAUDE.md.
- retro/tools/firewall.py: the usage line and the OUTDIR entry for TSLA are already there. Put your PLANT entry between the "<TSLA plant>" and "</TSLA plant>" comments, a GUIDE_PLANT entry (if the builder reads guides) between the "<TSLA guide plant>" comments, and your `if TICKER == "TSLA":` block between the "<TSLA firewall block>" comments. Keep the comment lines, and touch nothing else in the file: eight branches merge into it.
- retro/taxonomy_eras.json: add your anachronism entries directly after the entry whose term is "iPhone 8" (not at the end of the list), and change nothing else. Every new term is scanned against all tickers, so check with `git grep -lF "<term>" HEAD -- 'staging/retrospective/*/20*/model.py'` that no earlier model holds it before its first_seen date.
- Change no other ticker's text and no shared decision rule. If shared code seems wrong, message me first.
- Don't commit staging/retrospective/index.json: run `git checkout -- staging/retrospective/index.json` before each commit and each firewall run. The coordinator rebuilds it. Don't commit downloaded filings or PDFs.

RUNNING
- `python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/TSLA/20*/ --no-index` takes many folders in one call; so does `outcome`. Cache the price files (TSLA, ^GSPC, SPY) with one single run and one single outcome before any parallel part: parallel first downloads corrupt retro/.cache.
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
- When everything is committed and pushed, the LAST commit's subject must contain DONE in capitals ("TSLA 2008-2021 DONE: ..."); use that word in no other subject. If you must stop early, push what you have with "DONE (stopped)" in the last subject and the reason in its body.
- Then send the coordinating session (session_01XUZFMjDXUJ2hFYyFgeHeq9) one short message with send_message: branch, last commit, first and last date built, dates refused, class counts, checks passed or failed, whether all is pushed, and notes for the session that builds the next range.
- End with a short summary of the same, plus the judgement calls that could carry hindsight.
