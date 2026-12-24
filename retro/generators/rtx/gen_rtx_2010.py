#!/usr/bin/env python3
"""
Extend retro/facts/RTX.json with 2010-2013 (retro/README.md, "RTX 2010-2013"). It runs gen_rtx.py first, which regenerates every fact of
2008-2009 from its filings, appends the filings accepted from 2010-01-27 to 2013-12-31, and asserts that each earlier fact is unchanged.

    python3 retro/tools/edgar.py index 101829 DIR
    python3 retro/tools/edgar.py fetch 101829 DIR --from 1997-01-01 --to 2006-12-01 --forms 10-K 10-K/A
    python3 retro/tools/edgar.py fetch 101829 DIR --from 2006-12-01 --to 2010-02-28 --forms 8-K 10-Q 10-K
    python3 retro/tools/edgar.py fetch 101829 DIR --from 2010-03-01 --to 2013-12-31 --forms 8-K 8-K/A 10-Q 10-K
    python3 -I retro/generators/rtx/gen_rtx_2010.py DIR     # -> retro/facts/RTX.json, DIR/checklist.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist.json

Do not run gen_rtx.py by itself any more: it writes the 2008-2009 sheet.

What changes in these filings, each read from its own document:
- the release of Q4 2010 and later print net sales, without the other income that 'revenues' held; the year-ago figures likewise;
- the 8-K of March 15, 2012 prints 2011 revised for discontinued operations (a vintage of its own), and so do the 2012 releases;
- Carrier and UTC Fire & Security report as UTC Climate, Controls & Security from that 8-K on ('carrier_name' on the print), and Hamilton
  Sundstrand as UTC Aerospace Systems from the Q3 2012 release on;
- the four 2012 releases print no share count: the latest quarter's count in a filing public by then stands ('shares_from');
- a Q4 release that prints the year before on a new basis restates it until the 10-K ('restates' on fy_actual).

Extending: write the next range's generator the same way, on top of this one.
"""
import copy
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ARGS = sys.argv[:]
_src = open(os.path.join(HERE, "gen_rtx.py"), encoding="utf-8").read()
_out = 'OUT = os.path.join(ROOT, "retro", "facts", "RTX.json")'
assert _src.count(_out) == 1
DIR = ARGS[1]
G = {"__file__": os.path.join(HERE, "gen_rtx.py"), "__name__": "gen_rtx"}
sys.argv = [ARGS[0], DIR]
exec(compile(_src.replace(_out, 'OUT = os.path.join(sys.argv[1], "RTX_2008_2009.json")'), "gen_rtx.py", "exec"), G)
sys.argv = ARGS
old = json.loads(json.dumps(G["facts"]))
OUT = os.path.join(G["ROOT"], "retro", "facts", "RTX.json")
SRC, ROWS, TXT, SOURCES, DAYS, PX, LATER = (G[k] for k in ("SRC", "ROWS", "TXT", "SOURCES", "DAYS", "PX", "LATER"))
load, need, row, num, norm, pub, pct, mg, r4, f_ = (G[k] for k in ("load", "need", "row", "num", "norm", "pub", "pct", "mg", "r4", "f_"))
NUM, FIVE, OWN, SEG, TEN_K, COMPANY, MON, NEXT, QEND = (G[k] for k in ("NUM", "FIVE", "OWN", "SEG", "TEN_K", "COMPANY", "MON", "NEXT", "QEND"))
dt, ET = G["dt"], G["ET"]

NEW = {
    "UT24": ("0001193125-10-013700", "eightk", "EX-99", "Q4 and full-year 2009 results (8-K exhibit 99)", "the Q4 2009 print, the 2009 figures and the 2010 EPS guide"),
    "UT25": ("0001193125-10-027861", "tenk", "EX-13", "FY2009 Form 10-K (annual report, exhibit 13)", "the FY2009 history vintage: 2005-2009"),
    "UT26": ("0001193125-10-088248", "eightk", "EX-99", "Q1 2010 results (8-K exhibit 99)", "the Q1 2010 print and the 2010 guide"),
    "UT27": ("0001193125-10-092555", "tenq", "10-Q", "Q1 2010 Form 10-Q", "the $.425 quarterly dividend"),
    "UT28": ("0001193125-10-162272", "eightk", "EX-99", "Q2 2010 results (8-K exhibit 99)", "the Q2 2010 print and the 2010 guide"),
    "UT29": ("0001193125-10-232178", "eightk", "EX-99", "Q3 2010 results (8-K exhibit 99)", "the Q3 2010 print and the 2010 guide"),
    "UT30": ("0001193125-11-014340", "eightk", "EX-99", "Q4 and full-year 2010 results (8-K exhibit 99)", "the Q4 2010 print, the 2010 figures and the 2011 guide"),
    "UT31": ("0001193125-11-029695", "tenk", "EX-13", "FY2010 Form 10-K (annual report, exhibit 13)", "the FY2010 history vintage: 2006-2010"),
    "UT32": ("0001193125-11-102995", "eightk", "EX-99", "Q1 2011 results (8-K exhibit 99)", "the Q1 2011 print and the 2011 guide"),
    "UT33": ("0001193125-11-106870", "tenq", "10-Q", "Q1 2011 Form 10-Q", "the $0.48 quarterly dividend"),
    "UT34": ("0001193125-11-191826", "eightk", "EX-99", "Q2 2011 results (8-K exhibit 99)", "the Q2 2011 print and the 2011 guide"),
    "UT35": ("0001193125-11-254641", "eightk", "EX-99.1", "agreement to buy Goodrich Corporation (8-K exhibit 99.1)", "the 2011 guide, reaffirmed"),
    "UT36": ("0001193125-11-274341", "eightk", "EX-99", "Q3 2011 results (8-K exhibit 99)", "the Q3 2011 print and the 2011 guide"),
    "UT37": ("0001193125-12-022587", "eightk", "EX-99", "Q4 and full-year 2011 results (8-K exhibit 99)", "the Q4 2011 print, the 2011 figures and the 2012 guide"),
    "UT38": ("0001193125-12-047752", "tenk", "EX-13", "FY2011 Form 10-K (annual report, exhibit 13)", "the FY2011 history vintage: 2007-2011"),
    "UT39": ("0001193125-12-117555", "eightk", "EX-99.1", "financing of the Goodrich purchase and 2011 revised for discontinued operations (8-K exhibit 99.1)", "2011 from continuing operations and the 2012 guide with Goodrich"),
    "UT40": ("0001193125-12-177310", "eightk", "EX-99", "Q1 2012 results (8-K exhibit 99)", "the Q1 2012 print and the 2012 guide"),
    "UT41": ("0001193125-12-196669", "tenq", "10-Q", "Q1 2012 Form 10-Q", "the Q1 2012 diluted shares"),
    "UT42": ("0001193125-12-315790", "eightk", "EX-99", "Q2 2012 results (8-K exhibit 99)", "the Q2 2012 print and the 2012 guide"),
    "UT43": ("0001193125-12-322870", "tenq", "10-Q", "Q2 2012 Form 10-Q", "the Q2 2012 diluted shares; the $0.535 quarterly dividend"),
    "UT44": ("0001193125-12-430835", "eightk", "EX-99", "Q3 2012 results (8-K exhibit 99)", "the Q3 2012 print and the 2012 guide"),
    "UT45": ("0001193125-12-436499", "tenq", "10-Q", "Q3 2012 Form 10-Q", "the Q3 2012 diluted shares"),
    "UT46": ("0001193125-13-020009", "eightk", "EX-99", "Q4 and full-year 2012 results (8-K exhibit 99)", "the Q4 2012 print, the 2012 figures and the 2013 guide"),
    "UT47": ("0001193125-13-042195", "tenk", "EX-13", "FY2012 Form 10-K (annual report, exhibit 13)", "the FY2012 history vintage: 2008-2012 from continuing operations"),
    "UT48": ("0000101829-13-000003", "eightk", "EX-99", "Q1 2013 results (8-K exhibit 99)", "the Q1 2013 print and the 2013 guide"),
    "UT49": ("0000101829-13-000027", "eightk", "EX-99", "Q2 2013 results (8-K exhibit 99)", "the Q2 2013 print and the 2013 guide"),
    "UT50": ("0000101829-13-000042", "eightk", "EX-99", "Q3 2013 results (8-K exhibit 99)", "the Q3 2013 print and the 2013 guide; the 59-cent quarterly dividend"),
    # the 10-K documents themselves (business and risk-factor sentences); same accession and date as UT25, UT31, UT38 and UT47
    "UT25K": ("0001193125-10-027861", "tenk", "10-K", "FY2009 Form 10-K", "the business and risk-factor sentences"),
    "UT31K": ("0001193125-11-029695", "tenk", "10-K", "FY2010 Form 10-K", "the business and risk-factor sentences"),
    "UT38K": ("0001193125-12-047752", "tenk", "10-K", "FY2011 Form 10-K", "the business and risk-factor sentences"),
    "UT47K": ("0001193125-13-042195", "tenk", "10-K", "FY2012 Form 10-K", "the business and risk-factor sentences"),
}
assert not set(NEW) & set(SRC)
SRC.update(NEW)
for sid, (acc, folder, typ, title, supports) in NEW.items():
    r = G["ACC"][acc]
    assert not re.search(r"T0[45]:00:00", r[1]), (sid, "no acceptance time")
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day, how = t.date().isoformat(), f"accepted {t:%Y-%m-%d %H:%M} ET"
    if t.hour >= 16:
        day = min(d for d in DAYS if d > day)
        how += ", after the close: counted from the next trading day"
    else:
        how += ", before the open" if (t.hour, t.minute) < (9, 30) else ", before the close"
        assert day in PX, (sid, day, "not a trading day")
    assert "2010-01-27" <= day <= "2013-12-31", (sid, day)
    SOURCES[sid] = {"published": day, "filed": how, "title": f"{COMPANY}, {title} (accession {acc})",
                    "url": f"https://www.sec.gov/Archives/edgar/data/101829/{acc.replace('-', '')}/{r[4]}", "supports": supports}

