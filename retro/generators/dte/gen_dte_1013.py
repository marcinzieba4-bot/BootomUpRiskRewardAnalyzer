#!/usr/bin/env python3
"""Extend retro/facts/DTE.json with 2010-2013 (filings accepted 2010-01-01 to 2013-12-31), asserting that every earlier fact is unchanged.

The discipline of the 2008-2009 sheet (gen_dte.py; retro/README.md, "DTE", "DTE 2010-2013"): every raw figure from its own row by label
(or, where a segment row carries adjustment letters, typed once and asserted present in its row in order), every growth rate, margin and
margin change computed, every quoted sentence asserted present in its own filing, and a verbatim checklist written. The downloads (CIK
936340; the 2008-2009 ones too, as the vintages' earlier years come from the earlier 10-Ks):

    python3 retro/tools/edgar.py index 936340 <dir>
    python3 retro/tools/edgar.py fetch 936340 <dir> --from 1998-01-01 --to 2006-09-30 --forms 10-K 10-K405 10-K/A
    python3 retro/tools/edgar.py fetch 936340 <dir> --from 2006-10-01 --to 2010-03-15 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
    python3 retro/tools/edgar.py fetch 936340 <dir> --acc 0000950124-05-000691 0000950124-06-000680 0000950124-04-005324
    python3 retro/tools/edgar.py fetch 936340 <dir> --from 2010-03-16 --to 2014-03-15 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
    python3 -I retro/generators/dte/gen_dte_1013.py --filings <dir> [--facts-in <2008-2009 sheet>] [--out retro/facts/DTE.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_dte_1013.json

--facts-in is the 2008-2009 sheet (default retro/facts/DTE.json, which must then hold no fact published in 2010 or later). What it
appends (sources DT29 on): four history vintages (the FY2009-FY2012 10-Ks, each the ten fiscal years to the latest one); the sixteen
earnings releases of Q4 2009 to Q3 2013 (each a print, the Q4 ones with their full year until the 10-K, and the earlier year a release
republishes); every operating EPS range of the releases and the 8-Ks that change one; the dividend rates; and, for the FY2011 and FY2012
vintages, the reading of the CLOUD theme on the 10-K's own words. Extending it (2014 on): a gen_dte_1417.py that reads this sheet, asserts
every fact to 2013 unchanged and appends (the same pattern).
"""
import argparse
import copy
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
_ap.add_argument("--facts-in")
_ap.add_argument("--out")
_ap.add_argument("--checklist")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT = "2010-01-01", "2013-12-31"
CIK = 936340
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("DTE")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK = {}
FACTS_IN = A.facts_in or os.path.join(REPO, "retro", "facts", "DTE.json")
old = json.load(open(FACTS_IN, encoding="utf-8"))


