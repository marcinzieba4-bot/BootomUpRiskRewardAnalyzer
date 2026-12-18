#!/usr/bin/env python3
"""Generate retro/facts/TMO.json (2008-2009) from Thermo Fisher Scientific Inc.'s own filings (edgar.py's converted documents).

Thermo Fisher Scientific Inc. (NYSE: TMO, CIK 97745; EDGAR's former name for the same registrant is Thermo Electron Corp, renamed at the
2006-11-09 merger with Fisher Scientific International Inc.). Every raw figure is read from its own filing: in the HTML filings (the
FY2005 10-K on, and every release) from its labelled row of a named table (the row text is kept in the fact and written to the verbatim
checklist); in the plain-text filings (the FY1998-FY2004 10-Ks and their annual-report exhibits) it is typed once with the snippet of the
filing that holds it, and the script asserts the snippet is there (whitespace, table rules, '|' and '$' flattened on both sides) and that
the typed figures are consecutive numbers in it. Every rate, margin, change and rule-T value is computed, never typed; every quoted
sentence is asserted present in its own filing word for word and written to the verbatim checklist (retro/tools/verbatim.py). Only
filings accepted on or before 2009-12-31 are read. The downloads (keep them outside the repo, e.g. in the session scratchpad):

    python3 retro/tools/edgar.py index 97745 <dir>
    python3 retro/tools/edgar.py fetch 97745 <dir> --from 1998-01-01 --to 2010-03-31 --forms 10-K 10-K405 10-K/A
    python3 retro/tools/edgar.py fetch 97745 <dir> --from 2006-10-01 --to 2010-03-31 --forms 8-K 8-K/A 10-Q

    python3 -I retro/generators/tmo/gen_tmo.py --filings <dir> [--out retro/facts/TMO.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_tmo.json

(The fetch reaches 2010-03-31 only so the listing is complete; nothing accepted after 2009-12-31 is read.) Later batches append to the
sheet with their own generator (gen_tmo_1013.py and on), asserting every fact written here unchanged.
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
_ap.add_argument("--out")
_ap.add_argument("--checklist")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
CUT = "2009-12-31"
CIK = 97745
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("TMO")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK = {}
TEXT = {}


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def flat(s):
    s = s.replace("|", " ").replace("$", " ")
    s = re.sub(r"\.{3,}", " ", s)
    s = re.sub(r"</?(S|C|TABLE|CAPTION|PAGE|FN|F\d)>", " ", s)
    s = " ".join(t for t in s.split() if not re.fullmatch(r"[-=_]{3,}", t))
    return s


def text(p):
    if p not in TEXT:
        with open(p, encoding="utf-8" if p.endswith(".rows.txt") else "latin-1", errors="replace") as fh:
            raw = fh.read()
        TEXT[p] = (re.sub(r"\s+", " ", raw), flat(raw), raw.splitlines())
    return TEXT[p]


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    assert re.sub(r"\s+", " ", s) in text(p)[0], (os.path.basename(p), s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def num(t):
    t = t.replace(",", "").replace("$", "").replace("%", "").rstrip("*").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


def S(p, snippet, *toks):
    """The snippet is in the plain-text filing p (flattened), and the typed figures are consecutive numbers in it; returns them."""
    f = flat(snippet)
    assert f in text(p)[1], (os.path.basename(p), snippet[:140])
    words = f.split()
    n = len(toks)
    assert any(words[i:i + n] == list(toks) for i in range(len(words) - n + 1)), (snippet[:100], toks)
    CHECK.setdefault(p + "#flat", []).append(snippet)
    return [num(t) for t in toks]


def cells(line):
    line = re.sub(r"\(([\d.,]+) \| \)%?", r"(\1)", line)
    return [c.strip() for c in line.split("|")]


NUMCELL = re.compile(r"^\(?-?[\d,]*\.?\d+\)?%?$|^[—–-]%?$")


def row(p, label, anchor=None, after=None, n=None, nth=1):
    """The nth row of a converted HTML filing whose first cell matches `label` (a regex), at or after the first line matching
    `anchor` (and then `after`), whose other cells are numbers; returns (numbers, the row's text). The row goes to the checklist."""
    lines = text(p)[2]
    i = 0
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(lines)) if re.search(a, lines[k]))
    seen = 0
    for k in range(i, len(lines)):
        cs = cells(lines[k])
        if re.fullmatch(label, cs[0]) and len(cs) > 1 and all(NUMCELL.match(c) for c in cs[1:] if c):
            vals = [num(c) for c in cs[1:] if c and not c.endswith("%")]
            if n is None or len(vals) == n:
                seen += 1
                if seen == nth:
                    CHECK.setdefault(p, []).append(lines[k])
                    return vals, lines[k]
    raise AssertionError((os.path.basename(p), label, anchor, after, nth))


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day;
    a time of exactly 00:00 ET (EDGAR gives the date only) counts as before the open."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
    if (t.hour, t.minute) == (0, 0) or r[1].endswith("T05:00:00.000Z") or r[1].endswith("T04:00:00.000Z"):
        when = f"filed {r[0]} (EDGAR gives the filing date only; counted as before the open)"
        day = r[0]
    elif (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    elif (t.hour, t.minute) < (16, 0):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    assert day <= CUT
    return day, when


SOURCES = {}


def src(sid, acc, title, supports):
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct2 = lambda a, b: round((b / a - 1) * 100 + 0.0, 2)
pct1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)

# ── sources ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────
# the 10-Ks (FY1998-FY2001: the financial statements are in exhibit 13, the annual report; the 10-K body for the cover's fiscal year)
TK = {
    1998: ("TF1", "0000097745-99-000017", "EX-13__3"), 1999: ("TF2", "0000097745-00-000027", "EX-13__6"),
    2000: ("TF3", "0000097745-01-000012", "EX-13__0008.txt"), 2001: ("TF4", "0000097745-02-000016", "EX-13__tmok01ex13.txt"),
    2002: ("TF5", "0000097745-03-000034", "10-K__tmok02.txt"), 2003: ("TF6", "0000097745-04-000036", "10-K__tmok03.txt"),
    2004: ("TF7", "0000097745-05-000045", "10-K__tmok04.txt"), 2005: ("TF8", "0000097745-06-000048", "10-K__tmok2005.rows.txt"),
    2006: ("TF9", "0000097745-07-000053", "10-K__tmok2006.rows.txt"), 2007: ("TF10", "0000097745-08-000043", "10-K__tmok2007.rows.txt"),
    2008: ("TF11", "0000097745-09-000011", "10-K__tmok08.rows.txt"),
}
TK_SUPPORTS = {
    1998: "rule T: the 1996-1997 pre-tax margin (the statement of income, the company before its 1999-2001 reorganization)",
    1999: "rule T: the 1997-1998 pre-tax margin (the statement of operations); the fiscal year ended January 1, 2000",
    2000: "rule T: 1996-2000 revenues, operating income and gross profit (Selected Financial Information), the 1998-1999 pre-tax margin, "
          "1999's revenue change excluding acquisitions, divestitures and currency translation",
    2001: "the FY1997 diluted EPS from continuing operations; rule T: 1997-2001 revenues and operating income (Selected Financial "
          "Information), the 1999-2000 pre-tax margin, 2000's revenue change excluding acquisitions, divestitures and currency translation; "
          "the 1999 pre-tax income from continuing operations",
    2002: "the FY1998 diluted EPS from continuing operations; rule T: 1998-2002 revenues and operating income (Item 6), the 2000-2001 "
          "pre-tax margin, 2001's revenue change excluding acquisitions, divestitures and currency translation; 2000 diluted shares",
    2003: "the FY1999 diluted EPS from continuing operations and its listed items; rule T: 1999-2003 revenues and operating income "
          "(Item 6), the 2001-2002 pre-tax margin, 2002's revenue change excluding acquisitions, divestitures and currency translation; "
          "2001 diluted shares",
    2004: "the FY2000 diluted EPS and revenues; rule T: 2000-2004 revenues and operating income (Item 6), the 2002-2003 pre-tax margin, "
          "2003's revenue change excluding acquisitions, divestitures and currency translation; 2002 diluted shares",
    2005: "the FY2001 diluted EPS, revenues and listed items; rule T: 2001-2005 revenues and operating income (Item 6), the 2003-2004 "
          "pre-tax margin, 2004's revenue change excluding acquisitions, divestitures and currency translation; 2003 diluted shares",
    2006: "history vintage FY2006; rule T: 2002-2006 revenues and operating income (Item 6), the 2004-2006 pre-tax margin, 2005's and "
          "2006's revenue change excluding acquisitions, divestitures and currency translation",
    2007: "history vintage FY2007",
    2008: "history vintage FY2008",
}
D, SID = {}, {}
for y, (sid, acc, pat) in TK.items():
    D[y] = path(acc, pat)
    SID[y] = src(sid, acc, f"{'Thermo Electron Corporation' if y < 2006 else 'Thermo Fisher Scientific Inc.'} FY{y} {ROWS[acc][2]}"
                 + (" (exhibit 13, the annual report)" if y <= 2001 else ""), TK_SUPPORTS[y])
