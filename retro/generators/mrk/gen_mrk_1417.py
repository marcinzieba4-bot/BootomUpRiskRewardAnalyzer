#!/usr/bin/env python3
"""
Extend retro/facts/MRK.json (Merck & Co., Inc., NYSE: MRK; the successor registrant CIK 310158 since the 2009-11-03 merger) with
2014-2017: the facts public from 2014-01-01 to 2017-12-31, from Merck's own filings.

    python3 -I retro/generators/mrk/gen_mrk.py MRK_DIR SGP_DIR              # the 2008-2009 sheet
    python3 -I retro/generators/mrk/gen_mrk_1013.py MRK_DIR SGP_DIR         # appends 2010-2013 (the base of this script)
    python3 -I retro/generators/mrk/gen_mrk_1417.py MRK_DIR SGP_DIR [--check]
    python3 -I retro/tools/verbatim.py SGP_DIR/checklist_mrk_1417.json

SGP_DIR (CIK 310158) also needs
    python3 retro/tools/edgar.py fetch 310158 SGP_DIR --from 2009-10-01 --to 2018-03-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q
The base is retro/facts/MRK.json as gen_mrk_1013.py writes it (2008-2013): every earlier source, vintage, print, guide and record is
asserted unchanged, and this script only appends. As in gen_mrk_1013.py every raw figure is read from its own labelled row, every rate
is computed, every quoted sentence is asserted word for word in its own filing, and SGP_DIR/checklist_mrk_1417.json is written for
retro/tools/verbatim.py. Each source's date comes from EDGAR's acceptance time (UTC, converted to ET): at or after 16:00 ET, the next
trading day; before 09:30 ET, that day, before the open; during the session, that day. Only filings accepted on or before 2017-12-31
are read. --check compares the output with the committed fact sheet (the base is cut back first). Later ranges append (gen_mrk_1821.py
and on), so keep it byte-stable.
"""
import copy
import datetime as dt
import glob
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "retro", "facts", "MRK.json")
ET = ZoneInfo("America/New_York")
CUT = "2017-12-31"
D1, D = sys.argv[1], sys.argv[2]          # the base's MRK_DIR (unused here but for the base's 10-Ks), SGP_DIR (CIK 310158)
CHECK = "--check" in sys.argv
CHECKLIST = {}

sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402
_c = retro_tool.chart("MRK")
DAYS = sorted({dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
               for t, c in zip(_c["timestamp"], _c["indicators"]["quote"][0]["close"]) if c is not None})
ALLROWS = {r[3]: r for r in json.load(open(os.path.join(D, "allrows.json"), encoding="utf-8"))}

with open(OUT, encoding="utf-8") as fh:
    BASE = json.load(fh)
if CHECK:      # the committed sheet holds the 2014-2017 facts: cut it back to the 2008-2013 base
    BASE = {**BASE, "sources": {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= 43},
            **{k: [x for x in BASE[k] if x["published"] < "2014-01-01"] for k in ("history_vintages", "prints", "guides", "dividends")}}
    BASE.pop("_doc_2014_2017", None)
assert all(x["published"] < "2014-01-01" for k in ("history_vintages", "prints", "guides", "dividends") for x in BASE[k])
assert max(int(k[2:]) for k in BASE["sources"]) == 43
BASE0 = copy.deepcopy(BASE)


def dated(acc):
    """(published, filed text) by the acceptance-time rule."""
    r = ALLROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    assert day <= CUT, (acc, day)
    hm = t.strftime("%H:%M")
    if hm >= "16:00":
        nxt = next(d for d in DAYS if d > day)
        return nxt, f"{t.strftime('%Y-%m-%d %H:%M')} ET, after the close"
    if hm < "09:30":
        return day, f"{t.strftime('%Y-%m-%d %H:%M')} ET, before the open"
    return day, f"{t.strftime('%Y-%m-%d %H:%M')} ET, during the session"


def path(sub, acc, pat):
    ps = sorted(glob.glob(os.path.join(D, sub, acc, pat)))
    assert len(ps) == 1, (acc, pat, ps)
    return ps[0]


_TXT = {}


def text(p):
    if p not in _TXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            _TXT[p] = fh.read()
    return _TXT[p]


norm = lambda s: re.sub(r"\s+", " ", s)


def quote(p, s):
    """Assert s (whitespace collapsed) is in file p; record it for verbatim.py."""
    assert norm(s) in norm(text(p)), (p, s[:120])
    CHECKLIST.setdefault(p, []).append(s)
    return s


def num(tok):
    t = tok.strip().replace("$", "").replace(",", "").replace(" ", "").replace("−", "-").replace("–", "-").rstrip("%")
    if t in ("—", "-", "–", ""):
        return 0.0
    neg = t.startswith("(") or t.startswith("-")
    t = t.strip("()-")
    v = float(t)
    return -v if neg else v


NUMCELL = r"\$?\s*[(\-−–]?\s*\$?\s*[\d,]+(\.\d+)?\s*\)?%?|—|-"


def cells(r):
    """The cells of a converted row after its label, as tokens: numbers parsed, '*' and percent cells kept as markers."""
    out = []
    for c in r.split("|")[1:]:
        c = c.strip()
        if c in ("*", "—"):
            out.append(c)
        elif c.endswith("%") and re.fullmatch(NUMCELL, c):
            out.append(("%", num(c)))
        elif re.fullmatch(NUMCELL, c):
            out.append(num(c))
    return out


def nums(r):
    return [0.0 if c == "—" else c for c in cells(r) if isinstance(c, float) or c == "—"]


def find_row(p, regex, lo=0, hi=None, nth=0):
    lines = text(p).split("\n")
    hits = [(i, l) for i, l in enumerate(lines[lo:hi if hi is not None else len(lines)], lo)
            if "|" in l and re.fullmatch(regex, l.split("|")[0].strip())]
    assert len(hits) > nth, (p, regex, lo, nth)
    i, l = hits[nth]
    quote(p, l)
    return l, i


def line_index(p, regex, nth=0, lo=0):
    hits = [i for i, l in enumerate(text(p).split("\n")) if i >= lo and re.search(regex, l)]
    assert len(hits) > nth, (p, regex, nth)
    return hits[nth]


def sentence(p, regex):
    m = re.search(regex, norm(text(p)))
    assert m, (p, regex)
    return quote(p, m.group(0))


