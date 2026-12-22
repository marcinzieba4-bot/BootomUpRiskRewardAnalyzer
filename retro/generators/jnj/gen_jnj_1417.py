#!/usr/bin/env python3
"""
Extend retro/facts/JNJ.json (Johnson & Johnson, NYSE: JNJ, CIK 200406) with 2014-2017: the facts public from 2014-01-01 to
2017-12-31, from Johnson & Johnson's own filings.

    python3 -I retro/generators/jnj/gen_jnj_1417.py FILINGS_DIR [--check]
    python3 -I retro/tools/verbatim.py FILINGS_DIR/checklist_jnj_1417.json

FILINGS_DIR is the edgar.py download directory (session scratchpad, never committed):
    python3 retro/tools/edgar.py index 200406 DIR
    python3 retro/tools/edgar.py fetch 200406 DIR --from 2014-01-01 --to 2017-12-31 --forms 8-K 10-Q 10-K 10-K/A 8-K/A
The base is the committed retro/facts/JNJ.json as gen_jnj.py and gen_jnj_1013.py wrote it (the 2008-2013 sheet): every earlier
source, vintage, print, guide, dividend, fiscal year end and the rule-T block are asserted unchanged, and this script only appends. As in gen_jnj.py, every raw
figure is read from its own labelled row (a release's condensed consolidated statement of earnings and supplementary sales data, a
10-K Exhibit 13's eleven-year Summary of Operations and Statistical Data, statements of earnings and cash flows, balance sheet and
segment note; from the FY2015 10-K these are in the 10-K itself, Item 6 and Item 8, as no Exhibit 13 is filed), every rate is
computed, every quoted sentence is asserted word for word in its own filing, and
DIR/checklist_jnj_1417.json is written for retro/tools/verbatim.py. Each source's date comes from EDGAR's acceptance time (UTC,
converted to ET): accepted at or after 16:00 ET, the next trading day; before 09:30 ET, that day, before the open; during the
session, that day. Only filings accepted on or before 2017-12-31 are read. --check compares the output with the committed fact
sheet (which then holds the 2014-2017 facts: the base is cut back to 2013 first).

Later ranges extend this file the same way (a gen_jnj_1821.py appending to it), keeping every source id given here (JJ52-JJ76).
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
OUT = os.path.join(ROOT, "retro", "facts", "JNJ.json")
ET = ZoneInfo("America/New_York")
CIK = "200406"
CUT = "2017-12-31"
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

with open(OUT, encoding="utf-8") as fh:
    BASE = json.load(fh)
if CHECK:      # the committed sheet holds the 2014-2017 facts: cut it back to the 2008-2013 base (everything published before 2014)
    BASE = {**BASE,
            "sources": {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= 51},
            **{k: [x for x in BASE[k] if x["published"] < "2014-01-01"]
               for k in ("history_vintages", "prints", "guides", "dividends")}}
    BASE.pop("_doc_2014_2017", None)
    cal = BASE["fiscal_calendar"]
    keep = [y for y in cal["fy_ends"] if int(cal["fy_end_sources"][y][2:]) <= 51]
    BASE["fiscal_calendar"] = {**cal, "fy_ends": {y: cal["fy_ends"][y] for y in keep},
                               "fy_end_sources": {y: cal["fy_end_sources"][y] for y in keep}}
BASE0 = copy.deepcopy(BASE)
assert all(x["published"] < "2014-01-01" for k in ("history_vintages", "prints", "guides", "dividends") for x in BASE[k])
assert list(BASE["sources"]) == [f"JJ{i}" for i in range(1, 52)], "the 2008-2013 base holds JJ1-JJ51"
assert max(BASE["fiscal_calendar"]["fy_ends"]) == "2012"
assert "_doc_2010_2013" in BASE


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


_T = {}


def text(p):
    if p not in _T:
        with open(p, encoding="utf-8", errors="replace") as fh:
            _T[p] = fh.read()
    return _T[p]


norm = lambda s: re.sub(r"\s+", " ", s)


def quote(p, s):
    """Assert s (whitespace collapsed) is in file p; record it for verbatim.py."""
    assert norm(s) in norm(text(p)), (p, s[:120])
    CHECKLIST.setdefault(p, []).append(s)
    return s


def tok(c):
    """One cell as a number (None for a dash); '$', '%' and thousands commas dropped, parentheses negative."""
    c = c.strip().replace("$", "").replace("%", "").replace(",", "").replace(" ", "")
    if c in ("-", "—", "–", ""):
        return None
    neg = c.startswith("(") and c.endswith(")")
    v = float(c.strip("()"))
    return -v if neg else v


FOOT = re.compile(r"^\(\d\)$")          # a footnote marker such as (1): not a figure


def cells(line):
    """A converted row's cells after the label, as numbers in place (None for a dash), footnote markers and text dropped."""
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
    return [(l, cells(l)) for l in text(p).split("\n") if "|" in l and l.split("|")[0].strip() == label]


def row(p, label, nth=0):
    rs = rows(p, label)
    assert len(rs) > nth, (p, label, nth)
    quote(p, rs[nth][0])
    return rs[nth][1]


def url_for(acc, docfile):
    return f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{docfile}"


SOURCES = {}


def source(sid, acc, sub, pat, title, supports=""):
    p = path(sub, acc, pat)
    doc = os.path.basename(p).split("__", 1)[1].replace(".rows.txt", ".htm")
    pub, filed = dated(acc)
    SOURCES[sid] = {"published": pub, "filed": filed, "title": title, "url": url_for(acc, doc), "supports": supports}
    return p


pct = lambda a, b: round((a / b - 1) * 100, 1)
MONTH = {m: i + 1 for i, m in enumerate(["january", "february", "march", "april", "may", "june", "july", "august", "september",
                                           "october", "november", "december"])}

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 0. The sources of 2014-2017, numbered in order of publication (JJ52-JJ76)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
TENK = {   # fiscal year -> (source id, accession, main document, the document with the financial section: Exhibit 13 to FY2014,
           # the 10-K itself from FY2015, which files no Exhibit 13)
    2013: ("JJ53", "0000200406-14-000033", "10-K__a2013122910-k.rows.txt", "EX-13__ex13-form10xk20131229.rows.txt"),
    2014: ("JJ59", "0000200406-15-000004", "10-K__a2014122810-k.rows.txt", "EX-13__ex13-form10xk20141228.rows.txt"),
    2015: ("JJ66", "0000200406-16-000071", "10-K__form10-k20160103.rows.txt", "10-K__form10-k20160103.rows.txt"),
    2016: ("JJ72", "0000200406-17-000006", "10-K__form10-k20170101.rows.txt", "10-K__form10-k20170101.rows.txt")}
