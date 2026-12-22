#!/usr/bin/env python3
"""
Extend retro/facts/SBUX.json with 2010-2013 (the facts public from 2010-01-01 to 2013-12-31) from Starbucks Corporation's own
filings (CIK 829224).

The 2008-2009 sheet (gen_sbux.py) is the base: every earlier source, vintage, print, guide, split, one-off test and the rule-T block are
asserted unchanged, and this script only appends (the fiscal calendar gains the year ends of fiscal 2010-2013, the earlier ends asserted
unchanged). As in gen_sbux.py, every raw figure is read from its labelled row of a named table in its own filing (the row string is kept
in the fact and written to the verbatim checklist), every rate and margin is computed here, never typed, every identity a filing carries
is asserted, and every quoted sentence is asserted word for word in its own filing. Only filings accepted on or before 2013-12-31 are
read. The downloads (keep them outside the repo, e.g. in the session scratchpad):

    python3 retro/tools/edgar.py index 829224 DIR
    python3 retro/tools/edgar.py fetch 829224 DIR --from 2007-04-01 --to 2009-11-01 --forms 8-K 10-K 10-Q 10-K/A 8-K/A
    python3 retro/tools/edgar.py fetch 829224 DIR --from 2009-11-01 --to 2014-01-31 --forms 8-K 10-K 10-Q 10-K/A 8-K/A
    python3 retro/tools/edgar.py fetch 829224 DIR --from 1996-01-01 --to 2007-06-30 --forms 10-K 10-K405 10-K/A
    python3 -I retro/generators/sbux/gen_sbux.py DIR --check        # the 2008-2009 sheet, the base (byte for byte)
    python3 -I retro/generators/sbux/gen_sbux_1013.py DIR           # appends to retro/facts/SBUX.json; DIR/checklist_sbux_1013.json
    python3 -I retro/generators/sbux/gen_sbux_1013.py DIR --check   # compares with the committed sheet instead of writing it
    python3 -I retro/tools/verbatim.py DIR/checklist_sbux_1013.json

Run with python3 -I: the filings are untrusted input and are only read as text. The later ranges (2014-2017 and on) extend this sheet with
their own generator, appending to what this script writes (the sources here are SB27-SB52).
"""
import copy
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "retro", "facts", "SBUX.json")
DIR = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST = {}
EDGAR = "https://www.sec.gov/Archives/edgar/data/829224/"
CUT = "2013-12-31"
EXT = " Extended to 2013 by retro/generators/sbux/gen_sbux_1013.py"

with open(OUT, encoding="utf-8") as fh:
    BASE = json.load(fh)
if CHECK or EXT in BASE["_doc"]:      # the committed sheet already holds this range: the base is its 2008-2009 part
    BASE = copy.deepcopy(BASE)
    BASE["sources"] = {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= 26}
    for k in ("history_vintages", "prints", "guides", "dividends"):
        BASE[k] = [x for x in BASE[k] if x["published"] < "2010-01-01"]
    BASE["fiscal_calendar"]["fy_ends"] = {y: e for y, e in BASE["fiscal_calendar"]["fy_ends"].items() if int(y) <= 2009}
    BASE["fiscal_calendar"]["fy_end_sources"] = {y: e for y, e in BASE["fiscal_calendar"]["fy_end_sources"].items() if int(y) <= 2009}
    for k in ("guidance_policy", "events_text", "theme_reading"):
        BASE.pop(k, None)
    BASE["_doc"] = BASE["_doc"].split(EXT)[0]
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


def cells(ln):
    out = []
    for c in ln.split(" | ")[1:]:
        c = c.strip()
        if c in (")%", ")", ") %"):
            continue
        if c.startswith("(") and not c.endswith(")"):
            c = c + ")"
        try:
            out.append(num(c))
        except ValueError:
            pass
    return out


def row(path, label, n, after=None, nth=1, before=None, after_nth=1):
    """The nth row whose label cell is one of `label` with at least n numeric cells, after the after_nth line containing `after`."""
    ls = lines(path)
    start = 0
    if after:
        start = [i for i, ln in enumerate(ls) if after in ln][after_nth - 1]
    end = len(ls)
    if before:
        end = next((i for i in range(start + 1, len(ls)) if before in ls[i]), len(ls))
    k = 0
    labels = (label,) if isinstance(label, str) else label
    for ln in ls[start:end]:
        if ln.split(" | ")[0].rstrip(". ").strip() not in labels:
            continue
        vals = cells(ln)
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


r1 = lambda x: round(x + 0.0, 1)
r2 = lambda x: round(x + 0.0, 2)
pct = lambda a, b: (b / a - 1) * 100


def et_filed(acc_t, pub):
    if acc_t[11:] >= "16:00":
        return f"accepted {acc_t} ET (after the close); public before the open of {pub}"
    if acc_t[11:] < "09:30":
        return f"accepted {acc_t} ET (before the open)"
    return f"accepted {acc_t} ET (during the session)"


