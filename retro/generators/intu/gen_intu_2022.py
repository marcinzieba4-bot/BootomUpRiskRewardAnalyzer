#!/usr/bin/env python3
"""
Extend retro/facts/INTU.json with 2022-2026 (the facts public from 2022-01-01 to 2026-12-18) from Intuit Inc.'s own filings (CIK 896878).

The 2008-2021 sheet (gen_intu.py, gen_intu_2010.py, gen_intu_2014.py, gen_intu_2018.py) is the base: every earlier source, vintage, print, guide,
dividend, split, one-off test, printed price and the rule-T block are asserted unchanged, and this script only appends. As in those scripts, every
raw figure is read from its labelled row of its own filing (the row string is kept in the fact and written to the verbatim checklist), every rate,
margin and gap is computed here, never typed, every identity a statement carries is asserted, and every quoted sentence is asserted word for word
in its own filing. Only filings accepted by 2026-12-18 are read. The downloads (keep them outside the repo, e.g. in the session scratchpad):

    python3 retro/tools/edgar.py index 896878 DIR
    python3 retro/tools/edgar.py fetch 896878 DIR --from 2006-06-01 --to 2026-12-19 --forms 8-K 8-K/A 10-K 10-K/A 10-Q
    python3 retro/tools/edgar.py fetch 896878 DIR --from 1997-01-01 --to 2006-06-01 --forms 10-K 10-K405 10-K/A
    for g in gen_intu gen_intu_2010 gen_intu_2014 gen_intu_2018; do python3 -I retro/generators/intu/$g.py DIR; done    # the base, in this order
    python3 -I retro/generators/intu/gen_intu_2022.py DIR          # appends to retro/facts/INTU.json; DIR/checklist_intu_2022.json
    python3 -I retro/generators/intu/gen_intu_2022.py DIR --check  # compares with the committed sheet instead of writing it
    python3 -I retro/tools/verbatim.py DIR/checklist_intu_2022.json

Run with python3 -I: the filings are untrusted input and are only read as text.
"""
import copy
import datetime as dt
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "retro", "facts", "INTU.json")
DIR = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST = {}
EDGAR = "https://www.sec.gov/Archives/edgar/data/896878/"
CUT = "2026-12-18"
DOC_ADD = " Extended to 2026-12-18 by retro/generators/intu/gen_intu_2022.py, which appends and changes no earlier fact."
PRICE_ADD = "; and for every close to 2026-12-18 (no split)"

with open(OUT, encoding="utf-8") as fh:
    BASE = json.load(fh)
if CHECK or len(BASE["sources"]) > 98:      # the sheet already holds this range: the base is its 2008-2021 part
    BASE["sources"] = {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= 98}
    for k in ("history_vintages", "prints", "guides", "dividends", "events"):
        BASE[k] = [x for x in BASE[k] if x["published"] < "2022-01-01"]
    BASE["one_off_tests"] = {y: v for y, v in BASE["one_off_tests"].items() if int(y) <= 2021}
    pp = BASE["printed_prices"]
    pp["closes"] = [c for c in pp["closes"] if int(c["source"][2:]) <= 98]
    BASE["_doc"] = BASE["_doc"].split(DOC_ADD)[0]
    BASE["price_basis"] = BASE["price_basis"].split(PRICE_ADD)[0]
BASE0 = copy.deepcopy(BASE)
assert len(BASE["sources"]) == 98 and [len(BASE[k]) for k in ("history_vintages", "prints", "guides", "dividends", "events")] == [15, 58, 67, 42, 0]


def note(path, s):
    CHECKLIST.setdefault(path, [])
    if s not in CHECKLIST[path]:
        CHECKLIST[path].append(s)
    return s


def doc(acc, kind, pattern):
    hits = glob.glob(os.path.join(DIR, kind, acc, pattern))
    assert len(hits) == 1, (acc, pattern, hits)
    return hits[0]


_T = {}


def text(path):
    if path not in _T:
        with open(path, encoding="utf-8", errors="replace") as fh:
            raw = fh.read()
        _T[path] = (raw.split("\n"), re.sub(r"\s+", " ", raw))
    return _T[path][1]


def lines(path):
    text(path)
    return _T[path][0]


def quote(path, s):
    assert re.sub(r"\s+", " ", s) in text(path), (path, s[:110])
    return note(path, s)


def num(cell):
    c = cell.strip().replace("$", "").replace(",", "").strip()
    if c in ("—", "-", "--", "---"):
        return 0.0
    neg = c.startswith("(")
    c = c.strip("()").strip()
    return -float(c) if neg else float(c)


def nums(ln):
    out = []
    for c in ln.split(" | ")[1:]:
        try:
            out.append(num(c))
        except ValueError:
            pass
    return out


def label(ln):
    return re.sub(r" \[\w\]$", "", ln.split(" | ")[0].strip().rstrip(". ").strip())


def row(path, labels, n, start=0, end=None):
    """The first row in lines[start:end] whose label is one of `labels` (or matches it, a compiled regex) with at least n numeric cells."""
    labels = (labels,) if isinstance(labels, str) else labels
    hit = labels.fullmatch if hasattr(labels, "fullmatch") else (lambda s: s in labels)
    for ln in lines(path)[start:end]:
        if " | " in ln and hit(label(ln)):
            v = nums(ln)
            if len(v) >= n:
                note(path, ln)
                return ln, v[:n]
    raise AssertionError((path, labels, start, end))


def maybe(path, labels, n, start, end):
    try:
        return row(path, labels, n, start, end)
    except AssertionError:
        return None, [0.0] * n


r1 = lambda x: round(x + 0.0, 1)
r2 = lambda x: round(x + 0.0, 2)
pct = lambda a, b: (b / a - 1) * 100
M = lambda k: f"${k / 1000:,.1f}M" if k >= 0 else f"$({-k / 1000:,.1f})M"       # $ thousands
E = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"

# ── sources ─────────────────────────────────────────────────────────────────────────────────
TENK = {  # fiscal year: (id, accession, published, filed text)
    2022: ("IN99", "0000896878-22-000028", "2022-09-06",
           "accepted 2022-09-02 17:09 ET (after the close); public before the open of 2022-09-06, the next trading day (Labor Day between)"),
    2023: ("IN100", "0000896878-23-000034", "2023-09-05",
           "accepted 2023-09-01 16:08 ET (after the close); public before the open of 2023-09-05, the next trading day (Labor Day between)"),
    2024: ("IN101", "0000896878-24-000039", "2024-09-05", "accepted 2024-09-04 18:26 ET (after the close); public before the open of 2024-09-05"),
    2025: ("IN102", "0000896878-25-000035", "2025-09-04", "accepted 2025-09-03 16:16 ET (after the close); public before the open of 2025-09-04"),
    2026: ("IN103", "0000896878-26-000037", "2026-09-10", "accepted 2026-09-09 16:12 ET (after the close); public before the open of 2026-09-10"),
}
RCST = {  # an 8-K that recasts a 10-K's segments (Item 8.01): fiscal year: (id, accession, published, filed text, 8-K day)
    2025: ("IN104", "0000896878-25-000050", "2025-11-21", "accepted 2025-11-20 16:19 ET (after the close); public before the open of 2025-11-21", "2025-11-20"),
    2026: ("IN105", "0000896878-26-000047", "2026-11-20", "accepted 2026-11-19 16:46 ET (after the close); public before the open of 2026-11-20", "2026-11-19"),
}
REL = {  # quarter: (id, accession, published, release day, acceptance in ET)
    "Q2 FY22": ("IN106", "0000896878-22-000007", "2022-02-25", "February 24", "2022-02-24 16:01"),
    "Q3 FY22": ("IN107", "0000896878-22-000019", "2022-05-25", "May 24", "2022-05-24 16:01"),
    "Q4 FY22": ("IN108", "0000896878-22-000025", "2022-08-24", "August 23", "2022-08-23 16:06"),
    "Q1 FY23": ("IN109", "0000896878-22-000035", "2022-11-30", "November 29", "2022-11-29 16:01"),
    "Q2 FY23": ("IN110", "0000896878-23-000009", "2023-02-24", "February 23", "2023-02-23 16:04"),
    "Q3 FY23": ("IN111", "0000896878-23-000019", "2023-05-24", "May 23", "2023-05-23 16:01"),
    "Q4 FY23": ("IN112", "0000896878-23-000031", "2023-08-25", "August 24", "2023-08-24 16:02"),
    "Q1 FY24": ("IN113", "0000896878-23-000039", "2023-11-29", "November 28", "2023-11-28 16:05"),
    "Q2 FY24": ("IN114", "0000896878-24-000009", "2024-02-23", "February 22", "2024-02-22 16:03"),
    "Q3 FY24": ("IN115", "0000896878-24-000024", "2024-05-24", "May 23", "2024-05-23 16:01"),
    "Q4 FY24": ("IN116", "0000896878-24-000035", "2024-08-23", "August 22", "2024-08-22 16:01"),
    "Q1 FY25": ("IN117", "0000896878-24-000051", "2024-11-22", "November 21", "2024-11-21 16:07"),
    "Q2 FY25": ("IN118", "0000896878-25-000013", "2025-02-26", "February 25", "2025-02-25 16:01"),
    "Q3 FY25": ("IN119", "0000896878-25-000020", "2025-05-23", "May 22", "2025-05-22 16:02"),
    "Q4 FY25": ("IN120", "0000896878-25-000031", "2025-08-22", "August 21", "2025-08-21 16:02"),
    "Q1 FY26": ("IN121", "0000896878-25-000046", "2025-11-21", "November 20", "2025-11-20 16:01"),
    "Q2 FY26": ("IN122", "0000896878-26-000012", "2026-02-27", "February 26", "2026-02-26 16:02"),
    "Q3 FY26": ("IN123", "0000896878-26-000024", "2026-05-21", "May 20", "2026-05-20 16:05"),
    "Q4 FY26": ("IN124", "0000896878-26-000029", "2026-08-26", "August 25", "2026-08-25 16:02"),
    "Q1 FY27": ("IN125", "0000896878-26-000043", "2026-11-20", "November 19", "2026-11-19 16:08"),
}
UPD = {  # an 8-K between two earnings releases that gives ranges: (id, accession, published, acceptance in ET, title)
    "2022-02-14": ("IN126", "0000896878-22-000005", "2022-02-15", "2022-02-14 16:08",
                   "Intuit 8-K (Items 2.02, 9.01), 2022-02-14: the second quarter's revenue range lowered for a slower forming tax season, the year's "
                   "revenue range repeated"),
    "2022-11-01": ("IN127", "0000896878-22-000030", "2022-11-02", "2022-11-01 16:09",
                   "Intuit 8-K (Items 2.02, 9.01), 2022-11-01: the fiscal 2023 operating income and earnings per share ranges repeated"),
}
BASE_REL = {"Q1 FY21": ("IN88", "0000896878-20-000221"), "Q2 FY21": ("IN89", "0000896878-21-000057"), "Q3 FY21": ("IN90", "0000896878-21-000114"),
            "Q4 FY21": ("IN91", "0000896878-21-000205"), "Q1 FY22": ("IN92", "0000896878-21-000258")}
