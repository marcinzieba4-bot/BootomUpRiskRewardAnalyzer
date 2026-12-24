#!/usr/bin/env python3
"""
Extend retro/facts/PPG.json (PPG Industries, Inc., NYSE: PPG, CIK 79879) with 2022-2026: the facts public from 2022-01-01 to
2026-12-18, from PPG's own filings.

    python3 retro/tools/edgar.py index 79879 DIR
    python3 retro/tools/edgar.py fetch 79879 DIR --from 2022-01-01 --to 2026-12-19 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A
    python3 -I retro/generators/ppg/gen_ppg_2022.py DIR [--check]
    python3 -I retro/tools/verbatim.py DIR/checklist_2022.json

DIR is the edgar.py download directory (session scratchpad, never committed). The base is retro/facts/PPG.json as gen_ppg_2018.py
writes it: every earlier fact is asserted unchanged and this script only appends. As in gen_ppg_2018.py, every figure is read from its
own labelled row, every rate is computed, every quoted sentence is asserted in its own filing, and DIR/checklist_2022.json is written
for retro/tools/verbatim.py. Each source's date comes from EDGAR's acceptance time (UTC, converted to ET): at or after 16:00 ET, the
next trading day. Only filings accepted by 2026-12-18 are read. --check compares the output with the committed fact sheet (cut back to
its 2008-2021 base first).

The EPS basis, decided before anything was built: from 2021 the company's adjusted EPS leaves out amortization of acquired intangibles,
which recurs, and no filing prints 2021 or a later year without its listed one-offs alone. So 2021 and later are GAAP, from continuing
operations (the HON 2024 rule); 2015-2020 keep the company's figures on the old definition, which do exclude only one-offs. The fiscal-year
EPS ranges of 2023-2026 are on the new definition, so they are shown only.

Later ranges extend this file the same way, keeping every source id given here (PP130-PP163).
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
OUT = os.path.join(ROOT, "retro", "facts", "PPG.json")
ET = ZoneInfo("America/New_York")
CIK, START, CUT = "79879", "2022-01-01", "2026-12-18"
SPLIT = "2015-06-15"            # the first trading day on the two-for-one split's basis
D = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST = {}
sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402
_c = retro_tool.chart("PPG")
_q = _c["indicators"]["quote"][0]
_day = lambda t: dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
BARS = {_day(t): (h, l, c) for t, h, l, c in zip(_c["timestamp"], _q["high"], _q["low"], _q["close"]) if c is not None}
DAYS = sorted(BARS)
ALLROWS = {r[3]: r for r in json.load(open(os.path.join(D, "allrows.json"), encoding="utf-8"))}

# ── the base: the 2008-2021 sheet ────────────────────────────────────────────
LISTS = ("history_vintages", "history_restatements", "prints", "fx_effects", "fx_words", "guides", "quarter_guides", "dividends", "events",
         "splits", "print_revisions", "notices")
NEW_KEYS = ("_doc_2022_2026",)
TESTS = ("2021", "2022", "2023", "2024", "2025")
with open(OUT, encoding="utf-8") as fh:
    BASE = json.load(fh)
if CHECK:
    BASE = {k: v for k, v in BASE.items() if k not in NEW_KEYS}
    BASE["sources"] = {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= 129}
    BASE.update({k: [x for x in BASE[k] if x.get("published", x.get("effective")) < START] for k in LISTS})
    BASE["one_off_tests"] = {k: v for k, v in BASE["one_off_tests"].items() if k not in TESTS}
assert list(BASE["sources"]) == [f"PP{i}" for i in range(1, 130)] and not set(NEW_KEYS) & set(BASE), "the base holds PP1-PP129 alone"
assert all(x.get("published", x.get("effective")) < START for k in LISTS for x in BASE[k]) and not set(TESTS) & set(BASE["one_off_tests"])
BASE0 = copy.deepcopy(BASE)


# ── readers (gen_ppg_2018.py's) ───────────────────────────────────────────────────
def dated(acc):
    r = ALLROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day, hm = t.date().isoformat(), t.strftime("%H:%M")
    assert day <= CUT, (acc, day)
    stamp = f"{day} {hm} ET, "
    if hm >= "16:00":
        return next(d for d in DAYS if d > day), stamp + "after the close"
    return day, stamp + ("before the open" if hm < "09:30" else "during the session")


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
    assert norm(s) in norm(text(p)), (p, s[:140])
    CHECKLIST.setdefault(p, []).append(s)
    return s


def tok(c):
    c = c.strip().replace("$", "").replace("%", "").replace(",", "").replace(" ", "")
    if c in ("-", "—", "–", ""):
        return None
    neg = c.startswith("(")                    # "(1.4 | )%": the closing parenthesis can fall in the next cell
    return -float(c.strip("()")) if neg else float(c)


def cells(line):
    out = []
    for c in line.split("|")[1:]:
        c = c.strip()
        if re.fullmatch(r"\(?\$?\s*\(?\s*[\d,]+(\.\d+)?\s*\)?\s*%?", c) or c in ("-", "—", "–", "$—"):
            out.append(tok(c))
    return out


def rowre(p, pat, nth=0, width=None, pct=True):
    """The nth row whose first cell matches pat in full and which holds figures (width of them, if given; no percentages if pct is False)."""
    rs = [(l, cells(l)) for l in text(p).split("\n") if "|" in l and re.fullmatch(pat, l.split("|")[0].strip()) and cells(l)
          and (pct or "%" not in l)]
    rs = [r for r in rs if width is None or len(r[1]) == width]
    assert len(rs) > nth, (p, pat, nth, len(rs))
    quote(p, rs[nth][0])
    return rs[nth][1]


# ── sources, numbered in order of publication ────────────────────────────────
SRC = {}


def source(sid, sub, acc, title, supports):
    pub, filed = dated(acc)
    SRC[sid] = {"published": pub, "filed": filed, "title": title,
                "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}


A = "0000079879-"
fyq = lambda q: (int(q[3:]), int(q[1]))                      # "Q4 2022" -> (2022, 4)
REL = [("PP130", A + "22-000006", "Q4 2021"), ("PP132", A + "22-000022", "Q1 2022"), ("PP133", A + "22-000044", "Q2 2022"),
       ("PP135", A + "22-000075", "Q3 2022"), ("PP137", A + "23-000002", "Q4 2022"), ("PP140", A + "23-000023", "Q1 2023"),
       ("PP141", A + "23-000043", "Q2 2023"), ("PP142", A + "23-000060", "Q3 2023"), ("PP144", A + "24-000012", "Q4 2023"),
       ("PP146", A + "24-000094", "Q1 2024"), ("PP147", A + "24-000163", "Q2 2024"), ("PP149", A + "24-000213", "Q3 2024"),
       ("PP151", A + "25-000016", "Q4 2024"), ("PP153", A + "25-000130", "Q1 2025"), ("PP154", A + "25-000218", "Q2 2025"),
       ("PP155", A + "25-000306", "Q3 2025"), ("PP157", A + "26-000025", "Q4 2025"), ("PP160", A + "26-000167", "Q1 2026"),
       ("PP161", A + "26-000246", "Q2 2026"), ("PP162", A + "26-000315", "Q3 2026")]
RSID = {q: sid for sid, _, q in REL}
# the print after quarter n: its month, and the part of the month in which the latest release itself came (nothing later is read for it)
NEXT = {4: "April", 1: "July", 2: "October", 3: "January"}
TENK = [("FY2021", 2021, "PP131", A + "22-000009", "FY2021 10-K"), ("FY2022", 2022, "PP138", A + "23-000007", "FY2022 10-K"),
        ("FY2023", 2023, "PP145", A + "24-000040", "FY2023 10-K"), ("FY2024", 2024, "PP152", A + "25-000034", "FY2024 10-K"),
        ("FY2025", 2025, "PP158", A + "26-000046", "FY2025 10-K")]
KID = {k: sid for k, _, sid, _, _ in TENK}
TENQ = {"Q3 2022": ("PP136", A + "22-000078", "dividends per common share $0.62"),
        "Q3 2023": ("PP143", A + "23-000065", "dividends per common share $0.65; the currency effect on the quarter's sales"),
        "Q2 2024": ("PP148", A + "24-000167", "the currency effect on the quarter's sales"),
        "Q3 2024": ("PP150", A + "24-000217", "dividends per common share $0.68; the quarter's currency and divestiture effect, one figure for both"),
        "Q3 2025": ("PP156", A + "25-000311", "dividends per common share $0.71"), "Q3 2026": ("PP163", A + "26-000318", "dividends per common share $0.74")}
OTHERQ = {"Q1 2022": A + "22-000025", "Q2 2022": A + "22-000049", "Q1 2023": A + "23-000026", "Q2 2023": A + "23-000045", "Q1 2024": A + "24-000107",
          "Q1 2025": A + "25-000133", "Q2 2025": A + "25-000223", "Q1 2026": A + "26-000170", "Q2 2026": A + "26-000252"}     # read for agreement; no fact
for sid, acc, q in REL:
    y, n = fyq(q)
    source(sid, "eightk", acc, f"PPG Industries {q} earnings release (8-K Item 2.02, exhibit 99)",
           f"{q} statement of operations, business segment information, Regulation G reconciliation; what the release says of currency and of the "
           f"{'year' if (y, n) >= (2023, 1) else 'quarter'} ahead" + ("; 2022 and 2023 without the U.S. and Canada architectural coatings business" if q == "Q4 2024" else ""))
for k, y, sid, acc, doc in TENK:
    source(sid, "tenk", acc, f"PPG Industries {doc}", "statements of income and cash flows (three years; no five-year selected data), segments, earnings-per-share note, "
           "dividend, business description, risk factors" + ("; 2022 and 2023 without the U.S. and Canada architectural coatings business" if y == 2024 else ""))
for q, (sid, acc, sup) in TENQ.items():
    source(sid, "tenq", acc, f"PPG Industries {q} 10-Q", f"{q}: {sup}")
PRE22, PRE23, PRE26 = (A + x for x in ("22-000067", "23-000016", "26-000129"))
source("PP134", "eightk", PRE22, "PPG Industries 8-K of 2022-10-11 (Item 2.02, exhibit 99)", "Q3 2022 adjusted EPS below the range given in July")
source("PP139", "eightk", PRE23, "PPG Industries 8-K of 2023-04-03 (Item 2.02, exhibit 99)", "the Q1 2023 EPS ranges raised")
source("PP159", "eightk", PRE26, "PPG Industries 8-K of 2026-04-15 (Item 2.02, exhibit 99)", "Q1 2026 EPS ahead of the release")
SRC = dict(sorted(SRC.items(), key=lambda x: int(x[0][2:])))
assert list(SRC) == [f"PP{i}" for i in range(130, 164)]
assert [s["published"] for s in SRC.values()] == sorted(s["published"] for s in SRC.values()), "numbered in order of publication"
ALLSRC = {**BASE["sources"], **SRC}
pub = lambda sid: ALLSRC[sid]["published"]

# ── prices: whole cents as traded (these 10-Ks print no quarterly highs and lows) ──
bad = [d for d in DAYS if START <= d <= CUT and abs(round(BARS[d][2], 2) - BARS[d][2]) > 2e-3]
assert not bad, ("closes that are not whole cents as traded: an unlisted factor", bad[:5])
NCLOSE = sum(START <= d <= CUT for d in DAYS)

# ── annual figures: no selected data (Item 6 is reserved), so each 10-K's three income statement years ──
K13 = {k: path("tenk", acc, "EX-13.1__*.rows.txt") for k, _, _, acc, _ in TENK}
KP = {k: path("tenk", acc, "10-K_*.rows.txt") for k, _, _, acc, _ in TENK}
TWOSEG, THREESEG = ["Performance Coatings", "Industrial Coatings"], ["Global Architectural Coatings", "Performance Coatings", "Industrial Coatings"]


def after(p, header, pat, width):
    """The first row matching pat with width figures below the line that starts with header."""
    ls = text(p).split("\n")
    i = next(i for i, l in enumerate(ls) if re.match(header, l))
    l = next(l for l in ls[i:i + 6] if re.fullmatch(pat, l.split("|")[0].strip()) and len(cells(l)) == width)
    quote(p, l)
    return cells(l)


IS, SEG, SH, EPS = {}, {}, {}, {}
COS = "Cost of sales, exclusive of depreciation and amortization"
for f, y, *_ in TENK:
    p = KP[f]
    quote(p, "Item 6. [Reserved]")
    s, c, t = rowre(p, "Net sales", width=3, pct=False), rowre(p, COS, width=3, pct=False), rowre(p, "Income before income taxes", width=3, pct=False)
    IS[f] = {y - k: (s[k], c[k], t[k]) for k in range(3)}
    if y < 2024:
        rows = [rowre(p, n, width=3, pct=False) for n in TWOSEG]
        SEG[f] = {y - j: dict(zip(TWOSEG, (r[j] for r in rows))) for j in range(3)}
    else:
        rows = [rowre(p, "Net sales to external customers", i, 3) for i in range(3)]
        SEG[f] = {y - j: dict(zip(THREESEG, (r[j] for r in rows))) for j in range(3)}
    assert all(sum(SEG[f][x].values()) == IS[f][x][0] for x in IS[f]), f
    v = rowre(p, "Adjusted weighted average common shares outstanding", width=3)
    SH[f] = {y - k: v[k] for k in range(3)}
    e = after(p, r"Earnings per common share - assuming dilution( \(attributable to PPG\))?$", "Income from continuing operations, net of tax", 3)
    EPS[f] = {y - k: e[k] for k in range(3)}
assert EPS == {"FY2021": {2021: 5.93, 2020: 4.44, 2019: 5.22}, "FY2022": {2022: 4.33, 2021: 5.93, 2020: 4.44}, "FY2023": {2023: 5.35, 2022: 4.33, 2021: 5.93},
               "FY2024": {2024: 5.72, 2023: 5.16, 2022: 4.24}, "FY2025": {2025: 6.92, 2024: 5.72, 2023: 5.16}}
for a, b in (("FY2021", "FY2022"), ("FY2022", "FY2023"), ("FY2024", "FY2025")):      # each 10-K repeats the one before, but for the FY2024 10-K's recast
    assert all(EPS[a][y] == EPS[b][y] and IS[a][y] == IS[b][y] and SH[a][y] == SH[b][y] for y in EPS[a] if y in EPS[b]), (a, b)
assert SH["FY2023"][2023] == SH["FY2024"][2023] == 237.2 and SH["FY2023"][2022] == SH["FY2024"][2022] == 237.3
assert [IS["FY2023"][y][0] - IS["FY2024"][y][0] for y in (2023, 2022)] == [18246 - 16242, 17652 - 15614] == [2004, 2038]
quote(KP["FY2024"], "Net sales | $1,878 | $2,004 | $2,038")                          # the U.S. and Canada architectural coatings business's own sales
B2 = BASE["history_vintages"][-1]
assert B2["fy_label"] == "FY20" and all(IS["FY2021"][y][0] == round(B2["revenue_usd_b"][str(y)] * 1000) for y in (2019, 2020))
assert all(EPS["FY2021"][y] == B2["eps_gaap"][str(y)] and SH["FY2021"][y] == B2["diluted_shares_m"][str(y)] for y in (2019, 2020))

RP = {q: path("eightk", acc, "EX-99__*.rows.txt") for _, acc, q in REL}
rq = lambda q, s: quote(RP[q], s)
# ── why no figure of the company's is used from 2021: its adjusted EPS, and the amortization line in every reconciliation ──
YADJ, YAMO = {2020: 6.12, 2021: 6.77, 2022: 6.05, 2023: 7.67, 2024: 7.87, 2025: 7.58}, {2020: 0.42, 2021: 0.55, 2022: 0.53, 2023: 0.51, 2024: 0.42, 2025: 0.41}
for y, q, amo, adj in ((2021, "Q4 2021", "Acquisition-related amortization expense | 130 | 0.55 | 99 | 0.42",
                        "Adjusted net income, excluding certain items | $1,619 | $6.77 | $1,452 | $6.12"),
                       (2022, "Q4 2022", "Acquisition-related amortization expense | 126 | 0.53 | 130 | 0.55",
                        "Adjusted net income from continuing operations, excluding certain items | $1,436 | $6.05 | $1,619 | $6.77"),
                       (2023, "Q4 2023", "Acquisition-related amortization expense | 121 | 0.51 | 126 | 0.53",
                        "Adjusted net income from continuing operations, excluding certain items | $1,822 | $7.67 | $1,436 | $6.05"),
                       (2024, "Q4 2024", "Acquisition-related amortization expense (b) | 100 | 0.42 | 115 | 0.48",
                        "Adjusted net income from continuing operations, excluding certain items | $1,848 | $7.87 | $1,762 | $7.42"),
                       (2025, "Q4 2025", "Acquisition-related amortization expense | 94 | 0.41 | 100 | 0.42",
                        "Adjusted net income from continuing operations, excluding certain items | $1,722 | $7.58 | $1,848 | $7.87")):
    assert cells(rq(q, amo))[1] == YAMO[y] and cells(rq(q, adj))[1] == YADJ[y], y
# (2020's two figures differ by the amortization alone: the difference is the $5.70 the history holds. The same difference for 2021 is
#  $6.22, printed nowhere: a sensitivity, no input)
assert round(YADJ[2020] - YAMO[2020], 2) == B2["eps_normalized"]["2020"] == 5.70
for f in ("FY2021", "FY2022", "FY2023", "FY2024", "FY2025"):
    assert "6.22" not in text(KP[f]) or f != "FY2021", f
assert "6.22" not in text(RP["Q4 2021"])
REDEF = quote(KP["FY2021"], "Beginning in 2021, the Company reports adjusted earnings per diluted share excluding amortization expense relating to intangible assets from "
              "completed acquisitions")
# the one-off tests, per share after tax: the items each Q4 release lists, amortization left out as recurring
LISTED = {2021: 0.29, 2022: 1.19, 2023: 1.81, 2024: 1.73, 2025: 0.25}
TEST = {str(y): {"eps": EPS[f"FY{y}"][y], "listed": LISTED[y]} for y in LISTED}
assert tuple(TEST) == TESTS
for y in LISTED:
    e = TEST[str(y)]["eps"]
    assert abs(YADJ[y] - YAMO[y] - e - LISTED[y]) < 0.0051 and LISTED[y] < e, y          # no year is distorted; the listed items net to charges in each

# ── vintages ─────────────────────────────────────────────────────────────────
S = lambda d: {str(y): v for y, v in sorted(d.items())}
cur = {k: {int(y): v for y, v in B2[k].items()} for k in
       ("eps_normalized", "eps_gaap", "eps_sources", "revenue_usd_b", "revenue_sources", "diluted_shares_m", "shares_sources")}
ADJ_Y = {2019: (6.22, "PP124"), 2020: (5.70, "PP124")}          # 2015-2018 stay in cur, each from the latest 10-K that prints it
assert {y: (cur["eps_normalized"][y], cur["eps_sources"][y]) for y in ADJ_Y} == ADJ_Y
DOCK = {k: doc for k, _, _, _, doc in TENK}
QK = lambda k, s: f"'{quote(KP[k], s)}' ({DOCK[k]})"
COSTS = "Our financial results are significantly affected by the cost of raw materials."
TWO = "business is comprised of two reportable business segments: Performance Coatings and Industrial Coatings"
THREE = "business is comprised of three reportable business segments: Global Architectural Coatings, Performance Coatings and Industrial Coatings"
SEASON = "These cyclical activity levels result in the collection of outstanding receivables and lower inventory"
WHY = {k: [QK(k, TWO if y < 2024 else THREE if y == 2024 else "business is comprised of three reportable business segments:"), QK(k, COSTS),
           f"the only 'cyclical' in the {DOCK[k]} is about the seasons: {QK(k, SEASON)}"] for k, y, *_ in TENK}
WHY["FY2024"].append(QK("FY2024", "In December 2024, PPG completed the sale of 100% of its architectural coatings business in the U.S. and Canada"))
STORES = "Company-owned stores, home centers and other regional or national consumer retail outlets, paint dealers, concessionaires, independent distributors and direct to consumers"
FOCUS = "continued focus on reducing greenhouse gas emissions, water withdrawal and total energy use"
GHG = {"FY2021": "In 2021, we again made significant progress reducing our energy intensity, greenhouse gas emissions intensity and waste intensity."}
CARS = {"FY2021": "solutions for autonomous and battery-powered vehicles",
        "FY2022": "The growth of China’s electric vehicle subsegment, including significant opportunities for export activity, should benefit the Company’s automotive OEM business",
        "FY2023": "including combustion engine, commercial, and electric vehicles, and automotive parts and accessories, including battery-related components"}
CARS["FY2024"] = CARS["FY2025"] = CARS["FY2023"]
AIRISK = "The techniques, tools and tactics used in cyber-attacks evolve rapidly, including from emerging technologies such as advanced automation or artificial intelligence"
READS = {}
for f, p in KP.items():
    low, doc, y = norm(text(p)).lower(), DOCK[f], int(f[2:])
    # the MU and CAT rule: CYCLICAL needs the company's own words about its business; the one use of the word here is the seasons' working capital
    assert low.count("cyclic") == low.count("cyclical activity levels") == 1 and "streaming" not in low and "cloud" not in low, f
    assert not any(w in low for w in ("e-commerce", "ecommerce", "internet", "online", "amazon")), f
    assert not any(w in low for w in ("cryptocurrenc", "blockchain", "bitcoin", "digital currenc")), f
    assert not any(w in low for w in ("electrification", "electric car", "hybrid vehicle")), f
    assert not any(w in low for w in ("glp-1", "obesity", "weight loss", "weight-loss")), f
    assert low.count("electric vehicle") == {2021: 0, 2022: 4, 2023: 2, 2024: 2, 2025: 2}[y] and low.count("solutions for autonomous and battery-powered vehicles") == 1, f
    nai = low.count("artificial intelligence")
    assert nai == {2021: 0, 2022: 0, 2023: 0, 2024: 1, 2025: 3}[y] and "generative" not in low, (f, nai)
    no = lambda s: {"in_scope": False, "acknowledged": False, "reading": "out of scope: " + s}
    READS[f] = {
        "CLOUD": no(f"its scope names no maker of coatings; the {doc} does not contain the word 'cloud'"),
        "ECOMMERCE": no(f"its scope is retailers, malls and distributors, and PPG makes the paint its stores sell ('{quote(p, STORES)}'); the {doc} contains "
                        "none of 'e-commerce', 'internet', 'online' and 'Amazon'"),
        "STREAMING": no(f"PPG has no television network; the {doc} does not contain the word 'streaming'"),
        "ENERGY_TRANSITION": no(f"PPG holds no oil, gas or coal reserves and no refinery; the {doc}'s words on climate are about its own emissions "
                                f"('{quote(p, GHG.get(f, FOCUS))}')"),
        "EV": no("PPG sells carmakers coatings, adhesives and sealants, no powertrain part and no fuel, so an electric car needs its products as another car "
                 f"does; the {doc} names electric or battery cars as customers for its products ('{quote(p, CARS[f])}')"),
        "CRYPTO": no(f"PPG runs no payments network, bank or exchange; the {doc} contains none of 'cryptocurrency', 'blockchain' and 'bitcoin'")}
    paint = "PPG's product is paint and coatings, not software, hours of service or information; "       # live from 2022-11-30
    READS[f]["GENAI"] = no(paint + (
        f"the {doc} contains neither 'artificial intelligence' nor 'generative'" if y < 2024 else
        f"the {doc} names artificial intelligence only among the tools of cyber-attacks ('{quote(p, AIRISK)}')" if y == 2024 else
        f"the {doc} names artificial intelligence among the tools of cyber-attacks and as a technology PPG uses ('" +
        quote(p, "We are incorporating artificial intelligence technologies into our research, products, services and processes.") + "', '" +
        quote(p, "we face risks of competitive disadvantage if our competitors are able to more effectively use AI to create products or services at a lower cost or higher "
              "quality") + "'), not as a substitute for its products"))
    if y >= 2022:                                    # live from 2023-08-08, while the FY2022 10-K is the latest
        READS[f]["GLP1"] = no(f"PPG makes no food, drink, drug or medical device; the {doc} contains none of 'GLP-1', 'obesity' and 'weight loss'")
RECUR = "the company's adjusted figure also leaves out amortization of acquired intangibles, which recurs, and no filing prints the year without its listed one-offs alone"
LISTG = lambda ys, fm: ", ".join(f"${fm[y]:.2f}" for y in ys[:-1]) + (" and " if len(ys) > 1 else "") + f"${fm[ys[-1]]:.2f}"
NOF = "as no filing prints a full year on that basis without one-offs"
OLDG = {2015: 4.79, 2016: 2.04, 2017: 5.31, 2018: 5.40, 2019: 5.22, 2020: 4.44}
OLDA = {2015: 5.33, 2016: 5.64, 2017: 5.86, 2018: 5.92, 2019: 6.22, 2020: 5.70}
assert all(cur["eps_normalized"][y] == OLDA[y] and cur["eps_gaap"][y] == OLDG[y] for y in OLDA)


def basis(y):
    """The vintage's note on its EPS basis."""
    new, old = list(range(2021, y + 1)), list(range(max(2015, y - 9), 2021))
    ge = {2021: 5.93, 2022: 4.24 if y >= 2024 else 4.33, 2023: 5.16 if y >= 2024 else 5.35, 2024: 5.72, 2025: 6.92}
    s = (f"{new[0]}{f'-{y}' if len(new) > 1 else ''} GAAP ({LISTG(new, ge)}): {RECUR} (the AVGO, PFE and V rule; adjusted {LISTG(new, ADJP[y])}, shown only); "
         f"{old[0]}-2020 at the company's {LISTG(old, OLDA)} without the charges and gains it lists, amortization left in, each from the latest 10-K that prints it "
         f"(GAAP {LISTG(old, OLDG)}), the ACN rule")
    mid = {2013: "2013 and 2014 GAAP ($3.16, $3.82), ", 2014: "2014 GAAP $3.82, "}
    first = max(y - 9, 2013)
    if y - 9 <= 2014:
        s += "; " + mid[first] + NOF
    if y == 2021:
        s += "; 2012 GAAP $2.09 from the FY2016 10-K, with fiber glass"
    if y >= 2024:
        s += "; 2022 and later without the U.S. and Canada architectural coatings business, 2021 and earlier with it, as last published"
    return s + ", seams as published"


