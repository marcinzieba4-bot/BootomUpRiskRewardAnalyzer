#!/usr/bin/env python3
"""Extend retro/facts/INTC.json with 2014-2017 (filings accepted 2014-01-16 to 2017-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_intc.py: every raw figure is read from its own labelled row of a named table (the row text is kept in
the fact and written to the verbatim checklist), every rate, margin and change is computed, never typed, and every quoted sentence is
asserted present in its own filing word for word. Only filings accepted on or before 2017-12-31 are read. The downloads (keep them
outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 50863 <dir>
    python3 retro/tools/edgar.py fetch 50863 <dir> --from 2013-12-01 --to 2017-12-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q

    python3 -I retro/generators/intc/gen_intc_1417.py --filings <dir> [--facts-in <2008-2013 sheet>] [--out retro/facts/INTC.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_intc_1417.json

--facts-in is the 2008-2013 sheet gen_intc.py and gen_intc_1013.py write (default: retro/facts/INTC.json, which must then hold 2008-2013
only). The year-ago quarters of the 2014 prints and guides (Q1-Q4 2013) and the years the new vintages carry from earlier 10-Ks are read
from that sheet's own facts (each with its source and row). Source ids IC61-IC86 are this range's. What the batch reads and decides is in
retro/README.md, "INTC 2014-2017".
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
CIK = 50863
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("INTC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
FACTS_IN = A.facts_in or os.path.join(REPO, "retro", "facts", "INTC.json")
old = json.load(open(FACTS_IN, encoding="utf-8"))
assert all(s["published"] <= "2013-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2013 sheet"
f = copy.deepcopy(old)
CHECK = {}
TEXT = {}
norm = lambda s: re.sub(r"\s+", " ", s).strip()


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def lines(p):
    if p not in TEXT:
        TEXT[p] = open(p, encoding="utf-8", errors="replace").read().splitlines()
    return TEXT[p]


def joined(p):
    return norm(" ".join(lines(p)))


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    assert norm(s) in joined(p), (os.path.basename(p), s[:140])
    CHECK.setdefault(p, []).append(s)
    return s


def num(t):
    t = t.replace(",", "").replace("$", "").replace(" ", "").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


NUMCELL = re.compile(r"^\(?-?\$?\s*(\d[\d,]*(\.\d+)?|\.\d+)\)?\*?$|^[—–-]$")


def cells_of(line):
    return [c.strip() for c in line.split("|")]


def row(p, label, anchor=None, after=None, n=None):
    """The first row whose first cell matches `label` (a regex), at or after the first line matching `anchor` (then `after`), whose
    other cells are numbers (n of them, if given); returns (numbers, the row's text), the row going to the checklist."""
    ls = lines(p)
    i = 0
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(ls)) if re.search(a, ls[k]))
    for k in range(i, len(ls)):
        cells = cells_of(ls[k])
        if re.fullmatch(label, cells[0]) and len(cells) > 1 and all(NUMCELL.match(c) for c in cells[1:] if c):
            vals = [num(c.rstrip("*")) for c in cells[1:] if c]
            if n is None or len(vals) == n:
                CHECK.setdefault(p, []).append(ls[k])
                return vals, ls[k]
    raise AssertionError((os.path.basename(p), label, anchor, after, n))


def startrow(p, prefix):
    """A row found by the start of its text (the reconciliation rows whose cells carry footnote markers); returns (cells, text)."""
    ls = lines(p)
    k = next(k for k in range(len(ls)) if ls[k].startswith(prefix))
    CHECK.setdefault(p, []).append(ls[k])
    return cells_of(ls[k])[1:], ls[k]


def inv_total(p, anchor="CONSOLIDATED SUMMARY BALANCE SHEET DATA"):
    """The unlabelled total row under 'Finished goods' in a release's balance sheet (asserted to equal the three lines above it)."""
    ls = lines(p)
    i = next(k for k in range(len(ls)) if re.search(anchor, ls[k]))
    k = next(k for k in range(i, len(ls)) if ls[k].startswith("Finished goods |"))
    parts = [[num(c) for c in cells_of(ls[j])[1:]] for j in (k - 2, k - 1, k)]
    assert [cells_of(ls[j])[0] for j in (k - 2, k - 1)] == ["Raw materials", "Work in process"], ls[k - 2:k]
    tot = [num(c) for c in cells_of(ls[k + 1])]
    assert tot == [sum(x) for x in zip(*parts)], (p, tot, parts)
    CHECK.setdefault(p, []).append(ls[k + 1])
    return tot, ls[k + 1]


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


SOURCES = {}


def src(sid, acc, title, supports):
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 2)
r1 = lambda x: round(x + 0.0, 1)
r2 = lambda x: round(x + 0.0, 2)
money = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"

