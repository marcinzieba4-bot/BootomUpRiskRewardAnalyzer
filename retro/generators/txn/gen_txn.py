#!/usr/bin/env python3
"""
Generate retro/facts/TXN.json (Texas Instruments Incorporated, NYSE: TXN, CIK 97476) from the company's SEC filings (retro/README.md, "TXN").

    python3 retro/tools/edgar.py index 97476 DIR
    python3 retro/tools/edgar.py fetch 97476 DIR --from 1998-01-01 --to 2010-03-01 --forms 10-K 10-K405 10-K405/A
    python3 retro/tools/edgar.py fetch 97476 DIR --from 2000-01-01 --to 2002-12-31 --forms "DEF 14A"
    python3 retro/tools/edgar.py fetch 97476 DIR --from 2002-01-01 --to 2010-03-01 --forms 8-K 10-Q
    python3 -I retro/generators/txn/gen_txn.py DIR        # -> retro/facts/TXN.json, DIR/checklist.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist.json

Every figure is read by its row label from its own filing (nums()), in $ millions as printed, and every quotation is asserted word for word. The
generator asserts: revenue less the cost lines equals operating profit in every statement; printed percentages (to within the rounding of $ millions); each year-ago and prior-quarter
column against that quarter's own release (but for the restructuring line that the Q4 2008 release takes out of the costs of 2007); the quarters
add to the year; the company's figures without restructuring charges bridge to the reported ones; each Q4 release agrees with the 10-K after it;
and the quarterly price ranges that the annual reports print agree with Yahoo's.

Dates. A filing counts from its EDGAR acceptance (UTC, converted to ET): before the 16:00 close, that day; after it, the next trading day. EDGAR
gives no time before May 2002. The annual statements of 1999-2001 are in the proxy statements, which the 10-Ks incorporate.

Prices. Yahoo's series is adjusted for the 2-for-1 splits of 1995, 1997-11-24, 1999-08-17 and 2000-05-23. All lie before the P/E window (from 2003),
so no per-share figure in the sheet needs a factor; the older printed price ranges are compared on the basis each filing used.

Extending: append the later filings to SRC, PRINTS, GUIDES, NOTES, DIVIDENDS and VSRC, and keep every earlier entry as it is. A sentence in a
vintage or a print may speak only of filings public on its own date.
"""
import datetime as dt
import glob
import json
import math
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402

OUT = os.path.join(ROOT, "retro", "facts", "TXN.json")
DIR = sys.argv[1]
ET = ZoneInfo("America/New_York")
ACC = {r[3]: r for r in json.load(open(os.path.join(DIR, "allrows.json")))}
norm = lambda s: re.sub(r"\s+", " ", s.replace("\xad", "")).strip()

# ── sources: accession, folder, document pattern, title, what it supports ──
AR, K10, TQ, REL, PX_ = ("tenk", "EX-13__*"), ("tenk", "10-K__*"), ("tenq", "10-Q__*"), ("eightk", "EX-99__*"), ("other", "DEF 14A__*")
SRC = {
    "TI1": ("0000097476-98-000008", AR, "1997 Form 10-K, annual report exhibit", "rule T: 1997 year-end inventories"),
    "TI2": ("0000950134-99-006992", ("tenk", "10-K405_A__*"), "1998 Form 10-K405/A", "rule T: 1997 gross profit and operating expenses, 1998 inventories"),
    "TI3": ("0000912057-00-009432", PX_, "2000 proxy statement with the 1999 financial statements", "rule T: 1998 gross profit and operating expenses, 1999 inventories"),
    "TI4": ("0000912057-01-006799", PX_, "2001 proxy statement with the 2000 financial statements", "rule T: 1997 revenue and operating profit, 1999 gross profit and operating expenses, 2000 inventories"),
    "TI5": ("0000950168-02-000309", PX_, "2002 proxy statement with the 2001 financial statements", "rule T: 1998 revenue and operating profit, 2000 gross profit and operating expenses, 2001 inventories"),
    "TI6": ("0000930661-03-000885", AR, "2002 Form 10-K, annual report exhibit", "rule T: 1999 revenue and operating profit, 2001 gross profit and operating expenses, 2002 inventories"),
    "TI7": ("0001193125-04-031317", AR, "2003 Form 10-K, annual report exhibit", "rule T: 2000 revenue and operating profit, 2002 gross profit and operating expenses, 2003 inventories; the Micron stock sold in 2003"),
    "TI8": ("0001193125-05-038623", AR, "2004 Form 10-K, annual report exhibit", "rule T: 2001 revenue and operating profit, 2003 gross profit and operating expenses, 2004 inventories"),
    "TI9": ("0001193125-06-041333", AR, "2005 Form 10-K, annual report exhibit", "rule T: 2002 revenue and operating profit, 2004 gross profit and operating expenses, 2005 inventories; the loss of 2001"),
    "TI10": ("0001193125-07-042451", AR, "2006 Form 10-K, annual report exhibit", "the 2006 history vintage; rule T: 2003-2006"),
    "TI11": ("0001193125-07-042451", K10, "2006 Form 10-K", "the business and industry sentences; the repurchase authorizations"),
    "TI12": ("0000097476-07-000005", REL, "Q4 and full-year 2006 results (8-K)", "Q4 2006 revenue, the year-ago base of the Q4 2007 guides"),
    "TI13": ("0000097476-07-000115", REL, "Q1 2007 results (8-K)", "Q1 2007 revenue, the year-ago base of the Q1 2008 guides"),
    "TI14": ("0000097476-07-000134", TQ, "Q1 2007 Form 10-Q", "the quarterly dividend of $0.08 declared"),
    "TI15": ("0000097476-07-000166", REL, "Q2 2007 results (8-K)", "the Q2 2007 print"),
    "TI16": ("0000097476-07-000219", REL, "Form 8-K of September 21, 2007", "a further $5 billion of repurchases authorized; a dividend of $0.10 planned"),
    "TI17": ("0000097476-07-000236", REL, "Q3 2007 results (8-K)", "the Q3 2007 print and the Q4 2007 outlook"),
    "TI18": ("0000097476-07-000277", REL, "Q4 2007 mid-quarter update (8-K)", "the narrowed Q4 2007 outlook"),
    "TI19": ("0000097476-08-000006", REL, "Q4 and full-year 2007 results (8-K)", "the Q4 2007 print, the 2007 figures, the Q1 2008 outlook; the quarterly dividend of $0.10 declared"),
    "TI20": ("0001193125-08-038572", AR, "2007 Form 10-K, annual report exhibit", "the 2007 history vintage"),
    "TI21": ("0001193125-08-038572", K10, "2007 Form 10-K", "the business and industry sentences; the repurchase authorizations"),
    "TI22": ("0000097476-08-000107", REL, "Q1 2008 mid-quarter update (8-K)", "the lowered Q1 2008 outlook"),
    "TI23": ("0000097476-08-000121", REL, "Q1 2008 results (8-K)", "the Q1 2008 print and the Q2 2008 outlook"),
    "TI24": ("0000097476-08-000155", REL, "Q2 2008 mid-quarter update (8-K)", "the narrowed Q2 2008 outlook"),
    "TI25": ("0000097476-08-000177", REL, "Q2 2008 results (8-K)", "the Q2 2008 print and the Q3 2008 outlook"),
    "TI26": ("0000097476-08-000207", REL, "Q3 2008 mid-quarter update (8-K)", "the narrowed Q3 2008 outlook"),
    "TI27": ("0000097476-08-000209", REL, "Form 8-K of September 19, 2008", "a dividend of $0.11 planned"),
    "TI28": ("0000097476-08-000213", REL, "Q3 2008 results (8-K)", "the Q3 2008 print and the Q4 2008 outlook"),
    "TI29": ("0000097476-08-000217", TQ, "Q3 2008 Form 10-Q", "the quarterly dividend of $0.11 declared"),
    "TI30": ("0000097476-08-000220", REL, "Q4 2008 mid-quarter update (8-K)", "the lowered Q4 2008 outlook"),
    "TI31": ("0001206774-09-000080", REL, "Q4 and full-year 2008 results (8-K)", "the Q4 2008 print, the 2008 figures and the Q1 2009 outlook"),
    "TI32": ("0001206774-09-000314", ("tenk", "EX-13__*"), "2008 Form 10-K, annual report exhibit", "the 2008 history vintage"),
    "TI33": ("0001206774-09-000314", K10, "2008 Form 10-K", "the business and industry sentences; the repurchase authorization"),
    "TI34": ("0000097476-09-000005", REL, "Q1 2009 mid-quarter update (8-K)", "the narrowed Q1 2009 outlook"),
    "TI35": ("0000097476-09-000018", REL, "Q1 2009 results (8-K)", "the Q1 2009 print and the Q2 2009 outlook"),
    "TI36": ("0000097476-09-000028", REL, "Q2 2009 mid-quarter update (8-K)", "the raised Q2 2009 outlook"),
    "TI37": ("0000097476-09-000032", REL, "Q2 2009 results (8-K)", "the Q2 2009 print and the Q3 2009 outlook"),
    "TI38": ("0000097476-09-000034", REL, "Q3 2009 mid-quarter update (8-K)", "the raised Q3 2009 outlook"),
    "TI39": ("0000097476-09-000036", REL, "Form 8-K of September 17, 2009", "a dividend of $0.12 planned"),
    "TI40": ("0000097476-09-000039", REL, "Q3 2009 results (8-K)", "the Q3 2009 print and the Q4 2009 outlook"),
    "TI41": ("0000097476-09-000041", TQ, "Q3 2009 Form 10-Q", "the quarterly dividend of $0.12 declared"),
    "TI42": ("0000097476-09-000043", REL, "Q4 2009 mid-quarter update (8-K)", "the revised Q4 2009 outlook"),
}
FILE, TXT, CHECK = {}, {}, {}


