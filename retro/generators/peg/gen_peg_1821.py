#!/usr/bin/env python3
"""Extend retro/facts/PEG.json with 2018-2021 (filings accepted 2018-01-01 to 2021-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_peg.py, gen_peg_1013.py and gen_peg_1417.py: only PSEG's consolidated figures and per-share data are
read from the combined filings (each statement asserted directly under the "PUBLIC SERVICE ENTERPRISE GROUP INCORPORATED" heading);
each raw figure is read from its own labelled row (the row text is kept in the fact and written to the verbatim checklist); every rate,
margin and change is computed, never typed; every quoted sentence is asserted present in its own filing word for word. The releases keep
the 2016-2017 layout: no subsidiary table, the shares and the per-share net income and operating earnings from the "Consolidated
Operating Earnings (non-GAAP) Reconciliation", the year's reconciling items pre-tax with one income-tax line (and from Q4 2017 a separate
"Tax Reform" line, after tax); the consolidating statements' columns are located from their own header row, never by position. The FY2020
10-K omits Item 6, so its vintage takes the statement of operations' three years and carries the rest (the ACN FY21 rule). From the Q1
2019 10-Q the dividend is the statement of stockholders' equity's "Cash Dividends at $X per share" for the quarter (the statement of
operations no longer prints it). Only filings accepted on or before 2021-12-31 are read. The downloads (keep them outside the repo,
e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 788784 <dir>
    python3 retro/tools/edgar.py fetch 788784 <dir> --from 2017-12-01 --to 2021-12-31 --forms 8-K 8-K/A 10-Q 10-K 10-K/A

    python3 -I retro/generators/peg/gen_peg_1821.py --filings <dir> [--facts-in <2008-2017 sheet>] [--out retro/facts/PEG.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_peg_1821.json

--facts-in is the 2008-2017 sheet gen_peg_1417.py writes (default: retro/facts/PEG.json, which must then hold 2008-2017 only). What the
batch reads and decides is in retro/README.md, "PEG 2018-2021". Later ranges append the same way (a gen_peg_2226.py reading this sheet),
keeping every source id and fact written here.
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
START, CUT = "2018-01-01", "2021-12-31"
CIK = 788784
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("PEG")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "PEG.json"), encoding="utf-8"))
assert all(s["published"] <= "2017-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2017 sheet"
assert any(s["published"] >= "2017-01-01" for s in old["sources"].values()), "--facts-in must hold 2014-2017"
f = copy.deepcopy(old)
CHECK = {}
TEXT = {}
HEAD = "PUBLIC SERVICE ENTERPRISE GROUP INCORPORATED"


def path(acc, pat):
    hits = [h for h in glob.glob(os.path.join(SP, "*", acc, pat)) if not h.endswith(".htm")]
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def text(p):
    if p not in TEXT:
        raw = open(p, encoding="utf-8", errors="replace").read()
        TEXT[p] = (re.sub(r"\s+", " ", raw), raw.splitlines())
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


NUMCELL = re.compile(r"^\(?-?\$?\s*(\d[\d,]*(\.\d+)?|\.\d+)\)?%?$|^[—–-]$")
NOTE = re.compile(r"^(\([A-Za-z]\))+$")


def cells_of(line):
    line = re.sub(r"\(\$ \| ([\d.,]+)\)", r"(\1)", line)
    line = re.sub(r"\$ \| ", "", line)
    line = re.sub(r"\$ (?=[\d(])", "", line)
    return [c.strip() for c in line.split("|")]


def row(p, label, anchor=None, after=None, n=None, start=0, stop=None):
    """The first row of a converted filing whose label matches `label` (a regex on the first cell), at or after `start` and the
    first line matching `anchor` (then `after`), whose other cells are numbers (footnote markers dropped); returns (numbers, the
    row's text, its line index). The row goes to the checklist."""
    lines = text(p)[1]
    i = start
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(lines)) if re.search(a, lines[k]))
    for k in range(i, stop if stop is not None else len(lines)):
        cells = cells_of(lines[k])
        rest = [c for c in cells[1:] if c and not NOTE.match(c)]
        if re.fullmatch(label, cells[0]) and rest and all(NUMCELL.match(c) for c in rest):
            vals = [num(c) for c in rest]
            if n is None or len(vals) == n:
                CHECK.setdefault(p, []).append(lines[k])
                return vals, lines[k], k
    raise AssertionError((os.path.basename(p), label, anchor, after))


def peg_anchor(p, heading):
    """The line index of the first `heading` directly under PSEG's own heading (the combined filing's first set)."""
    lines = text(p)[1]
    for k in range(1, len(lines)):
        if re.search(heading, lines[k]) and lines[k - 1].strip() == HEAD:
            return k
    raise AssertionError((os.path.basename(p), heading))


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


def src(sid, acc, title, supports):
    assert sid not in f["sources"], sid
    day, when = pub(acc)
    f["sources"][sid] = {"published": day, "filed": when, "title": title,
                         "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt",
                         "supports": supports}
    return sid


g1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)   # over a loss's |value| (CAT)
mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)
usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
musd = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"

# ── sources (PG100 on; PG1-PG99 are the 2008-2017 sheet's, kept as they are) ──
K = [("PG100", "0000788784-18-000004", 2017, "10-K__pseg201710kq4.rows.txt"),
     ("PG101", "0000788784-19-000005", 2018, "10-K__pseg201810k.rows.txt"),
     ("PG102", "0000788784-20-000004", 2019, "10-K__pseg201910k.rows.txt"),
     ("PG103", "0000788784-21-000007", 2020, "10-K__pseg-20201231.rows.txt")]
for sid, acc, fy, _ in K:
    src(sid, acc, f"Public Service Enterprise Group FY{fy} 10-K",
        f"history vintage FY{fy} ({'selected data, ' if fy < 2020 else ''}statement of operations and cash flows, the segment note); "
        "the 'why' and the theme readings")