# ── sources ──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
REL = "Intel {} results (8-K exhibit 99.1)"
SRC = [
    ("Q413", "IC61", "0000050863-14-000006", REL.format("fourth-quarter 2013"), "the Q4 2013 print, FY2013 and the Q1 2014 outlook"),
    ("F2013", "IC62", "0000050863-14-000020", "Intel FY2013 10-K", "history vintage FY2013 (Item 6: 2009-2013); the 'why'"),
    ("Q114", "IC63", "0000050863-14-000029", REL.format("first-quarter 2014"), "the Q1 2014 print and the Q2 2014 outlook"),
    ("U0614", "IC64", "0000050863-14-000044", "Intel 8-K: 'Intel Raises Second-Quarter and Full-Year Revenue and Gross Margin "
     "Expectations' (Item 7.01, exhibit 99.1)", "the Q2 2014 revenue outlook, updated"),
    ("Q214", "IC65", "0000050863-14-000054", REL.format("second-quarter 2014"), "the Q2 2014 print and the Q3 2014 outlook"),
    ("Q314", "IC66", "0000050863-14-000065", REL.format("third-quarter 2014"), "the Q3 2014 print and the Q4 2014 outlook"),
    ("D1114", "IC67", "0000050863-14-000074", "Intel 8-K: 'Intel Announces Increase in Quarterly Cash Dividend, 2015 Business Outlook "
     "at Annual Investor Meeting' (Item 7.01, exhibit 99.1)", "the quarterly dividend rate the board approved"),
    ("Q414", "IC68", "0000050863-15-000009", REL.format("fourth-quarter 2014"), "the Q4 2014 print, FY2014 and the Q1 2015 outlook"),
    ("F2014", "IC69", "0000050863-15-000015", "Intel FY2014 10-K", "history vintage FY2014 (Item 6: 2010-2014); the 'why'"),
    ("U0315", "IC70", "0000050863-15-000019", "Intel 8-K: 'Intel Lowers First-Quarter Revenue Outlook' (Item 7.01, exhibit 99.1)",
     "the Q1 2015 revenue outlook, updated"),
    ("Q115", "IC71", "0000050863-15-000025", REL.format("first-quarter 2015"), "the Q1 2015 print and the Q2 2015 outlook"),
    ("Q215", "IC72", "0000050863-15-000051", REL.format("second-quarter 2015"), "the Q2 2015 print and the Q3 2015 outlook"),
    ("Q315", "IC73", "0000050863-15-000066", REL.format("third-quarter 2015"), "the Q3 2015 print and the Q4 2015 outlook"),
    ("D1115", "IC74", "0000050863-15-000082", "Intel 8-K: 'Intel Announces Increase in Quarterly Cash Dividend, 2016 Business Outlook "
     "at Annual Investor Meeting' (Item 7.01, exhibit 99.1)", "the quarterly dividend rate the board approved"),
    ("Q415", "IC75", "0000050863-16-000100", REL.format("fourth-quarter 2015"), "the Q4 2015 print, FY2015 and the Q1 2016 outlook"),
    ("F2015", "IC76", "0000050863-16-000105", "Intel FY2015 10-K", "history vintage FY2015 (Item 6: 2011-2015); the 'why'"),
    ("Q116", "IC77", "0000050863-16-000122", REL.format("first-quarter 2016"), "the Q1 2016 print and the Q2 2016 outlook"),
    ("Q216", "IC78", "0000050863-16-000138", REL.format("second-quarter 2016"), "the Q2 2016 print and the Q3 2016 outlook"),
    ("U0916", "IC79", "0000050863-16-000147", "Intel 8-K: 'Intel Raises Third-Quarter Revenue Expectations' (Item 7.01, exhibit 99.1)",
     "the Q3 2016 revenue outlook, updated"),
    ("Q316", "IC80", "0000050863-16-000150", REL.format("third-quarter 2016"), "the Q3 2016 print and the Q4 2016 outlook"),
    ("Q416", "IC81", "0000050863-17-000003", REL.format("fourth-quarter 2016"), "the Q4 2016 print, FY2016, the Q1 2017 outlook and the "
     "full-year 2017 outlook (GAAP EPS, operating income, revenue)"),
    ("F2016", "IC82", "0000050863-17-000012", "Intel FY2016 10-K", "history vintage FY2016 (Item 6: 2012-2016); the 'why'"),
    ("D0317", "IC83", "0000050863-17-000022", "Intel 8-K: 'Intel Declares Quarterly Cash Dividend' (Item 7.01, exhibit 99.1)",
     "the quarterly dividend the board declared"),
    ("Q117", "IC84", "0000050863-17-000028", REL.format("first-quarter 2017"), "the Q1 2017 print, the Q2 2017 outlook and the full-year "
     "2017 outlook"),
    ("Q217", "IC85", "0000050863-17-000040", REL.format("second-quarter 2017"), "the Q2 2017 print, the Q3 2017 outlook and the full-year "
     "2017 outlook"),
    ("Q317", "IC86", "0000050863-17-000047", REL.format("third-quarter 2017"), "the Q3 2017 print, the Q4 2017 outlook and the full-year "
     "2017 outlook"),
]
DOC = {}     # key -> (sid, path of the document read, acc)
for key, sid, acc, title, sup in SRC:
    src(sid, acc, title, sup)
    pat = "10-K__*.rows.txt" if key.startswith("F") else "EX-99.1_*.rows.txt"
    DOC[key] = (sid, path(acc, pat), acc)
pubs = [SOURCES[s[1]]["published"] for s in SRC]
assert pubs == sorted(pubs), "source ids follow publication"
P = lambda key: DOC[key][1]
OLDP = {p["quarter"]: p for p in old["prints"]}

# ── prints: each release's quarter against the year-ago quarter in the same release ─────────────────────────────────────────────
PR = []
AN = r"CONSOLIDATED SUMMARY (INCOME STATEMENT|STATEMENT OF OPERATIONS|STATEMENT OF INCOME) DATA"
EPSLAB = r"DILUTED EARNINGS( \(LOSS\))? PER (COMMON )?SHARE( OF COMMON STOCK)?"
MON = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]


def accepted_et(acc):
    return dt.datetime.fromisoformat(ROWS[acc][1].replace("Z", "+00:00")).astimezone(ET)


def print_(key, quarter, fy, q, period_end, inv_prior, prev_q, note=None):
    """A release's quarter: column 0 is the quarter, the year-ago quarter the next column (the Q1 releases print the quarter before in
    between, so their year-ago column is the third)."""
    sid, p, acc = DOC[key]
    day, when = pub(acc)
    n = 3 if q == 1 else 4
    ya = 2 if q == 1 else 1
    rev, a = row(p, r"NET REVENUE", AN, n=n)
    gm, b = row(p, r"GROSS MARGIN", AN, n=n)
    rd, c = row(p, r"Research and development", AN, n=n)
    sga, d = row(p, r"Marketing, general and administrative", AN, n=n)
    oi, e = row(p, r"OPERATING INCOME( \(LOSS\))?", AN, n=n)
    eps, g = row(p, EPSLAB, AN, n=n)
    sh, h = row(p, r"DILUTED", AN, n=n)
    inv, i = inv_total(p)
    std, j = row(p, r"Short-term debt", r"CONSOLIDATED SUMMARY BALANCE SHEET DATA")
    ltd, k = row(p, r"Long-term debt", r"CONSOLIDATED SUMMARY BALANCE SHEET DATA")
    cash, l_ = row(p, r"Cash and short-term investments", r"SUPPLEMENTAL FINANCIAL AND OTHER INFORMATION")
    # the statement's header states the quarter's end (asserted), Intel's fiscal quarters ending on Saturdays
    pe = dt.date.fromisoformat(period_end)
    hdr = f"{pe:%b} {pe.day}, {pe.year}"
    assert any(x.startswith(hdr) or f"| {hdr} |" in x for x in lines(p)), (quarter, hdr)
    assert pe.weekday() == 5, quarter
    raw = dict(sales_m=rev[0], sales_prior_m=rev[ya], gross_profit_m=gm[0], gross_profit_prior_m=gm[ya], rd_m=rd[0], rd_prior_m=rd[ya],
               sga_m=sga[0], sga_prior_m=sga[ya], op_income_m=oi[0], op_income_prior_m=oi[ya], inventory_m=inv[0],
               inventory_prior_m=inv_prior[0], sales_prev_q_m=prev_q[0])
    rows = dict(sales=a, gp=b, rd=c, sga=d, op=e, eps=g, shares=h, inv=i, std=j, ltd=k, cash=l_)
    t = accepted_et(acc)
    release = f"{t:%b} {t.day}"
    nq, ny = (1, fy + 1) if q == 4 else (q + 1, fy)
    next_print = f"Q{nq} {ny} print ({MON[[3, 6, 9, 0][nq - 1]]})"
    pc = lambda a_, b_: (b_ / a_ - 1) * 100
    gmp, gm0 = raw["gross_profit_m"] / raw["sales_m"] * 100, raw["gross_profit_prior_m"] / raw["sales_prior_m"] * 100
    om, om0 = raw["op_income_m"] / raw["sales_m"] * 100, raw["op_income_prior_m"] / raw["sales_prior_m"] * 100
    ox_, ox0 = raw["rd_m"] + raw["sga_m"], raw["rd_prior_m"] + raw["sga_prior_m"]
    pr = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": release,
          "release_time": f"after the close: 8-K {when}; public before the open of the next trading day",
          "period_end": period_end, "raw": raw, "rows": rows,
          "inventory_prior_row": {"source": inv_prior[1], "row": inv_prior[2]},
          "sales_prev_q_row": {"source": prev_q[1], "row": prev_q[2]},
          "extra_sources": sorted({inv_prior[1], prev_q[1]} - {sid}, key=lambda s: int(s[2:])),
          "sales_b": round(raw["sales_m"] / 1000, 4), "sales_pct": r1(pc(raw["sales_prior_m"], raw["sales_m"])),
          "seq_pct": r1(pc(raw["sales_prev_q_m"], raw["sales_m"])),
          "gross_margin": r2(gmp), "gross_margin_bp": r1((gmp - gm0) * 100), "op_margin": r2(om), "op_margin_bp": r1((om - om0) * 100),
          "opex_pct": r1(pc(ox0, ox_)), "opex_gap_pp": r1(pc(ox0, ox_) - pc(raw["sales_prior_m"], raw["sales_m"])),
          "inventory_b": round(raw["inventory_m"] / 1000, 4), "inventory_pct": r1(pc(raw["inventory_prior_m"], raw["inventory_m"])),
          "inventory_gap_pp": r1(pc(raw["inventory_prior_m"], raw["inventory_m"]) - pc(raw["sales_prior_m"], raw["sales_m"])),
          "eps_q": eps[0], "eps_q_prior": eps[ya], "diluted_shares_m": sh[0], "cash_b": round(cash[0] / 1000, 3),
          "ltd_b": round(ltd[0] / 1000, 3), "debt_note": f"short-term and long-term debt ${(std[0] + ltd[0]) / 1000:.3f}B",
          "sales_note": f"net revenue {money(raw['sales_m'])} vs {money(raw['sales_prior_m'])} a year earlier, "
                        f"{money(raw['sales_prev_q_m'])} the quarter before",
          "inventory_note": (f"inventories {money(raw['inventory_m'])} ({period_end}) vs {money(raw['inventory_prior_m'])} a year earlier "
                             "(the release's prior year-end column)" if inv_prior[1] == sid else
                             f"inventories {money(raw['inventory_m'])} ({period_end}) vs {money(raw['inventory_prior_m'])} a year "
                             "earlier (the year-ago quarter's release)"),
          "eps_note": f"GAAP diluted EPS ${eps[0]:.2f} vs ${eps[ya]:.2f}", "shares_note": f"diluted shares {sh[0]:,.0f}M",
          "next_print": next_print, "cash_return_text": None}
    if note:
        pr["note"] = note
    PR.append(pr)
    return pr