def load(sid):
    if sid not in TXT:
        acc, (folder, pat) = SRC[sid][:2]
        fs = glob.glob(os.path.join(DIR, folder, acc, pat))
        rows = [f for f in fs if f.endswith(".rows.txt")]
        plain = [f for f in fs if not f.endswith((".rows.txt", ".htm", ".xfd"))]
        fs = plain or rows              # a plain-text document, or an HTML one converted by html2rows.py
        assert len(fs) == 1, (sid, fs)
        FILE[sid], TXT[sid] = fs[0], norm(open(fs[0], encoding="latin-1" if plain else "utf-8", errors="replace").read())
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


NUM = r"(?:\(\s?\$?[\d,]*\.?\d+\s?\)|-?\$?\s?-?[\d,]*\.?\d+%?|—|--)"


def num(c):
    c = c.replace("$", "").replace("%", "").replace(",", "").replace(" ", "")
    if c in ("—", "--"):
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
    pat = re.compile(rf"(?<![\w-])(?:{label})(?P<v>(?:(?:\s?\.(?=[\s.]))*[\s.|$]*?{NUM}(?=[.,]?(?:[\s|]|$))){{{n}}})")
    ms = list(pat.finditer(t, a))
    assert len(ms) > nth, (sid, "no row", label, n, after)
    ROWS[(sid, label)] = check(sid, ms[nth][0].strip(" |$"))
    return [num(x) for x in re.findall(NUM, re.sub(r"\.{2,}", " ", ms[nth]["v"]))]


def k(sid, label, n, after=None, nth=0):
    return [int(x) for x in nums(sid, label, n, after, nth)]


# ── prices as traded ──
def prices(adjusted=False):
    c = retro_tool.chart("TXN")
    q, off = c["indicators"]["quote"][0], c["meta"]["gmtoffset"]
    out = {}
    for i, t in enumerate(c["timestamp"]):
        if q["close"][i] is not None:
            d = dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
            f = 1.0 if adjusted else retro_tool.split_factor(c, d)
            out[d] = tuple(q[x][i] * f for x in ("high", "low", "close"))
    return out


PX = prices()
DAYS = sorted(PX)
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
            assert day in PX, (sid, day, "not a trading day")
    base = f"https://www.sec.gov/Archives/edgar/data/97476/{acc.replace('-', '')}/"
    SOURCES[sid] = {"published": day, "filed": how, "title": f"Texas Instruments Incorporated, {title} (accession {acc})",
                    "url": base + (r[4] or f"{acc}.txt"), "supports": supports}
PUB = {s: v["published"] for s, v in SOURCES.items()}
pct = lambda a, b: (b / a - 1) * 100
r1 = lambda x: round(x + 0.0, 1)
usd = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"
mil = lambda v: f"${v:,.0f}M" if v >= 0 else f"$({-v:,.0f})M"
margin = lambda a, b: round(a / b * 100 + 0.0, 2)

# ── rule T: the ten fiscal years 1997-2006, each change from the latest annual report public on 2008-01-04 that reports both years ──
REV_L, COR_L, GP_OI = r"(?:Net )?(?:r|R)evenues?", r"Cost of revenues?(?: \(COR\))?", r"(?:Profit(?: \(loss\))? from operations|Operating profit)"
RD_L, SG_L = r"Research and development(?: \(R&D\))?", r"(?:Selling|Marketing), general and administrative(?: \(SG&A\))?"
SEL = r"(?i:summary of selected financial data).{0,420}?(?=(?:Net revenue|Revenue \|))"
FIVE = {1997: ("TI4", 3), 1998: ("TI5", 3), 1999: ("TI6", 3), 2000: ("TI7", 3), 2001: ("TI8", 3), 2002: ("TI9", 3), 2003: ("TI10", 3), 2004: ("TI10", 2),
        2005: ("TI10", 1), 2006: ("TI10", 0)}                      # the year's column in the five-year table; the one before is next to it