B1999 = path("0000097745-00-000027", "10-K__1")      # the FY1999 10-K's body (its cover's fiscal year end)
REL = {  # the earnings releases (8-K Item 2.02, exhibit 99.1)
    "Q4 2006": ("TF12", "0000097745-07-000049"), "Q1 2007": ("TF13", "0000097745-07-000068"),
    "Q2 2007": ("TF14", "0000097745-07-000097"), "Q3 2007": ("TF15", "0000097745-07-000217"),
    "Q4 2007": ("TF16", "0000097745-08-000018"), "Q1 2008": ("TF17", "0000097745-08-000088"),
    "Q2 2008": ("TF18", "0000097745-08-000105"), "Q3 2008": ("TF19", "0000097745-08-000117"),
    "Q4 2008": ("TF20", "0000097745-09-000004"), "Q1 2009": ("TF21", "0000097745-09-000013"),
    "Q2 2009": ("TF22", "0000097745-09-000034"), "Q3 2009": ("TF23", "0000097745-09-000044"),
}
RP = {}
for q, (sid, acc) in REL.items():
    RP[q] = path(acc, "EX-99*.rows.txt")
    src(sid, acc, f"Thermo Fisher Scientific {q} earnings release (8-K Item 2.02, exhibit 99.1)",
        f"the {q} print: the statement of income, the revenue growth and its currency and acquisition components, the outlook")
RECAST = ("TF24", "0000097745-09-000032")             # the 8-K updating the FY2008 10-K (FSP APB No. 14-1 and FSP EITF 03-6-1)
RC = {k: path(RECAST[1], f"EX-99.{i}*.rows.txt") for i, k in ((1, "item6"), (2, "mdna"), (3, "fs"))}
src(RECAST[0], RECAST[1], "Thermo Fisher Scientific 8-K updating the FY2008 10-K (Item 8.01, exhibits 99.1-99.3: Items 6, 7 and 8 "
    "recast)", "history vintage FY2008 recast: FSP APB No. 14-1 and FSP EITF 03-6-1 adopted 2009-01-01, 2006-2008 restated")

# the 8-Ks that add nothing (read by their items and exhibits; none states a guided number): officers and directors (5.02: 2007-03-01,
# 2007-04-13, 2007-05-14, 2007-07-13, 2008-03-10, 2008-04-10, 2008-05-19, 2008-05-22, 2008-05-28, 2008-06-30, 2008-09-19, 2009-02-27,
# 2009-03-27, 2009-05-27, 2009-09-15, 2009-11-25), by-laws (5.03: 2007-01-19, 2007-11-15), a 2.06 impairment (2007-06-01), the Biosite
# contract termination (8.01, 2009-11-10), the senior notes (8.01 and 1.01/2.03: 2009-11-13, 2009-11-20) and the convertible notes
# tender and the senior subordinated notes redemption (8.01: 2009-12-17, 2009-12-18)
quote(path("0000950123-09-060545", "8-K__*.rows.txt"), "has elected to terminate its contract with the Company covering Biosite products")
quote(path("0000950123-09-071610", "8-K__*.rows.txt"), "announcing that it has determined the final purchase price offered by the Company")

# ── the one-off test (the AAPL FY2002 test and its mirror), on the items each year's latest Item 6 lists, against its income from
# continuing operations (the OKE FY2001 encoding: listed items as the filing lists them; charges and gains summed, the CB and NEM rule) ──
ITEMS = {}
_i99 = S(D[2003], "(e) Reflects a $65.2 million pre-tax charge for restructuring and other costs", "65.2")
_c99 = S(D[2003], "Income from Continuing Operations Before Cumulative Effect of Change in Accounting Principle 172.7 194.4 50.7 62.6 "
                  "38.8", "172.7", "194.4", "50.7", "62.6", "38.8")
_e99 = S(D[2003], "Diluted 1.04 1.12 .28 .36 .23", "1.04", "1.12", ".28", ".36", ".23")
ITEMS[1999] = {"charges_m": _i99[0], "gains_m": 0.0, "income_m": _c99[4], "eps": _e99[4], "source": SID[2003]}
_i01 = S(D[2005], "(e) | Reflects a $107.4 million pre-tax charge for restructuring and other costs; $38.3 million of goodwill amortization "
                  "expense; $35.1 million of pre-tax gains from the sale of shares of FLIR;", "107.4")
_g01 = S(D[2005], "$35.1 million of pre-tax gains from the sale of shares of FLIR", "35.1")
ITEMS[2001] = {"charges_m": _i01[0], "gains_m": _g01[0], "income_m": None, "eps": None, "source": SID[2005]}
quote(D[2005], "$38.3 million of goodwill amortization expense")
# the pre-tax income of 1999 (the latest statement that prints it, the FY2001 annual report), shown beside the test
_pt99 = S(D[2001], "Change in Accounting Principle 70,681 184,831 124,759", "70,681", "184,831", "124,759")

# ── the history: each year from the latest filing that reports it (Item 6), diluted EPS from continuing operations before the
# extraordinary item and the cumulative effect (GAAP: every adjusted EPS of the company also removes the recurring amortization of
# acquisition-related intangible assets, the AVGO, PFE and V rule) ──
OLD = {}   # year -> (revenue $M, operating income $M, EPS, income from continuing operations $M, source)
_r97 = S(D[2001], "Revenues $2,188.2 $2,280.5 $2,294.6 $1,880.9 $1,811.5", "2,188.2", "2,280.5", "2,294.6", "1,880.9", "1,811.5")
_o97 = S(D[2001], "Operating Income 34.2 266.0 182.1 191.3 235.5", "34.2", "266.0", "182.1", "191.3", "235.5")
_n97 = S(D[2001], "Change in Accounting Principle 49.6 62.0 37.3 93.8 142.4", "49.6", "62.0", "37.3", "93.8", "142.4")
_e97 = S(D[2001], "Diluted .27 .36 .22 .55 .87", ".27", ".36", ".22", ".55", ".87")
OLD[1997] = (_r97[4], _o97[4], _e97[4], _n97[4], SID[2001])
_r98 = S(D[2002], "Revenues $2,086.4 $2,188.2 $2,280.5 $2,294.6 $1,880.9", "2,086.4", "2,188.2", "2,280.5", "2,294.6", "1,880.9")
_o98 = S(D[2002], "Operating Income 155.5 34.2 266.0 182.1 191.3", "155.5", "34.2", "266.0", "182.1", "191.3")
_n98 = S(D[2002], "Principle 195.3 49.6 62.0 37.3 93.8", "195.3", "49.6", "62.0", "37.3", "93.8")
_e98 = S(D[2002], "Diluted 1.12 .27 .36 .22 .55", "1.12", ".27", ".36", ".22", ".55")
OLD[1998] = (_r98[4], _o98[4], _e98[4], _n98[4], SID[2002])
_r99 = S(D[2003], "Revenues $2,097.1 $2,086.4 $2,188.2 $2,280.5 $2,294.6", "2,097.1", "2,086.4", "2,188.2", "2,280.5", "2,294.6")
_o99 = S(D[2003], "Operating Income 184.8 155.5 34.2 266.0 182.1", "184.8", "155.5", "34.2", "266.0", "182.1")
OLD[1999] = (_r99[4], _o99[4], _e99[4], _c99[4], SID[2003])
_r00 = S(D[2004], "Revenues $2,206.0 $1,899.4 $1,849.4 $1,916.2 $2,033.8", "2,206.0", "1,899.4", "1,849.4", "1,916.2", "2,033.8")
_o00 = S(D[2004], "Operating Income 237.5 187.4 169.9 82.4 253.6", "237.5", "187.4", "169.9", "82.4", "253.6")
_n00 = S(D[2004], "of Change in Accounting Principle 218.4 175.2 203.4 76.0 54.4", "218.4", "175.2", "203.4", "76.0", "54.4")
_e00 = S(D[2004], "Diluted 1.31 1.05 1.17 .41 .31", "1.31", "1.05", "1.17", ".41", ".31")
OLD[2000] = (_r00[4], _o00[4], _e00[4], _n00[4], SID[2004])
_r01, _t01 = row(D[2005], r"Revenues", r"^Item 6\. \| Selected Financial Data")
_o01, _ = row(D[2005], r"Operating Income", r"^Item 6\. \| Selected Financial Data")
_n01, _ = row(D[2005], r"Income from Continuing Operations Before Cumulative Effect of Change in Accounting Principle",
              r"^Item 6\. \| Selected Financial Data")
