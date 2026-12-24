#!/usr/bin/env python3
"""
Temporary tool of the coordinating session for LRCX, ORCL, PANW, SAP, CSCO, NOW and INTU. Leaves the repository before the merge.

    python3 retro/briefs/prepare_batch.py briefs            # write the seven briefs and LATER_RANGES.md
    python3 retro/briefs/prepare_batch.py slots PREV        # reserve the places in the shared files after ticker PREV

Before "slots": merge the newest collection branch, update COUNT, COMMIT and the ordinals (N0) below, and run "briefs" again.
"""
import os, re, sys
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + "/"
ME = "session_01XUZFMiFRoC8r7xupCdm9cp"
BASE = "claude/wonderful-planck-lci8zu"
COUNT, COMMIT, N0 = 165, "2a51a455e73", 168          # stocks before this batch, collection commit, first ordinal
LATER = "2010-2013, 2014-2017, 2018-2021, 2022-2026"
ONES = "first second third fourth fifth sixth seventh eighth ninth".split()
def ordinal(n):
    a, b = divmod(n - 100, 10); t = {5: "fift", 6: "sixt", 7: "sevent", 8: "eight"}[a]
    return f"hundred-and-{t}ieth" if b == 0 else f"hundred-and-{t}y-{ONES[b-1]}"
SEC = "SEC served edgar.py's generic client name on 2026-12-24 (data.sec.gov answered for this CIK)."
ROBOTS = ("- Source rules (RHO's, README \"RHO\"): read a host's robots.txt before fetching a document from it; use nothing from a site that closes itself to robots or reserves its "
          "content against AI training, nothing behind a human check, and work around no block. annualreports.com's hosted PDFs are closed to robots and not used. The company's own text on "
          "an official register or, failing that, on a reprint site counts (the OR reading); a news or analyst article is no source for a figure. List every document URL in the README and in the generator.")
EUR = "- Release day and hour: before the close, after it, or unknown decides which trading day first sees the figures. Use the existing European rules (BMW, BAS, SGO)."
SPLIT = "undo it by the existing rule (NOV, AZN, LMT, NFLX), let no model or fact mention it, and prove the closes against prices printed in the filings"
GEN = ""
CALL = "Guided figures count only as filed: where the company guides on the conference call alone, the guide is not a fact."
NONGAAP = ("The releases print non-GAAP EPS beside GAAP EPS. Figures that also remove stock-based compensation or amortization are not used (the AVGO, PFE, V, NFLX and MRNA rule); "
           "decide the EPS basis by the existing rules before any model is built, and show the seam.")