# ── the annual reports: five-year summaries, the year's own figures and the segment note ──
TK = {"UT25": 2009, "UT31": 2010, "UT38": 2011, "UT47": 2012}
TEN_K.update(TK)
AT = r"(?i)^five[- ]year summary$"
DIL = "Net income attributable to common shareowners"
EPL = {"UT25": ("Income attributable to common shareowners before cumulative effect of a change in accounting principle 3", "^Diluted:$"), "UT31": (DIL, "^Diluted:$"), "UT38": (DIL, "^Diluted:$"),
       "UT47": ("Diluted earnings per share—Net income from continuing operations attributable to common shareowners", AT)}
for sid, last in TK.items():
    d = {"rev": row(sid, "Revenues 1" if sid == "UT25" else "Net sales", 5, AT),
         "cfo": row(sid, "Cash flow from operations|Cash flows provided by operating activities of continuing operations", 5, AT),
         "sh": row(sid, "Diluted", 5, r"^Average number of shares of Common Stock outstanding:$"), "eps": row(sid, EPL[sid][0], 5, EPL[sid][1])}
    FIVE[sid] = {last - i: {k: v[i] for k, v in d.items()} for i in range(5)}
    ptl = "Income from continuing operations before income taxes" if sid == "UT47" else "Income before income taxes"
    pt, tx = row(sid, ptl, 3), row(sid, "Income tax(?:es| expense)", 3, "^" + ptl)
    OWN[sid] = dict(capex=row(sid, "Capital expenditures", 5, AT)[0], rep=row(sid, r"Repurchases? of Common Stock\d?", 5, AT)[0], pt=pt[0], tx=tx[0])
six = ["Otis", "Carrier", "UTC Fire & Security", "Pratt & Whitney", "Hamilton Sundstrand", "Sikorsky"]
CCS = "UTC Climate, Controls & Security"
five_h = ["Otis", CCS, "Pratt & Whitney", "Hamilton Sundstrand", "Sikorsky"]
five_a = ["Otis", CCS, "Pratt & Whitney", "UTC Aerospace Systems", "Sikorsky"]
for sid in TK:
    names, out = (five_a if sid == "UT47" else six), {}
    vals = lambda l: [num(x) for x in re.findall(NUM, l.split("|", 1)[1].replace("|", " "))] if "|" in l else []
    i = next(i for i, l in enumerate(ROWS[sid]) if re.match(r"Total segment \|", l) and len(vals(l)) >= 6)      # the first table with three years of sales, then of operating profit
    for nm in names + ["Total segment"]:
        l = next(ROWS[sid][k] for k in range(i, i - 12, -1) if ROWS[sid][k].startswith(nm + " |"))
        v = vals(need(sid, l))
        out[nm] = (v[:3], v[3:6])
    for k in range(3):
        for s in (0, 1):
            assert abs(sum(out[n][s][k] for n in names) - out["Total segment"][s][k]) <= 1, (sid, "segments do not add", k, s)
    SEG[sid] = out

ORDER = ["UT47", "UT38", "UT31", "UT25"] + G["ORDER"]


def history(tenks):
    last = TEN_K[tenks[0]]
    eps, rev, sh, de, ds, src = {}, {}, {}, {}, {}, []
    for y in range(last - 9, last + 1):
        k = next(s for s in tenks if y in FIVE[s])
        d, f = FIVE[k][y], f_(k)
        eps[str(y)], rev[str(y)], sh[str(y)] = r4(d["eps"] / f), r4(d["rev"] / 1000), round(d["sh"] * f, 1)
        de[str(y)] = {"printed": d["eps"], "source": k, "divided_by": f}
        ds[str(y)] = {"printed_m": d["sh"], "source": k, "times": f}
        src.append(k)
    return eps, rev, sh, de, ds, list(dict.fromkeys([tenks[0]] + sorted(src, key=ORDER.index)))


