#!/usr/bin/env python3
"""Generate retro/facts/AEP.json (2008-2009) from American Electric Power's own filings (edgar.py's converted documents).

American Electric Power Company, Inc. (NYSE: AEP, CIK 4904) files a combined 10-K and 10-Q with its subsidiary registrants; only the
parent's consolidated figures and per-share data are read (each table is asserted to sit under the "AMERICAN ELECTRIC POWER COMPANY,
INC. AND SUBSIDIARY COMPANIES" heading, before any subsidiary's). Every raw figure is read from its own filing: in the HTML filings
from its labelled row (the row text is kept in the fact and written to the verbatim checklist); in the plain-text filings (the
FY2000-FY2003 10-Ks' exhibits 13 and the Q4 2003 release) it is typed once with the snippet of the filing that holds it, and the script
asserts the snippet is there (whitespace, table rules, '|', '$' and dot leaders flattened on both sides) and that the typed figures are
consecutive numbers in it. Every rate, margin, change and rule-T value is computed, never typed; every quoted sentence is asserted
present in its own filing word for word and written to the verbatim checklist (retro/tools/verbatim.py). Only filings accepted on or
before 2009-12-31 are read. The downloads (keep them outside the repo, e.g. in the session scratchpad):

    python3 retro/tools/edgar.py index 4904 <dir>
    python3 retro/tools/edgar.py fetch 4904 <dir> --from 1998-01-01 --to 2006-10-01 --forms 10-K 10-K405 10-K/A
    python3 retro/tools/edgar.py fetch 4904 <dir> --from 2006-10-01 --to 2010-03-15 --forms 8-K 8-K/A 10-K
    python3 retro/tools/edgar.py fetch 4904 <dir> --from 2007-07-01 --to 2009-12-31 --forms 10-Q
    python3 retro/tools/edgar.py fetch 4904 <dir> --acc 0000891092-04-000464 0001275287-05-000270 0001275287-06-000537

    python3 -I retro/generators/aep/gen_aep.py --filings <dir> [--out retro/facts/AEP.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_aep.json

Later ranges append to the sheet: keep every source id and fact of this script as it is and add new ones after them (the WMB, OKE,
EIX and ETR pattern), so that each earlier model rebuilds byte for byte.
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
CIK = 4904
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("AEP")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK = {}
AEPHEAD = "AMERICAN ELECTRIC POWER COMPANY, INC. AND SUBSIDIARY COMPANIES"


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


TEXT = {}


def flat(s):
    s = s.replace("|", " ").replace("$", " ")
    s = re.sub(r"\.{3,}", " ", s)
    return " ".join(t for t in s.split() if not re.fullmatch(r"[-=_]{3,}", t))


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
    t = t.replace(",", "").replace("$", "").replace(" ", "").replace("%", "").strip()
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


NUMCELL = re.compile(r"^\(?-?\$?\s*(\d[\d,]*(\.\d+)?|\.\d+)\)?%?$|^[—–-]$")
NOTE = re.compile(r"^(\([a-z]\))+$")


def cells_of(line):
    line = re.sub(r"\(\$ \| ([\d.,]+)\)", r"(\1)", line)
    line = re.sub(r"\$ \| ", "", line)
    return [c.strip() for c in line.split("|")]


def row(p, label, anchor=None, after=None, n=None, start=0):
    """The first row of a converted HTML filing whose label matches `label` (a regex on the first cell), at or after the first line
    matching `anchor` (and then `after`), whose other cells are numbers (footnote markers like '(a)(b)' dropped); returns
    (numbers, the row's text, its line index). The row goes to the checklist."""
    lines = text(p)[2]
    i = start
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(lines)) if re.search(a, lines[k]))
    for k in range(i, len(lines)):
        cells = cells_of(lines[k])
        rest = [c for c in cells[1:] if c and not NOTE.match(c)]
        if re.fullmatch(label, cells[0]) and rest and all(NUMCELL.match(c) for c in rest):
            vals = [num(c) for c in rest]
            if n is None or len(vals) == n:
                CHECK.setdefault(p, []).append(lines[k])
                return vals, lines[k], k
    raise AssertionError((os.path.basename(p), label, anchor, after))


def aep_anchor(p, heading):
    """The line index of the first `heading` directly under the parent's own heading (the combined filing's AEP section)."""
    lines = text(p)[2]
    for k in range(1, len(lines)):
        if re.search(heading, lines[k]) and lines[k - 1].strip() == AEPHEAD:
            return k
    raise AssertionError((os.path.basename(p), heading))


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day;
    a time of exactly 00:00 ET (EDGAR gives the date only) counts as before the open."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
    if (t.hour, t.minute) == (0, 0) or t.hour < 1 and r[1].endswith("T05:00:00.000Z"):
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
bp = lambda x0, r0, x1, r1: round((x1 / r1 - x0 / r0) * 10000 + 0.0, 1)
mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)

# ── sources: the 10-Ks ────────────────────────────────────────────────────────────────────────────────────────────────────────────
F2000 = src("AE1", "0000004904-01-000036", "American Electric Power FY2000 10-K (annual report, exhibit 13)",
            "rule T: 1997 against 1996 (Selected Consolidated Financial Data: 1996-2000); 2000's listed one-off charges (the 2000 exclusion)",
            True)
F2001 = src("AE2", "0000004904-02-000106", "American Electric Power FY2001 10-K (annual report, exhibit 13)",
            "rule T: 1998 against 1997 (Selected Consolidated Financial Data: 1997-2001)", True)
F2002 = src("AE3", "0000004904-03-000086", "American Electric Power FY2002 10-K (annual report, exhibit 13)",
            "rule T: 1999 against 1998 (Selected Consolidated Financial Data: 1998-2002)")
F2003 = src("AE4", "0000004904-04-000055", "American Electric Power FY2003 10-K (annual report, exhibit 13)",
            "rule T: 2000 against 1999 (Selected Consolidated Financial Data: 1999-2003) and 2002's retail KWH (Utility Operations: 2001-2003)")
F2004 = src("AE5", "0001015402-05-001007", "American Electric Power FY2004 10-K (annual report, exhibit 13)",
            "rule T: 2001 against 2000 (Selected Consolidated Financial Data: 2000-2004) and 2003's retail KWH; 2000's EPS (the latest "
            "filing reporting the year)")
