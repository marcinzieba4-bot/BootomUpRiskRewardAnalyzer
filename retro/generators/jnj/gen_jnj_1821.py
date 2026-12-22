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
only appends (JJ77-JJ100, numbered in order of publication), apart from one new field on the base: none (the Q3 2019 revision is a
'restated' entry on that 2019 print). As in the earlier generators every raw figure is read from its own labelled row (a release's
condensed consolidated statement of earnings and supplementary sales data; a 10-K's eleven-year Summary of Operations and Statistical
Data (Item 6, FY2017-FY2019), statements of earnings and cash flows, balance sheet and segment note; the FY2020 10-K reserves Item 6,
so its three statement years), every rate is computed, every quoted sentence is asserted word for word in its own filing, and
DIR/checklist_jnj_1821.json is written for retro/tools/verbatim.py. Each source's date comes from EDGAR's acceptance time (UTC,
converted to ET): accepted at or after 16:00 ET, the next trading day; before 09:30 ET, that day, before the open; during the
session, that day. Only filings accepted on or before 2021-12-31 are read. --check compares the output with the committed fact sheet.

Later ranges extend this file the same way (a gen_jnj_2226.py appending to it), keeping every source id given here.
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
    for p in BASE["prints"]:
        p.pop("restated", None)
    cal = BASE["fiscal_calendar"]
    keep = [y for y in cal["fy_ends"] if int(cal["fy_end_sources"][y][2:]) <= 76]
    BASE["fiscal_calendar"] = {**cal, "fy_ends": {y: cal["fy_ends"][y] for y in keep},
                               "fy_end_sources": {y: cal["fy_end_sources"][y] for y in keep}}
BASE0 = copy.deepcopy(BASE)
assert all(x["published"] < "2018-01-01" for k in ("history_vintages", "prints", "guides", "dividends") for x in BASE[k])
assert list(BASE["sources"]) == [f"JJ{i}" for i in range(1, 77)], "the 2008-2017 base holds JJ1-JJ76"
assert max(BASE["fiscal_calendar"]["fy_ends"]) == "2016"
assert "_doc_2014_2017" in BASE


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


# ══════════════════════════════════════════════════════════════════════════════════════
# 0. The sources of 2018-2021, numbered in order of publication (JJ77-JJ100)
# ══════════════════════════════════════════════════════════════════════════════════════
TENK = {   # fiscal year -> (source id, accession, main document); no Exhibit 13 is filed: the financial section is the 10-K itself
    2017: ("JJ78", "0000200406-18-000005", "10-K__form10-k20171231.rows.txt"),
    2018: ("JJ84", "0000200406-19-000009", "10-K__form10-k20181230.rows.txt"),
    2019: ("JJ91", "0000200406-20-000010", "10-K__form10-k20191229.rows.txt"),
    2020: ("JJ96", "0000200406-21-000008", "10-K__jnj-20210103.rows.txt")}
SUM_YEARS = (2017, 2018, 2019)          # the 10-Ks with an eleven-year Summary (the FY2020 10-K: "Item 6. Reserved")
REL = [  # quarter, accession, source id, text exhibit, table exhibit, next print
    ("Q4 2017", "0000200406-18-000003", "JJ77", "EX-99.15*", "EX-99.2O*", "Q1 2018 print (mid-April)"),
    ("Q1 2018", "0000200406-18-000015", "JJ79", "EX-99.15*", "EX-99.2O*", "Q2 2018 print (mid-July)"),
    ("Q2 2018", "0000200406-18-000039", "JJ81", "EX-99.15*", "EX-99.2O*", "Q3 2018 print (mid-October)"),
    ("Q3 2018", "0000200406-18-000049", "JJ82", "EX-99.15*", "EX-99.2O*", "Q4 2018 print (late January)"),
    ("Q4 2018", "0000200406-19-000004", "JJ83", "EX-99.15*", "EX-99.2O*", "Q1 2019 print (mid-April)"),
    ("Q1 2019", "0000200406-19-000025", "JJ85", "EX-99.15*", "EX-99.2O*", "Q2 2019 print (mid-July)"),
    ("Q2 2019", "0000200406-19-000049", "JJ87", "EX-99.15*", "EX-99.2O*", "Q3 2019 print (mid-October)"),
    ("Q3 2019", "0000200406-19-000061", "JJ88", "EX-99.1__*", "EX-99.2__*", "Q4 2019 print (late January)"),
    ("Q4 2019", "0000200406-20-000004", "JJ90", "EX-99.1__*", "EX-99.2__*", "Q1 2020 print (mid-April)"),
    ("Q1 2020", "0000200406-20-000026", "JJ92", "EX-99.1__*", "EX-99.2__*", "Q2 2020 print (mid-July)"),
    ("Q2 2020", "0000200406-20-000047", "JJ93", "EX-99.1__*", "EX-99.2__*", "Q3 2020 print (mid-October)"),
    ("Q3 2020", "0000200406-20-000054", "JJ94", "EX-99.1__*", "EX-99.2__*", "Q4 2020 print (late January)"),
    ("Q4 2020", "0000200406-21-000006", "JJ95", "EX-99.1__*", "EX-99.2__*", "Q1 2021 print (mid-April)"),
    ("Q1 2021", "0000200406-21-000024", "JJ97", "EX-99.1__*", "EX-99.2__*", "Q2 2021 print (mid-July)"),
    ("Q2 2021", "0000200406-21-000053", "JJ99", "EX-99.1__*", "EX-99.2__*", "Q3 2021 print (mid-October)"),
    ("Q3 2021", "0000200406-21-000067", "JJ100", "EX-99.1__*", "EX-99.2__*", "Q4 2021 print (late January)"),
]
# the April dividend increases: 2018 and 2019 first stated in an 8-K's Exhibit 99.1 (after the close), 2020 in the Q1 2020 release
# (before the open), 2021 in the Q1 2021 10-Q (after the close; neither the Q1 2021 release nor the 8-K of 2021-04-26 states it)
DIV = [("JJ80", "0000200406-18-000017", "eightk", "EX-99.1*.rows.txt", 0.84, 0.90),
       ("JJ86", "0000200406-19-000028", "eightk", "EX-99.1*.rows.txt", 0.90, 0.95)]
DIV_REL = ("JJ92", "Q1 2020", 0.95, 1.01)
DIV_10Q = ("JJ98", "0000200406-21-000036", "tenq", "10-Q__*.rows.txt", 1.06)
# the 8-K of 2019-10-23 (Items 2.02 and 7.01, after the close): the Q3 2019 earnings schedules amended for the opioid litigation
# agreement in principle; it restates the Q3 2019 print from its date
REVISION = ("JJ89", "0000200406-19-000063", "Q3 2019")

