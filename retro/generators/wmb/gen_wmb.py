#!/usr/bin/env python3
"""Generate retro/facts/WMB.json (2008-2009) from The Williams Companies, Inc.'s own filings (edgar.py's converted documents).

Every raw figure is read from its own filing: in the HTML filings (FY2003 10-K on) from its labelled row of a named table (the row
text is kept in the fact and written to the verbatim checklist); in the plain-text filings (FY1998-FY2002 10-Ks and 10-K/As) it is
typed once with the snippet of the filing that holds it, and the script asserts the snippet is there (whitespace, table rules, '|',
'$' and dot leaders flattened on both sides) and that the typed figures are consecutive numbers in it. Every rate, margin, change and
rule-T value is computed, never typed; every quoted sentence is asserted present in its own filing word for word and written to the
verbatim checklist (retro/tools/verbatim.py). Only filings accepted on or before 2009-12-31 are read. The downloads (keep them outside
the repo, e.g. in the session scratchpad):

    python3 retro/tools/edgar.py index 107263 <dir>
    python3 retro/tools/edgar.py fetch 107263 <dir> --from 1998-01-01 --to 2006-12-31 --forms 10-K 10-K405 10-K/A 10-K405/A
    python3 retro/tools/edgar.py fetch 107263 <dir> --from 2007-01-01 --to 2010-02-01 --forms 8-K 8-K/A 10-K 10-K/A 10-Q
    python3 retro/tools/edgar.py fetch 107263 <dir> --acc 0000950134-04-002270 0000950134-05-003567 0000950134-06-003895

    python3 -I retro/generators/wmb/gen_wmb.py --filings <dir> [--out retro/facts/WMB.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_wmb.json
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
CIK = 107263
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("WMB")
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
    s = re.sub(r"(?i)</?(S|C|TABLE|CAPTION|PAGE)>", " ", s)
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
    assert re.sub(r"\s+", " ", s) in text(p)[0], (p, s[:120])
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
    """A converted row's cells; html2rows splits '($0.10)' into '($ | 0.10)' in some releases, which is joined back."""
    line = re.sub(r"\(\$ \| ([\d.,]+)\)", r"(\1)", line)
    return [c.strip() for c in line.split("|")]


def row(p, label, anchor=None, after=None, n=None, start=0):
    """The first row of a converted HTML filing whose label matches `label` (a regex on the first cell), at or after the first line
    matching `anchor` (and then `after`), whose other cells are numbers; returns (numbers, the row's text). The row goes to the
    checklist."""
    lines = text(p)[2]
    i = start
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(lines)) if re.search(a, lines[k]))
    for k in range(i, len(lines)):
        cells = cells_of(lines[k])
        if re.fullmatch(label, cells[0]) and len(cells) > 1 and all(NUMCELL.match(c) for c in cells[1:] if c):
            vals = [num(c.rstrip("*")) for c in cells[1:] if c]
            if n is None or len(vals) == n:
                CHECK.setdefault(p, []).append(lines[k])
                return vals, lines[k]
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
    if date_only:                      # before 2002 EDGAR records the filing date only
        day, when = ROWS[acc][0], f"filed {ROWS[acc][0]} (EDGAR gives the filing date only)"
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 2)
pct1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
g1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)   # over a loss's |value| (CAT)
g2 = lambda a, b: round((b / a - 1) * 100 + 0.0, 2) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 2)
bp = lambda x0, r0, x1, r1: round((x1 / r1 - x0 / r0) * 10000 + 0.0, 1)

# ── sources: the decade's 10-Ks (rule T), the history vintages ───────────────────────────────────────────────────────────────────
F1998 = src("WB1", "0000950134-99-002181", "Williams FY1998 10-K405", "rule T: 1997 against 1996 (statement of income; the Energy "
            "Services business units' segment profit)", True)
F1999A = src("WB2", "0000950134-00-005174", "Williams FY1999 10-K405/A (Amendment No. 1, with restated financial statements)",
             "rule T: 1998 against 1997 (statement of income; segment profit)", True)
F2000 = src("WB3", "0000950134-01-002063", "Williams FY2000 10-K405", "rule T: 1999 against 1998 (statement of income; segment profit)",
            True)
F2001A = src("WB4", "0000950134-02-006265", "Williams FY2001 10-K/A (Amendment No. 1)", "rule T: 2000 against 1999 (statement of "
             "operations; segment profit)")
F2002 = src("WB5", "0000950134-03-004171", "Williams FY2002 10-K", "rule T: 2001 against 2000 (statement of operations; segment "
            "profit)")
F2003 = src("WB6", "0000950134-04-003499", "Williams FY2003 10-K", "rule T: 2002 against 2001 (statement of operations; segment profit)")
F2004 = src("WB7", "0000950134-05-004772", "Williams FY2004 10-K", "rule T: 2003 against 2002 (statement of operations; segment profit)")
F2005 = src("WB8", "0000950134-06-004636", "Williams FY2005 10-K", "rule T: 2004 against 2003 (statement of operations; segment profit)")
F2006 = src("WB9", "0000950134-07-004337", "Williams FY2006 10-K", "the 'why' of the history vintage that recasts it (Items 1 and 1A)")
V2007R = src("WB10", "0000950134-07-021231", "Williams 8-K: Items 6, 7 and 8 of the FY2006 10-K revised for the power business as "
             "discontinued operations (Item 8.01)", "history vintage FY2006 (recast); rule T: 2005 and 2006 against the year before")
F2007 = src("WB11", "0000950134-08-003448", "Williams FY2007 10-K", "history vintage FY2007; the 'why'")
F2008 = src("WB12", "0000950134-09-003632", "Williams FY2008 10-K", "history vintage FY2008; the 'why'")
V2009A = src("WB13", "0000950137-09-004132", "Williams 8-K: Items 6, 7 and 8 of the FY2008 10-K revised for SFAS No. 160 (Item 8.01)",
             "history vintage FY2008 (recast for SFAS No. 160)")
V2009B = src("WB14", "0000950123-09-038414", "Williams 8-K: Items 6, 7 and 8 of the FY2008 10-K revised for certain Venezuela "
             "operations as discontinued operations (Item 8.01)", "history vintage FY2008 (recast for the Venezuela operations)")
Q404 = src("WB15", "0000950134-05-003567", "Williams fourth-quarter and year-end 2004 results (8-K exhibit 99.1)",
           "the company's recurring EPS for 2003 and 2004 (a loss for 2003)")
Q405 = src("WB16", "0000950134-06-003895", "Williams fourth-quarter and year-end 2005 results (8-K exhibit 99.1)",
           "the 2004 nonrecurring items (the reconciliation of income from continuing operations to recurring earnings)")
D = {k: path(a, p) for k, a, p in [
    ("F1998", "0000950134-99-002181", "10-K405__1"), ("F1999A", "0000950134-00-005174", "10-K405_A__0001.txt"),
    ("F2000", "0000950134-01-002063", "10-K405__d84653e10-k405.txt"), ("F2001A", "0000950134-02-006265", "10-K_A__d97289ae10vkza.txt"),
    ("F2002", "0000950134-03-004171", "10-K__d03793e10vk.txt"), ("F2003", "0000950134-04-003499", "10-K__d12870e10vk.rows.txt"),
    ("F2004", "0000950134-05-004772", "10-K__d22803e10vk.rows.txt"), ("F2005", "0000950134-06-004636", "10-K__d33568e10vk.rows.txt"),
    ("F2006", "0000950134-07-004337", "10-K__d43810e10vk.rows.txt"), ("V2007R", "0000950134-07-021231", "EX-99.1__*.rows.txt"),
    ("F2007", "0000950134-08-003448", "10-K__d54039e10vk.rows.txt"), ("F2008", "0000950134-09-003632", "10-K__d66296e10vk.rows.txt"),
    ("V2009A", "0000950137-09-004132", "EX-99.1__*.rows.txt"), ("V2009B", "0000950123-09-038414", "EX-99.1__*.rows.txt"),
    ("Q404", "0000950134-05-003567", "EX-99.1__*.rows.txt"), ("Q405", "0000950134-06-003895", "EX-99.1__*.rows.txt")]}
SID = {"F1998": F1998, "F1999A": F1999A, "F2000": F2000, "F2001A": F2001A, "F2002": F2002, "F2003": F2003, "F2004": F2004,
       "F2005": F2005, "F2006": F2006, "V2007R": V2007R, "F2007": F2007, "F2008": F2008, "V2009A": V2009A, "V2009B": V2009B}