# ── prints ──
PRINTS = [("Q4 2009", "UT24"), ("Q1 2010", "UT26"), ("Q2 2010", "UT28"), ("Q3 2010", "UT29"), ("Q4 2010", "UT30"), ("Q1 2011", "UT32"), ("Q2 2011", "UT34"), ("Q3 2011", "UT36"),
          ("Q4 2011", "UT37"), ("Q1 2012", "UT40"), ("Q2 2012", "UT42"), ("Q3 2012", "UT44"), ("Q4 2012", "UT46"), ("Q1 2013", "UT48"), ("Q2 2013", "UT49"), ("Q3 2013", "UT50")]
ITEMS = {     # the release's own words on restructuring and one-time items in the quarter (EPS stays as reported)
    "UT24": "Before these items, earnings per share grew 5 percent, or $0.06.",
    "UT26": "Before these items, earnings per share increased 13 percent year over year.",
    "UT28": "Before these charges, earnings per share increased 9 percent year over year.",
    "UT29": "Before these charges, earnings per share increased 9 percent year over year.",
    "UT30": "Before these charges, earnings per share increased 9 percent year over year.",
    "UT32": "Before these items, earnings per share increased 15 percent year over year.",
    "UT34": "Before these items, earnings per share increased $0.13 or 10 percent year over year.",
    "UT36": "Before these items, earnings per share increased $0.10 or 7 percent year over year.",
    "UT37": "Before these items, earnings per share increased $0.12 or 9 percent year over year.",
    "UT40": "Before these items, earnings per share increased 2 percent year over year.",
    "UT42": "Before these items, earnings per share increased 13 percent year over year.",
    "UT44": "Before these items, earnings per share decreased 6 percent year over year.",
    "UT46": "Before these items, earnings per share decreased $0.12 or 9 percent year over year.",
    "UT48": "Before these items, earnings per share increased 16 percent year over year.",
    "UT49": "Before these items, earnings per share increased 4 percent year over year.",
    "UT50": "Before these items, earnings per share increased 19 percent year over year."}
ORGANIC = {   # the release's own split of revenue growth, and the growth it states
    "UT24": ("Consolidated revenues for the quarter of $14.1 billion were 5 percent below prior year, including 6 points of organic decline and 1 point of net divestitures, offset by 3 points of favorable foreign currency translation.", -5),
    "UT26": ("Revenues of $12.1 billion for the quarter were 1 percent below prior year reflecting organic decline (4 points), mostly offset by favorable foreign currency translation (3 points).", -1),
    "UT28": ("Revenues of $13.9 billion for the quarter were 5 percent above prior year, including 4 points of organic growth and 1 point of net acquisitions.", 5),
    "UT29": ("Revenues of $13.5 billion for the quarter were 1 percent above prior year with 3 points of organic growth and 1 point of adverse foreign currency translation.", 1),
    "UT30": ("Consolidated sales for the quarter of $14.9 billion were 6 percent above prior year, including 6 percent of organic growth.", 6),
    "UT32": ("Sales for the quarter increased 11 percent to $13.3 billion with 9 percent organic growth.", 11),
    "UT34": ("Sales of $15.1 billion for the quarter were 9 percent above prior year with 6 points of organic growth and 4 points of favorable foreign currency translation, partially offset by 1 point of net divestitures.", 9),
    "UT36": ("Sales of $14.8 billion for the quarter were 9 percent above prior year including 6 points of organic growth and 4 points of favorable foreign currency translation.", 9),
    "UT37": ("Sales of $15.0 billion for the quarter were 1 percent above prior year including 2 points of organic growth and 1 point of net divestitures.", 1),
    "UT40": ("Sales for the quarter of $12.4 billion were 2 percent below prior year reflecting net divestitures of 2 points and adverse foreign currency translation of 1 point.", -2),
    "UT42": ("Sales for the quarter of $13.8 billion were 5 percent below prior year.", -5),
    "UT44": ("Sales for the quarter of $15.0 billion were 6 percent above prior year. Net acquisitions provided 11 points of growth.", 6),
    "UT46": ("Sales of $16.4 billion for the quarter were 14 percent above prior year. Net acquisitions provided 15 points of growth.", 14),
    "UT48": ("Sales for the quarter of $14.4 billion were 16 percent above prior year driven by the benefit of net acquisitions.", 16),
    "UT49": ("Sales for the quarter of $16.0 billion were 16 percent above prior year reflecting the benefit of net acquisitions.", 16),
    "UT50": ("Sales for the quarter of $15.5 billion were 3 percent above prior year reflecting the benefit of net acquisitions (2 points) and organic growth (1 point).", 3)}
ORDERS = {    # the first sentence of each release on orders
    "UT24": "Year over year order rates have remained stable, although at low levels, and we saw increases in some Asian economies, notably China,",
    "UT26": "New equipment orders at Otis were up 9 percent over the year ago first quarter, including 6 points from the weaker dollar.",
    "UT28": "New equipment orders at Otis were up 12 percent over the year ago second quarter, including favorable foreign exchange of 1 point.",
    "UT29": "New equipment orders at Otis were down 1 percent over the year ago third quarter.",
    "UT30": "New equipment orders at Otis were up 11 percent over the year ago fourth quarter.",
    "UT32": "New equipment orders at Otis were up 17 percent over the year ago first quarter including favorable foreign exchange of 3 percentage points.",
    "UT34": "New equipment orders at Otis were up 23 percent over the year ago second quarter including favorable foreign exchange of 8 percentage points.",
    "UT36": "New equipment orders at Otis were up 19 percent over the year ago third quarter including favorable foreign exchange of 7 percentage points.",
    "UT37": "New equipment orders at Otis were up 2 percent over the year ago fourth quarter with no impact from foreign exchange.",
    "UT40": "New equipment orders at Otis were down 9 percent over the year ago first quarter, including favorable foreign exchange of 1 percentage point, driven by the expected slow start to the year in China.",
    "UT42": "New equipment orders at Otis were down 7 percent over the year ago second quarter, including unfavorable foreign exchange of 3 percentage points.",
    "UT44": "New equipment orders at Otis were up 7 percent over the year ago third quarter, including unfavorable foreign exchange of 4 percentage points.",
    "UT46": "New equipment orders at Otis were up 12 percent over the year ago fourth quarter including adverse foreign exchange of 1 point, driven by strong order growth in China.",
    "UT48": "New equipment orders at Otis increased 24 percent over the year ago first quarter, led by 29 percent growth in China.",
    "UT49": "New equipment orders at Otis increased 23 percent over the year ago second quarter, led by 39 percent growth in China.",
    "UT50": "New equipment orders at Otis increased 4 percent over the year ago third quarter."}
NETSALES = "net sales leave out the other income that the releases to October 2010 counted in revenues, and the year-ago quarter is shown the same way"
CONT = "continuing operations, the year-ago quarter as the release shows it"
for sid in ("UT40", "UT42", "UT44"):
    need(sid, "All results in this release reflect continuing operations unless otherwise noted.")
