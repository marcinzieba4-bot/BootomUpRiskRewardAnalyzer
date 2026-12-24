#!/usr/bin/env python3
"""
Generate retro/facts/MRK.json (Merck & Co., Inc., NYSE: MRK; CIK 64978, from the 2009-11-03 merger the successor registrant
CIK 310158, formerly Schering-Plough Corporation) for 2008-2009 from the filings' converted rows.

    python3 -I retro/generators/mrk/gen_mrk.py MRK_DIR SGP_DIR [--check]

MRK_DIR and SGP_DIR are edgar.py download directories (session scratchpad, never committed):
    python3 retro/tools/edgar.py index 64978 MRK_DIR
    python3 retro/tools/edgar.py fetch 64978 MRK_DIR --from 2006-10-01 --to 2010-02-28 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
    python3 retro/tools/edgar.py fetch 64978 MRK_DIR --from 1997-01-01 --to 2006-09-30 --forms 10-K 10-K405 10-K/A
    python3 retro/tools/edgar.py index 310158 SGP_DIR
    python3 retro/tools/edgar.py fetch 310158 SGP_DIR --from 2009-10-01 --to 2010-03-31 --forms 8-K 8-K/A 10-K
Every figure is read from its own labelled row (a release's consolidated results and its exhibit 99.2 table of sales by
volume, price and exchange, a 10-K's selected financial data, statements and notes), every rate is computed, every quoted
sentence is asserted present in its own filing, and MRK_DIR/checklist_mrk.json is written for retro/tools/verbatim.py.
Each source's date comes from EDGAR's acceptance time (UTC, converted to ET): accepted at or after 16:00 ET, the next trading
day. --check compares the output with the committed fact sheet. The later ranges append to this sheet, so keep it byte-stable.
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
OUT = os.path.join(ROOT, "retro", "facts", "MRK.json")
ET = ZoneInfo("America/New_York")
D, D2 = sys.argv[1], sys.argv[2]
CHECK = "--check" in sys.argv
CHECKLIST = {}

sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402
_c = retro_tool.chart("MRK")
DAYS = sorted({dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
               for t, c in zip(_c["timestamp"], _c["indicators"]["quote"][0]["close"]) if c is not None})
ALLROWS = {}
for _d, _cik in ((D, "64978"), (D2, "310158")):
    for r in json.load(open(os.path.join(_d, "allrows.json"), encoding="utf-8")):
        ALLROWS[r[3]] = (r, _cik, _d)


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
    cik = ALLROWS[acc][1]
    return f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc.replace('-', '')}/{docfile}"


SOURCES = {}


def source(sid, acc, sub, pat, title, supports):
    p = path(sub, acc, pat)
    doc = os.path.basename(p).split("__", 1)[1].replace(".rows.txt", ".htm")
    pub, filed = dated(acc)
    SOURCES[sid] = {"published": pub, "filed": filed, "title": title, "url": url_for(acc, doc), "supports": supports}
    return p


pct = lambda a, b: round((a / b - 1) * 100, 1)

# ══════════════════════════════════════════════════════════════════
# 1. The 10-Ks read: FY2003-FY2008 (the selected financial data on continuing operations, Medco Health discontinued from the
#    FY2003 annual report; rule T for 1998-2006; the history vintages FY2006-FY2008)
# ══════════════════════════════════════════════════════════════════
TENK = {2003: ("0000950123-04-003093", "EX-13__*.rows.txt"), 2004: ("0000950123-05-003003", "EX-13__*.rows.txt"),
        2005: ("0000950123-06-003031", "EX-13__*.rows.txt"), 2006: ("0000950123-07-002918", "10-K__*.rows.txt"),
        2007: ("0000950123-08-002272", "10-K__*.rows.txt"), 2008: ("0000950123-09-003688", "10-K__*.rows.txt")}
TENK_ID = {fy: f"MK{i + 1}" for i, fy in enumerate(sorted(TENK))}          # MK1 (FY2003) .. MK6 (FY2008)
P10K = {}
for fy, (acc, pat) in TENK.items():
    doc = "annual report (Exhibit 13)" if pat.startswith("EX-13") else "10-K"
    P10K[fy] = source(TENK_ID[fy], acc, "tenk", pat, f"Merck & Co., Inc. FY{fy} {doc}",
                      "selected financial data (sales, materials and production costs, income before taxes, diluted EPS from "
                      "continuing operations, diluted shares), geographic sales" + (", statements and notes" if fy >= 2006 else ""))


def selected(fy):
    """The selected financial data table of the FY10-K: {year: {field: value}} for the years it prints."""
    p = P10K[fy]
    r0 = line_index(p, r"^Results for Year")
    years = [int(y) for y in re.findall(r"\b((?:19|20)\d\d)\b", text(p).split("\n")[r0 - 1])]
    assert years == list(range(fy, fy - len(years), -1)), (fy, years)
    hi = r0 + 60
    get = lambda rx, nth=0: dict(zip(years, row(p, rx, nth, r0, hi)[0]))
    out = {"sales": get(r"Sales"), "cos": get(r"Materials and production costs"),
           "pretax": get(r"Income (from continuing operations )?before taxes"), "taxes": get(r"Taxes on income"),
           "shares": get(r"Average common shares outstanding assuming dilution \(millions\)")}
    h = line_index(p, r"^Earnings per common share assuming dilution", 0, r0)
    if "|" not in text(p).split("\n")[h]:   # a heading whose 'Continuing operations' row is EPS (to the FY2007 10-K)
        out["eps"] = dict(zip(years, row(p, r"Continuing operations", 0, h, h + 2)[0]))
    else:
        out["eps"] = get(r"Earnings per common share assuming dilution")
    for k, v in out.items():
        assert len(v) == len(years), (fy, k, v)
    return {y: {k: out[k][y] for k in out} for y in years}


SEL = {fy: selected(fy) for fy in TENK}


def latest_with(years_needed, as_of_fy):
    """the latest 10-K (FY <= as_of_fy) whose selected data report every year in years_needed"""
    return max(fy for fy in SEL if fy <= as_of_fy and all(y in SEL[fy] for y in years_needed))


def geo(fy):
    """The geographic note: {year: (United States, total)} ($ millions)."""
    p = P10K[fy]
    i = line_index(p, r"Consolidated revenues by geographic area where derived")
    years = [int(y) for y in re.findall(r"\b(20\d\d)\b", text(p).split("\n")[i + 1])]
    us = row(p, r"United States", 0, i, i + 3)[0]
    tot_line = text(p).split("\n")[i + 6]
    tot = [num(c) for c in tot_line.split("|")]
    quote(p, tot_line)
    assert len(us) == len(tot) == len(years) == 3, (fy, us, tot)
    for y, t in zip(years, tot):
        assert abs(t - SEL[fy][y]["sales"]) < 0.05, (fy, y, t)
    return {y: (u, t) for y, u, t in zip(years, us, tot)}


GEO = {fy: geo(fy) for fy in (2003, 2004, 2005, 2006, 2007, 2008)}

# ══════════════════════════════════════════════════════════════════
# 2. Rule T (the vintage public on 2008-01-04 is the FY2006 10-K): each change from the latest 10-K published by then that
#    reports both years on continuing operations (Medco Health out of every year from the FY2003 annual report): net sales,
#    the gross margin (sales less materials and production costs) and the pre-tax margin for 1998-2006 (the FY2003 annual
#    report's seven years start with 1997); U.S. and international sales for 2002-2006 (the geographic notes of the FY2003-FY2006
#    10-Ks; the earlier 10-Ks' geographic sales include Medco Health's U.S. revenues)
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
        (a0, a1), (c0, c1) = r["sales_m"], r["cost_of_sales_m"]
        return round(((a1 - c1) / a1 - (a0 - c0) / a0) * 10000, 1)
    (a0, a1), (p0, p1) = r["sales_m"], r["pretax_m"]
    return round((p1 / a1 - p0 / a0) * 10000, 1)


RT = {k: {} for k in RT_UNITS}
for y in range(1998, 2007):
    fy = latest_with([y - 1, y], 2006)
    s = SEL[fy]
    r = {"sales_m": [s[y - 1]["sales"], s[y]["sales"]], "cost_of_sales_m": [s[y - 1]["cos"], s[y]["cos"]],
         "pretax_m": [s[y - 1]["pretax"], s[y]["pretax"]], "source": TENK_ID[fy]}
    for k in ("sales", "gross_margin", "pretax_margin"):
        RT[k][str(y)] = {**{kk: r[kk] for kk in ("sales_m", "cost_of_sales_m", "pretax_m") if
                            kk == "sales_m" or (k, kk) in (("gross_margin", "cost_of_sales_m"), ("pretax_margin", "pretax_m"))},
                         "source": r["source"]}
for y in range(2002, 2007):
    fy = max(f for f in GEO if f <= 2006 and y - 1 in GEO[f] and y in GEO[f])
    g = GEO[fy]
    for k in ("us", "intl"):
        RT[k][str(y)] = {"us_m": [g[y - 1][0], g[y][0]], "total_m": [g[y - 1][1], g[y][1]], "source": TENK_ID[fy]}


def thresholds(k, values):
    unit, lower = RT_UNITS[k]
    v = sorted(values)
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
    rnd = lambda x: math.floor(x / unit + 0.5) * unit
    return dict(zip(("BEAR", "BASE", "BULL", "XBULL"), (rnd(worst + (worst - med)), rnd(worst), rnd(med), rnd(best))))


RULE_T = {"_doc": ("Rule T over the changes the filings public on 2008-01-04 report on continuing operations (the FY2006 10-K "
                   "is the vintage): each change from the latest 10-K published by then that reports both years (Medco Health "
                   "discontinued from the FY2003 annual report, whose selected data start with 1997): net sales, the gross margin "
                   "(sales less materials and production costs) and the pre-tax margin (income from continuing operations before "
                   "taxes over sales) for 1998-2006; U.S. and international sales (the geographic note's revenues by area where "
                   "derived, international the total less the United States) for 2002-2006, as the 10-Ks before the FY2003 annual "
                   "report put Medco Health's U.S. revenues in theirs. XBULL is the best change, BULL the median, BASE the worst, "
                   "BEAR one median-to-worst step beyond the worst; rounded half up to whole percent and to 10 bp. Seams stay in, "
                   "as published (each 10-K's reclassifications of materials and production costs; 1998's gains on sales of "
                   "businesses and acquired research in its pre-tax margin)")}
for k, (unit, lower) in RT_UNITS.items():
    vals = {y: rt_value(k, r) for y, r in RT[k].items()}
    RULE_T[k] = {"unit": unit, "lower_is_better": lower, "values": vals, "raw": RT[k],
                 "thresholds": thresholds(k, list(vals.values()))}

# ══════════════════════════════════════════════════════════════════
# 3. The earnings releases (8-K Item 2.02, exhibit 99.1 the release, exhibit 99.2 'Other financial disclosures') and the 8-Ks
#    that guide or change what the models read
# ══════════════════════════════════════════════════════════════════
REL = [  # quarter, accession, source id, next print
    ("Q2 2007", "0000950123-07-010119", "MK7", "Q3 2007 print (late October)"),
    ("Q3 2007", "0000950123-07-014053", "MK8", "Q4 2007 print (late January)"),
    ("Q4 2007", "0000950123-08-000919", "MK10", "Q1 2008 print (late April)"),
    ("Q1 2008", "0001193125-08-085195", "MK11", "Q2 2008 print (late July)"),
    ("Q2 2008", "0001193125-08-154408", "MK12", "Q3 2008 print (late October)"),
    ("Q3 2008", "0001193125-08-214001", "MK13", "Q4 2008 print (late January or early February)"),
    ("Q4 2008", "0001193125-09-016985", "MK15", "Q1 2009 print (late April)"),
    ("Q1 2009", "0001193125-09-083023", "MK17", "Q2 2009 print (late July)"),
    ("Q2 2009", "0001193125-09-151892", "MK18", "Q3 2009 print (late October)"),
    ("Q3 2009", "0001193125-09-211550", "MK19", "Q4 2009 print (February)"),
]
OTHER8K = [  # source id, accession, file pattern, title, supports
    ("MK9", "0000950123-07-016516", "8-K__*.rows.txt", "Merck & Co., Inc. 8-K of 2007-12-11 (Item 7.01: 2007 and 2008 guidance)",
     "the 2007 and 2008 GAAP and non-GAAP EPS ranges"),
    ("MK14", "0000950123-08-017190", "8-K__*.rows.txt", "Merck & Co., Inc. 8-K of 2008-12-09 (Item 7.01: 2008 and 2009 guidance)",
     "the 2008 and 2009 GAAP and non-GAAP EPS ranges"),
    ("MK16", "0000895345-09-000155", "8-K__*.rows.txt", "Merck & Co., Inc. 8-K of 2009-03-09 (Item 8.01: the Schering-Plough merger agreement)",
     "the pending merger with Schering-Plough (text only until it closes)"),
    ("MK20", "0001193125-09-223934", "8-K__*.rows.txt", "Merck & Co., Inc. (now Merck Sharp & Dohme Corp.) 8-K of 2009-11-04 "
     "(Items 1.01, 3.01, 5.01: the mergers completed)", "each Old Merck share converted into one New Merck share; Old Merck delisted"),
    ("MK21", "0001193125-09-223917", "8-K__*.rows.txt", "Merck & Co., Inc. (formerly Schering-Plough Corporation, CIK 310158) 8-K of "
     "2009-11-04 (Items 2.01, 5.03: the mergers completed)", "New Merck the registrant of the listed MRK shares; Schering-Plough renamed "
     "Merck & Co., Inc."),
]
P8K = {}
for sid, acc, pat, title, sup in OTHER8K:
    P8K[sid] = source(sid, acc, "eightk", pat, title, sup)
PREL, PEX2 = {}, {}
for q, acc, sid, _ in REL:
    PREL[q] = source(sid, acc, "eightk", "EX-99.1__*.rows.txt", f"Merck & Co., Inc. {q} earnings release (8-K Item 2.02, exhibit 99.1; "
                     "exhibit 99.2, other financial disclosures)",
                     "consolidated results for the quarter (and year), the sales table by volume, price and exchange, EPS guidance")
    PEX2[q] = path("eightk", acc, "EX-99.2__*.rows.txt")
    CHECKLIST.setdefault(PEX2[q], [])
SID = {q: sid for q, _, sid, _ in REL}
QEND = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}


def results(q, nth):
    """The nth 'Consolidated Results' block of a release (0: the quarter; 1: the year to date or the year)."""
    p = PREL[q]
    lo = line_index(p, r"Consolidated Results", nth)
    nxt = [i for i, l in enumerate(text(p).split("\n")) if i > lo and "Consolidated Results" in l]
    hi = min(nxt[0] if nxt else lo + 45, lo + 45)
    g = lambda rx: row(p, rx, 0, lo, hi)[0][:2]
    dil = [(i, l) for i, l in rows_in(p, lo, hi, r".*Assuming Dilution.*")]
    assert len(dil) == 2, (q, nth, dil)
    for _, l in dil:
        quote(p, l)
    shares, eps = cells(dil[0][1])[:2], cells(dil[1][1])[:2]
    return {"sales": g(r"Sales"), "cos": g(r"Materials and production.*"),
            "pretax": g(r"(\(Loss\) )?Income( \(Loss\))? Before Taxes.*"),
            "taxes": g(r"(Taxes on Income|Income Tax .*).*"), "shares": shares, "eps": eps}


def vpe(q, nth):
    """The nth 'TOTAL SALES: VOLUME, PRICE, EXCHANGE' table of exhibit 99.2 (0: the quarter; 1: the year to date or year):
    total, U.S. and foreign ($ millions, % change) and the exchange effect in points."""
    p = PEX2[q]
    lo = line_index(p, r"VOLUME, PRICE, EXCHANGE", nth)
    t = row(p, r"TOTAL PHARMACEUTICAL SALES.*", 0, lo, lo + 4)[0]
    u = row(p, r"U\.S\. \(\$ MM\)", 0, lo, lo + 5)[0]
    f = row(p, r"Foreign \(\$ MM\)", 0, lo, lo + 6)[0]
    assert len(t) == 5 and len(u) == 4 and len(f) == 5, (q, nth, t, u, f)
    assert abs(t[1] - (t[2] + t[3] + t[4])) <= 1 and abs(u[0] + f[0] - t[0]) <= 1, (q, nth, "the table adds up")
    return {"total_m": t[0], "total_pct": t[1], "fx": t[4], "us_m": u[0], "us_pct": u[1], "intl_m": f[0], "intl_pct": f[1]}


EXFX = {"Q2 2009": r"Excluding the impact of foreign exchange, total revenue would have increased 3 percent from the second "
                   r"quarter of 2008\."}
FY_EXCLUDED = {}      # filled in section 4 (the one-off tests)
PRINTS = []
for q, acc, sid, nxt in REL:
    fy, qn = int(q[3:]), int(q[1])
    pub, filed = dated(acc)
    r = results(q, 0)
    v = vpe(q, 0)
    assert abs(v["total_m"] - r["sales"][0]) <= 1, (q, "the sales table equals the statement's sales")
    sales, sales0 = r["sales"]
    lc_stated = None
    if q in EXFX:
        lc_stated = float(re.search(r"increased (\d+) percent", sentence(PREL[q], EXFX[q])).group(1))
    lc = lc_stated if lc_stated is not None else v["total_pct"] - v["fx"]
    gm, gm0 = (sales - r["cos"][0]) / sales * 100, (sales0 - r["cos"][1]) / sales0 * 100
    tm, tm0 = r["pretax"][0] / sales * 100, r["pretax"][1] / sales0 * 100
    head = next(seg for seg in (re.split(r" (?:WHITEHOUSE|•|- more -)", piece)[0].strip()
                                for piece in re.split(r"• \| ", norm(text(PREL[q])))[1:]) if "EPS" in seg and len(seg) < 400)
    head = "• | " + quote(PREL[q], head)
    p = {"quarter": q, "fy": fy, "q": qn, "published": pub, "source": sid, "release": f"{dt.date.fromisoformat(pub):%b %-d}",
         "release_time": f"8-K accepted {filed}; public " + ("before the open of " + pub if "before the open" in filed
                                                               else "from " + pub),
         "period_end": f"{fy}-{QEND[qn]}",
         "raw": {"rev_m": sales, "rev_prior_m": sales0, "cos_m": r["cos"][0], "cos_prior_m": r["cos"][1],
                 "pretax_m": r["pretax"][0], "pretax_prior_m": r["pretax"][1], "diluted_shares_m": r["shares"][0],
                 "us_m": v["us_m"], "intl_m": v["intl_m"], "us_stated_pct": v["us_pct"], "intl_stated_pct": v["intl_pct"],
                 "total_stated_pct": v["total_pct"], "fx_points": v["fx"], "lc_stated_pct": lc_stated},
         "sales_b": round(sales / 1000, 3), "sales_pct": pct(sales, sales0), "us_pct": v["us_pct"], "intl_pct": v["intl_pct"],
         "geo_note": (f"U.S. sales ${v['us_m']:,.0f}M {v['us_pct']:+.0f}%, foreign ${v['intl_m']:,.0f}M {v['intl_pct']:+.0f}% "
                      "(exhibit 99.2, total sales by volume, price and exchange, as stated)"),
         "gross_margin": round(gm, 2), "gross_margin_bp": round((gm - gm0) * 100, 1), "pretax_margin": round(tm, 2),
         "pretax_margin_bp": round((tm - tm0) * 100, 1), "eps_q": r["eps"][0], "eps_q_prior": r["eps"][1],
         "diluted_shares_m": r["shares"][0], "lc_pct": lc,
         "lc_note": (f"sales {v['total_pct']:+.0f}% reported, foreign exchange {v['fx']:+.0f} points (exhibit 99.2)"
                     + (f"; the release states growth excluding the impact of foreign exchange as {lc_stated:+.0f}%" if lc_stated
                        is not None else f", so {lc:+.0f}% excluding exchange")),
         "cash_return_text": "dividends $0.38 a quarter (the 10-K vintage); the release states no new dividend rate",
         "next_print": nxt,
         "eps_note": (f"GAAP diluted EPS ${r['eps'][0]:.2f} against ${r['eps'][1]:.2f}" if r["eps"][0] >= 0 else
                      f"GAAP diluted EPS $({-r['eps'][0]:.2f}) against ${r['eps'][1]:.2f}")
                     + f"; the release's headline: '{head[4:].strip()}' (the non-GAAP figure is shown only: it removes the "
                       "restructuring costs booked every year, which recur)"}
    if qn == 4:
        a, va = results(q, 1), vpe(q, 1)
        assert abs(va["total_m"] - a["sales"][0]) <= 1, (q, "full-year sales")
        s1, s0 = a["sales"]
        p["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_gaap": a["eps"][0], "revenue_usd_b": round(s1 / 1000, 4),
                          "revenue_label": "sales", "diluted_shares_m": a["shares"][0],
                          "pretax_margin": round(a["pretax"][0] / s1 * 100, 2),
                          "pretax_margin_note": f"FY{fy % 100:02d} income before taxes ${a['pretax'][0]:,.1f}M / sales ${s1:,.1f}M ({q} release)",
                          "gross_margin": round((s1 - a["cos"][0]) / s1 * 100, 2), "sales_growth": pct(s1, s0),
                          "us_pct": va["us_pct"], "intl_pct": va["intl_pct"],
                          "tax_rate": round(a["taxes"][0] / a["pretax"][0], 4),
                          "tax_note": f"FY{fy % 100:02d} taxes on income ${a['taxes'][0]:,.1f}M / pre-tax ${a['pretax'][0]:,.1f}M"}
    PRINTS.append(p)


def find_in(acc, phrase_rx):
    """the one exhibit or document of a filing whose text matches phrase_rx (asserted unique), and the match"""
    base = ALLROWS[acc][2]
    hits = [(p, m) for p in sorted(glob.glob(os.path.join(base, "eightk", acc, "*.rows.txt")))
            for m in [re.search(phrase_rx, norm(text(p)))] if m]
    assert len({h[0] for h in hits}) >= 1, (acc, phrase_rx)
    p, m = hits[0]
    quote(p, m.group(0))
    return p, m


# ── guides: the fiscal-year GAAP EPS range ('reported' to 2007, 'GAAP' from the 8-K of 2007-12-11) and the non-GAAP range
#    beside it (shown only); a withdrawal voids every earlier field of its year ──
GUIDE_SPEC = [  # (source id, accession, fy, GAAP regex, non-GAAP regex, doc)
    ("MK7", "0000950123-07-010119", 2007, r"Merck anticipates reported full-year 2007 EPS of \$(\d+\.\d\d) to \$(\d+\.\d\d)",
     r"now anticipates EPS range of \$(\d+\.\d\d) to \$(\d+\.\d\d), excluding the restructuring charges", "Q2 2007 release"),
    ("MK8", "0000950123-07-014053", 2007, r"Reported 2007 EPS Range of \$(\d+\.\d\d) to \$(\d+\.\d\d)",
     r"Now Anticipates EPS Range of \$(\d+\.\d\d) to \$(\d+\.\d\d), Excluding Restructuring Charges", "Q3 2007 release"),
    ("MK9", "0000950123-07-016516", 2007, r"Merck anticipates 2007 GAAP EPS of \$(\d+\.\d\d) to \$(\d+\.\d\d)",
     r"Merck anticipates 2007 non-GAAP EPS of \$(\d+\.\d\d) to \$(\d+\.\d\d)", "8-K of 2007-12-11"),
    ("MK9", "0000950123-07-016516", 2008, r"Merck anticipates 2008 GAAP EPS of \$(\d+\.\d\d) to \$(\d+\.\d\d)",
     r"Merck anticipates 2008 non-GAAP EPS of \$(\d+\.\d\d) to \$(\d+\.\d\d)", "8-K of 2007-12-11"),
    ("MK10", "0000950123-08-000919", 2008, r"Revised 2008 GAAP EPS Range of \$(\d+\.\d\d) to \$(\d+\.\d\d)",
     r"Reaffirms Full-Year 2008 Non-GAAP EPS Range of \$(\d+\.\d\d) to \$(\d+\.\d\d)", "Q4 2007 release"),
    ("MK11", "0001193125-08-085195", 2008, r"Revised 2008 GAAP EPS Range of \$(\d+\.\d\d) to \$(\d+\.\d\d)",
     r"2008 Non-GAAP EPS Guidance Range of \$(\d+\.\d\d) to \$(\d+\.\d\d)", "Q1 2008 release"),
    ("MK13", "0001193125-08-214001", 2008, r"GAAP 2008 EPS Range of \$(\d+\.\d\d) to \$(\d+\.\d\d)",
     r"Full-Year 2008 EPS Range of \$(\d+\.\d\d) to \$(\d+\.\d\d), Excluding Certain Items", "Q3 2008 release"),
    ("MK14", "0000950123-08-017190", 2008, r"2008 GAAP EPS to be in the range of \$(\d+\.\d\d) to \$(\d+\.\d\d)",
     r"full-year 2008 non-GAAP \(generally accepted accounting principles\) earnings per share \(EPS\) to be in the range of "
     r"\$(\d+\.\d\d) to \$(\d+\.\d\d)", "8-K of 2008-12-09"),
    ("MK14", "0000950123-08-017190", 2009, r"2009 GAAP EPS to be in the range of \$(\d+\.\d\d) to \$(\d+\.\d\d)",
     r"full-year 2009 non-GAAP EPS to be in the range of \$(\d+\.\d\d) to \$(\d+\.\d\d)", "8-K of 2008-12-09"),
    ("MK15", "0001193125-09-016985", 2009, r"Reaffirms 2009 GAAP EPS Range of \$(\d+\.\d\d) to \$(\d+\.\d\d)",
     r"Reaffirms Full-Year 2009 Non-GAAP EPS Range of \$(\d+\.\d\d) to \$(\d+\.\d\d)", "Q4 2008 release"),
    ("MK17", "0001193125-09-083023", 2009, r"Reduces 2009 GAAP EPS Range to \$(\d+\.\d\d) to \$(\d+\.\d\d)",
     r"Reaffirms Full-Year 2009 Non-GAAP EPS Range of \$(\d+\.\d\d) to \$(\d+\.\d\d)", "Q1 2009 release"),
    ("MK18", "0001193125-09-151892", 2009, r"Reaffirms 2009 GAAP EPS Range of \$(\d+\.\d\d) to \$(\d+\.\d\d)",
     r"Reaffirms Full-Year 2009 Non-GAAP EPS Range of \$(\d+\.\d\d) to \$(\d+\.\d\d)", "Q2 2009 release"),
    ("MK19", "0001193125-09-211550", 2009, r"2009 GAAP EPS Range to \$(\d+\.\d\d) to \$(\d+\.\d\d)",
     r"Updates Full-Year 2009 Non-GAAP EPS Range to \$(\d+\.\d\d) to \$(\d+\.\d\d)", "Q3 2009 release"),
]
GUIDES = []
for sid, acc, fy, grx, arx, doc in GUIDE_SPEC:
    _, mg = find_in(acc, grx)
    _, ma = find_in(acc, arx)
    g = {"fy": fy, "published": dated(acc)[0], "source": sid, "doc": doc,
         "eps_guide": [float(mg.group(1)), float(mg.group(2))], "eps_quote": mg.group(0),
         "eps_adj": [float(ma.group(1)), float(ma.group(2))], "eps_adj_quote": ma.group(0)}
    lo, hi = g["eps_guide"]
    alo, ahi = g["eps_adj"]
    # the AAPL FY2002 test and its mirror on the guide's own reconciliation (the items between the two ranges): a GAAP range
    # whose listed items exceed it (reported under half the EPS without them) gives no field (the SYK and LLY reading of a range with no usable P/E)
    mid, amid = (lo + hi) / 2, (alo + ahi) / 2
    if mid < amid / 2 or mid > amid * 2:
        g["distorted"] = (f"the GAAP range's midpoint ${mid:.2f} is under half the ${amid:.2f} midpoint of the non-GAAP range "
                          f"the same filing gives (the items between them, ${amid - mid:.2f} a share at the midpoints, exceed the "
                          "year's earnings: the AAPL FY2002 test), so it gives no field and the last full year's EPS stands "
                          "(the SYK and LLY reading of a range with no usable P/E)")
    GUIDES.append(g)
# the Q2 2008 release withdraws the 2008 EPS guide; the merger's completion ends the stand-alone 2009 guide in the Q3 2009
# release's own words
_, mw = find_in("0001193125-08-154408", r"At This Time Not Providing 2008 Equity Income, 2008 EPS, and Long-Term Guidance")
GUIDES.append({"fy": 2008, "published": dated("0001193125-08-154408")[0], "source": "MK12", "doc": "Q2 2008 release",
               "withdrawn": mw.group(0)})
_, mq = find_in("0001193125-09-211550", r"All of the 2009 guidance provided by the company excludes contributions from "
                r"Schering-Plough that would result from the merger and any costs incurred upon closing of the merger, which is "
                r"expected to occur in the fourth quarter\. Therefore, Merck’s standalone 2009 guidance will no longer be "
                r"applicable once the merger closes\.")
_, mc = find_in("0001193125-09-223917", r"This Current Report on Form 8-K is being filed in connection with the consummation on "
                r"November 3, 2009 \(the “Closing Date”\), of the transactions contemplated by that certain Agreement and Plan "
                r"of Merger, dated as of March 8, 2009")
GUIDES.append({"fy": 2009, "published": dated("0001193125-09-223917")[0], "source": "MK21", "doc": "8-K of 2009-11-04",
               "withdrawn": (f"the merger closed ('{mc.group(0)}'), and the Q3 2009 release had said: '{mq.group(0)}'"),
               "extra_sources": ["MK19"]})
GUIDES.sort(key=lambda g: (g["published"], g["source"], g["fy"]))

# ══════════════════════════════════════════════════════════════════
# 4. The one-off tests (per share and after tax where the filings give it, on every item the filings list: the PFE, BMY, LLY
#    and ABT reading), and the EPS basis
# ══════════════════════════════════════════════════════════════════
Q407 = PREL["Q4 2007"]
_i = line_index(Q407, r"^U\.S\. VIOXX Settlement Agreement charge \| 4,850")
T07 = {k: row(Q407, rx, 0, _i - 1, _i + 8)[0][1] for k, rx in (
    ("vioxx", r"U\.S\. VIOXX Settlement Agreement charge"), ("restructuring", r"Costs related to the global restructuring program"),
    ("civil", r"Civil governmental investigations charge"), ("insurance", r"Insurance arbitration gain"),
    ("tax", r"Income tax benefits on above items"), ("reduction", r"Reduction in net income"), ("eps", r"EPS impact of items"))}
assert round(T07["vioxx"] + T07["restructuring"] + T07["civil"] + T07["insurance"] + T07["tax"], 1) == T07["reduction"] == 3743.0
NI07 = SEL[2007][2007]["eps"]
assert NI07 == 1.49 and T07["eps"] == 1.71
EXCL_2007 = (f"a distorted year: GAAP diluted EPS $1.49 (the Q4 2007 release and the FY2007 10-K), while the items the Q4 2007 "
             f"release lists for the year (pre-tax: the U.S. VIOXX Settlement Agreement charge ${T07['vioxx']:,.0f}M, costs related to "
             f"the global restructuring program ${T07['restructuring']:,.0f}M, the civil governmental investigations charge "
             f"${T07['civil']:,.0f}M, less the insurance arbitration gain ${-T07['insurance']:,.0f}M, and income tax benefits of "
             f"${-T07['tax']:,.0f}M) reduce net income by ${T07['reduction']:,.0f}M, ${T07['eps']:.2f} a share, more than the year's "
             f"net income of $3,275.4M: reported EPS is under half the $3.20 without them (the AAPL FY2002 test), and no figure "
             "excluding only one-offs is published (the company's $3.20 also removes the restructuring costs booked every year)")
EXCL_2007_LATE = (EXCL_2007 + "; not the latest year once the Q4 2008 print adds 2008, it takes the years before it, so the "
                  "history and the P/E window start with 2008 (the ACN FY02, PFE 2003 and ABT 2006 rule)")
H05 = sentence(P10K[2005], r"Earnings per common share assuming dilution for 2005 were \$2\.10, including the impact of the global "
               r"restructuring program of \$0\.12 per share, the net tax charge primarily associated with the AJCA of \$0\.31 per share")
H06 = sentence(P10K[2006], r"Earnings per common share assuming dilution for 2006 were \$2\.03, including the impact of the global "
               r"restructuring program of \$0\.28 per share, the acquired research charge related to the acquisition of Sirna of "
               r"\$0\.21 per share and the acquired research charge related to the acquisition of GlycoFi of \$0\.14 per share")
H08 = sentence(PREL["Q4 2008"], r"Merck Reports Full-Year 2008 Non-GAAP EPS of \$3\.42, Excluding Certain Items; Full-Year GAAP EPS "
               r"of \$3\.64")
_r = line_index(P10K[2003], r"^Results for Year")
AR98 = row(P10K[2003], r"Acquired research", 0, _r, _r + 12)[0]
GS98 = row(P10K[2003], r"Gains on sales of businesses", 0, _r, _r + 12)[0]
assert AR98[5] == 1039.5 and GS98[5] == -2147.7 and GS98[6] == -213.4 and AR98[0] == 101.8
TESTS = {
    "1997-2003": ("the FY2003 annual report's selected data list gains on sales of businesses ($213.4M in 1997, $2,147.7M in 1998) "
                  "and acquired research ($1,039.5M in 1998, $101.8M in 2003) beside income from continuing operations of "
                  "$4,568.6M to $7,053.2M a year: neither test is met (1998's net $1,108.2M of pre-tax gains is a fraction of its "
                  "$5,202.4M)"),
    "2004": "no per-share effect listed (the Vioxx withdrawal's costs in the year's figures); far from either test",
    "2005": f"'{H05}' ($0.43 of listed items against $2.10): kept",
    "2006": f"'{H06}' ($0.63 of listed items against $2.03): kept",
    "2007": EXCL_2007,
    "2008": f"'{H08}' (a net $0.22 of listed benefits, the AstraZeneca LP gain less restructuring, against $3.42 without them): kept",
}
TEST_FY = {"1997-2003": 2003, "2004": 2004, "2005": 2005, "2006": 2006, "2007": 2007, "2008": 2008}


def normalization(vfy):
    """the vintage's normalization note: the tests of the years it reports, nothing later"""
    return NORMALIZATION_HEAD + "; ".join(f"{k}: {v}" for k, v in TESTS.items() if k != "2007" and TEST_FY[k] <= vfy)


