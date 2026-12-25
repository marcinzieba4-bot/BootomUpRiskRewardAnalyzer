#!/usr/bin/env python3
"""
Generate retro/facts/AMAT.json (Applied Materials, Inc., Nasdaq: AMAT, CIK 6951) from the company's SEC filings (retro/README.md, "AMAT").

    python3 retro/tools/edgar.py index 6951 DIR
    python3 retro/tools/edgar.py fetch 6951 DIR --from 1998-12-01 --to 2009-12-31 --forms 10-K 10-K405
    python3 retro/tools/edgar.py fetch 6951 DIR --from 2003-11-01 --to 2009-12-31 --forms 8-K 10-Q
    python3 -I retro/generators/amat/gen_amat.py DIR        # -> retro/facts/AMAT.json, DIR/checklist.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist.json

No filing accepted after 2009-12-31 is read. Every figure is read by its row label from its own filing (nums()), in $ thousands as printed, and every
quotation is asserted word for word. The generator asserts: sales less costs equal the printed lines; each year-ago column equals that quarter's own
release (the exceptions are named where they occur); the quarters add to the year; segments add to net sales; each Q4 release agrees with the 10-K
after it; the 'ongoing' figures of fiscal 2002-2004 leave out the listed special items only; and the closing-price ranges of the reports agree with Yahoo's.

Dates. A filing counts from its EDGAR acceptance (UTC, converted to ET): before the 16:00 close, that day; after it, the next trading day. EDGAR
gives no time before May 2002.

Prices and splits. Yahoo's series is adjusted for every split it books; two fall in the P/E window (2-for-1, trading from 2000-03-16 and from
2002-04-17). Every per-share figure and share count in the sheet comes from a filing after the second one, on the basis of today's vintages, so none needs a factor.

Extending: append the later filings to SRC, the prints, GUIDES, NOTES and the vintages (ORDER), and keep every earlier entry as it is. A sentence in a
vintage or a print may speak only of filings public on its own date.
"""
import datetime as dt
import glob
import json
import math
import os
import re
import sys
from fractions import Fraction
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402

OUT = os.path.join(ROOT, "retro", "facts", "AMAT.json")
DIR = sys.argv[1]
ET = ZoneInfo("America/New_York")
ACC = {r[3]: r for r in json.load(open(os.path.join(DIR, "allrows.json")))}
norm = lambda s: re.sub(r"\s+", " ", s.replace("\xad", "")).strip()

# ── sources: accession, folder and document pattern, title, what it supports ──
TK, TQ, REL, K8, AR = ("tenk", "10-K*__*"), ("tenq", "10-Q__*"), ("eightk", "EX-99.1__*"), ("eightk", "8-K__*"), ("tenk", "EX-13__*")
SRC = {
    "AT1": ("0000891618-99-000140", AR, "FY1998 Form 10-K405, annual report exhibit", "rule T: FY1998 inventories"),
    "AT2": ("0000950149-00-000110", AR, "FY1999 Form 10-K405, annual report exhibit", "rule T: FY1998 operating income, FY1999 inventories"),
    "AT3": ("0000006951-01-500003", TK, "FY2000 Form 10-K405", "rule T: FY1999 operating income, FY2000 inventories; the split of March 2000"),
    "AT4": ("0000006951-02-000002", TK, "FY2001 Form 10-K", "rule T: FY1998 sales, margins and expenses, FY2000 operating income, FY2001 inventories"),
    "AT5": ("0000006951-03-000003", TK, "FY2002 Form 10-K", "FY1998 EPS and diluted shares; rule T: FY1999 sales, margins and expenses, FY2001 operating income, FY2002 inventories; the split of April 2002"),
    "AT6": ("0000891618-03-005858", REL, "Q4 and full-year FY2003 results (8-K)", "FY2002 EPS without special items"),
    "AT7": ("0000891618-04-000093", TK, "FY2003 Form 10-K", "FY1999 EPS and diluted shares; rule T: FY2000 sales, margins and expenses, FY2002 operating income, FY2003 inventories"),
    "AT8": ("0000950134-04-017778", REL, "Q4 and full-year FY2004 results (8-K)", "FY2003 and FY2004 EPS without special items"),
    "AT9": ("0000950134-04-019339", TK, "FY2004 Form 10-K", "FY2000 EPS and diluted shares; rule T: FY2001 sales, margins and expenses, FY2003 operating income, FY2004 inventories"),
    "AT10": ("0000950134-05-023162", TK, "FY2005 Form 10-K", "FY2001 EPS and diluted shares; rule T: FY2002 sales, margins and expenses, FY2004 operating income, FY2005 inventories"),
    "AT11": ("0000891618-06-000507", TK, "FY2006 Form 10-K", "FY2002 sales; rule T: FY2003 sales, margins and expenses, FY2005 operating income, FY2006 inventories"),
    "AT12": ("0000950134-06-016234", REL, "Q3 FY06 results (8-K)", "Q3 FY06 sales, margins, costs and inventories"),
    "AT13": ("0000950134-06-021709", REL, "Q4 and full-year FY06 results (8-K)", "Q4 FY06 sales, margins, costs and inventories"),
    "AT14": ("0000891618-07-000079", REL, "Q1 FY07 results (8-K)", "Q1 FY07 sales, margins, costs and inventories"),
    "AT15": ("0000950134-07-011636", REL, "Q2 FY07 results (8-K)", "Q2 FY07 sales, margins, costs and inventories"),
    "AT16": ("0000891618-07-000496", REL, "Q3 FY07 results (8-K)", "the Q3 FY07 print"),
    "AT17": ("0000891618-07-000644", REL, "Q4 and full-year FY07 results (8-K)", "the Q4 FY07 print"),
    "AT18": ("0000891618-07-000682", TK, "FY2007 Form 10-K", "the FY2007 history vintage; rule T: FY2004-FY2007; the business, industry and dividend sentences"),
    "AT19": ("0001193125-08-016432", K8, "Form 8-K of January 31, 2008", "the purchase of Baccini completed"),
    "AT20": ("0000950134-08-002321", REL, "Q1 FY08 results (8-K)", "the Q1 FY08 print"),
    "AT21": ("0001193125-08-045798", K8, "Form 8-K of March 4, 2008", "sales agreements for solar factories"),
    "AT22": ("0000891618-08-000263", REL, "Q2 FY08 results (8-K)", "the Q2 FY08 print"),
    "AT23": ("0000891618-08-000402", REL, "Q3 FY08 results (8-K)", "the Q3 FY08 print"),
    "AT24": ("0000950134-08-020330", REL, "Q4 and full-year FY08 results (8-K)", "the Q4 FY08 print and the FY2008 figures"),
    "AT25": ("0000950134-08-022104", TK, "FY2008 Form 10-K", "the FY2008 history vintage; the business, industry and dividend sentences; fiscal 2009 in words"),
    "AT26": ("0000950134-09-001590", REL, "Form 8-K of February 2, 2009", "preliminary Q1 FY09 net sales and loss per share"),
    "AT27": ("0000950134-09-002324", REL, "Q1 FY09 results (8-K)", "the Q1 FY09 print"),
    "AT28": ("0000950134-09-004336", TQ, "Q1 FY09 Form 10-Q", "fiscal 2009 in words"),
    "AT29": ("0000950134-09-010429", REL, "Q2 FY09 results (8-K)", "the Q2 FY09 print"),
    "AT30": ("0000950123-09-011037", TQ, "Q2 FY09 Form 10-Q", "fiscal 2009 in words"),
    "AT31": ("0000950123-09-033518", REL, "Q3 FY09 results (8-K)", "the Q3 FY09 print"),
    "AT32": ("0000950123-09-040145", TQ, "Q3 FY09 Form 10-Q", "Q4 FY09 and fiscal 2009 in words"),
    "AT33": ("0000950123-09-061827", REL, "Q4 and full-year FY09 results (8-K)", "the Q4 FY09 print and the FY2009 figures; fiscal 2010 net sales in words"),
    "AT34": ("0000950123-09-061827", ("eightk", "EX-99.2__*"), "Q4 FY09 conference call transcript, exhibit 99.2 of the results 8-K", "the Q1 FY10 net sales outlook"),
    "AT35": ("0001193125-09-236297", K8, "Form 8-K of November 17, 2009", "the agreement to acquire Semitool"),
    "AT36": ("0000950123-09-070205", TK, "FY2009 Form 10-K", "the FY2009 history vintage; the business, industry and dividend sentences; fiscal 2010 in words"),
    "AT37": ("0001193125-09-256796", K8, "Form 8-K of December 21, 2009", "the merger with Semitool completed"),
}
assert all(ACC[v[0]][1] < "2010-01-01" for v in SRC.values()), "a filing accepted after 2009-12-31"
FILE, TXT, CHECK = {}, {}, {}


