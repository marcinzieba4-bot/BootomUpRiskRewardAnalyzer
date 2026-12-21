#!/usr/bin/env python3
"""
Generate retro/facts/JNJ.json (Johnson & Johnson, NYSE: JNJ, CIK 200406) for 2008-2009 from the filings' converted rows.

    python3 -I retro/generators/jnj/gen_jnj.py FILINGS_DIR [--check]

FILINGS_DIR is the edgar.py download directory (session scratchpad, never committed):
    python3 retro/tools/edgar.py index 200406 DIR
    python3 retro/tools/edgar.py fetch 200406 DIR --from 2006-10-01 --to 2010-02-28 --forms 8-K 10-Q 10-K 10-K/A
    python3 retro/tools/edgar.py fetch 200406 DIR --from 1997-01-01 --to 2006-09-30 --forms 10-K 10-K405 10-K/A
Every figure is read from its own row (a release's condensed consolidated statement of earnings and supplementary sales data, a
10-K Exhibit 13's eleven-year Summary of Operations and Statistical Data, statement of earnings, cash flow statement, balance sheet
and segment note), every rate is computed, every quoted sentence is asserted present in its own filing, and DIR/checklist.json is
written for retro/tools/verbatim.py. The 2007 releases are plain-text exhibits; they are read on whitespace-collapsed text. Each
source's date comes from EDGAR's acceptance time (UTC, converted to ET): accepted at or after 16:00 ET, the next trading day (JNJ's
own price series); before 2003 EDGAR gives the filing date only. --check compares the output with the committed fact sheet.

Later ranges extend this file: add their 10-Ks to TENK/VINTAGE_FYS, their releases to REL and their dividend 10-Qs to DIV, keeping
every source id already given (JJ1-JJ27) so the 2008-2009 facts stay byte for byte.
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
OUT = os.path.join(ROOT, "retro", "facts", "JNJ.json")
ET = ZoneInfo("America/New_York")
CIK = "200406"
D = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST = {}

sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402
_c = retro_tool.chart("JNJ")
DAYS = sorted({dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
               for t, c in zip(_c["timestamp"], _c["indicators"]["quote"][0]["close"]) if c is not None})
CLOSE = {dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat(): c
         for t, c in zip(_c["timestamp"], _c["indicators"]["quote"][0]["close"]) if c is not None}
ALLROWS = {r[3]: r for r in json.load(open(os.path.join(D, "allrows.json"), encoding="utf-8"))}


def dated(acc):
    """(published, filed text) by the acceptance-time rule."""
    r = ALLROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if r[1][11:19] in ("05:00:00", "04:00:00"):        # EDGAR gives the filing date only (before 2003)
        return day, f"filed {day} (EDGAR gives the filing date only)"
    hm = t.strftime("%H:%M")
    if hm >= "16:00":
        nxt = next(d for d in DAYS if d > day)
        return nxt, f"{t.strftime('%Y-%m-%d %H:%M')} ET, after the close"
    if hm < "09:30":
        return day, f"{t.strftime('%Y-%m-%d %H:%M')} ET, before the open"
    return day, f"{t.strftime('%Y-%m-%d %H:%M')} ET, during the session"


def path(sub, acc, pat):
    ps = sorted(p for p in glob.glob(os.path.join(D, sub, acc, pat)))
    assert len(ps) == 1, (acc, pat, ps)
    return ps[0]


def text(p):
    with open(p, encoding="utf-8", errors="replace") as fh:
        return fh.read()


norm = lambda s: re.sub(r"\s+", " ", s)


def quote(p, s):
    """Assert s (whitespace collapsed) is in file p; record it for verbatim.py."""
    assert norm(s) in norm(text(p)), (p, s[:120])
    CHECKLIST.setdefault(p, []).append(s)
    return s


def tok(c):
    """One cell or token as a number (None for a dash); '$', '%' and thousands commas dropped, parentheses negative."""
    c = c.strip().replace("$", "").replace("%", "").replace(",", "").replace(" ", "")
    if c in ("-", "—", "–", ""):
        return None
    neg = c.startswith("(") and c.endswith(")")
    v = float(c.strip("()"))
    return -v if neg else v


FOOT = re.compile(r"^\(\d\)$")          # a footnote marker such as (1): not a figure


def cells(line):
    """A converted row's cells after the label, as numbers in place (None for a dash), footnote markers and text dropped. A
    negative percent the converter split across two cells ('(4.9 | ) %') is joined first."""
    line = re.sub(r"\(([\d.,]+) \| \) ?%", r"(\1)%", line)
    out = []
    for c in line.split("|")[1:]:
        c = c.strip()
        if FOOT.match(c.replace(" ", "")):
            continue
        if re.fullmatch(r"\$?\s*\(?\s*[\d,]+(\.\d+)?\s*\)?\s*%?", c) or c in ("-", "—", "–"):
            out.append(tok(c))
    return out


def rows(p, label):
    """Every row of a converted (.rows.txt) file whose first cell is exactly label: [(line, numbers)]."""
    return [(l, cells(l)) for l in text(p).split("\n") if "|" in l and l.split("|")[0].strip() == label]


def row(p, label, nth=0):
    rs = rows(p, label)
    assert len(rs) > nth, (p, label, nth)
    quote(p, rs[nth][0])
    return rs[nth][1]


NUMTOK = r"(?:\$\s*)?\(?[\d,]+(?:\.\d+)?\)?(?:\s*%)?"


def plain(p, label, nth=0):
    """A plain-text exhibit (2007): the nth span 'label' followed by its figures on the whitespace-collapsed text; the span is
    asserted and its figures returned (footnote markers such as (1) dropped)."""
    t = norm(text(p))
    ms = list(re.finditer(re.escape(label) + r"((?:\s+(?:" + NUMTOK + r"|-))+)", t))
    assert len(ms) > nth, (p, label, nth)
    m = ms[nth]
    quote(p, m.group(0))
    out = []
    for x in re.findall(NUMTOK + r"|(?<=\s)-(?=\s|$)", m.group(1)):
        if FOOT.match(x.replace(" ", "")):
            continue
        out.append(tok(x))
    return out


def url_for(acc, docfile):
    return f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{docfile}"


SOURCES = {}


def source(sid, acc, sub, pat, title, supports):
    p = path(sub, acc, pat)
    doc = os.path.basename(p).split("__", 1)[1]
    doc = doc.replace(".rows.txt", ".htm") if doc.endswith(".rows.txt") and os.path.exists(p.replace(".rows.txt", ".htm")) else doc
    if not re.search(r"\.(htm|txt)$", doc):
        doc = f"{acc}.txt"           # a plain-text 10-K: the full submission
    pub, filed = dated(acc)
    SOURCES[sid] = {"published": pub, "filed": filed, "title": title, "url": url_for(acc, doc), "supports": supports}
    return p


pct = lambda a, b: round((a / b - 1) * 100, 1)
MONTH = {m: i + 1 for i, m in enumerate(["january", "february", "march", "april", "may", "june", "july", "august", "september",
                                           "october", "november", "december"])}

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 1. The fiscal calendar: Johnson & Johnson's fiscal year ends on the Sunday nearest the end of December; each 10-K's cover
#    states its own year's end (FY1996-FY2008).
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
TENK = {   # fiscal year -> (accession, main document pattern, Exhibit 13 pattern or None)
    1996: ("0000950123-97-002843", "10-K405__1", None), 1997: ("0000950123-98-003008", "10-K405__1", None),
    1998: ("0000950123-99-002942", "10-K__1", None), 1999: ("0000950123-00-003132", "10-K405__1", None),
    2000: ("0000950123-01-002941", "10-K405__y46182e10-k405.txt", None),
    2001: ("0000950123-02-002712", "10-K__y58008e10-k.txt", None),
    2002: ("0000950123-03-002936", "10-K__y83983e10vk.txt", None), 2003: ("0000950123-04-003155", "10-K__y94471e10vk.txt", None),
    2004: ("0000950123-05-003140", "10-K__y06203e10vk.txt", None),
    2005: ("0000950123-06-003129", "10-K__y17887e10vk.rows.txt", None),
    2006: ("0000950123-07-002542", "10-K__y29901e10vk.rows.txt", "EX-13__y29901exv13.rows.txt"),
    2007: ("0000950123-08-002130", "10-K__y47910e10vk.rows.txt", "EX-13__y47910exv13.rows.txt"),
    2008: ("0000950123-09-003187", "10-K__y74152e10vk.rows.txt", "EX-13__y74152exv13.rows.txt")}
TENK_ID = {1996: "JJ1", 1997: "JJ2", 1998: "JJ3", 1999: "JJ4", 2000: "JJ5", 2001: "JJ6", 2002: "JJ7", 2003: "JJ8", 2004: "JJ9",
           2005: "JJ10", 2006: "JJ11", 2007: "JJ16", 2008: "JJ22"}
VINTAGE_FYS = (2006, 2007, 2008)
P10K, P13 = {}, {}
FY_ENDS, FY_END_SRC = {}, {}
for fy, (acc, pat, ex13) in TENK.items():
    kind = "10-K405" if "10-K405" in pat else "10-K"
    if fy in VINTAGE_FYS:
        title = f"Johnson & Johnson FY{fy} 10-K (with Exhibit 13, the Annual Report's financial section)"
        sup = ("cover (fiscal year end), Item 1 (General, Patents and Trademarks); Exhibit 13: Summary of Operations and "
               "Statistical Data, statements of earnings and cash flows, balance sheet, segment note, dividend declaration")
        if fy == 2006:
            sup += "; rule T (the Summary's 1996-2006 columns)"
    else:
        title = f"Johnson & Johnson FY{fy} {kind}"
        sup = "cover: the fiscal year end"
    P10K[fy] = source(TENK_ID[fy], acc, "tenk", pat, title, sup)
    if ex13:
        P13[fy] = path("tenk", acc, ex13)
    t = norm(text(P10K[fy]))
    m = re.search(r"(?i)for the fiscal year ended ([A-Za-z]+) (\d{1,2}), (\d{4})", t)
    assert m, (fy, "cover")
    quote(P10K[fy], m.group(0))
    end = dt.date(int(m.group(3)), MONTH[m.group(1).lower()], int(m.group(2)))
    assert abs((end - dt.date(fy, 12, 31)).days) <= 6 and end.weekday() == 6, (fy, end, "the Sunday nearest December 31")
    FY_ENDS[str(fy)], FY_END_SRC[str(fy)] = end.isoformat(), TENK_ID[fy]
FY_RULE_Q = "The Company follows the concept of a fiscal year which ends on the Sunday nearest to the end of the month of December."
quote(P13[2006], FY_RULE_Q)

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 2. The eleven-year Summary of Operations and Statistical Data (Exhibit 13) of each vintage 10-K
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════


def summary(fy):
    """The Summary of Operations and Statistical Data: {label: [values newest first]} and the header years."""
    p = P13[fy]
    lines = text(p).split("\n")
    i = next(j for j, l in enumerate(lines)
             if re.fullmatch(rf"(?i)summary of operations and statistical data {fy - 10} ?- ?{fy}", l.strip()))
    want = [str(y) for y in range(fy, fy - 11, -1)]
    yrs = lambda l: [c.strip() for c in l.split("|") if re.fullmatch(r"\d{4}", c.strip())]
    k = next(j for j in range(i, i + 4) if yrs(lines[j]) == want)
    hdr = [int(x) for x in want]
    blk = lines[k:k + 60]
    out = {}
    for lab in ("Sales to customers — U.S.", "Sales to customers — International", "Total sales", "Cost of products sold",
                "Purchased in-process research and development", "Earnings before provision for taxes on income",
                "Provision for taxes on income", "Net earnings", "Diluted net earnings per share of common stock",
                "Dividends paid per share", "Market price per share (year-end close)", "— diluted"):
        alias = {lab, lab.replace("Sales to customers —", "Sales to customer —")}
        r = [l for l in blk if l.split("|")[0].strip() in alias]
        assert r, (fy, lab)
        v = cells(quote(p, r[0]))
        v = [0.0 if x is None else x for x in v]            # '—' in the in-process R&D row is none that year
        assert len(v) == 11, (fy, lab, v)
        out[lab] = v
    for j in range(11):     # identities: U.S. + international = total sales
        assert abs(out["Sales to customers — U.S."][j] + out["Sales to customers — International"][j] - out["Total sales"][j]) < 1.5
        assert abs(out["Earnings before provision for taxes on income"][j] - out["Provision for taxes on income"][j]
                   - out["Net earnings"][j]) < 1.5, (fy, hdr[j])
    return hdr, out


SUM = {fy: summary(fy) for fy in VINTAGE_FYS}
# the same year in two summaries must agree (each later 10-K reprints ten of its eleven years)
for a, b in ((2006, 2007), (2007, 2008)):
    ha, va = SUM[a]
    hb, vb = SUM[b]
    for lab in ("Total sales", "Sales to customers — U.S.", "Diluted net earnings per share of common stock", "— diluted",
                "Earnings before provision for taxes on income"):
        for y in set(ha) & set(hb):
            assert va[lab][ha.index(y)] == vb[lab][hb.index(y)], (lab, y, a, b)
# Yahoo's close is the price as traded: the FY2006 Summary's year-end closes 2002-2006 equal Yahoo's (the 2001 split precedes them)
for y, (h, v) in [(y, SUM[2006]) for y in range(2002, 2007)]:
    last = max(d for d in CLOSE if d <= FY_ENDS[str(y)])
    assert abs(CLOSE[last] - v["Market price per share (year-end close)"][h.index(y)]) < 0.01, (y, last, CLOSE[last])

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 3. Rule T: fiscal 1997-2006, every change from the FY2006 10-K's Summary (the latest 10-K public on 2008-01-04 that reports
#    both years of each change: its eleven columns report every year 1996-2006)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
h6, s6 = SUM[2006]
col = lambda lab, y: s6[lab][h6.index(y)]
RT = {}
for y in range(1997, 2007):
    RT[str(y)] = {"source": "JJ11",
                  "us_m": [col("Sales to customers — U.S.", y - 1), col("Sales to customers — U.S.", y)],
                  "total_m": [col("Total sales", y - 1), col("Total sales", y)],
                  "revenues_m": [col("Total sales", y - 1), col("Total sales", y)],
                  "product_sales_m": [col("Total sales", y - 1), col("Total sales", y)],
                  "cost_of_sales_m": [col("Cost of products sold", y - 1), col("Cost of products sold", y)],
                  "pretax_m": [col("Earnings before provision for taxes on income", y - 1),
                               col("Earnings before provision for taxes on income", y)]}


def rt_value(k, r):
    if k == "us":
        return round((r["us_m"][1] / r["us_m"][0] - 1) * 100, 2)
    if k == "intl":
        (u0, u1), (t0, t1) = r["us_m"], r["total_m"]
        return round(((t1 - u1) / (t0 - u0) - 1) * 100, 2)
    if k == "sales":
        return round((r["revenues_m"][1] / r["revenues_m"][0] - 1) * 100, 2)
    if k == "gross_margin":
        (a0, a1), (c0, c1) = r["product_sales_m"], r["cost_of_sales_m"]
        return round(((a1 - c1) / a1 - (a0 - c0) / a0) * 10000, 1)
    (a0, a1), (p0, p1) = r["revenues_m"], r["pretax_m"]
    return round((p1 / a1 - p0 / a0) * 10000, 1)


RULE_T = {"_doc": ("Rule T thresholds over fiscal 1997-2006, the decade of the FY2006 10-K (the vintage public on 2008-01-04): "
                   "every change from that 10-K's Exhibit 13 Summary of Operations and Statistical Data 1996-2006, whose eleven "
                   "columns report both years of every change (one basis, as published: the poolings of the period, Centocor in "
                   "1999 and ALZA in 2001, are restated into the earlier years there). U.S. and international: 'Sales to customers "
                   "— U.S.' and '— International'; total sales, cost of products sold and earnings before provision for taxes on "
                   "income from the same table. The gross margin is sales less cost of products sold over sales; the pre-tax "
                   "margin is earnings before provision for taxes on income over sales. Thresholds: XBULL the best value, BULL "
                   "the median, BASE the worst, BEAR one median-to-worst step beyond the worst; rounded half up to whole percent "
                   "and to 10 bp.")}
for k, unit in (("us", 1), ("intl", 1), ("sales", 1), ("gross_margin", 10), ("pretax_margin", 10)):
    vals = {y: rt_value(k, r) for y, r in RT.items()}
    v = sorted(vals.values())
    n = len(v)
    med = (v[n // 2 - 1] + v[n // 2]) / 2
    rnd = lambda x: math.floor(x / unit + 0.5) * unit
    th = {"BEAR": rnd(v[0] + (v[0] - med)), "BASE": rnd(v[0]), "BULL": rnd(med), "XBULL": rnd(v[-1])}
    keys = {"us": ("us_m", "total_m"), "intl": ("us_m", "total_m"), "sales": ("revenues_m",),
            "gross_margin": ("product_sales_m", "cost_of_sales_m"), "pretax_margin": ("revenues_m", "pretax_m")}[k]
    RULE_T[k] = {"unit": unit, "lower_is_better": False, "values": vals,
                 "raw": {y: {"source": r["source"], **{kk: r[kk] for kk in keys}} for y, r in RT.items()},
                 "thresholds": th}

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 4. History vintages: the FY2006, FY2007 and FY2008 10-Ks
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════


def stmt3(fy, lab, nth=0):
    """A three-year statement row of Exhibit 13 (newest first)."""
    v = row(P13[fy], lab, nth)
    assert len(v) >= 3, (fy, lab, v)
    return v[:3]


def segments(fy):
    """The segment note's sales to customers (three years): [(segment, [y, y-1, y-2])]."""
    p = P13[fy]
    lines = text(p).split("\n")
    i = next(j for j, l in enumerate(lines) if l.startswith("Worldwide total |"))
    blk = lines[i - 14:i + 1]
    out = []
    for name in ("Consumer", "Pharmaceutical", "Medical Devices and Diagnostics"):
        k = next(j for j, l in enumerate(blk) if l.startswith(f"{name} —"))        # the segment's name, then its three rows
        k += 0 if "|" in blk[k] else 1
        assert blk[k + 2].startswith("Total |"), (fy, name)
        out.append((name, cells(quote(p, blk[k + 2]))))
    wt = cells(quote(p, blk[-1]))
    for j in range(3):
        assert abs(sum(v[j] for _, v in out) - wt[j]) < 1.5, (fy, "segments add to the worldwide total")
    return out, wt


