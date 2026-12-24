#!/usr/bin/env python3
"""
Extend retro/facts/PPG.json (PPG Industries, Inc., NYSE: PPG, CIK 79879) with 2018-2021: the facts public from 2018-01-01 to
2021-12-31, from PPG's own filings.

    python3 retro/tools/edgar.py index 79879 DIR
    python3 retro/tools/edgar.py fetch 79879 DIR --from 2018-01-01 --to 2021-12-31 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A "NT 10-Q"
    python3 -I retro/generators/ppg/gen_ppg_2018.py DIR [--check]
    python3 -I retro/tools/verbatim.py DIR/checklist_2018.json

DIR is the edgar.py download directory (session scratchpad, never committed). The base is retro/facts/PPG.json as gen_ppg_2014.py
writes it: every earlier fact is asserted unchanged and this script only appends (and fills the empty 'guides' list, with the new lists
'print_revisions' and 'notices'). As in gen_ppg_2014.py, every figure is read from its own labelled row, every rate is computed, every
quoted sentence is asserted in its own filing, and DIR/checklist_2018.json is written for retro/tools/verbatim.py. Each source's date
comes from EDGAR's acceptance time (UTC, converted to ET): at or after 16:00 ET, the next trading day. Only filings accepted by
2021-12-31 are read. --check compares the output with the committed fact sheet (cut back to its 2008-2017 base first).

The accounting restatement: the FY2017 10-K (2018-02-16) and the Q1 2018 release (2018-04-20) keep the figures as first published. The
10-K/A of 2018-06-28 is a vintage of its own, and the Q1 2018 10-Q of that day revises the Q1 2018 print ('print_revisions'). 'notices'
holds the 8-K of 2018-05-10 saying the FY2017 statements should not be relied upon, shown until the 10-K/A.

Later ranges extend this file the same way (a gen_ppg_2022.py appending to it), keeping every source id given here (PP98-PP129).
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
CIK, START, CUT = "79879", "2018-01-01", "2021-12-31"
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

# ── the base: the 2008-2017 sheet ────────────────────────────────────────────
LISTS = ("history_vintages", "history_restatements", "prints", "fx_effects", "fx_words", "guides", "quarter_guides", "dividends", "events",
         "splits")
NEW_LISTS = ("print_revisions", "notices")                                   # first used here
NEW_KEYS = ("_doc_2018_2021", *NEW_LISTS)
TESTS = ("2015 without glass", "2016 without glass", "2017", "2018", "2019", "2020")
with open(OUT, encoding="utf-8") as fh:
    BASE = json.load(fh)
if CHECK:
    BASE = {k: v for k, v in BASE.items() if k not in NEW_KEYS}
    BASE["sources"] = {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= 97}
    BASE.update({k: [x for x in BASE[k] if x["published"] < START] for k in LISTS})
    BASE["one_off_tests"] = {k: v for k, v in BASE["one_off_tests"].items() if k not in TESTS}
assert list(BASE["sources"]) == [f"PP{i}" for i in range(1, 98)] and not set(NEW_KEYS) & set(BASE), "the base holds PP1-PP97 alone"
assert all(x["published"] < START for k in LISTS for x in BASE[k]) and BASE["guides"] == [] and not set(TESTS) & set(BASE["one_off_tests"])
BASE0 = copy.deepcopy(BASE)


# ── readers (gen_ppg_2014.py's; the number reader also takes '($360)', the form these 10-Ks use) ───────────────────────────────────────────────────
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
fyq = lambda q: (int(q[3:]), int(q[1]))                      # "Q4 2018" -> (2018, 4)
REL = [("PP98", A + "18-000004", "Q4 2017"), ("PP100", A + "18-000018", "Q1 2018"), ("PP105", A + "18-000043", "Q2 2018"),
       ("PP107", A + "18-000055", "Q3 2018"), ("PP109", A + "19-000004", "Q4 2018"), ("PP111", A + "19-000013", "Q1 2019"),
       ("PP112", A + "19-000029", "Q2 2019"), ("PP113", A + "19-000041", "Q3 2019"), ("PP115", A + "20-000002", "Q4 2019"),
       ("PP117", A + "20-000026", "Q1 2020"), ("PP118", A + "20-000039", "Q2 2020"), ("PP121", A + "20-000051", "Q3 2020"),
       ("PP123", A + "21-000002", "Q4 2020"), ("PP125", A + "21-000020", "Q1 2021"), ("PP126", A + "21-000041", "Q2 2021"),
       ("PP128", A + "21-000073", "Q3 2021")]
RSID = {q: sid for sid, _, q in REL}
NEXT = {4: "mid-April", 1: "mid-July", 2: "mid-October", 3: "mid-January"}     # the print after quarter n
# (the vintage's name, its fiscal year, source, accession, the document's words in a note)
TENK = [("FY2017", 2017, "PP99", A + "18-000010", "FY2017 10-K"), ("FY2017/A", 2017, "PP102", A + "18-000039", "FY2017 10-K/A"),
        ("FY2018", 2018, "PP110", A + "19-000008", "FY2018 10-K"), ("FY2019", 2019, "PP116", A + "20-000008", "FY2019 10-K"),
        ("FY2020", 2020, "PP124", A + "21-000008", "FY2020 10-K")]
KID = {k: sid for k, _, sid, _, _ in TENK}
TENQ = {"Q1 2018": ("PP103", A + "18-000040", "the quarter's figures, which differ from the release's, and the year-ago quarter as restated"),
        "Q3 2018": ("PP108", A + "18-000058", "dividends per common share $0.48"), "Q3 2019": ("PP114", A + "19-000043", "dividends per common share $0.51"),
        "Q3 2020": ("PP122", A + "20-000056", "dividends per common share $0.54"), "Q3 2021": ("PP129", A + "21-000078", "dividends per common share $0.59")}
OTHERQ = {"Q2 2018": A + "18-000045", "Q1 2019": A + "19-000017", "Q2 2019": A + "19-000032", "Q1 2020": A + "20-000028", "Q2 2020": A + "20-000044",
          "Q1 2021": A + "21-000023", "Q2 2021": A + "21-000044"}             # read for agreement with the releases; they add no fact of their own
GUIDED = {"Q4 2018": "; the 2019 targets (exhibit 99.2)", "Q1 2019": "; the 2019 targets", "Q2 2019": "; the 2019 targets", "Q3 2019": "; the 2019 EPS range",
          "Q4 2019": "; the 2020 guidance", "Q1 2020": "; the 2020 guidance withdrawn", "Q2 2021": "; the Q3 2021 net sales range"}
for sid, acc, q in REL:
    source(sid, "eightk", acc, f"PPG Industries {q} earnings release (8-K Item 2.02, exhibit 99)",
           f"{q} statement of operations, business segment information, Regulation G reconciliation; what the release says of currency" + GUIDED.get(q, ""))
for k, y, sid, acc, doc in TENK:
    source(sid, "tenk", acc, f"PPG Industries {doc}", "selected data, statements of income and cash flows, segments, earnings-per-share note, "
           "reconciliation of adjusted EPS, dividend, business description, risk factors" + ("; 2016 and 2017 as restated" if k == "FY2017/A" else ""))
for q, (sid, acc, sup) in TENQ.items():
    source(sid, "tenq", acc, f"PPG Industries {q} 10-Q", f"{q}: {sup}")
NONREL, REVISED, PRE18, VOL20, PRE20, CUT21 = (A + x for x in ("18-000027", "18-000041", "18-000053", "20-000046", "20-000048", "21-000069"))
source("PP101", "eightk", NONREL, "PPG Industries 8-K of 2018-05-10 (Items 4.02 and 8.01)", "the FY2017 financial statements should no longer be relied upon")
source("PP104", "eightk", REVISED, "PPG Industries 8-K of 2018-06-28 (Items 2.02 and 4.02, exhibit 99.1)", "the restatement by quarter and year; Q1 2018's revised adjusted EPS")
source("PP106", "eightk", PRE18, "PPG Industries 8-K of 2018-10-09 (Item 2.02, exhibit 99)", "Q3 and Q4 2018 EPS ranges")
source("PP119", "eightk", VOL20, "PPG Industries 8-K of 2020-08-11 (Item 7.01, exhibit 99)", "the Q3 2020 sales volume range")
source("PP120", "eightk", PRE20, "PPG Industries 8-K of 2020-10-08 (Item 2.02, exhibit 99)", "the Q3 2020 adjusted EPS range")
source("PP127", "eightk", CUT21, "PPG Industries 8-K of 2021-09-07 (Item 7.01, exhibit 99)", "the Q3 and full-year 2021 guidance withdrawn")
SRC = dict(sorted(SRC.items(), key=lambda x: int(x[0][2:])))
assert list(SRC) == [f"PP{i}" for i in range(98, 130)]
assert [s["published"] for s in SRC.values()] == sorted(s["published"] for s in SRC.values()), "numbered in order of publication"
ALLSRC = {**BASE["sources"], **SRC}
pub = lambda sid: ALLSRC[sid]["published"]

# ── prices: whole cents as traded, the 10-Ks' quarterly highs and lows ───────
CHECKS = 0
K13 = {k: path("tenk", acc, "EX-13.1__*.rows.txt") for k, _, _, acc, _ in TENK}
for k, y, *_ in TENK:
    if "Quarterly Stock Market Price" not in text(K13[k]):
        continue
    for lab, a, b in (("March 31", "01-01", "03-31"), ("June 30", "04-01", "06-30"), ("September 30", "07-01", "09-30"),
                      ("December 31", "10-01", "12-31")):
        v = rowre(K13[k], lab, width=4)
        for j, yy in enumerate((y, y - 1)):
            dd = [d for d in DAYS if f"{yy}-{a}" <= d <= f"{yy}-{b}"]
            hi, lo = max(BARS[d][0] for d in dd), min(BARS[d][1] for d in dd)
            assert abs(hi - v[2 * j]) < 0.35 and abs(lo - v[2 * j + 1]) < 0.35, (k, lab, yy, hi, lo, v)
            CHECKS += 2
bad = [d for d in DAYS if START <= d <= CUT and abs(round(BARS[d][2], 2) - BARS[d][2]) > 2e-3]
assert not bad, ("closes that are not whole cents as traded: an unlisted factor", bad[:5])

# ── annual figures ───────────────────────────────────────────────────────────
KP = {k: path("tenk", acc, "10-K_*.rows.txt") for k, _, _, acc, _ in TENK}
SELP = {k: path("tenk", acc, "EX-13.2__*.rows.txt") for k, _, _, acc, _ in TENK}
SEGN = ["Performance Coatings", "Industrial Coatings"]
IS, SEG, SH, SEL, EPS = {}, {}, {}, {}, {}
for f, y, *_ in TENK:
    p = KP[f]
    s, c, t = rowre(p, "Net sales", width=3, pct=False), rowre(p, "Cost of sales, exclusive of depreciation and amortization", width=3, pct=False), \
        rowre(p, "Income before income taxes", width=3, pct=False)
    IS[f] = {y - k: (s[k], c[k], t[k]) for k in range(3)}
    rows = [(l, cells(l)) for l in text(p).split("\n") if l.split("|")[0].strip() == "Net sales" and len(cells(l)) >= 4]
    hit = next((a, b) for a in rows for b in rows if [a[1][j] + b[1][j] for j in (0, 1)] == s[:2])    # the segments' own tables, two years
    for l, _ in hit:
        quote(p, l)
    SEG[f] = {y - j: {n: r[1][j] for n, r in zip(SEGN, hit)} for j in (0, 1)}
    v = rowre(p, "Adjusted weighted average common shares outstanding", width=3)
    SH[f] = {y - k: v[k] for k in range(3)}
    s5, e5 = rowre(SELP[f], "Net [Ss]ales", width=5), rowre(SELP[f], "Continuing Operations", 2, 5)
    SEL[f], EPS[f] = {y - k: s5[k] for k in range(5)}, {y - k: e5[k] for k in range(5)}
    assert all(SEL[f][x] == IS[f][x][0] for x in IS[f]), f
B2 = BASE["history_vintages"][-1]
assert B2["fy_label"] == "FY16"
assert EPS["FY2017"] == {2017: 5.32, 2016: 2.05, 2015: 4.79, 2014: 3.82, 2013: 3.16}
assert EPS["FY2017/A"] == {2017: 5.31, 2016: 2.04, 2015: 4.79, 2014: 3.82, 2013: 3.16}
assert EPS["FY2018"] == {2018: 5.40, 2017: 5.31, 2016: 2.04, 2015: 4.79, 2014: 3.82}
assert EPS["FY2019"] == {2019: 5.22, 2018: 5.40, 2017: 5.31, 2016: 2.04, 2015: 4.79}
assert EPS["FY2020"] == {2020: 4.44, 2019: 5.22, 2018: 5.40, 2017: 5.31, 2016: 2.04}
for a, b in (("FY2017/A", "FY2018"), ("FY2018", "FY2019"), ("FY2019", "FY2020")):          # after the restatement each 10-K repeats the one before
    assert all(EPS[a][y] == EPS[b][y] and SEL[a][y] == SEL[b][y] for y in EPS[a] if y in EPS[b]), (a, b)
    assert all(SH[a][y] == SH[b][y] and IS[a][y][2] == IS[b][y][2] for y in SH[a] if y in SH[b]), (a, b)
assert SH["FY2017"] == SH["FY2017/A"] and SEL["FY2017"][2017] == 14750 and SEL["FY2017/A"][2017] == 14748
assert IS["FY2018"][2017][1] == 8209 and IS["FY2017/A"][2017][1] == 8207           # the pension cost standard's recast of cost of sales

RP = {q: path("eightk", acc, "EX-99*earnin*.rows.txt" if q != "Q4 2018" else "EX-99.1__*.rows.txt") for _, acc, q in REL}
rq = lambda q, s: quote(RP[q], s)
RG = path("eightk", A + "19-000004", "EX-99.2__*.rows.txt")
# ── the company's figures that exclude only one-offs (the ACN rule), each from the latest filing that prints it on the vintage's basis ──
ADJ = r"Adjusted earnings per diluted share(, continuing operations)?\*"
assert rowre(KP["FY2017"], ADJ)[:3] == [5.87, 5.67, 5.33] and rowre(KP["FY2017/A"], ADJ)[:3] == [5.86, 5.64, 5.33]
assert rowre(KP["FY2018"], ADJ)[:3] == [5.92, 5.86, 5.64]
assert rowre(KP["FY2019"], ADJ)[:2] == [6.22, 5.92] and rowre(KP["FY2020"], ADJ)[:2] == [5.70, 6.22]
for q, xs in {"Q4 2017": ("Reported net income from continuing operations | 1,408 | 5.46 | 547 | 2.05", "Tax cost of Tax Cuts and Jobs Act legislation | 97 | 0.38 | — | —",
                          "Pension settlement charges | 38 | 0.14 | 616 | 2.31",
                          "Adjusted net income from continuing operations, excluding non-recurring items | 1,513 | 5.87 | 1,506 | 5.67"),
              "Q4 2018": ("Net tax (benefit)/charge for Tax Cuts and Jobs Act legislation | (13) | (0.05) | 134 | 0.52",
                          "Environmental remediation charges and other costs | 58 | 0.24 | — | —", "Business restructuring, net | 46 | 0.18 | — | —",
                          "Accounting investigation costs | 11 | 0.05 | — | —",
                          "Adjusted net income from continuing operations, excluding non-recurring items | $1,449 | $5.92 | $1,511 | $5.86"),
              "Q4 2019": ("Business restructuring-related costs, net(a) | 168 | 0.71 | 53 | 0.21", "Environmental remediation charges, net | 47 | 0.20 | 58 | 0.24",
                          "Adjusted net income from continuing operations, excluding certain items(c) | $1,480 | $6.22 | $1,449 | $5.92"),
              "Q4 2020": ("Business restructuring-related costs, net(b) | 166 | 0.70 | 168 | 0.71", "Impairment charges(c) | 64 | 0.27 | — | —",
                          "Increase to allowance for doubtful accounts related to COVID-19 | 23 | 0.10 | — | —",
                          "Adjusted net income from continuing operations, excluding certain items | $1,353 | $5.70 | $1,480 | $6.22")}.items():
    for x in xs:
        rq(q, x)
for q in ("Q4 2017", "Q4 2018", "Q4 2019", "Q4 2020"):      # none of these years' lists removes amortization of acquired intangibles, which recurs
    assert "Acquisition-related amortization expense |" not in text(RP[q]), q
for q in ("Q1 2021", "Q2 2021", "Q3 2021"):                  # from 2021 they do
    assert re.search(r"Acquisition-related amortization expense \|", text(RP[q])), q
# the one-off tests, per share after tax, as first printed on the basis without Glass
ADJ1 = {"2015 without glass": 5.33, "2016 without glass": 5.67, "2017": 5.87, "2018": 5.92, "2019": 6.22, "2020": 5.70}
TEST = {"2015 without glass": {"eps": 4.79, "listed": 0.54}, "2016 without glass": {"eps": 2.05, "listed": 3.62}, "2017": {"eps": 5.32, "listed": 0.55},
        "2018": {"eps": 5.40, "listed": 0.52}, "2019": {"eps": 5.22, "listed": 1.00}, "2020": {"eps": 4.44, "listed": 1.26}}
assert tuple(TEST) == TESTS
for y, t in TEST.items():
    assert abs(ADJ1[y] - t["eps"] - t["listed"]) < 0.0051, y
assert all(t["listed"] < t["eps"] for y, t in TEST.items() if y[:4] != "2016")      # 2016 stays at the figure the company publishes (the ACN rule)

# ── vintages ─────────────────────────────────────────────────────────────────
S = lambda d: {str(y): v for y, v in sorted(d.items())}
cur = {k: {int(y): v for y, v in B2[k].items()} for k in
       ("eps_normalized", "eps_gaap", "eps_sources", "revenue_usd_b", "revenue_sources", "diluted_shares_m", "shares_sources")}
ADJ_Y = {"FY2017": {2015: (5.33, "PP99"), 2016: (5.67, "PP99"), 2017: (5.87, "PP99")},
         "FY2017/A": {2015: (5.33, "PP102"), 2016: (5.64, "PP102"), 2017: (5.86, "PP102")},
         "FY2018": {2015: (5.33, "PP102"), 2016: (5.64, "PP110"), 2017: (5.86, "PP110"), 2018: (5.92, "PP110")},
         "FY2019": {2015: (5.33, "PP102"), 2016: (5.64, "PP110"), 2017: (5.86, "PP110"), 2018: (5.92, "PP116"), 2019: (6.22, "PP116")},
         "FY2020": {2015: (5.33, "PP102"), 2016: (5.64, "PP110"), 2017: (5.86, "PP110"), 2018: (5.92, "PP116"), 2019: (6.22, "PP124"), 2020: (5.70, "PP124")}}
DOCK = {k: doc for k, _, _, _, doc in TENK}
QK = lambda k, s: f"'{quote(KP[k], s)}' ({DOCK[k]})"
COSTS = "Our financial results are significantly affected by the cost of raw materials."
TWO = "business is comprised of two reportable business segments: Performance Coatings and Industrial Coatings"
SEASON = "These cyclical activity levels result in the collection of outstanding receivables and lower inventory"
WHY = {k: [QK(k, TWO), QK(k, COSTS), f"the only 'cyclical' in the {DOCK[k]} is about the seasons: {QK(k, SEASON)}"] for k in KP}
WHY["FY2017"].append(QK("FY2017", "which represents the culmination of a multi-year strategic shift in the Company's business portfolio, resulting in the exit of all glass "
                        "operations"))
WHY["FY2017/A"].append(QK("FY2017/A", "no longer be relied upon because of certain misstatements contained in those financial statements"))
STORES = "Company-owned stores, home centers and other regional or national consumer retail outlets, paint dealers, concessionaires, independent distributors and direct to "
GHG = "Public and governmental concerns related to climate change continue to grow, leading to efforts to limit the greenhouse gas (“GHG”) emissions"
GHG2 = {"FY2019": "In 2019, we again made significant progress reducing our energy intensity, greenhouse gas emissions intensity and waste intensity.",
        "FY2020": "In 2020, we again made significant progress reducing our energy intensity, greenhouse gas emissions intensity and waste intensity."}
READS = {}
for f, p in KP.items():
    low, doc = norm(text(p)).lower(), DOCK[f]
    # the MU and CAT rule: CYCLICAL needs the company's own words about its business; the one use of the word here is the seasons' working capital
    assert low.count("cyclic") == low.count("cyclical activity levels") == 1 and "streaming" not in low, f
    assert not any(w in low for w in ("e-commerce", "ecommerce", "internet", "online", "amazon")), f
    assert not any(w in low for w in ("electric vehicle", "electrification", "electric car", "hybrid vehicle")), f
    assert not any(w in low for w in ("cryptocurrenc", "blockchain", "bitcoin", "digital currenc")), f
    n = low.count("cloud")
    assert n == low.count("cloud computing arrangement") and (n > 0) == (f not in ("FY2017", "FY2017/A")), (f, n)
    assert low.count("battery") == 2 and low.count("battery separator") == 1 and low.count("solutions for autonomous and battery-powered vehicles") == 1, f
    no = lambda s: {"in_scope": False, "acknowledged": False, "reading": "out of scope: " + s}
    to = "customers" if f.startswith("FY2017") else "consumers"
    READS[f] = {
        "CLOUD": no(f"its scope names no maker of coatings and specialty materials; the {doc} " +
                    ("does not contain the word 'cloud'" if not n else "names a 'cloud computing arrangement' only in an accounting standard")),
        "ECOMMERCE": no(f"its scope is retailers, malls and distributors, and PPG makes the paint its stores sell ('{quote(p, STORES + to)}'); the {doc} contains "
                        "none of 'e-commerce', 'internet', 'online' and 'Amazon'"),
        "STREAMING": no(f"PPG has no television network; the {doc} does not contain the word 'streaming'"),
        "ENERGY_TRANSITION": no(f"PPG holds no oil, gas or coal reserves and no refinery; the {doc}'s words on climate are about its own and regulated emissions "
                                f"('{quote(p, GHG2.get(f, GHG))}')")}
    if f in ("FY2018", "FY2019", "FY2020"):          # live from 2020-01-01, while the FY2018 10-K is the latest
        READS[f]["EV"] = no("PPG sells carmakers coatings, adhesives and sealants, no powertrain part and no fuel, so an electric car needs its products as another car "
                            f"does; the {doc} contains neither 'electric vehicle' nor 'electrification' and names battery cars only as customers for its products ('" +
                            quote(p, "solutions for autonomous and battery-powered vehicles") + "')")
    if f in ("FY2019", "FY2020"):                    # live from 2020-10-21
        READS[f]["CRYPTO"] = no(f"PPG runs no payments network, bank or exchange; the {doc} contains none of 'cryptocurrency', 'blockchain' and 'bitcoin'")
SPT = " (published before the two-for-one split of 2015-06-15, halved here)"
NOF = "as no filing prints a full year on that basis without one-offs"
OLD12 = ("2012 GAAP $2.09 from the FY2016 10-K, with fiber glass; 2011 GAAP $2.44 from the FY2015 10-K, with flat glass too; ")
OLD10 = f"2010 GAAP $1.615 with both glass businesses, 2008 and 2009 GAAP $1.005 and $0.735 with the optical businesses too, as last published{SPT}"
OLD10B = f"2010 GAAP $1.615 with both glass businesses, 2009 GAAP $0.735 with the optical businesses too, as last published{SPT}"
OLD10C = f"2010 GAAP $1.615 with both glass businesses, as last published{SPT}"
SEAM = ", seams as published"
NT = {"FY2017": "2015-2017 at the company's $5.33, $5.67 and $5.87 without the charges and gains it lists (GAAP $4.79, $2.05 and $5.32), the ACN rule; 2013-2017 "
                f"without any glass business, 2013 and 2014 GAAP ($3.16, $3.82), {NOF}; " + OLD12 + OLD10 + SEAM,
      "FY2017/A": "2016 and 2017 as restated in the 10-K/A; 2015-2017 at the company's $5.33, $5.64 and $5.86 without the charges and gains it lists (GAAP $4.79, $2.04 "
                  f"and $5.31), the ACN rule; 2013-2017 without any glass business, 2013 and 2014 GAAP ($3.16, $3.82), {NOF}; " + OLD12 + OLD10 + SEAM,
      "FY2018": "2016-2018 at the company's $5.64, $5.86 and $5.92 without the charges and gains it lists (GAAP $2.04, $5.31 and $5.40), the ACN rule; 2015 at its $5.33 "
                f"from the FY2017 10-K/A, the latest that prints it (GAAP $4.79); 2013 and 2014 GAAP ($3.16, $3.82), {NOF}; " + OLD12 + OLD10B + SEAM,
      "FY2019": "2018 and 2019 at the company's $5.92 and $6.22 without the charges and gains it lists (GAAP $5.40 and $5.22), the ACN rule; 2015-2017 at its $5.33, $5.64 and "
                f"$5.86 from the latest 10-K that prints each (GAAP $4.79, $2.04 and $5.31); 2013 and 2014 GAAP ($3.16, $3.82), {NOF}; " + OLD12 + OLD10C + SEAM,
      "FY2020": "2019 and 2020 at the company's $6.22 and $5.70 without the charges and gains it lists (GAAP $5.22 and $4.44), the ACN rule; 2015-2018 at its $5.33, $5.64, "
                f"$5.86 and $5.92 from the latest 10-K that prints each (GAAP $4.79, $2.04, $5.31 and $5.40); 2013 and 2014 GAAP ($3.16, $3.82), {NOF}; " +
                OLD12.rstrip("; ") + SEAM}
DIVK = {"FY2017": (0.45, "45 cents per share was approved by the board of directors on January 18, 2018"),
        "FY2017/A": (0.45, "45 cents per share was approved by the board of directors on January 18, 2018"),
        "FY2018": (0.48, "48 cents per share was approved by the board of directors on January 17, 2019"),
        "FY2019": (0.51, "51 cents per share was approved by the board of directors on January 16, 2020"),
        "FY2020": (0.54, "54 cents per share was approved by the board of directors on January 21, 2021")}
pct = lambda a, b: round((a / b - 1) * 100, 1)
VINT = []
for f, y, sid, acc, doc in TENK:
    p, lo = KP[f], y - 9
    ov = lambda key, new: {k: v for k, v in sorted({**cur[key], **new}.items()) if k >= lo}
    # a year the vintage's own selected data no longer reports keeps its last published figure (cur); one it reports at GAAP alone keeps the
    # company's figure on the same operations from the latest filing that prints it (ADJ_Y, the FY2015 vintage's reading of 2012)
    cur = {"eps_normalized": ov("eps_normalized", {**EPS[f], **{k: v[0] for k, v in ADJ_Y[f].items()}}), "eps_gaap": ov("eps_gaap", EPS[f]),
           "eps_sources": ov("eps_sources", {**{k: sid for k in EPS[f]}, **{k: v[1] for k, v in ADJ_Y[f].items()}}),
           "revenue_usd_b": ov("revenue_usd_b", {k: round(v / 1000, 3) for k, v in SEL[f].items()}),
           "revenue_sources": ov("revenue_sources", {k: sid for k in SEL[f]}),
           "diluted_shares_m": ov("diluted_shares_m", SH[f]), "shares_sources": ov("shares_sources", {k: sid for k in SH[f]})}
    assert len(cur["eps_normalized"]) == len(cur["revenue_usd_b"]) == len(cur["diluted_shares_m"]) == 10
    s, c, t = IS[f][y]
    fl = f"FY{y % 100:02d}"
    tax = rowre(p, "Income tax expense", width=3, pct=False)[0]
    ocf = rowre(p, "Cash from operating activities - continuing operations", width=3)[0]
    capex = -rowre(p, "Capital [Ee]xpenditures", width=3, pct=False)[0]
    cash = rowre(p, "Cash and cash equivalents", width=2)[0]
    bb = -(rowre(p, "Purchase of treasury stock", width=3)[0] or 0.0)
    g, g0 = SEG[f][y], SEG[f][y - 1]
    rate, s_div = DIVK[f]
    v = {"published": pub(sid), "sources": [], "company": "PPG Industries, Inc.", "exchange": "NYSE", "fy_label": fl, "business_line": "coatings and specialty materials",
         "eps_gaap": S(cur["eps_gaap"]), "eps_normalized": S(cur["eps_normalized"]), "eps_sources": S(cur["eps_sources"]),
         "revenue_usd_b": S(cur["revenue_usd_b"]), "revenue_sources": S(cur["revenue_sources"]), "revenue_label": "net sales",
         "diluted_shares_m": S(cur["diluted_shares_m"]), "shares_sources": S(cur["shares_sources"]), "shares_note": B2["shares_note"],
         "pe_window_start": None, "normalization": "diluted EPS before accounting changes, each year from the latest filing that reports it; " + NT[f],
         "margin_signal_name": "Pre-tax margin change", "prev_fy_pretax_margin": round(t / s * 100, 2),
         "prev_fy_pretax_margin_note": f"{fl} income before income taxes ${t:,.0f}M / net sales ${s:,.0f}M ({doc})",
         "prev_fy_gross_margin": round((s - c) / s * 100, 2), "prev_fy_sales_growth": pct(s, IS[f][y - 1][0]),
         "prev_fy_coat_pct": pct(sum(g.values()), sum(g0.values())), "prev_fy_chem_pct": None,
         "tax_rate": round(tax / t, 4), "tax_note": f"{fl} income tax expense ${tax:,.0f}M / pre-tax ${t:,.0f}M ({doc})",
         "fcf_label": fl, "fcf_b": round((ocf - capex) / 1000, 3),
         "fcf_note": f"cash from operating activities of continuing operations ${ocf:,.0f}M less capital expenditures ${capex:,.0f}M",
         "cash_b": round(cash / 1000, 3), "cash_note": f"cash and cash equivalents ${cash:,.0f}M at {fl} year end",
         "dividend_annual": round(rate * 4, 2), "dividend_note": f"${rate:.2f} a quarter: 'The latest quarterly dividend of {quote(K13[f], s_div)}' ({doc})",
         "cash_return_text": (f"purchase of treasury stock ${bb:,.0f}M in {fl}" if bb else f"no purchase of treasury stock in {fl}") + f" ({doc}, statement of cash flows)",
         "groups": sorted([[n, round(x / 1000, 3), pct(x, g0[n])] for n, x in g.items()], key=lambda x: -x[1]),
         "groups_basis": f"{fl} net sales by reportable segment ({doc}, segment results)", "why": "; ".join(WHY[f]), "theme_reads": READS[f],
         "eps_published": {str(a): pub(x) for a, x in cur["eps_sources"].items() if pub(x) < SPLIT},
         "shares_published": {str(a): pub(x) for a, x in cur["shares_sources"].items() if pub(x) < SPLIT}}
    if f == "FY2017/A":
        v["amended"] = True                          # the FY2017 10-K restated: the same last year as the vintage before it
    ids = {i for k in ("eps_sources", "revenue_sources", "shares_sources") for i in cur[k].values()} | {sid}
    v["sources"] = sorted(ids, key=lambda x: int(x[2:]))
    VINT.append(v)

# ── prints ───────────────────────────────────────────────────────────────────
MON = {1: "Jan", 4: "Apr", 6: "Jun", 7: "Jul", 10: "Oct"}
NOTE = {"Q4 2017": "continuing operations, without the former Glass segment in both quarters; '" +
                   rq("Q4 2017", "Net tax charge for Tax Cuts and Jobs Act legislation | 97 | 0.38 | — | —").split(" |")[0] + "' is $97M, below the pre-tax line",
        "Q1 2018": "the release says '" + rq("Q1 2018", "the company received a report through its internal reporting system concerning potential violations of PPG’s "
                                            "accounting policies and procedures regarding the failure to accrue certain specified expenses in the first quarter") +
                   "' and '" + rq("Q1 2018", "The company is currently unable to predict the timing or outcome of the investigation") + "'",
        "Q2 2018": "the pre-tax margin carries an $83M restructuring charge",
        "Q2 2019": "the pre-tax margin carries business restructuring costs ($133M after tax, net)",
        "Q1 2020": "the company puts the pandemic's effect on sales volumes at '" + rq("Q1 2020", "$225 million, or about 6%") + "'",
        "Q2 2020": "the pre-tax margin carries business restructuring costs ($128M after tax)",
        "Q4 2020": "the pre-tax margin carries impairment charges ($64M after tax)",
        "Q1 2021": "from this release the company's adjusted EPS also leaves out amortization of acquired intangibles, in both quarters",
        "Q2 2021": "the year-ago quarter is the pandemic's", "Q3 2021": "'" + rq("Q3 2021", "supply-chain disruptions worsened during the quarter") + "'"}
ITEMS = {2017: (5.87, 5.67, 2.05, "tax-law ($0.38), pension settlement ($0.14) and smaller charges and the gains"),
         2018: (5.92, 5.86, 5.31, "environmental ($0.24), restructuring ($0.18) and smaller charges and gains"),
         2019: (6.22, 5.92, 5.40, "restructuring ($0.71), environmental ($0.20), acquisition ($0.05) and litigation ($0.04) costs"),
         2020: (5.70, 6.22, 5.22, "restructuring ($0.70), impairment ($0.27), COVID-19 bad debt ($0.10), environmental ($0.08) and smaller charges")}
usd = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"
SEGNOTE = lambda r: (f"coatings segments ${r[0]:,.0f}M + ${r[1]:,.0f}M against ${r[2]:,.0f}M + ${r[3]:,.0f}M")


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
    s = rowre(p, "Net sales", width=ncol)
    c = rowre(p, "Cost of sales, exclusive of depreciation and amortization", width=ncol)
    t = rowre(p, "Income( from continuing operations)? before income taxes", width=ncol)
    sh = rowre(p, "Average shares outstanding - assuming dilution", width=ncol)
    ls = text(p).split("\n")
    i = next(i for i, l in enumerate(ls) if l.startswith("Earnings per common share (attributable to PPG) - assuming dilution"))
    row = ls[i] if cells(ls[i]) else ls[i + 1]
    assert re.match(r"Earnings per common share|Income from continuing operations, net of (income )?tax \|", row), (q, row)
    e = cells(quote(p, row))
    assert len(e) == ncol, (q, row)
    seg = {}
    for l in ls:
        name = l.split("|")[0].strip()
        if name in SEGN and name not in seg and len(cells(l)) == ncol:       # the first block is net sales, the second segment income
            seg[name] = cells(quote(p, l))
    for j in range(ncol):
        assert sum(seg[x][j] for x in SEGN) == s[j], (q, j, seg, s)
    adj = [(l, cells(l)) for l in ls if re.match(r"Adjusted net income", l) and len(cells(l)) == 4]
    a1, a0 = cells(quote(p, adj[0][0]))[1::2]
    en = (f"GAAP diluted EPS from continuing operations {usd(e[0])} against {usd(e[1])}; the company's adjusted {usd(a1)} against {usd(a0)} (" +
          ("without amortization of acquired intangibles too; " if fy == 2021 else "") + "shown only)")
    raw = {"rev_m": s[0], "rev_prior_m": s[1], "cos_m": c[0], "cos_prior_m": c[1], "pretax_m": t[0], "pretax_prior_m": t[1],
           "diluted_shares_m": sh[0], "coat_m": s[0], "coat_prior_m": s[1], "glass_m": 0.0, "glass_prior_m": 0.0}
    r1, r2 = rates(raw)
    r = {"quarter": q, "fy": fy, "q": n, "published": pub(sid), "source": sid,
         "release": f"{MON[int(pub(sid)[5:7])]} {int(pub(sid)[8:])}", "release_time": f"8-K accepted {SRC[sid]['filed']}", "raw": raw, **r1,
         "seg_note": SEGNOTE([seg[SEGN[0]][0], seg[SEGN[1]][0], seg[SEGN[0]][1], seg[SEGN[1]][1]]) + " (the release's segment table)", **r2,
         "eps_q": e[0], "eps_q_prior": e[1], "diluted_shares_m": sh[0],
         "next_print": f"Q{n % 4 + 1} {fy + (n == 4)} print ({NEXT[n]})", "eps_note": en}
    if q in NOTE:
        r["note"] = NOTE[q]
    r["no_optical"] = r["no_glass"] = True
    if n == 4:
        ey, tax = e[2:], rowre(p, "Income tax expense", width=4)[2]
        fl, fp, k = f"FY{fy % 100:02d}", f"FY{(fy - 1) % 100:02d}", f"FY{fy}"
        eps_y, prior, pg, items = ITEMS[fy]
        # (Q4 2017's tax expense, and with it the year's GAAP EPS, was changed between the release and the 10-K: $5.46 against $5.32)
        assert ey == [5.46 if fy == 2017 else EPS[k][fy], pg] and pg == EPS[k][fy - 1] and s[2:] == [SEL[k][fy], SEL[k][fy - 1]], (q, ey)
        assert sh[2] == SH[k][fy] and t[2] == IS[k][fy][2] and ADJ_Y[k][fy][0] == eps_y and ADJ_Y[k][fy - 1][0] == prior, q
        r["fy_actual"] = {
            "fy": fy, "fy_label": fl, "eps_normalized": eps_y, "revenue_usd_b": round(s[2] / 1000, 3), "revenue_label": "net sales",
            "diluted_shares_m": sh[2], "normalization_note": f"{fl} ${eps_y:.2f} diluted EPS from continuing operations without the {items} the company lists "
                                                             f"(GAAP ${ey[0]:.2f}; {q} release, the ACN rule)",
            "pretax_margin": round(t[2] / s[2] * 100, 2),
            "pretax_margin_note": f"{fl} income before income taxes ${t[2]:,.0f}M / net sales ${s[2]:,.0f}M ({q} release)",
            "gross_margin": round((s[2] - c[2]) / s[2] * 100, 2), "sales_growth": pct(s[2], s[3]), "coat_pct": pct(s[2], s[3]),
            "chem_pct": None, "tax_rate": round(tax / t[2], 4),
            "tax_note": f"{fl} income tax expense ${tax:,.0f}M / pre-tax ${t[2]:,.0f}M",
            "restates_eps": {str(fy - 1): prior}, "restates_eps_note": f"{fp} ${prior:.2f} at the company's figure as that release prints it (GAAP ${pg:.2f})",
            "restates_revenue": {str(fy - 1): round(s[3] / 1000, 3)}, "restates_revenue_note": f"{fp} net sales ${s[3]:,.0f}M as that release prints them"}
    PRINTS.append(r)
by = {p["quarter"]: p for p in [*BASE["prints"], *PRINTS]}

# ── the Q1 2018 print as the 10-Q of 2018-06-28 reports it: its figures differ from the release's, and the year-ago quarter is restated ──
Q1 = path("tenq", TENQ["Q1 2018"][1], "10-Q__*.rows.txt")
R8 = path("eightk", REVISED, "EX-99.1__*.rows.txt")
s, c, t = (rowre(Q1, x, width=2) for x in ("Net sales", "Cost of sales, exclusive of depreciation and amortization", "Income from continuing operations before income taxes"))
sg = [rowre(Q1, n, 0, 2) for n in SEGN]
assert (s, t) == ([3781.0, 3486.0], [421.0, 446.0]) and [sg[0][j] + sg[1][j] for j in (0, 1)] == s
sh = rowre(Q1, "Adjusted weighted average common shares outstanding", width=2)
assert sh[0] == by["Q1 2018"]["diluted_shares_m"]
quote(Q1, "As reported, continuing operations(1) | $421 | $87 | 20.7% | $328 | $1.31")
quote(Q1, "As reported, continuing operations | $446 | $110 | 24.7% | $331 | $1.28")
quote(Q1, "Adjusted, continuing operations, excluding certain charges | $459 | $111 | 24.2% | $342 | 1.36")
quote(Q1, "Adjusted, continuing operations, excluding certain charges | $472 | $119 | 25.2% | $348 | $1.34")
raw = {**by["Q1 2018"]["raw"], "rev_m": s[0], "rev_prior_m": s[1], "cos_m": c[0], "cos_prior_m": c[1], "pretax_m": t[0], "pretax_prior_m": t[1], "coat_m": s[0],
       "coat_prior_m": s[1]}
r1, r2 = rates(raw)
REVS = [{"published": pub("PP103"), "source": "PP103", "also": "PP104", "quarter": "Q1 2018", "fields": {
    "raw": raw, **r1, "seg_note": SEGNOTE([sg[0][0], sg[1][0], sg[0][1], sg[1][1]]) + " (the Q1 2018 10-Q's segment note)", **r2,
    "eps_q": 1.31, "eps_q_prior": 1.28,
    "eps_note": "GAAP diluted EPS from continuing operations $1.31 against $1.28; the company's adjusted $1.36 against $1.34 (shown only)",
    "note": "the figures of the 10-Q of 2018-06-28, not the release's ('" + quote(R8, "$328 million, or $1.31 per diluted share, a decrease of $19 million and $0.07, "
            "respectively, versus the results reported in the Company’s April 19, 2018 press release") + "'), against the year-ago quarter as restated; the pre-tax margin "
            "carries a $34M environmental charge"}}]
N8 = path("eightk", NONREL, "8-K__*.rows.txt")
NOTICES = [{"published": pub("PP101"), "source": "PP101", "doc": "8-K of 2018-05-10", "until_vintage": "amended",
            "text": "the FY2017 figures are as first published, although the company's 8-K of 2018-05-10 says its FY2017 statements 'should " +
                    quote(N8, "no longer be relied upon because of certain errors contained in those financial statements") + "'"}]

# ── the currency effect on each quarter's sales, from the release (the company's points; "nearly", "about" and "more than" are dropped) ──
F1, F2 = "Favorable foreign currency translation {} net sales by {}", "Unfavorable foreign currency translation impacted net sales by {}"
EFFECT = [("Q4 2017", 3.0, F1.format("improved", "more than 3 percent, or about $115 million")),
          ("Q1 2018", 6.0, F1.format("improved", "nearly 6 percent, or about $205 million")),
          ("Q2 2018", 2.0, F1.format("improved", "more than 2 percent, or about $93 million")),
          ("Q3 2018", -2.0, F2.format("more than 2 percent, or $83 million")),
          ("Q4 2018", -3.0, F2.format("approximately 3 percent, or about $110 million")),
          ("Q1 2019", -4.0, F2.format("more than 4 percent, or about $165 million")),
          ("Q2 2019", -3.0, F2.format("more than 3%, or about $130 million")),
          ("Q3 2019", -2.0, F2.format("approximately 2%, or about $80 million")),
          ("Q4 2019", -1.0, F2.format("approximately 1%, or about $30 million")),
          ("Q1 2020", -2.0, F2.format("more than 2%, or about $75 million")),
          ("Q2 2020", -3.0, F2.format("more than 3%, or about $135 million")),
          ("Q4 2020", 1.5, F1.format("impacted", "about 1.5%, or about $60 million")),
          ("Q1 2021", 3.0, F1.format("impacted", "more than 3%, or about $110 million")),
          ("Q2 2021", 6.0, F1.format("impacted", "about 6%, or about $185 million")),
          ("Q3 2021", 2.0, "favorable foreign currency translation (+2%)")]
FX = []
for q, x, sq in EFFECT:
    FX.append({"quarter": q, "published": pub(RSID[q]), "source": RSID[q], "total_pct": by[q]["sales_pct"], "fx_pct": x,
               "lc_pct": round(by[q]["sales_pct"] - x + 0.0, 1), "note": f"'{quote(RP[q], sq)}'", "doc": "the release states"})
    m = re.search(r"\$(\d+) million$", sq)
    if m:                          # the dollar figure agrees with the points to one
        assert abs(int(m.group(1)) / by[q]["raw"]["rev_prior_m"] * 100 - abs(x)) < 1.0, q
QP = {q: path("tenq", v[1], "10-Q__*.rows.txt") for q, v in TENQ.items()}
QP.update({q: path("tenq", acc, "10-Q__*.rows.txt") for q, acc in OTHERQ.items()})
for q, x in {"Q1 2018": "Favorable foreign currency translation (+6%)", "Q2 2018": "Favorable foreign currency translation (+2%)",
             "Q3 2018": "Unfavorable foreign currency translation (-2%)", "Q1 2019": "Unfavorable foreign currency translation (-4%)",
             "Q2 2019": "Unfavorable foreign currency translation (-3%)", "Q3 2019": "Unfavorable foreign currency translation (-2%)",
             "Q1 2020": "Unfavorable foreign currency translation (-2%)", "Q2 2020": "Unfavorable foreign currency translation (-3%)",
             "Q1 2021": "Favorable foreign currency translation (3%)", "Q2 2021": "Favorable foreign currency translation (+6%)",
             "Q3 2021": "Favorable foreign currency translation (+2%)"}.items():
    quote(QP[q], x)                # the 10-Qs' points are the releases'
WORDS = [{"quarter": "Q3 2020", "published": pub("PP121"), "source": "PP121", "doc": "the release",
          "words": f"'{rq('Q3 2020', 'the year-over-year impact from foreign currency translation was minimal')}'"}]

# ── guidance for a fiscal year (the first in this sheet), and what it says of the next quarter ─────────────────────────────────────
# rev_lc: net sales growth in constant currencies (method r2's local-currency guide); q_sales: the next quarter's net sales growth as
# published; eps_guide: a range in dollars on the company's adjusted basis; eps_words: EPS growth excluding currency (the PEP rule: no dollar
# figure); eps_exam: ranges that also leave out amortization of acquired intangibles, which recurs (shown only); rev_words: a range restated in
# words; volume: sales volumes alone, a component of sales (shown only); withdrawn: voids what was given earlier for the year
CCY = "excluding currency translation impacts"
P20, V20, C21 = (path("eightk", x, "EX-99__*.rows.txt") for x in (PRE20, VOL20, CUT21))
GUIDES = [
    {"source": "PP109", "doc": "Q4 2018 release, exhibit 99.2", "fy": 2019, "rev_lc": [3.0, 5.0],
     "rev_quote": quote(RG, "Sales growth of 3 to 5 percent in constant currencies including recently announced acquisitions"),
     "eps_words": quote(RG, f"Adjusted earnings per share growth, {CCY}, of 7 to 10 percent")},
    {"source": "PP111", "doc": "Q1 2019 release", "fy": 2019, "rev_lc": [3.0, 5.0],
     "rev_quote": rq("Q1 2019", "full-year sales growth of 3 to 5 percent"),
     "eps_words": rq("Q1 2019", f"adjusted earnings-per-share growth of 7 to 10 percent, both {CCY}")},
    {"source": "PP112", "doc": "Q2 2019 release", "fy": 2019, "rev_words": rq("Q2 2019", "full-year sales growth of a low-single-digit percentage"),
     "eps_words": rq("Q2 2019", "full year 2019 adjusted earnings-per-share growth of 7% to 10%")},
    {"source": "PP113", "doc": "Q3 2019 release", "fy": 2019, "eps_guide": [6.17, 6.27],
     "eps_quote": rq("Q3 2019", "2019 full-year adjusted earnings per diluted share to be in the range of $6.17 to $6.27"),
     "rev_words": rq("Q3 2019", "full-year sales growth of a low-single-digit percentage")},
    {"source": "PP115", "doc": "Q4 2019 release", "fy": 2020, "rev_lc": [1.0, 3.0],
     "rev_quote": rq("Q4 2019", "Sales growth of 1 to 3 percent in constant currencies, including recently announced acquisitions"),
     "eps_words": rq("Q4 2019", f"Adjusted earnings per share growth of 4% to 9%, {CCY}")},
    {"source": "PP117", "doc": "Q1 2020 release", "fy": 2020,
     "withdrawn": rq("Q1 2020", "the company is withdrawing all of its previously communicated full year sales and earnings guidance"),
     "volume": {"quarter": "Q2 2020", "range": [-35.0, -30.0], "words": rq("Q1 2020", "second quarter aggregate sales volumes will be down 30% to 35%")}},
    {"source": "PP118", "doc": "Q2 2020 release", "fy": 2020,
     "volume": {"quarter": "Q3 2020", "range": [-15.0, -8.0], "words": rq("Q2 2020", "Third quarter aggregate sales volumes are anticipated to be down 8% to 15%")}},
    {"source": "PP119", "doc": "8-K of 2020-08-11", "fy": 2020,
     "volume": {"quarter": "Q3 2020", "range": [-11.0, -6.0], "words": quote(V20, "to be down 6% to 11%, excluding foreign currency translation")}},
    {"source": "PP120", "doc": "8-K of 2020-10-08", "fy": 2020,
     "volume": {"quarter": "Q3 2020", "range": [-5.0, -5.0], "words": quote(P20, "sales volumes versus the third quarter 2019 will be down about 5%")}},
    {"source": "PP121", "doc": "Q3 2020 release", "fy": 2020,
     "volume": {"quarter": "Q4 2020", "words": rq("Q3 2020", "Aggregate sales volumes are anticipated to be down a low-to-mid-single digit percentage")}},
    {"source": "PP123", "doc": "Q4 2020 release", "fy": 2021,
     "volume": {"quarter": "Q1 2021", "words": rq("Q4 2020", "Aggregate year-over-year sales volumes are anticipated to be flat to slightly higher")}},
    {"source": "PP125", "doc": "Q1 2021 release", "fy": 2021,
     "volume": {"quarter": "Q2 2021", "words": rq("Q1 2021", "Aggregate sequential net sales up a low-teen percentage when compared to the first quarter 2021")}},
    {"source": "PP126", "doc": "Q2 2021 release", "fy": 2021, "q_sales": {"quarter": "Q3 2021", "range": [21.0, 23.0],
                                                                       "quote": rq("Q2 2021", "Aggregate net sales, including acquisitions, up 21% to 23%")},
     "eps_exam": [7.40, 7.60], "eps_quote": rq("Q2 2021", "Full year adjusted earnings per diluted share between $7.40 and $7.60")},
    {"source": "PP127", "doc": "8-K of 2021-09-07", "fy": 2021,
     "withdrawn": quote(C21, "the company has elected to withdraw previously communicated financial guidance for the third quarter and full-year 2021")},
    {"source": "PP128", "doc": "Q3 2021 release", "fy": 2021, "eps_exam": [6.67, 6.73],
     "eps_quote": rq("Q3 2021", "Full-year adjusted earnings per diluted share of $6.67 to $6.73"),
     "volume": {"quarter": "Q4 2021", "range": [-10.0, -8.0], "words": rq("Q3 2021", "Aggregate net sales volumes down 8% to 10% on a year-over-year basis")}}]
GUIDES = [{"published": pub(g["source"]), **g} for g in GUIDES]
rq("Q4 2020", "Beginning in 2021, the company will report adjusted earnings per diluted share excluding amortization expense relating to intangible assets from completed "
              "acquisitions")
ONADJ, EXAM = "on the company's adjusted basis", "on the company's adjusted basis, without amortization of acquired intangibles"
P18 = path("eightk", PRE18, "EX-99__*.rows.txt")
CONT = "from continuing operations"
QG = [("Q3 2018", "PP106", "8-K of 2018-10-09", [1.47, 1.51], f"as reported {CONT}, $1.41-1.45 {ONADJ}", P18,
       "third quarter 2018 reported earnings per diluted share from continuing operations are expected to be in the range of $1.47 to $1.51"),
      ("Q4 2018", "PP106", "8-K of 2018-10-09", [1.03, 1.13], "basis not stated", P18,
       "We currently expect fourth quarter earnings per diluted share to be in the range of $1.03 to $1.13"),
      ("Q1 2019", "PP109", "Q4 2018 release", [1.18, 1.23], "basis not stated", RP["Q4 2018"],
       "we currently expect first quarter earnings per diluted share to be in the range of $1.18 to $1.23"),
      ("Q2 2019", "PP111", "Q1 2019 release", [1.76, 1.86], "basis not stated", RP["Q1 2019"],
       "We currently expect second quarter earnings per diluted share to be in the range of $1.76 to $1.86"),
      ("Q3 2019", "PP112", "Q2 2019 release", [1.57, 1.67], "basis not stated", RP["Q2 2019"],
       "We currently expect third quarter earnings per diluted share to be in the range of $1.57 to $1.67"),
      ("Q1 2020", "PP115", "Q4 2019 release", [1.32, 1.42], CONT, RP["Q4 2019"],
       "first quarter earnings per diluted share from continuing operations of $1.32 to $1.42"),
      ("Q3 2020", "PP120", "8-K of 2020-10-08", [1.90, 1.94], ONADJ, P20, "third quarter 2020 adjusted earnings per diluted share is expected to be between $1.90 and $1.94"),
      ("Q4 2020", "PP121", "Q3 2020 release", [1.50, 1.57], ONADJ, RP["Q3 2020"], "Adjusted earnings per diluted share are expected to be between $1.50 and $1.57"),
      ("Q1 2021", "PP123", "Q4 2020 release", [1.55, 1.61], EXAM, RP["Q4 2020"], "for the first quarter of 2021, is expected to be between $1.55 and $1.61"),
      ("Q2 2021", "PP125", "Q1 2021 release", [2.15, 2.20], EXAM, RP["Q1 2021"], "Second quarter adjusted earnings per diluted share between $2.15 and $2.20")]
QG = [{"fy": fyq(q)[0], "quarter": q, "published": pub(sid), "source": sid, "doc": doc, "q_eps": r, "basis": b, "quote": quote(p, x)} for q, sid, doc, r, b, p, x in QG]
rq("Q3 2018", "Our fourth quarter earnings per diluted share guidance remains in the range of $1.03 to $1.13")
DIV = []
for q, rate, x in (("Q3 2018", 0.48, "Dividends per common share | $0.48 | $0.45 | $1.38 | $1.25"), ("Q3 2019", 0.51, "Dividends per common share | $0.51 | $0.48 | $1.47 | $1.38"),
                   ("Q3 2020", 0.54, "Dividends per common share | $0.54 | $0.51 | $1.56 | $1.47"), ("Q3 2021", 0.59, "Dividends per common share | $0.59 | $0.54 | $1.67 | $1.56")):
    sid = TENQ[q][0]
    DIV.append({"published": pub(sid), "source": sid, "quarterly": rate, "note": f"${rate:.2f} a quarter: '{quote(QP[q], x)}' ({q} 10-Q, the first filing that states the rate)"})
    y0 = f"Q2 {q[3:]}"                       # the Q2 release and 10-Q before it do not print the new rate
    assert f"{rate:.2f}" not in " ".join(l for x in (RP[y0], QP[y0]) for l in text(x).split("\n") if "ividend" in l), q

# ── the extended sheet: the base, unchanged, and the 2018-2021 facts appended ────────────────────────────────────────────────────
DOC = ("2018-2021 (gen_ppg_2018.py, appended to the 2008-2017 sheet, every earlier fact unchanged): the sixteen earnings releases of Q4 2017 to Q3 2021, the "
       "FY2017-FY2020 10-Ks, the FY2017 10-K/A of 2018-06-28 with 2016 and 2017 restated (a vintage of its own), five 10-Qs and six other 8-Ks. The FY2017 10-K and the "
       "Q1 2018 release keep the figures as first published; 'print_revisions' holds Q1 2018 as the 10-Q of 2018-06-28 reports it and 'notices' the 8-K of 2018-05-10. "
       "Full years are at the company's figure without its listed one-offs from 2015, GAAP before. 'guides' holds the first fiscal-year guides: net sales growth in constant "
       "currencies for 2019 and 2020, an EPS range for 2019, the next quarter's net sales for Q3 2021, and two withdrawals (2020-04-28, 2021-09-07). The 2021 EPS ranges "
       f"leave out amortization, which recurs, and are shown only. Closes as traded are whole cents on every day of 2018-2021 and agree with {CHECKS} quarterly highs and lows "
       "of the 10-Ks.")
F = copy.deepcopy(BASE)
F["sources"] = {**F["sources"], **SRC}
for k, new in (("history_vintages", VINT), ("prints", PRINTS), ("fx_effects", FX), ("fx_words", WORDS), ("quarter_guides", QG), ("dividends", DIV), ("guides", GUIDES)):
    assert [x["published"] for x in new] == sorted(x["published"] for x in new), k
    F[k] = F[k] + new
F["print_revisions"], F["notices"] = REVS, NOTICES
F["one_off_tests"] = {**F["one_off_tests"], **TEST}
docs = {k: v for k, v in F.items() if k.startswith("_doc")}
F = {**docs, "_doc_2018_2021": DOC, **{k: v for k, v in F.items() if not k.startswith("_doc")}}
for k, v in BASE0.items():
    if k in LISTS:
        assert F[k][:len(v)] == v, k
    elif k in ("sources", "one_off_tests"):
        assert all(F[k][a] == b for a, b in v.items()), k
    else:
        assert F[k] == v, k
out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(D, "checklist_2018.json"), "w", encoding="utf-8") as fh:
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
    print(p["quarter"], p["published"], p["sales_pct"], p["gross_margin_bp"], p["pretax_margin_bp"], p["eps_q"], p["eps_q_prior"], p["diluted_shares_m"], p["release_time"][13:],
          p["eps_note"][-70:])
print({k: v for k, v in REVS[0]["fields"].items() if k not in ("note", "raw", "seg_note")})
print([(f["quarter"], f["lc_pct"]) for f in FX])
for v in VINT:
    print(v["published"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["groups"], v["fcf_b"], v["cash_b"], v["prev_fy_pretax_margin"], v["tax_rate"],
          v["cash_return_text"], v["dividend_annual"], v["sources"], v["eps_published"], v["shares_published"])
print([(d["published"], d["quarterly"]) for d in DIV])
