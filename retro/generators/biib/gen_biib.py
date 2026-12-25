#!/usr/bin/env python3
"""
Generate retro/facts/BIIB.json (Biogen Idec Inc., Nasdaq: BIIB, CIK 875045) for 2008-2009 from the filings.

    python3 -I retro/generators/biib/gen_biib.py BIIB_DIR [--check]

BIIB_DIR is an edgar.py download directory (session scratchpad, never committed):
    python3 retro/tools/edgar.py index 875045 BIIB_DIR
    python3 retro/tools/edgar.py fetch 875045 BIIB_DIR --from 2006-10-01 --to 2010-03-05 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
    python3 retro/tools/edgar.py fetch 875045 BIIB_DIR --from 1997-01-01 --to 2006-09-30 --forms 10-K 10-K405 10-K/A 10-K405/A
    python3 retro/tools/edgar.py fetch 875045 BIIB_DIR --from 2003-11-01 --to 2006-09-30 --forms 8-K 8-K/A
Every figure is read from its own labelled row, every rate is computed, every quoted sentence is asserted present in its own filing, and
BIIB_DIR/checklist_biib.json is written for retro/tools/verbatim.py. The registrant is the former IDEC Pharmaceuticals Corporation: its
10-Ks carry IDEC's figures to 2002 and the former Biogen, Inc.'s from 2003-11-13. Each source's date comes from EDGAR's acceptance time
(UTC, converted to ET): accepted at or after 16:00 ET, the next trading day. --check compares the output with the committed fact sheet.
Later ranges append to this sheet: keep it byte-stable.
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
OUT = os.path.join(ROOT, "retro", "facts", "BIIB.json")
ET = ZoneInfo("America/New_York")
D = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST = {}

sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402
_c = retro_tool.chart("BIIB")
DAYS = sorted({dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
               for t, c in zip(_c["timestamp"], _c["indicators"]["quote"][0]["close"]) if c is not None})
ALLROWS = {r[3]: (r, "875045", D) for r in json.load(open(os.path.join(D, "allrows.json"), encoding="utf-8"))}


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
        return f"https://www.sec.gov/Archives/edgar/data/875045/{acc}.txt"
    return f"https://www.sec.gov/Archives/edgar/data/875045/{acc.replace('-', '')}/{docfile}"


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
# 1. The 10-Ks: statements of income (rule T for 1997-2006; the vintages FY2006-FY2008)
# ══════════════════════════════════════════════════════════════════
TENK = {1999: ("0000936392-00-000180", "10-K__1"), 2000: ("0000912057-01-506405", "10-K__a2043163z10-k.txt"),
        2001: ("0000912057-02-012961", "10-K__*.rows.txt"), 2002: ("0001047469-03-011017", "10-K__*.rows.txt"),
        2003: ("0000950135-04-001180", "10-K__*.rows.txt"), 2004: ("0000950135-05-001792", "10-K__*.rows.txt"),
        2005: ("0000950135-06-001384", "10-K__*.rows.txt"), 2006: ("0000950135-07-000981", "10-K__*.rows.txt"),
        2007: ("0000950135-08-001029", "10-K__*.rows.txt"), 2008: ("0000950135-09-000730", "10-K__*.rows.txt")}
TENK_ID = {fy: f"BI{i + 1}" for i, fy in enumerate(sorted(TENK))}          # BI1 (FY1999) .. BI10 (FY2008)
FILER = lambda fy: "IDEC Pharmaceuticals Corporation" if fy <= 2002 else "Biogen Idec Inc."
P10K = {fy: source(TENK_ID[fy], acc, "tenk", pat, f"{FILER(fy)} FY{fy} 10-K",
                   "statements of income" + (", selected financial data, cash flows, product revenues, risk factors" if fy >= 2006 else ""))
        for fy, (acc, pat) in TENK.items()}


def trow_dash(p, regex, lo=0):
    """A row of the text 10-K for FY2000, whose dashes are '--': its numbers (thousands), and its line."""
    for i, l in enumerate(text(p).split("\n")[lo:], lo):
        m = re.match(r"\s*" + regex + r"[. ]*(?=\s[ $(\d-])", l)
        if m and re.search(r"(\d\)?|--)\s*$", l):
            quote(p, l.strip())
            return [num(x) if x != "--" else 0.0 for x in re.findall(r"\(?[\d,]+\)?|--", l[m.end():])], i
    raise AssertionError((p, regex, lo))


def statement(fy):
    """{year: product, joint business, total revenues, cost of sales, income before taxes, taxes} ($ thousands); the three years of the
    statement of income, or the five years 1996-2000 of the FY2000 10-K's selected data."""
    p = P10K[fy]
    if fy == 2000:
        years = range(2000, 1995, -1)
        i = line_index(p, r"^CONSOLIDATED STATEMENTS OF OPERATIONS DATA")
        jv, i = trow_dash(p, r"Revenues from unconsolidated joint business", i)
        tot, i = trow_dash(p, r"Total revenues", i)
        pre, i = trow_dash(p, r"Income \(loss\) before income tax provision", i)
        tax, i = trow_dash(p, r"Income tax provision", i)
        ps = cos = [0.0] * 5
    else:
        years = (fy, fy - 1, fy - 2)
        i = [k for k, l in enumerate(text(p).split("\n")) if re.search(r"CONSOLIDATED STATEMENTS OF (OPERATIONS|INCOME)$", l)
             and re.search(r"(?i)unconsolidated joint business.*\|", "\n".join(text(p).split("\n")[k:k + 9]))][-1]
        ps = row(p, r"Product( sales)?", 0, i, i + 12)[0] if fy >= 2002 else [0.0] * 3
        jv, i = row(p, r"(Revenues? from u|U)nconsolidated joint business( arrangement)?", 0, i)
        if fy <= 2002:                                    # the total's label holds figures of its own: read the row's last cells
            k, l = rows_in(p, i, i + 6, r"Total revenues.*")[0]
            quote(p, l)
            tot, i = [num(c) for c in l.split("|")[1:] if c.strip()], k
        else:
            tot, i = row(p, r"Total revenues", 0, i)
        if fy <= 2001:
            cos = [0.0] * 3
        elif fy in (2003, 2004, 2005):                    # product and royalty cost on two lines
            c1, i = row(p, r"Cost of product revenues.*", 0, i)
            c2, i = row(p, r"Cost of royalty revenues", 0, i)
            cos = [a + b for a, b in zip(c1, c2)]
        else:
            cos, i = row(p, r"Cost of sales.*", 0, i)
        pre, i = row(p, r"Income (\(loss\) )?before income tax.*", 0, i)
        tax, i = row(p, r"Income tax(es| provision| expense)( \(benefit\))?", 0, i)
    for v in (ps, jv, tot, cos, pre, tax):
        assert len(v) == len(list(years)), (fy, v)
    return {y: {"product": ps[k], "jv": jv[k], "total": tot[k], "cos": cos[k], "pretax": pre[k], "taxes": tax[k]} for k, y in enumerate(years)}