IPO = [
   "- The owner asked for every year from 2008. Every date before the first close is refused, and so is every date until the frozen method has a usable year of positive EPS. Record it with a gate and GATE.md, as MRNA, PYPL, TSLA and UBER do. No pre-listing price stands in.",
   "- Test every full year the filings report by the existing rules: losses (also \"A loss even on the company's figure\"); the release of a deferred-tax valuation allowance (the AAPL FY2002 test and its mirror, method r2); other one-offs. Use a company figure only if it removes one-offs alone. Say in the README which years fail and why, which release prints the first usable one, and what the first buildable date is. The VRTX owner exception is for VRTX alone and never carries over.",
   "- If one distorted year carries many dates, keep the rules, and report in the README and to the coordinator how many classes move without it. Do not tune.",
]
T = {
 "LRCX": dict(co="Lam Research Corporation", short="Lam Research", y="LRCX", anchor="Digital Publishing Suite", days="", notes=[
   "- Lam Research Corporation, Nasdaq: LRCX, SEC CIK 0000707549. " + SEC + " The fiscal year ends on the last Sunday of June (52 or 53 weeks): keep the company's label. Prices: Yahoo LRCX. Yahoo books a 3:1 split on 2000-03-17, inside the ten-year window (a split record for per-share figures printed before it), and one factor after this range (2024-10-03, 10:1), which only scales Yahoo's series back to the price as traded: " + SPLIT + ".",
   "- The index shows no 10-K between 2006-08-17 and 2008-03-31: the FY2007 report came late, after a review of past stock-option grants. Until it was filed only the earlier 10-K and the releases were public: each date takes the history of its own vintage, and restated years enter on the day the restating filing did. Read what the releases of late 2007 and early 2008 left out (some may carry no full income statement).",
   "- The business is cyclical wafer-equipment: a loss year falls in this range (FY2009, with goodwill and restructuring charges). Apply the existing rules for loss years, one-offs and the anchor to each year on its own report, and say which years are out and why.",
   "- Shipments, revenue by region and market segment, gross and operating margin, backlog and deferred revenue are published every quarter: decide by the existing rules which are signals. " + CALL + " " + NONGAAP + " There is no dividend in this range.",
   "- Precedents for method encodings: MU first (a cyclical chip company, loss years, the quality the owner named), then INTC, AMD and NVDA (semiconductors: segments, guides, inventories), CAT (orders and backlog)." + GEN]),
 "ORCL": dict(co="Oracle Corporation", short="Oracle", y="ORCL", anchor="Windows Azure", days="", notes=[
   "- Oracle Corporation, SEC CIK 0001341439 (filings from 2005-10; the predecessor registrant CIK 0000777676 holds those of 1994 to 2006, needed for the history). " + SEC + " In this range the shares trade on Nasdaq as ORCL: each model prints the exchange of its own date, from the filings. The fiscal year ends on 31 May: keep the company's label. Prices: Yahoo ORCL. Yahoo books splits inside the ten-year window on 1999-03-01 (3:2), 2000-01-19 (2:1) and 2000-10-13 (2:1): split records for per-share figures printed before them. No factor follows.",
   "- Large purchases fall just before and inside this range (PeopleSoft, Siebel, Hyperion, BEA; Sun is announced in April 2009): announcement, closing, financing and charges each enter only from the first filing that makes them public.",
   "- New software licenses, license updates and support, services and margins are published every quarter, with growth in constant currency: decide by the existing rules which are signals. " + CALL + " " + NONGAAP + " The first dividend is declared inside this range (2009).",
   "- Precedents for method encodings: MSFT first (software, June year, guides), then IBM (constant currency, software and services), ADBE and CRM (licences, deferred revenue)." + GEN + ". The root's orcl_signal_model.py is a 2026 analysis and never an input"]),
 "PANW": dict(co="Palo Alto Networks, Inc.", short="Palo Alto Networks", y="PANW", anchor="Mojave", days="", first="2008-2026", fw="2026-12-19", notes=[
   "- Palo Alto Networks, Inc., SEC CIK 0001327567. " + SEC + " Prices: Yahoo PANW, whose series starts on 2012-07-20, the first trading day (New York Stock Exchange; the listing moved to Nasdaq later: each model prints the exchange of its own date, from the filings). The fiscal year ends on 31 July. Yahoo books 3:1 on 2022-09-14 and 2:1 on 2024-12-16: per-share figures printed before a split need split records, and a factor later than a date only scales Yahoo's series back to the price as traded: " + SPLIT + ".",
   "- This one session builds the whole history, because the company has few usable years: by the SEC's data the years to FY2022 are losses and FY2023 is the first clear GAAP profit. FY2012, reported just after the listing, needs its own reading (net income near zero, and what was left for common shares).",
   *IPO,
   "- FY2024 holds a very large tax benefit from the release of a valuation allowance: the AAPL FY2002 test applies to it. FY2026 follows large purchases: read its release for one-offs.",
   "- Results come after the close in an 8-K with ranges for the next quarter and the year (revenue, billings or remaining performance obligation, next-generation security ARR, EPS): check what each EPS guide excludes. " + NONGAAP + " Product and subscription revenue, billings, RPO and ARR are published every quarter: decide by the existing rules which are signals.",
   "- Precedents for method encodings: UBER, TSLA and MRNA first (listing, loss years, the gate, one year of history and the bounds rules), then PYPL and KHC, CRM and ADBE (subscriptions, RPO, guides in the release), NVDA (fiscal labels, splits)." + GEN]),
 "SAP": dict(co="SAP AG, later SAP SE", short="SAP, Xetra, in euro", y="SAP.DE", anchor="Southeast Supply Enhancement", days=" on Xetra trading days", notes=[
   "- In this range the company is SAP AG, Xetra: SAP, in euros: no model of these years may print the later legal form; each model prints the name of its own date, from the filings. Prices: Yahoo SAP.DE, the primary listing in the reporting currency; the series starts on 1998-04-09 (the ten-year window runs from there while it is shorter). The New York line (SAP, ADS) is not needed.",
   "- Yahoo lists one factor for SAP.DE (2000-06-26, 3:1). It lists none for the bonus shares of December 2006 (four shares for one), but its closes before 2006-12-21 look already divided by four (39.60 on 2006-12-20, 40.25 on 2006-12-21): prove it against the price tables in the 20-Fs, record it as a split for per-share figures printed before it, and make sure highs, lows, closes and EPS of 1998 to 2006 agree. The company had preference and ordinary shares until 2001: find out from the filings which line Yahoo's early series follows.",
   "- SEC CIK 0001000184: forms 20-F and 6-K for the whole of 2008 to 2026 (the index runs from 1996-08 to 2026-10). " + SEC + " The SEC is the main source for every range. A 6-K may arrive after the release: the release's own date and hour count (the SNW, AZN, NOV and SIE rule). If a document is missing there, read the terms of the company's own site before you open anything on it: a ban on text and data mining or on use for AI closes it and every file it links (the SIE case).",
   "- The accounts moved from US GAAP to IFRS inside the window (the 20-F filed in April 2008 is a seam: read which years it restates): each year from the latest filing public on the date. The company prints IFRS and non-IFRS figures (the latter leave out purchase accounting and, later, share-based pay): decide the EPS basis by the existing rules before any model is built, and show the seam. The purchase of Business Objects closes in early 2008.",
   "- Software and software-related service revenue, its growth at constant currencies and the operating margin are published every quarter; the outlook gives them in ranges for the year. Dividends are paid once a year.", ROBOTS, EUR,
   "- Precedents for method encodings: SNW and SIE first (euros, own trading days, 20-F and 6-K dating, IFRS), BAS and BMW (Xetra, report dates), then MSFT, IBM and ADBE (software signals, constant currency). The root's sap_signal_model.py is a 2026 analysis and never an input." + GEN]),
 "CSCO": dict(co="Cisco Systems, Inc.", short="Cisco", y="CSCO", anchor="Vocalink", days="", notes=[
   "- Cisco Systems, Inc., Nasdaq: CSCO, SEC CIK 0000858877. " + SEC + " The fiscal year ends on the last Saturday of July (52 or 53 weeks): keep the company's label. Prices: Yahoo CSCO. Yahoo books splits inside the ten-year window on 1998-09-16 (3:2), 1999-06-22 (2:1) and 2000-03-23 (2:1): split records for per-share figures printed before them. No factor follows.",
   "- FY2001 is a loss year inside the window (excess-inventory and goodwill charges): apply the existing rules for loss years and the anchor on its own report. Stock-option expense enters the GAAP figures with FY2006, and earlier years are not restated for it: show that seam.",
   "- Revenue by product group and geography, gross margin, inventories, deferred revenue, buybacks and book-to-bill or order comments are published every quarter: decide by the existing rules which are signals. " + CALL + " " + NONGAAP + " There is no dividend in this range.",
   "- Precedents for method encodings: IBM, INTC and MSFT first (large technology companies: segments, geographies, buybacks), then NVDA and MU (fiscal weeks, inventories)." + GEN]),
 "NOW": dict(co="ServiceNow, Inc.", short="ServiceNow", y="NOW", anchor="Marriott Vacations Worldwide", days="", first="2008-2021", fw="2022-01-01", notes=[
   "- ServiceNow, Inc., New York Stock Exchange: NOW, SEC CIK 0001373715. " + SEC + " Prices: Yahoo NOW, whose series starts on 2012-06-29, the first trading day. Yahoo books one factor, after this range (2025-12-18, 5:1), which only scales Yahoo's series back to the price as traded: " + SPLIT + ".",
   "- The fiscal year ended on 30 June until 2011 and on 31 December since (a six-month transition period in between). The 10-K of March 2013 prints a small profit for the year to June 2011 (diluted EPS $0.08 as printed) between losses; the calendar years from 2012 are losses until 2019. **First question of this session:** by the existing rules, is the year to June 2011 a usable year that carries dates from the listing on (compare AMD, BA, TSLA, HLT and FANG, whose sections say how an old or tiny profit was treated), and does a transition period change that? Decide from the rules alone, never from the classes it gives, and message me the answer with the first buildable date, and go on by it without waiting for a reply.",
   "- **How far to build:** if dates before 2018 are buildable, build to 2017-12-31 and end there (say \"2008-2017\" in the README heading and the last commit; 2018-2021 becomes a session of its own). If the first buildable date is later, build to 2021-12-31.",
   *IPO,
   "- FY2019 holds a very large tax benefit from the release of a valuation allowance: the AAPL FY2002 test applies to it.",
   "- Results come after the close in an 8-K with ranges for the next quarter and the year (subscription revenue, billings or cRPO, margins). " + NONGAAP + " Subscription revenue, billings, RPO, renewal rate and customers above a size are published every quarter: decide by the existing rules which are signals.",
   "- Precedents for method encodings: TSLA, UBER and MRNA first (listing, loss years, the gate, one year of history and the bounds rules), then CRM and ADBE (subscriptions, billings, RPO, guides in the release), META and PYPL (a listing inside the window)." + GEN]),
 "INTU": dict(co="Intuit Inc.", short="Intuit", y="INTU", anchor="Promus PREMIER", days="", notes=[
   "- Intuit Inc., Nasdaq: INTU, SEC CIK 0000896878. " + SEC + " The fiscal year ends on 31 July: keep the company's label. Prices: Yahoo INTU. Yahoo books splits inside the ten-year window on 1999-10-01 (3:1) and 2006-07-07 (2:1): split records for per-share figures printed before them. No factor follows.",
   "- The business is seasonal: the quarter to April carries most of the year's profit and the quarters to July and October are often losses. A quarterly loss is not a loss year; take growth against the same quarter a year before, by the existing rules.",
   "- Businesses are sold and shown as discontinued operations inside the window and in this range: each year from the latest filing public on the date, continuing operations where the filings report them, and the existing rules for one-offs and recast years (the early years also hold large gains on investments).",
   "- The releases guide the next quarter and the year in ranges (revenue by segment, operating income, GAAP and non-GAAP EPS): the GAAP range counts as filed. " + NONGAAP + " TurboTax units and revenue, QuickBooks units and the segment lines are published every quarter or at the end of the tax season: decide by the existing rules which are signals. There is no dividend in this range.",
   "- Precedents for method encodings: ADBE first (software, guides in the release, GAAP range), then FISV (recast segments, discontinued operations), MSFT and CRM." + GEN]),
}
# For the prompts of the later sessions only: things to look for in the filings of those years. Never a source.
LATER_POINTERS = {
 "LRCX": {"2010-2013": "Novellus Systems (announced December 2011, closed June 2012; shares and convertible notes); segments", "2014-2017": "the first dividend (2014); KLA-Tencor (announced October 2015, ended October 2016); the write-off in FY2015; shipments beside revenue", "2018-2021": "the US tax law of December 2017 (FY2018); new revenue accounting (shipments leave the releases); the pandemic guide withdrawn in 2020", "2022-2026": "export rules of October 2022; the 10:1 split of 2024-10-03; restructuring of FY2023"},
 "ORCL": {"2010-2013": "Sun (closed January 2010): hardware lines; the TomorrowNow award against SAP (what was booked when); the move to the New York Stock Exchange (July 2013)", "2014-2017": "cloud lines enter the revenue table; MICROS; NetSuite (2016); constant-currency growth", "2018-2021": "the US tax law (FY2018 EPS); new revenue accounting and new lines from FY2018-2019; the tax benefit of FY2021", "2022-2026": "the litigation charge in FY2022; Cerner (closed June 2022); remaining performance obligation and its jumps; debt and share or preferred issues"},
 "PANW": {},
 "SAP": {"2010-2013": "the TomorrowNow provision (FY2010) and its later changes; Sybase, SuccessFactors, Ariba", "2014-2017": "the legal form SAP SE (July 2014); Concur; restructuring; cloud lines", "2018-2021": "IFRS 15 and 16; Qualtrics (closed January 2019, listed January 2021); large equity-investment gains in 2020-2021; the outlook cut of October 2020", "2022-2026": "Russia; Qualtrics sold (2023: discontinued operations, a gain outside continuing EPS, recast years); the 2024 restructuring; the non-IFRS definition changes in 2023-2024 (share-based pay)"},
 "CSCO": {"2010-2013": "the first dividend (March 2011); Tandberg; the FY2011 restructuring; Flip closed; NDS; tax settlements", "2014-2017": "Linksys and the set-top business sold; restructuring; Splunk is later; the security and subscription lines", "2018-2021": "the US tax law (FY2018 EPS of $0.02: a distorted year); new revenue accounting; product groups renamed; AppDynamics, Duo, Acacia", "2022-2026": "new product lines (FY2022, FY2024); the 53rd week of FY2024 or its absence; Splunk (closed March 2024); AI orders in the releases"},
 "NOW": {"2018-2021": "see the first session's answer; the FY2019 valuation allowance", "2022-2026": "the 2023 valuation allowance release (another AAPL FY2002 test); the 5:1 split of 2025-12-18; the purchases of 2025-2026 (Moveworks, Veza, Armis)"},
 "INTU": {"2010-2013": "real estate solutions sold (FY2010); the first dividend (2011); Intuit Financial Services sold (August 2013): recast years", "2014-2017": "the shift to subscriptions that lowers FY2015; Demandforce, QuickBase and Quicken sold (FY2016): recast years", "2018-2021": "the US tax law (FY2018); the later tax season of 2020 and 2021 (quarters shift); Credit Karma (closed December 2020)", "2022-2026": "Mailchimp (closed November 2021); share-based pay; new segment lines; the July 2024 restructuring"},
}
KEYS = list(T)
assert set(LATER_POINTERS) == set(T)