ADJP = {2021: YADJ, 2022: YADJ, 2023: YADJ, 2024: {**YADJ, 2023: 7.42, 2022: 5.84}, 2025: {**YADJ, 2023: 7.42, 2022: 5.84}}
quote(KP["FY2024"], "Adjusted earnings per diluted share, continuing operations* | $7.87 | $7.42 | $5.84")
DIVK = {"FY2021": (0.59, "59 cents per share was approved by the board of directors on January 20, 2022"),
        "FY2022": (0.62, "62 cents per share was approved by the board of directors on January 19, 2023"),
        "FY2023": (0.65, "65 cents per share was approved by the board of directors on January 18, 2024"),
        "FY2024": (0.68, "68 cents per share was approved by the board of directors on January 16, 2025"),
        "FY2025": (0.71, "71 cents per share was approved by the board of directors on January 15, 2026")}
BB = {"FY2021": 210, "FY2022": 190, "FY2023": 86, "FY2024": 752, "FY2025": 790}
pct = lambda a, b: round((a / b - 1) * 100, 1)
VINT = []
for f, y, sid, acc, doc in TENK:
    p, lo = KP[f], y - 9
    ov = lambda key, new: {k: v for k, v in sorted({**cur[key], **new}.items()) if k >= lo}
    # a year this 10-K no longer reports keeps its last published figure (cur); 2019 and 2020 keep the company's figures on the old definition (ADJ_Y)
    cur = {"eps_normalized": ov("eps_normalized", {k: v for k, v in EPS[f].items() if k not in ADJ_Y}), "eps_gaap": ov("eps_gaap", EPS[f]),
           "eps_sources": ov("eps_sources", {k: sid for k in EPS[f] if k not in ADJ_Y}),
           "revenue_usd_b": ov("revenue_usd_b", {k: round(v[0] / 1000, 3) for k, v in IS[f].items()}),
           "revenue_sources": ov("revenue_sources", {k: sid for k in IS[f]}),
           "diluted_shares_m": ov("diluted_shares_m", SH[f]), "shares_sources": ov("shares_sources", {k: sid for k in SH[f]})}
    assert len(cur["eps_normalized"]) == len(cur["revenue_usd_b"]) == len(cur["diluted_shares_m"]) == 10
    s, c, t = IS[f][y]
    fl = f"FY{y % 100:02d}"
    tax = rowre(p, "Income tax expense", width=3, pct=False)[0]
    ocf = rowre(p, "Cash from operating activities( - continuing operations)?", width=3, pct=False)[0]
    capex = -rowre(p, "Capital [Ee]xpenditures", width=3, pct=False)[0]
    assert (ocf, capex) == {2021: (1562, 371), 2022: (963, 518), 2023: (2411, 549), 2024: (1391, 721), 2025: (1936, 778)}[y]
    cash = rowre(p, "Cash and cash equivalents", width=2)[0]
    bb = next(-cells(l)[0] for l in text(p).split("\n") if l.startswith("Purchase of treasury stock |") and len(cells(l)) == 3 and cells(l)[0] == -BB[f] and quote(p, l))
    g, g0 = SEG[f][y], SEG[f][y - 1]
    rate, s_div = DIVK[f]
    v = {"published": pub(sid), "sources": [], "company": "PPG Industries, Inc.", "exchange": "NYSE", "fy_label": fl,
         "business_line": "coatings and specialty materials" if y < 2024 else "coatings and specialty products",
         "eps_gaap": S(cur["eps_gaap"]), "eps_normalized": S(cur["eps_normalized"]), "eps_sources": S(cur["eps_sources"]),
         "revenue_usd_b": S(cur["revenue_usd_b"]), "revenue_sources": S(cur["revenue_sources"]), "revenue_label": "net sales",
         "diluted_shares_m": S(cur["diluted_shares_m"]), "shares_sources": S(cur["shares_sources"]), "shares_note": B2["shares_note"],
         "pe_window_start": None, "normalization": "diluted EPS before accounting changes, each year from the latest filing that reports it; " + basis(y),
         "margin_signal_name": "Pre-tax margin change", "prev_fy_pretax_margin": round(t / s * 100, 2),
         "prev_fy_pretax_margin_note": f"{fl} income before income taxes ${t:,.0f}M / net sales ${s:,.0f}M ({doc})",
         "prev_fy_gross_margin": round((s - c) / s * 100, 2), "prev_fy_sales_growth": pct(s, IS[f][y - 1][0]),
         "prev_fy_coat_pct": pct(sum(g.values()), sum(g0.values())), "prev_fy_chem_pct": None,
         "tax_rate": round(tax / t, 4), "tax_note": f"{fl} income tax expense ${tax:,.0f}M / pre-tax ${t:,.0f}M ({doc})",
         "fcf_label": fl, "fcf_b": round((ocf - capex) / 1000, 3),
         "fcf_note": f"cash from operating activities{' of continuing operations' if y >= 2024 else ''} ${ocf:,.0f}M less capital expenditures ${capex:,.0f}M",
         "cash_b": round(cash / 1000, 3), "cash_note": f"cash and cash equivalents ${cash:,.0f}M at {fl} year end",
         "dividend_annual": round(rate * 4, 2), "dividend_note": f"${rate:.2f} a quarter: 'The latest quarterly dividend of {quote(K13[f], s_div)}' ({doc})",
         "cash_return_text": f"purchase of treasury stock ${bb:,.0f}M in {fl} ({doc}, statement of cash flows)",
         "groups": sorted([[n, round(x / 1000, 3), pct(x, g0[n])] for n, x in g.items()], key=lambda x: -x[1]),
         "groups_basis": f"{fl} net sales by reportable segment ({doc}, segment results)", "why": "; ".join(WHY[f]), "theme_reads": READS[f],
         "eps_published": {str(a): pub(x) for a, x in cur["eps_sources"].items() if pub(x) < SPLIT},
         "shares_published": {str(a): pub(x) for a, x in cur["shares_sources"].items() if pub(x) < SPLIT}}
    ids = {i for k in ("eps_sources", "revenue_sources", "shares_sources") for i in cur[k].values()} | {sid}
    v["sources"] = sorted(ids, key=lambda x: int(x[2:]))
    VINT.append(v)