# ══════════════════════════════════════════════════════════════════════════════════════
# 1. The fiscal calendar: each 10-K's cover states its own year's end (FY2020 is a 53-week year, ending 2021-01-03)
# ══════════════════════════════════════════════════════════════════════════════════════
P10K, FY_ENDS, FY_END_SRC = {}, {}, {}
for fy, (sid, acc, main) in TENK.items():
    P10K[fy] = source(sid, acc, "tenk", main, f"Johnson & Johnson FY{fy} 10-K " +
                      ("(Item 6, Selected Financial Data, and Item 8, the financial statements; no Exhibit 13 is filed)"
                       if fy in SUM_YEARS else "(Item 6 reserved; Item 8, the financial statements)"),
                      "cover (fiscal year end), Item 1 (General, Patents); " +
                      ("Item 6: Summary of Operations and Statistical Data; " if fy in SUM_YEARS else "") +
                      "statements of earnings and cash flows, balance sheet, segment note, dividend declaration")
    t = norm(text(P10K[fy]))
    m = re.search(r"(?i)for the fiscal year ended ([A-Za-z]+) (\d{1,2}), ?(\d{4})", t)
    assert m, (fy, "cover")
    quote(P10K[fy], m.group(0))
    end = dt.date(int(m.group(3)), MONTH[m.group(1).lower()], int(m.group(2)))
    assert abs((end - dt.date(fy, 12, 31)).days) <= 6 and end.weekday() == 6, (fy, end, "the Sunday nearest December 31")
    FY_ENDS[str(fy)], FY_END_SRC[str(fy)] = end.isoformat(), sid
assert FY_ENDS["2020"] == "2021-01-03"    # a 53-week year

# ══════════════════════════════════════════════════════════════════════════════════════
# 2. The eleven-year Summary of Operations and Statistical Data (Item 6) of the FY2017-FY2019 10-Ks
# ══════════════════════════════════════════════════════════════════════════════════════
LABELS = {
    "us": ("Sales to customers — U.S.",), "intl": ("Sales to customers — International",),
    "total": ("Total sales",), "cos": ("Cost of products sold",),
    "iprd": ("In-process research and development",), "restr": ("Restructuring",),
    "pretax": ("Earnings before provision for taxes on income",), "tax": ("Provision for taxes on income",),
    "net": ("Net earnings attributable to Johnson & Johnson",),
    "eps": ("Diluted net earnings per share of common stock (1)",),
    "close": ("Market price per share (year-end close)",),
    "diluted": ("— diluted",)}


def summary(fy):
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
        v = [0.0 if x is None else x for x in v]
        assert len(v) == 11, (fy, key, v)
        out[key] = v
    for j in range(11):
        assert abs(out["us"][j] + out["intl"][j] - out["total"][j]) < 1.5, (fy, hdr[j])
        nci = 339.0 if hdr[j] == 2012 else 0.0
        assert abs(out["pretax"][j] - out["tax"][j] + nci - out["net"][j]) < 1.5, (fy, hdr[j])
    return hdr, out


SUM = {fy: summary(fy) for fy in SUM_YEARS}
B = BASE["history_vintages"][-1]          # the FY2016 vintage
for fy, (h, v) in SUM.items():
    for j, y in enumerate(h):
        if str(y) in B["eps_normalized"]:
            assert (v["eps"][j], round(v["total"][j] / 1000, 3), v["diluted"][j]) == \
                   (B["eps_normalized"][str(y)], B["revenue_usd_b"][str(y)], B["diluted_shares_m"][str(y)]), (fy, y)
for a in SUM_YEARS:
    for b in SUM_YEARS:
        if a < b:
            ha, va = SUM[a]
            hb, vb = SUM[b]
            for key in ("total", "us", "eps", "diluted", "pretax"):
                for y in set(ha) & set(hb):
                    assert va[key][ha.index(y)] == vb[key][hb.index(y)], (key, y, a, b)
for fy, (h, v) in SUM.items():          # Yahoo's close is the price as traded (no split after 2001)
    last = max(d for d in CLOSE if d <= FY_ENDS[str(fy)])
    assert abs(CLOSE[last] - v["close"][0]) < 0.01, (fy, last, CLOSE[last])


def fy2020_statements():
    """The FY2020 10-K's three statement years (2020, 2019, 2018): the statement of earnings, the diluted EPS and shares rows under
    their headings, and the segment note's WORLDWIDE U.S. and international rows."""
    p = P10K[2020]
    lines = text(p).split("\n")
    i = next(j for j, l in enumerate(lines) if l.split("|")[0].strip() == "Sales to customers" and len(cells(l)) == 3)
    blk = lines[i:i + 22]
    get = lambda lab: cells(quote(p, next(l for l in blk if l.split("|")[0].strip().startswith(lab))))
    out = {"total": get("Sales to customers"), "cos": get("Cost of products sold"),
           "iprd": get("In-process research and development"), "restr": get("Restructuring"),
           "pretax": get("Earnings before provision for taxes on income"), "tax": get("Provision for taxes on income"),
           "net": get("Net earnings")}
    e = next(j for j, l in enumerate(blk) if l.startswith("Net earnings per share (Notes"))
    s = next(j for j, l in enumerate(blk) if l.startswith("Average shares outstanding (Notes"))
    out["eps"] = cells(quote(p, next(l for l in blk[e:e + 3] if l.startswith("Diluted |"))))
    out["diluted"] = cells(quote(p, next(l for l in blk[s:s + 3] if l.startswith("Diluted |"))))
    w = next(j for j, l in enumerate(lines) if l.strip() == "WORLDWIDE")
    out["us"] = cells(quote(p, lines[w + 1]))[:3]
    out["intl"] = cells(quote(p, lines[w + 2]))[:3]
    wt = cells(quote(p, lines[w + 3]))[:3]
    assert lines[w + 1].startswith("U.S. |") and lines[w + 2].startswith("International |") and wt == out["total"]
    for j in range(3):
        assert abs(out["us"][j] + out["intl"][j] - out["total"][j]) < 1.5
        assert abs(out["pretax"][j] - out["tax"][j] - out["net"][j]) < 1.5
    return [2020, 2019, 2018], out


ST20 = fy2020_statements()
h19, v19 = SUM[2019]
for j, y in enumerate(ST20[0][1:], 1):       # the FY2020 10-K's 2019 and 2018 equal the FY2019 Summary's
    k = h19.index(y)
    for key in ("total", "us", "pretax", "eps", "diluted", "net"):
        assert ST20[1][key][j] == v19[key][k], (key, y)
last = max(d for d in CLOSE if d <= FY_ENDS["2020"])
assert last == "2020-12-31"

# ══════════════════════════════════════════════════════════════════════════════════════
# 3. History vintages: the FY2017-FY2020 10-Ks (the ten fiscal years to the latest one, each from the latest filing)
# ══════════════════════════════════════════════════════════════════════════════════════


def stmt3(fy, lab):
    lines = text(P10K[fy]).split("\n")
    i0 = next(j for j, l in enumerate(lines) if l.split("|")[0].strip() == "Net cash flows from operating activities"
              and len(cells(l)) >= 3)
    r = next(l for l in lines[i0:] if l.split("|")[0].strip() == lab and len(cells(l)) >= 3)
    quote(P10K[fy], r)
    return cells(r)[:3]