REL = [("PG104", "0001193125-18-054974", "Q4 2017", 2017, 4, "Feb 23", "Q1 print (late April)", "December 31"),
       ("PG105", "0001193125-18-141096", "Q1 2018", 2018, 1, "Apr 30", "Q2 print (late July)", "March 31"),
       ("PG106", "0001193125-18-234016", "Q2 2018", 2018, 2, "Aug 1", "Q3 print (late October)", "June 30"),
       ("PG107", "0001193125-18-311364", "Q3 2018", 2018, 3, "Oct 30", "Q4 print (February)", "September 30"),
       ("PG108", "0001193125-19-052958", "Q4 2018", 2018, 4, "Feb 27", "Q1 print (early May)", "December 31"),
       ("PG109", "0001193125-19-133980", "Q1 2019", 2019, 1, "May 2", "Q2 print (late July)", "March 31"),
       ("PG110", "0001193125-19-206292", "Q2 2019", 2019, 2, "Jul 30", "Q3 print (late October)", "June 30"),
       ("PG111", "0001193125-19-279757", "Q3 2019", 2019, 3, "Oct 31", "Q4 print (February)", "September 30"),
       ("PG112", "0001193125-20-049323", "Q4 2019", 2019, 4, "Feb 26", "Q1 print (early May)", "December 31"),
       ("PG113", "0001193125-20-131833", "Q1 2020", 2020, 1, "May 4", "Q2 print (late July)", "March 31"),
       ("PG114", "0001193125-20-205292", "Q2 2020", 2020, 2, "Jul 31", "Q3 print (late October)", "June 30"),
       ("PG115", "0001193125-20-281836", "Q3 2020", 2020, 3, "Oct 30", "Q4 print (February)", "September 30"),
       ("PG116", "0001193125-21-058671", "Q4 2020", 2020, 4, "Feb 26", "Q1 print (early May)", "December 31"),
       ("PG117", "0001193125-21-150971", "Q1 2021", 2021, 1, "May 5", "Q2 print (early August)", "March 31"),
       ("PG118", "0001193125-21-234118", "Q2 2021", 2021, 2, "Aug 3", "Q3 print (early November)", "June 30"),
       ("PG119", "0001193125-21-316411", "Q3 2021", 2021, 3, "Nov 2", "Q4 print (February)", "September 30")]
for sid, acc, qtr, *_ in REL:
    src(sid, acc, f"PSEG {qtr} earnings release (8-K exhibit 99)", f"the {qtr} print and its operating EPS guidance")
TENQ = [("PG120", "0000788784-18-000007", "Q1 2018"), ("PG121", "0000788784-18-000022", "Q2 2018"),
        ("PG122", "0000788784-18-000026", "Q3 2018"), ("PG123", "0000788784-19-000009", "Q1 2019"),
        ("PG124", "0000788784-19-000028", "Q2 2019"), ("PG125", "0000788784-19-000032", "Q3 2019"),
        ("PG126", "0000788784-20-000010", "Q1 2020"), ("PG127", "0000788784-20-000029", "Q2 2020"),
        ("PG128", "0000788784-20-000033", "Q3 2020"), ("PG129", "0000788784-21-000012", "Q1 2021"),
        ("PG130", "0000788784-21-000034", "Q2 2021"), ("PG131", "0001628280-21-021195", "Q3 2021")]
for sid, acc, q in TENQ:
    src(sid, acc, f"Public Service Enterprise Group {q} 10-Q (condensed consolidated statements of operations and of stockholders' equity)",
        f"the {q} quarter's dividends per share")
# the two 8-Ks of 2021 that restate or affirm the year's operating EPS range outside a release (each Item 7.01 or 8.01 exhibit of the range
# was scanned for an EPS range; the others repeat a release's range for the same year)
G8K = [("PG132", "0001193125-21-246157", "8-K of 2021-08-13 (PSEG Fossil sale agreement)", "EX-99.1__*.rows.txt"),
       ("PG133", "0001193125-21-283103", "8-K of 2021-09-27 (2021 investor conference)", "EX-99__*.rows.txt")]
for sid, acc, title, _ in G8K:
    src(sid, acc, f"PSEG {title}, exhibit 99", "an operating EPS range (no field: the NDT/MTM basis)")

# ── the prints: the release's own subsidiary table and consolidating statements of operations ──
END = lambda end, y: re.compile(rf"(For the )?(Quarter|Three Months) Ended {end}, {y}")
FYEND = lambda y: re.compile(rf"(For the )?(Twelve Months|Year)[ -]Ended December 31, {y}")
BOUND = re.compile(r"^((For the )?(Quarter|Three Months|Six Months|Nine Months|Twelve Months|Year)[ -]Ended .*\d{4}|Attachment \d+)$")


def block(p, pat, start):
    """A consolidating statement block's PSEG, PSEG Power and PSE&G columns: revenues, operating income, operating earnings and income
    from continuing operations. The header row (the line starting 'PSEG |' within four lines of the period label) names the columns;
    PSEG Power's is the one containing 'POWER', PSE&G's is 'PSE&G'."""
    lines = text(p)[1]
    k = next(i for i in range(start, len(lines)) if pat.fullmatch(lines[i].strip()))
    kh = next(i for i in range(k + 1, k + 5) if lines[i].startswith("PSEG |"))
    hdr = [c.strip() for c in lines[kh].split("|")]
    assert hdr[0] == "PSEG" and hdr.count("PSE&G") == 1 and sum("POWER" in c.upper() for c in hdr) == 1, hdr
    ip, ig = next(i for i, c in enumerate(hdr) if "POWER" in c.upper()), hdr.index("PSE&G")
    kend = next((i for i in range(kh + 1, len(lines)) if BOUND.match(lines[i].strip())), len(lines))
    n = len(hdr)
    rv, rr, kr = row(p, "OPERATING REVENUES", start=kh + 1, n=n, stop=kend)
    oi, ro, _ = row(p, r"OPERATING INCOME( \(LOSS\))?", start=kr, n=n, stop=kend)
    oe, roe, _ = row(p, r"OPERATING EARNINGS( \(LOSS\))?( \(non-GAAP\))?", start=kr, n=n, stop=kend)
    try:
        ic, ri, _ = row(p, r"INCOME( \(LOSS\))? FROM CONTINUING OPERATIONS(/NET INCOME)?", start=kr, n=n, stop=kend)
    except AssertionError:          # no discontinued operations in the period: net income is the income from continuing operations
        assert not any("Discontinued" in lines[i] for i in range(kr, kend)), (os.path.basename(p), pat.pattern)
        ic, ri, _ = row(p, r"NET INCOME( \(LOSS\))?", start=kr, n=n, stop=kend)
    return {"rev": rv[0], "oi": oi[0], "cont": ic[0], "power": ic[ip], "pseg": ic[ig], "power_op": oe[ip], "pseg_op": oe[ig],
            "rows": [rr, ro, ri, roe], "k": kend, "header": lines[kh]}