# ── prints ───────────────────────────────────────────────────────────────────
MON = {1: "Jan", 4: "Apr", 7: "Jul", 10: "Oct"}
RUSSIA = "In the first quarter 2022, the Company recorded impairment and other related charges associated with the wind down of the company’s operations in Russia."
ANNUITY = ("PPG purchased group annuity contracts that transferred pension benefit obligations for certain of the company’s retirees in the U.S. to third-party insurance "
           "companies, resulting in a non-cash pension settlement charge")
rq("Q4 2024", "Business restructuring-related costs, net (c) | 362 | 48 | 13.2% | 16 | 3 | 18.8%")
rq("Q4 2023", "Impairment and other related charges, net(c) | 160 | — | —% | 15 | 4 | 24.7%")
rq("Q4 2021", "Business restructuring-related costs, net(c) | 67 | 17 | 25.3% | 24 | 6 | 26.8%")
rq("Q2 2022", "Impairment and other related (income)/charges, net | (60) | — | 230 | —")
rq("Q1 2023", "Pension settlement charge | 190 | —")
rq("Q1 2022", "Impairment and other related charges | 290 | —")
NOTE = {"Q4 2021": "the pre-tax margin carries business restructuring costs ($67M) and a pension settlement charge ($50M)",
        "Q1 2022": f"the pre-tax margin carries a $290M impairment charge ('{rq('Q1 2022', RUSSIA)}')",
        "Q2 2022": "the pre-tax margin carries impairment income of $60M",
        "Q1 2023": f"the pre-tax margin carries a $190M charge ('{rq('Q1 2023', ANNUITY)}'); the year-ago quarter's carries a $290M impairment charge",
        "Q4 2023": "the pre-tax margin carries a $160M impairment charge ('" + rq("Q4 2023", "non-cash charge of $0.67 reflecting goodwill impairment for the Traffic Solutions "
                                                                                 "business") + "')",
        "Q1 2024": "the year-ago quarter's pre-tax margin carries a $190M pension settlement charge",
        "Q4 2024": "'" + rq("Q4 2024", "The company’s financial results for all periods presented have been recast to reflect the divested U.S. and Canada architectural "
                            "coatings business as discontinued operations.") + "' The pre-tax margin carries business restructuring costs of $362M; the year-ago quarter's a "
                   "$160M impairment charge",
        "Q4 2025": "the year-ago quarter's pre-tax margin carries business restructuring costs of $362M"}
