#!/usr/bin/env python3
"""Generate retro/facts/EIX.json (2008-2009) from Edison International's own filings (edgar.py's converted documents).

Every raw figure is read from its own filing: in the HTML filings from its labelled row of a named table (the row text is kept in the
fact and written to the verbatim checklist); in the plain-text or preformatted filings (the FY2000 and FY2002-FY2005 10-Ks' selected
data, the Q4 2003-Q4 2006 releases) it is typed once with the snippet of the filing that holds it, and the script asserts the snippet
is there (whitespace, table rules, '|', '$' and dot leaders flattened on both sides) and that the typed figures are consecutive numbers
in it. Every rate, margin, change and rule-T value is computed, never typed; every quoted sentence is asserted present in its own filing
word for word and written to the verbatim checklist (retro/tools/verbatim.py). Only filings accepted on or before 2009-12-31 are read.
The downloads (keep them outside the repo, e.g. in the session scratchpad):

    python3 retro/tools/edgar.py index 827052 <dir>
    python3 retro/tools/edgar.py fetch 827052 <dir> --from 1998-01-01 --to 2006-10-01 --forms 10-K 10-K/A
    python3 retro/tools/edgar.py fetch 827052 <dir> --from 2003-01-01 --to 2006-09-30 --forms 8-K
    python3 retro/tools/edgar.py fetch 827052 <dir> --from 2006-10-01 --to 2010-03-15 --forms 8-K 10-K 8-K/A

    python3 -I retro/generators/eix/gen_eix.py --filings <dir> [--out retro/facts/EIX.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_eix.json

Later ranges append to the sheet: keep every source id and fact of this script as it is and add new ones after them (the WMB, OKE
and NEE pattern), so that each earlier model rebuilds byte for byte.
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
CIK = 827052
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("EIX")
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
F2000 = src("EI1", "0000827052-01-000036", "Edison International FY2000 10-K",
            "rule T: 1997 against 1996 (Selected Financial and Operating Data: 1996-2000)", True)
F2001 = src("EI2", "0000827052-02-000011", "Edison International FY2001 10-K (annual report, exhibit 13)",
            "rule T: 1998 against 1997 (Selected Financial and Operating Data: 1997-2001); SCE's 2001 PROACT benefit (the 2001 exclusion)",
            True)
F2002 = src("EI3", "0000827052-03-000030", "Edison International FY2002 10-K (annual report, exhibit 13)",
            "rule T: 1999 against 1998 (Selected Financial and Operating Data: 1998-2002)")
F2003 = src("EI4", "0000827052-04-000042", "Edison International FY2003 10-K (annual report, exhibit 13)",
            "rule T: 2000 against 1999 (Selected Financial and Operating Data: 1999-2003)")
F2004 = src("EI5", "0000827052-05-000050", "Edison International FY2004 10-K (annual report, exhibit 13)",
            "rule T: 2001 against 2000 (Selected Financial and Operating Data: 2000-2004); the 2000 loss (the latest filing reporting the year)")
F2005 = src("EI6", "0000827052-06-000030", "Edison International FY2005 10-K (annual report, exhibit 13)",
            "rule T: 2002 against 2001 (Selected Financial and Operating Data: 2001-2005); 2001's EPS (the latest filing reporting it)")
F2006 = src("EI7", "0001193125-07-042000", "Edison International FY2006 10-K (annual report, exhibit 13)",
            "history vintage FY2006; rule T: 2003-2006 (Selected Financial Data: 2002-2006) and EMG's 2005-2006 (MD&A); the 'why'")
F2007 = src("EI8", "0000892569-08-000173", "Edison International FY2007 10-K (annual report, exhibit 13)", "history vintage FY2007; the 'why'")
F2008 = src("EI9", "0000892569-09-000150", "Edison International FY2008 10-K (annual report, exhibit 13)", "history vintage FY2008; the 'why'")
R2003 = src("EI10", "0000827052-04-000037", "Edison International 2003 financial results (8-K exhibit 99.1)",
            "the company's core EPS for 2002 (excluding the URG decision gain)")
R2004 = src("EI11", "0000827052-05-000044", "Edison International financial results for 2004 (8-K exhibit 99)",
            "the company's core EPS for 2003")
R2005 = src("EI12", "0000827052-06-000026", "Edison International financial results for 2005 (8-K exhibit 99.1)",
            "the company's core EPS for 2004")
R2006 = src("EI13", "0000827052-07-000027", "Edison International 2006 earnings (8-K exhibit 99.1)",
            "the company's core EPS for 2005 and 2006")
D = {k: path(a, p) for k, a, p in [
    ("F2000", "0000827052-01-000036", "10-K__0001.txt"), ("F2001", "0000827052-02-000011", "EX-13__eixar01.rows.txt"),
    ("F2001t", "0000827052-02-000011", "EX-13__eixar01.htm"),
    ("F2002", "0000827052-03-000030", "EX-13__exh1302.htm"), ("F2003", "0000827052-04-000042", "EX-13__eixar03.htm"),
    ("F2004", "0000827052-05-000050", "EX-13__eixar04.htm"), ("F2005", "0000827052-06-000030", "EX-13__ex13eix10k.htm"),
    ("F2006", "0001193125-07-042000", "EX-13__dex13.rows.txt"), ("F2006k", "0001193125-07-042000", "10-K__d10k.rows.txt"),
    ("F2007", "0000892569-08-000173", "EX-13__a38147exv13.rows.txt"), ("F2007k", "0000892569-08-000173", "10-K__a38147e10vk.rows.txt"),
    ("F2008", "0000892569-09-000150", "EX-13__a51166exv13.rows.txt"), ("F2008k", "0000892569-09-000150", "10-K__a51166e10vk.rows.txt"),
    ("R2003", "0000827052-04-000037", "EX-99.1__exh991feb.htm"), ("R2004", "0000827052-05-000044", "EX-99__ex99earns.htm"),
    ("R2005", "0000827052-06-000026", "EX-99.1__earningsprye05.htm"), ("R2006", "0000827052-07-000027", "EX-99.1__pressrelease228.htm")]}
SID = {"F2000": F2000, "F2001": F2001, "F2002": F2002, "F2003": F2003, "F2004": F2004, "F2005": F2005, "F2006": F2006}

# ── rule T over 1997-2006 (the decade of the FY2006 10-K, the vintage public on 2008-01-04): each change from the latest 10-K published
# by then whose five-year selected data tabulate both years, as tabulated (seams in, as published: the FY2003-FY2005 10-Ks' restatements
# for discontinued operations and the Edison Capital contribution to MEHC); EIX's operating revenue and operating expenses (the
# operating margin is revenue less expenses, on revenue), SCE's net income available for common stock; EMG's earnings from continuing
# operations as the FY2006 10-K's MD&A tabulates them (2004-2006: EMG is presented as one segment only from 2006) ──
RT = {"sce": {"unit": 1, "lower_is_better": False, "values": {}, "raw": {}},
      "emg": {"unit": 1, "lower_is_better": False, "values": {}, "raw": {}},
      "revenue": {"unit": 1, "lower_is_better": False, "values": {}, "raw": {}},
      "op_margin": {"unit": 10, "lower_is_better": False, "values": {}, "raw": {}},
      "eps": {"unit": 1, "lower_is_better": False, "values": {}, "raw": {}}}


def rt_year(y, f, rev, opex, sce, rows):
    """One year's rule-T values from (prior, current) pairs in millions of dollars (operating income = revenue - expenses)."""
    oi = [rev[0] - opex[0], rev[1] - opex[1]]
    RT["revenue"]["raw"][str(y)] = {"source": SID[f], "revenue_m": rev, "rows": rows}
    RT["revenue"]["values"][str(y)] = pct(*rev)
    RT["op_margin"]["raw"][str(y)] = {"source": SID[f], "oi_m": oi, "opex_m": opex, "revenue_m": rev, "rows": rows}
    RT["op_margin"]["values"][str(y)] = bp(oi[0], rev[0], oi[1], rev[1])
    RT["sce"]["raw"][str(y)] = {"source": SID[f], "sce_m": sce, "rows": rows}
    RT["sce"]["values"][str(y)] = g2(*sce)


