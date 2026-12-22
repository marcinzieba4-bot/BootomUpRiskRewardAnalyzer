#!/usr/bin/env python3
"""
Generate retro/facts/GILD.json (Gilead Sciences, Inc., Nasdaq: GILD, CIK 882095) for 2008-2009 from the filings.

    python3 -I retro/generators/gild/gen_gild.py GILD_DIR [--check]

GILD_DIR is an edgar.py download directory (session scratchpad, never committed):
    python3 retro/tools/edgar.py index 882095 GILD_DIR
    python3 retro/tools/edgar.py fetch 882095 GILD_DIR --from 2006-10-01 --to 2010-03-05 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
    python3 retro/tools/edgar.py fetch 882095 GILD_DIR --from 1996-01-01 --to 2006-09-30 --forms 10-K 10-K405 10-K/A
    python3 retro/tools/edgar.py fetch 882095 GILD_DIR --from 2004-01-01 --to 2006-02-15 --forms 8-K
Every figure is read from its own labelled row, every rate is computed, every quoted sentence is asserted present in its own
filing, and GILD_DIR/checklist_gild.json is written for retro/tools/verbatim.py. Per-share figures and share counts are stored as
their filing prints them, with the filing's date (eps_published, shares_published): the builder's `splits` rules put them on the
AS_OF basis. Each source's date comes from EDGAR's acceptance time (UTC, converted to ET): accepted at or after 16:00 ET, the next
trading day. --check compares the output with the committed fact sheet. Later ranges append to this sheet: keep it byte-stable.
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
OUT = os.path.join(ROOT, "retro", "facts", "GILD.json")
ET = ZoneInfo("America/New_York")
D = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST = {}

sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402
_c = retro_tool.chart("GILD")
DAYS = sorted({dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
               for t, c in zip(_c["timestamp"], _c["indicators"]["quote"][0]["close"]) if c is not None})
ALLROWS = {r[3]: (r, "882095", D) for r in json.load(open(os.path.join(D, "allrows.json"), encoding="utf-8"))}


def dated(acc):
    """(published, filed text) by the acceptance-time rule."""
    r = ALLROWS[acc][0]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if r[1][11:19] in ("05:00:00", "04:00:00"):          # EDGAR gives the date only
        return day, f"filed {day} (EDGAR gives the filing date only)"
    hm = t.strftime("%H:%M")
    if hm >= "16:00":
        nxt = next(d for d in DAYS if d > day)
        return nxt, f"{t.strftime('%Y-%m-%d %H:%M')} ET, after the close"
    if hm < "09:30":
        return day, f"{t.strftime('%Y-%m-%d %H:%M')} ET, before the open"
    return day, f"{t.strftime('%Y-%m-%d %H:%M')} ET, during the session"


def path(sub, acc, pat):
    base = ALLROWS[acc][2]
    ps = sorted(glob.glob(os.path.join(base, sub, acc, pat)))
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
    t = tok.strip().replace("$", "").replace(",", "").replace(" ", "").replace("−", "-").rstrip("%")
    if t in ("—", "-", "–"):
        return 0.0
    neg = t.startswith("(") or t.startswith("-")
    t = t.strip("()-")
    v = float(t)
    return -v if neg else v


def cells(r):
    """The numeric cells of a converted row after its label ('(3 | )%' rejoined, footnote and '*' cells dropped)."""
    r = re.sub(r"\(([\d.,]+) \| \)%", r"(\1)%", r)
    out = []
    for c in r.split("|")[1:]:
        c = c.strip()
        if re.fullmatch(r"\$?\s*[(\-−]?\s*[\d,]+(\.\d+)?\s*\)?%?|—|-", c):
            out.append(num(c))
    return out


def rows_in(p, lo, hi, regex):
    """rows between lines lo and hi whose label matches regex (fullmatch)"""
    lines = text(p).split("\n")
    return [(i, l) for i, l in enumerate(lines[lo:hi], lo) if "|" in l and re.fullmatch(regex, l.split("|")[0].strip())]


def row(p, regex, nth=0, lo=0, hi=None):
    hits = rows_in(p, lo, hi if hi is not None else 10 ** 9, regex)
    assert len(hits) > nth, (p, regex, nth)
    i, l = hits[nth]
    quote(p, l)
    return cells(l), i


def line_index(p, regex, nth=0, lo=0):
    hits = [i for i, l in enumerate(text(p).split("\n")) if i >= lo and re.search(regex, l)]
    assert len(hits) > nth, (p, regex, nth)
    return hits[nth]


def sentence(p, regex):
    m = re.search(regex, norm(text(p)))
    assert m, (p, regex)
    return quote(p, m.group(0))


def url_for(acc, docfile):
    if docfile is None:                                   # the pre-2001 text submissions
        return f"https://www.sec.gov/Archives/edgar/data/882095/{acc}.txt"
    return f"https://www.sec.gov/Archives/edgar/data/882095/{acc.replace('-', '')}/{docfile}"


SOURCES = {}


def source(sid, acc, sub, pat, title, supports):
    p = path(sub, acc, pat)
    name = os.path.basename(p).split("__", 1)[1]
    doc = name.replace(".rows.txt", ".htm") if name.endswith(".rows.txt") else None
    pub, filed = dated(acc)
    SOURCES[sid] = {"published": pub, "filed": filed, "title": title, "url": url_for(acc, doc), "supports": supports}
    return p


def trow(p, regex, lo=0):
    """A row of a text filing: 'label.....  $1,234  (5,678)' -> its numbers (thousands), and its line."""
    for i, l in enumerate(text(p).split("\n")[lo:], lo):
        if re.match(r"\s*" + regex + r"[. ]*\s[ $(\d]", l) and re.search(r"\d\)?\s*$", l):
            quote(p, l.strip())
            tail = re.sub(r"^\s*" + regex + r"[. ]*", "", l)
            return [num(x) for x in re.findall(r"\(?[\d,]+\)?", tail)], i
    raise AssertionError((p, regex, lo))


pct = lambda a, b: round((a / b - 1) * 100, 1)
M = lambda x: round(x / 1000, 3)                         # $ thousands -> $ millions
BN = lambda x: round(x / 1e6, 6)                         # $ thousands -> $ billions

# ══════════════════════════════════════════════════════════════════
# 1. The 10-Ks: statements of operations and revenues by geography (rule T for 1997-2006; the vintages FY2006-FY2008)
# ══════════════════════════════════════════════════════════════════
TENK = {1999: ("0000912057-00-015150", "10-K405__1"), 2000: ("0000912057-01-007841", "10-K__a2041233z10-k.txt"),
        2001: ("0000912057-02-011690", "10-K__*.rows.txt"), 2002: ("0001047469-03-008695", "10-K__*.rows.txt"),
        2003: ("0001104659-04-007080", "10-K__*.rows.txt"), 2004: ("0001104659-05-010858", "10-K__*.rows.txt"),
        2005: ("0001193125-06-045128", "10-K__*.rows.txt"), 2006: ("0001193125-07-041203", "10-K__*.rows.txt"),
        2007: ("0001193125-08-040255", "10-K__*.rows.txt"), 2008: ("0001193125-09-040769", "10-K__*.rows.txt")}
TENK_ID = {fy: f"GD{i + 1}" for i, fy in enumerate(sorted(TENK))}          # GD1 (FY1999) .. GD10 (FY2008)
P10K = {fy: source(TENK_ID[fy], acc, "tenk", pat, f"Gilead Sciences, Inc. FY{fy} 10-K" + ("405" if fy == 1999 else ""),
                   "statements of operations, revenues by geographic region"
                   + (", selected financial data, cash flows, product sales, risk factors" if fy >= 2006 else ""))
        for fy, (acc, pat) in TENK.items()}


def statement(fy):
    """{year: product sales, total revenues, cost of goods sold, income before taxes, taxes} ($ thousands; three years)."""
    p, years = P10K[fy], (fy, fy - 1, fy - 2)
    if fy <= 2000:
        ps, i = trow(p, r"Product sales, net")
        tot, i = trow(p, r"Total revenues", i)
        cos, i = trow(p, r"Cost of goods sold", i)
        pre, i = trow(p, r"unconsolidated affiliate" if fy == 1999 else r"in accounting principle", i)
        tax, i = trow(p, r"Provision for income taxes", i)
    else:
        ps, i = row(p, r"Product sales(, net)?")
        tot, i = row(p, r"Total revenues", 0, i)
        cos, i = row(p, r"Cost of goods sold", 0, i)
        pre, i = row(p, r"Income \(loss\) before provision for .*", 0, i)
        tax, i = row(p, r"Provision for .*income taxes", 0, i)
    for v in (ps, tot, cos, pre, tax):
        assert len(v) == 3, (fy, v)
    return {y: {"product": ps[k], "total": tot[k], "cos": cos[k], "pretax": pre[k], "taxes": tax[k]} for k, y in enumerate(years)}


ST = {fy: statement(fy) for fy in TENK}


def geography(fy):
    """The note's revenues by geographic region: {year: (United States, total)} ($ thousands)."""
    p, years = P10K[fy], (fy, fy - 1, fy - 2)
    if fy <= 2000:
        us, i = trow(p, r"United States", line_index(p, r"(?i)by geographic region"))
        tot, _ = trow(p, r"Consolidated total", i)
    else:
        us, i = row(p, r"United States", 0, line_index(p, r"by geographic region|attributed to countries based on ship-to"))
        tot, j = row(p, r"(Consolidated t|T)otal revenues", 0, i)
        assert j - i < 14, (fy, i, j)
    assert len(us) == len(tot) == 3 and all(tot[k] == ST[fy][y]["total"] for k, y in enumerate(years)), (fy, us, tot)
    return {y: (us[k], tot[k]) for k, y in enumerate(years)}


