#!/usr/bin/env python3
"""
Generate retro/facts/GLW.json (Corning Incorporated, NYSE: GLW, CIK 24741) from the company's SEC filings (retro/README.md, "GLW").

    python3 retro/tools/edgar.py index 24741 DIR
    python3 retro/tools/edgar.py fetch 24741 DIR --from 1996-01-01 --to 2009-12-31 --forms 10-K 10-K405 10-K/A 10-K405/A 10-Q 10-Q/A
    python3 retro/tools/edgar.py fetch 24741 DIR --from 2001-01-01 --to 2009-12-31 --forms 8-K 8-K/A
    python3 -I retro/generators/glw/gen_glw.py DIR        # -> retro/facts/GLW.json, DIR/checklist.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist.json

Every figure is read by its row label from its own filing (nums()), in $ millions as printed, and every quotation is asserted word for word. The
generator asserts: sales less every operating cost line equals operating income in every statement; each year-ago column against that quarter's
own release (known reclassifications are listed); the quarters add to the year; each special-items table bridges to reported EPS; each Q4 release
agrees with the 10-K after it; segments add to net sales; and the quarterly price ranges that the annual reports print agree with Yahoo's.

Dates. A filing counts from its EDGAR acceptance (UTC, converted to ET): before the 16:00 close, that day; after it, the next trading day. EDGAR
gives no time before May 2002.

Prices. Yahoo's series is adjusted for the 3-for-1 split of October 2000, which lies before the P/E window (from 2006), so no per-share figure in
the sheet needs a factor; the older printed price ranges are compared on the basis each filing used.

Extending: append the later filings to SRC, PRINTS, GUIDES, NOTES, DIVIDENDS, FX and VSRC, and keep every earlier entry as it is. A sentence in a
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

OUT = os.path.join(ROOT, "retro", "facts", "GLW.json")
DIR = sys.argv[1]
ET = ZoneInfo("America/New_York")
ACC = {r[3]: r for r in json.load(open(os.path.join(DIR, "allrows.json")))}
norm = lambda s: re.sub(r"\s+", " ", s.replace("\xad", "")).strip()

# ── sources: accession, folder, document pattern, title, what it supports ──
K10, K10A, K405, TQ, REL, EX = ("tenk", "10-K__*"), ("tenk", "10-K_A__*"), ("tenk", "10-K405__*"), ("tenq", "10-Q__*"), ("eightk", "8-K__*"), ("eightk", "EX-99*__*")
SRC = {
    "GL1": ("0000950146-98-001184", ("tenk", "10-K_A__1"), "1997 Form 10-K/A", "rule T: 1997 year-end inventories"),
    "GL2": ("0000950146-99-000306", K10, "1998 Form 10-K", "rule T: 1997 sales, costs and operating income, 1998 inventories"),
    "GL3": ("0000912057-00-016683", K10A, "1999 Form 10-K/A, amendment no. 2", "rule T: 1998 sales, costs and operating income, 1999 inventories"),
    "GL4": ("0000912057-01-503245", K405, "2000 Form 10-K405", "rule T: 1999 sales, costs and operating income, 2000 inventories"),
    "GL5": ("0000024741-02-000017", K10A, "2001 Form 10-K/A", "rule T: 2000 sales, costs and operating income, 2001 inventories"),
    "GL6": ("0000024741-03-000009", K10, "2002 Form 10-K", "rule T: 2001 sales, costs and operating income, 2002 inventories"),
    "GL7": ("0000024741-04-000158", K10, "2003 Form 10-K", "rule T: 2002 sales, costs and operating income, 2003 inventories"),
    "GL8": ("0000024741-05-000121", K10, "2004 Form 10-K", "rule T: 2003 sales, costs and operating income, 2004 inventories"),
    "GL9": ("0000024741-06-000223", K10A, "2005 Form 10-K/A, restated", "rule T: 2004 sales, costs and operating income, 2005 inventories; the loss of 2001"),
    "GL10": ("0000024741-06-000256", REL, "Q2 2006 results (8-K)", "inventories at June 30, 2006"),
    "GL11": ("0000024741-06-000338", REL, "Q3 2006 results (8-K)", "inventories at September 30, 2006"),
    "GL12": ("0000024741-07-000082", REL, "Q4 and full-year 2006 results (8-K)", "Q4 2006 sales, the year-ago base of the Q4 2007 guides; the special items of 2005 and 2006"),
    "GL13": ("0001206774-07-000512", K10, "2006 Form 10-K", "the 2006 history vintage; rule T: 2005-2006; the losses of 2002-2004"),
    "GL14": ("0000024741-07-000256", REL, "Q1 2007 results (8-K)", "Q1 2007 sales, the year-ago base of the Q1 2008 guide"),
    "GL15": ("0001299933-07-004254", EX, "Form 8-K of July 19, 2007, press release", "the quarterly dividend of $0.05 declared and $500 million of repurchases approved"),
    "GL16": ("0000024741-07-000347", REL, "Q2 2007 results (8-K)", "the Q2 2007 print"),
    "GL17": ("0000024741-07-000429", REL, "Q3 2007 results (8-K)", "the Q3 2007 print and the Q4 2007 outlook"),
    "GL18": ("0001299933-07-006629", EX, "Form 8-K of November 13, 2007, press release", "the raised Q4 2007 outlook"),
    "GL19": ("0000024741-08-000047", REL, "Q4 and full-year 2007 results (8-K)", "the Q4 2007 print, the 2007 figures and the Q1 2008 outlook"),
    "GL20": ("0001193125-08-031868", K10, "2007 Form 10-K", "the 2007 history vintage"),
    "GL21": ("0000024741-08-000154", REL, "Form 8-K of March 31, 2008", "2006 and 2007 by segment under the reporting structure of January 1, 2008"),
    "GL22": ("0000024741-08-000180", REL, "Q1 2008 results (8-K)", "the Q1 2008 print and the Q2 2008 outlook"),
    "GL23": ("0000024741-08-000246", REL, "Q2 2008 results (8-K)", "the Q2 2008 print, the Q3 2008 outlook and a further $1 billion of repurchases authorized"),
    "GL24": ("0000024741-08-000257", REL, "Q3 2008 results (8-K)", "the Q3 2008 print and the Q4 2008 outlook"),
    "GL25": ("0000024741-09-000003", REL, "Q4 and full-year 2008 results (8-K)", "the Q4 2008 print, the 2008 figures and their special items"),
    "GL26": ("0001193125-09-035649", K10, "2008 Form 10-K", "the 2008 history vintage"),
    "GL27": ("0000024741-09-000007", REL, "Q1 2009 results (8-K)", "the Q1 2009 print"),
    "GL28": ("0000024741-09-000009", TQ, "Q1 2009 Form 10-Q", "the currency effect in Q1 2009 sales"),
    "GL29": ("0000024741-09-000024", REL, "Q2 2009 results (8-K)", "the Q2 2009 print"),
    "GL30": ("0000024741-09-000027", TQ, "Q2 2009 Form 10-Q", "the currency effect in Q2 2009 sales"),
    "GL31": ("0000024741-09-000036", REL, "Q3 2009 results (8-K)", "the Q3 2009 print"),
    "GL32": ("0000024741-09-000043", TQ, "Q3 2009 Form 10-Q", "the currency effect in Q3 2009 sales"),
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


def sentence(sid, pat):
    """The first sentence of the filing that matches the pattern, from its own first word (so the choice of sentence is mechanical)."""
    m = re.search(pat, load(sid))
    assert m, (sid, "no sentence", pat)
    return check(sid, m[0])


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
    c = retro_tool.chart("GLW")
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
SOURCES, WHEN = {}, {}
for sid, (acc, doc, title, supports) in SRC.items():
    r = ACC[acc]
    if re.search(r"T0[45]:00:00", r[1]):
        day, how = r[0], "EDGAR filing date (no acceptance time before May 2002)"
    else:
        t = WHEN[sid] = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
        day, how = t.date().isoformat(), f"accepted {t:%Y-%m-%d %H:%M} ET"
        if t.hour >= 16:
            day = min(d for d in DAYS if d > day)
            how += ", after the close: counted from the next trading day"
        else:
            how += ", before the open" if (t.hour, t.minute) < (9, 30) else ", before the close"
            assert day in PX, (sid, day, "not a trading day")
    base = f"https://www.sec.gov/Archives/edgar/data/24741/{acc.replace('-', '')}/"
    SOURCES[sid] = {"published": day, "filed": how, "title": f"Corning Incorporated, {title} (accession {acc})",
                    "url": base + (r[4] or f"{acc}.txt"), "supports": supports}
PUB = {s: v["published"] for s, v in SOURCES.items()}
assert max(PUB.values()) <= "2009-12-31"
pct = lambda a, b: (b / a - 1) * 100
r1 = lambda x: round(x + 0.0, 1)
usd = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"
mil = lambda v: f"${v:,.0f}M" if v >= 0 else f"$({-v:,.0f})M"
margin = lambda a, b: round(a / b * 100 + 0.0, 2)

# ── rule T: the ten fiscal years 1997-2006, each change from the latest annual report public on 2008-01-04 that reports both years ──
# operating income: the filings print the line from the 2001 report on. For 1996-1999 it is built from the statement in that report's layout: sales
# less cost of sales, SG&A, RD&E, the amortization of intangibles where shown, and impairment, restructuring and acquisition charges
SGA_, RDE_ = r"Selling, general and administrative expenses?", r"Research(?:, development and engineering| and development) expenses"
LINES = {"rev": r"Net sales", "cor": r"Cost of sales(?: \(Note \d+\))?", "sga": SGA_, "rde": RDE_,
         "amort": r"Amortization of purchased intangibles(?:,? including goodwill)?(?: \(Note \d+\))?", "restr": r"(?:Provision for impairment and restructuring|Provision for restructuring|Impairment and restructuring charges|"
         r"Restructuring, impairment and other charges(?: and \(?credits\)?)?)(?: \(Notes? [\d, and]+\))?", "gw": r"Amortization of goodwill(?: \(Note \d+\))?",
         "acq": r"Acquisition-related charges(?: \(Note \d+\))?", "asb": r"Asbestos (?:settlement|litigation \(credit\) charge)(?: \(Note \d+\))?"}
OI_ = r"Operating (?:\(loss\) income|income \(loss\)|income|loss)"
# the statement each change comes from, and the column of the later year
THREE = {1997: ("GL2", 1), 1998: ("GL3", 1), 1999: ("GL4", 1), 2000: ("GL5", 1), 2001: ("GL6", 1), 2002: ("GL7", 1), 2003: ("GL8", 1), 2004: ("GL9", 1), 2005: ("GL13", 1), 2006: ("GL13", 0)}
OWN = dict(zip(range(1997, 2007), ("GL1", "GL2", "GL3", "GL4", "GL5", "GL6", "GL7", "GL8", "GL9", "GL13")))
# rows with an empty cell, as each filing prints them: (the row in words, its three columns)
GAPS = {("GL2", "restr"): ("Provision for restructuring 84.6", (84.6, 0, 0)), ("GL3", "restr"): ("Provision for impairment and restructuring 1.4 84.6", (1.4, 84.6, 0)),
        ("GL4", "restr"): ("Provision for impairment and restructuring | 1.4 | 84.6", (0, 1.4, 84.6)), ("GL4", "acq"): ("Acquisition-related charges | 462.6", (462.6, 0, 0)),
        ("GL5", "restr"): ("Impairment and restructuring charges 5,725 1", (5725, 0, 1)), ("GL5", "acq"): ("Acquisition-related charges 463", (0, 463, 0)),
        ("GL6", "gw"): ("Amortization of goodwill (Note 1) 363 216", (0, 363, 216)), ("GL6", "acq"): ("Acquisition-related charges (Note 21) 463", (0, 0, 463)),
        ("GL6", "restr"): ("Restructuring, impairment and other charges (Notes 4, 5 and 6) 2,080 5,717", (2080, 5717, 0)), ("GL7", "gw"): ("Amortization of goodwill (Note 1) 363", (0, 0, 363)),
        ("GL7", "asb"): ("Asbestos settlement (Note 10) 413", (413, 0, 0)), ("GL8", "asb"): ("Asbestos settlement (Note 7) 33 413", (33, 413, 0))}
RAW = {x: {} for x in ("revenue", "gross_margin", "opex_gap", "inventory_gap", "op_margin")}


def start_of_statement(s):
    """The place of the statement itself: the first row of three years' net sales with the cost of sales and SG&A rows close behind."""
    t = load(s)
    for m in re.finditer(rf"Net sales(?:[\s.|$]*{NUM}){{3}}", t):
        if re.search(rf"Cost of sales(?: \(Note \d+\))?(?:[\s.|$]*{NUM}){{3}}.*?{SGA_}[\s.|$]*{NUM}", t[m.end():m.end() + 1500]) and "Year" not in t[m.end():m.end() + 100]:
            return m.start()
    raise AssertionError((s, "no statement"))


