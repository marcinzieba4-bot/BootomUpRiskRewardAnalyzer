#!/usr/bin/env python3
"""
Extend retro/facts/AMD.json (Advanced Micro Devices, Inc., NASDAQ: AMD, CIK 2488) with 2022-2026: the facts public from 2022-01-01
to 2026-11-27, from AMD's own filings.

    python3 -I retro/generators/amd/gen_amd.py FILINGS_DIR             # the 2008-2009 sheet
    python3 -I retro/generators/amd/gen_amd_1013.py FILINGS_DIR        # + 2010-2013
    python3 -I retro/generators/amd/gen_amd_1417.py FILINGS_DIR        # + 2014-2017
    python3 -I retro/generators/amd/gen_amd_1821.py FILINGS_DIR        # + 2018-2021
    python3 -I retro/generators/amd/gen_amd_2226.py FILINGS_DIR [--check]
    python3 -I retro/tools/verbatim.py FILINGS_DIR/checklist_amd_2226.json

FILINGS_DIR is the edgar.py download directory (session scratchpad, never committed):
    python3 retro/tools/edgar.py index 2488 DIR
    python3 retro/tools/edgar.py fetch 2488 DIR --from 2021-04-01 --to 2026-11-30 --forms 10-Q
    python3 retro/tools/edgar.py fetch 2488 DIR --from 2022-01-01 --to 2026-11-30 --forms 8-K 8-K/A 10-K 10-K/A
The base is retro/facts/AMD.json as gen_amd_1821.py writes it (the 2008-2021 sheet): every earlier source, vintage, print, guide,
listing and the rule-T block are asserted unchanged, and this script only appends. As in the earlier generators, every raw figure is
read from its own labelled row (a release's statement of operations, balance sheet and GAAP to non-GAAP reconciliation, a 10-Q's
balance sheet, a 10-K's statement of operations, segment table, cash flow statement and balance sheet), every rate and every one-off
test is computed, every quoted sentence is asserted word for word in its own filing, and DIR/checklist_amd_2226.json is written for
retro/tools/verbatim.py. Each source's date comes from EDGAR's acceptance time (UTC, converted to ET): accepted at or after 16:00 ET,
the next trading day; before 09:30 ET, that day (public before the open). Only filings accepted on or before 2026-11-27 are read (the
year-ago quarters' 10-Qs of 2021 included).

What changes from 2018-2021 (retro/README.md, "AMD 2022-2026"):
  - the FY2021-FY2025 10-Ks reserve Item 6 (no selected financial data), so each vintage takes three years from its statement of
    operations and carries the earlier years from the latest earlier vintage (the NVDA, SPGI and CHTR encoding);
  - the releases' statements have three, four or five columns: each column is identified by its period-end date in the header (the
    current quarter, the quarter before where printed, the year-ago quarter, and on a Q4 release the year and the year before);
  - from Q2 2025 ZT Systems' manufacturing business is a discontinued operation (sold 2025-10-27): EPS and pre-tax income are from
    continuing operations where reported (the AMD 2008-2009 rule), revenue as the statements print it;
  - the Q3 2026 release guides "plus or minus 3%" instead of a dollar amount (read as the same band, in dollars);
  - the 8-K of 2022-10-06's preliminary Q3 2022 revenue is an estimate for a quarter just ended (the TMO rule, as in 2011 and 2012).
--check compares the output with the committed fact sheet (which must then hold the 2022-2026 facts already: the base is cut back to
2021 first).
"""
import copy
import datetime as dt
import glob
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "retro", "facts", "AMD.json")
ET = ZoneInfo("America/New_York")
CIK = "2488"
START, CUT = "2022-01-01", "2026-11-27"
D = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST = {}
N0 = 141                     # the first new source id (AMD141)

sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402
_c = retro_tool.chart("AMD")
DAYS = sorted({dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
               for t, c in zip(_c["timestamp"], _c["indicators"]["quote"][0]["close"]) if c is not None})
ALLROWS = {r[3]: r for r in json.load(open(os.path.join(D, "allrows.json"), encoding="utf-8"))}

with open(OUT, encoding="utf-8") as fh:
    BASE = json.load(fh)
if CHECK:      # the committed sheet holds the 2022-2026 facts: cut it back to the 2008-2021 base (everything published before 2022)
    BASE = {**BASE,
            "sources": {k: v for k, v in BASE["sources"].items() if int(k[3:]) < N0},
            **{k: [x for x in BASE[k] if x["published"] < START] for k in ("history_vintages", "prints", "guides", "listings")}}
    BASE.pop("_doc_2022_2026", None)
BASE0 = copy.deepcopy(BASE)
assert all(x["published"] < START for k in ("history_vintages", "prints", "guides", "listings") for x in BASE[k])
assert max(int(k[3:]) for k in BASE["sources"]) == N0 - 1


def dated(acc):
    """(published, filed text) by the acceptance-time rule."""
    r = ALLROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    assert day <= CUT, (acc, day)
    hm = t.strftime("%H:%M")
    if hm >= "16:00":
        nxt = next(d for d in DAYS if d > day)
        return nxt, f"{t.strftime('%Y-%m-%d %H:%M')} ET, after the close"
    if hm < "09:30":
        return day, f"{t.strftime('%Y-%m-%d %H:%M')} ET, before the open"
    return day, f"{t.strftime('%Y-%m-%d %H:%M')} ET, during the session"


def path(sub, acc, pat):
    ps = sorted(glob.glob(os.path.join(D, sub, acc, pat)))
    assert len(ps) == 1, (acc, pat, ps)
    return ps[0]


_TXT = {}


def text(p):
    if p not in _TXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            _TXT[p] = fh.read()
    return _TXT[p]


norm = lambda s: re.sub(r"\s+", " ", s)


def quote(p, s):
    """Assert s (whitespace collapsed) is in file p; record it for verbatim.py."""
    assert norm(s) in norm(text(p)), (p, s[:160])
    CHECKLIST.setdefault(p, [])
    if s not in CHECKLIST[p]:
        CHECKLIST[p].append(s)
    return s


def num(tok):
    t = tok.strip().replace("$", "").replace(",", "").replace(" ", "")
    neg = t.startswith("(")
    v = float(t.strip("()"))
    return -v if neg else v


def nums(r):
    """The numbers of a converted row's cells after the label ('—' cells as None)."""
    out = []
    for c in r.split("|")[1:]:
        c = c.strip()
        if c in ("—", "-"):
            out.append(None)
        elif re.fullmatch(r"\$?\s*\(?\s*[\d,]+(\.\d+)?\s*\)?", c):
            out.append(num(c))
    return out


def block(p, start, stop, last=False):
    """The converted rows of p from the first (or last) line containing start to the next line containing any of stop."""
    ls = text(p).split("\n")
    hits = [k for k, l in enumerate(ls) if start in l]
    i = hits[-1] if last else hits[0]
    ls = ls[i:]
    j = next(k for k, l in enumerate(ls) if k > 0 and any(s in l for s in stop))
    return ls[:j]


def label(l):
    return l.split("|")[0].strip() if "|" in l else None


def row_in(p, ls, lab, nth=0, after=None):
    """The nth row of the slice ls whose first cell is exactly lab (optionally after the first line containing after)."""
    if after is not None:
        ls = ls[next(k for k, l in enumerate(ls) if after in l):]
    rs = [l for l in ls if label(l) == lab]
    assert len(rs) > nth, (p, lab)
    quote(p, rs[nth])
    return rs[nth], nums(rs[nth])


def first_label(p, ls, labels, nth=0, after=None):
    """The row of the first label in labels present in the slice."""
    for lab in labels:
        sub = ls if after is None else ls[next(k for k, l in enumerate(ls) if after in l):]
        if any(label(l) == lab for l in sub):
            return row_in(p, ls, lab, nth, after)
    raise AssertionError((p, labels))


def has_label(ls, lab):
    return any(label(l) == lab for l in ls)


def url_for(acc, docfile):
    return f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{docfile}"


SOURCES = {}
_N = [N0]


def source(acc, sub, pat, title, supports):
    sid = f"AMD{_N[0]}"
    _N[0] += 1
    p = path(sub, acc, pat)
    doc = os.path.basename(p).split("__", 1)[1]
    if doc.endswith(".rows.txt"):
        doc = doc[:-9] + ".htm"
    pub, filed = dated(acc)
    SOURCES[sid] = {"published": pub, "filed": filed, "title": title, "url": url_for(acc, doc), "supports": supports}
    return sid, p


pct = lambda a, b: (b / a - 1) * 100
r1 = lambda x: round(x + 0.0, 1)
r2 = lambda x: round(x + 0.0, 2)


def eps_txt(v):
    return f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"


MONTHS = {m: i + 1 for i, m in enumerate(["January", "February", "March", "April", "May", "June", "July", "August", "September",
                                          "October", "November", "December"])}
