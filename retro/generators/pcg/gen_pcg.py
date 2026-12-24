#!/usr/bin/env python3
"""Generate retro/facts/PCG.json (2008-2009) from PG&E Corporation's own filings (edgar.py's converted documents).

PG&E Corporation (NYSE: PCG, CIK 1004980) files a combined 10-K with its utility, Pacific Gas and Electric Company: the series uses PG&E
Corporation's consolidated figures and per-share data. Every raw figure is read from its own filing: in the HTML filings from its labelled
row of a named table (the row text is kept in the fact and written to the verbatim checklist); in the plain-text FY2000 10-K it is typed
once with the snippet of the filing that holds it, and the script asserts the snippet is there (whitespace, table rules, '|', '$' and dot
leaders flattened on both sides) and that the typed figures are consecutive numbers in it. Every rate, margin, change and rule-T value is
computed, never typed; every quoted sentence is asserted present in its own filing word for word and written to the verbatim checklist
(retro/tools/verbatim.py). Only filings accepted on or before 2009-12-31 are read. The downloads (keep them outside the repo, e.g. in the
session scratchpad):

    python3 retro/tools/edgar.py index 1004980 <dir>
    python3 retro/tools/edgar.py fetch 1004980 <dir> --from 1998-01-01 --to 2009-12-31 --forms 10-K 10-K405
    python3 retro/tools/edgar.py fetch 1004980 <dir> --from 2007-01-01 --to 2009-12-31 --forms 8-K 8-K/A
    python3 retro/tools/edgar.py fetch 1004980 <dir> --from 2003-11-01 --to 2006-12-31 --forms 8-K \
        --acc 0001004980-04-000040 0001047469-05-004224 0001047469-05-004225 0001004980-06-000062 0001004980-03-000255

    python3 -I retro/generators/pcg/gen_pcg.py --filings <dir> [--out retro/facts/PCG.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_pcg.json

Later ranges append to the sheet: keep every source id and fact of this script as it is and add new ones after them (the WMB, OKE,
NEE and EIX pattern), so that each earlier model rebuilds byte for byte.
"""
import argparse
import datetime as dt
import glob
import json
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
CIK = 1004980
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("PCG")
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
        if not p.endswith(".rows.txt") and p.endswith(".htm"):       # a preformatted HTML filing: its tags and entities out
            import html as _h
            raw = _h.unescape(re.sub(r"<[^>]+>", " ", raw))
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
    """The snippet is in the filing p (flattened), and the typed figures are consecutive numbers in it; returns them."""
    f = flat(snippet)
    assert f in text(p)[1], (os.path.basename(p), snippet[:140])
    words = f.split()
    n = len(toks)
    assert any(words[i:i + n] == list(toks) for i in range(len(words) - n + 1)), (snippet[:100], toks)
    CHECK.setdefault(p, [])
    return [num(t) for t in toks]


NUMCELL = re.compile(r"^\(?-?\$?\s*(\d[\d,]*(\.\d+)?|\.\d+)\)?\*?$|^[—–-]$")


def cells_of(line):
    line = re.sub(r"\(\$ \| ([\d.,]+)\)", r"(\1)", line)
    line = re.sub(r"\$ \| ", "", line)
    return [c.strip() for c in line.split("|")]


def row(p, label, anchor=None, after=None, n=None, start=0, minval=None):
    """The first row of a converted HTML filing whose label matches `label` (a regex on the first cell), at or after the first line
    matching `anchor` (and then `after`), whose other cells are numbers (and whose first value is at least `minval`); returns
    (numbers, the row's text, its line index). The row goes to the checklist."""
    lines = text(p)[2]
    i = start
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(lines)) if re.search(a, lines[k]))
    for k in range(i, len(lines)):
        cells = cells_of(lines[k])
        if re.fullmatch(label, cells[0]) and len(cells) > 1 and all(NUMCELL.match(c) for c in cells[1:] if c):
            vals = [num(c.rstrip("*")) for c in cells[1:] if c]
            if (n is None or len(vals) == n) and (minval is None or vals[0] >= minval):
                CHECK.setdefault(p, []).append(lines[k])
                return vals, lines[k], k
    raise AssertionError((os.path.basename(p), label, anchor, after))


def before(p, k, label):
    """The nearest row above line k whose label matches `label`, with numeric cells."""
    lines = text(p)[2]
    for j in range(k - 1, max(0, k - 12), -1):
        cells = cells_of(lines[j])
        if re.fullmatch(label, cells[0]) and len(cells) > 1 and all(NUMCELL.match(c) for c in cells[1:] if c):
            CHECK.setdefault(p, []).append(lines[j])
            return [num(c) for c in cells[1:] if c], lines[j]
    raise AssertionError((os.path.basename(p), label, k))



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
F2000 = src("PC1", "0000929624-01-500037", "PG&E Corporation FY2000 10-K (combined with Pacific Gas and Electric Company; annual report, exhibit 13)",
            "rule T: 1997 against 1996 (Selected Financial Data 1996-2000; the Utility's electric operating statistics 1996-2000)", True)
F2001 = src("PC2", "0000950109-02-001149", "PG&E Corporation FY2001 10-K (combined; annual report, exhibit 13)",
            "rule T: 1998 against 1997 (Selected Financial Data 1997-2001; electric operating statistics 1997-2001)", True)
F2002 = src("PC3", "0001047469-03-007123", "PG&E Corporation FY2002 10-K (combined; annual report, exhibit 13)",
            "rule T: 1999 against 1998 (Selected Financial Data 1998-2002; electric operating statistics 1998-2002)")
F2003 = src("PC4", "0000950149-04-000430", "PG&E Corporation FY2003 10-K (combined; annual report, exhibit 13)",
            "rule T: 2000 against 1999 (Selected Financial Data 1999-2003; electric operating statistics 1999-2003); 2001's diluted share count")
F2004 = src("PC5", "0001047469-05-004204", "PG&E Corporation FY2004 10-K (combined; annual report, exhibit 13)",
            "rule T: 2001 against 2000 (Selected Financial Data 2000-2004; electric operating statistics 2000-2004); the 2000 loss (the latest "
            "filing reporting the year); 2002's diluted share count")
