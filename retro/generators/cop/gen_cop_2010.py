#!/usr/bin/env python3
"""Extend retro/facts/COP.json with 2010-2013 (filings accepted 2010-01-01 to 2013-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_cop.py: each figure is read from its own labelled row (the row text is kept in the fact), every rate,
margin and change is computed, every quoted sentence is asserted word for word in its own filing, and a verbatim checklist is written.
No filing accepted after 2013-12-31 is read. The downloads (keep them outside the repository; gen_cop.py's come first):

    python3 retro/tools/edgar.py fetch 1163165 <dir>/cop --from 2010-01-01 --to 2013-12-31 --forms 8-K 8-K/A 10-Q 10-K 10-K/A

    python3 -I retro/generators/cop/gen_cop_2010.py --filings <dir> [--facts-in <2008-2009 sheet>] [--out retro/facts/COP.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_cop_2010.json

--facts-in is the 2008-2009 sheet gen_cop.py writes; without it the sheet on disk is cut back to its facts of 2008-2009. Either way
its SHA-256 must be the committed 2008-2009 sheet's.
"""
import argparse
import copy
import datetime as dt
import glob
import hashlib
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
_ap.add_argument("--out", default=os.path.join(REPO, "retro", "facts", "COP.json"))
_ap.add_argument("--check", action="store_true", help="compare with the sheet on disk, write nothing")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT, OLD_END = "2010-01-01", "2013-12-31", "2009-12-31"
OLD_SHA = "92e9ebe953b5e4799d197ccc16534bc4a958d87b5a76e263c59323f4df87b2a4"
CIK = 1163165
C = "ConocoPhillips"
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "cop", "allrows.json")))}
chart = retro_tool.chart("COP")
off = chart["meta"]["gmtoffset"]
_q = chart["indicators"]["quote"][0]
PX = {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(): (h, l, c) for t, h, l, c in
      zip(chart["timestamp"], _q["high"], _q["low"], _q["close"]) if h is not None}
TDAYS = sorted(PX)
dump = lambda o: json.dumps(o, ensure_ascii=False, indent=1) + "\n"
LISTS = ("history_vintages", "prints", "guides", "dividends", "listings", "events", "splits", "distributions", "company_names")


def cut_back(f):
    """The sheet with the facts published by OLD_END only."""
    f = copy.deepcopy(f)
    f["sources"] = {k: s for k, s in f["sources"].items() if s["published"] <= OLD_END}
    for k in LISTS:
        f[k] = [x for x in f[k] if x["published"] <= OLD_END]
    f.pop("deals", None)
    f["price_check_pct"] = {k: v for k, v in f["price_check_pct"].items() if "2010-2013" not in k}
    return f


old = cut_back(json.load(open(A.facts_in or A.out, encoding="utf-8")))
assert hashlib.sha256(dump(old).encode()).hexdigest() == OLD_SHA, "the 2008-2009 facts differ from the committed 2008-2009 sheet"
f = copy.deepcopy(old)
CHECK, TEXT = {}, {}


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "cop", "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def text(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            raw = fh.read()
        TEXT[p] = (re.sub(r"\s+", " ", raw), raw.split("\n"))
    return TEXT[p]


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    assert re.sub(r"\s+", " ", s) in text(p)[0], (p, s[:140])
    CHECK.setdefault(p, []).append(s)
    return s


def num(t):
    t = re.sub(r"[\s$,%]", "", t)
    if t in ("—", "--", "–", "-"):
        return 0.0
    v = float(t.strip("()"))
    return -v if t.startswith("(") else v


FIG = re.compile(r"\$?\s*\(?\$?[\d,]*\.?\d+\)?%?|[—–-]+")
LAST_ROW = []


def start(p, after):
    lines, i = text(p)[1], 0
    for a in ([after] if isinstance(after, str) else after or []):          # headings, one after another
        i = next(k for k in range(i, len(lines)) if re.search(a, lines[k])) + 1
    return i


def keep(p, x, name=""):
    x = re.sub(r"\s+", " ", x).strip()
    CHECK.setdefault(p, []).append(x)
    LAST_ROW.append(name + x)


def row(p, label, n, after=None, nth=0):
    """The n figures of the nth row whose first cell is `label` (a regular expression) after the heading(s) `after`."""
    hits = [x for x in text(p)[1][start(p, after):] if "|" in x and re.fullmatch(label, x.split("|")[0].strip())
            and any(FIG.fullmatch(c.strip()) for c in x.split("|")[1:])]
    assert len(hits) > nth, (os.path.basename(p), label, after)
    v = [num(c) for c in (c.strip() for c in hits[nth].split("|")[1:]) if FIG.fullmatch(c)]
    assert len(v) == n, (os.path.basename(p), hits[nth], v, n)
    keep(p, hits[nth])
    return v


def total(p, after, n, nth=0):
    """The n figures of the nth unlabelled total (a line of figures only) under the heading(s) `after`."""
    k = 0
    for x in text(p)[1][start(p, after):]:
        cells = [c.strip() for c in x.split("|")]
        if len(cells) == n and all(FIG.fullmatch(c) for c in cells):
            if k == nth:
                keep(p, x, f"{(after if isinstance(after, str) else after[-1]).strip('^$')}: ")
                return [num(c) for c in cells]
            k += 1
    raise AssertionError((os.path.basename(p), after, nth))


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): at or after 16:00 ET, the next trading day."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0) or day not in PX:
        day = min(d for d in TDAYS if d > day)
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, " + ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session")
    assert START <= day <= CUT, acc
    return day, when


SOURCES = f["sources"]


def src(sid, acc, title, supports):
    day, when = pub(acc)
    assert sid not in SOURCES
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


D = lambda sid: SOURCES[sid]["published"]
pct1 = lambda a, b: round((b / a - 1) * 100, 1) + 0.0
grow = lambda a, b: pct1(a, b) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)
usd = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"
mil = lambda v: f"${v:,.0f}M" if v >= 0 else f"$({-v:,.0f})M"
P66, DISP = "Phillips 66", "Algeria, Nigeria and Kashagan"