DATE_RE = re.compile(r"(January|February|March|April|May|June|July|August|September|October|November|December) (\d{1,2}), ?(\d{4})")


def header_dates(ls):
    """The period-end dates of a statement's column header (the first line holding two or more dates)."""
    for l in ls[:6]:
        ds = [dt.date(int(y), MONTHS[m], int(d)).isoformat() for m, d, y in DATE_RE.findall(l)]
        if len(ds) >= 2:
            return ds
    raise AssertionError(ls[:6])


# ══════════════════════════════════════════════════════════════════════════════════════
# The year-ago quarters' 10-Qs (inventories at the year-ago quarter end): Q1-Q3 2021 to Q1-Q3 2025
# ══════════════════════════════════════════════════════════════════════════════════════
TENQ = {
    "Q1 2021": "0000002488-21-000056", "Q2 2021": "0000002488-21-000116", "Q3 2021": "0000002488-21-000178",
    "Q1 2022": "0000002488-22-000078", "Q2 2022": "0000002488-22-000123", "Q3 2022": "0000002488-22-000170",
    "Q1 2023": "0000002488-23-000076", "Q2 2023": "0000002488-23-000139", "Q3 2023": "0000002488-23-000195",
    "Q1 2024": "0000002488-24-000056", "Q2 2024": "0000002488-24-000123", "Q3 2024": "0000002488-24-000163",
    "Q1 2025": "0000002488-25-000047", "Q2 2025": "0000002488-25-000108", "Q3 2025": "0000002488-25-000166",
}
PQ = {}

# ══════════════════════════════════════════════════════════════════════════════════════
# QUARTERLY PRINTS: the earnings releases (8-K exhibit 99.1), Q4 2021 to Q3 2026
# ══════════════════════════════════════════════════════════════════════════════════════
REL = [  # quarter, fy, q, accession, period end, release day text, next print
    ("Q4 2021", 2021, 4, "0000002488-22-000014", "2021-12-25", "Feb 1", "Q1 2022 print (early May)"),
    ("Q1 2022", 2022, 1, "0000002488-22-000074", "2022-03-26", "May 3", "Q2 2022 print (early August)"),
    ("Q2 2022", 2022, 2, "0000002488-22-000120", "2022-06-25", "Aug 2", "Q3 2022 print (early November)"),
    ("Q3 2022", 2022, 3, "0000002488-22-000168", "2022-09-24", "Nov 1", "Q4 2022 print (late January)"),
    ("Q4 2022", 2022, 4, "0000002488-23-000007", "2022-12-31", "Jan 31", "Q1 2023 print (early May)"),
    ("Q1 2023", 2023, 1, "0000002488-23-000074", "2023-04-01", "May 2", "Q2 2023 print (early August)"),
    ("Q2 2023", 2023, 2, "0000002488-23-000135", "2023-07-01", "Aug 1", "Q3 2023 print (late October)"),
    ("Q3 2023", 2023, 3, "0000002488-23-000192", "2023-09-30", "Oct 31", "Q4 2023 print (late January)"),
    ("Q4 2023", 2023, 4, "0000002488-24-000009", "2023-12-30", "Jan 30", "Q1 2024 print (late April)"),
    ("Q1 2024", 2024, 1, "0000002488-24-000054", "2024-03-30", "Apr 30", "Q2 2024 print (late July)"),
    ("Q2 2024", 2024, 2, "0000002488-24-000121", "2024-06-29", "Jul 30", "Q3 2024 print (late October)"),
    ("Q3 2024", 2024, 3, "0000002488-24-000161", "2024-09-28", "Oct 29", "Q4 2024 print (early February)"),
    ("Q4 2024", 2024, 4, "0000002488-25-000009", "2024-12-28", "Feb 4", "Q1 2025 print (early May)"),
    ("Q1 2025", 2025, 1, "0000002488-25-000045", "2025-03-29", "May 6", "Q2 2025 print (early August)"),
    ("Q2 2025", 2025, 2, "0000002488-25-000106", "2025-06-28", "Aug 5", "Q3 2025 print (early November)"),
    ("Q3 2025", 2025, 3, "0000002488-25-000163", "2025-09-27", "Nov 4", "Q4 2025 print (early February)"),
    ("Q4 2025", 2025, 4, "0000002488-26-000014", "2025-12-27", "Feb 3", "Q1 2026 print (early May)"),
    ("Q1 2026", 2026, 1, "0000002488-26-000072", "2026-03-28", "May 5", "Q2 2026 print (early August)"),
    ("Q2 2026", 2026, 2, "0000002488-26-000121", "2026-06-27", "Aug 4", "Q3 2026 print (early November)"),
    ("Q3 2026", 2026, 3, "0000002488-26-000188", "2026-09-26", "Nov 3", "Q4 2026 print (early February)"),
]
PREL, PSID = {}, {}
DISC = "ZT Systems' manufacturing business in discontinued operations (sold 2025-10-27): EPS from continuing operations, as published"
DISC0 = ("ZT Systems' manufacturing business in discontinued operations (its sale agreed on 2025-05-18, the 8-K of 2025-05-19): EPS from "
         "continuing operations, as published")
NOTES = {  # charges, gains and basis changes as published (charges and gains stay in the signals, the MU and NVDA rule)
    "Q4 2021": None,
    "Q1 2022": [("q", "First quarter 2022 results include partial quarter financial results from the recently completed acquisition "
                      "of Xilinx which closed February 14, 2022."),
                ("t", " (Xilinx in the figures as published; its amortization of acquisition-related intangibles in the gross margin "
                      "and the operating income, outside the opex gap; the year-ago inventories from the Q1 2021 10-Q, without Xilinx)")],
    "Q2 2022": [("t", "Xilinx and Pensando in the figures as published, the year-ago quarter without them; the new segments (Data "
                      "Center, Client, Gaming, Embedded) display only")],
    "Q3 2022": [("q", "Gross margin and non-GAAP gross margin include $160 million of charges for inventory, pricing, and related "
                      "reserves in the graphics and client businesses."),
                ("t", " (as published)")],
    "Q4 2022": [("t", "Xilinx in the quarter as published, the year-ago quarter without it")],
    "Q1 2023": [("t", "the year-ago quarter with Xilinx from 2022-02-14 only, as published")],
    "Q2 2023": None,
    "Q3 2023": [("t", "the year-ago quarter with $160M of inventory, pricing and related charges, as published")],
    "Q4 2023": None,
    "Q1 2024": None,
    "Q2 2024": None,
    "Q3 2024": None,
    "Q4 2024": [("t", "a $186M restructuring charge in the operating income, as published (outside the opex gap)")],
    "Q1 2025": None,
    "Q2 2025": [("q", "For the quarter, these restrictions led to approximately $800 million in inventory and related charges."),
                ("t", " (the MI308 export control: in the gross margin, as published); " + DISC0)],
    "Q3 2025": [("t", DISC)],
    "Q4 2025": [("q", "In the fourth quarter, AMD benefited from an approximate $360 million release of previously reserved AMD "
                      "Instinct™ MI308 inventory and related charges."),
                ("t", " (as published); " + DISC)],
    "Q1 2026": [("t", DISC)],
    "Q2 2026": [("t", "the year-ago quarter with the $800M MI308 inventory and related charges, as published; " + DISC)],
    "Q3 2026": [("t", DISC)],
}
CASH_RETURN = {   # display only: the repurchases reach the share counts, as published
    "Q4 2021": "The company repurchased $756 million of common stock during the quarter.",
    "Q1 2022": "AMD announced that its board of directors approved a new $8 billion share repurchase program.",
    "Q2 2022": "AMD repurchased $920 million of common stock during the quarter.",
    "Q3 2022": "The company repaid the $312 million 7.50% Senior Notes that matured in August and repurchased $617 million of common "
               "stock during the quarter.",
    "Q4 2022": "The company returned $250 million to shareholders through share repurchases in the quarter.",
}


def stmt(p):
    return block(p, "CONDENSED CONSOLIDATED STATEMENTS OF OPERATIONS", ["BALANCE SHEETS", "COMPREHENSIVE INCOME"])


def bal(p):
    return block(p, "CONDENSED CONSOLIDATED BALANCE SHEETS", ["Total liabilities and", "Total Liabilities and"])


CONT_EPS = ["Earnings from continuing operations - diluted", "Diluted earnings from continuing operations"]


def eps_rows(p, ls):
    """Diluted EPS (from continuing operations where reported) and diluted shares."""
    if any(has_label(ls, x) for x in CONT_EPS):
        er, e = first_label(p, ls, CONT_EPS)
        basis = "GAAP diluted EPS from continuing operations"
    else:
        er, e = row_in(p, ls, "Diluted", 0)
        basis = "GAAP diluted EPS"
    sr, sh = row_in(p, ls, "Diluted", 0, after="Shares used in")
    return er, e, sr, sh, basis