F2005 = src("AE6", "0000004904-06-000034", "American Electric Power FY2005 10-K (annual report, exhibit 13)",
            "rule T: 2002 against 2001 (Selected Consolidated Financial Data: 2001-2005) and 2004's retail KWH; 2001's EPS, revenue and "
            "shares (the latest filing reporting the year)")
F2006 = src("AE7", "0000004904-07-000041", "American Electric Power FY2006 10-K (annual report, exhibit 13)",
            "history vintage FY2006; rule T: 2003-2006 (Selected Consolidated Financial Data: 2002-2006) and 2005-2006 retail KWH; the 'why'")
F2007 = src("AE8", "0000004904-08-000022", "American Electric Power FY2007 10-K (annual report, exhibit 13)",
            "history vintage FY2007; the Q4 2007 quarter (Unaudited Quarterly Financial Information); the 'why'")
F2008 = src("AE9", "0000004904-09-000040", "American Electric Power FY2008 10-K (annual report, exhibit 13)",
            "history vintage FY2008; the Q4 2008 quarter (Unaudited Quarterly Financial Information); the 'why'")
R2003 = src("AE10", "0000891092-04-000464", "AEP reports 2003 year-end and fourth-quarter earnings (8-K exhibit 99)",
            "the company's ongoing EPS for 2002; Utility Operations' ongoing earnings 2002-2003 (rule T)")
R2004 = src("AE11", "0001275287-05-000270", "AEP 2004 year-end and fourth-quarter earnings (8-K exhibit 99.1)",
            "the company's ongoing EPS for 2003; Utility Operations' ongoing earnings 2003-2004 (rule T)")
R2005 = src("AE12", "0001275287-06-000537", "AEP 2005 year-end and fourth-quarter earnings (8-K exhibit 99.1)",
            "the company's ongoing EPS for 2004; Utility Operations' ongoing earnings 2004-2005 (rule T)")
R2006 = src("AE13", "0001275287-07-000393", "AEP 2006 year-end and fourth-quarter earnings (8-K exhibit 99.1)",
            "the company's ongoing EPS for 2005 and 2006; Utility Operations' ongoing earnings 2005-2006 (rule T)")
D = {k: path(a, p) for k, a, p in [
    ("F2000", "0000004904-01-000036", "EX-13__0011.txt"), ("F2001", "0000004904-02-000106", "EX-13__x13.txt"),
    ("F2002", "0000004904-03-000086", "EX-13__x13.txt"), ("F2003", "0000004904-04-000055", "EX-13__x13.txt"),
    ("F2004", "0001015402-05-001007", "EX-13__ye04aepar.rows.txt"), ("F2005", "0000004904-06-000034", "EX-13__ye05aepar.rows.txt"),
    ("F2006", "0000004904-07-000041", "EX-13__ye06aepar.rows.txt"), ("F2006k", "0000004904-07-000041", "10-K__ye06aep10k.rows.txt"),
    ("F2007", "0000004904-08-000022", "EX-13__ye07aepar.rows.txt"), ("F2007k", "0000004904-08-000022", "10-K__ye07aep10k.rows.txt"),
    ("F2008", "0000004904-09-000040", "EX-13__ye08aepar.rows.txt"), ("F2008k", "0000004904-09-000040", "10-K__ye08aep10k.rows.txt"),
    ("R2003", "0000891092-04-000464", "EX-99__e16785ex99.txt"), ("R2004", "0001275287-05-000270", "EX-99.1__ae1897ex991.rows.txt"),
    ("R2005", "0001275287-06-000537", "EX-99.1__ae4670ex991.rows.txt"), ("R2006", "0001275287-07-000393", "EX-99.1__ae8710ex991.rows.txt")]}
SID = {"F2000": F2000, "F2001": F2001, "F2002": F2002, "F2003": F2003, "F2004": F2004, "F2005": F2005, "F2006": F2006,
       "R2003": R2003, "R2004": R2004, "R2005": R2005, "R2006": R2006}

# ── rule T over 1997-2006 (the decade of the FY2006 10-K, the vintage public on 2008-01-04): each change from the latest filing published
# by then that tabulates both years, as tabulated (seams in, as published: the CSW pooling restatements, the gross and then net reporting
# of trading revenues, the restatements for discontinued operations; the retail KWH tables' definitions as each 10-K prints them) ──
RT = {"utility": {"unit": 1, "lower_is_better": False, "values": {}, "raw": {}},
      "kwh": {"unit": 1, "lower_is_better": False, "values": {}, "raw": {}},
      "revenue": {"unit": 1, "lower_is_better": False, "values": {}, "raw": {}},
      "op_margin": {"unit": 10, "lower_is_better": False, "values": {}, "raw": {}},
      "eps": {"unit": 1, "lower_is_better": False, "values": {}, "raw": {}}}


def rt_rev(y, f, rev, oi, rows):
    """One year's revenue and operating-margin values from (prior, current) pairs in millions of dollars."""
    RT["revenue"]["raw"][str(y)] = {"source": SID[f], "revenue_m": rev, "rows": rows}
    RT["revenue"]["values"][str(y)] = pct(*rev)
    RT["op_margin"]["raw"][str(y)] = {"source": SID[f], "oi_m": oi, "revenue_m": rev, "rows": rows}
    RT["op_margin"]["values"][str(y)] = bp(oi[0], rev[0], oi[1], rev[1])


# 1997 (FY2000 10-K: 2000 1999 1998 1997 1996)
r = S(D["F2000"], "Total Revenues $13,694 $12,407 $11,840 $11,163 $11,017", "13,694", "12,407", "11,840", "11,163", "11,017")
o = S(D["F2000"], "Operating Income 2,026 2,325 2,280 2,198 2,368", "2,026", "2,325", "2,280", "2,198", "2,368")
rt_rev(1997, "F2000", [r[4], r[3]], [o[4], o[3]], ["Total Revenues $13,694 $12,407 $11,840 $11,163 $11,017",
                                                    "Operating Income 2,026 2,325 2,280 2,198 2,368"])