REL = [  # quarter, accession, source id, next print
    ("Q4 2013", "0000200406-14-000010", "JJ52", "Q1 2014 print (mid-April)"),
    ("Q1 2014", "0000200406-14-000042", "JJ54", "Q2 2014 print (mid-July)"),
    ("Q2 2014", "0000200406-14-000084", "JJ56", "Q3 2014 print (mid-October)"),
    ("Q3 2014", "0000200406-14-000095", "JJ57", "Q4 2014 print (late January)"),
    ("Q4 2014", "0000200406-15-000002", "JJ58", "Q1 2015 print (mid-April)"),
    ("Q1 2015", "0000200406-15-000014", "JJ60", "Q2 2015 print (mid-July)"),
    ("Q2 2015", "0000200406-15-000042", "JJ62", "Q3 2015 print (mid-October)"),
    ("Q3 2015", "0000200406-15-000057", "JJ63", "Q4 2015 print (late January)"),
    ("Q4 2015", "0000200406-16-000067", "JJ65", "Q1 2016 print (mid-April)"),
    ("Q1 2016", "0000200406-16-000074", "JJ67", "Q2 2016 print (mid-July)"),
    ("Q2 2016", "0000200406-16-000103", "JJ69", "Q3 2016 print (mid-October)"),
    ("Q3 2016", "0000200406-16-000110", "JJ70", "Q4 2016 print (late January)"),
    ("Q4 2016", "0000200406-17-000002", "JJ71", "Q1 2017 print (mid-April)"),
    ("Q1 2017", "0000200406-17-000020", "JJ73", "Q2 2017 print (mid-July)"),
    ("Q2 2017", "0000200406-17-000040", "JJ75", "Q3 2017 print (mid-October)"),
    ("Q3 2017", "0000200406-17-000050", "JJ76", "Q4 2017 print (late January)"),
]
DIV = [  # the April dividend increases, each first stated in an 8-K's Exhibit 99.1 (the Q1 10-Q states it later)
    ("JJ55", "0000200406-14-000044", 0.66, 0.70), ("JJ61", "0000200406-15-000017", 0.70, 0.75),
    ("JJ68", "0000200406-16-000079", 0.75, 0.80), ("JJ74", "0000200406-17-000022", 0.80, 0.84)]
# the 8-K of 2016-01-19 (Item 2.05, the Medical Devices restructuring), accepted before the open: the first filing that states the
# FY2015 sales range the company gave on October 13, 2015 (the Q3 2015 release states the EPS range only)
GUIDE_8K = ("JJ64", "0000200406-16-000062")

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 1. The fiscal calendar: each 10-K's cover states its own year's end (FY2015 is a 53-week year, ending 2016-01-03)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
P10K, P13, FY_ENDS, FY_END_SRC = {}, {}, {}, {}
for fy, (sid, acc, main, ex13) in TENK.items():
    ex = main != ex13
    P10K[fy] = source(sid, acc, "tenk", main, f"Johnson & Johnson FY{fy} 10-K " +
                      ("(with Exhibit 13, the Annual Report's financial section)" if ex else
                       "(Item 6, Selected Financial Data, and Item 8, the financial statements; no Exhibit 13 is filed)"),
                      "cover (fiscal year end), Item 1 (General, Patents); " + ("Exhibit 13" if ex else "Items 6 and 8") +
                      ": Summary of Operations and Statistical Data, statements of earnings and cash flows, balance sheet, "
                      "segment note, dividend declaration")
    P13[fy] = path("tenk", acc, ex13)
    t = norm(text(P10K[fy]))
    m = re.search(r"(?i)for the fiscal year ended ([A-Za-z]+) (\d{1,2}), ?(\d{4})", t)
    assert m, (fy, "cover")
    quote(P10K[fy], m.group(0))
    end = dt.date(int(m.group(3)), MONTH[m.group(1).lower()], int(m.group(2)))
    assert abs((end - dt.date(fy, 12, 31)).days) <= 6 and end.weekday() == 6, (fy, end, "the Sunday nearest December 31")
    FY_ENDS[str(fy)], FY_END_SRC[str(fy)] = end.isoformat(), sid
assert FY_ENDS["2015"] == "2016-01-03"    # a 53-week year

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 2. The eleven-year Summary of Operations and Statistical Data (Exhibit 13) of each vintage 10-K
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
LABELS = {  # the fact sheet's key -> the Summary's row labels (each 10-K words some rows its own way)
    "us": ("Sales to customers — U.S.", "Sales to customer — U.S.", "Sales to customer— U.S."),
    "intl": ("Sales to customers — International", "Sales to customer — International", "Sales to customer— International"),
    "total": ("Total sales",), "cos": ("Cost of products sold",),
    "iprd": ("Purchased in-process research and development", "In-process research and development"),
    "restr": ("Restructuring",),
    "pretax": ("Earnings before provision for taxes on income",), "tax": ("Provision for taxes on income",),
    "net": ("Net earnings attributable to Johnson & Johnson", "Net earnings"),
    "eps": ("Diluted net earnings per share of common stock", "Diluted net earnings per share of common stock (1)"),
    "close": ("Market price per share (year-end close)",),
    "diluted": ("— diluted",)}