def segments(fy):
    """The segment note's sales to customers by segment (current and prior year): the FY2017 10-K's 'Consumer —' blocks and
    'Worldwide total', or from the FY2018 10-K the franchise table's 'TOTAL CONSUMER' (then 'TOTAL CONSUMER HEALTH'),
    'TOTAL PHARMACEUTICAL' and 'TOTAL MEDICAL DEVICES' blocks and the 'WORLDWIDE' block."""
    p = P10K[fy]
    lines = text(p).split("\n")
    out = []
    if fy == 2017:
        i = next(j for j, l in enumerate(lines) if l.startswith("Worldwide total |"))
        blk = lines[i - 16:i + 1]
        for name in ("Consumer", "Pharmaceutical", "Medical Devices"):
            k = next(j for j, l in enumerate(blk) if l.startswith(f"{name} —"))
            k2 = next(j for j in range(k, len(blk)) if blk[j].startswith("Total |"))
            out.append((name, cells(quote(p, blk[k2]))))
        wt = cells(quote(p, blk[-1]))
    else:
        cons = "TOTAL CONSUMER HEALTH" if fy >= 2020 else "TOTAL CONSUMER"
        names = {cons: "Consumer Health" if fy >= 2020 else "Consumer", "TOTAL PHARMACEUTICAL": "Pharmaceutical",
                 "TOTAL MEDICAL DEVICES": "Medical Devices"}
        for head, name in names.items():
            k = next(j for j, l in enumerate(lines) if l.strip() == head)
            assert lines[k + 3].startswith("Worldwide |"), (fy, head)
            out.append((name, cells(quote(p, lines[k + 3]))[:3]))
        w = next(j for j, l in enumerate(lines) if l.strip() == "WORLDWIDE")
        wt = cells(quote(p, lines[w + 3]))[:3]
    for j in range(2):
        assert abs(sum(v[j] for _, v in out) - wt[j]) < 1.5, (fy, "segments add to the worldwide total")
    return out, wt


WHY = {
    2017: [r"Johnson & Johnson and its subsidiaries \(the Company\) have approximately 134,000 employees worldwide engaged in the "
           r"research and development, manufacture and sale of a broad range of products in the health care field\.",
           r"This Committee oversees and coordinates the activities of the Company's three business segments: Consumer, "
           r"Pharmaceutical and Medical Devices\.",
           r"Sales of the Company’s largest product, REMICADE® \(infliximab\), accounted for approximately 8\.3% of the "
           r"Company's total net trade sales for fiscal 2017\.",
           r"In the United States, a biosimilar version of REMICADE® was introduced in 2016, and additional competitors continue "
           r"to enter the market\."],
    2018: [r"Johnson & Johnson and its subsidiaries \(the Company\) have approximately 135,100 employees worldwide engaged in the "
           r"research and development, manufacture and sale of a broad range of products in the health care field\.",
           r"This Committee oversees and coordinates the activities of the Company's three business segments: Consumer, "
           r"Pharmaceutical and Medical Devices\.",
           r"Sales of the Company’s 2nd largest product, STELARA® \(ustekinumab\), accounted for approximately 6\.3% of the "
           r"Company's total revenues for fiscal 2018\.",
           r"The Company also markets REMICADE® \(infliximab\) in the immunology market which is the Company’s largest product\."],
    2019: [r"Johnson & Johnson and its subsidiaries \(the Company\) have approximately 132,200 employees worldwide engaged in the "
           r"research and development, manufacture and sale of a broad range of products in the health care field\.",
           r"This Committee oversees and coordinates the activities of the Company's three business segments: Consumer, "
           r"Pharmaceutical and Medical Devices\.",
           r"Sales of the Company’s largest product, STELARA® \(ustekinumab\), accounted for approximately 7\.8% of the "
           r"Company's total revenues for fiscal 2019\.",
           r"The Company also markets REMICADE® \(infliximab\) in the immunology market which is the Company’s 2nd largest "
           r"product\."],
    2020: [r"Johnson & Johnson and its subsidiaries \(the Company\) have approximately 134,500 employees worldwide engaged in the "
           r"research and development, manufacture and sale of a broad range of products in the health care field\.",
           r"This Committee oversees and coordinates the activities of the Company's three business segments: Consumer Health "
           r"\(previously referred to as Consumer\), Pharmaceutical and Medical Devices\.",
           r"Sales of the Company’s largest product, STELARA® \(ustekinumab\), accounted for approximately 9\.3% of the "
           r"Company's total revenues for fiscal 2020\."]}
# the January dividend declaration each 10-K states (the FY2018 and FY2019 10-Ks state none: the vintage takes the latest rate
# declared before it, from the April 8-K that first stated it)
DIV_10K = {2017: r"On January 2, 2018, the Board of Directors declared a regular quarterly cash dividend of \$0\.84 per share",
           2020: r"On January 4, 2021, the Board of Directors declared a regular cash dividend of \$1\.01 per share"}
# the AAPL FY2002 test and its mirror on each year's items the Q4 release lists, after tax: FY2017's provisional tax charge
# alone exceeds its GAAP net earnings, so FY2017 is distorted and excluded (no published figure excludes only one-offs: the
# company's adjusted figure also removes the recurring after-tax intangible amortization expense); 2018-2020 pass
SPECIAL_TEXT = {
    2017: r"Full-year net earnings included after-tax intangible amortization expense of approximately \$2\.5 billion and a charge "
          r"for after-tax special items of approximately \$16\.2 billion\. Included in these special items is a provisional "
          r"amount of approximately \$13\.6 billion associated with the recent enactment of tax legislation",
    2018: r"Full-year net earnings included after-tax intangible amortization expense of approximately \$3\.9 billion and a net "
          r"charge for after-tax special items of approximately \$3\.1 billion\."}
NORM_ITEMS = ("the after-tax intangible amortization expense (every year), in-process research and development charges and the "
              "litigation items (in every year from 2008), besides restructuring and other items")
EXCL17 = ("FY2017 ($0.47 GAAP) is excluded as a distorted year (the AAPL FY2002 test): its Q4 release lists 'a provisional amount "
          "of approximately $13.6 billion associated with the recent enactment of tax legislation' among its after-tax special "
          "items, more than the year's $1,300M of GAAP net earnings, and no filing publishes a figure excluding only one-offs (the "
          "company's adjusted $7.30 also removes the recurring after-tax intangible amortization expense); its own days leave the "
          "P/E window (the NKE FY2018 and AMGN FY2017 encoding)")
THEME_WORDS = ("cloud", "e-commerce", "ecommerce", "online", "streaming", "greenhouse", "climate change", "fossil", "oil and gas",
               "electric vehicle", "crypto", "blockchain", "bitcoin", "digital currenc")
THEME_SEEN = {2017: (), 2018: (), 2019: ("online",), 2020: ("ecommerce", "online", "greenhouse", "climate change")}