OP_LABELS = ["Operating income (loss)", "Operating income", "Operating loss"]
GP_LABELS = ["Gross profit", "Gross margin"]
TAX_LABELS = ["Income tax provision (benefit)", "Income tax provision", "Income tax benefit", "Provision for income taxes"]
CASH_LABELS = ("Short-term investments", "Marketable securities", "Long-term marketable securities")
CUR_DEBT = ["Current portion of long-term debt, net", "Short-term debt", "Short-term debt, net"]
LT_DEBT = ["Long-term debt, net of current portion", "Long-term debt, net", "Long-term debt"]
PRINTS = []
COLS = {}
PRQ = {p["quarter"]: p for p in BASE["prints"]}


def year_ago(q):
    return f"{q[:2]} {int(q[-4:]) - 1}"


def prev_quarter(q):
    n, y = int(q[1]), int(q[-4:])
    return f"Q{(n - 2) % 4 + 1} {y - (1 if n == 1 else 0)}"


def next_quarter(q):
    n, y = int(q[1]), int(q[-4:])
    return f"Q{n % 4 + 1} {y + (1 if n == 4 else 0)}"


for (qt, fy, qn, acc, end, rday, nxt) in REL:
    sid, p = source(acc, "eightk", "EX-99.1*.rows.txt", f"AMD {qt} earnings release (8-K exhibit 99.1)",
                    f"the {qt} print: net revenue, gross margin, R&D, MG&A and operating income against the year-ago quarter, "
                    "inventories, cash, debt, EPS and shares; its Current Outlook")
    PREL[qt], PSID[qt] = p, sid
    ls = stmt(p)
    hd = header_dates(ls)
    assert hd[0] == end, (qt, hd, end)
    n3 = hd.index(end, 1) if end in hd[1:] else len(hd)        # the three-month columns precede the year-to-date ones
    ya, pv = PRQ[year_ago(qt)], PRQ.get(prev_quarter(qt))
    iy = hd[:n3].index(ya["period_end"])
    ip = hd[:n3].index(pv["period_end"]) if pv and pv["period_end"] in hd[:n3] else None
    COLS[qt] = dict(cur=0, prev=ip, ya=iy, fy=(n3 if qn == 4 else None), fy0=(n3 + 1 if qn == 4 else None))
    rows = {}
    rows["sales"], s = row_in(p, ls, "Net revenue")
    rows["gp"], g = first_label(p, ls, GP_LABELS)
    rows["rd"], rd = row_in(p, ls, "Research and development")
    rows["sga"], sg = row_in(p, ls, "Marketing, general and administrative")
    rows["op"], op = first_label(p, ls, OP_LABELS)
    rows["eps"], e, rows["shares"], sh, eps_basis = eps_rows(p, ls)
    assert all(len(x) == len(hd) for x in (s, g, rd, sg, op, e, sh)), (qt, hd)
    if ip is None:              # no prior-quarter column in this release: the quarter before as its own release published it
        prev_sales, prev_txt = pv["raw"]["sales_m"], f"the {pv['quarter']} release"
    else:
        prev_sales, prev_txt = s[ip], "the release's prior-quarter column"
    bl = bal(p)
    rows["cash"], cash = row_in(p, bl, "Cash and cash equivalents")
    mkt = 0.0
    for lab in CASH_LABELS:
        if has_label(bl, lab):
            rows[lab], mv = row_in(p, bl, lab)
            mkt += mv[0] or 0.0
    rows["inv"], inv = first_label(p, bl, ["Inventories, net", "Inventories"])
    if any(has_label(bl, x) for x in CUR_DEBT):
        rows["cur_debt"], cd = first_label(p, bl, CUR_DEBT)
    else:
        rows["cur_debt"], cd = "(no short-term debt line)", [0.0]
    if any(has_label(bl, x) for x in LT_DEBT):
        rows["ltd"], ltd = first_label(p, bl, LT_DEBT)
    else:
        rows["ltd"], ltd = "(no long-term debt line)", [0.0]
    cd = [x if x is not None else 0.0 for x in cd]
    ltd = [x if x is not None else 0.0 for x in ltd]
    if qn == 4:
        inv_prior = inv[-1]
        inv_src = {"source": sid, "row": rows["inv"]}
        inv_prior_txt = "the release's prior year-end column"
    else:
        yq = year_ago(qt)
        if yq not in PQ:
            PQ[yq] = source(TENQ[yq], "tenq", "10-Q*.rows.txt", f"AMD {yq} 10-Q",
                            f"the {yq} quarter-end inventories, the year-ago column of the {qt} print's inventory signal")
        qsid, pq = PQ[yq]
        ir, iv = first_label(pq, text(pq).split("\n"), ["Inventories, net", "Inventories"])
        inv_prior, inv_src = iv[0], {"source": qsid, "row": ir}
        inv_prior_txt = f"the {yq} 10-Q"
    raw = dict(sales_m=s[0], sales_prior_m=s[iy], sales_prev_q_m=prev_sales, gross_profit_m=g[0], gross_profit_prior_m=g[iy],
               rd_m=rd[0], rd_prior_m=rd[iy], sga_m=sg[0], sga_prior_m=sg[iy], op_income_m=op[0], op_income_prior_m=op[iy],
               inventory_m=inv[0], inventory_prior_m=round(inv_prior, 3))
    gm, gm0 = raw["gross_profit_m"] / raw["sales_m"] * 100, raw["gross_profit_prior_m"] / raw["sales_prior_m"] * 100
    om, om0 = raw["op_income_m"] / raw["sales_m"] * 100, raw["op_income_prior_m"] / raw["sales_prior_m"] * 100
    ox, ox0 = raw["rd_m"] + raw["sga_m"], raw["rd_prior_m"] + raw["sga_prior_m"]
    note = None
    if NOTES[qt]:
        note = "".join(f"'{quote(p, x)}'" if k == "q" else x for k, x in NOTES[qt])
    cash_m = cash[0] + mkt
    ft = SOURCES[sid]["filed"]
    assert ft.endswith("after the close"), (qt, ft)
    pr = dict(
        quarter=qt, fy=fy, q=qn, published=SOURCES[sid]["published"], source=sid, release=rday,
        release_time=(f"after the close on {rday}: 8-K accepted {ft.replace(', after the close', '')}; "
                      "public before the open of the next trading day"),
        period_end=end, raw=raw, rows=rows, inventory_prior_row=inv_src, extra_sources=[] if qn == 4 else [inv_src["source"]],
        sales_b=round(s[0] / 1000, 3), sales_pct=r1(pct(s[iy], s[0])), seq_pct=r1(pct(prev_sales, s[0])),
        gross_margin=r2(gm), gross_margin_bp=r1((gm - gm0) * 100), op_margin=r2(om), op_margin_bp=r1((om - om0) * 100),
        opex_pct=r1(pct(ox0, ox)), opex_gap_pp=r1(pct(ox0, ox) - pct(s[iy], s[0])),
        inventory_b=round(inv[0] / 1000, 3), inventory_pct=r1(pct(inv_prior, inv[0])),
        inventory_gap_pp=r1(pct(inv_prior, inv[0]) - pct(s[iy], s[0])),
        eps_q=e[0], eps_q_prior=e[iy], diluted_shares_m=sh[0], cash_b=round(cash_m / 1000, 3), ltd_b=round(ltd[0] / 1000, 3),
        debt_note=(f"long-term debt ${ltd[0]:,.0f}M and short-term debt or the current portion "
                   f"${(cd[0] or 0):,.0f}M ({label(rows['ltd']) or rows['ltd']}; {label(rows['cur_debt']) or rows['cur_debt']})"),
        sales_note=(f"net revenue ${s[0]:,.0f}M vs ${s[iy]:,.0f}M a year earlier, ${prev_sales:,.0f}M the quarter before"
                    + ("" if ip is not None else f" ({prev_txt})")),
        inventory_note=f"inventories ${inv[0]:,.0f}M ({end}) vs ${inv_prior:,.0f}M a year earlier ({inv_prior_txt})",
        eps_note=f"{eps_basis} " + " vs ".join(eps_txt(x) for x in (e[0], e[iy])),
        shares_note=f"shares used in the per-share calculation {sh[0]:,.0f}M",
        next_print=nxt,
        cash_return_text=(f"no dividend; '{quote(p, CASH_RETURN[qt])}' ({qt} release; display only, the repurchases reach the "
                          "share counts)") if qt in CASH_RETURN else None,
        note=note,
    )
    if ip is None:
        pr["extra_sources"] = pr["extra_sources"] + [pv["source"]]
    PRINTS.append(pr)
    PRQ[qt] = pr

# ── the Q4 prints' full years (a Q4 print's year extends the history from its release until the 10-K), and the one-off tests on
# the items each Q4 release lists in its GAAP to non-GAAP net income reconciliation (every listed line summed, the CB FY2005, TMO
# FY2001, NEM FY2018 and AMD FY2011 rule; recurring lines left out) ──
Q4 = {p["quarter"]: p for p in PRINTS if p["q"] == 4}


