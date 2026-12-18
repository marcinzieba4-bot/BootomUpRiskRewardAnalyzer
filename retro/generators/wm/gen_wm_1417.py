#!/usr/bin/env python3
"""Extend retro/facts/WM.json with 2014-2017 (filings accepted 2013-12-01 to 2017-12-31), asserting that every earlier fact is unchanged.

Same discipline as gen_wm.py: each raw figure is read from its own labelled row of a named table (the row text is kept in the fact and
written to the verbatim checklist), every rate, margin and change is computed, and every quote is asserted present in its own filing
word for word. Only filings accepted on or before 2017-12-31 are read. The downloads (keep them outside the repo, e.g. the session
scratchpad):

    python3 retro/tools/edgar.py index 823768 <dir>
    python3 retro/tools/edgar.py fetch 823768 <dir> --from 2013-12-01 --to 2017-12-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q

    python3 -I retro/generators/wm/gen_wm_1417.py --filings <dir> [--facts-in <2008-2013 sheet>] [--out retro/facts/WM.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_wm_1417.json

--facts-in is the 2008-2013 sheet gen_wm.py and gen_wm_1013.py write (default: retro/facts/WM.json, which must then hold 2008-2013
only). What the batch reads and decides is in retro/README.md, "WM 2014-2017".
"""
import argparse
import copy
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
_ap.add_argument("--facts-in")
_ap.add_argument("--out")
_ap.add_argument("--checklist")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT = "2014-01-01", "2017-12-31"
CIK = 823768
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("WM")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "WM.json"), encoding="utf-8"))
assert all(s["published"] <= "2013-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2013 sheet"
f = copy.deepcopy(old)
CHECK = {}
TEXT = {}
norm = lambda s: re.sub(r"\s+", " ", s).strip()


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def lines(p):
    if p not in TEXT:
        TEXT[p] = open(p, encoding="utf-8", errors="replace").read().splitlines()
    return TEXT[p]


def joined(p):
    return norm(" ".join(lines(p)))


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    assert norm(s) in joined(p), (os.path.basename(p), s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def num(t):
    t = t.replace(",", "").replace("$", "").replace("%", "").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


NUMCELL = re.compile(r"^\(?-?\$?[\d,]+(\.\d+)?%?\)?%?$|^[—–-]$")
MARK = re.compile(r"^\([a-z]\)$")


def row(p, label, anchor=None, after=None, n=None, nth=0):
    """The nth row (from 0) of a converted HTML filing whose first cell matches `label`, at or after the first line matching `anchor`
    (and then `after`), whose other cells are numbers; returns (numbers, the row's text). The row goes to the checklist."""
    ls = lines(p)
    i = 0
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(ls)) if re.search(a, ls[k]))
    seen = 0
    for k in range(i, len(ls)):
        cells = [c.strip() for c in ls[k].split("|")]
        cells = cells[:1] + [c for c in cells[1:] if not MARK.match(c)]      # (WM 2014-2017) footnote marks ('(d)') skipped
        if re.fullmatch(label, cells[0]) and len(cells) > 1 and all(NUMCELL.match(c) for c in cells[1:] if c):
            vals = [num(c) for c in cells[1:] if c]
            if n is None or len(vals) == n:
                if seen == nth:
                    CHECK.setdefault(p, []).append(ls[k])
                    return vals, ls[k]
                seen += 1
    raise AssertionError((os.path.basename(p), label, anchor, after))