def plain5(f, rev_s, opex_s, sce_s):
    """A five-year table in a plain-text or preformatted filing: each snippet with its five figures (latest year first)."""
    return S(D[f], *rev_s), S(D[f], *opex_s), S(D[f], *sce_s)


# 1997 (FY2000 10-K: 2000 1999 1998 1997 1996)
r, o, s = plain5("F2000", ("Operating revenue $ 11,717 $ 9,696 $ 8,860 $ 9,235 $ 8,545", "11,717", "9,696", "8,860", "9,235", "8,545"),
                 ("Operating expenses $ 13,446 $ 7,942 $ 7,076 $ 7,200 $ 6,503", "13,446", "7,942", "7,076", "7,200", "6,503"),
                 ("Net income (loss) available for common stock $ (2,050) $ 484 $ 490 $ 576 $ 621", "(2,050)", "484", "490", "576", "621"))
rt_year(1997, "F2000", [r[4], r[3]], [o[4], o[3]], [s[4], s[3]],
        ["Operating revenue 11,717 9,696 8,860 9,235 8,545", "Operating expenses 13,446 7,942 7,076 7,200 6,503",
         "SCE: Net income (loss) available for common stock (2,050) 484 490 576 621"])
# 1998 (FY2001 10-K, exhibit 13: 2001 2000 1999 1998 1997)
_r, rr, _ = row(D["F2001"], "Operating revenue", anchor=r"^Selected Financial and Operating Data")
_o, ro, _ = row(D["F2001"], "Operating expenses", anchor=r"^Selected Financial and Operating Data")
_s, rs, _ = row(D["F2001"], r"Net income \(loss\) available for common stock", anchor=r"^Selected Financial and Operating Data")
assert len(_r) == len(_o) == len(_s) == 5
rt_year(1998, "F2001", [_r[4], _r[3]], [_o[4], _o[3]], [_s[4], _s[3]], [rr, ro, "SCE: " + rs])
# 1999 (FY2002 10-K: 2002 2001 2000 1999 1998)
r, o, s = plain5("F2002", ("Operating revenue $ 11,488 $ 11,062 $ 10,424 $ 8,932 $ 8,671", "11,488", "11,062", "10,424", "8,932", "8,671"),
                 ("Operating expenses $ 9,116 $ 5,980 $ 12,499 $ 7,359 $ 7,076", "9,116", "5,980", "12,499", "7,359", "7,076"),
                 ("Net income (loss) available for common stock $ 1,228 $ 2,386 $ (2,050) $ 484 $ 490", "1,228", "2,386", "(2,050)", "484",
                  "490"))