SHARES_FROM = {"UT40": ("UT37", "Q4 2011", "Diluted shares"), "UT42": ("UT41", "Q1 2012", "Diluted weighted average number of shares outstanding"),      # the 2012 releases print no count
               "UT44": ("UT43", "Q2 2012", "Diluted weighted average number of shares outstanding"), "UT46": ("UT45", "Q3 2012", "Diluted weighted average number of shares outstanding")}
prints, by = copy.deepcopy(old["prints"]), {p["quarter"]: p for p in old["prints"]}
ST, SG = r"^Condensed Consolidated Statement of (?:Operations|Comprehensive Income)$", r"^Segment (?:Revenues|Net Sales) and Operating Profit$"
for qn, sid in PRINTS:
    q, fy, w = int(qn[1]), int(qn[-4:]), qn[1] == "1"
    n = 2 if w else 4
    rows = {}
    load(sid)

    def g(label, after, key=None, ops=False, skip=0):
        a = next(i for i, l in enumerate(ROWS[sid]) if re.search(after, norm(l)))
        if ops:
            a = next(i for i in range(a, len(ROWS[sid])) if norm(ROWS[sid][i]) == "Operating Profit")
        for l in ROWS[sid][a + 1:]:
            m = re.match(rf"(?:{label}) \|", l)
            if m:
                v = [num(c) for c in l[m.end():].split("|")]
                assert len(v) == n, (sid, l)
                rows[key or norm(m[0]).rstrip(" |").lower()] = need(sid, l)
                return v
        raise SystemExit(f"{sid}: no row {label!r} after {after!r}")

    netsales, cont, ccs = (fy, q) >= (2010, 4), fy >= 2012, fy >= 2012
    names = (five_a if (fy, q) >= (2012, 3) else five_h) if ccs else six
    rev = g("Net sales" if netsales else "Revenues", ST)
    pti = g("Income from continuing operations before income taxes" if cont else "Income before income taxes", ST, "pretax")
    if cont:
        eps = g("From continuing operations(?: attributable to common shareowners)?", r"^Earnings (?:\(Loss\) )?Per Share of Common Stock ?[-–—] ?Diluted:$", "diluted eps, continuing operations")
    else:
        eps = g("Diluted", ST, "diluted eps")
    if sid in SHARES_FROM:
        assert not any(re.match(r"Diluted(?: shares)? \|", l) for l in ROWS[sid]), (sid, "prints a share count")
        ssid, slab, lab = SHARES_FROM[sid]
        assert pub(ssid) < pub(sid)
        sh = [row(ssid, lab, 1)[0]]
    else:
        sh = g("Diluted(?: shares)?", r"^Average Shares$|^(?:Weighted )?[Aa]verage number of shares", "diluted shares")
    seg = {nm: g(re.escape(nm), SG, "sales: " + nm) for nm in names}
    so = {nm: g(re.escape(nm), SG, "operating profit: " + nm, ops=True) for nm in names}
    st, sop = g("Segment (?:Revenues|Sales)", SG), g("Segment Operating Profit", SG)
    assert g("Consolidated (?:Revenues|Net Sales)", SG)[0] == rev[0]
    for k in range(n):
        assert abs(sum(v[k] for v in seg.values()) - st[k]) <= 1 and abs(sum(v[k] for v in so.values()) - sop[k]) <= 1, (sid, "segments", k)
    first = CCS if ccs else "Carrier"
    c, p = seg[first], seg["Pratt & Whitney"]
    cash = row(sid, r"Cash and cash equivalents", 2, r"^Condensed Consolidated Balance Sheet$")
    raw = {"rev_m": rev[0], "rev_prior_m": rev[1], "carrier_m": c[0], "carrier_prior_m": c[1], "pw_m": p[0], "pw_prior_m": p[1], "segrev_m": st[0], "segrev_prior_m": st[1],
           "sp_m": sop[0], "sp_prior_m": sop[1], "pti_m": pti[0], "pti_prior_m": pti[1], "eps_q": eps[0], "eps_q_prior": eps[1], "dil_sh_m": sh[0]}
    segm, ptm = mg(sop[0], st[0]), mg(pti[0], rev[0])
    org, stated = ORGANIC[sid]
    for t in (ITEMS[sid], org, ORDERS[sid]):
        need(sid, t)
    # the quotation on orders is the release's first sentence on them
    firsts = [m.start() for m in re.finditer(r"New equipment orders at Otis|order rates have remained stable", TXT[sid])]
    assert abs(TXT[sid].index(norm(ORDERS[sid])) - firsts[0]) < 30, sid
    sg = {nm: pct(v[1], v[0]) for nm, v in seg.items()}
    d = dt.date.fromisoformat(pub(sid))
    word = "net sales" if netsales else "revenues"
    basis = (f"; {G['RECAST']}" if fy == 2009 else f"; {CONT}" if cont else f"; {NETSALES}" if netsales and (fy, q) <= (2011, 3) else "")
    P = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid, "release": f"{MON[d.month - 1]} {d.day}", "release_time": SOURCES[sid]["filed"], "raw": raw, "rows": rows,
         "sales_b": round(rev[0] / 1000, 3), "sales_pct": pct(rev[1], rev[0]), "carrier_pct": pct(c[1], c[0]), "pw_pct": pct(p[1], p[0]),
         "segm": segm, "segm_bp": round((segm - mg(sop[1], st[1])) * 100 + 0.0, 1), "ptm": ptm, "ptm_bp": round((ptm - mg(pti[1], rev[1])) * 100 + 0.0, 1),
         "eps_q": eps[0], "eps_q_prior": eps[1], "diluted_shares_m": sh[0],
         "sales_note": f"{word} ${rev[0]:,.0f}M vs ${rev[1]:,.0f}M a year earlier ('{org.rstrip('.')}')" + basis,
         "seg_note": ", ".join(f"{nm} {sg[nm]:+.1f}%" for nm in names if nm not in (first, "Pratt & Whitney")),
         "margin_note": f"segment operating profit ${sop[0]:,.0f}M vs ${sop[1]:,.0f}M, income {'from continuing operations ' if cont else ''}before income taxes ${pti[0]:,.0f}M vs ${pti[1]:,.0f}M",
         "eps_note": f"diluted{', continuing operations,' if cont else ''} ${eps[0]:.2f} vs ${eps[1]:.2f} as reported ('{ITEMS[sid].rstrip('.')}')", "orders_note": f"'{ORDERS[sid].rstrip('.,')}'",
         "cash_note": f"cash and cash equivalents ${cash[0]:,.0f}M at {QEND[q]}, {fy}", "next_print": NEXT[q], "source_title": SRC[sid][3]}
    if ccs:
        P["carrier_name"] = CCS
    if sid in SHARES_FROM:
        P["shares_from"] = {"source": SHARES_FROM[sid][0], "quarter": SHARES_FROM[sid][1]}
    assert abs(P["sales_pct"] - stated) <= 0.6, (sid, stated, P["sales_pct"])      # the growth the release states in words, against the figures
    ago = by[f"Q{q} {fy - 1}"]
    if fy == 2009:                                   # 2008 on the accounting standards adopted in January 2009
        same = ("carrier_m", "sp_m", "eps_q")
    elif (2010, 4) <= (fy, q) <= (2011, 3):          # net sales against revenues: the profit lines stay
        same = ("sp_m", "pti_m", "eps_q")
    elif fy == 2012:                                 # discontinued operations recast every line: only the segments never touched by them are the same
        same = ()
        assert seg["Otis"][1] == num(ago["rows"].get("sales: Otis", "| 0").split("|")[1]), sid
    elif qn == "Q1 2013":                            # UTC Power joined the discontinued operations in the second quarter of 2012: 8M of sales outside the segments
        same = ("carrier_m", "pw_m", "segrev_m", "sp_m", "eps_q")
        assert (ago["raw"]["rev_m"], rev[1]) == (12424, 12416)
    else:
        same = ("rev_m", "carrier_m", "pw_m", "segrev_m", "sp_m", "pti_m", "eps_q")
    for k in same:
        assert ago["raw"][k] == raw[k + "_prior" if k == "eps_q" else k[:-2] + "_prior_m"], (qn, k, ago["raw"][k])
    if q == 4:
        tx = row(sid, "Income tax(?:es| expense)", 4, r"^Income (?:from continuing operations )?before income taxes")
        y9 = [x for x in prints if x["fy"] == fy]
        assert len(y9) == 3
        assert sum(x["raw"]["sp_m"] for x in y9) + sop[0] == sop[2], qn
        assert fy == 2010 or abs(sum(x["raw"]["rev_m"] for x in y9) + rev[0] - rev[2]) <= 10, (qn, sum(x["raw"]["rev_m"] for x in y9) + rev[0], rev[2])
        L = f"FY{fy % 100:02d}"
        P["fy_actual"] = {"fy": fy, "fy_label": L, "eps_normalized": eps[2], "revenue_usd_b": round(rev[2] / 1000, 4), "diluted_shares_m": None if sid in SHARES_FROM else sh[2],
                          "op_margin": mg(sop[2], st[2]), "op_margin_note": f"{L} segment operating profit ${sop[2]:,.0f}M / segment {'sales' if netsales else 'revenues'} ${st[2]:,.0f}M ({qn} release)",
                          "pretax_margin": mg(pti[2], rev[2]), "pretax_margin_note": f"{L} income {'from continuing operations ' if cont else ''}before income taxes ${pti[2]:,.0f}M / {word} ${rev[2]:,.0f}M ({qn} release)",
                          "tax_rate": r4(abs(tx[2]) / pti[2]), "tax_note": f"{L} income taxes ${abs(tx[2]):,.0f}M / income before income taxes ${pti[2]:,.0f}M", "sales_growth": pct(rev[3], rev[2]),
                          "groups": [[nm, round(seg[nm][2] / 1000, 3), pct(seg[nm][3], seg[nm][2])] for nm in names], "groups_basis": f"{L} segment {'sales' if netsales else 'revenues'} ({qn} release)",
                          "normalization_note": f"{L} ${eps[2]:.2f} from the {qn} release's full year{', continuing operations' if cont else ''}, as reported, until the 10-K"}
        if sid in SHARES_FROM:
            P["fy_actual"]["shares_note"] = f"the release prints no share count, so {L} joins the share history with the 10-K"
        P["_prior"] = (eps[3], round(rev[3] / 1000, 4))
    by[qn] = P
    prints.append(P)

