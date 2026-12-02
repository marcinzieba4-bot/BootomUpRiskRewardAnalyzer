#!/usr/bin/env python3
"""
Extend retro/facts/ADBE.json with 2022-2026 (the facts public from 2022-01-01 to 2026-11-27) from Adobe's own filings (CIK 796343;
Adobe Inc.).

The 2008-2021 sheet (gen_adbe.py, gen_adbe_1013.py, gen_adbe_1417.py, then gen_adbe_1821.py) is the base: every earlier source, vintage,
print, guide, split, one-off test and the rule-T block are asserted unchanged, and this script only appends (the fiscal calendar gains the
year ends of FY2022-FY2025, the earlier ends asserted unchanged; 'events' gains the GENAI readings). As in the earlier generators, every
raw figure is read from its labelled row of a named table in its own filing (the row string is kept in the fact and written to the
verbatim checklist), every rate, margin and gap is computed here, never typed, every identity a statement carries is asserted, and every
quoted sentence is asserted word for word in its own filing. Figures are kept in thousands: every filing of the range prints millions, so
each figure is multiplied by 1,000. The FY2021-FY2025 10-Ks reserve Item 6 (no selected financial data), so each vintage takes three years
from its statement of income and carries the earlier years from the previous vintage (each year two filings print asserted equal). Only
filings accepted on or before 2026-11-27 are read. The downloads (keep them outside the repo, e.g. in the session scratchpad):

    python3 retro/tools/edgar.py index 796343 DIR
    python3 retro/tools/edgar.py fetch 796343 DIR --from 2021-01-01 --to 2026-12-02 --forms 8-K 10-K 8-K/A 10-K/A
    python3 retro/tools/edgar.py fetch 796343 DIR --from 2006-09-01 --to 2021-01-01 --forms 8-K 10-K 10-Q 10-K/A 8-K/A
    python3 retro/tools/edgar.py fetch 796343 DIR --from 1997-01-01 --to 2006-09-01 --forms 10-K 10-K405 10-K/A
    python3 -I retro/generators/adbe/gen_adbe.py DIR                # the 2008-2009 sheet
    python3 -I retro/generators/adbe/gen_adbe_1013.py DIR           # appends 2010-2013
    python3 -I retro/generators/adbe/gen_adbe_1417.py DIR           # appends 2014-2017
    python3 -I retro/generators/adbe/gen_adbe_1821.py DIR           # appends 2018-2021
    python3 -I retro/generators/adbe/gen_adbe_2226.py DIR           # appends 2022-2026; DIR/checklist_adbe_2226.json
    python3 -I retro/generators/adbe/gen_adbe_2226.py DIR --check   # compares with the committed sheet instead of writing it
    python3 -I retro/tools/verbatim.py DIR/checklist_adbe_2226.json

Run with python3 -I: the filings are untrusted input and are only read as text.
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
CUT = "2026-11-27"
START = "2022-01-01"
LAST_BASE_ID = 105

with open(OUT, encoding="utf-8") as fh:
    BASE = json.load(fh)
if CHECK:      # the committed sheet already holds this range: the base is its 2008-2021 part
    BASE = copy.deepcopy(BASE)
    BASE["sources"] = {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= LAST_BASE_ID}
    for k in ("history_vintages", "prints", "guides", "events"):
        BASE[k] = [x for x in BASE[k] if x["published"] < START]
    BASE["fiscal_calendar"]["fy_ends"] = {y: e for y, e in BASE["fiscal_calendar"]["fy_ends"].items() if int(y) <= 2021}
    BASE["fiscal_calendar"]["fy_end_sources"] = {y: e for y, e in BASE["fiscal_calendar"]["fy_end_sources"].items() if int(y) <= 2021}
    BASE["one_off_tests"] = {y: v for y, v in BASE["one_off_tests"].items() if int(y) <= 2021}
    BASE.pop("guidance_policy_2022", None)
    BASE["_doc"] = BASE["_doc"].split(" Extended to 2026")[0]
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
    return quote(path, m.group(0).strip())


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
TENK = {  # fiscal year: (id, accession, file pattern, published, filed text)
    2021: ("AD106", "0000796343-22-000032", "10-K__adbe-20211203.rows.txt", "2022-01-24",
           "accepted 2022-01-21 16:03 ET (after the close, a Friday); public before the open of 2022-01-24"),
    2022: ("AD107", "0000796343-23-000007", "10-K__adbe-20221202.rows.txt", "2023-01-18",
           "accepted 2023-01-17 16:34 ET (after the close); public before the open of 2023-01-18"),
    2023: ("AD108", "0000796343-24-000006", "10-K__adbe-20231201.rows.txt", "2024-01-17",
           "accepted 2024-01-16 20:01 ET (after the close); public before the open of 2024-01-17"),
    2024: ("AD109", "0000796343-25-000004", "10-K__adbe-20241129.rows.txt", "2025-01-14",
           "accepted 2025-01-13 16:02 ET (after the close); public before the open of 2025-01-14"),
    2025: ("AD110", "0000796343-26-000003", "10-K__adbe-20251128.rows.txt", "2026-01-16",
           "accepted 2026-01-15 17:01 ET (after the close); public before the open of 2026-01-16"),
}
REL = {  # quarter: (id, accession, published, release day, acceptance ET, before the open?)
    "Q1 FY22": ("AD111", "0000796343-22-000087", "2022-03-23", "March 22", "2022-03-22 16:06", False),
    "Q2 FY22": ("AD112", "0000796343-22-000150", "2022-06-17", "June 16", "2022-06-16 16:06", False),
    "Q3 FY22": ("AD113", "0000796343-22-000183", "2022-09-15", "September 15", "2022-09-15 08:03", True),
    "Q4 FY22": ("AD114", "0000796343-22-000225", "2022-12-16", "December 15", "2022-12-15 16:06", False),
    "Q1 FY23": ("AD115", "0000796343-23-000044", "2023-03-16", "March 15", "2023-03-15 16:06", False),
    "Q2 FY23": ("AD116", "0000796343-23-000133", "2023-06-16", "June 15", "2023-06-15 16:06", False),
    "Q3 FY23": ("AD117", "0000796343-23-000198", "2023-09-15", "September 14", "2023-09-14 16:06", False),
    "Q4 FY23": ("AD118", "0000796343-23-000252", "2023-12-14", "December 13", "2023-12-13 16:06", False),
    "Q1 FY24": ("AD119", "0000796343-24-000057", "2024-03-15", "March 14", "2024-03-14 16:07", False),
    "Q2 FY24": ("AD120", "0000796343-24-000140", "2024-06-14", "June 13", "2024-06-13 16:06", False),
    "Q3 FY24": ("AD121", "0000796343-24-000200", "2024-09-13", "September 12", "2024-09-12 16:06", False),
    "Q4 FY24": ("AD122", "0000796343-24-000250", "2024-12-12", "December 11", "2024-12-11 16:06", False),
    "Q1 FY25": ("AD123", "0000796343-25-000052", "2025-03-13", "March 12", "2025-03-12 16:06", False),
    "Q2 FY25": ("AD124", "0000796343-25-000064", "2025-06-13", "June 12", "2025-06-12 16:19", False),
    "Q3 FY25": ("AD125", "0000796343-25-000102", "2025-09-12", "September 11", "2025-09-11 16:06", False),
    "Q4 FY25": ("AD126", "0000796343-25-000135", "2025-12-11", "December 10", "2025-12-10 16:05", False),
    "Q1 FY26": ("AD127", "0000796343-26-000048", "2026-03-13", "March 12", "2026-03-12 16:09", False),
    "Q2 FY26": ("AD128", "0000796343-26-000109", "2026-06-12", "June 11", "2026-06-11 16:08", False),
    "Q3 FY26": ("AD129", "0000796343-26-000147", "2026-09-11", "September 10", "2026-09-10 16:06", False),
}
BASE_REL = {"Q1 FY21": ("AD94", "0000796343-21-000063"), "Q2 FY21": ("AD95", "0000796343-21-000146"),
            "Q3 FY21": ("AD96", "0000796343-21-000198"), "Q4 FY21": ("AD97", "0000796343-21-000247")}
OTHER = {  # 8-Ks read that add no number (text only): accession, published, acceptance ET (and when), title, supports
    "AD130": ("0000796343-22-000085", "2022-03-18", "2022-03-17 16:13 ET (after the close)",
              "Adobe 8-K (Items 8.01, 9.01), 2022-03-17: the unsolicited mini-tender offer by Tutanota LLC",
              "the mini-tender offer for up to 100,000 shares (text only)"),
    "AD131": ("0001193125-22-186450", "2022-07-01", "2022-06-30 21:33 ET (after the close)",
              "Adobe 8-K (Items 1.01, 1.02, 2.03, 9.01), 2022-06-30: the five-year revolving credit agreement",
              "the revolving credit agreement replacing that of 2018 (text only)"),
    "AD132": ("0001140361-22-033412", "2022-09-15", "2022-09-15 09:20 ET (before the open)",
              "Adobe 8-K (Items 1.01, 8.01, 9.01), 2022-09-15: the merger agreement with Figma, Inc.",
              "the pending Figma acquisition (text until it closes; it never closed)"),
    "AD133": ("0001193125-23-010953", "2023-01-20", "2023-01-19 16:06 ET (after the close)",
              "Adobe 8-K (Items 1.01, 2.03, 9.01), 2023-01-19: the delayed draw term loan for the Figma acquisition",
              "an up to $3.5 billion term loan for the pending Figma acquisition (text only)"),
    "AD134": ("0000796343-23-000254", "2023-12-18", "2023-12-18 08:01 ET (before the open)",
              "Adobe 8-K (Items 1.01, 1.02, 8.01, 9.01), 2023-12-18: the termination of the Figma merger agreement",
              "the mutual termination and the $1 billion termination fee (text; the fee is in the Q1 FY24 print as published)"),
    "AD135": ("0001193125-24-087244", "2024-04-05", "2024-04-04 16:06 ET (after the close)",
              "Adobe 8-K (Items 1.01, 9.01), 2024-04-04: the underwriting agreement and the 2027-2034 notes",
              "senior notes (in the balance sheets as published)"),
    "AD136": ("0001193125-25-008409", "2025-01-21", "2025-01-17 16:05 ET (after the close, a Friday; 2025-01-20 was a market holiday)",
              "Adobe 8-K (Items 1.01, 9.01), 2025-01-17: the underwriting agreement and the 2028-2035 notes",
              "senior notes (in the balance sheets as published)"),
    "AD137": ("0000796343-26-000101", "2026-04-22", "2026-04-21 16:07 ET (after the close)",
              "Adobe 8-K (Items 5.02, 5.07, 8.01, 9.01), 2026-04-21: the annual meeting and the $25 billion repurchase program",
              "the repurchase authority of up to $25 billion through April 30, 2030 (capital return text only)"),
    "AD138": ("0000796343-26-000144", "2026-09-09", "2026-09-08 16:38 ET (after the close)",
              "Adobe 8-K (Items 5.02, 7.01, 9.01), 2026-09-08: the appointment of a new chief executive officer",
              "the chief executive officer transition effective December 1, 2026 (text only)"),
}
SRC = {}
for fy, (sid, acc, pat, pub, filed) in TENK.items():
    SRC[sid] = dict(published=pub, filed=filed, title=f"Adobe Inc. 10-K for fiscal {fy}", url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt")
for q, (sid, acc, pub, day, acc_t, bmo) in REL.items():
    SRC[sid] = dict(published=pub, filed=(f"accepted {acc_t} ET (before the open)" if bmo
                                          else f"accepted {acc_t} ET (after the close); public before the open of {pub}"),
                    title=f"Adobe {q} earnings release (8-K exhibit 99.1)", url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt")
for sid, (acc, pub, acc_t, title, sup) in OTHER.items():
    SRC[sid] = dict(published=pub, filed=f"accepted {acc_t}" + ("" if "before the open" in acc_t else f"; public before the open of {pub}"),
                    title=title, url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt", supports=sup)
for s in SRC.values():
    assert START <= s["published"] <= CUT
K = {fy: doc(acc, "tenk", pat) for fy, (sid, acc, pat, pub, filed) in TENK.items()}
R = {q: doc(acc, "eightk", "EX-99.1__*.rows.txt") for q, (sid, acc, *_r) in REL.items()}
R.update({q: doc(acc, "eightk", "EX-99.1__*.rows.txt") for q, (sid, acc) in BASE_REL.items()})
O = {sid: doc(acc, "eightk", "8-K*.rows.txt") for sid, (acc, *_r) in OTHER.items()}
KID = {fy: TENK[fy][0] for fy in TENK}
SC = 1000.0     # every filing of the range prints millions (asserted from each statement's heading)
for fy in TENK:
    t = text(K[fy])
    i = t.index("CONSOLIDATED STATEMENTS OF INCOME (In millions")
    assert i > 0, fy
for q in R:
    t = text(R[q])
    i = t.index("Statements of Income")
    assert "(In millions" in t[i:i + 80], q

# ── the fiscal calendar: each new year's end from the Q4 release that first prints it (its statements' column header) ────────────────
NEW_ENDS = {2022: ("2022-12-02", R["Q4 FY22"], "AD114"), 2023: ("2023-12-01", R["Q4 FY23"], "AD118"),
            2024: ("2024-11-29", R["Q4 FY24"], "AD122"), 2025: ("2025-11-28", R["Q4 FY25"], "AD126")}
FY_ENDS, FY_END_SRC = dict(BASE["fiscal_calendar"]["fy_ends"]), dict(BASE["fiscal_calendar"]["fy_end_sources"])
for fy, (iso, path, sid) in NEW_ENDS.items():
    assert long_date(iso) in text(path), (fy, iso)
    note(path, long_date(iso))
    FY_ENDS[str(fy)], FY_END_SRC[str(fy)] = iso, sid
assert FY_ENDS["2021"] == "2021-12-03"

# ── the 10-Ks: statements of income (three years each: Item 6 is reserved), segments, cash flow ──────────────────────────────────────
for fy in TENK:
    note(K[fy], grab(K[fy], r"ITEM 6\. \[RESERVED\]"))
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
    'Operating income' row with three figures (millions times 1,000)."""
    path = K[fy]
    ls = lines(path)
    hits = [i for i, ln in enumerate(ls) if ln.split(" | ")[0].rstrip(". ") == "Gross profit" and cells(ln, 3)
            and any(x.split(" | ")[0].rstrip(". ") == "Operating income" and cells(x, 3) for x in ls[i:i + 15])]
    blk = ls[hits[-1] - 14:hits[-1] + 30]

    def g(labs, required=True, per_share=False):
        for ln in blk:
            if ln.split(" | ")[0].rstrip(". ") in labs and cells(ln, 3):
                note(path, ln)
                return ln, [v if per_share else v * SC for v in cells(ln, 3)]
        assert not required, (fy, labs)
        return None, [0.0, 0.0, 0.0]
    get = {"rev": g(("Total revenue",)), "cost": g(("Total cost of revenue",)), "gp": g(("Gross profit",)),
           "rd": g(("Research and development",)), "ms": g(("Sales and marketing",)), "ga": g(("General and administrative",)),
           "fee": g(("Acquisition termination fee",), required=False),
           "oi": g(("Operating income",)), "inv": g(("Investment gains (losses), net",)),
           "pre": g(("Income before income taxes",)), "tax": g(("Provision for income taxes", "Provision for (benefit from) income taxes")),
           "ni": g(("Net income",)), "eps": g(("Diluted net income per share",), per_share=True),
           "sh": g(("Shares used to compute diluted net income per share",))}
    out = {}
    for i, y in enumerate((fy, fy - 1, fy - 2)):
        assert near(get["rev"][1][i] - get["cost"][1][i], get["gp"][1][i], 1500.0), (fy, y, "gross profit")
        out[y] = {k: get[k][1][i] for k in get}
    out["rows"] = [get[k][0] for k in ("rev", "gp", "rd", "ms", "ga", "oi", "pre", "tax", "eps", "sh")]
    IS[fy] = out
    return out