_e01, _ = row(D[2005], r"Diluted", r"^Item 6\. \| Selected Financial Data")
OLD[2001] = (_r01[4], _o01[4], _e01[4], _n01[4], SID[2005])
ITEMS[2001].update(income_m=_n01[4], eps=_e01[4])


def item6(y, p=None):
    """Item 6 of the FY2006-FY2008 10-Ks (or a recast exhibit): five years of revenues, operating income, income and diluted EPS from
    continuing operations."""
    p = p or D[y]
    a = r"^Item 6\. \| Selected Financial Data"
    rv, t1 = row(p, r"Revenues", a)
    oi, t2 = row(p, r"Operating Income", a)
    ni, t3 = row(p, r"Income from Continuing Operations", a)
    ep, t4 = row(p, r"Diluted", a)
    yrs = [y - i for i in range(5)]
    return ({k: v for k, v in zip(yrs, rv)}, {k: v for k, v in zip(yrs, oi)}, {k: v for k, v in zip(yrs, ni)},
            {k: v for k, v in zip(yrs, ep)}, [t1, t2, t3, t4])


I6 = {y: item6(y) for y in (2006, 2007, 2008)}
I6R = item6(2008, RC["item6"])
assert I6[2006][3] == {2006: .82, 2005: 1.21, 2004: 1.31, 2003: 1.05, 2002: 1.17}, I6[2006][3]
assert I6[2007][3][2007] == 1.76 and I6[2008][3][2008] == 2.27, (I6[2007][3], I6[2008][3])
assert I6R[3] == {2008: 2.24, 2007: 1.73, 2006: .81, 2005: 1.21, 2004: 1.31}, I6R[3]     # FSP APB 14-1 restates 2006-2008
assert I6R[0] == I6[2008][0] and I6R[1] == I6[2008][1], "the recast changes no revenue or operating income"

# the items Item 6 lists for 2002-2008 (each year's latest 10-K): none comes near the test (the largest, 2006's $123.3M restructuring
# and $36.7M accelerated vesting charges, $160.0M against $166.3M of income; 2002's $111.4M FLIR gains less its $46.2M charge, a net
# $65.2M benefit against $138.2M of income without it)
quote(D[2006], "(a) | Reflects completion of the merger with Fisher on November 9, 2006, including issuance of common stock. Also reflects "
               "a $123.3 million pre-tax charge for restructuring and other costs; a charge of $36.7 million for acceleration of vesting "
               "of equity-based compensation as a result of the Fisher merger")
quote(D[2006], "(e) | Reflects a $46.2 million pre-tax charge for restructuring and other costs; $111.4 million of pre-tax gains from the "
               "sale of shares of FLIR")
ITEMS[2006] = {"charges_m": 123.3 + 36.7, "gains_m": 0.0, "income_m": I6[2006][2][2006], "eps": I6[2006][3][2006], "source": SID[2006]}
ITEMS[2002] = {"charges_m": 46.2, "gains_m": 111.4, "income_m": I6[2006][2][2002], "eps": I6[2006][3][2002], "source": SID[2006]}
TEST = {}
for y, it in sorted(ITEMS.items()):
    net = round(it["charges_m"] - it["gains_m"], 1)
    distorted = net > it["income_m"] or (-net > it["income_m"] + net if net < 0 else False)
    TEST[y] = {**it, "net_charges_m": net, "distorted": distorted}
assert [y for y, t in TEST.items() if t["distorted"]] == [1999], TEST
WHY1999 = (f"distorted by the AAPL FY2002 test: its diluted EPS from continuing operations is ${TEST[1999]['eps']:.2f} (the FY2003 10-K, "
           f"Item 6, the latest filing that reports the year), and the year's listed '${TEST[1999]['charges_m']:.1f} million pre-tax charge "
           f"for restructuring and other costs' exceeds its ${TEST[1999]['income_m']:.1f} million income from continuing operations (the "
           f"OKE FY2001 encoding: the items as the filing lists them against the year's income; ${_pt99[2]:,.1f}K of pre-tax income on "
           f"the FY2001 annual report's basis); no filing publishes the year's EPS excluding only them (the company's later adjusted "
           f"figures also remove the recurring amortization of acquisition-related intangible assets); a distorted year that is not the "
           f"latest takes the years before it (the ACN FY02 rule), so the history starts with FY2000 and the P/E window on 2000-01-02, "
           f"the day after the fiscal year that ended on January 1, 2000 (the FY1999 10-K's cover)")
quote(B1999, "fiscal year ended January 1, 2000")
NOTE2001 = (f"FY01 kept at ${TEST[2001]['eps']:.2f}: the year's listed '${TEST[2001]['charges_m']:.1f} million pre-tax charge for "
            f"restructuring and other costs' less its '${TEST[2001]['gains_m']:.1f} million of pre-tax gains from the sale of shares of "
            f"FLIR' (${TEST[2001]['net_charges_m']:.1f}M, the CB and NEM sum) is under its ${TEST[2001]['income_m']:.1f}M income from "
            f"continuing operations (the FY2005 10-K, Item 6); goodwill amortization recurred until SFAS No. 142")
NOTE2006 = (f"FY06 kept at GAAP: the merger year's listed $123.3M restructuring and $36.7M accelerated vesting charges ($160.0M) are "
            f"under its ${TEST[2006]['income_m']:.1f}M income from continuing operations")

# fiscal years: the Saturday nearest December 31 through 2002, December 31 from 2003 (FY2006 10-K, Item 6)
FYE = {2000: "2000-12-30", 2001: "2001-12-29", 2002: "2002-12-28"}
quote(D[2000], "December 30, 2000")
quote(D[2001], "December 29, 2001")
quote(D[2002], "December 28, 2002")
FY_RULE = quote(D[2006], "Through 2002, the company had a fiscal year end ending the Saturday nearest December 31. In 2003, the company "
                         "changed its year end to December 31.")

# diluted shares (millions): each year from the latest statement of income that prints it (three years each)
SH_OLD = {}
_s00 = S(D[2002], "Diluted 186,611 183,916 170,519", "186,611", "183,916", "170,519")
_s01 = S(D[2003], "Diluted 170,730 186,611 183,916", "170,730", "186,611", "183,916")
_s02 = S(D[2004], "Diluted 167,641 170,730 186,611", "167,641", "170,730", "186,611")
SH_OLD[2000] = (round(_s00[2] / 1000, 1), SID[2002])
SH_OLD[2001] = (round(_s01[2] / 1000, 1), SID[2003])
SH_OLD[2002] = (round(_s02[2] / 1000, 1), SID[2004])
_s05, _ = row(D[2005], r"Diluted", r"^CONSOLIDATED STATEMENT OF INCOME", after=r"^Weighted Average Shares")
SH_OLD[2003] = (round(_s05[2] / 1000, 1), SID[2005])


def shares(y, p=None, unit=1000):
    v, t = row(p or D[y], r"Diluted", r"^CONSOLIDATED STATEMENT OF INCOME", after=r"^Weighted Average Shares")
    return {y - i: round(v[i] / unit, 1) for i in range(3)}, t


SH = {2006: shares(2006)[0], 2007: shares(2007, unit=1)[0], 2008: shares(2008, unit=1)[0]}
SHR = shares(2008, RC["fs"], unit=1)[0]