def q4_year(qt):
    p, c = PREL[qt], COLS[qt]
    ls = stmt(p)
    rs = {}
    rs["sales"], s = row_in(p, ls, "Net revenue")
    rs["gp"], g = first_label(p, ls, GP_LABELS)
    rs["op"], op = first_label(p, ls, OP_LABELS)
    ptl = [label(l) for l in ls if label(l) and "before" in label(l) and "income taxes" in label(l)]
    rs["pt"], pt = row_in(p, ls, ptl[0])
    eq = [label(l) for l in ls if label(l) and label(l).startswith("Equity")]
    eqv = [0.0] * len(s)
    if eq:
        rs["eq"], eqv = row_in(p, ls, eq[0])
        eqv = [x or 0.0 for x in eqv]
    rs["tax"], tx = first_label(p, ls, TAX_LABELS)
    er, e, sr, sh, _ = eps_rows(p, ls)
    rs["eps"], rs["shares"] = er, sr
    f, f0 = c["fy"], c["fy0"]
    return (s[f], s[f0]), g[f], op[f], pt[f] + eqv[f], tx[f], e[f], sh[f], rs


RECON = {   # quarter -> (GAAP net income row label, the year's $ column in the reconciliation, the listed one-off lines, the
            # recurring lines left out, the discontinued-operations line (the test is on income from continuing operations))
    "Q4 2021": ("GAAP net income / earnings per share", 6,
                ["Loss on debt redemption/conversion", "Acquisition-related costs", "Release of valuation allowance on deferred tax assets"],
                ["(Gains) losses on equity investments, net", "Non-cash interest expense related to convertible debt",
                 "Stock-based compensation", "Equity income in investee", "Income tax provision"], None),
    "Q4 2022": ("GAAP net income / earnings per share", 4,
                ["Loss on debt redemption/conversion", "Acquisition-related costs (1)"],
                ["(Gains) losses on equity investments, net", "Stock-based compensation", "Equity income in investee",
                 "Amortization of acquired intangible assets", "Income tax provision"], None),
    "Q4 2023": ("GAAP net income / earnings per share", 6,
                ["Acquisition-related and other costs (1)"],
                ["(Gains) losses on equity investments, net", "Stock-based compensation", "Equity income in investee",
                 "Amortization of acquisition-related intangibles", "Income tax provision"], None),
    "Q4 2024": ("GAAP net income / earnings per share", 6,
                ["Acquisition-related and other costs (1)", "Inventory loss at contract manufacturer (2)", "Restructuring charges (3)"],
                ["(Gains) losses on equity investments, net", "Stock-based compensation", "Equity income in investee",
                 "Amortization of acquisition-related intangibles", "Income tax provision"], None),
    "Q4 2025": ("GAAP net income / earnings per share", 6,
                ["Acquisition-related and other costs (1)", "Inventory loss at (recovery from) contract manufacturer (2)",
                 "Loss contingency on legal matter", "Restructuring charges (4)", "Release of reserves for uncertain tax positions (5)"],
                ["Stock-based compensation", "Amortization of acquisition-related intangibles", "Gains on long-term investments, net",
                 "Equity income in investee", "Income tax provision"],
                "Loss (Income) from discontinued operations, net of tax (6)"),
}


def one_off_test(qt):
    """The listed one-off lines of the year (the reconciliation's year column), summed, against the year's income from continuing
    operations."""
    p = PREL[qt]
    gl, col, one, rec, disc = RECON[qt]
    ls = block(p, gl, ["Non-GAAP net income"])
    _, ni = row_in(p, ls, gl)
    items = []
    for lab in one:
        r, v = row_in(p, ls, lab)
        items.append((re.sub(r" \(\d\)$", "", lab), v[col] or 0.0))
    for lab in rec:
        if has_label(ls, lab):
            row_in(p, ls, lab)
    dv = 0.0
    if disc:
        _, d = row_in(p, ls, disc)
        dv = d[col] or 0.0
    for l in ls[1:]:          # every reconciling line is read one way or the other, or is empty for the year (a prior year's item)
        lab = label(l)
        if lab and lab not in one + rec + [disc]:
            assert nums(l)[col] in (None, 0.0), (qt, lab)
    net = ni[col] + dv                               # GAAP net income less income from discontinued operations
    adj = sum(v for _, v in items)                   # + a charge added back, - a benefit removed
    without = net + adj
    charges = adj if adj > 0 else 0.0
    benefits = -adj if adj < 0 else 0.0
    distorted = (charges > net) or (benefits > without)
    return dict(net_m=net, gaap_net_m=ni[col], disc_m=-dv, items=items, net_items_m=adj, without_m=without, distorted=distorted,
                eps_total=ni[col + 1])


NONGAAP = {  # the release's non-GAAP diluted EPS for the year (shown only: it also removes stock-based compensation and the
             # amortization of acquisition-related intangibles, which recur)
    2021: "$2.79", 2022: "$3.50", 2023: "$2.65", 2024: "$3.31", 2025: "$4.17"}
FY_TESTS = {}
for qt, p in Q4.items():
    fy = p["fy"]
    t = one_off_test(qt)
    FY_TESTS[fy] = t
    (rv, rv0), g, op, pt, tx, e, sh, rs = q4_year(qt)
    p["rows"].update({f"fy_{k}": v for k, v in rs.items()})
    lst = "; ".join(f"{lab} {'$' if v >= 0 else '$('}{abs(v):,.0f}{'' if v >= 0 else ')'}M" for lab, v in t["items"])
    word = "charges" if t["net_items_m"] >= 0 else "benefits"
    inc = ("income from continuing operations" if t["disc_m"] else "net income")
    test = (f"the {qt} release's listed one-off lines ({lst}) net to ${abs(t['net_items_m']):,.0f}M of {word} against "
            f"${t['without_m']:,.0f}M of {inc} without them (GAAP ${t['net_m']:,.0f}M"
            + (f", net income ${t['gaap_net_m']:,.0f}M with ${t['disc_m']:,.0f}M from discontinued operations" if t["disc_m"] else "")
            + "): neither the AAPL FY2002 test nor its mirror is met, every listed line summed (the AMD FY2011 rule)")
    assert not t["distorted"] and e > 0, (qt, t)
    assert abs(t["eps_total"] - (e if not t["disc_m"] else t["eps_total"])) < 1e-9
    nb = (f"; the company's non-GAAP {NONGAAP[fy]} also removes stock-based compensation and the amortization of "
          "acquisition-related intangibles, which recur (the AVGO, PFE and V rule)")
    p["fy_actual"] = dict(
        fy=fy, fy_label=f"FY{fy % 100:02d}", eps_normalized=e,
        revenue_usd_b=round(rv / 1000, 3), diluted_shares_m=sh,
        excluded_note=None,
        normalization_note=(f"FY{fy % 100:02d} {eps_txt(e)} GAAP diluted EPS"
                            + (" from continuing operations" if t["disc_m"] else "") + f" from the {qt} release, kept: " + test + nb),
        op_margin=r2(op / rv * 100),
        op_margin_note=f"FY{fy % 100:02d} operating income (loss) ${op:,.0f}M / net revenue ${rv:,.0f}M ({qt} release)",
        pretax_margin=r2(pt / rv * 100),
        pretax_margin_note=(f"FY{fy % 100:02d} income (loss)" + (" from continuing operations" if t["disc_m"] else "")
                            + f" before income taxes ${pt:,.0f}M (with the investee line) / net revenue ${rv:,.0f}M ({qt} release)"),
        gross_margin=r2(g / rv * 100), sales_growth=r1(pct(rv0, rv)),
        tax_rate=round(tx / pt, 4),
        tax_note=f"FY{fy % 100:02d} income tax provision (benefit) ${tx:,.0f}M / pre-tax ${pt:,.0f}M",
    )

