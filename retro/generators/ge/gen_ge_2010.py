#!/usr/bin/env python3
"""
Extend retro/facts/GE.json with 2010-2013 (retro/README.md, "GE 2010-2013"). It runs gen_ge.py first, which regenerates every fact of
2008-2009 from its filings, appends the filings accepted from 2010-01-22 to 2013-12-31, and asserts that each earlier fact is unchanged.

    the downloads of gen_ge.py, then
    python3 retro/tools/edgar.py fetch 40545 DIR --from 2009-12-01 --to 2014-03-05 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A
    python3 -I retro/generators/ge/gen_ge_2010.py DIR       # -> retro/facts/GE.json, DIR/checklist.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist.json

Do not run gen_ge.py by itself any more: it writes the 2008-2009 sheet. The FY2013 10-K is read only to check prices and is no source.

What changes in these filings, each read from its own document:
- three 8-Ks print a past year on new segment lines ('segment_recasts'): February 19, 2010 (2009, repeated on May 6, 2010), March 16, 2012
  (GE Capital in 2011 with the run-off insurance) and December 12, 2012 (2011 on eight lines). None moves a consolidated figure: revenues
  and EPS equal the filing before (asserted). A recast stands for its year until a later year's figures replace it: the FY2009 10-K, filed on
  the evening of the first one, still prints the old lines;
- each 10-K restates past years for discontinued operations: a vintage each;
- the Q4 releases of 2010, 2011 and 2012 print the year before restated for discontinued operations ('restates' on fy_actual);
- from the Q1 2012 release the financial column is GECC, into which GECS was merged ('fin_name' on the print), with GECS's year-ago figures;
- no filing guides EPS or revenues in numbers. Two margin figures (2012 and 2013) cover the industrial segments alone ('margin_words').

Extending: write the next range's generator the same way, on top of this one.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ARGS = sys.argv[:]
DIR = ARGS[1]
_src = open(os.path.join(HERE, "gen_ge.py"), encoding="utf-8").read()
_out = 'OUT = os.path.join(ROOT, "retro", "facts", "GE.json")'
assert _src.count(_out) == 1
G = {"__file__": os.path.join(HERE, "gen_ge.py"), "__name__": "gen_ge"}
sys.argv = [ARGS[0], DIR]
exec(compile(_src.replace(_out, 'OUT = os.path.join(DIR_, "GE_2008_2009.json")'.replace("DIR_", "sys.argv[1]")), "gen_ge.py", "exec"), G)
sys.argv = ARGS
print("--- 2008-2009 regenerated; 2010-2013 follows")
old = json.loads(json.dumps(G["facts"]))
OUT = os.path.join(G["ROOT"], "retro", "facts", "GE.json")
SRC, ROWS, TXT, SOURCES, DAYS, PX, LATER, ACC = (G[k] for k in ("SRC", "ROWS", "TXT", "SOURCES", "DAYS", "PX", "LATER", "ACC"))
load, need, cells, find, at, norm, pub, pct, mg, r4 = (G[k] for k in ("load", "need", "cells", "find", "at", "norm", "pub", "pct", "mg", "r4"))
FIVE, SHARES, ST, SG, E_ORDER, S_ORDER, by, MON, NEXT, QEND, NEW = (G[k] for k in ("FIVE", "SHARES", "ST", "SG", "E_ORDER", "S_ORDER", "by", "MON", "NEXT", "QEND", "NEW"))
dt, ET, COMPANY, history, NORM = G["dt"], G["ET"], G["COMPANY"], G["history"], G["NORM"]

MORE = {
    "GE28": ("0000040545-10-000002", "eightk", "EX-99", "Q4 and full-year 2009 results (8-K exhibit 99)", "the Q4 2009 print, the 2009 figures and the 2010 framework's words"),
    "GE29": ("0000040545-10-000008", "eightk", "EX-99", "2009 on the segments of January 1, 2010 (8-K exhibit 99)", "the 2009 segments as reorganized on January 1, 2010"),
    "GE30": ("0000040545-10-000010", "tenk", "10-K", "FY2009 Form 10-K", "the FY2009 history vintage: 2005-2009; the business and risk-factor sentences"),
    "GE31": ("0000040545-10-000018", "eightk", "EX-99", "Q1 2010 results (8-K exhibit 99)", "the Q1 2010 print"),
    "GE32": ("0000040545-10-000043", "eightk", "EX-99.E", "FY2009 report on the segments of January 1, 2010 (8-K exhibit 99)", "the 2009 segments as reorganized on January 1, 2010, repeated"),
    "GE33": ("0000040545-10-000047", "eightk", "EX-99", "Q2 2010 results (8-K exhibit 99)", "the Q2 2010 print"),
    "GE34": ("0001193125-10-173396", "tenq", "10-Q", "Q2 2010 Form 10-Q", "the $0.12 quarterly dividend"),
    "GE35": ("0000040545-10-000059", "eightk", "EX-99", "Q3 2010 results (8-K exhibit 99)", "the Q3 2010 print"),
    "GE36": ("0000040545-11-000002", "eightk", "EX-99", "Q4 and full-year 2010 results (8-K exhibit 99)", "the Q4 2010 print, the 2010 figures, the 2011 framework's words and the $0.14 quarterly dividend"),
    "GE37": ("0001193125-11-018501", "eightk", "8-K", "closing of the NBC Universal transaction with Comcast (8-K, item 2.01)", "GE's 49% interest in NBCUniversal from January 28, 2011"),
    "GE38": ("0001193125-11-047479", "tenk", "10-K", "FY2010 Form 10-K", "the FY2010 history vintage: 2006-2010; the business and risk-factor sentences"),
    "GE39": ("0000040545-11-000017", "eightk", "EX-99", "Q1 2011 results (8-K exhibit 99)", "the Q1 2011 print and the $0.15 quarterly dividend"),
    "GE40": ("0000040545-11-000035", "eightk", "EX-99", "Q2 2011 results (8-K exhibit 99)", "the Q2 2011 print"),
    "GE41": ("0000040554-11-000148", "eightk", "EX-99", "Q3 2011 results (8-K exhibit 99)", "the Q3 2011 print and the first words on 2012"),
    "GE42": ("0000040554-12-000008", "eightk", "EX-99", "Q4 and full-year 2011 results (8-K exhibit 99)", "the Q4 2011 print, the 2011 figures, the 2012 framework's words and the $0.17 quarterly dividend"),
    "GE43": ("0000040545-12-000016", "tenk", "10-K", "FY2011 Form 10-K", "the FY2011 history vintage: 2007-2011; the business and risk-factor sentences"),
    "GE44": ("0000040545-12-000019", "eightk", "EX-99", "GE Capital after the merger of GECS into GECC (8-K exhibit 99)", "GE Capital's 2011 revenues and segment profit with the run-off insurance operations"),
    "GE45": ("0000040545-12-000023", "eightk", "EX-99", "Q1 2012 results (8-K exhibit 99)", "the Q1 2012 print"),
    "GE46": ("0000040545-12-000061", "eightk", "EX-99", "Q2 2012 results (8-K exhibit 99)", "the Q2 2012 print"),
    "GE47": ("0000040545-12-000078", "eightk", "EX-99", "Q3 2012 results (8-K exhibit 99)", "the Q3 2012 print"),
    "GE48": ("0000040545-12-000095", "eightk", "EX-99", "2011 on the eight segments of October 1, 2012 (8-K exhibit 99)", "the 2011 segments as reorganized in the fourth quarter of 2012"),
    "GE49": ("0000040545-13-000006", "eightk", "EX-99", "Q4 and full-year 2012 results (8-K exhibit 99)", "the Q4 2012 print, the 2012 figures, the 2013 framework's words and the $0.19 quarterly dividend"),
    "GE50": ("0000040545-13-000036", "tenk", "10-K", "FY2012 Form 10-K", "the FY2012 history vintage: 2008-2012; the business and risk-factor sentences"),
    "GE51": ("0000040545-13-000048", "eightk", "EX-99", "Q1 2013 results (8-K exhibit 99)", "the Q1 2013 print"),
    "GE52": ("0000040545-13-000072", "eightk", "EX-99", "Q2 2013 results (8-K exhibit 99)", "the Q2 2013 print"),
    "GE53": ("0000040545-13-000081", "eightk", "EX-99", "Q3 2013 results (8-K exhibit 99)", "the Q3 2013 print"),
}
SRC.update(MORE)
for sid, (acc, folder, typ, title, supports) in MORE.items():
    r = ACC[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day, how = t.date().isoformat(), f"accepted {t:%Y-%m-%d %H:%M} ET"
    if t.hour >= 16:
        day = min(d for d in DAYS if d > day)
        how += ", after the close: counted from the next trading day"
    else:
        how += ", before the open" if (t.hour, t.minute) < (9, 30) else ", before the close"
        assert day in PX, (sid, day, "not a trading day")
    SOURCES[sid] = {"published": day, "filed": how, "title": f"{COMPANY}, {title} (accession {acc})",
                    "url": f"https://www.sec.gov/Archives/edgar/data/40545/{acc.replace('-', '')}/{r[4]}", "supports": supports}

# ── the four 10-Ks: five-year selected data, diluted shares, statement of earnings, segments ──
TENK = {"GE30": 2009, "GE38": 2010, "GE43": 2011, "GE50": 2012}
QREV = r"Total revenues(?: and other income)?"
PRE = r"(?:Earnings (?:\(loss\) )?from continuing operations )?before income taxes"
TAXP = {}
for sid, y in TENK.items():
    G["five"](sid, y, at(sid, rf"per-share amounts in dollars\) \| {y} \| {y - 1} \| {y - 2} \| {y - 3} \| {y - 4}"), "Revenues(?: and other income)?")
    v = find(sid, "Total average equivalent shares", 6)[1]
    SHARES[sid] = {y - k: v[2 * k] for k in range(3)}
    i, rev = find(sid, QREV, 3, at(sid, rf"^For the years ended December 31 \(In millions; per-share amounts in dollars\) \| {y} \|"))
    j, pti = find(sid, PRE, 3, i)
    TAXP[sid] = (find(sid, r"Benefit \(provision\) for income taxes(?: \(Note \d+\))?", 3, j)[1][0], pti[0])
    ST[sid] = {y - k: {"rev": rev[k], "pti": pti[k]} for k in range(3)}
    SG[sid] = G["seg_totals"](sid, y)
    assert all(SG[sid][y - k]["rev"] == ST[sid][y - k]["rev"] == FIVE[sid][y - k]["rev"] for k in range(3)), sid
E_ORDER[:0] = list(reversed(TENK))
S_ORDER[:0] = list(reversed(TENK))

# ── segment lines ──
G10 = ["Energy Infrastructure", "Technology Infrastructure", "NBC Universal", "GE Capital", "Home & Business Solutions"]
G11 = ["Energy Infrastructure", "Aviation", "Healthcare", "Transportation", "Home & Business Solutions", "GE Capital"]
G12 = ["Power & Water", "Oil & Gas", "Energy Management", "Aviation", "Healthcare", "Transportation", "Home & Business Solutions", "GE Capital"]
LINES = {2009: NEW, 2010: G10, 2011: G11, 2012: G12}
FOOT = r"(?: ?\([a-z]\))?"


def lines(sid, names, n, k, a, total_n=None):
    """The segments' revenues (year, year before) from line a on: columns k and k+1 of rows with n numbers; they add to the printed total."""
    v = {x: find(sid, re.escape(x) + FOOT, n, a, a + 16)[1][k:k + 2] for x in names}
    t = find(sid, "Total segment revenues", n, a, a + 18)[1][k:k + 2]
    for c in (0, 1):
        assert abs(sum(x[c] for x in v.values()) - t[c]) <= 1, (sid, "segments do not add", c, v, t)
    return [[x, round(w[0] / 1000, 3), pct(w[1], w[0])] for x, w in v.items()]


