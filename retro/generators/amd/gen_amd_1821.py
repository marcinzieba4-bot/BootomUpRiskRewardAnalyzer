#!/usr/bin/env python3
"""
Extend retro/facts/AMD.json (Advanced Micro Devices, Inc., NASDAQ: AMD, CIK 2488) with 2018-2021: the facts public from 2018-01-01
to 2021-12-31, from AMD's own filings.

    python3 -I retro/generators/amd/gen_amd.py FILINGS_DIR             # the 2008-2009 sheet
    python3 -I retro/generators/amd/gen_amd_1013.py FILINGS_DIR        # + 2010-2013
    python3 -I retro/generators/amd/gen_amd_1417.py FILINGS_DIR        # + 2014-2017
    python3 -I retro/generators/amd/gen_amd_1821.py FILINGS_DIR [--check]
    python3 -I retro/tools/verbatim.py FILINGS_DIR/checklist_amd_1821.json

FILINGS_DIR is the edgar.py download directory (session scratchpad, never committed):
    python3 retro/tools/edgar.py index 2488 DIR
    python3 retro/tools/edgar.py fetch 2488 DIR --from 2017-04-01 --to 2021-12-31 --forms 10-Q
    python3 retro/tools/edgar.py fetch 2488 DIR --from 2018-01-01 --to 2021-12-31 --forms 8-K 8-K/A 10-K 10-K/A
The base is retro/facts/AMD.json as gen_amd_1417.py writes it (the 2008-2017 sheet): every earlier source, vintage, print, guide,
listing and the rule-T block are asserted unchanged, and this script only appends. As in the earlier generators, every raw figure is
read from its own labelled row (a release's statement of operations, balance sheet and GAAP to non-GAAP reconciliation, a 10-Q's
balance sheet, a 10-K's selected financial data, statement of operations, segment table, cash flow statement and balance sheet), every
rate and every one-off test is computed, every quoted sentence is asserted word for word in its own filing, and
DIR/checklist_amd_1821.json is written for retro/tools/verbatim.py. Each source's date comes from EDGAR's acceptance time (UTC,
converted to ET): accepted at or after 16:00 ET, the next trading day; before 09:30 ET, that day (public before the open). Only
filings accepted on or before 2021-12-31 are read (the year-ago quarters' 10-Qs of 2017 included).
--check compares the output with the committed fact sheet (which must then hold the 2018-2021 facts already: the base is cut back to
2017 first).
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
CUT = "2021-12-31"
D = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST = {}
N0 = 106                     # the first new source id (AMD106)

sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402
_c = retro_tool.chart("AMD")
DAYS = sorted({dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
               for t, c in zip(_c["timestamp"], _c["indicators"]["quote"][0]["close"]) if c is not None})
ALLROWS = {r[3]: r for r in json.load(open(os.path.join(D, "allrows.json"), encoding="utf-8"))}

with open(OUT, encoding="utf-8") as fh:
    BASE = json.load(fh)
if CHECK:      # the committed sheet holds the 2018-2021 facts: cut it back to the 2008-2017 base (everything published before 2018)
    BASE = {**BASE,
            "sources": {k: v for k, v in BASE["sources"].items() if int(k[3:]) < N0},
            **{k: [x for x in BASE[k] if x["published"] < "2018-01-01"] for k in ("history_vintages", "prints", "guides", "listings")}}
    BASE.pop("_doc_2018_2021", None)
BASE0 = copy.deepcopy(BASE)
assert all(x["published"] < "2018-01-01" for k in ("history_vintages", "prints", "guides", "listings") for x in BASE[k])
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


def row_in(p, ls, label, nth=0, after=None):
    """The nth row of the slice ls whose first cell is exactly label (optionally after the first line containing after)."""
    if after is not None:
        ls = ls[next(k for k, l in enumerate(ls) if after in l):]
    rs = [l for l in ls if "|" in l and l.split("|")[0].strip() == label]
    assert len(rs) > nth, (p, label)
    quote(p, rs[nth])
    return rs[nth], nums(rs[nth])


def first_label(p, ls, labels, nth=0, after=None):
    """The row of the first label in labels present in the slice."""
    for lab in labels:
        sub = ls if after is None else ls[next(k for k, l in enumerate(ls) if after in l):]
        if any("|" in l and l.split("|")[0].strip() == lab for l in sub):
            return row_in(p, ls, lab, nth, after)
    raise AssertionError((p, labels))


def has_label(ls, lab):
    return any("|" in l and l.split("|")[0].strip() == lab for l in ls)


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


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# The year-ago quarters' 10-Qs (inventories at the year-ago quarter end): Q1-Q3 2017 to Q1-Q3 2020
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
TENQ = {
    "Q1 2017": "0000002488-17-000107", "Q2 2017": "0000002488-17-000156", "Q3 2017": "0000002488-17-000227",
    "Q1 2018": "0000002488-18-000068", "Q2 2018": "0000002488-18-000128", "Q3 2018": "0000002488-18-000189",
    "Q1 2019": "0000002488-19-000045", "Q2 2019": "0000002488-19-000104", "Q3 2019": "0000002488-19-000159",
    "Q1 2020": "0000002488-20-000051", "Q2 2020": "0000002488-20-000103", "Q3 2020": "0000002488-20-000164",
}
PQ = {}

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# QUARTERLY PRINTS: the earnings releases (8-K exhibit 99.1), Q4 2017 to Q3 2021
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
REL = [  # quarter, fy, q, accession, period end, release day text, next print
    ("Q4 2017", 2017, 4, "0000002488-18-000014", "2017-12-30", "Jan 30", "Q1 2018 print (late April)"),
    ("Q1 2018", 2018, 1, "0000002488-18-000058", "2018-03-31", "Apr 25", "Q2 2018 print (late July)"),
    ("Q2 2018", 2018, 2, "0000002488-18-000124", "2018-06-30", "Jul 25", "Q3 2018 print (late October)"),
    ("Q3 2018", 2018, 3, "0000002488-18-000186", "2018-09-29", "Oct 24", "Q4 2018 print (late January)"),
    ("Q4 2018", 2018, 4, "0000002488-19-000004", "2018-12-29", "Jan 29", "Q1 2019 print (late April)"),
    ("Q1 2019", 2019, 1, "0000002488-19-000043", "2019-03-30", "Apr 30", "Q2 2019 print (late July)"),
    ("Q2 2019", 2019, 2, "0000002488-19-000102", "2019-06-29", "Jul 30", "Q3 2019 print (late October)"),
    ("Q3 2019", 2019, 3, "0000002488-19-000157", "2019-09-28", "Oct 29", "Q4 2019 print (late January)"),
    ("Q4 2019", 2019, 4, "0000002488-20-000006", "2019-12-28", "Jan 28", "Q1 2020 print (late April)"),
    ("Q1 2020", 2020, 1, "0000002488-20-000048", "2020-03-28", "Apr 28", "Q2 2020 print (late July)"),
    ("Q2 2020", 2020, 2, "0000002488-20-000101", "2020-06-27", "Jul 28", "Q3 2020 print (late October)"),
    ("Q3 2020", 2020, 3, "0000002488-20-000161", "2020-09-26", "Oct 27", "Q4 2020 print (late January)"),
    ("Q4 2020", 2020, 4, "0000002488-21-000009", "2020-12-26", "Jan 26", "Q1 2021 print (late April)"),
    ("Q1 2021", 2021, 1, "0000002488-21-000054", "2021-03-27", "Apr 27", "Q2 2021 print (late July)"),
    ("Q2 2021", 2021, 2, "0000002488-21-000114", "2021-06-26", "Jul 27", "Q3 2021 print (late October)"),
    ("Q3 2021", 2021, 3, "0000002488-21-000176", "2021-09-25", "Oct 26", "Q4 2021 print (late January)"),
]
PREL, PSID = {}, {}

NOTES = {  # charges, gains and basis changes as published (charges and gains stay in the signals, the MU and NVDA rule)
    "Q4 2017": [("t", "the year-ago quarter with a $31M licensing gain in the operating loss, as published; reported before the "
                      "adoption of ASC 606")],
    "Q1 2018": [("q", "All AMD financial results are reported under the new revenue recognition accounting standard, ASC 606, with "
                      "prior period financial results adjusted for comparison purposes."),
                ("t", " The year-ago and prior-quarter columns are on ASC 606 as published; the year-ago inventories come from the "
                      "Q1 2017 10-Q, before ASC 606 (a seam, as published); the year-ago quarter with a $27M licensing gain")],
    "Q2 2018": [("t", "the year-ago columns on ASC 606 as published, the year-ago inventories from the Q2 2017 10-Q before ASC 606 "
                      "(a seam); the year-ago quarter with a $25M licensing gain")],
    "Q3 2018": [("t", "the year-ago columns on ASC 606 as published, the year-ago inventories from the Q3 2017 10-Q before ASC 606 "
                      "(a seam)")],

    "Q4 2018": [("q", "Fourth quarter gross margin included a $45 million charge related to older technology licenses that are no "
                      "longer being used."),
                ("t", " (as published)")],
    "Q1 2019": [("t", "a $60M licensing gain in the operating income, as published")],
    "Q2 2019": None,
    "Q3 2019": None,
    "Q4 2019": [("t", "the year-ago quarter with the $45M technology license charge in the gross margin, as published")],
    "Q1 2020": [("t", "the year-ago quarter with the $60M licensing gain, as published")],
    "Q2 2020": None,
    "Q3 2020": None,
    "Q4 2020": [("q", "Fourth quarter net income included an income tax benefit of $1.30 billion associated with a valuation "
                      "allowance release, which contributed $1.06 to EPS."),
                ("t", " (below the operating line, as published)")],
    "Q1 2021": [("t", "a $4M licensing gain in the operating income, as published")],
    "Q2 2021": None,
    "Q3 2021": None,
}
CASH_RETURN = {   # display only: the 2021 repurchase program (the share counts carry the repurchases, as published)
    "Q2 2021": "AMD announced a $4 billion share repurchase program.",
    "Q3 2021": "The Company repurchased more than 7 million shares of common stock for $750 million during the quarter.",
}


def stmt(p):
    return block(p, "CONSOLIDATED STATEMENTS OF OPERATIONS", ["BALANCE SHEETS", "COMPREHENSIVE INCOME"])


def bal(p):
    return block(p, "CONSOLIDATED BALANCE SHEETS", ["Total liabilities and", "Total Liabilities and"])


def eps_rows(p, ls):
    """Diluted EPS and diluted shares (no discontinued operations in the range)."""
    assert not has_label(ls, "Continuing operations"), p
    er, e = row_in(p, ls, "Diluted", 0)
    sr, sh = row_in(p, ls, "Diluted", 0, after="Shares used in")
    return er, e, sr, sh, "GAAP diluted EPS"


OP_LABELS = ["Operating income (loss)", "Operating income", "Operating loss"]
GP_LABELS = ["Gross profit", "Gross margin"]          # from Q4 2019 'Gross profit' is the dollar row and 'Gross margin' the percent
TAX_LABELS = ["Provision (benefit) for income taxes", "Provision for income taxes", "Provision for (benefit from) income taxes", "Income tax provision (benefit)",
              "Income tax provision"]
PRINTS = []
for (qt, fy, qn, acc, end, rday, nxt) in REL:
    sid, p = source(acc, "eightk", "EX-99.1*.rows.txt", f"AMD {qt} earnings release (8-K exhibit 99.1)",
                    f"the {qt} print: net revenue, gross margin, R&D, MG&A and operating income against the year-ago quarter, "
                    "inventories, cash, debt, EPS and shares; its Current Outlook")
    PREL[qt], PSID[qt] = p, sid
    ls = stmt(p)
    rows = {}
    rows["sales"], s = row_in(p, ls, "Net revenue")
    rows["gp"], g = first_label(p, ls, GP_LABELS)
    rows["rd"], rd = row_in(p, ls, "Research and development")
    rows["sga"], sg = row_in(p, ls, "Marketing, general and administrative")
    rows["op"], op = first_label(p, ls, OP_LABELS)
    rows["eps"], e, rows["shares"], sh, eps_basis = eps_rows(p, ls)
    bl = bal(p)
    rows["cash"], cash = row_in(p, bl, "Cash and cash equivalents")
    mkt = 0.0
    for lab in ("Marketable securities", "Short-term investments", "Long-term marketable securities"):
        if has_label(bl, lab):
            rows[lab], mv = row_in(p, bl, lab)
            mkt += mv[0] or 0.0
    rows["inv"], inv = first_label(p, bl, ["Inventories, net", "Inventories"])
    if any(has_label(bl, x) for x in ("Short-term debt", "Short-term debt, net", "Current portion of long-term debt, net")):
        rows["cur_debt"], cd = first_label(p, bl, ["Short-term debt", "Short-term debt, net", "Current portion of long-term debt, net"])
    else:                                          # no short-term debt line on the balance sheet
        rows["cur_debt"], cd = "(no short-term debt line)", [0.0]
    rows["ltd"], ltd = first_label(p, bl, ["Long-term debt, net", "Long-term debt", "Long-term debt, net of current portion"])
    cd = [x if x is not None else 0.0 for x in cd]
    if qn == 4:
        inv_prior = inv[-1]
        inv_src = {"source": sid, "row": rows["inv"]}
        inv_prior_txt = "the release's prior year-end column"
    else:
        yq = f"{qt[:2]} {fy - 1}"
        if yq not in PQ:
            PQ[yq] = source(TENQ[yq], "tenq", "10-Q*.rows.txt", f"AMD {yq} 10-Q",
                            f"the {yq} quarter-end inventories, the year-ago column of the {qt} print's inventory signal")
        qsid, pq = PQ[yq]
        ir, iv = first_label(pq, text(pq).split("\n"), ["Inventories, net", "Inventories"])
        inv_prior, inv_src = iv[0], {"source": qsid, "row": ir}
        inv_prior_txt = f"the {yq} 10-Q"
    raw = dict(sales_m=s[0], sales_prior_m=s[2], sales_prev_q_m=s[1], gross_profit_m=g[0], gross_profit_prior_m=g[2],
               rd_m=rd[0], rd_prior_m=rd[2], sga_m=sg[0], sga_prior_m=sg[2], op_income_m=op[0], op_income_prior_m=op[2],
               inventory_m=inv[0], inventory_prior_m=round(inv_prior, 3))
    gm, gm0 = raw["gross_profit_m"] / raw["sales_m"] * 100, raw["gross_profit_prior_m"] / raw["sales_prior_m"] * 100
    om, om0 = raw["op_income_m"] / raw["sales_m"] * 100, raw["op_income_prior_m"] / raw["sales_prior_m"] * 100
    ox, ox0 = raw["rd_m"] + raw["sga_m"], raw["rd_prior_m"] + raw["sga_prior_m"]
    note = None
    if NOTES[qt]:
        note = "".join(f"'{quote(p, x)}'" if k == "q" else x for k, x in NOTES[qt])
    cash_m = cash[0] + mkt
    ft = SOURCES[sid]["filed"]
    when = ("before the open" if ft.endswith("before the open") else "after the close")
    pr = dict(
        quarter=qt, fy=fy, q=qn, published=SOURCES[sid]["published"], source=sid, release=rday,
        release_time=(f"after the close on {rday}: 8-K accepted {ft.replace(', after the close', '')}; "
                      "public before the open of the next trading day" if when == "after the close" else
                      f"before the open on {rday}: 8-K accepted {ft.replace(', before the open', '')}; public before the open "
                      "that day"),
        period_end=end, raw=raw, rows=rows, inventory_prior_row=inv_src, extra_sources=[] if qn == 4 else [inv_src["source"]],
        sales_b=round(s[0] / 1000, 3), sales_pct=r1(pct(s[2], s[0])), seq_pct=r1(pct(s[1], s[0])),
        gross_margin=r2(gm), gross_margin_bp=r1((gm - gm0) * 100), op_margin=r2(om), op_margin_bp=r1((om - om0) * 100),
        opex_pct=r1(pct(ox0, ox)), opex_gap_pp=r1(pct(ox0, ox) - pct(s[2], s[0])),
        inventory_b=round(inv[0] / 1000, 3), inventory_pct=r1(pct(inv_prior, inv[0])),
        inventory_gap_pp=r1(pct(inv_prior, inv[0]) - pct(s[2], s[0])),
        eps_q=e[0], eps_q_prior=e[2], diluted_shares_m=sh[0], cash_b=round(cash_m / 1000, 3), ltd_b=round(ltd[0] / 1000, 3),
        debt_note=(f"long-term debt ${ltd[0]:,.0f}M and short-term debt or the current portion "
                   f"${(cd[0] or 0):,.0f}M ({rows['ltd'].split('|')[0].strip()}; {rows['cur_debt'].split('|')[0].strip()})"),
        sales_note=f"net revenue ${s[0]:,.0f}M vs ${s[2]:,.0f}M a year earlier, ${s[1]:,.0f}M the quarter before",
        inventory_note=f"inventories ${inv[0]:,.0f}M ({end}) vs ${inv_prior:,.0f}M a year earlier ({inv_prior_txt})",
        eps_note=f"{eps_basis} " + " vs ".join(eps_txt(x) for x in (e[0], e[2])),
        shares_note=f"shares used in the per-share calculation {sh[0]:,.0f}M",
        next_print=nxt,
        cash_return_text=(f"no dividend; '{quote(p, CASH_RETURN[qt])}' ({qt} release; display only, the repurchases reach the "
                          "share counts)") if qt in CASH_RETURN else None,
        note=note,
    )
    PRINTS.append(pr)

# ── the Q4 prints' full years (a Q4 print's year extends the history from its release until the 10-K), and the one-off tests on
# the items each Q4 release lists in its GAAP to non-GAAP net income reconciliation (every listed line summed, the CB FY2005, TMO
# FY2001, NEM FY2018 and AMD FY2011 rule; recurring lines left out) ──
Q4 = {p["quarter"]: p for p in PRINTS if p["q"] == 4}


def q4_year(qt):
    p = PREL[qt]
    ls = stmt(p)
    rs = {}
    rs["sales"], s = row_in(p, ls, "Net revenue")
    rs["gp"], g = first_label(p, ls, GP_LABELS)
    rs["op"], op = first_label(p, ls, OP_LABELS)
    ptl = [l.split("|")[0].strip() for l in ls if "|" in l and "before" in l.split("|")[0] and "income taxes" in l.split("|")[0]]
    rs["pt"], pt = row_in(p, ls, ptl[0])
    eq = [l.split("|")[0].strip() for l in ls if "|" in l and l.split("|")[0].strip().startswith("Equity")]
    eqv = [0.0] * 5
    if eq:
        rs["eq"], eqv = row_in(p, ls, eq[0])
        eqv = [x or 0.0 for x in eqv]
    rs["tax"], tx = first_label(p, ls, TAX_LABELS)
    er, e, sr, sh, _ = eps_rows(p, ls)
    rs["eps"], rs["shares"] = er, sr
    return s, g, op, pt, eqv, tx, e, sh, rs


RECON = {   # quarter -> (GAAP net income row label, the listed one-off lines, the recurring lines left out)
    "Q4 2017": ("GAAP net income (loss) / earnings (loss) per share",
                ["Loss on debt redemption", "Gain on sale of 85% of ATMP JV", "Tax provision related to sale of 85% of ATMP JV"],
                ["Stock-based compensation", "Non-cash interest expense related to convertible debt", "Equity loss in investee"]),
    "Q4 2018": ("GAAP net income (loss) / earnings (loss) per share",
                ["Loss on debt redemption", "Impairment of technology licenses", "Withholding tax refund including interest"],
                ["Stock-based compensation", "Non-cash interest expense related to convertible debt", "Equity loss in investee"]),
    "Q4 2019": ("GAAP net income/ earnings per share",
                ["Loss on debt redemption/conversion", "Loss contingency on legal matter"],
                ["Stock-based compensation", "Non-cash interest expense related to convertible debt", "Provision for income taxes"]),
    "Q4 2020": ("GAAP net income / earnings per share",
                ["Loss on debt redemption/conversion", "Acquisition-related costs", "Release of valuation allowance on deferred tax assets"],
                ["Stock-based compensation", "Non-cash interest expense related to convertible debt", "Equity income in investee",
                 "Income tax provision (benefit)"]),
}


def one_off_test(qt):
    """The listed one-off lines of the year (the reconciliation's fourth column pair: the year's $ amount), summed."""
    p = PREL[qt]
    ls = block(p, RECON[qt][0], ["Non-GAAP net income"])
    _, ni = row_in(p, ls, RECON[qt][0])
    items = []
    for lab in RECON[qt][1]:
        r, v = row_in(p, ls, lab)
        items.append((lab, v[6] or 0.0))
    for lab in RECON[qt][2]:
        if has_label(ls, lab):
            row_in(p, ls, lab)
    for l in ls[1:]:          # every reconciling line is read one way or the other, or is empty for the year (a prior year's item)
        lab = l.split("|")[0].strip() if "|" in l else None
        if lab and lab not in RECON[qt][1] + RECON[qt][2]:
            assert nums(l)[6] in (None, 0.0), (qt, lab)
    net = ni[6]
    adj = sum(v for _, v in items)                   # + a charge added back, - a benefit removed
    without = net + adj
    charges = adj if adj > 0 else 0.0
    benefits = -adj if adj < 0 else 0.0
    distorted = (charges > net) or (benefits > without)
    return dict(net_m=net, items=items, net_items_m=adj, without_m=without, distorted=distorted)


NONGAAP = {  # the release's non-GAAP diluted EPS for the year (shown only: it also removes stock-based compensation, which recurs)
    2017: "$0.17", 2018: "$0.46", 2019: "$0.64", 2020: "$1.29"}
FY_TESTS = {}
for qt, p in Q4.items():
    fy = p["fy"]
    t = one_off_test(qt)
    FY_TESTS[fy] = t
    s, g, op, pt, eqv, tx, e, sh, rs = q4_year(qt)
    fy_rev, fy_rev0 = s[3], s[4]
    pt_fy = pt[3] + eqv[3]
    p["rows"].update({f"fy_{k}": v for k, v in rs.items()})
    lst = "; ".join(f"{lab} {'$' if v >= 0 else '$('}{abs(v):,.0f}{'' if v >= 0 else ')'}M" for lab, v in t["items"])
    word = "charges" if t["net_items_m"] >= 0 else "benefits"
    test = (f"the {qt} release's listed one-off lines ({lst}) net to ${abs(t['net_items_m']):,.0f}M of {word} against "
            f"${t['without_m']:,.0f}M of net income without them (GAAP ${t['net_m']:,.0f}M): neither the AAPL FY2002 test nor its "
            "mirror is met, every listed line summed (the AMD FY2011 rule)")
    assert not t["distorted"] and e[3] > 0, (qt, t)
    nb = (f"; the company's non-GAAP {NONGAAP[fy]} also removes stock-based compensation and other recurring items (the AVGO, PFE and "
          "V rule)")
    p["fy_actual"] = dict(
        fy=fy, fy_label=f"FY{fy % 100:02d}", eps_normalized=e[3],
        revenue_usd_b=round(fy_rev / 1000, 3), diluted_shares_m=sh[3],
        excluded_note=None,
        normalization_note=(f"FY{fy % 100:02d} {eps_txt(e[3])} GAAP diluted EPS from the {qt} release, kept: " + test + nb),
        op_margin=r2(op[3] / fy_rev * 100),
        op_margin_note=f"FY{fy % 100:02d} operating income (loss) ${op[3]:,.0f}M / net revenue ${fy_rev:,.0f}M ({qt} release)",
        pretax_margin=r2(pt_fy / fy_rev * 100),
        pretax_margin_note=(f"FY{fy % 100:02d} income (loss) before income taxes ${pt_fy:,.0f}M"
                            + (" (with the investee line)" if eqv[3] else "") + f" / net revenue ${fy_rev:,.0f}M ({qt} release)"),
        gross_margin=r2(g[3] / fy_rev * 100), sales_growth=r1(pct(fy_rev0, fy_rev)),
        tax_rate=round(tx[3] / pt_fy, 4),
        tax_note=f"FY{fy % 100:02d} income tax provision (benefit) ${tx[3]:,.0f}M / pre-tax ${pt_fy:,.0f}M",
    )
    if qt == "Q4 2018":     # the release's prior-year columns republish FY2017 on ASC 606 (full retrospective): a loss from here
        assert e[4] < 0 and s[4] == 5253 and sh[4] == 952, (e, s, sh)
        p["fy_actual"]["restates"] = {"2017": dict(
            eps=e[4], revenue_usd_b=round(s[4] / 1000, 3), diluted_shares_m=sh[4],
            excluded_note=(f"a loss: {eps_txt(e[4])} a diluted share as the Q4 2018 release republishes FY2017 on ASC 606 (full "
                           "retrospective adoption), a gap"),
            note="FY17 restated on ASC 606 by the Q4 2018 release: a loss, a gap")}

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# GUIDES: the next quarter's revenue, a stated dollar level plus or minus a stated amount in every release (the NVDA level rule: read
# against the year-ago quarter from its own release); the fiscal-year revenue growth guides, from Q4 2019, set the segment bridge only
# (display: the r2 order puts the next quarter first, the ADBE rule)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
PRQ = {p["quarter"]: p for p in PRINTS}
for p in BASE["prints"]:
    PRQ.setdefault(p["quarter"], p)
LEVEL_RE = re.compile(r"AMD expects revenue to be approximately \$([\d.]+) billion, plus or minus \$(\d+) million")
FYREV = {  # quarter of the release -> (the fiscal-year revenue sentence, the guided year, (lo, hi) growth in % or None for words)
    "Q4 2018": ("For full year 2019, AMD expects high single digit percentage revenue growth driven by Ryzen, EPYC and Radeon "
                "datacenter GPU product sales as the Company ramps 7nm products throughout the year.", 2019, None),
    "Q2 2019": ("For full year 2019, AMD now expects revenue to increase a mid-single digit percent over 2018 driven by significant "
                "sales growth of our new Ryzen, EPYC and Radeon processors, partially offset by lower than expected semi-custom "
                "revenue.", 2019, None),
    "Q4 2019": ("For the full year 2020, AMD expects revenue growth of approximately 28 to 30 percent over 2019 driven by strength "
                "across all businesses.", 2020, (28.0, 30.0)),
    "Q1 2020": ("Despite expectations of weaker COVID-19 related consumer demand in the second half of the year, AMD expects 2020 "
                "revenue to grow by approximately 25 percent, plus or minus 5 percentage points, compared to 2019 and non-GAAP gross "
                "margin to be approximately 45 percent.", 2020, (20.0, 30.0)),
    "Q2 2020": ("AMD now expects 2020 revenue to grow by approximately 32 percent compared to 2019 driven by strength in PC, gaming "
                "and data center products.", 2020, (32.0, 32.0)),
    "Q3 2020": ("AMD now expects 2020 revenue to grow by approximately 41 percent compared to 2019, up from prior guidance of 32 "
                "percent.", 2020, (41.0, 41.0)),
    "Q4 2020": ("For the full year 2021, AMD expects revenue growth of approximately 37 percent over 2020 driven by growth in all "
                "businesses.", 2021, (37.0, 37.0)),
    "Q1 2021": ("For the full year 2021, AMD now expects revenue growth of approximately 50 percent over 2020 driven by growth in all "
                "businesses, up from prior guidance of approximately 37 percent annual growth.", 2021, (50.0, 50.0)),
    "Q2 2021": ("For the full year 2021, AMD now expects revenue growth of approximately 60 percent, up from prior guidance of "
                "approximately 50 percent, driven by strong growth across all businesses.", 2021, (60.0, 60.0)),
    "Q3 2021": ("For the full year 2021, AMD now expects revenue to grow approximately 65 percent driven by growth across all "
                "businesses, up from prior guidance of 60 percent growth.", 2021, (65.0, 65.0)),
}


def year_ago(q):
    return f"{q[:2]} {int(q[-4:]) - 1}"


def next_quarter(q):
    n, y = int(q[1]), int(q[-4:])
    return f"Q{n % 4 + 1} {y + (1 if n == 4 else 0)}"


GUIDES = []
for (qt, fy, qn, acc, end, rday, nxt) in REL:
    pr, p = PRQ[qt], PREL[qt]
    nq = next_quarter(qt)
    out = block(p, "Current Outlook", ["AMD Teleconference", "For additional details"])
    sent = [l for l in out if LEVEL_RE.search(l)]
    assert len(sent) == 1, (qt, out)
    m = LEVEL_RE.search(sent[0])
    first = sent[0][:sent[0].index(". ") + 1] if ". " in sent[0] else sent[0]
    lead = {"Q1": ("first quarter", "Q1"), "Q2": ("second quarter", "Q2"), "Q3": ("third quarter", "Q3"),
            "Q4": ("fourth quarter", "Q4")}[nq[:2]]
    assert lead[0] in first or f"{lead[1]} {nq[-4:]}" in first, (qt, nq, first)
    mid, band = float(m.group(1)) * 1000, float(m.group(2))
    lv = [round(mid - band, 2), round(mid + band, 2)]
    ya = PRQ[year_ago(nq)]
    disp = ("a stated dollar level plus or minus a stated amount (the NVDA level rule); the year-over-year and sequential changes "
            "the sentence states are display only; the non-GAAP gross margin outlook is a component (display only: no operating "
            "margin guide)")
    if qt in ("Q4 2017", "Q1 2018", "Q2 2018", "Q3 2018"):
        disp += ("; the stated year-over-year change is on the year-ago quarter restated for ASC 606, while the level is read against "
                 "the year-ago quarter as its own release published it (a seam, as published)")
    g = dict(fy=int(nq[-4:]), published=pr["published"], source=pr["source"], doc=f"{qt} release", quarter=nq,
             level_stated=True, level_m=lv, prior_label=ya["quarter"], prior_sales_m=ya["raw"]["sales_m"],
             prior_source=ya["source"], quote=quote(p, first), display=disp)
    g["yoy_pct"] = [r1(pct(g["prior_sales_m"], x)) for x in lv]
    if qt in FYREV:
        fs, fyy, rng = FYREV[qt]
        g["fy_revenue"] = dict(fy=fyy, quote=quote(p, fs), growth_pct=list(rng) if rng else None,
                               reading=("the fiscal-year revenue growth guide sets the segment bridge's total only (display; the r2 "
                                        "order puts the next quarter first, the ADBE rule)" if rng else
                                        "words: display only (the NVDA words rule), no field"))
    GUIDES.append(g)
GUIDES.sort(key=lambda g: (g["published"], int(g["source"][3:])))

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# HISTORY VINTAGES: the FY2017-FY2020 10-Ks (each year from the latest filing that reports it; the ten fiscal years to the latest
# one: FY2007 leaves with the FY2017 10-K, FY2008 with FY2018, FY2009 with FY2019, FY2010 with FY2020)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
TENK = {2017: "0000002488-18-000042", 2018: "0000002488-19-000011", 2019: "0000002488-20-000008", 2020: "0001628280-21-001185"}
DIV = {2017: "Currently, we do not have any plans to pay dividends on our common stock.",
       2018: "The expected dividend yield is zero as the Company does not expect to pay dividends in the future.",
       2019: "The expected dividend yield is zero as the Company does not expect to pay dividends in the near future.",
       2020: "The expected dividend yield is zero as the Company does not expect to pay dividends in the near future."}
FIRST = "We are a global semiconductor company."
CYC = ("The semiconductor industry is highly cyclical and has experienced severe downturns that have materially adversely affected, "
       "and may continue to materially adversely affect, our business in the future.")
INTEL = {y: "Intel Corporation’s dominance of the microprocessor market and its aggressive business practices may limit our ability to compete effectively." for y in (2017, 2018, 2019)}
INTEL[2020] = ("Intel Corporation’s dominance of the microprocessor market and its aggressive business practices may limit our ability "
               "to compete effectively on a level playing field.")
EXCH = {2017: "Our common stock is listed on The NASDAQ Capital Market (NASDAQ) under the symbol “AMD”."}
EXCH[2018] = EXCH[2019] = EXCH[2020] = "Our common stock is listed on The NASDAQ Global Select Market (NASDAQ) under the symbol “AMD”."
CLOUD_Q = ("Servers are also used in cloud computing, which is a computing model where data, applications and services are delivered "
           "over the internet or an intranet which can be rapidly provisioned and released with minimal effort.")
STREAM_Q = {2017: "virtual desktop infrastructure (VDI) use cases primarily focused on workstation-class virtualization, remote "
                  "desktop and content streaming workloads.",
            2018: "It provides high performance and enables streaming of PC-based games and video to mobile devices as well as to "
                  "standalone VR headsets.",
            2020: "In December 2020 Amazon Web Services announced and made available their new “G4ad” instance, designed for "
                  "graphics intensive applications such as virtual workstations, game streaming and graphics rendering."}
CRYPTO_Q = {2017: "In addition, the GPU market has seen elevated demand due to the application of GPU products to cryptocurrency mining."}
CRYPTO_Q[2018] = CRYPTO_Q[2019] = CRYPTO_Q[2020] = ("In addition, the GPU market has at times seen elevated demand due to the "
                                                   "application of GPU products to cryptocurrency mining.")
AUTO_Q = {2018: "(e.g., cryptocurrency mining, autonomous driving).", 2019: "(e.g., cryptocurrency mining and autonomous driving).",
          2020: "(e.g., cryptocurrency mining and autonomous driving)."}
BUSINESS = {
    2017: "x86 microprocessors, APUs, chipsets and discrete and professional graphics (Computing and Graphics) and server and embedded processors, semi-custom SoCs and IP licensing (Enterprise, Embedded and Semi-Custom)",
    2018: "x86 microprocessors, APUs, chipsets and discrete and professional graphics (Computing and Graphics) and server and embedded processors, semi-custom SoCs and IP licensing (Enterprise, Embedded and Semi-Custom)",
    2019: "x86 microprocessors, APUs, chipsets and discrete and professional graphics (Computing and Graphics) and server and embedded processors, semi-custom SoCs and IP licensing (Enterprise, Embedded and Semi-Custom)",
    2020: "x86 microprocessors, APUs, chipsets and discrete and professional graphics (Computing and Graphics) and server and embedded processors, semi-custom SoCs and IP licensing (Enterprise, Embedded and Semi-Custom)",
}
SEGS = ("Computing and Graphics", "Enterprise, Embedded and Semi-Custom", "All Other")
SEG_HEAD = "The following table provides a summary of net revenue and operating income (loss) by segment"


def why(p, y):
    return (f"'{quote(p, FIRST)}' '{quote(p, INTEL[y])}' '{quote(p, CYC)}' The 10-K calls the semiconductor industry cyclical, not "
            "AMD's own business (the AVGO and MU reading: DURABLE, label only)")   # the theme clause is the builder's (live themes)


def theme_reading(p, y):
    """AMD's own words, read for each theme live from 2015 (the builder names the ones live on AS_OF)."""
    doc = f"FY{y} 10-K"
    t = norm(text(p)).lower()
    assert "e-commerce" not in t and "ecommerce" not in t, y
    assert "greenhouse" not in t and "climate change" not in t and "fossil" not in t and "carbon" not in t, y
    assert "electric vehicle" not in t and "electric car" not in t, y
    st = (f"the {doc} names streaming only as a workload AMD's chips serve: '{quote(p, STREAM_Q[y])}'" if y in STREAM_Q else
          f"the {doc} does not use the word streaming")
    if y not in STREAM_Q:
        assert "streaming" not in t, y
    ev = (f"the {doc} names no electric vehicle; it names autonomous driving only as an application of AMD's GPUs "
          f"'{quote(p, AUTO_Q[y])}', and AMD makes no combustion powertrain, auto part or fuel" if y in AUTO_Q else
          f"the {doc} names no electric vehicle or autonomous driving; AMD makes no combustion powertrain, auto part or fuel")
    if y not in AUTO_Q:
        assert "autonomous driving" not in t, y
    return {"ECOMMERCE": f"the {doc} does not mention e-commerce, and AMD is a chip supplier, not a physical retailer",
            "STREAMING": st + "; AMD sells no pay-TV",
            "ENERGY_TRANSITION": (f"the {doc} names no climate change, greenhouse gas, carbon or fossil fuel (its one 'climate' is "
                                  "the business climate of the goodwill test); AMD holds no reserves and refines nothing"),
            "EV": ev,
            "CRYPTO": (f"the {doc} names cryptocurrency mining as a source of demand for AMD's GPUs: '{quote(p, CRYPTO_Q[y])}'; AMD "
                       "is no payments network, bank, exchange or remittance business (the NVDA reading: its own market, not a "
                       "substitute)")}