def url_for(acc, docfile):
    return f"https://www.sec.gov/Archives/edgar/data/310158/{acc.replace('-', '')}/{docfile}"


SOURCES = {}


def source(sid, acc, sub, pat, title, supports):
    p = path(sub, acc, pat)
    doc = os.path.basename(p).split("__", 1)[1].replace(".rows.txt", ".htm")
    pub, filed = dated(acc)
    SOURCES[sid] = {"published": pub, "filed": filed, "title": title, "url": url_for(acc, doc), "supports": supports}
    return p


pct = lambda a, b: round((a / b - 1) * 100, 1)
BASE_V = {v["fy_label"]: v for v in BASE["history_vintages"]}
V12 = BASE_V["FY12"]

# ══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 0. Sources, in date order: the Q4 2013-Q3 2017 earnings releases (8-K Item 2.02, exhibit 99.1 the release, exhibit 99.2 the
#    sales tables), the FY2013-FY2016 10-Ks and the 8-K of 2017-02-23 (Item 2.06) revising the 2016 results
# ══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
REL = [  # quarter, accession, source id, next print
    ("Q4 2013", "0001104659-14-006521", "MK44", "Q1 2014 print (late April)"),
    ("Q1 2014", "0001104659-14-031509", "MK46", "Q2 2014 print (late July)"),
    ("Q2 2014", "0001104659-14-054183", "MK47", "Q3 2014 print (late October)"),
    ("Q3 2014", "0001104659-14-073810", "MK48", "Q4 2014 print (early February)"),
    ("Q4 2014", "0001104659-15-006465", "MK49", "Q1 2015 print (late April)"),
    ("Q1 2015", "0001104659-15-030743", "MK51", "Q2 2015 print (late July)"),
    ("Q2 2015", "0001104659-15-053602", "MK52", "Q3 2015 print (late October)"),
    ("Q3 2015", "0001104659-15-072897", "MK53", "Q4 2015 print (early February)"),
    ("Q4 2015", "0001104659-16-093377", "MK54", "Q1 2016 print (early May)"),
    ("Q1 2016", "0001104659-16-117952", "MK56", "Q2 2016 print (late July)"),
    ("Q2 2016", "0001104659-16-135167", "MK57", "Q3 2016 print (late October)"),
    ("Q3 2016", "0001104659-16-151769", "MK58", "Q4 2016 print (early February)"),
    ("Q4 2016", "0001410578-17-000034", "MK59", "Q1 2017 print (early May)"),
    ("Q1 2017", "0001104659-17-028553", "MK62", "Q2 2017 print (late July)"),
    ("Q2 2017", "0001104659-17-047544", "MK63", "Q3 2017 print (late October)"),
    ("Q3 2017", "0001104659-17-064143", "MK64", "Q4 2017 print (early February)"),
]
TENK = {2013: "0000310158-14-000009", 2014: "0000310158-15-000005", 2015: "0000310158-16-000063", 2016: "0000310158-17-000010"}
TENK_ID = {2013: "MK45", 2014: "MK50", 2015: "MK55", 2016: "MK61"}
PREL = {q: source(sid, acc, "eightk", "EX-99.1__*.rows.txt", f"Merck & Co., Inc. {q} earnings release (8-K Item 2.02, exhibit 99.1; "
                  "exhibit 99.2, the sales tables)",
                  "the consolidated statement of operations for the quarter (and year), sales by geography, the GAAP to non-GAAP "
                  "reconciliations, the GAAP and non-GAAP EPS ranges and the revenue outlook")
        for q, acc, sid, _ in REL}
PEX2 = {q: path("eightk", acc, "EX-99.2__*.rows.txt") for q, acc, _, _ in REL}
SID = {q: sid for q, _, sid, _ in REL}
ACC = {q: acc for q, acc, _, _ in REL}
P10K = {fy: source(TENK_ID[fy], acc, "tenk", "10-K__*.rows.txt", f"Merck & Co., Inc. FY{fy} 10-K",
                   "selected financial data (sales, materials and production costs, income before taxes, taxes, diluted EPS, diluted "
                   "shares), geographic and segment sales, cash flow, balance sheet, Item 1 and risk factors, the dividend declared")
        for fy, acc in TENK.items()}
REV_ACC = "0001628280-17-001659"
PREV = source("MK60", REV_ACC, "eightk", "8-K__*.rows.txt", "Merck & Co., Inc. 8-K of 2017-02-23 (Item 2.06, Material Impairments: "
              "the uprifosbuvir intangible asset)", "the $2.9 billion pre-tax impairment charge recorded in 2016; the revised fourth-"
              "quarter and full-year 2016 GAAP EPS ($(0.22) and $1.41)")
QEND = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}

# ══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 1. The FY2013-FY2016 10-Ks: Item 6's five years; each later 10-K repeats the earlier years as the one before printed them
# ══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
def selected(fy):
    p = P10K[fy]
    r0 = line_index(p, r"^Results for Year")
    years = [int(y) for y in re.findall(r"\b(20\d\d)\b", text(p).split("\n")[r0 - 1])]
    assert years == list(range(fy, fy - 5, -1)), (fy, years)
    hi = r0 + 30
    get = lambda rx: nums(find_row(p, rx, r0, hi)[0])
    out = {"sales": get(r"Sales"), "cos": get(r"Materials and production"), "pretax": get(r"Income before taxes"),
           "taxes": get(r"Taxes on income"), "shares": get(r"Average common shares outstanding assuming dilution \(millions\)"),
           "ni": get(r"Net income attributable to Merck & Co\., Inc\."),
           "eps": get(r"Earnings per common share assuming dilution attributable to Merck & Co\., Inc\. common shareholders")}
    for k, v in out.items():
        assert len(v) == 5, (fy, k, v)
    return {y: {k: out[k][j] for k in out} for j, y in enumerate(years)}


SEL = {fy: selected(fy) for fy in TENK}
for fy in TENK:
    for y in SEL[fy]:
        prev = SEL.get(fy - 1, {}).get(y)
        if prev:
            for k in ("sales", "pretax", "eps", "shares", "ni"):
                assert abs(SEL[fy][y][k] - prev[k]) <= 0.5, (fy, y, k)
        elif y <= 2012:      # the FY2012 vintage (the base) as it stored them
            assert SEL[fy][y]["eps"] == V12["eps_gaap"][str(y)], (fy, y)
            if str(y) in V12["revenue_usd_b"]:
                assert abs(SEL[fy][y]["sales"] / 1000 - V12["revenue_usd_b"][str(y)]) < 0.0006, (fy, y)