def ten_k_groups(sid, y):
    a = at(sid, r"^Summary of Operating Segments$")
    a = at(sid, r"^Revenues(?:\(a\))?$", a)
    return lines(sid, LINES[y], 5, 0, a)


recasts = []


def recast(sid, fy, groups, sp, rev, basis, note):
    assert abs(rev - FIVE["GE30" if fy == 2009 else "GE43"][fy]["rev"]) <= (0 if sid != "GE48" else 12), (sid, "a consolidated figure moved", rev)
    k = f"FY{fy % 100:02d}"
    recasts.append({"published": pub(sid), "source": sid, "fy": fy, "groups": groups, "groups_basis": f"{k} segment revenues ({basis})", "op_margin": mg(sp, rev),
                    "op_margin_note": f"{k} total segment profit ${sp:,.0f}M / revenues ${rev:,.0f}M ({basis})", "note": note})


# February 19, 2010: 2009 and 2008 on the lines of January 1, 2010; 'Capital Finance' there is GE Capital from the May 8-K on
i09, i08 = at("GE29", r"^2009 \| Quarter"), at("GE29", r"^2008 \| Quarter")
N29 = [x.replace("GE Capital", "Capital Finance") for x in G10]
one = lambda sid, x, a: find(sid, re.escape(x) + FOOT, 5, a, a + 16)[1][0]
v29 = {x: (one("GE29", x, i09), one("GE29", x, i08)) for x in N29}
for c, a in ((0, i09), (1, i08)):
    assert sum(w[c] for w in v29.values()) == find("GE29", "Total segment revenues", 5, a)[1][0]