def fy_ends(ys):
    out = {}
    for y in ys:
        d = dt.date(y, 12, 31)
        out[str(y)] = (d - dt.timedelta((d.weekday() - 5) % 7)).isoformat()
    return out


EXCL_9_10 = {"2009": "a year distorted by the Intel legal settlement (the mirror test; the Q4 2009 release)",
             "2010": "a year distorted by the GLOBALFOUNDRIES deconsolidation gain and the Samsung settlement (the mirror test; the Q4 "
                     "2010 release)"}
VINTAGES = []
prev = BASE["history_vintages"][-1]
for y, acc in TENK.items():
    sid, p = source(acc, "tenk", "10-K*.rows.txt", f"AMD FY{y} 10-K",
                    f"the FY{y} history vintage (EPS, net revenue, diluted shares, margins, segments, cash flow, Items 1, 1A and 5)")
    six = block(p, "SELECTED FINANCIAL DATA", ["ITEM 7."], last=True)
    re_, e = row_in(p, six, "Diluted", 0)
    rr, rv = row_in(p, six, "Net revenue")
    rs_, sh = row_in(p, six, "Diluted", 0, after="Shares used in per share calculation")
    yrs = [str(y - k) for k in range(5)]
    assert len(e) == len(rv) == len(sh) == 5, (y, e, rv, sh)
    st = block(p, "Consolidated Statements of Operations", ["Consolidated Balance Sheets", "Consolidated Statements of Comprehensive"])
    rg, gmv = first_label(p, st, GP_LABELS)
    ro, op = first_label(p, st, OP_LABELS)
    rt, tx = first_label(p, st, TAX_LABELS)
    eql = [l.split("|")[0].strip() for l in st if "|" in l and l.split("|")[0].strip().startswith("Equity")]
    eqv = 0.0
    if eql:
        req, eqr = row_in(p, st, eql[0])
        eqv = eqr[0] or 0.0
    ls_all = text(p).split("\n")
    i0 = next(k for k, l in enumerate(ls_all) if l.startswith(SEG_HEAD))
    segt = ls_all[i0:i0 + 30]
    ptl = [l.split("|")[0].strip() for l in st if "|" in l and "before" in l.split("|")[0] and "income taxes" in l.split("|")[0]]
    rpt_r, ptv = row_in(p, st, ptl[0])                   # the statement of operations (the segment table has no pre-tax line)
    pt0 = ptv[0] + eqv
    groups, seg_rows = [], []
    segr = segt[:next(k for k, l in enumerate(segt) if l.startswith("Total net revenue"))]    # the net revenue part of the table
    for nm in SEGS:
        if not has_label(segr, nm):
            continue
        sr, sv = row_in(p, segr, nm)
        seg_rows.append(sr)
        if sv[0] is None or sv[0] == 0:
            continue
        groups.append([nm, round(sv[0] / 1000, 3), r1(pct(sv[1], sv[0])) if sv[1] else None])
    rc, cfo = first_label(p, ls_all, ["Net cash provided by (used in) operating activities", "Net cash provided by operating activities"])
    rk, cap = first_label(p, ls_all, ["Purchases of property, plant and equipment", "Purchases of property and equipment"])
    bs = block(p, "Consolidated Balance Sheets", ["Total liabilities and", "Total Liabilities and"])
    rcs, cash = row_in(p, bs, "Cash and cash equivalents")
    cash_m, cash_rows = cash[0], [rcs]
    for lab in ("Marketable securities", "Short-term investments", "Long-term marketable securities"):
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
        assert v is not None, (k, v)
        if v > 0:          # a positive year: kept by the one-off tests on its Q4 release's listed lines (FY_TESTS)
            t = FY_TESTS[int(k)]
            assert not t["distorted"], (k, t)
            eps_norm[k], eps_src[k] = v, sid
            kept_txt.append(f"FY{k[2:]} {eps_txt(v)} kept (its Q4 release's listed one-off lines net to "
                            f"${abs(t['net_items_m']):,.0f}M of {'charges' if t['net_items_m'] >= 0 else 'benefits'} against "
                            f"${t['without_m']:,.0f}M without them)")
            excl.pop(k, None)
        else:
            assert k not in EXCL_9_10, k
            latest = int(k) == y
            restated = (k == "2017" and y >= 2018)
            excl[k] = (f"a loss: {eps_txt(v)} a diluted share (FY{y} 10-K"
                       + (", on ASC 606 as restated" if restated else "") + "), "
                       + ("no figure excluding only one-offs, excluded as the latest year" if latest else "a gap"))
    excl = dict(sorted(excl.items()))
    rev = {**{k: v for k, v in prev["revenue_usd_b"].items() if k not in revd and keep(k)},
           **{k: round(v / 1000, 3) for k, v in revd.items()}}
    rev_src = {**{k: v for k, v in prev["revenue_sources"].items() if k not in revd and keep(k)}, **{k: sid for k in revd}}
    shs = {**{k: v for k, v in prev["diluted_shares_m"].items() if k not in shd and keep(k)}, **shd}
    shs_src = {**{k: v for k, v in prev["shares_sources"].items() if k not in shd and keep(k)}, **{k: sid for k in shd}}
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
        normalization=("GAAP diluted EPS, each year from the latest filing that reports it, the ten fiscal years to "
                       f"FY{y}: " + ", ".join(f"FY{k[2:]} " + (f"the FY{y} 10-K" if eps_src[k] == sid else "carried from "
                                                              + src_title(eps_src[k])) for k in eps_norm)
                       + "; FY2011 kept: its listed items net to $150M of benefits against $345M of continuing income without "
                         "them (neither test met, every listed line summed); " + "; ".join(kept_txt)
                       + ("; FY2016 and FY2017 on ASC 606 (full retrospective, the FY2018 10-K), the earlier years as first "
                          "published (a seam)" if y >= 2018 else "")
                       + (f"; FY{left[-1][2:]} leaves (the ten fiscal years to the latest one)" if left else "")),
        prev_fy_op_margin=r2(op[0] / cur_rev * 100),
        prev_fy_op_margin_note=f"FY{y % 100:02d} operating income (loss) ${op[0]:,.0f}M / net revenue ${cur_rev:,.0f}M (FY{y} 10-K)",
        prev_fy_pretax_margin=r2(pt0 / cur_rev * 100),
        prev_fy_pretax_margin_note=(f"FY{y % 100:02d} income (loss) before income taxes ${pt0:,.0f}M"
                                    + (" (with the investee line of the statement of operations)" if eqv else "")
                                    + f" / net revenue ${cur_rev:,.0f}M (FY{y} 10-K, the statement of operations)"),
        prev_fy_gross_margin=r2(gmv[0] / cur_rev * 100), prev_fy_sales_growth=r1(pct(prev_rev, cur_rev)),
        tax_rate=round(tx[0] / pt0, 4),
        tax_note=f"FY{y % 100:02d} income tax provision (benefit) ${tx[0]:,.0f}M / pre-tax ${pt0:,.0f}M (FY{y} 10-K)",
        fcf_b=round((cfo[0] + cap[0]) / 1000, 3), fcf_label=f"FY{y % 100:02d}",
        fcf_note=(f"net cash provided by (used in) operating activities ${cfo[0]:,.0f}M less purchases of property and "
                  f"equipment ${-cap[0]:,.0f}M"),
        cash_b=round(cash_m / 1000, 3), dividend_annual=0.0,
        dividend_note=f"none: '{quote(p, DIV[y])}' (FY{y} 10-K)",
        cash_return_text=f"no dividend ('{DIV[y]}', FY{y} 10-K) and no repurchase program",
        business_line=BUSINESS[y],
        groups=groups,
        groups_basis=f"FY{y % 100:02d} segment net revenue (FY{y} 10-K)",
        exchange="NASDAQ", exchange_quote=quote(p, EXCH[y]),
        rows=dict(eps=re_, sales=rr, shares=rs_, oi=ro, pt=rpt_r, gm=rg, tax=rt, cfo=rc, capex=rk, cash=cash_rows, segments=seg_rows),
        cloud_quote=quote(p, CLOUD_Q), cloud_doc=f"FY{y} 10-K",
        theme_reading=theme_reading(p, y),
    )
    V.pop("eps_first_excluded", None)
    VINTAGES.append(V)
    prev = V

