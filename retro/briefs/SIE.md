Find newest code. Do retrospective analysis for SIE (Siemens, Xetra, in euro), 2008-2009. Same rules as before.

Notes from the coordinating session (session_01XUZFMhcTYeLeDyuxfFpUks). The owner asked there for "BA,ETN,RTX,SIE,SU,AIR,RHM,ORLY,ADS,MBG", split by years, at the same quality as the existing series (MU was named), to be merged into the repository; it starts the range sessions and merges their branches.

BASE
- The newest code is claude/loving-bell-8m4dqh, checked out here: the collection branch claude/peaceful-feynman-bldrsl at TO BE SET AT THE START (157 stocks, merged and checked) plus reserved places for the ten new ones. Build on it. Don't merge other branches in and don't open a pull request; the coordinator merges.
- The checkout is sparse: retro/, data/, scripts/, reports/, routines/ and staging/retrospective/SIE/. Read any other path with `git show HEAD:<path>`; don't widen the checkout.
- Read CLAUDE.md, then in retro/README.md only the sections you need (it is over 10 MB; find lines with grep -n "^##* " and read by line range): "The one rule", "Retro method r2", "Adding dates (the per-year procedure)" including "A new ticker", then the method parts of the precedents below. Ticker notes are in retro/TICKERS.md, one paragraph per ticker; don't load that file whole either.

TICKER
- SIE is a new ticker, the hundred-and-sixty-first.
- Siemens Aktiengesellschaft, Xetra: SIE, in euros. Prices: Yahoo SIE.DE (from 1996-11-08), the primary listing in the reporting currency. Yahoo lists no split or distribution factor for the whole series: confirm closes against prices printed in the annual reports, and look for splits or distributions Yahoo doesn't list (SNW and OR had such cases). The US line (SI, one ADS to one share) is not needed.
- The fiscal year ends on 30 September: keep the company's own label (fiscal 2008 ends 2008-09-30).
- In this range the company files forms 20-F and 6-K with the SEC (CIK 0001135644; the index runs from 2002-01-07 to 2017-03-08). SEC served edgar.py's generic client name on 2026-12-23 (data.sec.gov answered for this CIK). A 6-K may arrive after the release: the release's own date and hour count (the SNW, AZN and NOV rule). For fiscal years before the first 20-F take the history printed in the first filings that hold it.
- www.siemens.com and press.siemens.com answered on 2026-12-23 with a human check ("Let's confirm you are human"): leave both alone. Later ranges need other permitted sources once the SEC filings end: note in the README every one you find (German registers, EQS/DGAP releases on www.eqs-news.com, the London Stock Exchange's announcements).
- The accounts moved from US GAAP to IFRS inside the ten-year window, and whole businesses were sold or contributed to joint ventures and shown as discontinued operations: each year from the latest filing public on the date, continuing operations where the filings report them, and the existing rules for one-offs, recast years and distorted years. Decide the EPS basis (the filings print more than one) before any model is built, and show the seam.
- New orders, revenue on a comparable basis and segment margins are published every quarter. The annual general meeting in January also carries first-quarter figures.
- Source rules (RHO's, README "RHO"): read a host's robots.txt before fetching a document from it; use nothing from a site that closes itself to robots or reserves its content against AI training, nothing behind a human check, and work around no block. annualreports.com's hosted PDFs are closed to robots and not used. The company's own text on an official register or, failing that, on a reprint site counts (the OR reading); a news or analyst article is no source for a figure. List every document URL in the README and in the generator.
- Release day and hour: before the close, after it, or unknown decides which trading day first sees the figures. Use the existing European rules (BMW, BAS, SGO).
- Precedents for method encodings: BAS and BMW first (Xetra, euros, report dates), SNW and SGO (IFRS, own trading days, 20-F and 6-K dating), HON, MMM and CAT (industrial segments, orders). The root's sie_signal_model.py is a 2026 analysis and never an input. For set-ups: HAL, ENI and TGT (recent new tickers: fact sheet, generator, builder, engine template, firewall entries, controls). Their facts are not SIE's.
- These notes come from a session that knows later years: treat them as pointers to check in the filings, never as a source for a model or a fact.
- Look for guided figures in the filings themselves; a conference call that is not filed or published is not a source.
- A guide of consolidated net income in currency sets current-FY EPS over the release's diluted shares (the KMI, OKE, TRGP, VMC and IBE rule; minorities not stated in the guide are not deducted, the VST rule). Guides in another form (EBIT, sales growth, cash flow) are text.
- Prove early that Yahoo's series is the priced share for the whole window: compare closes with prices printed in the annual reports for each stretch, not only for the range. If that fails, or if the rules or missing documents would refuse more than about 30 of the 105 dates, message me with the evidence before you settle for it, and go on by the rules meanwhile.
- Never use another ticker's facts, outcomes or findings (CLAUDE.md, "Tickers are separate").
- Use figures as published and the existing rules for distorted or loss years, one-offs and discontinued operations. If the rules leave too few usable years for a date, refuse it and say so.
- Range: weekly dates from 2008-01-04 to 2009-12-31 on Xetra trading days. Later ranges (2010-2013, 2014-2017, 2018-2021, 2022-2026) come in later sessions, so leave the fact sheet and generator ready to extend.

FILES (9 other sessions edit the shared files at the same time)
- Your own: retro/facts/SIE.json, retro/generators/sie/, retro/build_sie.py, retro/templates/sie_engine.py.tmpl, staging/retrospective/SIE/.
- retro/README.md: replace only the placeholder comment inside the "## SIE (" section, and extend that heading with the range. Keep the "<!-- end of SIE -->" line.
- retro/TICKERS.md: replace only the line between the "SIE notes" markers: at most 11 lines, details in the README. Add nothing to CLAUDE.md.
- retro/tools/firewall.py: the usage line and the OUTDIR entry for SIE are already there. Put your PLANT entry between the "<SIE plant>" and "</SIE plant>" comments, a GUIDE_PLANT entry (if the builder reads guides) between the "<SIE guide plant>" comments, and your `if TICKER == "SIE":` block between the "<SIE firewall block>" comments. Keep the comment lines, and touch nothing else in the file.
- retro/taxonomy_eras.json: add your anachronism entries directly after the entry whose term is "IHS Markit" (not at the end of the list), and change nothing else. Every new term is scanned against all tickers, so check with `git grep -lF "<term>" HEAD -- 'staging/retrospective/*/20*/model.py'` that no earlier model holds it before its first_seen date.
- Change no other ticker's text and no shared decision rule. If shared code seems wrong, message me first.
- Don't commit staging/retrospective/index.json: run `git checkout -- staging/retrospective/index.json` before each commit and each firewall run. The coordinator rebuilds it. Don't commit downloaded filings or PDFs.

RUNNING
- `python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/SIE/20*/ --no-index` takes many folders in one call; so does `outcome`. Cache the price files (SIE.DE, ^GSPC, SPY) with one single run and one single outcome before any parallel part: parallel first downloads corrupt retro/.cache.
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
- When everything is committed and pushed, the LAST commit's subject must contain DONE in capitals ("SIE 2008-2009 DONE: ..."); use that word in no other subject. If you must stop early, push what you have with "DONE (stopped)" in the last subject and the reason in its body.
- Then send the coordinating session (session_01XUZFMhcTYeLeDyuxfFpUks) one short message with send_message: branch, last commit, first and last date built, dates refused, class counts, checks passed or failed, whether all is pushed, and notes for the session that builds the next range.
- End with a short summary of the same, plus the judgement calls that could carry hindsight.