sp29, rev29 = find("GE29", "Total segment profit", 5, i09)[1][0], find("GE29", "continuing operations", 5, i09)[1][0]
need("GE32", "Earnings from continuing operations – diluted | 1.03 | 1.78 | 2.20 | 1.86 | 1.63"), need("GE32", "Revenues | 156,783 | 182,515 | 172,488 | 151,568 | 136,262")
need("GE32", "Total segment profit | 18,261 | 25,579 | 28,883 | 24,752 | 21,564")
recast("GE29", 2009, [[x, round(w[0] / 1000, 3), pct(w[1], w[0])] for x, w in v29.items()], sp29, rev29, "8-K of February 19, 2010, new segments", "segments reorganized effective January 1, 2010")
v32 = {x: find("GE32", re.escape(x), 5, at("GE32", r"^Summary of Operating Segments$"))[1][:2] for x in G10}
assert [w[0] for w in v32.values()] == [w[0] for w in v29.values()] and sp29 == 18261
recast("GE32", 2009, [[x, round(w[0] / 1000, 3), pct(w[1], w[0])] for x, w in v32.items()], sp29, rev29, "8-K of May 6, 2010, new segments", "the FY2009 report on the segments of January 1, 2010; revenues and EPS unchanged")
# March 16, 2012: GE Capital with the run-off insurance; the other five lines of the FY2011 10-K unchanged
c44 = find("GE44", "GE Capital, as adjusted", 3)[1]
s44 = find("GE44", "GE Capital, as adjusted", 3, at("GE44", r"^Segment Profit$"))[1]
c0, s0 = find("GE44", "GE Capital, as reported", 3)[1][0], find("GE44", "GE Capital, as reported", 3, at("GE44", r"^Segment Profit$"))[1][0]
g43 = ten_k_groups("GE43", 2011)
assert next(g for g in g43 if g[0] == "GE Capital")[1] == round(c0 / 1000, 3)
recast("GE44", 2011, [[n, round(c44[0] / 1000, 3), pct(c44[1], c44[0])] if n == "GE Capital" else [n, v, p] for n, v, p in g43], SG["GE43"][2011]["sp"] + s44[0] - s0, SG["GE43"][2011]["rev"],
       "FY2011 10-K, GE Capital from the 8-K of March 16, 2012", "GE Capital includes the run-off insurance operations after the merger of GECS into GECC")
# December 12, 2012: 2011 on eight lines; the growth from the exhibit's yearly table
hy = at("GE48", r"^\(In millions\) \| 2011 \| 2010 \| 2009")
v48 = lines("GE48", G12, 3, 0, hy)
sp48, rev48 = find("GE48", "Total segment profit", 3, hy)[1][0], find("GE48", "continuing operations", 3, hy)[1][0]
recast("GE48", 2011, v48, sp48, rev48, "8-K of December 12, 2012, new segments", "eight segments from the fourth quarter of 2012")

# ── prints ──
PRINTS = [("Q4 2009", "GE28"), ("Q1 2010", "GE31"), ("Q2 2010", "GE33"), ("Q3 2010", "GE35"), ("Q4 2010", "GE36"), ("Q1 2011", "GE39"), ("Q2 2011", "GE40"), ("Q3 2011", "GE41"),
          ("Q4 2011", "GE42"), ("Q1 2012", "GE45"), ("Q2 2012", "GE46"), ("Q3 2012", "GE47"), ("Q4 2012", "GE49"), ("Q1 2013", "GE51"), ("Q2 2013", "GE52"), ("Q3 2013", "GE53")]
REVW = {      # the release's own line on revenues
    "GE28": "Fourth-quarter revenues fell 10% to $41.4 billion.",
    "GE31": "Company revenues of $36.6 billion, down 5%; Industrial sales declined 2%",
    "GE33": "Company revenues of $37.4 billion, down 4%",
    "GE35": "Revenues decreased 5% to $35.9 billion.",
    "GE36": "Revenues grew to $41.4 billion for the quarter, the company’s first positive growth in nine quarters.",
    "GE39": "First-quarter revenues increased 6% to $38.4 billion.",
    "GE40": "Total revenues of $35.6 billion for 2Q’11, down 4%; up 7% excluding impact of NBCU",
    "GE41": "Third-quarter revenues were $35.4 billion for the quarter, up 12% excluding the impact of NBCU, and were flat compared to revenues of $35.4 billion from the prior year’s quarter.",
    "GE42": "Total revenues for the quarter were $38.0 billion, up 4% excluding the impact of NBCU.",
    "GE45": "First-quarter revenues decreased 8% to $35.2 billion and were up 4% excluding NBCU revenues.",
    "GE46": "Total Revenues of $36.5 billion, up 2%",
    "GE47": "Total Revenues of $36.3 billion, up 3%, up 6% ex. FX",
    "GE49": "Revenues were $39.3 billion for the quarter, up 4%, and $147.4 billion for the year.",
    "GE51": "First-quarter revenues were flat at $35.0 billion.",
    "GE52": "Second-quarter revenues were down 4% at $35.1 billion.",
    "GE53": "Third-quarter revenues were down 1% at $35.7 billion."}