# ═══════════════════════════════════════════════════════════════════════════════
# GUIDES: the next quarter's revenue, a stated dollar level plus or minus a stated amount (from the Q3 2026 release plus or minus a
# stated percent) in every release (the NVDA level rule: read against the year-ago quarter from its own release); the 2022 fiscal-year
# revenue guides set the segment bridge only (display: the r2 order puts the next quarter first, the ADBE rule); the 8-K of
# 2022-10-06's preliminary Q3 2022 revenue, an estimate for a quarter just ended, read as its guide (the TMO rule)
# ═══════════════════════════════════════════════════════════════════════════════
LEVEL_RE = re.compile(r"AMD expects revenue to be approximately \$([\d.]+) billion, plus or minus (?:\$(\d+) million|(\d+)%)")
FYREV = {  # quarter of the release -> (the fiscal-year revenue sentence, the guided year, (lo, hi) growth in % as the sentence states)
    "Q4 2021": ("For the full year 2022, AMD expects revenue to be approximately $21.5 billion, an increase of approximately 31 "
                "percent over 2021 driven by growth across all businesses.", 2022, (31.0, 31.0)),
    "Q1 2022": ("For the full year 2022, AMD now expects revenue to be approximately $26.3 billion, an increase of approximately 60% "
                "over 2021, up from prior guidance of approximately 31%, driven by the addition of Xilinx and higher server and "
                "semi-custom revenue.", 2022, (60.0, 60.0)),
    "Q2 2022": ("For the full year 2022, AMD continues to expect revenue to be approximately $26.3 billion, plus or minus $300 "
                "million, an increase of approximately 60% over 2021 led by growth in the Data Center and Embedded segments.", 2022,
                (60.0, 60.0)),
    "Q3 2022": ("For the full year 2022, AMD expects revenue to be approximately $23.5 billion, plus or minus $300 million, an "
                "increase of approximately 43% over 2021 led by growth in the Embedded and Data Center segments.", 2022, (43.0, 43.0)),
}
GUIDES = []
for (qt, fy, qn, acc, end, rday, nxt) in REL:
    pr, p = PRQ[qt], PREL[qt]
    nq = next_quarter(qt)
    out = block(p, "Current Outlook", ["AMD will hold a conference call", "AMD Teleconference", "For additional details"])
    sent = [l for l in out if LEVEL_RE.search(l) and re.match(r"For the (first|second|third|fourth) quarter", l)]
    assert len(sent) == 1, (qt, out)
    m = LEVEL_RE.search(sent[0])
    first = sent[0][:sent[0].index(". ") + 1] if ". " in sent[0] else sent[0]
    lead = {"Q1": "first quarter", "Q2": "second quarter", "Q3": "third quarter", "Q4": "fourth quarter"}[nq[:2]]
    assert f"For the {lead} of {nq[-4:]}" in first, (qt, nq, first)
    mid = float(m.group(1)) * 1000
    if m.group(2):
        band = float(m.group(2))
        how = "a stated dollar level plus or minus a stated amount (the NVDA level rule)"
    else:
        band = mid * float(m.group(3)) / 100
        how = (f"a stated dollar level plus or minus a stated {m.group(3)}% (${band:,.0f}M; the NVDA level rule, as NVIDIA's 'plus or "
               "minus 2%')")
    lv = [round(mid - band, 2), round(mid + band, 2)]
    ya = PRQ[year_ago(nq)]
    disp = (how + "; the year-over-year and sequential changes the sentence states are display only; the non-GAAP gross margin "
            "outlook is a component (display only: no operating margin guide)")
    if qt == "Q3 2022":
        disp += ("; '" + quote(p, "AMD's fourth quarter is a 14-week quarter.") + "' (display only: the level is read against the "
                 "13-week year-ago quarter as published)")
    if qt == "Q4 2025":
        disp += "; the MI308 sales to China the sentence includes are in the level as stated"
    if qt == "Q2 2025":
        disp += ("; '" + quote(p, "Our current outlook does not include any revenue from AMD Instinct MI308 shipments to China as our "
                                  "license applications are currently under review by the U.S. Government.") + "' (display only)")
    g = dict(fy=int(nq[-4:]), published=pr["published"], source=pr["source"], doc=f"{qt} release", quarter=nq,
             level_stated=True, level_m=lv, prior_label=ya["quarter"], prior_sales_m=ya["raw"]["sales_m"],
             prior_source=ya["source"], quote=quote(p, first), display=disp)
    g["yoy_pct"] = [r1(pct(g["prior_sales_m"], x)) for x in lv]
    if qt in FYREV:
        fs, fyy, rng = FYREV[qt]
        g["fy_revenue"] = dict(fy=fyy, quote=quote(p, fs), growth_pct=list(rng),
                               reading=("the fiscal-year revenue guide's stated growth sets the segment bridge's total only "
                                        "(display; the r2 order puts the next quarter first, the ADBE rule)"))
    GUIDES.append(g)
    if qt == "Q2 2022":     # the 8-K of 2022-10-06: preliminary Q3 2022 revenue, before the Q3 2022 print
        sid_p, PP = source("0000002488-22-000163", "eightk", "EX-99.1*.rows.txt",
                           "AMD 8-K of 2022-10-06 (exhibit 99.1): 'AMD Announces Preliminary Third Quarter 2022 Financial Results'",
                           "the preliminary Q3 2022 revenue for the quarter just ended (read as its guide, the TMO rule)")
        ya3 = PRQ["Q3 2021"]
        gp = dict(fy=2022, published=SOURCES[sid_p]["published"], source=sid_p, doc="8-K of 2022-10-06", quarter="Q3 2022",
                  level_stated=True, level_m=[5600.0, 5600.0], prior_label="Q3 2021", prior_sales_m=ya3["raw"]["sales_m"],
                  prior_source=ya3["source"],
                  quote=quote(PP, "Preliminary third quarter revenue of approximately $5.6 billion, lower than prior outlook of $6.7 "
                                  "billion plus or minus $200 million, primarily due to weaker Client segment revenue"),
                  display=("'" + quote(PP, "Third quarter operating expenses are expected to be approximately $2.4 billion and non- "
                                           "GAAP operating expenses are expected to be approximately $1.5 billion.")
                           + "' (a cost component, display only); the gross margin words display only"),
                  estimate_after_end=("an estimate for the quarter that ended on September 24, 2022, made before its print: read as "
                                      "that quarter's guide (the TMO rule for an estimate of a quarter just ended, as the 8-Ks of "
                                      "2011-01-10 and 2012-10-11)"))
        gp["yoy_pct"] = [r1(pct(gp["prior_sales_m"], x)) for x in gp["level_m"]]
        GUIDES.append(gp)
GUIDES.sort(key=lambda g: (g["published"], int(g["source"][3:])))

# ═══════════════════════════════════════════════════════════════════════════════
# HISTORY VINTAGES: the FY2021-FY2025 10-Ks. Item 6 is reserved in each, so each takes its three years from its statement of
# operations (EPS from continuing operations where reported) and carries the earlier years from the latest earlier vintage; the
# ten fiscal years to the latest one (FY2011 leaves with the FY2021 10-K, FY2012 with FY2022, ..., FY2015 with FY2025)
# ═══════════════════════════════════════════════════════════════════════════════
TENK = {2021: "0000002488-22-000016", 2022: "0000002488-23-000047", 2023: "0000002488-24-000012", 2024: "0000002488-25-000012",
        2025: "0000002488-26-000018"}
DIV = "The expected dividend yield is zero as the Company does not expect to pay dividends in the near future."
FIRST = {y: "We are a global semiconductor company." for y in (2021, 2022, 2023)}
FIRST[2024] = ("AMD is the high performance and adaptive computing leader, powering the products and services that help solve the "
               "world’s most important challenges.")
FIRST[2025] = "AMD drives innovation in high performance and AI computing to solve the world’s most important challenges."
CYC = ("The semiconductor industry is highly cyclical and has experienced severe downturns that have materially adversely affected, "
       "and may continue to materially adversely affect, our business in the future.")
INTEL = ("Intel Corporation’s dominance of the microprocessor market and its aggressive business practices may limit our ability "
         "to compete effectively on a level playing field.")
NVIDIA = ("Nvidia’s dominance in the graphics processing unit market and its aggressive business practices may limit our ability to "
          "compete effectively on a level playing field.")
COMPETE = {2021: [INTEL], 2022: [INTEL], 2023: [INTEL], 2024: [INTEL, NVIDIA],
           2025: ["The markets in which our products are sold are highly competitive and rapidly evolving."]}
EXCH = "Our common stock is listed on The NASDAQ Global Select Market (NASDAQ) under the symbol “AMD”."
CLOUD_Q = {2021: ("Servers are also used in cloud computing, which is a computing model where data, applications and services are "
                  "delivered over the internet or an intranet which can be rapidly provisioned and released with minimal effort."),
           2022: ("Our microprocessor customers consist primarily of original equipment manufacturers (OEMs), large public cloud "
                  "service providers, original design manufacturers (ODMs), system integrators and independent distributors in both "
                  "domestic and international markets.")}
for _y in (2023, 2024, 2025):
    CLOUD_Q[_y] = ("Hyperscale data centers use these products to operate web-based applications or to support public cloud computing "
                   "and storage service offerings, including but not limited to AI workloads such as generative AI models.")
STREAM_Q = {2023: ("We launched the AMD Alveo™ MA35D media accelerator to power live interactive streaming services at scale, as well "
                   "as the AMD Alveo UL3524 accelerator card.")}
CRYPTO_Q = {2021: "In addition, the GPU market has at times seen elevated demand due to the application of GPU products to "
                  "cryptocurrency mining."}