# 1998 (FY2001 10-K: 2001 2000 1999 1998 1997)
r = S(D["F2001"], "Total Revenues $61,257 $36,706 $24,745 $18,420 $11,427", "61,257", "36,706", "24,745", "18,420", "11,427")
o = S(D["F2001"], "Operating Income 2,395 2,004 2,304 2,258 2,180", "2,395", "2,004", "2,304", "2,258", "2,180")
rt_rev(1998, "F2001", [r[4], r[3]], [o[4], o[3]], ["Total Revenues $61,257 $36,706 $24,745 $18,420 $11,427",
                                                    "Operating Income 2,395 2,004 2,304 2,258 2,180"])
# 1999 (FY2002 10-K: 2002 2001 2000 1999 1998)
r = S(D["F2002"], "Total Revenues $14,555 $12,767 $11,113 $10,019 $14,080", "14,555", "12,767", "11,113", "10,019", "14,080")
o = S(D["F2002"], "Operating Income 1,263 2,182 1,774 2,061 2,046", "1,263", "2,182", "1,774", "2,061", "2,046")
rt_rev(1999, "F2002", [r[4], r[3]], [o[4], o[3]], ["Total Revenues $14,555 $12,767 $11,113 $10,019 $14,080",
                                                    "Operating Income 1,263 2,182 1,774 2,061 2,046"])
# 2000 (FY2003 10-K: 2003 2002 2001 2000 1999)
r = S(D["F2003"], "Total Revenues $14,545 $13,308 $12,753 $10,743 $9,695", "14,545", "13,308", "12,753", "10,743", "9,695")
o = S(D["F2003"], "Operating Income 1,632 1,804 2,223 1,758 2,053", "1,632", "1,804", "2,223", "1,758", "2,053")
rt_rev(2000, "F2003", [r[4], r[3]], [o[4], o[3]], ["Total Revenues $14,545 $13,308 $12,753 $10,743 $9,695",
                                                    "Operating Income 1,632 1,804 2,223 1,758 2,053"])
# 2001 (FY2004 10-K: 2004 2003 2002 2001 2000) and 2002 (FY2005 10-K: 2005 ... 2001), each the parent's selected data
for y, f in ((2001, "F2004"), (2002, "F2005")):
    k0 = aep_anchor(D[f], r"^SELECTED CONSOLIDATED FINANCIAL DATA")
    rv, rr, _ = row(D[f], "Total Revenues", start=k0)
    ov, ro, _ = row(D[f], "Operating Income", start=k0)
    assert len(rv) == len(ov) == 5
    rt_rev(y, f, [rv[4], rv[3]], [ov[4], ov[3]], [rr, ro])
# 2003-2006 (FY2006 10-K: 2006 2005 2004 2003 2002)
k0 = aep_anchor(D["F2006"], r"^SELECTED CONSOLIDATED FINANCIAL DATA")
rv, rr, _ = row(D["F2006"], "Total Revenues", start=k0)
ov, ro, _ = row(D["F2006"], "Operating Income", start=k0)
for i, y in enumerate((2006, 2005, 2004, 2003)):
    rt_rev(y, "F2006", [rv[i + 1], rv[i]], [ov[i + 1], ov[i]], [rr, ro])

# retail KWH (Utility Operations' total retail sales, millions of KWH), each change from the latest 10-K tabulating both years
_k = S(D["F2003"], "Total 137,474 140,194 133,738", "137,474", "140,194", "133,738")
RT["kwh"]["raw"]["2002"] = {"source": F2003, "kwh_m": [_k[2], _k[1]], "rows": ["Retail ... Total 137,474 140,194 133,738 (2003 2002 2001)"]}
for y, f, lab, idx in ((2003, "F2004", r"Total", (2, 1)), (2004, "F2005", r"Total", (2, 1)), (2005, "F2006", r"Total Retail \(a\)", (2, 1)),
                       (2006, "F2006", r"Total Retail \(a\)", (1, 0))):
    kv, rk, _ = row(D[f], lab, anchor=r"^Energy Summary \| \(in millions of KWH\)")
    RT["kwh"]["raw"][str(y)] = {"source": SID[f], "kwh_m": [kv[idx[0]], kv[idx[1]]], "rows": [rk]}
for y, r_ in RT["kwh"]["raw"].items():
    RT["kwh"]["values"][y] = pct(*r_["kwh_m"])
RT["kwh"]["raw"]["2002"]["rows"] = ["Total 137,474 140,194 133,738 (Energy Summary, in millions of KWH: 2003 2002 2001)"]

# Utility Operations' ongoing earnings ($ millions), each change from the latest Q4 release reporting both years
_u = S(D["R2003"], "On-going Earnings 1,213 (124) (114) 975 2.53", "1,213")
_u2 = S(D["R2003"], "On-going Earnings 1,163 (179) (36) 948 2.86", "1,163")
RT["utility"]["raw"]["2003"] = {"source": R2003, "utility_m": [_u2[0], _u[0]],
                                "rows": ["On-going Earnings 1,163 (179) (36) 948 2.86", "On-going Earnings 1,213 (124) (114) 975 2.53"]}
# 2004 (the Q4 2004 release: the 2004 and 2003 YTD reconciliations)
lines = text(D["R2004"])[2]
k04 = [k for k, l in enumerate(lines) if l.startswith("On-going Earnings | 1,046")][0]
k03 = [k for k, l in enumerate(lines) if l.startswith("On-going Earnings | 1,213")][0]
a, ra, _ = row(D["R2004"], "On-going Earnings", start=k03)
b, rb, _ = row(D["R2004"], "On-going Earnings", start=k04)
RT["utility"]["raw"]["2004"] = {"source": R2004, "utility_m": [a[0], b[0]], "rows": [ra, rb]}
# 2005 (the Q4 2005 release's YTD reconciliations: 2005, then 2004)
lines = text(D["R2005"])[2]
k05 = [k for k, l in enumerate(lines) if l.startswith("On-going Earnings | 1,091")][0]
k04 = [k for k, l in enumerate(lines) if l.startswith("On-going Earnings | 1,049")][0]
a, ra, _ = row(D["R2005"], "On-going Earnings", start=k04)
b, rb, _ = row(D["R2005"], "On-going Earnings", start=k05)
RT["utility"]["raw"]["2005"] = {"source": R2005, "utility_m": [a[0], b[0]], "rows": [ra, rb]}
# 2006 (the Q4 2006 release's segment table: 12 mo. 2005, 12 mo. 2006)
uv, ru, _ = row(D["R2006"], "Utility Operations")
RT["utility"]["raw"]["2006"] = {"source": R2006, "utility_m": [uv[3], uv[4]], "rows": [ru]}
for y, r_ in RT["utility"]["raw"].items():
    RT["utility"]["values"][y] = pct(*r_["utility_m"])