ORDERS = {    # the release's first line on orders or backlog among its highlights
    "GE28": "Infrastructure orders of $22.1 billion in 4Q up $3.7 billion from 3Q; equipment orders up 25% from 3Q",
    "GE31": "Total company orders of $17.1 billion, down 8%; total backlog steady at $174 billion",
    "GE33": "Total company orders of $19.2 billion, up 8%; equipment orders up 17%",
    "GE35": "Total company orders of $19.4 billion, up 7%; equipment orders up 9%",
    "GE36": "Infrastructure orders of $24.8 billion up 12% from year ago; equipment up 20%; services up 5%",
    "GE39": "Infrastructure orders of $19 billion, up 13%",
    "GE40": "Infrastructure orders up 24%, with equipment up 33%, services up 16%",
    "GE41": "Industrial backlog of $191 billion, a record",
    "GE42": "Infrastructure orders of $28.6 billion up 15% for the quarter; Equipment up 23%; Services up 7%",
    "GE45": "Record first quarter Infrastructure orders of $23.1 billion, up 20%; Equipment up 29%; Services up 11%",
    "GE46": "YTD orders up 8%, 2Q Infrastructure orders, down 1%, up 1% excluding FX",
    "GE47": "3Q orders up 4% ex. Wind & ex. foreign exchange (FX)",
    "GE49": "4Q orders up 7% ex. Wind and FX; Growth region orders up 12%",
    "GE51": "1Q orders up 6% ex. Wind and FX; Growth region orders up 17%",
    "GE52": "2Q orders +4%; U.S. orders +20%",
    "GE53": "U.S. orders +18%, Europe orders +17%, growth market orders +22%"}
STATED = {    # growth the release states in words, against the figures: (total revenues, GECS or GECC revenues and their phrase, industrial sales and theirs)
    "GE28": (-10, -14, "GECS revenues fell 14% versus last year to $13.5 billion.", -9, "Industrial sales were $28.3 billion, down 9% from 2008."),
    "GE31": (-5, -9, "GE Capital Services’ (GECS) revenues fell 9% versus the first quarter of last year to $13.2 billion.", -2, "Industrial sales were $23.5 billion, down 2% from the first quarter of 2009."),
    "GE33": (-4, -2, "GE Capital Services’ (GECS) revenues fell 2% versus last year to $13.1 billion.", -6, "Industrial sales were $24.4 billion, down 6% from the second quarter of 2009."),
    "GE35": (-5, -2, "GE Capital Services’ revenues fell 2% versus last year to $12.5 billion.", -6, "Industrial sales were $23.6 billion, down 6% from the third quarter of 2009."),
    "GE36": (1, None, None, None, None),
    "GE39": (6, 3, "GE Capital Services’ (GECS) revenues increased 3% from last year to $13.2 billion.", -6, "Industrial sales of $22.1 billion decreased 6% versus 2010."),
    "GE40": (-4, -1, "GE Capital Services’ (GECS) revenues decreased 1% from last year to $12.4 billion.", -6, "Industrial sales of $23.0 billion decreased 6% versus 2010."),
    "GE41": (0, 1, "GE Capital Services (GECS) revenues of $12.0 billion were up 1% from the third quarter of 2010.", -2, "Industrial sales of $23.2 billion decreased 2% compared to 2010 and increased 18% excluding NBCU."),
    "GE42": (-8, None, None, None, None),
    "GE45": (-8, -12, "GE Capital Corporation (GECC) revenues of $11.4 billion decreased 12% from last year.", 7, "Industrial sales of $23.7 billion increased 7% versus 2011."),
    "GE46": (2, -8, "GE Capital (GECC) revenues of $11.5 billion decreased 8% from last year, driven by lower assets in-line with plan.", 9, "Industrial sales of $25.1 billion increased 9% versus the second quarter of 2011."),
    "GE47": (3, -5, "GECC revenues of $11.4 billion decreased 5% from last year, driven by lower assets, in-line with plan.", 7, "Industrial sales of $24.7 billion increased 7% versus the third quarter of 2011."),
    "GE49": (4, None, None, None, None),
    "GE51": (0, 2, "GECC revenues of $11.5 billion rose 2% from last year.", -6, "Industrial sales of $22.3 billion fell 6% versus the first quarter of 2012."),
    "GE52": (-4, -3, "GECC revenues of $11 billion fell 3% from last year.", -2, "Industrial sales of $24.6 billion fell 2% versus the second quarter of 2012."),
    "GE53": (-1, -5, "GECC revenues of $10.7 billion fell 5% from last year.", 2, "Industrial sales of $25.3 billion rose 2% versus the third quarter of 2012.")}
ONEOFF = {    # one-time items the release sizes per share, for the EPS note (the figures stay as reported)
    "GE28": "Restructuring and other charges of $0.09 per share were partially offset by other benefits in the quarter",
    "GE36": "One-time items offset for the fourth quarter of 2010.",
    "GE39": "GE completed the NBC Universal transaction, resulting in a $0.04 per-share after-tax gain and a 49% ownership in the new entity.",
    "GE41": "As expected, the redemption resulted in a $0.08 per share one-time impact.",
    "GE51": "Gains from the sale of GE’s remaining stake in NBCUniversal were $0.04 per share above the cost of Industrial restructuring and other charges."}
