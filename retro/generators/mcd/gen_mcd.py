#!/usr/bin/env python3
"""Generate retro/facts/MCD.json (2008-2009) from McDonald's Corporation's own filings (edgar.py's converted documents).

Every figure is read from its own labelled row of a named filing; every margin, change and rule-T value is computed, never typed; every quoted
sentence is asserted word for word in its own filing and written to the verbatim checklist (retro/tools/verbatim.py). Only filings public by
2009-12-31 are cited. The downloads (keep them outside the repository):

    python3 retro/tools/edgar.py index 63908 DIR
    python3 retro/tools/edgar.py fetch 63908 DIR --from 1998-01-01 --to 2006-12-31 --forms 10-K 10-K405
    python3 retro/tools/edgar.py fetch 63908 DIR --from 2002-01-01 --to 2003-02-28 --forms 8-K --acc 0000950168-02-000062 0001047469-03-002818
    python3 retro/tools/edgar.py fetch 63908 DIR --from 2007-01-01 --to 2009-12-31 --forms 8-K 10-K 10-Q

    python3 -I retro/generators/mcd/gen_mcd.py --filings DIR [--out retro/facts/MCD.json] [--check]
    python3 -I retro/tools/verbatim.py DIR/checklist_mcd.json

A later range: extend SRC (sources), TENK (vintages), REL (releases), DIV (dividends), QW (words on one quarter) and MONTHS, and move CUT.
"""
import argparse
import datetime as dt
import glob
import json
import math
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True)
_ap.add_argument("--out", default=os.path.join(REPO, "retro", "facts", "MCD.json"))
_ap.add_argument("--check", action="store_true", help="compare with the sheet on disk, write nothing")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET, CUT, CIK = ZoneInfo("America/New_York"), "2009-12-31", 63908
FILED = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("MCD")
_q = chart["indicators"]["quote"][0]
_day = lambda t: dt.datetime.fromtimestamp(t + chart["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
PX = {_day(t): (h, l, c) for t, h, l, c in zip(chart["timestamp"], _q["high"], _q["low"], _q["close"]) if c is not None}
TDAYS = sorted(PX)
CHECK, TEXT = {}, {}


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def text(p):
    if p not in TEXT:
        raw = open(p, encoding="utf-8" if p.endswith(".rows.txt") else "latin-1", errors="replace").read()
        TEXT[p] = (re.sub(r"\s+", " ", raw), raw.split("\n"))
    return TEXT[p]


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    assert re.sub(r"\s+", " ", s) in text(p)[0], (p, s[:140])
    CHECK.setdefault(p, []).append(s)
    return s


def find(p, pattern):
    """The one sentence of the filing that matches a pattern (whitespace collapsed), as a quotation."""
    hits = {m.group(0) for m in re.finditer(pattern, text(p)[0])}
    assert len(hits) == 1, (p, pattern, hits)
    return quote(p, hits.pop())


FIG = re.compile(r"\(?\$?\s?\d[\d,]*\.?\d*\)?|\(?\$?\s?\.\d+\)?|(?<=\s)[—–-](?=\s|$|%)")
NOTE = re.compile(r"\(\d+(,\s?\d+)*\)|/\(\d+\)/|\*+")             # footnote marks: (1), (1,2), /(1)/, **


def nums(x, notes=False):
    """The figures of a row after its label, in order: parentheses are negative, a dash is zero; footnote marks removed when notes=True."""
    x = re.sub(r"\s+", " ", x)
    if notes:
        x = NOTE.sub(" ", x)
    out = []
    for m in FIG.finditer(" " + x + " "):
        t = m.group(0).strip()
        if t in "—–-":
            out.append(0.0)
            continue
        v = float(t.strip("()").replace("$", "").replace(",", "").replace(" ", ""))
        out.append(-v if t.startswith("(") else v)
    return out


def row(p, label, n=None, after=None, nth=0, notes=False, has=None):
    """The figures of the nth row that starts with `label` (a regular expression) after the line matching `after`; `has`: figures the row must
    begin with (how a 'Total' row is told from the others). The row goes to the checklist."""
    lines = text(p)[1]
    i0 = next(i for i, x in enumerate(lines) if re.search(after, x)) + 1 if after else 0
    hits = []
    for x in lines[i0:]:
        m = re.match(r"\s*(?:" + label + r")\s*(?=[|$.\d(\s])", x)
        if m:
            v = nums(x[m.end():].lstrip(". "), notes)
            if v and (n is None or len(v) == n) and (has is None or v[:len(has)] == has):
                hits.append((re.sub(r"\s+", " ", x).strip(), v))
    assert len(hits) > nth, (os.path.basename(os.path.dirname(p)), label, after, has, n)
    CHECK.setdefault(p, []).append(hits[nth][0])
    return hits[nth][1]


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): at or after 16:00 ET, the next trading day; 00:00 ET (EDGAR gives the date only)
    counts as before the open."""
    r = FILED[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) == (0, 0):
        when = f"filed {r[0]} (EDGAR gives the date only; counted as before the open)"
    elif (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    elif (t.hour, t.minute) < (16, 0):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    else:
        day = min(d for d in TDAYS if d > day)
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    assert day <= CUT, acc
    return day, when


SOURCES = {}


def src(sid, acc, title, supports):
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


r2 = lambda x: round(x + 1e-9, 2) + 0.0
bp = lambda a, b: round((b - a) * 1e4 + 0.0, 1) + 0.0
half = lambda x, u: math.floor(x / u + 0.5) * u
NAME = "McDonald's Corporation"

# ── sources: the annual reports ──
K = {}
for y, sid, acc, pat, sup in (
        (1997, "MC1", "0000950131-98-002152", "10-K__1", "rule T: 1997 against 1996 (margins)"),
        (1998, "MC2", "0000950131-99-001938", "10-K__1", "1998 EPS and operating income without the Made For You costs and the special charge; rule T: growth in constant currencies 1997"),
        (1999, "MC3", "0000950131-00-002087", "10-K__1", "rule T: 1998 against 1997 (margins), growth in constant currencies 1998 and 1999; 1997-1998 diluted shares"),
        (2000, "MC4", "0000950131-01-500282", "10-K405__*.rows.txt", "rule T: 1999 against 1998 (margins); 1999 diluted shares"),
        (2001, "MC5", "0000950131-02-001095", "10-K405__d10k405.txt", "rule T: 2000 against 1999 (margins), growth in constant currencies 2000"),
        (2002, "MC7", "0001047469-03-008450", "10-K__*.rows.txt", "rule T: 2001 against 2000 (margins), growth in constant currencies 2001; 2000 diluted shares"),
        (2003, "MC9", "0001193125-04-035282", "10-K__*.rows.txt", "rule T: 2002 against 2001 (margins), 2001 comparable sales, 2002 revenue growth in constant currencies; special charges of 2001 and 2002; 2001 diluted shares"),
        (2004, "MC10", "0001193125-05-042609", "10-K__*.rows.txt", "rule T: 2003 against 2002 (margins), 2002 comparable sales, 2002 Systemwide sales and 2003 revenue growth in constant currencies; 2002 diluted shares"),
        (2005, "MC11", "0001193125-06-039862", "10-K__*.rows.txt", "rule T: 2004 against 2003 (margins), 2003 comparable sales, growth in constant currencies 2003 and 2004; 2003 diluted shares"),
        (2006, "MC12", "0001193125-07-039707", "10-K__*.rows.txt", "history vintage FY2006 (1997-2006); rule T: 2005 and 2006; segments; the 'why'"),
        (2007, "MC13", "0001193125-08-037220", "10-K__*.rows.txt", "history vintage FY2007 (1998-2007), 2007 without the Latam transaction; segments; the 'why'"),
        (2008, "MC14", "0001193125-09-037008", "10-K__*.rows.txt", "history vintage FY2008 (2003-2008); segments; the 'why'")):
    form = "10-K405" if "405" in pat else "10-K"
    K[y] = (src(sid, acc, f"{NAME} FY{y} {form}", sup), path(acc, pat))
R01 = (src("MC6", "0000950168-02-000062", f"{NAME} Q4 2001 results release (8-K)", "2001 EPS and operating income excluding special items"), path("0000950168-02-000062", "EX-99__dex99.txt"))
R02 = (src("MC8", "0001047469-03-002818", f"{NAME} Q4 2002 results release (8-K)", "2002 EPS excluding charges"), path("0001047469-03-002818", "EX-99__*.rows.txt"))

# ── sources: the earnings releases (Exhibits 99.1 and 99.2 of the 8-Ks) ──
REL = [("Q2 FY07", "MC15", "0001193125-07-160296"), ("Q3 FY07", "MC16", "0001193125-07-221662"), ("Q4 FY07", "MC17", "0001193125-08-012822"),
       ("Q1 FY08", "MC18", "0001193125-08-086268"), ("Q2 FY08", "MC19", "0001193125-08-155798"), ("Q3 FY08", "MC20", "0001193125-08-214007"),
       ("Q4 FY08", "MC21", "0001193125-09-010789"), ("Q1 FY09", "MC22", "0001193125-09-084129"), ("Q2 FY09", "MC23", "0001193125-09-153602"),
       ("Q3 FY09", "MC24", "0001193125-09-211569")]
for q, sid, acc in REL:
    src(sid, acc, f"{NAME} {q[:2]} 20{q[-2:]} results release and supplemental information (8-K)", f"{q} revenue, margins, comparable sales, EPS; outlook")
DIV = [("MC25", "0000063908-07-000052", 0.375, "$1.50 a year, declared once for 2007", "today declared an annual cash dividend of $1.50 per share"),
       ("MC17", "0001193125-08-012822", 0.375, "$0.375 a quarter, the first quarterly dividend", "declared a dividend for the first quarter of 2008 of $0.375 per share"),
       ("MC26", "0000063908-08-000025", 0.50, "$0.50 a quarter", "The new quarterly dividend of $0.50 per share is equivalent to $2.00 per share annually"),
       ("MC27", "0000063908-09-000032", 0.55, "$0.55 a quarter", "The new quarterly dividend of $0.55 per share is equivalent to $2.20 per share annually")]
DIVIDENDS = []
for sid, acc, q_, note, words in DIV:
    p = path(acc, "EX-99.1__*.rows.txt" if acc.startswith("0001193125") else "EX-99*.rows.txt")
    quote(p, words)
    s = "MC17" if acc == "0001193125-08-012822" else src(sid, acc, f"{NAME} dividend release (8-K)", note)
    DIVIDENDS.append({"published": SOURCES[s]["published"], "source": s, "quarterly": q_, "note": f"{note} ('{words}')"})

# ── the 10-Ks' tables: the 11-year (FY2008: 6-year) summary, the statement of income, growth in constant currencies, comparable sales ──
IS, SUMM = {}, {}
for y, (sid, p) in K.items():
    lab = {"sales": "Sales by Company-operated restaurants", "rev": "(?i:Total revenues)", "op": "(?i:Operating income)(?!.*%)"}
    v = {}
    v["rev"] = row(p, lab["rev"], 3 if y > 1997 else 3, after=r"(?i)Sales by Company-operated restaurants[ .|$]+\d[\d,]*\.\d")
    v["sales"] = [x for x in row(p, lab["sales"] + r"(?=[ .|$]+\d[\d,]*\.\d)", 3)]
    if y <= 1998:                                    # the plain-text statements print the restaurants' total on a line without a label
        v["cost"] = [sum(c) for c in zip(row(p, "Food and packaging", 3), row(p, "Payroll and (?:other )?employee benefits", 3), row(p, "Occupancy and other operating expenses", 3))]
    elif y in (1999, 2000, 2001):
        v["cost"] = row(p, "Total Company-operated restaurant expenses", 3)
    else:
        aft = r"^Sales by Company-operated restaurants \| \$?\d+,\d+\.\d"
        v["cost"] = [sum(c) for c in zip(row(p, "Food & paper", 3, after=aft), row(p, "Payroll & employee benefits", 3, after=aft), row(p, "Occupancy & other operating expenses", 3, after=aft))]
    v["op"] = next(o for o in (row(p, "(?i:Operating income)", 3, after=r"(?i)Sales by Company-operated restaurants[ .|$]+\d[\d,]*\.\d", nth=k) for k in range(3)) if all(x != int(x) or x > 999 for x in o))
    v["shares"] = row(p, r"(?i:Weighted.average (?:common )?shares(?: outstanding)?[–—-]+diluted)", 3, after=r"(?i)Sales by Company-operated restaurants[ .|$]+\d[\d,]*\.\d")
    assert all(300 < s < 2000 for s in v["shares"]) and all(5000 < r < 30000 for r in v["rev"]), (y, v)
    IS[y] = {k: dict(zip((y, y - 1, y - 2), x)) for k, x in v.items()}
for y, n in ((2006, 11), (2007, 11), (2008, 6)):
    sid, p = K[y]
    aft = rf"{n}-YEAR SUMMARY"
    ys = [y - i for i in range(n)]
    g = lambda label: dict(zip(ys, row(p, label, n, after=aft, notes=True)))
    SUMM[y] = {"rev": g("Total revenues"), "eps": g("Income from continuing operations[–-]diluted"), "cfo": g("Cash provided by operations"), "capex": g("Capital expenditures"),
               "debt": g("Total debt"), "equity": g("Total shareholders’ equity"), "restaurants": g("Total Systemwide restaurants")}
    for z in IS[y]["rev"]:                          # the summary and the statement of the same 10-K agree
        assert abs(SUMM[y]["rev"][z] - IS[y]["rev"][z]) <= 0.51, (y, z)

# growth in constant currencies and comparable sales, each year from the latest 10-K public on 2008-01-04 that prints it
CC, COMPS = {"revenue": {}, "systemwide": {}}, {}
t = K[1998][1]
v = row(t, r"Systemwide sales(?=\s+\$36\.0)", 8); assert v == [36.0, 7, 33.6, 6, 37.0, 10, 35.0, 10]
CC["systemwide"][1997] = (v[7], K[1998][0])
v = row(t, r"Revenues(?=\s+12\.4)", 8); assert v[:2] == [12.4, 9]
CC["revenue"][1997] = (v[7], K[1998][0])
t = K[1999][1]
for k, lab in (("systemwide", "Systemwide sales"), ("revenue", "Total revenues")):
    v = row(t, lab, 6, after="^Constant currency operating results")
    CC[k][1999], CC[k][1998] = (v[2], K[1999][0]), (v[5], K[1999][0])
t = K[2001][1]
v = row(t, "Total", 7, has=[40630.0]); CC["systemwide"][2000] = (v[5], K[2001][0]); assert v[3] == 40181
v = row(t, "Total", 7, has=[14870.0]); CC["revenue"][2000] = (v[5], K[2001][0]); assert v[3] == 14243
t = K[2002][1]
v = row(t, "Total revenues", 7, has=[15406.0]); CC["revenue"][2001] = (v[5], K[2002][0]); assert v[3] == 14870
t = K[2003][1]
v = row(t, "Total", 7, has=[17140.0]); CC["revenue"][2002] = (v[6], K[2003][0])
v = row(t, "Total", 6, has=[11.0, 2.0, 1.0]); CC["systemwide"][2001] = (v[5], K[2003][0])
v = row(t, "Total", 3, has=[2.4]); COMPS[2001] = (v[2], K[2003][0])
t = K[2004][1]
v = row(t, "Total", 7, has=[19065.0]); CC["revenue"][2003] = (v[6], K[2004][0])
v = row(t, "Total", 6, has=[12.0, 11.0, 2.0]); CC["systemwide"][2002] = (v[5], K[2004][0])
v = row(t, "Total", 3, has=[6.9]); COMPS[2002] = (v[2], K[2004][0])
t = K[2005][1]
v = row(t, "Total", 7, has=[20460.0]); CC["revenue"][2004] = (v[6], K[2005][0])
v = row(t, "Total", 6, has=[6.0, 12.0, 11.0]); CC["systemwide"][2004], CC["systemwide"][2003] = (v[4], K[2005][0]), (v[5], K[2005][0])
v = row(t, "Total", 3, has=[3.9]); COMPS[2003] = (v[2], K[2005][0])
t = K[2006][1]
v = row(t, "Total", 7, has=[21586.0]); CC["revenue"][2006], CC["revenue"][2005] = (v[5], K[2006][0]), (v[6], K[2006][0])
v = row(t, "Total", 4, has=[7.0, 6.0]); CC["systemwide"][2006], CC["systemwide"][2005] = (v[2], K[2006][0]), (v[3], K[2006][0])
v = row(t, "Total", 3, has=[5.7]); COMPS[2006], COMPS[2005], COMPS[2004] = [(x, K[2006][0]) for x in v]

# ── one-off items: operating income without them where the company publishes it (1998, 2001) or lists them on the same line (2002) ──
quote(K[1998][1], "The following table presents the reported and constant currency results for 1998 and 1997, excluding Made For You costs and special charges:")
v = row(K[1998][1], r"common share-diluted(?=\s+1\.26)", 8); assert v[0] == 1.26 and v[2] == 1.15
row(K[1998][1], "OPERATING INCOME", 5, has=[3084.0])
sp96 = row(K[1998][1], "Special charges", 2)                                 # 1998 and 1996; the same 10-K's adjusted 1996 operating income is $2,705M
assert sp96 == [160.0, 72.0] and abs(IS[1998]["op"][1996] + 72.0 - 2705) < 0.5
EX96 = {"charges_m": 72.0}
EX = {1998: {"eps": v[0], "eps_source": K[1998][0], "charges_m": 161.6 + 160.0, "charges_note": "Made For You costs $161.6M and the special charge $160.0M", "source": K[1999][0]}}
x98 = text(K[1999][1])[0]
assert re.search(r"Made For You costs[ .]+18\.9 161\.6", x98) and re.search(r"Special charge[ .]+160\.0", x98)
quote(R01[1], "Excluding the previously announced special items (see tables below), diluted net income per common share was 34 cents for the quarter and $1.36 for the year.")
v = row(R01[1], "Operating income", 4, has=[3074.6, 3329.7])
sp = row(K[2003][1], "Total special charges", 3); assert sp == [407.6, 853.2, 377.6]
assert abs(IS[2003]["op"][2001] + sp[2] - v[0]) < 0.11                      # the 10-K's charges bridge to the release's figure
EX[2001] = {"eps": 1.36, "eps_source": R01[0], "charges_m": sp[2], "charges_note": "special charges $377.6M", "source": K[2003][0]}
quote(R02[1], "Excluding charges, the Company recorded earnings per share of $.25 for the quarter and $1.32 for the year before the cumulative effect of an accounting change.")
v = row(R02[1], "Adjusted constant currency", 6, has=[563.3]); c = row(R02[1], "Currency effect", 2, has=[-43.5])
assert abs(v[3] - c[1] - (IS[2003]["op"][2002] + sp[1])) < 0.11             # the release's adjusted figure, before its currency effect
EX[2002] = {"eps": 1.32, "eps_source": R02[0], "charges_m": sp[1], "charges_note": "special charges $853.2M", "source": K[2003][0]}

# ── rule T ──
V0 = range(1997, 2007)
RAW = {"comps": {y: {"comps": COMPS[y][0], "source": COMPS[y][1]} for y in sorted(COMPS)},
       "revenue_cc": {y: {"growth": CC["revenue"][y][0], "source": CC["revenue"][y][1]} for y in V0},
       "systemwide_cc": {y: {"growth": CC["systemwide"][y][0], "source": CC["systemwide"][y][1]} for y in V0},
       "restaurant_margin": {}, "op_margin": {}}
for y in V0:                                       # the latest 10-K public on 2008-01-04 (FY2006 at the latest) that reports both years
    k = min(y + 1, 2006)
    s = IS[k]
    RAW["restaurant_margin"][y] = {"sales_m": [s["sales"][y - 1], s["sales"][y]], "expenses_m": [round(s["cost"][y - 1], 1), round(s["cost"][y], 1)], "source": K[k][0]}
    RAW["op_margin"][y] = {"revenue_m": [s["rev"][y - 1], s["rev"][y]], "op_income_m": [s["op"][y - 1], s["op"][y]],
                           "charges_m": [round((EX96 if z == 1996 else EX.get(z, {})).get("charges_m", 0.0), 1) for z in (y - 1, y)], "source": K[k][0]}
VAL = {"comps": {y: r["comps"] for y, r in RAW["comps"].items()},
       "revenue_cc": {y: r["growth"] for y, r in RAW["revenue_cc"].items()}, "systemwide_cc": {y: r["growth"] for y, r in RAW["systemwide_cc"].items()},
       "restaurant_margin": {y: bp(1 - r["expenses_m"][0] / r["sales_m"][0], 1 - r["expenses_m"][1] / r["sales_m"][1]) for y, r in RAW["restaurant_margin"].items()},
       "op_margin": {y: bp((r["op_income_m"][0] + r["charges_m"][0]) / r["revenue_m"][0], (r["op_income_m"][1] + r["charges_m"][1]) / r["revenue_m"][1]) for y, r in RAW["op_margin"].items()}}
RULE_T = {}
for k, u in (("comps", 1), ("restaurant_margin", 10), ("revenue_cc", 1), ("systemwide_cc", 1), ("op_margin", 10)):
    v = sorted(VAL[k].values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    RULE_T[k] = {"unit": u, "lower_is_better": False, "values": {str(y): x for y, x in VAL[k].items()}, "raw": {str(y): x for y, x in RAW[k].items()},
                 "thresholds": {"BEAR": half(v[0] - (med - v[0]), u), "BASE": half(v[0], u), "BULL": half(med, u), "XBULL": half(v[-1], u)}}
RULE_T["comps"]["note"] = "2001-2006: no 10-K before FY2003 prints a comparable-sales figure for the whole company"

# ── the history vintages ──
LATAM = "the figure 'Excluding Latam Transaction' ($1.30 of net expense on the sale of 18 Latin American and Caribbean markets; $1.93 reported), with a $0.26 income tax benefit left in"
SEG = {2006: ("U.S.", "Europe", "APMEA", "Latin America", "Canada", "Corporate & Other"), 2007: ("U.S.", "Europe", "APMEA", "Other Countries & Corporate"),
       2008: ("U.S.", "Europe", "APMEA", "Other Countries & Corporate")}
FULL = {"U.S.": "United States", "Other Countries & Corporate": "Other Countries/Corp."}
WHY = {}
for y, share in ((2006, "Franchisees and affiliates operated about 75% of McDonald’s restaurants at year-end 2006."),
                 (2007, "Franchisees and affiliates operated 78% of the restaurants at year-end 2007."),
                 (2008, "Franchisees operated 80% of the restaurants at year-end 2008.")):
    p = K[y][1]
    WHY[y] = (f"A global fast-food franchisor that also runs restaurants itself (the FY{y} 10-K: '{quote(p, share)}'). The same 10-K calls its market 'highly fragmented and "
              "competitive' and says 'Unfavorable conditions can depress sales in a given market'. It does not say demand is cyclical, and no disruption theme is live for a restaurant company")
    assert "cyclical" not in text(p)[0].lower()
    quote(p, "highly fragmented and competitive"); quote(p, "Unfavorable conditions can depress sales in a given market")
VINT = []
for y in (2006, 2007, 2008):
    sid, p = K[y]
    ys = [y - 9 + i for i in range(10)]
    latest = lambda z: y if z in SUMM[y]["eps"] else y - 1                 # the FY2008 10-K's summary starts with 2003
    eps, eps_src, reported, shares, sh_src = {}, {}, {}, {}, {}
    for z in ys:
        s = latest(z)
        reported[z] = SUMM[s]["eps"][z]
        eps[z], eps_src[z] = (EX[z]["eps"], EX[z]["eps_source"]) if z in EX else (reported[z], K[s][0])
        w = min(z + 2, y) if min(z + 2, y) in IS else y
        shares[z], sh_src[z] = IS[w]["shares"][z], K[w][0]
    notes = [f"{z} ${EX[z]['eps']:.2f}, the company's figure without {EX[z]['charges_note'].split(' $')[0]} ({EX[z]['eps_source']}; ${reported[z]:.2f} reported)" for z in ys if z in EX]
    notes[:] = [n.replace("without Made For You costs", "without the Made For You costs and the special charge").replace("without special charges", "without its special items") for n in notes]
    op, rev = IS[y]["op"][y], IS[y]["rev"][y]
    opn = f"FY{y % 100:02d} operating income over total revenues ({sid})"
    pre = row(p, "Income from continuing operations before provision for income taxes", 3); tax = row(p, "Provision for income taxes", 3)
    trate, tnote = tax[0] / pre[0], f"FY{y % 100:02d} provision over income from continuing operations before taxes ({sid})"
    if y >= 2007:
        aft = "2007 Excluding Latam Transaction"
        v = row(p, r"Continuing operations\**", 5 if y == 2007 else 7, after=aft, has=[1.93] if y == 2007 else [3.76], notes=True)
        ex07 = v[2] if y == 2007 else v[3]
        assert ex07 == 3.23 and (y == 2007 and v[1] == -1.30 or v[2] == -1.30)
        eps[2007], eps_src[2007] = ex07, sid
        notes.append(f"2007 ${ex07:.2f}, {LATAM} ({sid})")
        find(p, r"\$0\.26 per share of income tax benefit resulting from the completion of (?:the Internal Revenue Service’s \(IRS\)|an Internal Revenue Service \(IRS\)) examination")
    if y == 2008:
        quote(p, "$0.09 per share gain on the sale of the Company’s minority interest in Pret A Manger")
        notes.append(f"2008 ${eps[2008]:.2f} as reported ({sid}), with a $0.09 gain on the sale of the interest in Pret A Manger that no published figure leaves out")
    if y == 2007:                                                        # the year on the same basis: operating income and tax without the transaction
        v = row(p, r"Total excluding Latam transaction\*", 7, has=[5520.0]); op = v[0]
        opn += ", without the Latam transaction as the 10-K shows it"
        quote(p, "net expense of $1,641 million associated with the Latam transaction"); quote(p, "minimal tax benefit of $62 million")
        trate, tnote = (tax[0] + 62) / (pre[0] + 1641), f"FY07 provision over income from continuing operations before taxes, both without the Latam transaction ({sid})"
    SG = []
    for n in SEG[y]:
        v = row(p, re.escape(n), 7, after="^Total revenues:")
        SG.append([FULL.get(n, n), round(v[0] / 1000, 4), v[5]])
    tot = row(p, "Total", 7, after="^Total revenues:")
    assert abs(sum(s[1] for s in SG) * 1000 - tot[0]) <= 2, (y, SG, tot)
    comps = COMPS[2006][0] if y == 2006 else row(p, "Total", 3, has=[{2007: 6.8, 2008: 6.9}[y]])[0]
    S = SUMM[y]
    interest = row(p, "Interest expense[–-]net of capitalized interest of [$0-9., and]+(?=\\|)", 3)
    VINT.append({"published": SOURCES[sid]["published"], "published_note": f"FY{y} 10-K, {SOURCES[sid]['filed']}", "fy_label": f"FY{y % 100:02d}",
                 "sources": list(dict.fromkeys([sid] + [*eps_src.values(), *sh_src.values()])), "company": NAME, "exchange": "NYSE", "business_line": "quick-service restaurants, franchised and company-operated",
                 "eps_normalized": {str(z): v for z, v in eps.items()}, "eps_sources": {str(z): v for z, v in eps_src.items()}, "eps_reported": {str(z): v for z, v in reported.items()},
                 "revenue_usd_b": {str(z): round(SUMM[latest(z)]["rev"][z] / 1000, 6) for z in ys}, "diluted_shares_m": {str(z): v for z, v in shares.items()},
                 "shares_sources": {str(z): v for z, v in sh_src.items()},
                 "normalization": "diluted EPS from continuing operations, each year from the latest 10-K that reports it; " + "; ".join(notes),
                 "prev_fy_op_margin": r2(op / rev * 100), "prev_fy_op_margin_note": opn, "prev_fy_sales_growth": r2((S["rev"][y] / S["rev"][y - 1] - 1) * 100), "prev_fy_comps": comps,
                 "prev_fy_restaurants": f"{S['restaurants'][y]:,.0f} restaurants", "tax_rate": round(trate, 4), "tax_note": tnote,
                 "net_interest_b": round(interest[0] / 1000, 4), "net_interest_note": f"FY{y % 100:02d} interest expense ({sid})",
                 "groups": SG, "groups_basis": f"FY{y % 100:02d} total revenues by segment, growth excluding currency translation",
                 "debt_b": r2(S["debt"][y] / 1000), "equity_b": r2(S["equity"][y] / 1000), "fcf_b": round((S["cfo"][y] - S["capex"][y]) / 1000, 3), "fcf_label": f"FY{y % 100:02d}",
                 "fcf_note": "cash provided by operations less capital expenditures", "why": WHY[y]})

# ── the quarterly prints ──
CASH = {"Q2 FY07": None, "Q3 FY07": "The Company repurchased $927 million of its stock", "Q4 FY07": "The Company repurchased over $1.3 billion of its stock",
        "Q1 FY08": "The Company repurchased $2 billion of stock and paid a quarterly dividend of $0.375 per share, totaling approximately $430 million",
        "Q2 FY08": "The Company repurchased 13.3 million shares of its stock for $788 million and paid $422 million in quarterly dividends", "Q3 FY08": "the Company repurchased $1 billion of its stock",
        "Q4 FY08": "Return of $5.8 billion to shareholders through shares repurchased and dividends paid", "Q1 FY09": "Returned nearly $1.4 billion to shareholders through share repurchases and dividends",
        "Q2 FY09": "Approximately $1.4 billion returned to shareholders through share repurchases and dividends", "Q3 FY09": "Approximately $1.3 billion returned to shareholders through share repurchases and dividends"}
EPSN = {"Q2 FY07": "continuing operations without the Latam transaction as the release shows them; $(0.60) reported",
        "Q4 FY07": "continuing operations; the release says items which 'total $0.33 per share' lifted the quarter, mostly income tax benefits, and gives no figure without them",
        "Q2 FY08": "continuing operations, the year-ago quarter without the Latam transaction as the release shows it; 'Second quarter 2008 earnings include a $0.10 per share gain from the previously announced sale of the Company’s minority interest in Pret A Manger'",
        "Q4 FY08": "the year-ago quarter 'included a 2007 net benefit of $0.33 per share related to certain tax items'",
        "Q1 FY09": "'including a $0.04 per share gain from the sale of the Company’s minority interest in Redbox Automated Retail, LLC and $0.08 per share of negative impact from foreign currency translation'",
        "Q2 FY09": "the year-ago quarter 'included a $0.10 per share gain from' the sale of the interest in Pret A Manger", "Q3 FY08": "continuing operations", "Q3 FY07": "continuing operations", "Q1 FY08": "continuing operations"}
MON = {1: "July", 2: "October", 3: "January", 4: "April"}       # the month the next quarter is reported in
PRINTS, GUIDES = [], []
last_rev = {}
for q, sid, acc in REL:
    qn, fy = int(q[1]), 2000 + int(q[-2:])
    p1, p2 = path(acc, "EX-99.1__*.rows.txt"), path(acc, "EX-99.2__*.rows.txt")
    g = lambda label, **k: row(p1, label, 4, **k)
    sales, rev = g("Sales by Company-operated restaurants"), g("TOTAL REVENUES")
    exp, occ, fr = g("Company-operated restaurant expenses"), g("Franchised restaurants[–-]occupancy expenses"), g("Revenues from franchised(?: and affiliated)? restaurants")
    sh = row(p1, r"Weighted average shares outstanding-diluted\s?\*?", 4)
    op = row(p1, r"OPERATING INCOME(?: \(LOSS\))?")[:2]
    opn = ""
    if q in ("Q2 FY07", "Q3 FY07", "Q2 FY08", "Q3 FY08"):               # the quarter of 2007 without the Latam transaction, as the release shows it
        r = nums(re.sub(r"\(45\.5 \| \)\*", "(45.5)", next(x for x in text(p2)[1] if re.match(r"Operating income(?: \(loss\))? \|", x) and re.search(r"\(1,594\.4|\(45\.5", x))).split("|", 1)[1])
        op = [r[2], r[3]] if fy == 2007 else [r[0], r[3]]
        opn = f"{'the quarter' if fy == 2007 else 'the year-ago quarter'} without the Latam transaction as the release shows it"
        CHECK[p2].append(re.sub(r"\s+", " ", next(x for x in text(p2)[1] if re.match(r"Operating income(?: \(loss\))? \|", x) and re.search(r"\(1,594\.4|\(45\.5", x))).strip()) if p2 in CHECK else quote(p2, next(x for x in text(p2)[1] if re.match(r"Operating income(?: \(loss\))? \|", x) and re.search(r"\(1,594\.4|\(45\.5", x)))
    cc = row(p2, "Total", 4, has=rev[:2])                               # total revenues: this quarter, a year ago, % change, % change excluding currency
    assert cc[2] == round((rev[0] / rev[1] - 1) * 100) or abs(cc[2] - (rev[0] / rev[1] - 1) * 100) < 0.51, (q, cc)
    if q == "Q2 FY07":
        sw = row(p2, "Total Systemwide sales", 4)
        c = row(p2, "McDonald’s Restaurants", 4, after=r"^Quarters EndedJune 30, \| Six Months EndedJune 30,")[:2]
    else:
        two = q == "Q3 FY07"
        c = row(p2, "McDonald’s Restaurants|Total comparable sales|Total", after="^COMPARABLE SALES$")
        c = c[0:2] if two else c[2:4]
        sw = row(p2, "Total Systemwide sales|Total", after="^SYSTEMWIDE SALES$" if q != "Q4 FY07" else "^Month Ended December 31, 2007")
        sw = sw[0:2] if two else sw[2:4]
    cr = row(p2, "Company-operated margins")[:2] if q in ("Q3 FY07", "Q4 FY07", "Q1 FY08", "Q2 FY08", "Q3 FY08") else None
    if q in ("Q2 FY07", "Q3 FY07", "Q2 FY08", "Q3 FY08"):
        e = row(p1 if fy == 2008 else p2, r"Earnings (?:\(loss\) )?per share from continuing ?operations-diluted", after="Excluding ?Latam ?Transaction")
        e = {"Q2 FY07": [e[2], e[3]], "Q3 FY07": [e[2], e[3]], "Q2 FY08": [e[0], e[3]], "Q3 FY08": [e[0], e[3]]}[q]
    elif q in ("Q4 FY07", "Q1 FY08"):
        e = row(p1, r"Earnings per share from continuing operations-diluted\*?")[:2]
    else:
        e = row(p1, r"Earnings per share-diluted\*")[:2]
    seg = []
    names = ("U.S.", "Europe", "APMEA\\*?") + (("Latin America", "Canada") if fy == 2007 else ("Other Countries & Corporate\\*\\*",)) + (("Corporate & Other\\*\\*",) if q == "Q2 FY07" else ())      # Boston Market
    for n in names:
        v = row(p2, n.replace(".", "\\.") if n == "U.S." else n, 4, after=r"^Total revenues$")
        seg.append([re.sub(r"[\\*?]", "", n), round(v[0] / 1000, 4), v[3]])
    assert abs(sum(s[1] for s in seg) * 1000 - rev[0]) < 0.35, (q, seg)
    raw = {"sales_m": sales[:2], "expenses_m": exp[:2], "franchised_m": fr[:2], "occupancy_m": occ[:2], "revenue_m": rev[:2], "op_income_m": op, "growth_cc": cc[3], "diluted_shares_m": sh[0]}
    assert abs(sales[0] + fr[0] - rev[0]) < 0.15 and abs(sales[1] + fr[1] - rev[1]) < 0.15, q
    if cr:                                                              # the release's own margin table, to a decimal
        assert all(abs((1 - exp[i] / sales[i]) * 100 - cr[i]) < 0.06 for i in (0, 1)), (q, cr)
    if (qn, fy - 1) in last_rev:                                        # the year-ago column equals that quarter's own release (Boston Market left in Q3 2007)
        assert last_rev[(qn, fy - 1)] == rev[1] or (qn, fy) == (2, 2008), (q, last_rev[(qn, fy - 1)], rev[1])
    last_rev[(qn, fy)] = rev[0]
    note = EPSN.get(q, "")
    for w in re.findall(r"'([^']+)'", note):
        quote(p1, w)
    P = {"quarter": q, "q": qn, "fy": fy, "published": SOURCES[sid]["published"], "source": sid, "release_time": SOURCES[sid]["filed"], "release": f"quarter ended {['March 31', 'June 30', 'September 30', 'December 31'][qn - 1]}, {fy}",
         "raw": raw, "revenue_b": round(rev[0] / 1000, 4), "revenue_pct": round((rev[0] / rev[1] - 1) * 100, 1) + 0.0, "revenue_cc": cc[3], "comps_pct": c[0], "comps_prior": c[1],
         "systemwide_pct": sw[0], "systemwide_cc": sw[1], "restaurant_margin": r2((1 - exp[0] / sales[0]) * 100), "restaurant_margin_bp": bp(1 - exp[1] / sales[1], 1 - exp[0] / sales[0]),
         "franchised_margin": r2((1 - occ[0] / fr[0]) * 100), "op_margin": r2(op[0] / rev[0] * 100), "op_margin_bp": bp(op[1] / rev[1], op[0] / rev[0]), "op_margin_note": opn,
         "eps_q": e[0], "eps_q_prior": e[1], "eps_note": note, "diluted_shares_m": sh[0], "segments": seg,
         "cash_return_text": quote(p1, CASH[q]) if CASH[q] else "", "next_print": f"Q{qn % 4 + 1} {fy + (qn == 4)} results (due in {MON[qn]} {fy + (qn >= 3)})"}
    quote(p2, "the Company does not provide specific guidance on earnings per share")
    unit = find(p2, r"The Company expects net restaurant additions to add (?:slightly more than|nearly) \d percentage points? to \d{4} Systemwide sales growth \(in constant currencies\)")
    sga = find(p2, r"The Company expects full-year \d{4} selling, general & administrative expenses to decline[^.]*?(?:in constant currencies|compared with 2006)")
    gfy = fy + (qn == 4)
    assert str(gfy) in unit and str(gfy) in sga
    GUIDES.append({"fy": gfy, "published": SOURCES[sid]["published"], "source": sid, "doc": f"{q} release", "words": f"'{unit}'; '{sga}'",
                   "no_figure": "the Company does not provide specific guidance on earnings per share"})
    if qn == 4:                                                         # the full year joins the history until the 10-K; the year before on the release's basis
        y = fy
        R4 = row(p1, "TOTAL REVENUES", 4, nth=1); S4 = row(p1, r"Weighted average shares outstanding-diluted", 4, nth=1)
        if y == 2007:
            E4 = row(p2, r"Earnings per share from continuing operations-diluted\*?\*?\*?", after="2007 Excluding Latam Transaction"); full, prior_eps, op4 = E4[2], E4[3], 5519.6
            row(p2, r"Total excluding Latam transaction\*", 4, has=[5519.6])
            assert (E4[0], E4[1], full, prior_eps) == (1.93, -1.30, 3.23, 2.29), E4
            nn, on = f"2007 $3.23, {LATAM} ({sid})", ", without the Latam transaction as the release shows it"
            quote(p2, "The tax benefit of $62.0 million was minimal")
            pr, tx = row(p1, "Income from continuing operations before provision for income taxes", 4, nth=1), row(p1, "Provision for income taxes", 4, nth=1)
            tr = (tx[0] + 62.0) / (pr[0] + 1640.6)
        else:
            E4 = row(p1, r"Earnings per share from continuing operations-diluted", 4); full = E4[0]; op4 = row(p1, "OPERATING INCOME", 4, nth=1)[0]
            assert full == 3.76
            quote(p1, "$0.09 per share after tax gain on the sale of the Company’s minority interest in Pret A Manger")
            nn, on = f"2008 $3.76 as reported ({sid}), with a $0.09 gain on the sale of the interest in Pret A Manger that no published figure leaves out", ""
            pr, tx = row(p1, "Income from continuing operations before provision for income taxes|Income before provision for income taxes", 4, nth=1), row(p1, "Provision for income taxes", 4)
            tr = tx[0] / pr[0]
        i4 = row(p1, "Interest expense", 4, nth=1)
        yc = row(p2, "Total comparable sales", 6)[4]
        cnt = next(x for x in text(p2)[1] if re.match(r"(?:Total )?Systemwide(?: restaurants)? \| \d\d,\d{3} \| \d\d,\d{3}", x)); quote(p2, cnt)
        P["fy_actual"] = {"fy": y, "fy_label": f"FY{y % 100:02d}", "eps_normalized": full, "eps_reported": E4[0], "revenue_usd_b": round(R4[0] / 1000, 4), "diluted_shares_m": S4[0], "normalization_note": nn,
                          "op_margin": r2(op4 / R4[0] * 100), "op_margin_note": f"FY{y % 100:02d} operating income over total revenues ({sid}){on}", "sales_growth": r2((R4[0] / R4[1] - 1) * 100), "comps_pct": yc,
                          "restaurants": f"{nums(cnt.split('|', 1)[1])[0]:,.0f} restaurants", "tax_rate": round(tr, 4), "tax_note": f"FY{y % 100:02d} provision over income from continuing operations before taxes" + (", both without the Latam transaction" if y == 2007 else ""),
                          "net_interest_b": round(i4[0] / 1000, 4)}
        if y == 2007:
            P["fy_actual"]["restates"] = {"2006": {"eps_normalized": prior_eps, "revenue_usd_b": round(R4[1] / 1000, 4), "diluted_shares_m": S4[1]}}
            P["fy_actual"]["restates_note"] = f"2006 as the same release reports it, Boston Market in discontinued operations: ${prior_eps:.2f}"
    PRINTS.append(P)

# ── words on the current quarter's earnings in the monthly sales releases (text only; dropped once that quarter is reported) ──
QW = []
for sid, acc, qq, words in (
        ("MC28", "0000063908-09-000013", "Q1 FY09", ("currency translation is expected to negatively impact first quarter revenues by at least $600 million and earnings by $0.07 to $0.09 per share",
                                                      "First quarter 2009 results will include an after-tax nonoperating gain of approximately $0.03 to $0.04 per share")),
        ("MC29", "0000063908-09-000024", "Q2 FY09", ("the estimated negative translation impact on earnings per share is expected to be $0.08 to $0.09 in the second quarter and about $0.20 for the year",)),
        ("MC30", "0000063908-09-000048", "Q4 FY09", ("in 4Q09 the Company expects to record approximately $85 million of after tax income, a roughly $0.08 per share benefit",))):
    p = path(acc, "EX-99*.rows.txt")
    m = {"MC28": "February", "MC29": "May", "MC30": "November"}[sid]
    src(sid, acc, f"{NAME} {m} 2009 sales release (8-K)", f"words on {qq} earnings")
    QW.append({"quarter": qq, "q": int(qq[1]), "fy": 2000 + int(qq[-2:]), "published": SOURCES[sid]["published"], "source": sid, "doc": f"{m} 2009 sales release", "words": "; ".join(f"'{quote(p, w)}'" for w in words)})

# ── the monthly global comparable sales (not used by the builder: sens_mcd.py's test of the decision) ──
MONTHLY = []
for acc, r in sorted(FILED.items(), key=lambda x: x[1][1]):
    if not (r[2] == "8-K" and "2007-11-01" <= r[0] <= CUT) or not glob.glob(os.path.join(SP, "eightk", acc, "EX-99*.rows.txt")) or acc in [x[2] for x in REL]:
        continue
    p = sorted(glob.glob(os.path.join(SP, "eightk", acc, "EX-99*.rows.txt")))[0]
    lines = text(p)[1]
    i = next((i for i, x in enumerate(lines) if re.match(r"(?:Percent Increase.*)?Months? ended (?!.*(?:months|Year))", x) or re.match(r"Percent Increase.*Month ended", x)), None)
    if i is None:
        continue
    x = next(x for x in lines[i + 1:i + 9] if re.match("McDonald[’']s (?:Restaurants|Corporation) \\|", x))
    mm = re.search(r"Month ended (\w+) [\d/]+", lines[i]).group(1)
    MONTHLY.append({"month": mm, "published": pub(acc)[0], "comps_pct": nums(x.split("|", 1)[1])[0], "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt"})

# ── Yahoo's highs and lows against the 10-Ks' quarterly price tables ──
WORST = 0
for y in (2006, 2007, 2008):
    p = K[y][1]
    for k, n in enumerate(("First", "Second", "Third", "Fourth")):
        v = [x for x in row(p, n, after="^Quarter:")]
        yy = [(y, v[0], v[1])]
        for z, hi, lo in yy:
            d = [x for x in TDAYS if f"{z}-{3 * k + 1:02d}" <= x[:7] <= f"{z}-{3 * k + 3:02d}"]
            WORST = max(WORST, abs(max(PX[x][0] for x in d) / hi - 1), abs(min(PX[x][1] for x in d) / lo - 1))
assert WORST < 0.02, WORST

SHEET = {"_doc": "MCD dated facts, 2008-2009, generated by retro/generators/mcd/gen_mcd.py from the filings in 'sources'. Every fact counts from its 'published' date. Rules: retro/README.md, 'MCD'.",
         "ticker": "MCD", "sources": dict(sorted(SOURCES.items(), key=lambda x: int(x[0][2:]))), "rule_t": RULE_T, "history_vintages": VINT, "prints": PRINTS, "guides": GUIDES, "quarter_words": QW,
         "dividends": DIVIDENDS, "splits": [], "split_note": "Yahoo books the last split, two for one, on 1999-03-08; every per-share figure here comes from a filing after it, so nothing is restated",
         "events": [], "company_names": [], "monthly_sales_not_used": MONTHLY}
out = json.dumps(SHEET, ensure_ascii=False, indent=1) + "\n"
json.dump({k: sorted(set(v)) for k, v in CHECK.items()}, open(os.path.join(SP, "checklist_mcd.json"), "w"), ensure_ascii=False, indent=1)
if A.check:
    same = open(A.out, encoding="utf-8").read() == out
    print("the sheet on disk is identical" if same else "the sheet on disk DIFFERS")
    sys.exit(0 if same else 1)
open(A.out, "w", encoding="utf-8").write(out)
print(f"{A.out}: {len(SOURCES)} sources, {len(VINT)} vintages, {len(PRINTS)} prints, {len(MONTHLY)} monthly releases; Yahoo against the 10-Ks' quarterly highs and lows: worst {WORST * 100:.2f}%")
