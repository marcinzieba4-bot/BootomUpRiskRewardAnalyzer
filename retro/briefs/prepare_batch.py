#!/usr/bin/env python3
"""
Temporary tool of the coordinating session for PRU, GD, BAX, GLW, AMAT, STT, TJX and ALL. Leaves the repository before the merge.

    python3 retro/briefs/prepare_batch.py briefs            # write the eight briefs and LATER_RANGES.md
    python3 retro/briefs/prepare_batch.py slots PREV        # reserve the places in the shared files after ticker PREV

Before "slots": merge the newest collection branch, update COUNT, COMMIT and the ordinals (N0) below, and run "briefs" again.
"""
import os, re, sys
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + "/"
ME = "session_01XUZFMmdg6TZRBnKDMYcJis"
BASE = "claude/practical-bohr-alyc6t"
COUNT, COMMIT, N0 = 193, "4cb65d5236", 196          # stocks before this batch, collection commit, first ordinal
LATER = "2010-2013, 2014-2017, 2018-2021, 2022-2026"
ONES = "first second third fourth fifth sixth seventh eighth ninth".split()
def ordinal(n):
    if n >= 200: return "two-hundredth" if n == 200 else f"two-hundred-and-{ONES[n-201]}"
    a, b = divmod(n - 100, 10); t = {5: "fift", 6: "sixt", 7: "sevent", 8: "eight", 9: "ninet"}[a]
    return f"hundred-and-{t}ieth" if b == 0 else f"hundred-and-{t}y-{ONES[b-1]}"