QHEAD = r"^Three [Mm]onths [Ee]nded (?:March|June|September|December) \d+(?:, \d{4})? \| 20"
YHEAD = r"^(?:Years? ended|Twelve [Mm]onths [Ee]nded) December 31 \| 20"
prints = []
for qn, sid in PRINTS:
    q, fy = int(qn[1]), int(qn[-4:])
    fin_name = "GECC" if fy >= 2012 else "GECS"
    rows = {}

    def g(label, n, a, key, b=None):
        i, v = find(sid, label, n, a, b)
        rows[key] = norm(ROWS[sid][i])
        return i, v

    def block(a, tag=""):
        i, rev = g(QREV, 6, a, tag + "total revenues")
        _, ind = g("Sales of goods and services", 6, a, tag + "sales of goods and services", i)
        _, fe = g(fin_name + " earnings from continuing operations", 4, a, tag + fin_name + " earnings from continuing operations", i)
        _, prov = g("(?:Provision for losses on financing )?receivables", 2, i, tag + "provision for losses on financing receivables")
        j, pti = g(r"(?:Earnings (?:\(loss\) )?from continuing )?(?:operations )?before income taxes", 6, i, tag + "earnings before income taxes")
        _, tax = g(r"Benefit \(provision\) for income taxes", 6, j, tag + "income taxes")
        k, eps = g("Diluted earnings per share", 2, j, tag + "diluted eps from continuing operations")
        head = " ".join(ROWS[sid][k - 2:k]).lower().replace("per share amounts", "per-share amounts")
        assert "per-share amounts" in head and "continuing" in head.split("per-share amounts")[1], (sid, head)
        _, sh = g("Diluted shares", 2, k, tag + "diluted shares")
        return dict(rev=rev, ind=ind, pti=pti, tax=tax, eps=eps, sh=sh, fe=fe, prov=prov)

    load(sid)
    a = at(sid, QHEAD)
    assert QEND[q] in ROWS[sid][a] and f"| {fy} | {fy - 1} |" in ROWS[sid][a], (sid, ROWS[sid][a])
    B = block(a)
    sm = at(sid, r"^Summary of Operating Segments")
    _, sp = g("Total segment profit", 2, sm, "total segment profit")
    cash = g("Cash & marketable securities", 1, 0, "cash and marketable securities")[1][0]
    rev, ind, fin, pti, eps, prov = B["rev"], B["ind"][2:4], B["rev"][4:6], B["pti"], B["eps"], B["prov"]
    raw = {"rev_m": rev[0], "rev_prior_m": rev[1], "ind_m": ind[0], "ind_prior_m": ind[1], "fin_m": fin[0], "fin_prior_m": fin[1], "sp_m": sp[0], "sp_prior_m": sp[1],
           "pti_m": pti[0], "pti_prior_m": pti[1], "eps_q": eps[0], "eps_q_prior": eps[1], "dil_sh_m": B["sh"][0]}
    segm, ptm = mg(sp[0], rev[0]), mg(pti[0], rev[0])
    for t in (REVW[sid], ORDERS[sid]):
        need(sid, t)
    d = dt.date.fromisoformat(pub(sid))
    P = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid, "release": f"{MON[d.month - 1]} {d.day}", "release_time": SOURCES[sid]["filed"], "raw": raw, "rows": rows,
         "sales_b": round(rev[0] / 1000, 3), "sales_pct": pct(rev[1], rev[0]) + 0.0, "ind_pct": pct(ind[1], ind[0]), "fin_pct": pct(fin[1], fin[0]),
         "segm": segm, "segm_bp": round((segm - mg(sp[1], rev[1])) * 100 + 0.0, 1), "ptm": ptm, "ptm_bp": round((ptm - mg(pti[1], rev[1])) * 100 + 0.0, 1),
         "eps_q": eps[0], "eps_q_prior": eps[1], "diluted_shares_m": B["sh"][0],
         "sales_note": f"revenues ${rev[0]:,.0f}M vs ${rev[1]:,.0f}M a year earlier ('{REVW[sid].rstrip('.;')}')",
         "seg_note": f"industrial sales ${ind[0]:,.0f}M vs ${ind[1]:,.0f}M, {fin_name} revenues ${fin[0]:,.0f}M vs ${fin[1]:,.0f}M; {fin_name} earnings from continuing operations "
                     f"${B['fe'][2]:,.0f}M vs ${B['fe'][3]:,.0f}M, its provision for losses on financing receivables ${prov[0]:,.0f}M vs ${prov[1]:,.0f}M",
         "margin_note": f"total segment profit ${sp[0]:,.0f}M vs ${sp[1]:,.0f}M, earnings from continuing operations before income taxes ${pti[0]:,.0f}M vs ${pti[1]:,.0f}M",
         "eps_note": f"diluted, continuing operations, ${eps[0]:.2f} vs ${eps[1]:.2f}" + (f" ('{need(sid, ONEOFF[sid]).rstrip('.')}')" if sid in ONEOFF else ""),
         "orders_note": f"'{ORDERS[sid].rstrip('.,;')}'",
         "cash_note": f"cash and marketable securities ${cash:g}B at {QEND[q]}, {fy}", "next_print": NEXT[q], "source_title": SRC[sid][3]}
    if fin_name != "GECS":
        P["fin_name"] = fin_name
    st = STATED[sid]
    for key, v, phrase in (("sales_pct", st[0], None), ("fin_pct", st[1], st[2]), ("ind_pct", st[3], st[4])):
        if v is not None:
            assert abs(P[key] - v) <= 0.6, (sid, key, P[key], v)
            phrase and need(sid, phrase)
    ago = by[f"Q{q} {fy - 1}"]
    moved = {k: round(raw[k[:-2] + "_prior_m"] / ago["raw"][k] - 1, 4) for k in ("rev_m", "ind_m", "fin_m", "sp_m")}
    print(qn, "year-ago quarter against its own release:", moved, "EPS", raw["eps_q_prior"], ago["raw"]["eps_q"])
    # segment profit moves more: the lines of January 2010, and in 2011 NBC Universal's share in corporate items in both years
    assert all(abs(x) < 0.045 for k, x in moved.items() if k != "sp_m") and abs(moved["sp_m"]) < (0.17 if fy == 2011 else 0.11), (qn, moved)
    if q == 4:
        Y = block(at(sid, YHEAD), "year: ")
        n = len(cells(ROWS[sid][find(sid, "Total segment profit", 4, sm)[0]]))
        col = {6: 3, 4: 2}[n]                     # the older release prints its percentages without a sign
        spy = find(sid, "Total segment profit", n, sm)[1][col:col + 2]
        k = f"FY{fy % 100:02d}"
        tx = -Y["tax"][0]
        P["fy_actual"] = {"fy": fy, "fy_label": k, "eps_normalized": Y["eps"][0], "revenue_usd_b": r4(Y["rev"][0] / 1000), "diluted_shares_m": Y["sh"][0],
                          "op_margin": mg(spy[0], Y["rev"][0]), "op_margin_note": f"{k} total segment profit ${spy[0]:,.0f}M / revenues ${Y['rev'][0]:,.0f}M ({qn} release)",
                          "pretax_margin": mg(Y["pti"][0], Y["rev"][0]),
                          "pretax_margin_note": f"{k} earnings from continuing operations before income taxes ${Y['pti'][0]:,.0f}M / revenues ${Y['rev'][0]:,.0f}M ({qn} release)",
                          "tax_rate": r4(tx / Y["pti"][0]), "tax_note": f"{k} {'provision for' if tx > 0 else 'benefit from'} income taxes ${abs(tx):,.0f}M / earnings before income taxes ${Y['pti'][0]:,.0f}M",
                          "sales_growth": pct(Y["rev"][1], Y["rev"][0]), "groups": lines(sid, LINES[fy], n, col, sm),
                          "groups_basis": f"{k} segment revenues ({qn} release)", "normalization_note": f"{k} ${Y['eps'][0]:.2f} from the {qn} release's full year, as reported, until the 10-K"}
        # the year before as this release prints it, where it differs from the 10-K before: it stands until the 10-K that follows
        kid = next(s for s in E_ORDER if pub(s) < pub(sid))
        was, now_ = FIVE[kid][fy - 1], {"eps_normalized": Y["eps"][1], "revenue_usd_b": r4(Y["rev"][1] / 1000), "diluted_shares_m": Y["sh"][1]}
        assert SHARES[kid][fy - 1] == Y["sh"][1], qn
        if (was["eps"], was["rev"]) != (Y["eps"][1], Y["rev"][1]):
            P["fy_actual"]["restates"] = {str(fy - 1): now_}
            P["fy_actual"]["normalization_note"] += f"; FY{(fy - 1) % 100:02d} ${Y['eps'][1]:.2f} as that release restates it for discontinued operations"
            print("  restates", fy - 1, was, "->", now_)
    by[qn] = P
    prints.append(P)

