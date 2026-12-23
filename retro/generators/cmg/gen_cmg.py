#!/usr/bin/env python3
"""Generate retro/facts/CMG.json (2008-2009) from Chipotle Mexican Grill, Inc.'s own filings (edgar.py's converted documents).

Every figure is read from its own labelled row of a named filing; every rate, margin, change and rule-T value is computed, never
typed; every quoted sentence is asserted present in its own filing word for word and written to the verbatim checklist
(retro/tools/verbatim.py). Only filings public by CUT are cited. The downloads (keep them outside the repository):

    python3 retro/tools/edgar.py index 1058090 <dir>
    python3 retro/tools/edgar.py fetch 1058090 <dir> --from 2006-01-01 --to 2009-12-31 --forms 8-K 10-K 10-Q
    python3 retro/tools/edgar.py fetch 1058090 <dir> --from 2006-01-26 --to 2006-01-26 --forms 424B2

    python3 -I retro/generators/cmg/gen_cmg.py --filings <dir> [--out retro/facts/CMG.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_cmg.json

2010-2013 is gen_cmg_2010.py, which loads this file; --check here then reports a difference, because the sheet holds the later range too.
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
_ap.add_argument("--out", default=os.path.join(REPO, "retro", "facts", "CMG.json"))
_ap.add_argument("--check", action="store_true", help="compare with the sheet on disk, write nothing")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
CUT = "2009-12-31"
CIK = 1058090
LISTING = "2006-01-26"             # the first day of trading, Yahoo's first point
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("CMG")
_off = chart["meta"]["gmtoffset"]
_q = chart["indicators"]["quote"][0]
DAYS = {dt.datetime.fromtimestamp(t + _off, dt.timezone.utc).date().isoformat(): (h, l)
        for t, h, l, c in zip(chart["timestamp"], _q["high"], _q["low"], _q["close"]) if c is not None}
TDAYS = sorted(DAYS)
FX = retro_tool.split_factor(chart, CUT)      # Yahoo's later factors undone: prices as traded
CHECK, TEXT = {}, {}

# ── sources: id -> (accession, document pattern, title, what it supports) ──
K, R99 = "10-K__*.rows.txt", "EX-99.1__*.rows.txt"
SRC = {
    "CG1": ("0001047469-06-000895", "424B2__*.rows.txt", "Chipotle prospectus of January 25, 2006",
            "five-year selected data, 2000-2004, and store data, 2002-2004"),
    "CG2": ("0001047469-06-003640", K, "Chipotle FY2005 10-K", "five-year selected data, 2001-2005"),
    "CG3": ("0001193125-07-033032", R99, "Chipotle Q4 2006 results (8-K earnings release)",
            "2005 diluted EPS without the reversal of the tax valuation allowance ($0.66)"),
    "CG4": ("0001193125-07-038325", K, "Chipotle FY2006 10-K",
            "five-year selected data, 2002-2006; restaurants, comparable sales, balance sheet, cash flow, business and risk text"),
    "CG5": ("0001193125-07-166748", R99, "Chipotle Q2 2007 results (8-K earnings release)", "Q2 2007 results"),
    "CG6": ("0001193125-07-229741", R99, "Chipotle Q3 2007 results (8-K earnings release)", "Q3 2007 results; outlook for 2007 and 2008"),
    "CG7": ("0001193125-08-031545", R99, "Chipotle Q4 2007 results (8-K earnings release)", "Q4 2007 and full-year 2007 results; outlook for 2008"),
    "CG8": ("0001193125-08-038764", K, "Chipotle FY2007 10-K",
            "five-year selected data, 2003-2007; restaurants, comparable sales, balance sheet, cash flow, business and risk text"),
    "CG9": ("0001193125-08-087966", R99, "Chipotle Q1 2008 results (8-K earnings release)", "Q1 2008 results; outlook for 2008"),
    "CG10": ("0001193125-08-156272", R99, "Chipotle Q2 2008 results (8-K earnings release)", "Q2 2008 results; outlook for 2008"),
    "CG11": ("0001193125-08-214438", R99, "Chipotle Q3 2008 results (8-K earnings release)",
             "Q3 2008 results; outlook for 2008 and 2009; the $100 million share repurchase program"),
    "CG12": ("0001193125-09-025546", R99, "Chipotle Q4 2008 results (8-K earnings release)", "Q4 2008 and full-year 2008 results; outlook for 2009"),
    "CG13": ("0001193125-09-033199", K, "Chipotle FY2008 10-K",
             "five-year selected data, 2004-2008; restaurants, comparable sales, balance sheet, cash flow, business and risk text"),
    "CG14": ("0001193125-09-084582", R99, "Chipotle Q1 2009 results (8-K earnings release)", "Q1 2009 results; outlook for 2009"),
    "CG15": ("0001193125-09-153125", R99, "Chipotle Q2 2009 results (8-K earnings release)", "Q2 2009 results; outlook for 2009"),
    "CG16": ("0001193125-09-212002", "EX-99.2__*.rows.txt", "Chipotle Q3 2009 results (8-K earnings release)", "Q3 2009 results; outlook for 2009 and 2010"),
    "CG17": ("0001193125-09-230301", R99, "Chipotle 8-K, share repurchase agreement of November 9, 2009", "repurchases of up to a further $100 million"),
    "CG18": ("0001193125-09-259436", R99, "Chipotle 8-K, conversion of the Class B shares, December 21, 2009",
             "the Class B shares converted one for one into a single class of common stock, NYSE: CMG"),
}


def path(sid):
    acc, pat = SRC[sid][:2]
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (sid, hits)
    return hits[0]


def text(sid):
    if sid not in TEXT:
        with open(path(sid), encoding="utf-8", errors="replace") as fh:
            raw = fh.read()
        TEXT[sid] = (re.sub(r"\s+", " ", raw), raw.split("\n"))
    return TEXT[sid]


def quote(sid, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    assert re.sub(r"\s+", " ", s) in text(sid)[0], (sid, s[:160])
    CHECK.setdefault(path(sid), []).append(s)
    return s


def when(sid):
    """(published, words) by the acceptance-time rule (retro/tools/edgar.py's)."""
    t = dt.datetime.fromisoformat(ROWS[SRC[sid][0]][1].replace("Z", "+00:00")).astimezone(ET)
    d = t.date().isoformat()
    hm = t.strftime("%H:%M")
    if hm >= "16:00":
        return min(x for x in TDAYS if x > d), f"accepted {d} {hm} ET (after the close), so dated the next trading day"
    return d, f"accepted {d} {hm} ET ({'before the open' if hm < '09:30' else 'during market hours'})"


PUB = {s: when(s)[0] for s in SRC}
assert all(p <= CUT for p in PUB.values())


def num(t):
    t = t.replace(",", "").replace("$", "").strip()
    if t in ("—", "–", "-"):
        return 0
    neg = t.startswith("(")
    v = float(t.strip("()% ").rstrip(")"))
    v = -v if neg else v
    return int(v) if v == int(v) and "." not in t else v


def line(sid, label, start=None, nth=0):
    """The nth row whose first cell is label (a compiled pattern may stand for it), after the line containing start."""
    lines = text(sid)[1]
    i0 = next(i for i, l in enumerate(lines) if start in l) if start else 0
    ok = label.fullmatch if hasattr(label, "fullmatch") else (lambda c: c == label)
    hits = [l for l in lines[i0:] if " | " in l and ok(l.split(" | ")[0].strip())]
    assert len(hits) > nth, (sid, label, start, nth)
    CHECK.setdefault(path(sid), []).append(hits[nth])
    return hits[nth]


def row(sid, label, start=None, nth=0, n=None):
    out = [num(c) for c in (x.strip() for x in line(sid, label, start, nth).split(" | ")[1:]) if c and c not in (")%", ")")]
    assert n is None or len(out) == n, (sid, label, out)
    return out


pct = lambda a, b: (b / a - 1) * 100
r1, r2 = lambda x: round(x + 0.0, 1), lambda x: round(x + 0.0, 2)
COSTS = {"food": "Food, beverage and packaging", "labor": "Labor", "occupancy": "Occupancy", "other": "Other operating costs"}
rlm = lambda t: (t["rev"] - sum(t[k] for k in COSTS)) / t["rev"] * 100           # the release's definition: revenue less restaurant operating costs, over revenue
opm = lambda t: t["op"] / t["rev"] * 100
sources = {}
for s, (acc, _, title, sup) in SRC.items():
    d, words = when(s)
    sources[s] = {"published": d, "title": title, "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}-index.htm",
                  "supports": sup, "filed": words}

# ── annual data: the five-year selected data of the prospectus and of each 10-K, USD thousands ──
SEL = {"CG1": "SELECTED CONSOLIDATED FINANCIAL DATA", "CG2": "Our selected consolidated financial data shown below",
       "CG4": "Our selected consolidated financial data shown below", "CG8": "Our selected consolidated financial data shown below",
       "CG13": "Our selected consolidated financial data shown below"}
Y = {"CG1": [2000, 2001, 2002, 2003, 2004], "CG2": list(range(2005, 2000, -1)), "CG4": list(range(2006, 2001, -1)),
     "CG8": list(range(2007, 2002, -1)), "CG13": list(range(2008, 2003, -1))}
OPL = re.compile(r"Income (\(loss\) )?from operations")
AN = {}
for s, yy in Y.items():
    if s == "CG1":                 # the statement's columns with five full years, not the summary's three
        start = "2000 | 2001 | 2002 | 2003 | 2004 | 2004 | 2005"
    else:
        start = SEL[s]
        line(s, str(yy[0]), start)
        assert [int(x) for x in line(s, str(yy[0]), start).split(" | ")] == yy
    g = lambda lab: dict(zip(yy, row(s, lab, start)[:5]))
    AN[s] = {"rev": g("Total revenue"), "food": g(COSTS["food"] + " costs"), "labor": g("Labor costs"), "occupancy": g("Occupancy costs"),
             "other": g(COSTS["other"]), "op": g(OPL), "pretax": g(re.compile(r"Income (\(loss\) )?before income taxes")),
             "net": g(re.compile(r"Net income( \(loss\))?"))}
    if s != "CG1":                 # the prospectus prints pre-reclassification shares beside pro forma ones: no per-share figure is taken from it
        AN[s]["eps"], AN[s]["shares"] = g("Diluted"), dict(zip(yy, row(s, "Diluted", start, nth=1)[:5]))
for a in Y:                        # no filing recasts a year: every filing that reports a year reports the same figures
    for b in Y:
        for k in set(AN[a]) & set(AN[b]):
            for y in set(AN[a][k]) & set(AN[b][k]):
                assert AN[a][k][y] == AN[b][k][y], (a, b, k, y)

# ── 2005 at the company's figure without the one-time tax benefit (the ACN rule on the mirror of the AAPL FY2002 test) ──
adj = {lab: row("CG3", lab, "Reconciliation of Net Income and Earnings Per Share", n=2) for lab in
       ("Net income, as reported", "Tax benefit from valuation allowance reversal", "Net income, adjusted", "Diluted EPS, as reported",
        "Tax benefit from valuation allowance reversal impact on EPS", "Diluted EPS, adjusted")}
EPS05 = adj["Diluted EPS, adjusted"][1]
assert adj["Net income, as reported"][1] == AN["CG4"]["net"][2005] and adj["Diluted EPS, as reported"][1] == AN["CG4"]["eps"][2005]
assert adj["Net income, as reported"][1] + adj["Tax benefit from valuation allowance reversal"][1] == adj["Net income, adjusted"][1]
assert -adj["Tax benefit from valuation allowance reversal"][1] > adj["Net income, adjusted"][1], "the benefit exceeds the year's income without it"
q05 = quote("CG3", "the tax benefit was a non-recurring event that had no cash impact")

# ── restaurants and comparable restaurant sales by year ──
STORES = {2002: ("CG1", 0), 2003: ("CG1", 1), 2004: ("CG1", 2)}
st = row("CG1", "Number of stores in operation at end of period(4)")
REST = {y: (st[i], s) for y, (s, i) in STORES.items()}
quote("CG1", "Includes company-operated stores only.")
RESTY = re.compile(r"Number of company[- ]operated restaurants as of the end of the year")
for s, yy in (("CG4", (2006, 2005, 2004)), ("CG8", (2007, 2006, 2005))):
    v = row(s, RESTY)[:3]
    for y, x in zip(yy, v):
        assert REST.get(y, (x,))[0] == x, (y, x)
        REST[y] = (x, REST[y][1] if y == 2004 else s)
v = row("CG13", RESTY)[:3]
assert v[1:] == [REST[2007][0], REST[2006][0]]
REST[2008] = (v[0], "CG13")
c1 = row("CG1", "Comp store sales growth(6)")
COMPS = {2002: (c1[0], "CG1"), 2003: (c1[1], "CG1")}
for s, yy in (("CG4", (2006, 2005, 2004)), ("CG8", (2007, 2006, 2005)), ("CG13", (2008, 2007, 2006))):
    for y, x in zip(yy, row(s, "Comparable restaurant sales increase", n=3)):
        assert COMPS.get(y, (x,))[0] == x
        COMPS.setdefault(y, (x, s))
quote("CG2", "Our comp store sales increases were 10.2% in 2005, 13.3% in 2004 and 24.4% in 2003.")

# ── rule T: every annual change of the ten years to 2006 that a filing public on 2008-01-04 reports: from the latest 10-K with both
#    years, else from the prospectus ──
rt_src = {2001: "CG1", 2002: "CG2", 2003: "CG4", 2004: "CG4", 2005: "CG4", 2006: "CG4"}
rt = {k: {"unit": u, "values": {}, "raw": {}} for k, u in (("comps", 1), ("rl_margin", 10), ("revenue", 1), ("restaurants", 1), ("op_margin", 10))}
KEYS = ("rev", *COSTS, "op")
for y in range(2001, 2007):
    s = rt_src[y]
    a, b = {k: AN[s][k][y - 1] for k in KEYS}, {k: AN[s][k][y] for k in KEYS}
    for name in ("rl_margin", "revenue", "op_margin"):
        rt[name]["raw"][str(y)] = {"prior": a, "year": b, "source": s}
    rt["revenue"]["values"][str(y)] = r2(pct(a["rev"], b["rev"]))
    rt["rl_margin"]["values"][str(y)] = r1((rlm(b) - rlm(a)) * 100)
    rt["op_margin"]["values"][str(y)] = r1((opm(b) - opm(a)) * 100)
    if y in COMPS:
        rt["comps"]["values"][str(y)], rt["comps"]["raw"][str(y)] = COMPS[y][0], {"comps": COMPS[y][0], "source": COMPS[y][1]}
    if y - 1 in REST:
        rt["restaurants"]["values"][str(y)] = r2(pct(REST[y - 1][0], REST[y][0]))
        rt["restaurants"]["raw"][str(y)] = {"prior": REST[y - 1][0], "year": REST[y][0], "source": REST[y][1]}
for k, t in rt.items():
    v = sorted(t["values"].values())
    n = len(v)
    med, worst, best, u = (v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2), v[0], v[-1], t["unit"]
    r = lambda x: math.floor(x / u + 0.5) * u
    t["thresholds"] = dict(zip(("BEAR", "BASE", "BULL", "XBULL"), (r(worst - (med - worst)), r(worst), r(med), r(best))))

# ── history vintages ──
CASH = ("Cash", "Cash and cash equivalents", "Available-for-sale securities")
LOSS = {y: AN["CG4" if y > 2001 else "CG2"]["eps"][y] for y in (2001, 2002, 2003)}


def vintage(sid, fy, norm, why_bits):
    yrs = [str(y) for y in range(2004, fy + 1)]              # 2001-2003 were losses with no figure without one-offs: the history starts with 2004
    a = AN[sid]
    lines = text(sid)[1]
    bs = next(i for i, l in enumerate(lines) if l.strip().lower() == "consolidated balance sheet" and i > 580)
    anchor = lines[bs]
    get = lambda lab: next((l for l in lines[bs:] if l.startswith(lab + " | ")), None)
    cash = 0
    for lab in CASH:
        l = get(lab)
        if l and lines.index(l, bs) < bs + 40:
            CHECK.setdefault(path(sid), []).append(l)
            cash += num(l.split(" | ")[1])
    assert cash > 0, sid
    debt = sum(row(sid, lab, anchor)[0] for lab in ("Current portion of deemed landlord financing", "Deemed landlord financing"))
    cfo = row(sid, "Net cash provided by operating activities", n=3)[0]
    capex = -row(sid, "Purchases of leasehold improvements, property and equipment, net", n=3)[0]
    sel = SEL[sid]
    rs = row(sid, "Restaurant sales", sel)[:2]
    try:
        fr = row(sid, "Franchise royalties and fees", sel)[:2]
    except AssertionError:
        fr = [0, 0]
    assert rs[0] + fr[0] == a["rev"][fy] and rs[1] + fr[1] == a["rev"][fy - 1]
    groups = [["Restaurant sales", round(rs[0] / 1000, 3), r1(pct(rs[1], rs[0]))]]
    if fr[0]:
        groups.append(["Franchise royalties and fees", round(fr[0] / 1000, 3), r1(pct(fr[1], fr[0]))])
    t = {k: a[k][fy] for k in KEYS}
    pt, tax = a["pretax"][fy], a["pretax"][fy] - a["net"][fy]
    f = f"FY{fy % 100:02d}"
    return {
        "published": PUB[sid], "published_note": f"FY{fy} 10-K", "fy_label": f, "sources": ["CG3", sid],
        "listing": LISTING, "company": "Chipotle Mexican Grill, Inc.", "exchange": "NYSE", "business_line": "fast-casual restaurants",
        "eps_normalized": {y: (EPS05 if y == "2005" else a["eps"][int(y)]) for y in yrs},
        "eps_gaap": {y: a["eps"][int(y)] for y in yrs}, "eps_sources": {y: ("CG3" if y == "2005" else sid) for y in yrs},
        "eps_first_excluded": {str(y): a["eps"][y] for y in range(fy - 4, 2004)},
        "revenue_usd_m": {y: round(a["rev"][int(y)] / 1000, 3) for y in yrs},
        "diluted_shares_m": {y: round(a["shares"][int(y)] / 1000, 3) for y in yrs}, "normalization": norm,
        "prev_fy_op_margin": r2(opm(t)), "prev_fy_op_margin_note": f"{f} income from operations over total revenue ({sid})",
        "prev_fy_pretax_margin": r2(pt / t["rev"] * 100), "prev_fy_pretax_margin_note": f"{f} income before income taxes over total revenue ({sid})",
        "prev_fy_growth": r1(pct(a["rev"][fy - 1], a["rev"][fy])), "prev_fy_comps": COMPS[fy][0], "prev_fy_restaurants": REST[fy][0],
        "tax_rate": round(tax / pt, 4), "tax_note": f"{f} provision over income before income taxes ({sid})",
        "groups": groups, "groups_basis": f"{f} revenue by line of the statement of income",
        "cash_m": round(cash / 1000, 1), "debt_m": round(debt / 1000, 1), "fcf_m": round((cfo - capex) / 1000, 1),
        "why": why_bits, "margin_signal_name": "Operating margin change",
        "raw": {"year": t, "pretax": pt, "tax": tax, "cfo": cfo, "capex": capex},
    }


def why(sid, risk):
    y = SRC[sid][2].split()[-2] + " 10-K"
    a = quote(sid, "People outside our company tend to categorize us as a “fast casual” concept")
    b = quote(sid, "The fast-casual segment of the restaurant industry is highly competitive and fragmented.")
    c = quote(sid, "fast-casual restaurants compete against other segments of the restaurant industry, including quick-service restaurants and casual dining restaurants")
    d = quote(sid, "report into a single segment")
    return (f"A restaurant company (the {y}: '{a}') whose regions '{d}'. '{b}' '{c}'. Its risk factors: '{quote(sid, risk)}'")


n05 = f"FY05 ${EPS05:.2f}, the company's figure without the reversal of its tax valuation allowance ('{q05}', CG3; $1.43 reported)"
CONF = "Our success depends to a significant extent on consumer confidence, which is influenced by general economic conditions and discretionary income levels."
norm = "diluted EPS as the 10-K reports it, on the shares as reclassified at the 2006 listing; " + n05
loss = lambda ys: "; the history starts with FY04 because " + " and ".join(f"FY{y % 100:02d} $({-LOSS[y]:.2f})" for y in ys) + (" was a loss" if len(ys) == 1 else " were losses")
vintages = [
    vintage("CG4", 2006, norm + loss([2002, 2003]), why("CG4", CONF)),
    vintage("CG8", 2007, norm + loss([2003]), why("CG8", "Negative consumer sentiment, in particular relating to difficulties in the housing and credit markets, has been widely reported in late 2007 and early 2008.")),
    vintage("CG13", 2008, norm + "; the history starts with FY04, the first year after losses", why("CG13", "Negative consumer sentiment in the wake of the economic downturn has been widely reported in 2008 and early 2009.")),
]
for v in vintages:
    quote(v["sources"][-1], "have not declared or paid any cash dividends")
    assert "cyclical" not in text(v["sources"][-1])[0].lower()

# ── prints ──
RESTL = re.compile(r"Number of (company-operated )?restaurants(\*| at end of period)?")
REVL = re.compile(r"(Total revenue|Revenue)")
REVX = {"CG14": "Restaurant sales"}              # the Q1 2009 release has this one revenue line and no total row


def outlook(sid, header, comps_line=None):
    """The outlook bullets under a header line that concern comparable sales, openings and the tax rate, word for word."""
    lines = text(sid)[1]
    i = next(i for i, l in enumerate(lines) if l.strip() == header)
    items = [quote(sid, comps_line)] if comps_line else []
    for l in lines[i + 1:]:
        if not l.startswith("• | "):
            break
        b = l[4:].strip()
        if re.search(r"omparable restaurant|openings|tax rate", b):
            items.append(quote(sid, b))
    assert len(items) >= 3, (sid, header, items)
    return items


def prt(sid, q, y, driver, looks, nxt, note=""):
    cur, pri = {}, {}
    for k, lab in {"rev": REVX.get(sid, REVL), **COSTS, "op": "Income from operations"}.items():
        cells = line(sid, lab).split(" | ")
        cur[k], pri[k] = num(cells[1]), num(cells[3])
    e, sh = row(sid, "Diluted", n=2), row(sid, "Diluted", nth=1, n=2)
    rest, comps = row(sid, RESTL, n=5), row(sid, "Comparable restaurant sales increases", n=5)
    m, m0 = rlm(cur), rlm(pri)
    stated = next(l for l in text(sid)[1] if re.match(r"Restaurant level operating margins (inc|dec)reased to", l))
    s1, s0 = (float(x) for x in re.findall(r"(\d+\.\d)%", stated)[:2])         # the release's own margins, to a tenth
    assert abs(m - s1) < 0.0501 and abs(m0 - s0) < 0.0501, (sid, m, s1, m0, s0)
    p = {"quarter": f"Q{q} {y}", "q": q, "fy": y, "published": PUB[sid], "source": sid, "release_time": when(sid)[1],
         "raw": {"cur": cur, "prior": pri, "restaurants": rest[0], "restaurants0": rest[4]},
         "revenue_m": round(cur["rev"] / 1000, 3), "revenue_pct": r1(pct(pri["rev"], cur["rev"])), "comps_pct": comps[0], "comps_prior": comps[4],
         "rl_margin": r2(m), "rl_margin_bp": r1((m - m0) * 100), "op_margin": r2(opm(cur)), "op_margin_bp": r1((opm(cur) - opm(pri)) * 100),
         "restaurants": rest[0], "restaurants_pct": r1(pct(rest[4], rest[0])),
         "avg_sales_k": row(sid, "Average restaurant sales", n=5)[0], "eps_q": e[0], "eps_q_prior": e[1], "diluted_shares_m": round(sh[0] / 1000, 3),
         "food_pct": r1(cur["food"] / cur["rev"] * 100), "food_pct_prior": r1(pri["food"] / pri["rev"] * 100),
         "labor_pct": r1(cur["labor"] / cur["rev"] * 100), "labor_pct_prior": r1(pri["labor"] / pri["rev"] * 100),
         "driver": quote(sid, driver), "outlook": looks, "note": note, "next_print": nxt}
    return p


LT = "at an average annual rate of at least 25%"
FULL = "For the full year {}, management expects the following:"
prints = [
    prt("CG5", 2, 2007, "Comparable restaurant sales growth was primarily due to an increase in customer visits.",
        {"2007": outlook("CG5", "Management also continues to expect the following for 2007:",
                         "For the full year 2007, management is updating its expectations for comparable restaurant sales by increasing the forecast to the high single to low double digit range.")},
        "Q3 2007 results"),
    prt("CG6", 3, 2007, next(m.group(0) for m in re.finditer(r"Comparable restaurant sales growth was [^.]*\.", text("CG6")[0])),
        {"2007": outlook("CG6", "Management also expects the following for 2007:",
                         "For the full year 2007, management now expects comparable restaurant sales increases in the low double digit range."),
         "2008": outlook("CG6", FULL.format(2008))},
        "Q4 2007 results", "long-term words, no field: '" + quote("CG6", "we remain comfortable with our ability to grow fully diluted earnings per share " + LT + " over the long-term") + "'"),
    prt("CG7", 4, 2007, next(m.group(0) for m in re.finditer(r"Comparable restaurant sales growth was [^.]*\.", text("CG7")[0])),
        {"2008": outlook("CG7", FULL.format(2008))}, "Q1 2008 results",
        "the quarter as reported, '" + quote("CG7", "which includes a $.01 non-recurring tax charge") + "'"),
    prt("CG9", 1, 2008, next(m.group(0) for m in re.finditer(r"Comparable restaurant sales growth was [^.]*\.", text("CG9")[0])),
        {"2008": outlook("CG9", FULL.format(2008))}, "Q2 2008 results",
        "long-term words, no field: '" + quote("CG9", "growing diluted earnings per share, over the long-term, " + LT) + "'"),
    prt("CG10", 2, 2008, "Comparable restaurant sales growth was primarily due to menu price increases and an increase in customer visits.",
        {"2008": outlook("CG10", "Management also expects the following for 2008:")}, "Q3 2008 results",
        "long-term words, no field: '" + quote("CG10", "we can grow diluted earnings per share over the long-term " + LT) + "'"),
    prt("CG11", 3, 2008, "Comparable restaurant sales growth was due to the impact of menu price increases associated with the addition of naturally raised meats.",
        {"2008": outlook("CG11", "Management also expects the following for full year 2008:"), "2009": outlook("CG11", FULL.format(2009))}, "Q4 2008 results"),
    prt("CG12", 4, 2008, "Comparable restaurant sales growth was due to the impact of menu price increases partially offset by a decline in customer visits.",
        {"2009": outlook("CG12", FULL.format(2009))}, "Q1 2009 results",
        "left in, no figure without them is published: '" + quote("CG12", "a $2.6 million one time non-cash straight line rent expense adjustment") + "', '" +
        quote("CG12", "largely offset by a $2.3 million cumulative unused gift card benefit to revenue") + "'"),
    prt("CG14", 1, 2009, "Comparable restaurant sales growth was due to the impact of menu price increases implemented in the fourth quarter of 2008 partially offset by a decline in customer visits.",
        {"2009": outlook("CG14", FULL.format(2009))}, "Q2 2009 results"),
    prt("CG15", 2, 2009, next(m.group(0) for m in re.finditer(r"Comparable restaurant sales growth was [^.]*\.", text("CG15")[0])),
        {"2009": outlook("CG15", "For 2009, management expects the following:")}, "Q3 2009 results"),
    prt("CG16", 3, 2009, "Comparable restaurant sales growth was due to the impact of menu price increases partially offset by a decline in customer visits.",
        {"2009": outlook("CG16", "For 2009, management expects the following:"), "2010": outlook("CG16", "For 2010, management expects the following:")},
        "Q4 2009 results"),
]
by = {p["quarter"]: p for p in prints}
for p in prints:                   # each year-ago column equals that quarter's own release
    o = by.get(f"Q{p['q']} {p['fy'] - 1}")
    if o:
        assert o["raw"]["cur"] == p["raw"]["prior"] and o["eps_q"] == p["eps_q_prior"] and o["restaurants"] == p["raw"]["restaurants0"] and o["comps_pct"] == p["comps_prior"], p["quarter"]

# a Q4 release's full year: the second statement, equal to the 10-K that follows
for sid, tk, y in (("CG7", "CG8", 2007), ("CG12", "CG13", 2008)):
    t = {k: num(line(sid, lab, nth=1).split(" | ")[1]) for k, lab in {"rev": REVL, **COSTS, "op": "Income from operations"}.items()}
    pt, net = num(line(sid, "Income before income taxes", nth=1).split(" | ")[1]), num(line(sid, "Net income", nth=1).split(" | ")[1])
    eps, sh = row(sid, "Diluted", nth=2, n=2), row(sid, "Diluted", nth=3, n=2)
    a = AN[tk]
    assert all(t[k] == a[k][y] for k in KEYS) and (pt, net, eps[0], sh[0]) == (a["pretax"][y], a["net"][y], a["eps"][y], a["shares"][y])
    comp = re.search(r"omparable [Rr]estaurant [Ss]ales [Ii]ncreased? (\d+\.\d)%|" + rf"{COMPS[y][0]}% increase in comparable restaurant sales", text(sid)[0])
    assert comp and quote(sid, f"{COMPS[y][0]}%")
    p, f = by[f"Q4 {y}"], f"FY{y % 100:02d}"
    p["fy_actual"] = {
        "fy": y, "fy_label": f, "eps_normalized": eps[0], "revenue_usd_m": round(t["rev"] / 1000, 3), "diluted_shares_m": round(sh[0] / 1000, 3),
        "normalization_note": f"{f} ${eps[0]:.2f} as reported ({sid})",
        "op_margin": r2(opm(t)), "op_margin_note": f"{f} income from operations over total revenue ({sid})",
        "pretax_margin": r2(pt / t["rev"] * 100), "pretax_margin_note": f"{f} income before income taxes over total revenue ({sid})",
        "growth": r1(pct(a["rev"][y - 1], t["rev"])), "comps": COMPS[y][0], "restaurants": p["restaurants"],
        "tax_rate": round((pt - net) / pt, 4), "tax_note": f"{f} provision over income before income taxes"}

# ── the price tables of the 10-Ks (highs and lows as traded) against Yahoo's highs and lows with its later factor undone ──
prices = []
for sid, y in (("CG4", 2006), ("CG8", 2007), ("CG13", 2008)):
    lines = text(sid)[1]
    tabs = [i for i, l in enumerate(lines) if l.startswith("First Quarter | ")]
    i = next(i for i in tabs if str(y) in " ".join(lines[max(0, i - 5):i]))
    for k, (a, b) in enumerate((("01-01", "03-31"), ("04-01", "06-30"), ("07-01", "09-30"), ("10-01", "12-31"))):
        hi, lo = (num(c) for c in lines[i + k].split(" | ")[1:3])
        CHECK.setdefault(path(sid), []).append(lines[i + k])
        d = [DAYS[x] for x in TDAYS if f"{y}-{a}" <= x <= f"{y}-{b}"]
        prices.append((f"Q{k + 1} {y}", hi, round(max(v[0] for v in d) * FX, 2), lo, round(min(v[1] for v in d) * FX, 2)))
assert all(abs(h / yh - 1) < 0.0125 and abs(l / yl - 1) < 0.0125 for _, h, yh, l, yl in prices), prices
off = [p for p in prices if abs(p[1] - p[2]) > 0.011 or abs(p[3] - p[4]) > 0.011]

facts = {
    "_doc": "Chipotle Mexican Grill, Inc. (NYSE: CMG, CIK 1058090): dated facts for the retrospective models. Generated by retro/generators/cmg/gen_cmg.py from "
            "the filings; do not edit by hand. Method notes: retro/README.md, 'CMG'.",
    "ticker": "CMG", "sources": sources, "rule_t": rt, "history_vintages": vintages, "prints": prints,
    "guides": [],
    "capital_returns": [
        {"published": PUB["CG4"], "source": "CG4", "text": "no dividend and no repurchase program announced: '" +
         quote("CG4", "We intend to continue to retain earnings for use in the operation and expansion of our business") + "' (FY2006 10-K)"},
        {"published": PUB["CG8"], "source": "CG8", "text": "no dividend and no repurchase program announced: '" +
         quote("CG8", "We intend to continue to retain earnings for use in the operation and expansion of our business") + "' (FY2007 10-K)"},
        {"published": PUB["CG11"], "source": "CG11", "text": "'" + quote("CG11", "its Board of Directors has approved the expenditure of up to $100 million to repurchase shares of the company’s Class B common stock") + "' (Q3 2008 release); no dividend"},
        {"published": PUB["CG17"], "source": "CG17", "text": "a second program: '" + quote("CG17", "The repurchases, if any, will be limited to a total aggregate purchase price of $100 million, exclusive of commissions.") + "' (8-K, November 2009); no dividend"}],
    "share_classes": [
        {"published": PUB["CG4"], "source": "CG4", "text": "Class A common stock; the Class B shares (CMG.B) trade beside it: '" + quote("CG4", "we now have two publicly-traded classes of common stock, class A and class B") + "'"},
        {"published": PUB["CG18"], "source": "CG18", "text": "common stock, a single class: '" + quote("CG18", "all trading in Chipotle common stock will be under the ticker symbol CMG") + "'"}],
    "dividends": [], "splits": [], "events": [], "company_names": [],
}
out = json.dumps(facts, ensure_ascii=False, indent=1) + "\n"
if A.check:
    same = open(A.out, encoding="utf-8").read() == out
    print("identical to the sheet on disk" if same else "DIFFERS from the sheet on disk")
    sys.exit(0 if same else 1)
with open(A.out, "w", encoding="utf-8") as fh:
    fh.write(out)
ck = {f: sorted(set(s)) for f, s in CHECK.items()}
with open(os.path.join(SP, "checklist_cmg.json"), "w", encoding="utf-8") as fh:
    json.dump(ck, fh, ensure_ascii=False, indent=1)
print(f"{A.out}: {len(vintages)} vintages, {len(prints)} prints; {sum(map(len, ck.values()))} strings to check")
print("price tables:", len(prices), "quarters; not equal to the cent:", off)
for k, t in rt.items():
    print(k, t["values"], t["thresholds"])
