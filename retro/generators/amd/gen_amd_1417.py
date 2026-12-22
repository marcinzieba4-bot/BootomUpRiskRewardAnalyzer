#!/usr/bin/env python3
"""
Extend retro/facts/AMD.json (Advanced Micro Devices, Inc., NYSE: AMD, then NASDAQ: AMD from 2015-01-02, CIK 2488) with 2014-2017:
the facts public from 2014-01-01 to 2017-12-31, from AMD's own filings.

    python3 -I retro/generators/amd/gen_amd.py FILINGS_DIR             # the 2008-2009 sheet
    python3 -I retro/generators/amd/gen_amd_1013.py FILINGS_DIR        # + 2010-2013
    python3 -I retro/generators/amd/gen_amd_1417.py FILINGS_DIR [--check]
    python3 -I retro/tools/verbatim.py FILINGS_DIR/checklist_amd_1417.json

FILINGS_DIR is the edgar.py download directory (session scratchpad, never committed):
    python3 retro/tools/edgar.py index 2488 DIR
    python3 retro/tools/edgar.py fetch 2488 DIR --from 2013-04-01 --to 2017-12-31 --forms 10-Q
    python3 retro/tools/edgar.py fetch 2488 DIR --from 2014-01-01 --to 2017-12-31 --forms 8-K 8-K/A 10-K 10-K/A
The base is retro/facts/AMD.json as gen_amd_1013.py writes it (the 2008-2013 sheet): every earlier source, vintage, print, guide and
the rule-T block are asserted unchanged, and this script only appends (one `listings` record is new: the transfer to NASDAQ). As in
gen_amd_1013.py, every raw figure is read from its own labelled row (a release's statement of operations and balance sheet, a 10-Q's
balance sheet, a 10-K's five-year selected data, statement of operations, segment table, cash flow statement and balance sheet), every
rate is computed, every quoted sentence is asserted word for word in its own filing, and DIR/checklist_amd_1417.json is written for
retro/tools/verbatim.py. Each source's date comes from EDGAR's acceptance time (UTC, converted to ET): accepted at or after 16:00 ET,
the next trading day. Only filings accepted on or before 2017-12-31 are read (the year-ago quarters' 10-Qs of 2013 included).
--check compares the output with the committed fact sheet (which must then hold the 2014-2017 facts already: the base is cut back to
2013 first).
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
CUT = "2017-12-31"
D = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST = {}
N0 = 70                      # the first new source id (AMD70)

sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402
_c = retro_tool.chart("AMD")
DAYS = sorted({dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
               for t, c in zip(_c["timestamp"], _c["indicators"]["quote"][0]["close"]) if c is not None})
ALLROWS = {r[3]: r for r in json.load(open(os.path.join(D, "allrows.json"), encoding="utf-8"))}

with open(OUT, encoding="utf-8") as fh:
    BASE = json.load(fh)
if CHECK:      # the committed sheet holds the 2014-2017 facts: cut it back to the 2008-2013 base (everything published before 2014)
    BASE = {**BASE,
            "sources": {k: v for k, v in BASE["sources"].items() if int(k[3:]) < N0},
            "listings": [x for x in BASE["listings"] if x["published"] < "2014-01-01"],
            **{k: [x for x in BASE[k] if x["published"] < "2014-01-01"] for k in ("history_vintages", "prints", "guides")}}
    BASE.pop("_doc_2014_2017", None)
BASE0 = copy.deepcopy(BASE)
assert all(x["published"] < "2014-01-01" for k in ("history_vintages", "prints", "guides") for x in BASE[k])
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


def block(p, start, stop):
    """The converted rows of p from the first line containing start to the next line containing any of stop."""
    ls = text(p).split("\n")
    i = next(k for k, l in enumerate(ls) if start in l)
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
# The year-ago quarters' 10-Qs (inventories at the year-ago quarter end): Q1-Q3 2013 to Q1-Q3 2016
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
TENQ = {
    "Q1 2013": "0001193125-13-201635", "Q2 2013": "0001193125-13-315281", "Q3 2013": "0001193125-13-418892",
    "Q1 2014": "0001193125-14-177314", "Q2 2014": "0001193125-14-289796", "Q3 2014": "0001193125-14-389701",
    "Q1 2015": "0001193125-15-156842", "Q2 2015": "0001628280-15-005620", "Q3 2015": "0000002488-15-000067",
    "Q1 2016": "0000002488-16-000124", "Q2 2016": "0000002488-16-000213", "Q3 2016": "0000002488-16-000263",
}
PQ = {}

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# QUARTERLY PRINTS: the earnings releases (8-K exhibit 99.1), Q4 2013 to Q3 2017
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
REL = [  # quarter, fy, q, accession, period end, release day text, next print
    ("Q4 2013", 2013, 4, "0001193125-14-016032", "2013-12-28", "Jan 21", "Q1 2014 print (mid-April)"),
    ("Q1 2014", 2014, 1, "0001193125-14-147719", "2014-03-29", "Apr 17", "Q2 2014 print (mid-July)"),
    ("Q2 2014", 2014, 2, "0001193125-14-271677", "2014-06-28", "Jul 17", "Q3 2014 print (mid-October)"),
    ("Q3 2014", 2014, 3, "0001193125-14-373863", "2014-09-27", "Oct 16", "Q4 2014 print (mid-January)"),
    ("Q4 2014", 2014, 4, "0001193125-15-014914", "2014-12-27", "Jan 20", "Q1 2015 print (mid-April)"),
    ("Q1 2015", 2015, 1, "0001193125-15-133355", "2015-03-28", "Apr 16", "Q2 2015 print (mid-July)"),
    ("Q2 2015", 2015, 2, "0000002488-15-000040", "2015-06-27", "Jul 16", "Q3 2015 print (mid-October)"),
    ("Q3 2015", 2015, 3, "0000002488-15-000062", "2015-09-26", "Oct 15", "Q4 2015 print (mid-January)"),
    ("Q4 2015", 2015, 4, "0000002488-16-000102", "2015-12-26", "Jan 19", "Q1 2016 print (mid-April)"),
    ("Q1 2016", 2016, 1, "0000002488-16-000118", "2016-03-26", "Apr 21", "Q2 2016 print (mid-July)"),
    ("Q2 2016", 2016, 2, "0000002488-16-000210", "2016-06-25", "Jul 21", "Q3 2016 print (mid-October)"),
    ("Q3 2016", 2016, 3, "0000002488-16-000258", "2016-09-24", "Oct 20", "Q4 2016 print (mid-January)"),
    ("Q4 2016", 2016, 4, "0000002488-17-000017", "2016-12-31", "Jan 31", "Q1 2017 print (late April)"),
    ("Q1 2017", 2017, 1, "0000002488-17-000096", "2017-04-01", "May 1", "Q2 2017 print (late July)"),
    ("Q2 2017", 2017, 2, "0000002488-17-000150", "2017-07-01", "Jul 25", "Q3 2017 print (late October)"),
    ("Q3 2017", 2017, 3, "0000002488-17-000213", "2017-09-30", "Oct 24", "Q4 2017 print (late January)"),
]
PREL, PSID = {}, {}

NOTES = {  # charges, gains and basis changes as published (charges and gains stay in the signals, the MU and NVDA rule)
    "Q4 2013": [("t", "$48M of legal settlements, net, in the operating income, as published; the year-ago quarter with the $273M "
                      "lower of cost or market charge related to the GLOBALFOUNDRIES take-or-pay obligation and $90M of restructuring")],
    "Q1 2014": [("t", "the year-ago quarter with $47M of restructuring and other special charges, net, as published")],
    "Q2 2014": None,
    "Q3 2014": [("t", "the year-ago quarter with $22M of restructuring and other special gains, net, as published")],
    "Q4 2014": [("t", "the $233M goodwill impairment charge and $71M of restructuring and other special charges, net, in the operating "
                      "loss and the $58M lower of cost or market inventory adjustment in the gross margin, as published; the "
                      "year-ago quarter with the $48M of legal settlements")],
    "Q1 2015": [("t", "$87M of restructuring and other special charges, net, in the operating loss, as published")],
    "Q2 2015": [("t", "the $33M technology node transition charge in the gross margin, as published")],
    "Q3 2015": [("q", "Gross margin of 23 percent, down 2 percentage points sequentially, due to an inventory write-down of $65 million."),
                ("t", " (as published) and $48M of restructuring and other special charges, net, in the operating loss")],
    "Q4 2015": [("t", "the year-ago quarter with the $233M goodwill impairment charge, $71M of restructuring and the $58M inventory "
                      "adjustment, as published")],
    "Q1 2016": [("t", "a $7M licensing gain in the operating loss, as published; the year-ago quarter with $87M of restructuring")],
    "Q2 2016": [("q", "The GAAP sequential and year-over-year improvements were primarily due to a gain of $150 million related to the "
                      "formation of our assembly, test, mark and pack (ATMP) joint venture (JV) with Nantong Fujitsu Microelectronics Co."),
                ("t", " (below the operating line, as published); a $26M licensing gain in the operating loss; the ATMP JV under the "
                      "equity method from its April 29, 2016 close")],
    "Q3 2016": [("t", "the $340M charge related to the sixth amendment to the wafer supply agreement with GLOBALFOUNDRIES in the "
                      "gross margin and a $24M licensing gain in the operating loss, as published")],
    "Q4 2016": [("t", "a $31M licensing gain in the operating loss, as published; a 14-week quarter against 13 weeks a year earlier")],
    "Q1 2017": [("t", "a $27M licensing gain in the operating loss, as published (the year-ago quarter's $7M)")],
    "Q2 2017": [("t", "a $25M licensing gain in the operating income, as published (the year-ago quarter's $26M)")],
    "Q3 2017": [("t", "the year-ago quarter with the $340M wafer supply agreement charge in the gross margin, as published")],
}


def stmt(p):
    return block(p, "CONSOLIDATED STATEMENTS OF OPERATIONS", ["BALANCE SHEETS", "COMPREHENSIVE INCOME"])


def bal(p):
    return block(p, "CONSOLIDATED BALANCE SHEETS", ["Total liabilities and", "Total Liabilities and"])


def eps_rows(p, ls):
    """Diluted EPS (from continuing operations where reported) and diluted shares."""
    if has_label(ls, "Continuing operations"):
        er, e = row_in(p, ls, "Continuing operations", 1)       # basic, then diluted
        basis = "GAAP diluted EPS from continuing operations"
    elif has_label(ls, "Diluted"):
        er, e = row_in(p, ls, "Diluted", 0)
        basis = "GAAP diluted EPS"
    else:
        er, e = row_in(p, ls, "Basic and diluted", 0)
        basis = "GAAP basic and diluted EPS"
    sr, sh = first_label(p, ls, ["Diluted", "Basic and diluted"], 0, after="Shares used in")
    return er, e, sr, sh, basis


OP_LABELS = ["Operating income (loss)", "Operating income", "Operating loss"]
PRINTS = []
for (qt, fy, qn, acc, end, rday, nxt) in REL:
    sid, p = source(acc, "eightk", "EX-99.1*.rows.txt", f"AMD {qt} earnings release (8-K exhibit 99.1)",
                    f"the {qt} print: net revenue, gross margin, R&D, MG&A and operating income against the year-ago quarter, "
                    "inventories, cash, debt, EPS and shares; its Current Outlook")
    PREL[qt], PSID[qt] = p, sid
    ls = stmt(p)
    rows = {}
    rows["sales"], s = row_in(p, ls, "Net revenue")
    rows["gp"], g = row_in(p, ls, "Gross margin")
    rows["rd"], rd = row_in(p, ls, "Research and development")
    rows["sga"], sg = row_in(p, ls, "Marketing, general and administrative")
    rows["op"], op = first_label(p, ls, OP_LABELS)
    rows["eps"], e, rows["shares"], sh, eps_basis = eps_rows(p, ls)
    bl = bal(p)
    rows["cash"], cash = row_in(p, bl, "Cash and cash equivalents")
    mkt = 0.0
    for lab in ("Marketable securities", "Long-term marketable securities"):
        if has_label(bl, lab):
            rows[lab], mv = row_in(p, bl, lab)
            mkt += mv[0] or 0.0
    rows["inv"], inv = first_label(p, bl, ["Inventories, net", "Inventories"])
    if any(has_label(bl, x) for x in ("Short-term debt", "Current portion of long-term debt and capital lease obligations")):
        rows["cur_debt"], cd = first_label(p, bl, ["Short-term debt", "Current portion of long-term debt and capital lease obligations"])
    else:                                          # no short-term debt line on the balance sheet (Q1 2017)
        rows["cur_debt"], cd = "(no short-term debt line)", [0.0]
    rows["ltd"], ltd = first_label(p, bl, ["Long-term debt", "Long-term debt, net",
                                           "Long-term debt and capital lease obligations, less current portion"])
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
        ir, iv = first_label(pq, text(pq).split("\n"), ["Inventories, net", "Total inventories"])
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
    pr = dict(
        quarter=qt, fy=fy, q=qn, published=SOURCES[sid]["published"], source=sid, release=rday,
        release_time=(f"after the close on {rday}: 8-K accepted {SOURCES[sid]['filed'].replace(', after the close', '')}; "
                      "public before the open of the next trading day"),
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
        next_print=nxt, cash_return_text=None, note=note,
    )
    PRINTS.append(pr)

# ── the Q4 prints' full years (a Q4 print's year extends the history from its release until the 10-K) ──
Q4 = {p["quarter"]: p for p in PRINTS if p["q"] == 4}


def q4_year(qt):
    p = PREL[qt]
    ls = stmt(p)
    rs = {}
    rs["sales"], s = row_in(p, ls, "Net revenue")
    rs["gp"], g = row_in(p, ls, "Gross margin")
    rs["op"], op = first_label(p, ls, OP_LABELS)
    ptl = [l.split("|")[0].strip() for l in ls if "|" in l and "before" in l.split("|")[0] and "income taxes" in l.split("|")[0]]
    rs["pt"], pt = row_in(p, ls, ptl[0])
    eq = [l.split("|")[0].strip() for l in ls if "|" in l and l.split("|")[0].strip().startswith(("Equity", "Dilution gain"))]
    eqv = [0.0] * 5
    if eq:
        rs["eq"], eqv = row_in(p, ls, eq[0])
        eqv = [x or 0.0 for x in eqv]
    rs["tax"], tx = first_label(p, ls, ["Provision (benefit) for income taxes", "Provision for income taxes"])
    er, e, sr, sh, _ = eps_rows(p, ls)
    rs["eps"], rs["shares"] = er, sr
    return s, g, op, pt, eqv, tx, e, sh, rs


NONGAAP = {  # the release's non-GAAP reconciliation row for the year (shown only: it also removes recurring items)
    2013: ("Q4 2013", "Non-GAAP net income (loss) / Earnings (loss) per share | 45 | 0.06 | 31 | 0.04 | (102) | (0.14) | (83) | (0.11) | (114) | (0.16)",
           "the amortization of acquired intangible assets"),
    2014: ("Q4 2014", "Amortization of acquired intangible assets | 4 | 0.00 | 3 | 0.00 | 4 | 0.00 | 14 | 0.02 | 18 | 0.02",
           "the amortization of acquired intangible assets ($14M, $0.02 a share)"),
    2015: ("Q4 2015", "Stock-based compensation* | 16 | 0.02 | 13 | 0.02 | 16 | 0.02 | 63 | 0.08 | 81 | 0.11",
           "stock-based compensation and the amortization of acquired intangible assets"),
    2016: ("Q4 2016", "Stock-based compensation | 29 | 0.03 | 23 | 0.03 | 16 | 0.02 | 86 | 0.10 | 63 | 0.08",
           "stock-based compensation, non-cash interest expense and the ATMP JV's equity results"),
}
NG_EPS = {2013: "$(0.11)", 2014: "$0.06", 2015: "$(0.54)", 2016: "$(0.14)"}
FY_TEXT = {}
for fy, (qt, row, rec) in NONGAAP.items():
    P = PREL[qt]
    quote(P, row)
    FY_TEXT[fy] = dict(
        excluded=True,
        note=(f"a loss: the {qt} release's GAAP diluted EPS for the year, no figure excluding only one-offs (the release's non-GAAP "
              f"figure, {NG_EPS[fy]} a share, also removes {rec}, which recur: the AVGO, PFE and V rule), excluded as the latest "
              "year and then a gap"),
        norm=f"FY{fy % 100:02d} from the {qt} release: a loss, excluded")

for qt, p in Q4.items():
    fy = p["fy"]
    s, g, op, pt, eqv, tx, e, sh, rs = q4_year(qt)
    fy_rev, fy_rev0 = s[3], s[4]
    pt_fy = pt[3] + eqv[3]
    assert e[3] < 0, (qt, "a loss year")
    p["rows"].update({f"fy_{k}": v for k, v in rs.items()})
    t = FY_TEXT[fy]
    p["fy_actual"] = dict(
        fy=fy, fy_label=f"FY{fy % 100:02d}", eps_normalized=None,
        revenue_usd_b=round(fy_rev / 1000, 3), diluted_shares_m=sh[3],
        excluded_note=f"{eps_txt(e[3])} a diluted share, " + t["note"],
        normalization_note=t["norm"],
        op_margin=r2(op[3] / fy_rev * 100),
        op_margin_note=f"FY{fy % 100:02d} operating income (loss) ${op[3]:,.0f}M / net revenue ${fy_rev:,.0f}M ({qt} release)",
        pretax_margin=r2(pt_fy / fy_rev * 100),
        pretax_margin_note=(f"FY{fy % 100:02d} income (loss) before income taxes ${pt_fy:,.0f}M"
                            + (" (with the investee line)" if eqv[3] else "") + f" / net revenue ${fy_rev:,.0f}M ({qt} release)"),
        gross_margin=r2(g[3] / fy_rev * 100), sales_growth=r1(pct(fy_rev0, fy_rev)),
        tax_rate=round(tx[3] / pt_fy, 4),
        tax_note=f"FY{fy % 100:02d} income tax provision (benefit) ${tx[3]:,.0f}M / pre-tax ${pt_fy:,.0f}M",
    )

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# GUIDES: the next quarter's revenue (the NVDA level rule: a stated change on the latest quarter's revenue, read against the
# year-ago quarter from its own release)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
PRQ = {p["quarter"]: p for p in PRINTS}
for p in BASE["prints"]:
    PRQ.setdefault(p["quarter"], p)
SEQ = {  # quarter of the release -> (guided quarter, the outlook sentence, sequential change range in %)
    "Q4 2013": ("Q1 2014", "For the first quarter of 2014, AMD expects revenue to decrease 16 percent, plus or minus 3 percent, sequentially.", (-19.0, -13.0)),
    "Q1 2014": ("Q2 2014", "For the second quarter of 2014, AMD expects revenue to increase 3 percent, plus or minus 3 percent, sequentially.", (0.0, 6.0)),
    "Q2 2014": ("Q3 2014", "For the third quarter of 2014, AMD expects revenue to increase 2 percent, plus or minus 3 percent, sequentially.", (-1.0, 5.0)),
    "Q3 2014": ("Q4 2014", "For Q4 2014, AMD expects revenue to decrease 13 percent, plus or minus 3 percent, sequentially.", (-16.0, -10.0)),
    "Q4 2014": ("Q1 2015", "For Q1 2015, AMD expects revenue to decrease 15 percent, plus or minus 3 percent, sequentially.", (-18.0, -12.0)),
    "Q1 2015": ("Q2 2015", "For Q2 2015, AMD expects revenue to decrease 3 percent, plus or minus 3 percent, sequentially.", (-6.0, 0.0)),
    "Q2 2015": ("Q3 2015", "For Q3 2015, AMD expects revenue to increase 6 percent, plus or minus 3 percent, sequentially.", (3.0, 9.0)),
    "Q3 2015": ("Q4 2015", "For Q4 2015, AMD expects revenue to decrease 10 percent, plus or minus 3 percent, sequentially.", (-13.0, -7.0)),
    "Q4 2015": ("Q1 2016", "For Q1 2016, based on a 13 week quarter, AMD expects revenue to decrease 14 percent, plus or minus 3 percent, sequentially.", (-17.0, -11.0)),
    "Q1 2016": ("Q2 2016", "For Q2 2016, AMD expects revenue to increase 15 percent, plus or minus 3 percent, sequentially.", (12.0, 18.0)),
    "Q2 2016": ("Q3 2016", "For Q3 2016, AMD expects revenue to increase 18 percent sequentially, plus or minus 3 percent.", (15.0, 21.0)),
    "Q3 2016": ("Q4 2016", "For Q4 2016, AMD expects revenue to decrease 18 percent sequentially, plus or minus 3 percent.", (-21.0, -15.0)),
    "Q4 2016": ("Q1 2017", "For Q1 2017, AMD expects revenue to decrease 11 percent sequentially, plus or minus 3 percent.", (-14.0, -8.0)),
    "Q1 2017": ("Q2 2017", "For the second quarter of 2017, AMD expects revenue to increase approximately 17 percent sequentially, plus or minus 3 percent.", (14.0, 20.0)),
    "Q2 2017": ("Q3 2017", "For the third quarter of 2017, AMD expects revenue to increase approximately 23 percent sequentially, plus or minus 3 percent.", (20.0, 26.0)),
    "Q3 2017": ("Q4 2017", "For the fourth quarter of 2017, AMD expects revenue to decrease approximately 15 percent sequentially, plus or minus 3 percent.", (-18.0, -12.0)),
}
# display only: a release's own sentence beside the guide (the stated year-over-year midpoint, a fiscal year's revenue in words or
# as a bound: no field, the NVDA words rule and the bounds rule)
EXTRA = {
    "Q3 2016": ("The midpoint of guidance would result in Q4 2016 revenue increasing approximately 12 percent year-over-year and 2016 "
                "revenue increasing 6 percent from 2015.", "release"),
    "Q4 2016": ("The midpoint of guidance would result in Q1 2017 revenue increasing approximately 18 percent year-over-year.", "release"),
    "Q1 2017": ("Revenue to increase low double digit percentage y/y,", "commentary"),
    "Q2 2017": ("Revenue to increase by a mid to high teens percentage year-over-year,", "commentary"),
    "Q3 2017": ("AMD now expects annual 2017 revenue to increase by greater than 20 percent, compared to prior guidance of "
                "mid-to-high teens percentage.", "release"),
}
COMMENTARY = {}


def year_ago(q):
    return f"{q[:2]} {int(q[-4:]) - 1}"


def level_guide(**g):
    lv = g["level_m"]
    g["yoy_pct"] = [r1(pct(g["prior_sales_m"], x)) for x in lv]
    return g


GUIDES = []
for qt, (nq, w, (lo, hi)) in SEQ.items():
    pr = PRQ[qt]
    p = PREL[qt]
    ya = PRQ[year_ago(nq)]
    base = pr["raw"]["sales_m"]
    acc = next(a for (q, _, _, a, _, _, _) in REL if q == qt)
    cps = sorted(glob.glob(os.path.join(D, "eightk", acc, "EX-99.2*.rows.txt")))
    assert len(cps) == 1 and "CFO Commentary" in text(cps[0])[:400], (qt, cps)
    cp = cps[0]
    COMMENTARY[qt] = cp
    disp = ("a stated sequential change plus or minus a stated amount, read as a range on the latest quarter's revenue (the MU "
            "plus-or-minus form); the CFO commentary is filed with the release as its exhibit 99.2: its revenue line repeats the "
            "release's, and its gross margin, operating expense, interest, tax and inventory outlooks are components (display "
            "only: no operating margin guide)")
    if qt in EXTRA:
        sent, where = EXTRA[qt]
        disp += (f"; '{quote(p if where == 'release' else cp, sent)}' ({'the release' if where == 'release' else 'the CFO commentary'}; "
                 "display only: a stated midpoint is the range's own arithmetic, and a fiscal year's revenue in words or as a "
                 "bound gives no field)")
    GUIDES.append(level_guide(fy=int(nq[-4:]), published=pr["published"], source=pr["source"], doc=f"{qt} release", quarter=nq,
                              seq_pct=[lo, hi], base_quarter=qt, base_sales_m=base,
                              level_m=[round(base * (1 + lo / 100), 2), round(base * (1 + hi / 100), 2)],
                              prior_label=ya["quarter"], prior_sales_m=ya["raw"]["sales_m"], prior_source=ya["source"],
                              quote=quote(p, w), display=disp))
# the 8-K of 2015-07-06: an estimate for Q2 2015, which had ended, made before its print, read as its guide (the TMO rule)
sid_p1, P1 = source("0000002488-15-000035", "eightk", "EX-99.1*.rows.txt",
                    "AMD 8-K of 2015-07-06 (exhibit 99.1): 'AMD Updates Second Quarter Outlook'",
                    "the Q2 2015 revenue estimate for the quarter just ended (read as its guide, the TMO rule)")
ya, base = PRQ["Q2 2014"], PRQ["Q1 2015"]["raw"]["sales_m"]
GUIDES.append(level_guide(
    fy=2015, published=SOURCES[sid_p1]["published"], source=sid_p1, doc="8-K of 2015-07-06", quarter="Q2 2015",
    seq_pct=[-8.0, -8.0], base_quarter="Q1 2015", base_sales_m=base,
    level_m=[round(base * 0.92, 2), round(base * 0.92, 2)], prior_label="Q2 2014", prior_sales_m=ya["raw"]["sales_m"],
    prior_source=ya["source"],
    quote=quote(P1, "The company now expects second quarter revenue to decrease approximately 8 percent sequentially, compared to "
                    "the previous guidance of down 3 percent, plus or minus 3 percent."),
    display=("'" + quote(P1, "AMD (NASDAQ: AMD) today announced that revenue for the second quarter ended June 27, 2015 is expected to "
                             "be lower than previously guided.") + "'; the gross margin words display only"),
    estimate_after_end=("an estimate for the quarter that ended on June 27, 2015, made before its print: read as that quarter's "
                        "guide (the TMO rule for an estimate of a quarter just ended)")))
GUIDES.sort(key=lambda g: (g["published"], int(g["source"][3:])))

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# LISTING: the transfer from the NYSE to NASDAQ (the 8-K of 2014-12-09, Item 3.01), effective 2015-01-02
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
sid_l, P_L = source("0001193125-14-437727", "eightk", "8-K*.rows.txt",
                    "AMD 8-K of 2014-12-09 (Item 3.01): the transfer of the listing of its common stock to NASDAQ",
                    "NASDAQ: AMD from January 2, 2015 (display only)")
LQ = quote(P_L, "On December 9, 2014, Advanced Micro Devices, Inc. (“AMD”) provided written notice to The New York Stock Exchange "
                "(“NYSE”) that AMD expects to voluntarily delist from NYSE at the close of trading on December 31, 2014 and intends "
                "to transfer the listing of its common stock to The NASDAQ Stock Market (“NASDAQ”) to commence trading on the next "
                "business day, January 2, 2015.")
LISTINGS = [dict(symbol="AMD", exchange="NASDAQ", published=SOURCES[sid_l]["published"], effective="2015-01-02", source=sid_l,
                 note=f"the listing transfer the 8-K of 2014-12-09 announces: '{LQ}'")]

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# HISTORY VINTAGES: the FY2013-FY2016 10-Ks (each year from the latest filing that reports it; the ten fiscal years to the latest
# one: FY2004 leaves with the FY2014 10-K, FY2005 with the FY2015 10-K, FY2006 with the FY2016 10-K)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
TENK = {2013: "0001193125-14-057240", 2014: "0001193125-15-054362", 2015: "0000002488-16-000111", 2016: "0000002488-17-000043"}
DIV = "Currently, we do not have any plans to pay dividends on our common stock."
FIRST = {2013: "We are a global semiconductor company with facilities around the world.",
         2014: "We are a global semiconductor company with facilities worldwide.",
         2015: "We are a global semiconductor company.", 2016: "We are a global semiconductor company."}
CYC = ("The semiconductor industry is highly cyclical and has experienced severe downturns that have materially adversely affected, "
       "and may continue to materially adversely affect, our business in the future.")
INTEL = "Intel Corporation’s dominance of the microprocessor market and its aggressive business practices may limit our ability to compete effectively."
EXCH = {2013: ("NYSE", "Our common stock (symbol “AMD”) is listed on the New York Stock Exchange."),
        2014: ("NASDAQ", "On January 2, 2015, we transferred the listing of our common stock to The Nasdaq Stock Market (Nasdaq) under "
                         "the symbol “AMD”."),
        2015: ("NASDAQ", "Our common stock is listed on The NASDAQ Stock Market (NASDAQ) under the symbol “AMD”."),
        2016: ("NASDAQ", "Our common stock is listed on The NASDAQ Capital Market (NASDAQ) under the symbol “AMD”.")}
CLOUD_Q = {2013: "Servers are also used in cloud computing, which is a computing model where data, applications and services are "
                 "delivered over the internet or an intranet.",
           2016: "Servers are also used in cloud computing, which is a computing model where data, applications and services are "
                 "delivered over the internet or an intranet which can be rapidly provisioned and released with minimal effort."}
CLOUD_Q[2014] = CLOUD_Q[2015] = CLOUD_Q[2013]
STREAM_Q = {2015: "In May 2015, we introduced the AMD 7000 Series APUs, formerly codenamed “Carrizo-L”, designed to prolong battery "
                  "life and enable uninterrupted video streaming in mainstream notebooks.",
            2016: "virtual desktop infrastructure (VDI) use cases primarily focused on workstation-class virtualization, remote "
                  "desktop and content streaming workloads."}
BUSINESS = {
    2013: "x86 microprocessors, APUs, chipsets, embedded processors and dense servers (Computing Solutions) and graphics, semi-custom SoCs and game console technology (Graphics and Visual Solutions)",
    2014: "x86 microprocessors, APUs, chipsets and discrete and professional graphics (Computing and Graphics) and server and embedded processors, dense servers and semi-custom SoCs for game consoles (Enterprise, Embedded and Semi-Custom)",
    2015: "x86 microprocessors, APUs, chipsets and discrete graphics (Computing and Graphics) and server and embedded processors and semi-custom SoCs for game consoles (Enterprise, Embedded and Semi-Custom)",
    2016: "x86 microprocessors, APUs, chipsets and discrete and professional graphics (Computing and Graphics) and server and embedded processors, semi-custom SoCs and IP licensing (Enterprise, Embedded and Semi-Custom)",
}
SEGS = {2013: ("Computing Solutions", "Graphics and Visual Solutions", "All Other")}
SEGS[2014] = SEGS[2015] = SEGS[2016] = ("Computing and Graphics", "Enterprise, Embedded and Semi-Custom", "All Other")
SEG_HEAD = "The following table provides a summary of net revenue and operating income (loss) by segment"


def why(p, y):
    return (f"'{quote(p, FIRST[y])}' '{quote(p, INTEL)}' '{quote(p, CYC)}' The 10-K calls the semiconductor industry cyclical, not "
            "AMD's own business (the AVGO and MU reading: DURABLE, label only)")   # the theme clause is the builder's (live themes)


def theme_reading(p, y):
    """AMD's own words, read for each theme that goes live in 2015 (the builder names the ones live on AS_OF)."""
    doc = f"FY{y} 10-K"
    t = norm(text(p)).lower()
    assert "e-commerce" not in t and "ecommerce" not in t, y
    assert "greenhouse" not in t and "climate change" not in t and "fossil" not in t, y
    st = (f"the {doc} names streaming only as a workload AMD's chips serve: '{quote(p, STREAM_Q[y])}'" if y in STREAM_Q else
          f"the {doc} does not use the word streaming")
    if y not in STREAM_Q:
        assert "streaming" not in t, y
    return {"ECOMMERCE": f"the {doc} does not mention e-commerce, and AMD is a chip supplier, not a physical retailer",
            "STREAMING": st + "; AMD sells no pay-TV",
            "ENERGY_TRANSITION": (f"the {doc} names no climate change, greenhouse gas or fossil fuel (its one 'climate' is the "
                                  "business climate of the goodwill test); AMD holds no reserves and refines nothing")}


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
    six = block(p, "Five Years Ended", ["ITEM 7."])
    if has_label(six, "Continuing operations"):
        re_, e = row_in(p, six, "Continuing operations", 1)       # diluted, from continuing operations
        eps_word = "from continuing operations"
    else:
        re_, e = row_in(p, six, "Diluted", 0)                     # FY2016 10-K: no discontinued operations in the five years
        eps_word = "(net loss per share; no discontinued operations in the five years)"
    rr, rv = row_in(p, six, "Net revenue")
    rs_, sh = row_in(p, six, "Diluted", 0, after="Shares used in per share calculation")
    yrs = [str(y - k) for k in range(5)]
    assert len(e) == len(rv) == len(sh) == 5, (y, e, rv, sh)
    st = block(p, "Consolidated Statements of Operations", ["Consolidated Balance Sheets", "Consolidated Statements of Comprehensive"])
    rg, gmv = row_in(p, st, "Gross margin")
    ro, op = first_label(p, st, OP_LABELS)
    rt, tx = first_label(p, st, ["Provision (benefit) for income taxes", "Provision for income taxes"])
    eql = [l.split("|")[0].strip() for l in st if "|" in l and l.split("|")[0].strip().startswith("Equity in")]
    eqv = 0.0
    if eql:
        req, eqr = row_in(p, st, eql[0])
        eqv = eqr[0] or 0.0
    ls_all = text(p).split("\n")
    i0 = next(k for k, l in enumerate(ls_all) if l.startswith(SEG_HEAD))
    segt = ls_all[i0:i0 + 30]
    ptl = [l.split("|")[0].strip() for l in segt if "|" in l and "before income taxes" in l.split("|")[0]]
    rpt_r, ptv = row_in(p, segt, ptl[0])
    pt0 = ptv[0] + eqv
    groups, seg_rows = [], []
    segr = segt[:next(k for k, l in enumerate(segt) if l.startswith("Total net revenue"))]    # the net revenue part of the table
    for nm in SEGS[y]:
        if not has_label(segr, nm):
            continue
        sr, sv = row_in(p, segr, nm)
        seg_rows.append(sr)
        if sv[0] is None or sv[0] == 0:
            continue
        groups.append([nm, round(sv[0] / 1000, 3), r1(pct(sv[1], sv[0])) if sv[1] else None])
    rc, cfo = first_label(p, ls_all, ["Net cash provided by (used in) operating activities", "Net cash used in operating activities"])
    rk, cap = row_in(p, ls_all, "Purchases of property, plant and equipment")
    bs = block(p, "Consolidated Balance Sheets", ["Total liabilities and", "Total Liabilities and"])
    rcs, cash = row_in(p, bs, "Cash and cash equivalents")
    cash_m, cash_rows = cash[0], [rcs]
    for lab in ("Marketable securities", "Long-term marketable securities"):
        if has_label(bs, lab):
            rm, mv = row_in(p, bs, lab)
            cash_m += mv[0] or 0.0
            cash_rows.append(rm)
    epsd, revd, shd = dict(zip(yrs, e)), dict(zip(yrs, rv)), dict(zip(yrs, sh))
    keep = lambda k: int(k) > y - 10                    # the ten fiscal years to the latest one
    eps_norm = {k: v for k, v in prev["eps_normalized"].items() if k not in epsd and keep(k)}
    eps_src = {k: v for k, v in prev["eps_sources"].items() if k not in epsd and keep(k)}
    if "2011" in epsd:
        assert epsd["2011"] == 0.67, epsd
        eps_norm["2011"], eps_src["2011"] = epsd["2011"], sid
    excl = {k: v for k, v in prev["eps_excluded"].items() if k not in epsd and keep(k)}
    for k, v in epsd.items():
        if k == "2011":
            continue
        assert v is not None and (v < 0 or k in EXCL_9_10), (k, v)
        latest = int(k) == y
        if k in EXCL_9_10:
            excl[k] = f"{eps_txt(v)} a diluted share from continuing operations (FY{y} 10-K), {EXCL_9_10[k]}, a gap"
        else:
            excl[k] = (f"a loss: {eps_txt(v)} a diluted share {eps_word} (FY{y} 10-K), "
                       + ("no figure excluding only one-offs, excluded as the latest year" if latest else "a gap"))
    excl = dict(sorted(excl.items()))
    first_ex = {k: v for k, v in prev.get("eps_first_excluded", {}).items() if keep(str(int(k) + 1))}
    rev = {**{k: v for k, v in prev["revenue_usd_b"].items() if k not in revd and keep(k)},
           **{k: round(v / 1000, 3) for k, v in revd.items()}}
    rev_src = {**{k: v for k, v in prev["revenue_sources"].items() if k not in revd and keep(k)}, **{k: sid for k in revd}}
    shs = {**{k: v for k, v in prev["diluted_shares_m"].items() if k not in shd and keep(k)}, **shd}
    shs_src = {**{k: v for k, v in prev["shares_sources"].items() if k not in shd and keep(k)}, **{k: sid for k in shd}}
    rev, rev_src = dict(sorted(rev.items())), dict(sorted(rev_src.items()))
    shs, shs_src = dict(sorted(shs.items())), dict(sorted(shs_src.items()))
    eps_norm, eps_src = dict(sorted(eps_norm.items())), dict(sorted(eps_src.items()))
    assert all(keep(k) for d in (rev, shs, eps_norm, excl) for k in d) and len(rev) == 10 - (y < 2013), (y, sorted(rev))
    left = sorted({k for k in prev["revenue_usd_b"] if not keep(k)})
    cur_rev, prev_rev = revd[str(y)], revd[str(y - 1)]
    V = dict(prev)
    V.update(
        published=SOURCES[sid]["published"], sources=[sid], fy_label=f"FY{y % 100:02d}",
        why=why(p, y),
        eps_normalized=eps_norm, eps_sources=eps_src, eps_excluded=excl, eps_first_excluded=first_ex,
        revenue_usd_b=rev, revenue_sources=rev_src, diluted_shares_m=shs, shares_sources=shs_src,
        fiscal_year_ends=fy_ends([y - 2, y - 1, y]),
        normalization=("GAAP diluted EPS from continuing operations, each year from the latest filing that reports it, the ten fiscal "
                       f"years to FY{y}: "
                       + ", ".join(f"FY{k[2:]} " + ("the FY" + str(y) + " 10-K" if eps_src[k] == sid else "carried from "
                                                   + SOURCES.get(eps_src[k], BASE['sources'].get(eps_src[k], {})).get('title', eps_src[k]))
                                   for k in eps_norm)
                       + ("; FY2004 and FY2005's listed items small fractions of their income, as before" if "2005" in eps_norm else "")
                       + "; FY2011 kept: its listed items net to $150M of benefits against $345M of continuing income without them "
                         "(neither test met, every listed line summed)"
                       + (f"; FY{left[-1][2:]} leaves (the ten fiscal years to the latest one)" if left else "")),
        prev_fy_op_margin=r2(op[0] / cur_rev * 100),
        prev_fy_op_margin_note=f"FY{y % 100:02d} operating income (loss) ${op[0]:,.0f}M / net revenue ${cur_rev:,.0f}M (FY{y} 10-K)",
        prev_fy_pretax_margin=r2(pt0 / cur_rev * 100),
        prev_fy_pretax_margin_note=(f"FY{y % 100:02d} income (loss) before income taxes ${pt0:,.0f}M"
                                    + (" (with the investee line of the statement of operations)" if eqv else "")
                                    + f" / net revenue ${cur_rev:,.0f}M (FY{y} 10-K, the segment table)"),
        prev_fy_gross_margin=r2(gmv[0] / cur_rev * 100), prev_fy_sales_growth=r1(pct(prev_rev, cur_rev)),
        tax_rate=round(tx[0] / pt0, 4),
        tax_note=f"FY{y % 100:02d} income tax provision (benefit) ${tx[0]:,.0f}M / pre-tax ${pt0:,.0f}M (FY{y} 10-K)",
        fcf_b=round((cfo[0] + cap[0]) / 1000, 3), fcf_label=f"FY{y % 100:02d}",
        fcf_note=(f"net cash provided by (used in) operating activities ${cfo[0]:,.0f}M less purchases of property, plant and "
                  f"equipment ${-cap[0]:,.0f}M"),
        cash_b=round(cash_m / 1000, 3), dividend_annual=0.0,
        dividend_note=f"none: '{quote(p, DIV)}' (FY{y} 10-K)",
        cash_return_text=f"no dividend ('{DIV}', FY{y} 10-K) and no repurchase program",
        business_line=BUSINESS[y],
        groups=groups,
        groups_basis=f"FY{y % 100:02d} segment net revenue (FY{y} 10-K)",
        exchange=EXCH[y][0], exchange_quote=quote(p, EXCH[y][1]),
        rows=dict(eps=re_, sales=rr, shares=rs_, oi=ro, pt=rpt_r, gm=rg, tax=rt, cfo=rc, capex=rk, cash=cash_rows, segments=seg_rows),
        cloud_quote=quote(p, CLOUD_Q[y]), cloud_doc=f"FY{y} 10-K",
        theme_reading=theme_reading(p, y),
    )
    if not first_ex:
        V.pop("eps_first_excluded")
    VINTAGES.append(V)
    prev = V

