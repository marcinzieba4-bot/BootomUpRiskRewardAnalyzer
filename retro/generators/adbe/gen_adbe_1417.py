#!/usr/bin/env python3
"""
Extend retro/facts/ADBE.json with 2014-2017 (the facts public from 2014-01-01 to 2017-12-31) from Adobe Systems Incorporated's own
filings (CIK 796343).

The 2008-2013 sheet (gen_adbe.py, then gen_adbe_1013.py) is the base: every earlier source, vintage, print, guide, split, one-off test
and the rule-T block are asserted unchanged, and this script only appends (the fiscal calendar gains the year ends of FY2014-FY2017, the
earlier ends asserted unchanged). As in the earlier generators, every raw figure is read from its labelled row of a named table in its own
filing (the row string is kept in the fact and written to the verbatim checklist), every rate, margin and gap is computed here, never
typed, every identity a statement carries is asserted, and every quoted sentence is asserted word for word in its own filing. Only
filings accepted on or before 2017-12-31 are read (the FY2017 10-K, accepted 2018-01-22, is not). The downloads (keep them outside the
repo, e.g. in the session scratchpad):

    python3 retro/tools/edgar.py index 796343 DIR
    python3 retro/tools/edgar.py fetch 796343 DIR --from 2006-09-01 --to 2018-01-31 --forms 8-K 10-K 10-Q 10-K/A 8-K/A
    python3 retro/tools/edgar.py fetch 796343 DIR --from 1997-01-01 --to 2006-09-01 --forms 10-K 10-K405 10-K/A
    python3 -I retro/generators/adbe/gen_adbe.py DIR                # the 2008-2009 sheet
    python3 -I retro/generators/adbe/gen_adbe_1013.py DIR           # appends 2010-2013
    python3 -I retro/generators/adbe/gen_adbe_1417.py DIR           # appends 2014-2017; DIR/checklist_adbe_1417.json
    python3 -I retro/generators/adbe/gen_adbe_1417.py DIR --check   # compares with the committed sheet instead of writing it
    python3 -I retro/tools/verbatim.py DIR/checklist_adbe_1417.json

Run with python3 -I: the filings are untrusted input and are only read as text. The later ranges (2018-2021 and on) extend this sheet with
their own generator, appending to what this script writes.
"""
import copy
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "retro", "facts", "ADBE.json")
DIR = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST = {}
EDGAR = "https://www.sec.gov/Archives/edgar/data/796343/"
CUT = "2017-12-31"
START = "2014-01-01"

with open(OUT, encoding="utf-8") as fh:
    BASE = json.load(fh)
if CHECK:      # the committed sheet already holds this range: the base is its 2008-2013 part
    BASE = copy.deepcopy(BASE)
    BASE["sources"] = {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= 54}
    for k in ("history_vintages", "prints", "guides"):
        BASE[k] = [x for x in BASE[k] if x["published"] < START]
    for p in BASE["prints"]:
        p.pop("restated", None)
    BASE["fiscal_calendar"]["fy_ends"] = {y: e for y, e in BASE["fiscal_calendar"]["fy_ends"].items() if int(y) <= 2013}
    BASE["fiscal_calendar"]["fy_end_sources"] = {y: e for y, e in BASE["fiscal_calendar"]["fy_end_sources"].items() if int(y) <= 2013}
    BASE["one_off_tests"] = {y: v for y, v in BASE["one_off_tests"].items() if int(y) <= 2013}
    BASE.pop("guidance_policy_2014", None)
    BASE["_doc"] = BASE["_doc"].split(" Extended to 2017")[0]
BASE0 = copy.deepcopy(BASE)


def note(path, s):
    CHECKLIST.setdefault(path, [])
    if s not in CHECKLIST[path]:
        CHECKLIST[path].append(s)
    return s


def doc(acc, kind, pattern):
    hits = glob.glob(os.path.join(DIR, kind, acc, pattern))
    assert len(hits) == 1, (acc, pattern, hits)
    return hits[0]