CRYPTO_Q[2022] = CRYPTO_Q[2021]
for _y in (2023, 2024, 2025):
    CRYPTO_Q[_y] = "In addition, our GPU revenue in the past has been affected in part by the volatility of the cryptocurrency mining market."
CLIMATE_Q = {2021: ("In addition, our worldwide operations (or those of our business partners) could be subject to natural disasters "
                    "and climate change such as earthquakes, tsunamis, flooding, typhoons, droughts, fires, extreme heat and volcanic "
                    "eruptions that disrupt our operations, or those of our manufacturers, vendors or customers.")}
CLIMATE_Q[2022] = CLIMATE_Q[2021]
CLIMATE_Q[2023] = CLIMATE_Q[2024] = "Climate change may have an adverse impact on our business and the business of our suppliers and customers."
CLIMATE_Q[2025] = "Climate change may adversely affect our business, as well as that of our suppliers and customers."
AUTO_Q = "3D graphics performance and 4K multimedia requirements of automotive infotainment systems."
AI_Q = {2021: ("We also invest in high-performance GPUs and software for markets such as gaming, compute, artificial intelligence, cloud "
               "gaming, and virtual and augmented reality."),
        2022: ("Our strategy is focused on five strategic pillars: compute technology leadership, expanding data center leadership, "
               "enabling pervasive artificial intelligence (AI), providing software platforms and developer enablement, and designing "
               "custom silicon and solutions."),
        2023: ("For instance, in our Data Center segment, we offer products that are optimized for generative AI applications and in "
               "the fourth quarter of 2023, we experienced significant demand for our AI accelerators."),
        2024: ("For instance, in our Data Center segment, we offer products that are optimized for generative AI applications and since "
               "the fourth quarter of 2023, we have experienced significant demand for our AI accelerators."),
        2025: ("In our Data Center segment, we offer products that are optimized for generative AI applications and since 2024, we "
               "have experienced significant demand for our AI accelerators.")}
BUSINESS = {
    2021: "x86 microprocessors, APUs, chipsets and discrete and professional graphics (Computing and Graphics) and server and embedded processors, semi-custom SoCs and IP licensing (Enterprise, Embedded and Semi-Custom)",
    2022: "server CPUs, data center GPUs, DPUs, FPGAs and adaptive SoCs (Data Center), client processors (Client), discrete GPUs and semi-custom SoCs (Gaming) and embedded processors, FPGAs and adaptive SoCs (Embedded)",
}
BUSINESS[2023] = BUSINESS[2024] = BUSINESS[2022]
BUSINESS[2025] = ("AI accelerators, server CPUs, GPUs, DPUs, FPGAs and adaptive SoCs (Data Center), client processors, discrete GPUs and "
                  "semi-custom SoCs (Client and Gaming) and embedded processors, FPGAs and adaptive SoCs (Embedded)")
SEGS = {2021: [("Computing and Graphics",) * 2, ("Enterprise, Embedded and Semi-Custom",) * 2],
        2022: [(x, x) for x in ("Data Center", "Client", "Gaming", "Embedded")]}
SEGS[2023] = SEGS[2024] = SEGS[2022]
SEGS[2025] = [("Data Center", "Data Center"), ("Total Client and Gaming", "Client and Gaming"), ("Embedded", "Embedded")]
SEG_HEAD = "The following table provides a summary of net revenue"


def why(p, y):
    return (f"'{quote(p, FIRST[y])}' " + " ".join(f"'{quote(p, c)}'" for c in COMPETE[y]) + f" '{quote(p, CYC)}' The 10-K calls "
            "the semiconductor industry cyclical, not AMD's own business (the AVGO and MU reading: DURABLE, label only)")


def theme_reading(p, y):
    """AMD's own words, read for each theme live from 2015 (the builder names the ones live on AS_OF)."""
    doc = f"FY{y} 10-K"
    t = norm(text(p)).lower()
    assert "e-commerce" not in t and "ecommerce" not in t, y
    assert "fossil" not in t, y
    assert "electric vehicle" not in t and "electric car" not in t and "autonomous driving" not in t, y
    assert "glp-1" not in t and "glp1" not in t and "obesity" not in t, y
    st = (f"the {doc} names streaming only as a workload AMD's chips serve: '{quote(p, STREAM_Q[y])}'" if y in STREAM_Q else
          f"the {doc} does not use the word streaming")
    if y not in STREAM_Q:
        assert "streaming" not in t, y
    ghg = ("greenhouse" in t)
    return {"ECOMMERCE": f"the {doc} does not mention e-commerce, and AMD is a chip supplier, not a physical retailer",
            "STREAMING": st + "; AMD sells no pay-TV",
            "ENERGY_TRANSITION": (f"the {doc} names climate change only as a risk to AMD's own operations and costs: "
                                  f"'{quote(p, CLIMATE_Q[y])}'"
                                  + ("; its greenhouse gas words are regulation and reporting costs and its credit facility's "
                                     "sustainability-linked pricing" if ghg else "")
                                  + "; AMD holds no reserves and refines nothing (the INTC reading)"),
            "EV": (f"the {doc} names no electric vehicle or autonomous driving; it names automotive only as a market AMD's embedded "
                   f"products serve ('{quote(p, AUTO_Q)}'), and AMD makes no combustion powertrain, auto part or fuel"),
            "CRYPTO": (f"the {doc} names cryptocurrency mining as a source of demand for AMD's GPUs: '{quote(p, CRYPTO_Q[y])}'; AMD "
                       "is no payments network, bank, exchange or remittance business (the NVDA reading: its own market, not a "
                       "substitute)"),
            "GENAI": (f"the {doc} names AI only as AMD's own market and offering: '{quote(p, AI_Q[y])}'; AMD sells no software "
                      "seats, IT services, BPO hours, information, search or education content that AI would substitute (the NVDA "
                      "and AVGO reading: its own market, not a substitute)"),
            "GLP1": (f"the {doc} names no GLP-1 drug or obesity; AMD sells no snacks, beverages or medical devices"),
            }


def fy_ends(ys):
    out = {}
    for y in ys:
        d = dt.date(y, 12, 31)
        out[str(y)] = (d - dt.timedelta((d.weekday() - 5) % 7)).isoformat()
    return out


