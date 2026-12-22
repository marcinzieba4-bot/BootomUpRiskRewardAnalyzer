#!/usr/bin/env python3
"""
Extend retro/facts/JNJ.json (Johnson & Johnson, NYSE: JNJ, CIK 200406) with 2010-2013: the facts public from 2010-01-01 to
2013-12-31, from Johnson & Johnson's own filings.

    python3 -I retro/generators/jnj/gen_jnj.py FILINGS_DIR             # the 2008-2009 sheet, the base (byte for byte)
    python3 -I retro/generators/jnj/gen_jnj_1013.py FILINGS_DIR [--check]
    python3 -I retro/tools/verbatim.py FILINGS_DIR/checklist_jnj_1013.json

FILINGS_DIR is the edgar.py download directory (session scratchpad, never committed):
    python3 retro/tools/edgar.py index 200406 DIR
    python3 retro/tools/edgar.py fetch 200406 DIR --from 2010-01-01 --to 2013-12-31 --forms 8-K 10-Q 10-K 10-K/A
The base is retro/facts/JNJ.json as gen_jnj.py writes it (the 2008-2009 sheet): every earlier source, vintage, print, guide,
dividend, fiscal year end and the rule-T block are asserted unchanged, and this script only appends. As in gen_jnj.py, every raw
figure is read from its own labelled row (a release's condensed consolidated statement of earnings and supplementary sales data, a
10-K Exhibit 13's eleven-year Summary of Operations and Statistical Data, statements of earnings and cash flows, balance sheet and
segment note), every rate is computed, every quoted sentence is asserted word for word in its own filing, and
DIR/checklist_jnj_1013.json is written for retro/tools/verbatim.py. Each source's date comes from EDGAR's acceptance time (UTC,
converted to ET): accepted at or after 16:00 ET, the next trading day; before 09:30 ET, that day, before the open; during the
session, that day. Only filings accepted on or before 2013-12-31 are read. --check compares the output with the committed fact
sheet (which then holds the 2010-2013 facts: the base is cut back to 2009 first).

Later ranges extend this file the same way (a gen_jnj_1417.py appending to it), keeping every source id given here (JJ28-JJ51).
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
CUT = "2013-12-31"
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
if CHECK:      # the committed sheet holds the 2010-2013 facts: cut it back to the 2008-2009 base (everything published before 2010)
    BASE = {**BASE,
            "sources": {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= 27},
            **{k: [x for x in BASE[k] if x["published"] < "2010-01-01"]
               for k in ("history_vintages", "prints", "guides", "dividends")}}
    BASE.pop("_doc_2010_2013", None)
    cal = BASE["fiscal_calendar"]
    keep = [y for y in cal["fy_ends"] if int(cal["fy_end_sources"][y][2:]) <= 27]
    BASE["fiscal_calendar"] = {**cal, "fy_ends": {y: cal["fy_ends"][y] for y in keep},
                               "fy_end_sources": {y: cal["fy_end_sources"][y] for y in keep}}
BASE0 = copy.deepcopy(BASE)
assert all(x["published"] < "2010-01-01" for k in ("history_vintages", "prints", "guides", "dividends") for x in BASE[k])
assert list(BASE["sources"]) == [f"JJ{i}" for i in range(1, 28)], "the 2008-2009 base holds JJ1-JJ27"
assert max(BASE["fiscal_calendar"]["fy_ends"]) == "2008"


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
# 0. The sources of 2010-2013, numbered in order of publication (JJ28-JJ51)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
TENK = {   # fiscal year -> (source id, accession, main document, Exhibit 13)
    2009: ("JJ29", "0000950123-10-019392", "10-K__y80744e10vk.rows.txt", "EX-13__y80744exv13.rows.txt"),
    2010: ("JJ35", "0000950123-11-018128", "10-K__y86310ke10vk.rows.txt", "EX-13__y86310kexv13.rows.txt"),
    2011: ("JJ41", "0001193125-12-075565", "10-K__d281803d10k.rows.txt", "EX-13__d281803dex13.rows.txt"),
    2012: ("JJ47", "0000200406-13-000038", "10-K__a2012123010-k.rows.txt", "EX-13__ex13-form10xk20121230.rows.txt")}
REL = [  # quarter, accession, source id, next print
    ("Q4 2009", "0000200406-10-000006", "JJ28", "Q1 2010 print (mid-April)"),
    ("Q1 2010", "0000200406-10-000047", "JJ30", "Q2 2010 print (mid-July)"),
    ("Q2 2010", "0000200406-10-000068", "JJ32", "Q3 2010 print (mid-October)"),
    ("Q3 2010", "0000200406-10-000097", "JJ33", "Q4 2010 print (late January)"),
    ("Q4 2010", "0000200406-11-000017", "JJ34", "Q1 2011 print (mid-April)"),
    ("Q1 2011", "0000200406-11-000052", "JJ36", "Q2 2011 print (mid-July)"),
    ("Q2 2011", "0000200406-11-000091", "JJ38", "Q3 2011 print (mid-October)"),
    ("Q3 2011", "0000200406-11-000111", "JJ39", "Q4 2011 print (late January)"),
    ("Q4 2011", "0001445305-12-000096", "JJ40", "Q1 2012 print (mid-April)"),
    ("Q1 2012", "0000200406-12-000061", "JJ42", "Q2 2012 print (mid-July)"),
    ("Q2 2012", "0000200406-12-000112", "JJ44", "Q3 2012 print (mid-October)"),
    ("Q3 2012", "0000200406-12-000134", "JJ45", "Q4 2012 print (late January)"),
    ("Q4 2012", "0000200406-13-000011", "JJ46", "Q1 2013 print (mid-April)"),
    ("Q1 2013", "0000200406-13-000050", "JJ48", "Q2 2013 print (mid-July)"),
    ("Q2 2013", "0000200406-13-000086", "JJ50", "Q3 2013 print (mid-October)"),
    ("Q3 2013", "0000200406-13-000103", "JJ51", "Q4 2013 print (late January)"),
]
DIV = [  # the April dividend increases, each first stated in an 8-K's Exhibit 99.1 (the Q1 10-Q states it later)
    ("JJ31", "0000200406-10-000049", 0.49, 0.54), ("JJ37", "0000200406-11-000058", 0.54, 0.57),
    ("JJ43", "0000200406-12-000074", 0.57, 0.61), ("JJ49", "0000200406-13-000054", 0.61, 0.66)]

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 1. The fiscal calendar: each 10-K's cover states its own year's end (FY2009 is a 53-week year, ending 2010-01-03)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
P10K, P13, FY_ENDS, FY_END_SRC = {}, {}, {}, {}
for fy, (sid, acc, main, ex13) in TENK.items():
    P10K[fy] = source(sid, acc, "tenk", main, f"Johnson & Johnson FY{fy} 10-K (with Exhibit 13, the Annual Report's financial "
                      "section)", "cover (fiscal year end), Item 1 (General, Patents and Trademarks); Exhibit 13: Summary of "
                      "Operations and Statistical Data, statements of earnings and cash flows, balance sheet, segment note, "
                      "dividend declaration")
    P13[fy] = path("tenk", acc, ex13)
    t = norm(text(P10K[fy]))
    m = re.search(r"(?i)for the fiscal year ended ([A-Za-z]+) (\d{1,2}), ?(\d{4})", t)
    assert m, (fy, "cover")
    quote(P10K[fy], m.group(0))
    end = dt.date(int(m.group(3)), MONTH[m.group(1).lower()], int(m.group(2)))
    assert abs((end - dt.date(fy, 12, 31)).days) <= 6 and end.weekday() == 6, (fy, end, "the Sunday nearest December 31")
    FY_ENDS[str(fy)], FY_END_SRC[str(fy)] = end.isoformat(), sid
assert FY_ENDS["2009"] == "2010-01-03"    # a 53-week year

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
        nci = 339.0 if (fy == 2012 and hdr[j] == 2012) else 0.0
        assert abs(out["pretax"][j] - out["tax"][j] + nci - out["net"][j]) < 1.5, (fy, hdr[j])
    return hdr, out


SUM = {fy: summary(fy) for fy in TENK}
# the base's last Summary (FY2008, through the base vintage) and each later one agree on every year they share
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
# 3. History vintages: the FY2009-FY2012 10-Ks (the ten fiscal years to the latest one, each from the latest filing)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════


def stmt3(fy, lab):
    rs = [r for r in rows(P13[fy], lab) if len(r[1]) >= 3]
    assert rs, (fy, lab)
    quote(P13[fy], rs[0][0])
    return rs[0][1][:3]


def segments(fy):
    """The segment note's sales to customers (three years): [(segment, [y, y-1, y-2])] and the worldwide total."""
    p = P13[fy]
    lines = text(p).split("\n")
    i = next(j for j, l in enumerate(lines) if l.startswith("Worldwide total |"))
    blk = lines[i - 16:i + 1]
    out = []
    for name in ("Consumer", "Pharmaceutical", "Medical Devices and Diagnostics"):
        k = next(j for j, l in enumerate(blk) if l.startswith(f"{name} —") or l.startswith(f"{name} -")
                 or l.strip() == name or l.startswith(f"{name} |"))
        k2 = next(j for j in range(k, len(blk)) if blk[j].startswith("Total |"))
        out.append((name, cells(quote(p, blk[k2]))))
    wt = cells(quote(p, blk[-1]))
    for j in range(3):
        assert abs(sum(v[j] for _, v in out) - wt[j]) < 1.5, (fy, "segments add to the worldwide total")
    return out, wt