# ── rule T over 1997-2006 (the decade of the vintage public on 2008-01-04): each annual change from the latest filing published by
# then that tabulates both years, as tabulated (seams in, as published: the 1999-2004 reorganization, the businesses spun off, sold
# and discontinued, Spectra-Physics discontinued from the FY2004 10-K, the Fisher merger in 2006) ──
RT = {k: {"unit": u, "lower_is_better": False, "values": {}, "raw": {}}
      for k, u in (("organic", 1), ("eps", 1), ("sales", 1), ("op_margin", 10), ("pretax_margin", 10))}


def rt(k, y, f, value, raw):
    RT[k]["values"][str(y)] = value
    RT[k]["raw"][str(y)] = {"source": SID[f], **raw}


# revenues and operating income: Item 6 (Selected Financial Information in the annual report through FY2001)
_r00x = S(D[2000], "Revenues $2,280.5 $2,294.6 $1,880.9 $1,811.5 $1,412.2", "2,280.5", "2,294.6", "1,880.9", "1,811.5", "1,412.2")
_o00x = S(D[2000], "Operating Income 266.0 182.1 191.3 235.5 139.0", "266.0", "182.1", "191.3", "235.5", "139.0")
I6OLD = {2000: ({2000 - i: _r00x[i] for i in range(5)}, {2000 - i: _o00x[i] for i in range(5)}),
         2001: ({2001 - i: _r97[i] for i in range(5)}, {2001 - i: _o97[i] for i in range(5)}),
         2002: ({2002 - i: _r98[i] for i in range(5)}, {2002 - i: _o98[i] for i in range(5)}),
         2003: ({2003 - i: _r99[i] for i in range(5)}, {2003 - i: _o99[i] for i in range(5)}),
         2004: ({2004 - i: _r00[i] for i in range(5)}, {2004 - i: _o00[i] for i in range(5)}),
         2005: ({2005 - i: _r01[i] for i in range(5)}, {2005 - i: _o01[i] for i in range(5)}),
         2006: (I6[2006][0], I6[2006][1])}
for y in range(1997, 2007):
    f = max(k for k, (rv, _) in I6OLD.items() if y in rv and y - 1 in rv)
    rv, oi = I6OLD[f]
    rt("sales", y, f, pct2(rv[y - 1], rv[y]), {"revenues_m": [rv[y - 1], rv[y]],
                                                "rows": f"Item 6 of the FY{f} 10-K: Revenues {rv[y - 1]:,.1f} ({y - 1}), {rv[y]:,.1f} ({y})"})
    m0, m1 = round(oi[y - 1] / rv[y - 1] * 100, 2), round(oi[y] / rv[y] * 100, 2)
    rt("op_margin", y, f, round((m1 - m0) * 100, 1), {"margin_pct": [m0, m1], "oi_m": [oi[y - 1], oi[y]], "revenues_m": [rv[y - 1], rv[y]],
                                                      "rows": f"Item 6 of the FY{f} 10-K: Operating Income {oi[y - 1]:,.1f} and "
                                                              f"{oi[y]:,.1f}"})
# the pre-tax margin: income from continuing operations before income taxes (and minority interest) on revenues, from the latest
# statement of income that prints both years
PT = {}
_a = S(D[1998], "3,867,596 3,558,320 2,932,558", "3,867,596", "3,558,320", "2,932,558")
_b = S(D[1998], "Income Before Income Taxes, Minority Interest, and Extraordinary 391,510 488,467 374,551", "391,510", "488,467", "374,551")
PT[1998] = ({1998: _a[0], 1997: _a[1], 1996: _a[2]}, {1998: _b[0], 1997: _b[1], 1996: _b[2]})
_a = S(D[1999], "Revenues (Note 14) $2,471,193 $2,055,805 $1,979,602", "2,471,193", "2,055,805", "1,979,602")
_b = S(D[1999], "Income from Continuing Operations Before Income Taxes, Minority 37,486 254,493 353,121", "37,486", "254,493", "353,121")
PT[1999] = ({1999: _a[0], 1998: _a[1], 1997: _a[2]}, {1999: _b[0], 1998: _b[1], 1997: _b[2]})
_a = S(D[2000], "Revenues (Notes 14 and 15) $2,280,522 $2,294,620 $1,880,906", "2,280,522", "2,294,620", "1,880,906")
_b = S(D[2000], "Effect of Change in Accounting Principle 184,831 124,759 216,482", "184,831", "124,759", "216,482")
PT[2000] = ({2000: _a[0], 1999: _a[1], 1998: _a[2]}, {2000: _b[0], 1999: _b[1], 1998: _b[2]})
_a = S(D[2001], "Revenues (Notes 3 and 16) $2,188,210 $2,280,522 $2,294,620", "2,188,210", "2,280,522", "2,294,620")
PT[2001] = ({2001: _a[0], 2000: _a[1], 1999: _a[2]}, {2001: _pt99[0], 2000: _pt99[1], 1999: _pt99[2]})
_a = S(D[2002], "Revenues (Notes 3 and 16) $2,086,355 $2,188,210 $2,280,522", "2,086,355", "2,188,210", "2,280,522")
_b = S(D[2002], "Principle 287,986 70,681 184,831", "287,986", "70,681", "184,831")
PT[2002] = ({2002: _a[0], 2001: _a[1], 2000: _a[2]}, {2002: _b[0], 2001: _b[1], 2000: _b[2]})
_a = S(D[2003], "Revenues (Notes 1 and 3) $2,097,135 $2,086,355 $2,188,210", "2,097,135", "2,086,355", "2,188,210")
_b = S(D[2003], "Interest, and Cumulative Effect of Change in Accounting Principle 218,633 286,494 72,379", "218,633", "286,494", "72,379")
PT[2003] = ({2003: _a[0], 2002: _a[1], 2001: _a[2]}, {2003: _b[0], 2002: _b[1], 2001: _b[2]})
_a = S(D[2004], "Revenues (Notes 1 and 3) $2,205,995 $1,899,378 $1,849,360", "2,205,995", "1,899,378", "1,849,360")
_b = S(D[2004], "Income from Continuing Operations Before Provision for Income Taxes 259,219 222,631 301,362", "259,219", "222,631",
       "301,362")
PT[2004] = ({2004: _a[0], 2003: _a[1], 2002: _a[2]}, {2004: _b[0], 2003: _b[1], 2002: _b[2]})
for f in (2005, 2006):
    a_, _ = row(D[f], r"Revenues \(Notes 1 and 3\)", r"^CONSOLIDATED STATEMENT OF INCOME")
    b_, _ = row(D[f], r"Income from Continuing Operations Before Provision for Income Taxes", r"^CONSOLIDATED STATEMENT OF INCOME")
    PT[f] = ({f - i: a_[i] for i in range(3)}, {f - i: b_[i] for i in range(3)})
for y in range(1997, 2007):
    f = max(k for k, (rv, _) in PT.items() if y in rv and y - 1 in rv)
    rv, pt = PT[f]
    m0, m1 = round(pt[y - 1] / rv[y - 1] * 100, 2), round(pt[y] / rv[y] * 100, 2)
    rt("pretax_margin", y, f, round((m1 - m0) * 100, 1), {"margin_pct": [m0, m1], "pretax_k": [pt[y - 1], pt[y]],
                                                          "revenues_k": [rv[y - 1], rv[y]],
                                                          "rows": f"the FY{f} statement of income: pre-tax income {pt[y - 1]:,.0f} and "
                                                                  f"{pt[y]:,.0f} on revenues {rv[y - 1]:,.0f} and {rv[y]:,.0f} (thousands)"})
