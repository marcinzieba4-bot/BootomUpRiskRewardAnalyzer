#!/usr/bin/env python3
"""
Extend retro/facts/SBUX.json with 2014-2017 (the facts public from 2014-01-01 to 2017-12-31) from Starbucks Corporation's own
filings (CIK 829224).

The 2008-2013 sheet (gen_sbux.py, then gen_sbux_1013.py) is the base: every earlier source, vintage, print, guide, dividend, split,
one-off test, the rule-T block and every other key are asserted unchanged, and this script only appends (the fiscal calendar gains the
year ends of fiscal 2014-2017, the splits the two-for-one split of 2015, the one-off tests fiscal 2014-2017; the readings of this
range go to keys of their own). As in the earlier generators, every raw figure is read from its labelled row of a named table in its
own filing (the row string is kept in the fact and written to the verbatim checklist), every rate and margin is computed here, never
typed, every identity a filing carries is asserted, and every quoted sentence is asserted word for word in its own filing. Only
filings accepted on or before 2017-12-31 are read. The downloads (keep them outside the repo, e.g. in the session scratchpad):

    python3 retro/tools/edgar.py index 829224 DIR
    python3 retro/tools/edgar.py fetch 829224 DIR --from 2007-04-01 --to 2009-11-01 --forms 8-K 10-K 10-Q 10-K/A 8-K/A
    python3 retro/tools/edgar.py fetch 829224 DIR --from 2009-11-01 --to 2014-01-31 --forms 8-K 10-K 10-Q 10-K/A 8-K/A
    python3 retro/tools/edgar.py fetch 829224 DIR --from 2013-12-01 --to 2017-12-31 --forms 8-K 10-K 10-Q 10-K/A 8-K/A
    python3 retro/tools/edgar.py fetch 829224 DIR --from 1996-01-01 --to 2007-06-30 --forms 10-K 10-K405 10-K/A
    python3 -I retro/generators/sbux/gen_sbux.py DIR                # the 2008-2009 sheet (byte for byte)
    python3 -I retro/generators/sbux/gen_sbux_1013.py DIR           # appends 2010-2013 (byte for byte)
    python3 -I retro/generators/sbux/gen_sbux_1417.py DIR           # appends 2014-2017; DIR/checklist_sbux_1417.json
    python3 -I retro/generators/sbux/gen_sbux_1417.py DIR --check   # compares with the committed sheet instead of writing it
    python3 -I retro/tools/verbatim.py DIR/checklist_sbux_1417.json

Run with python3 -I: the filings are untrusted input and are only read as text. The later ranges (2018-2021 and on) extend this sheet
with their own generator, appending to what this script writes (the sources here are SB53-SB87; the keys of this range end in _1417).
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
CUT = "2017-12-31"
EXT = " Extended to 2017 by retro/generators/sbux/gen_sbux_1417.py"
NEW_KEYS = ("guidance_policy_1417", "theme_reading_1417", "deals_text_1417", "split_reading_1417")

with open(OUT, encoding="utf-8") as fh:
    BASE = json.load(fh)
if CHECK or EXT in BASE["_doc"]:      # the committed sheet already holds this range: the base is its 2008-2013 part
    BASE = copy.deepcopy(BASE)
    BASE["sources"] = {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= 52}
    for k in ("history_vintages", "prints", "guides", "dividends"):
        BASE[k] = [x for x in BASE[k] if x["published"] < "2014-01-01"]
    BASE["splits"] = [s for s in BASE["splits"] if s["effective"] < "2014-01-01"]
    BASE["one_off_tests"] = {k: v for k, v in BASE["one_off_tests"].items() if int(k) <= 2013}
    BASE["fiscal_calendar"]["fy_ends"] = {y: e for y, e in BASE["fiscal_calendar"]["fy_ends"].items() if int(y) <= 2013}
    BASE["fiscal_calendar"]["fy_end_sources"] = {y: e for y, e in BASE["fiscal_calendar"]["fy_end_sources"].items() if int(y) <= 2013}
    for k in NEW_KEYS:
        BASE.pop(k, None)
    BASE["_doc"] = BASE["_doc"].split(EXT)[0]
BASE0 = copy.deepcopy(BASE)
assert BASE["sources"].keys() == {f"SB{i}" for i in range(1, 53)}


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


def label(ln):
    """A row's label without its footnote markers ('EPS — diluted(3,4)' -> 'EPS — diluted')."""
    return re.sub(r"\s*\(\d+(,\s*\d+)*\)\s*$", "", ln.split(" | ")[0].rstrip(". ").strip()).strip()


def row(path, lab, n, after=None, nth=1, before=None, after_nth=1):
    """The nth row whose label (footnote markers stripped) is one of `lab` with at least n numeric cells, after the after_nth line
    containing `after` (and before the next line containing `before`)."""
    ls = lines(path)
    start = 0
    if after:
        start = [i for i, ln in enumerate(ls) if after in ln][after_nth - 1]
    end = len(ls)
    if before:
        end = next((i for i in range(start + 1, len(ls)) if before in ls[i]), len(ls))
    k = 0
    labels = (lab,) if isinstance(lab, str) else lab
    for ln in ls[start:end]:
        if label(ln) not in labels:
            continue
        vals = cells(ln)
        if len(vals) < n:
            continue
        k += 1
        if k == nth:
            note(path, ln)
            return ln, vals[:n]
    raise AssertionError((path, lab, after, nth))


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