# ── the releases (8-K exhibits: r the release, s the supplement with the statements) ─────────────────────────────────────────
REL = {(4, 2009): ("CP31", "0001157523-10-000342", 1, 2, "Jan 27"), (1, 2010): ("CP32", "0001157523-10-002488", 1, 2, "Apr 29"),
       (2, 2010): ("CP33", "0001157523-10-004342", 1, 2, "Jul 28"), (3, 2010): ("CP34", "0001157523-10-006136", 1, 2, "Oct 27"),
       (4, 2010): ("CP35", "0001157523-11-000360", 2, 3, "Jan 26"), (1, 2011): ("CP36", "0001157523-11-002303", 1, 2, "Apr 27"),
       (2, 2011): ("CP37", "0001157523-11-004285", 1, 2, "Jul 27"), (3, 2011): ("CP38", "0001157523-11-005979", 1, 2, "Oct 26"),
       (4, 2011): ("CP39", "0001157523-12-000268", 2, 3, "Jan 25"), (1, 2012): ("CP40", "0001157523-12-001952", 1, 2, "Apr 23"),
       (2, 2012): ("CP41", "0001157523-12-003823", 1, 2, "Jul 25"), (3, 2012): ("CP42", "0001157523-12-005380", 1, 2, "Oct 25"),
       (4, 2012): ("CP43", "0001157523-13-000399", 1, 2, "Jan 31"), (1, 2013): ("CP44", "0001157523-13-002008", 1, 2, "Apr 25"),
       (2, 2013): ("CP45", "0001157523-13-003783", 1, 2, "Aug 1"), (3, 2013): ("CP46", "0001157523-13-005159", 1, 2, "Oct 31")}
for (q, fy), (sid, acc, r, s, _) in REL.items():
    post = (fy, q) >= (2012, 2)
    src(sid, acc, f"{C} Q{q} {fy} results (8-K exhibits 99.{r} and 99.{s})", f"Q{q} {fy}: revenues, pre-tax income, diluted EPS, production, "
        + ("" if post else "petroleum products sales, ") + "cash and debt" + ("; the full year" if q == 4 else "")
        + ("; 2011 restated without the separated businesses" if (q, fy) == (2, 2012) else ""))
RP = {k: path(v[1], f"EX-99.{v[2]}__*.rows.txt") for k, v in REL.items()}
XP = {k: path(v[1], f"EX-99.{v[3]}__*.rows.txt") for k, v in REL.items()}
R = lambda q, fy: RP[(q, fy)]
# the company's adjusted earnings per share: (the quarter, the year-ago quarter, the row or sentence, the columns of quarter and year)
ADJ = "Adjusted earnings per share of common stock"
ADJ_COLS = {(4, 2009): (0, 1), (2, 2010): (0, 2), (3, 2010): (0, 2), (4, 2010): (0, 2), (1, 2011): (0, 1), (2, 2011): (0, 2), (3, 2011): (0, 2),
            (4, 2011): (0, 2), (1, 2012): (0, 1), (2, 2012): (0, 1), (3, 2012): (0, 1), (4, 2012): (0, 1), (1, 2013): (0, 1), (2, 2013): (0, 1),
            (3, 2013): (0, 1)}
ADJ_ROW = {k: row(RP[k], ADJ + r"( \(dollars\))?", 2 if k[0] == 1 else 4) for k in ADJ_COLS}
quote(R(1, 2010), "first-quarter 2010 adjusted earnings were $2.2 billion, or $1.47 per share")
OWN_Q = {k: (ADJ_ROW[k][i], ADJ_ROW[k][j]) for k, (i, j) in ADJ_COLS.items()}
OWN_Q[(1, 2010)] = (1.47, None)                  # that release prints no adjusted figure for the year-ago quarter: GAAP there
a09, a10, a11, a12 = ADJ_ROW[(4, 2009)], ADJ_ROW[(4, 2010)], ADJ_ROW[(4, 2011)], ADJ_ROW[(4, 2012)]
assert (a09[2:], a10[1], a10[3], a11[1], a11[3], a12[2:]) == ([3.58, 10.66], 5.92, 3.28, 8.76, 5.92, [5.37, 5.75])

# ── the annual filings: the FY2009-FY2012 10-Ks and the 8-K of 2012-12-03, which files Items 6-8 of the FY2011 10-K again ────
KF = {"FY2009": ("CP47", "0000950123-10-017187", "10-K__*.rows.txt"), "FY2010": ("CP48", "0000950123-11-016957", "10-K__*.rows.txt"),
      "FY2011": ("CP49", "0001193125-12-070636", "10-K__*.rows.txt"), "recast": ("CP50", "0001193125-12-488419", None),
      "FY2012": ("CP51", "0001193125-13-065426", "10-K__*.rows.txt")}
for k, (sid, acc, _) in KF.items():
    if k == "recast":
        src(sid, acc, f"{C} 8-K: Items 6, 7 and 8 of the FY2011 10-K with Phillips 66 as discontinued operations (exhibits 99.1 to 99.3)",
            "history vintage FY2011 on continuing operations (2009-2011); the 'why'")
    else:
        src(sid, acc, f"{C} {k} 10-K", f"history vintage {k}; dividend; the 'why'")
K6, K7, K8 = ({k: path(a, p or f"EX-99.{n}__*.rows.txt") for k, (_, a, p) in KF.items()} for n in (1, 2, 3))
for k in KF:                                     # DURABLE and CLOUD: neither word in any annual filing of the range
    for p in {K7[k], K8[k]}:
        assert not re.search("cyclical|cloud", text(p)[0], re.I), k
Y5 = {"FY2009": 2009, "FY2010": 2010, "FY2011": 2011, "recast": 2011, "FY2012": 2012}
T, S3, PT, TX, SH, OP = {}, {}, {}, {}, {}, {}
ITEM6 = r"^Item 6\.? *\|? *SELECTED FINANCIAL DATA"
for k, last in Y5.items():
    y5, y3 = [str(last - i) for i in range(5)], [str(last - i) for i in range(3)]
    p6, p8, new = K6[k], K8[k], k in ("recast", "FY2012")
    h6 = [ITEM6, r"^Sales and other operating revenues"]
    T[k] = {"rev": dict(zip(y5, row(p6, "Sales and other operating revenues", 5, after=ITEM6))),
            "eps": dict(zip(y5, row(p6, "Diluted", 5, after=h6)))}
    inc = [r"^Consolidated (Income Statement|Statement of (Income|Operations))\s*(\|.*)?$", r"^Revenues and Other Income\s*$"]
    S3[k] = dict(zip(y3, row(p8, r"Sales and other operating revenues\*?", 3, after=inc)))
    PT[k] = dict(zip(y3, row(p8, r"Income (\(loss\) )?(from continuing operations )?before income taxes", 3, after=inc)))
    TX[k] = dict(zip(y3, row(p8, "Provision for income taxes", 3, after=inc)))
    SH[k] = dict(zip(y3, [round(v / 1000, 3) for v in row(p8, "Diluted", 3, after=inc + [r"^Average Common Shares Outstanding"])]))
    assert [S3[k][y] for y in y3] == [T[k]["rev"][y] for y in y3], k
    if new:
        OP[k] = {"prod": dict(zip(y3, row(K7[k], r"Total Production \(MBOED\)(\(4\)|\*+)?", 3))), "pps": dict.fromkeys(y3)}
        continue
    base = [r"^Operating Statistics\s*$", r"^Crude oil and natural gas liquids produced\s*$"]
    liq = total(p8, base, 3)
    syn = row(p8, r"Consolidated operations—Canada", 3, after=base + [r"^Synthetic oil produced"])
    bit = total(p8, base + [r"^Bitumen produced"], 3)
    gas = total(p8, base + [r"^Natural gas produced"], 3)
    prod = [round(a + b + c + g / 6, 3) for a, b, c, g in zip(liq, syn, bit, gas)]
    OP[k] = {"prod": dict(zip(y3, prod)), "pps": dict(zip(y3, total(p8, r"^Petroleum products sales volumes", 3, nth=1)))}