# the 10-K/As of FY2003 (2004-10-18, Item 9A) and FY2004 (2005-03-29, Exhibit 23.1) restate no statement; the FY1999 10-K405/A
# (2000-06-21) and the FY2001 10-K/A (2002-05-28) re-file the financial statements, so they are the latest filings for their years
quote(path("0000950134-04-015123", "10-K_A__d19173e10vkza.rows.txt"), "This Amendment No. 1 on Form 10-K/A is being filed as an "
      "amendment to our Annual Report on Form 10-K for the fiscal year ended December 31, 2003 to revise Part II. Item 9A contained in "
      "the original Form 10-K.")
assert "(Exhibit 23.1) contained in the original Form 10-K." in text(path("0000950134-05-006255", "10-K_A__d22803ae10vkza.txt"))[0]

# ── rule T over 1997-2006 (the decade of the vintage public on 2008-01-04, the 8-K of 2007-10-12): each change from the latest 10-K,
# 10-K/A or that vintage published by then whose statement (or segment table) tabulates both years, as tabulated (seams in, as
# published: Williams Communications discontinued from the FY2000 10-K, EITF 02-3 and the 2003 gross energy trading revenues, the
# power business discontinued in the 2007 recast); segment profit for Exploration & Production and Midstream Gas & Liquids, the
# FY2006 10-K's two largest segments by segment profit ──
RT = {"mid": {"unit": 1, "lower_is_better": False, "values": {}, "raw": {}},
      "ep": {"unit": 1, "lower_is_better": False, "values": {}, "raw": {}},
      "revenue": {"unit": 1, "lower_is_better": False, "values": {}, "raw": {}},
      "op_margin": {"unit": 10, "lower_is_better": False, "values": {}, "raw": {}},
      "pretax_margin": {"unit": 10, "lower_is_better": False, "values": {}, "raw": {}}}


def rt_year(y, f, rev, oi, pti, ep, mid, rows):
    """One year's rule-T values from (prior, current) pairs in millions of dollars."""
    RT["revenue"]["raw"][str(y)] = {"source": SID[f], "revenue_m": rev, "rows": rows}
    RT["revenue"]["values"][str(y)] = pct(*rev)
    RT["op_margin"]["raw"][str(y)] = {"source": SID[f], "oi_m": oi, "revenue_m": rev, "rows": rows}
    RT["op_margin"]["values"][str(y)] = bp(oi[0], rev[0], oi[1], rev[1])
    RT["pretax_margin"]["raw"][str(y)] = {"source": SID[f], "pti_m": pti, "revenue_m": rev, "rows": rows}
    RT["pretax_margin"]["values"][str(y)] = bp(pti[0], rev[0], pti[1], rev[1])
    RT["ep"]["raw"][str(y)] = {"source": SID[f], "ep_m": ep, "rows": rows}
    RT["ep"]["values"][str(y)] = g2(*ep)
    RT["mid"]["raw"][str(y)] = {"source": SID[f], "mid_m": mid, "rows": rows}
    RT["mid"]["values"][str(y)] = g2(*mid)


def plain(y, f, snips):
    """A plain-text filing's year: each snippet with its (prior, current) figures, in the order revenues, operating income, pre-tax
    income, E&P segment profit, Midstream segment profit."""
    vals = []
    for s, toks, ci, pi in snips:
        v = S(D[f], s, *toks)
        vals.append([v[pi], v[ci]])
    rt_year(y, f, *vals, [flat(s) for s, _, _, _ in snips])


# 1997 (FY1998 10-K405: columns 1998, 1997, 1996; segment table by year, the fifth column segment profit)
plain(1997, "F1998", [
    ("Total revenues..................................... 7,658.3 8,249.5 6,849.0", ("7,658.3", "8,249.5", "6,849.0"), 1, 2),
    ("Total operating income............................. 725.2 1,039.7 1,103.4", ("725.2", "1,039.7", "1,103.4"), 1, 2),
    ("Income from continuing operations before extraordinary loss and income taxes.......................................... 257.0 "
     "704.9 758.4", ("257.0", "704.9", "758.4"), 1, 2),
    ("Exploration & Production..... 3.6 126.5 -- 130.1 30.3 367.2 -- 63.3 Midstream Gas & Liquids...... 929.1 100.5 -- 1,029.6 282.3",
     ("3.6", "126.5", "--", "130.1", "30.3"), 4, 4),
    ("Midstream Gas & Liquids...... 929.1 100.5 -- 1,029.6 282.3", ("929.1", "100.5", "--", "1,029.6", "282.3"), 4, 4)])
# the 1996 segment profits (the same table's 1996 block) replace the prior figures just stored
_e96 = S(D["F1998"], "Exploration & Production..... 25.3 57.1 -- 82.4 2.8 256.8 -- 30.3", "25.3", "57.1", "--", "82.4", "2.8")
_m96 = S(D["F1998"], "Midstream Gas & Liquids...... 817.8 90.3 .1 908.2 322.0 2,974.6 47.4 245.2", "817.8", "90.3", ".1", "908.2", "322.0")
RT["ep"]["raw"]["1997"]["ep_m"] = [_e96[4], 30.3]
RT["ep"]["values"]["1997"] = g2(_e96[4], 30.3)
RT["mid"]["raw"]["1997"]["mid_m"] = [_m96[4], 282.3]
RT["mid"]["values"]["1997"] = g2(_m96[4], 282.3)
RT["ep"]["raw"]["1997"]["rows"] = RT["mid"]["raw"]["1997"]["rows"] = RT["revenue"]["raw"]["1997"]["rows"][:3] + [
    "1997: Exploration & Production 3.6 126.5 -- 130.1 30.3 367.2 -- 63.3", "1997: Midstream Gas & Liquids 929.1 100.5 -- 1,029.6 282.3",
    "1996: Exploration & Production 25.3 57.1 -- 82.4 2.8 256.8 -- 30.3", "1996: Midstream Gas & Liquids 817.8 90.3 .1 908.2 322.0"]
# 1998 (FY1999 10-K405/A: columns 1999, 1998, 1997; segment table by year)
_r = S(D["F1999A"], "Total revenues...................................... 8,593.1 7,658.3 8,249.5", "8,593.1", "7,658.3", "8,249.5")
_o = S(D["F1999A"], "Total operating income.............................. 848.6 716.8 1,012.3", "848.6", "716.8", "1,012.3")
_p = S(D["F1999A"], "in accounting principle................................... 323.0 248.6 677.5", "323.0", "248.6", "677.5")
_e98 = S(D["F1999A"], "Exploration & Production....... 33.5 105.8 -- 139.3 27.2 484.1", "33.5", "105.8", "--", "139.3", "27.2")
_m98 = S(D["F1999A"], "Midstream Gas & Liquids........ 799.0 63.7 8.2 870.9 225.7 3,201.8", "799.0", "63.7", "8.2", "870.9", "225.7")
_e97 = S(D["F1999A"], "Exploration & Production....... 3.6 126.5 -- 130.1 30.3 367.2", "3.6", "126.5", "--", "130.1", "30.3")
_m97 = S(D["F1999A"], "Midstream Gas & Liquids........ 929.1 100.5 -- 1,029.6 282.3 3,188.3", "929.1", "100.5", "--", "1,029.6", "282.3")
rt_year(1998, "F1999A", [_r[2], _r[1]], [_o[2], _o[1]], [_p[2], _p[1]], [_e97[4], _e98[4]], [_m97[4], _m98[4]],
        ["Total revenues 8,593.1 7,658.3 8,249.5", "Total operating income 848.6 716.8 1,012.3",
         "Income from continuing operations before income taxes, extraordinary gain (loss) and cumulative effect of change in "
         "accounting principle 323.0 248.6 677.5", "1998: Exploration & Production 33.5 105.8 -- 139.3 27.2",
         "1998: Midstream Gas & Liquids 799.0 63.7 8.2 870.9 225.7", "1997: Exploration & Production 3.6 126.5 -- 130.1 30.3",
         "1997: Midstream Gas & Liquids 929.1 100.5 -- 1,029.6 282.3"])
