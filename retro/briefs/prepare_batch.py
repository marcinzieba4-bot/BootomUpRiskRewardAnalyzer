#!/usr/bin/env python3
"""
Temporary tool of the coordinating session for MET, BNY, PNC, EBAY, BIIB, APA, FDX and TRV. Leaves the repository before the merge.

    python3 retro/briefs/prepare_batch.py briefs            # write the eight briefs and LATER_RANGES.md
    python3 retro/briefs/prepare_batch.py slots PREV        # reserve the places in the shared files after ticker PREV

Before "slots": merge the newest collection branch, update COUNT, COMMIT and the ordinals (N0) below, and run "briefs" again.
"""
import os, re, sys
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + "/"
ME = "session_01XUZFMmdg6TZRBnKDMYcJis"
BASE = "claude/practical-bohr-alyc6t"
COUNT, COMMIT, N0 = 185, "4cb65d5236", 188          # stocks before this batch, collection commit, first ordinal
LATER = "2010-2013, 2014-2017, 2018-2021, 2022-2026"
ONES = "first second third fourth fifth sixth seventh eighth ninth".split()
def ordinal(n):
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
 "MET": dict(co="MetLife, Inc.", short="MetLife", y="MET", anchor="NovoThirteen", days="", notes=[
   "- MetLife, Inc., NYSE: MET, SEC CIK 0001099219. " + SEC + " The fiscal year is the calendar year. Prices: Yahoo MET, which starts with the listing of April 2000 (the company became a stock company then): the price history is shorter than ten years at the start of the range, and annual figures of years before the listing count only as a filing reports them; apply the existing rules for a short history. Yahoo books no split in the window. One factor follows after this range (1122:1000): it only scales Yahoo's series back to the price as traded: " + SPLIT + ".",
   "- The releases print net income and 'operating earnings' per share (without net investment gains and losses and some derivative marks), and the December outlook 8-Ks guide the next year on that basis: decide the EPS basis by the existing rules before any model is built (a company figure only if it removes one-offs alone), and show the seam. A guide on a basis that is not used is text.",
   "- In this range: investment and derivative losses, a common-stock offering (October 2008), 2009 (test it as a loss year on its own report). Each from the filing that makes it public. Premiums and fees, net investment income, book value per share with and without unrealized marks, and capital words are published every quarter: decide by the existing rules which are signals.",
   "- Precedents for method encodings: AIG, CB, PGR, MRSH and BRK.B first (insurance, GAAP marks, crisis years), then C, BAC and MS." + GEN]),
 "BNY": dict(co="The Bank of New York Mellon Corporation", short="Bank of New York Mellon", y="BNY", anchor="Sogroya", days="", notes=[
   "- The Bank of New York Mellon Corporation, SEC CIK 0001390777, formed on 2007-07-01 by the merger of The Bank of New York Company, Inc. (SEC CIK 0000009626) and Mellon Financial Corporation. In this range the stock trades on the New York Stock Exchange under BK: each model prints the exchange and symbol of its own date, from the filings; BNY is only the repository's folder name and Yahoo's symbol today. " + SEC + " The fiscal year is the calendar year. Prices: Yahoo BNY. Yahoo books a split on 1998-08-14 (2:1) and a factor of 9434:10000 on 2007-07-02: by the filings that is the merger's exchange ratio for Bank of New York holders (0.9434 share each), a real change of the share. Find out from the filings whose history the 10-K carries before the merger and on which share basis, restate nothing the filings do not restate, and prove the closes against the price tables in the annual reports for each stretch (before and after 2007-07-02).",
   "- 2007 holds half a year of the merged company and merger and integration charges; the releases print EPS and EPS without those charges and without intangible amortization: use a company figure only if it removes one-offs alone (a figure that also removes amortization is not used). In this range: securities write-downs, support agreements for funds, government preferred stock issued and repaid, a securities restructuring in 2009 (test 2009 as a loss year on its own report), a dividend cut. Each from its own filing. There is no EPS guide in numbers.",
   "- Assets under custody and under management, fee revenue by line, net interest revenue and margin, the provision, capital ratios are published every quarter: decide by the existing rules which are signals.",
   "- Precedents for method encodings: SCHW, MS, GS and BLK first (fee businesses, custody and asset management), then USB, JPM, WFC, BAC and C (banks through the crisis, government capital, dividend cuts)." + GEN]),
 "PNC": dict(co="The PNC Financial Services Group, Inc.", short="PNC Financial Services", y="PNC", anchor="Kombiglyze", days="", notes=[
   "- The PNC Financial Services Group, Inc., NYSE: PNC, SEC CIK 0000713676. " + SEC + " The fiscal year is the calendar year. Prices: Yahoo PNC, with no split booked.",
   "- The window holds restatements of 2001-2002 and, in 2006, a very large gain when an asset manager it controlled merged and left the consolidated accounts (test 2006 with the AAPL FY2002 test's logic for one-off gains, every year on its own report; the stake stays as an equity investment: that company is another ticker and its facts are not PNC's). Banks bought in 2007 and a much larger one on 2008-12-31 (shares and government preferred stock issued, conforming provision): each from the filing that makes it public. There is no EPS guide in numbers; outlook words and percentage ranges for revenue or expenses are read by the existing rules.",
   "- Net interest margin, net charge-offs and non-performing assets, the provision, loans and deposits, fee revenue, the efficiency ratio and capital ratios are published every quarter: decide by the existing rules which are signals.",
   "- Precedents for method encodings: USB, WFC, JPM, BAC and C first (banks through the crisis, provisions, government capital, dividend cuts), then SCHW and MS." + GEN]),
 "EBAY": dict(co="eBay Inc.", short="eBay", y="EBAY", anchor="Zurampic", days="", notes=[
   "- eBay Inc., Nasdaq: EBAY, SEC CIK 0001065088. " + SEC + " The fiscal year is the calendar year. Prices: Yahoo EBAY, which starts with the listing of September 1998: the price history is shorter than ten years in 2008; apply the existing rules for a short history, and take annual figures of years before the listing only as a filing reports them. Yahoo books splits on 1999-03-02 (3:1), 2000-05-25 (2:1), 2003-08-29 (2:1) and 2005-02-17 (2:1): split records for per-share figures printed before them. One factor follows after this range (2376:1000): it only scales Yahoo's series back to the price as traded: " + SPLIT + ".",
   "- The releases guide the next quarter and the year in ranges for revenue, GAAP EPS and non-GAAP EPS: the GAAP range counts as filed. " + NONGAAP + " 2007 holds a large impairment of a communications business (test the year), and that business is sold in 2009 (a gain: test 2009 too); a credit business is bought in 2008. Each from its own filing.",
   "- Gross merchandise volume, active users, listings, payment volume and the take rate, segment revenue (marketplaces, payments, communications) are published every quarter: decide by the existing rules which are signals. The payments business is part of eBay in this range; PYPL in the repository is a later company and none of its facts are eBay's.",
   "- Precedents for method encodings: AMZN, GOOG, BKNG and META first (internet platforms, GAAP and non-GAAP guides, short listings), then CSCO, ORCL and INTU." + GEN]),
 "BIIB": dict(co="Biogen Idec Inc., later Biogen Inc.", short="Biogen Idec", y="BIIB", anchor="Enhertu", days="", notes=[
   "- In this range the company is Biogen Idec Inc., Nasdaq: BIIB, SEC CIK 0000875045: no model of these years may print a later company name. The registrant is the former IDEC Pharmaceuticals Corporation, which merged with Biogen, Inc. on 2003-11-12: find out from the filings whose history the 10-Ks carry before it and whose share Yahoo's series is (prove the closes against the price tables in the 10-Ks for each stretch). " + SEC + " The fiscal year is the calendar year. Prices: Yahoo BIIB. Yahoo books splits on 1999-12-21 (2:1) and 2001-01-18 (3:1): split records for per-share figures printed before them. Yahoo books no later factor; a distribution of a business after this range is a scoring matter for a later session.",
   "- 2003 is a loss year by the merger's in-process R&D charge, and later years hold such charges and impairments: every year on its own report by the existing rules. The releases guide the year in GAAP and non-GAAP EPS: the GAAP guide counts as filed. " + NONGAAP,
   "- Product revenue by medicine, the share of a partnered cancer medicine's profits, patient numbers and safety statements on a multiple-sclerosis medicine are published: decide by the existing rules which are signals. A proxy contest and offers for the company are events of their own filings.",
   "- Precedents for method encodings: AMGN, GILD, VRTX and ABBV first (biotechnology, product concentration, in-process R&D), then BMY, LLY and MRK." + GEN]),
 "APA": dict(co="Apache Corporation, later APA Corporation", short="Apache", y="APA", anchor="ALTUVIIIO", days="", notes=[
   "- In this range the company is Apache Corporation, NYSE: APA, SEC CIK 0000006769: no model of these years may print a later company name, registrant or exchange. " + SEC + " The fiscal year is the calendar year. Prices: Yahoo APA. Yahoo books a 10% stock dividend on 2001-12-27 (11:10), a 5% stock dividend on 2003-03-10 (105:100) and a split on 2004-01-15 (2:1): split records for per-share figures printed before them, by the filings. No factor follows.",
   "- The company uses full-cost accounting: a ceiling write-down in the fourth quarter of 2008 and another in the first quarter of 2009 (test 2008 as a distorted year and 2009 as a loss year, each on its own report). The releases also print 'adjusted earnings': use a company figure only if it removes one-offs alone. There is no EPS guide; production and capital guides are text unless a rule reads them.",
   "- Production by region, realized oil and gas prices, costs per barrel, reserves and their replacement (yearly), capital spending are published: decide by the existing rules which are signals.",
   "- Precedents for method encodings: OXY, COP, DVN and FANG first (producers, write-downs, loss years, price-driven EPS), then CVX, XOM and HAL." + GEN]),
 "FDX": dict(co="FedEx Corporation", short="FedEx", y="FDX", anchor="PRALUENT", days="", notes=[
   "- FedEx Corporation, NYSE: FDX, SEC CIK 0001048911 (the holding company formed in 1998; find out from the filings what the 10-Ks carry before it). " + SEC + " The fiscal year ends on 31 May: keep the company's label (fiscal 2008 ends 2008-05-31). Prices: Yahoo FDX. Yahoo books a split on 1999-05-07 (2:1): split records for per-share figures printed before it. One factor follows long after this range (1241:1000): it only scales Yahoo's series back to the price as traded: " + SPLIT + ".",
   "- The releases guide the next quarter and the fiscal year in EPS ranges; guides are cut, narrowed and at times not given inside this range: each is a fact of its day. Fiscal 2008 holds a large impairment of the office and print business and fiscal 2009 further impairments: test each year on its own report; use a company figure only if it removes one-offs alone.",
   "- Average daily package volume and revenue per package by service (express, ground), freight shipments and yield, fuel words, capital spending and aircraft orders are published every quarter: decide by the existing rules which are signals.",
   "- Precedents for method encodings: UPS and UNP first (transport volumes and yields, guides in ranges), then CAT, BA, HON and WMT (fiscal years off the calendar)." + GEN]),
 "TRV": dict(co="The Travelers Companies, Inc.", short="Travelers", y="TRV", anchor="TRIKAFTA", days="", notes=[
   "- The Travelers Companies, Inc., NYSE: TRV, SEC CIK 0000086312. The registrant is the former St. Paul Companies, which merged with Travelers Property Casualty Corp. on 2004-04-01 (then The St. Paul Travelers Companies, Inc., another symbol) and took the present name and symbol in February 2007: find out from the filings whose history the 10-Ks carry before the merger (it may be the other company's, as the accounting acquirer) and whose share Yahoo's series is; restate nothing the filings do not restate, and prove the closes against the price tables in the annual reports for each stretch. " + SEC + " The fiscal year is the calendar year. Prices: Yahoo TRV. Yahoo books a split on 1998-05-12 (2:1): decide by the filings whether it belongs to the share whose history the window uses.",
   "- The releases print net income and 'operating income' per share (without realized investment gains and losses), and the Q4 release or an outlook 8-K may guide the year on that basis: decide the EPS basis by the existing rules before any model is built, and show the seam. 2004 holds merger charges and reserve additions: every year on its own report.",
   "- Net written premiums, the combined ratio with and without catastrophes and prior-year development, catastrophe losses, net investment income, book value per share and buybacks are published every quarter: decide by the existing rules which are signals.",
   "- Precedents for method encodings: CB, PGR, AIG, BRK.B and MRSH first (property-casualty insurance, combined ratios, catastrophe years)." + GEN]),
}
# For the prompts of the later sessions only: things to look for in the filings of those years. Never a source.
LATER_POINTERS = {
 "MET": {"2010-2013": "the life insurer bought from another insurer on 2010-11-01 (shares and equity units issued); derivative losses in GAAP income; the bank given up; guides on the operating basis", "2014-2017": "the plan of January 2016 to separate the US retail business and its distribution on 2017-08-04 (Yahoo's 1122:1000 is that distribution: the spin-off rule; discontinued operations and recast years from their filings); the Tax Act", "2018-2021": "a reserve error and a material weakness (2018); 'adjusted earnings'; the property-casualty business sold (2021); COVID", "2022-2026": "the insurance accounting standard of 2023 (recast years: from the filings that carry them); reinsurance of a block; a new strategy and targets"},
 "BNY": {"2010-2013": "two servicing businesses bought in 2010 (one from another bank in the repository: its facts are not this ticker's); currency-pricing litigation; a tax court ruling and its charge (2013); fee waivers", "2014-2017": "restructuring and litigation charges; a new chief executive in 2017; the Tax Act", "2018-2021": "fee waivers and COVID; buybacks after each capital review", "2022-2026": "charges on Russia and a goodwill impairment (2022: test the year); the FDIC special assessment; the brand BNY and the symbol's change from BK (find each filing: the model prints the symbol of its date)"},
 "PNC": {"2010-2013": "the servicing business sold in 2010 (discontinued operations, a gain) and the government preferred redeemed; a Canadian bank's US unit bought in March 2012; mortgage repurchase and foreclosure charges", "2014-2017": "the Tax Act; a card-network share exchange; expense programmes", "2018-2021": "the credit-loss standard and reserve build of 2020; the asset-manager stake sold in May 2020 (discontinued operations, a very large gain: test the year); a Spanish bank's US unit bought on 2021-06-01", "2022-2026": "the regional-bank stress of 2023 and the FDIC special assessment; securities repositioning; a deal announced in 2025 if the filings show one"},
 "EBAY": {"2010-2013": "an e-commerce services company bought in 2011; the gain on the communications stake (2011: test the year); mobile and payments growth; guides in both forms", "2014-2017": "a tax charge on foreign earnings (2014: test the year); the payments business distributed on 2015-07-17 (Yahoo's 2376:1000 is that distribution: the spin-off rule; discontinued operations and recast years from their filings; PYPL is another ticker); the enterprise unit sold; a very large deferred-tax benefit in 2016 (the AAPL FY2002 test); the Tax Act (2017)", "2018-2021": "the first dividend (2019); the ticket business sold in 2020 and the classifieds business in 2021 (discontinued operations, gains, shares and warrants received: marks through income); payments managed by eBay itself", "2022-2026": "marks on the shares and warrants received (a loss year in 2022: test it); those stakes sold; layoffs; GENAI reading from the company's own words"},
 "BIIB": {"2010-2013": "restructuring of 2010; new medicines approved in 2013; full rights to the multiple-sclerosis medicine bought in 2013", "2014-2017": "the name Biogen Inc. (March 2015); the haemophilia business distributed on 2017-02-01 (Yahoo books no factor: check how the price series and the scoring treat it; discontinued operations from the filings); the Tax Act", "2018-2021": "an Alzheimer's trial stopped and revived (2019); generics of the main medicine (2020); the approval of June 2021 and what followed", "2022-2026": "write-offs on the Alzheimer's medicine; the gain on a biosimilars stake (2022: test the year); a company bought in 2023; a partner's Alzheimer's medicine; cost programmes"},
 "APA": {"2010-2013": "three acquisitions of 2010 (shares issued); a company bought in 2012; asset sales of 2013 and a stake in the Egyptian business sold", "2014-2017": "write-downs and loss years 2014-2016: count the usable years for every vintage and gate what the rules refuse; the Australian and LNG businesses sold (discontinued operations); a new play announced in 2016", "2018-2021": "a midstream company formed; the dividend cut of March 2020 and the loss of 2020; the holding company APA Corporation (SEC CIK 0001841666) from 2021-03-01 and the move to Nasdaq (find each filing)", "2022-2026": "a producer bought in April 2024 (shares issued); North Sea charges; asset sales; a discovery offshore South America"},
 "FDX": {"2010-2013": "pension costs; aircraft retirements and a business realignment charge (fiscal 2013)", "2014-2017": "mark-to-market pension accounting adopted in fiscal 2015 (earlier years recast: which filing, which day; then decide whether the company's adjusted EPS removes one-offs alone); a European carrier bought in May 2016; a cyberattack in 2017", "2018-2021": "the Tax Act; a large customer's contracts ended (2019); the fiscal 2020 guide cut and withdrawn; COVID", "2022-2026": "cost programmes; the operating companies merged in June 2024; the freight business's separation announced in December 2024 and done on 2026-06-01 (Yahoo's 1241:1000 is that distribution: the spin-off rule; discontinued operations and recast years from their filings); tariffs"},
 "TRV": {"2010-2013": "large buybacks; the catastrophe years 2011 and 2012; a Canadian insurer bought in 2013", "2014-2017": "a Brazilian venture; the catastrophes of 2017; the Tax Act", "2018-2021": "whether a yearly guide is still given; catastrophes; COVID", "2022-2026": "reserve charges; a cyber underwriter bought in 2024; the wildfires of January 2025; the Canadian business sold (find the filing)"},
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

Notes from the coordinating session ({ME}). The owner asked there for the stocks the history lacks ("in 2008 there should be other stocks set than we are having now") and for sessions that generate their analyses. The coordinator took them from the holdings lists the SPDR S&P 500 ETF Trust filed with the SEC: the 50 largest holdings at 30 September 2007, 2009, 2013, 2017 or 2021 that the repository lacked were built first (GE, DIS, AIG, HPQ, MDT, CVS, USB, FNMA); these are the next, among the 100 largest at one of those dates and still priced by Yahoo (MET, BNY, PNC, EBAY, BIIB, APA, FDX, TRV; see retro/HISTORICAL_UNIVERSE.md). That list is how the ticker was chosen and nothing more: no weight, rank or holding of it enters a model. The work is split by years, at the same quality as the existing series; the coordinator starts the range sessions and merges their branches.

BASE
- The newest code is {BASE}, checked out here: the default branch claude/worst-case-valuation-analysis-5owe6 at {COMMIT} with GE, DIS, AIG, HPQ, MDT, CVS, USB and FNMA merged in ({COUNT} stocks, merged and checked) plus reserved places for the eight new ones. Build on it. Don't merge other branches in and don't open a pull request; the coordinator merges.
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