def load(sid):
    if sid not in TXT:
        acc, (folder, pat) = SRC[sid][:2]
        fs = glob.glob(os.path.join(DIR, folder, acc, pat))
        plain = [f for f in fs if not f.endswith((".rows.txt", ".htm", ".gif", ".pdf"))]
        # HTML converted by html2rows.py, or a plain-text document (the FY1999 exhibit is HTML without the suffix: its rows are read)
        rows = [f for f in fs if f.endswith(".rows.txt")]
        fs = plain if plain and sid not in ("AT2",) else rows
        assert len(fs) == 1, (sid, fs)
        FILE[sid], TXT[sid] = fs[0], norm(open(fs[0], encoding="utf-8", errors="replace").read())
    return TXT[sid]


def check(sid, s):
    c = CHECK.setdefault(FILE[sid], [])
    if s not in c:
        c.append(s)
    return s


def need(sid, s):
    """The string must be in the document, word for word; it goes on the checklist."""
    assert norm(s) in load(sid), (sid, "not in the filing", s)
    return check(sid, s)


NUM = r"(?:\(\s?\$?[\d,]*\.?\d+\s?\)|-?\$?\s?0\. \d\d|-?\$?\s?-?[\d,]*\.?\d+%?|—|–|--)"


def num(c):
    c = c.replace("$", "").replace("%", "").replace(",", "").replace(" ", "")
    if c in ("—", "–", "--"):
        return 0.0
    m = re.fullmatch(r"\(([\d.]+)\)", c)
    return -float(m[1]) if m else float(c)


ROWS = {}


def nums(sid, label, n, after=None, nth=0):
    """The first n numbers that follow the label directly (dots, bars and dollar signs between), at its nth place after the text 'after'."""
    t = load(sid)
    a = 0
    if after:
        m = re.search(after, t)
        assert m, (sid, "no anchor", after)
        a = m.end()
    pat = re.compile(rf"(?<![\w-])(?:{label})(?P<v>(?:[\s.|$]*{NUM}(?=[.,]?(?:[\s|]|$))){{{n}}})")
    ms = list(pat.finditer(t, a))
    assert len(ms) > nth, (sid, "no row", label, n, after)
    ROWS[(sid, label)] = check(sid, ms[nth][0].strip(" .|$"))
    return [num(x) for x in re.findall(NUM, ms[nth]["v"])]


def pick(sid, label, n, test):
    """The first row of that label with n figures that passes the test (a page of a report repeats its labels): (figures, the row)."""
    for m in re.finditer(rf"(?<![\w-])(?:{label})(?P<v>(?:[\s.|$]*{NUM}(?=[.,]?(?:[\s|]|$))){{{n}}})", load(sid)):
        v = [int(num(x)) for x in re.findall(NUM, m["v"])]
        if test(v):
            return v, check(sid, m[0].strip(" .|$"))
    raise AssertionError((sid, "no row passes", label, n))


def k(sid, label, n, after=None, nth=0):
    return [int(x) for x in nums(sid, label, n, after, nth)]


# ── prices: the vendor's closes, on the share basis since the split of April 2002 ──
CH = retro_tool.chart("AMAT")
_q, _off = CH["indicators"]["quote"][0], CH["meta"]["gmtoffset"]
CLOSE = {dt.datetime.fromtimestamp(t + _off, dt.timezone.utc).date().isoformat(): c for t, c in zip(CH["timestamp"], _q["close"]) if c is not None}
DAYS = sorted(CLOSE)
BOOKED = sorted(dt.datetime.fromtimestamp(v["date"] + _off, dt.timezone.utc).date().isoformat() for v in CH["events"]["splits"].values())
assert [d for d in BOOKED if "1998-01-01" < d < "2010-01-01"] == ["2000-03-16", "2002-04-17"], BOOKED
BASIS = retro_tool.split_factor(CH, "2009-12-31")          # splits booked after this range, if any, undone
CLOSE = {d: c * BASIS for d, c in CLOSE.items()}

SOURCES = {}
for sid, (acc, doc, title, supports) in SRC.items():
    r = ACC[acc]
    if re.search(r"T0[45]:00:00", r[1]):
        day, how = r[0], "EDGAR filing date (no acceptance time before May 2002)"
    else:
        t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
        day, how = t.date().isoformat(), f"accepted {t:%Y-%m-%d %H:%M} ET"
        if t.hour >= 16:
            day = min(d for d in DAYS if d > day)
            how += ", after the close: counted from the next trading day"
        else:
            how += ", before the open" if (t.hour, t.minute) < (9, 30) else ", before the close"
            assert day in CLOSE, (sid, day, "not a trading day")
    base = f"https://www.sec.gov/Archives/edgar/data/6951/{acc.replace('-', '')}/"
    SOURCES[sid] = {"published": day, "filed": how, "title": f"Applied Materials, Inc., {title} (accession {acc})",
                    "url": base + (r[4] or f"{acc}.txt"), "supports": supports}
PUB = {s: v["published"] for s, v in SOURCES.items()}
pct = lambda a, b: (b / a - 1) * 100
r1 = lambda x: round(x + 0.0, 1)
usd = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"
mil = lambda v: f"${v / 1000:,.1f}M" if v >= 0 else f"$({-v / 1000:,.1f})M"

