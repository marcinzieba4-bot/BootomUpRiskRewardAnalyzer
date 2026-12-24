#!/usr/bin/env python3
"""
Generate retro/facts/ADS.json (adidas AG, Xetra: ADS, euros) for 2008-2009 from the documents' converted text.

    python3 retro/generators/ads/fetch_ads.py DIR
    python3 -I retro/generators/ads/gen_ads.py DIR [--check]

fetch_ads.py lists the exact URLs. Every raw figure is read by a pattern in its own document, every rate is computed here, every quotation is
asserted, and DIR/checklist_ads.json lists the strings for retro/tools/verbatim.py. Six interim releases were not reached
(UNREACHED): a session that has one adds its document to fetch_ads.py, its print to P and drops its line from UNREACHED. The later
ranges are appended by gen_ads_2010.py, which runs this file first: run that one to write the sheet.
"""
import datetime as dt
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
OUT = os.environ.get("ADS_OUT") or os.path.join(ROOT, "retro", "facts", "ADS.json")      # gen_ads_2010.py builds on this sheet: it runs the file with a scratch path
sys.path[:0] = [os.path.join(ROOT, "retro"), HERE]
import retro_tool  # noqa: E402
from fetch_ads import URLS  # noqa: E402

D = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST, SOURCES = {}, {}
_c = retro_tool.chart("ADS.DE")
_off = _c["meta"]["gmtoffset"]
_q = _c["indicators"]["quote"][0]
DAYS = sorted(dt.datetime.fromtimestamp(t + _off, dt.timezone.utc).date().isoformat() for i, t in enumerate(_c["timestamp"])
              if _q["close"][i] is not None and _q["volume"][i])      # a row without volume is no trade
nxt = lambda day: next(d for d in DAYS if d > day)
_TXT = {}


def text(f):
    if f not in _TXT:
        with open(os.path.join(D, f + ".txt"), encoding="utf-8", errors="replace") as fh:
            _TXT[f] = re.sub(r"\s+", " ", fh.read())
    return _TXT[f]


def quote(f, s):
    """Assert s (whitespace collapsed) is in document f; record it for verbatim.py."""
    s = re.sub(r"\s+", " ", s)
    assert s in text(f), (f, s[:200])
    lst = CHECKLIST.setdefault(os.path.join(D, f + ".txt"), [])
    if s not in lst:
        lst.append(s)
    return s


N = r"(\([\d.,]+\)|[-–]?\d{1,3}(?:,\d{3})+(?:\.\d+)?|[-–]?\d+(?:\.\d+)?)"      # a figure: commas between thousands, a decimal point, brackets or a dash for a minus


def num(t):
    neg = t.startswith("(") or t[0] in "-–"
    return (-1 if neg else 1) * float(re.sub(r"[(),–-]", "", t))


def grab(f, pat, nth=0):
    """The figures at the '#' marks of the nth match of a pattern; the matched text goes to the checklist."""
    ms = list(re.finditer(pat.replace("#", N), text(f)))
    assert len(ms) > nth, (f, pat, len(ms))
    quote(f, ms[nth].group(0))
    v = [num(x) for x in ms[nth].groups()]
    return v[0] if len(v) == 1 else v


def de(f, pat):
    """The same for a German text: a point between thousands, a comma for the decimals."""
    ms = list(re.finditer(pat.replace("#", r"(\d{1,3}(?:\.\d{3})+|\d+(?:,\d+)?)"), text(f)))
    assert ms, (f, pat)
    quote(f, ms[0].group(0))
    v = [float(x.replace(".", "").replace(",", ".")) for x in ms[0].groups()]
    return v[0] if len(v) == 1 else v


def source(sid, f, title, supports, published, filed):
    SOURCES[sid] = {"published": published, "filed": filed, "title": title, "url": URLS[f], "supports": supports, "file": f + ".txt"}
    return f


pct = lambda a, b: round((a / b - 1) * 100 + 0.0, 1)
# ══════════════════════════════════════════════════════════════════
# 1. Sources. A report before 2007 is dated by the general meeting that received it (the latest day it can have come out). Every later document
#    counts from the trading day after its release.
# ══════════════════════════════════════════════════════════════════
NEXT = "so used from the next trading day"
agm = lambda day: f"dated by the annual general meeting of {day} it was presented to, the latest day it can have been published"
AR03 = source("AD1", "ar2003", "adidas-Salomon Annual Report 2003", "1997-2003 key figures, 2003 order backlogs", "2004-05-13", agm("13 May 2004"))
AR04 = source("AD2", "ar2004", "adidas-Salomon Annual Report 2004", "2004 results against 2003 on one basis, order backlogs", "2005-05-04", agm("4 May 2005"))
AR05 = source("AD3", "ar2005", "adidas-Salomon Annual Report 2005", "2005 and 2004 results from continuing operations, order backlogs", "2006-05-11", agm("11 May 2006"))
AR06 = source("AD4", "ar2006", "adidas Group Annual Report 2006", "2006 results, ten-year overview, order backlogs, 2007 targets", nxt("2007-03-07"),
              f"published on 2007-03-07 at about 10:00 (ad hoc notice of 2007-03-06), {NEXT}")