GAAPROW = r"(Income( \(Loss\))? from Continuing Operations(/Net Income)?|Net Income)"
PRINTS, RECURRING, OFFS = [], {}, {}
for sid, acc, qtr, fy, qn, rel, nxt, end in REL:
    p = path(acc, "EX-99__*.rows.txt")
    lines = text(p)[1]
    ncol = 2 if qn == 1 else 4
    subt = [k for k, l in enumerate(lines) if l.strip() in ("Operating Earnings and Per Share Results by Subsidiary", "Results by Subsidiary")]
    assert not any("Discontinued Operations" in l for l in lines), (qtr, "discontinued operations: decide the continuing basis first")
    if subt:     # the subsidiary table (to Q2 2016): operating and GAAP EPS, the shares, the subsidiaries' operating earnings
        ka = subt[0]
        pw, rpw, _ = row(p, r"PSEG Power( ?\(a\))?", start=ka, n=ncol)
        gs, rgs, _ = row(p, "PSE&G", start=ka, n=ncol)
        sh, rsh, ksh = row(p, r"Fully Diluted Average Shares Outstanding \(in Millions\)", start=ka, n=ncol)
        eo, reo, keo = row(p, r"Operating Earnings( ?\(a\))?", start=ksh, n=ncol)
        eg, reg, keg = row(p, GAAPROW, start=keo, n=ncol)
    else:        # (Q3 2016 on) no subsidiary table: the 'Consolidated Operating Earnings (non-GAAP) Reconciliation' gives the shares and
                 # the per-share net income and operating earnings
        ka = next(k for k, l in enumerate(lines) if re.fullmatch(r"Consolidated Operating Earnings( \(non-GAAP\))? Reconciliation", l.strip()))
        # the column count from the table's own year row (from Q1 2018 a Q1 table adds the last full year: three columns)
        kyr = next(k for k in range(ka, ka + 6) if re.fullmatch(r"(Reconciling Items \| )?\d{4}( \| \d{4})+", lines[k].strip()))
        yrow = lines[kyr]
        ncol = len(re.findall(r"\d{4}", yrow))
        assert ncol in ((2, 3) if qn == 1 else (4,)), (qtr, yrow)
        sh, rsh, ksh = row(p, r"(PSEG )?Fully Diluted Average Shares Outstanding \(in millions\)( ?\([a-z]\))?", start=ka, n=ncol)
        eg, reg, keg = row(p, r"Net Income( \(Loss\))?", start=ksh, n=ncol)
        eo, reo, keo = row(p, r"Operating Earnings \(non-GAAP\)", start=keg, n=ncol)
        rpw = rgs = None
    cur = block(p, END(end, fy), ka if subt else 0)
    pri = block(p, END(end, fy - 1), cur["k"])
    # the subsidiaries' income from continuing operations (GAAP), as operating earnings leave out the NDT fund's and MTM results (the
    # 2009 encoding); the operating earnings are asserted equal to the subsidiary table where there is one
    if subt:
        assert (cur["power_op"], cur["pseg_op"], pri["power_op"], pri["pseg_op"]) == (pw[0], gs[0], pw[1], gs[1]), (qtr, "subsidiary table")
    else:
        rpw, rgs = cur["rows"][3], pri["rows"][3]
        assert abs(cur["cont"] / sh[0] - eg[0]) < 0.01 and abs(pri["cont"] / sh[1] - eg[1]) < 0.011, (qtr, "net income per share")
    excl = re.search(r"Operating Earnings exclude[^.]*\.", text(p)[0])
    assert excl and re.search(r"NDT|Nuclear Decommissioning Trust", excl.group(0)), (qtr, "the operating earnings definition")
    RECURRING[sid] = quote(p, excl.group(0))
    raw = {"rev_m": cur["rev"], "rev_prior_m": pri["rev"], "oi_m": cur["oi"], "oi_prior_m": pri["oi"],
           "power_m": cur["power"], "power_prior_m": pri["power"], "pseg_m": cur["pseg"], "pseg_prior_m": pri["pseg"],
           "eps_op_q": eo[0], "eps_op_q_prior": eo[1], "eps_gaap_q": eg[0], "eps_gaap_q_prior": eg[1], "dil_sh_m": sh[0]}
    pr = {
        "quarter": qtr, "fy": fy, "q": qn, "published": f["sources"][sid]["published"], "source": sid, "release": rel,
        "release_time": f["sources"][sid]["filed"], "raw": raw,
        "rows": {"revenue": cur["rows"][0], "revenue_prior": pri["rows"][0], "op_income": cur["rows"][1], "op_income_prior": pri["rows"][1],
                 "continuing": cur["rows"][2], "continuing_prior": pri["rows"][2], "sub_operating": cur["rows"][3],
                 "sub_operating_prior": pri["rows"][3], "eps_operating": reo, "eps_gaap": reg,
                 "shares": rsh, "power_operating": rpw, "pseg_operating": rgs},
        "sales_b": round(cur["rev"] / 1000, 3), "sales_pct": g1(pri["rev"], cur["rev"]),
        "opm": mg(cur["oi"], cur["rev"]), "opm_bp": round((mg(cur["oi"], cur["rev"]) - mg(pri["oi"], pri["rev"])) * 100, 1),
        "power_pct": g1(pri["power"], cur["power"]), "pseg_pct": g1(pri["pseg"], cur["pseg"]),
        "eps_q": eg[0], "eps_q_prior": eg[1], "eps_pct": g1(eg[1], eg[0]), "diluted_shares_m": sh[0], "eps_basis": "reported",
        "sales_note": (f"operating revenues ${cur['rev']:,.0f}M vs ${pri['rev']:,.0f}M, operating income ${cur['oi']:,.0f}M vs "
                       f"${pri['oi']:,.0f}M (the release's consolidating statement of operations)"),
        "seg_basis": "income from continuing operations",
        "seg_note": (f"income from continuing operations (GAAP): PSEG Power ${cur['power']:,.0f}M vs ${pri['power']:,.0f}M, PSE&G "
                     f"${cur['pseg']:,.0f}M vs ${pri['pseg']:,.0f}M (their operating earnings ${cur['power_op']:,.0f}M and "
                     f"${cur['pseg_op']:,.0f}M leave out the NDT fund's and MTM results)"),
        "eps_note": (f"GAAP from continuing operations {usd(eg[0])} vs {usd(eg[1])} (operating {usd(eo[0])} vs {usd(eo[1])}, which "
                     "also excludes the NDT fund's and MTM results, recurring marks)"),
        "next_print": nxt, "source_title": f["sources"][sid]["title"]}
    if qn == 4:      # the release's full year, until the 10-K: GAAP EPS from continuing operations (the 2009 basis)
        cy = block(p, FYEND(fy), pri["k"])
        py = block(p, FYEND(fy - 1), cy["k"])
        # the one-off tests on the release's listed reconciling items for the year (the reconciliation attachment's dollar section),
        # NDT and MTM left out as recurring; after tax to Q4 2015, pre-tax with one tax line for all the items from 2016 (the pre-tax sum
        # is then tested as an upper bound of the items' after-tax effect)
        k12 = kyr + 1                    # the reconciliation's rows start below its year row (no subsidiary table in this range)
        k12e = next(k for k in range(k12, len(lines)) if re.match(r"^(PSEG )?Fully Diluted Average Shares", lines[k]))
        items = []
        first = next(cells_of(lines[k])[0] for k in range(k12 + 1, k12e) if len(cells_of(lines[k])) >= 5
                     and all(NUMCELL.match(x) for x in cells_of(lines[k])[1:] if x))
        assert re.match(r"(Non-GAAP )?Operating Earnings|Net Income", first), (qtr, first)
        addback = first.startswith("Net Income")
        for k in range(k12, k12e):
            c = cells_of(lines[k])
            vals = [x for x in c[1:] if x]
            if len(vals) in (4, 5) and all(NUMCELL.match(x) for x in vals) and not re.search(
                    r"^(Non-GAAP )?Operating Earnings|^Net Income|NDT|Nuclear Decommissioning|Fund Related|Mark-to-Market|MTM|^Income Taxes", c[0]):
                v_ = num(vals[2])
                # the sign as an effect on net income: a table that runs from net income to operating earnings adds the items back
                # (a charge positive), one that runs from operating earnings to net income shows their effect; each item is pre-tax
                # where its label says so (the one income-tax line covers them), else after tax (from Q4 2017 the 'Tax Reform' line)
                if v_:              # a row with no amount for the year ('—') is not one of the year's items
                    items.append((c[0], -v_ if addback else v_, ", pre-tax" in c[0]))
                    CHECK.setdefault(p, []).append(lines[k])
        assert items, (qtr, "no listed one-off for the year")
        # the AAPL FY2002 test: charges larger than the year's income (reported EPS under half the EPS without them); its mirror:
        # benefits larger than the year's income without them (reported EPS over double the EPS without them). A pre-tax amount bounds
        # its after-tax effect from above, so each test is run at its own most adverse bound: net charges with every charge at its
        # stated amount and only after-tax benefits set against them; net benefits with every benefit at its stated amount and the
        # charges at nil
        ch_hi = -sum(v for _, v, _t in items if v < 0) - sum(v for _, v, t in items if v > 0 and not t)
        bn_hi = sum(v for _, v, _t in items if v > 0)
        assert not ch_hi > cy["cont"] and not bn_hi > cy["cont"] - bn_hi, (qtr, "a one-off test is met", items)
        OFFS[fy] = (items, ch_hi, bn_hi, cy["cont"])
        pr["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": eg[2], "eps_gaap": eg[2],
                           "revenue_usd_b": round(cy["rev"] / 1000, 3), "diluted_shares_m": sh[2],
                           "sales_growth": round((cy["rev"] / py["rev"] - 1) * 100, 1),
                           "rows": cy["rows"][:1] + py["rows"][:1],
                           "normalization_note": (f"FY{fy % 100:02d} GAAP from continuing operations {usd(eg[2])} (operating "
                                                  f"{usd(eo[2])}, which also excludes the NDT fund's and MTM results), operating "
                                                  f"revenues ${cy['rev']:,.0f}M and {sh[2]:.0f} million diluted shares from the {qtr} "
                                                  "release until the 10-K")}
    PRINTS.append(pr)