# no year has listed one-off items near half its income, on its own Q4 release (or its quarters' releases for 2011's redemption)
need("GE28", "We recorded $2.2 billion after tax of restructuring and other charges in 2009")
need("GE36", "GE had $0.10 per share of tax benefits, including IRS settlements. Restructuring and other charges totaled $0.10 per share in the quarter.")
need("GE42", "Full-year 2011 Operating EPS Excluding Effects of Preferred Redemption of $1.37, up 22%")
need("GE49", "Positive one-time gains of $0.01 per share were more than offset by $0.02 per share of restructuring and other charges.")
assert 2200 < 0.5 * 11218 and 0.08 < 0.5 * 1.23

# ── guides: words only ──
W = "words: no figure for the company"
M12 = "we expect them to increase 50 basis points over the total year"
GUIDES = [
    dict(fy=2010, sid="GE28", doc="Q4 2009 release", quote="Last month, we reviewed a 2010 financial framework that was about flat with 2009", note=W),
    dict(fy=2010, sid="GE31", doc="Q1 2010 release", quote="Our 2010 framework remains achievable with potential for upside", note=W),
    dict(fy=2010, sid="GE35", doc="Q3 2010 release", quote="GE expects fourth-quarter 2010 Industrial revenues to grow sequentially from third quarter and to be about flat with the year-ago period.",
         note="one quarter of the industrial side, in words"),
    dict(fy=2011, sid="GE36", doc="Q4 2010 release", quote="2011 framework remains achievable and balanced", note=W),
    dict(fy=2011, sid="GE39", doc="Q1 2011 release", quote="Confident in full-year 2011 operating framework", note=W),
    dict(fy=2011, sid="GE41", doc="Q3 2011 release", quote="we remain confident in our full-year 2011 operating framework", note=W),
    dict(fy=2012, sid="GE41", doc="Q3 2011 release", bound="double-digit operating EPS growth in 2012", quote="Confident in 2011 framework; projecting double-digit operating EPS growth in 2012",
         note="a one-sided bound in words, on EPS without part of the pension cost"),
    dict(fy=2012, sid="GE42", doc="Q4 2011 release", quote="We are confident in our 2012 framework to realize double-digit earnings growth in our Industrial and Capital segments, increase margins and provide dividend "
         "growth to our shareholders in line with earnings.", note=W),
    dict(fy=2012, sid="GE45", doc="Q1 2012 release", quote="is on track to deliver double-digit earnings growth in 2012 for both Industrial businesses and GE Capital.", more=[M12],
         margin=f"'{M12}'", note=W),
    dict(fy=2012, sid="GE46", doc="Q2 2012 release", bound="double-digit EPS growth expectations for 2012", quote="We are confident in our double-digit EPS growth expectations for 2012",
         note="a one-sided bound in words"),
    dict(fy=2012, sid="GE47", doc="Q3 2012 release", quote="No change in company outlook; on track to deliver on double-digit earnings growth in 2012", note=W),
    dict(fy=2013, sid="GE49", doc="Q4 2012 release", quote="we are well-positioned to achieve our 2013 framework: double-digit earnings growth and solid organic revenue growth for the Industrial segment", note=W),
    dict(fy=2013, sid="GE51", doc="Q1 2013 release", quote="Overall framework for the year remains unchanged", margin="'GE continues to plan margin growth of 70 basis points for the year'",
         more=["GE continues to plan margin growth of 70 basis points for the year"], note=W),
    dict(fy=2013, sid="GE52", doc="Q2 2013 release", quote="Overall framework for 2013 remains unchanged", margin="'GE remains on track for planned margin growth of 70 basis points for the year'",
         more=["GE remains on track for planned margin growth of 70 basis points for the year"], note=W),
    dict(fy=2013, sid="GE53", doc="Q3 2013 release", quote="Overall framework for 2013 remains unchanged", margin="'we are on track for planned margin expansion of 70 basis points for the year'",
         more=["we are on track for planned margin expansion of 70 basis points for the year"], note=W),
]
guides = []
for x in GUIDES:
    for t in [x["quote"]] + x.get("more", []) + ([x["bound"]] if x.get("bound") else []):
        need(x["sid"], t)
    guides.append({"fy": x["fy"], "published": pub(x["sid"]), "source": x["sid"], "doc": x["doc"], "quote": x["quote"].rstrip("."), "more_quotes": x.get("more", []), "eps_guide": None,
                   "eps_guide_note": None, "eps_bound": x.get("bound"), "rev_guide_usd_b": None, "note": x["note"]})
    if x.get("margin"):
        guides[-1]["margin_words"] = x["margin"]

