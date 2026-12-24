#!/usr/bin/env python3
"""Extend retro/facts/INTC.json with 2018-2021 (filings accepted 2017-12-31 to 2021-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_intc.py: every raw figure is read from its own labelled row of a named table (the row text is kept in
the fact and written to the verbatim checklist), every rate, margin and change is computed, never typed, and every quoted sentence is
asserted present in its own filing word for word. Only filings accepted on or before 2021-12-31 are read. The downloads (keep them
outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 50863 <dir>
    python3 retro/tools/edgar.py fetch 50863 <dir> --from 2017-10-20 --to 2021-12-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q

    python3 -I retro/generators/intc/gen_intc_1821.py --filings <dir> [--facts-in <2008-2017 sheet>] [--out retro/facts/INTC.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_intc_1821.json

--facts-in is the 2008-2017 sheet gen_intc.py, gen_intc_1013.py and gen_intc_1417.py write (default: retro/facts/INTC.json, which must
then hold 2008-2017 only). The year-ago quarters of the 2018 prints and guides (Q1-Q4 2017) and the years the new vintages carry from
earlier 10-Ks are read from that sheet's own facts (each with its source and row). Source ids IC87-IC108 are this range's. What the batch
reads and decides is in retro/README.md, "INTC 2018-2021".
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
CIK = 50863
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("INTC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
FACTS_IN = A.facts_in or os.path.join(REPO, "retro", "facts", "INTC.json")
old = json.load(open(FACTS_IN, encoding="utf-8"))
assert all(s["published"] <= "2017-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2017 sheet"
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
        i = next(k for k in range(i, len(ls)) if re.search(a, ls[k], re.I))
    for k in range(i, len(ls)):
        cells = cells_of(ls[k])
        if re.fullmatch(label, cells[0], re.I) and len(cells) > 1 and all(NUMCELL.match(c) for c in cells[1:] if c):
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


def inv_total(p, anchor=r"^consolidated (summary balance sheet data|condensed balance sheets|balance sheets)$"):
    """The unlabelled total row under 'Finished goods' in a release's balance sheet (asserted to equal the three lines above it)."""
    ls = lines(p)
    i = next(k for k in range(len(ls)) if re.search(anchor, ls[k], re.I))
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
    ("Q417", "IC87", "0000050863-18-000003", REL.format("fourth-quarter 2017"), "the Q4 2017 print, FY2017, the Q1 2018 outlook, the "
     "full-year 2018 outlook (GAAP EPS, operating margin, revenue) and the quarterly dividend the board declared"),
    ("F2017", "IC88", "0000050863-18-000007", "Intel FY2017 10-K", "history vintage FY2017 (Item 6: 2013-2017); the 'why'"),
    ("Q118", "IC89", "0000050863-18-000012", REL.format("first-quarter 2018"), "the Q1 2018 print, the Q2 2018 and full-year 2018 outlook"),
    ("Q218", "IC90", "0000050863-18-000021", REL.format("second-quarter 2018"), "the Q2 2018 print, the Q3 2018 and full-year 2018 outlook"),
    ("Q318", "IC91", "0000050863-18-000027", REL.format("third-quarter 2018"), "the Q3 2018 print, the Q4 2018 and full-year 2018 outlook"),
    ("Q418", "IC92", "0000050863-19-000003", REL.format("fourth-quarter 2018"), "the Q4 2018 print, FY2018, the Q1 2019 and full-year "
     "2019 outlook and the quarterly dividend the board declared"),
    ("F2018", "IC93", "0000050863-19-000007", "Intel FY2018 10-K", "history vintage FY2018 (Item 6: 2014-2018); the 'why'"),
    ("Q119", "IC94", "0000050863-19-000012", REL.format("first-quarter 2019"), "the Q1 2019 print, the Q2 2019 and full-year 2019 outlook"),
    ("Q219", "IC95", "0000050863-19-000022", REL.format("second-quarter 2019"), "the Q2 2019 print, the Q3 2019 and full-year 2019 outlook"),
    ("Q319", "IC96", "0000050863-19-000028", REL.format("third-quarter 2019"), "the Q3 2019 print, the Q4 2019 and full-year 2019 outlook"),
    ("Q419", "IC97", "0000050863-20-000007", REL.format("fourth-quarter 2019"), "the Q4 2019 print, FY2019, the Q1 2020 and full-year "
     "2020 outlook and the quarterly dividend the board declared"),
    ("F2019", "IC98", "0000050863-20-000011", "Intel FY2019 10-K", "history vintage FY2019 (Item 6: 2015-2019); the 'why'"),
    ("Q120", "IC99", "0000050863-20-000016", REL.format("first-quarter 2020"), "the Q1 2020 print, the Q2 2020 outlook and the full-year "
     "2020 guidance not provided"),
    ("Q220", "IC100", "0000050863-20-000025", REL.format("second-quarter 2020"), "the Q2 2020 print, the Q3 2020 and full-year 2020 "
     "outlook"),
    ("Q320", "IC101", "0000050863-20-000042", REL.format("third-quarter 2020"), "the Q3 2020 print, the Q4 2020 and full-year 2020 "
     "outlook"),
    ("P0121", "IC102", "0001193125-21-009142", "Intel 8-K: CEO succession and the fourth-quarter 2020 expectation (Items 2.02, 5.02, 7.01, "
     "exhibit 99.1)", "the Q4 2020 revenue and EPS expectation, in words"),
    ("Q420", "IC103", "0000050863-21-000009", REL.format("fourth-quarter 2020"), "the Q4 2020 print, FY2020, the Q1 2021 outlook and the "
     "quarterly dividend the board declared"),
    ("F2020", "IC104", "0000050863-21-000010", "Intel FY2020 10-K", "history vintage FY2020 (Item 6: 2016-2020); the 'why'"),
    ("U0321", "IC105", "0001193125-21-091374", "Intel 8-K: 'Intel Provides Financial Update and Full-year Business Outlook' (Item 7.01, "
     "exhibit 99.2)", "the full-year 2021 outlook (GAAP EPS, gross margin, revenue) and the Q1 2021 expectation, in words"),
    ("Q121", "IC106", "0000050863-21-000017", REL.format("first-quarter 2021"), "the Q1 2021 print, the Q2 2021 and full-year 2021 outlook"),
    ("Q221", "IC107", "0000050863-21-000029", REL.format("second-quarter 2021"), "the Q2 2021 print, the Q3 2021 and full-year 2021 "
     "outlook"),
    ("Q321", "IC108", "0000050863-21-000037", REL.format("third-quarter 2021"), "the Q3 2021 print, the Q4 2021 and full-year 2021 "
     "outlook"),
]
DOC = {}     # key -> (sid, path of the document read, acc)
for key, sid, acc, title, sup in SRC:
    src(sid, acc, title, sup)
    pat = "10-K__*.rows.txt" if key.startswith("F") else ("EX-99.2_*.rows.txt" if key == "U0321" else "EX-99.1_*.rows.txt")
    DOC[key] = (sid, path(acc, pat), acc)