AR07 = source("AD5", "ar2007", "adidas Group Annual Report 2007", "2007 results, ten-year overview, order backlogs, dividend, 2008 targets", nxt("2008-03-06"),
              "2007 results released on 2008-03-05; the report's file was closed on 2008-03-06, so public by the Xetra close of the next trading day, from which it counts")
S308 = source("AD6", "9m2008", "adidas ad hoc release on the first nine months of 2008 (euro adhoc, on presseportal.ch; in German)", "nine-month 2008 results, order backlogs, 2008 outlook",
              nxt("2008-11-06"), "released 2008-11-06 07:33, before the open; counted from the next trading day, so public by that day's Xetra close")
AR08 = source("AD7", "ar2008", "adidas Group Annual Report 2008", "2008 results, ten-year overview, order backlogs, dividend, 2009 outlook", nxt("2009-03-04"), f"published on 2009-03-04, {NEXT}")
BB1 = source("AD8", "buyback1", "adidas ad hoc release on its share buyback (euro adhoc, on presseportal.ch; in German)", "the buyback programme of January 2008",
             nxt("2008-01-29"), f"released 2008-01-29 21:52, after the close, {NEXT}")
BB2 = source("AD9", "buyback2", "adidas notice on the end of its share buyback (euro adhoc, on presseportal.ch; in German)", "shares bought and price paid", nxt("2008-10-27"),
             f"released 2008-10-27 11:33, {NEXT}")
source("AD10", "notice2006", "adidas notice on the publication of its Annual Report 2006 (euro adhoc, on presseportal.ch; in German)", "the report's day and hour", nxt("2007-03-06"),
       f"released 2007-03-06 08:15, {NEXT}")
SID = {s["file"][:-4]: k for k, s in SOURCES.items()}
PUB = lambda f: SOURCES[SID[f]]["published"]
assert (PUB(AR07), PUB(S308), PUB(AR08)) == ("2008-03-07", "2008-11-07", "2009-03-05"), (PUB(AR07), PUB(S308), PUB(AR08))
for f, s in ((AR03, "at the Annual General Meeting on May 13, 2004"), ("notice2006", "am 07. März 2007 um ca. 10.00 Uhr veröffentlicht"), (AR07, "- March 5 - 2007 Full Year Results"),
             (AR07, "- May 6 - First Quarter 2008 Results"), (AR07, "- August 5 - First Half 2008 Results"), (AR07, "- November 6 - Nine Months 2008 Results"), ("9m2008", "06.11.2008 – 07:33"),
             (AR08, "March 4, 2009 2008 Full Year Results"), (AR08, "May 5, 2009 First Quarter 2009 Results"), (AR08, "August 5, 2009 First Half 2009 Results"),
             (AR08, "November 4, 2009 Nine Months 2009 Results"), ("buyback1", "29.01.2008 – 21:52"), ("buyback2", "27.10.2008 – 11:33"), (AR07, "© 2008 adidas AG.")):
    quote(f, s)
DATES = {"AD2": "the report's own Financial Calendar 2005: general meeting on May 4", "AD3": "the report's own Financial Calendar 2006: general meeting on May 11",
         "AD5": "the report's own Financial Calendar 2008 (results on March 5); the PDF's creation stamp is 2008-03-06 17:24 UTC",
         "AD7": "the report's own Financial Calendar 2009 (results on March 4); the PDF's last change is stamped 2009-03-04 10:47 UTC, before the open of the day it counts from"}

# ══════════════════════════════════════════════════════════════════
# 2. Annual history. EPS is diluted and as published: from continuing operations for 2004 and 2005, when Salomon was sold; 1998 before the
#    acquired research written off. Per-share figures printed before the 4-for-1 split of 2006-06-06 are divided by 4
# ══════════════════════════════════════════════════════════════════
SPLIT = 4
ten = " ".join(["#"] * 10)
over = {}
for f, y1, lab_s, lab_g, lab_o, lab_e, lab_n, lab_i, lab_b in (
        (AR06, 2006, r"Net sales 3\)", r"Gross profit 3\)", r"Operating profit 3\) 4\)", r"Diluted earnings 6\) \(in €\)", r"Number of outstanding shares at year-end \(in thousands\)", "Inventories", "Net total borrowings"),
        (AR07, 2007, r"Net sales 3\)", r"Gross proﬁt 3\)", r"Operating proﬁt 3\) 4\)", r"Diluted earnings 6\) \(in €\)", r"Number of outstanding shares at year-end \(in thousands\)", "Inventories", None),
        (AR08, 2008, r"Net sales 2\)", r"Gross proﬁt 2\)", r"Operating proﬁt 2\) 3\)", r"Diluted earnings 5\) \(in €\)", r"Number of outstanding shares at year-end \(in thousands\)", "Inventories", None)):
    ys = [y1 - i for i in range(10)]
    row = lambda lab: dict(zip(ys, grab(f, lab + " " + ten)))
    over[y1] = {"sales": row(lab_s), "gross": row(lab_g), "op": row(lab_o), "eps": row(lab_e), "shares": row(lab_n), "inv": row(lab_i)}
