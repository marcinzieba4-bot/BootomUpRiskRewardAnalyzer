#!/usr/bin/env python3
"""
Extend retro/facts/SBUX.json with 2018-2021 (the facts public from 2018-01-01 to 2021-12-31) from Starbucks Corporation's own
filings (CIK 829224).

The 2008-2017 sheet (gen_sbux.py, gen_sbux_1013.py, then gen_sbux_1417.py) is the base: every earlier source, vintage, print, guide,
dividend, split, one-off test, the rule-T block and every other key are asserted unchanged, and this script only appends (the fiscal
calendar gains the year ends of fiscal 2018-2021, the one-off tests fiscal 2018-2021; the readings of this range go to keys of their
own ending in _1821). As in the earlier generators, every raw figure is read from its labelled row of a named table in its own filing
(the row string is kept in the fact and written to the verbatim checklist), every rate and margin is computed here, never typed, every
identity a filing carries is asserted, and every quoted sentence is asserted word for word in its own filing. Only filings accepted
from 2018-01-01 to 2021-12-31 are read. The downloads (keep them outside the repo, e.g. in the session scratchpad):

    python3 retro/tools/edgar.py index 829224 DIR
    python3 retro/tools/edgar.py fetch 829224 DIR --from 2017-12-01 --to 2021-12-31 --forms 8-K 10-K 10-Q 10-K/A 8-K/A
    python3 -I retro/generators/sbux/gen_sbux_1821.py DIR           # appends 2018-2021; DIR/checklist_sbux_1821.json
    python3 -I retro/generators/sbux/gen_sbux_1821.py DIR --check   # compares with the committed sheet instead of writing it
    python3 -I retro/tools/verbatim.py DIR/checklist_sbux_1821.json

(The earlier generators need their own downloads, listed in gen_sbux_1417.py's docstring; this one reads only the 2018-2021 filings
and takes the 2008-2017 part from the committed sheet.) Run with python3 -I: the filings are untrusted input and are only read as text.
The later range (2022 on) extends this sheet with its own generator, appending to what this script writes (the sources here are
SB88-SB118; the keys of this range end in _1821).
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
LO, CUT = "2018-01-01", "2021-12-31"
EXT = " Extended to 2021 by retro/generators/sbux/gen_sbux_1821.py"
NEW_KEYS = ("guidance_policy_1821", "theme_reading_1821", "deals_text_1821", "fy2018_reading_1821", "unread_1821")
LAST_BASE_SRC = 87

with open(OUT, encoding="utf-8") as fh:
    BASE = json.load(fh)
if CHECK or EXT in BASE["_doc"]:      # the committed sheet already holds this range: the base is its 2008-2017 part
    BASE = copy.deepcopy(BASE)
    BASE["sources"] = {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= LAST_BASE_SRC}
    for k in ("history_vintages", "prints", "guides", "dividends"):
        BASE[k] = [x for x in BASE[k] if x["published"] < LO]
    BASE["one_off_tests"] = {k: v for k, v in BASE["one_off_tests"].items() if int(k) <= 2017}
    BASE["fiscal_calendar"]["fy_ends"] = {y: e for y, e in BASE["fiscal_calendar"]["fy_ends"].items() if int(y) <= 2017}
    BASE["fiscal_calendar"]["fy_end_sources"] = {y: e for y, e in BASE["fiscal_calendar"]["fy_end_sources"].items() if int(y) <= 2017}
    for k in NEW_KEYS:
        BASE.pop(k, None)
    BASE["_doc"] = BASE["_doc"].split(EXT)[0]
BASE0 = copy.deepcopy(BASE)
assert BASE["sources"].keys() == {f"SB{i}" for i in range(1, LAST_BASE_SRC + 1)}
assert all(x["published"] < LO for k in ("history_vintages", "prints", "guides", "dividends") for x in BASE[k])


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


# ── sources (SB88 on) ────────────────────────────────────────────────────────────────────────────────────────────────────────────────
TENK = {  # fiscal year: (id, accession, published, acceptance ET)
    2018: ("SB88", "0000829224-18-000052", "2018-11-19", "2018-11-16 16:44"),
    2019: ("SB89", "0000829224-19-000051", "2019-11-18", "2019-11-15 16:16"),
    2020: ("SB90", "0000829224-20-000078", "2020-11-13", "2020-11-12 16:59"),
    2021: ("SB91", "0000829224-21-000086", "2021-11-22", "2021-11-19 16:46"),
}
REL = {  # quarter: (id, accession, published, release day, acceptance ET)
    "Q1 FY18": ("SB92", "0000829224-18-000003", "2018-01-26", "January 25, 2018", "2018-01-25 16:08"),
    "Q2 FY18": ("SB93", "0000829224-18-000016", "2018-04-27", "April 26, 2018", "2018-04-26 16:08"),
    "Q3 FY18": ("SB94", "0000829224-18-000033", "2018-07-27", "July 26, 2018", "2018-07-26 16:07"),
    "Q4 FY18": ("SB95", "0000829224-18-000044", "2018-11-02", "November 1, 2018", "2018-11-01 16:14"),
    "Q1 FY19": ("SB96", "0000829224-19-000005", "2019-01-25", "January 24, 2019", "2019-01-24 16:11"),
    "Q2 FY19": ("SB97", "0000829224-19-000019", "2019-04-26", "April 25, 2019", "2019-04-25 16:11"),
    "Q3 FY19": ("SB98", "0000829224-19-000030", "2019-07-26", "July 25, 2019", "2019-07-25 16:11"),
    "Q4 FY19": ("SB99", "0000829224-19-000047", "2019-10-31", "October 30, 2019", "2019-10-30 16:15"),
    "Q1 FY20": ("SB100", "0000829224-20-000008", "2020-01-29", "January 28, 2020", "2020-01-28 16:12"),
    "Q2 FY20": ("SB101", "0000829224-20-000042", "2020-04-29", "April 28, 2020", "2020-04-28 16:10"),
    "Q3 FY20": ("SB102", "0000829224-20-000065", "2020-07-29", "July 28, 2020", "2020-07-28 16:09"),
    "Q4 FY20": ("SB103", "0000829224-20-000073", "2020-10-30", "October 29, 2020", "2020-10-29 16:14"),
    "Q1 FY21": ("SB104", "0000829224-21-000027", "2021-01-27", "January 26, 2021", "2021-01-26 16:07"),
    "Q2 FY21": ("SB105", "0000829224-21-000051", "2021-04-28", "April 27, 2021", "2021-04-27 16:08"),
    "Q3 FY21": ("SB106", "0000829224-21-000074", "2021-07-28", "July 27, 2021", "2021-07-27 16:39"),
    "Q4 FY21": ("SB107", "0000829224-21-000081", "2021-10-29", "October 28, 2021", "2021-10-28 16:13"),
}
TENQ = {  # quarter: (id, accession, published, acceptance ET): the MD&A's 'Fiscal 2018 — Financial Outlook for the Year' only
    "Q1 FY18": ("SB108", "0000829224-18-000009", "2018-02-01", "2018-01-31 16:12"),
    "Q2 FY18": ("SB109", "0000829224-18-000022", "2018-05-02", "2018-05-01 16:14"),
    "Q3 FY18": ("SB110", "0000829224-18-000037", "2018-08-01", "2018-07-31 16:18"),
}
# the 10-Qs of Q1 FY19 to Q3 FY21 have no outlook section (asserted below): read, no source
TENQ_NONE = {"Q1 FY19": "0000829224-19-000011", "Q2 FY19": "0000829224-19-000024", "Q3 FY19": "0000829224-19-000036",
             "Q1 FY20": "0000829224-20-000012", "Q2 FY20": "0000829224-20-000045", "Q3 FY20": "0000829224-20-000066",
             "Q1 FY21": "0000829224-21-000029", "Q2 FY21": "0000829224-21-000053", "Q3 FY21": "0000829224-21-000075"}
OTHER = {  # id: (accession, document pattern, published, acceptance ET, title, supports)
    "SB111": ("0001193125-18-001768", "8-K__*.rows.txt", "2018-01-04", "2018-01-03 17:19",
              "Starbucks 8-K (Items 2.01, 7.01), 2018-01-03: the completed acquisition of the remaining 50% of the East China JV",
              "the East China acquisition closed on December 31, 2017 (in the figures from the Q1 FY18 release, as published)"),
    "SB112": ("0000829224-18-000030", "EX-99.1*.rows.txt", "2018-06-20", "2018-06-19 16:08",
              "Starbucks 8-K (Items 7.01, 9.01), 2018-06-19: strategic priorities, the Q3 FY18 comparable store sales estimate and the "
              "dividend increase, exhibit 99.1",
              "the $0.36 quarterly dividend (declared); the Q3 FY18 comparable store sales estimate (a component: display only); the FY2018 "
              "guidance details given at an investor presentation (not filed: no field)"),
    "SB113": ("0001193125-18-154644", "EX-99.1*.rows.txt", "2018-05-08", "2018-05-07 17:02",
              "Starbucks 8-K (Items 1.01, 8.01, 9.01), 2018-05-07: the Global Coffee Alliance agreement with Nestlé, exhibit 99.1",
              "a pending transaction (text only until it closes)"),
    "SB114": ("0001193125-18-259482", "8-K__*.rows.txt", "2018-08-28", "2018-08-28 06:05",
              "Starbucks 8-K (Items 2.01, 7.01, 8.01, 9.01), 2018-08-28: the closing of the Nestlé transaction",
              "the Nestlé transaction closed on August 26, 2018 (in the figures from the Q4 FY18 release, as published); its stated EPS "
              "effect on the fiscal 2018 ranges (words: no field)"),
    "SB115": ("0000829224-20-000023", "EX-99.1*.rows.txt", "2020-03-06", "2020-03-05 16:27",
              "Starbucks 8-K (Items 7.01, 9.01), 2020-03-05: business update on COVID-19 in China, exhibit 99.1",
              "China's Q2 FY20 comparable store sales and revenue estimates and the EPS impact estimate (components: display only)"),
    "SB116": ("0000829224-20-000031", "EX-99.1*.rows.txt", "2020-04-09", "2020-04-08 17:01",
              "Starbucks 8-K (Items 2.02, 9.01), 2020-04-08: preliminary Q2 FY20 EPS and the withdrawal of the fiscal 2020 guidance, "
              "exhibit 99.1",
              "the withdrawal of the fiscal 2020 guidance ('withdrawn'); the preliminary Q2 FY20 EPS (a quarter: display only; no revenue "
              "estimate for the quarter is stated)"),
    "SB117": ("0000829224-20-000057", "EX-99.1*.rows.txt", "2020-06-10", "2020-06-10 07:56",
              "Starbucks 8-K (Items 7.01, 9.01), 2020-06-10: business update and preliminary fiscal 2020 EPS estimates, exhibit 99.1",
              "the fiscal 2020 GAAP EPS range (a guide); the Q3 and Q4 FY20 EPS estimates and segment comparable store sales (display only)"),
    "SB118": ("0001193125-21-004151", "EX-99.1*.rows.txt", "2021-01-08", "2021-01-07 16:05",
              "Starbucks 8-K (Items 5.02, 7.01, 9.01), 2021-01-07: the reaffirmation of the fiscal 2021 guidance, exhibit 99.1",
              "a reaffirmation in words (no field; the guidance it names from an investor day was not filed)"),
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
                    supports="the MD&A's 'Fiscal 2018 — Financial Outlook for the Year' (a guide where it states a number; words otherwise)")
for sid, (acc, pat, pub, acc_t, title, sup) in OTHER.items():
    SRC[sid] = dict(published=pub, filed=et_filed(acc_t, pub), title=title, url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt",
                    supports=sup)
assert not set(SRC) & set(BASE["sources"])
assert set(SRC) == {f"SB{i}" for i in range(LAST_BASE_SRC + 1, 119)}
for s in SRC.values():
    assert LO <= s["published"] <= CUT
K = {fy: doc(acc, "tenk", "10-K__*.rows.txt") for fy, (sid, acc, *_r) in TENK.items()}
R = {q: doc(acc, "eightk", "EX-99.1*.rows.txt") for q, (sid, acc, *_r) in REL.items()}
O = {sid: doc(acc, "eightk", pat) for sid, (acc, pat, *_r) in OTHER.items()}
Q10 = {q: doc(acc, "tenq", "10-Q__*.rows.txt") for q, (sid, acc, *_r) in TENQ.items()}
for q, acc in TENQ_NONE.items():      # read: no fiscal-year outlook section in these 10-Qs
    assert "Financial Outlook for the Year" not in text(doc(acc, "tenq", "10-Q__*.rows.txt")), q
for q in TENQ:
    assert "Fiscal 2018 — Financial Outlook for the Year" in text(Q10[q]), q
KID = {fy: TENK[fy][0] for fy in TENK}
KPUB = {fy: TENK[fy][2] for fy in TENK}
assert all(s["effective"] < LO for s in BASE["splits"])     # no split from 2018 to 2021 (Yahoo's series has none either)

# ── fiscal calendar: each year's end from the Q4 release that first states it ───────────────────────────────────────────────────────
FY_ENDS, FY_END_SRC = dict(BASE["fiscal_calendar"]["fy_ends"]), dict(BASE["fiscal_calendar"]["fy_end_sources"])
for fy, q, words, iso in ((2018, "Q4 FY18", "13-week fiscal fourth quarter and 52-week year ended September 30, 2018", "2018-09-30"),
                          (2019, "Q4 FY19", "13-week fiscal fourth quarter and 52-week fiscal year ended September 29, 2019", "2019-09-29"),
                          (2020, "Q4 FY20", "13-week fiscal fourth quarter ended September 27, 2020", "2020-09-27"),
                          (2021, "Q4 FY21", "14-week fiscal fourth quarter ended October 3, 2021", "2021-10-03")):
    quote(R[q], words)
    FY_ENDS[str(fy)] = iso
    FY_END_SRC[str(fy)] = REL[q][0]
W53 = quote(K[2021], "Fiscal year 2021 included 53 weeks, with the 53rd week falling in the fourth fiscal quarter.")

# ── five-year selected data of the FY2018-FY2020 10-Ks; the FY2021 10-K reserves Item 6 ─────────────────────────────────────────────
FIVE = {}
SEL = "Item 6. | Selected Financial Data"
SEL2 = "Item 6. Selected Financial Data"
for fy in (2018, 2019, 2020):
    path = K[fy]
    after = SEL if SEL in text(path) else SEL2
    rev = row(path, "Total net revenues", 5, after=after)
    op = row(path, ("Operating income", "Operating income/(loss)"), 5, after=after)
    eps = row(path, "EPS — diluted", 5, after=after)
    ls = lines(path)
    i0 = next(i for i, ln in enumerate(ls) if ln.startswith("Percentage change in comparable store sales"))
    ic = next(i for i in range(i0, i0 + 20) if ls[i] == "Consolidated")
    comps_ln = ls[ic + 1]
    assert label(comps_ln) == "Sales growth", (fy, comps_ln)
    note(path, comps_ln)
    comps = (comps_ln, cells(comps_ln)[:5])
    stores = row(path, "Total", 5, after="Stores open at year end")
    years = list(range(fy, fy - 5, -1))
    FIVE[fy] = {y: dict(revenue_k=rev[1][i] * 1000, op_k=op[1][i] * 1000, eps=eps[1][i], comps=comps[1][i], stores=stores[1][i],
                        rows=[rev[0], op[0], eps[0], comps[0], stores[0]]) for i, y in enumerate(years)}
assert "Item 6. [Reserved]" in text(K[2021])
# the FY2021 10-K: the statement of earnings' three years; the year's consolidated comparable store sales from the MD&A and its store
# count from Item 1's store summary
COMPS21_Q = quote(K[2021], "The growth in company-operated store revenue was driven by a 20% increase in comparable store sales")
STORES21 = row(K[2021], "Total", 6, after="Company-operated and Licensed Store Summary as of October 3, 2021")
assert STORES21[1][4] == 33833.0
# the five-year data agree where two 10-Ks report a year (no restatement, no split in the range)
for a in FIVE:
    for b in FIVE:
        if a < b:
            for y in set(FIVE[a]) & set(FIVE[b]):
                for k in ("revenue_k", "comps", "stores", "eps", "op_k"):
                    assert FIVE[a][y][k] == FIVE[b][y][k], (a, b, y, k)
# against the base sheet's FY2017 vintage (on the post-2015-split basis): revenue and EPS of fiscal 2014-2017
V17 = BASE["history_vintages"][-1]
assert V17["published"] == "2017-11-20" and V17["fy_label"] == "FY17"
for y in (2015, 2016, 2017):
    assert FIVE[2018][y]["eps"] == V17["eps_normalized"][str(y)], y
    assert abs(V17["revenue_usd_b"][str(y)] * 1e6 - FIVE[2018][y]["revenue_k"]) <= 60.0, y
assert FIVE[2018][2014]["eps"] == 1.35 and V17["eps_normalized"]["2014"] == 2.66   # GAAP $2.71 before the split; the company's $2.66 kept

# ── statements of earnings: revenue, operating income, pre-tax income, income taxes, diluted EPS and shares (three years each) ───────
IS = {}
for fy in TENK:
    path = K[fy]
    ls = lines(path)
    i_sh = max(i for i, ln in enumerate(ls) if ln.startswith("Weighted average shares outstanding:") and
               any(x.startswith("Diluted | ") for x in ls[i:i + 4]) and any(label(x) == "Total net revenues" for x in ls[i - 30:i]))
    sh_ln = next(ln for ln in ls[i_sh:i_sh + 4] if ln.startswith("Diluted | "))
    note(path, sh_ln)
    blk = ls[i_sh - 34:i_sh]

    def g(labs):
        for ln in blk:
            if label(ln) in labs and len(cells(ln)) >= 3:
                note(path, ln)
                return ln, cells(ln)[:3]
        raise AssertionError((fy, labs))
    rev, op, pre, tax, ne, eps = (g(("Total net revenues",)), g(("Operating income", "Operating income/(loss)")),
                                  g(("Earnings before income taxes", "Earnings/(loss) before income taxes")),
                                  g(("Income taxes", "Income tax expense", "Income tax expense/(benefit)")),
                                  g(("Net earnings attributable to Starbucks",)),
                                  g(("Earnings per share — diluted", "EPS — diluted", "Net earnings per common share — diluted")))
    IS[fy] = {y: dict(revenue_k=rev[1][i] * 1000, op_k=op[1][i] * 1000, pretax_k=pre[1][i] * 1000, tax_k=tax[1][i] * 1000,
                      ne_k=ne[1][i] * 1000, eps=eps[1][i], diluted_shares_k=cells(sh_ln)[i] * 1000)
              for i, y in enumerate([fy, fy - 1, fy - 2])}
    IS[fy]["rows"] = [rev[0], op[0], pre[0], tax[0], eps[0], sh_ln]
    for y in (fy, fy - 1, fy - 2):
        if fy in FIVE:
            assert abs(IS[fy][y]["revenue_k"] - FIVE[fy][y]["revenue_k"]) <= 0.5 and IS[fy][y]["eps"] == FIVE[fy][y]["eps"], (fy, y)
            assert abs(IS[fy][y]["op_k"] - FIVE[fy][y]["op_k"]) <= 0.5, (fy, y)
# the statements agree across the 10-Ks (no restatement of the years of the range)
for a in TENK:
    for b in TENK:
        if a < b:
            for y in {a, a - 1, a - 2} & {b, b - 1, b - 2}:
                for k in ("revenue_k", "op_k", "pretax_k", "tax_k", "eps", "diluted_shares_k"):
                    assert IS[a][y][k] == IS[b][y][k], (a, b, y, k)
FIVE[2021] = {y: dict(revenue_k=IS[2021][y]["revenue_k"], op_k=IS[2021][y]["op_k"], eps=IS[2021][y]["eps"],
                      rows=[IS[2021]["rows"][0], IS[2021]["rows"][1], IS[2021]["rows"][4]]) for y in (2021, 2020, 2019)}
FIVE[2021][2021].update(comps=20.0, stores=STORES21[1][4], rows=FIVE[2021][2021]["rows"] + [COMPS21_Q, STORES21[0]])
for y in (2019, 2020):
    for k in ("revenue_k", "op_k", "eps"):
        assert FIVE[2021][y][k] == FIVE[2020][y][k], (y, k)
for y in (2016, 2017, 2018):    # the FY2018 statement's shares equal the base FY2017 vintage's for 2016-2017 (one basis)
    if str(y) in V17["diluted_shares_m"] and y in IS[2018]:
        assert abs(V17["diluted_shares_m"][str(y)] - IS[2018][y]["diluted_shares_k"] / 1000) < 0.05, y

# ── GAAP from fiscal 2015 (as decided in 2014-2017): the releases' non-GAAP measures also remove the recurring amortization ──────────
AMORT_Q = {2018: quote(R["Q4 FY18"], "Includes transaction costs for the acquisition of our East China joint venture and the divestiture of our "
                                     "Taiwan joint venture; ongoing amortization expense of acquired intangible assets associated with the "
                                     "acquisition of our East China joint venture and Starbucks Japan"),
           2021: quote(R["Q4 FY21"], "Includes ongoing amortization expense of acquired intangible assets associated with the acquisition of "
                                     "East China and Starbucks Japan; and the related post-acquisition integration costs")}
REC_AFTER = {2018: ("Q4 FY18", "Diluted net earnings per share (GAAP) | 3.24"),
             2019: ("Q4 FY19", "Diluted net earnings per share, as reported (GAAP) | 2.92"),
             2020: ("Q4 FY20", "Diluted net earnings per share, as reported (GAAP) | 0.79"),
             2021: ("Q4 FY21", "Diluted net earnings per share, as reported (GAAP) | 3.54")}
NG = {fy: row(R[q], ("Non-GAAP net earnings per share", "Non-GAAP EPS"), 2, after=a) for fy, (q, a) in REC_AFTER.items()}
assert [NG[y][1][0] for y in NG] == [2.42, 2.83, 1.17, 3.24]
NONGAAP_WHY = (f"the releases' non-GAAP EPS still removes the acquisition-related items, which include the 'ongoing amortization expense of "
               f"acquired intangible assets' ('{AMORT_Q[2018]} ...', Q4 FY18 release; '{AMORT_Q[2021]}', Q4 FY21 release), an expense that "
               "recurs, so fiscal 2018-2021 are GAAP like fiscal 2015-2017 (the AVGO, PFE, V and SYK rule; the non-GAAP FY18 $2.42, FY19 "
               "$2.83, FY20 $1.17 and FY21 $3.24 shown only)")

# ── one-off tests: the per-share items each Q4 release lists for its year, against the year's GAAP EPS ──────────────────────────────
# (the acquisition-related transaction and integration line, which holds the recurring amortization, is left out, as in 2014-2017)
ONE_OFF = {}
ITEMS = {2018: ("East China acquisition gain", "Sale of Taiwan joint venture operations", "Sale of Tazo brand",
                "Restructuring, impairment and optimization costs", "Sale of Brazil retail operations", "2018 U.S. stock award",
                "Nestlé transaction related costs", "Other tax matters", "Income tax effect on Non-GAAP adjustments"),
         2019: ("Gain on sale of certain retail operations", "Restructuring, impairment and optimization costs", "2018 U.S. stock award",
                "Nestlé transaction-related costs", "Other tax matters", "Income tax effect on Non-GAAP adjustments"),
         2020: ("Restructuring and impairment costs", "Nestlé transaction and integration-related costs",
                "Income tax effect on Non-GAAP adjustments"),
         2021: ("Restructuring and impairment costs", "Nestlé transaction and integration-related costs",
                "Gain resulting from divestiture of South Korea joint venture", "Income tax effect on Non-GAAP adjustments")}
LEFT_OUT = {2018: "CAP transaction and integration-related items", 2019: "International transaction and integration-related items",
            2020: "International transaction and integration-related items", 2021: "International transaction and integration-related items"}
GAAP_FY = {2018: 3.24, 2019: 2.92, 2020: 0.79, 2021: 3.54}
for y, (q, a) in REC_AFTER.items():
    its = []
    for lab in ITEMS[y]:
        ln, v = row(R[q], lab, 1, after=a, before=NG[y][0])
        its.append([lab, v[0], ln])
    lo_ln, lo_v = row(R[q], LEFT_OUT[y], 1, after=a, before=NG[y][0])
    # every line between GAAP and non-GAAP EPS is either an item or the left-out line (asserted: the reconciliation adds up)
    assert abs(GAAP_FY[y] + sum(i[1] for i in its) + lo_v[0] - NG[y][1][0]) <= 0.011, (y, "the reconciliation (per-share rounding)")
    net = round(sum(i[1] for i in its), 2)
    without = round(GAAP_FY[y] + net, 2)
    ONE_OFF[y] = dict(items=[[a_, b_] for a_, b_, _c in its], rows=[c for _a, _b, c in its], net_per_share=net, eps_gaap=GAAP_FY[y],
                      eps_without=without, share_of_eps_without_pct=r1(abs(net) / without * 100), source=REL[q][0],
                      left_out=[LEFT_OUT[y], lo_v[0], lo_ln],
                      basis=("per share, as each Q4 release's reconciliation lists the items (the acquisition-related transaction and "
                             "integration line, which holds the recurring amortization of the acquired intangibles, left out)"))
    assert abs(net) < without / 2, (y, "a year near the one-off tests needs its reading first")
for y in GAAP_FY:
    assert IS[y][y]["eps"] == GAAP_FY[y], y
FY18_READING = (f"fiscal 2018 is kept at GAAP $3.24: its listed items net to {ONE_OFF[2018]['net_per_share']:+.2f} a share (the East China "
                f"acquisition gain $(0.99), the Tazo and Taiwan sales $(0.36), restructuring, the Tax Act and other charges), "
                f"{ONE_OFF[2018]['share_of_eps_without_pct']:.1f}% of the year's ${ONE_OFF[2018]['eps_without']:.2f} without them, under the "
                "half that the mirror of the AAPL FY2002 test needs (the batch's closest call); no filing prints the year's EPS excluding "
                "only these items (the non-GAAP $2.42 also removes the recurring amortization)")

# ── vintages ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
OPEN = {}
for fy in TENK:
    ls = lines(K[fy])
    i = [j for j, ln in enumerate(ls) if ln == "General"][1]
    OPEN[fy] = quote(K[fy], ls[i + 1].split(". ")[0] + ".")
COMP = {2018: "Our primary competitors for coffee beverage sales are specialty coffee shops offering premium and artisanal products and experiences.",
        2019: "Our primary competitors for coffee beverage sales are specialty coffee shops.",
        2020: "Our primary competitors for coffee beverage sales are specialty coffee shops.",
        2021: "Our primary competitors for coffee beverage sales are specialty coffee retailers and shops."}
QSR = {2018: "We continue to experience direct competition from large competitors in the U.S. quick-service restaurant sector and the U.S. "
             "ready-to-drink coffee beverage market, in addition to well-established companies in many international markets",
       **{fy: "We continue to experience direct competition from large competitors in the quick-service restaurant sector and the "
              "ready-to-drink coffee beverage market, in addition to both well-established and start-up companies in many international markets"
          for fy in (2019, 2020, 2021)}}
LISTING = {**{fy: "Formed in 1985, Starbucks Corporation’s common stock trades on the NASDAQ Global Select Market (“NASDAQ”) under the "
                  "symbol “SBUX.”" for fy in (2018, 2019, 2020)},
           2021: "Formed in 1985, Starbucks Corporation’s common stock trades on the Nasdaq Global Select Market (“Nasdaq”) under the symbol "
                 "“SBUX.”"}
DIVPOL = {**{fy: "Future decisions to pay cash dividends continue to be at the discretion of the Board of Directors and will be dependent on "
                 "our operating performance, financial condition, capital expenditure requirements and other factors that the Board of "
                 "Directors considers relevant." for fy in (2018, 2019, 2020)},
          2021: "Future decisions to pay comparable cash dividends continue to be at the discretion of the Board of Directors and will be "
                "dependent on our operating performance, financial condition, capital expenditure requirements and other factors that the "
                "Board of Directors considers relevant."}
ONLINE = "point-of-sale processing and payment in our stores and online"
CLOUD_Q = {2018: None,
           2019: "Many of our information technology systems (and those of our licensees and other third-party business partners, whether "
                 "cloud-based or hosted in proprietary servers)",
           2020: "Many of our information technology systems (and those of our licensees and other third-party business partners, whether "
                 "cloud-based or hosted in proprietary servers)",
           2021: "Many of our information technology systems (whether cloud-based or hosted in proprietary servers)"}
ECOM_Q = {2018: "the closure of our e-commerce business in the fourth quarter of fiscal 2017 ($51 million)",
          2019: "the closure of our e-commerce business in the fourth quarter of fiscal 2017 ($51 million)", 2020: None, 2021: None}
AMZN_Q = {2019: "She currently serves on the Board of Directors of Amazon.com, Inc.",
          2020: "a director on the Board of Directors of Amazon.com, Inc."}
CLIMATE_Q = {2018: "weather (including the potential effects of climate change)",
             2019: "weather (including the potential effects of climate change)",
             2020: "weather (including the potential effects of climate change)",
             2021: "increased or additional regulations and associated costs to limit carbon dioxide and other greenhouse gas emissions"}
WORDS = {}
for fy in TENK:
    for s in (COMP[fy], QSR[fy], LISTING[fy], DIVPOL[fy], ONLINE, CLIMATE_Q[fy]) + tuple(x for x in (CLOUD_Q[fy], ECOM_Q[fy], AMZN_Q.get(fy)) if x):
        quote(K[fy], s)
    t = text(K[fy]).lower()
    WORDS[fy] = {w: t.count(w) for w in ("cyclical", "cloud", "e-commerce", "ecommerce", "amazon", "streaming", "greenhouse",
                                         "oil and gas", "electric vehicle", "crypto", "bitcoin", "blockchain", "digital currenc")}
    for w in ("cyclical", "ecommerce", "streaming", "oil and gas", "electric vehicle", "crypto", "bitcoin", "blockchain", "digital currenc"):
        assert WORDS[fy][w] == 0, (fy, w)      # none of these words appears in a 10-K of the range (asserted)
    assert WORDS[fy]["cloud"] == 1 and WORDS[fy]["e-commerce"] == (1 if fy <= 2019 else 0) and WORDS[fy]["amazon"] == (fy in AMZN_Q), fy
CLOUD18 = quote(K[2018], "as well as the information technology systems of our licensees, franchisees and other third-party business "
                         "partners and service providers, whether cloud-based or hosted in proprietary servers")
CLOUD_Q[2018] = CLOUD18


def theme_reads(fy):
    """Each live theme read on the vintage 10-K's own words (text only; the watch list stays empty)."""
    eco = (f"the FY{fy} 10-K's one e-commerce word is the closure of Starbucks' own e-commerce business ('{ECOM_Q[fy]}')"
           if ECOM_Q[fy] else f"the FY{fy} 10-K contains neither 'e-commerce' nor 'ecommerce' (asserted)")
    amz = (f"; its one 'Amazon' is a Starbucks officer's seat on Amazon.com, Inc.'s board ('{AMZN_Q[fy]}')" if fy in AMZN_Q else
           "; no 'Amazon' (asserted)")
    return {
        "CLOUD": (f"the FY{fy} 10-K's one cloud word is about Starbucks' own information technology systems ('{CLOUD_Q[fy]} ...'): "
                  "Starbucks uses cloud services and sells no on-premise hardware, storage, databases or data-center outsourcing, so out "
                  "of scope"),
        "ECOMMERCE": (eco + amz + f"; 'online' is Starbucks' own channel ('{ONLINE}'), and Starbucks' primary competitors are coffee "
                      f"shops and quick-service restaurants ('{COMP[fy]}'): a coffee house's handcrafted beverages are not the goods "
                      "e-commerce displaces from physical retail, so out of scope (as read in 2014-2017)"),
        "STREAMING": (f"no FY{fy} 10-K contains the word streaming (asserted): a coffee retailer is not the linear television network or "
                      "pay-television bundle the theme's scope names"),
        "ENERGY_TRANSITION": (f"the FY{fy} 10-K's climate words are about its coffee supply and operating costs ('{CLIMATE_Q[fy]}'); "
                              "Starbucks holds no oil, gas or coal reserves and no refinery, so out of scope"),
        "EV": (f"no FY{fy} 10-K contains 'electric vehicle' (asserted): Starbucks makes no internal-combustion powertrain or auto part "
               "and runs no fuel retail, so out of scope"),
        "CRYPTO": (f"no FY{fy} 10-K contains crypto, bitcoin, blockchain or digital currency (asserted): Starbucks is a coffee retailer, not "
                   "the payments network, bank, exchange or remittance business the theme's scope names (its stored value cards are its "
                   "own customers' prepayments), so out of scope"),
    }


