#!/usr/bin/env python3
"""
Extend retro/facts/SBUX.json with 2022-2026 (the facts public from 2022-01-01 to 2026-11-27) from Starbucks Corporation's own
filings (CIK 829224). SBUX's last range.

The 2008-2021 sheet (gen_sbux.py, gen_sbux_1013.py, gen_sbux_1417.py, then gen_sbux_1821.py) is the base: every earlier source,
vintage, print, guide, dividend, split, one-off test, the rule-T block and every other key are asserted unchanged, and this script only
appends (the fiscal calendar gains the year ends of fiscal 2022-2026, the one-off tests fiscal 2022; the readings of this range go to
keys of their own ending in _2226). As in the earlier generators, every raw figure is read from its labelled row of a named table in its
own filing (the row string is kept in the fact and written to the verbatim checklist), every rate and margin is computed here, never
typed, every identity a filing carries is asserted, and every quoted sentence is asserted word for word in its own filing. Only filings
accepted from 2022-01-01 to 2026-11-27 are read. The downloads (keep them outside the repo, e.g. in the session scratchpad):

    python3 retro/tools/edgar.py index 829224 DIR
    python3 retro/tools/edgar.py fetch 829224 DIR --from 2022-01-01 --to 2026-11-27 --forms 8-K 10-K 10-Q 10-K/A 8-K/A
    python3 -I retro/generators/sbux/gen_sbux_2226.py DIR           # appends 2022-2026; DIR/checklist_sbux_2226.json
    python3 -I retro/generators/sbux/gen_sbux_2226.py DIR --check   # compares with the committed sheet instead of writing it
    python3 -I retro/tools/verbatim.py DIR/checklist_sbux_2226.json

(The earlier generators need their own downloads, listed in their docstrings; this one reads only the 2022-2026 filings and takes the
2008-2021 part from the committed sheet.) Run with python3 -I: the filings are untrusted input and are only read as text. The sources here
are SB119-SB151; the keys of this range end in _2226.

The EPS basis (retro/README.md, "SBUX 2022-2026"): fiscal 2022 at GAAP, as its non-GAAP measure still removes the amortization of the
East China acquired intangibles (the reading of fiscal 2015-2021); that amortization ends with fiscal 2022 ("lapping prior year
amortization expenses", the Q1 FY23 release), and from fiscal 2023 each release's reconciliation lists only items the company calls
non-recurring (restructuring and impairments, gains on sales of assets and of the China retail operations, litigation settlements,
transaction, transition and transformation costs, discrete tax items), asserted here quarter by quarter, so the company's non-GAAP figures
are its figures excluding listed one-offs and the ACN rule decided in 2008 applies again (fiscal 2023-2026 history, the prints from Q1 FY23
and the EPS guides from fiscal 2026).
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
LO, CUT = "2022-01-01", "2026-11-27"
EXT = " Extended to 2026 by retro/generators/sbux/gen_sbux_2226.py"
NEW_KEYS = ("guidance_policy_2226", "theme_reading_2226", "deals_text_2226", "eps_basis_2226", "unread_2226")
LAST_BASE_SRC = 118

with open(OUT, encoding="utf-8") as fh:
    BASE = json.load(fh)
if CHECK or EXT in BASE["_doc"]:      # the committed sheet already holds this range: the base is its 2008-2021 part
    BASE = copy.deepcopy(BASE)
    BASE["sources"] = {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= LAST_BASE_SRC}
    for k in ("history_vintages", "prints", "guides", "dividends"):
        BASE[k] = [x for x in BASE[k] if x["published"] < LO]
    BASE["one_off_tests"] = {k: v for k, v in BASE["one_off_tests"].items() if int(k) <= 2021}
    BASE["fiscal_calendar"]["fy_ends"] = {y: e for y, e in BASE["fiscal_calendar"]["fy_ends"].items() if int(y) <= 2021}
    BASE["fiscal_calendar"]["fy_end_sources"] = {y: e for y, e in BASE["fiscal_calendar"]["fy_end_sources"].items() if int(y) <= 2021}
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


# ── sources (SB119 on) ───────────────────────────────────────────────────────────────────────────────────────────────────────────────
TENK = {  # fiscal year: (id, accession, published, acceptance ET)
    2022: ("SB119", "0000829224-22-000058", "2022-11-21", "2022-11-18 16:35"),
    2023: ("SB120", "0000829224-23-000058", "2023-11-20", "2023-11-17 17:31"),
    2024: ("SB121", "0000829224-24-000057", "2024-11-21", "2024-11-20 16:08"),
    2025: ("SB122", "0000829224-25-000114", "2025-11-17", "2025-11-14 16:08"),
    2026: ("SB123", "0000829224-26-000162", "2026-11-13", "2026-11-12 16:06"),
}
REL = {  # quarter: (id, accession, published, release day, acceptance ET)
    "Q1 FY22": ("SB124", "0000829224-22-000010", "2022-02-02", "February 1, 2022", "2022-02-01 16:09"),
    "Q2 FY22": ("SB125", "0000829224-22-000028", "2022-05-04", "May 3, 2022", "2022-05-03 16:15"),
    "Q3 FY22": ("SB126", "0000829224-22-000038", "2022-08-03", "August 2, 2022", "2022-08-02 16:08"),
    "Q4 FY22": ("SB127", "0000829224-22-000052", "2022-11-04", "November 3, 2022", "2022-11-03 16:12"),
    "Q1 FY23": ("SB128", "0000829224-23-000015", "2023-02-03", "February 2, 2023", "2023-02-02 16:07"),
    "Q2 FY23": ("SB129", "0000829224-23-000035", "2023-05-03", "May 2, 2023", "2023-05-02 16:11"),
    "Q3 FY23": ("SB130", "0000829224-23-000042", "2023-08-02", "August 1, 2023", "2023-08-01 16:08"),
    "Q4 FY23": ("SB131", "0000829224-23-000051", "2023-11-02", "November 2, 2023", "2023-11-02 06:04"),
    "Q1 FY24": ("SB132", "0000829224-24-000011", "2024-01-31", "January 30, 2024", "2024-01-30 16:07"),
    "Q2 FY24": ("SB133", "0000829224-24-000023", "2024-05-01", "April 30, 2024", "2024-04-30 16:07"),
    "Q3 FY24": ("SB134", "0000829224-24-000041", "2024-07-31", "July 30, 2024", "2024-07-30 16:07"),
    "Q4 FY24": ("SB135", "0000829224-24-000051", "2024-10-31", "October 30, 2024", "2024-10-30 16:07"),
    "Q1 FY25": ("SB136", "0000829224-25-000013", "2025-01-29", "January 28, 2025", "2025-01-28 16:08"),
    "Q2 FY25": ("SB137", "0000829224-25-000033", "2025-04-30", "April 29, 2025", "2025-04-29 16:07"),
    "Q3 FY25": ("SB138", "0000829224-25-000057", "2025-07-30", "July 29, 2025", "2025-07-29 16:06"),
    "Q4 FY25": ("SB139", "0000829224-25-000074", "2025-10-30", "October 29, 2025", "2025-10-29 16:08"),
    "Q1 FY26": ("SB140", "0000829224-26-000010", "2026-01-28", "January 28, 2026", "2026-01-28 07:46"),
    "Q2 FY26": ("SB141", "0000829224-26-000078", "2026-04-29", "April 28, 2026", "2026-04-28 16:06"),
    "Q3 FY26": ("SB142", "0000829224-26-000129", "2026-07-30", "July 29, 2026", "2026-07-29 16:06"),
    "Q4 FY26": ("SB143", "0000829224-26-000154", "2026-10-30", "October 29, 2026", "2026-10-29 16:07"),
}
OTHER = {  # id: (accession, document pattern, published, acceptance ET, title, supports)
    "SB144": ("0000829224-24-000047", "EX-99.1*.rows.txt", "2024-10-23", "2024-10-22 16:06",
              "Starbucks 8-K (Items 2.02, 7.01, 9.01), 2024-10-22: preliminary Q4 and full fiscal year 2024 results, the suspension of the "
              "fiscal 2025 guidance and the dividend increase, exhibit 99.1",
              "no print (a preliminary-results 8-K, the WM and WFC rule): the Q4 FY24 revenue decline and the fiscal 2024 EPS estimated for "
              "the quarter and the year just ended, read as their guides (the TMO and UPS rules); the suspension of the fiscal 2025 guidance "
              "('withdrawn'); the $0.61 quarterly dividend"),
    "SB145": ("0000829224-25-000067", "8-K__*.rows.txt", "2025-09-25", "2025-09-25 07:00",
              "Starbucks 8-K (Items 2.05, 7.01, 9.01), 2025-09-25: the restructuring plan (coffeehouse closures and the support "
              "organization)", "text only: the restructuring's estimated charges (the charges are in the figures as published)"),
    "SB146": ("0000829224-25-000079", "8-K__*.rows.txt", "2025-11-04", "2025-11-03 17:00",
              "Starbucks 8-K (Items 7.01, 9.01), 2025-11-03: the agreement to form a joint venture with Boyu Capital for Starbucks retail "
              "operations in China", "a pending transaction (text only until it closes)"),
    "SB147": ("0000829224-26-000064", "8-K__*.rows.txt", "2026-04-03", "2026-04-02 16:55",
              "Starbucks 8-K (Items 7.01, 9.01), 2026-04-02: the closing of the Boyu Capital joint venture",
              "the China joint venture closed on April 2, 2026 (in the figures from the Q3 FY26 release, as published)"),
    "SB148": ("0000829224-26-000088", "8-K__*.rows.txt", "2026-05-15", "2026-05-15 09:00",
              "Starbucks 8-K (Item 2.05), 2026-05-15: a further restructuring plan (the support organization and non-retail facilities)",
              "text only: the restructuring's estimated charges (the charges are in the figures as published)"),
    "SB149": ("0000829224-26-000145", "8-K__*.rows.txt", "2026-09-24", "2026-09-24 06:55",
              "Starbucks 8-K (Items 2.05, 7.01), 2026-09-24: further coffeehouse closures and the revised fiscal 2026 net new coffeehouse "
              "openings", "text only: the restructuring's estimated charges; the net new coffeehouse estimate (a component: display only)"),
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
assert set(SRC) == {f"SB{i}" for i in range(LAST_BASE_SRC + 1, 150)}
for s in SRC.values():
    assert LO <= s["published"] <= CUT
K = {fy: doc(acc, "tenk", "10-K__*.rows.txt") for fy, (sid, acc, *_r) in TENK.items()}
R = {q: doc(acc, "eightk", "EX-99.1*.rows.txt") for q, (sid, acc, *_r) in REL.items()}
O = {sid: doc(acc, "eightk", pat) for sid, (acc, pat, *_r) in OTHER.items()}
O_EX = {"SB146": doc(OTHER["SB146"][0], "eightk", "EX-99.1*.rows.txt"), "SB147": doc(OTHER["SB147"][0], "eightk", "EX-99.1*.rows.txt")}
KID = {fy: TENK[fy][0] for fy in TENK}
KPUB = {fy: TENK[fy][2] for fy in TENK}
assert all(s["effective"] < LO for s in BASE["splits"])     # no split from 2022 to 2026 (Yahoo's series has none either)
# the 10-Qs of the range have no outlook section (read: the MD&A of each states no fiscal-year target)
for acc in ("0000829224-22-000012", "0000829224-22-000030", "0000829224-22-000039", "0000829224-23-000017", "0000829224-23-000037",
            "0000829224-23-000044", "0000829224-24-000013", "0000829224-24-000024", "0000829224-24-000042", "0000829224-25-000014",
            "0000829224-25-000034", "0000829224-25-000058", "0000829224-26-000011", "0000829224-26-000080", "0000829224-26-000130"):
    t = text(doc(acc, "tenq", "10-Q__*.rows.txt"))
    assert "Financial Outlook" not in t and not re.search(r"(fiscal (year )?20\d\d|full[- ]year) guidance|guidance (is|for (the )?full) (the )?"
                                                          r"fiscal|earnings per share (is|are) expected", t, re.I), acc

# ── fiscal calendar: each year's end from the Q4 release that first states it ───────────────────────────────────────────────────────
FY_ENDS, FY_END_SRC = dict(BASE["fiscal_calendar"]["fy_ends"]), dict(BASE["fiscal_calendar"]["fy_end_sources"])
for fy, q, words, iso in ((2022, "Q4 FY22", "13-week fiscal fourth quarter and 52-week fiscal year ended October 2, 2022", "2022-10-02"),
                          (2023, "Q4 FY23", "13-week fiscal fourth quarter ended October 1, 2023", "2023-10-01"),
                          (2024, "Q4 FY24", "13-week fiscal fourth quarter and 52-week fiscal year ended September 29, 2024", "2024-09-29"),
                          (2025, "Q4 FY25", "13-week fiscal fourth quarter and 52-week fiscal year ended September 28, 2025", "2025-09-28"),
                          (2026, "Q4 FY26", "13-week fiscal fourth quarter and 52-week fiscal year ended September 27, 2026", "2026-09-27")):
    quote(R[q], words)
    FY_ENDS[str(fy)] = iso
    FY_END_SRC[str(fy)] = REL[q][0]

# ── the 10-Ks reserve Item 6: each takes its statement of earnings' three years ──────────────────────────────────────────────────────
IS = {}
for fy in TENK:
    path = K[fy]
    assert "Item 6. [Reserved]" in text(path), fy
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
    rev, op, pre, tax, eps = (g(("Total net revenues",)), g(("Operating income",)), g(("Earnings before income taxes",)),
                              g(("Income tax expense",)), g(("Earnings per share — diluted",)))
    IS[fy] = {y: dict(revenue_k=rev[1][i] * 1000, op_k=op[1][i] * 1000, pretax_k=pre[1][i] * 1000, tax_k=tax[1][i] * 1000,
                      eps=eps[1][i], diluted_shares_k=cells(sh_ln)[i] * 1000)
              for i, y in enumerate([fy, fy - 1, fy - 2])}
    IS[fy]["rows"] = [rev[0], op[0], pre[0], tax[0], eps[0], sh_ln]
# the statements agree across the 10-Ks (no restatement of a year of the range)
for a in TENK:
    for b in TENK:
        if a < b:
            for y in {a, a - 1, a - 2} & {b, b - 1, b - 2}:
                for k in ("revenue_k", "op_k", "pretax_k", "tax_k", "eps", "diluted_shares_k"):
                    assert IS[a][y][k] == IS[b][y][k], (a, b, y, k)
V21 = BASE["history_vintages"][-1]
assert V21["published"] == "2021-11-22" and V21["fy_label"] == "FY21"
for y in (2020, 2021):      # the FY2022 10-K's 2020-2021 equal the base FY2021 vintage (no restatement)
    assert IS[2022][y]["eps"] == V21["eps_normalized"][str(y)] and abs(V21["revenue_usd_b"][str(y)] * 1e6 - IS[2022][y]["revenue_k"]) < 1
    assert abs(V21["diluted_shares_m"][str(y)] - IS[2022][y]["diluted_shares_k"] / 1000) < 0.05, y

# the year's consolidated comparable store sales (the 10-K's MD&A) and its store count (Item 1's store summary)
COMPS_K = {2022: ("The growth in company-operated store revenue was driven by an 8% increase in comparable store sales", 8),
           2023: ("The growth in company-operated store revenue was driven by an 8% increase in comparable store sales", 8),
           2024: ("Partially offsetting this increase were a 2% decrease in comparable store sales", -2),
           2025: ("Partially offsetting this increase was a 1% decline in comparable store sales", -1),
           2026: ("Company-operated coffeehouse revenue increased $195 million, primarily driven by a 6.2% increase in comparable coffeehouse sales", 6.2)}
STORES_K = {}
for fy, (s, v) in COMPS_K.items():
    quote(K[fy], s)
    hdr = next(ln for ln in lines(K[fy]) if re.match(r"Company-operated and Licensed (Store|Coffeehouse) Summary as of ", ln))
    STORES_K[fy] = row(K[fy], "Total", 5, after=hdr)
    STORES_K[fy] = (STORES_K[fy][0], STORES_K[fy][1][4])

# ── the EPS basis: GAAP for fiscal 2022, the company's figures excluding listed one-offs from fiscal 2023 ───────────────────────────────
AMORT22 = quote(R["Q4 FY22"], "Includes amortization expense of acquired intangible assets associated with the acquisition of East China.")
LAP23 = quote(R["Q1 FY23"], "This contraction was partially offset by sales leverage across markets outside of China, lapping amortization "
                            "expenses and business mix.")
LAP23Q4 = quote(R["Q4 FY23"], "Operating margin of 15.2% expanded from 12.2% in the prior year, primarily driven by lapping prior year "
                              "amortization expenses and sales leverage.")
GAAP_LAB = ("Diluted net earnings per share, as reported (GAAP)",)
NG_EPS_LAB = ("Non-GAAP EPS", "Non-GAAP diluted net earnings per share")
NG_OI_LAB = ("Non-GAAP operating income",)
RECON = "RECONCILIATION OF SELECTED GAAP MEASURES TO NON-GAAP MEASURES"
ONE_OFF_LABELS = {"Restructuring and impairment costs", "Restructuring and impairments", "Restructuring", "Gain from sale of assets",
                  "Gain on sale of assets", "Litigation settlements", "Transaction costs", "Transaction and transition costs",
                  "Transformation costs", "Net gain resulting from divestiture of certain operations",
                  "Income tax impact from changes in indefinite reinvestment assertions", "Income tax effect on Non-GAAP adjustments",
                  "Gain resulting from divestiture of certain joint venture operations", "Correction of a prior year's estimated tax expense",
                  "Transaction and integration-related costs"}


def recon(path, nth=1):
    """The nth EPS reconciliation of a release (1: the quarter; 2: the year in a Q4 release): the GAAP row, the items between it and
    the non-GAAP row, and the non-GAAP row (none where the release reconciles no EPS: a quarter with no adjustment)."""
    ls = lines(path)
    if RECON not in text(path) or not any(label(ln) in GAAP_LAB for ln in ls):
        return None
    starts = [i for i, ln in enumerate(ls) if label(ln) in GAAP_LAB]
    i = starts[nth - 1]
    j = next(j for j in range(i + 1, i + 15) if label(ls[j]) in NG_EPS_LAB)
    k = max(k for k in range(i - 30, i) if label(ls[k]) == "Operating income, as reported (GAAP)")
    oi = next(x for x in ls[k:i] if label(x) in NG_OI_LAB)
    items = [(label(x), cells(x)) for x in ls[i + 1:j]]
    for x in [ls[i], ls[j], ls[k], oi] + ls[i + 1:j]:
        note(path, x)
    return dict(gaap=(ls[i], cells(ls[i])[:2]), ng=(ls[j], cells(ls[j])[:2]), oi_gaap=(ls[k], cells(ls[k])[:2]),
                oi_ng=(oi, cells(oi)[:2]), items=items)


# from fiscal 2023 every reconciling line is an item the company calls non-recurring; the transaction and integration line (which held
# the East China amortization) is zero or a divestiture's transaction costs in fiscal 2023 and absent after (asserted)
for q in REL:
    if q.endswith("FY22"):
        continue
    for nth in ((1, 2) if q.startswith("Q4") else (1,)):
        rc = recon(R[q], nth)
        if rc is None:
            assert q == "Q1 FY25" and nth == 1, q
            continue
        for lab, v in rc["items"]:
            assert lab in ONE_OFF_LABELS or v[0] == 0.0, (q, lab)      # a line only the year-ago column uses may be anything
            if lab == "Transaction and integration-related costs":
                assert q.endswith("FY23") or (q.endswith("FY24") and v[0] == 0.0), (q, lab, v)
                assert abs(v[0]) <= 0.005, (q, lab, v)
T23 = quote(R["Q4 FY23"], "Fiscal 2023 includes transaction-related expenses related to the sale of our Seattle's Best Coffee brand.")
Q1FY25_NONE = quote(R["Q1 FY25"], "Constant currency measures are non-GAAP measures.")
assert "Non-GAAP EPS" not in text(R["Q1 FY25"]) and "Non-GAAP diluted net earnings per share" not in text(R["Q1 FY25"])
CO_FY = {}      # the company's full-year figure excluding listed one-offs, from the Q4 release that first prints it
for fy, q in ((2023, "Q4 FY23"), (2024, "Q4 FY24"), (2025, "Q4 FY25"), (2026, "Q4 FY26")):
    rc = recon(R[q], 2)
    assert rc["gaap"][1][0] == IS[fy][fy]["eps"], fy
    CO_FY[fy] = dict(eps=rc["ng"][1][0], gaap=rc["gaap"][1][0], oi_k=rc["oi_ng"][1][0] * 1000, oi_gaap_k=rc["oi_gaap"][1][0] * 1000,
                     items=[[lab, v[0]] for lab, v in rc["items"]], rows=[rc["gaap"][0], rc["ng"][0], rc["oi_ng"][0]], src=REL[q][0],
                     pub=REL[q][2], q=q)
assert [CO_FY[y]["eps"] for y in CO_FY] == [3.54, 3.31, 2.13, 2.72]
EPS_BASIS = ("fiscal 2022 at GAAP $2.83, as its non-GAAP measure still removes the amortization of the East China acquired intangibles ('"
             + AMORT22 + "', Q4 FY22 release; the non-GAAP $2.96 shown only), as in fiscal 2015-2021; the amortization ends with fiscal "
             "2022 ('" + LAP23 + "', Q1 FY23 release; '" + LAP23Q4 + "', Q4 FY23 release), and from fiscal 2023 every line of each release's "
             "reconciliation is an item the company lists as non-recurring (restructuring and impairments, gains on sales of assets and of "
             "the China retail operations, litigation settlements, transaction, transition and transformation costs, a discrete tax item; "
             "asserted quarter by quarter), so the company's non-GAAP EPS is its figure excluding listed one-offs and the ACN rule decided "
             "in 2008 applies again (FY23 $3.54, FY24 $3.31, FY25 $2.13, FY26 $2.72 against GAAP $3.58, $3.31, $1.63, $2.21)")



def basis_text(fy):
    """The EPS-basis words a vintage of fiscal year fy carries: only what was public by its 10-K (no later release or figure)."""
    t = ("fiscal 2022 at GAAP $2.83, as its non-GAAP measure still removes the amortization of the East China acquired intangibles ('"
         + AMORT22 + "', Q4 FY22 release; the non-GAAP $2.96 shown only), as in fiscal 2015-2021")
    if fy == 2022:
        return t
    yrs = [y for y in CO_FY if y <= fy]
    return (t + "; the amortization ends with fiscal 2022 ('" + LAP23 + "', Q1 FY23 release; '" + LAP23Q4 + "', Q4 FY23 release), and "
            "from fiscal 2023 every line of each release's reconciliation is an item the company lists as non-recurring (asserted quarter "
            "by quarter), so the company's non-GAAP EPS is its figure excluding listed one-offs and the ACN rule decided in 2008 applies "
            "again (" + ", ".join(f"FY{y % 100:02d} ${CO_FY[y]['eps']:.2f}" for y in yrs) + " against GAAP "
            + ", ".join(f"${CO_FY[y]['gaap']:.2f}" for y in yrs) + ")")


# one-off test for fiscal 2022 (GAAP): the per-share items its Q4 release lists (the transaction and integration line, which holds the
# recurring amortization, left out, as in 2014-2021)
ONE_OFF = {}
rc22 = recon(R["Q4 FY22"], 2)
its = [[lab, v[0]] for lab, v in rc22["items"] if lab != "Transaction and integration-related costs" and v[0] != 0.0]
lo = [[lab, v[0]] for lab, v in rc22["items"] if lab == "Transaction and integration-related costs"][0]
assert abs(rc22["gaap"][1][0] + sum(v[0] for _l, v in rc22["items"]) - rc22["ng"][1][0]) <= 0.011
net = round(sum(v for _l, v in its), 2)
ONE_OFF[2022] = dict(items=its, rows=[rc22["gaap"][0], rc22["ng"][0]], net_per_share=net, eps_gaap=2.83, eps_without=round(2.83 + net, 2),
                     share_of_eps_without_pct=r1(abs(net) / (2.83 + net) * 100), source=REL["Q4 FY22"][0], left_out=lo,
                     basis=("per share, as the Q4 FY22 release's reconciliation lists the items (the transaction and integration line, "
                            "which holds the recurring amortization of the East China acquired intangibles, left out)"))
assert abs(net) < (2.83 + net) / 2 and IS[2022][2022]["eps"] == 2.83

# ── vintages ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
OPEN = "Our fiscal year ends on the Sunday closest to September 30."
COMP = "Our primary competitors for coffee beverage sales are specialty coffee retailers and shops."
QSR = ("We continue to experience direct competition from large competitors in the quick-service restaurant sector and the ready-to-drink "
       "coffee beverage market, in addition to both well-established and start-up companies in many international markets")
LISTING = "Formed in 1985, Starbucks Corporation’s common stock trades on the Nasdaq Global Select Market (“Nasdaq”) under the symbol “SBUX.”"
DIVPOL = {**{fy: "Future decisions to pay comparable cash dividends continue to be at the discretion of the Board and will be dependent on "
                 "our operating performance, financial condition, capital expenditure requirements and other factors that the Board "
                 "considers relevant." for fy in (2022, 2023)},
          **{fy: "Future decisions to pay comparable cash dividends to those paid in the past continue to be at the discretion of the "
                 "Board and will be dependent on our operating performance, financial condition, capital expenditure requirements and "
                 "other factors that the Board considers relevant." for fy in (2024, 2025, 2026)}}
CLOUD_Q = {fy: "Many of our information technology systems (whether cloud-based or hosted in proprietary servers)" for fy in (2022, 2023, 2024)}
ECOM_Q = {2023: "growth in online, e-commerce, delivery, mobile ordering and the in-store experience"}
CLIMATE_Q = {fy: "regulations and associated costs to limit carbon dioxide and other greenhouse gas emissions" for fy in (2022, 2023)}
AI_Q = {2023: "The rapid evolution and increased adoption of artificial intelligence technologies may intensify our cybersecurity risks.",
        2024: "the technologies and artificial intelligence tools we are incorporating into certain aspects of our operations may not "
              "generate the intended efficiencies and may impact our business results",
        2025: "if we do not continuously strengthen our capabilities in marketing, data analytics (including artificial intelligence and "
              "machine learning) and innovation",
        2026: "including the use of artificial intelligence to enhance our digital and drive-thru channels"}
GEN24 = "fictitious media content (such as content produced by generative artificial intelligence or bad actors)"
OBESITY = "there is increasing consumer awareness of health risks, including obesity"
GLP1_Q = {2024: "Changes in diet (whether due to changes in consumer behavior and eating habits, use of weight-loss drugs, or other factors) "
                "could also influence the demand for our offerings and materially harm our business and results of operations.",
          2025: "Shifts in consumer behavior, including dietary changes or use of weight-loss drugs, may also impact sales.",
          2026: "Shifts in consumer behavior, including increased focus on wellness, nutrition, functional ingredients, or "
                "weight-management products and services (such as widespread use of targeted weight-loss medications) may also impact sales."}
GLP1_HEAD = {2024: "Evolving consumer preferences and tastes, as well as adverse public or medical opinions about the health effects of "
                   "consuming our products, may adversely affect our business.",
             2026: "Evolving consumer preferences and tastes, as well as adverse public or medical opinions about the health effects of "
                   "consuming our products, may adversely affect our business."}
WORDS = {}
for fy in TENK:
    for s in ((OPEN, COMP, QSR, DIVPOL[fy]) + tuple(x for x in (CLOUD_Q.get(fy), ECOM_Q.get(fy), CLIMATE_Q.get(fy), AI_Q.get(fy),
                                                                 GLP1_Q.get(fy), GLP1_HEAD.get(fy)) if x)):
        quote(K[fy], s)
    quote(K[fy], LISTING)
    t = text(K[fy]).lower()
    WORDS[fy] = {w: t.count(w) for w in ("cyclical", "cloud", "e-commerce", "ecommerce", "amazon", "streaming", "greenhouse",
                                         "oil and gas", "electric vehicle", "crypto", "bitcoin", "blockchain", "digital currenc",
                                         "generative", "artificial intelligence", "glp-1", "weight-loss", "obesity")}
    for w in ("cyclical", "ecommerce", "amazon", "streaming", "oil and gas", "electric vehicle", "crypto", "bitcoin", "blockchain",
              "digital currenc", "glp-1"):
        assert WORDS[fy][w] == 0, (fy, w)      # none of these words appears in a 10-K of the range (asserted)
    assert WORDS[fy]["cloud"] == (1 if fy <= 2024 else 0) and WORDS[fy]["e-commerce"] == (fy == 2023), fy
    assert WORDS[fy]["generative"] == (fy == 2024) and (WORDS[fy]["artificial intelligence"] > 0) == (fy >= 2023), fy
    assert WORDS[fy]["weight-loss"] == (fy >= 2024) and (WORDS[fy]["obesity"] > 0) == (fy <= 2024), fy
    assert (WORDS[fy]["greenhouse"] > 0) == (fy <= 2024), fy
quote(K[2022], OBESITY)
quote(K[2024], GEN24)
CLIMATE_Q[2024] = quote(K[2024], "greenhouse gas emissions")


def theme_reads(fy):
    """Each live theme read on the vintage 10-K's own words (text only)."""
    eco = (f"the FY{fy} 10-K's one e-commerce word is Starbucks' own channel ('{ECOM_Q[fy]}')" if fy in ECOM_Q else
           f"the FY{fy} 10-K contains neither 'e-commerce' nor 'ecommerce' (asserted)")
    ai = (f"the FY{fy} 10-K's artificial intelligence words are about Starbucks' own systems and risks ('{AI_Q[fy]}'"
          + (f"; '{GEN24}'" if fy == 2024 else "") + ")" if fy in AI_Q else f"the FY{fy} 10-K contains no 'artificial intelligence' (asserted)")
    glp = (f"the FY{fy} 10-K names weight-loss drugs among the shifts in diet that can reduce demand for its offerings ('{GLP1_Q[fy]}'): "
           "company-acknowledged, so GLP1 is on the watch list, with no market read (the PEP GLP1 rule; text only)" if fy in GLP1_Q else
           f"the FY{fy} 10-K names no GLP-1 drug or weight-loss medication (its health words are '{OBESITY}', a reputational risk, not "
           "a weight-loss drug: the PEP GLP1 rule), so GLP1, scoped to snacks and beverages, stays off the watch list")
    return {
        "CLOUD": (f"the FY{fy} 10-K's one cloud word is about Starbucks' own information technology systems ('{CLOUD_Q[fy]} ...'): "
                  "Starbucks uses cloud services and sells no on-premise hardware, storage, databases or data-center outsourcing, so out "
                  "of scope" if fy in CLOUD_Q else
                  f"the FY{fy} 10-K does not contain the word cloud (asserted): Starbucks sells no on-premise hardware, storage, databases or "
                  "data-center outsourcing, so out of scope"),
        "ECOMMERCE": (eco + f"; Starbucks' primary competitors are coffee shops and quick-service restaurants ('{COMP}'): a coffee "
                      "house's handcrafted beverages are not the goods e-commerce displaces from physical retail, so out of scope (as read "
                      "in 2014-2021)"),
        "STREAMING": (f"no FY{fy} 10-K contains the word streaming (asserted): a coffee retailer is not the linear television network or "
                      "pay-television bundle the theme's scope names"),
        "ENERGY_TRANSITION": ((f"the FY{fy} 10-K's climate words are about its operating costs ('{CLIMATE_Q[fy]}')" if fy in CLIMATE_Q else
                               f"the FY{fy} 10-K contains no greenhouse words (asserted)") +
                              "; Starbucks holds no oil, gas or coal reserves and no refinery, so out of scope"),
        "EV": (f"no FY{fy} 10-K contains 'electric vehicle' (asserted): Starbucks makes no internal-combustion powertrain or auto part "
               "and runs no fuel retail, so out of scope"),
        "CRYPTO": (f"no FY{fy} 10-K contains crypto, bitcoin, blockchain or digital currency (asserted): Starbucks is a coffee retailer, not "
                   "the payments network, bank, exchange or remittance business the theme's scope names, so out of scope"),
        "GENAI": (ai + ": a coffee retailer sells no software seat, IT service or BPO hour, professional information, search, education "
                  "content or other product the theme's scope names, so out of scope"),
        "GLP1": glp,
    }