F2005 = src("PC6", "0001004980-06-000066", "PG&E Corporation FY2005 10-K (combined; annual report, exhibit 13)",
            "rule T: 2002 against 2001 (Selected Financial Data 2001-2005; electric operating statistics 2001-2005); 2001's EPS and revenue "
            "(the latest filing reporting them); 2003's diluted share count")
F2006 = src("PC7", "0001004980-07-000057", "PG&E Corporation FY2006 10-K (combined; annual report, exhibit 13)",
            "history vintage FY2006; rule T: 2003-2006 (Selected Financial Data 2002-2006; electric operating statistics 2002-2006); the 'why'")
F2007 = src("PC8", "0001004980-08-000054", "PG&E Corporation FY2007 10-K (combined; annual report, exhibit 13)", "history vintage FY2007; the 'why'")
F2008 = src("PC9", "0001004980-09-000009", "PG&E Corporation FY2008 10-K (combined; annual report, exhibit 13)", "history vintage FY2008; the 'why'")
R2003 = src("PC10", "0001004980-04-000040", "PG&E Corporation 8-K of 2004-02-19: 2003 results (Item 12)",
            "2002 and 2003 earnings from operations excluding headroom (why 2002-2003 stay GAAP)")
R2004 = src("PC11", "0001047469-05-004224", "PG&E Corporation 2004 results (8-K exhibit 99)",
            "2003 earnings from operations, headroom and items impacting comparability (why 2003 stays GAAP)")
R2005 = src("PC12", "0001004980-06-000062", "PG&E Corporation 2005 results (8-K exhibit 99.1)",
            "the company's earnings from operations for 2004 and its items impacting comparability")
R2006 = src("PC13", "0001004980-07-000052", "PG&E Corporation 2006 results (8-K exhibit 99.1)",
            "the company's earnings from operations for 2005 and 2006; the FY2007 EPS guidance")
D = {k: path(a, p) for k, a, p in [
    ("F2000", "0000929624-01-500037", "EX-13__dex13.txt"), ("F2000k", "0000929624-01-500037", "10-K__d10k.txt"),
    ("F2001", "0000950109-02-001149", "EX-13__dex13.rows.txt"), ("F2001k", "0000950109-02-001149", "10-K__d10k.rows.txt"),
    ("F2002", "0001047469-03-007123", "EX-13__a2103978zex-13.rows.txt"), ("F2002k", "0001047469-03-007123", "10-K__a2103978z10-k.rows.txt"),
    ("F2003", "0000950149-04-000430", "EX-13__f95893aexv13.rows.txt"), ("F2003k", "0000950149-04-000430", "10-K__f95893ae10vk.rows.txt"),
    ("F2004", "0001047469-05-004204", "EX-13__a2150586zex-13.rows.txt"), ("F2004k", "0001047469-05-004204", "10-K__a2150586z10-k.rows.txt"),
    ("F2005", "0001004980-06-000066", "EX-13__ex13.rows.txt"), ("F2005k", "0001004980-06-000066", "10-K__form10k.rows.txt"),
    ("F2006", "0001004980-07-000057", "EX-13__ex13.rows.txt"), ("F2006k", "0001004980-07-000057", "10-K__form10k.rows.txt"),
    ("F2007", "0001004980-08-000054", "EX-13__ex13.rows.txt"), ("F2007k", "0001004980-08-000054", "10-K__form10k2007.rows.txt"),
    ("F2008", "0001004980-09-000009", "EX-13__ex13.rows.txt"), ("F2008k", "0001004980-09-000009", "10-K__form10k123108.rows.txt"),
    ("R2003", "0001004980-04-000040", "8-K__final021904_8k.rows.txt"), ("R2004", "0001047469-05-004224", "EX-99__a2152253zex-99.rows.txt"),
    ("R2005", "0001004980-06-000062", "EX-99.1__ex99-01.rows.txt"), ("R2006", "0001004980-07-000052", "EX-99.1__ex9901.rows.txt")]}
SID = {"F2000": F2000, "F2001": F2001, "F2002": F2002, "F2003": F2003, "F2004": F2004, "F2005": F2005, "F2006": F2006}

# ── rule T over 1997-2006 (the decade of the FY2006 10-K, the vintage public on 2008-01-04): each change from the latest 10-K published
# by then whose five-year table tabulates both years, as tabulated (seams in, as published: PG&E National Energy Group in the
# consolidated revenue and operating income until the FY2003 10-K moved it to discontinued operations, and 1996 the Utility alone, the
# predecessor of the holding company formed on 1997-01-01); PG&E Corporation's operating revenues and operating income and the Utility's
# income available for common stock (Selected Financial Data), the Utility's total electric operating revenues (Item 1's electric
# operating statistics; thousands of dollars to the FY2002 10-K, millions after) ──
RT = {"utility": {"unit": 1, "lower_is_better": False, "values": {}, "raw": {}},
      "electric": {"unit": 1, "lower_is_better": False, "values": {}, "raw": {}},
      "revenue": {"unit": 1, "lower_is_better": False, "values": {}, "raw": {}},
      "op_margin": {"unit": 10, "lower_is_better": False, "values": {}, "raw": {}},
      "eps": {"unit": 1, "lower_is_better": False, "values": {}, "raw": {}}}


def rt_year(y, f, rev, oi, util, elec, rows, erow):
    """One year's rule-T values from (prior, current) pairs in millions of dollars (electric in the table's own unit)."""
    RT["revenue"]["raw"][str(y)] = {"source": SID[f], "revenue_m": rev, "rows": rows}
    RT["revenue"]["values"][str(y)] = pct(*rev)
    RT["op_margin"]["raw"][str(y)] = {"source": SID[f], "oi_m": oi, "revenue_m": rev, "rows": rows}
    RT["op_margin"]["values"][str(y)] = bp(oi[0], rev[0], oi[1], rev[1])
    RT["utility"]["raw"][str(y)] = {"source": SID[f], "utility_m": util, "rows": rows}
    RT["utility"]["values"][str(y)] = g2(*util)
    RT["electric"]["raw"][str(y)] = {"source": SID[f], "electric": elec, "rows": [erow]}
    RT["electric"]["values"][str(y)] = pct(*elec)


SEL = r"^SELECTED FINANCIAL DATA"
UTIL = r"Income( \(Loss\))? available for( \(allocated to\)| \(loss allocated to\))? common stock"


