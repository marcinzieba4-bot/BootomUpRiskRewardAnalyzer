#!/usr/bin/env python3
"""
Extend retro/facts/ADBE.json with 2010-2013 (the facts public from 2010-01-01 to 2013-12-31) from Adobe Systems Incorporated's own
filings (CIK 796343).

The 2008-2009 sheet (gen_adbe.py) is the base: every earlier source, vintage, print, guide, split, one-off test and the rule-T block are
asserted unchanged, and this script only appends (the fiscal calendar gains the year ends of FY2009-FY2013, the earlier ends asserted
unchanged). As in gen_adbe.py, every raw figure is read from its labelled row of a named table in its own filing (the row string is kept
in the fact and written to the verbatim checklist), every rate, margin and gap is computed here, never typed, every identity a statement
carries is asserted, and every quoted sentence is asserted word for word in its own filing. Only filings accepted on or before 2013-12-31
are read (the FY2013 10-K, accepted 2014-01-21, is not). The downloads (keep them outside the repo, e.g. in the session scratchpad):

    python3 retro/tools/edgar.py index 796343 DIR
    python3 retro/tools/edgar.py fetch 796343 DIR --from 2006-09-01 --to 2013-12-31 --forms 8-K 10-K 10-Q 10-K/A 8-K/A
    python3 retro/tools/edgar.py fetch 796343 DIR --from 1997-01-01 --to 2006-09-01 --forms 10-K 10-K405 10-K/A
    python3 -I retro/generators/adbe/gen_adbe.py DIR --check       # the 2008-2009 sheet, the base (byte for byte)
    python3 -I retro/generators/adbe/gen_adbe_1013.py DIR          # appends to retro/facts/ADBE.json; DIR/checklist_adbe_1013.json
    python3 -I retro/generators/adbe/gen_adbe_1013.py DIR --check  # compares with the committed sheet instead of writing it
    python3 -I retro/tools/verbatim.py DIR/checklist_adbe_1013.json

Run with python3 -I: the filings are untrusted input and are only read as text. The later ranges (2014-2017 and on) extend this sheet with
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
CUT = "2013-12-31"

with open(OUT, encoding="utf-8") as fh:
    BASE = json.load(fh)
if CHECK:      # the committed sheet already holds this range: the base is its 2008-2009 part
    BASE = copy.deepcopy(BASE)
    BASE["sources"] = {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= 30}
    for k in ("history_vintages", "prints", "guides"):
        BASE[k] = [x for x in BASE[k] if x["published"] < "2010-01-01"]
    BASE["fiscal_calendar"]["fy_ends"] = {y: e for y, e in BASE["fiscal_calendar"]["fy_ends"].items() if int(y) <= 2008}
    BASE["fiscal_calendar"]["fy_end_sources"] = {y: e for y, e in BASE["fiscal_calendar"]["fy_end_sources"].items() if int(y) <= 2008}
    BASE["one_off_tests"] = {y: v for y, v in BASE["one_off_tests"].items() if int(y) <= 2009}
    BASE.pop("guidance_policy", None)
    BASE["_doc"] = BASE["_doc"].split(" Extended to 2013")[0]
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
    2009: ("AD31", "0000796343-10-000003", "10-K__form_10k.rows.txt", "2010-01-22", "accepted 2010-01-22 12:14 ET (during the session)"),
    2010: ("AD32", "0000796343-11-000003", "10-K__form_10k.rows.txt", "2011-01-27", "accepted 2011-01-27 13:14 ET (during the session)"),
    2011: ("AD33", "0000796343-12-000003", "10-K__adbe10kfy11.rows.txt", "2012-01-27",
           "accepted 2012-01-26 16:10 ET (after the close); public before the open of 2012-01-27"),
    2012: ("AD34", "0000796343-13-000008", "10-K__adbe10kfy12.rows.txt", "2013-01-23",
           "accepted 2013-01-22 17:31 ET (after the close); public before the open of 2013-01-23"),
}
REL = {  # quarter: (id, accession, published, release day, acceptance ET)
    "Q1 FY10": ("AD35", "0001104659-10-015874", "2010-03-24", "March 23", "2010-03-23 16:16"),
    "Q2 FY10": ("AD36", "0001104659-10-034962", "2010-06-23", "June 22", "2010-06-22 16:15"),
    "Q3 FY10": ("AD37", "0001104659-10-049315", "2010-09-22", "September 21", "2010-09-21 16:16"),
    "Q4 FY10": ("AD38", "0001104659-10-063553", "2010-12-21", "December 20", "2010-12-20 16:19"),
    "Q1 FY11": ("AD39", "0001104659-11-015778", "2011-03-23", "March 22", "2011-03-22 16:10"),
    "Q2 FY11": ("AD40", "0001104659-11-035822", "2011-06-22", "June 21", "2011-06-21 16:15"),
    "Q3 FY11": ("AD41", "0001104659-11-052536", "2011-09-21", "September 20", "2011-09-20 16:16"),
    "Q4 FY11": ("AD42", "0001104659-11-069679", "2011-12-16", "December 15", "2011-12-15 16:16"),
    "Q1 FY12": ("AD43", "0001104659-12-019204", "2012-03-20", "March 19", "2012-03-19 16:14"),
    "Q2 FY12": ("AD44", "0000796343-12-000016", "2012-06-20", "June 19", "2012-06-19 16:08"),
    "Q3 FY12": ("AD45", "0000796343-12-000026", "2012-09-20", "September 19", "2012-09-19 16:11"),
    "Q4 FY12": ("AD46", "0000796343-12-000033", "2012-12-14", "December 13", "2012-12-13 16:06"),
    "Q1 FY13": ("AD47", "0000796343-13-000030", "2013-03-20", "March 19", "2013-03-19 16:02"),
    "Q2 FY13": ("AD48", "0000796343-13-000040", "2013-06-19", "June 18", "2013-06-18 16:07"),
    "Q3 FY13": ("AD49", "0000796343-13-000053", "2013-09-18", "September 17", "2013-09-17 16:06"),
    "Q4 FY13": ("AD50", "0000796343-13-000061", "2013-12-13", "December 12", "2013-12-12 16:07"),
}
BASE_REL = {"Q1 FY09": ("AD25", "0001104659-09-018259"), "Q2 FY09": ("AD26", "0001104659-09-038372"),
            "Q3 FY09": ("AD27", "0001104659-09-054609"), "Q4 FY09": ("AD28", "0001104659-09-070085")}
UPDATE_8K = ("AD51", "0001104659-11-062200", "2011-11-09", "2011-11-08 17:03")   # the business update and the restructuring (a guide)
OTHER = {  # 8-Ks read that add no number (text only): accession, published, acceptance ET, title, supports
    "AD52": ("0001104659-10-002956", "2010-01-26", "2010-01-26 16:30",
             "Adobe 8-K (Items 8.01, 9.01), 2010-01-26: the issuance of $1.5 billion of notes",
             "$600 million of 3.250% Notes due 2015 and $900 million of 4.750% Notes due 2020 (in the balance sheets from Q1 FY10, as published)"),
    "AD53": ("0001104659-12-016289", "2012-03-08", "2012-03-07 17:10",
             "Adobe 8-K (Items 1.01, 1.02, 2.03, 9.01), 2012-03-07: the five-year $1.0 billion revolving credit agreement",
             "the credit agreement dated March 2, 2012 (text only)"),
    "AD54": ("0001104659-12-025271", "2012-04-13", "2012-04-13 16:10",
             "Adobe 8-K (Items 5.02, 5.07, 8.01, 9.01), 2012-04-13: the annual meeting and the $2.0 billion repurchase program",
             "the repurchase authority of up to $2.0 billion through the end of fiscal 2015 (capital return text only)"),
}
SRC = {}
for fy, (sid, acc, pat, pub, filed) in TENK.items():
    SRC[sid] = dict(published=pub, filed=filed, title=f"Adobe Systems 10-K for fiscal {fy}", url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt")
for q, (sid, acc, pub, day, acc_t) in REL.items():
    SRC[sid] = dict(published=pub, filed=f"accepted {acc_t} ET (after the close); public before the open of {pub}",
                    title=f"Adobe {q} earnings release (8-K exhibit 99.1)", url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt")
sid, acc, pub, acc_t = UPDATE_8K
SRC[sid] = dict(published=pub, filed=f"accepted {acc_t} ET (after the close); public before the open of {pub}",
                title="Adobe 8-K (Items 2.05, 8.01, 9.01), 2011-11-08: the fourth-quarter business update and the restructuring, exhibits 99.1 and 99.2",
                url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt",
                supports="the reaffirmed Q4 FY11 revenue target range and the FY2012 revenue growth words (a guide)")
for sid, (acc, pub, acc_t, title, sup) in OTHER.items():
    SRC[sid] = dict(published=pub, filed=(f"accepted {acc_t} ET (after the close); public before the open of {pub}" if acc_t[11:] >= "16:00"
                                          else f"accepted {acc_t} ET (during the session)"), title=title,
                    url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt", supports=sup)
for s in SRC.values():
    assert s["published"] <= CUT
K = {fy: doc(acc, "tenk", pat) for fy, (sid, acc, pat, pub, filed) in TENK.items()}
R = {q: doc(acc, "eightk", "EX-99.1__*.rows.txt") for q, (sid, acc, pub, day, a) in REL.items()}
R.update({q: doc(acc, "eightk", "EX-99.1__*.rows.txt") for q, (sid, acc) in BASE_REL.items()})
U1 = doc(UPDATE_8K[1], "eightk", "EX-99.1__*.rows.txt")
U2 = doc(UPDATE_8K[1], "eightk", "EX-99.2__*.rows.txt")
O = {sid: doc(acc, "eightk", "8-K__*.rows.txt") for sid, (acc, *_r) in OTHER.items()}
KID = {fy: TENK[fy][0] for fy in TENK}
KID.update({2008: "AD12"})

# ── the fiscal calendar: each new year's end as its own statement header prints it ──────────────────────────────────────────────────
# each from the filing that first prints it: the Q4 release (its statements' column header), public before the 10-K (the firewall's
# two-week shift of an end sourced from the later 10-K moved a model dated between the two: the end was public from the release)
NEW_ENDS = {2009: ("2009-11-27", R["Q4 FY09"], "AD28"), 2010: ("2010-12-03", R["Q4 FY10"], "AD38"), 2011: ("2011-12-02", R["Q4 FY11"], "AD42"),
            2012: ("2012-11-30", R["Q4 FY12"], "AD46"), 2013: ("2013-11-29", R["Q4 FY13"], "AD50")}
FY_ENDS, FY_END_SRC = dict(BASE["fiscal_calendar"]["fy_ends"]), dict(BASE["fiscal_calendar"]["fy_end_sources"])
for fy, (iso, path, sid) in NEW_ENDS.items():
    assert long_date(iso) in text(path), (fy, iso)
    note(path, long_date(iso))
    FY_ENDS[str(fy)], FY_END_SRC[str(fy)] = iso, sid

# ── the 10-Ks: five-year selected data, statements of income, one-off items, segments, cash flow ──────────────────────────────────────
FIVE = {}


def five_year(fy):
    path = K[fy]
    years = list(range(fy, fy - 5, -1))
    rev_s, rev = row(path, "Revenue", 5, after="SELECTED FINANCIAL DATA")
    eps_s, eps = row(path, "Diluted", 5, after="SELECTED FINANCIAL DATA")
    out = {y: dict(eps=eps[i], revenue_k=rev[i], rows=[rev_s, eps_s]) for i, y in enumerate(years)}
    if fy >= 2011:      # from the FY2011 10-K the selected data print diluted shares too
        sh_s, sh = row(path, "Shares used to compute diluted net income per share", 5, after="SELECTED FINANCIAL DATA")
        for i, y in enumerate(years):
            out[y]["shares_k"] = sh[i]
            out[y]["rows"].append(sh_s)
    FIVE[fy] = out
    return out


for fy in TENK:
    five_year(fy)
# the five-year data agree across filings (no restatement in the range) and with the base sheet's years
for a, b in ((2009, 2010), (2010, 2011), (2011, 2012)):
    for y in set(FIVE[a]) & set(FIVE[b]):
        assert FIVE[a][y]["eps"] == FIVE[b][y]["eps"] and FIVE[a][y]["revenue_k"] == FIVE[b][y]["revenue_k"], (a, b, y)
V08 = BASE["history_vintages"][-1]
for y in range(2005, 2009):
    assert FIVE[2009][y]["eps"] == V08["eps_normalized"][str(y)], (y, "the FY2009 10-K's EPS differs from the FY2008 vintage")
    assert round(FIVE[2009][y]["revenue_k"] / 1e6, 6) == V08["revenue_usd_b"][str(y)], y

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
    blk = ls[hits[-1] - 12:hits[-1] + 30]

    def g(labs, required=True):
        for ln in blk:
            if ln.split(" | ")[0].rstrip(". ") in labs and cells(ln, 3):
                note(path, ln)
                return ln, cells(ln, 3)
        assert not required, (fy, labs)
        return None, [0.0, 0.0, 0.0]
    get = {"rev": g(("Total revenue",)), "cost": g(("Total cost of revenue",)), "gp": g(("Gross profit",)),
           "rd": g(("Research and development",)), "ms": g(("Sales and marketing",)), "ga": g(("General and administrative",)),
           "rs": g(("Restructuring charges", "Restructuring and other related charges",
                    "Restructuring and other related charges (credits)")),
           "oi": g(("Operating income",)), "inv": g(("Investment gains (losses), net",)),
           "pre": g(("Income before income taxes",)), "tax": g(("Provision for income taxes",)), "ni": g(("Net income",)),
           "sh": g(("Shares used in computing diluted income per share", "Shares used to compute diluted income per share",
                    "Shares used to compute diluted net income per share"))}
    out = {}
    for i, y in enumerate((fy, fy - 1, fy - 2)):
        assert abs(get["rev"][1][i] - get["cost"][1][i] - get["gp"][1][i]) < 1.5, (fy, y, "gross profit")
        assert get["rev"][1][i] == FIVE[fy][y]["revenue_k"], (fy, y, "statement revenue against the five-year data")
        out[y] = {k: get[k][1][i] for k in get}
    out["rows"] = [get[k][0] for k in ("rev", "gp", "rd", "ms", "ga", "oi", "pre", "tax", "sh")]
    IS[fy] = out
    return out


for fy in TENK:
    income_statement(fy)
for fy in (2011, 2012):     # the selected data's diluted shares equal the statements' where both print a year
    for y in (fy, fy - 1, fy - 2):
        assert FIVE[fy][y]["shares_k"] == IS[fy][y]["sh"], (fy, y)

# ── one-off tests (the AAPL FY2002 test and its mirror) on the items each year's statement lists (restructuring, investment gains and
# losses), with the release's listed tax items (the resolutions of income tax audits) against net income; FY2013 from its Q4 release ──
ONE_OFF = {}
for fy, years in ((2010, (2010,)), (2012, (2012, 2011))):
    for y in years:
        st = IS[fy][y]
        net = st["rs"] - st["inv"]                   # restructuring charges less investment gains (losses add)
        without = st["pre"] + net
        ONE_OFF[y] = dict(charges_k=max(st["rs"], 0) + max(-st["inv"], 0), gains_k=max(-st["rs"], 0) + max(st["inv"], 0),
                          pretax_k=st["pre"], net_income_k=st["ni"], source=KID[fy],
                          share_of_pretax_without_pct=r1(net / without * 100))
        assert abs(net) < 0.5 * without, (y, "a year near the one-off tests: decide it before building")


def rec_row(q, label, n=5):
    return row(R[q], label, n, after="Net income:")


_, tx10 = rec_row("Q4 FY10", "Resolution of an income tax audit")
ONE_OFF[2010]["tax_items_k"] = -tx10[3]
ONE_OFF[2010]["tax_note"] = "the Q4 FY10 release's 'Resolution of an income tax audit' (a one-time benefit) against net income"
assert tx10[3] < 0 and -tx10[3] < 0.5 * ONE_OFF[2010]["net_income_k"]
_, rs13 = rec_row("Q4 FY13", "Restructuring and other charges")
_, iv13 = rec_row("Q4 FY13", "Investment (gains) losses")
_, tx13 = rec_row("Q4 FY13", "Resolution of income tax examinations")
_, ni13 = rec_row("Q4 FY13", "GAAP net income")
ONE_OFF[2013] = dict(charges_k=rs13[3] + iv13[3] + tx13[3], gains_k=0.0, net_income_k=ni13[3], source="AD50",
                     share_of_net_income_pct=r1((rs13[3] + iv13[3] + tx13[3]) / ni13[3] * 100),
                     note="the Q4 FY13 release's reconciliation: restructuring and other charges, investment losses and the resolution of "
                          "income tax examinations against GAAP net income (the 10-K is after the range)")
assert ONE_OFF[2013]["charges_k"] < 0.5 * ni13[3]
for y in (2009,):    # FY2009 is in the base sheet (asserted there from the Q4 FY09 release); its statement items from the FY2010 10-K
    st = IS[2010][2009]
    net = st["rs"] - st["inv"]
    assert abs(net) < 0.5 * (st["pre"] + net)

SEG_HDR = {2009: "Creative Solutions | Knowledge Worker | Enterprise | Platform(1) | Print and Publishing | Omniture(2) | Total",
           2010: "Creative Solutions | Knowledge Worker | Enterprise | Omniture(1) | Platform(2) | Print and Publishing | Total",
           2011: "(in thousands) | Creative and InteractiveSolutions | Digital Media Solutions | KnowledgeWorker | Enterprise | Omniture | Print andPublishing | Total",
           2012: "Digital Media | Digital Marketing | Print and Publishing | Total"}
SEG_NAME = {"Platform(1)": "Platform", "Platform(2)": "Platform", "Omniture(1)": "Omniture", "Omniture(2)": "Omniture",
            "Creative and InteractiveSolutions": "Creative and Interactive Solutions", "KnowledgeWorker": "Knowledge Worker",
            "Print andPublishing": "Print and Publishing"}


def segments(fy):
    path = K[fy]
    ls = lines(path)
    i0 = next(i for i, ln in enumerate(ls) if ln == SEG_HDR[fy])
    note(path, SEG_HDR[fy])
    names = [SEG_NAME.get(n, n) for n in SEG_HDR[fy].split(" | ") if n != "(in thousands)"][:-1]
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
    assert abs(num(hits[2].split(" | ")[-1]) - tre[0]) <= 1, (fy, "treasury purchases: the equity statement against the cash flows")
    return cfo_s, cfo[0], cap_s, cap[0], (hits[2], [num(hits[2].split(" | ")[-1])])


# ── the 10-Ks' own words (the "why", the listing, the dividend, the cloud) ─────────────────────────────────────────────────────────────
WHY_OPEN = {fy: quote(K[fy], "Founded in 1982, Adobe Systems Incorporated is one of the largest and most diversified software companies in "
                             "the world.") for fy in TENK}
COMP = {fy: grab(K[fy], r"The markets for our products (and services )?are characterized by intense competition[^.]*\.") for fy in TENK}
RIVALS = {fy: grab(K[fy], r"These products compete with those from many companies, including Apple[^.]*\.") for fy in TENK}
LISTING = {fy: quote(K[fy], "Our common stock is traded on the NASDAQ Global Select Market under the symbol “ADBE.”") for fy in TENK}
DIV = {fy: quote(K[fy], f"We did not declare or pay any cash dividends on our common stock during fiscal {fy} or fiscal {fy - 1}.")
       for fy in TENK}
for fy in TENK:     # no 10-K of the range calls the business cyclical
    assert "cyclical" not in text(K[fy]).lower(), fy
CLOUD_Q = {  # the 10-Ks' own cloud words: Adobe's own delivery model (text only; read from CLOUD's live date, 2012-10-30)
    2011: quote(K[2011], "We offer some of our products via a Software-as-a-Service (“SaaS”) model (also known as a hosted model or "
                         "“cloud-based” model) as well as through term subscription and pay-per-use models."),
    2012: quote(K[2012], "We offer some of our products via a Software-as-a-Service (“SaaS”) model (also known as a hosted or “cloud-based” "
                         "model) as well as through term subscription and pay-per-use models."),
}
CLOUD_TREND = {fy: quote(K[fy], "software delivery transitioning from prior PC delivery models to cloud-based services.") for fy in (2011, 2012)}
BUSINESS = {2009: "creative, business, Web and mobile software (Creative Suite, Acrobat, Flash) and Omniture's online business optimization services",
            2010: "creative, business, Web and mobile software (Creative Suite, Acrobat, Flash) and Omniture's online business optimization services",
            2011: "Digital Media (Creative Suite, Acrobat), Digital Marketing (Omniture) and Print and Publishing software and services",
            2012: "Digital Media (Creative Cloud, Creative Suite, Acrobat), Digital Marketing and Print and Publishing software and services"}


def vintage(fy, prev, five_years, shares_years):
    """The ten fiscal years to fy: the five-year data of the fy 10-K, the years before carried from the previous vintage (the latest
    filing that reports them); diluted shares from the selected data where printed, else the statements, else carried."""
    sid, pub = KID[fy], TENK[fy][3]
    years = list(range(fy - 9, fy + 1))
    eps, eps_src, eps_pub, rev, rev_src, sh, sh_src = {}, {}, {}, {}, {}, {}, {}
    for y in years:
        k = str(y)
        if y in five_years:
            eps[k], eps_src[k], eps_pub[k] = FIVE[fy][y]["eps"], sid, pub
            rev[k], rev_src[k] = round(FIVE[fy][y]["revenue_k"] / 1e6, 6), sid
        else:
            eps[k], eps_src[k], eps_pub[k] = prev["eps_normalized"][k], prev["eps_sources"][k], prev["eps_published"][k]
            rev[k], rev_src[k] = prev["revenue_usd_b"][k], prev["revenue_sources"][k]
        if y in shares_years:
            v = FIVE[fy][y].get("shares_k", IS[fy].get(y, {}).get("sh"))
            sh[k], sh_src[k] = round(v / 1000, 3), sid
            if k in prev["diluted_shares_m"] and prev["shares_sources"][k] != sid:
                assert sh[k] == prev["diluted_shares_m"][k], (fy, y, "diluted shares differ from the earlier filing")
        else:
            sh[k], sh_src[k] = prev["diluted_shares_m"][k], prev["shares_sources"][k]
    st = IS[fy][fy]
    om = st["oi"] / st["rev"] * 100
    groups, seg_rows = segments(fy)
    cfo_s, cfo, cap_s, cap, tre = cash_flow(fy)
    prv = IS[fy][fy - 1]
    oo = [ONE_OFF[y] for y in years if y in ONE_OFF and "share_of_pretax_without_pct" in ONE_OFF[y]]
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
             cash_return_text=f"repurchases ${-tre[1][0] / 1e6:.2f}B in FY{fy % 100:02d} (purchases of treasury stock); no dividend",
             rows=dict(segments=seg_rows, cfo=cfo_s, capex=cap_s, treasury=tre[0], statement=IS[fy]["rows"],
                       five_year=sorted({r for y in five_years for r in FIVE[fy][y]["rows"]})),
             listing_quote=LISTING[fy],
             prev_fy_pretax_margin=r2(st["pre"] / st["rev"] * 100),
             prev_fy_pretax_margin_note=f"FY{fy % 100:02d} income before income taxes ${st['pre'] / 1000:,.1f}M / revenue ${st['rev'] / 1000:,.1f}M (FY{fy} 10-K)",
             tax_rate=round(st["tax"] / st["pre"], 3),
             tax_note=f"FY{fy % 100:02d} provision for income taxes ${st['tax'] / 1000:,.1f}M / pre-tax ${st['pre'] / 1000:,.1f}M (FY{fy} 10-K)",
             published_note=f"FY{fy} 10-K")
    if fy in CLOUD_Q:
        v["cloud_quote"] = CLOUD_Q[fy]
        v["cloud_trend_quote"] = CLOUD_TREND[fy]
    return v


V = []
prev = V08
for fy in TENK:
    shares_years = set(range(fy - 4, fy + 1)) if fy >= 2011 else {fy, fy - 1, fy - 2}
    v = vintage(fy, prev, set(range(fy - 4, fy + 1)), shares_years)
    V.append(v)
    prev = v

# ── prints: each earnings release's statement of income, balance sheet and the year-ago columns ──────────────────────────────────────
QUARTERS = list(BASE_REL) + list(REL)
REL_ID = {**{q: s for q, (s, a) in BASE_REL.items()}, **{q: REL[q][0] for q in REL}}
REL_DATA = {}
SHARES_L = ("Shares used in computing diluted net income per share", "Shares used to compute diluted net income per share",
            "Shares used to compute diluted net income (loss) per share", "Shares used in computing diluted net (loss) income per share")
EPS_L = ("Diluted net income per share", "Diluted net income (loss) per share", "Diluted net (loss) income per share")
DEBT_L = ("Debt", "Debt and non-current portion of capital lease obligation", "Debt and capital lease obligations")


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
    d["debt"] = row(path, DEBT_L, 2, after="Balance Sheets")
    # the quarter's end as the statement's column header prints it
    ls = lines(path)
    i = next(i for i, ln in enumerate(ls) if "Statements of Income" in ln)
    hdr = next(ln for ln in ls[i:i + 6] if re.match(r"^[A-Z][a-z]+ \d{1,2}, \d{4} \| ", ln))
    note(path, hdr)
    m, dd, y = re.match(r"^([A-Z][a-z]+) (\d{1,2}), (\d{4})", hdr).groups()
    d["period_end"] = f"{y}-{MONTH[m]:02d}-{int(dd):02d}"
    REL_DATA[q] = d
    return d


for q in QUARTERS:
    release(q)
for q, (sid, acc) in BASE_REL.items():     # the base sheet's FY09 prints agree with these readings
    p = next(p for p in BASE["prints"] if p["quarter"] == q)
    assert p["raw"]["sales_k"] == REL_DATA[q]["sales"][1][0] and p["period_end"] == REL_DATA[q]["period_end"], q
NEXT_MONTH = {1: "June", 2: "September", 3: "December", 4: "March"}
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
    assert d["eps"][1][1] == ya["eps"][1][0], (q, "the year-ago EPS column equals the year-ago release's")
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
assert REL_DATA["Q1 FY10"]["period_end"] == "2010-03-05"   # fiscal 2010 was a 53-week year: its first quarter had 14 weeks

# the Q4 prints' full years (each extends the history from its release until the 10-K)
YR_Q = {2010: "Adobe’s annual GAAP diluted earnings per share for fiscal 2010 were $1.47, compared to $0.73 in fiscal 2009.",
        2011: None, 2012: "Annual GAAP diluted earnings per share for fiscal 2012 were $1.66, and annual non-GAAP diluted earnings per share were $2.35.",
        2013: None}
for q, fy in (("Q4 FY10", 2010), ("Q4 FY11", 2011), ("Q4 FY12", 2012), ("Q4 FY13", 2013)):
    path = R[q]
    g = lambda lab: row(path, lab, 4, after="Statements of Income")
    d = {k: g(lab) for k, lab in (("sales", "Total revenue"), ("gp", "Gross profit"), ("op", "Operating income"),
                                  ("pre", "Income before income taxes"), ("tax", "Provision for income taxes"), ("eps", EPS_L),
                                  ("sh", SHARES_L))}
    s, s0 = d["sales"][1][2], d["sales"][1][3]
    p = next(x for x in PRINTS if x["quarter"] == q)
    eps = d["eps"][1][2]
    if YR_Q[fy]:
        quote(path, YR_Q[fy])
    words = f"('{YR_Q[fy]}')" if YR_Q[fy] else f"(the statement of income's year column: '{d['eps'][0]}')"
    p["fy_actual"] = dict(fy=fy, fy_label=f"FY{fy % 100:02d}", eps_normalized=eps, revenue_usd_b=round(s / 1e6, 6),
                          diluted_shares_m=round(d["sh"][1][2] / 1000, 3),
                          normalization_note=f"FY{fy % 100:02d} GAAP diluted EPS ${eps:.2f} from the {q} release {words}",
                          op_margin=r2(d["op"][1][2] / s * 100), op_margin_note=f"FY{fy % 100:02d} operating income ${d['op'][1][2] / 1000:,.1f}M / revenue ${s / 1000:,.1f}M ({q} release)",
                          pretax_margin=r2(d["pre"][1][2] / s * 100),
                          pretax_margin_note=f"FY{fy % 100:02d} income before income taxes ${d['pre'][1][2] / 1000:,.1f}M / revenue ${s / 1000:,.1f}M ({q} release)",
                          gross_margin=r2(d["gp"][1][2] / s * 100), sales_growth=r1(pct(s0, s)),
                          tax_rate=round(d["tax"][1][2] / d["pre"][1][2], 3),
                          tax_note=f"FY{fy % 100:02d} provision for income taxes ${d['tax'][1][2] / 1000:,.1f}M / pre-tax ${d['pre'][1][2] / 1000:,.1f}M",
                          rows=[d[k][0] for k in ("sales", "gp", "op", "pre", "tax", "eps", "sh")])
    if fy in IS:     # each Q4 release's year equals the 10-K that follows, where it is in the range
        assert IS[fy][fy]["rev"] == s and FIVE[fy][fy]["eps"] == eps and IS[fy][fy]["sh"] == d["sh"][1][2], (fy, "the Q4 release's year differs")
        assert IS[fy][fy]["oi"] == d["op"][1][2] and IS[fy][fy]["pre"] == d["pre"][1][2] and IS[fy][fy]["tax"] == d["tax"][1][2], fy
    if fy == 2013:   # the year's prior column equals the FY2012 10-K
        assert d["sales"][1][3] == IS[2012][2012]["rev"] and d["eps"][1][3] == FIVE[2012][2012]["eps"]

# ── guides ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
GUIDES = []
SALES = {q: REL_DATA[q]["sales"] for q in QUARTERS}


def guide(rel_q, fy, quarter, lo, hi, prior_q, q_quote, display, path=None, sid=None, pub=None, doc_label=None, **fy_fields):
    if path is None:
        sid, acc, pub, day, acc_t = REL[rel_q]
        path = R[rel_q]
    quote(path, q_quote)
    if display:
        quote(path, display)
    prior = SALES[prior_q]
    g = dict(fy=fy, published=pub, source=sid, doc=doc_label or f"{rel_q} release", quarter=quarter, level_stated=True, level_m=[lo, hi],
             prior_label=prior_q, prior_sales_m=round(prior[1][0] / 1000, 3), prior_source=REL_ID[prior_q], prior_row=prior[0],
             yoy_pct=[r1((x / (prior[1][0] / 1000) - 1) * 100) for x in (lo, hi)], quote=q_quote, display=display)
    for k, v in fy_fields.items():
        if k.endswith("_quote") or k == "eps_non_gaap":
            quote(path, v)
        g[k] = v
    GUIDES.append(g)
    return g


def elsewhere(rel_q, fy, quarter, words, note_text):
    """A release whose targets were posted on the company's website and not filed: no field (the V outlook_elsewhere reading)."""
    sid, acc, pub, day, acc_t = REL[rel_q]
    quote(R[rel_q], words)
    GUIDES.append(dict(fy=fy, published=pub, source=sid, doc=f"{rel_q} release", quarter=quarter, outlook_elsewhere=words, note=note_text))