def segments(fy):
    path = K[fy]
    hdr = "(in millions) | North America | International | ChannelDevelopment | Corporate and Other | Total"
    ls = lines(path)
    cur = IS[fy][fy]["revenue_k"]
    for i0 in [i for i, ln in enumerate(ls) if ln == hdr]:
        revs = [ln for ln in ls[i0:i0 + 25] if label(ln) == "Total net revenues" and len(cells(ln)) == 5]
        if revs and abs(cells(revs[0])[-1] * 1000 - cur) < 1:
            break
    else:
        raise AssertionError(fy)
    note(path, ls[i0])
    note(path, revs[0])
    prev = next(ln for ln in ls[i0 + 1:] if label(ln) == "Total net revenues" and len(cells(ln)) == 5
                and abs(cells(ln)[-1] * 1000 - IS[fy][fy - 1]["revenue_k"]) < 1)
    note(path, prev)
    cv, pv = cells(revs[0]), cells(prev)
    assert abs(sum(cv[:-1]) - cv[-1]) < 0.2, fy
    names = ["North America", "International", "Channel Development"]
    groups = [[names[i], round(cv[i] / 1000, 4), r1(pct(pv[i], cv[i]))] for i in range(3)]
    return sorted(groups, key=lambda g: -g[1]), [revs[0], prev]