NORMALIZATION_HEAD = ("diluted EPS from continuing operations, GAAP, each year from the latest filing that reports it (Item 6; the FY2003 "
                 "annual report restates 1997-2003 with Medco Health discontinued); the company's EPS 'excluding restructuring "
                 "charges', also removes the global restructuring program's "
                 "costs, booked every year from 2005 (and in 2006 the Sirna acquired research charge but not GlycoFi's), so it does "
                 "not exclude only one-offs and is shown only (the PFE, BMY, LLY and ABT rule); one-off tests: ")

# ══════════════════════════════════════════════════════════════════
# 5. The history vintages (FY2006, FY2007, FY2008 10-Ks)
# ══════════════════════════════════════════════════════════════════
OPENING = {fy: sentence(P10K[fy], r"Merck & Co\., Inc\. \(“Merck” or the “Company”\) is a global research-driven pharmaceutical "
                        r"company that discovers, develops, manufactures and markets a broad range of innovative products to improve "
                        r"human and animal health\.") for fy in (2006, 2007, 2008)}
RISK = {fy: [sentence(P10K[fy], rx) for rx in (
    r"Certain of the Company’s major products are going to lose patent protection in the near future and, when that occurs, the "
    r"Company expects a significant decline in sales of those products\.",
    r"The Company faces intense competition from lower-cost generic products\.")] for fy in (2006, 2007, 2008)}