# ── rule T: the ten fiscal years FY1998-FY2007, each change from the latest 10-K public on 2008-01-04 that reports both years ──
# sales, gross margin and expenses: the five-year tables; operating income: the three-year statements; inventories: each year's own balance sheet
FIVE = {1998: ("AT4", 0), 1999: ("AT5", 0), 2000: ("AT7", 0), 2001: ("AT9", 0), 2002: ("AT10", 0), 2003: ("AT11", 0), 2004: ("AT18", 0), 2005: ("AT18", 1), 2006: ("AT18", 2), 2007: ("AT18", 3)}
THREE = {1998: ("AT2", 0), 1999: ("AT3", 0), 2000: ("AT4", 0), 2001: ("AT5", 0), 2002: ("AT7", 0), 2003: ("AT9", 0), 2004: ("AT10", 0), 2005: ("AT11", 0), 2006: ("AT18", 0), 2007: ("AT18", 1)}
OWN = {1998: "AT1", 1999: "AT2", 2000: "AT3", 2001: "AT4", 2002: "AT5", 2003: "AT7", 2004: "AT9", 2005: "AT10", 2006: "AT11", 2007: "AT18"}
NS, GM, RD = "Net sales", "Gross margin", "Research, development and engineering"
SGA5 = "Marketing, selling, general and administrative"
OI = r"Income(?: ?/ ?\(loss\)| \(loss\))? from operations"
RAW = {x: {} for x in ("revenue", "gross_margin", "opex_gap", "inventory_gap", "op_margin")}
for y in range(1998, 2008):
    s, j = FIVE[y]
    rv, gm, rd, sg = (k(s, lab, 5)[j:j + 2] for lab in (NS, GM, RD, SGA5))
    rows = {lab: ROWS[(s, lab)] for lab in (NS, GM, RD, SGA5)}
    RAW["revenue"][str(y)] = {"source": s, "revenue_k": rv, "rows": [rows[NS]]}
    RAW["gross_margin"][str(y)] = {"source": s, "gross_profit_k": gm, "revenue_k": rv, "rows": [rows[NS], rows[GM]]}
    RAW["opex_gap"][str(y)] = {"source": s, "rd_k": rd, "sga_k": sg, "revenue_k": rv, "rows": [rows[NS], rows[RD], rows[SGA5]]}
    s, j = THREE[y]
    oi, oi_row = pick(s, OI, 3, lambda v: True)
    top = {"AT2": 4859136}.get(s) or k(s, NS, 5)[4]           # the statement's sales row: the three years to the report's own, in thousands
    rv3, rv_row = pick(s, NS, 3, lambda v: v[2] == top)
    oi, rv3 = oi[j:j + 2], rv3[j:j + 2]
    assert rv3 == rv or y == 1998, (y, rv3, rv)               # FY1998's report precedes the pooling of Etec Systems in March 2000
    RAW["op_margin"][str(y)] = {"source": s, "op_income_k": oi, "revenue_k": rv3, "rows": [rv_row, oi_row]}
    s = OWN[y]
    inv, inv_row = pick(s, "Inventories", 2, lambda v: min(v) > 4e5)
    top = {"AT1": 4041687, "AT2": 4859136}.get(s) or k(s, NS, 5)[4]
    rvo, rvo_row = pick(s, NS, 3, lambda v: v[2] == top)
    RAW["inventory_gap"][str(y)] = {"source": s, "inventory_k": inv, "revenue_k": rvo[1:], "rows": [rvo_row, inv_row]}
    if y > 1998:
        a, b = RAW["inventory_gap"][str(y)]["inventory_k"][0], RAW["inventory_gap"][str(y - 1)]["inventory_k"][1]
        assert a == b or y == 2000, (y, a, b)                 # FY2000's report restates FY1999 for the pooling of Etec Systems


def rt_value(kind, r):
    if kind == "revenue":
        return round(pct(*r["revenue_k"]) + 0.0, 2)
    a0, a1 = r["revenue_k"]
    if kind in ("gross_margin", "op_margin"):
        x0, x1 = r["gross_profit_k" if kind == "gross_margin" else "op_income_k"]
        return round((x1 / a1 - x0 / a0) * 10000 + 0.0, 1)
    if kind == "opex_gap":
        return round(pct(r["rd_k"][0] + r["sga_k"][0], r["rd_k"][1] + r["sga_k"][1]) - pct(a0, a1) + 0.0, 2)
    return round(pct(*r["inventory_k"]) - pct(a0, a1) + 0.0, 2)


RT = {}
for kind, (unit, lower) in {"revenue": (1, False), "gross_margin": (10, False), "opex_gap": (1, True), "inventory_gap": (1, True), "op_margin": (10, False)}.items():
    vals = {y: rt_value(kind, r) for y, r in RAW[kind].items()}
    v = sorted(vals.values())
    med = (v[4] + v[5]) / 2
    worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
    f = lambda x: math.floor(x / unit + 0.5) * unit
    RT[kind] = {"unit": unit, "lower_is_better": lower, "values": vals, "raw": RAW[kind],
                "thresholds": {"BEAR": f(2 * worst - med), "BASE": f(worst), "BULL": f(med), "XBULL": f(best)}}

# ── the quarters, each from its own release: sales, gross margin, operating income, R&D, selling and administrative costs, inventories, EPS ──
NEXT = {1: "Q2 FY{} print (the quarter ends in late April)", 2: "Q3 FY{} print (the quarter ends in late July)",
        3: "Q4 FY{} print (the quarter ends in late October)", 4: "Q1 FY{} print (the quarter ends in late January)"}
REL_OF = {"Q3 FY06": "AT12", "Q4 FY06": "AT13", "Q1 FY07": "AT14", "Q2 FY07": "AT15", "Q3 FY07": "AT16", "Q4 FY07": "AT17", "Q1 FY08": "AT20", "Q2 FY08": "AT22",
          "Q3 FY08": "AT23", "Q4 FY08": "AT24", "Q1 FY09": "AT27", "Q2 FY09": "AT29", "Q3 FY09": "AT31", "Q4 FY09": "AT33"}
ST, BS = r"CONSOLIDATED CONDENSED STATEMENTS OF OPERATIONS", r"CONSOLIDATED CONDENSED BALANCE SHEETS"
NI, PT, TX = r"Net income(?: \(loss\))?", r"Income(?: \(loss\))? before income taxes", r"Provision(?: \(benefit\)|/\(benefit from\))? for income taxes|Provision for/\(benefit from\) income taxes"
Q = {}
for q, s in REL_OF.items():
    n, y = int(q[1]), 2000 + int(q[-2:])
    first = y >= 2008                       # the releases of fiscal 2006 and 2007 print the year-ago quarter first
    c, p = (0, 1) if first else (1, 0)
    g = lambda lab, f=k, nth=0: f(s, lab, 2, after=ST, nth=nth)
    d = dict(source=s, label=q)
    for name, lab in (("sales", NS), ("cost", "Cost of products sold"), ("gp", GM), ("rd", RD), ("ms", "Marketing and selling"), ("ga", "General and administrative"),
                      ("rs", "Restructuring and asset impairments"), ("oi", OI), ("pt", PT), ("tax", TX), ("ni", NI)):
        v = g(lab)
        d[name], d[name + "0"] = v[c], v[p]
    e = g("Diluted", nums)
    sh = g("Diluted", k, 1)
    d.update(eps=e[c], eps0=e[p], shares=sh[c], shares0=sh[p])
    d.update(sga=d["ms"] + d["ga"], sga0=d["ms0"] + d["ga0"])
    b = lambda lab: k(s, lab, 2, after=BS)[c]
    d.update(inv=b("Inventories"), cash=b("Cash and cash equivalents"), sti=b("Short-term investments"), lti=b("Long-term investments"), ltd=b("Long-term debt"), cpd=b("Current portion of long-term debt"))
    gain = 21837 if q == "Q4 FY09" else 0   # that release moves the year-ago gain on a facility into operating income
    assert d["sales"] - d["cost"] == d["gp"] and d["sales0"] - d["cost0"] == d["gp0"], (q, "gross margin")
    assert d["gp"] - d["rd"] - d["sga"] - d["rs"] == d["oi"] and d["gp0"] - d["rd0"] - d["sga0"] - d["rs0"] + gain == d["oi0"], (q, "operating income")
    assert d["pt"] - d["tax"] == d["ni"] and abs(d["ni"] / d["shares"] - d["eps"]) < 0.0051, (q, "net income")
    Q[q] = d
for q, d in Q.items():                       # each year-ago column equals that quarter's own release
    o = Q.get(f"Q{q[1]} FY{int(q[-2:]) - 1:02d}")
    if o:
        diff = [x for x in ("sales", "gp", "rd", "sga", "rs", "oi", "pt", "tax", "ni", "eps", "shares") if d[x + "0"] != o[x]]
        assert diff == (["oi"] if q == "Q4 FY09" else []), (q, diff)
assert Q["Q4 FY09"]["oi0"] - Q["Q4 FY08"]["oi"] == 21837 and need("AT33", "Gain on sale of facility | — | 21,837 | — | 21,837")

PR = []