def lead(p, label, anchor):
    """The first row whose first cell matches `label` after `anchor`; returns its first two cells after the label (the current
    period's amount and percentage, as printed) and the row's text. Later cells may carry footnote marks ('%(b)')."""
    ls = lines(p)
    i = next(k for k in range(len(ls)) if re.search(anchor, ls[k]))
    for k in range(i, len(ls)):
        cells = [c.strip() for c in ls[k].split("|")]
        if re.fullmatch(label, cells[0]) and len(cells) >= 3 and NUMCELL.match(cells[1]) and re.fullmatch(r"-?[\d.]+%", cells[2]):
            CHECK.setdefault(p, []).append(ls[k])
            return num(cells[1]), float(cells[2].rstrip("%")), ls[k]
    raise AssertionError((os.path.basename(p), label, anchor))


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
    if (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    elif (t.hour, t.minute) < (16, 0):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    assert START <= day <= CUT, (acc, day)
    return day, when


SOURCES = {}


def src(sid, acc, title, supports):
    day, when = pub(acc)
    assert sid not in old["sources"]
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct1 = lambda a, b: round((b / a - 1) * 100, 1) + 0.0
g1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
half_up1 = lambda x: math.floor(round(x * 10, 9) + 0.5) / 10

# ── the filings ──────────────────────────────────────────────────────────────────────────────────────────────────────────────────
REL = {"Q4 2013": "0001193125-14-056259", "Q1 2014": "0001193125-14-155876", "Q2 2014": "0001193125-14-283565",
       "Q3 2014": "0001193125-14-386049", "Q4 2014": "0000950123-15-002332", "Q1 2015": "0001193125-15-154475",
       "Q2 2015": "0001193125-15-260556", "Q3 2015": "0001193125-15-354025", "Q4 2015": "0001193125-16-467730",
       "Q1 2016": "0001193125-16-561102", "Q2 2016": "0001193125-16-659160", "Q3 2016": "0001193125-16-747271",
       "Q4 2016": "0001193125-17-045917", "Q1 2017": "0001193125-17-137971", "Q2 2017": "0001104659-17-046944",
       "Q3 2017": "0001104659-17-063876"}
TENK = {"F2013": "0001193125-14-056656", "F2014": "0000950123-15-002550", "F2015": "0001193125-16-467957",
        "F2016": "0001193125-17-046480"}
# the Q4 2014 release is the 8-K's exhibit 'EX-99' (no '.1'); the Q2 2014 8-K's exhibit 99.2 is the Wheelabrator sale release
R = {q: path(a, ("EX-99__*.rows.txt" if q == "Q4 2014" else "EX-99.1__*.rows.txt")) for q, a in REL.items()}
D = {k: path(a, "10-K__*.rows.txt") for k, a in TENK.items()}
# the source ids, in order of publication (WM41 on; WM1-WM40 are the 2008-2013 sheet's)
SID = {}
n = 41
for key, acc in sorted(list(REL.items()) + list(TENK.items()), key=lambda kv: ROWS[kv[1]][1]):
    SID[key] = f"WM{n}"
    n += 1
for k in TENK:
    fy = int(k[1:])
    src(SID[k], TENK[k], f"Waste Management FY{fy} 10-K", f"history vintage FY{fy} (Item 6: operating revenues and diluted EPS; the "
        "earnings per share note: diluted shares; the statements: margins, tax rate, cash flows; Item 1: revenues by line of "
        "business); the 'why'; the dividend the Board expects")
I6 = r"^Statement of Operations Data:$"

# ── the 10-K vintages: Item 6 (five years of operating revenues and GAAP diluted EPS), the EPS note (three years of diluted shares) ──
ITEM6 = {}
for k in TENK:
    fy = int(k[1:])
    rv, _ = row(D[k], r"Operating revenues", I6, n=5)
    ep, _ = row(D[k], r"Diluted earnings per common share", I6, n=5)
    sh, _ = row(D[k], r"(Weighted average )?[Dd]iluted common shares outstanding", r"^Weighted average basic common shares outstanding \|",
                n=3)
    ITEM6[fy] = {"rev": dict(zip(range(fy, fy - 5, -1), rv)), "eps": dict(zip(range(fy, fy - 5, -1), ep)),
                 "sh": dict(zip(range(fy, fy - 3, -1), sh))}
assert ITEM6[2013]["eps"] == {2013: 0.21, 2012: 1.76, 2011: 2.04, 2010: 1.98, 2009: 2.01}, ITEM6[2013]["eps"]
assert ITEM6[2016]["eps"] == {2016: 2.65, 2015: 1.65, 2014: 2.79, 2013: 0.21, 2012: 1.76}, ITEM6[2016]["eps"]
# every year the 2008-2013 vintages hold agrees with the later 10-Ks (no restatement of EPS, revenues or shares in 2014-2017)
v12 = old["history_vintages"][-1]
for fy in ITEM6:
    for y, r in ITEM6[fy]["rev"].items():
        if str(y) in v12["revenue_usd_b"]:
            assert round(r / 1000, 6) == v12["revenue_usd_b"][str(y)], (fy, y, r)
    for y, s_ in ITEM6[fy]["sh"].items():
        if str(y) in v12["diluted_shares_m"]:
            assert s_ == v12["diluted_shares_m"][str(y)], (fy, y, s_)
    for y, e in ITEM6[fy]["eps"].items():
        if y <= 2012:          # the GAAP figures the 2010-2013 batch read from the same Item 6 rows
            assert e == {2009: 2.01, 2010: 1.98, 2011: 2.04, 2012: 1.76}[y], (fy, y, e)
for fy in (2014, 2015, 2016):   # each later 10-K repeats the earlier years as first reported
    for y in ITEM6[fy]["eps"]:
        if y in ITEM6.get(fy - 1, {}).get("eps", {}):
            assert ITEM6[fy]["eps"][y] == ITEM6[fy - 1]["eps"][y] and ITEM6[fy]["rev"][y] == ITEM6[fy - 1]["rev"][y], (fy, y)

# ── the company's full-year EPS excluding only one-offs ('Adjusted net income and diluted EPS', the 2008-2013 releases' 'Net income and
# Diluted EPS, as adjusted'; the ACN rule): FY2013-FY2016 from each Q4 release; each adjustment a listed item (the PEP 2008 core rule:
# no standing line removing a recurring cost). The Q4 2015 release also prints a 'Further Adjusted' figure that removes the
# earnings of the businesses divested in 2014 (FY2014 $2.30): that removes recurring operating earnings, not a one-off, so it is unused ──
ADJ = {}
ADJ_ROWS = {}
for q, fy, want, gaap in (("Q4 2013", 2013, 2.15, 0.21), ("Q4 2014", 2014, 2.48, 2.79), ("Q4 2015", 2015, 2.61, 1.65),
                          ("Q4 2016", 2016, 2.91, 2.65)):
    a, ta = row(R[q], r"Adjusted [Nn]et [Ii]ncome and [Dd]iluted EPS", r"^Year Ended")
    g, tg = row(R[q], r"Net [Ii]ncome and [Dd]iluted EPS, as reported", r"^Year Ended")
    assert (a[1], g[1]) == (want, gaap) and g[1] == ITEM6[fy]["eps"][fy], (q, a, g)
    ADJ[fy] = a[1]
    ADJ_ROWS[fy] = [ta, tg]
FURTHER, _ = row(R["Q4 2015"], r"Further Adjusted Net Income and Diluted EPS", r"^Year Ended")
assert FURTHER[3] == 2.30, FURTHER
ADJ_ITEMS = {2013: [r"Asset impairments \(b\)", r"Restructuring", r"Partial withdrawal from multiemployer pension plan"],
             2014: [r"Sales of businesses, net", r"Asset impairments \(b\)", r"Restructuring", r"Legal reserves",
                    r"Partial withdrawal from multiemployer pension plan"],
             2015: [r"Loss on early debt extinguishment", r"Asset impairments and unusual items \(b\)",
                    r"Partial withdrawal from multiemployer pension plan", r"Restructuring"],
             2016: [r"Expense from divestitures, asset impairments and unusual items and restructuring \(b\)"]}
for fy, labs in ADJ_ITEMS.items():
    q = f"Q4 {fy}"
    for lab in labs:
        row(R[q], lab, r"^Year Ended")
ADJ_TEXT = {2013: "FY2013 $2.15, GAAP $0.21, without asset impairments (the waste-to-energy goodwill, post-collection facilities and "
                  "investments: $896M after tax), restructuring and a partial withdrawal from a multiemployer pension plan, the Q4 2013 "
                  "release",
            2014: "FY2014 $2.48, GAAP $2.79, without the sales of businesses (the Wheelabrator gain), asset impairments (oil and gas "
                  "producing properties and waste diversion technology), restructuring, legal reserves and a partial withdrawal from a "
                  "multiemployer pension plan, the Q4 2014 release",
            2015: "FY2015 $2.61, GAAP $1.65, without the loss on early debt extinguishment (the 2015 tender offer), asset impairments and "
                  "unusual items, a partial withdrawal from a multiemployer pension plan and restructuring, the Q4 2015 release (whose "
                  "'Further Adjusted' FY2014 $2.30 also removes the earnings of the businesses divested in 2014, which recur until each "
                  "sale: unused)",
            2016: "FY2016 $2.91, GAAP $2.65, without expense from divestitures, asset impairments and unusual items and restructuring, the "
                  "Q4 2016 release"}
# the earlier years' texts, as the 2010-2013 vintages state them, one per year
_inner = re.search(r"\('Net income and Diluted EPS, as adjusted': (.*?); the ACN rule\)", v12["normalization"]).group(1)
OLD_TEXT = dict((int(t[2:6]), t) for t in re.split(r"; (?=FY20\d\d \$)", _inner))
assert sorted(OLD_TEXT) == list(range(2006, 2013)), sorted(OLD_TEXT)
X05 = re.search(r"'(The settlement of tax audits during 2005[^']*)'", v12["normalization"]).group(1)


def normalization(last, first):
    texts = {**OLD_TEXT, **ADJ_TEXT}
    adj = "; ".join(texts[y] for y in sorted(texts) if first <= y <= last)
    gaap = ""
    if first <= 2005:
        gaap = ((f"; {first}-2005" if first < 2005 else "; 2005") + " GAAP, as no filing prints a full year without its items (FY2005's "
                "$2.09 keeps its $398M of tax audit settlements, '" + X05 + "', under the mirror of the AAPL FY2002 test)")
    return ("diluted EPS before accounting changes, each year from the latest filing that reports it, at the company's figure excluding "
            "only one-offs where a filing on the same basis prints the year ('Net income and Diluted EPS, as adjusted', from the Q4 2013 "
            "release 'Adjusted net income and diluted EPS': " + adj + "; the ACN rule)" + gaap + "; the ten fiscal years to the latest one")


def ann(k, label, anchor=r"(?i)^CONSOLIDATED STATEMENTS OF OPERATIONS$", n=3):
    return row(D[k], label, anchor, n=n)


def vintage_stats(k):
    rv, _ = ann(k, r"(Total )?[Oo]perating revenues")
    oi, _ = ann(k, r"Income from operations")
    pti, _ = ann(k, r"Income before income taxes")
    tax, _ = ann(k, r"Provision for income taxes")
    cfa = r"(?i)^CONSOLIDATED STATEMENTS OF CASH FLOWS$"
    cfo, _ = row(D[k], r"Net cash provided by operating activities", cfa, n=3)
    cx, _ = row(D[k], r"Capital expenditures", cfa, n=3)
    rp, _ = row(D[k], r"Common stock repurchases?( program)?", cfa, n=3)
    assert rv[0] == ITEM6[int(k[1:])]["rev"][int(k[1:])], k
    return {"rev": rv, "oi": oi, "pti": pti, "tax": tax, "cfo": cfo, "capex": [abs(x) for x in cx], "repurchase": [abs(x) for x in rp]}


def groups(k):
    """Gross revenues by line of business (Item 1's table; intercompany eliminations left out), the last year and the one before; a line
    with no revenue in the last year (Wheelabrator, sold in December 2014) is left out."""
    ls = lines(D[k])
    i = next(j for j, l in enumerate(ls) if re.match(r"The services we (currently )?provide include collection", l))
    i = next(j for j in range(i, len(ls)) if ls[j].startswith("Collection |"))
    out = []
    for l in ls[i:]:
        cells = [c.strip() for c in l.split("|")]
        if cells[0] in ("Intercompany", "Total"):
            break
        v = [num(c) for c in cells[1:]]
        assert len(v) == 3, l
        CHECK.setdefault(D[k], []).append(l)
        if v[0] == 0:
            continue
        out.append([cells[0], round(v[0] / 1000, 3), pct1(v[1], v[0])])
    want = ["Collection", "Landfill", "Transfer", "Wheelabrator", "Recycling", "Other"] if k in ("F2013", "F2014") else \
        ["Collection", "Landfill", "Transfer", "Recycling", "Other"]
    assert [g[0] for g in out] == want, (k, out)
    return out


LEAD = "We are North America’s leading provider of comprehensive waste management environmental services"
WEAK = ("A weak economy generally results in decreased consumer spending and decreases in volumes of waste generated, which decreases our "
        "revenues.")
# ENERGY_TRANSITION (live 2015-12-12, scoped to oil, gas and coal reserves and refining): each 10-K's own words on the oil and gas
# producing properties it holds, and its greenhouse gas risk factor heading (the NEE rule: on the watch list, company-acknowledged, text
# only; retro/README.md, "WM 2014-2017")
RESERVES = {"F2013": "In addition, we have made investments that involve the acquisition and development of interests in oil and gas "
                     "producing properties.",
            "F2014": "the results of investments that we are making in expanded service offerings, such as portable self-storage and "
                     "fluorescent lamp recycling, and in oil and gas producing properties",
            "F2015": "the results of investments that we are making in expanded service offerings, such as portable self-storage, long "
                     "distance moving services, and fluorescent lamp recycling, and in oil and gas producing properties",
            "F2016": "In addition, we hold interests in oil and gas producing properties."}
GHG = ("The adoption of climate change legislation or regulations restricting emissions of “greenhouse gases” could increase our costs "
       "to operate.")


def why(k):
    lo = joined(D[k]).lower()
    assert "cyclical" not in lo, (k, "a 10-K that calls the business cyclical")   # DURABLE (the MU rule)
    for w in ("cloud", "e-commerce", "ecommerce", "amazon", "streaming", "cord-cutting"):
        assert w not in lo, (k, w, "a 10-K that names a live theme's subject: decide its reading first")
    q = [quote(D[k], s) for s in (LEAD, WEAK)]
    return " ".join(f"'{x}'" for x in q) + (f" (the FY{k[1:]} 10-K's own words; no WM 10-K of FY2006-FY{k[1:]} calls the business "
                                            "cyclical, so DURABLE, the MU rule)")


DIV10K = {"F2013": ("In February 2014, we announced that our Board of Directors expects to increase the quarterly dividend from $0.365 "
                    "to $0.375 per share for dividends declared in 2014, which is a 2.7% increase from the quarterly dividends we "
                    "declared in 2013.", 0.375),
          "F2014": ("In February 2015, we announced that our Board of Directors expects to increase the quarterly dividend from $0.375 "
                    "to $0.385 per share for dividends declared in 2015, which is a 2.7% increase from the quarterly dividends we "
                    "declared in 2014.", 0.385),
          "F2015": ("In December 2015, we announced that our Board of Directors expects to increase the quarterly dividend from $0.385 "
                    "to $0.41 per share for dividends declared in 2016, which is a 6.5% increase from the quarterly dividends we "
                    "declared in 2015.", 0.41),
          "F2016": ("In December 2016, we announced that our Board of Directors expects to increase the quarterly dividend from $0.41 "
                    "to $0.425 per share for dividends declared in 2017, which is a 3.7% increase from the quarterly dividends we "
                    "declared in 2016.", 0.425)}
SOLD = {"F2014": "Prior to the sale of our Wheelabrator business in December 2014, we provided waste-to-energy services and managed "
                 "waste-to-energy facilities and independent power production plants.",
        "F2015": "In addition to the divestiture of our Wheelabrator business, we also divested our Puerto Rico operations as well as "
                 "certain landfill and collection operations in our Eastern Canada Area in 2014.",
        "F2016": "Our Wheelabrator business, divested in December 2014, provides waste-to-energy services and manages waste-to-energy "
                 "facilities and independent power production plants."}
LINE_AFTER = ("solid waste collection, transfer, landfill disposal and recycling, in the United States and Canada (the Wheelabrator "
              "waste-to-energy business and the Puerto Rico operations were sold in 2014)")

V = []
eps, eps_src = dict((int(y), v) for y, v in v12["eps_normalized"].items()), dict((int(y), s) for y, s in v12["eps_sources"].items())
rev, rev_src = dict((int(y), v) for y, v in v12["revenue_usd_b"].items()), dict((int(y), s) for y, s in v12["revenue_sources"].items())
sh, sh_src = dict((int(y), v) for y, v in v12["diluted_shares_m"].items()), dict((int(y), s) for y, s in v12["shares_sources"].items())
for k in TENK:
    fy = int(k[1:])
    for y, r in ITEM6[fy]["rev"].items():
        rev[y], rev_src[y] = round(r / 1000, 6), SID[k]
    for y, s_ in ITEM6[fy]["sh"].items():
        sh[y], sh_src[y] = s_, SID[k]
    for y in ADJ:                                         # the company's figures in every vintage that holds the year
        if y <= fy:
            eps[y], eps_src[y] = ADJ[y], SID[f"Q4 {y}"]
    keep = lambda d: {str(y): d[y] for y in sorted(d) if fy - 10 < y <= fy}        # the ten fiscal years to the latest one
    first = min(int(y) for y in keep(eps))
    st = vintage_stats(k)
    m = lambda a, b: round(a / b * 100 + 0.0, 2)
    dq, dqq = DIV10K[k]
    srcs = {SID[k]} | set(keep(eps_src).values()) | set(keep(rev_src).values()) | set(keep(sh_src).values())
    line = v12["business_line"] if k == "F2013" else LINE_AFTER
    rec = {
        "published": SOURCES[SID[k]]["published"], "sources": sorted(srcs, key=lambda s: -int(s[2:])),
        "company": "Waste Management, Inc.", "exchange": "NYSE", "symbol": "WM",
        "business_line": line,
        "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {y: f"{y}-12-31" for y in keep(eps)},
        "eps_normalized": keep(eps), "eps_sources": keep(eps_src),
        "eps_excluded": {}, "eps_first_excluded": {},
        "revenue_usd_b": keep(rev), "revenue_sources": keep(rev_src),
        "diluted_shares_m": keep(sh), "shares_sources": keep(sh_src),
        "shares_note": v12["shares_note"],
        "normalization": normalization(fy, first), "pe_window_start": v12["pe_window_start"],
        "prev_fy_op_margin": m(st["oi"][0], st["rev"][0]),
        "prev_fy_op_margin_note": (f"FY{fy % 100:02d} income from operations ${st['oi'][0]:,.0f}M / operating revenues "
                                   f"${st['rev'][0]:,.0f}M (FY{fy} 10-K), the operating margin"),
        "check_pretax_margin": m(st["pti"][0], st["rev"][0]),
        "check_pretax_note": f"FY{fy % 100:02d} income before income taxes ${st['pti'][0]:,.0f}M / operating revenues ${st['rev'][0]:,.0f}M (FY{fy} 10-K)",
        "tax_rate": round(st["tax"][0] / st["pti"][0], 4),
        "tax_note": f"FY{fy % 100:02d} provision for income taxes ${st['tax'][0]:,.0f}M / income before income taxes ${st['pti'][0]:,.0f}M (FY{fy} 10-K)",
        "prev_fy_sales_growth": pct1(st["rev"][1], st["rev"][0]),
        "dividend_annual": round(dqq * 4, 2),
        "dividend_note": f"${dqq:.3f} a quarter, ${dqq * 4:.2f} a year: '" + quote(D[k], dq) + f"' (FY{fy} 10-K)",
        "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((st["cfo"][0] - st["capex"][0]) / 1000, 3),
        "fcf_note": (f"net cash provided by operating activities ${st['cfo'][0]:,.0f}M less capital expenditures ${st['capex'][0]:,.0f}M "
                     f"(FY{fy} 10-K)"),
        "cash_return_text": f"common stock repurchases ${st['repurchase'][0]:,.0f}M in {fy} (FY{fy} 10-K's statement of cash flows)",
        "groups": groups(k),
        "groups_basis": f"FY{fy % 100:02d} gross revenues by line of business (FY{fy} 10-K, Item 1; intercompany eliminations left out)",
        "margin_signal_name": v12["margin_signal_name"],
        "kind": "DURABLE", "kind_text": v12["kind_text"],
        "why": why(k),
        "reserves_quote": quote(D[k], RESERVES[k]), "ghg_quote": quote(D[k], GHG),
    }
    if k in SOLD:
        rec["business_line_note"] = quote(D[k], SOLD[k]) + f" (FY{fy} 10-K)"
    V.append(rec)
assert V[-1]["eps_normalized"] == {"2007": 2.07, "2008": 2.22, "2009": 2.0, "2010": 2.09, "2011": 2.14, "2012": 2.08, "2013": 2.15,
                                   "2014": 2.48, "2015": 2.61, "2016": 2.91}, V[-1]["eps_normalized"]
assert V[0]["eps_normalized"]["2004"] == 1.6 and "2003" not in V[0]["eps_normalized"]

# ── the quarterly prints: the earnings releases (8-K exhibit 99.1), each figure against the year-ago quarter as the release shows it ──
PR = []
NEXT = {1: "Q2 print (late July)", 2: "Q3 print (late October)", 3: "Q4 and full-year print (mid-February)",
        4: "Q1 print (late April)"}
QA = r"^Quarters Ended (March 31|June 30|September 30|December 31),$"
RT_ANCHOR = r"^Analysis of Change in Year Over Year Revenues"


def div_row(p):
    """The revenue table's 'Divestitures' row: (amount, the current period's percentage cell as printed, the row's text)."""
    ls = lines(p)
    i = next(k for k in range(len(ls)) if re.search(RT_ANCHOR, ls[k]))
    for k in range(i, len(ls)):
        cells = [c.strip() for c in ls[k].split("|")]
        if cells[0] == "Divestitures":
            CHECK.setdefault(p, []).append(ls[k])
            return num(cells[1]), cells[2], ls[k]
    raise AssertionError((os.path.basename(p), "Divestitures"))


def prt(quarter, fy, q, release):
    acc, p, sid = REL[quarter], R[quarter], SID[quarter]
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": f"Waste Management {quarter} results (8-K exhibit 99.1)",
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt",
                    "supports": f"{quarter}: operating revenues, income from operations, income before income taxes, diluted EPS, diluted "
                                "shares, the collection and disposal yield and the volume change"}
    assert "before the open" in when, (quarter, when)
    rv, t_rv = row(p, r"Operating revenues", QA, n=2)
    oi, t_oi = row(p, r"Income( \(loss\))? from operations", QA, n=2)
    pti, t_pt = row(p, r"Income( \(loss\))? before income taxes", QA, n=2)
    eps, t_e = row(p, r"Diluted earnings( \(loss\))? per common share", QA, n=2)
    shr, t_s = row(p, r"Diluted common shares outstanding", QA, n=2)
    cash, t_c = row(p, r"Cash and cash equivalents", r"(?i)Balance Sheets")
    vamt, vol, t_v = lead(p, r"Volume", RT_ANCHOR)
    # the company's 'As a % of Total Company' base: the year-ago quarter's revenues, less the divested businesses' revenues where the
    # release prints their percentage as '*' ("Percentage change does not provide a meaningful comparison": Q1-Q4 2015, after the
    # Wheelabrator sale). The volume is published on that base; the yield is derived on the same base (retro/README.md, "WM 2014-2017")
    dv = div_row(p)
    base = rv[1] + dv[0] if dv[1] == "*" else rv[1]
    assert half_up1(vamt / base * 100) == vol or abs(vamt / base * 100 - vol) < 0.06, (quarter, vamt, vol, base)
    camt, crel, t_y = lead(p, r"Collection and disposal", r"^\(i\) Average yield$")
    yld = half_up1(camt / base * 100)
    mg = lambda x, r: round(x / r * 100 + 0.0, 2)
    fmt = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": release, "release_time": when,
         "raw": {"rev_m": rv[0], "rev_prior_m": rv[1], "oi_m": oi[0], "oi_prior_m": oi[1], "pti_m": pti[0], "pti_prior_m": pti[1],
                 "eps_q": eps[0], "eps_q_prior": eps[1], "dil_sh_m": shr[0], "yield_pct": yld, "vol_pct": vol,
                 "cd_yield_m": camt, "cd_yield_related_pct": crel},
         "rows": {"revenues": t_rv, "operating_income": t_oi, "pretax": t_pt, "eps": t_e, "shares": t_s, "cash": t_c,
                  "yield": t_y, "volume": t_v}}
    if base != rv[1]:
        d["raw"]["yield_base_m"] = base
        d["raw"]["divested_m"] = -dv[0]
        d["rows"]["divestitures"] = dv[2]
    r = d["raw"]
    d.update({"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": g1(r["rev_prior_m"], r["rev_m"]),
              "yield_pct": yld, "vol_pct": vol,
              "opm": mg(r["oi_m"], r["rev_m"]), "opm_bp": round((mg(r["oi_m"], r["rev_m"]) - mg(r["oi_prior_m"], r["rev_prior_m"])) * 100, 1),
              "ptm": mg(r["pti_m"], r["rev_m"]),
              "ptm_bp": round((mg(r["pti_m"], r["rev_m"]) - mg(r["pti_prior_m"], r["rev_prior_m"])) * 100, 1),
              "eps_q": r["eps_q"], "eps_q_prior": r["eps_q_prior"], "diluted_shares_m": r["dil_sh_m"],
              "sales_note": f"operating revenues ${r['rev_m']:,.0f}M vs ${r['rev_prior_m']:,.0f}M a year earlier",
              "yield_note": (f"internal revenue growth from yield on collection and disposal {yld:+.1f}% of total company revenues (the "
                             f"line's ${camt:,.0f}M over the year-ago quarter's ${rv[1]:,.0f}M"
                             + (f" less the ${-dv[0]:,.0f}M of divested businesses' revenues, the base of the release's total company "
                                "column" if base != rv[1] else "")
                             + f"; the release prints it as {crel:.1f}% of the related business revenues, its headline)"),
              "vol_note": (f"internal revenue growth from volume {vol:+.1f}% (the revenue table, total company"
                           + (", on the year-ago revenues less divestitures" if base != rv[1] else "") + ")"),
              "margin_note": f"income from operations ${r['oi_m']:,.0f}M, income before income taxes ${r['pti_m']:,.0f}M",
              "eps_note": f"diluted {fmt(r['eps_q'])} vs {fmt(r['eps_q_prior'])} (GAAP)",
              "cash_note": f"cash and cash equivalents ${cash[0]:,.0f}M at the quarter's end",
              "next_print": NEXT[q], "source_title": SOURCES[sid]["title"]})
    PR.append(d)
    return d