rt_year(1999, "F2002", [r[4], r[3]], [o[4], o[3]], [s[4], s[3]],
        ["Operating revenue 11,488 11,062 10,424 8,932 8,671", "Operating expenses 9,116 5,980 12,499 7,359 7,076",
         "SCE: Net income (loss) available for common stock 1,228 2,386 (2,050) 484 490"])
# 2000 (FY2003 10-K: 2003 2002 2001 2000 1999)
r, o, s = plain5("F2003", ("Operating revenue $ 12,135 $ 11,488 $ 11,062 $ 10,424 $ 8,932", "12,135", "11,488", "11,062", "10,424", "8,932"),
                 ("Operating expenses $ 10,344 $ 9,116 $ 5,980 $ 12,499 $ 7,359", "10,344", "9,116", "5,980", "12,499", "7,359"),
                 ("Net income (loss) available for common stock $ 922 $ 1,228 $ 2,386 $ (2,050) $ 484", "922", "1,228", "2,386", "(2,050)",
                  "484"))
rt_year(2000, "F2003", [r[4], r[3]], [o[4], o[3]], [s[4], s[3]],
        ["Operating revenue 12,135 11,488 11,062 10,424 8,932", "Operating expenses 10,344 9,116 5,980 12,499 7,359",
         "SCE: Net income (loss) available for common stock 922 1,228 2,386 (2,050) 484"])
# 2001 (FY2004 10-K: 2004 2003 2002 2001 2000)
r, o, s = plain5("F2004", ("Operating revenue $ 10,199 $ 10,732 $ 10,451 $ 10,345 $ 9,887", "10,199", "10,732", "10,451", "10,345", "9,887"),
                 ("Operating expenses $ 9,099 $ 9,277 $ 8,325 $ 5,417 $ 12,202", "9,099", "9,277", "8,325", "5,417", "12,202"),
                 ("Net income (loss) available for common stock $ 915 $ 922 $ 1,228 $ 2,386 $ (2,050)", "915", "922", "1,228", "2,386",
                  "(2,050)"))
rt_year(2001, "F2004", [r[4], r[3]], [o[4], o[3]], [s[4], s[3]],
        ["Operating revenue 10,199 10,732 10,451 10,345 9,887", "Operating expenses 9,099 9,277 8,325 5,417 12,202",
         "SCE: Net income (loss) available for common stock 915 922 1,228 2,386 (2,050)"])
# 2002 (FY2005 10-K: 2005 2004 2003 2002 2001)
r, o, s = plain5("F2005", ("Operating revenue $11,852 $10,199 $ 10,732 $10,451 $10,345", "11,852", "10,199", "10,732", "10,451", "10,345"),
                 ("Operating expenses $ 9,539 $ 9,099 $ 9,277 $ 8,325 $ 5,417", "9,539", "9,099", "9,277", "8,325", "5,417"),
                 ("Net income available for common stock $ 725 $ 915 $ 922 $ 1,228 $ 2,386", "725", "915", "922", "1,228", "2,386"))
rt_year(2002, "F2005", [r[4], r[3]], [o[4], o[3]], [s[4], s[3]],
        ["Operating revenue 11,852 10,199 10,732 10,451 10,345", "Operating expenses 9,539 9,099 9,277 8,325 5,417",
         "SCE: Net income available for common stock 725 915 922 1,228 2,386"])
# 2003-2006 (FY2006 10-K, exhibit 13: 2006 2005 2004 2003 2002)
_r, rr, _ = row(D["F2006"], "Operating revenue", anchor=r"^Selected Financial Data: 2002")
_o, ro, _ = row(D["F2006"], "Operating expenses", anchor=r"^Selected Financial Data: 2002")
_s, rs, _ = row(D["F2006"], "Net income available for common stock", anchor=r"^Selected Financial Data: 2002")
for i, y in enumerate((2006, 2005, 2004, 2003)):
    rt_year(y, "F2006", [_r[i + 1], _r[i]], [_o[i + 1], _o[i]], [_s[i + 1], _s[i]], [rr, ro, "SCE: " + rs])
# EMG: the FY2006 10-K's MD&A 'EMG Total' earnings from continuing operations (2004-2006); EMG is presented as one segment from 2006
_e, re_, _ = row(D["F2006"], "EMG Total", anchor=r"^Year Ended December 31, \| 2006 \| 2005 \| 2004")
for i, y in enumerate((2006, 2005)):
    RT["emg"]["raw"][str(y)] = {"source": F2006, "emg_m": [_e[i + 1], _e[i]], "rows": [re_]}
    RT["emg"]["values"][str(y)] = g2(_e[i + 1], _e[i])
quote(D["F2006"], "Beginning in 2006, MEHC and Edison Capital are presented on a consolidated basis as EMG.")


def rule_t(rt):
    out = {}
    for k, r in rt.items():
        v = sorted(r["values"].values())
        n = len(v)
        med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        worst, best = v[0], v[-1]
        u = r["unit"]
        rd = lambda x: int(__import__("math").floor(x / u + 0.5) * u)
        r["thresholds"] = dict(zip(("BEAR", "BASE", "BULL", "XBULL"), (rd(worst + (worst - med)), rd(worst), rd(med), rd(best))))
        out[k] = r["thresholds"]
    return out