assert [p["fy_actual"]["eps_normalized"] for p in PRINTS if p["q"] == 4] == [3.10, 2.83, 3.33, 3.76], "the Q4 releases' GAAP years"

# ── dividends: each 10-Q's dividends per share for the quarter: the statement of operations' 'DIVIDENDS PAID PER SHARE OF COMMON STOCK'
# to Q3 2018, then (the row dropped from the Q1 2019 10-Q) the statement of stockholders' equity's 'Cash Dividends at $X per share on
# Common Stock' in its first block, the quarter's three months (asserted: the block runs to the quarter's own balance date) ──
QEND = {"Q1": "March 31", "Q2": "June 30", "Q3": "September 30"}
DIV = []
for sid, acc, q in TENQ:
    p = path(acc, "10-Q__*.rows.txt")
    lines = text(p)[1]
    try:
        ks = peg_anchor(p, r"^CONDENSED CONSOLIDATED STATEMENTS OF OPERATIONS")
        dv, rd_, _ = row(p, "DIVIDENDS PAID PER SHARE OF COMMON STOCK", start=ks, stop=ks + 60)
        dq, how = dv[0], "dividends paid per share for the quarter (statement of operations)"
    except AssertionError:
        assert int(q[3:]) >= 2019, (q, "the statement of operations' dividend row")
        ke = peg_anchor(p, r"^CONDENSED CONSOLIDATED STATEMENTS OF STOCKHOLDERS. EQUITY")
        kd = next(k for k in range(ke, ke + 40) if re.match(r"^Cash Dividends at \$[\d.]+ per share on Common Stock \|", lines[k]))
        kb = next(k for k in range(kd, kd + 10) if lines[k].startswith("Balance as of"))
        assert lines[kb].startswith(f"Balance as of {QEND[q[:2]]}, {q[3:]} |"), (q, lines[kb][:60])
        kb0 = next(k for k in range(kd, ke, -1) if lines[k].startswith("Balance as of"))
        assert q[:2] == "Q1" or lines[kb0].startswith(f"Balance as of {QEND['Q' + str(int(q[1]) - 1)]}, {q[3:]} |"), (q, "a three-month block")
        rd_ = lines[kd]
        CHECK.setdefault(p, []).append(rd_)
        dq = float(re.match(r"^Cash Dividends at \$([\d.]+) per share", rd_).group(1))
        how = "cash dividends per share for the quarter (statement of stockholders' equity)"
    DIV.append({"published": f["sources"][sid]["published"], "quarterly": dq, "source": sid, "row": rd_,
                "note": f"${dq:g} a quarter, ${dq * 4:g} a year: the {q} 10-Q's {how}"})

# ── the history vintages (FY2017-FY2020 10-Ks): GAAP diluted EPS from continuing operations from 2009, each year from the latest 10-K
# that reports it (the 2010-2013 rule: the company's operating earnings also exclude the NDT fund's and MTM results, recurring marks);
# 2003-2008 keep the company's operating figures and 1997-2002 their GAAP figures (the seam); the FY2020 10-K omits Item 6 ("Omitted
# pursuant to SEC Release 33-10890."), so its vintage takes the statement of operations' three years (2018-2020) and carries the rest
# from the FY2019 vintage (the ACN FY21 rule); the ten fiscal years to the latest one ──
CLIMATE = (r"Concerns over global climate change could result in laws and regulations to limit CO2 emissions or other GHG( emissions)? "
           r"produced by our fossil generation facilities")      # the risk factor's heading, FY2017-FY2019