# the revenue change excluding acquisitions, divestitures and currency translation, as each year's latest 10-K states it (company-wide
# statements from 1999; the FY1998 and FY1999 10-Ks state it by segment only)
ORG = [
    (1999, 2000, "Excluding the effects of acquisitions, divestitures, and currency translation, revenues decreased $68.7 million, or 4%.",
     -4),
    (2000, 2001, "Excluding the effect of acquisitions, divestitures, and currency translation, revenues increased $146.6 million, or 7%.",
     7),
    (2001, 2002, "Excluding the effect of acquisitions, divestitures, and currency translation, revenues increased $113.5 million, or 5%.",
     5),
    (2002, 2003, "In addition to the changes in revenue resulting from currency translation, acquisitions, and divestitures, revenue "
                 "decreased $101.3 million, or 5%, primarily due to lower demand", -5),
    (2003, 2004, "In addition to the changes in revenue resulting from currency translation, divestitures, and acquisitions, revenues "
                 "decreased $57.7 million, or 3%, primarily due to lower demand", -3),
    (2004, 2005, "In addition to the changes in revenue resulting from currency translation, acquisitions and divestitures, revenues "
                 "increased $80.1 million, or 4%, primarily due to increased demand", 4),
    (2005, 2006, "Aside from the effect of acquisitions, net of divestitures, and currency translation, revenues increased $94 million (4%) "
                 "primarily due to increased demand", 4),
    (2006, 2006, "Aside from the effect of acquisitions, net of divestitures, and currency translation, revenues increased $163 million "
                 "(6%) primarily due to increased demand", 6),
]
for y, f, s, v in ORG:
    quote(D[f], s)
    assert re.search(rf"\b{abs(v)}%", s) and (("decreased" in s) == (v < 0)), (y, s)
    rt("organic", y, f, float(v), {"organic_pct": float(v), "rows": s})

# ── the prints: every figure from the release's statement of income (three months; the year-ago column as the release shows it), the
# revenue growth and its currency and acquisition components from the release's first paragraphs ──
PR = [(f"Q{q} {y}", y, q, f"Q{q % 4 + 1} {y + (1 if q == 4 else 0)} print")
      for y, q in ((2006, 4), (2007, 1), (2007, 2), (2007, 3), (2007, 4), (2008, 1), (2008, 2), (2008, 3), (2008, 4), (2009, 1),
                   (2009, 2), (2009, 3))]
SI = r"^Consolidated Statement of Income"
# (quarter: the release's sentence(s), stated growth, currency, acquisitions net of divestitures, basis)
COMP = {
    "Q4 2006": (["Pro forma revenues grew 11% to $2.35 billion in the fourth quarter of 2006, versus $2.12 billion in the 2005 quarter.",
                 "Acquisitions (including those by Fisher prior to the merger) contributed 3% of the growth, and currency translation "
                 "increased revenues by 3%."], 11, 3, 3, "pro forma, as if Thermo and Fisher had been combined in both periods"),
    "Q1 2007": (["Revenues grew 11.5% over pro forma 2006 revenues of $2.10 billion.",
                 "Acquisitions (including those by Fisher prior to the merger) contributed 3% of the growth, and currency translation "
                 "increased revenues by 2%."], 11.5, 2, 3, "against pro forma 2006"),
    "Q2 2007": (["Second quarter revenues grew 9% over pro forma 2006 revenues of $2.19 billion.",
                 "Acquisitions (including those by Fisher prior to the merger) contributed 1% of the growth, and currency translation "
                 "increased revenues by 2%."], 9, 2, 1, "against pro forma 2006"),
    "Q3 2007": (["Third quarter revenues grew 7% over pro forma 2006 revenues of $2.24 billion.",
                 "Currency translation increased revenues by 2% and there was no material effect from acquisitions, net of divestitures."],
                7, 2, 0, "against pro forma 2006"),
    "Q4 2007": (["Fourth quarter 2007 revenues grew 12% to $2.62 billion, over pro forma 2006 revenues of $2.35 billion.",
                 "Currency translation increased revenues by 4%, and acquisitions, net of divestitures, increased revenues by 2%."],
                12, 4, 2, "against pro forma 2006"),
    "Q1 2008": (["reported that revenues increased 9% to a record $2.55 billion in the first quarter of 2008, over $2.34 billion in the "
                 "2007 quarter.", "Currency translation increased revenues by 4%, and acquisitions, net of divestitures, increased "
                 "revenues by 1%."], 9, 4, 1, "as reported"),
    "Q2 2008": (["reported that revenues increased 14% to a record $2.71 billion in the second quarter of 2008, over $2.39 billion in the "
                 "2007 quarter.", "Currency translation increased revenues by 4%, and acquisitions, net of divestitures, increased "
                 "revenues by 2%."], 14, 4, 2, "as reported"),
    "Q3 2008": (["reported that revenues increased 8% to a record $2.59 billion in the third quarter of 2008, over $2.40 billion in the "
                 "2007 quarter.", "Currency translation increased revenues by 1.5%, and acquisitions, net of divestitures, increased "
                 "revenues by 3%."], 8, 1.5, 3, "as reported"),
    "Q4 2008": (["reported that revenues increased 1% to a record $2.65 billion in the fourth quarter of 2008, compared with $2.62 billion "
                 "in the 2007 quarter.", "The quarterly revenue growth reflects the negative impact of currency translation, which "
                 "lowered revenues by 4%, offset by the positive effect of acquisitions, net of divestitures, which increased revenues by "
                 "1%."], 1, -4, 1, "as reported"),
    "Q1 2009": (["reported that revenues decreased 12% to $2.26 billion in the first quarter of 2009, compared with $2.55 billion in the "
                 "2008 quarter.", "These results reflect the negative impact of foreign currency translation, which lowered revenues by "
                 "5%.", "Acquisitions, net of divestitures, had no material effect on revenues for the quarter."], -12, -5, 0,
                "as reported"),
    "Q2 2009": (["reported that revenues decreased 8% to $2.48 billion in the second quarter of 2009, compared with $2.71 billion in the "
                 "2008 quarter.", "These results reflect the negative impact of foreign currency translation, which lowered revenues by "
                 "4%.", "Acquisitions, net of divestitures, increased revenues by 1%."], -8, -4, 1, "as reported"),
    "Q3 2009": (["reported that revenues decreased 2% to $2.53 billion in the third quarter of 2009, compared with $2.59 billion in the "
                 "2008 quarter.", "These results reflect the impact of foreign currency translation, which lowered revenues by 2%, and "
                 "acquisitions, which increased revenues by 2%."], -2, -2, 2, "as reported"),
}
PRINTS = []
for q, fy, qn, nxt in PR:
    p = RP[q]
    sid = REL[q][0]
    unit = 1000.0 if q == "Q4 2006" else 1.0       # the Q4 2006 release prints thousands
    rv, t_rv = row(p, r"Revenues", SI)
    oi, t_oi = row(p, r"Operating Income", SI)
    pt, t_pt = row(p, r"Income from Continuing Operations Before Income Taxes", SI)
    ep, t_ep = row(p, r"Diluted", SI, after=r"^Earnings per Share from Continuing Operations")
    sh, t_sh = row(p, r"Diluted", SI, after=r"^Weighted Average Shares")
    rv, oi, pt, sh = ([v / unit for v in x[:2]] for x in (rv, oi, pt, sh))
    ss, tot, fx, acq, basis = COMP[q]
    qs = [quote(p, s) for s in ss]
    org = round(tot - fx - acq + 0.0, 1)
    m, m0 = round(oi[0] / rv[0] * 100, 2), round(oi[1] / rv[1] * 100, 2)
    t, t0 = round(pt[0] / rv[0] * 100, 2), round(pt[1] / rv[1] * 100, 2)
    pr_ = {"quarter": q, "fy": fy, "q": qn, "source": sid, "published": SOURCES[sid]["published"],
           "release_time": SOURCES[sid]["filed"], "release": SOURCES[sid]["published"],
           "raw": {"rev_m": rv[0], "rev_prior_m": rv[1], "oi_m": oi[0], "oi_prior_m": oi[1], "pti_m": pt[0], "pti_prior_m": pt[1],
                   "eps_q": ep[0], "eps_q_prior": ep[1], "dil_sh_m": sh[0], "growth_pct": tot, "fx_pct": fx, "acq_pct": acq},
           "sales_b": round(rv[0] / 1000, 4), "sales_pct": pct1(rv[1], rv[0]), "organic_pct": org,
           "opm": m, "opm_bp": round((m - m0) * 100, 1), "ptm": t, "ptm_bp": round((t - t0) * 100, 1),
           "eps_q": ep[0], "eps_q_prior": ep[1], "eps_pct": pct1(ep[1], ep[0]), "diluted_shares_m": sh[0],
           "rows": [t_rv, t_oi, t_pt, t_ep, t_sh], "next_print": nxt,
           "organic_note": f"revenues {tot:+g}% ({basis}), currency {fx:+g}%, acquisitions net of divestitures {acq:+g}%: "
                           f"{org:+g}% (the release: '{' '.join(qs)}')",
           "note": (f"GAAP figures as the release reports them, the year-ago quarter from its own column"
                    + ("; the year-ago quarter is Thermo Electron before the Fisher merger (Fisher from 2006-11-09), as published"
                       if fy == 2007 or q == "Q4 2006" else "")
                    + ("; the year-ago quarter as the release restates it for FSP APB No. 14-1 and FSP EITF 03-6-1" if fy == 2009 else ""))}
    PRINTS.append(pr_)