# ── sources (SB53 on) ────────────────────────────────────────────────────────────────────────────────────────────────────────────────
TENK = {  # fiscal year: (id, accession, published, acceptance ET)
    2014: ("SB53", "0000829224-14-000041", "2014-11-17", "2014-11-14 16:08"),
    2015: ("SB54", "0000829224-15-000038", "2015-11-13", "2015-11-12 16:26"),
    2016: ("SB55", "0000829224-16-000083", "2016-11-21", "2016-11-18 16:06"),
    2017: ("SB56", "0000829224-17-000049", "2017-11-20", "2017-11-17 16:10"),
}
REL = {  # quarter: (id, accession, published, release day, acceptance ET)
    "Q1 FY14": ("SB57", "0000829224-14-000004", "2014-01-24", "January 23, 2014", "2014-01-23 16:08"),
    "Q2 FY14": ("SB58", "0000829224-14-000016", "2014-04-25", "April 24, 2014", "2014-04-24 16:14"),
    "Q3 FY14": ("SB59", "0000829224-14-000026", "2014-07-25", "July 24, 2014", "2014-07-24 16:08"),
    "Q4 FY14": ("SB60", "0000829224-14-000037", "2014-10-31", "October 30, 2014", "2014-10-30 16:19"),
    "Q1 FY15": ("SB61", "0000829224-15-000003", "2015-01-23", "January 22, 2015", "2015-01-22 16:07"),
    "Q2 FY15": ("SB62", "0000829224-15-000014", "2015-04-24", "April 23, 2015", "2015-04-23 16:06"),
    "Q3 FY15": ("SB63", "0000829224-15-000026", "2015-07-24", "July 23, 2015", "2015-07-23 16:06"),
    "Q4 FY15": ("SB64", "0000829224-15-000034", "2015-10-30", "October 29, 2015", "2015-10-29 16:05"),
    "Q1 FY16": ("SB65", "0000829224-16-000046", "2016-01-22", "January 21, 2016", "2016-01-21 16:06"),
    "Q2 FY16": ("SB66", "0000829224-16-000059", "2016-04-22", "April 21, 2016", "2016-04-21 16:06"),
    "Q3 FY16": ("SB67", "0000829224-16-000070", "2016-07-22", "July 21, 2016", "2016-07-21 16:06"),
    "Q4 FY16": ("SB68", "0000829224-16-000078", "2016-11-04", "November 3, 2016", "2016-11-03 16:06"),
    "Q1 FY17": ("SB69", "0000829224-17-000002", "2017-01-27", "January 26, 2017", "2017-01-26 16:04"),
    "Q2 FY17": ("SB70", "0000829224-17-000017", "2017-04-28", "April 27, 2017", "2017-04-27 16:08"),
    "Q3 FY17": ("SB71", "0000829224-17-000033", "2017-07-28", "July 27, 2017", "2017-07-27 16:10"),
    "Q4 FY17": ("SB72", "0000829224-17-000044", "2017-11-03", "November 2, 2017", "2017-11-02 16:07"),
}
TENQ = {  # quarter: (id, accession, published, acceptance ET): the outlook paragraphs of the MD&A only (the releases print the quarters)
    "Q1 FY14": ("SB76", "0000829224-14-000008", "2014-01-29", "2014-01-28 16:09"),
    "Q2 FY14": ("SB77", "0000829224-14-000021", "2014-04-30", "2014-04-29 16:05"),
    "Q3 FY14": ("SB78", "0000829224-14-000030", "2014-07-30", "2014-07-29 16:08"),
    "Q1 FY15": ("SB79", "0000829224-15-000006", "2015-01-28", "2015-01-27 16:09"),
    "Q2 FY15": ("SB80", "0000829224-15-000017", "2015-04-29", "2015-04-28 17:26"),
    "Q3 FY15": ("SB81", "0000829224-15-000029", "2015-07-29", "2015-07-28 17:23"),
    "Q1 FY16": ("SB82", "0000829224-16-000049", "2016-01-27", "2016-01-26 16:08"),
    "Q2 FY16": ("SB83", "0000829224-16-000062", "2016-04-27", "2016-04-26 16:07"),
    "Q3 FY16": ("SB84", "0000829224-16-000074", "2016-07-28", "2016-07-27 16:33"),
    "Q1 FY17": ("SB85", "0000829224-17-000005", "2017-02-01", "2017-01-31 16:09"),
    "Q2 FY17": ("SB86", "0000829224-17-000021", "2017-05-03", "2017-05-02 16:14"),
    "Q3 FY17": ("SB87", "0000829224-17-000036", "2017-08-02", "2017-08-01 17:00"),
}
OTHER = {  # id: (accession, exhibit pattern, published, acceptance ET, title, supports)
    "SB73": ("0000829224-15-000009", "EX-99.1*.rows.txt", "2015-03-20", "2015-03-19 16:42",
             "Starbucks 8-K (Items 5.03, 8.01, 9.01), 2015-03-19: the two-for-one stock split and the fiscal 2015 EPS targets on a "
             "split-adjusted basis, exhibit 99.1",
             "the 2015 two-for-one split (record date March 30, split-adjusted trading from April 9, 2015); the fiscal 2015 GAAP EPS "
             "range of $1.77 to $1.79 on the split-adjusted basis (a guide)"),
    "SB74": ("0000829224-14-000033", "EX-99.1*.rows.txt", "2014-09-24", "2014-09-23 17:11",
             "Starbucks 8-K (Items 7.01, 9.01), 2014-09-23: the agreement to acquire the remaining 60.5% of Starbucks Coffee Japan, "
             "exhibit 99.1",
             "a pending acquisition (text only until the first tender step settles in Q1 FY15; the fiscal 2014 targets 'unchanged', "
             "words); Starbucks Japan in the figures from the Q1 FY15 release as published"),
    "SB75": ("0001193125-17-237393", "EX-99.1*.rows.txt", "2017-07-27", "2017-07-27 07:31",
             "Starbucks 8-K (Items 7.01, 9.01), 2017-07-27: the agreements to acquire the remaining 50% of the East China JV and to sell "
             "the 50% interest in the Taiwan JV, exhibit 99.1",
             "a pending acquisition and a pending sale (text only: neither closes by 2017-12-31)"),
}
SRC = {}
for fy, (sid, acc, pub, acc_t) in TENK.items():
    SRC[sid] = dict(published=pub, filed=et_filed(acc_t, pub), title=f"Starbucks 10-K for fiscal {fy}",
                    url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt")
for q, (sid, acc, pub, day, acc_t) in REL.items():
    SRC[sid] = dict(published=pub, filed=et_filed(acc_t, pub), title=f"Starbucks {q} earnings release (8-K exhibit 99.1)",
                    url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt")
for q, (sid, acc, pub, acc_t) in TENQ.items():
    SRC[sid] = dict(published=pub, filed=et_filed(acc_t, pub), title=f"Starbucks 10-Q for {q}",
                    url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt",
                    supports="the MD&A's fiscal-year outlook sentences (a guide where they state a number; words otherwise)")
for sid, (acc, pat, pub, acc_t, title, sup) in OTHER.items():
    SRC[sid] = dict(published=pub, filed=et_filed(acc_t, pub), title=title, url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt",
                    supports=sup)
assert not set(SRC) & set(BASE["sources"])
for s in SRC.values():
    assert s["published"] <= CUT
K = {fy: doc(acc, "tenk", "10-K__*.rows.txt") for fy, (sid, acc, *_r) in TENK.items()}
R = {q: doc(acc, "eightk", "EX-99.1*.rows.txt") for q, (sid, acc, *_r) in REL.items()}
O = {sid: doc(acc, "eightk", pat) for sid, (acc, pat, *_r) in OTHER.items()}
Q10 = {q: doc(acc, "tenq", "10-Q__*.rows.txt") for q, (sid, acc, *_r) in TENQ.items()}
KID = {fy: TENK[fy][0] for fy in TENK}
KPUB = {fy: TENK[fy][2] for fy in TENK}
SPLIT_DAY = "2015-04-09"          # Yahoo's split date: the first day of split-adjusted trading
POST = lambda pub: pub >= SPLIT_DAY

# ── the 2015 two-for-one split (the third `splits` record; Yahoo's date) ─────────────────────────────────────────────────────────────
SPLIT_Q = quote(O["SB73"], "Shareholders of record as of March 30, 2015 will receive one additional share for each share held on the record date. "
                           "The new shares will be payable on April 8, 2015. Starbucks common stock will begin trading on a split-adjusted basis "
                           "on April 9, 2015.")
SPLIT_10K = quote(K[2015], "All per-share data has been retroactively adjusted to give effect to the two-for-one stock split")
SPLITS = [dict(published=OTHER["SB73"][2], source="SB73", effective=SPLIT_DAY, ratio=2, label="two-for-one",
               note=(f"Yahoo's split event of {SPLIT_DAY} (2:1), the first trading day on the new basis; the 8-K of 2015-03-19: '{SPLIT_Q}' "
                     f"(the FY2015 10-K's selected data: '{SPLIT_10K} ...'; the Q2 FY15 release is the first earnings release on the new basis)"))]
SPLIT_READING = ("per-share facts published before 2015-04-09 (the FY2014 10-K, the Q1 FY14 to Q1 FY15 releases, the guides and the "
                 "dividend rates published before it, and every earlier vintage year) are divided by 2 on dates from 2015-04-09, share counts "
                 "multiplied by 2 (the shared on_basis helper); the 8-K of 2015-03-19 states its fiscal 2015 range on the split-adjusted basis "
                 "('split_basis': on the dates from 2015-03-20 to 2015-04-08 it is multiplied by 2, the share basis of those dates); prices "
                 "as traded (Yahoo's split-adjusted close x2 before 2015-04-09, x1 from it)")

# ── fiscal calendar: each year's end from the Q4 release that first states it ───────────────────────────────────────────────────────
FY_ENDS, FY_END_SRC = dict(BASE["fiscal_calendar"]["fy_ends"]), dict(BASE["fiscal_calendar"]["fy_end_sources"])
for fy, q, words, iso in ((2014, "Q4 FY14", "52-week fiscal year ended September 28, 2014", "2014-09-28"),
                          (2015, "Q4 FY15", "52-week fiscal year ended September 27, 2015", "2015-09-27"),
                          (2016, "Q4 FY16", "53-week fiscal year ended October 2, 2016", "2016-10-02"),
                          (2017, "Q4 FY17", "52-week fiscal year ended October 1, 2017", "2017-10-01")):
    quote(R[q], words)
    FY_ENDS[str(fy)] = iso
    FY_END_SRC[str(fy)] = REL[q][0]
W53 = quote(K[2016], "The fiscal year ended on October 2, 2016 included 53 weeks, with the extra week falling in our fourth fiscal quarter.")

# ── five-year selected data of the FY2014-FY2017 10-Ks ──────────────────────────────────────────────────────────────────────────────
FIVE = {}
SEL = "Item 6. | Selected Financial Data"
for fy in TENK:
    path = K[fy]
    rev = row(path, "Total net revenues", 5, after=SEL)
    op = row(path, ("Operating income", "Operating income/(loss)"), 5, after=SEL)
    eps = row(path, "EPS — diluted", 5, after=SEL)
    comps = row(path, "Sales growth", 5, after="Percentage change in comparable store sales", nth=4)
    ls = lines(path)
    i = ls.index(comps[0])
    assert ls[i - 1].startswith("Consolidated"), (fy, "the fourth 'Sales growth' row is the consolidated one")
    stores = row(path, "Total", 5, after="Stores open at year end")
    years = list(range(fy, fy - 5, -1))
    FIVE[fy] = {y: dict(revenue_k=rev[1][i] * 1000, op_k=op[1][i] * 1000, eps=eps[1][i], comps=comps[1][i], stores=stores[1][i],
                        rows=[rev[0], op[0], eps[0], comps[0], stores[0]]) for i, y in enumerate(years)}
# the four 10-Ks agree where two report a year (revenue, comparable store sales, stores; EPS on the basis of each filing's date)
for a in TENK:
    for b in TENK:
        if a < b:
            for y in set(FIVE[a]) & set(FIVE[b]):
                assert FIVE[a][y]["revenue_k"] == FIVE[b][y]["revenue_k"] and FIVE[a][y]["comps"] == FIVE[b][y]["comps"], (a, b, y)
                assert FIVE[a][y]["stores"] == FIVE[b][y]["stores"], (a, b, y, "stores")
                ka = 2 if not POST(KPUB[a]) and POST(KPUB[b]) else 1
                assert abs(FIVE[a][y]["eps"] / ka - FIVE[b][y]["eps"]) <= 0.0051, (a, b, y, "eps")
# against the base sheet's FY2013 vintage: the FY2014 10-K reclassifies certain foodservice fees into revenues for fiscal 2012 and 2013
# (as published: the latest filing that reports a year wins); EPS, comparable store sales and stores are the same
V13 = BASE["history_vintages"][-1]
assert V13["published"] == "2013-11-19"
RECLASS = quote(K[2014], "For fiscal 2013 and 2012, we reclassified certain fees related to our US and Seattle's Best Coffee foodservice "
                         "operations, totaling $25.4 million and $22.7 million, respectively, from other operating expenses to foodservice "
                         "revenues included in CPG, foodservice and other net revenues.")
for y, d in ((2012, 22.7), (2013, 25.4)):
    assert abs(V13["revenue_usd_b"][str(y)] * 1e6 - (FIVE[2014][y]["revenue_k"] + d * 1000)) <= 60.0, (y, "the reclassification")
for y in (2010, 2011, 2012):
    assert abs(V13["revenue_usd_b"][str(y)] * 1e6 - FIVE[2014][y]["revenue_k"]) <= 60.0 or y == 2012, y
GAAP_EARLY = {2010: 1.24, 2011: 1.62, 2013: 0.01}
for y in (2010, 2011, 2012, 2013):
    assert FIVE[2014][y]["eps"] == GAAP_EARLY.get(y, V13["eps_normalized"].get(str(y))), y

# ── statements of earnings: revenue, pre-tax income, income taxes, diluted shares (three years each) ────────────────────────────────
IS = {}
for fy in TENK:
    path = K[fy]
    ls = lines(path)
    i_sh = next(i for i, ln in enumerate(ls) if ln.startswith("Weighted average shares outstanding:"))
    sh_ln = next(ln for ln in ls[i_sh:i_sh + 4] if ln.startswith("Diluted | "))
    note(path, sh_ln)
    blk = ls[i_sh - 34:i_sh]

    def g(labs):
        for ln in blk:
            if label(ln) in labs and len(cells(ln)) >= 3:
                note(path, ln)
                return ln, cells(ln)[:3]
        raise AssertionError((fy, labs))
    rev, pre, tax, ne = (g(("Total net revenues",)), g(("Earnings before income taxes", "Earnings/(loss) before income taxes")),
                         g(("Income taxes", "Income tax expense", "Income tax expense/(benefit)")),
                         g(("Net earnings attributable to Starbucks",)))
    IS[fy] = {y: dict(revenue_k=rev[1][i] * 1000, pretax_k=pre[1][i] * 1000, tax_k=tax[1][i] * 1000, ne_k=ne[1][i] * 1000,
                      diluted_shares_k=cells(sh_ln)[i] * 1000) for i, y in enumerate([fy, fy - 1, fy - 2])}
    IS[fy]["rows"] = [rev[0], pre[0], tax[0], sh_ln]
    for y in (fy, fy - 1, fy - 2):
        assert abs(IS[fy][y]["revenue_k"] - FIVE[fy][y]["revenue_k"]) <= 0.5, (fy, y)
# the FY2014 10-K's statement shares for fiscal 2012 and 2013 equal the base FY2013 vintage's (the same pre-split basis)
for y in (2012, 2013):
    assert abs(V13["diluted_shares_m"][str(y)] - IS[2014][y]["diluted_shares_k"] / 1000) < 0.05, y

# ── the company's figures excluding listed one-offs (the ACN rule, as decided for 2008-2013): fiscal 2014 only ────────────────────────
RQ = "RECONCILIATION OF SELECTED GAAP"
REC14 = dict(oi=row(R["Q4 FY14"], "Operating income/(loss), as reported (GAAP)", 2, after="Years Ended"),
             oi_adj=row(R["Q4 FY14"], "Non-GAAP operating income", 2, after="Years Ended"),
             eps=row(R["Q4 FY14"], "Diluted net earnings per share, as reported (GAAP)", 2, after="Years Ended"),
             eps_adj=row(R["Q4 FY14"], "Non-GAAP net earnings per share", 2, after="Years Ended"),
             credit=row(R["Q4 FY14"], "Litigation charge/(credit)", 2, after="Diluted net earnings per share, as reported (GAAP) | 2.71"),
             benefit=row(R["Q4 FY14"], "Net benefit from transactions in Q4 2014", 1, after="Diluted net earnings per share, as reported (GAAP) | 2.71"))
FY14_Q = quote(R["Q4 FY14"], "Earnings per share reached $2.71")
FY14_NG = quote(R["Q4 FY14"], "Non-GAAP EPS of $2.66 grew 21% over FY13 non-GAAP EPS")
FY14_WHAT = quote(R["Q4 FY14"], "The Q1, Q4 and full year fiscal 2014 non-GAAP financial measures provided in this release exclude")
assert (REC14["eps_adj"][1][0], REC14["eps"][1][0], REC14["oi"][1][0] * 1000) == (2.66, 2.71, FIVE[2014][2014]["op_k"])
FY14_NOTE = (f"FY14 $2.66, the company's figure excluding the Q1 litigation credit and the net benefit from the Q4 transactions ('{FY14_NG}', "
             f"Q4 FY14 release; GAAP $2.71, '{FY14_Q}')")
# the earlier years at the company's figures, carried as the base sheet decided them (in every vintage that holds the year)
ADJ = {}
for y in (2008, 2009, 2010, 2011, 2013):
    ys = str(y)
    ADJ[y] = dict(eps=V13["eps_normalized"][ys], src=V13["eps_sources"][ys], pub=V13["eps_published"][ys], note=V13["eps_notes"][ys],
                  gaap={2008: 0.43, 2009: 0.52, 2010: 1.24, 2011: 1.62, 2013: 0.01}[y])
ADJ[2014] = dict(eps=REC14["eps_adj"][1][0], src=REL["Q4 FY14"][0], pub=REL["Q4 FY14"][2], note=FY14_NOTE, gaap=REC14["eps"][1][0])
FY14_OI_K = REC14["oi_adj"][1][0] * 1000

# ── from fiscal 2015 the company's non-GAAP measures also remove recurring items: GAAP (the AVGO, PFE, V and SYK rule) ───────────────
AMORT_Q = quote(R["Q4 FY15"], "Includes ongoing amortization expense of acquired intangible assets and transaction and integration costs.")
AMORT_Q17 = quote(R["Q4 FY17"], "Includes ongoing amortization expense of acquired intangible assets associated with the acquisition and "
                                "post-acquisition integration costs, such as incremental information technology and compensation-related costs.")
JAPAN_GAIN = row(R["Q4 FY15"], "Starbucks Japan acquisition-related items - gain", 1, after="Diluted net earnings per share, as reported (GAAP) | 1.82")
NG = {fy: row(R[q], "Non-GAAP net earnings per share", 2, after=f"Diluted net earnings per share, as reported (GAAP) | {e}") for fy, q, e in ((2015, "Q4 FY15", "1.82"), (2016, "Q4 FY16", "1.90"), (2017, "Q4 FY17", "1.97"))}
assert [NG[y][1][0] for y in NG] == [1.58, 1.91, 2.06]
NONGAAP_WHY = (f"from fiscal 2015 the releases' non-GAAP EPS also removes the Starbucks Japan acquisition-related items, which include the "
               f"'ongoing amortization expense of acquired intangible assets' ('{AMORT_Q}', Q4 FY15 release; '{AMORT_Q17}', Q4 FY17 release), "
               "an expense that recurs, so fiscal 2015 on are GAAP (the AVGO, PFE, V and SYK rule; the non-GAAP FY15 $1.58, FY16 $1.91 and "
               "FY17 $2.06 shown only)")

# ── one-off tests on the years of the range: the per-share items each Q4 release lists, against the year's GAAP EPS ─────────────────
ONE_OFF = {}


def items(q, after, labs):
    out = []
    for lab in labs:
        ln, v = row(R[q], lab, 1, after=after)
        out.append([lab, v[0], ln])
    return out


YR = "Diluted net earnings per share, as reported (GAAP) |"
ONE_OFF[2014] = dict(items=items("Q4 FY14", YR + " 2.71", ("Litigation charge/(credit)", "Net benefit from transactions in Q4 2014")),
                     eps_gaap=2.71, source=REL["Q4 FY14"][0])
ONE_OFF[2015] = dict(items=items("Q4 FY15", YR + " 1.82", ("Starbucks Japan acquisition-related items - gain",
                                                          "Debt extinguishment-related items",
                                                          "Tax benefit from domestic manufacturing deduction")),
                     eps_gaap=1.82, source=REL["Q4 FY15"][0])
ONE_OFF[2016] = dict(items=items("Q4 FY16", YR + " 1.90", ("Income tax effect on Non-GAAP adjustments", "Other tax matters")),
                     eps_gaap=1.90, source=REL["Q4 FY16"][0])
ONE_OFF[2017] = dict(items=items("Q4 FY17", YR + " 1.97", ("Sale of Singapore retail operations", "Restructuring and impairment charges",
                                                          "Sale of Germany retail operations", "The Starbucks Foundation donation",
                                                          "Income tax effect on Non-GAAP adjustments")),
                     eps_gaap=1.97, source=REL["Q4 FY17"][0])
for y, d in ONE_OFF.items():
    # the listed items' per-share effects (the recurring Japan amortization line left out), charges positive, gains negative; the
    # year's EPS without them is GAAP plus their sum; the AAPL FY2002 test (charges) and its mirror (benefits) on half of it
    net = round(sum(i[1] for i in d["items"]), 2)
    without = round(d["eps_gaap"] + net, 2)
    d.update(items=[[a, b] for a, b, _c in d["items"]], rows=[c for _a, _b, c in d["items"]], net_per_share=net,
             eps_without=without, share_of_eps_without_pct=r1(abs(net) / without * 100),
             basis="per share, as each Q4 release's reconciliation lists the items (the recurring Japan amortization line left out)")
    assert abs(net) < without / 2, (y, "a year near the one-off tests needs its reading first")
assert ONE_OFF[2014]["eps_without"] == ADJ[2014]["eps"]

# ── vintages ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
OPEN = {}
for fy in TENK:
    ls = lines(K[fy])
    i = [j for j, ln in enumerate(ls) if ln == "General"][1]
    OPEN[fy] = quote(K[fy], ls[i + 1].split(". ")[0] + ".")
COMP = {2014: "Our primary competitors for coffee beverage sales are quick-service restaurants and specialty coffee shops.",
        2015: "Our primary competitors for coffee beverage sales are specialty coffee shops and quick-service restaurants.",
        2016: "Our primary competitors for coffee beverage sales are specialty coffee shops and quick-service restaurants.",
        2017: "Our primary competitors for coffee beverage sales are specialty coffee shops offering premium and artisanal products and experiences."}
QSR = {2014: "We continue to experience direct competition from large competitors in the US quick-service restaurant sector and the US "
             "ready-to-drink coffee beverage market, in addition to well-established companies in many international markets",
       **{fy: "We continue to experience direct competition from large competitors in the U.S. quick-service restaurant sector and the U.S. "
              "ready-to-drink coffee beverage market, in addition to well-established companies in many international markets"
          for fy in (2015, 2016, 2017)}}
LISTING = {2014: "Formed in 1985, Starbucks Corporation’s common stock trades on the NASDAQ Global Select Market (\"NASDAQ\") under the "
                 "symbol \"SBUX.\"",
           2015: "Formed in 1985, Starbucks Corporation’s common stock trades on the NASDAQ Global Select Market (\"NASDAQ\") under the "
                 "symbol \"SBUX.\"",
           2016: "Formed in 1985, Starbucks Corporation’s common stock trades on the NASDAQ Global Select Market (\"NASDAQ\") under the "
                 "symbol \"SBUX.\"",
           2017: "Formed in 1985, Starbucks Corporation’s common stock trades on the NASDAQ Global Select Market (“NASDAQ”) under the "
                 "symbol “SBUX.”"}
DIVPOL = {2014: "Future decisions to pay cash dividends continue to be at the discretion of the Board of Directors and will be dependent on "
                "our operating performance, financial condition, capital expenditure requirements, and other factors that the Board of "
                "Directors considers relevant.",
          2015: "Future decisions to pay cash dividends continue to be at the discretion of the Board of Directors and will be dependent on "
                "our operating performance, financial condition, capital expenditure requirements, and other factors that the Board of "
                "Directors considers relevant.",
          2016: "Future decisions to pay cash dividends continue to be at the discretion of the Board of Directors and will be dependent on "
                "our operating performance, financial condition, capital expenditure requirements and other factors that the Board of "
                "Directors considers relevant.",
          2017: "Future decisions to pay cash dividends continue to be at the discretion of the Board of Directors and will be dependent on "
                "our operating performance, financial condition, capital expenditure requirements and other factors that the Board of "
                "Directors considers relevant."}
ONLINE = "point-of-sale processing and payment in our stores and online"
CLIMATE17 = quote(K[2017], "The supply and price of coffee we purchase can also be affected by multiple factors in the producing countries, "
                           "such as weather (including the potential effects of climate change), natural disasters, crop disease, general "
                           "increase in farm inputs and costs of production, inventory levels and political and economic conditions")
for fy in TENK:
    for s in (COMP[fy], QSR[fy], LISTING[fy], DIVPOL[fy], ONLINE):
        quote(K[fy], s)
    t = text(K[fy]).lower()
    for w in ("cyclical", "cloud", "ecommerce", "streaming", "greenhouse", "oil and gas", "amazon"):
        assert w not in t, (fy, w)                    # none of these words appears in a 10-K of the range (asserted)
    assert t.count("e-commerce") == (fy == 2015), fy   # the FY2015 10-K's one e-commerce word is Starbucks' own online sales
    assert t.count("climate") == (2 if fy == 2017 else 0), fy   # the FY2017 10-K's two climate words are about its coffee supply
ECOM15 = quote(K[2015], "Total net revenues for All Other Segments increased $29 million over the prior year, primarily driven by higher "
                        "Seattle's Best Coffee® (approximately $23 million) and e-commerce (approximately $8 million) sales.")
DIV_ROW = {fy: row(K[fy], "Cash dividends declared per share", 5, after=SEL) for fy in TENK}


def theme_reads(fy):
    """Each live theme read on the vintage 10-K's own words (text only; the watch list stays empty)."""
    return {
        "ECOMMERCE": ((f"the FY{fy} 10-K's one e-commerce word is Starbucks' own online sales ('{ECOM15}'); " if fy == 2015 else
                       f"no FY{fy} 10-K sentence contains 'e-commerce', 'ecommerce' or 'Amazon' (asserted); ")
                      + f"'online' is Starbucks' own channel ('{ONLINE}'), and Starbucks' primary competitors are coffee shops and quick-service restaurants "
                      f"('{COMP[fy]}'): a coffee house's handcrafted beverages are not the goods e-commerce displaces from physical "
                      "retail, so out of scope"),
        "STREAMING": f"no FY{fy} 10-K contains the word streaming (asserted): a coffee retailer is not the linear television network or pay-television bundle the theme's scope names",
        "ENERGY_TRANSITION": ((f"the FY{fy} 10-K's climate words are about its coffee supply ('{CLIMATE17}'); " if fy == 2017 else
                               f"no FY{fy} 10-K contains the words climate, greenhouse or oil and gas (asserted); ")
                              + "Starbucks holds no oil, gas or coal reserves and no refinery, so out of scope"),
    }


SEG_HDR = {2014: ("Americas | EMEA | China /Asia Pacific | ChannelDevelopment | All Other Segments | SegmentTotal",
                  ["Americas", "EMEA", "China / Asia Pacific", "Channel Development"]),
           **{fy: ("Americas | China /Asia Pacific | EMEA | ChannelDevelopment | All Other Segments | SegmentTotal",
                   ["Americas", "China / Asia Pacific", "EMEA", "Channel Development"]) for fy in (2015, 2016, 2017)}}


def segments(fy):
    path = K[fy]
    hdr, names = SEG_HDR[fy]
    ls = lines(path)
    i0 = max(i for i, ln in enumerate(ls) if ln.startswith("(in millions) | " + hdr) or ln == hdr)
    note(path, ls[i0])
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


def margin_of(fy):
    st = IS[fy][fy]
    if fy == 2014:
        return r2(FY14_OI_K / st["revenue_k"] * 100), (f"FY14 operating income excluding the litigation credit and the Q4 transactions' costs "
                                                       f"${FY14_OI_K / 1000:,.1f}M / revenue ${st['revenue_k'] / 1000:,.1f}M (the Q4 FY14 release's "
                                                       f"reconciliation; GAAP {FIVE[fy][fy]['op_k'] / st['revenue_k'] * 100:.2f}%)")
    oi = FIVE[fy][fy]["op_k"]
    return r2(oi / st["revenue_k"] * 100), f"FY{fy % 100:02d} operating income ${oi / 1000:,.1f}M / revenue ${st['revenue_k'] / 1000:,.1f}M (FY{fy} 10-K; GAAP)"


def vintage(fy, prev):
    sid, pub = KID[fy], KPUB[fy]
    keep = list(range(fy - 9, fy + 1))
    eps, eps_src, eps_pub, rev, rev_src, sh, sh_src, notes = {}, {}, {}, {}, {}, {}, {}, {}
    for y in keep:
        ys = str(y)
        if y in FIVE[fy]:                     # the year from this 10-K's five-year data (the latest filing that reports it)
            e = FIVE[fy][y]["eps"]
            eps_src[ys], eps_pub[ys] = sid, pub
            if y in ADJ:                      # the company's figure excluding listed one-offs, from the release that first printed it
                k = 2 if POST(pub) and not POST(ADJ[y]["pub"]) else 1
                assert abs(e - ADJ[y]["gaap"] / k) <= 0.0051, (fy, y, e, ADJ[y]["gaap"])
                e, eps_src[ys], eps_pub[ys], notes[ys] = ADJ[y]["eps"], ADJ[y]["src"], ADJ[y]["pub"], ADJ[y]["note"]
            elif ys in prev["eps_normalized"]:
                k = 2 if POST(pub) and not POST(prev["eps_published"][ys]) else 1
                assert abs(e - prev["eps_normalized"][ys] / k) <= 0.0051, (fy, y)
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
    pre_k, tax_k = st["pretax_k"], st["tax_k"]
    adj = [y for y in sorted(ADJ) if str(y) in eps]
    v = dict(published=pub, sources=[sid] + sorted({*eps_src.values(), *rev_src.values(), *sh_src.values()} - {sid},
                                                   key=lambda s: int(s[2:])),
             fy_label=f"FY{fy % 100:02d}", company="Starbucks Corporation", exchange="Nasdaq",
             fiscal_year="ends on the Sunday closest to September 30", kind="DURABLE",
             why=(f"'{OPEN[fy]}' '{COMP[fy]}' '{QSR[fy]} ...' (FY{fy} 10-K); DURABLE: the 10-K does not call the business cyclical "
                  "(the word does not appear in it)"),
             business_line="specialty coffee: company-operated and licensed stores, packaged coffee and tea, ready-to-drink beverages",
             eps_normalized=eps, eps_sources=eps_src, eps_published=eps_pub, eps_notes=notes, revenue_usd_b=rev,
             revenue_sources=rev_src, diluted_shares_m=sh, shares_sources=sh_src,
             normalization=("diluted EPS before the cumulative effect of the FIN 47 accounting change (fiscal 2006), each year from the "
                            "latest filing that reports it (the five-year selected data), on the AS_OF share basis; "
                            + " and ".join(f"FY{y % 100:02d}" for y in adj) + " at the company's figures excluding listed one-offs (the "
                            "ACN rule: restructuring and other transformation charges in 2008-2010, the non-routine gains of 2011, the "
                            "Kraft arbitration charge of 2013, the litigation credit and the Q4 transactions of 2014), GAAP otherwise"
                            + ("; " + NONGAAP_WHY if fy >= 2015 else "")
                            + "; fiscal 2010" + (" and 2016 are 53-week years" if fy >= 2016 else " is a 53-week year") + ", as published"
                            + ("; fiscal 2012-2013 revenue as the FY2014 10-K reclassifies certain foodservice fees" if fy <= 2017 else "")),
             margin_signal_name="Operating margin change",
             prev_fy_op_margin=om, prev_fy_op_margin_note=om_note,
             prev_fy_sales_growth=r1(pct(FIVE[fy][fy - 1]["revenue_k"], five["revenue_k"])), prev_fy_comps=five["comps"],
             prev_fy_stores=five["stores"], prev_fy_stores_growth=r1(pct(FIVE[fy][fy - 1]["stores"], five["stores"])),
             prev_fy_pretax_margin=r2(pre_k / st["revenue_k"] * 100),
             prev_fy_pretax_margin_note=(f"FY{fy % 100:02d} earnings before income taxes ${pre_k / 1000:,.1f}M / revenue "
                                         f"${st['revenue_k'] / 1000:,.1f}M (FY{fy} 10-K; GAAP)"),
             tax_rate=round(tax_k / pre_k, 3),
             tax_note=f"FY{fy % 100:02d} income taxes ${tax_k / 1000:,.1f}M / earnings before income taxes ${pre_k / 1000:,.1f}M (FY{fy} 10-K)",
             fcf_b=round((cfo[1][0] + cap[1][0]) / 1e3, 3), fcf_label=f"FY{fy % 100:02d}",
             fcf_note=(f"net cash provided by operating activities ${cfo[1][0]:,.1f}M less additions to property, plant and equipment "
                       f"${-cap[1][0]:,.1f}M"),
             dividend_annual=DIV_ROW[fy][1][0],
             dividend_note=f"cash dividends declared per share ${DIV_ROW[fy][1][0]:.3f} in FY{fy % 100:02d} (FY{fy} 10-K: '{DIVPOL[fy]}')",
             groups=groups, groups_basis=f"FY{fy % 100:02d} segment revenue (FY{fy} 10-K)",
             cash_return_text=(f"repurchases ${-rep[1][0] / 1e3:.2f}B and dividends paid ${-dvp[1][0] / 1e3:.2f}B in FY{fy % 100:02d} (the cash "
                               "flow statement)"),
             rows=dict(five_year=five["rows"], statement=IS[fy]["rows"], segments=seg_rows, cfo=cfo[0], capex=cap[0], repurchase=rep[0],
                       dividends_paid=dvp[0], dividends_declared=DIV_ROW[fy][0]),
             listing_quote=LISTING[fy], published_note=f"FY{fy} 10-K", cloud_absent=True, theme_reads=theme_reads(fy))
    if fy == 2014:
        v["reclass_note"] = f"'{RECLASS}' (FY2014 10-K; the fiscal 2012 and 2013 revenues as reclassified, the latest filing that reports them)"
    return v


V = []
PREV = V13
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
    d = dict(sales=g("Total net revenues"), op=g(("Operating income", "Operating income/(loss)")),
             eps=g(("Net earnings per common share - diluted", "Net earnings/(loss) per common share - diluted")),
             shares=g("Weighted avg. shares outstanding - diluted"))
    ls = lines(path)
    tot = next(ln for ln in ls[next(i for i, ln in enumerate(ls) if "Stores open as of" in ln):] if ln.startswith("Total Company | "))
    note(path, tot)
    d["stores"] = (tot, cells(tot)[-2:])
    ic = next(i for i, ln in enumerate(ls) if ln.startswith("Comparable Store Sales(1) | Sales Growth"))
    crow = ls[ic + 1]
    assert re.match(r"Consolidated(\(\d\))? \| ", crow), (q, crow)
    note(path, crow)
    d["comps"] = (crow, int(cells(crow)[0]))
    d["period"] = next(ln for ln in ls if ln.startswith("Quarter Ended ") and re.search(r"\d{4}$", ln))
    if q.startswith("Q4"):
        d["cash"] = row(path, "Cash and cash equivalents", 2)
        d["sti"] = [row(path, "Short-term investments", 2)]
        d["ltd"] = [row(path, "Long-term debt", 2)] + ([row(path, "Current portion of long-term debt", 2)]
                                                     if any(label(ln) == "Current portion of long-term debt" for ln in ls) else [])
    else:
        assert not any(ln.startswith("Cash and cash equivalents |") for ln in ls), q
        d["cash"], d["sti"], d["ltd"] = None, [], []
    REL_DATA[q] = d

PERIOD_END = {"Q1 FY14": "2013-12-29", "Q2 FY14": "2014-03-30", "Q3 FY14": "2014-06-29", "Q4 FY14": "2014-09-28",
              "Q1 FY15": "2014-12-28", "Q2 FY15": "2015-03-29", "Q3 FY15": "2015-06-28", "Q4 FY15": "2015-09-27",
              "Q1 FY16": "2015-12-27", "Q2 FY16": "2016-03-27", "Q3 FY16": "2016-06-26", "Q4 FY16": "2016-10-02",
              "Q1 FY17": "2017-01-01", "Q2 FY17": "2017-04-02", "Q3 FY17": "2017-07-02", "Q4 FY17": "2017-10-01"}
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
for q, iso in PERIOD_END.items():
    y, m, dd = iso.split("-")
    assert REL_DATA[q]["period"] == f"Quarter Ended {MON[int(m) - 1]} {int(dd)}, {y}", (q, REL_DATA[q]["period"])
    note(R[q], REL_DATA[q]["period"])

# the company's quarter figures excluding listed one-offs where a release reconciles both columns, while the company's measure
# excludes only one-offs: Q4 FY14 (the Q4 transactions; the year-ago Kraft charge and Chile and Argentina gain). Q1-Q3 FY14 print no
# reconciliation of the quarter (GAAP); from Q1 FY15 the non-GAAP measures remove the recurring Japan amortization (GAAP).
REC_Q4 = dict(oi=row(R["Q4 FY14"], "Operating income/(loss), as reported (GAAP)", 2, after=RQ),
              oi_adj=row(R["Q4 FY14"], "Non-GAAP operating income", 2, after=RQ),
              eps=row(R["Q4 FY14"], "Diluted net earnings/(loss) per share, as reported (GAAP)", 2, after=RQ),
              eps_adj=row(R["Q4 FY14"], "Non-GAAP net earnings per share", 2, after=RQ))
for q in ("Q1 FY14", "Q2 FY14"):
    assert RQ not in text(R[q]), q
BP = {p["quarter"]: p for p in BASE["prints"]}
PREV_Q = {q: QUARTERS[i - 1] for i, q in enumerate(QUARTERS) if i}
PREV_Q["Q1 FY14"] = "Q4 FY13"
YA = {q: QUARTERS[i - 4] for i, q in enumerate(QUARTERS) if i >= 4}
for q in ("Q1 FY14", "Q2 FY14", "Q3 FY14", "Q4 FY14"):
    YA[q] = q[:3] + "FY13"
NEXT_MONTH = {1: "April", 2: "July", 3: "November", 4: "January"}
RECLASS_Q = quote(R["Q1 FY14"], "Prior period results have been corrected to reflect an immaterial reclassification of certain fees related to "
                                "our foodservice operations")
NOTES = {
    "Q1 FY14": ("'" + quote(R["Q1 FY14"], "a $20.2 million non-recurring benefit which contributed $0.02 to EPS related to the Q4 FY13 "
                                          "litigation charge") + "' (no reconciliation of the quarter is printed: the quarter stays GAAP)"),
    "Q2 FY14": ("'" + quote(R["Q2 FY14"], "Earnings per share grew to $0.56, up 17% excluding a $0.03 non-routine gain in the prior year Q2 "
                                          "related to the sale of the company's equity in its Mexico joint venture") + "' (no reconciliation "
                "of the quarter is printed: GAAP against GAAP)"),
    "Q1 FY15": ("'" + quote(R["Q1 FY15"], "EPS of $1.30 includes a gain on the acquisition of Starbucks Japan") + "' (Starbucks Japan "
                "consolidated from the first tender step, as published; GAAP, as the non-GAAP measure also removes the recurring Japan "
                "amortization)"),
    "Q4 FY16": "a 14-week quarter against a 13-week one, as published ('" + quote(R["Q4 FY16"], "14-week fiscal fourth quarter and 53-week "
                                                                                              "fiscal year ended October 2, 2016") + "')",
    "Q4 FY17": "a 13-week quarter against the 14-week Q4 FY16, as published ('" + quote(
        R["Q4 FY17"], "Excluding $412.4 million for the extra week in Q4 FY16, consolidated net revenues grew 8%") + "')",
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
    extra_note = None
    if fy == 2014:     # the year-ago quarters after the foodservice fee reclassification, as each fiscal 2014 release prints them
        assert 6000.0 <= ya_sales - sales0 <= 6500.0, (q, "the reclassification", ya_sales, sales0)
        extra_note = (f"the year-ago revenue as this release prints it, ${(ya_sales - sales0) / 1000:.1f}M below the year-ago release's "
                      f"('{RECLASS_Q}')")
    else:
        assert abs(ya_sales - sales0) <= 150.0, (q, "year-ago revenue", ya_sales, sales0)
    oi, oi0 = d["op"][1][0] * 1000, d["op"][1][1] * 1000
    eps, eps0 = d["eps"][1][0], d["eps"][1][1]
    oi_a, oi0_a, eps_a, eps0_a = oi, oi0, eps, eps0
    basis, rec_rows = "GAAP", []
    if q == "Q4 FY14":
        rc = REC_Q4
        assert rc["oi"][1] == d["op"][1] and rc["eps"][1] == d["eps"][1], (q, "reconciliation against the statement")
        oi_a, oi0_a, eps_a, eps0_a = rc["oi_adj"][1][0] * 1000, rc["oi_adj"][1][1] * 1000, rc["eps_adj"][1][0], rc["eps_adj"][1][1]
        rec_rows = [rc[k][0] for k in ("oi", "oi_adj", "eps", "eps_adj")]
        basis = ("company's figures excluding listed one-offs (the Q4 transactions; the year-ago quarter's Kraft litigation charge and "
                 "joint-venture gain)")
    stores, stores0 = d["stores"][1]
    comps = d["comps"][1]
    om, om0 = oi_a / sales * 100, oi0_a / sales0 * 100
    nq = qn % 4 + 1
    usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
    cash = (d["cash"][1][0] + sum(x[1][0] for x in d["sti"])) if d["cash"] else None
    debt = sum(x[1][0] for x in d["ltd"]) if d["ltd"] else None
    raw = dict(sales_k=sales, sales_prior_k=sales0, sales_prev_q_k=prev_q, op_income_k=oi_a, op_income_prior_k=oi0_a,
               op_income_gaap_k=oi, op_income_gaap_prior_k=oi0, stores=stores, stores_prior=stores0, eps=eps_a, eps_prior=eps0_a,
               eps_gaap=eps, eps_gaap_prior=eps0)
    prv_src = REL[pq][0] if pq in REL else BP[pq]["source"]
    p = dict(quarter=q, fy=fy, q=qn, published=pub, source=sid, release=day,
             release_time=f"after the close on {day}: 8-K accepted {acc_t} ET; public before the open of the next trading day {pub}",
             period_end=PERIOD_END[q], raw=raw,
             rows=dict(sales=d["sales"][0], op=d["op"][0], eps=d["eps"][0], shares=d["shares"][0], stores=d["stores"][0],
                       comps=d["comps"][0], period=d["period"],
                       **({"cash": [d["cash"][0]] + [x[0] for x in d["sti"]], "debt": [x[0] for x in d["ltd"]]} if d["cash"] else {}),
                       **({"reconciliation": rec_rows} if rec_rows else {})),
             sales_prev_q_row={"source": prv_src, "row": REL_DATA[pq]["sales"][0] if pq in REL_DATA else BP[pq]["rows"]["sales"]},
             extra_sources=[prv_src],
             sales_b=round(sales / 1e6, 4), sales_pct=r1(pct(sales0, sales)), seq_pct=r1(pct(prev_q, sales)),
             comps_pct=comps, comps_quote=d["comps"][0],
             stores=int(stores), stores_pct=r1(pct(stores0, stores)),
             op_margin=r2(om), op_margin_prior=r2(om0), op_margin_bp=r1((om - om0) * 100), basis=basis,
             eps_q=eps_a, eps_q_prior=eps0_a, eps_pct=r1((eps_a - eps0_a) / abs(eps0_a) * 100),
             diluted_shares_m=round(d["shares"][1][0], 3),
             cash_b=round(cash / 1e3, 4) if cash is not None else None, debt_b=round(debt / 1e3, 4) if debt is not None else None,
             sales_note=(f"total net revenues ${sales / 1000:,.1f}M vs ${sales0 / 1000:,.1f}M a year earlier, ${prev_q / 1000:,.1f}M the "
                         "quarter before"),
             comps_note=f"consolidated comparable store sales {comps:+d}% (the release's comparable store sales table: '{d['comps'][0]}')",
             stores_note=f"stores open {int(stores):,} vs {int(stores0):,} a year earlier (the release's store data)",
             eps_note=(f"diluted EPS {usd(eps_a)} vs {usd(eps0_a)}" + (f" excluding listed one-offs (GAAP {usd(eps)} vs {usd(eps0)})"
                                                                     if (eps_a, eps0_a) != (eps, eps0) else " (GAAP)")),
             margin_note=(f"operating margin {om:.2f}% vs {om0:.2f}%" + (f" excluding listed one-offs (GAAP {oi / sales * 100:.2f}% vs "
                                                                         f"{oi0 / sales0 * 100:.2f}%)" if (oi_a, oi0_a) != (oi, oi0) else " (GAAP)")),
             shares_note=f"diluted shares {d['shares'][1][0]:,.1f}M",
             debt_note=((f"long-term debt ${debt / 1e3:.3f}B" + (" including its current portion" if len(d["ltd"]) > 1 else "")
                         + ", no short-term borrowings in the balance sheet") if debt is not None else "no balance sheet in the release"),
             next_print=f"Q{nq} FY{(fy + (1 if qn == 4 else 0)) % 100:02d} print ({NEXT_MONTH[qn]})")
    notes = [NOTES[q]] if q in NOTES else []
    if extra_note:
        notes.append(extra_note)
    if notes:
        p["note"] = "; ".join(notes)
    PRINTS.append(p)

# the Q4 prints' full years (each extends the history from its release until the 10-K)
for q, fy in (("Q4 FY14", 2014), ("Q4 FY15", 2015), ("Q4 FY16", 2016), ("Q4 FY17", 2017)):
    path = R[q]
    g = lambda lab: row(path, lab, 2, after="Year Ended | Year Ended")
    d = {k: g(lab) for k, lab in (("sales", "Total net revenues"), ("op", ("Operating income", "Operating income/(loss)")),
                                  ("pre", ("Earnings before income taxes", "Earnings/(loss) before income taxes")),
                                  ("tax", ("Income taxes", "Income tax expense")),
                                  ("eps", ("Net earnings per common share - diluted",)),
                                  ("sh", ("Weighted avg. shares outstanding - diluted",)))}
    s, s0 = d["sales"][1][0] * 1000, d["sales"][1][1] * 1000
    p = next(x for x in PRINTS if x["quarter"] == q)
    if fy == 2014:
        eps, oi = ADJ[2014]["eps"], FY14_OI_K
        assert d["eps"][1][0] == ADJ[2014]["gaap"] and d["op"][1][0] * 1000 == FIVE[fy][fy]["op_k"]
        nn = f"{FY14_NOTE} (the Q4 FY14 release)"
        omn = f"FY14 operating income excluding the litigation credit and the Q4 transactions' costs ${oi / 1000:,.1f}M / revenue ${s / 1000:,.1f}M ({q} release)"
    else:
        eps, oi = d["eps"][1][0], d["op"][1][0] * 1000
        nn = (f"FY{fy % 100:02d} diluted EPS ${eps:.2f} from the {q} release (GAAP; the release's non-GAAP ${NG[fy][1][0]:.2f} also removes "
              "the recurring Japan amortization, shown only)")
        omn = f"FY{fy % 100:02d} operating income ${oi / 1000:,.1f}M / revenue ${s / 1000:,.1f}M ({q} release; GAAP)"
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
    # each Q4 release's year equals the 10-K that follows
    assert abs(IS[fy][fy]["revenue_k"] - s) <= 0.5 and FIVE[fy][fy]["stores"] == p["raw"]["stores"], (fy, "Q4 vs 10-K")
    assert FIVE[fy][fy]["eps"] == d["eps"][1][0] and FIVE[fy][fy]["op_k"] == d["op"][1][0] * 1000, (fy, "Q4 vs 10-K")
    assert abs(IS[fy][fy]["diluted_shares_k"] / 1000 - d["sh"][1][0]) < 0.05, (fy, "Q4 shares vs 10-K")

# ── guides ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
GUIDES = []


def guide(q, fy, **fields):
    if q in REL:
        sid, acc, pub, day, acc_t = REL[q]
        path, name = R[q], f"{q} release"
    elif q in TENK:            # the 10-K's MD&A 'View Ahead' paragraph
        sid, pub, path, name = KID[q], KPUB[q], K[q], f"the FY{q} 10-K"
    elif q.startswith("10-Q "):  # a 10-Q's MD&A outlook sentences
        sid, acc, pub, acc_t = TENQ[q[5:]]
        path, name = Q10[q[5:]], f"the {q[5:]} 10-Q"
    else:
        sid, pub, path, name = q, OTHER[q][2], O[q], f"the 8-K of {OTHER[q][3][:10]}"
    g = dict(fy=fy, published=pub, source=sid, doc=name)
    for k, v in fields.items():
        if k.endswith("_quote"):
            for x in (v if isinstance(v, list) else [v]):
                quote(path, x)
        g[k] = v
    GUIDES.append(g)
    return g


GAAP15 = ("GAAP, as published (the Starbucks Japan gain in; the non-GAAP range also removes the recurring amortization of the Japan "
          "acquired intangibles, so it is shown only)")
REV10 = "Revenue growth of 10% or greater"
# fiscal 2014
guide("Q1 FY14", 2014, eps_guide=[2.59, 2.67], eps_basis="EPS as published (the Q1 litigation credit in; no range without it is given)",
      eps_quote="Earnings per share now expected to be in the range of $2.59 to $2.67",
      op_margin_step_bp=[150.0, 200.0],
      margin_quote="Consolidated operating margin improvement of approximately 150 to 200 basis points over FY13",
      rev_words="revenue growth of 10% or greater", rev_words_quote=REV10,
      note="'10% or greater' is a one-sided bound (no field): the 10% to 13% range stands")
guide("Q2 FY14", 2014, eps_guide=[2.62, 2.68], eps_basis="EPS as published (the Q1 litigation credit in; no range without it is given)",
      eps_quote="Earnings per share now expected to be in the range of $2.62 to $2.68",
      op_margin_step_bp=[175.0, 200.0], margin_quote="Consolidated operating margin improvement now targeted at 175 to 200 basis points over FY13",
      rev_words="revenue growth of 10% or greater", rev_words_quote=REV10,
      note="'10% or greater' is a one-sided bound (no field): the 10% to 13% range stands")
guide("Q3 FY14", 2014, eps_guide=[2.65, 2.67],
      eps_basis="the range excluding the estimated net benefit of the non-GAAP adjustments, the figure without the announced items (the ACN rule)",
      eps_gaap="GAAP $2.70 to $2.72 (display only)",
      eps_quote="Earnings per share now expected to be in the range of $2.70 to $2.72; or $2.65 to $2.67 when excluding an estimated net "
                "benefit of $0.05 for certain FY14 non-GAAP adjustments.",
      op_margin_step_bp=[200.0, 200.0],
      margin_quote="Consolidated operating margin improvement now targeted at 200 bps over FY13, when excluding the Kraft litigation charge in fiscal 2013",
      display="Q4 FY14 EPS $0.76 to $0.78, or $0.73 to $0.75 excluding a $0.03 estimated net benefit (a quarter: display only)",
      display_quote="Q4 EPS now in the range of $0.76 to $0.78; or $0.73 to $0.75 when excluding a $0.03 estimated net benefit")
# fiscal 2015
guide("Q3 FY14", 2015, eps_growth=[15.0, 20.0],
      eps_quote="Earnings per share growth of 15%-20% over FY14 calculated based on non-GAAP earnings per share",
      rev_words="revenue growth of 10% or greater", rev_words_quote=REV10,
      note=("a later year's targets, read only once fiscal 2015 is the current year; the EPS growth has no published base yet (fiscal 2014 "
            "is not reported) and '10% or greater' is a one-sided bound: no field"))
guide("Q4 FY14", 2015, eps_guide=[3.42, 3.54], eps_basis=GAAP15,
      eps_quote="Earnings per share on a GAAP basis expected to be in the range of $3.42 to $3.54; EPS on a non-GAAP basis expected to be in "
                "the range of $3.08 to $3.13.",
      rev_guide_pct=[16.0, 18.0],
      rev_quote="Revenue growth now expected to be 16% - 18%, including over $1 billion in incremental revenue from the planned acquisition "
                "of Starbucks Japan",
      margin_words="non-GAAP operating margin flat to up slightly; the GAAP margin mildly diluted by the planned Japan acquisition",
      margin_words_quote="The planned Starbucks Japan acquisition is expected to be mildly dilutive to consolidated operating margin on a GAAP "
                         "basis versus FY14; non-GAAP operating margin is expected to be flat to up slightly over prior year non-GAAP operating margin",
      note=("the revenue range includes the then pending Starbucks Japan acquisition, the only range given (used as published: the "
            "pending-deal rule applies where a figure without the deal is also stated)"))
guide(2014, 2015, rev_guide_pct=[16.0, 18.0],
      rev_quote="For fiscal 2015, we expect revenue growth of 16% to 18%, including 6% to 7% of incremental growth from the acquisition of "
                "Starbucks Japan.",
      eps_words="strong EPS growth, in part from the anticipated Japan gain (no range in the 10-K: the release's range stands)",
      eps_words_quote="We expect strong EPS growth in fiscal 2015, due in part to an anticipated acquisition-related gain of approximately "
                      "$325 million to $375 million after-tax, or $0.43 to $0.49 per share, resulting from a fair value adjustment of our "
                      "current 39.5% ownership interest in Starbucks Japan.",
      margin_words="consolidated operating margin to decline slightly",
      margin_words_quote="We expect consolidated operating margin to decline slightly in fiscal 2015 when compared to our fiscal 2014 results",
      note="the 10-K's 'View Ahead' repeats the release's revenue range; its EPS and margin words give no field")
guide("Q1 FY15", 2015, eps_guide=[3.53, 3.58], eps_basis=GAAP15,
      eps_quote="Full year FY15 GAAP EPS is now expected to be in the range of $3.53 to $3.58",
      rev_guide_pct=[16.0, 18.0], rev_quote="Revenue growth of 16% - 18%",
      margin_words="GAAP operating margin mildly dilutive versus FY14",
      margin_words_quote="GAAP operating margin is expected to be mildly dilutive versus FY14 due to the impact of our ownership change in Starbucks Japan")
guide("SB73", 2015, eps_guide=[1.77, 1.79], split_basis=SPLIT_DAY, eps_basis=GAAP15 + "; stated on the split-adjusted basis",
      eps_quote="On a split adjusted basis, the company’s previously communicated GAAP and non-GAAP earnings per share targets equate to GAAP "
                "EPS of $0.32 and a non-GAAP range of $0.32 to $0.33 for the second quarter of fiscal 2015, and a GAAP range of $1.77 to "
                "$1.79 and a non-GAAP range of $1.55 to $1.57 for the full fiscal year 2015.",
      note=("the range is stated on the split-adjusted basis of the split this 8-K announces ('split_basis'): until the split is "
            "effective it is read on the pre-split share basis"))
guide("Q2 FY15", 2015, eps_guide=[1.77, 1.79], eps_basis=GAAP15,
      eps_quote="Continue to expect full year EPS in the range of $1.77 to $1.79",
      rev_guide_pct=[16.0, 18.0], rev_quote="Full year revenue growth of 16% - 18%",
      op_margin_step_bp=[0.0, 0.0], margin_quote="GAAP operating margin is now expected to be flat to FY14",
      note="'flat to FY14' is a step of 0bp on the last full year's margin (the 'flat is 0' rule)")
guide("Q3 FY15", 2015, eps_guide=[1.77, 1.78], eps_basis=GAAP15,
      eps_quote="Now expect full year EPS in the range of $1.77 to $1.78",
      rev_guide_pct=[16.0, 18.0], rev_quote="Continue to expect full year revenue growth of 16% to 18%",
      op_margin_step_bp=[0.0, 0.0],
      margin_quote="Full year GAAP operating margin is still expected to be flat to FY14 due to the impact of the acquisition of Starbucks Japan")
# fiscal 2016 (a 53-week year)
REV16 = "Full year consolidated revenue growth of 10%+ on a 52 week basis, the 53rd week expected to add approximately 2%"
M16 = "FY16 operating margin is expected to increase slightly versus prior year"
GAAP16 = ("GAAP, as published (including the 53rd week; the non-GAAP range also removes the recurring amortization of the Japan acquired "
          "intangibles, so it is shown only)")
guide("Q4 FY15", 2016, eps_guide=[1.84, 1.86], eps_basis=GAAP16, eps_quote="GAAP EPS in the range of $1.84 to $1.86",
      rev_words="revenue growth of 10%+ on a 52 week basis", rev_words_quote=REV16,
      margin_words="operating margin to increase slightly", margin_words_quote=M16,
      note="'10%+' is a one-sided bound (no field): the latest quarter's revenue growth stands in")
guide(2015, 2016, rev_words="revenue growth in excess of 10%, the 53rd week contributing 2%",
      rev_words_quote="For fiscal 2016, we expect revenue growth in excess of 10%, driven by strong comparable store sales slightly above "
                      "the mid-single digits, the addition of approximately 1,800 net new stores, and a 53rd fiscal week, which is expected "
                      "to contribute an incremental 2% to our revenue growth rate.",
      eps_words="operating margin and EPS to increase slightly (no range in the 10-K: the release's range stands)",
      eps_words_quote="We expect consolidated operating margin and earnings per share to increase slightly in fiscal 2016 when compared to "
                      "our fiscal 2015 results",
      note="'in excess of 10%' is a one-sided bound and the rest words (no field)")
guide("Q1 FY16", 2016, eps_guide=[1.84, 1.86], eps_basis=GAAP16, eps_quote="GAAP EPS in the range of $1.84 to $1.86",
      rev_words="revenue growth of 10%+ on a 52 week basis", rev_words_quote=REV16,
      margin_words="operating margin to increase slightly", margin_words_quote=M16)
guide("Q2 FY16", 2016, eps_guide=[1.85, 1.86], eps_basis=GAAP16,
      eps_quote="GAAP EPS now expected to be in the range of $1.85 to $1.86 (from a range of $1.84 to $1.86)",
      rev_words="revenue growth of 10%+ on a 52 week basis", rev_words_quote=REV16,
      margin_words="operating margin to increase slightly", margin_words_quote=M16)
guide("Q3 FY16", 2016, eps_guide=[1.88, 1.89], eps_basis=GAAP16 + "; the Germany sale's gain in",
      eps_quote="GAAP EPS now expected to be in the range of $1.88 to $1.89 (up from a range of $1.85 to $1.86 due to the gain on the sale of "
                "our Germany retail operations in Q3 FY16)",
      rev_guide_pct=[10.0, 10.0],
      rev_quote="Full year consolidated revenue growth now expected to be approximately 10% on a 52 week basis (from 10%+), the 53rd week "
                "expected to add approximately 2%",
      margin_words="operating margin to increase slightly", margin_words_quote=M16,
      note=("'approximately 10% on a 52 week basis' is a point, read as the year's revenue growth guide as stated (the fiscal 2011 reading); "
            "the 53rd week's approximately 2% stays in these words"))
# fiscal 2017
GAAP17 = ("GAAP, as published (the non-GAAP range also removes the recurring amortization of the Japan acquired intangibles, so it is "
          "shown only)")
guide("Q4 FY16", 2017, eps_guide=[2.09, 2.11], eps_basis=GAAP17,
      eps_quote="GAAP EPS range of $2.09 to $2.11, non-GAAP EPS range of $2.12 to $2.14",
      rev_words="revenue growth in the double digits", rev_words_quote="Consolidated revenue growth in the double digits",
      note="'in the double digits' is words (no field): the latest quarter's revenue growth stands in")
guide(2016, 2017, eps_guide=[2.09, 2.11], eps_basis=GAAP17.replace("the non-GAAP range also removes", "the release's non-GAAP range also removes"),
      eps_quote="For fiscal 2017, we expect an effective tax rate of about 34%, and diluted net earnings per share to be in the range of "
                "$2.09 to $2.11.",
      rev_guide_pct=[10.0, 10.0],
      rev_quote=("After excluding the approximately $400 million of additional revenue attributed to the extra week in fiscal 2016, we expect "
                 "consolidated revenue growth to be approximately 10% for fiscal 2017 based on a comparable 52-week year."),
      display="fiscal 2017 revenue growth of approximately 8% against the 53-week fiscal 2016 (display only)",
      display_quote=("we expect consolidated revenue growth to be approximately 8% in fiscal 2017 when compared to our 53-week results in "
                     "fiscal 2016."),
      margin_words="consolidated operating margin to increase slightly",
      margin_words_quote="We plan for our consolidated operating margin to increase slightly in fiscal 2017 when compared to fiscal 2016.",
      note=("the 10-K states fiscal 2017 revenue growth both against the 53-week fiscal 2016 (approximately 8%) and on a comparable 52-week "
            "year (approximately 10%); the 52-week figure is read as the year's guide, as for fiscal 2011 and 2016"))
guide("Q1 FY17", 2017, eps_guide=[2.09, 2.11], eps_basis=GAAP17,
      eps_quote="Continue to expect GAAP EPS in the range of $2.09 to $2.11 and non-GAAP EPS in the range of $2.12 to $2.14",
      rev_guide_pct=[8.0, 10.0], rev_quote="Consolidated revenue growth now expected to be in the range of 8% to 10%")
guide("Q2 FY17", 2017, outlook_elsewhere="the release no longer contains targets (given on the call, which is not a filing)",
      outlook_elsewhere_quote="The company's earnings press release will no longer contain forward looking targets.",
      note=("no field and no withdrawal: the Q1 FY17 release's targets stand (the ADBE outlook-elsewhere reading; the conference calls "
            "are not filings)"))
guide("Q3 FY17", 2017, outlook_elsewhere="updates to the fiscal 2017 targets given on the call only",
      outlook_elsewhere_quote="The company will discuss updates to its Q4 and full year fiscal 2017 financial targets on its third quarter "
                              "fiscal 2017 earnings conference call today.",
      note="no field and no withdrawal: the Q1 FY17 release's targets stand")
# fiscal 2018
guide("Q4 FY17", 2018, outlook_elsewhere="the fiscal 2018 targets given on the call and the website only",
      outlook_elsewhere_quote="The company will introduce fiscal year 2018 financial targets during its Q4 FY17 earnings conference call "
                              "starting today at 2:00 p.m. Pacific Time.",
      display=("long-term targets in words and bounds (display only): 'Annual consolidated net revenue growth in the high single digits', "
               "'Annual earnings per share growth of 12% or greater'"),
      display_quote=["Annual consolidated net revenue growth in the high single digits", "Annual earnings per share growth of 12% or greater"],
      note="no fiscal 2018 figure in the release: the last full year's EPS stands and BASE is the latest quarter's revenue growth")
guide(2017, 2018, rev_words="revenue growth in the high single digits for the underlying business, plus 2 to 3 points from the strategic initiatives",
      rev_words_quote=("We expect revenue growth to be in the high single digits for the underlying business in fiscal 2018 driven by "
                       "comparable store sales and the opening of approximately 2,300 net new Starbucks stores globally."),
      display="an additional 2 to 3 points of revenue growth from the strategic initiatives (a component: display only)",
      display_quote="An additional 2 to 3 points of revenue growth is expected related to the aforementioned strategic initiatives.",
      eps_bound="diluted EPS growth in excess of 40%, largely from the anticipated gain of the pending East China acquisition",
      eps_bound_quote="Diluted earnings per share for fiscal 2018 is expected to grow in excess of 40% when compared to fiscal 2017, largely due "
                      "to the anticipated gain associated with the pending acquisition of East China.",
      note=("'in excess of 40%' is a one-sided bound and 'high single digits' words (no field): the last full year's EPS stands and BASE is "
            "the latest quarter's revenue growth"))
# the 10-Qs' outlook sentences (each a few days after its release; the same reading as the releases')
G10 = "diluted EPS as the 10-Q states it (GAAP, as the releases' ranges from fiscal 2015)"
guide("10-Q Q1 FY14", 2014, op_margin_step_bp=[150.0, 200.0],
      margin_quote="We expect full-year consolidated operating margin improvement of 150 to 200 basis points over fiscal 2013 when excluding the Kraft litigation charge")
guide("10-Q Q2 FY14", 2014, op_margin_step_bp=[175.0, 200.0],
      margin_quote="We expect full-year consolidated operating margin improvement of 175 to 200 basis points over fiscal 2013")
guide("10-Q Q3 FY14", 2014, op_margin_step_bp=[200.0, 200.0],
      margin_quote="We expect full-year consolidated operating margin improvement of 200 basis points over fiscal 2013")
guide("10-Q Q3 FY14", 2015, rev_words="revenue growth driven by mid-single digit comparable store sales growth and net new stores",
      rev_words_quote="we expect revenue growth driven by mid-single digit comparable store sales growth and approximately 1,600 net new store openings.",
      eps_words="EPS growth over fiscal 2014", eps_words_quote="We expect EPS growth over fiscal 2014 results",
      note="a later year's words, read only once fiscal 2015 is the current year (no field)")
guide("10-Q Q1 FY15", 2015, margin_words="consolidated operating margin to decline slightly",
      margin_words_quote="For fiscal 2015, we expect consolidated operating margin to decline slightly compared to fiscal 2014")
for q in ("Q2 FY15", "Q3 FY15"):
    guide("10-Q " + q, 2015, op_margin_step_bp=[0.0, 0.0],
          margin_quote="For fiscal 2015, we expect consolidated operating margin to be flat compared to fiscal 2014.",
          note="'flat compared to fiscal 2014' is a step of 0bp on the last full year's margin (the 'flat is 0' rule)")
guide("10-Q Q1 FY16", 2016, eps_guide=[1.84, 1.86], eps_basis=G10,
      eps_quote="we expect full year 2016 earnings per share to be in the range of $1.84 to $1.86",
      rev_words="revenue growth in excess of 10%, the 53rd week contributing 2%",
      rev_words_quote="For fiscal 2016, we expect revenue growth in excess of 10%",
      note="'in excess of 10%' is a one-sided bound (no field)")
guide("10-Q Q2 FY16", 2016, eps_guide=[1.85, 1.86], eps_basis=G10,
      eps_quote="full year 2016 earnings per share to be in the range of $1.85 to $1.86",
      rev_words="revenue growth in excess of 10%, the 53rd week contributing 2%",
      rev_words_quote="For fiscal 2016, we expect revenue growth in excess of 10%, with our 53rd fiscal week contributing an additional 2% to our growth rate.")
guide("10-Q Q3 FY16", 2016, eps_guide=[1.88, 1.89], eps_basis=G10,
      eps_quote="full year 2016 earnings per share to be in the range of $1.88 to $1.89",
      rev_guide_pct=[10.0, 10.0],
      rev_quote="For fiscal 2016, we expect revenue growth of approximately 10%, with our 53rd fiscal week contributing an additional 2% to our growth rate.",
      note="'approximately 10%, with our 53rd fiscal week contributing an additional 2%' read as the release's 10% on a 52-week basis")
guide("10-Q Q1 FY17", 2017, eps_guide=[2.09, 2.11], eps_basis=G10,
      eps_quote="earnings per share to be in the range of $2.09 to $2.11 for full year fiscal 2017",
      rev_guide_pct=[8.0, 10.0],
      rev_quote=("After adjusting for the 2% of additional revenue attributable to the extra week in fiscal 2016 and the approximate 1% of "
                 "anticipated unfavorable foreign currency translation for fiscal 2017, consolidated revenue growth is expected to be in the "
                 "range of 8% to 10%."),
      display="revenue growth 'in the mid-single-digits' against the 53-week fiscal 2016 (words, display only)",
      display_quote="For fiscal 2017, we expect consolidated revenue growth in the mid-single-digits when compared to our 53-week results in fiscal 2016.")
guide("10-Q Q2 FY17", 2017, eps_guide=[2.06, 2.10], eps_basis=G10,
      eps_quote="earnings per share to be in the range of $2.06 to $2.10 for fiscal 2017",
      rev_words="at the lower end of the 8% to 10% range",
      rev_words_quote="consolidated revenue growth is expected to be at the lower end of the range of 8% to 10%.",
      note=("the release of the same quarter contains no targets, but the 10-Q states the fiscal 2017 EPS range in numbers: a guide; "
            "'at the lower end of the range' is words, so the 8% to 10% range stands (the ACN words rule)"))
guide("10-Q Q3 FY17", 2017, eps_guide=[1.96, 1.97], eps_basis=G10 + "; the $0.07 of Teavana impairments in, as published",
      eps_quote="Earnings per share is expected to be in the range of $1.96 to $1.97 for fiscal 2017.",
      rev_words="at the lower end of the 8% to 10% range",
      rev_words_quote="consolidated revenue growth is expected to be at the lower end of our previously stated 8% to 10% range.",
      margin_words="excluding the impairments, slight operating margin improvement",
      margin_words_quote="When excluding the impacts of these charges, consolidated operating margin is expected to show slight improvement for fiscal 2017 compared to fiscal 2016.",
      display=("Q4 FY17 global comparable store sales growth of 3-4% (a component: display only); the range includes $0.07 of impairments "
               "(display only)"),
      display_quote=["Global comparable store sales growth for the fourth quarter of fiscal 2017 is now expected to be in the range of 3-4%",
                     "This includes the $0.07 impact from the goodwill and store asset impairments recorded in the third quarter of fiscal 2017"])
GUIDES.sort(key=lambda g: g["published"])
for g in GUIDES:
    assert g["published"] <= CUT
for fy in {g["fy"] for g in GUIDES}:      # each fiscal year's guides in the order of publication (the builder reads the latest)
    pubs = [g["published"] for g in GUIDES if g["fy"] == fy]
    assert pubs == sorted(pubs), fy

# ── dividends: each rate from the filing that first states it as declared (on the share basis of its date) ────────────────────────────
DIV = [dict(published=REL["Q4 FY14"][2], source=REL["Q4 FY14"][0], quarterly=0.32, annual=1.28,
            quote=quote(R["Q4 FY14"], "The Board of Directors declared a cash dividend of $0.32 per share, an increase of 23%")),
       dict(published=REL["Q4 FY15"][2], source=REL["Q4 FY15"][0], quarterly=0.20, annual=0.80,
            quote=quote(R["Q4 FY15"], "Board of Directors Approves a 25% Increase in the Quarterly Dividend to $0.20 Per Share")),
       dict(published=REL["Q4 FY16"][2], source=REL["Q4 FY16"][0], quarterly=0.25, annual=1.00,
            quote=quote(R["Q4 FY16"], "The Board of Directors declared a cash dividend of $0.25 per share, a 25% increase")),
       dict(published=REL["Q4 FY17"][2], source=REL["Q4 FY17"][0], quarterly=0.30, annual=1.20,
            quote=quote(R["Q4 FY17"], "Board Approves 20% Increase in Quarterly Dividend, to $0.30 Per Share"))]
for d in DIV:
    assert d["annual"] == round(d["quarterly"] * 4, 2)
# the Q1-Q3 FY14 releases declare the $0.26 rate first stated by the Q4 FY13 release; the Q2 FY15 release's $0.16 is the $0.32 rate on
# the split-adjusted basis (no new rate)
for q in ("Q1 FY14", "Q2 FY14", "Q3 FY14", "Q1 FY15"):
    assert row(R[q], "Cash dividends declared per share", 1, after=STMT)[1][0] in (0.26, 0.32), q
assert row(R["Q2 FY15"], "Cash dividends declared per share", 2, after=STMT)[1] == [0.16, 0.13]
quote(R["Q2 FY15"], "The Board of Directors declared a cash dividend of $0.16 per share")

THEME = {"ECOMMERCE": "read on each vintage 10-K (theme_reads): no FY2014-FY2017 10-K names e-commerce; out of scope",
         "STREAMING": "read on each vintage 10-K (theme_reads): no FY2014-FY2017 10-K names streaming; out of scope",
         "ENERGY_TRANSITION": "read on each vintage 10-K (theme_reads): Starbucks holds no reserves or refinery; out of scope",
         "CLOUD": "no FY2014-FY2017 10-K contains the word cloud (asserted); out of scope, as in 2010-2013"}
POLICY = ("Starbucks' earnings releases print the fiscal-year targets to the Q1 FY17 release: an EPS range (GAAP with the Q1 litigation "
          "credit for fiscal 2014, then the range excluding the estimated net benefit; GAAP from fiscal 2015, as the non-GAAP ranges also "
          "remove the recurring Japan amortization), revenue growth (16% to 18% for fiscal 2015, approximately 10% on a 52-week basis for "
          "fiscal 2016 from the Q3 FY16 release, 8% to 10% for fiscal 2017 from the Q1 FY17 release; '10% or greater', '10%+' and 'in the "
          "double digits' are bounds and words), a consolidated operating margin improvement in basis points for fiscal 2014 and 'flat' "
          "for fiscal 2015 (GAAP); from the Q2 FY17 release the releases contain no targets (given on the calls, not filed).")
DEALS = [dict(published=OTHER["SB74"][2], source="SB74",
              text=("'" + quote(O["SB74"], "Starbucks Corporation (Nasdaq: SBUX) today announced that it will acquire the remaining 60.5% share "
                                           "of Starbucks Coffee Japan, Ltd. (Starbucks Japan) that the company currently does not own through a "
                                           "two-step tender offer process") + "' (pending; in the figures from the Q1 FY15 release, as published)")),
         dict(published=OTHER["SB75"][2], source="SB75",
              text=("'" + quote(O["SB75"], "Starbucks Corporation (Nasdaq: SBUX) today announced entry into a definitive agreement to acquire "
                                           "the remaining 50% share of its East China (“East China JV”) business") + "' (pending: text "
                                           "only, as no filing read reports its close)"))]

# ── assemble: the base sheet unchanged, the new facts appended ───────────────────────────────────────────────────────────────────────
for fy in TENK:
    SRC[KID[fy]]["supports"] = (f"the fiscal {fy} history vintage (five-year data {fy - 4}-{fy}, statements {fy - 2}-{fy}), segments, the "
                                "Item 1, competition, listing and dividend sentences, and the live themes' words")
for q, (sid, *_r) in REL.items():
    SRC[sid].setdefault("supports", f"the {q} statement of earnings, comparable store sales, store data, balance sheet (Q4 releases) and targets")
F = copy.deepcopy(BASE)
F["_doc"] = BASE["_doc"] + EXT + (" (retro/README.md, 'SBUX 2014-2017'; a full-data batch: www.sec.gov and data.sec.gov served a generic "
                                  "client name on 2026-12-04); every earlier fact unchanged.")
F["sources"].update(SRC)
F["fiscal_calendar"]["fy_ends"] = FY_ENDS
F["fiscal_calendar"]["fy_end_sources"] = FY_END_SRC
F["history_vintages"] += V
F["prints"] += PRINTS
F["guides"] += GUIDES
F["dividends"] += DIV
F["splits"] += SPLITS
F["one_off_tests"].update({str(k): v for k, v in sorted(ONE_OFF.items())})
F["guidance_policy_1417"] = POLICY
F["theme_reading_1417"] = THEME
F["deals_text_1417"] = DEALS
F["split_reading_1417"] = SPLIT_READING
for k in ("listing", "price_basis", "rule_t", "events", "company_names", "distributions", "ticker", "fy2000_excluding_losses",
          "non_gaap_why", "comps_fy_quotes", "comps_10q_words", "guidance_policy", "theme_reading"):
    assert F[k] == BASE0[k], k
for k in ("history_vintages", "prints", "guides", "dividends", "splits"):
    assert F[k][:len(BASE0[k])] == BASE0[k], k
assert all(F["sources"][k] == v for k, v in BASE0["sources"].items())
assert all(F["one_off_tests"][k] == v for k, v in BASE0["one_off_tests"].items())
assert all(F["fiscal_calendar"]["fy_ends"][k] == v for k, v in BASE0["fiscal_calendar"]["fy_ends"].items())
assert {k: v for k, v in F["fiscal_calendar"].items() if k not in ("fy_ends", "fy_end_sources")} == \
       {k: v for k, v in BASE0["fiscal_calendar"].items() if k not in ("fy_ends", "fy_end_sources")}
assert all(x["published"] >= "2014-01-01" for k in ("history_vintages", "prints", "guides", "dividends") for x in F[k][len(BASE0[k]):])
out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(DIR, "checklist_sbux_1417.json"), "w", encoding="utf-8") as fh:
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
for y, d in ONE_OFF.items():
    print(y, d["net_per_share"], d["eps_without"], d["share_of_eps_without_pct"])