usd = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"


def rates(raw):
    """A print's derived fields from its raw figures."""
    gm, gm0 = (raw["rev_m"] - raw["cos_m"]) / raw["rev_m"] * 100, (raw["rev_prior_m"] - raw["cos_prior_m"]) / raw["rev_prior_m"] * 100
    pm, pm0 = raw["pretax_m"] / raw["rev_m"] * 100, raw["pretax_prior_m"] / raw["rev_prior_m"] * 100
    return {"sales_b": round(raw["rev_m"] / 1000, 3), "sales_pct": pct(raw["rev_m"], raw["rev_prior_m"]), "coat_pct": pct(raw["coat_m"], raw["coat_prior_m"]),
            "chem_pct": None}, {"gross_margin": round(gm, 2), "gross_margin_bp": round((gm - gm0) * 100, 1), "pretax_margin": round(pm, 2),
                                "pretax_margin_bp": round((pm - pm0) * 100, 1)}


PRINTS = []
for sid, acc, q in REL:
    fy, n = fyq(q)
    p, ncol = RP[q], 4 if n > 1 else 2
    ls = text(p).split("\n")
    # the statement of operations: its first cost of sales row with ncol figures, right below its net sales (from 2025 the segments have such rows too)
    i = next(i for i, l in enumerate(ls) if l.startswith(COS + " |") and len(cells(l)) == ncol)
    assert re.match(r"Net sales \|", ls[i - 1]), (q, ls[i - 1])
    s, c = cells(quote(p, ls[i - 1])), cells(quote(p, ls[i]))
    t = rowre(p, "Income before income taxes", width=ncol)
    sh = rowre(p, "Average shares outstanding - assuming dilution", width=ncol)
    i = next(i for i, l in enumerate(ls) if re.match(r"Earnings per common share.*assuming dilution:?( \||$)", l))
    row = ls[i] if cells(ls[i]) else ls[i + 1]
    assert re.match(r"Earnings per common share|Income from continuing operations, net of tax \|", row), (q, row)
    e = cells(quote(p, row))
    assert len(e) == ncol == len(s) == len(c), (q, row)
    # the segments' net sales, quarter and year-ago quarter: by name from the segment table to Q3 2024 (the Q2 2023 release's headline table misprints
    # $1,752M for Industrial Coatings a year before; its segment table and the 10-Q have $1,762M, which adds up), then from each segment's own table
    segn = TWOSEG if (fy, n) < (2024, 4) else THREESEG
    if len(segn) == 2:
        rows = [(l, cells(l)[:2]) for x in segn for l in [next(l for l in ls if l.startswith(x + " |") and len(cells(l)) == ncol)]]
    else:
        rows = [(l, cells(l)[:2]) for l in ls if re.match(r"Net sales( \(a\))? \|", l) and len(cells(l)) >= 2 and cells(l)[:2] != s[:2]][:3]
    seg = {x: r[1] for x, r in zip(segn, rows)}
    for r in rows:
        quote(p, r[0])
    assert [sum(v[j] for v in seg.values()) for j in (0, 1)] == s[:2], (q, seg, s)
    adj = [(l, cells(l)) for l in ls if re.match(r"Adjusted net income", l) and len(cells(l)) == 4]
    a1, a0 = cells(quote(p, adj[0][0]))[1::2]
    en = (f"GAAP diluted EPS from continuing operations {usd(e[0])} against {usd(e[1])}; the company's adjusted {usd(a1)} against {usd(a0)} "
          "(without amortization of acquired intangibles too; shown only)")
    raw = {"rev_m": s[0], "rev_prior_m": s[1], "cos_m": c[0], "cos_prior_m": c[1], "pretax_m": t[0], "pretax_prior_m": t[1],
           "diluted_shares_m": sh[0], "coat_m": s[0], "coat_prior_m": s[1], "glass_m": 0.0, "glass_prior_m": 0.0}
    r1, r2 = rates(raw)
    say = lambda j: " + ".join(f"${seg[x][j]:,.0f}M" for x in segn)
    r = {"quarter": q, "fy": fy, "q": n, "published": pub(sid), "source": sid,
         "release": f"{MON[int(pub(sid)[5:7])]} {int(pub(sid)[8:])}", "release_time": f"8-K accepted {SRC[sid]['filed']}", "raw": raw, **r1,
         "seg_note": f"coatings segments {say(0)} against {say(1)} (the release's segment tables{', the first with three segments' if q == 'Q4 2024' else ''})", **r2,
         "eps_q": e[0], "eps_q_prior": e[1], "diluted_shares_m": sh[0],
         "next_print": f"Q{n % 4 + 1} {fy + (n == 4)} print ({'late ' if int(SRC[sid]['filed'][8:10]) >= 25 else 'mid-'}{NEXT[n]})", "eps_note": en}
    if q in NOTE:
        r["note"] = NOTE[q]
    r["no_optical"] = r["no_glass"] = True
    if n == 4:
        ey, tax = e[2:], rowre(p, "Income tax expense(\\(a\\))?", width=4)[2]
        fl, fp, k = f"FY{fy % 100:02d}", f"FY{(fy - 1) % 100:02d}", f"FY{fy}"
        assert ey == [EPS[k][fy], EPS[k][fy - 1]] and s[2:] == [IS[k][fy][0], IS[k][fy - 1][0]] and sh[2] == SH[k][fy] and t[2] == IS[k][fy][2], (q, ey)
        assert c[2] == IS[k][fy][1], q
        r["fy_actual"] = {
            "fy": fy, "fy_label": fl, "eps_normalized": ey[0], "revenue_usd_b": round(s[2] / 1000, 3), "revenue_label": "net sales",
            "diluted_shares_m": sh[2], "normalization_note": f"{fl} ${ey[0]:.2f} GAAP diluted EPS from continuing operations (the company's adjusted ${YADJ[fy]:.2f} also leaves "
                                                             f"out amortization of acquired intangibles, ${YAMO[fy]:.2f}, which recurs; {q} release)",
            "pretax_margin": round(t[2] / s[2] * 100, 2),
            "pretax_margin_note": f"{fl} income before income taxes ${t[2]:,.0f}M / net sales ${s[2]:,.0f}M ({q} release)",
            "gross_margin": round((s[2] - c[2]) / s[2] * 100, 2), "sales_growth": pct(s[2], s[3]), "coat_pct": pct(s[2], s[3]),
            "chem_pct": None, "tax_rate": round(tax / t[2], 4),
            "tax_note": f"{fl} income tax expense ${tax:,.0f}M / pre-tax ${t[2]:,.0f}M"}
        if q == "Q4 2024":              # the release recasts 2023 (EPS and net sales) and 2022 (net sales alone) without the business sold in December 2024
            rq(q, "Total net sales to external customers | $15,614")
            wo = "without the U.S. and Canada architectural coatings business"
            r["fy_actual"].update(restates_eps={"2023": ey[1]}, restates_eps_note=f"FY23 ${ey[1]:.2f} {wo}, as that release prints it (GAAP $5.35 with it)",
                                  restates_revenue={"2022": 15.614, "2023": round(s[3] / 1000, 3)},
                                  restates_revenue_note=f"FY22 and FY23 net sales $15,614M and ${s[3]:,.0f}M {wo}, as that release prints them")
    PRINTS.append(r)