GEO = {fy: geography(fy) for fy in TENK}

# ══════════════════════════════════════════════════════════════════
# 2. Rule T (the vintage public on 2008-01-04 is the FY2006 10-K): each change from the latest 10-K published by then that
#    reports both years: total revenues 1997-2006 (1997 from the FY2000 10-K's selected data), the rest 1998-2006 (the FY1999
#    10-K405, the first after the NeXstar pooling, starts with 1997)
# ══════════════════════════════════════════════════════════════════
RT_UNITS = {"us": (1, False), "intl": (1, False), "sales": (1, False), "gross_margin": (10, False), "pretax_margin": (10, False)}


def rt_value(k, r):
    if k == "us":
        return round((r["us_m"][1] / r["us_m"][0] - 1) * 100, 2)
    if k == "intl":
        (u0, u1), (t0, t1) = r["us_m"], r["total_m"]
        return round(((t1 - u1) / (t0 - u0) - 1) * 100, 2)
    if k == "sales":
        return round((r["sales_m"][1] / r["sales_m"][0] - 1) * 100, 2)
    if k == "gross_margin":
        (a0, a1), (c0, c1) = r["product_m"], r["cost_of_sales_m"]
        return round(((a1 - c1) / a1 - (a0 - c0) / a0) * 10000, 1)
    (a0, a1), (p0, p1) = r["sales_m"], r["pretax_m"]
    return round((p1 / a1 - p0 / a0) * 10000, 1)