def cash_flow(fy):
    path = K[fy]
    a = "CONSOLIDATED STATEMENTS OF CASH FLOWS"
    cfo = row(path, ("Net cash provided by operating activities", "Net cash provided by/(used in) operating activities"), 3, after=a)
    cap = row(path, "Additions to property, plant and equipment", 3, after=a)
    rep = row(path, "Repurchase of common stock", 3, after=a)
    dvp = row(path, "Cash dividends paid", 3, after=a)
    return cfo, cap, rep, dvp


def div_declared(fy):
    ln = [ln for ln in lines(K[fy]) if ln.startswith("Cash dividends declared, $")][-1]
    note(K[fy], ln)
    return ln, float(re.match(r"Cash dividends declared, \$(\d+\.\d+) per share", ln).group(1))


def vintage(fy, prev):
    sid, pub = KID[fy], KPUB[fy]
    keep = list(range(fy - 9, fy + 1))
    eps, eps_src, eps_pub, rev, rev_src, sh, sh_src, notes = {}, {}, {}, {}, {}, {}, {}, {}
    for y in keep:
        ys = str(y)
        if y in IS[fy]:                     # the year from this 10-K (the latest filing that reports it)
            e = IS[fy][y]["eps"]
            eps_src[ys], eps_pub[ys] = sid, pub
            if y in CO_FY:                  # the company's figure excluding listed one-offs, from the Q4 release that first printed it
                c = CO_FY[y]
                assert e == c["gaap"], (fy, y)
                e, eps_src[ys], eps_pub[ys] = c["eps"], c["src"], c["pub"]
                notes[ys] = (f"FY{y % 100:02d} ${c['eps']:.2f}, the company's non-GAAP EPS, which excludes only listed one-offs ("
                             + "; ".join(f"{lab} {v:+.2f}" for lab, v in c["items"]) + f"; {c['q']} release; GAAP ${c['gaap']:.2f})")
            elif ys in prev["eps_normalized"]:
                assert e == prev["eps_normalized"][ys], (fy, y, e, prev["eps_normalized"][ys])
            eps[ys] = e
            rev[ys] = round(IS[fy][y]["revenue_k"] / 1e6, 6)
            rev_src[ys] = sid
            sh[ys], sh_src[ys] = round(IS[fy][y]["diluted_shares_k"] / 1000, 3), sid
        else:                                 # carried from the latest earlier vintage
            eps[ys], eps_src[ys], eps_pub[ys] = prev["eps_normalized"][ys], prev["eps_sources"][ys], prev["eps_published"][ys]
            if ys in prev.get("eps_notes", {}):
                notes[ys] = prev["eps_notes"][ys]
            rev[ys], rev_src[ys] = prev["revenue_usd_b"][ys], prev["revenue_sources"][ys]
            sh[ys], sh_src[ys] = prev["diluted_shares_m"][ys], prev["shares_sources"][ys]
    st = IS[fy][fy]
    if fy in CO_FY:
        oi = CO_FY[fy]["oi_k"]
        om_note = (f"FY{fy % 100:02d} non-GAAP operating income (excluding listed one-offs) ${oi / 1000:,.1f}M / revenue "
                   f"${st['revenue_k'] / 1000:,.1f}M ({CO_FY[fy]['q']} release's reconciliation; GAAP {st['op_k'] / st['revenue_k'] * 100:.2f}%)")
    else:
        oi = st["op_k"]
        om_note = f"FY{fy % 100:02d} operating income ${oi / 1000:,.1f}M / revenue ${st['revenue_k'] / 1000:,.1f}M (FY{fy} 10-K; GAAP)"
    om = r2(oi / st["revenue_k"] * 100)
    groups, seg_rows = segments(fy)
    cfo, cap, rep, dvp = cash_flow(fy)
    dv_ln, dv = div_declared(fy)
    pre_k, tax_k = st["pretax_k"], st["tax_k"]
    adj = sorted(notes)
    prev_stores = STORES_K[fy - 1][1] if fy - 1 in STORES_K else prev["prev_fy_stores"]
    w53 = [y for y in (2016, 2021) if str(y) in eps]
    v = dict(published=pub, sources=[sid] + sorted({*eps_src.values(), *rev_src.values(), *sh_src.values()} - {sid},
                                                   key=lambda s: int(s[2:])),
             fy_label=f"FY{fy % 100:02d}", company="Starbucks Corporation", exchange="Nasdaq",
             fiscal_year="ends on the Sunday closest to September 30", kind="DURABLE",
             why=(f"'{OPEN}' '{COMP}' '{QSR} ...' (FY{fy} 10-K); DURABLE: the 10-K does not call the business cyclical "
                  "(the word does not appear in it)"),
             business_line="specialty coffee: company-operated and licensed stores, packaged coffee and tea, ready-to-drink beverages",
             eps_normalized=eps, eps_sources=eps_src, eps_published=eps_pub, eps_notes=notes, revenue_usd_b=rev,
             revenue_sources=rev_src, diluted_shares_m=sh, shares_sources=sh_src,
             normalization=("diluted EPS before the cumulative effect of an accounting change, each year from the latest filing that "
                            "reports it (the 10-K reserves Item 6, so its three statement years, the earlier years carried), on the AS_OF "
                            "share basis; " + " and ".join(f"FY{int(y) % 100:02d}" for y in adj) + " at the company's figures excluding "
                            "listed one-offs (the ACN rule, as decided in 2008), GAAP otherwise; " + basis_text(fy) + "; fiscal "
                            + " and ".join(str(y) for y in w53) + (" are 53-week years" if len(w53) > 1 else " is a 53-week year")
                            + ", as published"),
             margin_signal_name="Operating margin change",
             prev_fy_op_margin=om, prev_fy_op_margin_note=om_note,
             prev_fy_sales_growth=r1(pct(IS[fy][fy - 1]["revenue_k"], st["revenue_k"])), prev_fy_comps=COMPS_K[fy][1],
             prev_fy_stores=STORES_K[fy][1], prev_fy_stores_growth=r1(pct(prev_stores, STORES_K[fy][1])),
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
             rows=dict(statement=IS[fy]["rows"], comps=COMPS_K[fy][0], stores=STORES_K[fy][0], segments=seg_rows, cfo=cfo[0],
                       capex=cap[0], repurchase=rep[0], dividends_paid=dvp[0], dividends_declared=dv_ln),
             listing_quote=LISTING, published_note=f"FY{fy} 10-K", theme_reads=theme_reads(fy))
    if fy in GLP1_Q:
        v["glp1_acknowledged"] = dict(doc=f"FY{fy} 10-K", risk_quote=GLP1_Q[fy], heading=GLP1_HEAD.get(fy))
    return v


