#!/usr/bin/env python3
"""Generate retro/facts/SRE.json (2008-2009) from Sempra Energy's own filings (edgar.py's converted documents).

Sempra Energy (NYSE: SRE, CIK 1032208) was formed by the 1998 combination of Pacific Enterprises (the parent of Southern California Gas
Company) and Enova Corporation (the parent of San Diego Gas & Electric Company), accounted for as a pooling of interests; it files a
combined 10-K with its subsidiary registrants from FY2008. The series uses Sempra Energy's consolidated figures and per-share data. Every raw
figure is read from its own filing: in the HTML filings from its labelled row of a named table (the row text is kept in the fact and
written to the verbatim checklist); in the plain-text filings (the FY1998-FY2000 10-Ks and the FY2002-FY2003 exhibits 13, which are
preformatted text) it is typed once with the snippet of the filing that holds it, and the script asserts the snippet is there (whitespace,
table rules, '|', '$' and dot leaders flattened on both sides) and that the typed figures are consecutive numbers in it. Every rate,
margin, change and rule-T value is computed, never typed; every quoted sentence is asserted present in its own filing word for word and
written to the verbatim checklist (retro/tools/verbatim.py). Only filings accepted on or before 2009-12-31 are read. The downloads (keep
them outside the repo, e.g. in the session scratchpad):

    python3 retro/tools/edgar.py index 1032208 <dir>
    python3 retro/tools/edgar.py fetch 1032208 <dir> --from 1998-01-01 --to 2009-12-31 --forms 10-K 10-K405 10-K/A
    python3 retro/tools/edgar.py fetch 1032208 <dir> --from 2007-01-01 --to 2009-12-31 --forms 8-K 8-K/A

    python3 -I retro/generators/sre/gen_sre.py --filings <dir> [--out retro/facts/SRE.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_sre.json

Later ranges append to the sheet: keep every source id and fact of this script as it is and add new ones after them (the WMB, OKE,
NEE, EIX and PCG pattern), so that each earlier model rebuilds byte for byte.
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
CIK = 1032208
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("SRE")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK = {}


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


TEXT = {}


def flat(s):
    s = s.replace("|", " ").replace("$", " ")
    s = re.sub(r"\.{3,}", " ", s)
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
    t = t.replace(",", "").replace("$", "").replace(" ", "").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


def S(p, snippet, *toks):
    """The snippet is in the filing p (flattened), and the typed figures are consecutive numbers in it; returns them. The snippet goes
    to the checklist (checked against the flattened text by verbatim.py's whitespace rule after the same flattening is applied here)."""
    f = flat(snippet)
    assert f in text(p)[1], (os.path.basename(p), snippet[:140])
    words = f.split()
    n = len(toks)
    assert any(words[i:i + n] == list(toks) for i in range(len(words) - n + 1)), (snippet[:100], toks)
    CHECK.setdefault(p, [])
    return [num(t) for t in toks]


NUMCELL = re.compile(r"^\(?-?\$?\s*(\d[\d,]*(\.\d+)?|\.\d+)\)?\*?$|^[—–-]$|^--$")


def cells_of(line):
    line = re.sub(r"\(\$ \| ([\d.,]+)\)", r"(\1)", line)
    line = re.sub(r"\$ \| ", "", line)
    line = re.sub(r"\$ ", "", line)
    return [c.strip() for c in line.split("|")]


def row(p, label, anchor=None, after=None, n=None, start=0, nth=1):
    """The nth row of a converted HTML filing whose label matches `label` (a regex on the first cell), at or after the first line matching
    `anchor` (and then `after`), whose other cells are numbers; returns (numbers, the row's text, its line index). The row goes to the
    checklist."""
    lines = text(p)[2]
    i = start
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(lines)) if re.search(a, lines[k]))
    seen = 0
    for k in range(i, len(lines)):
        cells = cells_of(lines[k])
        if re.fullmatch(label, cells[0]) and len(cells) > 1 and all(NUMCELL.match(c) for c in cells[1:] if c):
            vals = [num(c.rstrip("*")) for c in cells[1:] if c]
            if n is None or len(vals) == n:
                seen += 1
                if seen == nth:
                    CHECK.setdefault(p, []).append(lines[k])
                    return vals, lines[k], k
    raise AssertionError((os.path.basename(p), label, anchor, after))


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
    assert day <= CUT
    return day, when


SOURCES = {}


def src(sid, acc, title, supports, date_only=False):
    day, when = pub(acc)
    if date_only:                      # before 2003 EDGAR records the filing date only
        day, when = ROWS[acc][0], f"filed {ROWS[acc][0]} (EDGAR gives the filing date only)"
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 2)
g1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)   # over a loss's |value| (CAT)
g2 = lambda a, b: round((b / a - 1) * 100 + 0.0, 2) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 2)
bp = lambda x0, r0, x1, r1: round((x1 / r1 - x0 / r0) * 10000 + 0.0, 1)
mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)

# ── sources ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
K98 = src("SE1", "0000086521-99-000003", "Sempra Energy FY1998 10-K (annual report, exhibit 13)",
          "rule T: the pre-tax margin of 1997 against 1996 (the statement of consolidated income, 1996-1998); the 1998 business combination "
          "expenses", True)
K99 = src("SE2", "0000086521-00-000007", "Sempra Energy FY1999 10-K (annual report, exhibit 13)",
          "rule T: the pre-tax margin of 1998 against 1997 (the statement of consolidated income, 1997-1999); 1997's diluted share count "
          "(the EPS note)", True)
K00 = src("SE3", "0000086521-01-000006", "Sempra Energy FY2000 10-K (annual report, exhibit 13)",
          "rule T: revenues of 1997 against 1996 (the five-year summary, 1996-2000); the pre-tax margin of 1999 against 1998 (the statement, "
          "1998-2000); 1998's diluted share count", True)
K01 = src("SE4", "0000086521-02-000006", "Sempra Energy FY2001 10-K (annual report, exhibit 13)",
          "rule T: revenues of 1998 against 1997 (the five-year summary, 1997-2001); the pre-tax margin of 2000 against 1999 (the statement, "
          "1999-2001); 1997's EPS and revenues (the latest filing reporting them); 1999's diluted share count", True)
K02 = src("SE5", "0000086521-03-000005", "Sempra Energy FY2002 10-K (annual report, exhibit 13)",
          "rule T: revenues of 1999 against 1998 (the five-year summary, 1998-2002); the pre-tax margin of 2001 against 2000; the utilities' "
          "net income of 2001 against 2000 (net income by business unit); 1998's EPS and revenues; 2000's diluted share count")