_sel, _ = trow(P10K[2000], r"Total revenues")
assert len(_sel) == 5 and [_sel[0], _sel[1], _sel[2]] == [ST[2000][y]["total"] for y in (2000, 1999, 1998)], _sel
RT = {k: {} for k in RT_UNITS}
RT["sales"]["1997"] = {"sales_m": [M(_sel[4]), M(_sel[3])], "source": TENK_ID[2000]}
for y in range(1998, 2007):
    fy = max(f for f in ST if f <= 2006 and y in ST[f] and y - 1 in ST[f])
    s, g = ST[fy], GEO[fy]
    pair = lambda k: [M(s[y - 1][k]), M(s[y][k])]
    geo_raw = {"us_m": [M(g[y - 1][0]), M(g[y][0])], "total_m": [M(g[y - 1][1]), M(g[y][1])], "source": TENK_ID[fy]}
    RT["us"][str(y)], RT["intl"][str(y)] = dict(geo_raw), dict(geo_raw)
    RT["sales"][str(y)] = {"sales_m": pair("total"), "source": TENK_ID[fy]}
    RT["gross_margin"][str(y)] = {"product_m": pair("product"), "cost_of_sales_m": pair("cos"), "source": TENK_ID[fy]}
    RT["pretax_margin"][str(y)] = {"sales_m": pair("total"), "pretax_m": pair("pretax"), "source": TENK_ID[fy]}


def thresholds(k, values):
    unit, lower = RT_UNITS[k]
    v = sorted(values)
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
    rnd = lambda x: math.floor(x / unit + 0.5) * unit
    return dict(zip(("BEAR", "BASE", "BULL", "XBULL"), (rnd(worst + (worst - med)), rnd(worst), rnd(med), rnd(best))))


RULE_T = {"_doc": ("Rule T over the changes of the decade to the vintage public on 2008-01-04 (the FY2006 10-K), each from the latest "
                   "10-K published by then that reports both years: total revenues 1997-2006 (1997 from the FY2000 10-K's selected "
                   "data); U.S. and international revenues (the geographic note: all revenues by the customer's or partner's location, "
                   "international the total less the United States), the gross margin on product sales (product sales less cost of goods "
                   "sold) and the pre-tax margin on total revenues 1998-2006 (the FY1999 10-K405, after the NeXstar pooling, starts "
                   "with 1997). XBULL is the best change, BULL the median, BASE the worst, BEAR one median-to-worst step beyond the "
                   "worst; rounded half up to whole percent and to 10 bp. Seams stay in, as published: the 2001 gains on the sale of "
                   "the oncology assets, the 2003 and 2006 purchased in-process research and development, all in the pre-tax margin, "
                   "and the FY2005 10-K's move of product-related contract revenue to ship-to location")}
for k, (unit, lower) in RT_UNITS.items():
    vals = {y: rt_value(k, r) for y, r in RT[k].items()}
    RULE_T[k] = {"unit": unit, "lower_is_better": lower, "values": vals, "raw": RT[k],
                 "thresholds": thresholds(k, list(vals.values()))}

# ══════════════════════════════════════════════════════════════════
# 3. The company's figures excluding only one-offs, 2002-2006 (the Q4 releases of 2003-2006), and the 2-for-1 splits
# ══════════════════════════════════════════════════════════════════
Q4REL = {2003: ("GD11", "0001104659-04-002120"), 2004: ("GD12", "0001104659-05-002943"),
         2005: ("GD13", "0001193125-06-015128"), 2006: ("GD14", "0001193125-07-017366")}
PQ4 = {fy: source(sid, acc, "eightk", "EX-99.1__*.rows.txt", f"Gilead Sciences, Inc. Q4 {fy} earnings release (8-K, exhibit 99.1)",
                  "full-year non-GAAP net income and EPS excluding only the year's one-off items, with the diluted share count")
       for fy, (sid, acc) in Q4REL.items()}


def adjusted(fy):
    """The full-year non-GAAP reconciliation: {year: (net income, diluted EPS, diluted shares)}, as printed."""
    p = PQ4[fy]
    if fy == 2006:
        i = line_index(p, r"^RECONCILIATION OF GAAP TO NON-GAAP NET INCOME")
        get = lambda rx: row(p, rx, 0, i)[0][1]
        return {2006: (get(r"Net income \(Non-GAAP\)"), get(r"Net income per share - diluted \(Non-GAAP\)"),
                       get(r"Shares used in per share calculation - diluted \(Non-GAAP\)"))}
    hits = [i for i, l in enumerate(text(p).split("\n")) if re.search(r"^GAAP \| Adjustments? ?\(1\) \| Non-GAAP", l)]
    i = hits[-1]                                                                      # the full-year table is the last
    ni = row(p, r"Net income( \(loss\))?", 0, i)[0]
    eps = row(p, r"Net income( \(loss\))? per share - diluted.*", 0, i)[0]
    sh = row(p, r"Shares used in per share calculation - diluted.*", 0, i)[0]
    assert len(ni) == 4 and len(sh) == 3 and len(eps) in (3, 4), (fy, ni, eps, sh)
    return {fy: (ni[2], eps[-2], sh[1]), fy - 1: (ni[3], eps[-1], sh[2])}


