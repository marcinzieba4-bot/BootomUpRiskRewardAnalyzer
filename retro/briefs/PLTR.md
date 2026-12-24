Find newest code. Do retrospective analysis for PLTR (Palantir), 2008-2026. Same rules as before.

Notes from the coordinating session (session_01XUZFMhsRy4f8rMax7qenU6). The owner asked there for "QCOM, TXN, PLTR, MRVL, ASML", split by years, at the same quality as the existing series (MU was named), to be merged into the repository; it starts the range sessions and merges their branches.

BASE
- The newest code is claude/funny-galileo-x5owzh, checked out here: the default branch claude/worst-case-valuation-analysis-5owe6 at 1e9843b65c (172 stocks, merged and checked) plus reserved places for the five new ones. Build on it. Don't merge other branches in and don't open a pull request; the coordinator merges.
- The checkout is sparse: retro/, data/, scripts/, reports/, routines/ and staging/retrospective/PLTR/. Read any other path with `git show HEAD:<path>`; don't widen the checkout.
- Read CLAUDE.md, then in retro/README.md only the sections you need (it is over 10 MB; find lines with grep -n "^##* " and read by line range): "The one rule", "Retro method r2", "Adding dates (the per-year procedure)" including "A new ticker", then the method parts of the precedents below. Ticker notes are in retro/TICKERS.md, one paragraph per ticker; don't load that file whole either.

TICKER
- PLTR is a new ticker, the hundred-and-seventy-seventh.
- Palantir Technologies Inc., Class A, SEC CIK 0001321655. SEC served edgar.py's generic client name on 2026-12-24 (data.sec.gov answered for this CIK). Prices: Yahoo PLTR, whose series starts on 2020-09-30, the first trading day of the direct listing (New York Stock Exchange; the listing moved to Nasdaq later: each model prints the exchange of its own date, from the filings). No split. The fiscal year is the calendar year. No dividend to date by Yahoo.
- This one session builds the whole history, because the company has few usable years: by the SEC's data the years to 2022 are GAAP losses and 2023 is the first profit (diluted EPS $0.09, results of 2024-02-05).
- The owner asked for every year from 2008. Every date before the first close is refused, and so is every date until the frozen method has a usable year of positive EPS. Record it with a gate and GATE.md, as MRNA, PYPL, TSLA and UBER do. No pre-listing price stands in.
- Test every full year the filings report by the existing rules: losses (also "A loss even on the company's figure"); the release of a deferred-tax valuation allowance (the AAPL FY2002 test and its mirror, method r2); other one-offs. Use a company figure only if it removes one-offs alone. Say in the README which years fail and why, which release prints the first usable one, and what the first buildable date is. The VRTX owner exception is for VRTX alone and never carries over.
- If one distorted year carries many dates, keep the rules, and report in the README and to the coordinator how many classes move without it. Do not tune.
- Test 2023, 2024 and 2025 for one-offs on their own releases and 10-Ks (interest income on cash is no one-off by itself; gains on securities, warrants, stock-appreciation and employer payroll taxes on share-based pay need a reading by the existing rules). Every early date rests on one very small EPS: report what that does to P/E, bounds and classes, and do not tune.
- Results come after the close in an 8-K with ranges for the next quarter and the year (revenue, US commercial revenue, adjusted income from operations, adjusted free cash flow) and words on GAAP profit: check what each figure excludes. The releases print adjusted EPS beside GAAP EPS. Figures that also remove stock-based compensation or amortization are not used (the AVGO, PFE, V, NFLX and MRNA rule); decide the EPS basis by the existing rules before any model is built, and show the seam. Government and commercial revenue, US revenue, customer count, net dollar retention, remaining performance obligation and deal value are published every quarter: decide by the existing rules which are signals.
- The era theme GENAI is live for every buildable date: decide from the company's own filings whether it is a threat, a product or out of scope, and record the reading either way.
- Precedents for method encodings: PANW, UBER, TSLA and MRNA first (listing, loss years, the gate, one year of history and the bounds rules), then PYPL and KHC, NOW, CRM and ADBE (subscriptions, RPO, guides in the release). For set-ups: HAL, ENI and TGT (recent new tickers: fact sheet, generator, builder, engine template, firewall entries, controls). Their facts are not PLTR's.
- These notes come from a session that knows later years: treat them as pointers to check in the filings, never as a source for a model or a fact.
- Look for guided figures in the filings themselves; a conference call that is not filed or published is not a source.
- A guide of consolidated net income in currency sets current-FY EPS over the release's diluted shares (the KMI, OKE, TRGP, VMC and IBE rule; minorities not stated in the guide are not deducted, the VST rule). Guides in another form (EBIT, sales growth, cash flow) are text.
- Prove early that Yahoo's series is the priced share for the whole window: compare closes with prices printed in the annual reports for each stretch, not only for the range. If that fails, or if the rules or missing documents would refuse more than about 30 dates that could be priced (a new listing's loss years aside), message me with the evidence before you settle for it, and go on by the rules meanwhile.
- Never use another ticker's facts, outcomes or findings (CLAUDE.md, "Tickers are separate").
- Use figures as published and the existing rules for distorted or loss years, one-offs and discontinued operations. If the rules leave too few usable years for a date, refuse it and say so.
- Range: every weekly date that can be built from 2008-01-04 to 2026-12-18, the last complete week (dates before the first buildable one go to GATE.md). No later session follows: this one also closes FINDINGS.md with the section across all years ("Adding dates", step 11: all_years_summary.py, then --check).

