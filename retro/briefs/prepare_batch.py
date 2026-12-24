#!/usr/bin/env python3
"""
Temporary tool of the coordinating session for QCOM, TXN, PLTR, MRVL and ASML. Leaves the repository before the merge.

    python3 retro/briefs/prepare_batch.py briefs            # write the five briefs and LATER_RANGES.md
    python3 retro/briefs/prepare_batch.py slots PREV        # reserve the places in the shared files after ticker PREV

Before "slots": merge the newest collection branch, update COUNT, COMMIT and the ordinals (N0) below, and run "briefs" again.
"""
import os, re, sys
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + "/"
ME = "session_01XUZFMhsRy4f8rMax7qenU6"
BASE = "claude/funny-galileo-x5owzh"
COUNT, COMMIT, N0 = 172, "1e9843b65c", 175          # stocks before this batch, collection commit, first ordinal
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
 "QCOM": dict(co="Qualcomm Incorporated", short="Qualcomm", y="QCOM", anchor="Consumer Direct Offense", days="", notes=[
   "- Qualcomm Incorporated, Nasdaq: QCOM, SEC CIK 0000804328. " + SEC + " The fiscal year ends on the last Sunday of September (52 or 53 weeks): keep the company's label. Prices: Yahoo QCOM. Yahoo books splits inside the ten-year window on 1999-05-11 (2:1), 1999-12-31 (4:1) and 2004-08-16 (2:1): split records for per-share figures printed before them. No factor follows. Yahoo also books a distribution on 1998-09-24 (a spin-off: a distribution, not a split) and quarterly dividends from 2003.",
   "- The window holds weak years around FY2001 (goodwill, investment losses, a possible loss year): apply the existing rules for loss years, one-offs and the anchor to each year on its own report, and say which years are out and why. FY2009 carries a large litigation settlement and tax items: read its own release and 10-K; a 10-K/A follows on 2009-12-22 (say what it changes).",
   "- Four reported segments (chips, licensing, wireless internet, strategic investments). MSM chip shipments, licensees' reported device sales, segment revenue and pre-tax margins are published every quarter: decide by the existing rules which are signals. The licence dispute and agreement with Nokia (2007-2008), and the litigation with Broadcom, enter only from the filings that make each step public.",
   "- The releases guide the next quarter and the year in ranges, for GAAP and for pro forma figures: the GAAP range counts as filed, and a withdrawn or suspended yearly guide is a fact of its day. The pro forma figures leave out the investment segment, share-based compensation and tax items. Figures that also remove stock-based compensation or amortization are not used (the AVGO, PFE, V, NFLX and MRNA rule); decide the EPS basis by the existing rules before any model is built, and show the seam (share-based pay enters GAAP figures with FY2006).",
   "- Precedents for method encodings: MU first (a chip company at the quality the owner named), then INTU and ADBE (GAAP ranges in the release beside non-GAAP ones), NVDA, AMD, INTC and LRCX (fiscal weeks, chip segments, inventories)." + GEN]),
 "TXN": dict(co="Texas Instruments Incorporated", short="Texas Instruments", y="TXN", anchor="NVLink", days="", notes=[
   "- Texas Instruments Incorporated, SEC CIK 0000097476. " + SEC + " In this range the shares trade on the New York Stock Exchange as TXN: each model prints the exchange of its own date, from the filings. The fiscal year is the calendar year. Prices: Yahoo TXN. Yahoo books splits inside the ten-year window on 1999-08-17 (2:1) and 2000-05-23 (2:1): split records for per-share figures printed before them (the 2:1 of 1997-11-24 lies before it). No factor follows.",
   "- 2001 and 2002 look like loss years inside the window: apply the existing rules for loss years, one-offs and the anchor to each year on its own report. The Sensors & Controls business was sold in 2006 (discontinued operations with a large gain): continuing operations where the filings report them, each year from the latest filing public on the date.",
   "- The releases guide the next quarter in ranges (revenue and EPS at GAAP), and a mid-quarter 8-K (item 7.01, around the tenth of March, June, September and December) narrows them: read every 8-K, not only the quarterly results. Late 2008 and 2009 bring restructuring charges: the company states their effect per share. Yearly guidance is limited to items such as R&D, capital spending, depreciation and the tax rate (text).",
   "- Orders, book-to-bill, segment revenue (segments were recast inside or near this range: find the filing and its day), gross margin, inventory days and buybacks are published every quarter: decide by the existing rules which are signals. Dividends are paid every quarter through the whole window and rise in this range: each increase from the filing that announces it.",
   "- Precedents for method encodings: MU first (a cyclical chip company, loss years, the quality the owner named), then INTC (guides, large chip maker, buybacks), LRCX, AMD, NVDA and CAT (orders)." + GEN]),
 "PLTR": dict(co="Palantir Technologies Inc.", short="Palantir", y="PLTR", anchor="Airbus SE", days="", first="2008-2026", fw="2026-12-19", notes=[
   "- Palantir Technologies Inc., Class A, SEC CIK 0001321655. " + SEC + " Prices: Yahoo PLTR, whose series starts on 2020-09-30, the first trading day of the direct listing (New York Stock Exchange; the listing moved to Nasdaq later: each model prints the exchange of its own date, from the filings). No split. The fiscal year is the calendar year. No dividend to date by Yahoo.",
   "- This one session builds the whole history, because the company has few usable years: by the SEC's data the years to 2022 are GAAP losses and 2023 is the first profit (diluted EPS $0.09, results of 2024-02-05).",
   *IPO,
   "- Test 2023, 2024 and 2025 for one-offs on their own releases and 10-Ks (interest income on cash is no one-off by itself; gains on securities, warrants, stock-appreciation and employer payroll taxes on share-based pay need a reading by the existing rules). Every early date rests on one very small EPS: report what that does to P/E, bounds and classes, and do not tune.",
   "- Results come after the close in an 8-K with ranges for the next quarter and the year (revenue, US commercial revenue, adjusted income from operations, adjusted free cash flow) and words on GAAP profit: check what each figure excludes. The releases print adjusted EPS beside GAAP EPS. Figures that also remove stock-based compensation or amortization are not used (the AVGO, PFE, V, NFLX and MRNA rule); decide the EPS basis by the existing rules before any model is built, and show the seam. Government and commercial revenue, US revenue, customer count, net dollar retention, remaining performance obligation and deal value are published every quarter: decide by the existing rules which are signals.",
   "- The era theme GENAI is live for every buildable date: decide from the company's own filings whether it is a threat, a product or out of scope, and record the reading either way.",
   "- Precedents for method encodings: PANW, UBER, TSLA and MRNA first (listing, loss years, the gate, one year of history and the bounds rules), then PYPL and KHC, NOW, CRM and ADBE (subscriptions, RPO, guides in the release)." + GEN]),
 "MRVL": dict(co="Marvell Technology Group Ltd., later Marvell Technology, Inc.", short="Marvell", y="MRVL", anchor="IQOS 3", days="", notes=[
   "- In this range the company is Marvell Technology Group Ltd. (Bermuda), Nasdaq: MRVL, SEC CIK 0001058057 (filings from 2000-03): no model of these years may print the later company name. " + SEC + " The fiscal year ends on the Saturday nearest 31 January (52 or 53 weeks): keep the company's label (fiscal 2008 ends 2008-02-02). Prices: Yahoo MRVL, whose series starts on 2000-06-30, days after the listing (the ten-year window runs from there while it is shorter). Yahoo books splits on 2004-06-29 (2:1) and 2006-07-25 (2:1): split records for per-share figures printed before them. No factor follows.",
   "- A review of past stock-option grants: an 8-K of 2006-10-03 (item 4.02) says that earlier statements should not be relied on, and the late 10-K for fiscal 2007 came on 2007-07-02 (10-K/A on 2007-07-13) with restated years. Each date takes the latest filing public on it; the unrestated figures leave with that 10-K. The LRCX section shows the same case.",
   "- **First question of this session:** which fiscal years since the listing are usable by the existing rules? The years to about fiscal 2003 look like losses (amortization of goodwill), fiscal 2008 is a loss (reported in March 2008), and fiscal 2007 needs its own reading. If too few usable years are left, use the existing rules for short histories (AMD, NOW, TSLA, UBER, PANW, VRTX and FANG sections: one year of history, bounds, the gate), refuse what they refuse, record it with a gate and GATE.md, and message me the answer with the count; go on by it without waiting for a reply. The VRTX owner exception is for VRTX alone.",
   "- The business designs chips and has them made (storage, networking, and the handset processors bought from Intel in November 2006, with a supply agreement): goodwill, amortization, restructuring and impairment are at GAAP. Revenue by end market, gross margin, inventories and days are published every quarter: decide by the existing rules which are signals. " + CALL + " " + NONGAAP + " There is no dividend in this range.",
   "- Precedents for method encodings: MU and LRCX first (chip cycle, loss years, the late report after an option review; MU is the quality the owner named), then AMD, NVDA and AVGO (chip designers, amortization, fiscal weeks)." + GEN]),
 "ASML": dict(co="ASML Holding N.V.", short="ASML, Euronext Amsterdam, in euro", y="ASML.AS", anchor="Tremfya", days=" on Euronext Amsterdam trading days", notes=[
   "- ASML Holding N.V., Euronext Amsterdam: ASML, in euros. Prices: Yahoo ASML.AS, the primary listing in the reporting currency; the series starts on 1998-07-20 (the ten-year window runs from there while it is shorter). The New York line (Nasdaq: ASML) is not needed. SEC CIK 0000937966: forms 20-F and 6-K for the whole of 2008 to 2026 (20-F of 2008-01-25, 2009-01-26, 2010-01-29 and so on). " + SEC + " The SEC is the main source for every range. A 6-K may arrive after the release: the release's own date and hour count (the SNW, AZN, NOV, SIE and SAP rule).",
   "- Yahoo books three factors: 2000-04-17 (3:1), 2007-10-01 (8:9) and one after this range. The one of 2007-10-01 is a capital repayment (EUR 2.04 a share by the filings) together with an exchange of nine shares for eight. The filings call it a synthetic share buyback: find out from the 20-Fs whether earlier EPS, share counts and price tables were restated for it, keep every year's EPS and prices on one basis, and prove the closes of 1998 to 2009 against the price tables in the 20-Fs. The factor after this range only scales Yahoo's series back to the price as traded: " + SPLIT + ".",
   "- The company publishes two sets of accounts, US GAAP (20-F and quarterly releases) and IFRS (the Dutch statutory report, some 6-Ks): decide the EPS basis by the existing rules before any model is built, use one basis throughout and show the seam. A merger in 2001 (Silicon Valley Group) and businesses sold in 2002-2003 change the early years: each year from the latest filing public on the date, continuing operations where the filings report them.",
   "- The business is cyclical lithography equipment: the window holds loss years around 2001-2003, and 2009 is one inside this range. Apply the existing rules for loss years, one-offs and the anchor to each year on its own report, and say which years are out and why.",
   "- Net bookings (value and systems), backlog, systems sold, average selling price, gross margin and the outlook for the next quarter (sales, margin, bookings) are published every quarter in the release: decide by the existing rules which are signals. Outlooks in sales or margin are text. The first ordinary dividend is proposed in this range (for 2007): it enters from the release that makes it public.",
   "- Shared scoring code already holds one correction for ASML.AS (retro_tool.py, UNLISTED_DIVIDENDS): a payment after this range that Yahoo leaves out. It is a scoring matter only: no model or fact of this range may mention it.",
   ROBOTS + " For ASML the SEC holds every report needed. If you think a document is missing there, read the terms of use of the company's own site before you open anything on it: a ban on text and data mining or on use for AI closes it and every file it links (the SIE case).", EUR,
   "- Precedents for method encodings: SAP and SNW first (euros, own trading days, 20-F and 6-K dating, two sets of figures), then LRCX and MU (chip-equipment and chip cycles, bookings, loss years; MU is the quality the owner named), OR and SGO (Euronext). The root's asml_signal_model.py is a 2026 analysis and never an input." + GEN]),
}
# For the prompts of the later sessions only: things to look for in the filings of those years. Never a source.
LATER_POINTERS = {
 "QCOM": {"2010-2013": "Atheros (closed May 2011); the FLO TV business wound down and shown as discontinued operations (recast years); tax settlements; the new holding structure of October 2012; the 53-week FY2012", "2014-2017": "the Chinese antitrust settlement (February 2015, FY2015); CSR; the 2015 restructuring; the offer for NXP (October 2016); the Korean fine and the dispute with Apple (FY2017)", "2018-2021": "the US tax law (FY2018 a loss: test it with 'A loss even on the company's figure'); Broadcom's offer; NXP ended in July 2018; new revenue accounting restates FY2017 and FY2018 (which filing, which day); the Apple agreement of April 2019 in FY2019; the end of MSM shipment figures", "2022-2026": "Veoneer and Arriver (discontinued operations); new handset, automotive and IoT lines; the 53-week year; a very large tax charge in FY2025 and a tax benefit in FY2026 (valuation allowance: the AAPL FY2002 test and its mirror); the purchases of 2025-2026"},
 "TXN": {"2010-2013": "National Semiconductor (announced April 2011, closed September 2011: charges stated per share); the move to Nasdaq (January 2012); the wireless wind-down and restructuring of 2012; segments recast", "2014-2017": "the new segment lines; the US tax law (Q4 2017 charge); rising dividends; ENERGY_TRANSITION and EV readings", "2018-2021": "tax rate steps and discrete tax benefits stated per share; new pension and revenue accounting; the pandemic guide of 2020 with a wider range; the end of mid-quarter updates if they end", "2022-2026": "the capital-spending plan and free-cash-flow words; US investment tax credits; the 2025 restructuring or impairment items; a purchase announced in 2026 if the filings show one"},
 "PLTR": {},
 "MRVL": {"2010-2013": "the Carnegie Mellon verdict of December 2012 (what was booked, and when); the first dividend (May 2012); the 53-week fiscal 2013", "2014-2017": "the Carnegie Mellon charge in fiscal 2016 (a loss year); the audit committee's inquiry and the 10-K filed late, on 2016-07-21; the change of management; the restructuring and businesses sold in fiscal 2017 (discontinued operations: recast years)", "2018-2021": "Cavium (announced November 2017, closed July 2018); fiscal 2019 a loss; fiscal 2020 with the gain on the Wi-Fi business and a very large tax benefit (the AAPL FY2002 test); Aquantia, Avera, Inphi", "2022-2026": "the new registrant, Marvell Technology, Inc., SEC CIK 0001835632, from April 2021 (Inphi closed); Innovium; losses of fiscal 2021 to 2025; fiscal 2026 with the gain on the automotive Ethernet business; few usable years: count them for every vintage, and use the gate where the rules refuse"},
 "ASML": {"2010-2013": "2009 as a loss year; the customer co-investment programme (July 2012: new shares) and the capital repayment of EUR 9.18 with 77 shares for 100 on 2012-11-26 (Yahoo books only the factor; the shared scoring code adds the payment); Cymer (announced October 2012, closed May 2013)", "2014-2017": "HMI (closed November 2016) and the 24.9% stake in Carl Zeiss SMT; EUV systems and deferred revenue; targets for 2020", "2018-2021": "new revenue accounting restates 2016 and 2017 (which filing, which day); the interim dividend from 2019; the outlook withheld in March 2020; Berliner Glas", "2022-2026": "sales delayed by fast shipments; export rules; the results of October 2024, published a day early by mistake (which day do the figures count from); the stake in Mistral AI (2025); the end of quarterly bookings; which accounts the company still publishes"},
}
KEYS = list(T)
assert set(LATER_POINTERS) == set(T)