SEC = "SEC served edgar.py's generic client name on 2026-12-25 (data.sec.gov and www.sec.gov answered)."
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
 "PRU": dict(co="Prudential Financial, Inc.", short="Prudential Financial", y="PRU", anchor="Daklinza", days="", notes=[
   "- Prudential Financial, Inc., NYSE: PRU, SEC CIK 0001137774. " + SEC + " The fiscal year is the calendar year. Prices: Yahoo PRU, which starts with the listing of December 2001 (the company became a stock company then): the price history is shorter than ten years at the start of the range, and annual figures of years before the listing count only as a filing reports them; apply the existing rules for a short history (MET in this repository is the nearest case). Yahoo books no split.",
   "- In this range the company has two classes: the Common Stock, which reflects the Financial Services Businesses, and a Class B Stock for the Closed Block Business that is not traded. Read EPS of the Common Stock from the filings and say which line it is. The releases print net income and 'adjusted operating income' per share (without realized investment gains and losses and more), and guide the year on that basis: decide the EPS basis by the existing rules before any model is built (a company figure only if it removes one-offs alone), and show the seam. A guide on a basis that is not used is text.",
   "- In this range: investment losses, 2008 (test it as a loss year on its own report), a common-stock offering in 2009, a brokerage joint-venture stake sold at the end of 2009 (a large gain: test the year). Each from the filing that makes it public. Premiums and fees, assets under management, net investment income, book value per share with and without unrealized marks, and capital words are published every quarter: decide by the existing rules which are signals.",
   "- Precedents for method encodings: MET, AIG, CB, PGR, MRSH and BRK.B first (insurance, GAAP marks, crisis years, the operating basis), then C, BAC and MS." + GEN]),
 "GD": dict(co="General Dynamics Corporation", short="General Dynamics", y="GD", anchor="Sotyktu", days="", notes=[
   "- General Dynamics Corporation, NYSE: GD, SEC CIK 0000040533. " + SEC + " The fiscal year is the calendar year. Prices: Yahoo GD. Yahoo books splits on 1994-04-11, 1998-04-03 and 2006-03-27 (2:1 each): split records for per-share figures printed before each.",
   "- EPS is from continuing operations; discontinued operations appear in several years of the window: every year on its own report. The Q4 release or its outlook may guide the year's EPS: look in the filed releases and exhibits. " + CALL,
   "- In this range: a business-aviation services company bought in 2008, business-jet production cut in 2009, a long-running litigation over a cancelled aircraft programme (text unless a filing books it). Backlog and orders, revenue and margin by group, and the book-to-bill are published every quarter: decide by the existing rules which are signals.",
   "- Precedents for method encodings: LMT, RTX, BA and RHM first (defence and aerospace, backlog, programme charges), then HON, GE and TDG." + GEN]),
 "BAX": dict(co="Baxter International Inc.", short="Baxter International", y="BAX", anchor="Effient", days="", notes=[
   "- Baxter International Inc., NYSE: BAX, SEC CIK 0000010456. " + SEC + " The fiscal year is the calendar year. Prices: Yahoo BAX. Yahoo books a split on 2001-05-31 (2:1): split records for per-share figures printed before it. One factor follows after this range (1841:1000): it only scales Yahoo's series back to the price as traded: " + SPLIT + ".",
   "- The releases print GAAP EPS and EPS 'excluding special items', and guide the quarter and the year on the second basis: decide the EPS basis by the existing rules before any model is built (a company figure only if it removes one-offs alone), and show the seam. The window holds years with large charges (2001-2004) and a business held for sale: every year on its own report.",
   "- In this range: a blood-thinner recall in 2008 and infusion-pump charges. Each from the filing that makes it public. Sales by business and region at constant currency, gross margin and research spending are published every quarter: decide by the existing rules which are signals.",
   "- Precedents for method encodings: MDT, ABT, BSX, SYK and JNJ first (medical products, recalls, special items), then AMGN and BMY for the plasma and biologics business." + GEN]),
 "GLW": dict(co="Corning Incorporated", short="Corning", y="GLW", anchor="Basaglar", days="", notes=[
   "- Corning Incorporated, NYSE: GLW, SEC CIK 0000024741. " + SEC + " The fiscal year is the calendar year. Prices: Yahoo GLW. Yahoo books a split on 2000-10-04 (3:1): split records for per-share figures printed before it.",
   "- The window holds very large losses (2001-2004: impairments, restructuring, an asbestos settlement of a part-owned company): count the usable years for every vintage first and gate what the rules refuse (GATE.md). A large part of income is equity earnings of two part-owned companies (a display-glass venture in Korea and a silicones company): they are in net income as reported and are not other tickers' facts. The releases print EPS 'excluding special items' and guide the next quarter: decide the EPS basis by the existing rules (a company figure only if it removes one-offs alone), and show the seam.",
   "- In this range: the display-glass downturn at the end of 2008, restructuring in 2009, tax valuation allowances released (the AAPL FY2002 test and its mirror: test 2008). Glass volume and price words, sales by segment, gross margin and the equity earnings are published every quarter: decide by the existing rules which are signals.",
   "- Precedents for method encodings: INTC, TXN, MU and LRCX first (cyclical technology hardware, loss years, valuation allowances), then MMM, PPG and DOW." + GEN]),
 "AMAT": dict(co="Applied Materials, Inc.", short="Applied Materials", y="AMAT", anchor="Emgality", days="", notes=[
   "- Applied Materials, Inc., Nasdaq: AMAT, SEC CIK 0000006951. " + SEC + " The fiscal year ends on the last Sunday of October: keep the company's label (fiscal 2008 ends 2008-10-26). Prices: Yahoo AMAT. Yahoo books splits on 2000-03-16 and 2002-04-17 (2:1 each) and earlier ones: split records for per-share figures printed before each.",
   "- " + NONGAAP + " The releases guide the next quarter (sales change and an EPS range), not the year: read each guide by the existing rules for quarterly guides. The window holds loss years (fiscal 2002 and 2003): count the usable years for every vintage.",
   "- In this range: the solar equipment business built up, restructuring, fiscal 2009 (test it as a loss year on its own report). Orders, backlog, sales by segment and region, and gross margin are published every quarter: decide by the existing rules which are signals.",
   "- Precedents for method encodings: LRCX and ASML first (semiconductor equipment, orders and backlog, quarterly guides), then MU, INTC, TXN and QCOM." + GEN]),
 "STT": dict(co="State Street Corporation", short="State Street", y="STT", anchor="Rezvoglar", days="", notes=[
   "- State Street Corporation, NYSE: STT, SEC CIK 0000093751. " + SEC + " The fiscal year is the calendar year. Prices: Yahoo STT. Yahoo books splits on 1997-05-29 and 2001-05-31 (2:1 each): split records for per-share figures printed before each.",
   "- The releases print GAAP EPS and 'operating-basis' EPS, and state yearly goals for revenue and EPS growth on the second basis: decide the EPS basis by the existing rules before any model is built (a company figure only if it removes one-offs alone), and show the seam; goals in words or on an unused basis are text. A custody bank was bought in July 2007 (shares issued, merger costs).",
   "- In this range: support for funds and unrealized losses on securities and on off-balance-sheet conduits, government preferred stock issued and repaid, common-stock offerings, the conduits consolidated in May 2009 with an extraordinary loss (test 2009 on its own report: which EPS line the rules use), a dividend cut. Each from its own filing. Assets under custody and under management, fee revenue by line, net interest revenue and margin, and capital ratios are published every quarter: decide by the existing rules which are signals.",
   "- Precedents for method encodings: BNY first (the other custody bank, built in this repository: its facts are not STT's), then SCHW, MS, GS and BLK, then USB, JPM, WFC, BAC and C." + GEN]),
 "TJX": dict(co="The TJX Companies, Inc.", short="TJX", y="TJX", anchor="Tafinlar", days="", notes=[
   "- The TJX Companies, Inc., NYSE: TJX, SEC CIK 0000109198. " + SEC + " The fiscal year ends on the Saturday nearest 31 January: keep the company's label (fiscal 2008 ends 2008-01-26); some years have 53 weeks, which the filings name. Prices: Yahoo TJX. Yahoo books splits on 1997-06-27, 1998-06-26 and 2002-05-09 (2:1 each): split records for per-share figures printed before each. Two splits follow after this range: they only scale Yahoo's series back to the price as traded: " + SPLIT + ".",
   "- EPS is from continuing operations; the releases also print EPS without named items (a computer-intrusion provision in fiscal 2008) and guide the quarter and the year in EPS ranges: each guide is a fact of its day; use a company figure only if it removes one-offs alone. A chain was sold in 2008 (discontinued operations: recast years only from the filings that carry them).",
   "- Comparable-store sales (monthly sales releases are 8-Ks or press releases: use what is filed), sales by division, margins, inventories and store counts are published: decide by the existing rules which are signals.",
   "- Precedents for method encodings: TGT, COST, WMT, HD and LOW first (retail, fiscal years ending in January, comparable sales, 53-week years), then NKE and SBUX." + GEN]),
 "ALL": dict(co="The Allstate Corporation", short="Allstate", y="ALL", anchor="Kymriah", days="", notes=[
   "- The Allstate Corporation, NYSE: ALL, SEC CIK 0000899051. " + SEC + " The fiscal year is the calendar year. Prices: Yahoo ALL (the listing is of June 1993). Yahoo books a split on 1998-07-02 (2:1): split records for per-share figures printed before it.",
   "- The releases print net income and 'operating income' per share (without realized capital gains and losses and more), and guide the year by a combined-ratio range, not EPS: decide the EPS basis by the existing rules before any model is built (a company figure only if it removes one-offs alone), and show the seam. A guide that is not EPS or net income is text.",
   "- In this range: investment losses and 2008 (test it as a loss year on its own report), a dividend cut in 2009, catastrophe losses (2005 inside the window: a year of very large hurricanes that recur in kind; apply the rule TRV, CB and PGR use). Each from the filing that makes it public. Premiums written, policies in force, the combined ratio with and without catastrophes and prior-year development, net investment income and book value per share are published every quarter: decide by the existing rules which are signals.",
   "- Precedents for method encodings: TRV, PGR, CB, AIG and BRK.B first (property-casualty insurance, combined ratios, catastrophe years), then MET for the life and annuity business." + GEN]),
}
# For the prompts of the later sessions only: things to look for in the filings of those years. Never a source.
LATER_POINTERS = {
 "PRU": {"2010-2013": "a Japanese life business bought from another insurer in February 2011 and an individual life business in January 2013; large pension risk transfers (2012); 2013 (test it as a loss year: derivative and currency marks)", "2014-2017": "the Class B Stock repurchased in January 2015 (which EPS line from then); the Tax Act", "2018-2021": "a reserve charge for long-term care; an online distributor bought in 2019 and its goodwill written off; the Korean and Taiwanese businesses sold; the full-service retirement business agreed for sale (2021); COVID", "2022-2026": "2022 (test it as a loss year); the insurance accounting standard of 2023 (recast years: from the filings that carry them); the retirement sale closed in April 2022; the online distributor wound down (2024); any regulatory matter in Japan the filings report"},
 "GD": {"2010-2013": "2012 (a goodwill impairment of about $2B: test it as a loss year on its own report); guides in the January outlook", "2014-2017": "the settlement of the cancelled-aircraft litigation (discontinued operations); large buybacks; the Tax Act", "2018-2021": "an IT services company bought in April 2018; new business-jet models; COVID", "2022-2026": "delays in certifying a new jet; submarine programmes; supply chain words"},
 "BAX": {"2010-2013": "infusion-pump recall charges (2010); a dialysis company bought in September 2013", "2014-2017": "the biopharmaceuticals business distributed on 2015-07-01 (Yahoo's 1841:1000 is that distribution: the spin-off rule of ABT, COP, HPQ, EBAY and MET; discontinued operations and recast years from their filings; the retained stake exchanged in 2016 with very large gains: test 2016 by the mirror test; the distributed company is no ticker here and none of its facts are Baxter's); the Tax Act", "2018-2021": "the restatement of 2019 (currency gains: which filing restates which years, each a vintage of its own day; a late 10-K); COVID; a hospital-equipment company bought in December 2021", "2022-2026": "goodwill impairments and 2022 (test it as a loss year); a contract-manufacturing business sold in 2023 (a gain: test the year); the kidney-care business sold in January 2025 (discontinued operations); a hurricane at a plant (2024); an infusion pump on hold (2025); a dividend cut"},
 "GLW": {"2010-2013": "equity earnings falling with display-glass prices; the company's 'core' measure from 2013 (decide whether it removes one-offs alone: it also resets currency)", "2014-2017": "the Korean display venture bought out in January 2014 (convertible preferred issued); the silicones stake exchanged in 2016 (a very large gain: test 2016 by the mirror test); 2017 (the Tax Act: test it as a loss year)", "2018-2021": "COVID in 2020 (test the year); the preferred converted and shares repurchased from its holder (2021)", "2022-2026": "a display price rise; a growth plan of 2024 and optical demand from data centres (the GENAI reading from the company's own words); any deal the filings show"},
 "AMAT": {"2010-2013": "an implant company bought in November 2011; solar impairments and fiscal 2012-2013 (test each year); a merger with a Japanese equipment maker agreed in September 2013", "2014-2017": "that merger ended in April 2015; a display boom; large buybacks", "2018-2021": "the Tax Act in fiscal 2018 (test the year); a Japanese company agreed to be bought in 2019 and the deal ended in March 2021 (a termination fee); COVID and shortages", "2022-2026": "export rules on China from October 2022; subpoenas and any settlement the filings report; GENAI reading from the company's own words"},
 "STT": {"2010-2013": "two servicing businesses bought in 2010; a securities repositioning loss in December 2010; cost programmes; currency-pricing litigation", "2014-2017": "charges for currency pricing and invoicing matters (years restated or revised: from the filings that carry them); an asset manager bought in 2016; the Tax Act", "2018-2021": "a software company bought in 2018 (shares issued); COVID and fee waivers; a deal for another bank's servicing business agreed in September 2021", "2022-2026": "that deal ended in November 2022; the FDIC special assessment; securities repositionings; preferred-stock changes"},
 "TJX": {"2010-2013": "a chain closed (fiscal 2011-2012 charges); the split of 2012-02-03; an online retailer bought in December 2012; the 53-week fiscal 2013", "2014-2017": "pension settlement charges; an Australian chain bought (2015); the 53-week fiscal 2018 and the Tax Act", "2018-2021": "the split of 2018-11-07; stores closed for COVID, fiscal 2021 (test it: near zero) and the dividend suspended and restored", "2022-2026": "the write-down of a stake in a Russian retailer (2022); the 53-week fiscal 2024; joint ventures abroad; tariffs"},
 "ALL": {"2010-2013": "the catastrophes of 2011; an online insurer bought in October 2011; a life subsidiary sold (a loss on sale: 2013)", "2014-2017": "a protection-plan company bought in January 2017; the hurricanes of 2017; the Tax Act", "2018-2021": "equity marks in net income from 2018; a large insurer bought in January 2021; the life and annuity businesses sold in 2021 (discontinued operations, a large loss: test the year; recast years from their filings)", "2022-2026": "2022 and 2023 (test each as a loss year); the insurance accounting standard of 2023 (recast years); two benefits businesses sold in 2025 (gains: test the year); rate increases"},
}
KEYS = list(T)
assert set(LATER_POINTERS) == set(T)

