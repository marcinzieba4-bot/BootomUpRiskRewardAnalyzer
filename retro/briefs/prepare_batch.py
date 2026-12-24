#!/usr/bin/env python3
"""
Temporary tool of the coordinating session for BA, ETN, RTX, SIE, SU, AIR, RHM, ORLY, ADS and MBG. Leaves the repository before the merge.

    python3 retro/briefs/prepare_batch.py briefs            # write the ten briefs and LATER_RANGES.md
    python3 retro/briefs/prepare_batch.py slots PREV        # reserve the places in the shared files after ticker PREV

Before "slots": merge the newest collection branch, update COUNT, COMMIT and the ordinals (N0) below, and run "briefs" again.
"""
import os, re, sys
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + "/"
ME = "session_01XUZFMhcTYeLeDyuxfFpUks"
BASE = "claude/loving-bell-8m4dqh"
COUNT, COMMIT, N0 = 155, "1850d3ac7f", 158          # stocks before this batch, collection commit, first ordinal
LATER = "2010-2013, 2014-2017, 2018-2021, 2022-2026"
ONES = "first second third fourth fifth sixth seventh eighth ninth".split()
def ordinal(n):
    a, b = divmod(n - 100, 10); t = {5: "fift", 6: "sixt", 7: "sevent", 8: "eight"}[a]
    return f"hundred-and-{t}ieth" if b == 0 else f"hundred-and-{t}y-{ONES[b-1]}"
SEC = "SEC served edgar.py's generic client name on 2026-12-23 (data.sec.gov answered for this CIK)."
ROBOTS = ("- Source rules (RHO's, README \"RHO\"): read a host's robots.txt before fetching a document from it; use nothing from a site that closes itself to robots or reserves its "
          "content against AI training, nothing behind a human check, and work around no block. annualreports.com's hosted PDFs are closed to robots and not used. The company's own text on "
          "an official register or, failing that, on a reprint site counts (the OR reading); a news or analyst article is no source for a figure. List every document URL in the README and in the generator.")