WHY = {
    2006: [r"Johnson & Johnson’s primary focus has been on products related to human health and well-being\.",
           r"This Committee oversees and coordinates the activities of the Consumer, Pharmaceutical and Medical Devices and "
           r"Diagnostics business segments\.",
           r"Sales of the Company’s two largest products, RISPERDAL® ?/RISPERDAL® CONSTA® and PROCRIT® ?/EPREX®, accounted for "
           r"approximately 8% and 6% of Johnson & Johnson’s total revenues, respectively, for fiscal 2006\.",
           r"During 2004, 2005 and 2006, DURAGESIC®/Fentanyl Transdermal \(fentanyl transdermal system\) lost its basic patent "
           r"protection and is subject to generic competition in the United States and certain international markets and EPREX® "
           r"\(Epoetin alfa\) lost its basic patent protection and is subject to generic competition in international markets\.",
           r"RISPERDAL®, which is scheduled to expire in the United States in December 2007, and TOPAMAX®, which is scheduled to "
           r"expire in the United States in September 2008\."],
    2007: [r"Johnson & Johnson’s primary focus has been on products related to human health and well-being\.",
           r"This Committee oversees and coordinates the activities of the Consumer, Pharmaceutical and Medical Devices and "
           r"Diagnostics business segments\.",
           r"Sales of the Company’s two largest products, RISPERDAL® and REMICADE®, accounted for approximately 6% and 5% of "
           r"Johnson & Johnson’s total revenues, respectively, for fiscal 2007\.",
           r"The material patents that expired in 2007 or will expire in 2008 are related to RISPERDAL®, which expired in the "
           r"United States in December 2007, and TOPAMAX®, which is scheduled to expire in the United States in September 2008\."],
    2008: [r"Johnson & Johnson’s primary focus has been on products related to human health and well-being\.",
           r"This Committee oversees and coordinates the activities of the Consumer, Pharmaceutical and Medical Devices and "
           r"Diagnostics business segments\.",
           r"Sales of the Company’s two largest products, REMICADE® \(infliximab\) and TOPAMAX® \(topiramate\), accounted for "
           r"approximately 6% and 4% of Johnson & Johnson’s total revenues, respectively, for fiscal 2008\.",
           r"The material patents that expired in 2007 and 2008 are related to RISPERDAL® \(risperidone\), which expired in the "
           r"United States in December 2007, and TOPAMAX®, which expired in the United States in September 2008\.",
           r"The next significant patent scheduled to expire on December 20, 2010 is for LEVAQUIN® \(levofloxacin\), which "
           r"accounted for 2\.5% of the Company’s 2008 sales\."]}
