Find newest code. Do retrospective analysis for SU (Schneider Electric, Euronext Paris, in euro), 2008-2009. Same rules as before.

Notes from the coordinating session (session_01XUZFMhcTYeLeDyuxfFpUks). The owner asked there for "BA,ETN,RTX,SIE,SU,AIR,RHM,ORLY,ADS,MBG", split by years, at the same quality as the existing series (MU was named), to be merged into the repository; it starts the range sessions and merges their branches.

BASE
- The newest code is claude/loving-bell-8m4dqh, checked out here: the collection branch claude/peaceful-feynman-bldrsl at 1850d3ac7f (155 stocks, merged and checked) plus reserved places for the ten new ones. Build on it. Don't merge other branches in and don't open a pull request; the coordinator merges.
- The checkout is sparse: retro/, data/, scripts/, reports/, routines/ and staging/retrospective/SU/. Read any other path with `git show HEAD:<path>`; don't widen the checkout.
- Read CLAUDE.md, then in retro/README.md only the sections you need (it is over 10 MB; find lines with grep -n "^##* " and read by line range): "The one rule", "Retro method r2", "Adding dates (the per-year procedure)" including "A new ticker", then the method parts of the precedents below. Ticker notes are in retro/TICKERS.md, one paragraph per ticker; don't load that file whole either.

TICKER
- SU is a new ticker, the hundred-and-sixty-second.
- Schneider Electric, Euronext Paris: SU, in euros (not Suncor Energy, the New York line of the same symbol). Prices: Yahoo SU.PA, whose series starts on 2000-01-03: the ten-year window runs from there while it is shorter. Yahoo books one factor, 2011-09-02 (2:1), after this range, which only scales the series back to the price as traded: undo it by the existing rule (NOV, AZN, LMT, NFLX), let no model or fact mention it, and prove the closes against prices printed in the filings. Look for a rights issue or free shares that Yahoo doesn't list (SNW and OR had such cases).
- The company files nothing with the SEC. CORRECTED 2026-12-24: do not use the French register of regulated information. www.info-financiere.gouv.fr closes /api/ in its robots.txt, and its PDFs sit on fr.ftp.opendatasoft.com, whose robots.txt closes the whole host ("User-agent: * / Disallow: /"; both read 2026-12-24). An earlier version of this brief named it as the main source; that was a mistake, and the use of it in the SGO and OR series is no precedent. Only the owner can make an exception. Use the official gazette's PDFs (www.journal-officiel.gouv.fr/telechargements/, not its /api/), the AMF's own server if it answers and its robots.txt allows, Schneider's own sites where theirs allow, and permitted reprints of the releases. A date that no permitted source supports is refused, with the reason recorded; never fill it from memory.
- The accounts moved from French GAAP to IFRS with FY2005 (FY2004 restated). A large purchase and a capital increase fall in 2007. Results come half-yearly, sales quarterly with organic growth. Decide the EPS basis by the existing rules before any model is built, and show the seam.
- Dividends are paid once a year and at times with a choice of shares.
- Source rules (RHO's, README "RHO"): read a host's robots.txt before fetching a document from it; use nothing from a site that closes itself to robots or reserves its content against AI training, nothing behind a human check, and work around no block. annualreports.com's hosted PDFs are closed to robots and not used. The company's own text on an official register or, failing that, on a reprint site counts (the OR reading); a news or analyst article is no source for a figure. List every document URL in the README and in the generator.
- Release day and hour: before the close, after it, or unknown decides which trading day first sees the figures. Use the existing European rules (BMW, BAS, SGO).
- Precedents for method encodings: SGO first (Paris, half-yearly results; not its use of the register, quarterly sales), then OR, SNW and BAS, and HON and MMM (industrial segments). The root's su_signal_model.py is a 2026 analysis and never an input. For set-ups: HAL, ENI and TGT (recent new tickers: fact sheet, generator, builder, engine template, firewall entries, controls). Their facts are not SU's.
- These notes come from a session that knows later years: treat them as pointers to check in the filings, never as a source for a model or a fact.
- Look for guided figures in the filings themselves; a conference call that is not filed or published is not a source.
- A guide of consolidated net income in currency sets current-FY EPS over the release's diluted shares (the KMI, OKE, TRGP, VMC and IBE rule; minorities not stated in the guide are not deducted, the VST rule). Guides in another form (EBIT, sales growth, cash flow) are text.
- Prove early that Yahoo's series is the priced share for the whole window: compare closes with prices printed in the annual reports for each stretch, not only for the range. If that fails, or if the rules or missing documents would refuse more than about 30 of the 105 dates, message me with the evidence before you settle for it, and go on by the rules meanwhile.
- Never use another ticker's facts, outcomes or findings (CLAUDE.md, "Tickers are separate").
- Use figures as published and the existing rules for distorted or loss years, one-offs and discontinued operations. If the rules leave too few usable years for a date, refuse it and say so.
- Range: weekly dates from 2008-01-04 to 2009-12-31 on Euronext Paris trading days. Later ranges (2010-2013, 2014-2017, 2018-2021, 2022-2026) come in later sessions, so leave the fact sheet and generator ready to extend.

FILES (9 other sessions edit the shared files at the same time)
- Your own: retro/facts/SU.json, retro/generators/su/, retro/build_su.py, retro/templates/su_engine.py.tmpl, staging/retrospective/SU/.
- retro/README.md: replace only the placeholder comment inside the "## SU (" section, and extend that heading with the range. Keep the "<!-- end of SU -->" line.
- retro/TICKERS.md: replace only the line between the "SU notes" markers: at most 11 lines, details in the README. Add nothing to CLAUDE.md.
- retro/tools/firewall.py: the usage line and the OUTDIR entry for SU are already there. Put your PLANT entry between the "<SU plant>" and "</SU plant>" comments, a GUIDE_PLANT entry (if the builder reads guides) between the "<SU guide plant>" comments, and your `if TICKER == "SU":` block between the "<SU firewall block>" comments. Keep the comment lines, and touch nothing else in the file.
- retro/taxonomy_eras.json: add your anachronism entries directly after the entry whose term is "UPS My Choice" (not at the end of the list), and change nothing else. Every new term is scanned against all tickers, so check with `git grep -lF "<term>" HEAD -- 'staging/retrospective/*/20*/model.py'` that no earlier model holds it before its first_seen date.
- Change no other ticker's text and no shared decision rule. If shared code seems wrong, message me first.
- Don't commit staging/retrospective/index.json: run `git checkout -- staging/retrospective/index.json` before each commit and each firewall run. The coordinator rebuilds it. Don't commit downloaded filings or PDFs.

RUNNING
- `python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/SU/20*/ --no-index` takes many folders in one call; so does `outcome`. Cache the price files (SU.PA, ^GSPC, SPY) with one single run and one single outcome before any parallel part: parallel first downloads corrupt retro/.cache.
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
- When everything is committed and pushed, the LAST commit's subject must contain DONE in capitals ("SU 2008-2009 DONE: ..."); use that word in no other subject. If you must stop early, push what you have with "DONE (stopped)" in the last subject and the reason in its body.
- Then send the coordinating session (session_01XUZFMhcTYeLeDyuxfFpUks) one short message with send_message: branch, last commit, first and last date built, dates refused, class counts, checks passed or failed, whether all is pushed, and notes for the session that builds the next range.
- End with a short summary of the same, plus the judgement calls that could carry hindsight.