P = {p["quarter"]: p for p in PRINTS}
assert [P[q]["organic_pct"] for q in P] == [5, 6.5, 6, 5, 6, 4, 8, 3.5, 4, -7, -5, -2], [P[q]["organic_pct"] for q in P]
assert (P["Q3 2007"]["eps_q"], P["Q3 2007"]["eps_q_prior"], P["Q4 2007"]["eps_q"], P["Q1 2009"]["eps_q_prior"]) == (.49, .30, .53, .53)

# a Q4 print's full-year actuals (the release's twelve-month columns): they extend the history until the 10-K (the rollover rule)
FYCOMP = {
    "Q4 2006": None,
    "Q4 2007": (["For the full year, revenues grew 10% to $9.75 billion in 2007, over pro forma 2006 revenues of $8.87 billion.",
                 "Currency translation increased revenues by 3%, and acquisitions, net of divestitures, increased revenues by 1%."],
                10, 3, 1, "against pro forma 2006"),
    "Q4 2008": (["For the full year, revenues grew 8% to a record $10.50 billion in 2008, compared with 2007 revenues of $9.75 billion.",
                 "Currency translation increased revenues by 1%, and acquisitions, net of divestitures, increased revenues by 2%."],
                8, 1, 2, "as reported"),
}
for q, fy in (("Q4 2007", 2007), ("Q4 2008", 2008)):
    p = RP[q]
    a = r"Twelve Months Ended"                      # the release's first twelve-month table: the statement of income
    rv, t_rv = row(p, r"Revenues", a)
    oi, _ = row(p, r"Operating Income", a)
    pt, _ = row(p, r"Income from Continuing Operations Before Income Taxes", a)
    tx, _ = row(p, r"Provision for Income Taxes( \(f\))?", a)
    ep, t_ep = row(p, r"Diluted", a, after=r"^Earnings per Share from Continuing Operations")
    sh, _ = row(p, r"Diluted", a, after=r"^Weighted Average Shares")
    ss, tot, fx, acq, basis = FYCOMP[q]
    qs = [quote(p, s) for s in ss]
    org = round(tot - fx - acq + 0.0, 1)
    P[q]["fy_actual"] = {
        "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": ep[0], "revenue_usd_b": round(rv[0] / 1000, 4),
        "diluted_shares_m": sh[0], "op_margin": round(oi[0] / rv[0] * 100, 2), "pretax_margin": round(pt[0] / rv[0] * 100, 2),
        "pretax_margin_note": f"FY{fy % 100:02d} income from continuing operations before income taxes on revenues, as reported "
                              f"({P[q]['source']})",
        "tax_rate": round(-tx[0] / pt[0], 4) if tx[0] < 0 else round(tx[0] / pt[0], 4),
        "tax_note": f"FY{fy % 100:02d} provision for income taxes on income from continuing operations before income taxes",
        "sales_growth": pct1(rv[1], rv[0]), "organic_growth": org,
        "organic_note": f"revenues {tot:+g}% ({basis}), currency {fx:+g}%, acquisitions {acq:+g}%: '{' '.join(qs)}'",
        "normalization_note": f"FY{fy % 100:02d} ${ep[0]:.2f} from continuing operations, the {q} release's twelve-month statement (GAAP)",
        "rows": [t_rv, t_ep]}
assert [P[q]["fy_actual"]["eps_normalized"] for q in ("Q4 2007", "Q4 2008")] == [1.76, 2.27]
assert [P[q]["fy_actual"]["organic_growth"] for q in ("Q4 2007", "Q4 2008")] == [6, 5]

# ── the history vintages ──
PUB = {sid: SOURCES[sid]["published"] for sid in SOURCES}


def hist(last, eps6, sh6, rec=False):
    """The years of the history to `last` (the ten fiscal years to it, FY1999 and the years before it excluded): EPS, revenue and
    diluted shares, each year from the latest filing that reports it."""
    eps, eps_src, rev, rev_src, sh, sh_src = {}, {}, {}, {}, {}, {}
    i6 = {y: I6[y] for y in I6 if y <= last}
    for y in range(2000, last + 1):
        fs = [f for f in sorted(i6) if y in i6[f][3]]
        if fs:
            f = fs[-1]
            eps[y], rev[y], eps_src[y] = i6[f][3][y], round(i6[f][0][y] / 1000, 4), SID[f]
        else:
            rev_m, _, e, _, s_ = OLD[y]
            eps[y], rev[y], eps_src[y] = e, round(rev_m / 1000, 4), s_
        rev_src[y] = eps_src[y]
        fs = [f for f in sorted(SH) if f <= last and y in SH[f]]
        if fs:
            sh[y], sh_src[y] = SH[fs[-1]][y], SID[fs[-1]]
        else:
            sh[y], sh_src[y] = SH_OLD[y]
    if rec:
        for y in (2006, 2007, 2008):
            eps[y], eps_src[y] = I6R[3][y], RECAST[0]
            sh[y], sh_src[y] = SHR[y], RECAST[0]
    return eps, eps_src, rev, rev_src, sh, sh_src


def groups(p, y, anchor):
    """Each segment's revenues of the vintage's last year and their growth, from the MD&A's segment sections."""
    out = []
    for name in ("Analytical Technologies", "Laboratory Products and Services"):
        lines = text(p)[2]
        k0 = next(k for k, ln in enumerate(lines) if re.search(anchor, ln))
        k1 = next(k for k in range(k0, len(lines)) if lines[k].strip() == name)
        k2 = next(k for k in range(k1, len(lines)) if lines[k].startswith("Revenues |"))
        cs = cells(lines[k2])
        CHECK.setdefault(p, []).append(lines[k2])
        cur, pri = num(cs[1]), num(cs[2])
        out.append([name, round(cur / (1e6 if cur > 100000 else 1e3), 4), pct1(pri, cur)])   # thousands (FY2006) or millions, in $B
    return out


WHY = {}
for y in (2006, 2007, 2008):
    WHY[y] = quote(D[y], "We enable our customers to make the world healthier, cleaner and safer by providing analytical instruments, "
                         "equipment, reagents and consumables, software and services for research, manufacturing, analysis, discovery "
                         "and diagnostics.")
RF = {y: quote(D[y], "Demand for most of our products depends on capital spending policies of our customers and on government funding "
                     "policies.") for y in (2006, 2007, 2008)}
RF2 = {y: quote(D[y], "Many factors, including public policy spending priorities, available resources and product and economic cycles, "
                      "have a significant effect on the capital spending policies of these entities.") for y in (2006, 2007, 2008)}
for y in (2006, 2007, 2008):                       # no 10-K of the period calls the business cyclical (the MU, CAT and MMM rule: DURABLE)
    assert "cyclical" not in text(D[y])[0].lower(), y
NODIV = {y: quote(D[y], "The company has never paid cash dividends and does not expect to pay cash dividends in the foreseeable future.")
         for y in (2006, 2007, 2008)}
BUY = {2006: quote(D[2006], "On May 7, 2006, the company increased the existing authorization for the purchase of up to an additional $200 "
                            "million of the company’s common stock in the open market or in negotiated transactions."),
       2007: quote(D[2007], "On August 9, 2007, the company increased the existing authorization for the purchase of up to an additional "
                            "$700 million of the company’s common stock in the open market or in negotiated transactions"),
       2008: "; ".join([quote(D[2008], "On September 11, 2008, the Board of Directors authorized the repurchase of up to $500 million of "
                                       "the company’s common stock"),
                        quote(D[2008], "At December 31, 2008, $415 million was available for future repurchases of the company’s common "
                                       "stock under this authorization.")])}