# ── EPS: the company's adjusted earnings per share where a filing on the vintage's basis prints it, else GAAP from continuing operations ──
OWN = {"2001": (5.68, "CP12"), "2002": (3.11, "CP12"), "2007": (9.21, "CP19"), "2008": (10.66, "CP31")}
OWNS = {"FY2009": {**OWN, "2009": (3.58, "CP31")}, "FY2010": {**OWN, "2009": (3.28, "CP35"), "2010": (5.92, "CP35")},
        "FY2011": {**OWN, "2009": (3.28, "CP35"), "2010": (5.92, "CP39"), "2011": (8.76, "CP39")}, "recast": {},
        "FY2012": {"2011": (5.75, "CP43"), "2012": (5.37, "CP43")}}
# the one-off tests (the AAPL FY2002 test and its mirror) of the years kept at GAAP from continuing operations without Phillips 66: the
# after-tax items the releases list outside refining and marketing, against the earnings attributable to the company
SEG = lambda s: [r"^Reconciliation of Earnings to Adjusted Earnings", rf"^{s}\s*$"]
r10 = R(4, 2010)
items = {}
for y, j in (("2009", 3), ("2010", 1)):
    e = lambda lab, seg, n=4: row(r10, lab, n, after=SEG(seg))[j]
    items[y] = [e("Impairments", "E&P"), e("Cancelled project", "E&P"), e("Net gain on asset sales", "E&P"), e("Severance accruals", "E&P"),
                e("Pending claims and settlements", "E&P"), e("Deferred tax adjustment", "E&P"),
                e("Less: Gain on share issuance by equity affiliate", "Midstream"), e("Less: Net gain on asset sales", "LUKOIL Investment"),
                e("Severance accruals", "Corporate"), e("Pending claims and settlements", "Corporate"), e("Premium on early debt retirement", "Corporate")]
x12 = XP[(2, 2012)]
sp = row(x12, "Consolidated", 8, after=r"^SPECIAL ITEMS \(AFTER-TAX\)")[4]
dis = row(x12, "Discontinued Operations", 8, after=r"^SPECIAL ITEMS \(AFTER-TAX\)")[4]
items["2011"] = [dis - sp]                       # the year's special items without discontinued operations, net (charges positive)
NCI = dict(zip(("2011", "2010", "2009"), row(K8["recast"], "Less: net income attributable to noncontrolling interests", 3)))
CONT = {k: dict(zip([str(Y5[k] - i) for i in range(5)], row(K6[k], r"Income( \(loss\))? from continuing operations", 5, after=ITEM6))) for k in ("recast", "FY2012")}
TESTS = {}
for k, ys in (("recast", ("2009", "2010", "2011")), ("FY2012", ("2009", "2010"))):
    for y in ys:
        ni, ch, be = CONT[k][y] + NCI[y], sum(v for v in items[y] if v > 0), -sum(v for v in items[y] if v < 0)
        TESTS[(k, y)] = (ni, ch, be)
        assert ch < ni and be < ni - be, (k, y, ni, ch, be)
quote(K6["recast"], "The financial data for 2010 includes the impact of $5,563 million before-tax ($4,463 million after-tax) related to gains from asset "
      "dispositions and LUKOIL share sales.")
assert T["recast"]["eps"]["2008"] == -12.78 and T["FY2012"]["eps"]["2008"] == -12.83
quote(K6["recast"], "The financial data for 2008 includes the impact of impairments related to goodwill and to our LUKOIL investment that together amount to "
      "$32,939 million before- and after-tax.")

HK = ("eps_normalized", "eps_sources", "revenue_usd_b", "revenue_sources", "diluted_shares_m", "shares_sources")


def hist(k, prev, first=None):
    """the ten fiscal years to the latest one (or from `first`), each from the latest filing that reports it"""
    last, sid, own = Y5[k], KF[k][0], OWNS[k]
    o = {}
    for a, s, new in (("eps_normalized", "eps_sources", T[k]["eps"]), ("revenue_usd_b", "revenue_sources", {y: round(v / 1000, 6) for y, v in T[k]["rev"].items()}),
                      ("diluted_shares_m", "shares_sources", SH[k])):
        v, w = {**prev[a], **new}, {**prev[s], **dict.fromkeys(new, sid)}
        if a == "eps_normalized":
            for y in own:
                v[y], w[y] = own[y]
        ys = [str(y) for y in range(first or last - 9, last + 1)]
        o[a], o[s] = {y: v[y] for y in ys}, {y: w[y] for y in ys}
    return o


def why(p, qs, note):
    return " ".join(f"'{quote(p, s)}'" for s in qs) + f" ({note})"