def statement(s):
    t, a = load(s), start_of_statement(s)
    end = re.compile(r"(?i:basic (?:and diluted )?\(?(?:loss|earnings))").search(t, a).start()
    TXT[s + "|is"], FILE[s + "|is"] = re.sub(r"\s+", " ", t[a:end]), FILE[s]
    v, rows = {}, {}
    for x, lab in LINES.items():
        if (s, x) in GAPS:
            row, v[x] = GAPS[(s, x)]
            assert re.search(r"[-\s]+".join(map(re.escape, row.split())), TXT[s + "|is"].replace("$", " ")), (s, x, row)
            rows[x] = check(s, row)
            continue
        if not re.search(rf"(?<![\w-]){lab}(?=[\s.|$]*{NUM})", TXT[s + "|is"]):
            v[x] = (0, 0, 0)
            continue
        v[x] = tuple(nums(s + "|is", lab, 3))
        rows[x] = ROWS[(s + "|is", lab)]
    calc = [v["rev"][i] - sum(v[x][i] for x in v if x != "rev") for i in range(3)]
    if re.search(OI_, TXT[s + "|is"]):
        v["oi"] = tuple(nums(s + "|is", OI_, 3))
        rows["oi"] = ROWS[(s + "|is", OI_)]
        assert all(abs(x - y) <= 2 for x, y in zip(calc, v["oi"])), (s, calc, v)       # $ millions, rounded line by line
    else:
        assert s in ("GL2", "GL3", "GL4"), s
        v["oi"] = tuple(round(x, 1) for x in calc)
        rows["oi"] = "derived: no operating income line in this statement"
    return v, rows