for fy in TENK:
    income_statement(fy)
for a, b in ((2021, 2022), (2022, 2023), (2023, 2024), (2024, 2025)):     # each year two statements print is the same in both
    for y in set(k for k in IS[a] if k != "rows") & set(k for k in IS[b] if k != "rows"):
        for k in ("rev", "gp", "rd", "ms", "ga", "fee", "oi", "pre", "tax", "ni", "eps", "sh"):
            assert IS[a][y][k] == IS[b][y][k], (a, b, y, k, "a later 10-K restates a year: decide it before building")
V20 = BASE["history_vintages"][-1]
assert V20["fy_label"] == "FY20"
for y in (2019, 2020):      # the FY2021 10-K's statement years equal the FY2020 vintage (both in millions)
    assert IS[2021][y]["eps"] == V20["eps_normalized"][str(y)], y
    assert round(IS[2021][y]["rev"] / 1e6, 6) == V20["revenue_usd_b"][str(y)], y
    assert round(IS[2021][y]["sh"] / 1000, 3) == V20["diluted_shares_m"][str(y)], y
# the FY2021 10-K's year equals the Q4 FY21 print's full year in the base sheet
P21 = next(p for p in BASE["prints"] if p["quarter"] == "Q4 FY21")["fy_actual"]
assert IS[2021][2021]["eps"] == P21["eps_normalized"] and round(IS[2021][2021]["rev"] / 1e6, 6) == P21["revenue_usd_b"]
assert round(IS[2021][2021]["sh"] / 1000, 3) == P21["diluted_shares_m"]