def sel5(f):
    """PG&E Corporation's operating revenues and operating income and the Utility's income available for common stock (the first
    such rows after the Selected Financial Data heading; the Utility's own revenue and operating income rows come after PG&E
    Corporation's)."""
    p = D[f]
    r, rr, _ = row(p, "Operating revenues", anchor=SEL)
    o, ro, _ = row(p, r"Operating income( \(loss\))?", anchor=SEL)
    u, ru, _ = row(p, UTIL, anchor=SEL)
    assert len(r) == len(o) == len(u) == 5, f
    return r, o, u, [rr, ro, "Utility: " + ru]


def elec5(f, label=r"Total electricity operating revenues", scale=1.0):
    v, rv, _ = row(D[f + "k"], label, anchor=r"^Revenues \(in (thousands|millions)\)")
    assert len(v) == 5, f
    return [x * scale for x in v], rv


# 1997 (FY2000 10-K, plain text: 2000 1999 1998 1997 1996)
r = S(D["F2000"], "Operating revenues $26,232 $20,820 $19,577 $15,255 $ 9,610", "26,232", "20,820", "19,577", "15,255", "9,610")
o = S(D["F2000"], "Operating income (loss) (4,807) 878 2,098 1,762 1,896", "(4,807)", "878", "2,098", "1,762", "1,896")
u = S(D["F2000"], "Income (Loss) available for common stock (3,508) 763 702 735 722", "(3,508)", "763", "702", "735", "722")
e = S(D["F2000k"], "Operating revenues.... $6,854,292 $7,231,761 $7,190,630 $7,690,628 $7,160,215",
      "6,854,292", "7,231,761", "7,190,630", "7,690,628", "7,160,215")
rt_year(1997, "F2000", [r[4], r[3]], [o[4], o[3]], [u[4], u[3]], [e[4] / 1000, e[3] / 1000],
        ["Operating revenues 26,232 20,820 19,577 15,255 9,610", "Operating income (loss) (4,807) 878 2,098 1,762 1,896",
         "Utility: Income (Loss) available for common stock (3,508) 763 702 735 722"],
        "Electric operating revenues (thousands) 6,854,292 7,231,761 7,190,630 7,690,628 7,160,215")
# 1998 (FY2001 10-K: 2001 2000 1999 1998 1997)
r, o, u, rows = sel5("F2001")
e, er = elec5("F2001", label="Operating revenues", scale=0.001)
rt_year(1998, "F2001", [r[4], r[3]], [o[4], o[3]], [u[4], u[3]], [e[4], e[3]], rows, er)
# 1999 (FY2002 10-K: 2002 2001 2000 1999 1998)
r, o, u, rows = sel5("F2002")
e, er = elec5("F2002", scale=0.001)
rt_year(1999, "F2002", [r[4], r[3]], [o[4], o[3]], [u[4], u[3]], [e[4], e[3]], rows, er)
# 2000 (FY2003 10-K: 2003 2002 2001 2000 1999)
r, o, u, rows = sel5("F2003")
e, er = elec5("F2003")
rt_year(2000, "F2003", [r[4], r[3]], [o[4], o[3]], [u[4], u[3]], [e[4], e[3]], rows, er)
# 2001 (FY2004 10-K: 2004 2003 2002 2001 2000)
r, o, u, rows = sel5("F2004")
e, er = elec5("F2004")
rt_year(2001, "F2004", [r[4], r[3]], [o[4], o[3]], [u[4], u[3]], [e[4], e[3]], rows, er)
L2000 = rows
# 2002 (FY2005 10-K: 2005 2004 2003 2002 2001)
r, o, u, rows = sel5("F2005")
e, er = elec5("F2005")
rt_year(2002, "F2005", [r[4], r[3]], [o[4], o[3]], [u[4], u[3]], [e[4], e[3]], rows, er)
# 2003-2006 (FY2006 10-K: 2006 2005 2004 2003 2002)
r, o, u, rows = sel5("F2006")
e, er = elec5("F2006")
for i, y in enumerate((2006, 2005, 2004, 2003)):
    rt_year(y, "F2006", [r[i + 1], r[i]], [o[i + 1], o[i]], [u[i + 1], u[i]], [e[i + 1], e[i]], rows, er)
for k in ("revenue", "op_margin", "utility", "electric"):
    assert sorted(RT[k]["values"]) == [str(y) for y in range(1997, 2007)], k


def rule_t(rt):
    out = {}
    for k, r_ in rt.items():
        v = sorted(r_["values"].values())
        n = len(v)
        med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        worst, best = v[0], v[-1]
        u_ = r_["unit"]
        rd = lambda x: int(__import__("math").floor(x / u_ + 0.5) * u_)
        r_["thresholds"] = dict(zip(("BEAR", "BASE", "BULL", "XBULL"), (rd(worst + (worst - med)), rd(worst), rd(med), rd(best))))
        out[k] = r_["thresholds"]
    return out