pubs = [SOURCES[s[1]]["published"] for s in SRC]
assert pubs == sorted(pubs), "source ids follow publication"
P = lambda key: DOC[key][1]
OLDP = {p["quarter"]: p for p in old["prints"]}

# ── prints: each release's quarter against the year-ago quarter in the same release (located by the header's dates) ────────────────
PR = []
AN = r"^consolidated (summary statement of income data( and other information)?|condensed statements of income and other information|statements of income and other information)$"
BS = r"^consolidated (summary balance sheet data|condensed balance sheets|balance sheets)$"
EPSLAB = r"(DILUTED EARNINGS( \(LOSS\))? PER SHARE OF COMMON STOCK|Earnings per share ?[—-] ?diluted)"
MON = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
MABB = {m[:3]: i + 1 for i, m in enumerate(MON)}
DATE = re.compile(r"(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.? (\d{1,2}), ?(\d{4})")


def header_dates(p, anchor):
    """The dates of the first header row after `anchor` (a line with two or more dates), as ISO strings in column order."""
    ls = lines(p)
    i = next(k for k in range(len(ls)) if re.search(anchor, ls[k], re.I))
    for k in range(i, i + 8):
        ds = DATE.findall(ls[k])
        if len(ds) >= 2:
            CHECK.setdefault(p, []).append(ls[k])
            return [dt.date(int(y), MABB[m], int(d)).isoformat() for m, d, y in ds]
    raise AssertionError((p, anchor))


def accepted_et(acc):
    return dt.datetime.fromisoformat(ROWS[acc][1].replace("Z", "+00:00")).astimezone(ET)


def print_(key, quarter, fy, q, period_end, prior_end, inv_prior, prev_q, note=None):
    """A release's quarter: the column dated the quarter's end, against the column dated the year-ago quarter's end."""
    sid, p, acc = DOC[key]
    day, when = pub(acc)
    hd = header_dates(p, AN)
    n = len(hd)
    c0, ya = hd.index(period_end), hd.index(prior_end)
    assert (c0, ya) == (0, 1), (quarter, hd)
    rev, a = row(p, r"NET REVENUE", AN, n=n)
    gm, b = row(p, r"GROSS MARGIN", AN, n=n)
    rd, c = row(p, r"Research and development( \(R&D\))?", AN, n=n)
    sga, d = row(p, r"Marketing, general and administrative( \(MG&A\))?", AN, n=n)
    oi, e = row(p, r"OPERATING INCOME( \(LOSS\))?", AN, n=n)
    eps, g = row(p, EPSLAB, AN, n=n)
    sh, h = row(p, r"DILUTED", AN, n=n)
    inv, i = inv_total(p, BS)
    std, j = row(p, r"Short-term debt", BS)
    ltd, k = row(p, r"(Long-term debt|Debt)", BS)
    ce, l_ = row(p, r"Cash and cash equivalents", BS)
    sti, m_ = row(p, r"Short-term investments", BS)
    hb = header_dates(p, BS)
    assert hb[0] == period_end, (quarter, hb)
    assert dt.date.fromisoformat(period_end).weekday() == 5, quarter
    raw = dict(sales_m=rev[c0], sales_prior_m=rev[ya], gross_profit_m=gm[c0], gross_profit_prior_m=gm[ya], rd_m=rd[c0], rd_prior_m=rd[ya],
               sga_m=sga[c0], sga_prior_m=sga[ya], op_income_m=oi[c0], op_income_prior_m=oi[ya], inventory_m=inv[0],
               inventory_prior_m=inv_prior[0], sales_prev_q_m=prev_q[0])
    rows = dict(sales=a, gp=b, rd=c, sga=d, op=e, eps=g, shares=h, inv=i, std=j, ltd=k, cash=l_, sti=m_)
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
          "eps_q": eps[c0], "eps_q_prior": eps[ya], "diluted_shares_m": sh[c0], "cash_b": round((ce[0] + sti[0]) / 1000, 3),
          "ltd_b": round(ltd[0] / 1000, 3), "debt_note": f"short-term and long-term debt ${(std[0] + ltd[0]) / 1000:.3f}B",
          "sales_note": f"net revenue {money(raw['sales_m'])} vs {money(raw['sales_prior_m'])} a year earlier, "
                        f"{money(raw['sales_prev_q_m'])} the quarter before",
          "inventory_note": (f"inventories {money(raw['inventory_m'])} ({period_end}) vs {money(raw['inventory_prior_m'])} a year earlier "
                             "(the release's prior year-end column)" if inv_prior[1] == sid else
                             f"inventories {money(raw['inventory_m'])} ({period_end}) vs {money(raw['inventory_prior_m'])} a year "
                             "earlier (the year-ago quarter's release)"),
          "eps_note": f"GAAP diluted EPS ${eps[c0]:.2f} vs ${eps[ya]:.2f}", "shares_note": f"diluted shares {sh[c0]:,.0f}M",
          "next_print": next_print, "cash_return_text": None}
    # the 'Cash and short-term investments' line the earlier releases print in their supplemental table equals the balance sheet's
    # two lines (asserted where printed; the 2020-2021 releases drop it)
    if any(x.startswith("Cash and short-term investments |") for x in lines(p)):
        assert row(p, r"Cash and short-term investments", r"SUPPLEMENTAL FINANCIAL AND OTHER INFORMATION")[0][0] == ce[0] + sti[0], quarter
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
    v, line = inv_total(p, BS)
    return (v[-1], sid, line)


def RESTR(key):
    """The release's restructuring line, read from its own row (a separate operating-expense line, outside R&D plus MG&A)."""
    v, line = row(P(key), r"Restructuring and other charges", AN)
    return f"charges stay in, as published: '{line}' (a separate operating-expense line, outside R&D plus MG&A)"


NONGAAP = ("the release's non-GAAP figures exclude the acquisition-related adjustments (the amortization of acquisition-related "
           "intangibles above all, which recurs) together with restructuring and other charges, divestiture gains and the tax reform "
           "items, so the figures are GAAP (the AVGO and PFE rule)")
TAXR = ("the quarter's GAAP EPS carries the $5,444M income tax expense of the U.S. tax reform (a loss per share on the basic shares, "
        "as published)")
ASU = ("the year-ago quarter's operating expenses as this release restates them for ASU 2017-07 (adopted in Q1 2018, retrospectively), "
       "as published")
NAND = ("the NAND memory business, agreed to be sold to SK hynix (2020-10-20; first closing after the range), in the GAAP figures as "
        "published")
Q417 = print_("Q417", "Q4 2017", 2017, 4, "2017-12-30", "2016-12-31", ye_inv("Q417"), rev_of(OLDP["Q3 2017"]),
              note=f"{TAXR}; " + RESTR("Q417") + f"; {NONGAAP}")