def rng(k, d):
    if k == "__none__": return ("- Range: every weekly date that can be built from 2008-01-04 to 2026-12-18, the last complete week (dates before the first buildable one go to GATE.md). No later session follows: this one also closes "
                            "FINDINGS.md with the section across all years (\"Adding dates\", step 11: all_years_summary.py, then --check).")
    return f"- Range: weekly dates from 2008-01-04 to 2009-12-31{d['days']}. Later ranges ({LATER}) come in later sessions, so leave the fact sheet and generator ready to extend."

def first(d): return d.get('first', '2008-2009')

def briefs():
    others = len(T) - 1
    for i, (k, d) in enumerate(T.items()):
        lo, eu = k.lower(), bool(d["days"])
        price = f"{d['y']}, ^GSPC, SPY"
        txt = f"""Find newest code. Do retrospective analysis for {k} ({d['short']}), {first(d)}. Same rules as before.

Notes from the coordinating session ({ME}). The owner asked there for the stocks the history lacks ("in 2008 there should be other stocks set than we are having now") and for sessions that generate their analyses. The coordinator took them from the holdings lists the SPDR S&P 500 ETF Trust filed with the SEC: the 50 largest holdings at 30 September 2007, 2009, 2013, 2017 or 2021 that the repository lacked were built first (GE, DIS, AIG, HPQ, MDT, CVS, USB, FNMA), then eight among the 100 largest at one of those dates (MET, BNY, PNC, EBAY, BIIB, APA, FDX, TRV); these are the next of those hundred still priced by Yahoo (PRU, GD, BAX, GLW, AMAT, STT, TJX, ALL; see retro/HISTORICAL_UNIVERSE.md). That list is how the ticker was chosen and nothing more: no weight, rank or holding of it enters a model. The work is split by years, at the same quality as the existing series; the coordinator starts the range sessions and merges their branches.

BASE
- The newest code is {BASE}, checked out here: the default branch claude/worst-case-valuation-analysis-5owe6 at {COMMIT} with GE, DIS, AIG, HPQ, MDT, CVS, USB, FNMA, MET, BNY, PNC, EBAY, BIIB, APA, FDX and TRV merged in ({COUNT} stocks, merged and checked) plus reserved places for the eight new ones. Build on it. Don't merge other branches in and don't open a pull request; the coordinator merges.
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
    u = [l for l in open(R + fw, encoding="utf-8").read().split("\n") if re.match(rf"    python3 (retro/tools/firewall.py \S+ {re.escape(prev)} |retro/generators/{prev.lower()}/firewall_{prev.lower()}.py )", l)]; assert u, u
    sub(fw, u[-1] + "\n", u[-1] + "\n" + "".join(f"    python3 retro/tools/firewall.py {d.get('fw', '2009-01-01')} {k:<12} # the {k} series ({d['co'].split(', later')[0]}) in staging/retrospective\n" for k, d in T.items()))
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