# ── the EPS history: diluted EPS (PG&E Corporation publishes and guides diluted EPS: "All per-share amounts are presented on a diluted
# basis"), at the company's earnings from operations per share where every item impacting comparability of the year is a one-off (the
# ACN rule), each year from the latest filing that prints it; GAAP diluted EPS from continuing operations otherwise: 2001-2003, whose
# earnings from operations (as the latest releases printing them define them) also leave out headroom, the Utility's generation-related
# revenues over its generation-related costs under the frozen rates, a result of the business in each of those years (the ETR 2004 and
# 2006 and the NEE and PEP 2008 core rule) ──
H = {}       # year -> (EPS, source id, the row or sentence that prints it, basis)
_c5 = row(D["F2005"], r"Earnings per common share from continuing operations, diluted", anchor=SEL)
assert len(_c5[0]) == 5
H[2001] = (_c5[0][4], F2005, _c5[1], "GAAP")
_c6 = row(D["F2006"], r"Earnings per common share from continuing operations, diluted", anchor=SEL)
assert len(_c6[0]) == 5
H[2002] = (_c6[0][4], F2006, _c6[1], "GAAP")
H[2003] = (_c6[0][3], F2006, _c6[1], "GAAP")
_e12 = row(D["R2005"], r"PG&E Corporation Earnings from Operations 1", anchor=r"^Reconciliation of PG&E Corporation")
assert _e12[0] == [179, 186, 0.49, 0.44, 906, 901, 2.34, 2.12], _e12
H[2004] = (_e12[0][7], R2005, _e12[1], "EFO")
_e13 = row(D["R2006"], r"PG&E Corporation Earnings from Operations \(1\)", anchor=r"^Reconciliation of PG&E Corporation")
assert _e13[0] == [170, 179, 0.48, 0.49, 922, 906, 2.57, 2.34], _e13
H[2005] = (_e13[0][7], R2006, _e13[1], "EFO")
H[2006] = (_e13[0][6], R2006, _e13[1], "EFO")
GAAP_NOTE = {}
_g4 = row(D["F2004"], r"Earnings \(loss\) per common share from continuing operations, diluted", anchor=SEL)
assert _g4[0][4] < 0
L2000_EPS = _g4[0][4]
# why 2002 and 2003 stay GAAP: the company's own figures leave out headroom
Q_HEAD = quote(D["R2003"], "Also excluded from earnings from operations are headroom at Pacific Gas and Electric Company, as well as certain "
               "non-operating income and expenses that are listed as \"Items Impacting Comparability\" on the attached supplemental financial "
               "table, which reconciles earnings from operations with consolidated net income in accordance with generally accepted "
               "accounting principles (GAAP).")
Q_HEAD2 = quote(D["R2003"], "Total headroom in 2003 was $677 million, or $1.64 per share, compared with $1,051 million, or $2.74 per share, "
                "in 2002.")
Q_HEAD3 = quote(D["R2003"], "Income from headroom (the difference between Pacific Gas and Electric Company's generation-related costs and "
                "generation-related revenues)")
_h4 = row(D["R2004"], r"Headroom\(c\)", anchor=r"^Earnings \(Loss\) Twelve months ended December 31")
assert _h4[0] == [0, 677, 0, 1.64], _h4
_i4 = row(D["R2004"], r"Earnings from Operations", anchor=r"^Earnings \(Loss\) Twelve months ended December 31")
assert _i4[0] == [901, 611, 2.12, 1.48], _i4
# 2004: every item impacting comparability is a one-off (the settlement regulatory asset gain above all)
Q_2004 = quote(D["R2005"], "A gain of approximately $2,950 million ($6.92 per share) related to the establishment of regulatory assets "
               "contemplated in the December 19, 2003 settlement agreement")
Q_2004b = quote(D["R2005"], "On a non-GAAP basis, PG&E Corporation’s earnings from operations were $906 million or $2.34 per share in 2005, "
                "compared with $901 million, or $2.12 per share in 2004.")
Q_EFO = quote(D["R2006"], "PG&E Corporation bases guidance on “earnings from operations” in order to provide a measure that allows investors "
              "to compare the underlying financial performance of the business from one period to another, exclusive of items that "
              "management believes do not reflect the normal course of operations.")
FIRST_EXCLUDED = {"2000": (f"a loss: $({-L2000_EPS:.2f}) a diluted share from continuing operations (the FY2004 10-K, the latest filing that "
                           "reports the year: the energy crisis write-off of the Utility's generation-related regulatory assets and "
                           "under-collected electricity purchase costs), so it takes the years before it and the history and the P/E window "
                           "start with FY2001 (the MU, NEM and EIX rule)")}
EPS_NOTE_2001_03 = (f"2001-2003 GAAP from continuing operations: the latest filings' earnings from operations for 2002 and 2003 "
                    f"($2.22 and $1.48) leave out headroom ('{Q_HEAD3}', $2.74 and $1.64 a share), a recurring result of the frozen-rate "
                    "years, so they remove more than one-offs")

# ── the history vintages ───────────────────────────────────────────────────────────────────────────────────────────────────────
WHY_HOLD = "PG&E Corporation, incorporated in California in 1995, is a holding company whose primary purpose is to hold interests in energy-based businesses."
WHY_COST = {2006: "PG&E Corporation's and the Utility's financial condition depends upon the Utility's ability to recover its costs in a timely manner from the Utility's customers through regulated rates and otherwise execute its business strategy.",
            2007: "PG&E Corporation's and the Utility's financial condition depends upon the Utility's ability to recover its costs in a timely manner from the Utility's customers through regulated rates and otherwise execute its business strategy.",
            2008: "PG&E Corporation’s and the Utility’s financial condition depends upon the Utility's ability to recover its costs in a timely manner from the Utility's customers through regulated rates and otherwise execute its business strategy."}
LISTING = "PG&E Corporation common stock is listed on the New York Stock Exchange and the Swiss stock exchanges."
STMT = r"^CONSOLIDATED STATEMENTS OF INCOME"
CFS = r"^CONSOLIDATED STATEMENTS OF CASH FLOWS"
DIL = r"Weighted [Aa]verage [Cc]ommon [Ss]hares [Oo]utstanding, [Dd]iluted"


def shares_of(f, anchor=STMT):
    v, rv, _ = row(D[f], DIL, anchor=anchor)
    return v, rv


# the diluted share counts the history needs before each vintage's own statements: 2001 (the FY2003 10-K's EPS note, 'Shares outstanding
# for diluted calculations': no convertible notes were outstanding in 2001), 2002 (the FY2004 10-K's EPS note), 2003 (the FY2005 10-K)
_s01, _rs01, _ = row(D["F2003"], r"Shares outstanding for diluted calculations")
assert _s01 == [413, 384, 364], _s01
_s02, _rs02, _ = row(D["F2004"], r"Weighted average common shares outstanding, diluted")
assert _s02 == [407, 394, 375], _s02
_s03, _rs03 = shares_of("F2005")
assert _s03 == [378, 407, 394], _s03
_r01 = row(D["F2005"], "Operating revenues", anchor=SEL)
CARRY = {"eps_gaap": {"2001": H[2001][0]}, "revenue": {"2001": round(_r01[0][4] / 1000, 4)}, "shares": {"2001": _s01[2], "2002": _s02[2],
         "2003": _s03[2]}, "revenue_sources": {"2001": F2005}, "shares_sources": {"2001": F2003, "2002": F2004, "2003": F2005}}