Q118 = print_("Q118", "Q1 2018", 2018, 1, "2018-03-31", "2017-04-01", inv_of(OLDP["Q1 2017"]), rev_of(Q417), note=f"{ASU}; {NONGAAP}")
Q218 = print_("Q218", "Q2 2018", 2018, 2, "2018-06-30", "2017-07-01", inv_of(OLDP["Q2 2017"]), rev_of(Q118),
              note=f"{ASU}; Wind River divested in the quarter, as published; {NONGAAP}")
Q318 = print_("Q318", "Q3 2018", 2018, 3, "2018-09-29", "2017-09-30", inv_of(OLDP["Q3 2017"]), rev_of(Q218), note=f"{ASU}; {NONGAAP}")
Q418 = print_("Q418", "Q4 2018", 2018, 4, "2018-12-29", "2017-12-30", ye_inv("Q418"), rev_of(Q318), note=f"{ASU}; {NONGAAP}")
Q119 = print_("Q119", "Q1 2019", 2019, 1, "2019-03-30", "2018-03-31", inv_of(Q118), rev_of(Q418), note=NONGAAP)
Q219 = print_("Q219", "Q2 2019", 2019, 2, "2019-06-29", "2018-06-30", inv_of(Q218), rev_of(Q119), note=NONGAAP)
Q319 = print_("Q319", "Q3 2019", 2019, 3, "2019-09-28", "2018-09-29", inv_of(Q318), rev_of(Q219), note=NONGAAP)
Q419 = print_("Q419", "Q4 2019", 2019, 4, "2019-12-28", "2018-12-29", ye_inv("Q419"), rev_of(Q319),
              note=f"the smartphone modem business divested and the IM Flash interest sold in the quarter, as published; {NONGAAP}")
Q120 = print_("Q120", "Q1 2020", 2020, 1, "2020-03-28", "2019-03-30", inv_of(Q119), rev_of(Q419), note=NONGAAP)
Q220 = print_("Q220", "Q2 2020", 2020, 2, "2020-06-27", "2019-06-29", inv_of(Q219), rev_of(Q120), note=NONGAAP)
Q320 = print_("Q320", "Q3 2020", 2020, 3, "2020-09-26", "2019-09-28", inv_of(Q319), rev_of(Q220), note=NONGAAP)
Q420 = print_("Q420", "Q4 2020", 2020, 4, "2020-12-26", "2019-12-28", ye_inv("Q420"), rev_of(Q320),
              note=f"{NAND}; " + RESTR("Q420") + f"; {NONGAAP}")
Q121 = print_("Q121", "Q1 2021", 2021, 1, "2021-03-27", "2020-03-28", inv_of(Q120), rev_of(Q420),
              note=f"{NAND}; " + RESTR("Q121") + f"; {NONGAAP} (and from 2021 the NAND business)")
Q221 = print_("Q221", "Q2 2021", 2021, 2, "2021-06-26", "2020-06-27", inv_of(Q220), rev_of(Q121),
              note=f"{NAND}; " + RESTR("Q221") + f"; {NONGAAP} (and from 2021 the NAND business)")
Q321 = print_("Q321", "Q3 2021", 2021, 3, "2021-09-25", "2020-09-26", inv_of(Q320), rev_of(Q221),
              note=f"{NAND}; {NONGAAP} (and from 2021 the NAND business)")
# each year-ago column equals the year-ago quarter's own release (revenue asserted; the other lines listed where a later release
# prints them differently, used as the later release prints them)
BYQ = {p["quarter"]: p for p in list(old["prints"]) + PR}
RECAST = {}
for p_ in PR:
    y0 = BYQ.get(f"Q{p_['q']} {p_['fy'] - 1}")
    assert p_["raw"]["sales_prior_m"] == y0["raw"]["sales_m"], p_["quarter"]
    assert p_["period_end"] > y0["period_end"]
    for k in ("gross_profit", "rd", "sga", "op_income"):
        if p_["raw"][f"{k}_prior_m"] != y0["raw"][f"{k}_m"]:
            RECAST[(p_["quarter"], k)] = (y0["raw"][f"{k}_m"], p_["raw"][f"{k}_prior_m"])
# the Q1-Q4 2018 releases restate the year-ago operating lines for ASU 2017-07 (the pension cost presentation), and the 2020 releases
# print each 2019 quarter's MG&A $50M higher (prior period amounts reclassified to conform, operating income unchanged): used as the
# later release prints them, as in 2010-2017
assert RECAST == {('Q1 2018', 'gross_profit'): (9147.0, 9160.0), ('Q1 2018', 'rd'): (3326.0, 3311.0), ('Q1 2018', 'sga'): (2104.0, 2099.0),
                  ('Q1 2018', 'op_income'): (3599.0, 3632.0), ('Q2 2018', 'gross_profit'): (9098.0, 9096.0),
                  ('Q2 2018', 'rd'): (3275.0, 3262.0), ('Q2 2018', 'sga'): (1854.0, 1850.0), ('Q2 2018', 'op_income'): (3827.0, 3842.0),
                  ('Q3 2018', 'gross_profit'): (10057.0, 10064.0), ('Q3 2018', 'rd'): (3223.0, 3209.0), ('Q3 2018', 'sga'): (1666.0, 1661.0),
                  ('Q3 2018', 'op_income'): (5115.0, 5141.0), ('Q4 2018', 'gross_profit'): (10767.0, 10778.0),
                  ('Q4 2018', 'rd'): (3274.0, 3253.0), ('Q4 2018', 'sga'): (1850.0, 1842.0), ('Q4 2018', 'op_income'): (5395.0, 5435.0),
                  ('Q1 2020', 'sga'): (1533.0, 1583.0), ('Q2 2020', 'sga'): (1589.0, 1639.0), ('Q3 2020', 'sga'): (1486.0, 1536.0),
                  ('Q4 2020', 'sga'): (1542.0, 1592.0)}, RECAST
for p_ in (Q120, Q220, Q320, Q420):
    p_["note"] = ("the year-ago quarter's MG&A as this release prints it, $50M above its own release (prior period amounts reclassified "
                  "to conform), as published; " + p_["note"])

# ── the Q4 prints' full years (the release's twelve-month columns) extend the history until the 10-K ──────────────────────────────
for pr_, key, fy in ((Q417, "Q417", 2017), (Q418, "Q418", 2018), (Q419, "Q419", 2019), (Q420, "Q420", 2020)):
    sid, p, _ = DOC[key]
    hd = header_dates(p, AN)
    assert len(hd) == 4 and hd[2] == pr_["period_end"] and hd[3] < hd[2], (key, hd)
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