# ── the company's core EPS (excluding discontinued operations and the items it lists as non-core), each year from the latest filing
# that prints it; basic EPS, as EIX publishes and guides it ──
CORE = {}
v = S(D["R2003"], "Edison International Core Earnings 2.39 2.02 0.37", "2.39", "2.02", "0.37")
CORE[2002] = (v[1], R2003, "Edison International Core Earnings 2.39 2.02 0.37 (2003, 2002)")
quote(D["R2003"], "Excluding this one-time 2002 gain, EIX's earnings from continuing operations in 2003 increased $124 million over 2002.")
q = quote(D["R2004"], "Excluding the non-core items, EIX's earnings were $1.91 per share for 2004 compared to $2.22 per share for 2003.")
CORE[2003] = (2.22, R2004, q)
q = quote(D["R2005"], "Core earnings per share of $3.13 in 2005 represented an increase of about 109% over prior year's core earnings of "
          "$1.50 per share.")
CORE[2004] = (1.50, R2005, q)
q = quote(D["R2006"], "Edison International's core earnings were $3.07 per share for 2006, compared to $3.13 per share for the same period "
          "last year.")
CORE[2005] = (3.13, R2006, q)
CORE[2006] = (3.07, R2006, q)
for y, (e, s_, q_) in CORE.items():
    assert ("%.2f" % e) in q_, (y, e)

# ── the history vintages ───────────────────────────────────────────────────────────────────────────────────────────────────────
WHY_SCE = "SCE’s financial viability depends upon its ability to recover its costs in a timely manner from its customers through regulated rates."
WHY_EME = ("EME has substantial interests in merchant energy power plants which are subject to market risks related to wholesale energy "
           "prices.")
WHY_HOLD = ("Edison International is a holding company and, as such, Edison International has no operations of its own.")
LISTING = "Edison International Common Stock is traded on the New York Stock Exchange under the symbol “EIX.”"


def vintage(key, kkey, sid, fy, years5, core, prev, eps_sources_extra, carried):
    """One 10-K vintage: its five-year selected data, statement of income, statement of cash flows and Items 1 and 1A."""
    p, k = D[key], D[kkey]
    sel = r"^Selected Financial Data: " + str(fy - 4)
    rev, rrev, _ = row(p, "Operating revenue", anchor=sel)
    sh, rsh, _ = row(p, r"Weighted-average shares of common stock outstanding \(in millions\)", anchor=sel)
    cont, rcont, _ = row(p, "Continuing operations", anchor=sel)
    assert len(rev) == len(sh) == len(cont) == 5
    yrs = list(range(fy, fy - 5, -1))
    stmt = r"^Consolidated Statements of Income"
    oi, roi, _ = row(p, "Operating income", anchor=stmt)
    trev, rtrev, _ = row(p, "Total operating revenue", anchor=stmt)
    pti, rpti, _ = row(p, "Income from continuing operations before tax and minority interest", anchor=stmt)
    tax, rtax, _ = row(p, r"Income tax expense( \(benefit\))?", anchor=stmt)
    eu, reu, _ = row(p, "Electric utility", anchor=stmt)
    nu, rnu, _ = row(p, "Nonutility power generation", anchor=stmt)
    fs, rfs, _ = row(p, "Financial services and other", anchor=stmt)
    ocf, rocf, _ = row(p, "Net cash provided by operating activities", anchor=r"^Consolidated Statements of Cash Flows")
    capex, rcapex, _ = row(p, "Capital expenditures", anchor=r"^Consolidated Statements of Cash Flows")
    divp, rdivp, _ = row(p, "Dividends paid", anchor=r"^Consolidated Statements of Cash Flows")
    shp, rshp, _ = row(p, "Shares purchased for stock-based compensation", anchor=r"^Consolidated Statements of Cash Flows")
    assert trev[0] == rev[0], (fy, "the statement's revenue equals the selected data's")
    for s_ in (WHY_HOLD, WHY_SCE, WHY_EME):
        quote(k, s_)
    quote(k, LISTING)
    assert "cyclical" not in text(k)[0].lower() and "cyclical" not in text(p)[0].lower(), (fy, "a 10-K that says cyclical")
    eps_n = {str(y): core[y][0] for y in sorted(core)}
    eps_s = {str(y): core[y][1] for y in sorted(core)}
    gaap = dict(carried["eps_gaap"])
    revs = dict(carried["revenue"])
    shs = dict(carried["shares"])
    rev_s = dict(carried["revenue_sources"])
    for i, y in enumerate(yrs):
        if str(y) in eps_n:
            gaap[str(y)] = cont[i]
            revs[str(y)] = round(rev[i] / 1000, 4)
            shs[str(y)] = sh[i]
            rev_s[str(y)] = sid
    keep = sorted(eps_n)
    v = {"published": SOURCES[sid]["published"], "sources": [sid] + sorted({s_ for s_ in eps_s.values() if s_ != sid}, key=lambda x: int(x[2:])),
         "company": "Edison International", "exchange": "NYSE", "symbol": "EIX",
         "business_line": ("the holding company of Southern California Edison (a regulated electric utility) and Edison Mission Group "
                           "(competitive power generation through Edison Mission Energy, and Edison Capital's infrastructure and energy "
                           "investments)"),
         "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {y: f"{y}-12-31" for y in keep},
         "eps_normalized": eps_n, "eps_gaap": {y: gaap[y] for y in keep}, "eps_sources": eps_s,
         "eps_first_excluded": FIRST_EXCLUDED,
         "revenue_usd_b": {y: revs[y] for y in keep}, "revenue_sources": {y: rev_s[y] for y in keep},
         "diluted_shares_m": {y: shs[y] for y in keep}, "shares_sources": {y: rev_s[y] for y in keep},
         "shares_note": ("weighted-average shares of common stock outstanding, millions (the five-year selected data; basic, the count "
                         "under EIX's basic and core EPS)"),
         "normalization": ("basic EPS, as Edison International publishes and guides it, at the company's core EPS (earnings excluding "
                           "discontinued operations and the items it lists as non-core) where a filing prints the year, each year from "
                           "the latest filing that prints it (the ACN rule): core earnings keep the recurring SFAS No. 133 marks, so they "
                           "exclude only one-offs; GAAP basic EPS from continuing operations otherwise"),
         "pe_window_start": "2002-01-01",
         "prev_fy_op_margin": mg(oi[0], trev[0]),
         "prev_fy_op_margin_note": f"FY{fy % 100:02d} operating income ${oi[0]:,.0f}M / total operating revenue ${trev[0]:,.0f}M (the statement of income)",
         "check_pretax_margin": mg(pti[0], trev[0]),
         "check_pretax_note": (f"FY{fy % 100:02d} income from continuing operations before tax and minority interest ${pti[0]:,.0f}M / "
                               f"revenue ${trev[0]:,.0f}M"),
         "tax_rate": round(tax[0] / pti[0], 4),
         "tax_note": f"FY{fy % 100:02d} income tax expense ${tax[0]:,.0f}M / pre-tax income ${pti[0]:,.0f}M",
         "prev_fy_sales_growth": round((trev[0] / trev[1] - 1) * 100, 1),
         "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((ocf[0] + capex[0]) / 1000, 2),
         "fcf_note": (f"net cash provided by operating activities ${ocf[0]:,.0f}M less capital expenditures ${-capex[0]:,.0f}M "
                      "(consolidated: SCE's utility investment above all)"),
         "cash_return_text": (f"dividends paid ${-divp[0]:,.0f}M in {fy}; shares purchased for stock-based compensation ${-shp[0]:,.0f}M, "
                              "no repurchase program (the statement of cash flows)"),
         "groups": [["Electric utility (SCE)", round(eu[0] / 1000, 3), round((eu[0] / eu[1] - 1) * 100, 1)],
                    ["Nonutility power generation (EMG)", round(nu[0] / 1000, 3), round((nu[0] / nu[1] - 1) * 100, 1)],
                    ["Financial services and other", round(fs[0] / 1000, 3), round((fs[0] / fs[1] - 1) * 100, 1)]],
         "groups_basis": f"FY{fy % 100:02d} operating revenue by line (the statement of income)",
         "margin_signal_name": "EPS growth (core)",
         "kind": "DURABLE",
         "kind_text": "An electric utility holding company with a competitive generation business",
         "why": (f"'{WHY_HOLD}' '{WHY_SCE}' '{WHY_EME}' (the FY{fy} 10-K's own words; no Edison International 10-K of "
                 f"FY2006{'' if fy == 2006 else f'-FY{fy}'} "
                 "uses the word cyclical, so DURABLE, the MU rule)"),
         "rows": [rrev, rcont, rsh, roi, rtrev, rpti, rtax, reu, rnu, rfs, rocf, rcapex, rdivp, rshp]}
    return v, {"eps_gaap": gaap, "revenue": revs, "shares": shs, "revenue_sources": rev_s}