def summary(fy):
    """{key: [values newest first]} and the header years."""
    p = P13[fy]
    lines = text(p).split("\n")
    i = next(j for j, l in enumerate(lines)
             if re.fullmatch(rf"(?i)summary of operations and statistical data {fy - 10} ?[-—] ?{fy}", l.strip()))
    want = [str(y) for y in range(fy, fy - 11, -1)]
    yrs = lambda l: [c.strip() for c in l.split("|") if re.fullmatch(r"\d{4}", c.strip())]
    k = next(j for j in range(i, i + 5) if yrs(lines[j]) == want)
    hdr = [int(x) for x in want]
    blk = lines[k:k + 60]
    out = {}
    for key, alias in LABELS.items():
        r = [l for a in alias for l in blk if l.split("|")[0].strip() == a]     # the first alias that is present wins
        if key == "diluted":
            r = r or [l for l in blk if l.split("|")[0].strip().endswith("— diluted")]
        assert r, (fy, key)
        v = cells(quote(p, r[0]))
        v = [0.0 if x is None else x for x in v]            # '—' in the in-process R&D or restructuring row: none that year
        assert len(v) == 11, (fy, key, v)
        out[key] = v
    for j in range(11):     # identities: U.S. + international = total sales; pre-tax less tax = net earnings (with the
                            # noncontrolling interest's loss added back in 2012)
        assert abs(out["us"][j] + out["intl"][j] - out["total"][j]) < 1.5, (fy, hdr[j])
        nci = 339.0 if hdr[j] == 2012 else 0.0
        assert abs(out["pretax"][j] - out["tax"][j] + nci - out["net"][j]) < 1.5, (fy, hdr[j])
    return hdr, out


SUM = {fy: summary(fy) for fy in TENK}
# the base's last Summary (FY2012, through the base vintage) and each later one agree on every year they share
B = BASE["history_vintages"][-1]
for fy, (h, v) in SUM.items():
    for j, y in enumerate(h):
        if str(y) in B["eps_normalized"]:
            assert (v["eps"][j], round(v["total"][j] / 1000, 3), v["diluted"][j]) == \
                   (B["eps_normalized"][str(y)], B["revenue_usd_b"][str(y)], B["diluted_shares_m"][str(y)]), (fy, y)
for a in TENK:
    for b in TENK:
        if a < b:
            ha, va = SUM[a]
            hb, vb = SUM[b]
            for key in ("total", "us", "eps", "diluted", "pretax"):
                for y in set(ha) & set(hb):
                    assert va[key][ha.index(y)] == vb[key][hb.index(y)], (key, y, a, b)
# Yahoo's close is the price as traded: each Summary's year-end close equals Yahoo's (no split after 2001)
for fy, (h, v) in SUM.items():
    last = max(d for d in CLOSE if d <= FY_ENDS[str(fy)])
    assert abs(CLOSE[last] - v["close"][0]) < 0.01, (fy, last, CLOSE[last])

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 3. History vintages: the FY2013-FY2016 10-Ks (the ten fiscal years to the latest one, each from the latest filing)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════


def stmt3(fy, lab):
    """A row of the statement of cash flows (three years): the first row with that label at or after the statement's own
    'Net cash flows from operating activities' row (the statement of equity above it has a 'Repurchase of common stock' row too)."""
    lines = text(P13[fy]).split("\n")
    i0 = next(j for j, l in enumerate(lines) if l.split("|")[0].strip() == "Net cash flows from operating activities"
              and len(cells(l)) >= 3)
    r = next(l for l in lines[i0:] if l.split("|")[0].strip() == lab and len(cells(l)) >= 3)
    quote(P13[fy], r)
    return cells(r)[:3]


def segments(fy):
    """The segment note's sales to customers (three years): [(segment, [y, y-1, y-2])] and the worldwide total."""
    p = P13[fy]
    lines = text(p).split("\n")
    i = next(j for j, l in enumerate(lines) if l.startswith("Worldwide total |"))
    blk = lines[i - 16:i + 1]
    out = []
    # the third segment is 'Medical Devices and Diagnostics' to the FY2013 10-K and 'Medical Devices' from the FY2014 10-K
    # ("Medical Devices (previously referred to as Medical Devices and Diagnostics)", its Item 1)
    for name in ("Consumer", "Pharmaceutical", "Medical Devices and Diagnostics" if fy <= 2013 else "Medical Devices"):
        k = next(j for j, l in enumerate(blk) if l.startswith(f"{name} —") or l.startswith(f"{name} -")
                 or l.strip() == name or l.startswith(f"{name} |"))
        k2 = next(j for j in range(k, len(blk)) if blk[j].startswith("Total |"))
        out.append((name, cells(quote(p, blk[k2]))))
    wt = cells(quote(p, blk[-1]))
    for j in range(3):
        assert abs(sum(v[j] for _, v in out) - wt[j]) < 1.5, (fy, "segments add to the worldwide total")
    return out, wt


WHY = {
    2013: [r"The Company’s primary focus has been on products related to human health and well-being\.",
           r"This Committee oversees and coordinates the activities of the Consumer, Pharmaceutical and Medical Devices and "
           r"Diagnostics business segments\.",
           r"Sales of the Company’s largest product, REMICADE® \(infliximab\), accounted for approximately 9\.4% of the "
           r"Company's total revenues for fiscal 2013\.",
           r"In the United States, the patent expires in September 2018\.",
           r"Loss of exclusivity for REMICADE® in the above-mentioned markets may result in a reduction in sales\."],
    2014: [r"The Company’s primary focus is products related to human health and well-being\.",
           r"This Committee oversees and coordinates the activities of the Consumer, Pharmaceutical and Medical Devices "
           r"\(previously referred to as Medical Devices and Diagnostics\) business segments\.",
           r"Sales of the Company’s largest product, REMICADE® \(infliximab\), accounted for approximately 9\.2% of the "
           r"Company's total revenues for fiscal 2014\.",
           r"In the United States, the latest patent expires in September 2018\.",
           r"Loss of exclusivity will likely result in a reduction in sales as biosimilar versions of REMICADE® are introduced "
           r"to the market\."],
    2015: [r"The Company’s primary focus is products related to human health and well-being\.",
           r"This Committee oversees and coordinates the activities of the Company's three business segments: Consumer, "
           r"Pharmaceutical and Medical Devices\.",
           r"Sales of the Company’s largest product, REMICADE® \(infliximab\), accounted for approximately 9\.4% of the "
           r"Company's total revenues for fiscal 2015\.",
           r"Biosimilar versions of REMICADE® have been introduced in certain markets outside the United States, resulting in a "
           r"reduction in sales of REMICADE® in those markets\."],
    2016: [r"The Company’s primary focus is products related to human health and well-being\.",
           r"This Committee oversees and coordinates the activities of the Company's three business segments: Consumer, "
           r"Pharmaceutical and Medical Devices\.",
           r"Sales of the Company’s largest product, REMICADE® \(infliximab\), accounted for approximately 9\.7% of the "
           r"Company's total revenues for fiscal 2016\.",
           r"In 2016, a third party received approval from the Food and Drug Administration for sale of its infliximab "
           r"biosimilar in the United States and introduced its biosimilar to the U\.S\. market in late 2016\."]}