THREE = {1997: ("TI2", 1), 1998: ("TI3", 1), 1999: ("TI4", 1), 2000: ("TI5", 1), 2001: ("TI6", 1), 2002: ("TI7", 1), 2003: ("TI8", 1), 2004: ("TI9", 1),
         2005: ("TI10", 1), 2006: ("TI10", 0)}                     # the same in the three-year statements of income
OWN = {y: f"TI{i}" for i, y in enumerate(range(1997, 2007), 1)}
RAW = {x: {} for x in ("revenue", "gross_margin", "opex_gap", "inventory_gap", "op_margin")}


def statement(s, n=3, after=None):
    """The lines of an annual statement of income, revenue less costs asserted equal to operating profit."""
    v = {x: k(s, lab, n, after=after) for x, lab in (("rev", REV_L), ("cor", COR_L), ("rd", RD_L), ("sga", SG_L), ("oi", GP_OI))}
    rows = {x: ROWS[(s, lab)] for x, lab in (("rev", REV_L), ("cor", COR_L), ("rd", RD_L), ("sga", SG_L), ("oi", GP_OI))}
    rs = nums(s, "Restructuring expense", n, after=after) if re.search(r"Restructuring expense \| ", load(s)) else [0] * n
    for i in range(n):
        assert v["rev"][i] - v["cor"][i] - v["rd"][i] - v["sga"][i] - rs[i] == v["oi"][i], (s, i, v, rs)
    return v, rows


ST = {s: statement(s) for s in dict.fromkeys(x[0] for x in THREE.values())}
for y in range(1997, 2007):
    s, j = FIVE[y]
    rv, oi = (k(s, lab, 5, after=SEL)[j:j + 2][::-1] for lab in (REV_L, GP_OI))
    rows = [ROWS[(s, REV_L)], ROWS[(s, GP_OI)]]
    RAW["revenue"][str(y)] = {"source": s, "revenue_m": rv, "rows": rows[:1]}
    RAW["op_margin"][str(y)] = {"source": s, "op_income_m": oi, "revenue_m": rv, "rows": rows}
    s, j = THREE[y]
    v, w = ST[s]
    p = lambda x: v[x][j:j + 2][::-1]
    RAW["gross_margin"][str(y)] = {"source": s, "cost_m": p("cor"), "revenue_m": p("rev"), "rows": [w["rev"], w["cor"]]}
    RAW["opex_gap"][str(y)] = {"source": s, "rd_m": p("rd"), "sga_m": p("sga"), "revenue_m": p("rev"), "rows": [w["rev"], w["rd"], w["sga"]]}
    s = OWN[y]
    inv = k(s, "Inventories", 2)[::-1]
    rvo = k(s, REV_L, 3)[:2][::-1]
    RAW["inventory_gap"][str(y)] = {"source": s, "inventory_m": inv, "revenue_m": rvo, "rows": [ROWS[(s, REV_L)], ROWS[(s, "Inventories")]]}


def rt_value(kind, r):
    if kind == "revenue":
        return round(pct(*r["revenue_m"]) + 0.0, 2)
    a0, a1 = r["revenue_m"]
    if kind == "gross_margin":
        c0, c1 = r["cost_m"]
        return round((c0 / a0 - c1 / a1) * 10000 + 0.0, 1)
    if kind == "op_margin":
        o0, o1 = r["op_income_m"]
        return round((o1 / a1 - o0 / a0) * 10000 + 0.0, 1)
    if kind == "opex_gap":
        return round(pct(r["rd_m"][0] + r["sga_m"][0], r["rd_m"][1] + r["sga_m"][1]) - pct(a0, a1) + 0.0, 2)
    return round(pct(*r["inventory_m"]) - pct(a0, a1) + 0.0, 2)


RT = {}
for kind, (unit, lower) in {"revenue": (1, False), "gross_margin": (10, False), "opex_gap": (1, True), "inventory_gap": (1, True), "op_margin": (10, False)}.items():
    vals = {y: rt_value(kind, r) for y, r in RAW[kind].items()}
    v = sorted(vals.values())
    med = (v[4] + v[5]) / 2
    worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
    f = lambda x: math.floor(x / unit + 0.5) * unit
    RT[kind] = {"unit": unit, "lower_is_better": lower, "values": vals, "raw": RAW[kind],
                "thresholds": {"BEAR": f(2 * worst - med), "BASE": f(worst), "BULL": f(med), "XBULL": f(best)}}

# ── the prints ──
NEXT = {1: "Q2 FY{} print (July)", 2: "Q3 FY{} print (October)", 3: "Q4 FY{} print (January)", 4: "Q1 FY{} print (April)"}
IS_, BS = r"(?i:consolidated statements of income) ", r"(?i:consolidated balance sheets) "
NOGAAP = r"Non-GAAP Reconciliation"
END = {"Q2 FY07": "2007-06-30", "Q3 FY07": "2007-09-30", "Q4 FY07": "2007-12-31", "Q1 FY08": "2008-03-31", "Q2 FY08": "2008-06-30", "Q3 FY08": "2008-09-30",
       "Q4 FY08": "2008-12-31", "Q1 FY09": "2009-03-31", "Q2 FY09": "2009-06-30", "Q3 FY09": "2009-09-30"}
MON = {3: r"(?:March|Mar\.) 31, ", 6: r"June 30, ", 9: r"(?:September|Sept\.) 30, ", 12: r"(?:December|Dec\.) 31, "}
Q, PR = {}, []


def lines(s, i, n):
    """Column i of a release's statement and balance sheet (n columns; the balance sheet has three)."""
    v = {x: k(s, lab, n, after=IS_)[i] for x, lab in (("sales", REV_L), ("cor", COR_L), ("gp", "Gross profit"), ("rd", RD_L), ("sga", SG_L), ("oi", GP_OI))}
    v["restr"] = k(s, "Restructuring expense", n, after=IS_)[i] if re.search(r"Restructuring expense \| ", load(s)) else 0
    cont = re.search(r"Diluted earnings per common share: Income from continuing operations", load(s))
    v["eps"] = nums(s, "Diluted earnings per common share: Income from continuing operations" if cont else "Diluted", n, after=IS_)[i]
    v["shares"] = k(s, "Diluted", n, after=IS_, nth=0 if cont else 1)[i]
    assert v["sales"] - v["cor"] == v["gp"] and v["gp"] - v["rd"] - v["sga"] - v["restr"] == v["oi"], (s, i, v)
    if i < 3:
        v["inv"] = k(s, "Inventories", 3, after=BS)[i]
    return v