for a, b in ((2006, 2007), (2007, 2008)):      # no overview restates an older year
    for k in ("sales", "gross", "op", "eps", "inv"):
        assert all(over[a][k][y] == over[b][k][y] for y in over[a][k] if y in over[b][k]), (a, b, k)
E05 = grab(AR05, r"Diluted earnings per share from continuing operations \(in €\) \(28\) # #")
E06 = grab(AR06, r"Diluted earnings per share from continuing operations \(in €\) 1\) \(29\) # #")
E07 = grab(AR07, r"Diluted earnings per share \(in €\) 28 # #")
E08 = grab(AR08, r"Diluted earnings per share \(in €\) 29 # #")
assert E05 == [8.60, 6.77] and E06 == [2.25, 2.15] and E07 == [2.57, 2.25] and E08 == [3.07, 2.57], (E05, E06, E07, E08)
assert E05[0] / SPLIT == E06[1]
EPS = {y: over[2007]["eps"][y] for y in range(1998, 2004)}
EPS.update({2004: round(E05[1] / SPLIT, 4), 2005: E06[1], 2006: E07[1], 2007: E08[1], 2008: E08[0], 1997: over[2006]["eps"][1997]})
REP = {**{y: over[2006]["eps"][y] for y in range(1997, 2007)}, 2007: over[2008]["eps"][2007], 2008: over[2008]["eps"][2008]}      # with discontinued operations
SALES = {**over[2006]["sales"], **over[2007]["sales"], **over[2008]["sales"]}
quote(AR07, "In 1998 before special effect of € 369 million for acquired in-process research and development – expensed.")
quote(AR07, "Figures adjusted for 1: 4 share split conducted on June 6, 2006.")
quote(AR07, "2004 and 2005 reﬂect continuing operations as a result of the divestiture of the Salomon business segment.")
# diluted average shares, millions, where a report prints the count; the shares in issue before
SH = {y: over[2006]["shares"][y] / 1000 for y in range(1997, 2002)}
assert set(SH.values()) == {181.396}
s03 = grab(AR03, r"Weighted number of shares for diluted earnings per share # #")
s04 = grab(AR04, r"Weighted number of shares for diluted earnings per share # #")
s06, s07, s08 = (grab(f, r"Weighted average number of shares for diluted earnings per share # #") for f in (AR06, AR07, AR08))
SH.update({2002: s03[1] * SPLIT / 1e6, 2003: s04[1] * SPLIT / 1e6, 2004: s04[0] * SPLIT / 1e6, 2005: s06[1] / 1e6, 2006: s07[1] / 1e6, 2007: s08[1] / 1e6, 2008: s08[0] / 1e6})
SH = {y: round(v, 6) for y, v in SH.items()}

# ── the accounts of the latest years, EUR millions, the latest year first ──
two = lambda f, lab, tail="": grab(f, lab + r" # #" + tail)
AC = {2007: {"sales": two(AR07, "Net sales", r" 2\.1 %"), "gross": two(AR07, "Gross proﬁt", r" 8\.6 %"), "op": two(AR07, "Operating proﬁt", r" 7\.8 % \(% of net sales\)"),
             "ni": two(AR07, "Net income attributable to shareholders", r" 14\.2 %"), "pre": two(AR07, "Income before taxes", r" 12\.7 %"), "tax": two(AR07, "Income taxes 27", r" 14\.3 %"),
             "inv": two(AR07, "Inventories 8", r" 1\.3"), "cfo": two(AR07, "Net cash provided by operating activities"), "ppe": two(AR07, "Purchase of property, plant and equipment"),
             "intang": two(AR07, "Purchase of trademarks and other intangible assets"), "debt": two(AR07, "Net borrowings")},
      2008: {"sales": two(AR08, "Net sales 30", r" 4\.9%"), "gross": two(AR08, "Gross proﬁt", r" 7\.7%"), "op": two(AR08, "Operating proﬁt", r" 12\.7% \(% of net sales\)"),
             "ni": two(AR08, "Net income attributable to shareholders", r" 16\.4%"), "pre": two(AR08, "Income before taxes", r" 11\.0%"), "tax": two(AR08, "Income taxes 28", r" 0\.4%"),
             "inv": two(AR08, "Inventories 8", r" 22\.5"), "cfo": two(AR08, "Net cash provided by operating activities"), "ppe": two(AR08, "Purchase of property, plant and equipment"),
             "intang": two(AR08, "Purchase of trademarks and other intangible assets"), "debt": two(AR08, "Net borrowings")},
      2006: {"sales": [over[2006]["sales"][y] for y in (2006, 2005)], "gross": [over[2006]["gross"][y] for y in (2006, 2005)], "op": [over[2006]["op"][y] for y in (2006, 2005)],
             "inv": [over[2006]["inv"][y] for y in (2006, 2005)]}}
ni06 = grab(AR06, r"Net income attributable to shareholders 6\) # #")
AC[2006].update(ni=ni06, pre=grab(AR06, r"Income before taxes 3\) 5\) # #"), tax=grab(AR06, r"Income taxes 3\) # #"), cfo=[AC[2007]["cfo"][1], None], ppe=[AC[2007]["ppe"][1], None],
                intang=[AC[2007]["intang"][1], None], debt=[AC[2007]["debt"][1], None])