V = []
PREV = V21
for fy in TENK:
    V.append(vintage(fy, PREV))
    PREV = V[-1]
for v in V:
    assert len(v["eps_normalized"]) == 10

# ── prints: each earnings release's statement of earnings, reconciliation, comparable store sales, store data and balance sheet ───────
QUARTERS = list(REL)
STMT = "CONSOLIDATED STATEMENTS OF EARNINGS"
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
REL_DATA = {}
COMPS_RE = re.compile(r"Global comparable (?:store|coffeehouse) sales (increased|declined) (\d+(?:\.\d)?)%")
for q in QUARTERS:
    path = R[q]
    g = lambda lab, n=2: row(path, lab, n, after=STMT)
    d = dict(sales=g("Total net revenues"), op=g("Operating income"), eps=g("Net earnings per common share - diluted"),
             shares=g("Weighted avg. shares outstanding - diluted"))
    ls = lines(path)
    i_st = next(i for i, ln in enumerate(ls) if ln == STMT)
    assert ls[i_st + 2] == "Quarter Ended | Quarter Ended", (q, ls[i_st + 2])
    d["period"] = note(path, ls[i_st + 3])
    tot = next(ln for ln in ls if ln.startswith("Total Company | "))
    note(path, tot)
    d["stores"] = (tot, cells(tot)[-2:])
    m = COMPS_RE.search(text(path))
    quote(path, m.group(0))
    c = float(m.group(2)) if "." in m.group(2) else int(m.group(2))
    d["comps"] = (m.group(0), c * (-1 if m.group(1) == "declined" else 1))
    d["recon"] = recon(path, 1)
    d["cash"] = row(path, "Cash and cash equivalents", 2)
    d["sti"] = [row(path, "Short-term investments", 2)]
    d["ltd"] = [row(path, lab, 2) for lab in ("Long-term debt", "Current portion of long-term debt", "Short-term debt")
                if any(label(ln) == lab and len(cells(ln)) >= 2 for ln in ls)]
    REL_DATA[q] = d