def eps_row(q, label_after, lo, hi):
    """The reconciliation table's fiscal-year GAAP EPS row ('GAAP diluted net income per share'), asserted to equal the range quoted."""
    ls = lines(R[q])
    i0 = next(i for i, ln in enumerate(ls) if ln == label_after)     # the table's own heading line
    s = next(ln for ln in ls[i0:i0 + 6] if ln.startswith("GAAP diluted net income per share | "))
    note(R[q], s)
    v = [num(c) for c in s.split(" | ")[1:]]
    assert v[:2] == ([lo, hi] if hi is not None else [lo]), (q, v)
    return s


guide("Q1 FY10", 2010, "Q2 FY10", 875.0, 925.0, "Q2 FY09",
      "For the second quarter of fiscal 2010, Adobe is targeting revenue of $875 million to $925 million.",
      "These targets lead to a second quarter diluted earnings per share target range of $0.23 to $0.30 on a GAAP basis, and an earnings per share target range of $0.39 to $0.44 on a non-GAAP basis.")
guide("Q2 FY10", 2010, "Q3 FY10", 950.0, 1000.0, "Q3 FY09",
      "For the third quarter of fiscal 2010, Adobe is targeting revenue of $950 million to $1 billion.",
      "These targets lead to a third quarter diluted earnings per share target range of $0.32 to $0.37 on a GAAP basis, and an earnings per share target range of $0.46 to $0.50 on a non-GAAP basis.",
      note="'Adobe also announced its Board of Directors has granted authority for the Company to repurchase up to $1.6 billion in common stock through the end of fiscal 2012.' (Q2 FY10 release; capital return text only)")