# ── dividends: each rate from the first GE filing that states it in numbers ──
DIV = []
for sid, r, t in (("GE34", 0.12, "On July 23, 2010, the GE Board of Directors increased our quarterly dividend 20% from $0.10 per outstanding share of common stock to $0.12 per outstanding share of common stock"),
                  ("GE36", 0.14, "Dividends declared per common share | 0.14 | 0.10 | 40%"),
                  ("GE39", 0.15, "Raised dividend $0.01 to $0.15/quarter effective 3Q ’11; third increase in last 12 months"),
                  ("GE42", 0.17, "GE’s Board of Directors raised the Company’s quarterly dividend $0.02 to $0.17 per outstanding share of the Company’s common stock."),
                  ("GE49", 0.19, "GE’s Board of Directors raised the Company’s dividend 12% to $0.19 per outstanding share of the Company’s common stock")):
    doc = {"GE34": "Q2 2010 10-Q"}.get(sid) or next(p["quarter"] for p in prints if p["source"] == sid) + " release"
    DIV.append({"published": pub(sid), "source": sid, "quarterly": r, "note": f"${r:.2f} a quarter: '{need(sid, t).rstrip('.')}' ({doc})"})

# ── vintages ──
LINE12 = {"GE30": G["LINE"], "GE38": "aircraft engines, power generation, water processing, household appliances, medical imaging, business and consumer financing"}
LINE12["GE43"] = LINE12["GE38"]
LINE12["GE50"] = "aircraft engines, power generation, oil and gas production equipment, household appliances, medical imaging, business and consumer financing"
BIZ = {"GE30": G["BIZ07"], "GE38": "We are one of the largest and most diversified technology and financial services corporations in the world.",
       "GE50": "We are one of the largest and most diversified infrastructure and financial services corporations in the world."}
BIZ["GE43"] = BIZ["GE38"]
DV = {"GE30": (0.10, "On February 12, 2010, our Board of Directors approved a regular quarterly dividend of $0.10 per share of common stock"),
      "GE38": (0.14, "On February 11, 2011, our Board of Directors approved a regular quarterly dividend of $0.14 per share"),
      "GE43": (0.17, None), "GE50": (0.19, "on February 15, 2013, our Board of Directors approved a quarterly dividend of $0.19 per share of common stock")}
AIR = "In particular, the airline industry is highly cyclical"
VINT = []
for sid, y in TENK.items():
    doc, k = f"FY{y} 10-K", f"FY{y % 100:02d}"
    eps, rev, sh, de, ds, srcs = history(sid, y)
    econ = need(sid, re.search(r"They are also affected by local economic environments, including inflation, recession[^.]*\.", TXT[sid])[0])
    need(sid, AIR)
    assert len(re.findall(r"(?i)\bcyclical\b", TXT[sid])) == 1 and not re.search(r"(?i)\bcloud\b", TXT[sid]), sid
    sp, own, (tx, ptx) = SG[sid][y], ST[sid][y], TAXP[sid]
    _, cf = find(sid, r"GE cash from operating activities \(GE CFOA\)(?: ?\([a-z]\))?", 2)
    tr = find(sid, r"Net dispositions \(purchases\) of GE shares for treasury", 3)[1][0]
    dq, dt_ = DV[sid]
    if dt_ is None:
        dt_ = re.search(r"in December 2011,[^.]*\$0\.17 per share", TXT[sid]) or re.search(r"[^.]*\$0\.17 per share", TXT[sid])
        dt_ = dt_[0].strip()
    need(sid, dt_)
    v = {
        "published": pub(sid), "doc": doc, "sources": list(dict.fromkeys(srcs)), "company": COMPANY, "exchange": "NYSE", "symbol": "GE", "business_line": LINE12[sid], "fy_label": k,
        "fiscal_year_ends": {yy: f"{yy}-12-31" for yy in eps}, "eps_normalized": eps, "revenue_usd_b": rev, "diluted_shares_m": sh, "eps_detail": de, "shares_detail": ds, "eps_excluded": {},
        "shares_note": "average diluted shares, millions", "normalization": NORM, "pe_window_start": f"{y - 9}-01-01",
        "prev_fy_op_margin": mg(sp["sp"], sp["rev"]), "prev_fy_op_margin_note": f"{k} total segment profit ${sp['sp']:,.0f}M / revenues ${sp['rev']:,.0f}M ({doc})",
        "check_pretax_margin": mg(own["pti"], own["rev"]), "check_pretax_note": f"{k} earnings from continuing operations before income taxes ${own['pti']:,.0f}M / revenues ${own['rev']:,.0f}M ({doc})",
        "tax_rate": r4(-tx / ptx), "tax_note": f"{k} {'income taxes' if tx < 0 else 'income tax benefit'} ${abs(tx):,.0f}M / earnings before income taxes ${ptx:,.0f}M ({doc})", "prev_fy_sales_growth": pct(rev[str(y - 1)], rev[str(y)]),
        "dividend_annual": round(dq * 4, 4), "dividend_note": f"${dq:.2f} a quarter: '{dt_}' ({doc})", "cash_label": k, "cash_flow_b": cf[0],
        "cash_note": f"cash from GE's operating activities, dividends from GECS included ({doc})".replace("GECS", "GECC" if y == 2012 else "GECS"),
        "cash_return_text": f"net {'purchases' if tr < 0 else 'dispositions'} of GE shares ${abs(tr):,.0f}M in {y}", "groups": ten_k_groups(sid, y), "groups_basis": f"{k} segment revenues ({doc}" + ("; GE holds 49% of NBC Universal since January 28, 2011)" if y == 2010 else ")"),
        "margin_signal_name": "Pre-tax margin change", "kind": "DURABLE", "kind_text": "A diversified industrial and financial company",
        "why": f"'{need(sid, BIZ[sid])}' '{econ}' ({doc}). The {doc} calls the airline industry, a customer, 'highly cyclical' but not the business itself, so DURABLE (the kind changes the class label only)"}
    if y >= 2011:
        v["cloud_words"] = f"the {doc} does not use the word cloud"
    VINT.append(v)