def rule_t(rt):
    out = {}
    for k, r_ in rt.items():
        v = sorted(r_["values"].values())
        n = len(v)
        med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        worst, best = v[0], v[-1]
        u = r_["unit"]
        rd = lambda x: int(__import__("math").floor(x / u + 0.5) * u)
        r_["thresholds"] = dict(zip(("BEAR", "BASE", "BULL", "XBULL"), (rd(worst + (worst - med)), rd(worst), rd(med), rd(best))))
        out[k] = r_["thresholds"]
    return out


# ── the company's ongoing EPS (earnings excluding special items), each year from the latest release that prints it ──
ONG = {}
v = S(D["R2003"], "Ongoing 0.68 0.51 (0.17) 2.86 2.53 (0.33)", "0.68", "0.51", "(0.17)", "2.86", "2.53", "(0.33)")
ONG[2002] = (v[3], R2003, "Ongoing 0.68 0.51 (0.17) 2.86 2.53 (0.33) (Q4 2002, Q4 2003, change, 2002, 2003, change)")
quote(D["R2003"], "Ongoing earnings for 2003 increased to $975 million from $948 million in\n2002, but ongoing earnings per share decreased "
      "to $2.53 from $2.86 because of\nthe $0.41 dilutive effect of additional shares outstanding in 2003.")
q = quote(D["R2004"], "Ongoing earnings (earnings excluding special items) for 2004 were $924 million, or $2.33 per share, compared with "
          "$975 million, or $2.53 per share, for 2003.")
ONG[2003] = (2.53, R2004, q)
q = quote(D["R2005"], "Ongoing earnings (earnings excluding special items) for 2005 were $1.063 billion, or $2.73 per share, compared "
          "with $924 million, or $2.33 per share, for 2004.")
ONG[2004] = (2.33, R2005, q)
q = quote(D["R2006"], "Ongoing earnings (earnings excluding special items) for 2006 were $1.093 billion, or $2.77 per share, compared "
          "with $1.063 billion, or $2.73 per share, for 2005.")
ONG[2005] = (2.73, R2006, q)
ONG[2006] = (2.77, R2006, q)
for y, (e, s_, q_) in ONG.items():
    assert ("%.2f" % e) in q_, (y, e)

# EPS rule T on the FY2006 history (2001 GAAP from continuing operations, the FY2005 10-K; 2002-2006 ongoing)
k0 = aep_anchor(D["F2005"], r"^SELECTED CONSOLIDATED FINANCIAL DATA")
_e05, re05, _ = row(D["F2005"], r"Income Before Discontinued Operations, Extraordinary Loss and Cumulative Effect of Accounting Changes",
                    start=k0, after=r"^Basic Earnings")
_r05, rr05, _ = row(D["F2005"], "Total Revenues", start=k0)
_s05, rs05, _ = row(D["F2005"], r"Weighted Average Number of Basic Shares Outstanding \(in millions\)", start=k0)
EPS2001 = (_e05[4], F2005, re05)
H06 = {2001: _e05[4], **{y: ONG[y][0] for y in range(2002, 2007)}}
for y in range(2002, 2007):
    RT["eps"]["raw"][str(y)] = {"source": ONG[y][1], "eps": [H06[y - 1], H06[y]],
                                "rows": [(EPS2001[2] if y == 2002 else ONG[y - 1][2]), ONG[y][2]]}
    RT["eps"]["values"][str(y)] = pct(H06[y - 1], H06[y])

# ── 2000: excluded by the AAPL FY2002 test (the listed one-offs after tax exceed the year's income) ──
_e00 = S(D["F2004"], "Income Before Discontinued Operations, Extraordinary Losses and Cumulative Effect of Accounting Changes | 2.85 | "
         "1.35 | 1.46 | 2.98 | 0.55", "2.85", "1.35", "1.46", "2.98", "0.55")
_i00 = S(D["F2000"], "Income From Continuing Operations 302 986 975 949 871", "302", "986", "975", "949", "871")
q_coli = quote(D["F2000"], "As a result of the U.S. District Court's decision to\ndeny the COLI interest deductions, net income was reduced "
               "for AEP Consolidated\nby $319 million in 2000.")
q_merger = quote(D["F2000"], "In  connection  with the merger,  $203  million  ($180  million  after tax) of\n  non-recoverable  merger "
                 "costs were expensed by AEP through  December 31, 2000.")
q_chile = quote(D["F2000"], "The total loss from both the\nwrite down of the Chilean  investment  to market in the second  quarter and "
                "from\nthe sale in the fourth quarter was $46 million ($30 million net of tax).")
q_york = quote(D["F2000"], "As a\nresult a $43 million  impairment  writedown ($30 million after tax) was recorded\nin the fourth  quarter "
               "of 2000 to reflect the net loss from the expected sale in\nthe first quarter of 2001.")
ONE00 = 319 + 180 + 30 + 30
assert ONE00 > _i00[0]
FIRST_EXCLUDED = {"2000": (
    f"excluded by the AAPL FY2002 test: ${_e00[4]:.2f} a share from continuing operations (the FY2004 10-K, the latest filing that "
    f"reports the year); the FY2000 10-K's listed one-offs after tax, the COLI interest deduction disallowance ($319 million), the "
    f"non-recoverable CSW merger costs ($180 million), the Chilean investment's write-down and sale ($30 million) and the Yorkshire "
    f"impairment ($30 million), ${ONE00} million in all, exceed the year's ${_i00[0]:.0f} million income from continuing operations "
    "(the FY2000 10-K), so reported EPS is under half the EPS without them; no filing prints the year's EPS excluding only them, so the "
    "year is excluded and, not being the latest, the history and the P/E window start after it, with FY2001 (2001-01-01; the ACN FY02 "
    "and EIX FY2001 rule)")}

# ── the history vintages ───────────────────────────────────────────────────────────────────────────────────────────────────────
WHY_HOLD = ("It is a public utility holding company that owns, directly or indirectly, all of the outstanding common stock of its "
            "public utility subsidiaries and varying percentages of other subsidiaries.")