DIV_10K = {2013: r"On January 2, 2014, the Board of Directors declared a regular quarterly cash dividend of \$0\.66 per share",
           2014: r"On January 5, 2015, the Board of Directors declared a regular quarterly cash dividend of \$0\.70 per share",
           2015: r"On January 4, 2016, the Board of Directors declared a regular quarterly cash dividend of \$0\.75 per share",
           2016: r"On January 3, 2017, the Board of Directors declared a regular quarterly cash dividend of \$0\.80 per share"}
# the items each Q4 release lists, after tax (the AAPL FY2002 test and its mirror: each under half of the year's GAAP net
# earnings; from 2014 the releases add the after-tax intangible amortization expense to the items their adjusted figures remove,
# a recurring cost, which the test leaves in, as it is not a one-off); each sentence is quoted from its own release
SPECIAL = {2013: (2000.0, r"Full-year net earnings reflect after-tax special items of \$2\.0 billion in 2013 and \$3\.5 billion "
                          r"in 2012 as detailed in the accompanying reconciliation of non-GAAP financial measures\."),
           2014: (800.0, r"Full-year net earnings included a net charge for after-tax special items of \$0\.8 billion in 2014 and "
                         r"\$2\.0 billion in 2013 as detailed in the accompanying reconciliation of non-GAAP financial measures\."),
           2015: (900.0, r"Full-year net earnings included after-tax intangible amortization expense of approximately \$1\.1 "
                         r"billion and a net charge for after-tax special items of approximately \$0\.9 billion\."),
           2016: (1300.0, r"Full-year net earnings included after-tax intangible amortization expense of approximately \$0\.9 "
                          r"billion and a charge for after-tax special items of approximately \$1\.3 billion\.")}
SUM_YEARS = sorted(TENK)
NORM_ATTR = {2013: " (attributable to Johnson & Johnson)", 2014: "", 2015: "", 2016: ""}
# what each vintage's latest Q4 release lists among the items its adjusted figure removes (each vintage names only what was public
# on its own date)
NORM_ITEMS = {
    2013: ("in-process research and development charges and the net impact of litigation and product liability (in every "
           "year from 2008), besides the DePuy ASR™ Hip program, the Synthes integration and transaction costs and other items"),
    2014: ("in-process research and development charges and the litigation accruals (in every year from 2008), and from 2015 "
           "the after-tax intangible amortization expense ('Beginning in 2015, adjusted earnings excludes after-tax intangible "
           "amortization expense in addition to special items.', the Q4 2014 release), besides the Synthes integration costs "
           "and other items"),
    2015: ("the after-tax intangible amortization expense (every year), in-process research and development charges and the "
           "litigation items (in every year from 2008), besides restructuring and other items"),
    2016: ("the after-tax intangible amortization expense (every year), in-process research and development charges and the "
           "litigation items (in every year from 2008), besides restructuring and other items")}


def theme_reads(fy):
    """Each live theme of 2012-2017 read on the vintage 10-K's own words (with its Exhibit 13 to FY2014): CLOUD, ECOMMERCE,
    STREAMING and ENERGY_TRANSITION, each out of scope for a health care products company, the absent words asserted."""
    docs = [P10K[fy]] + ([P13[fy]] if P13[fy] != P10K[fy] else [])
    low = " ".join(norm(text(d)).lower() for d in docs)
    what = f"the FY{fy} 10-K" + (" and its Exhibit 13" if len(docs) > 1 else "")
    for w in ("cloud", "e-commerce", "ecommerce", "online", "streaming", "greenhouse", "climate change", "fossil", "oil and gas"):
        assert w not in low, (fy, w)
    climate = [m.group(0) for m in re.finditer(r"climate", low)]
    if fy == 2016:      # the 10-K's own cautionary list (no Exhibit 99 from FY2016): a physical risk to supply and demand
        cq = quote(P10K[fy], "Changes to global climate, extreme weather and natural disasters that could affect demand for the "
                             "Company's products and services")
        assert len(climate) == 2, (fy, climate)
        cl = (f"; its words on climate are a physical risk of the business, '{cq}' (the cautionary statement), and 'the "
              "investment and commercial climate' of its international operations")
    else:
        assert len(climate) == 1 and "investment and commercial climate" in low, (fy, climate)
        cl = "; its one 'climate' is 'the investment and commercial climate' of its international operations"
    return {
        "CLOUD": {"in_scope": False, "acknowledged": False,
                  "reading": ("out of scope: its scope (on-premise hardware, storage, legacy databases and data-center "
                              f"outsourcing) names no health care products business, and {what} do not contain the word "
                              "'cloud'")},
        "ECOMMERCE": {"in_scope": False, "acknowledged": False,
                      "reading": ("out of scope: its scope (physical retail, malls, grocery, distribution) names the retailers "
                                  "and distributors a maker of health care products sells through, not the maker (the PG "
                                  f"channel reading), and {what} do not contain the words 'e-commerce' or 'online'")},
        "STREAMING": {"in_scope": False, "acknowledged": False,
                      "reading": ("out of scope: its scope (linear TV networks and pay-TV bundles) names no health care "
                                  f"products business, and {what} do not contain the word 'streaming'")},
        "ENERGY_TRANSITION": {"in_scope": False, "acknowledged": False,
                              "reading": ("out of scope: its scope (oil, gas and coal reserves and refining) names no health "
                                          f"care products business, which holds no reserves or refinery; {what} do not "
                                          "contain 'greenhouse', 'climate change', 'fossil' or 'oil and gas'" + cl)}}