assert AC[2007]["sales"] == [10299, 10084] and AC[2008]["sales"] == [10799, 10299] and AC[2007]["op"] == [949, 881] and AC[2008]["op"] == [1070, 949]
assert AC[2007]["gross"] == [4882, 4495] and AC[2008]["gross"] == [5256, 4882] and AC[2007]["debt"] == [1766, 2231] and AC[2008]["debt"] == [2189, 1766], AC
assert AC[2007]["ni"] == [551, 483] and AC[2008]["ni"] == [642, 551] and AC[2008]["inv"] == [1995, 1629] and AC[2007]["cfo"] == [780, 762] and AC[2008]["cfo"] == [497, 780]
SEG = {2007: grab(AR07, r"Net sales to third parties # # # # # # # #"), 2008: grab(AR08, r"Net sales to third parties # # # # # # # #")}
s6 = grab(AR06, r"Net sales to third parties # # # — # # # #")
SEG[2006] = s6[:3] + [None] + s6[3:]      # Reebok joined in February 2006: no prior year
DPS = {2006: grab(AR06, r"Dividend # 6\) 0\.325 29\.2%"), 2007: 0.50, 2008: grab(AR08, r"Dividend # 3\) 0\.50 0\.0%")}
quote(AR07, "Dividend 0.502) ) 0.42 19.0 %")      # the raised '2)' of the footnote runs into the figure: 0.50, + 19.0 %
quote(AR08, "mend paying a dividend of € 0.50 to our shareholders")
assert DPS == {2006: 0.42, 2007: 0.50, 2008: 0.50} and pct(0.50, 0.42) == 19.0, DPS

# ── currency-neutral sales growth and the adidas brand's order backlogs, as stated, whole percentages ──
CN = {2003: grab(AR03, r"Currency-neutral sales for the Group grew by #%"), 2004: grab(AR04, r"Currency-neutral sales for the Group grew by #%"),
      2005: grab(AR05, r"In 2005, Group sales increased #% on a currency-neutral"), 2006: 14.0,
      2007: grab(AR07, r"In 2007, Group revenues increased # % on a currency-neutral"), 2008: grab(AR08, r"In 2008, Group revenues increased #% on a currency-neutral")}
quote(AR06, "Sales for the adidas Group excluding Reebok")      # the sentence's two halves stand in one column of a two-column page
quote(AR06, "grew 14% on a currency-neutral basis.")
CN06_ALL = grab(AR07, r"Group sales growth \(currency-neutral\) # %")
BL = {2003: grab(AR03, r"adidas backlogs at the end of 2003 increased #% versus the prior year on a currency-neutral basis"),
      2004: grab(AR04, r"adidas backlogs at the end of 2004 increased #% versus the"), 2005: 8.0, 2006: 1.0, 2007: 17.0, 2008: -6.0}
for f, s in ((AR05, "Backlogs for the adidas brand at the end of 2005 increased"), (AR05, "8% versus the prior year on a currency-neutral basis. In euro"),
             (AR06, "Backlogs for the adidas brand at the end of 2006 increased"), (AR06, "1% versus the prior year on a currency-neutral basis. This"),
             (AR07, "brand at the end of 2007 increased 17 % versus the prior year"), (AR08, "adidas backlogs decrease 6% currency-neutral")):
    quote(f, s)
assert CN == {2003: 5, 2004: 7, 2005: 12, 2006: 14, 2007: 7, 2008: 9} and CN06_ALL == 53 and BL[2003] == 2 and BL[2004] == 9, (CN, CN06_ALL, BL)