# FY2017 and the AAPL FY2002 test: the one-off the Q4 2017 release lists, the $5,444M income tax expense of the tax reform, against the
# year's $9,601M net income: under it, so the year is not distorted; no filing prints the year's EPS excluding only it (the
# reconciliation's $3.46 also removes the recurring amortization of acquisition-related intangibles; its per-share effects are never an
# EPS: the JPM, SCHW and META reading), so FY2017 is GAAP $1.99 (asserted)
TAXREF, tr_row = row(P("Q417"), r"Income tax reform", r"SUPPLEMENTAL RECONCILIATIONS OF GAAP ACTUALS", n=4)
NI17, ni_row = row(P("Q417"), r"GAAP NET INCOME \(LOSS\)", r"SUPPLEMENTAL RECONCILIATIONS OF GAAP ACTUALS", n=4)
assert TAXREF[2] == 5444 and NI17[2] == 9601 and TAXREF[2] < NI17[2]
FY17_TEST = (f"FY2017's listed one-off, the tax reform's ${TAXREF[2]:,.0f}M income tax expense ('{tr_row}'), is under the year's "
             f"${NI17[2]:,.0f}M net income ('{ni_row}'), so the year is not distorted (the AAPL FY2002 test), and no filing prints its EPS "
             "excluding only it: GAAP $1.99")

# ── history vintages: the FY2017-FY2020 10-Ks, ten fiscal years each, every year from the latest filing that reports it ─────────
WHY = {   # (business sentence, demand sentence, competitor sentence)
    "F2017": ("We are a world leader in the design and manufacturing of essential technologies that power the cloud and an increasingly "
              "smart, connected world.",
              "Demand for our products is variable and hard to predict.",
              "In the data center market segment, we are a leading provider of data center platforms, and face competition from companies "
              "using ARM architecture or other technologies."),
    "F2018": ("We are a world leader in the design and manufacturing of essential technologies that power the cloud and an increasingly "
              "smart, connected world.",
              "Demand for our products is variable and hard to predict.",
              "We are a leading provider of data center platforms, and face competition from incumbent competitors such as AMD, providers "
              "of accelerator products such as NVIDIA, and companies using ARM architecture, as well as from new entrants developing "
              "products customized for specific data center workloads and from internally developed solutions by cloud service providers "
              "and others."),
    "F2019": ("we are a world leader in the design and manufacturing of essential technologies that power the cloud and an increasingly "
              "smart, connected world.",
              "Demand for our products is variable and hard to predict.",
              "We face strong competition from AMD, as well as vendors who use applications processors based on ARM* architecture, such as "
              "Qualcomm Inc. (Qualcomm), and customers who internally develop their own semiconductors."),
    "F2020": ("We are now entering the era of distributed intelligence, where computing is pervasive and so many things in our lives—our "
              "homes, our cars, our hospitals, and our cities—now function like computers.",
              "Demand for our products is variable and hard to predict.",
              "We operate in a particularly competitive market with strong competition from AMD; vendors who use applications processors "
              "based on ARM architecture, such as Qualcomm Inc. (Qualcomm); and customers who internally develop their own semiconductors, "
              "which now include Apple Inc. (Apple).")}
# each 10-K's own words on the cloud (read only from CLOUD's live date, by the builder): the cloud as a market Intel's data center
# platforms serve, and, from the FY2017 10-K, the shift of workloads from its enterprise customers to its cloud service provider
# customers
CLOUDQ = {
    "F2017": ("The cloud and communications service provider market segments continue to grow significantly, while the enterprise and "
              "government market segment continues to decline as workloads move to the public cloud.",
              "DCG platform products are sold across all three market segments."),
    "F2018": ("Growth was fueled by strong demand in key workloads like AI and network function virtualization in the cloud service "
              "provider and communications service provider market segments.",
              "DCG platform products are sold across the cloud service provider, communication service provider, and enterprise and "
              "government market segments."),
    "F2019": ("The shift of data center workloads to the cloud has also adversely affected, and may continue to affect, sales to enterprise "
              "and government market segment customers when end users have elected to migrate workloads.",
              "In the first half of 2019, DCG customers, specifically the cloud service providers and enterprise and government market "
              "segments absorbed capacity and worked through inventory after a historic customer-driven platform refresh in 2018."),
    "F2020": ("The shift of data center workloads to the cloud has also adversely affected, and may continue to affect, sales to enterprise "
              "and government market segment customers when end users have elected to migrate workloads.",
              "Cloud revenue grew in 2020, driven by rapidly expanding hyperscaler demand for capacity, peaking in the first half with "
              "inventory digestion throughout the remainder of the year.")}
CLIMQ = {   # each 10-K's own climate words (ENERGY_TRANSITION)
    "F2017": "We also see the potential for higher energy costs driven by climate change regulations if, for example, utility companies "
             "pass on their costs to their customers.",
    "F2018": "Regulations in response to climate change could result in increased manufacturing costs associated with air pollution "
             "requirements, and increased compliance and energy costs.",
    "F2019": "Regulations in response to climate change could result in increased manufacturing costs associated with air pollution "
             "requirements, and increased compliance and energy costs.",
    "F2020": "Regulations in response to climate change could result in increased manufacturing costs associated with air pollution "
             "requirements and increased compliance and energy costs."}
STREAMQ = {"F2017": "Today, CCG spans a broader set of devices and a wider array of uses, such as smart homes, virtual reality, and video "
                    "streaming."}
EVQ = {   # each 10-K's automotive words (EV, live from 2020-01-01): Mobileye's driver assistance and autonomous driving
    "F2018": "Our big bets are memory, autonomous driving, and 5G, and we have made progress on all fronts to expand and compete in the "
             "data-centric world.",
    "F2019": "Mobileye is the global leader in the development of computer vision and machine learning-based sensing, data analysis, "
             "localization, mapping, and driving policy technology for ADAS and autonomous driving.",
    "F2020": "Our 5th Gen EyeQ5 SoC is designed to act as the central computer for fully autonomous driving vehicles."}
CYCQ = {   # the word 'cyclical' (the kind): FY2019's inventory valuation sentence (market conditions), FY2020's enterprise business
    "F2019": ("Additionally, inventory valuation is impacted by cyclical changes in market conditions and the associated pricing "
              "environment.", "DURABLE"),
    "F2020": ("The on-premises enterprise business experienced cyclical declines due to sustained COVID-19 workplace trends and "
              "macroeconomic uncertainty; enterprise customers continue to embrace cloud as an alternative to traditional legacy "
              "architectures.", "CYCLICAL")}
EXCH = {"F2017": "market on which Intel’s common stock (symbol INTC) is traded is the Nasdaq Global Select Market.",
        "F2018": "market on which Intel’s common stock (symbol INTC) is traded is the Nasdaq Global Select Market.",
        "F2019": "market on which Intel’s common stock (symbol INTC) is traded is the Nasdaq Global Select Market.",
        "F2020": "market on which Intel's common stock (symbol INTC) is traded is the Nasdaq Global Select Market."}