# ── one-off tests (the AAPL FY2002 test and its mirror) on the items each year's latest filing lists: the statements' investment gains
# (losses) and acquisition termination fee lines with the reconciliations of the provision for income taxes; after tax, against the
# year's net income without them (each year from the latest 10-K that prints it in its statement)
TAXR = {}
for fy in TENK:
    hdr = "Reconciliation of Provision for (Benefit from) Income Taxes" if fy <= 2022 else "Reconciliation of Provision for Income Taxes"
    note(K[fy], hdr)
    t = lines(K[fy])
    i0 = next(i for i, ln in enumerate(t) if ln == hdr)
    blk = t[i0:i0 + 16]
    TAXR[fy] = {ln.split(" | ")[0]: (ln, cells(ln, 3)) for ln in blk if cells(ln, 3) and not ln.startswith("(")}
    for ln in blk:
        if cells(ln, 3) and not ln.startswith("("):
            note(K[fy], ln)
for fy, labs in TAXR.items():     # the items each reconciliation lists that are not recurring operations: only the IP transfers of 2020 and
    for lab in labs:              # the termination fee of 2024 (the rest are statutory, credits, settlements, state, stock compensation)
        assert lab in ("Computed “expected” tax expense", "Tax expense computed at U.S. federal statutory rate", "Impacts of intra-entity IP transfers",
                       "Effects of non-U.S. operations", "Stock-based compensation", "Tax credits", "Resolution of income tax examinations",
                       "Tax settlements", "State tax expense, net of federal benefit", "Other", "Acquisition termination fee",
                       "Provision for (benefit from) income taxes", "Provision for income taxes"), (fy, lab)
FEE_Q = {fy: quote(K[fy], "During fiscal 2024, we incurred a $1 billion termination fee which resulted from termination of the Figma "
                         "transaction.") for fy in (2024, 2025)}
ONE_OFF = {}
LATEST = {2021: 2023, 2022: 2024, 2023: 2025, 2024: 2025, 2025: 2025}
for y, fy in LATEST.items():
    st = IS[fy][y]
    fee_tax = TAXR[fy].get("Acquisition termination fee", (None, [0, 0, 0]))[1][fy - y] * SC   # the fee's tax line: not deductible
    fee_after = st["fee"]                                      # the fee after tax: the full amount (its tax line reverses the benefit)
    assert y != 2024 or (st["fee"] == 1000000.0 and near(fee_tax, 0.21 * st["fee"], 1000.0))
    net = fee_after - st["inv"] * (1 - 0.21)                  # + a charge, − a gain (investment gains taxed at the statutory rate)
    without = st["ni"] + net
    ONE_OFF[y] = dict(charges_k=st["fee"] + max(-st["inv"], 0), gains_k=max(st["inv"], 0), net_income_k=st["ni"], source=KID[fy],
                      share_of_net_income_without_pct=r1(net / without * 100),
                      rows=[ln for ln in IS[fy]["rows"] if ln],
                      note=("the statement of income's acquisition termination fee (the Figma termination fee, not deductible: the "
                            "reconciliation's 'Acquisition termination fee' line is its tax at the statutory rate) and investment gains "
                            "(losses), net (after tax at the statutory rate), against net income without them"
                            + (f"; '{FEE_Q[2025]}'" if y == 2024 else "")))
    assert abs(net) < 0.5 * without, (y, "a year near the one-off tests: decide it before building")
assert ONE_OFF[2024]["charges_k"] >= 1000000.0

SEG_HDR = "(dollars in millions) | Digital Media | Digital Experience | Publishing and Advertising | Total"


def segments(fy):
    path = K[fy]
    ls = lines(path)
    i0 = max(i for i, ln in enumerate(ls) if ln == SEG_HDR)
    note(path, SEG_HDR)
    names = [n for n in SEG_HDR.split(" | ")[:-1] if not n.startswith("(")]
    i1 = next(i for i in range(i0, len(ls)) if ls[i] == f"Fiscal {fy}")
    i2 = next(i for i in range(i0, len(ls)) if ls[i] == f"Fiscal {fy - 1}")
    cur, prv = ls[i1 + 1], ls[i2 + 1]
    assert cur.startswith("Revenue | ") and prv.startswith("Revenue | ")
    note(path, cur), note(path, prv)
    cv = [num(c) * SC for c in cur.split(" | ")[1:]]
    pv = [num(c) * SC for c in prv.split(" | ")[1:]]
    assert len(cv) == len(names) + 1 and near(sum(cv[:-1]), cv[-1], 2000) and near(sum(pv[:-1]), pv[-1], 2000)
    assert cv[-1] == IS[fy][fy]["rev"]
    groups = [[n, round(cv[i] / 1e6, 4), (r1(pct(pv[i], cv[i])) if pv[i] else None)] for i, n in enumerate(names)]
    return sorted(groups, key=lambda g: -g[1]), [cur, prv]