def inv_of(pr):
    return (pr["raw"]["inventory_m"], pr["source"], pr["rows"]["inv"])


def rev_of(pr):
    return (pr["raw"]["sales_m"], pr["source"], pr["rows"]["sales"])


def ye_inv(key):
    """A Q4 release's prior year-end inventories (its balance sheet's last column)."""
    sid, p, _ = DOC[key]
    v, line = inv_total(p)
    return (v[-1], sid, line)


def RESTR(key):
    """The release's restructuring line, read from its own row (a separate operating-expense line, outside R&D plus MG&A)."""
    v, line = row(P(key), r"Restructuring and (asset impairment|other) charges", AN)
    return f"charges stay in, as published: '{line}' (a separate operating-expense line, outside R&D plus MG&A)"


NONGAAP = ("the release's non-GAAP figures exclude the acquisition-related adjustments (the amortization of acquisition-related "
           "intangibles above all, which recurs) and restructuring and other charges together, so the figures are GAAP (the AVGO and PFE "
           "rule)")
ALTERA = "Altera (acquired 2015-12-28) in the figures as published"
Q413 = print_("Q413", "Q4 2013", 2013, 4, "2013-12-28", ye_inv("Q413"), rev_of(OLDP["Q3 2013"]),
              note=RESTR("Q413"))
Q114 = print_("Q114", "Q1 2014", 2014, 1, "2014-03-29", inv_of(OLDP["Q1 2013"]), rev_of(Q413),
              note=RESTR("Q114"))
Q214 = print_("Q214", "Q2 2014", 2014, 2, "2014-06-28", inv_of(OLDP["Q2 2013"]), rev_of(Q114))
Q314 = print_("Q314", "Q3 2014", 2014, 3, "2014-09-27", inv_of(OLDP["Q3 2013"]), rev_of(Q214))
Q414 = print_("Q414", "Q4 2014", 2014, 4, "2014-12-27", ye_inv("Q414"), rev_of(Q314))
Q115 = print_("Q115", "Q1 2015", 2015, 1, "2015-03-28", inv_of(Q114), rev_of(Q414))
Q215 = print_("Q215", "Q2 2015", 2015, 2, "2015-06-27", inv_of(Q214), rev_of(Q115))
Q315 = print_("Q315", "Q3 2015", 2015, 3, "2015-09-26", inv_of(Q314), rev_of(Q215))
Q415 = print_("Q415", "Q4 2015", 2015, 4, "2015-12-26", ye_inv("Q415"), rev_of(Q315), note=NONGAAP)
Q116 = print_("Q116", "Q1 2016", 2016, 1, "2016-04-02", inv_of(Q115), rev_of(Q415),
              note=f"{ALTERA}; a 14-week quarter against a 13-week one, as published (fiscal 2016 is a 53-week year); {NONGAAP}")
Q216 = print_("Q216", "Q2 2016", 2016, 2, "2016-07-02", inv_of(Q215), rev_of(Q116),
              note=f"{ALTERA}; " + RESTR("Q216") + f"; {NONGAAP}")
Q316 = print_("Q316", "Q3 2016", 2016, 3, "2016-10-01", inv_of(Q315), rev_of(Q216),
              note=f"{ALTERA}; " + RESTR("Q316") + f"; {NONGAAP}")
Q416 = print_("Q416", "Q4 2016", 2016, 4, "2016-12-31", ye_inv("Q416"), rev_of(Q316),
              note=f"{ALTERA}; a 14-week fiscal year, as published; {NONGAAP}")
Q117 = print_("Q117", "Q1 2017", 2017, 1, "2017-04-01", inv_of(Q116), rev_of(Q416),
              note=f"a 13-week quarter against Q1 2016's 14 weeks, as published; {NONGAAP}")
ISECG = ("the Intel Security Group, divested on 2017-04-03, out of the quarter and in the year-ago quarter, as published (its gain below "
         "operating income)")
Q217 = print_("Q217", "Q2 2017", 2017, 2, "2017-07-01", inv_of(Q216), rev_of(Q117), note=f"{ISECG}; {NONGAAP}")
Q317 = print_("Q317", "Q3 2017", 2017, 3, "2017-09-30", inv_of(Q316), rev_of(Q217),
              note=f"{ISECG}; Mobileye (acquired 2017-08-08) in the figures as published; {NONGAAP}")
