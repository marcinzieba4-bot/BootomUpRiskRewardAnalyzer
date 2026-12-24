#!/usr/bin/env python3
"""
Generate retro/facts/BSX.json (Boston Scientific Corporation, NYSE: BSX, CIK 885725) for 2008-2009 from the filings' converted rows.

    python3 -I retro/generators/bsx/gen_bsx.py FILINGS_DIR [--check]

FILINGS_DIR is the edgar.py download directory (session scratchpad, never committed):
    python3 retro/tools/edgar.py index 885725 DIR
    python3 retro/tools/edgar.py fetch 885725 DIR --from 2006-10-01 --to 2010-02-28 --forms 8-K 8-K/A 10-K 10-K/A 10-Q
    python3 retro/tools/edgar.py fetch 885725 DIR --from 1998-01-01 --to 2006-09-30 --forms 10-K 10-K405 10-K/A
    python3 retro/tools/edgar.py fetch 885725 DIR --acc 0001072613-04-000153 0001072613-05-000172 0001072613-06-000245
Every figure is read from its own row or sentence of a named filing (a release's three-month statement of operations and its
worldwide sales table, a 10-K's five-year selected data, statement of operations, net sales tables and cash flow statement, the
old 10-Ks' annual-report exhibit text), every rate is computed, every quoted string is asserted present in its own filing, and
DIR/checklist.json is written for retro/tools/verbatim.py. Each source's date comes from EDGAR's acceptance time (UTC, converted to
ET): accepted at or after 16:00 ET, the next trading day (BSX's own price series); before 2003 EDGAR gives the filing date only.
--check compares the output with the committed fact sheet. The later ranges append to this sheet (gen_bsx_1013.py and on).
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
OUT = os.path.join(ROOT, "retro", "facts", "BSX.json")
ET = ZoneInfo("America/New_York")
CIK = "885725"
D = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST = {}

sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402
_c = retro_tool.chart("BSX")
DAYS = sorted({dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
               for t, c in zip(_c["timestamp"], _c["indicators"]["quote"][0]["close"]) if c is not None})
ALLROWS = {r[3]: r for r in json.load(open(os.path.join(D, "allrows.json"), encoding="utf-8"))}


def dated(acc):
    """(published, filed text) by the acceptance-time rule."""
    r = ALLROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if r[1][11:19] in ("05:00:00", "04:00:00") and r[0] < "2003-06-01":       # EDGAR gives the filing date only
        return day, f"filed {day} (EDGAR gives the filing date only)"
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


def text(p):
    with open(p, encoding="utf-8", errors="replace") as fh:
        return fh.read()


norm = lambda s: re.sub(r"\s+", " ", s)


def quote(p, s):
    """Assert s (whitespace collapsed) is in file p; record it for verbatim.py."""
    assert norm(s) in norm(text(p)), (p, s[:160])
    CHECKLIST.setdefault(p, []).append(s)
    return s


def num(tok):
    t = tok.strip().replace("$", "").replace(",", "").replace(" ", "")
    neg = t.startswith("(")
    t = t.strip("()")
    v = float(t)
    return -v if neg else v


def nums(r):
    """The numbers of a converted row's cells after the label (a percent cell is skipped)."""
    out = []
    for c in r.split("|")[1:]:
        c = c.strip()
        if re.fullmatch(r"\$?\s*\(?\s*[\d,]+(\.\d+)?\s*\)?", c):
            out.append(num(c))
    return out


def rows_of(p):
    return [l for l in text(p).split("\n") if "|" in l]


def first_row(p, regex, nmin=2, after=None):
    """The first converted row of p whose first cell matches regex and that has at least nmin numbers; quoted, numbers returned."""
    ls = text(p).split("\n")
    start = 0 if after is None else next(i for i, l in enumerate(ls) if re.search(after, l))
    for l in ls[start:]:
        if "|" in l and re.fullmatch(regex, l.split("|")[0].strip()) and len(nums(l)) >= nmin:
            quote(p, l)
            return nums(l)
    raise AssertionError((p, regex))


def pct_cells(r):
    """The percent cells of a worldwide sales row ('(5 | %)', '(12 | )%', '—%' rejoined): a list of floats."""
    s = r.replace("| %)", "%)").replace("| )%", ")%").replace("| ) %", ")%")
    out = []
    for c in s.split("|")[1:]:
        c = c.strip().replace(" ", "")
        m = re.fullmatch(r"\(?(\d+)\)?%", c) or re.fullmatch(r"\((\d+)%\)", c)
        if m:
            out.append(-float(m.group(1)) if "(" in c else float(m.group(1)))
        elif c in ("—%", "-%"):
            out.append(0.0)
    return out


def url_for(acc, docfile):
    return f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{docfile}"


SOURCES = {}


def source(sid, acc, sub, pat, title, supports):
    p = path(sub, acc, pat)
    doc = os.path.basename(p).split("__", 1)[1]
    doc = doc.replace(".rows.txt", ".htm") if doc.endswith(".rows.txt") and os.path.exists(p.replace(".rows.txt", ".htm")) else doc
    if not re.search(r"\.(htm|txt)$", doc):
        doc = f"{acc}.txt"           # an old plain-text exhibit with no file name: the full submission
    pub, filed = dated(acc)
    SOURCES[sid] = {"published": pub, "filed": filed, "title": title, "url": url_for(acc, doc), "supports": supports}
    return p


pct = lambda a, b: round((a / b - 1) * 100, 1)
NUM3 = r"(\$?\s*\(?[\d,]+\)?)\s+(\$?\s*\(?[\d,]+\)?)\s+(\$?\s*\(?[\d,]+\)?)"

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 1. The 10-Ks: FY1998-FY2008 (rule T from FY1998-FY2006, the history vintages from FY2006-FY2008)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
TENK = {   # fiscal year -> (accession, statement document pattern)
    1998: ("0000950135-99-001755", "EX-13.1__11"), 1999: ("0000950135-00-001894", "EX-13.1__7"),
    2000: ("0000950135-01-001146", "EX-13.1__b38188ssex13-1.txt"), 2001: ("0000912057-02-011989", "EX-13.1__a2074671zex-13_1.txt"),
    2002: ("0000950135-03-002096", "EX-13.1__b45658bsexv13w1.txt"), 2003: ("0000950135-04-001301", "EX-13.1__b48996bsexv13w1.txt"),
    2004: ("0000950135-05-001479", "10-K__b53222bse10vk.rows.txt"), 2005: ("0001047469-06-002665", "10-K__a2167817z10-k.rows.txt"),
    2006: ("0001072613-07-000570", "10-K__form10-k_14949.rows.txt"), 2007: ("0001072613-08-000584", "10-K__form10-k_15759.rows.txt"),
    2008: ("0001072613-09-000419", "10-K__form10-k_16329.rows.txt")}
TENK_ID = {fy: f"BX{i + 1}" for i, fy in enumerate(sorted(TENK))}
P10K = {}
for fy, (acc, pat) in TENK.items():
    sup = ("rule T: statement of operations and the MD&A's U.S. and international net sales" if fy <= 2005 else
           "rule T and history vintage: five-year selected financial data, statement of operations, net sales by region and "
           "division, cash flow statement, Items 1 and 5")
    kind = "10-K405" if fy == 1999 else "10-K"
    doc = "annual report exhibit 13.1" if fy <= 2003 else "the 10-K document"
    P10K[fy] = source(TENK_ID[fy], acc, "tenk", pat, f"Boston Scientific FY{fy} {kind} ({doc})", sup)