def cash_flow(fy):
    path = K[fy]
    cfo_s, cfo = row(path, "Net cash provided by operating activities", 3, after="CONSOLIDATED STATEMENTS OF CASH FLOWS", scale=SC)
    cap_s, cap = row(path, "Purchases of property and equipment", 3, after="CONSOLIDATED STATEMENTS OF CASH FLOWS", scale=SC)
    tre_s, tre = row(path, "Repurchases of common stock", 3, after="CONSOLIDATED STATEMENTS OF CASH FLOWS", scale=SC)
    return cfo_s, cfo[0], cap_s, cap[0], tre_s, tre[0]


# ── the 10-Ks' own words (the "why", the listing, the dividend, the cloud and the live themes) ─────────────────────────────────────────
WHY_OPEN = {}
for fy in TENK:
    if fy <= 2022:
        WHY_OPEN[fy] = grab(K[fy], r"Founded in 1982, Adobe is one of the largest and most diversified software companies in the world\.")
    elif fy <= 2024:
        WHY_OPEN[fy] = grab(K[fy], r"Adobe is a global technology company with a mission to change the world through personalized digital "
                                   r"experiences\.")
    else:
        WHY_OPEN[fy] = grab(K[fy], r"Adobe’s mission is to empower everyone to create\. We build innovative platforms and tools that unleash "
                                   r"creativity, productivity and personalized customer experiences\.")
COMP = {fy: grab(K[fy], r"The markets for our (products and services|products, services and solutions|solutions) are rapidly evolving and "
                        r"intensely competitive\.|The markets for our products and services are characterized by intense competition[^.]*\.")
        for fy in TENK}
RIVALS = {}
for fy in TENK:
    if fy <= 2022:
        RIVALS[fy] = grab(K[fy], r"Our Adobe Experience Cloud solutions face competition from large, established companies[^.]*\.")
    elif fy <= 2024:
        RIVALS[fy] = grab(K[fy], r"We compete in a rapidly evolving and growing market and face significant direct or indirect competition from: "
                                 r"•software companies and AI companies;")
    else:
        RIVALS[fy] = grab(K[fy], r"We compete with software companies, AI companies, hardware manufacturers, operating system developers, and "
                                 r"social media companies across our business\.")
LISTING = {fy: quote(K[fy], "Our common stock is traded on the Nasdaq Global Select Market under the symbol “ADBE.”") for fy in TENK}
DIV = {fy: quote(K[fy], "We do not anticipate paying any cash dividends in the foreseeable future.") for fy in TENK}
for fy in TENK:     # no 10-K of the range calls the business cyclical
    assert "cyclical" not in text(K[fy]).lower(), fy
CLOUD_Q = {fy: grab(K[fy], r"We offer many of our products via a (Software-as-a-Service \(“SaaS”\)|SaaS) model or a managed services model "
                           r"\(both of which are referred to as hosted or cloud-based\)[^.]*\.") for fy in TENK}
CLOUD_TREND = {fy: grab(K[fy], r"(Adobe’s Digital Media|Our Digital Media) segment (also )?includes our Adobe Document Cloud business, a "
                               r"unified, cloud-based document services platform[^.]*\.|Adobe Lightroom is our cloud-based photo app[^.]*\.")
               for fy in TENK}
assert all(("Document Cloud" in CLOUD_TREND[fy]) == (fy <= 2024) for fy in TENK)
# the live themes other than OFFSHORE and CLOUD, each read on the vintage's own words: a quotation where the 10-K has the theme's words,
# else the words it lacks; GENAI (2022-11-30) and GLP1 (2023-08-08) are new in the range
low = {fy: text(K[fy]).lower() for fy in TENK}
THEME_WORDS = {}
for fy in TENK:
    tw = {}
    tw["ECOMMERCE"] = (grab(K[fy], r"Adobe Commerce offers a highly customizable, end-to-end (e-commerce )?platform to manage, personalize and "
                                   r"optimize the commerce experience[^.]*\.") if fy >= 2023 else
                       grab(K[fy], r"•Content and commerce\. Our solutions help customers manage, deliver and optimize content delivery[^.]*\."))
    tw["ECOMMERCE_OWN"] = True
    assert "primetime" not in low[fy], fy
    for w in ("cord-cutting", "cord cutting", "pay-tv", "pay tv"):
        assert w not in low[fy], (fy, w)
    streams = re.findall(r"[^.]{0,80}streaming[^.]{0,80}", low[fy])
    assert all("streaming web data" in s or "media players for streaming entertainment" in s for s in streams), (fy, streams)
    if streams:
        tw["STREAMING"] = grab(K[fy], r"[^.]*including streaming web data[^.]*\.")
        tw["STREAMING_DATA"] = True
    else:
        tw["STREAMING"] = None
    tw["STREAMING_PAYTV"] = None
    if fy <= 2022:
        tw["ENERGY_TRANSITION"] = quote(K[fy], "Climate change may have a long-term impact on our business.")
    else:
        tw["ENERGY_TRANSITION"] = quote(K[fy], "Catastrophic events, including events associated with climate change, may disrupt our business and "
                                               "adversely affect our financial condition and results of operations.")
    tw["ENERGY_TRANSITION_2"] = grab(K[fy], r"Our major sites in California, Utah and India are vulnerable to [^.]*\.|"
                                            r"[^.]*natural disasters, including climate-related events[^.]*\.")
    for w in ("greenhouse", "natural gas", "fossil", " oil ", " oil,", "petroleum", "refinery", "refineries", "coal"):
        assert w not in low[fy], (fy, w)
    for w in ("electric vehicle", "electric-vehicle", "battery", "batteries"):
        assert w not in low[fy], (fy, w)
    tw["EV"] = None
    for w in ("crypto", "blockchain", "bitcoin", "digital currenc", "distributed ledger", "stablecoin"):
        assert w not in low[fy], (fy, w)
    tw["CRYPTO"] = None
    for w in ("glp-1", "glp1", "obesity", "semaglutide", "tirzepatide", "weight loss", "weight-loss"):
        assert w not in low[fy], (fy, w)
    tw["GLP1"] = None
    THEME_WORDS[fy] = tw
# GENAI: the FY2021 and FY2022 10-Ks name AI only in Adobe's own offerings (Adobe Sensei) and as a risk of building it (ethics, cost);
# from the FY2023 10-K the competition risk factor names companies offering generative AI among the competitors
AI_WORDS = {2021: grab(K[2021], r"Adobe Experience Cloud offers domain-specific AI services powered by Adobe Sensei[^.]*\."),
            2022: grab(K[2022], r"We are increasingly building AI into many of our offerings\.")}
AI_RISK22 = grab(K[2022], r"Uncertainty around new and emerging AI applications such as generative AI content creation may require additional "
                          r"investment[^.]*\.")
for fy in (2021, 2022):
    assert "compete directly" not in low[fy] and "ai companies" not in low[fy], fy