def add_print(q, sid, order, orders, segments, quote, note=None, spend=None):
    """One release. order: the place of (this quarter, the year-ago quarter, the quarter before) in its columns."""
    n, y = int(q[1]), 2000 + int(q[-2:])
    s = sid
    cols = 5 if n == 4 else 3
    # the header row names the three quarters in that order
    dates = [None] * 3
    e = dt.date.fromisoformat(END[q])
    pm = (e.month - 4) % 12 + 1
    for i, (mo, yr) in zip(order, ((e.month, y), (e.month, y - 1), (pm, y - (pm == 12)))):
        dates[i] = MON[mo] + str(yr)
    if s != "TI31":
        assert re.search(IS_ + r".{0,140}?" + r" \| ".join(dates), load(s)), (q, dates)
    else:                       # the header is split over two rows
        need(s, "Dec. 31, | Dec. 31, | Sept. 30, | Dec. 31, | Dec. 31, 2008 | 2007 | 2008 | 2008 | 2007")
    me, old, prev = (lines(s, i, cols) for i in order)
    for lab, col in ((f"Q{n} FY{(y - 1) % 100:02d}", old), (f"Q{(n - 2) % 4 + 1} FY{(y - (n == 1)) % 100:02d}", prev)):
        if lab in Q:            # the year-ago and prior-quarter columns equal those quarters' own releases
            diff = {x: (Q[lab][x], col[x]) for x in col if Q[lab][x] != col[x]}
            known = {("TI31", "Q4 FY07"): {"cor", "gp", "rd", "restr"}, ("TI35", "Q4 FY08"): {"shares"}, ("TI35", "Q1 FY08"): {"shares"}, ("TI37", "Q2 FY08"): {"shares"},
                     ("TI40", "Q3 FY08"): {"shares"}}.get((s, lab), set())      # restructuring on its own line; diluted shares under the 2009 rule on participating awards
            assert set(diff) <= known, (q, lab, diff)
    oi_adj, eps_adj = me["oi"], me["eps"]
    if re.search(NOGAAP, load(s)):
        a = NOGAAP + ".*?" if s == "TI31" else NOGAAP
        oi_adj = k(s, "Operating profit excluding restructuring charges", 1, after=NOGAAP)[0]
        eps_adj = nums(s, r"Diluted earnings per (?:common )?share excluding (?:the impact of )?restructuring charges", 1, after=NOGAAP)[0]
        assert oi_adj == me["oi"] + me["restr"], (q, "bridge")
        p_ = nums(s, r"Operating profit percentage of revenue excluding restructuring charges", 1, after=NOGAAP)[0]
        assert abs(p_ - oi_adj / me["sales"] * 100) < 0.065, (q, p_)
    pr = lambda lab: nums(s, lab, 1, after="Percentage of revenue:")[0]
    assert abs(pr("Gross profit") - me["gp"] / me["sales"] * 100) < 0.065 and abs(pr("Operating profit") - me["oi"] / me["sales"] * 100) < 0.065, q
    me.update(source=s, eps_adj=eps_adj, oi_adj=oi_adj)
    Q[q] = me
    raw = dict(sales_m=me["sales"], sales_prior_m=old["sales"], sales_prev_q_m=prev["sales"], gross_profit_m=me["gp"], gross_profit_prior_m=old["gp"],
               op_income_m=me["oi"], op_income_prior_m=old["oi"], op_adj_m=oi_adj, op_adj_prior_m=old["oi"], rd_m=me["rd"], rd_prior_m=old["rd"],
               sga_m=me["sga"], sga_prior_m=old["sga"], inventory_m=me["inv"], inventory_prior_m=old["inv"])
    cash = [k(s, x, 3, after=BS)[order[0]] for x in ("Cash and cash equivalents", "Short-term investments")]
    t = load(s)[re.search(BS, load(s)).end():][:4000]
    debt = [num(m) for m in re.findall(rf"(?:Loans payable and current portion of long-term debt|Current portion of long-term debt|Long-term debt) \| ({NUM})", t)]
    assert not any(debt), (q, debt)
    od = need(s, orders)
    amount = float(re.search(r"\$([\d.]+) billion", od)[1])
    t_ = dt.datetime.fromisoformat(ACC[SRC[s][0]][1].replace("Z", "+00:00")).astimezone(ET)
    assert t_.hour >= 16, (s, "not after the close")
    ox, ox0 = me["rd"] + me["sga"], old["rd"] + old["sga"]
    gm, gm0, om, om0 = me["gp"] / me["sales"] * 100, old["gp"] / old["sales"] * 100, oi_adj / me["sales"] * 100, old["oi"] / old["sales"] * 100
    g = pct(old["sales"], me["sales"])
    adj = oi_adj != me["oi"]
    p = {"quarter": q, "fy": y, "q": n, "published": PUB[s], "source": s, "release": f"{t_:%b} {t_.day}",
         "release_time": f"after the close on {t_:%b} {t_.day}: 8-K accepted {t_:%Y-%m-%d %H:%M} ET; public before the open of the next trading day", "period_end": END[q],
         "raw": raw, "extra_sources": [],
         "sales_b": round(me["sales"] / 1e3, 4), "sales_pct": r1(g), "seq_pct": r1(pct(prev["sales"], me["sales"])),
         "gross_margin": round(gm + 0.0, 2), "gross_margin_bp": r1((gm - gm0) * 100), "op_margin": round(om + 0.0, 2), "op_margin_bp": r1((om - om0) * 100),
         "opex_pct": r1(pct(ox0, ox)), "opex_gap_pp": r1(pct(ox0, ox) - g), "inventory_b": round(me["inv"] / 1e3, 4), "inventory_pct": r1(pct(old["inv"], me["inv"])),
         "inventory_gap_pp": r1(pct(old["inv"], me["inv"]) - g), "inventory_note": f"inventories {mil(me['inv'])} against {mil(old['inv'])} a year earlier",
         "eps_q": eps_adj, "eps_gaap": me["eps"], "eps_q_prior": old["eps"],
         "eps_note": f"diluted EPS from continuing operations {usd(me['eps'])}" + (f", {usd(eps_adj)} without restructuring charges" if adj else "") + f", against {usd(old['eps'])} a year earlier",
         "margin_note": (f"the operating margin is the company's own without restructuring charges ({mil(me['restr'])}); as reported it is {me['oi'] / me['sales'] * 100:.1f}%" if adj else
                         "margins as reported") + (f", restructuring charges of {mil(me['restr'])} included" if me["restr"] and not adj else ""),
         "sales_note": f"{mil(me['sales'])} against {mil(old['sales'])} a year earlier and {mil(prev['sales'])} the quarter before",
         "diluted_shares_m": float(me["shares"]), "shares_note": None, "cash_text": f"cash and short-term investments of {mil(sum(cash))}", "debt_note": "no loans or long-term debt",
         "activity_note": f"orders: '{od}', {amount / (me['sales'] / 1e3):.2f} times the quarter's revenue; {segments}",
         "next_print": NEXT[n].format(f"{(y + (n == 4)) % 100:02d}"), "cash_return_text": None, "note": f"'{need(s, note)}'" if note else None, "outlook": need(s, quote)}
    PR.append(p)
    return p