K03 = src("SE6", "0000086521-04-000004", "Sempra Energy FY2003 10-K (annual report, exhibit 13)",
          "rule T: revenues of 2000 against 1999 (the five-year summary, 1999-2003); the pre-tax margin of 2002 against 2001; the utilities' "
          "net income of 2002 against 2001; 1999's EPS and revenues; 2001's diluted share count")
K04 = src("SE7", "0000086521-05-000014", "Sempra Energy FY2004 10-K (annual report, exhibit 13)",
          "rule T: revenues of 2001 against 2000 (the five-year summary, 2000-2004); the pre-tax margin of 2003 against 2002; the utilities' "
          "net income of 2003 against 2002; 2000's EPS and revenues; 2002's diluted share count")
K05 = src("SE8", "0000086521-06-000008", "Sempra Energy FY2005 10-K (annual report, exhibit 13)",
          "rule T: revenues of 2002 against 2001 (the five-year summary, 2001-2005); the pre-tax margin of 2004 against 2003; the utilities' "
          "net income of 2004 against 2003; 2001's EPS and revenues; 2003's diluted share count")
K06 = src("SE9", "0000086521-07-000014", "Sempra Energy FY2006 10-K (annual report, exhibit 13)",
          "history vintage FY2006; rule T: revenues of 2003-2006 (the five-year summary, 2002-2006), the pre-tax margin of 2005-2006, the "
          "utilities' net income of 2005-2006; the 'why'")
K07 = src("SE10", "0000086521-08-000015", "Sempra Energy FY2007 10-K (annual report, exhibit 13)", "history vintage FY2007; the 'why'")
K08 = src("SE11", "0000086521-09-000010", "Sempra Energy FY2008 10-K (combined with its subsidiary registrants; annual report, exhibit 13)",
          "history vintage FY2008; the 'why'")
R06 = src("SE12", "0000086521-07-000008", "Sempra Energy 2006 results (8-K exhibit 99.1)", "the FY2007 EPS guidance; the dividend raised to $1.24 a year")

D = {k: path(a, p) for k, a, p in [
    ("K98", "0000086521-99-000003", "EX-13__2"), ("K99", "0000086521-00-000007", "EX-13__3"),
    ("K00", "0000086521-01-000006", "EX-13__0004.txt"), ("K01", "0000086521-02-000006", "EX-13__ex13_2001e.rows.txt"),
    ("K02", "0000086521-03-000005", "EX-13__exhibit13_2002.txt"), ("K03", "0000086521-04-000004", "EX-13__ex13sempra2003.txt"),
    ("K04", "0000086521-05-000014", "EX-13__ex13_01afr2004.rows.txt"), ("K05", "0000086521-06-000008", "EX-13__exhibit13.rows.txt"),
    ("K06", "0000086521-07-000014", "EX-13__exhibit13.rows.txt"), ("K06k", "0000086521-07-000014", "10-K__se10k123106.rows.txt"),
    ("K07", "0000086521-08-000015", "EX-13__ex13sempraannualreport.rows.txt"), ("K07k", "0000086521-08-000015", "10-K__sempra10k2007.rows.txt"),
    ("K08", "0000086521-09-000010", "EX-13__ex13sempra_annualreport2008.rows.txt"), ("K08k", "0000086521-09-000010", "10-K__sempra_10k2008.rows.txt"),
    ("R06", "0000086521-07-000008", "EX-99__ex991.rows.txt")]}
SID = {"K98": K98, "K99": K99, "K00": K00, "K01": K01, "K02": K02, "K03": K03, "K04": K04, "K05": K05, "K06": K06}

# ── rule T over 1997-2006 (the decade of the FY2006 10-K, the vintage public on 2008-01-04): each change from the latest 10-K published
# by then whose table tabulates both years, as tabulated (seams in, as published: the FY2000 five-year summary's revenues include other
# income; the statements' revenue and pre-tax definitions change with the presentation; the 1998 business combination's pooling restates
# 1996-1997 as if combined). The utilities' revenues are the five-year summaries' natural gas and electric rows (the California utilities,
# then the Sempra Utilities); total revenues their total row; the pre-tax margin each statement's income before income taxes (from
# continuing operations, before equity in earnings of certain unconsolidated subsidiaries where the statement so presents it) over its
# total revenues; the utilities' net income (SoCalGas plus SDG&E) the 'Net Income by Business Unit' tables, which start with the FY2002
# 10-K (2000-2002), so its values are 2001-2006: the years the filings report (rule T takes them however few, at least two) ──
RT = {"util": {"unit": 1, "lower_is_better": False, "values": {}, "raw": {}},
      "urev": {"unit": 1, "lower_is_better": False, "values": {}, "raw": {}},
      "revenue": {"unit": 1, "lower_is_better": False, "values": {}, "raw": {}},
      "pt_margin": {"unit": 10, "lower_is_better": False, "values": {}, "raw": {}},
      "eps": {"unit": 1, "lower_is_better": False, "values": {}, "raw": {}}}


def rt_rev(y, f, gas, elec, tot, rows):
    """Revenues of year y against y-1: (prior, current) pairs, millions."""
    ur = [gas[0] + elec[0], gas[1] + elec[1]]
    RT["urev"]["raw"][str(y)] = {"source": SID[f], "utility_revenue_m": ur, "gas_m": gas, "electric_m": elec, "rows": rows}
    RT["urev"]["values"][str(y)] = pct(*ur)
    RT["revenue"]["raw"][str(y)] = {"source": SID[f], "revenue_m": tot, "rows": rows}
    RT["revenue"]["values"][str(y)] = pct(*tot)


def rt_pt(y, f, pti, rev, rows):
    RT["pt_margin"]["raw"][str(y)] = {"source": SID[f], "pti_m": pti, "revenue_m": rev, "rows": rows}
    RT["pt_margin"]["values"][str(y)] = bp(pti[0], rev[0], pti[1], rev[1])


def rt_util(y, f, util, rows):
    RT["util"]["raw"][str(y)] = {"source": SID[f], "utility_ni_m": util, "rows": rows}
    RT["util"]["values"][str(y)] = g2(*util)