FILES (4 other sessions edit the shared files at the same time)
- Your own: retro/facts/PLTR.json, retro/generators/pltr/, retro/build_pltr.py, retro/templates/pltr_engine.py.tmpl, staging/retrospective/PLTR/.
- retro/README.md: replace only the placeholder comment inside the "## PLTR (" section, and extend that heading with the range. Keep the "<!-- end of PLTR -->" line.
- retro/TICKERS.md: replace only the line between the "PLTR notes" markers: at most 11 lines, details in the README. Add nothing to CLAUDE.md.
- retro/tools/firewall.py: the usage line and the OUTDIR entry for PLTR are already there. Put your PLANT entry between the "<PLTR plant>" and "</PLTR plant>" comments, a GUIDE_PLANT entry (if the builder reads guides) between the "<PLTR guide plant>" comments, and your `if TICKER == "PLTR":` block between the "<PLTR firewall block>" comments. Keep the comment lines, and touch nothing else in the file.
- retro/taxonomy_eras.json: add your anachronism entries directly after the entry whose term is "Airbus SE" (not at the end of the list), and change nothing else. Every new term is scanned against all tickers, so check with `git grep -lF "<term>" HEAD -- 'staging/retrospective/*/20*/model.py'` that no earlier model holds it before its first_seen date.
- Change no other ticker's text and no shared decision rule. If shared code seems wrong, message me first.
- Don't commit staging/retrospective/index.json: run `git checkout -- staging/retrospective/index.json` before each commit and each firewall run. The coordinator rebuilds it. Don't commit downloaded filings or PDFs.

RUNNING
- `python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/PLTR/20*/ --no-index` takes many folders in one call; so does `outcome`. Cache the price files (PLTR, ^GSPC, SPY) with one single run and one single outcome before any parallel part: parallel first downloads corrupt retro/.cache.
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
- When everything is committed and pushed, the LAST commit's subject must contain DONE in capitals ("PLTR 2008-2026 DONE: ..."); use that word in no other subject. If you must stop early, push what you have with "DONE (stopped)" in the last subject and the reason in its body.
- Then send the coordinating session (session_01XUZFMhsRy4f8rMax7qenU6) one short message with send_message: branch, last commit, first and last date built, dates refused, class counts, checks passed or failed, whether all is pushed, and notes for the session that builds the next range.
- End with a short summary of the same, plus the judgement calls that could carry hindsight.