def lines_of(s, date_cols=2):
    """Revenue by product line, this quarter against the year-ago one, from the release's table; the four lines add to revenue."""
    out, tot = [], [0, 0]
    for x in ("Analog", "Embedded Processing", "Wireless", "Other"):
        m = re.search(rf"{x}: \| ([\d,]+) \| ([\d,]+) \| -?\d+%|{x}: Revenue \| ([\d,]+) \| ([\d,]+) \| -?\d+%|{x}: Revenue Operating profit(?: \(loss\))? \| \$ \$ \| ([\d,]+) \(?\d+\)? \| \$ \$ \| ([\d,]+) \(?\d+\)? \| ", load(s))
        assert m, (s, x)
        check(s, m[0])
        a, b = (int(z.replace(",", "")) for z in m.groups() if z)
        out.append(f"{x} {mil(a)} against {mil(b)}")
        tot = [tot[0] + a, tot[1] + b]
    return "revenue by product line: " + ", ".join(out), tot


Q["Q4 FY06"] = dict(lines("TI12", 0, 5), source="TI12")
Q["Q1 FY07"] = dict(lines("TI13", 0, 3), source="TI13")
A, B_ = (0, 2, 1), (0, 1, 2)           # the columns to April 2008: this quarter, the quarter before, a year ago; from July 2008: a year ago second
qt = lambda s, x: f"'{need(s, x)}'"
add_print("Q2 FY07", "TI15", A, re.search(r"TI orders were \$[\d.]+ billion", load("TI15"))[0], "", "TI intends to provide a mid-quarter update to its financial outlook")
add_print("Q3 FY07", "TI17", A, "TI orders were $3.55 billion", qt("TI17", "Analog product revenue of $1.40 billion was up 10 percent from the prior quarter"),
          "Strong growth in analog was at the core of our performance in the third quarter", note="a gain of $39 million on the sale of TI’s DSL product line that is included in cost of revenue")
add_print("Q4 FY07", "TI19", A, "Orders were $3.48 billion", qt("TI19", "This growth was led by demand for TI’s digital signal processors and high-performance analog products, which were up 12 percent each"),
          "This was the first year-over-year gain in four quarters", note="EPS in the year-ago quarter included a $0.05 tax benefit from the reinstatement of the federal R&D tax credit")
add_print("Q1 FY08", "TI23", A, "Orders were $3.32 billion", qt("TI23", "Compared with the fourth quarter, TI revenue declined 8 percent primarily due to weaker sales into cell phones, especially high-end cell phones"),
          "Given uncertainty in the near-term economy, we have become more conservative with our outlook for the second quarter", note="Earnings per share (EPS) were $0.49 and included a discrete tax benefit of $0.06")
for q, s, od, quote, note in (
        ("Q2 FY08", "TI25", "Orders were $3.46 billion", "Demand slowed unexpectedly in June primarily because distributors reduced inventory levels and did not replenish them late in the quarter",
         "Inventory increased in the quarter to above the company’s desired levels"),
        ("Q3 FY08", "TI28", "Orders were $3.23 billion", "Our outlook for the fourth quarter is for revenue to decline substantially based on weak order trends over the past few months",
         "Income includes a $34 million discrete tax benefit primarily due to adjustments identified through the completion of prior years’ tax returns"),
        ("Q4 FY08", "TI31", "Orders were $1.86 billion", "We are not counting on a near-term economic rebound for improvement",
         "Net income includes a $67 million tax benefit from the reinstatement of the federal research tax credit"),
        ("Q1 FY09", "TI35", "Orders were $2.19 billion", "Demand for our products has begun to stabilize after sharp drops in the past two quarters", "We reduced our own inventory by $277 million"),
        ("Q2 FY09", "TI37", "Orders were $2.80 billion", "After sharp inventory corrections in our markets during the prior two quarters, our revenue levels are beginning to more closely reflect end demand", None),
        ("Q3 FY09", "TI40", "Orders were $3.11 billion", "We are encouraged with the strong sequential increase in demand for our products over the past two quarters", None)):
    seg, tot = lines_of(s)
    p = add_print(q, s, B_, od, seg, quote, note=note)
    assert tot == [p["raw"]["sales_m"], p["raw"]["sales_prior_m"]], (q, tot)

# ── full years: the vintages and the Q4 releases ──
VSRC = {2006: ("TI10", "TI11"), 2007: ("TI20", "TI21"), 2008: ("TI32", "TI33")}
EPS5, SH5 = r"Diluted income(?: \(loss\))? from continuing operations per common share", r"Average common and dilutive potential common shares outstanding(?: during year)?, in thousands(?: \(a\))?"
SEL5, IS = {}, {}
for y, (s, _) in VSRC.items():
    e, rv, sh = nums(s, EPS5, 5, after=SEL), k(s, REV_L, 5, after=SEL), k(s, SH5, 5, after=SEL)
    SEL5[s] = {y - i: (e[i], rv[i], sh[i] / 1000) for i in range(5)}
    v, _r = statement(s, after=IS_ if s != "TI32" else None)
    pt = k(s, r"Income from continuing operations before income taxes", 3)[0]
    tx, ni = k(s, "Provision for income taxes", 3)[0], k(s, "Income from continuing operations", 3)[0]
    ocf, cx = k(s, "Net cash provided by operating activities of continuing operations", 3)[0], -k(s, "Additions to property, plant and equipment", 3)[0]
    IS[y] = dict(rev=v["rev"][0], revp=v["rev"][1], gp=v["rev"][0] - v["cor"][0], oi=v["oi"][0], pt=pt, tax=tx, ni=ni, ocf=ocf, capex=cx)
    assert pt - tx == ni and v["rev"][0] == rv[0] and abs(ni / SEL5[s][y][2] - e[0]) < 0.0051, (y, IS[y], e)
FYA = {}
for s, y in (("TI19", 2007), ("TI31", 2008)):
    x = lines(s, 3, 5)
    pt, tx = k(s, "Income from continuing operations before income taxes", 5, after=IS_)[3], k(s, r"Provision(?: \(benefit\))? for income taxes", 5, after=IS_)[3]
    x.update(pt=pt, tax=tx, revp=k(s, REV_L, 5, after=IS_)[4])
    assert (x["sales"], x["revp"], x["gp"], x["oi"], pt, tx) == tuple(IS[y][z] for z in ("rev", "revp", "gp", "oi", "pt", "tax")), (y, x, IS[y])
    assert x["eps"] == SEL5[VSRC[y][0]][y][0] and round(SEL5[VSRC[y][0]][y][2]) == x["shares"], (y, x)
    for z in ("sales", "oi", "gp", "rd", "sga"):       # the quarters add to the year (2007's restructuring moved to its own line in January 2009)
        if y == 2008:
            assert sum(Q[f"Q{i} FY08"][z] for i in (1, 2, 3, 4)) == x[z], (y, z)
        else:
            assert sum(Q[f"Q{i} FY07"][z] for i in (1, 2, 3, 4)) - x[z] in (-2, -1, 0, 1, 2), (y, z)      # rounding
    FYA[y] = x