GENAI_EVENTS = []
for fy in (2023, 2024, 2025):
    heading = grab(K[fy], r"We participate in rapidly evolving and intensely competitive markets, and, if we do not compete effectively, our "
                          r"(operating results could suffer|business and financial results could materially suffer)\.")
    risk = grab(K[fy], r"For example, we face increasing competition from companies offering [^.]*\.")
    rival = RIVALS[fy]
    offering = (grab(K[fy], r"With Adobe Firefly, we believe we compete well by offering generative AI capabilities[^.]*\.") if fy == 2023 else
                grab(K[fy], r"For example, with Adobe Firefly, we believe we compete well by offering generative AI models designed to be safe for "
                            r"commercial use[^.]*?natively integrated into our products") if fy == 2024 else
                grab(K[fy], r"In the artificial intelligence \(“AI”\) era, we are harnessing the power of AI across our solutions[^.]*\."))
    GENAI_EVENTS.append(dict(published=TENK[fy][3], id=KID[fy], theme="GENAI", kind="genai_company_acknowledged", doc=f"FY{fy} 10-K",
                             heading=heading, risk_quote=risk, rival_quote=rival, offering=offering,
                             offering_short="Adobe builds generative AI (Adobe Firefly) into its own products",
                             risk_short={2023: "companies offering text-to-image generative AI that may compete directly with its creative offerings",
                                         2024: "companies offering text-to-image, text-to-video and multi-modal generative AI that compete directly "
                                               "with its creative offerings",
                                         2025: "companies offering generative and agentic AI solutions"}[fy]))
BUSINESS = {fy: "Digital Media (Creative Cloud, Document Cloud), Digital Experience (Adobe Experience Cloud) and Publishing and Advertising "
                "software and services" for fy in TENK}
for fy, b in BUSINESS.items():
    for nm in re.findall(r"\(([^)]*)\)", b):
        for w in nm.split(", "):
            assert w in text(K[fy]), (fy, w)


def vintage(fy, prev):
    """The ten fiscal years to fy: the three years of the fy 10-K's statement of income (EPS, revenue and diluted shares), the years
    before carried from the previous vintage (the latest filing that reports them)."""
    sid, pub = KID[fy], TENK[fy][3]
    years = list(range(fy - 9, fy + 1))
    stmt = set(range(fy - 2, fy + 1))
    eps, eps_src, eps_pub, rev, rev_src, sh, sh_src = {}, {}, {}, {}, {}, {}, {}
    for y in years:
        k = str(y)
        if y in stmt:
            eps[k], eps_src[k], eps_pub[k] = IS[fy][y]["eps"], sid, pub
            rev[k], rev_src[k] = round(IS[fy][y]["rev"] / 1e6, 6), sid
            sh[k], sh_src[k] = round(IS[fy][y]["sh"] / 1000, 3), sid
            if k in prev["eps_normalized"]:
                assert eps[k] == prev["eps_normalized"][k] and rev[k] == prev["revenue_usd_b"][k], (fy, y, "a year differs")
                assert sh[k] == prev["diluted_shares_m"][k], (fy, y, "diluted shares differ")
        else:
            eps[k], eps_src[k], eps_pub[k] = prev["eps_normalized"][k], prev["eps_sources"][k], prev["eps_published"][k]
            rev[k], rev_src[k] = prev["revenue_usd_b"][k], prev["revenue_sources"][k]
            sh[k], sh_src[k] = prev["diluted_shares_m"][k], prev["shares_sources"][k]
    st = IS[fy][fy]
    om = st["oi"] / st["rev"] * 100
    groups, seg_rows = segments(fy)
    cfo_s, cfo, cap_s, cap, tre_s, tre = cash_flow(fy)
    prv = IS[fy][fy - 1]
    srcs = sorted({sid, *eps_src.values(), *rev_src.values(), *sh_src.values()} - {sid}, key=lambda s: int(s[2:]))
    fee = (f"; the FY{fy} 10-K's statement of income lists fiscal 2024's $1,000 million acquisition termination fee (the Figma termination "
           f"fee, not deductible), {ONE_OFF[2024]['share_of_net_income_without_pct']:.1f}% of the year's net income without it and its "
           "investment gains, under half, so fiscal 2024 stands at GAAP") if fy >= 2024 else ""
    v = dict(published=pub, sources=[sid] + srcs, fy_label=f"FY{fy % 100:02d}", company="Adobe Inc.", exchange="Nasdaq",
             fiscal_year="ends on the Friday closest to November 30", kind="DURABLE",
             why=(f"'{WHY_OPEN[fy]}' '{COMP[fy]}' '{RIVALS[fy]}' (FY{fy} 10-K); DURABLE: the 10-K does not call the business cyclical "
                  "(the word does not appear in it)"),
             business_line=BUSINESS[fy],
             eps_normalized=eps, eps_sources=eps_src, eps_published=eps_pub, revenue_usd_b=rev, revenue_sources=rev_src,
             diluted_shares_m=sh, shares_sources=sh_src, pe_window_start=None,
             statement_years=[fy - 2, fy - 1, fy], carried_from=prev["fy_label"],
             normalization=(f"GAAP diluted EPS, each year from the latest filing that reports it (the FY{fy} 10-K reserves Item 6, so its "
                            f"statement of income gives {fy - 2}-{fy} and the earlier years come from the 10-K filings before it), on the "
                            "AS_OF share basis; no year is near the AAPL FY2002 test or its mirror on the items the statements list "
                            "(restructuring and other charges, acquired in-process research and development, investment gains and losses: at "
                            "most 25.6% of a year's pre-tax income without them, 2001), nor the U.S. Tax Act's charges of fiscal 2018 and the "
                            "fiscal 2020 'non-recurring tax benefits' of the intra-entity transfers of IP rights (benefits under half of that "
                            "year's net income without them)" + fee + ", and the company's non-GAAP figures also exclude stock-based "
                            "compensation and the amortization of purchased intangibles, which recur, so GAAP stands (the CRM, AVGO and PFE "
                            "rule)"),
             margin_signal_name="Operating margin change",
             prev_fy_op_margin=r2(om), prev_fy_op_margin_note=f"FY{fy % 100:02d} operating income ${st['oi'] / 1000:,.1f}M / revenue ${st['rev'] / 1000:,.1f}M (FY{fy} 10-K)",
             prev_fy_gross_margin=r2(st["gp"] / st["rev"] * 100), prev_fy_sales_growth=r1(pct(prv["rev"], st["rev"])),
             fcf_b=round((cfo + cap) / 1e6, 3), fcf_label=f"FY{fy % 100:02d}",
             fcf_note=f"net cash provided by operating activities ${cfo / 1000:,.1f}M less purchases of property and equipment ${-cap / 1000:,.1f}M",
             dividend_annual=0.0, dividend_note=f"none: '{DIV[fy]}' (FY{fy} 10-K)",
             groups=groups, groups_basis=f"FY{fy % 100:02d} segment revenue (FY{fy} 10-K)",
             cash_return_text=f"repurchases ${-tre / 1e6:.2f}B in FY{fy % 100:02d} (repurchases of common stock, the cash flows); no dividend",
             rows=dict(segments=seg_rows, cfo=cfo_s, capex=cap_s, treasury=tre_s, statement=IS[fy]["rows"]),
             listing_quote=LISTING[fy],
             prev_fy_pretax_margin=r2(st["pre"] / st["rev"] * 100),
             prev_fy_pretax_margin_note=f"FY{fy % 100:02d} income before income taxes ${st['pre'] / 1000:,.1f}M / revenue ${st['rev'] / 1000:,.1f}M (FY{fy} 10-K)",
             tax_rate=round(st["tax"] / st["pre"], 3),
             tax_note=f"FY{fy % 100:02d} provision for income taxes ${st['tax'] / 1000:,.1f}M / pre-tax ${st['pre'] / 1000:,.1f}M (FY{fy} 10-K)",
             published_note=f"FY{fy} 10-K",
             cloud_quote=CLOUD_Q[fy], cloud_trend_quote=CLOUD_TREND[fy], theme_words=THEME_WORDS[fy])
    if fy in AI_WORDS:
        v["ai_words"] = AI_WORDS[fy] + (f"' '{AI_RISK22}" if fy == 2022 else "")
    return v