FIRST_EXCLUDED = {}
_l = S(D["F2004"], "Continuing operations $ 0.69 $ 2.01 $ 3.24 $ 7.31 $ (5.96)", "0.69", "2.01", "3.24", "7.31", "(5.96)")
FIRST_EXCLUDED["2000"] = (f"a loss: $({-_l[4]:.2f}) a basic share from continuing operations (the FY2004 10-K, the latest filing that "
                          "reports the year; the California energy crisis write-off of SCE's regulatory assets), so it takes the years "
                          "before it (the MU and NEM rule)")
_c = S(D["F2005"], "Continuing operations $ 3.38 $ 0.69 $ 2.01 $ 3.24 $ 7.31", "3.38", "0.69", "2.01", "3.24", "7.31")
q01 = quote(D["F2001"], "SCE’s 2001 earnings of $7.32 included a $6.07 per share net benefit to reflect the impact of the three procurement "
            "and generation-related adjustments")
FIRST_EXCLUDED["2001"] = (f"the mirror of the AAPL FY2002 test: ${_c[4]:.2f} a basic share from continuing operations (the FY2005 10-K, "
                          "the latest filing that reports the year), of which SCE's listed one-off benefits are $6.07 ('" + q01 +
                          "', the FY2001 10-K: the PROACT regulatory asset reestablished, previously written-off assets recovered, "
                          f"less the year's undercollected transition costs), more than the ${_c[4] - 6.07:.2f} without them; no filing "
                          "prints the year's EPS excluding only them, so the year is excluded and, not being the latest, the history and "
                          "the P/E window start after it, with FY2002 (2002-01-01; the ACN FY02 and AVGO FY2018 rule)")

V = []
core06 = {y: CORE[y] for y in range(2002, 2007)}
v06, carry = vintage("F2006", "F2006k", F2006, 2006, None, core06, None, None,
                     {"eps_gaap": {}, "revenue": {}, "shares": {}, "revenue_sources": {}})
V.append(v06)