quote(R["Q2 FY10"], "Adobe also announced its Board of Directors has granted authority for the Company to repurchase up to $1.6 billion in common stock through the end of fiscal 2012.")
guide("Q3 FY10", 2010, "Q4 FY10", 950.0, 1000.0, "Q4 FY09",
      "For the fourth quarter of fiscal 2010, Adobe is targeting revenue of $950 million to $1 billion.",
      "These targets lead to a fourth quarter diluted earnings per share target range of $0.35 to $0.41 on a GAAP basis, and an earnings per share target range of $0.48 to $0.54 on a non-GAAP basis.")
guide("Q4 FY10", 2011, "Q1 FY11", 1000.0, 1050.0, "Q1 FY10",
      "For the first quarter of fiscal 2011, Adobe is targeting revenue of $1 billion to $1.05 billion.",
      "These targets lead to a first quarter diluted earnings per share target range of $0.43 to $0.49 on a GAAP basis, and an earnings per share target range of $0.54 to $0.59 on a non-GAAP basis.",
      note="no FY2011 revenue, margin or EPS target in numbers in the Q4 FY10 release")
guide("Q1 FY11", 2011, "Q2 FY11", 970.0, 1020.0, "Q2 FY10",
      "For the second quarter of fiscal 2011, Adobe is now targeting revenue of $970 million to $1.02 billion.",
      "These targets lead to a second quarter diluted earnings per share target range of $0.33 to $0.40 on a GAAP basis, and an earnings per share target range of $0.47 to $0.54 on a non-GAAP basis.")