need("TI31", "Excluding restructuring charges of $254 million, TI’s operating profit was $2.69 billion in 2008, or 21.5 percent of revenue")


def fya(y, s):
    x = FYA[y]
    src = f"Q4 FY{y % 100:02d} release"
    f = f"FY{y % 100:02d}"
    return {"fy": y, "fy_label": f, "eps_normalized": x["eps"], "revenue_usd_b": round(x["sales"] / 1e3, 6), "diluted_shares_m": float(x["shares"]),
            "normalization_note": f"{f} {usd(x['eps'])} from continuing operations ({src})" + (", restructuring charges of $254M included: no figure for the year's EPS without them is published" if y == 2008 else ""),
            "op_margin": margin(x["oi"], x["sales"]), "op_margin_note": f"{f} operating profit {mil(x['oi'])} / revenue {mil(x['sales'])} ({src})",
            "pretax_margin": margin(x["pt"], x["sales"]), "pretax_margin_note": f"{f} income from continuing operations before income taxes {mil(x['pt'])} / revenue {mil(x['sales'])} ({src})",
            "gross_margin": margin(x["gp"], x["sales"]), "sales_growth": r1(pct(x["revp"], x["sales"])), "tax_rate": round(x["tax"] / x["pt"], 4),
            "tax_note": f"{f} provision for income taxes {mil(x['tax'])} / pre-tax {mil(x['pt'])}"}


for p in PR:
    if p["quarter"] in ("Q4 FY07", "Q4 FY08"):
        p["fy_actual"] = fya(p["fy"], p["source"])

# the years before the history: 2001 and 2002 were losses; 2003 passes the one-off test
L02 = SEL5["TI10"][2002][0]
L01 = nums("TI9", r"Diluted earnings \(loss\) per common share", 5, after=SEL)[4]
assert (L02, L01) == (-0.27, -0.12)
MIC = need("TI7", "Earnings per share for the year were $0.68, including a $0.20 per share contribution from the sale of Micron common stock")
need("TI6", "Write-down of Micron common stock | 638")
NOCO = ("the filings give a pro forma figure for single quarters only, and it also leaves out the amortization of acquisitions, which recurs")
CYC = {2006: (("TI11", "The semiconductor market has historically been cyclical and subject to significant and often rapid increases and decreases in product demand"),),
       2007: (("TI21", "The semiconductor market historically has been cyclical and subject to significant and often rapid increases and decreases in product demand"),
              ("TI20", "Our Semiconductor segment can be affected by cyclical upturns and downturns characteristic of our markets, which sometimes cause wide swings in growth rates from year to year")),
       2008: (("TI33", "The semiconductor market historically has been cyclical and subject to significant and often rapid increases and decreases in product demand"),)}
HEAD = "Cyclicality in the Semiconductor Market May Affect Our Performance"
BIZ = {2006: "We were the world’s third largest semiconductor company in 2006 as measured by revenue", 2007: "We were the world’s fourth largest semiconductor company in 2007 as measured by revenue",
       2008: "We were the world’s fourth largest semiconductor company in 2008 as measured by revenue"}
COMP = {2006: "In each of our product categories, we face significant competition", 2007: "In each of our product categories, we face significant competition",
        2008: "We expect Analog and Embedded Processing to be our primary growth engines in the years ahead"}
DIVQ = {2006: ("TI10", "In the third quarter of 2006, the board of directors increased our quarterly cash dividend (to $0.04 per share), and, on October 19, 2006, declared a dividend at the new quarterly rate", 0.04),
        2007: ("TI20", "The quarterly cash dividend rate was increased to $0.10 per share beginning with the dividend declared on October 18, 2007", 0.10),
        2008: ("TI32", "as well as an increase (to $0.11 per share) in the fourth quarter of 2008", 0.11)}
AUTH = {2006: "An additional authorization from our board of directors to purchase up to $5 billion of additional shares of TI common stock was announced on September 21, 2006",
        2007: "A further authorization from our board of directors to purchase up to $5 billion of additional shares of TI common stock was announced on September 21, 2007",
        2008: "All purchases during the quarter were made under the authorization from our board of directors to purchase up to $5 billion of additional shares of TI common stock announced on September 21, 2007"}
LEFT = {2006: ("5,494,636,909", "$5.49 billion"), 2007: ("5,573 million", "$5.57 billion"), 2008: ("$3.55 billion", "$3.55 billion")}
SEGS = {2006: (("Semiconductor", "Education Technology"), "2006 | 13,730 | 525 | — | 14,255", "2005 | 11,829 | 506 | — | 12,335"),
        2007: (("Semiconductor", "Education Technology"), "2007 | 13,309 | 526 | — | 13,835", "2006 | 13,730 | 525 | — | 14,255"),
        2008: (("Analog", "Embedded Processing", "Wireless", "Other"), "2008 | 4,857 | 1,631 | 3,383 | 2,630 | 12,501", "2007 | 4,927 | 1,588 | 4,195 | 3,125 | 13,835")}