def geo(fy):
    """The geographic note: {year: (United States, total)} ($ millions)."""
    p = P10K[fy]
    i = line_index(p, r"Consolidated revenues by geographic area where derived")
    L = text(p).split("\n")
    years = [int(y) for y in re.findall(r"\b(20\d\d)\b", L[i + 1])]
    us = nums(find_row(p, r"United States", i, i + 3)[0])
    j = next(k for k in range(i + 2, i + 12) if re.fullmatch(r"[\d,]+( \| [\d,]+){2}", L[k].strip()))
    tot = [num(c) for c in L[j].split("|")]
    quote(p, L[j])
    assert len(us) == len(tot) == len(years) == 3, (fy, us, tot)
    for y, t in zip(years, tot):
        assert abs(t - SEL[fy][y]["sales"]) <= 0.5, (fy, y, t)
    return {y: (u, t) for y, u, t in zip(years, us, tot)}


GEO = {fy: geo(fy) for fy in TENK}


def segments(fy):
    p = P10K[fy]
    oth = nums(find_row(p, r"Other segment sales ?\(\d\)")[0])
    tot = nums(find_row(p, r"Total segment sales")[0])
    assert len(oth) == len(tot) == 3, (fy, oth, tot)
    sales = [SEL[fy][fy]["sales"], SEL[fy][fy - 1]["sales"]]
    ph = [tot[0] - oth[0], tot[1] - oth[1]]
    rest = [sales[0] - tot[0], sales[1] - tot[1]]
    out = []
    for n, (a, b) in (("Pharmaceutical segment", ph), ("Other segments (as the 10-K's segment note names them)", (oth[0], oth[1])),
                      ("Other revenues", rest)):
        out.append([n, round(a / 1000, 3), round((a / b - 1) * 100, 1) if b > 0 else None])
    return out


OPENING_RX = {
    2013: r"Merck & Co\., Inc\. \(“Merck” or the “Company”\) is a global health care company that delivers innovative health solutions "
          r"through its prescription medicines, vaccines, biologic therapies, animal health, and consumer care products, which it "
          r"markets directly and through its joint ventures\.",
    2014: r"Merck & Co\., Inc\. \(“Merck” or the “Company”\) is a global health care company that delivers innovative health solutions "
          r"through its prescription medicines, vaccines, biologic therapies and animal health products, which it markets directly and "
          r"through its joint ventures\.",
    2015: r"Merck & Co\., Inc\. \(Merck or the Company\) is a global health care company that delivers innovative health solutions "
          r"through its prescription medicines, vaccines, biologic therapies and animal health products, which it markets directly and "
          r"through its joint ventures\.",
    2016: r"Merck & Co\., Inc\. \(Merck or the Company\) is a global health care company that delivers innovative health solutions "
          r"through its prescription medicines, vaccines, biologic therapies and animal health products\."}
PATENT_RX = (r"If one or more important products lose patent protection in profitable markets, sales of those products are likely to "
             r"decline significantly as a result of generic versions of those products becoming available")
GENERIC_RX = r"In general, the Company faces increasing competition from lower-cost generic products\."
DIV_RX = {fy: (rf"In November {fy}, the Board of Directors declared a quarterly dividend of \${r:.2f} per share on the Company’s common "
               rf"stock payable in January {fy + 1}", r) for fy, r in ((2013, 0.44), (2014, 0.45), (2015, 0.46), (2016, 0.47))}
for fy in TENK:                  # no 10-K of the range calls the business cyclical (asserted)
    assert "cyclical" not in text(P10K[fy]).lower(), fy

# the live themes, read on each 10-K's own words (CLOUD from 2012-10-30, ECOMMERCE from 2015-01-01, STREAMING from 2015-08-04,
# ENERGY_TRANSITION from 2015-12-12; the builder prints the readings of the themes live on AS_OF)
CLIMATE_RX = r"Merck believes that climate change could present risks to its business\."
CLOUD_RX = (r"The ever-increasing use and evolution of technology, including cloud-based computing, creates opportunities for the "
            r"unintentional dissemination, intentional destruction of confidential information")


def theme_reads(fy):
    p = P10K[fy]
    low = text(p).lower()
    assert "e-commerce" not in low and "streaming" not in low and "ecommerce" not in low, fy
    clouds = re.findall(r"cloud[a-z-]*", low)
    if clouds:
        assert clouds == ["cloud-based"], (fy, clouds)
        cl = (f"read as out of scope: its registered scope names no pharmaceutical business, and the FY{fy} 10-K's one cloud word is a "
              f"risk to Merck's own information systems ('{sentence(p, CLOUD_RX)}')")
    else:
        cl = f"read as out of scope: its registered scope names no pharmaceutical business, and the FY{fy} 10-K does not contain the word cloud"
    return {"CLOUD": cl,
            "ECOMMERCE": (f"read as out of scope: its registered scope names physical retail, and the FY{fy} 10-K contains no e-commerce "
                          "words"),
            "STREAMING": f"read as out of scope: its registered scope names television, and the FY{fy} 10-K contains no streaming words",
            "ENERGY_TRANSITION": (f"read as out of scope: Merck holds no oil, gas or coal reserves and no refining; the FY{fy} 10-K names "
                                  f"climate change only as a risk to its own operations ('{sentence(p, CLIMATE_RX)}')")}


# ══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 2. The prints: each release's first consolidated statement of operations, its worldwide sales sentence and its sales table by
#    geography (GAAP against GAAP throughout, the change stated in whole percent)
# ══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
def statement(p):
    lines = text(p).split("\n")
    h = next(i for i, l in enumerate(lines) if re.match(r"[1-4]Q\d\d \| [1-4]Q\d\d\b", l))
    lo, hi = h, h + 30
    out = {}
    for k, rx in (("sales", r"Sales"), ("cos", r"Materials and production ?(\(\d\))?"),
                  ("pretax", r"(\(Loss\) )?Income( \(Loss\))? (B|b)efore Taxes ?(\(\d\))?"),
                  ("taxes", r"(Taxes on Income|Income Tax (\(Benefit\) )?Provision( \(Benefit\))?) ?(\(\d\))?"),
                  ("eps", r"(\(Loss\) )?Earnings( \(Loss\))? per Common Share Assuming Dilution ?(\(\d\))?"),
                  ("shares", r"Average Shares Outstanding Assuming Dilution ?(\(\d\))?")):
        l, _ = find_row(p, rx, lo, hi)
        c = cells(l)
        f = lambda x: 0.0 if x == "—" else x
        if len(c) in (2, 4):
            vals = [f(x) for x in c]
        elif len(c) == 3:
            vals = [f(c[0]), f(c[1])]
        elif len(c) == 6:
            vals = [f(c[0]), f(c[1]), f(c[3]), f(c[4])]
        else:
            vals = []
        assert all(isinstance(x, float) for x in vals) and len(vals) in (2, 4), (p, k, l, c)
        out[k] = vals
    return out