DIV_10K = {2006: r"On January 2, 2007, the Board of Directors declared a regular cash dividend of \$0\.375 per share",
           2007: r"On January 2, 2008, the Board of Directors declared a regular cash dividend of \$0\.415 per share",
           2008: r"On January 5, 2009, the Board of Directors declared a regular cash dividend of \$0\.460 per share"}


def vintage(fy):
    p, p13 = P10K[fy], P13[fy]
    eps, rev, shares, src = {}, {}, {}, {}
    # each year from the latest filing that reports it: the Summary of each vintage public by then (ten years to the latest)
    for f in VINTAGE_FYS:
        if f > fy:
            continue
        h, v = SUM[f]
        for j, y in enumerate(h):
            if y > fy - 10:
                eps[str(y)] = v["Diluted net earnings per share of common stock"][j]
                rev[str(y)] = round(v["Total sales"][j] / 1000, 3)
                shares[str(y)] = v["— diluted"][j]
                src[str(y)] = TENK_ID[f]
    eps = dict(sorted(eps.items()))
    rev, shares, src = (dict(sorted(d.items())) for d in (rev, shares, src))
    assert list(eps) == [str(y) for y in range(fy - 9, fy + 1)], (fy, list(eps))
    h, v = SUM[fy]
    j0 = h.index(fy)
    # no year of the history meets the AAPL FY2002 test or its mirror: each year's purchased in-process R&D (the one item the
    # Summary lists) is far under its net earnings (asserted on the vintage's own columns)
    for j, y in enumerate(h[:10]):
        assert v["Purchased in-process research and development"][j] < 0.5 * v["Net earnings"][j], (fy, y)
    sales, cos = v["Total sales"][j0], v["Cost of products sold"][j0]
    pre, tax = v["Earnings before provision for taxes on income"][j0], v["Provision for taxes on income"][j0]
    us, intl = v["Sales to customers — U.S."], v["Sales to customers — International"]
    ocf = stmt3(fy, "Net cash flows from operating activities")[0]
    capex = stmt3(fy, "Additions to property, plant and equipment")[0]
    rep = stmt3(fy, "Repurchase of common stock", 3)[0] if fy == 2006 else None
    cfrows = [r for r in rows(p13, "Repurchase of common stock") if len(r[1]) == 3]
    assert cfrows, fy
    quote(p13, cfrows[0][0])
    rep = cfrows[0][1][0]
    cash = cells(quote(p13, next(l for l in text(p13).split("\n") if l.startswith("Cash and cash equivalents (Notes 1"))))[0]
    mkt = cells(quote(p13, next(l for l in text(p13).split("\n") if l.startswith("Marketable securities (Notes 1"))))[0]
    segs, wt = segments(fy)
    assert wt[0] == sales, (fy, "segment total equals the Summary's total sales")
    t = norm(text(p))
    why = []
    for pat in WHY[fy]:
        m = re.search(pat, t)
        assert m, (fy, pat)
        why.append(f"'{quote(p, m.group(0))}' (FY{fy} 10-K)")
    dm = re.search(DIV_10K[fy], norm(text(p13)))
    assert dm, fy
    quote(p13, dm.group(0))
    qdiv = float(re.search(r"\$([\d.]+) per share", dm.group(0)).group(1))
    groups = sorted(([n, round(s[0] / 1000, 3), pct(s[0], s[1])] for n, s in segs), key=lambda g: -g[1])
    out = {
        "published": SOURCES[TENK_ID[fy]]["published"],
        "sources": sorted({*src.values(), TENK_ID[fy]}, key=lambda s: int(s[2:])),
        "company": "Johnson & Johnson", "exchange": "NYSE", "fy_label": f"FY{fy % 100:02d}",
        "business_line": ("health care products: consumer, pharmaceutical, and medical devices and diagnostics (three business "
                          "segments)"),
        "fiscal_year_ends": {y: FY_ENDS[y] for y in eps if y in FY_ENDS},
        "eps_gaap": dict(eps), "eps_normalized": dict(eps), "eps_sources": dict(src),
        "revenue_usd_b": rev, "revenue_sources": dict(src), "revenue_label": "sales to customers",
        "diluted_shares_m": shares, "shares_sources": dict(src),
        "shares_note": "average shares outstanding, diluted, millions (each Summary of Operations and Statistical Data)",
        "pe_window_start": None,
        "normalization": ("diluted net earnings per share, GAAP, each year from the latest filing that reports it (the Summary "
                          "of Operations and Statistical Data, one basis from the 2001 two-for-one split on); the company's EPS "
                          "'excluding special items' removes purchased in-process research and development, which the Summary "
                          "lists in nearly every year (2003 $918M, 2005 $362M, 2006 $559M, 2007 $807M, 2008 $181M), besides "
                          "restructuring, intangible write-downs and tax and litigation items, so it is not a figure excluding "
                          "only one-offs and is shown only (the NKE FY2007, PFE, BMY, LLY and AMGN rule); no year has listed "
                          "one-off items larger than its net earnings, so the history and the P/E window run ten full years"
                          if fy >= 2008 else
                          "diluted net earnings per share, GAAP, each year from the latest filing that reports it (the Summary "
                          "of Operations and Statistical Data, one basis from the 2001 two-for-one split on); the company's EPS "
                          "'excluding special items' removes purchased in-process research and development, which the Summary "
                          "lists in nearly every year (2003 $918M, 2005 $362M, 2006 $559M" + (", 2007 $807M" if fy >= 2007 else "")
                          + "), besides restructuring, intangible write-downs and tax and litigation items, so it is not a "
                          "figure excluding only one-offs and is shown only (the NKE FY2007, PFE, BMY, LLY and AMGN rule); no "
                          "year has listed one-off items larger than its net earnings, so the history and the P/E window run "
                          "ten full years"),
        "margin_signal_name": "Pre-tax margin change",
        "prev_fy_pretax_margin": round(pre / sales * 100, 2),
        "prev_fy_pretax_margin_note": f"FY{fy % 100:02d} earnings before provision for taxes on income ${pre:,.0f}M / sales "
                                      f"${sales:,.0f}M (FY{fy} 10-K, Exhibit 13)",
        "prev_fy_gross_margin": round((sales - cos) / sales * 100, 2),
        "prev_fy_sales_growth": pct(sales, v["Total sales"][j0 + 1]),
        "prev_fy_us_pct": pct(us[j0], us[j0 + 1]), "prev_fy_intl_pct": pct(intl[j0], intl[j0 + 1]),
        "tax_rate": round(tax / pre, 4),
        "tax_note": f"FY{fy % 100:02d} provision for taxes on income ${tax:,.0f}M / pre-tax ${pre:,.0f}M (FY{fy} 10-K)",
        "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((ocf + capex) / 1000, 2),
        "fcf_note": f"net cash flows from operating activities ${ocf:,.0f}M less additions to property, plant and equipment "
                    f"${-capex:,.0f}M",
        "cash_b": round((cash + mkt) / 1000, 2),
        "cash_note": f"cash and cash equivalents ${cash:,.0f}M and current marketable securities ${mkt:,.0f}M at fiscal year end",
        "dividend_annual": round(qdiv * 4, 3),
        "dividend_note": f"${qdiv:.3f} a quarter: '{dm.group(0)}' (FY{fy} 10-K, Exhibit 13)",
        "cash_return_text": f"repurchase of common stock ${-rep:,.0f}M in FY{fy % 100:02d} (FY{fy} 10-K, statement of cash flows)",
        "groups": groups,
        "groups_basis": f"FY{fy % 100:02d} sales to customers by segment (FY{fy} 10-K, Exhibit 13, segment note)",
        "why": "; ".join(why),
    }
    return out