ST = {s: statement(s) for s in dict.fromkeys(x[0] for x in THREE.values())}
assert abs(ST["GL4"][0]["oi"][1] - ST["GL5"][0]["oi"][2]) < 1.5 and abs(ST["GL4"][0]["oi"][0] - ST["GL5"][0]["oi"][1]) < 0.6      # the derived 1999 and 2000 figures against the line printed a year later
for y in range(1997, 2007):
    s, j = THREE[y]
    v, w = ST[s]
    p = lambda x: list(v[x][j:j + 2][::-1])
    RAW["revenue"][str(y)] = {"source": s, "revenue_m": p("rev"), "rows": [w["rev"]]}
    RAW["op_margin"][str(y)] = {"source": s, "op_income_m": p("oi"), "revenue_m": p("rev"), "rows": [w["rev"], w["oi"]]}
    RAW["gross_margin"][str(y)] = {"source": s, "cost_m": p("cor"), "revenue_m": p("rev"), "rows": [w["rev"], w["cor"]]}
    RAW["opex_gap"][str(y)] = {"source": s, "rd_m": p("rde"), "sga_m": p("sga"), "revenue_m": p("rev"), "rows": [w["rev"], w["rde"], w["sga"]]}
    s = OWN[y]
    inv = nums(s, r"Inventories(?: \(Note \d+\))?", 2, after=r"(?i:short-term investments[^|]{0,40}?)(?=[\s|$]*[\d,.]+)")[::-1]
    if s != "GL1":
        rv, w = statement(s) if s not in ST else ST[s]
        rv, w = list(rv["rev"][:2][::-1]), w["rev"]
    else:                       # only the sales are read from this statement
        a = start_of_statement(s)
        TXT[s + "|is"], FILE[s + "|is"] = load(s)[a:a + 3000], FILE[s]
        rv, w = nums(s + "|is", "Net sales", 3)[:2][::-1], ROWS[(s + "|is", "Net sales")]
    RAW["inventory_gap"][str(y)] = {"source": s, "inventory_m": inv, "revenue_m": rv, "rows": [w, next(r for (a, b), r in ROWS.items() if a == s and b.startswith("Inventories"))]}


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
    print(kind, vals, RT[kind]["thresholds"])

# ── the prints ──
NEXT = {1: "Q2 FY{} print (July)", 2: "Q3 FY{} print (October)", 3: "Q4 FY{} print (January)", 4: "Q1 FY{} print (April)"}
IS_, BS = r"CONSOLIDATED STATEMENTS OF (?:INCOME|OPERATIONS) \(Unaudited; in millions, except per share amounts\)", r"CONSOLIDATED BALANCE SHEETS \(Unaudited"
END = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
MON = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}
QL = {"sales": "Net sales", "cor": "Cost of sales", "gp": "Gross margin", "sga": SGA_, "rde": RDE_, "oi": OI_,
      "eq": r"Equity in earnings of affiliated companies(?:, net of impairments)?(?: \(Note \d+\))?", "eps": r"Diluted(?: earnings(?: \(loss\))? per common share)?(?: \(Note \d+\))?"}
SPEC = r"Earnings per share \(EPS\) and net income, excluding special items"
Q, PR = {}, []


def lines(s, i, n):
    """Column i of a release's statement of income (n columns: the quarter, the year-ago quarter, the same for the year to date)."""
    v = {x: nums(s, lab, n, after=IS_)[i] for x, lab in QL.items() if x != "eps"}
    v = {x: int(z) for x, z in v.items()}
    v["eps"] = nums(s, QL["eps"], n, after=IS_)[i]
    assert v["sales"] - v["cor"] == v["gp"], (s, i, v)
    return v


def inventory(s):
    return int(nums(s, "Inventories", 1, after=BS)[0])


INV = {"Q2 FY06": inventory("GL10"), "Q3 FY06": inventory("GL11"), "Q4 FY06": inventory("GL12"), "Q1 FY07": inventory("GL14")}
INVS = {"Q2 FY06": "GL10", "Q3 FY06": "GL11", "Q4 FY06": "GL12", "Q1 FY07": "GL14"}
Q["Q4 FY06"], Q["Q1 FY07"] = dict(lines("GL12", 0, 4), source="GL12"), dict(lines("GL14", 0, 2), source="GL14")
# year-ago columns that a later release reclassifies: (source, quarter) -> the lines that move
RECLASS = {("GL27", "Q1 FY08"): {"eq"}, ("GL29", "Q2 FY08"): {"eq"}, ("GL31", "Q3 FY08"): {"eq"}}


def release_day(s):
    t = WHEN[s]
    assert (t.hour, t.minute) < (9, 30), (s, "not before the open")
    return f"{t:%b} {t.day}", f"before the open on {t:%b} {t.day}: 8-K accepted {t:%Y-%m-%d %H:%M} ET"


DISP = r"(?:[A-Z][a-z]+-quarter sales for Corning’s Display Technologies segment|Sales in the Display Technologies segment) were \$[\d,]+ million[^•|]*?\.(?= )"
VOL = r"(?<=\| )Display Technologies[^•|]*?volume[^•|]*?(?:increased|was up|was down)[^•|]*?(?:Ltd\.[^•|]*?)?\.(?= )"