PERIOD_END = {"Q1 FY22": "2022-01-02", "Q2 FY22": "2022-04-03", "Q3 FY22": "2022-07-03", "Q4 FY22": "2022-10-02",
              "Q1 FY23": "2023-01-01", "Q2 FY23": "2023-04-02", "Q3 FY23": "2023-07-02", "Q4 FY23": "2023-10-01",
              "Q1 FY24": "2023-12-31", "Q2 FY24": "2024-03-31", "Q3 FY24": "2024-06-30", "Q4 FY24": "2024-09-29",
              "Q1 FY25": "2024-12-29", "Q2 FY25": "2025-03-30", "Q3 FY25": "2025-06-29", "Q4 FY25": "2025-09-28",
              "Q1 FY26": "2025-12-28", "Q2 FY26": "2026-03-29", "Q3 FY26": "2026-06-28", "Q4 FY26": "2026-09-27"}
for q, iso in PERIOD_END.items():
    y, m, dd = iso.split("-")
    assert re.match(rf"{MON[int(m) - 1]} {int(dd)}, ?{y} \| ", REL_DATA[q]["period"]), (q, REL_DATA[q]["period"])

BP = {p["quarter"]: p for p in BASE["prints"]}
PREV_Q = {q: QUARTERS[i - 1] for i, q in enumerate(QUARTERS) if i}
PREV_Q["Q1 FY22"] = "Q4 FY21"
YA = {q: QUARTERS[i - 4] for i, q in enumerate(QUARTERS) if i >= 4}
for q in ("Q1 FY22", "Q2 FY22", "Q3 FY22", "Q4 FY22"):
    YA[q] = q[:3] + "FY21"
RELDAY = {**{p["quarter"]: p["release"] for p in BASE["prints"]}, **{q: v[3] for q, v in REL.items()}}


def next_print(q):
    """The next quarter's print and the month its year-ago release came in (a point-in-time expectation, not the actual date)."""
    qn, fy = int(q[1]), int(q[-2:])
    nq, nfy = qn % 4 + 1, fy + (1 if qn == 4 else 0)
    ya = f"Q{nq} FY{nfy - 1:02d}"
    return f"Q{nq} FY{nfy:02d} print ({RELDAY[ya].split()[0]})"