ADJ = {fy: adjusted(fy) for fy in Q4REL}
assert ADJ[2003][2003][1] == 1.41 and ADJ[2004][2003][1] == 0.71 and ADJ[2003][2002][1] == 0.43
assert ADJ[2004][2004][1] == ADJ[2005][2004][1] == 0.96 and ADJ[2005][2005][1] == 1.66 and ADJ[2006][2006][1] == 2.52
for fy, ys in ADJ.items():                                # each figure is its net income over its share count (convertible interest aside)
    for y, (n, e, s) in ys.items():
        assert abs(n / s - e) < 0.09, (fy, y, n / s, e)
ADJ_OF = {2002: 2003, 2003: 2004, 2004: 2005, 2005: 2005, 2006: 2006}     # the latest Q4 release that states the year's figure
ONEOFF = {
    "2002": ("$0.43 excluding the $16.0M loss on the sale of the OSI shares: '" + sentence(PQ4[2003],
             r"The non-GAAP results for the year ended December 31, 2002 exclude the \$16\.0 million non-operating loss realized upon "
             r"the third quarter 2002 sale of Gilead’s shares in OSI Pharmaceuticals\.") + "' (GAAP $0.35)"),
    "2003": ("$1.41 ($0.71 as the Q4 2004 release restates it for the 2004 split) where GAAP is a loss of $(0.36): '" + sentence(PQ4[2003],
             r"Excluding these items, non-GAAP earnings would have been \$302\.8 million, or \$1\.41 per diluted share, for the year "
             r"ended December 31, 2003") + "' (the $488.6M Triangle in-process research and development charge, a $13.2M reimbursement, "
             "$10.9M of impairments and write-downs and the $111.6M tax benefit of the valuation allowance)"),
    "2004": ("$0.96: '" + sentence(PQ4[2004], r"For the year ended December 31, 2004, non-GAAP net income was \$441\.4 million, or \$0\.96 "
             r"per diluted share, which excludes the impact of the \$20\.6 million pre-tax gain related to our warrants in Eyetech "
             r"Pharmaceuticals, Inc\., recorded in the first quarter; and the \$7\.4 million make-whole payment") + "' (GAAP $0.99)"),
    "2005": "$1.66 excluding the $25.1M tax benefit of the foreign earnings repatriation (the Q4 2005 release's full-year table; GAAP $1.72)",
    "2006": ("$2.52 where GAAP is a loss of $(2.59): '" + sentence(PQ4[2006], r"Non-GAAP net income and net income per diluted share for 2006 "
             r"periods are presented excluding the impact of the IPR&D charges incurred in connection with the acquisitions of Corus and "
             r"Myogen\.") + "' '" + sentence(PQ4[2006], r"Non-GAAP financial information does not exclude stock-based compensation expense "
             r"resulting from Gilead's adoption of SFAS 123\(R\) on January 1, 2006\.") + "'"),
}

S8K = source("GD15", "0001193125-07-111856", "eightk", "8-K__*.rows.txt", "Gilead Sciences, Inc. 8-K of 2007-05-11 (Item 8.01: the "
             "two-for-one stock split)", "the 2-for-1 split distributed on or about 2007-06-22")
SPLITS = [
    {"effective": "2001-02-22", "ratio": 2, "source": "GD3", "published": SOURCES["GD3"]["published"],
     "quote": quote(P10K[2001], "On February 22, 2001 and on March 8, 2002, the Company implemented two-for-one stock splits in the form of stock dividends."),
     "note": "before every per-share figure of the fact sheet: it restates nothing"},
    {"effective": "2002-03-08", "ratio": 2, "source": "GD3", "published": SOURCES["GD3"]["published"],
     "quote": "On February 22, 2001 and on March 8, 2002, the Company implemented two-for-one stock splits in the form of stock dividends.",
     "note": "before every per-share figure of the fact sheet: it restates nothing"},
    {"effective": "2004-09-07", "ratio": 2, "source": "GD8", "published": SOURCES["GD8"]["published"],
     "quote": quote(P10K[2006], "On March 8, 2002 and September 3, 2004, we implemented two-for-one stock splits in the form of a stock dividend."),
     "note": "effective is the price data's first split-adjusted session, the trading day after the distribution"},
    {"effective": "2007-06-25", "ratio": 2, "source": "GD15", "published": SOURCES["GD15"]["published"],
     "quote": quote(S8K, "The stock dividend will be distributed on or about June 22, 2007."),
     "note": "effective is the price data's first split-adjusted session, the trading day after the distribution"},
]

# ══════════════════════════════════════════════════════════════════
# 4. The earnings releases (8-K Item 2.02, exhibit 99.1), all accepted after the close
# ══════════════════════════════════════════════════════════════════
REL = [  # quarter, accession, source id, next print
    ("Q2 2007", "0001193125-07-158167", "GD16", "Q3 2007 print (mid-October)"),
    ("Q3 2007", "0001193125-07-221257", "GD17", "Q4 2007 print (late January)"),
    ("Q4 2007", "0001193125-08-010552", "GD18", "Q1 2008 print (mid-April)"),
    ("Q1 2008", "0001193125-08-082750", "GD19", "Q2 2008 print (mid-July)"),
    ("Q2 2008", "0001193125-08-152812", "GD20", "Q3 2008 print (mid-October)"),
    ("Q3 2008", "0001193125-08-211629", "GD21", "Q4 2008 print (late January)"),
    ("Q4 2008", "0001193125-09-012066", "GD22", "Q1 2009 print (mid-April)"),
    ("Q1 2009", "0001193125-09-083528", "GD23", "Q2 2009 print (mid-July)"),
    ("Q2 2009", "0001193125-09-152259", "GD24", "Q3 2009 print (mid-October)"),
    ("Q3 2009", "0001193125-09-210344", "GD25", "Q4 2009 print (late January)"),
]
PREL = {q: source(sid, acc, "eightk", "EX-99.1__*.rows.txt", f"Gilead Sciences, Inc. {q} earnings release (8-K Item 2.02, exhibit 99.1)",
                  "statement of operations, non-GAAP reconciliation, product sales by region, the currency effect")
        for q, acc, sid, _ in REL}