def rng(k, d):
    if k == "PANW": return ("- Range: every weekly date that can be built from 2008-01-04 to 2026-12-18, the last complete week (dates before the first buildable one go to GATE.md). No later session follows: this one also closes "
                            "FINDINGS.md with the section across all years (\"Adding dates\", step 11: all_years_summary.py, then --check).")
    if k == "NOW": return ("- Range: every weekly date that can be built from 2008-01-04 on, to the end named under \"How far to build\" (dates before the first buildable one go to GATE.md). Later ranges come in later sessions, "
                           "so leave the fact sheet and generator ready to extend.")
    return f"- Range: weekly dates from 2008-01-04 to 2009-12-31{d['days']}. Later ranges ({LATER}) come in later sessions, so leave the fact sheet and generator ready to extend."

def first(d): return d.get('first', '2008-2009')

def briefs():
    others = len(T) - 1
    for i, (k, d) in enumerate(T.items()):
        lo, eu = k.lower(), bool(d["days"])
        price = f"{d['y']}, ^GSPC, SPY"
        txt = f"""Find newest code. Do retrospective analysis for {k} ({d['short']}), {first(d)}. Same rules as before.

Notes from the coordinating session ({ME}). The owner asked there for "LRCX, ORCL, PANW, SAP, CSCO, NOW, INTU", split by years, at the same quality as the existing series (MU was named), to be merged into the repository; it starts the range sessions and merges their branches.

BASE
- The newest code is {BASE}, checked out here: the collection branch claude/peaceful-feynman-bldrsl at {COMMIT} ({COUNT} stocks, merged and checked) plus reserved places for the seven new ones. Build on it. Don't merge other branches in and don't open a pull request; the coordinator merges.
- The checkout is sparse: retro/, data/, scripts/, reports/, routines/ and staging/retrospective/{k}/. Read any other path with `git show HEAD:<path>`; don't widen the checkout.
- Read CLAUDE.md, then in retro/README.md only the sections you need (it is over 10 MB; find lines with grep -n "^##* " and read by line range): "The one rule", "Retro method r2", "Adding dates (the per-year procedure)" including "A new ticker", then the method parts of the precedents below. Ticker notes are in retro/TICKERS.md, one paragraph per ticker; don't load that file whole either.

TICKER
- {k} is a new ticker, the {ordinal(N0 + i)}.
""" + "\n".join(d["notes"]).rstrip(".") + f""". For set-ups: HAL, ENI and TGT (recent new tickers: fact sheet, generator, builder, engine template, firewall entries, controls). Their facts are not {k}'s.
- These notes come from a session that knows later years: treat them as pointers to check in the filings, never as a source for a model or a fact.
- Look for guided figures in the filings themselves; a conference call that is not filed or published is not a source.
- A guide of consolidated net income in currency sets current-FY EPS over the release's diluted shares (the KMI, OKE, TRGP, VMC and IBE rule; minorities not stated in the guide are not deducted, the VST rule). Guides in another form (EBIT, sales growth, cash flow) are text.
- Prove early that Yahoo's series is the priced share for the whole window: compare closes with prices printed in the annual reports for each stretch, not only for the range. If that fails, or if the rules or missing documents would refuse more than about 30 dates that could be priced (a new listing's loss years aside), message me with the evidence before you settle for it, and go on by the rules meanwhile.
- Never use another ticker's facts, outcomes or findings (CLAUDE.md, "Tickers are separate").
- Use figures as published and the existing rules for distorted or loss years, one-offs and discontinued operations. If the rules leave too few usable years for a date, refuse it and say so.
{rng(k, d)}

FILES ({others} other sessions edit the shared files at the same time)
- Your own: retro/facts/{k}.json, retro/generators/{lo}/, retro/build_{lo}.py, retro/templates/{lo}_engine.py.tmpl, staging/retrospective/{k}/.
- retro/README.md: replace only the placeholder comment inside the "## {k} (" section, and extend that heading with the range. Keep the "<!-- end of {k} -->" line.
- retro/TICKERS.md: replace only the line between the "{k} notes" markers: at most 11 lines, details in the README. Add nothing to CLAUDE.md.
- retro/tools/firewall.py: the usage line and the OUTDIR entry for {k} are already there. Put your PLANT entry between the "<{k} plant>" and "</{k} plant>" comments, a GUIDE_PLANT entry (if the builder reads guides) between the "<{k} guide plant>" comments, and your `if TICKER == "{k}":` block between the "<{k} firewall block>" comments. Keep the comment lines, and touch nothing else in the file.
- retro/taxonomy_eras.json: add your anachronism entries directly after the entry whose term is "{d['anchor']}" (not at the end of the list), and change nothing else. Every new term is scanned against all tickers, so check with `git grep -lF "<term>" HEAD -- 'staging/retrospective/*/20*/model.py'` that no earlier model holds it before its first_seen date.
- Change no other ticker's text and no shared decision rule. If shared code seems wrong, message me first.
- Don't commit staging/retrospective/index.json: run `git checkout -- staging/retrospective/index.json` before each commit and each firewall run. The coordinator rebuilds it. Don't commit downloaded filings or PDFs.

RUNNING
- `python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/{k}/20*/ --no-index` takes many folders in one call; so does `outcome`. Cache the price files ({price}) with one single run and one single outcome before any parallel part: parallel first downloads corrupt retro/.cache.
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
- When everything is committed and pushed, the LAST commit's subject must contain DONE in capitals ("{k} {first(d)} DONE: ..."); use that word in no other subject. If you must stop early, push what you have with "DONE (stopped)" in the last subject and the reason in its body.
- Then send the coordinating session ({ME}) one short message with send_message: branch, last commit, first and last date built, dates refused, class counts, checks passed or failed, whether all is pushed, and notes for the session that builds the next range.
- End with a short summary of the same, plus the judgement calls that could carry hindsight.
"""
        open(R + f"retro/briefs/{k}.md", "w", encoding="utf-8").write(txt)
    print("briefs", len(T), [ordinal(N0 + i) for i in range(len(T))])