# ── the 8-K of March 15, 2012: 2011 revised for discontinued operations ──
R8 = "UT39"
load(R8)
need(R8, "The accompanying tables contain 2011 financial results revised for discontinued operations.")
T8 = "^2011 Revised for Discontinued Operations$"
r8 = lambda lab, after=T8, nth=0: row(R8, lab, 5, after, nth)
rec = {"rev": r8("Consolidated Sales"), "pt": r8("Income from continuing operations before income taxes"), "tx": r8("Income tax expense"), "sop": r8("Total Segment Operating Profit"),
       "st": r8("Total Segment Sales"), "eps": r8("Earnings per Share - Diluted", "^Continuing Operations$")}
s8 = {nm: r8(re.escape(nm)) for nm in five_h}
for k in range(5):
    assert abs(sum(v[k] for v in s8.values()) - rec["st"][k]) <= 1
q1 = by["Q1 2012"]["raw"]            # the year-ago quarter of the next release is this table's first quarter
assert (rec["rev"][0], rec["pt"][0], rec["eps"][0], rec["sop"][0], s8[CCS][0]) == (q1["rev_prior_m"], q1["pti_prior_m"], q1["eps_q_prior"], q1["sp_prior_m"], q1["carrier_prior_m"])
k10 = SEG["UT38"]                    # the FY2011 10-K, before the revision: the merged segment's growth and the two that lose businesses
assert s8["Otis"][4] == k10["Otis"][0][0] and s8[CCS][4] == k10["Carrier"][0][0] + k10["UTC Fire & Security"][0][0] and s8["Sikorsky"][4] == k10["Sikorsky"][0][0]
two = lambda nm: [k10[nm][0][0], k10[nm][0][1]] if nm != CCS else [k10["Carrier"][0][i] + k10["UTC Fire & Security"][0][i] for i in (0, 1)]

# ── vintages ──
VT = {"UT25": ("UT25K", "which generated approximately 42% of our consolidated revenues in 2009", 0.385, "Fourth quarter | 70.89 | 59.31 | .385 | 59.96 | 41.76 | .385"),
      "UT31": ("UT31K", "which generated approximately 43% of our consolidated net sales in 2010", 0.425, "Fourth quarter | 79.70 | 70.23 | .425 | 70.89 | 59.31 | .385"),
      "UT38": ("UT38K", "which generated approximately 42 percent of our consolidated net sales in 2011", 0.48, "Fourth quarter | 80.36 | 66.87 | .480 | 79.70 | 70.23 | .425"),
      "UT47": ("UT47K", "which generated approximately 49 percent of our consolidated sales in 2012", 0.535, "Fourth quarter | 83.64 | 74.44 | .535 | 80.36 | 66.87 | .480")}
CYC = "are directly tied to the economic conditions in the commercial aviation and defense industries, which are cyclical in nature"
BIZ = G["BIZ"]
ONE = {   # each year's one-off items as its own Q4 release states them, against its EPS (the AAPL FY2002 test and its mirror): none near one half
    "2009": ("UT24", "For the year, restructuring and other charges were $0.46 of earnings per share, net of one-time gains.", -0.46, 4.12)}
need("UT31", "Restructuring and other costs | 443 | 830 | 357 | 166 | 288")
ONE["2010"] = ("UT31", "Restructuring and other costs | 443 | 830 | 357 | 166 | 288", round(-443 / 923, 2), 4.74)      # before tax over the year's shares: an upper bound
for y, sid, lab, e in (("2011", "UT37", "Impact on Diluted Earnings Per Share", 5.49), ("2012", "UT46", "Impact on Diluted Earnings Per Share from Continuing Operations", 5.35)):
    v = row(sid, lab, 4)
    ONE[y] = (sid, next(l for l in ROWS[sid] if l.startswith(lab + " |")), v[2], e)