def statement(fy):
    """{year: (net sales, cost of products sold, income before income taxes)} from the 10-K's statement of operations ($ millions)."""
    p = P10K[fy]
    if fy <= 2003:                    # plain text: the statement's three columns, newest first
        t = text(p)
        unit = 1000.0 if fy == 1998 else 1.0       # the FY1998 annual report prints thousands
        hdr = re.search(r"YEAR ENDED DECEMBER 31,\s+(\d{4})\s+(\d{4})\s+(\d{4})", t[t.index("Cost of products sold") - 3000:])
        years = [int(x) for x in hdr.groups()]
        def g(regex):
            m = re.search(regex + r"\s+" + NUM3, t)
            assert m, (fy, regex)
            quote(p, m.group(0))
            return [num(x) / unit for x in m.groups()[-3:]]
        sales = g(r"\nNet sales")
        cos = g(r"\nCost of products sold")
        pre = g(r"\n(?:Income \(loss\) before income taxes and cumulative\s+effect of change in accounting|"
                r"Income \(loss\) before income taxes|Income before income taxes)")
        return {y: (sales[i], cos[i], pre[i]) for i, y in enumerate(years)}
    ls = text(p).split("\n")
    i = next(j for j, l in enumerate(ls) if l.startswith("Net sales |") and len(nums(l)) == 3)
    sales, cos = nums(quote(p, ls[i])), nums(quote(p, ls[i + 1]))
    assert ls[i + 1].startswith("Cost of products sold |")
    pre_l = next(l for l in ls[i:i + 30] if re.match(r"(Income|\(Loss\) income|Loss) before income taxes \|", l))
    pre = nums(quote(p, pre_l))
    return {fy - j: (sales[j], cos[j], pre[j]) for j in range(3)}


GEO_US = re.compile(r"(?:United States \(U\.S\.\)|U\.S\.) revenues (?:increased|decreased) approximately \d+(?:%| percent)"
                    r"(?: from (\d{4}))? to \$([\d,]+) million (?:during|in) (\d{4})")
GEO_INTL = re.compile(r"[Ii]nternational revenues,? (?:increased|decreased) approximately \d+(?:%| percent)(?: on an as reported"
                      r"[a-z ]*? basis)?(?: from \d{4})? to \$([\d,]+) million(?: (?:during|in) (\d{4}))?")


def geography(fy):
    """{year: (U.S., international)} net sales ($ millions) as the 10-K states them: the MD&A's sentences (FY1998-FY2003) or
    its net sales table (FY2004 on)."""
    p = P10K[fy]
    if fy <= 2003:
        t = norm(text(p))
        out = {}
        for sent in re.split(r"(?<=\.) (?=[A-Z])", t):
            mu = GEO_US.search(sent)
            if not mu:
                continue
            y = int(mu.group(3))
            mi = GEO_INTL.search(sent)
            if not mi:                       # the international figure in the next sentence (the FY2002-FY2003 wording)
                nxt = t[t.index(sent) + len(sent):][:3000]
                mi = next((x for x in GEO_INTL.finditer(nxt) if x.group(2) and int(x.group(2)) == y), None)
                assert mi, (fy, y)
            assert mi.group(2) is None or int(mi.group(2)) == y, (fy, y)
            quote(p, mu.group(0))
            quote(p, mi.group(0))
            v = (num(mu.group(2)), num(mi.group(1)))
            assert out.get(y, v) == v, (fy, y)
            out[y] = v
        return out
    ls = text(p).split("\n")
    us = next(l for l in ls if l.startswith("United States |") and len(nums(l)) >= 3)
    it = next(l for l in ls if l.startswith("International |") and len(nums(l)) >= 3)
    u, i_ = nums(quote(p, us))[:3], nums(quote(p, it))[:3]
    return {fy - j: (u[j], i_[j]) for j in range(3)}


STMT = {fy: statement(fy) for fy in range(1998, 2009)}
GEO = {fy: geography(fy) for fy in range(1998, 2007)}
for fy, g in GEO.items():            # U.S. plus international add to the year's net sales in the same 10-K, or in the statement
    for y, (u, i_) in g.items():      # of the latest 10-K that reports the year
        s = next(STMT[f][y][0] for f in sorted(STMT, reverse=True) if f <= 2006 and y in STMT[f])
        assert abs(u + i_ - s) < 2.5, (fy, y, u, i_, s)


def latest_both(tables, y, upto=2006):
    """The latest 10-K (to the FY2006 one, the vintage public on 2008-01-04) that reports both y and y-1."""
    return max(f for f in tables if f <= upto and y in tables[f] and y - 1 in tables[f])


RT = {}
for y in range(1997, 2007):
    f = latest_both(STMT, y)
    (s0, c0, p0), (s1, c1, p1) = STMT[f][y - 1], STMT[f][y]
    r = {"source": TENK_ID[f], "net_sales_m": [s0, s1], "cost_m": [c0, c1], "pretax_m": [p0, p1]}
    if any(y in g and y - 1 in g for g in GEO.values()):
        fg = latest_both(GEO, y)
        (u0, i0), (u1, i1) = GEO[fg][y - 1], GEO[fg][y]
        r.update(geo_source=TENK_ID[fg], us_m=[u0, u1], intl_m=[i0, i1])
    RT[str(y)] = r


def rt_value(k, r):
    if k == "us":
        return round((r["us_m"][1] / r["us_m"][0] - 1) * 100, 2)
    if k == "intl":
        return round((r["intl_m"][1] / r["intl_m"][0] - 1) * 100, 2)
    if k == "sales":
        return round((r["net_sales_m"][1] / r["net_sales_m"][0] - 1) * 100, 2)
    (a0, a1) = r["net_sales_m"]
    if k == "gross_margin":
        (c0, c1) = r["cost_m"]
        return round(((a1 - c1) / a1 - (a0 - c0) / a0) * 10000, 1)
    (p0, p1) = r["pretax_m"]
    return round((p1 / a1 - p0 / a0) * 10000, 1)


RULE_T = {"_doc": ("Rule T over fiscal 1997-2006 (the decade of the FY2006 10-K, the vintage public on 2008-01-04): each change from "
                   "the latest 10-K published by then that reports both years. Net sales, cost of products sold and income before "
                   "income taxes from each 10-K's statement of operations (the annual report exhibit 13.1 to the FY2003 10-K; "
                   "thousands in the FY1998 one, converted to millions); U.S. and international net sales from each 10-K's MD&A "
                   "(its sentences to the FY2003 10-K, its net sales table from the FY2004 10-K), which the FY1998 10-K first states "
                   "for 1997, so those two signals run from 1998. The gross margin is net sales less cost of products sold over net "
                   "sales; the pre-tax margin is income before income taxes over net sales. Seams stay in, as published: the 1998 "
                   "Schneider acquisition and its $682M of purchased research and development, the 2004 TAXUS launch in the U.S., "
                   "the 2006 Guidant acquisition and its $4,119M of purchased research and development. Thresholds: XBULL the best "
                   "value, BULL the median, BASE the worst, BEAR one median-to-worst step beyond the worst; rounded half up to whole "
                   "percent and to 10 bp.")}