EUR = "- Release day and hour: before the close, after it, or unknown decides which trading day first sees the figures. Use the existing European rules (BMW, BAS, SGO)."
SPLIT = "undo it by the existing rule (NOV, AZN, LMT, NFLX), let no model or fact mention it, and prove the closes against prices printed in the filings"
T = {
 "BA": dict(co="The Boeing Company", short="Boeing", y="BA", anchor="iOS 18", days="", notes=[
   "- The Boeing Company, NYSE: BA, SEC CIK 0000012927. " + SEC + " Prices: Yahoo BA. Yahoo books a 2:1 split on 1997-06-09, before the ten-year window; check closes against the price tables in the 10-Ks.",
   "- Commercial aircraft revenue follows deliveries; orders, deliveries and backlog are published every quarter, and deliveries also in their own release days after the quarter ends. Decide by the existing rules which published volumes and margins are signals (F and CAT for units and backlog, LMT for defence).",
   "- Programme accounting, reach-forward losses, pension expense and the customer finance business move EPS: use figures as published and the existing rules for one-offs. The releases guide revenue, EPS, operating cash flow and deliveries by year: these are guides only as filed. If the company later starts to publish an adjusted EPS, decide its use by the existing rules in that range.",
   "- Precedents for method encodings: LMT first (defence and aerospace: backlog, pension, guides), then HON, CAT and F"]),
 "ETN": dict(co="Eaton Corporation, later Eaton Corporation plc", short="Eaton", y="ETN", anchor="Costa Limited", days="", notes=[
   "- In this range the company is Eaton Corporation, NYSE: ETN, SEC CIK 0000031277. " + SEC + " A later range moves to another registrant (CIK 0001551182): each model prints the name and registrant of its own date, from the filings, and no model of these years may hint at the later one (precedents for a successor registrant: MRK, DUK, XOM).",
   "- Prices: Yahoo ETN. Inside the ten-year window Yahoo books 10000:8677 on 2001-01-02 (find in the filings what was distributed that day and record it as a distribution, not a split) and a 2:1 split on 2004-02-24. One factor follows this range (2011-03-01, 2:1). A later factor only scales Yahoo's series back to the price as traded: " + SPLIT + ".",
   "- The company prints net income per share beside operating earnings per share that leave out charges to integrate purchases. Decide the EPS basis by the existing rules before any model is built and show the seam. Segments, their margins, end-market growth and bookings are published every quarter; releases guide the quarter and the year.",
   "- Precedents for method encodings: HON and MMM first (diversified industrials: segments, guides), then CAT, SHW and DHR (purchases), MRK and DUK (a successor registrant, later range)"]),
 "RTX": dict(co="United Technologies Corporation, later Raytheon Technologies Corporation and RTX Corporation", short="United Technologies, later RTX", y="RTX", anchor="Versant", days="", notes=[
   "- RTX is only the series key. In this range the company is United Technologies Corporation, NYSE: UTX, SEC CIK 0000101829: no model of these years may print a later name or symbol; each model prints the name and symbol of its own date, from the filings. " + SEC,
   "- The old Raytheon Company (another registrant and another listing) is not this series: never graft its prices or earnings on.",
   "- Prices: Yahoo RTX, which runs through UTX. Yahoo books 2:1 splits on 1999-05-18 and 2005-06-13, both inside the ten-year window (split records for per-share figures printed before them), and one factor after this range (2020-04-03, 15890:10000), which only scales Yahoo's series back to the price as traded: " + SPLIT + ".",
   "- For the session of 2018-2021: that factor stands for two distributions on one day. Work out each from the filings, keep them as separate records (the MMM, DHR, PFE, GILD or NOT precedent), prove the closes on both sides and make sure the scoring counts the distributed shares once. The accounts are then recast for discontinued operations.",
   "- Segments (engines, aerospace systems, helicopters, elevators, climate, security), organic growth, foreign exchange and restructuring effects are published every quarter; the releases guide the year's EPS.",
   "- Precedents for method encodings: HON and LMT first (aerospace and industrial segments, guides), then MMM and DHR (spin-offs, recast years), MRSH (a series key that is a later symbol)"]),
 "SIE": dict(co="Siemens Aktiengesellschaft", short="Siemens, Xetra, in euro", y="SIE.DE", anchor="IHS Markit", days=" on Xetra trading days", notes=[
   "- Siemens Aktiengesellschaft, Xetra: SIE, in euros. Prices: Yahoo SIE.DE (from 1996-11-08), the primary listing in the reporting currency. Yahoo lists no split or distribution factor for the whole series: confirm closes against prices printed in the annual reports, and look for splits or distributions Yahoo doesn't list (SNW and OR had such cases). The US line (SI, one ADS to one share) is not needed.",
   "- The fiscal year ends on 30 September: keep the company's own label (fiscal 2008 ends 2008-09-30).",
   "- In this range the company files forms 20-F and 6-K with the SEC (CIK 0001135644; the index runs from 2002-01-07 to 2017-03-08). " + SEC + " A 6-K may arrive after the release: the release's own date and hour count (the SNW, AZN and NOV rule). For fiscal years before the first 20-F take the history printed in the first filings that hold it.",
   "- www.siemens.com and press.siemens.com answered on 2026-12-23 with a human check (\"Let's confirm you are human\"): leave both alone. Later ranges need other permitted sources once the SEC filings end: note in the README every one you find (German registers, EQS/DGAP releases on www.eqs-news.com, the London Stock Exchange's announcements).",
   "- The accounts moved from US GAAP to IFRS inside the ten-year window, and whole businesses were sold or contributed to joint ventures and shown as discontinued operations: each year from the latest filing public on the date, continuing operations where the filings report them, and the existing rules for one-offs, recast years and distorted years. Decide the EPS basis (the filings print more than one) before any model is built, and show the seam.",
   "- New orders, revenue on a comparable basis and segment margins are published every quarter. The annual general meeting in January also carries first-quarter figures.", ROBOTS, EUR,
   "- Precedents for method encodings: BAS and BMW first (Xetra, euros, report dates), SNW and SGO (IFRS, own trading days, 20-F and 6-K dating), HON, MMM and CAT (industrial segments, orders). The root's sie_signal_model.py is a 2026 analysis and never an input."]),
 "SU": dict(co="Schneider Electric SA, later Schneider Electric SE", short="Schneider Electric, Euronext Paris, in euro", y="SU.PA", anchor="UPS My Choice", days=" on Euronext Paris trading days", notes=[
   "- Schneider Electric, Euronext Paris: SU, in euros (not Suncor Energy, the New York line of the same symbol). Prices: Yahoo SU.PA, whose series starts on 2000-01-03: the ten-year window runs from there while it is shorter. Yahoo books one factor, 2011-09-02 (2:1), after this range, which only scales the series back to the price as traded: " + SPLIT + ". Look for a rights issue or free shares that Yahoo doesn't list (SNW and OR had such cases).",
   "- The company files nothing with the SEC. CORRECTED 2026-12-24: do not use the French register of regulated information. www.info-financiere.gouv.fr closes /api/ in its robots.txt, and its PDFs sit on fr.ftp.opendatasoft.com, whose robots.txt closes the whole host (\"User-agent: * / Disallow: /\"; both read 2026-12-24). An earlier version of this brief named it as the main source; that was a mistake, and the use of it in the SGO and OR series is no precedent. Only the owner can make an exception. Use instead: the register's publisher (DILA) serves the same files under the same names on its own open-data server, https://echanges.dila.gouv.fr/OPENDATA/AMF/ (folders ECO, then year and month; open index, no robots.txt). Its access sheet (DILA_INFO-FINANCIERE_Presentation_20250325.pdf there) names that server for access and puts the data under Licence Ouverte 2.0; it asks reusers to name the source (Info-financiere.gouv.fr/DILA), the full download URL, and the file's name and date: do that in the README's source section and the fact sheet. Read on 2026-12-24. Use the official gazette's PDFs (www.journal-officiel.gouv.fr/telechargements/, not its /api/), the AMF's own server if it answers and its robots.txt allows, Schneider's own sites where theirs allow, and permitted reprints of the releases. A date that no permitted source supports is refused, with the reason recorded; never fill it from memory.",
   "- The accounts moved from French GAAP to IFRS with FY2005 (FY2004 restated). A large purchase and a capital increase fall in 2007. Results come half-yearly, sales quarterly with organic growth. Decide the EPS basis by the existing rules before any model is built, and show the seam.",
   "- Dividends are paid once a year and at times with a choice of shares.", ROBOTS, EUR,
   "- Precedents for method encodings: SGO first (Paris, half-yearly results; not its use of the register, quarterly sales), then OR, SNW and BAS, and HON and MMM (industrial segments). The root's su_signal_model.py is a 2026 analysis and never an input."]),
 "AIR": dict(co="European Aeronautic Defence and Space Company EADS N.V., later Airbus Group and Airbus SE", short="EADS, later Airbus, Euronext Paris, in euro", y="AIR.PA", anchor="mRNA-1273", days=" on Euronext Paris trading days", notes=[
   "- AIR is only the series key (not AAR Corp., the New York line of the same symbol). In this range the company is European Aeronautic Defence and Space Company EADS N.V., Euronext Paris: EAD: no model of these years may print a later name or symbol; each model prints the name and symbol of its own date, from the company's documents.",
   "- Prices: Yahoo AIR.PA, whose series starts on 2001-09-03, after the July 2000 listing: the window runs from the first close (method r2, 'A listing inside the window'). Yahoo lists no factor; confirm closes against prices printed in the reports.",
   "- The company files nothing with the SEC. Its own site lists results documents by year from 2000 (https://www.airbus.com/en/investors/financial-results and /en/investors/annual-reports, files under /sites/default/files/; both answered a plain client on 2026-12-23). Do not use the French register (www.info-financiere.gouv.fr: robots.txt closes /api/; its PDFs on fr.ftp.opendatasoft.com: robots.txt closes the whole host; both read 2026-12-24), although the README sections SGO and OR do; an earlier version of this brief named it, which was a mistake. The same files are open elsewhere: the register's publisher (DILA) serves the same files under the same names on its own open-data server, https://echanges.dila.gouv.fr/OPENDATA/AMF/ (folders ECO, then year and month; open index, no robots.txt). Its access sheet (DILA_INFO-FINANCIERE_Presentation_20250325.pdf there) names that server for access and puts the data under Licence Ouverte 2.0; it asks reusers to name the source (Info-financiere.gouv.fr/DILA), the full download URL, and the file's name and date: do that in the README's source section and the fact sheet. Read on 2026-12-24. Release times may be on the Dutch AFM's register, if its robots.txt allows.",
   "- Some years of the history and of this range are losses, with large programme charges, and the euro-dollar rate and hedges move the figures. The company prints EBIT before goodwill and exceptionals and, at times, EPS before the same: apply the existing rules (loss years, a loss even on the company's figure, short history and its bounds) to each year on its own report, and say which years are out and why.",
   "- Orders, deliveries and the order book are published every quarter and month; the year's outlook gives revenue, EBIT, deliveries and cash flow in words or figures.", ROBOTS, EUR,
   "- Precedents for method encodings: SGO and BMW first (own trading days, report dates), AVGO, PYPL and MA (a listing inside the window, a short history), NFLX and AMD (loss years), LMT, CAT and F (backlog, units). The root's air_signal_model.py is a 2026 analysis and never an input."]),
 "RHM": dict(co="Rheinmetall AG", short="Rheinmetall, Xetra, in euro", y="RHM.DE", anchor="Intel Foundry Services", days=" on Xetra trading days", notes=[
   "- Rheinmetall AG, Xetra: RHM, in euros. Prices: Yahoo RHM.DE (from 1998-08-05; the ten-year window runs from there while it is shorter). Yahoo lists no factor; confirm closes against prices printed in the reports. The company once had preference and ordinary shares: find out from the reports which line Yahoo's early series follows and when the classes became one, before the window uses those years.",
   "- The company files nothing with the SEC. www.rheinmetall.com answered on 2026-12-23 (/en/investor-relations/publications/financial-publications-and-presentations), but shows recent years first: see whether older reports are listed. Other places to try: (not www.eqs-news.com, which holds the old DGAP releases: its robots.txt closes it to AI bots, read 2026-12-24) and the German registers. **Source check first:** before any set-up work, find out for which years the permitted sources hold dated annual and quarterly figures; if dates of this range would be refused for lack of documents, tell the coordinator the count and which documents are missing, then build what can be built (the BMW and RHO rule: a gate, GATE.md, no guessed figure).",
   "- Two businesses, defence and automotive supply, each with sales, earnings and margin every quarter; defence also orders and backlog. The accounts are under IFRS for most of the window. Use figures as published and the existing rules for one-offs, disposals and recast years.", ROBOTS, EUR,
   "- Precedents for method encodings: BMW and BAS first (Xetra, euros, report dates, a gate for missing documents), RHO (reprints and what they may be used for), then LMT (defence orders and backlog) and F. The root's rhm_signal_model.py is a 2026 analysis and never an input."]),
 "ORLY": dict(co="O'Reilly Automotive, Inc.", short="O'Reilly", y="ORLY", anchor="Emerald Rapids", days="", notes=[
   "- O'Reilly Automotive, Inc., Nasdaq: ORLY, SEC CIK 0000898173. " + SEC + " Prices: Yahoo ORLY. Yahoo books 2:1 splits on 1999-12-01 and 2005-06-16, inside the ten-year window (split records for per-share figures printed before them), and one factor after this range (2025-06-10, 15:1), which only scales Yahoo's series back to the price as traded: " + SPLIT + ".",
   "- The purchase of a large rival closed in July 2008: announcement, closing, the financing and the charges each enter only from the first filing that makes them public. The releases of the time also print EPS without charges tied to the purchase: decide the EPS basis by the existing rules before any model is built.",
   "- Comparable store sales, store counts, gross margin and SG&A are published every quarter; the releases guide the quarter and the year (comparable sales, margins, EPS). There is no dividend.",
   "- Precedents for method encodings: LOW first (comparable sales, margins, guides in the releases), then COST, TGT, WMT and NKE (retail and consumer signals), NFLX and MNST (no dividend, later splits)"]),
 "ADS": dict(co="adidas-Salomon AG, later adidas AG", short="adidas, Xetra, in euro", y="ADS.DE", anchor="Reinvention Plan", days=" on Xetra trading days", notes=[
   "- adidas AG, Xetra: ADS, in euros. Prices: Yahoo ADS.DE (from 1998-06-24; the ten-year window runs from there while it is shorter). Yahoo books a 4:1 split on 2006-06-06, inside the window (a split record for per-share figures printed before it). Each model prints the company's name of its own date.",
   "- The company files nothing with the SEC. On 2026-12-23 www.adidas-group.com answered neither a plain client nor a headless browser (connection closed; not worked around), while report.adidas-group.com answered and holds the reports from 2017 on. Try the main site once more, then (not www.eqs-news.com, which holds the old DGAP releases: its robots.txt closes it to AI bots, read 2026-12-24) the German registers and university or library collections of annual reports. **Source check first:** before any set-up work, find out for which years the permitted sources hold dated annual and quarterly figures; if dates of this range would be refused for lack of documents, tell the coordinator the count and which documents are missing, then build what can be built (the BMW and RHO rule: a gate, GATE.md, no guessed figure).",
   "- A purchase in January 2006 and the sale of a business in 2005 change the group: each year from the latest report public on the date, continuing operations where the reports show them. The accounts are under IFRS. Sales growth is given currency-neutral, by region and brand; order backlogs were published in these years; the outlook gives sales growth, gross margin and EPS in words or ranges.", ROBOTS, EUR,
   "- Precedents for method encodings: NKE first for the signals (futures orders, currency-neutral growth, gross margin, inventories), BMW and BAS (Xetra, euros, report dates, a gate for missing documents), OR (constant-currency growth of a consumer company), RHO (reprints). Never NKE's facts. The root's ads_signal_model.py is a 2026 analysis and never an input."]),
 "MBG": dict(co="DaimlerChrysler AG, later Daimler AG and Mercedes-Benz Group AG", short="Daimler, later Mercedes-Benz Group, Xetra, in euro", y="MBG.DE", anchor="Onbrez", days=" on Xetra trading days", notes=[
   "- MBG is only the series key. In this range the company is Daimler AG (DaimlerChrysler AG until October 2007), Xetra: DAI: no model of these years may print a later name or symbol; each model prints the name and symbol of its own date, from the reports.",
   "- Prices: Yahoo MBG.DE (from 1996-10-30), which runs through DCX and DAI. Yahoo lists no factor for the whole series, although a large spin-off falls in a later range (December 2021): confirm closes against prices printed in the reports, and for the session of 2018-2021 check whether Yahoo's earlier closes are as traded, record the distribution from the company's documents (the MMM, DHR, GILD or NOT precedent) and tell the coordinator what the scoring needs.",
   "- SEC CIK 0001067318: forms 20-F and 6-K from 1998 until the company left the New York exchange in 2010. " + SEC + " The group's own site lists every annual report from 1979 and the interim reports as PDFs (https://group.mercedes-benz.com/investors/reports-news/, answered on 2026-12-23). The release's own date and hour count, not a 6-K's later acceptance.",
   "- The accounts moved from US GAAP to IFRS inside the window, and Chrysler was sold in August 2007 (discontinued operations): each year from the latest filing public on the date, and the existing rules for loss years, one-offs, recast years and discontinued operations. Decide the EPS basis before any model is built, and show the seam.",
   "- Unit sales, revenue, EBIT and return on sales by division are published every quarter; the outlook gives EBIT in words or figures. Dividends are paid once a year.", ROBOTS, EUR,
   "- Precedents for method encodings: BMW first (Xetra, a carmaker, report dates), then F (vehicles, a finance arm, loss years), BAS and SNW (euros, 20-F and 6-K dating). The root's mbg_signal_model.py is a 2026 analysis and never an input."]),
}
# For the prompts of the later sessions only: things to look for in the filings of those years. Never a source.
LATER_POINTERS = {
 "BA": {"2010-2013": "787 and 747-8 charges; a core EPS beside GAAP EPS from about 2013", "2014-2017": "the US tax law of December 2017 (FY2017)", "2018-2021": "new revenue accounting (recast years); loss years from FY2019; the dividend's end in March 2020", "2022-2026": "loss years; the share sale of October 2024; Spirit AeroSystems; a gain on the sale of digital businesses"},
 "ETN": {"2010-2013": "the 2:1 split of 2011-03-01; Cooper Industries (announced May 2012, closed 2012-11-30) and the new registrant CIK 0001551182", "2014-2017": "the 2017 gain on a joint venture; the US tax law of December 2017", "2018-2021": "the sales of the lighting and hydraulics businesses with their gains; adjusted EPS that leaves out intangible amortization (test the basis)", "2022-2026": "any planned separation of the vehicle businesses; data-centre purchases"},
 "RTX": {"2010-2013": "Goodrich (2012) and the businesses sold to pay for it", "2014-2017": "the sale of Sikorsky (November 2015, discontinued operations); the US tax law of December 2017", "2018-2021": "Rockwell Collins (November 2018); the Carrier and Otis distributions, the merger with Raytheon Company, the new name and symbol (3 April 2020); recast years; the FY2020 loss", "2022-2026": "the name RTX Corporation (2023); the engine powder-metal charge (2023)"},
 "SIE": {"2010-2013": "the Osram spin-off (July 2013, not in Yahoo's factors); recast years for discontinued operations", "2014-2017": "the end of SEC reporting (find the permitted sources first); gains on businesses sold in FY2015", "2018-2021": "the Healthineers listing (March 2018); the Siemens Energy spin-off (28 September 2020, not in Yahoo's factors)", "2022-2026": "impairments on the Siemens Energy stake; Innomotics; Altair"},
 "SU": {"2010-2013": "the 2:1 split of 2011-09-02; Areva's distribution business; Invensys (announced July 2013)", "2014-2017": "Invensys (closed January 2014); businesses sold", "2018-2021": "AVEVA; the purchases of 2020", "2022-2026": "the exit from Russia (2022); the AVEVA minorities"},
 "AIR": {"2010-2013": "the change of governance and the buyback of 2013", "2014-2017": "the names Airbus Group (January 2014) and Airbus SE (2017) and the symbol; gains on the Dassault stake; A400M charges", "2018-2021": "new revenue accounting (recast FY2017); the FY2019 and FY2020 losses", "2022-2026": "space charges (2023-2024)"},
 "RHM": {"2010-2013": "disposals of 2013; restructuring", "2014-2017": "none known", "2018-2021": "the FY2020 loss; the piston business as discontinued operations", "2022-2026": "Expal (2023); convertible bonds; the civil business as discontinued operations (recast years)"},
 "ORLY": {"2010-2013": "the holding-company change of December 2010; the settlement of CSK's old investigation", "2014-2017": "the US tax law of December 2017", "2018-2021": "none known", "2022-2026": "the 15:1 split of 2025-06-10"},
 "ADS": {"2010-2013": "goodwill impairments (FY2012); irregularities at an Indian unit (recast years)", "2014-2017": "Rockport, TaylorMade and CCM as discontinued operations", "2018-2021": "Reebok as discontinued operations (2021, recast years)", "2022-2026": "the end of the Yeezy partnership; the FY2023 loss"},
 "MBG": {"2010-2013": "the end of SEC reporting in 2010; gains on the EADS stake (2012-2013)", "2014-2017": "gains on stakes sold in 2014", "2018-2021": "diesel charges; the Daimler Truck spin-off (10 December 2021, not in Yahoo's factors)", "2022-2026": "the name Mercedes-Benz Group AG (February 2022) and the symbol"},
}
KEYS = list(T)
assert set(LATER_POINTERS) == set(T)