for quarter, rel in (("Q4 2013", "Feb 18"), ("Q1 2014", "Apr 24"), ("Q2 2014", "Jul 29"), ("Q3 2014", "Oct 29"), ("Q4 2014", "Feb 17"),
                     ("Q1 2015", "Apr 29"), ("Q2 2015", "Jul 23"), ("Q3 2015", "Oct 27"), ("Q4 2015", "Feb 18"), ("Q1 2016", "Apr 28"),
                     ("Q2 2016", "Jul 27"), ("Q3 2016", "Oct 26"), ("Q4 2016", "Feb 16"), ("Q1 2017", "Apr 26"), ("Q2 2017", "Jul 26"),
                     ("Q3 2017", "Oct 26")):
    qn, y = int(quarter[1]), int(quarter[3:])
    prt(quarter, y, qn, rel)
# each print's year-ago quarter agrees with the print the sheet already holds for that quarter (no recast of a print in 2014-2017)
allp = {p["quarter"]: p for p in old["prints"] + PR}
for p in PR:
    ya = allp.get(f"Q{p['q']} {p['fy'] - 1}")
    if ya:
        assert (ya["raw"]["rev_m"], ya["raw"]["eps_q"]) == (p["raw"]["rev_prior_m"], p["raw"]["eps_q_prior"]), (p["quarter"], "recast")