for p in prints:                                # the full year of a Q4 release is the 10-K's that follows
    x = p.get("fy_actual")
    if x:
        v, y = next(v for v in VINT if v["doc"] == f"FY{x['fy']} 10-K"), str(x["fy"])
        for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
            assert v[k][y] == x[k], (p["quarter"], k, v[k][y], x[k])
        assert (v["prev_fy_op_margin"], v["check_pretax_margin"], v["tax_rate"], sorted(v["groups"])) == (x["op_margin"], x["pretax_margin"], x["tax_rate"], sorted(x["groups"])), p["quarter"]
for t in ("On January 28, 2011, GE closed the transaction with Comcast", "Comcast now controls and owns 51% of NBCUniversal Holdings, and GE owns the remaining 49%."):
    need("GE37", t)
LINES_BIZ = [{"published": pub("GE37"), "source": "GE37", "business_line": "power generation, aircraft engines, medical imaging, appliances, commercial and consumer finance, 49% of NBCUniversal",
              "note": "'On January 28, 2011, GE closed the transaction with Comcast'; 'GE owns the remaining 49%'"}]

# ── prices: every daily close of 2008-2013 inside the quarterly ranges the annual reports print ──
cl, outside, hl, off_ = 0, [], 0, []
SRC["GE_P"] = ("0000040554-14-000023", "tenk", "10-K", "FY2013 Form 10-K, for the price check alone", "")
for sid, y1 in {**TENK, "GE_P": 2013}.items():
    a = at(sid, r"^Common stock market price")
    qs = [l for l in ROWS[sid][a:a + 14] if re.match(r"(First|Second|Third|Fourth) quarter \|", l)]
    assert len(qs) == 8, sid
    for i, l in enumerate(qs):
        if sid != "GE_P":
            need(sid, l)
        hi, lo = cells(l)[:2]
        s, e = (f"{y1 - i // 4}-{x}" for x in G["Q_"][l.split()[0]])
        ds_ = [d for d in DAYS if s <= d <= e]
        for d_ in ds_:
            cl += 1
            if not lo * 0.999 <= PX[d_][2] * LATER <= hi * 1.001:
                outside.append((sid, d_, round(PX[d_][2] * LATER, 2), lo, hi))
        for x, w in ((hi, max(PX[d][0] for d in ds_) * LATER), (lo, min(PX[d][1] for d in ds_) * LATER)):
            hl += 1
            if abs(x / w - 1) > 0.012:
                off_.append((sid, y1 - i // 4, l.split()[0], x, round(w, 2)))
del SRC["GE_P"]
print("2008-2013 prices:", cl, "comparisons of a close with a printed range, outside:", outside, "|", hl, "quarterly highs and lows, off by more than 1.2%:", off_)
assert not outside

facts = {**old, "_doc": old["_doc"].replace("gen_ge.py", "gen_ge_2010.py (2008-2009: gen_ge.py)"), "sources": SOURCES, "history_vintages": old["history_vintages"] + VINT, "prints": old["prints"] + prints,
         "guides": old["guides"] + guides, "dividends": old["dividends"] + DIV, "segment_recasts": recasts, "business_lines": LINES_BIZ}
facts = json.loads(json.dumps(facts))
for k in old:                                    # every earlier fact unchanged, in place
    if k in ("history_vintages", "prints", "guides", "dividends"):
        assert facts[k][:len(old[k])] == old[k] and [x["published"] for x in facts[k]] == sorted(x["published"] for x in facts[k]), k
    elif k == "sources":
        assert all(facts[k][s] == x for s, x in old[k].items())
    elif k != "_doc":
        assert facts[k] == old[k], k
if "--check" in ARGS:
    same = json.load(open(OUT, encoding="utf-8")) == facts
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(DIR, "checklist.json"), "w", encoding="utf-8") as fh:
    json.dump({f: c for f, c in G["CHECK"].items()}, fh, ensure_ascii=False, indent=1)
print(f"{len(SOURCES)} sources, {len(facts['history_vintages'])} vintages, {len(facts['prints'])} prints, {len(facts['guides'])} guides, {sum(map(len, G['CHECK'].values()))} strings on the checklist")
for v in VINT:
    print(v["published"], v["doc"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["prev_fy_op_margin"], v["check_pretax_margin"], v["tax_rate"], v["cash_flow_b"], v["cash_return_text"], v["dividend_note"])
for p in prints:
    print(p["published"], p["quarter"], {k: p[k] for k in ("sales_b", "sales_pct", "ind_pct", "fin_pct", "segm", "segm_bp", "ptm", "ptm_bp", "eps_q", "eps_q_prior", "diluted_shares_m")})
for r in recasts:
    print(r["published"], r["fy"], r["op_margin"], r["groups"])