def worldwide(q):
    """(stated growth %, stated exchange points, the quoted sentence)"""
    T = norm(text(PREL[q]))
    if q == "Q1 2015":   # the sentence runs across a page's footnotes: its two parts, each quoted
        s1 = sentence(PREL[q], r"Worldwide sales were \$9\.4 billion for the first quarter of 2015, a decrease of 8 percent compared with "
                               r"the first quarter of 2014, including a 5 percent negative impact from foreign")
        s2 = sentence(PREL[q], r"exchange and a 9 percent net unfavorable impact resulting from the divestiture of the Consumer Care business "
                               r"and select products, partially offset by the acquisition of Cubist Pharmaceuticals, Inc\.")
        return -8.0, -5.0, f"{s1} [footnotes] {s2}"
    m = re.search(r"Worldwide sales were \$\d+\.\d billion for the (first|second|third|fourth) quarter of 20\d\d, an? (increase|decrease) "
                  r"of (\d+) percent(?:[^.]|\.\d)*?(?:(\d+) percent (negative|positive|favorable|unfavorable) (?:impact|effect) from "
                  r"foreign exchange|(no net impact) from foreign exchange)(?:[^.]|\.\d)*\.", T)
    assert m, q
    s = quote(PREL[q], m.group(0))
    g = float(m.group(3)) * (1 if m.group(2) == "increase" else -1)
    fx = 0.0 if m.group(6) else float(m.group(4)) * (1 if m.group(5) in ("positive", "favorable") else -1)
    return g, fx, s


def table3(q):
    """The release's 'TOTAL SALES' row by geography: Global, U.S. and International, each (now, prior, stated % change)."""
    for p in (PREL[q], PEX2[q]):
        L = text(p).split("\n")
        for j, l in enumerate(L):
            if re.match(r"TOTAL SALES \(1\) \|", l) and len(nums(l)) in (8, 9) and re.match(r"[1-4]Q ?\d{2,4} \| [1-4]Q ?\d{2,4} \| % Change \| [1-4]Q", L[j - 1]):
                quote(p, l)
                c = nums(l)
                if len(c) == 8:      # (Q3 2014) the row prints no international change: derived in whole percent, as the table rounds
                    c.append(float(round((c[6] / c[7] - 1) * 100)))
                return c, p
    raise AssertionError(q)


PRINTS = []
for q, acc, sid, nxt in REL:
    fy, qn = int(q[3:]), int(q[1])
    pub, filed = dated(acc)
    st = statement(PREL[q])
    sales, sales0 = st["sales"][:2]
    g_stated, fx, ww = worldwide(q)
    g = pct(sales, sales0)
    assert abs(g - g_stated) <= 0.55, (q, g, g_stated)
    lc = g_stated - fx
    tc, tp = table3(q)
    assert abs(tc[0] - sales) <= 1 and abs(tc[1] - sales0) <= 1 and abs(tc[3] + tc[6] - tc[0]) <= 1, (q, tc)
    raw = {"rev_m": sales, "rev_prior_m": sales0, "cos_m": st["cos"][0], "cos_prior_m": st["cos"][1],
           "pretax_m": st["pretax"][0], "pretax_prior_m": st["pretax"][1], "diluted_shares_m": st["shares"][0],
           "total_stated_pct": g_stated, "fx_points": fx, "lc_stated_pct": None,
           "us_m": tc[3], "intl_m": tc[6], "us_stated_pct": tc[5], "intl_stated_pct": tc[8]}
    geo_note = (f"U.S. sales ${tc[3]:,.0f}M {tc[5]:+.0f}%, international ${tc[6]:,.0f}M {tc[8]:+.0f}% (the release's sales table by "
                "geography, as stated)")
    gm, gm0 = (sales - st["cos"][0]) / sales * 100, (sales0 - st["cos"][1]) / sales0 * 100
    tm, tm0 = st["pretax"][0] / sales * 100, st["pretax"][1] / sales0 * 100
    eq, eq0 = st["eps"][:2]
    hl = next(l for l in text(PREL[q]).split("\n") if l.startswith("· ") and "GAAP EPS" in l and "Non-GAAP EPS" in l)
    head = quote(PREL[q], hl[2:].strip())
    lc_note = (f"sales {g:+.1f}% as the statement of operations reports them; foreign exchange {fx:+.0f} points as the release states "
               f"it, so {lc:+.0f}% excluding exchange (acquisitions and divestitures in, as published) ('{ww}')")
    em = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"
    p = {"quarter": q, "fy": fy, "q": qn, "published": pub, "source": sid, "release": f"{dt.date.fromisoformat(pub):%b %-d}",
         "release_time": f"8-K accepted {filed}; public " + ("before the open of " + pub if "before the open" in filed else "from " + pub),
         "period_end": f"{fy}-{QEND[qn]}", "raw": raw,
         "sales_b": round(sales / 1000, 3), "sales_pct": g, "us_pct": tc[5], "intl_pct": tc[8], "geo_note": geo_note,
         "gross_margin": round(gm, 2), "gross_margin_bp": round((gm - gm0) * 100, 1), "pretax_margin": round(tm, 2),
         "pretax_margin_bp": round((tm - tm0) * 100, 1), "eps_q": eq, "eps_q_prior": eq0, "diluted_shares_m": st["shares"][0],
         "lc_pct": lc, "lc_note": lc_note,
         "cash_return_text": "dividends as the latest 10-K states them; the release states no new dividend rate",
         "next_print": nxt,
         "eps_note": (f"GAAP diluted EPS {em(eq)} against {em(eq0)}; the release's headline: '{head}' (the non-GAAP figure is shown only: "
                      "it removes the amortization of acquired intangibles and the restructuring costs, which recur)")}
    if qn == 4:
        y1, y0 = st["sales"][2], st["sales"][3]
        assert abs(y1 - SEL[fy][fy]["sales"]) <= 1, (q, "the year's sales equal the 10-K's")
        c, l2, fp = None, None, None
        for pp in (PREL[q], PEX2[q]):
            L = text(pp).split("\n")
            for j, l in enumerate(L):
                if re.match(r"TOTAL SALES \(1\) \|", l) and len(nums(l)) == 9 and re.match(r"(Full Year )?20\d\d \| ", L[j - 1]) \
                        and abs(nums(l)[0] - y1) <= 1:
                    c, fp = nums(l), pp
                    quote(pp, l)
                    break
            if c:
                break
        assert c, (q, "the full-year geography table")
        p["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_gaap": st["eps"][2], "revenue_usd_b": round(y1 / 1000, 4),
                          "revenue_label": "sales", "diluted_shares_m": st["shares"][2],
                          "pretax_margin": round(st["pretax"][2] / y1 * 100, 2),
                          "pretax_margin_note": f"FY{fy % 100:02d} income before taxes ${st['pretax'][2]:,.1f}M / sales ${y1:,.1f}M ({q} release)",
                          "gross_margin": round((y1 - st["cos"][2]) / y1 * 100, 2), "sales_growth": pct(y1, y0),
                          "us_pct": c[5], "intl_pct": c[8],
                          "tax_rate": round(st["taxes"][2] / st["pretax"][2], 4),
                          "tax_note": f"FY{fy % 100:02d} taxes on income ${st['taxes'][2]:,.1f}M / pre-tax ${st['pretax'][2]:,.1f}M"}
    PRINTS.append(p)