# ── other filings read (dated; display only, no model input) ──
sid_606, P606 = source("0000002488-18-000043", "eightk", "8-K*.rows.txt",
                       "AMD 8-K of 2018-02-27 (Items 2.02 and 7.01): the adoption of ASC 606 (exhibit 99.1's tables are images)",
                       "text only: the ASC 606 full retrospective adoption; its 2016-2017 tables are images, so the restated figures "
                       "reach the models from the 2018 releases' year-ago columns, the Q4 2018 release and the FY2018 10-K")
quote(P606, "The Company adopted ASC 606 in the first quarter of 2018.")
sid_x, PX = source("0001193125-20-277468", "eightk", "8-K*.rows.txt",
                   "AMD 8-K of 2020-10-27 (Items 1.01, 5.03 and 7.01): the merger agreement with Xilinx, Inc.",
                   "text only: a pending deal (no Xilinx figure in any print of the range)")
quote(PX, "On October 26, 2020, Advanced Micro Devices, Inc., a Delaware corporation (the “Company”), entered into an Agreement and "
          "Plan of Merger (the “Merger Agreement”), by and among the Company, Thrones Merger Sub, Inc., a Delaware corporation and "
          "wholly owned subsidiary of the Company (“Merger Sub”), and Xilinx, Inc., a Delaware corporation (“Xilinx”)")