STRAND = (r"Actions by state and federal government agencies could also result in reduced reliance on natural gas and could potentially "
          r"result in stranding natural gas assets owned and operated by PSEG Power and PSE&G")     # FY2020's (and FY2019's) words
WHY = ("We are an energy company with a diversified business mix.",
       "As a holding company, our profitability depends on our subsidiaries’ operating results.")
NORM = ("GAAP diluted EPS from continuing operations before extraordinary items and cumulative effects for 1997-2002 (each from the "
        "latest 10-K that reports it; 2002 at GAAP, as the company's ongoing figure also removes the Argentine businesses' own results); "
        "the company's operating earnings per share for 2003-2008 (income from continuing operations excluding only the one-offs each Q4 "
        "release lists, each year from the latest release that prints it on that basis: the ACN rule; 2008 $2.92 from the Q4 2008 "
        "release); GAAP diluted EPS from continuing operations from 2009, each from the latest 10-K that reports it, as the company's "
        "operating earnings from the Q1 2009 release also exclude the NDT fund's and mark-to-market results, recurring marks, so no "
        "figure excluding only one-offs is published (a seam, as published)")
prev = f["history_vintages"][-1]
assert prev["fy_label"] == "FY16" and prev["eps_normalized"]["2008"] == 2.92 and prev["eps_normalized"]["2016"] == 1.75
WORDS = {"cloud": r"\bcloud", "ev": r"electric vehicle|\bEVs?\b", "crypto": r"crypto|blockchain|bitcoin|digital currenc",
         "ecom": r"e-commerce|ecommerce|\bonline\b", "stream": r"streaming", "offshore": r"offshor"}


def sentence(p, pat, fy, most=300):
    """The first sentence (or table cell) of a filing containing `pat` that names no year after `fy`, the filing's publication year, and
    reads as one sentence of at most `most` characters (a target year such as the state's 2050 goal would read as a later year in the models), asserted present word for word."""
    t = text(p)[0]
    for m in re.finditer(pat, t):
        i = max([t.rfind(". ", 0, m.start()) + 2] + [t.rfind(c, 0, m.start()) + 1 for c in "|•"])   # the sentence's (or cell's) start
        j = min([x for x in (t.find(". ", m.end()), t.find("|", m.end())) if x >= 0] or [len(t)])
        j = j + 1 if t.startswith(". ", j) else j
        if all(int(y) <= fy for y in re.findall(r"\b(?:19|20)\d\d\b", t[i:j])) and len(t[i:j]) <= most and "Table of Contents" not in t[i:j] \
                and "•" not in t[i:j]:          # a plain sentence: no later year, no page break or bulleted list run into it
            return quote(p, t[i:j].strip())
    raise AssertionError((os.path.basename(p), pat, "no sentence without a later year"))