WHY = {
    2009: [r"Johnson & Johnson’s primary focus has been on products related to human health and well-being\.",
           r"This Committee oversees and coordinates the activities of the Consumer, Pharmaceutical and Medical Devices and "
           r"Diagnostics business segments\.",
           r"Sales of the Company’s largest product, REMICADE® \(infliximab\), accounted for approximately 7% of Johnson & "
           r"Johnson’s total revenues for fiscal 2009\.",
           r"During 2007 through 2009, RISPERDAL® \(risperidone\) oral and TOPAMAX® \(topiramate\) lost basic patent protection "
           r"and market exclusivity and became subject to generic competition in the United States and international markets\.",
           r"The next significant patent scheduled to expire on December 20, 2010 is for LEVAQUIN® \(levofloxacin\), which "
           r"accounted for 2\.5% of the Company’s 2009 sales\."],
    2010: [r"Johnson & Johnson’s primary focus has been on products related to human health and well-being\.",
           r"This Committee oversees and coordinates the activities of the Consumer, Pharmaceutical and Medical Devices and "
           r"Diagnostics business segments\.",
           r"Sales of the Company’s largest product, REMICADE® \(infliximab\), accounted for approximately 7% of Johnson & "
           r"Johnson’s total revenues for fiscal 2010\.",
           r"Sales of TOPAMAX® declined by 53\.3% and 57\.9% in 2010 and 2009, respectively\.",
           r"The next significant patent that will expire is for LEVAQUIN® \(levofloxacin\), which accounted for approximately "
           r"2% of the Company’s 2010 sales\."],
    2011: [r"Johnson & Johnson’s primary focus has been on products related to human health and well-being\.",
           r"This Committee oversees and coordinates the activities of the Consumer, Pharmaceutical and Medical Devices and "
           r"Diagnostics business segments\.",
           r"Sales of the Company’s largest product, REMICADE® \(infliximab\), accounted for 8\.4% of Johnson & Johnson’s total "
           r"revenues for fiscal 2011\.",
           r"In June of 2011, LEVAQUIN® lost market exclusivity and became subject to generic competition in the United States\.",
           r"Sales of LEVAQUIN® declined 54\.1% in 2011 as compared to 2010\."],
    2012: [r"The Company’s primary focus has been on products related to human health and well-being\.",
           r"This Committee oversees and coordinates the activities of the Consumer, Pharmaceutical and Medical Devices and "
           r"Diagnostics business segments\.",
           r"Sales of the Company’s largest product, REMICADE® \(infliximab\), accounted for approximately 9\.1% of the "
           r"Company's total revenues for fiscal 2012\.",
           r"In June of 2011, LEVAQUIN® lost market exclusivity and became subject to generic competition in the United States\.",
           r"Sales of LEVAQUIN®, in the United States, declined approximately 94% in 2012 as compared to 2011\."]}