def add_print(q, orders, backlog, quote):
    """One release. orders and backlog: (now, the quarter before) with the sentences that say so."""
    s, n, y = REL_OF[q], int(q[1]), 2000 + int(q[-2:])
    me, old, prev = Q[q], Q[f"Q{n} FY{(y - 1) % 100:02d}"], Q[f"Q{(n - 2) % 4 + 1} FY{(y - (n == 1)) % 100:02d}"]
    for x in orders[2:] + backlog[2:]:
        need(s, x)
    raw = dict(sales_k=me["sales"], sales_prior_k=me["sales0"], sales_prev_q_k=prev["sales"], gross_profit_k=me["gp"], gross_profit_prior_k=me["gp0"],
               op_income_k=me["oi"], op_income_prior_k=me["oi0"], rd_k=me["rd"], rd_prior_k=me["rd0"], sga_k=me["sga"], sga_prior_k=me["sga0"],
               inventory_k=me["inv"], inventory_prior_k=old["inv"])
    m = lambda a, b: a / b * 100
    ox, ox0 = me["rd"] + me["sga"], me["rd0"] + me["sga0"]
    gm, gm0, om, om0 = m(me["gp"], me["sales"]), m(me["gp0"], me["sales0"]), m(me["oi"], me["sales"]), m(me["oi0"], me["sales0"])
    t = dt.datetime.fromisoformat(ACC[SRC[s][0]][1].replace("Z", "+00:00")).astimezone(ET)
    assert t.hour >= 16, (s, "not after the close")
    # the release's own dateline: the day of the filing, but for that of FY2009, filed a day later with the transcript of its call
    m_ = re.search(r"SANTA CLARA, Calif\., (\w+?)\.? (\d+), (20\d\d) —", load(s))
    told = dt.datetime.strptime(f"{m_[1][:3]} {m_[2]} {m_[3]}", "%b %d %Y").date()
    check(s, m_[0])
    assert (t.date() - told).days == (1 if q == "Q4 FY09" else 0), (s, told, t)
    rs = me["rs"]
    charge = f"after {mil(rs)} of restructuring and asset impairment charges" if rs > 0 else f"after a {mil(-rs)} restructuring credit" if rs < 0 else "with no restructuring charge"
    PR.append({
        "quarter": q, "fy": y, "q": n, "published": PUB[s], "source": s, "release": f"{told:%b} {told.day}",
        "release_time": (f"after the close on {t:%b} {t.day}: 8-K accepted {t:%Y-%m-%d %H:%M} ET; public before the open of the next trading day" if told == t.date() else
                         f"announced on {told:%b} {told.day}; the 8-K with the release and the call transcript accepted {t:%Y-%m-%d %H:%M} ET, after the close: public before the open of the next trading day"),
        "period_end": END[q], "raw": raw, "extra_sources": [x for x in dict.fromkeys((old["source"], prev["source"])) if x != s],
        "sales_b": round(me["sales"] / 1e6, 4), "sales_pct": r1(pct(me["sales0"], me["sales"])), "seq_pct": r1(pct(prev["sales"], me["sales"])),
        "gross_margin": round(gm + 0.0, 2), "gross_margin_bp": r1((gm - gm0) * 100), "op_margin": round(om + 0.0, 2), "op_margin_bp": r1((om - om0) * 100),
        "opex_pct": r1(pct(ox0, ox)), "opex_gap_pp": r1(pct(ox0, ox) - pct(me["sales0"], me["sales"])),
        "inventory_b": round(me["inv"] / 1e6, 4), "inventory_pct": r1(pct(old["inv"], me["inv"])), "inventory_gap_pp": r1(pct(old["inv"], me["inv"]) - pct(me["sales0"], me["sales"])),
        "inventory_note": f"inventories {mil(me['inv'])} against {mil(old['inv'])} a year earlier",
        "eps_q": me["eps"], "eps_q_prior": me["eps0"], "eps_note": f"diluted EPS {usd(me['eps'])} under U.S. GAAP against {usd(me['eps0'])} a year earlier (the company's non-GAAP figure also leaves out stock compensation and amortization, so it is not used)",
        "margin_note": f"margins as reported, operating margin {charge}" + (f"; the year-ago one takes in a $21.8M gain on the sale of a facility, as this release presents it" if q == "Q4 FY09" else ""),
        "sales_note": f"{mil(me['sales'])} against {mil(me['sales0'])} a year earlier and {mil(prev['sales'])} the quarter before",
        "diluted_shares_m": round(me["shares"] / 1000, 3),
        "cash_text": f"cash and investments of {mil(me['cash'] + me['sti'] + me['lti'])} ({mil(me['lti'])} of it long-term)", "debt_note": f"debt {mil(me['ltd'] + me['cpd'])}",
        "activity_note": f"new orders ${orders[0]} against ${orders[1]} the quarter before; backlog ${backlog[0]} against ${backlog[1]}",
        "next_print": NEXT[n].format(f"{(y + (n == 4)) % 100:02d}"), "outlook": need(s, quote)})


END = {"Q3 FY07": "2007-07-29", "Q4 FY07": "2007-10-28", "Q1 FY08": "2008-01-27", "Q2 FY08": "2008-04-27", "Q3 FY08": "2008-07-27", "Q4 FY08": "2008-10-26",
       "Q1 FY09": "2009-01-25", "Q2 FY09": "2009-04-26", "Q3 FY09": "2009-07-26", "Q4 FY09": "2009-10-25"}
BL = lambda q, y, a, w, b, q0, y0: (f"{a}B", f"{b}B", f"Backlog at the end of the {q} quarter of fiscal {y} was ${a} billion, {w} ${b} billion at the end of the {q0} quarter of fiscal {y0}")
add_print("Q3 FY07", ("2.28B", "2.65B", "New orders of $2.28 billion for the third quarter of fiscal 2007", "decreased 14 percent from $2.65 billion for the second quarter of fiscal 2007"),
          BL("third", 2007, "3.43", "compared to", "3.67", "second", 2007), "Conditions in the display industry remained challenging, as customers work to fully utilize existing capacity.")
add_print("Q4 FY07", ("2.21B", "2.28B", "decreased 3 percent from $2.28 billion for the third quarter of fiscal 2007", "New orders of $2.21 billion for the fourth quarter of fiscal 2007"),
          BL("fourth", 2007, "3.65", "up from", "3.43", "third", 2007), "We met our financial targets for the fourth quarter in a softening semiconductor and a challenging display environment.")
add_print("Q1 FY08", ("2.50B", "2.21B", "New orders of $2.50 billion for the first quarter of fiscal 2008", "increased 13 percent from $2.21 billion for the fourth quarter of fiscal 2007"),
          BL("first", 2008, "4.10", "compared to", "3.65", "fourth", 2007), "The strength in our new orders reflects robust demand for our display products and recognition of our first Applied SunFab™ Thin Film Line orders.")
add_print("Q2 FY08", ("2.41B", "2.50B", "New orders of $2.41 billion for the second quarter of fiscal 2008", "decreased 3 percent from $2.50 billion for the first quarter of fiscal 2008"),
          BL("second", 2008, "4.59", "compared to", "4.10", "first", 2008), "We are ramping our display and solar businesses while addressing the challenges of a weaker global chip equipment market.")
add_print("Q3 FY08", ("2.03B", "2.41B", "New orders of $2.03 billion for the third quarter of fiscal 2008", "decreased 16 percent from $2.41 billion for the second quarter of fiscal 2008"),
          BL("third", 2008, "4.74", "compared to", "4.59", "second", 2008), "While our silicon business was down, revenues increased in our display, service and solar businesses.")
add_print("Q4 FY08", ("2.21B", "2.03B", "New orders of $2.21 billion for the fourth quarter of fiscal 2008", "increased from $2.03 billion for the third quarter of fiscal 2008"),
          BL("fourth", 2008, "4.85", "up from", "4.74", "third", 2008), "As Applied moves into fiscal 2009, we will implement further cost-reduction actions due to declining market conditions, and we will invest in strategic priorities")