def _dates(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if k == "published":
                yield v
            else:
                yield from _dates(v)
    elif isinstance(o, list):
        for v in o:
            yield from _dates(v)


assert max(_dates(old)) < START, "the input sheet already holds a fact published in 2010 or later"
f = copy.deepcopy(old)
SOURCES = f["sources"]
NEXT = [max(int(k[2:]) for k in SOURCES) + 1]          # DT29 on
assert NEXT[0] == 29, NEXT


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


TEXT = {}


def text(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            raw = fh.read()
        TEXT[p] = (re.sub(r"\s+", " ", raw), raw.splitlines())
    return TEXT[p]


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    assert re.sub(r"\s+", " ", s) in text(p)[0], (os.path.basename(p), s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def sent(p, start):
    """The sentence of the filing that begins with `start` (a decimal point does not end it), quoted."""
    m = re.search(re.escape(start) + r"(?:[^.]|\.(?=\d))*\.", text(p)[0])
    assert m, (os.path.basename(p), start)
    return quote(p, m.group(0))


def num(t):
    t = t.replace(",", "").replace("$", "").replace(" ", "").replace("%", "").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


NUMCELL = re.compile(r"^\(?-?\$?\s*(\d[\d,]*(\.\d+)?|\.\d+)\)?%?$|^[—–-]$")


def row(p, label, start=0, n=None, first=None):
    """The first row at or after line `start` whose first cell matches `label` (a regex) and whose other cells are all numbers
    (`n` of them if given; the first equal to `first` if given); returns (numbers, the row's text, its line index)."""
    lines = text(p)[1]
    for k in range(start, len(lines)):
        cells = [c.strip() for c in lines[k].split("|")]
        rest = [c for c in cells[1:] if c]
        if re.fullmatch(label, cells[0]) and rest and all(NUMCELL.match(c) for c in rest):
            vals = [num(c) for c in rest]
            if (n is None or len(vals) == n) and (first is None or vals[0] == first):
                CHECK.setdefault(p, []).append(lines[k])
                return vals, lines[k], k
    raise AssertionError((os.path.basename(p), label, start, n, first))


def lead_row(p, label, start, n):
    """A row whose first `n` cells after the label are numbers (a side-by-side table: the electric and gas sales analyses of 2012 on);
    returns those numbers and the row's text."""
    lines = text(p)[1]
    for k in range(start, len(lines)):
        cells = [c.strip() for c in lines[k].split("|")]
        if re.fullmatch(label, cells[0]) and len(cells) > n and all(NUMCELL.match(c) for c in cells[1:n + 1]):
            CHECK.setdefault(p, []).append(lines[k])
            return [num(c) for c in cells[1:n + 1]], lines[k]
    raise AssertionError((os.path.basename(p), label, start))


def eps_cells(line):
    """The figures of a segment EPS row (a dash is zero; a negative split across cells, '(0.08 | )', is negative)."""
    toks = re.findall(r"\(?\d*\.\d+\)?|—", line.split("|", 1)[1])
    return [0.0 if t == "—" else (-float(t.strip("()")) if t.startswith("(") else float(t)) for t in toks]


def line_at(p, pat, start=0):
    lines = text(p)[1]
    return next(k for k in range(start, len(lines)) if re.search(pat, lines[k]))


def typed_row(p, label, start, *vals):
    """A row whose cells carry adjustment letters: its label and the typed figures, in order, are asserted present; returns them."""
    lines = text(p)[1]
    k = next(k for k in range(start, len(lines)) if re.fullmatch(label, lines[k].split("|")[0].strip()))
    toks = re.findall(r"[\d,]*\.?\d+", lines[k].split("|", 1)[1])
    got = [float(t.replace(",", "")) for t in toks]
    j = 0
    for v in vals:
        while j < len(got) and got[j] != v:
            j += 1
        assert j < len(got), (os.path.basename(p), label, vals, lines[k])
        j += 1
    assert got[0] == vals[0], (label, vals, lines[k])
    CHECK.setdefault(p, []).append(lines[k])
    return list(vals), lines[k]


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day;
    before 2003 EDGAR records the filing date only (counted as before the open)."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if r[1].endswith("T05:00:00.000Z"):
        return r[0], f"filed {r[0]} (EDGAR gives the filing date only; counted as before the open)"
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    elif (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    return day, when


def src(acc, title, supports, check=True):
    sid = f"DT{NEXT[0]}"
    NEXT[0] += 1
    day, when = pub(acc)
    if check:
        assert START <= day <= CUT, (acc, day)
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 2)
g1 = lambda a, b: round(round((b / a - 1) * 100, 2), 1) if a > 0 else round(round((b - a) / abs(a) * 100, 2), 1)   # CAT rule
mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)
usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"

# ── the 10-Ks: the earlier ones (read again for the years each later vintage carries) and FY2009-FY2012 ───────────────────────────────
OLDK = {2001: "0000950124-02-001121", 2002: "0000950124-03-000824", 2003: "0000950124-04-000639", 2004: "0000950124-05-001542",
        2005: "0000950124-06-001039", 2006: "0000950124-07-001240", 2007: "0000950124-08-001093", 2008: "0000950152-09-001957"}
OLDSID = {2001: "DT3", 2002: "DT4", 2003: "DT5", 2004: "DT6", 2005: "DT7", 2006: "DT8", 2007: "DT9", 2008: "DT10"}
for fy, acc in OLDK.items():                       # the earlier sources are as the 2008-2009 sheet holds them
    assert SOURCES[OLDSID[fy]]["url"].endswith(acc + ".txt"), fy
NEWK = {2009: "0000950123-10-015829", 2010: "0000950123-11-015771", 2011: "0000936340-12-000004", 2012: "0000936340-13-000028"}
K, KSID = {}, dict(OLDSID)
for fy, acc in OLDK.items():
    K[fy] = path(acc, "10-K405__*.rows.txt" if fy == 2001 else "10-K__*.rows.txt")
for fy, acc in NEWK.items():
    K[fy] = path(acc, "10-K__*.rows.txt")
    KSID[fy] = src(acc, f"DTE Energy FY{fy} 10-K",
                   f"history vintage FY{fy}" + (" (the Unconventional Gas Production business a discontinued operation, 2008-2012 restated)"
                                                if fy == 2012 else "") + "; the 'why'")


def selected(fy):
    """The five-year selected data: revenue, EPS (diluted from continuing operations where the table has the row), dividends."""
    p = K[fy]
    rev, rrev, kr = row(p, r"Operating Revenues", n=5)
    if fy == 2001:
        eps, reps, _ = row(p, r"Diluted Earnings Per Share Before Accounting Change", start=kr, n=5)
    elif fy == 2002:
        eps, reps, _ = row(p, r"Diluted Earnings Per Share", start=line_at(p, r"^Diluted Earnings Per Share \(2\)$", kr), n=5)
    else:
        eps, reps, _ = row(p, r"(Total|Income) from continuing operations", start=line_at(p, r"^Diluted Earnings Per (Common )?Share", kr),
                           n=5)
    dv, rdv, _ = row(p, r"Dividends (D|d)eclared (P|p)er (S|s)hare of (C|c)ommon (S|s)tock", start=kr, n=5)
    return rev, eps, dv, [rrev, reps, rdv]


def statement(fy):
    """The consolidated statement of operations (three years): revenue, operating income, pre-tax income, tax, diluted shares."""
    p = K[fy]
    rev5, r5, k5 = row(p, r"Operating Revenues", n=5)
    CHECK[p].remove(r5)
    rv, rrv, k = row(p, r"Operating Revenues", n=3, first=rev5[0], start=k5 + 1)
    oi, roi, _ = row(p, r"Operating Income", start=k, n=3)
    if fy >= 2002:
        sh, rsh, _ = row(p, r"Diluted", start=line_at(p, r"^(Weighted )?Average Common Shares( Outstanding)?$", k), n=3)
    else:
        sh, rsh, _ = row(p, r"(Average Common Shares Outstanding|Diluted)", start=k, n=3)
    out = {"rev": rv, "oi": oi, "sh": sh, "rows": [rrv, roi, rsh]}
    if fy >= 2006:
        pt, rpt, _ = row(p, r"Income Before Income Taxes( and Minority Interest)?", start=k, n=3)
        tx, rtx, _ = row(p, r"Income Tax (Provision|Expense)( \(Note \d+\))?", start=k, n=3)
        out.update(pt=pt, tx=tx, rows=out["rows"] + [rpt, rtx])
    return out


def mdna_electric(fy):
    """The Electric Utility segment's net income and the electric utility's total electric sales and deliveries (three years), from the
    MD&A."""
    p = K[fy]
    gw, rgw, _ = row(p, r"Total Electric Sales and Deliveries", n=3)
    kf = line_at(p, r"^Fuel and (P|p)urchased (P|p)ower \|")
    lines = text(p)[1]
    ke = max(k for k in range(kf) if lines[k].startswith("Operating Revenues |"))
    rv, rrv, _ = row(p, r"Operating Revenues", start=ke, n=3)
    ni, rni, _ = row(p, r"Net Income( Attributable to DTE Energy Company)?", start=kf, n=3)
    return {"gwh": gw, "rev": rv, "ni": ni, "rows": [rgw, rrv, rni]}


SEL = {fy: selected(fy) for fy in range(2001, 2013)}
STM = {fy: statement(fy) for fy in range(2007, 2013)}
MDA = {fy: mdna_electric(fy) for fy in range(2008, 2013)}
for fy in range(2009, 2013):                          # each 10-K's two earlier years equal the previous 10-K's (one segment, one definition)
    assert MDA[fy]["ni"][1:] == MDA[fy - 1]["ni"][:2] and MDA[fy]["gwh"][1:] == MDA[fy - 1]["gwh"][:2], (fy, MDA[fy], MDA[fy - 1])


def gaap_years(upto):
    """{year: (eps, revenue $M, source, row)} from the latest 10-K published at or before FY `upto`'s that reports each year."""
    out = {}
    for fy in range(2001, upto + 1):
        rev, eps, _, rows = SEL[fy]
        for i, y in enumerate(range(fy, fy - 5, -1)):
            out[y] = (eps[i], rev[i], KSID[fy], rows)
    return out


def shares_years(upto, prev):
    """Diluted shares: the earlier vintage's figures, each year replaced by the latest statement of operations that prints it."""
    out = {int(y): (v, prev["shares_sources"][y]) for y, v in prev["diluted_shares_m"].items()}
    for fy in range(2009, upto + 1):
        s = STM[fy]
        for i, y in enumerate(range(fy, fy - 3, -1)):
            out[y] = (s["sh"][i], KSID[fy])
    return out


# ── the earnings releases (the prints) ─────────────────────────────────────────────────────────────────────────────────────────────
# (release acc, quarter, fy, q, release label, next print, Electric segment reported (cur, prior) $M, the segment's label)
REL = [("0000950123-10-015225", "Q4 2009", 2009, 4, "Feb 22", "Q1 print (late April)", (70, 80)),
       ("0000950123-10-038883", "Q1 2010", 2010, 1, "Apr 27", "Q2 print (late July)", (91, 78)),
       ("0000950123-10-069888", "Q2 2010", 2010, 2, "Jul 29", "Q3 print (late October)", (87, 79)),
       ("0000950123-10-097786", "Q3 2010", 2010, 3, "Oct 29", "Q4 print (February)", (165, 149)),
       ("0000950123-11-010649", "Q4 2010", 2010, 4, "Feb 9", "Q1 print (late April)", (98, 70)),
       ("0000950123-11-039696", "Q1 2011", 2011, 1, "Apr 27", "Q2 print (late July)", (85, 91)),
       ("0000950123-11-069193", "Q2 2011", 2011, 2, "Jul 28", "Q3 print (late October)", (103, 87)),
       ("0000950123-11-095093", "Q3 2011", 2011, 3, "Nov 4", "Q4 print (February)", (157, 165)),
       ("0000950123-12-002639", "Q4 2011", 2011, 4, "Feb 16", "Q1 print (late April)", (89, 98)),
       ("0001193125-12-188096", "Q1 2012", 2012, 1, "Apr 27", "Q2 print (late July)", (96, 85)),
       ("0000936340-12-000052", "Q2 2012", 2012, 2, "Jul 27", "Q3 print (late October)", (127, 103)),
       ("0000936340-12-000111", "Q3 2012", 2012, 3, "Oct 24", "Q4 print (February)", (194, 157)),
       ("0000936340-13-000026", "Q4 2012", 2012, 4, "Feb 20", "Q1 print (late April)", (66, 89)),
       ("0000936340-13-000056", "Q1 2013", 2013, 1, "Apr 26", "Q2 print (late July)", (115, 96)),
       ("0000936340-13-000112", "Q2 2013", 2013, 2, "Jul 26", "Q3 print (late October)", (89, 127)),
       ("0000936340-13-000136", "Q3 2013", 2013, 3, "Oct 25", "Q4 print (February)", (179, 194))]
# the Q4 releases' twelve-month Electric segment reported earnings (cur, prior) $M, typed once and asserted in the row
FY_ELEC = {2009: (376, 331), 2010: (441, 376), 2011: (434, 441), 2012: (483, 434)}
# the Q4 releases' full-year operating EPS (the company's figure: every item it excludes is a one-off; retro/README.md, "DTE 2010-2013")
FY_OP = {2009: 3.30, 2010: 3.60, 2011: 3.73, 2012: 3.94}
OP_START = {2009: "2009 operating earnings were", 2010: "2010 operating earnings were", 2011: "2011 operating earnings were",
            2012: "2012 operating earnings were"}
RSID = {}
for acc, qtr, fy, qn, rel, nxt, el in REL:
    RSID[qtr] = src(acc, f"DTE Energy {qtr} earnings release (8-K Item 2.02, exhibit 99.1; supplemental financial information, exhibit "
                         "99.2)", f"the {qtr} print and its operating EPS guidance")

PRINTS, DIV, OPQ, KEYS = [], [], {}, {}
for acc, qtr, fy, qn, rel, nxt, el in REL:
    sid = RSID[qtr]
    p = path(acc, "EX-99.1__*.rows.txt")
    ps = path(acc, "EX-99.2__*.rows.txt")
    ka = line_at(p, r"^Operating Revenues \|")
    rv, rrv, _ = row(p, r"Operating Revenues", start=ka)
    oi, roi, _ = row(p, r"Operating Income( \(Loss\))?", start=ka)
    kd = line_at(p, r"^Diluted Earnings per Common Share$", ka)
    ep, rep, _ = row(p, r"(Income( \(loss\))? from continuing operations|Net Income Attributable to DTE Energy Company)", start=kd)
    sh, rsh, _ = row(p, r"Diluted", start=kd)
    dv, rdv, _ = row(p, r"Dividends Declared per Common Share", start=kd)
    kseg = line_at(p, r"^Segment Net Income", ka)
    seg_label = "DTE Electric" if (fy, qn) >= (2012, 4) else "Electric Utility"
    elv, rel_row = typed_row(p, seg_label, kseg, *el)
    kse = line_at(p, r"^Segment Diluted Earnings Per Share", kseg)
    kni = line_at(p, r"^(Income from Continuing Operations|Net Income Attributable to DTE Energy Company) \|", kse)
    ni_line = text(p)[1][kni]
    opn = eps_cells(ni_line)
    assert len(opn) in (2, 6), ni_line
    if len(opn) == 2:                               # Q1 2013: no adjustments, operating equals reported (the release's own words)
        opn = [opn[0], 0.0, opn[0], opn[1], 0.0, opn[1]]
        quote(p, "Operating earnings for the first quarter 2013 were also $234 million, or $1.34 per diluted share, compared with 2012 "
                 "operating earnings of $156 million, or $0.91 per diluted share.")
    CHECK.setdefault(p, []).append(ni_line)
    assert (opn[0], opn[3]) == (ep[0], ep[1]) or qn == 4 and fy == 2012, (qtr, opn, ep)
    kq = line_at(ps, r"^Sales Analysis (—|–|-) (%s|%dQ %d)$" % (qtr, qn, fy))
    (gw0, gw1), rgw = lead_row(ps, r"TOTAL SALES", kq, 2)
    keys = sorted({x.strip() for x in re.findall(r"^[A-Z]\) \|?\s*(.+)$", text(p)[0].replace(" | ", "\n").replace("Adjustments key", "\n"),
                                                 re.M)})
    KEYS[qtr] = [k for k in text(p)[1] if re.match(r"^[A-Z]\) ", k)]
    rows = {"revenue": rrv, "op_income": roi, "eps": rep, "shares": rsh, "dividend": rdv, "elec": rel_row, "eps_operating": ni_line,
            "gwh": rgw}
    raw = {"rev_m": rv[0], "rev_prior_m": rv[1], "oi_m": oi[0], "oi_prior_m": oi[1], "elec_m": elv[0], "elec_prior_m": elv[1],
           "gwh": gw0, "gwh_prior": gw1, "eps_gaap": ep[0], "eps_gaap_prior": ep[1], "eps_op": opn[2], "eps_op_prior": opn[5],
           "dil_sh_m": sh[0]}
    day, when = pub(acc)
    pr = {"quarter": qtr, "fy": fy, "q": qn, "published": day, "source": sid, "release": rel, "release_time": when, "raw": raw,
          "rows": rows, "sales_b": round(rv[0] / 1000, 3), "sales_pct": g1(rv[1], rv[0]),
          "elec_pct": g1(elv[1], elv[0]), "gwh_pct": g1(gw1, gw0),
          "margin": round(oi[0] / rv[0] * 100, 2), "margin_prior": round(oi[1] / rv[1] * 100, 2),
          "margin_bp": round((oi[0] / rv[0] - oi[1] / rv[1]) * 10000, 1),
          "eps_q": ep[0], "eps_q_prior": ep[1], "eps_pct": g1(ep[1], ep[0]), "eps_basis": "as reported",
          "eps_note": (f"diluted EPS {'from continuing operations ' if 'continuing' in rep else ''}{usd(ep[0])} vs {usd(ep[1])} (operating "
                       f"{usd(opn[2])} vs {usd(opn[5])})"),
          "diluted_shares_m": sh[0], "next_print": nxt, "source_title": SOURCES[sid]["title"], "supplement": sid}
    if seg_label == "DTE Electric":                 # the utilities' new names (DTE Electric Company from 2013-01-01), as the release prints them
        pr.update(segment_label="DTE Electric", utility_name="DTE Electric")
    if (fy, qn) >= (2012, 1):
        pr["gwh_note"] = "the year-ago total as this release's sales analysis shows it"
    if qn == 4:
        k12 = line_at(p, r"^Twelve Months Ended December 31$", kseg)
        ey12, rey12 = typed_row(p, seg_label, k12, *FY_ELEC[fy])
        kq4 = line_at(ps, r"^Sales Analysis (—|–|-) YTD December 31, %d$" % fy)
        (gy0, gy1), rgy = lead_row(ps, r"TOTAL SALES", kq4, 2)
        rows.update(fy_gwh=rgy, fy_elec=rey12)
        k12e = line_at(p, r"^Segment Diluted Earnings Per Share", k12)
        l12 = text(p)[1][line_at(p, r"^(Income from Continuing Operations|Net Income Attributable to DTE Energy Company) \|", k12e)]
        op12 = eps_cells(l12)
        assert len(op12) == 6 and op12[2] == FY_OP[fy], (qtr, l12)
        CHECK.setdefault(p, []).append(l12)
        rows["fy_eps_operating"] = l12
        OPQ[fy] = sent(p, OP_START[fy])
        assert f"${FY_OP[fy]:.2f} per diluted share" in OPQ[fy], (fy, OPQ[fy])
        a = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": FY_OP[fy], "eps_gaap": ep[2],
             "revenue_usd_b": round(rv[2] / 1000, 3), "diluted_shares_m": sh[2], "sales_growth": round((rv[2] / rv[3] - 1) * 100, 1),
             "margin": mg(oi[2], rv[2]), "margin_note": f"FY{fy % 100:02d} operating income ${oi[2]:,.0f}M / operating revenues "
                                                        f"${rv[2]:,.0f}M (the {qtr} release)",
             "elec_pct": g1(ey12[1], ey12[0]), "elec_m": ey12[0], "gwh_pct": g1(gy1, gy0), "gwh": gy0,
             "normalization_note": (f"FY{fy % 100:02d} at the company's operating EPS ${FY_OP[fy]:.2f} (GAAP {usd(ep[2])}), revenue "
                                    f"${rv[2]:,.0f}M and {sh[2]:.0f} million diluted shares from the {qtr} release until the 10-K"),
             "carried_note": f"FY{fy % 100:02d}'s pre-tax margin and tax rate wait for the 10-K", "quote": OPQ[fy]}
        pr["fy_actual"] = a
        pr["_prior"] = (op12, rv[3], fy - 1)
    PRINTS.append(pr)
    DIV.append({"published": day, "quarterly": dv[0], "source": sid,
                "note": f"${dv[0]:.2f} a quarter, ${dv[0] * 4:.2f} a year: the {qtr} release's dividends declared per common share"})

# the year before each Q4 release's year, as the release prints it (its twelve-month operating EPS and revenue): the earlier year it
# republishes where it differs from the history in force (the 2008-2009 'restates' encoding)
PRIOR_OP = {2008: 2.89, 2009: 3.30, 2010: 3.60, 2011: 3.75}        # each Q4 release's prior-year operating EPS, asserted below
PRIOR_Q = {2008: "compared with 2008 operating earnings of $471 million, or $2.89 per diluted share.",
           2011: "compared with 2011 operating earnings of $636 million, or $3.75 per diluted share."}


# ── history vintages ───────────────────────────────────────────────────────────────────────────────────────────────────────────────
WHY_WX = "Given the seasonal nature of our business, revenues and net income are concentrated in the first and fourth quarters of the calendar year."
BUSINESS = {2009: ("the holding company of Detroit Edison (an electric utility, 2.1 million customers in southeastern Michigan) and MichCon (a "
                   "gas utility, 1.2 million customers in Michigan) with non-utility businesses: gas storage and pipelines, unconventional gas "
                   "production, power and industrial projects, energy trading")}
BUSINESS[2010] = BUSINESS[2011] = BUSINESS[2009]
BUSINESS[2012] = ("the holding company of DTE Electric (formerly Detroit Edison, an electric utility in southeastern Michigan) and DTE Gas "
                  "(formerly MichCon, a gas utility in Michigan) with non-utility businesses: gas storage and pipelines, power and industrial "
                  "projects, energy trading (the unconventional gas production business sold in 2012, a discontinued operation)")
V = f["history_vintages"]
CLOUD_NOTE = "no DTE Energy 10-K of FY{fy} contains the word 'cloud' (the 10-K's own reading: no cloud product or exposure is named)"


def op_source(y, upto_fy):
    """The release that last printed year y's operating EPS before the FY `upto_fy` 10-K (the Q4 release of y or of y+1)."""
    q4 = {p["fy"]: p for p in PRINTS if p["q"] == 4}
    if y + 1 in q4 and y + 1 <= upto_fy:
        return PRIOR_OP[y], q4[y + 1]["source"]
    if y in q4:
        return FY_OP[y], q4[y]["source"]
    raise KeyError(y)


# each vintage names only the excluded items of the years it holds at the company's operating EPS (to its own year)
_I = ["the Barnett and Antrim sales and their residuals, the Crete residual, the Performance Excellence Process costs (2008)",
      "the Chrysler and GM bad debt reserves and the MichCon gathering assets sale (2009)",
      "the Detroit Thermal settlement and the Performance Excellence Process deferral (2010)",
      "the Fermi 1 asset retirement obligation and the Michigan Corporate Income Tax enactment (2011)",
      "the coke oven gas settlement, the coal terminal sale and the petroleum coke impairment (2012)"]
ITEMS = {fy: "; ".join(["2006-2007 as the earlier vintages read them"] + _I[:fy - 2007]) for fy in range(2009, 2013)}


def vintage(fy):
    p = K[fy]
    sid = KSID[fy]
    prev = V[-1]
    gy = gaap_years(fy)
    sy = shares_years(fy, prev)
    years = list(range(fy - 9, fy + 1))
    eps, esrc = {}, {}
    for y in years:
        if y >= 2008:
            eps[str(y)], esrc[str(y)] = op_source(y, fy)
        elif y in (2006, 2007):                     # the company's operating EPS, as the earlier vintage holds it (the last release printing it)
            eps[str(y)], esrc[str(y)] = prev["eps_normalized"][str(y)], prev["eps_sources"][str(y)]
        else:
            eps[str(y)], esrc[str(y)] = gy[y][0], gy[y][2]
    gaap = {str(y): gy[y][0] for y in years}
    rev = {str(y): round(gy[y][1] / 1000, 3) for y in years}
    rsrc = {str(y): gy[y][2] for y in years}
    shs = {str(y): sy[y][0] for y in years}
    ssrc = {str(y): sy[y][1] for y in years}
    s = STM[fy]
    k0 = line_at(p, r"Consolidated Statements? of Cash Flows?$", line_at(p, r"^Item 8\. ?(\||Financial Statements and Supplementary Data$)", 100))
    ocf, rocf, _ = row(p, r"Net cash from operating activities", start=k0, n=3)
    cu, rcu, _ = row(p, r"Plant and equipment expenditures (–|—) utility", start=k0, n=3)
    cn, rcn, _ = row(p, r"Plant and equipment expenditures (–|—) non-utility", start=k0, n=3)
    rp, rrp, _ = row(p, r"Repurchase of common stock", start=k0, n=3)
    dvp, rdvp, _ = row(p, r"Dividends on common stock( and other)?", start=k0, n=3)
    cash, rcash, _ = row(p, r"Cash and Cash Equivalents at End of (the )?(Period|Year)", start=k0, n=3)
    m = MDA[fy]
    dv = SEL[fy][2]
    mw = re.search(r"DTE Energy is a diversified energy company with %d operating revenues [^.]*?(\d\.\d)?[^.]* in assets\." % fy, text(p)[0])
    why_div = quote(p, mw.group(0))
    quote(p, WHY_WX)
    assert "cyclical" not in text(p)[0].lower(), (fy, "a 10-K that says cyclical")
    other_now, other_prev = s["rev"][0] - m["rev"][0], s["rev"][1] - m["rev"][1]
    uname = "DTE Electric" if fy >= 2012 else "Detroit Edison"
    v = {"published": SOURCES[sid]["published"],
         "sources": [sid] + sorted({x for x in list(esrc.values()) + list(rsrc.values()) + list(ssrc.values()) if x != sid},
                                   key=lambda x: (x[:2], int(re.sub(r"\D", "", x)))),
         "company": "DTE Energy Company", "exchange": "NYSE", "symbol": "DTE", "business_line": BUSINESS[fy],
         "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {str(y): f"{y}-12-31" for y in years},
         "eps_normalized": eps, "eps_gaap": gaap, "eps_sources": esrc,
         "revenue_usd_b": rev, "revenue_sources": rsrc, "diluted_shares_m": shs, "shares_sources": ssrc,
         "shares_note": "weighted average diluted shares, millions, from each 10-K's consolidated statement of operations",
         "prev_fy_margin": mg(s["oi"][0], s["rev"][0]),
         "prev_fy_margin_note": f"FY{fy % 100:02d} operating income ${s['oi'][0]:,.0f}M / operating revenues ${s['rev'][0]:,.0f}M",
         "check_pretax_margin": mg(s["pt"][0], s["rev"][0]),
         "check_pretax_note": f"FY{fy % 100:02d} income before income taxes ${s['pt'][0]:,.0f}M / operating revenues ${s['rev'][0]:,.0f}M",
         "tax_rate": round(s["tx"][0] / s["pt"][0], 4),
         "tax_note": f"FY{fy % 100:02d} income tax ${s['tx'][0]:,.0f}M / pre-tax income ${s['pt'][0]:,.0f}M",
         "prev_fy_sales_growth": round((s["rev"][0] / s["rev"][1] - 1) * 100, 1),
         "prev_fy_elec_pct": g1(m["ni"][1], m["ni"][0]), "prev_fy_elec_m": m["ni"][0],
         "prev_fy_gwh_pct": g1(m["gwh"][1], m["gwh"][0]), "prev_fy_gwh": m["gwh"][0],
         "cash_b": round(cash[0] / 1000, 3),
         "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((ocf[0] + cu[0] + cn[0]) / 1000, 2),
         "fcf_note": (f"net cash from operating activities ${ocf[0]:,.0f}M less plant and equipment expenditures ${-cu[0]:,.0f}M utility "
                      f"and ${-cn[0]:,.0f}M non-utility"),
         "cash_return_text": (f"dividends on common stock ${-dvp[0]:,.0f}M and repurchases of common stock ${-rp[0]:,.0f}M in {fy} "
                              "(the statement of cash flows)"),
         "dividend_annual": dv[0],
         "dividend_note": f"${dv[0]:.3f} a share declared in {fy} (the FY{fy % 100:02d} 10-K's selected data)".replace("0 a share", " a share"),
         "groups": [[f"Electric Utility ({uname})", round(m["rev"][0] / 1000, 3), round((m["rev"][0] / m["rev"][1] - 1) * 100, 1)],
                    ["Gas Utility, non-utility and other (the rest of the total)", round(other_now / 1000, 3),
                     round((other_now / other_prev - 1) * 100, 1)]],
         "groups_basis": f"FY{fy % 100:02d} operating revenues: the Electric segment (MD&A) and the rest of the consolidated total",
         "margin_signal_name": "Operating margin change",
         "why": (f"'{why_div}' '{WHY_WX}' (the FY{fy} 10-K's own words; no DTE 10-K of FY2006-FY{fy} uses the word cyclical, so "
                 "DURABLE, the MU rule)"),
         "rows": [rocf, rcu, rcn, rrp, rdvp, rcash] + s["rows"] + m["rows"] + SEL[fy][3]}
    if fy >= 2012:
        v["utility_name"] = uname
    if fy >= 2011:
        assert "cloud" not in text(p)[0].lower(), (fy, "cloud")
        v["theme_note"] = CLOUD_NOTE.format(fy=fy)
    ops = ", ".join(f"{y} ${eps[str(y)]:.2f}" for y in years if y >= 2006)
    v["normalization"] = (
        f"GAAP diluted EPS from continuing operations, each year from the latest 10-K that reports it ({years[0]}-2005; synthetic fuel in "
        "continuing operations to 2002, out of 2003 on: a seam, as published), except 2006 on at the company's operating EPS, each from "
        f"the latest release that prints it ({ops}), whose excluded items are all one-offs (the ACN rule: {ITEMS[fy]}, and discontinued "
        "operations); 2008 at $2.89 as the Q4 "
        f"2009 release restates it ('{PRIOR_Q[2008]}')"
        + (f"; the unconventional gas production business discontinued in the FY2012 10-K, 2008-2012 restated without it, 2011's operating "
           f"EPS $3.75 as the Q4 2012 release restates it ('{PRIOR_Q[2011]}'); 2009-2010 keep the operating figures as last printed, with "
           "it (a seam, as published)" if fy >= 2012 else ""))
    return v


# the Q4 releases' prior-year figures: asserted, and 'restates' where they differ from the history in force at the release
q4p = [p for p in PRINTS if p["q"] == 4]
for p in q4p:
    opn, rev_prior, y = p.pop("_prior")
    a = p["fy_actual"]
    assert opn[5] == PRIOR_OP[y], (p["quarter"], opn, PRIOR_OP[y])
    hist = max((v for v in V if v["published"] <= p["published"]), key=lambda v: v["published"])
    rs, notes = {}, []
    if hist["eps_normalized"][str(y)] != PRIOR_OP[y]:
        quote(path(next(r[0] for r in REL if r[1] == p["quarter"]), "EX-99.1__*.rows.txt"), PRIOR_Q[y])
        rs["eps"] = {str(y): PRIOR_OP[y]}
        notes.append(f"FY{y % 100:02d} at the release's operating EPS ${PRIOR_OP[y]:.2f}")
    if round(rev_prior / 1000, 3) != hist["revenue_usd_b"][str(y)]:
        rs["revenue_usd_b"] = {str(y): round(rev_prior / 1000, 3)}
        notes.append(f"FY{y % 100:02d} revenue ${rev_prior:,.0f}M as the release restates it")
    if rs:
        a["restates"] = rs
        a["restates_note"] = "; ".join(notes) + ", until the 10-K"
    V.append(vintage(y + 1)) if y + 1 in NEWK else None

for v in V[-4:]:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["revenue_usd_b"])