by = {p["quarter"]: p for p in [*BASE["prints"], *PRINTS]}
REC = {"Q4 2024": "the recast of the U.S. and Canada architectural coatings business", "Q1 2025": 1, "Q2 2025": 1, "Q3 2025": 1}
for p in PRINTS:                        # each year-ago column is the quarter as first published, but where the sold business has left it
    p0, a, b = by[f"Q{p['q']} {p['fy'] - 1}"], p["raw"], None
    b = p0["raw"]
    same = (a["rev_prior_m"], a["cos_prior_m"], a["pretax_prior_m"], p["eps_q_prior"]) == (b["rev_m"], b["cos_m"], b["pretax_m"], p0["eps_q"])
    if p["quarter"] not in REC and not same:
        print("year-ago column differs:", p["quarter"], (a["rev_prior_m"], a["cos_prior_m"], a["pretax_prior_m"], p["eps_q_prior"]),
              (b["rev_m"], b["cos_m"], b["pretax_m"], p0["eps_q"]))
    assert a["rev_prior_m"] == b["rev_m"] or p["quarter"] in REC, p["quarter"]

# ── the currency effect on each quarter's sales: from the release to Q1 2023 and where a later one states it, else from the 10-Q of the next day ──
QP = {q: path("tenq", v[1], "10-Q__*.rows.txt") for q, v in TENQ.items()}
QP.update({q: path("tenq", acc, "10-Q__*.rows.txt") for q, acc in OTHERQ.items()})