# revenues. 1997 (FY2000 10-K, plain text: 2000 1999 1998 1997 1996)
_s = "Gas $ 3,305 $ 2,911 $ 2,752 $ 2,964 $ 2,710 Electric 2,184 1,818 1,865 1,769 1,591"
g_ = S(D["K00"], _s, "3,305", "2,911", "2,752", "2,964", "2,710")
e_ = S(D["K00"], _s, "2,184", "1,818", "1,865", "1,769", "1,591")
_t = "Other income 106 50 15 39 24 ---------------------------------------------------- Total $ 7,143 $ 5,410 $ 4,996 $ 5,108 $ 4,520"
t_ = S(D["K00"], _t, "7,143", "5,410", "4,996", "5,108", "4,520")
rt_rev(1997, "K00", [g_[4], g_[3]], [e_[4], e_[3]], [t_[4], t_[3]], [_s, _t])
# 1998 (FY2001 10-K: 2001 2000 1999 1998 1997)
FY_SUM = r"^FIVE[ -]YEAR SUMMARY"
_g, _rg, _ = row(D["K01"], "Gas", anchor=FY_SUM)
_e, _re, _ = row(D["K01"], "Electric", anchor=FY_SUM)
_tt, _rt, _ = row(D["K01"], "Total", anchor=FY_SUM)
assert len(_g) == len(_e) == len(_tt) == 5
rt_rev(1998, "K01", [_g[4], _g[3]], [_e[4], _e[3]], [_tt[4], _tt[3]], [_rg, _re, _rt])
REV1997 = (_tt[4], _rt)
# 1999 (FY2002 10-K, preformatted: 2002 2001 2000 1999 1998)
_s = "Gas $ 3,255 $ 4,371 $ 3,305 $ 2,911 $ 2,752 Electric 1,262 1,676 2,184 1,818 1,865"
g_ = S(D["K02"], _s, "3,255", "4,371", "3,305", "2,911", "2,752")
e_ = S(D["K02"], _s, "1,262", "1,676", "2,184", "1,818", "1,865")
_t = "Total $ 6,020 $ 7,730 $ 6,760 $ 5,360 $ 4,981"
t_ = S(D["K02"], _t, "6,020", "7,730", "6,760", "5,360", "4,981")
rt_rev(1999, "K02", [g_[4], g_[3]], [e_[4], e_[3]], [t_[4], t_[3]], [_s, _t])
REV1998 = (t_[4], _t)
# 2000 (FY2003 10-K, preformatted: 2003 2002 2001 2000 1999)
_s = "Gas $ 4,010 $ 3,263 $ 4,371 $ 3,305 $ 2,911 Electric 1,787 1,282 1,676 2,184 1,818"
g_ = S(D["K03"], _s, "4,010", "3,263", "4,371", "3,305", "2,911")
e_ = S(D["K03"], _s, "1,787", "1,282", "1,676", "2,184", "1,818")
_t = "Total $ 7,887 $ 6,048 $ 7,730 $ 6,760 $ 5,360"
t_ = S(D["K03"], _t, "7,887", "6,048", "7,730", "6,760", "5,360")
rt_rev(2000, "K03", [g_[4], g_[3]], [e_[4], e_[3]], [t_[4], t_[3]], [_s, _t])
REV1999 = (t_[4], _t)
# 2001 (FY2004 10-K: 2004 2003 2002 2001 2000)
_g, _rg, _ = row(D["K04"], "Natural Gas", anchor=FY_SUM)
_e, _re, _ = row(D["K04"], "Electric", anchor=FY_SUM)
_tt, _rt, _ = row(D["K04"], "Total", anchor=FY_SUM)
rt_rev(2001, "K04", [_g[4], _g[3]], [_e[4], _e[3]], [_tt[4], _tt[3]], [_rg, _re, _rt])
REV2000 = (_tt[4], _rt)
# 2002 (FY2005 10-K: 2005 2004 2003 2002 2001)
_g, _rg, _ = row(D["K05"], "Natural gas", anchor=FY_SUM)
_e, _re, _ = row(D["K05"], "Electric", anchor=FY_SUM)
_tt, _rt, _ = row(D["K05"], "Total operating revenues", anchor=FY_SUM)
rt_rev(2002, "K05", [_g[4], _g[3]], [_e[4], _e[3]], [_tt[4], _tt[3]], [_rg, _re, _rt])
REV2001 = (_tt[4], _rt)
# 2003-2006 (FY2006 10-K: 2006 2005 2004 2003 2002)
_g, _rg, _ = row(D["K06"], "Natural gas", anchor=FY_SUM)
_e, _re, _ = row(D["K06"], "Electric", anchor=FY_SUM)
_tt, _rt, _ = row(D["K06"], "Total operating revenues", anchor=FY_SUM)
for i, y in enumerate((2006, 2005, 2004, 2003)):
    rt_rev(y, "K06", [_g[i + 1], _g[i]], [_e[i + 1], _e[i]], [_tt[i + 1], _tt[i]], [_rg, _re, _rt])

# the pre-tax margin. 1997 (FY1998 10-K statement: 1998 1997 1996)
_r = "Total 5,525 5,127 4,524"
r_ = S(D["K98"], "Other income 44 58 28 -------- -------- -------- " + _r, "5,525", "5,127", "4,524")
_p = "Income Before Income Taxes 432 733 727"
p_ = S(D["K98"], _p, "432", "733", "727")
rt_pt(1997, "K98", [p_[2], p_[1]], [r_[2], r_[1]], [_r, _p])
# 1998 (FY1999 10-K statement: 1999 1998 1997)
_r = "Other income 75 34 46 ------------------------ Total 5,435 5,015 5,115"
r_ = S(D["K99"], _r, "5,435", "5,015", "5,115")
_p = "Income Before Income Taxes 573 432 733"
p_ = S(D["K99"], _p, "573", "432", "733")
rt_pt(1998, "K99", [p_[2], p_[1]], [r_[2], r_[1]], [_r, _p])
# 1999 (FY2000 10-K statement: 2000 1999 1998)
_r = "Other income 106 50 15 ---- ---- ---- Total 7,143 5,410 4,996"
r_ = S(D["K00"], _r, "7,143", "5,410", "4,996")
_p = "Income before income taxes 699 573 432"
p_ = S(D["K00"], _p, "699", "573", "432")
rt_pt(1999, "K00", [p_[2], p_[1]], [r_[2], r_[1]], [_r, _p])
# 2000 (FY2001 10-K statement: 2001 2000 1999)
ST_OLD = r"^STATEMENTS OF CONSOLIDATED INCOME"
_rr, _rrr, _ = row(D["K01"], "Total", anchor=ST_OLD)
_pp, _rpp, _ = row(D["K01"], "Income before income taxes", anchor=ST_OLD)
rt_pt(2000, "K01", [_pp[2], _pp[1]], [_rr[2], _rr[1]], [_rrr, _rpp])
# 2001 (FY2002 10-K statement: 2002 2001 2000)
_r = "Total 6,020 7,730 6,760 ----------------------------- OPERATING EXPENSES"
r_ = S(D["K02"], _r, "6,020", "7,730", "6,760")
_p = "Income before income taxes 721 731 699"
p_ = S(D["K02"], _p, "721", "731", "699")
rt_pt(2001, "K02", [p_[2], p_[1]], [r_[2], r_[1]], [_r, _p])
# 2002 (FY2003 10-K statement: 2003 2002 2001)
_r = "Total 7,887 6,048 7,730 ------- ------- ------- OPERATING EXPENSES"
r_ = S(D["K03"], _r, "7,887", "6,048", "7,730")
_p = "Income before income taxes 742 721 731"
p_ = S(D["K03"], _p, "742", "721", "731")
rt_pt(2002, "K03", [p_[2], p_[1]], [r_[2], r_[1]], [_r, _p])
ST = r"^STATEMENTS OF CONSOLIDATED INCOME"
PTI = (r"(Income from continuing operations before income taxes( and)?|equity in earnings( \(losses\))? of certain unconsolidated subsidiaries|"
       r"Income from continuing operations before income taxes and equity (in )?earnings( \(losses\))? of certain unconsolidated subsidiaries)")