SEG_HDR = {2018: ("(in millions) | Americas | China /Asia Pacific | EMEA | ChannelDevelopment | Corporate and Other | Total",
                  ["Americas", "China / Asia Pacific", "EMEA", "Channel Development"]),
           2019: ("(in millions) | Americas | International | ChannelDevelopment | Corporate and Other | Total",
                  ["Americas", "International", "Channel Development"]),
           2020: ("(in millions) | Americas | International | ChannelDevelopment | Corporate and Other | Total",
                  ["Americas", "International", "Channel Development"]),
           2021: ("(in millions) | North America | International | ChannelDevelopment | Corporate and Other | Total",
                  ["North America", "International", "Channel Development"])}


def segments(fy):
    path = K[fy]
    hdr, names = SEG_HDR[fy]
    ls = lines(path)
    i0 = max(i for i, ln in enumerate(ls) if ln == hdr)
    note(path, ls[i0])
    revs = [ln for ln in ls[i0:i0 + 25] if label(ln) == "Total net revenues" and len(cells(ln)) == len(names) + 2][:2]
    for ln in revs:
        note(path, ln)
    cv, pv = cells(revs[0]), cells(revs[1])
    assert abs(sum(cv[:-1]) - cv[-1]) < 0.2 and abs(cv[-1] * 1000 - IS[fy][fy]["revenue_k"]) < 1, fy
    assert abs(pv[-1] * 1000 - IS[fy][fy - 1]["revenue_k"]) < 1, fy
    groups = [[names[i], round(cv[i] / 1000, 4), r1(pct(pv[i], cv[i]))] for i in range(len(names))]
    return sorted(groups, key=lambda g: -g[1]), revs