def briefs():
    others = len(T) - 1
    for i, (k, d) in enumerate(T.items()):
        lo, eu = k.lower(), bool(d["days"])
        price = f"{d['y']}, ^GSPC, SPY"
        txt = f"""Find newest code. Do retrospective analysis for {k} ({d['short']}), 2008-2009. Same rules as before.

Notes from the coordinating session ({ME}). The owner asked there for "BA,ETN,RTX,SIE,SU,AIR,RHM,ORLY,ADS,MBG", split by years, at the same quality as the existing series (MU was named), to be merged into the repository; it starts the range sessions and merges their branches.

BASE
- The newest code is {BASE}, checked out here: the collection branch claude/peaceful-feynman-bldrsl at {COMMIT} ({COUNT} stocks, merged and checked) plus reserved places for the ten new ones. Build on it. Don't merge other branches in and don't open a pull request; the coordinator merges.
- The checkout is sparse: retro/, data/, scripts/, reports/, routines/ and staging/retrospective/{k}/. Read any other path with `git show HEAD:<path>`; don't widen the checkout.
- Read CLAUDE.md, then in retro/README.md only the sections you need (it is over 10 MB; find lines with grep -n "^##* " and read by line range): "The one rule", "Retro method r2", "Adding dates (the per-year procedure)" including "A new ticker", then the method parts of the precedents below. Ticker notes are in retro/TICKERS.md, one paragraph per ticker; don't load that file whole either.

TICKER
- {k} is a new ticker, the {ordinal(N0 + i)}.
""" + "\n".join(d["notes"]).rstrip(".") + f""". For set-ups: HAL, ENI and TGT (recent new tickers: fact sheet, generator, builder, engine template, firewall entries, controls). Their facts are not {k}'s.
- These notes come from a session that knows later years: treat them as pointers to check in the filings, never as a source for a model or a fact.
- Look for guided figures in the filings themselves; a conference call that is not filed or published is not a source.
- A guide of consolidated net income in currency sets current-FY EPS over the release's diluted shares (the KMI, OKE, TRGP, VMC and IBE rule; minorities not stated in the guide are not deducted, the VST rule). Guides in another form (EBIT, sales growth, cash flow) are text.
- Prove early that Yahoo's series is the priced share for the whole window: compare closes with prices printed in the annual reports for each stretch, not only for the range. If that fails, or if the rules or missing documents would refuse more than about 30 of the 105 dates, message me with the evidence before you settle for it, and go on by the rules meanwhile.
- Never use another ticker's facts, outcomes or findings (CLAUDE.md, "Tickers are separate").
- Use figures as published and the existing rules for distorted or loss years, one-offs and discontinued operations. If the rules leave too few usable years for a date, refuse it and say so.
- Range: weekly dates from 2008-01-04 to 2009-12-31{d['days']}. Later ranges ({LATER}) come in later sessions, so leave the fact sheet and generator ready to extend.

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
- When everything is committed and pushed, the LAST commit's subject must contain DONE in capitals ("{k} 2008-2009 DONE: ..."); use that word in no other subject. If you must stop early, push what you have with "DONE (stopped)" in the last subject and the reason in its body.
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
    sub(fw, u[0] + "\n", u[0] + "\n" + "".join(f"    python3 retro/tools/firewall.py 2009-01-01 {k:<12} # the {k} series ({d['co'].split(', later')[0]}) in staging/retrospective\n" for k, d in T.items()))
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