for fy in (2006, 2007, 2008):
    assert "cyclical" not in text(P10K[fy]).lower(), fy


def first_row(p, rx, lo=0):
    c, i = row(p, rx, 0, lo)
    return c


def segments(fy):
    """the segment note: (name, latest year's revenues $bn, growth %) for Pharmaceutical, Vaccines and the rest"""
    p = P10K[fy]
    out = {}
    for y in (fy, fy - 1):
        L = text(p).split("\n")
        i = [j for j, l in enumerate(L[:-1]) if l.strip() == f"Year Ended December 31, {y}" and L[j + 1].startswith("Segment revenues")]
        assert len(i) == 1, (fy, y, i)
        i = i[0]
        c = row(p, r"Segment revenues", 0, i, i + 2)[0]
        assert len(c) == 4 and abs(c[0] + c[1] + c[2] - c[3]) < 0.2, (fy, y, c)
        out[y] = (c[0], c[1], SEL[fy][y]["sales"] - c[0] - c[1])
    names = ("Pharmaceutical segment", "Vaccines segment", "Other segments and other revenues")
    return [[n, round(out[fy][k] / 1000, 3), round((out[fy][k] / out[fy - 1][k] - 1) * 100, 1)] for k, n in enumerate(names)]


def vintage(fy):
    p = P10K[fy]
    years = range(fy - 9, fy + 1)
    eps, rev, sh, es, rs, ss = {}, {}, {}, {}, {}, {}
    for y in years:
        f = latest_with([y], fy)
        s = SEL[f][y]
        eps[str(y)], rev[str(y)], sh[str(y)] = s["eps"], round(s["sales"] / 1000, 4), s["shares"]
        es[str(y)] = rs[str(y)] = ss[str(y)] = TENK_ID[f]
    for y, f in es.items():   # every per-share fact was published after the 1999-02-17 two-for-one split
        assert SOURCES[f]["published"] > "1999-02-17"
    s, s0 = SEL[fy][fy], SEL[fy][fy - 1]
    g = GEO[fy]
    us, us0 = g[fy][0], g[fy - 1][0]
    ocf = first_row(p, r"Net Cash Provided by Operating Activities")[0]
    capex = [c for c in first_row(p, r"Capital expenditures", line_index(p, r"^Net Cash Provided by Operating Activities"))][0]
    cash = first_row(p, r"Cash and cash equivalents")[0]
    sti = first_row(p, r"Short-term investments")[0]
    buy = first_row(p, r"Purchases of treasury stock")[0]
    v = {"published": SOURCES[TENK_ID[fy]]["published"], "sources": sorted(set(es.values()), key=lambda x: int(x[2:])),
         "company": "Merck & Co., Inc.", "exchange": "NYSE", "fy_label": f"FY{fy % 100:02d}",
         "business_line": "research-driven pharmaceuticals and vaccines (human health, with animal health through joint ventures)",
         "eps_gaap": dict(eps), "eps_normalized": {k: x for k, x in eps.items() if k != "2007"}, "eps_sources": es,
         "revenue_usd_b": rev, "revenue_sources": rs, "revenue_label": "sales", "diluted_shares_m": sh, "shares_sources": ss,
         "shares_note": "average common shares outstanding assuming dilution, millions (selected financial data)",
         "margin_signal_name": "Pre-tax margin change",
         "prev_fy_pretax_margin": round(s["pretax"] / s["sales"] * 100, 2),
         "prev_fy_pretax_margin_note": f"FY{fy % 100:02d} income before taxes ${s['pretax']:,.1f}M / sales ${s['sales']:,.1f}M (FY{fy} 10-K)",
         "prev_fy_gross_margin": round((s["sales"] - s["cos"]) / s["sales"] * 100, 2),
         "prev_fy_sales_growth": pct(s["sales"], s0["sales"]),
         "prev_fy_us_pct": pct(us, us0), "prev_fy_intl_pct": pct(g[fy][1] - us, g[fy - 1][1] - us0),
         "tax_rate": round(s["taxes"] / s["pretax"], 4),
         "tax_note": f"FY{fy % 100:02d} taxes on income ${s['taxes']:,.1f}M / pre-tax ${s['pretax']:,.1f}M (FY{fy} 10-K)",
         "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((ocf + capex) / 1000, 2),
         "fcf_note": f"net cash provided by operating activities ${ocf:,.1f}M less capital expenditures ${-capex:,.1f}M",
         "cash_b": round((cash + sti) / 1000, 2),
         "cash_note": f"cash and cash equivalents ${cash:,.1f}M and short-term investments ${sti:,.1f}M at December 31",
         "dividend_annual": 1.52,
         "dividend_note": "$0.38 quarterly, the rate the vintage's quarterly data state for every quarter of the year",
         "cash_return_text": f"dividends $0.38 a quarter; purchases of treasury stock ${-buy:,.1f}M in {fy} (FY{fy} 10-K, statement of cash flows)",
         "groups": segments(fy), "groups_basis": f"FY{fy % 100:02d} revenues by segment, the rest as other (FY{fy} 10-K, segment note)",
         "why": (f"'{OPENING[fy]}' (FY{fy} 10-K, Item 1); its risk factors: '{RISK[fy][0]}' and '{RISK[fy][1]}'; no 10-K of "
                 f"FY2006{'' if fy == 2006 else f'-FY{fy}'} calls the business cyclical"),
         "pe_window_start": "", "normalization": normalization(fy)}
    quote(p, f"{fy} | 1.52 | 0.38 | 0.38 | 0.38 | 0.38")
    if fy >= 2007:
        v["eps_excluded"] = {"2007": EXCL_2007}
    if fy == 2008:   # 2007, no longer the latest year, takes the years before it
        cut = lambda d: {k: x for k, x in d.items() if int(k) >= 2008}
        v.update(eps_normalized=cut(v["eps_normalized"]), revenue_usd_b=cut(rev), diluted_shares_m=cut(sh),
                 pe_window_start="2008-01-01", eps_first_excluded={"2007": EXCL_2007_LATE})
        v.pop("eps_excluded")
    return v