def theme_reads(fy):
    """Each live theme of 2012-2021 read on the vintage 10-K's own words: CLOUD, ECOMMERCE, STREAMING, ENERGY_TRANSITION, EV and
    CRYPTO, each out of scope for a health care products company; the words present and absent asserted."""
    p = P10K[fy]
    low = norm(text(p)).lower()
    what = f"the FY{fy} 10-K"
    for w in THEME_WORDS:
        assert (w in low) == (w in THEME_SEEN[fy]), (fy, w)
    if fy == 2019:
        eq = quote(p, "These products are marketed to the general public and sold online and to retail outlets and distributors "
                      "throughout the world.")
        ec = (f", and its one 'online' is Johnson & Johnson's own channel: '{eq}' (Item 1, the Consumer segment)")
    elif fy == 2020:
        eq = quote(p, "These products are marketed to the general public and sold online (eCommerce) and to retail outlets and "
                      "distributors throughout the world.")
        ec = (f"; its 'eCommerce' is Johnson & Johnson's own channel: '{eq}' (Item 1, the Consumer Health segment)")
    else:
        ec = f", and {what} does not contain the words 'e-commerce' or 'online'"
    cq = quote(p, "Changes to global climate, extreme weather and natural disasters that could affect demand for the Company's "
                  "products and services")
    if fy == 2020:
        gq = quote(p, "Climate change resulting from increased concentrations of carbon dioxide and other greenhouse gases in the "
                      "atmosphere could present risks to our operations")
        en = (f"; its climate words are risks to the business itself: '{gq}' (Item 1A) and '{cq}' (the cautionary statement); "
              "it holds no reserves or refinery")
    else:
        en = (f"; {what} does not contain 'greenhouse', 'climate change', 'fossil' or 'oil and gas', and its words on climate "
              f"are a physical risk of the business, '{cq}' (the cautionary statement)")
    return {
        "CLOUD": {"in_scope": False, "acknowledged": False,
                  "reading": ("out of scope: its scope (on-premise hardware, storage, legacy databases and data-center "
                              f"outsourcing) names no health care products business, and {what} does not contain the word "
                              "'cloud'")},
        "ECOMMERCE": {"in_scope": False, "acknowledged": False,
                      "reading": ("out of scope: its scope (physical retail, malls, grocery, distribution) names the retailers "
                                  "and distributors a maker of health care products sells through, not the maker (the PG "
                                  f"channel reading){ec}")},
        "STREAMING": {"in_scope": False, "acknowledged": False,
                      "reading": ("out of scope: its scope (linear TV networks and pay-TV bundles) names no health care "
                                  f"products business, and {what} does not contain the word 'streaming'")},
        "ENERGY_TRANSITION": {"in_scope": False, "acknowledged": False,
                              "reading": ("out of scope: its scope (oil, gas and coal reserves and refining) names no health "
                                          "care products business, which holds no reserves or refinery" + en)},
        "EV": {"in_scope": False, "acknowledged": False,
               "reading": ("out of scope: its scope (ICE powertrains, auto parts suppliers and fuel retail) names no health care "
                           f"products business, and {what} does not contain the words 'electric vehicle'")},
        "CRYPTO": {"in_scope": False, "acknowledged": False,
                   "reading": ("out of scope: its scope (payments networks, banks, exchanges, remittance) names no health care "
                               f"products business, and {what} does not contain 'crypto', 'blockchain', 'bitcoin' or 'digital "
                               "currency'")}}


VINTAGES = []


def vintage(fy, divs_before):
    p = P10K[fy]
    sid = TENK[fy][0]
    prev = VINTAGES[-1] if VINTAGES else BASE["history_vintages"][-1]
    if fy in SUM_YEARS:
        h, v = SUM[fy]
        src_of = {y: sid for y in h}
    else:
        h, v = ST20
        src_of = {y: sid for y in h}
    eps, rev, shares, src, excl = {}, {}, {}, {}, {}
    for y in range(fy - 9, fy + 1):          # each year from the latest filing public by then (ten years to the latest)
        if y in h:
            j = h.index(y)
            e, r, s, sr = v["eps"][j], round(v["total"][j] / 1000, 3), v["diluted"][j], sid
        else:                                  # carried from the latest earlier vintage that reports it
            e = prev["eps_gaap"][str(y)]
            r, s, sr = prev["revenue_usd_b"][str(y)], prev["diluted_shares_m"][str(y)], prev["eps_sources"][str(y)]
        if y == 2017:
            excl[str(y)] = EXCL17
        else:
            eps[str(y)] = e
        rev[str(y)], shares[str(y)], src[str(y)] = r, s, sr
    eps_gaap = {**eps, **({"2017": 0.47} if "2017" in excl else {})}
    eps_gaap = {k: eps_gaap[k] for k in sorted(eps_gaap)}
    j0 = h.index(fy)
    for j, y in enumerate(h[:10]):          # no other year meets the test on the items its statement lists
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
    segs, wt = segments(fy)
    assert wt[0] == sales, (fy, "segment total equals total sales")
    t = norm(text(p))
    why = []
    for pat in WHY[fy]:
        m = re.search(pat, t)
        assert m, (fy, pat)
        why.append(f"'{quote(p, m.group(0))}' (FY{fy} 10-K)")
    if fy in DIV_10K:
        dm = re.search(DIV_10K[fy], t)
        assert dm, fy
        quote(p, dm.group(0))
        qdiv = float(re.search(r"\$([\d.]+) per share", dm.group(0)).group(1))
        dnote = f"${qdiv:.3f} a quarter: '{dm.group(0)}' (FY{fy} 10-K)"
    else:
        assert "declared a regular" not in t, (fy, "no January declaration in this 10-K")
        d = divs_before[-1]
        qdiv = d["quarterly"]
        dnote = (f"${qdiv:.3f} a quarter: the FY{fy} 10-K states no January declaration, so the latest rate declared before it "
                 f"({d['source']}, {d['published']})")
    groups = sorted(([n, round(s[0] / 1000, 3), pct(s[0], s[1])] for n, s in segs), key=lambda g: -g[1])
    ends = {**BASE["fiscal_calendar"]["fy_ends"], **FY_ENDS}
    item6 = (f"the Summary of Operations and Statistical Data, Item 6" if fy in SUM_YEARS else
             "the statements of earnings of the FY2020 10-K, which reserves Item 6 (2018-2020), the earlier years carried from "
             "the FY2019 Summary")
    out = {
        "published": SOURCES[sid]["published"],
        "sources": sorted(set(src.values()) | {sid}, key=lambda s: int(s[2:])),
        "company": "Johnson & Johnson", "exchange": "NYSE", "fy_label": f"FY{fy % 100:02d}",
        "business_line": ("health care products: consumer, pharmaceutical, and medical devices and diagnostics (three business "
                          "segments)"),
        "fiscal_year_ends": {y: ends[y] for y in rev if y in ends},
        "eps_gaap": eps_gaap, "eps_normalized": dict(eps), "eps_sources": dict(src),
        "revenue_usd_b": rev, "revenue_sources": dict(src), "revenue_label": "sales to customers",
        "diluted_shares_m": shares, "shares_sources": dict(src),
        "shares_note": "average shares outstanding, diluted, millions (each Summary of Operations and Statistical Data; the "
                       "FY2020 10-K's statement of earnings)",
        "pe_window_start": None,
        "normalization": (f"diluted net earnings per share, GAAP, each year from the latest filing that reports it ({item6}); the "
                          f"company's EPS 'excluding special items' (adjusted) removes {NORM_ITEMS}, so it is not a figure "
                          "excluding only one-offs and is shown only (the 2008 reading: the NKE FY2007, PFE, BMY, LLY and AMGN "
                          "rule)" + (f"; {EXCL17}" if excl else "") +
                          "; no other year's listed items reach half its net earnings"),
        "margin_signal_name": "Pre-tax margin change",
        "prev_fy_pretax_margin": round(pre / sales * 100, 2),
        "prev_fy_pretax_margin_note": f"FY{fy % 100:02d} earnings before provision for taxes on income ${pre:,.0f}M / sales "
                                      f"${sales:,.0f}M (FY{fy} 10-K)",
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
        "dividend_note": dnote,
        "cash_return_text": f"repurchase of common stock ${-rep:,.0f}M in FY{fy % 100:02d} (FY{fy} 10-K, statement of cash flows)",
        "groups": groups,
        "groups_basis": f"FY{fy % 100:02d} sales to customers by segment (FY{fy} 10-K, segment note)",
        "why": "; ".join(why),
    }
    if excl:
        out["eps_excluded"] = excl
    out["theme_reads"] = theme_reads(fy)
    if fy == 2017:
        out["tax_note"] += " (with the provisional tax charge of the 2017 tax legislation, as published)"
    if fy == 2020:
        out["why"] += "; fiscal 2020 was a 53-week year ('For the fiscal year ended January 3, 2021', the cover), as published"
    return out