def block(q):
    """The 10-Q's own list of what moved the quarter's net sales (its first; the year to date has a second)."""
    tx, r = text(QP[q]), by[q]["raw"]
    m = re.search(r"\nNet sales (in|de)creased \$(\d+) million due to the following:", tx)
    assert int(m[2]) * (1 if m[1] == "in" else -1) == r["rev_m"] - r["rev_prior_m"], (q, m[0])
    return tx[m.start():tx.index("For specific business results", m.start())]


U = "unfavorable foreign currency translation ({:+g}%)"
EFFECT = [(q, x, None, U.format(x)) for q, x in (("Q4 2021", -1.0), ("Q1 2022", -3.0), ("Q2 2022", -4.0), ("Q3 2022", -6.0), ("Q4 2022", -5.0), ("Q1 2023", -2.0))] + [
    ("Q3 2023", 2.0, "PP143", "Favorable foreign currency translation (+2%)"), ("Q2 2024", -1.0, "PP148", "Unfavorable foreign currency translation (-1%)"),
    ("Q1 2025", -3.0, None, "unfavorable foreign currency translation of 3%"), ("Q3 2025", 2.0, None, "positive foreign currency translation of 2%"),
    ("Q1 2026", 6.0, None, "positive foreign currency translation of 6%"), ("Q2 2026", 2.0, None, "positive foreign currency translation of 2%"),
    ("Q3 2026", 1.0, None, "positive foreign currency translation of 1%")]
FX = []
for q, x, sid, sq in EFFECT:
    s1 = sid or RSID[q]
    FX.append({"quarter": q, "published": pub(s1), "source": s1, "total_pct": by[q]["sales_pct"], "fx_pct": x, "lc_pct": round(by[q]["sales_pct"] - x + 0.0, 1),
               "note": f"'{quote(QP[q] if sid else RP[q], sq)}'", **({} if sid else {"doc": "the release states"})})
    if q[:2] != "Q4":
        assert f"avorable foreign currency translation ({x:+g}%)" in block(q), q         # the 10-Qs' points are the releases'
        assert (x < 0) == ("Unfavorable foreign currency" in block(q)), q
TOTAL = r"currency translation (\([+-]|of \d|\(\d)"
for q in ("Q2 2023", "Q1 2024", "Q2 2025"):          # neither the release nor the 10-Q's list names a currency effect on the total
    assert "currency" not in block(q) and not re.search(TOTAL, text(RP[q])), q
for q in ("Q3 2023", "Q4 2023", "Q2 2024", "Q3 2024", "Q4 2024"):
    assert not re.search(TOTAL, text(RP[q])), q