sid_w, PW = source("0000002488-19-000018", "eightk", "8-K*.rows.txt",
                   "AMD 8-K of 2019-02-14 (Item 3.02): the exercise of the WCH warrant",
                   "text only: 75,000,000 shares issued, in the share counts from the prints that follow, as published")
quote(PW, "On February 13, 2019, Advanced Micro Devices, Inc. (the “Company”) issued 75,000,000 shares (the “Warrant Shares”) of the "
          "Company’s common stock")

# ── assemble: every earlier fact unchanged, appended in publication order ──
F = copy.deepcopy(BASE)
F["_doc_2018_2021"] = (
    "2018-2021 appended by retro/generators/amd/gen_amd_1821.py from the filings accepted 2018-01-01 to 2021-12-31 (and the "
    "2017 10-Qs for the year-ago inventories; a full-data batch: www.sec.gov and data.sec.gov served a generic client name on "
    "2026-12-02); every earlier fact unchanged (asserted). Vintages: the FY2017-FY2020 10-Ks, each year from the latest filing that "
    "reports it, the ten fiscal years to the latest one (FY2007 to FY2010 leave one by one); FY2016-FY2017 on ASC 606 from the FY2018 "
    "10-K. Prints: the Q4 2017 to Q3 2021 releases, after the close but Q3 2020 (before the open); the year-ago quarters' inventories "
    "from their 10-Qs. FY2017 ($0.04 as first reported), FY2018, FY2019 and FY2020 are kept at GAAP by the one-off tests on each Q4 "
    "release's listed lines; the Q4 2018 release republishes FY2017 on ASC 606 as a loss ($(0.03)), a gap from then. Guides: the next "
    "quarter's revenue, a dollar level plus or minus a stated amount in every release; the fiscal-year revenue growth guides from Q4 "
    "2019 set the segment bridge only.")