DIV_10K = {2009: r"On January 4, 2010, the Board of Directors declared a regular quarterly cash dividend of \$0\.490 per share",
           2010: r"On January 3, 2011, the Board of Directors declared a regular quarterly cash dividend of \$0\.540 per share",
           2011: r"On January 3, 2012, the Board of Directors declared a regular quarterly cash dividend of \$0\.57 per share",
           2012: r"On January 2, 2013, the Board of Directors declared a regular quarterly cash dividend of \$0\.61 per share"}
# the special items each Q4 release lists, after tax (the AAPL FY2002 test and its mirror: each under half of the year's GAAP net
# earnings attributable to Johnson & Johnson; the Summary's own in-process R&D and restructuring lines are asserted the same way)
SPECIAL = {2009: (640.0, "an after-tax restructuring charge of $852 million and an after-tax gain of $212 million representing the "
                         "net impact of litigation matters (net $640 million)"),
           2010: (-55.0, "a net after-tax gain of $55 million representing the net impact of litigation settlements, product "
                         "liability expense and costs associated with the DePuy ASR® Hip recall"),
           2011: (4200.0, "after-tax charges of $4.2 billion (product liability, litigation, the Cordis restructuring, the DePuy "
                          "ASR Hip recall program, the Synthes acquisition costs and other items)"),
           2012: (3500.0, "after-tax special items of $3.5 billion (litigation accruals, the DePuy ASR® Hip program, in-process "
                          "research and development and Crucell intangible write-downs, the Synthes transaction and integration "
                          "costs and other items)")}