ST = {fy: statement(fy) for fy in TENK if fy >= 2000}
for a in ST:                                              # every year two 10-Ks print is the same in both (no restated line)
    for b in ST:
        for y in set(ST[a]) & set(ST[b]):
            assert {k: ST[a][y][k] for k in ("product", "jv", "total", "pretax")} == {k: ST[b][y][k] for k in ("product", "jv", "total", "pretax")}, (a, b, y)
            assert ST[a][y]["cos"] == ST[b][y]["cos"], (a, b, y)

# ══════════════════════════════════════════════════════════════════
# 2. Rule T over the decade of the FY2006 10-K, the vintage public on the range's first dates: each change from the latest 10-K
#    published by then that reports both years
# ══════════════════════════════════════════════════════════════════
RT_UNITS = {"product": (1, False), "jv": (1, False), "sales": (1, False), "gross_margin": (10, False), "pretax_margin": (10, False)}
RT_FIRST = {"product": 2003, "jv": 1998, "sales": 1997, "gross_margin": 2003, "pretax_margin": 1997}   # the first year with a year before it
RT_KEY = {"product": "product_m", "jv": "jv_m", "sales": "sales_m"}


def rt_value(k, r):
    if k in RT_KEY:
        a, b = r[RT_KEY[k]]
        return round((b / a - 1) * 100, 2)
    if k == "gross_margin":
        (a0, a1), (c0, c1) = r["product_m"], r["cost_of_sales_m"]
        return round(((a1 - c1) / a1 - (a0 - c0) / a0) * 10000, 1)
    (a0, a1), (p0, p1) = r["sales_m"], r["pretax_m"]
    return round((p1 / a1 - p0 / a0) * 10000, 1)


RT = {k: {} for k in RT_UNITS}
for y in range(1997, 2007):
    fy = max(f for f in ST if f <= 2006 and y in ST[f] and y - 1 in ST[f])
    s = ST[fy]
    pair = lambda k: [M(s[y - 1][k]), M(s[y][k])]
    for k, raw_ in (("product", {"product_m": pair("product")}), ("jv", {"jv_m": pair("jv")}), ("sales", {"sales_m": pair("total")}),
                    ("gross_margin", {"product_m": pair("product"), "cost_of_sales_m": pair("cos")}),
                    ("pretax_margin", {"sales_m": pair("total"), "pretax_m": pair("pretax")})):
        if y >= RT_FIRST[k]:
            RT[k][str(y)] = {**raw_, "source": TENK_ID[fy]}
assert ST[2001][2001]["product"] == 0 and ST[2002][2002]["product"] > 0 and ST[2000][1996]["jv"] == 0 and ST[2000][1997]["jv"] > 0


def thresholds(k, values):
    unit, lower = RT_UNITS[k]
    v = sorted(values)
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
    rnd = lambda x: math.floor(x / unit + 0.5) * unit
    return dict(zip(("BEAR", "BASE", "BULL", "XBULL"), (rnd(worst + (worst - med)), rnd(worst), rnd(med), rnd(best))))


RULE_T = {"_doc": ("Rule T over the changes of 1997-2006, the decade of the FY2006 10-K, each from the latest 10-K published by then that reports both "
                   "years (1997-2000 from the FY2000 10-K's selected data and the FY2001 10-K). The registrant is the former IDEC Pharmaceuticals: "
                   "revenues from the unconsolidated joint business (RITUXAN with Genentech) start in 1997, product revenues in 2002, so their first "
                   "changes are 1998 and 2003; the gross margin is product revenues less the cost of sales line, royalty cost in it, on product "
                   "revenues. XBULL is the best change, BULL the median, BASE the worst, BEAR one median-to-worst step beyond the worst; rounded half "
                   "up to whole percent and to 10 bp. Seams stay in, as published: the former Biogen, Inc. from 2003-11-13, the inventory written up "
                   "to fair value in the merger (cost of sales 2003-2005) and the acquired in-process research and development of 2003 and 2006")}
for k, (unit, lower) in RT_UNITS.items():
    vals = {y: rt_value(k, r) for y, r in RT[k].items()}
    RULE_T[k] = {"unit": unit, "lower_is_better": lower, "values": vals, "raw": RT[k], "thresholds": thresholds(k, list(vals.values()))}