def cash_flow(fy):
    path = K[fy]
    cfo = row(path, "Net cash provided by operating activities", 3, after="CONSOLIDATED STATEMENTS OF CASH FLOWS")
    cap = row(path, "Additions to property, plant and equipment", 3, after="CONSOLIDATED STATEMENTS OF CASH FLOWS")
    rep = row(path, "Repurchase of common stock", 3, after="CONSOLIDATED STATEMENTS OF CASH FLOWS")
    dvp = row(path, "Cash dividends paid", 3, after="CONSOLIDATED STATEMENTS OF CASH FLOWS")
    return cfo, cap, rep, dvp


def div_declared(fy):
    if fy in (2018, 2019, 2020):
        r = row(K[fy], "Cash dividends declared per share", 5, after=SEL if SEL in text(K[fy]) else SEL2)
        return r[0], r[1][0]
    ln = next(ln for ln in lines(K[fy]) if ln.startswith(f"Cash dividends declared, $") and "2,697.2" in ln)
    note(K[fy], ln)
    return ln, float(re.match(r"Cash dividends declared, \$(\d+\.\d+) per share", ln).group(1))


ADJ_YEARS = {"2009", "2010", "2011", "2013", "2014"}     # the company's figures excluding listed one-offs, decided 2008-2017
GAAP_OF = {"2014": 2.71}                                  # the GAAP figure the FY2018 10-K prints for 2014 (x2 before the 2015 split)