one_off = {}
for y, (sid, q_, amt, e) in sorted(ONE.items()):
    need(sid, q_)
    ratio = round(e / (e - amt), 3)
    assert 0.5 < ratio < 2, (y, ratio)
    one_off[y] = {"source": sid, "eps_effect": amt, "eps": e, "ratio": ratio, "note": f"'{norm(q_).rstrip('.')}'" + (" (millions, before tax)" if y == "2010" else "")
                  + f": EPS over EPS without them {ratio:.2f}, so the year stays at its reported figure"}


def vintage(sid):
    y, k = TEN_K[sid], f"FY{TEN_K[sid] % 100:02d}"
    kid, share, dq, dq_row = VT[sid]
    for t in (BIZ, CYC, share):
        need(kid, t)
    need(sid, dq_row)
    eps, rev, sh, de, ds, srcs = history(ORDER[ORDER.index(sid):])
    s, o, d = SEG[sid], OWN[sid], FIVE[sid][y]
    names = [n for n in s if n != "Total segment"]
    t, doc = s["Total segment"], f"FY{y} 10-K"
    w1 = "revenues" if sid == "UT25" else "net sales"
    cont = "from continuing operations " if sid == "UT47" else ""
    pre = any(x["divided_by"] > 1 for x in de.values())
    seam = {"UT25": "", "UT31": "; net sales from 2006, revenues with other income before", "UT38": "; net sales from 2006, revenues with other income before",
            "UT47": "; from 2008 on for the operations continuing in 2012, 2006 and 2007 as reported before the disposals, revenues with other income before 2006"}[sid]
    rep = f"share repurchase ${o['rep']:,.0f}M in {y}" if o["rep"] else f"no share repurchase in {y}"
    v = {"published": pub(sid), "doc": doc, "sources": srcs + [kid], "company": COMPANY, "exchange": "NYSE", "symbol": "UTX",
         "business_line": old["history_vintages"][-1]["business_line"], "fy_label": k, "fiscal_year_ends": {yy: f"{yy}-12-31" for yy in eps}, "eps_normalized": eps, "revenue_usd_b": rev,
         "diluted_shares_m": sh, "eps_detail": de, "shares_detail": ds, "eps_excluded": {},
         "shares_note": "average diluted shares, millions" + (", on the share basis after the 2-for-1 split of 2005" if pre else ""),
         "normalization": "diluted EPS from continuing operations before the cumulative effect of accounting changes, as reported, each year from the latest filing that reports it"
                          + ("; figures printed before the 2-for-1 split of June 2005 are halved" if pre else ""),
         "one_off_test": {yy: x for yy, x in one_off.items() if int(yy) <= y}, "pe_window_start": f"{y - 9}-01-01",
         "prev_fy_op_margin": mg(t[1][0], t[0][0]), "prev_fy_op_margin_note": f"{k} segment operating profit ${t[1][0]:,.0f}M / segment {'revenues' if sid == 'UT25' else 'sales'} ${t[0][0]:,.0f}M ({doc})",
         "check_pretax_margin": mg(o["pt"], d["rev"]), "check_pretax_note": f"{k} income {cont}before income taxes ${o['pt']:,.0f}M / {w1} ${d['rev']:,.0f}M ({doc})",
         "tax_rate": r4(o["tx"] / o["pt"]), "tax_note": f"{k} income taxes ${o['tx']:,.0f}M / income {cont}before income taxes ${o['pt']:,.0f}M ({doc})",
         "prev_fy_sales_growth": pct(FIVE[sid][y - 1]["rev"], d["rev"]), "dividend_annual": round(dq * 4, 4), "dividend_note": f"${dq:g} a quarter: '{dq_row}' (high, low and dividend, the FY{y} annual report)",
         "fcf_label": k, "fcf_b": round((d["cfo"] - abs(o["capex"])) / 1000, 3), "fcf_note": f"cash flow from operations ${d['cfo']:,.0f}M less capital expenditures ${abs(o['capex']):,.0f}M ({doc})",
         "cash_return_text": rep, "groups": [[n, round(s[n][0][0] / 1000, 3), pct(s[n][0][1], s[n][0][0])] for n in names], "groups_basis": f"{k} segment {'revenues' if sid == 'UT25' else 'sales'} ({doc})",
         "margin_signal_name": "Pre-tax margin change", "kind": "CYCLICAL", "kind_text": "A building systems and aerospace company",
         "why": f"'{BIZ}' The aerospace businesses, '{share}': '{CYC}' (the {doc}'s own word, so CYCLICAL; the kind changes the class label only)",
         "revenue_note": ("revenues" if sid == "UT25" else "net sales") + ", USD bn" + seam}
    if sid in ("UT38", "UT47"):                # CLOUD goes live on 2012-10-30: the reading of the 10-K in force
        for x in (sid, kid):
            assert not re.search(r"(?i)\bcloud", TXT[load(x)]), (x, "mentions cloud")
        v["cloud_reading"] = f"the {doc} does not mention cloud computing"
    return v


VINT = copy.deepcopy(old["history_vintages"])
for sid in ("UT25", "UT31", "UT38"):
    VINT.append(vintage(sid))
v = copy.deepcopy(VINT[-1])            # the FY2011 10-K's vintage with 2011 as the 8-K revises it
e8, rv8 = rec["eps"][4], rec["rev"][4]
v.update(published=pub(R8), doc="8-K of March 15, 2012", sources=[R8] + v["sources"],
         normalization=v["normalization"] + "; 2011 as the 8-K of March 15, 2012 revises it for discontinued operations, 2010 and earlier as reported before",
         revenue_note=v["revenue_note"] + "; 2011 from continuing operations (8-K of March 15, 2012)",
         prev_fy_op_margin=mg(rec["sop"][4], rec["st"][4]), prev_fy_op_margin_note=f"FY11 segment operating profit ${rec['sop'][4]:,.0f}M / segment sales ${rec['st'][4]:,.0f}M (8-K of March 15, 2012)",
         check_pretax_margin=mg(rec["pt"][4], rv8), check_pretax_note=f"FY11 income from continuing operations before income taxes ${rec['pt'][4]:,.0f}M / sales ${rv8:,.0f}M (8-K of March 15, 2012)",
         tax_rate=r4(rec["tx"][4] / rec["pt"][4]), tax_note=f"FY11 income taxes ${rec['tx'][4]:,.0f}M / income from continuing operations before income taxes ${rec['pt'][4]:,.0f}M (8-K of March 15, 2012)",
         groups=[[n, round(s8[n][4] / 1000, 3), pct(two(n)[1], two(n)[0])] for n in five_h],
         groups_basis="FY11 segment sales (8-K of March 15, 2012; growth as the FY2011 10-K's figures give it)")