CAL = "We have a 52- or 53-week fiscal year that ends on the last Saturday in December."
DIVQ = {"F2017": ("The board has declared a quarterly cash dividend of $0.30 per share of common stock for Q1 2018.", 0.30),
        "F2018": ("In Q1 2019, the Board declared a quarterly cash dividend of $0.315 per share of common stock, payable on March 1, 2019 to "
                  "stockholders of record on February 7, 2019.", 0.315),
        "F2019": ("In Q1 2020, the Board of Directors declared a quarterly cash dividend of $0.33 per share of common stock, payable on "
                  "March 1, 2020 to stockholders of record on February 7, 2020.", 0.33),
        "F2020": (None, None)}
BUYQ = {"F2017": "During 2017, we repurchased $3.6 billion of common stock under our authorized common stock repurchase program, compared "
                 "to $2.6 billion in 2016.",
        "F2018": "During 2018, we repurchased $10.7 billion of common stock under our authorized common stock repurchase program, compared "
                 "to $3.6 billion in 2017.",
        "F2019": "During 2019, we repurchased $13.6 billion of common stock under our authorized common stock repurchase program, compared "
                 "to $10.7 billion in 2018.",
        "F2020": "During 2020, we repurchased $14.2 billion of common stock under our authorized common stock repurchase program, compared "
                 "to $13.6 billion in 2019."}
BLINE = {"F2017": "computing platforms: microprocessors and chipsets (Client Computing Group, Data Center Group), the Internet of Things "
                  "Group, the Non-Volatile Memory Solutions Group, the Programmable Solutions Group (FPGAs) and Mobileye (all other)",
         "F2018": "computing platforms: microprocessors and chipsets (Client Computing Group, Data Center Group), the Internet of Things "
                  "Group, the Non-Volatile Memory Solutions Group, the Programmable Solutions Group (FPGAs) and Mobileye",
         "F2019": "computing platforms: microprocessors and chipsets (Client Computing Group, Data Center Group), the Internet of Things "
                  "Group, Mobileye, the Non-Volatile Memory Solutions Group and the Programmable Solutions Group (FPGAs)",
         "F2020": "computing platforms: microprocessors and chipsets (Client Computing Group, Data Center Group), Internet of Things "
                  "(IOTG and Mobileye), the Non-Volatile Memory Solutions Group (NAND, agreed to be sold) and the Programmable Solutions "
                  "Group (FPGAs)"}
SFD = r"^selected financial data$"
STMT = r"^(intel corporation ?)?consolidated statements of income$"
CFS = r"^(intel corporation ?)?consolidated statements of cash flows$"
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


def vintage(key, fy, prev):
    sid, p, _ = DOC[key]
    pubd = SOURCES[sid]["published"]
    hd = header_dates(p, SFD)
    yrs = [int(d[:4]) for d in hd[:5]]
    assert sorted(yrs) == list(range(fy - 4, fy + 1)), (key, hd)
    got = {}
    for k, lab in [("rev_m", r"Net revenue"), ("gm_m", r"Gross margin\d?"), ("rd_m", r"Research and development( \(R&D\))?\d?"),
                   ("sga_m", r"Marketing, general and administrative( \(MG&A\))?\d?"),
                   ("oi_m", r"Operating income\d?"), ("ni_m", r"Net income\d?"), ("eps", r"Diluted"),
                   ("shares_m", r"Weighted average diluted shares of common stock outstanding")]:
        got[k] = row(p, lab, SFD, n=5)
    item6 = {}
    for i, y in enumerate(yrs):
        item6[y] = {k: v[0][i] for k, v in got.items()}
        item6[y]["rows"] = [v[1] for v in got.values()]
    # the fiscal years end on the dates the Item 6 header states
    ends = {}
    for d in hd[:5]:
        y = int(d[:4])
        assert fiscal_end(y).isoformat() == d, (key, d)
        ends[str(y)] = d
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
                assert eps[ys] == prev["eps_normalized"][ys], (key, y, eps[ys])
        else:                                           # carried from the latest earlier filing that reports it
            eps[ys], eps_src[ys], eps_pub[ys], eps_rows[ys] = (prev["eps_normalized"][ys], prev["eps_sources"][ys],
                                                               prev["eps_published"][ys], prev["eps_rows"][ys])
            rev[ys], rev_src[ys] = prev["revenue_usd_b"][ys], prev["revenue_sources"][ys]
            sh[ys], sh_src[ys], sh_pub[ys] = prev["diluted_shares_m"][ys], prev["shares_sources"][ys], prev["shares_published"][ys]
    # FY2008 and FY2009 at the company's figures from the Q4 2009 release, carried while in the ten years (the 2010-2013 encoding)
    for y, e in ((2008, FY08_EX), (2009, FY09_EX)):
        if str(y) in eps:
            assert eps[str(y)] == e and eps_src[str(y)] == "IC33", (key, y)
    # no year of the five meets the AAPL FY2002 test or its mirror on the restructuring and other charges, the one item the statements
    # list outside the operating lines (each year under half its operating income; FY2017's tax reform above)
    restr, rr = row(p, r"Restructuring and other charges", STMT, n=3)
    oi3s, _ = row(p, r"Operating income", STMT, n=3)
    assert all(abs(x) < o / 2 for x, o in zip(restr, oi3s)), (key, restr)
    qs = [quote(p, x) for x in WHY[key]]
    quote(p, EXCH[key])
    quote(p, CAL)
    cq = [quote(p, x) for x in CLOUDQ[key]]
    quote(p, CLIMQ[key])
    if key in STREAMQ:
        quote(p, STREAMQ[key])
    if key in EVQ:
        quote(p, EVQ[key])
    J = joined(p)
    # the words the theme readings rest on (asserted, so a new reading would fail here): no 10-K names e-commerce, electric vehicles,
    # cryptocurrency, blockchain or bitcoin; 'streaming' only in the FY2017 10-K's quoted uses; 'cyclical' only in the quoted sentences
    assert not re.search(r"(?i)e-?commerce|electric vehicle|cryptocurrenc|blockchain|bitcoin|digital currenc", J), key
    assert not re.search(r"(?i)\bstreaming\b", J) or key == "F2017", key
    cyc = re.findall(r"(?i)\bcyclical\b", J)
    if key in CYCQ:
        quote(p, CYCQ[key][0])
        if key == "F2020":     # also the inventory valuation sentence, word for word as in the FY2019 10-K
            quote(p, CYCQ["F2019"][0])
        assert len(cyc) == (2 if key == "F2020" else 1), (key, cyc)
    else:
        assert not cyc, key
    kind = CYCQ.get(key, (None, "DURABLE"))[1]
    rev3, ra = row(p, r"Net revenue", STMT, n=3)
    oi3, rb = row(p, r"Operating income", STMT, n=3)
    pti3, rc = row(p, r"Income before taxes", STMT, n=3)
    tax3, rd_ = row(p, r"Provision for taxes", STMT, n=3)
    gm3, re_ = row(p, r"Gross margin", STMT, n=3)
    ocf, rf = row(p, r"Net cash provided by operating activities", CFS, n=3)
    capex, rg = row(p, r"Additions to property, plant and equipment", CFS, n=3)
    assert rev3[0] == item6[fy]["rev_m"] and oi3[0] == item6[fy]["oi_m"] and gm3[0] == item6[fy]["gm_m"], key
    divq, rate = DIVQ[key]
    if divq:
        quote(p, divq)
    buy = quote(p, BUYQ[key])
    groups = segments(p, rev3)
    srcs = sorted(set(eps_src.values()) | set(rev_src.values()) | set(sh_src.values()) | {sid}, key=lambda s: int(s[2:]))
    title = lambda s: (SOURCES.get(s) or old["sources"][s])["title"]
    if kind == "DURABLE":
        kind_text = (f"DURABLE: no Intel 10-K of FY2006-FY{fy} calls its own business cyclical (the MU rule)" +
                     (f"; the FY{fy} 10-K's one 'cyclical' is the market conditions behind its inventory valuation ('{CYCQ[key][0]}'), "
                      "not its business (the INTC FY2007 Micron reading)" if key in CYCQ else ""))
    else:
        kind_text = (f"CYCLICAL: the FY{fy} 10-K says a business of its own went through a cyclical decline ('{CYCQ[key][0]}'; "
                     "the TMO FY2019 rule, label only)")
    why = (" ".join(f"'{x}'" for x in qs) + f" (FY{fy} 10-K); {kind_text}; no theme in taxonomy_eras.json is live for a microprocessor "
           "maker (OFFSHORE is scoped to IT services), so the watch list is empty and the downturn words stay here (the PEP obesity rule)")
    v = {"published": pubd, "sources": srcs, "fy_label": f"FY{fy % 100:02d}", "kind": kind, "why": why,
         "eps_normalized": eps, "eps_sources": eps_src, "eps_published": eps_pub, "eps_excluded": {},
         "revenue_usd_b": rev, "revenue_sources": rev_src, "diluted_shares_m": sh, "shares_sources": sh_src,
         "shares_published": sh_pub, "eps_rows": eps_rows, "fiscal_year_ends": ends,
         "normalization": ("diluted EPS, each year from the latest filing that reports it: " +
                           ", ".join(f"FY{y % 100:02d} " + ("the Q4 2009 release" if eps_src[str(y)] == "IC33" else
                                     title(eps_src[str(y)]).replace("Intel ", "")) for y in years) +
                           "; GAAP" + (f", except FY08 ${FY08_EX:.2f} and FY09 ${FY09_EX:.2f}, the company's figures excluding only "
                                       "their listed one-offs from the Q4 2009 release (the ACN rule; GAAP $0.92 and $0.77)"
                                       if "2008" in eps or "2009" in eps else "") +
                           f"; {FY17_TEST}; no other year meets the AAPL FY2002 test or its mirror (the restructuring charges are "
                           "each year under half its operating income), and the non-GAAP figures also remove the amortization of "
                           "acquisition-related intangibles, which recurs"),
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
         "dividend_annual": round(rate * 4, 4) if rate else None,
         "dividend_note": f"${rate:g} quarterly ('{divq}', FY{fy} 10-K)" if rate else None,
         "cash_return_text": f"'{buy}' (FY{fy} 10-K)", "business_line": BLINE[key],
         "groups": groups, "groups_basis": f"FY{fy % 100:02d} operating segment net revenue (FY{fy} 10-K)",
         "company": "Intel Corporation", "exchange": "NASDAQ Global Select Market", "pe_window_start": None,
         "rows": [ra, rb, rc, rd_, re_, rf, rg, rr], "cloud_quote": cq[0], "cloud_market": cq[1],
         "theme_words": {"ENERGY_TRANSITION": CLIMQ[key], "STREAMING": STREAMQ.get(key), "EV": EVQ.get(key),
                         "absent": ["e-commerce", "electric vehicles", "cryptocurrency", "blockchain"] +
                                   ([] if key in STREAMQ else ["streaming"])}}
    return v