def vintage(fy, prev):
    sid, pub = KID[fy], KPUB[fy]
    keep = list(range(fy - 9, fy + 1))
    eps, eps_src, eps_pub, rev, rev_src, sh, sh_src, notes = {}, {}, {}, {}, {}, {}, {}, {}
    for y in keep:
        ys = str(y)
        if y in FIVE[fy]:                     # the year from this 10-K (the latest filing that reports it)
            e = FIVE[fy][y]["eps"]
            eps_src[ys], eps_pub[ys] = sid, pub
            if ys in prev.get("eps_notes", {}):   # the company's figure excluding listed one-offs, from the release that first printed it
                assert ys in ADJ_YEARS and abs(e - GAAP_OF[ys] / 2) <= 0.0051, (fy, y, e)
                e, eps_src[ys], eps_pub[ys], notes[ys] = (prev["eps_normalized"][ys], prev["eps_sources"][ys], prev["eps_published"][ys],
                                                          prev["eps_notes"][ys])
            elif ys in prev["eps_normalized"]:
                assert e == prev["eps_normalized"][ys], (fy, y, e, prev["eps_normalized"][ys])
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
    oi = five["op_k"]
    om = r2(oi / st["revenue_k"] * 100)
    om_note = f"FY{fy % 100:02d} operating income ${oi / 1000:,.1f}M / revenue ${st['revenue_k'] / 1000:,.1f}M (FY{fy} 10-K; GAAP)"
    groups, seg_rows = segments(fy)
    cfo, cap, rep, dvp = cash_flow(fy)
    dv_ln, dv = div_declared(fy)
    pre_k, tax_k = st["pretax_k"], st["tax_k"]
    adj = [y for y in sorted(notes)]
    prev_stores = FIVE[fy][fy - 1]["stores"] if "stores" in FIVE[fy][fy - 1] else FIVE[fy - 1][fy - 1]["stores"]
    w53 = [y for y in (2010, 2016, 2021) if str(y) in eps]
    v = dict(published=pub, sources=[sid] + sorted({*eps_src.values(), *rev_src.values(), *sh_src.values()} - {sid},
                                                   key=lambda s: int(s[2:])),
             fy_label=f"FY{fy % 100:02d}", company="Starbucks Corporation", exchange="Nasdaq",
             fiscal_year="ends on the Sunday closest to September 30", kind="DURABLE",
             why=(f"'{OPEN[fy]}' '{COMP[fy]}' '{QSR[fy]} ...' (FY{fy} 10-K); DURABLE: the 10-K does not call the business cyclical "
                  "(the word does not appear in it)"),
             business_line="specialty coffee: company-operated and licensed stores, packaged coffee and tea, ready-to-drink beverages",
             eps_normalized=eps, eps_sources=eps_src, eps_published=eps_pub, eps_notes=notes, revenue_usd_b=rev,
             revenue_sources=rev_src, diluted_shares_m=sh, shares_sources=sh_src,
             normalization=("diluted EPS before the cumulative effect of an accounting change, each year from the latest filing that "
                            "reports it (the five-year selected data" + ("; the FY2021 10-K reserves Item 6, so its three statement years, "
                                                                         "the earlier years carried" if fy == 2021 else "")
                            + "), on the AS_OF share basis; "
                            + " and ".join(f"FY{int(y) % 100:02d}" for y in adj) + " at the company's figures excluding listed one-offs (the "
                            "ACN rule, as decided in 2008-2017), GAAP otherwise; " + NONGAAP_WHY + "; fiscal "
                            + " and ".join(str(y) for y in w53) + (" are 53-week years" if len(w53) > 1 else " is a 53-week year")
                            + ", as published"),
             margin_signal_name="Operating margin change",
             prev_fy_op_margin=om, prev_fy_op_margin_note=om_note,
             prev_fy_sales_growth=r1(pct(FIVE[fy][fy - 1]["revenue_k"], five["revenue_k"])), prev_fy_comps=five["comps"],
             prev_fy_stores=five["stores"], prev_fy_stores_growth=r1(pct(prev_stores, five["stores"])),
             prev_fy_pretax_margin=r2(pre_k / st["revenue_k"] * 100),
             prev_fy_pretax_margin_note=(f"FY{fy % 100:02d} earnings before income taxes ${pre_k / 1000:,.1f}M / revenue "
                                         f"${st['revenue_k'] / 1000:,.1f}M (FY{fy} 10-K; GAAP)"),
             tax_rate=round(tax_k / pre_k, 3),
             tax_note=f"FY{fy % 100:02d} income taxes ${tax_k / 1000:,.1f}M / earnings before income taxes ${pre_k / 1000:,.1f}M (FY{fy} 10-K)",
             fcf_b=round((cfo[1][0] + cap[1][0]) / 1e3, 3), fcf_label=f"FY{fy % 100:02d}",
             fcf_note=(f"net cash provided by operating activities ${cfo[1][0]:,.1f}M less additions to property, plant and equipment "
                       f"${-cap[1][0]:,.1f}M"),
             dividend_annual=dv,
             dividend_note=f"cash dividends declared per share ${dv:.3f} in FY{fy % 100:02d} (FY{fy} 10-K: '{DIVPOL[fy]}')",
             groups=groups, groups_basis=f"FY{fy % 100:02d} segment revenue (FY{fy} 10-K)",
             cash_return_text=(f"repurchases ${-rep[1][0] / 1e3:.2f}B and dividends paid ${-dvp[1][0] / 1e3:.2f}B in FY{fy % 100:02d} (the cash "
                               "flow statement)"),
             rows=dict(five_year=five["rows"], statement=IS[fy]["rows"], segments=seg_rows, cfo=cfo[0], capex=cap[0], repurchase=rep[0],
                       dividends_paid=dvp[0], dividends_declared=dv_ln),
             listing_quote=LISTING[fy], published_note=f"FY{fy} 10-K", theme_reads=theme_reads(fy))
    if fy == 2021:
        v["w53_note"] = f"'{W53}' (FY2021 10-K)"
    return v


V = []
PREV = V17
for fy in TENK:
    V.append(vintage(fy, PREV))
    PREV = V[-1]
for v in V:
    assert len(v["eps_normalized"]) == 10