# ── the earnings releases (the prints) ───────────────────────────────────────────────────────────────────────────────────────
PRINTS = []
REL = [("EI14", "0001193125-07-176612", "Q2 2007", 2007, 2, "Aug 9", "Q3 print (early November)"),
       ("EI15", "0001193125-07-233257", "Q3 2007", 2007, 3, "Nov 2", "Q4 print (late February)"),
       ("EI16", "0001193125-08-039567", "Q4 2007", 2007, 4, "Feb 27", "Q1 print (early May)"),
       ("EI17", "0001193125-08-106987", "Q1 2008", 2008, 1, "May 8", "Q2 print (early August)"),
       ("EI18", "0001193125-08-171098", "Q2 2008", 2008, 2, "Aug 8", "Q3 print (early November)"),
       ("EI19", "0001193125-08-229033", "Q3 2008", 2008, 3, "Nov 7", "Q4 print (late February or early March)"),
       ("EI20", "0001193125-09-041860", "Q4 2008", 2008, 4, "Mar 2", "Q1 print (early May)"),
       ("EI21", "0001193125-09-104326", "Q1 2009", 2009, 1, "May 8", "Q2 print (early August)"),
       ("EI22", "0001193125-09-168209", "Q2 2009", 2009, 2, "Aug 7", "Q3 print (early November)"),
       ("EI23", "0001193125-09-226630", "Q3 2009", 2009, 3, "Nov 6", "Q4 print (late February or early March)")]
SEG_SCE, SEG_EMG = r"(SCE|Southern California Edison Company)", r"(EMG|Edison Mission Group)"
for sid, acc, qtr, fy, qn, rel, nxt in REL:
    src(sid, acc, f"Edison International {qtr} results (8-K exhibit 99.1)", f"the {qtr} print and its EPS outlook")
    p = path(acc, "EX-99.1__dex991.rows.txt")
    stmt = r"^Consolidated Statements of Income"
    rev, rrev, _ = row(p, "Total operating revenue", anchor=stmt)
    oi, roi, _ = row(p, r"Operating income( \(loss\))?", anchor=stmt)
    pti, rpti, _ = row(p, r"Income( \(loss\))? from continuing operations before (tax and minority interest|income taxes)", anchor=stmt)
    sh, rsh, _ = row(p, r"Weighted-average shares( of common stock outstanding)?, including effect of dilutive securities", anchor=stmt)
    dv, rdv, _ = row(p, "Dividends declared per common share", anchor=stmt)
    eg, reg, _ = row(p, "Total", anchor=stmt, after=r"^Basic earnings")
    ce, rce, _ = row(p, r"EIX core earnings( per share)?")
    cm, rcm, kcm = row(p, r"EIX core earnings", minval=20)
    sce, rsce = before(p, kcm, SEG_SCE)
    emg, remg = before(p, kcm, SEG_EMG)
    cash, rcash, _ = row(p, "Cash and equivalents", anchor=r"^Consolidated Balance Sheets")
    gm, rgm, kgm = row(p, r"EIX (GAAP earnings|earnings|income)( \(loss\))? from continuing operations",
                       anchor=r"^Earnings \(Loss\) \(in millions\)")   # the GAAP table (display; the sensitivity of the segment basis)
    sce_g, rsce_g = before(p, kgm, SEG_SCE)
    emg_g, remg_g = before(p, kgm, SEG_EMG)
    assert kgm < kcm, (qtr, "the GAAP table precedes the core reconciliation")
    pub_day, when = SOURCES[sid]["published"], SOURCES[sid]["filed"]
    raw = {"rev_m": rev[0], "rev_prior_m": rev[1], "oi_m": oi[0], "oi_prior_m": oi[1], "pti_m": pti[0], "pti_prior_m": pti[1],
           "sce_m": sce[0], "sce_prior_m": sce[1], "emg_m": emg[0], "emg_prior_m": emg[1], "eps_q": ce[0], "eps_q_prior": ce[1],
           "eps_gaap_q": eg[0], "eps_gaap_q_prior": eg[1], "dil_sh_m": sh[0], "dividend_q": dv[0]}
    opm, opm0 = mg(oi[0], rev[0]), mg(oi[1], rev[1])
    ptm, ptm0 = mg(pti[0], rev[0]), mg(pti[1], rev[1])
    usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
    m = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"
    PRINTS.append({
        "quarter": qtr, "fy": fy, "q": qn, "published": pub_day, "source": sid, "release": rel, "release_time": when,
        "raw": raw, "rows": {"revenues": rrev, "operating_income": roi, "pretax": rpti, "shares": rsh, "dividend": rdv,
                             "eps_gaap": reg, "eps_core": rce, "core_total": rcm, "sce": rsce, "emg": remg, "cash": rcash,
                             "gaap_total": rgm, "sce_gaap": rsce_g, "emg_gaap": remg_g},
        "sales_b": round(rev[0] / 1000, 3), "sales_pct": g1(rev[1], rev[0]),
        "sce_pct": g1(sce[1], sce[0]), "emg_pct": g1(emg[1], emg[0]),
        "opm": opm, "opm_bp": round((opm - opm0) * 100, 1), "ptm": ptm, "ptm_bp": round((ptm - ptm0) * 100, 1),
        "eps_q": ce[0], "eps_q_prior": ce[1], "eps_pct": g1(ce[1], ce[0]), "diluted_shares_m": sh[0],
        "sales_note": f"total operating revenue {m(rev[0])} vs {m(rev[1])} a year earlier",
        "sce_note": f"SCE core earnings {m(sce[0])} vs {m(sce[1])}",
        "emg_note": f"EMG core earnings {m(emg[0])} vs {m(emg[1])}",
        "margin_note": (f"operating income {m(oi[0])}, income from continuing operations before income taxes {m(pti[0])}"),
        "eps_note": f"core {usd(ce[0])} vs {usd(ce[1])} (GAAP basic {usd(eg[0])} vs {usd(eg[1])})",
        "cash_note": f"cash and equivalents {m(cash[0])} at the quarter's end (consolidated)",
        "next_print": nxt, "source_title": f"Edison International {qtr} results (8-K exhibit 99.1)"})

