#!/usr/bin/env python3
"""
Extend retro/facts/ADBE.json with 2018-2021 (the facts public from 2018-01-01 to 2021-12-31) from Adobe's own filings (CIK 796343;
Adobe Systems Incorporated, Adobe Inc. from 2018-10-08).

The 2008-2017 sheet (gen_adbe.py, gen_adbe_1013.py, then gen_adbe_1417.py) is the base: every earlier source, vintage, print, guide,
split, one-off test and the rule-T block are asserted unchanged, and this script only appends (the fiscal calendar gains the year ends of
FY2018-FY2021, the earlier ends asserted unchanged; 'company_names' gains the name change). As in the earlier generators, every raw figure
is read from its labelled row of a named table in its own filing (the row string is kept in the fact and written to the verbatim
checklist), every rate, margin and gap is computed here, never typed, every identity a statement carries is asserted, and every quoted
sentence is asserted word for word in its own filing. Figures are kept in thousands: the filings in millions (the releases from Q1 FY20,
the FY2020 10-K) are multiplied by 1,000, and their rounded figures replace the exact ones of earlier filings where they are the latest
filing that reports a year (the OKE and LLY rule), each pair asserted equal to the rounding. Only filings accepted on or before 2021-12-31
are read (the FY2021 10-K, accepted 2022-01-21, is not). The downloads (keep them outside the repo, e.g. in the session scratchpad):

    python3 retro/tools/edgar.py index 796343 DIR
    python3 retro/tools/edgar.py fetch 796343 DIR --from 2006-09-01 --to 2022-01-31 --forms 8-K 10-K 10-Q 10-K/A 8-K/A
    python3 retro/tools/edgar.py fetch 796343 DIR --from 1997-01-01 --to 2006-09-01 --forms 10-K 10-K405 10-K/A
    python3 -I retro/generators/adbe/gen_adbe.py DIR                # the 2008-2009 sheet
    python3 -I retro/generators/adbe/gen_adbe_1013.py DIR           # appends 2010-2013
    python3 -I retro/generators/adbe/gen_adbe_1417.py DIR           # appends 2014-2017
    python3 -I retro/generators/adbe/gen_adbe_1821.py DIR           # appends 2018-2021; DIR/checklist_adbe_1821.json
    python3 -I retro/generators/adbe/gen_adbe_1821.py DIR --check   # compares with the committed sheet instead of writing it
    python3 -I retro/tools/verbatim.py DIR/checklist_adbe_1821.json

Run with python3 -I: the filings are untrusted input and are only read as text. The later ranges (2022-2026) extend this sheet with their
own generator, appending to what this script writes.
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
CUT = "2021-12-31"
START = "2018-01-01"

with open(OUT, encoding="utf-8") as fh:
    BASE = json.load(fh)
if CHECK:      # the committed sheet already holds this range: the base is its 2008-2017 part
    BASE = copy.deepcopy(BASE)
    BASE["sources"] = {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= 77}
    for k in ("history_vintages", "prints", "guides"):
        BASE[k] = [x for x in BASE[k] if x["published"] < START]
    BASE["fiscal_calendar"]["fy_ends"] = {y: e for y, e in BASE["fiscal_calendar"]["fy_ends"].items() if int(y) <= 2017}
    BASE["fiscal_calendar"]["fy_end_sources"] = {y: e for y, e in BASE["fiscal_calendar"]["fy_end_sources"].items() if int(y) <= 2017}
    BASE["one_off_tests"] = {y: v for y, v in BASE["one_off_tests"].items() if int(y) <= 2017}
    BASE["company_names"] = [x for x in BASE["company_names"] if x["published"] < START]
    BASE.pop("guidance_policy_2018", None)
    BASE["_doc"] = BASE["_doc"].split(" Extended to 2021")[0]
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


def labels(label):
    return (label,) if isinstance(label, str) else label


def row(path, label, n, after=None, nth=1, scale=1.0):
    """The nth row whose label cell is `label` (or one of a tuple) with at least n numeric cells, after the first line containing
    `after`. Returns (row string, [n numbers], each times `scale`: 1000 for a table in millions, so every figure is in thousands)."""
    ls = lines(path)
    start = 0
    if after:
        start = next(i for i, ln in enumerate(ls) if after in ln)
    k = 0
    for ln in ls[start:]:
        cells = ln.split(" | ")
        if cells[0].rstrip(". ").rstrip(":").strip() not in labels(label):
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
            return ln, [v * scale for v in vals[:n]]
    raise AssertionError((path, label, after, nth))


def quote(path, s):
    assert re.sub(r"\s+", " ", s) in text(path), (path, s[:80])
    return note(path, s)


def grab(path, pattern):
    """The first sentence matching a regex, word for word (asserted and checked)."""
    m = re.search(pattern, text(path))
    assert m, (path, pattern)
    return quote(path, m.group(0))


def near(a, b, tol):
    return abs(a - b) <= tol


r1 = lambda x: round(x + 0.0, 1)
r2 = lambda x: round(x + 0.0, 2)
pct = lambda a, b: (b / a - 1) * 100
MONTH = dict(zip(["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November",
                  "December"], range(1, 13)))


def long_date(iso):
    y, m, d = iso.split("-")
    return f"{[k for k, v in MONTH.items() if v == int(m)][0]} {int(d)}, {y}"


# ── sources ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
TENK = {  # fiscal year: (id, accession, file pattern, published, filed text, units scale)
    2017: ("AD78", "0000796343-18-000015", "10-K__adbe10kfy17.rows.txt", "2018-01-23",
           "accepted 2018-01-22 16:07 ET (after the close); public before the open of 2018-01-23", 1.0),
    2018: ("AD79", "0000796343-19-000019", "10-K__adbe10kfy18.rows.txt", "2019-01-25", "accepted 2019-01-25 06:24 ET (before the open)", 1.0),
    2019: ("AD80", "0000796343-20-000013", "10-K__adbe10kfy19.rows.txt", "2020-01-21", "accepted 2020-01-21 06:06 ET (before the open)", 1.0),
    2020: ("AD81", "0000796343-21-000004", "10-K__adbe-20201127.rows.txt", "2021-01-19",
           "accepted 2021-01-15 16:03 ET (after the close, a Friday; 2021-01-18 was a market holiday); public before the open of 2021-01-19",
           1000.0),
}
REL = {  # quarter: (id, accession, published, release day, acceptance ET, before the open?)
    "Q1 FY18": ("AD82", "0000796343-18-000057", "2018-03-16", "March 15", "2018-03-15 16:09", False),
    "Q2 FY18": ("AD83", "0000796343-18-000123", "2018-06-15", "June 14", "2018-06-14 16:06", False),
    "Q3 FY18": ("AD84", "0000796343-18-000153", "2018-09-14", "September 13", "2018-09-13 16:07", False),
    "Q4 FY18": ("AD85", "0000796343-18-000194", "2018-12-14", "December 13", "2018-12-13 16:06", False),
    "Q1 FY19": ("AD86", "0000796343-19-000066", "2019-03-15", "March 14", "2019-03-14 16:07", False),
    "Q2 FY19": ("AD87", "0000796343-19-000132", "2019-06-19", "June 18", "2019-06-18 16:07", False),
    "Q3 FY19": ("AD88", "0000796343-19-000159", "2019-09-18", "September 17", "2019-09-17 16:08", False),
    "Q4 FY19": ("AD89", "0000796343-19-000185", "2019-12-13", "December 12", "2019-12-12 16:08", False),
    "Q1 FY20": ("AD90", "0000796343-20-000054", "2020-03-13", "March 12", "2020-03-12 16:07", False),
    "Q2 FY20": ("AD91", "0000796343-20-000129", "2020-06-12", "June 11", "2020-06-11 16:07", False),
    "Q3 FY20": ("AD92", "0000796343-20-000197", "2020-09-16", "September 15", "2020-09-15 16:07", False),
    "Q4 FY20": ("AD93", "0000796343-20-000248", "2020-12-10", "December 10", "2020-12-10 08:04", True),
    "Q1 FY21": ("AD94", "0000796343-21-000063", "2021-03-24", "March 23", "2021-03-23 16:07", False),
    "Q2 FY21": ("AD95", "0000796343-21-000146", "2021-06-18", "June 17", "2021-06-17 16:09", False),
    "Q3 FY21": ("AD96", "0000796343-21-000198", "2021-09-22", "September 21", "2021-09-21 16:06", False),
    "Q4 FY21": ("AD97", "0000796343-21-000247", "2021-12-16", "December 16", "2021-12-16 08:06", True),
}
BASE_REL = {"Q1 FY17": ("AD71", "0000796343-17-000075"), "Q2 FY17": ("AD72", "0000796343-17-000123"),
            "Q3 FY17": ("AD73", "0000796343-17-000151"), "Q4 FY17": ("AD74", "0000796343-17-000188")}
OTHER = {  # 8-Ks read that add no number (text only, but the name change): accession, published, acceptance ET, title, supports
    "AD98": ("0000796343-18-000119", "2018-05-22", "2018-05-21 16:11",
             "Adobe 8-K (Items 8.01, 9.01), 2018-05-21: the $8 billion stock repurchase program",
             "the repurchase authority of up to $8 billion through the end of fiscal 2021 (capital return text only)"),
    "AD99": ("0000796343-18-000157", "2018-09-24", "2018-09-21 16:10",
             "Adobe 8-K (Items 1.01, 7.01, 9.01), 2018-09-21: the share purchase agreement for Marketo",
             "the pending Marketo acquisition, $4.75 billion (text until its 2018-10-31 close)"),
    "AD100": ("0000796343-18-000168", "2018-10-10", "2018-10-09 16:04",
              "Adobe 8-K (Items 5.03, 9.01), 2018-10-09: the change of the legal name to Adobe Inc.",
              "the company name Adobe Inc. from 2018-10-08 ('company_names')"),
    "AD101": ("0000796343-18-000172", "2018-10-22", "2018-10-19 16:12",
              "Adobe 8-K (Items 1.01, 1.02, 2.03, 9.01), 2018-10-19: the revolving credit and term loan agreements",
              "the $1 billion revolving credit agreement and the term loan for the Marketo acquisition (text only)"),
    "AD102": ("0000796343-18-000177", "2018-11-06", "2018-11-05 16:12",
              "Adobe 8-K (Items 2.01, 8.01, 9.01), 2018-11-05: the completion of the Marketo acquisition",
              "Marketo in the figures from its 2018-10-31 close, as published"),
    "AD103": ("0000796343-19-000004", "2019-01-15", "2019-01-14 16:11",
              "Adobe 8-K/A (Item 9.01), 2019-01-14: Marketo's financial statements and pro forma information",
              "the acquired business's statements and the pro forma combined figures (unused: pro forma)"),
    "AD104": ("0001104659-20-006717", "2020-01-27", "2020-01-24 16:17",
              "Adobe 8-K (Items 1.01, 8.01, 9.01), 2020-01-24: the underwriting agreement for the 2023-2030 notes",
              "$3.15 billion of senior notes, the proceeds to include repaying the 2020 notes and the term loan (text only)"),
    "AD105": ("0001104659-20-009759", "2020-02-04", "2020-02-03 16:05",
              "Adobe 8-K (Items 1.01, 9.01), 2020-02-03: the completion of the notes offering",
              "the 1.700% 2023, 1.900% 2025, 2.150% 2027 and 2.300% 2030 notes (in the balance sheets as published)"),
}
SRC = {}
for fy, (sid, acc, pat, pub, filed, sc) in TENK.items():
    SRC[sid] = dict(published=pub, filed=filed, title=f"Adobe {'Systems Incorporated' if fy == 2017 else 'Inc.'} 10-K for fiscal {fy}",
                    url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt")
for q, (sid, acc, pub, day, acc_t, bmo) in REL.items():
    SRC[sid] = dict(published=pub, filed=(f"accepted {acc_t} ET (before the open)" if bmo
                                          else f"accepted {acc_t} ET (after the close); public before the open of {pub}"),
                    title=f"Adobe {q} earnings release (8-K exhibit 99.1)", url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt")
for sid, (acc, pub, acc_t, title, sup) in OTHER.items():
    SRC[sid] = dict(published=pub, filed=f"accepted {acc_t} ET (after the close); public before the open of {pub}", title=title,
                    url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt", supports=sup)
for s in SRC.values():
    assert START <= s["published"] <= CUT
K = {fy: doc(acc, "tenk", pat) for fy, (sid, acc, pat, pub, filed, sc) in TENK.items()}
KS = {fy: TENK[fy][5] for fy in TENK}
R = {q: doc(acc, "eightk", "EX-99.1__*.rows.txt") for q, (sid, acc, *_r) in REL.items()}
R.update({q: doc(acc, "eightk", "EX-99.1__*.rows.txt") for q, (sid, acc) in BASE_REL.items()})
O = {sid: doc(acc, "eightk", "8-K*.rows.txt") for sid, (acc, *_r) in OTHER.items()}
KID = {fy: TENK[fy][0] for fy in TENK}


def rel_scale(q):
    """The releases print thousands to Q4 FY19 and millions from Q1 FY20 (asserted from each statement's heading)."""
    t = text(R[q])
    i = t.index("Statements of Income")
    head = t[i:i + 80]
    if "(In thousands" in head:
        return 1.0
    assert "(In millions" in head, (q, head)
    return 1000.0


RS = {q: rel_scale(q) for q in R}
assert all(RS[q] == (1000.0 if q[-2:] in ("20", "21") else 1.0) for q in RS), RS

# ── the fiscal calendar: each new year's end from the Q4 release that first prints it (its statements' column header) ────────────────
NEW_ENDS = {2018: ("2018-11-30", R["Q4 FY18"], "AD85"), 2019: ("2019-11-29", R["Q4 FY19"], "AD89"),
            2020: ("2020-11-27", R["Q4 FY20"], "AD93"), 2021: ("2021-12-03", R["Q4 FY21"], "AD97")}
FY_ENDS, FY_END_SRC = dict(BASE["fiscal_calendar"]["fy_ends"]), dict(BASE["fiscal_calendar"]["fy_end_sources"])
for fy, (iso, path, sid) in NEW_ENDS.items():
    assert long_date(iso) in text(path), (fy, iso)
    note(path, long_date(iso))
    FY_ENDS[str(fy)], FY_END_SRC[str(fy)] = iso, sid
assert FY_ENDS["2017"] == "2017-12-01"

# ── the 10-Ks: five-year selected data, statements of income, segments, cash flow ─────────────────────────────────────────────────────
FIVE = {}


def five_year(fy):
    path, sc = K[fy], KS[fy]
    years = list(range(fy, fy - 5, -1))
    rev_s, rev = row(path, "Revenue", 5, after="SELECTED FINANCIAL DATA", scale=sc)
    eps_s, eps = row(path, "Diluted", 5, after="SELECTED FINANCIAL DATA")
    sh_s, sh = row(path, "Shares used to compute diluted net income per share", 5, after="SELECTED FINANCIAL DATA", scale=sc)
    FIVE[fy] = {y: dict(eps=eps[i], revenue_k=rev[i], shares_k=sh[i], rows=[rev_s, eps_s, sh_s]) for i, y in enumerate(years)}
    return FIVE[fy]


for fy in TENK:
    five_year(fy)
# the five-year data agree across filings (no restatement in the range: ASC 606 from fiscal 2019 by the modified retrospective method,
# "Prior period information has not been restated"); the FY2020 10-K's millions agree with the earlier thousands to the rounding
for a, b in ((2017, 2018), (2018, 2019), (2019, 2020)):
    tol = 500.0 if KS[b] == 1000.0 else 0.0
    for y in set(FIVE[a]) & set(FIVE[b]):
        assert FIVE[a][y]["eps"] == FIVE[b][y]["eps"], (a, b, y)
        assert near(FIVE[a][y]["revenue_k"], FIVE[b][y]["revenue_k"], tol) and near(FIVE[a][y]["shares_k"], FIVE[b][y]["shares_k"], tol), (a, b, y)
V16 = BASE["history_vintages"][-1]
assert V16["fy_label"] == "FY16"
for y in range(2013, 2017):
    assert FIVE[2017][y]["eps"] == V16["eps_normalized"][str(y)], (y, "the FY2017 10-K's EPS differs from the FY2016 vintage")
    assert round(FIVE[2017][y]["revenue_k"] / 1e6, 6) == V16["revenue_usd_b"][str(y)], y
    assert round(FIVE[2017][y]["shares_k"] / 1000, 3) == V16["diluted_shares_m"][str(y)], y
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
    'Operating income' row with three figures (in thousands; the FY2020 10-K's millions times 1,000)."""
    path, sc = K[fy], KS[fy]
    ls = lines(path)
    hits = [i for i, ln in enumerate(ls) if ln.split(" | ")[0].rstrip(". ") == "Gross profit" and cells(ln, 3)
            and any(x.split(" | ")[0].rstrip(". ") == "Operating income" and cells(x, 3) for x in ls[i:i + 15])]
    blk = ls[hits[-1] - 14:hits[-1] + 30]

    def g(labs, required=True):
        for ln in blk:
            if ln.split(" | ")[0].rstrip(". ") in labs and cells(ln, 3):
                note(path, ln)
                return ln, [v * sc if not labs[0].startswith("Diluted net income") else v for v in cells(ln, 3)]
        assert not required, (fy, labs)
        return None, [0.0, 0.0, 0.0]
    get = {"rev": g(("Total revenue",)), "cost": g(("Total cost of revenue",)), "gp": g(("Gross profit",)),
           "rd": g(("Research and development",)), "ms": g(("Sales and marketing",)), "ga": g(("General and administrative",)),
           "rs": g(("Restructuring and other charges", "Restructuring and other related charges (credits)"), required=False),
           "oi": g(("Operating income",)), "inv": g(("Investment gains (losses), net",)),
           "pre": g(("Income before income taxes",)), "tax": g(("Provision for income taxes", "Provision for (benefit from) income taxes")),
           "ni": g(("Net income",)), "sh": g(("Shares used to compute diluted net income per share",))}
    out = {}
    tol = 1500.0 if sc == 1000.0 else 1.5
    for i, y in enumerate((fy, fy - 1, fy - 2)):
        assert near(get["rev"][1][i] - get["cost"][1][i], get["gp"][1][i], tol), (fy, y, "gross profit")
        assert get["rev"][1][i] == FIVE[fy][y]["revenue_k"], (fy, y, "statement revenue against the five-year data")
        assert get["sh"][1][i] == FIVE[fy][y]["shares_k"], (fy, y, "statement shares against the five-year data")
        out[y] = {k: get[k][1][i] for k in get}
    out["rows"] = [get[k][0] for k in ("rev", "gp", "rd", "ms", "ga", "oi", "pre", "tax", "sh")]
    IS[fy] = out
    return out


for fy in TENK:
    income_statement(fy)
for a, b in ((2017, 2018), (2018, 2019), (2019, 2020)):     # each year two statements print is the same in both (to the rounding:
    tol = 1000.0 if KS[b] == 1000.0 else 0.0                # a subtotal of rounded lines, as the FY2020 10-K's 2019 gross profit)
    for y in set(k for k in IS[a] if k != "rows") & set(k for k in IS[b] if k != "rows"):
        for k in ("rev", "gp", "rd", "ms", "ga", "oi", "pre", "tax", "ni", "sh"):
            assert near(IS[a][y][k], IS[b][y][k], tol), (a, b, y, k)
# the FY2017 10-K's year equals the Q4 FY17 print's full year in the base sheet
P17 = next(p for p in BASE["prints"] if p["quarter"] == "Q4 FY17")["fy_actual"]
assert FIVE[2017][2017]["eps"] == P17["eps_normalized"] and round(IS[2017][2017]["rev"] / 1e6, 6) == P17["revenue_usd_b"]
assert round(IS[2017][2017]["sh"] / 1000, 3) == P17["diluted_shares_m"]

# ── one-off tests (the AAPL FY2002 test and its mirror) on the items each year's latest filing lists: the statements' investment gains
# (losses) line and, from the FY2020 10-K's reconciliation of the provision for income taxes, the U.S. Tax Act's charges (2018, 2019) and
# the 'non-recurring tax benefits' of the intra-entity transfers of IP rights (2020); after tax, against the year's net income without
# them; FY2018-FY2020 from the FY2020 10-K (the latest filing that reports them), FY2021 from its Q4 release (the 10-K is after the range)
TAXR = {}
for lab in ("Impacts of intra-entity IP transfers", "Impacts of the U.S. Tax Act"):
    s, v = row(K[2020], lab, 3, after="Reconciliation of Provision for (Benefit from) Income Taxes", scale=1000.0)
    TAXR[lab] = (s, dict(zip((2020, 2019, 2018), v)))
NONREC = quote(K[2020], "The change is primarily due to non-recurring tax benefits resulting from the intra-entity transfers of certain "
                        "intellectual property rights (“IP rights”) completed during fiscal 2020.")
ONE_OFF = {}
for y in (2020, 2019, 2018):
    st = IS[2020][y]
    tax_items = TAXR["Impacts of intra-entity IP transfers"][1][y] + TAXR["Impacts of the U.S. Tax Act"][1][y]   # + a charge, − a benefit
    net = tax_items - st["inv"]                       # the items' effect on net income, reversed: + a charge, − a gain
    without = st["ni"] + net
    ONE_OFF[y] = dict(charges_k=max(TAXR["Impacts of the U.S. Tax Act"][1][y], 0) + max(-st["inv"], 0),
                      gains_k=max(-TAXR["Impacts of intra-entity IP transfers"][1][y], 0) + max(st["inv"], 0),
                      net_income_k=st["ni"], source="AD81", share_of_net_income_without_pct=r1(net / without * 100),
                      rows=[TAXR["Impacts of intra-entity IP transfers"][0], TAXR["Impacts of the U.S. Tax Act"][0]],
                      note=("investment gains (losses), net (pre-tax, from the FY2020 10-K's statement of income) and the reconciliation of "
                            "the provision for income taxes' 'Impacts of intra-entity IP transfers' and 'Impacts of the U.S. Tax Act', "
                            "against net income without them" + (f"; '{NONREC}'" if y == 2020 else "")))
    assert abs(net) < 0.5 * without, (y, "a year near the one-off tests: decide it before building")
assert ONE_OFF[2020]["gains_k"] >= 1360000.0
_, iv21 = row(R["Q4 FY21"], "Investment (gains) losses, net", 5, after="Net income:", scale=1000.0)
_, ni21 = row(R["Q4 FY21"], "GAAP net income", 5, after="Net income:", scale=1000.0)
ONE_OFF[2021] = dict(charges_k=max(iv21[3], 0), gains_k=max(-iv21[3], 0), net_income_k=ni21[3], source="AD97",
                     share_of_net_income_pct=r1(iv21[3] / ni21[3] * 100),
                     note="the Q4 FY21 release's reconciliation: investment (gains) losses, net, against GAAP net income (no other item listed; "
                          "the 10-K is after the range)")
assert abs(iv21[3]) < 0.5 * ni21[3]

SEG_HDR = {2017: "Digital Media | Digital Marketing | Print and Publishing | Total",
           2018: "Digital Media | Digital Experience | Publishing | Total",
           2019: "(dollars in thousands) | Digital Media | Digital Experience | Publishing | Total",
           2020: "(dollars in millions) | Digital Media | Digital Experience | Publishing and Advertising | Total"}


def segments(fy):
    path, sc = K[fy], KS[fy]
    ls = lines(path)
    hdr = SEG_HDR[fy]
    i0 = max(i for i, ln in enumerate(ls) if ln == hdr)
    note(path, hdr)
    names = [n for n in hdr.split(" | ")[:-1] if not n.startswith("(")]
    i1 = next(i for i in range(i0, len(ls)) if ls[i] == f"Fiscal {fy}")
    i2 = next(i for i in range(i0, len(ls)) if ls[i] == f"Fiscal {fy - 1}")
    cur, prv = ls[i1 + 1], ls[i2 + 1]
    assert cur.startswith("Revenue | ") and prv.startswith("Revenue | ")
    note(path, cur), note(path, prv)
    cv = [num(c) * sc for c in cur.split(" | ")[1:]]
    pv = [num(c) * sc for c in prv.split(" | ")[1:]]
    tol = 2000 if sc == 1000.0 else 2
    assert len(cv) == len(names) + 1 and near(sum(cv[:-1]), cv[-1], tol) and near(sum(pv[:-1]), pv[-1], tol)
    assert cv[-1] == FIVE[fy][fy]["revenue_k"]
    groups = [[n, round(cv[i] / 1e6, 4), (r1(pct(pv[i], cv[i])) if pv[i] else None)] for i, n in enumerate(names)]
    return sorted(groups, key=lambda g: -g[1]), [cur, prv]


def cash_flow(fy):
    path, sc = K[fy], KS[fy]
    cfo_s, cfo = row(path, "Net cash provided by operating activities", 3, after="CONSOLIDATED STATEMENTS OF CASH FLOWS", scale=sc)
    cap_s, cap = row(path, "Purchases of property and equipment", 3, after="CONSOLIDATED STATEMENTS OF CASH FLOWS", scale=sc)
    hits = [ln for ln in lines(path) if ln.startswith("Purchase of treasury stock | ")]
    assert len(hits) >= 3, (fy, len(hits))     # the statement of stockholders' equity: three years, the latest last
    note(path, hits[2])
    tre_s, tre = row(path, "Purchases of treasury stock", 3, after="CONSOLIDATED STATEMENTS OF CASH FLOWS", scale=sc)
    return cfo_s, cfo[0], cap_s, cap[0], (hits[2], [num(hits[2].split(" | ")[-1]) * sc], tre_s, tre[0])


# ── the 10-Ks' own words (the "why", the listing, the dividend, the cloud and the live themes) ─────────────────────────────────────────
WHY_OPEN = {fy: grab(K[fy], r"Founded in 1982, Adobe (Systems Incorporated|Inc\. \(formerly Adobe Systems Incorporated\)|Inc\.) is one of the "
                            r"largest and most diversified software companies in the world\.") for fy in TENK}
assert "Systems Incorporated is" in WHY_OPEN[2017] and "formerly" in WHY_OPEN[2018] and WHY_OPEN[2019] == WHY_OPEN[2020]
COMP = {fy: grab(K[fy], r"The markets for our products and services are characterized by intense competition[^.]*\.") for fy in TENK}
RIVALS = {fy: grab(K[fy], r"Our competition includes offerings from companies such as Apple[^.]*\.") for fy in TENK}
LISTING = {fy: quote(K[fy], "Our common stock is traded on the NASDAQ Global Select Market under the symbol “ADBE.”") for fy in TENK}
DIV = {2017: quote(K[2017], "We did not declare or pay any cash dividends on our common stock during fiscal 2017 or fiscal 2016.")}
DIV.update({fy: quote(K[fy], "We do not anticipate paying any cash dividends in the foreseeable future.") for fy in (2018, 2019, 2020)})
for fy in TENK:     # no 10-K of the range calls the business cyclical
    assert "cyclical" not in text(K[fy]).lower(), fy
CLOUD_Q = {fy: grab(K[fy], r"We offer (some|many) of our products via a Software-as-a-Service \(“SaaS”\) model[^.]*\.") for fy in TENK}
CLOUD_TREND = {fy: grab(K[fy], r"Adobe is in a strong position to capitalize on this opportunity[^.]*by focusing on cloud-based offerings, "
                               r"which are licensed on a subscription basis\.") for fy in TENK}
# the live themes other than OFFSHORE and CLOUD (ECOMMERCE from 2015-01-01, STREAMING from 2015-08-04, ENERGY_TRANSITION from
# 2015-12-12, EV from 2020-01-01, CRYPTO from 2020-10-21), each read on the vintage's own words: a quotation where the 10-K has the theme's
# words, else the words it lacks (EV and CRYPTO are read on every vintage of the range: the FY2018 10-K is in force on 2020-01-02)
low = {fy: text(K[fy]).lower() for fy in TENK}
THEME_WORDS = {}
for fy in TENK:
    tw = {}
    assert "e-commerce" not in low[fy] and "ecommerce" not in low[fy], fy
    if fy == 2017:      # no commerce words but an officer's former employer (Calico Commerce, Inc.)
        assert low[fy].count("commerce") == low[fy].count("calico commerce") == 1
        tw["ECOMMERCE"] = None
    elif fy == 2018:    # Magento Commerce Cloud, Adobe's own commerce platform sold to merchants (acquired 2018)
        tw["ECOMMERCE"] = grab(K[fy], r"Magento Commerce Cloud—offers digital commerce enablement and order orchestration[^.]*\.")
        tw["ECOMMERCE_OWN"] = True
    else:
        tw["ECOMMERCE"] = grab(K[fy], r"Our solutions address analytics, [^.]*digital commerce[^.]*\.")
        tw["ECOMMERCE_OWN"] = True
    if "adobe primetime is a multiscreen tv platform" in low[fy]:
        tw["STREAMING"] = grab(K[fy], r"Adobe Primetime is a multiscreen TV platform that helps broadcasters, cable networks, and [^.]*\.")
    elif fy == 2019:
        tw["STREAMING"] = grab(K[fy], r"Adobe Marketing Cloud—provides an integrated set of solutions[^.]*Adobe Primetime\.")
        tw["STREAMING_LIST"] = True
    else:
        tw["STREAMING"] = grab(K[fy], r"It also includes our platforms for Advertising Cloud, web conferencing, document and forms, and Primetime\.")
        tw["STREAMING_LIST"] = True
    tw["STREAMING_PAYTV"] = None
    for w in ("streaming", "cord-cutting", "cord cutting"):
        assert w not in low[fy], (fy, w)
    tw["ENERGY_TRANSITION"] = quote(K[fy], "Climate change may have a long-term impact on our business.")
    tw["ENERGY_TRANSITION_2"] = grab(K[fy], r"Our major sites in California, Utah and India are vulnerable to [^.]*climate change[^.]*\.")
    for w in ("greenhouse", "natural gas", "fossil"):
        assert w not in low[fy], (fy, w)
    for m in re.finditer(r"[^.]{0,60} oil [^.]{0,40}", low[fy]):    # 'oil' only as a paint medium (Adobe Fresco's live brushes)
        assert "oil paint" in m.group(0) or "or oil that can be swirled" in m.group(0), (fy, m.group(0))
    for w in ("electric vehicle", "electric-vehicle", "battery"):
        assert w not in low[fy], (fy, w)
    tw["EV"] = None
    for w in ("crypto", "blockchain", "bitcoin", "digital currenc", "distributed ledger"):
        assert w not in low[fy], (fy, w)
    tw["CRYPTO"] = None
    THEME_WORDS[fy] = tw
BUSINESS = {2017: "Digital Media (Creative Cloud, Document Cloud), Digital Marketing (Adobe Experience Cloud) and Print and Publishing software and services",
            2018: "Digital Media (Creative Cloud, Document Cloud), Digital Experience (Adobe Experience Cloud) and Publishing software and services",
            2019: "Digital Media (Creative Cloud, Document Cloud), Digital Experience (Adobe Experience Cloud) and Publishing software and services",
            2020: "Digital Media (Creative Cloud, Document Cloud), Digital Experience (Adobe Experience Cloud) and Publishing and Advertising software and services"}
for fy, b in BUSINESS.items():
    for nm in re.findall(r"\(([^)]*)\)", b):
        for w in nm.split(", "):
            assert w in text(K[fy]), (fy, w)
COMPANY = {2017: "Adobe Systems Incorporated", 2018: "Adobe Inc.", 2019: "Adobe Inc.", 2020: "Adobe Inc."}


# each vintage's own words on the one-off tests: only the items its own 10-K lists (the FY2018 and FY2019 10-Ks' 'Impacts of the U.S. Tax
# Act', the FY2020 10-K's intra-entity IP transfers), each against the year's net income without them and its investment line
def own_test(fy, y, lab):
    sc = KS[fy]
    s_, v_ = row(K[fy], lab, 3, after="Reconciliation of Provision for", scale=sc)
    item = dict(zip((fy, fy - 1, fy - 2), v_))[y]
    st = IS[fy][y]
    net = item - st["inv"]
    return r1(net / (st["ni"] + net) * 100)


OWN_TESTS = {2017: ""}
for fy in (2018, 2019):
    OWN_TESTS[fy] = ("; nor the U.S. Tax Act's charges of fiscal 2018 the 10-K lists in its reconciliation of the provision for income taxes, "
                     f"with the year's investment gains ({own_test(fy, 2018, 'Impacts of the U.S. Tax Act'):.1f}% of its net income without them)")
OWN_TESTS[2020] = ("; nor the U.S. Tax Act's charges of fiscal 2018 and the fiscal 2020 'non-recurring tax benefits' of the intra-entity "
                   "transfers of IP rights the 10-K lists in its reconciliation of the provision for income taxes, with each year's investment "
                   f"gains (charges of {ONE_OFF[2018]['share_of_net_income_without_pct']:.1f}% and benefits of "
                   f"{-ONE_OFF[2020]['share_of_net_income_without_pct']:.1f}% of each year's net income without them: the mirror test is not "
                   "met, as the benefits are under half)")
assert OWN_TESTS[2018] == OWN_TESTS[2019]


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
                assert near(sh[k], prev["diluted_shares_m"][k], 0.5 if KS[fy] == 1000.0 else 0.0), (fy, y, "diluted shares differ")
        else:
            eps[k], eps_src[k], eps_pub[k] = prev["eps_normalized"][k], prev["eps_sources"][k], prev["eps_published"][k]
            rev[k], rev_src[k] = prev["revenue_usd_b"][k], prev["revenue_sources"][k]
            sh[k], sh_src[k] = prev["diluted_shares_m"][k], prev["shares_sources"][k]
    st = IS[fy][fy]
    om = st["oi"] / st["rev"] * 100
    groups, seg_rows = segments(fy)
    cfo_s, cfo, cap_s, cap, tre = cash_flow(fy)
    assert abs(tre[1][0] - tre[3]) <= (1000 if KS[fy] == 1000.0 else 1), (fy, "treasury purchases: the equity statement against the cash flows")
    prv = IS[fy][fy - 1]
    srcs = sorted({sid, *eps_src.values(), *rev_src.values(), *sh_src.values()} - {sid}, key=lambda s: int(s[2:]))
    units = (f"; the FY{fy} 10-K prints millions, so its rounded figures for {fy - 4}-{fy} replace the earlier filings' exact ones (the "
             "OKE and LLY rule)") if KS[fy] == 1000.0 else ""
    v = dict(published=pub, sources=[sid] + srcs, fy_label=f"FY{fy % 100:02d}", company=COMPANY[fy], exchange="Nasdaq",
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
                            "without them, 2001)" + OWN_TESTS[fy] + ", and the company's non-GAAP figures also exclude stock-based "
                            "compensation and the amortization of purchased intangibles, which recur, so GAAP stands (the CRM, AVGO and PFE "
                            "rule)" + units),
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
             tax_note=f"FY{fy % 100:02d} provision for (benefit from) income taxes ${st['tax'] / 1000:,.1f}M / pre-tax ${st['pre'] / 1000:,.1f}M (FY{fy} 10-K)",
             published_note=f"FY{fy} 10-K",
             cloud_quote=CLOUD_Q[fy], cloud_trend_quote=CLOUD_TREND[fy], theme_words=THEME_WORDS[fy])
    return v


V = []
prev = V16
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
TAX_L = ("Provision for income taxes", "Provision for (benefit from) income taxes")


def release(q):
    path, sc = R[q], RS[q]
    g = lambda lab, n=2, s=sc: row(path, lab, n, after="Statements of Income", scale=s)
    d = {k: g(lab) for k, lab in (("sales", "Total revenue"), ("gp", "Gross profit"), ("rd", "Research and development"),
                                  ("ms", "Sales and marketing"), ("ga", "General and administrative"), ("op", "Operating income"),
                                  ("pre", "Income before income taxes"), ("tax", TAX_L), ("shares", SHARES_L))}
    d["eps"] = g(EPS_L, s=1.0)
    d["def1"] = row(path, "Deferred revenue", 2, after="Balance Sheets", scale=sc)
    d["def2"] = row(path, "Deferred revenue", 2, after="Balance Sheets", nth=2, scale=sc)
    d["cash"] = row(path, "Cash and cash equivalents", 2, after="Balance Sheets", scale=sc)
    d["sti"] = row(path, "Short-term investments", 2, after="Balance Sheets", scale=sc)
    d["debt"] = row(path, DEBT_L, 2, after="Total current liabilities", scale=sc)     # the long-term line (a current one precedes it)
    ls = lines(path)
    i = next(i for i, ln in enumerate(ls) if "Statements of Income" in ln)
    hdr = next(ln for ln in ls[i:i + 6] if re.match(r"^[A-Z][a-z]+ \d{1,2}, ?\d{4}( \(\*\)|\*)? \| ", ln))
    note(path, hdr)
    m, dd, y = re.match(r"^([A-Z][a-z]+) (\d{1,2}), ?(\d{4})", hdr).groups()
    d["period_end"] = f"{y}-{MONTH[m]:02d}-{int(dd):02d}"
    REL_DATA[q] = d
    return d


for q in QUARTERS:
    release(q)
for q, (sid, acc) in BASE_REL.items():     # the base sheet's FY17 prints agree with these readings
    p = next(p for p in BASE["prints"] if p["quarter"] == q)
    assert p["raw"]["sales_k"] == REL_DATA[q]["sales"][1][0] and p["period_end"] == REL_DATA[q]["period_end"], q
    assert p["eps_q"] == REL_DATA[q]["eps"][1][0], q
NEXT_MONTH = {1: "June", 2: "September", 3: "December", 4: "March"}
ASC606 = quote(R["Q1 FY19"], "Adobe adopted ASU No. 2014-09, Revenue from Contracts with Customers, using the modified retrospective method "
                             "during the first quarter of fiscal 2019. Prior period results have not been restated to reflect this change "
                             "in accounting standards.")
SEG_NOTE = quote(R["Q4 FY20"], "Financial information for fiscal years 2018, 2019 and 2020 has been revised to maintain comparability.")
PRINTS = []
for q in REL:
    i = QUARTERS.index(q)
    d, prv, ya = REL_DATA[q], REL_DATA[QUARTERS[i - 1]], REL_DATA[QUARTERS[i - 4]]
    qn, fy = int(q[1]), 2000 + int(q[-2:])
    sid, acc, pub, day, acc_t, bmo = REL[q]
    tol = 500.0 if RS[q] != RS[QUARTERS[i - 4]] else 0.0      # a release in millions against a year-ago release in thousands
    deferred = d["def1"][1][0] + d["def2"][1][0]
    if qn == 4:     # the Q4 release's balance sheet prints the year-ago quarter end (the prior fiscal year end) beside it
        deferred_prior = d["def1"][1][1] + d["def2"][1][1]
        dp_src, dp_rows = sid, [d["def1"][0], d["def2"][0]]
        assert near(deferred_prior, ya["def1"][1][0] + ya["def2"][1][0], 2 * tol), (q, "year-ago deferred revenue")
    else:           # the year-ago quarter end from the year-ago release's own balance sheet
        deferred_prior = ya["def1"][1][0] + ya["def2"][1][0]
        dp_src, dp_rows = REL_ID[QUARTERS[i - 4]], [ya["def1"][0], ya["def2"][0]]
    raw = dict(sales_k=d["sales"][1][0], sales_prior_k=d["sales"][1][1], gross_profit_k=d["gp"][1][0], gross_profit_prior_k=d["gp"][1][1],
               rd_k=d["rd"][1][0], rd_prior_k=d["rd"][1][1], ms_k=d["ms"][1][0], ms_prior_k=d["ms"][1][1], ga_k=d["ga"][1][0],
               ga_prior_k=d["ga"][1][1], op_income_k=d["op"][1][0], op_income_prior_k=d["op"][1][1], deferred_k=deferred,
               deferred_prior_k=deferred_prior, sales_prev_q_k=prv["sales"][1][0])
    assert near(raw["sales_prior_k"], ya["sales"][1][0], tol), (q, "the year-ago revenue column equals the year-ago release's")
    assert near(d["eps"][1][1], ya["eps"][1][0], 0.0), (q, "the year-ago EPS column equals the year-ago release's")
    assert near(raw["op_income_prior_k"], ya["op"][1][0], tol), (q, "the year-ago operating income equals the year-ago release's")
    if q != "Q4 FY20":     # the Q4 FY20 release revises the year-ago quarter's cost of revenue for the segment change (SEG_NOTE)
        assert near(raw["gross_profit_prior_k"], ya["gp"][1][0], tol), (q, "the year-ago gross profit column equals the year-ago release's")
    gm, gm0 = raw["gross_profit_k"] / raw["sales_k"] * 100, raw["gross_profit_prior_k"] / raw["sales_prior_k"] * 100
    om, om0 = raw["op_income_k"] / raw["sales_k"] * 100, raw["op_income_prior_k"] / raw["sales_prior_k"] * 100
    ox, ox0 = raw["rd_k"] + raw["ms_k"] + raw["ga_k"], raw["rd_prior_k"] + raw["ms_prior_k"] + raw["ga_prior_k"]
    cash = d["cash"][1][0] + d["sti"][1][0]
    debt = d["debt"][1][0]
    nq = qn % 4 + 1
    when = (f"before the open on {day}: 8-K accepted {acc_t} ET; public that day {pub}" if bmo
            else f"after the close on {day}: 8-K accepted {acc_t} ET; public before the open of the next trading day {pub}")
    notes = []
    if q == "Q1 FY19":
        notes.append(f"ASC 606 from fiscal 2019: '{ASC606}' (the release's footnote), so the quarter (ASC 606) is against the year-ago "
                     "quarter and quarter end as published (ASC 605), a seam")
    if q in ("Q2 FY19", "Q3 FY19", "Q4 FY19"):
        notes.append("ASC 606 from fiscal 2019, the year-ago quarter as published (ASC 605), a seam")
    if q == "Q4 FY20":
        notes.append(f"the segment change of the quarter: '{SEG_NOTE}' (total revenue unchanged; the year-ago gross profit as this release "
                     "prints it)")
    if q == "Q1 FY21":
        notes.append("fiscal 2021 was a 53-week year and its first quarter had 14 weeks, against 13 a year earlier, as published")
    p = dict(quarter=q, fy=fy, q=qn, published=pub, source=sid, release=day, release_time=when,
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
    if notes:
        p["note"] = "; ".join(notes)
    PRINTS.append(p)
assert REL_DATA["Q1 FY21"]["period_end"] == "2021-03-05"   # fiscal 2021 was a 53-week year: its first quarter had 14 weeks

# the Q4 prints' full years (each extends the history from its release until the 10-K)
for q, fy in (("Q4 FY18", 2018), ("Q4 FY19", 2019), ("Q4 FY20", 2020), ("Q4 FY21", 2021)):
    path, sc = R[q], RS[q]
    g = lambda lab, s=sc: row(path, lab, 4, after="Statements of Income", scale=s)
    d = {k: g(lab) for k, lab in (("sales", "Total revenue"), ("gp", "Gross profit"), ("op", "Operating income"),
                                  ("pre", "Income before income taxes"), ("tax", TAX_L), ("sh", SHARES_L))}
    d["eps"] = g(EPS_L, s=1.0)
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
                          tax_note=f"FY{fy % 100:02d} provision for (benefit from) income taxes ${d['tax'][1][2] / 1000:,.1f}M / pre-tax ${d['pre'][1][2] / 1000:,.1f}M",
                          rows=[d[k][0] for k in ("sales", "gp", "op", "pre", "tax", "eps", "sh")])
    if fy in IS:     # each Q4 release's year equals the 10-K that follows
        assert IS[fy][fy]["rev"] == s and FIVE[fy][fy]["eps"] == eps and IS[fy][fy]["sh"] == d["sh"][1][2], (fy, "the Q4 release's year differs")
        assert IS[fy][fy]["oi"] == d["op"][1][2] and IS[fy][fy]["pre"] == d["pre"][1][2] and IS[fy][fy]["tax"] == d["tax"][1][2], fy
    else:            # FY2021: the year's prior column equals the FY2020 10-K
        assert d["sales"][1][3] == IS[2020][2020]["rev"] and d["eps"][1][3] == FIVE[2020][2020]["eps"]

# ── the name change: Adobe Inc. from the 8-K of 2018-10-09 (counted from 2018-10-10) ─────────────────────────────────────────────────
NAME_Q = quote(O["AD100"], "On October 8, 2018, Adobe Systems Incorporated (the “Company”) filed with the Secretary of State of the State of "
                           "Delaware an amendment to the Company’s Restated Certificate of Incorporation to change the legal name of the "
                           "Company from Adobe Systems Incorporated to Adobe Inc.")
COMPANY_NAMES = [dict(published=OTHER["AD100"][1], source="AD100", company="Adobe Inc.", quote=NAME_Q,
                      symbol_note="the symbol stays ADBE on the NASDAQ Global Select Market (the FY2018 10-K's listing sentence)")]

# ── guides ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
GUIDES = []
SALES = {q: REL_DATA[q]["sales"] for q in QUARTERS}
POSTED2 = ("Earnings documents, including Adobe management’s prepared conference call remarks with slides, financial targets and an "
           "investor datasheet are posted to Adobe’s investor relations website in advance of the conference call for reference.")
for q in ("Q1 FY18", "Q2 FY18", "Q3 FY18"):      # the 2018 releases file no target (the 2014-2017 reading)
    sid, acc, pub, day, acc_t, bmo = REL[q]
    quote(R[q], POSTED2)
    nq = f"Q{int(q[1]) + 1} FY18"
    GUIDES.append(dict(fy=2018, published=pub, source=sid, doc=f"{q} release", quarter=nq, outlook_elsewhere=POSTED2,
                       note=f"the release files no target: the {nq} targets are on the company's website, not in a filing, so they give no "
                            "field (the V 'outlook_elsewhere' reading)"))


def billions(path, label_re):
    """A target row ('Adobe total Q1 fiscal year 2019 revenue | ~$2.540 billion', 'Total revenue | Approximately $3.175 billion'):
    the row string and its figure in $ millions."""
    hits = [ln for ln in lines(path) if re.match(label_re, ln)]
    assert hits, (path, label_re)
    m = re.search(r"\| (?:~|Approximately )\$(\d+\.\d+) billion\d?$", hits[0])
    assert m, hits[0]
    note(path, hits[0])
    return hits[0], round(float(m.group(1)) * 1000, 1)


def eps_point(path, after):
    """The 'Earnings per share | GAAP: ~$5.54 | Non-GAAP: ~$7.75' row after a heading (or the Q1 FY19 update's 'GAAP EPS | ~$5.59' and
    'Non-GAAP EPS | ~$7.80' rows): (row, GAAP figure, non-GAAP text)."""
    ls = lines(path)
    i0 = next(i for i, ln in enumerate(ls) if after in ln)
    ln = next(x for x in ls[i0:i0 + 20] if x.startswith("Earnings per share") or x.startswith("GAAP EPS | "))
    note(path, ln)
    if ln.startswith("GAAP EPS | "):
        m = re.match(r"^GAAP EPS \| ~\$(\d+\.\d+)$", ln)
        ng = next(x for x in ls[i0:i0 + 20] if x.startswith("Non-GAAP EPS | "))
        note(path, ng)
        assert m and re.match(r"^Non-GAAP EPS \| ~\$\d+\.\d+$", ng), (ln, ng)
        return ln, float(m.group(1)), ng
    m = re.match(r"^Earnings per share\d? \| GAAP: ~\$(\d+\.\d+) \| (Non-GAAP: ~\$\d+\.\d+)$", ln)
    assert m, ln
    return ln, float(m.group(1)), m.group(2)


def recon_row(path, heading, value):
    """The reconciliation table's 'GAAP diluted net income per share' row under a heading, checked against the target."""
    ls = lines(path)
    i0 = max(i for i, ln in enumerate(ls[:-1]) if ln.strip() == heading and ls[i + 1].startswith("Diluted net income per share"))
    ln = next(x for x in ls[i0:i0 + 5] if x.startswith("GAAP diluted net income per share | "))
    assert num(ln.split(" | ")[1]) == value, (path, heading, ln)
    note(path, ln)
    return ln


FY_REV = {}       # the last full year's revenue for each guided fiscal year, from the Q4 release that first prints it ($ millions)
for q, fy in (("Q4 FY18", 2019), ("Q4 FY19", 2020), ("Q4 FY20", 2021), ("Q4 FY21", 2022)):
    FY_REV[fy] = (next(p for p in PRINTS if p["quarter"] == q)["fy_actual"]["revenue_usd_b"] * 1000, REL[q][0])
QUARTER_T = {  # release: (next quarter, the target row's label pattern, the year-ago quarter)
    "Q4 FY18": ("Q1 FY19", r"^Adobe total Q1 fiscal year 2019 revenue \|", "Q1 FY18"),
    "Q1 FY19": ("Q2 FY19", r"^Adobe total Q2 fiscal year 2019 revenue \|", "Q2 FY18"),
    "Q2 FY19": ("Q3 FY19", r"^Adobe total Q3 fiscal year 2019 revenue \|", "Q3 FY18"),
    "Q3 FY19": ("Q4 FY19", r"^Adobe total Q4 fiscal year 2019 revenue \|", "Q4 FY18"),
    "Q4 FY19": ("Q1 FY20", r"^Adobe Q1 fiscal year 2020 revenue \|", "Q1 FY19"),
    "Q1 FY20": ("Q2 FY20", r"^Total revenue \| Approximately", "Q2 FY19"),
    "Q2 FY20": ("Q3 FY20", r"^Total revenue \| Approximately", "Q3 FY19"),
    "Q3 FY20": ("Q4 FY20", r"^Total revenue \| ~", "Q4 FY19"),
    "Q4 FY20": ("Q1 FY21", r"^Total revenue \| ~\$3", "Q1 FY20"),
    "Q1 FY21": ("Q2 FY21", r"^Total revenue \| ~\$3", "Q2 FY20"),
    "Q2 FY21": ("Q3 FY21", r"^Total revenue \| ~", "Q3 FY20"),
    "Q3 FY21": ("Q4 FY21", r"^Total revenue \| ~", "Q4 FY20"),
    "Q4 FY21": ("Q1 FY22", r"^Total revenue \| ~\$4", "Q1 FY21"),
}
QUARTER_HEAD = {"Q4 FY18": "Adobe Provides First Quarter Fiscal Year 2019 Financial Targets",
                "Q1 FY19": "Adobe Provides Second Quarter Fiscal Year 2019 Financial Targets",
                "Q2 FY19": "Adobe Provides Third Quarter Fiscal Year 2019 Financial Targets",
                "Q3 FY19": "Adobe Provides Fourth Quarter Fiscal Year 2019 Financial Targets",
                "Q4 FY19": "The following table summarizes Adobe’s first quarter fiscal year 2020 targets.",
                "Q1 FY20": "The following table summarizes Adobe’s second quarter fiscal year 2020 targets.",
                "Q2 FY20": "The following table summarizes Adobe’s third quarter fiscal year 2020 targets.",
                "Q3 FY20": "The following table summarizes Adobe’s fourth quarter fiscal year 2020 targets.",
                "Q4 FY20": "The table below summarizes Adobe’s first quarter fiscal year 2021 targets, which factor in the following:",
                "Q1 FY21": "The following table summarizes Adobe’s second quarter fiscal year 2021 targets:",
                "Q2 FY21": "The following table summarizes Adobe’s third quarter fiscal year 2021 targets:",
                "Q3 FY21": "The following table summarizes Adobe’s fourth quarter fiscal year 2021 targets:",
                "Q4 FY21": "The following table summarizes Adobe’s first quarter fiscal year 2022 targets:"}
ANNUAL = {  # release: (fiscal year, the annual table's heading, the revenue row pattern, the reconciliation heading)
    "Q4 FY18": (2019, "The following table and subsequent commentary summarizes Adobe’s annual fiscal year 2019 targets:",
                r"^Adobe total fiscal year 2019 revenue \|", "Fiscal Year 2019"),
    "Q1 FY19": (2019, "Adobe Updates Fiscal Year 2019 Financial Targets Based on ASC 606",
                r"^Adobe total fiscal year 2019 revenue \|", "Fiscal Year 2019"),
    "Q4 FY19": (2020, "The following table summarizes Adobe’s fiscal year 2020 targets.", r"^Adobe fiscal year 2020 revenue \|", "Fiscal Year 2020"),
    "Q4 FY20": (2021, "The following table summarizes Adobe’s fiscal year 2021 targets:", r"^Total revenue \| ~\$15\.15", "Fiscal Year 2021"),
    "Q1 FY21": (2021, "The following table summarizes Adobe’s updated fiscal year 2021 targets:", r"^Total revenue \| ~\$15\.45",
                "Fiscal Year 2021"),
    "Q4 FY21": (2022, "The following table summarizes Adobe’s fiscal year 2022 targets:", r"^Total revenue \| ~\$17\.90", "Fiscal Year 2022"),
}
NOTES = {
    "Q4 FY18": [quote(R["Q4 FY18"], "The financial targets Adobe is providing today remain based on ASC 605 as the Company integrates its "
                                    "acquisition of Marketo into its financial systems."),
                quote(R["Q4 FY18"], "Adobe provided preliminary fiscal year 2019 financial targets at its Financial Analyst Meeting on Oct. 15, "
                                    "2018, before it had closed its acquisition of Marketo."),
                quote(R["Q4 FY18"], "During fiscal year 2019, after the first quarter Adobe expects revenue in each quarter to grow by "
                                    "approximately the same year-over- year growth percentage implied in its targeted revenue for the year.")],
    "Q1 FY19": [quote(R["Q1 FY19"], "The company is today updating these targets to be based on ASC 606, and to reflect first quarter reported "
                                    "results."),
                quote(R["Q1 FY19"], "Adobe anticipates Q3 FY2019 and Q4 FY2019 year-over-year revenue growth rates to be similar to the "
                                    "growth rate implied in its Q2 FY2019 revenue target.")],
    "Q1 FY20": [quote(R["Q1 FY20"], "Adobe today is providing second quarter financial targets that factor the expected impact of the global "
                                    "uncertainty caused by the COVID-19 situation based on the latest data and information available.")],
    "Q2 FY20": [quote(R["Q2 FY20"], "Adobe today is providing third quarter financial targets factoring current macroeconomic conditions, "
                                    "continued impacts of the pandemic, typical Q3 summer seasonality and its updated strategy for Advertising "
                                    "Cloud.")],
    "Q4 FY20": [quote(R["Q4 FY20"], "The impacts of a 53-week fiscal year, with an additional week in Q1 expected to contribute approximately "
                                    "$240 million of total Adobe revenue and approximately $25 million of net new Digital Media ARR in the "
                                    "quarter."),
                quote(R["Q4 FY20"], "The financial impacts of the Workfront acquisition, which closed on Dec. 7 and is expected to contribute "
                                    "approximately $25 million to Adobe’s revenue during the first quarter, following estimated purchase "
                                    "accounting adjustments; and")],
    "Q4 FY21": [quote(R["Q4 FY21"], "1Additional week in the first quarter of fiscal year 2021 contributed approximately $267 million of total "
                                    "Adobe revenue.")],
}
WITHDRAW = quote(R["Q2 FY20"], "In light of the macroeconomic environment and the strategic shifts for Advertising Cloud, Adobe is withdrawing "
                               "the annual fiscal 2020 targets provided in December 2019.")
for q in QUARTER_T:
    sid, acc, pub, day, acc_t, bmo = REL[q]
    nq, lab, ya_q = QUARTER_T[q]
    path = R[q]
    quote(path, QUARTER_HEAD[q])
    ls = lines(path)
    i0 = next(i for i, ln in enumerate(ls) if QUARTER_HEAD[q] in ln)
    tr = next(ln for ln in ls[i0:i0 + 12] if re.match(lab, ln))
    assert ls.index(tr) > i0
    _s, lvl = billions(path, re.escape(tr))
    qe_s, qe, _ng = eps_point(path, QUARTER_HEAD[q])
    prior = SALES[ya_q]
    gfy = 2000 + int(nq[-2:])
    g = dict(fy=gfy, published=pub, source=sid, doc=f"{q} release", quarter=nq, level_stated=True, level_m=[lvl, lvl], prior_label=ya_q,
             prior_sales_m=round(prior[1][0] / 1000, 3), prior_source=REL_ID[ya_q], prior_row=prior[0],
             yoy_pct=[r1((lvl / (prior[1][0] / 1000) - 1) * 100)] * 2, quote=tr, display=qe_s)
    if q in ANNUAL:
        afy, head, rlab, rhead = ANNUAL[q]
        assert afy == gfy
        quote(path, head)
        j0 = next(i for i, ln in enumerate(ls) if head in ln)
        rr = next(ln for ln in ls[j0:j0 + 6] if re.match(rlab, ln))
        _r, rev_m = billions(path, re.escape(rr))
        ee_s, ee, ee_ng = eps_point(path, head)
        erow = recon_row(path, rhead, ee)
        base_m, base_src = FY_REV[afy]
        gpct = r1((rev_m / base_m - 1) * 100)
        g.update(rev_guide_pct=[gpct, gpct], rev_quote=rr, eps_guide=[ee, ee], eps_quote=ee_s, eps_row=erow, eps_non_gaap=ee_ng,
                 eps_guide_note="GAAP diluted EPS, a point ('~'), as published"
                                + ("; on ASC 605 (the release's words), the year's prints on ASC 606" if q == "Q4 FY18" else "")
                                + ("; updated to ASC 606" if q == "Q1 FY19" else ""))
        g["rev_note"] = f"FY{afy} revenue ~${rev_m / 1000:.3f} billion is {gpct:+.1f}% on FY{afy - 1}'s ${base_m / 1000:.3f}B ({base_src})"
    if q == "Q2 FY20":
        g.update(withdrawn=True, withdrawn_quote=WITHDRAW)
    ns = NOTES.get(q, [])
    g["note"] = ("; ".join(f"'{n}'" for n in ns) + (": " if ns else "")
                 + {"Q4 FY18": "the FY2019 targets on ASC 605 as published; the October 15, 2018 meeting's preliminary targets were not filed; "
                               "the quarterly growth words give no field (numbers only)",
                    "Q1 FY19": "the FY2019 targets on ASC 606 as published; the words on Q3 and Q4 growth give no field (numbers only)",
                    "Q1 FY20": "the Q2 FY20 targets factor in COVID-19 as published; the FY2020 targets are neither restated nor withdrawn here",
                    "Q2 FY20": "the FY2020 targets are withdrawn from this release (every earlier FY2020 field void); the Q3 FY20 target stands",
                    "Q4 FY20": "the Q1 FY21 target includes Workfront (closed 2020-12-07) and the 14-week quarter, as published",
                    "Q4 FY21": "the Q1 FY22 target is against the 14-week Q1 FY21, as published",
                    }.get(q, "the quarter's target as published")
                 + (f"; {g['rev_note']} (the segment bridge only)" if g.get("rev_note") else ""))
    g.pop("rev_note", None)
    GUIDES.append(g)
for g in GUIDES:
    assert START <= g["published"] <= CUT
assert [g["eps_guide"][0] for g in GUIDES if g.get("eps_guide")] == [5.54, 5.59, 7.40, 8.57, 9.13, 10.25]

POLICY = ("From the Q4 FY18 release (2018-12-14) Adobe's earnings releases file their targets again: the next quarter's revenue (a point, "
          "BASE against the year-ago quarter) and, in the Q4 releases and the Q1 FY19 and Q1 FY21 updates, the fiscal year's GAAP EPS (a "
          "point) and revenue (the segment bridge only); the Q1-Q3 FY18 releases file none (the 2014-2017 reading), and the Q2 FY20 release "
          "withdraws the FY2020 targets ('withdrawn': every earlier field of the year void, the last full year's EPS standing).")

# ── assemble: the base sheet unchanged, the new facts appended ───────────────────────────────────────────────────────────────────────
for sid in SRC:
    SRC[sid].setdefault("supports", "")
for fy in TENK:
    SRC[KID[fy]]["supports"] = (f"the fiscal {fy} history vintage (five-year data {fy - 4}-{fy}, statements {fy - 2}-{fy}), segments, the "
                                "Item 1, competition, listing, dividend, cloud and theme sentences"
                                + ("; the one-off tests of 2018-2020 (the reconciliation of the provision for income taxes)" if fy == 2020 else ""))
for q, (sid, *_r) in REL.items():
    SRC[sid]["supports"] = (f"the {q} statement of income and balance sheet"
                            + ("; no target filed" if q in ("Q1 FY18", "Q2 FY18", "Q3 FY18")
                               else "; the next quarter's targets" + ("; the fiscal year's targets" if q in ANNUAL else "")
                               + ("; the withdrawal of the FY2020 targets" if q == "Q2 FY20" else "")))
F = copy.deepcopy(BASE)
F["_doc"] = BASE["_doc"] + (" Extended to 2021 by retro/generators/adbe/gen_adbe_1821.py (retro/README.md, 'ADBE 2018-2021'; a full-data "
                            "batch: www.sec.gov and data.sec.gov served a generic client name on 2026-12-02); every earlier fact unchanged.")
F["sources"].update(SRC)
F["fiscal_calendar"]["fy_ends"] = FY_ENDS
F["fiscal_calendar"]["fy_end_sources"] = FY_END_SRC
F["history_vintages"] += V
F["prints"] += PRINTS
F["guides"] += GUIDES
F["company_names"] = BASE["company_names"] + COMPANY_NAMES
F["one_off_tests"].update({str(k): v for k, v in sorted(ONE_OFF.items())})
F["guidance_policy_2018"] = POLICY
for k in ("listing", "price_basis", "splits", "rule_t", "dividends", "events", "distributions", "ticker", "guidance_policy",
          "guidance_policy_2014"):
    assert F.get(k) == BASE0.get(k), k
assert BASE0["company_names"] == []
for k in ("history_vintages", "prints", "guides"):
    assert F[k][:len(BASE0[k])] == BASE0[k], k
assert all(F["sources"][k] == v for k, v in BASE0["sources"].items())
assert all(F["one_off_tests"][k] == v for k, v in BASE0["one_off_tests"].items())
assert all(F["fiscal_calendar"]["fy_ends"][k] == v for k, v in BASE0["fiscal_calendar"]["fy_ends"].items())
assert {k: v for k, v in F["fiscal_calendar"].items() if k not in ("fy_ends", "fy_end_sources")} == \
       {k: v for k, v in BASE0["fiscal_calendar"].items() if k not in ("fy_ends", "fy_end_sources")}
assert all(x["published"] >= START for k in ("history_vintages", "prints", "guides") for x in F[k][len(BASE0[k]):])
out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(DIR, "checklist_adbe_1821.json"), "w", encoding="utf-8") as fh:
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
          p["eps_q"], p.get("fy_actual", {}).get("eps_normalized"))
for v in V:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["prev_fy_op_margin"], v["diluted_shares_m"])
for g in GUIDES:
    print(g["published"], g["doc"], g.get("quarter"), g.get("yoy_pct"), g.get("eps_guide"), g.get("rev_guide_pct"), g.get("withdrawn", ""))
for y, o in sorted(ONE_OFF.items()):
    print(y, o)