LEAD = "ConocoPhillips is an international, integrated energy company."
RISK8 = "Our operating results, our future rate of growth and the carrying value of our assets are exposed to the effects of changing commodity prices and refining margins."
RISKA = "Our revenues, operating results and future rate of growth are highly dependent on the prices we receive for our crude oil, "
NORM = "the company's adjusted earnings per share (without impairments, gains on asset sales and other listed special items) where a filing prints it: "
LEG = ("; 2003-2006 at GAAP diluted EPS from continuing operations, each year from the latest filing that reports it; Burlington Resources is in from 2006-03-31")
O12 = "2001 $5.68 and 2002 $3.11 before the 2005 split ('net operating income (which excludes special items)', 8-K of 2003-01-30)"
PRE8 = "; the first eight months of 2002 {are} Phillips Petroleum Company's, the acquirer for accounting purposes"
RECAST10 = "; GAAP recast from 2010 for the LUKOIL earnings on a one-quarter lag"
NT = {
    "FY2009": NORM + O12 + ", 2007 $9.21 and 2008 $10.66 (GAAP $7.22 and $(11.16)), 2009 $3.58 (GAAP $3.24), the Q4 2008 and Q4 2009 releases; 2000 and 2003-2006 at GAAP diluted "
              "EPS from continuing operations, each year from the latest filing that reports it; 2000, 2001 and the first eight months of 2002 are Phillips "
              "Petroleum Company's, the acquirer for accounting purposes; Burlington Resources is in from 2006-03-31",
    "FY2010": NORM + O12 + ", 2007 $9.21 and 2008 $10.66 (as published before the change in accounting for LUKOIL; GAAP recast $6.96 and $(10.73)), 2009 $3.28 and 2010 $5.92 (GAAP "
              "$2.94 and $7.62), the Q4 2008 to Q4 2010 releases" + LEG + "; 2001 and the first eight months of 2002 are Phillips Petroleum Company's, the acquirer for accounting purposes",
    "FY2011": NORM + "2002 $3.11 before the 2005 split (8-K of 2003-01-30), 2007 $9.21 and 2008 $10.66 (as published before the change in accounting for LUKOIL; GAAP recast $6.96 and "
              "$(10.73)), 2009 $3.28, 2010 $5.92 and 2011 $8.76 (GAAP $2.94, $7.62 and $8.97), the Q4 2008 to Q4 2011 releases" + LEG + PRE8.format(are="are"),
    "recast": "GAAP diluted EPS from continuing operations, with Phillips 66 in discontinued operations in every year (the 8-K of 2012-12-03, which files Item 6 of the FY2011 10-K "
              "again); no filing to that date prints an adjusted figure per share for a full year on that basis; 2008 is a loss on it, $(12.78), and takes the years before it",
    "FY2012": "2011 $5.75 and 2012 $5.37 are the company's adjusted earnings per share on continuing operations (the Q4 2012 release; GAAP $5.14 and $5.91); 2009 $2.44 and 2010 $6.88 are "
              "GAAP diluted EPS from continuing operations (no adjusted figure is printed on that basis); Phillips 66, Algeria, Nigeria and Kashagan are in discontinued operations in "
              "every year; 2008 is a loss, $(12.83), and takes the years before it"}
BASIS = {"FY2009": "the company's adjusted earnings; GAAP $3.24", "FY2010": "the company's adjusted earnings; GAAP $7.62",
         "FY2011": "the company's adjusted earnings; GAAP $8.97", "recast": "GAAP from continuing operations, without Phillips 66",
         "FY2012": "the company's adjusted earnings on continuing operations; GAAP $5.91"}
SRCS = {"FY2009": ["CP47", "CP11", "CP10", "CP9", "CP8", "CP7", "CP12", "CP19", "CP31"], "FY2010": ["CP48", "CP47", "CP11", "CP10", "CP9", "CP8", "CP12", "CP19", "CP31", "CP35"],
        "FY2011": ["CP49", "CP48", "CP47", "CP11", "CP10", "CP9", "CP8", "CP12", "CP19", "CP31", "CP35", "CP39"], "recast": ["CP50"], "FY2012": ["CP51", "CP50", "CP43"]}
INTEG = "integrated oil and gas: exploration and production, refining and marketing"
INDEP = "independent oil and gas exploration and production"
CLOUDW = "neither the FY{0} 10-K nor the one before it contains the word cloud"
GEO = (("Alaska", 0), ("Lower 48 and Latin America", 1), ("Canada", 1), ("Europe", 1), ("Asia Pacific and Middle East", 1), ("Other International", 0), ("Corporate and Other", 0))


def vintage(k, prev, first=None):
    y, y0 = str(Y5[k]), str(Y5[k] - 1)
    p8, sid, fl, new = K8[k], KF[k][0], f"FY{Y5[k] % 100:02d}", k in ("recast", "FY2012")
    doc = "8-K of 2012-12-03" if k == "recast" else f"{k} 10-K"
    pt, rv, tx = PT[k][y], S3[k][y], TX[k][y]
    cf = row(p8, "Net cash provided by continuing operating activities" if new else "Net Cash Provided by Operating Activities", 3)
    cx = row(p8, "Capital expenditures and investments", 3, after=r"^Cash Flows From Investing Activities")
    ca = row(p8, "Cash and cash equivalents", 2)
    seg = r"^Sales and Other Operating Revenues\s*$"
    if new:
        g = {n: row(p8, re.escape(n), 3, after=seg, nth=i) for n, i in GEO}
        tot = row(p8, "Consolidated sales and other operating revenues", 3, after=seg)
        assert all(sum(v[i] for v in g.values()) == tot[i] for i in range(3)), k
    else:
        g = {n: row(p8, lab, 3, after=seg) for n, lab in (("Refining and Marketing (R&M)", "R&M"), ("Exploration and Production (E&P)", "E&P"), ("Midstream", "Midstream"))}
        tot = row(p8, "Consolidated sales and other operating revenues", 3, after=seg)
        g["Other"] = [tot[i] - sum(v[i] for v in g.values()) for i in range(3)]
    assert tot[0] == T[k]["rev"][y]
    h = hist(k, prev, first)
    ps = OP[k]["pps"]
    if new:
        w = (why(K7[k], ["After the separation of Phillips 66, we became the world’s largest independent exploration and production (E&P) company, based on proved reserves and production of "
                         "liquids and natural gas.", "Crude oil and natural gas prices are the most significant factors affecting our profitability."],
                 "the 8-K of 2012-12-03, Item 7 of the FY2011 10-K again; it does not contain the word cyclical, so DURABLE") if k == "recast" else
             why(K7[k], ["As an independent E&P company, we are solely focused on our core business of exploring for, developing and producing crude oil and natural gas globally.",
                         "Our operating results, our future rate of growth and the carrying value of our assets are exposed to the effects of changing commodity prices.",
                         RISKA + "bitumen, natural gas, natural gas liquids and LNG."],
                 "the FY2012 10-K's own words; it does not contain the word cyclical, so DURABLE"))
    else:
        w = why(K7[k], [LEAD, RISK8, RISKA + {"FY2009": "natural gas, natural gas liquids and refined products."}.get(k, "bitumen, natural gas, natural gas liquids, LNG and refined products.")],
                f"the {k} 10-K's own words; it does not contain the word cyclical, so DURABLE")
    o = {"company": C, "exchange": "NYSE", "business_line": INDEP if new else INTEG, "eps_excluded": {},
         "eps_first_excluded": {"2008": f"a loss from continuing operations without Phillips 66, {usd(T[k]['eps']['2008'])}, with no adjusted figure per share on that basis; not the "
                                        "latest year, so the history and the P/E window start after it"} if first else {},
         "margin_signal_name": "Pre-tax margin change", **h, "published": D(sid), "sources": SRCS[k], "fy_label": fl, "normalization": NT[k],
         "pe_window_start": "2009-01-01" if first else None, "prev_fy_margin": round(pt / rv * 100, 2),
         "prev_fy_margin_note": f"{fl} income {'from continuing operations ' if new else ''}before income taxes {mil(pt)} / sales and other operating revenues {mil(rv)} ({doc})",
         "tax_rate": round(tx / pt, 4), "tax_note": f"{fl} provision for income taxes {mil(tx)} / pre-tax {mil(pt)} ({doc})",
         "prev_fy_sales_growth": pct1(T[k]["rev"][y0], T[k]["rev"][y]), "prev_fy_prod": round(OP[k]["prod"][y]), "prev_fy_prod_pct": pct1(OP[k]["prod"][y0], OP[k]["prod"][y]),
         "prev_fy_pps": None if new else round(ps[y]), "prev_fy_pps_pct": None if new else pct1(ps[y0], ps[y]), "franchise_source": doc,
         "cash_b": round(ca[0] / 1000, 3), "fcf_b": round((cf[0] + cx[0]) / 1000, 3), "fcf_label": fl,
         "fcf_note": f"operating cash flow {'from continuing operations ' if new else ''}{mil(cf[0])} less capital expenditures and investments {mil(-cx[0])} ({doc})",
         "groups": [[n, round(v[0] / 1000, 6), pct1(v[1], v[0])] for n, v in g.items() if v[0] or v[1]],
         "groups_basis": f"{fl} sales and other operating revenues by segment after intersegment eliminations ({doc})", "kind": "DURABLE", "why": w,
         "last_eps_basis": BASIS[k]}
    if k in ("FY2011", "recast", "FY2012"):
        o["cloud_words"] = CLOUDW.format({"FY2012": 2012}.get(k, 2011)) if k != "recast" else "neither the FY2011 10-K nor its Items 6 to 8 as filed again contain the word cloud"
    return o