WHY_SEASON = "The sale of electric power is generally a seasonal business."
LISTING = "AEP common stock is traded principally on the New York Stock Exchange."
BUSINESS = ("an electric utility holding company: regulated utilities in eleven states (AEP Ohio, AEP Texas, Appalachian Power, "
            "Indiana Michigan Power, Kentucky Power, Public Service Company of Oklahoma, Southwestern Electric Power) with the AEP "
            "System's generation, the nation's largest transmission system, MEMCO barges and wholesale generation and marketing")


def vintage(key, kkey, sid, fy, ong, carried):
    """One 10-K vintage: the parent's five-year selected data, statement of income and statement of cash flows, and Item 1's words."""
    p, k = D[key], D[kkey]
    k0 = aep_anchor(p, r"^SELECTED CONSOLIDATED FINANCIAL DATA")
    rev, rrev, _ = row(p, "Total Revenues", start=k0)
    oi5, roi5, _ = row(p, "Operating Income", start=k0)
    cont, rcont, _ = row(p, r"Income Before Discontinued Operations(, Extraordinary Loss and Cumulative Effect of Accounting Changes?| and "
                         r"Extraordinary Loss)", start=k0, after=r"^Basic Earnings")
    sh, rsh, _ = row(p, r"Weighted Average Number of Basic Shares Outstanding \(in millions\)", start=k0)
    dps, rdps, _ = row(p, r"Cash Dividends Paid per Common Share", start=k0)
    assert len(rev) == len(oi5) == len(cont) == len(sh) == 5
    ks = aep_anchor(p, r"^CONSOLIDATED STATEMENTS OF INCOME")
    uo, ruo, _ = row(p, "Utility Operations", start=ks)
    trev, rtrev, _ = row(p, "TOTAL", start=ks)
    pti, rpti, _ = row(p, r"INCOME BEFORE INCOME TAX EXPENSE, MINORITY INTEREST EXPENSE AND EQUITY EARNINGS", start=ks)
    tax, rtax, _ = row(p, "Income Tax Expense", start=ks)
    kc = aep_anchor(p, r"^CONSOLIDATED STATEMENTS OF CASH FLOWS")
    ocf, rocf, _ = row(p, r"Net Cash Flows (from|From) Operating Activities", start=kc)
    capex, rcapex, _ = row(p, "Construction Expenditures", start=kc)
    divp, rdivp, _ = row(p, "Dividends Paid on Common Stock", start=kc)
    assert trev[0] == rev[0], (fy, "the statement's revenue equals the selected data's")
    for s_ in (WHY_HOLD, WHY_SEASON):
        quote(k, s_)
    assert "cyclical" not in text(k)[0].lower() and "cyclical" not in text(p)[0].lower(), (fy, "a 10-K that says cyclical")
    yrs = list(range(fy, fy - 5, -1))
    gaap, revs, shs, rsrc = (dict(carried[x]) for x in ("eps_gaap", "revenue", "shares", "revenue_sources"))
    for i, y in enumerate(yrs):
        if y >= 2001:
            gaap[str(y)] = cont[i]
            revs[str(y)] = round(rev[i] / 1000, 3)
            shs[str(y)] = sh[i]
            rsrc[str(y)] = sid
    eps_n = {str(y): ong[y][0] for y in sorted(ong)}
    eps_s = {str(y): ong[y][1] for y in sorted(ong)}
    keep = sorted(eps_n)
    other = trev[0] - uo[0]
    v = {"published": SOURCES[sid]["published"],
         "sources": [sid] + sorted({s_ for s_ in list(eps_s.values()) + list(rsrc.values()) if s_ != sid}, key=lambda x: int(x[2:])),
         "company": "American Electric Power Company, Inc.", "exchange": "NYSE", "symbol": "AEP", "business_line": BUSINESS,
         "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {y: f"{y}-12-31" for y in keep},
         "eps_normalized": eps_n, "eps_gaap": {y: gaap[y] for y in keep}, "eps_sources": eps_s,
         "eps_first_excluded": FIRST_EXCLUDED,
         "revenue_usd_b": {y: revs[y] for y in keep}, "revenue_sources": {y: rsrc[y] for y in keep},
         "diluted_shares_m": {y: shs[y] for y in keep}, "shares_sources": {y: rsrc[y] for y in keep},
         "shares_note": ("weighted average number of basic shares outstanding, millions (the five-year selected data: the parent "
                         "prints basic shares only; the releases' EPS share counts differ by 0-2 million)"),
         "normalization": ("the company's ongoing EPS (GAAP earnings excluding the special items each Q4 release lists: dispositions, "
                           "impairments, discontinued operations, accounting changes, regulatory and litigation settlements, severance; "
                           "every one a one-off), each year from the latest release that prints it (the ACN rule), from 2002; 2001 at "
                           "GAAP basic EPS from continuing operations before extraordinary items and cumulative effects (no filing prints "
                           "a figure excluding one-offs for it; its listed items are far from the one-off tests)"),
         "pe_window_start": "2001-01-01",
         "prev_fy_op_margin": mg(oi5[0], rev[0]),
         "prev_fy_op_margin_note": f"FY{fy % 100:02d} operating income ${oi5[0]:,.0f}M / total revenues ${rev[0]:,.0f}M (selected data)",
         "check_pretax_margin": mg(pti[0], trev[0]),
         "check_pretax_note": (f"FY{fy % 100:02d} income before income tax expense, minority interest expense and equity earnings "
                               f"${pti[0]:,.0f}M / revenues ${trev[0]:,.0f}M"),
         "tax_rate": round(tax[0] / pti[0], 4),
         "tax_note": f"FY{fy % 100:02d} income tax expense ${tax[0]:,.0f}M / pre-tax income ${pti[0]:,.0f}M",
         "prev_fy_sales_growth": round((rev[0] / rev[1] - 1) * 100, 1),
         "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((ocf[0] + capex[0]) / 1000, 2),
         "fcf_note": (f"net cash flows from operating activities ${ocf[0]:,.0f}M less construction expenditures ${-capex[0]:,.0f}M "
                      "(the utilities' environmental, generation and transmission build-out)"),
         "cash_return_text": (f"dividends paid on common stock ${-divp[0]:,.0f}M in {fy} (${dps[0]:.2f} a share); no repurchase "
                              "program in the statement of cash flows"),
         "dividend_annual": dps[0],
         "dividend_note": f"${dps[0]:.2f} a share paid in {fy} (the FY{fy % 100:02d} 10-K's selected data)",
         "groups": [["Utility Operations", round(uo[0] / 1000, 3), round((uo[0] / uo[1] - 1) * 100, 1)],
                    ["Other (generation and marketing, MEMCO, other)", round(other / 1000, 3),
                     round((other / (trev[1] - uo[1]) - 1) * 100, 1)]],
         "groups_basis": f"FY{fy % 100:02d} revenues by line (the statement of income: Utility Operations and the rest of the total)",
         "margin_signal_name": "EPS growth (ongoing)",
         "kind": "DURABLE",
         "kind_text": "An electric utility holding company (rate-regulated utilities with wholesale sales)",
         "why": (f"'{WHY_HOLD}' '{WHY_SEASON}' (the FY{fy} 10-K's own words; no AEP 10-K of FY2006{'' if fy == 2006 else f'-FY{fy}'} uses the word cyclical, so "
                 "DURABLE, the MU rule)"),
         "rows": [rrev, roi5, rcont, rsh, rdps, ruo, rtrev, rpti, rtax, rocf, rcapex, rdivp]}
    return v, {"eps_gaap": gaap, "revenue": revs, "shares": shs, "revenue_sources": rsrc}


