#!/usr/bin/env python3
"""
Extend retro/facts/PPG.json (PPG Industries, Inc., NYSE: PPG, CIK 79879) with 2010-2013: the facts public from 2010-01-01 to
2013-12-31, from PPG's own filings.

    python3 -I retro/generators/ppg/gen_ppg.py FILINGS_DIR              # the 2008-2009 sheet, the base (byte for byte)
    python3 -I retro/generators/ppg/gen_ppg_2010.py FILINGS_DIR [--check]
    python3 -I retro/tools/verbatim.py FILINGS_DIR/checklist_2010.json

FILINGS_DIR is the edgar.py download directory (session scratchpad, never committed): gen_ppg.py's downloads and
    python3 retro/tools/edgar.py fetch 79879 DIR --from 2010-01-01 --to 2013-12-31 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
The base is retro/facts/PPG.json as gen_ppg.py writes it: every earlier source, vintage, print, currency effect, quarter range, dividend
and the rule-T block are asserted unchanged, and this script only appends. As in gen_ppg.py, every figure is read from its own labelled
row, every rate is computed, every quoted sentence is asserted in its own filing, and DIR/checklist_2010.json is written for
retro/tools/verbatim.py. Each source's date comes from EDGAR's acceptance time (UTC, converted to ET): at or after 16:00 ET, the next
trading day. Only filings accepted by 2013-12-31 are read. --check compares the output with the committed fact sheet (cut back to its
2008-2009 base first).

Later ranges extend this file the same way (a gen_ppg_2014.py appending to it), keeping every source id given here (PP33-PP68).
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
CIK, CUT = "79879", "2013-12-31"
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

# ── the base: the 2008-2009 sheet ────────────────────────────────────────────
LISTS = ("history_vintages", "history_restatements", "prints", "fx_effects", "guides", "quarter_guides", "dividends", "events")
NEW_KEYS = ("_doc_2010_2013", "fx_words")
with open(OUT, encoding="utf-8") as fh:
    BASE = json.load(fh)
if CHECK:
    BASE = {k: v for k, v in BASE.items() if k not in NEW_KEYS}
    BASE["sources"] = {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= 32}
    BASE.update({k: [x for x in BASE[k] if x["published"] < "2010-01-01"] for k in LISTS})
    BASE["one_off_tests"] = {k: v for k, v in BASE["one_off_tests"].items() if k in ("1998", "1999", "2000", "2001", "2002", "2006", "2007", "2008")}
assert list(BASE["sources"]) == [f"PP{i}" for i in range(1, 33)] and not set(NEW_KEYS) & set(BASE), "the base holds PP1-PP32 alone"
assert all(x["published"] < "2010-01-01" for k in LISTS for x in BASE[k])
BASE0 = copy.deepcopy(BASE)


# ── readers (gen_ppg.py's) ───────────────────────────────────────────────────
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
    neg = c.startswith("(") and c.endswith(")")
    return -float(c.strip("()")) if neg else float(c)


def cells(line):
    out = []
    for c in line.split("|")[1:]:
        c = c.strip()
        if re.fullmatch(r"\$?\s*\(?\s*[\d,]+(\.\d+)?\s*\)?\s*%?", c) or c in ("-", "—", "–"):
            out.append(tok(c))
    return out


def rowre(p, pat, nth=0, width=None):
    """The nth row whose first cell matches pat in full and which holds figures (width of them, if given)."""
    rs = [(l, cells(l)) for l in text(p).split("\n") if "|" in l and re.fullmatch(pat, l.split("|")[0].strip()) and cells(l)]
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


# (id, accession, quarter, fiscal year, quarter number, next print)
REL = [("PP33", "0001193125-10-009338", "Q4 2009", 2009, 4), ("PP35", "0001193125-10-083912", "Q1 2010", 2010, 1),
       ("PP38", "0001193125-10-159206", "Q2 2010", 2010, 2), ("PP40", "0001193125-10-233208", "Q3 2010", 2010, 3),
       ("PP42", "0001193125-11-010780", "Q4 2010", 2010, 4), ("PP45", "0001193125-11-104649", "Q1 2011", 2011, 1),
       ("PP47", "0001193125-11-193207", "Q2 2011", 2011, 2), ("PP49", "0001193125-11-275611", "Q3 2011", 2011, 3),
       ("PP51", "0001193125-12-016464", "Q4 2011", 2011, 4), ("PP54", "0001193125-12-169943", "Q1 2012", 2012, 1),
       ("PP56", "0001193125-12-306857", "Q2 2012", 2012, 2), ("PP58", "0000079879-12-000005", "Q3 2012", 2012, 3),
       ("PP60", "0000079879-13-000005", "Q4 2012", 2012, 4), ("PP62", "0000079879-13-000028", "Q1 2013", 2013, 1),
       ("PP64", "0000079879-13-000043", "Q2 2013", 2013, 2), ("PP67", "0000079879-13-000054", "Q3 2013", 2013, 3)]
NEXT = {4: "mid-April", 1: "mid-July", 2: "mid-October", 3: "mid-January"}     # the print after quarter n
TENK = {2009: ("PP34", "0001193125-10-033939"), 2010: ("PP43", "0001193125-11-038642"), 2011: ("PP52", "0001193125-12-064763"),
        2012: ("PP61", "0000079879-13-000016")}
TENQ = {"Q1 2010": ("PP36", "0001193125-10-093068"), "Q2 2010": ("PP39", "0001193125-10-165782"), "Q3 2010": ("PP41", "0001193125-10-242348"),
        "Q1 2011": ("PP46", "0001193125-11-120981"), "Q2 2011": ("PP48", "0001193125-11-204498"), "Q3 2011": ("PP50", "0001193125-11-288218"),
        "Q1 2012": ("PP55", "0001193125-12-194978"), "Q2 2012": ("PP57", "0001193125-12-322176"), "Q3 2012": ("PP59", "0000079879-12-000018"),
        "Q1 2013": ("PP63", "0000079879-13-000033"), "Q2 2013": ("PP65", "0000079879-13-000047"), "Q3 2013": ("PP68", "0000079879-13-000058")}
RECAST = "0000079879-13-000049"
for sid, acc, q, *_ in REL:
    source(sid, "eightk", acc, f"PPG Industries {q} earnings release (8-K Item 2.02, exhibit 99)",
           f"{q} statement of operations, business segment information, Regulation G reconciliation" +
           {"Q3 2010": "; the quarterly dividend of 55 cents", "Q2 2012": "; the currency effect on the quarter's sales",
            "Q1 2011": "; the asbestos settlement no longer presented as nonrecurring"}.get(q, ""))
for y, (sid, acc) in TENK.items():
    source(sid, "tenk", acc, f"PPG Industries FY{y} 10-K", "selected data, statements of income and cash flows, segments, earnings-per-share note, "
           "dividend, business description, risk factors")
DIVQ = {"Q2 2011": (0.57, 0.54), "Q2 2012": (0.59, 0.57), "Q2 2013": (0.61, 0.59)}
for q, (sid, acc) in TENQ.items():
    source(sid, "tenq", acc, f"PPG Industries {q} 10-Q", f"{q} results discussion: what moved the quarter's sales" +
           (f"; dividends per common share ${DIVQ[q][0]:.2f}" if q in DIVQ else ""))
source("PP37", "eightk", "0001193125-10-140360", "PPG Industries 8-K of 2010-06-16 (Item 7.01, exhibit 99)", "Q2 2010 EPS range")
source("PP44", "eightk", "0001193125-11-082163", "PPG Industries 8-K of 2011-03-30 (Item 7.01, exhibit 99)", "Q1 2011 EPS range")
source("PP53", "eightk", "0001193125-12-151362", "PPG Industries 8-K of 2012-04-05 (Items 2.02 and 2.05, exhibit 99)",
       "Q1 2012 EPS range and the restructuring, environmental remediation and acquisition-related charges")
source("PP66", "eightk", RECAST, "PPG Industries 8-K of 2013-07-29 (Item 8.01, exhibits 13.2, 99.1 and 99.2): FY2012 10-K recast",
       "2008-2012 with the commodity chemicals business as discontinued operations: selected data, statements, segments, EPS and the "
       "reconciliation of 2012's adjusted EPS")
SRC = dict(sorted(SRC.items(), key=lambda x: int(x[0][2:])))
assert list(SRC) == [f"PP{i}" for i in range(33, 69)]
assert [s["published"] for s in SRC.values()] == sorted(s["published"] for s in SRC.values()), "numbered in order of publication"
pub = lambda sid: SRC[sid]["published"]

# ── prices: whole cents as traded, the 10-Ks' quarterly highs and lows, and no unlisted factor at the 2013 exchange offer ───────
CHECKS = 0
for y, (sid, acc) in TENK.items():
    p = path("tenk", acc, "EX-13.1__*.rows.txt")
    for lab, a, b in (("March 31", "01-01", "03-31"), ("June 30", "04-01", "06-30"), ("September 30", "07-01", "09-30"),
                      ("December 31", "10-01", "12-31")):
        v = rowre(p, lab, width=4)
        for k, yy in enumerate((y, y - 1)):
            dd = [d for d in DAYS if f"{yy}-{a}" <= d <= f"{yy}-{b}"]
            hi, lo = 2 * max(BARS[d][0] for d in dd), 2 * min(BARS[d][1] for d in dd)
            assert abs(hi - v[2 * k]) < 0.35 and abs(lo - v[2 * k + 1]) < 0.35, (y, lab, yy, hi, lo, v)
            CHECKS += 2
bad = [d for d in DAYS if "2008-01-01" <= d <= CUT and abs(round(2 * BARS[d][2], 2) - 2 * BARS[d][2]) > 2e-3]
assert not bad, ("closes that are not whole cents as traded: an unlisted factor", bad[:5])
p = path("eightk", "0001193125-13-025330", "EX-99.2__*.rows.txt")
quote(p, "PPG has accepted 10,825,227 shares of PPG common stock in exchange for 35,249,104 shares of Eagle Spinco common stock")

# ── annual figures ───────────────────────────────────────────────────────────
KP = {y: path("tenk", acc, "10-K__*.rows.txt") for y, (_, acc) in TENK.items()}
SELP = {y: path("tenk", acc, "EX-13.2__*.rows.txt") for y, (_, acc) in TENK.items()}
KP["R"], SELP["R"] = path("eightk", RECAST, "EX-99.2__*.rows.txt"), path("eightk", RECAST, "EX-13.2__*.rows.txt")
MDA = path("eightk", RECAST, "EX-99.1__*.rows.txt")
last = lambda f: 2012 if f == "R" else f
IS, SEG, SH, SEL, EPS = {}, {}, {}, {}, {}
PRE = r"Income (from continuing operations )?before income taxes"
SEGN = ["Performance Coatings", "Industrial Coatings", "Architectural Coatings - EMEA", "Optical and Specialty Materials",
        "Commodity Chemicals", "Glass"]
for f in (2009, 2010, 2011, 2012, "R"):
    p, y1 = KP[f], last(f)
    s, c, t = rowre(p, "Net sales", width=3), rowre(p, r"Cost of sales, exclusive of depreciation and amortization( \(See Note 2\))?", width=3), \
        rowre(p, PRE, width=3)
    IS[f] = {y1 - k: (s[k], c[k], t[k]) for k in range(3)}
    names = [n for n in SEGN if f != "R" or n != "Commodity Chemicals"]
    SEG[f] = {}
    for k in range(3):
        v = rowre(p, "Net sales to external customers", k)
        assert len(v) == len(names) + 2 and v[-2] is None and sum(x or 0 for x in v[:-2]) == v[-1] == s[k], (f, k, v)
        SEG[f][y1 - k] = dict(zip(names, [x or 0.0 for x in v[:-2]]))
    v = rowre(p, "Adjusted weighted average common shares outstanding", width=3)
    SH[f] = {y1 - k: v[k] for k in range(3)}
    ps = SELP[f]
    s5 = rowre(ps, "Net [Ss]ales", width=5)
    e5 = rowre(ps, "Continuing Operations", 2, 5) if f == "R" else rowre(ps, "Net Income", 1, 5) if f == 2012 else \
        rowre(ps, "Income from continuing operations", 1, 5)
    SEL[f], EPS[f] = {y1 - k: s5[k] for k in range(5)}, {y1 - k: e5[k] for k in range(5)}
    assert all(SEL[f][y] == IS[f][y][0] for y in IS[f]), f
for a, b in ((2009, 2010), (2010, 2011), (2011, 2012)):       # what a later 10-K repeats agrees with the one before
    assert all(EPS[a][y] == EPS[b][y] and SEL[a][y] == SEL[b][y] for y in EPS[a] if y in EPS[b]), (a, b)
    assert all(IS[a][y] == IS[b][y] and SEG[a][y] == SEG[b][y] and SH[a][y] == SH[b][y] for y in IS[a] if y in IS[b]), (a, b)
# the recast takes the commodity chemicals sales out of every year and nothing else out of the segments
for y in (2010, 2011, 2012):
    assert {k: v for k, v in SEG[2012][y].items() if k != "Commodity Chemicals"} == SEG["R"][y], y
    assert SH["R"][y] == SH[2012][y]
assert EPS["R"] == {2012: 4.69, 2011: 5.40, 2010: 3.96, 2009: 1.47, 2008: 2.01}
assert EPS[2012] == {2012: 6.06, 2011: 6.87, 2010: 4.63, 2009: 2.03, 2008: 3.25}

RP = {q: path("eightk", acc, "EX-99.1__*earnings*.rows.txt" if fy == 2013 else "EX-99__*.rows.txt") for _, acc, q, fy, _ in REL}
# ── the company's figures that exclude only one-offs (the ACN rule): 2010 from the Q4 2011 release, 2012 from the Q4 2012 release and
#    the FY2012 10-K, then on the recast basis from the 8-K of 2013-07-29 ──
rq = lambda q, s: quote(RP[q], s)
rq("Q4 2009", "Net Asbestos Settlement Expense | 8 | 0.05")
rq("Q4 2009", "Adjusted Net Income | 485 | 2.94")
rq("Q4 2010", "Net Charge for Asbestos Settlement | 8 | 0.04")
rq("Q4 2010", "Adjusted Net Income | 862 | 5.18")
NOTE_A = rq("Q1 2011", "Beginning in 2011, PPG will no longer present the earnings impact of adjustments to the company’s proposed asbestos "
                       "settlement liability as a nonrecurring charge.")
rq("Q4 2011", "Change in U.S. Tax Law (U.S. Patient Protection and Affordable Care Act) | 85 | 0.51")
rq("Q4 2011", "Adjusted Net Income (Note A) | 854 | 5.14")
rq("Q4 2011", "Full year 2010 adjusted net income was $854 million, or $5.14 per diluted share.")
for s in ("Business separation- and acquisition-related costs | 11 | 0.07 | 23 | 0.15", "Business restructuring | — | — | 163 | 1.06",
          "Environmental remediation | — | — | 99 | 0.64", "Other, net | — | — | 4 | 0.03", "Adjusted net income | 238 | 1.53 | 1,230 | 7.94"):
    rq("Q4 2012", s)
assert round(4.63 + 0.51, 2) == 5.14 and round(6.06 + 0.15 + 1.06 + 0.64 + 0.03, 2) == 7.94
quote(KP[2012], "Adjusted net income | 1,230 | 7.94")
for s in ("Charges related to business restructuring | 163 | 1.06", "Charges related to environmental remediation | 99 | 0.64",
          "Charges related to acquisition-related costs | 3 | 0.02", "Charges related to the acquisition of Dyrup and Colpisa | 4 | 0.03",
          "Adjusted net income from continuing operations (attributable to PPG) | 995 | 6.44"):
    quote(MDA, s)
assert round(4.69 + 1.06 + 0.64 + 0.02 + 0.03, 2) == 6.44
# the one-off tests, per share after tax: no year's listed items exceed half of the figure without them
TEST = {"2009": {"eps": 2.03, "listed": 0.91}, "2010": {"eps": 4.63, "listed": 0.55}, "2011": {"eps": 6.87, "listed": 0.0},
        "2012": {"eps": 6.06, "listed": 1.88}, "2008 recast": {"eps": 2.01, "listed": 1.29}, "2009 recast": {"eps": 1.47, "listed": 0.83},
        "2010 recast": {"eps": 3.96, "listed": 0.44}, "2012 recast": {"eps": 4.69, "listed": 1.75}}
p = path("eightk", "0000079879-13-000028", "EX-99.2__*.rows.txt")          # the recast years' items by quarter, continuing operations
for x in ("Acquisition-related costs 89 0.54", "Auto-Glass and Services depreciation and benefit costs 23 0.14", "Business Restructuring 103 0.63",
          "Gain on Divestiture of Auto Glass and Services Business (3) (0.02)", "Business Restructuring 136 0.83", "Change in US Tax Law 73 0.44"):
    quote(p, x)
assert all(t["listed"] < t["eps"] for t in TEST.values())
quote(RP["Q4 2012"], "There were no nonrecurring charges in last year's fourth quarter or full year 2011.")

# ── vintages ─────────────────────────────────────────────────────────────────
S = lambda d: {str(y): v for y, v in sorted(d.items())}
B2 = BASE["history_vintages"][-1]
assert B2["fy_label"] == "FY08"
cur = {k: {int(y): v for y, v in B2[k].items()} for k in
       ("eps_normalized", "eps_gaap", "eps_sources", "revenue_usd_b", "revenue_sources", "diluted_shares_m", "shares_sources")}
K = lambda y: "PP66" if y == "R" else TENK[y][0]
ADJ_Y = {2009: {}, 2010: {}, 2011: {2010: (5.14, "PP51")}, 2012: {2010: (5.14, "PP51"), 2012: (7.94, "PP61")}, "R": {2012: (6.44, "PP66")}}
QK = lambda y, s: f"'{quote(KP[y], s)}' (FY{y} 10-K)"
SIX = ("PPG Industries, Inc., incorporated in Pennsylvania in 1883, is comprised of six reportable business segments: Performance Coatings, "
       "Industrial Coatings, Architectural Coatings – EMEA (Europe, Middle East and Africa), Optical and Specialty Materials, Commodity "
       "Chemicals and Glass.")
DIVERSE = ("Each of the business segments in which PPG is engaged is highly competitive. {} diversification of product lines and worldwide "
           "markets served tend to minimize the impact on PPG’s total sales and earnings from changes in demand for a particular product line or "
           "in a particular geographic area.")
COSTS = "Our financial results are significantly affected by the cost of raw materials and energy, including natural gas."
SEP10K = ("On January 28, 2013, PPG completed the separation of its commodity chemicals business and the merger of the subsidiary holding the PPG "
          "commodity chemicals business with a subsidiary of the Georgia Gulf Corporation")
WHY = {2009: [QK(2009, SIX), QK(2009, DIVERSE.format("However, the")),
              QK(2009, "The global recession and credit crisis could continue to have negative impact on our results of operations and cash flows.")],
       2010: [QK(2010, SIX), QK(2010, DIVERSE.format("The")), QK(2010, COSTS),
              QK(2010, "The lingering effects of the global recession in certain end-use markets could continue to have a negative impact on our "
                       "results of operations and cash flows.")],
       2011: [QK(2011, SIX), QK(2011, DIVERSE.format("The")), QK(2011, COSTS)],
       2012: [QK(2012, SIX), QK(2012, DIVERSE.format("The")), QK(2012, SEP10K)],
       "R": [QK(2012, DIVERSE.format("The")),
             f"'{quote(MDA, 'Recently PPG took two major steps in its strategic transformation into a more focused coatings and specialty materials company.')}'"
             " (8-K of 2013-07-29)", f"'{quote(MDA, SEP10K)}' (the same 8-K)"]}
for f in KP:                              # the MU and CAT rule: CYCLICAL needs the company's own words; and no 'cloud' anywhere
    assert "cyclic" not in text(KP[f]).lower() and "cloud" not in text(KP[f]).lower(), f
assert "cyclic" not in text(MDA).lower() and "cloud" not in text(MDA).lower()
SCOPE = "out of scope: its scope names no maker of {}; {}"
READS = {2011: SCOPE.format("coatings, optical materials, chemicals and glass", "the FY2011 10-K does not contain the word 'cloud'"),
         2012: SCOPE.format("coatings, optical materials, chemicals and glass", "the FY2012 10-K does not contain the word 'cloud'"),
         "R": SCOPE.format("coatings, optical materials and glass",
                           "neither the FY2012 10-K nor the 8-K of 2013-07-29 contains the word 'cloud'")}
OLD = {2009: "2000-2002 at the company's figures excluding charges and gains it calls non-recurring ($3.79, $2.71, $2.80; GAAP $3.57, $2.29 and "
             "$(0.36), 2002 after the $2.85 a share asbestos settlement charge)",
       2010: "2001 and 2002 at the company's figures excluding charges it calls non-recurring ($2.71, $2.80; GAAP $2.29 and $(0.36), 2002 after the "
             "$2.85 a share asbestos settlement charge)",
       2011: "2002 at the company's $2.80 excluding what it calls non-recurring items (GAAP $(0.36), after the $2.85 a share asbestos settlement "
             "charge)"}
ASB = ("the releases' adjusted figures {}remove the asbestos settlement's change in value, booked in every year from 2002, so they do not exclude "
       "only one-offs and are shown only (the NKE FY2007 and PFE rule)")
A10 = ("2010 at the company's $5.14 without the $0.51 a share tax-law charge (GAAP $4.63; Q4 2011 release, which leaves the asbestos settlement's "
       "change in value in, the ACN rule)")
NT = {2009: OLD[2009] + ", the ACN and SHW rule; from 2003 GAAP: " + ASB.format("(2009 $2.94) "),
      2010: OLD[2010] + ", the ACN and SHW rule; from 2003 GAAP: " + ASB.format("(2009 $2.94, 2010 $5.18) "),
      2011: OLD[2011] + "; " + A10 + "; the other years from 2003 GAAP: to 2009 " + ASB.format("") + "; 2011 lists no nonrecurring item",
      2012: A10 + "; 2012 at the company's $7.94 without the restructuring ($1.06), environmental remediation ($0.64), separation- and "
            "acquisition-related ($0.15) and other ($0.03) charges it lists (GAAP $6.06; Q4 2012 release and FY2012 10-K); the other years GAAP: to "
            "2009 " + ASB.format(""),
      "R": "2008-2012 from continuing operations with the commodity chemicals business discontinued (8-K of 2013-07-29), 2012 at the company's $6.44 "
           "on that basis without the charges it lists (GAAP $4.69); 2008-2011 GAAP on that basis ($2.01, $1.47, $3.96, $5.40), as no filing "
           "prints a full year on it without one-offs; 2003-2007 as last published, with the commodity chemicals business, a seam as published"}
SEAM_ = "; 2003 from the FY2007 10-K without the automotive glass and services business, a seam as published"
SEAM = {2009: SEAM_, 2010: SEAM_, 2011: SEAM_, 2012: SEAM_, "R": "; 2003 without the automotive glass and services business"}
DIVK = {2009: (0.54, "The latest quarterly dividend of 54 cents per share was approved by the board of directors on January 21, 2010"),
        2010: (0.55, "The latest quarterly dividend of 55 cents per share was approved by the board of directors on January 20, 2011"),
        2011: (0.57, "The latest quarterly dividend of 57 cents per share was approved by the board of directors on January 19, 2012"),
        2012: (0.59, "The latest quarterly dividend of 59 cents per share was approved by the board of directors on January 17, 2013")}
coat = lambda g: sum(g[n] for n in SEGN[:3])
chem = lambda g: sum(g.get(n, 0.0) for n in SEGN[3:5])
pct = lambda a, b: round((a / b - 1) * 100, 1)
VINT = []
for f in (2009, 2010, 2011, 2012, "R"):
    y, p, sid = last(f), KP[f], K(f)
    lo = y - 9
    ov = lambda key, new: {k: v for k, v in sorted({**cur[key], **new}.items()) if k >= lo}
    cur = {"eps_normalized": ov("eps_normalized", {**EPS[f], **{k: v[0] for k, v in ADJ_Y[f].items()}}), "eps_gaap": ov("eps_gaap", EPS[f]),
           "eps_sources": ov("eps_sources", {**{k: sid for k in EPS[f]}, **{k: v[1] for k, v in ADJ_Y[f].items()}}),
           "revenue_usd_b": ov("revenue_usd_b", {k: round(v / 1000, 3) for k, v in SEL[f].items()}),
           "revenue_sources": ov("revenue_sources", {k: sid for k in SEL[f]}),
           "diluted_shares_m": ov("diluted_shares_m", SH[f]), "shares_sources": ov("shares_sources", {k: sid for k in SH[f]})}
    assert len(cur["eps_normalized"]) == 10
    s, c, t = IS[f][y]
    s0 = IS[f][y - 1][0]
    doc = "8-K of 2013-07-29, recast" if f == "R" else f"FY{y} 10-K"
    tax = rowre(p, r"Income tax expense \(See Note 1[34]\)", width=3)[0]
    ocf = rowre(p, {2009: "Cash from operating activities – continuing operations", "R": "Cash from operating activities - Continuing Operations"}
                .get(f, "Cash from operating activities"), width=3)[0]
    capex = -rowre(p, "Additions to property and investments", width=3)[0]
    cash = rowre(p, "Cash and cash equivalents", width=2)[0]
    bb = -rowre(p, "Purchase of treasury stock", width=3)[0]
    g, g0, fl = SEG[f][y], SEG[f][y - 1], f"FY{y % 100:02d}"
    if f == "R":
        div = DIVN
    else:
        rate, s_div = DIVK[f]
        div = (round(rate * 4, 2), f"${rate:.2f} a quarter: '{quote(path('tenk', TENK[f][1], 'EX-13.1__*.rows.txt'), s_div)}' (FY{y} 10-K)")
        DIVN = div
    v = {"published": pub(sid), "sources": [], "company": "PPG Industries, Inc.", "exchange": "NYSE", "fy_label": fl,
         "business_line": "coatings, optical and specialty materials" + ("" if f == "R" else ", commodity chemicals") + " and glass",
         "eps_gaap": S(cur["eps_gaap"]), "eps_normalized": S(cur["eps_normalized"]), "eps_sources": S(cur["eps_sources"]),
         "revenue_usd_b": S(cur["revenue_usd_b"]), "revenue_sources": S(cur["revenue_sources"]), "revenue_label": "net sales",
         "diluted_shares_m": S(cur["diluted_shares_m"]), "shares_sources": S(cur["shares_sources"]), "shares_note": B2["shares_note"],
         "pe_window_start": None, "normalization": "diluted EPS before accounting changes, each year from the latest filing that reports it; " +
         NT[f] + SEAM[f], "margin_signal_name": "Pre-tax margin change", "prev_fy_pretax_margin": round(t / s * 100, 2),
         "prev_fy_pretax_margin_note": f"{fl} income before income taxes ${t:,.0f}M / net sales ${s:,.0f}M ({doc})",
         "prev_fy_gross_margin": round((s - c) / s * 100, 2), "prev_fy_sales_growth": pct(s, s0),
         "prev_fy_coat_pct": pct(coat(g), coat(g0)), "prev_fy_chem_pct": pct(chem(g), chem(g0)),
         "tax_rate": round(tax / t, 4), "tax_note": f"{fl} income tax expense ${tax:,.0f}M / pre-tax ${t:,.0f}M ({doc})",
         "fcf_label": fl, "fcf_b": round((ocf - capex) / 1000, 3),
         "fcf_note": f"cash from operating activities{' of continuing operations' if f in (2009, 'R') else ''} ${ocf:,.0f}M less additions to "
                     f"property and investments ${capex:,.0f}M", "cash_b": round(cash / 1000, 3),
         "cash_note": f"cash and cash equivalents ${cash:,.0f}M at {fl} year end", "dividend_annual": div[0], "dividend_note": div[1],
         "cash_return_text": f"purchase of treasury stock ${bb:,.0f}M in {fl} ({doc}, statement of cash flows)",
         "groups": sorted([[n, round(x / 1000, 3), pct(x, g0[n])] for n, x in g.items()], key=lambda x: -x[1]),
         "groups_basis": f"{fl} net sales by reportable segment ({doc}, segment note)", "why": "; ".join(WHY[f])}
    if f in READS:
        v["theme_reads"] = {"CLOUD": {"in_scope": False, "acknowledged": False, "reading": READS[f]}}
    if f == "R":
        v["chem_label"] = "optical and specialty materials"
        v["recast"] = True
    ids = {i for k in ("eps_sources", "revenue_sources", "shares_sources") for i in cur[k].values()} | ({"PP61"} if f == "R" else set())
    v["sources"] = sorted(ids, key=lambda x: int(x[2:]))
    VINT.append(v)

# ── prints ───────────────────────────────────────────────────────────────────
MON = {1: "Jan", 4: "Apr", 7: "Jul", 10: "Oct"}
# the company's adjusted quarter EPS: (this quarter's, the year-ago quarter's, the rows); None where the release lists no such figure
ADJQ = {"Q4 2009": (0.86, 0.41, ["Adjusted Net Income | 144 | 0.86", "Adjusted Net Income | 68 | 0.41"]),
        "Q1 2010": (0.70, 0.19, ["Adjusted Net Income | 117 | 0.70", "Adjusted Net Income | 32 | 0.19"]),
        "Q2 2010": (1.64, 0.91, ["Adjusted Net Income | 274 | 1.64", "Adjusted Net Income | 148 | 0.91"]),
        "Q3 2010": (1.59, 0.97, ["Adjusted Net Income | 264 | 1.59", "Adjusted Net Income | 161 | 0.97"]),
        "Q4 2010": (1.25, 0.86, ["Adjusted Net Income | 207 | 1.25", "Adjusted Net Income | 144 | 0.86"]),
        "Q1 2011": (None, 0.69, ["Adjusted Net Income (Note A) | 115 | 0.69"]),
        "Q1 2012": (1.81, None, ["Adjusted net income | 279 | 1.81"]),
        "Q2 2012": (2.36, None, ["Adjusted net income | 365 | 2.36"]),
        "Q3 2012": (2.24, None, ["Adjusted net income | 348 | 2.24"]),
        "Q4 2012": (1.53, None, ["Adjusted net income | 238 | 1.53 | 1,230 | 7.94"]),
        "Q1 2013": (1.58, 1.41, ["Adjusted, excluding nonrecurring items | 235 | 1.58 | 2,191 | 14.83 | 2,426 | 16.41",
                                 "Adjusted, excluding nonrecurring items | 216 | 1.41 | 63 | 0.40 | 279 | 1.81"]),
        "Q2 2013": (2.45, None, ["Adjusted, excluding nonrecurring items | 356 | 2.45"]),
        "Q3 2013": (2.44, None, ["Adjusted, excluding nonrecurring items | 353 | 2.44"])}
NOTE = {"Q1 2010": f"income tax expense carries an $85M charge ('{quote(RP['Q1 2010'], 'Change in U.S. Tax Law (U.S. Patient Protection and Affordable Care Act) | 85 | 0.51')}'), below the pre-tax line",
        "Q1 2012": "the pre-tax margin carries the $208M restructuring and $159M environmental remediation charges",
        "Q1 2013": "from this release the commodity chemicals business, separated on 2013-01-28 by an exchange offer, is in discontinued operations: "
                   "both quarters' sales, margins and EPS are without it, and its $2,191M ($14.83 a share, the separation's gain included) is not read",
        "Q2 2013": "continuing operations, without the commodity chemicals business in both quarters; the North American architectural coatings "
                   "business bought on 2013-04-01 is in",
        "Q3 2013": "continuing operations, without the commodity chemicals business in both quarters; the pre-tax margin carries the $98M "
                   "restructuring charge and a legacy environmental reserve increase"}
quote(KP[2012], "$159 million")
rq("Q1 2012", "Business restructuring | 208 | —")
rq("Q3 2013", "Business restructuring | 98 | — | 98 | 208")
rq("Q3 2013", "Legacy environmental reserve increase | 56 | 0.39")
rq("Q1 2013", "Income from discontinued operations, net of tax | 14.83 | 0.40")
PRINTS = []
usd = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"
for sid, acc, q, fy, n in REL:
    p, cont = RP[q], fy == 2013
    s = rowre(p, "Net sales")
    c = rowre(p, r"Cost of sales, exclusive of depreciation and amortization( \(Note A\))?")
    t = rowre(p, r"INCOME (\(LOSS\) )?(FROM CONTINUING OPERATIONS )?BEFORE INCOME TAXES")
    e = rowre(p, r"Income (\(loss\) )?from continuing operations, net of tax", 2) if cont else \
        rowre(p, r"Earnings (\(loss\) )?per common share \(attributable to PPG\) ?[–—-] ?assuming dilution")
    sh = rowre(p, r"Average shares outstanding ?[–—-] ?assuming dilution")
    seg = {}
    for l in text(p).split("\n"):
        name = re.sub(r" ?[–—-] ?EMEA", " - EMEA", l.split("|")[0].strip().replace(" (Note A)", "")) if "|" in l else ""
        if name in (*SEGN, "TOTAL") and name not in seg and cells(l):      # the first block is net sales, the second segment income
            seg[name] = [x or 0.0 for x in cells(l)]
            quote(p, l)
    names = [x for x in SEGN if x in seg]
    assert len(names) == (5 if cont else 6) and ("Commodity Chemicals" in names) == (not cont), (q, names)
    ncol = 4 if n > 1 else 2
    assert all(len(x) == ncol for x in (s, c, t, e, sh, *seg.values())), (q, s, c, t, e, sh, seg)
    for j in range(ncol):
        assert sum(seg[x][j] for x in names) == seg["TOTAL"][j] == s[j], (q, j)
    CO, CH = SEGN[:3], [x for x in SEGN[3:5] if x in seg]
    tot = lambda ns, j: sum(seg[x][j] for x in ns)
    parts = lambda ns, j: " + ".join(f"${seg[x][j]:,.0f}M" for x in ns)
    gm, gm0 = (s[0] - c[0]) / s[0] * 100, (s[1] - c[1]) / s[1] * 100
    pm, pm0 = t[0] / s[0] * 100, t[1] / s[1] * 100
    a1, a0, qs = ADJQ.get(q, (None, None, []))
    for x in qs:
        quote(p, x)
    en = f"GAAP diluted EPS{' from continuing operations' if cont else ''} {usd(e[0])} against {usd(e[1])}"
    if a1 is not None:
        en += f"; the company's adjusted {usd(a1)}" + (f" against {usd(a0)}" if a0 is not None else "") + " (shown only)"
    elif a0 is not None:
        en += f"; the company's adjusted {usd(a0)} for the year-ago quarter (shown only)"
    r = {"quarter": q, "fy": fy, "q": n, "published": pub(sid), "source": sid,
         "release": f"{MON[int(pub(sid)[5:7])]} {int(pub(sid)[8:])}", "release_time": f"8-K accepted {SRC[sid]['filed']}",
         "raw": {"rev_m": s[0], "rev_prior_m": s[1], "cos_m": c[0], "cos_prior_m": c[1], "pretax_m": t[0], "pretax_prior_m": t[1],
                 "diluted_shares_m": sh[0], "coat_m": tot(CO, 0), "coat_prior_m": tot(CO, 1), "chem_m": tot(CH, 0), "chem_prior_m": tot(CH, 1),
                 "glass_m": seg["Glass"][0], "glass_prior_m": seg["Glass"][1]},
         "sales_b": round(s[0] / 1000, 3), "sales_pct": pct(s[0], s[1]), "coat_pct": pct(tot(CO, 0), tot(CO, 1)),
         "chem_pct": pct(tot(CH, 0), tot(CH, 1)),
         "seg_note": f"coatings segments {parts(CO, 0)} against {parts(CO, 1)}, optical and specialty materials"
                     f"{'' if cont else ' with commodity chemicals'} {parts(CH, 0)} against {parts(CH, 1)}, glass {parts(['Glass'], 0)} against "
                     f"{parts(['Glass'], 1)} (the release's segment table)",
         "gross_margin": round(gm, 2), "gross_margin_bp": round((gm - gm0) * 100, 1), "pretax_margin": round(pm, 2),
         "pretax_margin_bp": round((pm - pm0) * 100, 1), "eps_q": e[0], "eps_q_prior": e[1], "diluted_shares_m": sh[0],
         "next_print": f"Q{n % 4 + 1} {fy + (n == 4)} print ({NEXT[n]})", "eps_note": en}
    if q in NOTE:
        r["note"] = NOTE[q]
    if cont:
        r["optical_only"] = True
    if n == 4:
        ey, tax = e[2:], rowre(p, r"Income tax expense( \(Note [A-Z]\))?")[2]
        fl, fp = f"FY{fy % 100:02d}", f"FY{(fy - 1) % 100:02d}"
        eps_y, nn = {2009: (2.03, "$2.03 GAAP diluted EPS from the Q4 2009 release (the company's adjusted $2.94 also removes the asbestos settlement's "
                                  "change in value: shown only)"),
                     2010: (4.63, "$4.63 GAAP diluted EPS from the Q4 2010 release (the company's adjusted $5.18 also removes the asbestos settlement's "
                                  "change in value: shown only)"),
                     2011: (6.87, "$6.87 GAAP diluted EPS from the Q4 2011 release, which lists no nonrecurring item in the year"),
                     2012: (7.94, "$7.94 diluted EPS without the restructuring ($1.06), environmental remediation ($0.64), separation- and "
                                  "acquisition-related ($0.15) and other ($0.03) charges from the Q4 2012 release (GAAP $6.06; the ACN rule: the "
                                  "asbestos settlement's change in value stays in)")}[fy]
        prior = {2009: 3.25, 2010: 2.03, 2011: 5.14, 2012: 6.87}[fy]
        pn = f"{fp} ${prior:.2f} as that release prints it" if fy != 2011 else \
            (f"FY10 $5.14, the company's figure without the $0.51 a share tax-law charge (GAAP $4.63), which leaves the asbestos settlement's change in "
             f"value in, as the company does from the Q1 2011 release: '{NOTE_A}'")
        r["fy_actual"] = {
            "fy": fy, "fy_label": fl, "eps_normalized": eps_y, "revenue_usd_b": round(s[2] / 1000, 3), "revenue_label": "net sales",
            "diluted_shares_m": sh[2], "normalization_note": f"{fl} {nn}", "pretax_margin": round(t[2] / s[2] * 100, 2),
            "pretax_margin_note": f"{fl} income before income taxes ${t[2]:,.0f}M / net sales ${s[2]:,.0f}M ({q} release)",
            "gross_margin": round((s[2] - c[2]) / s[2] * 100, 2), "sales_growth": pct(s[2], s[3]), "coat_pct": pct(tot(CO, 2), tot(CO, 3)),
            "chem_pct": pct(tot(CH, 2), tot(CH, 3)), "tax_rate": round(tax / t[2], 4),
            "tax_note": f"{fl} income tax expense ${tax:,.0f}M / pre-tax ${t[2]:,.0f}M",
            "restates_eps": {str(fy - 1): prior}, "restates_eps_note": pn,
            "restates_revenue": {str(fy - 1): round(s[3] / 1000, 3)}, "restates_revenue_note": f"{fp} net sales ${s[3]:,.0f}M as that release prints them"}
        # the 10-K that follows prints the same year
        assert ey == [EPS[fy][fy], EPS[fy][fy - 1]] and s[2] == SEL[fy][fy] and sh[2] == SH[fy][fy] and t[2] == IS[fy][fy][2], (q, ey)
    PRINTS.append(r)
by = {p["quarter"]: p for p in [*BASE["prints"], *PRINTS]}
for q, p in by.items():                    # each year-ago column is the quarter as first published, but for the 2013 recast
    y0 = f"{q[:3]}{int(q[3:]) - 1}"
    if y0 in by and int(q[3:]) in (2010, 2011, 2012):
        assert p["raw"]["rev_prior_m"] == by[y0]["raw"]["rev_m"] and p["raw"]["pretax_prior_m"] == by[y0]["raw"]["pretax_m"], q
assert [by[f"Q{k} 2013"]["raw"]["rev_prior_m"] for k in (1, 2, 3)] == [3333.0, 3528.0, 3408.0]

# ── the currency effect on each quarter's sales, from the first filing that states it in a number ───────────────────────────────
QP = {q: path("tenq", acc, "10-Q__*.rows.txt") for q, (_, acc) in TENQ.items()}
EFFECT = [("Q1 2010", "PP36", QP["Q1 2010"], 12, 5.0, ["Sales increased 12% in the first quarter of 2010 to $3,126 million compared to $2,783 million "
                                                    "for the first quarter of 2009."],
           "Higher volumes accounted for an increase of 12% and the positive effect of foreign currency translation accounted for an increase of 5%.", ""),
          ("Q1 2011", "PP46", QP["Q1 2011"], 13, 1.0, ["Sales increased 13% in the first quarter of 2011 to $3,533 million"],
           "Higher volumes increased sales 6% and increased selling prices also increased sales 6%. The remainder of the increase was due to the impact "
           "of foreign currency translation.", " (13% less 6% and 6%: 1 point)"),
          ("Q2 2011", "PP48", QP["Q2 2011"], 15, 7.0, ["Sales increased 15 percent in the second quarter of 2011 to $3,986 million"],
           "Higher volumes increased sales 2 percent and higher selling prices increased sales 6 percent. The remainder of the increase was due to the "
           "impact of foreign currency translation.", " (15% less 2% and 6%: 7 points)"),
          ("Q3 2011", "PP50", QP["Q3 2011"], None, 4.0, ["Net sales of $3,849 million were nearly $400 million higher in comparison with the third quarter "
                                                      "of 2010 net sales of $3,460 million."],
           "Currency translation increased sales for the quarter by about $150 million, or about 4 percent", ""),
          ("Q1 2012", "PP55", QP["Q1 2012"], 6, -1.0, ["Sales increased 6 percent in the first quarter of 2012 to $3,752 million"],
           "The impact of higher sales volume of about 1 percent was offset by negative foreign currency translation.", " (an offset of about 1 point)"),
          ("Q2 2012", "PP56", RP["Q2 2012"], None, -5.0, [], "the negative currency impacts reduced overall sales by 5 percent", ""),
          ("Q3 2012", "PP59", QP["Q3 2012"], 0, -4.0, ["Sales in the third quarter of 2012 of $3,845 million were level with the sales of $3,849 million"],
           "Negative currency translation decreased sales 4 percent.", ""),
          ("Q3 2013", "PP68", QP["Q3 2013"], 17, 1.0, ["Net sales in the third quarter of 2013 were $3,980 million, up 17 percent versus the prior year"],
           "pricing and favorable foreign currency translation, both of which increased net sales by 1 percent", "")]
quote(QP["Q2 2012"], "Negative currency translation decreased sales 5 percent.")
FX = []
for q, sid, p, tot_, cur_, qs, sq, how in EFFECT:
    for x in qs:
        quote(p, x)
    assert tot_ is None or abs(by[q]["sales_pct"] - tot_) < 0.56, (q, by[q]["sales_pct"], tot_)
    FX.append({"quarter": q, "published": pub(sid), "source": sid, "total_pct": by[q]["sales_pct"] if tot_ is None else float(tot_), "fx_pct": cur_,
               "lc_pct": round(by[q]["sales_pct"] - cur_ + 0.0, 1), "note": f"'{quote(p, sq)}'{how}"})
# the 10-Qs that describe the quarter's sales without a figure for currency: reported growth stands, and the words are shown
WORDS = [{"quarter": q, "published": pub(TENQ[q][0]), "source": TENQ[q][0], "words": w} for q, w in (
    ("Q2 2010", f"'{quote(QP['Q2 2010'], 'Slight increases in selling prices were somewhat reduced by the negative effect of foreign currency translation.')}'"),
    ("Q3 2010", f"'{quote(QP['Q3 2010'], 'Increases in selling prices were mostly offset by the negative effect of foreign currency translation.')}'"),
    ("Q1 2013", f"'{quote(QP['Q1 2013'], 'Higher selling prices increased sales about 1 percent and the impact of acquisitions increased sales about 2 percent. Overall sales volumes were down 3 percent.')}', no currency effect named"),
    ("Q2 2013", f"'{quote(QP['Q2 2013'], 'Foreign currency translation was slightly favorable in the quarter.')}'"))]

# ── quarter EPS ranges (text only) and dividends ─────────────────────────────
G = {q: path("eightk", acc, "EX-99__*.rows.txt") for q, acc in
     (("Q2 2010", "0001193125-10-140360"), ("Q1 2011", "0001193125-11-082163"), ("Q1 2012", "0001193125-12-151362"))}
QG = [{"fy": 2010, "quarter": "Q2 2010", "published": pub("PP37"), "source": "PP37", "doc": "8-K of 2010-06-16", "q_eps": [1.40, 1.50],
       "basis": "excluding unusual items", "quote": quote(G["Q2 2010"], "it expects its second quarter earnings, excluding unusual items, to be in the "
                                                                        "range of $1.40 to $1.50 per share")},
      {"fy": 2011, "quarter": "Q1 2011", "published": pub("PP44"), "source": "PP44", "doc": "8-K of 2011-03-30", "q_eps": [1.30, 1.35],
       "basis": "per diluted share", "quote": quote(G["Q1 2011"], "it anticipates first quarter 2011 earnings will be in the range of $1.30 to $1.35 per "
                                                                  "diluted share")},
      {"fy": 2012, "quarter": "Q1 2012", "published": pub("PP53"), "source": "PP53", "doc": "8-K of 2012-04-05", "q_eps": [0.02, 0.07],
       "basis": "as reported, $1.75-1.80 on the company's adjusted basis",
       "quote": quote(G["Q1 2012"], "the company expects first quarter 2012 earnings per diluted share in the range of 2 to 7 cents")}]
quote(G["Q1 2012"], "Adjusted earnings per diluted share | 1.75 | 1.80")
DIV = [{"published": pub("PP40"), "source": "PP40", "quarterly": 0.55,
        "note": f"$0.55 a quarter: '{rq('Q3 2010', 'PPG raised its quarterly dividend to 55 cents per share on July 15')}' (Q3 2010 release, the first filing "
                "that states the rate)"}]
for q, (new, old) in DIVQ.items():
    v = rowre(QP[q], "Dividends per common share")
    assert v[:2] == [new, old], (q, v)
    DIV.append({"published": pub(TENQ[q][0]), "source": TENQ[q][0], "quarterly": new,
                "note": f"${new:.2f} a quarter: 'Dividends per common share | {new:.2f} | {old:.2f}' ({q} 10-Q, the first filing that states the rate)"})

# ── the extended sheet: the base, unchanged, and the 2010-2013 facts appended ────────────────────────────────────────────────────
DOC = ("2010-2013 (gen_ppg_2010.py, appended to the 2008-2009 sheet, every earlier fact unchanged): the sixteen earnings releases of Q4 2009 to Q3 "
       "2013, the FY2009-FY2012 10-Ks, the 8-K of 2013-07-29 recasting FY2008-FY2012 for the commodity chemicals business (a vintage of its own), "
       "the twelve 10-Qs and three 8-Ks with quarter EPS ranges. From the Q1 2011 release the company's adjusted EPS leaves the asbestos "
       "settlement's change in value in, so where a filing prints a full year on that definition the history takes it (2010 $5.14 from "
       "2012-01-19, 2012 $7.94, then $6.44 from continuing operations). 'fx_words' holds what a 10-Q says of currency without a figure. Closes "
       f"times two are whole cents on every day of 2008-2013 and agree with {CHECKS} quarterly highs and lows of the FY2009-FY2012 10-Ks, so "
       "Yahoo's series carries no unlisted factor for the exchange offer completed on 2013-01-28.")
F = copy.deepcopy(BASE)
F["sources"] = {**F["sources"], **SRC}
for k, new in (("history_vintages", VINT), ("prints", PRINTS), ("fx_effects", FX), ("quarter_guides", QG), ("dividends", DIV)):
    F[k] = F[k] + new
F["one_off_tests"] = {**F["one_off_tests"], **TEST}
F["fx_words"] = WORDS
F = {"_doc": F["_doc"], "_doc_2010_2013": DOC, **{k: v for k, v in F.items() if k != "_doc"}}
for k, v in BASE0.items():
    if k in LISTS:
        assert F[k][:len(v)] == v, k
    elif isinstance(v, dict) and k in ("sources", "one_off_tests"):
        assert all(F[k][a] == b for a, b in v.items()), k
    else:
        assert F[k] == v, k
out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(D, "checklist_2010.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
n = sum(len(s) for s in CHECKLIST.values())
if CHECK:
    same = open(OUT, encoding="utf-8").read() == out
    print("fact sheet", "matches" if same else "DIFFERS", f"; {n} strings, {CHECKS} price checks")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
print(f"wrote {OUT}: +{len(SRC)} sources, +{len(VINT)} vintages, +{len(PRINTS)} prints, {n} strings, {CHECKS} price checks")
for p in PRINTS:
    print(p["quarter"], p["published"], p["sales_pct"], p["coat_pct"], p["chem_pct"], p["gross_margin_bp"], p["pretax_margin_bp"], p["eps_q"],
          p["next_print"], p["release_time"][13:])
print([(f["quarter"], f["published"], f["lc_pct"]) for f in FX])
for v in VINT:
    print(v["published"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["groups"], v["fcf_b"], v["cash_b"], v["prev_fy_pretax_margin"],
          v["prev_fy_chem_pct"], v["cash_return_text"], v["dividend_annual"], v["sources"])