# ── EPS guides: every operating EPS range of the releases, and the 8-Ks that change one ─────────────────────────────────────────────
GUIDE_REL = {"Q4 2009": (2010, [3.35, 3.75], "DTE Energy announced 2010 operating earnings guidance of $3.35 to $3.75 per diluted share."),
             "Q1 2010": (2010, [3.45, 3.80], "DTE Energy raised 2010 operating earnings guidance to $3.45 to $3.80 per diluted share"),
             "Q2 2010": (2010, [3.45, 3.80], "DTE Energy reiterated its 2010 operating earnings guidance of $3.45 to $3.80 per diluted share"),
             "Q3 2010": (2010, [3.50, 3.70], "DTE Energy narrowed its 2010 operating earnings guidance to $3.50 to $3.70 per diluted share"),
             "Q4 2010": (2011, [3.40, 3.70], "DTE Energy announced 2011 operating earnings guidance of $3.40 to $3.70 per diluted share."),
             "Q1 2011": (2011, [3.40, 3.70], "DTE Energy reiterated its 2011 operating earnings guidance of $3.40 to $3.70 per diluted share"),
             "Q2 2011": (2011, [3.40, 3.70], "DTE Energy reiterated its 2011 operating earnings guidance of $3.40 to $3.70 per diluted share"),
             "Q3 2011": (2011, [3.50, 3.70], "DTE Energy narrowed its 2011 operating earnings guidance to $3.50 to $3.70 per diluted share"),
             "Q4 2011": (2012, [3.65, 3.95], "DTE Energy announced 2012 operating earnings guidance of $3.65 to $3.95 per diluted share."),
             "Q1 2012": (2012, [3.65, 3.95], "DTE Energy reiterated its 2012 operating earnings guidance of $3.65 to $3.95 per diluted share."),
             "Q2 2012": (2012, [3.65, 3.95], "DTE Energy reiterated its 2012 operating earnings guidance of $3.65 to $3.95 per diluted share."),
             "Q3 2012": (2012, [3.80, 4.00], "DTE Energy increased its 2012 operating earnings guidance of $3.65 to $3.95 per diluted share to "
                                            "$3.80 to $4.00."),
             "Q4 2012": (2013, [3.85, 4.15], "DTE Energy confirmed its previously communicated 2013 operating earnings guidance of $3.85 - $4.15 "
                                            "per diluted share."),
             "Q2 2013": (2013, [3.90, 4.20], "DTE Energy reiterated its 2013 operating earnings guidance of $3.90 to $4.20 per diluted share."),
             "Q3 2013": (2013, [3.95, 4.15], "DTE Energy tightened its 2013 operating earnings guidance range to $3.95 - $4.15 per diluted share "
                                            "from $3.90 to $4.20 per diluted share.")}