# ══════════════════════════════════════════════════════════════════
# 3. The one-off test (method r2) on every year from the merger, from each Q4 release's own reconciliation table; the splits
# ══════════════════════════════════════════════════════════════════
REL = [  # quarter, accession, source id, next print
    ("Q3 2007", "0000950135-07-006325", "BI14", "Q4 2007 print (early February)"),
    ("Q4 2007", "0000950135-08-000546", "BI15", "Q1 2008 print (late April)"),
    ("Q1 2008", "0000950135-08-002665", "BI16", "Q2 2008 print (late July)"),
    ("Q2 2008", "0000950135-08-005056", "BI17", "Q3 2008 print (late October)"),
    ("Q3 2008", "0000950135-08-006565", "BI18", "Q4 2008 print (early February)"),
    ("Q4 2008", "0000950135-09-000672", "BI19", "Q1 2009 print (late April)"),
    ("Q1 2009", "0000950135-09-002868", "BI20", "Q2 2009 print (late July)"),
    ("Q2 2009", "0000950123-09-022609", "BI21", "Q3 2009 print (late October)"),
    ("Q3 2009", "0000950123-09-051425", "BI22", "Q4 2009 print (early February)"),
]
_ex = lambda sid, acc, title, sup: source(sid, acc, "eightk", "EX-99.1__*.rows.txt", title, sup)
P05 = _ex("BI11", "0000950135-06-000870", "Biogen Idec Inc. Q4 2005 earnings release (8-K, exhibit 99.1)", "the 2005 and 2004 reconciliations: the one-off items listed")
P06 = _ex("BI12", "0000950135-07-000895", "Biogen Idec Inc. Q4 2006 earnings release (8-K, exhibit 99.1)", "the 2006 reconciliation: the one-off items listed")
P8K = _ex("BI13", "0000950135-08-000060", "Biogen Idec Inc. 8-K of 2008-01-07 (Item 2.02, exhibit 99.1: business update)", "the first FY2008 guidance")
PREL = {q: _ex(sid, acc, f"Biogen Idec Inc. {q} earnings release (8-K Item 2.02, exhibit 99.1)",
               "statement of income, non-GAAP reconciliation, product revenues, guidance") for q, acc, sid, _ in REL}
RECON = r"(?i)itemized reconciliation between net income on a GAAP basis"
# the listed items that are one-off; what recurs (the amortization of acquired intangible assets, stock option expense) and the tax line are left out
ONE_OFF = (r"R&D: Expenses paid by Cardiokine|Other income \(expense\), net: Expenses paid by Cardiokine.*|COGS: Fair value step up.*|COGS: Amevive divestiture|COGS: AMEVIVE divestiture|R&D: Costs associated with .*|(R&D|SG&A): (Severance and r|R)estructuring|"
           r"SG&A: Merger related and purchase accounting costs|In-process research and development.*|(Loss/\(gain\)|\(Gain\)/loss) .*|Impairment and Loss .*|"
           r"Gain on (sale|settlement).*|Other income, net: Consolidation.*|OIE|Net gain on sale of long lived assets.*|Gain on sale of long lived assets.*")
RECUR = (r"(COGS|R&D|SG&A): Stock [Oo]ption [Ee]xpense|.*[Aa]mortization of acquired intangible assets.*|Income taxes: .*|Cumulative effect .*|"
         r"(GAAP|Non-GAAP) [Nn]et [Ii]ncome.*|Adjustments:")


def one_offs(p, col, n):
    """(net income, sum of the listed one-off items, recurring items, tax effect), $ millions, of column col of the reconciliation table"""
    i, tot, rec, tax, items, ni = line_index(p, RECON), 0.0, 0.0, None, [], None
    for l in text(p).split("\n")[i + 1:i + 40]:
        lab = l.split("|")[0].strip()
        if "|" not in l:
            continue
        v = cells(l)
        assert len(v) == n, (p, l)
        quote(p, l)
        if re.fullmatch(r"GAAP [Nn]et [Ii]ncome", lab):
            ni = v[col]
        elif re.fullmatch(r"Non-GAAP [Nn]et [Ii]ncome", lab):
            assert abs(ni + tot + rec + tax - v[col]) < 0.95, (p, ni, tot, rec, tax, v[col])   # the table adds up (rounded lines)
            return ni, round(tot, 1), round(rec, 1), tax, items
        elif re.match(r"Income taxes", lab):
            tax = v[col]
        elif re.fullmatch(RECUR, lab):
            rec += v[col]
        else:
            assert re.fullmatch(ONE_OFF, lab), (p, "an item not read as one-off or recurring", lab)
            tot += v[col]
            if v[col]:
                items.append((lab, v[col]))
    raise AssertionError(p)


TEST = {2004: one_offs(P05, 3, 4), 2005: one_offs(P05, 2, 4), 2006: one_offs(P06, 2, 4), 2007: one_offs(PREL["Q4 2007"], 2, 4),
        2008: one_offs(PREL["Q4 2008"], 2, 4)}
SHOW = {}
for y, (ni, off, rec, tax, items) in TEST.items():
    gross = off > ni                                              # the listed items against the year's net income (the AVGO FY2014 reading)
    after = off * (1 + tax / (off + rec))                         # after tax at the table's own average rate on all its items (the ABT 2006 reading)
    assert gross == (after > ni) == (y in (2004, 2005, 2006)), (y, ni, off, after)      # the two readings agree in every year
    SHOW[y] = {"net_income_m": ni, "one_offs_m": off, "one_offs_after_tax_m": round(after, 1), "reported_over_without": round(ni / (ni + after), 3),
               "items": [list(x) for x in items], "distorted": gross}