# ── other filings read (dated; display only, no model input) ──
sid_ws, P_WS = source("0000002488-16-000247", "eightk", "8-K*.rows.txt",
                      "AMD 8-K of 2016-08-31 (Items 1.01 and 3.02): the sixth amendment to the wafer supply agreement",
                      "the approximately $335 million charge the Q3 2016 print includes ($340M as published; adds nothing)")
quote(P_WS, "The Company expects to record a one-time accounting charge in the third fiscal quarter of 2016 of approximately $335 "
            "million comprised of the $100 million payment under the Sixth Amendment and the value of the warrant under the Warrant "
            "Agreement which is approximately $235 million.")
sid_jv, P_JV = source("0000002488-16-000127", "eightk", "8-K*.rows.txt",
                      "AMD 8-K of 2016-04-29 (Items 2.01 and 7.01): the sale of 85% of the ATMP JV",
                      "the ATMP JV's close, under the equity method from then (in the Q2 2016 print, as published; adds nothing)")
quote(P_JV, "As a result of the sale, NFME’s affiliates own 85% of the equity interests in each JV while certain of the Company’s "
            "subsidiaries own the remaining 15%.")

# ── assemble: every earlier fact unchanged, appended in publication order ──
F = copy.deepcopy(BASE)
F["_doc_2014_2017"] = (
    "2014-2017 appended by retro/generators/amd/gen_amd_1417.py from the filings accepted 2014-01-01 to 2017-12-31 (and the "
    "2013 10-Qs for the year-ago inventories; a full-data batch: www.sec.gov and data.sec.gov served a generic client name on "
    "2026-12-02); every earlier fact unchanged (asserted). Vintages: the FY2013-FY2016 10-Ks, each year from the latest filing that "
    "reports it, the ten fiscal years to the latest one (FY2004, FY2005 and FY2006 leave one by one). Prints: the Q4 2013 to Q3 2017 "
    "releases, every one after the close; the year-ago quarters' inventories from their 10-Qs. FY2013, FY2014, FY2015 and FY2016 "
    "are losses, each excluded as the latest year and then a gap. Guides: the next quarter's revenue, a sequential change plus or "
    "minus a stated amount in every release; the 8-K of 2015-07-06 is an estimate for a quarter just ended. Listing: NASDAQ from "
    "2015-01-02 (the 8-K of 2014-12-09).")