prev = old["history_vintages"][-1]
for key, fy in (("F2017", 2017), ("F2018", 2018), ("F2019", 2019), ("F2020", 2020)):
    v = vintage(key, fy, prev)
    NV.append(v)
    prev = v
# each Q4 print's year equals the 10-K that follows it (EPS, revenue and shares asserted)
for pr_, v in ((Q417, NV[0]), (Q418, NV[1]), (Q419, NV[2]), (Q420, NV[3])):
    a = pr_["fy_actual"]
    y = str(a["fy"])
    assert round(v["revenue_usd_b"][y], 6) == a["revenue_usd_b"] and v["diluted_shares_m"][y] == a["diluted_shares_m"], y
    assert v["eps_normalized"][y] == a["eps_normalized"], y

# ── guides: the next quarter's revenue (the Business Outlook's GAAP column), a dollar level, read against the year-ago quarter from its
# own release (the NVDA level rule): '+/- $X' a range, 'Approximately' (from the Q3 2018 release) a point; the non-GAAP column display
# only (from Q4 2020 it excludes the NAND business) ─────────────────────────────────────────────────────────────────────────────────
G = []


def guide(key, quarter, fy, qtext, center, pm, prior, prior_label, display=(), doc=None):
    sid, p, acc = DOC[key]
    day, _ = pub(acc)
    qq = quote(p, qtext)
    disp = "; ".join(f"'{quote(p, d)}'" for d in display)
    g = {"fy": fy, "published": day, "source": sid, "doc": doc, "quarter": quarter, "level_stated": True, "level_center_m": center,
         "prior_label": prior_label, "prior_sales_m": prior[0], "prior_source": prior[1], "quote": qq, "display": disp or "none"}
    if pm is None:                      # 'Approximately': a point
        lv = [float(center), float(center)]
        g.update(level_point=True)
    else:
        lv = [round(center - pm, 2), round(center + pm, 2)]
        g.update(level_pm_m=pm)
    g.update(level_m=lv, yoy_pct=[r1((x / prior[0] - 1) * 100) for x in lv])
    G.append(g)
    return g


def words(key, quarter, fy, text, doc):
    sid, p, acc = DOC[key]
    day, _ = pub(acc)
    G.append({"fy": fy, "published": day, "source": sid, "doc": doc, "quarter": quarter, "words": quote(p, text)})


R = lambda pr: (pr["raw"]["sales_m"], pr["source"])
APPROX = "Approximately | Approximately"
NG = "the non-GAAP column excludes the NAND business: '{}'"
guide("Q417", "Q1 2018", 2018, "Revenue | $15.0 billion | $15.0 billion^ | +/- $500 million", 15000, 500, R(OLDP["Q1 2017"]), "Q1 2017",
      doc="Q4 2017 release")