V = [old["history_vintages"][-1]]
for k in ("FY2009", "FY2010", "FY2011"):
    V.append(vintage(k, V[-1]))
V.append(vintage("recast", V[-1], 2009))
V.append(vintage("FY2012", V[-1], 2009))
f["history_vintages"] += V[1:]

# ── the quarterly prints: each figure from the release's own supplement, against the year-ago quarter as that supplement shows it ──
NEXT = {1: "Q2 print (late July)", 2: "Q3 print (late October)", 3: "Q4 and full-year print (late January)", 4: "Q1 print (late April)"}
PR = []
FYA = {2009: (3.58, "the company's adjusted earnings per share, $3.58, without impairments, asset sales and severance accruals (GAAP $3.24)", 3.24, "FY2009"),
       2010: (5.92, "the company's adjusted earnings per share, $5.92, without impairments, gains on asset and LUKOIL share sales and other listed items (GAAP $7.62); the same release restates "
              "2009 for the LUKOIL earnings on a one-quarter lag, $3.28 ($3.58 before)", 7.62, "FY2010"),
       2011: (8.76, "the company's adjusted earnings per share, $8.76, without impairments, gains on asset sales and other listed items (GAAP $8.97)", 8.97, "FY2011"),
       2012: (5.37, "the company's adjusted earnings per share on continuing operations, $5.37 (GAAP $5.91); the same release restates 2011 on that basis, $5.75 (GAAP $5.14)", 5.91, "FY2012")}
FY_KEYS = ("fy", "fy_label", "eps", "revenue_usd_b", "diluted_shares_m", "margin", "margin_note", "tax_rate", "tax_note", "sales_growth", "prod", "prod_pct", "pps",
           "pps_pct", "cash_b", "fcf_b", "fcf_note", "note", "eps_basis")