# a Q4 print's full year (the release's annual statements and its adjusted EPS) extends the history until the 10-K (the ACN rollover
# rule); in 2014-2017 each 10-K is public by the first weekly date after its Q4 release, so these are inert on the built dates
YA = r"^(Years|Twelve Months) Ended December 31,$"   # (the Q4 2014 release: 'Twelve Months Ended')


def fy_actual(quarter, fy):
    p = R[quarter]
    rv, t1 = row(p, r"Operating revenues", YA, n=2)
    oi, t2 = row(p, r"Income( \(loss\))? from operations", YA, n=2)
    pti, t3 = row(p, r"Income( \(loss\))? before income taxes", YA, n=2)
    tax, t4 = row(p, r"Provision for income taxes", YA, n=2)
    shr, t5 = row(p, r"Diluted common shares outstanding", YA, n=2)
    cfo, t6 = row(p, r"Net cash provided by operating activities", YA, after=r"(?i)Statements of Cash Flows", n=2)
    cx, t7 = row(p, r"Capital expenditures", YA, after=r"(?i)Statements of Cash Flows", n=2)
    rp, t8 = row(p, r"Common stock repurchases?( program)?", YA, after=r"(?i)Statements of Cash Flows", n=2)
    m = lambda a, b: round(a / b * 100 + 0.0, 2)
    pp = next(x for x in PR if x["quarter"] == quarter)
    pp["fy_actual"] = {
        "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps": ADJ[fy], "eps_gaap": ITEM6[fy]["eps"][fy], "revenue_usd_b": round(rv[0] / 1000, 6),
        "diluted_shares_m": shr[0], "margin": m(oi[0], rv[0]),
        "margin_note": f"FY{fy % 100:02d} income from operations ${oi[0]:,.0f}M / operating revenues ${rv[0]:,.0f}M (the {quarter} release)",
        "pretax_margin": m(pti[0], rv[0]),
        "pretax_note": f"FY{fy % 100:02d} income before income taxes ${pti[0]:,.0f}M / operating revenues ${rv[0]:,.0f}M (the {quarter} release)",
        "tax_rate": round(tax[0] / pti[0], 4),
        "tax_note": f"FY{fy % 100:02d} provision for income taxes ${tax[0]:,.0f}M / income before income taxes ${pti[0]:,.0f}M (the {quarter} release)",
        "sales_growth": pct1(rv[1], rv[0]), "fcf_b": round((cfo[0] - abs(cx[0])) / 1000, 3),
        "fcf_note": f"net cash provided by operating activities ${cfo[0]:,.0f}M less capital expenditures ${abs(cx[0]):,.0f}M (the {quarter} release)",
        "cash_return_text": f"common stock repurchases ${abs(rp[0]):,.0f}M in {fy} (the {quarter} release's statement of cash flows)",
        "rows": [t1, t2, t3, t4, t5, t6, t7, t8] + ADJ_ROWS[fy],
        "note": (f"the {quarter} release's full year, used until the year's 10-K is public; EPS the company's 'Adjusted net income and "
                 f"diluted EPS' ${ADJ[fy]:.2f} (GAAP ${ITEM6[fy]['eps'][fy]:.2f})")}
    assert rv[0] == ITEM6[fy]["rev"][fy] and shr[0] == ITEM6[fy]["sh"][fy], (quarter, rv, shr)
    tk = SOURCES[SID[f"F{fy}"]]["published"]
    assert pp["published"] <= tk and not [d for d in TDAYS if pp["published"] < d < tk], (quarter, "a trading day before the 10-K")