guide("Q118", "Q2 2018", 2018, "Revenue | $16.3 billion | $16.3 billion^ | +/- $500 million", 16300, 500, R(OLDP["Q2 2017"]), "Q2 2017",
      doc="Q1 2018 release")
guide("Q218", "Q3 2018", 2018, "Revenue | $18.1 billion | $18.1 billion^ | +/- $500 million", 18100, 500, R(OLDP["Q3 2017"]), "Q3 2017",
      doc="Q2 2018 release")
guide("Q318", "Q4 2018", 2018, "Revenue | $19.0 billion | $19.0 billion^", 19000, None, R(Q417), "Q4 2017", [APPROX], "Q3 2018 release")
guide("Q418", "Q1 2019", 2019, "Revenue | $16.0 billion | $16.0 billion^", 16000, None, R(Q118), "Q1 2018", [APPROX], "Q4 2018 release")
guide("Q119", "Q2 2019", 2019, "Revenue | $15.6 billion | $15.6 billion^", 15600, None, R(Q218), "Q2 2018", [APPROX], "Q1 2019 release")
guide("Q219", "Q3 2019", 2019, "Revenue | $18.0 billion | $18.0 billion^", 18000, None, R(Q318), "Q3 2018", [APPROX], "Q2 2019 release")
guide("Q319", "Q4 2019", 2019, "Revenue | $19.2 billion | $19.2 billion^", 19200, None, R(Q418), "Q4 2018", [APPROX], "Q3 2019 release")
guide("Q419", "Q1 2020", 2020, "Revenue | $19.0 billion | $19.0 billion^", 19000, None, R(Q119), "Q1 2019", [APPROX], "Q4 2019 release")
guide("Q120", "Q2 2020", 2020, "Revenue | $18.5 billion | $18.5 billion^", 18500, None, R(Q219), "Q2 2019", [APPROX], "Q1 2020 release")
guide("Q220", "Q3 2020", 2020, "Revenue | $18.2 billion | $18.2 billion^", 18200, None, R(Q319), "Q3 2019", [APPROX], "Q2 2020 release")
guide("Q320", "Q4 2020", 2020, "Revenue | $17.4 billion | $17.4 billion^", 17400, None, R(Q419), "Q4 2019", [APPROX], "Q3 2020 release")
words("P0121", "Q4 2020", 2020, "Intel expects its fourth-quarter 2020 revenue and EPS to exceed its prior guidance provided on October 22, "
      "2020.", "8-K of 2021-01-14")
guide("Q420", "Q1 2021", 2021, "Revenue | $18.6 billion | $17.5 billion", 18600, None, R(Q120), "Q1 2020",
      [APPROX, "Our Non-GAAP measures exclude the NAND memory business, which is subject to a previously-announced pending sale."],
      "Q4 2020 release")
words("U0321", "Q1 2021", 2021, "The company expects to exceed its previously communicated first-quarter 2021 non-GAAP revenue and "
      "earnings-per-share (EPS) guidance, driven by continued strong notebook demand.", "8-K of 2021-03-23")
guide("Q121", "Q2 2021", 2021, "Revenue | $18.9 billion | $17.8 billion", 18900, None, R(Q220), "Q2 2020", [APPROX], "Q1 2021 release")
guide("Q221", "Q3 2021", 2021, "Revenue | $19.1 billion | $18.2 billion", 19100, None, R(Q320), "Q3 2020", [APPROX], "Q2 2021 release")
guide("Q321", "Q4 2021", 2021, "Revenue | $19.2 billion | $18.3 billion", 19200, None, R(Q420), "Q4 2020", [APPROX], "Q3 2021 release")
for g in G:
    assert g["quarter"] == f"Q{g['quarter'][1]} {g['fy']}"
    if "words" not in g:
        assert g["prior_label"] == f"Q{g['quarter'][1]} {int(g['quarter'][3:]) - 1}", g["doc"]
G.sort(key=lambda g: g["published"])

# ── fiscal-year guides: the GAAP EPS outlook (a figure +/- 5%, or 'Approximately' a point) and the GAAP operating margin as stated
# (2018-2020: method r2's guided step); the 2021 outlooks give a gross margin instead (display only: no step, the AAPL gross-margin
# rule); a release that gives no full-year guidance for a year it guided voids the earlier guide (the PYPL, UPS, SYK and MMM
# 'withdrawn' encoding); the non-GAAP columns display only ─────────────────────────────────────────────────────────────────────────
FG = []


def fy_guide(key, fy, eps_row, eps_center, eps_pm_pct, rev_row, rev_m, om_row=None, om=None, gm_row=None, pending=None, doc=None):
    sid, p, acc = DOC[key]
    day, _ = pub(acc)
    g = {"fy": fy, "published": day, "source": sid, "doc": doc, "eps_center": eps_center, "eps_pm": None, "eps_pm_pct": eps_pm_pct,
         "eps_row": quote(p, eps_row), "revenue_m": rev_m, "revenue_row": quote(p, rev_row),
         "revenue_basis": "a point" if eps_pm_pct is None else "the range's midpoint"}
    if eps_pm_pct is None:
        g["eps_point"] = True
        g["eps_range"] = [eps_center, eps_center]
    else:
        g["eps_range"] = [round(eps_center * (1 - eps_pm_pct / 100), 4), round(eps_center * (1 + eps_pm_pct / 100), 4)]
    if om_row:
        g.update(op_margin=om, op_margin_row=quote(p, om_row), op_margin_stated=True)
        assert re.search(rf"\| {om:g}(\.0)?% \|", om_row), om_row
    else:
        g.update(op_margin=None, gross_margin_row=quote(p, gm_row))
    if pending:
        g["pending"] = quote(p, pending)
    FG.append(g)
    return g


def fy_withdrawn(key, fy, text, doc):
    sid, p, acc = DOC[key]
    day, _ = pub(acc)
    FG.append({"fy": fy, "published": day, "source": sid, "doc": doc, "withdrawn": quote(p, text)})


fy_guide("Q417", 2018, "Earnings per share | $3.30 | $3.55 | +/- 5%", 3.30, 5.0, "Revenue | $65.0 billion | $65.0 billion^ | +/- $1.0 billion",
         65000, "Operating margin | 28% | 30% | approximately", 28, doc="Q4 2017 release")
fy_guide("Q118", 2018, "Earnings per share | $3.79 | $3.85 | +/- 5%", 3.79, 5.0, "Revenue | $67.5 billion | $67.5 billion^ | +/- $1.0 billion",
         67500, "Operating margin | 29% | 31% | approximately", 29, doc="Q1 2018 release")
fy_guide("Q218", 2018, "Earnings per share | $4.10 | $4.15 | +/- 5%", 4.10, 5.0, "Revenue | $69.5 billion | $69.5 billion^ | +/- $1.0 billion",
         69500, "Operating margin | 30.5% | 32% | approximately", 30.5, doc="Q2 2018 release")