for (q, fy), (sid, acc, _, _, release) in REL.items():
    s, quarter, post = XP[(q, fy)], f"Q{q} {fy}", (fy, q) >= (2012, 2)
    disc = (fy, q) >= (2012, 4)                  # Algeria, Nigeria and Kashagan in discontinued operations as well
    k0, n, cur, pri = len(LAST_ROW), 5 + q + 1, 5 + q - 1, q - 1          # the year before's four quarters and year, then this year's quarters and year to date
    inc = r"^Sales and other operating revenues"
    pt_lab = r"Income (\(loss\) )?before income taxes" if not post else "Income from continuing operations before income taxes"
    rev = row(s, r"Sales and other operating revenues\*?", n)
    pt = row(s, pt_lab, n, after=inc)
    eps = row(s, "Continuing operations", n, after=[inc, r"^Diluted\s*$"]) if post else row(s, "Diluted", n, after=inc)
    sh = row(s, "Diluted", n, after=[inc, r"^\s*Average [Cc]ommon [Ss]hares [Oo]utstanding"])
    prod = (row(s, "Continuing operations, including equity affiliates", n, after=r"^Total \(MBOED\)") if disc else
            row(s, r"Total, including equity affiliates \(MBOED\)", n) if post else
            row(s, r"(and Canadian Syncrude|Total, Including Equity Affiliates) \(MBOE/D\)", n, after=r"^(TOTAL E&P|Total E&P|E&P)\s*$"))
    pps = None if post else row(s, "Total", n, after=[r"^Worldwide - Including", r"^Petroleum Products Sales \(MB/D\)"])
    cash = row(s, r"(Cash and Cash Equivalents )?at End of Period", n)
    debt = row(s, r"Total [Dd]ebt \(\$ Millions\)", n)
    e, e0 = OWN_Q[(q, fy)]
    if e0 is None:
        e0 = eps[pri]
        note = f"diluted EPS on the company's adjusted earnings {usd(e)} vs GAAP {usd(e0)} (GAAP {usd(eps[cur])} vs {usd(eps[pri])})"
    else:
        note = f"diluted EPS on the company's adjusted earnings, {usd(e)} vs {usd(e0)} (GAAP {'from continuing operations ' if post else ''}{usd(eps[cur])} vs {usd(eps[pri])})"
    m, m0 = pt[cur] / rev[cur] * 100, pt[pri] / rev[pri] * 100
    d = {"quarter": quarter, "fy": fy, "q": q, "published": D(sid), "release": release, "release_time": SOURCES[sid]["filed"], "source": sid,
         "raw": {"rev_m": rev[cur], "rev_prior_m": rev[pri], "pretax_m": pt[cur], "pretax_prior_m": pt[pri], "prod_mboed": prod[cur], "prod_prior_mboed": prod[pri],
                 "pps_mbd": pps[cur] if pps else None, "pps_prior_mbd": pps[pri] if pps else None},
         "sales_b": round(rev[cur] / 1000, 3), "sales_pct": pct1(rev[pri], rev[cur]), "prod_pct": pct1(prod[pri], prod[cur]), "pps_pct": pct1(pps[pri], pps[cur]) if pps else None,
         "pretax_margin": round(m + 0.0, 2), "pretax_margin_prior": round(m0 + 0.0, 2), "margin_bp": round((m - m0) * 100 + 0.0, 1),
         "eps_q": e, "eps_q_prior": e0, "eps_pct": grow(e0, e), "diluted_shares_m": round(sh[cur] / 1000, 3), "cash_b": round(cash[cur] / 1000, 3),
         "debt_note": f"total debt ${debt[cur] / 1000:.3f}B",
         "rev_note": f"sales and other operating revenues {mil(rev[cur])} vs {mil(rev[pri])} a year earlier"
         + (f", both without {P66} and without {DISP}" if disc else f", both without {P66}" if post else ""),
         "prod_note": (f"production from continuing operations {prod[cur]:,.0f} thousand BOE a day (equity affiliates in; {DISP} out) vs {prod[pri]:,.0f}" if disc else
                       f"E&P production {prod[cur]:,.0f} thousand BOE a day (equity affiliates{'' if post else ' and Syncrude' if (fy, q) < (2010, 3) else ''} in"
                       + (", LUKOIL's share out" if (fy, q) < (2011, 3) else "") + f") vs {prod[pri]:,.0f}"),
         "pps_note": f"petroleum products sales {pps[cur]:,.0f} thousand barrels a day vs {pps[pri]:,.0f}" if pps else "petroleum products sales no longer reported (Phillips 66 separated)",
         "eps_note": note, "next_print": NEXT[q]}
    if fy == 2010:
        d["rev_note"] += "; the year-ago pre-tax income recast for LUKOIL's earnings on a one-quarter lag, as the release shows it"
    if disc:
        d["disc_note"] = True
    if q == 4 or (q, fy) == (2, 2012):           # the full year; the Q2 2012 supplement shows 2011 without Phillips 66 (restated ahead of any annual filing)
        i, j = (n - 1, 4) if q == 4 else (4, None)
        y = fy if q == 4 else 2011
        tx = row(s, "Provision for income taxes", n, after=inc)
        cf = row(s, r"Net cash provided by continuing operations" if post else r"(Net [Cc]ash [Pp]rovided by )?[Oo]perating [Aa]ctivities", n)
        cx = row(s, r"Capital expenditures (&|and) investments", n)
        capex, fl, fp, co = abs(cx[i]), f"FY{y % 100:02d}", pt[i], "from continuing operations " if post else ""
        a = {"fy": y, "fy_label": fl, "eps": FYA[y][0], "revenue_usd_b": round(rev[i] / 1000, 6), "diluted_shares_m": round(sh[i] / 1000, 3), "margin": round(fp / rev[i] * 100, 2),
             "margin_note": f"{fl} income {co}before income taxes {mil(fp)} / sales and other operating revenues {mil(rev[i])} ({quarter} release)",
             "tax_rate": round(tx[i] / fp, 4), "tax_note": f"{fl} provision for income taxes {mil(tx[i])} / pre-tax {mil(fp)} ({quarter} release)",
             "sales_growth": pct1(rev[j], rev[i]) if j else None, "prod": prod[i], "prod_pct": pct1(prod[j], prod[i]) if j else None, "pps": pps[i] if pps else None,
             "pps_pct": pct1(pps[j], pps[i]) if pps else None, "cash_b": round(cash[i] / 1000, 3), "fcf_b": round((cf[i] - capex) / 1000, 3),
             "fcf_note": f"operating cash flow {co}{mil(cf[i])} less capital expenditures and investments {mil(capex)} ({quarter} release)",
             "note": FYA[y][1], "eps_basis": BASIS[FYA[y][3]]}
        if q == 4:
            assert eps[i] == FYA[y][2], (quarter, eps[i])
            if fy == 2010:
                a["restates"] = {"2009": 3.28}
            if fy == 2012:
                assert (eps[4], rev[4]) == (5.14, S3["FY2012"]["2011"])
                a.update(restates={"2011": 5.75}, restates_revenue={"2011": round(rev[4] / 1000, 6)}, business_line=INDEP)
            d["fy_actual"] = a
        else:
            assert (eps[4], rev[4], prod[4]) == (5.33, S3["recast"]["2011"], OP["recast"]["prod"]["2011"]) and T["recast"]["eps"]["2011"] == 5.33
            a.update(eps=eps[4], eps_basis=BASIS["recast"], business_line=INDEP,
                     note=f"restated without Phillips 66 in this release's supplement: GAAP diluted EPS from continuing operations {usd(eps[4])} (adjusted earnings for the year are "
                          "given in dollars only, so nothing is derived); the years before are not restated in any filing yet and keep the refining business",
                     groups=[["Continuing operations (no segment revenue in the release)", round(rev[4] / 1000, 6), None]],
                     groups_basis=f"FY11 sales and other operating revenues without Phillips 66 ({quarter} release)")
            d["fy_restated"] = a
    d["rows"] = LAST_ROW[k0:]
    PR.append(d)
for p in PR:                                     # the full years in the releases against the annual filings that followed (the volumes within 3)
    a = p.get("fy_actual") or p.get("fy_restated")
    if a:
        k = "recast" if p.get("fy_restated") else f"FY{a['fy']}"
        v, y = V[1 + list(KF).index(k)], str(a["fy"])
        assert (a["eps"], a["revenue_usd_b"], a["margin"], a["tax_rate"], a["fcf_b"], a["cash_b"], a["diluted_shares_m"]) == (
            v["eps_normalized"][y], v["revenue_usd_b"][y], v["prev_fy_margin"], v["tax_rate"], v["fcf_b"], v["cash_b"], v["diluted_shares_m"][y]), (a, v)
        assert abs(a["prod"] - v["prev_fy_prod"]) <= 2 and (a["pps"] is None or abs(a["pps"] - v["prev_fy_pps"]) <= 3), (a["prod"], v["prev_fy_prod"], a["pps"], v["prev_fy_pps"])
f["prints"] += PR

# ── outlooks and interim updates: production volumes, display only ('q': the quarter an outlook covers, None: the year) ──────
UNUSED = "a production outlook, no input of method r2 (a volume, not revenue, EPS or a margin)"
G = []


def guide(fy, q, sid, doc, p, *qs):
    G.append({"fy": fy, "q": q, "published": D(sid), "source": sid, "doc": doc, "display": "' and '".join(quote(p, s) for s in qs), "unused": UNUSED})