def vintage(fy, sid, hist, carried):
    """One 10-K vintage: its five-year selected data, statement of income, statement of cash flows, Items 1 and 1A."""
    f = f"F{fy}"
    p, k = D[f], D[f + "k"]
    rev, rrev, _ = row(p, "Operating revenues", anchor=SEL)
    cont, rcont, _ = row(p, r"Earnings per common share from continuing operations, diluted`?", anchor=SEL)
    assert len(rev) == len(cont) == 5
    yrs = list(range(fy, fy - 5, -1))
    el, rel, _ = row(p, "Electric", anchor=STMT)
    ga, rga, _ = row(p, "Natural gas", anchor=STMT)
    trev, rtrev, _ = row(p, "Total operating revenues", anchor=STMT)
    oi, roi, _ = row(p, "Operating Income", anchor=STMT)
    pti, rpti, _ = row(p, "Income Before Income Taxes", anchor=STMT)
    tax, rtax, _ = row(p, "Income tax provision", anchor=STMT)
    sh, rsh = shares_of(f)
    ocf, rocf, _ = row(p, "Net cash provided by operating activities", anchor=CFS)
    capex, rcapex, _ = row(p, "Capital expenditures", anchor=CFS)
    divp, rdivp, _ = row(p, "Common stock dividends paid", anchor=CFS)
    rep, rrep, _ = row(p, "Common stock repurchased", anchor=CFS)
    assert trev[0] == rev[0], (fy, "the statement's revenue equals the selected data's")
    hold = quote(k if fy == 2006 else p, WHY_HOLD)
    cost = quote(p, WHY_COST[fy])
    quote(k, LISTING)
    for d_ in (p, k):
        assert "cyclical" not in text(d_)[0].lower(), (fy, "a 10-K that says cyclical")
    gaap = dict(carried["eps_gaap"])
    revs = dict(carried["revenue"])
    shs = dict(carried["shares"])
    rev_s = dict(carried["revenue_sources"])
    sh_s = dict(carried["shares_sources"])
    for i, y in enumerate(yrs):
        gaap[str(y)] = cont[i]
        revs[str(y)] = round(rev[i] / 1000, 4)
        rev_s[str(y)] = sid
    for i, y in enumerate(yrs[:3]):
        shs[str(y)] = sh[i]
        sh_s[str(y)] = sid
    keep = [str(y) for y in sorted(hist)]
    eps_n = {y: hist[int(y)][0] for y in keep}
    eps_s = {y: hist[int(y)][1] for y in keep}
    basis = {y: hist[int(y)][3] for y in keep}
    v = {"published": SOURCES[sid]["published"],
         "sources": sorted({sid} | set(eps_s.values()) | {rev_s[y] for y in keep} | {sh_s[y] for y in keep}, key=lambda x: int(x[2:])),
         "company": "PG&E Corporation", "exchange": "NYSE", "symbol": "PCG",
         "business_line": ("the holding company of Pacific Gas and Electric Company (a regulated electric and natural gas utility in northern "
                           "and central California)"),
         "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {y: f"{y}-12-31" for y in keep},
         "eps_normalized": eps_n, "eps_gaap": {y: gaap[y] for y in keep}, "eps_sources": eps_s, "eps_basis": basis,
         "eps_rows": {y: hist[int(y)][2] for y in keep},
         "eps_first_excluded": FIRST_EXCLUDED,
         "revenue_usd_b": {y: revs[y] for y in keep}, "revenue_sources": {y: rev_s[y] for y in keep},
         "diluted_shares_m": {y: shs[y] for y in keep}, "shares_sources": {y: sh_s[y] for y in keep},
         "shares_note": ("weighted average common shares outstanding, diluted, millions (each year from the latest statement of income or "
                         "EPS note that reports it; the 9.50% convertible notes' shares left out, as the 'diluted' rows print them)"),
         "normalization": ("diluted EPS (PG&E Corporation's measure), at the company's earnings from operations per share where every item "
                           "impacting comparability of the year is a one-off (2004 on), each year from the latest filing that prints it (the "
                           f"ACN rule); {EPS_NOTE_2001_03}"),
         "pe_window_start": "2001-01-01",
         "prev_fy_op_margin": mg(oi[0], trev[0]),
         "prev_fy_op_margin_note": f"FY{fy % 100:02d} operating income ${oi[0]:,.0f}M / total operating revenues ${trev[0]:,.0f}M (the statement of income)",
         "check_pretax_margin": mg(pti[0], trev[0]),
         "check_pretax_note": f"FY{fy % 100:02d} income before income taxes ${pti[0]:,.0f}M / revenues ${trev[0]:,.0f}M",
         "tax_rate": round(tax[0] / pti[0], 4),
         "tax_note": f"FY{fy % 100:02d} income tax provision ${tax[0]:,.0f}M / pre-tax income ${pti[0]:,.0f}M",
         "prev_fy_sales_growth": round((trev[0] / trev[1] - 1) * 100, 1),
         "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((ocf[0] + capex[0]) / 1000, 2),
         "fcf_note": (f"net cash provided by operating activities ${ocf[0]:,.0f}M less capital expenditures ${-capex[0]:,.0f}M "
                      "(consolidated: the Utility's investment in its rate base above all)"),
         "cash_return_text": (f"common stock dividends paid ${-divp[0]:,.0f}M in {fy}; common stock repurchased "
                              + (f"${-rep[0]:,.0f}M" if rep[0] else "none") + " (the statement of cash flows)"),
         "groups": [["Electric", round(el[0] / 1000, 3), round((el[0] / el[1] - 1) * 100, 1)],
                    ["Natural gas", round(ga[0] / 1000, 3), round((ga[0] / ga[1] - 1) * 100, 1)]],
         "groups_basis": f"FY{fy % 100:02d} operating revenues by line (the statement of income)",
         "margin_signal_name": "EPS growth (from operations)",
         "kind": "DURABLE",
         "kind_text": "A regulated electric and natural gas utility holding company",
         "why": (f"'{hold}' '{cost}' (the FY{fy} 10-K's own words; no PG&E Corporation 10-K of FY2006{'' if fy == 2006 else f'-FY{fy}'} uses the word cyclical, so "
                 "DURABLE, the MU, SO, NEE and EIX rule)"),
         "rows": [rrev, rcont, rel, rga, rtrev, roi, rpti, rtax, rsh, rocf, rcapex, rdivp, rrep]}
    return v, {"eps_gaap": gaap, "revenue": revs, "shares": shs, "revenue_sources": rev_s, "shares_sources": sh_s}