# 1999 (FY2000 10-K405: columns 2000, 1999, 1998; Williams Communications discontinued)
_r = S(D["F2000"], "Total revenues..................................... 10,398.0 7,171.6 6,019.4", "10,398.0", "7,171.6", "6,019.4")
_o = S(D["F2000"], "Total operating income............................. 1,770.1 892.9 760.0", "1,770.1", "892.9", "760.0")
_p = S(D["F2000"], "extraordinary gain (loss)................................. 1,427.2 333.6 279.2", "1,427.2", "333.6", "279.2")
_e99 = S(D["F2000"], "Exploration & Production................ 50.2 139.9 -- 190.1 39.8 148.5 23.5", "50.2", "139.9", "--", "190.1", "39.8")
_m99 = S(D["F2000"], "Midstream Gas & Liquids................. 661.0 380.1 (12.1) 1,029.0 230.8 341.9", "661.0", "380.1", "(12.1)",
         "1,029.0", "230.8")
_e98 = S(D["F2000"], "Exploration & Production................ 33.5 105.8 -- 139.3 27.2 58.1 26.0", "33.5", "105.8", "--", "139.3", "27.2")
_m98 = S(D["F2000"], "Midstream Gas & Liquids................. 799.0 63.7 8.2 870.9 225.7 342.6", "799.0", "63.7", "8.2", "870.9",
         "225.7")
rt_year(1999, "F2000", [_r[2], _r[1]], [_o[2], _o[1]], [_p[2], _p[1]], [_e98[4], _e99[4]], [_m98[4], _m99[4]],
        ["Total revenues 10,398.0 7,171.6 6,019.4", "Total operating income 1,770.1 892.9 760.0",
         "Income from continuing operations before income taxes and extraordinary gain (loss) 1,427.2 333.6 279.2",
         "1999: Exploration & Production 50.2 139.9 -- 190.1 39.8", "1999: Midstream Gas & Liquids 661.0 380.1 (12.1) 1,029.0 230.8",
         "1998: Exploration & Production 33.5 105.8 -- 139.3 27.2", "1998: Midstream Gas & Liquids 799.0 63.7 8.2 870.9 225.7"])
# 2000 (FY2001 10-K/A: columns 2001, 2000, 1999; the MD&A's business-unit tables)
_r = S(D["F2001A"], "Total revenues...................................... 11,034.7 9,591.9 6,629.4", "11,034.7", "9,591.9", "6,629.4")
_o = S(D["F2001A"], "Total operating income.............................. 2,450.0 2,206.0 1,166.6", "2,450.0", "2,206.0", "1,166.6")
_p = S(D["F2001A"], "extraordinary gain........................................ 1,465.6 1,595.3 585.7", "1,465.6", "1,595.3", "585.7")
_e = S(D["F2001A"], "Segment revenues........................................... $579.6 $294.2 $190.1 Segment profit"
       "............................................. $218.7 $ 62.4 $ 39.8", "218.7", "62.4", "39.8")
_m = S(D["F2001A"], "Segment revenues....................................... $1,922.4 $1,514.7 $1,030.4 Segment profit"
       "......................................... $ 221.6 $ 297.9 $ 223.9", "221.6", "297.9", "223.9")
assert "EXPLORATION & PRODUCTION" in text(D["F2001A"])[0] and "MIDSTREAM GAS & LIQUIDS" in text(D["F2001A"])[0]
rt_year(2000, "F2001A", [_r[2], _r[1]], [_o[2], _o[1]], [_p[2], _p[1]], [_e[2], _e[1]], [_m[2], _m[1]],
        ["Total revenues 11,034.7 9,591.9 6,629.4", "Total operating income 2,450.0 2,206.0 1,166.6",
         "Income from continuing operations before income taxes and extraordinary gain 1,465.6 1,595.3 585.7",
         "EXPLORATION & PRODUCTION: Segment revenues 579.6 294.2 190.1; Segment profit 218.7 62.4 39.8",
         "MIDSTREAM GAS & LIQUIDS: Segment revenues 1,922.4 1,514.7 1,030.4; Segment profit 221.6 297.9 223.9"])
# 2001 (FY2002 10-K: columns 2002, 2001, 2000; the MD&A's business-unit tables)
_r = S(D["F2002"], "Total revenues.......................................... 5,608.4 7,065.5 6,559.3", "5,608.4", "7,065.5", "6,559.3")
_o = S(D["F2002"], "Total operating income.................................. 790.8 2,317.7 1,936.8", "790.8", "2,317.7", "1,936.8")
_p = S(D["F2002"], "Income (loss) from continuing operations before income taxes..................................................... "
       "(696.5) 1,412.3 1,361.9", "(696.5)", "1,412.3", "1,361.9")
_e = S(D["F2002"], "EXPLORATION & PRODUCTION YEARS ENDED DECEMBER 31, 2002 2001 2000 (MILLIONS) Segment revenues"
       "........................................... $899.9 $615.2 $331.0 Segment profit"
       "............................................. $520.5 $234.1 $ 87.6", "520.5", "234.1", "87.6")
_m = S(D["F2002"], "MIDSTREAM GAS & LIQUIDS YEARS ENDED DECEMBER 31, 2002 2001 2000 (MILLIONS) Segment revenues"
       "....................................... $1,909.1 $1,906.8 $1,574.3 Segment profit"
       "......................................... $ 189.3 $ 171.9 $ 278.0", "189.3", "171.9", "278.0")
rt_year(2001, "F2002", [_r[2], _r[1]], [_o[2], _o[1]], [_p[2], _p[1]], [_e[2], _e[1]], [_m[2], _m[1]],
        ["Total revenues 5,608.4 7,065.5 6,559.3", "Total operating income 790.8 2,317.7 1,936.8",
         "Income (loss) from continuing operations before income taxes (696.5) 1,412.3 1,361.9",
         "EXPLORATION & PRODUCTION: Segment profit 520.5 234.1 87.6", "MIDSTREAM GAS & LIQUIDS: Segment profit 189.3 171.9 278.0"])


def html_year(y, f, cols, seg_cur, seg_prior, st_anchor, pti_label):
    """Year y against y-1 from an HTML filing's statement (cols: the (prior, current) column indexes) and its segment note (the
    'Segment profit (loss)' rows of the year blocks seg_cur and seg_prior, the E&P and Midstream columns located by the header)."""
    p = D[f]
    rv, t1 = row(p, r"Total revenues", st_anchor)
    oi, t2 = row(p, r"Total operating income", st_anchor)
    pti, t3 = row(p, pti_label, st_anchor)
    lines = text(p)[2]
    h = max(k for k, l in enumerate(lines) if re.search(r"Production \| (Pipeline|Liquids) \|", l) and k < _seg_block(p, seg_cur))
    head = lines[h]
    names = [c.strip() for c in head.split("|")]
    out = []
    for blk in (seg_prior, seg_cur):
        k = _seg_block(p, blk)
        v, t = row(p, r"Segment profit( \(loss\))?", start=k)
        assert len(v) == len(names), (f, blk, names, v)
        out.append((v, t))
    # the header's column labels are the second words of two-line names (Gas | Pipeline, Exploration & | Production, ...)
    ie, im = names.index("Production"), names.index("Liquids")
    (vp, tp), (vc, tc) = out
    rt_year(y, f, [rv[cols[0]], rv[cols[1]]], [oi[cols[0]], oi[cols[1]]], [pti[cols[0]], pti[cols[1]]], [vp[ie], vc[ie]],
            [vp[im], vc[im]], [t1, t2, t3, f"{seg_prior}: {tp}", f"{seg_cur}: {tc}", f"segment columns: {head}"])


def _seg_block(p, blk):
    lines = text(p)[2]
    ks = [i for i, l in enumerate(lines) if l.strip() == blk and i > 0 and any(
        re.match(r"^(Total revenues|Segment profit|Segment revenues:)", lines[j]) for j in range(i + 1, min(i + 4, len(lines))))]
    assert ks, (p, blk)
    return ks[0]


ST = r"^(CONSOLIDATED STATEMENT OF (INCOME|OPERATIONS)|Consolidated Statement of Income)$"
html_year(2002, "F2003", (2, 1), "2002", "2001", ST, r"Income \(loss\) from continuing operations before income taxes and cumulative "
          r"effect of change in accounting principles")
html_year(2003, "F2004", (2, 1), "2003", "2002", ST, r"Income \(loss\) from continuing operations before income taxes and cumulative "
          r"effect of change in accounting principles")