PQ = {p["quarter"]: p for p in PRINTS}

# ══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 3. The one-off tests (the AAPL FY2002 test and its mirror), as decided in 2010-2013: per share and after tax, on the items each
#    reconciliation lists other than 'Acquisition-related costs' / 'Acquisition- and divestiture-related costs' (the amortization of
#    acquired intangibles and purchase accounting adjustments to inventories, with intangible impairments: recurring) and their
#    after-tax share attributable to noncontrolling interests; restructuring, legal charges, gains on divestitures, the debt
#    extinguishment loss, the Venezuela exchange losses, the additional health care reform fee and the AstraZeneca collaboration
#    charge are listed one-offs; the reconciliation's income tax on its items is apportioned to the one-off items by their share of
#    the pre-tax items (MRK's frozen encoding)
# ══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
RECURRING_RX = r"(Acquisition-related costs|Acquisition- and divestiture-related costs)"
clean = lambda lab: re.sub(r"\s*(\(\d\)|\d(,\d)*)$", "", lab)


def recon_items(p, lo, hi, col):
    lines = text(p).split("\n")
    items, after = {}, {}
    total = tax = dni = None
    for i in range(lo, hi):
        l = lines[i]
        if "|" not in l:
            continue
        lab = l.split("|")[0].strip()
        v = nums(l)
        if not v:
            continue
        x = v[col] if len(v) > col else None
        quote(p, l)
        if lab.startswith("Net decrease (increase) in income before taxes"):
            total = x
        elif re.match(r"(Estimated )?[Ii]ncome tax \(benefit\) expense", lab):
            tax = x
        elif lab.startswith("Decrease (increase) in net income"):
            dni = x
        elif total is None:
            items[clean(lab)] = x
        elif tax is not None and dni is None:
            after[clean(lab)] = x
    assert total is not None and tax is not None and dni is not None, (p, lo)
    assert abs(sum(items.values()) - total) <= 1.5, (p, items, total)
    assert abs(total + tax + sum(after.values()) - dni) <= 1.5, (p, total, tax, after, dni)
    return items, total, tax, after, dni


def one_off(items, total, tax, after):
    """(one-off items after tax, the recurring acquisition-related costs before tax, the one-off items before tax)"""
    rec = sum(v for k, v in items.items() if re.match(RECURRING_RX, k))
    one = total - rec
    return round(one * (1 + tax / total) + sum(v for k, v in after.items() if not re.match(RECURRING_RX, k)), 1), rec, one


def verdict(ni, one_at):
    e0 = ni + one_at
    if one_at > 0 and ni < e0 / 2:
        return "AAPL"
    if one_at < 0 and ni > 2 * e0:
        return "mirror"
    return None


TESTS = {}
for q in ("Q4 2013", "Q4 2014", "Q4 2015", "Q4 2016"):
    y = int(q[3:])
    pr = PREL[q]
    lo = line_index(pr, r"^Acquisition(- and divestiture)?-related costs.*\| \$?[\d,]+ \| \$?[\d,]+ \| \$?[\d,]+ \| \$?[\d,]+$")
    hi = line_index(pr, r"^Decrease \(increase\) in net income", 0, lo) + 1
    items, total, tax, after, dni = recon_items(pr, lo, hi, 2)
    nil = find_row(pr, r"GAAP net income ?\(?\d?\)?", lo - 10, lo)[0]
    ni = nums(nil)[2]
    one_at, rec, one = one_off(items, total, tax, after)
    TESTS[y] = {"items": items, "total": total, "tax": tax, "ni": ni, "one_at": one_at, "rec": rec, "one": one,
                "verdict": verdict(ni, one_at), "eps": PQ[q]["fy_actual"]["eps_gaap"], "shares": PQ[q]["fy_actual"]["diluted_shares_m"],
                "q": q}
    assert abs(ni - SEL[y][y]["ni"]) <= 0.5 or y == 2016, (y, ni)