def add_print(q, sid, outlook, volume=None, notes=()):
    n, y, s = int(q[1]), 2000 + int(q[-2:]), sid
    cols = 2 if n == 1 else 4
    need(s, f"{MON[n]}, ")
    ya = f"Q{n} FY{(y - 1) % 100:02d}"
    pq = f"Q{(n - 2) % 4 + 1} FY{(y - (n == 1)) % 100:02d}"
    me, old = lines(s, 0, cols), lines(s, 1, cols)
    if ya in Q:
        diff = {x: (Q[ya][x], old[x]) for x in old if Q[ya][x] != old[x]}
        known = RECLASS.get((s, ya), set())
        if diff:
            print("reclassified:", s, ya, diff)
        assert set(diff) <= known, (q, ya, diff)
    prev = Q[pq] if pq in Q else {"sales": int(nums("GL16", r"Net sales", 1, after=IS_)[0]), "source": s}
    if q == "Q2 FY07":
        prev = Q["Q1 FY07"]
    INV[q], INVS[q] = inventory(s), s
    inv, inv0 = INV[q], INV[ya]
    spec = nums(s, SPEC, 1)[0]
    total = nums(s, r"Total EPS(?: and net (?:income|loss|income \(loss\)))?", 1)[0] if s != "GL17" else me["eps"]
    assert total == me["eps"], (q, total, me["eps"])
    Q[q] = dict(me, source=s, special=spec)
    raw = dict(sales_m=me["sales"], sales_prior_m=old["sales"], sales_prev_q_m=prev["sales"], gross_profit_m=me["gp"], gross_profit_prior_m=old["gp"],
               op_income_m=me["oi"], op_income_prior_m=old["oi"], rd_m=me["rde"], rd_prior_m=old["rde"], sga_m=me["sga"], sga_prior_m=old["sga"], inventory_m=inv, inventory_prior_m=inv0)
    cash = int(nums(s, "Total cash, cash equivalents and short-term investments", 1, after=BS)[0])
    debt = [int(nums(s, x, 1, after=BS)[0]) for x in ("Current portion of long-term debt", "Long-term debt")]
    sh = nums(s, r"Diluted", 1, after=r"Basic \| [\d,]+ \|")[0]
    gm, gm0, om, om0 = (margin(a, b) for a, b in ((me["gp"], me["sales"]), (old["gp"], old["sales"]), (me["oi"], me["sales"]), (old["oi"], old["sales"])))
    f_ = lambda a, b: a / b * 100
    ox, ox0 = me["rde"] + me["sga"], old["rde"] + old["sga"]
    g = pct(old["sales"], me["sales"])
    rel, when = release_day(s)
    clean = lambda z: z.replace(" |", "")
    p = {"quarter": q, "fy": y, "q": n, "published": PUB[s], "source": s, "release": rel, "release_time": when, "period_end": f"{y}-{END[n]}", "raw": raw,
         "extra_sources": [x for x in dict.fromkeys([INVS[ya], prev["source"]]) if x != s],
         "sales_b": round(me["sales"] / 1e3, 4), "sales_pct": r1(g), "seq_pct": r1(pct(prev["sales"], me["sales"])), "gross_margin": gm, "gross_margin_bp": r1((f_(me["gp"], me["sales"]) - f_(old["gp"], old["sales"])) * 100),
         "op_margin": om, "op_margin_bp": r1((f_(me["oi"], me["sales"]) - f_(old["oi"], old["sales"])) * 100), "opex_pct": r1(pct(ox0, ox)), "opex_gap_pp": r1(pct(ox0, ox) - g),
         "inventory_b": round(inv / 1e3, 4), "inventory_pct": r1(pct(inv0, inv)), "inventory_gap_pp": r1(pct(inv0, inv) - g), "inventory_note": f"inventories {mil(inv)} against {mil(inv0)} a year earlier",
         "eps_q": me["eps"], "eps_gaap": me["eps"], "eps_q_prior": old["eps"],
         "eps_note": f"diluted EPS {usd(me['eps'])} against {usd(old['eps'])} a year earlier; the company's figure excluding special items, which also leaves out the asbestos settlement's change in value, is {usd(spec)}",
         "margin_note": f"margins as reported, special charges and credits included; operating income excludes the equity earnings of affiliated companies, {mil(me['eq'])} against {mil(old['eq'])} a year earlier",
         "sales_note": f"{mil(me['sales'])} against {mil(old['sales'])} a year earlier and {mil(prev['sales'])} the quarter before",
         "diluted_shares_m": sh, "shares_note": None, "cash_text": f"cash and short-term investments of {mil(cash)}", "debt_note": f"debt of {mil(sum(debt))}",
         "activity_note": f"'{clean(sentence(s, DISP))}'; '{clean(sentence(s, volume or VOL))}'",
         "next_print": NEXT[n].format(f"{(y + (n == 4)) % 100:02d}"), "cash_return_text": None, "note": "; ".join(f"'{need(s, x)}'" for x in notes) or None, "outlook": need(s, outlook)}
    PR.append(p)
    return p


add_print("Q2 FY07", "GL16", "However, we believe that our third-quarter glass volume will remain strong as the consumer electronics industry gears up for its seasonally heavy retail season later in the year",
          volume=r"Volume increased 20 percent sequentially[^|]*?\.(?= )")
add_print("Q3 FY07", "GL17", "Compared to last year, we expect our fourth-quarter sales to be up about 10% to 13% and our EPS, before special items, to increase 16% to 22%.")
add_print("Q4 FY07", "GL19", "Looking forward, we anticipate the LCD glass supply and demand balance will remain tight throughout the year, absent the impact of any potential downturn in the economy.",
          volume=r"Display Technologies glass volume increased 31% and Samsung Corning Precision Glass Co\.[^|]*?year over year[^|]*?\.(?= )")
add_print("Q1 FY08", "GL22", "Given the strength of LCD TV in the first quarter and our outlook for the remainder of the year, we now expect the global LCD glass market to grow at the upper end of the 25% to 30% range that we provided earlier this year")
add_print("Q2 FY08", "GL23", "We have recently seen some panel makers, primarily in Taiwan, reduce their utilization rates due to what we believe is an inventory build at the set assembly level of the supply chain.",
          notes=("Corning released $2.45 billion of valuation allowances on its U.S. deferred tax assets",))
add_print("Q3 FY08", "GL24", "As a result, we expect our fourth-quarter results to reflect appreciably lower sales as well as increased costs from capacity reductions in several of our businesses")
add_print("Q4 FY08", "GL25", "As a result, sales, gross margin and net income will be sequentially lower.",
          notes=("Planned corporate-wide restructuring actions will result in first-quarter charges in the range of $115 million to $165 million pretax",))
add_print("Q1 FY09", "GL27", "We expect to see significant sequential improvement in the company’s sales, gross margin, and earnings before special items.",
          notes=("Corporate restructuring charges were $165 million pretax and in line with expectations",))
add_print("Q2 FY09", "GL29", "We believe our third-quarter glass shipments will be flat to up slightly, compared to the very strong second-quarter level.")
add_print("Q3 FY09", "GL31", "Corning expects glass volume in its wholly owned display business to be flat to down slightly sequentially this quarter.",
          notes=("Corning completed the acquisition of Axygen Bioscience, Inc. for approximately $410 million",))