html_year(2004, "F2005", (2, 1), "2004", "2003", ST, r"Income \(loss\) from continuing operations before income taxes and cumulative "
          r"effect of change in accounting principles")
for y, cols in ((2005, (2, 1)), (2006, (1, 0))):
    html_year(y, "V2007R", cols, str(y), str(y - 1), ST, r"Income from continuing operations before income taxes and cumulative "
              r"effect of change in accounting principle")
assert sorted(RT["revenue"]["values"]) == [str(y) for y in range(1997, 2007)]

# ── the company's recurring EPS (income from continuing operations excluding the items it lists as nonrecurring), with the GAAP
# figure printed beside it and the basis it is on: B0 the FY2004 10-K's continuing operations, B1 the FY2005 and FY2006 10-Ks' (the
# power business in), B2 the power business discontinued (the 8-K of 2007-10-12 to the 8-K of 2009-05-28), B3 certain Venezuela
# operations discontinued too (the 8-K of 2009-08-27). A vintage's year takes the recurring figure on its own basis, published by the
# vintage's date (the ACN rule: the company's figure excluding only one-offs where a filing on the same basis prints it), else GAAP ──
REC = []


def rec(year, basis, eps, gaap, sid, p, row_txt):
    REC.append({"fy": year, "basis": basis, "eps": eps, "eps_gaap": gaap, "source": sid, "published": SOURCES[sid]["published"],
                "row": row_txt})
    CHECK.setdefault(p, [])


# the Q4 2004 release: 2003 and 2004 (B0), the 2003 recurring EPS a loss
_g, _gt = row(D["Q404"], r"Income \(loss\) from continuing operations — diluted earnings per share", r"^Reconciliation of Income")
_rc, _rct = row(D["Q404"], r"Recurring diluted earnings per common share", r"^Reconciliation of Income")
assert _g[4] == -0.17 and _rc[4] == -0.03 and _g[9] == 0.17 and _rc[9] == 0.49, (_g, _rc)
rec(2003, "B0", -0.03, -0.17, Q404, D["Q404"], _rct)
# the Q4 2005 release: 2004 and 2005 (B1); its 2004 nonrecurring items (net of tax) for the FY2004 test below
_g, _gt = row(D["Q405"], r"Income \(loss\) from continuing operations — diluted earnings \(loss\) per common share",
              r"^Reconciliation of Income")
_rc, _rct = row(D["Q405"], r"Recurring diluted earnings \(loss\) per common share", r"^Reconciliation of Income")
assert (_g[4], _rc[4], _g[9], _rc[9]) == (0.17, 0.49, 0.53, 0.72), (_g, _rc)
rec(2004, "B1", 0.49, 0.18, Q405, D["Q405"], _rct)
_tni, _tnit = row(D["Q405"], r"Total nonrecurring items", r"^Reconciliation of Income")
_tax, _taxt = row(D["Q405"], r"Tax effect for above items \(1\)", r"^Reconciliation of Income")
NR04 = {"pretax_m": _tni[4], "tax_m": _tax[4], "after_tax_m": round(_tni[4] - _tax[4], 1), "rows": [_tnit, _taxt]}
assert NR04["after_tax_m"] == 168.3, NR04

# ── history vintages: each year from the latest filing that reports it; the ten fiscal years to the latest one ──────────────────
I6 = r"^Item 6\. (\| )?Selected Financial Data$"


def item6(f):
    """Item 6's revenues, income from continuing operations and diluted EPS from continuing operations (five years, newest first)."""
    p = D[f]
    rv, t1 = row(p, r"Revenues ?(\(1\))?", I6)
    if f in ("V2009A", "V2009B"):      # after SFAS No. 160: the amounts attributable to Williams
        inc, t2 = row(p, r"Income from continuing operations", I6, after=r"^Amounts attributable to The Williams Companies")
    else:
        inc, t2 = row(p, r"Income (\(loss\) )?from continuing operations ?\(2\)", I6)
    eps, t3 = row(p, r"Income (\(loss\) )?from continuing operations", I6, after=r"^Diluted earnings \(loss\) per common share")
    return rv, inc, eps, [t1, t2, t3]


def stmt_rows(f):
    p = D[f]
    rv, _ = row(p, r"Total revenues", ST)
    oi, _ = row(p, r"(Total operating income|Operating income)", ST)
    pti, _ = row(p, r"Income from continuing operations before income taxes( and cumulative effect of change in accounting principle)?", ST)
    tax, _ = row(p, r"Provision for income taxes", ST)
    sh, _ = row(p, r"Weighted-average shares \(thousands\)", ST, after=r"^Diluted earnings \(loss\) per common share")
    cfo, _ = row(p, r"Net cash provided by operating activities", r"^CONSOLIDATED STATEMENT OF CASH FLOWS$")
    cx, _ = row(p, r"Capital expenditures\*?", r"^CONSOLIDATED STATEMENT OF CASH FLOWS$")
    try:
        rp, _ = row(p, r"Purchase of treasury stock", r"^CONSOLIDATED STATEMENT OF CASH FLOWS$")
    except AssertionError:
        rp = [0.0, 0.0, 0.0]
    return {"rev": rv, "oi": oi, "pti": pti, "tax": tax, "sh": sh, "cfo": cfo, "capex": [abs(x) for x in cx], "rp": [abs(x) for x in rp]}


def groups(f, fy):
    """Segment revenues (the segment note's 'Total revenues' rows of the last two year blocks: E&P, Gas Pipeline, Midstream, Gas
    Marketing Services; Other and eliminations left out)."""
    p = D[f]
    lines = text(p)[2]
    cur, t1 = row(p, r"Total revenues", start=_seg_block(p, str(fy)), n=7)
    pri, t2 = row(p, r"Total revenues", start=_seg_block(p, str(fy - 1)), n=7)
    h = max(k for k, l in enumerate(lines) if "Production | Pipeline | Liquids | Services | Other | Eliminations | Total" in l
            and k < _seg_block(p, str(fy)))
    names = ["Exploration & Production", "Gas Pipeline", "Midstream Gas & Liquids", "Gas Marketing Services"]
    return [[n, round(cur[i] / 1000, 3), pct1(pri[i], cur[i])] for i, n in enumerate(names)], [t1, t2, lines[h]]


def why(f10k, lead, price):
    lo = text(D[f10k])[0].lower()
    assert "cyclical" not in lo, (f10k, "a 10-K that calls the business cyclical")   # DURABLE needs the company not to (the MU rule)
    q = [quote(D[f10k], lead), quote(D[f10k], price)]
    label = {"F2006": "FY2006", "F2007": "FY2007", "F2008": "FY2008"}[f10k]
    return " ".join(f"'{x}'" for x in q) + (f" (the {label} 10-K's own words; no Williams 10-K of FY2006{'' if label == 'FY2006' else '-' + label} uses the word cyclical, "
                                            "so DURABLE, the MU rule)")


FIRST_EXCL = {}
NORM = ("diluted EPS from continuing operations (before the 2005 cumulative effect), each year from the latest filing that reports it, "
        "at the company's recurring EPS (income from continuing operations excluding the items it lists as nonrecurring) where a filing "
        "on the vintage's basis prints it (the ACN rule), GAAP otherwise; the company's figures 'after mark-to-market adjustments' also "
        "remove the recurring mark-to-market effect of its derivatives, so they are not used (the NEE and PEP 2008 core rule)")