QEND = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
ORD = {1: "first", 2: "second", 3: "third", 4: "fourth"}


def release(q):
    """The release's figures ($ thousands; columns: quarter, year-ago quarter[, year to date, year-ago])."""
    p = PREL[q]
    i = line_index(p, r"^CONDENSED CONSOLIDATED STATEMENTS OF (OPERATIONS|INCOME)")
    out = {}
    for k, rx in (("product", r"Product sales"), ("total", r"Total revenues"), ("cos", r"Cost of goods sold.*"),
                  ("pretax", r"Income (\(loss\) )?before provision for income taxes"), ("taxes", r"Provision for income taxes.*"),
                  ("eps", r"Net income (\(loss\) )?per share.*- diluted.*"), ("shares", r"Shares used in per share calculation - diluted")):
        out[k], i = row(p, rx, 0, i)
    n = len(out["product"])
    assert n in (2, 4) and all(len(v) == n for v in out.values()), (q, out)
    out["nongaap"] = row(p, r"Net income (\(loss\) )?per share.*- diluted \(Non-GAAP\).*", 0, i)[0]
    j = line_index(p, r"^PRODUCT SALES SUMMARY", 0, i)
    tot, _ = row(p, r"Total product sales", 0, j)
    assert tot == out["product"], (q, tot)
    L = [l.split("|")[0].strip() for l in text(p).split("\n")[j:]]
    if any(l.startswith("Total Antiviral products") for l in L):
        reg = {r: row(p, rf"Total Antiviral products – {r}", 0, j)[0] for r in ("U.S.", "Europe", "Other International")}
    else:                                                 # to Q1 2008 the table totals the HIV products; Hepsera is beside them
        reg = {r: [a + b for a, b in zip(row(p, rf"Total HIV products – {r}", 0, j)[0], row(p, rf"Hepsera – {r}", 0, j)[0])]
               for r in ("U.S.", "Europe", "Other International")}
    out["us"], out["intl"] = reg["U.S."], [a + b for a, b in zip(reg["Europe"], reg["Other International"])]
    return out