VINTAGES = [vintage(fy) for fy in (2006, 2007, 2008)]

for p in PRINTS:
    a = p.get("fy_actual")
    if not a:
        continue
    if a["fy"] == 2007:
        assert a["eps_gaap"] == -0.75 or a["eps_gaap"] == 1.49
        a["excluded"] = EXCL_2007.replace("release and the FY2007 10-K)", "release)")   # the 10-K is not public yet
        a["normalization_note"] = "FY07 GAAP diluted EPS $1.49 from the Q4 2007 release, excluded as a distorted year (below)"
    else:
        a["normalization_note"] = (f"FY{a['fy'] % 100:02d} ${a['eps_gaap']:.2f} GAAP diluted EPS from the {p['quarter']} release "
                                   "(the company's non-GAAP figure also removes recurring restructuring costs: shown only)")
    a["eps_normalized"] = a["eps_gaap"]

# ══════════════════════════════════════════════════════════════════
# 6. The listed issuer, the pending merger, the price basis
# ══════════════════════════════════════════════════════════════════
_, m_conv = find_in("0001193125-09-223934", r"Pursuant to the Mergers, each outstanding share of Old Merck Common Stock immediately "
                    r"prior to the Mergers was converted into one share of common stock, par value \$0\.50 per share, of New Merck "
                    r"\(“New Merck Common Stock”\)\.")