def vintage(key, fy, basis, f10k, lead, price, extra=None):
    """A history vintage: Item 6's EPS for its five years (2005 on; 2003 a loss and 2004 distorted, below), each at the recurring
    figure on the vintage's basis where one is published by the vintage's date; revenues and diluted shares from the statements."""
    pubd = SOURCES[SID[key]]["published"]
    rv6, inc6, eps6, t6 = item6(key)
    years = list(range(fy, fy - 5, -1))
    gaap = dict(zip(years, eps6))
    inc = dict(zip(years, inc6))
    st = stmt_rows(key)
    eps, src_ = {}, {}
    for y in [y for y in years if y >= 2005]:
        same = [r for r in REC if r["fy"] == y and r["basis"] == basis and r["published"] <= pubd]
        if same:
            r = max(same, key=lambda r: r["published"])
            assert r["eps_gaap"] == gaap[y], (key, y, "the recurring figure's GAAP twin must equal the vintage's", r["eps_gaap"], gaap[y])
            eps[y], src_[y] = r["eps"], r["source"]
        else:
            eps[y], src_[y] = gaap[y], SID[key]
    # FY2004 on this basis: no recurring figure on it is ever published (the generator asserts it for every vintage), so it faces the
    # AAPL FY2002 test on the latest filing that reports it
    assert not [r for r in REC if r["fy"] == 2004 and r["basis"] == basis], (key, "a same-basis 2004 recurring figure")
    if 2004 in gaap:
        assert NR04["after_tax_m"] > inc[2004], (key, "the 2004 test")
        FIRST_EXCL.setdefault(key, {})
    return {"key": key, "fy": fy, "basis": basis, "pub": pubd, "gaap": gaap, "inc": inc, "eps": eps, "eps_src": src_, "st": st,
            "item6_rows": t6, "rv6": dict(zip(years, rv6)), "f10k": f10k, "lead": lead, "price": price, "extra": extra or {}}




# ── the quarterly prints: the earnings releases (8-K exhibit 99.1, accepted before the open), each figure against the year-ago
# quarter as the release shows it (the release's columns: the year-ago year's four quarters and year, then the current year's) ──
PR = []
NEXT = {1: "Q2 print (early August)", 2: "Q3 print (late October or early November)",
        3: "Q4 and full-year print (mid to late February), then the 10-K", 4: "Q1 print (late April or early May)"}
REL_ST = r"^Consolidated Statement of (Income|Operations)$"
REL_REC = r"^Reconciliation of Income"
REL_SEG = r"^Reconciliation of Segment Profit"


def prt(sid, acc, quarter, fy, q, release, basis):
    p = path(acc, "EX-99.1__*.rows.txt")
    day, when = pub(acc)
    assert "before the open" in when, (quarter, when)
    SOURCES[sid] = {"published": day, "filed": when, "title": f"Williams {quarter} results (8-K exhibit 99.1)",
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt",
                    "supports": (f"{quarter}: revenues, operating income, income from continuing operations before income taxes, the "
                                 "Exploration & Production and Midstream Gas & Liquids segment profit, recurring and GAAP diluted EPS, "
                                 "diluted shares, the quarter's common dividend")}
    n = 5 + q + (1 if q > 1 else 0)                 # the year-ago year's Q1-Q4 and year, then this year's quarters (and year to date)
    c, pr = 5 + q - 1, q - 1
    rv, t_rv = row(p, r"Revenues( \(1\))?", REL_ST, n=n)
    oi, t_oi = row(p, r"Operating income( \(loss\))?", REL_ST, n=n)
    pti, t_pt = row(p, r"Income( \(loss\))? from continuing operations before income taxes", REL_ST, n=n)
    sh, t_s = row(p, r"Weighted-average number of shares used in computation \(thousands\)", REL_ST, n=n)
    dv, t_dv = row(p, r"Common dividends per share", REL_ST, n=n)
    eg, t_eg = row(p, r"Income( \(loss\))? from continuing operations — diluted earnings( \(loss\))? per common share", REL_REC, n=n)
    er, t_er = row(p, r"Recurring diluted earnings( \(loss\))? per common share", REL_REC, n=n)
    ep, t_ep = row(p, r"Exploration & Production", REL_SEG, r"^Segment profit", n=n)
    mid, t_mid = row(p, r"Midstream Gas & Liquids", REL_SEG, r"^Segment profit", n=n)
    cash, t_c = row(p, r"Cash and cash equivalents", n=n)
    mg = lambda x, r: round(x / r * 100 + 0.0, 2)
    fmt = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
    fm = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"
    post160 = "Operations" in next(l for l in text(p)[2] if re.match(REL_ST, l))
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": release, "release_time": when, "basis": basis,
         "raw": {"rev_m": rv[c], "rev_prior_m": rv[pr], "oi_m": oi[c], "oi_prior_m": oi[pr], "pti_m": pti[c], "pti_prior_m": pti[pr],
                 "ep_m": ep[c], "ep_prior_m": ep[pr], "mid_m": mid[c], "mid_prior_m": mid[pr], "eps_q": er[c], "eps_q_prior": er[pr],
                 "eps_gaap_q": eg[c], "eps_gaap_q_prior": eg[pr], "dil_sh_m": round(sh[c] / 1000, 3), "dividend_q": dv[c]},
         "rows": {"revenues": t_rv, "operating_income": t_oi, "pretax": t_pt, "shares": t_s, "dividend": t_dv, "eps_gaap": t_eg,
                  "eps_recurring": t_er, "ep": t_ep, "midstream": t_mid, "cash": t_c}}
    r = d["raw"]
    d.update({"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": g1(r["rev_prior_m"], r["rev_m"]),
              "mid_pct": g1(r["mid_prior_m"], r["mid_m"]), "ep_pct": g1(r["ep_prior_m"], r["ep_m"]),
              "opm": mg(r["oi_m"], r["rev_m"]), "opm_bp": round((mg(r["oi_m"], r["rev_m"]) - mg(r["oi_prior_m"], r["rev_prior_m"])) * 100, 1),
              "ptm": mg(r["pti_m"], r["rev_m"]),
              "ptm_bp": round((mg(r["pti_m"], r["rev_m"]) - mg(r["pti_prior_m"], r["rev_prior_m"])) * 100, 1),
              "eps_q": r["eps_q"], "eps_q_prior": r["eps_q_prior"], "diluted_shares_m": r["dil_sh_m"],
              "sales_note": f"revenues ${r['rev_m']:,.0f}M vs ${r['rev_prior_m']:,.0f}M a year earlier",
              "mid_note": (f"Midstream Gas & Liquids segment profit {fm(r['mid_m'])} vs {fm(r['mid_prior_m'])}"
                           + ("; growth over the year-ago loss's absolute value (the CAT rule)" if r["mid_prior_m"] < 0 else "")),
              "ep_note": (f"Exploration & Production segment profit {fm(r['ep_m'])} vs {fm(r['ep_prior_m'])}"
                          + ("; growth over the year-ago loss's absolute value (the CAT rule)" if r["ep_prior_m"] < 0 else "")),
              "margin_note": (f"operating income {fm(r['oi_m'])}, income from continuing operations before income taxes {fm(r['pti_m'])}"
                              + (" (before the noncontrolling interests from 2009, SFAS No. 160; the year-ago quarter recast the same way)"
                                 if post160 else " (after the minority interests)")),
              "eps_note": (f"recurring diluted {fmt(r['eps_q'])} vs {fmt(r['eps_q_prior'])} (GAAP from continuing operations "
                           f"{fmt(r['eps_gaap_q'])} vs {fmt(r['eps_gaap_q_prior'])})"),
              "cash_note": f"cash and cash equivalents ${cash[c]:,.0f}M at the quarter's end (consolidated)",
              "next_print": NEXT[q], "source_title": SOURCES[sid]["title"]})
    PR.append(d)
    # the year columns' recurring EPS (the year-ago year, and for a Q4 the year just ended) on the release's basis
    rec(fy - 1, basis, er[4], eg[4], sid, p, t_er)
    if q == 4:
        rec(fy, basis, er[9], eg[9], sid, p, t_er)
    return p


RP = {}
RP["Q2 2007"] = prt("WB17", "0000950134-07-016560", "Q2 2007", 2007, 2, "Aug 2", "B2")
RP["Q3 2007"] = prt("WB18", "0000950134-07-022485", "Q3 2007", 2007, 3, "Nov 1", "B2")
RP["Q4 2007"] = prt("WB19", "0000950134-08-003133", "Q4 2007", 2007, 4, "Feb 21", "B2")
RP["Q1 2008"] = prt("WB20", "0000950134-08-008079", "Q1 2008", 2008, 1, "May 1", "B2")
RP["Q2 2008"] = prt("WB21", "0000950134-08-014489", "Q2 2008", 2008, 2, "Aug 7", "B2")
RP["Q3 2008"] = prt("WB22", "0000950134-08-019584", "Q3 2008", 2008, 3, "Nov 6", "B2")
RP["Q4 2008"] = prt("WB23", "0000950134-09-003256", "Q4 2008", 2008, 4, "Feb 19", "B2")
RP["Q1 2009"] = prt("WB24", "0000950137-09-003390", "Q1 2009", 2009, 1, "Apr 30", "B2")
RP["Q2 2009"] = prt("WB25", "0000950123-09-030647", "Q2 2009", 2009, 2, "Aug 6", "B3")
RP["Q3 2009"] = prt("WB26", "0000950123-09-054485", "Q3 2009", 2009, 3, "Oct 29", "B3")
# the B2 basis of the Q2 2007 to Q1 2009 releases and the B3 basis from Q2 2009, in their own words
quote(RP["Q2 2007"], "All prior-period amounts presented throughout this report have been recast to reflect certain components of the "
      "former Power segment as discontinued operations.") if "All prior-period amounts presented throughout this report have been recast" in text(RP["Q2 2007"])[0] else None