def rng(k, d):
    if k == "PLTR": return ("- Range: every weekly date that can be built from 2008-01-04 to 2026-12-18, the last complete week (dates before the first buildable one go to GATE.md). No later session follows: this one also closes "
                            "FINDINGS.md with the section across all years (\"Adding dates\", step 11: all_years_summary.py, then --check).")
    return f"- Range: weekly dates from 2008-01-04 to 2009-12-31{d['days']}. Later ranges ({LATER}) come in later sessions, so leave the fact sheet and generator ready to extend."

def first(d): return d.get('first', '2008-2009')

def briefs():
    others = len(T) - 1
    for i, (k, d) in enumerate(T.items()):
        lo, eu = k.lower(), bool(d["days"])
        price = f"{d['y']}, ^GSPC, SPY"
        txt = f"""Find newest code. Do retrospective analysis for {k} ({d['short']}), {first(d)}. Same rules as before.

Notes from the coordinating session ({ME}). The owner asked there for "QCOM, TXN, PLTR, MRVL, ASML", split by years, at the same quality as the existing series (MU was named), to be merged into the repository; it starts the range sessions and merges their branches.

BASE
- The newest code is {BASE}, checked out here: the default branch claude/worst-case-valuation-analysis-5owe6 at {COMMIT} ({COUNT} stocks, merged and checked) plus reserved places for the five new ones. Build on it. Don't merge other branches in and don't open a pull request; the coordinator merges.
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