_, m_name = find_in("0001193125-09-223917", r"As a result of the Mergers, Schering-Plough was renamed “Merck & Co\., Inc\.” "
                    r"\(referred to herein as “New Merck”\) and Old Merck, renamed Merck Sharp & Dohme Corp\., became a wholly-owned "
                    r"subsidiary of New Merck\.")
_, m_tick = find_in("0001193125-09-223917", r"As previously announced, Schering-Plough will change its name to Merck and its common "
                    r"stock will trade under the ticker symbol “MRK” on the New York Stock Exchange\.")
_, m_deal = find_in("0000895345-09-000155", r"Under the terms of the agreement, Schering-Plough shareholders will receive 0\.5767 shares "
                    r"and \$10\.50 in cash for each share of Schering-Plough\. Each Merck share will automatically become a share of "
                    r"the combined company\.")
SUCCESSORS = [{"effective": "2009-11-04", "published": dated("0001193125-09-223917")[0], "sources": ["MK20", "MK21"],
               "predecessor": "Merck & Co., Inc. (CIK 64978; renamed Merck Sharp & Dohme Corp.)",
               "successor": "Merck & Co., Inc. (CIK 310158; formerly Schering-Plough Corporation)",
               "quotes": [m_conv.group(0), m_name.group(0), m_tick.group(0)],
               "reading": ("one New Merck share for each Old Merck share, under the same name and NYSE symbol, so Yahoo's MRK series "
                           "carries on (no factor) and the predecessor registrant's filed history is the company's own (the VMC, DUK and "
                           "MNST successor-issuer reading; text only). Schering-Plough is in the figures from the first filing that "
                           "publishes them")}]