# each year-ago column equals the year-ago quarter's own release (revenue asserted; the other lines listed where a later release
# prints them differently)
BYQ = {p["quarter"]: p for p in list(old["prints"]) + PR}
RECAST = {}
for p_ in PR:
    y0 = BYQ.get(f"Q{p_['q']} {p_['fy'] - 1}")
    assert p_["raw"]["sales_prior_m"] == y0["raw"]["sales_m"], p_["quarter"]
    for k in ("gross_profit", "rd", "sga", "op_income"):
        if p_["raw"][f"{k}_prior_m"] != y0["raw"][f"{k}_m"]:
            RECAST[(p_["quarter"], k)] = (y0["raw"][f"{k}_m"], p_["raw"][f"{k}_prior_m"])
# the Q1 2015 release prints Q1 2014's gross margin, MG&A and operating income differently from Q1 2014's own release (used as the
# later release prints them, as in 2010-2013)
assert RECAST == {("Q1 2015", "gross_profit"): (7626.0, 7613.0), ("Q1 2015", "sga"): (2037.0, 2047.0),
                  ("Q1 2015", "op_income"): (2533.0, 2510.0)}, RECAST

# ── the Q4 prints' full years (the release's twelve-month columns) extend the history until the 10-K ──────────────────────────────
for pr_, key, fy in ((Q413, "Q413", 2013), (Q414, "Q414", 2014), (Q415, "Q415", 2015), (Q416, "Q416", 2016)):
    sid, p, _ = DOC[key]
    rev, _a = row(p, r"NET REVENUE", AN, n=4)
    gm, _b = row(p, r"GROSS MARGIN", AN, n=4)
    oi, _c = row(p, r"OPERATING INCOME", AN, n=4)
    pti, _d = row(p, r"INCOME BEFORE TAXES", AN, n=4)
    tax, _e = row(p, r"Provision for taxes", AN, n=4)
    eps, _f = row(p, EPSLAB, AN, n=4)
    sh, _g = row(p, r"DILUTED", AN, n=4)
    pr_["fy_actual"] = {
        "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": eps[2], "revenue_usd_b": round(rev[2] / 1000, 6),
        "diluted_shares_m": sh[2], "normalization_note": f"FY{fy % 100:02d} from the Q4 {fy} release (GAAP)",
        "op_margin": r2(oi[2] / rev[2] * 100),
        "op_margin_note": f"FY{fy % 100:02d} operating income ${oi[2]:,.0f}M / net revenue ${rev[2]:,.0f}M (Q4 {fy} release)",
        "pretax_margin": r2(pti[2] / rev[2] * 100),
        "pretax_margin_note": f"FY{fy % 100:02d} income before taxes ${pti[2]:,.0f}M / net revenue ${rev[2]:,.0f}M (Q4 {fy} release)",
        "gross_margin": r2(gm[2] / rev[2] * 100), "sales_growth": r1(pct(rev[3], rev[2])),
        "tax_rate": round(tax[2] / pti[2], 4),
        "tax_note": f"FY{fy % 100:02d} provision for taxes ${tax[2]:,.0f}M / income before taxes ${pti[2]:,.0f}M",
        "rows": [_a, _b, _c, _d, _e, _f, _g]}

# ── history vintages: the FY2013-FY2016 10-Ks, ten fiscal years each, every year from the latest filing that reports it ─────────
WHY = {   # (business sentence, demand sentence, competitor sentence)
    "F2013": ("We design and manufacture advanced integrated digital technology platforms.",
              "At the same time, demand for our products is highly variable and, in recent years, we have experienced declining orders "
              "in the traditional PC market segment, which has been negatively impacted by the growth in ultra-mobile devices such as "
              "tablets and smartphones.",
              "In the server segment, our data center products and platforms face emerging competition from many new entrants using ARM "
              "architecture or other technologies."),
    "F2014": ("We design and manufacture advanced integrated digital technology platforms.",
              "Demand for our products is variable and hard to predict.",
              "In the data center segment, our data center platforms face emerging competition from companies using ARM architecture or "
              "other technologies."),
    "F2015": ("We are a leader in the design and manufacturing of advanced integrated digital technology platforms.",
              "Demand for our products is variable and hard to predict.",
              "In the data center market segment, we are a leading provider of data center platforms and face competition from companies "
              "using ARM architecture or other technologies."),
    "F2016": ("We are a world leader in the design and manufacturing of essential products and technologies that power the cloud and an "
              "increasingly smart, connected world.",
              "Demand for our products is variable and hard to predict.",
              "In the data center market segment, we are a leading provider of data center platforms and face competition from companies "
              "using ARM architecture or other technologies.")}
CLOUDQ = {   # each 10-K's own words on the cloud (read only from CLOUD's live date, by the builder)
    "F2013": "The combination of embedding computing into devices and connecting them to the Internet, known as the Internet of Things, "
             "as well as a build-out of the cloud infrastructure supporting these devices is driving fundamental changes in the computing "
             "industry.",
    "F2014": "Internet cloud computing and high-performance computing are areas of significant targeted growth for us in the data center "
             "segment, and we face strong competition in these market segments.",
    "F2015": "Internet cloud computing, storage, and networking are areas of significant targeted growth for us in the data center "
             "segment, and we face strong competition in these market segments.",
    "F2016": "We design and optimize our products to deliver industry leading performance and best in class total cost of ownership for "
             "cloud workloads."}
CLIMQ = {   # each 10-K's own climate words (ENERGY_TRANSITION, read only from its live date, by the builder)
    "F2013": "We see a potential for higher energy costs driven by climate change regulations.",
    "F2014": "We also see the potential for higher energy costs driven by climate change regulations if, for example, utility companies "
             "pass on their costs to their customers.",
    "F2015": "We also see the potential for higher energy costs driven by climate change regulations if, for example, utility companies "
             "pass on their costs to their customers.",
    "F2016": "We also see the potential for higher energy costs driven by climate change regulations if, for example, utility companies "
             "pass on their costs to their customers."}
EXCH = {"F2013": "Intel’s common stock (symbol INTC) trades on The NASDAQ Global Select Market*.",
        "F2014": "Intel’s common stock (symbol INTC) trades on The NASDAQ Global Select Market.",
        "F2015": "Intel’s common stock (symbol INTC) trades on The NASDAQ Global Select Market.",
        "F2016": "Intel’s common stock (symbol INTC) trades on the NASDAQ Global Select Market."}
CAL = "We have a 52- or 53-week fiscal year that ends on the last Saturday in December."
DIVQ = {"F2013": ("In January 2014, our Board of Directors declared a cash dividend of $0.225 per common share for Q1 2014.", 0.225),
        "F2014": ("In January 2015, our Board of Directors declared a cash dividend of $0.24 per share of common stock for Q1 2015.", 0.24),
        "F2015": ("In January 2016, our Board of Directors declared a cash dividend of $0.26 per share of common stock for Q1 2016.", 0.26),
        "F2016": ("In January 2017, our Board of Directors declared a cash dividend of $0.26 per share of common stock for Q1 2017.", 0.26)}