R = {q: release(q) for q, *_ in REL}
PRINTS = []
for q, acc, sid, nxt in REL:
    fy, qn = int(q[3:]), int(q[1])
    pub, filed = dated(acc)
    assert "after the close" in filed, (q, filed)
    r, p = R[q], PREL[q]
    m = re.search(rf"[^.]*net foreign currency exchange impact on {ORD[qn]} quarter {fy} revenues and pre-tax earnings, which includes revenues and "
                  r"expenses generated from outside the United States, was an? (favorable|unfavorable) \$([\d.]+) million", norm(text(p)))
    fx = None
    if m:
        fx = float(m.group(2)) * (1 if m.group(1) == "favorable" else -1)
        fxq = quote(p, m.group(0)[m.group(0).index("net foreign"):])
    assert bool(m) == (pub > "2008-02-01"), (q, "the releases state the currency effect on revenues from Q1 2008")
    t, t0 = r["total"][:2]
    rep = pct(t, t0)
    lc = rep if fx is None else round(((t / 1000 - fx) / (t0 / 1000) - 1) * 100, 1)
    gm, gm0 = [(r["product"][k] - r["cos"][k]) / r["product"][k] * 100 for k in (0, 1)]
    tm, tm0 = [r["pretax"][k] / r["total"][k] * 100 for k in (0, 1)]
    cash = [s for s in re.findall(r"[^.]*(?:\.\d[^.]*)*\.", norm(text(p))) if re.search(r"repurchase", s) and "$" in s and "risks" not in s.lower()]
    cash = [quote(p, re.sub(r"^\s*(Share Repurchase Program|Corporate Highlights) ", "", s).strip()) for s in cash if len(s) < 420][:1]
    note = ""
    if q == "Q2 2009":
        note = "'" + sentence(p, r"Gilead’s operating results include the results of CV Therapeutics, Inc\. \(CV Therapeutics\) beginning on "
                              r"the acquisition date of April 15, 2009\.") + "'"
    if fy == 2009:
        note += ("; " if note else "") + ("the year-ago pre-tax income and EPS are the release's own columns, revised by the company for the 2009 "
                                          "change in accounting for its convertible notes")
    rec = {"quarter": q, "fy": fy, "q": qn, "published": pub, "source": sid, "release": f"{dt.date.fromisoformat(pub):%b %-d}",
           "release_time": f"8-K accepted {filed}; public before the open of {pub}", "period_end": f"{fy}-{QEND[qn]}",
           "raw": {"rev_m": M(t), "rev_prior_m": M(t0), "product_m": M(r["product"][0]), "product_prior_m": M(r["product"][1]),
                   "cos_m": M(r["cos"][0]), "cos_prior_m": M(r["cos"][1]), "pretax_m": M(r["pretax"][0]), "pretax_prior_m": M(r["pretax"][1]),
                   "us_m": M(r["us"][0]), "us_prior_m": M(r["us"][1]), "intl_m": M(r["intl"][0]), "intl_prior_m": M(r["intl"][1]),
                   "fx_m": fx, "diluted_shares_m": M(r["shares"][0])},
           "sales_b": round(t / 1e6, 3), "sales_pct": rep, "us_pct": pct(*r["us"][:2]), "intl_pct": pct(*r["intl"][:2]),
           "geo_note": (f"U.S. antiviral product sales ${r['us'][0] / 1000:,.1f}M {pct(*r['us'][:2]):+.1f}%, Europe and other international "
                        f"${r['intl'][0] / 1000:,.1f}M {pct(*r['intl'][:2]):+.1f}% (the release's product sales summary)"),
           "gross_margin": round(gm, 2), "gross_margin_bp": round((gm - gm0) * 100, 1), "pretax_margin": round(tm, 2),
           "pretax_margin_bp": round((tm - tm0) * 100, 1), "eps_q": r["eps"][0], "eps_q_prior": r["eps"][1],
           "diluted_shares_m": M(r["shares"][0]), "lc_pct": lc, "lc_stated": fx is not None,
           "lc_note": (f"total revenues {rep:+.1f}% as reported; '{fxq}' against the year-ago quarter, so {lc:+.1f}% excluding it" if fx is not None
                       else f"total revenues {rep:+.1f}% as reported (the release states no currency effect on revenues)"),
           "cash_return_text": ("no cash dividend; '" + cash[0] + "'") if cash else "no cash dividend; the release states no repurchase amount",
           "next_print": nxt,
           "eps_note": (f"GAAP diluted EPS ${r['eps'][0]:.2f} against {'$%.2f' % r['eps'][1] if r['eps'][1] >= 0 else '$(%.2f)' % -r['eps'][1]}; the "
                        f"company's non-GAAP ${r['nongaap'][0]:.2f} is shown only (it removes stock-based compensation, which recurs)")}
    if note:
        rec["note"] = note
    if qn == 4:
        c = {k: v[2:] for k, v in r.items()}
        y = f"FY{fy % 100:02d}"
        rec["fy_actual"] = {
            "fy": fy, "fy_label": y, "eps_gaap": c["eps"][0], "eps_normalized": c["eps"][0], "revenue_usd_b": BN(c["total"][0]),
            "diluted_shares_m": M(c["shares"][0]), "pretax_margin": round(c["pretax"][0] / c["total"][0] * 100, 2),
            "pretax_margin_note": f"{y} income before taxes ${c['pretax'][0] / 1000:,.1f}M / total revenues ${c['total'][0] / 1000:,.1f}M ({q} release)",
            "gross_margin": round((c["product"][0] - c["cos"][0]) / c["product"][0] * 100, 2), "sales_growth": pct(*c["total"]),
            "us_pct": pct(*c["us"]), "intl_pct": pct(*c["intl"]), "geo_basis": "antiviral product sales",
            "tax_rate": round(c["taxes"][0] / c["pretax"][0], 4),
            "tax_note": f"{y} provision ${c['taxes'][0] / 1000:,.1f}M / pre-tax ${c['pretax'][0] / 1000:,.1f}M",
            "normalization_note": (f"{y} ${c['eps'][0]:.2f} GAAP diluted EPS from the {q} release (the company's non-GAAP ${c['nongaap'][0]:.2f} "
                                   "also removes stock-based compensation, which recurs: shown only)")}
    PRINTS.append(rec)

# ══════════════════════════════════════════════════════════════════
# 5. The history vintages (FY2006, FY2007, FY2008 10-Ks)
# ══════════════════════════════════════════════════════════════════
def selected(fy):
    p = P10K[fy]
    i = line_index(p, r"^SELECTED CONSOLIDATED FINANCIAL DATA")
    get = lambda rx: dict(zip(range(fy, fy - 5, -1), row(p, rx, 0, i, i + 34)[0]))
    out = {"total": get(r"Total revenues.*"), "eps": get(r"Net income \(loss\) per share—diluted.*"),
           "shares": get(r"Shares used in per share calculation—diluted.*"), "cash": get(r"Cash, cash equivalents and marketable securities")}
    assert all(len(v) == 5 for v in out.values()), (fy, out)
    return out


SEL = {fy: selected(fy) for fy in (2006, 2007, 2008)}
_n01 = quote(P10K[2001], "During 2001, we completed the sale of our oncology assets and related technology to OSI and recorded a non-operating "
             "gain of $157.8 million. We also recorded a non-operating gain in 2001 of $8.8 million from the sale of our 49 percent interest in Proligo.")
EXCL_2001 = ("a year distorted by one-off benefits: net income $52.3M ($0.26 a diluted share on the basis of the FY2001 10-K) with '" + _n01 +
             "' ($166.6M of gains, more than the $57.4M of pre-tax income: without them the year is a loss; the mirror of the AAPL FY2002 test); "
             "no figure without them is in a filing read, and 1997-2000 are losses, so the history and the P/E window start with 2002 "
             "(the ACN FY02 and MU rule)")