V = []
prev = V20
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
DEBT_L = ("Debt",)
TAX_L = ("Provision for income taxes", "Provision for (benefit from) income taxes")


def release(q):
    path = R[q]
    g = lambda lab, n=2, s=SC: row(path, lab, n, after="Statements of Income", scale=s)
    d = {k: g(lab) for k, lab in (("sales", "Total revenue"), ("gp", "Gross profit"), ("rd", "Research and development"),
                                  ("ms", "Sales and marketing"), ("ga", "General and administrative"), ("op", "Operating income"),
                                  ("pre", "Income before income taxes"), ("tax", TAX_L), ("shares", SHARES_L))}
    d["eps"] = g(EPS_L, s=1.0)
    d["def1"] = row(path, "Deferred revenue", 2, after="Balance Sheets", scale=SC)
    d["def2"] = row(path, "Deferred revenue", 2, after="Balance Sheets", nth=2, scale=SC)
    d["cash"] = row(path, "Cash and cash equivalents", 2, after="Balance Sheets", scale=SC)
    d["sti"] = row(path, "Short-term investments", 2, after="Balance Sheets", scale=SC)
    d["debt"] = row(path, DEBT_L, 2, after="Total current liabilities", scale=SC)     # the long-term line (a current one may precede it)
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
for q, (sid, acc) in BASE_REL.items():     # the base sheet's FY21 prints agree with these readings
    p = next(p for p in BASE["prints"] if p["quarter"] == q)
    assert p["raw"]["sales_k"] == REL_DATA[q]["sales"][1][0] and p["period_end"] == REL_DATA[q]["period_end"], q
    assert p["eps_q"] == REL_DATA[q]["eps"][1][0], q
NEXT_MONTH = {1: "June", 2: "September", 3: "December", 4: "March"}
FEE_REL = row(R["Q1 FY24"], "Acquisition termination fee", 2, after="Statements of Income")[0]
FEE_REL_N = quote(R["Q1 FY24"], "(*) Associated with the Figma transaction, and includes deal costs, certain professional fees and the "
                                "termination fee")
SEMRUSH_Q2 = grab(R["Q2 FY26"], r"[^.]*approximately \$40 million from Semrush\.")
PRINTS = []
for q in REL:
    i = QUARTERS.index(q)
    d, prv, ya = REL_DATA[q], REL_DATA[QUARTERS[i - 1]], REL_DATA[QUARTERS[i - 4]]
    qn, fy = int(q[1]), 2000 + int(q[-2:])
    sid, acc, pub, day, acc_t, bmo = REL[q]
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
    assert raw["op_income_prior_k"] == ya["op"][1][0], (q, "the year-ago operating income equals the year-ago release's")
    assert raw["gross_profit_prior_k"] == ya["gp"][1][0], (q, "the year-ago gross profit column equals the year-ago release's")
    for k in ("rd", "ms", "ga"):
        assert d[k][1][1] == ya[k][1][0], (q, k, "the year-ago expense column equals the year-ago release's")
    gm, gm0 = raw["gross_profit_k"] / raw["sales_k"] * 100, raw["gross_profit_prior_k"] / raw["sales_prior_k"] * 100
    om, om0 = raw["op_income_k"] / raw["sales_k"] * 100, raw["op_income_prior_k"] / raw["sales_prior_k"] * 100
    ox, ox0 = raw["rd_k"] + raw["ms_k"] + raw["ga_k"], raw["rd_prior_k"] + raw["ms_prior_k"] + raw["ga_prior_k"]
    cash = d["cash"][1][0] + d["sti"][1][0]
    debt = d["debt"][1][0]
    nq = qn % 4 + 1
    when = (f"before the open on {day}: 8-K accepted {acc_t} ET; public that day {pub}" if bmo
            else f"after the close on {day}: 8-K accepted {acc_t} ET; public before the open of the next trading day {pub}")
    notes = []
    if q == "Q1 FY22":
        notes.append("the year-ago quarter (Q1 FY21) had 14 weeks, this one 13, as published")
    if q == "Q1 FY24":
        notes.append(f"the quarter's operating income carries the $1,000 million acquisition termination fee paid to Figma (its own statement "
                     f"line; the opex signal's R&D, sales and marketing and G&A exclude it): '{FEE_REL}'; '{FEE_REL_N}' (the non-GAAP reconciliation)")
    if q == "Q1 FY25":
        notes.append("the year-ago quarter's operating income carries the $1,000 million acquisition termination fee, as published")
    if q == "Q2 FY26":
        notes.append(f"Semrush in the figures from its close, as published: '{SEMRUSH_Q2}'")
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
             eps_note=f"GAAP diluted EPS ${d['eps'][1][0]:.2f} vs ${d['eps'][1][1]:.2f}",
             shares_note=f"diluted shares {d['shares'][1][0] / 1000:,.1f}M",
             next_print=f"Q{nq} FY{(fy + (1 if qn == 4 else 0)) % 100:02d} print ({NEXT_MONTH[qn]})",
             debt_note=f"debt ${debt / 1000:,.1f}M (the balance sheet's long-term '{d['debt'][0].split(' | ')[0]}' line)")
    if notes:
        p["note"] = "; ".join(notes)
    PRINTS.append(p)

# the Q4 prints' full years (each extends the history from its release until the 10-K)
for q, fy in (("Q4 FY22", 2022), ("Q4 FY23", 2023), ("Q4 FY24", 2024), ("Q4 FY25", 2025)):
    path = R[q]
    g = lambda lab, s=SC: row(path, lab, 4, after="Statements of Income", scale=s)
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
                          tax_note=f"FY{fy % 100:02d} provision for income taxes ${d['tax'][1][2] / 1000:,.1f}M / pre-tax ${d['pre'][1][2] / 1000:,.1f}M",
                          rows=[d[k][0] for k in ("sales", "gp", "op", "pre", "tax", "eps", "sh")])
    # each Q4 release's year equals the 10-K that follows
    assert IS[fy][fy]["rev"] == s and IS[fy][fy]["eps"] == eps and IS[fy][fy]["sh"] == d["sh"][1][2], (fy, "the Q4 release's year differs")
    assert IS[fy][fy]["oi"] == d["op"][1][2] and IS[fy][fy]["pre"] == d["pre"][1][2] and IS[fy][fy]["tax"] == d["tax"][1][2], fy
    assert d["sales"][1][3] == IS[fy][fy - 1]["rev"] and d["eps"][1][3] == IS[fy][fy - 1]["eps"]

# ── guides ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
GUIDES = []
SALES = {q: REL_DATA[q]["sales"] for q in QUARTERS}
ORD = {"first": 1, "second": 2, "third": 3, "fourth": 4}
QNAME = {1: "First", 2: "Second", 3: "Third", 4: "Fourth"}