FY11_Q = ("Adobe also reaffirmed it is targeting approximately 10 percent revenue growth in fiscal year 2011, and expects its full year "
          "operating margin to be approximately 27.5 percent on a GAAP basis, and approximately 37 percent on a non-GAAP basis.")
guide("Q2 FY11", 2011, "Q3 FY11", 1000.0, 1050.0, "Q3 FY10",
      "For the third quarter of fiscal 2011, Adobe is targeting revenue of $1 billion to $1.050 billion.",
      "These targets lead to a third quarter diluted earnings per share target range of $0.35 to $0.42 on a GAAP basis, and an earnings per share target range of $0.50 to $0.56 on a non-GAAP basis.",
      rev_guide_pct=[10.0, 10.0], rev_quote=FY11_Q, op_margin_guide_pct=[27.5, 27.5], margin_quote=FY11_Q,
      note="the reconciliation table's 'Fiscal 2011' column prints the GAAP operating margin target, 27.5%; no FY2011 EPS target in numbers")
_s, _v = row(R["Q2 FY11"], "GAAP operating margin", 3, after="Third Quarter Fiscal 2011 | Fiscal")
assert _v == [24.5, 27.5, 27.5], _v
GUIDES[-1]["margin_row"] = _s
quote(R["Q3 FY11"], "At the high end of our financial targets for our fourth quarter, we will achieve our 10 percent annual revenue growth "
                    "target as well as earnings growth of 20 percent for the fiscal year")