for k, unit in (("us", 1), ("intl", 1), ("sales", 1), ("gross_margin", 10), ("pretax_margin", 10)):
    vals = {y: rt_value(k, r) for y, r in RT.items() if k not in ("us", "intl") or "us_m" in r}
    v = sorted(vals.values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    rnd = lambda x: math.floor(x / unit + 0.5) * unit
    th = {"BEAR": rnd(v[0] + (v[0] - med)), "BASE": rnd(v[0]), "BULL": rnd(med), "XBULL": rnd(v[-1])}
    keys = {"us": ("geo_source", "us_m"), "intl": ("geo_source", "intl_m"), "sales": ("source", "net_sales_m"),
            "gross_margin": ("source", "net_sales_m", "cost_m"), "pretax_margin": ("source", "net_sales_m", "pretax_m")}[k]
    RULE_T[k] = {"unit": unit, "lower_is_better": False, "values": vals,
                 "raw": {y: {kk: RT[y][kk] for kk in keys} for y in vals}, "thresholds": th}

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 2. The company's EPS excluding net special charges (2002-2005), from the Q4 releases that last print each year on that basis
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
ADJ_REL = {"BX12": ("0001072613-04-000153", "EX-99.1__exh99-1_12454.txt", "Q4 2003"),
           "BX13": ("0001072613-05-000172", "EX-99.1__exh99-1_13231.txt", "Q4 2004"),
           "BX14": ("0001072613-06-000245", "EX-99.1__exh99-1_14137.rows.txt", "Q4 2005")}
PADJ = {}
for sid, (acc, pat, q) in ADJ_REL.items():
    PADJ[sid] = source(sid, acc, "eightk", pat, f"Boston Scientific {q} earnings release (8-K, Exhibit 99.1)",
                       "the company's net income per share excluding net special charges for the year and the year before")
ADJ = {}       # year -> (EPS excluding net special charges, source id, quote)
m = re.search(r"Net income for the year, excluding net special charges, increased 26 percent to \$521 million, or \$0\.62 per share, "
              r"as compared to \$413 million, excluding net special charges, or \$0\.50 per share for the year ended December 31, 2002\.",
              norm(text(PADJ["BX12"])))
assert m
ADJ[2002] = (0.50, "BX12", quote(PADJ["BX12"], m.group(0)))
m = re.search(r"Net income for the year, excluding net special charges, increased 168 percent to \$1\.394 billion, or \$1\.63 per "
              r"share, as compared to \$521 million, excluding net special charges, or \$0\.62 per share for the year ended December "
              r"31, 2003\.", norm(text(PADJ["BX13"])))
assert m
ADJ[2003] = (0.62, "BX13", quote(PADJ["BX13"], m.group(0)))
m = re.search(r"Net income, excluding net special charges, of \$1\.522 billion, or \$1\.82 per share, as compared to \$1\.394 billion, "
              r"or \$1\.63 per share for 2004, an increase per share of 12 percent\.", norm(text(PADJ["BX14"])))
assert m
ADJ[2005] = (1.82, "BX14", quote(PADJ["BX14"], m.group(0)))
ADJ[2004] = (1.63, "BX14", ADJ[2005][2])
CHG = {}   # the special charges each release lists for the year (words)
for sid, y, pat_ in (("BX14", 2005, r"Reported results for 2005 included charges \(after-tax\) of \$894 million, or \$1\.07 per share, "
                                    r"which primarily related to: [^.]*\."),
                     ("BX14", 2004, r"Reported results for 2004 included charges \(after-tax\) of \$332 million, or \$0\.39 per share, "
                                    r"which primarily related to: [^.]*?American Jobs Creation Act[^.]*\.")):
    mm = re.search(pat_, norm(text(PADJ[sid])))
    assert mm, (sid, y)
    CHG[y] = quote(PADJ[sid], mm.group(0))
mm = re.search(r"Reported net income for the year, including net special charges of \$49 million, was \$472 million or \$0\.56 per "
               r"share, as compared to reported net income of \$373 million or \$0\.45 per share for the prior year\.",
               norm(text(PADJ["BX12"])))
assert mm
CHG[2003] = quote(PADJ["BX12"], mm.group(0))
quote(PADJ["BX14"], "Adjusted results | 1,522 | 1.82 | 1,394 | 1.63")

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 3. Earnings releases and other 8-Ks of October 2006 to December 2009
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
REL = [  # quarter, accession, source id, next print
    ("Q3 2006", "0001072613-06-002126", "BX31", None),
    ("Q4 2006", "0001072613-07-000172", "BX15", None),
    ("Q1 2007", "0001072613-07-000982", "BX16", None),
    ("Q2 2007", "0001072613-07-001598", "BX17", "Q3 2007 print"),
    ("Q3 2007", "0001072613-07-002409", "BX18", "Q4 2007 print"),
    ("Q4 2007", "0001072613-08-000244", "BX19", "Q1 2008 print"),
    ("Q1 2008", "0001072613-08-000984", "BX20", "Q2 2008 print"),
    ("Q2 2008", "0001072613-08-001477", "BX21", "Q3 2008 print"),
    ("Q3 2008", "0001072613-08-001930", "BX22", "Q4 2008 print"),
    ("Q4 2008", "0001072613-09-000144", "BX23", "Q1 2009 print"),
    ("Q1 2009", "0001072613-09-000753", "BX24", "Q2 2009 print"),
    ("Q2 2009", "0001072613-09-001126", "BX25", "Q3 2009 print"),
    ("Q3 2009", "0001072613-09-001408", "BX26", "Q4 2009 print"),
]
OTHER_8K = {"BX27": ("0001072613-08-001879", "8-K of 2008-10-08 (expected third quarter 2008 adjustments)"),
            "BX28": ("0001072613-09-000399", "8-K of 2009-02-26 (updated fourth quarter 2008 results)"),
            "BX29": ("0001072613-09-000733", "8-K of 2009-04-15 (first quarter 2009 special items)"),
            "BX30": ("0001072613-09-001438", "8-K of 2009-11-06 (updated third quarter 2009 results and 2009 guidance)")}
PREL = {}
for q, acc, sid, _ in REL:
    PREL[q] = source(sid, acc, "eightk", "EX-99.1__*.rows.txt", f"Boston Scientific {q} earnings release (8-K, Exhibit 99.1)", "")
P8K = {sid: source(sid, acc, "eightk", "EX-99.1__*.rows.txt", f"Boston Scientific {title}, Exhibit 99.1", "")
       for sid, (acc, title) in OTHER_8K.items()}

QWORD = {"first": 1, "second": 2, "third": 3, "fourth": 4}


def statement_q(p):
    """The release's three-month statement of operations: (current, year-ago) for net sales, cost of products sold, income
    before income taxes, diluted EPS and diluted shares ($ millions)."""
    g = lambda rx, a=None: first_row(p, rx, 2, a)[:2]
    sales = g(r"Net sales")
    cos = g(r"Cost of products sold")
    pre = g(r"(?:Income|\(Loss\) income|Loss|Income \(loss\)|Income/\(loss\)) before income taxes")
    eps = g(r"Net (?:income|\(loss\) income|loss|income \(loss\)|income/\(loss\)) per common share\s*[-—]\s*assuming dilution")
    try:
        sh = g(r"Weighted average shares outstanding\s*-\s*assuming dilution")
    except AssertionError:
        sh = g(r"Assuming dilution", r"^Weighted-average shares outstanding")
    return sales, cos, pre, eps, sh


def regions(p):
    """The release's three-month worldwide sales table: U.S. (DOMESTIC), international and worldwide, with the worldwide
    constant-currency growth the release states."""
    ls = text(p).split("\n")
    k = next(i for i, l in enumerate(ls) if l.strip() == "WORLDWIDE SALES")
    blk = ls[k:k + 25]
    us_l = next(l for l in blk if re.match(r"(DOMESTIC|United States) \|", l))
    it_l = next(l for l in blk if re.match(r"(INTERNATIONAL|International) \|", l))
    ww_l = next(l for l in blk if re.match(r"(WORLDWIDE|Worldwide) \|", l))
    us, it, ww = nums(quote(p, us_l))[:2], nums(quote(p, it_l))[:2], nums(quote(p, ww_l))[:2]
    cc = pct_cells(ww_l)
    assert len(cc) == 2, (p, ww_l)
    dv = next((l for l in blk if re.match(r"(DIVESTED BUSINESSES|Divested Businesses) \|", l)), None)
    dvv = nums(quote(p, dv))[:2] if dv else [0.0, 0.0]
    for j in range(2):     # U.S. + international (+ divested businesses) = worldwide
        assert abs(us[j] + it[j] + dvv[j] - ww[j]) < 1.5, (p, us, it, dvv, ww)
    return us, it, ww, cc, dvv, ww_l


NS = re.compile(r"The Company estimates net sales for the (first|second|third|fourth) quarter of (20\d\d),? (?:of )?between "
                r"\$([\d.]+) billion and \$([\d.]+) billion")
GAAPQ = re.compile(r"The Company estimates (?:-- more -- \d+ )?(?:(?:reported )?(?:earnings per share|EPS|net income) on a GAAP basis of between \$([\d.]+) "
                   r"and \$([\d.]+) per share|a net loss on a GAAP basis between \$([\d.]+) and \$([\d.]+) per share)")
SALES_Q = {}           # quarter -> net sales ($ millions) as its own release prints it
PRINTS, GUIDES, Q_GUIDES = [], [], {}
for q, acc, sid, nxt in REL:
    p = PREL[q]
    pub, filed = dated(acc)
    t = norm(text(p))
    sales, cos, pre, eps, sh = statement_q(p)
    SALES_Q[q] = sales[0]
    if q == "Q3 2006":               # read only for its net sales, the year-ago quarter of the Q3 2007 guide
        continue
    # the next quarter's net sales and GAAP EPS guide (every release from the Q4 2006 one gives one)
    mg = NS.search(t)
    assert mg, q
    gq = f"Q{QWORD[mg.group(1)]} {mg.group(2)}"
    me = GAAPQ.search(t)
    assert me, q
    eg = [float(me.group(1)), float(me.group(2))] if me.group(1) else [-float(me.group(3)), -float(me.group(4))]
    ns_sent = re.search(re.escape(mg.group(0)) + r"[^.]*\.", t).group(0)
    Q_GUIDES[q] = {"quarter": gq, "rev_usd_b": [float(mg.group(3)), float(mg.group(4))], "eps_gaap": eg,
                   "quote": quote(p, ns_sent), "eps_quote": quote(p, re.search(re.escape(me.group(0)) + r"[^.]*\.", t).group(0))}
    if q in ("Q3 2006", "Q4 2006", "Q1 2007"):
        continue
    us, it, ww, cc, dvv, ww_l = regions(p)
    assert ww == sales, (q, ww, sales)
    raw = {"rev_m": sales[0], "rev_prior_m": sales[1], "cos_m": cos[0], "cos_prior_m": cos[1], "pretax_m": pre[0],
           "pretax_prior_m": pre[1], "us_m": us[0], "us_prior_m": us[1], "intl_m": it[0], "intl_prior_m": it[1],
           "divested_m": dvv[0], "divested_prior_m": dvv[1], "diluted_shares_m": sh[0]}
    gm, gm0 = (sales[0] - cos[0]) / sales[0] * 100, (sales[1] - cos[1]) / sales[1] * 100
    tm, tm0 = pre[0] / sales[0] * 100, pre[1] / sales[1] * 100
    when = "after the close" if "after the close" in filed else "before the open"
    call = re.search(r"conference call at (\d{1,2}:\d\d ?(?:a\.m\.|am\.|pm\.|p\.m\.) \(ET\),? \w+,? \w+ \d{1,2}(?:, 20\d\d)?)", t)
    assert call, q
    quote(p, call.group(0))
    pr = {"quarter": q, "fy": int(q[-4:]), "q": int(q[1]), "published": pub, "source": sid,
          "release": dt.date.fromisoformat(dated(acc)[1][:10]).strftime("%b %d").replace(" 0", " "),
          "release_time": f"8-K accepted {filed}; the release states its conference call at '{call.group(1)}', so it is public "
                          + (f"before the open of the next trading day {pub}" if when == "after the close" else
                             f"before the open of {pub}"),
          "period_end": f"{q[-4:]}-{ {1: '03-31', 2: '06-30', 3: '09-30', 4: '12-31'}[int(q[1])] }".replace(" ", ""),
          "raw": raw,
          "sales_b": round(sales[0] / 1000, 3), "sales_pct": pct(sales[0], sales[1]),
          "us_pct": pct(us[0], us[1]), "intl_pct": pct(it[0], it[1]),
          "geo_note": (f"U.S. net sales ${us[0]:,.0f}M against ${us[1]:,.0f}M, international ${it[0]:,.0f}M against ${it[1]:,.0f}M"
                       + (f", divested businesses ${dvv[0]:,.0f}M against ${dvv[1]:,.0f}M outside both" if dvv != [0.0, 0.0] else "")
                       + " (the release's worldwide sales table)"),
          "gross_margin": round(gm, 2), "gross_margin_bp": round((gm - gm0) * 100, 1),
          "pretax_margin": round(tm, 2), "pretax_margin_bp": round((tm - tm0) * 100, 1),
          "eps_q": eps[0], "eps_q_prior": eps[1], "diluted_shares_m": sh[0],
          "lc_pct": cc[1], "lc_note": f"worldwide net sales {cc[0]:+.0f}% as reported, {cc[1]:+.0f}% on a constant currency basis "
                                      f"(the worldwide sales table: '{ww_l}')",
          "next_print": nxt, "q_guide": Q_GUIDES[q],
          "eps_note": f"GAAP diluted EPS ${eps[0]:.2f} against ${eps[1]:.2f}" if eps[0] >= 0 and eps[1] >= 0 else
                      f"GAAP diluted EPS {'$%.2f' % eps[0] if eps[0] >= 0 else '$(%.2f)' % -eps[0]} against "
                      f"{'$%.2f' % eps[1] if eps[1] >= 0 else '$(%.2f)' % -eps[1]}"}
    PRINTS.append(pr)

# the year-ago quarter of every next-quarter guide, from its own release
for pr in PRINTS:
    g = pr["q_guide"]
    ya = f"Q{g['quarter'][1]} {int(g['quarter'][-4:]) - 1}"
    g["year_ago_m"] = SALES_Q[ya]
    g["year_ago_source"] = dict((q_, s_) for q_, _, s_, _ in REL)[ya]

# the Q2 2009 guide states its growth on a constant currency basis, excluding divested businesses (the guidance table)
p = PREL["Q1 2009"]
hi = first_row(p, r"Adjusted estimated worldwide net sales - high", 2)
lo = first_row(p, r"Adjusted estimated worldwide net sales - low", 2)
rows_hi = next(l for l in rows_of(p) if l.startswith("Adjusted estimated worldwide net sales - high"))
rows_lo = next(l for l in rows_of(p) if l.startswith("Adjusted estimated worldwide net sales - low"))
cc_hi, cc_lo = pct_cells(rows_hi)[-1], pct_cells(rows_lo)[-1]
mcc = re.search(r"Excluding the impact of foreign currency and sales from divested businesses, the Company estimates net sales growth "
                r"rates of three percent to nine percent during the second quarter of 2009\.", norm(text(p)))
assert mcc and (cc_lo, cc_hi) == (3.0, 9.0)
next(pr for pr in PRINTS if pr["quarter"] == "Q1 2009")["q_guide"].update(
    lc_range=[cc_lo, cc_hi], lc_quote=quote(p, mcc.group(0)), lc_rows=[rows_lo, rows_hi])

# ── Q4 prints: the year's actuals (each a loss: excluded from the EPS history) ──
for pr in PRINTS:
    if pr["q"] != 4:
        continue
    p = PREL[pr["quarter"]]
    fy = pr["fy"]
    ls = text(p).split("\n")
    k = [i for i, l in enumerate(ls) if l.startswith("Net sales |") and len(nums(l)) == 2][1]     # the twelve-month statement
    s12 = nums(quote(p, ls[k]))
    c12 = nums(quote(p, ls[k + 1]))
    pre12 = nums(quote(p, next(l for l in ls[k:k + 30] if re.match(r"(Loss|\(Loss\) income|Income) before income taxes \|", l))))
    e12 = nums(quote(p, next(l for l in ls[k:k + 30] if re.match(r"Net (\(loss\) income|loss) per common share - assuming dilution \|", l))))
    sh12 = nums(quote(p, next(l for l in ls[k:k + 30] if l.startswith("Weighted average shares outstanding - assuming dilution |"))))
    tax12 = nums(quote(p, next(l for l in ls[k:k + 30] if re.match(r"Income tax(es| expense| \(benefit\) expense)? ?(\(benefit\))? ?\|", l))))
    assert e12[0] < 0, (fy, "a Q4 print of the range reports a loss year")
    k2 = [i for i, l in enumerate(ls) if l.strip() == "WORLDWIDE SALES"][1]       # the twelve-month worldwide sales table
    blk = ls[k2:k2 + 25]
    u12 = nums(quote(p, next(l for l in blk if re.match(r"(DOMESTIC|United States) \|", l))))[:2]
    i12 = nums(quote(p, next(l for l in blk if re.match(r"(INTERNATIONAL|International) \|", l))))[:2]
    w12 = nums(quote(p, next(l for l in blk if re.match(r"(WORLDWIDE|Worldwide) \|", l))))[:2]
    assert w12 == s12[:2], (fy, w12, s12)
    pr["fy_actual"] = {
        "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": None, "eps_gaap": e12[0],
        "revenue_usd_b": round(s12[0] / 1000, 3), "diluted_shares_m": sh12[0],
        "pretax_margin": round(pre12[0] / s12[0] * 100, 2),
        "pretax_margin_note": f"FY{fy % 100:02d} loss before income taxes ${pre12[0]:,.0f}M / net sales ${s12[0]:,.0f}M ({pr['source']})",
        "gross_margin": round((s12[0] - c12[0]) / s12[0] * 100, 2), "sales_growth": pct(s12[0], s12[1]),
        "tax_rate": round(tax12[0] / pre12[0], 4),
        "tax_note": f"FY{fy % 100:02d} income tax ${tax12[0]:,.0f}M on a pre-tax loss of ${-pre12[0]:,.0f}M (as reported)",
        "us_pct": pct(u12[0], u12[1]), "intl_pct": pct(i12[0], i12[1]),
        "normalization_note": f"FY{fy % 100:02d} is excluded (a loss: $({-e12[0]:.2f}) a diluted share in the {pr['quarter']} release).",
        "excluded_note": (f"a loss: $({-e12[0]:.2f}) a diluted share for the year in the {pr['quarter']} release ({pr['source']}); its "
                          "adjusted figure also removes amortization expense, which recurs, so no filing publishes the year excluding "
                          "only one-offs; a loss has no P/E, so the year is excluded as the latest year and then a gap (the NKE "
                          "FY2018, BMY FY2015, MU and AMD rule)"),
    }

# ── restatements of a print by a later 8-K (the 8-K of 2009-02-26: Q4 2008; the 8-K of 2009-11-06: Q3 2009) ──
p = P8K["BX28"]
pre_u = first_row(p, r"Loss before income taxes", 3)
eps_u = first_row(p, r"GAAP EPS", 3)
q4 = next(pr for pr in PRINTS if pr["quarter"] == "Q4 2008")
assert pre_u[0] == q4["raw"]["pretax_m"] and eps_u[0] == q4["eps_q"], (pre_u, eps_u)
w = re.search(r"Subsequent to the release of earnings on January 28, the Company accrued for a patent litigation settlement and, as "
              r"expected, finalized a previously announced goodwill impairment charge\.", norm(text(p)))
assert w
tm_u = pre_u[-1] / q4["raw"]["rev_m"] * 100
tm0 = q4["raw"]["pretax_prior_m"] / q4["raw"]["rev_prior_m"] * 100
q4["restated"] = [{"published": SOURCES["BX28"]["published"], "source": "BX28", "pretax_m": pre_u[-1], "eps_q": eps_u[-1],
                   "pretax_margin": round(tm_u, 2), "pretax_margin_bp": round((tm_u - tm0) * 100, 1),
                   "note": f"updated by the 8-K of 2009-02-26: '{quote(p, w.group(0))}' (loss before income taxes "
                           f"${-pre_u[0]:,.0f}M to ${-pre_u[-1]:,.0f}M, GAAP EPS $({-eps_u[0]:.2f}) to $({-eps_u[-1]:.2f}))"}]
p = P8K["BX30"]
pre_u = first_row(p, r"Income \(loss\) before income taxes", 3)
eps_u = first_row(p, r"GAAP EPS", 3)
q3 = next(pr for pr in PRINTS if pr["quarter"] == "Q3 2009")
assert pre_u[0] == q3["raw"]["pretax_m"] and eps_u[0] == q3["eps_q"], (pre_u, eps_u)
w = re.search(r"Accordingly, the Company has updated its financial results for the third quarter and nine months ended September 30, "
              r"2009, recording a third quarter charge of \$294 million, on both a pre-tax and after-tax basis\.", norm(text(p)))
assert w
tm_u = pre_u[-1] / q3["raw"]["rev_m"] * 100
tm0 = q3["raw"]["pretax_prior_m"] / q3["raw"]["rev_prior_m"] * 100
q3["restated"] = [{"published": SOURCES["BX30"]["published"], "source": "BX30", "pretax_m": pre_u[-1], "eps_q": eps_u[-1],
                   "pretax_margin": round(tm_u, 2), "pretax_margin_bp": round((tm_u - tm0) * 100, 1),
                   "note": f"updated by the 8-K of 2009-11-06: '{quote(p, w.group(0))}' (income before income taxes "
                           f"${pre_u[0]:,.0f}M to $({-pre_u[-1]:,.0f})M, GAAP EPS ${eps_u[0]:.2f} to $({-eps_u[-1]:.2f}))"}]

# ── fiscal-year guides: FY2009 (first filed in the Q1 2009 release); the FY2008 and FY2009 guides given on the calls were never filed ──
FYG = [("Q1 2009", "BX24", r"The Company reaffirms its net sales estimate for the full year of 2009 of between \$([\d.]+) billion and "
                           r"\$([\d.]+) billion\.", r"The Company now expects net income on a GAAP basis of between \$([\d.]+) and "
                           r"\$([\d.]+) per share, as a result of first quarter litigation-related charges and discrete tax items\.",
        r"for the full year of between \$([\d.]+) and \$([\d.]+) per share\."),
       ("Q2 2009", "BX25", r"The Company has updated its net sales estimate for the full year of 2009 to between \$([\d.]+) billion and "
                           r"\$([\d.]+) billion\.", r"The Company expects net income on a GAAP basis of between \$([\d.]+) and \$([\d.]+) "
                           r"per share\.", r"for the full year of between \$([\d.]+) and \$([\d.]+) per share\."),
       ("Q3 2009", "BX26", r"The Company has updated its net sales estimate for the full year of 2009 to between \$([\d.]+) billion and "
                           r"\$([\d.]+) billion\.", r"The Company expects net income on a GAAP basis of between \$([\d.]+) and \$([\d.]+) "
                           r"per share\.", r"of between \$([\d.]+) and \$([\d.]+) per share\.")]
for q, sid, rx_r, rx_e, rx_a in FYG:
    p = PREL[q]
    t = norm(text(p))
    mr, me = re.search(rx_r, t), re.search(rx_e, t)
    ma = list(re.finditer(rx_a, t))
    assert mr and me and ma, q
    ma = ma[-1] if q != "Q3 2009" else next(x for x in ma if "for the full year" in t[x.start() - 400:x.start()])
    GUIDES.append({"fy": 2009, "published": SOURCES[sid]["published"], "source": sid, "doc": f"{q} release",
                   "eps_guide": [float(me.group(1)), float(me.group(2))], "eps_adj": [float(ma.group(1)), float(ma.group(2))],
                   "rev_guide_usd_b": [float(mr.group(1)), float(mr.group(2))],
                   "quote": f"'{quote(p, mr.group(0))}'; '{quote(p, me.group(0))}'"})
p = P8K["BX30"]
me = re.search(r"The Company now expects net income on a GAAP basis of \$([\d.]+) to \$([\d.]+) per share for the full year ending "
               r"December 31, 2009\.", norm(text(p)))
ma = first_row(p, r"Adjusted EPS - low", 1), first_row(p, r"Adjusted EPS - high", 1)
assert me
GUIDES.append({"fy": 2009, "published": SOURCES["BX30"]["published"], "source": "BX30", "doc": "8-K of 2009-11-06",
               "eps_guide": [float(me.group(1)), float(me.group(2))], "eps_adj": [ma[0][-1], ma[1][-1]],
               "quote": f"'{quote(p, me.group(0))}'"})
for q in ("Q4 2007", "Q4 2008"):          # the full-year guides given only on the conference calls (never filed): text only
    p = PREL[q]
    m = re.search(r"Full[- ]year 20\d\d sales and earnings per share guidance will be provided during the Company’s conference call "
                  r"with analysts tomorrow\.", norm(text(p)))
    assert m, q
    next(pr for pr in PRINTS if pr["quarter"] == q)["fy_guide_words"] = quote(p, m.group(0))
p = PREL["Q4 2006"]
m = re.search(r"Since these two markets are so significant to the Company’s forecasted results of operations in 2007, the Company "
              r"believes it is appropriate to provide guidance only for the first quarter\.", norm(text(p)))
assert m
FY07_WORDS = quote(p, m.group(0))

# ── the 8-Ks that add nothing to a guided number (words only) ──
p = P8K["BX27"]
m = re.search(r"Consistent with previous practice, the Company expects to exclude the net gains and losses associated with the items "
              r"above from its adjusted earnings per share for the third quarter\.", norm(text(p)))
assert m
NOTHING = {"BX27": quote(p, m.group(0))}
p = P8K["BX29"]
m = re.search(r"These charges are in line with those included in the Company's first quarter GAAP earnings per share guidance\.",
              norm(text(p)))
assert m
NOTHING["BX29"] = quote(p, m.group(0))

# the 2006 net special charges (per share only) and each later year's adjusted measure (it also removes amortization)
p = PREL["Q4 2006"]
m = re.search(r"Reported results for 2006 included net special charges \(after-tax\) of approximately \$4\.5 billion, or approximately "
              r"\$3\.55 per share, which consisted primarily of:", norm(text(p)))
assert m
SPEC06 = quote(p, m.group(0))
m = re.search(r"Adjusted net income for the year, excluding net special charges and amortization and stock compensation expense, was "
              r"\$1\.4 billion, or \$1\.12 per share\.", norm(text(p)))
assert m
ADJ06 = quote(p, m.group(0))
p = PREL["Q2 2007"]
m = re.search(r"In the past, the reconciliation between GAAP and adjusted EPS has excluded net special charges, amortization and stock "
              r"compensation expense\. Beginning in the third quarter, the Company will exclude only acquisition-related charges and "
              r"amortization expense\.", norm(text(p)))
assert m
ADJ_DEF07 = quote(p, m.group(0))
for q in ("Q4 2007", "Q4 2008"):
    p = PREL[q]
    first_row(p, r"Amortization expense", 2)
p = PREL["Q4 2007"]
m = re.search(r"Adjusted earnings, excluding acquisition, divestiture, litigation and restructuring-related charges, and amortization "
              r"expense, are estimated to range between \$0\.15 and \$0\.20 per share\.", norm(text(p)))
assert m
ADJ_DEF08 = quote(p, m.group(0))

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 4. History vintages: the FY2006, FY2007 and FY2008 10-Ks
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════


def five_year(fy):
    """Item 6: net sales, income before income taxes, net income, diluted EPS and diluted shares, newest first ($ millions)."""
    p = P10K[fy]
    ls = text(p).split("\n")
    i = next(j for j, l in enumerate(ls) if l.strip() == "FIVE-YEAR SELECTED FINANCIAL DATA")
    blk = ls[i:i + 40]
    hdr = next(l for l in blk if l.startswith("Year Ended December 31, |"))
    years = [int(x) for x in re.findall(r"20\d\d", hdr)]
    g = lambda rx: nums(quote(p, next(l for l in blk if re.match(rx, l))))
    out = {"years": years, "sales": g(r"Net sales \|"), "pretax": g(r"(Loss \(income\)|\(Loss\) income) before income taxes \|"),
           "net": g(r"Net \(loss\) income \|"),
           "eps": g(r"(Net \(loss\) income per common share — assuming dilution|Assuming dilution) \|")}
    try:
        out["shares"] = g(r"Weighted average shares outstanding — assuming dilution \|")
    except StopIteration:      # FY2007-FY2008: the statement of operations' three years only
        out["shares"] = None
    for k_, v in out.items():
        assert k_ == "shares" and v is None or len(v) == 5, (fy, k_, v)
    return out


FIVE = {fy: five_year(fy) for fy in (2006, 2007, 2008)}


def stmt_shares(fy):
    p = P10K[fy]
    ls = text(p).split("\n")
    i = next(j for j, l in enumerate(ls) if l.startswith("Net sales |") and len(nums(l)) == 3)
    l = next(l for l in ls[i:i + 45] if l.startswith("Assuming dilution |") and "." in l.split("|")[1] and num(l.split("|")[1]) > 100)
    return nums(quote(p, l))


def tax3(fy):
    p = P10K[fy]
    ls = text(p).split("\n")
    i = next(j for j, l in enumerate(ls) if l.startswith("Net sales |") and len(nums(l)) == 3)
    return nums(quote(p, next(l for l in ls[i:i + 30] if re.match(r"Income tax(es| \(benefit\) expense| expense \(benefit\)| expense)? \|", l))))


def cash_flow(fy):
    p = P10K[fy]
    ls = text(p).split("\n")
    ocf = nums(quote(p, next(l for l in ls if l.startswith("Cash provided by operating activities |"))))
    k = [j for j, l in enumerate(ls) if l.startswith("Cash provided by operating activities |")][-1]    # the cash flow statement
    j = next(j for j in range(k, k + 10) if ls[j].strip() == "Property, plant and equipment")
    capex = nums(quote(p, ls[j + 1]))
    assert ls[j + 1].startswith("Purchases |")
    cash = nums(quote(p, next(l for l in ls if l.startswith("Cash and cash equivalents at end of year |"))))
    return ocf[0], capex[0], cash[0]


def divisions(fy):
    """The MD&A's net sales by division: Cardiovascular, Endosurgery, Neuromodulation (and, from the FY2008 10-K, divested
    businesses), this year and the year before ($ millions)."""
    p = P10K[fy]
    ls = text(p).split("\n")
    i = next(j for j, l in enumerate(ls) if re.match(r"Interventional Cardiology \|", l))
    blk = ls[i:i + 20]
    names = (("Cardiovascular", r"Cardiovascular( Group)? \|"), ("Endosurgery", r"Endosurgery( Group)? \|"),
             ("Neuromodulation", r"Neuromodulation \|"), ("Divested businesses", r"Divested businesses \|"))
    out = []
    for name, rx in names:
        l = ([l for l in blk if re.match(rx, l)] or [None])[-1]     # the group total (the FY2008 10-K also prints a sub-total)
        if l is None:
            assert name == "Divested businesses" and fy < 2008
            continue
        v = nums(quote(p, l))
        out.append((name, v[0], v[1]))
    ww = nums(quote(p, next(l for l in blk if l.startswith("Worldwide |"))))
    assert abs(sum(v for _, v, _ in out) - ww[0]) < 1.5, (fy, out, ww)
    return out


WHY_PAT = r"Boston Scientific Corporation is a worldwide developer, manufacturer and marketer of medical devices that are used in a broad " \
          r"range of interventional medical specialties[^.]*\."
DIV_PAT = {2006: r"We have not paid a cash dividend during the past two years\.", 2007: r"We have not paid a cash dividend during the past two years\.",
           2008: r"We did not pay a cash dividend in 2008, 2007 or 2006\."}
LOSS_NOTE = {
    2006: (f"a loss: $(2.81) a diluted share (the FY2006 10-K, Item 6); the Q4 2006 release states the year's special charges per share "
           f"only ('{SPEC06}' $3.55), and its adjusted figure removes amortization and stock compensation expense, which recur "
           f"('{ADJ06}'), so no filing publishes the year excluding only one-offs; a loss has no P/E, so the year is excluded as the "
           "latest year and then a gap (the NKE FY2018, BMY FY2015, MU and AMD rule)"),
    2007: (f"a loss: $(0.33) a diluted share (the Q4 2007 release, then the FY2007 10-K); from the Q3 2007 release the company's adjusted "
           f"EPS excludes acquisition-related charges and amortization expense ('{ADJ_DEF07}'), and from the Q4 2007 release "
           "'acquisition, divestiture, litigation and restructuring-related charges, and amortization expense': amortization recurs, so "
           "no filing publishes the year excluding only one-offs; a loss has no P/E, so the year is excluded as the latest year and "
           "then a gap"),
    2008: ("a loss: $(1.38) a diluted share in the Q4 2008 release, $(1.36) in the FY2008 10-K (after the 8-K of 2009-02-26's goodwill "
           "impairment finalization and litigation settlement); the adjusted figure still removes amortization expense, which recurs, "
           "so no filing publishes the year excluding only one-offs; a loss has no P/E, so the year is excluded as the latest year and "
           "then a gap"),
}
quote(P10K[2005], "Net income (loss) per common share—assuming dilution | 0.75 | 1.24 | 0.56 | 0.45 | (0.07)")
quote(P10K[2005], "Purchased research and development | 276 | 65 | 37 | 85 | 282")
FIRST_EXCL = {"2001": ("a loss: $(0.07) a diluted share (the FY2005 10-K, Item 6, the latest filing published by the first vintage that "
                       "reports the year, after the two-for-one split of 2003), after $282M of purchased research and development; no "
                       "earnings release of 2001-2002 is filed on EDGAR and no 10-K read publishes the year's EPS excluding only its "
                       "one-offs, so 2001 is excluded and the years before it with it (the MU, NEM, HON and AMGN rule): the history and "
                       "the P/E window start with 2002")}


def vintage(fy):
    p = P10K[fy]
    five = FIVE[fy]
    eps_g, rev, shares, eps_src, rev_src, sh_src = {}, {}, {}, {}, {}, {}
    for f in (2006, 2007, 2008):                    # each year from the latest 10-K that reports it, from 2002
        if f > fy:
            continue
        fv = FIVE[f]
        for j, y in enumerate(fv["years"]):
            if y >= 2002:
                eps_g[str(y)], rev[str(y)] = fv["eps"][j], round(fv["sales"][j] / 1000, 3)
                eps_src[str(y)] = rev_src[str(y)] = TENK_ID[f]
                if fv["shares"]:
                    shares[str(y)], sh_src[str(y)] = fv["shares"][j], TENK_ID[f]
        if not fv["shares"]:
            ss = stmt_shares(f)
            for j in range(3):
                shares[str(f - j)], sh_src[str(f - j)] = ss[j], TENK_ID[f]
    eps_n = {str(y): v[0] for y, v in ADJ.items()}
    excl = {str(y): LOSS_NOTE[y] for y in (2006, 2007, 2008) if y <= fy}
    for y in excl:
        assert eps_g[y] < 0, (fy, y)
    st = STMT[fy][fy]
    tx = tax3(fy)[0]
    ocf, capex, cash = cash_flow(fy)
    grp = divisions(fy)
    why_m = re.search(WHY_PAT, norm(text(p)))
    assert why_m
    dv = re.search(DIV_PAT[fy], norm(text(p)))
    assert dv
    assert not re.search(r"cyclical", text(p), re.I), (fy, "a 10-K that calls the business cyclical")
    ls = text(p).split("\n")
    us_l = next(l for l in ls if l.startswith("United States |") and len(nums(l)) >= 3)
    it_l = next(l for l in ls if l.startswith("International |") and len(nums(l)) >= 3)
    u3, i3 = nums(quote(p, us_l))[:3], nums(quote(p, it_l))[:3]
    adj_text = "; ".join(f"{y} ${v[0]:.2f} ({v[1]})" for y, v in sorted(ADJ.items()))
    v = {
        "published": SOURCES[TENK_ID[fy]]["published"],
        "sources": sorted({*eps_src.values(), *sh_src.values(), "BX8", "BX12", "BX13", "BX14"}, key=lambda s: int(s[2:])),
        "company": "Boston Scientific Corporation", "exchange": "NYSE", "fy_label": f"FY{fy % 100:02d}",
        "business_line": "medical devices: interventional cardiology (drug-eluting stents), cardiac rhythm management, endosurgery "
                         "and neuromodulation",
        "fiscal_year_ends": {y: f"{y}-12-31" for y in rev},
        "eps_gaap": eps_g, "eps_normalized": eps_n, "eps_sources": {**eps_src, **{str(y): v_[1] for y, v_ in ADJ.items()}},
        "eps_published": {str(y): SOURCES[v_[1]]["published"] for y, v_ in ADJ.items()},
        "eps_excluded": excl,
        "revenue_usd_b": rev, "revenue_sources": rev_src, "revenue_label": "net sales",
        "diluted_shares_m": shares, "shares_sources": sh_src,
        "shares_note": "weighted average shares outstanding assuming dilution, millions (Item 6, else the statement of operations)",
        "pe_window_start": "2002-01-01",
        "eps_first_excluded": FIRST_EXCL,
        "normalization": ("diluted EPS at the company's net income per share excluding net special charges for 2002-2005 (" + adj_text +
                          "; the releases list each year's special charges: litigation settlements and credits, purchased research and "
                          "development, retirement benefit and business optimization costs, a civil settlement, a stock option "
                          "modification and the repatriation tax: one-offs, the ACN and SYK rule; GAAP " +
                          ", ".join(f"{y} ${eps_g[str(y)]:.2f}" for y in range(2002, 2006)) + "); 2001 is a loss with no figure "
                          "excluding only one-offs, so the history and the P/E window start with 2002; " +
                          " ".join(f"FY{int(y) % 100:02d} is excluded (a loss with no figure excluding only one-offs)." for y in excl)),
        "adj_quotes": {str(y): v_[2] for y, v_ in ADJ.items()},
        "special_charges_quotes": {str(y): CHG[y] for y in sorted(CHG)},
        "margin_signal_name": "Pre-tax margin change",
        "prev_fy_pretax_margin": round(st[2] / st[0] * 100, 2),
        "prev_fy_pretax_margin_note": f"FY{fy % 100:02d} {'loss' if st[2] < 0 else 'income'} before income taxes ${st[2]:,.0f}M / net "
                                      f"sales ${st[0]:,.0f}M (FY{fy} 10-K)",
        "prev_fy_gross_margin": round((st[0] - st[1]) / st[0] * 100, 2),
        "prev_fy_sales_growth": pct(st[0], STMT[fy][fy - 1][0]),
        "prev_fy_us_pct": pct(u3[0], u3[1]), "prev_fy_intl_pct": pct(i3[0], i3[1]),
        "tax_rate": round(tx / st[2], 4),
        "tax_note": f"FY{fy % 100:02d} income tax ${tx:,.0f}M on {'a pre-tax loss of ' if st[2] < 0 else 'pre-tax income of '}"
                    f"${abs(st[2]):,.0f}M (FY{fy} 10-K, as reported)",
        "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((ocf + capex) / 1000, 2),
        "fcf_note": f"cash provided by operating activities ${ocf:,.0f}M less purchases of property, plant and equipment ${-capex:,.0f}M",
        "cash_b": round(cash / 1000, 2), "cash_note": f"cash and cash equivalents ${cash:,.0f}M at December 31",
        "dividend_annual": 0.0,
        "dividend_note": f"no dividend ('{quote(p, dv.group(0))}', FY{fy} 10-K, Item 5)",
        "cash_return_text": "no dividend and no share repurchase program in the range",
        "groups": [[n, round(v_ / 1000, 3), pct(v_, v0)] for n, v_, v0 in sorted(grp, key=lambda x: -x[1])],
        "groups_basis": f"FY{fy % 100:02d} net sales by division (FY{fy} 10-K, MD&A)",
        "why": f"'{quote(p, why_m.group(0))}' (FY{fy} 10-K, Item 1); no Boston Scientific 10-K of FY2006{'' if fy == 2006 else f'-FY{fy}'} calls the business cyclical",
    }
    return v


VINTAGES = [vintage(fy) for fy in (2006, 2007, 2008)]

FACTS = {
    "_doc": ("Boston Scientific Corporation (NYSE: BSX, CIK 885725), facts for the retrospective series (retro/README.md, 'BSX'); "
             "generated by retro/generators/bsx/gen_bsx.py from the filings' converted rows. Every value cites a source whose "
             "published date bounds its use."),
    "ticker": "BSX",
    "sources": dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:]))),
    "history_vintages": VINTAGES,
    "prints": PRINTS,
    "guides": GUIDES,
    "dividends": [],
    "events": [],
    "company_names": [],
    "splits": [{"effective": "2003-11-06", "ratio": 2, "source": "BX6",
                "quote": quote(P10K[2003], "All references in MD&A, the consolidated financial statements and the notes\nthereto "
                                           "related to common shares, share prices, and per share amounts have been\nretroactively "
                                           "restated for the two-for-one common stock split that was effected\nin the form of a 100 "
                                           "percent stock dividend on November 5, 2003.")}],
    "distributions": [],
    "fy07_guide_words": {"source": "BX15", "quote": FY07_WORDS},
    "adds_nothing": {k: {"source": k, "quote": v} for k, v in NOTHING.items()},
    "adjusted_definitions": {"BX17": ADJ_DEF07, "BX19": ADJ_DEF08},
    "rule_t": RULE_T,
    "price_basis": ("Yahoo's BSX series is adjusted for the two-for-one splits of 1998-12-01 and 2003-11-06 and books no later split, "
                    "distribution or dividend; every P/E window here starts on 2002-01-01, and every per-share fact in this file comes "
                    "from a filing published after the 2003 split (the split record restates none), so Yahoo's close is the price as "
                    "traded on each built date and the window's 2002-2003 closes are on the post-split basis of the EPS they divide."),
}

out = json.dumps(FACTS, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(D, "checklist_bsx.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        same = fh.read() == out
    print("BSX.json reproduced byte for byte" if same else "BSX.json DIFFERS from the generator's output")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
print(f"wrote {OUT}: {len(SOURCES)} sources, {len(VINTAGES)} vintages, {len(PRINTS)} prints, {len(GUIDES)} guides; "
      f"{sum(len(v) for v in CHECKLIST.values())} quoted strings -> {os.path.join(D, 'checklist_bsx.json')}")