# 2003 (FY2004 10-K statement: 2004 2003 2002)
_rr, _rrr, _ = row(D["K04"], "Total operating revenues", anchor=ST)
_pp, _rpp, _ = row(D["K04"], PTI, anchor=ST)
rt_pt(2003, "K04", [_pp[2], _pp[1]], [_rr[2], _rr[1]], [_rrr, _rpp])
# 2004 (FY2005 10-K statement: 2005 2004 2003)
_rr, _rrr, _ = row(D["K05"], "Total operating revenues", anchor=ST)
_pp, _rpp, _ = row(D["K05"], PTI, anchor=ST)
rt_pt(2004, "K05", [_pp[2], _pp[1]], [_rr[2], _rr[1]], [_rrr, _rpp])
# 2005-2006 (FY2006 10-K statement: 2006 2005 2004)
_rr, _rrr, _ = row(D["K06"], "Total operating revenues", anchor=ST)
_pp, _rpp, _ = row(D["K06"], PTI, anchor=ST)
for i, y in enumerate((2006, 2005)):
    rt_pt(y, "K06", [_pp[i + 1], _pp[i]], [_rr[i + 1], _rr[i]], [_rrr, _rpp])

# the utilities' net income (SoCalGas plus SDG&E, the business unit tables' 'Total Utilities' or 'Total Sempra Utilities' rows)
_u = "Total Utilities 415 384 351"
u_ = S(D["K02"], _u, "415", "384", "351")
rt_util(2001, "K02", [u_[2], u_[1]], [_u])
_u = "Total Utilities 543 415 384"
u_ = S(D["K03"], _u, "543", "415", "384")
rt_util(2002, "K03", [u_[2], u_[1]], [_u])
BU = r"^Net Income (\(Loss\) )?by Business Unit"
# the HTML business unit rows carry a share-of-total column after each year's figure (value, %, value, %, value, %)
_uu, _ru, _ = row(D["K04"], "Total Utilities", anchor=BU)
_v4 = [_uu[0], _uu[2], _uu[4]]                         # 2004 2003 2002
rt_util(2003, "K04", [_v4[2], _v4[1]], [_ru])
_uu, _ru, _ = row(D["K05"], "Total California Utilities", anchor=BU)
_v5 = [_uu[0], _uu[2], _uu[4]]                         # 2005 2004 2003
rt_util(2004, "K05", [_v5[2], _v5[1]], [_ru])
_uu, _ru, _ = row(D["K06"], "Total Sempra Utilities", anchor=BU)
_v6 = [_uu[0], _uu[2], _uu[4]]
for i, y in enumerate((2006, 2005)):
    rt_util(y, "K06", [_v6[i + 1], _v6[i]], [_ru])
assert sorted(RT["util"]["values"]) == [str(y) for y in range(2001, 2007)]
for k in ("urev", "revenue", "pt_margin"):
    assert sorted(RT[k]["values"]) == [str(y) for y in range(1997, 2007)], k


def rule_t(rt):
    out = {}
    for k, r_ in rt.items():
        v = sorted(r_["values"].values())
        n = len(v)
        med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        worst, best = v[0], v[-1]
        u_ = r_["unit"]
        rd = lambda x: int(math.floor(x / u_ + 0.5) * u_)
        r_["thresholds"] = dict(zip(("BEAR", "BASE", "BULL", "XBULL"), (rd(worst + (worst - med)), rd(worst), rd(med), rd(best))))
        out[k] = r_["thresholds"]
    return out


# ── the EPS history: diluted EPS from continuing operations before extraordinary items and the cumulative effect of accounting changes,
# GAAP, each year from the latest filing that reports it (no filing publishes a full year excluding one-offs, and no year meets the AAPL
# FY2002 test or its mirror: the largest listed items are 1998's business combination expenses, $85 million after tax against $294
# million of net income, 2005's litigation and 2006's asset sale gains and Argentine write-down) ──
H = {}       # year -> (EPS, source id, the row or snippet that prints it)
_s97 = "Diluted | 2.52 | 2.06 | 1.66 | 1.24 | 1.82"
_d01, _rd01, _ = row(D["K01"], "Diluted", anchor=FY_SUM)
assert _d01 == [2.52, 2.06, 1.66, 1.24, 1.82], _d01
H[1997] = (_d01[4], K01, _rd01)
_s = "Income before extraordinary item per common share: Basic $ 2.80 $ 2.54 $ 2.06 $ 1.66 $ 1.24 Diluted $ 2.79 $ 2.52 $ 2.06 $ 1.66 $ 1.24"
H[1998] = (S(D["K02"], _s, "2.79", "2.52", "2.06", "1.66", "1.24")[4], K02, _s)
_s = "Net income per common share: Basic $ 3.07 $ 2.88 $ 2.54 $ 2.06 $ 1.66 Diluted $ 3.03 $ 2.87 $ 2.52 $ 2.06 $ 1.66"
H[1999] = (S(D["K03"], _s, "3.03", "2.87", "2.52", "2.06", "1.66")[4], K03, _s)
_d04, _rd04, _ = row(D["K04"], "Diluted", anchor=FY_SUM)
assert _d04 == [3.93, 3.24, 2.79, 2.52, 2.06], _d04
H[2000] = (_d04[4], K04, _rd04)
_d05, _rd05, _ = row(D["K05"], "Diluted", anchor=FY_SUM)
assert _d05 == [3.69, 3.93, 3.24, 2.79, 2.52], _d05
H[2001] = (_d05[4], K05, _rd05)
_d06, _rd06, _ = row(D["K06"], "Diluted", anchor=FY_SUM)
assert _d06 == [4.17, 3.62, 3.92, 3.48, 2.87], _d06
for i, y in enumerate((2006, 2005, 2004, 2003, 2002)):
    H[y] = (_d06[i], K06, _rd06)