_t = lambda y: SHOW[y]
_li = quote(P10K[2006], "Included in costs and expenses in 2003 is a charge of $823.0 million for in-process research and development related to the Merger.")
_no = "no filing gives an EPS without only these items (the company's non-GAAP EPS also removes the amortization of acquired intangible assets, which recurs)"
WHY_OUT = {
    "2003": f"a loss, $(4.92) a share: '{_li}' (FY2006 10-K); a loss has no P/E and no filing gives an EPS without only the one-offs, so it takes the years before it, those of the former IDEC Pharmaceuticals",
    "2004": (f"distorted: $0.07 a share on net income of ${_t(2004)['net_income_m']:.1f}M, after ${_t(2004)['one_offs_m']:.1f}M of listed one-off items, "
             f"mostly the $295.5M of inventory written up to fair value in the merger (Q4 2005 release); {_no}"),
    "2005": (f"distorted: $0.47 a share on net income of ${_t(2005)['net_income_m']:.1f}M, after ${_t(2005)['one_offs_m']:.1f}M of listed one-off items "
             f"($111.8M of impairment and loss on sale of long-lived assets, $36.4M for the AMEVIVE divestiture, $34.2M of inventory step-up, $39.6M of severance and restructuring; "
             f"about ${_t(2005)['one_offs_after_tax_m']:.0f}M after tax at the reconciliation's own rate) (Q4 2005 release); {_no}"),
    "2006": (f"distorted: $0.63 a share on net income of ${_t(2006)['net_income_m']:.1f}M, after ${_t(2006)['one_offs_m']:.1f}M of listed one-off items net of gains, "
             f"mostly the $330.5M of in-process research and development of Conforma and Fumapharm (Q4 2006 release); {_no}"),
}
SPLITS = [
    {"effective": "1999-12-21", "ratio": 2, "source": "BI1", "published": SOURCES["BI1"]["published"],
     "quote": quote(P10K[1999], "have been restated to reflect a two-for-one stock split effected in"),
     "note": "the 10-K's words run on to 'December 1999'; before every per-share figure of the fact sheet: it restates nothing"},
    {"effective": "2001-01-18", "ratio": 3, "source": "BI3", "published": SOURCES["BI3"]["published"],
     "quote": sentence(P10K[2001], r"On January 17, 2001, we effected a three-for-one stock split of our common stock, effective in the form of a stock dividend, for each share "
                       r"held at the close of business on December 26, 2000\. Our stock began trading on a split-adjusted basis on January 18, 2001\."),
     "note": "before every per-share figure of the fact sheet: it restates nothing"},
]

# ══════════════════════════════════════════════════════════════════
# 4. The earnings releases (8-K Item 2.02, exhibit 99.1)
# ══════════════════════════════════════════════════════════════════
QEND = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
usd = lambda x: f"${x / 1000:,.1f}M"