BUYQ = {"F2013": "During 2013, we repurchased $2.1 billion of common stock under our authorized common stock repurchase program compared "
                 "to $4.8 billion in 2012.",
        "F2014": "During 2014, we repurchased $10.8 billion of common stock under our authorized common stock repurchase program compared "
                 "to $2.1 billion in 2013.",
        "F2015": "During 2015, we repurchased $3.0 billion of common stock under our authorized common stock repurchase program, compared "
                 "to $10.8 billion in 2014.",
        "F2016": "During 2016, we repurchased $2.6 billion of common stock under our authorized common stock repurchase program, compared "
                 "to $3.0 billion in 2015."}
BLINE = {"F2013": "computing platforms: microprocessors and chipsets (PC Client Group, Data Center Group), other Intel architecture "
                  "products (embedded, tablet, phone and mobile communications), software and services (McAfee, Wind River) and NAND "
                  "flash memory (all other)",
         "F2014": "computing platforms: microprocessors and chipsets (PC Client Group, Data Center Group), the Internet of Things Group, "
                  "the Mobile and Communications Group, software and services (McAfee, Wind River) and NAND flash memory (all other)",
         "F2015": "computing platforms: microprocessors and chipsets (Client Computing Group, Data Center Group), the Internet of Things "
                  "Group, software and services (McAfee, Wind River) and NAND flash memory (all other)",
         "F2016": "computing platforms: microprocessors and chipsets (Client Computing Group, Data Center Group), the Internet of Things "
                  "Group, the Non-Volatile Memory Solutions Group, the Intel Security Group and the Programmable Solutions Group "
                  "(Altera's FPGAs)"}
STMT = r"(?i)^consolidated statements of (income|operations)( \| \d+)?$"
CFS = r"(?i)^consolidated statements of cash flows( \| \d+)?$"
NV = []


def segments(p, rev_total):
    """The segment note's net revenue table (three years): the groups above 'Total net revenue'; a label line with no figures opens a
    group whose unlabelled line is its subtotal (asserted to equal its lines)."""
    ls = lines(p)
    want = "Total net revenue | " + " | ".join(f"{x:,.0f}" for x in rev_total)
    kt = next(k for k in range(len(ls)) if ls[k].strip() == want)
    k0 = max(k for k in range(kt) if ls[k].strip() in ("Net revenue", "Net revenue:"))
    groups, pend, subs = [], None, []
    for k in range(k0 + 1, kt):
        c = cells_of(ls[k])
        CHECK.setdefault(p, []).append(ls[k])
        if len(c) == 1:
            pend, subs = c[0], []
        elif NUMCELL.match(c[0]):               # an unlabelled subtotal
            v = [num(x) for x in c]
            assert pend and v == [sum(x) for x in zip(*subs)], (pend, v, subs)
            groups.append((pend, v))
            pend = None
        elif pend:
            subs.append([num(x) for x in c[1:]])
        else:
            groups.append((c[0], [num(x) for x in c[1:]]))
    CHECK[p].append(ls[kt])
    assert [round(x, 3) for x in map(sum, zip(*[g[1] for g in groups]))] == [round(x, 3) for x in rev_total]
    out = [[g[0], round(g[1][0] / 1000, 4), r1((g[1][0] / g[1][1] - 1) * 100) if g[1][1] else None] for g in groups]
    return sorted(out, key=lambda g: -g[1])


def fiscal_end(n):
    d = dt.date(n, 12, 31)
    return d - dt.timedelta((d.weekday() - 5) % 7)


FY08_EX, FY09_EX = 1.03, 1.17      # the company's figures from the Q4 2009 release (IC33), in every vintage that holds the year
assert old["history_vintages"][-1]["eps_normalized"]["2009"] == FY09_EX and old["history_vintages"][-1]["eps_sources"]["2009"] == "IC33"
assert old["history_vintages"][-1]["eps_normalized"]["2008"] == FY08_EX and old["history_vintages"][-1]["eps_sources"]["2008"] == "IC33"
EXROW = old["history_vintages"][-1]["eps_rows"]["2009"][0]
assert EXROW.startswith("DILUTED EARNINGS PER COMMON SHARE EXCLUDING ADJUSTMENTS"), EXROW