V = []
carry0 = {"eps_gaap": {"2001": _e05[4]}, "revenue": {"2001": round(_r05[4] / 1000, 3)}, "shares": {"2001": _s05[4]},
          "revenue_sources": {"2001": F2005}}
ong06 = {2001: (_e05[4], F2005, re05), **{y: ONG[y] for y in range(2002, 2007)}}
v06, carry = vintage("F2006", "F2006k", F2006, 2006, ong06, carry0)
quote(D["F2006"], LISTING)
V.append(v06)

# ── the earnings releases (the prints) and their statements (the 10-Q, or for a Q4 the next 10-K's quarterly data) ──
PRINTS = []
REL = [("AE14", "0001144204-07-039118", "Q2 2007", 2007, 2, "Jul 31", "Q3 print (late October)", "0000004904-07-000137"),
       ("AE15", "0001144204-07-055938", "Q3 2007", 2007, 3, "Oct 24", "Q4 print (late January)", "0000004904-07-000187"),
       ("AE16", "0001144204-08-004550", "Q4 2007", 2007, 4, "Jan 29", "Q1 print (late April)", "0000004904-08-000022"),
       ("AE17", "0001144204-08-023936", "Q1 2008", 2008, 1, "Apr 24", "Q2 print (late July)", "0000004904-08-000061"),
       ("AE18", "0001144204-08-042964", "Q2 2008", 2008, 2, "Jul 31", "Q3 print (late October)", "0000004904-08-000125"),
       ("AE19", "0001144204-08-060351", "Q3 2008", 2008, 3, "Oct 31", "Q4 print (late January)", "0000004904-08-000148"),
       ("AE20", "0001144204-09-003978", "Q4 2008", 2008, 4, "Jan 29", "Q1 print (late April)", "0000004904-09-000040"),
       ("AE21", "0001144204-09-022137", "Q1 2009", 2009, 1, "Apr 24", "Q2 print (late July)", "0000004904-09-000076"),
       ("AE22", "0001144204-09-039665", "Q2 2009", 2009, 2, "Jul 31", "Q3 print (late October)", "0000004904-09-000117"),
       ("AE23", "0001144204-09-055204", "Q3 2009", 2009, 3, "Oct 29", "Q4 print (late January)", "0000004904-09-000174")]
QSID = {"0000004904-07-000137": "AE24", "0000004904-07-000187": "AE25", "0000004904-08-000061": "AE26", "0000004904-08-000125": "AE27",
        "0000004904-08-000148": "AE28", "0000004904-09-000076": "AE29", "0000004904-09-000117": "AE30", "0000004904-09-000174": "AE31",
        "0000004904-08-000022": F2007, "0000004904-09-000040": F2008}
QTITLE = {"AE24": "Q2 2007", "AE25": "Q3 2007", "AE26": "Q1 2008", "AE27": "Q2 2008", "AE28": "Q3 2008", "AE29": "Q1 2009",
          "AE30": "Q2 2009", "AE31": "Q3 2009"}
for sid, acc, qtr, fy, qn, rel, nxt, qacc in REL:
    src(sid, acc, f"AEP {qtr} earnings (8-K exhibit 99.1)", f"the {qtr} print and its ongoing EPS guidance")
for qacc, s_ in QSID.items():
    if s_ in QTITLE:
        src(s_, qacc, f"American Electric Power {QTITLE[s_]} 10-Q (condensed consolidated statements of income)",
            f"the {QTITLE[s_]} quarter's revenues, operating income and dividend")
DIV = []
SHR = re.compile(r"^EPS based on (\d+) ?mm shares in Q\d \d{4}, (\d+) ?mm in Q\d \d{4}(?:, (\d+) ?mm in \d+ mo\. \d{4} and (\d+) ?mm in "
                 r"\d+ mo\. \d{4})?$")


def statement(qacc, qn, fy):
    """The quarter's revenues and operating income (current, year-ago) and the quarter's dividend paid (10-Q only)."""
    if qn != 4:
        p = path(qacc, "10-Q__*.rows.txt")
        ks = aep_anchor(p, r"^CONDENSED CONSOLIDATED STATEMENTS OF INCOME")
        rv, rr, _ = row(p, r"TOTAL( REVENUES)?", start=ks)
        oi, ro, _ = row(p, "OPERATING INCOME", start=ks)
        dv, rd, _ = row(p, "CASH DIVIDENDS PAID PER SHARE", start=ks)
        return {"rev_m": rv[0], "rev_prior_m": rv[1], "oi_m": oi[0], "oi_prior_m": oi[1], "rows": [rr, ro, rd]}, dv[0], rd
    p = D["F2007" if fy == 2007 else "F2008"]
    ka = next(k for k, l in enumerate(text(p)[2]) if l.startswith("18. | UNAUDITED QUARTERLY" if fy == 2007 else "17. | UNAUDITED QUARTERLY"))
    kc = next(k for k in range(ka, len(text(p)[2])) if text(p)[2][k].startswith(f"{fy} Quarterly Periods Ended"))
    kp = next(k for k in range(ka, len(text(p)[2])) if text(p)[2][k].startswith(f"{fy - 1} Quarterly Periods Ended"))
    rv, rr, _ = row(p, "Revenues", start=kc, n=4)
    oi, ro, _ = row(p, r"Operating Income( \(a\))?", start=kc, n=4)
    rv0, rr0, _ = row(p, "Revenues", start=kp, n=4)
    oi0, ro0, _ = row(p, r"Operating Income( \(a\))?", start=kp, n=4)
    return {"rev_m": rv[3], "rev_prior_m": rv0[3], "oi_m": oi[3], "oi_prior_m": oi0[3], "rows": [rr, ro, rr0, ro0]}, None, None