# the FY2007 and FY2008 vintages
v07, carry = vintage("F2007", "F2007k", F2007, 2007, None,
                     {2002: CORE[2002], 2003: CORE[2003], 2004: CORE[2004], 2005: CORE[2005],
                      2006: (3.07, "EI16", ""), 2007: (3.69, "EI16", "")}, None, None, carry)
_q = row(path("0001193125-08-039567", "EX-99.1__dex991.rows.txt"), "EIX core earnings per share", minval=3)
assert _q[0][:2] == [3.69, 3.07], _q
v07["eps_gaap"]["2002"] = v06["eps_gaap"]["2002"]
v07["revenue_usd_b"]["2002"] = v06["revenue_usd_b"]["2002"]
v07["diluted_shares_m"]["2002"] = v06["diluted_shares_m"]["2002"]
v07["revenue_sources"]["2002"] = v07["shares_sources"]["2002"] = F2006
v07["sources"] = sorted(set(v07["sources"]) | {F2006}, key=lambda x: int(x[2:]))
V.append(v07)
_q8 = row(path("0001193125-09-041860", "EX-99.1__dex991.rows.txt"), "EIX core earnings",
          anchor=r"^Full-Year Reconciliation of Core Earnings Per Share")
assert _q8[0][:2] == [3.84, 3.69], _q8
v08, carry = vintage("F2008", "F2008k", F2008, 2008, None,
                     {2002: CORE[2002], 2003: CORE[2003], 2004: CORE[2004], 2005: CORE[2005], 2006: (3.07, "EI16", ""),
                      2007: (3.69, "EI20", ""), 2008: (3.84, "EI20", "")}, None, None, carry)
for y, s_ in (("2002", F2006), ("2003", F2007)):
    v08["eps_gaap"][y] = (v06 if y == "2002" else v07)["eps_gaap"][y]
    v08["revenue_usd_b"][y] = (v06 if y == "2002" else v07)["revenue_usd_b"][y]
    v08["diluted_shares_m"][y] = (v06 if y == "2002" else v07)["diluted_shares_m"][y]
    v08["revenue_sources"][y] = v08["shares_sources"][y] = s_
v08["sources"] = sorted(set(v08["sources"]) | {F2006, F2007}, key=lambda x: int(x[2:]))
V.append(v08)
for v in V:
    for d in ("eps_gaap", "revenue_usd_b", "diluted_shares_m", "revenue_sources", "shares_sources"):
        v[d] = dict(sorted(v[d].items()))

# EPS rule T on the FY2006 history (the vintage public on 2008-01-04): the changes between its consecutive years
for y in range(2003, 2007):
    a, b = v06["eps_normalized"][str(y - 1)], v06["eps_normalized"][str(y)]
    RT["eps"]["raw"][str(y)] = {"source": v06["eps_sources"][str(y)], "eps": [a, b], "rows": [CORE[y - 1][2], CORE[y][2]]}
    RT["eps"]["values"][str(y)] = g2(a, b)

# ── EPS guides: core EPS ranges (the history's measure); the GAAP ranges are shown only ──
G, DG = [], []