# 1997-1999 have no discontinued operation, extraordinary item or accounting change: the FY1998 statement prints net income only, and
# the FY2002 summary's income before extraordinary item equals net income for 1998-2001
Q_1998 = quote(D["K98"], "Expenses related to the business combinations were $85 million ($0.36 per share) and $20 million ($0.08 per share), "
               "aftertax, for 1998 and 1997, respectively.")
EPS_NOTE = ("diluted EPS from continuing operations before extraordinary items and the cumulative effect of accounting changes (Sempra "
            "Energy's own five-year summary line; 1997-1999 had none of those, so net income per diluted share), GAAP, each year from the "
            "latest filing that reports it: no filing publishes a full year excluding one-offs, and no year meets the AAPL FY2002 test or "
            f"its mirror (1998: '{Q_1998}', against $294 million of net income)")

# ── the history vintages ───────────────────────────────────────────────────────────────────────────────────────────────────────
WHY_HOLD = {2006: "Sempra Energy is a Fortune 500 energy services holding company.",
            2007: "Sempra Energy is a Fortune 500 energy services holding company.",
            2008: "Sempra Energy is a Fortune 500 energy services holding company whose business units provide electric, natural gas and other energy products and services to their customers."}
WHY_RISK = {2006: "The Sempra Utilities are subject to extensive regulation by state, federal and local legislation and regulatory authorities, which may adversely affect the operations, performance and growth of their businesses.",
            2007: "The Sempra Utilities are subject to extensive regulation by state, federal and local legislation and regulatory authorities, which may adversely affect the operations, performance and growth of their businesses.",
            2008: "Sempra Energy's cash flows, ability to pay dividends and ability to meet its debt obligations largely depend on the performance of its subsidiaries."}
LISTING = {2006: "Sempra Energy common stock is traded on the New York Stock Exchange.",
           2007: "Sempra Energy common stock is traded on the New York Stock Exchange.",
           2008: "Our common stock is traded on the New York Stock Exchange."}
CFS = r"^STATEMENTS OF CONSOLIDATED CASH FLOWS"
DIL = r"Weighted-average number of shares outstanding \(thousands\)"

# the diluted share counts and revenues the history needs before each vintage's own statements
_sh97 = S(D["K99"], "Diluted $432 237,249 $1.82", "237,249")[0]
_s = "Diluted* 208,345 237,553 237,124"
_sh98 = S(D["K00"], _s, "208,345", "237,553", "237,124")[2]
_b01, _rb01, _ = row(D["K01"], r"Diluted\*", anchor=ST_OLD)
assert _b01 == [205338, 208345, 237553], _b01
_s = "Diluted* 206,062 205,338 208,345"
_sh00 = S(D["K02"], _s, "206,062", "205,338", "208,345")[2]
_s2 = "Diluted 214,482 206,062 205,338"
_sh01 = S(D["K03"], _s2, "214,482", "206,062", "205,338")[2]
_b04, _rb04, _ = row(D["K04"], DIL, anchor=ST, nth=2)
assert _b04 == [233852, 214482, 206062], _b04
_b05, _rb05, _ = row(D["K05"], DIL, anchor=ST, nth=2)
assert _b05 == [252088, 233852, 214482], _b05
YEAR = {   # year -> {"eps": (v, sid, row), "rev": (v, sid, row), "sh": (v, sid, row)}
    1997: {"rev": (REV1997[0], K01, REV1997[1]), "sh": (_sh97, K99, "Diluted $432 237,249 $1.82 (the EPS note, 1997)")},
    1998: {"rev": (REV1998[0], K02, REV1998[1]), "sh": (_sh98, K00, "Diluted* 208,345 237,553 237,124")},
    1999: {"rev": (REV1999[0], K03, REV1999[1]), "sh": (_b01[2], K01, _rb01)},
    2000: {"rev": (REV2000[0], K04, REV2000[1]), "sh": (_sh00, K02, "Diluted* 206,062 205,338 208,345")},
    2001: {"rev": (REV2001[0], K05, REV2001[1]), "sh": (_sh01, K03, "Diluted 214,482 206,062 205,338")},
    2002: {"sh": (_b04[2], K04, _rb04)},
    2003: {"sh": (_b05[2], K05, _rb05)},
}
for y in YEAR:
    if y in H:
        YEAR[y]["eps"] = H[y]
for y in (2002,):
    YEAR[y]["eps"] = H[y]