assert ST[2001][2001]["pretax"] == 57447 and row(P10K[2001], r"Net income/\(loss\) per share—diluted")[0][0] == 0.26
assert all(x < 0 for x in row(P10K[2001], r"Net income/\(loss\)")[0][1:])
RISKS = {2006: (r"Substantially all of our revenues are derived from sales of a limited number of products\.",
                r"As generic HIV products are introduced into major markets, our ability to maintain pricing may be affected\."),
         2007: (r"A substantial portion of our revenues is derived from sales of a limited number of products\.",
                r"As generic HIV products are introduced into major markets, our ability to maintain pricing may be affected\."),
         2008: (r"A substantial portion of our revenues is derived from sales of our HIV products\.",
                r"As generic HIV products are introduced into major markets, our ability to maintain pricing and market share may be affected\.")}
NORMALIZATION = ("diluted EPS, each figure as its filing prints it and put on the AS_OF share basis: 2002-2006 the company's own full-year figures, "
                 "which exclude only the year's one-off items (method r2: a one-off with a company-published figure without it uses that figure), "
                 "each from the latest Q4 release that states it: ")
LATER = ("; from 2007 the company's non-GAAP EPS also removes stock-based compensation, which recurs, so it is shown only (the AVGO, PFE, V "
         "and AMGN rule), its 2006 comparatives on that basis included, and GAAP stands: ")


def vintage(fy):
    p, s = P10K[fy], ST[fy]
    pub = SOURCES[TENK_ID[fy]]["published"]
    eps, epub, esrc, gaap, rev, rsrc, sh, spub, ssrc = ({} for _ in range(9))
    for y in range(2002, fy + 1):
        k = str(y)
        f = max(x for x in SEL if x <= fy and y in SEL[x]["total"])
        rev[k], rsrc[k] = BN(SEL[f]["total"][y]), TENK_ID[f]
        gaap[k] = SEL[f]["eps"][y]
        if y in ADJ_OF:
            q4 = ADJ_OF[y]
            eps[k], esrc[k] = ADJ[q4][y][1], Q4REL[q4][0]
            if gaap[k] < 0:                              # a loss year's GAAP count leaves the dilutive securities out: the reconciliation's count
                sh[k], ssrc[k] = M(ADJ[q4][y][2]), Q4REL[q4][0]
        else:
            eps[k], esrc[k] = gaap[k], TENK_ID[f]
        if k not in sh:
            sh[k], ssrc[k] = M(SEL[f]["shares"][y]), TENK_ID[f]
        epub[k], spub[k] = SOURCES[esrc[k]]["published"], SOURCES[ssrc[k]]["published"]
    c, c0 = s[fy], s[fy - 1]
    i = line_index(p, r"^Net cash provided by operating activities \|")
    ocf = row(p, r"Net cash provided by operating activities", 0, i)[0][0]
    capex = row(p, r"Capital expenditures and other", 0, i)[0][0]
    buy = row(p, r"Repurchases? of common stock.*", 0, i)[0][0]
    y = f"FY{fy % 100:02d}"
    ipr = 2394051 if fy == 2006 else 0
    if ipr:
        assert row(p, r"Purchased in-process research and development.*")[0][0] == ipr
    pre = c["pretax"] + ipr
    names = [("Truvada", r"Truvada"), ("Atripla", r"Atripla"), ("Viread", r"Viread"), ("Hepsera", r"Hepsera"), ("AmBisome", r"AmBisome")]
    j = line_index(p, r"^Total product sales \|", 1) - 14
    grp, a1, a0 = [], 0.0, 0.0
    for n, rx in names:
        v = row(p, rx, 0, j, j + 15)[0]
        prior = v[2] if len(v) >= 4 and n != "Atripla" else None
        cur = v[0]
        prior = {"Atripla": {2006: 0.0, 2007: 205729.0, 2008: 903381.0}[fy]}.get(n, prior)
        quote(p, f"{n} | {cur:,.0f}")
        grp.append([n, BN(cur), pct(cur, prior) if prior else None])
        a1, a0 = a1 + cur, a0 + prior
    grp.append(["Emtriva and other products", BN(c["product"] - a1), pct(c["product"] - a1, c0["product"] - a0)])
    grp.append(["Royalty, contract and other", BN(c["total"] - c["product"]), pct(c["total"] - c["product"], c0["total"] - c0["product"])])
    grp.sort(key=lambda g: -g[1])
    assert abs(sum(g[1] for g in grp) - c["total"] / 1e6) < 1e-6 and all(g[1] > 0 for g in grp), (fy, grp)
    g = GEO[fy]
    opening = sentence(p, r"Gilead Sciences, Inc\. \(Gilead, we(, us)? or our\), incorporated in Delaware on June 22, 1987, is a biopharmaceutical "
                       r"company that discovers, develops and commercializes innovative therapeutics in areas of unmet medical need\.")
    r1, r2 = (sentence(p, x) for x in RISKS[fy])
    assert "cyclical" not in text(p).lower(), fy
    sentence(p, r"No cash dividends have been declared or paid on our common stock\." if fy < 2008 else r"[^.]*(never|not) (declared|paid)[^.]*dividends[^.]*\.")
    later = "; ".join(f"FY{k % 100:02d} ${gaap[str(k)]:.2f}" for k in range(2007, fy + 1))
    ids = sorted({*rsrc.values(), *esrc.values(), *ssrc.values()}, key=lambda x: int(x[2:]))
    return {"published": pub, "sources": ids, "company": "Gilead Sciences, Inc.", "exchange": "Nasdaq", "fy_label": y,
            "business_line": "biopharmaceuticals (antivirals for HIV and hepatitis B, AmBisome, royalties on partners' products)",
            "eps_gaap": gaap, "eps_normalized": eps, "eps_published": epub, "eps_sources": esrc, "revenue_usd_b": rev, "revenue_sources": rsrc,
            "revenue_label": "total revenues", "diluted_shares_m": sh, "shares_published": spub, "shares_sources": ssrc,
            "shares_note": "diluted shares used in the per-share calculation, millions; 2003 and 2006 (GAAP losses) the count of the company's reconciliation",
            "margin_signal_name": "Pre-tax margin change", "prev_fy_pretax_margin": round(pre / c["total"] * 100, 2),
            "prev_fy_pretax_margin_note": (f"{y}: the FY{fy} 10-K's loss before taxes of ${-c['pretax'] / 1000:,.1f}M without its ${ipr / 1000:,.1f}M of purchased in-process research and "
                                           f"development, on total revenues ${c['total'] / 1000:,.1f}M" if ipr else
                                           f"{y} income before taxes ${pre / 1000:,.1f}M / total revenues ${c['total'] / 1000:,.1f}M (FY{fy} 10-K)"),
            "prev_fy_gross_margin": round((c["product"] - c["cos"]) / c["product"] * 100, 2), "prev_fy_sales_growth": pct(c["total"], c0["total"]),
            "prev_fy_us_pct": pct(g[fy][0], g[fy - 1][0]), "prev_fy_intl_pct": pct(g[fy][1] - g[fy][0], g[fy - 1][1] - g[fy - 1][0]),
            "geo_basis": "revenues by geography", "tax_rate": round(c["taxes"] / pre, 4),
            "tax_note": (f"{y} provision ${c['taxes'] / 1000:,.1f}M on the pre-tax figure above (FY{fy} 10-K)" if ipr else
                                                                          f"{y} provision ${c['taxes'] / 1000:,.1f}M / pre-tax ${pre / 1000:,.1f}M (FY{fy} 10-K)"), "fcf_label": y,
            "fcf_b": round((ocf + capex) / 1e6, 2),
            "fcf_note": f"net cash provided by operating activities ${ocf / 1000:,.1f}M less capital expenditures and other ${-capex / 1000:,.1f}M",
            "cash_b": round(SEL[fy]["cash"][fy] / 1e6, 2), "cash_note": f"cash, cash equivalents and marketable securities ${SEL[fy]['cash'][fy] / 1000:,.1f}M at year-end",
            "dividend_annual": 0.0, "dividend_note": "no cash dividend has been declared or paid (each 10-K)",
            "cash_return_text": f"no cash dividend; repurchases of common stock ${-buy / 1000:,.1f}M in {fy} (FY{fy} 10-K, statement of cash flows)",
            "groups": grp, "groups_basis": f"{y} product sales by product and other revenues (FY{fy} 10-K)",
            "why": f"'{opening}' (FY{fy} 10-K, Item 1); its risk factors: '{r1}' and '{r2}'; the 10-K nowhere calls the business cyclical",
            "pe_window_start": "2002-01-01", "eps_first_excluded": {"2001": EXCL_2001},
            "normalization": NORMALIZATION + "; ".join(f"FY{k[2:]} {v}" for k, v in ONEOFF.items()) + (LATER + later if later else "")}