V = []
v06, carry = vintage(2006, F2006, {y: H[y] for y in range(2001, 2007)}, CARRY)
V.append(v06)

# ── the earnings releases (the prints): each 8-K exhibit 99.1's condensed consolidated statement of income and its reconciliations of
# PG&E Corporation's and Pacific Gas and Electric Company's earnings from operations to GAAP. The Q4 releases print the year only, so the
# fourth quarter is the year less the Q3 release's nine months (the EIX 2022 'figures_source' encoding), its diluted share count the
# year's; the Q2 and Q3 2007 releases print no diluted share count, so theirs is the basic count (display: the EPS check) ──
PRINTS = []
REL = [("PC14", "0001004980-07-000170", "Q2 2007", 2007, 2, "Aug 7", "Q3 print (early November)"),
       ("PC15", "0001004980-07-000220", "Q3 2007", 2007, 3, "Nov 1", "Q4 print (late February)"),
       ("PC16", "0001004980-08-000052", "Q4 2007", 2007, 4, "Feb 22", "Q1 print (early May)"),
       ("PC17", "0001004980-08-000120", "Q1 2008", 2008, 1, "May 6", "Q2 print (early August)"),
       ("PC18", "0001004980-08-000183", "Q2 2008", 2008, 2, "Aug 6", "Q3 print (early November)"),
       ("PC19", "0001004980-08-000213", "Q3 2008", 2008, 3, "Nov 6", "Q4 print (late February)"),
       ("PC20", "0001004980-09-000005", "Q4 2008", 2008, 4, "Feb 24", "Q1 print (early May)"),
       ("PC21", "0001004980-09-000022", "Q1 2009", 2009, 1, "May 6", "Q2 print (early August)"),
       ("PC22", "0001004980-09-000050", "Q2 2009", 2009, 2, "Aug 5", "Q3 print (late October or early November)"),
       ("PC23", "0001004980-09-000097", "Q3 2009", 2009, 3, "Oct 29", "Q4 print (late February)")]
TITLE = {2: "second quarter", 3: "third quarter", 1: "first quarter", 4: "year"}


def rel_path(acc):
    return path(acc, "EX-99.1__*.rows.txt")


ST = r"^(Condensed )?Consolidated Statements of Income"
NINE = {}
for sid, acc, qtr, fy, qn, rel, nxt in REL:
    src(sid, acc, f"PG&E Corporation {qtr} results (8-K exhibit 99.1)", f"the {qtr} print and its EPS guidance")
    p = rel_path(acc)
    el, rel_, _ = row(p, "Electric", anchor=ST)
    rev, rrev, _ = row(p, "Total operating revenues", anchor=ST)
    oi, roi, _ = row(p, "Operating Income", anchor=ST)
    pti, rpti, _ = row(p, "Income Before Income Taxes", anchor=ST)
    dv, rdv, _ = row(p, "Dividends Declared Per Common Share", anchor=ST)
    eg, reg, _ = row(p, "Net Earnings Per Common Share, Diluted", anchor=ST)
    try:
        sh, rsh, _ = row(p, "Weighted Average Common Shares Outstanding, Diluted", anchor=ST)
        sh_basis = "diluted"
    except (AssertionError, StopIteration):
        sh, rsh, _ = row(p, "Weighted Average Common Shares Outstanding, Basic", anchor=ST)
        sh_basis = "basic (the release prints no diluted count)"
    ce, rce, _ = row(p, r"PG&E Corporation Earnings from Operations (\(1\)|1)", anchor=r"^Reconciliation of PG&E Corporation")
    ue, rue, _ = row(p, r"Pacific Gas and Electric Company Earnings from Operations (\(1\)|1)",
                     anchor=r"^Reconciliation of Pacific Gas and Electric Company")
    pub_day, when = SOURCES[sid]["published"], SOURCES[sid]["filed"]
    fig = None
    if qn == 3:      # the nine months, for the next Q4
        NINE[fy] = {"el": el[2:4], "rev": rev[2:4], "oi": oi[2:4], "pti": pti[2:4], "dv": dv[2:4], "sid": sid,
                    "rows": [rel_, rrev, roi, rpti, rdv]}
    if qn == 4:
        n9 = NINE[fy]
        q = lambda yv, nv: [yv[0] - nv[0], yv[1] - nv[1]]
        el, rev, oi, pti, dv = q(el, n9["el"]), q(rev, n9["rev"]), q(oi, n9["oi"]), q(pti, n9["pti"]), q(dv, n9["dv"])
        e_q, e_q0, u_q, u_q0 = ce[2], ce[3], ue[0], ue[1]
        fig = f"the fourth quarter is the year less the {n9['sid'] and next(r_[2] for r_ in REL if r_[0] == n9['sid'])} release's nine months"
        sh_basis = "diluted, the year's (the release prints no fourth-quarter count)"
    else:
        e_q, e_q0, u_q, u_q0 = ce[2], ce[3], ue[0], ue[1]
    raw = {"rev_m": rev[0], "rev_prior_m": rev[1], "elec_m": el[0], "elec_prior_m": el[1], "oi_m": oi[0], "oi_prior_m": oi[1],
           "pti_m": pti[0], "pti_prior_m": pti[1], "util_m": u_q, "util_prior_m": u_q0, "eps_q": e_q, "eps_q_prior": e_q0,
           "eps_gaap_q": None if qn == 4 else eg[0], "eps_gaap_q_prior": None if qn == 4 else eg[1], "dil_sh_m": sh[0],
           "dividend_q": round(dv[0], 3)}
    opm, opm0 = mg(oi[0], rev[0]), mg(oi[1], rev[1])
    ptm, ptm0 = mg(pti[0], rev[0]), mg(pti[1], rev[1])
    usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
    m = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"
    pr = {
        "quarter": qtr, "fy": fy, "q": qn, "published": pub_day, "source": sid, "release": rel, "release_time": when,
        "raw": raw, "rows": {"electric": rel_, "revenues": rrev, "operating_income": roi, "pretax": rpti, "shares": rsh, "dividend": rdv,
                             "eps_gaap": reg, "eps_from_operations": rce, "utility_from_operations": rue},
        "sales_b": round(rev[0] / 1000, 3), "sales_pct": g1(rev[1], rev[0]),
        "util_pct": g1(u_q0, u_q), "elec_pct": g1(el[1], el[0]),
        "opm": opm, "opm_bp": round((opm - opm0) * 100, 1), "ptm": ptm, "ptm_bp": round((ptm - ptm0) * 100, 1),
        "eps_q": e_q, "eps_q_prior": e_q0, "eps_pct": g1(e_q0, e_q), "diluted_shares_m": sh[0], "shares_note": sh_basis,
        "sales_note": f"total operating revenues {m(rev[0])} vs {m(rev[1])} a year earlier",
        "util_note": f"Pacific Gas and Electric Company earnings from operations {m(u_q)} vs {m(u_q0)}",
        "elec_note": f"electric operating revenues {m(el[0])} vs {m(el[1])}",
        "margin_note": f"operating income {m(oi[0])}, income before income taxes {m(pti[0])}",
        "eps_note": (f"from operations {usd(e_q)} vs {usd(e_q0)}"
                     + (f" (GAAP net {usd(eg[0])} vs {usd(eg[1])})" if qn != 4 else
                        f" (the year's GAAP net {usd(eg[0])} vs {usd(eg[1])})")),
        "div_note": f"dividends declared {usd(raw['dividend_q'])} a share in the quarter",
        "next_print": nxt, "source_title": f"PG&E Corporation {qtr} results (8-K exhibit 99.1)"}
    if fig:
        pr["figures_source"] = fig
        pr["figures_sources"] = [NINE[fy]["sid"]]
    PRINTS.append(pr)