# ── prints: each earnings release's statement of earnings, comparable store sales, store data and balance sheet ─────────────────────
QUARTERS = list(REL)
STMT = "CONSOLIDATED STATEMENTS OF EARNINGS"
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
REL_DATA = {}
COMPS_RE = re.compile(r"Global comparable store sales (increased|up|declined|were down) (\d+)%")
for q in QUARTERS:
    path = R[q]
    g = lambda lab, n=2: row(path, lab, n, after=STMT)
    d = dict(sales=g("Total net revenues"), op=g(("Operating income", "Operating income/(loss)")),
             eps=g(("Net earnings per common share - diluted", "Net earnings/(loss) per common share - diluted")),
             shares=g("Weighted avg. shares outstanding - diluted"))
    ls = lines(path)
    i_st = next(i for i, ln in enumerate(ls) if ln == STMT)
    assert ls[i_st + 2] == "Quarter Ended | Quarter Ended", (q, ls[i_st + 2])
    d["period"] = note(path, ls[i_st + 3])
    tot = next(ln for ln in ls[next(i for i, ln in enumerate(ls) if "Stores open as of" in ln):] if ln.startswith("Total Company | "))
    note(path, tot)
    d["stores"] = (tot, cells(tot)[-2:])
    if q.endswith("FY18"):     # the comparable store sales table's consolidated row (to Q4 FY18)
        ic = next(i for i, ln in enumerate(ls) if ln.startswith("Comparable Store Sales(1) | Sales Growth"))
        crow = ls[ic + 1]
        assert crow.startswith("Consolidated | "), (q, crow)
        note(path, crow)
        d["comps"] = (crow, int(cells(crow)[0]))
    else:                      # from Q1 FY19 the release states the consolidated figure only in its highlights
        m = COMPS_RE.search(text(path))
        quote(path, m.group(0))
        d["comps"] = (m.group(0), int(m.group(2)) * (-1 if m.group(1) in ("declined", "were down") else 1))
    if any(ln.startswith("Cash and cash equivalents | ") for ln in ls):
        d["cash"] = row(path, "Cash and cash equivalents", 2)
        d["sti"] = [row(path, "Short-term investments", 2)]
        d["ltd"] = [row(path, lab, 2) for lab in ("Long-term debt", "Current portion of long-term debt", "Short-term debt")
                    if any(label(ln) == lab and len(cells(ln)) >= 2 for ln in ls)]
    else:
        d["cash"], d["sti"], d["ltd"] = None, [], []
    REL_DATA[q] = d

PERIOD_END = {"Q1 FY18": "2017-12-31", "Q2 FY18": "2018-04-01", "Q3 FY18": "2018-07-01", "Q4 FY18": "2018-09-30",
              "Q1 FY19": "2018-12-30", "Q2 FY19": "2019-03-31", "Q3 FY19": "2019-06-30", "Q4 FY19": "2019-09-29",
              "Q1 FY20": "2019-12-29", "Q2 FY20": "2020-03-29", "Q3 FY20": "2020-06-28", "Q4 FY20": "2020-09-27",
              "Q1 FY21": "2020-12-27", "Q2 FY21": "2021-03-28", "Q3 FY21": "2021-06-27", "Q4 FY21": "2021-10-03"}
for q, iso in PERIOD_END.items():
    y, m, dd = iso.split("-")
    assert re.match(rf"{MON[int(m) - 1]} {int(dd)}, ?{y} \| ", REL_DATA[q]["period"]), (q, REL_DATA[q]["period"])
assert REL_DATA["Q4 FY21"]["period"] and "14-week fiscal fourth quarter" in text(R["Q4 FY21"])

BP = {p["quarter"]: p for p in BASE["prints"]}
PREV_Q = {q: QUARTERS[i - 1] for i, q in enumerate(QUARTERS) if i}
PREV_Q["Q1 FY18"] = "Q4 FY17"
YA = {q: QUARTERS[i - 4] for i, q in enumerate(QUARTERS) if i >= 4}
for q in ("Q1 FY18", "Q2 FY18", "Q3 FY18", "Q4 FY18"):
    YA[q] = q[:3] + "FY17"
RELDAY = {**{p["quarter"]: p["release"] for p in BASE["prints"]}, **{q: v[3] for q, v in REL.items()}}


def next_print(q):
    """The next quarter's print and the month its year-ago release came in (a point-in-time expectation, not the actual date)."""
    qn, fy = int(q[1]), int(q[-2:])
    nq, nfy = qn % 4 + 1, fy + (1 if qn == 4 else 0)
    ya = f"Q{nq} FY{nfy - 1:02d}"
    return f"Q{nq} FY{nfy:02d} print ({RELDAY[ya].split()[0]})"


EC_GAIN_Q1 = quote(R["Q1 FY18"], "the strategic acquisition of East China positioning us to accelerate our growth in the key China market")
EC_GAIN_10Q = quote(Q10["Q1 FY18"], "which includes a $0.94 benefit from the East China acquisition gain, the largest portion of which was "
                                    "recognized in our first quarter of fiscal 2018")