src("CP52", "0001157523-10-000194", f"{C} 8-K: fourth-quarter interim update (exhibit 99)", "production of the quarter just ended, as the company estimates it")
src("CP53", "0001157523-12-001698", f"{C} 8-K: first-quarter interim update (exhibit 99)", "production of the quarter just ended, as the company estimates it")
I10, I12 = path("0001157523-10-000194", "EX-99*.rows.txt"), path("0001157523-12-001698", "EX-99*.rows.txt")
guide(2009, 4, "CP52", "interim update of 2010-01-19", I10, "Total fourth-quarter production on a barrel-of-oil equivalent (BOE) per day basis, excluding LUKOIL, is anticipated to be "
      "approximately 1.83 million BOE per day.")
guide(2010, None, "CP47", "FY2009 10-K", K7["FY2009"], "Our production in 2010, including the impact of anticipated dispositions, is expected to be in the range of 2.2 million BOE per day, "
      "similar to 2008 production levels.")
guide(2010, 4, "CP34", "Q3 2010 release", R(3, 2010), "ConocoPhillips expects fourth-quarter 2010 production to be approximately 1.71 million BOE per day.")
guide(2011, None, "CP48", "FY2010 10-K", K7["FY2010"], "Our production in 2011, excluding the impact of any additional dispositions, is expected to be approximately 1.7 million BOE per day.")
guide(2011, None, "CP38", "Q3 2011 release", R(3, 2011), "Full-year 2011 production is expected to be 1.61 million to 1.62 million BOE per day.")
guide(2012, None, "CP49", "FY2011 10-K", K7["FY2011"], "Our production in 2012, excluding the impact of any additional dispositions, is expected to be approximately 1.6 million BOED.")
guide(2012, 1, "CP53", "interim update of 2012-04-05", I12, "First-quarter average production is anticipated to be approximately 1.62 million barrels of oil equivalent (BOE) per day.",
      "This is consistent with previous guidance of 1.55 – 1.60 million BOE per day for the full year, which could vary depending on the timing of dispositions.")
guide(2012, None, "CP40", "Q1 2012 release", R(1, 2012), "Consistent with previous guidance, full-year production for 2012 is expected to be 1.55-1.60 million BOE per day, dependent on the "
      "timing of dispositions.")
guide(2012, None, "CP42", "Q3 2012 release", R(3, 2012), "Full-year 2012 production is expected to be 1.570 million to 1.580 million BOE per day.")
guide(2013, None, "CP43", "Q4 2012 release", R(4, 2012), "Full-year 2013 production from continuing operations is expected to be 1,475 to 1,525 MBOED.")
guide(2013, None, "CP51", "FY2012 10-K", K7["FY2012"], "Our production from continuing operations in 2013 is expected to be 1.475 million to 1.525 million BOED.")
guide(2013, None, "CP44", "Q1 2013 release", R(1, 2013), "Full-year 2013 production from continuing operations is expected to be 1,485 to 1,520 MBOED.")
guide(2013, None, "CP45", "Q2 2013 release", R(2, 2013), "Full-year 2013 production from continuing operations is expected to be 1,515 to 1,530 MBOED.")
guide(2013, None, "CP46", "Q3 2013 release", R(3, 2013), "Full-year 2013 production from continuing operations is expected to be 1,505 to 1,515 MBOED.")
f["guides"] += sorted(G, key=lambda g: g["published"])

# ── dividends and repurchases, each from the filing that states them ─────────────────────────────────────────────────────────
src("CP54", "0000950123-10-027466", f"{C} 8-K: share repurchases and the dividend (Item 7.01)", "a $5 billion repurchase plan; $0.55 a quarter")
src("CP55", "0001193125-13-316331", f"{C} 10-Q for the second quarter of 2013", "$0.69 a quarter")
D10, Q213 = path("0000950123-10-027466", "8-K__*.rows.txt"), path("0001193125-13-316331", "10-Q__*.rows.txt")


def div(sid, q, dq, cap):
    f["dividends"].append({"published": D(sid), "source": sid, "quarterly": q, "note": f"${q:.2f} a quarter: '{quote(*dq)}'" if isinstance(dq, tuple) else dq,
                           "capital": " and ".join(f"'{quote(*c)}'" for c in cap) + f"; dividend ${q:.2f} a quarter"})


div("CP47", 0.50, (K7["FY2009"], "In February 2010, we announced a quarterly dividend of 50 cents per share."),
    [(K7["FY2009"], "In response to this challenging business environment, ConocoPhillips announced several strategic initiatives in late 2009 designed to improve its financial position and "
      "increase returns on capital.")])
div("CP54", 0.55, (D10, "On March 24, 2010, the company also announced a quarterly dividend of 55 cents per share, payable June 1, 2010, to stockholders of record at the close of business "
                        "May 24, 2010."),
    [(D10, "On March 24, 2010, the company announced plans to repurchase up to a total of $5 billion of the company’s common stock over the next 24 months.")])
div("CP35", 0.55, "$0.55 a quarter (announced on March 24, 2010)", [(R(4, 2010), "spent $3.9 billion to repurchase 65 million of its own shares")])
div("CP48", 0.66, (K7["FY2010"], "In February 2011, we announced a 20 percent increase in the quarterly dividend rate to 66 cents per share."),
    [(K7["FY2010"], "We announced plans to raise $10 billion from asset dispositions through the end of 2011, reduce our debt and increase shareholder distributions.")])
div("CP49", 0.66, "$0.66 a quarter (announced in February 2011)",
    [(K7["FY2011"], "In December 2011, our Board authorized the additional purchase of up to $10 billion of our common stock over the next two years."),
     (K7["FY2011"], "This increased the share repurchase program from $15 billion to $25 billion.")])
div("CP41", 0.66, "$0.66 a quarter: '" + quote(R(2, 2012), "Paid quarterly dividend of 66 cents per share, consistent with pre-spinoff levels.") + "'",
    [(R(2, 2012), "Quarter-ending cash and debt reflect the impact of the Phillips 66 spinoff.")])
div("CP51", 0.66, "$0.66 a quarter: '" + quote(K7["FY2012"], "Paid quarterly dividends of 66 cents per share, consistent with pre-separation dividends.") + "'",
    [(K7["FY2012"], "repurchased 80 million shares of our common stock at a total cost of $5.1 billion")])
div("CP55", 0.69, (Q213, "In July 2013, we announced a 4.5 percent increase in the quarterly dividend rate to 69 cents per share."),
    [(R(2, 2013), "We also reaffirmed our commitment to shareholders, and confidence in our long-term plans, by increasing the dividend rate in July.")])
f["dividends"].sort(key=lambda d: d["published"])