guide("Q3 FY11", 2011, "Q4 FY11", 1075.0, 1125.0, "Q4 FY10",
      "For the fourth quarter of fiscal 2011, Adobe is targeting revenue of $1.075 billion to $1.125 billion.",
      "These targets lead to a fourth quarter diluted earnings per share target range of $0.41 to $0.50 on a GAAP basis, and an earnings per share target range of $0.57 to $0.64 on a non-GAAP basis.",
      note="the CFO's 'At the high end of our financial targets for our fourth quarter, we will achieve our 10 percent annual revenue growth "
           "target as well as earnings growth of 20 percent for the fiscal year' is words on a condition (no field); the Q2 FY11 release's "
           "FY2011 targets stand")
guide(None, 2011, "Q4 FY11", 1075.0, 1125.0, "Q4 FY10",
      "With approximately four weeks remaining in the quarter, the company believes it will achieve fourth quarter revenue within the $1.075 billion to $1.125 billion range it previously provided on Sept. 20, 2011.",
      "Based on the impact of the restructuring charge discussed above that the company expects to take in the fourth quarter, Adobe updated its targeted GAAP diluted earnings per share range to be $0.30 to $0.38 in the quarter.",
      path=U1, sid=UPDATE_8K[0], pub=UPDATE_8K[2], doc_label="the 8-K of 2011-11-08",
      note="the 8-K of 2011-11-08 reaffirms the Q4 FY11 range (the same numbers) and its exhibit 99.2 says 'As a result, the company expects "
           "annual revenue growth of approximately four to six percent in FY2012.' (FY2012 has not begun; the Q4 FY11 release restates it)")