VINTAGES = [vintage(fy) for fy in VINTAGE_FYS]

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 5. Earnings releases: prints and guides
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
REL = [  # quarter, accession, source id, next print
    ("Q2 2007", "0000200406-07-000101", "JJ13", "Q3 2007 print (mid-October)"),
    ("Q3 2007", "0000200406-07-000126", "JJ14", "Q4 2007 print (late January)"),
    ("Q4 2007", "0000200406-08-000019", "JJ15", "Q1 2008 print (mid-April)"),
    ("Q1 2008", "0000200406-08-000072", "JJ17", "Q2 2008 print (mid-July)"),
    ("Q2 2008", "0000200406-08-000108", "JJ19", "Q3 2008 print (mid-October)"),
    ("Q3 2008", "0000200406-08-000141", "JJ20", "Q4 2008 print (late January)"),
    ("Q4 2008", "0000200406-09-000010", "JJ21", "Q1 2009 print (mid-April)"),
    ("Q1 2009", "0000200406-09-000063", "JJ23", "Q2 2009 print (mid-July)"),
    ("Q2 2009", "0000200406-09-000086", "JJ25", "Q3 2009 print (mid-October)"),
    ("Q3 2009", "0000200406-09-000116", "JJ26", "Q4 2009 print (late January)"),
]
PTXT, PTAB = {}, {}
for q, acc, sid, _ in REL:
    html = bool(glob.glob(os.path.join(D, "eightk", acc, "EX-99.15*.rows.txt")))
    PTXT[q] = source(sid, acc, "eightk", "EX-99.15*.rows.txt" if html else "EX-99.15*.txt",
                     f"Johnson & Johnson {q} earnings release (8-K, Exhibits 99.15 and 99.20)", "")
    PTAB[q] = path("eightk", acc, "EX-99.2*.rows.txt" if glob.glob(os.path.join(D, "eightk", acc, "EX-99.2*.rows.txt"))
                   else "EX-99.2*.txt")
    SOURCES[sid]["url"] = url_for(acc, os.path.basename(PTXT[q]).split("__", 1)[1].replace(".rows.txt", ".htm"))