for fy in (2013, 2014, 2015, 2016):
    fy_actual(f"Q4 {fy}", fy)

# ── EPS guides: the company's full-year projection of adjusted earnings per diluted share (one-offs excluded as it states them), a
# range from the releases; current-FY EPS is the latest range's midpoint (method r2's guide rule) ──
EG = []


def eguide(fy, quarter, s, lo, hi, note=None):
    sid = SID[quarter]
    qt = quote(R[quarter], s)
    if lo == hi:
        assert f"${lo:.2f}" in qt, (quarter, lo)
    else:
        assert f"${lo:.2f} to ${hi:.2f}" in qt or f"${lo:.2f} and ${hi:.2f}" in qt, (quarter, lo, hi)
    g = {"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": f"{quarter} release", "eps_guide": [lo, hi], "quote": qt}
    if note:
        g["eps_guide_note"] = note
    EG.append(g)


eguide(2014, "Q4 2013", "2014 adjusted earnings per diluted share are expected to be between $2.30 and $2.35.", 2.30, 2.35)
eguide(2014, "Q2 2014", "Our strong performance on these metrics makes us confident that we will meet or exceed our full-year adjusted "
       "earnings per share guidance of between $2.30 and $2.35.", 2.30, 2.35)
eguide(2014, "Q3 2014", "That would lead to full year adjusted earnings per diluted share of $2.41, $0.06 above the high end of our "
       "previous range.", 2.41, 2.41,
       note="a full-year figure the release states in numbers, read as a point (lo = hi): '" + quote(R["Q3 2014"], "We are confident that "
            "we can meet the analysts’ fourth quarter consensus of $0.60 of adjusted earnings per diluted share.") + "' It replaces the "
            "$2.30-2.35 range, which it names as the previous one")