# ── the special items: the one-off tests of each year, from the tables of the Q4 releases ──
# a year is out when its listed one-off items exceed its income (reported EPS under half of EPS without them, the AAPL FY2002 test), or when its listed
# one-off benefits exceed its income without them (reported EPS more than double, the AVGO FY2018 mirror); every listed item counts (the BMY and PPG reading)
TESTS = {}
for y, s, nth, gaap in ((2006, "GL12", 1, 1.16), (2005, "GL12", 2, 0.38), (2007, "GL19", 2, 1.34), (2008, "GL25", 3, 3.32)):
    sp, _pt, ni = nums(s, SPEC, 3, nth=nth)
    tot, _pt, nt = nums(s, r"Total EPS and net (?:income|loss)", 3, nth=nth)
    assert tot == gaap, (y, tot)
    TESTS[y] = {"without": sp, "reported": tot, "ratio": round(tot / sp, 3), "ni_without": ni, "ni": nt}
    assert ((tot < sp / 2) or (tot > 2 * sp)) == (y in (2005, 2008)), (y, TESTS[y])
print("one-off tests:", TESTS)
ITEMS08 = {x: nums("GL25", lab, n, after=r"Year Ended December 31, 2008 \(Unaudited; amounts in millions, except per share amounts\)")[-1] for x, lab, n in (
    ("asbestos", r"Asbestos settlement \(a\)", 3), ("restructuring", r"Restructuring, impairment and other charges \(b\)", 3), ("litigation", r"Litigation settlement \(c\)", 3), ("sale", r"Loss on sale of business, net \(d\)", 3),
    ("securities", r"Available-for-sale securities \(e\)", 3), ("allowance", r"Valuation allowance release \(f\)", 2), ("tax", r"Tax revenue settlement \(g\)", 2), ("equity", r"Equity in earnings of affiliated companies \(h\)", 2))}
assert TESTS[2008]["ni_without"] + sum(ITEMS08.values()) in range(5255, 5260), (TESTS[2008], ITEMS08)
BEN08 = ITEMS08["asbestos"] + ITEMS08["allowance"] + ITEMS08["tax"]
assert BEN08 > 5257 - BEN08
# the same with the quarterly marks of the asbestos liability read as recurring: only the $327M of Q1 2008, a change of the settlement's likelihood, stays a one-off
need("GL25", "In 2008, Corning recorded a $327 million reduction to the asbestos liability as a result of the increase in the likelihood of a settlement under the Amended PCC Plan")
assert BEN08 - ITEMS08["asbestos"] + 327 > 5257 - (BEN08 - ITEMS08["asbestos"] + 327)
MARK = need("GL12", "any changes in the estimated fair value of the components of the proposed settlement agreement will be recognized in Corning's quarterly results until the date of the contribution to the settlement trust")

# ── full years: the vintages and the Q4 releases ──
VSRC = {2006: "GL13", 2007: "GL20", 2008: "GL26"}
SEL = r"Selected Financial Data \(Unaudited\) \(In millions, except per share amounts and number of employees\)"
SEL5, IS = {}, {}
for y, s in VSRC.items():
    rv = k(s, "Net sales", 5, after=SEL)
    ep = nums(s, r"Diluted earnings \(loss\) per common share from: Continuing operations", 5, after=SEL)
    sh = nums(s, r"Shares used in computing per share amounts: Basic earnings \(loss\) per common share(?: \| [\d,]+){5} Diluted earnings \(loss\) per common share", 5, after=SEL)
    SEL5[s] = {y - i: (ep[i], rv[i], sh[i]) for i in range(5)}
    v, _r = statement(s) if s not in ST else ST[s]
    z = s + "|is"
    pt = k(z, r"Income (?:\(loss\) )?(?:from continuing operations )?before income taxes", 3)[0]
    tx = -k(z, r"(?:Provision for income taxes|Benefit \(provision\) for income taxes)(?: \(Note \d+\))?", 3)[0]
    eq = k(z, r"Equity in earnings of affiliated companies,? net of impairments(?: \(Note \d+\))?", 3)[0]
    ocf, cx = k(s, "Net cash provided by operating activities", 3)[0], -k(s, "Capital expenditures", 3, after=r"Net cash provided by operating activities")[0]
    IS[y] = dict(rev=int(v["rev"][0]), revp=int(v["rev"][1]), gp=int(v["rev"][0] - v["cor"][0]), oi=int(v["oi"][0]), pt=pt, tax=tx, eq=eq, ni=nums(s, r"Income \(loss\) from continuing operations", 5, after=SEL)[0], ocf=ocf, capex=cx)
    assert v["rev"][0] == rv[0] and abs(IS[y]["ni"] / sh[0] - ep[0]) < 0.0051 and abs(pt - tx + eq - IS[y]["ni"]) <= 12, (y, IS[y], ep)      # minority interests of up to $11M
FYA = {}
for s, y in (("GL19", 2007), ("GL25", 2008)):
    x = lines(s, 2, 4)
    x.update(revp=lines(s, 3, 4)["sales"], pt=k(s, r"(?:\(Loss\) i|I)ncome before income taxes", 4, after=IS_)[2], tax=-k(s, r"Benefit \(provision\) for income taxes(?: \(Note \d+\))?", *((3,) if s == "GL19" else (4,)), after=IS_)[1 if s == "GL19" else 2])      # no tax in Q4 2006: an empty cell
    assert (x["sales"], x["revp"], x["gp"], x["oi"], x["pt"], x["tax"], x["eq"]) == tuple(IS[y][z] for z in ("rev", "revp", "gp", "oi", "pt", "tax", "eq")), (y, x, IS[y])
    assert x["eps"] == SEL5[VSRC[y]][y][0], (y, x)
    x["shares"] = nums(s, "Diluted", 3, after=r"Basic \| [\d,]+ \|")[2]
    assert x["shares"] == SEL5[VSRC[y]][y][2], (y, x["shares"], SEL5[VSRC[y]][y])
    for z in ("sales", "oi", "gp", "rde", "sga", "eq"):
        d = sum(Q[f"Q{i} FY{y % 100:02d}"][z] for i in (1, 2, 3, 4)) - x[z]
        if d:
            print("quarters less year:", y, z, d)
        assert abs(d) <= (60 if z in ("gp", "sga", "rde") else 2), (y, z, d)
    FYA[y] = x

SP08 = ("listed one-off benefits exceed the year's income without them: $3.32 as reported, on a $2,565M release of tax valuation allowances and a $340M asbestos credit, against $1.53 excluding special items (Q4 FY08 release). Reported EPS is more "
        "than double, so the year is distorted (the mirror of the AAPL FY2002 test). The company's figure also leaves out the quarterly change in value of the asbestos settlement, which recurs, so it does not take the year's place")
TAX08 = {"rate": round((IS[2008]["tax"] + ITEMS08["allowance"] + ITEMS08["tax"]) / (IS[2008]["pt"] + IS[2008]["eq"]), 4)}


