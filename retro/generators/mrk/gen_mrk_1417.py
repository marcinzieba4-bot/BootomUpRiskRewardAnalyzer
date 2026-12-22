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
for p in PRINTS:
    print(p["quarter"], p["published"], p["sales_pct"], p["lc_pct"], p["us_pct"], p["intl_pct"], p["eps_q"], p.get("fy_actual", {}).get("eps_gaap"))