# ── rule T: each change on one accounting basis, from the reports public on 2008-01-04 ──
def thresholds(vals, unit, lower):
    v = sorted(vals.values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
    r = lambda x: math.floor(x / unit + 0.5) * unit
    return {"BEAR": r(2 * worst - med), "BASE": r(worst), "BULL": r(med), "XBULL": r(best)}


k03 = {}      # 1997-2003 from the Annual Report 2003 (nine years, 2003 first)
nine = " ".join(["#"] * 9)
for k, lab in (("sales", "Net sales"), ("gross", "Gross profit"), ("op", "Operating profit"), ("inv", "Inventories")):
    k03[k] = dict(zip(range(2003, 1994, -1), grab(AR03, (r"P&L Data € in millions " if k == "sales" else "") + lab + " " + nine)))
i04 = {"sales": grab(AR04, r"Net sales # # 3\.4 Cost"), "gross": grab(AR04, r"Gross profit # # 8\.7 Selling"), "op": grab(AR04, r"Operating profit # # 18\.4 Goodwill"), "inv": grab(AR04, r"Inventories \(8\) # # \(0\.7\)")}
i05 = {"sales": grab(AR05, r"Net sales # # 13\.2% Cost"), "gross": grab(AR05, r"Gross proﬁt # # 13\.6% \(% of"), "op": grab(AR05, r"Operating proﬁt # # 21\.1% \(% of")}
assert i04["sales"] == [6478072, 6266800] and i04["op"] == [580178, 490014] and i05["sales"] == [6635631, 5860008] and i05["op"] == [707462, 584284], (i04, i05)
pair = lambda k, y: [k03[k][y - 1], k03[k][y]]
raw = {"backlog": {str(y): {"stated": BL[y]} for y in range(2003, 2007)}, "sales_cn": {str(y): {"stated": CN[y]} for y in range(2003, 2007)}, "gross_margin": {}, "inventory_gap": {}, "op_margin": {}}
for y in range(1998, 2007):
    src = (lambda k: pair(k, y)) if y < 2004 else (lambda k: [round(x / 1000, 3) for x in i04[k][::-1]]) if y == 2004 else (lambda k: [round(x / 1000, 3) for x in i05[k][::-1]]) if y == 2005 else (
        lambda k: AC[2006][k][::-1])
    raw["gross_margin"][str(y)] = {"sales_m": src("sales"), "profit_m": src("gross")}
    raw["op_margin"][str(y)] = {"sales_m": src("sales"), "profit_m": src("op")}
    if y != 2005:      # the inventories of 2004 still hold Salomon, those of 2005 do not: no change on one basis
        raw["inventory_gap"][str(y)] = {"inventories_m": src("inv"), "sales_m": src("sales")}


def value(r):
    if "stated" in r:
        return r["stated"]
    if "profit_m" in r:
        return round((r["profit_m"][1] / r["sales_m"][1] - r["profit_m"][0] / r["sales_m"][0]) * 10000, 1)
    return round((r["inventories_m"][1] / r["inventories_m"][0] - r["sales_m"][1] / r["sales_m"][0]) * 100, 2)


RULE_T = {}
for k, unit, lower in (("backlog", 1, False), ("gross_margin", 10, False), ("sales_cn", 1, False), ("inventory_gap", 1, True), ("op_margin", 10, False)):
    vals = {y: value(r) for y, r in raw[k].items()}
    RULE_T[k] = {"unit": unit, "lower_is_better": lower, "values": vals, "raw": raw[k], "source": "AD1-AD4", "thresholds": thresholds(vals, unit, lower)}

# ══════════════════════════════════════════════════════════════════
# 3. The history vintages
# ══════════════════════════════════════════════════════════════════
for f in (AR06, AR07, AR08):
    assert not re.search(r"(?i)\bcyclical", text(f)), (f, "read the wording first")
WHY = {2006: "its Annual Report 2006 describes sports footwear, apparel and equipment sold under adidas, Reebok and TaylorMade, and nowhere calls the business cyclical",
       2007: "'Failure to anticipate and respond' to 'changes in consumer demand is one of the most serious' threats to the industry (Annual Report 2007), which nowhere calls the business cyclical",
       2008: "'Failure to anticipate and respond to changes in consumer demand for sporting goods products is one of the most serious' threats to the industry (Annual Report 2008), "
             "which nowhere calls the business cyclical"}
for f, s in ((AR07, "Failure to anticipate and respond"), (AR07, "changes in consumer demand is one of the most serious"),
             (AR08, "Failure to anticipate and respond to changes in consumer demand for sporting goods products is one of the most serious")):
    quote(f, s)
NORM = ("diluted EPS as published, per share after the 4-for-1 split of June 2006: from continuing operations for 2004 and 2005 (Salomon sold), "
        "1998 before EUR 369M of acquired research written off")


def actuals(fy):
    l, a, m = f"FY{fy % 100:02d}", AC[fy], lambda x: f"€{x:,.0f}M"
    s, s0 = a["sales"]
    seg = SEG[fy]
    groups = [[n, seg[2 * i] / 1000, pct(seg[2 * i], seg[2 * i + 1]) if seg[2 * i + 1] else None] for i, n in enumerate(("adidas", "Reebok", "TaylorMade-adidas Golf"))]
    return {"prev_fy_op_margin": round(a["op"][0] / s * 100, 2), "prev_fy_op_margin_note": f"{l} operating profit {m(a['op'][0])} / sales {m(s)}", "prev_fy_net_margin": round(a["ni"][0] / s * 100, 2),
            "prev_fy_sales_growth": pct(s, s0), "prev_fy_op_growth": pct(*a["op"]), "prev_fy_eps_growth": pct(EPS[fy], EPS[fy - 1]), "tax_rate": round(a["tax"][0] / a["pre"][0], 4),
            "tax_note": f"{l} income taxes {m(a['tax'][0])} / income before taxes {m(a['pre'][0])}", "fcf_label": l, "cf_b": a["cfo"][0] / 1000,
            "fcf_b": round((a["cfo"][0] + a["ppe"][0] + a["intang"][0]) / 1000, 4), "net_debt_b": a["debt"][0] / 1000, "groups": groups,
            "groups_basis": f"{l} sales by brand segment, growth in euros"}


VINTAGES = []
for fy, f in ((2006, AR06), (2007, AR07), (2008, AR08)):
    ys = range(fy - 9, fy + 1)
    older = [SID[x] for x, y in ((AR03, 2002), (AR04, 2004), (AR05, 2004), (AR06, 2005), (AR07, 2006)) if y in ys and x != f and PUB(x) < PUB(f)]
    VINTAGES.append({
        "published": PUB(f), "sources": [SID[f]] + older, "company": "adidas AG", "exchange": "Xetra", "listed_symbol": "ADS", "fy_label": f"FY{fy % 100:02d}",
        "business_line": "sports footwear, apparel and equipment under the adidas, Reebok and TaylorMade-adidas Golf brands",
        "eps_normalized": {str(y): EPS[y] for y in ys}, "eps_reported": {str(y): REP[y] for y in ys}, "revenue_eur_b": {str(y): SALES[y] / 1000 for y in ys},
        "revenue_label": "net sales, from continuing operations from 2004, Reebok from February 2006 (the report's ten-year overview)", "shares_m": {str(y): SH[y] for y in ys},
        "margin_signal_name": "Operating margin change", **actuals(fy), "dividend_annual": DPS[fy], "dividend_note": f"the dividend for {fy}, as proposed", "kind": "DURABLE", "why": WHY[fy],
        "pe_window_start": f"{fy - 9}-01-01", "normalization": NORM})

# ══════════════════════════════════════════════════════════════════
# 4. The prints: the figures of the year so far, a full year or nine months (the annual reports print no fourth quarter)
# ══════════════════════════════════════════════════════════════════
S = lambda pat: de(S308, pat)
n_s = S(r"stieg der Konzernumsatz in Euro um 4% auf # Mrd\. EUR \(2007: # Mrd\. EUR\)")
n_cn = S(r"in den ersten neun Monaten 2008 währungsbereinigt um #%")
n_gm = S(r"Prozentpunkte auf #% \(2007: #%\)\. Dieser Neunmonatsrekord")
n_g = S(r"Bruttoergebnisses für den adidas Konzern um 8% auf # Mrd\. EUR \(2007: # Mrd\. EUR\)")
n_op = S(r"Das Betriebsergebnis des Konzerns stieg in den ersten neun Monaten 2008 um 8% auf # Mio\. EUR \(2007: # Mio\. EUR\)")
n_eps = S(r"Das verwässerte Ergebnis je Aktie stieg in den ersten neun Monaten 2008 um 13% auf # EUR \(2007: # EUR\)")
n_sh = S(r"des verwässerten Ergebnisses je Aktie belief sich auf # \(Durchschnitt im Jahr 2007: #\)")
n_inv = S(r"Monate 2008 um 14% auf # Mrd\. EUR \(2007: # Mrd\. EUR\)")
n_bl = S(r"2008 währungsbereinigt um #% über dem Vorjahr")
q3 = {"sales_m": [round(x * 1000) for x in S(r"Quartal 2008 in Euro um 5% auf # Mrd\. EUR \(2007: # Mrd\. EUR\)")], "gross_m": [round(x * 1000) for x in S(r"stieg um 6% auf # Mrd\. EUR \(2007: # Mrd\. EUR\)")],
      "op_m": S(r"geringfügig auf # Mio\. EUR \(2007: # Mio\. EUR\)")}
quote(S308, "adidas Konzern steigert Umsatz im dritten Quartal währungsbereinigt um 11%")
assert n_sh == [214671394, 219456361] and n_s == [8.225, 7.879] and n_cn == 11 and n_op == [963, 889] and n_eps == [2.78, 2.46] and n_inv == [1.812, 1.596] and n_bl == 4 and n_gm == [49.4, 47.7], (n_s, n_cn, n_op, n_eps, n_inv, n_bl)
k = lambda v: [round(x * 1000) for x in v]
RAW = {2006: {"sales": AC[2006]["sales"], "gross": AC[2006]["gross"], "op": AC[2006]["op"], "inv": AC[2006]["inv"], "eps": E06},
       2007: {**{x: AC[2007][x] for x in ("sales", "gross", "op", "inv")}, "eps": E07}, 2008: {**{x: AC[2008][x] for x in ("sales", "gross", "op", "inv")}, "eps": E08},
       "9M": {"sales": k(n_s), "gross": k(n_g), "op": n_op, "inv": k(n_inv), "eps": n_eps}}
MARGIN = S(r"operative Marge von annähernd #%")      # 'approaching' a figure is a level (retro/README.md, the NVDA and UNH readings)
assert MARGIN == 10.0
# quarter, source, period, raw key, currency-neutral growth, backlogs, diluted shares, what, guided operating margin
P = [("Q4 2006", AR06, "full year 2006", 2006, CN06_ALL, BL[2006], SH[2006], "annual report", None),
     ("Q4 2007", AR07, "full year 2007", 2007, CN[2007], BL[2007], SH[2007], "annual report", None),
     ("Q3 2008", S308, "first nine months of 2008", "9M", n_cn, n_bl, n_sh[0] / 1e6, "nine-month release", MARGIN),
     ("Q4 2008", AR08, "full year 2008", 2008, CN[2008], BL[2008], SH[2008], "annual report", None)]
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
DAY = {AR06: "2007-03-07", AR07: "2008-03-05", S308: "2008-11-06", AR08: "2009-03-04"}
NXT = {1: "Q2 {y} print (half-year results, August)", 2: "Q3 {y} print (nine-month results, November)", 3: "Q4 {y} print (annual results, March)", 4: "Q1 {n} print (first-quarter results, May)"}
PRINTS = []
for quarter, f, span, key, cn, bl, sh, what, mg in P:
    qn, y, r, day = int(quarter[1]), int(quarter[3:]), RAW[key], DAY[f]
    m = lambda x, i: r[x][i] / r["sales"][i] * 100
    PRINTS.append({
        "quarter": quarter, "fy": y, "q": qn, "published": PUB(f), "source": SID[f], "release": f"{MON[int(day[5:7]) - 1]} {int(day[8:])}, {what}", "release_time": SOURCES[SID[f]]["filed"],
        "raw": {x: list(v) for x, v in r.items()}, "span": span, "sales_b": r["sales"][0] / 1000, "sales_pct": pct(*r["sales"]), "cn_pct": cn, "backlog_pct": bl,
        "gross_margin": round(m("gross", 0), 2), "gross_margin_bp": round((m("gross", 0) - m("gross", 1)) * 100, 1), "op_margin": round(m("op", 0), 2), "op_margin_bp": round((m("op", 0) - m("op", 1)) * 100, 1),
        "inventory_pct": pct(*r["inv"]), "inventory_gap": round((r["inv"][0] / r["inv"][1] - r["sales"][0] / r["sales"][1]) * 100, 1), "eps": r["eps"][0], "eps_prior": r["eps"][1], "eps_pct": pct(*r["eps"]),
        "shares_m": round(sh, 3), "margin_guide": mg, "next_print": NXT[qn].format(y=y, n=y + 1)})
# six releases whose documents were not reached: the builder refuses the dates on which one of them is the latest published. The days are those of the reports' calendars
UNREACHED = [{"quarter": q, "published": nxt(day), "released": day, "what": what, "evidence": ev} for q, day, what, ev in (
    ("Q3 2007", "2007-11-08", "nine-month 2007 results", "Financial Calendar 2007 of the Annual Report 2006 (AD4)"),
    ("Q1 2008", "2008-05-06", "first-quarter 2008 results", "Financial Calendar 2008 of the Annual Report 2007 (AD5)"),
    ("Q2 2008", "2008-08-05", "half-year 2008 results", "Financial Calendar 2008 of the Annual Report 2007 (AD5)"),
    ("Q1 2009", "2009-05-05", "first-quarter 2009 results", "Financial Calendar 2009 of the Annual Report 2008 (AD7)"),
    ("Q2 2009", "2009-08-05", "half-year 2009 results", "Financial Calendar 2009 of the Annual Report 2008 (AD7)"),
    ("Q3 2009", "2009-11-04", "nine-month 2009 results", "Financial Calendar 2009 of the Annual Report 2008 (AD7)"))]
quote(AR06, "November 8 » Nine Months 2007 Results")

# ══════════════════════════════════════════════════════════════════
# 5. Outlooks (words, one-sided bounds, a gross margin range: no field), dividends, notes
# ══════════════════════════════════════════════════════════════════
GUIDES = [
    {"fy": 2007, "published": PUB(AR06), "source": SID[AR06], "doc": "Annual Report 2006", "words": "currency-neutral sales up at a mid-single-digit rate, gross margin 45-47%, operating margin around 9%, net income growth approaching 15%"},
    {"fy": 2008, "published": PUB(AR07), "source": SID[AR07], "doc": "Annual Report 2007", "words": "currency-neutral sales growth 'high-single-digit', gross margin '47.5 to 48 %', operating margin 'at least 9.5 %', net income growth 'at least 15 %'"},
    {"fy": 2008, "published": PUB(S308), "source": SID[S308], "doc": "nine-month 2008 release",
     "words": "currency-neutral sales growth at a high-single-digit rate, gross margin above 48.0%, operating margin approaching 10.0% ('annähernd 10,0%'), net income up at least 15%"},
    {"fy": 2009, "published": PUB(AR08), "source": SID[AR08], "doc": "Annual Report 2008", "words": "'Low- to mid-single-digit currency-neutral sales decline', gross margin, operating margin and net income to decline"}]
for f, s in ((AR06, "currency-neutral sales at a mid-single-digit rate, driven by"), (AR07, "Currency-neutral sales growth high-single-digit"), (AR07, "Gross margin 47.5 to 48 %"),
             (AR07, "Operating margin at least 9.5 %"), (AR07, "Net income growth at least 15 %"), (AR08, "Low- to mid-single-digit currency-neutral sales decline"),
             (AR08, "Operating margin decline"), (AR08, "Net income decline"), (S308, "Umsatzwachstum auf währungsbereinigter Basis im hohen einstelligen Prozentbereich"),
             (S308, "voraussichtlich über 48,0% liegen"), (S308, "Steigerung um mindestens 15% gegenüber dem Wert von 551 Mio. EUR im Jahr 2007")):
    quote(f, s)
DIVS = [{"published": PUB(f), "source": SID[f], "annual": DPS[y], "note": f"the dividend for {y}, as proposed"} for y, f in ((2006, AR06), (2007, AR07), (2008, AR08))]
note = lambda kind, f, t: {"kind": kind, "published": PUB(f), "source": SID[f], "text": t}
NOTES = [
    note("buyback", BB1, "Share buyback (29 January 2008): up to 5% of the share capital, at most 10,182,248 shares, for up to €420M, to be cancelled"),
    note("reebok", AR07, "Reebok: order backlogs down 8% currency-neutral at the end of 2007 (the brand's own shops are not in them); sales €2,333M, operating margin 4.7%"),
    note("next_year", AR07, "2009 targets (Annual Report 2007): currency-neutral sales growth 'high-single-digit', operating margin 'approx. 11 %', net income growth 'double-digit'"),
    note("buyback", BB2, "Share buyback ended (27 October 2008): 10,182,248 shares bought between 30 January and 22 October 2008 at €40.21 on average, €409M in all"),
    note("reebok", S308, "Reebok: order backlogs down 13% currency-neutral at the end of September 2008; sales down 2% currency-neutral in the nine months"),
    note("next_year", S308, "2009: the company withdraws its financial targets for 2009, for lack of visibility, and plans to give an outlook in March 2009"),
    note("reebok", AR08, "Reebok: order backlogs down 17% currency-neutral at the end of 2008; sales €2,148M, an operating loss of €7M"),
    note("next_year", AR08, "2010 (Annual Report 2008): assuming an improving global economy, the company is confident to increase sales and earnings per share compared to 2009"),
    note("ashworth", AR08, "Ashworth, Inc., a golf apparel company, was acquired in November 2008 and is consolidated in TaylorMade-adidas Golf")]
for f, s in ((BB1, "von bis zu 5 % des Grundkapitals (bis zu 10.182.248 Aktien) zu Anschaffungskosten in Höhe von insgesamt bis zu EUR 420 Mio."),
             (BB2, "insgesamt 10.182.248 Aktien zu einem Gesamtpreis von 409.386.896,07 EUR"), (BB2, "durchschnittlichen Kaufpreis pro Aktie von 40,21 EUR"),
             (AR07, "logs at the end of 2007 were down 8 % versus the prior year"), (AR07, "Operating margin approx. 11 %"), (AR07, "Net income growth double-digit"),
             (S308, "13% unter dem Vorjahresniveau"), (S308, "das Reebok Segment verzeichnete einen Rückgang um 2%"), (S308, "Finanzprognosen für das Jahr 2009 zurückzunehmen"),
             (AR08, "down 17% versus the prior year. In euro terms, this repre-"), (AR08, "ing an improving global economy, we are conﬁdent to increase"), (AR08, "sales and earnings per share compared to 2009. We believe"),
             (AR08, "Ashworth (acquired in November 2008)")):
    quote(f, s)

# ══════════════════════════════════════════════════════════════════
# 6. The price series against the reports: year-end prices per share after the split
# ══════════════════════════════════════════════════════════════════
yp = {}
for f, y1 in ((AR06, 2006), (AR07, 2007), (AR08, 2008)):
    v = grab(f, r"Share price at year-end \(in €\) " + ten)
    yp[SID[f]] = {str(y1 - i): x for i, x in enumerate(v)}
PRICE = {"note": ("Yahoo's ADS.DE is Xetra's close in euros, adjusted for the 4-for-1 split of 6 June 2006 (the one factor it lists). The year-end prices of 2000-2008 equal the ten-year overview of the "
                  "Annual Report 2008 to the cent, and 1998's that of the Annual Report 2007 (the Annual Report 2006 prints 22.73); 1999 differs by a few tens of cents (another closing price)"),
         "year_end": {SID[AR07]: {"1998": yp[SID[AR07]]["1998"]}, SID[AR08]: yp[SID[AR08]]}, "tolerance": {"1999": 0.30}}

FACTS = {"_doc": ("adidas AG (Xetra: ADS) 2008-2009, generated by retro/generators/ads/gen_ads.py from the company's annual reports and ad hoc releases (retro/README.md, 'ADS'). "
                  "Method r2. Do not edit by hand."),
         "ticker": "ADS", "sources": SOURCES, "history_vintages": VINTAGES, "prints": PRINTS, "unreached_prints": UNREACHED, "guides": GUIDES, "dividends": DIVS, "notes": NOTES,
         "events": [], "company_names": [], "distributions": [], "theme_reads": [],
         "splits": [{"effective": "2006-06-06", "ratio": SPLIT, "source": SID[AR07], "published": PUB(AR07), "note": "per-share figures and share counts of the reports for 2003-2005 are restated in this sheet"}],
         "rule_t": RULE_T, "price_basis": PRICE, "release_dates": DATES, "q3_2008": q3}
out = json.dumps(FACTS, ensure_ascii=False, indent=1) + "\n"
n = sum(len(v) for v in CHECKLIST.values())
if CHECK:
    same = open(OUT, encoding="utf-8").read() == out
    print("identical" if same else "DIFFERS", n, "strings")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
with open(os.path.join(D, "checklist_ads.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
print(OUT, len(PRINTS), "prints", len(VINTAGES), "vintages", n, "strings")
for k_, r_ in RULE_T.items():
    print(k_, r_["values"], r_["thresholds"])