def check_of(y):
    """The EPS check's margin and tax rate (display only): income before taxes plus equity earnings, over sales."""
    x = IS[y]
    m = margin(x["pt"] + x["eq"], x["rev"])
    if y == 2008:
        t, n = TAX08["rate"], f"FY08 benefit for income taxes {mil(-x['tax'])} without the {mil(ITEMS08['allowance'])} valuation allowance release and the {mil(ITEMS08['tax'])} tax settlement, a provision of {mil(x['tax'] + ITEMS08['allowance'] + ITEMS08['tax'])}"
    else:
        t, n = round(x["tax"] / (x["pt"] + x["eq"]), 4), f"FY{y % 100:02d} provision for income taxes {mil(x['tax'])}"
    return m, f"FY{y % 100:02d} income before income taxes {mil(x['pt'])} plus equity earnings {mil(x['eq'])}, over net sales {mil(x['rev'])}", t, n + f" / income before taxes plus equity earnings {mil(x['pt'] + x['eq'])}"


def fya(y, s):
    x, f = FYA[y], f"FY{y % 100:02d}"
    src = f"Q4 {f} release"
    m, mn, t, tn = check_of(y)
    a = {"fy": y, "fy_label": f, "eps_normalized": x["eps"] if y != 2008 else None, "revenue_usd_b": round(x["sales"] / 1e3, 6), "diluted_shares_m": x["shares"],
         "normalization_note": f"{f} {usd(x['eps'])} ({src})" + (", left out as distorted" if y == 2008 else ""), "op_margin": margin(x["oi"], x["sales"]), "op_margin_note": f"{f} operating income {mil(x['oi'])} / net sales {mil(x['sales'])} ({src})",
         "pretax_margin": m, "pretax_margin_note": f"{mn} ({src})", "gross_margin": margin(x["gp"], x["sales"]), "sales_growth": r1(pct(x["revp"], x["sales"])), "tax_rate": t, "tax_note": tn}
    if y == 2008:
        a["excluded_note"] = SP08
    return a


for p in PR:
    if p["quarter"] in ("Q4 FY07", "Q4 FY08"):
        p["fy_actual"] = fya(p["fy"], p["source"])

LOSS = {y: SEL5["GL13"][y][0] for y in (2002, 2003, 2004)}
assert LOSS == {2002: -1.85, 2003: -0.22, 2004: -1.62}
L01 = nums("GL9", r"Diluted earnings \(loss\) per common share from \(1\): Continuing operations", 5)[4]
assert L01 == -5.93
for s in VSRC.values():
    assert not re.search(r"\bcyclical", load(s), re.I), (s, "the 10-K calls its business cyclical: read it again")
HEAD = {2006: "Corning is a global, technology-based corporation that operates in four reportable business segments: Display Technologies, Telecommunications, Environmental Technologies and Life Sciences.",
        2007: "Corning is a global, technology-based corporation that operates in four reportable business segments: Display Technologies, Telecommunications, Environmental Technologies and Life Sciences.",
        2008: "Corning is a global, technology-based corporation that operates in five reportable business segments: Display Technologies, Telecommunications, Environmental Technologies, Specialty Materials and Life Sciences."}
BIG = {2006: "Corning is the largest worldwide producer of glass substrates for active matrix LCD displays.", 2007: "Corning, including Samsung Corning Precision, is the largest worldwide producer of glass substrates for active matrix LCD displays.",
       2008: "Corning, including Samsung Corning Precision, is the largest worldwide producer of glass substrates for active matrix LCD displays."}
FIB = "Corning is the largest producer of optical fiber and cable products, but faces significant competition due to continued excess capacity in the market place, price pressure and new product innovations."
CUST = {2006: "Corning’s ten largest customers account for about 50% of our sales.", 2007: "Corning’s ten largest customers account for about 50% of our sales.", 2008: "Corning’s ten largest customers account for about 54% of our sales."}
EQS = {2006: "For the year ended December 31, 2006, we recognized $960 million of equity earnings, of which $889 million came from our two largest investments: Dow Corning Corporation (which makes silicone products) and Samsung Corning Precision (which makes liquid crystal display glass).",
       2007: "For the year ended December 31, 2007, we recognized $942 million of equity earnings, of which $927 million came from our two largest investments: Dow Corning Corporation (which makes silicone products) and Samsung Corning Precision (which makes liquid crystal display glass).",
       2008: "For the year ended December 31, 2008, we recognized $1.3 billion of equity earnings, of which 96% came from our two largest investments: Dow Corning Corporation (which makes silicone products) and Samsung Corning Precision (which makes liquid crystal display glass)."}
DIVQ = {2006: ("Corning discontinued the payment of dividends on its common stock in 2001.", 0.0), 2007: ("On October 3, 2007, Corning’s Board of Directors declared a quarterly cash dividend of $0.05 per share on the Company’s common stock", 0.05),
        2008: ("Between July 1, 2007 and December 31, 2008, Corning paid a quarterly cash dividend of $0.05 per share on the Company’s common stock.", 0.05)}
AUTH = {2006: ("October 1-31, 2006 | 60,379 | 21.91 | 0 | 0", "no announced plan at the end of 2006 (FY2006 10-K, table of purchases)"),
        2007: ("On July 18, 2007, we announced that our Board of Directors had approved the repurchase of up to $500 million of our common stock from time to time through open market or private transactions", None),
        2008: ("on July 30, 2008 we announced authorization to repurchase up to an additional $1 billion of our common stock by December 31, 2009", None)}
LEFT = {2007: ("Total | 5,395,168 | 23.76 | 5,260,864 | 250,007,394", "$250 million"), 2008: ("Total | 3,940 | 10.63 | 0 | 625,036,742", "$625 million")}
SEGS = {2006: ("GL13", ("Display Technologies", "Telecommunications", "Environmental Technologies", "Life Sciences", "Other segments"), "Net sales | 2,133 | 1,729 | 615 | 287 | 410 | 5,174", "Net sales | 1,742 | 1,623 | 580 | 282 | 352 | 4,579"),
        2007: ("GL20", ("Display Technologies", "Telecommunications", "Environmental Technologies", "Life Sciences", "All other"), "Net sales | 2,613 | 1,779 | 757 | 307 | 404 | 5,860", "Net sales | 2,133 | 1,729 | 615 | 287 | 410 | 5,174"),
        "2007r": ("GL21", ("Display Technologies", "Telecommunications", "Environmental Technologies", "Specialty Materials", "Life Sciences", "All other"), "Net sales | 2,613 | 1,779 | 757 | 379 | 305 | 27 | 5,860", "Net sales | 2,133 | 1,729 | 615 | 386 | 287 | 24 | 5,174"),
        2008: ("GL26", ("Display Technologies", "Telecommunications", "Environmental Technologies", "Specialty Materials", "Life Sciences", "All other"), "Net sales | 2,724 | 1,799 | 711 | 372 | 326 | 16 | 5,948", "Net sales | 2,613 | 1,779 | 757 | 379 | 305 | 27 | 5,860")}