# the FY2007 and FY2008 vintages: 2006 and 2007 at the earnings from operations of the release that last printed them
_e16 = row(rel_path("0001004980-08-000052"), r"PG&E Corporation Earnings from Operations \(1\)", anchor=r"^Reconciliation of PG&E Corporation")
assert _e16[0] == [203, 170, 0.56, 0.48, 1006, 922, 2.78, 2.57], _e16
H07 = {y: H[y] for y in range(2001, 2006)}
H07[2006] = (_e16[0][7], "PC16", _e16[1], "EFO")
H07[2007] = (_e16[0][6], "PC16", _e16[1], "EFO")
_c7 = row(D["F2007"], r"Earnings per common share from continuing operations, diluted", anchor=SEL)
H07[2003] = (_c7[0][4], F2007, _c7[1], "GAAP")
v07, carry = vintage(2007, F2007, H07, carry)
V.append(v07)
_e20 = row(rel_path("0001004980-09-000005"), r"PG&E Corporation Earnings from Operations \(1\)", anchor=r"^Reconciliation of PG&E Corporation")
assert _e20[0] == [260, 203, 0.70, 0.56, 1081, 1006, 2.95, 2.78], _e20
H08 = dict(H07)
H08[2007] = (_e20[0][7], "PC20", _e20[1], "EFO")
H08[2008] = (_e20[0][6], "PC20", _e20[1], "EFO")
Q_2008 = quote(rel_path("0001004980-09-000005"), "On a non-GAAP earnings from operations basis, which excludes the benefits of the tax settlement, "
               "PG&E Corporation’s results in 2008 were $2.95 per share, compared with $2.78 per share in 2007.")
v08, carry = vintage(2008, F2008, H08, carry)
V.append(v08)

# EPS rule T on the FY2006 history (the vintage public on 2008-01-04): the changes between its consecutive years
for y in range(2002, 2007):
    a, b = v06["eps_normalized"][str(y - 1)], v06["eps_normalized"][str(y)]
    RT["eps"]["raw"][str(y)] = {"source": v06["eps_sources"][str(y)], "eps": [a, b], "rows": [H[y - 1][2], H[y][2]]}
    RT["eps"]["values"][str(y)] = g2(a, b)

# ── EPS guides: the earnings from operations ranges (the history's measure); the GAAP ranges, with the items impacting comparability the
# company estimates, are shown only ──
G, DG = [], []