def release(q):
    """The release's figures ($ thousands; columns: quarter, year-ago quarter[, year to date, year-ago])."""
    p = PREL[q]
    i = line_index(p, r"^REVENUES$")
    out = {}
    for k, rx in (("product", r"Product"), ("jv", r"Unconsolidated joint business"), ("roy", r"Royalties"), ("corp", r"Corporate partner"),
                  ("total", r"Total revenues"), ("cos", r"Cost of sales"), ("pretax", r"INCOME BEFORE INCOME TAXES.*"), ("taxes", r"Income taxes"),
                  ("ni", r"NET INCOME( ATTRIBUTABLE TO BIOGEN IDEC INC\.)?")):
        out[k], i = row(p, rx, 0, i)
    if q.endswith("2009"):                                # from 2009 noncontrolling interests follow net income
        out["ni"], i = row(p, r"NET INCOME ATTRIBUTABLE TO BIOGEN IDEC INC\.", 0, i)
    hits = rows_in(p, i, i + 22, r"DILUTED EARNINGS PER SHARE")
    assert len(hits) == 2, (q, hits)                      # the EPS, then the share count
    for k, (_, l) in zip(("eps", "shares"), hits):
        quote(p, l)
        out[k] = cells(l)
    n = len(out["product"])
    assert n in (2, 4) and all(len(v) == n for v in out.values()), (q, out)
    for c in range(n):
        assert abs(out["product"][c] + out["jv"][c] + out["roy"][c] + out["corp"][c] - out["total"][c]) <= 2, (q, c)
        assert abs(out["ni"][c] / out["shares"][c] - out["eps"][c]) < 0.011, (q, c)
    out["nongaap"] = row(p, r"Non-GAAP earnings per share — Diluted", 0, i)[0]
    assert len(out["nongaap"]) == n
    # Table 4: the quarter's products, then (Q2-Q4) the year to date's
    j = line_index(p, r"^PRODUCT REVENUES$", 0, i)
    prod = {}
    for blk in range(n // 2):
        t, k = [], line_index(p, r"^PRODUCT REVENUES$", blk, i)
        while True:
            k += 1
            l = text(p).split("\n")[k]
            lab, v = re.sub(r"\s*(®|™|tm|TM)\s*$", "", l.split("|")[0].strip()), cells(l)
            assert len(v) == 2, (q, l)
            quote(p, l)
            if lab == "Total product revenues":
                assert v == out["product"][2 * blk:2 * blk + 2], (q, v)
                assert all(abs(sum(x[1][c] for x in t) - v[c]) <= 2 for c in (0, 1)), (q, t)
                break
            t.append((lab, v))
        prod["fy" if blk else "q"] = dict(t)
    out["products"] = prod
    return out


R = {q: release(q) for q, *_ in REL}
MINOR = lambda d, c: sum(v[c] for k, v in d.items() if k not in ("Avonex", "Tysabri"))


def groups_of(prod, jv, other, total):
    """the segment bridge's lines ($ thousands, year and prior year): the products, the joint business, royalties and corporate partner revenue"""
    g = [["AVONEX", *prod["Avonex"]], ["RITUXAN joint business", *jv], ["TYSABRI", *prod["Tysabri"]],
         ["Royalties, corporate partner", *other], ["FUMADERM and other", MINOR(prod, 0), MINOR(prod, 1)]]
    assert abs(sum(x[1] for x in g) - total) <= 3
    return sorted(([n, BN(a), pct(a, b)] for n, a, b in g), key=lambda x: -x[1])


PATIENTS = {
    "Q3 2007": r"As of the end of September 2007, approximately 17,000 patients are on TYSABRI therapy worldwide in the commercial and clinical trials settings\.",
    "Q4 2007": r"As of late December 2007, more than 21,000 patients were on commercial and clinical TYSABRI therapy worldwide\.",
    "Q1 2008": r"As of the end of March 2008, approximately 26,000 patients were on commercial and clinical TYSABRI therapy worldwide\.",
    "Q2 2008": r"As of the end of June 2008, more than 31,800 patients were on commercial and clinical TYSABRI therapy worldwide\.",
    "Q3 2008": r"As of the end of September 2008, more than 35,500 patients were on commercial and clinical TYSABRI therapy worldwide\.",
    "Q4 2008": r"As of the end of December 2008, approximately 37,600 patients were on commercial and clinical TYSABRI therapy worldwide\.",
    "Q1 2009": r"As of the end of March 2009, approximately 40,000 patients were on commercial and clinical TYSABRI therapy worldwide\.",
    "Q2 2009": r"As of the end of June 2009, approximately 43,300 patients were on commercial and clinical TYSABRI therapy worldwide\.",
    "Q3 2009": r"we estimate that approximately 46,200 patients were on commercial and clinical TYSABRI therapy worldwide",
}
PML = {"Q4 2007": r"There have been no cases of progressive multifocal leukoencephalopathy \(PML\) since re-launch in the US and launch internationally in July 2006\.",
       "Q1 2008": r"There have been no cases of PML since re-launch in the US and launch internationally in July 2006\.",
       "Q2 2008": r"There have been no confirmed cases of progressive multifocal leukoencephalopathy \(PML\) since re-launch in the US and the first international approval in July 2006\.",
       "Q3 2008": r"There have been two confirmed cases of progressive multifocal leukoencephalopathy \(PML\) since re-launch in the US and the first international approval in July 2006\."}
BUY = {"Q3 2007": r"Biogen Idec did not repurchase any shares in the third quarter 2007 under the 20 million share repurchase program authorized by Biogen Idec’s Board of Directors in October 2006\.",
       "Q1 2008": r"Biogen Idec repurchased 4,028,196 shares in the first quarter of 2008 under the 20 million share repurchase program authorized by Biogen Idec’s Board of Directors in October 2006\.",
       "Q2 2008": r"Biogen Idec repurchased 4,971,804 shares in the second quarter of 2008 under the 20 million share repurchase program authorized by Biogen Idec’s Board of Directors in October 2006\.",
       "Q3 2008": r"There were no shares repurchased under our share repurchase program for the three months ended September 30, 2008\.",
       "Q1 2009": r"We repurchased 1\.2 million shares under our share repurchase program during the three months ended March 31, 2009\.",
       "Q3 2009": r"In October 2009, Biogen Idec’s Board of Directors authorized the repurchase of up to \$1 billion of common stock\."}
PRINTS = []
for q, acc, sid, nxt in REL:
    fy, qn = int(q[3:]), int(q[1])
    pub, filed = dated(acc)
    assert ("after the close" in filed) == (q == "Q1 2009") and ("before the open" in filed) != (q == "Q1 2009"), (q, filed)
    r, p = R[q], PREL[q]
    assert not re.search(r"(?i)(foreign (currency|exchange)|exchange rates?)[^.]{0,120}(revenue|sales)[^.]{0,80}(\$[\d.]+ million|\d+%)", norm(text(p))), (q, "a stated currency effect")
    t, t0 = r["total"][:2]
    gm, gm0 = [(r["product"][k] - r["cos"][k]) / r["product"][k] * 100 for k in (0, 1)]
    tm, tm0 = [r["pretax"][k] / r["total"][k] * 100 for k in (0, 1)]
    d = r["products"]["q"]
    note = "'" + sentence(p, PATIENTS[q]) + "'"
    if q in PML:
        note += " '" + sentence(p, PML[q]) + "'"
    if fy == 2009:
        yago = R[f"Q{qn} 2008"]["pretax"][0]
        assert r["pretax"][1] >= yago and r["product"][1] == R[f"Q{qn} 2008"]["product"][0] and t0 == R[f"Q{qn} 2008"]["total"][0], q
        note += (f"; the year-ago pre-tax income is this release's own column, {usd(r['pretax'][1])} before noncontrolling interests "
                 f"(the Q{qn} 2008 release printed {usd(yago)} after them)")
    rec = {"quarter": q, "fy": fy, "q": qn, "published": pub, "source": sid, "release": f"{dt.date.fromisoformat(pub):%b %-d}",
           "release_time": f"8-K accepted {filed}" + ("" if "before the open" in filed else f"; public before the open of {pub}"), "period_end": f"{fy}-{QEND[qn]}",
           "raw": {"rev_m": M(t), "rev_prior_m": M(t0), "product_m": M(r["product"][0]), "product_prior_m": M(r["product"][1]),
                   "cos_m": M(r["cos"][0]), "cos_prior_m": M(r["cos"][1]), "pretax_m": M(r["pretax"][0]), "pretax_prior_m": M(r["pretax"][1]),
                   "jv_m": M(r["jv"][0]), "jv_prior_m": M(r["jv"][1]), "fx_m": None, "diluted_shares_m": M(r["shares"][0])},
           "sales_b": round(t / 1e6, 3), "sales_pct": pct(t, t0), "product_pct": pct(*r["product"][:2]), "jv_pct": pct(*r["jv"][:2]),
           "mix_note": (f"product revenues {usd(r['product'][0])} {pct(*r['product'][:2]):+.1f}% (AVONEX {usd(d['Avonex'][0])} {pct(*d['Avonex']):+.1f}%, "
                        f"TYSABRI {usd(d['Tysabri'][0])} {pct(*d['Tysabri']):+.1f}%), revenues from the unconsolidated joint business on RITUXAN "
                        f"{usd(r['jv'][0])} {pct(*r['jv'][:2]):+.1f}%"),
           "gross_margin": round(gm, 2), "gross_margin_bp": round((gm - gm0) * 100, 1), "pretax_margin": round(tm, 2),
           "pretax_margin_bp": round((tm - tm0) * 100, 1), "eps_q": r["eps"][0], "eps_q_prior": r["eps"][1],
           "diluted_shares_m": M(r["shares"][0]), "lc_pct": pct(t, t0), "lc_stated": False,
           "lc_note": f"total revenues {pct(t, t0):+.1f}% as reported (the release states no currency effect in figures)",
           "cash_return_text": ("no cash dividend; '" + sentence(p, BUY[q]) + "'") if q in BUY else "no cash dividend; the release states no repurchase of the quarter",
           "next_print": nxt,
           "eps_note": (f"GAAP diluted EPS ${r['eps'][0]:.2f} against ${r['eps'][1]:.2f}; the company's non-GAAP ${r['nongaap'][0]:.2f} is shown only "
                        "(it removes the amortization of acquired intangible assets and stock option expense, which recur)"),
           "note": note}
    if qn == 4:
        c = {k: v[2:] for k, v in r.items() if k != "products"}
        y = f"FY{fy % 100:02d}"
        rec["fy_actual"] = {
            "fy": fy, "fy_label": y, "eps_gaap": c["eps"][0], "eps_normalized": c["eps"][0], "revenue_usd_b": BN(c["total"][0]),
            "diluted_shares_m": M(c["shares"][0]), "pretax_margin": round(c["pretax"][0] / c["total"][0] * 100, 2),
            "pretax_margin_note": f"{y} income before taxes {usd(c['pretax'][0])} / total revenues {usd(c['total'][0])} ({q} release)",
            "gross_margin": round((c["product"][0] - c["cos"][0]) / c["product"][0] * 100, 2), "sales_growth": pct(*c["total"]),
            "product_pct": pct(*c["product"]), "jv_pct": pct(*c["jv"]),
            "groups": groups_of(r["products"]["fy"], c["jv"], [a + b for a, b in zip(c["roy"], c["corp"])], c["total"][0]),
            "groups_basis": f"{y} revenues by product and source ({q} release)",
            "tax_rate": round(c["taxes"][0] / c["pretax"][0], 4), "tax_note": f"{y} income taxes {usd(c['taxes'][0])} / pre-tax {usd(c['pretax'][0])}",
            "one_off_test": SHOW[fy],
            "normalization_note": (f"{y} ${c['eps'][0]:.2f} GAAP diluted EPS from the {q} release (its listed one-off items, ${_t(fy)['one_offs_m']:.1f}M net before tax, are "
                                   f"{'under a tenth' if _t(fy)['one_offs_m'] < 0.1 * _t(fy)['net_income_m'] else 'small beside'} of net income: kept; the company's non-GAAP "
                                   f"${c['nongaap'][0]:.2f} also removes amortization and stock option expense, which recur: shown only)")}
        assert abs(_t(fy)["net_income_m"] - c["ni"][0] / 1000) < 0.06 and abs(_t(fy)["one_offs_m"]) < 0.15 * c["ni"][0] / 1000, (q, _t(fy))
    PRINTS.append(rec)

# ══════════════════════════════════════════════════════════════════
# 5. The guides, each from its own document: a GAAP EPS range and a revenue growth figure are fields; a floor or words are text
# ══════════════════════════════════════════════════════════════════
B_ = r"• \| "
GUIDES = []


def guide(fy, sid, p, doc, eps=None, eps_rx=None, bound=None, rev=None, rev_rx=None, ng_rx=None):
    e, v, n = sentence(p, eps_rx), sentence(p, rev_rx), sentence(p, ng_rx)
    for x in eps or ([bound] if bound else []):
        assert f"${x:.2f}" in e, (doc, x, e)
    for x in rev or []:
        assert f"{x}%" in v, (doc, x, v)
    g = {"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "eps_quote": e, "rev_quote": v, "nongaap_quote": n}
    if eps:
        g["eps_guide"] = eps
    if bound:
        g["eps_bound"] = bound
    if rev:
        g["rev_growth_guide"] = rev if len(rev) == 2 else rev * 2
    GUIDES.append(g)


guide(2007, "BI14", PREL["Q3 2007"], "Q3 2007 release", [1.84, 1.94], r"Full year 2007 GAAP diluted EPS is estimated to be in the range of \$1\.84-\$1\.94 versus \$0\.63 per share in 2006\.",
      rev=[16, 18], rev_rx=r"Total revenue growth of 16%-18% over 2006", ng_rx=r"Non-GAAP diluted EPS, incorporating the impact of the recent tender offer, in the range of \$2\.60-\$2\.70")
guide(2008, "BI13", P8K, "8-K of 2008-01-07", [2.23, 2.38], r"GAAP diluted EPS in the range of \$2\.23-\$2\.38\.", rev=[15, 20], rev_rx=r"Total revenue growth of 15%-20% over 2007 forecast",
      ng_rx=r"Non-GAAP diluted EPS in the range of \$3\.20-\$3\.35")
guide(2008, "BI15", PREL["Q4 2007"], "Q4 2007 release", [2.23, 2.38], r"GAAP diluted EPS in the range of \$2\.23-\$2\.38\.", rev=[15, 20], rev_rx=r"Total revenue growth of 15%-20% over 2007",
      ng_rx=r"Non-GAAP diluted EPS in the range of \$3\.20-\$3\.35")
guide(2008, "BI16", PREL["Q1 2008"], "Q1 2008 release", [2.28, 2.48], r"GAAP diluted EPS in the range of \$2\.28-\$2\.48\.", rev=[20], rev_rx=r"Total revenue growth of approximately 20% over 2007",
      ng_rx=r"Non-GAAP diluted EPS in the range of \$3\.25-\$3\.45")
guide(2008, "BI17", PREL["Q2 2008"], "Q2 2008 release", None, r"GAAP diluted EPS at or above \$2\.51\.", 2.51, None, r"Total revenue growth in the mid 20% range over 2007", r"Non-GAAP diluted EPS at or above \$3\.50")
guide(2008, "BI18", PREL["Q3 2008"], "Q3 2008 release", None, r"GAAP diluted EPS above \$2\.51\.", 2.51, None, r"Total revenue growth above the mid 20% range over 2007\.", r"Non-GAAP diluted EPS above \$3\.50")
for q, x, n, g in (("Q4 2008", 2.80, "4.00", r"Revenue growth is expected to be in the high single digits\."), ("Q1 2009", 2.80, "4.00", r"Revenue growth is expected to be in the high single digits\."),
                   ("Q2 2009", 2.75, "3.85", r"Revenue growth is expected to be in the high single digits on a year over year basis\."),
                   ("Q3 2009", 2.97, "3.85", r"Revenue growth is expected to be in the mid to high single digits on a year over year basis\.")):
    guide(2009, dict((a, c) for a, _, c, _ in REL)[q], PREL[q], f"{q} release", None, rf"GAAP diluted EPS is expected to be above \${x:.2f}\.".replace(f"{x:.2f}", f"{x:.2f}".replace(".", r"\.")),
          x, None, g, r"Non-GAAP diluted EPS is expected to be above \$" + n.replace(".", r"\."))
GUIDES.sort(key=lambda g: (g["published"], g["fy"]))

# ══════════════════════════════════════════════════════════════════
# 6. The history vintages (FY2006, FY2007, FY2008 10-Ks): the history starts with 2007
# ══════════════════════════════════════════════════════════════════
def selected(fy):
    p = P10K[fy]
    i = line_index(p, r"^SELECTED FINANCIAL DATA")
    get = lambda rx: dict(zip(range(fy, fy - 5, -1), row(p, rx, 0, i, i + 30)[0]))
    out = {"total": get(r"Total revenues"), "eps": get(r"Diluted earnings (\(loss\) )?per share"), "ni": get(r"Net income( \(loss\))?"),
           "shares": get(r"Shares used in calculating diluted earnings (\(loss\) )?per share"), "cash": get(r"Cash, cash equivalents and marketable securities")}
    assert all(len(v) == 5 for v in out.values()), (fy, out)
    return out


SEL = {fy: selected(fy) for fy in (2006, 2007, 2008)}
assert SEL[2006]["eps"] == {2006: 0.63, 2005: 0.47, 2004: 0.07, 2003: -4.92, 2002: 0.85}
RISK1 = {fy: r"Our current and future revenues depend substantially upon continued sales of our two principal products, AVONEX and RITUXAN, which represented approximately "
         rf"{s}% of our total revenues in {fy}\." for fy, s in ((2006, 94), (2007, 88), (2008, 81))}
OPEN = {2006: r"Biogen Idec creates new standards of care in oncology, neurology, immunology and other specialty areas of unmet medical need\.",
        2007: r"Biogen Idec creates new standards of care in therapeutic areas with high unmet medical needs\.",
        2008: r"Biogen Idec Inc\. \(“we” or “Biogen Idec”\) creates new standards of care in therapeutic areas with high unmet medical needs\."}
RISK2 = r"We depend, to a significant extent, on reimbursement from third party payors and a reduction in the extent of reimbursement could negatively affect our product sales and revenue"


def table_groups(fy):
    """the 10-K's product table and other revenues, the year and the one before ($ thousands; FY2007-FY2008 print $ millions)"""
    p, k = P10K[fy], 1 if fy == 2006 else 1000
    j = line_index(p, r"^Total product revenues \|.*100", 0) - 8
    prod = {}
    for n, rx in (("Avonex", "AVONEX"), ("Tysabri", "TYSABRI"), ("Fumaderm", "FUMADERM"), ("Zevalin", "ZEVALIN"), ("Amevive", "AMEVIVE")):
        v = [x for x in row(p, rx, 0, j, j + 9)[0]]
        l = rows_in(p, j, j + 9, rx)[0][1].split("|")
        prod[n] = [num(l[1]) * k, num(l[3]) * k]
    s = ST[fy]
    for c, y in enumerate((fy, fy - 1)):
        assert abs(sum(v[c] for v in prod.values()) - s[y]["product"]) < 160, (fy, y, prod)
    return groups_of(prod, [s[fy]["jv"], s[fy - 1]["jv"]], [s[y]["total"] - s[y]["product"] - s[y]["jv"] for y in (fy, fy - 1)], sum(v[0] for v in prod.values()) + s[fy]["total"] - s[fy]["product"])


def vintage(fy):
    p, s = P10K[fy], ST[fy]
    y, c, c0, sid = f"FY{fy % 100:02d}", s[fy], s[fy - 1], TENK_ID[fy]
    eps, esrc, rev, sh = {}, {}, {}, {}
    for yy in range(2007, fy + 1):
        k = str(yy)
        eps[k], esrc[k], rev[k], sh[k] = SEL[fy]["eps"][yy], sid, BN(s[yy]["total"]), round(SEL[fy]["shares"][yy] / (1000 if fy == 2006 else 1), 1)
        assert abs(rev[k] * 1000 - SEL[fy]["total"][yy]) < 0.06
        l = [x for x in rows_in(p, 0, 10 ** 9, r"Diluted earnings per share") if len(cells(x[1])) == 3 and cells(x[1])[0] > 100][0]      # the statement's own count, in thousands
        quote(p, l[1])
        sh[k] = M(cells(l[1])[fy - yy])
    ocf = row(p, r"Net cash flows provided by operating activities")[0][0]
    capex = row(p, r"Purchases of property, plant and equipment")[0][0]
    buy = row(p, r"Purchase of treasury stock")[0][0]
    cash = SEL[fy]["cash"][fy] * (1 if fy == 2006 else 1000)
    opening, r1, r2 = sentence(p, OPEN[fy]), sentence(p, RISK1[fy]), sentence(p, RISK2)
    assert "cyclical" not in text(p).lower(), fy
    sentence(p, r"We have not paid cash dividends since our inception\.")
    out = {"published": SOURCES[sid]["published"], "sources": [sid] + (["BI11", "BI12"] if fy == 2006 else ["BI8", "BI11", "BI12"]), "company": "Biogen Idec Inc.", "exchange": "Nasdaq",
           "fy_label": y, "business_line": "biotechnology (AVONEX and TYSABRI for multiple sclerosis, a share of RITUXAN's U.S. co-promotion profits with Genentech)",
           "eps_gaap": {str(k): v for k, v in sorted(SEL[fy]["eps"].items())}, "eps_normalized": eps, "eps_published": {k: SOURCES[sid]["published"] for k in eps}, "eps_sources": esrc,
           "revenue_usd_b": rev, "revenue_label": "total revenues", "diluted_shares_m": sh, "shares_published": {k: SOURCES[sid]["published"] for k in sh},
           "shares_note": "diluted shares used in the per-share calculation, millions", "margin_signal_name": "Pre-tax margin change",
           "prev_fy_pretax_margin": round(c["pretax"] / c["total"] * 100, 2), "prev_fy_pretax_margin_note": f"{y} income before taxes {usd(c['pretax'])} / total revenues {usd(c['total'])} (FY{fy} 10-K)",
           "prev_fy_gross_margin": round((c["product"] - c["cos"]) / c["product"] * 100, 2), "prev_fy_sales_growth": pct(c["total"], c0["total"]),
           "prev_fy_product_pct": pct(c["product"], c0["product"]), "prev_fy_jv_pct": pct(c["jv"], c0["jv"]), "tax_rate": round(c["taxes"] / c["pretax"], 4),
           "tax_note": f"{y} income taxes {usd(c['taxes'])} / pre-tax {usd(c['pretax'])} (FY{fy} 10-K)", "fcf_label": y, "fcf_b": round((ocf + capex) / 1e6, 2),
           "fcf_note": f"net cash flows provided by operating activities {usd(ocf)} less purchases of property, plant and equipment {usd(-capex)}",
           "cash_b": round(cash / 1e6, 2), "cash_note": f"cash, cash equivalents and marketable securities {usd(cash)} at year-end", "dividend_annual": 0.0,
           "dividend_note": f"'We have not paid cash dividends since our inception.' (FY{fy} 10-K)",
           "cash_return_text": f"no cash dividend; purchases of treasury stock {usd(-buy)} in {fy} (FY{fy} 10-K, statement of cash flows)",
           "groups": table_groups(fy), "groups_basis": f"{y} revenues by product and source (FY{fy} 10-K)",
           "why": f"'{opening}' (FY{fy} 10-K, Item 1); its risk factors: '{r1}' and '{r2}'; the 10-K nowhere calls the business cyclical",
           "pe_window_start": "2007-01-01", "eps_first_excluded": WHY_OUT,
           "normalization": "GAAP diluted EPS; the company's non-GAAP EPS also removes the amortization of acquired intangible assets and, from 2006, stock option expense, which recur, so it is shown only"
           + ("" if not eps else "; " + ", ".join(f"FY{k[2:]} ${v:.2f}" for k, v in eps.items()) + f" (FY{fy} 10-K)")}
    return out


VINTAGES = [vintage(fy) for fy in (2006, 2007, 2008)]
for v, rec in zip(VINTAGES[1:], [p for p in PRINTS if "fy_actual" in p]):       # each Q4 release's year equals the 10-K that follows
    a, k = rec["fy_actual"], str(rec["fy"])
    assert (a["eps_normalized"], a["revenue_usd_b"], a["diluted_shares_m"]) == (v["eps_normalized"][k], v["revenue_usd_b"][k], v["diluted_shares_m"][k])

FACTS = {
    "_doc_2008_2009": ("Biogen Idec Inc. (Nasdaq: BIIB) 2008-2009, generated by retro/generators/biib/gen_biib.py from the filings of CIK 875045 (retro/README.md, 'BIIB'). "
                       "Method r2; every value carries a source whose 'published' date is the acceptance-time rule's."),
    "ticker": "BIIB",
    "sources": dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:]))),
    "history_vintages": VINTAGES, "prints": PRINTS, "guides": GUIDES, "dividends": [], "events": [], "company_names": [], "splits": SPLITS,
    "one_off_tests": {str(y): v for y, v in SHOW.items()}, "rule_t": RULE_T,
    "price_basis": ("Yahoo's BIIB series is the former IDEC Pharmaceuticals share (IDPH to 2003-11-12), adjusted for the splits of 1999-12-21 (2-for-1) and 2001-01-18 (3-for-1); "
                    "the P/E window starts in 2007, so its closes are the prices as traded"),
}
out = json.dumps(FACTS, indent=1, ensure_ascii=False) + "\n"
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        assert fh.read() == out, "the generated fact sheet differs from the committed one"
    print("BIIB.json matches")
else:
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(out)
    print(f"wrote {OUT}: {len(PRINTS)} prints, {len(VINTAGES)} vintages, {len(GUIDES)} guides, {len(SOURCES)} sources")
ck = {p: sorted(set(v)) for p, v in CHECKLIST.items() if v}
with open(os.path.join(D, "checklist_biib.json"), "w", encoding="utf-8") as fh:
    json.dump(ck, fh, indent=1, ensure_ascii=False)
print(f"checklist: {sum(len(v) for v in ck.values())} strings in {len(ck)} files")