VINTAGES = []
prev = BASE["history_vintages"][-1]
for y, acc in TENK.items():
    sid, p = source(acc, "tenk", "10-K__*.rows.txt", f"AMD FY{y} 10-K",
                    f"the FY{y} history vintage (the statement of operations' three years: EPS, net revenue, diluted shares, "
                    "margins; segments, cash flow, balance sheet, Items 1, 1A and 5)")
    st = block(p, "Consolidated Statements of Operations", ["Consolidated Balance Sheets", "Consolidated Statements of Comprehensive"],
               last=False)
    # the statement itself (the first 'Consolidated Statements of Operations' line followed by its 'Year Ended' header)
    ls_all = text(p).split("\n")
    i0 = next(k for k, l in enumerate(ls_all) if l.strip() == "Consolidated Statements of Operations"
              and any(DATE_RE.search(x) for x in ls_all[k + 1:k + 4]) and "Net revenue |" in "".join(ls_all[k + 1:k + 8]))
    st = ls_all[i0:i0 + 60]
    st = st[:next(k for k, l in enumerate(st) if k > 0 and "Consolidated Statements of Comprehensive" in l)]
    hd = header_dates(st)
    yrs = [str(y - k) for k in range(3)]
    assert [h[:4] for h in hd] == yrs and hd == list(fy_ends([y - 2, y - 1, y]).values())[::-1], (y, hd)
    rr, rv = row_in(p, st, "Net revenue")
    if any(has_label(st, x) for x in CONT_EPS):
        re_, e = first_label(p, st, CONT_EPS)
        eps_basis = "from continuing operations"
    else:
        re_, e = row_in(p, st, "Diluted", 0)
        eps_basis = ""
    rs_, sh = row_in(p, st, "Diluted", 0, after="Shares used in per share calculation")
    rg, gmv = first_label(p, st, GP_LABELS)
    ro, op = first_label(p, st, OP_LABELS)
    rt, tx = first_label(p, st, TAX_LABELS)
    eql = [label(l) for l in st if label(l) and label(l).startswith("Equity")]
    eqv = 0.0
    if eql:
        req, eqr = row_in(p, st, eql[0])
        eqv = eqr[0] or 0.0
    ptl = [label(l) for l in st if label(l) and "before" in label(l) and "income taxes" in label(l)]
    rpt_r, ptv = row_in(p, st, ptl[0])
    pt0 = ptv[0] + eqv
    assert len(e) == len(rv) == len(sh) == 3, (y, e, rv, sh)
    i1 = next(k for k, l in enumerate(ls_all) if l.startswith(SEG_HEAD) and "by segment" in l)
    segt = ls_all[i1:i1 + 40]
    segr = segt[:next(k for k, l in enumerate(segt) if l.startswith("Total net revenue"))]
    groups, seg_rows = [], []
    for lab, nm in SEGS[y]:
        sr, sv = row_in(p, segr, lab)
        seg_rows.append(sr)
        groups.append([nm, round(sv[0] / 1000, 3), r1(pct(sv[1], sv[0])) if sv[1] else None])
    rc, cfo = first_label(p, ls_all, ["Net cash provided by operating activities of continuing operations",
                                      "Net cash provided by operating activities"])
    rk, cap = first_label(p, ls_all, ["Purchases of property and equipment", "Purchases of property, plant and equipment"])
    bs = block(p, "Consolidated Balance Sheets", ["Total liabilities and", "Total Liabilities and"])
    rcs, cash = row_in(p, bs, "Cash and cash equivalents")
    cash_m, cash_rows = cash[0], [rcs]
    for lab in CASH_LABELS:
        if has_label(bs, lab):
            rm, mv = row_in(p, bs, lab)
            cash_m += mv[0] or 0.0
            cash_rows.append(rm)
    epsd, revd, shd = dict(zip(yrs, e)), dict(zip(yrs, rv)), dict(zip(yrs, sh))
    keep = lambda k: int(k) > y - 10                    # the ten fiscal years to the latest one
    eps_norm = {k: v for k, v in prev["eps_normalized"].items() if k not in epsd and keep(k)}
    eps_src = {k: v for k, v in prev["eps_sources"].items() if k not in epsd and keep(k)}
    excl = {k: v for k, v in prev["eps_excluded"].items() if k not in epsd and keep(k)}
    kept_txt = []
    for k, v in epsd.items():
        assert v is not None and v > 0, (k, v)          # no loss year in 2019-2025
        if int(k) in FY_TESTS:      # kept by the one-off tests on its Q4 release's listed lines
            t = FY_TESTS[int(k)]
            assert not t["distorted"], (k, t)
            kept_txt.append(f"FY{k[2:]} {eps_txt(v)} kept (its Q4 release's listed one-off lines net to "
                            f"${abs(t['net_items_m']):,.0f}M of {'charges' if t['net_items_m'] >= 0 else 'benefits'} against "
                            f"${t['without_m']:,.0f}M without them)")
        else:                       # FY2019-FY2020: kept by the AMD 2018-2021 batch's tests, the same figure as its vintage
            assert prev["eps_normalized"].get(k) == v, (k, v, prev["eps_normalized"].get(k))
        eps_norm[k], eps_src[k] = v, sid
        excl.pop(k, None)
    excl = dict(sorted(excl.items()))
    rev = {**{k: v for k, v in prev["revenue_usd_b"].items() if k not in revd and keep(k)},
           **{k: round(v / 1000, 3) for k, v in revd.items()}}
    rev_src = {**{k: v for k, v in prev["revenue_sources"].items() if k not in revd and keep(k)}, **{k: sid for k in revd}}
    shs = {**{k: v for k, v in prev["diluted_shares_m"].items() if k not in shd and keep(k)}, **shd}
    shs_src = {**{k: v for k, v in prev["shares_sources"].items() if k not in shd and keep(k)}, **{k: sid for k in shd}}
    for k in revd:                  # a carried year's figures are unchanged where this 10-K reprints them (no restatement)
        if k in prev["revenue_usd_b"]:
            assert prev["revenue_usd_b"][k] == round(revd[k] / 1000, 3) and prev["diluted_shares_m"][k] == shd[k], (y, k)
    rev, rev_src = dict(sorted(rev.items())), dict(sorted(rev_src.items()))
    shs, shs_src = dict(sorted(shs.items())), dict(sorted(shs_src.items()))
    eps_norm, eps_src = dict(sorted(eps_norm.items())), dict(sorted(eps_src.items()))
    assert all(keep(k) for d in (rev, shs, eps_norm, excl) for k in d) and len(rev) == 10, (y, sorted(rev))
    assert set(eps_norm) | set(excl) == set(rev), (y, "every year is kept or excluded")
    left = sorted({k for k in prev["revenue_usd_b"] if not keep(k)})
    cur_rev, prev_rev = revd[str(y)], revd[str(y - 1)]
    src_title = lambda s: SOURCES.get(s, BASE["sources"].get(s, {})).get("title", s)
    V = dict(prev)
    V.update(
        published=SOURCES[sid]["published"], sources=[sid], fy_label=f"FY{y % 100:02d}",
        why=why(p, y),
        eps_normalized=eps_norm, eps_sources=eps_src, eps_excluded=excl,
        revenue_usd_b=rev, revenue_sources=rev_src, diluted_shares_m=shs, shares_sources=shs_src,
        fiscal_year_ends=fy_ends([y - 2, y - 1, y]),
        normalization=("GAAP diluted EPS" + (" (from continuing operations where reported)" if eps_basis else "")
                       + ", each year from the latest filing that reports it, the ten fiscal years to "
                       f"FY{y} (Item 6 is reserved, so the FY{y} 10-K gives three years from its statement of operations and the "
                       "earlier years are carried): " + ", ".join(f"FY{k[2:]} " + (f"the FY{y} 10-K" if eps_src[k] == sid else
                                                                                     "carried from " + src_title(eps_src[k]))
                                                                   for k in eps_norm)
                       + "; FY2018-FY2020 kept by the 2018-2021 one-off tests; " + "; ".join(kept_txt)
                       + (f"; FY{left[-1][2:]} leaves (the ten fiscal years to the latest one)" if left else "")),
        prev_fy_op_margin=r2(op[0] / cur_rev * 100),
        prev_fy_op_margin_note=f"FY{y % 100:02d} operating income (loss) ${op[0]:,.0f}M / net revenue ${cur_rev:,.0f}M (FY{y} 10-K)",
        prev_fy_pretax_margin=r2(pt0 / cur_rev * 100),
        prev_fy_pretax_margin_note=(f"FY{y % 100:02d} income (loss)" + (" from continuing operations" if eps_basis else "")
                                    + f" before income taxes ${pt0:,.0f}M"
                                    + (" (with the investee line of the statement of operations)" if eqv else "")
                                    + f" / net revenue ${cur_rev:,.0f}M (FY{y} 10-K, the statement of operations)"),
        prev_fy_gross_margin=r2(gmv[0] / cur_rev * 100), prev_fy_sales_growth=r1(pct(prev_rev, cur_rev)),
        tax_rate=round(tx[0] / pt0, 4),
        tax_note=f"FY{y % 100:02d} income tax provision (benefit) ${tx[0]:,.0f}M / pre-tax ${pt0:,.0f}M (FY{y} 10-K)",
        fcf_b=round((cfo[0] + cap[0]) / 1000, 3), fcf_label=f"FY{y % 100:02d}",
        fcf_note=(f"{label(rc).lower()} ${cfo[0]:,.0f}M less purchases of property and equipment ${-cap[0]:,.0f}M"),
        cash_b=round(cash_m / 1000, 3), dividend_annual=0.0,
        dividend_note=f"none: '{quote(p, DIV)}' (FY{y} 10-K)",
        cash_return_text=f"no dividend ('{DIV}', FY{y} 10-K); share repurchases, where made, reach the share counts",
        business_line=BUSINESS[y],
        groups=groups,
        groups_basis=f"FY{y % 100:02d} segment net revenue (FY{y} 10-K)",
        exchange="NASDAQ", exchange_quote=quote(p, EXCH),
        rows=dict(eps=re_, sales=rr, shares=rs_, oi=ro, pt=rpt_r, gm=rg, tax=rt, cfo=rc, capex=rk, cash=cash_rows, segments=seg_rows),
        cloud_quote=quote(p, CLOUD_Q[y]), cloud_doc=f"FY{y} 10-K",
        theme_reading=theme_reading(p, y),
    )
    V.pop("eps_first_excluded", None)
    VINTAGES.append(V)
    prev = V