def billions(s):
    """'~$4.34 billion' or '$19.1 billion to $19.3 billion' (a footnote digit may follow): [low, high] in $ millions."""
    m = re.match(r"^(?:~\$(\d+\.\d+) billion|\$(\d+\.\d+) billion to \$(\d+\.\d+) billion)\d?$", s.strip())
    assert m, s
    if m.group(1):
        v = round(float(m.group(1)) * 1000, 1)
        return [v, v]
    return [round(float(m.group(2)) * 1000, 1), round(float(m.group(3)) * 1000, 1)]


def eps_cell(ln):
    """'Earnings per share2 | GAAP: $10.75 to $11.05 | Non-GAAP: $15.15 to $15.45' or '... | GAAP: ~$2.44 | Non-GAAP: ~$3.30'."""
    m = re.match(r"^Earnings per share\d? \| GAAP: (?:~\$(\d+\.\d+)|\$(\d+\.\d+) to \$(\d+\.\d+)) \| (Non-GAAP: .*)$", ln)
    assert m, ln
    lo, hi = (float(m.group(1)),) * 2 if m.group(1) else (float(m.group(2)), float(m.group(3)))
    return [lo, hi], m.group(4)


def target_tables(q):
    """Every targets table of a release: (kind, fiscal year, quarter or None, heading, revenue row or None, EPS row, line index)."""
    ls = lines(R[q])
    out = []
    for i, ln in enumerate(ls):
        m = re.match(r"^The following (?:updated )?table summarizes Adobe’s (updated )?(first|second|third|fourth)? ?(?:quarter )?"
                     r"(fiscal year (\d{4})|FY(\d{4})) (growth )?targets", ln)
        if not m or m.group(6):
            continue
        fy = int(m.group(4) or m.group(5))
        blk = ls[i + 1:i + 12]
        end = next((j for j, x in enumerate(blk) if x.startswith("The following") or x.startswith("Adobe to ")), len(blk))
        blk = blk[:end]
        rr = next((x for x in blk if x.startswith("Total revenue | ")), None)
        er = next(x for x in blk if x.startswith("Earnings per share"))
        out.append(("quarter" if m.group(2) else "annual", fy, ORD.get(m.group(2)), quote(R[q], ln), rr, er, i))
    return out


def recon(q, label, lo_hi):
    """The reconciliation's 'GAAP diluted net income per share' row under '(Shares in millions) | <label>', checked against the target; and
    the 'GAAP operating margin' row under the label's operating margin table, if any."""
    ls = lines(R[q])
    lab = label.replace(" ", "")
    i0 = next(i for i, ln in enumerate(ls) if ln.startswith("(Shares in millions) | ") and ln.split(" | ")[1].replace(" ", "") == lab)
    ln = next(x for x in ls[i0:i0 + 6] if x.startswith("GAAP diluted net income per share | "))
    vals = [num(c) for c in ln.split(" | ")[1:]]
    assert (vals if len(vals) == 2 else vals * 2) == lo_hi, (q, label, ln, lo_hi)
    note(R[q], ln)
    mrow = None
    for j in range(i0, min(i0 + 25, len(ls) - 2)):
        if ls[j].replace(" ", "") == lab and ls[j + 1] == "Operating margin:" and ls[j + 2].startswith("GAAP operating margin | "):
            mrow = note(R[q], ls[j + 2])
            break
    return ln, mrow


PENDING = {   # the releases' own words on a pending deal the targets leave out (used as published: the pending-deal rule)
    "Q4 FY22": quote(R["Q4 FY22"], "Adobe is providing fiscal year 2023 targets, as well as Q1 targets, which do not reflect the planned "
                                   "acquisition of Figma that is expected to close during 2023."),
    "Q4 FY23": quote(R["Q4 FY23"], "As is customary, these targets do not reflect the planned acquisition of Figma."),
    "Q4 FY25": grab(R["Q4 FY25"], r"These targets factor in expectation for current macroeconomic conditions and do not include any "
                                  r"contributions from Semrush Holdings, Inc\."),
    "Q1 FY26": grab(R["Q1 FY26"], r"These targets factor in expectation for current macroeconomic conditions and do not include contributions "
                                  r"from our pending acquisition of Semrush Holdings, Inc\."),
    "Q2 FY26": grab(R["Q2 FY26"], r"These targets factor in the acquisition of Semrush Holdings, Inc\."),
}
UPDATE_EPS_ONLY = quote(R["Q1 FY23"], "Adobe is providing second quarter targets and updated fiscal year 2023 targets for Digital Media net new "
                                      "ARR and earnings per share.")
FY_REV = {}       # the last full year's revenue for each guided fiscal year, from the Q4 release that first prints it ($ millions)
FY_REV[2022] = (BASE["prints"][-1]["fy_actual"]["revenue_usd_b"] * 1000, "AD97")
for q, fy in (("Q4 FY22", 2023), ("Q4 FY23", 2024), ("Q4 FY24", 2025), ("Q4 FY25", 2026)):
    FY_REV[fy] = (next(p for p in PRINTS if p["quarter"] == q)["fy_actual"]["revenue_usd_b"] * 1000, REL[q][0])
fmt_rng = lambda v: f"${v[0]:,.0f}M" if v[0] == v[1] else f"${v[0]:,.0f}-{v[1]:,.0f}M"
for q in REL:
    sid, acc, pub, day, acc_t, bmo = REL[q]
    tabs = target_tables(q)
    qt = [t for t in tabs if t[0] == "quarter"]
    at = [t for t in tabs if t[0] == "annual"]
    assert len(qt) == 1 and len(at) <= 1, (q, [t[3] for t in tabs])
    kind, gfy, gq, head, rr, er, _i = qt[0]
    nq = f"Q{gq} FY{gfy % 100:02d}"
    qn = int(q[1])
    assert nq == f"Q{qn % 4 + 1} FY{(2000 + int(q[-2:]) + (1 if qn == 4 else 0)) % 100:02d}", (q, nq)
    ya_q = f"Q{gq} FY{(gfy - 1) % 100:02d}"
    lvl = billions(note(R[q], rr).split(" | ", 1)[1])
    qe, qe_ng = eps_cell(note(R[q], er))
    qlabel = f"{QNAME[gq]} Quarter Fiscal {gfy}"
    qe_row, q_margin = recon(q, qlabel, qe)
    prior = SALES[ya_q]
    g = dict(fy=gfy, published=pub, source=sid, doc=f"{q} release", quarter=nq, level_stated=True, level_m=lvl, prior_label=ya_q,
             prior_sales_m=round(prior[1][0] / 1000, 3), prior_source=REL_ID[ya_q], prior_row=prior[0],
             yoy_pct=[r1((x / (prior[1][0] / 1000) - 1) * 100) for x in lvl], quote=rr,
             display=er + (f"; '{q_margin}' (a quarter's margin, display only)" if q_margin else ""))
    notes = []
    if at:
        kind, afy, _q, ahead, arr, aer, _j = at[0]
        assert afy == gfy, (q, afy, gfy)
        ee, ee_ng = eps_cell(note(R[q], aer))
        erow, m_row = recon(q, f"Fiscal Year {afy}", ee)
        g.update(eps_guide=ee, eps_quote=aer, eps_row=erow, eps_non_gaap=ee_ng,
                 eps_guide_note=("GAAP diluted EPS, a point ('~'), as published" if ee[0] == ee[1] else "GAAP diluted EPS, a range, as published"))
        if arr:
            rv = billions(arr.split(" | ", 1)[1])
            base_m, base_src = FY_REV[afy]
            gp = [r1((x / base_m - 1) * 100) for x in rv]
            g.update(rev_guide_pct=gp, rev_quote=arr)
            notes.append(f"FY{afy} revenue {fmt_rng(rv)} is {gp[0]:+.1f}%" + ("" if gp[0] == gp[1] else f" to {gp[1]:+.1f}%")
                         + f" on FY{afy - 1}'s ${base_m / 1000:.3f}B ({base_src}) (the segment bridge only)")
        else:
            assert q == "Q1 FY23", q
            notes.append(f"'{UPDATE_EPS_ONLY}': the FY2023 revenue target of the Q4 FY22 release stands")
        if m_row:
            mv = num(m_row.split(" | ")[1])
            g.update(op_margin_guide_pct=[mv, mv], margin_row=m_row)
            notes.append("the fiscal year's GAAP operating margin from the filed reconciliation of the targets' non-GAAP operating margin, "
                         "a guided step (the ACN rule)")
    if q in PENDING:
        notes.insert(0, f"'{PENDING[q]}': the targets as published (the pending-deal rule)")
    if q == "Q1 FY22":
        notes.append("the Q2 FY22 target factors in the halt of sales in Russia and Belarus, as published")
    if q == "Q1 FY24":     # (the termination of 2023-12-18 is public by this release; the Q4 FY23 guide's own note may not name it)
        notes.append("no fiscal-year target in this release: the Q4 FY23 release's FY2024 targets stand, as published (they predate the "
                     "termination of the Figma merger agreement of 2023-12-18 (AD134) and its $1 billion fee, booked in this quarter; no "
                     "filing revises them until the Q2 FY24 release)")
    g["note"] = "; ".join(notes) if notes else "the quarter's target as published"
    GUIDES.append(g)