def sub(path, old, new):
    s = open(R + path, encoding="utf-8").read(); assert s.count(old) == 1, (path, old[:80], s.count(old))
    open(R + path, "w", encoding="utf-8").write(s.replace(old, new))

def slots(prev):
    sub("retro/README.md", f"<!-- end of {prev} -->\n", f"<!-- end of {prev} -->\n" + "".join(
        f"\n## {k} ({d['co']}): the {ordinal(N0 + i)} ticker, in staging\n\n<!-- {k} section: in progress -->\n\n<!-- end of {k} -->\n" for i, (k, d) in enumerate(T.items())))
    s = open(R + "retro/TICKERS.md", encoding="utf-8").read(); assert s.endswith(f"<!-- {prev} notes end -->\n")
    open(R + "retro/TICKERS.md", "w", encoding="utf-8").write(s + "".join(f"<!-- {k} notes start -->\n  {k} (in progress)\n<!-- {k} notes end -->\n" for k in T))
    fw = "retro/tools/firewall.py"
    u = [l for l in open(R + fw, encoding="utf-8").read().split("\n") if re.match(rf"    python3 (retro/tools/firewall.py \S+ {re.escape(prev)} |retro/generators/{prev.lower()}/firewall_{prev.lower()}.py )", l)]; assert len(u) == 1, u
    sub(fw, u[0] + "\n", u[0] + "\n" + "".join(f"    python3 retro/tools/firewall.py {d.get('fw', '2009-01-01')} {k:<12} # the {k} series ({d['co'].split(', later')[0]}) in staging/retrospective\n" for k, d in T.items()))
    line = f'          "{prev}": "staging/retrospective/{prev}",\n'
    sub(fw, line, line + "".join(f'          "{k}": "staging/retrospective/{k}",\n' for k in T))
    for tag, ind in (("plant", 9), ("guide plant", 15), ("firewall block", 4)):
        end = " " * ind + f"# </{prev} {tag}>\n"
        sub(fw, end, end + "".join(" " * ind + f"# <{k} {tag}>\n" + " " * ind + f"# </{k} {tag}>\n" for k in T))
    tax = open(R + "retro/taxonomy_eras.json", encoding="utf-8").read()
    for k, d in T.items(): assert tax.count(f'"term": "{d["anchor"]}"') == 1, (k, d["anchor"])
    print("slots reserved after", prev)

if __name__ == "__main__":
    a = sys.argv[1:]
    briefs() if a == ["briefs"] else slots(a[1]) if len(a) == 2 and a[0] == "slots" else sys.exit(__doc__)