# ══════════════════════════════════════════════════════════════════════════════════════
# 4. Earnings releases: prints and guides
# ══════════════════════════════════════════════════════════════════════════════════════
PTXT, PTAB = {}, {}
for q, acc, sid, tx, tb, _ in REL:
    PTXT[q] = source(sid, acc, "eightk", tx + ".rows.txt",
                     f"Johnson & Johnson {q} earnings release (8-K, Exhibits {tx.split('_')[0][3:].rstrip('*')} and "
                     f"{tb.split('_')[0][3:].rstrip('*')})")
    PTAB[q] = path("eightk", acc, tb + ".rows.txt")

EPS_LABELS = ("Net earnings per share (Diluted)", "Net earnings/(Loss) per share (Basic/Diluted)*",
              "Net earnings/(Loss) per share (Diluted/Basic)**")
SH_LABELS = ("Average shares outstanding (Diluted)", "Average shares outstanding (Basic/Diluted)*",
             "Average shares outstanding (Diluted/Basic)**")


def block(p, b):
    lines = text(p).split("\n")
    starts = [j for j, l in enumerate(lines) if l.split("|")[0].strip() == "Sales to customers"] + [len(lines)]
    return lines[starts[b]:starts[b + 1]]


def brow(p, b, labels, nth=0, need=True):
    labels = (labels,) if isinstance(labels, str) else labels
    rs = [l for l in block(p, b) if "|" in l and l.split("|")[0].strip() in labels]
    if len(rs) <= nth:
        assert not need, (p, labels, b, nth)
        return None
    return cells(quote(p, rs[nth]))


OPS = re.compile(r"[Oo]perational (growth|decline|increase) of ([\d.]+)%")
# the fiscal-year guides in the text of the Q4 2017 to Q4 2018 releases: sales to customers in dollars with the operational growth
# (excluding currency) the range reflects, and adjusted EPS (shown only)
SALES_T = re.compile(r"The Company (?:announced its (20\d\d) full-year guidance for sales of|(?:increased|updated|issued) (?:its )?sales "
                     r"guidance for the full-year (20\d\d) (?:to|in) a range of) \$(\d\d\.\d)(?: billion)? to \$(\d\d\.\d) billion"
                     r"(?:,? reflecting expected operational growth in the range of|\. This reflects an increase in expected "
                     r"operational growth to a range of) (\d+\.\d)% to (\d+\.\d)%[^.]*\.")
EPS_T = re.compile(r"(?:announced|reaffirmed|updated|increased) (?:its )?adjusted earnings guidance for full-year (20\d\d) (?:of|to a "
                   r"range of) \$(\d\.\d\d) to \$(\d\.\d\d) per share")
NOGAAP = re.compile(r"Johnson & Johnson does not provide GAAP financial measures on a forward-looking basis because the [Cc]ompany "
                    r"is unable to predict with reasonable certainty the ultimate outcome of legal proceedings")
# the table releases (from Q1 2019): the column of the release's own month ('incl. COVID Vx' where the July and October 2021
# tables give it beside the base business), for the sales rows and for the EPS rows (which give no vaccine column)
COL = {"Q1 2019": ("April 2019", 0, 0), "Q2 2019": ("July 2019", 0, 0), "Q3 2019": ("October 2019", 0, 0),
       "Q4 2019": ("January 2020", 0, 0), "Q1 2020": ("April 2020", 0, 0), "Q2 2020": ("July 2020", 0, 0),
       "Q3 2020": ("October 2020", 0, 0), "Q4 2020": ("January 2021", 0, 0), "Q1 2021": ("April 2021", 1, 1),
       "Q2 2021": ("July 2021 (incl. COVID Vx)", 2, 1), "Q3 2021": ("October 2021(incl. COVID Vx)", 1, 0)}
USD = re.compile(r"\$(\d+\.\d)B?\s*(?:to|-|–)\s*\$?(\d+\.\d)B?\s*(\(?\d+\.\d%\)?)\s*[-–]\s*(\(?\d+\.\d%\)?)")
EPSR = re.compile(r"\$(\d+\.\d\d)\s*(?:to|-|–)\s*\$(\d+\.\d\d)")
signed = lambda s: -float(s.strip("()%")) if s.startswith("(") else float(s.strip("%"))