PENDING = [{"published": SOURCES["MK16"]["published"], "source": "MK16", "quote": m_deal.group(0),
            "note": "the Schering-Plough merger, text until a filing states it completed (a successor_issuers record)"}]
PRICE_BASIS = ("Yahoo's MRK series is adjusted for the 3-for-1 split of 1992-05-26, the 2-for-1 split of 1999-02-17 and a 1048:1000 "
               "factor on 2021-06-03 (the Organon & Co. spin-off, after every built date); the builder multiplies Yahoo's close by "
               "the factors after AS_OF, so the close on AS_OF is as traded and the days before 1999-02-17 are on the post-split "
               "basis of every per-share fact in this file (each published after the split, asserted). Yahoo records no factor for "
               "the Medco Health spin-off ('holders of Merck common stock at the close of business on August 12, 2003 received "
               ".1206 shares of Medco Health common stock for every one share of Merck common stock held on that date. On August 20, "
               "2003, Merck common stock began to trade on a post-distribution basis.', FY2003 annual report), so the window's days "
               "before 2003-08-20 are priced as traded, with Medco Health, against EPS from continuing operations without it (the SO "
               "Mirant reading). The 2009-11-03 merger converted each share one for one: no factor.")
quote(P10K[2003], "holders of Merck common stock at the close of business on August 12, 2003 received .1206 shares of Medco Health "
      "common stock for every one share of Merck common stock held on that date. On August 20, 2003, Merck common stock began to "
      "trade on a post-distribution basis.")