VINTAGES = [vintage(fy) for fy in (2006, 2007, 2008)]
for v, rec in zip(VINTAGES[1:], [p for p in PRINTS if "fy_actual" in p]):       # each Q4 release's year equals the 10-K that follows
    a, k = rec["fy_actual"], str(rec["fy"])
    assert (a["eps_normalized"], a["revenue_usd_b"], a["diluted_shares_m"]) == (v["eps_normalized"][k], v["revenue_usd_b"][k], v["diluted_shares_m"][k])

FACTS = {
    "_doc_2008_2009": ("Gilead Sciences, Inc. (Nasdaq: GILD) 2008-2009, generated by retro/generators/gild/gen_gild.py from the filings of CIK 882095 "
                       "(retro/README.md, 'GILD'). Method r2; every value carries a source whose 'published' date is the acceptance-time rule's; "
                       "per-share figures as printed, put on the AS_OF basis by the splits records."),
    "ticker": "GILD",
    "sources": dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:]))),
    "history_vintages": VINTAGES, "prints": PRINTS, "guides": [], "dividends": [], "events": [], "company_names": [],
    "splits": SPLITS, "rule_t": RULE_T,
    "price_basis": ("Yahoo's GILD series is adjusted for 2-for-1 splits on 2001-02-22, 2002-03-08, 2004-09-07, 2007-06-25 and one after the range; the builder "
                    "multiplies Yahoo's close by the factors after AS_OF, so the close on AS_OF is as traded and the window's earlier days share its basis"),
}
out = json.dumps(FACTS, indent=1, ensure_ascii=False) + "\n"
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        assert fh.read() == out, "the generated fact sheet differs from the committed one"
    print("GILD.json matches")
else:
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(out)
    print(f"wrote {OUT}: {len(PRINTS)} prints, {len(VINTAGES)} vintages, {len(SOURCES)} sources")
ck = {p: sorted(set(v)) for p, v in CHECKLIST.items() if v}
with open(os.path.join(D, "checklist_gild.json"), "w", encoding="utf-8") as fh:
    json.dump(ck, fh, indent=1, ensure_ascii=False)
print(f"checklist: {sum(len(v) for v in ck.values())} strings in {len(ck)} files")