def vintage(sid, fy, fname, prev):
    acc = next(a for s, a, *_ in K if s == sid)
    p = path(acc, fname)
    lines = text(p)[1]
    item6 = fy < 2020
    k6 = max(k for k, l in enumerate(lines) if re.match(r"^ITEM 6\. (\| )?SELECTED FINANCIAL DATA", l))
    if item6:
        rev, rrev, _ = row(p, r"Operating Revenues( \(A\))?", start=k6, n=5)
        cont, rcont, _ = row(p, r"Diluted( ?\(A\))?", start=k6, after=r"^Income from Continuing Operations:?$")
        assert len(cont) == 5
        dps, rdps, _ = row(p, "Dividends Declared per Share", start=k6, n=5)
    else:
        assert lines[k6 + 1].strip() == "Omitted pursuant to SEC Release 33-10890.", lines[k6 + 1]
        rdps = None
    ks = peg_anchor(p, r"^CONSOLIDATED STATEMENTS OF OPERATIONS")
    rv, rr, _ = row(p, "OPERATING REVENUES", start=ks, n=3)
    oi, ro, _ = row(p, "OPERATING INCOME", start=ks, n=3)
    pti, rpti, _ = row(p, r"INCOME (FROM CONTINUING OPERATIONS )?BEFORE INCOME TAXES", start=ks, n=3)
    tax, rtax, _ = row(p, r"Income Tax (Expense|\(Expense\) Benefit|Benefit \(Expense\))", start=ks, n=3)
    dil, rdil, kd = row(p, "DILUTED", start=ks, after=r"^WEIGHTED AVERAGE COMMON SHARES", n=3)
    wh = next(lines[k] for k in range(kd, ks, -1) if lines[k].startswith("WEIGHTED AVERAGE COMMON SHARES"))
    assert wh.strip() == "WEIGHTED AVERAGE COMMON SHARES OUTSTANDING:", wh     # whole millions (from the FY2014 10-K)
    eps3, reps3, _ = row(p, "DILUTED", start=kd + 1, after=r"^(NET INCOME|EARNINGS) PER SHARE:?$", n=3)
    assert not any("DISCONTINUED" in lines[k].upper() for k in range(ks, kd)), (fy, "discontinued operations: decide the basis first")
    if item6:
        assert rv[0] == rev[0] and cont[:3] == eps3, (fy, "the statement equals the selected data")
    else:
        rev, rrev, cont, rcont = rv, rr, eps3, reps3
        ke = peg_anchor(p, r"^CONSOLIDATED STATEMENTS OF (COMMON )?STOCKHOLDERS. EQUITY")
        dk = [k for k in range(ke, ke + 60) if re.match(r"^Cash Dividends at \$[\d.]+ per share on Common Stock \|", lines[k])]
        assert len(dk) == 3, (fy, "three years of dividends in the statement of equity")
        rdps = lines[dk[-1]]       # the statement runs 2018, 2019, 2020: the last is the vintage's year (asserted below)
        kb = next(k for k in range(dk[-1], dk[-1] + 12) if lines[k].startswith("Balance as of"))
        assert lines[kb].startswith(f"Balance as of December 31, {fy} |"), lines[kb][:60]
        CHECK.setdefault(p, []).append(rdps)
        dps = [float(re.match(r"^Cash Dividends at \$([\d.]+) per share", rdps).group(1))]
    kc = peg_anchor(p, r"^CONSOLIDATED STATEMENTS OF CASH FLOWS")
    ocf, rocf, _ = row(p, r"Net Cash Provided By( \(Used In\))? Operating Activities", start=kc)
    capex, rcapex, _ = row(p, r"Additions to Property, Plant and Equipment", start=kc)
    divp, rdivp, _ = row(p, "Cash Dividends? Paid on Common Stock", start=kc)
    kseg = max(k for k, l in enumerate(lines) if re.fullmatch(r"Note \d+\. Financial Information by Business Segment", l.strip()))
    # the segment table's columns from its own header (PSE&G | PSEG Power | Other | Eliminations | Consolidated Total, as each 10-K heads it)
    kh = next(k for k in range(kseg, len(lines)) if "PSE&G" in [c.strip() for c in lines[k].split("|")]
              and re.search(r"Consolidated ?Total\s*$", lines[k].rstrip()))
    hdr = [c.strip() for c in lines[kh].split("|")]
    jg, jt, nseg = hdr.index("PSE&G"), next(i for i, c in enumerate(hdr) if re.fullmatch(r"Consolidated ?Total", c)), len(hdr)
    ka = next(k for k in range(kh, len(lines)) if re.fullmatch(rf"(For the )?Year Ended December 31, {fy}:?", lines[k].strip()))
    kb = next(k for k in range(ka + 1, len(lines)) if re.fullmatch(rf"(For the )?Year Ended December 31, {fy - 1}:?", lines[k].strip()))
    sg, rsg, _ = row(p, r"(Total )?Operating Revenues", start=ka, n=nseg, stop=kb)
    sg0, rsg0, _ = row(p, r"(Total )?Operating Revenues", start=kb, n=nseg)
    sg, sg0 = [None, sg[jg], None, None, sg[jt]], [None, sg0[jg], None, None, sg0[jt]]   # PSE&G at [1] and the total at [4], as before
    assert sg[4] == rev[0], (fy, "the segment note's total equals the statement's")
    for s_ in WHY:
        quote(p, s_)
    tl = text(p)[0]
    hits = {k: len(re.findall(w, tl, re.I if k != "ev" else 0)) for k, w in WORDS.items()}
    assert "cyclical" not in tl.lower(), (fy, "a 10-K that says cyclical")
    assert hits["ecom"] == hits["stream"] == hits["crypto"] == 0, (fy, hits, "e-commerce, online, streaming or crypto words: read them first")
    # OFFSHORE (scoped to IT services delivery): the 10-Ks' offshore words are offshore wind (the state's goals, then PSEG's own
    # investment in Ocean Wind), power generation; every offshore mention asserted to sit in an offshore wind phrase
    offs = re.findall(r"offshor\w*( \w+)?", tl.replace("Garden State Offshore Energy LLC", "GSOE"), re.I)   # the offshore wind lease venture
    assert all(w.strip().lower() in ("wind",) for w in offs), (fy, set(offs))
    if offs:
        oq = sentence(p, r"offshore wind", int(f['sources'][sid]['published'][:4]))
        off_read = (f"out of scope; every offshore word in the FY{fy} 10-K is offshore wind (power generation, not IT services delivery): "
                    f"'{oq}'")
    else:
        off_read = f"out of scope; the FY{fy} 10-K never uses the word offshore"
    # CLOUD (scoped to data-center outsourcing): the 10-Ks' cloud words are PSE&G's 'Energy Cloud' metering program and an accounting
    # standard's title (asserted: every cloud word in one of the two phrases)
    cl = re.findall(r"[\w’-]+ \bcloud\w*( \w+)?", tl, re.I)
    clw = re.findall(r"(\w+) cloud\b", tl, re.I)
    assert all(w.lower() in ("energy", "a") for w in clw), (fy, clw)
    if hits["cloud"]:
        cq = sentence(p, r"Energy Cloud \(EC\)", int(f['sources'][sid]['published'][:4]), 600)
        cloud_read = (f"out of scope; the FY{fy} 10-K's cloud words are PSE&G's Energy Cloud program (smart meters on its own network)"
                      + (" and an accounting standard's title (implementation costs of a cloud computing arrangement)"
                         if re.search(r"Cloud Computing Arrangement", tl) else "") + f": '{cq}'")
    else:
        cloud_read = f"out of scope; the FY{fy} 10-K never uses the word cloud"
    # EV (scoped to ICE powertrains, auto parts suppliers and fuel retail): the 10-Ks' electric vehicle words are PSE&G's EV
    # infrastructure investment program (a utility serving charging load), quoted
    if hits["ev"]:
        eq = sentence(p, r"[Ee]lectric [Vv]ehicle", int(f['sources'][sid]['published'][:4]), 600)
        ev_read = (f"out of scope; PSEG makes no powertrain, part or motor fuel: the FY{fy} 10-K's electric vehicle words are PSE&G's "
                   f"own charging infrastructure investment (electric load a utility serves): '{eq}'")
    else:
        ev_read = f"out of scope; the FY{fy} 10-K never uses the words electric vehicle"
    assert not re.search(r"(oil|gas|coal|proved|hydrocarbon) reserves|coal mine|\brefiner(y|ies) (we|it|power) own|owns? (a |an )?refiner",
                         tl, re.I), (fy, "reserves, a mine or a refinery of PSEG's own: read them first")
    m_ = re.search(CLIMATE, tl)
    cq2 = quote(p, m_.group(0)) if m_ else quote(p, re.search(STRAND, tl).group(0))
    et_read = (f"out of scope; PSEG holds no oil, gas or coal reserves, mine or refinery of its own (its fossil stations burn fuel it buys); "
               f"the FY{fy} 10-K's climate words are a regulatory cost of its generation and gas assets: '{cq2}'")
    pubd = f["sources"][sid]["published"]
    gaap, gpub = dict(prev["eps_gaap"]), dict(prev["eps_gaap_published"])
    revs, rsrc = dict(prev["revenue_usd_b"]), dict(prev["revenue_sources"])
    shs, ssrc, spub = dict(prev["diluted_shares_m"]), dict(prev["shares_sources"]), dict(prev["shares_published"])
    eps_n, eps_s, eps_p = dict(prev["eps_normalized"]), dict(prev["eps_sources"]), dict(prev["eps_published"])
    ny = 5 if item6 else 3
    for i, y in enumerate(range(fy, fy - ny, -1)):
        gaap[str(y)], gpub[str(y)] = cont[i], pubd
        revs[str(y)], rsrc[str(y)] = round(rev[i] / 1000, 3), sid
        eps_n[str(y)], eps_s[str(y)], eps_p[str(y)] = cont[i], sid, pubd
    for i, y in enumerate(range(fy, fy - 3, -1)):
        shs[str(y)], ssrc[str(y)], spub[str(y)] = round(dil[i], 3), sid, pubd
    keep = sorted(y for y in eps_n if int(y) > fy - 10)
    cut = lambda d: {y: d[y] for y in keep if y in d}
    other = rev[0] - sg[1]
    src_y = "the FY{0} 10-K's statement of operations".format(fy) if not item6 else "the FY{0} 10-K's selected financial data".format(fy)
    v = {"published": pubd,
         "sources": [sid] + sorted({s_ for s_ in [eps_s[y] for y in keep] + [rsrc[y] for y in keep] + [ssrc[y] for y in keep]
                                    if s_ != sid}, key=lambda x: int(x[2:])),
         "company": "Public Service Enterprise Group Incorporated", "exchange": "NYSE", "symbol": "PEG", "business_line": prev["business_line"],
         "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {y: f"{y}-12-31" for y in keep},
         "eps_normalized": cut(eps_n), "eps_gaap": cut(gaap), "eps_gaap_published": cut(gpub),
         "eps_sources": cut(eps_s), "eps_published": cut(eps_p),
         "revenue_usd_b": cut(revs), "revenue_sources": cut(rsrc),
         "diluted_shares_m": cut(shs), "shares_sources": cut(ssrc), "shares_published": cut(spub),
         "shares_note": prev["shares_note"],
         "normalization": NORM + ("" if item6 else "; the FY2020 10-K omits Item 6, so 2018-2020 come from its statement of operations "
                                  "and the earlier years from the latest earlier vintage"),
         "pe_window_start": "1997-01-01",
         "prev_fy_op_margin": mg(oi[0], rv[0]),
         "prev_fy_op_margin_note": f"FY{fy % 100:02d} operating income ${oi[0]:,.0f}M / operating revenues ${rv[0]:,.0f}M (statement of operations)",
         "check_pretax_margin": mg(pti[0], rv[0]),
         "check_pretax_note": f"FY{fy % 100:02d} income before income taxes ${pti[0]:,.0f}M / revenues ${rv[0]:,.0f}M",
         "tax_rate": round(-tax[0] / pti[0], 4),
         "tax_note": f"FY{fy % 100:02d} income tax expense ${-tax[0]:,.0f}M / pre-tax income ${pti[0]:,.0f}M",
         "prev_fy_sales_growth": round((rev[0] / rev[1] - 1) * 100, 1),
         "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((ocf[0] + capex[0]) / 1000, 2),
         "fcf_note": (f"net cash provided by operating activities ${ocf[0]:,.0f}M less additions to property, plant and equipment "
                      f"${-capex[0]:,.0f}M"),
         "cash_return_text": f"cash dividends paid on common stock ${-divp[0]:,.0f}M in {fy} (${dps[0]:.2f} a share declared)",
         "dividend_annual": dps[0],
         "dividend_note": (f"${dps[0]:.2f} a share declared in {fy} (" + (f"the FY{fy % 100:02d} 10-K's selected financial data)" if item6
                           else f"the FY{fy % 100:02d} 10-K's statement of stockholders' equity)")),
         "groups": [["PSE&G (regulated electric and gas)", round(sg[1] / 1000, 3), round((sg[1] / sg0[1] - 1) * 100, 1)],
                    ["PSEG Power, PSEG Long Island, Energy Holdings and eliminations (net)", round(other / 1000, 3),
                     round((other / (sg0[4] - sg0[1]) - 1) * 100, 1)]],
         "groups_basis": (f"FY{fy % 100:02d} operating revenues (the segment note: PSE&G's and the rest of PSEG's total, net of "
                          "intercompany sales)"),
         "margin_signal_name": "EPS growth (reported)",
         "kind": "DURABLE",
         "kind_text": prev["kind_text"],
         "why": (f"'{WHY[0]}' '{WHY[1]}' (the FY{fy} 10-K's own words; no PSEG 10-K of FY2006-FY{fy} uses the word cyclical, "
                 "so DURABLE, the MU rule)"),
         "theme_reads": {"OFFSHORE": off_read, "CLOUD": cloud_read,
                         "ECOMMERCE": f"out of scope; the FY{fy} 10-K never uses the words e-commerce or online",
                         "STREAMING": f"out of scope; the FY{fy} 10-K never uses the word streaming",
                         "ENERGY_TRANSITION": et_read, "EV": ev_read,
                         "CRYPTO": f"out of scope; the FY{fy} 10-K never uses the words crypto, blockchain, bitcoin or digital currency"},
         "eps_basis_note": "2009 on GAAP from continuing operations, 2003-2008 the company's operating figures (a seam)",
         "rows": [x for x in [rrev, rcont, rr, ro, rpti, rtax, rdps, rdil, reps3, rocf, rcapex, rdivp, rsg, rsg0] if x]}
    return v