F["sources"].update(SOURCES)
F["sources"] = dict(sorted(F["sources"].items(), key=lambda kv: int(kv[0][3:])))
F["history_vintages"] += VINTAGES
F["prints"] += PRINTS
F["guides"] += GUIDES
F["listings"] += LISTINGS
for k in ("rule_t", "events", "company_names", "splits", "dividends", "price_basis", "ticker", "fiscal_calendar"):
    assert F[k] == BASE0[k], k
for k in ("history_vintages", "prints", "guides", "listings"):
    assert F[k][:len(BASE0[k])] == BASE0[k], k
    assert all(x["published"] >= "2014-01-01" for x in F[k][len(BASE0[k]):]), k
    assert [x["published"] for x in F[k]] == sorted(x["published"] for x in F[k]), (k, "publication order")
assert all(F["sources"][k] == v for k, v in BASE0["sources"].items())
assert all(s["published"] <= CUT for k, s in SOURCES.items())
order = [k for k in BASE0 if k.startswith("_doc")] + ["_doc_2014_2017"] + [k for k in BASE0 if not k.startswith("_doc")]
F = {k: F[k] for k in order}

out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(D, "checklist_amd_1417.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        same = fh.read() == out
    print("AMD.json reproduced byte for byte" if same else "AMD.json DIFFERS from the generator's output")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
print(f"wrote {OUT}: +{len(SOURCES)} sources, +{len(VINTAGES)} vintages, +{len(PRINTS)} prints, +{len(GUIDES)} guides, "
      f"+{len(LISTINGS)} listing; {sum(len(v) for v in CHECKLIST.values())} quoted strings -> {os.path.join(D, 'checklist_amd_1417.json')}")
for pr in PRINTS:
    print(pr["quarter"], pr["published"], pr["sales_pct"], pr["gross_margin_bp"], pr["opex_gap_pp"], pr["inventory_gap_pp"],
          pr["op_margin_bp"], pr["eps_q"], pr["diluted_shares_m"], pr["cash_b"], pr.get("fy_actual", {}).get("revenue_usd_b"))
for v in VINTAGES:
    print(v["fy_label"], v["published"], v["eps_normalized"], list(v["eps_excluded"]), list(v["revenue_usd_b"]), v["diluted_shares_m"],
          v["prev_fy_op_margin"], v["tax_rate"], v["groups"], v["cash_b"], v["exchange"])
for g in GUIDES:
    print(g["published"], g["doc"], g["quarter"], g.get("yoy_pct"))