assert [m[0] for m in re.finditer(TOTAL + ".*", text(RP["Q4 2025"]))] == ["currency translation of 1%, while divestitures reduced net sales by 3%."]    # the full year's
BOTH = "Unfavorable foreign currency translation and divestiture-related sales (-1%)"
assert BOTH in block("Q3 2024")
WORDS = [{"quarter": "Q3 2024", "published": pub("PP150"), "source": "PP150", "words": f"'{quote(QP['Q3 2024'], BOTH)}', one figure for both"}]

# ── guidance ─────────────────────────────────────────────────────────────────
# eps_exam: ranges on the company's adjusted basis, without amortization of acquired intangibles, which recurs (shown only); rev_words: organic
# sales in words; volume: what a filing says of the next quarter's volumes or organic sales in words, a component of sales (shown only)
P22, P23, P26 = (path("eightk", x, "EX-99__*.rows.txt") for x in (PRE22, PRE23, PRE26))
words = lambda q, s: {"quarter": q, "words": s}
ORG = {"rev_basis": "organic sales"}
GUIDES = [
    {"source": "PP130", "doc": "Q4 2021 release", "fy": 2022, "volume": words("Q1 2022", rq("Q4 2021", "Aggregate net sales volumes down a mid-single-digit percentage"))},
    {"source": "PP132", "doc": "Q1 2022 release", "fy": 2022, "volume": words("Q2 2022", rq("Q1 2022", "Aggregate sales volumes down a low-to-mid-single-digit percentage"))},
    {"source": "PP133", "doc": "Q2 2022 release", "fy": 2022, "volume": words("Q3 2022", rq("Q2 2022", "Aggregate sales volumes flat to down a low-single-digit percentage"))},
    {"source": "PP134", "doc": "8-K of 2022-10-11", "fy": 2022, "volume": words("Q3 2022", quote(
        P22, "it expects third quarter 2022 adjusted earnings per diluted share to be between 5% and 7% below the low end of the company’s forecasted range of $1.75 to $2.00"))},
    {"source": "PP135", "doc": "Q3 2022 release", "fy": 2022, "volume": words("Q4 2022", rq("Q3 2022", "Aggregate sales volumes down a mid-single-digit percentage"))},
    {"source": "PP137", "doc": "Q4 2022 release", "fy": 2023, "volume": words("Q1 2023", rq("Q4 2022", "Aggregate sales volumes down a mid-single-digit percentage"))},
    {"source": "PP140", "doc": "Q1 2023 release", "fy": 2023, "eps_exam": [6.95, 7.25],
     "eps_quote": rq("Q1 2023", "Adjusted EPS of $6.95 to $7.25, excluding amortization expense"),
     "volume": words("Q2 2023", rq("Q1 2023", "Aggregate sales volumes flat with equal potential for slight improvement or decrease of a low single-digit percentage"))},
    {"source": "PP141", "doc": "Q2 2023 release", "fy": 2023, "eps_exam": [7.28, 7.48], "eps_quote": rq("Q2 2023", "Adjusted EPS | $1.85 – $1.95 per share | $7.28 - $7.48 per share"),
     "volume": words("Q3 2023", rq("Q2 2023", "Total organic sales | up low single digit % YOY"))},
    {"source": "PP142", "doc": "Q3 2023 release", "fy": 2023, "eps_exam": [7.58, 7.64], "eps_quote": rq("Q3 2023", "Adjusted EPS | $1.44 - $1.50 per share | $7.58 - $7.64 per share"),
     "volume": words("Q4 2023", rq("Q3 2023", "Total organic sales | Up or down a low single-digit percent"))},
    {"source": "PP144", "doc": "Q4 2023 release", "fy": 2024, "eps_exam": [8.34, 8.59], "eps_quote": rq("Q4 2023", "Adjusted EPS | $1.80 - $1.87 per share | $8.34 - $8.59 per share")},
    {"source": "PP146", "doc": "Q1 2024 release", "fy": 2024, "eps_exam": [8.34, 8.59], "eps_quote": rq("Q1 2024", "Adjusted EPS | $2.42 - $2.52 per share | $8.34 - $8.59 per share"),
     "rev_words": rq("Q1 2024", "Organic sales growth | Up low single digits | Up low single digits"), **ORG},
    {"source": "PP147", "doc": "Q2 2024 release", "fy": 2024, "eps_exam": [8.15, 8.30], "eps_quote": rq("Q2 2024", "Adjusted EPS | $2.10 - $2.20 per share | $8.15 - $8.30 per share"),
     "rev_words": rq("Q2 2024", "Organic sales growth | Flat to up low single digits | Flat to up low single digits"), **ORG},
    {"source": "PP149", "doc": "Q3 2024 release", "fy": 2024, "eps_exam": [8.15, 8.30],
     "eps_quote": rq("Q3 2024", "adjusted earnings per share to be at the low end of the $8.15 to $8.30 range"), "rev_words": rq("Q3 2024", "expecting organic sales to be flat"), **ORG},
    {"source": "PP151", "doc": "Q4 2024 release", "fy": 2025, "eps_exam": [7.75, 8.05],
     "eps_quote": rq("Q4 2024", "adjusted earnings per share for the full year 2025 will be in the range of $7.75 to $8.05"),
     "rev_words": rq("Q4 2024", "organic sales growth of a low single-digit percentage for the year"), **ORG},
    {"source": "PP153", "doc": "Q1 2025 release", "fy": 2025, "eps_exam": [7.75, 8.05],
     "eps_quote": rq("Q1 2025", "The company reaffirms the adjusted earnings per share guidance of $7.75 to $8.05 for the full-year 2025")},
    {"source": "PP154", "doc": "Q2 2025 release", "fy": 2025, "eps_exam": [7.75, 8.05],
     "eps_quote": rq("Q2 2025", "The company is reaffirming its adjusted earnings per share guidance of $7.75 to $8.05 for the full-year 2025")},
    {"source": "PP155", "doc": "Q3 2025 release", "fy": 2025, "eps_exam": [7.60, 7.70],
     "eps_quote": rq("Q3 2025", "The company's adjusted earnings per share guidance is $7.60 to $7.70 for the full-year 2025")},
    {"source": "PP157", "doc": "Q4 2025 release", "fy": 2026, "eps_exam": [7.70, 8.10],
     "eps_quote": rq("Q4 2025", "adjusted earnings per share for the full-year 2026 will be in the range of $7.70 to $8.10"),
     "rev_words": rq("Q4 2025", "organic sales to be in the range of flat to low single-digit percentage growth for the full year"), **ORG},
    {"source": "PP159", "doc": "8-K of 2026-04-15", "fy": 2026, "volume": words("Q1 2026", quote(
        P26, "first quarter 2026 earnings per diluted share (EPS) is $1.70 and adjusted EPS is $1.83"))},
    {"source": "PP160", "doc": "Q1 2026 release", "fy": 2026, "eps_exam": [7.70, 8.10],
     "eps_quote": rq("Q1 2026", "We are maintaining our full-year earnings per share guidance range of $7.70 to $8.10"),
     "volume": words("Q2 2026", rq("Q1 2026", "both second quarter organic sales and adjusted earnings per share in the range of flat to growth of a low single-digit percentage"))},
    {"source": "PP161", "doc": "Q2 2026 release", "fy": 2026, "eps_exam": [7.70, 8.10],
     "eps_quote": rq("Q2 2026", "We are reaffirming our full-year adjusted earnings per share guidance range of $7.70 to $8.10"),
     "volume": words("Q3 2026", rq("Q2 2026", "third quarter organic sales growth in the range of a low single-digit to a mid-single-digit percentage"))},
    {"source": "PP162", "doc": "Q3 2026 release", "fy": 2026, "eps_exam": [7.90, 8.10],
     "eps_quote": rq("Q3 2026", "a full-year adjusted earnings per share guidance range of $7.90 to $8.10"),
     "volume": words("Q4 2026", rq("Q3 2026", "fourth quarter organic sales growth of a low single-digit percentage"))}]
