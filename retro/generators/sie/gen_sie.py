#!/usr/bin/env python3
"""
Generate retro/facts/SIE.json (Siemens Aktiengesellschaft, Xetra: SIE; SEC CIK 1135644) for 2008-2009 from the filings' converted rows.

    python3 -I retro/generators/sie/gen_sie.py DIR [--check]        (--urls prints the documents)

DIR is an edgar.py download directory (session scratchpad, never committed):
    python3 retro/tools/edgar.py index 1135644 DIR
    python3 retro/tools/edgar.py fetch 1135644 DIR --from 2002-01-01 --to 2006-10-31 --forms 20-F
    python3 retro/tools/edgar.py fetch 1135644 DIR --from 2006-11-01 --to 2010-02-05 --forms 6-K 20-F
Every figure is read from its own labelled row, every rate is computed, every quoted sentence is asserted present in its own filing, and
DIR/checklist_sie.json is written for retro/tools/verbatim.py. A print's date is the release's own dateline (never a later 6-K); a 20-F counts
from EDGAR's acceptance time converted to German time (after the 17:30 close, the next trading day). --check compares the output with the
committed fact sheet. Later ranges append to this sheet, so keep it byte-stable.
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
OUT = os.path.join(ROOT, "retro", "facts", "SIE.json")
BERLIN = ZoneInfo("Europe/Berlin")
# id: (accession, form, title, main document)
DOCS = {
    "SI1": ("0000950109-02-000112", "20-F", "Siemens FY2001 20-F", "d20f.htm"),
    "SI2": ("0001156973-02-000933", "20-F", "Siemens FY2002 20-F", "f00472e20vf.htm"),
    "SI3": ("0001156973-03-001830", "20-F", "Siemens FY2003 20-F", "f00657e20vf.htm"),
    "SI4": ("0001156973-04-001382", "20-F", "Siemens FY2004 20-F", "f00866e20vf.htm"),
    "SI5": ("0001326932-05-000152", "20-F", "Siemens FY2005 20-F", "f01125e20vf.htm"),
    "SI6": ("0001326932-06-000377", "20-F", "Siemens FY2006 20-F", "f01482e20vf.htm"),
    "SI7": ("0001326932-07-000491", "20-F", "Siemens FY2007 20-F", "f01741e20vf.htm"),
    "SI8": ("0001326932-08-000323", "20-F", "Siemens FY2008 20-F", "f02099e20vf.htm"),
    "SI9": ("0000950123-09-068324", "20-F", "Siemens FY2009 20-F", "f03197e20vf.htm"),
    "SI10": ("0001326932-07-000327", "6-K", "Siemens Q3 FY2007 results release", None),
    "SI11": ("0001326932-07-000471", "6-K", "Siemens Q4 FY2007 results release", None),
    "SI12": ("0001326932-08-000024", "6-K", "Siemens Q1 FY2008 results release", None),
    "SI13": ("0001326932-08-000179", "6-K", "Siemens Q2 FY2008 results release", None),
    "SI14": ("0001326932-08-000258", "6-K", "Siemens Q3 FY2008 results release", None),
    "SI15": ("0001326932-08-000308", "6-K", "Siemens Q4 FY2008 results release", None),
    "SI16": ("0001326932-09-000019", "6-K", "Siemens Q1 FY2009 results release", None),
    "SI17": ("0001326932-09-000096", "6-K", "Siemens Q2 FY2009 results release", None),
    "SI18": ("0000950123-09-027355", "6-K", "Siemens Q3 FY2009 results release", None),
    "SI19": ("0000950123-09-067825", "6-K", "Siemens Q4 FY2009 results release", None),
    "SI20": ("0001326932-08-000119", "6-K", "Siemens release on its project reviews", None),
}
if "--urls" in sys.argv:
    for sid, (acc, form, title, _) in DOCS.items():
        print(f"{sid:<5} {form:<5} https://www.sec.gov/Archives/edgar/data/1135644/{acc.replace('-', '')}/{acc}.txt  {title}")
    sys.exit()
D = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST, SOURCES = {}, {}

sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402
_c = retro_tool.chart("SIE.DE")
_day = lambda t: dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
CLOSE = {_day(t): c for t, c in zip(_c["timestamp"], _c["indicators"]["quote"][0]["close"]) if c is not None}
DAYS = sorted(CLOSE)
FACTORS = {"2013-07-08": 1.03196, "2020-09-28": 1.109312}      # the price series' later factors: only to compare closes with printed prices
AS_TRADED = {d: c * math.prod(f for ex, f in FACTORS.items() if d < ex) for d, c in CLOSE.items()}
ALLROWS = {r[3]: r for r in json.load(open(os.path.join(D, "allrows.json"), encoding="utf-8"))}


def accepted(acc):
    return dt.datetime.fromisoformat(ALLROWS[acc][1].replace("Z", "+00:00")).astimezone(BERLIN)


def dated(acc):
    """(published, filed text) by the acceptance time in Germany. EDGAR gives only the day for the oldest filing (midnight in New York)."""
    if ALLROWS[acc][1].endswith("T05:00:00.000Z"):
        return ALLROWS[acc][0], f"filed {ALLROWS[acc][0]} (EDGAR gives no hour)"
    t = accepted(acc)
    day, hm, txt = t.date().isoformat(), t.strftime("%H:%M"), t.strftime("%Y-%m-%d %H:%M")
    if hm >= "17:30":
        return next(d for d in DAYS if d > day), f"accepted {txt} German time, after the close"
    return day, f"accepted {txt} German time, {'before the open' if hm < '09:00' else 'during the session'}"


norm = lambda s: re.sub(r"\s+", " ", s)
_TXT = {}


def path(sid):
    acc, form = DOCS[sid][:2]
    ps = sorted(glob.glob(os.path.join(D, "other", acc, form + "__*.rows.txt")))
    assert len(ps) == 1, (sid, ps)
    return ps[0]


def text(sid):
    if sid not in _TXT:
        with open(path(sid), encoding="utf-8", errors="replace") as fh:
            _TXT[sid] = fh.read()
    return _TXT[sid]


def quote(sid, s):
    """Assert s (whitespace collapsed) is in the document; record it for verbatim.py."""
    assert norm(s) in norm(text(sid)), (sid, s[:160])
    if s not in CHECKLIST.setdefault(path(sid), []):
        CHECKLIST[path(sid)].append(s)
    return s


def num(tok):
    t = tok.strip().replace("€", "").replace(",", "").replace("−", "-").strip()
    if t in ("—", "-", "–"):
        return 0.0
    return -float(t.strip("()-+")) if t.startswith(("(", "-")) else float(t.strip("()-+"))


def cells(r):
    """The numeric cells of a converted row after its label ('(31 | )%' rejoined)."""
    r = re.sub(r"\(([\d.,]+) \| \)%", r"(\1)%", r)
    out = []
    for c in r.split("|")[1:]:
        c = c.strip()
        if re.fullmatch(r"€?\s*[(+\-]?[\d,]+(\.\d+)?\)?%?|—|-", c):
            out.append(num(c.replace("%", "")))
    return out


def row(sid, regex, nth=0, lo=0, hi=None, first=None):
    """(cells, line index) of the nth row whose label matches regex between lines lo and hi (whose first figure is `first`, if given)"""
    lines = text(sid).split("\n")
    hits = [(i, l) for i, l in enumerate(lines[lo:hi], lo) if "|" in l and re.fullmatch(regex, l.split("|")[0].strip())]
    if first is not None:
        hits = [(i, l) for i, l in hits if cells(l)[:1] == [float(first)]]
    assert len(hits) > nth, (sid, regex, nth, len(hits))
    i, l = hits[nth]
    quote(sid, l)
    return cells(l), i


def line_index(sid, regex, nth=0, lo=0):
    hits = [i for i, l in enumerate(text(sid).split("\n")) if i >= lo and re.search(regex, l)]
    assert len(hits) > nth, (sid, regex, nth)
    return hits[nth]


def sentence(sid, regex):
    m = re.search(regex, norm(text(sid)))
    assert m, (sid, regex)
    quote(sid, m.group(0))
    return m



def second_block(sid, total):
    """The second half of a segment total whose table the filing splits: the line that starts with the year's total revenue."""
    l = [x for x in text(sid).split("\n") if re.match(rf"{total:,.0f} \| ", x)]
    assert len(l) == 1, (sid, total, len(l))
    quote(sid, l[0])
    return cells("x | " + l[0])