def stmt(p, label, block, nth=0, need=True):
    """The nth occurrence of a statement row inside one statement block (0: the quarter; 1: the year to date), in either format:
    a block runs from one 'Sales to customers' row to the next, GAAP rows first, then any 'adjusted' rows."""
    if p.endswith(".rows.txt"):
        lines = text(p).split("\n")
        starts = [j for j, l in enumerate(lines) if l.split("|")[0].strip() == "Sales to customers"] + [len(lines)]
        blk = lines[starts[block]:starts[block + 1]]
        rs = [l for l in blk if "|" in l and l.split("|")[0].strip() == label]
        if len(rs) <= nth:
            assert not need, (p, label, block, nth)
            return None
        return cells(quote(p, rs[nth]))
    t = norm(text(p))
    starts = [m.start() for m in re.finditer(r"Sales to customers \$", t)] + [len(t)]
    seg = t[starts[block]:starts[block + 1]]
    ms = list(re.finditer(re.escape(label) + r"((?:\s+(?:" + NUMTOK + r"|-))+)", seg))
    if len(ms) <= nth:
        assert not need, (p, label, block, nth)
        return None
    m = ms[nth]
    quote(p, m.group(0))
    return [tok(x) for x in re.findall(NUMTOK + r"|(?<=\s)-(?=\s|$)", m.group(1)) if not FOOT.match(x.replace(" ", ""))]