def groups(key):
    s, names, now, old = SEGS[key]
    a, b = ([int(z.replace(",", "")) for z in need(s, r).split(" | ")[1:]] for r in (now, old))
    y = int(str(key)[:4])
    assert sum(a[:-1]) == a[-1] == IS[y]["rev"] and sum(b[:-1]) == b[-1] == IS[y]["revp"], (key, a, b)
    return [[n, round(v / 1e3, 6), r1(pct(w, v))] for n, v, w in sorted(zip(names, a, b), key=lambda t: -t[1])]


FIRST = {"2005": (f"distorted by one-off items: $0.38 a diluted share as reported against $0.86 excluding special items (Q4 FY06 release), under half, on a $443M tax charge for valuation allowances and a $218M asbestos settlement charge (the AAPL FY2002 test). "
                  "The company's figure also leaves out the quarterly change in value of the asbestos settlement, which recurs, so it does not take the year's place (the PPG rule). "
                  f"2004, 2003, 2002 and 2001 were losses: {usd(LOSS[2004])}, {usd(LOSS[2003])}, {usd(LOSS[2002])} (FY2006 10-K) and {usd(L01)} (FY2005 10-K/A) a share from continuing operations. "
                  "An excluded year that is not the latest takes the years before it (the PFE 2003 and MU FY2003 rule), so the history starts with FY2006 and the P/E window on 2006-01-01")}
VINT = []
for y, s in VSRC.items():
    doc = f"FY{y} 10-K"
    known = [VSRC[z] for z in VSRC if z <= y]
    eps, rev, sh, es = {}, {}, {}, {}
    for yy in range(2006, y + 1):
        o = next(x for x in reversed(known) if yy in SEL5[x])
        rev[str(yy)], sh[str(yy)], es[str(yy)] = round(SEL5[o][yy][1] / 1e3, 6), SEL5[o][yy][2], o
        if yy != 2008:
            eps[str(yy)] = SEL5[o][yy][0]
    x = IS[y]
    for q_ in (HEAD[y], BIG[y], FIB, CUST[y], EQS[y], DIVQ[y][0], AUTH[y][0], *([LEFT[y][0]] if y in LEFT else [])):
        need(s, q_)
    need(s, "Corning Incorporated common stock is listed on the New York Stock Exchange")
    rate = DIVQ[y][1]
    lab = {VSRC[z]: f"FY{z} 10-K" for z in VSRC}
    m, mn, t, tn = check_of(y)
    buy = f"'{AUTH[y][0]}', {LEFT[y][1]} left at the end of {y} ({doc})" if y in LEFT else AUTH[y][1]
    used = list(dict.fromkeys([s] + [es[z] for z in es] + ["GL13", "GL12", "GL9"] + (["GL25"] if y == 2008 else [])))
    v = {"published": PUB[s], "sources": used, "fy_label": f"FY{y % 100:02d}", "kind": "DURABLE",
         "why": f"'{HEAD[y]}' '{BIG[y]}' '{FIB}' '{CUST[y]}' '{EQS[y]}' ({doc}). The 10-K does not call its business cyclical, so the kind is the default (the MU, CAT and PPG rule)",
         "eps_normalized": eps, "eps_sources": {z: es[z] for z in eps}, "eps_excluded": {"2008": SP08} if y == 2008 else {}, "eps_first_excluded": FIRST,
         "revenue_usd_b": rev, "revenue_sources": dict(es), "diluted_shares_m": sh, "shares_sources": dict(es), "fiscal_year_ends": {str(y): f"{y}-12-31", "2005": "2005-12-31"},
         "normalization": "diluted EPS from continuing operations under U.S. GAAP, each year from the latest 10-K that reports it: " + ", ".join(f"FY{int(z) % 100:02d} {usd(e)} ({lab[es[z]]})" for z, e in eps.items()) + (", FY08 left out as distorted" if y == 2008 else ""),
         "margin_signal_name": "Operating margin change", "prev_fy_op_margin": margin(x["oi"], x["rev"]), "prev_fy_op_margin_note": f"FY{y % 100:02d} operating income {mil(x['oi'])} / net sales {mil(x['rev'])} ({doc})",
         "prev_fy_pretax_margin": m, "prev_fy_pretax_margin_note": f"{mn} ({doc})", "prev_fy_gross_margin": margin(x["gp"], x["rev"]), "prev_fy_sales_growth": r1(pct(x["revp"], x["rev"])), "tax_rate": t, "tax_note": f"{tn} ({doc})",
         "fcf_b": round((x["ocf"] - x["capex"]) / 1e3, 4), "fcf_label": f"FY{y % 100:02d}", "fcf_note": f"net cash provided by operating activities {mil(x['ocf'])} less capital expenditures {mil(x['capex'])}",
         "dividend_annual": round(rate * 4, 4), "dividend_note": f"${rate:.2f} a quarter ({doc})" if rate else f"none: '{DIVQ[y][0]}' ({doc})",
         "cash_return_text": (f"dividend of ${rate:.2f} a quarter: '{DIVQ[y][0]}' ({doc})" if rate else f"no dividend: '{DIVQ[y][0]}' ({doc})") + f"; on share repurchases: {buy}",
         "business_line": "specialty glass and ceramics: LCD glass, optical fiber and ceramic substrates", "groups": groups(y), "groups_basis": f"FY{y % 100:02d} net sales by segment ({doc})",
         "company": "Corning Incorporated", "exchange": "NYSE", "symbol": "GLW", "pe_window_start": "2006-01-01"}
    VINT.append(v)
    if y == 2007:        # the 8-K of March 31, 2008 recasts the segment lines alone: a vintage of its own that keeps the notes since the 10-K
        need("GL21", "Effective January 1, 2008, Corning changed its internal reporting structure")
        VINT.append({**v, "published": PUB["GL21"], "sources": ["GL21"] + used, "notes_since": PUB[s], "groups": groups("2007r"), "groups_basis": "FY07 net sales by segment, recast (8-K of March 31, 2008)"})