KNOWN = {2006: "", 2007: "", 2008: ", restructuring charges of $254M included in FY08"}
VINT = []
for y, (s, s2) in VSRC.items():
    doc = f"FY{y} 10-K"
    known = [VSRC[z][0] for z in VSRC if z <= y]
    eps, rev, sh, es = {}, {}, {}, {}
    for yy in range(2003, y + 1):
        o = next(x for x in reversed(known) if yy in SEL5[x])
        eps[str(yy)], rev[str(yy)], sh[str(yy)], es[str(yy)] = SEL5[o][yy][0], round(SEL5[o][yy][1] / 1e3, 6), SEL5[o][yy][2], o
    x = IS[y]
    names, now, old = SEGS[y]
    a, b = ([int(z.replace(",", "")) for z in need(s, r).split(" | ")[1:] if z != "—"] for r in (now, old))
    assert sum(a[:-1]) == a[-1] == x["rev"] and sum(b[:-1]) == b[-1] == x["revp"], (y, a, b)
    dsid, dq, rate = DIVQ[y]
    for sid, q_ in [(s2, BIZ[y]), (s2, HEAD), (s2, COMP[y]), (dsid, dq), (s2, AUTH[y]), (s2, LEFT[y][0]), *CYC[y]]:
        need(sid, q_)
    need(s2, "Common Stock, par value $1.00 | New York Stock Exchange")
    used = list(dict.fromkeys([s, s2] + [es[z] for z in es] + ["TI10", "TI9", "TI7"]))
    pay = f"dividend of ${rate:.2f} a quarter: '{dq}' ({doc})"
    lab = {VSRC[z][0]: f"FY{z} 10-K" for z in VSRC}
    VINT.append({
        "published": PUB[s], "sources": used, "fy_label": f"FY{y % 100:02d}", "kind": "CYCLICAL",
        "why": (f"'{BIZ[y]}'. CYCLICAL on its own words: '{HEAD}'; " + "; ".join(f"'{q_}'" for _, q_ in CYC[y]) + f". '{COMP[y]}' ({doc})"),
        "eps_normalized": eps, "eps_sources": es, "eps_excluded": {},
        "eps_first_excluded": {"2002": f"a loss: {usd(L02)} a diluted share from continuing operations (FY2006 10-K), after $638M written off Micron stock; 2001 was a loss too, {usd(L01)} (FY2005 10-K). No full-year figure without "
                                       f"one-off items was published: {NOCO}. An excluded year that is not the latest takes the years before it (the PFE 2003 and MU FY2003 rule), so the history starts with "
                                       "FY2003 and the P/E window on 2003-01-01"},
        "revenue_usd_b": rev, "revenue_sources": dict(es), "diluted_shares_m": sh, "shares_sources": dict(es),
        "fiscal_year_ends": {str(y): f"{y}-12-31", "2002": "2002-12-31"},
        "normalization": ("diluted EPS from continuing operations under U.S. GAAP, each year from the latest 10-K that reports it: " + ", ".join(f"FY{int(z) % 100:02d} {usd(e)} ({lab[es[z]]})" for z, e in eps.items())
                          + f"; FY03 keeps its gain on Micron stock ('{MIC}', FY2003 10-K, with the business sold in 2006), under half of the year{KNOWN[y]}"),
        "margin_signal_name": "Operating margin change",
        "prev_fy_op_margin": margin(x["oi"], x["rev"]), "prev_fy_op_margin_note": f"FY{y % 100:02d} operating profit {mil(x['oi'])} / revenue {mil(x['rev'])} ({doc})",
        "prev_fy_pretax_margin": margin(x["pt"], x["rev"]), "prev_fy_pretax_margin_note": f"FY{y % 100:02d} income from continuing operations before income taxes {mil(x['pt'])} / revenue {mil(x['rev'])} ({doc})",
        "prev_fy_gross_margin": margin(x["gp"], x["rev"]), "prev_fy_sales_growth": r1(pct(x["revp"], x["rev"])),
        "tax_rate": round(x["tax"] / x["pt"], 4), "tax_note": f"FY{y % 100:02d} provision for income taxes {mil(x['tax'])} / pre-tax {mil(x['pt'])} ({doc})",
        "fcf_b": round((x["ocf"] - x["capex"]) / 1e3, 4), "fcf_label": f"FY{y % 100:02d}",
        "fcf_note": f"net cash provided by operating activities of continuing operations {mil(x['ocf'])} less additions to property, plant and equipment {mil(x['capex'])}",
        "dividend_annual": round(rate * 4, 4), "dividend_note": f"${rate:.2f} a quarter ({doc})",
        "cash_return_text": f"{pay}; on share repurchases: '{AUTH[y]}', {LEFT[y][1]} left at the end of {y} ({doc})",
        "business_line": "analog semiconductors and digital signal processors" if y < 2008 else "analog, embedded processing and wireless semiconductors",
        "groups": [[n, round(v / 1e3, 6), r1(pct(w, v))] for n, v, w in sorted(zip(names, a, b), key=lambda t: -t[1])],
        "groups_basis": f"FY{y % 100:02d} revenue by segment ({doc})", "company": "Texas Instruments Incorporated", "exchange": "NYSE", "symbol": "TXN",
        "pe_window_start": "2003-01-01"})

# ── the outlooks: the next quarter's revenue as a dollar range, in each release and in each mid-quarter update ──
Y07 = "In 2007, TI continues to expect R&D expense of about $2.2 billion and depreciation of about $1.0 billion"
Y08 = "In 2008, TI expects R&D expense of about $2.0 billion, capital expenditures of about $0.9 billion and depreciation of about $1.0 billion"
R = r"Revenue: (?:\| )?\$([\d.]+) [–-] \$?([\d.]+) billion"
GUIDES = []
for q, s, doc, quote, eps, more in (
        ("Q4 FY07", "TI17", "Q3 FY07 release", "Total TI, $3.40 billion to $3.68 billion", "TI expects earnings per share to be in the range of $0.48 to $0.54", Y07),
        ("Q4 FY07", "TI18", "8-K of December 10, 2007", "Total revenue between $3.50 billion and $3.66 billion", "TI expects EPS from continuing operations between $0.50 and $0.54", None),
        ("Q1 FY08", "TI19", "Q4 FY07 release", "Total TI, $3.27 billion to $3.55 billion", "TI expects EPS to be in the range of $0.43 to $0.49", Y08),
        ("Q1 FY08", "TI22", "8-K of March 10, 2008", "Total revenue between $3.21 billion and $3.35 billion", None, None),
        ("Q2 FY08", "TI23", "Q1 FY08 release", "Total TI revenue: | $3.24 - 3.50 billion", "EPS: | $0.42 – 0.48", None),
        ("Q2 FY08", "TI24", "8-K of June 9, 2008", "Total revenue between $3.33 billion and $3.46 billion", None, None),
        ("Q3 FY08", "TI25", "Q2 FY08 release", "Revenue: $3.26 – 3.54 billion", "Earnings per share: $0.41 – 0.47", None),
        ("Q3 FY08", "TI26", "8-K of September 9, 2008", "Revenue: $3.33 – 3.47 billion", None, None),
        ("Q4 FY08", "TI28", "Q3 FY08 release", "Revenue: $2.83 – 3.07 billion", "Earnings per share (EPS): $0.30 – 0.36", "Semiconductor revenue is expected to decline in the range of 10 percent from the third quarter"),
        ("Q4 FY08", "TI30", "8-K of December 8, 2008", "Revenue: $2.30 – 2.50 billion", None, None),
        ("Q1 FY09", "TI31", "Q4 FY08 release", "Revenue: $1.62 – 2.12 billion", "Earnings per share: $0.11 loss - 0.03 profit", "The EPS estimate includes $0.03 per share resulting from $50 million of estimated restructuring charges"),
        ("Q1 FY09", "TI34", "8-K of March 9, 2009", "Revenue: $1.79 – $2.05 billion", None, "The EPS estimate includes $0.04 per share impact resulting from about $80 million of estimated restructuring charges"),
        ("Q2 FY09", "TI35", "Q1 FY09 release", "Revenue: $1.95 – 2.40 billion", "Earnings per share: $0.01 - 0.15", "The EPS estimate includes a negative impact of $0.05 per share resulting from about $100 million of restructuring charges"),
        ("Q2 FY09", "TI36", "8-K of June 8, 2009", "Revenue: $2.30 – $2.50 billion", None, None),
        ("Q3 FY09", "TI37", "Q2 FY09 release", "Revenue: $2.50 – 2.80 billion", "Earnings per share: $0.29 - 0.39", "The EPS estimate includes a negative impact of $0.01 per share resulting from restructuring charges"),
        ("Q3 FY09", "TI38", "8-K of September 9, 2009", "Revenue: $2.73 – $2.87 billion", None, None),
        ("Q4 FY09", "TI40", "Q3 FY09 release", "Revenue: $2.78 – 3.02 billion", "Earnings per share: $0.42 – 0.50", "The EPS estimate includes a negative impact of $0.01 per share resulting from restructuring charges"),
        ("Q4 FY09", "TI42", "8-K of December 8, 2009", "Revenue: $2.90 – $3.02 billion", None, None)):
    t = load(s)
    if norm(quote) not in t:                 # the bullets and dashes differ between releases: print what the filing has
        lo, hi = re.findall(r"\$?([\d.]+)", quote)[:2]
        m = re.search(rf"Revenue: (?:\| )?\$?\s?{re.escape(lo)}\s?[–—-]\s?\$?{re.escape(hi)} billion", t)
        assert m, (s, quote)
        quote = m[0]
    need(s, quote)
    lv = [round(float(z) * 1000) for z in re.findall(r"([\d]\.[\d]{2})", quote)[:2]]
    if eps is None:
        m = re.search(r"(?:EPS|[Ee]arnings per share|TI expects EPS)[^.$]{0,50}\$?(?:0?\.\d\d)[^;·|]{0,24}?\$?0?\.\d\d(?: (?:loss|profit))?", t)
        assert m, (s, "no EPS range")
        eps = m[0]
    need(s, eps)
    if more:
        need(s, more)
    base = Q[f"{q[:2]} FY{int(q[-2:]) - 1:02d}"]
    clean = lambda z: z.replace(" |", "")
    GUIDES.append({"fy": 2000 + int(q[-2:]), "published": PUB[s], "source": s, "doc": doc, "quarter": q, "level_stated": True, "level_m": lv, "prior_label": f"{q[:2]} FY{int(q[-2:]) - 1:02d}",
                   "prior_sales_m": base["sales"], "prior_source": base["source"], "yoy_pct": [r1(pct(base["sales"], z)) for z in lv], "quote": clean(quote),
                   "display": f"'{clean(eps)}'" + (f"; '{more}'" if more else "")})