v["eps_normalized"]["2011"], v["revenue_usd_b"]["2011"] = r4(e8), r4(rv8 / 1000)
v["eps_detail"]["2011"] = {"printed": e8, "source": R8, "divided_by": 1}
VINT.append(v)
VINT.append(vintage("UT47"))
assert [x["published"] for x in VINT] == sorted(x["published"] for x in VINT)

for p in prints:                                # each Q4 release: its year is the 10-K's that follows, and a year before it that it prints on a new basis is restated
    prior = p.pop("_prior", None)
    if not prior:
        continue
    a, y, y0 = p["fy_actual"], str(p["fy"]), str(p["fy"] - 1)
    v = next(v for v in VINT if v["fy_label"] == a["fy_label"])
    for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
        assert a[k] is None or v[k][y] == a[k], (p["quarter"], k, v[k][y], a[k])
    assert v["prev_fy_op_margin"] == a["op_margin"] and v["check_pretax_margin"] == a["pretax_margin"] and v["tax_rate"] == a["tax_rate"] and v["groups"] == a["groups"], p["quarter"]
    assert (v["eps_normalized"][y0], v["revenue_usd_b"][y0]) == prior, (p["quarter"], prior)
    h = [x for x in VINT if x["published"] < p["published"]][-1]
    if (h["eps_normalized"][y0], h["revenue_usd_b"][y0]) != prior:
        a["restates"] = {y0: {"eps": prior[0], "revenue_usd_b": prior[1], "note": f"FY{y0[2:]} ${prior[0]:.2f} on revenues of ${prior[1]:.3f}B as the {p['quarter']} release shows it"}}

# ── guides ──
CO = " from continuing operations, including Goodrich"
GUIDES = [
    dict(fy=2010, sid="UT24", doc="Q4 2009 release", eps=[4.40, 4.65], rev=None, quote="we anticipate that benefits from structural cost actions will allow us to deliver earnings growth of 7 percent to 13 percent with 2010 earnings per share of $4.40 to $4.65.",
         note="no revenue figure for 2010 in the release"),
    dict(fy=2010, sid="UT25", doc="FY2009 10-K", eps=None, rev=None, quote="we are expecting only flat to slight organic revenue growth in 2010 as compared with 2009.", note="organic revenue growth in words: no figure"),
    dict(fy=2010, sid="UT26", doc="Q1 2010 release", eps=[4.50, 4.65], rev=[54, 55], quote="We now expect 2010 EPS in the range of $4.50 to $4.65, up 9 to 13 percent on revenues of $54 billion to $55 billion,"),
    dict(fy=2010, sid="UT28", doc="Q2 2010 release", eps=[4.60, 4.70], rev=[54, 54], quote="we are increasing our 2010 earnings per share guidance to a range of $4.60 to $4.70, up from $4.50 to $4.65.",
         more=["Earnings per share is now expected to grow 12 to 14 percent over 2009 on revenues of $54 billion,"]),
    dict(fy=2010, sid="UT29", doc="Q3 2010 release", eps=[4.70, 4.70], rev=[54, 54], quote="we are raising 2010 earnings per share guidance to $4.70, the high end of our prior range of $4.60 to $4.70, while increasing restructuring, net of one time items, by $100 million,",
         more=["We expect 2010 earnings per share will grow 14 percent over 2009 on revenues of $54 billion, up 2 percent,"]),
    dict(fy=2011, sid="UT30", doc="Q4 2010 release", eps=[5.05, 5.35], rev=[56, 57], quote="will allow us to deliver earnings growth of 7 percent to 13 percent with 2011 earnings per share of $5.05 to $5.35, even as we increase investment in transformational technologies.",
         more=["End markets are recovering consistent with our expectations, supporting our 2011 sales outlook of $56 billion to $57 billion,"]),
    dict(fy=2011, sid="UT31", doc="FY2010 10-K", eps=None, rev=None, quote="we are expecting organic sales growth in 2011 to range from 3% to 5%.", note="organic sales growth: the release's sales outlook in dollars stands"),
    dict(fy=2011, sid="UT32", doc="Q1 2011 release", eps=[5.25, 5.40], rev=[57, 57], quote="we are raising the full year earnings per share expectation to $5.25 to $5.40, from $5.20 to $5.35 previously.",
         more=["we now expect 2011 sales of $57 billion, at the high end of our prior range of $56 billion to $57 billion."]),
    dict(fy=2011, sid="UT34", doc="Q2 2011 release", eps=[5.35, 5.45], rev=[58, 58], quote="we are raising the full year earnings per share expectation to a range of $5.35 to $5.45, up from $5.25 to $5.40 previously.",
         more=["We now anticipate 2011 EPS growth of 13 to 15 percent, on sales of $58 billion, up nearly 7 percent over 2010 and above prior expectation of $57 billion,"]),
    dict(fy=2011, sid="UT35", doc="8-K of September 22, 2011", eps=[5.35, 5.45], rev=[58, 58], quote="United Technologies today also reaffirmed its expectations for 2011 revenues of approximately $58 billion, earnings per share in the range of $5.35 to $5.45,",
         note="the agreed purchase of Goodrich is outside the year's figures"),
    dict(fy=2011, sid="UT36", doc="Q3 2011 release", eps=[5.47, 5.47], rev=[58, 58], quote="we are raising the full year earnings per share expectation to $5.47, up from $5.35 to $5.45 previously, and up 15 percent over 2010.",
         more=["We continue to expect sales of $58 billion, up nearly 7 percent over 2010,"]),
    dict(fy=2012, sid="UT37", doc="Q4 2011 release", eps=[5.80, 6.00], rev=[59, 60], ex=", the base business without the pending Goodrich purchase",
         quote="We remain confident in our ability to deliver 2012 earnings per share of $5.80 to $6.00, up 6 to 9 percent, for our base business excluding the pending Goodrich transaction,",
         more=["We continue to expect sales of between $59 billion and $60 billion"], note="the pending purchase of Goodrich is outside both figures"),
    dict(fy=2012, sid="UT38", doc="FY2011 10-K", eps=None, rev=None, quote="We expect organic sales growth in 2012 to be 2% to 4%", note="organic sales growth: the release's sales outlook in dollars stands"),
    dict(fy=2012, sid="UT39", doc="8-K of March 15, 2012", eps=[5.30, 5.50], rev=[61, 62], ex=CO, quote="Including Goodrich, we expect United Technologies’ EPS from continuing operations in 2012 of $5.30 to $5.50, up 0 to 4 percent.",
         more=["On the same basis, the company expects 2012 sales of $61 to $62 billion, up 9 to 11 percent"], note="continuing operations, with Goodrich from its closing"),
    dict(fy=2012, sid="UT40", doc="Q1 2012 release", eps=[5.30, 5.50], rev=[61, 62], ex=CO, quote="will allow us to deliver earnings per share in 2012 of $5.30 to $5.50, up 0 to 4 percent, on sales of $61 to $62 billion, including Goodrich,"),
    dict(fy=2012, sid="UT42", doc="Q2 2012 release", eps=[5.25, 5.35], rev=[58, 59], ex=CO, quote="We expect earnings per share of $5.25 to $5.35, versus our prior expectation of $5.30 to $5.50.",
         more=["we now expect 2012 sales of $58 billion to $59 billion,"]),
    dict(fy=2012, sid="UT44", doc="Q3 2012 release", eps=[5.25, 5.35], rev=[58, 58], ex=CO, quote="We expect earnings per share of $5.25 to $5.35 for 2012.", more=["we now expect 2012 sales of $58 billion,"]),
    dict(fy=2013, sid="UT46", doc="Q4 2012 release", eps=[5.85, 6.15], rev=[64, 65], quote="we remain confident in our ability to deliver 2013 earnings per share of $5.85 to $6.15,", more=["We continue to expect sales between $64 and $65 billion"]),
    dict(fy=2013, sid="UT48", doc="Q1 2013 release", eps=[5.85, 6.15], rev=[64, 65], quote="we continue to expect 2013 earnings per share of $5.85 to $6.15 on sales of $64 to $65 billion."),
    dict(fy=2013, sid="UT49", doc="Q2 2013 release", eps=[6.00, 6.15], rev=[64, 64], quote="We now expect earnings per share of $6.00 to $6.15, growth of 12 to 15 percent, up from $5.85 to $6.15 previously.",
         more=["we now anticipate 2013 sales of $64 billion, which is at the lower end of our prior range of $64 billion to $65 billion."]),
    dict(fy=2013, sid="UT50", doc="Q3 2013 release", eps=[6.10, 6.15], rev=[63, 63], quote="We now expect 2013 earnings per share of $6.10 to $6.15, growth of 14 to 15 percent, up from $6.00 to $6.15 previously,",
         more=["we now expect full year sales of approximately $63 billion, from our previous estimate of $64 billion,"]),
]
guides = copy.deepcopy(old["guides"])
for x in GUIDES:
    for t in [x["quote"]] + x.get("more", []):
        need(x["sid"], t)
    guides.append({"fy": x["fy"], "published": pub(x["sid"]), "source": x["sid"], "doc": x["doc"], "quote": x["quote"], "more_quotes": x.get("more", []), "eps_guide": x["eps"],
                   "eps_guide_note": (("diluted EPS range" if x["eps"][0] != x["eps"][1] else "diluted EPS, a point") + x.get("ex", "")) if x["eps"] else None,
                   "rev_guide_usd_b": x["rev"], "note": x.get("note")})