for g in GUIDES:
    assert START <= g["published"] <= CUT
EPS_T = [(g["doc"], g["eps_guide"]) for g in GUIDES if g.get("eps_guide")]
assert [e for _, e in EPS_T] == [[9.95, 9.95], [10.75, 11.05], [10.85, 11.15], [11.15, 11.25], [13.45, 13.85], [11.8, 12.0], [15.8, 16.1],
                                 [15.8, 16.1], [16.3, 16.5], [16.53, 16.58], [17.9, 18.1], [17.9, 18.0], [18.12, 18.17]], EPS_T
MARGIN_T = [(g["doc"], g["op_margin_guide_pct"]) for g in GUIDES if g.get("op_margin_guide_pct")]

POLICY = ("From the Q4 FY22 release (2022-12-16) Adobe's targets are ranges: the next quarter's total revenue (a dollar range, BASE against "
          "the year-ago quarter) and, in the Q4 releases and the mid-year updates, the fiscal year's GAAP EPS (the range's midpoint), revenue "
          "(the segment bridge only) and, from the Q4 FY24 release, the fiscal year's GAAP operating margin in the filed reconciliation of the "
          "non-GAAP operating margin target (a guided step); targets that leave out a pending acquisition (Figma, then Semrush) are used as "
          "published, and a fiscal-year target given before a later one-off (the Figma termination fee) stands until a filing revises it.")

# ── assemble: the base sheet unchanged, the new facts appended ───────────────────────────────────────────────────────────────────────
for sid in SRC:
    SRC[sid].setdefault("supports", "")
for fy in TENK:
    SRC[KID[fy]]["supports"] = (f"the fiscal {fy} history vintage (statements {fy - 2}-{fy}; Item 6 reserved), segments, the Item 1, "
                                "competition, listing, dividend, cloud and theme sentences, the one-off tests (the reconciliation of the "
                                "provision for income taxes)" + ("; GENAI company-acknowledged (the competition risk factor)" if fy >= 2023 else ""))
for q, (sid, *_r) in REL.items():
    SRC[sid]["supports"] = (f"the {q} statement of income and balance sheet; the next quarter's targets"
                            + ("; the fiscal year's targets" if any(g["source"] == sid and g.get("eps_guide") for g in GUIDES) else ""))
F = copy.deepcopy(BASE)
F["_doc"] = BASE["_doc"] + (" Extended to 2026 by retro/generators/adbe/gen_adbe_2226.py (retro/README.md, 'ADBE 2022-2026'; a full-data "
                            "batch: www.sec.gov and data.sec.gov served a generic client name on 2026-12-02); every earlier fact unchanged.")
F["sources"].update(SRC)
F["fiscal_calendar"]["fy_ends"] = FY_ENDS
F["fiscal_calendar"]["fy_end_sources"] = FY_END_SRC
F["history_vintages"] += V
F["prints"] += PRINTS
F["guides"] += GUIDES
F["events"] = BASE["events"] + GENAI_EVENTS
# FY2021's test from its Q4 release (the base sheet) is kept as it was (its 10-K reading, asserted under half above, adds nothing)
F["one_off_tests"].update({str(k): v for k, v in sorted(ONE_OFF.items()) if k != 2021})
F["guidance_policy_2022"] = POLICY
for k in ("listing", "price_basis", "splits", "rule_t", "dividends", "distributions", "ticker", "guidance_policy",
          "guidance_policy_2014", "guidance_policy_2018", "company_names"):
    assert F.get(k) == BASE0.get(k), k
assert BASE0["events"] == []
for k in ("history_vintages", "prints", "guides"):
    assert F[k][:len(BASE0[k])] == BASE0[k], k
assert all(F["sources"][k] == v for k, v in BASE0["sources"].items())
assert all(F["one_off_tests"][k] == v for k, v in BASE0["one_off_tests"].items())
assert all(F["fiscal_calendar"]["fy_ends"][k] == v for k, v in BASE0["fiscal_calendar"]["fy_ends"].items())
assert {k: v for k, v in F["fiscal_calendar"].items() if k not in ("fy_ends", "fy_end_sources")} == \
       {k: v for k, v in BASE0["fiscal_calendar"].items() if k not in ("fy_ends", "fy_end_sources")}
assert all(x["published"] >= START for k in ("history_vintages", "prints", "guides") for x in F[k][len(BASE0[k]):])
out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(DIR, "checklist_adbe_2226.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        same = fh.read() == out
    print("fact sheet matches" if same else "fact sheet DIFFERS")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
print(f"wrote {OUT}: +{len(V)} vintages, +{len(PRINTS)} prints, +{len(GUIDES)} guides, +{len(SRC)} sources, +{len(GENAI_EVENTS)} events; "
      f"checklist {sum(map(len, CHECKLIST.values()))} strings")
for p in PRINTS:
    print(p["quarter"], p["published"], p["sales_pct"], p["deferred_pct"], p["gross_margin_bp"], p["opex_gap_pp"], p["op_margin_bp"],
          p["eps_q"], p.get("fy_actual", {}).get("eps_normalized"))
for v in V:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["prev_fy_op_margin"], v["diluted_shares_m"])
for g in GUIDES:
    print(g["published"], g["doc"], g.get("quarter"), g.get("level_m"), g.get("yoy_pct"), g.get("eps_guide"), g.get("rev_guide_pct"),
          g.get("op_margin_guide_pct"))
for y, o in sorted(ONE_OFF.items()):
    print(y, o["share_of_net_income_without_pct"], o["source"])