def vintage(key, fy, prev):
    sid, p, _ = DOC[key]
    pubd = SOURCES[sid]["published"]
    an = r"SELECTED FINANCIAL DATA"
    got = {}
    for k, lab in [("rev_m", r"Net revenue"), ("gm_m", r"Gross margin"), ("rd_m", r"Research and development( \(R&D\))?"),
                   ("sga_m", r"Marketing, general and administrative( \(MG&A\))?"),
                   ("oi_m", r"Operating income"), ("ni_m", r"Net income"), ("eps", r"Diluted"),
                   ("shares_m", r"Weighted average diluted (common shares|shares of common stock) outstanding")]:
        got[k] = row(p, lab, an, n=5)
    item6 = {}
    for i, y in enumerate(range(fy, fy - 5, -1)):
        item6[y] = {k: v[0][i] for k, v in got.items()}
        item6[y]["rows"] = [v[1] for v in got.values()]
    years = list(range(fy - 9, fy + 1))
    eps, eps_src, eps_pub, rev, rev_src, sh, sh_src, sh_pub, eps_rows = {}, {}, {}, {}, {}, {}, {}, {}, {}
    for y in years:
        ys = str(y)
        if y in item6:
            d = item6[y]
            eps[ys], eps_src[ys], eps_pub[ys], eps_rows[ys] = d["eps"], sid, pubd, d["rows"]
            rev[ys], rev_src[ys] = round(d["rev_m"] / 1000, 6), sid
            sh[ys], sh_src[ys], sh_pub[ys] = d["shares_m"], sid, pubd
            if ys in prev["eps_normalized"]:            # the filings agree where they overlap (revenue, shares and GAAP EPS)
                assert rev[ys] == prev["revenue_usd_b"][ys] and sh[ys] == prev["diluted_shares_m"][ys], (key, y)
                assert eps[ys] == (0.77 if y == 2009 else prev["eps_normalized"][ys]), (key, y, eps[ys])
        else:                                           # carried from the latest earlier filing that reports it
            eps[ys], eps_src[ys], eps_pub[ys], eps_rows[ys] = (prev["eps_normalized"][ys], prev["eps_sources"][ys],
                                                               prev["eps_published"][ys], prev["eps_rows"][ys])
            rev[ys], rev_src[ys] = prev["revenue_usd_b"][ys], prev["revenue_sources"][ys]
            sh[ys], sh_src[ys], sh_pub[ys] = prev["diluted_shares_m"][ys], prev["shares_sources"][ys], prev["shares_published"][ys]
    # FY2008 and FY2009 at the company's figures excluding only their listed one-offs, from the Q4 2009 release, in every vintage
    # that holds the year (the INTC 2010-2013 encoding: the ACN rule; the JPM FY2017 and AXP FY2018 encoding)
    for y, e, gaap in ((2008, FY08_EX, 0.92), (2009, FY09_EX, 0.77)):
        ys = str(y)
        if ys in eps:
            assert eps[ys] in (gaap, e), (key, y)
            eps[ys], eps_src[ys], eps_pub[ys] = e, "IC33", old["sources"]["IC33"]["published"]
            eps_rows[ys] = [EXROW] + [r_ for r_ in eps_rows[ys] if r_ != EXROW]
    # no year of the five meets the AAPL FY2002 test or its mirror: the restructuring and asset impairment charges, the one item the
    # statements of income list outside the operating lines, are each year under half its operating income (asserted)
    restr, rr = row(p, r"Restructuring and (asset impairment|other) charges", STMT, n=3)
    oi3s, _ = row(p, r"Operating income", STMT, n=3)
    assert all(abs(x) < o / 2 for x, o in zip(restr, oi3s)), (key, restr)
    qs = [quote(p, x) for x in WHY[key]]
    quote(p, EXCH[key])
    quote(p, CAL)
    quote(p, CLOUDQ[key])
    quote(p, CLIMQ[key])
    # no Intel 10-K of FY2013-FY2016 uses the word 'cyclical', and none names e-commerce or streaming (asserted, so a new reading
    # would fail here)
    assert not re.search(r"(?i)\bcyclical", joined(p)), key
    assert not re.search(r"(?i)e-?commerce|streaming", joined(p)), key
    # the fiscal year ends the 10-K's Item 6 balance-sheet header states
    i6 = next(k for k, x in enumerate(lines(p)) if re.search(an, x))
    hdr = next(x for x in lines(p)[i6:] if x.startswith("(Dollars in Millions) | Dec"))
    CHECK[p].append(hdr)
    h_ = re.sub(r"\s+", " ", hdr.replace(".", "").replace(",", ", "))
    ends = {}
    for y in range(fy, fy - 5, -1):
        e_ = fiscal_end(y)
        assert f"Dec {e_.day}, {y}" in h_, (key, y, hdr)
        ends[str(y)] = e_.isoformat()
    why = (" ".join(f"'{x}'" for x in qs) + f" (FY{fy} 10-K); DURABLE: no Intel 10-K of FY2006-FY{fy} calls its own business cyclical "
           f"(the MU rule; the word appears in none of FY2009-FY{fy}); no theme in taxonomy_eras.json is live for a microprocessor maker "
           "(OFFSHORE is scoped to IT services), so the watch list is empty and the downturn words stay here (the PEP obesity rule)")
    rev3, ra = row(p, r"Net revenue", STMT, n=3)
    oi3, rb = row(p, r"Operating income", STMT, n=3)
    pti3, rc = row(p, r"Income before taxes", STMT, n=3)
    tax3, rd_ = row(p, r"Provision for taxes", STMT, n=3)
    gm3, re_ = row(p, r"Gross margin", STMT, n=3)
    ocf, rf = row(p, r"Net cash provided by operating activities", CFS, n=3)
    capex, rg = row(p, r"Additions to property, plant and equipment", CFS, n=3)
    assert rev3[0] == item6[fy]["rev_m"] and oi3[0] == item6[fy]["oi_m"] and gm3[0] == item6[fy]["gm_m"], key
    divq, rate = DIVQ[key]
    quote(p, divq)
    buy = quote(p, BUYQ[key])
    groups = segments(p, rev3)
    srcs = sorted(set(eps_src.values()) | set(rev_src.values()) | set(sh_src.values()) | {sid}, key=lambda s: int(s[2:]))
    title = lambda s: (SOURCES.get(s) or old["sources"][s])["title"]
    v = {"published": pubd, "sources": srcs, "fy_label": f"FY{fy % 100:02d}", "kind": "DURABLE", "why": why,
         "eps_normalized": eps, "eps_sources": eps_src, "eps_published": eps_pub, "eps_excluded": {},
         "revenue_usd_b": rev, "revenue_sources": rev_src, "diluted_shares_m": sh, "shares_sources": sh_src,
         "shares_published": sh_pub, "eps_rows": eps_rows, "fiscal_year_ends": ends,
         "normalization": ("diluted EPS, each year from the latest filing that reports it: " +
                           ", ".join(f"FY{y % 100:02d} " + ("the Q4 2009 release" if eps_src[str(y)] == "IC33" else
                                     title(eps_src[str(y)]).replace("Intel ", "")) for y in years) +
                           f"; GAAP, except FY08 ${FY08_EX:.2f} and FY09 ${FY09_EX:.2f}, the company's figures excluding only their "
                           "listed one-offs (the Clearwire impairment; the EC fine and the AMD settlement) from the Q4 2009 release "
                           "(the ACN rule; GAAP $0.92 and $0.77); no other year meets the AAPL FY2002 test or its mirror (the "
                           "restructuring charges are each year under half its operating income), and the non-GAAP figures of "
                           + ("2011-2012" if fy < 2015 else "2011-2012 and from Q4 2015") +
                           " also remove the amortization of acquisition-related intangibles, which recurs"),
         "eps_first_excluded": {}, "margin_signal_name": "Operating margin change",
         "prev_fy_op_margin": r2(oi3[0] / rev3[0] * 100),
         "prev_fy_op_margin_note": f"FY{fy % 100:02d} operating income ${oi3[0]:,.0f}M / net revenue ${rev3[0]:,.0f}M (FY{fy} 10-K)",
         "prev_fy_pretax_margin": r2(pti3[0] / rev3[0] * 100),
         "prev_fy_pretax_margin_note": f"FY{fy % 100:02d} income before taxes ${pti3[0]:,.0f}M / net revenue ${rev3[0]:,.0f}M (FY{fy} 10-K)",
         "prev_fy_gross_margin": r2(gm3[0] / rev3[0] * 100), "prev_fy_sales_growth": r1(pct(rev3[1], rev3[0])),
         "tax_rate": round(tax3[0] / pti3[0], 4),
         "tax_note": f"FY{fy % 100:02d} provision for taxes ${tax3[0]:,.0f}M / income before taxes ${pti3[0]:,.0f}M (FY{fy} 10-K)",
         "fcf_b": round((ocf[0] - abs(capex[0])) / 1000, 3), "fcf_label": f"FY{fy % 100:02d}",
         "fcf_note": f"net cash provided by operating activities ${ocf[0]:,.0f}M less additions to property, plant and equipment "
                     f"${abs(capex[0]):,.0f}M",
         "dividend_annual": round(rate * 4, 4), "dividend_note": f"${rate:g} quarterly ('{divq}', FY{fy} 10-K)",
         "cash_return_text": f"'{buy}' (FY{fy} 10-K)", "business_line": BLINE[key],
         "groups": groups, "groups_basis": f"FY{fy % 100:02d} operating segment net revenue (FY{fy} 10-K)",
         "company": "Intel Corporation", "exchange": "NASDAQ Global Select Market", "pe_window_start": None,
         "rows": [ra, rb, rc, rd_, re_, rf, rg, rr], "cloud_quote": CLOUDQ[key],
         "theme_words": {"ENERGY_TRANSITION": CLIMQ[key], "absent": ["e-commerce", "streaming"]}}
    return v


prev = old["history_vintages"][-1]
for key, fy in (("F2013", 2013), ("F2014", 2014), ("F2015", 2015), ("F2016", 2016)):
    v = vintage(key, fy, prev)
    NV.append(v)
    prev = v