def guide(fy, sid, doc, rng, q_, gaap=None, gq=None):
    G.append({"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "eps_guide": rng, "quote": q_})
    if gaap:
        DG.append({"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "eps_guide": gaap, "quote": gq,
                   "basis_note": "GAAP basic EPS, with the non-core items"})


def rp(sid):
    return path(next(a for s_, a, *_ in REL if s_ == sid), "EX-99.1__dex991.rows.txt")


guide(2007, "EI14", "Q2 2007 release", [3.24, 3.59],
      quote(rp("EI14"), "2007 total earnings guidance is increased to $2.90 – $3.25 per share, and 2007 core earnings guidance1 is "
            "increased to $3.24 – $3.59 per share."), [2.90, 3.25], "2007 total earnings guidance is increased to $2.90 – $3.25 per share")
guide(2007, "EI15", "Q3 2007 release", [3.24, 3.59],
      quote(rp("EI15"), "The company now expects earnings to be at the high end of its guidance range of $3.24 to $3.59 for core earnings "
            "per share and $2.90 to $3.25 for reported earnings per share."), [2.90, 3.25], "$2.90 to $3.25 for reported earnings per share")
guide(2008, "EI16", "Q4 2007 release", [3.61, 4.01],
      quote(rp("EI16"), "The company announced 2008 earnings guidance of $3.61 - $4.01 per share for GAAP earnings and core earnings."),
      [3.61, 4.01], "The company announced 2008 earnings guidance of $3.61 - $4.01 per share for GAAP earnings and core earnings.")
guide(2008, "EI17", "Q1 2008 release", [3.61, 4.01],
      quote(rp("EI17"), "The current outlook for Edison International 2008 core earnings is around the high end of its guidance range of "
            "$3.61 - $4.01 per share."))
guide(2008, "EI18", "Q2 2008 release", [3.61, 4.01],
      quote(rp("EI18"), "Edison International’s 2008 core EPS guidance range of $3.61 to $4.01 per share is reaffirmed."))
guide(2008, "EI19", "Q3 2008 release", [3.61, 4.01],
      quote(rp("EI19"), "Edison International’s 2008 core EPS guidance range of $3.61 to $4.01 per share is reaffirmed, with results now "
            "expected to be near the middle of the range versus the high-end of the range."), [3.46, 4.01 - 0.15],
      quote(rp("EI19"), "Total GAAP earnings | $3.61 – 4.01 | $3.46 – 3.86"))
DG[-1]["eps_guide"] = [3.46, 3.86]
quote(rp("EI20"), "Edison International will provide 2009 earnings guidance after Southern California Edison Company has received a "
      "California Public Utilities Commission (CPUC) decision on its 2009 General Rate Case.")
P0316 = path("0001193125-09-055573", "EX-99.1__dex991.rows.txt")
src("EI24", "0001193125-09-055573", "Edison International 8-K: investor presentation with 2009 earnings guidance (Item 7.01, exhibit 99.1)",
    "the first FY2009 EPS guidance (core and GAAP $2.90-3.20)")
_g = quote(P0316, "2009 Guidance as of March 16, 2009 Low Midpoint High EIX core earnings per share $2.90 $3.05 $3.20")
_gg = quote(P0316, "EIX GAAP earnings per share $2.90 $3.05 $3.20")
quote(path("0001193125-09-055573", "8-K__d8k.rows.txt"), "The presentation contains 2009 earnings guidance.")
guide(2009, "EI24", "8-K of 2009-03-16", [2.90, 3.20], _g, [2.90, 3.20], _gg)
guide(2009, "EI21", "Q1 2009 release", [2.90, 3.20],
      quote(rp("EI21"), "Previously announced core earnings guidance of $2.90 - $3.20 per share is reaffirmed."), [1.98, 2.51],
      quote(rp("EI21"), "EIX GAAP earnings | 2.90 - $ 3.20 | 1.98 - $ 2.51"))
guide(2009, "EI22", "Q2 2009 release", [2.90, 3.20],
      quote(rp("EI22"), "Previously announced core earnings guidance of $2.90—$3.20 per share is reaffirmed."), [2.18, 2.48],
      quote(rp("EI22"), "EIX GAAP earnings | $ 1.98 - $ 2.51 | $ 2.18 - $ 2.48"))
guide(2009, "EI23", "Q3 2009 release", [2.95, 3.15],
      quote(rp("EI23"), "The company narrowed its 2009 earnings guidance range to $2.23 to $2.43 per share on a GAAP basis and $2.95 to "
            "$3.15 per share on a core basis."), [2.23, 2.43],
      "The company narrowed its 2009 earnings guidance range to $2.23 to $2.43 per share on a GAAP basis")

# ── dividends: each print's 'Dividends declared per common share' for the quarter ──
DIV = [{"published": p["published"], "quarterly": p["raw"]["dividend_q"], "source": p["source"],
        "note": f"${p['raw']['dividend_q']:.3f} a quarter, ${p['raw']['dividend_q'] * 4:.2f} a year: the {p['quarter']} release's "
                f"'Dividends declared per common share' for the quarter".replace(".300 a", ".30 a").replace(".290 a", ".29 a")
                .replace(".310 a", ".31 a")} for p in PRINTS]

facts = {
    "_doc": ("Point-in-time fact sheet for EIX retrospectives (retro/build_eix.py): Edison International (NYSE: EIX). Generated by "
             "retro/generators/eix/gen_eix.py (2008-2009) from the company's filings; do not edit by hand. Every value carries its source "
             "and the source's publication date (EDGAR's acceptance time, ET)."),
    "ticker": "EIX",
    "sources": SOURCES,
    "history_vintages": V,
    "prints": PRINTS,
    "guides": [],
    "eps_guides": G,
    "display_guides": DG,
    "dividends": DIV,
    "events": [],
    "company_names": [],
    "listings": [{"symbol": "EIX", "exchange": "NYSE", "published": SOURCES[F2006]["published"], "effective": SOURCES[F2006]["published"],
                  "source": F2006, "note": LISTING + " (the FY2006 10-K)"}],
    "rule_t": {},
    "price_basis": ("Yahoo EIX, adjusted for its one factor, the 2:1 split of 1993-06-22, which precedes the P/E window (2002-01-01 on): "
                    "the close is the price as traded"),
    "distributions": [],
}
th = rule_t(RT)
facts["rule_t"] = RT
for k, t in th.items():
    print(k, t, RT[k]["values"])
out = A.out or os.path.join(REPO, "retro", "facts", "EIX.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_eix.json")
with open(ck, "w", encoding="utf-8") as fh:
    ckl = {}
    for p, ss in CHECK.items():      # a preformatted HTML filing is checked against its converted rows (html2rows' text)
        q_ = p[:-4] + ".rows.txt" if p.endswith(".htm") and os.path.exists(p[:-4] + ".rows.txt") else p
        ckl.setdefault(q_, []).extend(ss)
    json.dump(ckl, fh, ensure_ascii=False, indent=1)
print(f"wrote {out}: {len(SOURCES)} sources, {len(V)} vintages, {len(PRINTS)} prints, {len(G)} guides, {len(DG)} display guides; "
      f"checklist {ck} ({sum(len(s) for s in CHECK.values())} strings)")