quote(U2, "As a result, the company expects annual revenue growth of approximately four to six percent in FY2012.")
quote(U1, "In order to better align resources around Digital Media and Digital Marketing, Adobe is restructuring its business.")
FY12_EFF = ("These targets do not include the impact of Adobe’s expected acquisition of Efficient Frontier, which the company expects to "
            "close later in Q1 fiscal 2012.")
guide("Q4 FY11", 2012, "Q1 FY12", 1025.0, 1075.0, "Q1 FY11",
      "For the first quarter of fiscal 2012, Adobe is targeting revenue of $1.025 billion to $1.075 billion.",
      "On a diluted earnings per share basis, the company is targeting a range of $0.37 to $0.43 on a GAAP basis, and $0.54 to $0.59 on a non-GAAP basis.",
      rev_guide_pct=[4.0, 6.0], rev_quote="For fiscal year 2012, Adobe continues to target annual revenue growth of four to six percent.",
      eps_guide=[1.70, 1.83],
      eps_quote="For fiscal year 2012, Adobe continues to target annual revenue growth of four to six percent. On a diluted earnings per share basis, the company is targeting a range of $1.70 to $1.83 on a GAAP basis, and $2.37 to $2.47 on a non-GAAP basis.",
      eps_guide_note="GAAP diluted EPS, as published; the pending Efficient Frontier acquisition out",
      note=f"'{FY12_EFF}' (Q4 FY11 release): the pending deal is out, as published; no FY2012 operating margin target in numbers")