def vintage(fy, sid):
    """One 10-K vintage: its five-year summary, statement of income, statement of cash flows; the ten fiscal years to the latest one,
    earlier years from YEAR (the latest earlier filing that reports them)."""
    p, k = D[f"K{fy % 100:02d}"], D[f"K{fy % 100:02d}k"]
    cont, rcont, _ = row(p, "Diluted", anchor=FY_SUM)
    revr = r"Total (operating )?revenues"
    rev5, rrev5, _ = row(p, revr, anchor=FY_SUM)
    assert len(cont) == len(rev5) == 5
    yrs = list(range(fy, fy - 5, -1))
    ut, rut, _ = row(p, "Sempra Utilities", anchor=ST)
    gl, rgl, _ = row(p, "Sempra Global and parent", anchor=ST)
    trev, rtrev, _ = row(p, revr, anchor=ST)
    pti, rpti, _ = row(p, PTI, anchor=ST)
    tax, rtax, _ = row(p, "Income tax expense", anchor=ST)
    sh, rsh, _ = row(p, DIL, anchor=ST, nth=2)
    ocf, rocf, _ = row(p, "Net cash provided by operating activities", anchor=CFS)
    capex, rcapex, _ = row(p, "Expenditures for property, plant and equipment", anchor=CFS)
    divp, rdivp, _ = row(p, "Common dividends paid", anchor=CFS)
    rep, rrep, _ = row(p, "Repurchases of common stock", anchor=CFS)
    assert trev[0] == rev5[0], (fy, "the statement's revenue equals the summary's")
    hold = quote(p, WHY_HOLD[fy])
    risk = quote(k, WHY_RISK[fy])
    quote(p if fy == 2008 else k, LISTING[fy])
    for d_ in (p, k):
        assert "cyclical" not in text(d_)[0].lower(), (fy, "a 10-K that says cyclical")
    ys = {}
    for y, d_ in YEAR.items():
        ys[y] = dict(d_)
    for i, y in enumerate(yrs):
        ys.setdefault(y, {})
        ys[y]["eps"] = (cont[i], sid, rcont)
        ys[y]["rev"] = (rev5[i], sid, rrev5)
    for i, y in enumerate(yrs[:3]):
        ys[y]["sh"] = (sh[i], sid, rsh)
    keep = list(range(fy - 9, fy + 1))
    for y in keep:
        assert {"eps", "rev", "sh"} <= set(ys[y]), (fy, y, sorted(ys[y]))
    K = lambda f: {str(y): f(ys[y]) for y in keep}
    v = {"published": SOURCES[sid]["published"],
         "sources": sorted({sid} | {ys[y][c][1] for y in keep for c in ("eps", "rev", "sh")}, key=lambda x: int(x[2:])),
         "company": "Sempra Energy", "exchange": "NYSE", "symbol": "SRE",
         "business_line": ("an energy services holding company: San Diego Gas & Electric and Southern California Gas (regulated California "
                           "utilities) and Sempra Global (commodities, generation, pipelines and storage, LNG)"),
         "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {str(y): f"{y}-12-31" for y in keep},
         "eps_normalized": K(lambda d_: d_["eps"][0]), "eps_sources": K(lambda d_: d_["eps"][1]), "eps_rows": K(lambda d_: d_["eps"][2]),
         "revenue_usd_b": K(lambda d_: round(d_["rev"][0] / 1000, 4)), "revenue_sources": K(lambda d_: d_["rev"][1]),
         "diluted_shares_m": K(lambda d_: round(d_["sh"][0] / 1000, 3)), "shares_sources": K(lambda d_: d_["sh"][1]),
         "shares_note": ("weighted average shares outstanding, diluted, millions (each year from the latest statement of income or EPS note "
                         "that reports it)"),
         "normalization": EPS_NOTE,
         "pe_window_start": "1998-06-29",
         "pe_window_note": ("the stock's first trading day: Sempra Energy's common stock began trading after the 1998-06-26 business "
                            "combination (Yahoo's SRE series starts 1998-06-29); the predecessors' stocks are other issuers"),
         "check_pretax_margin": mg(pti[0], trev[0]),
         "check_pretax_note": f"FY{fy % 100:02d} income before income taxes ${pti[0]:,.0f}M / revenues ${trev[0]:,.0f}M (the statement of income)",
         "prev_fy_pt_margin": mg(pti[0], trev[0]),
         "tax_rate": round(abs(tax[0]) / pti[0], 4),
         "tax_note": f"FY{fy % 100:02d} income tax expense ${abs(tax[0]):,.0f}M / pre-tax income ${pti[0]:,.0f}M",
         "prev_fy_sales_growth": round((trev[0] / trev[1] - 1) * 100, 1),
         "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((ocf[0] + capex[0]) / 1000, 2),
         "fcf_note": (f"net cash provided by operating activities ${ocf[0]:,.0f}M less expenditures for property, plant and equipment "
                      f"${-capex[0]:,.0f}M (consolidated)"),
         "cash_return_text": (f"common dividends paid ${-divp[0]:,.0f}M in {fy}; repurchases of common stock "
                              + (f"${-rep[0]:,.0f}M" if rep[0] else "none") + " (the statement of cash flows)"),
         "groups": [["Sempra Utilities", round(ut[0] / 1000, 3), round((ut[0] / ut[1] - 1) * 100, 1)],
                    ["Sempra Global and parent", round(gl[0] / 1000, 3), round((gl[0] / gl[1] - 1) * 100, 1)]],
         "groups_basis": f"FY{fy % 100:02d} revenues by line (the statement of income)",
         "margin_signal_name": "EPS growth (continuing operations)",
         "kind": "DURABLE",
         "kind_text": "A California utility holding company with energy infrastructure and commodities businesses",
         "why": (f"'{hold}' '{risk}' (the FY{fy} 10-K's own words; no Sempra Energy 10-K or annual report of FY2006{'' if fy == 2006 else f'-FY{fy}'} uses the word "
                 "cyclical, so DURABLE, the MU, SO, NEE, EIX and PCG rule)"),
         "listing_quote": LISTING[fy],
         "rows": [rcont, rrev5, rut, rgl, rtrev, rpti, rtax, rsh, rocf, rcapex, rdivp, rrep]}
    return v


V = [vintage(2006, K06)]

# EPS rule T on the FY2006 history (the vintage public on 2008-01-04): the changes between its consecutive years
for y in range(1998, 2007):
    a, b = V[0]["eps_normalized"][str(y - 1)], V[0]["eps_normalized"][str(y)]
    RT["eps"]["raw"][str(y)] = {"source": V[0]["eps_sources"][str(y)], "eps": [a, b], "rows": [V[0]["eps_rows"][str(y - 1)], V[0]["eps_rows"][str(y)]]}
    RT["eps"]["values"][str(y)] = g2(a, b)

# FY2007 and FY2008 vintages: the years before each 10-K's five-year summary, from the latest earlier filing that reports them
for y in (2002,):
    YEAR[y]["rev"] = (V[0]["revenue_usd_b"]["2002"] * 1000, K06, _rt)
_b06, _rb06, _ = row(D["K06"], DIL, anchor=ST, nth=2)
assert _b06 == [261368, 252088, 233852], _b06
YEAR[2003] = {"eps": H[2003], "rev": (V[0]["revenue_usd_b"]["2003"] * 1000, K06, _rt), "sh": (_b05[2], K05, _rb05)}
YEAR[2004] = {"sh": (_b06[2], K06, _rb06)}
V.append(vintage(2007, K07))
_b07, _rb07, _ = row(D["K07"], DIL, anchor=ST, nth=2)
assert _b07 == [264004, 261368, 252088], _b07
_c07, _rc07, _ = row(D["K07"], "Diluted", anchor=FY_SUM)
_t07, _rt07, _ = row(D["K07"], r"Total operating revenues", anchor=FY_SUM)
YEAR[2003] = {"eps": (_c07[4], K07, _rc07), "rev": (_t07[4], K07, _rt07), "sh": (_b05[2], K05, _rb05)}
YEAR[2004]["sh"] = (_b06[2], K06, _rb06)
YEAR[2005] = {"sh": (_b07[2], K07, _rb07)}
V.append(vintage(2008, K08))
for v_ in V:
    assert min(int(y) for y in v_["eps_normalized"]) == int(v_["fy_label"][2:]) + 2000 - 9

