#!/usr/bin/env python3
"""Extend retro/facts/INTC.json with 2010-2013 (filings accepted 2010-01-14 to 2013-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_intc.py: every raw figure is read from its own labelled row of a named table (the row text is kept in
the fact and written to the verbatim checklist), every rate, margin and change is computed, never typed, and every quoted sentence is
asserted present in its own filing word for word. Only filings accepted on or before 2013-12-31 are read. The downloads (keep them
outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 50863 <dir>
    python3 retro/tools/edgar.py fetch 50863 <dir> --from 2009-12-01 --to 2014-01-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q

    python3 -I retro/generators/intc/gen_intc_1013.py --filings <dir> [--facts-in <2008-2009 sheet>] [--out retro/facts/INTC.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_intc_1013.json

--facts-in is the 2008-2009 sheet gen_intc.py writes (default: retro/facts/INTC.json, which must then hold 2008-2009 only). The year-ago
quarters of the 2010 prints and guides (Q1-Q3 2009) and the years the new vintages carry from earlier 10-Ks are read from that sheet's own
facts (each with its source and row). Source ids IC33-IC60 are this range's. What the batch reads and decides is in retro/README.md,
"INTC 2010-2013".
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
CIK = 50863
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("INTC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
FACTS_IN = A.facts_in or os.path.join(REPO, "retro", "facts", "INTC.json")
old = json.load(open(FACTS_IN, encoding="utf-8"))
assert all(s["published"] <= "2009-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2009 sheet"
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
    ("Q409", "IC33", "0001157523-10-000165", REL.format("fourth-quarter 2009"), "the Q4 2009 print, FY2009 and the Q1 2010 outlook; "
     "FY2009 and FY2008 EPS excluding the EC fine, the AMD settlement and the Clearwire impairment (the company's figures)"),
    ("F2009", "IC34", "0000950123-10-015237", "Intel FY2009 10-K", "history vintage FY2009 (Item 6: 2005-2009); the 'why'"),
    ("Q110", "IC35", "0001157523-10-002015", REL.format("first-quarter 2010"), "the Q1 2010 print and the Q2 2010 outlook"),
    ("Q210", "IC36", "0001157523-10-004005", REL.format("second-quarter 2010"), "the Q2 2010 print (its year-ago quarter excluding "
     "the EC fine) and the Q3 2010 outlook"),
    ("U0810", "IC37", "0000050863-10-000087", "Intel 8-K: 'Intel’s Third-Quarter Below Expectations' (Item 7.01, exhibit 99.1)",
     "the Q3 2010 revenue outlook, updated"),
    ("Q310", "IC38", "0001157523-10-005787", REL.format("third-quarter 2010"), "the Q3 2010 print and the Q4 2010 outlook"),
    ("D1110", "IC39", "0000050863-10-000119", "Intel 8-K: 'Intel Announces 15 Percent Increase to Quarterly Cash Dividend' (Item 7.01)",
     "the quarterly dividend rate the board approved"),
    ("Q410", "IC40", "0001157523-11-000178", REL.format("fourth-quarter 2010"), "the Q4 2010 print (its year-ago quarter excluding the "
     "AMD settlement), FY2010 and the Q1 2011 outlook"),
    ("D0111", "IC41", "0000050863-11-000013", "Intel 8-K: 'Intel Declares Quarterly Cash Dividend, Authorizes Additional $10 Billion "
     "for Share Repurchases' (Item 7.01)", "the quarterly dividend the board declared"),
    ("U0111", "IC42", "0000050863-11-000020", "Intel 8-K: 'Intel Identifies Chipset Design Error, Implementing Solution' (Items 2.02 "
     "and 7.01, exhibit 99.1)", "the Q1 2011 revenue outlook, updated"),
    ("F2010", "IC43", "0000950123-11-015783", "Intel FY2010 10-K", "history vintage FY2010 (Item 6: 2006-2010); the 'why'; the Q4 "
     "2010 print as restated (the quarterly data)"),
    ("Q111", "IC44", "0001157523-11-002097", REL.format("first-quarter 2011"), "the Q1 2011 print and the Q2 2011 outlook"),
    ("D0511", "IC45", "0000050863-11-000081", "Intel 8-K: 'Intel Announces 16 Percent Increase in Quarterly Cash Dividend' (Item 7.01)",
     "the quarterly dividend rate the board approved"),
    ("Q211", "IC46", "0001157523-11-004100", REL.format("second-quarter 2011"), "the Q2 2011 print and the Q3 2011 outlook"),
    ("Q311", "IC47", "0001157523-11-005759", REL.format("third-quarter 2011"), "the Q3 2011 print and the Q4 2011 outlook"),
    ("U1211", "IC48", "0000050863-11-000143", "Intel 8-K: 'Intel’s Fourth-Quarter Revenue to Be Below Expectations' (Item 7.01, "
     "exhibit 99.1)", "the Q4 2011 revenue outlook, updated"),
    ("Q411", "IC49", "0001157523-12-000203", REL.format("fourth-quarter 2011"), "the Q4 2011 print, FY2011 and the Q1 2012 outlook"),
    ("F2011", "IC50", "0001193125-12-075534", "Intel FY2011 10-K", "history vintage FY2011 (Item 6: 2007-2011); the 'why'"),
    ("Q112", "IC51", "0001157523-12-001849", REL.format("first-quarter 2012"), "the Q1 2012 print and the Q2 2012 outlook"),
    ("D0512", "IC52", "0000050863-12-000065", "Intel 8-K: 'Intel Announces Increase in Quarterly Cash Dividend' (Item 7.01)",
     "the quarterly dividend rate the board approved"),
    ("Q212", "IC53", "0001157523-12-003647", REL.format("second-quarter 2012"), "the Q2 2012 print and the Q3 2012 outlook"),
    ("U0912", "IC54", "0000050863-12-000103", "Intel 8-K: 'Intel Lowers Third-Quarter Revenue Outlook' (Item 7.01, exhibit 99.1)",
     "the Q3 2012 revenue outlook, updated"),
    ("Q312", "IC55", "0001157523-12-005134", REL.format("third-quarter 2012"), "the Q3 2012 print and the Q4 2012 outlook"),
    ("Q412", "IC56", "0001157523-13-000168", REL.format("fourth-quarter 2012"), "the Q4 2012 print, FY2012 and the Q1 2013 outlook"),
    ("F2012", "IC57", "0001193125-13-065416", "Intel FY2012 10-K", "history vintage FY2012 (Item 6: 2008-2012); the 'why'"),
    ("Q113", "IC58", "0001157523-13-001800", REL.format("first-quarter 2013"), "the Q1 2013 print and the Q2 2013 outlook"),
    ("Q213", "IC59", "0001157523-13-003366", REL.format("second-quarter 2013"), "the Q2 2013 print and the Q3 2013 outlook"),
    ("Q313", "IC60", "0000050863-13-000093", REL.format("third-quarter 2013"), "the Q3 2013 print and the Q4 2013 outlook"),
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


def print_(key, quarter, fy, q, period_end, release, ya, n, inv_prior, prev_q, next_print, adj=None, note=None):
    """A release's quarter: column 0 is the quarter, column `ya` the year-ago quarter (the Q1 releases from 2011 print the quarter
    before in between); `adj` names the reconciliation rows of the company's figures excluding only a listed one-off, for the
    quarter ('cur') and/or the year-ago quarter ('ya')."""
    sid, p, acc = DOC[key]
    day, when = pub(acc)
    rev, a = row(p, r"NET REVENUE", AN, n=n)
    gm, b = row(p, r"GROSS MARGIN", AN, n=n)
    rd, c = row(p, r"Research and development", AN, n=n)
    sga, d = row(p, r"Marketing, general and administrative", AN, n=n)
    oi, e = row(p, r"OPERATING INCOME( \(LOSS\))?", AN, n=n)
    eps, g = row(p, r"DILUTED EARNINGS( \(LOSS\))? PER COMMON SHARE", AN, n=n)
    sh, h = row(p, r"DILUTED", AN, n=n)
    inv, i = inv_total(p)
    std, j = row(p, r"Short-term debt", r"CONSOLIDATED SUMMARY BALANCE SHEET DATA")
    ltd, k = row(p, r"Long-term debt", r"CONSOLIDATED SUMMARY BALANCE SHEET DATA")
    cash, l_ = row(p, r"Cash and short-term investments", r"SUPPLEMENTAL FINANCIAL AND OTHER INFORMATION")
    # the year-ago column is the year-ago quarter as its own release printed it (asserted on revenue)
    assert ya == 1 or n == 3, (quarter, "the year-ago column")
    raw = dict(sales_m=rev[0], sales_prior_m=rev[ya], gross_profit_m=gm[0], gross_profit_prior_m=gm[ya], rd_m=rd[0], rd_prior_m=rd[ya],
               sga_m=sga[0], sga_prior_m=sga[ya], op_income_m=oi[0], op_income_prior_m=oi[ya], inventory_m=inv[0],
               inventory_prior_m=inv_prior[0], sales_prev_q_m=prev_q[0])
    rows = dict(sales=a, gp=b, rd=c, sga=d, op=e, eps=g, shares=h, inv=i, std=j, ltd=k, cash=l_)
    epsv = [eps[0], eps[ya]]
    eps_note = f"GAAP diluted EPS ${eps[0]:.2f} vs ${eps[ya]:.2f}"
    notes = [note] if note else []
    if adj:
        oix, ox = startrow(p, adj["oi"])
        epx, ex = startrow(p, adj["eps"])
        oix, epx = [num(x) for x in oix[:2]], [num(x) for x in epx[:2]]
        rows.update(op_ex=ox, eps_ex=ex)
        q1 = quote(p, adj["quote"])
        parts = []
        if "cur" in adj["use"]:
            raw["op_income_m"], epsv[0] = oix[0], epx[0]
            parts.append(f"the quarter's operating income {money(oix[0])} and EPS ${epx[0]:.2f} exclude {adj['what_cur']} (GAAP "
                         f"{money(oi[0])}, ${eps[0]:.2f})")
        if "ya" in adj["use"]:
            raw["op_income_prior_m"], epsv[1] = oix[1], epx[1]
            parts.append(f"the year-ago quarter's operating income {money(oix[1])} and EPS ${epx[1]:.2f} exclude {adj['what_ya']} "
                         f"(GAAP {money(oi[ya])}, ${eps[ya]:.2f})")
        eps_note = (f"EPS ${epsv[0]:.2f} vs ${epsv[1]:.2f}, the company's figures excluding only listed one-offs where the release "
                    f"prints them (the ACN rule: '{q1}')")
        notes.append("; ".join(parts) + "; the fines and the settlement are separate operating-expense lines, so the opex gap (R&D "
                     "plus MG&A) leaves them out either way")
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
          "eps_q": epsv[0], "eps_q_prior": epsv[1], "diluted_shares_m": sh[0], "cash_b": round(cash[0] / 1000, 3),
          "ltd_b": round(ltd[0] / 1000, 3), "debt_note": f"short-term and long-term debt ${(std[0] + ltd[0]) / 1000:.3f}B",
          "sales_note": f"net revenue {money(raw['sales_m'])} vs {money(raw['sales_prior_m'])} a year earlier, "
                        f"{money(raw['sales_prev_q_m'])} the quarter before",
          "inventory_note": (f"inventories {money(raw['inventory_m'])} ({period_end}) vs {money(raw['inventory_prior_m'])} a year earlier "
                             "(the release's prior year-end column)" if inv_prior[1] == sid else
                             f"inventories {money(raw['inventory_m'])} ({period_end}) vs {money(raw['inventory_prior_m'])} a year "
                             "earlier (the year-ago quarter's release)"),
          "eps_note": eps_note, "shares_note": f"diluted shares {sh[0]:,.0f}M", "next_print": next_print, "cash_return_text": None}
    if notes:
        pr["note"] = "; ".join(notes)
    assert dt.date.fromisoformat(period_end).weekday() == 5, quarter          # Intel's fiscal quarters end on Saturdays
    PR.append(pr)
    return pr


def inv_of(pr):
    return (pr["raw"]["inventory_m"], pr["source"], pr["rows"]["inv"])


def rev_of(pr):
    return (pr["raw"]["sales_m"], pr["source"], pr["rows"]["sales"])


def ye_inv(key):
    """A Q4 release's prior year-end inventories (its balance sheet's third column)."""
    sid, p, _ = DOC[key]
    v, line = inv_total(p)
    return (v[2], sid, line)


NONGAAP_MCAFEE = ("the release's non-GAAP figures exclude 'certain acquisition accounting impacts and expenses related to "
                  "acquisitions' (the deferred revenue write-down, inventory valuation adjustments and the amortization of "
                  "acquisition-related intangibles, which recurs), so the figures are GAAP (the AVGO and PFE rule)")
NONGAAP_AMORT = ("the release's non-GAAP figures exclude only the amortization of acquisition-related intangibles, which recurs, so "
                 "the figures are GAAP (the AVGO and PFE rule)")
Q409 = print_("Q409", "Q4 2009", 2009, 4, "2009-12-26", "Jan 14", 1, 4, ye_inv("Q409"), rev_of(OLDP["Q3 2009"]),
              "Q1 2010 print (April)",
              adj=dict(oi="OPERATING INCOME EXCLUDING ADJUSTMENTS |", eps="DILUTED EARNINGS PER COMMON SHARE EXCLUDING ADJUSTMENTS |",
                       use=("cur", "ya"), what_cur="the $1,250M AMD settlement", what_ya="the $938M Clearwire impairment (in "
                       "losses on equity investments, below operating income)",
                       quote="Q4 2009 Non-GAAP results exclude the settlement agreement with AMD of $1.25 billion and the related tax "
                             "impacts of this charge."))
assert Q409["raw"]["op_income_prior_m"] == 1539 and Q409["eps_q_prior"] == 0.15
Q110 = print_("Q110", "Q1 2010", 2010, 1, "2010-03-27", "Apr 13", 1, 2, inv_of(OLDP["Q1 2009"]), rev_of(Q409), "Q2 2010 print (July)")
Q210 = print_("Q210", "Q2 2010", 2010, 2, "2010-06-26", "Jul 13", 1, 4, inv_of(OLDP["Q2 2009"]), rev_of(Q110), "Q3 2010 print (October)",
              adj=dict(oi="OPERATING INCOME EXCLUDING EC FINE |", eps="DILUTED EARNINGS PER COMMON SHARE EXCLUDING EC FINE |",
                       use=("ya",), what_ya="the $1,447M European Commission fine",
                       quote="Non-GAAP Financial Comparison Excluding Q2 2009 European Commission Fine of $1.45 Billion"))
assert (Q210["raw"]["op_income_prior_m"], Q210["eps_q_prior"]) == (OLDP["Q2 2009"]["raw"]["op_income_m"], OLDP["Q2 2009"]["eps_q"])
Q310 = print_("Q310", "Q3 2010", 2010, 3, "2010-09-25", "Oct 12", 1, 4, inv_of(OLDP["Q3 2009"]), rev_of(Q210), "Q4 2010 print (January)")
Q410 = print_("Q410", "Q4 2010", 2010, 4, "2010-12-25", "Jan 13", 1, 4, ye_inv("Q410"), rev_of(Q310), "Q1 2011 print (April)",
              adj=dict(oi="OPERATING INCOME EXCLUDING ADJUSTMENTS |", eps="DILUTED EARNINGS PER COMMON SHAREEXCLUDING ADJUSTMENTS |",
                       use=("ya",), what_ya="the $1,250M AMD settlement",
                       quote="Q4 2009 Non-GAAP results exclude the settlement agreement with AMD of $1.25 billion and the related tax "
                             "impacts of this charge."))
assert (Q410["raw"]["op_income_prior_m"], Q410["eps_q_prior"]) == (Q409["raw"]["op_income_m"], Q409["eps_q"])
Q111 = print_("Q111", "Q1 2011", 2011, 1, "2011-04-02", "Apr 19", 2, 3, inv_of(Q110), rev_of(Q410), "Q2 2011 print (July)",
              note=NONGAAP_MCAFEE)
Q211 = print_("Q211", "Q2 2011", 2011, 2, "2011-07-02", "Jul 20", 1, 4, inv_of(Q210), rev_of(Q111), "Q3 2011 print (October)",
              note=NONGAAP_MCAFEE)
Q311 = print_("Q311", "Q3 2011", 2011, 3, "2011-10-01", "Oct 18", 1, 4, inv_of(Q310), rev_of(Q211), "Q4 2011 print (January)",
              note=NONGAAP_MCAFEE)
Q411 = print_("Q411", "Q4 2011", 2011, 4, "2011-12-31", "Jan 19", 1, 4, ye_inv("Q411"), rev_of(Q311), "Q1 2012 print (April)",
              note=NONGAAP_MCAFEE)
Q112 = print_("Q112", "Q1 2012", 2012, 1, "2012-03-31", "Apr 17", 2, 3, inv_of(Q111), rev_of(Q411), "Q2 2012 print (July)",
              note=NONGAAP_AMORT)
Q212 = print_("Q212", "Q2 2012", 2012, 2, "2012-06-30", "Jul 17", 1, 4, inv_of(Q211), rev_of(Q112), "Q3 2012 print (October)",
              note=NONGAAP_AMORT)
Q312 = print_("Q312", "Q3 2012", 2012, 3, "2012-09-29", "Oct 16", 1, 4, inv_of(Q311), rev_of(Q212), "Q4 2012 print (January)",
              note=NONGAAP_AMORT)
Q412 = print_("Q412", "Q4 2012", 2012, 4, "2012-12-29", "Jan 17", 1, 4, ye_inv("Q412"), rev_of(Q312), "Q1 2013 print (April)",
              note=NONGAAP_AMORT)
Q113 = print_("Q113", "Q1 2013", 2013, 1, "2013-03-30", "Apr 16", 2, 3, inv_of(Q112), rev_of(Q412), "Q2 2013 print (July)")
Q213 = print_("Q213", "Q2 2013", 2013, 2, "2013-06-29", "Jul 17", 1, 4, inv_of(Q212), rev_of(Q113), "Q3 2013 print (October)")
Q313 = print_("Q313", "Q3 2013", 2013, 3, "2013-09-28", "Oct 15", 1, 4, inv_of(Q312), rev_of(Q213), "Q4 2013 print (January)",
              note="charges stay in, as published: '" + quote(P("Q313"), "Restructuring and asset impairment charges | 124 | — | 124 | —")
              + "' (a separate operating-expense line)")
# each year-ago column equals the year-ago quarter's own release (revenue, gross margin, R&D, MG&A; operating income where neither
# carries an adjustment), except the Q4 2010 year-ago gross margin and operating income in the Q4 2011 release, which the FY2010 10-K
# restated (below)
BYQ = {p["quarter"]: p for p in list(old["prints"]) + PR}
RECAST = {}
for p_ in PR:
    y0 = BYQ.get(f"Q{p_['q']} {p_['fy'] - 1}")
    assert p_["raw"]["sales_prior_m"] == y0["raw"]["sales_m"], p_["quarter"]
    for k in ("gross_profit", "rd", "sga", "op_income"):
        if p_["raw"][f"{k}_prior_m"] != y0["raw"][f"{k}_m"]:
            RECAST[(p_["quarter"], k)] = (y0["raw"][f"{k}_m"], p_["raw"][f"{k}_prior_m"])
# the releases recast a few year-ago lines (the 2009 adoption of the convertible-debt standard and small reclassifications: Q1 2009's
# gross margin and operating income, MG&A by $2M; the FY2010 10-K's chipset charge in Q4 2010): used as each release prints them
assert RECAST == {("Q4 2009", "sga"): (1263.0, 1261.0), ("Q1 2010", "gross_profit"): (3261.0, 3238.0), ("Q1 2010", "sga"): (1200.0, 1198.0),
                  ("Q1 2010", "op_income"): (670.0, 647.0), ("Q2 2010", "sga"): (1250.0, 1248.0),
                  ("Q4 2011", "gross_profit"): (7730.0, 7406.0), ("Q4 2011", "op_income"): (4347.0, 4023.0)}, RECAST
assert Q411["raw"]["inventory_prior_m"] == 3757 and Q410["raw"]["inventory_m"] == 3824   # Q4 2011's year-ago is its release's column

# ── the Q4 prints' full years (the release's twelve-month columns) extend the history until the 10-K ──────────────────────────────
for pr_, key, fy in ((Q409, "Q409", 2009), (Q410, "Q410", 2010), (Q411, "Q411", 2011), (Q412, "Q412", 2012)):
    sid, p, _ = DOC[key]
    rev, _a = row(p, r"NET REVENUE", AN, n=4)
    gm, _b = row(p, r"GROSS MARGIN", AN, n=4)
    oi, _c = row(p, r"OPERATING INCOME", AN, n=4)
    pti, _d = row(p, r"INCOME BEFORE TAXES", AN, n=4)
    tax, _e = row(p, r"Provision for taxes", AN, n=4)
    eps, _f = row(p, r"DILUTED EARNINGS PER COMMON SHARE", AN, n=4)
    sh, _g = row(p, r"DILUTED", AN, n=4)
    fa = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": eps[2], "revenue_usd_b": round(rev[2] / 1000, 6),
          "diluted_shares_m": sh[2], "normalization_note": f"FY{fy % 100:02d} from the Q4 {fy} release (GAAP)",
          "op_margin": r2(oi[2] / rev[2] * 100),
          "op_margin_note": f"FY{fy % 100:02d} operating income ${oi[2]:,.0f}M / net revenue ${rev[2]:,.0f}M (Q4 {fy} release)",
          "pretax_margin": r2(pti[2] / rev[2] * 100),
          "pretax_margin_note": f"FY{fy % 100:02d} income before taxes ${pti[2]:,.0f}M / net revenue ${rev[2]:,.0f}M (Q4 {fy} release)",
          "gross_margin": r2(gm[2] / rev[2] * 100), "sales_growth": r1(pct(rev[3], rev[2])),
          "tax_rate": round(tax[2] / pti[2], 4),
          "tax_note": f"FY{fy % 100:02d} provision for taxes ${tax[2]:,.0f}M / income before taxes ${pti[2]:,.0f}M",
          "rows": [_a, _b, _c, _d, _e, _f, _g]}
    if fy == 2009:   # the company's figures excluding only the EC fine and the AMD settlement (FY2009) and the Clearwire impairment
        cells, line = startrow(p, "DILUTED EARNINGS PER COMMON SHARE EXCLUDING ADJUSTMENTS |")     # (FY2008), the ACN rule
        e09, e08 = num(cells[2]), num(cells[3])
        assert (eps[2], eps[3], e09, e08) == (0.77, 0.92, 1.17, 1.03)
        q09 = quote(p, "2009 Non-GAAP results exclude the European Commission fine of $1.45 billion and the settlement agreement with "
                       "AMD of $1.25 billion, and the related tax impacts of this charge.")
        q08 = quote(p, "Results for 2008 exclude a $938 million impairment of our investments in Clearwire Corp. and the related tax "
                       "impacts of this charge.")
        fa.update(eps_normalized=e09, rows=fa["rows"] + [line],
                  normalization_note=(f"FY09 ${e09:.2f} from the Q4 2009 release, the company's figure excluding the EC fine and the "
                                      f"AMD settlement (GAAP ${eps[2]:.2f}; '{q09}'; the ACN rule)"),
                  prior_eps={"fy": 2008, "eps": e08, "was": eps[3], "source": sid,
                             "note": f"FY08 ${e08:.2f} excluding the Clearwire impairment, the company's figure (GAAP ${eps[3]:.2f}; "
                                     f"'{q08}'), from the release that first prints it"})
    pr_["fy_actual"] = fa
FY09_EX, FY08_EX = Q409["fy_actual"]["eps_normalized"], Q409["fy_actual"]["prior_eps"]["eps"]
EXROW = Q409["fy_actual"]["rows"][-1]

# the Q4 2010 print as the FY2010 10-K restates it: the chipset design issue's charge to cost of sales, which the 8-K of 2011-01-31
# announced against the 'previously reported 67.5 percent' (the JPM, SCHW and NFLX 'restated' encoding, from the 10-K's date)
F10 = P("F2010")
qd = next(k for k, x in enumerate(lines(F10)) if x.startswith("2010 for Quarter Ended"))
qrev, qa = row(F10, r"Net revenue", r"^2010 for Quarter Ended", n=4)
qgm, qb = row(F10, r"Gross margin", r"^2010 for Quarter Ended", n=4)
qeps, qc = row(F10, r"Diluted earnings per common share", r"^2010 for Quarter Ended", n=4)
yoi, qe = row(F10, r"Operating income", r"(?i)^consolidated statements of (income|operations)( \| \d+)?$", n=3)
nine, qf = row(P("Q310"), r"OPERATING INCOME", AN, n=4)
yinv, qg = row(F10, r"Inventories", r"(?i)^consolidated balance sheets( \| \d+)?$", n=2)
assert qrev[0] == Q410["raw"]["sales_m"] and qd > 0
oi_q4 = yoi[0] - nine[2]
CHIP = quote(P("U0111"), "Since this issue affected some of the chipset units shipped and produced in the fourth quarter of 2010, the "
                         "company will take a charge against cost of goods sold, which is expected to reduce the fourth quarter gross "
                         "margin percentage by approximately 4 percentage points from the previously reported 67.5 percent.")
rs = {"published": SOURCES["IC43"]["published"], "source": "IC43",
      "raw": {"gross_profit_m": qgm[0], "op_income_m": oi_q4, "inventory_m": yinv[0]}, "eps_q": qeps[0],
      "rows": [qa, qb, qc, qe, qf, qg],
      "note": (f"Q4 2010 restated by the FY2010 10-K: gross margin {money(qgm[0])} and diluted EPS ${qeps[0]:.2f} (the 10-K's "
               f"quarterly data), operating income {money(oi_q4)} (the 10-K's year less the Q3 2010 release's nine months) and inventories "
               f"{money(yinv[0])} (the 10-K's balance sheet), after the "
               f"chipset design issue's charge the 8-K of 2011-01-31 announced ('{CHIP}'; text only until the 10-K)"),
      "sources": ["IC43", "IC38", "IC42"]}
gmr, gm0 = qgm[0] / Q410["raw"]["sales_m"] * 100, Q410["raw"]["gross_profit_prior_m"] / Q410["raw"]["sales_prior_m"] * 100
omr, om0 = oi_q4 / Q410["raw"]["sales_m"] * 100, Q410["raw"]["op_income_prior_m"] / Q410["raw"]["sales_prior_m"] * 100
ivp = (yinv[0] / Q410["raw"]["inventory_prior_m"] - 1) * 100
rs.update(gross_margin=r2(gmr), gross_margin_bp=r1((gmr - gm0) * 100), op_margin=r2(omr), op_margin_bp=r1((omr - om0) * 100),
          inventory_b=round(yinv[0] / 1000, 4), inventory_pct=r1(ivp),
          inventory_gap_pp=r1(ivp - (Q410["raw"]["sales_m"] / Q410["raw"]["sales_prior_m"] - 1) * 100))
assert yinv[0] == 3757 and Q410["raw"]["inventory_m"] == 3824     # the Q1 2011 release's prior year-end column is the 10-K's
assert inv_total(P("Q111"))[0][1] == yinv[0]
Q410["restated"] = rs
# the later releases print Q4 2010 as restated (the Q1 2011 release's quarter-before column; asserted)
assert row(P("Q111"), r"GROSS MARGIN", AN, n=3)[0][1] == qgm[0] and row(P("Q111"), r"OPERATING INCOME", AN, n=3)[0][1] == oi_q4
assert Q411["raw"]["gross_profit_prior_m"] == qgm[0] and Q411["raw"]["op_income_prior_m"] == oi_q4

# ── history vintages: the FY2009-FY2012 10-Ks, ten fiscal years each, every year from the latest filing that reports it ─────────
WHY = {   # (business sentence, downturn sentence, product-life sentence, competitor sentence)
    "F2009": ("We are the world’s largest semiconductor chip maker, based on revenue.",
              "At the same time, demand for our products is highly variable and there have been downturns, often in connection with "
              "maturing product cycles as well as downturns in general economic market conditions.",
              "The life cycle of our products is very short, sometimes less than a year.",
              "Some of our microprocessor competitors, such as Advanced Micro Devices, Inc. (AMD), market software-compatible products "
              "that compete with our processors."),
    "F2010": ("We are the world’s largest semiconductor chip maker, based on revenue.",
              "At the same time, demand for our products is highly variable and there have been downturns, often in connection with "
              "maturing product cycles and general economic market conditions.",
              "The life cycle of our products is very short, sometimes less than a year.", None),
    "F2011": ("We design and manufacture advanced integrated digital technology platforms.",
              "At the same time, demand for our products is highly variable.", None,
              "For many years, Advanced Micro Devices, Inc. (AMD) has been our primary competitor in the market segments for platforms "
              "used in notebooks and desktops."),
    "F2012": ("We design and manufacture advanced integrated digital technology platforms.",
              "At the same time, demand for our products is highly variable.", None,
              "Competitors include Advanced Micro Devices, Inc. (AMD), International Business Machines (IBM), Oracle Corporation, as "
              "well as ARM* architecture licensees from ARM Limited, such as QUALCOMM Incorporated, NVIDIA Corporation, Samsung "
              "Electronics Co., Ltd. and Texas Instruments Incorporated.")}
CLOUDQ = {   # each 10-K's own words on the cloud (read only from CLOUD's live date, by the builder)
    "F2009": "We also believe that increased Internet traffic and the increasing use of cloud computing, in which a group of linked "
             "servers provide a variety of applications and data to users over the Internet, create a need for greater server "
             "infrastructure, including server products optimized for energy-efficient performance and virtualization.",
    "F2010": "We expect continued strength in emerging markets coupled with the build-out of the cloud computing infrastructure to "
             "contribute toward a 2011 revenue growth percentage in the mid- to high-teens.",
    "F2011": "Our data center business is benefiting as the increasing number of devices that compute and connect to the Internet "
             "drives the build-out of the cloud infrastructure.",
    "F2012": "Our server business benefited from growth in the number of devices that compute and connect to the Internet, driving "
             "the build-out of the cloud infrastructure."}
EXCH = {"F2009": "Intel’s common stock (symbol INTC) trades on The NASDAQ Global Select Market and is quoted in the Wall Street Journal "
                 "and other newspapers.",
        "F2010": "Intel’s common stock (symbol INTC) trades on The NASDAQ Global Select Market.",
        "F2011": "Intel’s common stock (symbol INTC) trades on The NASDAQ Global Select Market.",
        "F2012": "Intel’s common stock (symbol INTC) trades on The NASDAQ Global Select Market*."}
CAL = "We have a 52- or 53-week fiscal year that ends on the last Saturday in December."
DIVQ = {"F2009": ("In January 2010, our Board of Directors declared a cash dividend of $0.1575 per common share for the first quarter "
                  "of 2010.", 0.1575),
        "F2010": ("In January 2011, our Board of Directors declared a cash dividend of $0.1812 per common share for the first quarter "
                  "of 2011.", 0.1812),
        "F2011": ("In January 2012, our Board of Directors declared a cash dividend of $0.21 per common share for the first quarter "
                  "of 2012.", 0.21),
        "F2012": ("In January 2013, our Board of Directors declared a cash dividend of $0.225 per common share for the first quarter "
                  "of 2013.", 0.225)}
BUYQ = {"F2009": "During 2009, we repurchased $1.8 billion of common stock compared to $7.2 billion in 2008.",
        "F2010": "During 2010, we repurchased 70.3 million shares of common stock at a cost of $1.5 billion.",
        "F2011": "During 2011, we repurchased 642.3 million shares of common stock at a cost of $14.1 billion.",
        "F2012": "During 2012, we repurchased 191.0 million shares of common stock at a cost of $4.8 billion (642.3 million shares of "
                 "common stock at a cost of $14.1 billion in 2011 and 70.3 million shares of common stock at a cost of $1.5 billion in "
                 "2010)."}
BLINE = {"F2009": "semiconductor chip maker: microprocessors, chipsets and motherboards (PC Client Group, Data Center Group), other "
                  "Intel architecture products (embedded, digital home, ultra-mobility) and NAND flash memory and software (other "
                  "operating segments)",
         "F2011": "computing platforms: microprocessors and chipsets (PC Client Group, Data Center Group), other Intel architecture "
                  "products (including the Intel Mobile Communications wireless business), software and services (McAfee, Wind River) "
                  "and NAND flash memory (all other)"}
BLINE["F2010"], BLINE["F2012"] = BLINE["F2009"], BLINE["F2011"]
STMT = r"(?i)^consolidated statements of (income|operations)( \| \d+)?$"
NV = []


def segments(p, rev_total):
    """The segment note's net revenue table (three years): the groups above 'Total net revenue'; a label line with no figures opens a
    group whose unlabelled line is its subtotal (asserted to equal its lines)."""
    ls = lines(p)
    want = "Total net revenue | " + " | ".join(f"{x:,.0f}" for x in rev_total)
    kt = next(k for k in range(len(ls)) if ls[k].strip() == want)
    k0 = max(k for k in range(kt) if ls[k].strip() == "Net revenue")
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


def vintage(key, fy, prev):
    sid, p, _ = DOC[key]
    pubd = SOURCES[sid]["published"]
    an = r"SELECTED FINANCIAL DATA"
    got = {}
    for k, lab in [("rev_m", r"Net revenue"), ("gm_m", r"Gross margin"), ("rd_m", r"Research and development( \(R&D\))?"),
                   ("oi_m", r"Operating income"), ("ni_m", r"Net income"), ("eps", r"Diluted"),
                   ("shares_m", r"(Weighted average diluted common shares )?outstanding")]:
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
            if ys in prev["eps_normalized"]:            # the filings agree where they overlap (revenue and shares; EPS below)
                assert rev[ys] == prev["revenue_usd_b"][ys] and sh[ys] == prev["diluted_shares_m"][ys], (key, y)
                assert eps[ys] == (0.92 if y == 2008 else prev["eps_normalized"][ys]) or y == 2009, (key, y, eps[ys])
        else:                                           # carried from the latest earlier filing that reports it
            eps[ys], eps_src[ys], eps_pub[ys], eps_rows[ys] = (prev["eps_normalized"][ys], prev["eps_sources"][ys],
                                                               prev["eps_published"][ys], prev["eps_rows"][ys])
            rev[ys], rev_src[ys] = prev["revenue_usd_b"][ys], prev["revenue_sources"][ys]
            sh[ys], sh_src[ys], sh_pub[ys] = prev["diluted_shares_m"][ys], prev["shares_sources"][ys], prev["shares_published"][ys]
    # FY2008 and FY2009 at the company's figures excluding only their listed one-offs, from the Q4 2009 release, in every vintage
    # that holds the year (the ACN rule; the JPM FY2017 and AXP FY2018 encoding)
    for y, e, gaap in ((2008, FY08_EX, 0.92), (2009, FY09_EX, 0.77)):
        ys = str(y)
        if ys in eps:
            assert eps[ys] in (gaap, e), (key, y)
            eps[ys], eps_src[ys], eps_pub[ys] = e, "IC33", SOURCES["IC33"]["published"]
            eps_rows[ys] = [EXROW] + [r_ for r_ in eps_rows[ys] if r_ != EXROW]
    lead, down, life, comp = WHY[key]
    qs = [quote(p, x) for x in (lead, down, life, comp) if x]
    quote(p, EXCH[key])
    quote(p, CAL)
    quote(p, CLOUDQ[key])
    # no Intel 10-K of FY2009-FY2012 uses the word 'cyclical' (asserted, so a new reading would fail here)
    assert not re.search(r"(?i)\bcyclical", joined(p)), key
    # the fiscal year ends the 10-K's Item 6 balance-sheet header states
    hdr = next(x for x in lines(p) if x.startswith("(Dollars in Millions) | Dec."))
    CHECK[p].append(hdr)
    ends = {}
    for y in range(fy, fy - 5, -1):
        e_ = fiscal_end(y)
        assert f"Dec. {e_.day}, {y}" in hdr, (key, y, hdr)
        ends[str(y)] = e_.isoformat()
    why = (" ".join(f"'{x}'" for x in qs) + f" (FY{fy} 10-K); DURABLE: no Intel 10-K of FY2006-FY{fy} calls its own business cyclical "
           "(the MU rule; the word appears in none of FY2009-FY{fy}); no theme in taxonomy_eras.json is live for a microprocessor maker "
           "(OFFSHORE is scoped to IT services), so the watch list is empty and the downturn words stay here (the PEP obesity rule)"
           ).replace("FY{fy}", f"FY{fy}")
    rev3, ra = row(p, r"Net revenue", STMT, n=3)
    oi3, rb = row(p, r"Operating income", STMT, n=3)
    pti3, rc = row(p, r"Income before taxes", STMT, n=3)
    tax3, rd_ = row(p, r"Provision for taxes", STMT, n=3)
    gm3, re_ = row(p, r"Gross margin", STMT, n=3)
    ocf, rf = row(p, r"Net cash provided by operating activities", r"Cash flows provided by \(used for\) operating activities", n=3)
    capex, rg = row(p, r"Additions to property, plant and equipment", r"Cash flows provided by \(used for\) investing activities", n=3)
    assert rev3[0] == item6[fy]["rev_m"] and oi3[0] == item6[fy]["oi_m"] and gm3[0] == item6[fy]["gm_m"], key
    divq, rate = DIVQ[key]
    quote(p, divq)
    buy = quote(p, BUYQ[key])
    groups = segments(p, rev3)
    srcs = sorted(set(eps_src.values()) | set(rev_src.values()) | set(sh_src.values()) | {sid}, key=lambda s: int(s[2:]))
    v = {"published": pubd, "sources": srcs, "fy_label": f"FY{fy % 100:02d}", "kind": "DURABLE", "why": why,
         "eps_normalized": eps, "eps_sources": eps_src, "eps_published": eps_pub, "eps_excluded": {},
         "revenue_usd_b": rev, "revenue_sources": rev_src, "diluted_shares_m": sh, "shares_sources": sh_src,
         "shares_published": sh_pub, "eps_rows": eps_rows, "fiscal_year_ends": ends,
         "normalization": ("diluted EPS, each year from the latest filing that reports it: " +
                           ", ".join(f"FY{y % 100:02d} " + ("the Q4 2009 release" if eps_src[str(y)] == "IC33" else
                                     SOURCES.get(eps_src[str(y)], old["sources"].get(eps_src[str(y)]))["title"].replace("Intel ", ""))
                                     for y in years) +
                           f"; GAAP, except FY08 ${FY08_EX:.2f} and FY09 ${FY09_EX:.2f}, the company's figures excluding only their "
                           "listed one-offs (the Clearwire impairment; the EC fine and the AMD settlement) from the Q4 2009 release "
                           "(the ACN rule; GAAP $0.92 and $0.77); no other year meets the AAPL FY2002 test or its mirror, and the "
                           "non-GAAP figures of 2011-2012 also remove the amortization of acquisition-related intangibles, which "
                           "recurs"),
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
         "rows": [ra, rb, rc, rd_, re_, rf, rg], "cloud_quote": CLOUDQ[key]}
    return v


prev = old["history_vintages"][-1]
for key, fy in (("F2009", 2009), ("F2010", 2010), ("F2011", 2011), ("F2012", 2012)):
    v = vintage(key, fy, prev)
    NV.append(v)
    prev = v
# each Q4 print's year equals the 10-K that follows it, but FY2010 (the chipset charge: $2.05 in the release, $2.01 in the 10-K) and
# FY2009 (the company's figure in both)
for pr_, v in ((Q409, NV[0]), (Q410, NV[1]), (Q411, NV[2]), (Q412, NV[3])):
    a = pr_["fy_actual"]
    y = str(a["fy"])
    assert round(v["revenue_usd_b"][y], 6) == a["revenue_usd_b"] and v["diluted_shares_m"][y] == a["diluted_shares_m"], y
    assert v["eps_normalized"][y] == a["eps_normalized"] or (y == "2010" and (a["eps_normalized"], v["eps_normalized"][y]) == (2.05, 2.01))
Q410["fy_actual"]["normalization_note"] += " until the FY2010 10-K"   # the 10-K's $2.01 and the charge are not public yet

# ── guides: the next quarter's revenue, a dollar level, read against the year-ago quarter from its own release (the NVDA level rule) ─
G = []
FYW = {}   # display: the fiscal-year revenue words a release gives beside the quarter's range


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
guide("Q409", "Q1 2010", 2010, "Revenue: $9.7 billion, plus or minus $400 million.", 9700, 400, R(OLDP["Q1 2009"]), "Q1 2009",
      ["Gross margin percentage: 61 percent, plus or minus 2 percentage points."], "Q4 2009 release")
guide("Q110", "Q2 2010", 2010, "Revenue: $10.2 billion, plus or minus $400 million.", 10200, 400, R(OLDP["Q2 2009"]), "Q2 2009",
      ["Gross margin percentage: 64 percent, plus or minus a couple percentage points."], "Q1 2010 release")
guide("Q210", "Q3 2010", 2010, "Revenue: $11.6 billion, plus or minus $400 million.", 11600, 400, R(OLDP["Q3 2009"]), "Q3 2009",
      ["Gross margin: 67 percent, plus or minus a couple percentage points."], "Q2 2010 release")
guide("U0810", "Q3 2010", 2010, "The company now expects third-quarter revenue to be $11.0 billion, plus or minus $200 million, compared "
      "to the previous expectation of between $11.2 and $12.0 billion.", 11000, 200, R(OLDP["Q3 2009"]), "Q3 2009",
      ["The company’s expectation for third-quarter gross margin is now 66 percent, plus or minus a point, lower than the previous "
       "expectation of 67 percent, plus or minus a couple of points."], "8-K of 2010-08-27")
guide("Q310", "Q4 2010", 2010, "Revenue: $11.4 billion, plus or minus $400 million.", 11400, 400, R(Q409), "Q4 2009",
      ["Gross margin: 67 percent, plus or minus a couple percentage points."], "Q3 2010 release")
guide("Q410", "Q1 2011", 2011, "Revenue: $11.5 billion, plus or minus $400 million.", 11500, 400, R(Q110), "Q1 2010",
      ["Gross margin percentage: 64 percent, plus or minus a couple percentage points."], "Q4 2010 release")
guide("U0111", "Q1 2011", 2011, "The company now expects first-quarter revenue to be $11.7 billion, plus or minus $400 million, compared "
      "to the previous expectation of $11.5 billion, plus or minus $400 million.", 11700, 400, R(Q110), "Q1 2010",
      ["The effects of the chipset issue and these transactions are incorporated into the company’s revised outlook.",
       "The full-year revenue growth percentage is now expected to be in the mid-to high teens, compared to the company’s prior "
       "expectation of approximately 10 percent."], "8-K of 2011-01-31")
guide("Q111", "Q2 2011", 2011, "Revenue: $12.8 billion, plus or minus $500 million.", 12800, 500, R(Q210), "Q2 2010",
      ["Non-GAAP revenue: Excluding certain acquisition related accounting impacts, the revenue forecast is $12.85 billion, plus or "
       "minus $500 million."], "Q1 2011 release")
guide("Q211", "Q3 2011", 2011, "Revenue: $14.0 billion, plus or minus $500 million.", 14000, 500, R(Q310), "Q3 2010",
      ["Non-GAAP revenue: $14.1 billion, plus or minus $500 million, excluding certain acquisition-related accounting impacts."],
      "Q2 2011 release")
guide("Q311", "Q4 2011", 2011, "Revenue: $14.7 billion, plus or minus $500 million, on both a GAAP and Non-GAAP basis.", 14700, 500,
      R(Q410), "Q4 2010", ["Gross margin percentage: 65 percent, plus or minus a couple percentage points."], "Q3 2011 release")
guide("U1211", "Q4 2011", 2011, "The company now expects fourth-quarter revenue to be $13.7 billion, plus or minus $300 million, on both "
      "a GAAP and non-GAAP basis, lower than the previous expectation of $14.7 billion, plus or minus $500 million.", 13700, 300,
      R(Q410), "Q4 2010", [], "8-K of 2011-12-12")
guide("Q411", "Q1 2012", 2012, "Revenue: $12.8 billion, plus or minus $500 million.", 12800, 500, R(Q111), "Q1 2011", [],
      "Q4 2011 release")
guide("Q112", "Q2 2012", 2012, "Revenue: $13.6 billion, plus or minus $500 million.", 13600, 500, R(Q211), "Q2 2011", [],
      "Q1 2012 release")
guide("Q212", "Q3 2012", 2012, "Revenue: $14.3 billion, plus or minus $500 million.", 14300, 500, R(Q311), "Q3 2011",
      ["Revenue up between 3 percent and 5 percent year over year, down from the prior expectation for high single-digit growth."],
      "Q2 2012 release")
guide("U0912", "Q3 2012", 2012, "The company now expects third-quarter revenue to be $13.2 billion, plus or minus $300 million, compared "
      "to the previous expectation of $13.8 billion to $14.8 billion.", 13200, 300, R(Q311), "Q3 2011",
      ["All other quarterly and full-year expectations have been withdrawn and will be updated with the company’s third-quarter "
       "earnings report on Oct. 16."], "8-K of 2012-09-07")
guide("Q312", "Q4 2012", 2012, "Revenue: $13.6 billion, plus or minus $500 million.", 13600, 500, R(Q411), "Q4 2011", [],
      "Q3 2012 release")
guide("Q412", "Q1 2013", 2013, "Revenue: $12.7 billion, plus or minus $500 million.", 12700, 500, R(Q112), "Q1 2012",
      ["Revenue: low single-digit percentage increase."], "Q4 2012 release")
guide("Q113", "Q2 2013", 2013, "Revenue: $12.9 billion, plus or minus $500 million.", 12900, 500, R(Q212), "Q2 2012",
      ["Revenue: low single-digit percentage increase, unchanged from prior expectations."], "Q1 2013 release")
guide("Q213", "Q3 2013", 2013, "Revenue: $13.5 billion, plus or minus $500 million.", 13500, 500, R(Q312), "Q3 2012",
      ["Revenue: Approximately flat year-on-year, down from prior expectations of low single digit percentage increase."],
      "Q2 2013 release")
guide("Q313", "Q4 2013", 2013, "Revenue: $13.7 billion, plus or minus $500 million.", 13700, 500, R(Q412), "Q4 2012", [],
      "Q3 2013 release")
# each guide's year-ago quarter is its own release's revenue (the prints above, or the 2008-2009 sheet's Q1-Q3 2009)
for g in G:
    assert g["prior_label"] == f"Q{g['quarter'][1]} {int(g['quarter'][3:]) - 1}", g["doc"]
G.sort(key=lambda g: g["published"])

# ── dividends: the quarterly rate the board approved or declared, from the filing that first states it ─────────────────────────
DV = []
for key, rate, s in [
        ("D1110", 0.18, "Intel Corporation today announced that its board of directors has approved a 15 percent increase in the quarterly "
         "cash dividend to 18 cents per share (72 cents per share on an annual basis), beginning with the dividend that will be declared "
         "in the first quarter of 2011."),
        ("D0111", 0.1812, "Intel Corporation today announced that its board of directors has declared an 18.12 cents per share quarterly "
         "dividend (72.48 cents per share on an annual basis), reflecting the previously announced 15 percent increase from the fourth "
         "quarter of 2010."),
        ("D0511", 0.21, "Intel Corporation today announced that its board of directors has approved a 16 percent increase in the quarterly "
         "cash dividend to 21 cents per share (84 cents per share on an annual basis), beginning with the dividend that will be declared "
         "in the third quarter of 2011."),
        ("D0512", 0.225, "Intel Corporation today announced that its board of directors has approved a 7 percent increase in the quarterly "
         "cash dividend to 22.5 cents per share (90 cents per share on an annual basis), beginning with the dividend that will be "
         "declared in the third quarter of 2012.")]:
    sid, p, _ = DOC[key]
    DV.append({"published": SOURCES[sid]["published"], "source": sid, "quarterly": rate,
               "note": f"${rate:g} quarterly ('{quote(p, s)}', {SOURCES[sid]['title'].split(':')[0]} of {SOURCES[sid]['published']})"})

# ── the sheet: the 2008-2009 facts unchanged, this range's appended ────────────────────────────────────────────────────────────────
f["sources"] = dict(sorted({**old["sources"], **SOURCES}.items(), key=lambda kv: int(kv[0][2:])))
f["history_vintages"] = old["history_vintages"] + NV
f["prints"] = old["prints"] + PR
f["guides"] = old["guides"] + G
f["dividends"] = old["dividends"] + DV
f["_doc"] = old["_doc"].replace("Generated by retro/generators/intc/gen_intc.py", "Generated by retro/generators/intc/gen_intc.py "
                                "(2008-2009) and gen_intc_1013.py (2010-2013)")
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
ck = A.checklist or os.path.join(SP, "checklist_intc_1013.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({k: v for k, v in CHECK.items() if v}, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(NV)} vintages, +{len(PR)} prints, +{len(G)} guides, +{len(DV)} dividends, +{len(SOURCES)} sources; "
      f"{sum(len(v) for v in CHECK.values())} quotes in {ck}")
for p_ in PR:
    print(p_["quarter"], p_["published"], p_["sales_pct"], p_["seq_pct"], p_["gross_margin_bp"], p_["opex_gap_pp"],
          p_["inventory_gap_pp"], p_["op_margin_bp"], p_["eps_q"], p_["eps_q_prior"])
for g in G:
    print(g["quarter"], g["published"], g["level_m"], g["yoy_pct"])
for v in NV:
    print(v["published"], v["eps_normalized"], v["groups"])