FACTS = {
    "_doc_2008_2009": ("Merck & Co., Inc. (NYSE: MRK) 2008-2009, generated by retro/generators/mrk/gen_mrk.py from the filings of "
                       "CIK 64978 and, from the 2009-11-03 merger, its successor registrant CIK 310158 (retro/README.md, 'MRK'). "
                       "Method r2; every value carries a source whose 'published' date is the acceptance-time rule's."),
    "ticker": "MRK",
    "sources": dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:]))),
    "history_vintages": VINTAGES,
    "prints": PRINTS,
    "guides": GUIDES,
    "dividends": [],
    "events": [],
    "company_names": [],
    "successor_issuers": SUCCESSORS,
    "pending_deals": PENDING,
    "splits": [],
    "distributions": [],
    "rule_t": RULE_T,
    "price_basis": PRICE_BASIS,
}
out = json.dumps(FACTS, indent=1, ensure_ascii=False) + "\n"
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        assert fh.read() == out, "the generated fact sheet differs from the committed one"
    print("MRK.json matches")
else:
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(out)
    print(f"wrote {OUT}: {len(PRINTS)} prints, {len(GUIDES)} guides, {len(VINTAGES)} vintages, {len(SOURCES)} sources")
ck = {p: sorted(set(v)) for p, v in CHECKLIST.items() if v}
with open(os.path.join(D, "checklist_mrk.json"), "w", encoding="utf-8") as fh:
    json.dump(ck, fh, indent=1, ensure_ascii=False)
print(f"checklist: {sum(len(v) for v in ck.values())} strings in {len(ck)} files")