assert [r["fy"] for r in REC if r["source"] == "WB17"] == [2006]

# ── the vintages: built now that every recurring figure is registered ──
L06 = ("We are a natural gas company originally incorporated under the laws of the state of Nevada in 1949 and reincorporated under the "
       "laws of the state of Delaware in 1987.")
P06 = ("Prices for electricity, natural gas liquids, natural gas and other commodities are volatile and this volatility could adversely "
       "affect our financial results, cash flows, access to capital and ability to maintain existing businesses.")
L07 = "Today, we primarily find, produce, gather, process and transport natural gas."
P07 = ("Prices for natural gas liquids, natural gas and other commodities are volatile and this volatility could adversely affect our "
       "financial results, cash flows, access to capital and ability to maintain existing businesses.")
VV = [vintage("V2007R", 2006, "B2", "F2006", L06, P06),
      vintage("F2007", 2007, "B2", "F2007", L07, P07),
      vintage("F2008", 2008, "B2", "F2008", L07, P07),
      vintage("V2009A", 2008, "B2", "F2008", L07, P07),
      vintage("V2009B", 2008, "B3", "F2008", L07, P07)]
GAAP03 = next(v for v in VV if v["key"] == "F2007")["gaap"][2003]
assert GAAP03 == -0.54 and VV[0]["gaap"][2003] == -0.54


def excl_text(v):
    i04, e04 = v["inc"][2004], v["gaap"][2004]
    lbl = {"V2007R": "the 8-K of 2007-10-12", "F2007": "the FY2007 10-K", "F2008": "the FY2008 10-K", "V2009A": "the 8-K of 2009-05-28",
           "V2009B": "the 8-K of 2009-08-27"}[v["key"]]
    l03 = lbl if 2003 in v["gaap"] else "the FY2007 10-K"       # the latest filing public on the vintage's date that reports 2003
    return {"2003": (f"a loss: ${GAAP03:.2f} a diluted share from continuing operations ({l03}, the latest filing that reports "
                     "the year), and the company's recurring 2003 EPS, $(0.03) (the Q4 2004 release, on that release's basis), a loss "
                     "too, so it takes the years before it (the MU and NEM rule)").replace("$-0.54", "$(0.54)"),
            "2004": (f"the AAPL FY2002 test: ${e04:.2f} a diluted share and ${i04:,.1f}M of income from continuing operations ({lbl}, the "
                     "latest filing that reports the year), against the nonrecurring items the Q4 2005 release lists for 2004, "
                     f"${NR04['pretax_m']:.1f}M before tax and ${NR04['after_tax_m']:.1f}M after (the debt tender premiums of $281.5M "
                     "above all), so reported EPS is under half the year's EPS without them; the company's recurring 2004 EPS ($0.49) is on "
                     "an earlier basis (the power business in) and no filing prints it on this one, so the year is excluded and, not being "
                     "the latest, takes the years before it (the ACN FY02 and AAPL FY2002 rule): the history and the P/E window start with "
                     "FY2005 (2005-01-01)")}


def to_vintage(v, why_txt):
    key, fy, st = v["key"], v["fy"], v["st"]
    years = [y for y in sorted(v["eps"]) if fy - 9 <= y]
    prev = [x for x in VV[:VV.index(v)]]
    sh = {}
    sh_src = {}
    for y, val in zip((fy, fy - 1, fy - 2), st["sh"]):
        if y >= 2005:
            sh[y], sh_src[y] = val, SID[key]
    for pv in reversed(prev):                      # earlier years from the latest earlier vintage
        for y in years:
            if y not in sh and y in pv["sh"]:
                sh[y], sh_src[y] = pv["sh"][y], pv["sh_src"][y]
    v["sh"], v["sh_src"] = sh, sh_src
    gr, grows = groups(key, fy)
    # the second partnership, as each vintage's own 10-K or recast names it (the FY2007 10-K first: formed in the third quarter of 2007)
    v["wmz"] = "Williams Pipeline Partners L.P." in text(D[key])[0]
    if v["wmz"]:
        quote(D["F2007"], "During third-quarter 2007, we formed Williams Pipeline Partners L.P. (WMZ) to own and operate natural gas "
              "transportation and storage assets.")
    m = lambda a, b: round(a / b * 100 + 0.0, 2)
    return {
        "published": v["pub"], "basis": v["basis"],
        "sources": sorted({SID[key], SID[v["f10k"]], Q404, Q405} | set(v["eps_src"].values()) | set(sh_src.values()),
                          key=lambda s: -int(s[2:])),
        "company": "The Williams Companies, Inc.", "exchange": "NYSE", "symbol": "WMB",
        "business_line": ("natural gas exploration and production, gathering and processing (Midstream Gas & Liquids), interstate "
                          "pipelines and gas marketing; the general partner of " + ("Williams Partners L.P. and Williams Pipeline Partners "
                                                                                     "L.P., consolidated" if v["wmz"] else
                                                                                     "Williams Partners L.P., consolidated")),
        "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {str(y): f"{y}-12-31" for y in years},
        "eps_normalized": {str(y): v["eps"][y] for y in years}, "eps_gaap": {str(y): v["gaap"][y] for y in years},
        "eps_sources": {str(y): v["eps_src"][y] for y in years}, "eps_excluded": {}, "eps_first_excluded": excl_text(v),
        "revenue_usd_b": {str(y): round(v["rv6"][y] / 1000, 6) for y in years}, "revenue_sources": {str(y): SID[key] for y in years},
        "diluted_shares_m": {str(y): round(sh[y] / 1000, 3) for y in years}, "shares_sources": {str(y): sh_src[y] for y in years},
        "shares_note": "diluted weighted-average shares, millions (each statement of income)",
        "normalization": NORM, "pe_window_start": "2005-01-01",
        "prev_fy_op_margin": m(st["oi"][0], st["rev"][0]),
        "prev_fy_op_margin_note": (f"FY{fy % 100:02d} operating income ${st['oi'][0]:,.1f}M / total revenues ${st['rev'][0]:,.1f}M "
                                   f"({ {'V2007R': 'the 8-K of 2007-10-12', 'F2007': 'FY2007 10-K', 'F2008': 'FY2008 10-K', 'V2009A': 'the 8-K of 2009-05-28', 'V2009B': 'the 8-K of 2009-08-27'}[key] }), the operating margin"),
        "check_pretax_margin": m(st["pti"][0], st["rev"][0]),
        "check_pretax_note": (f"FY{fy % 100:02d} income from continuing operations before income taxes ${st['pti'][0]:,.1f}M / revenues "
                              f"${st['rev'][0]:,.1f}M" + (" (before the noncontrolling interests, SFAS No. 160), so the check overstates "
                                                          "Williams' own EPS" if key in ("V2009A", "V2009B") else
                                                          " (after the minority interests)")),
        "tax_rate": round(st["tax"][0] / st["pti"][0], 4),
        "tax_note": f"FY{fy % 100:02d} provision for income taxes ${st['tax'][0]:,.1f}M / pre-tax income ${st['pti'][0]:,.1f}M",
        "prev_fy_sales_growth": pct1(st["rev"][1], st["rev"][0]),
        "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((st["cfo"][0] - st["capex"][0]) / 1000, 3),
        "fcf_note": (f"net cash provided by operating activities ${st['cfo'][0]:,.1f}M less capital expenditures ${st['capex'][0]:,.1f}M "
                     "(consolidated, Williams Partners included)"),
        "cash_return_text": (f"purchases of treasury stock ${st['rp'][0]:,.0f}M in {fy}" if st["rp"][0] else
                             f"no purchases of treasury stock in {fy}") + " (the statement of cash flows)",
        "groups": gr, "groups_basis": f"FY{fy % 100:02d} segment revenues (the segment note; Other and eliminations left out)",
        "margin_signal_name": "Pre-tax margin change",
        "kind": "DURABLE", "kind_text": "A natural gas producer, gatherer, processor and pipeline company",
        "why": why_txt, "rows": v["item6_rows"] + grows,
    }


