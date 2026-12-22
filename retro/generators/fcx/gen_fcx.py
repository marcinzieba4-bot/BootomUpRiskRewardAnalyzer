#!/usr/bin/env python3
"""Generate retro/facts/FCX.json (2008-2009) from Freeport-McMoRan Copper & Gold Inc.'s own filings (edgar.py's converted documents).

Every figure is read from its own labelled row of a named filing (the plain-text annual reports of FY1998-FY2000: from a typed
snippet asserted in the filing, whitespace, '$' and dot leaders flattened); every rate, margin, change and rule-T value is computed,
never typed; every quoted sentence is asserted present in its own filing word for word and written to the verbatim checklist
(retro/tools/verbatim.py). Only filings public by 2009-12-31 are cited. The downloads (keep them outside the repository):

    python3 retro/tools/edgar.py index 831259 <dir>
    python3 retro/tools/edgar.py fetch 831259 <dir> --from 1998-01-01 --to 2006-12-31 --forms 10-K 10-K405 10-K/A 10-K405/A
    python3 retro/tools/edgar.py fetch 831259 <dir> --from 2007-01-01 --to 2010-03-15 --forms 8-K 8-K/A 10-Q 10-K 10-K/A

    python3 -I retro/generators/fcx/gen_fcx.py --filings <dir> [--out retro/facts/FCX.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_fcx.json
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
_ap.add_argument("--out", default=os.path.join(REPO, "retro", "facts", "FCX.json"))
_ap.add_argument("--check", action="store_true", help="compare with the sheet on disk, write nothing")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
CUT = "2009-12-31"
CIK = 831259
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("FCX")
off = chart["meta"]["gmtoffset"]
_q = chart["indicators"]["quote"][0]
PX = {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(): (h, l) for t, h, l in zip(chart["timestamp"], _q["high"], _q["low"])
      if h is not None}
TDAYS = sorted(PX)
CHECK, TEXT = {}, {}


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def flat(s):
    s = s.replace("|", " ").replace("$", " ")
    s = re.sub(r"\.{3,}", " ", s)
    return " ".join(t for t in s.split() if not re.fullmatch(r"[-=_]{3,}", t))


def text(p):
    if p not in TEXT:
        with open(p, encoding="utf-8" if p.endswith(".rows.txt") else "latin-1", errors="replace") as fh:
            raw = fh.read()
        TEXT[p] = (re.sub(r"\s+", " ", raw), flat(raw), raw.split("\n"))
    return TEXT[p]


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    assert re.sub(r"\s+", " ", s) in text(p)[0], (p, s[:140])
    CHECK.setdefault(p, []).append(s)
    return s


def num(t):
    t = t.replace(",", "").replace("$", "").strip()
    if t in ("—", "--", "–", "-"):
        return 0.0
    neg = t.startswith("(")
    v = float(t.strip("()"))
    return -v if neg else v


NUM = re.compile(r"^\$?\s*\(?\$?[\d,]*\.?\d+\)?$|^[—–-]$")


def row(p, label, n, after=None, nth=0):
    """The n figures of the row whose first cell matches `label` (a regular expression), the nth such row after the line matching
    `after`: footnote letters and closing brackets are dropped, "(29.72 | )b" is read as (29.72). Returns the figures and keeps the row."""
    lines = text(p)[2]
    i0 = 0
    if after:
        i0 = next(i for i, x in enumerate(lines) if re.search(after, x)) + 1
    hits = [x for x in lines[i0:] if "|" in x and re.fullmatch(label, x.split("|")[0].strip())]
    assert len(hits) > nth, (os.path.basename(p), label, after)
    x = re.sub(r"\s+", " ", hits[nth]).strip()
    cells = [c.strip() for c in x.split("|")[1:]]
    v = [num(c) for c in cells if NUM.match(c)]
    assert len(v) == n, (os.path.basename(p), x, v, n)
    CHECK.setdefault(p, []).append(x)
    LAST_ROW.append(x)
    return v


LAST_ROW = []


def S(p, snippet, *toks):
    """The snippet is in the plain-text filing p (flattened), and the typed figures are consecutive numbers in it; returns them."""
    f = flat(snippet)
    assert f in text(p)[1], (os.path.basename(p), snippet[:140])
    words = f.split()
    assert any(words[i:i + len(toks)] == list(toks) for i in range(len(words) - len(toks) + 1)), (snippet[:100], toks)
    LAST_ROW.append(f)
    return [num(re.sub(r"[a-j]$", "", t)) for t in toks]


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day;
    a time of exactly 00:00 ET (EDGAR gives the date only) counts as before the open."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
    if (t.hour, t.minute) == (0, 0):
        when = f"filed {r[0]} (EDGAR gives the date only; counted as before the open)"
    elif (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    elif (t.hour, t.minute) < (16, 0):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    assert day <= CUT, acc
    return day, when


SOURCES = {}


def src(sid, acc, title, supports):
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct = lambda a, b: round((b / a - 1) * 100, 2) + 0.0          # + 0.0: no "-0.0"
pct1 = lambda a, b: round((b / a - 1) * 100, 1) + 0.0
usd = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"

# ── sources: the decade's annual reports (rule T and the history), the vintages ──────────────────────────────────────────────
NAME = "Freeport-McMoRan Copper & Gold Inc."
F98 = src("FC1", "0000831259-99-000002", f"{NAME} FY1998 10-K (Exhibit 13)", "rule T: 1997 against 1996 (unit cost, pre-tax margin)")
F99 = src("FC2", "0000831259-00-000006", f"{NAME} FY1999 10-K405 (Exhibit 13)", "rule T: 1998 against 1997 (unit cost, pre-tax margin)")
F00 = src("FC3", "0000831259-01-500005", f"{NAME} FY2000 10-K405 (Exhibit 13)", "rule T: 1997 against 1996 (copper sales, revenues), 1999 "
          "against 1998 (unit cost, pre-tax margin)")
F01 = src("FC4", "0000906280-02-000213", f"{NAME} FY2001 10-K/A (Item 6 and the statements re-filed)", "history: 1997; rule T: 1998 against "
          "1997 (copper sales, revenues), 2000 against 1999 (unit cost, pre-tax margin)")
F02 = src("FC5", "0000831259-03-000015", f"{NAME} FY2002 10-K (Exhibit 13)", "history: 1998; rule T: 1999 against 1998 (copper sales, "
          "revenues), 2001 against 2000 (unit cost, pre-tax margin)")
F03 = src("FC6", "0000831259-04-000007", f"{NAME} FY2003 10-K (Exhibit 13)", "history: 1999; rule T: 2000 against 1999 (copper sales, "
          "revenues), 2002 against 2001 (unit cost, pre-tax margin)")
F04 = src("FC7", "0000831259-05-000021", f"{NAME} FY2004 10-K (Exhibit 13.1)", "history: 2000, 2002 before the accounting change; rule T: "
          "2001 against 2000 (copper sales, revenues), 2003 against 2002 (unit cost, pre-tax margin)")
F05 = src("FC8", "0000831259-06-000004", f"{NAME} FY2005 10-K (Exhibit 13.1)", "history: 2001, 2003 before the accounting changes; rule T: "
          "2002 against 2001 (copper sales, revenues), 2004 against 2003 (unit cost, pre-tax margin)")
F06 = src("FC9", "0000831259-07-000029", f"{NAME} FY2006 10-K (with Exhibit 13.1)", "history vintage FY2006 (2002-2006); rule T: 2003-2006 "
          "(copper sales, revenues), 2005-2006 (unit cost, pre-tax margin); the 'why'")
F07 = src("FC10", "0000831259-08-000026", f"{NAME} FY2007 10-K", "history vintage FY2007 (2003-2007); the 'why'")
F08 = src("FC11", "0000831259-09-000018", f"{NAME} FY2008 10-K", "history vintage FY2008 (2004-2008); the 'why' and the kind")
D = {F98: path("0000831259-99-000002", "EX-13__9"), F99: path("0000831259-00-000006", "EX-13__8"),
     F00: path("0000831259-01-500005", "EX-13__exh13.txt"), F01: path("0000906280-02-000213", "10-K_A__form10-k_a.rows.txt"),
     F02: path("0000831259-03-000015", "EX-13__exhibit13.rows.txt"), F03: path("0000831259-04-000007", "EX-13__exhibit13.rows.txt"),
     F04: path("0000831259-05-000021", "EX-13.1__exhibit13_1.rows.txt"), F05: path("0000831259-06-000004", "EX-13.1__exhibit13_1.rows.txt"),
     F06: path("0000831259-07-000029", "EX-13.1__exhibit13_1.rows.txt"), F07: path("0000831259-08-000026", "10-K__fcx123107-10k.rows.txt"),
     F08: path("0000831259-09-000018", "10-K__fcx123108-10k.rows.txt")}
K06 = path("0000831259-07-000029", "10-K__fcx2006form10-k.rows.txt")

# ── the five-year tables: revenues, diluted EPS as printed, diluted shares, PT Freeport Indonesia's copper sales ──
T = {}                                          # {source: {"rev"|"eps"|"sh"|"cu": {year: value}}}, $ thousands and thousands of pounds


def table(sid, last, eps_label, cu_label=r"Sales \(000s of pounds\)", eps_n=5):
    p, yrs = D[sid], [str(last - k) for k in range(5)]
    T[sid] = {"rev": dict(zip(yrs, row(p, "Revenues", 5))), "eps": dict(zip(yrs, row(p, eps_label, 5))),
              "sh": dict(zip(yrs, row(p, "Diluted average shares outstanding", 5))), "cu": dict(zip(yrs, row(p, cu_label, 5)))}


table(F01, 2001, "Diluted net income per common share", r"Sales \(000s of recoverable pounds\)")
table(F02, 2002, "Applicable to common stock")
table(F03, 2003, "Applicable to common stock")
table(F04, 2004, "Applicable to common stock")
table(F05, 2005, "Applicable to common stock")
table(F06, 2006, "Diluted net income per common share")
y5 = ["2000", "1999", "1998", "1997", "1996"]
T[F00] = {"rev": dict(zip(y5, S(D[F00], "Revenues $1,868,610 $1,887,328 $1,757,132 $2,000,904 $1,905,036", "1,868,610", "1,887,328",
                                "1,757,132", "2,000,904", "1,905,036"))),
          "cu": dict(zip(y5, S(D[F00], "Sales (000s of recoverable pounds) 1,393,700 1,441,000 1,419,500 1,188,600 1,097,000", "1,393,700",
                               "1,441,000", "1,419,500", "1,188,600", "1,097,000")))}
y5 = ["2007", "2006", "2005", "2004", "2003"]
DIL = r"^Diluted net (\(loss\) )?income per share of common stock:"
T[F07] = {"rev": dict(zip(y5, row(D[F07], "Revenues", 5))), "eps": dict(zip(y5, row(D[F07], "Continuing operations", 5, after=DIL))),
          "sh": dict(zip(y5, row(D[F07], "Diluted average shares outstanding", 5)))}
y5 = ["2008", "2007", "2006", "2005", "2004"]
T[F08] = {"rev": dict(zip(y5, row(D[F08], "Revenues", 5))), "eps": dict(zip(y5, row(D[F08], "Continuing operations", 5, after=DIL))),
          "sh": dict(zip(y5, row(D[F08], "Diluted average shares outstanding", 5)))}
# diluted EPS before the cumulative effect of accounting changes (2002, 2003): the statements of income
b04 = row(D[F04], "Before cumulative effect", 3, after=r"^Diluted:")          # 2004, 2003, 2002
b05 = row(D[F05], "Before cumulative effect", 3, after=r"^Diluted:")          # 2005, 2004, 2003
assert (b04[0], b05[0], b05[1], b04[1]) == (0.85, 4.67, 0.85, b05[2]), "the statements agree with the tables"
PRE = {"2002": (b04[2], F04), "2003": (b05[2], F05)}

# ── rule T over 1997-2006 (the decade of the vintage public on 2008-01-04): each change from the latest filing published by then
# that tabulates both years, as tabulated ──
RT = {"cu": {"unit": 1, "lower_is_better": False, "values": {}, "raw": {}},
      "cost": {"unit": 1, "lower_is_better": True, "values": {}, "raw": {}},
      "revenue": {"unit": 1, "lower_is_better": False, "values": {}, "raw": {}},
      "eps": {"unit": 1, "lower_is_better": False, "values": {}, "raw": {}},
      "margin": {"unit": 10, "lower_is_better": False, "values": {}, "raw": {}}}
FIVE = [F00, F01, F02, F03, F04, F05, F06]
for y in range(1997, 2007):
    a, b = str(y - 1), str(y)
    sid = [s for s in FIVE if a in T[s]["rev"] and b in T[s]["rev"]][-1]
    RT["revenue"]["raw"][b] = {"source": sid, "revenue_k": [T[sid]["rev"][a], T[sid]["rev"][b]]}
    RT["revenue"]["values"][b] = pct(T[sid]["rev"][a], T[sid]["rev"][b])
    RT["cu"]["raw"][b] = {"source": sid, "cu_klb": [T[sid]["cu"][a], T[sid]["cu"][b]]}
    RT["cu"]["values"][b] = pct(T[sid]["cu"][a], T[sid]["cu"][b])
# unit net cash cost per pound of copper, cents (net of gold and silver credits; a credit is negative): three-year tables
C = {F98: dict(zip(("1998", "1997", "1996"), S(D[F98], "Cash production costs 11.7 22.1 16.8", "11.7", "22.1", "16.8"))),
     F99: dict(zip(("1999", "1998", "1997"), S(D[F99], "Cash production costs 9.2 11.0 22.0", "9.2", "11.0", "22.0"))),
     F00: dict(zip(("2000", "1999", "1998"), S(D[F00], "Cash production costs 23.0 9.2 11.0", "23.0", "9.2", "11.0"))),
     F01: dict(zip(("2001", "2000", "1999"), row(D[F01], "Cash production costs", 3))),
     F02: dict(zip(("2002", "2001", "2000"), row(D[F02], "Cash production costs", 3))),
     F03: dict(zip(("2003", "2002", "2001"), row(D[F03], r"Net cash production costs \(credits\)", 3))),
     F04: dict(zip(("2004", "2003", "2002"), row(D[F04], r"Net cash production costs \(credits\)", 3)))}
c05 = row(D[F05], r"Unit net cash costsc", 4), row(D[F05], r"Unit net cash costsc", 4, nth=1), row(D[F05], r"Unit net cash costs \(credits\)c", 4)
C[F05] = {"2005": c05[0][0], "2004": c05[1][0], "2003": c05[2][0]}
c06 = row(D[F06], "Unit net cash costse", 4), row(D[F06], "Unit net cash costsd", 4), row(D[F06], "Unit net cash costsd", 4, nth=1)
C[F06] = {"2006": round(c06[0][0] * 100, 1), "2005": round(c06[1][0] * 100, 1), "2004": round(c06[2][0] * 100, 1)}
# pre-tax income (income before income taxes and minority interests, equity in PT Smelting in it), $ thousands
PTL = r"Income before income taxes and minority interests"
P = {F98: dict(zip(("1998", "1997", "1996"), S(D[F98], "Income before income taxes and minority interests 361,426 516,766 521,946",
                                               "361,426", "516,766", "521,946"))),
     F99: dict(zip(("1999", "1998", "1997"), S(D[F99], "Income before income taxes and minority interests 380,834 361,426 516,766",
                                               "380,834", "361,426", "516,766"))),
     F00: dict(zip(("2000", "1999", "1998"), S(D[F00], "Income before income taxes and minority interests 273,240 380,834 361,426",
                                               "273,240", "380,834", "361,426")))}
for sid, last in ((F01, 2001), (F02, 2002), (F03, 2003), (F04, 2004), (F05, 2005), (F06, 2006)):
    P[sid] = dict(zip([str(last - k) for k in range(3)], row(D[sid], PTL, 3)))
REV3 = {F98: dict(zip(("1998", "1997", "1996"), S(D[F98], "Revenues $1,757,132 $2,000,904 $1,905,036", "1,757,132", "2,000,904", "1,905,036"))),
        F99: dict(zip(("1999", "1998", "1997"), S(D[F99], "Revenues $1,887,328 $1,757,132 $2,000,904", "1,887,328", "1,757,132", "2,000,904")))}
for y in range(1997, 2007):
    a, b = str(y - 1), str(y)
    sid = [s for s in (F98, F99, F00, F01, F02, F03, F04, F05, F06) if a in C[s] and b in C[s]][-1]
    RT["cost"]["raw"][b] = {"source": sid, "cents_per_lb": [C[sid][a], C[sid][b]]}
    RT["cost"]["values"][b] = round(C[sid][b] - C[sid][a] + 0.0, 1)
    sid = [s for s in (F98, F99, F00, F01, F02, F03, F04, F05, F06) if a in P[s] and b in P[s]][-1]
    rv = REV3.get(sid) or T[sid]["rev"]
    RT["margin"]["raw"][b] = {"source": sid, "pretax_k": [P[sid][a], P[sid][b]], "revenue_k": [rv[a], rv[b]]}
    RT["margin"]["values"][b] = round((P[sid][b] / rv[b] - P[sid][a] / rv[a]) * 10000 + 0.0, 1)

# ── history vintages: each year from the latest filing that reports it ───────────────────────────────────────────────────────
ONE_OFF = {"1997": 12.3, "1998": -4.4, "1999": -5.7, "2000": -8.0, "2001": -6.1, "2002": 0.0, "2003": -31.9, "2004": 48.8 - 12.0 + 20.4 + 7.5 - 7.4,
           "2005": -40.2 + 4.9, "2006": -30.3 + 29.7, "2007": -(106 + 793 + 132) + 52}      # after tax, $M: the selected data's own notes
INC = {"1997": 208.541, "1998": 118.317, "1999": 100.787, "2000": 39.5, "2001": 76.496, "2002": 130.099, "2003": 169.812, "2004": 156.776,
       "2005": 934.627, "2006": 1396.009, "2007": 2734.0}
for sid, needles in ((F01, ["Includes a $25.3 million gain ($12.3 million to net income or $0.06 per share)", "$4.4 million to net income or $0.03 per share",
                            "$5.7 million to net income or $0.03 per share", "$8.0 million to net income or $0.05 per share",
                            "$6.1 million to net income or $0.04 per share"]),
                     (F06, ["Includes losses on early extinguishment and conversion of debt totaling $31.9 million ($0.20 per share)",
                            "Includes a $95.0 million ($48.8 million to net income or $0.26 per share) gain on insurance settlement",
                            "a $12.0 million ($12.0 million to net income or $0.06 per share) charge", "Includes a $20.4 million ($0.11 per share) gain",
                            "a $7.5 million ($0.04 per share) gain", "$7.4 million ($0.04 per share) of losses on early extinguishment",
                            "Includes $40.2 million ($0.18 per share) of losses on early extinguishment", "a $4.9 million ($0.02 per share) gain",
                            "Includes $30.3 million ($0.14 per share) of losses on early extinguishment", "gains of $29.7 million ($0.13 per share)"]),
                     (F07, ["totaling $175 million ($106 million to net income or $0.27 per share)", "$1.3 billion ($793 million to net income or $2.00 per share)",
                            "totaling $132 million ($0.33 per share) in 2007", "Includes gains of $52 million ($0.13 per share) in 2007"])):
    for s in needles:
        quote(D[sid], s)
for y, x in ONE_OFF.items():      # the AAPL FY2002 test and its AVGO mirror: reported income between half and double the income without them
    w = INC[y] - x
    assert 0.5 < INC[y] / w < 2, (y, INC[y], w)

NORM = ("GAAP diluted EPS from continuing operations before the cumulative effect of accounting changes, each year from the latest filing "
        "that reports it; no filing gives an EPS excluding one-offs for 1997-2006, and no year's listed items (the selected data's own notes) "
        "come near the AAPL FY2002 test or its mirror (the largest: 2004, $57.3M of net gains in $156.8M)")
CUM = ("2002 and 2003 before the cumulative effect of accounting changes ($0.89 and $1.07 in the FY2004 and FY2005 statements of income; "
       "$0.87 and $0.97 after it)")


def hist(vsid, last, order):
    """the ten fiscal years to `last`: EPS, revenue ($bn) and diluted shares (millions), each from the latest filing in `order`"""
    o = {"eps_normalized": {}, "eps_sources": {}, "revenue_usd_b": {}, "revenue_sources": {}, "diluted_shares_m": {}, "shares_sources": {}}
    for y in range(last - 9, last + 1):
        k = str(y)
        s = [s for s in order if k in T[s]["rev"]][-1]
        m = 1e3 if s in (F07, F08) else 1e6                  # the FY2007 and FY2008 10-Ks print $ millions and millions of shares
        o["revenue_usd_b"][k], o["revenue_sources"][k] = round(T[s]["rev"][k] / m, 6), s
        o["diluted_shares_m"][k], o["shares_sources"][k] = round(T[s]["sh"][k] / (m / 1e3), 3), s
        o["eps_normalized"][k], o["eps_sources"][k] = (PRE[k] if k in PRE else (T[s]["eps"][k], s))
    return o


def why(sid, p, lead, extra, kind_note):
    q = [quote(p, lead)] + [quote(p, s) for s in extra]
    label = {F06: "FY2006", F07: "FY2007", F08: "FY2008"}[sid]
    return " ".join(f"'{x}'" for x in q) + f" (the {label} 10-K's own words; {kind_note})"


def groups(p, unit, names):
    out = []
    for name, labs in names:
        v = [0.0, 0.0]
        for lab in labs:
            r = row(p, lab, 3, after=r"revenues attributable to the products it produce")
            v[0] += r[0]
            v[1] += r[1]
        out.append([name, round(v[0] / unit, 6), pct1(v[1], v[0]) if v[1] > 0 else None])
    return out


V = []
base = {"company": NAME, "exchange": "NYSE", "business_line": "copper, gold and molybdenum mining", "eps_excluded": {}, "eps_first_excluded": {},
        "margin_signal_name": "Pre-tax margin change"}
cu06, cu05 = T[F06]["cu"]["2006"] / 1000, T[F06]["cu"]["2005"] / 1000
tx06 = row(D[F06], "Provision for income taxes", 3, after=PTL)
cf06, ca06 = row(D[F06], "Net cash provided by operating activities", 3), row(D[F06], "Cash and cash equivalents", 2)
cx06 = row(D[F06], "PT Freeport Indonesia capital expenditures", 3), row(D[F06], "Atlantic Copper and other capital expenditures", 3)
capex06 = -(cx06[0][0] + cx06[1][0])
h = hist(F06, 2006, [F01, F02, F03, F04, F05, F06])
V.append({**base, **h, "published": SOURCES[F06]["published"], "sources": [F06, F05, F04, F03, F02, F01], "fy_label": "FY06",
          "business_line": "copper and gold mining and smelting",
          "normalization": NORM + "; 2002-2006 from the FY2006 10-K, 1997-2001 from the FY2001-FY2005 ones; " + CUM,
          "pe_window_start": None, "prev_fy_margin": round(P[F06]["2006"] / T[F06]["rev"]["2006"] * 100, 2),
          "prev_fy_margin_note": f"FY06 income before income taxes and minority interests ${P[F06]['2006'] / 1e3:,.1f}M / revenues "
                                 f"${T[F06]['rev']['2006'] / 1e3:,.1f}M (FY2006 10-K)",
          "tax_rate": round(-tx06[0] / P[F06]["2006"], 4), "tax_note": f"FY06 provision for income taxes ${-tx06[0] / 1e3:,.1f}M / pre-tax "
                                                                       f"${P[F06]['2006'] / 1e3:,.1f}M (FY2006 10-K)",
          "prev_fy_sales_growth": pct1(T[F06]["rev"]["2005"], T[F06]["rev"]["2006"]), "prev_fy_cu_mlb": cu06, "prev_fy_cu_pct": pct1(cu05, cu06),
          "prev_fy_cost": C[F06]["2006"], "prev_fy_cost_chg": round(C[F06]["2006"] - C[F06]["2005"], 1), "franchise_source": "FY2006 10-K, Grasberg",
          "cash_b": round(ca06[0] / 1e6, 3), "fcf_b": round((cf06[0] - capex06) / 1e6, 3), "fcf_label": "FY06",
          "fcf_note": f"operating cash flow ${cf06[0] / 1e3:,.1f}M less capital expenditures ${capex06 / 1e3:,.1f}M (FY2006 10-K)",
          "groups": groups(D[F06], 1e6, [("Copper in concentrates", ["Copper in concentratesa"]), ("Refined copper products", ["Refined copper products"]),
                                         ("Gold and silver", ["Gold in concentrates", "Silver in concentrates", "Gold and silver in slimes"]),
                                         ("Other, less royalties", ["Sulphur and other", "Royalties"])]),
          "groups_basis": "FY06 revenues by product (FY2006 10-K, net of treatment and refining charges)", "kind": "DURABLE",
          "why": why(F06, K06, "Any material decrease in market prices of copper or gold would materially and adversely affect our results of "
                     "operations and financial condition.",
                     ["The earnings and cash flows of the combined company will be affected significantly by the market prices of copper and, to a "
                      "lesser extent, gold and molybdenum."], "it does not contain the word cyclical, so DURABLE, the MU and NEM rule")})
for p in (K06, D[F06]):
    assert "cyclical" not in text(p)[0].lower(), p

pt07 = row(D[F07], "and minority interests", 3, after=r"^CONSOLIDATED STATEMENTS OF INCOME")
tx07 = row(D[F07], "Provision for income taxes", 3, after=r"^CONSOLIDATED STATEMENTS OF INCOME")
cf07, ca07 = row(D[F07], "Net cash provided by operating activities", 3), row(D[F07], "Cash and cash equivalents", 5)
cx07 = [row(D[F07], f"{x} capital expenditures", 3) for x in ("Phelps Dodge", "PT Freeport Indonesia", "Other")]
capex07 = -sum(x[0] for x in cx07)
cu07 = row(D[F07], r"Consolidated share \(millions of recoverable pounds\)", 3)
PRICE07 = quote(D[F07], "Copper prices are volatile and cyclical.")
V.append({**base, **hist(F07, 2007, [F01, F02, F03, F04, F05, F06, F07]), "published": SOURCES[F07]["published"],
          "sources": [F07, F06, F05, F04, F03, F02], "fy_label": "FY07",
          "normalization": NORM + "; 2003-2007 from the FY2007 10-K, 1998-2002 from the FY2002-FY2006 ones; " + CUM + "; 2007 at GAAP $7.41 "
          "with Phelps Dodge from 2007-03-20 (listed after-tax items: $793M of purchase accounting, $106M on the copper price protection "
          "program, $132M on debt, $52M of gains, against $2,734M; no figure without them)",
          "pe_window_start": None, "prev_fy_margin": round(pt07[0] / T[F07]["rev"]["2007"] * 100, 2),
          "prev_fy_margin_note": f"FY07 income from continuing operations before income taxes and minority interests ${pt07[0]:,.0f}M / revenues "
                                 f"${T[F07]['rev']['2007']:,.0f}M (FY2007 10-K)",
          "tax_rate": round(-tx07[0] / pt07[0], 4), "tax_note": f"FY07 provision for income taxes ${-tx07[0]:,.0f}M / pre-tax ${pt07[0]:,.0f}M (FY2007 10-K)",
          "prev_fy_sales_growth": pct1(T[F07]["rev"]["2006"], T[F07]["rev"]["2007"]), "prev_fy_cu_mlb": cu07[0], "prev_fy_cu_pct": pct1(cu07[1], cu07[0]),
          "prev_fy_cost": 75.0, "prev_fy_cost_chg": 5.0, "franchise_source": "FY2007 10-K; the unit cost from the Q4 2007 release, both years pro "
          "forma with Phelps Dodge",
          "cash_b": round(ca07[0] / 1e3, 3), "fcf_b": round((cf07[0] - capex07) / 1e3, 3), "fcf_label": "FY07",
          "fcf_note": f"operating cash flow ${cf07[0]:,.0f}M less capital expenditures ${capex07:,.0f}M (FY2007 10-K)",
          "groups": groups(D[F07], 1e3, [("Refined copper products", ["Refined copper products"]), ("Copper in concentrates", ["Copper in concentratesa"]),
                                         ("Molybdenum", ["Molybdenum"]), ("Gold", ["Gold"]), ("Other", ["Otherb"])]),
          "groups_basis": "FY07 revenues by product (FY2007 10-K, net of treatment and refining charges)", "kind": "DURABLE",
          "why": why(F07, D[F07], "We are one of the world’s largest copper, gold and molybdenum mining companies in terms of reserves and production.",
                     ["Declines in the market prices of copper, gold and molybdenum could adversely affect our earnings and cash flows and, "
                      "therefore, our ability to repay debt.", PRICE07], "it calls metal prices cyclical, not its business or its markets, so DURABLE")})

pt08 = row(D[F08], "minority interests and equity in affiliated companies’ net earnings", 3, after=r"^CONSOLIDATED STATEMENTS OF OPERATIONS")
tx08 = row(D[F08], r"Benefit from \(provision for\) income taxes", 3, after=r"^CONSOLIDATED STATEMENTS OF OPERATIONS")
cf08, ca08 = row(D[F08], "Net cash provided by operating activities", 3), row(D[F08], "Cash and cash equivalents", 5)
cx08 = [row(D[F08], f"{x} capital expenditures", 3) for x in ("North America", "South America", "Indonesia", "Africa", "Other")]
capex08 = -sum(x[0] for x in cx08)
cu08 = row(D[F08], r"Consolidated share \(millions of recoverable pounds\)", 3)
R408 = path("0000831259-09-000005", "EX-99.1__ex99-1.rows.txt")
adj08 = quote(R408, "Adjusted net income | N/A | $2,733 | $7.16 | N/A | $3,766 | $9.48")
for s in ("Adjustments to prior period copper sales | 268 | 114 | 0.30 | (42) | (18) | (0.05)", "Purchase accounting impacts to: (3)",
          "Losses on early extinguishment of debt | (6) | (5) | (0.01) | (173) | (132) | (0.33)"):
    quote(R408, s)
EXCL08 = ("a loss: $(29.72) a diluted share, with $(17.34) of asset impairments, $(15.69) of goodwill impairment and $(1.26) of inventory "
          "write-downs listed; the Q4 2008 release's 'Adjusted net income' ($7.16 for 2008, $9.48 for 2007) also removes items it lists in "
          "both years ('Adjustments to prior period copper sales', 'Purchase accounting impacts', losses on early extinguishment of debt), so no "
          "figure excludes only the one-offs (the PEP 2008 core and NEM adjusted-net-income rule); excluded as the latest year (the XOM FY2020 "
          "rule), its own days leave the P/E window")
h8 = hist(F08, 2008, [F02, F03, F04, F05, F06, F07, F08])
assert h8["eps_normalized"].pop("2008") == -29.72
h8["eps_sources"].pop("2008")
V.append({**base, **h8, "published": SOURCES[F08]["published"], "sources": [F08, F07, F06, F05, F04, F03], "fy_label": "FY08",
          "eps_excluded": {"2008": EXCL08}, "note_sources": ["FC19"],
          "normalization": NORM + "; 2004-2007 from the FY2008 10-K, 1999-2003 from the FY2003-FY2007 ones; " + CUM +
          "; 2007 at GAAP $7.41 with Phelps Dodge from 2007-03-20",
          "pe_window_start": None, "prev_fy_margin": round(pt08[0] / T[F08]["rev"]["2008"] * 100, 2),
          "prev_fy_margin_note": f"FY08 loss from continuing operations before income taxes, minority interests and equity in affiliates "
                                 f"${pt08[0]:,.0f}M / revenues ${T[F08]['rev']['2008']:,.0f}M (FY2008 10-K)",
          "tax_rate": round(tx08[0] / -pt08[0], 4), "tax_note": f"FY08 income tax benefit ${tx08[0]:,.0f}M on a pre-tax loss of ${-pt08[0]:,.0f}M (FY2008 10-K)",
          "prev_fy_sales_growth": pct1(T[F08]["rev"]["2007"], T[F08]["rev"]["2008"]), "prev_fy_cu_mlb": cu08[0], "prev_fy_cu_pct": pct1(cu08[1], cu08[0]),
          "prev_fy_cost": 116.0, "prev_fy_cost_chg": 40.0, "franchise_source": "FY2008 10-K",
          "cash_b": round(ca08[0] / 1e3, 3), "fcf_b": round((cf08[0] - capex08) / 1e3, 3), "fcf_label": "FY08",
          "fcf_note": f"operating cash flow ${cf08[0]:,.0f}M less capital expenditures ${capex08:,.0f}M (FY2008 10-K)",
          "groups": groups(D[F08], 1e3, [("Refined copper products", ["Refined copper products"]), ("Copper in concentrates", ["Copper in concentratesa"]),
                                         ("Molybdenum", ["Molybdenum"]), ("Gold", ["Gold"]), ("Other", ["Otherb"])]),
          "groups_basis": "FY08 revenues by product (FY2008 10-K, net of treatment and refining charges)", "kind": "CYCLICAL",
          "why": why(F08, D[F08], "We are one of the world’s largest copper, gold and molybdenum mining companies in terms of reserves and production.",
                     ["The metals markets are cyclical and our ability to maintain our competitive position over the long term is based on our "
                      "ability to acquire and develop quality deposits",
                      "Extended declines in the market prices of copper, gold and/or molybdenum could continue to adversely affect our earnings "
                      "and cash flows"], "it calls its own markets cyclical, so CYCLICAL, the NEM FY2018 and CB rule")})
quote(D[F08], "Consolidated unit net cash costs related to our copper mining operations totaled $1.16 per pound of copper in 2008, compared with "
      "$0.76 per pound of copper in 2007")
quote(path("0000831259-08-000012", "EX-99.1__ex99-1.rows.txt"), "Unit net cash costsb | $1.08 | $0.71 | $0.75 | $0.70")

h0 = V[0]["eps_normalized"]
for y in range(1998, 2007):               # EPS rule T on the history of the vintage public on 2008-01-04
    a, b = h0[str(y - 1)], h0[str(y)]
    RT["eps"]["raw"][str(y)] = {"source": V[0]["eps_sources"][str(y)], "eps": [a, b]}
    RT["eps"]["values"][str(y)] = pct(a, b)
for k, r in RT.items():
    v = sorted(r["values"].values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    worst, best = (v[-1], v[0]) if r["lower_is_better"] else (v[0], v[-1])
    f = lambda x: math.floor(x / r["unit"] + 0.5) * r["unit"]
    r["thresholds"] = {"BEAR": f(worst + (worst - med)), "BASE": f(worst), "BULL": f(med), "XBULL": f(best)}

# ── the quarterly prints: the earnings releases (8-K exhibit 99.1), each figure against the year-ago quarter as the release shows it ──
PR, GUIDES = [], []
NEXT = {1: "Q2 print (late July)", 2: "Q3 print (late October)", 3: "Q4 and full-year print (late January)", 4: "Q1 print (late April)"}


def prt(sid, acc, q, fy, release, eps, pretax, vol, cost_after, n, outlook, unused, basis=None, fya=None):
    """n: figures per row (2 for a first quarter, 4 with the year to date or the year); eps, pretax: (label, after)."""
    p = path(acc, "EX-99.1__*.rows.txt")
    quarter = f"Q{q} {fy}"
    src(sid, acc, f"Freeport-McMoRan {quarter} results (8-K exhibit 99.1)", f"{quarter}: revenues, copper and gold sold, unit net cash costs, pre-tax "
        "income, diluted EPS from continuing operations, cash and debt; the year's sales outlook")
    day, when = SOURCES[sid]["published"], SOURCES[sid]["filed"]
    k0 = len(LAST_ROW)
    rev = row(p, "Revenuesa?", n)
    e = row(p, eps[0], n, after=eps[1])
    pt = row(p, pretax[0], n, after=pretax[1])
    cu = row(p, vol, n, after=r"^Copper \(millions of recoverable pounds\)")
    au = row(p, vol, n, after=r"^Gold \(thousands of recoverable ounces\)")
    uc = row(p, r"Unit net cash costs( per pound)?[a-g]", n, after=cost_after)
    sh = row(p, r"Diluted (weighted-)?average common shares outstanding[a-z, ]*", n)
    cash = row(p, "Cash and cash equivalents", 2, after=r"BALANCE SHEETS")
    debt = quote(p, re.search(r"[Tt]otal debt approximated \$[\d.]+ billion", text(p)[0]).group(0))
    rows_ = LAST_ROW[k0:]
    m, m0 = pt[0] / rev[0] * 100, pt[1] / rev[1] * 100
    uc0, uc1 = round(uc[1] * 100, 1), round(uc[0] * 100, 1)
    g = pct1(e[1], e[0]) if e[1] > 0 else round((e[0] - e[1]) / abs(e[1]) * 100 + 0.0, 1)
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "release": release, "release_time": when, "source": sid,
         "raw": {"rev_m": rev[0], "rev_prior_m": rev[1], "pretax_m": pt[0], "pretax_prior_m": pt[1], "cu_mlb": cu[0], "cu_prior_mlb": cu[1],
                 "cost_c": uc1, "cost_prior_c": uc0}, "rows": rows_,
         "sales_b": round(rev[0] / 1000, 3), "sales_pct": pct1(rev[1], rev[0]), "cu_pct": pct1(cu[1], cu[0]), "cost_chg": round(uc1 - uc0 + 0.0, 1),
         "pretax_margin": round(m + 0.0, 2), "pretax_margin_prior": round(m0 + 0.0, 2), "margin_bp": round((m - m0) * 100 + 0.0, 1),
         "eps_q": e[0], "eps_q_prior": e[1], "eps_pct": g, "diluted_shares_m": sh[0], "cash_b": round(cash[0] / 1000, 3),
         "debt_note": debt[0].lower() + debt[1:], "rev_note": f"revenues ${rev[0]:,.0f}M vs ${rev[1]:,.0f}M a year earlier" + (f" ({basis[0]})" if basis else ""),
         "cu_note": f"copper sold from the mines {cu[0]:,.0f}M pounds vs {cu[1]:,.0f}M, gold {au[0]:,.0f}K ounces vs {au[1]:,.0f}K",
         "cost_note": f"consolidated unit net cash cost ${uc[0]:.2f} a pound of copper vs ${uc[1]:.2f}" + (f" ({basis[1]})" if basis else ""),
         "eps_note": f"GAAP diluted EPS from continuing operations {usd(e[0])} vs {usd(e[1])}", "next_print": NEXT[q]}
    if fya:
        assert q == 4
        fr, fp, fc, fu = (rev[2], rev[3]), (pt[2], pt[3]), (cu[2], cu[3]), (uc[2], uc[3])
        tx = row(p, fya["tax"], 4, after=r"CONSOLIDATED STATEMENTS OF (INCOME|OPERATIONS)")
        cf = row(p, "Operating cash flows", 4)
        cx = row(p, "Capital expenditures", 4)
        d["rows"] = LAST_ROW[k0:]
        a = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps": e[2], "revenue_usd_b": round(fr[0] / 1000, 6), "diluted_shares_m": sh[2],
             "margin": round(fp[0] / fr[0] * 100, 2), "margin_note": f"FY{fy % 100:02d} pre-tax {'loss' if fp[0] < 0 else 'income'} from continuing "
             f"operations ${fp[0]:,.0f}M / revenues ${fr[0]:,.0f}M ({quarter} release)",
             "tax_rate": round(-tx[2] / fp[0], 4), "tax_note": f"FY{fy % 100:02d} income taxes ${-tx[2]:,.0f}M / pre-tax ${fp[0]:,.0f}M ({quarter} release)",
             "sales_growth": pct1(fr[1], fr[0]), "cu_mlb": fc[0], "cu_pct": pct1(fc[1], fc[0]), "cost": round(fu[0] * 100, 1),
             "cost_chg": round((fu[0] - fu[1]) * 100, 1), "cost_basis": fya["cost_basis"], "cash_b": d["cash_b"],
             "fcf_b": round((cf[2] - cx[2]) / 1000, 3), "fcf_note": f"operating cash flow ${cf[2]:,.0f}M less capital expenditures ${cx[2]:,.0f}M ({quarter} release)",
             "note": fya["note"]}
        if fya.get("eps_excluded"):
            a["eps_excluded"] = fya["eps_excluded"]
        d["fy_actual"] = a
    if fya and fya.get("adj"):
        d["adj_note"] = fya["adj"]
    PR.append(d)
    gfy, frag = outlook
    line = next(x for x in text(p)[2] if frag in x)
    line = re.sub(r"\s+", " ", line.split("|", 1)[1]).strip() if line.lstrip().startswith("§") else re.sub(r"\s+", " ", line).strip()
    GUIDES.append({"fy": gfy, "published": day, "source": sid, "doc": f"{quarter} release", "display": quote(p, line), "unused": unused})


UNUSED = "a volume outlook, no input of method r2 (the XOM production rule)"
SHR = "FCX’s consolidated share"
SAL = "Sales, excluding purchased metal"
C1 = r"^Diluted net .*per share of common stock[a-z]?:"
COD, FOD = r"^Consolidated Operating Data", r"^FCX Operating Data"
INCST = r"CONSOLIDATED STATEMENTS OF (INCOME|OPERATIONS)"
B06 = ("Phelps Dodge in from 2007-03-20, not in the year-ago quarter: as published", "the year-ago figure pro forma with Phelps Dodge, the only one the release gives")
prt("FC12", "0000831259-07-000118", 2, 2007, "Jul 25", ("Diluted net income per share of common stockg", None),
    ("Income before income taxes and minority interests", INCST), SHR, COD, 4, (2007, "Full-year 2007 pro forma projected consolidated sales"), UNUSED, B06)
prt("FC13", "0000831259-07-000173", 3, 2007, "Oct 24", ("Continuing operations", C1), ("income taxes and minority interests", INCST), SHR, COD, 4,
    (2007, "Full-year 2007 pro forma projected consolidated sales"), UNUSED, B06)
prt("FC14", "0000831259-08-000012", 4, 2007, "Jan 23", ("Continuing operations", C1), ("and minority interests", INCST), SHR, COD, 4,
    (2008, "Consolidated 2008 sales from mines are expected to approximate"), UNUSED, B06,
    {"tax": "Provision for income taxes", "cost_basis": "both years pro forma with Phelps Dodge",
     "note": "GAAP diluted EPS from continuing operations $7.41, with Phelps Dodge from 2007-03-20 (its listed special items, $981M after tax, "
             "against $2,734M; the release gives no figure without them)"})
prt("FC15", "0000831259-08-000043", 1, 2008, "Apr 23", ("Continuing operations", C1),
    ("Income from continuing operations before income taxes and minority interests", INCST), SHR, COD, 2,
    (2008, "Consolidated sales from mines are expected to approximate"), UNUSED,
    ("Phelps Dodge in from 2007-03-20, 12 days of the year-ago quarter: as published", B06[1]))
prt("FC16", "0000831259-08-000079", 2, 2008, "Jul 22", ("Continuing operations", C1),
    ("Income from continuing operations before income taxes and minority interests", INCST), SHR, COD, 4,
    (2008, "Consolidated sales from mines are expected to approximate"), UNUSED)
prt("FC18", "0000831259-08-000110", 3, 2008, "Oct 21", ("Continuing operations", C1), ("and equity in affiliated companies’ net earnings", INCST), SHR, COD, 4,
    (2008, "Consolidated sales from mines are expected to approximate"), UNUSED)
prt("FC19", "0000831259-09-000005", 4, 2008, "Jan 26", ("Continuing operations", C1),
    (r"and equity in affiliated companies’ net \(losses\) earnings", INCST), SHR, FOD, 4,
    (2009, "Copper sales are expected to approximate 3.9 billion pounds in 2009"), UNUSED, None,
    {"tax": r"Benefit from \(provision for\) income taxes", "cost_basis": "2007 pro forma with Phelps Dodge", "eps_excluded": EXCL08,
     "adj": "the company's 'Adjusted net income' $0.06 a share for the quarter and $7.16 for the year",
     "note": "a loss, excluded"})
for sid, acc, q, rel, pt_after in (("FC20", "0000831259-09-000033", 1, "Apr 22", 2), ("FC21", "0000831259-09-000072", 2, "Jul 21", 4),
                                   ("FC22", "0000831259-09-000092", 3, "Oct 21", 4)):
    prt(sid, acc, q, 2009, rel, (r"Diluted net income per share of common stock", None), ("net earnings", INCST), SAL, FOD, pt_after,
        (2009, "Consolidated sales from mines are expected to approximate" if q < 3 else "Consolidated sales from mines for the year 2009 are expected"), UNUSED)
_q4 = next(p for p in PR if p["quarter"] == "Q4 2007")["fy_actual"]
assert (_q4["cost"], _q4["cost_chg"]) == (75.0, 5.0) and next(p for p in PR if p["quarter"] == "Q4 2008")["fy_actual"]["cost"] == 116.0

# ── non-earnings 8-Ks: the September 2008 outlook, the December 2008 revised plans, the dividend and share-purchase changes ──
def other(sid, acc, title, supports):
    src(sid, acc, title, supports)
    return SOURCES[sid]["published"]


g1 = other("FC17", "0000831259-08-000099", "Freeport-McMoRan 8-K: Grasberg pit failure, revised 2008 sales outlook (exhibit 99.1)", "the FY2008 sales outlook")
GUIDES.append({"fy": 2008, "published": g1, "source": "FC17", "doc": "8-K of 2008-09-10", "unused": UNUSED,
               "display": quote(path("0000831259-08-000099", "EX-99.1__*.rows.txt"), "FCX’s estimated copper sales for 2008 of 4.03 billion pounds are "
                                "1.6% (65 million pounds) below previous estimates and estimated gold sales of 1.2 million ounces are 200,000 "
                                "ounces lower than previous estimates.")})
D1 = other("FC23", "0000831259-07-000216", "Freeport-McMoRan 8-K: dividend increase and new share purchase program (exhibit 99.2)", "dividend rate, repurchase authority")
D2 = other("FC24", "0000831259-08-000081", "Freeport-McMoRan 8-K: dividend increase and expanded share purchase program (exhibit 99.1)", "dividend rate, repurchase authority")
D3 = other("FC25", "0000831259-08-000129", "Freeport-McMoRan 8-K: revised operating plans, dividend suspended (exhibit 99.1)", "dividend rate, repurchase program, the FY2009 outlook")
p23, p24, p25 = (path(a, f) for a, f in (("0000831259-07-000216", "EX-99.2__*.rows.txt"), ("0000831259-08-000081", "EX-99.1__*.rows.txt"),
                                         ("0000831259-08-000129", "EX-99.1__*.rows.txt")))
GUIDES.append({"fy": 2009, "published": D3, "source": "FC25", "doc": "8-K of 2008-12-05", "unused": UNUSED,
               "display": quote(p25, "Reduction in Copper Production and Sales of 200 million pounds (5%) in 2009e and 500 million pounds (11%) in "
                                "2010e Compared with Previous Estimates")})
GUIDES.sort(key=lambda g: g["published"])
R309 = path("0000831259-09-000092", "EX-99.1__*.rows.txt")
quote(K06, "First Quarter | $0.3125 | Jan. 17, 2006 | Feb. 1, 2006 | $0.25 | Jan. 14, 2005 | Feb. 1, 2005")
DIV = [
    {"published": SOURCES[F06]["published"], "source": F06, "quarterly": 0.3125, "note": "$0.3125 a quarter, $1.25 a year (FY2006 10-K; the "
     "supplemental dividends of 2004-2006 left out)", "capital": "dividend $0.3125 a quarter, 12.2 million shares left under the 2003 share "
     "purchase program ('" + quote(D[F06], "As of January 31, 2007, 12.2 million shares remain available") + "')"},
    {"published": D1, "source": "FC23", "quarterly": 0.4375, "note": "$1.75 a year: '" + quote(p23, "The dividend will be payable quarterly ($0.4375 "
     "per share) beginning with the February 2008 dividend payment.") + "'", "capital": "dividend raised to $1.75 a year and '" +
     quote(p23, "a new open market share purchase program authorizing purchases totaling 20 million shares") + "'"},
    {"published": D2, "source": "FC24", "quarterly": 0.50, "note": "$2.00 a year: '" + quote(p24, "The dividend will be payable quarterly ($0.50 per "
     "share) beginning with the November 2008 dividend payment.") + "'", "capital": "dividend raised to $2.00 a year and the share purchase "
     "program expanded to 30 million shares"},
    {"published": D3, "source": "FC25", "quarterly": 0.0, "note": "suspended: '" + quote(p25, "its Board has suspended its annual common stock "
     "dividend of $2.00 per share") + "'", "capital": "common dividend suspended; '" + quote(p25, "During September 2008, FCX suspended its "
     "share purchase program in response to market conditions.") + "'"},
    {"published": SOURCES["FC22"]["published"], "source": "FC22", "quarterly": 0.15, "note": "$0.60 a year: '" + quote(R309, "The Board would "
     "declare a quarterly dividend of $0.15 per share, with the initial dividend expected to be paid on February 1, 2010.") + "'",
     "capital": "dividend reinstated at $0.60 a year; '" + quote(R309, "FCX announced that its Board of Directors has reinstated an annual cash "
     "dividend on its common stock of $0.60 per share.") + "'"}]
quote(path("0000831259-08-000079", "EX-99.1__*.rows.txt"), "expanded the open market share purchase program to 30 million shares")

# ── the listing and the price series against the 10-Ks' own price tables (Yahoo's prices x2: the split comes after every built date) ──
QM = {"First": (1, 3), "Second": (4, 6), "Third": (7, 9), "Fourth": (10, 12)}


def price_check(p, after, y, n=4, two=False):
    worst = 0
    for name, (a, b) in QM.items():
        v = row(p, f"{name} Quarter", n, after=after)
        for yy, (hi, lo) in ((y, v[:2]), (y - 1, v[2:])):
            ds = [d for d in TDAYS if d[:4] == str(yy) and a <= int(d[5:7]) <= b]
            worst = max(worst, abs(max(PX[d][0] for d in ds) * 2 / hi - 1), abs(min(PX[d][1] for d in ds) * 2 / lo - 1))
    return round(worst * 100, 2)


K02 = path("0000831259-03-000015", "10-K__f10k2002.rows.txt")
CHK = {"FY2002 10-K, Class B, 2001-2002": price_check(K02, r"^Class B Common Shares", 2002),
       "FY2006 10-K, 2005-2006": price_check(K06, r"NYSE composite tape|New York Stock Exchange \(NYSE\) under", 2006),
       "FY2008 10-K, 2007-2008": price_check(D[F08], r"NYSE composite tape|New York Stock Exchange \(NYSE\) under", 2008)}
print("largest gap between Yahoo's quarterly highs and lows (x2) and the 10-Ks', %:", CHK)
LIST = [{"published": SOURCES[F06]["published"], "effective": "1995-07-10", "exchange": "NYSE", "symbol": "FCX", "source": F06,
         "note": "the former Class B common stock, the only class since the reclassification of 2002-05-03"}]
quote(K02, "On May 2, 2002, FCX’s stockholders approved a proposal to reclassify its Class A and Class B common stock into a single class of "
      "common stock on a one share-for-one share basis.")

OUT = {"_doc": "Dated facts for the FCX retrospectives (retro/README.md, 'FCX'). Generated by retro/generators/fcx/gen_fcx.py from the "
               "company's filings; do not edit by hand.",
       "ticker": "FCX", "cik": f"{CIK:010d}", "sources": dict(sorted(SOURCES.items(), key=lambda x: int(x[0][2:]))), "rule_t": RT, "history_vintages": V,
       "prints": PR, "guides": GUIDES, "dividends": DIV, "listings": LIST, "events": [], "splits": [], "distributions": [], "company_names": [],
       "price_check_pct": CHK}
js = json.dumps(OUT, ensure_ascii=False, indent=1) + "\n"
json.dump(CHECK, open(os.path.join(SP, "checklist_fcx.json"), "w"), ensure_ascii=False, indent=1)
if A.check:
    same = open(A.out, encoding="utf-8").read() == js
    print("identical" if same else "DIFFERS")
    sys.exit(0 if same else 1)
with open(A.out, "w", encoding="utf-8") as fh:
    fh.write(js)
for k, r in RT.items():
    print(k, list(r["values"].values()), r["thresholds"])
for p in PR:
    print(p["quarter"], p["published"], p["sales_b"], p["sales_pct"], "cu", p["cu_pct"], "cost", p["cost_chg"], "m", p["pretax_margin"], p["margin_bp"],
          "eps", p["eps_q"], p["eps_q_prior"], p["eps_pct"], p["cash_b"], p["debt_note"])
for v in V:
    print(v["published"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["groups"], v["prev_fy_margin"], v["tax_rate"], v["fcf_b"], v["prev_fy_cu_mlb"], v["prev_fy_cu_pct"])