# ══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 4. Guides: the fiscal-year GAAP EPS range (its midpoint the current year's EPS unless the one-off test on its own reconciliation is
#    met at the midpoint), the non-GAAP range beside it (shown only), and the revenue range in dollars (read as reported growth on the
#    last full year's sales, as the FY2010 range was; its stated exchange effect in the note only)
# ══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
B = r"\$(\d\.\d\d)"
sm = lambda x: f"${x:.2f}" if x >= 0 else f"-${-x:.2f}"
GUIDE_SPEC = [   # key, fy, the GAAP EPS sentence (its two figures)
    ("Q4 2013", 2014, rf"Merck expects full-year 2014 non-GAAP EPS to be between \$3\.35 and \$3\.53, and 2014 GAAP EPS to be between {B} and {B}"),
    ("Q1 2014", 2014, rf"Merck reiterated that it expects full-year 2014 non-GAAP EPS to be between \$3\.35 and \$3\.53, and 2014 GAAP EPS to be between {B} and {B}"),
    ("Q2 2014", 2014, rf"Merck now expects full-year 2014 GAAP EPS to be between {B} and {B}"),
    ("Q3 2014", 2014, rf"Merck now expects the company’s full-year 2014 GAAP EPS range to be between {B} and {B}"),
    ("Q4 2014", 2015, rf"Merck expects its full-year 2015 GAAP EPS range to be between {B} and {B}"),
    ("Q1 2015", 2015, rf"The company has lowered its full-year 2015 GAAP EPS range to be between {B} and {B}"),
    ("Q2 2015", 2015, rf"The company has lowered its full-year 2015 GAAP EPS range to be between {B} and {B}"),
    ("Q3 2015", 2015, rf"The company also has raised its full-year 2015 GAAP EPS range to be between {B} and {B}"),
    ("Q4 2015", 2016, rf"Merck expects its full-year 2016 GAAP EPS to be between {B} and {B}"),
    ("Q1 2016", 2016, rf"Merck continues to expect its full-year 2016 GAAP EPS to be between {B} and {B}"),
    ("Q2 2016", 2016, rf"Merck has lowered its full-year 2016 GAAP EPS range to be between {B} and {B}"),
    ("Q3 2016", 2016, rf"Merck has narrowed and raised its full-year 2016 GAAP EPS to be between {B} and {B}"),
    ("Q4 2016", 2017, rf"Merck expects its full-year 2017 GAAP EPS to be between {B} and {B}"),
    ("Q1 2017", 2017, rf"Merck has narrowed and raised its full-year 2017 GAAP EPS range to be between {B} and {B}"),
    ("Q2 2017", 2017, rf"Merck has reduced its full-year 2017 GAAP EPS range to be between {B} and {B}"),
    ("Q3 2017", 2017, rf"Merck has narrowed and raised its full-year 2017 GAAP EPS range to be between {B} and {B}"),
]
REV_RX = (r"[^.]*full-year (20\d\d) revenues? (?:range )?to be between \$(\d\d\.\d) billion and \$(\d\d\.\d) billion(?:[^.]|\.\d)*\.")
GUIDES = []
for key, fy, grx in GUIDE_SPEC:
    p = PREL[key]
    doc = f"{key} release"
    mg = re.search(grx, norm(text(p)))
    assert mg, (doc, grx[:60])
    quote(p, mg.group(0))
    lo, hi = float(mg.group(1)), float(mg.group(2))
    L = text(p).split("\n")
    r0 = next(i for i, l in enumerate(L) if re.fullmatch(rf"GAAP EPS \| \$ ?{lo:.2f} to \${hi:.2f}", l.strip()))
    quote(p, L[r0])
    r1 = line_index(p, r"^Decrease \(increase\) in net income", 0, r0) + 1
    na = next(l for l in L[r0:r1] if l.startswith("Non-GAAP EPS that excludes items listed below"))
    quote(p, na)
    ma = re.search(r"\$ ?(\d\.\d\d) to \$ ?(\d\.\d\d)", na)
    assert ma, (doc, na)
    alo, ahi = float(ma.group(1)), float(ma.group(2))
    ends = []
    for col in (0, 1):
        def colv(l, col=col):
            m2 = re.findall(r"\(?\$?[\d,]+(?:\.\d+)?\)?", l.split("|", 1)[1])
            return num(m2[col] if len(m2) > col else m2[0])
        items, after = {}, {}
        total = tax = dni = None
        for i in range(r0, r1):
            l = L[i]
            if "|" not in l:
                continue
            lab = l.split("|")[0].strip()
            if re.match(r"(GAAP EPS|Difference|Non-GAAP|\$ in millions)", lab):
                continue
            quote(p, l)
            v = colv(l)
            if lab.startswith("Net decrease (increase) in income before taxes"):
                total = v
            elif re.match(r"(Estimated )?[Ii]ncome tax \(benefit\) expense", lab):
                tax = v
            elif lab.startswith("Decrease (increase) in net income"):
                dni = v
            elif total is None:
                items[clean(lab)] = v
            elif tax is not None and dni is None:
                after[clean(lab)] = v
        assert abs(sum(items.values()) - total) <= 1.5 and abs(total + tax + sum(after.values()) - dni) <= 1.5, (doc, items, total, tax, dni)
        dif_row = next(l for l in L[r0:r1] if l.startswith("Difference"))
        eps_dif = colv(dif_row)
        one_at, rec, one = one_off(items, total, tax, after)
        shares = dni / eps_dif
        g = (lo, hi)[col]
        ends.append({"gaap": g, "one_at_ps": round(one_at / shares, 3), "items": items})
    mid, one_mid = (lo + hi) / 2, (ends[0]["one_at_ps"] + ends[1]["one_at_ps"]) / 2
    ones = lambda e: ", ".join(f"{k} {v:,.0f}" for k, v in e["items"].items() if not re.match(RECURRING_RX, k))
    g = {"fy": fy, "published": dated(ACC[key])[0], "source": SID[key], "doc": doc, "eps_guide": [lo, hi], "eps_quote": mg.group(0),
         "eps_adj": [alo, ahi], "eps_adj_quote": na.strip(),
         "one_off_test": (f"its reconciliation's one-off items ({ones(ends[0])}" + (f" to {ones(ends[1])}" if ones(ends[1]) != ones(ends[0]) else "")
                          + f" before tax, the recurring acquisition- and divestiture-related costs left out) come to about "
                          f"{sm(ends[0]['one_at_ps'])}" + (f" to {sm(ends[1]['one_at_ps'])}" if ends[1]['one_at_ps'] != ends[0]['one_at_ps'] else "")
                          + f" a share after tax against the GAAP range (midpoint ${mid:.3f} against about {sm(one_mid)} of one-offs a share; "
                          "a negative figure is a net benefit)")}
    if verdict(mid, one_mid):
        g["distorted"] = (f"its own reconciliation's one-off items (about ${one_mid:.2f} a share after tax, the recurring acquisition-related "
                          "costs left out) meet the one-off test against the range's midpoint, so it gives no field and the last full "
                          "year's EPS stands")
    mr = re.search(REV_RX, norm(text(p)))
    assert mr and int(mr.group(1)) == fy, (doc, "revenue range")
    quote(p, mr.group(0).strip())
    g["rev_quote"] = mr.group(0).strip()
    g["rev_guide_usd_b"] = [float(mr.group(2)), float(mr.group(3))]
    g["rev_basis_note"] = ("as reported, its stated exchange effect and the acquisitions and divestitures in it as published (the FY2010 "
                           "dollar-range reading)")
    GUIDES.append(g)
