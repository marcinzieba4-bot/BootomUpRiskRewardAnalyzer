#!/usr/bin/env python3
"""
Extend retro/facts/JNJ.json (Johnson & Johnson, NYSE: JNJ, CIK 200406) with 2018-2021: the facts public from 2018-01-01 to
2021-12-31, from Johnson & Johnson's own filings.

    python3 -I retro/generators/jnj/gen_jnj_1821.py FILINGS_DIR [--check]
    python3 -I retro/tools/verbatim.py FILINGS_DIR/checklist_jnj_1821.json

FILINGS_DIR is the edgar.py download directory (session scratchpad, never committed):
    python3 retro/tools/edgar.py index 200406 DIR
    python3 retro/tools/edgar.py fetch 200406 DIR --from 2018-01-01 --to 2021-12-31 --forms 8-K 10-Q 10-K 10-K/A 8-K/A
The base is the committed retro/facts/JNJ.json as gen_jnj.py, gen_jnj_1013.py and gen_jnj_1417.py wrote it (the 2008-2017 sheet):
every earlier source, vintage, print, guide, dividend, fiscal year end and the rule-T block are asserted unchanged, and this script
only appends. As before, every raw figure is read from its own labelled row (a release's condensed consolidated statement of
earnings, supplementary sales data and reconciliation of non-GAAP measures; each 10-K's Item 6 eleven-year Summary of Operations
and Statistical Data, statements of earnings and cash flows, balance sheet and segment sales; the FY2020 10-K reserves Item 6, so its
three years come from its statement of earnings and the segment note's WORLDWIDE rows, the earlier years carried), every rate is
computed, every quoted sentence is asserted word for word in its own filing, and DIR/checklist_jnj_1821.json is written for
retro/tools/verbatim.py. Each source's date comes from EDGAR's acceptance time (UTC, converted to ET): accepted at or after 16:00
ET, the next trading day; before 09:30 ET, that day, before the open; during the session, that day. Only filings accepted on or
before 2021-12-31 are read. --check compares the output with the committed fact sheet (which then holds the 2018-2021 facts: the
base is cut back to 2017 first).

Later ranges extend this file the same way (a gen_jnj_2226.py appending to it), keeping every source id given here (JJ77-JJ100).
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
CUT = "2021-12-31"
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
if CHECK:      # the committed sheet holds the 2018-2021 facts: cut it back to the 2008-2017 base (everything published before 2018)
    BASE = {**BASE,
            "sources": {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= 76},
            **{k: [x for x in BASE[k] if x["published"] < "2018-01-01"]
               for k in ("history_vintages", "prints", "guides", "dividends")}}
    BASE.pop("_doc_2018_2021", None)
    cal = BASE["fiscal_calendar"]
    keep = [y for y in cal["fy_ends"] if int(cal["fy_end_sources"][y][2:]) <= 76]
    BASE["fiscal_calendar"] = {**cal, "fy_ends": {y: cal["fy_ends"][y] for y in keep},
                               "fy_end_sources": {y: cal["fy_end_sources"][y] for y in keep}}
BASE0 = copy.deepcopy(BASE)
assert all(x["published"] < "2018-01-01" for k in ("history_vintages", "prints", "guides", "dividends") for x in BASE[k])
assert list(BASE["sources"]) == [f"JJ{i}" for i in range(1, 77)], "the 2008-2017 base holds JJ1-JJ76"
assert max(BASE["fiscal_calendar"]["fy_ends"]) == "2016"
assert "_doc_2014_2017" in BASE and not any("restated" in p for p in BASE["prints"])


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
# 0. The sources of 2018-2021, numbered in order of publication (JJ77-JJ100)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
TENK = {   # fiscal year -> (source id, accession, main document); no Exhibit 13 is filed: the financial section is the 10-K itself
    2017: ("JJ78", "0000200406-18-000005", "10-K__form10-k20171231.rows.txt"),
    2018: ("JJ84", "0000200406-19-000009", "10-K__form10-k20181230.rows.txt"),
    2019: ("JJ91", "0000200406-20-000010", "10-K__form10-k20191229.rows.txt"),
    2020: ("JJ96", "0000200406-21-000008", "10-K__jnj-20210103.rows.txt")}
REL = [  # quarter, accession, source id, next print, (text exhibit, tables exhibit)
    ("Q4 2017", "0000200406-18-000003", "JJ77", "Q1 2018 print (mid-April)"),
    ("Q1 2018", "0000200406-18-000015", "JJ79", "Q2 2018 print (mid-July)"),
    ("Q2 2018", "0000200406-18-000039", "JJ81", "Q3 2018 print (mid-October)"),
    ("Q3 2018", "0000200406-18-000049", "JJ82", "Q4 2018 print (late January)"),
    ("Q4 2018", "0000200406-19-000004", "JJ83", "Q1 2019 print (mid-April)"),
    ("Q1 2019", "0000200406-19-000025", "JJ85", "Q2 2019 print (mid-July)"),
    ("Q2 2019", "0000200406-19-000049", "JJ87", "Q3 2019 print (mid-October)"),
    ("Q3 2019", "0000200406-19-000061", "JJ88", "Q4 2019 print (late January)"),
    ("Q4 2019", "0000200406-20-000004", "JJ90", "Q1 2020 print (mid-April)"),
    ("Q1 2020", "0000200406-20-000026", "JJ92", "Q2 2020 print (mid-July)"),
    ("Q2 2020", "0000200406-20-000047", "JJ93", "Q3 2020 print (mid-October)"),
    ("Q3 2020", "0000200406-20-000054", "JJ94", "Q4 2020 print (late January)"),
    ("Q4 2020", "0000200406-21-000006", "JJ95", "Q1 2021 print (mid-April)"),
    ("Q1 2021", "0000200406-21-000024", "JJ97", "Q2 2021 print (mid-July)"),
    ("Q2 2021", "0000200406-21-000053", "JJ99", "Q3 2021 print (mid-October)"),
    ("Q3 2021", "0000200406-21-000067", "JJ100", "Q4 2021 print (late January)"),
]
EXH = lambda q: ("EX-99.15*.rows.txt", "EX-99.2O*.rows.txt") if (int(q[-4:]), int(q[1])) <= (2019, 2) else \
    ("EX-99.1_*.rows.txt", "EX-99.2_*.rows.txt")
DIV = [  # the April dividend increases: 8-K Exhibit 99.1 (2018, 2019), the Q1 2020 release, the Q1 2021 10-Q (the first filings)
    ("JJ80", "0000200406-18-000017", "eightk", "EX-99.1*.rows.txt", 0.84, 0.90),
    ("JJ86", "0000200406-19-000028", "eightk", "EX-99.1*.rows.txt", 0.90, 0.95),
    ("JJ92", "0000200406-20-000026", "eightk", "EX-99.1_*.rows.txt", 0.95, 1.01),
    ("JJ98", "0000200406-21-000036", "tenq", "10-Q__*.rows.txt", None, 1.06)]
# the 8-K of 2019-10-23 (after the close): amended Q3 2019 earnings schedules (Items 2.02 and 7.01)
RESTATE_8K = ("JJ89", "0000200406-19-000063", "Q3 2019")

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 1. The fiscal calendar: each 10-K's cover states its own year's end (fiscal 2020 is a 53-week year, ending 2021-01-03)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
P10K, FY_ENDS, FY_END_SRC = {}, {}, {}
for fy, (sid, acc, main) in TENK.items():
    P10K[fy] = source(sid, acc, "tenk", main, f"Johnson & Johnson FY{fy} 10-K " +
                      ("(Item 8, the financial statements; Item 6 'Reserved')" if fy == 2020 else
                       "(Item 6, Selected Financial Data, and Item 8, the financial statements)"),
                      "cover (fiscal year end), Item 1 (General, Patents); " +
                      ("statements of earnings and cash flows, balance sheet, segment note (WORLDWIDE sales)" if fy == 2020 else
                       "Item 6's Summary of Operations and Statistical Data, statements of earnings and cash flows, balance sheet, "
                       "segment sales") + ", dividend declaration")
    t = norm(text(P10K[fy]))
    m = re.search(r"(?i)for the fiscal year ended ([A-Za-z]+) (\d{1,2}), ?(\d{4})", t)
    assert m, (fy, "cover")
    quote(P10K[fy], m.group(0))
    end = dt.date(int(m.group(3)), MONTH[m.group(1).lower()], int(m.group(2)))
    assert abs((end - dt.date(fy, 12, 31)).days) <= 6 and end.weekday() == 6, (fy, end, "the Sunday nearest December 31")
    FY_ENDS[str(fy)], FY_END_SRC[str(fy)] = end.isoformat(), sid
assert FY_ENDS["2020"] == "2021-01-03"    # a 53-week year

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 2. The eleven-year Summary of Operations and Statistical Data (Item 6) of the FY2017-FY2019 10-Ks; FY2020 from its statements
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
LABELS = {  # the fact sheet's key -> the Summary's row labels
    "us": ("Sales to customers — U.S.",), "intl": ("Sales to customers — International",),
    "total": ("Total sales",), "cos": ("Cost of products sold",),
    "iprd": ("In-process research and development",), "restr": ("Restructuring",),
    "pretax": ("Earnings before provision for taxes on income",), "tax": ("Provision for taxes on income",),
    "net": ("Net earnings attributable to Johnson & Johnson",),
    "eps": ("Diluted net earnings per share of common stock (1)",),
    "close": ("Market price per share (year-end close)",),
    "diluted": ("— diluted",)}


def summary(fy):
    """{key: [values newest first]} and the header years (the FY2018 10-K's title carries a trailing '*')."""
    p = P10K[fy]
    lines = text(p).split("\n")
    i = next(j for j, l in enumerate(lines)
             if re.fullmatch(rf"(?i)summary of operations and statistical data {fy - 10} ?[-—] ?{fy}\*?", l.strip()))
    want = [str(y) for y in range(fy, fy - 11, -1)]
    yrs = lambda l: [c.strip() for c in l.split("|") if re.fullmatch(r"\d{4}", c.strip())]
    k = next(j for j in range(i, i + 5) if yrs(lines[j]) == want)
    hdr = [int(x) for x in want]
    blk = lines[k:k + 60]
    out = {}
    for key, alias in LABELS.items():
        r = [l for a in alias for l in blk if l.split("|")[0].strip() == a]
        assert r, (fy, key)
        v = cells(quote(p, r[0]))
        v = [0.0 if x is None else x for x in v]            # '—' in the in-process R&D or restructuring row: none that year
        assert len(v) == 11, (fy, key, v)
        out[key] = v
    for j in range(11):     # identities: U.S. + international = total sales; pre-tax less tax = net earnings (2012's noncontrolling
                            # interest's loss added back)
        assert abs(out["us"][j] + out["intl"][j] - out["total"][j]) < 1.5, (fy, hdr[j])
        nci = 339.0 if hdr[j] == 2012 else 0.0
        assert abs(out["pretax"][j] - out["tax"][j] + nci - out["net"][j]) < 1.5, (fy, hdr[j])
    return hdr, out


def statements2020():
    """The FY2020 10-K reserves Item 6: the statement of earnings' three years and the segment note's WORLDWIDE U.S. and
    International rows (sales to customers by geographic area), in the Summary's keys (no year-end close is printed)."""
    p = P10K[2020]
    lines = text(p).split("\n")
    i = next(j for j, l in enumerate(lines) if l.strip() == "CONSOLIDATED STATEMENTS OF EARNINGS")
    assert [c.strip() for c in lines[i + 2].split("|")] == ["2020", "2019", "2018"], lines[i + 2]
    blk = lines[i:i + 25]
    lab = {"total": "Sales to customers", "cos": "Cost of products sold", "iprd": "In-process research and development (Note 5)",
           "restr": "Restructuring (Note 20)", "pretax": "Earnings before provision for taxes on income",
           "tax": "Provision for taxes on income (Note 8)", "net": "Net earnings", "eps": "Diluted", "diluted": "Diluted"}
    out = {}
    for key, a in lab.items():
        r = [l for l in blk if l.split("|")[0].strip() == a]
        r = r[1] if key == "diluted" else r[0]       # 'Diluted' twice: the per-share row, then the average shares row
        v = cells(quote(p, r))
        assert len(v) == 3, (key, v)
        out[key] = v
    w = next(j for j, l in enumerate(lines) if l.strip() == "WORLDWIDE")
    assert lines[w + 1].startswith("U.S. |") and lines[w + 2].startswith("International |") and lines[w + 3].startswith("Worldwide |")
    out["us"], out["intl"] = cells(quote(p, lines[w + 1]))[:3], cells(quote(p, lines[w + 2]))[:3]
    assert cells(quote(p, lines[w + 3]))[:3] == out["total"]
    for j in range(3):
        assert abs(out["us"][j] + out["intl"][j] - out["total"][j]) < 1.5 and abs(out["pretax"][j] - out["tax"][j] - out["net"][j]) < 1.5
    return [2020, 2019, 2018], out


SUM = {fy: summary(fy) for fy in TENK if fy < 2020}
SUM[2020] = statements2020()
# the base's last Summary (FY2016, through the base vintage) and each later one agree on every year they share
B = BASE["history_vintages"][-1]
for fy, (h, v) in SUM.items():
    for j, y in enumerate(h):
        if str(y) in B["eps_gaap"]:
            assert (v["eps"][j], round(v["total"][j] / 1000, 3), v["diluted"][j]) == \
                   (B["eps_gaap"][str(y)], B["revenue_usd_b"][str(y)], B["diluted_shares_m"][str(y)]), (fy, y)
for a in TENK:
    for b in TENK:
        if a < b:
            ha, va = SUM[a]
            hb, vb = SUM[b]
            for key in ("total", "us", "eps", "diluted", "pretax", "net"):
                for y in set(ha) & set(hb):
                    assert va[key][ha.index(y)] == vb[key][hb.index(y)], (key, y, a, b)
# Yahoo's close is the price as traded: each Summary's year-end close equals Yahoo's (no split after 2001)
for fy, (h, v) in SUM.items():
    if "close" in v:
        last = max(d for d in CLOSE if d <= FY_ENDS[str(fy)])
        assert abs(CLOSE[last] - v["close"][0]) < 0.01, (fy, last, CLOSE[last])

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 3. History vintages: the FY2017-FY2020 10-Ks (the ten fiscal years to the latest one, each from the latest filing)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# FY2017: distorted by the provisional tax charge of the Tax Cuts and Jobs Act (the TCJA, the 10-K's own name), which the 10-K
# states ($13.0 billion; the Q4 2017 release's 'approximately $13.6 billion') against the year's $1,300 million of net earnings: the
# AAPL FY2002 test excludes it, and no figure excluding only it is published (the adjusted EPS, $7.30, also removes the after-tax
# intangible amortization expense and the in-process R&D and litigation items, which recur); reported, but out of the EPS history
# (the NKE FY2018, LLY FY2017 and AMGN FY2017 encoding), as the latest year from the Q4 2017 print and then a gap
TAX17 = quote(P10K[2017], "As a result of the enactment of the TCJA, the Company recorded a provisional tax cost of $13.0 billion in "
                          "the fourth quarter of 2017.")
NOTE17 = (f"reported $0.47 a diluted share: '{TAX17}' (FY2017 10-K), more than the year's $1,300 million of net earnings (the "
          "AAPL FY2002 test), and no figure excluding only it is published (the adjusted EPS, $7.30, also removes the after-tax "
          "intangible amortization expense, in-process research and development charges and the litigation items, which recur)")


def stmt3(fy, lab):
    """A row of the statement of cash flows (three years), at or after the statement's own operating cash flow row."""
    lines = text(P10K[fy]).split("\n")
    i0 = next(j for j, l in enumerate(lines) if l.split("|")[0].strip() == "Net cash flows from operating activities"
              and len(cells(l)) >= 3)
    r = next(l for l in lines[i0:] if l.split("|")[0].strip() == lab and len(cells(l)) >= 3)
    quote(P10K[fy], r)
    return cells(r)[:3]


def segments(fy):
    """The MD&A's segment sales rows ('Total Consumer Sales', ...; 'Total Consumer Health* Sales' in the FY2020 10-K): [(segment,
    [y, y-1])], which add to the year's total sales."""
    p = P10K[fy]
    lines = text(p).split("\n")
    out = []
    for name, lab in (("Consumer Health" if fy >= 2020 else "Consumer",
                       "Total Consumer Health* Sales" if fy >= 2020 else "Total Consumer Sales"),
                      ("Pharmaceutical", "Total Pharmaceutical Sales"), ("Medical Devices", "Total Medical Devices Sales")):
        r = next(l for l in lines if l.split("|")[0].strip() == lab)
        out.append((name, cells(quote(p, r))[:2]))
    return out


WHY = {
    2017: [r"The Company’s primary focus is products related to human health and well-being\.",
           r"This Committee oversees and coordinates the activities of the Company's three business segments: Consumer, "
           r"Pharmaceutical and Medical Devices\.",
           r"Sales of the Company’s largest product, REMICADE® \(infliximab\), accounted for approximately 8\.3% of the "
           r"Company's total net trade sales for fiscal 2017\.",
           r"In the United States, a biosimilar version of REMICADE® was introduced in 2016, and additional competitors continue "
           r"to enter the market\."],
    2018: [r"The Company’s primary focus is products related to human health and well-being\.",
           r"This Committee oversees and coordinates the activities of the Company's three business segments: Consumer, "
           r"Pharmaceutical and Medical Devices\.",
           r"The Company also markets REMICADE® \(infliximab\) in the immunology market which is the Company’s largest product\.",
           r"Sales of the Company’s 2nd largest product, STELARA® \(ustekinumab\), accounted for approximately 6\.3% of the "
           r"Company's total revenues for fiscal 2018\."],
    2019: [r"The Company’s primary focus is products related to human health and well-being\.",
           r"This Committee oversees and coordinates the activities of the Company's three business segments: Consumer, "
           r"Pharmaceutical and Medical Devices\.",
           r"Sales of the Company’s largest product, STELARA® \(ustekinumab\), accounted for approximately 7\.8% of the "
           r"Company's total revenues for fiscal 2019\."],
    2020: [r"The Company’s primary focus is products related to human health and well-being\.",
           r"This Committee oversees and coordinates the activities of the Company's three business segments: Consumer Health "
           r"\(previously referred to as Consumer\), Pharmaceutical and Medical Devices\.",
           r"Sales of the Company’s largest product, STELARA® \(ustekinumab\), accounted for approximately 9\.3% of the "
           r"Company's total revenues for fiscal 2020\."]}
# each 10-K's January dividend declaration, where it states one (the FY2018 and FY2019 10-Ks state none: None, skipped)
DIV_10K = {2017: r"On January 2, 2018, the Board of Directors declared a regular quarterly cash dividend of \$0\.84 per share",
           2018: None, 2019: None,
           2020: r"On January 4, 2021, the Board of Directors declared a regular cash dividend of \$1\.01 per share"}
SUM_YEARS = sorted(TENK)
NORM_ITEMS = {y: ("the after-tax intangible amortization expense (every year), in-process research and development charges and the "
                  "litigation items (in every year from 2008), besides restructuring, the tax legislation impacts and other items")
              for y in range(2017, 2021)}
BLINE = {2017: "health care products: consumer, pharmaceutical and medical devices (three business segments)",
         2018: "health care products: consumer, pharmaceutical and medical devices (three business segments)",
         2019: "health care products: consumer, pharmaceutical and medical devices (three business segments)",
         2020: "health care products: consumer health, pharmaceutical and medical devices (three business segments)"}


def theme_reads(fy):
    """Each live theme of 2012-2021 read on the vintage 10-K's own words: CLOUD, ECOMMERCE, STREAMING, ENERGY_TRANSITION, EV (live
    2020-01-01) and CRYPTO (live 2020-10-21), each out of scope for a health care products company, the absent words asserted."""
    p = P10K[fy]
    low = norm(text(p)).lower()
    what = f"the FY{fy} 10-K"
    for w in ("cloud", "e-commerce", "streaming", "fossil", "oil and gas", "electric vehicle", "crypto", "blockchain", "bitcoin",
              "digital currenc"):
        assert w not in low, (fy, w)
    online = [m.group(0) for m in re.finditer(r"online", low)]
    if fy <= 2018:
        assert not online and "ecommerce" not in low, fy
        ec = f"{what} does not contain the words 'e-commerce' or 'online'"
    else:
        s = ("These products are marketed to the general public and sold online and to retail outlets and distributors throughout "
             "the world." if fy == 2019 else
             "These products are marketed to the general public and sold online (eCommerce) and to retail outlets and distributors "
             "throughout the world.")
        quote(p, s)
        ec = (f"{what} names online selling only as the company's own channel for its consumer products ('{s}', Item 1), not as a "
              "substitute for the business")
    climate = [m.group(0) for m in re.finditer(r"climate", low)]
    cq = quote(p, "Changes to global climate, extreme weather and natural disasters that could affect demand for the Company's "
                  "products and services")
    if fy <= 2019:
        assert len(climate) == 2 and "investment and commercial climate" in low and "greenhouse" not in low \
            and "climate change" not in low, (fy, climate)
        cl = (f"; its words on climate are a physical risk of the business, '{cq}' (the cautionary statement), and 'the investment "
              "and commercial climate' of its international operations")
    else:
        rf = quote(p, "Climate change or legal, regulatory or market measures to address climate change may negatively affect our "
                      "business and results of operations.")
        cl = (f"; its climate words are a risk factor on the company's own operations and costs, '{rf}', the cautionary statement's "
              f"'{cq}', and 'the investment and commercial climate' of its international operations")
    return {
        "CLOUD": {"in_scope": False, "acknowledged": False,
                  "reading": ("out of scope: its scope (on-premise hardware, storage, legacy databases and data-center "
                              f"outsourcing) names no health care products business, and {what} does not contain the word "
                              "'cloud'")},
        "ECOMMERCE": {"in_scope": False, "acknowledged": False,
                      "reading": ("out of scope: its scope (physical retail, malls, grocery, distribution) names the retailers "
                                  "and distributors a maker of health care products sells through, not the maker (the PG "
                                  f"channel reading), and {ec}")},
        "STREAMING": {"in_scope": False, "acknowledged": False,
                      "reading": ("out of scope: its scope (linear TV networks and pay-TV bundles) names no health care "
                                  f"products business, and {what} does not contain the word 'streaming'")},
        "ENERGY_TRANSITION": {"in_scope": False, "acknowledged": False,
                              "reading": ("out of scope: its scope (oil, gas and coal reserves and refining) names no health "
                                          f"care products business, which holds no reserves or refinery; {what} does not "
                                          "contain 'fossil' or 'oil and gas'" + cl)},
        "EV": {"in_scope": False, "acknowledged": False,
               "reading": ("out of scope: its scope (ICE powertrains, auto parts suppliers and fuel retail) names no health care "
                           f"products business, and {what} does not contain the words 'electric vehicle'")},
        "CRYPTO": {"in_scope": False, "acknowledged": False,
                   "reading": ("out of scope: its scope (payments networks, banks, exchanges, remittance) names no health care "
                               f"products business, and {what} does not contain 'crypto', 'blockchain', 'bitcoin' or 'digital "
                               "currency'")}}


def vintage(fy):
    p = P10K[fy]
    sid = TENK[fy][0]
    base = BASE["history_vintages"][-1]
    eps, rev, shares, src = {}, {}, {}, {}
    for y in range(fy - 9, fy + 1):          # each year from the latest Summary (or statement) public by then
        f = max(f for f in SUM_YEARS if f <= fy and y in SUM[f][0])
        h, v = SUM[f]
        j = h.index(y)
        eps[str(y)], rev[str(y)] = v["eps"][j], round(v["total"][j] / 1000, 3)
        shares[str(y)], src[str(y)] = v["diluted"][j], TENK[f][0]
    h, v = SUM[fy]
    j0 = h.index(fy)
    # no year of the history but FY2017 meets the AAPL FY2002 test or its mirror: each year's in-process R&D and restructuring (the
    # items the Summary lists) are far under its net earnings (asserted on the vintage's own columns)
    for j, y in enumerate(h[:10]):
        if y != 2017:
            assert v["iprd"][j] + v["restr"][j] < 0.5 * v["net"][j], (fy, y)
    sales, cos = v["total"][j0], v["cos"][j0]
    pre, tax = v["pretax"][j0], v["tax"][j0]
    us, intl = v["us"], v["intl"]
    ocf = stmt3(fy, "Net cash flows from operating activities")[0]
    capex = stmt3(fy, "Additions to property, plant and equipment")[0]
    rep = stmt3(fy, "Repurchase of common stock")[0]
    lines = text(p).split("\n")
    cash = cells(quote(p, next(l for l in lines if re.match(r"Cash and cash equivalents \(Notes? 1", l))))[0]
    mkt = cells(quote(p, next(l for l in lines if re.match(r"Marketable securities \(Notes? 1", l))))[0]
    segs = segments(fy)
    assert abs(sum(s[0] for _, s in segs) - sales) < 1.5, (fy, "segments add to total sales")
    t = norm(text(p))
    why = []
    for pat in WHY[fy]:
        m = re.search(pat, t)
        assert m, (fy, pat)
        why.append(f"'{quote(p, m.group(0))}' (FY{fy} 10-K)")
    if DIV_10K[fy]:
        dm = re.search(DIV_10K[fy], t)
        assert dm, fy
        quote(p, dm.group(0))
        qdiv = float(re.search(r"\$([\d.]+) per share", dm.group(0)).group(1))
    else:
        assert not re.search(r"On January \d+, 20\d\d, the Board of Directors declared", t), (fy, "a January dividend")
        dm, qdiv = None, None
    groups = sorted(([n, round(s[0] / 1000, 3), pct(s[0], s[1])] for n, s in segs), key=lambda g: -g[1])
    ends = {**{y: e for y, e in BASE["fiscal_calendar"]["fy_ends"].items()}, **FY_ENDS}
    doc = f"FY{fy} 10-K" + (", statement of earnings" if fy == 2020 else "")
    excl = {"2017": NOTE17} if "2017" in eps else {}
    out = {
        "published": SOURCES[sid]["published"],
        "sources": sorted(set(src.values()) | {sid}, key=lambda s: int(s[2:])),
        "company": "Johnson & Johnson", "exchange": "NYSE", "fy_label": f"FY{fy % 100:02d}",
        "business_line": BLINE[fy],
        "fiscal_year_ends": {y: ends[y] for y in eps if y in ends},
        "eps_gaap": dict(eps), "eps_normalized": {k: x for k, x in eps.items() if k not in excl}, "eps_sources": dict(src),
        "eps_excluded": excl,
        "revenue_usd_b": rev, "revenue_sources": dict(src), "revenue_label": "sales to customers",
        "diluted_shares_m": shares, "shares_sources": dict(src),
        "shares_note": "average shares outstanding, diluted, millions (each Summary of Operations and Statistical Data; the "
                       "FY2020 10-K's statement of earnings for 2018-2020)" if fy == 2020 else
                       "average shares outstanding, diluted, millions (each Summary of Operations and Statistical Data)",
        "pe_window_start": None,
        "normalization": ("diluted net earnings per share, GAAP, each year from the latest filing that reports it (the Summary of "
                          "Operations and Statistical Data" + ("; the FY2020 10-K reserves Item 6, so 2018-2020 come from its "
                                                                "statement of earnings and the earlier years from the FY2019 "
                                                                "10-K" if fy == 2020 else "") +
                          "); the company's adjusted EPS removes " + NORM_ITEMS[fy] + ", so it is not a figure excluding only "
                          "one-offs and is shown only (the 2008 reading: the NKE FY2007, PFE, BMY, LLY and AMGN rule); FY2017 is "
                          "excluded from the EPS history (a year distorted by the TCJA's provisional tax charge: the AAPL FY2002 "
                          "test), its days out of the P/E window; no other year's listed items reach half its net earnings"),
        "margin_signal_name": "Pre-tax margin change",
        "prev_fy_pretax_margin": round(pre / sales * 100, 2),
        "prev_fy_pretax_margin_note": f"FY{fy % 100:02d} earnings before provision for taxes on income ${pre:,.0f}M / sales "
                                      f"${sales:,.0f}M ({doc})",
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
        "dividend_annual": round(qdiv * 4, 3) if qdiv else None,
        "dividend_note": (f"${qdiv:.3f} a quarter: '{dm.group(0)}' (FY{fy} 10-K)" if qdiv else
                          f"the FY{fy} 10-K states no January dividend declaration (the latest dividend filing stands)"),
        "cash_return_text": f"repurchase of common stock ${-rep:,.0f}M in FY{fy % 100:02d} (FY{fy} 10-K, statement of cash flows)",
        "groups": groups,
        "groups_basis": f"FY{fy % 100:02d} sales to customers by segment (FY{fy} 10-K, the MD&A's segment sales)",
        "why": "; ".join(why),
    }
    out["theme_reads"] = theme_reads(fy)
    if fy == 2020:
        out["why"] += ("; fiscal 2020 was a 53-week year ('For the fiscal year ended January 3, 2021', the cover), as published")
    return out


VINTAGES = [vintage(fy) for fy in TENK]

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 4. Earnings releases: prints and guides
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
PTXT, PTAB = {}, {}
for q, acc, sid, _ in REL:
    ex_t, ex_b = EXH(q)
    PTXT[q] = source(sid, acc, "eightk", ex_t, f"Johnson & Johnson {q} earnings release (8-K, Exhibits " +
                     ("99.15 and 99.2O)" if "15" in ex_t else "99.1 and 99.2)"))
    PTAB[q] = path("eightk", acc, ex_b)

EPS_LABELS = ("Net earnings per share (Diluted)", "Net earnings/(Loss) per share (Basic/Diluted)*",
              "Net earnings/(Loss) per share (Diluted/Basic)**")
SH_LABELS = ("Average shares outstanding (Diluted)", "Average shares outstanding (Basic/Diluted)*",
             "Average shares outstanding (Diluted/Basic)**")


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


# ── the fiscal-year guides, sentences to the Q4 2018 release ──
EPS_G = re.compile(r"[Tt]he Company (?:also )?(?:announced|reaffirmed|updated|increased)(?: its)? adjusted earnings guidance for "
                   r"full-year (20\d\d) (?:of|to a range of) \$(\d+\.\d\d) to \$(\d+\.\d\d) per share")
ADJ_BASIS = "Adjusted earnings guidance excludes the impact of after-tax intangible amortization expense and special items."
SALES_G = re.compile(r"[Tt]he Company (?:announced its (?P<y1>20\d\d) full-year guidance for sales of|(?:increased|updated) its sales "
                     r"guidance for the full-year (?P<y2>20\d\d) to a range of|issued sales guidance for the full-year "
                     r"(?P<y3>20\d\d) in a range of) \$(?P<lo>\d\d\.\d)(?: billion)? to \$(?P<hi>\d\d\.\d) billion"
                     r"(?:,? reflecting expected operational growth in the range of (?P<a1>[\d.]+)% to (?P<b1>[\d.]+)%"
                     r"(?: and expected adjusted operational growth in the range of (?P<aa>[\d.]+)% to (?P<ab>[\d.]+)%)?\."
                     r"|\. This reflects an increase in expected operational growth to a range of (?P<a2>[\d.]+)% to "
                     r"(?P<b2>[\d.]+)%)")
# ── from the Q1 2019 release: the 'FULL YEAR ... GUIDANCE' table (operational sales, estimated reported sales, adjusted EPS) ──
MON = r"(January|April|July|October) (20\d\d)"
PCT = r"(\(?\d+\.\d%\)?)"
SALES_CELL = re.compile(rf"^\$?(\d+\.\d)B?\s*(?:to|-|–)\s*\$?(\d+\.\d)B?\s*{PCT}\s*(?:-|–)\s*{PCT}$")
EPS_CELL = re.compile(r"^\$(\d+\.\d\d)\s*(?:to|-|–)\s*\$(\d+\.\d\d)")
OPS = re.compile(r"Operational (growth was|results declined|results increased|sales declined|sales increased) ([\d.]+)%")
pct_s = lambda r: (f"{r[0]:.1f}%" if r[0] == r[1] else f"{r[0]:.1f}% to {r[1]:.1f}%")
pv_ = lambda s: -float(s.strip("()%")) if s.startswith("(") else float(s.strip("%"))


def guide_table(p, q):
    """The release's guidance table: the latest column (by its month; in Q2 and Q3 2021 the column including the COVID-19 vaccine,
    the total company's sales) of the Operational Sales, Estimated Reported Sales and Adjusted EPS rows, each row quoted."""
    lines = text(p).split("\n")
    g = next(j for j, l in enumerate(lines) if re.fullmatch(r"FULL[ -]YEAR 20\d\d GUIDANCE:", l.strip()))
    hj = next(j for j in range(g, g + 6) if re.search(MON, lines[j]))
    hdr = [c.strip() for c in lines[hj].split("|") if "Billions" not in c and c.strip()]
    quote(p, lines[hj])
    when = lambda h: (int(re.search(MON, h).group(2)), MONTH[re.search(MON, h).group(1).lower()])
    newest = max(when(h) for h in hdr)
    cols = [i for i, h in enumerate(hdr) if when(h) == newest]
    incl = [i for i in cols if "incl. COVID Vx" in hdr[i]]
    ci = incl[0] if incl else cols[0]
    base_ci = next((i for i in cols if "Base Business" in hdr[i]), None)
    eps_hdr = [h for h in hdr if "incl." not in h]          # the EPS row has no column including the vaccine (the same EPS)
    ei = next(i for i, h in enumerate(eps_hdr) if when(h) == newest)

    def rowcells(prefix):
        r = next(l for l in lines[hj:hj + 12] if l.split("|")[0].strip().startswith(prefix))
        quote(p, r)
        return [c.strip() for c in r.split("|")[1:]]
    ops, rep, eps = rowcells("Operational Sales"), rowcells("Estimated Reported Sales"), rowcells("Adjusted EPS (Diluted)")
    assert len(ops) == len(hdr) == len(rep) and len(eps) == len(eps_hdr), (q, hdr, ops, eps)
    so, sr, se = SALES_CELL.match(ops[ci]), SALES_CELL.match(rep[ci]), EPS_CELL.match(eps[ei])
    assert so and sr and se, (q, ops[ci], rep[ci], eps[ei])
    out = {"col": hdr[ci], "ops_usd_b": [float(so.group(1)), float(so.group(2))], "ops_pct": [pv_(so.group(3)), pv_(so.group(4))],
           "rep_usd_b": [float(sr.group(1)), float(sr.group(2))], "rep_pct": [pv_(sr.group(3)), pv_(sr.group(4))],
           "eps_adj": [float(se.group(1)), float(se.group(2))]}
    if base_ci is not None:
        sb = SALES_CELL.match(ops[base_ci])
        out["base"] = {"col": hdr[base_ci], "ops_pct": [pv_(sb.group(3)), pv_(sb.group(4))],
                       "rep_usd_b": [float(x) for x in SALES_CELL.match(rep[base_ci]).group(1, 2)]}
    foot = next(l for l in lines[hj:hj + 16] if l.startswith("4 Non-GAAP financial measure; excludes intangible amortization"))
    out["basis"] = quote(p, foot.strip())
    return out


PRINTS, GUIDES = [], []
prev_cur = {p["q"]: p for p in BASE["prints"] if p["fy"] == 2017}     # the 2017 prints: the year-ago quarters of 2018
prev_cur[4] = next(p for p in BASE["prints"] if p["quarter"] == "Q4 2016")
# ASU 2017-07 (adopted 2018-01-01, retrospectively) moves the non-service cost of pension and other benefits out of cost of products
# sold: the 2018 releases' year-ago columns recast it (and only it), as each release prints them
ASU = {}
for q, acc, sid, nxt in REL:
    pt, pb = PTXT[q], PTAB[q]
    pub, filed = dated(acc)
    t = norm(text(pt))
    q4 = q.startswith("Q4")
    sales = stmt(pb, "Sales to customers", 0)
    cos = stmt(pb, "Cost of products sold", 0)
    pre = stmt(pb, "Earnings before provision for taxes on income", 0)
    eps = stmt(pb, EPS_LABELS, 0)
    eps_adj = stmt(pb, "Net earnings per share (Diluted)", 0, 1 if q != "Q4 2017" else 0, need=False)
    sh = stmt(pb, SH_LABELS, 0)
    assert len(sales) == 5 and len(cos) >= 4 and len(pre) >= 4, (q, sales, cos, pre)
    raw = {"rev_m": sales[0], "rev_prior_m": sales[2], "ps_m": sales[0], "ps_prior_m": sales[2], "cos_m": cos[0],
           "cos_prior_m": cos[2], "pretax_m": pre[0], "pretax_prior_m": pre[2], "diluted_shares_m": sh[0]}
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
    mt = re.search(r"Johnson & Johnson will conduct a conference call with (?:investors|financial analysts)[^.]*?(?:at|on) "
                   r"(\d{1,2}:\d\d a\.m\.,? \(?Eastern (?:Standard |Daylight )?Time\)?)", t)
    if mt:
        quote(pt, mt.group(0))
    pr = {"quarter": q, "fy": int(q[-4:]), "q": int(q[1]), "published": pub, "source": sid,
          "release": dt.datetime.fromisoformat(ALLROWS[acc][1].replace("Z", "+00:00")).astimezone(ET).strftime("%b %d")
          .replace(" 0", " "),
          "release_time": f"8-K accepted {filed}" + (f"; the release states its call at '{mt.group(1)}'" if mt else ""),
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
                       (f"the company's adjusted EPS ${eps_adj[0]:.2f} against ${eps_adj[1]:.2f} (shown only)"
                        if eps_adj else "the release lists no special item in either quarter"))}
    if q == "Q4 2017":
        pr["eps_note"] = (f"GAAP net loss per share ${eps[0]:.2f} (basic and diluted: 'Basic shares are used to calculate loss per "
                          f"share as use of diluted shares when in a loss position would be anti-dilutive.') against "
                          f"${eps[1]:.2f}; the company's adjusted EPS ${eps_adj[0]:.2f} against ${eps_adj[1]:.2f} (shown only)")
        quote(pb, "Basic shares are used to calculate loss per share as use of diluted shares when in a loss position would be "
                  "anti-dilutive.")
    if q == "Q4 2020":
        pr["note"] = ("fiscal 2020's fourth quarter had 14 weeks (fiscal 2020 ended January 3, 2021, the FY2020 10-K's cover), "
                      "as published")
    y0 = prev_cur.get(int(q[1]))     # a year-ago column must equal the year-ago release's own
    if y0 is not None:
        r0 = y0["raw"]
        # (Q3 2020: the year-ago quarter is Q3 2019 as the 8-K of 2019-10-23 restates it, asserted in section 5)
        assert r0["rev_m"] == sales[2] and (q == "Q3 2020" or r0["pretax_m"] == pre[2]), (q, "year-ago quarter", r0, sales, pre)
        assert q == "Q3 2020" or y0["eps_q"] == eps[1], (q, "year-ago EPS as first published")
        if r0["cos_m"] != cos[2]:
            assert pr["fy"] == 2018, (q, "a recast year-ago cost of products sold outside the ASU 2017-07 year")
            ASU[q] = (r0["cos_m"], cos[2])
            pr["note"] = (f"the year-ago cost of products sold is ${cos[2]:,.0f}M as this release prints it, recast for ASU 2017-07 "
                          f"(first published ${r0['cos_m']:,.0f}M; sales and pre-tax earnings unchanged), as published")
        assert (r0["us_m"], r0["intl_m"]) == (usr[1], itr[1]), (q, "year-ago split")
    prev_cur[int(q[1])] = pr
    if q4:          # the release's twelve-month columns extend the history until the 10-K
        ys, yc = stmt(pb, "Sales to customers", 1), stmt(pb, "Cost of products sold", 1)
        yp, ytax = stmt(pb, "Earnings before provision for taxes on income", 1), stmt(pb, "Provision for taxes on income", 1)
        yeps, yadj = stmt(pb, "Net earnings per share (Diluted)", 1), stmt(pb, "Net earnings per share (Diluted)", 1, 1)
        ysh = stmt(pb, "Average shares outstanding (Diluted)", 1)
        ynet = stmt(pb, "Net earnings", 1)
        w2 = ws[1]
        uy = cells(quote(pb, lines[max(j for j in range(w, w2) if lines[j].startswith("U.S. |"))]))
        iy = cells(quote(pb, lines[max(j for j in range(w, w2) if lines[j].startswith("International |"))]))
        wy = cells(quote(pb, lines[w2]))
        assert wy[0] == ys[0] and abs(uy[0] + iy[0] - ys[0]) < 1.5, (q, uy, iy, wy, ys)
        y = pr["fy"]
        pr["fy_actual"] = {
            "fy": y, "fy_label": f"FY{y % 100:02d}", "eps_normalized": yeps[0], "revenue_usd_b": round(ys[0] / 1000, 3),
            "revenue_label": "sales to customers", "diluted_shares_m": ysh[0],
            "normalization_note": f"FY{y % 100:02d} ${yeps[0]:.2f} GAAP diluted EPS from the {q} release (the company's adjusted "
                                  f"EPS, ${yadj[0]:.2f}, also removes {NORM_ITEMS[y]}: not only one-offs, so shown only)",
            "pretax_margin": round(yp[0] / ys[0] * 100, 2),
            "pretax_margin_note": f"FY{y % 100:02d} earnings before provision for taxes on income ${yp[0]:,.0f}M / sales "
                                  f"${ys[0]:,.0f}M ({q} release)",
            "gross_margin": round((ys[0] - yc[0]) / ys[0] * 100, 2), "sales_growth": pct(ys[0], ys[2]),
            "us_pct": pct(uy[0], uy[1]), "intl_pct": pct(iy[0], iy[1]),
            "tax_rate": round(ytax[0] / yp[0], 4),
            "tax_note": f"FY{y % 100:02d} provision for taxes on income ${ytax[0]:,.0f}M / pre-tax ${yp[0]:,.0f}M"}
        # the 10-K that follows reports the same year
        h, v = SUM[y]
        assert (v["total"][0], v["pretax"][0], v["diluted"][0], v["eps"][0], v["net"][0]) == \
               (ys[0], yp[0], ysh[0], yeps[0], ynet[0]), (y, "Q4 vs 10-K")
        net = ynet[0]
        if y == 2017:
            # FY2017: distorted by the provisional tax charge the release states, more than the year's net earnings (the AAPL
            # FY2002 test); reported, but out of the EPS history from the print (the AMGN FY2017 encoding)
            s17 = quote(pt, "Full-year net earnings included after-tax intangible amortization expense of approximately $2.5 "
                            "billion and a charge for after-tax special items of approximately $16.2 billion.")
            s17b = quote(pt, "Included in these special items is a provisional amount of approximately $13.6 billion associated "
                             "with the recent enactment of tax legislation.")
            assert net == 1300.0 and yeps[0] == 0.47 and 13600 > net
            pr["fy_actual"]["eps_normalized"] = None
            pr["fy_actual"]["excluded_note"] = (
                f"reported $0.47 a diluted share: '{s17} {s17b}' The provisional amount alone exceeds the year's ${net:,.0f} "
                f"million of net earnings (the AAPL FY2002 test), and no figure excluding only it is published (the adjusted EPS, "
                f"${yadj[0]:.2f}, also removes {NORM_ITEMS[y]})")
            pr["fy_actual"]["normalization_note"] = ("FY17 is excluded from the EPS history (a year distorted by the provisional "
                                                      "tax charge of the recent tax legislation; Q4 2017 release)")
        else:
            # the special items the release lists for the year are under half its GAAP net earnings (no distorted year)
            if y == 2018:
                sp = 3100.0
                sq = quote(pt, "Full-year net earnings included after-tax intangible amortization expense of approximately $3.9 "
                               "billion and a net charge for after-tax special items of approximately $3.1 billion.")
                how = f"'{sq}'"
            else:
                # the reconciliation of non-GAAP measures: adjusted net earnings less GAAP net earnings (every adjustment, after
                # tax); for 2019 less the after-tax amortization line, for 2020 with it (its table states the amortization before
                # tax only), an upper bound for the special items
                rl = [l for l in lines if l.split("|")[0].strip() in ("Net Earnings - as reported", "Net Earnings, after tax- as reported")]
                al = [l for l in lines if l.split("|")[0].strip() in ("Net Earnings - as adjusted", "Adjusted Net Earnings, after tax")]
                rep_n, adj_n = cells(quote(pb, rl[-1]))[0], cells(quote(pb, al[-1]))[0]
                assert rep_n == net, (y, rep_n, net)
                if y == 2019:
                    k0 = lines.index(rl[-1])        # the full-year table: the first amortization row after its net earnings
                    am = next(l for l in lines[k0:] if l.split("|")[0].strip() == "Intangible asset amortization expense")
                    amort = cells(quote(pb, am))[0]
                    assert amort == 3844.0, amort
                    sp = adj_n - rep_n - amort
                    how = (f"the reconciliation's adjusted net earnings ${adj_n:,.0f}M less GAAP net earnings ${rep_n:,.0f}M less "
                           f"the after-tax intangible amortization expense ${amort:,.0f}M: ${sp:,.0f}M of after-tax special items")
                else:
                    sp = adj_n - rep_n
                    how = (f"the reconciliation's adjusted net earnings ${adj_n:,.0f}M less GAAP net earnings ${rep_n:,.0f}M: "
                           f"${sp:,.0f}M of after-tax adjustments, the intangible amortization expense included (the table "
                           "states it before tax only), an upper bound for the special items")
            assert abs(sp) < 0.5 * net, (y, sp, net)
            pr["fy_actual"]["normalization_note"] += (f"; {how} ({q} release; under half of the year's GAAP net earnings of "
                                                      f"${net:,.0f}M, so the year is not distorted)")
    PRINTS.append(pr)
    # ── the fiscal-year guide in this release ──
    gfy_want = int(q[-4:]) + (1 if q4 else 0)
    if (int(q[-4:]), int(q[1])) <= (2018, 4):
        ge_ = EPS_G.search(t)
        sg = SALES_G.search(t)
        assert ge_ and sg, (q, "guidance sentences")
        gfy = int(ge_.group(1))
        assert gfy == gfy_want == int(sg.group("y1") or sg.group("y2") or sg.group("y3")), (q, gfy)
        aq = quote(pt, ge_.group(0))
        if ADJ_BASIS in t[ge_.end():ge_.end() + 400]:
            aq += f" ... {quote(pt, ADJ_BASIS)}"
        g = {"fy": gfy, "published": pub, "source": sid, "doc": f"{q} release",
             "eps_adj": [float(ge_.group(2)), float(ge_.group(3))], "adj_quote": aq,
             "rev_guide_usd_b": [float(sg.group("lo")), float(sg.group("hi"))], "rev_label": "sales",
             "rev_quote": quote(pt, sg.group(0)),
             "rev_lc_pct": [float(sg.group("a1") or sg.group("a2")), float(sg.group("b1") or sg.group("b2"))]}
        if sg.group("aa"):
            g["note"] = (f"the release also states 'expected adjusted operational growth in the range of {sg.group('aa')}% to "
                         f"{sg.group('ab')}%', which also excludes the net impact of acquisitions and divestitures (shown only; "
                         "the operational growth, excluding currency alone, is the guide, as in 2016-2018)")
    else:
        tb = guide_table(pt, q)
        hm = re.search(r"FULL[ -]YEAR (20\d\d) GUIDANCE:", norm(text(pt)))
        gfy = int(hm.group(1))
        assert gfy == gfy_want, (q, gfy)
        g = {"fy": gfy, "published": pub, "source": sid, "doc": f"{q} release",
             "eps_adj": tb["eps_adj"],
             "adj_quote": (f"Adjusted EPS (Diluted) ${tb['eps_adj'][0]:.2f} to ${tb['eps_adj'][1]:.2f} (the guidance table's "
                           f"'{tb['col']}' column; '{tb['basis']}')"),
             "rev_guide_usd_b": tb["rep_usd_b"], "rev_label": "estimated reported sales",
             "rev_quote": (f"the guidance table's '{tb['col']}' column: Operational Sales ${tb['ops_usd_b'][0]:.1f}-"
                           f"{tb['ops_usd_b'][1]:.1f} billion, {pct_s(tb['ops_pct'])} change vs. prior year; Estimated Reported "
                           f"Sales ${tb['rep_usd_b'][0]:.1f}-{tb['rep_usd_b'][1]:.1f} billion"),
             "rev_lc_pct": tb["ops_pct"]}
        if "base" in tb:
            g["rev_base_business"] = tb["base"]
            g["note"] = (f"the table gives a '{tb['base']['col']}' column (operational sales {pct_s(tb['base']['ops_pct'])}) and a "
                         f"'{tb['col']}' column; the column including the COVID-19 vaccine is the guide, as the vaccine's sales are "
                         "in the sales to customers the prints report (the base business column shown only)")
    GUIDES.append(g)

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 5. The 8-K of 2019-10-23 (after the close): the amended Q3 2019 earnings schedules restate the print from its own date (the JPM,
#    SCHW, NFLX, INTC and ADBE 'restated' encoding): a subsequent-event accrual (an agreement in principle the 8-K's Item 7.01
#    announces) lowers pre-tax earnings and EPS; sales and cost of products sold are unchanged
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
sid, acc, rq = RESTATE_8K
pr8 = source(sid, acc, "eightk", "EX-99.2_*.rows.txt", "Johnson & Johnson 8-K (Items 2.02 and 7.01; amended Q3 2019 earnings "
             "schedules, Exhibit 99.2)")
p8k = path("eightk", acc, "8-K__*.rows.txt")
why8 = quote(p8k, "These schedules have been amended to reflect the information referenced in Item 7.01.")
pub8, _ = dated(acc)
assert pub8 == "2019-10-24"
s8, c8, p8 = stmt(pr8, "Sales to customers", 0), stmt(pr8, "Cost of products sold", 0), \
    stmt(pr8, "Earnings before provision for taxes on income", 0)
e8, sh8 = stmt(pr8, "Net earnings per share (Diluted)", 0), stmt(pr8, "Average shares outstanding (Diluted)", 0)
pq = next(p for p in PRINTS if p["quarter"] == rq)
r = pq["raw"]
assert (s8[0], s8[2], c8[0], c8[2], p8[2], sh8[0]) == (r["rev_m"], r["rev_prior_m"], r["cos_m"], r["cos_prior_m"],
                                                        r["pretax_prior_m"], r["diluted_shares_m"]) and e8[1] == pq["eps_q_prior"]
assert (p8[0], e8[0]) == (1647.0, 0.66) and (r["pretax_m"], pq["eps_q"]) == (5647.0, 1.81)
tm = p8[0] / s8[0] * 100
tm0 = r["pretax_prior_m"] / r["rev_prior_m"] * 100
pq["restated"] = {"published": pub8, "source": sid, "sources": [sid], "raw": {"pretax_m": p8[0]}, "eps_q": e8[0],
                  "pretax_margin": round(tm, 2), "pretax_margin_bp": round((tm - tm0) * 100, 1),
                  "note": (f"restated by the 8-K of {pub8} (Items 2.02 and 7.01): '{why8}' (a subsequent-event accrual, an "
                           f"agreement in principle the 8-K's Item 7.01 announces); pre-tax earnings ${p8[0]:,.0f}M (first "
                           f"published ${r['pretax_m']:,.0f}M), GAAP diluted EPS ${e8[0]:.2f} (first published "
                           f"${pq['eps_q']:.2f}); sales and cost of products sold unchanged")}
SOURCES[sid]["supports"] = (f"Q3 2019 restated: earnings before provision for taxes on income ${p8[0]:,.0f}M, GAAP diluted EPS "
                            f"${e8[0]:.2f} (the amended schedules)")
# the Q3 2020 release's year-ago column is the restated quarter (asserted against the restated figures)
q320 = next(p for p in PRINTS if p["quarter"] == "Q3 2020")
assert q320["raw"]["pretax_prior_m"] == p8[0] and q320["eps_q_prior"] == e8[0]

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 6. Dividends: each April increase, from the first filing that states it
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
DIVIDENDS = []
for sid, acc, sub, pat, old, new in DIV:
    pub, _ = dated(acc)
    if sid in SOURCES:          # the Q1 2020 release: already a source (its print)
        p = path(sub, acc, pat)
    else:
        p = source(sid, acc, sub, pat, "Johnson & Johnson 8-K (annual meeting; dividend increase, Exhibit 99.1)" if sub == "eightk"
                   else "Johnson & Johnson Q1 2021 10-Q (the dividend declared on April 20, 2021)")
    tt = norm(text(p))
    if old is not None:
        m = re.search(r"increase in the quarterly dividend rate, from \$(\d\.\d\d) per share to \$(\d\.\d\d) per share", tt)
        assert m and (float(m.group(1)), float(m.group(2))) == (old, new), (sid, m)
    else:
        m = re.search(r"On April 20, 2021, the Board of Directors declared a regular cash dividend of \$(1\.06) per share", tt)
        assert m and float(m.group(1)) == new, sid
    quote(p, m.group(0))
    doc = (f"the {next(q for q, a, s, _ in REL if a == acc)} release" if sid in [s for _, _, s, _ in REL] else
           f"8-K of {pub}, Exhibit 99.1" if sub == "eightk" else f"Q1 2021 10-Q of {pub}")
    DIVIDENDS.append({"published": pub, "source": sid, "quarterly": new,
                      "note": f"${new:.3f} a quarter: '{m.group(0)}' ({doc}, the first filing that states the rate)"})
    if sid not in [s for _, _, s, _ in REL]:
        SOURCES[sid]["supports"] = f"the quarterly dividend rate ${new:.3f} (the April increase, first stated here)"

for pr in PRINTS:
    r = pr["raw"]
    SOURCES[pr["source"]]["supports"] = (
        f"{pr['quarter']}: condensed consolidated statement of earnings (sales to customers ${r['rev_m']:,.0f}M vs "
        f"${r['rev_prior_m']:,.0f}M, cost of products sold ${r['cos_m']:,.0f}M, earnings before provision for taxes on income "
        f"${r['pretax_m']:,.0f}M, GAAP diluted EPS ${pr['eps_q']:.2f}), supplementary sales data (U.S., international, "
        f"worldwide operational growth {pr['lc_pct']:+.1f}%)")
for g in GUIDES:
    SOURCES[g["source"]]["supports"] += (f"; FY{g['fy']} guide: adjusted EPS ${g['eps_adj'][0]:.2f}-{g['eps_adj'][1]:.2f}, "
                                         f"{g['rev_label']} ${g['rev_guide_usd_b'][0]:.1f}-{g['rev_guide_usd_b'][1]:.1f} billion, "
                                         f"operational growth {pct_s(g['rev_lc_pct'])}")
SOURCES["JJ92"]["supports"] += "; the quarterly dividend rate $1.010 (the April increase, first stated here)"
GUIDES.sort(key=lambda g: g["published"])

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 7. The extended fact sheet: the base, unchanged, and the 2018-2021 facts appended
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
F = copy.deepcopy(BASE)
assert not set(SOURCES) & set(F["sources"])
F["sources"] = dict(sorted({**F["sources"], **SOURCES}.items(), key=lambda kv: int(kv[0][2:])))
pubs = [F["sources"][k]["published"] for k in F["sources"] if int(k[2:]) >= 77]
assert pubs == sorted(pubs), "JJ77-JJ100 are numbered in order of publication"
assert sorted(SOURCES, key=lambda k: int(k[2:])) == [f"JJ{i}" for i in range(77, 101)]
cal = F["fiscal_calendar"]
F["fiscal_calendar"] = {**cal, "fy_ends": dict(sorted({**cal["fy_ends"], **FY_ENDS}.items())),
                        "fy_end_sources": dict(sorted({**cal["fy_end_sources"], **FY_END_SRC}.items()))}
F["history_vintages"] += VINTAGES
F["prints"] += PRINTS
F["guides"] += GUIDES
F["dividends"] += DIVIDENDS
DOC = ("2018-2021 (gen_jnj_1821.py, appended to the 2008-2017 sheet, every earlier fact unchanged): the FY2017-FY2020 10-Ks "
       "(JJ78, JJ84, JJ91, JJ96; the FY2020 10-K reserves Item 6, so 2018-2020 come from its statement of earnings and segment "
       "note; fiscal 2020 a 53-week year), the sixteen earnings releases of Q4 2017 to Q3 2021, the 8-K of 2019-10-23 restating "
       "the Q3 2019 print ('restated', JJ89) and the April dividend filings (two 8-Ks, the Q1 2020 release and the Q1 2021 "
       "10-Q). EPS stays GAAP, and FY2017 ($0.47) is excluded as distorted by the provisional tax charge of the TCJA ('eps_excluded' "
       "in each vintage, the Q4 2017 print's fy_actual with eps_normalized None and an excluded_note). Every EPS guide is adjusted "
       "(intangible amortization and special items out), shown only; the sales guides are sentences to the Q4 2018 release and "
       "the guidance table from the Q1 2019 release (the estimated reported sales range, with the operational sales growth as "
       "'rev_lc_pct'; in Q2 and Q3 2021 the column including the COVID-19 vaccine, the base business column kept as "
       "'rev_base_business'). The FY2018 and FY2019 10-Ks state no January dividend ('dividend_annual' None). Each vintage's "
       "'theme_reads' records CLOUD, ECOMMERCE, STREAMING, ENERGY_TRANSITION, EV and CRYPTO on that 10-K's own words.")
F = {"_doc": F["_doc"], "_doc_2010_2013": F["_doc_2010_2013"], "_doc_2014_2017": F["_doc_2014_2017"], "_doc_2018_2021": DOC,
     **{k: v for k, v in F.items() if k not in ("_doc", "_doc_2010_2013", "_doc_2014_2017")}}
for k in ("rule_t", "splits", "distributions", "events", "company_names", "price_basis", "ticker"):
    assert F[k] == BASE0[k], k
for k in ("history_vintages", "prints", "guides", "dividends"):
    assert F[k][:len(BASE0[k])] == BASE0[k], k
for k, v in BASE0["sources"].items():
    assert F["sources"][k] == v, k

out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(D, "checklist_jnj_1821.json"), "w", encoding="utf-8") as fh:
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
      f"{os.path.join(D, 'checklist_jnj_1821.json')}")