V = []
for v in VV:
    V.append(to_vintage(v, why(v["f10k"], v["lead"], v["price"])))
    assert min(V[-1]["eps_normalized"]) == "2005" and len(V[-1]["eps_normalized"]) <= 10
# the published figures of each vintage, as the README states them
assert [V[0]["eps_normalized"][y] for y in ("2005", "2006")] == [0.79, 0.89], V[0]["eps_normalized"]
assert [V[1]["eps_normalized"][y] for y in ("2005", "2006", "2007")] == [0.79, 0.89, 1.44], V[1]["eps_normalized"]
assert [V[2]["eps_normalized"][y] for y in ("2005", "2006", "2007", "2008")] == [0.79, 0.89, 1.44, 2.23], V[2]["eps_normalized"]
assert V[3]["eps_normalized"] == V[2]["eps_normalized"]
assert [V[4]["eps_normalized"][y] for y in ("2005", "2006", "2007", "2008")] == [0.75, 0.55, 1.37, 2.18], V[4]["eps_normalized"]

# ── a Q4 print's full year extends the history from its release until the 10-K: a weekly date falls between each Q4 release and its
# 10-K (2008-02-22, 2009-02-20); the release's year columns ──
for q, f in (("Q4 2007", "F2007"), ("Q4 2008", "F2008")):
    pp = next(x for x in PR if x["quarter"] == q)
    p = RP[q]
    days = [d for d in TDAYS if pp["published"] < d < SOURCES[SID[f]]["published"]]
    assert days, (q, "no trading day between the Q4 print and its 10-K")
    rv, t1 = row(p, r"Revenues( \(1\))?", REL_ST, n=10)
    oi, t2 = row(p, r"Operating income( \(loss\))?", REL_ST, n=10)
    pti, t3 = row(p, r"Income( \(loss\))? from continuing operations before income taxes", REL_ST, n=10)
    tax, t4 = row(p, r"Provision( \(benefit\))? for income taxes", REL_ST, n=10)
    sh, t5 = row(p, r"Weighted-average number of shares used in computation \(thousands\)", REL_ST, n=10)
    er, t6 = row(p, r"Recurring diluted earnings( \(loss\))? per common share", REL_REC, n=10)
    eg, t7 = row(p, r"Income( \(loss\))? from continuing operations — diluted earnings( \(loss\))? per common share", REL_REC, n=10)
    fy = pp["fy"]
    m = lambda a, b: round(a / b * 100 + 0.0, 2)
    pp["fy_actual"] = {
        "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps": er[9], "eps_gaap": eg[9], "revenue_usd_b": round(rv[9] / 1000, 6),
        "diluted_shares_m": round(sh[9] / 1000, 3), "margin": m(oi[9], rv[9]),
        "margin_note": f"FY{fy % 100:02d} operating income ${oi[9]:,.0f}M / revenues ${rv[9]:,.0f}M (the {q} release)",
        "pretax_margin": m(pti[9], rv[9]),
        "pretax_note": f"FY{fy % 100:02d} income from continuing operations before income taxes ${pti[9]:,.0f}M / revenues ${rv[9]:,.0f}M (the {q} release)",
        "tax_rate": round(tax[9] / pti[9], 4),
        "tax_note": f"FY{fy % 100:02d} provision for income taxes ${tax[9]:,.0f}M / pre-tax income ${pti[9]:,.0f}M (the {q} release)",
        "sales_growth": pct1(rv[4], rv[9]), "rows": [t1, t2, t3, t4, t5, t6, t7],
        "note": (f"the {q} release's full year, used until the year's 10-K is public; EPS the company's recurring diluted EPS "
                 f"${er[9]:.2f} (GAAP from continuing operations ${eg[9]:.2f}); the release prints no cash flow statement, so free cash "
                 "flow stays the vintage's")}
assert [x["fy_actual"]["eps"] for x in PR if "fy_actual" in x] == [1.44, 2.23]

# ── EPS guides. The guides of every release and of the guidance 8-K of 2008-06-25 are 'recurring ... adjusted for the effect of
# mark-to-market accounting': they also remove the recurring mark-to-market effect, so they are shown and never used (the NEE and
# PEP 2008 core rule; 'display_guides'). Two filings also print 'Recurring EPS' before the mark-to-market adjustment, the history's
# own measure: the 8-K of 2008-06-25 (FY2008, FY2009; the power business discontinued) and the 8-K of 2009-09-10 (FY2009; the
# Venezuela operations discontinued too): current-FY EPS is the latest such range on the vintage's basis, midpoint ('eps_guides') ──
DG, EG = [], []


def dguide(fy, sid, acc, doc, s, lo, hi, title=None):
    day, when = pub(acc)
    if sid not in SOURCES:
        SOURCES[sid] = {"published": day, "filed": when, "title": title,
                        "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt",
                        "supports": "EPS guides (recurring, after mark-to-market adjustments: shown only; and recurring EPS)"}
    cands = sorted(glob.glob(os.path.join(SP, "*", acc, "EX-99*.rows.txt")))
    hits = [c for c in cands if re.sub(r"\s+", " ", s) in text(c)[0]]
    assert hits, (doc, s[:80])
    qt = quote(hits[0], s)
    assert f"${lo:.2f} to ${hi:.2f}" in qt, (doc, lo, hi)
    DG.append({"fy": fy, "published": day, "source": sid, "doc": doc, "eps_guide": [lo, hi], "quote": qt,
               "basis_note": "recurring, adjusted for the effect of mark-to-market accounting"})


dguide(2007, "WB18", "0000950134-07-022485", "Q3 2007 release", "For 2007, Williams has increased its consolidated segment profit "
       "guidance to $2.35 billion to $2.50 billion and earnings per share of $1.60 to $1.70.", 1.60, 1.70)
dguide(2008, "WB18", "0000950134-07-022485", "Q3 2007 release", "For 2008, Williams has updated its consolidated segment profit "
       "guidance to $2.25 billion to $2.76 billion and has announced earnings per share of $1.50 to $1.90.", 1.50, 1.90)
dguide(2008, "WB19", "0000950134-08-003133", "Q4 2007 release", "For 2008, Williams has increased its consolidated segment profit "
       "guidance to a range of $2.4 billion to $2.9 billion and earnings per share of $1.60 to $2.00.", 1.60, 2.00)
dguide(2009, "WB19", "0000950134-08-003133", "Q4 2007 release", "For its 2009 guidance, Williams expects consolidated segment profit "
       "of $2.5 billion to $3.1 billion and earnings per share of $1.70 to $2.20.", 1.70, 2.20)
dguide(2008, "WB20", "0000950134-08-008079", "Q1 2008 release", "For 2008, Williams has increased its consolidated segment profit "
       "guidance to a range of $2.5 billion to $3.0 billion and earnings per share of $1.70 to $2.10.", 1.70, 2.10)
dguide(2009, "WB20", "0000950134-08-008079", "Q1 2008 release", "For 2009, Williams is increasing its consolidated segment profit "
       "guidance to a range of $2.6 billion to $3.2 billion and earnings per share of $1.80 to $2.30.", 1.80, 2.30)
dguide(2008, "WB27", "0000950134-08-011781", "8-K of 2008-06-25", "Williams has increased its 2008 consolidated recurring segment "
       "profit guidance to a range of $3.1 billion to $3.65 billion and earnings per share to a range of $2.30 to $2.80.", 2.30, 2.80,
       "Williams 8-K: earnings guidance increased for the current and the next year (Item 7.01)")
dguide(2009, "WB27", "0000950134-08-011781", "8-K of 2008-06-25", "For 2009, Williams has increased its consolidated segment profit "
       "guidance to a range of $2.9 billion to $3.8 billion and earnings per share to a range of $2.05 to $2.90.", 2.05, 2.90)
dguide(2008, "WB21", "0000950134-08-014489", "Q2 2008 release", "For 2008, Williams has updated its consolidated segment profit "
       "guidance to a range of $3.15 billion to $3.65 billion and earnings per share of $2.35 to $2.80.", 2.35, 2.80)