# ── other filings read (dated; display only, no model input) ──
OTHER = [
    ("0000002488-22-000031", "AMD 8-K of 2022-02-14 (Items 1.01, 2.01, 2.03, 5.02, 7.01): the completion of the Xilinx acquisition",
     "text only: Xilinx in the figures from the Q1 2022 print, as published (pro forma figures unused)",
     "On February 14, 2022, Advanced Micro Devices, Inc. (“AMD”) completed the previously announced acquisition of Xilinx, Inc. "
     "(“Xilinx”) pursuant to the Agreement and Plan of Merger, dated October 26, 2020 (the “Merger Agreement”), by and among AMD, "
     "Thrones Merger Sub, Inc., a wholly owned subsidiary of AMD (“Merger Sub”), and Xilinx."),
    ("0000002488-25-000039", "AMD 8-K of 2025-04-16 (Item 8.01): the MI308 export control",
     "text only: an estimate of charges ('up to approximately $800 million'), no guided figure; the charges are in the Q2 2025 print",
     "The Company expects that the Export Control may result in charges of up to approximately $800 million in inventory, purchase "
     "commitments and related reserves."),
    ("0001193125-25-067902", "AMD 8-K of 2025-03-31 (Items 2.01, 2.03, 3.02, 7.01): the completion of the ZT Systems acquisition",
     "text only: ZT Systems in the figures as published (its manufacturing business in discontinued operations)",
     "On March 31, 2025 (the “Closing Date”), Advanced Micro Devices, Inc., a Delaware corporation (“AMD”), completed the previously "
     "announced acquisition of ZT Group Int’l, Inc., a New Jersey corporation (“ZT”), pursuant to the Stock Purchase Agreement (the "
     "“Purchase Agreement”), by and among AMD, ZT, the selling stockholders identified therein from time to time (the “Sellers”) and "
     "Frank Zhang, as the representative of the Sellers."),
    ("0001193125-25-122121", "AMD 8-K of 2025-05-19 (Items 1.01, 7.01): the agreement to sell ZT Systems' manufacturing business",
     "text only: the manufacturing business in discontinued operations from the Q2 2025 print, as published",
     "On May 18, 2025 (the “Signing Date”), Advanced Micro Devices, Inc., a Delaware corporation (“AMD”), AMD Design, LLC, a Delaware "
     "limited liability company and a direct wholly owned subsidiary of AMD (the “Seller”), and ZT Group Int’l, Inc., a New Jersey "
     "corporation and a direct wholly owned subsidiary of the Seller (the “Company”), entered into an Equity Purchase Agreement (the "
     "“Agreement”) with Sanmina Corporation, a Delaware corporation (“Buyer”), pursuant to which the Seller will sell all of the equity "
     "interests of the Company to Buyer (the “Equity Sale”)."),
    ("0001193125-25-250803", "AMD 8-K of 2025-10-27 (Items 2.01, 7.01): the sale of ZT Systems' manufacturing business to Sanmina",
     "text only: the discontinued operation as published",
     "On October 27, 2025, Advanced Micro Devices, Inc. (“AMD”) completed the previously announced sale of ZT Group Int’l, Inc. (“ZT”) "
     "pursuant to the Equity Purchase Agreement (the “Purchase Agreement”) dated as of May 18, 2025, by and among AMD, ZT, AMD Design, "
     "LLC, a wholly owned subsidiary of AMD (the “Seller”), and Sanmina Corporation (“Sanmina”)."),
    ("0001193125-25-230895", "AMD 8-K of 2025-10-06 (Items 1.01, 3.02, 7.01): the OpenAI warrant",
     "text only: a performance-based warrant for up to 160 million shares; vested shares reach the diluted share counts as published",
     "On October 5, 2025, Advanced Micro Devices, Inc. (the “Company”) issued to OpenAI OpCo, LLC (“Warrantholder”) a warrant (the "
     "“Warrant”) to purchase up to an aggregate of 160 million shares of common stock of the Company (the “Warrant Shares”) at an "
     "exercise price of $0.01 per share."),
    ("0000002488-26-000045", "AMD 8-K of 2026-02-24 (Items 1.01, 3.02, 7.01): the Meta warrant",
     "text only: a performance-based warrant for up to 160 million shares; vested shares reach the diluted share counts as published",
     "On February 23, 2026, in connection with a strategic arrangement between Advanced Micro Devices, Inc. (“AMD”) and Meta Platforms, "
     "Inc. (“Meta\") governing the purchase of AMD Instinct™ GPU products by Meta, AMD issued to Meta a performance-based warrant (the "
     "“Warrant”) to purchase up to an aggregate of 160 million shares of common stock of AMD (the “Warrant Shares”) at an exercise "
     "price of $0.01 per share."),
    ("0001193125-26-462340", "AMD 8-K/A of 2026-11-16 (Item 3.02): the World Labs acquisition's shares",
     "text only: the acquisition closed 2026-11-13, after the last print of the range",
     "The closing of the Acquisition occurred on November 13, 2026, and the Company issued an aggregate of 14,978,322 shares of Common "
     "Stock to former stockholders of World Labs in accordance with the terms of the Merger Agreement."),
    ("0000002488-26-000021", "AMD 10-K/A of 2026-02-04 (Amendment No. 1 to the FY2025 10-K): MD&A presentation corrections",
     "text only: it corrects MD&A narrative figures and changes no statement figure a model reads, so it is no vintage",
     "Except as described above, this Amendment does not amend, update or change any other items or disclosures contained in the "
     "Original Filing."),
]
for acc, title, sup, q in OTHER:
    sub = "tenk" if acc == "0000002488-26-000021" else "eightk"
    pat = "10-K_A__*.rows.txt" if sub == "tenk" else "8-K*.rows.txt"
    _sid, _p = source(acc, sub, pat, title, sup)
    quote(_p, q)

# ── assemble: every earlier fact unchanged, appended in publication order ──
F = copy.deepcopy(BASE)
F["_doc_2022_2026"] = (
    "2022-2026 appended by retro/generators/amd/gen_amd_2226.py from the filings accepted 2022-01-01 to 2026-11-27 (and the 2021 "
    "10-Qs for the year-ago inventories; a full-data batch: www.sec.gov and data.sec.gov served a generic client name on 2026-12-02); "
    "every earlier fact unchanged (asserted). Vintages: the FY2021-FY2025 10-Ks, Item 6 reserved, so three years from each statement "
    "of operations and the earlier years carried, the ten fiscal years to the latest one. Prints: the Q4 2021 to Q3 2026 releases, all "
    "after the close; the year-ago quarters' inventories from their 10-Qs; Xilinx (2022-02-14), Pensando (2022) and ZT Systems "
    "(2025-03-31) in the figures as published, ZT Systems' manufacturing business discontinued (EPS from continuing operations where "
    "reported). FY2021-FY2025 are kept at GAAP by the one-off tests on each Q4 release's listed lines. Guides: the next quarter's "
    "revenue, a dollar level plus or minus a stated amount (from the Q3 2026 release a stated percent) in every release; the 8-K of "
    "2022-10-06's preliminary Q3 2022 revenue (the TMO rule); the 2022 fiscal-year revenue guides set the segment bridge only.")
F["sources"].update(SOURCES)
F["sources"] = dict(sorted(F["sources"].items(), key=lambda kv: int(kv[0][3:])))
F["history_vintages"] += VINTAGES
F["prints"] += PRINTS
F["guides"] += GUIDES
for k in ("rule_t", "events", "company_names", "splits", "dividends", "price_basis", "ticker", "fiscal_calendar", "listings"):
    assert F[k] == BASE0[k], k
for k in ("history_vintages", "prints", "guides"):
    assert F[k][:len(BASE0[k])] == BASE0[k], k
    assert all(x["published"] >= START for x in F[k][len(BASE0[k]):]), k
    assert [x["published"] for x in F[k]] == sorted(x["published"] for x in F[k]), (k, "publication order")
assert all(F["sources"][k] == v for k, v in BASE0["sources"].items())
assert all(START <= s["published"] <= CUT for k, s in SOURCES.items() if "10-Q" not in s["title"] or s["published"] >= START)
order = [k for k in BASE0 if k.startswith("_doc")] + ["_doc_2022_2026"] + [k for k in BASE0 if not k.startswith("_doc")]
F = {k: F[k] for k in order}

out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(D, "checklist_amd_2226.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        same = fh.read() == out
    print("AMD.json reproduced byte for byte" if same else "AMD.json DIFFERS from the generator's output")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
print(f"wrote {OUT}: +{len(SOURCES)} sources, +{len(VINTAGES)} vintages, +{len(PRINTS)} prints, +{len(GUIDES)} guides; "
      f"{sum(len(v) for v in CHECKLIST.values())} quoted strings -> {os.path.join(D, 'checklist_amd_2226.json')}")
for pr in PRINTS:
    print(pr["quarter"], pr["published"], pr["sales_pct"], pr["seq_pct"], pr["gross_margin_bp"], pr["opex_gap_pp"],
          pr["inventory_gap_pp"], pr["op_margin_bp"], pr["eps_q"], pr["eps_q_prior"], pr["diluted_shares_m"], pr["cash_b"],
          pr.get("fy_actual", {}).get("eps_normalized"), pr.get("fy_actual", {}).get("revenue_usd_b"))
for y, t in FY_TESTS.items():
    print("one-off test", y, t)
for v in VINTAGES:
    print(v["fy_label"], v["published"], v["eps_normalized"], list(v["eps_excluded"]), list(v["revenue_usd_b"]), v["diluted_shares_m"],
          v["prev_fy_op_margin"], v["tax_rate"], v["groups"], v["cash_b"], v["fcf_b"])
for g in GUIDES:
    print(g["published"], g["doc"], g["quarter"], g["level_m"], g["prior_label"], g["prior_sales_m"], g.get("yoy_pct"),
          (g.get("fy_revenue") or {}).get("growth_pct"))