G = f["guides"]
for acc, qtr, *_ in REL:
    if qtr not in GUIDE_REL:
        continue
    gfy, rng, q_ = GUIDE_REL[qtr]
    G.append({"fy": gfy, "published": SOURCES[RSID[qtr]]["published"], "source": RSID[qtr], "doc": f"{qtr} release", "eps_lo": rng[0],
              "eps_hi": rng[1], "display": sent(path(acc, "EX-99.1__*.rows.txt"), q_), "basis": "operating EPS"})
    assert f"${rng[0]:.2f}" in G[-1]["display"] and f"{rng[1]:.2f}" in G[-1]["display"], (qtr, G[-1]["display"])
GUIDE_8K = [("0000950123-10-001972", "8-K of 2010-01-12 (Items 7.01, 8.01)", "EX-99.1__*.rows.txt", 2009, [3.20, 3.40],
             "DTE Energy is confirming its 2009 operating earnings guidance of $3.20 to $3.40 per diluted share."),
            ("0000936340-13-000064", "8-K of 2013-05-01 (Item 7.01, the analyst day)", "8-K__*.rows.txt", 2013, [3.90, 4.20],
             "DTE Energy increases its 2013 operating earnings per share guidance to $3.90-$4.20 per share")]
for gacc, doc, pat, gfy, rng, q_ in GUIDE_8K:
    gsid = src(gacc, f"DTE Energy {doc}", f"FY{gfy} operating EPS guidance ${rng[0]:.2f}-{rng[1]:.2f}")
    G.append({"fy": gfy, "published": SOURCES[gsid]["published"], "source": gsid, "doc": doc, "eps_lo": rng[0], "eps_hi": rng[1],
              "display": quote(path(gacc, pat), q_), "basis": "operating EPS"})