GUIDES.sort(key=lambda g: (g["published"], g["source"]))


# ══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 5. The Q4 prints' years and their tests; the 8-K of 2017-02-23 revising the fourth quarter and the year of 2016
# ══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
def items_text(t):
    return ", ".join(f"{k} ${v:,.0f}M" for k, v in t["items"].items() if v and not re.match(RECURRING_RX, k))


def kept_text(y, t=None):
    t = t or TESTS[y]
    e0 = (t["ni"] + t["one_at"]) / t["shares"]
    return (f"${t['eps']:.2f} kept: its reconciliation's one-off items ({items_text(t)}; the recurring ${t['rec']:,.0f}M of "
            f"acquisition-related costs left out) come to "
            f"{'$' if t['one_at'] >= 0 else '-$'}{abs(t['one_at']):,.0f}M after tax (the reconciliation's tax apportioned by amount), about "
            f"{sm(t['one_at'] / t['shares'])} a share against ${e0:.2f} without them (neither test is met; a negative figure is a net benefit)")


for q in ("Q4 2013", "Q4 2014", "Q4 2015", "Q4 2016"):
    a = PQ[q]["fy_actual"]
    y = a["fy"]
    assert TESTS[y]["verdict"] is None
    a["normalization_note"] = (f"FY{y % 100:02d} ${a['eps_gaap']:.2f} GAAP diluted EPS from the {q} release ({kept_text(y)}; the company's "
                               "non-GAAP figure also removes the recurring acquisition-related costs: shown only)")
    a["eps_normalized"] = a["eps_gaap"]

# the 8-K of 2017-02-23 (after the close, so public 2017-02-24): the uprifosbuvir impairment revises Q4 2016 and the year (restated,
# the 2013-02-19 encoding); it states the EPS only, so the print's pre-tax figures stay as the release printed them until the FY2016 10-K
RV = sentence(PREV, r"Merck’s previously reported fourth-quarter 2016 generally accepted accounting principles \(GAAP\) diluted earnings "
                    r"per share \(EPS\) were reduced from \$0\.42 to a loss of \$0\.22, and full-year 2016 GAAP EPS were reduced from "
                    r"\$2\.04 to \$1\.41")
CH29 = sentence(PREV, r"resulting in the recognition of a pre-tax impairment charge of \$2\.9 billion \(\$1\.9 billion after taxes\)")
assert PQ["Q4 2016"]["eps_q"] == 0.42 and PQ["Q4 2016"]["fy_actual"]["eps_gaap"] == 2.04 and SEL[2016][2016]["eps"] == 1.41
t16 = {**TESTS[2016], "ni": SEL[2016][2016]["ni"], "eps": 1.41}
assert verdict(t16["ni"], t16["one_at"]) is None
PQ["Q4 2016"]["restated"] = [{
    "published": SOURCES["MK60"]["published"], "source": "MK60",
    "note": (f"revised by the 8-K of 2017-02-23: '{RV}' ('{CH29}', an impairment of an acquired intangible, inside the recurring "
             "acquisition-related costs; the 8-K states no pre-tax income, so the quarter's margins stay as released)"),
    "eps_q": -0.22,
    "fy_actual": {"eps_gaap": 1.41, "eps_normalized": 1.41,
                  "normalization_note": (f"FY16 $1.41 GAAP diluted EPS as the 8-K of 2017-02-23 revises it (the impairment in the "
                                         "recurring acquisition-related costs; the year's one-off items unchanged, neither test met: kept)")}}]

# ══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 6. The history vintages (FY2013-FY2016 10-Ks): the ten fiscal years to the latest one, each year from the latest filing that
#    reports it; the history and the P/E window still start with 2011 (2009 and 2010 took the years before them); no year of
#    2013-2016 is distorted
# ══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
NORM_HEAD = ("diluted EPS attributable to Merck & Co., Inc. common shareholders, GAAP, each year from the latest filing that reports it "
             "(Item 6); the company's non-GAAP EPS also removes the amortization of acquired intangibles, purchase accounting adjustments "
             "and intangible impairments ('acquisition-related costs', from the Q4 2014 release 'acquisition- and divestiture-related "
             "costs') and the restructuring costs, which recur, so it is shown only; one-off tests: ")
NORM_HEAD_13 = NORM_HEAD.replace(", from the Q4 2014 release 'acquisition- and divestiture-related costs')", ")")
V_BASE = {k: V12[k] for k in ("eps_gaap", "eps_sources", "revenue_usd_b", "diluted_shares_m")}