for sid, acc, qtr, fy, qn, rel, nxt, qacc in REL:
    p = path(acc, "EX-99.1__*.rows.txt")
    rv, rrv, _ = row(p, r"Revenue \(\$ ?in billions\)")
    ke = next(k for k, l in enumerate(text(p)[2]) if l.startswith("EPS ($):"))
    eg, reg, _ = row(p, "GAAP", start=ke)
    eo, reo, _ = row(p, "Ongoing", start=ke)
    sh_line = next(l for l in text(p)[2] if l.startswith("EPS based on"))
    m = SHR.match(re.sub(r"\s+", " ", sh_line))
    assert m, sh_line
    CHECK.setdefault(p, []).append(sh_line)
    uv, ru, _ = row(p, "Utility Operations")
    k3 = next(k for k, l in enumerate(text(p)[2]) if re.match(r"^(3 Months Ended|Three Months Ending) ", l))
    kv, rk, _ = row(p, r"Total Domestic Retail \(a\)", start=k3)
    st, dv, rd = statement(qacc, qn, fy)
    qsid = QSID[qacc]
    raw = {"rev_b_release": rv[1], "rev_b_release_prior": rv[0], "util_m": uv[1], "util_prior_m": uv[0],
           "kwh_m": kv[1], "kwh_prior_m": kv[0], "eps_q": eo[1], "eps_q_prior": eo[0], "eps_gaap_q": eg[1], "eps_gaap_q_prior": eg[0],
           "dil_sh_m": float(m.group(2))}
    usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
    pr = {
        "quarter": qtr, "fy": fy, "q": qn, "published": SOURCES[sid]["published"], "source": sid, "release": rel,
        "release_time": SOURCES[sid]["filed"], "raw": raw,
        "rows": {"revenue": rrv, "eps_gaap": reg, "eps_ongoing": reo, "shares": sh_line, "utility": ru, "kwh": rk},
        "sales_b": rv[1], "sales_pct": g1(rv[0], rv[1]), "util_pct": g1(uv[0], uv[1]), "kwh_pct": g1(kv[0], kv[1]),
        "eps_q": eo[1], "eps_q_prior": eo[0], "eps_pct": g1(eo[0], eo[1]), "diluted_shares_m": float(m.group(2)),
        "sales_note": f"revenue ${rv[1]:.1f}B vs ${rv[0]:.1f}B a year earlier (the release, to $0.1 billion)",
        "util_note": f"Utility Operations ongoing earnings ${uv[1]:,.0f}M vs ${uv[0]:,.0f}M",
        "kwh_note": f"total domestic retail sales {kv[1]:,.0f} vs {kv[0]:,.0f} million KWH",
        "eps_note": f"ongoing {usd(eo[1])} vs {usd(eo[0])} (GAAP {usd(eg[1])} vs {usd(eg[0])})",
        "next_print": nxt, "source_title": SOURCES[sid]["title"],
        "stmt": {"published": SOURCES[qsid]["published"], "source": qsid, **st,
                 "sales_pct": g1(st["rev_prior_m"], st["rev_m"]), "opm": mg(st["oi_m"], st["rev_m"]),
                 "opm_bp": round((mg(st["oi_m"], st["rev_m"]) - mg(st["oi_prior_m"], st["rev_prior_m"])) * 100, 1),
                 "note": (f"revenues ${st['rev_m']:,.0f}M vs ${st['rev_prior_m']:,.0f}M, operating income ${st['oi_m']:,.0f}M vs "
                          f"${st['oi_prior_m']:,.0f}M ({'the ' + QTITLE[qsid] + ' 10-Q' if qsid in QTITLE else 'the FY' + str(fy) + ' 10-K quarterly data'})")}}
    assert pr["stmt"]["published"] >= pr["published"], (qtr, "the statements follow the release")
    if qn == 4:      # the release's full year, until the 10-K (accepted weeks later)
        rvy = rv[3], rv[4]
        pr["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": eo[4], "eps_gaap": eg[4],
                           "revenue_usd_b": rv[4], "diluted_shares_m": float(m.group(4)),
                           "sales_growth": round((rv[4] / rv[3] - 1) * 100, 1),
                           "normalization_note": (f"FY{fy % 100:02d} ongoing ${eo[4]:.2f} (GAAP ${eg[4]:.2f}), revenue ${rv[4]:.1f}B (to "
                                                  f"$0.1 billion) and {m.group(4)} million shares from the {qtr} release until the "
                                                  "10-K")}
    PRINTS.append(pr)
    if dv is not None:
        DIV.append({"published": SOURCES[qsid]["published"], "quarterly": dv, "source": qsid,
                    "note": f"${dv:.2f} a quarter, ${dv * 4:.2f} a year: the {QTITLE[qsid]} 10-Q's cash dividends paid per share for the quarter"})

# the FY2007 and FY2008 vintages (each Q4 release's ongoing figures for its year and the year before)
_q7 = row(path("0001144204-08-004550", "EX-99.1__*.rows.txt"), "Ongoing", start=21)
assert _q7[0][3:5] == [2.77, 3.00], _q7
ong07 = {2001: ong06[2001], 2002: ONG[2002], 2003: ONG[2003], 2004: ONG[2004], 2005: ONG[2005],
         2006: (2.77, "AE16", _q7[1]), 2007: (3.00, "AE16", _q7[1])}