# ── the earnings releases (the prints): each 8-K exhibit 99.1's statement of consolidated income (Table A) and business unit earnings
# (Table D). Every release prints the quarter's own three-month columns (the first two). The utilities' net income is San Diego Gas &
# Electric's plus Southern California Gas's (Table D's first two rows) ──
PRINTS = []
REL = [("SE13", "0000086521-07-000048", "Q2 2007", 2007, 2, "Aug 2", "Q3 print (early November)"),
       ("SE14", "0000086521-07-000066", "Q3 2007", 2007, 3, "Nov 1", "Q4 print (late February)"),
       ("SE15", "0000086521-08-000009", "Q4 2007", 2007, 4, "Feb 26", "Q1 print (early May)"),
       ("SE16", "0000086521-08-000025", "Q1 2008", 2008, 1, "May 2", "Q2 print (early August)"),
       ("SE17", "0000086521-08-000037", "Q2 2008", 2008, 2, "Aug 7", "Q3 print (early November)"),
       ("SE18", "0000086521-08-000058", "Q3 2008", 2008, 3, "Nov 10", "Q4 print (late February)"),
       ("SE19", "0000086521-09-000004", "Q4 2008", 2008, 4, "Feb 24", "Q1 print (early May)"),
       ("SE20", "0000086521-09-000020", "Q1 2009", 2009, 1, "May 5", "Q2 print (early August)"),
       ("SE21", "0000086521-09-000040", "Q2 2009", 2009, 2, "Jul 31", "Q3 print (early November)"),
       ("SE22", "0000086521-09-000058", "Q3 2009", 2009, 3, "Nov 9", "Q4 print (late February)")]


def rel_path(acc):
    return path(acc, "EX-99__*1.rows.txt")


TA = r"^Table A"
TD = r"^Table D"
REVR = r"Total (operating )?revenues"
PTI_Q = (r"(equity in earnings( \(losses\))? of certain unconsolidated subsidiaries|Income from continuing operations before income taxes "
         r"and equity earnings of certain unconsolidated subsidiaries|Income before income taxes and equity earnings of certain "
         r"unconsolidated subsidiaries)")
for sid, acc, qtr, fy, qn, rel, nxt in REL:
    src(sid, acc, f"Sempra Energy {qtr} results (8-K exhibit 99.1)", f"the {qtr} print" + (" and its EPS guidance" if sid in ("SE15", "SE17", "SE19", "SE21") else ""))
    p = rel_path(acc)
    ur, rur, _ = row(p, "Sempra Utilities", anchor=TA)
    rev, rrev, _ = row(p, REVR, anchor=TA)
    pti, rpti, _ = row(p, PTI_Q, anchor=TA)
    dv, rdv, _ = row(p, "Dividends declared per share of common stock", anchor=TA)
    if fy == 2009:
        eg, reg, _ = row(p, "Diluted earnings per common share", anchor=TA)
        sh, rsh, _ = row(p, r"Weighted-average number of shares outstanding, diluted \(thousands\)", anchor=TA)
    else:
        eg, reg, _ = row(p, "Income from continuing operations", anchor=TA, after=r"^Diluted earnings per share")
        sh, rsh, _ = row(p, r"Weighted-average number of shares outstanding \(thousands\)", anchor=TA, after=r"^Diluted earnings per share")
    sd, rsd, _ = row(p, "San Diego Gas & Electric", anchor=TD)
    sc, rsc, _ = row(p, "Southern California Gas", anchor=TD)
    u_q, u_q0 = sd[0] + sc[0], sd[1] + sc[1]
    raw = {"rev_m": rev[0], "rev_prior_m": rev[1], "urev_m": ur[0], "urev_prior_m": ur[1], "pti_m": pti[0], "pti_prior_m": pti[1],
           "util_m": u_q, "util_prior_m": u_q0, "sdge_m": sd[0], "socalgas_m": sc[0], "eps_q": eg[0], "eps_q_prior": eg[1],
           "dil_sh_m": round(sh[0] / 1000, 3), "dividend_q": round(dv[0], 3)}
    ptm, ptm0 = mg(pti[0], rev[0]), mg(pti[1], rev[1])
    usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
    m = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"
    pr = {
        "quarter": qtr, "fy": fy, "q": qn, "published": SOURCES[sid]["published"], "source": sid, "release": rel,
        "release_time": SOURCES[sid]["filed"],
        "raw": raw, "rows": {"utility_revenue": rur, "revenues": rrev, "pretax": rpti, "shares": rsh, "dividend": rdv, "eps": reg,
                             "sdge": rsd, "socalgas": rsc},
        "sales_b": round(rev[0] / 1000, 3), "sales_pct": g1(rev[1], rev[0]),
        "util_pct": g1(u_q0, u_q), "urev_pct": g1(ur[1], ur[0]),
        "ptm": ptm, "ptm_bp": round((ptm - ptm0) * 100, 1),
        "eps_q": eg[0], "eps_q_prior": eg[1], "eps_pct": g1(eg[1], eg[0]), "diluted_shares_m": round(sh[0] / 1000, 3),
        "shares_note": "diluted, the quarter's weighted average",
        "sales_note": f"total revenues {m(rev[0])} vs {m(rev[1])} a year earlier",
        "util_note": f"the Sempra Utilities' net income (SDG&E {m(sd[0])}, SoCalGas {m(sc[0])}) {m(u_q)} vs {m(u_q0)}",
        "urev_note": f"Sempra Utilities revenues {m(ur[0])} vs {m(ur[1])}",
        "margin_note": f"income before income taxes {m(pti[0])} ({ptm:.2f}% of revenues) vs {m(pti[1])} ({ptm0:.2f}%)",
        "eps_note": f"diluted {usd(eg[0])} vs {usd(eg[1])}" + ("" if fy == 2009 else " (continuing operations)"),
        "div_note": f"dividends declared {usd(raw['dividend_q'])} a share in the quarter",
        "next_print": nxt, "source_title": f"Sempra Energy {qtr} results (8-K exhibit 99.1)"}
    PRINTS.append(pr)