pct = lambda a, b: round((a / b - 1) * 100 + 0.0, 1)
yy = lambda y: f"{int(y) % 100:02d}"

# ══════════════════════════════════════════════════════════════════
# 1. The 20-Fs: selected data (EPS, revenue, shares outstanding, year-end prices)
# ══════════════════════════════════════════════════════════════════
FY = {"SI1": 2001, "SI2": 2002, "SI3": 2003, "SI4": 2004, "SI5": 2005, "SI6": 2006, "SI7": 2007, "SI8": 2008, "SI9": 2009}
for sid, (acc, form, title, doc) in DOCS.items():
    name = doc or os.path.basename(path(sid)).split("__", 1)[1].replace(".rows.txt", ".htm")
    assert name == os.path.basename(path(sid)).split("__", 1)[1].replace(".rows.txt", ".htm"), (sid, name)
    pub, filed = dated(acc)
    SOURCES[sid] = {"published": pub, "filed": filed, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/1135644/{acc.replace('-', '')}/{name}", "supports": ""}
YEARS = lambda sid: [str(FY[sid] - i) for i in range(5)]


def five(sid, regex, lo, hi=None, nth=0):
    """A row of the five-year selected data: {year: value} ('N/A' left out)."""
    lines = text(sid).split("\n")
    hits = [l for l in lines[lo:(hi or lo + 45)] if "|" in l and re.fullmatch(regex, l.split("|")[0].strip())]
    assert len(hits) > nth, (sid, regex, nth)
    quote(sid, hits[nth])
    cs = [c.strip() for c in hits[nth].split("|")[1:] if not re.fullmatch(r"\s*\([1-9]\)\s*", c)]
    assert len(cs) == 5, (sid, hits[nth])
    return {y: num(c) for y, c in zip(YEARS(sid), cs) if c not in ("N/A", "—")}


SEL = {}
for sid in FY:
    ls = text(sid).split("\n")
    lo = next(i for i, l in enumerate(ls) if re.match(r"income statement data", l, re.I) and any(re.match(r"(Net sales|Revenue) \|", x) for x in ls[i:i + 8]))
    SEL[sid] = {}
    if FY[sid] <= 2004:
        SEL[sid]["us"] = {"sales": five(sid, "Net sales", lo), "eps": five(sid, "Diluted earnings per share", lo)}
    elif FY[sid] < 2007:
        dil = line_index(sid, r"^Diluted earnings per share", lo=lo)
        SEL[sid]["us"] = {"sales": five(sid, "Net sales", lo), "net": five(sid, "Net income", dil),
                          "eps": five(sid, "Income from continuing operations before cumulative effect of accounting change", dil)}
    else:
        us = line_index(sid, r"^Amounts in accordance with U\.S\. GAAP:", lo=lo)
        for k, a, s in (("ifrs", lo, "Revenue"), ("us", us, "Net sales")):
            dil = line_index(sid, r"^Diluted earnings per share", lo=a)
            SEL[sid][k] = {"sales": five(sid, s, a), "eps": five(sid, "Income from continuing operations", dil), "net": five(sid, "Net income", dil),
                           "income": five(sid, r"Income from continuing operations(, net of income taxes)?", a)}
    if FY[sid] <= 2002:
        de = line_index(sid, r"^Amounts in accordance with German GAAP", lo=lo)
        SEL[sid]["de"] = {"sales": five(sid, "Net sales", de), "eps": five(sid, r"Earnings per share\(5\)", de)}
quote("SI2", "Earnings per share are calculated based on net income including income attributable to minority interests in accordance with the standards of the "
             "German Society of Capital Market Experts (DVFA)")

SHARES, SHARES_ID = {}, {}
for sid in ("SI1", "SI2", "SI3", "SI5", "SI6", "SI7", "SI8", "SI9"):
    m = sentence(sid, r"The number of shares outstanding at September 30, (20\d\d), .{0,30}(?:and )?\d{4} was ([\d,; and]+\d{3})")
    vals = [int(x.replace(",", "")) for x in re.findall(r"\d{3},\d{3},\d{3}", m.group(2))]
    assert int(m.group(1)) == FY[sid] and len(vals) == 5, (sid, vals)
    SHARES[sid] = {str(FY[sid] - i): v / 1e6 for i, v in enumerate(vals)}

# the special items of FY2000 and FY2001: Siemens prints both years' EPS without them
sp = sentence("SI1", r"For Siemens worldwide, earnings per share excluding special items for the fiscal year 2001 were €([\d.]+), compared to earnings per "
                     r"share of €([\d.]+) for the fiscal year 2000")
SPECIAL = {"2001": float(sp.group(1)), "2000": float(sp.group(2))}
ni = row("SI1", "Net income", first=2088, lo=line_index("SI1", r"^Net income excluding special items—"))[0]
si = row("SI1", r"Less: Special items \(net of taxes\)")[0]
ex = row("SI1", "Net income excluding special items")[0]
assert ni[:2] == [2088, 8860] and si[:2] == [-2003, -6221] and ex[:2] == [85, 2639]
assert all(-s > e for s, e in zip(si[:2], ex[:2])), "the one-off benefits exceed the income without them in both years"

RANK = [s for s in FY]                                                # oldest to newest


def history(fy):
    """EPS, revenue and shares of the ten fiscal years to fy, each from the latest 20-F public with the FY20xx one that prints it."""
    last = [s for s in RANK if FY[s] <= fy]
    eps, e_id, sales, s_id, shs, basis = {}, {}, {}, {}, {}, {}
    for y in map(str, range(fy - 9, fy + 1)):
        for s in reversed(last):
            hit = [g for g in ("ifrs", "us", "de") if y in SEL[s].get(g, {}).get("sales", {})]
            if hit and y not in sales:
                sales[y], s_id[y] = SEL[s][hit[0]]["sales"][y] / 1000, s
            hit = [g for g in ("ifrs", "us", "de") if y in SEL[s].get(g, {}).get("eps", {}) or (g == "us" and y in SEL[s].get(g, {}).get("net", {}))]
            if hit and y not in eps:
                g = SEL[s][hit[0]]
                eps[y] = g["eps"].get(y, g.get("net", {}).get(y))
                e_id[y], basis[y] = s, hit[0]
            if s in SHARES and y in SHARES[s] and y not in shs:
                shs[y] = round(SHARES[s][y], 3)
        if y in SPECIAL:
            eps[y], e_id[y] = SPECIAL[y], "SI1"
    return eps, e_id, basis, sales, s_id, shs


# ── the income statement, segment totals, cash and divisions of each 20-F ──
def stmt(sid):
    """{year: {sales, gross, pretax}} of the consolidated income statement (three years)"""
    y0 = FY[sid]
    lines = text(sid).split("\n")
    lab_s, lab_g = r"Net sales( \(\d+\))?|Revenue", r"Gross profit( on sales)?"
    lab_p = r"Income( \(loss\))? (from continuing operations )?before income taxes( and cumulative effect of accounting change)?"
    for i, l in enumerate(lines):
        if not re.fullmatch(lab_s, l.split("|")[0].strip()) or len(cells(l)) < 3:
            continue
        g = [x for x in lines[i:i + 5] if re.fullmatch(lab_g, x.split("|")[0].strip()) and len(cells(x)) >= 3]
        p = [x for x in lines[i:i + 22] if re.fullmatch(lab_p, x.split("|")[0].strip()) and len(cells(x)) >= 3]
        if g and p:
            break
    else:
        raise AssertionError((sid, "no income statement"))
    note = lambda v: v[1:] if len(v) > 3 and 0 < v[0] < 40 else v      # a note reference in its own cell
    for x in (l, g[0], p[0]):
        quote(sid, x)
    s, g, p = (note(cells(x))[:3] for x in (l, g[0], p[0]))
    return {str(y0 - k): {"sales": s[k], "gross": g[k], "pretax": round(p[k] - GAINS.get(str(y0 - k), 0.0), 1)} for k in range(3)}


# the gains on sales and dispositions of significant business interests, a line of its own: out of the pre-tax income of rule T
_g = [row("SI1", r"Gains on sales and dispositions of significant business interests \(therein.*")[0], None]
_n = [x for x in _g[0] if x in (4238.0, 7826.0)][:2]
assert _n == [4238.0, 7826.0]
_h = row("SI2", "Gains on sales and dispositions of significant business interests", first=0)[0]
assert 936.0 in _h and 4065.0 in _h
GAINS = {"2000": 7826.0, "2001": 4238.0, "2002": 936.0}
ST = {s: stmt(s) for s in FY}
PAIR = {2000: "SI1", 2001: "SI2", 2002: "SI2", 2003: "SI4", 2004: "SI5", 2005: "SI6", 2006: "SI7", 2007: "SI7"}      # a report that prints both years
_tot = {}
_o = row("SI1", "Siemens worldwide", first=92528)[0]
_s = row("SI1", "Total Operations", first=86115, nth=1)[0]
_p = row("SI1", "Total Operations", first=1329)[0]
ORD, OPM = {}, {}
ORD[2000], ORD[2001] = [_o[2], _o[1]], [_o[1], _o[0]]
assert _s[9:12] == [82427, 71603, 65421] and _p[:3] == [1329, 2799, 2229]
OPM[2000], OPM[2001] = {"sales_m": [_s[11], _s[10]], "profit_m": [_p[2], _p[1]]}, {"sales_m": [_s[10], _s[9]], "profit_m": [_p[1], _p[0]]}
_r = row("SI2", "New orders", first=86214)[0]
ORD[2002] = [_r[1], _r[0]]
_r = row("SI2", "Total Operations", first=83522)[0]
OPM[2002] = {"sales_m": [_r[3], _r[2]], "profit_m": [_r[5], _r[4]]}
_r = row("SI4", "Siemens worldwide", first=80830)[0]
ORD[2003] = [_r[2], _r[1]]
_r, _q = row("SI4", "Total Operations Groups", first=86065)[0], row("SI4", "Total Operations Groups", first=4998)[0]
OPM[2003] = {"sales_m": [_r[11], _r[10]], "profit_m": [_q[2], _q[1]]}
_r = row("SI5", "New orders", first=75789)[0]
ORD[2004] = [_r[1], _r[0]]
_r = row("SI5", "Total Operations Groups", first=89552)[0]
_q = second_block("SI5", _r[3] + _r[6])
OPM[2004] = {"sales_m": [_q[2], _q[1]], "profit_m": [_q[5], _q[4]]}
_r = row("SI6", "New orders", first=83791)[0]
ORD[2005] = [_r[1], _r[0]]
_r = row("SI6", "Total Operations Groups", first=102561)[0]
_q = second_block("SI6", _r[3] + _r[6])
OPM[2005] = {"sales_m": [_q[2], _q[1]], "profit_m": [_q[5], _q[4]]}
_r = row("SI7", "Total Operations Groups", first=87916)[0]
_w = row("SI7", "Siemens", first=83916, nth=1)[0]
ORD[2006], ORD[2007] = [_w[2], _w[1]], [_w[1], _w[0]]
OPM[2006], OPM[2007] = {"sales_m": [_r[11], _r[10]], "profit_m": [_r[14], _r[13]]}, {"sales_m": [_r[10], _r[9]], "profit_m": [_r[13], _r[12]]}
assert _r[9:15] == [76465, 70171, 59016, 6560, 3867, 3569]


def thresholds(vals, unit):
    v = sorted(vals.values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    r = lambda x: math.floor(x / unit + 0.5) * unit
    return {"BEAR": r(2 * v[0] - med), "BASE": r(v[0]), "BULL": r(med), "XBULL": r(v[-1])}


step = lambda s, p: round((p[1] / s[1] - p[0] / s[0]) * 10000, 1)
two = lambda y, k: [ST[PAIR[y]][str(y - 1)][k], ST[PAIR[y]][str(y)][k]]
OP_ID = {2000: "SI1", 2001: "SI1", 2002: "SI2", 2003: "SI4", 2004: "SI5", 2005: "SI6", 2006: "SI7", 2007: "SI7"}
RAW = {"orders": {y: {"orders_m": ORD[y], "source": OP_ID[y]} for y in ORD}, "op_margin": {y: {**OPM[y], "source": OP_ID[y]} for y in OPM},
       "sales": {y: {"sales_m": two(y, "sales"), "source": PAIR[y]} for y in PAIR},
       "gross_margin": {y: {"sales_m": two(y, "sales"), "profit_m": two(y, "gross"), "source": PAIR[y]} for y in PAIR},
       "pretax_margin": {y: {"sales_m": two(y, "sales"), "profit_m": two(y, "pretax"), "source": PAIR[y]} for y in PAIR}}
RULE_T = {}
for k, raw in RAW.items():
    unit = 1 if k in ("orders", "sales") else 10
    vals = {str(y): (round((r[k + "_m"][1] / r[k + "_m"][0] - 1) * 100, 2) if unit == 1 else step(r["sales_m"], r["profit_m"])) for y, r in raw.items()}
    RULE_T[k] = {"unit": unit, "lower_is_better": False, "values": vals, "raw": {str(y): r for y, r in raw.items()}, "thresholds": thresholds(vals, unit)}

# ══════════════════════════════════════════════════════════════════
# 2. The history vintages (FY2007, FY2008 and FY2009 20-Fs)
# ══════════════════════════════════════════════════════════════════
q8 = {"severance": sentence("SI8", r"the majority of the €1\.081 billion in severance charges"), "one": sentence("SI8", r"provision of approximately €1 billion"),
      "tax": sentence("SI8", r"adversely affected by the provision of approximately €1 billion mentioned above, a majority of which was not deductible for tax purposes")}
q15 = [sentence("SI15", r"Total transformation costs were €1\.539 billion on a pretax basis, including €1\.081 billion in severance charges"),
       sentence("SI15", r"The provision mentioned above was approximately €1 billion pretax"),
       sentence("SI15", r"Continuing operations also includes a one-time endowment of €390 million")]
sentence("SI8", r"€1\.741 billion in pre-tax transformation costs")
EXCL8 = {"source": "SI15", "note": ("FY08 leaves the EPS history: transformation costs of €1,539M in the fourth quarter alone, a legal provision of approximately €1,000M and an "
                                   "endowment of €390M, €2,929M before tax, exceed the year's €1,859M of income from continuing operations even after tax relief at the "
                                   "year's own 35% rate on all of it, and Siemens has published no EPS without them")}
assert 2929 * (1 - 1015 / 2874) > 1859
ONE_OFF = {
    "2000": "special items of €6,221M after tax against €2,639M without them (FY2001 20-F): Siemens' own €2.97 excluding special items is used",
    "2001": "special items of €2,003M after tax against €85M without them (FY2001 20-F): Siemens' own €0.10 excluding special items is used",
    "2002": "gains of €936M on Infineon shares (before tax) of €2,597M: kept",
    "2004": "€590M gain and €246M tax reversal on Infineon shares less a €433M goodwill impairment, of €3,006M continuing: kept",
    "2005": "goodwill impairment of €262M against €2,813M: kept", "2007": "European antitrust fine of €440M and €133M of smaller items against €3,909M: kept",
    "2008": "transformation costs €1,741M, legal provision about €1,000M and endowment €390M, less gains of €261M on two sales and an accrual release of €38M, before tax; the "
            "provision is mostly not deductible; at 35% tax relief on the rest about €2,190M after tax against €1,859M: excluded, no published figure without them",
    "2009": "impairment of the Nokia Siemens Networks stake €1,634M and net personnel charges of about €470M less the €327M gain on Fujitsu Siemens Computers, of €2,457M: kept"}
sentence("SI2", r"gains of €936 million resulting from the Infineon share sales")
sentence("SI5", r"a pre-tax gain of €590 million and a reversal of €246 million in deferred tax liabilities")
sentence("SI5", r"goodwill impairments of €262 million at SBS in fiscal 2005 and €433 million")
sentence("SI8", r"€440 million in sanctions")
sentence("SI8", r"a pre-tax net gain of €131 million on the sale of the wireless modules business at Industry Automation and a €130 million pre-tax net gain")
sentence("SI9", r"an impairment of €1\.634 billion on our stake in NSN")
sentence("SI9", r"a gain of €327 million on the sale of our stake in Fujitsu Siemens Computers")
sentence("SI9", r"€173 million in net charges for severance and an additional €40 million at OSRAM")
sentence("SI9", r"€22 million in net severance charges")
sentence("SI9", r"In fiscal 2009, net expenses of €235 were reported in Corporate items")


def groups(sid, names, k, first_cell):
    """[segment, external revenue in EUR bn, growth %] from the segment table: k = position of the year's external revenue in the row"""
    lo = line_index(sid, first_cell)
    out = []
    for n, lab in names:
        v = row(sid, lab, 0, lo, lo + 32)[0]
        out.append([n, round(v[k] / 1000, 3), pct(v[k], v[k + 1])])
    return sorted(out, key=lambda x: -x[1]), lo


G7 = [("Automation and Drives", r"Automation and Drives \(A&D\)"), ("Power Generation", r"Power Generation \(PG\)"), ("Medical Solutions", r"Medical Solutions \(Med\)"),
      ("Industrial Solutions and Services", r"Industrial Solutions and Services \(I&S\)"),
      ("Power Transmission and Distribution", r"Power Transmission and Distribution \(PTD\)"), ("Building Technologies", r"Siemens Building Technologies \(SBT\)"),
      ("Osram", "Osram"), ("Transportation Systems", r"Transportation Systems \(TS\)"), ("IT Solutions and Services", r"Siemens IT Solutions and Services \(SIS\)\(5\)")]
G8 = [("Industry", "Industry"), ("Energy", "Energy"), ("Healthcare", "Healthcare"), ("IT Solutions and Services", "Siemens IT Solutions and Services"),
      ("Financial Services", r"Siemens Financial Services \(SFS\)")]


def vintage(sid, prev, names, first_cell, kind, why, buyback, buyquotes):
    fy = FY[sid]
    eps, e_id, basis, sales, s_id, shs = history(fy)
    st, st0 = ST[sid][str(fy)], ST[sid][str(fy - 1)]
    g, lo = groups(sid, names, 3, first_cell)
    r0 = [round(sales[str(fy)] - sum(x[1] for x in g), 3), round(st0["sales"] / 1000 - sum(x[1] / (1 + x[2] / 100) for x in g), 3)]
    g.append(["Other", r0[0], pct(r0[0], r0[1])])
    cfo = row(sid, r"Net cash provided by( \(used in\))? operating activities—continuing operations")[0][0]
    capex = row(sid, r"Additions to intangible assets and property, plant and equipment", 0, line_index(sid, r"operating activities—continuing operations"))[0][0]
    cash = row(sid, r"Cash and cash equivalents at end of period.*|Cash and cash equivalents", 0, line_index(sid, r"operating activities—continuing operations"))[0]
    tax = row(sid, r"Income taxes( \(\d\))?", 0, line_index(sid, r"^Revenue \| .*\|.*\|"))[0]
    tax = tax[1] if 0 < tax[0] < 40 else tax[0]
    for q in buyquotes:
        quote(sid, q)
    op = {"SI7": lambda: OPM[2007]}.get(sid, lambda: None)()
    if op is None:
        t = row(sid, "Total Sectors", first=ORDS[sid])[0]
        if len(t) >= 15:
            op = {"sales_m": [t[10], t[9]], "profit_m": [t[13], t[12]]}
        else:                                                          # the FY2008 table is split over two blocks
            t2 = second_block(sid, t[3] + t[6])
            op = {"sales_m": [t2[1], t2[0]], "profit_m": [t2[4], t2[3]]}
    o = row(sid, "Siemens", 0, lo, lo + 40)[0]
    m = lambda s, p: round(p / s * 100, 2)
    excl = {"2008": EXCL8} if fy >= 2008 else {}
    ids = sorted({*e_id.values(), *s_id.values(), sid}, key=lambda s: int(s[2:]))
    lab = {"ifrs": "IFRS", "us": "U.S. GAAP", "de": "German GAAP"}
    first = lambda b: min(y for y in basis if basis[y] == b)
    norm_ = ("diluted earnings per share from continuing operations, each year from the latest 20-F that prints it: IFRS from FY05; U.S. GAAP for "
             f"FY{yy(first('us'))}-FY04, continuing operations from FY03 and net income before that year, for which no 20-F prints a separate figure; "
             + ("German GAAP for FY98 (the DVFA figure Siemens prints); " if "de" in basis.values() else "")
             + ("FY08 is left out (one-off charges); " if excl else "") + "FY00 and FY01 are Siemens' own figures excluding special items (€9.96 and €2.36 as reported)")
    return {"published": SOURCES[sid]["published"], "sources": ids, "company": "Siemens Aktiengesellschaft", "exchange": "Xetra", "listed_symbol": "SIE",
            "fy_label": f"FY{yy(fy)}", "business_line": "electronics and electrical engineering: industry, energy and healthcare",
            "eps_normalized": {y: v for y, v in eps.items() if y not in excl}, "eps_sources": e_id, "eps_basis": {y: lab[b] for y, b in basis.items()},
            "eps_as_published": eps, "excluded_years": excl, "revenue_eur_b": {y: round(v, 3) for y, v in sales.items()}, "revenue_sources": s_id,
            "revenue_label": "net sales (U.S. and German GAAP) to FY04, revenue (IFRS) from FY05, continuing operations as the latest 20-F prints them", "shares_m": shs,
            "margin_signal_name": "Pre-tax margin change", "prev_fy_pretax_margin": m(st["sales"], st["pretax"]),
            "prev_fy_pretax_margin_note": f"FY{yy(fy)} income from continuing operations before income taxes €{st['pretax']:,.0f}M / revenue €{st['sales']:,.0f}M ({DOCS[sid][2]})",
            "prev_fy_op_margin": m(op["sales_m"][1], op["profit_m"][1]), "prev_fy_sales_growth": pct(st["sales"], st0["sales"]),
            "prev_fy_orders_pct": pct(o[0], o[1]), "tax_rate": round(-tax / st["pretax"], 4),
            "tax_note": f"FY{yy(fy)} income taxes €{-tax:,.0f}M / €{st['pretax']:,.0f}M ({DOCS[sid][2]})", "fcf_label": f"FY{yy(fy)}", "fcf_b": round((cfo + capex) / 1000, 2),
            "fcf_note": f"net cash from operating activities, continuing operations, €{cfo:,.0f}M less additions to intangible assets and property, plant and equipment €{-capex:,.0f}M",
            "cash_b": round(cash[0] / 1000, 2), "dividend_annual": 1.60, "dividend_note": f"the FY{yy(fy)} dividend proposed to the annual meeting ({DOCS[sid][2]})",
            "cash_return_text": buyback, "groups": g, "groups_basis": f"FY{yy(fy)} external revenue by {'Group' if fy == 2007 else 'Sector and business'} ({DOCS[sid][2]})",
            "kind": kind, "why": why, "theme_reads": {}, "pe_window_start": None, "normalization": norm_}


ORDS = {"SI8": 88002, "SI9": 75310}
LEAD = "Our balanced business portfolio is based on leadership in electronics and electrical engineering."
for s in ("SI7", "SI8"):
    quote(s, LEAD)
for s in ("SI7", "SI8"):                                               # the reports' own words: read again before each later vintage
    assert not re.search(r"\bcyclical", text(s), re.I), (s, "read the wording first")
for s in ("SI7", "SI8", "SI9"):
    assert not re.search(r"off-?shor[^\n.]{0,60}(outsourc|IT service|software|deliver)|(outsourc|IT service|software|deliver)[^\n.]{0,60}off-?shor", text(s), re.I), s
W = lambda fy: f"'{LEAD}' (FY{fy} 20-F); the report does not call its business cyclical"
C9 = quote("SI9", "Its development is particularly vulnerable to cyclical fluctuations in the economy.")
quote("SI9", "For Siemens, as a supplier of plant and infrastructure equipment, the course of gross fixed investment, as a component of GDP, is of major importance.")
W9 = ("the FY2009 20-F says that for Siemens, 'as a supplier of plant and infrastructure equipment, the course of gross fixed investment, as a component of GDP, is of "
      f"major importance' and that '{C9}'")
B7 = "a share buyback programme of up to €10 billion by 2010, announced in November 2007"
quote("SI11", "announces a share buyback program for up to €10 billion by 2010")
B8 = "Siemens bought back shares for €4.35 billion in fiscal 2008"
B9 = "no share buyback in fiscal 2009, after €4.35 billion in fiscal 2008"
VINTAGES = [vintage("SI7", None, G7, r"^Siemens IT Solutions and Services \(SIS\)\(5\) \| 5,156", "DURABLE", W(2007), B7, []),
            vintage("SI8", None, G8, r"^Industry \| 42,795", "DURABLE", W(2008), B8, []),
            vintage("SI9", None, G8, r"^Industry \| 33,284", "CYCLICAL", W9, B9, [])]
assert row("SI9", "Purchase of common stock")[0] == [27, 0, -4350, -101] and row("SI8", "Purchase of common stock")[0][0] == -4350
for s in ("SI7", "SI8", "SI9"):
    i = line_index(s, r"^Dividend paid")
    assert re.match(rf"{FY[s]} \| 1\.60", next(l for l in text(s).split("\n")[i:i + 12] if l.startswith(str(FY[s])))), s

# ══════════════════════════════════════════════════════════════════
# 3. The prints (quarterly results releases)
# ══════════════════════════════════════════════════════════════════
MONTH = {m: i + 1 for i, m in enumerate("January February March April May June July August September October November December".split())}
PR = {"SI10": (2007, 3), "SI11": (2007, 4), "SI12": (2008, 1), "SI13": (2008, 2), "SI14": (2008, 3), "SI15": (2008, 4), "SI16": (2009, 1), "SI17": (2009, 2),
      "SI18": (2009, 3), "SI19": (2009, 4)}
DATELINE = {"SI10": "July 25, 2007", "SI11": "November 8, 2007", "SI12": "January 24, 2008", "SI13": "April 30, 2008", "SI14": "July 30, 2008", "SI15": "November 13, 2008",
            "SI16": "January 27, 2009", "SI17": "April 29, 2009", "SI18": "July 30, 2009", "SI19": "December 3, 2009"}
HOUR = {"SI11": ("the release of the day before announced the figures for 7:15 a.m. (CET), before the open", r"Siemens plans to publish its fiscal 2007 figures \(based on IFRS\) on November 8, 2007, at 7:15 a\.m\. \(CET\)"),
        "SI12": ("press conference 'today at 07:45 a.m. CET', before the open", r"Beginning today at 07:45 a\.m\. CET"),
        "SI13": ("press conference 'today at 09:00 a.m. CEST', before the open", r"Beginning today at 09:00 a\.m\. CEST"),
        "SI14": ("press conference 'Today beginning at 09:00 a.m. CEST', before the open", r"Today beginning at 09:00 a\.m\. CEST"),
        "SI16": ("press conference 'today at 07:45 a.m. CET', before the open", r"Beginning today at 07:45 a\.m\. CET"),
        "SI18": ("press conference 'Today beginning at 09:00 a.m. CEST', before the open", r"Today beginning at 09:00 a\.m\. CEST")}


def organic(sid):
    """The quarter's revenue growth adjusted for portfolio and currency translation effects, as the release's key figures print it."""
    if sid == "SI10":
        return float(sentence(sid, r"On an organic basis, excluding currency translation effects and the net effect of acquisitions and dispositions, revenue and orders "
                                   r"both rose (\d+)%").group(1))
    if sid in ("SI17", "SI18"):
        m = sentence(sid, r"On an organic basis, excluding currency translation effects and portfolio transactions, revenue (rose|declined by) (\d+)% ")
        return float(m.group(2)) * (1 if m.group(1) == "rose" else -1)
    quote(sid, "Adjusted for portfolio and currency translation effects")
    s = SEGROW[sid]
    v, _ = row(sid, "Revenue", 0, first=s[3] if sid == "SI11" else s[2])
    v = [v[1], v[0], *v[2:]] if sid == "SI11" else v
    assert v[:2] == s[2:4], (sid, v)
    assert abs(v[2] - pct(*v[:2])) <= 0.5, (sid, v, "the printed change")
    return v[3]


def outstanding(sid):
    """Shares issued less treasury shares at the balance sheet date, in millions, from the release's balance sheet notes (None if it has none)."""
    i = re.search(r"Issued: ([\d,]+) and [\d,]+ shares, respectively", text(sid))
    k = re.search(r"\(\d\) \| ([\d,]+) and [\d,]+ shares, respectively", text(sid))
    if not i or not k:
        return None
    quote(sid, i.group(0)), quote(sid, k.group(0))
    return (int(i.group(1).replace(",", "")) - int(k.group(1).replace(",", ""))) / 1e6


SEGROW, PRINTS = {}, []
for sid, (fy, q) in PR.items():
    d = dt.datetime.strptime(DATELINE[sid], "%B %d, %Y").date().isoformat()
    quote(sid, DATELINE[sid])
    assert accepted(DOCS[sid][0]).date().isoformat() == d, (sid, "the 6-K came on another day")
    if d in ("2007-07-25",):                                          # accepted 20:51: after the close
        d = next(x for x in DAYS if x > d)
    SOURCES[sid]["published"] = d
    SOURCES[sid]["filed"] = f"released {dt.datetime.strptime(DATELINE[sid], '%B %d, %Y').date().isoformat()}; 6-K accepted {accepted(DOCS[sid][0]):%Y-%m-%d %H:%M} German time"
    if sid in HOUR:
        sentence(sid, HOUR[sid][1])
    hour = HOUR[sid][0] if sid in HOUR else "the release gives no hour of its own"
    seg = next(l for l in text(sid).split("\n") if re.match(r"Siemens \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+ \| — \| — \|", l))
    quote(sid, seg)
    w = SEGROW[sid] = cells(seg)
    assert w[2:4] == w[6:8]
    t = row(sid, "Total (Operations Groups|Sectors)")[0]
    op = {"sales_m": t[6:8], "profit_m": t[8:10]}
    assert abs(t[2] + t[4] - t[6]) < 1.5
    lab_p = r"Income( \(loss\))? from continuing operations before income taxes"
    g = row(sid, "Gross profit")[0][:2]
    p, i_p = row(sid, lab_p)
    assert p[:2] == w[8:10], (sid, "pre-tax", p[:2], w[8:10])
    dil = line_index(sid, r"^Diluted earnings( \(losses\))? per share", lo=i_p)
    e = row(sid, r"(Diluted earnings per share )?Income( \(loss\))? from continuing operations", 0, dil)[0][:2]
    inc = row(sid, r"Income( \(loss\))? from continuing operations", 0, i_p)[0][:2]
    raw = {"orders_m": w[0:2], "sales_m": w[2:4], "op_sales_m": op["sales_m"], "op_profit_m": op["profit_m"], "gross_m": g, "pretax_m": p[:2], "income_m": inc}
    mg = lambda a, b: [a[0] / b[0] * 100, a[1] / b[1] * 100]
    om, gm, pm = mg(raw["op_profit_m"], raw["op_sales_m"]), mg(g, raw["sales_m"]), mg(p[:2], raw["sales_m"])
    if sid != "SI10":                                                  # the key figures print the operating margin to a decimal
        k = next((l for l in text(sid).split("\n") if l.startswith("in % of revenue")), None)      # two releases carry their key figures as a picture
        assert k or sid in ("SI17", "SI18"), sid
        have = [float(x) for x in re.findall(r"([\d.]+)%", k or "")][:2]
        have = have[::-1] if sid == "SI11" else have                   # this release prints the year-ago quarter first
        if k:
            quote(sid, k)
        assert all(abs(a - b) < 0.051 for a, b in zip(have, om)), (sid, have, om)
    org = organic(sid)
    opname = "Group profit from Operations" if q < 3 and fy == 2008 or fy == 2007 else "Total Sectors profit"
    sh, basis = None, None
    m = re.search(r"weighted average shares outstanding \(basic\) \(in thousands\) (?:for the \w+ quarter )?amounted to ([\d,]+)", norm(text(sid)))
    if m:
        quote(sid, m.group(0))
        sh, basis = round(int(m.group(1).replace(",", "")) / 1000, 3), "basic weighted average of the " + ("quarter" if "quarter" in m.group(0) else "year") + f" ({DOCS[sid][2]})"
    elif outstanding(sid):
        sh, basis = round(outstanding(sid), 3), f"outstanding at the quarter's end ({DOCS[sid][2]})"
    nq, nfy = (q + 1, fy) if q < 4 else (1, fy + 1)
    pr = {"quarter": f"Q{q} FY{yy(fy)}", "fy": fy, "q": q, "published": d, "source": sid, "release": f"released {dt.datetime.strptime(DATELINE[sid], '%B %d, %Y').date().isoformat()}",
          "release_time": hour, "raw": raw, "sales_b": round(w[2] / 1000, 3), "sales_pct": pct(*w[2:4]), "orders_pct": pct(*w[0:2]), "op_name": opname,
          "op_margin": round(om[0], 2), "op_margin_bp": round((om[0] - om[1]) * 100, 1), "gross_margin": round(gm[0], 2), "gross_margin_bp": round((gm[0] - gm[1]) * 100, 1),
          "pretax_margin": round(pm[0], 2), "pretax_margin_bp": round((pm[0] - pm[1]) * 100, 1), "eps_q": e[0], "eps_q_prior": e[1], "shares_m": sh, "shares_basis": basis,
          "organic_pct": org, "organic_note": f"revenue {org:+g}% adjusted for portfolio and currency translation effects, as the release prints it ({pct(*w[2:4]):+.1f}% as reported)",
          "factors_note": f"orders €{w[0] / 1000:.2f}B against €{w[1] / 1000:.2f}B, book-to-bill {w[0] / w[2]:.2f}; {opname} €{t[8]:,.0f}M against €{t[9]:,.0f}M",
          "next_print": f"Q{nq} FY{yy(nfy)} print (the release gives no date)"}
    if q == 4 and sid != "SI11":                                      # the full year's actuals, until the 20-F
        yr = next(l for l in text(sid).split("\n") if re.match(r"Income( \(loss\))? from continuing operations before income taxes", l) and len(cells(l)) == 4)
        yp = cells(yr)[2:]
        ys = row(sid, "Revenue", 0, line_index(sid, r"^CONSOLIDATED STATEMENTS OF INCOME"), first=w[2])[0][2:]
        yt = row(sid, "Income taxes", 0, i_p)[0][2:]
        yi = row(sid, r"Income( \(loss\))? from continuing operations", 0, i_p)[0][2:]
        ye = row(sid, r"(Diluted earnings per share )?Income( \(loss\))? from continuing operations", 0, dil)[0][2:]
        yo = [l for l in text(sid).split("\n") if re.match(r"New orders \|", l) and len(cells(l)) == 8][0]
        yo = cells(yo)[4:6]
        end = outstanding(sid)
        want = SHARES["SI8" if fy == 2008 else "SI9"][str(fy)]
        assert abs(end - want) < 0.01, (sid, end, want)
        yy_ops = [l for l in text(sid).split("\n") if l.startswith("Total Sectors |")]
        yv = cells(yy_ops[1])
        pr["fy_actual"] = {"fy": fy, "fy_label": f"FY{yy(fy)}", "eps_normalized": ye[0], "excluded": EXCL8 if fy == 2008 else None,
                           "normalization_note": f"FY{yy(fy)} diluted €{ye[0]:.2f} from continuing operations as the release prints it" if fy != 2008 else EXCL8["note"],
                           "revenue_eur_b": round(ys[0] / 1000, 3), "shares_m": round(end, 3), "pretax_margin": round(yp[0] / ys[0] * 100, 2),
                           "pretax_margin_note": f"FY{yy(fy)} income from continuing operations before income taxes €{yp[0]:,.0f}M / revenue €{ys[0]:,.0f}M ({DOCS[sid][2]})",
                           "op_margin": round(yv[8] / yv[6] * 100, 2), "sales_growth": pct(*ys), "orders_pct": pct(*yo), "income_m": yi[0],
                           "tax_rate": round(-yt[0] / yp[0], 4), "tax_note": f"FY{yy(fy)} income taxes €{-yt[0]:,.0f}M / €{yp[0]:,.0f}M"}
    PRINTS.append(pr)
EXP = {"SI11": 1.41, "SI12": 1.10, "SI13": 0.59, "SI14": 1.61, "SI15": -1.51}

# ══════════════════════════════════════════════════════════════════
# 4. The outlooks (words, and one growth figure of the income from continuing operations)
# ══════════════════════════════════════════════════════════════════
SOURCES["SI20"]["published"] = "2008-03-17"
quote("SI20", "March 17, 2008")
SOURCES["SI20"]["filed"] = f"released 2008-03-17; 6-K accepted {accepted(DOCS['SI20'][0]):%Y-%m-%d %H:%M} German time"
O = [(2008, "SI11", "we anticipate volume growth that is twice as high as the rate of global GDP growth, and that our operating profit will grow at least twice as fast as our volume"),
     (2008, "SI12", "growing revenues at least twice as fast as global GDP and growing Group Profit from Operations at least twice as fast our revenues"),
     (2008, "SI20", "The results of the review so far indicate a substantial impact on earnings in the current fiscal year."),
     (2008, "SI13", "full-year Group profit from Operations and income from continuing operations will match the levels achieved in fiscal 2007"),
     (2008, "SI14", "Group Profit from Operations and income from continuing operations are expected to match the levels achieved in fiscal 2007"),
     (2009, "SI14", "Total Sectors profit is expected to be in the range from €8.0 to €8.5 billion in fiscal 2009. Growth in income from continuing operations is expected to exceed "
                    "growth in Total Sectors profit."),
     (2009, "SI15", "Total Sectors profit is expected to be in the range from €8.0 to €8.5 billion. Growth in income from continuing operations is expected to exceed growth in Total "
                    "Sectors profit."),
     (2009, "SI16", "Total Sectors profit is targeted to reach €8.0 to €8.5 billion in fiscal 2009, provided that customers do not materially slow conversion of booked orders to revenue"),
     (2009, "SI17", "Total Sectors profit for fiscal 2009 is expected to exceed the prior-year level of €6.6 billion. We expect growth in income from continuing operations in fiscal 2009 "
                    "to exceed growth in Total Sectors profit."),
     (2009, "SI18", None),
     (2010, "SI19", "we expect only a mid-single-digit percentage decline in organic revenue in fiscal 2010")]
i18 = line_index("SI18", r"^Outlook$")
o18 = next(l for l in text("SI18").split("\n")[i18 + 1:i18 + 6] if "Total Sectors profit" in l)
o18 = re.search(r"[^.]*Total Sectors profit(?:[^.]|\.\d)*\.", o18).group(0).strip()
GUIDES = []
for fy, sid, words in O:
    words = words or o18
    quote(sid, words)
    q = next((f"Q{x['q']} FY{yy(x['fy'])} release" for x in PRINTS if x["source"] == sid), "release of 2008-03-17 on the project reviews")
    GUIDES.append({"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": q, "words": words})
g10 = sentence("SI19", r"an increase of approximately (20)% in income from continuing operations compared to €(2\.457) billion in the prior year")
GUIDES[-1].update(income_growth=float(g10.group(1)), income_base_m=float(g10.group(2)) * 1000, income_quote=g10.group(0))
sentence("SI19", r"We expect Total Sectors profit between €6\.0 and €6\.5 billion in fiscal 2010")

# ══════════════════════════════════════════════════════════════════
# 5. The price basis: the 20-Fs' highest and lowest close of each calendar year, and their single closes
# ══════════════════════════════════════════════════════════════════
YEARLY = {}
for y, sid in ((2001, "SI5"), (2002, "SI7"), (2003, "SI7"), (2004, "SI7"), (2005, "SI7"), (2006, "SI7"), (2007, "SI8"), (2008, "SI9")):
    v = row(sid, str(y), 0, line_index(sid, r"^Annual highs and lows"))[0][:2]
    c = [x for d, x in AS_TRADED.items() if d[:4] == str(y)]
    assert abs(max(c) - v[0]) < 0.011 and abs(min(c) - v[1]) < 0.011, (y, v, max(c), min(c), "the SIE.DE closes are not the traded ones")
    YEARLY[str(y)] = {"high": v[0], "low": v[1], "source": sid}
SINGLE = {}
for sid in FY:
    m = re.search(r"On (\w+ \d+, \d{4}), the closing sale price per Siemens AG ordinary share on Xetra was €([\d.]+)", text(sid))
    if m:
        d = dt.datetime.strptime(m.group(1), "%B %d, %Y").date().isoformat()
        quote(sid, m.group(0))
        assert abs(AS_TRADED[d] - float(m.group(2))) < 0.006, (sid, d)
        SINGLE[d] = {"close": float(m.group(2)), "source": sid}
assert len(SINGLE) == 8

for sid in SOURCES:
    SOURCES[sid]["supports"] = ("selected financial data, income statement, segment totals, shares outstanding, share prices" if sid in FY else
                                "key figures, outlook, segment information, income statement of the quarter" if sid in PR else "the outlook for fiscal 2008")
FACTS = {"_doc_2008_2009": ("Siemens (Xetra: SIE) 2008-2009, generated by retro/generators/sie/gen_sie.py from the company's 20-F and 6-K filings (retro/README.md, 'SIE'). "
                            "Later ranges append."), "ticker": "SIE", "listed_on": "1996-11-08 (first day of the price series)", "sources": SOURCES, "history_vintages": VINTAGES,
         "prints": PRINTS, "guides": GUIDES, "dividends": [], "events": [], "company_names": [], "splits": [], "distributions": [], "one_off_tests": ONE_OFF,
         "rule_t": RULE_T, "price_basis": {"yearly_close_high_low": YEARLY, "single_closes": SINGLE}}
out = json.dumps(FACTS, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(D, "checklist_sie.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
if CHECK:
    print("identical" if open(OUT, encoding="utf-8").read() == out else "DIFFERS")
else:
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(out)
    print(f"{OUT}: {len(SOURCES)} sources, {len(VINTAGES)} vintages, {len(PRINTS)} prints, {len(GUIDES)} outlooks, {sum(map(len, CHECKLIST.values()))} quoted lines")
