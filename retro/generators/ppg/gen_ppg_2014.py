#!/usr/bin/env python3
"""
Extend retro/facts/PPG.json (PPG Industries, Inc., NYSE: PPG, CIK 79879) with 2014-2017: the facts public from 2014-01-01 to
2017-12-31, from PPG's own filings.

    python3 retro/tools/edgar.py index 79879 DIR
    python3 retro/tools/edgar.py fetch 79879 DIR --from 2014-01-01 --to 2017-12-31 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
    python3 -I retro/generators/ppg/gen_ppg_2014.py DIR [--check]
    python3 -I retro/tools/verbatim.py DIR/checklist_2014.json

DIR is the edgar.py download directory (session scratchpad, never committed). The base is retro/facts/PPG.json as gen_ppg_2010.py
writes it: every earlier source, vintage, print, currency effect, wording, quarter range, dividend and the rule-T block are asserted
unchanged, and this script only appends (and fills the empty 'splits' list). As in gen_ppg_2010.py, every figure is read from its own
labelled row, every rate is computed, every quoted sentence is asserted in its own filing, and DIR/checklist_2014.json is written for
retro/tools/verbatim.py. Each source's date comes from EDGAR's acceptance time (UTC, converted to ET): at or after 16:00 ET, the next
trading day. Only filings accepted by 2017-12-31 are read. --check compares the output with the committed fact sheet (cut back to its
2008-2013 base first).

Later ranges extend this file the same way (a gen_ppg_2018.py appending to it), keeping every source id given here (PP69-PP97).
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
CIK, CUT = "79879", "2017-12-31"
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

# ── the base: the 2008-2013 sheet ────────────────────────────────────────────
LISTS = ("history_vintages", "history_restatements", "prints", "fx_effects", "fx_words", "guides", "quarter_guides", "dividends", "events",
         "splits")
NEW_KEYS = ("_doc_2014_2017",)
TESTS0 = ("1998", "1999", "2000", "2001", "2002", "2006", "2007", "2008", "2009", "2010", "2011", "2012", "2008 recast", "2009 recast",
          "2010 recast", "2012 recast")
with open(OUT, encoding="utf-8") as fh:
    BASE = json.load(fh)
if CHECK:
    BASE = {k: v for k, v in BASE.items() if k not in NEW_KEYS}
    BASE["sources"] = {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= 68}
    BASE.update({k: [x for x in BASE[k] if x["published"] < "2014-01-01"] for k in LISTS})
    BASE["one_off_tests"] = {k: v for k, v in BASE["one_off_tests"].items() if k in TESTS0}
assert list(BASE["sources"]) == [f"PP{i}" for i in range(1, 69)] and not set(NEW_KEYS) & set(BASE), "the base holds PP1-PP68 alone"
assert all(x["published"] < "2014-01-01" for k in LISTS for x in BASE[k]) and BASE["splits"] == []
assert set(BASE["one_off_tests"]) == set(TESTS0)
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
    neg = c.startswith("(")                    # "(1.4 | )%": the closing parenthesis can fall in the next cell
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


fyq = lambda q: (int(q[3:]), int(q[1]))                      # "Q4 2014" -> (2014, 4)
# (id, accession, quarter, fiscal year, quarter number)
REL = [("PP69", "0000079879-14-000003", "Q4 2013", 2013, 4), ("PP71", "0000079879-14-000027", "Q1 2014", 2014, 1),
       ("PP73", "0000079879-14-000046", "Q2 2014", 2014, 2), ("PP75", "0000079879-14-000060", "Q3 2014", 2014, 3),
       ("PP77", "0000079879-15-000002", "Q4 2014", 2014, 4), ("PP79", "0000079879-15-000018", "Q1 2015", 2015, 1),
       ("PP81", "0000079879-15-000037", "Q2 2015", 2015, 2), ("PP82", "0000079879-15-000046", "Q3 2015", 2015, 3),
       ("PP83", "0000079879-16-000061", "Q4 2015", 2015, 4), ("PP85", "0000079879-16-000068", "Q1 2016", 2016, 1),
       ("PP87", "0000079879-16-000090", "Q2 2016", 2016, 2), ("PP90", "0000079879-16-000114", "Q3 2016", 2016, 3),
       ("PP91", "0000079879-17-000003", "Q4 2016", 2016, 4), ("PP93", "0000079879-17-000031", "Q1 2017", 2017, 1),
       ("PP94", "0000079879-17-000070", "Q2 2017", 2017, 2), ("PP96", "0000079879-17-000086", "Q3 2017", 2017, 3)]
NEXT = {4: "mid-April", 1: "mid-July", 2: "mid-October", 3: "mid-January"}     # the print after quarter n
TENK = {2013: ("PP70", "0000079879-14-000010"), 2014: ("PP78", "0000079879-15-000009"), 2015: ("PP84", "0000079879-16-000065"),
        2016: ("PP92", "0000079879-17-000009")}
TENQ = {"Q1 2014": ("PP72", "0000079879-14-000032", "what moved the quarter's sales"),
        "Q2 2014": ("PP74", "0000079879-14-000054", "what moved the quarter's sales; dividends per common share $0.67"),
        "Q3 2014": ("PP76", "0000079879-14-000064", "what moved the quarter's sales"),
        "Q1 2016": ("PP86", "0000079879-16-000071", "the quarterly dividend of $0.40"),
        "Q3 2017": ("PP97", "0000079879-17-000088", "dividends per common share $0.45")}
OTHERQ = {"Q1 2015": "0000079879-15-000026", "Q2 2015": "0000079879-15-000043", "Q3 2015": "0000079879-15-000051",
          "Q2 2016": "0000079879-16-000095", "Q3 2016": "0000079879-16-000118", "Q1 2017": "0000079879-17-000035",
          "Q2 2017": "0000079879-17-000078"}             # read for agreement with the releases; they add no fact of their own
for sid, acc, q, *_ in REL:
    source(sid, "eightk", acc, f"PPG Industries {q} earnings release (8-K Item 2.02, exhibit 99)",
           f"{q} statement of operations, business segment information, Regulation G reconciliation" +
           {"Q1 2014": "; 2013's net sales by segment without the optical businesses sold (exhibit 99.2)"}.get(q, "") +
           ("; the currency effect on the quarter's sales" if fyq(q) >= (2014, 4) else ""))
for y, (sid, acc) in TENK.items():
    source(sid, "tenk", acc, f"PPG Industries FY{y} 10-K", "selected data, statements of income and cash flows, segments, earnings-per-share note, "
           "reconciliation of adjusted EPS, dividend, business description, risk factors")
for q, (sid, acc, sup) in TENQ.items():
    source(sid, "tenq", acc, f"PPG Industries {q} 10-Q", f"{q}: {sup}")
SPL8, FLAT8, PRE16, PRE17 = "0000079879-15-000020", "0000079879-16-000109", "0000079879-16-000112", "0000079879-17-000083"
source("PP80", "eightk", SPL8, "PPG Industries 8-K of 2015-04-16 (Item 8.01, exhibit 99)", "the two-for-one stock split and the quarterly dividend of 72 cents")
source("PP88", "eightk", FLAT8, "PPG Industries 8-K of 2016-09-16 (Item 2.02, exhibits 99.1 and 99.2)",
       "2015's net sales by segment and pre-tax income with the flat glass business as discontinued operations")
source("PP89", "eightk", PRE16, "PPG Industries 8-K of 2016-10-07 (Item 2.02, exhibit 99)", "Q3 2016 EPS range")
source("PP95", "eightk", PRE17, "PPG Industries 8-K of 2017-09-25 (Item 7.01, exhibit 99)", "Q3 2017 EPS range")
SRC = dict(sorted(SRC.items(), key=lambda x: int(x[0][2:])))
assert list(SRC) == [f"PP{i}" for i in range(69, 98)]
assert [s["published"] for s in SRC.values()] == sorted(s["published"] for s in SRC.values()), "numbered in order of publication"
ALLSRC = {**BASE["sources"], **SRC}
pub = lambda sid: ALLSRC[sid]["published"]

# ── the split, and prices: whole cents as traded, the 10-Ks' quarterly highs and lows ──────────────────────────────────────────
p = path("eightk", SPL8, "EX-99__*.rows.txt")
SPLITS = [{"published": pub("PP80"), "source": "PP80", "effective": SPLIT, "ratio": 2,
           "note": "two-for-one, '" + quote(p, "PPG directors also approved a 2-for-1 split of the company’s common stock for all shareholders of record as "
                                               "of the close of business May 11.") + "' '" +
                   quote(p, "PPG common stock will begin trading on a split-adjusted basis on Monday, June 15.") + "' (8-K of 2015-04-16)"}]
CHECKS = 0
MULT = lambda d: 2 if d < SPLIT else 1
for y, (sid, acc) in TENK.items():
    p = path("tenk", acc, "EX-13.1__*.rows.txt")
    m = 2 if y <= 2014 else 1                                           # the FY2015 10-K states both years on the split's basis
    for lab, a, b in (("March 31", "01-01", "03-31"), ("June 30", "04-01", "06-30"), ("September 30", "07-01", "09-30"),
                      ("December 31", "10-01", "12-31")):
        v = rowre(p, lab, width=4)
        for k, yy in enumerate((y, y - 1)):
            dd = [d for d in DAYS if f"{yy}-{a}" <= d <= f"{yy}-{b}"]
            hi, lo = m * max(BARS[d][0] for d in dd), m * min(BARS[d][1] for d in dd)
            if (yy, lab) == (2015, "June 30"):     # the split's quarter: both 10-Ks print 117.48 and 110.33, inside Yahoo's 118.69 and 109.30
                assert (v[2 * k], v[2 * k + 1]) == (117.48, 110.33) and abs(hi - 118.69) < 0.01 and abs(lo - 109.30) < 0.01
                continue
            assert abs(hi - v[2 * k]) < 0.35 and abs(lo - v[2 * k + 1]) < 0.35, (y, lab, yy, hi, lo, v)
            CHECKS += 2
bad = [d for d in DAYS if "2014-01-01" <= d <= CUT and abs(round(MULT(d) * BARS[d][2], 2) - MULT(d) * BARS[d][2]) > 2e-3]
assert not bad, ("closes that are not whole cents as traded: an unlisted factor", bad[:5])

# ── annual figures ───────────────────────────────────────────────────────────
KP = {y: path("tenk", acc, "10-K__*.rows.txt") for y, (_, acc) in TENK.items()}
SELP = {y: path("tenk", acc, "EX-13.2__*.rows.txt") for y, (_, acc) in TENK.items()}
SEGN = ["Performance Coatings", "Industrial Coatings", "Architectural Coatings - EMEA", "Optical and Specialty Materials", "Glass"]
IS, SEG, SH, SEL, EPS = {}, {}, {}, {}, {}
for f in TENK:
    p = KP[f]
    s, c, t = rowre(p, "Net sales", width=3), rowre(p, "Cost of sales, exclusive of depreciation and amortization", width=3), \
        rowre(p, "Income before income taxes", width=3)
    IS[f] = {f - k: (s[k], c[k], t[k]) for k in range(3)}
    names = SEGN if f == 2013 else [SEGN[0], SEGN[1], SEGN[4]]
    SEG[f] = {}
    for k in range(3):
        v = rowre(p, "Net sales to external customers", k)
        assert len(v) == len(names) + 2 and v[-2] is None and sum(x or 0 for x in v[:-2]) == v[-1] == s[k], (f, k, v)
        SEG[f][f - k] = dict(zip(names, v[:-2]))
    v = rowre(p, "Adjusted weighted average common shares outstanding", width=3)
    SH[f] = {f - k: v[k] for k in range(3)}
    s5, e5 = rowre(SELP[f], "Net [Ss]ales", width=5), rowre(SELP[f], "Continuing Operations", 2, 5)
    SEL[f], EPS[f] = {f - k: s5[k] for k in range(5)}, {f - k: e5[k] for k in range(5)}
    assert all(SEL[f][y] == IS[f][y][0] for y in IS[f]), f
B2 = BASE["history_vintages"][-1]
assert B2["fy_label"] == "FY12" and B2["recast"]
for y in (2009, 2010, 2011, 2012):          # the FY2013 10-K repeats the recast 8-K's years; the FY2015 10-K the FY2014 10-K's (split)
    assert EPS[2013][y] == B2["eps_gaap"][str(y)] and round(SEL[2013][y] / 1000, 3) == B2["revenue_usd_b"][str(y)], y
for y in (2011, 2012, 2013, 2014):
    assert abs(EPS[2015][y] - EPS[2014][y] / 2) < 0.0101 and SEL[2015][y] == SEL[2014][y], y
assert all(IS[2015][y] == IS[2014][y] and SEG[2015][y] == SEG[2014][y] and abs(SH[2015][y] - 2 * SH[2014][y]) < 0.11 for y in (2013, 2014))
assert SH[2013][2012] == SH[2014][2012] == B2["diluted_shares_m"]["2012"] and SH[2016][2015] == SH[2015][2015] and SH[2016][2014] == SH[2015][2014]
for y in (2014, 2015):                       # the flat glass recast takes sales out of Glass alone
    assert {k: v for k, v in SEG[2016][y].items() if k != "Glass"} == {k: v for k, v in SEG[2015][y].items() if k != "Glass"}, y
assert EPS[2013] == {2013: 7.13, 2012: 4.69, 2011: 5.40, 2010: 3.96, 2009: 1.47}
assert EPS[2014] == {2014: 8.10, 2013: 6.55, 2012: 4.27, 2011: 4.88, 2010: 3.23}
assert EPS[2015] == {2015: 5.14, 2014: 4.05, 2013: 3.27, 2012: 2.14, 2011: 2.44}
assert EPS[2016] == {2016: 2.11, 2015: 4.89, 2014: 3.88, 2013: 3.22, 2012: 2.09}

RP = {q: path("eightk", acc, "EX-99*earnings*.rows.txt" if q not in ("Q1 2014",) else "EX-99.1__*.rows.txt") for _, acc, q, _, _ in REL}
rq = lambda q, s: quote(RP[q], s)
# ── the company's figures that exclude only one-offs (the ACN rule), each from the latest filing that prints it on the vintage's basis ──
quote(KP[2013], "Adjusted net income from continuing operations (attributable to PPG) | 1,202 | 8.28")
quote(KP[2013], "Adjusted net income from continuing operations (attributable to PPG) | 995 | 6.44")
for s in ("1,364 | 9.75", "1,114 | 7.67", "906 | 5.85"):
    quote(KP[2014], "Adjusted net income from continuing operations (attributable to PPG) | " + s)
assert rowre(KP[2015], r"Adjusted earnings per diluted share\*")[:3] == [5.69, 4.88, 3.83]
assert rowre(KP[2016], r"Adjusted earnings per diluted share\*")[:3] == [5.82, 5.43, 4.75]
for q, xs in {"Q4 2013": ("Acquisition-related costs | 4 | 0.03 | 28 | 0.19", "Business restructuring costs | — | — | 73 | 0.50",
                          "Legacy environmental reserve increases | — | — | 64 | 0.44", "Legacy pension settlement costs | — | — | 13 | 0.09",
                          "U.S. tax law change enacted in 2013 | — | — | (10) | (0.07)",
                          "Adjusted, excluding nonrecurring items | 258 | 1.81 | 1,202 | 8.28",
                          "Adjusted, excluding nonrecurring items | 194 | 1.25 | 995 | 6.44"),
              "Q4 2014": ("Increase to legacy environmental reserves | 86 | 0.61 | 64 | 0.44", "Transaction-related costs | 42 | 0.30 | 24 | 0.16",
                          "Pension settlement costs | 5 | 0.03 | 13 | 0.09", "Favorable foreign tax ruling | (29) | (0.21) | — | —",
                          "Gain on asset dispositions | (73) | (0.52) | — | —", "Adjusted, excluding nonrecurring items | 1,364 | 9.75 | 1,114 | 7.67"),
              "Q4 2015": ("Business-restructuring charge | 106 | 0.39 | — | —", "Transaction-related costs | 32 | 0.11 | 42 | 0.16",
                          "Pension settlement costs | 5 | 0.02 | 5 | 0.02",
                          "Adjusted net income from continuing operations, excluding nonrecurring items | 1,555 | 5.69 | 1,364 | 4.88"),
              "Q4 2016": ("Pension settlement charges | 616 | 2.31 | 5 | 0.02", "Business restructuring charge | 146 | 0.55 | 106 | 0.39",
                          "Net tax effect of asbestos settlement trust funding | 151 | 0.57 | — | —", "Transaction-related costs | 6 | 0.03 | 30 | 0.11",
                          "Net gain on disposals of ownership interests in business affiliates | (46) | (0.18) | — | —",
                          "Adjusted net income from continuing operations, excluding non-recurring items | 1,548 | 5.82 | 1,486 | 5.44",
                          "Full-year 2016 adjusted net income from continuing operations was $1.55 billion, or $5.82 per diluted share, versus $1.49 "
                          "billion, or $5.43 per diluted share, in 2015")}.items():
    for x in xs:
        rq(q, x)
assert round(1486 / SH[2015][2015], 2) == 5.43            # the Q4 2016 release's text; its table adds the items to $5.44
# the one-off tests, per share after tax, as first printed. 2016's listed items exceed its GAAP figure; the company publishes the year
# without them, so it stays in the history at that figure (the ACN rule comes before the exclusion)
TEST = {"2013": {"eps": 7.13, "listed": 1.15}, "2014": {"eps": 8.10, "listed": 1.65}, "2015": {"eps": 5.14, "listed": 0.55},
        "2016": {"eps": 2.11, "listed": 3.71}, "2012 without optical": {"eps": 4.27, "listed": 1.58},
        "2013 without optical": {"eps": 6.55, "listed": 1.12}}
for y, t in TEST.items():
    assert abs({"2013": 8.28, "2014": 9.75, "2015": 5.69, "2016": 5.82}.get(y, 5.85 if y[:4] == "2012" else 7.67) - t["eps"] - t["listed"]) < 0.0051, y
assert all(t["listed"] < t["eps"] for y, t in TEST.items() if y != "2016")

# ── vintages ─────────────────────────────────────────────────────────────────
S = lambda d: {str(y): v for y, v in sorted(d.items())}
cur = {k: {int(y): v for y, v in B2[k].items()} for k in
       ("eps_normalized", "eps_gaap", "eps_sources", "revenue_usd_b", "revenue_sources", "diluted_shares_m", "shares_sources")}
ADJ_Y = {2013: {2012: (6.44, "PP70"), 2013: (8.28, "PP70")}, 2014: {2012: (5.85, "PP78"), 2013: (7.67, "PP78"), 2014: (9.75, "PP78")},
         2015: {2012: (5.85, "PP78"), 2013: (3.83, "PP84"), 2014: (4.88, "PP84"), 2015: (5.69, "PP84")},
         2016: {2014: (4.75, "PP92"), 2015: (5.43, "PP92"), 2016: (5.82, "PP92")}}
QK = lambda y, s: f"'{quote(KP[y], s)}' (FY{y} 10-K)"
DIVERSE = ("Each of the business segments in which PPG operates is highly competitive. The Company's diversification of product lines and worldwide "
           "markets served tends to minimize the impact on PPG’s total net sales and income from continuing operations from changes in demand "
           "either for a particular product line or in a particular geographic area.")
COSTS = "Our financial results are significantly affected by the cost of raw materials."
THREE = "PPG’s business is comprised of three reportable business segments: Performance Coatings, Industrial Coatings and Glass."
WHY = {2013: [QK(2013, "The Company, incorporated in Pennsylvania in 1883, is comprised of five reportable business segments: Performance Coatings, "
                       "Industrial Coatings, Architectural Coatings – EMEA (Europe, Middle East and Africa), Optical and Specialty Materials and Glass."),
              QK(2013, DIVERSE), QK(2013, COSTS)],
       2014: [QK(2014, "The Company, incorporated in Pennsylvania in 1883, is comprised of three reportable business segments: Performance Coatings, "
                       "Industrial Coatings and Glass."), QK(2014, DIVERSE), QK(2014, COSTS)],
       2015: [QK(2015, THREE), QK(2015, "PPG is a major global supplier of coatings."), QK(2015, COSTS)],
       2016: [QK(2016, THREE), QK(2016, "PPG is a major global supplier of coatings."), QK(2016, COSTS),
              QK(2016, "In October 2016, PPG completed the sale of its flat glass business.")]}
STORES = {2013: "products are sold through a combination of about 660 company-owned stores, regional home centers, paint dealers, and independent distributors",
          2014: "products are sold through a combination of about 675 company-owned stores, regional home centers, paint dealers, and independent distributors",
          2015: "products are sold through a combination of about 685 company-owned stores, regional home centers, paint dealers, and independent distributors",
          2016: "products are sold through a combination of about 690 company-owned stores, regional home centers, paint dealers, and independent distributors"}
GHG = ("Public and governmental concerns related to climate change continue to grow, leading to efforts to limit the greenhouse gas (“GHG”) "
       "emissions believed to be responsible.")
READS = {}
for f, p in KP.items():
    low = text(p).lower()
    assert "cyclic" not in low and "streaming" not in low, f      # the MU and CAT rule: CYCLICAL needs the company's own words
    assert not any(w in low for w in ("e-commerce", "ecommerce", "internet", "online", "amazon")), f
    n = low.count("cloud")
    assert n == (0 if f <= 2014 else low.count("cloud computing arrangement")), (f, n)
    maker = "coatings, optical materials and glass" if f == 2013 else "coatings, specialty materials and glass"
    no = lambda s: {"in_scope": False, "acknowledged": False, "reading": "out of scope: " + s}
    READS[f] = {
        "CLOUD": no(f"its scope names no maker of {maker}; the FY{f} 10-K " +
                    ("does not contain the word 'cloud'" if not n else "names 'Cloud Computing' only in the title of an accounting standard")),
        "ECOMMERCE": no(f"its scope is retailers, malls and distributors, and PPG makes the paint its stores sell ('{quote(p, STORES[f])}', of the "
                        f"architectural coatings of Europe, the Middle East and Africa); the FY{f} 10-K contains none of 'e-commerce', 'internet', 'online' "
                        "and 'Amazon'")}
    if f >= 2014:
        READS[f]["STREAMING"] = no(f"PPG has no television network or pay-TV bundle; the FY{f} 10-K does not contain the word 'streaming'")
        READS[f]["ENERGY_TRANSITION"] = no(f"PPG holds no oil, gas or coal reserves and no refinery; the FY{f} 10-K's words on climate are about emissions "
                                           f"rules ('{quote(p, GHG)}')")
OLDS = "2008-2011 GAAP on that basis ($2.01, $1.47, $3.96, $5.40)"
NOF = "as no filing prints a full year on that basis without one-offs"
SPT = " (published before the two-for-one split of 2015-06-15, halved here)"
NT = {2013: "2012 and 2013 at the company's $6.44 and $8.28 without the charges and gains it lists (GAAP $4.69 and $7.13), the ACN rule; 2008-2013 from "
            f"continuing operations, without the commodity chemicals business; {OLDS}, {NOF}; 2004-2007 as last published, with that business, a seam "
            "as published",
      2014: "2012-2014 at the company's $5.85, $7.67 and $9.75 without the charges and gains it lists (GAAP $4.27, $6.55 and $8.10), the ACN rule; "
            f"2010-2014 without the Transitions Optical and sunlens businesses sold in 2014, 2010 and 2011 GAAP ($3.23, $4.88), {NOF}; 2008 and 2009 "
            "GAAP ($2.01, $1.47) with them and without the commodity chemicals business; 2005-2007 as last published, with both, seams as published",
      2015: "2013-2015 at the company's $3.83, $4.88 and $5.69 without the charges and gains it lists (GAAP $3.27, $4.05 and $5.14), the ACN rule; 2012 "
            f"at its $2.925 from the FY2014 10-K, the latest that prints it{SPT} (GAAP $2.14); 2011 GAAP $2.44, {NOF}; "
            f"2010 GAAP $1.615 without the optical businesses, 2008 and 2009 GAAP $1.005 and $0.735 with them, 2006 and 2007 with "
            f"the commodity chemicals business too, as last published{SPT}, seams as published",
      2016: "2014-2016 at the company's $4.75, $5.43 and $5.82 without the charges and gains it lists (GAAP $3.88, $4.89 and $2.11, 2016 after $2.31 of "
            "pension settlement charges), the ACN rule; 2012-2016 without the flat glass business sold in 2016, 2012 and 2013 GAAP ($2.09, $3.22), "
            f"{NOF}; 2011 GAAP $2.44 with it; 2010 GAAP $1.615, 2008 and 2009 GAAP $1.005 and $0.735 with the optical businesses, 2007 with the "
            f"commodity chemicals business too, as last published{SPT}, seams as published"}
LINE = {2013: "coatings, optical and specialty materials and glass", 2014: "coatings, specialty materials and glass",
        2015: "coatings, specialty materials and glass", 2016: "coatings, specialty materials and fiber glass"}
quote(KP[2016], "In October 2016, PPG completed the sale of its flat glass business.")
DIVK = {2013: (0.61, "The latest quarterly dividend of 61 cents per share was approved by the board of directors on January 16, 2014"),
        2014: (0.67, "The latest quarterly dividend of 67 cents per share was approved by the board of directors on January 15, 2015"),
        2015: (0.36, "The latest quarterly dividend of 36 cents per share was approved by the board of directors on January 21, 2016"),
        2016: (0.40, "The latest quarterly dividend of 40 cents per share was approved by the board of directors on January 19, 2017")}
COATN = SEGN[:3]
coat = lambda g: sum(g.get(n, 0.0) for n in COATN)
pct = lambda a, b: round((a / b - 1) * 100, 1)
VINT = []
for f in TENK:
    p, sid = KP[f], TENK[f][0]
    lo = f - 9
    ov = lambda key, new: {k: v for k, v in sorted({**cur[key], **new}.items()) if k >= lo}
    cur = {"eps_normalized": ov("eps_normalized", {**EPS[f], **{k: v[0] for k, v in ADJ_Y[f].items()}}), "eps_gaap": ov("eps_gaap", EPS[f]),
           "eps_sources": ov("eps_sources", {**{k: sid for k in EPS[f]}, **{k: v[1] for k, v in ADJ_Y[f].items()}}),
           "revenue_usd_b": ov("revenue_usd_b", {k: round(v / 1000, 3) for k, v in SEL[f].items()}),
           "revenue_sources": ov("revenue_sources", {k: sid for k in SEL[f]}),
           "diluted_shares_m": ov("diluted_shares_m", SH[f]), "shares_sources": ov("shares_sources", {k: sid for k in SH[f]})}
    assert len(cur["eps_normalized"]) == len(cur["revenue_usd_b"]) == len(cur["diluted_shares_m"]) == 10
    s, c, t = IS[f][f]
    doc, fl = f"FY{f} 10-K", f"FY{f % 100:02d}"
    tax = rowre(p, "Income tax expense", width=3)[0]
    ocf = rowre(p, "Cash from operating activities - continuing operations", width=3)[0]
    capex = -rowre(p, "Capital [Ee]xpenditures", width=3)[0]
    cash = rowre(p, "Cash and cash equivalents", width=2)[0]
    bb = -rowre(p, "Purchase of treasury stock", width=3)[0]
    g, g0 = SEG[f][f], SEG[f][f - 1]
    rate, s_div = DIVK[f]
    v = {"published": pub(sid), "sources": [], "company": "PPG Industries, Inc.", "exchange": "NYSE", "fy_label": fl, "business_line": LINE[f],
         "eps_gaap": S(cur["eps_gaap"]), "eps_normalized": S(cur["eps_normalized"]), "eps_sources": S(cur["eps_sources"]),
         "revenue_usd_b": S(cur["revenue_usd_b"]), "revenue_sources": S(cur["revenue_sources"]), "revenue_label": "net sales",
         "diluted_shares_m": S(cur["diluted_shares_m"]), "shares_sources": S(cur["shares_sources"]), "shares_note": B2["shares_note"],
         "pe_window_start": None, "normalization": "diluted EPS before accounting changes, each year from the latest filing that reports it; " + NT[f],
         "margin_signal_name": "Pre-tax margin change", "prev_fy_pretax_margin": round(t / s * 100, 2),
         "prev_fy_pretax_margin_note": f"{fl} income before income taxes ${t:,.0f}M / net sales ${s:,.0f}M ({doc})",
         "prev_fy_gross_margin": round((s - c) / s * 100, 2), "prev_fy_sales_growth": pct(s, IS[f][f - 1][0]),
         "prev_fy_coat_pct": pct(coat(g), coat(g0)),
         "prev_fy_chem_pct": pct(g[SEGN[3]], g0[SEGN[3]]) if f == 2013 else None,
         "tax_rate": round(tax / t, 4), "tax_note": f"{fl} income tax expense ${tax:,.0f}M / pre-tax ${t:,.0f}M ({doc})",
         "fcf_label": fl, "fcf_b": round((ocf - capex) / 1000, 3),
         "fcf_note": f"cash from operating activities of continuing operations ${ocf:,.0f}M less capital expenditures ${capex:,.0f}M",
         "cash_b": round(cash / 1000, 3), "cash_note": f"cash and cash equivalents ${cash:,.0f}M at {fl} year end",
         "dividend_annual": round(rate * 4, 2), "dividend_note": f"${rate:.2f} a quarter: '{quote(path('tenk', TENK[f][1], 'EX-13.1__*.rows.txt'), s_div)}' (FY{f} 10-K)",
         "cash_return_text": f"purchase of treasury stock ${bb:,.0f}M in {fl} ({doc}, statement of cash flows)",
         "groups": sorted([[n, round(x / 1000, 3), pct(x, g0[n])] for n, x in g.items()], key=lambda x: -x[1]),
         "groups_basis": f"{fl} net sales by reportable segment ({doc}, segment note)", "why": "; ".join(WHY[f]), "theme_reads": READS[f]}
    if f == 2013:
        v["chem_label"] = "optical and specialty materials"
    if v["published"] >= SPLIT:       # a year last reported before the split keeps its published figure and its own date (the on_basis fields)
        v["eps_published"] = {str(y): pub(x) for y, x in cur["eps_sources"].items() if pub(x) < SPLIT}
        v["shares_published"] = {str(y): pub(x) for y, x in cur["shares_sources"].items() if pub(x) < SPLIT}
    ids = {i for k in ("eps_sources", "revenue_sources", "shares_sources") for i in cur[k].values()}
    v["sources"] = sorted(ids, key=lambda x: int(x[2:]))
    VINT.append(v)

# ── full years a later filing restates before the next vintage: net sales by segment and pre-tax income alone, no EPS (each year from the
#    latest filing that reports it; 'history_restatements', the encoding of the 8-K of 2007-11-02) ─────────────────────────────────────
def restate(sid, p, fy, col, note):
    names = [SEGN[0], SEGN[1], SEGN[4]]
    first = lambda pat, w: rowre(p, pat, 0, w)[col]
    g = {n: first(n, col + 1) for n in names}
    tot, pre = first("(?i)total", col + 1), first(r"(?i)income (from continuing operations )?before income taxes", col + 1)
    assert sum(g.values()) == tot, (fy, g, tot)
    fl, doc = f"FY{fy % 100:02d}", {"PP71": "Q1 2014 release, exhibit 99.2, recast", "PP88": "8-K of 2016-09-16, recast"}[sid]
    return {"published": pub(sid), "source": sid, "eps_normalized": {}, "revenue_usd_b": {str(fy): round(tot / 1000, 3)}, "diluted_shares_m": {},
            "note": note, "prev_fy": {
                "fy": fy, "prev_fy_pretax_margin": round(pre / tot * 100, 2),
                "prev_fy_pretax_margin_note": f"{fl} income before income taxes ${pre:,.0f}M / net sales ${tot:,.0f}M ({doc})",
                "groups": sorted([[n, round(x / 1000, 3), None] for n, x in g.items()], key=lambda x: -x[1]),
                "groups_basis": f"{fl} net sales by reportable segment ({doc})", "business_line": "coatings, specialty materials and glass"}}


R13 = path("eightk", "0000079879-14-000027", "EX-99.2__*.rows.txt")
R15 = path("eightk", FLAT8, "EX-99.2__*.rows.txt")
quote(R15, "The Glass reportable segment is comprised of the fiber glass operating segment.")
REST = [restate("PP71", R13, 2013, 4, "FY13 net sales $14,265M without the Transitions Optical joint venture and sunlens business sold on 2014-03-31 (Q1 "
                                      "2014 release, exhibit 99.2, which prints the year's sales and pre-tax income and no EPS, so the $8.28 with them stands)"),
        restate("PP88", R15, 2015, 1, "FY15 net sales $14,766M without the flat glass business, to be reported as discontinued (8-K of 2016-09-16, which "
                                      "prints the year's sales and pre-tax income and EPS by quarter only, so the $5.69 with it stands)")]
assert REST[0]["revenue_usd_b"] == {"2013": 14.265} and REST[1]["revenue_usd_b"] == {"2015": 14.766}

# ── prints ───────────────────────────────────────────────────────────────────
MON = {1: "Jan", 4: "Apr", 7: "Jul", 10: "Oct"}
rq("Q1 2014", "On March 31, PPG divested its 51-percent ownership interest in the Transitions Optical joint venture and 100 percent of its sunlens business.")
rq("Q3 2014", "Gains from asset dispositions | (116) | — | (116) | —")
rq("Q3 2014", "Increase to legacy environmental reserves | 86 | 0.61 | 56 | 0.39")
rq("Q4 2014", "The adjusted figures exclude debt refinancing charges of $200 million after-tax")
rq("Q2 2015", "Restructuring charge | 140 | — | 140 | —")
rq("Q2 2016", "Net tax effect of asbestos settlement trust funding | 128 | 0.48 | — | —")
rq("Q3 2016", "Pension settlement charges | 968 | — | 968 | —")
rq("Q3 2016", "All figures for both reporting periods exclude financial results for the recently divested flat glass business, which are now reported as discontinued operations.")
rq("Q4 2016", "Restructuring charge | 197 | — | 197 | 140")
rq("Q1 2017", "Pension settlement charge | 22 | —")
rq("Q2 2017", "All figures presented for the current and prior year have been recast to reflect PPG’s former Glass segment as discontinued operations.")
rq("Q3 2017", "Pension settlement charge | — | 968 | 22 | 968")
OPT8 = path("eightk", "0000079879-14-000023", "8-K__*.rows.txt")
quote(OPT8, "will be renamed specialty coatings and materials and included in the Industrial Coatings segment.")
NOTE = {"Q4 2013": "continuing operations, without the commodity chemicals business in both quarters",
        "Q1 2014": "from this release the Transitions Optical joint venture and the sunlens business, sold on 2014-03-31, are in discontinued operations in both "
                   "quarters, and the segments are three: architectural coatings of Europe, the Middle East and Africa report in Performance Coatings and "
                   "the rest of Optical and Specialty Materials in Industrial Coatings, so optical and specialty sales have no figure of their own",
        "Q3 2014": "pre-tax income carries $116M of gains on asset dispositions and an increase to legacy environmental reserves ($86M after tax)",
        "Q4 2014": "pre-tax income carries the debt refinancing charge ($200M after tax) and transaction-related costs, mostly for Comex",
        "Q2 2015": "the pre-tax margin carries the $140M restructuring charge",
        "Q2 2016": "income tax expense carries $128M from funding the asbestos settlement trust, below the pre-tax line",
        "Q3 2016": "continuing operations, without the flat glass business in both quarters; the pre-tax loss is after $968M of pension settlement charges",
        "Q4 2016": "continuing operations, without the flat glass business in both quarters; the pre-tax margin carries the $197M restructuring charge",
        "Q1 2017": "the pre-tax margin carries a $22M pension settlement charge",
        "Q2 2017": "from this release the former Glass segment is in discontinued operations in both quarters, so the two coatings segments are all of net sales",
        "Q3 2017": "without the former Glass segment in both quarters; the year-ago pre-tax loss was after $968M of pension settlement charges"}
PRINTS = []
usd = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"
for sid, acc, q, fy, n in REL:
    p, ncol = RP[q], 4 if n > 1 else 2
    s = rowre(p, "Net sales", width=ncol)
    c = rowre(p, r"Cost of sales, exclusive of depreciation and amortization( \(Note A\))?", width=ncol)
    t = rowre(p, r"(?i)(\(loss\)/income|income/\(loss\)|income)( from continuing operations)? before income taxes", width=ncol)
    e = rowre(p, r"(?i)(\(loss\)/income|income/\(loss\)|income) from continuing operations, net of (income )?tax", 2, ncol)
    sh = rowre(p, r"Average shares outstanding ?[–—-] ?assuming dilution", width=ncol)
    seg = {}
    for l in text(p).split("\n"):
        name = re.sub(r" ?[–—-] ?EMEA", " - EMEA", l.split("|")[0].strip()) if "|" in l else ""
        name = "TOTAL" if name.upper() == "TOTAL" else name
        if name == "TOTAL" and "Industrial Coatings" not in seg:
            continue                                                                  # (the reconciliations have total rows of their own)
        if name in (*SEGN, "TOTAL") and name not in seg and len(cells(l)) == ncol:   # the first block is net sales, the second segment income
            seg[name] = [x or 0.0 for x in cells(l)]
            quote(p, l)
    names = [x for x in SEGN if x in seg]
    opt, glass = q == "Q4 2013", (fy, n) < (2017, 2)
    assert names == (SEGN if opt else [SEGN[0], SEGN[1]] + ([SEGN[4]] if glass else [])), (q, names)
    for j in range(ncol):
        assert sum(seg[x][j] for x in names) == s[j] and seg.get("TOTAL", s)[j] == s[j], (q, j, seg, s)
    CO = [x for x in COATN if x in seg]
    tot = lambda ns, j: sum(seg[x][j] for x in ns)
    parts = lambda ns, j: " + ".join(f"${seg[x][j]:,.0f}M" for x in ns)
    gm, gm0 = (s[0] - c[0]) / s[0] * 100, (s[1] - c[1]) / s[1] * 100
    pm, pm0 = t[0] / s[0] * 100, t[1] / s[1] * 100
    adj = [(l, cells(l)) for l in text(p).split("\n") if re.match(r"Adjusted(,| net income)[^|]*\|", l) and len(cells(l)) == 4]
    if opt:
        a1, a0 = 1.81, 1.25                               # two rows, a year each, quoted above
    else:
        quote(p, adj[0][0])
        a1, a0 = adj[0][1][1], adj[0][1][3]
    en = (f"GAAP diluted EPS from continuing operations {usd(e[0])} against {usd(e[1])}; the company's adjusted {usd(a1)} against {usd(a0)} (shown only)")
    raw = {"rev_m": s[0], "rev_prior_m": s[1], "cos_m": c[0], "cos_prior_m": c[1], "pretax_m": t[0], "pretax_prior_m": t[1],
           "diluted_shares_m": sh[0], "coat_m": tot(CO, 0), "coat_prior_m": tot(CO, 1)}
    if opt:
        raw.update(chem_m=seg[SEGN[3]][0], chem_prior_m=seg[SEGN[3]][1])
    raw.update(glass_m=seg["Glass"][0] if glass else 0.0, glass_prior_m=seg["Glass"][1] if glass else 0.0)
    r = {"quarter": q, "fy": fy, "q": n, "published": pub(sid), "source": sid,
         "release": f"{MON[int(pub(sid)[5:7])]} {int(pub(sid)[8:])}", "release_time": f"8-K accepted {SRC[sid]['filed']}", "raw": raw,
         "sales_b": round(s[0] / 1000, 3), "sales_pct": pct(s[0], s[1]), "coat_pct": pct(tot(CO, 0), tot(CO, 1)),
         "chem_pct": pct(*seg[SEGN[3]][:2]) if opt else None,
         "seg_note": f"coatings segments {parts(CO, 0)} against {parts(CO, 1)}" +
                     (f", optical and specialty materials {parts([SEGN[3]], 0)} against {parts([SEGN[3]], 1)}" if opt else "") +
                     (f", glass {parts(['Glass'], 0)} against {parts(['Glass'], 1)}" if glass else "") + " (the release's segment table)",
         "gross_margin": round(gm, 2), "gross_margin_bp": round((gm - gm0) * 100, 1), "pretax_margin": round(pm, 2),
         "pretax_margin_bp": round((pm - pm0) * 100, 1), "eps_q": e[0], "eps_q_prior": e[1], "diluted_shares_m": sh[0],
         "next_print": f"Q{n % 4 + 1} {fy + (n == 4)} print ({NEXT[n]})", "eps_note": en}
    if q in NOTE:
        r["note"] = NOTE[q]
    if opt:
        r["optical_only"] = True
    else:
        r["no_optical"] = True
        if not glass:
            r["no_glass"] = True
    if n == 4:
        ey, tax = e[2:], rowre(p, r"Income tax expense(/\(benefit\))?( \(Note [A-Z]\))?|Income tax \(benefit\)/expense", width=4)[2]
        fl, fp = f"FY{fy % 100:02d}", f"FY{(fy - 1) % 100:02d}"
        eps_y, items = {2013: (8.28, "acquisition ($0.19), restructuring ($0.50), environmental ($0.44) and pension settlement ($0.09) costs and the $0.07 "
                                     "tax-law benefit"),
                        2014: (9.75, "environmental ($0.61), transaction-related ($0.30), debt refinancing ($1.44) and pension settlement ($0.03) costs, the $0.52 "
                                     "gain on asset dispositions and the $0.21 tax ruling"),
                        2015: (5.69, "restructuring ($0.39), transaction-related ($0.11), pension settlement ($0.02) and affiliate debt refinancing "
                                     "($0.03) charges"),
                        2016: (5.82, "pension settlement ($2.31), asbestos trust funding ($0.57), restructuring ($0.55) and other charges and gains")}[fy]
        prior, pg = {2013: (6.44, 4.69), 2014: (7.67, 6.55), 2015: (4.88, 4.05), 2016: (5.43, 4.89)}[fy]
        assert ey == [EPS[fy][fy], pg] and s[2] == SEL[fy][fy] and sh[2] == SH[fy][fy] and t[2] == IS[fy][fy][2] and EPS[fy][fy - 1] == pg, (q, ey)
        r["fy_actual"] = {
            "fy": fy, "fy_label": fl, "eps_normalized": eps_y, "revenue_usd_b": round(s[2] / 1000, 3), "revenue_label": "net sales",
            "diluted_shares_m": sh[2], "normalization_note": f"{fl} ${eps_y:.2f} diluted EPS from continuing operations without the {items} the company lists "
                                                             f"(GAAP ${ey[0]:.2f}; {q} release, the ACN rule)",
            "pretax_margin": round(t[2] / s[2] * 100, 2),
            "pretax_margin_note": f"{fl} income before income taxes ${t[2]:,.0f}M / net sales ${s[2]:,.0f}M ({q} release)",
            "gross_margin": round((s[2] - c[2]) / s[2] * 100, 2), "sales_growth": pct(s[2], s[3]), "coat_pct": pct(tot(CO, 2), tot(CO, 3)),
            "chem_pct": pct(*seg[SEGN[3]][2:]) if opt else None, "tax_rate": round(tax / t[2], 4),
            "tax_note": f"{fl} income tax expense ${tax:,.0f}M / pre-tax ${t[2]:,.0f}M",
            "restates_eps": {str(fy - 1): prior}, "restates_eps_note": f"{fp} ${prior:.2f} at the company's figure as that release prints it (GAAP ${pg:.2f})",
            "restates_revenue": {str(fy - 1): round(s[3] / 1000, 3)}, "restates_revenue_note": f"{fp} net sales ${s[3]:,.0f}M as that release prints them"}
    PRINTS.append(r)
assert re.search(r"1\.44 per diluted share", text(RP["Q4 2014"]))
quote(RP["Q4 2015"], "an equity affiliate debt-refinancing charge of $7 million, or 3 cents per diluted share")
by = {p["quarter"]: p for p in [*BASE["prints"], *PRINTS]}
for q in ("Q1 2015", "Q2 2015", "Q3 2015", "Q4 2015", "Q1 2016", "Q2 2016"):
    y0 = f"{q[:3]}{int(q[3:]) - 1}"           # the year-ago column is the quarter as first published, but where a business left since (below)
    assert by[q]["raw"]["rev_prior_m"] == by[y0]["raw"]["rev_m"] and by[q]["raw"]["pretax_prior_m"] == by[y0]["raw"]["pretax_m"], q
Q13 = rowre(R13, "TOTAL", 0, 5)
assert [by[f"Q{k} 2014"]["raw"]["rev_prior_m"] for k in (1, 2, 3, 4)] == Q13[:4]
V15 = [by[f"Q{k} 2016"]["raw"]["rev_prior_m"] for k in (3, 4)]
assert V15 == [3725.0, 3552.0] and "| 3,725 | 11,214" in norm(text(R15)) and "| 3,552 | 14,766" in norm(text(R15))
assert by["Q1 2017"]["raw"]["rev_prior_m"] == rowre(R15, "Total", 0, 3)[0] == 3544.0

# ── the currency effect on each quarter's sales, from the first filing that states it in a number (the company's whole points; "nearly",
#    "about" and "more than" are dropped) ─────────────────────────────────────────────────────────────────────────────────────────────
QP = {q: path("tenq", v[1], "10-Q__*.rows.txt") for q, v in TENQ.items()}
OQ = {q: path("tenq", acc, "10-Q__*.rows.txt") for q, acc in OTHERQ.items()}
DOWN = "Unfavorable {}currency translation reduced year-over-year net sales by {}"
IMP = "Unfavorable foreign currency translation impacted net sales by {}"
EFFECT = [("Q2 2014", "PP74", QP["Q2 2014"], 1.0, "Net sales increased $199 million, or 5% from the second quarter of 2014, to $4,082 million primarily due to "
           "higher sales volumes (3%), higher selling prices (1%) and positive currency translation (1%)."),
          ("Q4 2014", "PP77", RP["Q4 2014"], -4.0, "Unfavorable currency translation impacted net sales by 4 percent, or about $130 million."),
          ("Q1 2015", "PP79", RP["Q1 2015"], -7.0, DOWN.format("", "7 percent, or about $260 million.")),
          ("Q2 2015", "PP81", RP["Q2 2015"], -7.0, DOWN.format("foreign ", "more than 7 percent, or nearly $320 million.")),
          ("Q3 2015", "PP82", RP["Q3 2015"], -8.0, DOWN.format("foreign ", "about 8 percent, or about $310 million.")),
          ("Q4 2015", "PP83", RP["Q4 2015"], -7.0, IMP.format("7 percent, or about $250 million.")),
          ("Q1 2016", "PP85", RP["Q1 2016"], -4.0, IMP.format("nearly 4 percent, or about $140 million.")),
          ("Q2 2016", "PP87", RP["Q2 2016"], -2.0, IMP.format("more than 2 percent, or about $95 million.")),
          ("Q3 2016", "PP90", RP["Q3 2016"], -2.0, IMP.format("nearly 2 percent, or about $65 million.")),
          ("Q4 2016", "PP91", RP["Q4 2016"], -3.0, "These aggregate net sales gains were more than offset by unfavorable foreign currency translation which reduced "
           "net sales by about 3 percent, or approximately $100 million."),
          ("Q1 2017", "PP93", RP["Q1 2017"], -2.0, IMP.format("nearly 2 percent, or about $65 million.")),
          ("Q2 2017", "PP94", RP["Q2 2017"], -2.0, IMP.format("nearly 2 percent, or about $65 million.")),
          ("Q3 2017", "PP96", RP["Q3 2017"], 2.0, "Favorable foreign currency translation improved net sales by nearly 2 percent, or about $65 million.")]
FX = []
for q, sid, p, cur_, sq in EFFECT:
    FX.append({"quarter": q, "published": pub(sid), "source": sid, "total_pct": by[q]["sales_pct"], "fx_pct": cur_,
               "lc_pct": round(by[q]["sales_pct"] - cur_ + 0.0, 1), "doc": "its 10-Q states" if sid == "PP74" else "the release states",
               "note": f"'{quote(p, sq)}'"})
    m = re.search(r"\$(\d+) million\.$", sq)
    if m:                          # the dollar figure agrees with the points to one
        assert abs(int(m.group(1)) / by[q]["raw"]["rev_prior_m"] * 100 - abs(cur_)) < 1.0, q
# the later 10-Qs' whole points: the same, but for Q2 2015's 8% ($318 million), which the release's text rounds down
for q, s in {"Q2 2015": "Currency translation negatively impacted sales by $318 million (8%)", "Q3 2015": "unfavorable foreign currency translation (8%)",
             "Q2 2016": "Foreign currency translation (-2%)", "Q3 2016": "Foreign currency translation (-2%)",
             "Q1 2017": "Unfavorable foreign currency translation (-2%)", "Q2 2017": "Unfavorable foreign currency translation (-2%)"}.items():
    quote(OQ[q], s)
quote(QP["Q1 2016"], "Unfavorable foreign currency translation (-4%)")
quote(QP["Q3 2017"], "Favorable foreign currency translation (+2%)")
WORDS = [{"quarter": q, "published": pub(TENQ[q][0]), "source": TENQ[q][0], "words": f"'{quote(QP[q], w)}', no currency effect named"} for q, w in (
    ("Q1 2014", "Net sales increased $528 million, or 17% from the first quarter of 2013, to $3,636 million primarily due to sales from acquired "
                "businesses (12%), higher sales volumes (5%) and higher selling prices (1%)."),
    ("Q3 2014", "Net sales increased $161 million, or 4% from the third quarter of 2013, to $3,935 million primarily due to higher sales volumes (3%) and "
                "higher selling prices (1%)."))]

# ── quarter EPS ranges (text only) and dividends ─────────────────────────────
G16, G17 = path("eightk", PRE16, "EX-99__*.rows.txt"), path("eightk", PRE17, "EX-99__*.rows.txt")
quote(G16, "Adjusted earnings from continuing operations for the third quarter 2016 are expected to be in the range of $1.54 to $1.57 per share")
QG = [{"fy": 2016, "quarter": "Q3 2016", "published": pub("PP89"), "source": "PP89", "doc": "8-K of 2016-10-07", "q_eps": [-0.77, -0.74],
       "basis": "as reported from continuing operations, $1.54-1.57 on the company's adjusted basis",
       "quote": quote(G16, "the third quarter 2016 reported loss per share from continuing operations is expected to be in the range of 74 cents to 77 cents")},
      {"fy": 2017, "quarter": "Q3 2017", "published": pub("PP95"), "source": "PP95", "doc": "8-K of 2017-09-25", "q_eps": [1.48, 1.55],
       "basis": "from continuing operations, the hurricanes' effects included",
       "quote": quote(G17, "third quarter diluted earnings-per-share from continuing operations are expected to be in the range of $1.48 to $1.55")}]
DIV = []
p = path("eightk", SPL8, "EX-99__*.rows.txt")
for sid, rate, pp, s, doc in (
        ("PP74", 0.67, QP["Q2 2014"], "Dividends per common share | 0.67 | 0.61 | 1.28 | 1.20", "Q2 2014 10-Q"),
        ("PP80", 0.72, p, "board of directors of PPG Industries (NYSE:PPG) today declared a regular quarterly dividend of 72 cents per share", "8-K of 2015-04-16"),
        ("PP86", 0.40, QP["Q1 2016"], "On April 21, 2016, the Company raised the per-share dividend by 11% to $0.40 per share.", "Q1 2016 10-Q"),
        ("PP97", 0.45, QP["Q3 2017"], "Dividends per common share | 0.45 | 0.40 | 1.25 | 1.16", "Q3 2017 10-Q")):
    DIV.append({"published": pub(sid), "source": sid, "quarterly": rate, "note": f"${rate:.2f} a quarter: '{quote(pp, s)}' ({doc}, the first filing that states the rate)"})

# ── the extended sheet: the base, unchanged, and the 2014-2017 facts appended ────────────────────────────────────────────────────
DOC = ("2014-2017 (gen_ppg_2014.py, appended to the 2008-2013 sheet, every earlier fact unchanged): the sixteen earnings releases of Q4 2013 to Q3 2017, the "
       "FY2013-FY2016 10-Ks, five 10-Qs, the 8-K of 2015-04-16 with the two-for-one split, the 8-K of 2016-09-16 recasting 2015's sales and two 8-Ks with quarter "
       "EPS ranges. Full years are at the company's figure without its listed one-offs where a filing prints one on the vintage's basis. From the Q1 2014 release "
       "optical and specialty sales have no figure ('no_optical'), from the Q2 2017 release the Glass segment is discontinued ('no_glass'). Per-share facts published "
       "before 2015-06-15 are as published then ('splits', 'eps_published', 'shares_published'); the builder halves them from that day. Closes as traded are whole "
       f"cents on every day of 2014-2017 and agree with {CHECKS} quarterly highs and lows of the FY2013-FY2016 10-Ks.")
F = copy.deepcopy(BASE)
F["sources"] = {**F["sources"], **SRC}
for k, new in (("history_vintages", VINT), ("history_restatements", REST), ("prints", PRINTS), ("fx_effects", FX), ("fx_words", WORDS), ("quarter_guides", QG),
               ("dividends", DIV), ("splits", SPLITS)):
    F[k] = F[k] + new
F["one_off_tests"] = {**F["one_off_tests"], **TEST}
F = {"_doc": F["_doc"], "_doc_2010_2013": F["_doc_2010_2013"], "_doc_2014_2017": DOC, **{k: v for k, v in F.items() if not k.startswith("_doc")}}
for k, v in BASE0.items():
    if k in LISTS:
        assert F[k][:len(v)] == v, k
    elif k in ("sources", "one_off_tests"):
        assert all(F[k][a] == b for a, b in v.items()), k
    else:
        assert F[k] == v, k
out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(D, "checklist_2014.json"), "w", encoding="utf-8") as fh:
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
    print(p["quarter"], p["published"], p["sales_pct"], p["coat_pct"], p["chem_pct"], p["gross_margin_bp"], p["pretax_margin_bp"], p["eps_q"], p["release_time"][13:],
          p["eps_note"][-60:])
print([(f["quarter"], f["published"], f["lc_pct"]) for f in FX])
for v in VINT:
    print(v["published"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["groups"], v["fcf_b"], v["cash_b"], v["prev_fy_pretax_margin"],
          v["cash_return_text"], v["dividend_annual"], v["sources"], v.get("eps_published"), v.get("shares_published"))
print(REST, SPLITS, [(d["published"], d["quarterly"]) for d in DIV])