# ── dividends as declared, and notes ──
DIVIDENDS = [{"published": PUB[s], "source": s, "quarterly": rate, "note": f"${rate:.2f} a quarter: '{need(s, q_)}'"} for s, rate, q_ in (
    ("TI14", 0.08, "On April 18, 2007, we declared a 100 percent increase in our regular quarterly cash dividend on common stock"),
    ("TI19", 0.10, "Cash dividends declared per share of common stock | .10 | .08 | .04"),
    ("TI29", 0.11, "On October 16, 2008, we declared an $0.11 quarterly cash dividend on common stock"),
    ("TI41", 0.12, "On October 15, 2009, we declared a $0.12 quarterly dividend on common stock"))]
NOTES = [
    {"published": PUB["TI16"], "source": "TI16", "topic": "buyback", "text": f"on September 21, 2007 '{need('TI16', 'its Board of Directors has authorized the company to repurchase an additional $5 billion of its common stock')}'"},
    {"published": PUB["TI16"], "source": "TI16", "topic": "dividend", "until": PUB["TI19"], "text": f"an increase is planned, not declared: '{need('TI16', 'TI’s new quarterly dividend rate will be $0.10 per share, resulting in annual dividend payments of $0.40 per share')}'"},
    {"published": PUB["TI27"], "source": "TI27", "topic": "dividend", "until": PUB["TI29"], "text": f"an increase is planned, not declared: '{need('TI27', 'TI’s new quarterly dividend rate will be $0.11 per share, resulting in annual dividend payments of $0.44 per share')}'"},
    {"published": PUB["TI39"], "source": "TI39", "topic": "dividend", "until": PUB["TI41"], "text": f"an increase is planned, not declared: '{need('TI39', 'TI’s new quarterly dividend will be $0.12 per share, resulting in annual dividend payments of $0.48 per common share')}'"}]
for s in ("TI16", "TI27", "TI39"):
    assert re.search("contingent upon formal declaration by the (?:B|b)oard of (?:D|d)irectors", load(s)), s

# ── prices: the annual reports' quarterly ranges against Yahoo's, on the basis each report used ──
AD = prices(adjusted=True)
PROOF = [("TI1", 1997, 4), ("TI3", 1999, 2)] + [(s, y, 1) for s, y in (("TI4", 2000), ("TI5", 2001), ("TI6", 2002), ("TI7", 2003), ("TI8", 2004), ("TI9", 2005), ("TI10", 2006), ("TI20", 2007), ("TI32", 2008))]      # source, last year, later splits
PC = []
for s, y, f in PROOF:
    for yy in (y, y - 1):
        hi = nums(s, rf"{yy}(?: \|)? (?i:high)", 4, after=r"(?i:common stock prices and dividends)")
        lo = nums(s, "Low|LOW", 4, after=r"(?i:common stock prices and dividends).*?" + rf"{yy}(?: \|)? (?i:high)")
        d = []
        for i in range(4):
            ds = [z for z in DAYS if z[:4] == str(yy) and (int(z[5:7]) - 1) // 3 == i]
            if not ds:
                continue
            # some reports give closes and some the day's extremes (that of 2008 calls its 2008 row closing prices, but it holds the extremes)
            c = [(max(AD[z][a_] for z in ds) * f / hi[i] - 1, min(AD[z][b_] for z in ds) * f / lo[i] - 1) for a_, b_ in ((0, 1), (2, 2))]
            d += list(min(c, key=lambda t: max(map(abs, t))))
        PC.append((s, yy, d))
allp = [x for *_, d in PC for x in d]
print(f"price checks: {len(allp)} quarterly highs and lows against the annual reports' ranges; largest difference {max(map(abs, allp)) * 100:.1f}%, over 1%: {sum(abs(x) > 0.01 for x in allp)}")
for s, yy, d in PC:
    print("  ", s, yy, " ".join(f"{x * 100:+.1f}" for x in d))

facts = {
    "_doc": "Dated facts for the TXN retrospectives (Texas Instruments Incorporated). Generated by retro/generators/txn/gen_txn.py from the filings: do not edit by hand (retro/README.md, 'TXN').",
    "ticker": "TXN", "company": "Texas Instruments Incorporated", "sources": SOURCES, "rule_t": RT, "history_vintages": VINT, "prints": PR,
    "guides": GUIDES, "notes": NOTES, "dividends": DIVIDENDS, "events": [], "company_names": [],
    "fiscal_calendar": "the calendar year",
    "price_basis": "closes as traded: the vendor's series with the factors of every split after the day undone; no split falls between the window's first day (2003-01-01) and the last date built"}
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