V = []
for sid, acc, fy, fname in K:
    v = vintage(sid, fy, fname, prev)
    V.append(v)
    prev = v
for v_ in V:
    for d_ in ("eps_normalized", "eps_gaap", "eps_gaap_published", "eps_sources", "eps_published", "revenue_usd_b", "diluted_shares_m",
               "revenue_sources", "shares_sources", "shares_published"):
        v_[d_] = dict(sorted(v_[d_].items()))
assert [V[-1]["eps_normalized"][str(y)] for y in range(2011, 2021)] == [2.77, 2.51, 2.45, 2.99, 3.30, 1.75, 3.10, 2.83, 3.33, 3.76], \
    V[-1]["eps_normalized"]
for fy, (items, ch_hi, bn_hi, inc) in OFFS.items():
    verdict = (f"net charges at most {musd(ch_hi)} (each pre-tax charge at its stated amount, a pre-tax amount bounding its after-tax "
               f"effect from above, and only after-tax benefits set against them) against ${inc:,.0f}M of income from continuing "
               "operations: under the year's income, so the AAPL FY2002 test is not met; " if ch_hi > 0 else
               "no net charges, so the AAPL FY2002 test is not met; ")
    verdict += (f"benefits at most {musd(bn_hi)} (every benefit at its stated amount, the charges at nil) against "
                f"${inc - bn_hi:,.0f}M of income without them: under it, so its mirror is not met" if bn_hi > 0 else
                "no listed benefit, so its mirror is not met")
    V[[v["fy_label"] for v in V].index(f"FY{fy % 100:02d}")]["one_off_test"] = (
        f"FY{fy % 100:02d}: the Q4 release's listed reconciling items other than the NDT fund's and MTM results (recurring), pre-tax "
        "where labelled so (one income-tax line covers them) and after tax otherwise (" + "; ".join(
            f"{n} {musd(v_)}" for n, v_, _t in items) + f"): {verdict}")