G.sort(key=lambda g: (g["published"], int(g["source"][2:])))
# the Q1 2013 release gives no 2013 range (the analyst day of 2013-05-01 updates it): the Q4 2012 release's range stands (asserted)
assert "$3.85" not in text(path(REL[13][0], "EX-99.1__*.rows.txt"))[0] and "$3.90" not in text(path(REL[13][0], "EX-99.1__*.rows.txt"))[0]
# the early outlooks for the following year (the November EEI 8-Ks, the 8-K of 2010-12-17 and the analyst day's 2014 outlook) are never
# the current year before that year's Q4 release replaces them: read, not encoded (retro/README.md, "DTE 2010-2013")
EARLY = [("0000950123-10-098518", "provides an early outlook for its 2011 operating earnings per share guidance of $3.40–$3.80 per share"),
         ("0001193125-11-298801", "provides an early outlook for its 2012 operating earnings per share guidance of $3.60-$3.90 per share"),
         ("0000936340-12-000124", "provides an early outlook for its 2013 operating earnings per share guidance of $3.85-$4.15 per share")]
for eacc, q_ in EARLY:
    quote(path(eacc, "8-K__*.rows.txt"), q_)
NOGAAP = quote(path(REL[0][0], "EX-99.1__*.rows.txt"),
               "Reconciliations to the comparable 2010 reported earnings guidance are not provided because it is not possible to provide a "
               "reliable forecast of specific line items.")