GUIDE = re.compile(r"The Company (?:announced|raised|increased|confirmed)(?: its)?(?: previous)? earnings guidance for "
                   r"full[- ]year (20\d\d)(?:, which excludes the impact of in- ?process research and development charges, "
                   r"restructuring charges or other special items,)? (?:of|to)(?: between)? \$(\d\.\d\d) (?:-|to|and) "
                   r"\$(\d\.\d\d) per share(?:, which (?:excludes|does not include) the impact of (?:any )?[^.]*?(?:special items|"
                   r"special items such as restructuring charges))?\.")
GUIDE07 = re.compile(r"The Company (?:confirmed its previous|increased its) earnings guidance for full[- ]year (2007), which "
                     r"excludes the impact of in- ?process research and development charges,? (?:restructuring charges )?or other "
                     r"special items, (?:of|to) between \$(\d\.\d\d) and \$(\d\.\d\d) per share\.")
PRINTS, GUIDES = [], []
prev_cur = {}
for q, acc, sid, nxt in REL:
    pt, pb = PTXT[q], PTAB[q]
    pub, filed = dated(acc)
    t = norm(text(pt))
    q4 = q.startswith("Q4")
    # condensed consolidated statement of earnings: the quarter's (GAAP, then adjusted) rows come first
    sales = stmt(pb, "Sales to customers", 0)
    cos = stmt(pb, "Cost of products sold", 0)
    pre = stmt(pb, "Earnings before provision for taxes on income", 0)
    eps = stmt(pb, "Net earnings per share (Diluted)", 0)
    eps_adj = stmt(pb, "Net earnings per share (Diluted)", 0, 1, need=False)      # none in a quarter with no special item
    sh = stmt(pb, "Average shares outstanding (Diluted)", 0)
    assert len(sales) == 5 and len(cos) >= 4 and len(pre) >= 4, (q, sales, cos, pre)
    raw = {"rev_m": sales[0], "rev_prior_m": sales[2], "ps_m": sales[0], "ps_prior_m": sales[2], "cos_m": cos[0],
           "cos_prior_m": cos[2], "pretax_m": pre[0], "pretax_prior_m": pre[2], "diluted_shares_m": sh[0]}
    # supplementary sales data: the quarter's U.S., international and worldwide rows (the last U.S. and international rows before
    # the first Worldwide row: the segment table's totals); the worldwide row states the operational growth
    if pb.endswith(".rows.txt"):
        lines = text(pb).split("\n")
        w = next(j for j, l in enumerate(lines) if l.startswith("Worldwide |"))
        u = max(j for j in range(w) if lines[j].startswith("U.S. |"))
        i_ = max(j for j in range(w) if lines[j].startswith("International |"))
        usr, itr, wwr = (cells(quote(pb, lines[j])) for j in (u, i_, w))
    else:
        wwr = plain(pb, "Worldwide", 0)
        tt = norm(text(pb))
        wpos = tt.index(quote(pb, re.search(r"Worldwide " + NUMTOK, tt).group(0)))
        usm = [m for m in re.finditer(r"U\.S\.((?:\s+(?:" + NUMTOK + r"|-))+)", tt[:wpos])][-1]
        itm = [m for m in re.finditer(r"International((?:\s+(?:" + NUMTOK + r"|-))+)", tt[:wpos])][-1]
        usr = [tok(x) for x in re.findall(NUMTOK + r"|(?<=\s)-(?=\s|$)", quote(pb, usm.group(0))[4:])]
        itr = [tok(x) for x in re.findall(NUMTOK + r"|(?<=\s)-(?=\s|$)", quote(pb, itm.group(0))[13:])]
    assert usr[4] is None and wwr[0] == sales[0] and wwr[1] == sales[2], (q, usr, wwr, sales)
    assert abs(usr[0] + itr[0] - wwr[0]) < 1.5 and abs(usr[1] + itr[1] - wwr[1]) < 1.5, (q, "U.S. + international")
    ops = wwr[3]
    raw.update(us_m=usr[0], us_prior_m=usr[1], intl_m=itr[0], intl_prior_m=itr[1])
    oms = [m for m in re.finditer(r"Operational (growth was|results declined|growth declined) ([\d.]+)%", t)
           if float(m.group(2)) * (-1 if "declined" in m.group(1) else 1) == ops]
    om = oms[0] if oms else None
    if om:
        quote(pt, om.group(0))
        lc_note = f"'{om.group(0)}' (the supplementary sales data's worldwide operations column: {ops:+.1f}%)"
    else:
        lc_note = f"the supplementary sales data's worldwide operations column: {ops:+.1f}% (the release's text states it in other words)"
    gm, gm0 = (sales[0] - cos[0]) / sales[0] * 100, (sales[2] - cos[2]) / sales[2] * 100
    tm, tm0 = pre[0] / sales[0] * 100, pre[2] / sales[2] * 100
    mt = re.search(r"Johnson & Johnson will conduct a (?:meeting with financial analysts|conference call with investors)[^.]*?"
                   r"(?:at|on) (\d{1,2}:\d\d a\.m\. \(?Eastern (?:Standard|Daylight) Time\)?)", t)
    if mt:
        quote(pt, mt.group(0))
    pr = {"quarter": q, "fy": int(q[-4:]), "q": int(q[1]), "published": pub, "source": sid,
          "release": dt.date.fromisoformat(ALLROWS[acc][1][:10]).strftime("%b %d").replace(" 0", " "),
          "release_time": f"8-K accepted {filed}" + (f"; the release states its analyst meeting or call at '{mt.group(1)}'"
                                                     if mt else ""),
          "raw": raw,
          "sales_b": round(sales[0] / 1000, 3), "sales_pct": pct(sales[0], sales[2]),
          "us_pct": pct(usr[0], usr[1]), "intl_pct": pct(itr[0], itr[1]),
          "geo_note": (f"U.S. sales ${usr[0]:,.0f}M against ${usr[1]:,.0f}M ({usr[2]:+.1f}% as stated), international "
                       f"${itr[0]:,.0f}M against ${itr[1]:,.0f}M ({itr[2]:+.1f}% as stated: {itr[3]:+.1f}% operational, "
                       f"{itr[4]:+.1f}% currency; the release's supplementary sales data)"),
          "gross_margin": round(gm, 2), "gross_margin_bp": round((gm - gm0) * 100, 1),
          "pretax_margin": round(tm, 2), "pretax_margin_bp": round((tm - tm0) * 100, 1),
          "eps_q": eps[0], "eps_q_prior": eps[1], "diluted_shares_m": sh[0],
          "lc_pct": ops, "lc_note": lc_note,
          "cash_return_text": "the release reports no share repurchases",
          "next_print": nxt,
          "eps_note": (f"GAAP diluted EPS ${eps[0]:.2f} against ${eps[1]:.2f}; " +
                       (f"the company's EPS excluding special items ${eps_adj[0]:.2f} against ${eps_adj[1]:.2f} (shown only)"
                        if eps_adj else "the release lists no special item in either quarter"))}
    if prev_cur.get(int(q[1])) is not None:      # a year-ago column must equal the year-ago release's own
        y0 = prev_cur[int(q[1])]
        assert (y0["raw"]["rev_m"], y0["raw"]["cos_m"], y0["raw"]["pretax_m"], y0["eps_q"]) == \
               (sales[2], cos[2], pre[2], eps[1]), (q, "year-ago quarter as first published")
        assert (y0["raw"]["us_m"], y0["raw"]["intl_m"]) == (usr[1], itr[1]), (q, "year-ago split")
    prev_cur[int(q[1])] = pr
    if q4:          # the release's twelve-month columns extend the history until the 10-K
        ys, yc, yp = stmt(pb, "Sales to customers", 1), stmt(pb, "Cost of products sold", 1), \
            stmt(pb, "Earnings before provision for taxes on income", 1)
        ytax = stmt(pb, "Provision for taxes on income", 1)
        yeps, yadj = stmt(pb, "Net earnings per share (Diluted)", 1), stmt(pb, "Net earnings per share (Diluted)", 1, 1)
        ysh = stmt(pb, "Average shares outstanding (Diluted)", 1)
        uy, iy = usr[5:7], itr[5:7]
        assert len(usr) == 10 and len(itr) == 10 and len(wwr) == 10 and wwr[5] == ys[0], (q, usr, itr, wwr)
        y = pr["fy"]
        pr["fy_actual"] = {
            "fy": y, "fy_label": f"FY{y % 100:02d}", "eps_normalized": yeps[0], "revenue_usd_b": round(ys[0] / 1000, 3),
            "revenue_label": "sales to customers", "diluted_shares_m": ysh[0],
            "normalization_note": f"FY{y % 100:02d} ${yeps[0]:.2f} GAAP diluted EPS from the {q} release (the company's EPS "
                                  f"excluding special items, ${yadj[0]:.2f}, also removes purchased in-process research and "
                                  f"development, which recurs: shown only)",
            "pretax_margin": round(yp[0] / ys[0] * 100, 2),
            "pretax_margin_note": f"FY{y % 100:02d} earnings before provision for taxes on income ${yp[0]:,.0f}M / sales "
                                  f"${ys[0]:,.0f}M ({q} release)",
            "gross_margin": round((ys[0] - yc[0]) / ys[0] * 100, 2), "sales_growth": pct(ys[0], ys[2]),
            "us_pct": pct(uy[0], uy[1]), "intl_pct": pct(iy[0], iy[1]),
            "tax_rate": round(ytax[0] / yp[0], 4),
            "tax_note": f"FY{y % 100:02d} provision for taxes on income ${ytax[0]:,.0f}M / pre-tax ${yp[0]:,.0f}M"}
        # the 10-K that follows reports the same year
        h, v = SUM[y]
        assert (v["Total sales"][0], v["Earnings before provision for taxes on income"][0], v["— diluted"][0],
                v["Diluted net earnings per share of common stock"][0]) == (ys[0], yp[0], ysh[0], yeps[0]), (y, "Q4 vs 10-K")
    PRINTS.append(pr)
    # ── the fiscal-year EPS guide in this release: excluding in-process R&D and other special items (shown only) ──
    gm_ = GUIDE.search(t) or GUIDE07.search(t)
    assert gm_, (q, "guidance sentence")
    gfy = int(gm_.group(1))
    assert gfy == int(q[-4:]) + (1 if q4 else 0), (q, gfy)
    g = {"fy": gfy, "published": pub, "source": sid, "doc": f"{q} release",
         "eps_adj": [float(gm_.group(2)), float(gm_.group(3))], "adj_quote": quote(pt, gm_.group(0))}
    mentor = re.search(r"This guidance includes anticipated dilution of \$\.03 to \$\.05 from the acquisition of Mentor "
                       r"Corporation, which is expected to close in January 2009\.", t)
    if mentor:
        g["note"] = f"'{quote(pt, mentor.group(0))}'"
    GUIDES.append(g)