# ── EPS guides: Sempra Energy's earnings-per-share guidance (GAAP, diluted, net income) as each release states it; a one-sided bound
# ('exceed $4 per share') and words ('on track to meet') keep the last numeric range ──
G = []


def rp(sid):
    return rel_path(next(a for s_, a, *_ in REL if s_ == sid))


def guide(fy, sid, path_, doc, rng, q_):
    G.append({"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "eps_guide": rng, "quote": quote(path_, q_)})


guide(2007, "SE12", D["R06"], "Q4 2006 release", [3.75, 3.95], "Sempra Energy today updated its 2007 earnings-per-share guidance to a range "
      "of $3.75 to $3.95 from previous guidance of $3.50 to $3.70.")
guide(2008, "SE15", rp("SE15"), "Q4 2007 release", [3.65, 3.85], "Sempra Energy today reaffirmed its prior 2008 earnings-per-share guidance of "
      "$3.65 to $3.85.")
guide(2008, "SE17", rp("SE17"), "Q2 2008 release", [3.80, 4.00], "Sempra Energy today also announced an increase in its earnings guidance for "
      "2008 to a range of $3.80 to $4 per share from the previous range of $3.65 to $3.85 per share.")
guide(2009, "SE19", rp("SE19"), "Q4 2008 release", [4.35, 4.60], "Sempra Energy today reaffirmed its previous earnings-per-share outlook for "
      "2009 of a range of $4.35 per share to $4.60 per share.")
guide(2009, "SE21", rp("SE21"), "Q2 2009 release", [4.35, 4.60], "Sempra Energy today reaffirmed its previously announced 2009 "
      "earnings-per-share guidance range of $4.35 to $4.60.")
# the words and the one-sided bound, kept as notes (no field)
GUIDE_WORDS = {
    "SE14": quote(rp("SE14"), "Our 2007 earnings guidance was $3.75 to $3.95 per share. We now expect to exceed $4 per share for the full year."),
    "SE20": quote(rp("SE20"), "We had an outstanding first quarter – a solid step toward meeting our 2009 financial objectives,"),
    "SE22": quote(rp("SE22"), "We remain on track to meet our 2009 financial targets."),
}
# the commodities joint venture's 2008 earnings range (a segment component, display only)
SEG_RANGE = quote(rp("SE18"), "we expect to meet our previously provided range for this segment of $250 million to $350 million in 2008")

# ── dividends: each print's 'Dividends declared per share of common stock' for the quarter, but for the Q4 2006 and Q4 2007 releases,
# which state the raised rate (the boards' increases of February 2007 and February 2008) ──
Q_DIV06 = quote(D["R06"], "Sempra Energy’s board of directors last week increased the dividend on common shares on an annualized basis to "
                "$1.24 per share from $1.20 per share.")
Q_DIV07 = quote(rp("SE15"), "As announced previously, following the close of the transaction with RBS, Sempra Energy intends to increase its "
                "quarterly dividend to $0.35, or $1.40 annually, from the current quarterly dividend of $0.32, or $1.28 annually, and "
                "maintain a targeted dividend payout ratio of 35 percent to 40 percent of net income.")
DIV = []
for p_ in PRINTS:
    q_ = 0.32 if p_["source"] == "SE15" else p_["raw"]["dividend_q"]
    note = (f"${q_:.2f} a quarter, ${q_ * 4:.2f} a year: " +
            (f"the Q4 2007 release's current quarterly dividend: '{Q_DIV07}' (the $0.35 an intention until declared)" if p_["source"] == "SE15"
             else f"the {p_['quarter']} release's 'Dividends declared per share of common stock' for the quarter"))
    DIV.append({"published": p_["published"], "quarterly": q_, "source": p_["source"], "note": note})
DIV.insert(0, {"published": SOURCES["SE12"]["published"], "quarterly": 0.31, "source": "SE12",
               "note": f"$0.31 a quarter, $1.24 a year: the Q4 2006 release: '{Q_DIV06}'"})
assert [d["quarterly"] for d in DIV] == [0.31, 0.31, 0.31, 0.32, 0.32, 0.35, 0.35, 0.35, 0.39, 0.39, 0.39]

facts = {
    "_doc": ("Point-in-time fact sheet for SRE retrospectives (retro/build_sre.py): Sempra Energy (NYSE: SRE), the holding company of "
             "San Diego Gas & Electric and Southern California Gas and of Sempra Global. Generated by retro/generators/sre/gen_sre.py "
             "(2008-2009) from the company's filings; do not edit by hand. Every value carries its source and the source's publication "
             "date (EDGAR's acceptance time, ET)."),
    "ticker": "SRE",
    "sources": SOURCES,
    "history_vintages": V,
    "prints": PRINTS,
    "guides": [],
    "eps_guides": G,
    "guide_words": [{"fy": {"SE14": 2007, "SE20": 2009, "SE22": 2009}[s], "published": SOURCES[s]["published"], "source": s, "quote": q}
                    for s, q in GUIDE_WORDS.items()],
    "segment_ranges": [{"fy": 2008, "published": SOURCES["SE18"]["published"], "source": "SE18", "quote": SEG_RANGE,
                        "note": "RBS Sempra Commodities' 2008 earnings range: a segment component, display only (the MSFT segment rule)"}],
    "dividends": DIV,
    "events": [],
    "company_names": [],
    "listings": [{"symbol": "SRE", "exchange": "NYSE", "published": SOURCES[K06]["published"], "effective": SOURCES[K06]["published"],
                  "source": K06, "note": LISTING[2006] + " (the FY2006 10-K; the releases say 'NYSE: SRE')"}],
    "splits": [],
    "rule_t": {},
    "price_basis": ("Yahoo SRE, whose one factor is the 2023-08-22 two-for-one split, after every built date: Yahoo's close times the "
                    "factors after a date is the price as traded"),
    "distributions": [],
    "eps_notes": {"1998": Q_1998},
}
th = rule_t(RT)
facts["rule_t"] = RT
for k, t in th.items():
    print(k, t, RT[k]["values"])
out = A.out or os.path.join(REPO, "retro", "facts", "SRE.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_sre.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"wrote {out}: {len(SOURCES)} sources, {len(V)} vintages, {len(PRINTS)} prints, {len(G)} guides; "
      f"checklist {ck} ({sum(len(s) for s in CHECK.values())} strings)")