half_up = lambda x: int(abs(x) + 0.5) * (1 if x >= 0 else -1)
e = lambda y, *v: [half_up(pct(y, x)) for x in v]          # the growth the filings attach to each range, on the last full year's EPS
assert e(4.12, 4.40, 4.65) == [7, 13] and e(4.12, 4.50, 4.65) == [9, 13] and e(4.12, 4.60, 4.70) == [12, 14] and e(4.74, 5.05, 5.35) == [7, 13] and e(4.74, 5.25, 5.40) == [11, 14]
assert e(4.74, 5.35, 5.45) == [13, 15] and e(5.49, 5.80, 6.00) == [6, 9] and e(e8, 5.30, 5.50) == [0, 4] and e(5.35, 6.00, 6.15) == [12, 15] and e(5.35, 6.10, 6.15) == [14, 15]
assert e(rv8, 61000, 62000) == [9, 11]

# ── dividends: each rate from the first filing found that states it in numbers ──
DIV = copy.deepcopy(old["dividends"])
for sid, r, t in (("UT27", 0.425, "We paid dividends of $0.425 per share in the first quarter of 2010"),
                  ("UT33", 0.48, "On April 13, 2011, the Board of Directors declared a dividend of $0.48 per share payable June 10, 2011."),
                  ("UT43", 0.535, "a dividend of $0.535 per share payable September 10, 2012"),
                  ("UT50", 0.59, "UTC’s Board of Directors declared an increase in its fourth quarter dividend to 59 cents per common share.")):
    DIV.append({"published": pub(sid), "source": sid, "quarterly": r, "note": f"${r:g} a quarter: '{need(sid, t).rstrip('.')}'"})

# ── prices: the quarterly highs and lows the FY2009-FY2012 annual reports print against Yahoo's series, as traded ──
cl, outside, hl, off_ = 0, [], 0, []
for sid, y1 in TK.items():
    a = max(i for i, l in enumerate(ROWS[sid]) if re.search(r"(?i)comparative stock data", l))
    qs = [l for l in ROWS[sid][a:a + 25] if re.match(r"\s*(?:First|Second|Third|Fourth) quarter", l, re.I)][:4]
    assert len(qs) == 4, (sid, qs)
    for i, l in enumerate(qs):
        need(sid, l)
        v = [float(x) for x in re.findall(r"\d*\.\d+", l)]
        assert len(v) == 6
        for y, hi, lo in ((y1, v[0], v[1]), (y1 - 1, v[3], v[4])):
            ds_ = [d for d in DAYS if f"{y}-{G['Q_'][i][0]}" <= d <= f"{y}-{G['Q_'][i][1]}"]
            for d_ in ds_:
                cl += 1
                if not lo * 0.998 <= PX[d_][2] * LATER <= hi * 1.002:
                    outside.append((sid, d_, round(PX[d_][2] * LATER, 2), lo, hi))
            for x, z in ((hi, max(PX[d][0] for d in ds_) * LATER), (lo, min(PX[d][1] for d in ds_) * LATER)):
                hl += 1
                if abs(x / z - 1) > 0.012:
                    off_.append((sid, y, i + 1, x, round(z, 2)))
print("2008-2012 price checks:", hl, "quarterly highs and lows, off by more than 1.2%:", off_, "|", cl, "closes, outside the printed range:", outside)
assert not outside

facts = {**old, "_doc": old["_doc"].replace("gen_rtx.py", "gen_rtx_2010.py (2008-2009: gen_rtx.py)"), "sources": json.loads(json.dumps(SOURCES)), "history_vintages": VINT, "prints": prints, "guides": guides, "dividends": DIV}
for k in old:                                    # every earlier fact unchanged, in place
    if isinstance(old[k], list):
        assert json.loads(json.dumps(facts[k]))[:len(old[k])] == old[k], k
    elif k == "sources":
        assert all(facts[k][s] == x for s, x in old[k].items())
    elif k != "_doc":
        assert facts[k] == old[k], k
if "--check" in ARGS:
    same = json.load(open(OUT, encoding="utf-8")) == json.loads(json.dumps(facts))
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(DIR, "checklist.json"), "w", encoding="utf-8") as fh:
    json.dump(G["CHECK"], fh, ensure_ascii=False, indent=1)
print(f"{len(facts['sources'])} sources, {len(VINT)} vintages, {len(prints)} prints, {len(guides)} guides, {sum(map(len, G['CHECK'].values()))} strings on the checklist")