# each Q4 print's year equals the 10-K that follows it (EPS, revenue and shares asserted)
for pr_, v in ((Q413, NV[0]), (Q414, NV[1]), (Q415, NV[2]), (Q416, NV[3])):
    a = pr_["fy_actual"]
    y = str(a["fy"])
    assert round(v["revenue_usd_b"][y], 6) == a["revenue_usd_b"] and v["diluted_shares_m"][y] == a["diluted_shares_m"], y
    assert v["eps_normalized"][y] == a["eps_normalized"], y
# the 8-K of 2015-06-05 re-files the FY2014 10-K's Items for the new operating segments only: its Item 6 equals the 10-K's (asserted),
# so it is no vintage (the INTC 2010-2013 and TMO segment-recast reading)
RC = path("0000050863-15-000038", "EX-99.1_*.rows.txt")
quote(RC, "The information contained in this item has been revised solely to reflect the change to our organizational structure")
for lab in (r"Net revenue", r"Gross margin", r"Operating income", r"Net income", r"Diluted"):
    assert row(RC, lab, r"SELECTED FINANCIAL DATA", n=5)[0] == row(P("F2014"), lab, r"SELECTED FINANCIAL DATA", n=5)[0], lab

# ── guides: the next quarter's revenue, a dollar level, read against the year-ago quarter from its own release (the NVDA level rule) ─
G = []


def guide(key, quarter, fy, qtext, center, pm, prior, prior_label, display=(), doc=None):
    sid, p, acc = DOC[key]
    day, _ = pub(acc)
    qq = quote(p, qtext)
    disp = "; ".join(f"'{quote(p, d)}'" for d in display)
    lv = [round(center - pm, 2), round(center + pm, 2)]
    g = {"fy": fy, "published": day, "source": sid, "doc": doc, "quarter": quarter, "level_stated": True, "level_m": lv,
         "level_center_m": center, "level_pm_m": pm, "prior_label": prior_label, "prior_sales_m": prior[0], "prior_source": prior[1],
         "yoy_pct": [r1((x / prior[0] - 1) * 100) for x in lv], "quote": qq, "display": disp or "none"}
    G.append(g)
    return g


R = lambda pr: (pr["raw"]["sales_m"], pr["source"])
guide("Q413", "Q1 2014", 2014, "Revenue: $12.8 billion, plus or minus $500 million.", 12800, 500, R(OLDP["Q1 2013"]), "Q1 2013",
      ["Revenue: approximately flat."], "Q4 2013 release")
guide("Q114", "Q2 2014", 2014, "Revenue: $13.0 billion, plus or minus $500 million.", 13000, 500, R(OLDP["Q2 2013"]), "Q2 2013",
      ["Revenue: approximately flat, unchanged from prior expectations."], "Q1 2014 release")
guide("U0614", "Q2 2014", 2014, "Intel Corporation now expects second-quarter revenue to be $13.7 billion, plus or minus $300 million, as "
      "compared to the previous range of $13.0 billion, plus or minus $500 million.", 13700, 300, R(OLDP["Q2 2013"]), "Q2 2013",
      ["Intel now expects some revenue growth for the year as compared to the previous outlook of approximately flat."],
      "8-K of 2014-06-12")
guide("Q214", "Q3 2014", 2014, "Revenue: $14.4 billion, plus or minus $500 million.", 14400, 500, R(OLDP["Q3 2013"]), "Q3 2013",
      ["Revenue: growth of approximately 5 percent, slightly higher than prior expectations."], "Q2 2014 release")
guide("Q314", "Q4 2014", 2014, "Revenue: $14.7 billion, plus or minus $500 million.", 14700, 500, R(Q413), "Q4 2013", [],
      "Q3 2014 release")
guide("Q414", "Q1 2015", 2015, "Revenue: $13.7 billion, plus or minus $500 million.", 13700, 500, R(Q114), "Q1 2014",
      ["Revenue: growth in the mid-single digit percentage points."], "Q4 2014 release")
guide("U0315", "Q1 2015", 2015, "The company now expects first-quarter revenue to be $12.8 billion, plus or minus $300 million, compared to "
      "the previous expectation of $13.7 billion, plus or minus $500 million.", 12800, 300, R(Q114), "Q1 2014", [], "8-K of 2015-03-12")
guide("Q115", "Q2 2015", 2015, "Revenue: $13.2 billion, plus or minus $500 million.", 13200, 500, R(Q214), "Q2 2014",
      ["Revenue: approximately flat."], "Q1 2015 release")
guide("Q215", "Q3 2015", 2015, "Revenue: $14.3 billion, plus or minus $500 million.", 14300, 500, R(Q314), "Q3 2014",
      ["Revenue: down approximately one percent."], "Q2 2015 release")
guide("Q315", "Q4 2015", 2015, "Revenue: $14.8 billion, plus or minus $500 million.", 14800, 500, R(Q414), "Q4 2014", [],
      "Q3 2015 release")
guide("Q415", "Q1 2016", 2016, "Revenue | $14.0 billion | $14.1 billion | +/- 500 million", 14000, 500, R(Q115), "Q1 2015",
      ["Revenue | Mid to high single digits | Mid to high single digits | n/a"], "Q4 2015 release")
guide("Q116", "Q2 2016", 2016, "Revenue: $13.5 billion, plus or minus $500 million, returning to a typical 13-week quarter.", 13500, 500,
      R(Q215), "Q2 2015", ["Revenue: up mid-single digits, down from prior outlook of mid- to high-single digits."], "Q1 2016 release")
guide("Q216", "Q3 2016", 2016, "Revenue | $14.9 billion | $14.9 billion ^ | +/- $500 million", 14900, 500, R(Q315), "Q3 2015",
      ["Revenue | Mid-single digits | Mid-single digits | n/a"], "Q2 2016 release")
guide("U0916", "Q3 2016", 2016, "The company now expects third-quarter revenue to be $15.6 billion, plus or minus $300 million, as compared "
      "to the previous range of $14.9 billion, plus or minus $500 million.", 15600, 300, R(Q315), "Q3 2015", [], "8-K of 2016-09-16")
guide("Q316", "Q4 2016", 2016, "Revenue | $15.7 billion | $15.7 billion ^ | +/- $500 million", 15700, 500, R(Q415), "Q4 2015", [],
      "Q3 2016 release")
guide("Q416", "Q1 2017", 2017, "Revenue | $14.8 billion | $14.8 billion ^ | +/- 500 million", 14800, 500, R(Q116), "Q1 2016", [],
      "Q4 2016 release")
guide("Q117", "Q2 2017", 2017, "Revenue | $14.4 billion | $14.4 billion ^ | +/- $500 million", 14400, 500, R(Q216), "Q2 2016",
      ["Our guidance below reflects the divestiture of the Intel Security Group, which closed on April 3, 2017."], "Q1 2017 release")
guide("Q217", "Q3 2017", 2017, "Revenue | $15.7 billion | $15.7 billion ^ | +/- $500 million", 15700, 500, R(Q316), "Q3 2016", [],
      "Q2 2017 release")