NOTES = {
    "Q1 FY18": (f"the East China acquisition closed on December 31, 2017, the quarter's last day ('{EC_GAIN_Q1}'); the quarter's GAAP EPS "
                "includes its remeasurement gain, as published (GAAP, as the non-GAAP measure also removes the recurring amortization)"),
    "Q4 FY18": ("the Nestlé transaction closed on August 26, 2018 ('" + quote(O["SB114"], "On August 26, 2018, Starbucks Corporation, a "
                "Washington Corporation (the “Company”) consummated the previously announced transactions under the Transaction Agreement")
                + "', the 8-K of 2018-08-28); in the figures as published"),
    "Q2 FY20": ("'" + quote(R["Q2 FY20"], "we have temporarily closed approximately 50% of our company-operated stores in the U.S.")
                + "' (the COVID-19 outbreak's effects in the figures as published)"),
    "Q3 FY20": "an operating loss and a loss per share, as published (GAAP)",
    "Q3 FY21": "against the year-ago quarter's loss, EPS growth measured on its absolute value (the CAT rule)",
    "Q4 FY21": ("a 14-week quarter against a 13-week one, as published ('" + quote(R["Q4 FY21"], "Consolidated net revenues of $8.1 billion "
                "grew 31% (22% on a 13-week basis(1)) compared to the prior year") + "'); the GAAP EPS includes the gain on the "
                "divestiture of the South Korea joint venture ('" + quote(R["Q4 FY21"], "GAAP earnings per share of $1.49 grew from $0.33 in the prior year including a "
                "$0.56 gain on the divestiture of our South Korea joint venture") + "')"),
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
    ya_eps = REL_DATA[ya]["eps"][1][0] if ya in REL_DATA else BP[ya]["raw"]["eps_gaap"]
    assert ya_eps == eps0, (q, "year-ago EPS", ya_eps, eps0)
    stores, stores0 = d["stores"][1]
    comps = d["comps"][1]
    om, om0 = oi / sales * 100, oi0 / sales0 * 100
    usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
    cash = (d["cash"][1][0] + sum(x[1][0] for x in d["sti"])) if d["cash"] else None
    debt = sum(x[1][0] for x in d["ltd"]) if d["ltd"] else None
    st_debt = [x for x in d["ltd"] if label(x[0]) == "Short-term debt" and x[1][0]]
    raw = dict(sales_k=sales, sales_prior_k=sales0, sales_prev_q_k=prev_q, op_income_k=oi, op_income_prior_k=oi0,
               op_income_gaap_k=oi, op_income_gaap_prior_k=oi0, stores=stores, stores_prior=stores0, eps=eps, eps_prior=eps0,
               eps_gaap=eps, eps_gaap_prior=eps0)
    prv_src = REL[pq][0] if pq in REL else BP[pq]["source"]
    comps_txt = (f"the release's comparable store sales table: '{d['comps'][0]}'" if q.endswith("FY18") else
                 f"the release's highlights: '{d['comps'][0]}'")
    p = dict(quarter=q, fy=fy, q=qn, published=pub, source=sid, release=day,
             release_time=f"after the close on {day}: 8-K accepted {acc_t} ET; public before the open of the next trading day {pub}",
             period_end=PERIOD_END[q], raw=raw,
             rows=dict(sales=d["sales"][0], op=d["op"][0], eps=d["eps"][0], shares=d["shares"][0], stores=d["stores"][0],
                       comps=d["comps"][0], period=d["period"],
                       **({"cash": [d["cash"][0]] + [x[0] for x in d["sti"]], "debt": [x[0] for x in d["ltd"]]} if d["cash"] else {})),
             sales_prev_q_row={"source": prv_src, "row": REL_DATA[pq]["sales"][0] if pq in REL_DATA else BP[pq]["rows"]["sales"]},
             extra_sources=[prv_src],
             sales_b=round(sales / 1e6, 4), sales_pct=r1(pct(sales0, sales)), seq_pct=r1(pct(prev_q, sales)),
             comps_pct=comps, comps_quote=d["comps"][0],
             stores=int(stores), stores_pct=r1(pct(stores0, stores)),
             op_margin=r2(om), op_margin_prior=r2(om0), op_margin_bp=r1((om - om0) * 100), basis="GAAP",
             eps_q=eps, eps_q_prior=eps0, eps_pct=r1((eps - eps0) / abs(eps0) * 100),
             diluted_shares_m=round(d["shares"][1][0], 3),
             cash_b=round(cash / 1e3, 4) if cash is not None else None, debt_b=round(debt / 1e3, 4) if debt is not None else None,
             sales_note=(f"total net revenues ${sales / 1000:,.1f}M vs ${sales0 / 1000:,.1f}M a year earlier, ${prev_q / 1000:,.1f}M the "
                         "quarter before"),
             comps_note=f"consolidated comparable store sales {comps:+d}% ({comps_txt})",
             stores_note=f"stores open {int(stores):,} vs {int(stores0):,} a year earlier (the release's store data)",
             eps_note=f"diluted EPS {usd(eps)} vs {usd(eps0)} (GAAP)",
             margin_note=f"operating margin {om:.2f}% vs {om0:.2f}% (GAAP)",
             shares_note=f"diluted shares {d['shares'][1][0]:,.1f}M",
             debt_note=((f"debt ${debt / 1e3:.3f}B (long-term debt" + (", its current portion" if len(d["ltd"]) > 1 else "")
                         + (" and short-term debt" if st_debt else "") + " in the balance sheet)") if debt is not None
                        else "no balance sheet in the release"),
             next_print=next_print(q))
    if q in NOTES:
        p["note"] = NOTES[q]
    PRINTS.append(p)

# the Q4 prints' full years (each extends the history from its release until the 10-K)
for q, fy in (("Q4 FY18", 2018), ("Q4 FY19", 2019), ("Q4 FY20", 2020), ("Q4 FY21", 2021)):
    path = R[q]
    g = lambda lab: row(path, lab, 2, after="Year Ended | Year Ended")
    d = {k: g(lab) for k, lab in (("sales", "Total net revenues"), ("op", ("Operating income", "Operating income/(loss)")),
                                  ("pre", ("Earnings before income taxes", "Earnings/(loss) before income taxes")),
                                  ("tax", ("Income taxes", "Income tax expense")),
                                  ("eps", ("Net earnings per common share - diluted",)),
                                  ("sh", ("Weighted avg. shares outstanding - diluted",)))}
    s, s0 = d["sales"][1][0] * 1000, d["sales"][1][1] * 1000
    p = next(x for x in PRINTS if x["quarter"] == q)
    eps, oi = d["eps"][1][0], d["op"][1][0] * 1000
    nn = (f"FY{fy % 100:02d} diluted EPS ${eps:.2f} from the {q} release (GAAP; the release's non-GAAP ${NG[fy][1][0]:.2f} also removes "
          "the recurring amortization of the acquired intangibles, shown only)")
    p["fy_actual"] = dict(fy=fy, fy_label=f"FY{fy % 100:02d}", eps_normalized=eps, revenue_usd_b=round(s / 1e6, 6),
                          diluted_shares_m=round(d["sh"][1][0], 3), normalization_note=nn,
                          op_margin=r2(oi / s * 100), op_margin_note=f"FY{fy % 100:02d} operating income ${oi / 1000:,.1f}M / revenue ${s / 1000:,.1f}M ({q} release; GAAP)",
                          pretax_margin=r2(d["pre"][1][0] * 1000 / s * 100),
                          pretax_margin_note=f"FY{fy % 100:02d} earnings before income taxes ${d['pre'][1][0]:,.1f}M / revenue ${s / 1000:,.1f}M ({q} release; GAAP)",
                          sales_growth=r1(pct(s0, s)), comps=FIVE[fy][fy]["comps"], stores=p["raw"]["stores"],
                          stores_growth=r1(pct(p["raw"]["stores_prior"], p["raw"]["stores"])),
                          tax_rate=round(d["tax"][1][0] / d["pre"][1][0], 3),
                          tax_note=f"FY{fy % 100:02d} income taxes ${d['tax'][1][0]:,.1f}M / pre-tax ${d['pre'][1][0]:,.1f}M",
                          rows=[d[k][0] for k in ("sales", "op", "pre", "tax", "eps", "sh")])
    # each Q4 release's year equals the 10-K that follows
    assert abs(IS[fy][fy]["revenue_k"] - s) <= 0.5 and FIVE[fy][fy]["stores"] == p["raw"]["stores"], (fy, "Q4 vs 10-K")
    assert IS[fy][fy]["eps"] == eps and abs(IS[fy][fy]["op_k"] - oi) <= 0.5, (fy, "Q4 vs 10-K")
    assert abs(IS[fy][fy]["diluted_shares_k"] / 1000 - d["sh"][1][0]) < 0.05, (fy, "Q4 shares vs 10-K")
    assert abs(IS[fy][fy]["pretax_k"] - d["pre"][1][0] * 1000) <= 0.5, (fy, "Q4 pre-tax vs 10-K")
# the full year's consolidated comparable store sales as each Q4 release states it equal the 10-K's
for q, fy, w in (("Q4 FY19", 2019, "Global comparable store sales up 5%, driven by a 3% increase in average ticket and a 1% increase"),
                 ("Q4 FY20", 2020, "Global comparable store sales declined 14%"), ("Q4 FY21", 2021, "Global comparable store sales increased 20%")):
    quote(R[q], w)
    assert int(re.search(r"(\d+)%", w).group(1)) == abs(FIVE[fy][fy]["comps"]), fy

# ── guides ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
GUIDES = []


def guide(q, fy, **fields):
    if q in REL:
        sid, acc, pub, day, acc_t = REL[q]
        path, name = R[q], f"{q} release"
    elif q in TENK:            # the 10-K's MD&A outlook paragraph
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


GAAP_AS_PUB = "GAAP, as published"
NG_SHOWN = "the non-GAAP range also removes the recurring amortization of the acquired intangibles, so it is shown only"
GAAP18 = f"{GAAP_AS_PUB} (the East China acquisition gain in; {NG_SHOWN})"
# fiscal 2018 (the FY2017 10-K's bound and words and the Q4 FY17 release's outlook-elsewhere words are in the base sheet)
REV18_WORDS = ("Continue to expect consolidated revenue growth in the high single digits when excluding approximately 2 points of net "
               "favorability from the East China acquisition and other streamline-driven activities")
guide("Q1 FY18", 2018, eps_guide=[3.32, 3.36], eps_basis=GAAP18,
      eps_quote="Now expect GAAP EPS in the range of $3.32 to $3.36 and non-GAAP EPS in the range of $2.48 to $2.53",
      rev_guide_pct=[9.0, 11.0],
      rev_quote=("when including approximately 2% of net favorability related to the acquisition of East China and other streamlining "
                 "activities, we expect consolidated revenue growth of approximately 9-11% in FY18"),
      note=("the East China acquisition closed on December 31, 2017, so the range with it is the year's guide as published (a deal that "
            "has closed is in the figures); the 'high single digits' without it is words"))
guide("10-Q Q1 FY18", 2018, eps_guide=[3.32, 3.36], eps_basis=GAAP18,
      eps_quote=("Earnings per share is expected to be in the range of $3.32 to $3.36 for full year fiscal 2018, which includes a $0.94 benefit "
                 "from the East China acquisition gain"),
      rev_guide_pct=[9.0, 11.0], rev_quote="For fiscal 2018, we expect consolidated revenue growth in the range of 9% to 11% when compared to fiscal 2017",
      margin_words="the consolidated and CAP segment margins to decline for fiscal 2018",
      margin_words_quote="the consolidated and CAP segment margins will decline for full fiscal year 2018")
guide("Q2 FY18", 2018, eps_guide=[3.32, 3.36], eps_basis=GAAP18,
      eps_quote="Continue to expect GAAP EPS in the range of $3.32 to $3.36 and non-GAAP EPS in the range of $2.48 to $2.53",
      rev_words="revenue growth in the high single digits excluding about 2 points from East China and streamlining",
      rev_words_quote=REV18_WORDS,
      display="all guidance items exclude the impact of the May 29, 2018 U.S. store closures for training (words)",
      display_quote="all guidance items exclude the yet to be determined impact of its previously announced plan to close more than 8,000 "
                    "company-owned stores in the U.S. on May 29, 2018",
      note="'high single digits' is words (no field): the 9% to 11% range stands")
guide("10-Q Q2 FY18", 2018, eps_guide=[3.32, 3.36], eps_basis=GAAP18,
      eps_quote=("Earnings per share is expected to be in the range of $3.32 to $3.36 for full year fiscal 2018, which includes a $0.98 benefit "
                 "from the East China acquisition gain"),
      rev_guide_pct=[9.0, 11.0], rev_quote="For fiscal 2018, we expect consolidated revenue growth in the range of 9% to 11% when compared to fiscal 2017",
      margin_words="operating margin to decline moderately, excluding the CAP transaction and integration and restructuring costs",
      margin_words_quote=("We expect operating margin to decline moderately as compared to fiscal 2017 when excluding China/Asia Pacific "
                          "transaction and integration costs as well as restructuring and impairment costs."))
guide("SB112", 2018, outlook_elsewhere="the fiscal 2018 guidance details given at an investor presentation (not filed)",
      outlook_elsewhere_quote="Additional details with respect to FY18 guidance will be provided during today’s Investor Presentation.",
      display="Q3 FY18 global comparable store sales growth of 1% (a component: display only)",
      display_quote="The company now anticipates 1 percent growth in comparable store sales globally in Q3 FY18.",
      note="no field and no withdrawal: the 10-Q's and the release's ranges stand")
guide("Q3 FY18", 2018, eps_guide=[3.26, 3.28], eps_basis=GAAP18,
      eps_quote="Now expects GAAP EPS in the range of $3.26 to $3.28 and non-GAAP EPS in the range of $2.40 to $2.42",
      rev_words="revenue growth in the high single digits excluding about 2 points from East China and streamlining",
      rev_words_quote=REV18_WORDS.replace("Continue to expect", "Continues to expect"),
      note="'high single digits' is words (no field): the 9% to 11% range stands")
guide("10-Q Q3 FY18", 2018, eps_guide=[3.26, 3.28], eps_basis=GAAP18 + "; the $0.03 effect of the May 29 training in",
      eps_quote=("Earnings per share is expected to be in the range of $3.26 to $3.28 for full year fiscal 2018, which includes a $0.99 benefit "
                 "from the East China acquisition gain"),
      rev_words="revenue growth in the high single digits",
      rev_words_quote="For fiscal 2018, we expect consolidated revenue growth in the high-single-digits when compared to fiscal 2017",
      margin_words="operating margin to decline moderately, excluding the CAP transaction and integration and restructuring costs",
      margin_words_quote="We expect operating margin to decline moderately as compared to fiscal 2017, when excluding China/Asia Pacific "
                         "transaction and integration costs as well as restructuring and impairment costs.",
      note="'high-single-digits' is words (no field): the 9% to 11% range stands")
guide("SB114", 2018, eps_words="the earlier-than-planned Nestlé closing lowers both fiscal 2018 EPS ranges by $0.02 to $0.03 (an effect, not a range)",
      eps_words_quote=("the Company believes that the earlier-than-planned Closing of this transaction will negatively impact both fiscal year "
                       "2018 GAAP and non-GAAP EPS guidance ranges by $0.02 to $0.03 each"),
      note="a stated effect on the ranges is not a range (the CRM Jigsaw reading): the $3.26 to $3.28 range stands")
# fiscal 2019
GAAP19 = f"{GAAP_AS_PUB} ({NG_SHOWN})"
guide("Q4 FY18", 2019, eps_guide=[2.32, 2.37], eps_basis=GAAP19,
      eps_quote="Expects GAAP EPS in the range of $2.32 to $2.37 and non-GAAP EPS in the range of $2.61 to $2.66",
      rev_guide_pct=[5.0, 7.0], rev_quote="Expects consolidated revenue growth of 5% to 7%",
      display="including an approximately 2% net negative impact from streamline-driven activities (display only)",
      display_quote="Includes approximately 2% net negative impact related to streamline-driven activities")
guide(2018, 2019, rev_words="moderate revenue growth", rev_words_quote="We expect moderate revenue growth in fiscal 2019",
      margin_words="consolidated operating margin to decrease slightly",
      margin_words_quote="Consolidated operating margin is expected to decrease slightly in fiscal 2019 when compared to fiscal 2018",
      eps_words="GAAP diluted EPS to decrease (no range in the 10-K: the release's range stands)",
      eps_words_quote="While GAAP full-year diluted earnings per share is expected to decrease in fiscal 2019",
      note="the 10-K's 'View Ahead' is words (no field)")
guide("Q1 FY19", 2019, eps_guide=[2.32, 2.37], eps_basis=GAAP19, eps_quote="GAAP EPS in the range of $2.32 to $2.37",
      rev_guide_pct=[5.0, 7.0], rev_quote="Consolidated GAAP revenue growth of 5% to 7%",
      margin_words="consolidated operating margin down moderately", margin_words_quote="Consolidated operating margin down moderately")
guide("Q2 FY19", 2019, eps_guide=[2.40, 2.44], eps_basis=GAAP19, eps_quote="GAAP EPS in the range of $2.40 to $2.44 (previously $2.32 to $2.37)",
      rev_guide_pct=[5.0, 7.0], rev_quote="Consolidated GAAP revenue growth of 5% to 7%",
      margin_words="consolidated operating margin down moderately", margin_words_quote="Consolidated operating margin down moderately")
guide("Q3 FY19", 2019, eps_guide=[2.86, 2.88], eps_basis=GAAP19 + "; the gains on the sales of retail operations in",
      eps_quote="GAAP EPS in the range of $2.86 to $2.88 (previously $2.40 to $2.44)",
      rev_guide_pct=[7.0, 7.0], rev_quote="Consolidated GAAP revenue growth of approximately 7% (previously 5% to 7%)")
# fiscal 2020
guide("Q4 FY19", 2020, eps_guide=[2.84, 2.89], eps_basis=f"{GAAP_AS_PUB} ({NG_SHOWN})",
      eps_quote="GAAP EPS in the range of $2.84 to $2.89",
      rev_guide_pct=[6.0, 8.0], rev_quote="Consolidated GAAP revenue growth of 6% to 8%",
      margin_words="consolidated operating margin improving modestly", margin_words_quote="Consolidated operating margin improving modestly",
      display=("consolidated operating income growth of 8% to 10%, relative to fiscal 2019's non-GAAP operating income (a non-GAAP "
               "component: no guided margin step is derived from it)"),
      display_quote=["Consolidated operating income growth of 8% to 10%",
                     "all growth targets are relative to fiscal year 2019 non-GAAP measures unless specified"])
guide("Q1 FY20", 2020, eps_words="the fiscal 2020 guidance unchanged, excluding any impact of the coronavirus (a reaffirmation in words)",
      eps_words_quote=("The company's fiscal year 2020 guidance is unchanged from what was provided in conjunction with its Q4 fiscal 2019 "
                       "earnings report, which excludes any impact of the coronavirus."),
      note="a reaffirmation in words (no field): the Q4 FY19 release's ranges stand")
guide("SB115", 2020, display=("China's Q2 FY20 comparable store sales down approximately 50% and a $0.15 to $0.18 adverse impact on Q2 "
                              "EPS (components and a quarter: display only)"),
      display_quote=["we currently estimate that comparable store sales in China for Q2 FY20 will be down approximately 50% versus the "
                     "prior year",
                     "The business disruption related to COVID-19 in China is expected to have an adverse impact to Starbucks GAAP and "
                     "non-GAAP earnings per share (“EPS”) for Q2 FY20 in the range of $0.15 to $0.18."],
      note="no field: the fiscal 2020 ranges stand until a filing withdraws or replaces them")
guide("SB116", 2020, withdrawn=["eps_guide", "rev_guide_pct"],
      withdrawn_quote=("we are withdrawing our guidance for fiscal 2020 that we introduced on October 30, 2019 in conjunction with our fourth "
                       "quarter and fiscal year-end 2019 earnings conference call"),
      display="preliminary Q2 FY20 GAAP EPS of approximately $0.28 (a quarter: display only; no revenue estimate for the quarter)",
      display_quote="Starbucks preliminary estimates for Q2 FY20 GAAP and non-GAAP EPS are approximately $0.28 and $0.32, respectively.",
      note="the fiscal 2020 EPS and revenue fields are withdrawn: the last full year's EPS stands and BASE is the latest quarter's revenue growth")
guide("Q2 FY20", 2020, display="China comparable store sales and Channel Development guides only (components: display only)",
      display_quote=["China comparable store sales growth:", "Channel Development GAAP revenue decline of 6% to 8% with modest operating margin improvement"],
      outlook_elsewhere="no consolidated revenue or EPS figure ('unable to estimate full company financial impacts')",
      outlook_elsewhere_quote="we are currently unable to estimate full company financial impacts with reasonable accuracy",
      note="no field: the withdrawal stands")
J10 = [next(ln for ln in lines(O["SB117"]) if ln.startswith("Diluted net earnings per share (GAAP) | "))]
note(O["SB117"], J10[0])
assert J10[0] == "Diluted net earnings per share (GAAP) | $ (0.64) - (0.79) | $ 0.11 - 0.36 | $ 0.33 - 0.73"
quote(O["SB117"], "Quarter Ended | Year Ended")
quote(O["SB117"], "Consolidated | Jun 28,2020 | Sep 27,2020 | Sep 27,2020")
guide("SB117", 2020, eps_guide=[0.33, 0.73], eps_basis=f"{GAAP_AS_PUB}, the 'Year Ended Sep 27,2020' (Projected) column ({NG_SHOWN})",
      eps_quote=J10[0],
      display="Q3 FY20 GAAP EPS of approximately -$0.64 to -$0.79 and Q4 FY20 $0.11 to $0.36 (quarters: display only)",
      display_quote="Our preliminary estimates for Q3 fiscal 2020 GAAP and non-GAAP EPS range from approximately -$0.64 to -$0.79 and -$0.55 to -$0.70, respectively.",
      note="the fiscal-year column of the 8-K's projected reconciliation is a GAAP EPS range in numbers, after the April withdrawal: a guide")
guide("Q3 FY20", 2020, eps_guide=[0.50, 0.65], eps_basis=f"{GAAP_AS_PUB} ({NG_SHOWN})",
      eps_quote="GAAP EPS in the range of $0.06 to $0.21 for Q4 and $0.50 to $0.65 for full year",
      quarter="Q4 FY20", q_rev_growth=[-15.0, -10.0], q_rev_quote="Consolidated revenue decline of 10% to 15% for Q4",
      note="the Q4 FY20 consolidated revenue decline is the next quarter's revenue guide (BASE first)")
# fiscal 2021 (a 53-week year)
FY20_REV = row(R["Q4 FY20"], "Total net revenues", 2, after="Year Ended | Year Ended")
assert FY20_REV[1][0] * 1000 == IS[2020][2020]["revenue_k"]
BASE20 = round(FY20_REV[1][0] / 1000, 4)
REVNOTE = f"FY20 total net revenues ${FY20_REV[1][0]:,.1f}M (the Q4 FY20 release's year; 52 weeks)"
GAAP21 = f"{GAAP_AS_PUB}, the 53rd week's $0.10 in ({NG_SHOWN})"
W53_REV = ("the dollar range read as growth on the last full year's revenue (the UNH, LLY and HON rule), as published, the 53rd week's "
           "$500 million in (53 weeks against 52)")
guide("Q4 FY20", 2021, eps_guide=[2.34, 2.54], eps_basis=GAAP21,
      eps_quote="GAAP EPS in the range of $0.32 to $0.37 for Q1 and $2.34 to $2.54 for full year, inclusive of a $0.10 impact attributable to the 53rd week",
      rev_guide_usd_b=[28.0, 29.0], rev_base_usd_b=BASE20, rev_base_note=REVNOTE,
      rev_usd_quote="Consolidated revenue of $28.0 billion to $29.0 billion, inclusive of a $500 million impact attributable to the 53rd week",
      op_margin_guide_pct=[14.0, 15.0], margin_quote="Consolidated GAAP operating margin of 14% to 15%",
      note=W53_REV + "; the GAAP operating margin range is method r2's guided step (a level, as fiscal 2010's)")
guide("SB118", 2021, eps_words="the fiscal 2021 guidance reaffirmed (words)",
      eps_words_quote=("Starbucks is reaffirming its guidance for Q1 and the full year fiscal 2021 that was previously provided on October "
                       "29, 2020 and December 16, 2020."),
      note="a reaffirmation in words (no field); the December 16, 2020 investor day guidance was not filed (unused)")
guide("Q1 FY21", 2021, eps_guide=[2.42, 2.62], eps_basis=GAAP21,
      eps_quote="GAAP EPS in the range of $2.42 to $2.62, inclusive of a $0.10 impact attributable to the 53rd week",
      rev_guide_usd_b=[28.0, 29.0], rev_base_usd_b=BASE20, rev_base_note=REVNOTE,
      rev_usd_quote="Consolidated revenue of $28.0 billion to $29.0 billion, inclusive of a $500 million impact attributable to the 53rd week",
      op_margin_guide_pct=[14.0, 15.0], margin_quote="Consolidated GAAP operating margin of 14% to 15%",
      display="Q2 FY21 GAAP EPS of $0.36 to $0.41 (a quarter: display only)", display_quote="Q2 FY21 GAAP EPS in the range of $0.36 to $0.41",
      note=W53_REV)
guide("Q2 FY21", 2021, eps_guide=[2.65, 2.75], eps_basis=GAAP21,
      eps_quote="GAAP EPS in the range of $2.65 to $2.75, inclusive of a $0.10 impact attributable to the 53rd week",
      rev_guide_usd_b=[28.5, 29.3], rev_base_usd_b=BASE20, rev_base_note=REVNOTE,
      rev_usd_quote="Consolidated revenue of $28.5 billion to $29.3 billion, inclusive of a $500 million impact attributable to the 53rd week",
      op_margin_guide_pct=[15.0, 16.0], margin_quote="Consolidated GAAP operating margin of 15% to 16%", note=W53_REV)
guide("Q3 FY21", 2021, eps_guide=[2.97, 3.02], eps_basis=GAAP21,
      eps_quote="GAAP EPS in the range of $2.97 to $3.02, inclusive of a $0.10 impact attributable to the 53rd week",
      rev_guide_usd_b=[29.1, 29.3], rev_base_usd_b=BASE20, rev_base_note=REVNOTE,
      rev_usd_quote="Consolidated revenue of $29.1 billion to $29.3 billion, inclusive of a $500 million impact attributable to the 53rd week",
      op_margin_guide_pct=[17.0, 17.0], margin_quote="Consolidated GAAP operating margin of approximately 17%",
      display="Q4 FY21 global comparable store sales growth of 18% to 21% (a component: display only)",
      display_quote="Global comparable store sales growth of 18% to 21%", note=W53_REV)
# fiscal 2022
guide("Q4 FY21", 2022, outlook_elsewhere="the fiscal 2022 targets given on the call and the website only",
      outlook_elsewhere_quote=("The company will introduce fiscal year 2022 financial targets during its Q4 FY21 earnings conference call "
                               "starting today at 2:00 p.m. Pacific Time."),
      note="no fiscal 2022 figure in the release: the last full year's EPS stands and BASE is the latest quarter's revenue growth")
guide(2021, 2022, margin_words="the U.S. wage investment and supply chain costs to weigh on the fiscal 2022 operating margin",
      margin_words_quote=("We anticipate the planned wage investment in the U.S., along with increased supply chain costs primarily related "
                          "to inflationary pressures that began in the latter half of the fiscal year, will have an impact to operating margin "
                          "in fiscal 2022."),
      note="words (no field)")
GUIDES.sort(key=lambda g: g["published"])
for g in GUIDES:
    assert LO <= g["published"] <= CUT
    if g.get("rev_guide_usd_b"):
        assert g["rev_base_usd_b"] == BASE20 and g["published"] >= REL["Q4 FY20"][2]
for fy in {g["fy"] for g in GUIDES}:      # each fiscal year's guides in the order of publication (the builder reads the latest)
    pubs = [g["published"] for g in GUIDES if g["fy"] == fy]
    assert pubs == sorted(pubs), fy

# ── dividends: each rate from the filing that first states it as declared ──────────────────────────────────────────────────────────────
DIV = [dict(published=OTHER["SB112"][2], source="SB112", quarterly=0.36, annual=1.44,
            quote=quote(O["SB112"], "the Board of Directors approved a 20 percent increase in the company’s regular quarterly dividend and "
                                    "declared a cash dividend of $0.36 per share")),
       dict(published=REL["Q4 FY19"][2], source=REL["Q4 FY19"][0], quarterly=0.41, annual=1.64,
            quote=quote(R["Q4 FY19"], "The Board of Directors declared a cash dividend of $0.41 per share, an increase of 14%")),
       dict(published=REL["Q4 FY20"][2], source=REL["Q4 FY20"][0], quarterly=0.45, annual=1.80,
            quote=quote(R["Q4 FY20"], "The Board of Directors declared a cash dividend of $0.45 per share, an increase of 10%")),
       dict(published=REL["Q4 FY21"][2], source=REL["Q4 FY21"][0], quarterly=0.49, annual=1.96,
            quote=quote(R["Q4 FY21"], "The Board of Directors declared a cash dividend of $0.49 per share"))]
for d in DIV:
    assert d["annual"] == round(d["quarterly"] * 4, 2)
# the releases between declare the rate first stated earlier (no new rate)
for q in ("Q1 FY18", "Q2 FY18"):
    assert row(R[q], "Cash dividends declared per share", 1, after=STMT)[1][0] == 0.30, q
for q in ("Q3 FY18", "Q4 FY18", "Q1 FY19", "Q2 FY19", "Q3 FY19"):
    assert row(R[q], "Cash dividends declared per share", 1, after=STMT)[1][0] == 0.36, q
for q in ("Q1 FY20", "Q2 FY20", "Q3 FY20"):
    assert row(R[q], "Cash dividends declared per share", 1, after=STMT)[1][0] == 0.41, q
assert row(R["Q4 FY19"], "Cash dividends declared per share", 1, after=STMT)[1][0] == 0.41
for q in ("Q2 FY21", "Q3 FY21"):
    assert row(R[q], "Cash dividends declared per share", 1, after=STMT)[1][0] == 0.45, q
# Q1 FY21 holds two declarations of $0.45 (the release of 2020-10-29's, dated September 30, 2020, and the quarter's own); Q4 FY20 none
assert row(R["Q1 FY21"], "Cash dividends declared per share", 1, after=STMT)[1][0] == 0.90
quote(R["Q4 FY20"], "Subsequent to our year-end, on September 30, 2020, we declared a cash dividend of $0.45 per share")

THEME = {"CLOUD": "read on each vintage 10-K (theme_reads): its one cloud word is Starbucks' own IT systems; out of scope",
         "ECOMMERCE": "read on each vintage 10-K (theme_reads): e-commerce only as Starbucks' own closed business; out of scope",
         "STREAMING": "read on each vintage 10-K (theme_reads): no FY2018-FY2021 10-K names streaming; out of scope",
         "ENERGY_TRANSITION": "read on each vintage 10-K (theme_reads): Starbucks holds no reserves or refinery; out of scope",
         "EV": "live from 2020-01-01; read on each vintage 10-K (theme_reads): no 10-K names electric vehicles; out of scope",
         "CRYPTO": "live from 2020-10-21; read on each vintage 10-K (theme_reads): no 10-K names crypto; out of scope"}
POLICY = ("Starbucks' earnings releases print the fiscal-year targets again from the Q1 FY18 release: a GAAP EPS range (the East China "
          "gain in for fiscal 2018, the 53rd week's $0.10 in for fiscal 2021; the non-GAAP ranges also remove the recurring amortization, "
          "shown only), revenue growth (approximately 9-11% for fiscal 2018 with East China, then 'high single digits' words; 5% to 7%, "
          "then approximately 7% for fiscal 2019; 6% to 8% for fiscal 2020; dollar ranges for fiscal 2021, read as growth on fiscal 2020), "
          "words for the margin to fiscal 2020 and a GAAP operating margin range for fiscal 2021 (a level); the FY2018 10-Qs repeat the "
          "fiscal 2018 ranges, the later 10-Qs have no outlook section; the 8-K of 2020-04-08 withdraws the fiscal 2020 guidance and the "
          "8-K of 2020-06-10 gives a new GAAP EPS range; the Q3 FY20 release guides the Q4 FY20 revenue decline; from the Q4 FY21 release "
          "the fiscal 2022 targets are given on the call (not filed).")
DEALS = [dict(published=OTHER["SB111"][2], source="SB111",
              text=("'" + quote(O["SB111"], "On December 31, 2017, Starbucks Corporation completed the previously announced acquisition of "
                                            "the remaining 50% share of its East China (“East China JV”) business") + "' (in the figures from the "
                    "Q1 FY18 release, as published)")),
         dict(published=OTHER["SB113"][2], source="SB113",
              text=("'" + quote(O["SB113"], "Starbucks Corporation (NASDAQ: SBUX) today announced it will form a global coffee alliance with "
                                            "Nestlé S.A.") + "' (pending: text only until it closes)")),
         dict(published=OTHER["SB114"][2], source="SB114",
              text=("'" + quote(O["SB114"], "Pursuant to the terms of the TA and the MSDLA, at the closing of the Asset Transfer (the “Closing”), "
                                            "Nestlé paid the Company $7,150,000,000 in cash") + "' (closed August 26, 2018: in the figures from "
                    "the Q4 FY18 release, as published, the up-front payment amortized as revenue as the company accounts for it)")),
         dict(published=REL["Q4 FY21"][2], source=REL["Q4 FY21"][0],
              text=("'" + quote(R["Q4 FY21"], "In September, the company sold its 50% ownership interest in Starbucks Coffee Korea Co., Ltd.")
                    + "' (in the Q4 FY21 figures as published)"))]
UNREAD = ("not read: the investor presentations and investor days (June 2018, December 2018, December 2020: not filed), the conference "
          "calls and the targets the releases point to on the website, the 10-Qs' statements (each release prints the quarter), the proxy "
          "statements")

# ── assemble: the base sheet unchanged, the new facts appended ───────────────────────────────────────────────────────────────────────
for fy in TENK:
    SRC[KID[fy]]["supports"] = (f"the fiscal {fy} history vintage ({'five-year data ' + str(fy - 4) + '-' + str(fy) + ', ' if fy < 2021 else ''}"
                                f"statements {fy - 2}-{fy}), segments, the Item 1, competition, listing and dividend sentences, and the "
                                "live themes' words")
for q, (sid, *_r) in REL.items():
    SRC[sid].setdefault("supports", f"the {q} statement of earnings, comparable store sales, store data, balance sheet and targets")
F = copy.deepcopy(BASE)
F["_doc"] = BASE["_doc"] + EXT + (" (retro/README.md, 'SBUX 2018-2021'; a full-data batch: www.sec.gov and data.sec.gov served a generic "
                                  "client name on 2026-12-04); every earlier fact unchanged.")
F["sources"].update(SRC)
F["fiscal_calendar"]["fy_ends"] = FY_ENDS
F["fiscal_calendar"]["fy_end_sources"] = FY_END_SRC
F["history_vintages"] += V
F["prints"] += PRINTS
F["guides"] += GUIDES
F["dividends"] += DIV
F["one_off_tests"].update({str(k): v for k, v in sorted(ONE_OFF.items())})
F["guidance_policy_1821"] = POLICY
F["theme_reading_1821"] = THEME
F["deals_text_1821"] = DEALS
F["fy2018_reading_1821"] = FY18_READING
F["unread_1821"] = UNREAD
for k in ("listing", "price_basis", "rule_t", "events", "company_names", "distributions", "ticker", "fy2000_excluding_losses",
          "non_gaap_why", "comps_fy_quotes", "comps_10q_words", "guidance_policy", "theme_reading", "guidance_policy_1417",
          "theme_reading_1417", "deals_text_1417", "split_reading_1417", "splits"):
    assert F[k] == BASE0[k], k
for k in ("history_vintages", "prints", "guides", "dividends"):
    assert F[k][:len(BASE0[k])] == BASE0[k], k
assert all(F["sources"][k] == v for k, v in BASE0["sources"].items())
assert all(F["one_off_tests"][k] == v for k, v in BASE0["one_off_tests"].items())
assert all(F["fiscal_calendar"]["fy_ends"][k] == v for k, v in BASE0["fiscal_calendar"]["fy_ends"].items())
assert {k: v for k, v in F["fiscal_calendar"].items() if k not in ("fy_ends", "fy_end_sources")} == \
       {k: v for k, v in BASE0["fiscal_calendar"].items() if k not in ("fy_ends", "fy_end_sources")}
assert all(x["published"] >= LO for k in ("history_vintages", "prints", "guides", "dividends") for x in F[k][len(BASE0[k]):])
out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(DIR, "checklist_sbux_1821.json"), "w", encoding="utf-8") as fh:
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
    print(v["fy_label"], v["published"], v["eps_normalized"], v["prev_fy_op_margin"], v["tax_rate"], v["prev_fy_comps"], v["prev_fy_stores_growth"], v["groups"])
for y, d in ONE_OFF.items():
    print(y, d["net_per_share"], d["eps_without"], d["share_of_eps_without_pct"])