eguide(2015, "Q4 2014", "Adjusted earnings per diluted share are expected to be between $2.48 and $2.55, an increase of between 8% and 11% "
       "when 2014 is adjusted for divestiture earnings.", 2.48, 2.55)
eguide(2015, "Q1 2015", "At the beginning of the year, we gave guidance that our 2015 adjusted earnings per diluted share would be between "
       "$2.48 and $2.55 for the full year, including a negative $0.03 to $0.05 diluted earnings per share headwind from recycling "
       "commodities.", 2.48, 2.55)
eguide(2015, "Q2 2015", "We now expect that our 2015 adjusted earnings per diluted share should be at the high end of our previously "
       "announced guidance of between $2.48 and $2.55", 2.48, 2.55,
       note="'at the high end' is words: the range stands")
eguide(2016, "Q4 2015", "Adjusted earnings per diluted share are expected to be between $2.74 and $2.79.", 2.74, 2.79)
eguide(2016, "Q1 2016", "We expect the momentum to continue through 2016 and expect to meet or exceed our full-year 2016 guidance of "
       "adjusted earnings per diluted share between $2.74 and $2.79", 2.74, 2.79)
eguide(2016, "Q2 2016", "These efforts have driven yield, volume, and cost performance in the first half of 2016 to exceed our plan and "
       "position us to increase our adjusted earnings per diluted share guidance to between $2.83 and $2.86 for the full year", 2.83, 2.86)