def table_guide(q, pt):
    lines = text(pt).split("\n")
    g = next(j for j, l in enumerate(lines) if re.match(r"FULL[- ]YEAR (20\d\d) GUIDANCE:", l))
    gfy = int(re.match(r"FULL[- ]YEAR (20\d\d)", lines[g]).group(1))
    hdr_i = next(j for j in range(g, g + 6) if "|" in lines[j] or re.fullmatch(r"[A-Z][a-z]+ 20\d\d", lines[j].strip()))
    hdr = [c.strip() for c in lines[hdr_i].split("|") if c.strip() and not c.strip().startswith("($")]
    want, cs, ce = COL[q]
    assert hdr[cs] == want, (q, hdr)
    rowof = lambda lab: next(l for l in lines[g:g + 14] if l.startswith(lab))
    ops = [c.strip() for c in quote(pt, rowof("Operational Sales2")).split("|")[1:]]
    rep = [c.strip() for c in quote(pt, rowof("Estimated Reported Sales3")).split("|")[1:]]
    eps = [c.strip() for c in quote(pt, rowof("Adjusted EPS (Diluted)3,4")).split("|")[1:]]
    assert len(ops) == len(rep) == len(hdr), (q, ops, rep, hdr)
    mo, mr, me = USD.search(ops[cs]), USD.search(rep[cs]), EPSR.search(eps[ce])
    assert mo and mr and me, (q, ops[cs], rep[cs], eps[ce])
    ng = NOGAAP.search(norm(text(pt)))
    assert ng, q
    gd = {"fy": gfy, "eps_adj": [float(me.group(1)), float(me.group(2))],
          "adj_quote": (f"Adjusted EPS (Diluted) {eps[ce]} ({want}; the guidance table, which excludes intangible amortization "
                        f"expense and special items); '{quote(pt, ng.group(0))}'"),
          "rev_guide_usd_b": [float(mr.group(1)), float(mr.group(2))], "rev_label": "estimated reported sales",
          "rev_lc_pct": [signed(mo.group(3)), signed(mo.group(4))],
          "rev_quote": f"Operational Sales {ops[cs]}; Estimated Reported Sales {rep[cs]} ({want}, the guidance table)"}
    if q in ("Q2 2021", "Q3 2021"):
        bs = 1 if q == "Q2 2021" else 0
        gd["note"] = (f"the table gives the base business ({hdr[bs]}: operational sales {ops[bs]}, estimated reported sales "
                      f"{rep[bs]}) beside the guide including the COVID-19 vaccine ({want}); the guide on the whole company's "
                      "sales, the vaccine included, is used, as the figures will include it")
    return gd