quote(R["Q4 FY11"], FY12_EFF)
GUIDES[-1]["eps_row"] = eps_row("Q4 FY11", "Fiscal 2012", 1.70, 1.83)
guide("Q1 FY12", 2012, "Q2 FY12", 1090.0, 1140.0, "Q2 FY11",
      "For the second quarter of fiscal 2012, Adobe is targeting revenue of $1.090 billion to $1.140 billion.",
      "On a diluted earnings per share basis, the company is targeting a range of $0.37 to $0.43 on a GAAP basis, and $0.57 to $0.61 on a non-GAAP basis.",
      rev_guide_pct=[6.0, 8.0],
      rev_quote="The company increased its annual revenue growth target to a range of six to eight percent, versus its prior target range of four to six percent.",
      eps_guide=[1.63, 1.73],
      eps_quote="Adobe also adjusted its diluted earnings per share target range to $1.63 to $1.73 on a GAAP basis, and $2.38 to $2.48 on a non-GAAP basis.",
      eps_guide_note="GAAP diluted EPS, as published; Efficient Frontier in from its close",
      note="'For fiscal year 2012, Adobe adjusted its annual financial targets due to the acquisition of Efficient Frontier.' (Q1 FY12 release)")
quote(R["Q1 FY12"], "For fiscal year 2012, Adobe adjusted its annual financial targets due to the acquisition of Efficient Frontier.")
GUIDES[-1]["eps_row"] = eps_row("Q1 FY12", "Fiscal 2012", 1.63, 1.73)
guide("Q2 FY12", 2012, "Q3 FY12", 1075.0, 1125.0, "Q3 FY11",
      "For the third quarter of fiscal 2012, Adobe is targeting revenue of $1.075 billion to $1.125 billion.",
      "On a diluted earnings per share basis, the company is targeting a range of $0.38 to $0.43 on a GAAP basis, and $0.56 to $0.61 on a non-GAAP basis.",
      rev_guide_pct=[6.0, 7.0],
      rev_quote="For fiscal year 2012, the company narrowed its annual revenue growth target to a range of six to seven percent, versus its prior target range of six to eight percent.",
      eps_guide=[1.69, 1.76],
      eps_quote="Adobe also adjusted its annual GAAP diluted earnings per share target range to $1.69 to $1.76 from its prior targeted range of $1.63 to $1.73; and its non-GAAP diluted earnings per share target range to $2.40 to $2.46 from its prior targeted range of $2.38 to $2.48.",
      eps_guide_note="GAAP diluted EPS, as published",
      note="'These targets reflect a weaker demand forecast in Europe.' (Q2 FY12 release)")
quote(R["Q2 FY12"], "These targets reflect a weaker demand forecast in Europe.")
_s, _v = row(R["Q2 FY12"], "GAAP diluted net income per share", 4, after="Fiscal 2012Previous Targets | Fiscal 2012 Adjusted Targets")
assert _v == [1.63, 1.73, 1.69, 1.76], _v
GUIDES[-1]["eps_row"] = _s
guide("Q3 FY12", 2012, "Q4 FY12", 1075.0, 1125.0, "Q4 FY11",
      "For the fourth quarter of fiscal 2012, Adobe is targeting revenue of $1.075 billion to $1.125 billion.",
      "On a diluted earnings per share basis, the company is targeting a range of $0.34 to $0.39 on a GAAP basis, and $0.53 to $0.58 on a non-GAAP basis.",
      note="'These targets reflect the effect of higher migration of customers to Creative Cloud than forecast earlier in the year.' (Q3 FY12 "
           "release); no fiscal-year figure restated, so the Q2 FY12 release's FY2012 targets stand")