Q4FY22_W = quote(R["Q4 FY22"], "Net revenues for the North America segment grew 6% (15% on a 13-week basis) over Q4 FY21")
NOTES = {
    "Q4 FY22": (f"a 13-week quarter against the 14-week Q4 FY21, as published ('{Q4FY22_W} ...')"),
    "Q1 FY23": ("the company's non-GAAP figures from fiscal 2023 (they exclude only listed one-offs); the year-ago quarter's non-GAAP "
                "figures, as this release reconciles them, still remove the East China amortization"),
    "Q2 FY23": "the year-ago quarter's non-GAAP figures, as this release reconciles them, still remove the East China amortization",
    "Q3 FY23": "the year-ago quarter's non-GAAP figures, as this release reconciles them, still remove the East China amortization",
    "Q4 FY23": "the year-ago quarter's non-GAAP figures, as this release reconciles them, still remove the East China amortization",
    "Q1 FY25": f"the release reconciles no EPS or operating income: no item is listed, so the company's figures are GAAP ('{Q1FY25_NONE}')",
    "Q3 FY26": ("'" + quote(R["Q3 FY26"], "In April, Starbucks completed the previously announced transaction with funds managed by Boyu "
                "Capital to operate Starbucks retail business in China") + "' (the China retail operations a licensee from the closing, in "
                "the figures as published; the net gain on the divestiture excluded as a listed one-off)"),
    "Q4 FY26": "the China retail operations a licensee, as published, against a year-ago quarter in which they were company-operated",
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
    oig, oig0 = d["op"][1][0] * 1000, d["op"][1][1] * 1000
    epsg, epsg0 = d["eps"][1][0], d["eps"][1][1]
    ya_eps = REL_DATA[ya]["eps"][1][0] if ya in REL_DATA else BP[ya]["raw"]["eps_gaap"]
    assert ya_eps == epsg0, (q, "year-ago EPS", ya_eps, epsg0)
    rc = d["recon"]
    company = fy >= 2023
    if company and rc:
        assert rc["gaap"][1] == [epsg, epsg0] and [x * 1000 for x in rc["oi_gaap"][1]] == [oig, oig0], q
        oi, oi0 = rc["oi_ng"][1][0] * 1000, rc["oi_ng"][1][1] * 1000
        eps, eps0 = rc["ng"][1]
        ya_rc = REL_DATA[ya]["recon"] if ya in REL_DATA else None
        if ya_rc:       # the year-ago non-GAAP figures equal the year-ago release's
            assert ya_rc["ng"][1][0] == eps0 and abs(ya_rc["oi_ng"][1][0] * 1000 - oi0) <= 0.5, (q, "year-ago non-GAAP")
        else:
            assert ya == "Q1 FY24" or ya in REL_DATA and REL_DATA[ya]["recon"] is None or eps0 == epsg0, (q, ya)
        items = [lab for lab, v in rc["items"] if v[0] != 0.0]
        basis = ("the company's figures excluding listed one-offs (" + ("; ".join(items) if items else "no item in the quarter")
                 + (f"; the year-ago quarter's items as this release reconciles them" if any(v[1] != 0.0 for _l, v in rc["items"]) else "")
                 + ")")
    else:
        oi, oi0, eps, eps0 = oig, oig0, epsg, epsg0
        basis = "GAAP" if not company else "the company's figures (no item listed in the quarter or the year-ago quarter)"
        if company:
            assert q == "Q1 FY25" and REL_DATA["Q1 FY24"]["recon"]["ng"][1][0] == REL_DATA["Q1 FY24"]["recon"]["gaap"][1][0], q
    stores, stores0 = d["stores"][1]
    comps = d["comps"][1]
    om, om0 = oi / sales * 100, oi0 / sales0 * 100
    omg, omg0 = oig / sales * 100, oig0 / sales0 * 100
    usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
    cash = d["cash"][1][0] + sum(x[1][0] for x in d["sti"])
    debt = sum(x[1][0] for x in d["ltd"])
    st_debt = [x for x in d["ltd"] if label(x[0]) == "Short-term debt" and x[1][0]]
    raw = dict(sales_k=sales, sales_prior_k=sales0, sales_prev_q_k=prev_q, op_income_k=oi, op_income_prior_k=oi0,
               op_income_gaap_k=oig, op_income_gaap_prior_k=oig0, stores=stores, stores_prior=stores0, eps=eps, eps_prior=eps0,
               eps_gaap=epsg, eps_gaap_prior=epsg0)
    prv_src = REL[pq][0] if pq in REL else BP[pq]["source"]
    ex = basis != "GAAP" and (oi != oig or oi0 != oig0 or eps != epsg or eps0 != epsg0)
    rows = dict(sales=d["sales"][0], op=d["op"][0], eps=d["eps"][0], shares=d["shares"][0], stores=d["stores"][0],
                comps=d["comps"][0], period=d["period"], cash=[d["cash"][0]] + [x[0] for x in d["sti"]], debt=[x[0] for x in d["ltd"]])
    if rc and company:
        rows["reconciliation"] = [rc["oi_gaap"][0], rc["oi_ng"][0], rc["gaap"][0], rc["ng"][0]]
    if acc_t[11:] < "09:30":
        rt = f"before the open on {day}: 8-K accepted {acc_t} ET; public before the open of {pub}"
    else:
        rt = f"after the close on {day}: 8-K accepted {acc_t} ET; public before the open of the next trading day {pub}"
    p = dict(quarter=q, fy=fy, q=qn, published=pub, source=sid, release=day, release_time=rt, period_end=PERIOD_END[q], raw=raw, rows=rows,
             sales_prev_q_row={"source": prv_src, "row": REL_DATA[pq]["sales"][0] if pq in REL_DATA else BP[pq]["rows"]["sales"]},
             extra_sources=[prv_src],
             sales_b=round(sales / 1e6, 4), sales_pct=r1(pct(sales0, sales)), seq_pct=r1(pct(prev_q, sales)),
             comps_pct=comps, comps_quote=d["comps"][0],
             stores=int(stores), stores_pct=r1(pct(stores0, stores)),
             op_margin=r2(om), op_margin_prior=r2(om0), op_margin_bp=r1((om - om0) * 100), basis=basis,
             eps_q=eps, eps_q_prior=eps0, eps_pct=r1((eps - eps0) / abs(eps0) * 100),
             diluted_shares_m=round(d["shares"][1][0], 3),
             cash_b=round(cash / 1e3, 4), debt_b=round(debt / 1e3, 4),
             sales_note=(f"total net revenues ${sales / 1000:,.1f}M vs ${sales0 / 1000:,.1f}M a year earlier, ${prev_q / 1000:,.1f}M the "
                         "quarter before"),
             comps_note=f"consolidated comparable store sales {comps:+g}% (the release's highlights: '{d['comps'][0]}')",
             stores_note=f"stores open {int(stores):,} vs {int(stores0):,} a year earlier (the release's store data)",
             eps_note=(f"diluted EPS {usd(eps)} vs {usd(eps0)} excluding listed one-offs (GAAP {usd(epsg)} vs {usd(epsg0)})" if ex
                       else f"diluted EPS {usd(eps)} vs {usd(eps0)} (GAAP)"),
             margin_note=(f"operating margin {om:.2f}% vs {om0:.2f}% excluding listed one-offs (GAAP {omg:.2f}% vs {omg0:.2f}%)" if ex
                          else f"operating margin {om:.2f}% vs {om0:.2f}% (GAAP)"),
             shares_note=f"diluted shares {d['shares'][1][0]:,.1f}M",
             debt_note=("debt ${:.3f}B (long-term debt".format(debt / 1e3) + (", its current portion" if len(d["ltd"]) > 1 else "")
                        + (" and short-term debt" if st_debt else "") + " in the balance sheet)"),
             next_print=next_print(q))
    if q in NOTES:
        p["note"] = NOTES[q]
    PRINTS.append(p)

# the Q4 prints' full years (each extends the history from its release until the 10-K)
FY_COMPS_Q = {2022: "Global comparable store sales increased 8%", 2023: "Global comparable store sales increased 8%",
              2024: "Global comparable store sales declined 2%", 2025: "Global comparable store sales declined 1%",
              2026: "Global comparable coffeehouse sales increased 6.2%"}
for q, fy in (("Q4 FY22", 2022), ("Q4 FY23", 2023), ("Q4 FY24", 2024), ("Q4 FY25", 2025), ("Q4 FY26", 2026)):
    path = R[q]
    g = lambda lab: row(path, lab, 2, after="Year Ended | Year Ended")
    d = {k: g(lab) for k, lab in (("sales", "Total net revenues"), ("op", "Operating income"), ("pre", "Earnings before income taxes"),
                                  ("tax", "Income tax expense"), ("eps", "Net earnings per common share - diluted"),
                                  ("sh", "Weighted avg. shares outstanding - diluted"))}
    s, s0 = d["sales"][1][0] * 1000, d["sales"][1][1] * 1000
    p = next(x for x in PRINTS if x["quarter"] == q)
    epsg, oig = d["eps"][1][0], d["op"][1][0] * 1000
    fyq = quote(path, FY_COMPS_Q[fy])
    i_full = text(path).index("Full Fiscal Year") if fy >= 2024 else 0
    assert text(path).find(fyq, i_full) >= 0, fy
    comps = float(re.search(r"(\d+(?:\.\d)?)%", fyq).group(1)) * (-1 if "declined" in fyq else 1)
    assert comps == COMPS_K[fy][1], fy
    if fy in CO_FY:
        c = CO_FY[fy]
        eps, oi = c["eps"], c["oi_k"]
        nn = (f"FY{fy % 100:02d} ${eps:.2f}, the company's non-GAAP EPS from the {q} release, which excludes only listed one-offs ("
              + "; ".join(f"{lab} {v:+.2f}" for lab, v in c["items"]) + f"; GAAP ${epsg:.2f})")
        onote = (f"FY{fy % 100:02d} non-GAAP operating income ${oi / 1000:,.1f}M / revenue ${s / 1000:,.1f}M ({q} release's reconciliation; "
                 f"GAAP {oig / s * 100:.2f}%)")
    else:
        eps, oi = epsg, oig
        nn = (f"FY{fy % 100:02d} diluted EPS ${eps:.2f} from the {q} release (GAAP; the release's non-GAAP $2.96 also removes the "
              "recurring amortization of the East China acquired intangibles, shown only)")
        onote = f"FY{fy % 100:02d} operating income ${oi / 1000:,.1f}M / revenue ${s / 1000:,.1f}M ({q} release; GAAP)"
    p["fy_actual"] = dict(fy=fy, fy_label=f"FY{fy % 100:02d}", eps_normalized=eps, revenue_usd_b=round(s / 1e6, 6),
                          diluted_shares_m=round(d["sh"][1][0], 3), normalization_note=nn,
                          op_margin=r2(oi / s * 100), op_margin_note=onote,
                          pretax_margin=r2(d["pre"][1][0] * 1000 / s * 100),
                          pretax_margin_note=f"FY{fy % 100:02d} earnings before income taxes ${d['pre'][1][0]:,.1f}M / revenue ${s / 1000:,.1f}M ({q} release; GAAP)",
                          sales_growth=r1(pct(s0, s)), comps=float(comps), stores=p["raw"]["stores"],
                          stores_growth=r1(pct(p["raw"]["stores_prior"], p["raw"]["stores"])),
                          tax_rate=round(d["tax"][1][0] / d["pre"][1][0], 3),
                          tax_note=f"FY{fy % 100:02d} income taxes ${d['tax'][1][0]:,.1f}M / pre-tax ${d['pre'][1][0]:,.1f}M",
                          rows=[d[k][0] for k in ("sales", "op", "pre", "tax", "eps", "sh")] + [fyq])
    # each Q4 release's year equals the 10-K that follows
    assert abs(IS[fy][fy]["revenue_k"] - s) <= 0.5 and STORES_K[fy][1] == p["raw"]["stores"], (fy, "Q4 vs 10-K")
    assert IS[fy][fy]["eps"] == epsg and abs(IS[fy][fy]["op_k"] - oig) <= 0.5, (fy, "Q4 vs 10-K")
    assert abs(IS[fy][fy]["diluted_shares_k"] / 1000 - d["sh"][1][0]) < 0.05, (fy, "Q4 shares vs 10-K")
    assert abs(IS[fy][fy]["pretax_k"] - d["pre"][1][0] * 1000) <= 0.5, (fy, "Q4 pre-tax vs 10-K")

# ── guides ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
GUIDES = []


def guide(q, fy, **fields):
    if q in REL:
        sid, acc, pub, day, acc_t = REL[q]
        path, name = R[q], f"{q} release"
    elif q in TENK:            # the 10-K's MD&A outlook words
        sid, pub, path, name = KID[q], KPUB[q], K[q], f"the FY{q} 10-K"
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


CALL = lambda q, fy, at: (f"The company will discuss fiscal year {fy} financial targets during its {q} earnings conference call starting "
                          f"today at {at}.")
OE = "the targets given on the call and the website only (not filed)"
NOFIELD = "no figure in the release: the last full year's EPS stands and BASE is the latest quarter's revenue growth"
# fiscal 2022 (the Q4 FY21 release's call words and the FY2021 10-K's margin words are in the base sheet)
guide("Q1 FY22", 2022, outlook_elsewhere=OE, outlook_elsewhere_quote=CALL("Q1 FY22", 2022, "2:00 p.m. Pacific Time"), note=NOFIELD)
guide("Q2 FY22", 2022, outlook_elsewhere=OE, outlook_elsewhere_quote=CALL("Q2 FY22", 2022, "2:00 p.m. Pacific Time"), note=NOFIELD)
guide("Q3 FY22", 2022, withdrawn=["eps_guide", "rev_guide_pct"],
      withdrawn_quote="The company's guidance remains suspended for the balance of this fiscal year.",
      note=("the first filing that states the fiscal 2022 guidance suspended (the suspension itself was given on the Q2 FY22 call, not "
            "filed): the existing 'withdrawn' rule; no fiscal 2022 figure was ever filed, so nothing changes"))
# fiscal 2023
guide("Q4 FY22", 2023, outlook_elsewhere="the targets introduced at the 2022 Investor Day and given on the call (not filed)",
      outlook_elsewhere_quote=("The company will discuss fiscal year 2023 financial targets, originally introduced at Starbucks 2022 Investor "
                               "Day, during its Q4 FY22 and Full Year earnings conference call starting today at 2:00 p.m. Pacific Time."),
      note=NOFIELD)
guide("Q1 FY23", 2023, eps_words="the fiscal 2023 guidance reaffirmed (words: the guidance itself was never filed)",
      eps_words_quote="Company Reaffirms 2023 Full Year Guidance",
      outlook_elsewhere=OE, outlook_elsewhere_quote=CALL("Q1 FY23", 2023, "2:00 p.m. Pacific Time"), note=NOFIELD)
guide("Q2 FY23", 2023, outlook_elsewhere=OE, outlook_elsewhere_quote=CALL("Q2 FY23", 2023, "2:00 p.m. Pacific Time"), note=NOFIELD)
guide("Q3 FY23", 2023, outlook_elsewhere=OE, outlook_elsewhere_quote=CALL("Q3 FY23", 2023, "2:00 p.m. Pacific Time"), note=NOFIELD)
# fiscal 2024
guide("Q4 FY23", 2024, outlook_elsewhere=OE,
      outlook_elsewhere_quote=("The company will discuss fiscal year 2024 financial targets during its Q4 FY23 and full year earnings "
                               "conference call starting today at 7:00 a.m. Eastern Time."), note=NOFIELD)
guide(2023, 2024, margin_words="commodity and supply chain inflation to moderate in fiscal 2024, including on operating margin",
      margin_words_quote=("We expect the inflationary pressures on commodities and supply chain that impacted fiscal 2023 to moderate in "
                          "fiscal 2024, relative to the impact on our business and financial metrics, including operating margin"),
      note="words (no field)")
guide("Q1 FY24", 2024, outlook_elsewhere=OE, outlook_elsewhere_quote=CALL("Q1 FY24", 2024, "2:00 p.m. Pacific Time"), note=NOFIELD)
guide("Q2 FY24", 2024, outlook_elsewhere=OE, outlook_elsewhere_quote=CALL("Q2 FY24", 2024, "2:00 p.m. Pacific Time"), note=NOFIELD)
guide("Q3 FY24", 2024, outlook_elsewhere=OE, outlook_elsewhere_quote=CALL("Q3 FY24", 2024, "2:00 p.m. Pacific Time"), note=NOFIELD)
PRE_EPS = quote(O["SB144"], "GAAP earnings per share is $3.31, down 8% over prior year. Non-GAAP earnings per share is also $3.31")
guide("SB144", 2024, eps_guide=[3.31, 3.31],
      eps_basis=("the company's figure excluding listed one-offs (non-GAAP, equal to GAAP), the preliminary estimate for the fiscal year "
                 "just ended read as its guide (the UPS rule)"),
      eps_quote=PRE_EPS, quarter="Q4 FY24", q_rev_growth=[-3.0, -3.0],
      q_rev_quote="consolidated net revenues declined 3% to $9.1 billion",
      note=("a preliminary-results 8-K is no print (the WM and WFC rule): its Q4 FY24 revenue decline is the quarter just ended's guide "
            "(the TMO rule, as for the 8-K of 2008-04-24) and its fiscal 2024 EPS the year just ended's (the UPS rule)"))
SUSP25 = quote(O["SB144"], "Given the company’s ceo transition coupled with the current state of the business, guidance will be suspended "
                           "for the full fiscal year 2025.")
guide("SB144", 2025, withdrawn=["eps_guide", "rev_guide_pct"], withdrawn_quote=SUSP25,
      note="the fiscal 2025 guidance suspended before any was given (the existing 'withdrawn' rule): no fiscal 2025 field")
# fiscal 2025
guide("Q4 FY24", 2025, withdrawn=["eps_guide", "rev_guide_pct"],
      withdrawn_quote=("As stated in our October, 22, 2024 announcement, given the company’s ceo transition coupled with the current "
                       "state of the business, guidance is suspended for full fiscal year 2025."),
      note="the suspension restated (the existing 'withdrawn' rule): no fiscal 2025 field")
for q in ("Q1 FY25", "Q2 FY25", "Q3 FY25"):
    at = "1:15 p.m. Pacific Time" if q == "Q3 FY25" else "2:00 p.m. Pacific Time"
    guide(q, 2025, outlook_elsewhere="results discussed on the call; the guidance stays suspended (no target in the release)",
          outlook_elsewhere_quote=f"The company will discuss its results during its {q} earnings conference call starting today at {at}.",
          note=NOFIELD)
# fiscal 2026 (the Q4 FY25 release states no fiscal 2026 target, read)
NG26 = ("the company's non-GAAP figure, which excludes only listed one-offs from fiscal 2023 (the ACN rule; no GAAP range is published: "
        "'Certain projected non-GAAP financial measures cannot be reconciled to the most comparable GAAP measure without unreasonable "
        "effort.')")
quote(R["Q1 FY26"], "Certain projected non-GAAP financial measures cannot be reconciled to the most comparable GAAP measure without "
                    "unreasonable effort.")
guide(2025, 2026, rev_words="lower baseline North America company-operated revenues from the coffeehouse closures (words)",
      rev_words_quote=("As a result of these closures, we expect a fiscal 2026 reduction in our baseline North America company-operated "
                       "revenues, partially offset by sales transfer to nearby coffeehouses that remain open"),
      note="words (no field)")
guide("Q1 FY26", 2026, eps_guide=[2.15, 2.40], eps_basis=NG26 + "; it assumes Starbucks China retail company-operated all year",
      eps_quote="Non-GAAP earnings per share in the range of $2.15 to $2.40; and",
      rev_words="consolidated net revenues growing at a similar rate to comparable store sales growth of 3% or greater (a bound)",
      rev_words_quote=("Global and U.S. comparable store sales growth of 3% or greater, with consolidated net revenues growing at a similar "
                       "rate;"),
      margin_words="the non-GAAP consolidated operating margin to slightly improve",
      margin_words_quote="Non-GAAP consolidated operating margin to slightly improve year over year;",
      display="approximately 600 to 650 net new coffeehouses (a component: display only)",
      display_quote="Approximately 600 to 650 net new coffeehouses globally across company-operated and licensed businesses.",
      note=("'3% or greater' is a one-sided bound (no field): BASE stays the latest quarter's revenue growth; the range assumes the China "
            "retail operations company-operated all year, as published (no pending deal is in a figure until it closes)"))
guide("Q2 FY26", 2026, eps_guide=[2.25, 2.45], eps_basis=NG26 + "; it reflects the China joint venture as a licensee in the second half",
      eps_quote="Non-GAAP earnings per share in the range of $2.25 to $2.45; and",
      rev_guide_pct=[0.0, 0.0], rev_quote="Consolidated net revenues roughly flat year over year;",
      margin_words="the non-GAAP consolidated operating margin to slightly improve",
      margin_words_quote="Non-GAAP consolidated operating margin to slightly improve year over year;",
      note="'roughly flat' is 0% (the 'flat is 0' rule of SPGI, PG and AMD)")
guide("Q3 FY26", 2026, eps_guide=[2.55, 2.65], eps_basis=NG26, eps_quote="Non-GAAP earnings per share in the range of $2.55 to $2.65; and",
      rev_words="flat to slight growth (words: the 0% stands)", rev_words_quote="Consolidated net revenues flat to slight growth year over year;",
      margin_words="the non-GAAP consolidated operating margin greater than 11.0% (a one-sided bound)",
      margin_words_quote="Non-GAAP consolidated operating margin greater than 11.0%;",
      note="'flat to slight growth' has no numeric upper end (words): the 'roughly flat' 0% of the Q2 FY26 release stands")
guide("SB149", 2026, display="about 440 net new coffeehouses, against the prior guidance of 600 to 650 (a component: display only)",
      display_quote=("The Company expects that full fiscal year 2026 net new global company-operated and licensed coffeehouse openings "
                     "will be approximately 440, compared with its prior guidance of 600 to 650 net new openings."),
      note="no field")
# fiscal 2027 (a 53-week year)
def proj(lab):
    ls = lines(R["Q4 FY26"])
    i0 = ls.index("(Projected 53-weeks)")
    ln = next(ln for ln in ls[i0:i0 + 8] if ln.startswith(lab + " | "))
    note(R["Q4 FY26"], ln)
    return ln, [float(x) for x in re.fullmatch(r".* \| \$ (\d+\.\d+) - (\d+\.\d+)", ln).groups()]


G27, N27 = proj("Diluted net earnings per share (GAAP)"), proj("Non-GAAP net earnings per share")
assert G27[1] == [3.07, 3.17] and N27[1] == [3.15, 3.25]
guide("Q4 FY26", 2027, eps_guide=[3.15, 3.25],
      eps_basis=("the company's non-GAAP figure, which excludes only listed one-offs (restructuring and impairments, as its projected "
                 "reconciliation states), 53 weeks with 'slightly more than ten cents related to the 53rd week' in, as published"),
      eps_quote="Non-GAAP earnings per share of $3.15 to $3.25, including slightly more than ten cents related to the 53rd week; and",
      eps_gaap=f"GAAP $3.07-3.17 ('{G27[0]}', the projected reconciliation)",
      rev_guide_pct=[-1.0, -1.0],
      rev_quote=("Consolidated net revenues to decline by approximately 1% year over year, including approximately $700 million related to "
                 "the 53rd week."),
      op_margin_guide_pct=[13.5, 14.0], margin_quote="Non-GAAP consolidated operating margin of 13.5% to 14.0%;",
      display="approximately 1,200 net new coffeehouses (a component: display only)",
      display_quote="Approximately 1,200 net new coffeehouses globally across company-operated and licensed businesses, led by International.",
      note=("'approximately 1%' is a point; the non-GAAP operating margin range is method r2's guided step, a level, as fiscal 2010's "
            "non-GAAP range was, measured from the last full year's margin excluding listed one-offs"))
guide(2026, 2027, rev_words="moderation in net revenues (words)",
      rev_words_quote=("We expect moderation in net revenues in fiscal 2027, primarily driven by our International segment as we lap the "
                       "divestiture of Starbucks retail operations in China and the impact of recent North America coffeehouse closures"),
      note="words (no field): the release's approximately 1% decline stands")
GUIDES.sort(key=lambda g: g["published"])
for g in GUIDES:
    assert LO <= g["published"] <= CUT
for fy in {g["fy"] for g in GUIDES}:      # each fiscal year's guides in the order of publication (the builder reads the latest)
    pubs = [g["published"] for g in GUIDES if g["fy"] == fy]
    assert pubs == sorted(pubs), fy
# no other release of the range states a fiscal-year target (read)
assert "Fiscal Year 2026" not in text(R["Q4 FY25"]) or "Fiscal Year 2026 Guidance" not in text(R["Q4 FY25"])

# ── dividends: each rate from the filing that first states it as declared ──────────────────────────────────────────────────────────────
DQ = lambda q, s: quote(R[q], s)
DIV = [dict(published=REL["Q4 FY22"][2], source=REL["Q4 FY22"][0], quarterly=0.53, annual=2.12,
            quote=DQ("Q4 FY22", "The Board of Directors declared a cash dividend of $0.53 per share")),
       dict(published=REL["Q4 FY23"][2], source=REL["Q4 FY23"][0], quarterly=0.57, annual=2.28,
            quote=DQ("Q4 FY23", "The board of directors declared a cash dividend of $0.57 per share")),
       dict(published=OTHER["SB144"][2], source="SB144", quarterly=0.61, annual=2.44,
            quote=quote(O["SB144"], "its Board of Directors approved an increase in the quarterly cash dividend from $0.57 to $0.61 per share "
                                    "of outstanding common stock")),
       dict(published=REL["Q4 FY25"][2], source=REL["Q4 FY25"][0], quarterly=0.62, annual=2.48,
            quote=DQ("Q4 FY25", "The Board declared a cash dividend of $0.62 per share")),
       dict(published=REL["Q4 FY26"][2], source=REL["Q4 FY26"][0], quarterly=0.63, annual=2.52,
            quote=DQ("Q4 FY26", "The Board declared a cash dividend of $0.63 per share"))]
for d in DIV:
    assert d["annual"] == round(d["quarterly"] * 4, 2)
DECL = {"Q1 FY22": 0.49, "Q2 FY22": 0.49, "Q3 FY22": 0.49, "Q4 FY22": 0.53, "Q1 FY23": 0.53, "Q2 FY23": 0.53, "Q3 FY23": 0.53,
        "Q4 FY23": 0.57, "Q1 FY24": 0.57, "Q2 FY24": 0.57, "Q3 FY24": 0.57, "Q4 FY24": 0.61, "Q1 FY25": 0.61, "Q2 FY25": 0.61,
        "Q3 FY25": 0.61, "Q4 FY25": 0.62, "Q1 FY26": 0.62, "Q2 FY26": 0.62, "Q3 FY26": 0.62, "Q4 FY26": 0.63}
for q, v in DECL.items():      # each release's statement declares the rate first stated earlier, or the new one it states
    assert row(R[q], "Cash dividends declared per share", 1, after=STMT)[1][0] == v, q

THEME = {"CLOUD": "read on each vintage 10-K (theme_reads): its cloud words are Starbucks' own IT systems (none from FY2025); out of scope",
         "ECOMMERCE": "read on each vintage 10-K (theme_reads): e-commerce only as Starbucks' own channel; out of scope",
         "STREAMING": "read on each vintage 10-K (theme_reads): no FY2022-FY2026 10-K names streaming; out of scope",
         "ENERGY_TRANSITION": "read on each vintage 10-K (theme_reads): Starbucks holds no reserves or refinery; out of scope",
         "EV": "read on each vintage 10-K (theme_reads): no 10-K names electric vehicles; out of scope",
         "CRYPTO": "read on each vintage 10-K (theme_reads): no 10-K names crypto; out of scope",
         "GENAI": ("live from 2022-11-30; read on each vintage 10-K (theme_reads): artificial intelligence as Starbucks' own tools and a "
                   "cyber and reputational risk; out of scope"),
         "GLP1": ("live from 2023-08-08; read on each vintage 10-K (theme_reads): off the watch list on the FY2022 and FY2023 10-Ks (no "
                  "weight-loss drug named), on it, company-acknowledged, from the FY2024 10-K (2024-11-21), whose risk factors name "
                  "'use of weight-loss drugs' among the changes in diet that could influence demand (the PEP GLP1 rule; text only)")}
POLICY = ("From the Q4 FY21 release to the Q3 FY24 release every release points to targets given on the call (not filed: "
          "'outlook_elsewhere', no field), the Q3 FY22 release states the fiscal 2022 guidance suspended, the Q1 FY23 release reaffirms the "
          "unfiled fiscal 2023 guidance in words; the preliminary-results 8-K of 2024-10-22 estimates the Q4 FY24 revenue decline and the "
          "fiscal 2024 EPS (guides of the quarter and the year just ended) and suspends the fiscal 2025 guidance ('withdrawn'); the Q4 FY25 "
          "release gives no target; from the Q1 FY26 release each release states fiscal 2026 guidance: non-GAAP EPS ranges (the company's "
          "figure excluding listed one-offs), revenue as a bound, 'roughly flat' (0%) and words, the margin as words and a bound; the Q4 "
          "FY26 release states fiscal 2027 guidance with a projected reconciliation (non-GAAP EPS $3.15-3.25, GAAP $3.07-3.17), revenue "
          "down approximately 1% and a non-GAAP operating margin range of 13.5% to 14.0% (a guided level). The 10-Qs have no outlook "
          "section; the 10-Ks' MD&A outlook sentences are words.")
DEALS = [dict(published=OTHER["SB145"][2], source="SB145",
              text=("'" + quote(O["SB145"], "On September 23, 2025, the Board of Directors of Starbucks Corporation (the “Company”) approved "
                                            "a restructuring plan involving the closure of coffeehouses, and the further transformation of the "
                                            "Company’s support organization, as part of the Company’s “Back to Starbucks” strategy.")
                    + "' (the charges in the figures as published; the company's non-GAAP figures exclude them as listed one-offs)")),
         dict(published=OTHER["SB146"][2], source="SB146",
              text=("'" + quote(O["SB146"], "On November 3, 2025, Starbucks announced it has entered an agreement to form a joint venture with "
                                            "Boyu Capital.") + "' '" + quote(O_EX["SB146"], "Boyu will acquire its interest based on a "
                                            "cash-free, debt-free enterprise value of approximately $4 billion.") + "' (pending: text only until it closes)")),
         dict(published=OTHER["SB147"][2], source="SB147",
              text=("'" + quote(O["SB147"], "On April 2, 2026, Starbucks announced that, following the satisfaction of all necessary closing "
                                            "conditions, it completed the transaction.") + "' (closed: in the figures from the Q3 FY26 "
                    "release, as published; the net gain on the divestiture a listed one-off)")),
         dict(published=OTHER["SB148"][2], source="SB148",
              text=("'" + quote(O["SB148"], "Of the approximately $400 million of restructuring charges to be incurred, the Company "
                                            "anticipates that approximately $280 million will be non-cash charges") + " ...' (text only)")),
         dict(published=OTHER["SB149"][2], source="SB149",
              text=("'" + quote(O["SB149"], "Of the approximately $300 million of restructuring charges to be incurred, the Company "
                                            "anticipates that approximately $200 million will be cash charges") + " ...' (text only)"))]
UNREAD = ("not read: the conference calls and the targets they gave (fiscal 2022 to fiscal 2024), the 2022 Investor Day and the January "
          "2026 Investor Day (not filed), the 10-Qs' statements (each release prints the quarter), the proxy statements, the debt "
          "offering and tender offer 8-Ks beyond their item text")

# ── assemble: the base sheet unchanged, the new facts appended ───────────────────────────────────────────────────────────────────────
for fy in TENK:
    SRC[KID[fy]]["supports"] = (f"the fiscal {fy} history vintage (statements {fy - 2}-{fy}; Item 6 reserved), comparable store sales, "
                                "store summary, segments, the Item 1, competition, listing and dividend sentences, and the live themes' words")
for q, (sid, *_r) in REL.items():
    SRC[sid].setdefault("supports", f"the {q} statement of earnings, reconciliation, comparable store sales, store data, balance sheet "
                                    "and targets")
F = copy.deepcopy(BASE)
F["_doc"] = BASE["_doc"] + EXT + (" (retro/README.md, 'SBUX 2022-2026'; a full-data batch: www.sec.gov and data.sec.gov served a generic "
                                  "client name on 2026-12-04); every earlier fact unchanged.")
F["sources"].update(SRC)
F["fiscal_calendar"]["fy_ends"] = FY_ENDS
F["fiscal_calendar"]["fy_end_sources"] = FY_END_SRC
F["history_vintages"] += V
F["prints"] += PRINTS
F["guides"] += GUIDES
F["dividends"] += DIV
F["one_off_tests"].update({str(k): v for k, v in sorted(ONE_OFF.items())})
F["guidance_policy_2226"] = POLICY
F["theme_reading_2226"] = THEME
F["deals_text_2226"] = DEALS
F["eps_basis_2226"] = EPS_BASIS
F["unread_2226"] = UNREAD
for k in ("listing", "price_basis", "rule_t", "events", "company_names", "distributions", "ticker", "fy2000_excluding_losses",
          "non_gaap_why", "comps_fy_quotes", "comps_10q_words", "guidance_policy", "theme_reading", "guidance_policy_1417",
          "theme_reading_1417", "deals_text_1417", "split_reading_1417", "splits", "guidance_policy_1821", "theme_reading_1821",
          "deals_text_1821", "fy2018_reading_1821", "unread_1821"):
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
with open(os.path.join(DIR, "checklist_sbux_2226.json"), "w", encoding="utf-8") as fh:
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
          p["op_margin"], p["op_margin_bp"], p.get("fy_actual", {}).get("eps_normalized"), p["basis"][:60])
for v in V:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["prev_fy_op_margin"], v["tax_rate"], v["prev_fy_comps"], v["prev_fy_stores_growth"], v["groups"])
for y, d in ONE_OFF.items():
    print(y, d["net_per_share"], d["eps_without"], d["share_of_eps_without_pct"])
