#!/usr/bin/env python3
"""Extend retro/facts/PEG.json with 2010-2013 (filings accepted 2010-01-01 to 2013-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_peg.py: only PSEG's consolidated figures and per-share data are read from the combined filings (each
statement asserted directly under the "PUBLIC SERVICE ENTERPRISE GROUP INCORPORATED" heading); each raw figure is read from its own
labelled row (the row text is kept in the fact and written to the verbatim checklist); every rate, margin and change is computed, never
typed; every quoted sentence is asserted present in its own filing word for word. The releases' consolidating statements change their
columns (PSEG | OTHER | PSEG POWER | PSE&G | PSEG ENERGY HOLDINGS to Q4 2011, then PSEG | PSEG Energy Holdings/Enterprise | PSEG POWER |
PSE&G, the header split over three lines from Q4 2012), so every column is located from its own header row, never by position. Only
filings accepted on or before 2013-12-31 are read. The downloads (keep them outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 788784 <dir>
    python3 retro/tools/edgar.py fetch 788784 <dir> --from 2009-12-01 --to 2013-12-31 --forms 8-K 8-K/A 10-Q 10-K

    python3 -I retro/generators/peg/gen_peg_1013.py --filings <dir> [--facts-in <2008-2009 sheet>] [--out retro/facts/PEG.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_peg_1013.json

--facts-in is the 2008-2009 sheet gen_peg.py writes (default: retro/facts/PEG.json, which must then hold 2008-2009 only). What the batch
reads and decides is in retro/README.md, "PEG 2010-2013". Later ranges append the same way (a gen_peg_1417.py reading this sheet),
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
START, CUT = "2010-01-01", "2013-12-31"
CIK = 788784
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("PEG")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "PEG.json"), encoding="utf-8"))
assert all(s["published"] <= "2009-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2009 sheet"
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

# ── sources (PG36 on; PG1-PG35 are the 2008-2009 sheet's, kept as they are) ──
K = [("PG36", "0001193125-10-040508", 2009, "10-K__d10k.rows.txt"),
     ("PG37", "0001193125-11-047330", 2010, "10-K__d10k.rows.txt"),
     ("PG38", "0001193125-12-081813", 2011, "10-K__d257198d10k.rows.txt"),
     ("PG39", "0000788784-13-000003", 2012, "10-K__pseg201210k.rows.txt")]
for sid, acc, fy, _ in K:
    src(sid, acc, f"Public Service Enterprise Group FY{fy} 10-K",
        f"history vintage FY{fy} (selected data, statement of operations and cash flows, the segment note); the 'why'")
REL = [("PG40", "0001193125-10-034258", "Q4 2009", 2009, 4, "Feb 18", "Q1 print (early May)", "December 31"),
       ("PG41", "0001193125-10-108497", "Q1 2010", 2010, 1, "May 5", "Q2 print (late July)", "March 31"),
       ("PG42", "0001193125-10-172131", "Q2 2010", 2010, 2, "Jul 30", "Q3 print (late October)", "June 30"),
       ("PG43", "0001193125-10-237893", "Q3 2010", 2010, 3, "Oct 27", "Q4 print (February)", "September 30"),
       ("PG44", "0001193125-11-042016", "Q4 2010", 2010, 4, "Feb 22", "Q1 print (early May)", "December 31"),
       ("PG45", "0001193125-11-127759", "Q1 2011", 2011, 1, "May 5", "Q2 print (early August)", "March 31"),
       ("PG46", "0001193125-11-207744", "Q2 2011", 2011, 2, "Aug 3", "Q3 print (early November)", "June 30"),
       ("PG47", "0001193125-11-290944", "Q3 2011", 2011, 3, "Nov 1", "Q4 print (February)", "September 30"),
       ("PG48", "0001193125-12-075482", "Q4 2011", 2011, 4, "Feb 23", "Q1 print (early May)", "December 31"),
       ("PG49", "0001193125-12-204495", "Q1 2012", 2012, 1, "May 2", "Q2 print (late July)", "March 31"),
       ("PG50", "0001193125-12-325340", "Q2 2012", 2012, 2, "Jul 31", "Q3 print (early November)", "June 30"),
       ("PG51", "0001193125-12-446604", "Q3 2012", 2012, 3, "Nov 1", "Q4 print (February)", "September 30"),
       ("PG52", "0001193125-13-069050", "Q4 2012", 2012, 4, "Feb 21", "Q1 print (late April)", "December 31"),
       ("PG53", "0001193125-13-185381", "Q1 2013", 2013, 1, "Apr 30", "Q2 print (late July)", "March 31"),
       ("PG54", "0001193125-13-309090", "Q2 2013", 2013, 2, "Jul 30", "Q3 print (late October)", "June 30"),
       ("PG55", "0001193125-13-417503", "Q3 2013", 2013, 3, "Oct 30", "Q4 print (February)", "September 30")]
for sid, acc, qtr, *_ in REL:
    src(sid, acc, f"PSEG {qtr} earnings release (8-K exhibit 99)", f"the {qtr} print and its operating EPS guidance")
TENQ = [("PG56", "0001193125-10-110439", "Q1 2010"), ("PG57", "0001193125-10-172309", "Q2 2010"),
        ("PG58", "0001193125-10-241339", "Q3 2010"), ("PG59", "0001193125-11-128596", "Q1 2011"),
        ("PG60", "0001193125-11-208082", "Q2 2011"), ("PG61", "0001193125-11-290949", "Q3 2011"),
        ("PG62", "0001193125-12-205116", "Q1 2012"), ("PG63", "0001193125-12-332159", "Q2 2012"),
        ("PG64", "0000788784-12-000003", "Q3 2012"), ("PG65", "0000788784-13-000007", "Q1 2013"),
        ("PG66", "0000788784-13-000010", "Q2 2013"), ("PG67", "0000788784-13-000013", "Q3 2013")]
for sid, acc, q in TENQ:
    src(sid, acc, f"Public Service Enterprise Group {q} 10-Q (condensed consolidated statements of operations)",
        f"the {q} quarter's dividends paid per share")

# ── the prints: the release's own subsidiary table and consolidating statements of operations ──
END = lambda end, y: re.compile(rf"(For the )?(Quarter|Three Months) Ended {end}, {y}")
FYEND = lambda y: re.compile(rf"(For the )?(Twelve Months|Year) Ended December 31, {y}")
BOUND = re.compile(r"^((For the )?(Quarter|Three Months|Six Months|Nine Months|Twelve Months|Year) Ended .*\d{4}|Attachment \d+)$")


def block(p, pat, start):
    """A consolidating statement block's PSEG, PSEG Power and PSE&G columns: revenues, operating income, operating earnings and income
    from continuing operations. The header row (the line starting 'PSEG |' within four lines of the period label) names the columns;
    PSEG Power's is the one containing 'POWER', PSE&G's is 'PSE&G'."""
    lines = text(p)[1]
    k = next(i for i in range(start, len(lines)) if pat.fullmatch(lines[i].strip()))
    kh = next(i for i in range(k + 1, k + 5) if lines[i].startswith("PSEG |"))
    hdr = [c.strip() for c in lines[kh].split("|")]
    assert hdr[0] == "PSEG" and hdr.count("PSE&G") == 1 and sum("POWER" in c for c in hdr) == 1, hdr
    ip, ig = next(i for i, c in enumerate(hdr) if "POWER" in c), hdr.index("PSE&G")
    kend = next((i for i in range(kh + 1, len(lines)) if BOUND.match(lines[i].strip())), len(lines))
    n = len(hdr)
    rv, rr, kr = row(p, "OPERATING REVENUES", start=kh + 1, n=n, stop=kend)
    oi, ro, _ = row(p, r"OPERATING INCOME( \(LOSS\))?", start=kr, n=n, stop=kend)
    oe, roe, _ = row(p, r"OPERATING EARNINGS( \(LOSS\))?", start=kr, n=n, stop=kend)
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
    ka = next(k for k, l in enumerate(lines) if l.strip() == "Operating Earnings and Per Share Results by Subsidiary")
    ncol = 2 if qn == 1 else 4
    pw, rpw, _ = row(p, "PSEG Power", start=ka, n=ncol)
    gs, rgs, _ = row(p, "PSE&G", start=ka, n=ncol)
    sh, rsh, ksh = row(p, r"Fully Diluted Average Shares Outstanding \(in Millions\)", start=ka, n=ncol)
    eo, reo, keo = row(p, "Operating Earnings", start=ksh, n=ncol)
    eg, reg, keg = row(p, GAAPROW, start=keo, n=ncol)
    if cells_of(reg)[0] == "Net Income":            # no discontinued operations: net income is the income from continuing operations
        assert not any(l.startswith("Discontinued Operations") for l in lines[ka:keg]), (qtr, "a 'Net Income' row with discontinued ops")
    cur = block(p, END(end, fy), ka)
    pri = block(p, END(end, fy - 1), cur["k"])
    # the subsidiaries' income from continuing operations (GAAP), as operating earnings leave out the NDT fund's and MTM results (the
    # 2009 encoding); the operating earnings are asserted equal to the subsidiary table
    assert (cur["power_op"], cur["pseg_op"], pri["power_op"], pri["pseg_op"]) == (pw[0], gs[0], pw[1], gs[1]), (qtr, "subsidiary table")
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
        # the one-off tests on the release's listed reconciling items for the year (Attachment 12), NDT and MTM left out as recurring
        k12 = max(k for k, l in enumerate(lines) if re.match(r"^Reconciling Items Excluded from .*to Compute Operating Earnings$", l))
        k12e = next(k for k in range(k12, len(lines)) if lines[k].startswith("Total Pro-forma adjustments"))
        items = []
        for k in range(k12, k12e):
            c = cells_of(lines[k])
            vals = [x for x in c[1:] if x]
            if len(vals) == 4 and all(NUMCELL.match(x) for x in vals) and not re.search(r"Pro-forma|NDT|Nuclear Decommissioning|Fund Related|"
                                                                                        r"Mark-to-Market|MTM", c[0]):
                items.append((c[0], num(vals[2])))
                CHECK.setdefault(p, []).append(lines[k])
        net = sum(v for _, v in items)
        assert abs(net) < cy["cont"] / 2, (qtr, "the year's listed one-offs meet a one-off test", items, cy["cont"])
        OFFS[fy] = (items, net, cy["cont"])
        pr["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": eg[2], "eps_gaap": eg[2],
                           "revenue_usd_b": round(cy["rev"] / 1000, 3), "diluted_shares_m": sh[2],
                           "sales_growth": round((cy["rev"] / py["rev"] - 1) * 100, 1),
                           "rows": cy["rows"][:1] + py["rows"][:1],
                           "normalization_note": (f"FY{fy % 100:02d} GAAP from continuing operations {usd(eg[2])} (operating "
                                                  f"{usd(eo[2])}, which also excludes the NDT fund's and MTM results), operating "
                                                  f"revenues ${cy['rev']:,.0f}M and {sh[2]:.0f} million diluted shares from the {qtr} "
                                                  "release until the 10-K")}
    PRINTS.append(pr)
assert [p["fy_actual"]["eps_normalized"] for p in PRINTS if p["q"] == 4] == [3.14, 3.07, 2.77, 2.51], "the Q4 releases' GAAP years"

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
assert prev["fy_label"] == "FY08" and prev["eps_normalized"]["2008"] == 2.92


def vintage(sid, fy, fname, prev):
    acc = next(a for s, a, *_ in K if s == sid)
    p = path(acc, fname)
    lines = text(p)[1]
    k0 = max(k for k, l in enumerate(lines) if re.match(r"^ITEM 6\. (\| )?SELECTED FINANCIAL DATA", l))
    rev, rrev, _ = row(p, r"Operating Revenues", start=k0, n=5)
    cont, rcont, _ = row(p, r"Diluted ?\(A\)", start=k0, after=r"^Income from Continuing Operations:?$")
    assert len(cont) == 5
    ks = peg_anchor(p, r"^CONSOLIDATED STATEMENTS OF OPERATIONS")
    rv, rr, _ = row(p, "OPERATING REVENUES", start=ks, n=3)
    oi, ro, _ = row(p, "OPERATING INCOME", start=ks, n=3)
    assert rv[0] == rev[0], (fy, "the statement's revenue equals the selected data's")
    pti, rpti, _ = row(p, r"INCOME FROM CONTINUING OPERATIONS BEFORE INCOME TAXES", start=ks, n=3)
    tax, rtax, _ = row(p, r"Income Tax (Expense|\(Expense\) Benefit)", start=ks, n=3)
    dil, rdil, _ = row(p, "DILUTED", start=ks, after=r"^WEIGHTED AVERAGE COMMON SHARES", n=3)
    dps, rdps, _ = row(p, "DIVIDENDS PAID PER SHARE OF COMMON STOCK", start=ks, n=3)
    kc = peg_anchor(p, r"^CONSOLIDATED STATEMENTS OF CASH FLOWS")
    ocf, rocf, _ = row(p, r"Net Cash Provided By( \(Used In\))? Operating Activities", start=kc)
    capex, rcapex, _ = row(p, r"Additions to Property, Plant and Equipment", start=kc)
    divp, rdivp, _ = row(p, "Cash Dividends? Paid on Common Stock", start=kc)
    kseg = next(k for k, l in enumerate(lines) if re.match(r"^Note \d+\. Financial Information by Business Segment", l))
    kh = next(k for k in range(kseg, len(lines)) if lines[k].strip() == "Power | PSE&G | EnergyHoldings | Other | ConsolidatedTotal")
    ka = next(k for k in range(kh, len(lines)) if re.fullmatch(rf"(For the )?Year Ended December 31, {fy}:?", lines[k].strip()))
    kb = next(k for k in range(ka + 1, len(lines)) if re.fullmatch(rf"(For the )?Year Ended December 31, {fy - 1}:?", lines[k].strip()))
    sg, rsg, _ = row(p, r"(Total )?Operating Revenues", start=ka, n=5, stop=kb)
    sg0, rsg0, _ = row(p, r"(Total )?Operating Revenues", start=kb, n=5)
    assert sg[4] == rev[0], (fy, "the segment note's total equals the statement's")
    for s_ in WHY:
        quote(p, s_)
    assert "cyclical" not in text(p)[0].lower() and "cloud" not in text(p)[0].lower(), (fy, "a 10-K that says cyclical or cloud")
    off_q = re.search(r"[^.]*\boffshore wind[^.]*\.", text(p)[0])
    if off_q:
        off_q = quote(p, off_q.group(0).strip())
        off_read = (f"out of scope; the FY{fy} 10-K's offshore words are PSEG's own offshore wind "
                    f"interest: '{off_q}'")
    else:
        assert "offshor" not in text(p)[0].lower(), (fy, "offshore words outside the wind sentence")
        off_read = f"out of scope; the FY{fy} 10-K never uses the word offshore"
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
        shs[str(y)], ssrc[str(y)], spub[str(y)] = round(dil[i] / 1000, 3), sid, pubd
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
         "cash_return_text": f"cash dividends paid on common stock ${-divp[0]:,.0f}M in {fy} (${dps[0]:.2f} a share paid)",
         "dividend_annual": dps[0],
         "dividend_note": f"${dps[0]:.2f} a share paid in {fy} (the FY{fy % 100:02d} 10-K's statement of operations)",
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
                         "CLOUD": f"out of scope; the FY{fy} 10-K never uses the word cloud"},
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
assert [V[-1]["eps_normalized"][str(y)] for y in range(2003, 2013)] == [3.72, 3.24, 3.77, 1.725, 2.72, 2.92, 3.14, 3.07, 2.77, 2.51] \
    or [V[-1]["eps_normalized"][str(y)] for y in range(2003, 2013)] == [3.72, 3.24, 3.77, 3.45, 2.72, 2.92, 3.14, 3.07, 2.77, 2.51], \
    V[-1]["eps_normalized"]
for fy, (items, net, inc) in OFFS.items():
    V[[v["fy_label"] for v in V].index(f"FY{fy % 100:02d}")]["one_off_test"] = (
        f"FY{fy % 100:02d}: the Q4 release's listed reconciling items other than the NDT fund's and MTM results (recurring) net "
        f"{musd(net)} after tax (" + "; ".join(f"{n} {musd(v_)}" for n, v_ in items) + f") against ${inc:,.0f}M of income from "
        "continuing operations: under half, so neither the AAPL FY2002 test nor its mirror is met")

# ── EPS guides: every 2010-2013 range is operating EPS on the basis that also excludes the NDT fund's and MTM results (recurring), so
# none gives a field (the 2009 rule); transcribed for the guide line ──
RG = {"PG40": (2010, [3.00, 3.25], "Izzo indicated that PSEG was providing operating earnings guidance for 2010 of $3.00-$3.25 per share."),
      "PG41": (2010, [3.00, 3.25], "Company Maintains 2010 Operating Earnings Guidance of $3.00-$3.25 Per Share"),
      "PG42": (2010, [3.00, 3.25], "Company Maintains 2010 Operating Earnings Guidance of $3.00-$3.25 Per Share"),
      "PG43": (2010, [3.00, 3.25], "Company Maintains 2010 Operating Earnings Guidance of $3.00-$3.25 Per Share"),
      "PG44": (2011, [2.50, 2.75], "We are providing operating earnings guidance for 2011 in the range of $2.50- $2.75 per share"),
      "PG45": (2011, [2.50, 2.75], "Company Maintains 2011 Operating Earnings Guidance of $2.50-2.75 Per Share"),
      "PG46": (2011, [2.50, 2.75], "Company Maintains 2011 Operating Earnings Guidance of $2.50—$2.75 Per Share"),
      "PG47": (2011, [2.50, 2.75], "we expect operating earnings for the full year to be at the upper end of our forecast of $2.50 - $2.75 "
                                   "per share"),
      "PG48": (2012, [2.25, 2.50], "We are issuing operating earnings guidance for 2012 of $2.25 - $2.50 per share"),
      "PG49": (2012, [2.25, 2.50], "Company Maintains 2012 Operating Earnings Guidance of $2.25-$2.50 Per Share"),
      "PG50": (2012, [2.25, 2.50], "Company Maintains 2012 Operating Earnings Guidance of $2.25 - $2.50 Per Share"),
      "PG51": (2012, [2.25, 2.50], "supports our full year operating earnings guidance of $2.25 - $2.50 per share"),
      "PG52": (2013, [2.25, 2.50], "We are initiating operating earnings guidance for 2013 of $2.25 - $2.50 per share"),
      "PG53": (2013, [2.25, 2.50], "Company Maintains 2013 Guidance of $2.25 - $2.50 Per Share"),
      "PG54": (2013, [2.25, 2.50], "Operating Earnings Expected to be at Upper End of Full Year Guidance of $2.25 - $2.50 Per Share"),
      "PG55": (2013, [2.40, 2.55], "we are raising our full year operating earnings guidance to $2.40 - $2.55 per share")}
G = []
for sid, acc, qtr, *_ in REL:
    gfy, rng, q_ = RG[sid]
    G.append({"fy": gfy, "published": f["sources"][sid]["published"], "source": sid, "doc": f"{qtr} release", "eps_guide": rng,
              "quote": quote(path(acc, "EX-99__*.rows.txt"), q_), "basis_recurring": RECURRING[sid]})

f["history_vintages"] += V
f["prints"] += PRINTS
f["eps_guides"] += G
f["dividends"] += DIV
f["_doc"] = old["_doc"].replace("(2008-2009)", "(2008-2009) and gen_peg_1013.py (2010-2013)")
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
ck = A.checklist or os.path.join(SP, "checklist_peg_1013.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
for p in PRINTS:
    print(p["quarter"], p["published"], p["sales_pct"], p["opm_bp"], p["power_pct"], p["pseg_pct"], p["eps_q"], p["eps_pct"],
          p.get("fy_actual", {}).get("eps_normalized", ""))
for v in V:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["groups"], v.get("one_off_test", ""))
print(f"wrote {out}: {len(V)} vintages, {len(PRINTS)} prints, {len(G)} guides, {len(DIV)} dividends; checklist {ck} "
      f"({sum(len(s) for s in CHECK.values())} strings)")