quote(R["Q3 FY12"], "These targets reflect the effect of higher migration of customers to Creative Cloud than forecast earlier in the year.")
POSTED = ("A copy of Adobe management's prepared remarks, including financial targets and conference call slides, has been posted to "
          "Adobe's investor relations website in advance of the conference call for reference.")
elsewhere("Q4 FY12", 2013, "Q1 FY13",
          "The company will discuss financial targets for the first quarter of fiscal 2013 as well as fiscal year 2013 on its Q4 and FY2012 "
          "earnings call. " + POSTED,
          "the release files no target: the Q1 FY13 and FY2013 targets are in the prepared remarks on the company's website, not in a "
          "filing, so they give no field (the V 'outlook_elsewhere' and CRM unfiled-guidance reading)")
for q, nxt in (("Q1 FY13", "Q2 FY13"), ("Q2 FY13", "Q3 FY13"), ("Q3 FY13", "Q4 FY13")):
    elsewhere(q, 2013, nxt, POSTED,
              f"the release files no target: the {nxt} targets are in the prepared remarks on the company's website, not in a filing, "
              "so they give no field")
FY14_LT = ("The company expects to achieve a 20 percent compound annual growth rate (“CAGR”) between fiscal year 2014 and fiscal year 2016.")
guide("Q4 FY13", 2014, "Q1 FY14", 950.0, 1000.0, "Q1 FY13",
      "For the first quarter of fiscal 2014, Adobe is targeting revenue of $950 million to $1 billion.",
      "On a diluted earnings per share basis, the company is targeting a range of $0.02 to $0.08 on a GAAP basis, and $0.22 to $0.28 on a non-GAAP basis.",
      rev_guide_pct=[0.0, 0.0],
      rev_quote="For fiscal year 2014, Adobe is targeting total revenue to be essentially flat with revenue achieved in fiscal year 2013.",
      eps_guide=[0.27, 0.27],
      eps_quote="On a diluted earnings per share basis, the company is targeting approximately $0.27 on a GAAP-basis, and approximately $1.10 on a non-GAAP basis.",
      eps_guide_note="GAAP diluted EPS, a point ('approximately'), as published",
      note=f"'{FY14_LT}' (Q4 FY13 release): a multi-year aspiration, words (no field); its non-GAAP EPS figures for fiscal 2015 and 2016 are "
           "display only; 'essentially flat' revenue is 0% (the 'flat is 0' rule); no FY2014 operating margin target in numbers")
quote(R["Q4 FY13"], FY14_LT)
GUIDES[-1]["eps_row"] = eps_row("Q4 FY13", "Fiscal 2014", 0.27, None)
for g in GUIDES:
    assert g["published"] <= CUT

POLICY = ("Adobe's earnings releases print the next quarter's revenue target and, from the Q2 FY11 release, the fiscal-year targets, through "
          "the Q3 FY12 release; the Q4 FY12 to Q3 FY13 releases file none and say the targets were posted on the company's investor relations "
          "website with the prepared remarks (not filed, unused: those weeks take the latest quarter's revenue growth and the last full year's "
          "EPS); the Q4 FY13 release files the Q1 FY14 and FY2014 targets again.")

# ── assemble: the base sheet unchanged, the new facts appended ───────────────────────────────────────────────────────────────────────
for sid in SRC:
    SRC[sid].setdefault("supports", "")
for fy in TENK:
    SRC[KID[fy]]["supports"] = (f"the fiscal {fy} history vintage (five-year data {fy - 4}-{fy}, statements {fy - 2}-{fy}), segments, the "
                                "Item 1, competition, listing and dividend sentences" + (", the cloud sentences" if fy in CLOUD_Q else ""))
for q, (sid, *_r) in REL.items():
    if not SRC[sid]["supports"]:
        SRC[sid]["supports"] = f"the {q} statement of income, balance sheet and its targets (if filed)"
F = copy.deepcopy(BASE)
F["_doc"] = BASE["_doc"] + (" Extended to 2013 by retro/generators/adbe/gen_adbe_1013.py (retro/README.md, 'ADBE 2010-2013'; a full-data "
                            "batch: www.sec.gov and data.sec.gov served a generic client name on 2026-12-02); every earlier fact unchanged.")
F["sources"].update(SRC)
F["fiscal_calendar"]["fy_ends"] = FY_ENDS
F["fiscal_calendar"]["fy_end_sources"] = FY_END_SRC
F["history_vintages"] += V
F["prints"] += PRINTS
F["guides"] += GUIDES
F["one_off_tests"].update({str(k): v for k, v in sorted(ONE_OFF.items())})
F["guidance_policy"] = POLICY
for k in ("listing", "price_basis", "splits", "rule_t", "dividends", "events", "company_names", "distributions", "ticker"):
    assert F[k] == BASE0[k], k
for k in ("history_vintages", "prints", "guides"):
    assert F[k][:len(BASE0[k])] == BASE0[k], k
assert all(F["sources"][k] == v for k, v in BASE0["sources"].items())
assert all(F["one_off_tests"][k] == v for k, v in BASE0["one_off_tests"].items())
assert all(F["fiscal_calendar"]["fy_ends"][k] == v for k, v in BASE0["fiscal_calendar"]["fy_ends"].items())
assert {k: v for k, v in F["fiscal_calendar"].items() if k not in ("fy_ends", "fy_end_sources")} == \
       {k: v for k, v in BASE0["fiscal_calendar"].items() if k not in ("fy_ends", "fy_end_sources")}
assert all(x["published"] >= "2010-01-01" for k in ("history_vintages", "prints", "guides") for x in F[k][len(BASE0[k]):])
out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(DIR, "checklist_adbe_1013.json"), "w", encoding="utf-8") as fh:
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
    print(g["published"], g["doc"], g.get("quarter"), g.get("yoy_pct"), g.get("eps_guide"), g.get("rev_guide_pct"), g.get("op_margin_guide_pct"))