F["sources"].update(SOURCES)
F["sources"] = dict(sorted(F["sources"].items(), key=lambda kv: int(kv[0][3:])))
F["history_vintages"] += VINTAGES
F["prints"] += PRINTS
F["guides"] += GUIDES
for k in ("rule_t", "events", "company_names", "splits", "dividends", "price_basis", "ticker", "fiscal_calendar", "listings"):
    assert F[k] == BASE0[k], k
for k in ("history_vintages", "prints", "guides"):
    assert F[k][:len(BASE0[k])] == BASE0[k], k
    assert all(x["published"] >= "2018-01-01" for x in F[k][len(BASE0[k]):]), k
    assert [x["published"] for x in F[k]] == sorted(x["published"] for x in F[k]), (k, "publication order")
assert all(F["sources"][k] == v for k, v in BASE0["sources"].items())
assert all(s["published"] <= CUT for k, s in SOURCES.items())
order = [k for k in BASE0 if k.startswith("_doc")] + ["_doc_2018_2021"] + [k for k in BASE0 if not k.startswith("_doc")]
F = {k: F[k] for k in order}

out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(D, "checklist_amd_1821.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        same = fh.read() == out
    print("AMD.json reproduced byte for byte" if same else "AMD.json DIFFERS from the generator's output")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
print(f"wrote {OUT}: +{len(SOURCES)} sources, +{len(VINTAGES)} vintages, +{len(PRINTS)} prints, +{len(GUIDES)} guides; "
      f"{sum(len(v) for v in CHECKLIST.values())} quoted strings -> {os.path.join(D, 'checklist_amd_1821.json')}")
for pr in PRINTS:
    print(pr["quarter"], pr["published"], pr["sales_pct"], pr["gross_margin_bp"], pr["opex_gap_pp"], pr["inventory_gap_pp"],
          pr["op_margin_bp"], pr["eps_q"], pr["diluted_shares_m"], pr["cash_b"], pr.get("fy_actual", {}).get("eps_normalized"),
          pr.get("fy_actual", {}).get("revenue_usd_b"))
for y, t in FY_TESTS.items():
    print("one-off test", y, t)
for v in VINTAGES:
    print(v["fy_label"], v["published"], v["eps_normalized"], list(v["eps_excluded"]), list(v["revenue_usd_b"]), v["diluted_shares_m"],
          v["prev_fy_op_margin"], v["tax_rate"], v["groups"], v["cash_b"], v["exchange"])
for g in GUIDES:
    print(g["published"], g["doc"], g["quarter"], g["level_m"], g["prior_label"], g["prior_sales_m"], g.get("yoy_pct"),
          (g.get("fy_revenue") or {}).get("growth_pct"))