eguide(2017, "Q4 2016", "Adjusted earnings per diluted share for 2017 are expected to be between $3.14 and $3.18.", 3.14, 3.18)
eguide(2017, "Q1 2017", "Our strong start to 2017 gives us early confidence that we are on track to meet our full-year 2017 guidance of "
       "adjusted earnings per diluted share of between $3.14 and $3.18", 3.14, 3.18)
eguide(2017, "Q2 2017", "Based upon our strong start to 2017, we are on track to meet the upper end of our full-year 2017 guidance of "
       "adjusted earnings per diluted share of between $3.14 and $3.18", 3.14, 3.18, note="'the upper end' is words: the range stands")
eguide(2017, "Q3 2017", "Based on our results through the first nine months of the year, we are raising our full-year 2017 guidance of "
       "adjusted earnings per diluted share to between $3.19 and $3.21", 3.19, 3.21)
EG.sort(key=lambda g: (g["published"], g["fy"]))
# words and bounds, no field (a guide restated in words keeps the last numeric range; the MMM and UNH bound rule): the Q1 2014 release
# defers its EPS update, the Q3 2015 release only expects to exceed the range's upper end, and the Q3 2016 release raises the guide to a
# lower bound ('at least $2.91'), so the Q2 2016 range stands. Each is quoted in its print's note (text only)
WORDS = {"Q1 2014": "After we see the effect on results from our seasonality through the full second quarter, we will likely refine our "
                    "full-year guidance to reflect any underlying business trends.",
         "Q3 2015": "Based upon our results through September, we are confident that we can meet the analysts’ fourth quarter consensus "
                    "of $0.67 of adjusted earnings per diluted share, which would allow us to exceed the upper end of our 2015 adjusted "
                    "earnings per diluted share guidance of $2.55.",
         "Q3 2016": "Doing so will lead to full year adjusted earnings per diluted share of at least $2.91, which is a more than 5% "
                    "increase from the mid-point of our initial 2016 guidance, and a more than 11% increase from 2015."}
WORDS_WHY = {"Q1 2014": "words: the FY2014 range stands",
             "Q3 2015": "a bound on the range's upper end, no field (the MMM and UNH bound rule): the FY2015 range stands",
             "Q3 2016": ("a lower bound, no field (the MMM 'minimum' and UNH 'at least' rule), though the release says it raises the "
                         "guide: the FY2016 range of the Q2 2016 release stands")}