# ── the LUKOIL stake, the separation and the disposals: text only, each from the filing that makes it public ─────────────────
src("CP56", "0000950123-11-065569", f"{C} 8-K: the plan to separate into two companies (exhibit 99.1)", "the plan to separate refining and marketing")
src("CP57", "0001193125-12-149905", f"{C} 8-K: the board approves the spin-off of Phillips 66 (exhibit 99.1)", "the ratio, the record date and the expected distribution date")
src("CP58", "0001193125-12-200896", f"{C} 8-K: the spin-off completed (exhibits 99.1 and 99.2)", "the distribution of 2012-04-30; the company after it")
A11, S12 = path("0000950123-11-065569", "EX-99.1__*.rows.txt"), path("0001193125-12-149905", "EX-99.1__*.rows.txt")
B12 = next(p for p in sorted(glob.glob(os.path.join(SP, "cop", "eightk", "0001193125-12-200896", "EX-99.*.rows.txt"))) if "it has completed the spinoff" in text(p)[0])
f["deals"] = [
    {"published": D("CP33"), "source": "CP33", "label": "LUKOIL:", "text": "'" + quote(R(2, 2010), "The remaining 60 percent owned by ConocoPhillips are depositary receipts and are expected to be sold in "
     "open market transactions or to LUKOIL by the end of 2011.") + "' (the stake is outside E&P production; its earnings and gains are in the figures as published)"},
    {"published": D("CP36"), "source": "CP36", "label": "LUKOIL and disposals:", "text": "'" + quote(R(1, 2011), "The company completed the sale of its OAO LUKOIL shares in the first quarter.") + "' and '"
     + quote(R(1, 2011), "Also during the quarter, the company announced plans to sell an additional $5 billion to $10 billion of noncore assets over the next two years.") + "'"},
    {"published": D("CP56"), "source": "CP56", "label": "separation planned:", "text": "'" + quote(A11, "ConocoPhillips’ board of directors has approved pursuing the separation of the company’s Refining & "
     "Marketing and Exploration & Production businesses into two stand-alone, publicly traded corporations via a tax-free spin of the refining and marketing business to ConocoPhillips "
     "shareholders.") + "' (pending: in no figure)"},
    {"published": D("CP57"), "source": "CP57", "label": "separation approved:", "text": "'" + quote(S12, "This distribution is expected to occur after market close on April 30, 2012.") + "' and '"
     + quote(S12, "ConocoPhillips shareholders will receive one share of Phillips 66 common stock for every two shares of ConocoPhillips common stock held at the close of business on the record "
             "date of April 16, 2012.") + "' (pending: in no figure)"},
    {"published": D("CP58"), "source": "CP58", "label": "separation completed:", "text": "'" + quote(B12, "With the completion of this transaction, ConocoPhillips is the world’s largest independent exploration "
     "and production (E&P) company, based on proved reserves and production of liquids and natural gas.") + "'"},
    {"published": D("CP43"), "source": "CP43", "label": "disposals:", "text": "'" + quote(R(4, 2012), "Following recently announced agreements to dispose of the company’s interests in the Kashagan Field "
     "and the Algeria and Nigeria business units, the associated earnings and production impacts for these assets have been reported as discontinued operations.") + "'"}]
FACTOR = 1.311791
ev = [v for v in chart["events"]["splits"].values() if dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat() == "2012-05-01"]
assert len(ev) == 1 and round(ev[0]["numerator"] / ev[0]["denominator"], 6) == FACTOR
f["distributions"].append(
    {"published": D("CP57"), "effective": "2012-05-01", "yahoo_factor": FACTOR, "source": "CP57", "kind": "spin-off", "of": P66, "business_line": INDEP,
     "note": "one Phillips 66 share for every two ConocoPhillips shares, distributed after the close of 2012-04-30; not a split: prices before 2012-05-01 stay as traded",
     "why": "Phillips 66, the refining, marketing, chemicals and most of the midstream business, was distributed to shareholders after the close of 2012-04-30",
     "eps_note": "with the refining, marketing and chemicals businesses, as no full year without them is public yet"})

# ── the price series against the 10-Ks' own NYSE tables ──────────────────────────────────────────────────────────────────────
QM = {"First": (1, 3), "Second": (4, 6), "Third": (7, 9), "Fourth": (10, 12)}
k_ = lambda d: FACTOR if d < "2012-05-01" else 1.0


def price_check(k, year):
    worst, p = 0, K7[k]
    for nth, y in enumerate((year, year - 1)):
        for name, (a, b) in QM.items():
            hi, lo, _ = row(p, name, 3, after=r"^High \| Low \| Dividends", nth=nth)
            ds = [d for d in TDAYS if d[:4] == str(y) and a <= int(d[5:7]) <= b]
            worst = max(worst, abs(max(PX[d][0] * k_(d) for d in ds) / hi - 1), abs(min(PX[d][1] * k_(d) for d in ds) / lo - 1))
    return round(worst * 100, 2)


for k, y in (("FY2009", 2009), ("FY2010", 2010), ("FY2011", 2011), ("FY2012", 2012)):
    f["price_check_pct"][f"2010-2013: {k} 10-K, {y - 1}-{y}"] = price_check(k, y)
    s = row(K7[k], f"Closing Stock Price at December 31, {y}", 1)[0]
    d = max(x for x in TDAYS if x <= f"{y}-12-31")
    f["price_check_pct"][f"2010-2013: close of {d} ({k} 10-K ${s:.2f})"] = round(abs(PX[d][2] * k_(d) / s - 1) * 100, 3)
print("largest gap between Yahoo's prices, as traded, and the 10-Ks', %:", {k: v for k, v in f["price_check_pct"].items() if "2010-2013" in k})
f["_doc"] = old["_doc"]
f["sources"] = dict(sorted(SOURCES.items(), key=lambda x: int(x[0][2:])))
assert dump(cut_back(f)) == dump(old), "an earlier fact changed"
js = dump(f)
with open(os.path.join(SP, "checklist_cop_2010.json"), "w") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
if A.check:
    same = open(A.out, encoding="utf-8").read() == js
    print("identical" if same else "DIFFERS")
    sys.exit(0 if same else 1)
with open(A.out, "w", encoding="utf-8") as fh:
    fh.write(js)
print("checklist strings:", sum(len(v) for v in CHECK.values()))
print("one-off tests (attributable income, charges, benefits):", TESTS)
for p in PR:
    print(p["quarter"], p["published"], p["sales_b"], p["sales_pct"], "prod", p["raw"]["prod_mboed"], p["prod_pct"], "pps", p["pps_pct"], "m", p["pretax_margin"], p["margin_bp"],
          "eps", p["eps_q"], p["eps_q_prior"], p["eps_pct"], p["cash_b"], p["debt_note"])
for v in V[1:]:
    print(v["published"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["groups"], v["prev_fy_margin"], v["tax_rate"], v["fcf_b"], v["prev_fy_prod"],
          v["prev_fy_prod_pct"], v["prev_fy_pps"], v["prev_fy_pps_pct"])