def lines(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        return [ln.rstrip("\n") for ln in fh]


def text(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        return re.sub(r"\s+", " ", fh.read())


def num(cell):
    c = cell.strip().replace("$", "").replace(",", "").replace("%", "").strip()
    if c in ("—", "-", "--", "---", ""):
        return 0.0
    neg = c.startswith("(")
    c = c.strip("()").strip()
    return -float(c) if neg else float(c)


def row(path, label, n, after=None, nth=1):
    """The nth row whose label cell is `label` (or one of a tuple) with at least n numeric cells, after the first line containing
    `after`. Returns (row string, [n numbers])."""
    ls = lines(path)
    start = 0
    if after:
        start = next(i for i, ln in enumerate(ls) if after in ln)
    k = 0
    for ln in ls[start:]:
        cells = ln.split(" | ")
        if cells[0].rstrip(". ").strip() not in ((label,) if isinstance(label, str) else label):
            continue
        vals = []
        for c in cells[1:]:
            try:
                vals.append(num(c))
            except ValueError:
                pass
        if len(vals) < n:
            continue
        k += 1
        if k == nth:
            note(path, ln)
            return ln, vals[:n]
    raise AssertionError((path, label, after, nth))


def quote(path, s):
    assert re.sub(r"\s+", " ", s) in text(path), (path, s[:80])
    return note(path, s)


def grab(path, pattern):
    """The first sentence matching a regex, word for word (asserted and checked)."""
    m = re.search(pattern, text(path))
    assert m, (path, pattern)
    return quote(path, m.group(0))


r1 = lambda x: round(x + 0.0, 1)
r2 = lambda x: round(x + 0.0, 2)
pct = lambda a, b: (b / a - 1) * 100
MONTH = dict(zip(["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November",
                  "December"], range(1, 13)))


def long_date(iso):
    y, m, d = iso.split("-")
    return f"{[k for k, v in MONTH.items() if v == int(m)][0]} {int(d)}, {y}"


# ── sources ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
TENK = {  # fiscal year: (id, accession, file pattern, published, filed text)
    2013: ("AD55", "0000796343-14-000004", "10-K__adbe10kfy13.rows.txt", "2014-01-22",
           "accepted 2014-01-21 16:15 ET (after the close); public before the open of 2014-01-22"),
    2014: ("AD56", "0000796343-15-000022", "10-K__adbe10kfy14.rows.txt", "2015-01-20", "accepted 2015-01-20 06:42 ET (before the open)"),
    2015: ("AD57", "0000796343-16-000224", "10-K__adbe10kfy15.rows.txt", "2016-01-19", "accepted 2016-01-19 08:05 ET (before the open)"),
    2016: ("AD58", "0000796343-17-000031", "10-K__adbe10kfy16.rows.txt", "2017-01-23",
           "accepted 2017-01-20 16:14 ET (after the close, a Friday); public before the open of 2017-01-23"),
}
REL = {  # quarter: (id, accession, published, release day, acceptance ET)
    "Q1 FY14": ("AD59", "0000796343-14-000018", "2014-03-19", "March 18", "2014-03-18 16:06"),
    "Q2 FY14": ("AD60", "0000796343-14-000038", "2014-06-18", "June 17", "2014-06-17 16:24"),
    "Q3 FY14": ("AD61", "0000796343-14-000082", "2014-09-17", "September 16", "2014-09-16 16:14"),
    "Q4 FY14": ("AD62", "0000796343-14-000112", "2014-12-12", "December 11", "2014-12-11 16:07"),
    "Q1 FY15": ("AD63", "0000796343-15-000077", "2015-03-18", "March 17", "2015-03-17 16:05"),
    "Q2 FY15": ("AD64", "0000796343-15-000142", "2015-06-17", "June 16", "2015-06-16 16:04"),
    "Q3 FY15": ("AD65", "0000796343-15-000186", "2015-09-18", "September 17", "2015-09-17 16:04"),
    "Q4 FY15": ("AD66", "0000796343-15-000215", "2015-12-11", "December 10", "2015-12-10 16:06"),
    "Q1 FY16": ("AD67", "0000796343-16-000276", "2016-03-18", "March 17", "2016-03-17 16:06"),
    "Q2 FY16": ("AD68", "0000796343-16-000346", "2016-06-22", "June 21", "2016-06-21 16:06"),
    "Q3 FY16": ("AD69", "0000796343-16-000391", "2016-09-21", "September 20", "2016-09-20 16:06"),
    "Q4 FY16": ("AD70", "0000796343-16-000409", "2016-12-16", "December 15", "2016-12-15 16:06"),
    "Q1 FY17": ("AD71", "0000796343-17-000075", "2017-03-17", "March 16", "2017-03-16 16:06"),
    "Q2 FY17": ("AD72", "0000796343-17-000123", "2017-06-21", "June 20", "2017-06-20 16:06"),
    "Q3 FY17": ("AD73", "0000796343-17-000151", "2017-09-20", "September 19", "2017-09-19 16:07"),
    "Q4 FY17": ("AD74", "0000796343-17-000188", "2017-12-15", "December 14", "2017-12-14 16:05"),
}
BASE_REL = {"Q1 FY13": ("AD47", "0000796343-13-000030"), "Q2 FY13": ("AD48", "0000796343-13-000040"),
            "Q3 FY13": ("AD49", "0000796343-13-000053"), "Q4 FY13": ("AD50", "0000796343-13-000061")}
OTHER = {  # 8-Ks read that add no number (text only): accession, published, acceptance ET, title, supports
    "AD75": ("0001104659-15-004448", "2015-01-27", "2015-01-26 16:01",
             "Adobe 8-K (Items 1.01, 8.01, 9.01), 2015-01-26: the issuance of $1.0 billion of notes",
             "$1,000,000,000 of senior notes, the net proceeds to include repaying the $600.0 million of 3.250% senior notes due 2015 "
             "(in the balance sheets from Q1 FY15, as published)"),
    "AD76": ("0000796343-15-000171", "2015-07-31", "2015-07-30 16:03",
             "Adobe 8-K (Items 1.01, 2.03, 9.01), 2015-07-30: the amendment of the $1 billion revolving credit agreement",
             "the amendment of July 27, 2015 extending the credit agreement (text only)"),
    "AD77": ("0000796343-17-000026", "2017-01-18", "2017-01-17 16:18",
             "Adobe 8-K (Items 8.01, 9.01), 2017-01-17: the $2.5 billion stock repurchase program",
             "the repurchase authority of up to $2.5 billion through the end of fiscal 2019 (capital return text only)"),
}
SRC = {}
for fy, (sid, acc, pat, pub, filed) in TENK.items():
    SRC[sid] = dict(published=pub, filed=filed, title=f"Adobe Systems 10-K for fiscal {fy}", url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt")
for q, (sid, acc, pub, day, acc_t) in REL.items():
    SRC[sid] = dict(published=pub, filed=f"accepted {acc_t} ET (after the close); public before the open of {pub}",
                    title=(f"Adobe {q} earnings release (8-K exhibit 99.1)" if q != "Q4 FY16"
                           else "Adobe Q4 FY16 earnings release and financial targets (8-K exhibits 99.1 and 99.2)"),
                    url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt")
for sid, (acc, pub, acc_t, title, sup) in OTHER.items():
    SRC[sid] = dict(published=pub, filed=f"accepted {acc_t} ET (after the close); public before the open of {pub}", title=title,
                    url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt", supports=sup)
for s in SRC.values():
    assert START <= s["published"] <= CUT
K = {fy: doc(acc, "tenk", pat) for fy, (sid, acc, pat, pub, filed) in TENK.items()}
R = {q: doc(acc, "eightk", "EX-99.1__*.rows.txt") for q, (sid, acc, pub, day, a) in REL.items()}
R.update({q: doc(acc, "eightk", "EX-99.1__*.rows.txt") for q, (sid, acc) in BASE_REL.items()})
T16 = doc(REL["Q4 FY16"][1], "eightk", "EX-99.2__*.rows.txt")     # the Q4 FY16 release's filed financial targets
for sid, (acc, *_r) in OTHER.items():
    doc(acc, "eightk", "8-K__*.rows.txt")
KID = {fy: TENK[fy][0] for fy in TENK}

# ── the fiscal calendar: each new year's end from the Q4 release that first prints it (its statements' column header) ────────────────
NEW_ENDS = {2014: ("2014-11-28", R["Q4 FY14"], "AD62"), 2015: ("2015-11-27", R["Q4 FY15"], "AD66"),
            2016: ("2016-12-02", R["Q4 FY16"], "AD70"), 2017: ("2017-12-01", R["Q4 FY17"], "AD74")}
FY_ENDS, FY_END_SRC = dict(BASE["fiscal_calendar"]["fy_ends"]), dict(BASE["fiscal_calendar"]["fy_end_sources"])
for fy, (iso, path, sid) in NEW_ENDS.items():
    assert long_date(iso) in text(path), (fy, iso)
    note(path, long_date(iso))
    FY_ENDS[str(fy)], FY_END_SRC[str(fy)] = iso, sid
assert FY_ENDS["2013"] == "2013-11-29"

# ── the 10-Ks: five-year selected data, statements of income, one-off items, segments, cash flow ──────────────────────────────────────
FIVE = {}


def five_year(fy):
    path = K[fy]
    years = list(range(fy, fy - 5, -1))
    rev_s, rev = row(path, "Revenue", 5, after="SELECTED FINANCIAL DATA")
    eps_s, eps = row(path, "Diluted", 5, after="SELECTED FINANCIAL DATA")
    sh_s, sh = row(path, "Shares used to compute diluted net income per share", 5, after="SELECTED FINANCIAL DATA")
    FIVE[fy] = {y: dict(eps=eps[i], revenue_k=rev[i], shares_k=sh[i], rows=[rev_s, eps_s, sh_s]) for i, y in enumerate(years)}
    return FIVE[fy]


for fy in TENK:
    five_year(fy)
# the five-year data agree across filings (no restatement in the range: the FY2014 10-K's revision of the Q4 FY14 release is of the
# release, not of an earlier 10-K) and with the base sheet's years
for a, b in ((2013, 2014), (2014, 2015), (2015, 2016)):
    for y in set(FIVE[a]) & set(FIVE[b]):
        assert (FIVE[a][y]["eps"], FIVE[a][y]["revenue_k"], FIVE[a][y]["shares_k"]) == \
               (FIVE[b][y]["eps"], FIVE[b][y]["revenue_k"], FIVE[b][y]["shares_k"]), (a, b, y)
V12 = BASE["history_vintages"][-1]
assert V12["fy_label"] == "FY12"
for y in range(2009, 2013):
    assert FIVE[2013][y]["eps"] == V12["eps_normalized"][str(y)], (y, "the FY2013 10-K's EPS differs from the FY2012 vintage")
    assert round(FIVE[2013][y]["revenue_k"] / 1e6, 6) == V12["revenue_usd_b"][str(y)], y
    assert round(FIVE[2013][y]["shares_k"] / 1000, 3) == V12["diluted_shares_m"][str(y)], y
IS = {}


def cells(ln, n):
    out = []
    for c in ln.split(" | ")[1:]:
        try:
            out.append(num(c))
        except ValueError:
            return None
    return out if len(out) == n else None


def income_statement(fy):
    """The statement of income (three years): the last 'Gross profit' row with three figures followed within 15 rows by an
    'Operating income' row with three figures."""
    path = K[fy]
    ls = lines(path)
    hits = [i for i, ln in enumerate(ls) if ln.split(" | ")[0].rstrip(". ") == "Gross profit" and cells(ln, 3)
            and any(x.split(" | ")[0].rstrip(". ") == "Operating income" and cells(x, 3) for x in ls[i:i + 15])]
    blk = ls[hits[-1] - 14:hits[-1] + 30]

    def g(labs, required=True):
        for ln in blk:
            if ln.split(" | ")[0].rstrip(". ") in labs and cells(ln, 3):
                note(path, ln)
                return ln, cells(ln, 3)
        assert not required, (fy, labs)
        return None, [0.0, 0.0, 0.0]
    get = {"rev": g(("Total revenue",)), "cost": g(("Total cost of revenue",)), "gp": g(("Gross profit",)),
           "rd": g(("Research and development",)), "ms": g(("Sales and marketing",)), "ga": g(("General and administrative",)),
           "rs": g(("Restructuring and other charges", "Restructuring and other related charges (credits)")),
           "oi": g(("Operating income",)), "inv": g(("Investment gains (losses), net",)),
           "pre": g(("Income before income taxes",)), "tax": g(("Provision for income taxes",)), "ni": g(("Net income",)),
           "sh": g(("Shares used to compute diluted net income per share",))}
    out = {}
    for i, y in enumerate((fy, fy - 1, fy - 2)):
        assert abs(get["rev"][1][i] - get["cost"][1][i] - get["gp"][1][i]) < 1.5, (fy, y, "gross profit")
        assert get["rev"][1][i] == FIVE[fy][y]["revenue_k"], (fy, y, "statement revenue against the five-year data")
        assert get["sh"][1][i] == FIVE[fy][y]["shares_k"], (fy, y, "statement shares against the five-year data")
        out[y] = {k: get[k][1][i] for k in get}
    out["rows"] = [get[k][0] for k in ("rev", "gp", "rd", "ms", "ga", "oi", "pre", "tax", "sh")]
    IS[fy] = out
    return out


for fy in TENK:
    income_statement(fy)
for a, b in ((2013, 2014), (2014, 2015), (2015, 2016)):     # each year two statements print is the same in both
    for y in set(k for k in IS[a] if k != "rows") & set(k for k in IS[b] if k != "rows"):
        assert IS[a][y] == IS[b][y], (a, b, y)


def rec_row(q, label, n=5):
    return row(R[q], label, n, after="Net income:")


# ── one-off tests (the AAPL FY2002 test and its mirror) on the items each year's statement lists (restructuring and other charges,
# investment gains and losses) with the further items its Q4 release's reconciliation lists (the loss contingency of FY2014 and its
# reversal in FY2015, the gain on sale of property assets of FY2015), against the year's pre-tax income without them; FY2014-FY2016 from
# the FY2016 10-K's statements (the latest filing that reports them), FY2017 from its Q4 release (the 10-K is after the range) ─────────
ONE_OFF = {}
REL_ITEMS = {2014: [("Q4 FY15", "Loss contingency (reversal)", 4)],
             2015: [("Q4 FY16", "Gain on sale of property assets", 4), ("Q4 FY16", "Loss contingency reversal", 4)],
             2016: []}
for y in (2016, 2015, 2014):
    fy_k = 2016
    st = IS[fy_k][y]
    extra, extra_rows = 0.0, []
    for q, lab, col in REL_ITEMS[y]:
        s, v = rec_row(q, lab)
        extra += v[col]            # a charge adds back (+), a gain or reversal (−)
        extra_rows.append(s)
    net = st["rs"] - st["inv"] + extra
    without = st["pre"] + net
    ONE_OFF[y] = dict(charges_k=max(st["rs"], 0) + max(-st["inv"], 0) + sum(max(rec_row(q, lab)[1][col], 0) for q, lab, col in REL_ITEMS[y]),
                      gains_k=max(-st["rs"], 0) + max(st["inv"], 0) + sum(max(-rec_row(q, lab)[1][col], 0) for q, lab, col in REL_ITEMS[y]),
                      pretax_k=st["pre"], net_income_k=st["ni"], source=KID[fy_k],
                      share_of_pretax_without_pct=r1(net / without * 100),
                      note=("restructuring and other charges and investment gains (losses), net, from the FY2016 10-K's statement of income"
                            + (f"; the Q4 releases' reconciliation lines {extra_rows}" if extra_rows else "")))
    assert abs(net) < 0.5 * without, (y, "a year near the one-off tests: decide it before building")
_, rs17 = rec_row("Q4 FY17", "Restructuring and other charges")
_, iv17 = rec_row("Q4 FY17", "Investment (gains) losses, net")
_, ni17 = rec_row("Q4 FY17", ("GAAP net income*",))
ONE_OFF[2017] = dict(charges_k=max(rs17[3], 0) + max(iv17[3], 0), gains_k=max(-rs17[3], 0) + max(-iv17[3], 0), net_income_k=ni17[3],
                     source="AD74", share_of_net_income_pct=r1((rs17[3] + iv17[3]) / ni17[3] * 100),
                     note="the Q4 FY17 release's reconciliation: restructuring and other charges and investment (gains) losses, net, against "
                          "GAAP net income (the 10-K is after the range)")
assert abs(rs17[3] + iv17[3]) < 0.5 * ni17[3]

SEG_HDR = "Digital Media | Digital Marketing | Print and Publishing | Total"


def segments(fy):
    path = K[fy]
    ls = lines(path)
    i0 = next(i for i, ln in enumerate(ls) if ln == SEG_HDR)
    note(path, SEG_HDR)
    names = SEG_HDR.split(" | ")[:-1]
    i1 = next(i for i in range(i0, len(ls)) if ls[i] == f"Fiscal {fy}")
    i2 = next(i for i in range(i0, len(ls)) if ls[i] == f"Fiscal {fy - 1}")
    cur, prv = ls[i1 + 1], ls[i2 + 1]
    assert cur.startswith("Revenue | ") and prv.startswith("Revenue | ")
    note(path, cur), note(path, prv)
    cv = [num(c) for c in cur.split(" | ")[1:]]
    pv = [num(c) for c in prv.split(" | ")[1:]]
    assert len(cv) == len(names) + 1 and abs(sum(cv[:-1]) - cv[-1]) < 2 and abs(sum(pv[:-1]) - pv[-1]) < 2
    assert cv[-1] == FIVE[fy][fy]["revenue_k"]
    groups = [[n, round(cv[i] / 1e6, 4), (r1(pct(pv[i], cv[i])) if pv[i] else None)] for i, n in enumerate(names)]
    return sorted(groups, key=lambda g: -g[1]), [cur, prv]


def cash_flow(fy):
    path = K[fy]
    cfo_s, cfo = row(path, "Net cash provided by operating activities", 3, after="CONSOLIDATED STATEMENTS OF CASH FLOWS")
    cap_s, cap = row(path, "Purchases of property and equipment", 3, after="CONSOLIDATED STATEMENTS OF CASH FLOWS")
    hits = [ln for ln in lines(path) if ln.startswith("Purchase of treasury stock | ")]
    assert len(hits) >= 3, (fy, len(hits))     # the statement of stockholders' equity: three years, the latest last
    note(path, hits[2])
    tre_s, tre = row(path, "Purchases of treasury stock", 3, after="CONSOLIDATED STATEMENTS OF CASH FLOWS")
    return cfo_s, cfo[0], cap_s, cap[0], (hits[2], [num(hits[2].split(" | ")[-1])], tre_s, tre[0])


# ── the 10-Ks' own words (the "why", the listing, the dividend, the cloud and the live themes) ─────────────────────────────────────────
WHY_OPEN = {fy: quote(K[fy], "Founded in 1982, Adobe Systems Incorporated is one of the largest and most diversified software companies in "
                             "the world.") for fy in TENK}
COMP = {fy: grab(K[fy], r"The markets for our products and services are characterized by intense competition[^.]*\.") for fy in TENK}
RIVALS = {fy: grab(K[fy], r"Our competitors include offerings from companies such as Apple[^.]*\.") for fy in TENK}
LISTING = {fy: quote(K[fy], "Our common stock is traded on the NASDAQ Global Select Market under the symbol “ADBE.”") for fy in TENK}
DIV = {fy: quote(K[fy], f"We did not declare or pay any cash dividends on our common stock during fiscal {fy} or fiscal {fy - 1}.")
       for fy in TENK}
for fy in TENK:     # no 10-K of the range calls the business cyclical
    assert "cyclical" not in text(K[fy]).lower(), fy
CLOUD_Q = {fy: grab(K[fy], r"We offer (some|many) of our products via a Software-as-a-Service \(“SaaS”\) model[^.]*\.") for fy in TENK}
CLOUD_TREND = {fy: grab(K[fy], r"For example, with our (on-demand or )?cloud-based services and subscription-based licensing models[^.]*\.")
               for fy in (2013, 2014, 2015)}
CLOUD_TREND[2016] = grab(K[2016], r"focusing future innovation by our engineering teams on delivering cloud-based functionality[^.]*\.")
# the live themes of the range other than OFFSHORE and CLOUD (ECOMMERCE from 2015-01-01, STREAMING from 2015-08-04, ENERGY_TRANSITION
# from 2015-12-12), each read on the vintage's own words: a quotation where the 10-K has the theme's words, else the words it lacks
low = {fy: text(K[fy]).lower() for fy in TENK}
THEME_WORDS = {}
for fy in TENK:
    tw = {}
    if "enabling online commerce" in low[fy]:
        tw["ECOMMERCE"] = grab(K[fy], r"Dreamweaver provides a broad range of capabilities for web publishing, enabling online commerce[^.]*\.")
    elif "e-commerce" in low[fy]:
        tw["ECOMMERCE"] = grab(K[fy], r"Combine data across the Adobe Marketing Cloud solutions and third-party data sources[^;]*;")
    else:
        assert "e-commerce" not in low[fy] and "ecommerce" not in low[fy], fy
        tw["ECOMMERCE"] = None
    tw["STREAMING"] = grab(K[fy], r"Adobe Primetime is a modular platform for video publishing, advertising, and analytics[^.]*\.")
    tw["STREAMING_PAYTV"] = quote(K[fy], "Primetime consists of the following components: PayTV Pass, a universal system for validating "
                                         "access to pay TV content;") if "paytv pass" in low[fy] else None
    for w in ("streaming", "cord-cutting", "cord cutting"):
        assert w not in low[fy], (fy, w)
    if "climate change" in low[fy]:
        tw["ENERGY_TRANSITION"] = quote(K[fy], "Climate change may have a long-term impact on our business.")
        tw["ENERGY_TRANSITION_2"] = quote(K[fy], "Our major sites in California and India are vulnerable to prolonged droughts due to climate change.")
    else:
        tw["ENERGY_TRANSITION"] = None
    for w in ("greenhouse", " oil ", "natural gas", "fossil"):
        assert w not in low[fy], (fy, w)
    THEME_WORDS[fy] = tw
assert THEME_WORDS[2013]["ECOMMERCE"] and THEME_WORDS[2014]["ECOMMERCE"] and THEME_WORDS[2016]["ECOMMERCE"]
assert THEME_WORDS[2014]["ENERGY_TRANSITION"] is None and THEME_WORDS[2015]["ENERGY_TRANSITION"]
BUSINESS = {2013: "Digital Media (Creative Cloud, Creative Suite, Acrobat), Digital Marketing (Adobe Marketing Cloud) and Print and Publishing software and services",
            2014: "Digital Media (Creative Cloud, Acrobat), Digital Marketing (Adobe Marketing Cloud) and Print and Publishing software and services",
            2015: "Digital Media (Creative Cloud, Document Cloud), Digital Marketing (Adobe Marketing Cloud) and Print and Publishing software and services",
            2016: "Digital Media (Creative Cloud, Document Cloud), Digital Marketing (Adobe Marketing Cloud) and Print and Publishing software and services"}
for fy, b in BUSINESS.items():
    for nm in re.findall(r"\(([^)]*)\)", b):
        for w in nm.split(", "):
            assert w in text(K[fy]), (fy, w)


def vintage(fy, prev):
    """The ten fiscal years to fy: the five-year data of the fy 10-K (EPS, revenue and diluted shares), the years before carried from
    the previous vintage (the latest filing that reports them)."""
    sid, pub = KID[fy], TENK[fy][3]
    years = list(range(fy - 9, fy + 1))
    five_years = set(range(fy - 4, fy + 1))
    eps, eps_src, eps_pub, rev, rev_src, sh, sh_src = {}, {}, {}, {}, {}, {}, {}
    for y in years:
        k = str(y)
        if y in five_years:
            eps[k], eps_src[k], eps_pub[k] = FIVE[fy][y]["eps"], sid, pub
            rev[k], rev_src[k] = round(FIVE[fy][y]["revenue_k"] / 1e6, 6), sid
            sh[k], sh_src[k] = round(FIVE[fy][y]["shares_k"] / 1000, 3), sid
            if k in prev["diluted_shares_m"] and prev["shares_sources"][k] != sid:
                assert sh[k] == prev["diluted_shares_m"][k], (fy, y, "diluted shares differ from the earlier filing")
        else:
            eps[k], eps_src[k], eps_pub[k] = prev["eps_normalized"][k], prev["eps_sources"][k], prev["eps_published"][k]
            rev[k], rev_src[k] = prev["revenue_usd_b"][k], prev["revenue_sources"][k]
            sh[k], sh_src[k] = prev["diluted_shares_m"][k], prev["shares_sources"][k]
    st = IS[fy][fy]
    om = st["oi"] / st["rev"] * 100
    groups, seg_rows = segments(fy)
    cfo_s, cfo, cap_s, cap, tre = cash_flow(fy)
    assert abs(tre[1][0] - tre[3]) <= 1, (fy, "treasury purchases: the equity statement against the cash flows")
    prv = IS[fy][fy - 1]
    srcs = sorted({sid, *eps_src.values(), *rev_src.values(), *sh_src.values()} - {sid}, key=lambda s: int(s[2:]))
    v = dict(published=pub, sources=[sid] + srcs, fy_label=f"FY{fy % 100:02d}", company="Adobe Systems Incorporated", exchange="Nasdaq",
             fiscal_year="ends on the Friday closest to November 30", kind="DURABLE",
             why=(f"'{WHY_OPEN[fy]}' '{COMP[fy]}' '{RIVALS[fy]}' (FY{fy} 10-K); DURABLE: the 10-K does not call the business cyclical "
                  "(the word does not appear in it)"),
             business_line=BUSINESS[fy],
             eps_normalized=eps, eps_sources=eps_src, eps_published=eps_pub, revenue_usd_b=rev, revenue_sources=rev_src,
             diluted_shares_m=sh, shares_sources=sh_src, pe_window_start=None,
             normalization=(f"GAAP diluted EPS, each year from the latest filing that reports it (the five-year selected data of the FY{fy} "
                            f"10-K for {fy - 4}-{fy}, earlier years from the 10-K filings before it), on the AS_OF share basis; no year is near "
                            "the AAPL FY2002 test or its mirror on the items the statements list (restructuring and other charges, acquired "
                            "in-process research and development, investment gains and losses: at most 25.6% of a year's pre-tax income "
                            "without them, 2001), and the company's non-GAAP figures also exclude stock-based compensation and the "
                            "amortization of purchased intangibles, which recur, so GAAP stands (the CRM, AVGO and PFE rule)"),
             margin_signal_name="Operating margin change",
             prev_fy_op_margin=r2(om), prev_fy_op_margin_note=f"FY{fy % 100:02d} operating income ${st['oi'] / 1000:,.1f}M / revenue ${st['rev'] / 1000:,.1f}M (FY{fy} 10-K)",
             prev_fy_gross_margin=r2(st["gp"] / st["rev"] * 100), prev_fy_sales_growth=r1(pct(prv["rev"], st["rev"])),
             fcf_b=round((cfo + cap) / 1e6, 3), fcf_label=f"FY{fy % 100:02d}",
             fcf_note=f"net cash provided by operating activities ${cfo / 1000:,.1f}M less purchases of property and equipment ${-cap / 1000:,.1f}M",
             dividend_annual=0.0, dividend_note=f"none: '{DIV[fy]}' (FY{fy} 10-K)",
             groups=groups, groups_basis=f"FY{fy % 100:02d} segment revenue (FY{fy} 10-K)",
             cash_return_text=f"repurchases ${-tre[3] / 1e6:.2f}B in FY{fy % 100:02d} (purchases of treasury stock); no dividend",
             rows=dict(segments=seg_rows, cfo=cfo_s, capex=cap_s, treasury=tre[0], statement=IS[fy]["rows"],
                       five_year=sorted({r for y in five_years for r in FIVE[fy][y]["rows"]})),
             listing_quote=LISTING[fy],
             prev_fy_pretax_margin=r2(st["pre"] / st["rev"] * 100),
             prev_fy_pretax_margin_note=f"FY{fy % 100:02d} income before income taxes ${st['pre'] / 1000:,.1f}M / revenue ${st['rev'] / 1000:,.1f}M (FY{fy} 10-K)",
             tax_rate=round(st["tax"] / st["pre"], 3),
             tax_note=f"FY{fy % 100:02d} provision for income taxes ${st['tax'] / 1000:,.1f}M / pre-tax ${st['pre'] / 1000:,.1f}M (FY{fy} 10-K)",
             published_note=f"FY{fy} 10-K",
             cloud_quote=CLOUD_Q[fy], cloud_trend_quote=CLOUD_TREND[fy], theme_words=THEME_WORDS[fy])
    return v


V = []
prev = V12
for fy in TENK:
    v = vintage(fy, prev)
    V.append(v)
    prev = v

# ── prints: each earnings release's statement of income, balance sheet and the year-ago columns ──────────────────────────────────────
QUARTERS = list(BASE_REL) + list(REL)
REL_ID = {**{q: s for q, (s, a) in BASE_REL.items()}, **{q: REL[q][0] for q in REL}}
REL_DATA = {}
SHARES_L = ("Shares used to compute diluted net income per share",)
EPS_L = ("Diluted net income per share",)
DEBT_L = ("Debt", "Debt and capital lease obligations")


def release(q):
    path = R[q]
    g = lambda lab, n=2: row(path, lab, n, after="Statements of Income")
    d = {k: g(lab) for k, lab in (("sales", "Total revenue"), ("gp", "Gross profit"), ("rd", "Research and development"),
                                  ("ms", "Sales and marketing"), ("ga", "General and administrative"), ("op", "Operating income"),
                                  ("pre", "Income before income taxes"), ("tax", "Provision for income taxes"), ("eps", EPS_L),
                                  ("shares", SHARES_L))}
    d["def1"] = row(path, "Deferred revenue", 2, after="Balance Sheets")
    d["def2"] = row(path, "Deferred revenue", 2, after="Balance Sheets", nth=2)
    d["cash"] = row(path, "Cash and cash equivalents", 2, after="Balance Sheets")
    d["sti"] = row(path, "Short-term investments", 2, after="Balance Sheets")
    d["debt"] = row(path, DEBT_L, 2, after="Total current liabilities")     # the long-term line (a current portion precedes it in FY14)
    ls = lines(path)
    i = next(i for i, ln in enumerate(ls) if "Statements of Income" in ln)
    hdr = next(ln for ln in ls[i:i + 6] if re.match(r"^[A-Z][a-z]+ \d{1,2}, \d{4}( \(\*\)|\*)? \| ", ln))
    note(path, hdr)
    m, dd, y = re.match(r"^([A-Z][a-z]+) (\d{1,2}), (\d{4})", hdr).groups()
    d["period_end"] = f"{y}-{MONTH[m]:02d}-{int(dd):02d}"
    REL_DATA[q] = d
    return d


for q in QUARTERS:
    release(q)
for q, (sid, acc) in BASE_REL.items():     # the base sheet's FY13 prints agree with these readings
    p = next(p for p in BASE["prints"] if p["quarter"] == q)
    assert p["raw"]["sales_k"] == REL_DATA[q]["sales"][1][0] and p["period_end"] == REL_DATA[q]["period_end"], q
    assert p["eps_q"] == REL_DATA[q]["eps"][1][0], q
NEXT_MONTH = {1: "June", 2: "September", 3: "December", 4: "March"}
# the Q4 FY14 release's quarter as the FY2014 10-K revises it (below): the year-ago columns of the FY15 releases follow the 10-K
REVISED_Q = {"Q4 FY14"}
PRINTS = []
for q in REL:
    i = QUARTERS.index(q)
    d, prv, ya = REL_DATA[q], REL_DATA[QUARTERS[i - 1]], REL_DATA[QUARTERS[i - 4]]
    qn, fy = int(q[1]), 2000 + int(q[-2:])
    sid, acc, pub, day, acc_t = REL[q]
    deferred = d["def1"][1][0] + d["def2"][1][0]
    if qn == 4:     # the Q4 release's balance sheet prints the year-ago quarter end (the prior fiscal year end) beside it
        deferred_prior = d["def1"][1][1] + d["def2"][1][1]
        dp_src, dp_rows = sid, [d["def1"][0], d["def2"][0]]
        assert deferred_prior == ya["def1"][1][0] + ya["def2"][1][0], (q, "year-ago deferred revenue")
    else:           # the year-ago quarter end from the year-ago release's own balance sheet
        deferred_prior = ya["def1"][1][0] + ya["def2"][1][0]
        dp_src, dp_rows = REL_ID[QUARTERS[i - 4]], [ya["def1"][0], ya["def2"][0]]
    raw = dict(sales_k=d["sales"][1][0], sales_prior_k=d["sales"][1][1], gross_profit_k=d["gp"][1][0], gross_profit_prior_k=d["gp"][1][1],
               rd_k=d["rd"][1][0], rd_prior_k=d["rd"][1][1], ms_k=d["ms"][1][0], ms_prior_k=d["ms"][1][1], ga_k=d["ga"][1][0],
               ga_prior_k=d["ga"][1][1], op_income_k=d["op"][1][0], op_income_prior_k=d["op"][1][1], deferred_k=deferred,
               deferred_prior_k=deferred_prior, sales_prev_q_k=prv["sales"][1][0])
    assert raw["sales_prior_k"] == ya["sales"][1][0], (q, "the year-ago revenue column equals the year-ago release's")
    assert raw["gross_profit_prior_k"] == ya["gp"][1][0], (q, "the year-ago gross profit column equals the year-ago release's")
    if QUARTERS[i - 4] not in REVISED_Q:
        assert d["eps"][1][1] == ya["eps"][1][0], (q, "the year-ago EPS column equals the year-ago release's")
        assert raw["op_income_prior_k"] == ya["op"][1][0], (q, "the year-ago operating income equals the year-ago release's")
    gm, gm0 = raw["gross_profit_k"] / raw["sales_k"] * 100, raw["gross_profit_prior_k"] / raw["sales_prior_k"] * 100
    om, om0 = raw["op_income_k"] / raw["sales_k"] * 100, raw["op_income_prior_k"] / raw["sales_prior_k"] * 100
    ox, ox0 = raw["rd_k"] + raw["ms_k"] + raw["ga_k"], raw["rd_prior_k"] + raw["ms_prior_k"] + raw["ga_prior_k"]
    cash = d["cash"][1][0] + d["sti"][1][0]
    debt = d["debt"][1][0]
    nq = qn % 4 + 1
    p = dict(quarter=q, fy=fy, q=qn, published=pub, source=sid, release=day,
             release_time=f"after the close on {day}: 8-K accepted {acc_t} ET; public before the open of the next trading day {pub}",
             period_end=d["period_end"], raw=raw,
             rows=dict(sales=d["sales"][0], gp=d["gp"][0], rd=d["rd"][0], ms=d["ms"][0], ga=d["ga"][0], op=d["op"][0], eps=d["eps"][0],
                       shares=d["shares"][0], deferred=[d["def1"][0], d["def2"][0]], cash=[d["cash"][0], d["sti"][0]], debt=d["debt"][0]),
             deferred_prior_row={"source": dp_src, "rows": dp_rows},
             sales_prev_q_row={"source": REL_ID[QUARTERS[i - 1]], "row": prv["sales"][0]},
             extra_sources=sorted({REL_ID[QUARTERS[i - 1]], dp_src} - {sid}, key=lambda s: int(s[2:])),
             sales_b=round(raw["sales_k"] / 1e6, 4), sales_pct=r1(pct(raw["sales_prior_k"], raw["sales_k"])),
             seq_pct=r1(pct(raw["sales_prev_q_k"], raw["sales_k"])),
             deferred_b=round(deferred / 1e6, 4), deferred_pct=r1(pct(deferred_prior, deferred)),
             gross_margin=r2(gm), gross_margin_bp=r1((gm - gm0) * 100), op_margin=r2(om), op_margin_bp=r1((om - om0) * 100),
             opex_pct=r1(pct(ox0, ox)), opex_gap_pp=r1(pct(ox0, ox) - pct(raw["sales_prior_k"], raw["sales_k"])),
             eps_q=d["eps"][1][0], eps_q_prior=d["eps"][1][1], diluted_shares_m=round(d["shares"][1][0] / 1000, 3),
             cash_b=round(cash / 1e6, 4),
             sales_note=(f"revenue ${raw['sales_k'] / 1000:,.1f}M vs ${raw['sales_prior_k'] / 1000:,.1f}M a year earlier, "
                         f"${raw['sales_prev_q_k'] / 1000:,.1f}M the quarter before"),
             deferred_note=(f"deferred revenue ${deferred / 1000:,.1f}M ({d['period_end']}) vs ${deferred_prior / 1000:,.1f}M a year earlier, "
                            "current and long-term (the balance sheets)"),
             eps_note=f"GAAP diluted EPS {'$(%.2f)' % -d['eps'][1][0] if d['eps'][1][0] < 0 else '$%.2f' % d['eps'][1][0]} vs "
                      f"{'$(%.2f)' % -d['eps'][1][1] if d['eps'][1][1] < 0 else '$%.2f' % d['eps'][1][1]}",
             shares_note=f"diluted shares {d['shares'][1][0] / 1000:,.1f}M",
             next_print=f"Q{nq} FY{(fy + (1 if qn == 4 else 0)) % 100:02d} print ({NEXT_MONTH[qn]})",
             debt_note=f"debt ${debt / 1000:,.1f}M (the balance sheet's long-term '{d['debt'][0].split(' | ')[0]}' line)")
    PRINTS.append(p)
assert REL_DATA["Q1 FY16"]["period_end"] == "2016-03-04"   # fiscal 2016 was a 53-week year: its first quarter had 14 weeks

# the Q4 prints' full years (each extends the history from its release until the 10-K)
for q, fy in (("Q4 FY14", 2014), ("Q4 FY15", 2015), ("Q4 FY16", 2016), ("Q4 FY17", 2017)):
    path = R[q]
    g = lambda lab: row(path, lab, 4, after="Statements of Income")
    d = {k: g(lab) for k, lab in (("sales", "Total revenue"), ("gp", "Gross profit"), ("op", "Operating income"),
                                  ("pre", "Income before income taxes"), ("tax", "Provision for income taxes"), ("eps", EPS_L),
                                  ("sh", SHARES_L))}
    s, s0 = d["sales"][1][2], d["sales"][1][3]
    p = next(x for x in PRINTS if x["quarter"] == q)
    eps = d["eps"][1][2]
    p["fy_actual"] = dict(fy=fy, fy_label=f"FY{fy % 100:02d}", eps_normalized=eps, revenue_usd_b=round(s / 1e6, 6),
                          diluted_shares_m=round(d["sh"][1][2] / 1000, 3),
                          normalization_note=f"FY{fy % 100:02d} GAAP diluted EPS ${eps:.2f} from the {q} release (the statement of income's year column: '{d['eps'][0]}')",
                          op_margin=r2(d["op"][1][2] / s * 100), op_margin_note=f"FY{fy % 100:02d} operating income ${d['op'][1][2] / 1000:,.1f}M / revenue ${s / 1000:,.1f}M ({q} release)",
                          pretax_margin=r2(d["pre"][1][2] / s * 100),
                          pretax_margin_note=f"FY{fy % 100:02d} income before income taxes ${d['pre'][1][2] / 1000:,.1f}M / revenue ${s / 1000:,.1f}M ({q} release)",
                          gross_margin=r2(d["gp"][1][2] / s * 100), sales_growth=r1(pct(s0, s)),
                          tax_rate=round(d["tax"][1][2] / d["pre"][1][2], 3),
                          tax_note=f"FY{fy % 100:02d} provision for income taxes ${d['tax'][1][2] / 1000:,.1f}M / pre-tax ${d['pre'][1][2] / 1000:,.1f}M",
                          rows=[d[k][0] for k in ("sales", "gp", "op", "pre", "tax", "eps", "sh")])
    if fy in IS and fy != 2014:     # each Q4 release's year equals the 10-K that follows (FY2014: the 10-K's revision below)
        assert IS[fy][fy]["rev"] == s and FIVE[fy][fy]["eps"] == eps and IS[fy][fy]["sh"] == d["sh"][1][2], (fy, "the Q4 release's year differs")
        assert IS[fy][fy]["oi"] == d["op"][1][2] and IS[fy][fy]["pre"] == d["pre"][1][2] and IS[fy][fy]["tax"] == d["tax"][1][2], fy
    if fy == 2014:     # the revenue, gross profit and shares agree; the 10-K's operating income is $19.5 million higher
        assert IS[2014][2014]["rev"] == s and IS[2014][2014]["gp"] == d["gp"][1][2] and IS[2014][2014]["sh"] == d["sh"][1][2]
        assert IS[2014][2014]["oi"] - d["op"][1][2] == 19500 and FIVE[2014][2014]["eps"] == 0.53 and eps == 0.50
    if fy == 2017:   # the year's prior column equals the FY2016 10-K
        assert d["sales"][1][3] == IS[2016][2016]["rev"] and d["eps"][1][3] == FIVE[2016][2016]["eps"]

# ── the FY2014 10-K revises the Q4 FY14 release: "Sales and marketing expenses for fiscal 2014 are lower than what was reported in our
# December 11, 2014 earnings press release by $19.5 million reflecting an update to our sales commission expense based on information
# received following the date of our press release." The quarter takes the 10-K's year less the release's nine months (sales and
# marketing, operating income) and Note 19's quarterly EPS, from the 10-K's date (the JPM, SCHW, NFLX and INTC 'restated' encoding) ──
REV_Q = quote(K[2014], "Sales and marketing expenses for fiscal 2014 are lower than what was reported in our December 11, 2014 earnings "
                       "press release by $19.5 million reflecting an update to our sales commission expense based on information received "
                       "following the date of our press release.")
q14 = REL_DATA["Q4 FY14"]
y14 = {k: row(R["Q4 FY14"], lab, 4, after="Statements of Income")[1] for k, lab in (("ms", "Sales and marketing"), ("op", "Operating income"))}
nine_ms, nine_op = y14["ms"][2] - y14["ms"][0], y14["op"][2] - y14["op"][0]
ms_q, op_q = IS[2014][2014]["ms"] - nine_ms, IS[2014][2014]["oi"] - nine_op
qd_s, qd = row(K[2014], "Diluted net income per share", 4, after="SELECTED QUARTERLY FINANCIAL DATA")
qg_s, qg = row(K[2014], "Gross profit", 4, after="SELECTED QUARTERLY FINANCIAL DATA")
qr_s, qr = row(K[2014], "Revenue", 4, after="SELECTED QUARTERLY FINANCIAL DATA")
assert qr[3] == q14["sales"][1][0] and qg[3] == q14["gp"][1][0], "the 10-K's Q4 FY14 revenue and gross profit equal the release's"
assert (ms_q, op_q, qd[3]) == (408862.0, 124505.0, 0.17), (ms_q, op_q, qd)
# the FY15 releases' year-ago columns agree with the revised quarter (a consistency check only: those releases are later)
assert REL_DATA["Q4 FY15"]["ms"][1][1] == ms_q and REL_DATA["Q4 FY15"]["op"][1][1] == op_q and REL_DATA["Q4 FY15"]["eps"][1][1] == qd[3]
p14 = next(x for x in PRINTS if x["quarter"] == "Q4 FY14")
rr = dict(p14["raw"], ms_k=ms_q, op_income_k=op_q)
om, om0 = rr["op_income_k"] / rr["sales_k"] * 100, rr["op_income_prior_k"] / rr["sales_prior_k"] * 100
ox, ox0 = rr["rd_k"] + rr["ms_k"] + rr["ga_k"], rr["rd_prior_k"] + rr["ms_prior_k"] + rr["ga_prior_k"]
p14["restated"] = dict(published=TENK[2014][3], source="AD56", sources=["AD56"], raw=dict(ms_k=ms_q, op_income_k=op_q), eps_q=qd[3],
                       op_margin=r2(om), op_margin_bp=r1((om - om0) * 100), opex_pct=r1(pct(ox0, ox)),
                       opex_gap_pp=r1(pct(ox0, ox) - pct(rr["sales_prior_k"], rr["sales_k"])),
                       rows=[qd_s, qg_s, qr_s] + IS[2014]["rows"][3:6],
                       note=(f"restated by the FY2014 10-K (2015-01-20): '{REV_Q}' Q4 FY14 sales and marketing ${ms_q / 1000:,.1f}M and operating "
                             f"income ${op_q / 1000:,.1f}M (the 10-K's year less the release's nine months), diluted EPS ${qd[3]:.2f} (Note 19)"))

# ── guides ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
GUIDES = []
SALES = {q: REL_DATA[q]["sales"] for q in QUARTERS}


def elsewhere(rel_q, fy, quarter, words, note_text):
    """A release whose targets were posted on the company's website and not filed: no field (the V outlook_elsewhere reading)."""
    sid, acc, pub, day, acc_t = REL[rel_q]
    quote(R[rel_q], words)
    GUIDES.append(dict(fy=fy, published=pub, source=sid, doc=f"{rel_q} release", quarter=quarter, outlook_elsewhere=words, note=note_text))


POSTED1 = ("A copy of Adobe management’s prepared remarks, including financial targets and conference call slides, has been posted to "
           "Adobe’s investor relations website in advance of the conference call for reference.")
POSTED2 = ("Earnings documents, including Adobe management’s prepared conference call remarks with slides, financial targets and an "
           "investor datasheet are posted to Adobe’s investor relations website in advance of the conference call for reference.")
CFO = {"Q4 FY15": "Our long-term financial targets, including a 20% revenue CAGR through fiscal 2018, show that the benefits of our move to "
                  "the cloud are just beginning.",
       "Q1 FY16": "Based on our strong Q1 results and business momentum, we are increasing our annual revenue and earnings targets for the year.",
       "Q2 FY16": "Based on our first half performance and momentum, we’re on track to meet or exceed all of our annual fiscal year 2016 targets.",
       "Q3 FY16": "We are expecting another record quarter in Q4, and the leverage in our operating model is reflected in our increase to "
                  "earnings targets for the year.",
       "Q4 FY17": "We are raising our fiscal 2018 revenue target and remain bullish about delivering strong top line and bottom line growth."}
for q in REL:
    if q == "Q4 FY16":
        continue
    qn, fy = int(q[1]), 2000 + int(q[-2:])
    nq = f"Q{qn % 4 + 1} FY{(fy + (1 if qn == 4 else 0)) % 100:02d}"
    gfy = fy + (1 if qn == 4 else 0)
    words = POSTED1 if q == "Q1 FY14" else POSTED2
    cfo = CFO.get(q)
    if cfo:
        quote(R[q], cfo)
    elsewhere(q, gfy, nq, words,
              f"the release files no target: the {nq} " + (f"and FY{gfy} " if qn == 4 else "") + "targets are on the company's website, "
              "not in a filing, so they give no field (the V 'outlook_elsewhere' reading)"
              + (f"; the CFO's '{cfo}' is words (no field)" if cfo else ""))

# the Q4 FY16 release's exhibit 99.2: the FY2017 and Q1 FY17 targets, filed
sid, acc, pub, day, acc_t = REL["Q4 FY16"]
T_EPS = quote(T16, "Earnings per share | GAAP: ~$2.85 | Non-GAAP: ~$3.75")
T_REV = quote(T16, "Total Adobe revenue | ~$6.950 billion*")
T_Q1 = quote(T16, "Revenue | ~$1.625 billion")
T_Q1EPS = quote(T16, "Earnings per share | GAAP: ~$0.71 | Non-GAAP: ~$0.87")
T_TM = quote(T16, "The following annual FY2017 targets were provided by Adobe on December 15, 2016. These targets do not reflect Adobe’s "
                  "pending acquisition of TubeMogul.")
T_WEEK = quote(T16, "As a reminder, for comparison purposes it is important to consider year-ago first quarter FY2016 results contained an "
                    "extra week due to Adobe’s 52/53 fiscal year calendar.")
T_PRELIM = quote(T16, "* Updated from preliminary target provided on November 2, 2016 to incorporate current expected foreign revenue "
                      "currency translation impact")
ls16 = lines(T16)
i0 = next(i for i, ln in enumerate(ls16) if ln == "Fiscal Year 2017")
T_ROW = next(ln for ln in ls16[i0:i0 + 4] if ln.startswith("GAAP diluted net income per share | "))
assert num(T_ROW.split(" | ")[1]) == 2.85
note(T16, T_ROW)
quote(T16, "Q1 Fiscal Year 2017 Targets")
assert ls16.index("Q1 Fiscal Year 2017 Targets") < ls16.index(T_Q1) < ls16.index(T_Q1EPS), "the Q1 FY17 targets block"
fy16 = row(R["Q4 FY16"], "Total revenue", 4, after="Statements of Income")
assert fy16[1][2] == IS[2016][2016]["rev"]
g_rev = r1((6950.0 / (fy16[1][2] / 1000) - 1) * 100)
prior = SALES["Q1 FY16"]
GUIDES.append(dict(fy=2017, published=pub, source=sid, doc="Q4 FY16 release (exhibit 99.2)", quarter="Q1 FY17", level_stated=True,
                   level_m=[1625.0, 1625.0], prior_label="Q1 FY16", prior_sales_m=round(prior[1][0] / 1000, 3), prior_source=REL_ID["Q1 FY16"],
                   prior_row=prior[0], yoy_pct=[r1((1625.0 / (prior[1][0] / 1000) - 1) * 100)] * 2, quote=T_Q1, display=T_Q1EPS,
                   rev_guide_pct=[g_rev, g_rev],
                   rev_quote=T_REV,
                   eps_guide=[2.85, 2.85], eps_quote=T_EPS, eps_row=T_ROW,
                   eps_guide_note="GAAP diluted EPS, a point ('~'), as published; the pending TubeMogul acquisition out",
                   note=(f"'{T_TM}' '{T_WEEK}' (Q4 FY16 release, exhibit 99.2): the pending deal is out and the 14-week Q1 FY16 is the "
                         f"year-ago quarter, as published; FY2017 revenue ~$6.950 billion is {g_rev:+.1f}% on FY2016's "
                         f"${fy16[1][2] / 1e6:.3f}B (the segment bridge only); '{T_PRELIM}' (the November 2, 2016 preliminary target "
                         "was not filed); no FY2017 operating margin target in numbers")))
note(R["Q4 FY16"], fy16[0])
for g in GUIDES:
    assert START <= g["published"] <= CUT

POLICY = ("From the Q1 FY14 release to the Q4 FY17 release Adobe's earnings releases file no target and say the targets were posted on "
          "the company's investor relations website with the prepared remarks (not filed, unused: those weeks take the latest quarter's "
          "revenue growth and, for a fiscal year with no filed target, the last full year's EPS), except the Q4 FY16 release, whose exhibit "
          "99.2 files the FY2017 and Q1 FY17 targets; the FY2014 'approximately $0.27' of the Q4 FY13 release stands through FY2014, as no "
          "filing withdraws or restates it.")

# ── assemble: the base sheet unchanged, the new facts appended ───────────────────────────────────────────────────────────────────────
for sid in SRC:
    SRC[sid].setdefault("supports", "")
for fy in TENK:
    SRC[KID[fy]]["supports"] = (f"the fiscal {fy} history vintage (five-year data {fy - 4}-{fy}, statements {fy - 2}-{fy}), segments, the "
                                "Item 1, competition, listing, dividend, cloud and theme sentences"
                                + ("; the revision of the Q4 FY14 release (Note 19 and the sales and marketing sentence)" if fy == 2014 else ""))
for q, (sid, *_r) in REL.items():
    if not SRC[sid]["supports"]:
        SRC[sid]["supports"] = (f"the {q} statement of income and balance sheet" +
                                ("; the FY2017 and Q1 FY17 targets (exhibit 99.2)" if q == "Q4 FY16" else "; no target filed"))
F = copy.deepcopy(BASE)
F["_doc"] = BASE["_doc"] + (" Extended to 2017 by retro/generators/adbe/gen_adbe_1417.py (retro/README.md, 'ADBE 2014-2017'; a full-data "
                            "batch: www.sec.gov and data.sec.gov served a generic client name on 2026-12-02); every earlier fact unchanged.")
F["sources"].update(SRC)
F["fiscal_calendar"]["fy_ends"] = FY_ENDS
F["fiscal_calendar"]["fy_end_sources"] = FY_END_SRC
F["history_vintages"] += V
F["prints"] += PRINTS
F["guides"] += GUIDES
F["one_off_tests"].update({str(k): v for k, v in sorted(ONE_OFF.items())})
F["guidance_policy_2014"] = POLICY
for k in ("listing", "price_basis", "splits", "rule_t", "dividends", "events", "company_names", "distributions", "ticker",
          "guidance_policy"):
    assert F.get(k) == BASE0.get(k), k
for k in ("history_vintages", "prints", "guides"):
    assert F[k][:len(BASE0[k])] == BASE0[k], k
assert all(F["sources"][k] == v for k, v in BASE0["sources"].items())
assert all(F["one_off_tests"][k] == v for k, v in BASE0["one_off_tests"].items())
assert all(F["fiscal_calendar"]["fy_ends"][k] == v for k, v in BASE0["fiscal_calendar"]["fy_ends"].items())
assert {k: v for k, v in F["fiscal_calendar"].items() if k not in ("fy_ends", "fy_end_sources")} == \
       {k: v for k, v in BASE0["fiscal_calendar"].items() if k not in ("fy_ends", "fy_end_sources")}
assert all(x["published"] >= START for k in ("history_vintages", "prints", "guides") for x in F[k][len(BASE0[k]):])
out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(DIR, "checklist_adbe_1417.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        same = fh.read() == out
    print("fact sheet matches" if same else "fact sheet DIFFERS")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
print(f"wrote {OUT}: +{len(V)} vintages, +{len(PRINTS)} prints, +{len(GUIDES)} guides, +{len(SRC)} sources; checklist "
      f"{sum(map(len, CHECKLIST.values()))} strings")
for p in PRINTS:
    print(p["quarter"], p["published"], p["sales_pct"], p["deferred_pct"], p["gross_margin_bp"], p["opex_gap_pp"], p["op_margin_bp"],
          p["eps_q"], p.get("fy_actual", {}).get("eps_normalized"), "restated" if p.get("restated") else "")
for v in V:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["prev_fy_op_margin"], v["diluted_shares_m"])
for g in GUIDES:
    print(g["published"], g["doc"], g.get("quarter"), g.get("yoy_pct"), g.get("eps_guide"), g.get("rev_guide_pct"))
for y, o in sorted(ONE_OFF.items()):
    print(y, o)