add_print("Q1 FY09", ("903M", "2.21B", "New orders | $903 million | $2.50 billion | $2.21 billion"),
          BL("first", 2009, "4.05", "down from", "4.85", "fourth", 2008), "We acted early and decisively to reduce costs in line with economic conditions that have resulted in an unprecedented decline in demand")
add_print("Q2 FY09", ("649M", "903M", "New orders totaled $649 million"),
          ("3.16B", "4.05B", "Backlog at the end of the period was $3.16 billion, down from $4.05 billion at the end of the first quarter of fiscal 2009"),
          "In a period of exceptionally weak demand, Applied preserved its strong balance sheet, returned a dividend to our stockholders and made substantial investments in our future")
add_print("Q3 FY09", ("1.07B", "649M", "New orders for the quarter totaled $1.07 billion"),
          ("2.95B", "3.16B", "Backlog for the company as of the end of the quarter was $2.95 billion, down from $3.16 billion in the previous quarter"),
          "In a difficult environment, Applied improved its operating performance and generated significant cash flow while making substantial investments in new technologies")
add_print("Q4 FY09", ("1.47B", "1.07B", "New orders for the quarter totaled $1.47 billion"),
          ("2.73B", "2.95B", "Backlog for the company as of the end of the quarter was $2.73 billion, down from $2.95 billion in the previous quarter"),
          "Applied delivered a solid fourth quarter led by increased net sales and profitability in our semiconductor equipment business, with improved demand and financial performance in all of our segments")

# ── full years: the income statements of the 10-Ks, the five-year tables, the Q4 releases ──
IS = {}
for s, y in (("AT18", 2007), ("AT25", 2008), ("AT36", 2009)):
    c = 2 if y == 2007 else 0                 # the FY2007 10-K prints the latest year last
    p = 1
    a = r"CONSOLIDATED STATEMENTS OF OPERATIONS October[^(]{0,90}\(In thousands"
    g = lambda lab, f=k, nth=0: f(s, lab, 3, after=a, nth=nth)
    x = {name: g(lab)[c] for name, lab in (("rev", NS), ("gp", GM), ("oi", OI), ("pt", PT), ("tax", TX), ("ni", NI), ("rd", RD), ("ms", "Marketing and selling"), ("ga", "General and administrative"), ("rs", "Restructuring and asset impairments"))}
    x.update(revp=g(NS)[p], eps=g("Diluted", nums)[c], sh=g("Diluted", k, 1)[c] / 1000, ocf=k(s, "Cash provided by operating activities", 3)[c], capex=-k(s, "Capital expenditures", 3)[c])
    assert round(x["ni"] / 1000 / x["sh"], 2) == x["eps"] and x["pt"] - x["tax"] == x["ni"], (y, x)
    assert x["gp"] - x["rd"] - x["ms"] - x["ga"] - x["rs"] + (21837 if y == 2008 else 0) == x["oi"], (y, "operating income")
    IS[y] = x
for y in (2007, 2008, 2009):
    for z, zz in (("sales", "rev"), ("gp", "gp"), ("ni", "ni"), ("pt", "pt")):
        assert sum(Q[f"Q{i} FY{y % 100:02d}"][z] for i in (1, 2, 3, 4)) == IS[y][zz], (y, z)
FYA = {}
for s, y in (("AT24", 2008), ("AT33", 2009)):
    g = lambda lab, f=k, nth=0: f(s, lab, 4, after=ST, nth=nth)[2]
    x = dict(rev=g(NS), revp=k(s, NS, 4, after=ST)[3], gp=g(GM), oi=g(OI), pt=g(PT), tax=g(TX), ni=g(NI), eps=g("Diluted", nums), sh=g("Diluted", k, 1) / 1000)
    diff = [z for z in x if x[z] != IS[y][z]]
    assert diff == (["oi"] if y == 2008 else []), (y, diff)      # the FY2008 10-K takes the $21.8M gain on a facility into operating income
    FYA[y] = x
assert IS[2008]["oi"] - FYA[2008]["oi"] == 21837
margin = lambda a, b: round(a / b * 100 + 0.0, 2)

# ── EPS, year by year: continuing operations, before an accounting change; the company's 'ongoing' figure where a filing prints one for the year ──
need("AT5", "Continuing operations.................. $0.19 $0.44 $1.20 $0.46 $0.16")
need("AT5", "Cumulative effect of change in accounting principle............. -- -- -- (0.16) --")
need("AT5", "Weighted average common shares and equivalents(5) (in thousands).......... 1,573,192 1,641,160 1,718,338 1,694,658 1,701,557")
need("AT5", "$165,093 expense for fiscal 1998 related to restructuring charges, write-down of impaired asset and acquired in-process research and development expense, offset by income from a litigation settlement")
need("AT5", "$158,871 expense for fiscal 2001 related to restructuring charges and acquired in-process research and development expense")
sel = {}
for s, y0 in (("AT5", 1998), ("AT7", 1999), ("AT9", 2000), ("AT10", 2001)):
    # the first year of each five-year table: EPS from continuing operations before the change in accounting, and its share count
    e = nums(s, "Continuing operations" if s in ("AT5", "AT7") else r"Earnings/\(loss\) per share\(3\)", 5)
    w = k(s, r"Weighted average common shares and equivalents\(\d\)(?: \(in thousands\))?", 5)
    sel[y0] = (e[0], w[0] / 1000, s)
assert [sel[y][0] for y in (1998, 1999, 2000, 2001)] == [0.19, 0.44, 1.20, 0.46], sel
ON = {}
for s, cols in (("AT6", {2002: 2, 2003: 5}), ("AT8", {2003: 2, 2004: 5})):
    a = r"ONGOING BASIS(?!.*ONGOING BASIS)"
    e = nums(s, "Diluted", 6, after=a)
    w = k(s, "Diluted", 6, after=a, nth=1)
    ni = k(s, r"Net income/\(loss\)", 6, after=a)
    for y, j in cols.items():
        ON[(s, y)] = dict(gaap=e[j - 2], items=e[j - 1], eps=e[j], sh=w[j] / 1000, ni=ni[j], ni_gaap=ni[j - 2])
        assert round(ni[j] / w[j], 2) == e[j] and ni[j - 2] + ni[j - 1] == ni[j], (s, y)
assert ON[("AT6", 2003)]["eps"] == ON[("AT8", 2003)]["eps"] == 0.13 and ON[("AT6", 2002)]["eps"] == 0.20 and ON[("AT8", 2004)]["eps"] == 0.85
assert [ON[("AT6", 2002)]["gaap"], ON[("AT8", 2003)]["gaap"], ON[("AT8", 2004)]["gaap"]] == [0.16, -0.09, 0.78]
# what they leave out: restructuring, asset impairments, inventory and tool write-offs of the realignment, acquired research. Not stock pay, not amortization
need("AT8", "ongoing results are useful to investors because they reflect baseline performance exclusive of charges associated with realignment activities")
need("AT8", "Special items for the fiscal year ended October 31, 2004, all of which occurred in the first fiscal quarter of 2004, consisted of the following: e) Restructuring, asset impairments and other charges resulting primarily from the consolidation of facilities associated with realignment activities.")
need("AT6", "in-process research and development expenses in connection with the acquisitions of Schlumberger's electron-beam wafer inspection business and Global Knowledge Services, Inc., totaling approximately $8 million")
for s in ("AT17", "AT24", "AT33"):            # from fiscal 2006 the company's own figure also leaves out stock compensation and amortization
    need(s, "Equity-based compensation expense")
    assert "amortization" in load(s)