# ── the outlooks: the next quarter's sales as a dollar range, in each release to October 2008 and in the update of November 2007 ──
GUIDES = []
for q, s, doc, quote, eps, more in (
        ("Q4 FY07", "GL17", "Q3 FY07 release", "Sales are expected in the range of $1.50 billion to $1.55 billion", "EPS is expected in the range of $0.36 to $0.38 before special items",
         "These fourth-quarter results will bring our full-year sales growth to about 12% and our full-year EPS growth, before special items, to at least 21%"),
        ("Q4 FY07", "GL18", "8-K of November 13, 2007", "Sales are now expected to be in the range of $1.53 billion to $1.56 billion", "The company’s fourth-quarter earnings per share (EPS), before special items,* is now expected to be in the range of $0.38 to $0.40",
         "We anticipate year-over-year sales growth of approximately 12% and earnings-per-share growth of at least 23%"),
        ("Q1 FY08", "GL19", "Q4 FY07 release", "Sales are expected in the range of $1.59 billion to $1.62 billion", "Earnings per share, excluding special items, are expected in the range of $0.41 to $0.43", None),
        ("Q2 FY08", "GL22", "Q1 FY08 release", "Sales are expected in the range of $1.71 billion to $1.75 billion", "Earnings per share, excluding special items, are anticipated in the range of $0.47 to $0.50", None),
        ("Q3 FY08", "GL23", "Q2 FY08 release", "Sales are expected in the range of $1.65 billion to $1.72 billion", "Earnings per share, excluding special items, are anticipated in the range of $0.48 to $0.51",
         "Third-quarter guidance assumes a yen-to-U.S. dollar exchange rate of 108, compared to an exchange rate of 105 experienced in the second quarter"),
        ("Q4 FY08", "GL24", "Q3 FY08 release", "Sales are expected in the range of $1.2 billion to $1.3 billion", "EPS before special items are expected in the range of $0.20 to $0.28",
         "The company’s fourth-quarter guidance assumes a Japanese yen-to-U.S. dollar exchange rate of 101")):
    for z in (quote, eps, *([more] if more else [])):
        need(s, z)
    lv = [round(float(z) * 1000) for z in re.findall(r"\$([\d.]+) billion", quote)]
    assert len(lv) == 2
    base = Q[f"{q[:2]} FY{int(q[-2:]) - 1:02d}"]
    GUIDES.append({"fy": 2000 + int(q[-2:]), "published": PUB[s], "source": s, "doc": doc, "quarter": q, "level_stated": True, "level_m": lv, "prior_label": f"{q[:2]} FY{int(q[-2:]) - 1:02d}",
                   "prior_sales_m": base["sales"], "prior_source": base["source"], "yoy_pct": [r1(pct(base["sales"], z)) for z in lv], "quote": quote,
                   "display": f"'{eps}'" + (f"; '{more}'" if more else "")})
need("GL27", "Flaws reminded investors that the company is not providing specific sales or earnings guidance for the second quarter.")

# ── currency: what the 10-Qs state of a quarter's sales, used where no guide is in numbers (the NKE, PEP, SHW and PPG rule) ──
FX = []
for q, s, quote, m in (("Q1 FY09", "GL28", "Net sales were positively impacted by approximately $17 million due to movements in foreign exchange rates", 17),
                       ("Q2 FY09", "GL30", "For the three and six months ended June 30, 2009, net sales were positively impacted by $24 million and $40 million, respectively, due to movements in foreign exchange rates", 24),
                       ("Q3 FY09", "GL32", "For the three and nine months ended September 30, 2009, net sales were positively impacted by $82 million and $122 million, respectively, due to movements in foreign exchange rates", 82)):
    r = next(p for p in PR if p["quarter"] == q)["raw"]
    FX.append({"published": PUB[s], "source": s, "doc": f"{q} 10-Q", "quarter": q, "fx_m": m, "sales_pct_ex_fx": r1(pct(r["sales_prior_m"], r["sales_m"] - m)), "quote": need(s, quote)})

# ── dividends as declared, and notes ──
DIVIDENDS = [{"published": PUB["GL15"], "source": "GL15", "quarterly": 0.05, "note": f"$0.05 a quarter: '{need('GL15', 'its Board of Directors has declared a quarterly cash dividend of $0.05 per share on the company’s common stock')}'"}]
NOTES = [{"published": PUB["GL15"], "source": "GL15", "topic": "buyback", "text": f"on July 18, 2007 the Board '{need('GL15', 'approved the repurchase of $500 million of common stock between now and the end of 2008')}'"},
         {"published": PUB["GL23"], "source": "GL23", "topic": "buyback", "text": f"on July 30, 2008 the Board '{need('GL23', 'approved a new stock repurchase plan of up to $1 billion that will run through 2009')}'"}]

# ── prices: the annual reports' quarterly ranges of the sales price against Yahoo's, on the basis each report used ──
AD = prices(adjusted=True)
PROOF = [("GL2", 1998, 3), ("GL3", 1999, 3), ("GL4", 2000, 1), ("GL5", 2001, 1), ("GL6", 2002, 1), ("GL7", 2003, 1), ("GL8", 2004, 1), ("GL9", 2005, 1), ("GL13", 2006, 1), ("GL20", 2007, 1), ("GL26", 2008, 1)]
PC, WORST = [], 0.0
for s, y, f in PROOF:
    t = load(s)
    frac = lambda z: sum((float(a) if "/" not in a else int(a.split("/")[0]) / int(a.split("/")[1])) for a in z.split())
    C = r"\d+(?:\.\d+)?(?: \d/\d)?"
    m = list(re.finditer(rf"Price range:? (?:\| )?High((?:[\s|$]*{C}){{4}})[\s|$-]*Low((?:[\s|$]*{C}){{4}})", t))
    assert m, (s, "no price ranges")
    for j, mm in enumerate(m[:2]):
        yy = y - j
        check(s, mm[0])
        hi, lo = ([frac(z) for z in re.findall(C, g_.replace("$", " ").replace("|", " "))] for g_ in mm.groups())
        d = []
        for i in range(4):
            ds = [z for z in DAYS if z[:4] == str(yy) and (int(z[5:7]) - 1) // 3 == i]
            d += [hi[i] / (max(AD[z][0] for z in ds) * f) - 1, lo[i] / (min(AD[z][1] for z in ds) * f) - 1]
        PC.append((s, yy, d))
        WORST = max([WORST] + [abs(z) for z in d]) if yy >= 2005 else WORST
for s, yy, d in PC:
    print("  ", s, yy, " ".join(f"{x * 100:+.1f}" for x in d))
print("largest difference 2005-2008:", f"{WORST * 100:.2f}%")
assert WORST < 0.02

facts = {
    "_doc": "Dated facts for the GLW retrospectives (Corning Incorporated). Generated by retro/generators/glw/gen_glw.py from the filings: do not edit by hand (retro/README.md, 'GLW').",
    "ticker": "GLW", "company": "Corning Incorporated", "sources": SOURCES, "rule_t": RT, "history_vintages": VINT, "prints": PR,
    "guides": GUIDES, "fx_effects": FX, "notes": NOTES, "dividends": DIVIDENDS, "events": [], "company_names": [],
    "fiscal_calendar": "the calendar year",
    "price_basis": "closes as traded: the vendor's series with the factors of every split after the day undone; no split falls between the window's first day (2006-01-01) and the last date built"}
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