PRINTS, GUIDES = [], []
prev_cur = {p["q"]: p for p in BASE["prints"] if p["fy"] == 2017}
prev_cur[4] = next(p for p in BASE["prints"] if p["quarter"] == "Q4 2016")
for q, acc, sid, tx, tb, nxt in REL:
    pt, pb = PTXT[q], PTAB[q]
    pub, filed = dated(acc)
    t = norm(text(pt))
    q4 = q.startswith("Q4")
    sales = brow(pb, 0, "Sales to customers")
    cos = brow(pb, 0, "Cost of products sold")
    pre = brow(pb, 0, "Earnings before provision for taxes on income")
    eps = brow(pb, 0, EPS_LABELS)
    eps_adj = brow(pb, 0, EPS_LABELS, 1, need=False)
    sh = brow(pb, 0, SH_LABELS)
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
    oms = [m for m in OPS.finditer(t) if float(m.group(2)) * (-1 if "decline" in m.group(1) else 1) == ops]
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
          "eps_note": (f"GAAP diluted EPS ${eps[0]:.2f} against ${eps[1]:.2f}; " if eps[0] >= 0 and eps[1] >= 0 else
                       f"GAAP EPS {eps[0]:+.2f} against {eps[1]:+.2f} (a loss quarter on basic shares, as published); ") +
                      (f"the company's adjusted EPS ${eps_adj[0]:.2f} against ${eps_adj[1]:.2f} (shown only)"
                       if eps_adj else "the release lists no special item in either quarter")}
    notes = []
    y0 = prev_cur.get(int(q[1]))     # a year-ago column must equal the year-ago release's own (or its revision)
    if y0 is not None:
        r0 = y0["raw"]
        rq = y0.get("restated", [{}])[-1].get("raw", {})
        assert (r0["rev_m"], rq.get("pretax_m", r0["pretax_m"])) == (sales[2], pre[2]), (q, "year-ago quarter")
        assert y0.get("restated", [{}])[-1].get("eps_q", y0["eps_q"]) == eps[1], (q, "year-ago EPS")
        assert (r0["us_m"], r0["intl_m"]) == (usr[1], itr[1]), (q, "year-ago split")
        if r0["cos_m"] != cos[2]:
            assert y0["fy"] == 2017 and abs(r0["cos_m"] - cos[2]) < 150, (q, r0["cos_m"], cos[2])
            notes.append(f"the year-ago cost of products sold is {y0['quarter']}'s ${r0['cos_m']:,.0f}M as reclassified to "
                         f"${cos[2]:,.0f}M for ASU 2017-07 (the pension cost standard adopted in 2018), as this release prints it")
        if rq:
            notes.append(f"the year-ago quarter is {y0['quarter']} as revised by the 8-K of {y0['restated'][-1]['published']}")
    if q == "Q4 2017":
        notes.append("the quarter's loss carries the provisional tax charge of the 2017 tax legislation, as published")
    if q == "Q4 2020":
        notes.append("fiscal 2020's fourth quarter had 14 weeks (fiscal 2020 ended January 3, 2021, the FY2020 10-K's cover), as "
                     "published")
    if q == "Q4 2021":
        pass
    if notes:
        pr["note"] = "; ".join(notes)
    prev_cur[int(q[1])] = pr
    if q4:          # the release's twelve-month columns extend the history until the 10-K
        ys, yc = brow(pb, 1, "Sales to customers"), brow(pb, 1, "Cost of products sold")
        yp, ytax = brow(pb, 1, "Earnings before provision for taxes on income"), brow(pb, 1, "Provision for taxes on income")
        yeps, yadj = brow(pb, 1, EPS_LABELS), brow(pb, 1, EPS_LABELS, 1)
        ysh = brow(pb, 1, SH_LABELS)
        w2 = ws[1]
        uy = cells(quote(pb, lines[max(j for j in range(w, w2) if lines[j].startswith("U.S. |"))]))
        iy = cells(quote(pb, lines[max(j for j in range(w, w2) if lines[j].startswith("International |"))]))
        wy = cells(quote(pb, lines[w2]))
        assert wy[0] == ys[0] and abs(uy[0] + iy[0] - ys[0]) < 1.5, (q, uy, iy, wy, ys)
        y = pr["fy"]
        fa = {
            "fy": y, "fy_label": f"FY{y % 100:02d}", "eps_normalized": yeps[0], "revenue_usd_b": round(ys[0] / 1000, 3),
            "revenue_label": "sales to customers", "diluted_shares_m": ysh[0],
            "normalization_note": f"FY{y % 100:02d} ${yeps[0]:.2f} GAAP diluted EPS from the {q} release (the company's adjusted "
                                  f"EPS, ${yadj[0]:.2f}, also removes {NORM_ITEMS}: not only one-offs, so shown only)",
            "pretax_margin": round(yp[0] / ys[0] * 100, 2),
            "pretax_margin_note": f"FY{y % 100:02d} earnings before provision for taxes on income ${yp[0]:,.0f}M / sales "
                                  f"${ys[0]:,.0f}M ({q} release)",
            "gross_margin": round((ys[0] - yc[0]) / ys[0] * 100, 2), "sales_growth": pct(ys[0], ys[2]),
            "us_pct": pct(uy[0], uy[1]), "intl_pct": pct(iy[0], iy[1]),
            "tax_rate": round(ytax[0] / yp[0], 4),
            "tax_note": f"FY{y % 100:02d} provision for taxes on income ${ytax[0]:,.0f}M / pre-tax ${yp[0]:,.0f}M"}
        # the 10-K that follows reports the same year
        if y in SUM:
            h, v = SUM[y]
            assert (v["total"][0], v["pretax"][0], v["diluted"][0], v["eps"][0]) == (ys[0], yp[0], ysh[0], yeps[0]), (y, "10-K")
            net = v["net"][0]
        else:
            h, v = ST20
            assert (v["total"][0], v["pretax"][0], v["diluted"][0], v["eps"][0]) == (ys[0], yp[0], ysh[0], yeps[0]), (y, "10-K")
            net = v["net"][0]
        # the AAPL FY2002 test and its mirror on the year's listed items (after tax)
        if y in SPECIAL_TEXT:
            sm = re.search(SPECIAL_TEXT[y], t)
            assert sm, (y, "the release's own sentence on the year's items")
            sq = quote(pt, sm.group(0))
        if y == 2017:
            assert 13600.0 > net == 1300.0
            fa["eps_normalized"] = None
            fa["excluded_note"] = EXCL17
            fa["normalization_note"] = (f"FY17 $0.47 GAAP diluted EPS from the {q} release: '{sq}' ({q} release); {EXCL17}")
        elif y == 2018:
            assert 3100.0 < 0.5 * net
            fa["normalization_note"] += f"; '{sq}' ({q} release; under half of the year's GAAP net earnings of ${net:,.0f}M)"
        else:   # 2019, 2020: the release's reconciliation of net earnings to adjusted net earnings lists every item
            rl = text(pb).split("\n")
            if y == 2019:
                i0 = [j for j, l in enumerate(rl) if l.startswith("Net Earnings - as reported |")][1]
                i1 = next(j for j in range(i0, len(rl)) if rl[j].startswith("Net Earnings - as adjusted |"))
                items = [(rl[j].split("|")[0].strip(), cells(quote(pb, rl[j]))[0] or 0.0) for j in range(i0 + 1, i1)]
                assert abs(cells(rl[i0])[0] + sum(x for _, x in items) - cells(rl[i1])[0]) < 1.5
                one = sum(x for k, x in items if not k.startswith("Intangible asset amortization"))
                basis = "after tax"
            else:
                i0 = [j for j, l in enumerate(rl) if l.startswith("Pre-tax Adjustments")][1]     # the year's (the quarter's first)
                i1 = next(j for j in range(i0, len(rl)) if rl[j].startswith("Tax Adjustments"))
                items = [(rl[j].split("|")[0].strip(), cells(quote(pb, rl[j]))[0] or 0.0) for j in range(i0 + 1, i1)]
                one = sum(x for k, x in items if not k.startswith("Intangible Asset Amortization"))
                basis = "before tax"
            assert cells(rl[i0 - (1 if y == 2020 else 0)])[0] == net
            assert abs(one) < 0.5 * net and sum(x for _, x in items if x > 0 and "mortization" not in _) < 0.5 * net, (y, one)
            fa["normalization_note"] += (f"; the release's reconciliation lists ${one:,.0f}M of items {basis} besides the "
                                         f"recurring intangible amortization (charges and gains summed; the charges alone under "
                                         f"half too), under half of the year's GAAP net earnings of ${net:,.0f}M, so the year "
                                         "is not distorted")
        pr["fy_actual"] = fa
    if q == REVISION[2]:     # the 8-K of 2019-10-23 (after the close): the Q3 2019 schedules amended, from its date
        rsid, racc, _ = REVISION
        rp = source(rsid, racc, "eightk", "EX-99.2__*.rows.txt", "Johnson & Johnson 8-K (Items 2.02 and 7.01: the Q3 2019 "
                    "earnings schedules amended, Exhibit 99.2)")
        rpub, _ = dated(racc)
        rs, rpre, reps = brow(rp, 0, "Sales to customers"), brow(rp, 0, "Earnings before provision for taxes on income"), \
            brow(rp, 0, EPS_LABELS)
        rsh, rcos = brow(rp, 0, SH_LABELS), brow(rp, 0, "Cost of products sold")
        assert (rs[0], rcos[0], rsh[0], rs[2], rpre[2], reps[1]) == (sales[0], cos[0], sh[0], sales[2], pre[2], eps[1])
        r8 = norm(text(path("eightk", racc, "8-K__*.rows.txt")))
        m1 = re.search(r"On October 23, 2019, Johnson & Johnson issued the attached earnings schedules for the third quarter "
                       r"ended September 29, 2019\. These schedules have been amended to reflect the information referenced in "
                       r"Item 7\.01\.", r8)
        m2 = re.search(r"The Company would contribute \$4 billion, subject to various conditions and an agreement being "
                       r"finalized\.", r8)
        assert m1 and m2
        p8 = path("eightk", racc, "8-K__*.rows.txt")
        tm1 = rpre[0] / sales[0] * 100
        pr["restated"] = [{"published": rpub, "source": rsid, "raw": {"pretax_m": rpre[0]},
                           "pretax_margin": round(tm1, 2), "pretax_margin_bp": round((tm1 - tm0) * 100, 1),
                           "eps_q": reps[0],
                           "eps_note": (f"GAAP diluted EPS ${reps[0]:.2f} against ${eps[1]:.2f} (as revised); the company's "
                                        f"adjusted EPS ${brow(rp, 0, EPS_LABELS, 1)[0]:.2f} against "
                                        f"${brow(rp, 0, EPS_LABELS, 1)[1]:.2f} (shown only, unchanged by the revision)"),
                           "note": (f"revised by the 8-K of {rpub} (after the close on October 23): '{quote(p8, m1.group(0))}' "
                                    f"'{quote(p8, m2.group(0))}' (Item 7.01); pre-tax earnings ${pre[0]:,.0f}M to "
                                    f"${rpre[0]:,.0f}M and GAAP diluted EPS ${eps[0]:.2f} to ${reps[0]:.2f}, sales and cost "
                                    "of products sold unchanged")}]
        SOURCES[rsid]["supports"] = (f"Q3 2019 revised: earnings before provision for taxes on income ${rpre[0]:,.0f}M, GAAP "
                                     f"diluted EPS ${reps[0]:.2f}")
    PRINTS.append(pr)
    # ── the fiscal-year guide in this release: adjusted EPS (shown only) and sales ──
    if pub < "2019-04-01":
        se, ee = SALES_T.search(t), EPS_T.search(t)
        assert se and ee, q
        gfy = int(se.group(1) or se.group(2))
        assert gfy == int(ee.group(1)) == int(q[-4:]) + (1 if q4 else 0), (q, gfy)
        sq_ = re.search(r"\* ?Adjusted earnings guidance excludes the impact of after-tax intangible amortization expense and "
                        r"special items\.", t)
        g = {"fy": gfy, "eps_adj": [float(ee.group(2)), float(ee.group(3))],
             "adj_quote": quote(pt, ee.group(0)) + (f" {quote(pt, sq_.group(0).lstrip('* '))}" if sq_ else ""),
             "rev_guide_usd_b": [float(se.group(3)), float(se.group(4))], "rev_label": "sales",
             "rev_lc_pct": [float(se.group(5)), float(se.group(6))], "rev_quote": quote(pt, se.group(0))}
        if q == "Q4 2018":
            g["note"] = ("the release also states 'expected adjusted operational growth in the range of 2.0% to 3.0%', which "
                         "also excludes the net impact of acquisitions and divestitures; the operational growth, the measure of "
                         "2016-2018, is used (acquisitions and divestitures in the figures as published)")
    else:
        g = table_guide(q, pt)
        assert g["fy"] == int(q[-4:]) + (1 if q4 else 0), (q, g["fy"])
    g = {"fy": g.pop("fy"), "published": pub, "source": sid, "doc": f"{q} release", **g}
    GUIDES.append(g)