def guide(fy, sid, doc, rng, q_, gaap=None, gq=None, gnote=None):
    G.append({"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "eps_guide": rng, "quote": q_})
    if gaap:
        DG.append({"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "eps_guide": gaap, "quote": gq,
                   "basis_note": gnote})


def rp(sid):
    return rel_path(next(a for s_, a, *_ in REL if s_ == sid))


def grow(sid, fy, label):
    """The release's EPS guidance table row for the year (Low, High)."""
    v, rv, _ = row(rp(sid) if sid != "PC13" else D["R2006"], label, anchor=r"^PG&E Corporation (EPS|Earnings per Common Share( \(EPS\))?) Guidance",
                   after=rf"^{fy} EPS Guidance")
    assert len(v) == 2, (sid, fy, v)
    return v, rv


EFO_ROW = r"EPS Guidance on an Earnings from Operations Basis"
GAAP_ROW = r"(Estimated EPS|EPS Guidance) on a GAAP Basis"
v_, r_ = grow("PC13", 2007, EFO_ROW)
guide(2007, "PC13", "Q4 2006 release", v_, quote(D["R2006"], "The company is increasing guidance for 2007 earnings from operations by $0.05 "
      "per share to a range of $2.70-$2.80 per share."))
v_, r_ = grow("PC14", 2007, EFO_ROW)
guide(2007, "PC14", "Q2 2007 release", v_, quote(rp("PC14"), "Guidance for 2007 earnings from operations is reaffirmed in the $2.70-$2.80 per "
      "share range."))
v_, r_ = grow("PC15", 2007, EFO_ROW)
guide(2007, "PC15", "Q3 2007 release", v_, quote(rp("PC15"), "Guidance for 2007 earnings from operations is now specified as the upper half of "
      "the $2.70-$2.80 per share range."))
for sid, doc, q_ in [("PC14", "Q2 2007 release", "Guidance for 2008 earnings from operations is reaffirmed at $2.90-$3.00 per share."),
                     ("PC15", "Q3 2007 release", "Guidance for 2008 earnings from operations is reaffirmed at $2.90-$3.00 per share."),
                     ("PC16", "Q4 2007 release", "Guidance for 2008 earnings from operations is reaffirmed at $2.90 to $3.00 per share."),
                     ("PC17", "Q1 2008 release", "Guidance for 2008 earnings from operations is reaffirmed in the $2.90-$3.00 per share range"),
                     ("PC18", "Q2 2008 release", "Guidance for 2008 earnings from operations is reaffirmed in the $2.90-$3.00 per share range"),
                     ("PC19", "Q3 2008 release", "PG&E Corporation’s previous guidance for 2008 earnings from operations is unchanged at "
                                                 "$2.90-$3.00 per share.")]:
    v_, r_ = grow(sid, 2008, EFO_ROW)
    gv = gq = None
    if sid == "PC19":
        gv, gq = grow(sid, 2008, GAAP_ROW)
    guide(2008, sid, doc, v_, quote(rp(sid), q_), gv, gq, "GAAP diluted EPS, with the 2001-2004 tax settlement the company estimates")
for sid, doc, q_ in [("PC16", "Q4 2007 release", "Guidance for 2009 earnings from operations is reaffirmed at $3.15 to $3.25 per share."),
                     ("PC17", "Q1 2008 release", "guidance for 2009 earnings from operations is reaffirmed at $3.15-$3.25 per share."),
                     ("PC18", "Q2 2008 release", "guidance for 2009 earnings from operations is reaffirmed at $3.15-$3.25 per share."),
                     ("PC19", "Q3 2008 release", "PG&E Corporation is reaffirming its guidance for 2009 earnings from operations in the range "
                                                 "of $3.15-$3.25 per share."),
                     ("PC20", "Q4 2008 release", "Guidance for 2009 earnings from operations is reaffirmed at $3.15 to $3.25 per share."),
                     ("PC21", "Q1 2009 release", "PG&E Corporation reaffirms its previous guidance for earnings from operations in the range of "
                                                 "$3.15-$3.25 per share for 2009"),
                     ("PC22", "Q2 2009 release", "PG&E Corporation reaffirms its previous guidance for earnings from operations in the range of "
                                                 "$3.15-$3.25 per share for 2009"),
                     ("PC23", "Q3 2009 release", "PG&E Corporation reaffirms its previous guidance for earnings from operations in the range of "
                                                 "$3.15-$3.25 per share for 2009")]:
    v_, r_ = grow(sid, 2009, EFO_ROW)
    gv = gq = None
    if sid in ("PC20", "PC21", "PC22", "PC23"):
        gv, gq = grow(sid, 2009, GAAP_ROW)
    guide(2009, sid, doc, v_, quote(rp(sid), q_), gv, gq,
          "GAAP diluted EPS, with the items impacting comparability the company estimates (tax refunds, the recovery of hydro divestiture "
          "costs, accelerated work on the gas system" + (", severance costs)" if sid == "PC23" else ")"))
assert all(g_["eps_guide"] == {2007: [2.70, 2.80], 2008: [2.90, 3.00], 2009: [3.15, 3.25]}[g_["fy"]] for g_ in G)

# ── dividends: each print's 'Dividends Declared Per Common Share' for the quarter (the fourth quarter the year less the nine months), but
# for the Q4 2007 release, which declares the raised rate itself ──
Q_DIV07 = quote(rp("PC16"), "PG&E Corporation is raising its quarterly common stock dividend to $0.39 per share from $0.36 per share, beginning "
                "with the first quarter 2008 dividend. The dividend is payable on April 15, 2008, to shareholders of record on March 31, 2008.")
DIV = []
for p_ in PRINTS:
    q_ = 0.39 if p_["source"] == "PC16" else p_["raw"]["dividend_q"]
    note = (f"${q_:.2f} a quarter, ${q_ * 4:.2f} a year: " +
            (f"the Q4 2007 release: '{Q_DIV07}'" if p_["source"] == "PC16" else
             f"the {p_['quarter']} release's 'Dividends Declared Per Common Share' for the "
             + ("fourth quarter (the year less the nine months)" if p_["q"] == 4 else "quarter")))
    DIV.append({"published": p_["published"], "quarterly": q_, "source": p_["source"], "note": note})

facts = {
    "_doc": ("Point-in-time fact sheet for PCG retrospectives (retro/build_pcg.py): PG&E Corporation (NYSE: PCG), the holding company of "
             "Pacific Gas and Electric Company. Generated by retro/generators/pcg/gen_pcg.py (2008-2009) from the company's filings; do not "
             "edit by hand. Every value carries its source and the source's publication date (EDGAR's acceptance time, ET)."),
    "ticker": "PCG",
    "sources": SOURCES,
    "history_vintages": V,
    "prints": PRINTS,
    "guides": [],
    "eps_guides": G,
    "display_guides": DG,
    "dividends": DIV,
    "events": [],
    "company_names": [],
    "listings": [{"symbol": "PCG", "exchange": "NYSE", "published": SOURCES[F2006]["published"], "effective": SOURCES[F2006]["published"],
                  "source": F2006, "note": LISTING + " (the FY2006 10-K; the releases say 'NYSE:PCG')"}],
    "rule_t": {},
    "price_basis": "Yahoo PCG, which records no split or distribution factor: the close is the price as traded",
    "distributions": [],
    "eps_notes": {"2004": Q_2004, "2004_efo": Q_2004b, "efo_definition": Q_EFO, "headroom": Q_HEAD, "headroom_2002_2003": Q_HEAD2,
                  "2008": Q_2008},
}
th = rule_t(RT)
facts["rule_t"] = RT
for k, t in th.items():
    print(k, t, RT[k]["values"])
out = A.out or os.path.join(REPO, "retro", "facts", "PCG.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_pcg.json")
with open(ck, "w", encoding="utf-8") as fh:
    ckl = {}
    for p, ss in CHECK.items():
        q_ = p[:-4] + ".rows.txt" if p.endswith(".htm") and os.path.exists(p[:-4] + ".rows.txt") else p
        ckl.setdefault(q_, []).extend(ss)
    json.dump(ckl, fh, ensure_ascii=False, indent=1)
print(f"wrote {out}: {len(SOURCES)} sources, {len(V)} vintages, {len(PRINTS)} prints, {len(G)} guides, {len(DG)} display guides; "
      f"checklist {ck} ({sum(len(s) for s in CHECK.values())} strings)")