def vintage(fy):
    p = P10K[fy]
    eps, es = {}, {}
    rev, sh = {}, {}
    for y in range(fy - 9, fy + 1):
        f = max((f for f in SEL if f <= fy and y in SEL[f]), default=None)
        if f is not None:
            s = SEL[f][y]
            eps[str(y)], rev[str(y)], sh[str(y)], es[str(y)] = s["eps"], round(s["sales"] / 1000, 4), s["shares"], TENK_ID[f]
        else:     # the years the new 10-Ks no longer print: the FY2012 vintage's, on their own sources
            eps[str(y)], es[str(y)] = V12["eps_gaap"][str(y)], V12["eps_sources"][str(y)]
            if str(y) in V12["revenue_usd_b"]:
                rev[str(y)], sh[str(y)] = V12["revenue_usd_b"][str(y)], V12["diluted_shares_m"][str(y)]
    s, s0 = SEL[fy][fy], SEL[fy][fy - 1]
    g = GEO[fy]
    us, us0 = g[fy][0], g[fy - 1][0]
    ocf = nums(find_row(p, r"Net Cash Provided by Operating Activities")[0])[0]
    capex = abs(nums(find_row(p, r"Capital expenditures", line_index(p, r"^Net Cash Provided by Operating Activities"))[0])[0])
    cash = nums(find_row(p, r"Cash and cash equivalents")[0])[0]
    sti = nums(find_row(p, r"Short-term investments")[0])[0]
    buy = abs(nums(find_row(p, r"Purchases of treasury stock")[0])[0])
    opening, patent, generic = sentence(p, OPENING_RX[fy]), sentence(p, PATENT_RX), sentence(p, GENERIC_RX)
    divs, rate = DIV_RX[fy]
    dsent = sentence(p, divs)
    keep = lambda d: {k: x for k, x in d.items() if int(k) >= 2011}
    kept = [f"{y}: {kept_text(y, {**TESTS[y], 'ni': SEL[fy][y]['ni'], 'eps': SEL[fy][y]['eps']})}" for y in range(2013, fy + 1)]
    v = {"published": SOURCES[TENK_ID[fy]]["published"], "sources": sorted(set(es.values()) | {TENK_ID[fy]}, key=lambda x: int(x[2:])),
         "company": "Merck & Co., Inc.", "exchange": "NYSE", "fy_label": f"FY{fy % 100:02d}",
         "business_line": ("prescription medicines, vaccines, biologic therapies, animal health and consumer care products" if fy == 2013
                           else "prescription medicines, vaccines, biologic therapies and animal health products (the Consumer Care "
                                "business sold on 2014-10-01)"),
         "eps_gaap": dict(eps), "eps_normalized": keep(eps), "eps_sources": es,
         "revenue_usd_b": keep(rev), "revenue_sources": {k: es[k] for k in keep(rev)}, "revenue_label": "sales",
         "diluted_shares_m": keep(sh), "shares_sources": {k: es[k] for k in keep(sh)},
         "shares_note": "average common shares outstanding assuming dilution, millions (selected financial data)",
         "margin_signal_name": "Pre-tax margin change",
         "prev_fy_pretax_margin": round(s["pretax"] / s["sales"] * 100, 2),
         "prev_fy_pretax_margin_note": f"FY{fy % 100:02d} income before taxes ${s['pretax']:,.1f}M / sales ${s['sales']:,.1f}M (FY{fy} 10-K)",
         "prev_fy_gross_margin": round((s["sales"] - s["cos"]) / s["sales"] * 100, 2),
         "prev_fy_sales_growth": pct(s["sales"], s0["sales"]),
         "prev_fy_us_pct": pct(us, us0), "prev_fy_intl_pct": pct(g[fy][1] - us, g[fy - 1][1] - us0),
         "tax_rate": round(s["taxes"] / s["pretax"], 4),
         "tax_note": f"FY{fy % 100:02d} taxes on income ${s['taxes']:,.1f}M / pre-tax ${s['pretax']:,.1f}M (FY{fy} 10-K)",
         "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((ocf - capex) / 1000, 2),
         "fcf_note": f"net cash provided by operating activities ${ocf:,.1f}M less capital expenditures ${capex:,.1f}M",
         "cash_b": round((cash + sti) / 1000, 2),
         "cash_note": f"cash and cash equivalents ${cash:,.1f}M and short-term investments ${sti:,.1f}M at December 31",
         "dividend_annual": round(rate * 4, 2), "dividend_note": f"${rate:.2f} quarterly: '{dsent}' (FY{fy} 10-K)",
         "cash_return_text": (f"dividends ${rate:.2f} a quarter; purchases of treasury stock ${buy:,.1f}M in {fy} (FY{fy} 10-K, statement of "
                              "cash flows)"),
         "groups": segments(fy), "groups_basis": f"FY{fy % 100:02d} sales by segment, the rest as other revenues (FY{fy} 10-K)",
         "why": (f"'{opening}' (FY{fy} 10-K, Item 1); its risk factors: '{patent}' and '{generic}'; no 10-K of FY2009 to FY{fy} calls the "
                 "business cyclical"),
         "pe_window_start": "2011-01-01", "eps_first_excluded": copy.deepcopy(V12["eps_first_excluded"]),
         "note_sources": [SID[TESTS[y]["q"]] for y in range(2013, fy + 1)],
         "theme_reads": theme_reads(fy),
         "normalization": (NORM_HEAD_13 if fy == 2013 else NORM_HEAD) + "; ".join(
             [f"2011 and 2012: kept as the FY2012 vintage tested them"] + kept)}
    return v


VINTAGES = [vintage(fy) for fy in TENK]

# ══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 7. Write: the base, unchanged, then the 2014-2017 facts appended
# ══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
FACTS = copy.deepcopy(BASE)
for k, x in BASE0.items():
    assert FACTS[k] == x, k
FACTS["_doc_2014_2017"] = ("Merck & Co., Inc. (NYSE: MRK) 2014-2017, appended by retro/generators/mrk/gen_mrk_1417.py from the filings of "
                           "the registrant CIK 310158 (retro/README.md, 'MRK 2014-2017'). Method r2.")
FACTS["sources"] = dict(sorted({**BASE["sources"], **SOURCES}.items(), key=lambda kv: int(kv[0][2:])))
FACTS["history_vintages"] = BASE["history_vintages"] + VINTAGES
FACTS["prints"] = BASE["prints"] + PRINTS
FACTS["guides"] = BASE["guides"] + GUIDES
order = ["_doc_2008_2009", "_doc_2010_2013", "_doc_2014_2017", "ticker", "sources", "history_vintages", "prints", "guides", "dividends",
         "events", "company_names", "successor_issuers", "pending_deals", "splits", "distributions", "theme_readings", "rule_t",
         "price_basis"]
assert set(order) == set(FACTS), set(FACTS) ^ set(order)
FACTS = {k: FACTS[k] for k in order}
out = json.dumps(FACTS, indent=1, ensure_ascii=False) + "\n"
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        assert fh.read() == out, "the generated fact sheet differs from the committed one"
    print("MRK.json matches")
else:
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(out)
    print(f"wrote {OUT}: {len(PRINTS)} prints, {len(GUIDES)} guides, {len(VINTAGES)} vintages, {len(SOURCES)} sources added")
for y, t in sorted(TESTS.items()):
    print(f"  FY{y}: NI {t['ni']:,.0f}, one-offs {t['one']:,.0f} pre-tax, {t['one_at']:,.0f} after tax, recurring {t['rec']:,.0f}: {t['verdict']}")
for g in GUIDES:
    print(f"  {g['doc']:<16} FY{g['fy']} GAAP {g['eps_guide']} non-GAAP {g['eps_adj']} rev {g['rev_guide_usd_b']}")
ck = {p: sorted(set(v)) for p, v in CHECKLIST.items() if v}
with open(os.path.join(D, "checklist_mrk_1417.json"), "w", encoding="utf-8") as fh:
    json.dump(ck, fh, indent=1, ensure_ascii=False)
print(f"checklist: {sum(len(v) for v in ck.values())} strings in {len(ck)} files")
