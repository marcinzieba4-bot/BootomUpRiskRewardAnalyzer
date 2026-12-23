Find newest code. Do retrospective analysis for HLT (Hilton), 2008-2017. Same rules as before.

Notes from the coordinating session (session_01XUZFMjDXUJ2hFYyFgeHeq9). The owner asked there for "TSLA,HD,MCD,ABNB,AMZN,HLT,BKNG,CMG", split by years, at the same quality as the existing series (MU was named), to be merged into the repository; it starts the range sessions and merges their branches.

BASE
- The newest code is claude/amazing-davinci-w7667s, checked out here: the collection branch claude/peaceful-feynman-bldrsl at d806c81435 (140 stocks, merged and checked) plus reserved places for the eight new ones. Build on it. Don't merge other branches in and don't open a pull request; the coordinator merges.
- The checkout is sparse: retro/, data/, scripts/, reports/, routines/ and staging/retrospective/HLT/. Read any other path with `git show HEAD:<path>`; don't widen the checkout.
- Read CLAUDE.md, then in retro/README.md only the sections you need (it is over 10 MB; find lines with grep -n "^##* " and read by line range): "The one rule", "Retro method r2", "Adding dates (the per-year procedure)" including "A new ticker", then the method parts of the precedents below. Ticker notes are in retro/TICKERS.md, one paragraph per ticker; don't load that file whole either.

TICKER
- HLT is a new ticker, the hundred-and-forty-sixth. Hilton Worldwide Holdings Inc., SEC CIK 0001585689. SEC served edgar.py's generic client name on 2026-12-23 (data.sec.gov answered for this CIK, www.sec.gov served EDGAR pages).
- Hilton Worldwide Holdings Inc., CIK 0001585689. Prices: Yahoo HLT, whose series starts on 2013-12-12, the first trading day (NYSE; the exchange of each date comes from the filings). The earlier listed company, Hilton Hotels Corporation (bought by Blackstone in 2007), is another listing: don't graft its prices or earnings on.
- The owner asked for every year from 2008: every date before the first close is refused, and so is every date until the frozen method has a usable year. Record it with a gate and GATE.md, as MPC, PYPL and KHC do. Decide by the existing rules (PYPL, KMI, CTVA, AVGO, MPC) which published figure anchors the earnings history: the prospectus's historical EPS of the registrant itself, or the first release or 10-K that prints a full year's EPS; pro forma figures are not used. Say in the README what is refused, why, and what the first buildable date is.
- Early January 2017 brings two things at once: a 1-for-3 reverse split and the spin-offs of Park Hotels & Resorts and Hilton Grand Vacations. Yahoo shows them as one factor (1000:2052 on 2017-01-04). Work out from the filings what the split did and what the spin-offs were worth, keep them as separate records (a split record; distributions, by the MMM, DHR, PFE, GILD or NOT precedent), prove the closes as traded on both sides, and make sure the scoring counts the distributed shares once. Nothing of it may appear in a model before the company announces it. The accounts are then recast for the discontinued operations.
- System-wide comparable RevPAR in constant currency, rooms, the pipeline and fees are published every quarter; outlooks for the year and the next quarter are in the releases, some of them for EPS before special items. Decide the EPS basis by the existing rules before any model is built.
- Precedents for method encodings: MAR first (hotels: RevPAR, rooms, fees, guides), then MPC, PYPL, KMI and AVGO (series from a listing, the gate), RCL (travel, 2020), DHR, MMM and HON (spin-offs, recast years), then HAL, COST and TGT (recent new-ticker set-ups: fact sheet, generator, builder, engine template, firewall entries, controls). Their facts are not HLT's.
- These notes come from a session that knows later years: treat them as pointers to check in the filings, never as a source for a model or a fact.
- Look for guided figures in the filings themselves; a conference call that is not filed or published is not a source.
- Never use another ticker's facts, outcomes or findings (CLAUDE.md, "Tickers are separate").
- Use figures as published and the existing rules for distorted or loss years, one-offs and discontinued operations. If the rules leave too few usable years for a date, refuse it and say so.
- Range: every weekly date that can be built from 2008-01-04 to 2017-12-31 (none before the 2013 listing) (dates before the first buildable one go to GATE.md). Later ranges (2018-2021, 2022-2026) come in later sessions, so leave the fact sheet and generator ready to extend.

FILES (seven other sessions edit the shared files at the same time)
- Your own: retro/facts/HLT.json, retro/generators/hlt/, retro/build_hlt.py, retro/templates/hlt_engine.py.tmpl, staging/retrospective/HLT/.
- retro/README.md: replace only the placeholder comment inside the "## HLT (" section, and extend that heading with the range. Keep the "<!-- end of HLT -->" line.
- retro/TICKERS.md: replace only the line between the "HLT notes" markers: at most 11 lines, details in the README. Add nothing to CLAUDE.md.
- retro/tools/firewall.py: the usage line and the OUTDIR entry for HLT are already there. Put your PLANT entry between the "<HLT plant>" and "</HLT plant>" comments, a GUIDE_PLANT entry (if the builder reads guides) between the "<HLT guide plant>" comments, and your `if TICKER == "HLT":` block between the "<HLT firewall block>" comments. Keep the comment lines, and touch nothing else in the file: eight branches merge into it.
- retro/taxonomy_eras.json: add your anachronism entries directly after the entry whose term is "Camzyos" (not at the end of the list), and change nothing else. Every new term is scanned against all tickers, so check with `git grep -lF "<term>" HEAD -- 'staging/retrospective/*/20*/model.py'` that no earlier model holds it before its first_seen date.
- Change no other ticker's text and no shared decision rule. If shared code seems wrong, message me first.
- Don't commit staging/retrospective/index.json: run `git checkout -- staging/retrospective/index.json` before each commit and each firewall run. The coordinator rebuilds it. Don't commit downloaded filings or PDFs.

RUNNING
- `python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/HLT/20*/ --no-index` takes many folders in one call; so does `outcome`. Cache the price files (HLT, ^GSPC, SPY) with one single run and one single outcome before any parallel part: parallel first downloads corrupt retro/.cache.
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
- When everything is committed and pushed, the LAST commit's subject must contain DONE in capitals ("HLT 2008-2017 DONE: ..."); use that word in no other subject. If you must stop early, push what you have with "DONE (stopped)" in the last subject and the reason in its body.
- Then send the coordinating session (session_01XUZFMjDXUJ2hFYyFgeHeq9) one short message with send_message: branch, last commit, first and last date built, dates refused, class counts, checks passed or failed, whether all is pushed, and notes for the session that builds the next range.
- End with a short summary of the same, plus the judgement calls that could carry hindsight.