for q, s_ in WORDS.items():
    pp = next(x for x in PR if x["quarter"] == q)
    pp["guide_words_note"] = f"the {q} release: '" + quote(R[q], s_) + f"' ({WORDS_WHY[q]})"
quote(R["Q3 2016"], "As a result, we are again raising our adjusted diluted earnings per share guidance for 2016.")
# no numeric revenue or margin guide in any 2014-2017 outlook: the yield and volume outlooks are components (the MSFT segment rule) and
# the operating EBITDA outlooks of the Q4 2015 and Q4 2016 releases are dollar levels of a measure the models do not use (display only,
# the TRGP rule); asserted absent: an income from operations margin guide
for q in ("Q4 2013", "Q4 2014", "Q4 2015", "Q4 2016"):
    t = joined(R[q])
    i = t.find("OUTLOOK")
    body = t[i:i + 3500].lower()
    for sga in ("sg&a expenses as a percent of revenue are expected to be below 10%",          # cost components (the MSFT segment rule)
                "sg&a expenses as a percent of revenue are expected to improve by about 40 basis points"):
        body = body.replace(sga, "")
    assert i > 0 and "percent of revenue" not in body and "income from operations margin" not in body and \
        "operating margin" not in body, q
quote(R["Q4 2014"], "SG&A expenses as a percent of revenue are expected to be below 10% for the full year.")
quote(R["Q4 2016"], "SG&A expenses are expected to be flat with 2016 for the full year, and SG&A expenses as a percent of revenue are "
      "expected to improve by about 40 basis points.")
EBITDA = {"Q4 2015": "Total operating EBITDA is expected to be approximately $3.6 billion for the full year, a 5% increase from 2015.",
          "Q4 2016": "Operating EBITDA is expected to be between $3.95 billion and $4.0 billion for the full year."}
for q, s_ in EBITDA.items():
    quote(R[q], s_)

# ── dividends: the quarterly rate each Q4 release first states (the December announcements were not filed) ──
DV = []
for q, s_, a in (("Q4 2013", "The Board of Directors has announced its intention to increase the dividend to $1.50 per share on an annual "
                              "basis", 1.50),
                 ("Q4 2014", "The Board of Directors has indicated its intention to increase the dividend by $0.04 to $1.54 per share on "
                              "an annual basis", 1.54),
                 ("Q4 2015", "The Board of Directors has indicated its intention to increase the dividend by $0.10 to $1.64 per share on "
                              "an annual basis", 1.64),
                 ("Q4 2016", "The Board of Directors has indicated its intention to increase the dividend by $0.06, or 3.7%, to $1.70 per "
                              "share on an annual basis", 1.70)):
    qd = round(a / 4, 4)
    DV.append({"published": SOURCES[SID[q]]["published"], "quarterly": qd, "source": SID[q],
               "note": f"${qd:.4g} a quarter, ${a:.2f} a year: '" + quote(R[q], s_) + f"' (the {q} release)"})

# ── other 8-Ks: no print, no field. The Wheelabrator sale agreement (exhibit 99.2 of 2014-07-29), the notes redemption of 2014-12-19, the
# tender offer of 2015-02-18 and the notes offerings, officers, by-laws, votes and the 2015 mine safety notice add no figure the models
# read; the Wheelabrator release's accretion words are display only ──
WTI = path("0001193125-14-283565", "EX-99.2__*.rows.txt")
quote(WTI, "Waste Management Signs Definitive Agreement for $1.94 Billion Divestiture of Wheelabrator Technologies, Inc. to Energy Capital "
      "Partners")
quote(path("0001193125-14-448615", "EX-99.1__*.rows.txt"), "Waste Management Announces the Redemption of Senior Notes Due in 2015, 2017, "
      "and 2019")
quote(path("0001193125-15-051707", "EX-99.1__*.rows.txt"), "Waste Management Announces Cash Tender Offer")

# ── assemble ──
for k in ("history_vintages", "prints", "eps_guides", "dividends"):
    assert all(x["published"] <= "2013-12-31" for x in f[k]), k
f["sources"] = {**old["sources"], **dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:])))}
f["history_vintages"] = old["history_vintages"] + V
f["prints"] = old["prints"] + PR
f["eps_guides"] = old["eps_guides"] + EG
f["dividends"] = old["dividends"] + DV
f["_doc"] = old["_doc"].replace("gen_wm_1013.py (2010-2013)", "gen_wm_1013.py (2010-2013) and gen_wm_1417.py (2014-2017)")
assert "gen_wm_1417.py" in f["_doc"]
assert all(s["published"] <= CUT for s in f["sources"].values())
for k in old:
    if k not in ("sources", "history_vintages", "prints", "eps_guides", "dividends", "_doc"):
        assert f[k] == old[k], k
for k in ("history_vintages", "prints", "eps_guides", "dividends"):
    assert f[k][:len(old[k])] == old[k], k
out = A.out or os.path.join(REPO, "retro", "facts", "WM.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_wm_1417.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({k: v for k, v in CHECK.items() if v}, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(V)} vintages, +{len(PR)} prints, +{len(EG)} EPS guides, +{len(DV)} dividends, +{len(SOURCES)} sources; "
      f"{sum(len(v) for v in CHECK.values())} quotes in {ck}")
for p in PR:
    print(p["quarter"], p["published"], p["sales_pct"], p["yield_pct"], p["raw"]["cd_yield_related_pct"], p["vol_pct"], p["opm_bp"],
          p["ptm_bp"], p["eps_q"], p["eps_q_prior"], p["diluted_shares_m"])
for v in V:
    print(v["published"], v["eps_normalized"], v["prev_fy_op_margin"], v["dividend_annual"], v["groups"])
for g in EG:
    print(g["fy"], g["published"], g["doc"], g["eps_guide"])