def vintage(fy):
    p, p13 = P10K[fy], P13[fy]
    sid = TENK[fy][0]
    base = BASE["history_vintages"][-1]
    eps, rev, shares, src = {}, {}, {}, {}
    for y in range(fy - 9, fy + 1):          # each year from the latest Summary public by then (ten years to the latest)
        f = max(f for f in [2012] + SUM_YEARS if f <= fy and (f == 2012 or y in SUM[f][0]))
        if f == 2012:
            eps[str(y)], rev[str(y)] = base["eps_normalized"][str(y)], base["revenue_usd_b"][str(y)]
            shares[str(y)], src[str(y)] = base["diluted_shares_m"][str(y)], base["eps_sources"][str(y)]
        else:
            h, v = SUM[f]
            j = h.index(y)
            eps[str(y)], rev[str(y)] = v["eps"][j], round(v["total"][j] / 1000, 3)
            shares[str(y)], src[str(y)] = v["diluted"][j], TENK[f][0]
    h, v = SUM[fy]
    j0 = h.index(fy)
    # no year of the history meets the AAPL FY2002 test or its mirror: each year's in-process R&D and restructuring (the items the
    # Summary lists) are far under its net earnings (asserted on the vintage's own columns)
    for j, y in enumerate(h[:10]):
        assert v["iprd"][j] + v["restr"][j] < 0.5 * v["net"][j], (fy, y)
    sales, cos = v["total"][j0], v["cos"][j0]
    pre, tax = v["pretax"][j0], v["tax"][j0]
    us, intl = v["us"], v["intl"]
    ocf = stmt3(fy, "Net cash flows from operating activities")[0]
    capex = stmt3(fy, "Additions to property, plant and equipment")[0]
    rep = stmt3(fy, "Repurchase of common stock")[0]
    lines13 = text(p13).split("\n")
    cash = cells(quote(p13, next(l for l in lines13 if re.match(r"Cash and cash equivalents \(Notes? 1", l))))[0]
    mkt = cells(quote(p13, next(l for l in lines13 if re.match(r"Marketable securities \(Notes? 1", l))))[0]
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
    ends = {**{y: e for y, e in BASE["fiscal_calendar"]["fy_ends"].items()}, **FY_ENDS}
    out = {
        "published": SOURCES[sid]["published"],
        "sources": sorted(set(src.values()) | {sid}, key=lambda s: int(s[2:])),
        "company": "Johnson & Johnson", "exchange": "NYSE", "fy_label": f"FY{fy % 100:02d}",
        "business_line": ("health care products: consumer, pharmaceutical, and medical devices and diagnostics (three business "
                          "segments)"),
        "fiscal_year_ends": {y: ends[y] for y in eps if y in ends},
        "eps_gaap": dict(eps), "eps_normalized": dict(eps), "eps_sources": dict(src),
        "revenue_usd_b": rev, "revenue_sources": dict(src), "revenue_label": "sales to customers",
        "diluted_shares_m": shares, "shares_sources": dict(src),
        "shares_note": "average shares outstanding, diluted, millions (each Summary of Operations and Statistical Data)",
        "pe_window_start": None,
        "normalization": (f"diluted net earnings per share, GAAP{NORM_ATTR[fy]}, each year from the latest filing that reports "
                          "it (the Summary of Operations and Statistical Data); the company's EPS 'excluding special items' "
                          f"removes {NORM_ITEMS[fy]}, so it is not a figure excluding only one-offs and is shown only (the 2008 "
                          "reading: the NKE FY2007, PFE, BMY, LLY and AMGN rule); no year's listed special items reach half its "
                          "net earnings, so the history and the P/E window run ten full years"),
        "margin_signal_name": "Pre-tax margin change",
        "prev_fy_pretax_margin": round(pre / sales * 100, 2),
        "prev_fy_pretax_margin_note": f"FY{fy % 100:02d} earnings before provision for taxes on income ${pre:,.0f}M / sales "
                                      f"${sales:,.0f}M (FY{fy} 10-K, Exhibit 13)",
        "prev_fy_gross_margin": round((sales - cos) / sales * 100, 2),
        "prev_fy_sales_growth": pct(sales, v["total"][j0 + 1]),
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
    out["theme_reads"] = theme_reads(fy)
    if fy == 2015:
        out["why"] += ("; fiscal 2015 was a 53-week year ('for the fiscal year ended January 3, 2016', the cover), as "
                       "published")
    return out


VINTAGES = [vintage(fy) for fy in TENK]

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 4. Earnings releases: prints and guides
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
PTXT, PTAB = {}, {}
for q, acc, sid, _ in REL:
    PTXT[q] = source(sid, acc, "eightk", "EX-99.15*.rows.txt",
                     f"Johnson & Johnson {q} earnings release (8-K, Exhibits 99.15 and 99.20)")
    PTAB[q] = path("eightk", acc, "EX-99.2*.rows.txt")

EPS_LABELS = ("Net earnings per share (Diluted)", "Net earnings per share attributable to Johnson & Johnson (Diluted)")


def stmt(p, labels, block, nth=0, need=True):
    """The nth occurrence of a statement row inside one statement block (0: the quarter; 1: the year to date): a block runs from
    one 'Sales to customers' row to the next, GAAP rows first, then the 'adjusted' rows."""
    labels = (labels,) if isinstance(labels, str) else labels
    lines = text(p).split("\n")
    starts = [j for j, l in enumerate(lines) if l.split("|")[0].strip() == "Sales to customers"] + [len(lines)]
    blk = lines[starts[block]:starts[block + 1]]
    rs = [l for l in blk if "|" in l and l.split("|")[0].strip() in labels]
    if len(rs) <= nth:
        assert not need, (p, labels, block, nth)
        return None
    return cells(quote(p, rs[nth]))


GUIDE = re.compile(r"[Tt]he [Cc]ompany (announced|updated|raised|increased|maintained|is updating|adjusted|confirmed)(?: its)? "
                   r"(adjusted )?earnings guidance for full-year (20\d\d) (?:of|to) \$(\d\.\d\d) (?:-|to) \$(\d\.\d\d) per share"
                   r"(?: reflecting expected operational growth in the range of [\d.]+% to [\d.]+%|[^.]*)\.")
SPECIAL_Q = re.compile(r"(?:The Company['’]s guidance|Earnings guidance|Adjusted earnings guidance) excludes the impact of "
                       r"(?:after-tax intangible amortization expense and )?special items\.|Beginning in 2015, adjusted earnings "
                       r"excludes after-tax intangible amortization expense in addition to special items\.")
# the fiscal-year sales guides (from the Q4 2015 release): a dollar range of sales to customers, with the operational growth it
# reflects where the release states it
SALES_G = re.compile(r"[Tt]he [Cc]ompany (?:announced its (20\d\d) full-year guidance for sales of|(?:increased|maintained) its "
                     r"sales guidance for the full-year (20\d\d) (?:to|of)(?: a range of)?) \$(\d\d\.\d) billion to "
                     r"\$(\d\d\.\d)(?: billion)?( reflecting expected operational growth in the range of ([\d.]+)% to "
                     r"([\d.]+)%| reflecting current foreign currency exchange rates)?\.")
OPS = re.compile(r"Operational (growth was|results declined|results increased|sales declined|sales increased) ([\d.]+)%")
PRINTS, GUIDES = [], []
prev_cur = {p["q"]: p for p in BASE["prints"] if p["fy"] == 2013}     # the 2013 prints: the year-ago quarters of 2014
prev_cur[4] = next(p for p in BASE["prints"] if p["quarter"] == "Q4 2012")
for q, acc, sid, nxt in REL:
    pt, pb = PTXT[q], PTAB[q]
    pub, filed = dated(acc)
    t = norm(text(pt))
    q4 = q.startswith("Q4")
    sales = stmt(pb, "Sales to customers", 0)
    cos = stmt(pb, "Cost of products sold", 0)
    pre = stmt(pb, "Earnings before provision for taxes on income", 0)
    eps = stmt(pb, EPS_LABELS, 0)
    eps_adj = stmt(pb, EPS_LABELS, 0, 1, need=False)
    sh = stmt(pb, "Average shares outstanding (Diluted)", 0)
    assert len(sales) == 5 and len(cos) >= 4 and len(pre) >= 4, (q, sales, cos, pre)
    raw = {"rev_m": sales[0], "rev_prior_m": sales[2], "ps_m": sales[0], "ps_prior_m": sales[2], "cos_m": cos[0],
           "cos_prior_m": cos[2], "pretax_m": pre[0], "pretax_prior_m": pre[2], "diluted_shares_m": sh[0]}
    # supplementary sales data: the quarter's U.S., international and worldwide rows (the last U.S. and international rows before
    # the first Worldwide row: the segment table's totals); a Q4 release's second Worldwide row is the year
    lines = text(pb).split("\n")
    ws = [j for j, l in enumerate(lines) if l.startswith("Worldwide |")]
    w = ws[0]
    u = max(j for j in range(w) if lines[j].startswith("U.S. |"))
    i_ = max(j for j in range(w) if lines[j].startswith("International |"))
    usr, itr, wwr = (cells(quote(pb, lines[j])) for j in (u, i_, w))
    assert len(usr) == 5 and usr[4] is None and wwr[0] == sales[0] and wwr[1] == sales[2], (q, usr, wwr, sales)
    assert abs(usr[0] + itr[0] - wwr[0]) < 1.5 and abs(usr[1] + itr[1] - wwr[1]) < 1.5, (q, "U.S. + international")
    ops = wwr[3]
    raw.update(us_m=usr[0], us_prior_m=usr[1], intl_m=itr[0], intl_prior_m=itr[1])
    oms = [m for m in OPS.finditer(t) if float(m.group(2)) * (-1 if "declined" in m.group(1) else 1) == ops]
    if oms:
        quote(pt, oms[0].group(0))
        lc_note = f"'{oms[0].group(0)}' (the supplementary sales data's worldwide operations column: {ops:+.1f}%)"
    else:
        lc_note = (f"the supplementary sales data's worldwide operations column: {ops:+.1f}% (the release's text states it in "
                   "other words)")
    gm, gm0 = (sales[0] - cos[0]) / sales[0] * 100, (sales[2] - cos[2]) / sales[2] * 100
    tm, tm0 = pre[0] / sales[0] * 100, pre[2] / sales[2] * 100
    mt = re.search(r"Johnson & Johnson will conduct a (?:meeting with (?:financial analysts|members of the investment community)|"
                   r"conference call with (?:investors|financial analysts))[^.]*?(?:at|on) (\d{1,2}:\d\d a\.m\.,? \(?Eastern "
                   r"(?:Standard |Daylight )?Time\)?)", t)
    if mt:
        quote(pt, mt.group(0))
    pr = {"quarter": q, "fy": int(q[-4:]), "q": int(q[1]), "published": pub, "source": sid,
          "release": dt.datetime.fromisoformat(ALLROWS[acc][1].replace("Z", "+00:00")).astimezone(ET).strftime("%b %d")
          .replace(" 0", " "),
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
    if q == "Q3 2014":
        pr["note"] = (f"'{quote(pt, 'During the quarter the Company completed the divestiture of the Ortho-Clinical Diagnostics business.')}' "
                      "(the release; the business is out of the figures from its sale, as published)")
    if q == "Q4 2016":
        pr["note"] = ("against fiscal 2015's fourth quarter, which had 14 weeks (fiscal 2015 ended January 3, 2016, the FY2015 "
                      "10-K's cover), as published")
    if q == "Q2 2017":
        pr["note"] = (f"'{quote(pt, 'The Actelion acquisition establishes a new therapeutic area as well as another engine for growth')}' "
                      "(the release); Actelion Ltd is in the figures from its acquisition on 2017-06-16 (the 8-K of that day), as "
                      "published")
    y0 = prev_cur.get(int(q[1]))     # a year-ago column must equal the year-ago release's own
    if y0 is not None:
        assert (y0["raw"]["rev_m"], y0["raw"]["cos_m"], y0["raw"]["pretax_m"]) == (sales[2], cos[2], pre[2]), \
            (q, "year-ago quarter as first published")
        if q == "Q1 2017":      # Q1 2016's EPS only, recast for ASU 2016-09 (adopted in 2016 from its first day), as the FY2016
                                # 10-K states; the print uses its own release's columns, sales and margins unchanged
            assert (y0["eps_q"], eps[1]) == (1.54, 1.59), (q, y0["eps_q"], eps[1])
            rq = quote(P10K[2016], "The first quarter has been recast to reflect the adoption of ASU 2016-09.")
            pr["note"] = (f"the year-ago EPS is Q1 2016's $1.54 as recast to $1.59 ('{rq}', the FY2016 10-K's quarterly data); "
                          "sales, cost of products sold and pre-tax earnings as first published")
        else:
            assert y0["eps_q"] == eps[1], (q, "year-ago EPS as first published")
        assert (y0["raw"]["us_m"], y0["raw"]["intl_m"]) == (usr[1], itr[1]), (q, "year-ago split")
    prev_cur[int(q[1])] = pr
    if q4:          # the release's twelve-month columns extend the history until the 10-K
        ys, yc = stmt(pb, "Sales to customers", 1), stmt(pb, "Cost of products sold", 1)
        yp, ytax = stmt(pb, "Earnings before provision for taxes on income", 1), stmt(pb, "Provision for taxes on income", 1)
        yeps, yadj = stmt(pb, EPS_LABELS, 1), stmt(pb, EPS_LABELS, 1, 1)
        ysh = stmt(pb, "Average shares outstanding (Diluted)", 1)
        w2 = ws[1]
        uy = cells(quote(pb, lines[max(j for j in range(w, w2) if lines[j].startswith("U.S. |"))]))
        iy = cells(quote(pb, lines[max(j for j in range(w, w2) if lines[j].startswith("International |"))]))
        wy = cells(quote(pb, lines[w2]))
        assert wy[0] == ys[0] and abs(uy[0] + iy[0] - ys[0]) < 1.5, (q, uy, iy, wy, ys)
        y = pr["fy"]
        pr["fy_actual"] = {
            "fy": y, "fy_label": f"FY{y % 100:02d}", "eps_normalized": yeps[0], "revenue_usd_b": round(ys[0] / 1000, 3),
            "revenue_label": "sales to customers", "diluted_shares_m": ysh[0],
            "normalization_note": f"FY{y % 100:02d} ${yeps[0]:.2f} GAAP diluted EPS from the {q} release (the company's EPS "
                                  f"excluding special items, ${yadj[0]:.2f}, also removes {NORM_ITEMS[y]}: "
                                  f"not only one-offs, so shown only)",
            "pretax_margin": round(yp[0] / ys[0] * 100, 2),
            "pretax_margin_note": f"FY{y % 100:02d} earnings before provision for taxes on income ${yp[0]:,.0f}M / sales "
                                  f"${ys[0]:,.0f}M ({q} release)",
            "gross_margin": round((ys[0] - yc[0]) / ys[0] * 100, 2), "sales_growth": pct(ys[0], ys[2]),
            "us_pct": pct(uy[0], uy[1]), "intl_pct": pct(iy[0], iy[1]),
            "tax_rate": round(ytax[0] / yp[0], 4),
            "tax_note": f"FY{y % 100:02d} provision for taxes on income ${ytax[0]:,.0f}M / pre-tax ${yp[0]:,.0f}M"}
        # the 10-K that follows reports the same year
        h, v = SUM[y]
        assert (v["total"][0], v["pretax"][0], v["diluted"][0], v["eps"][0]) == (ys[0], yp[0], ysh[0], yeps[0]), (y, "Q4 vs 10-K")
        # the special items the release lists for the year are under half its GAAP net earnings (no distorted year)
        net = v["net"][0]
        assert abs(SPECIAL[y][0]) < 0.5 * net, (y, SPECIAL[y], net)
        sm = re.search(SPECIAL[y][1], t)
        assert sm, (y, "the release's own sentence on the year's items")
        pr["fy_actual"]["normalization_note"] += (f"; '{quote(pt, sm.group(0))}' ({q} release; under half of the year's GAAP net "
                                                  f"earnings of ${net:,.0f}M, so no year is distorted)")
    PRINTS.append(pr)
    # ── the fiscal-year EPS guide in this release: excluding special items (shown only) ──
    gm_ = GUIDE.search(t)
    assert gm_, (q, "guidance sentence")
    gfy = int(gm_.group(3))
    assert gfy == int(q[-4:]) + (1 if q4 else 0), (q, gfy)
    sq = SPECIAL_Q.search(t[gm_.end():gm_.end() + 600])
    assert gm_.group(2) or sq or ", which excludes the impact of special items" in gm_.group(0), (q, "the guide's basis")
    g = {"fy": gfy, "published": pub, "source": sid, "doc": f"{q} release",
         "eps_adj": [float(gm_.group(4)), float(gm_.group(5))],
         "adj_quote": quote(pt, gm_.group(0)) + (f" {quote(pt, sq.group(0))}" if sq else "")}
    sg = SALES_G.search(t)
    assert bool(sg) == (pub >= "2016-01-26"), (q, "a sales guide in numbers from the Q4 2015 release on")
    if sg:
        assert int(sg.group(1) or sg.group(2)) == gfy, (q, sg.group(0))
        g.update(rev_guide_usd_b=[float(sg.group(3)), float(sg.group(4))], rev_label="sales",
                 rev_quote=quote(pt, sg.group(0)))
        if sg.group(6):     # the operational growth the range reflects (sales growth excluding currency): the LC guide
            g["rev_lc_pct"] = [float(sg.group(6)), float(sg.group(7))]
    if q == "Q1 2017":
        g["note"] = (f"'{quote(pt, 'The Company is now including the estimated impact of the Actelion transaction in its financial guidance.')}' "
                     "(the Actelion acquisition was pending until 2017-06-16; the guide is used as published, no range "
                     "without it being given after it)")
    GUIDES.append(g)

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 5. Dividends: each April increase, first stated in an 8-K's Exhibit 99.1 (accepted after the close: the next trading day)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
DIVIDENDS = []
for sid, acc, old, new in DIV:
    p = source(sid, acc, "eightk", "EX-99.1*.rows.txt", "Johnson & Johnson 8-K (annual meeting; dividend increase, Exhibit 99.1)")
    m = re.search(r"increase in the quarterly dividend rate, from \$(0\.\d\d) per share to \$(0\.\d\d) per share", norm(text(p)))
    assert m and (float(m.group(1)), float(m.group(2))) == (old, new), (sid, m)
    quote(p, m.group(0))
    pub, _ = dated(acc)
    DIVIDENDS.append({"published": pub, "source": sid, "quarterly": new,
                      "note": f"${new:.3f} a quarter: '{m.group(0)}' (8-K of {pub}, Exhibit 99.1, the first filing that "
                              "states the rate)"})
    SOURCES[sid]["supports"] = f"the quarterly dividend rate ${new:.3f} (the April increase, first stated here)"

for pr in PRINTS:
    r = pr["raw"]
    SOURCES[pr["source"]]["supports"] = (
        f"{pr['quarter']}: condensed consolidated statement of earnings (sales to customers ${r['rev_m']:,.0f}M vs "
        f"${r['rev_prior_m']:,.0f}M, cost of products sold ${r['cos_m']:,.0f}M, earnings before provision for taxes on income "
        f"${r['pretax_m']:,.0f}M, GAAP diluted EPS ${pr['eps_q']:.2f}), supplementary sales data (U.S., international, "
        f"worldwide operational growth {pr['lc_pct']:+.1f}%)")
for g in GUIDES:
    SOURCES[g["source"]]["supports"] += (f"; FY{g['fy']} guide: adjusted EPS ${g['eps_adj'][0]:.2f}-{g['eps_adj'][1]:.2f}" +
                                         (f", sales ${g['rev_guide_usd_b'][0]:.1f}-{g['rev_guide_usd_b'][1]:.1f} billion"
                                          if "rev_guide_usd_b" in g else ""))

# ── the 8-K of 2016-01-19 (Item 2.05, before the open): the first filing that states the FY2015 sales range given on October
# 13, 2015 (a guide for the fiscal year just ended, as the Q4 print had not come: the TMO and UPS rule); its EPS range is adjusted ──
sid, acc = GUIDE_8K
p = source(sid, acc, "eightk", "EX-99.1*.rows.txt", "Johnson & Johnson 8-K (Item 2.05, the Medical Devices restructuring; "
           "Exhibit 99.1)")
m = re.search(r"The company confirmed the full-year 2015 guidance it provided on October 13, 2015 for sales of \$(70\.0) billion "
              r"to \$(71\.0) billion and adjusted earnings for the full-year 2015 of \$(6\.15) to \$(6\.20) per share, which "
              r"excludes special items such as restructuring charges\.", norm(text(p)))
assert m
pub, _ = dated(acc)
assert pub == "2016-01-19"
GUIDES.append({"fy": 2015, "published": pub, "source": sid, "doc": f"8-K of {pub}",
               "eps_adj": [float(m.group(3)), float(m.group(4))], "adj_quote": quote(p, m.group(0)),
               "rev_guide_usd_b": [float(m.group(1)), float(m.group(2))], "rev_label": "sales", "rev_quote": m.group(0),
               "note": ("the first filing that states the FY2015 sales range (the Q3 2015 release states the EPS range only); "
                        "fiscal 2015 had ended on January 3, 2016, and the Q4 2015 print was to come on January 26, 2016: a "
                        "guide for the year just ended, read as any guide (the TMO and UPS rule)")})
SOURCES[sid]["supports"] = ("FY2015 guide confirmed: sales $70.0-71.0 billion, adjusted EPS $6.15-6.20 (first stated in a filing "
                            "here)")
GUIDES.sort(key=lambda g: g["published"])

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 6. The extended fact sheet: the base, unchanged, and the 2014-2017 facts appended
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
F = copy.deepcopy(BASE)
assert not set(SOURCES) & set(F["sources"])
F["sources"] = dict(sorted({**F["sources"], **SOURCES}.items(), key=lambda kv: int(kv[0][2:])))
pubs = [F["sources"][k]["published"] for k in F["sources"] if int(k[2:]) >= 52]
assert pubs == sorted(pubs), "JJ52-JJ76 are numbered in order of publication"
assert list(SOURCES) and sorted(SOURCES, key=lambda k: int(k[2:])) == [f"JJ{i}" for i in range(52, 77)]
cal = F["fiscal_calendar"]
F["fiscal_calendar"] = {**cal, "fy_ends": dict(sorted({**cal["fy_ends"], **FY_ENDS}.items())),
                        "fy_end_sources": dict(sorted({**cal["fy_end_sources"], **FY_END_SRC}.items()))}
F["history_vintages"] += VINTAGES
F["prints"] += PRINTS
F["guides"] += GUIDES
F["dividends"] += DIVIDENDS
DOC = ("2014-2017 (gen_jnj_1417.py, appended to the 2008-2013 sheet, every earlier fact unchanged): the FY2013-FY2016 10-Ks "
       "(JJ53, JJ59, JJ66, JJ72; from FY2015 the financial section is the 10-K itself, no Exhibit 13; fiscal 2015 a 53-week "
       "year), the sixteen earnings releases of Q4 2013 to Q3 2017, the four April dividend 8-Ks and the 8-K of 2016-01-19 "
       "(JJ64, the first filing that states the FY2015 sales range). EPS stays GAAP: the releases' figures and every EPS guide "
       "'excluding special items' (to 2014) or 'adjusted' (from 2015, also excluding the after-tax intangible amortization "
       "expense, a recurring cost) remove in-process research and development charges and the litigation items, listed in "
       "every year from 2008, so they are shown only (the 2008 reading). From the Q4 2015 release the releases guide sales to "
       "customers in dollars ('rev_guide_usd_b'), with the operational growth the range reflects where stated ('rev_lc_pct', "
       "the Q4 2015 and Q4 2016 releases). The Ortho-Clinical Diagnostics sale (2014-06-30) and the Actelion acquisition "
       "(2017-06-16) are in the figures as published. Each vintage's 'theme_reads' records CLOUD, ECOMMERCE, STREAMING and "
       "ENERGY_TRANSITION on that 10-K's own words.")
F = {"_doc": F["_doc"], "_doc_2010_2013": F["_doc_2010_2013"], "_doc_2014_2017": DOC,
     **{k: v for k, v in F.items() if k not in ("_doc", "_doc_2010_2013")}}
for k in ("rule_t", "splits", "distributions", "events", "company_names", "price_basis", "ticker"):
    assert F[k] == BASE0[k], k
for k in ("history_vintages", "prints", "guides", "dividends"):
    assert F[k][:len(BASE0[k])] == BASE0[k], k
for k, v in BASE0["sources"].items():
    assert F["sources"][k] == v, k

out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(D, "checklist_jnj_1417.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        same = fh.read() == out
    print("JNJ.json reproduced byte for byte" if same else "JNJ.json DIFFERS from the generator's output")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
print(f"wrote {OUT}: +{len(SOURCES)} sources, +{len(VINTAGES)} vintages, +{len(PRINTS)} prints, +{len(GUIDES)} guides, "
      f"+{len(DIVIDENDS)} dividends; {sum(len(v) for v in CHECKLIST.values())} quoted strings -> "
      f"{os.path.join(D, 'checklist_jnj_1417.json')}")