SRC = {}
for fy, (sid, acc, pub, filed) in TENK.items():
    SRC[sid] = dict(published=pub, filed=filed, title=f"Intuit Inc. 10-K for fiscal {fy}", url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt",
                    supports=f"the fiscal {fy} history vintage (statements {fy - 2}-{fy}; no five-year summary), segments")
for fy, (sid, acc, pub, filed, day) in RCST.items():
    SRC[sid] = dict(published=pub, filed=filed, title=f"Intuit 8-K (Items 8.01, 9.01), {day}: the fiscal {fy} 10-K's segments recast (exhibit 99.01)",
                    url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt", supports=f"fiscal {fy} revenue by the segments in use from August 1, {fy}; no consolidated figure changes")
for q, (sid, acc, pub, day, acc_t) in REL.items():
    SRC[sid] = dict(published=pub, filed=f"accepted {acc_t} ET (after the close); public before the open of {pub}",
                    title=f"Intuit {q} earnings release (8-K exhibit 99.01)", url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt",
                    supports=f"the {q} statement of operations, balance sheet and the guidance table")
for d, (sid, acc, pub, acc_t, title) in UPD.items():
    SRC[sid] = dict(published=pub, filed=f"accepted {acc_t} ET (after the close); public before the open of {pub}", title=title,
                    url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt", supports="its revenue range" if d == "2022-02-14" else "the ranges of its guidance table")
assert all(s["published"] <= CUT for s in SRC.values()) and not set(SRC) & set(BASE["sources"])
assert sorted(int(k[2:]) for k in SRC) == list(range(99, 128))
K = {fy: doc(v[1], "tenk", "10-K__*.rows.txt") for fy, v in TENK.items()}
C = {fy: doc(v[1], "eightk", "EX-99.01*.rows.txt") for fy, v in RCST.items()}
KID = {fy: v[0] for fy, v in TENK.items()}
R = {q: doc(v[1], "eightk", "EX-99.01*.rows.txt") for q, v in {**REL, **BASE_REL}.items()}
U = {d: doc(v[1], "eightk", "EX-99.01*.rows.txt") for d, v in UPD.items()}
RID = {q: v[0] for q, v in {**REL, **BASE_REL}.items()}
with open(os.path.join(DIR, "allrows.json"), encoding="utf-8") as fh:      # each acceptance time against EDGAR's index (UTC)
    IDX = {r[3]: r for r in json.load(fh)}
for acc, et in [(v[1], v[4]) for v in REL.values()] + [(v[1], v[3]) for v in UPD.values()] + \
               [(v[1], v[3][9:25]) for v in [*TENK.values(), *RCST.values()]]:
    u, d0 = dt.datetime.fromisoformat(IDX[acc][1][:16]), dt.datetime.fromisoformat(et)
    h = (u - d0).total_seconds() / 3600
    mar = dt.date(d0.year, 3, 8) + dt.timedelta(days=(6 - dt.date(d0.year, 3, 8).weekday()) % 7)       # US summer time: second Sunday of
    nov = dt.date(d0.year, 11, 1) + dt.timedelta(days=(6 - dt.date(d0.year, 11, 1).weekday()) % 7)     # March to the first of November
    assert h == (4 if mar <= d0.date() < nov else 5), (acc, u, et)
    assert et[11:] >= "16:00", (acc, "accepted before the close")

# ── the statements of operations ($ millions in every filing of the range; the sheet keeps $ thousands) ────────────────────────────────
KEYS = {   # the two lines of cost change their split between products and services in fiscal 2024; their sum does not
    "rev": ("Total net revenue",), "c1": ("Cost of product revenue", "Cost of product and other revenue"),
    "c2": ("Cost of service and other revenue", "Cost of service revenue"), "c4": ("Amortization of acquired technology",),
    "ms": ("Selling and marketing",), "rd": ("Research and development",), "ga": ("General and administrative",),
    "tc": ("Total costs and expenses",), "op": re.compile(r"Operating (income|loss|income \(loss\))"),
}


def statement(path, n, start, end):
    d = {k: row(path, labs, n, start, end) for k, labs in KEYS.items()}
    other = [maybe(path, labs, n, start, end) for labs in (("Amortization of other acquired intangible assets",), ("Restructuring",))]
    assert not any("impairment" in x for x in lines(path)[start:end]), path
    out = []
    for j in range(n):
        g = lambda k: d[k][1][j]
        assert abs(g("rev") - g("tc") - g("op")) < 1.5, (path, j, "operating income")
        lines_ = sum(g(k) for k in ("c1", "c2", "c4", "ms", "rd", "ga")) + sum(v[j] for _, v in other)
        assert abs(lines_ - g("tc")) < 3.5, (path, j, "the cost lines", lines_, g("tc"))      # rounding of eight lines
        out.append(dict(revenue_k=g("rev") * 1000, cost_of_revenue_k=(g("c1") + g("c2") + g("c4")) * 1000, ms_k=g("ms") * 1000,
                        rd_k=g("rd") * 1000, ga_k=g("ga") * 1000, op_income_k=g("op") * 1000))
    return out, [v[0] for v in d.values()] + [s for s, v in other if s]


OPEX = ("ms_k", "rd_k", "ga_k")
PRE = re.compile(r"(Income|Loss|Income \(loss\)) before income taxes")
TOT = re.compile(r"Diluted net (income|loss|income \(loss\)) per share")
SHR = "Shares used in diluted per share calculations"
TAX = ("Income tax provision", "Income tax provision (benefit)", "Income tax (benefit) provision")


def st_lines(path):
    L = lines(path)
    for i, ln in enumerate(L):
        if ln.strip().endswith("CONSOLIDATED STATEMENTS OF OPERATIONS") and any(x.strip().startswith("Net revenue") for x in L[i:i + 6]):
            return i, next(k for k in range(i, i + 60) if L[k].startswith("See accompanying notes"))
    raise AssertionError(path)


IS, SHARES, FIVE = {}, {}, {}
old = BASE["history_vintages"][-1]
for fy in TENK:
    path = K[fy]
    i, j = st_lines(path)
    assert any(ln.endswith(f"{fy} | {fy - 1} | {fy - 2}") for ln in lines(path)[i:i + 4]), fy
    assert not any("discontinued" in x for x in lines(path)[i:j]), fy
    out, rows = statement(path, 3, i, j)
    IS[fy] = {fy - k: out[k] for k in range(3)}
    sh = row(path, SHR, 3, i, j)
    SHARES[fy] = (sh[0], {fy - k: sh[1][k] for k in range(3)})
    quote(path, "ITEM 6 - [RESERVED]")      # no five-year summary: the three years of the statements (the ACN rule for a 10-K without it)
    ep, rv = row(path, TOT, 3, i, j), row(path, "Total net revenue", 3, i, j)
    FIVE[fy] = {fy - k: dict(eps=ep[1][k], eps_total=ep[1][k], revenue_k=rv[1][k] * 1000) for k in range(3)}
    FIVE[fy]["rows"] = [rv[0], ep[0]]
    before = {int(y): (e, r) for (y, e), r in zip(old["eps_normalized"].items(), old["revenue_usd_b"].values())} if fy == 2022 else \
             {y: (FIVE[fy - 1][y]["eps"], FIVE[fy - 1][y]["revenue_k"] / 1e6) for y in FIVE[fy - 1] if y != "rows"}
    for y in (fy - 1, fy - 2):              # no 10-K of the range restates a year
        assert (FIVE[fy][y]["eps"], FIVE[fy][y]["revenue_k"] / 1e6) == before[y], (fy, y)
        if fy > 2022:                       # gross profit too, although the FY2024 10-K moves items between the two cost lines
            assert IS[fy][y] == IS[fy - 1][y], (fy, y)
for fy in RCST:                             # the recast changes no consolidated figure
    i, j = st_lines(C[fy])
    out, _ = statement(C[fy], 3, i, j)
    assert {fy - k: out[k] for k in range(3)} == IS[fy] and row(C[fy], TOT, 3, i, j)[0] == FIVE[fy]["rows"][1], fy

# ── the one-off tests (the AAPL FY2002 test and its mirror) on each new year, from its own Q4 release's non-GAAP reconciliation ───────
ONE_OFF = {}
CHARGES = [("restructuring", ("Restructuring",)), ("professional fees for business combinations", ("Professional fees for business combinations",)),
           ("loss on disposal of a business", ("Loss on disposal of a business", "Net (gain) loss on disposal of a business"))]
SETTLE = quote(R["Q4 FY22"], "Fiscal year 2022 full-year results include a $141 million one-time charge related to the company’s settlement with the attorneys "
                             "general of the 50 states and the District of Columbia, entered into on May 4, 2022.")
for fy in TENK:
    path, rp = K[fy], R[f"Q4 FY{fy % 100}"]
    i, j = st_lines(path)
    pre, net = row(path, PRE, 3, i, j), row(path, "Net income", 3, i, j)
    b0 = next(k for k, ln in enumerate(lines(rp)) if ln.strip() == f"Fiscal {fy}")
    assert lines(rp)[b0 + 1].strip().endswith("Full Year")
    n0 = next(k for k in range(b0, b0 + 30) if lines(rp)[k].startswith("GAAP net income"))
    n1 = next(k for k in range(n0, n0 + 20) if lines(rp)[k].startswith("Non-GAAP net income"))
    items = [(nm,) + maybe(rp, labs, 5, n0, n1) for nm, labs in CHARGES]
    ch = {nm: v[4] * 1000 for nm, s, v in items if s and v[4]}
    inv = row(rp, "Net (gain) loss on debt securities and other investments", 5, n0, n1)
    gains = {}
    if inv[1][4]:
        (gains if inv[1][4] < 0 else ch)[("gains" if inv[1][4] < 0 else "losses") + " on debt securities and other investments"] = abs(inv[1][4]) * 1000
    if fy == 2022:
        ch["settlement with the state attorneys general"] = 141000.0
    c, g_, p, n = sum(ch.values()), sum(gains.values()), pre[1][0] * 1000, net[1][0] * 1000
    assert n > 0 and 0 <= c < 0.25 * (p + c) and g_ < 0.25 * (p - g_), (fy, "a year near the one-off tests: decide it before building", ch, gains)
    ONE_OFF[str(fy)] = dict(source=KID[fy], items_source=RID[f"Q4 FY{fy % 100}"], charges_k=ch, gains_k=gains, pretax_k=p, net_income_continuing_k=n,
                            pretax_without_k=p + c - g_, rows=[s for nm, s, v in items if s and v[4]] + ([SETTLE] if fy == 2022 else []) +
                            [x for x in (inv[0], pre[0], net[0])], kept=True, verdict="kept", share_of_pretax_without_pct=r1((c - g_) / (p + c - g_) * 100))

# ── vintages ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
OPEN = {2022: "Intuit helps consumers and small businesses prosper by delivering financial management, compliance, and marketing products and services.",
        2023: "Intuit helps consumers and small businesses prosper by delivering financial management, compliance, and marketing products and services.",
        2024: "Our platform helps consumers and small and mid-market businesses prosper by delivering financial management, compliance, and marketing products and services.",
        2025: "Intuit is a global financial technology platform with a mission to power prosperity around the world.",
        2026: "Intuit is a global financial technology platform with a mission to power prosperity around the world."}
COMP = {**{fy: "We face intense competition in all of our businesses in all aspects across all markets for our products and services" for fy in (2022, 2023, 2024)},
        **{fy: "We face intense competition in all aspects of our businesses across all of our offerings." for fy in (2025, 2026)}}
RIVALS = {2022: "Our current global competitors include Blucora (TaxAct), Block, H&R Block, The Sage Group, Microsoft (Dynamics), Oracle (NetSuite) and Xero.",
          2023: "business software providers, such as those that provide accounting, business management and financial software",
          2024: "business software providers, such as those that provide accounting, business management and financial software",
          2025: "business software providers, including industry-specific vertical software providers and embedded software providers",
          2026: "tax and accounting practice management software providers"}
BLOCK = {2022: "government entities that offer publicly funded electronic tax preparation and filing services with no fees to individual taxpayers",
         2023: "private and publicly-funded tax preparation and filing service providers", 2024: "private and publicly-funded tax preparation and filing service providers",
         2025: "private and publicly-funded tax preparation and filing service providers, including embedded software providers",
         2026: "private and publicly funded tax preparation and filing service providers"}
SEASON = {2022: "Our tax business is highly seasonal and our quarterly results fluctuate significantly.",
          **{fy: "Our tax offerings have significant seasonal patterns." for fy in (2023, 2024, 2025, 2026)}}
OFFSH = {2022: "We outsource to several firms domestically and internationally.",
         **{fy: "We augment the services we provide with outsourced partnerships domestically and internationally." for fy in (2023, 2024, 2025, 2026)}}
LISTING = "Intuit’s common stock is quoted on the Nasdaq Global Select Market under the symbol “INTU.”"
DIVA = {2022: 3.12, 2023: 3.60, 2024: 4.16, 2025: 4.80, 2026: 5.52}
DIVQ = {fy: f"In August {fy}, our Board of Directors declared a quarterly cash dividend of ${v / 4:.2f} per share of outstanding common stock" for fy, v in DIVA.items()}
CLOUD = {   # the company's own cloud words (text only)
    2022: "We completed the transition of our systems, networks and databases used to operate these online offerings to public cloud providers, such as Amazon Web "
          "Services and Google Cloud Platform.",
    2023: "We completed the transition of our systems, networks, and databases used to operate these online offerings to public cloud providers, such as Amazon Web "
          "Services and Google Cloud Platform.",
    2024: "We use public cloud providers, such as Amazon Web Services and Google Cloud Platform for most of our systems, networks, and databases used to operate these "
          "online offerings.",
    **{fy: "We use public cloud providers, such as Amazon Web Services and Google Cloud Platform, for most of our systems, networks, and databases used to operate "
           "these online offerings." for fy in (2025, 2026)}}
RETAIL = "Because many customers shop across multiple channels, we continue to coordinate our online, offline, and retail presence and promotions"
PAY = {2022: "software companies and banks that provide payments services, including merchant processing, checking, savings, loans, point of sale devices and lending",
       2023: "software companies and banks that provide payments services, including merchant payment processing, checking, bill pay, savings, loans, point of sale "
             "devices and small business financing",
       2024: "companies and banks that provide payments services, including merchant payment processing, checking, bill pay, savings, loans, point of sale devices, and "
             "small business financing",
       2025: "companies and banks that provide money services, including merchant payment processing, bill pay, checking and savings accounts, financing and point of "
             "sale devices",
       2026: "companies and banks that provide money services"}
OWN_CRYPTO = {2022: "We are accelerating the application of AI and investing in decentralized technologies such as blockchain and cryptocurrency, with a goal to "
                    "revolutionize the customer experience and help customers put more money in their pockets faster.",
              2023: "We are also investing in other emerging technologies, such as decentralized technologies, with a goal to revolutionize the customer experience and "
                    "help customers put more money in their pockets faster."}
CLIMATE = "Climate change may have an impact on our business."
AI_OWN = {2022: "Artificial intelligence (AI) is transforming multiple industries, including financial technology."}
DEPLOY = "successfully use and deploy new technologies such as AI that may reduce customer demand for our products or services"
AI_RIVAL = {   # GENAI joins the watch list from the first 10-K that names it as a competitive risk (the MSFT, CRM and ADBE rule): (sentence, Intuit's own AI)
    2023: ("Our competitors may introduce superior products and services, " + DEPLOY,
           "Our investment in AI, and generative AI in particular, provides a foundation for us to innovate at scale and with speed to build new customer experiences."),
    2024: ("Our competitors may introduce superior products and services, " + DEPLOY,
           "Additionally, our investment in AI, GenAI, data, and world-class developer tools in particular, provides a foundation for us to accelerate productivity, "
           "innovate at scale, and move with speed to deliver benefits to our customers."),
    2025: ("Our competitors may introduce superior products and services, " + DEPLOY,
           "Our innovation has been possible with the investments in our proprietary Generative AI Operating System (GenOS), which have enabled us to fuel innovation with "
           "unparalleled speed for our customers."),
    2026: ("Advances in new and evolving technologies, including AI, may further accelerate these changes by lowering barriers to entry and enabling existing competitors, "
           "new entrants, and providers of general-purpose AI technologies to develop features, products, and services, including as add-ons to existing offerings, that "
           "address the same customer needs our offerings are designed to solve.",
           "Our innovation has been made possible by our investments in our proprietary Generative AI Operating System (GenOS).")}
AI_SHORT = {**{fy: "rivals may deploy AI that reduces demand for its products" for fy in (2023, 2024, 2025)},
            2026: "AI lowers barriers to entry, and general-purpose AI providers may meet the same customer needs"}
NO_WORDS = {"STREAMING": r"streaming|cord-cutting|pay-tv|cable network", "EV": r"electric vehicle|battery-electric|automotive",
            "ENERGY_TRANSITION": r"greenhouse|fossil|decarboni|carbon|paris agreement|coal\b|refining",
            "CRYPTO": r"crypto|bitcoin|blockchain|virtual currenc|digital currenc|digital asset|decentralized|stablecoin",
            "GLP1": r"glp-1|obesity|semaglutide|weight.loss|medical device"}
LINE = {2022: "financial management, payroll, payments, marketing, tax and personal finance platforms (QuickBooks, Mailchimp, TurboTax, Credit Karma, Mint, Lacerte)",
        2023: "financial management, payroll, payments, marketing, tax and personal finance platforms (QuickBooks, Mailchimp, TurboTax, Credit Karma, Mint, Lacerte)",
        2024: "financial management, payroll, payments, marketing, tax and personal finance platforms (QuickBooks, Mailchimp, TurboTax, Credit Karma, Lacerte)",
        2025: "financial management, payroll, payments, marketing, tax and personal finance platforms (QuickBooks, Mailchimp, TurboTax, Credit Karma, Lacerte)",
        2026: "financial management, payroll, payments, marketing, tax and personal finance platforms (QuickBooks, Mailchimp, TurboTax, Credit Karma, Lacerte)"}
for fy in TENK:
    for s in (OPEN[fy], COMP[fy], RIVALS[fy], BLOCK[fy], SEASON[fy], OFFSH[fy], LISTING, DIVQ[fy], RETAIL, CLOUD[fy], PAY[fy], CLIMATE):
        quote(K[fy], s)
    t = text(K[fy]).lower()
    assert t.count("cyclical") == 0, fy
    for name in re.findall(r"\w+", LINE[fy].split("(")[1].rstrip(")")):
        assert name.lower() in t, (fy, name)
    for th, rx in NO_WORDS.items():    # the themes live in the range: no 10-K of it holds one of these words, but for its own decentralized technology
        hit = re.findall(rx, t)
        assert (fy in OWN_CRYPTO if hit else fy not in OWN_CRYPTO) if th == "CRYPTO" else not hit, (fy, th, hit)
    if fy in OWN_CRYPTO:
        quote(K[fy], OWN_CRYPTO[fy])
    if fy in AI_OWN:                   # before the FY2023 10-K: AI in the industry and in Intuit's own offerings, no rival's AI, no word on generative AI
        quote(K[fy], AI_OWN[fy])
        assert "generative" not in t and DEPLOY.lower() not in t
    if fy in AI_RIVAL:
        for s in AI_RIVAL[fy]:
            quote(K[fy], s)
SEG4 = ["Consumer", "Credit Karma"]
SEG = {2022: ["Small Business & Self-Employed", *SEG4, "ProConnect"], 2023: ["Small Business & Self-Employed", *SEG4, "ProTax"],
       2024: ["Small Business & Self-Employed", *SEG4, "ProTax"], 2025: ["Global Business Solutions", *SEG4, "ProTax"],
       2026: ["Global Business Solutions", "Consumer"]}
SEGR = {2025: ["Global Business Solutions", "Consumer"], 2026: ["Global Business Solutions", "Consumer", "Mailchimp"]}


def segments(fy, path, names):
    """Each segment's 'Total segment revenue' row in the segment discussion of the 10-K (or of the 8-K that recasts it), this year and the year before."""
    L = lines(path)
    s0 = max(k for k, ln in enumerate(L) if ln.strip() == "Segment Results")
    at = [k for k in range(s0, s0 + 160) if L[k].startswith("Total segment revenue | ")]
    assert len(at) == len(names), (fy, at)
    out, rows, tot, last = [], [], [0, 0], s0
    for n, k in zip(names, at):
        assert any(x.strip() == n for x in L[last:k]), (fy, n)
        note(path, L[k])
        v = [num(c) for c in L[k].split(" | ")[1:3]]
        tot = [tot[0] + v[0], tot[1] + v[1]]
        out.append([n, round(v[0] / 1e3, 4), r1(pct(v[1], v[0]))])
        rows.append(f"{n}: {L[k]}")
        last = k
    assert abs(tot[0] * 1000 - IS[fy][fy]["revenue_k"]) <= 3000 and abs(tot[1] * 1000 - IS[fy][fy - 1]["revenue_k"]) <= 3000, (fy, tot)
    return sorted(out, key=lambda x: -x[1]), rows


V, STATE, EVENTS = [], {}, []
for fy in TENK:
    path = K[fy]
    years = list(range(fy - 9, fy + 1))
    eps, es, ep, tot, rev, rs, sh, ss = {}, {}, {}, {}, {}, {}, {}, {}
    prev = V[-1] if V else old
    for y in years:                   # a year from this 10-K's statements, else as the vintage before had it
        ys = str(y)
        if y in FIVE[fy]:
            eps[ys], es[ys], ep[ys], tot[ys] = FIVE[fy][y]["eps"], KID[fy], TENK[fy][2], FIVE[fy][y]["eps_total"]
            rev[ys], rs[ys] = round(FIVE[fy][y]["revenue_k"] / 1e6, 6), KID[fy]
            sh[ys], ss[ys] = SHARES[fy][1][y], KID[fy]
        else:
            eps[ys], es[ys], ep[ys], tot[ys] = (prev[k][ys] for k in ("eps_normalized", "eps_sources", "eps_published", "eps_total"))
            rev[ys], rs[ys] = prev["revenue_usd_b"][ys], prev["revenue_sources"][ys]
            sh[ys], ss[ys] = prev["diluted_shares_m"][ys], prev["shares_sources"][ys]
    i, j = st_lines(path)
    pre, tax = row(path, PRE, 3, i, j), row(path, "Income tax provision", 3, i, j)
    st, st0, pk, tk = IS[fy][fy], IS[fy][fy - 1], pre[1][0] * 1000, tax[1][0] * 1000
    gp = st["revenue_k"] - st["cost_of_revenue_k"]
    groups, seg_rows = segments(fy, path, SEG[fy])
    L = lines(path)
    c0 = next(k for k, ln in enumerate(L) if ln.strip().endswith("CONSOLIDATED STATEMENTS OF CASH FLOWS")
              and any(x.startswith("Net cash provided by operating activities | ") for x in L[k:k + 40]))
    cfo = row(path, "Net cash provided by operating activities", 3, c0, c0 + 60)
    capx, soft = row(path, "Purchases of property and equipment", 3, c0, c0 + 60), row(path, "Capitalization of internal use software", 3, c0, c0 + 60)
    tre = row(path, "Cash paid for purchases of treasury stock", 3, c0, c0 + 70)
    dvp = row(path, "Dividends and dividend rights paid", 3, c0, c0 + 70)
    fcf = cfo[1][0] + capx[1][0] + soft[1][0]
    yy = f"FY{fy % 100:02d}"
    std = "; fiscal 2017 on is on the new revenue standard (Topic 606), the years before it are on the earlier one, as published" if fy <= 2025 else ""
    non = ("the company's non-GAAP figures also exclude share-based compensation and the amortization of acquired intangibles, which recur, so GAAP stands" if fy < 2026 else
           "the company's non-GAAP figures also exclude the amortization of acquired intangibles and, to fiscal 2026, share-based compensation, which recur, so GAAP stands")
    v = dict(
        published=TENK[fy][2], published_note=f"FY{fy} 10-K",
        sources=[KID[fy]] + sorted({*es.values(), *rs.values(), *ss.values()} - {KID[fy]}, key=lambda s: int(s[2:])),
        fy_label=yy, company="Intuit Inc.", exchange="Nasdaq", fiscal_year="ends on July 31", kind="DURABLE",
        why=(f"'{OPEN[fy]}' '{COMP[fy]}' " + (f"'{RIVALS[fy]}'" if fy == 2022 else f"Rivals: '{RIVALS[fy]}'") + f" Consumer tax: '{BLOCK[fy]}' (FY{fy} 10-K). "
             f"'{SEASON[fy]}' (the same 10-K): seasonal within the year, so every growth rate here is against the same quarter a year before; DURABLE: the 10-K does "
             "not call the business cyclical (the word does not appear in it)"),
        offshore_quote=OFFSH[fy], business_line=LINE[fy],
        eps_normalized=eps, eps_sources=es, eps_published=ep, eps_total=tot, revenue_usd_b=rev, revenue_sources=rs, diluted_shares_m=sh,
        shares_sources=ss, pe_window_start=old["pe_window_start"], eps_first_excluded=old["eps_first_excluded"],
        normalization=(f"GAAP diluted EPS (from continuing operations where a filing separates them), each year from the latest filing that reports it (the statements of the "
                       f"FY{fy} 10-K for {fy - 2}-{fy}, earlier years from the 10-Ks before it){std}; the ten fiscal years to FY{fy}; {non} (the ADBE, CRM and AVGO rule)"),
        margin_signal_name="Operating margin change",
        prev_fy_op_margin=r2(st["op_income_k"] / st["revenue_k"] * 100),
        prev_fy_op_margin_note=f"{yy} operating income {M(st['op_income_k'])} / revenue {M(st['revenue_k'])} (FY{fy} 10-K)",
        prev_fy_pretax_margin=r2(pk / st["revenue_k"] * 100),
        prev_fy_pretax_margin_note=f"{yy} income before income taxes {M(pk)} / revenue {M(st['revenue_k'])} (FY{fy} 10-K)",
        prev_fy_gross_margin=r2(gp / st["revenue_k"] * 100), prev_fy_sales_growth=r1(pct(st0["revenue_k"], st["revenue_k"])),
        tax_rate=round(tk / pk, 3), tax_note=f"{yy} income tax provision {M(tk)} / pre-tax {M(pk)} (FY{fy} 10-K)",
        fcf_b=round(fcf / 1e3, 3), fcf_label=yy,
        fcf_note=(f"operating cash flow {M(cfo[1][0] * 1000)} less purchases of property and equipment {M(-capx[1][0] * 1000)} and "
                  f"internal use software {M(-soft[1][0] * 1000)}"),
        dividend_annual=DIVA[fy], dividend_note=f"${DIVA[fy] / 4:.2f} a quarter, annualized: '{DIVQ[fy]}' (FY{fy} 10-K)",
        groups=groups, groups_basis=f"{yy} segment revenue (FY{fy} 10-K)",
        cash_return_text=(f"repurchases ${-tre[1][0] / 1e3:.2f}B in {yy} (purchases of treasury stock); cash dividends ${-dvp[1][0] / 1e3:.3f}B"),
        rows=dict(statements=FIVE[fy]["rows"], pretax=pre[0], tax=tax[0], segments=seg_rows, cfo=cfo[0], capex=capx[0], software=soft[0], treasury=tre[0],
                  shares=SHARES[fy][0], dividends=dvp[0]),
        listing_quote=LISTING, cloud_doc=f"the FY{fy} 10-K", cloud_quote=CLOUD[fy], cloud_rival_quote="",
        theme_words=dict(ECOMMERCE=RETAIL, CRYPTO=PAY[fy], CLIMATE_RISK=CLIMATE))
    if fy in OWN_CRYPTO:
        v["theme_words"]["CRYPTO_OWN"] = OWN_CRYPTO[fy]
    if fy in AI_OWN:
        v["ai_words"] = AI_OWN[fy]
    V.append(v)
    STATE[fy] = (pk, tk)
    if fy in AI_RIVAL:
        EVENTS.append(dict(published=TENK[fy][2], source=KID[fy], theme="GENAI", kind="genai_company_acknowledged", doc=f"FY{fy} 10-K", heading="COMPETITION",
                           risk_quote=AI_RIVAL[fy][0], offering=AI_RIVAL[fy][1], risk_short=AI_SHORT[fy]))
    if fy in RCST:                    # the 8-K that recasts this 10-K's segments: the same vintage with the new lines, from its own day
        rid, _, rpub, _, rday = RCST[fy]
        rg, rrow = segments(fy, C[fy], SEGR[fy])
        w = copy.deepcopy(v)
        w.update(published=rpub, tenk_published=v["published"], sources=[rid] + v["sources"], groups=rg,
                 groups_basis=f"{yy} segment revenue (as the 8-K of {rday} recasts it)")
        w["rows"]["segments"] = rrow
        V.append(w)
for fy, s in {2025: "effective August 1, 2025, Intuit Inc. (the Company) combined its Consumer, Credit Karma, and ProTax businesses into a single Consumer business",
              2026: "effective August 1, 2026, Intuit Inc. (the Company) began managing Mailchimp as an operating segment separate from Global Business Solutions"}.items():
    quote(doc(RCST[fy][1], "eightk", "8-K__*.rows.txt"), s)

# ── quarters: the statements of operations and balance sheets of the releases ────────────────────────────────────────────────────────
QUARTERS = list(REL)
MONTH_END = {1: "October 31", 2: "January 31", 3: "April 30", 4: "July 31"}
OLD = {p["quarter"]: p for p in BASE["prints"]}
PERIOD_END, D = {}, {}
for q in QUARTERS:
    n, y = int(q[1]), 2000 + int(q[-2:])
    PERIOD_END[q] = {1: f"{y - 1}-10-31", 2: f"{y}-01-31", 3: f"{y}-04-30", 4: f"{y}-07-31"}[n]
    path = R[q]
    L = lines(path)
    cols = 2 if n == 1 else 4
    i = next(k for k, ln in enumerate(L) if ln.strip() == "GAAP CONSOLIDATED STATEMENTS OF OPERATIONS")
    j = next(k for k in range(i, i + 60) if L[k].startswith("See accompanying "))
    assert any("In millions" in x for x in L[i:i + 3]) and not any("discontinued" in x for x in L[i:j]), q
    cy = y - 1 if n == 1 else y
    head = " ".join(L[i:i + 8])
    want = [f"{MONTH_END[n]},{z}" for z in ((cy, cy - 1) if n == 1 else (cy, cy - 1) * 2)]
    assert [x.replace(", ", ",") for x in next(z for z in L[i:i + 8] if z.count(MONTH_END[n]) == cols).strip().split(" | ")] == want, (q, head)
    st, rows = statement(path, cols, i, j)
    tot = row(path, TOT, cols, i, j)
    sh = row(path, SHR, cols, i, j)
    b = next(k for k, ln in enumerate(L) if ln.strip() == "CONDENSED CONSOLIDATED BALANCE SHEETS")
    bs = {k: maybe(path, lab, 2, b, b + 50) for k, lab in (("def", "Deferred revenue"), ("cash", "Cash and cash equivalents"), ("inv", "Investments"),
                                                            ("lti", "Long-term investments"), ("debt", "Long-term debt"), ("cur", "Short-term debt"))}
    assert all(bs[k][0] for k in ("def", "cash", "inv", "lti", "debt")), q
    D[q] = dict(st=st, rows=rows, eps=tot, tot=tot, sh=(sh[0], [x * 1000 for x in sh[1]]), i=i, j=j,
                **{k: (s, [z * 1000 for z in v]) for k, (s, v) in bs.items()})
for fy in TENK:       # the four quarters add up to the 10-K's year (no 10-K of the range prints quarterly data)
    qs = [f"Q{n} FY{fy % 100}" for n in (1, 2, 3, 4)]
    assert abs(sum(D[q]["st"][0]["revenue_k"] if q in D else OLD[q]["raw"]["sales_k"] for q in qs) - IS[fy][fy]["revenue_k"]) <= 2000, fy
YEAR_AGO = {q: f"{q[:2]} FY{int(q[-2:]) - 1:02d}" for q in QUARTERS}
own_rev = lambda q: D[q]["st"][0]["revenue_k"] if q in D else OLD[q]["raw"]["sales_k"]
own_def = lambda q: (D[q]["def"][1][0], D[q]["def"][0]) if q in D else (OLD[q]["raw"]["deferred_k"], OLD[q]["rows"]["deferred"])
for q in QUARTERS:    # no release restates its year-ago quarter's revenue, operating income or EPS
    ya = YEAR_AGO[q]
    a = D[ya]["st"][0] if ya in D else None
    assert D[q]["st"][1]["revenue_k"] == own_rev(ya), (q, "a recast year-ago quarter: decide its encoding")
    if a:
        assert D[q]["st"][1] == a and D[q]["eps"][1][1] == D[ya]["eps"][1][0], (q, "a recast year-ago quarter")
    else:
        assert D[q]["st"][1]["op_income_k"] == OLD[ya]["raw"]["op_income_k"] and D[q]["eps"][1][1] == OLD[ya]["eps_q"], q
NEXT_MONTH = {1: "February", 2: "May", 3: "August", 4: "November"}


def line(q, start):
    """The full bullet or paragraph of a release that starts with these words."""
    hits = [x for x in dict.fromkeys(re.sub(r"^•( \| )?", "", ln).strip() for ln in lines(R[q])) if x.startswith(start)]
    assert len(hits) == 1, (q, start, hits)
    return hits[0]


WORDS = {
    "Q2 FY22": (line("Q2 FY22", "Grew total revenue to $2.7 billion"),),
    "Q3 FY22": (line("Q3 FY22", "Grew total revenue to $5.6 billion"),
                "Third quarter results include a $141 million one-time charge related to the company’s settlement with the attorneys general of the 50 states and the "
                "District of Columbia, entered into on May 4, 2022."),
    "Q4 FY22": ("Excluding Mailchimp, total revenue declined 16 percent.", SETTLE),
    "Q1 FY23": (line("Q1 FY23", "Grew total revenue to $2.6 billion"),),
    "Q2 FY23": (line("Q2 FY23", "Grew total revenue to $3.0 billion"),),
    "Q3 FY23": (line("Q3 FY23", "Grew total revenue to $6.0 billion"),),
    "Q4 FY23": (line("Q4 FY23", "Grew total revenue 12 percent to $2.7 billion."),),
    "Q1 FY24": (line("Q1 FY24", "Grew total revenue to $3.0 billion"),),
    "Q2 FY24": (line("Q2 FY24", "Grew total revenue to $3.4 billion"),),
    "Q3 FY24": (line("Q3 FY24", "Grew total revenue to $6.7 billion"),),
    "Q4 FY24": (line("Q4 FY24", "Grew total revenue 17 percent to $3.2 billion."),
                "including a restructuring charge of $223 million recognized in the fourth quarter related to the organizational changes the company announced in July."),
    "Q1 FY25": (line("Q1 FY25", "Grew total revenue to $3.3 billion"),),
    "Q2 FY25": (line("Q2 FY25", "Grew total revenue to $4.0 billion"),),
    "Q3 FY25": (line("Q3 FY25", "Grew total revenue to $7.8 billion"),),
    "Q4 FY25": (line("Q4 FY25", "Grew total revenue 20 percent to $3.8 billion."),),
    "Q1 FY26": (line("Q1 FY26", "Grew total revenue to $3.9 billion"),),
    "Q2 FY26": (line("Q2 FY26", "Grew total revenue to $4.7 billion"),),
    "Q3 FY26": (line("Q3 FY26", "Grew total revenue to $8.6 billion"),
                "The company also announced it is reducing its full-time workforce by 17 percent to simplify its organizational structure and become a faster, leaner, more "
                "focused company."),
    "Q4 FY26": (line("Q4 FY26", "Total revenue increased 14 percent to $4.4 billion."),
                "Effective August 1, 2026, share-based compensation expense will no longer be excluded from Intuit’s non-GAAP financial measures."),
    "Q1 FY27": (line("Q1 FY27", "Total revenue increased 12 percent to $4.4 billion."),
                "Intuit today announced it has entered into a definitive agreement to sell Mailchimp, an email marketing automation platform for businesses, to Bending "
                "Spoons for approximately $3.68 billion with $3.31 billion in cash and $368 million in Bending Spoons' stock."),
}
PRINTS = []
for q in QUARTERS:
    d, ya = D[q], YEAR_AGO[q]
    prev_q = f"Q{(int(q[1]) - 2) % 4 + 1} FY{int(q[-2:]) - (q[1] == '1'):02d}"
    n, fy = int(q[1]), 2000 + int(q[-2:])
    sid, acc, pub, day, acc_t = REL[q]
    c, p0 = d["st"][0], d["st"][1]
    gpk = lambda s: s["revenue_k"] - s["cost_of_revenue_k"]
    if n == 4:       # the Q4 release's balance sheet prints the prior fiscal year end beside it
        dp, dps, dpr = d["def"][1][1], sid, d["def"][0]
        assert dp == own_def(ya)[0], (q, "deferred revenue a year before")
    else:            # the year-ago quarter end from the year-ago release's own balance sheet
        (dp, dpr), dps = own_def(ya), RID[ya]
        note(R[ya], dpr)
    prow = D[prev_q]["rows"][0] if prev_q in D else OLD[prev_q]["rows"]["statement"][0]
    prk = own_rev(prev_q)
    note(R[prev_q], prow)
    raw = dict(sales_k=c["revenue_k"], sales_prior_k=p0["revenue_k"], gross_profit_k=gpk(c), gross_profit_prior_k=gpk(p0),
               opex_k=sum(c[k] for k in OPEX), opex_prior_k=sum(p0[k] for k in OPEX), op_income_k=c["op_income_k"], op_income_prior_k=p0["op_income_k"],
               deferred_k=d["def"][1][0], deferred_prior_k=dp, sales_prev_q_k=prk)
    gm, gm0 = raw["gross_profit_k"] / raw["sales_k"] * 100, raw["gross_profit_prior_k"] / raw["sales_prior_k"] * 100
    om, om0 = raw["op_income_k"] / raw["sales_k"] * 100, raw["op_income_prior_k"] / raw["sales_prior_k"] * 100
    ox, sg = pct(raw["opex_prior_k"], raw["opex_k"]), pct(raw["sales_prior_k"], raw["sales_k"])
    eq, eq0, sh = d["eps"][1][0], d["eps"][1][1], d["sh"][1][0]
    cur = d["cur"][1][0]
    PRINTS.append(dict(
        quarter=q, fy=fy, q=n, published=pub, source=sid, release=day,
        release_time=f"after the close on {day}: 8-K accepted {acc_t} ET; public before the open of the next trading day {pub}",
        period_end=PERIOD_END[q], raw=raw,
        rows=dict(statement=d["rows"], eps=d["eps"][0], eps_total=d["tot"][0], shares=d["sh"][0], deferred=d["def"][0], cash=d["cash"][0],
                  investments=d["inv"][0], **{k: d[k][0] for k in ("lti", "debt", "cur") if d[k][0]}),
        deferred_prior_row={"source": dps, "row": dpr}, sales_prev_q_row={"source": RID[prev_q], "row": prow},
        extra_sources=sorted({RID[prev_q], dps} - {sid}, key=lambda s: int(s[2:])),
        sales_b=round(raw["sales_k"] / 1e6, 4), sales_pct=r1(sg), seq_pct=r1(pct(raw["sales_prev_q_k"], raw["sales_k"])),
        deferred_b=round(raw["deferred_k"] / 1e6, 4), deferred_pct=r1(pct(dp, raw["deferred_k"])),
        gross_margin=r2(gm), gross_margin_bp=r1((gm - gm0) * 100), op_margin=r2(om), op_margin_bp=r1((om - om0) * 100),
        opex_pct=r1(ox), opex_gap_pp=r1(ox - sg), eps_q=eq, eps_q_prior=eq0, diluted_shares_m=round(sh / 1000, 3),
        cash_b=round((d["cash"][1][0] + d["inv"][1][0]) / 1e6, 4),
        sales_note=(f"revenue {M(raw['sales_k'])} vs {M(raw['sales_prior_k'])} a year earlier, {M(raw['sales_prev_q_k'])} the quarter before (a seasonal business)"),
        deferred_note=f"deferred revenue {M(raw['deferred_k'])} ({PERIOD_END[q]}) vs {M(dp)} a year earlier (the balance sheets)",
        eps_note=f"GAAP diluted EPS {E(eq)} vs {E(eq0)}",
        shares_note=f"diluted shares {sh / 1000:,.1f}M" + (" (a loss quarter: the basic count)" if eq < 0 else ""),
        debt_note=(f"long-term debt {M(d['debt'][1][0])}" + (f" and short-term debt {M(cur)}" if cur else "")
                   + f", long-term investments {M(d['lti'][1][0])} apart"),
        note=" ".join(f"'{quote(R[q], w)}'" for w in WORDS[q]) + f" ({q} release)",
        next_print=f"Q{n % 4 + 1} FY{(fy + (1 if n == 4 else 0)) % 100:02d} print ({NEXT_MONTH[n]})"))
for fy0 in TENK:       # the full years (each extends the history from its release until the 10-K)
    q = f"Q4 FY{fy0 % 100}"
    path, d, fy = R[q], D[q], fy0
    c, c0 = d["st"][2], d["st"][3]
    pre, tax = row(path, PRE, 4, d["i"], d["j"]), row(path, TAX, 4, d["i"], d["j"])
    pk, tk = pre[1][2] * 1000, tax[1][2] * 1000
    eps, shy, yy = d["eps"][1][2], round(d["sh"][1][2] / 1000, 3), f"FY{fy % 100:02d}"
    vv = next(v for v in V if v["fy_label"] == yy)
    assert c == IS[fy][fy] and shy == vv["diluted_shares_m"][str(fy)] and c0 == IS[fy][fy - 1], q
    assert eps == FIVE[fy][fy]["eps"] and (pk, tk) == STATE[fy] and c["revenue_k"] == FIVE[fy][fy]["revenue_k"], q
    next(p for p in PRINTS if p["quarter"] == q)["fy_actual"] = dict(
        fy=fy, fy_label=yy, eps_normalized=eps, eps_total=eps, revenue_usd_b=round(c["revenue_k"] / 1e6, 6), diluted_shares_m=shy,
        normalization_note=f"{yy} GAAP diluted EPS {E(eps)} from the {q} release",
        op_margin=r2(c["op_income_k"] / c["revenue_k"] * 100), op_margin_note=f"{yy} operating income {M(c['op_income_k'])} / revenue {M(c['revenue_k'])} ({q} release)",
        pretax_margin=r2(pk / c["revenue_k"] * 100),
        pretax_margin_note=f"{yy} income before income taxes {M(pk)} / revenue {M(c['revenue_k'])} ({q} release)",
        gross_margin=r2((c["revenue_k"] - c["cost_of_revenue_k"]) / c["revenue_k"] * 100), sales_growth=r1(pct(c0["revenue_k"], c["revenue_k"])),
        tax_rate=round(tk / pk, 3), tax_note=f"{yy} income tax provision {M(tk)} / pre-tax {M(pk)}", rows=[pre[0], tax[0]])

# ── guides: each release's guidance table, its GAAP columns, and the two 8-Ks between releases ──────────────────────────────────────
def cut(path, ln, n=3):
    """The first n cells of a table row, as printed (a word-for-word piece of the row)."""
    return note(path, " | ".join(ln.split(" | ")[:n]))


def table(path):
    L = lines(path)
    i = next(k for k, ln in enumerate(L) if "Range of Estimate | " in ln)
    assert any("In millions" in x for x in L[i - 8:i]), path
    blocks, cur, foot = {}, None, {}
    for k in range(i + 1, min(i + 22, len(L))):
        ln = L[k].strip()
        m = re.match(r"(Three|Twelve) Months Ending( \w+ \d+, \d{4})$", ln)
        f = re.match(r"\[(\w)\] (?:\| )?(.*)", ln)
        if m:
            note(path, ln)
            cur = blocks.setdefault(f"{m.group(1)} Months{m.group(2)}", dict(head=ln))
        elif f:
            foot.setdefault(f.group(1), f.group(2))
        elif cur is not None and " | " in ln:
            lab = label(ln)
            assert lab != "Operating margin", (path, "a guided operating margin: encode it (op_margin_guide_pct)")
            kind = "rev" if lab == "Revenue" else "op" if lab.startswith("Operating ") else "eps" if lab.endswith("per share") else None
            assert kind and kind not in cur, (path, ln)
            cur[kind] = ln
    return blocks, foot


def growth(path, nn):
    """The growth the document prints for the next quarter's revenue: (words as printed, low, high), read for a check and shown only."""
    L = [x.strip() for x in lines(path)]
    name = {1: "first", 2: "second", 3: "third", 4: "fourth"}[nn]
    k = next(k for k, x in enumerate(L) if re.search(rf"announced guidance for the (full year fiscal 2027 as well as the )?{name} quarter", x))
    if "2027" in L[k]:                 # a table: 'Total Revenue | $4,294 to $4,313 | 11%'
        k = next(z for z in range(k, k + 40) if re.match(rf"{name} quarter fiscal 2027 guidance", L[z], re.I))
        s = next(x for x in L[k:k + 6] if x.startswith("Total Revenue | "))
        g = [int(x) for x in re.findall(r"(\d+)%", s)]
    else:
        s = re.match(r"•(Revenue .*?percent)", next(x for x in L[k:k + 3] if x.startswith("•Revenue "))).group(1)
        g = [int(x) for x in re.findall(r"approximately (\d+)(?: to (\d+))? percent", s)[0] if x]
        if "decline" in s:
            g = [-x for x in g][::-1]
    return s, g[0], g[-1]


U_ = lambda d, s: quote(U[d], s)
RQ = lambda q, s: quote(R[q], s)
NOTES = {     # documents whose fiscal-year GAAP range holds an item or a basis the text should name
    "Q2 FY22 release": ("the ranges include Mailchimp from November 1, 2021 ('" + RQ("Q2 FY22", "growth of approximately 26 to 28 percent, including Mailchimp as of "
                        "November 1 and a full year of Credit Karma") + "'), and the release says '" + RQ("Q2 FY22", "The company is working to finalize the purchase price "
                        "accounting process, which could result in a one-time impact to its second quarter GAAP results and full year fiscal 2022 GAAP guidance issued today.")
                        + "': used as published"),
    "Q3 FY22 release": ("'" + RQ("Q3 FY22", "The updated guidance includes the one-time $141 million charge related to the company's settlement with 50 state attorneys general "
                        "and the District of Columbia.") + "' No filing gives an EPS range without it, so it is used as published"),
    "8-K of 2022-11-01": ("'" + U_("2022-11-01", "the company expects to report results for first quarter fiscal 2023 above guidance that it reiterated at Investor Day on "
                          "September 29, 2022") + "': words, so the numeric ranges stand; '" + U_("2022-11-01", "The company plans to update Credit Karma and full company "
                          "revenue guidance for full year fiscal 2023 on its first quarter earnings conference call on November 29, 2022.") + "', so August's revenue range stands"),
    "Q3 FY26 release": ("'" + RQ("Q3 FY26", "Guidance for GAAP metrics includes $300 million in restructuring charges related to the company’s workforce changes.")
                        + "' No filing gives an EPS range without only those charges, so it is used as published"),
    "Q4 FY26 release": ("'" + RQ("Q4 FY26", "All guidance reflects the Mailchimp segment reporting change as well as the non-GAAP reporting change noted above.")
                        + "': from fiscal 2027 the company's non-GAAP figures bear share-based compensation too"),
    "Q1 FY27 release": ("'" + RQ("Q1 FY27", "All guidance for both the full fiscal year and next quarter does not include any impact from the pending sale of Mailchimp, which is "
                        "expected to close in early calendar year 2027.") + "' Mailchimp is in the ranges and in the year-ago quarter"),
}
MAILCHIMP = {   # quarters whose range holds Mailchimp while the year-ago quarter does not
    "Q2 FY22": "the range includes Mailchimp (acquired November 1, 2021), the year-ago quarter does not: as published",
    "Q3 FY22": "the range includes Mailchimp (acquired November 1, 2021), the year-ago quarter does not: as published",
    "Q4 FY22": "the range includes Mailchimp (acquired November 1, 2021), the year-ago quarter does not: as published",
    "Q1 FY23": "the range includes Mailchimp (acquired November 1, 2021), the year-ago quarter does not: as published"}
GUIDES = []
DOCS = [(REL[q][2], f"{q} release", R[q], REL[q][0], int(q[1]) % 4 + 1, 2000 + int(q[-2:]) + (q[1] == "4")) for q in QUARTERS] + \
       [(UPD[d][2], f"8-K of {d}", U[d], UPD[d][0], n, fy) for d, n, fy in (("2022-02-14", 2, 2022), ("2022-11-01", 1, 2023))]
for pub, dname, path, sid, nn, fy in sorted(DOCS):
    nq, ya = f"Q{nn} FY{fy % 100:02d}", f"Q{nn} FY{fy % 100 - 1:02d}"
    prior, prow = own_rev(ya), D[ya]["rows"][0] if ya in D else OLD[ya]["rows"]["statement"][0]
    note(R[ya], prow)
    pm = round(prior / 1000, 3)
    g = dict(fy=fy, published=pub, source=sid, doc=dname, quarter=nq, level_stated=True)
    basis = dict(prior_basis=MAILCHIMP[nq]) if nq in MAILCHIMP else {}
    if dname == "8-K of 2022-02-14":   # sentences, no table and no EPS range: November's stands (each field from the latest guide that states it)
        assert not any("Range of Estimate" in x for x in lines(path))
        s = quote(path, "Revenue of $2.660 billion to $2.665 billion, down from the prior range of $2.719 billion to $2.749 billion.")
        lv = [round(float(x) * 1000, 1) for x in re.findall(r"\$(\d\.\d{3}) billion", s)[:2]]
        assert [round(float(x) * 1000, 1) for x in re.findall(r"\$(\d\.\d{3}) billion", s)[2:]] == BASE0["guides"][-1]["level_m"]
        s2 = quote(path, "Revenue of $12.165 billion to $12.300 billion, growth of approximately 26 to 28 percent, including Mailchimp as of November 1 and a full year "
                         "of Credit Karma.")
        yr = [round(float(x) * 1000, 1) for x in re.findall(r"\$(\d+\.\d{3}) billion", s2)]
        assert yr == BASE0["guides"][-1]["rev_guide_m"]
        g.update(level_m=lv, prior_label=ya, prior_sales_m=pm, prior_source=RID[ya], prior_row=prow, yoy_pct=[r1((x / pm - 1) * 100) for x in lv], **basis, quote=s,
                 display=quote(path, "Consumer Group revenue of $405 million to $410 million, up from $147 million the prior year."), rev_guide_m=yr, rev_quote=s2,
                 fy_words=quote(path, "plans to report GAAP and non-GAAP results for the second quarter and refresh its previously issued full year guidance on "
                                      "February 24, 2022"))
        GUIDES.append(g)
        continue
    blocks, foot = table(path)
    qb = blocks[f"Three Months {MONTH_END[nn]}, {fy - 1 if nn == 1 else fy}"]
    yb = blocks[f"Twelve Months July 31, {fy}"]
    assert len(blocks) == 2, dname
    lv = nums(qb["rev"])[:2]
    g.update(level_m=lv, prior_label=ya, prior_sales_m=pm, prior_source=RID[ya], prior_row=prow, yoy_pct=[r1((x / pm - 1) * 100) for x in lv], **basis,
             quote=f"{qb['head']}: {cut(path, qb['rev'])}", display=f"{qb['head']}: {cut(path, qb['eps'])}")
    er = yb["eps"]
    ng = [c for c in er.split(" | ") if re.fullmatch(r"\(?\d+\.\d\d\)?", c.strip())][-2:]
    ft = quote(path, foot[re.search(r"\[(\w)\]", er).group(1)])
    assert "impairment" not in " ".join(foot.values()) and "discontinued" not in ft, dname
    if dname == "8-K of 2022-11-01":   # no revenue row for the year
        assert "rev" not in yb
    else:
        g.update(rev_guide_m=nums(yb["rev"])[:2], rev_quote=f"{yb['head']}: {cut(path, yb['rev'])}")
    g.update(op_income_guide_m=nums(yb["op"])[:2], op_income_quote=f"{yb['head']}: {cut(path, yb['op'])}",
             eps_guide=nums(er)[:2], eps_quote=f"{yb['head']}: {cut(path, er)}", eps_guide_note="GAAP diluted EPS, as published",
             eps_non_gaap=f"non-GAAP {ng[0]} to {ng[1]}", eps_adjustments=ft)
    assert 0 < g["eps_guide"][0] <= g["eps_guide"][1] < float(ng[0]), dname
    if dname in NOTES:
        g["note"] = NOTES[dname]
    if dname.endswith("release"):
        s, lo, hi = growth(path, nn)
        assert abs(g["yoy_pct"][0] - lo) <= 0.6 and abs(g["yoy_pct"][1] - hi) <= 0.6, (dname, s, g["yoy_pct"])
        g["growth_quote"] = quote(path, s)
    else:
        assert (lv, g["eps_guide"]) == (GUIDES[-1]["level_m"], GUIDES[-1]["eps_guide"]), dname      # it repeats August's ranges
    GUIDES.append(g)
assert set(NOTES) <= {x[1] for x in DOCS}

# ── dividends: the quarterly rate each release announces, from its own publication ──────────────────────────────────────────────────
DIVS = {}
for q in QUARTERS:
    x = {22: 0.68, 23: 0.78, 24: 0.90, 25: 1.04, 26: 1.20, 27: 1.38}[int(q[-2:]) + (q[1] == "4")]
    hit = [m for ln in lines(R[q]) for m in re.findall(r"(?:Received Board approval for|Intuit['’]s Board approved) a quarterly dividend of \$\d\.\d\d per share, payable "
                                                       r"(?:on )?\w+ \d+, \d{4}", ln)]
    assert len(hit) == 1 and f"${x:.2f} per share" in hit[0], (q, hit)
    DIVS[q] = (x, hit[0])
DIVIDENDS = [dict(published=REL[q][2], source=REL[q][0], quarterly=x, note=f"${x:.2f} a quarter, annualized: '{quote(R[q], s)}' ({q} release)")
             for q, (x, s) in DIVS.items()]
assert all(abs(DIVA[fy] - 4 * DIVS[f"Q4 FY{fy % 100}"][0]) < 1e-9 for fy in TENK)

# ── prices printed in the 10-Ks (price_check_intu.py): closing prices only ──────────────────────────────────────────────────────────
CL = []
NDQ = "based on the closing price of ${} reported by the Nasdaq Global Select Market on that date"
for fy, d, c, s in ((2022, "2021-10-29", 625.99, "The fair value of the stock consideration is based on the October 29, 2021 closing price of Intuit common stock of $625.99."),
                    (2022, "2022-01-31", 555.23, NDQ.format("555.23")), (2023, "2023-01-31", 422.67, NDQ.format("422.67")), (2024, "2024-01-31", 631.33, NDQ.format("631.33")),
                    (2025, "2025-01-31", 601.51, NDQ.format("601.51")), (2026, "2026-01-30", 498.92, NDQ.format("498.92"))):
    CL.append(dict(source=KID[fy], date=d, close=c, quote=quote(K[fy], s)))

# ── the sheet ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
facts = copy.deepcopy(BASE)
facts["_doc"] += DOC_ADD
facts["price_basis"] += PRICE_ADD
facts["sources"].update(sorted(SRC.items(), key=lambda kv: int(kv[0][2:])))
facts["history_vintages"] += V
facts["prints"] += PRINTS
facts["guides"] += GUIDES
facts["dividends"] += DIVIDENDS
facts["events"] += EVENTS
facts["one_off_tests"].update(ONE_OFF)
facts["printed_prices"]["closes"] += CL
for k in ("history_vintages", "prints", "guides", "dividends", "events"):           # every earlier fact unchanged, everything new later than it
    n = len(BASE0[k])
    assert facts[k][:n] == BASE0[k] and [x["published"] for x in facts[k]] == sorted(x["published"] for x in facts[k]), k
    assert all("2022-01-01" <= x["published"] <= CUT for x in facts[k][n:]), k
for k in ("sources", "one_off_tests"):
    assert all(facts[k][x] == v for x, v in BASE0[k].items()), k
for k in ("ticker", "company", "cik", "fiscal_calendar", "company_names", "distributions", "splits", "rule_t"):
    assert facts[k] == BASE0[k], k
assert list(facts) == list(BASE0)
out = json.dumps(facts, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(DIR, "checklist_intu_2022.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        same = fh.read() == out
    print("fact sheet matches" if same else "fact sheet DIFFERS")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
print(f"wrote {OUT}: +{len(V)} vintages, +{len(PRINTS)} prints, +{len(GUIDES)} guides, +{len(DIVIDENDS)} dividends, +{len(EVENTS)} events; "
      f"checklist {sum(map(len, CHECKLIST.values()))} strings")