fy_guide("Q318", 2018, "Earnings per share | $4.52 | $4.53", 4.52, None, "Revenue | $71.2 billion | $71.2 billion^", 71200,
         "Operating margin | 33% | 34.5%", 33, doc="Q3 2018 release")
fy_guide("Q418", 2019, "Earnings per share | $4.35 | $4.60", 4.35, None, "Revenue | $71.5 billion | $71.5 billion^", 71500,
         "Operating margin | 32% | 34%", 32, doc="Q4 2018 release")
fy_guide("Q119", 2019, "Earnings per share | $4.14 | $4.35", 4.14, None, "Revenue | $69.0 billion | $69.0 billion^", 69000,
         "Operating margin | 30% | 32%", 30, doc="Q1 2019 release")
fy_guide("Q219", 2019, "Earnings per share | $4.10 | $4.40", 4.10, None, "Revenue | $69.5 billion | $69.5 billion^", 69500,
         "Operating margin | 30% | 32%", 30, doc="Q2 2019 release")
fy_guide("Q319", 2019, "Earnings per share | $4.42 | $4.60", 4.42, None, "Revenue | $71.0 billion | $71.0 billion^", 71000,
         "Operating margin | 30.0% | 32.5%", 30.0,
         pending="except for the planned divestiture of the majority of our smartphone modem business and the pending sale of Intel's "
                 "interest in the IM Flash Technologies, LLC joint venture", doc="Q3 2019 release")
fy_guide("Q419", 2020, "Earnings per share | $4.71 | $5.00", 4.71, None, "Revenue | $73.5 billion | $73.5 billion^", 73500,
         "Operating margin | 31% | 33%", 31, doc="Q4 2019 release")
fy_withdrawn("Q120", 2020, "Given the significant economic uncertainty, Intel is not providing full-year guidance.", "Q1 2020 release")
fy_guide("Q220", 2020, "Earnings per share | $4.53 | $4.85", 4.53, None, "Revenue | $75 billion | $75 billion^", 75000,
         "Operating margin | 30% | 32%", 30, doc="Q2 2020 release")
fy_guide("Q320", 2020, "Earnings per share | $4.55 | $4.90", 4.55, None, "Revenue | $75.3 billion | $75.3 billion^", 75300,
         "Operating margin | 29.5% | 31.5%", 29.5, doc="Q3 2020 release")
fy_guide("U0321", 2021, "Earnings per share | $4.00 | $4.55", 4.00, None, "Revenue | $76.5 billion | $72.0 billion", 76500,
         gm_row="Gross margin | 54.5% | 56.5%", doc="8-K of 2021-03-23")
fy_guide("Q121", 2021, "Earnings per share | $4.00 | $4.60", 4.00, None, "Revenue | $77.0 billion | $72.5 billion", 77000,
         gm_row="Gross Margin | 54.5% | 56.5%", doc="Q1 2021 release")
fy_guide("Q221", 2021, "Earnings per share | $4.09 | $4.80", 4.09, None, "Revenue | $77.6 billion | $73.5 billion", 77600,
         gm_row="Gross Margin | 54.2% | 56.5%", doc="Q2 2021 release")
fy_guide("Q321", 2021, "Earnings per share | $4.50 | $5.28", 4.50, None, "Revenue | $77.7 billion | $73.5 billion", 77700,
         gm_row="Gross Margin | 55% | 57%", doc="Q3 2021 release")
# the Q4 2020 release guides the first quarter only (no full-year 2021 row, asserted), so FY2021 has no guide until 2021-03-24
assert not re.search(r"Full-Year 2021", joined(P("Q420"))) and "for the first quarter includes" in joined(P("Q420"))
# the March 2021 GAAP EPS guide includes a charge for the VLSI verdict, used as published (the guide's own words, quoted)
VLSI = quote(P("U0321"), "For example, Intel’s full-year GAAP earnings per share guidance reflects the impact of a charge related to a "
             "verdict in litigation involving VLSI Technology LLC (VLSI).")
FG[[g["source"] for g in FG].index("IC105")]["one_off_in"] = VLSI

# ── dividends: the quarterly rate the board declared, from the release that first states it ─────────────────────────────────────
DV = []
for key, rate, s in [
        ("Q417", 0.30, "The board also declared a quarterly dividend of $0.30 per-share on the company’s common stock"),
        ("Q418", 0.315, "The board declared a quarterly dividend of $0.315 per-share on the company’s common stock"),
        ("Q419", 0.33, "The board declared a quarterly dividend of $0.33 per share on the company’s common stock"),
        ("Q420", 0.3475, "The board declared a quarterly dividend of $0.3475 per share on the company’s common stock")]:
    sid, p, _ = DOC[key]
    DV.append({"published": SOURCES[sid]["published"], "source": sid, "quarterly": rate,
               "note": f"${rate:g} quarterly ('{quote(p, s)}', {SOURCES[sid]['title'].split(' (')[0]} of {SOURCES[sid]['published']})"})

# ── the sheet: the 2008-2017 facts unchanged, this range's appended ────────────────────────────────────────────────────────────────
f["sources"] = dict(sorted({**old["sources"], **SOURCES}.items(), key=lambda kv: int(kv[0][2:])))
f["history_vintages"] = old["history_vintages"] + NV
f["prints"] = old["prints"] + PR
f["guides"] = old["guides"] + G
f["fy_guides"] = old.get("fy_guides", []) + FG
f["dividends"] = old["dividends"] + DV
f["_doc"] = old["_doc"].replace("gen_intc_1013.py (2010-2013) and gen_intc_1417.py (2014-2017)",
                                "gen_intc_1013.py (2010-2013), gen_intc_1417.py (2014-2017) and gen_intc_1821.py (2018-2021)")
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
ck = A.checklist or os.path.join(SP, "checklist_intc_1821.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({k: v for k, v in CHECK.items() if v}, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(NV)} vintages, +{len(PR)} prints, +{len(G)} guides, +{len(FG)} fiscal-year guides, +{len(DV)} dividends, "
      f"+{len(SOURCES)} sources; {sum(len(v) for v in CHECK.values())} quotes in {ck}")
for p_ in PR:
    print(p_["quarter"], p_["published"], p_["sales_pct"], p_["seq_pct"], p_["gross_margin_bp"], p_["opex_gap_pp"],
          p_["inventory_gap_pp"], p_["op_margin_bp"], p_["eps_q"], p_["eps_q_prior"])
for g in G:
    print(g["quarter"], g["published"], g.get("level_m"), g.get("yoy_pct"), g.get("words", "")[:40])
for g in FG:
    print(g["fy"], g["published"], g.get("eps_center"), g.get("op_margin"), g.get("withdrawn", "")[:30])
for v in NV:
    print(v["published"], v["kind"], v["eps_normalized"], v["prev_fy_op_margin"])