SUM_YEARS = sorted(TENK)
# what each vintage's latest Q4 release lists among the special items (each vintage names only what was public on its own date)
NORM_ATTR = {2009: "", 2010: "", 2011: "", 2012: " (attributable to Johnson & Johnson)"}
NORM_ITEMS = {
    2009: ("in-process research and development charges (2008 $181M; the Summary lists them in nearly every year) and the net "
           "impact of litigation matters (2008 and 2009), besides restructuring"),
    2010: ("in-process research and development charges and the net impact of litigation settlements and product liability "
           "expense (in every year from 2008), besides restructuring and the costs of the DePuy ASR® Hip recall"),
    2011: ("in-process research and development charges and the net impact of litigation settlements and product liability "
           "expense (in every year from 2008), besides restructuring, the DePuy ASR® Hip recall program and the costs of the "
           "planned Synthes acquisition"),
    2012: ("in-process research and development charges (2012's write-downs among them) and the net impact of litigation and "
           "product liability (in every year from 2008), besides restructuring, the DePuy ASR® Hip program and the Synthes "
           "transaction and integration costs")}


def vintage(fy):
    p, p13 = P10K[fy], P13[fy]
    sid = TENK[fy][0]
    base = BASE["history_vintages"][-1]
    eps, rev, shares, src = {}, {}, {}, {}
    for y in range(fy - 9, fy + 1):          # each year from the latest Summary public by then (ten years to the latest)
        f = max(f for f in [2008] + SUM_YEARS if f <= fy and (f == 2008 or y in SUM[f][0]))
        if f == 2008:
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
    out["theme_reads"] = {"CLOUD": {"in_scope": False, "acknowledged": False,
                                    "reading": ("out of scope: its scope (on-premise hardware, storage, legacy databases and "
                                                f"data-center outsourcing) names no health care products business, and the FY{fy} "
                                                "10-K and its Exhibit 13 do not contain the word 'cloud'")}}
    if fy == 2009:
        out["why"] += ("; fiscal 2009 was a 53-week year ('for the fiscal year ended January 3, 2010', the cover), as "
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


GUIDE = re.compile(r"The Company (announced|updated|raised|increased|maintained|is updating|adjusted|confirmed)(?: its)? "
                   r"earnings guidance for full-year (20\d\d) (?:of|to) \$(\d\.\d\d) (?:-|to) \$(\d\.\d\d) per share"
                   r"[^.]*\.")
SPECIAL_Q = re.compile(r"(?:The Company['’]s guidance|Earnings guidance) excludes the impact of special items[^.]*\.")
OPS = re.compile(r"Operational (growth was|results declined|results increased|sales declined|sales increased) ([\d.]+)%")
PRINTS, GUIDES = [], []
prev_cur = {p["q"]: p for p in BASE["prints"] if p["fy"] == 2009}     # the 2009 prints: the year-ago quarters of 2010
prev_cur[4] = next(p for p in BASE["prints"] if p["quarter"] == "Q4 2008")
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
    if q == "Q4 2009":
        pr["note"] = ("fiscal 2009's fourth quarter had 14 weeks (the year ended January 3, 2010), as published")
    if q == "Q2 2012":
        pr["note"] = ("Synthes, Inc. in the figures from its 2012-06-14 acquisition, as published (the release: 'the recently "
                      "completed acquisition of Synthes, Inc., which contributed 1.2% to worldwide operational sales growth')")
        quote(pt, "the recently completed acquisition of Synthes, Inc., which contributed 1.2% to worldwide operational sales "
                  "growth")
    y0 = prev_cur.get(int(q[1]))     # a year-ago column must equal the year-ago release's own
    if y0 is not None:
        assert (y0["raw"]["rev_m"], y0["raw"]["cos_m"], y0["raw"]["pretax_m"], y0["eps_q"]) == \
               (sales[2], cos[2], pre[2], eps[1]), (q, "year-ago quarter as first published")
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
    PRINTS.append(pr)
    # ── the fiscal-year EPS guide in this release: excluding special items (shown only) ──
    gm_ = GUIDE.search(t)
    assert gm_, (q, "guidance sentence")
    gfy = int(gm_.group(2))
    assert gfy == int(q[-4:]) + (1 if q4 else 0), (q, gfy)
    sq = SPECIAL_Q.search(t[gm_.end():gm_.end() + 600])
    assert ", which excludes the impact of special items" in gm_.group(0) or sq, (q, "the guide's basis")
    g = {"fy": gfy, "published": pub, "source": sid, "doc": f"{q} release",
         "eps_adj": [float(gm_.group(3)), float(gm_.group(4))],
         "adj_quote": quote(pt, gm_.group(0)) + (f" {quote(pt, sq.group(0))}" if sq else "")}
    if q == "Q4 2011":
        m = re.search(r"This guidance reflects operational growth of approximately 3\.5% to 5\.5% partially offset by an "
                      r"estimated negative impact of currency of approximately 2\.5%\.", t)
        assert m
        g["note"] = (f"'{quote(pt, m.group(0))}' (the growth of the EPS guide excluding special items on 2011's $5.00 on the "
                     "same basis, not a sales guide: words, no field)")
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
    SOURCES[g["source"]]["supports"] += (f"; FY{g['fy']} guide: EPS ${g['eps_adj'][0]:.2f}-{g['eps_adj'][1]:.2f} excluding "
                                         "special items")
# the CLOUD theme (live 2012-10-30) is read on each vintage 10-K's own words ('theme_reads' in each vintage, dated with it): none of
# the FY2009-FY2012 10-Ks or Exhibit 13s contains the word 'cloud' (asserted); a health care products company is not in its scope
for fy in TENK:
    assert "cloud" not in text(P10K[fy]).lower() and "cloud" not in text(P13[fy]).lower(), fy

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 6. The extended fact sheet: the base, unchanged, and the 2010-2013 facts appended
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
F = copy.deepcopy(BASE)
assert not set(SOURCES) & set(F["sources"])
F["sources"] = dict(sorted({**F["sources"], **SOURCES}.items(), key=lambda kv: int(kv[0][2:])))
pubs = [F["sources"][k]["published"] for k in F["sources"] if int(k[2:]) >= 28]
assert pubs == sorted(pubs), "JJ28-JJ51 are numbered in order of publication"
cal = F["fiscal_calendar"]
F["fiscal_calendar"] = {**cal, "fy_ends": dict(sorted({**cal["fy_ends"], **FY_ENDS}.items())),
                        "fy_end_sources": dict(sorted({**cal["fy_end_sources"], **FY_END_SRC}.items()))}
F["history_vintages"] += VINTAGES
F["prints"] += PRINTS
F["guides"] += GUIDES
F["dividends"] += DIVIDENDS
DOC = ("2010-2013 (gen_jnj_1013.py, appended to the 2008-2009 sheet, every earlier fact unchanged): the FY2009-FY2012 10-Ks "
       "(JJ29, JJ35, JJ41, JJ47; fiscal 2009 a 53-week year), the sixteen earnings releases of Q4 2009 to Q3 2013 and the four "
       "April dividend 8-Ks. EPS stays GAAP (attributable to Johnson & Johnson from 2012): the releases' figures and every "
       "EPS guide 'excluding special items' remove in-process research and development charges and the litigation and "
       "product liability items, listed in every year from 2008, besides restructuring, the DePuy ASR® Hip recall costs and the "
       "Synthes acquisition costs, so they are shown only (the 2008 reading). No release guides sales in numbers (the Q4 2011 "
       "release's operational growth of 3.5% to 5.5% is the EPS guide's own, words). Synthes, Inc. (acquired 2012-06-14) is in "
       "the figures as published. Each vintage's 'theme_reads' records each later live theme's reading on that 10-K's own words.")
F = {"_doc": F["_doc"], "_doc_2010_2013": DOC, **{k: v for k, v in F.items() if k != "_doc"}}
for k in ("rule_t", "splits", "distributions", "events", "company_names", "price_basis", "ticker"):
    assert F[k] == BASE0[k], k
for k in ("history_vintages", "prints", "guides", "dividends"):
    assert F[k][:len(BASE0[k])] == BASE0[k], k
for k, v in BASE0["sources"].items():
    assert F["sources"][k] == v, k

out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(D, "checklist_jnj_1013.json"), "w", encoding="utf-8") as fh:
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
      f"{os.path.join(D, 'checklist_jnj_1013.json')}")