LATER = {}
for s, cols in (("AT18", (2005, 2006, 2007)), ("AT25", (2008, 2007, 2006)), ("AT36", (2009, 2008, 2007))):
    a = r"CONSOLIDATED STATEMENTS OF OPERATIONS October[^(]{0,90}\(In thousands"
    e, w = nums(s, "Diluted", 3, after=a), k(s, "Diluted", 3, after=a, nth=1)
    for y, ee, ww in zip(cols, e, w):
        LATER[(s, y)] = (ee, ww / 1000)
e5 = {"AT25": nums("AT25", "Earnings per diluted share", 5), "AT36": nums("AT36", r"Earnings \(loss\) per diluted share", 5)}
assert e5 == {"AT25": [0.70, 1.20, 0.97, 0.73, 0.78], "AT36": [-0.23, 0.70, 1.20, 0.97, 0.73]}, e5
R5 = {"AT18": (range(2003, 2008), k("AT18", NS, 5)), "AT25": (range(2008, 2003, -1), k("AT25", NS, 5)), "AT36": (range(2009, 2004, -1), k("AT36", NS, 5))}
# the one-off test and its mirror, net income in $ thousands: (reported, without the listed items), from continuing operations before accounting changes
TEST = {1998: (298665, 298665 + 165093), 1999: (726679, 726679 + 30248), 2000: (2063552, 2063552 - 9911), 2001: (775228, 775228 + 158871),
        2006: (1516663, None), 2007: (1710196, None), 2008: (960746, None)}
for y, s in ((2006, "AT13"), (2007, "AT17"), (2008, "AT24")):       # from the release's own reconciliation, before tax effects: restructuring, implant exit, tax settlements
    it = lambda lab: k(s, lab, {2006: 4, 2007: 5, 2008: 5}[y], after="RECONCILIATION OF GAAP TO NON-GAAP RESULTS")[{2006: 3, 2007: 4, 2008: 3}[y]]
    v = it(r"Restructuring and asset impairments(?: \d(?:, ?\d)*)?")
    v += {2006: 0, 2007: 66063, 2008: 0}[y]
    TEST[y] = (TEST[y][0], TEST[y][0] + v)
need("AT17", "Costs associated with ceasing development of beamline implant products 3 | — | 6,373 | 9,391 | — | 66,063")
for y, (a, b) in TEST.items():
    assert a > b / 2 and a < 2 * b, (y, "one-off test", a, b)
imp = k("AT33", "Impairment of equity method investment and strategic investments", 4, after=ST)[2]
assert IS[2009]["ni"] + IS[2009]["rs"] + imp < 0      # fiscal 2009 loses money even with its listed one-off items added back before any tax on them
W09 = (f"a loss: $(0.23) a diluted share as reported; with {mil(IS[2009]['rs'])} of restructuring charges and {mil(imp)} of investment impairments added back before tax it is still a loss, "
       "and the company's own $0.03 also leaves out stock compensation and amortization, so no P/E; excluded as the latest year, it stays a gap after")
need("AT33", "Non-GAAP net income — per diluted share") if "Non-GAAP net income — per diluted share" in load("AT33") else need("AT33", "fiscal year net income of $37 million or $0.03 per share")


def fya(y, s):
    x = FYA[y]
    loss = x["eps"] < 0
    q4 = f"Q4 FY{y % 100:02d} release"
    return {"fy": y, "fy_label": f"FY{y % 100:02d}", "eps_normalized": None if loss else x["eps"], "revenue_usd_b": round(x["rev"] / 1e6, 6), "diluted_shares_m": x["sh"],
            "normalization_note": f"FY{y % 100:02d} " + ("excluded: a loss" if loss else f"GAAP {usd(x['eps'])}") + f" ({q4})",
            "op_margin": margin(x["oi"], x["rev"]), "op_margin_note": f"FY{y % 100:02d} income from operations {mil(x['oi'])} / net sales {mil(x['rev'])} ({q4})",
            "pretax_margin": margin(x["pt"], x["rev"]), "pretax_margin_note": f"FY{y % 100:02d} income before income taxes {mil(x['pt'])} / net sales {mil(x['rev'])} ({q4})",
            "gross_margin": margin(x["gp"], x["rev"]), "sales_growth": r1(pct(x["revp"], x["rev"])), "tax_rate": round(x["tax"] / x["pt"], 4),
            "tax_note": f"FY{y % 100:02d} income taxes {mil(x['tax'])} / pre-tax {mil(x['pt'])}" + (" (a benefit on a loss)" if loss else ""), **({"excluded_note": W09} if loss else {})}


for p in PR:
    if p["quarter"] in ("Q4 FY08", "Q4 FY09"):
        p["fy_actual"] = fya(p["fy"], p["source"])

BIZ = {"AT18": "Applied is the world’s largest semiconductor fabrication equipment supplier, based on revenue", "AT25": "Applied is the world’s largest semiconductor fabrication equipment supplier based on revenue"}
BIZ["AT36"] = BIZ["AT25"]
CYC = {"AT18": "it is cyclical, based on capital equipment investment by major semiconductor, flat panel display and other manufacturers",
       "AT25": "it is cyclical, based on capital equipment investment by major semiconductor, flat panel display, solar PV and other manufacturers"}
CYC["AT36"] = CYC["AT25"]
IND = {"AT18": "Applied’s business is subject to cyclical industry conditions", "AT25": "Each of Applied’s businesses is subject to cyclical industry conditions"}
IND["AT36"] = IND["AT25"]
COMP = "The industries in which Applied operates are highly competitive and characterized by rapid technological change"
DIV = {"AT18": "three quarterly cash dividends in the amount of $0.06 per share each", "AT25": "declared four quarterly cash dividends in the amount of $0.06 per share each",
       "AT36": "In each of fiscal 2009 and 2008, Applied’s Board of Directors declared four quarterly cash dividends in the amount of $0.06 per share each"}
KEEP = "Applied currently anticipates that it will continue to pay cash dividends on a quarterly basis in the future"
AUTH = {"AT18": ["a new stock repurchase program for up to $5.0 billion in repurchases over the next three years ending in September 2009, of which authorization for $3.8 billion of repurchases remained as of October 28, 2007"],
        "AT25": ["authorization for $2.3 billion of repurchases remained as of October 26, 2008", "In November 2008, Applied announced that it had temporarily suspended stock repurchases"],
        "AT36": ["In November 2008, Applied announced that it was suspending stock repurchases", "The stock repurchase program that the Board of Directors approved in 2006 expired in September 2009"]}