# ══════════════════════════════════════════════════════════════════════════════════════
# 5. Dividends: each April increase from the first filing that states it
# ══════════════════════════════════════════════════════════════════════════════════════
DIVIDENDS = []
for sid, acc, sub, pat, old, new in DIV:
    p = source(sid, acc, sub, pat, "Johnson & Johnson 8-K (annual meeting; dividend increase, Exhibit 99.1)")
    m = re.search(r"increase in the quarterly dividend rate, from \$(\d\.\d\d) per share to \$(\d\.\d\d) per share", norm(text(p)))
    assert m and (float(m.group(1)), float(m.group(2))) == (old, new), (sid, m)
    quote(p, m.group(0))
    pub, _ = dated(acc)
    DIVIDENDS.append({"published": pub, "source": sid, "quarterly": new,
                      "note": f"${new:.3f} a quarter: '{m.group(0)}' (8-K of {pub}, Exhibit 99.1, the first filing that "
                              "states the rate)"})
    SOURCES[sid]["supports"] = f"the quarterly dividend rate ${new:.3f} (the April increase, first stated here)"
sid, q, old, new = DIV_REL
p = PTXT[q]
m = re.search(r"increase in the quarterly dividend rate, from \$(\d\.\d\d) per share to \$(\d\.\d\d) per share", norm(text(p)))
assert m and (float(m.group(1)), float(m.group(2))) == (old, new)
quote(p, m.group(0))
pr = next(x for x in PRINTS if x["quarter"] == q)
DIVIDENDS.append({"published": pr["published"], "source": sid, "quarterly": new,
                  "note": f"${new:.3f} a quarter: '{m.group(0)}' ({q} release, the first filing that states the rate)"})
sid, acc, sub, pat, new = DIV_10Q
p = source(sid, acc, sub, pat, "Johnson & Johnson Q1 2021 10-Q (the April dividend declaration)",
           f"the quarterly dividend rate ${new:.3f} (first stated here: neither the Q1 2021 release nor the 8-K of 2021-04-26 "
           "states it)")
m = re.search(r"On April 20, 2021, the Board of Directors declared a regular cash dividend of \$(\d\.\d\d) per share", norm(text(p)))
assert m and float(m.group(1)) == new
quote(p, m.group(0))
pub, _ = dated(acc)
DIVIDENDS.append({"published": pub, "source": sid, "quarterly": new,
                  "note": f"${new:.3f} a quarter: '{m.group(0)}' (Q1 2021 10-Q of {pub}, the first filing that states the rate)"})
DIVIDENDS.sort(key=lambda d: d["published"])

for fy in TENK:
    pub = SOURCES[TENK[fy][0]]["published"]
    VINTAGES.append(vintage(fy, [d for d in BASE["dividends"] + DIVIDENDS if d["published"] < pub]))

for pr in PRINTS:
    r = pr["raw"]
    SOURCES[pr["source"]]["supports"] = (
        f"{pr['quarter']}: condensed consolidated statement of earnings (sales to customers ${r['rev_m']:,.0f}M vs "
        f"${r['rev_prior_m']:,.0f}M, cost of products sold ${r['cos_m']:,.0f}M, earnings before provision for taxes on income "
        f"${r['pretax_m']:,.0f}M, GAAP diluted EPS ${pr['eps_q']:.2f}), supplementary sales data (U.S., international, "
        f"worldwide operational growth {pr['lc_pct']:+.1f}%)")
for g in GUIDES:
    SOURCES[g["source"]]["supports"] += (f"; FY{g['fy']} guide: adjusted EPS ${g['eps_adj'][0]:.2f}-{g['eps_adj'][1]:.2f}, "
                                         f"{g['rev_label']} ${g['rev_guide_usd_b'][0]:.1f}-{g['rev_guide_usd_b'][1]:.1f} billion "
                                         f"(operational growth {g['rev_lc_pct'][0]:+.1f}% to {g['rev_lc_pct'][1]:+.1f}%)")
SOURCES[DIV_REL[0]]["supports"] += f"; the quarterly dividend rate ${DIV_REL[3]:.3f} (the April increase, first stated here)"

# ══════════════════════════════════════════════════════════════════════════════════════
# 6. The extended fact sheet: the base, unchanged, and the 2018-2021 facts appended
# ══════════════════════════════════════════════════════════════════════════════════════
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
DOC = ("2018-2021 (gen_jnj_1821.py, appended to the 2008-2017 sheet, every earlier fact unchanged): the FY2017-FY2020 10-Ks (JJ78, "
       "JJ84, JJ91, JJ96; the FY2020 10-K reserves Item 6, so its three statement years, the earlier years carried; fiscal 2020 a "
       "53-week year), the sixteen earnings releases of Q4 2017 to Q3 2021, the 8-K of 2019-10-23 revising the Q3 2019 print "
       "('restated' on that print), and the dividend increases (the 8-Ks of April 2018 and 2019, the Q1 2020 release, the Q1 2021 "
       "10-Q). EPS stays GAAP (the adjusted figures and every EPS guide remove the recurring after-tax intangible amortization "
       "expense, in-process research and development and litigation items: shown only); FY2017 ($0.47, the provisional $13.6 "
       "billion tax charge) is excluded as a distorted year ('eps_excluded'). From the Q1 2019 release the guides are a table: "
       "operational sales (the operational growth, 'rev_lc_pct'), estimated reported sales ('rev_guide_usd_b') and adjusted EPS; "
       "the July and October 2021 tables' guide including the COVID-19 vaccine is used. Each vintage's 'theme_reads' records "
       "CLOUD, ECOMMERCE, STREAMING, ENERGY_TRANSITION, EV and CRYPTO on that 10-K's own words.")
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