# ── EPS guides: every 2018-2021 range is operating EPS on the basis that also excludes the NDT fund's and MTM results (recurring), so
# none gives a field (the 2009 rule); transcribed for the guide line, with the two 8-Ks of 2021 that restate or affirm the year's range ──
RG = {"PG104": (2018, [3.00, 3.20], "Non-GAAP 2018 Operating Earnings Guidance $3.00 - $3.20 Per Share"),
      "PG105": (2018, [3.00, 3.20], "Re-Affirms Non-GAAP Operating Earnings Guidance $3.00 - $3.20 Per Share"),
      "PG106": (2018, [3.00, 3.20], "Reaffirms Non-GAAP Operating Earnings Guidance $3.00 - $3.20 Per Share"),
      "PG107": (2018, [3.05, 3.15], "Updating Full-Year Non-GAAP Operating Earnings Guidance to $3.05 - $3.15 Per Share and"),
      "PG108": (2019, [3.15, 3.35], "Non-GAAP 2019 Operating Earnings Guidance $3.15 - $3.35 Per Share"),
      "PG109": (2019, [3.15, 3.35], "Re-Affirms Non-GAAP Operating Earnings Guidance $3.15 - $3.35 Per Share"),
      "PG110": (2019, [3.15, 3.35], "Re-Affirms Non-GAAP Operating Earnings Guidance $3.15 - $3.35 Per Share"),
      "PG111": (2019, [3.20, 3.30], "Narrowing Full-Year Non-GAAP Operating Earnings Guidance to $3.20 - $3.30 Per Share"),
      "PG112": (2020, [3.30, 3.50], "Non-GAAP 2020 Operating Earnings Guidance $3.30 - $3.50 per Share"),
      "PG113": (2020, [3.30, 3.50], "Re-Affirms Non-GAAP 2020 Operating Earnings Guidance of $3.30 - $3.50 Per Share"),
      "PG114": (2020, [3.30, 3.50], "Re-Affirms Non-GAAP Operating Earnings Guidance at $3.30 - $3.50 Per Share"),
      "PG115": (2020, [3.35, 3.50], "Narrows Non-GAAP Operating Earnings Guidance to $3.35 - $3.50 Per Share"),
      "PG116": (2021, [3.35, 3.55], "Non-GAAP 2021 Operating Earnings Guidance $3.35 - $3.55 per Share"),
      "PG117": (2021, [3.35, 3.55], "Re-Affirms Non-GAAP 2021 Operating Earnings Guidance of $3.35 - $3.55 per Share"),
      "PG118": (2021, [3.40, 3.55], "Guidance Range to $3.40 – $3.55 Per Share"),
      "PG119": (2021, [3.55, 3.70], "Raises Full Year 2021 Non-GAAP Operating Earnings Guidance to $3.55 – $3.70 Per Share")}
G = []
for sid, acc, qtr, *_ in REL:
    gfy, rng, q_ = RG[sid]
    G.append({"fy": gfy, "published": f["sources"][sid]["published"], "source": sid, "doc": f"{qtr} release", "eps_guide": rng,
              "quote": quote(path(acc, "EX-99__*.rows.txt"), q_), "basis_recurring": RECURRING[sid]})
# the 8-K of 2021-08-13 (after the close: 2021-08-16) states the measure as 'non-GAAP operating earnings' with no definition of its own,
# the measure every release of the range defines as excluding the NDT fund's and MTM results; the 8-K of 2021-09-27 states the definition
p8 = path(G8K[0][1], G8K[0][3])
G.append({"fy": 2021, "published": f["sources"]["PG132"]["published"], "source": "PG132", "doc": G8K[0][2], "eps_guide": [3.50, 3.65],
          "quote": quote(p8, "Also today, PSEG is updating its full-year 2021 non-GAAP operating earnings guidance to $3.50 to $3.65 per "
                         "share, from $3.40 to $3.55 per share, reflecting the cessation of depreciation expense and lower interest expense "
                         "related to the sale of the PSEG Fossil assets and repayment of PSEG Power’s outstanding debt."),
          "basis_recurring": ("the same 'non-GAAP operating earnings' measure, which the 8-K does not define and every release of the "
                              "range defines so: " + RECURRING["PG118"])})
p9 = path(G8K[1][1], G8K[1][3])
excl9 = quote(p9, re.search(r"Non-GAAP Operating Earnings exclude[^.]*\.", text(p9)[0]).group(0))
assert re.search(r"NDT|Nuclear Decommissioning Trust", excl9)
G.append({"fy": 2021, "published": f["sources"]["PG133"]["published"], "source": "PG133", "doc": G8K[1][2], "eps_guide": [3.50, 3.65],
          "quote": quote(p9, "PSEG today also affirmed its full-year 2021 non-GAAP Operating Earnings guidance range of $3.50 to $3.65 per share."),
          "basis_recurring": excl9})
G.append({"fy": 2022, "published": f["sources"]["PG133"]["published"], "source": "PG133", "doc": G8K[1][2], "eps_guide": [3.30, 3.60],
          "quote": quote(p9, "initiating 2022 non-GAAP Operating Earnings guidance of $3.30 to $3.60 per share, exclusive of results from Fossil"),
          "basis_recurring": excl9})
G.sort(key=lambda g: (g["published"], g["fy"]))

f["history_vintages"] += V
f["prints"] += PRINTS
f["eps_guides"] += G
f["dividends"] += DIV
assert "gen_peg_1013.py (2010-2013) and gen_peg_1417.py (2014-2017)" in old["_doc"]
f["_doc"] = old["_doc"].replace("gen_peg_1013.py (2010-2013) and gen_peg_1417.py (2014-2017)",
                                "gen_peg_1013.py (2010-2013), gen_peg_1417.py (2014-2017) and gen_peg_1821.py (2018-2021)")
# every earlier fact unchanged
for k in old:
    if isinstance(old[k], list):
        assert f[k][:len(old[k])] == old[k], k
    elif isinstance(old[k], dict):
        assert all(f[k][x] == old[k][x] for x in old[k]), k
for k in ("guides", "events", "company_names", "splits", "distributions"):
    assert f[k] == old[k], k
out = A.out or os.path.join(REPO, "retro", "facts", "PEG.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_peg_1821.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
for p in PRINTS:
    print(p["quarter"], p["published"], p["sales_pct"], p["opm_bp"], p["power_pct"], p["pseg_pct"], p["eps_q"], p["eps_pct"],
          p.get("fy_actual", {}).get("eps_normalized", ""))
for v in V:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["groups"], v["dividend_annual"], v.get("one_off_test", ""))
for d in DIV:
    print(d["published"], d["quarterly"])
for g in G:
    print(g["fy"], g["published"], g["doc"], g["eps_guide"])
print(f"wrote {out}: {len(V)} vintages, {len(PRINTS)} prints, {len(G)} guides, {len(DIV)} dividends; checklist {ck} "
      f"({sum(len(s) for s in CHECK.values())} strings)")