SEG = {"AT18": ["Silicon", "Fab Solutions", "Display", "Adjacent Technologies"], "AT25": ["Silicon", "Applied Global Services", "Display", "Energy and Environmental Solutions"]}
SEG["AT36"] = SEG["AT25"]
ORDER = ["AT18", "AT25", "AT36"]
YEAR = {"AT18": 2007, "AT25": 2008, "AT36": 2009}
DOC = {"AT5": "FY2002 10-K", "AT7": "FY2003 10-K", "AT9": "FY2004 10-K", "AT10": "FY2005 10-K", "AT6": "Q4 FY03 release", "AT8": "Q4 FY04 release", "AT18": "FY2007 10-K", "AT25": "FY2008 10-K", "AT36": "FY2009 10-K"}
VINT = []
for i, s in enumerate(ORDER):
    y, doc, known, x = YEAR[s], DOC[s], ORDER[:i + 1], IS[YEAR[s]]
    eps, rev, sh, es, rs, ss = {}, {}, {}, {}, {}, {}
    for yy in range(y - 9, y + 1):                      # the ten fiscal years to the latest
        if yy <= 2001:
            e, w, o = sel[yy]
        elif yy <= 2004:
            o = "AT6" if yy == 2002 else "AT8"
            e, w = ON[(o, yy)]["eps"], ON[(o, yy)]["sh"]
        else:
            o = next(z for z in reversed(known) if (z, yy) in LATER)
            e, w = LATER[(o, yy)]
        eps[str(yy)], sh[str(yy)], es[str(yy)], ss[str(yy)] = e, w, o, o
        o = next((z for z in reversed(known) if yy in R5[z][0]), None)
        if o:
            rev[str(yy)], rs[str(yy)] = round(dict(zip(*R5[o]))[yy] / 1e6, 6), o
        else:                                           # a year older than the FY2003-FY2007 table: the latest report that prints it
            src = {1998: "AT5", 1999: "AT7", 2000: "AT9", 2001: "AT10", 2002: "AT11"}[yy]
            rev[str(yy)], rs[str(yy)] = round(k(src, NS, 5)[0] / 1e6, 6), src
    excluded = {str(yy): W09.replace("as reported", f"({doc})") for yy, e in list(eps.items()) if e < 0}
    eps = {yy: e for yy, e in eps.items() if yy not in excluded}
    g = {}
    for n in SEG[s]:                                    # the segment note: a block a year; the FY2007 10-K prints the latest year last
        v = [k(s, n, 5, nth=j)[0] for j in range(3)]
        g[n] = (v[2], v[1]) if s == "AT18" else (v[0], v[1])
    assert sum(v[0] for v in g.values()) == x["rev"] and sum(v[1] for v in g.values()) == x["revp"], (s, g)
    for q_ in [BIZ[s], CYC[s], IND[s], COMP, DIV[s], KEEP] + AUTH[s]:
        need(s, q_)
    adj = [yy for yy in ("2002", "2003", "2004") if yy in eps]
    gaap = {"2002": "$0.16", "2003": "$(0.09), a loss", "2004": "$0.78"}
    acc = ("; FY2001 is before the $(0.16) effect of an accounting change" if "2001" in eps else "") + ("; FY1998 and FY1999 are from continuing operations ($0.18 and $0.45 with them)" if "1998" in eps else "; FY1999 is from continuing operations ($0.45 with them)" if "1999" in eps else "")
    auth = "; ".join(f"'{z}'" for z in AUTH[s])
    VINT.append({
        "published": PUB[s], "sources": list(dict.fromkeys([s] + sorted(set(es.values()) | set(ss.values()) | set(rs.values()), key=lambda t: int(t[2:])))), "fy_label": f"FY{y % 100:02d}", "kind": "CYCLICAL",
        "why": f"'{BIZ[s]}'. CYCLICAL on its own words: its business is usually not seasonal, but '{CYC[s]}'; '{IND[s]}'. '{COMP}' ({doc})",
        "eps_normalized": eps, "eps_sources": es, "eps_excluded": excluded, "revenue_usd_b": rev, "revenue_sources": rs, "diluted_shares_m": sh, "shares_sources": ss,
        "fiscal_year_ends": {str(y): {2007: "2007-10-28", 2008: "2008-10-26", 2009: "2009-10-25"}[y], "2004": "2004-10-31"},
        "normalization": ("diluted EPS, each year from the latest filing that reports it: " + ", ".join(f"FY{int(yy) % 100:02d} {usd(e)} ({DOC[es[yy]]})" for yy, e in eps.items())
                          + "; " + ", ".join(f"FY{yy[2:]}" for yy in adj) + " are the company's 'ongoing' figures without the special items it lists (GAAP " + "; ".join(f"FY{yy[2:]} {gaap[yy]}" for yy in adj) + "), the other years GAAP" + acc
                          + "; from FY06 the company's own figures also leave out stock compensation and amortization, so they are not used"),
        "margin_signal_name": "Operating margin change",
        "prev_fy_op_margin": margin(x["oi"], x["rev"]), "prev_fy_op_margin_note": f"FY{y % 100:02d} income from operations {mil(x['oi'])} / net sales {mil(x['rev'])} ({doc})",
        "prev_fy_pretax_margin": margin(x["pt"], x["rev"]), "prev_fy_pretax_margin_note": f"FY{y % 100:02d} income before income taxes {mil(x['pt'])} / net sales {mil(x['rev'])} ({doc})",
        "prev_fy_gross_margin": margin(x["gp"], x["rev"]), "prev_fy_sales_growth": r1(pct(x["revp"], x["rev"])),
        "tax_rate": round(x["tax"] / x["pt"], 4), "tax_note": f"FY{y % 100:02d} income taxes {mil(x['tax'])} / pre-tax {mil(x['pt'])} ({doc}{'; a benefit on a loss' if x['pt'] < 0 else ''})",
        "fcf_b": round((x["ocf"] - x["capex"]) / 1e6, 4), "fcf_label": f"FY{y % 100:02d}", "fcf_note": f"cash provided by operating activities {mil(x['ocf'])} less capital expenditures {mil(x['capex'])}",
        "dividend_annual": 0.24, "dividend_note": f"$0.06 a quarter: '{DIV[s]}' ({doc})",
        "cash_return_text": f"a dividend of $0.06 a quarter ('{KEEP}', {doc}); on share repurchases: {auth} ({doc})",
        "business_line": "equipment, services and software to make semiconductor chips, flat panel displays and solar cells",
        "groups": [[n, round(v[0] / 1e6, 6), r1(pct(v[1], v[0]))] for n, v in sorted(g.items(), key=lambda t: -t[1][0])],
        "groups_basis": f"FY{y % 100:02d} net sales by segment ({doc})", "company": "Applied Materials, Inc.", "exchange": "Nasdaq", "symbol": "AMAT", "pe_window_start": None})
    need(s, "fiscal year ends on the last Sunday in October")
assert need("AT9", "October 31, 2004") and VINT[0]["eps_normalized"] == {"1998": .19, "1999": .44, "2000": 1.20, "2001": .46, "2002": .20, "2003": .13, "2004": .85, "2005": .73, "2006": .97, "2007": 1.20}