# the 8-K of 2009-11-03 (global restructuring): it confirms the FY2009 range, which excludes the restructuring charges
P27 = source("JJ27", "0000200406-09-000127", "eightk", "EX-99.1*.rows.txt",
             "Johnson & Johnson 8-K of 2009-11-03 (global restructuring initiatives; Exhibit 99.1)", "")
t27 = norm(text(P27))
m27 = re.search(r"The company also confirmed its earnings guidance for full-year 2009 of \$(4\.54) - \$(4\.59) per share, "
                r"which excludes the impact of special items such as restructuring charges\.", t27)
assert m27
pub27, _ = dated("0000200406-09-000127")
GUIDES.append({"fy": 2009, "published": pub27, "source": "JJ27", "doc": "8-K of 2009-11-03",
               "eps_adj": [float(m27.group(1)), float(m27.group(2))], "adj_quote": quote(P27, m27.group(0)),
               "note": "a reaffirmation of the Q3 2009 range (the ACN rule: it adds nothing)"})
SOURCES["JJ27"]["supports"] = "FY2009 guide reaffirmed: EPS $4.54-4.59 excluding special items such as restructuring charges"
SOURCES["JJ27"]["url"] = url_for("0000200406-09-000127", os.path.basename(P27).split("__", 1)[1].replace(".rows.txt", ".htm"))

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 6. Dividends: the quarterly rate first stated in each year's first-quarter 10-Q (the April declaration)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
DIV = [("JJ12", "0000200406-07-000076", "10-Q__tenq.txt", "Q1 2007", 0.415),
       ("JJ18", "0000200406-08-000084", "10-Q__firstquarter10q2008.rows.txt", "Q1 2008", 0.460),
       ("JJ24", "0000200406-09-000064", "10-Q__firstqtr10q2009.rows.txt", "Q1 2009", 0.490)]