ORG_V = {2006: (6.0, "the FY2006 10-K: '" + quote(D[2006], "sales increased 6% in 2006") + "'")}
ORG_V[2007] = (P["Q4 2007"]["fy_actual"]["organic_growth"], f"the Q4 2007 release: {P['Q4 2007']['fy_actual']['organic_note']}")
ORG_V[2008] = (P["Q4 2008"]["fy_actual"]["organic_growth"], f"the Q4 2008 release: {P['Q4 2008']['fy_actual']['organic_note']}")
SEG_ANCHOR = {2006: r"^Results of Operations$|2006 Compared With 2005", 2007: r"2007 Compared With 2006", 2008: r"2008 Compared With 2007"}
VINT = []
for y, rec in ((2006, False), (2007, False), (2008, False), (2008, True)):
    sid = RECAST[0] if rec else SID[y]
    p = D[y]
    eps, eps_src, rev, rev_src, sh, sh_src = hist(y, None, None, rec)
    ocf, _ = row(p, r"Net cash provided by operating activities", r"^CONSOLIDATED STATEMENT OF CASH FLOWS")
    cap, _ = row(p, r"Purchases of property, plant and equipment", r"^CONSOLIDATED STATEMENT OF CASH FLOWS")
    i6 = I6R if rec else I6[y]                     # revenues and operating income from Item 6 (in millions)
    rv_, oi_ = [i6[0][y], i6[0][y - 1]], [i6[1][y]]
    pt_, _ = row(p, r"Income from Continuing Operations Before (Provision for )?Income Taxes", r"^CONSOLIDATED STATEMENT OF INCOME")
    tx_, _ = row(p, r"Provision for Income Taxes( \(Note 6\))?", r"^CONSOLIDATED STATEMENT OF INCOME")
    if rec:
        pt_, _ = row(RC["fs"], r"Income from Continuing Operations Before (Provision for )?Income Taxes", r"^CONSOLIDATED STATEMENT OF INCOME")
        tx_, _ = row(RC["fs"], r"Provision for Income Taxes( \(Note 6\))?", r"^CONSOLIDATED STATEMENT OF INCOME")
    unit = 1000.0 if y == 2006 else 1.0
    eps_srcs = sorted({s for s in list(eps_src.values()) + list(rev_src.values()) + list(sh_src.values()) if s != sid},
                      key=lambda s: int(s[2:]))
    v = {"published": SOURCES[sid]["published"], "sources": [sid] + eps_srcs,
         "company": "Thermo Fisher Scientific Inc.", "exchange": "NYSE",
         "business_line": "Analytical instruments, equipment, reagents and consumables, software and services for research, "
                          "manufacturing, analysis, discovery and diagnostics",
         "fiscal_year_ends": {str(k): FYE.get(k, f"{k}-12-31") for k in eps},
         "eps_normalized": {str(k): v_ for k, v_ in eps.items()},
         "eps_published": {str(k): PUB[s_] for k, s_ in eps_src.items()}, "eps_sources": {str(k): v_ for k, v_ in eps_src.items()},
         "eps_first_excluded": {"1999": WHY1999},
         "normalization": "GAAP diluted EPS from continuing operations before the extraordinary item and the cumulative effect, each year "
                          "from the latest filing that reports it (the company's adjusted EPS also removes the recurring amortization of "
                          "acquisition-related intangible assets: the AVGO, PFE and V rule); " + NOTE2001 + "; " + NOTE2006
                          + ("; FY06-FY08 restated for FSP APB No. 14-1 and FSP EITF 03-6-1 (the 8-K of 2009-07-09, a vintage of its own; "
                             "2004-2005 not restated, as the standard allows)" if rec else ""),
         "revenue_usd_b": {str(k): v_ for k, v_ in rev.items()},
         "diluted_shares_m": {str(k): v_ for k, v_ in sh.items()}, "shares_published": {str(k): PUB[s_] for k, s_ in sh_src.items()},
         "fy_label": f"FY{y % 100:02d}",
         "prev_fy_op_margin": round(oi_[0] / rv_[0] * 100, 2),
         "prev_fy_op_margin_note": f"FY{y % 100:02d} operating income on revenues, as reported",
         "prev_fy_pretax_margin": round(pt_[0] / unit / rv_[0] * 100, 2),
         "prev_fy_pretax_margin_note": f"FY{y % 100:02d} income from continuing operations before income taxes on revenues, as reported"
                                       + (" (as recast)" if rec else ""),
         "tax_rate": round(abs(tx_[0]) / pt_[0], 4),
         "tax_note": f"FY{y % 100:02d} provision for income taxes on income from continuing operations before income taxes"
                     + (" (as recast)" if rec else ""),
         "prev_fy_sales_growth": pct1(rv_[1], rv_[0]), "prev_fy_organic_growth": ORG_V[y][0], "prev_fy_organic_note": ORG_V[y][1],
         "dividend_annual": 0.0, "dividend_note": f"no dividend: '{NODIV[y]}' ({SID[y]})",
         "groups": groups(RC["mdna"] if rec else p, y, SEG_ANCHOR[y]),
         "groups_basis": f"{y} revenues by business segment" + (" as recast" if rec else ""),
         "why": f"'{WHY[y]}' The capital spending risk factor: '{RF[y]}' '{RF2[y]}' (the word 'cyclical' does not occur in "
                "this 10-K)",
         "ocf_b": round(ocf[0] / unit / 1000, 3), "capex_b": round(-cap[0] / unit / 1000, 3),
         "fcf_b": round((ocf[0] + cap[0]) / unit / 1000, 3),
         "fcf_label": f"FY{y % 100:02d}", "cash_return_text": BUY[y].replace("’", "'"),
         "pe_window_start": "2000-01-02", "recast": rec}
    if rec:
        v["recast_note"] = ("FSP APB No. 14-1 and FSP EITF 03-6-1 adopted 2009-01-01, applied retroactively: diluted EPS from continuing "
                            "operations restated to $0.81 (2006), $1.73 (2007) and $2.24 (2008), revenues and operating income unchanged "
                            "(asserted); 2004 and 2005 not restated, as the standard allows")
        quote(RC["item6"], "As allowed by the standard, the provisions of FSP APB No. 14-1 were not applied to 2005 and 2004.")
    VINT.append(v)
assert VINT[0]["eps_normalized"] == {"2000": .31, "2001": .41, "2002": 1.17, "2003": 1.05, "2004": 1.31, "2005": 1.21, "2006": .82}, \
    VINT[0]["eps_normalized"]
assert VINT[0]["diluted_shares_m"] == {"2000": 170.5, "2001": 183.9, "2002": 186.6, "2003": 170.7, "2004": 167.6, "2005": 165.3,
                                       "2006": 203.7}, VINT[0]["diluted_shares_m"]

# rule T's EPS changes: consecutive years of the FY2006 vintage's history (2000-2006; FY1999 and the years before it are excluded, and
# EPS growth is measured only between years in the history: method r2's distorted-year rule)
for y in range(2001, 2007):
    e0, e1 = VINT[0]["eps_normalized"][str(y - 1)], VINT[0]["eps_normalized"][str(y)]
    RT["eps"]["values"][str(y)] = pct2(e0, e1)
    RT["eps"]["raw"][str(y)] = {"source": VINT[0]["eps_sources"][str(y)], "eps": [e0, e1],
                                "rows": f"the FY2006 vintage's diluted EPS from continuing operations, FY{(y - 1) % 100:02d} and FY{y % 100:02d}"}