# ── sources (SB27 on) ────────────────────────────────────────────────────────────────────────────────────────────────────────────────
TENK = {  # fiscal year: (id, accession, published, acceptance ET)
    2010: ("SB27", "0001193125-10-266333", "2010-11-22", "2010-11-22 15:48"),
    2011: ("SB28", "0001193125-11-317175", "2011-11-21", "2011-11-18 16:07"),
    2012: ("SB29", "0000829224-12-000007", "2012-11-19", "2012-11-16 17:29"),
    2013: ("SB30", "0000829224-13-000044", "2013-11-19", "2013-11-18 16:44"),
}
REL = {  # quarter: (id, accession, published, release day, acceptance ET)
    "Q1 FY10": ("SB31", "0000950123-10-003783", "2010-01-21", "January 20, 2010", "2010-01-20 16:28"),
    "Q2 FY10": ("SB32", "0001193125-10-088896", "2010-04-22", "April 21, 2010", "2010-04-21 16:09"),
    "Q3 FY10": ("SB33", "0001193125-10-162789", "2010-07-22", "July 21, 2010", "2010-07-21 16:14"),
    "Q4 FY10": ("SB34", "0001193125-10-248069", "2010-11-05", "November 4, 2010", "2010-11-04 16:10"),
    "Q1 FY11": ("SB35", "0001193125-11-014841", "2011-01-27", "January 26, 2011", "2011-01-26 16:11"),
    "Q2 FY11": ("SB36", "0001193125-11-111939", "2011-04-28", "April 27, 2011", "2011-04-27 16:18"),
    "Q3 FY11": ("SB37", "0001193125-11-200839", "2011-07-29", "July 28, 2011", "2011-07-28 16:11"),
    "Q4 FY11": ("SB38", "0001157523-11-006416", "2011-11-04", "November 3, 2011", "2011-11-03 16:06"),
    "Q1 FY12": ("SB39", "0001157523-12-000323", "2012-01-27", "January 26, 2012", "2012-01-26 16:04"),
    "Q2 FY12": ("SB40", "0001157523-12-002168", "2012-04-27", "April 26, 2012", "2012-04-26 16:16"),
    "Q3 FY12": ("SB41", "0001157523-12-003930", "2012-07-27", "July 26, 2012", "2012-07-26 16:06"),
    "Q4 FY12": ("SB42", "0001157523-12-005647", "2012-11-02", "November 1, 2012", "2012-11-01 16:06"),
    "Q1 FY13": ("SB43", "0000829224-13-000003", "2013-01-25", "January 24, 2013", "2013-01-24 16:16"),
    "Q2 FY13": ("SB44", "0000829224-13-000021", "2013-04-26", "April 25, 2013", "2013-04-25 16:09"),
    "Q3 FY13": ("SB45", "0000829224-13-000029", "2013-07-26", "July 25, 2013", "2013-07-25 16:07"),
    "Q4 FY13": ("SB46", "0000829224-13-000039", "2013-10-31", "October 30, 2013", "2013-10-30 16:09"),
}
OTHER = {  # id: (accession, exhibit pattern, published, acceptance ET, title, supports)
    "SB47": ("0000950123-10-027732", "EX-99.1*.rows.txt", "2010-03-25", "2010-03-24 16:29",
             "Starbucks 8-K (Items 8.01, 9.01), 2010-03-24: the first cash dividend and an additional repurchase authorization, exhibit 99.1",
             "the first quarterly dividend, $0.10 a share; the 15 million share repurchase authorization (text only)"),
    "SB48": ("0000829224-13-000041", "EX-99.2*.rows.txt", "2013-11-13", "2013-11-13 06:18",
             "Starbucks 8-K (Items 2.02, 9.01), 2013-11-12: the Kraft arbitration award and the updated fiscal 2013 statements, exhibit 99.2",
             "the Q4 FY13 and fiscal 2013 results restated for the $2,784.1 million litigation charge (GAAP EPS $(1.64) and $0.01) and the "
             "company's figures excluding it ($0.63 and $2.26, unchanged from the release); the vintage's fiscal 2013 EPS"),
    "SB49": ("0000829224-12-000003", "8-K__*.rows.txt", "2012-11-16", "2012-11-15 17:09",
             "Starbucks 8-K (Items 1.01, 9.01), 2012-11-15: the agreement to acquire Teavana Holdings, Inc.",
             "a pending acquisition (text only until it closes; the FY2013 figures include Teavana from its December 31, 2012 close as "
             "published)"),
    "SB50": ("0001193125-12-010100", "8-K__*.rows.txt", "2012-01-12", "2012-01-12 09:16",
             "Starbucks 8-K (Items 7.01, 9.01), 2012-01-12: fiscal 2011 segment results recast for the three-region structure",
             "segment information only (no consolidated figure changes: not a vintage)"),
    "SB51": ("0000829224-13-000012", "8-K__*.rows.txt", "2013-01-30", "2013-01-29 17:18",
             "Starbucks 8-K (Items 8.01, 9.01), 2013-01-29: the FY2012 10-K's segment information recast for the realigned costs",
             "segment information only (no consolidated figure changes: not a vintage)"),
    "SB52": ("0000829224-12-000005", "8-K__*.rows.txt", "2012-11-19", "2012-11-16 16:46",
             "Starbucks 8-K (Items 8.01, 9.01), 2012-11-15: an additional 25 million share repurchase authorization",
             "a repurchase authorization (text only: repurchases reach BASE through the diluted shares)"),
}
SRC = {}
for fy, (sid, acc, pub, acc_t) in TENK.items():
    SRC[sid] = dict(published=pub, filed=et_filed(acc_t, pub), title=f"Starbucks 10-K for fiscal {fy}",
                    url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt")
for q, (sid, acc, pub, day, acc_t) in REL.items():
    SRC[sid] = dict(published=pub, filed=et_filed(acc_t, pub), title=f"Starbucks {q} earnings release (8-K exhibit 99.1)",
                    url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt")
for sid, (acc, pat, pub, acc_t, title, sup) in OTHER.items():
    SRC[sid] = dict(published=pub, filed=et_filed(acc_t, pub), title=title, url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt",
                    supports=sup)
assert not set(SRC) & set(BASE["sources"])
for s in SRC.values():
    assert s["published"] <= CUT
K = {fy: doc(acc, "tenk", "10-K__*.rows.txt") for fy, (sid, acc, *_r) in TENK.items()}
R = {q: doc(acc, "eightk", "EX-99.1*.rows.txt") for q, (sid, acc, *_r) in REL.items()}
O = {sid: doc(acc, "eightk", pat) for sid, (acc, pat, *_r) in OTHER.items()}
KID = {fy: TENK[fy][0] for fy in TENK}
KPUB = {fy: TENK[fy][2] for fy in TENK}
O["SB48_8K"] = doc("0000829224-13-000041", "eightk", "8-K__*.rows.txt")

# ── fiscal calendar: each year's end from the Q4 release that first states it ───────────────────────────────────────────────────────
FY_ENDS, FY_END_SRC = dict(BASE["fiscal_calendar"]["fy_ends"]), dict(BASE["fiscal_calendar"]["fy_end_sources"])
for fy, q, words, iso in ((2010, "Q4 FY10", "fiscal fourth quarter and fiscal year ended October 3, 2010", "2010-10-03"),
                          (2011, "Q4 FY11", "52-week fiscal year ended October 2, 2011", "2011-10-02"),
                          (2012, "Q4 FY12", "52-week fiscal year ended September 30, 2012", "2012-09-30"),
                          (2013, "Q4 FY13", "52-week fiscal year ended September 29, 2013", "2013-09-29")):
    quote(R[q], words)
    FY_ENDS[str(fy)] = iso
    FY_END_SRC[str(fy)] = REL[q][0]
W53 = quote(K[2010], "The fiscal year ended on October 3, 2010, included 53 weeks, with the 53rd week falling in our fourth fiscal quarter.")

# ── five-year selected data of the FY2010-FY2013 10-Ks ──────────────────────────────────────────────────────────────────────────────
FIVE = {}
SEL = "Item 6. | Selected Financial Data"
EPS_LABELS = ("Earnings per common share before cumulative effect of change in accounting principle — diluted (“EPS”)",
              "EPS — diluted", "EPS — diluted(3,4)")
OP_LABELS = ("Operating income(2)", "Operating income(3)", "Operating income/(loss)(3,4)")
for fy in TENK:
    path = K[fy]
    rev = row(path, "Total net revenues", 5, after=SEL)
    op = row(path, OP_LABELS, 5, after=SEL)
    eps = row(path, EPS_LABELS, 5, after=SEL)
    if fy <= 2011:
        comps = row(path, "Consolidated", 5, after=SEL)
    else:
        comps = row(path, "Sales growth", 5, after="Percentage change in comparable store sales", nth=4)
        ls = lines(path)
        i = ls.index(comps[0])
        assert ls[i - 1] == "Consolidated", (fy, "the fourth 'Sales growth' row is the consolidated one")
    stores = row(path, "Total", 5, after="Stores open at year end")
    years = list(range(fy, fy - 5, -1))
    FIVE[fy] = {y: dict(revenue_k=rev[1][i] * 1000, op_k=op[1][i] * 1000, eps=eps[1][i], comps=comps[1][i], stores=stores[1][i],
                        rows=[rev[0], op[0], eps[0], comps[0], stores[0]]) for i, y in enumerate(years)}
# the five-year data agree across these filings on revenue, EPS and comparable store sales where two report a year (each later 10-K
# republishes the earlier years unchanged; stores are recast for the Austria and Switzerland reclassification only within the totals)
for a in TENK:
    for b in TENK:
        if a < b:
            for y in set(FIVE[a]) & set(FIVE[b]):
                for k in ("revenue_k", "eps", "comps"):
                    assert FIVE[a][y][k] == FIVE[b][y][k] or (y == 2013 and k == "eps"), (a, b, y, k)
                assert FIVE[a][y]["stores"] == FIVE[b][y]["stores"], (a, b, y, "stores")
# the base sheet's FY2009 vintage reports the same years identically (revenue, GAAP EPS, comparable store sales, stores)
V09 = BASE["history_vintages"][-1]
assert V09["published"] == "2009-11-23"
for y in range(2006, 2010):
    f = FIVE[2010][y]
    assert abs(V09["revenue_usd_b"][str(y)] * 1e6 - f["revenue_k"]) <= 60.0, y
    gaap = {2008: 0.43, 2009: 0.52}.get(y, V09["eps_normalized"][str(y)])
    assert f["eps"] == gaap, (y, f["eps"], gaap)
for y in (2009,):
    assert FIVE[2010][y]["comps"] == V09["prev_fy_comps"] and FIVE[2010][y]["stores"] == V09["prev_fy_stores"]

# ── statements of earnings: revenue, pre-tax income, income taxes, diluted shares (three years each) ────────────────────────────────
IS = {}
for fy in TENK:
    path = K[fy]
    ls = lines(path)
    i_sh = next(i for i, ln in enumerate(ls) if ln.startswith("Weighted average shares outstanding:"))
    sh_ln = next(ln for ln in ls[i_sh:i_sh + 4] if ln.startswith("Diluted | "))
    note(path, sh_ln)
    blk = ls[i_sh - 30:i_sh]

    def g(labs):
        for ln in blk:
            if ln.split(" | ")[0].strip() in labs and len(cells(ln)) >= 3:
                note(path, ln)
                return ln, cells(ln)[:3]
        raise AssertionError((fy, labs))
    rev, pre, tax = (g(("Total net revenues",)), g(("Earnings before income taxes", "Earnings/(loss) before income taxes")),
                     g(("Income taxes",)))
    IS[fy] = {y: dict(revenue_k=rev[1][i] * 1000, pretax_k=pre[1][i] * 1000, tax_k=tax[1][i] * 1000,
                      diluted_shares_k=cells(sh_ln)[i] * 1000) for i, y in enumerate([fy, fy - 1, fy - 2])}
    IS[fy]["rows"] = [rev[0], pre[0], tax[0], sh_ln]
    for y in (fy, fy - 1, fy - 2):
        assert abs(IS[fy][y]["revenue_k"] - FIVE[fy][y]["revenue_k"]) <= 0.5, (fy, y)
# the shares of the base FY2009 vintage's last two statement years agree with the FY2010 10-K's statement
for y in (2008, 2009):
    assert abs(V09["diluted_shares_m"][str(y)] - IS[2010][y]["diluted_shares_k"] / 1000) < 0.05, y

# ── the company's figures excluding listed one-offs (the ACN rule, as decided for fiscal 2008-2009) ─────────────────────────────────
RQ = "RECONCILIATION OF SELECTED GAAP"
REC10 = dict(oi=row(R["Q4 FY10"], "Operating income, as reported (GAAP)", 4, after=RQ),
             oi_adj=row(R["Q4 FY10"], "Non-GAAP operating income", 4, after=RQ),
             eps=row(R["Q4 FY10"], "Diluted EPS, as reported (GAAP)", 4, after=RQ),
             eps_adj=row(R["Q4 FY10"], "Non-GAAP diluted EPS", 4, after=RQ))
REC11 = dict(oi=row(R["Q4 FY11"], "Operating income, as reported (GAAP)", 5, after=RQ),
             oi_adj=row(R["Q4 FY11"], "Non-GAAP operating income", 5, after=RQ),
             eps=row(R["Q4 FY11"], "Diluted EPS, as reported (GAAP)", 5, after=RQ),
             eps_adj=row(R["Q4 FY11"], "Non-GAAP Diluted EPS", 5, after=RQ))
Y11 = 3      # the Q4 FY11 table prints a change column after the quarters: the year is the fourth figure
REC13 = dict(oi=row(O["SB48"], "Operating loss, as reported (GAAP)", 2, after=RQ),
             oi_adj=row(O["SB48"], "Non-GAAP operating income", 2, after=RQ),
             eps=row(O["SB48"], "Diluted net earnings/(loss) per share, as reported (GAAP)", 2, after=RQ),
             eps_adj=row(O["SB48"], "Non-GAAP earnings per share", 2, after=RQ),
             charge=row(O["SB48"], "Litigation charge", 2, after=RQ),
             charge_net=row(O["SB48"], "Litigation charge, net of related tax impact", 2, after=RQ))
# the Q4 FY10 release: fiscal 2010 excluding restructuring charges (53 weeks, as published; the '52-week basis' $1.23 is unused: the
# extra week is no one-off, as fiscal 1999 and 2004 stand as published)
FY_ADJ = {2010: dict(eps=REC10["eps_adj"][1][2], gaap=REC10["eps"][1][2], oi_k=REC10["oi_adj"][1][2] * 1000, q="Q4 FY10",
                     src=REL["Q4 FY10"][0], pub=REL["Q4 FY10"][2], what="restructuring charges",
                     rows=[REC10["eps"][0], REC10["eps_adj"][0], REC10["oi_adj"][0]]),
          # the Q4 FY11 release: fiscal 2011 excluding the gain on sale of properties and the Switzerland and Austria gain ($1.52)
          2011: dict(eps=REC11["eps_adj"][1][Y11], gaap=REC11["eps"][1][Y11], oi_k=REC11["oi_adj"][1][Y11] * 1000, q="Q4 FY11",
                     src=REL["Q4 FY11"][0], pub=REL["Q4 FY11"][2],
                     what="the non-routine gains (the sale of properties; the Switzerland and Austria transaction)",
                     rows=[REC11["eps"][0], REC11["eps_adj"][0], REC11["oi_adj"][0]]),
          # the 8-K of 2013-11-13: fiscal 2013 excluding the Kraft arbitration charge ($2.26, as the release printed it before the award)
          2013: dict(eps=REC13["eps_adj"][1][1], gaap=REC13["eps"][1][1], oi_k=REC13["oi_adj"][1][1] * 1000, q="SB48",
                     src="SB48", pub=OTHER["SB48"][2], what="the litigation charge of the Kraft arbitration",
                     rows=[REC13["eps"][0], REC13["eps_adj"][0], REC13["oi_adj"][0]])}
assert (FY_ADJ[2010]["eps"], FY_ADJ[2010]["gaap"]) == (1.28, 1.24)
assert (FY_ADJ[2011]["eps"], FY_ADJ[2011]["gaap"]) == (1.52, 1.62)
assert (FY_ADJ[2013]["eps"], FY_ADJ[2013]["gaap"]) == (2.26, 0.01)
assert REC10["oi"][1][2] * 1000 == FIVE[2010][2010]["op_k"] and REC11["oi"][1][Y11] * 1000 == FIVE[2011][2011]["op_k"]
assert REC13["oi"][1][1] * 1000 == FIVE[2013][2013]["op_k"]
for y in (2010, 2011, 2013):
    assert FIVE[y][y]["eps"] == FY_ADJ[y]["gaap"]
FY_ADJ_Q = {2010: quote(R["Q4 FY10"], "EPS increased 138% to $1.24 in FY10 from $0.52 in FY09; Non-GAAP EPS increased 60% to $1.28 from $0.80 in FY09"),
            2011: quote(R["Q4 FY11"], "EPS increased 24% to a record $1.52 from $1.23 per share, excluding the non-routine gains in Q4 FY11, "
                                      "and the impact of restructuring and the extra week in Q4 FY10"),
            2013: quote(O["SB48_8K"], "Full year fiscal 2013 non-GAAP operating income and non-GAAP operating margin were $2,458.7 million and "
                                      "16.5%, respectively, and full year fiscal 2013 non-GAAP net earnings and non-GAAP earnings per share were "
                                      "$1,721.4 million and $2.26, respectively.")}
NONGAAP_11 = quote(R["Q1 FY12"], "The fiscal 2011 non-GAAP financial measures provided in this release exclude non-routine gains from the sale "
                                 "of properties and the acquisition of the company’s joint venture operations in Switzerland and Austria in fiscal 2011.")
KRAFT_Q = quote(O["SB48_8K"], "The arbitrator has ordered Starbucks to pay Kraft $2.23 billion in damages plus prejudgment interest and "
                              "attorneys' fees (the \"Award\").")
KRAFT_GAAP_Q = quote(O["SB48_8K"], "Full year fiscal 2013 operating loss and operating margin were $325.4 million and -2.2%, respectively, and "
                                   "full year fiscal 2013 net earnings and earnings per share were $8.3 million and $0.01, respectively.")
K13_CHARGE = quote(K[2013], "Fiscal 2013 results include a pretax charge of $2,784.1 million resulting from the conclusion of our arbitration "
                            "with Kraft Foods Global, Inc.")

# ── one-off tests on the years of the range (each against the year's GAAP net earnings attributable to Starbucks) ───────────────────
NE = {fy: row(K[fy], "Net earnings attributable to Starbucks" + ("(3,4)" if fy == 2013 else ""), 5, after=SEL) for fy in TENK}
_, rs10 = row(K[2010], "Restructuring charges", 3, after="CONSOLIDATED STATEMENTS OF EARNINGS")
ONE_OFF = {
    2010: dict(charges_k=rs10[0] * 1000, gains_k=0.0, net_income_k=NE[2010][1][0] * 1000, source=KID[2010],
               item="restructuring charges (pre-tax; the program completed in fiscal 2010)"),
    2011: dict(charges_k=0.0, gains_k=round((FY_ADJ[2011]["gaap"] - FY_ADJ[2011]["eps"]) * IS[2011][2011]["diluted_shares_k"], 1),
               net_income_k=NE[2011][1][0] * 1000, source=REL["Q4 FY11"][0],
               item="the non-routine gains ($0.10 a share in the Q4 FY11 release's reconciliation, on the year's diluted shares)"),
    2013: dict(charges_k=REC13["charge"][1][1] * 1000, gains_k=0.0, net_income_k=NE[2013][1][0] * 1000, source="SB48",
               item="the Kraft arbitration litigation charge (pre-tax)"),
}
for y, d in ONE_OFF.items():
    net = d["charges_k"] - d["gains_k"]
    d["share_of_net_income_pct"] = r1(net / d["net_income_k"] * 100)
assert ONE_OFF[2013]["charges_k"] > ONE_OFF[2013]["net_income_k"]   # fiscal 2013 meets the AAPL FY2002 test (GAAP); the company's figure
assert abs(ONE_OFF[2010]["share_of_net_income_pct"]) < 50 and abs(ONE_OFF[2011]["share_of_net_income_pct"]) < 50   # excluding it is used

# ── vintages ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
OPEN = {fy: next(ln for ln in lines(K[fy])[next(i for i, l in enumerate(lines(K[fy])) if l == "General") + 1:][:1]).split(". ")[0] + "."
        for fy in TENK}
for fy in TENK:
    quote(K[fy], OPEN[fy])
COMP = "Our primary competitors for coffee beverage sales are quick-service restaurants and specialty coffee shops."
QSR = {2010: "We continue to experience direct competition from large competitors in the US quick-service restaurant sector and continue "
             "to face competition from well-established companies in many international markets and in the US ready-to-drink coffee beverage market",
       2011: "We continue to experience direct competition from large competitors in the US quick-service restaurant sector and continue "
             "to face competition from well-established companies in many international markets and in the US ready-to-drink coffee beverage market",
       2012: "We continue to experience direct competition from large competitors in the US quick-service restaurant sector and the US "
             "ready-to-drink coffee beverage market",
       2013: "We continue to experience direct competition from large competitors in the US quick-service restaurant sector and the US "
             "ready-to-drink coffee beverage market, in addition to well-established companies in many international markets"}
LISTING = {2010: "Starbucks Corporation was formed in 1985 and its common stock trades on the NASDAQ Global Select Market (“NASDAQ”) under "
                 "the symbol “SBUX.”"}
for fy in (2011, 2012, 2013):
    LISTING[fy] = "Formed in 1985, Starbucks Corporation’s common stock trades on the NASDAQ Global Select Market (“NASDAQ”) under the symbol “SBUX.”"
DIVPOL = ("Future decisions to pay cash dividends continue to be at the discretion of the Board of Directors and will be dependent on our "
          "operating performance, financial condition, capital expenditure requirements, and other such factors that the Board of Directors "
          "considers relevant.")
for fy in TENK:
    for s in (COMP, QSR[fy], LISTING[fy], DIVPOL):
        quote(K[fy], s)
    t = text(K[fy]).lower()
    assert "cyclical" not in t, fy                 # no 10-K of the range calls the business cyclical
    assert "cloud" not in t, fy                    # nor names cloud computing (CLOUD, live 2012-10-30, read below)
DIV_ROW = {fy: row(K[fy], "Cash dividends declared per share", 5 if fy > 2010 else 5, after=SEL) for fy in TENK}

SEG_HDR = {2010: ("United States | International | CPG | Other | Total", ["United States", "International", "Global Consumer Products"]),
           2011: ("United States | International | CPG | Other | Total", ["United States", "International", "Global Consumer Products"]),
           2012: ("Americas | EMEA | China /Asia Pacific | ChannelDevelopment | Other | Total",
                  ["Americas", "EMEA", "China / Asia Pacific", "Channel Development"]),
           2013: ("Americas | EMEA | China /Asia Pacific | ChannelDevelopment | All Other Segments | SegmentTotal",
                  ["Americas", "EMEA", "China / Asia Pacific", "Channel Development"])}


def segments(fy):
    path = K[fy]
    hdr, names = SEG_HDR[fy]
    ls = lines(path)
    i0 = max(i for i, ln in enumerate(ls) if ln == hdr)
    note(path, hdr)
    revs = [ln for ln in ls[i0:i0 + 25] if ln.startswith("Total net revenues | ")][:2]
    for ln in revs:
        note(path, ln)
    cv, pv = cells(revs[0]), cells(revs[1])
    assert abs(sum(cv[:-1]) - cv[-1]) < 0.2 and abs(cv[-1] * 1000 - IS[fy][fy]["revenue_k"]) < 1, fy
    groups = [[names[i], round(cv[i] / 1000, 4), r1(pct(pv[i], cv[i]))] for i in range(len(names))]
    return sorted(groups, key=lambda g: -g[1]), revs


def cash_flow(fy):
    path = K[fy]
    cfo = row(path, "Net cash provided by operating activities", 3, after="CONSOLIDATED STATEMENTS OF CASH FLOWS")
    cap = row(path, "Additions to property, plant and equipment", 3, after="CONSOLIDATED STATEMENTS OF CASH FLOWS")
    rep = row(path, "Repurchase of common stock", 3, after="CONSOLIDATED STATEMENTS OF CASH FLOWS")
    dvp = row(path, "Cash dividends paid", 3, after="CONSOLIDATED STATEMENTS OF CASH FLOWS")
    return cfo, cap, rep, dvp


# the margin excluding the one-offs for the years the company reconciles; fiscal 2012 GAAP (no item listed)
def margin_of(fy):
    st = IS[fy][fy]
    if fy in FY_ADJ:
        oi = FY_ADJ[fy]["oi_k"]
        return r2(oi / st["revenue_k"] * 100), (f"FY{fy % 100:02d} operating income excluding {FY_ADJ[fy]['what']} ${oi / 1000:,.1f}M / revenue "
                                                f"${st['revenue_k'] / 1000:,.1f}M ({FY_ADJ[fy]['q'] if fy != 2013 else 'the 8-K of 2013-11-13'}'s "
                                                f"reconciliation; GAAP {FIVE[fy][fy]['op_k'] / st['revenue_k'] * 100:.2f}%)")
    oi = FIVE[fy][fy]["op_k"]
    return r2(oi / st["revenue_k"] * 100), f"FY{fy % 100:02d} operating income ${oi / 1000:,.1f}M / revenue ${st['revenue_k'] / 1000:,.1f}M (FY{fy} 10-K)"


PREV = V09


def vintage(fy, prev):
    sid, pub = KID[fy], KPUB[fy]
    keep = list(range(fy - 9, fy + 1))
    eps, eps_src, eps_pub, rev, rev_src, sh, sh_src, notes = {}, {}, {}, {}, {}, {}, {}, {}
    for y in keep:
        ys = str(y)
        if y in FIVE[fy]:                     # the year from this 10-K's five-year data (the latest filing that reports it)
            e = FIVE[fy][y]["eps"]
            eps_src[ys], eps_pub[ys] = sid, pub
            if y in FY_ADJ:
                assert e == FY_ADJ[y]["gaap"]
                e = FY_ADJ[y]["eps"]
                eps_src[ys], eps_pub[ys] = FY_ADJ[y]["src"], FY_ADJ[y]["pub"]
                notes[ys] = (f"FY{y % 100:02d} ${e:.2f}, the company's figure excluding {FY_ADJ[y]['what']} ('{FY_ADJ_Q[y]}'); GAAP "
                             f"${FY_ADJ[y]['gaap']:.2f}")
            elif ys in prev.get("eps_notes", {}):          # fiscal 2008 and 2009 at the company's figures, as decided in 2008-2009
                assert e == {2008: 0.43, 2009: 0.52}[y]
                e = prev["eps_normalized"][ys]
                eps_src[ys], eps_pub[ys] = prev["eps_sources"][ys], prev["eps_published"][ys]
                notes[ys] = prev["eps_notes"][ys]
            else:
                if ys in prev["eps_normalized"]:
                    assert e == prev["eps_normalized"][ys], (fy, y)
            eps[ys] = e
            rev[ys] = round((IS[fy][y]["revenue_k"] if y in IS[fy] else FIVE[fy][y]["revenue_k"]) / 1e6, 6)
            rev_src[ys] = sid
        else:                                 # carried from the latest earlier vintage
            eps[ys], eps_src[ys], eps_pub[ys] = prev["eps_normalized"][ys], prev["eps_sources"][ys], prev["eps_published"][ys]
            if ys in prev.get("eps_notes", {}):
                notes[ys] = prev["eps_notes"][ys]
            rev[ys], rev_src[ys] = prev["revenue_usd_b"][ys], prev["revenue_sources"][ys]
        if y in IS[fy]:
            sh[ys], sh_src[ys] = round(IS[fy][y]["diluted_shares_k"] / 1000, 3), sid
        else:
            sh[ys], sh_src[ys] = prev["diluted_shares_m"][ys], prev["shares_sources"][ys]
    st, five = IS[fy][fy], FIVE[fy][fy]
    om, om_note = margin_of(fy)
    groups, seg_rows = segments(fy)
    cfo, cap, rep, dvp = cash_flow(fy)
    if fy == 2013:     # the pre-tax margin and tax rate for the EPS check, without the litigation charge (display only)
        pre_k = st["pretax_k"] + REC13["charge"][1][1] * 1000
        tax_k = st["tax_k"] + (REC13["charge"][1][1] - REC13["charge_net"][1][1]) * 1000
        pre_note = (f"FY13 earnings/(loss) before income taxes ${st['pretax_k'] / 1000:,.1f}M plus the ${REC13['charge'][1][1]:,.1f}M litigation "
                    f"charge = ${pre_k / 1000:,.1f}M / revenue ${st['revenue_k'] / 1000:,.1f}M (FY2013 10-K; the 8-K of 2013-11-13)")
        tax_note = (f"FY13 income taxes ${st['tax_k'] / 1000:,.1f}M plus the charge's ${REC13['charge'][1][1] - REC13['charge_net'][1][1]:,.1f}M "
                    f"tax effect = ${tax_k / 1000:,.1f}M / ${pre_k / 1000:,.1f}M (without the litigation charge)")
    else:
        pre_k, tax_k = st["pretax_k"], st["tax_k"]
        pre_note = (f"FY{fy % 100:02d} earnings before income taxes ${pre_k / 1000:,.1f}M / revenue ${st['revenue_k'] / 1000:,.1f}M "
                    f"(FY{fy} 10-K; GAAP)")
        tax_note = f"FY{fy % 100:02d} income taxes ${tax_k / 1000:,.1f}M / earnings before income taxes ${pre_k / 1000:,.1f}M (FY{fy} 10-K)"
    adj = [y for y in sorted({2008, 2009, *FY_ADJ}) if str(y) in eps and y in (2008, 2009, *FY_ADJ)]
    v = dict(published=pub, sources=[sid] + sorted({*eps_src.values(), *rev_src.values(), *sh_src.values()} - {sid},
                                                   key=lambda s: int(s[2:])),
             fy_label=f"FY{fy % 100:02d}", company="Starbucks Corporation", exchange="Nasdaq",
             fiscal_year="ends on the Sunday closest to September 30", kind="DURABLE",
             why=(f"'{OPEN[fy]}' '{COMP}' '{QSR[fy]} ...' (FY{fy} 10-K); DURABLE: the 10-K does not call the business cyclical "
                  "(the word does not appear in it)"),
             business_line="specialty coffee: company-operated and licensed stores, packaged coffee and tea, ready-to-drink beverages",
             eps_normalized=eps, eps_sources=eps_src, eps_published=eps_pub, eps_notes=notes, revenue_usd_b=rev,
             revenue_sources=rev_src, diluted_shares_m=sh, shares_sources=sh_src,
             normalization=("diluted EPS before the cumulative effect of the FIN 47 accounting change (fiscal 2006), each year from the "
                            "latest filing that reports it (the five-year selected data), on the AS_OF share basis; "
                            + " and ".join(f"FY{y % 100:02d}" for y in adj) + " at the company's figures excluding listed one-offs (the "
                            "ACN rule: restructuring and other transformation charges in 2008-2010"
                            + (", the non-routine gains of 2011" if fy >= 2011 else "")
                            + (", the Kraft arbitration charge of 2013" if fy >= 2013 else "") + "), GAAP otherwise"
                            + ("; fiscal 2010 is a 53-week year, as published" if fy >= 2010 else "")),
             margin_signal_name="Operating margin change",
             prev_fy_op_margin=om, prev_fy_op_margin_note=om_note,
             prev_fy_sales_growth=r1(pct(FIVE[fy][fy - 1]["revenue_k"], five["revenue_k"])), prev_fy_comps=five["comps"],
             prev_fy_stores=five["stores"], prev_fy_stores_growth=r1(pct(FIVE[fy][fy - 1]["stores"], five["stores"])),
             prev_fy_pretax_margin=r2(pre_k / st["revenue_k"] * 100), prev_fy_pretax_margin_note=pre_note,
             tax_rate=round(tax_k / pre_k, 3), tax_note=tax_note,
             fcf_b=round((cfo[1][0] + cap[1][0]) / 1e3, 3), fcf_label=f"FY{fy % 100:02d}",
             fcf_note=(f"net cash provided by operating activities ${cfo[1][0]:,.1f}M less additions to property, plant and equipment "
                       f"${-cap[1][0]:,.1f}M"),
             dividend_annual=DIV_ROW[fy][1][0],
             dividend_note=f"cash dividends declared per share ${DIV_ROW[fy][1][0]:.2f} in FY{fy % 100:02d} (FY{fy} 10-K: '{DIVPOL}')",
             groups=groups, groups_basis=f"FY{fy % 100:02d} segment revenue (FY{fy} 10-K)",
             cash_return_text=(f"repurchases ${-rep[1][0] / 1e3:.2f}B and dividends paid ${-dvp[1][0] / 1e3:.2f}B in FY{fy % 100:02d} (the cash "
                               "flow statement)"),
             rows=dict(five_year=five["rows"], statement=IS[fy]["rows"], segments=seg_rows, cfo=cfo[0], capex=cap[0], repurchase=rep[0],
                       dividends_paid=dvp[0], dividends_declared=DIV_ROW[fy][0]),
             listing_quote=LISTING[fy], published_note=f"FY{fy} 10-K", cloud_absent=True)
    if fy == 2013:
        v["one_off_note"] = (f"'{K13_CHARGE}' (FY2013 10-K); FY13 at the company's ${FY_ADJ[2013]['eps']:.2f} excluding it ('{FY_ADJ_Q[2013]}', "
                             "the 8-K of 2013-11-13), as GAAP $0.01 would fail the AAPL FY2002 test")
        v["normalization"] += "; " + v["one_off_note"]
    return v


V = []
for fy in TENK:
    V.append(vintage(fy, PREV))
    PREV = V[-1]
for v in V:
    assert len(v["eps_normalized"]) == 10

# ── prints: each earnings release's statement of earnings, store data and (Q4) balance sheet ─────────────────────────────────────────
QUARTERS = list(REL)
STMT = "CONSOLIDATED STATEMENTS OF EARNINGS"
REL_DATA = {}
for q in QUARTERS:
    path = R[q]
    g = lambda lab, n=2: row(path, lab, n, after=STMT)
    d = dict(sales=g("Total net revenues"), op=g(("Operating income",)),
             eps=g(("Net earnings per common share — diluted", "Net earnings per common share - diluted")),
             shares=g(("Weighted avg. shares outstanding — diluted", "Weighted avg. shares outstanding - diluted")))
    ls = lines(path)
    i = next(i for i, ln in enumerate(ls) if "Stores open as of" in ln)
    tot = next(ln for ln in ls[i:i + 30] if ln.startswith(("Total | ", "Total Company | ")))
    note(path, tot)
    d["stores"] = (tot, cells(tot)[-2:])
    if q.startswith("Q4"):
        d["cash"] = row(path, "Cash and cash equivalents", 2)
        d["sti"] = [row(path, lab, 2) for lab in ("Short-term investments - available-for-sale securities",
                                                 "Short-term investments - trading securities", "Short-term investments")
                    if any(ln.split(" | ")[0] == lab for ln in ls)]
        d["ltd"] = row(path, "Long-term debt", 2)
    else:
        assert not any(ln.startswith("Cash and cash equivalents |") for ln in ls), q
        d["cash"] = d["ltd"] = None
        d["sti"] = []
    REL_DATA[q] = d

PERIOD_END = {"Q1 FY10": ("2009-12-27", "December 27, 2009"), "Q2 FY10": ("2010-03-28", "March 28, 2010"),
              "Q3 FY10": ("2010-06-27", "June 27, 2010"), "Q4 FY10": ("2010-10-03", "October 3, 2010"),
              "Q1 FY11": ("2011-01-02", "January 2, 2011"), "Q2 FY11": ("2011-04-03", "April 3, 2011"),
              "Q3 FY11": ("2011-07-03", "July 3, 2011"), "Q4 FY11": ("2011-10-02", "October 2, 2011"),
              "Q1 FY12": ("2012-01-01", "January 1, 2012"), "Q2 FY12": ("2012-04-01", "April 1, 2012"),
              "Q3 FY12": ("2012-07-01", "July 1, 2012"), "Q4 FY12": ("2012-09-30", "September 30, 2012"),
              "Q1 FY13": ("2012-12-30", "December 30, 2012"), "Q2 FY13": ("2013-03-31", "March 31, 2013"),
              "Q3 FY13": ("2013-06-30", "June 30, 2013"), "Q4 FY13": ("2013-09-29", "September 29, 2013")}
for q, (iso, w) in PERIOD_END.items():
    quote(R[q], w)
COMPS = {
    "Q1 FY10": (4, "Comparable store sales increased 4% driven by 1% increase in traffic and a 4% increase in average ticket"),
    "Q2 FY10": (7, "Comparable store sales increased 7%, driven by a 3% increase in traffic and a 4% increase in average ticket"),
    "Q3 FY10": (9, "Comparable store sales increased 9%, driven by a 6% increase in traffic and a 3% increase in average ticket"),
    "Q4 FY10": (8, "Comparable store sales increased 8%, driven by a 5% increase in traffic and a 2% increase in average ticket"),
    "Q1 FY11": (7, "Comparable store sales increased 7%, driven by a 5% increase in traffic and a 2% increase in average ticket"),
    "Q2 FY11": (7, "Comparable store sales increased 7%, driven by a 6% increase in traffic and a 1% increase in average ticket"),
    "Q3 FY11": (8, "Global comparable store sales increased 8%, driven by a 6% increase in traffic and a 2% increase in average ticket"),
    "Q4 FY11": (9, "Global comparable store sales increased 9% on a comparative 13-week basis"),
    "Q1 FY12": (9, "Global comparable store sales increased 9%, driven by a 7% increase in traffic and a 2% increase in average ticket"),
    "Q2 FY12": (7, "Global comparable store sales increased 7%, driven by a 6% increase in traffic and a 1% increase in average ticket"),
    "Q3 FY12": (6, "Global comparable store sales increased 6%"),
    "Q4 FY12": (6, "Global comparable store sales increased 6% driven by a 5% increase in traffic and a 1% increase in average ticket"),
    "Q1 FY13": (6, "Global comparable store sales grew 6%, driven by a 4% increase in traffic and a 2% increase in average ticket"),
    "Q2 FY13": (6, "Global comparable store sales grew 6%, driven by a 4% increase in traffic and a 2% increase in average ticket"),
    "Q3 FY13": (8, "Global comparable store sales grew 8% driven by 7% growth in traffic"),
    "Q4 FY13": (7, "Global comparable store sales grew 7% driven by a 5% increase in traffic"),
}
for q, (v, s) in COMPS.items():
    quote(R[q], s)
W53_Q4 = quote(R["Q4 FY10"], "Total net revenues increased 17.2% to $2.8 billion; on a 13-week basis, total net revenues increased 8.6% to $2.6 billion")

# the company's quarter figures excluding listed one-offs where a release reconciles them (the ACN rule): fiscal 2010's restructuring
# (both columns), Q1-Q3 FY11 (the year-ago restructuring), Q4 FY11 (the gain on sale of properties; the year-ago quarter as the Q4 FY10
# release states it excluding restructuring only, as the extra week is no one-off), Q4 FY12 (the year-ago Q4 FY11 gain)
REC_Q = {}
for q in ("Q1 FY10", "Q2 FY10", "Q3 FY10", "Q4 FY10", "Q1 FY11", "Q2 FY11", "Q3 FY11"):
    p = R[q]
    REC_Q[q] = dict(oi=row(p, "Operating income, as reported (GAAP)", 2, after=RQ), oi_adj=row(p, "Non-GAAP operating income", 2, after=RQ),
                    eps=row(p, "Diluted EPS, as reported (GAAP)", 2, after=RQ),
                    eps_adj=row(p, ("Non-GAAP diluted EPS", "Non-GAAP Diluted EPS"), 2, after=RQ))
REC_Q["Q4 FY11"] = dict(oi=REC11["oi"], oi_adj=REC11["oi_adj"], eps=REC11["eps"], eps_adj=REC11["eps_adj"])
REC_Q["Q4 FY12"] = dict(margin=row(R["Q4 FY12"], "Non-GAAP operating margin", 2, after=RQ),
                        eps_adj=row(R["Q4 FY12"], "Non-GAAP Diluted EPS", 2, after=RQ))
PREV_Q = {q: QUARTERS[i - 1] for i, q in enumerate(QUARTERS) if i}
PREV_Q["Q1 FY10"] = "Q4 FY09"
YA = {q: QUARTERS[i - 4] for i, q in enumerate(QUARTERS) if i >= 4}
BP = {p["quarter"]: p for p in BASE["prints"]}
for q in ("Q1 FY10", "Q2 FY10", "Q3 FY10", "Q4 FY10"):
    YA[q] = q[:3] + "FY09"
NEXT_MONTH = {1: "April", 2: "July", 3: "November", 4: "January"}
NOTES = {
    "Q4 FY10": f"a 14-week quarter against a 13-week one, as published ('{W53_Q4}')",
    "Q2 FY13": "'" + quote(R["Q2 FY13"], "Record Q2 EPS of $0.51 per share included a $0.03 non-routine gain on the sale of the company's equity "
                                         "in the joint venture that operates Starbucks stores in Mexico") + "' (no EPS figure without it is "
               "printed: the quarter stays GAAP)",
    "Q4 FY13": "'" + quote(R["Q4 FY13"], "Earnings per share increased 37% to $0.63 per share, including a $0.03 non-routine gain on the sale of "
                                         "Starbucks equity in Chile and Argentina joint ventures") + "' (no EPS figure without it is printed: "
               "the quarter stays GAAP)",
}
PRINTS = []
for q in QUARTERS:
    d = REL_DATA[q]
    qn, fy = int(q[1]), 2000 + int(q[-2:])
    sid, acc, pub, day, acc_t = REL[q]
    sales, sales0 = d["sales"][1][0] * 1000, d["sales"][1][1] * 1000
    pq = PREV_Q[q]
    prev_q = (REL_DATA[pq]["sales"][1][0] * 1000) if pq in REL_DATA else BP[pq]["raw"]["sales_k"]
    ya = YA[q]
    ya_sales = (REL_DATA[ya]["sales"][1][0] * 1000) if ya in REL_DATA else BP[ya]["raw"]["sales_k"]
    assert abs(ya_sales - sales0) <= 150.0, (q, "year-ago revenue", ya_sales, sales0)
    oi, oi0 = d["op"][1][0] * 1000, d["op"][1][1] * 1000
    eps, eps0 = d["eps"][1][0], d["eps"][1][1]
    oi_a, oi0_a, eps_a, eps0_a = oi, oi0, eps, eps0
    basis, rec_rows, extra = "GAAP", [], []
    if q in REC_Q and "oi" in REC_Q[q]:
        rc = REC_Q[q]
        assert rc["oi"][1][0] * 1000 == oi and rc["eps"][1][0] == eps, (q, "reconciliation against the statement")
        oi_a, eps_a = rc["oi_adj"][1][0] * 1000, rc["eps_adj"][1][0]
        if q == "Q4 FY11":     # the year-ago quarter excluding restructuring only, from the Q4 FY10 release
            assert rc["oi"][1][1] * 1000 == oi0
            oi0_a, eps0_a = REC10["oi_adj"][1][0] * 1000, REC10["eps_adj"][1][0]
            rec_rows = [rc[k][0] for k in ("oi", "oi_adj", "eps", "eps_adj")] + [REC10["oi_adj"][0], REC10["eps_adj"][0]]
            extra = [REL["Q4 FY10"][0]]
        else:
            assert rc["oi"][1][1] * 1000 == oi0 and rc["eps"][1][1] == eps0, (q, "year-ago reconciliation")
            oi0_a, eps0_a = rc["oi_adj"][1][1] * 1000, rc["eps_adj"][1][1]
            rec_rows = [rc[k][0] for k in ("oi", "oi_adj", "eps", "eps_adj")]
        basis = ("company's figures excluding listed one-offs (the gain on sale of properties; the year-ago quarter's restructuring charges)"
                 if q == "Q4 FY11" else "company's figures excluding restructuring charges")
    elif q == "Q4 FY12":       # the year-ago Q4 FY11 excluding its gain, as the Q4 FY11 release reconciles it
        rc = REC_Q[q]
        assert rc["eps_adj"][1][0] == REC11["eps_adj"][1][0] == 0.37 and rc["margin"][1][0] == 13.8
        assert REC11["oi"][1][0] * 1000 == oi0 and REC11["eps"][1][0] == eps0
        oi0_a, eps0_a = REC11["oi_adj"][1][0] * 1000, rc["eps_adj"][1][0]
        assert round(oi0_a / sales0 * 100, 1) == rc["margin"][1][0]
        rec_rows = [rc["margin"][0], rc["eps_adj"][0], REC11["oi_adj"][0]]
        extra = [REL["Q4 FY11"][0]]
        basis = "GAAP against the year-ago quarter excluding its non-routine gain (the company's figures)"
    stores, stores0 = d["stores"][1]
    comps, comps_s = COMPS[q]
    om, om0 = oi_a / sales * 100, oi0_a / sales0 * 100
    nq = qn % 4 + 1
    usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
    cash = (d["cash"][1][0] + sum(x[1][0] for x in d["sti"])) if d["cash"] else None
    debt = d["ltd"][1][0] if d["ltd"] else None
    raw = dict(sales_k=sales, sales_prior_k=sales0, sales_prev_q_k=prev_q, op_income_k=oi_a, op_income_prior_k=oi0_a,
               op_income_gaap_k=oi, op_income_gaap_prior_k=oi0, stores=stores, stores_prior=stores0, eps=eps_a, eps_prior=eps0_a,
               eps_gaap=eps, eps_gaap_prior=eps0)
    prv_src = REL[pq][0] if pq in REL else BP[pq]["source"]
    p = dict(quarter=q, fy=fy, q=qn, published=pub, source=sid, release=day,
             release_time=f"after the close on {day}: 8-K accepted {acc_t} ET; public before the open of the next trading day {pub}",
             period_end=PERIOD_END[q][0], raw=raw,
             rows=dict(sales=d["sales"][0], op=d["op"][0], eps=d["eps"][0], shares=d["shares"][0], stores=d["stores"][0],
                       **({"cash": [d["cash"][0]] + [x[0] for x in d["sti"]], "debt": [d["ltd"][0]]} if d["cash"] else {}),
                       **({"reconciliation": rec_rows} if rec_rows else {})),
             sales_prev_q_row={"source": prv_src, "row": REL_DATA[pq]["sales"][0] if pq in REL_DATA else BP[pq]["rows"]["sales"]},
             extra_sources=[prv_src] + extra,
             sales_b=round(sales / 1e6, 4), sales_pct=r1(pct(sales0, sales)), seq_pct=r1(pct(prev_q, sales)),
             comps_pct=comps, comps_quote=comps_s,
             stores=int(stores), stores_pct=r1(pct(stores0, stores)),
             op_margin=r2(om), op_margin_prior=r2(om0), op_margin_bp=r1((om - om0) * 100), basis=basis,
             eps_q=eps_a, eps_q_prior=eps0_a, eps_pct=r1((eps_a - eps0_a) / abs(eps0_a) * 100),
             diluted_shares_m=round(d["shares"][1][0], 3),
             cash_b=round(cash / 1e3, 4) if cash is not None else None, debt_b=round(debt / 1e3, 4) if debt is not None else None,
             sales_note=(f"total net revenues ${sales / 1000:,.1f}M vs ${sales0 / 1000:,.1f}M a year earlier, ${prev_q / 1000:,.1f}M the "
                         "quarter before"),
             comps_note=f"consolidated comparable store sales {comps:+d}% ('{comps_s}')",
             stores_note=f"stores open {int(stores):,} vs {int(stores0):,} a year earlier (the release's store data)",
             eps_note=(f"diluted EPS {usd(eps_a)} vs {usd(eps0_a)}" + (f" excluding listed one-offs (GAAP {usd(eps)} vs {usd(eps0)})"
                                                                     if (eps_a, eps0_a) != (eps, eps0) else " (GAAP)")),
             margin_note=(f"operating margin {om:.2f}% vs {om0:.2f}%" + (f" excluding listed one-offs (GAAP {oi / sales * 100:.2f}% vs "
                                                                         f"{oi0 / sales0 * 100:.2f}%)" if (oi_a, oi0_a) != (oi, oi0) else " (GAAP)")),
             shares_note=f"diluted shares {d['shares'][1][0]:,.1f}M",
             debt_note=(f"long-term debt ${debt / 1e3:.3f}B, no short-term borrowings in the balance sheet" if debt is not None else
                        "no balance sheet in the release"),
             next_print=f"Q{nq} FY{(fy + (1 if qn == 4 else 0)) % 100:02d} print ({NEXT_MONTH[qn]})")
    if q in NOTES:
        p["note"] = NOTES[q]
    PRINTS.append(p)
# the 8-K of 2013-11-13 restates the Q4 FY13 quarter for the Kraft award; the company's figures excluding it equal the release's
assert REC13["eps_adj"][1][0] == PRINTS[-1]["eps_q"] and REC13["oi_adj"][1][0] * 1000 == PRINTS[-1]["raw"]["op_income_k"]
PRINTS[-1]["later_notes"] = [dict(published=OTHER["SB48"][2], source="SB48",
                                  note=(f"restated by the 8-K of 2013-11-13 for the Kraft arbitration award ('{KRAFT_Q}'): GAAP Q4 EPS "
                                        f"$({-REC13['eps'][1][0]:.2f}); the company's figures excluding the litigation charge, EPS "
                                        f"${REC13['eps_adj'][1][0]:.2f} and operating income ${REC13['oi_adj'][1][0]:,.1f}M, are the release's "
                                        "(the figures here are unchanged)"))]

# the Q4 prints' full years (each extends the history from its release until the 10-K)
for q, fy in (("Q4 FY10", 2010), ("Q4 FY11", 2011), ("Q4 FY12", 2012), ("Q4 FY13", 2013)):
    path = R[q]
    g = lambda lab: row(path, lab, 2, after=STMT, after_nth=2)
    d = {k: g(lab) for k, lab in (("sales", "Total net revenues"), ("op", ("Operating income",)), ("pre", ("Earnings before income taxes",)),
                                  ("tax", ("Income taxes",)),
                                  ("eps", ("Net earnings per common share - diluted", "Net earnings per common share — diluted")),
                                  ("sh", ("Weighted avg. shares outstanding - diluted", "Weighted avg. shares outstanding — diluted")))}
    s, s0 = d["sales"][1][0] * 1000, d["sales"][1][1] * 1000
    p = next(x for x in PRINTS if x["quarter"] == q)
    if fy in (2010, 2011):
        eps, oi = FY_ADJ[fy]["eps"], FY_ADJ[fy]["oi_k"]
        assert d["eps"][1][0] == FY_ADJ[fy]["gaap"] and d["op"][1][0] * 1000 == FIVE[fy][fy]["op_k"]
        nn = f"FY{fy % 100:02d} ${eps:.2f} from the {q} release, the company's figure excluding {FY_ADJ[fy]['what']} ('{FY_ADJ_Q[fy]}'; GAAP ${d['eps'][1][0]:.2f})"
        omn = f"FY{fy % 100:02d} operating income excluding {FY_ADJ[fy]['what']} ${oi / 1000:,.1f}M / revenue ${s / 1000:,.1f}M ({q} release)"
    else:
        eps, oi = d["eps"][1][0], d["op"][1][0] * 1000
        nn = f"FY{fy % 100:02d} diluted EPS ${eps:.2f} from the {q} release (GAAP)"
        omn = f"FY{fy % 100:02d} operating income ${oi / 1000:,.1f}M / revenue ${s / 1000:,.1f}M ({q} release)"
    p["fy_actual"] = dict(fy=fy, fy_label=f"FY{fy % 100:02d}", eps_normalized=eps, revenue_usd_b=round(s / 1e6, 6),
                          diluted_shares_m=round(d["sh"][1][0], 3), normalization_note=nn,
                          op_margin=r2(oi / s * 100), op_margin_note=omn,
                          pretax_margin=r2(d["pre"][1][0] * 1000 / s * 100),
                          pretax_margin_note=f"FY{fy % 100:02d} earnings before income taxes ${d['pre'][1][0]:,.1f}M / revenue ${s / 1000:,.1f}M ({q} release; GAAP)",
                          sales_growth=r1(pct(s0, s)), comps=FIVE[fy][fy]["comps"], stores=p["raw"]["stores"],
                          stores_growth=r1(pct(p["raw"]["stores_prior"], p["raw"]["stores"])),
                          tax_rate=round(d["tax"][1][0] / d["pre"][1][0], 3),
                          tax_note=f"FY{fy % 100:02d} income taxes ${d['tax'][1][0]:,.1f}M / pre-tax ${d['pre'][1][0]:,.1f}M",
                          rows=[d[k][0] for k in ("sales", "op", "pre", "tax", "eps", "sh")])
    # each Q4 release's year equals the 10-K that follows (fiscal 2013 before the award)
    assert abs(IS[fy][fy]["revenue_k"] - s) <= 0.5 and FIVE[fy][fy]["stores"] == p["raw"]["stores"], (fy, "Q4 vs 10-K")
    if fy != 2013:
        assert FIVE[fy][fy]["eps"] == d["eps"][1][0] and FIVE[fy][fy]["op_k"] == d["op"][1][0] * 1000, (fy, "Q4 vs 10-K")
    else:
        assert d["eps"][1][0] == FY_ADJ[2013]["eps"] and d["op"][1][0] * 1000 == FY_ADJ[2013]["oi_k"]
PRINTS[-1]["fy_actual_later"] = [dict(published=OTHER["SB48"][2], source="SB48",
                                               note=(f"restated by the 8-K of 2013-11-13 ('{KRAFT_GAAP_Q}'): FY13 stays "
                                                     f"${FY_ADJ[2013]['eps']:.2f}, the company's figure excluding the litigation charge "
                                                     f"('{FY_ADJ_Q[2013]}'; the ACN rule: GAAP $0.01 would fail the AAPL FY2002 test)"))]

# ── guides ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
GUIDES = []


def guide(q, fy, **fields):
    sid, acc, pub, day, acc_t = REL[q]
    g = dict(fy=fy, published=pub, source=sid, doc=f"{q} release")
    for k, v in fields.items():
        if k.endswith("_quote"):
            for x in (v if isinstance(v, list) else [v]):
                quote(R[q], x)
        g[k] = v
    GUIDES.append(g)
    return g


NG = "non-GAAP EPS excluding the expected restructuring charges, the figure without the announced items (the ACN rule)"
guide("Q1 FY10", 2010, eps_guide=[1.05, 1.08], eps_basis=NG, eps_gaap="GAAP $1.02 to $1.05 (display only)",
      eps_quote="The company now expects non-GAAP EPS in the range of $1.05 to $1.08, excluding approximately $0.03 of expected restructuring "
                "charges and including approximately $0.03 of additional EPS from the extra week in the fiscal fourth quarter, as fiscal 2010 "
                "is a 53-week year for Starbucks.",
      op_margin_guide_pct=[11.0, 12.0],
      margin_quote="The cumulative result of these expected margins is that consolidated non-GAAP operating margin will be in the range of 11% to 12%.",
      rev_words="mid-single digit revenue growth",
      rev_words_quote="The company is now targeting mid-single digit revenue growth, driven by modestly-positive comparable store sales growth, "
                      "a 53rd fiscal week, and approximately 300 planned net new stores.",
      note=("the consolidated non-GAAP operating margin range is the guided margin step, a level on the last full year's margin excluding "
            "the charges (the ACN rule; the 2008-2009 range had none in numbers); 'mid-single digit' revenue growth is words"))
guide("Q2 FY10", 2010, eps_guide=[1.19, 1.22], eps_basis=NG, eps_gaap="GAAP $1.16 to $1.19 (display only)",
      eps_quote="The company now expects non-GAAP EPS in the range of $1.19 to $1.22, excluding approximately $0.03 of expected restructuring "
                "charges and including approximately $0.04 from the extra week in the fiscal fourth quarter, as fiscal 2010 is a 53-week year for Starbucks.",
      op_margin_guide_pct=[12.0, 13.0],
      margin_quote="The cumulative result of these expected margins is that consolidated non-GAAP operating margin will be in the range of 12% to 13%.",
      rev_words="mid-single-digit revenue growth over the comparable 52-week period, high-single-digit with the 53rd week",
      rev_words_quote="The company is now targeting mid-single-digit revenue growth over the comparable 52-week period, and high-single-digit "
                      "revenue growth with the inclusion of a 53rd week, driven by mid-single-digit comparable store sales growth.")
guide("Q3 FY10", 2010, eps_guide=[1.22, 1.23], eps_basis=NG,
      eps_quote="The company now expects non-GAAP EPS of $1.22 to $1.23, excluding approximately $0.04 of expected restructuring charges and "
                "including approximately $0.05 from the extra week in the fiscal fourth quarter, as fiscal 2010 is a 53-week year for Starbucks.",
      margin_words="consolidated non-GAAP operating margin at the high end of the previously-stated range of 12% to 13%",
      margin_words_quote="Consolidated non-GAAP operating margin is expected to be at the high end of the previously-stated range of 12% to 13%.",
      note="'at the high end' of the 12% to 13% range is words: the range stands (the ACN words rule)")
STEP11 = "Consolidated non-GAAP operating margin improvement is expected to be approximately 50 to 100 basis points compared to FY10 non-GAAP operating margin."
guide("Q3 FY10", 2011, eps_guide=[1.36, 1.41], eps_basis="EPS as published ('No restructuring charges are anticipated in fiscal 2011.')",
      eps_quote="The company expects EPS of $1.36 to $1.41, reflecting 15% to 20% growth over fiscal 2010 non-GAAP EPS on a 52-week basis.",
      op_margin_step_bp=[50.0, 100.0], margin_quote=STEP11,
      rev_words="mid- to high-single-digit revenue growth",
      rev_words_quote="The company is targeting mid- to high-single-digit revenue growth, driven by low- to mid-single-digit comparable store sales growth.",
      note=("a later year's targets, read only once fiscal 2011 is the current year; the margin improvement over FY10's non-GAAP margin is a "
            "guided step on the last full year's margin excluding the charges"))
guide("Q4 FY10", 2011, eps_guide=[1.41, 1.47], eps_basis="EPS as published (no restructuring charges anticipated)",
      eps_quote="The company now expects EPS of $1.41 to $1.47, reflecting 15% to 20% growth over fiscal 2010 non-GAAP EPS on a 52-week basis.",
      op_margin_step_bp=[50.0, 100.0],
      margin_quote="Consolidated operating margin improvement is expected to be approximately 50 to 100 basis points compared to FY10 non-GAAP operating margin.",
      rev_words="mid-to-high single-digit revenue growth based on a 52-week comparable year",
      rev_words_quote="The company is targeting mid-to-high single-digit revenue growth based on a 52-week comparable year, driven by "
                      "low-to-mid single-digit comparable store sales growth.")
guide("Q1 FY11", 2011, eps_guide=[1.44, 1.47], eps_basis="EPS as published",
      eps_quote="The company now expects EPS of $1.44 to $1.47, reflecting 15% to 20% growth over fiscal 2010 non-GAAP EPS on a 52-week basis.",
      op_margin_step_bp=[50.0, 100.0],
      margin_quote="Consolidated operating margin improvement is expected to be approximately 50 to 100 basis points compared to FY10 non-GAAP operating margin.",
      rev_words="mid-to-high single-digit revenue growth based on a 52-week comparable year",
      rev_words_quote="The company is targeting mid-to-high single-digit revenue growth based on a 52-week comparable year, driven by "
                      "low-to-mid single-digit comparable store sales growth.")
guide("Q2 FY11", 2011, eps_guide=[1.46, 1.48], eps_basis="EPS as published",
      eps_quote="The company now expects EPS of $1.46 to $1.48, reflecting the high end of its target range of 15% to 20% growth over fiscal "
                "2010 non-GAAP EPS on a 52-week basis.",
      rev_words="high single-digit revenue growth based on a 52-week comparable year",
      rev_words_quote="The company is now targeting high single-digit revenue growth based on a 52-week comparable year, driven by mid "
                      "single-digit comparable store sales growth.")
guide("Q3 FY11", 2011, eps_guide=[1.50, 1.51], eps_basis="EPS as published",
      eps_quote="Starbucks now expects earnings per share in the range of $1.50 to $1.51, modestly above the previously communicated 15% to "
                "20% growth over fiscal 2010 non-GAAP EPS on a comparable 52-week basis.",
      rev_guide_pct=[10.0, 10.0],
      rev_quote="The company is now targeting fiscal 2011 revenue growth of approximately 10% on a comparable 52-week basis, driven by "
                "comparable store sales growth at the high end of its target range of 3% to 7%.",
      op_margin_step_bp=[50.0, 100.0],
      margin_quote="Including the impact from Borders store closures, Starbucks is now targeting full-year consolidated operating margin "
                   "improvement of 50 to 100 basis points over fiscal 2010 non-GAAP results.",
      note="'approximately 10% on a comparable 52-week basis' is a point, read as the year's revenue growth guide as stated")
guide("Q3 FY11", 2012, eps_growth=[15.0, 20.0],
      eps_quote="The company expects earnings per share growth in the range of 15% to 20%, consistent with its long-term outlook, and "
                "including the unfavorable impact of approximately $0.21 attributable to higher coffee costs.",
      rev_guide_pct=[10.0, 10.0],
      rev_quote="The company is targeting approximately 10% revenue growth, driven by mid-single-digit comparable store sales growth, 800 net "
                "new store openings, and strong growth in the CPG business.",
      op_margin_step_bp=[50.0, 100.0],
      margin_quote="Starbucks is targeting full-year operating margin improvement of 50 to 100 basis points on a consolidated basis, driven by "
                   "improvement in both the U.S. and International segments.",
      note="a later year's targets; the EPS growth has no published base yet (fiscal 2011 is not reported): no field")
guide("Q4 FY11", 2012, eps_guide=[1.75, 1.82], eps_basis="EPS as published (growth on FY11's $1.52 excluding the non-routine gains)",
      eps_quote="The company expects earnings per share of $1.75 to $1.82, representing 15% to 20% growth over the $1.52 EPS in FY11, "
                "excluding the non-routine gains, and consistent with its long-term outlook.",
      rev_guide_pct=[10.0, 10.0],
      rev_quote="The company continues to target approximately 10% revenue growth, driven by mid-single-digit comparable store sales growth, "
                "800 net new store openings, and strong growth in the CPG business.",
      op_margin_step_bp=[50.0, 100.0],
      margin_quote="Starbucks is maintaining its full-year operating margin improvement target of 50 to 100 basis points over FY11 non-GAAP "
                   "results on a consolidated basis.")
guide("Q1 FY12", 2012, eps_guide=[1.78, 1.82], eps_basis="EPS as published",
      eps_quote="Given the strong Q1 FY12 results, the company has raised its expectation for earnings per share to a range of $1.78 to $1.82, "
                "representing 17% to 20% growth over the $1.52 EPS in FY11, excluding the non-routine gains.",
      rev_guide_pct=[10.0, 10.0],
      rev_quote="The company continues to target approximately 10% revenue growth, driven by mid-single-digit comparable store sales growth, "
                "800 net new store openings, and strong growth in the CPG business.",
      op_margin_step_bp=[50.0, 100.0],
      margin_quote="Starbucks is maintaining its full-year operating margin improvement target of 50 to 100 basis points over FY11 non-GAAP "
                   "results on a consolidated basis.")
guide("Q2 FY12", 2012, eps_guide=[1.81, 1.84], eps_basis="EPS as published",
      eps_quote="Given the strong Q2 YTD FY12 results, the company has raised its expectation for earnings per share to a range of $1.81 to "
                "$1.84, representing 19% to 21% growth over the $1.52 EPS in FY11, excluding the FY11 non-routine gains.",
      rev_words="revenue growth in the low teens",
      rev_words_quote="The company is now targeting revenue growth in the low teens, driven by mid-single-digit comparable store sales "
                      "growth, 1,000 net new store openings, and continued strong growth in the Channel Development business.",
      op_margin_step_bp=[50.0, 100.0],
      margin_quote="Starbucks is maintaining its full-year operating margin improvement target of 50 to 100 basis points over FY11 non-GAAP "
                   "results on a consolidated basis.",
      note="'in the low teens' is words: the last numeric revenue guide (approximately 10%) stands (the ACN words rule)")
guide("Q3 FY12", 2012, quarter="Q4 FY12", q_rev_growth=[10.0, 12.0],
      q_rev_quote="Starbucks has updated its Q4 FY12 revenue growth target to a range of 10% - 12%, and Q4 EPS to a range of $0.44 to $0.45.",
      display="Q4 FY12 EPS $0.44 to $0.45 (a quarter: display only; no fiscal 2012 EPS figure is restated, so the $1.81 to $1.84 range stands)")
guide("Q3 FY12", 2013, eps_guide=[2.04, 2.14], eps_basis="EPS as published",
      eps_quote="Earnings per share of $2.04 to $2.14, representing growth of 15% - 20%",
      rev_guide_pct=[10.0, 13.0], rev_quote="Revenue growth of 10% - 13%",
      note="a later year's targets, read only once fiscal 2013 is the current year")
STEP13 = "The company now expects full-year consolidated operating margin improvement of approximately 100 basis points over FY12 results."
guide("Q4 FY12", 2013, eps_guide=[2.06, 2.15], eps_basis="EPS as published",
      eps_quote="Reflecting the strength of its global business and the pipeline of profitable growth initiatives, Starbucks is raising its "
                "earnings per share target to a rangeof $2.06 to $2.15, representing growth in the range of 15% - 20%, and consistent with its "
                "long-term outlook.",
      rev_guide_pct=[10.0, 13.0],
      rev_quote="Starbucks continues to target approximately 10% - 13% revenue growth, driven by mid-single-digit comparable store sales "
                "growth, approximately 1,300 net new store openings, and continued strong growth in the Channel Development business.",
      op_margin_step_bp=[100.0, 100.0], margin_quote=STEP13)
guide("Q1 FY13", 2013, eps_guide=[2.06, 2.15], eps_basis="EPS as published",
      eps_quote="Earnings per share of $2.06 to $2.15, representing growth in the range of 15% - 20%.",
      rev_guide_pct=[10.0, 13.0],
      rev_quote="Revenue growth of approximately 10% - 13%, driven by mid-single-digit comparable store sales growth, approximately 1,300 net "
                "new store openings, and continued strong growth in the Channel Development business.",
      op_margin_step_bp=[100.0, 100.0], margin_quote="Full-year consolidated operating margin improvement of approximately 100 basis points over FY12 results.")
guide("Q2 FY13", 2013, eps_guide=[2.12, 2.18], eps_basis="EPS as published",
      eps_quote="Starbucks has raised its full year earnings per share target to a range of $2.12 - $2.18, consisting of $0.50 - $0.53 in Q3 "
                "and $0.54 - $0.57 in Q4",
      rev_guide_pct=[10.0, 13.0], rev_quote="Revenue growth of approximately 10% - 13%",
      op_margin_step_bp=[100.0, 100.0], margin_quote="Full-year consolidated operating margin improvement of approximately 100 basis points over FY12 results")
guide("Q3 FY13", 2013, eps_guide=[2.22, 2.23], eps_basis="EPS as published (with the $0.06 of non-routine gains)",
      eps_quote="Full year earnings per share in the range of $2.22 to $2.23",
      display="Q4 FY13 EPS $0.59 to $0.60 and an operating margin improvement of approximately 100 basis points over Q4 FY12 (a quarter: display only)",
      display_quote=["Earnings per share in the range of $0.59 to $0.60, which includes a $0.03 gain on the Q4 sale of Starbucks equity in Argentina and Chile",
                     "Consolidated operating margin improvement of approximately 100 basis points over Q4 FY12"])
guide("Q3 FY13", 2014, eps_guide=[2.55, 2.65], eps_basis="EPS as published (growth stated on fiscal 2013 without its $0.06 of gains)",
      eps_quote="Earnings per share in the range of $2.55 to $2.65 representing growth of 18% to 22%, excluding combined gains of $0.06 per "
                "share in FY13 on the sale of Starbucks equity in Mexico, Argentina and Chile",
      rev_guide_pct=[10.0, 13.0], rev_quote="Revenue growth of approximately 10% to 13%",
      op_margin_step_bp=[150.0, 200.0], margin_quote="Consolidated operating margin improvement of approximately 150 to 200 basis points over FY13",
      note="a later year's targets, read only once fiscal 2014 is the current year")
guide("Q4 FY13", 2014, eps_guide=[2.55, 2.65], eps_basis="EPS as published",
      eps_quote="Earnings per share in the range of $2.55 to $2.65:",
      rev_words="revenue growth of 10% or greater", rev_words_quote="Revenue growth of 10% or greater",
      op_margin_step_bp=[150.0, 200.0],
      margin_quote="Consolidated operating margin improvement of approximately 150 to 200 basis points over FY13:",
      note="'10% or greater' is a one-sided bound (no field): the 10% to 13% range stands")
# the FY2010 ranges of the Q1 and Q2 FY10 releases also stand in each release's reconciliation table, the GAAP range beside the non-GAAP
for q, rng in (("Q1 FY10", ("EPS (GAAP) | 1.02 - 1.05", "Non-GAAP EPS | 1.05 - 1.08")),
               ("Q2 FY10", ("EPS (GAAP) | 1.16-1.19", "Non-GAAP EPS | 1.19-1.22"))):
    for s in rng:
        assert s in lines(R[q]), (q, s)
        note(R[q], s)
for g in GUIDES:
    assert g["published"] <= CUT

# ── dividends: each rate from the filing that first states it as declared ───────────────────────────────────────────────────────────
DIV = [dict(published=OTHER["SB47"][2], source="SB47", quarterly=0.10, annual=0.40,
            quote=quote(O["SB47"], "The quarterly dividend of $0.10 per share will be paid on April 23, 2010, to shareholders of record on the "
                                   "close of business on April 7, 2010.")),
       dict(published=REL["Q3 FY10"][2], source=REL["Q3 FY10"][0], quarterly=0.13, annual=0.52,
            quote=row(R["Q3 FY10"], "Cash dividends declared per share", 1, after=STMT)[0]),
       dict(published=REL["Q4 FY11"][2], source=REL["Q4 FY11"][0], quarterly=0.17, annual=0.68,
            quote=quote(R["Q4 FY11"], "The Board of Directors declared a cash dividend of $0.17 per share, a 31% increase from $0.13 per share")),
       dict(published=REL["Q4 FY12"][2], source=REL["Q4 FY12"][0], quarterly=0.21, annual=0.84,
            quote=quote(R["Q4 FY12"], "The Board of Directors declared a cash dividend of $0.21 per share, a 24% increase from $0.17 per share")),
       dict(published=REL["Q4 FY13"][2], source=REL["Q4 FY13"][0], quarterly=0.26, annual=1.04,
            quote=quote(R["Q4 FY13"], "The Board of Directors declared a cash dividend of $0.26 per share, an increase of 24%"))]
assert row(R["Q3 FY10"], "Cash dividends declared per share", 1, after=STMT)[1] == [0.13]
assert not any("dividend" in ln.lower() and "declar" in ln.lower() for ln in lines(R["Q2 FY10"]) if "0.13" in ln)
for d in DIV:
    assert d["annual"] == round(d["quarterly"] * 4, 2)

THEME = {"CLOUD": ("no FY2010-FY2013 10-K contains the word cloud (asserted): a coffee retailer is not the hardware, storage, database or "
                   "data-center outsourcing business the theme's scope names")}
POLICY = ("Starbucks' earnings releases print the fiscal-year targets: an EPS range (non-GAAP excluding restructuring charges for fiscal 2010, "
          "as published from fiscal 2011), revenue growth in words to the Q2 FY11 release and as figures from the Q3 FY11 release, a "
          "consolidated non-GAAP operating margin range for fiscal 2010 and an improvement in basis points over the last full year from "
          "fiscal 2011; the Q3 FY12 release adds a fourth-quarter revenue growth range. The 10-Ks' 'View Ahead' paragraphs repeat them in "
          "words (no field).")

# ── assemble: the base sheet unchanged, the new facts appended ───────────────────────────────────────────────────────────────────────
for fy in TENK:
    SRC[KID[fy]]["supports"] = (f"the fiscal {fy} history vintage (five-year data {fy - 4}-{fy}, statements {fy - 2}-{fy}), segments, the "
                                "Item 1, competition, listing and dividend sentences")
for q, (sid, *_r) in REL.items():
    SRC[sid].setdefault("supports", f"the {q} statement of earnings, store data, balance sheet (Q4 releases) and targets")
F = copy.deepcopy(BASE)
F["_doc"] = BASE["_doc"] + EXT + (" (retro/README.md, 'SBUX 2010-2013'; a full-data batch: www.sec.gov and data.sec.gov served a generic "
                                  "client name on 2026-12-03); every earlier fact unchanged.")
F["sources"].update(SRC)
F["fiscal_calendar"]["fy_ends"] = FY_ENDS
F["fiscal_calendar"]["fy_end_sources"] = FY_END_SRC
F["history_vintages"] += V
F["prints"] += PRINTS
F["guides"] += GUIDES
F["dividends"] += DIV
F["one_off_tests"].update({str(k): v for k, v in sorted(ONE_OFF.items())})
F["guidance_policy"] = POLICY
F["theme_reading"] = THEME
for k in ("listing", "price_basis", "splits", "rule_t", "events", "company_names", "distributions", "ticker", "fy2000_excluding_losses",
          "non_gaap_why", "comps_fy_quotes", "comps_10q_words"):
    assert F[k] == BASE0[k], k
for k in ("history_vintages", "prints", "guides", "dividends"):
    assert F[k][:len(BASE0[k])] == BASE0[k], k
assert all(F["sources"][k] == v for k, v in BASE0["sources"].items())
assert all(F["one_off_tests"][k] == v for k, v in BASE0["one_off_tests"].items())
assert all(F["fiscal_calendar"]["fy_ends"][k] == v for k, v in BASE0["fiscal_calendar"]["fy_ends"].items())
assert {k: v for k, v in F["fiscal_calendar"].items() if k not in ("fy_ends", "fy_end_sources")} == \
       {k: v for k, v in BASE0["fiscal_calendar"].items() if k not in ("fy_ends", "fy_end_sources")}
assert all(x["published"] >= "2010-01-01" for k in ("history_vintages", "prints", "guides", "dividends") for x in F[k][len(BASE0[k]):])
out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(DIR, "checklist_sbux_1013.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        same = fh.read() == out
    print("fact sheet matches" if same else "fact sheet DIFFERS")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
print(f"wrote {OUT}: +{len(V)} vintages, +{len(PRINTS)} prints, +{len(GUIDES)} guides, +{len(DIV)} dividends, +{len(SRC)} sources; "
      f"checklist {sum(map(len, CHECKLIST.values()))} strings")
for p in PRINTS:
    print(p["quarter"], p["published"], p["sales_pct"], p["comps_pct"], p["stores_pct"], p["eps_q"], p["eps_q_prior"], p["eps_pct"],
          p["op_margin"], p["op_margin_bp"], p.get("fy_actual", {}).get("eps_normalized"))
for v in V:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["prev_fy_op_margin"], v["tax_rate"])