v07, carry = vintage("F2007", "F2007k", F2007, 2007, ong07, carry)
V.append(v07)
_q8 = row(path("0001144204-09-003978", "EX-99.1__*.rows.txt"), "Ongoing", start=19)
assert _q8[0][3:5] == [3.00, 3.24], _q8
ong08 = {**{y: ong07[y] for y in range(2001, 2007)}, 2007: (3.00, "AE20", _q8[1]), 2008: (3.24, "AE20", _q8[1])}
v08, carry = vintage("F2008", "F2008k", F2008, 2008, ong08, carry)
quote(D["F2008"], LISTING)
V.append(v08)
for v_ in V:
    for d_ in ("eps_gaap", "revenue_usd_b", "diluted_shares_m", "revenue_sources", "shares_sources"):
        v_[d_] = dict(sorted(v_[d_].items()))

# ── EPS guides: the ongoing EPS ranges (the company gives no GAAP equivalent) ──
G = []
GUIDE_8K = [("AE32", "0000004904-07-000169", "8-K of 2007-10-09 (Item 7.01)", 2007, [2.90, 3.00],
             "the Company will reaffirm its recently announced guidance of on-going earnings of $2.90 to $3.00 per share for the 2007 "
             "fiscal year"),
            ("AE33", "0000004904-08-000164", "8-K of 2008-12-02 (Item 7.01)", 2009, [3.00, 3.40],
             "the Company will reaffirm its prior guidance of on-going earnings of $3.00 to $3.40 per share for the 2009 fiscal year."),
            ("AE34", "0000004904-09-000059", "8-K of 2009-03-30 (Item 8.01, exhibit 99.1)", 2009, [2.75, 3.05],
             "American Electric Power (NYSE: AEP) has revised its 2009 ongoing earnings guidance, establishing a guidance range of "
             "between $2.75 and $3.05 per share.")]
for gsid, gacc, doc, gfy, rng, q_ in GUIDE_8K:
    src(gsid, gacc, f"American Electric Power {doc}", f"FY{gfy} ongoing EPS guidance ${rng[0]:.2f}-{rng[1]:.2f}")
    gp = path(gacc, "EX-99.1*.rows.txt" if gsid == "AE34" else "8-K__*.rows.txt")
    G.append({"fy": gfy, "published": SOURCES[gsid]["published"], "source": gsid, "doc": doc, "eps_guide": rng, "quote": quote(gp, q_)})
RG = {"AE14": (2007, [2.85, 3.05], "AEP reaffirmed its ongoing guidance range for 2007 of between $2.85 and $3.05 per share."),
      "AE15": (2007, [2.90, 3.00], "AEP once again confirmed its ongoing guidance range for 2007 of between $2.90 and $3.00 per share."),
      "AE16": (2008, [3.10, 3.30], "AEP increased its 2008 ongoing earnings guidance range to between $3.10 and $3.30 per share from the "
                                   "previous range of between $3.05 and $3.25 per share."),
      "AE17": (2008, [3.10, 3.30], "AEP reaffirmed its previous ongoing earnings guidance range for 2008 of between $3.10 and $3.30 per "
                                   "share."),
      "AE18": (2008, [3.10, 3.30], "AEP reaffirmed its ongoing earnings guidance range for 2008 of between $3.10 and $3.30 per share."),
      "AE19": (2008, [3.15, 3.25], "AEP tightened its ongoing earnings guidance range for 2008 to between $3.15 and $3.25 per share from "
                                   "the previous range of $3.10 to $3.30 per share."),
      "AE20": (2009, [3.00, 3.40], "AEP reaffirmed its ongoing guidance range for 2009 of between $3.00 and $3.40 per share."),
      "AE21": (2009, [2.75, 3.05], "AEP reaffirmed its recently revised ongoing earnings guidance range for 2009 of between $2.75 and "
                                   "$3.05 per share."),
      "AE22": (2009, [2.75, 3.05], "AEP reaffirmed its ongoing earnings guidance range for 2009 of between $2.75 and $3.05 per share."),
      "AE23": (2009, [2.90, 3.05], "AEP tightened its ongoing earnings guidance range for 2009 to between $2.90 and $3.05 per share, "
                                   "reflecting year-to-date performance in the upper half of the previous ongoing guidance range of "
                                   "between $2.75 and $3.05 per share.")}
for sid, acc, qtr, *_ in REL:
    gfy, rng, q_ = RG[sid]
    G.append({"fy": gfy, "published": SOURCES[sid]["published"], "source": sid, "doc": f"{qtr} release", "eps_guide": rng,
              "quote": quote(path(acc, "EX-99.1__*.rows.txt"), q_)})
G.sort(key=lambda g: (g["published"], int(g["source"][2:])))
NOGAAP = quote(path("0001144204-08-004550", "EX-99.1__*.rows.txt"),
               "Therefore, AEP is not able to provide a corresponding GAAP equivalent for earnings guidance.")
quote(path("0001144204-08-004550", "EX-99.1__*.rows.txt"), "American Electric Power (NYSE: AEP) today reported 2007 year-end earnings")

facts = {
    "_doc": ("Point-in-time fact sheet for AEP retrospectives (retro/build_aep.py): American Electric Power Company, Inc. (NYSE: AEP). "
             "Generated by retro/generators/aep/gen_aep.py (2008-2009) from the company's filings; do not edit by hand. Every value "
             "carries its source and the source's publication date (EDGAR's acceptance time, ET)."),
    "ticker": "AEP",
    "sources": SOURCES,
    "history_vintages": V,
    "prints": PRINTS,
    "guides": [],
    "eps_guides": G,
    "eps_guide_basis": "ongoing EPS; '" + NOGAAP + "' (each release)",
    "dividends": DIV,
    "events": [],
    "company_names": [],
    "listings": [{"symbol": "AEP", "exchange": "NYSE", "published": SOURCES[F2006]["published"], "effective": SOURCES[F2006]["published"],
                  "source": F2006, "note": LISTING + " (the FY2006 10-K's Item 5)"}],
    "rule_t": {},
    "price_basis": "Yahoo AEP, which records no split or distribution factor: the close is the price as traded",
    "splits": [],
    "distributions": [],
}
th = rule_t(RT)
facts["rule_t"] = RT
for k, t in th.items():
    print(k, t, RT[k]["values"])
out = A.out or os.path.join(REPO, "retro", "facts", "AEP.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_aep.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"wrote {out}: {len(SOURCES)} sources, {len(V)} vintages, {len(PRINTS)} prints, {len(G)} guides, {len(DIV)} dividends; "
      f"checklist {ck} ({sum(len(s) for s in CHECK.values())} strings)")