# ── the outlooks in filings: two for a quarter's net sales in numbers, the others in words (display only) ──
G26 = "Net Sales for the first fiscal quarter are expected to be approximately $1.33 billion, down 35 percent from the fourth quarter of fiscal 2008"
need("AT26", G26)
need("AT26", "The company expects a net loss in the range of $0.09 to $0.11 per share for the first fiscal quarter")
need("AT26", "at the low end of the previously provided target range of down 25 to 35 percent")
need("AT26", "On November 12, 2008, the company provided a target of earnings per diluted share for the first fiscal quarter in the range of $0.00 to $0.04")
G34 = "For Q1, we expect net sales, overall, to be up 10% to 25%"
need("AT34", G34)
need("AT34", "which brings our GAAP EPS target for Q1 to between $0.04 and $0.08 per share")
need("AT34", "a 14th week of costs in the quarter")
FY10 = "Applied Materials expects net sales to grow by more than 30 percent in fiscal 2010"
seq = [10, 25]
lv = [round(Q["Q4 FY09"]["sales"] * (1 + x / 100)) for x in seq]
yoy = lambda v, q: [r1(pct(Q[q]["sales"], x)) for x in v]
word = lambda s, fy, doc, quarter, text: {"fy": fy, "published": PUB[s], "source": s, "doc": doc, "quarter": quarter, "words": need(s, text)}
GUIDES = [
    word("AT25", 2009, "FY2008 10-K", "FY2009", "Applied currently expects that orders and revenue will be down overall and across most segments in fiscal 2009, with the exception of the Energy and Environmental Solutions segment."),
    {"fy": 2009, "published": PUB["AT26"], "source": "AT26", "doc": "8-K of February 2, 2009", "quarter": "Q1 FY09", "level_stated": True, "level_k": [1330000, 1330000],
     "prior_label": "Q1 FY08", "prior_sales_k": Q["Q1 FY08"]["sales"], "prior_source": "AT20", "yoy_pct": yoy([1330000, 1330000], "Q1 FY08"), "quote": G26,
     "display": "the quarter had ended, and the figure is preliminary; a loss of $0.09 to $0.11 a share, $0.09 of it charges; the 8-K is the first filing to state the targets of November 12, 2008 (net sales down 25 to 35 percent on the quarter before, EPS of $0.00 to $0.04)"},
    word("AT28", 2009, "Q1 FY09 10-Q", "FY2009", "Applied currently expects that orders and revenue will be down overall in fiscal 2009."),
    word("AT30", 2009, "Q2 FY09 10-Q", "FY2009", "Applied currently expects that orders and net sales will be down overall in fiscal 2009."),
    word("AT32", 2009, "Q3 FY09 10-Q", "Q4 FY09", "Applied currently anticipates that orders and net sales will increase in the fourth quarter of fiscal 2009 from the third quarter of fiscal 2009 but will be lower overall for the full fiscal year as compared to fiscal 2008."),
    word("AT33", 2010, "Q4 FY09 release", "FY2010", FY10),
    {"fy": 2010, "published": PUB["AT34"], "source": "AT34", "doc": "Q4 FY09 call transcript, filed with the results", "quarter": "Q1 FY10", "seq_stated": True, "seq_pct": seq, "level_k": lv,
     "prev_label": "Q4 FY09", "prev_sales_k": Q["Q4 FY09"]["sales"], "prior_label": "Q1 FY09", "prior_sales_k": Q["Q1 FY09"]["sales"], "prior_source": "AT27", "yoy_pct": yoy(lv, "Q1 FY09"), "quote": G34,
     "display": "GAAP EPS of $0.04 to $0.08 for the quarter, which has a 14th week"},
    word("AT36", 2010, "FY2009 10-K", "FY2010", "anticipates that total net sales will increase more than 30 percent in fiscal 2010 as compared to fiscal 2009"),
]
NOTES = [
    {"published": PUB["AT19"], "source": "AT19", "topic": "action", "text": f"on January 31, 2008 it '{need('AT19', 'has completed its purchase of all of the outstanding shares of Baccini S.p.A.')}', a maker of equipment for solar cells"},
    {"published": PUB["AT21"], "source": "AT21", "topic": "action", "text": f"on March 4, 2008 it announced agreements to equip 'multiple solar factories' for one buyer: '{need('AT21', 'The aggregate purchase price for the equipment and related services (exclusive of post-warranty services) to be provided by Applied under the agreements is approximately US$1.9 billion')}'"},
    {"published": PUB["AT35"], "source": "AT35", "topic": "action", "text": f"on November 16, 2009 it agreed to buy Semitool, '{need('AT35', 'a leading supplier of electrochemical plating and wafer surface preparation equipment')}', at '{need('AT35', 'a price of $11.00 per share')}'"},
    {"published": PUB["AT37"], "source": "AT37", "topic": "action", "text": f"on December 21, 2009 Semitool '{need('AT37', 'was merged with and into Acquisition Sub')}', a subsidiary of Applied, for $11.00 a share in cash"}]
need("AT21", "multiple solar factories")
SPLITS = [
    {"published": PUB["AT3"], "source": "AT3", "effective": "2000-03-16", "ratio": 2, "label": "2-for-1", "quote": need("AT3", "a two-for-one stock split in the form of a 100 percent stock dividend, effective March 15, 2000")},
    {"published": PUB["AT5"], "source": "AT5", "effective": "2002-04-17", "ratio": 2, "label": "2-for-1", "quote": need("AT5", "a two-for-one stock split in the form of a 100 percent stock dividend, effective April 16, 2002")}]

# ── prices: the quarterly ranges of closing prices in the reports against Yahoo's closes, all on the basis since April 2002 ──
ENDS = ["1997-10-26", "1998-01-25", "1998-04-26", "1998-07-26", "1998-10-25", "1999-01-31", "1999-05-02", "1999-08-01", "1999-10-31", "2000-01-30", "2000-04-30", "2000-07-30", "2000-10-29", "2001-01-28", "2001-04-29",
        "2001-07-29", "2001-10-28", "2002-01-27", "2002-04-28", "2002-07-28", "2002-10-27", "2003-01-26", "2003-04-27", "2003-07-27", "2003-10-26", "2004-02-01", "2004-05-02", "2004-08-01", "2004-10-31", "2005-01-30",
        "2005-05-01", "2005-07-31", "2005-10-30", "2006-01-29", "2006-04-30", "2006-07-30", "2006-10-29", "2007-01-28", "2007-04-29", "2007-07-29", "2007-10-28", "2008-01-27", "2008-04-27", "2008-07-27", "2008-10-26",
        "2009-01-25", "2009-04-26", "2009-07-26", "2009-10-25"]
NAMES = ["First quarter", "Second quarter", "Third quarter", "Fourth quarter"]
PC = []
for s, fy, basis in (("AT2", 1998, 4), ("AT3", 1999, 2), ("AT4", 2000, 2), ("AT5", 2001, 1), ("AT7", 2002, 1), ("AT9", 2003, 1), ("AT10", 2004, 1), ("AT11", 2005, 1), ("AT18", 2006, 1), ("AT25", 2007, 1), ("AT36", 2008, 1)):
    one = s in ("AT25", "AT36")                        # these print one year under the other
    for i, nme in enumerate(NAMES):
        if s == "AT2":                                 # eighths and sixteenths: 38 | 7/16 | 26 | 1/8 | ...
            m = re.search(nme + r" \| " + r" \| ".join([r"(\d+) \| (\d+/\d+)"] * 4), load(s))
            check(s, m[0])
            v = [float(int(m[2 * j + 1]) + Fraction(m[2 * j + 2])) for j in range(4)]
        elif one:
            v = nums(s, nme, 2, after="Price Range") + nums(s, nme, 2, after="Price Range", nth=1)
        else:
            v = nums(s, nme, 4, after=r"high and low closing sale prices")
        for j, (hi, lo) in enumerate((v[:2], v[2:])):
            n = ENDS.index(f"{fy - 1}-10-26" if fy == 1998 else next(e for e in ENDS if e.startswith(f"{fy - 1}-10"))) + 4 * j + i
            a, b = ENDS[n], ENDS[n + 1]
            c = [CLOSE[d] for d in DAYS if a < d <= b]
            PC.append((s, b, max(c) * basis / hi - 1, min(c) * basis / lo - 1))
worst = max(abs(x) for p in PC for x in p[2:])
print(f"price checks: {2 * len(PC)} quarterly highs and lows of closes in the reports for FY1998-FY2009; largest difference {worst * 100:.2f}%")
assert worst < 0.001 and len({b for _, b, *_ in PC}) == 48, [p for p in PC if max(abs(p[2]), abs(p[3])) >= 0.001]

facts = {
    "_doc": "Dated facts for the AMAT retrospectives (Applied Materials, Inc.). Generated by retro/generators/amat/gen_amat.py from the filings: do not edit by hand (retro/README.md, 'AMAT').",
    "ticker": "AMAT", "company": "Applied Materials, Inc.", "sources": SOURCES, "rule_t": RT, "history_vintages": VINT, "prints": PR,
    "guides": GUIDES, "notes": NOTES, "dividends": [], "events": [], "company_names": [], "splits": SPLITS,
    "fiscal_calendar": "a 52/53-week year that ends on the last Sunday of October (each 10-K); FY1999 and FY2004 had 53 weeks",
    "price_basis": "closes as traded; days before a split are on the basis after it, as every per-share figure in the sheet is"}
if "--check" in sys.argv:
    same = json.load(open(OUT, encoding="utf-8")) == json.loads(json.dumps(facts))
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(DIR, "checklist.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{len(SOURCES)} sources, {len(VINT)} vintages, {len(PR)} prints, {len(GUIDES)} guides, {sum(map(len, CHECK.values()))} strings on the checklist")