guide("Q317", "Q4 2017", 2017, "Revenue | $16.3 billion | $16.3 billion ^ | +/- $500 million", 16300, 500, R(Q416), "Q4 2016", [],
      "Q3 2017 release")
for g in G:
    assert g["prior_label"] == f"Q{g['quarter'][1]} {int(g['quarter'][3:]) - 1}", g["doc"]
G.sort(key=lambda g: g["published"])

# ── fiscal-year guides (new in 2017): the GAAP EPS outlook and the GAAP operating income on the year's revenue, from the reconciliation
# table of each release's Business Outlook; the non-GAAP columns display only ─────────────────────────────────────────────────────
FG = []
FY16_REV = Q416["fy_actual"]["revenue_usd_b"] * 1000


def fy_guide(key, fy, eps_row, eps_center, eps_pm, eps_pm_pct, oi_row, oi_m, rev_row, rev_m, rev_basis, pending=None, doc=None):
    sid, p, acc = DOC[key]
    day, _ = pub(acc)
    er, orow, rrow = quote(p, eps_row), quote(p, oi_row), quote(p, rev_row)
    lo, hi = ((eps_center - eps_pm, eps_center + eps_pm) if eps_pm is not None else
              (eps_center * (1 - eps_pm_pct / 100), eps_center * (1 + eps_pm_pct / 100)))
    g = {"fy": fy, "published": day, "source": sid, "doc": doc, "eps_center": eps_center, "eps_pm": eps_pm, "eps_pm_pct": eps_pm_pct,
         "eps_range": [round(lo, 4), round(hi, 4)], "eps_row": er, "op_income_m": oi_m, "op_income_row": orow,
         "revenue_m": rev_m, "revenue_row": rrow, "revenue_basis": rev_basis,
         "op_margin": round(oi_m / rev_m * 100, 3)}
    if pending:
        g["pending"] = quote(p, pending)
    FG.append(g)
    return g


fy_guide("Q416", 2017, "Earnings per share | $2.53 | $2.80 | +/- 5%", 2.53, None, 5.0,
         "Operating income | $15.7 billion | $17.1 billion | approximately", 15700,
         "Revenue | Flat | Flat | n/a", FY16_REV, "'Flat' read as 0% on FY2016's net revenue (the 'flat is 0' rule)",
         pending="with the exception of our planned divestiture of the Intel Security Group", doc="Q4 2016 release")
fy_guide("Q117", 2017, "Earnings per share | $2.56 | $2.85 | +/- 5%", 2.56, None, 5.0,
         "Operating income | $16.1 billion | $17.3 billion | approximately", 16100,
         "Revenue | $60 billion | $60 billion ^ | approximately", 60000, "a point", doc="Q1 2017 release")
fy_guide("Q217", 2017, "Earnings per share | $2.66 | $3.00 | +/- 5%", 2.66, None, 5.0,
         "Operating income | $16.4 billion | $17.9 billion | approximately", 16400,
         "Revenue | $61.3 billion | $61.3 billion ^ | +/- $500 million", 61300, "the range's midpoint",
         pending="except for the planned acquisition of Mobileye N.V. (Mobileye), which we expect to close in the third quarter of 2017",
         doc="Q2 2017 release")
fy_guide("Q317", 2017, "Earnings per share | $2.93 | $3.25 | +/- 5 cents", 2.93, 0.05, None,
         "Operating income | $17.3 billion | $18.8 billion | approximately", 17300,
         "Revenue | $62.0 billion | $62.0 billion ^ | +/- $500 million", 62000, "the range's midpoint", doc="Q3 2017 release")
assert FY16_REV == 59387

# ── dividends: the quarterly rate the board approved or declared, from the filing that first states it ─────────────────────────
DV = []
for key, rate, s in [
        ("D1114", 0.24, "At Intel Corporation's annual investor meeting today, the company announced that its board of directors has "
         "approved an increase in its cash dividend to 96 cents-per-share on an annual basis, a 6-cent increase, beginning with the "
         "dividend that will be declared in the first quarter of 2015."),
        ("D1115", 0.26, "At Intel Corporation's annual investor meeting today, the company announced that its board of directors has "
         "approved an increase in its cash dividend to $1.04 per-share on an annual basis, an eight-cent increase, beginning with the "
         "dividend that will be declared in the first quarter of 2016."),
        ("D0317", 0.2725, "Intel Corporation's board of directors has declared a quarterly dividend of $0.2725 cents per share ($1.09 per "
         "share on an annual basis) on the company's common stock.")]:
    sid, p, _ = DOC[key]
    DV.append({"published": SOURCES[sid]["published"], "source": sid, "quarterly": rate,
               "note": f"${rate:g} quarterly ('{quote(p, s)}', {SOURCES[sid]['title'].split(':')[0]} of {SOURCES[sid]['published']})"})

# ── the sheet: the 2008-2013 facts unchanged, this range's appended ────────────────────────────────────────────────────────────────
f["sources"] = dict(sorted({**old["sources"], **SOURCES}.items(), key=lambda kv: int(kv[0][2:])))
f["history_vintages"] = old["history_vintages"] + NV
f["prints"] = old["prints"] + PR
f["guides"] = old["guides"] + G
f["fy_guides"] = old.get("fy_guides", []) + FG
f["dividends"] = old["dividends"] + DV
f["_doc"] = old["_doc"].replace("(2008-2009) and gen_intc_1013.py (2010-2013)", "(2008-2009), gen_intc_1013.py (2010-2013) and "
                                "gen_intc_1417.py (2014-2017)")
assert f["_doc"] != old["_doc"]
for k in ("ticker", "events", "company_names", "listings", "splits", "rule_t", "fiscal_calendar", "price_basis"):
    assert f[k] == old[k], k
for k in old:   # every earlier fact unchanged (asserted)
    if isinstance(old[k], list):
        assert f[k][:len(old[k])] == old[k], k
    elif isinstance(old[k], dict):
        assert all(f[k][x] == old[k][x] for x in old[k]), k
assert all(s["published"] <= CUT for s in f["sources"].values())
out = A.out or os.path.join(REPO, "retro", "facts", "INTC.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_intc_1417.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({k: v for k, v in CHECK.items() if v}, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(NV)} vintages, +{len(PR)} prints, +{len(G)} guides, +{len(FG)} fiscal-year guides, +{len(DV)} dividends, "
      f"+{len(SOURCES)} sources; {sum(len(v) for v in CHECK.values())} quotes in {ck}")
for p_ in PR:
    print(p_["quarter"], p_["published"], p_["sales_pct"], p_["seq_pct"], p_["gross_margin_bp"], p_["opex_gap_pp"],
          p_["inventory_gap_pp"], p_["op_margin_bp"], p_["eps_q"], p_["eps_q_prior"])
for g in G:
    print(g["quarter"], g["published"], g["level_m"], g["yoy_pct"])
for g in FG:
    print(g["fy"], g["published"], g["eps_center"], g["eps_range"], g["op_margin"])
for v in NV:
    print(v["published"], v["eps_normalized"], v["groups"])