GUIDES = [{"published": pub(g["source"]), **g} for g in GUIDES]
for q in RP:                          # the reconciliation behind every adjusted figure of the range removes the amortization
    assert re.search(r"Acquisition-related amortization expense( \(b\))? \|", text(RP[q])), q
EXAM = "on the company's adjusted basis, without amortization of acquired intangibles"
QG = []
for q, sid, doc, rng, adj, p, xs in (
        ("Q1 2022", "PP130", "Q4 2021 release", [0.84, 1.02], "1.02-1.20", RP["Q4 2021"], ("Reported EPS of $0.84 to $1.02", "Adjusted EPS $1.02 to $1.20")),
        ("Q2 2022", "PP132", "Q1 2022 release", [1.44, 1.74], "1.60-1.90", RP["Q1 2022"], ("Reported EPS of $1.44 to $1.74", "Adjusted EPS $1.60 to $1.90")),
        ("Q3 2022", "PP133", "Q2 2022 release", [1.60, 1.85], "1.75-2.00", RP["Q2 2022"], ("Reported EPS of $1.60 to $1.85", "Adjusted EPS $1.75 to $2.00")),
        ("Q4 2022", "PP135", "Q3 2022 release", [0.90, 1.05], "1.05-1.20", RP["Q3 2022"], ("Reported EPS of $0.90 to $1.05", "Adjusted EPS of $1.05 to $1.20")),
        ("Q1 2023", "PP137", "Q4 2022 release", [0.95, 1.05], "1.10-1.20", RP["Q4 2022"], ("Reported EPS of $0.95 to $1.05", "Adjusted EPS of $1.10 to $1.20")),
        ("Q1 2023", "PP139", "8-K of 2023-04-03", [0.80, 0.86], "1.52-1.58", P23, ("Reported earnings per diluted share | $0.80 - $0.86",
                                                                                   "Adjusted earnings per diluted share | $1.52 - $1.58")),
        ("Q2 2023", "PP140", "Q1 2023 release", [1.92, 2.02], "2.05-2.15", RP["Q1 2023"], ("Reported EPS of $1.92 to $2.02", "Adjusted EPS of $2.05 to $2.15")),
        ("Q3 2023", "PP141", "Q2 2023 release", [1.85, 1.95], None, RP["Q2 2023"], ("Adjusted EPS | $1.85 – $1.95 per share",)),
        ("Q4 2023", "PP142", "Q3 2023 release", [1.44, 1.50], None, RP["Q3 2023"], ("Adjusted EPS | $1.44 - $1.50 per share",)),
        ("Q1 2024", "PP144", "Q4 2023 release", [1.80, 1.87], None, RP["Q4 2023"], ("Adjusted EPS | $1.80 - $1.87 per share",)),
        ("Q2 2024", "PP146", "Q1 2024 release", [2.42, 2.52], None, RP["Q1 2024"], ("Adjusted EPS | $2.42 - $2.52 per share",)),
        ("Q3 2024", "PP147", "Q2 2024 release", [2.10, 2.20], None, RP["Q2 2024"], ("Adjusted EPS | $2.10 - $2.20 per share",))):
    for x in xs:
        quote(p, x)
    QG.append({"fy": fyq(q)[0], "quarter": q, "published": pub(sid), "source": sid, "doc": doc, "q_eps": rng,
               "basis": f"as reported, ${adj} {EXAM}" if adj else EXAM, "quote": xs[0]})
DIV = []
for q, rate, x in (("Q3 2022", 0.62, "Dividends per common share | $0.62 | $0.59 | $1.80 | $1.67"), ("Q3 2023", 0.65, "Dividends per common share | $0.65 | $0.62 | $1.89 | $1.80"),
                   ("Q3 2024", 0.68, "Dividends per common share | $0.68 | $0.65 | $1.98 | $1.89"), ("Q3 2025", 0.71, "Dividends per common share | $0.71 | $0.68 | $2.07 | $1.98"),
                   ("Q3 2026", 0.74, "Dividends per common share | $0.74 | $0.71 | $2.16 | $2.07")):
    sid = TENQ[q][0]
    DIV.append({"published": pub(sid), "source": sid, "quarterly": rate, "note": f"${rate:.2f} a quarter: '{quote(QP[q], x)}' ({q} 10-Q, the first filing that states the rate)"})
    y0 = f"Q2 {q[3:]}"                       # neither the Q2 release and 10-Q nor the Q3 release prints the new rate in its lines on dividends
    assert f"{rate:.2f}" not in " ".join(l for x in (RP[y0], QP[y0], RP[q]) for l in text(x).split("\n") if "ividend" in l), q

# ── the extended sheet: the base, unchanged, and the 2022-2026 facts appended ────────────────────────────────────────────────────
DOC = ("2022-2026 (gen_ppg_2022.py, appended to the 2008-2021 sheet, every earlier fact unchanged): the twenty earnings releases of Q4 2021 to Q3 2026, the "
       "FY2021-FY2025 10-Ks, six 10-Qs and three other 8-Ks. 2021 and later are GAAP diluted EPS from continuing operations, as the company's adjusted figures leave out "
       "amortization of acquired intangibles, which recurs; 2015-2020 stay at the company's figures without its listed one-offs, amortization left in. The 10-Ks no longer "
       "give five-year selected data, so each supplies its three income statement years and earlier years keep the latest 10-K that reported them. The U.S. and Canada "
       "architectural coatings business leaves the figures with the Q4 2024 release (2025-01-31): 2022-2024 from there, 2021 and earlier as last published. 'guides' holds the "
       "fiscal-year EPS ranges without amortization and organic sales in words, all shown only; no filing of the range guides total sales in numbers. "
       f"Closes as traded are whole cents on all {NCLOSE} days of the range.")
F = copy.deepcopy(BASE)
F["sources"] = {**F["sources"], **SRC}
for k, new in (("history_vintages", VINT), ("prints", PRINTS), ("fx_effects", FX), ("fx_words", WORDS), ("quarter_guides", QG), ("dividends", DIV), ("guides", GUIDES)):
    assert [x["published"] for x in new] == sorted(x["published"] for x in new), k
    F[k] = F[k] + new
F["one_off_tests"] = {**F["one_off_tests"], **TEST}
docs = {k: v for k, v in F.items() if k.startswith("_doc")}
F = {**docs, "_doc_2022_2026": DOC, **{k: v for k, v in F.items() if not k.startswith("_doc")}}
for k, v in BASE0.items():
    if k in LISTS:
        assert F[k][:len(v)] == v, k
    elif k in ("sources", "one_off_tests"):
        assert all(F[k][a] == b for a, b in v.items()), k
    else:
        assert F[k] == v, k
out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(D, "checklist_2022.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
n = sum(len(s) for s in CHECKLIST.values())
if CHECK:
    same = open(OUT, encoding="utf-8").read() == out
    print("fact sheet", "matches" if same else "DIFFERS", f"; {n} strings")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
print(f"wrote {OUT}: +{len(SRC)} sources, +{len(VINT)} vintages, +{len(PRINTS)} prints, {n} strings, {NCLOSE} closes")
for p in PRINTS:
    print(p["quarter"], p["published"], p["sales_pct"], p["gross_margin_bp"], p["pretax_margin_bp"], p["eps_q"], p["eps_q_prior"], p["diluted_shares_m"], p["release_time"][13:],
          p["eps_note"][72:130])
print([(f["quarter"], f["lc_pct"]) for f in FX])
for v in VINT:
    print(v["published"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["groups"], v["fcf_b"], v["cash_b"], v["prev_fy_pretax_margin"], v["tax_rate"],
          v["cash_return_text"], v["dividend_annual"], v["sources"], v["eps_published"], v["shares_published"])
    print("   ", v["normalization"])
print([(d["published"], d["quarterly"]) for d in DIV])