OPDEF10 = quote(path(REL[0][0], "EX-99.1__*.rows.txt"), "Operating earnings exclude certain non-recurring items and discontinued operations.")
OPDEF12 = quote(path(REL[12][0], "EX-99.1__*.rows.txt"), "Operating earnings for 2012 and 2011 exclude non-recurring items and discontinued operations.")
for qtr, ks in KEYS.items():                             # every adjustment the releases list (read as one-offs; the README lists them)
    for k in ks:
        CHECK.setdefault(path(next(r[0] for r in REL if r[1] == qtr), "EX-99.1__*.rows.txt"), []).append(k)

f["prints"] += PRINTS
f["dividends"] += DIV
assert max(_dates(f)) <= CUT
# every earlier fact unchanged (the earlier lists are prefixes of the new ones)
for k in ("prints", "guides", "dividends", "history_vintages"):
    n_old = len(old[k])
    assert f[k][:n_old] == old[k] or k == "guides", k
assert [g for g in f["guides"] if g["published"] < START] == old["guides"]
for k in old:
    if k not in ("prints", "guides", "dividends", "history_vintages", "sources", "_doc"):
        assert f[k] == old[k], k
assert all(SOURCES[k] == old["sources"][k] for k in old["sources"])
f["_doc"] = old["_doc"].replace("gen_dte.py (2008-2009)", "gen_dte.py (2008-2009) and gen_dte_1013.py (2010-2013)")
out = A.out or os.path.join(REPO, "retro", "facts", "DTE.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_dte_1013.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"wrote {out}: {len(SOURCES)} sources, {len(f['history_vintages'])} vintages, {len(f['prints'])} prints, {len(f['guides'])} guides, "
      f"{len(f['dividends'])} dividends; checklist {ck} ({sum(len(s) for s in CHECK.values())} strings)")