# rule T thresholds (the builder re-derives them): XBULL best, BULL median, BASE worst, BEAR one median-to-worst step beyond
for k, r_ in RT.items():
    vals = sorted(r_["values"].values())
    n = len(vals)
    med = vals[n // 2] if n % 2 else (vals[n // 2 - 1] + vals[n // 2]) / 2
    worst, best = vals[0], vals[-1]
    u = r_["unit"]
    rr = lambda x: math.floor(x / u + 0.5) * u
    r_["thresholds"] = {"BEAR": rr(worst + (worst - med)), "BASE": rr(worst), "BULL": rr(med), "XBULL": rr(best)}

# ── guides (current fiscal year): every EPS guide is the company's adjusted EPS only ("Thermo Fisher's earnings guidance, however, is only
# provided on an adjusted basis"), which also removes the recurring amortization of acquisition-related intangible assets: no field (the
# LLY 2026 and BMY FY2024 rule; the last full year's GAAP EPS stands); the fiscal-year revenue guide is in dollars with the growth the
# release states, used as stated (the AXP rev_growth encoding; against pro forma 2006 for 2007, as the PYPL guide against a pro forma
# base); no margin guide ──
G = []
ADJ_ONLY = {q: quote(RP[q], "Thermo Fisher’s earnings guidance, however, is only provided on an adjusted basis.")
            for q in ("Q4 2007", "Q1 2008", "Q2 2008", "Q3 2008", "Q4 2008", "Q1 2009", "Q2 2009", "Q3 2009")}


def guide(fy, q, quotes, rev_growth, rev_usd_b, adj_eps, basis):
    p = RP[q]
    g = {"fy": fy, "published": SOURCES[REL[q][0]]["published"], "source": REL[q][0], "doc": f"{q} release",
         "quote": " ".join(quote(p, s) for s in quotes), "rev_growth": rev_growth, "rev_guide_usd_b": rev_usd_b,
         "rev_basis": basis, "eps_adj": adj_eps,
         "adj_note": f"adjusted EPS ${adj_eps[0]:.2f}-{adj_eps[1]:.2f} (excludes the amortization of acquisition-related intangible "
                     "assets, which recurs): no field"}
    if q in ADJ_ONLY:
        g["adj_only_quote"] = ADJ_ONLY[q]
    G.append(g)


guide(2007, "Q1 2007", ["We now expect to report adjusted EPS of $2.43 to $2.53 for full-year 2007",
                        "We are maintaining our revenue guidance of $9.4 to $9.5 billion for 2007, which represents an increase of "
                        "approximately 6 to 8% over our pro forma 2006 results."], [6, 8], [9.4, 9.5], [2.43, 2.53], "pro forma 2006")
guide(2007, "Q2 2007", ["now expect earnings to be in the range of $2.50 to $2.56 for 2007",
                        "We are also increasing our revenue guidance to a range of $9.50 to $9.55 billion for 2007, from the $9.4 to $9.5 "
                        "billion we previously announced. This would represent an increase of approximately 7 to 8% over our pro forma "
                        "2006 results."], [7, 8], [9.5, 9.55], [2.50, 2.56], "pro forma 2006")
guide(2007, "Q3 2007", ["now expect earnings to be in the range of $2.56 to $2.59 for 2007",
                        "we are also raising our previous 2007 revenue guidance of $9.50 to $9.55 billion to a range of $9.60 to $9.65 "
                        "billion, resulting in 8 to 9% revenue growth over our pro forma 2006 results."], [8, 9], [9.6, 9.65],
      [2.56, 2.59], "pro forma 2006")
guide(2008, "Q4 2007", ["we expect adjusted EPS to be in the range of $3.05 to $3.15.",
                        "We expect to achieve 2008 revenues of $10.5 to $10.6 billion, resulting in 8 to 9% revenue growth over our 2007 "
                        "results."], [8, 9], [10.5, 10.6], [3.05, 3.15], "FY2007 as reported")
guide(2008, "Q1 2008", ["now expect to report full year 2008 revenues in the range of $10.6 to $10.7 billion, resulting in 9 to 10% growth "
                        "over 2007.", "to raise our adjusted EPS guidance for 2008 by $0.02, to a range of $3.07 to $3.17."],
      [9, 10], [10.6, 10.7], [3.07, 3.17], "FY2007 as reported")
guide(2008, "Q2 2008", ["maintaining our revenue guidance of $10.6 to $10.7 billion for 2008, resulting in 9 to 10% growth over 2007.",
                        "We are increasing the low end of our adjusted EPS guidance for the year by $.04, to a range of $3.11 to $3.17"],
      [9, 10], [10.6, 10.7], [3.11, 3.17], "FY2007 as reported")
guide(2008, "Q3 2008", ["We are increasing the low end of our guidance by $.02, to a range of $3.13 to $3.17",
                        "we now expect to achieve between $10.45 to $10.55 billion in revenues for 2008, resulting in 7 to 8% growth over "
                        "2007."], [7, 8], [10.45, 10.55], [3.13, 3.17], "FY2007 as reported")
guide(2009, "Q4 2008", ["we expect to achieve 2009 revenues of $10.0 to $10.3 billion, or a 2 to 5 % decline compared with 2008.",
                        "We expect adjusted EPS for 2009 to be in the range of $3.00 to $3.30."], [-5, -2], [10.0, 10.3], [3.00, 3.30],
      "FY2008 as reported")
guide(2009, "Q1 2009", ["we are lowering our revenue guidance for 2009 by $400 million, to a range of $9.6 to $9.9 billion. This would "
                        "result in a 6% to 9% decline in revenues from our strong performance in 2008.",
                        "We are also lowering our adjusted EPS guidance for the year by $.20, to a range of $2.80 to $3.10."],
      [-9, -6], [9.6, 9.9], [2.80, 3.10], "FY2008 as reported")
guide(2009, "Q2 2009", ["We are raising our annual revenue guidance to a range of $9.80 to $10.10 billion",
                        "This would lead to a 4% to 7% decline over our 2008 results.",
                        "We are also raising the low end of our adjusted EPS guidance by $.05 to a range of $2.85 to $3.10 for the year"],
      [-7, -4], [9.8, 10.1], [2.85, 3.10], "FY2008 as reported")
guide(2009, "Q3 2009", ["we are narrowing our annual revenue guidance to a range of $9.95 to $10.05 billion. This would lead to a 4% to 5% "
                        "decline from our 2008 results.", "We are also narrowing our adjusted EPS guidance to a new range of $2.95 to $3.05 "
                        "for the year"], [-5, -4], [9.95, 10.05], [2.95, 3.05], "FY2008 as reported")

# ── the listing (and the name: Thermo Fisher Scientific Inc. on every date, renamed at the 2006-11-09 merger, before every source a
# model reads) ──
LISTINGS = [{"exchange": "NYSE", "symbol": "TMO", "source": SID[2006], "published": SOURCES[SID[2006]]["published"],
             "quote": quote(RP["Q3 2007"], "Thermo Fisher Scientific Inc. (NYSE: TMO)")}]
quote(D[2006], "Following the merger, the company was renamed Thermo Fisher Scientific Inc.")
assert not [v for v in chart.get("events", {}).get("splits", {}).values()
            if dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat() > "1997-01-01"], "a split after 1996"

facts = {
    "_doc": "Thermo Fisher Scientific Inc. (NYSE: TMO, CIK 97745; Thermo Electron Corporation until the 2006-11-09 merger with Fisher "
            "Scientific): dated facts for the 2008-2009 retrospective, generated by retro/generators/tmo/gen_tmo.py from the company's own "
            "filings; every value carries its source and the source's publication date (EDGAR acceptance time, retro/README.md 'TMO'). "
            "Read by retro/build_tmo.py.",
    "ticker": "TMO",
    "sources": SOURCES,
    "splits": [],
    "listings": LISTINGS,
    "company_names": [],
    "history_vintages": VINT,
    "prints": PRINTS,
    "guides": G,
    "dividends": [],
    "events": [],
    "one_off_tests": {str(k): v for k, v in TEST.items()},
    "rule_t": RT,
}
for s in SOURCES.values():
    assert s["published"] <= CUT
out = A.out or os.path.join(REPO, "retro", "facts", "TMO.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_tmo.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({k: v for k, v in CHECK.items() if not k.endswith("#flat")}, fh, ensure_ascii=False, indent=1)
print(f"{out}: {len(SOURCES)} sources, {len(VINT)} vintages, {len(PRINTS)} prints, {len(G)} guides; checklist "
      f"{sum(len(v) for k, v in CHECK.items() if not k.endswith('#flat'))} strings (+{sum(len(v) for k, v in CHECK.items() if k.endswith('#flat'))} "
      f"plain-text snippets asserted) -> {ck}")
for k, r_ in RT.items():
    print(f"  rule T {k}: {r_['values']} -> {r_['thresholds']}")
for v in VINT:
    print(f"  vintage {v['published']}: EPS {v['eps_normalized']} shares {v['diluted_shares_m']} groups {v['groups']}")