dguide(2009, "WB21", "0000950134-08-014489", "Q2 2008 release", "For 2009, Williams has updated its consolidated segment profit "
       "guidance to a range of $2.925 billion to $3.825 billion and earnings per share of $2.10 to $2.95.", 2.10, 2.95)
dguide(2008, "WB22", "0000950134-08-019584", "Q3 2008 release", "For 2008, Williams has lowered its consolidated segment profit "
       "guidance to a range of $2,900 million to $3,150 million and earnings per share of $2.10 to $2.30.", 2.10, 2.30)
dguide(2009, "WB22", "0000950134-08-019584", "Q3 2008 release", "For 2009, Williams has lowered its consolidated segment profit "
       "guidance to a range of $1,950 million to $2,900 million and earnings per share of $1.25 to $2.05.", 1.25, 2.05)
dguide(2009, "WB23", "0000950134-09-003256", "Q4 2008 release", "For 2009, Williams has lowered its consolidated segment profit "
       "guidance to a range of $1,350 million to $1,925 million and earnings per share of $0.60 to $1.10.", 0.60, 1.10)
dguide(2009, "WB24", "0000950137-09-003390", "Q1 2009 release", "For 2009, Williams has lowered its consolidated segment profit "
       "guidance to a range of $1,325 million to $1,850 million and earnings per share of $0.55 to $0.95.", 0.55, 0.95)
dguide(2009, "WB25", "0000950123-09-030647", "Q2 2009 release", "As a result, the company has also updated its recurring adjusted "
       "earnings per share guidance to a range of $0.70 to $0.90 for 2009.", 0.70, 0.90)
dguide(2009, "WB26", "0000950123-09-054485", "Q3 2009 release", "Guidance for recurring adjusted earnings per share is also "
       "increasing from a range of $0.75 to $0.90 to a range of $0.95 to $1.00.", 0.95, 1.00)
# every release states the basis of its ranges
for q in ("Q3 2007", "Q4 2007", "Q1 2008", "Q2 2008"):
    quote(RP[q], "All consolidated segment profit and earnings per share ranges are presented on a recurring basis adjusted for the "
          "effect of mark-to-market accounting.")
for q in ("Q3 2008", "Q4 2008", "Q1 2009"):
    quote(RP[q], "All consolidated segment profit and earnings per share ranges are presented on a recurring basis adjusted to remove "
          "the effect of mark-to-market accounting.")
# the guidance 8-K of 2009-09-10: its after-MTM range for 2009 (shown) and its reconciliation's Recurring EPS
G0910 = path("0000950123-09-042261", "EX-99.1__*.rows.txt")
SOURCES["WB28"] = {"published": pub("0000950123-09-042261")[0], "filed": pub("0000950123-09-042261")[1],
                   "title": "Williams 8-K: guidance updated for the current year and given for the next two (Item 7.01)",
                   "url": "https://www.sec.gov/Archives/edgar/data/107263/000095012309042261/0000950123-09-042261.txt",
                   "supports": "the FY2009 EPS guides: recurring EPS (used) and recurring EPS after mark-to-market adjustments (shown)"}
CHECK.setdefault(G0910, [])
assert "Inc. from Cont. Ops after MTM Adj. EPS | 0.75 – $0.90" in text(G0910)[0]
quote(G0910, "Inc. from Cont. Ops after MTM Adj. EPS | 0.75 – $0.90")
DG.append({"fy": 2009, "published": SOURCES["WB28"]["published"], "source": "WB28", "doc": "8-K of 2009-09-10", "eps_guide": [0.75, 0.90],
           "quote": "Inc. from Cont. Ops after MTM Adj. EPS | 0.75 – $0.90",
           "basis_note": "recurring, adjusted for the effect of mark-to-market accounting"})


def eguide(fy, sid, p, row_txt, lo, hi, basis, doc, basis_quote):
    qt = quote(p, row_txt)
    EG.append({"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "eps_guide": [lo, hi], "basis": basis,
               "quote": qt, "basis_quote": basis_quote})


G0625 = path("0000950134-08-011781", "EX-99.1__*.rows.txt")
eguide(2008, "WB27", G0625, "Recurring EPS | $2.31 - $2.81 | $2.08 - $2.93", 2.31, 2.81, "B2", "8-K of 2008-06-25",
       quote(G0625, "2008-09 Forecast Guidance Contribution"))
eguide(2009, "WB27", G0625, "Recurring EPS | $2.31 - $2.81 | $2.08 - $2.93", 2.08, 2.93, "B2", "8-K of 2008-06-25",
       "2008-09 Forecast Guidance Contribution")
eguide(2009, "WB28", G0910, "Recurring EPS | 0.73 – $0.88", 0.73, 0.88, "B3", "8-K of 2009-09-10",
       quote(G0910, "Amounts have been recast to reflect certain Venezuela operations as discontinued operations."))
DG.sort(key=lambda g: (g["published"], g["fy"]))
EG.sort(key=lambda g: (g["published"], g["fy"]))

# ── dividends: each print's quarterly common dividend (the release's statement row) ──
DV = [{"published": p["published"], "quarterly": p["raw"]["dividend_q"], "source": p["source"],
       "note": f"${p['raw']['dividend_q']:.2f} a quarter, ${p['raw']['dividend_q'] * 4:.2f} a year: the {p['quarter']} release's 'Common "
               f"dividends per share' for the quarter"} for p in PR]

# ── the listing (display): NYSE: WMB on every date ──
LST = [{"symbol": "WMB", "exchange": "NYSE", "published": SOURCES["WB17"]["published"], "effective": "1957-01-01", "source": "WB17",
        "note": quote(RP["Q2 2007"], "Williams (NYSE: WMB)")}]


def rule_t_thresholds(k):
    unit, lower = RT[k]["unit"], RT[k]["lower_is_better"]
    v = sorted(RT[k]["values"].values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
    r = lambda x: math.floor(x / unit + 0.5) * unit
    return dict(zip(("BEAR", "BASE", "BULL", "XBULL"), (r(worst + (worst - med)), r(worst), r(med), r(best))))


for k in RT:
    RT[k]["thresholds"] = rule_t_thresholds(k)
facts = {
    "_doc": "Point-in-time fact sheet for WMB retrospectives (retro/build_wmb.py): The Williams Companies, Inc. (NYSE: WMB). Generated "
            "by retro/generators/wmb/gen_wmb.py from the filings; every value carries a source and its publication date (the acceptance-"
            "time rule). Read retro/README.md, 'WMB', before editing.",
    "ticker": "WMB", "sources": dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:]))), "history_vintages": V, "prints": PR,
    "recurring_eps": sorted(REC, key=lambda r: (r["published"], r["fy"])), "guides": [], "eps_guides": EG, "display_guides": DG,
    "dividends": DV, "events": [], "company_names": [], "listings": LST, "rule_t": RT,
    "price_basis": ("Yahoo WMB, adjusted for its later factors: the 1000:918 factor of 2001-04-24 (the Williams Communications "
                    "distribution) precedes the P/E window (2005-01-01 on); the 10000:8152 factor of 2012-01-03 (the WPX Energy spin-off, a "
                    "distribution) follows every built date, so the builder multiplies Yahoo's close by it, which gives the close as "
                    "traded; the builder refuses dates from 2012-01-03 until it is encoded"),
}
assert all(s["published"] <= CUT for s in SOURCES.values())
out = A.out or os.path.join(REPO, "retro", "facts", "WMB.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_wmb.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({k: v for k, v in CHECK.items() if v}, fh, ensure_ascii=False, indent=1)
print(f"{out}: {len(V)} vintages, {len(PR)} prints, {len(EG)} EPS guides, {len(DG)} display guides, {len(DV)} dividends, "
      f"{len(SOURCES)} sources; {sum(len(v) for v in CHECK.values())} quotes in {ck}")
for k in RT:
    print(k, RT[k]["values"], RT[k]["thresholds"])
for p in PR:
    print(p["quarter"], p["published"], p["sales_pct"], p["mid_pct"], p["ep_pct"], p["opm_bp"], p["ptm_bp"], p["eps_q"], p["eps_q_prior"],
          p["raw"]["dividend_q"])
for v in V:
    print(v["published"], v["basis"], v["eps_normalized"], v["eps_gaap"], v["revenue_usd_b"], v["diluted_shares_m"])