DIVIDENDS = []
for sid, acc, pat, q, rate in DIV:
    p = source(sid, acc, "tenq", pat, f"Johnson & Johnson {q} 10-Q", "")
    m = re.search(r"On April \d\d, 20\d\d, the Board of Directors declared a regular cash dividend of \$(0\.\d{3}) per share",
                  norm(text(p)))
    assert m and float(m.group(1)) == rate, (q, m)
    quote(p, m.group(0))
    pub, _ = dated(acc)
    DIVIDENDS.append({"published": pub, "source": sid, "quarterly": rate,
                      "note": f"${rate:.3f} a quarter: '{m.group(0)}' ({q} 10-Q, the first filing that states the rate)"})
    SOURCES[sid]["supports"] = f"the quarterly dividend rate ${rate:.3f} (declared in April, first stated here)"

# each print's supports line
for pr in PRINTS:
    r = pr["raw"]
    SOURCES[pr["source"]]["supports"] = (
        f"{pr['quarter']}: condensed consolidated statement of earnings (sales to customers ${r['rev_m']:,.0f}M vs "
        f"${r['rev_prior_m']:,.0f}M, cost of products sold ${r['cos_m']:,.0f}M, earnings before provision for taxes on income "
        f"${r['pretax_m']:,.0f}M, GAAP diluted EPS ${pr['eps_q']:.2f}), supplementary sales data (U.S., international, "
        f"worldwide operational growth {pr['lc_pct']:+.1f}%)")
for g in GUIDES:
    s = SOURCES[g["source"]]
    if g["source"] != "JJ27":
        s["supports"] += (f"; FY{g['fy']} guide: EPS ${g['eps_adj'][0]:.2f}-{g['eps_adj'][1]:.2f} excluding in-process R&D and "
                          f"other special items")

FACTS = {
    "_doc": ("Point-in-time fact sheet for JNJ retrospectives (retro/build_jnj.py), generated by "
             "retro/generators/jnj/gen_jnj.py from the filings. Every value is tied to a source and becomes visible only on or "
             "after that source's 'published' date. A filing accepted after the 16:00 ET close is dated the next trading day "
             "('filed' keeps the acceptance time, US Eastern; EDGAR gives only the filing date before 2003). The builder uses "
             "the latest history vintage published by AS_OF, the prints published by AS_OF that report a fiscal year after that "
             "history (a Q4 print reports the year just ended and extends the history until the 10-K), the guides for the "
             "current fiscal year and the latest declared dividend. Johnson & Johnson's fiscal year ends on the Sunday nearest "
             "the end of December ('fiscal_calendar', each end from its own 10-K's cover). EPS is GAAP diluted EPS: the company's "
             "figures 'excluding special items' also remove purchased in-process research and development, which recurs, so "
             "they are shown and never used; every EPS guide of 2007-2009 is on that basis ('eps_adj', shown only), so the last "
             "full year's GAAP EPS stands. No release guides sales in numbers. A print's growth and margins are derived from the "
             "raw figures of its release ('raw', $ millions; the builder re-derives and checks them), each against the year-ago "
             "quarter as the same release shows it; U.S. and international sales and the worldwide operational growth are the "
             "release's supplementary sales data. Rule T's raw figures are in 'rule_t'. No later fact enters through this file: "
             "every source's published date bounds its use."),
    "ticker": "JNJ",
    "sources": dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:]))),
    "fiscal_calendar": {"rule": "the Sunday nearest the end of December", "quote": FY_RULE_Q, "source": "JJ11",
                        "fy_ends": dict(sorted(FY_ENDS.items())), "fy_end_sources": dict(sorted(FY_END_SRC.items()))},
    "history_vintages": VINTAGES,
    "prints": PRINTS,
    "guides": GUIDES,
    "dividends": DIVIDENDS,
    "events": [],
    "company_names": [],
    "splits": [],
    "distributions": [],
    "rule_t": RULE_T,
    "price_basis": ("Yahoo's JNJ series is adjusted for the 2-for-1 splits of 1992-06-10, 1996-06-12 and 2001-06-13 and books no "
                    "split after them; the close on every day from 2001-06-13 is the price as traded (the FY2006 10-K's year-end "
                    "closes 2002-2006 equal Yahoo's, asserted by the generator). The ten-year P/E window reaches back before the "
                    "2001 split, where Yahoo's close is on the post-split basis, as is every per-share fact in this file (each "
                    "comes from a filing after the split: the Summaries of Operations of the FY2006-FY2008 10-Ks); one basis, "
                    "the IBM 1999 reading."),
}

out = json.dumps(FACTS, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(D, "checklist.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        same = fh.read() == out
    print("JNJ.json reproduced byte for byte" if same else "JNJ.json DIFFERS from the generator's output")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
print(f"wrote {OUT}: {len(SOURCES)} sources, {len(VINTAGES)} vintages, {len(PRINTS)} prints, {len(GUIDES)} guides; "
      f"{sum(len(v) for v in CHECKLIST.values())} quoted strings -> {os.path.join(D, 'checklist.json')}")
