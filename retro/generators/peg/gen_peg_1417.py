#!/usr/bin/env python3
"""Extend retro/facts/PEG.json with 2014-2017 (filings accepted 2014-01-01 to 2017-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_peg.py and gen_peg_1013.py: only PSEG's consolidated figures and per-share data are read from the
combined filings (each statement asserted directly under the "PUBLIC SERVICE ENTERPRISE GROUP INCORPORATED" heading); each raw figure is
read from its own labelled row (the row text is kept in the fact and written to the verbatim checklist); every rate, margin and change is
computed, never typed; every quoted sentence is asserted present in its own filing word for word. The releases change their layout: the
subsidiary table is "Operating Earnings and Per Share Results by Subsidiary" to Q1 2016, "Results by Subsidiary" in Q2 2016, and gone from
Q3 2016, when the per-share figures and the share count come from the "Consolidated Operating Earnings (non-GAAP) Reconciliation"; the
year's reconciling items are after tax to Q4 2015 and pre-tax with one tax line from 2016; the consolidating statements' columns are
located from their own header row, never by position. Only filings accepted on or before 2017-12-31 are read. The downloads (keep them
outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 788784 <dir>
    python3 retro/tools/edgar.py fetch 788784 <dir> --from 2013-12-01 --to 2017-12-31 --forms 8-K 8-K/A 10-Q 10-K 10-K/A

    python3 -I retro/generators/peg/gen_peg_1417.py --filings <dir> [--facts-in <2008-2013 sheet>] [--out retro/facts/PEG.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_peg_1417.json

--facts-in is the 2008-2013 sheet gen_peg_1013.py writes (default: retro/facts/PEG.json, which must then hold 2008-2013 only). What the
batch reads and decides is in retro/README.md, "PEG 2014-2017". Later ranges append the same way (a gen_peg_1821.py reading this sheet),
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
START, CUT = "2014-01-01", "2017-12-31"
CIK = 788784
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("PEG")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "PEG.json"), encoding="utf-8"))
assert all(s["published"] <= "2013-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2013 sheet"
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

# ── sources (PG68 on; PG1-PG67 are the 2008-2013 sheet's, kept as they are) ──
K = [("PG68", "0000788784-14-000004", 2013, "10-K__pseg201310k.rows.txt"),
     ("PG69", "0000788784-15-000002", 2014, "10-K__pseg201410kq4.rows.txt"),
     ("PG70", "0000788784-16-000014", 2015, "10-K__pseg201510kq4.rows.txt"),
     ("PG71", "0000788784-17-000003", 2016, "10-K__pseg201610kq4.rows.txt")]
for sid, acc, fy, _ in K:
    src(sid, acc, f"Public Service Enterprise Group FY{fy} 10-K",
        f"history vintage FY{fy} (selected data, statement of operations and cash flows, the segment note); the 'why' and the theme readings")
REL = [("PG72", "0001193125-14-060073", "Q4 2013", 2013, 4, "Feb 20", "Q1 print (early May)", "December 31"),
       ("PG73", "0001193125-14-175203", "Q1 2014", 2014, 1, "May 1", "Q2 print (late July)", "March 31"),
       ("PG74", "0001193125-14-285966", "Q2 2014", 2014, 2, "Jul 30", "Q3 print (late October)", "June 30"),
       ("PG75", "0001193125-14-388948", "Q3 2014", 2014, 3, "Oct 30", "Q4 print (February)", "September 30"),
       ("PG76", "0001193125-15-055412", "Q4 2014", 2014, 4, "Feb 20", "Q1 print (early May)", "December 31"),
       ("PG77", "0001193125-15-165206", "Q1 2015", 2015, 1, "May 1", "Q2 print (late July)", "March 31"),
       ("PG78", "0001193125-15-272287", "Q2 2015", 2015, 2, "Jul 31", "Q3 print (late October)", "June 30"),
       ("PG79", "0001193125-15-359431", "Q3 2015", 2015, 3, "Oct 30", "Q4 print (February)", "September 30"),
       ("PG80", "0001193125-16-469333", "Q4 2015", 2015, 4, "Feb 19", "Q1 print (late April)", "December 31"),
       ("PG81", "0001193125-16-566280", "Q1 2016", 2016, 1, "Apr 29", "Q2 print (late July)", "March 31"),
       ("PG82", "0001193125-16-663438", "Q2 2016", 2016, 2, "Jul 29", "Q3 print (late October)", "June 30"),
       ("PG83", "0001193125-16-752544", "Q3 2016", 2016, 3, "Oct 31", "Q4 print (February)", "September 30"),
       ("PG84", "0001193125-17-055082", "Q4 2016", 2016, 4, "Feb 24", "Q1 print (late April)", "December 31"),
       ("PG85", "0001193125-17-145449", "Q1 2017", 2017, 1, "Apr 28", "Q2 print (late July)", "March 31"),
       ("PG86", "0001193125-17-239400", "Q2 2017", 2017, 2, "Jul 28", "Q3 print (late October)", "June 30"),
       ("PG87", "0001193125-17-325955", "Q3 2017", 2017, 3, "Oct 31", "Q4 print (February)", "September 30")]
for sid, acc, qtr, *_ in REL:
    src(sid, acc, f"PSEG {qtr} earnings release (8-K exhibit 99)", f"the {qtr} print and its operating EPS guidance")
TENQ = [("PG88", "0000788784-14-000007", "Q1 2014"), ("PG89", "0000788784-14-000010", "Q2 2014"),
        ("PG90", "0000788784-14-000013", "Q3 2014"), ("PG91", "0000788784-15-000004", "Q1 2015"),
        ("PG92", "0000788784-15-000008", "Q2 2015"), ("PG93", "0000788784-15-000011", "Q3 2015"),
        ("PG94", "0000788784-16-000018", "Q1 2016"), ("PG95", "0000788784-16-000034", "Q2 2016"),
        ("PG96", "0000788784-16-000038", "Q3 2016"), ("PG97", "0000788784-17-000007", "Q1 2017"),
        ("PG98", "0000788784-17-000019", "Q2 2017"), ("PG99", "0000788784-17-000024", "Q3 2017")]
for sid, acc, q in TENQ:
    src(sid, acc, f"Public Service Enterprise Group {q} 10-Q (condensed consolidated statements of operations)",
        f"the {q} quarter's dividends paid per share")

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
        sh, rsh, ksh = row(p, r"(PSEG )?Fully Diluted Average Shares Outstanding \(in millions\)", start=ka, n=ncol)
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
        k12 = next(k for k, l in enumerate(lines) if cells_of(l)[0] in ("Reconciling Items", "Reconciling Items, net of tax")
                   and len(cells_of(l)) > 1 and not NUMCELL.match(cells_of(l)[1]))          # the attachment's header, not a data row
        k12e = next(k for k in range(k12, len(lines)) if re.match(r"^(PSEG )?Fully Diluted Average Shares", lines[k]))
        items, pretax = [], False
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
                pretax = pretax or ", pre-tax" in c[0]
                # the sign as an effect on net income: a table that runs from net income to operating earnings adds the items back
                # (a charge positive), one that runs from operating earnings to net income shows their effect
                if v_:              # a row with no amount for the year ('—') is not one of the year's items
                    items.append((c[0], -v_ if addback else v_))
                    CHECK.setdefault(p, []).append(lines[k])
        assert items or fy in (), (qtr, "no listed one-off for the year")
        net = sum(v for _, v in items)
        # the AAPL FY2002 test: charges larger than the year's income (reported EPS under half the EPS without them); its mirror:
        # benefits larger than the year's income without them (reported EPS over double the EPS without them)
        assert not (net < 0 and -net > cy["cont"]) and not (net > 0 and net > cy["cont"] - net), (qtr, "a one-off test is met", items)
        OFFS[fy] = (items, net, cy["cont"], pretax)
        pr["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": eg[2], "eps_gaap": eg[2],
                           "revenue_usd_b": round(cy["rev"] / 1000, 3), "diluted_shares_m": sh[2],
                           "sales_growth": round((cy["rev"] / py["rev"] - 1) * 100, 1),
                           "rows": cy["rows"][:1] + py["rows"][:1],
                           "normalization_note": (f"FY{fy % 100:02d} GAAP from continuing operations {usd(eg[2])} (operating "
                                                  f"{usd(eo[2])}, which also excludes the NDT fund's and MTM results), operating "
                                                  f"revenues ${cy['rev']:,.0f}M and {sh[2]:.0f} million diluted shares from the {qtr} "
                                                  "release until the 10-K")}
    PRINTS.append(pr)
assert [p["fy_actual"]["eps_normalized"] for p in PRINTS if p["q"] == 4] == [2.45, 2.99, 3.30, 1.75], "the Q4 releases' GAAP years"

# ── dividends: each 10-Q's dividends paid per share for the quarter (PSEG's statement of operations) ──
DIV = []
for sid, acc, q in TENQ:
    p = path(acc, "10-Q__*.rows.txt")
    ks = peg_anchor(p, r"^CONDENSED CONSOLIDATED STATEMENTS OF OPERATIONS")
    dv, rd_, _ = row(p, "DIVIDENDS PAID PER SHARE OF COMMON STOCK", start=ks)
    DIV.append({"published": f["sources"][sid]["published"], "quarterly": dv[0], "source": sid, "row": rd_,
                "note": f"${dv[0]:g} a quarter, ${dv[0] * 4:g} a year: the {q} 10-Q's dividends paid per share for the quarter"})

# ── the history vintages (FY2009-FY2012 10-Ks): GAAP diluted EPS from continuing operations from 2009, each year from the latest 10-K
# that reports it, as the company's operating earnings from the Q1 2009 release also exclude the NDT fund's and MTM results (recurring
# marks: the 2009 guide rule); 2003-2008 keep the company's operating figures on the earlier basis (2008 $2.92 from the Q4 2008
# release: the last filing that prints the year on a basis excluding only one-offs) and 1997-2002 their GAAP figures (a seam, the AEP
# 2014 encoding) ──
CLIMATE = (r"Concerns over global climate change could result in laws and regulations to limit CO2 emissions or other GHG( emissions)? "
           r"produced by our fossil generation facilities")      # the risk factor's heading, as each 10-K words it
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
assert prev["fy_label"] == "FY12" and prev["eps_normalized"]["2008"] == 2.92 and prev["eps_normalized"]["2012"] == 2.51


def vintage(sid, fy, fname, prev):
    acc = next(a for s, a, *_ in K if s == sid)
    p = path(acc, fname)
    lines = text(p)[1]
    k0 = max(k for k, l in enumerate(lines) if re.match(r"^ITEM 6\. (\| )?SELECTED FINANCIAL DATA", l))
    rev, rrev, _ = row(p, r"Operating Revenues( \(A\))?", start=k0, n=5)
    cont, rcont, _ = row(p, r"Diluted ?\(A\)", start=k0, after=r"^Income from Continuing Operations:?$")
    assert len(cont) == 5
    ks = peg_anchor(p, r"^CONSOLIDATED STATEMENTS OF OPERATIONS")
    rv, rr, _ = row(p, "OPERATING REVENUES", start=ks, n=3)
    oi, ro, _ = row(p, "OPERATING INCOME", start=ks, n=3)
    assert rv[0] == rev[0], (fy, "the statement's revenue equals the selected data's")
    pti, rpti, _ = row(p, r"INCOME (FROM CONTINUING OPERATIONS )?BEFORE INCOME TAXES", start=ks, n=3)
    tax, rtax, _ = row(p, r"Income Tax (Expense|\(Expense\) Benefit)", start=ks, n=3)
    dil, rdil, kd = row(p, "DILUTED", start=ks, after=r"^WEIGHTED AVERAGE COMMON SHARES", n=3)
    # the share counts in thousands to the FY2013 10-K, in whole millions from the FY2014 10-K (the rounded figures replace the exact
    # ones for the years each later 10-K reports: each year from the latest filing that reports it)
    wh = next(lines[k] for k in range(kd, ks, -1) if lines[k].startswith("WEIGHTED AVERAGE COMMON SHARES"))
    sh_div = 1000 if "THOUSANDS" in wh else 1
    assert sh_div == 1000 or wh.strip() == "WEIGHTED AVERAGE COMMON SHARES OUTSTANDING:", wh
    # (FY2013 on) the statement of operations no longer prints dividends per share: the selected data's dividends declared per share
    dps, rdps, _ = row(p, "Dividends Declared per Share", start=k0, n=5)
    kc = peg_anchor(p, r"^CONSOLIDATED STATEMENTS OF CASH FLOWS")
    ocf, rocf, _ = row(p, r"Net Cash Provided By( \(Used In\))? Operating Activities", start=kc)
    capex, rcapex, _ = row(p, r"Additions to Property, Plant and Equipment", start=kc)
    divp, rdivp, _ = row(p, "Cash Dividends? Paid on Common Stock", start=kc)
    kseg = max(k for k, l in enumerate(lines) if re.fullmatch(r"Note \d+\. Financial Information by Business Segment", l.strip()))
    # the segment table's columns from its own header (Power | PSE&G | Other | Eliminations (A) | ConsolidatedTotal, or PSE&G first)
    kh = next(k for k in range(kseg, len(lines)) if "PSE&G" in lines[k].split(" | ") and lines[k].rstrip().endswith("ConsolidatedTotal"))
    hdr = [c.strip() for c in lines[kh].split("|")]
    jg, jt, nseg = hdr.index("PSE&G"), hdr.index("ConsolidatedTotal"), len(hdr)
    ka = next(k for k in range(kh, len(lines)) if re.fullmatch(rf"(For the )?Year Ended December 31, {fy}:?", lines[k].strip()))
    kb = next(k for k in range(ka + 1, len(lines)) if re.fullmatch(rf"(For the )?Year Ended December 31, {fy - 1}:?", lines[k].strip()))
    sg, rsg, _ = row(p, r"(Total )?Operating Revenues", start=ka, n=nseg, stop=kb)
    sg0, rsg0, _ = row(p, r"(Total )?Operating Revenues", start=kb, n=nseg)
    sg, sg0 = [None, sg[jg], None, None, sg[jt]], [None, sg0[jg], None, None, sg0[jt]]   # PSE&G at [1] and the total at [4], as before
    assert sg[4] == rev[0], (fy, "the segment note's total equals the statement's")
    for s_ in WHY:
        quote(p, s_)
    assert "cyclical" not in text(p)[0].lower() and "cloud" not in text(p)[0].lower(), (fy, "a 10-K that says cyclical or cloud")
    off_q = re.search(r"[^.]*\boffshore wind[^.]*\.", text(p)[0])
    assert not off_q or "proposed by third parties" in off_q.group(0), (fy, "offshore words other than third parties' wind projects")
    assert len(re.findall(r"offshor", text(p)[0], re.I)) == (1 if off_q else 0), (fy, "more than one offshore mention: read them")
    if off_q:
        off_q = quote(p, off_q.group(0).strip())
        off_read = (f"out of scope; the FY{fy} 10-K's only offshore words are offshore wind projects proposed by third parties "
                    f"(power generation, not IT services delivery): '{off_q}'")
    else:
        assert "offshor" not in text(p)[0].lower(), (fy, "offshore words outside the wind sentence")
        off_read = f"out of scope; the FY{fy} 10-K never uses the word offshore"
    tl = text(p)[0].lower()
    assert not re.search(r"e-commerce|ecommerce|\bonline\b|streaming", tl), (fy, "e-commerce, online or streaming words: read them first")
    # ENERGY_TRANSITION (scoped to oil, gas and coal reserves and refining): PSEG owns generating stations and storage, no reserves, mine or
    # refinery of its own (asserted on the 10-K's words); the climate risk factor is quoted as text only
    assert not re.search(r"(oil|gas|coal|proved|hydrocarbon) reserves|coal mine|\brefiner(y|ies) (we|it|power) own|owns? (a |an )?refiner",
                         tl), (fy, "reserves, a mine or a refinery of PSEG's own: read them first")
    cq = quote(p, re.search(CLIMATE, text(p)[0]).group(0))
    et_read = (f"out of scope; PSEG holds no oil, gas or coal reserves, mine or refinery of its own (its fossil stations burn fuel it buys); "
               f"the FY{fy} 10-K's climate words are a regulatory cost of its fossil generation: '{cq}'")
    pubd = f["sources"][sid]["published"]
    gaap, gpub = dict(prev["eps_gaap"]), dict(prev["eps_gaap_published"])
    revs, rsrc = dict(prev["revenue_usd_b"]), dict(prev["revenue_sources"])
    shs, ssrc, spub = dict(prev["diluted_shares_m"]), dict(prev["shares_sources"]), dict(prev["shares_published"])
    eps_n, eps_s, eps_p = dict(prev["eps_normalized"]), dict(prev["eps_sources"]), dict(prev["eps_published"])
    for i, y in enumerate(range(fy, fy - 5, -1)):
        gaap[str(y)], gpub[str(y)] = cont[i], pubd
        revs[str(y)], rsrc[str(y)] = round(rev[i] / 1000, 3), sid
        if y >= 2009:
            eps_n[str(y)], eps_s[str(y)], eps_p[str(y)] = cont[i], sid, pubd
    for i, y in enumerate(range(fy, fy - 3, -1)):
        shs[str(y)], ssrc[str(y)], spub[str(y)] = round(dil[i] / sh_div, 3), sid, pubd
    keep = sorted(y for y in eps_n if int(y) > fy - 10)
    cut = lambda d: {y: d[y] for y in keep if y in d}
    other = rev[0] - sg[1]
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
         "normalization": NORM,
         "pe_window_start": "1997-01-01",
         "prev_fy_op_margin": mg(oi[0], rv[0]),
         "prev_fy_op_margin_note": f"FY{fy % 100:02d} operating income ${oi[0]:,.0f}M / operating revenues ${rv[0]:,.0f}M (statement of operations)",
         "check_pretax_margin": mg(pti[0], rv[0]),
         "check_pretax_note": f"FY{fy % 100:02d} income from continuing operations before income taxes ${pti[0]:,.0f}M / revenues ${rv[0]:,.0f}M",
         "tax_rate": round(-tax[0] / pti[0], 4),
         "tax_note": f"FY{fy % 100:02d} income tax expense ${-tax[0]:,.0f}M / pre-tax income ${pti[0]:,.0f}M",
         "prev_fy_sales_growth": round((rev[0] / rev[1] - 1) * 100, 1),
         "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((ocf[0] + capex[0]) / 1000, 2),
         "fcf_note": (f"net cash provided by operating activities ${ocf[0]:,.0f}M less additions to property, plant and equipment "
                      f"${-capex[0]:,.0f}M"),
         "cash_return_text": f"cash dividends paid on common stock ${-divp[0]:,.0f}M in {fy} (${dps[0]:.2f} a share declared)",
         "dividend_annual": dps[0],
         "dividend_note": f"${dps[0]:.2f} a share declared in {fy} (the FY{fy % 100:02d} 10-K's selected financial data)",
         "groups": [["PSE&G (regulated electric and gas)", round(sg[1] / 1000, 3), round((sg[1] / sg0[1] - 1) * 100, 1)],
                    ["PSEG Power, Energy Holdings and eliminations (net)", round(other / 1000, 3),
                     round((other / (sg0[4] - sg0[1]) - 1) * 100, 1)]],
         "groups_basis": (f"FY{fy % 100:02d} operating revenues (the segment note: PSE&G's and the rest of PSEG's total, net of "
                          "intercompany sales; the selected data no longer prints PSE&G's)"),
         "margin_signal_name": "EPS growth (reported)",
         "kind": "DURABLE",
         "kind_text": prev["kind_text"],
         "why": (f"'{WHY[0]}' '{WHY[1]}' (the FY{fy} 10-K's own words; no PSEG 10-K of FY2006-FY{fy} uses the word cyclical, "
                 "so DURABLE, the MU rule)"),
         "theme_reads": {"OFFSHORE": off_read,
                         "CLOUD": f"out of scope; the FY{fy} 10-K never uses the word cloud",
                         "ECOMMERCE": f"out of scope; the FY{fy} 10-K never uses the words e-commerce or online",
                         "STREAMING": f"out of scope; the FY{fy} 10-K never uses the word streaming",
                         "ENERGY_TRANSITION": et_read},
         "eps_basis_note": "2009 on GAAP from continuing operations, 2003-2008 the company's operating figures (a seam)",
         "rows": [rrev, rcont, rr, ro, rpti, rtax, rdps, rdil, rocf, rcapex, rdivp, rsg, rsg0]}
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
assert [V[-1]["eps_normalized"][str(y)] for y in range(2007, 2017)] == [2.72, 2.92, 3.14, 3.07, 2.77, 2.51, 2.45, 2.99, 3.30, 1.75], \
    V[-1]["eps_normalized"]
for fy, (items, net, inc, pretax) in OFFS.items():
    basis = ("pre-tax, as the release gives one income-tax line for all its items (the pre-tax sum an upper bound of their after-tax "
             "effect)" if pretax else "after tax")
    verdict = (f"net charges of {musd(-net)} against ${inc:,.0f}M of income from continuing operations: under the year's income, so "
               "reported EPS stays above half the EPS without them and the AAPL FY2002 test is not met (its mirror needs net benefits)"
               if net < 0 else
               f"net benefits of {musd(net)} against ${inc:,.0f}M of income from continuing operations: under half, so the mirror of the "
               "AAPL FY2002 test is not met (the test itself needs net charges)")
    V[[v["fy_label"] for v in V].index(f"FY{fy % 100:02d}")]["one_off_test"] = (
        f"FY{fy % 100:02d}: the Q4 release's listed reconciling items other than the NDT fund's and MTM results (recurring), {basis} ("
        + "; ".join(f"{n} {musd(v_)}" for n, v_ in items) + f"): {verdict}")

# ── EPS guides: every 2014-2017 range is operating EPS on the basis that also excludes the NDT fund's and MTM results (recurring), so
# none gives a field (the 2009 rule); transcribed for the guide line ──
RG = {"PG72": (2014, [2.55, 2.75], "Company Provides 2014 Guidance of $2.55 - $2.75 Per Share"),
      "PG73": (2014, [2.55, 2.75], "Company Maintains 2014 Operating Earnings Guidance of $2.55 - $2.75 Per Share"),
      "PG74": (2014, [2.55, 2.75], "Operating Earnings Expected to be at Upper End of Full Year Guidance of $2.55 - $2.75 Per Share"),
      "PG75": (2014, [2.60, 2.75], "Operating Earnings Guidance Narrowed to $2.60 - $2.75 Per Share"),
      "PG76": (2015, [2.75, 2.95], "Company Provides 2015 Guidance of $2.75 - $2.95 Per Share"),
      "PG77": (2015, [2.75, 2.95], "Company Maintains 2015 Operating Earnings Guidance of $2.75 - $2.95 Per Share"),
      "PG78": (2015, [2.80, 2.95], "Company Updates Full Year Guidance to $2.80 - $2.95 Per Share"),
      "PG79": (2015, [2.85, 2.95], "Company Updates Full Year Guidance to $2.85 - $2.95 Per Share"),
      "PG80": (2016, [2.80, 3.00], "Company Provides 2016 Guidance of $2.80 - $3.00 Per Share"),
      "PG81": (2016, [2.80, 3.00], "Company Maintains 2016 Guidance of $2.80 - $3.00 Per Share"),
      "PG82": (2016, [2.80, 3.00], "We are maintaining our Operating Earnings guidance for 2016 of $2.80 - $3.00 per share."),
      "PG83": (2016, [2.80, 2.95], "Full Year 2016 Non-GAAP Operating Earnings Guidance Adjusted to $2.80 - $2.95 Per Share"),
      "PG84": (2017, [2.80, 3.00], "Non-GAAP 2017 Operating Earnings Guidance $2.80 - $3.00 Per Share"),
      "PG85": (2017, [2.80, 3.00], "Re-Affirms Non-GAAP Operating Earnings Guidance $2.80 - $3.00 Per Share"),
      "PG86": (2017, [2.80, 3.00], "Re-Affirms 2017 Non-GAAP Operating Earnings Guidance of $2.80 - $3.00 Per Share"),
      "PG87": (2017, [2.80, 3.00], "Re-Affirms 2017 Non-GAAP Operating Earnings Guidance of $2.80 - $3.00 Per Share")}
G = []
for sid, acc, qtr, *_ in REL:
    gfy, rng, q_ = RG[sid]
    G.append({"fy": gfy, "published": f["sources"][sid]["published"], "source": sid, "doc": f"{qtr} release", "eps_guide": rng,
              "quote": quote(path(acc, "EX-99__*.rows.txt"), q_), "basis_recurring": RECURRING[sid]})

f["history_vintages"] += V
f["prints"] += PRINTS
f["eps_guides"] += G
f["dividends"] += DIV
assert "gen_peg_1013.py (2010-2013)" in old["_doc"]
f["_doc"] = old["_doc"].replace("gen_peg_1013.py (2010-2013)", "gen_peg_1013.py (2010-2013) and gen_peg_1417.py (2014-2017)")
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
ck = A.checklist or os.path.join(SP, "checklist_peg_1417.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
for p in PRINTS:
    print(p["quarter"], p["published"], p["sales_pct"], p["opm_bp"], p["power_pct"], p["pseg_pct"], p["eps_q"], p["eps_pct"],
          p.get("fy_actual", {}).get("eps_normalized", ""))
for v in V:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["groups"], v.get("one_off_test", ""))
print(f"wrote {out}: {len(V)} vintages, {len(PRINTS)} prints, {len(G)} guides, {len(DIV)} dividends; checklist {ck} "
      f"({sum(len(s) for s in CHECK.values())} strings)")
