#!/usr/bin/env python3
"""
Generate retro/facts/HAL.json (Halliburton Company, NYSE: HAL, CIK 45012) from the company's SEC filings (retro/README.md, "HAL").

    python3 retro/tools/edgar.py index 45012 DIR
    python3 retro/tools/edgar.py fetch 45012 DIR --from 1998-01-01 --to 2010-02-28 --forms 10-K 10-K405 10-K/A
    python3 retro/tools/edgar.py fetch 45012 DIR --from 2003-01-15 --to 2003-03-05 --forms 8-K      # and 1999-01-15 to 1999-03-05
    python3 retro/tools/edgar.py fetch 45012 DIR --from 2007-01-01 --to 2010-02-28 --forms 8-K 8-K/A 10-Q 10-Q/A
    python3 -I retro/generators/hal/gen_hal.py DIR          # -> retro/facts/HAL.json, DIR/checklist.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist.json

Every figure is read from its own labelled row of its own filing (row() in a named section; trow() in the plain-text filings before 2005), and
every quotation is asserted word for word. The generator asserts: the segments add to revenue and to operating income; the regions add to revenue;
each year-ago quarter equals that quarter's own release (or the recast of it that a later release prints); the quarters add to the year; each full
year agrees between the release and the 10-K that follows; and the quarterly high and low prices of the 10-Ks equal Yahoo's.

Dates. A filing counts from its EDGAR acceptance (UTC, converted to ET): before the 16:00 close, that day; after it, the next trading day. EDGAR
gives no time before May 2002. The releases were on the wires one to two days before the 8-K that carries them.

Splits. The 2-for-1 split effective 2006-07-17 (Yahoo) is inside the ten-year window: a per-share figure or a share count printed before it is
halved or doubled here, each with its printed value and source beside it ('eps_detail', 'shares_detail'). Nothing printed after it is converted.

Extending: append the later filings to SRC, PRINTS and the vintages and keep every earlier entry as it is.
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
sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402

OUT = os.path.join(ROOT, "retro", "facts", "HAL.json")
DIR = sys.argv[1]
ET = ZoneInfo("America/New_York")
SPLIT = "2006-07-17"
ACC = {r[3]: r for r in json.load(open(os.path.join(DIR, "allrows.json")))}
norm = lambda s: re.sub(r"\s+", " ", s.replace("\xad", "")).strip()

# ── sources: accession, folder, title, what it supports ──
SRC = {
    "HL1": ("0000045012-00-000011", "tenk", "FY1999 Form 10-K", "rule T's 1998 changes (United States, outside it)"),
    "HL2": ("0000045012-01-000009", "tenk", "FY2000 Form 10-K", "rule T's 1997 changes, and 1999's (United States, outside it)"),
    "HL3": ("0000045012-02-000011", "tenk", "FY2001 Form 10-K", "rule T's 1998 changes, and 2000's (United States, outside it)"),
    "HL4": ("0000950129-03-000932", "eightk", "Q4 and full-year 2002 results (8-K)", "2002 diluted EPS from continuing operations before the items the company lists"),
    "HL5": ("0000045012-03-000018", "tenk", "FY2002 Form 10-K", "rule T's 1999-2001 changes, and 2002's (United States, outside it)"),
    "HL6": ("0001015402-04-001976", "tenk", "FY2003 Form 10-K/A (Amendment No. 2)", "1999 revenue, diluted EPS and shares; rule T's 2002 changes"),
    "HL7": ("0000045012-05-000055", "tenk", "FY2004 Form 10-K", "2000 revenue, diluted EPS and shares; rule T's 2003 changes"),
    "HL8": ("0000045012-06-000124", "tenk", "FY2005 Form 10-K", "2001 revenue, diluted EPS and shares; rule T's 2004 changes"),
    "HL9": ("0000045012-07-000072", "tenk", "FY2006 Form 10-K", "the FY2006 history vintage: 2002-2006; rule T's 2005 and 2006 changes; the business and demand sentences"),
    "HL10": ("0001140361-07-014590", "eightk", "Q2 2007 results (8-K)", "the Q2 2007 print"),
    "HL11": ("0001140361-07-020312", "eightk", "Q3 2007 results (8-K)", "the Q3 2007 print; 2005 and 2006 revenue without KBR"),
    "HL12": ("0000045012-07-000309", "tenq", "Q3 2007 Form 10-Q", "the $0.09 quarterly dividend"),
    "HL13": ("0001140361-08-002201", "eightk", "Q4 and full-year 2007 results (8-K)", "the Q4 2007 print, the 2007 figures and 2006 without KBR"),
    "HL14": ("0000045012-08-000122", "tenk", "FY2007 Form 10-K", "the FY2007 history vintage: 2003-2007; the business and demand sentences"),
    "HL15": ("0000045012-08-000238", "eightk", "Q1 2008 results (8-K)", "the Q1 2008 print"),
    "HL16": ("0000045012-08-000350", "eightk", "Q2 2008 results (8-K)", "the Q2 2008 print"),
    "HL17": ("0000045012-08-000479", "eightk", "Q3 2008 results (8-K)", "the Q3 2008 print"),
    "HL18": ("0000045012-09-000076", "eightk", "Q4 and full-year 2008 results (8-K)", "the Q4 2008 print and the 2008 figures"),
    "HL19": ("0000045012-09-000098", "tenk", "FY2008 Form 10-K", "the FY2008 history vintage: 2004-2008; the business and demand sentences"),
    "HL20": ("0000045012-09-000199", "eightk", "Q1 2009 results (8-K)", "the Q1 2009 print; 2007 and 2008 restated for the accounting standards adopted on January 1, 2009"),
    "HL21": ("0000045012-09-000261", "eightk", "Q2 2009 results (8-K)", "the Q2 2009 print"),
    "HL22": ("0000045012-09-000386", "eightk", "Q3 2009 results (8-K)", "the Q3 2009 print"),
    "HL23": ("0000045012-99-000003", "eightk", "Q4 and full-year 1998 results (8-K)", "why 1998 has no usable figure before special charges"),
}
FILE, TXT, ROWS, CHECK = {}, {}, {}, {}


def load(sid):
    if sid in TXT:
        return sid
    acc, folder = SRC[sid][:2]
    pat = {"tenk": "10-K*__*", "tenq": "10-Q__*", "eightk": "8-K__*"}[folder]
    fs = [f for f in glob.glob(os.path.join(DIR, folder, acc, pat)) if not f.endswith(".htm")]
    assert len(fs) == 1, (sid, fs)
    t = open(fs[0], encoding="utf-8", errors="replace").read()
    FILE[sid], TXT[sid], ROWS[sid] = fs[0], norm(t), t.splitlines()
    return sid


def need(sid, s):
    """The string must be in the document, word for word; it goes on the checklist."""
    load(sid)
    assert norm(s) in TXT[sid], (sid, "not in the filing", s)
    c = CHECK.setdefault(FILE[sid], [])
    if s not in c:
        c.append(s)
    return s


def num(c):
    c = c.replace("$", "").replace("%", "").replace(",", "").strip()
    if c in ("-", "–", "—", "−"):
        return 0.0
    m = re.fullmatch(r"\(\s*([\d.]+)\s*\)?", c)
    return -float(m[1]) if m else float(c)


is_num = lambda c: re.fullmatch(r"\$?\s*\(?\s*\$?\s*[\d,]*\.?\d+\s*\)?%?", c) is not None or c in ("-", "–", "—", "−")


def sec(sid, start, nth=0, end=None):
    """The rows from the nth one matching 'start' (to the first later one matching 'end')."""
    load(sid)
    hits = [i for i, l in enumerate(ROWS[sid]) if re.search(start, norm(l))]
    assert len(hits) > nth or nth < 0, (sid, start, len(hits))
    a = hits[nth]
    b = next((i for i in range(a + 1, len(ROWS[sid])) if end and re.search(end, norm(ROWS[sid][i]))), len(ROWS[sid]))
    return sid, a, b


def row(s, label, n, after=None):
    """The first n numbers of the first row in the section whose first cell matches, after the row matching 'after'."""
    sid, a, b = s
    on = after is None
    for line in ROWS[sid][a:b]:
        if not on:
            on = re.search(after, norm(line)) is not None
            continue
        r = [norm(c) for c in line.split(" | ")]
        if re.fullmatch(label, r[0]):
            v = [c for c in r[1:] if is_num(c)]
            if len(v) >= n:
                need(sid, line)
                return [num(c) for c in v[:n]]
    raise SystemExit(f"{sid}: no row {label!r} with {n} numbers after {after!r}")


def trow(sid, label, n, after, nth=0):
    """The same in a plain-text filing: the numbers after the label on its line, in the nth block that 'after' opens."""
    s, a, b = sec(sid, after, nth)
    for line in ROWS[sid][a:b]:
        m = re.match(rf"\s*(?:{label})(?=[\s$(:])", line)
        if m:
            v = re.findall(r"\(\s*[\d,.]+\s*\)|[\d,]*\.?\d+|(?<=\s)[-](?=\s)", re.sub(r"^\s*\((?:\d|\w)\)", " ", line[m.end():]))
            if len(v) >= n:
                need(sid, line)
                return [num(x) for x in v[:n]]
    raise SystemExit(f"{sid}: no line {label!r} after {after!r}")


def prices():
    c = retro_tool.chart("HAL")
    q, off = c["indicators"]["quote"][0], c["meta"]["gmtoffset"]
    sp = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
          for v in c["events"]["splits"].values()}
    assert sp == {"1996-01-24": 100000 / 95301, "1997-07-22": 2.0, SPLIT: 2.0}, sp
    return {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(): (q["high"][i], q["low"][i], q["close"][i])
            for i, t in enumerate(c["timestamp"]) if q["close"][i] is not None}


PX = prices()
DAYS = sorted(PX)
SOURCES = {}
for sid, (acc, folder, title, supports) in SRC.items():
    r = ACC[acc]
    if re.search(r"T0[45]:00:00", r[1]):          # before May 2002 EDGAR gives the filing date only
        day, how = r[0], "EDGAR filing date (no acceptance time before May 2002)"
    else:
        t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
        day, how = t.date().isoformat(), f"accepted {t:%Y-%m-%d %H:%M} ET"
        if t.hour >= 16:
            day = min(d for d in DAYS if d > day)
            how += ", after the close: counted from the next trading day"
        else:
            how += ", before the open" if (t.hour, t.minute) < (9, 30) else ", before the close"
            assert day in PX, (sid, day, "not a trading day")
    SOURCES[sid] = {"published": day, "filed": how, "title": f"Halliburton Company, {title} (accession {acc})",
                    "url": f"https://www.sec.gov/Archives/edgar/data/45012/{acc.replace('-', '')}/{r[4]}" if r[4] else
                           f"https://www.sec.gov/Archives/edgar/data/45012/{acc}.txt", "supports": supports}
pub = lambda sid: SOURCES[sid]["published"]
f_ = lambda sid: 2 if pub(sid) < SPLIT else 1
r4 = lambda v: round(v, 4)
pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)

# ── the 10-Ks' five-year tables ──
FIVE = {}
TEN_K = {"HL6": 2003, "HL7": 2004, "HL8": 2005, "HL9": 2006, "HL14": 2007, "HL19": 2008}
for sid, last in TEN_K.items():
    s = sec(sid, r"^Selected Financial Data", -1, r"^Quarterly Data and Market Price")
    rev = row(s, "Total revenues?", 5)
    pt = row(s, r"(?:Income \(loss\) from continuing operations before income taxes and minority interest|and minority interest|income taxes and minority interest|taxes and minority interest)", 5)
    tx = row(s, r"(?:Provision|\(Provision\) benefit) for income taxes", 5)
    eps = row(s, "Continuing operations", 5, r"^Diluted income")
    sh = row(s, r"Average common shares outstanding \(diluted\)|outstanding \(diluted\)|outstanding", 5,
             None if sid in ("HL6", "HL7") else "^Diluted weighted average")
    FIVE[sid] = {last - i: dict(rev=rev[i], pt=pt[i], tx=tx[i], eps=eps[i], sh=sh[i]) for i in range(5)}

# ── history: each year from the latest filing that reports it ──
# 2002: a loss from continuing operations; the company published the figure without the items it lists, on the continuing operations of that release
T2 = r"^Twelve months ended December 31, 2002$"
pf = trow("HL4", r"below items\):", 5, T2)
rp = trow("HL4", "As reported", 5, T2)
assert pf[4] == 0.89 and rp[3:5] == [-343, -0.79]
ITEMS02 = ["Sale of EMC", "Patent lawsuit", "Highlands receivable write-off", "insurance company", "Restructuring costs", "Brazil project loss", "Asbestos charge", "Loss on equity investment"]
it = {k: trow("HL4", k, 5, T2) for k in ITEMS02}
assert round(sum(v[4] for v in it.values()) + pf[4] - rp[4], 2) == 0.0 and round(sum(v[3] for v in it.values()) + pf[3] - rp[3]) == 0
CO = {2002: ("HL4", pf[4], rp[4])}
s5 = trow("HL5", "Continuing operations", 5, r"^Diluted income \(loss\) per common share$")
assert s5[0] == -0.80 and s5[4] == -0.27, s5
need("HL23", "registrant's net income before special charges was $731 million ($1.67 per diluted share)")
ex98 = {"source": "HL5", "figure_before_charges_source": "HL23", "eps_printed": s5[4], "note": "a loss from continuing operations of $(0.27) per share as printed; the one figure before special charges, $1.67, is of net income with the Dresser "
        "Equipment Group, later sold, so none exists on this basis"}
NO_CO = "GAAP"


def history(tenks):
    """The fiscal years to the latest one of the newest 10-K, from 1999 (1998 is excluded) and at most ten; tenks newest first."""
    last = TEN_K[tenks[0]]
    eps, rev, sh, de, ds, src = {}, {}, {}, {}, {}, []
    for y in range(max(1999, last - 9), last + 1):
        k = next(s for s in tenks if y in FIVE[s])
        d = FIVE[k][y]
        rev[str(y)], sh[str(y)] = r4(d["rev"] / 1000), d["sh"] * f_(k)
        ds[str(y)] = {"printed_m": d["sh"], "source": k, "times": f_(k)}
        if y in CO:
            c, v, g = CO[y]
            eps[str(y)] = r4(v / f_(c))
            de[str(y)] = {"printed": v, "source": c, "divided_by": f_(c), "gaap": r4(d["eps"] / f_(k)), "gaap_source": k, "gaap_in_that_release": g,
                          "basis": "before the items the release lists, as the company published it"}
            src.append(c)
        else:
            eps[str(y)] = r4(d["eps"] / f_(k))
            de[str(y)] = {"printed": d["eps"], "source": k, "divided_by": f_(k), "gaap": r4(d["eps"] / f_(k)), "gaap_source": k, "basis": NO_CO}
        src.append(k)
    return eps, rev, sh, de, ds, [tenks[0]] + sorted(set(src) - {tenks[0]}, key=lambda s: int(s[2:]), reverse=True)


# one-off tests (the AAPL FY2002 rule and its mirror) of the years kept at GAAP: the largest items the filings list against income from continuing operations
need("HL2", "restructuring of $193 million ($118 million after-tax or $0.27 per diluted share)")
need("HL7", "of which $407 million was recorded in 2004, $238 million was recorded in 2003, and $117 million was recorded in 2002")
need("HL8", "liabilities in 2005 totaling $805 million")
need("HL18", "negatively impacted by a non-tax deductible loss of $693 million")
ONE_OFF = {"2000": ("HL2", -118, 188, "after-tax charges on engineering and construction contracts"),
           "2003": ("HL7", -238, 339, "pretax losses on the Barracuda-Caratinga project"), "2004": ("HL7", -407, 385, "pretax losses on the Barracuda-Caratinga project (booked in three years running)"),
           "2005": ("HL8", 805, 2357, "favorable adjustments to a tax valuation allowance"), "2008": ("HL18", -693, 1961, "the loss on settling convertible notes")}
for y, (_, c, i, _) in ONE_OFF.items():       # reported EPS neither under half nor over double the year's EPS without the item (pretax items after 35% tax)
    w = i - (c * 0.65 if y in ("2003", "2004") else c)
    assert 0.5 < i / w < 2, (y, i / w)

# ── rule T: annual changes 1997-2006 of the Energy Services Group (the company without KBR), each from the latest 10-K public on 2008-01-04 that reports both years ──
SHARE = {   # the international share of the group's revenues, in words, for the years before the tables by region
    1998: ("HL1", "Approximately 71% of the Energy Services Group's revenues were derived from international activities in 1999, compared with 67% in 1998 and 1997.", 67, 67),
    1999: ("HL2", "International revenues were 66% of total segment revenues in 2000 compared with 71% in 1999 and 67% in 1998.", 67, 71),
    2000: ("HL3", "International revenues were 62% of total segment revenues in 2000 compared with 68% in 1999.", 68, 62),
    2001: ("HL5", "International revenues were 54% of the total segment revenues in 2001 compared to 59% in 2000.", 59, 54),
    2002: ("HL5", "International revenues were 60% of total revenues for 2002 as compared to 54% for 2001.", 54, 60)}
S5 = {"HL1": (1999, r"^Operating results$"), "HL2": (2000, r"^Operating results$"), "HL3": (2001, r"^Operating results$"), "HL5": (2002, r"^Operating results$")}
ESG = {}
for sid, (last, aft) in S5.items():           # the five-year tables by group: revenues, then operating income
    rv = trow(sid, "Energy Services Group", 5, aft)
    _, a, _ = sec(sid, aft)
    b = next(i for i in range(a, len(ROWS[sid])) if re.fullmatch(r"Operating income(?: \(loss\))?", norm(ROWS[sid][i])))
    pick = lambda lab: next(l for l in ROWS[sid][b:] if re.match(rf"\s*{lab}\s", l))
    oi, gc = pick("Energy Services Group"), pick("General corporate")
    need(sid, oi), need(sid, gc)
    v = lambda l: [num(x) for x in re.findall(r"\(\s*[\d,.]+\s*\)|[\d,]+", l)][:5]
    ESG[sid] = {last - i: (rv[i], v(oi)[i], v(gc)[i]) for i in range(5)}
GEO = {}
for sid, last in (("HL6", 2003), ("HL7", 2004), ("HL8", 2005), ("HL9", 2006)):      # the segment notes, three years
    load(sid)
    i3 = [i for i, l in enumerate(ROWS[sid]) if norm(l).startswith("Total Energy Services Group | ") and len([c for c in l.split(" | ")[1:] if is_num(norm(c))]) == 3
          and all("%" not in c and num(norm(c)) > 100 for c in l.split(" | ")[1:])]
    rv, oi = ROWS[sid][i3[0]], ROWS[sid][i3[1]]
    gc = next(l for l in ROWS[sid][i3[1]:] if norm(l).startswith("General corporate | "))
    for l in (rv, oi, gc):
        need(sid, l)
    v = lambda l: [num(norm(c)) for c in l.split(" | ")[1:4]]
    ESG[sid] = {last - i: (v(rv)[i], v(oi)[i], v(gc)[i]) for i in range(3)}
AREAS4 = ("North America", "Latin America", r"Europe/Africa(?:/CIS)?", "Middle East/Asia")
for y, sid, nth in ((2003, "HL7", 3), (2004, "HL8", 3), (2005, "HL9", 3), (2006, "HL9", 0)):       # the tables by region: the year and the year before (nth: the comparison of the earlier pair)
    s = sec(sid, r"^Total Energy Services Group(?: revenue)?$", nth)
    r_ = [row(s, n, 2) for n in AREAS4]
    tot = [ESG[sid][y][0], ESG[sid][y - 1][0]]
    assert [sum(v[i] for v in r_) for i in (0, 1)] == tot, (sid, y, r_, tot)
    GEO[y] = (sid, r_[0], tot)
RT = {k: {"unit": u, "lower_is_better": False, "values": {}, "raw": {}} for k, u in (("na_rev", 1), ("intl_rev", 1), ("revenue", 1), ("seg_margin", 10), ("op_margin", 10))}
PAIR = {1997: "HL2", 1998: "HL3", 1999: "HL5", 2000: "HL5", 2001: "HL5", 2002: "HL6", 2003: "HL7", 2004: "HL8", 2005: "HL9", 2006: "HL9"}
for y in range(1997, 2007):
    sid = PAIR[y]
    p, q = ESG[sid][y - 1], ESG[sid][y]
    RT["revenue"]["raw"][str(y)] = {"source": sid, "x": [p[0], q[0]]}
    RT["seg_margin"]["raw"][str(y)] = {"source": sid, "x": [p[1], q[1]], "s": [p[0], q[0]]}
    RT["op_margin"]["raw"][str(y)] = {"source": sid, "x": [p[1] + p[2], q[1] + q[2]], "s": [p[0], q[0]], "general_corporate": [p[2], q[2]]}
    if y in SHARE:
        k, w, s0, s1 = SHARE[y]
        need(k, w)
        a, b = ESG[k][y - 1][0], ESG[k][y][0]
        RT["na_rev"]["raw"][str(y)] = {"source": k, "x": [round(a * (100 - s0) / 100, 1), round(b * (100 - s1) / 100, 1)], "region": "United States", "international_share_pct": [s0, s1], "group_revenue": [a, b]}
        RT["intl_rev"]["raw"][str(y)] = {"source": k, "x": [round(a * s0 / 100, 1), round(b * s1 / 100, 1)], "region": "outside the United States"}
    elif y > 2002:
        k, na, tot = GEO[y]
        RT["na_rev"]["raw"][str(y)] = {"source": k, "x": [na[1], na[0]], "region": "North America"}
        RT["intl_rev"]["raw"][str(y)] = {"source": k, "x": [tot[1] - na[1], tot[0] - na[0]], "region": "outside North America"}
for k, t in RT.items():
    for y, r in t["raw"].items():
        x = r["x"]
        t["values"][y] = round((x[1] / r["s"][1] - x[0] / r["s"][0]) * 1e4 + 0.0, 1) if "s" in r else round((x[1] / x[0] - 1) * 100 + 0.0, 2)
    v = sorted(t["values"].values())
    n, u = len(v), t["unit"]
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    f = lambda x: math.floor(x / u + 0.5) * u
    t["thresholds"] = {"BEAR": f(2 * v[0] - med), "BASE": f(v[0]), "BULL": f(med), "XBULL": f(v[-1])}

# ── prints ──
STM, ENDS = r"^Condensed Consolidated Statements of Operations", r"^Condensed Consolidated (?:Balance|Statements)"
TARGET = {"HL16": "“Revenue outside of North America grew 26% year-over-year, exceeding our 20% growth target.",
          "HL17": "“Outside North America revenue grew 25% year-over-year, again exceeding our international target of 20%, from investments in infrastructure, technology, and people made in the past year."}
BUY = {"HL11": "During the third quarter of 2007, under the company’s share repurchase program, Halliburton purchased approximately 11 million shares at an average price of $33.71 for a total cost of approximately $374 million.",
       "HL13": "During the fourth quarter of 2007, under the company’s share repurchase program, Halliburton purchased approximately 2 million shares at an average price of $36.26 for a total cost of approximately $67 million.",
       "HL15": "During the first quarter of 2008, Halliburton purchased approximately 10 million shares under the company’s share repurchase program at an average price of $37.26 for a total cost of approximately $360 million.",
       "HL16": "Approximately $2.0 billion remains available under the company’s share repurchase program.",
       "HL17": "During the third quarter of 2008, Halliburton purchased 3.5 million shares of common stock at a cost of $122 million.",
       "HL18": "Approximately $1.8 billion remains available under the company’s share repurchase program, as Halliburton did not purchase any shares of common stock in the fourth quarter of 2008."}
OUTLOOK = {   # the release's own sentence on its markets or on what comes next
    "HL10": "In addition, we have seen a strong recovery in the United States well stimulation market from the slowdown we experienced last winter.",
    "HL11": "North America posted record third quarter 2007 quarterly revenue, and we are experiencing strong demand for our services in the United States land market.",
    "HL13": "Based on the prices in these contracts, we anticipate that we will see an average price decline in our fracturing business in the mid- to upper-single digits during the first quarter of 2008.",
    "HL15": "“The fundamentals of the world oil and gas market are projecting that the next leg up in this extended cycle is near.",
    "HL16": "This strengthens last quarter’s expectation that the next leg up in this extended cycle is near, and we anticipate the strategies we have employed will allow us to continue performing at a high level.”",
    "HL17": "We are cognizant that a worldwide recession would have negative short-term implications for demand.",
    "HL18": "“Halliburton has successfully weathered multiple industry downcycles, and it is clear 2009 will be a challenging year for both the company and the industry.",
    "HL20": "“Industry prospects will continue to be weak in the coming quarters, and visibility to the ultimate depth and length of this cycle remains uncertain.",
    "HL21": "“Although the depth and duration of the cycle remains uncertain, we believe the market will benefit companies with broad, integrated offerings, and a strong capital structure such as ours",
    "HL22": "project deferrals together with pricing pressure, driven by our customers’ desire to reduce input costs, cause us to continue to expect a softer near-term margin outlook for international markets."}
ITEMS = {     # the items the release names, and whether it publishes a figure without them
    "HL10": "a $49M pretax gain on the sale of an investment is in operating income",
    "HL11": "a $133M tax benefit ($0.15 a share) and $32M of pretax environmental charges are in the quarter",
    "HL13": "a $34M impairment in Bangladesh and $12M of executive separation costs are in operating income; the year-ago quarter held gains of $48M on lift boats and $38M of hurricane insurance proceeds",
    "HL15": "a $14M after-tax impairment in Bangladesh ($0.02 a share) and a $22M after-tax gain on a joint venture interest ($0.02) are in the quarter",
    "HL16": "a $30M patent settlement and $5M of acquisition expense, less $25M of gains on investments, are in operating income; the year-ago quarter held a $49M gain",
    "HL17": "EPS as the company states it before the $693M loss on settling convertible notes and a $15M acquisition charge; the year-ago quarter held a $133M tax benefit ($0.15 a share)",
    "HL18": "a $35M patent settlement gain is in operating income; the year-ago quarter held the $34M impairment",
    "HL20": "$28M of pretax employee separation costs ($0.02 a share) are in the quarter",
    "HL21": "EPS as the company states it before $12M after tax of employee separation costs; the operating margins include them",
    "HL22": "EPS and margins as the company states them before $28M pretax of employee separation costs"}
QUOTES = {"HL10": ["Also included in second quarter of 2007 operating income was a $49 million gain before tax"],
          "HL11": ["$133 million, or $0.15 per diluted share, favorable income tax impact", "Third quarter of 2007 operating income included $32 million in charges for additional reserves"],
          "HL13": ["Fourth quarter of 2007 operating income included a $34 million impairment charge for the Bangladesh oil and gas property and $12 million for executive separation costs.",
                   "included a $48 million gain on the sale of lift boats in West Africa and the North Sea and a $38 million gain related to insurance proceeds"],
          "HL15": ["$14 million, or $0.02 per diluted share, after-tax charge related to the impairment", "$22 million, or $0.02 per diluted share, after-tax gain related to the sale of a joint venture interest"],
          "HL16": ["$30 million charge related to a patent settlement and $5 million of acquisition-related expense for the Expro bid, offset by $25 million in gains", "favorably impacted by a $49 million gain"],
          "HL17": ["third quarter net income excluding non-recurring items was $687 million, or $0.76 per diluted share", "Non-recurring items only include convertible debt redemption loss of $693 million and acquisition charges for WellDynamics of $15 million, both after tax",
                   "Third quarter 2007 results were favorably impacted by a $133 million, or $0.15 per diluted share, income tax impact"],
          "HL18": ["Fourth quarter of 2008 operating income was impacted by a $35 million gain related to a patent settlement. Operating income in the fourth quarter of 2007 included a $34 million impairment charge"],
          "HL20": ["$0.42 per diluted share which include employee separation costs of $28 million pre-tax, or $0.02 per diluted share after-tax"],
          "HL21": ["was $274 million, or $0.30 per diluted share excluding employee separation costs of $12 million, after tax"],
          "HL22": ["was $281 million, or $0.31 per diluted share, excluding employee separation costs of $19 million, after tax", "Employee separation costs (a) | 28 | 17"]}
RELEASED = {"HL10": "On July 23, 2007", "HL11": "On October 21, 2007", "HL13": "On January 28, 2008", "HL15": "On April 21, 2008", "HL16": "On July 22, 2008", "HL17": "On October 20, 2008",
            "HL18": "On January 26, 2009", "HL20": "On April 20, 2009", "HL21": "On July 20, 2009", "HL22": "On October 16, 2009"}
PRINTS = [("Q2 2007", "HL10"), ("Q3 2007", "HL11"), ("Q4 2007", "HL13"), ("Q1 2008", "HL15"), ("Q2 2008", "HL16"), ("Q3 2008", "HL17"), ("Q4 2008", "HL18"), ("Q1 2009", "HL20"),
          ("Q2 2009", "HL21"), ("Q3 2009", "HL22")]
COEPS = {"HL17": (0.76, 0.79), "HL21": (0.30, 0.68), "HL22": (0.31, 0.74)}      # the company's figure without the items it names; the year-ago one as reported
QEND = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}
out, by = [], {}


def groups(s, n=2):
    return row(s, "Completion and Production", n), row(s, "Drilling and Evaluation", n)


for qn, sid in PRINTS:
    q, fy = int(qn[1]), int(qn[-4:])
    s = sec(sid, STM, 0, ENDS)
    rev, op = row(s, "Total revenue", 2), row(s, "Total operating income", 2)
    corp = row(s, "(?:Corporate and [Oo]ther|General corporate)", 2)
    seg = [op[i] - corp[i] for i in (0, 1)]
    if sid != "HL10":
        r2, o2 = groups(s), (row(s, "Completion and Production", 2, "^Operating income"), row(s, "Drilling and Evaluation", 2, "^Operating income"))
        assert all(r2[0][i] + r2[1][i] == rev[i] and o2[0][i] + o2[1][i] == seg[i] for i in (0, 1)), (sid, "segments")
    pt = row(s, r"(?:Income from continuing operations before income taxes and minority interest|and (?:minority|noncontrolling) interest)", 2)
    ge = row(s, r"Income (?:\(loss\) )?from continuing operations", 2, "^Diluted income")
    sh = row(s, r"Diluted weighted average common shares outstanding(?: \(\w\))?", 1)[0]
    g = sec(sid, r"^(?:Total (?:by )?revenue by region:|By Geographic Region$)", 0)
    ar = {n: row(g, n, 2) for n in ("North America", "Latin America", "Europe/Africa/CIS", "Middle East/Asia")}
    na = ar["North America"]
    assert all(abs(sum(v[i] for v in ar.values()) - rev[i]) < 0.5 for i in (0, 1)), (sid, "regions")
    seg_a, op_a = seg[0], op[0]
    if sid == "HL22":                          # the release's own operating income before separation costs, consolidated and by segment
        op_a = row(sec(sid, "^Reconciliation of As Reported Results to Adjusted Results"), r"Adjusted consolidated operating income \(a\) \(b\)", 1)[0]
        t_ = sec(sid, "^Adjusted Operating Income Excluding Employee Separation Costs")
        c_, d_ = row(t_, "Total", 3, "^Completion and Production:"), row(t_, "Total", 3, "^Drilling and Evaluation:")
        seg_a = c_[0] + d_[0]
        assert op_a == op[0] + 28 and seg_a == seg[0] + 28 and c_[1] + d_[1] == seg[1]
    e, e0 = COEPS.get(sid, tuple(ge))
    raw = {"rev_m": rev[0], "rev_prior_m": rev[1], "na_m": na[0], "na_prior_m": na[1], "seg_m": seg[0], "seg_prior_m": seg[1], "seg_adj_m": seg_a, "op_m": op[0], "op_prior_m": op[1], "op_adj_m": op_a,
           "pt_m": pt[0], "pt_prior_m": pt[1]}
    m = lambda x, r: x / r * 100
    b = sec(sid, r"^Condensed Consolidated Balance Sheets", 0, r"^(?:Selected Cash Flow|Condensed Consolidated Statements)")
    cash = row(b, r"Cash and (?:marketable investments|investments in marketable securities|equivalents)", 1)[0]
    if sid in ("HL21", "HL22"):
        cash += sum(num(norm(l).split(" | ")[1]) for l in ROWS[sid][b[1]:b[2]] if norm(l).startswith("Investments in marketable securities |") and need(sid, l))
    debt = row(b, "Long-term debt", 1)[0]
    if any(norm(l).startswith("Current maturities of long-term debt |") for l in ROWS[sid][b[1]:b[2]]):
        debt += row(b, "Current maturities of long-term debt", 1)[0]
    cx = row(sec(sid, r"^(?:Selected Cash Flow Information|Condensed Consolidated Statements of Cash Flows)"), "Capital expenditures", 2)
    per = {"HL21": "the first six months of 2009", "HL22": "the first nine months of 2009"}.get(sid, qn)
    for k in QUOTES[sid] + [OUTLOOK[sid], RELEASED[sid]] + [d[sid] for d in (TARGET, BUY) if sid in d]:
        need(sid, k)
    p = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid, "release": pub(sid),
         "release_time": f"8-K {SOURCES[sid]['filed']}; the release was issued {RELEASED[sid][0].lower() + RELEASED[sid][1:]}", "raw": raw,
         "sales_b": round(rev[0] / 1000, 4), "sales_pct": pct(rev[1], rev[0]), "na_pct": pct(na[1], na[0]), "intl_pct": pct(rev[1] - na[1], rev[0] - na[0]),
         "seg_margin": round(m(seg_a, rev[0]), 2), "seg_margin_bp": round((m(seg_a, rev[0]) - m(seg[1], rev[1])) * 100 + 0.0, 1),
         "op_margin": round(m(op_a, rev[0]), 2), "op_margin_bp": round((m(op_a, rev[0]) - m(op[1], rev[1])) * 100 + 0.0, 1),
         "eps_q": e, "eps_q_prior": e0, "eps_gaap": ge[0], "eps_gaap_prior": ge[1], "items_note": ITEMS[sid],
         "areas_note": ", ".join(f"{n} {pct(v[1], v[0]):+.1f}%" for n, v in ar.items() if n != "North America"),
         "diluted_shares_m": sh, "net_debt_m": debt - cash, "net_debt_date": f"{QEND[q]}, {fy}",
         "capex_note": f"${abs(cx[0]):,.0f}M in {per} against ${abs(cx[1]):,.0f}M a year earlier", "outlook": OUTLOOK[sid], "buyback_quote": BUY.get(sid, ""),
         "next_print": f"Q{q % 4 + 1} {fy + (q == 4)} results (the next quarterly release)"}
    if sid in TARGET:
        p["target_quote"] = TARGET[sid]
    ago = by.get(f"Q{q} {fy - 1}")
    if ago:                                    # each year-ago quarter is that quarter's own release
        assert ago["raw"]["rev_m"] == rev[1] and ago["raw"]["na_m"] == na[1] and ago["raw"]["op_m"] == op[1], (qn, "year-ago")
        assert sid in ("HL20", "HL21", "HL22") or ago["eps_gaap"] == ge[1], (qn, ago["eps_gaap"], ge)
    if q == 4:
        y = sec(sid, STM, 1, ENDS)
        yr, yp, yt = row(y, "Total revenue", 2), row(y, r"(?:Income from continuing operations before income taxes and minority interest|and minority interest)", 2), row(y, "Provision for income taxes", 2)
        ye = row(y, "Income from continuing operations", 2, "^Diluted income")
        ys = row(y, "Diluted weighted average common shares outstanding", 2)
        g1, g2 = groups(y)
        ytd = [x for x in out if x["fy"] == fy]
        if len(ytd) == 3:
            assert sum(x["raw"]["rev_m"] for x in ytd) + rev[0] == yr[0] and sum(x["raw"]["op_m"] for x in ytd) + op[0] == row(y, "Total operating income", 1)[0]
        p["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": ye[0], "revenue_usd_b": r4(yr[0] / 1000), "diluted_shares_m": ys[0], "sales_growth": pct(yr[1], yr[0]),
                          "pretax_margin": round(yp[0] / yr[0] * 100, 2), "pretax_margin_note": f"income from continuing operations before income taxes, ${yp[0]:,.0f}M on ${yr[0]:,.0f}M of revenue",
                          "tax_rate": r4(-yt[0] / yp[0]), "tax_note": f"${-yt[0]:,.0f}M on the same income",
                          "groups": [["Completion and Production", g1[0], pct(g1[1], g1[0])], ["Drilling and Evaluation", g2[0], pct(g2[1], g2[0])]],
                          "groups_basis": f"FY{fy % 100:02d} revenue by segment, $M ({sid})"}
        if sid == "HL13":
            p["restates"] = {"2006": {"eps_normalized": ye[1], "revenue_usd_b": r4(yr[1] / 1000), "diluted_shares_m": ys[1]}}
            p["restates_note"] = f"2006 without KBR (${ye[1]:.2f}) from the Q4 2007 release"
    if sid == "HL11":                          # the release's tables of 2006 and 2005 by quarter, without KBR
        a_ = sec(sid, r"^March 31, \| March 31, \| June 30, \| September 30, \| December 31, \| December 31,$")
        b_ = sec(sid, r"^March 31, \| June 30, \| September 30, \| December 31, \| December 31,$")
        t6, t5 = row(a_, "Total revenue", 6)[5], row(b_, "Total revenue", 5)[4]
        c6, d6 = (row(a_, n, 6)[5] for n in ("Completion and Production", "Drilling and Evaluation"))
        c5, d5 = (row(b_, n, 5)[4] for n in ("Completion and Production", "Drilling and Evaluation"))
        assert (t6, t5) == (12955, 10100) and c6 + d6 == t6 and c5 + d5 == t5
        p["restates"] = {"2005": {"revenue_usd_b": r4(t5 / 1000)}, "2006": {"revenue_usd_b": r4(t6 / 1000)}}
        p["restates_note"] = "2005 and 2006 revenue without KBR from the Q3 2007 release (the release gives no EPS for those years)"
        p["restates_vintage"] = {"prev_fy_sales_growth": pct(t5, t6), "groups": [["Completion and Production", c6, pct(c5, c6)], ["Drilling and Evaluation", d6, pct(d5, d6)]],
                                 "groups_basis": f"FY06 revenue by segment without KBR, $M ({sid})"}
    if sid == "HL20":                          # 2008 and 2007 restated for the accounting standards adopted on January 1, 2009
        need(sid, "Upon adopting FSP APB 14-1, the provisions were retroactively applied.")
        need(sid, "Prior period information is restated for the adoption of SFAS 160, FSP EITF 03-6-1, FSP APB 14-1, and the segment reclassification")
        rs, gg = {}, {}
        for n_, y_ in ((1, 2008), (2, 2007)):
            t_ = sec(sid, STM, n_, ENDS)
            z = lambda lab, aft=None: row(t_, lab, 5, aft)[4]
            rs[str(y_)] = {"eps_normalized": z("Income from continuing operations", "^Diluted income"), "revenue_usd_b": r4(z("Total revenue") / 1000),
                           "diluted_shares_m": z("Diluted weighted average common shares outstanding")}
            gg[y_] = (z("Completion and Production"), z("Drilling and Evaluation"), z("taxes and noncontrolling interest"), z("Provision for income taxes"), z("Total revenue"))
        p["restates"] = rs
        p["restates_note"] = (f"2008 ${rs['2008']['eps_normalized']:.2f} and 2007 ${rs['2007']['eps_normalized']:.2f} as restated in the Q1 2009 release for the accounting standards adopted on "
                              "January 1, 2009 (the $693M loss on convertible notes leaves 2008's income)")
        a8, a7 = gg[2008], gg[2007]
        p["restates_vintage"] = {"prev_fy_pretax_margin": round(a8[2] / a8[4] * 100, 2), "prev_fy_pretax_margin_note": f"income from continuing operations before income taxes, ${a8[2]:,.0f}M on ${a8[4]:,.0f}M of revenue, as restated",
                                 "tax_rate": r4(-a8[3] / a8[2]), "tax_note": f"${-a8[3]:,.0f}M on the same income ({sid})",
                                 "groups": [["Completion and Production", a8[0], pct(a7[0], a8[0])], ["Drilling and Evaluation", a8[1], pct(a7[1], a8[1])]],
                                 "groups_basis": f"FY08 revenue by segment, reclassified, $M ({sid})"}
    by[qn] = p
    out.append(p)

# ── dividends ──
DIV = [{"published": pub("HL12"), "source": "HL12", "quarterly": 0.09,
        "quote": need("HL12", "In May 2007, the Board of Directors increased the quarterly dividend by $0.015 per common share, or 20%, to $0.09 per share."), "note": "$0.09 a quarter, raised in May 2007"}]

# ── vintages ──
DEMAND = "Demand for our services and products is particularly sensitive to the level of exploration, development, and production activity of, and the corresponding capital spending by, oil and natural gas companies, including national oil companies."
COMP = "The industries we serve are highly competitive"
WHY = {"HL9": ["We are one of the world’s largest diversified energy services and engineering and construction services companies.", DEMAND, COMP],
       "HL14": ["We are one of the world’s largest diversified energy services companies.", DEMAND, COMP],
       "HL19": ["We are one of the world’s largest diversified energy services companies.", DEMAND, COMP]}
ORDER = ["HL19", "HL14", "HL9", "HL8", "HL7", "HL6"]
VINT = []
for sid in ("HL9", "HL14", "HL19"):
    y = TEN_K[sid]
    assert not re.search(r"\bcyclical", TXT[load(sid)], re.I), (sid, "the word cyclical")
    eps, rev, sh, de, ds, srcs = history(ORDER[ORDER.index(sid):])
    d, d0 = FIVE[sid][y], FIVE[sid][y - 1]
    ws = [need(sid, s) for s in WHY[sid]]
    why = "CYCLICAL, on the 10-K's own words: '" + ws[1].rstrip(".") + "'. The business: '" + ws[0].rstrip(".") + "'; '" + ws[2] + "'"
    v = {"published": pub(sid), "doc": SRC[sid][2], "sources": srcs, "fy_label": f"FY{y % 100:02d}", "company": "Halliburton Company", "exchange": "NYSE", "symbol": "HAL",
         "business_line": "oilfield services (Completion and Production; Drilling and Evaluation)",
         "eps_normalized": eps, "revenue_usd_b": rev, "diluted_shares_m": sh, "eps_detail": de, "shares_detail": ds,
         "normalization": ("GAAP diluted EPS from continuing operations, but 2002 is the company's own figure without the items it listed ($0.445; $(0.42) with them)"
                           "; 1998, a loss, is excluded; figures printed before the 2-for-1 split of 2006-07-17 are halved"),
         "pe_window_start": "1999-01-01", "excluded": {"1998": ex98}, "one_off_test": {k: {"source": x[0], "item_m": x[1], "income_m": x[2], "note": x[3]} for k, x in ONE_OFF.items() if k in eps and int(k) <= y},
         "prev_fy_sales_growth": pct(d0["rev"], d["rev"]), "prev_fy_pretax_margin": round(d["pt"] / d["rev"] * 100, 2),
         "prev_fy_pretax_margin_note": f"income from continuing operations before income taxes, ${d['pt']:,.0f}M on ${d['rev']:,.0f}M of revenue" + (", KBR included" if y == 2006 else ""),
         "tax_rate": r4(-d["tx"] / d["pt"]), "tax_note": f"${-d['tx']:,.0f}M on the same income ({sid})", "why": why}
    if y == 2006:                                # the groups of the FY2006 10-K; the Q3 2007 release, public before every date built, replaces them
        g = ESG[sid]
        v["groups"] = [["Energy Services Group", g[2006][0], pct(g[2005][0], g[2006][0])], ["KBR", d["rev"] - g[2006][0], pct(d0["rev"] - g[2005][0], d["rev"] - g[2006][0])]]
    else:
        s = sec(sid, r"^REVENUE: ?|^REVENUE", 0)
        c_, e_ = row(s, "Completion and Production", 2), row(s, "Drilling and Evaluation", 2)
        assert c_[0] + e_[0] == d["rev"] and c_[1] + e_[1] == d0["rev"], (sid, c_, e_)
        v["groups"] = [["Completion and Production", c_[0], pct(c_[1], c_[0])], ["Drilling and Evaluation", e_[0], pct(e_[1], e_[0])]]
    v["groups_basis"] = f"FY{y % 100:02d} revenue by segment, $M ({sid})"
    VINT.append(v)
for p in out:                                        # the full year of a Q4 release is the 10-K's that follows
    if "fy_actual" in p:
        a = p["fy_actual"]
        v = next(v for v in VINT if v["fy_label"] == a["fy_label"])
        y = str(a["fy"])
        for k in ("revenue_usd_b", "eps_normalized", "diluted_shares_m"):
            assert v[k][y] == a[k], (p["quarter"], k, v[k][y], a[k])
        assert v["prev_fy_pretax_margin"] == a["pretax_margin"] and v["tax_rate"] == a["tax_rate"] and v["groups"] == a["groups"]
r06 = next(p for p in out if p["quarter"] == "Q4 2007")["restates"]["2006"]
assert all(VINT[1][k]["2006"] == r06[k] for k in r06), "2006 without KBR: release against 10-K"

# ── prices: the quarterly highs and lows the 10-Ks print, against Yahoo's; before the split, halved ──
Q_ = [("01-01", "03-31"), ("04-01", "06-30"), ("07-01", "09-30"), ("10-01", "12-31")]
pc, off_ = 0, []
for sid, years in (("HL19", (2008, 2007)), ("HL9", (2006, 2005)), ("HL7", (2004, 2003))):
    sx = sec(sid, r"^Quarterly Data and Market Price", -1)
    for y in years:
        hi, lo = row(sx, "High", 5, rf"^{y}$"), row(sx, "Low", 5, rf"^{y}$")
        for i, (a, b) in enumerate(Q_):
            ds_ = [d for d in DAYS if f"{y}-{a}" <= d <= f"{y}-{b}"]
            for v, w in ((hi[i] / f_(sid), max(PX[d][0] for d in ds_)), (lo[i] / f_(sid), min(PX[d][1] for d in ds_))):
                pc += 1
                if abs(v / w - 1) > 0.012:
                    off_.append((y, i + 1, round(v, 2), round(w, 2)))
for sid, y, n_, hl in (("HL2", 1999, 1, (2, 2)), ("HL2", 2000, 0, (2, 2)), ("HL3", 2001, 0, (0, 1))):      # the FY2000 10-K prints the high and low of closing prices
    hi, lo = trow(sid, "High", 5, r"^Common stock prices", n_), trow(sid, "Low", 5, r"^Common stock prices", n_)
    for i, (a, b) in enumerate(Q_):
        ds_ = [d for d in DAYS if f"{y}-{a}" <= d <= f"{y}-{b}"]
        for v, w in ((hi[i] / 2, max(PX[d][hl[0]] for d in ds_)), (lo[i] / 2, min(PX[d][hl[1]] for d in ds_))):
            pc += 1
            if abs(v / w - 1) > 0.012:
                off_.append((y, i + 1, round(v, 2), round(w, 2)))
print("price checks:", pc, "off by more than 1.2%:", off_)

facts = {
    "_doc": "Dated facts for the HAL retrospectives (Halliburton Company). Generated by retro/generators/hal/gen_hal.py from the filings: do not edit by hand (retro/README.md, 'HAL').",
    "ticker": "HAL", "company": "Halliburton Company", "sources": SOURCES,
    "rule_t": RT, "history_vintages": VINT, "prints": out, "guides": [], "dividends": DIV, "events": [], "company_names": [], "splits": [],
    "price_basis": ("Yahoo's HAL series is adjusted for the 2-for-1 splits of 1997-07-22 and 2006-07-17, both before every date built, so a close from 2006-07-17 is the price as traded; it books no factor "
                    "for the separation of KBR (an exchange offer for Halliburton shares, completed in April 2007), so the days before it are priced with that business")}
if "--check" in sys.argv:
    same = json.load(open(OUT, encoding="utf-8")) == json.loads(json.dumps(facts))
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(DIR, "checklist.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{len(SOURCES)} sources, {len(VINT)} vintages, {len(out)} prints, {sum(map(len, CHECK.values()))} strings on the checklist")
