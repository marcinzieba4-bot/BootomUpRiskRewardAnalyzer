#!/usr/bin/env python3
"""
Extend retro/facts/AMD.json (Advanced Micro Devices, Inc., NYSE: AMD, CIK 2488) with 2010-2013: the facts public from 2010-01-01
to 2013-12-31, from AMD's own filings.

    python3 -I retro/generators/amd/gen_amd.py FILINGS_DIR             # the 2008-2009 sheet, the base (byte for byte)
    python3 -I retro/generators/amd/gen_amd_1013.py FILINGS_DIR [--check]
    python3 -I retro/tools/verbatim.py FILINGS_DIR/checklist_amd_1013.json

FILINGS_DIR is the edgar.py download directory (session scratchpad, never committed):
    python3 retro/tools/edgar.py index 2488 DIR
    python3 retro/tools/edgar.py fetch 2488 DIR --from 2010-03-01 --to 2013-12-31 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
    (plus the two fetches gen_amd.py names, for the base and the 2009 10-Qs and the Q4 2009 release and FY2009 10-K)
The base is retro/facts/AMD.json as gen_amd.py writes it (the 2008-2009 sheet): every earlier source, vintage, print, guide and the
rule-T block are asserted unchanged, and this script only appends. As in gen_amd.py, every raw figure is read from its own labelled
row (a release's statement of operations and balance sheet, a 10-Q's balance sheet, a 10-K's five-year selected data, statement of
operations, segment table, cash flow statement and balance sheet), every rate is computed, every quoted sentence is asserted word
for word in its own filing, and DIR/checklist_amd_1013.json is written for retro/tools/verbatim.py. Each source's date comes from
EDGAR's acceptance time (UTC, converted to ET): accepted at or after 16:00 ET, the next trading day. Only filings accepted on or
before 2013-12-31 are read. --check compares the output with the committed fact sheet (which must then hold the 2010-2013 facts
already: the base is cut back to 2009 first).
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
CUT = "2013-12-31"
D = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST = {}

sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402
_c = retro_tool.chart("AMD")
DAYS = sorted({dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
               for t, c in zip(_c["timestamp"], _c["indicators"]["quote"][0]["close"]) if c is not None})
ALLROWS = {r[3]: r for r in json.load(open(os.path.join(D, "allrows.json"), encoding="utf-8"))}

with open(OUT, encoding="utf-8") as fh:
    BASE = json.load(fh)
if CHECK:      # the committed sheet holds the 2010-2013 facts: cut it back to the 2008-2009 base (everything published before 2010)
    BASE = {**BASE,
            "sources": {k: v for k, v in BASE["sources"].items() if int(k[3:]) <= 34},
            **{k: [x for x in BASE[k] if x["published"] < "2010-01-01"] for k in ("history_vintages", "prints", "guides")}}
    BASE["_doc"] = BASE.pop("_doc_2008_2009")
    BASE.pop("_doc_2010_2013", None)
    BASE = {"_doc": BASE["_doc"], **{k: v for k, v in BASE.items() if k != "_doc"}}
BASE0 = copy.deepcopy(BASE)
assert all(x["published"] < "2010-01-01" for k in ("history_vintages", "prints", "guides") for x in BASE[k])
assert max(int(k[3:]) for k in BASE["sources"]) == 34


def dated(acc):
    """(published, filed text) by the acceptance-time rule."""
    r = ALLROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    assert day <= CUT or acc in YEAR_AGO_OK, (acc, day)
    hm = t.strftime("%H:%M")
    if hm >= "16:00":
        nxt = next(d for d in DAYS if d > day)
        return nxt, f"{t.strftime('%Y-%m-%d %H:%M')} ET, after the close"
    if hm < "09:30":
        return day, f"{t.strftime('%Y-%m-%d %H:%M')} ET, before the open"
    return day, f"{t.strftime('%Y-%m-%d %H:%M')} ET, during the session"


YEAR_AGO_OK = set()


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
_N = [35]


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
# The year-ago quarters' 10-Qs (inventories at the year-ago quarter end): Q1-Q3 2009 to Q1-Q3 2012
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
TENQ = {
    "Q1 2009": "0001193125-09-101683", "Q2 2009": "0001193125-09-165410", "Q3 2009": "0001193125-09-223772",
    "Q1 2010": "0001193125-10-106750", "Q2 2010": "0001193125-10-177386", "Q3 2010": "0001193125-10-246357",
    "Q1 2011": "0001193125-11-134452", "Q2 2011": "0001193125-11-218202", "Q3 2011": "0001193125-11-304833",
    "Q1 2012": "0001193125-12-222047", "Q2 2012": "0001193125-12-332074", "Q3 2012": "0001193125-12-446647",
}
PQ = {}

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# QUARTERLY PRINTS: the earnings releases (8-K exhibit 99.1), Q4 2009 to Q3 2013
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
REL = [  # quarter, fy, q, accession, period end, release day text, next print
    ("Q4 2009", 2009, 4, "0001193125-10-009806", "2009-12-26", "Jan 21", "Q1 2010 print (mid-April)"),
    ("Q1 2010", 2010, 1, "0001193125-10-084392", "2010-03-27", "Apr 15", "Q2 2010 print (mid-July)"),
    ("Q2 2010", 2010, 2, "0001193125-10-159512", "2010-06-26", "Jul 15", "Q3 2010 print (mid-October)"),
    ("Q3 2010", 2010, 3, "0001193125-10-229536", "2010-09-25", "Oct 14", "Q4 2010 print (mid-January)"),
    ("Q4 2010", 2010, 4, "0001193125-11-011350", "2010-12-25", "Jan 20", "Q1 2011 print (mid-April)"),
    ("Q1 2011", 2011, 1, "0001193125-11-105247", "2011-04-02", "Apr 21", "Q2 2011 print (mid-July)"),
    ("Q2 2011", 2011, 2, "0001193125-11-193677", "2011-07-02", "Jul 21", "Q3 2011 print (late October)"),
    ("Q3 2011", 2011, 3, "0001193125-11-284179", "2011-10-01", "Oct 27", "Q4 2011 print (late January)"),
    ("Q4 2011", 2011, 4, "0001193125-12-021861", "2011-12-31", "Jan 24", "Q1 2012 print (mid-April)"),
    ("Q1 2012", 2012, 1, "0001193125-12-170747", "2012-03-31", "Apr 19", "Q2 2012 print (mid-July)"),
    ("Q2 2012", 2012, 2, "0001193125-12-307538", "2012-06-30", "Jul 19", "Q3 2012 print (mid-October)"),
    ("Q3 2012", 2012, 3, "0001193125-12-427251", "2012-09-29", "Oct 18", "Q4 2012 print (late January)"),
    ("Q4 2012", 2012, 4, "0001193125-13-019330", "2012-12-29", "Jan 22", "Q1 2013 print (mid-April)"),
    ("Q1 2013", 2013, 1, "0001193125-13-160817", "2013-03-30", "Apr 18", "Q2 2013 print (mid-July)"),
    ("Q2 2013", 2013, 2, "0001193125-13-294361", "2013-06-29", "Jul 18", "Q3 2013 print (mid-October)"),
    ("Q3 2013", 2013, 3, "0001193125-13-402500", "2013-09-28", "Oct 17", "Q4 2013 print (mid-January)"),
]
YEAR_AGO_Q = {"Q1": "Q1", "Q2": "Q2", "Q3": "Q3"}
PREL, PSID = {}, {}

NOTES = {  # charges, gains and basis changes as published (charges and gains stay in the signals, the MU and NVDA rule)
    "Q4 2009": [("q", "Intel and AMD announced a comprehensive agreement to end all outstanding legal disputes. Both companies obtained "
                      "patent rights under a new cross-license agreement, Intel agreed to abide by a set of fair business practice "
                      "provisions, and Intel paid AMD $1.25 billion."),
                ("t", " (the $1,242M legal settlement in the operating income, as published; GLOBALFOUNDRIES consolidated in the "
                      "quarter and the year, as published)")],
    "Q1 2010": [("q", "First quarter 2010 results reflect the deconsolidation of GLOBALFOUNDRIES"),
                ("t", " (as published: GLOBALFOUNDRIES under the equity method from the start of 2010, its $69M gross margin benefit "
                      "on deconsolidation in the gross margin and the $325M gain on it below the operating line; the year-ago quarter "
                      "with GLOBALFOUNDRIES consolidated, as the release shows it)")],
    "Q2 2010": [("t", "GLOBALFOUNDRIES under the equity method, its share of results below the operating line; the year-ago quarter "
                      "with GLOBALFOUNDRIES consolidated, as the release shows it")],
    "Q3 2010": [("t", "GLOBALFOUNDRIES under the equity method, its share of results below the operating line; the year-ago quarter "
                      "with GLOBALFOUNDRIES consolidated, as the release shows it")],
    "Q4 2010": [("t", "the $283M legal settlement gain (Samsung) in the operating income, as published; the year-ago quarter with "
                      "GLOBALFOUNDRIES consolidated and the $1,242M Intel settlement, as the release shows it")],
    "Q1 2011": [("t", "the $492M dilution gain in investee below the operating line, as published (the release's 'Equity income "
                      "(loss) and dilution gain in investee, net')")],
    "Q2 2011": None,
    "Q3 2011": None,
    "Q4 2011": [("t", "net restructuring charges of $98M in the operating income and the $209M impairment of the investment in "
                      "GLOBALFOUNDRIES in other income (expense), as published; the year-ago quarter with the $283M Samsung settlement")],
    "Q1 2012": [("q", "Gross margin was 2 percent due to the previously disclosed charge of $703 million for a limited waiver of "
                      "exclusivity for certain 28nm APU products from GF."),
                ("t", " (as published: the charge in cost of sales); SeaMicro from March 2012; 13 weeks against 14 a year earlier")],
    "Q2 2012": None,
    "Q3 2012": [("t", "the inventory write-down of approximately $100 million in the gross margin, as published")],
    "Q4 2012": [("t", "the $273M lower of cost or market charge related to the GLOBALFOUNDRIES take-or-pay obligation in cost of "
                      "sales and net restructuring charges of $90M in the operating loss, as published")],
    "Q1 2013": [("t", "restructuring and other special charges, net, of $47M in the operating loss, as published; the year-ago "
                      "quarter with the $703M limited waiver charge")],
    "Q2 2013": None,
    "Q3 2013": [("t", "restructuring and other special gains, net, of $22M in the operating income, as published; the year-ago "
                      "quarter with the inventory write-down")],
}


def stmt(p):
    return block(p, "CONSOLIDATED STATEMENTS OF OPERATIONS", ["BALANCE SHEETS", "COMPREHENSIVE INCOME"])


def bal(p):
    return block(p, "CONSOLIDATED BALANCE SHEETS", ["Total Liabilities and", "Total liabilities and"])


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
    rows["op"], op = first_label(p, ls, ["Operating income (loss)", "Operating income", "Operating loss"])
    rows["eps"], e, rows["shares"], sh, eps_basis = eps_rows(p, ls)
    bl = bal(p)
    rows["cash"], cash = row_in(p, bl, "Cash, cash equivalents and marketable securities")
    rows["inv"], inv = first_label(p, bl, ["Inventories", "Inventories, net"])
    rows["cur_debt"], cd = row_in(p, bl, "Current portion of long-term debt and capital lease obligations")
    rows["ltd"], ltd = row_in(p, bl, "Long-term debt and capital lease obligations, less current portion")
    if qn == 4:
        inv_prior = inv[-1]
        inv_src = {"source": sid, "row": rows["inv"]}
        inv_prior_txt = "the release's prior year-end column"
    else:
        yq = f"{qt[:2]} {fy - 1}"
        if yq not in PQ:
            a = TENQ[yq]
            YEAR_AGO_OK.add(a)
            PQ[yq] = source(a, "tenq", "10-Q*.rows.txt", f"AMD {yq} 10-Q",
                            f"the {yq} quarter-end inventories, the year-ago column of the {qt} print's inventory signal")
        qsid, pq = PQ[yq]
        ir, iv = first_label(pq, text(pq).split("\n"), ["Total inventories", "Inventories, net"])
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
        eps_q=e[0], eps_q_prior=e[2], diluted_shares_m=sh[0], cash_b=round(cash[0] / 1000, 3), ltd_b=round(ltd[0] / 1000, 3),
        debt_note=f"long-term debt and capital lease obligations ${ltd[0]:,.0f}M and their current portion ${cd[0]:,.0f}M",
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
    rs["op"], op = first_label(p, ls, ["Operating income (loss)", "Operating income", "Operating loss"])
    ptl = [l.split("|")[0].strip() for l in ls if "|" in l and "before" in l.split("|")[0] and "income taxes" in l.split("|")[0]]
    rs["pt"], pt = row_in(p, ls, ptl[0])
    eq = [l.split("|")[0].strip() for l in ls if "|" in l and ("Equity" in l.split("|")[0] or "Dilution gain" in l.split("|")[0])]
    eqv = [0.0] * 5
    if eq:
        rs["eq"], eqv = row_in(p, ls, eq[0])
        eqv = [x or 0.0 for x in eqv]
    rs["tax"], tx = first_label(p, ls, ["Provision (benefit) for income taxes", "Provision for income taxes"])
    er, e, sr, sh, _ = eps_rows(p, ls)
    return s, g, op, pt, eqv, tx, e, sh, rs


FY_TEXT = {}
# ── FY2009: excluded, a year distorted by a one-off benefit (the mirror of the AAPL FY2002 test) ──
P = PREL["Q4 2009"]
FY_TEXT[2009] = dict(
    excluded=True,
    note=("a year distorted by a one-off benefit (the mirror of the AAPL FY2002 test, the AVGO FY2018 and MU FY2011 rule): its $0.45 a "
          "diluted share from continuing operations ($307M) includes the Intel legal settlement, '" +
          quote(P, "Legal settlement (Intel) | 1,242 | — | — | 1,242 | —") + "' in operating income and $1,267M ($1.87 a share) in the "
          "release's net income reconciliation, so the year is a loss without it; no figure excluding only one-offs (the release's "
          "non-GAAP figures also remove the recurring amortization of acquired intangibles and the Foundry segment's results), "
          "excluded as the latest year and then a gap"),
    norm="FY09 from the Q4 2009 release: excluded, a year distorted by the Intel legal settlement (the mirror test)")
P = PREL["Q4 2010"]
FY_TEXT[2010] = dict(
    excluded=True,
    note=("a year distorted by one-off benefits (the mirror test): its $0.64 a diluted share ($471M) includes, as the Q4 2010 release "
          "lists them, '" + quote(P, "2010 consists of $69 million gross margin benefit related to the deconsolidation of "
                                     "GLOBALFOUNDRIES in Q1-10, a $325 million gain on the fair value assessment of our investment "
                                     "in GLOBALFOUNDRIES in Q1-10, and $462 million equity net income (loss) related to GLOBALFOUNDRIES.")
          + "', the $283M legal settlement ('" + quote(P, "Legal settlements | 283 | 0.39 | — | — | 1,267 | 1.60 | 283 | 0.39 | 1,267 | 1.87")
          + "', less its $47M income tax), a $24M gain on an investment sale, a $24M loss on debt redemption and a $4M restructuring "
          "reversal: $634M of net listed benefits against $(163)M without them, so the year is a loss without them; the $462M share of "
          "GLOBALFOUNDRIES' operating results is read as recurring (an equity investee's results, every quarter of 2010), and with it "
          "counted as a listed item the benefits ($172M) would be under the $299M without them; no figure excluding only one-offs, "
          "excluded as the latest year and then a gap"),
    norm="FY10 from the Q4 2010 release: excluded, a year distorted by the deconsolidation gain and the Samsung settlement (the mirror test)")
P = PREL["Q4 2011"]
FY_TEXT[2011] = dict(
    excluded=False,
    note=None,
    norm=("FY11 from the Q4 2011 release: GAAP $0.67 a diluted share from continuing operations, kept; its listed items ('" +
          quote(P, "Equity income (loss) and dilution gain in investee, net | — | — | — | — | 27 | 0.05 | 492 | 0.66 | (462) | (0.63)") +
          "', the $209M impairment of the investment in GLOBALFOUNDRIES, the $24M payment to it, the $5M legal settlement, a $6M loss on "
          "debt repurchase and $98M of net restructuring charges) net to $150M of benefits against $345M of continuing income "
          "without them, so neither the AAPL FY2002 test nor its mirror is met on every listed line summed (the CB FY2005, TMO FY2001 "
          "and NEM FY2018 rule; the $492M dilution gain alone would exceed the $3M without it)"))
P = PREL["Q4 2012"]
FY_TEXT[2012] = dict(
    excluded=True,
    note=("a loss: $(1.60) a diluted share (Q4 2012 release), no figure excluding only one-offs (the release's non-GAAP figures also "
          "remove the recurring amortization of acquired intangibles), excluded as the latest year and then a gap"),
    norm="FY12 from the Q4 2012 release: a loss, excluded")

for qt, p in Q4.items():
    fy = p["fy"]
    s, g, op, pt, eqv, tx, e, sh, rs = q4_year(qt)
    fy_rev = s[3]
    fy_rev0 = s[4]
    pt_fy = pt[3] + eqv[3]
    p["rows"].update({f"fy_{k}": v for k, v in rs.items()})
    t = FY_TEXT[fy]
    p["fy_actual"] = dict(
        fy=fy, fy_label=f"FY{fy % 100:02d}", eps_normalized=None if t["excluded"] else e[3],
        revenue_usd_b=round(fy_rev / 1000, 3), diluted_shares_m=sh[3],
        excluded_note=t["note"] if t["excluded"] else None,
        normalization_note=t["norm"],
        op_margin=r2(op[3] / fy_rev * 100),
        op_margin_note=f"FY{fy % 100:02d} operating income (loss) ${op[3]:,.0f}M / net revenue ${fy_rev:,.0f}M ({qt} release)",
        pretax_margin=r2(pt_fy / fy_rev * 100),
        pretax_margin_note=(f"FY{fy % 100:02d} income (loss) from continuing operations before income taxes ${pt_fy:,.0f}M"
                            + (" (with the investee line)" if eqv[3] else "") + f" / net revenue ${fy_rev:,.0f}M ({qt} release)"),
        gross_margin=r2(g[3] / fy_rev * 100), sales_growth=r1(pct(fy_rev0, fy_rev)),
        tax_rate=round(tx[3] / pt_fy, 4),
        tax_note=f"FY{fy % 100:02d} income tax provision (benefit) ${tx[3]:,.0f}M / pre-tax ${pt_fy:,.0f}M",
    )
    if not t["excluded"]:
        p["fy_actual"].pop("excluded_note")

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# GUIDES: the next quarter's revenue (the NVDA level rule: a dollar level, read against the year-ago quarter from its own release)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
PRQ = {p["quarter"]: p for p in PRINTS}
for p in BASE["prints"]:
    PRQ.setdefault(p["quarter"], p)
CFO = "For additional detail regarding AMD’s results and outlook please see the CFO commentary posted at quarterlyearnings.amd.com."
CFO2 = "For additional details regarding AMD’s results and outlook please see the CFO commentary posted at quarterlyearnings.amd.com."
WORDS = {  # quarter of the release -> (guided quarter, the outlook sentence: words, display only)
    "Q4 2009": ("Q1 2010", "AMD expects revenue to be down seasonally for the first quarter of 2010."),
    "Q1 2010": ("Q2 2010", "AMD expects revenue to be down seasonally for the second quarter of 2010."),
    "Q2 2010": ("Q3 2010", "AMD expects revenue to be up seasonally for the third quarter of 2010."),
    "Q4 2010": ("Q1 2011", "AMD expects first quarter of 2011 revenue to be flat to slightly down sequentially."),
    "Q1 2011": ("Q2 2011", "AMD expects revenue to be flat to slightly down sequentially for the second quarter of 2011."),
}
SEQ = {  # quarter of the release -> (guided quarter, the outlook sentence, sequential change range in %)
    "Q3 2010": ("Q4 2010", "AMD expects revenue to be approximately flat sequentially for the fourth quarter of 2010.", (0.0, 0.0)),
    "Q2 2011": ("Q3 2011", "AMD expects revenue to increase 10 percent, plus or minus 2 percent, sequentially for the third quarter of 2011.", (8.0, 12.0)),
    "Q3 2011": ("Q4 2011", "AMD expects revenue to increase 3 percent, plus or minus 2 percent, sequentially for the fourth quarter of 2011.", (1.0, 5.0)),
    "Q4 2011": ("Q1 2012", "AMD expects revenue to decrease eight percent, plus or minus three percent, sequentially for the first quarter of 2012.", (-11.0, -5.0)),
    "Q1 2012": ("Q2 2012", "AMD expects revenue to increase 3 percent, plus or minus 3 percent, sequentially for the second quarter of 2012.", (0.0, 6.0)),
    "Q2 2012": ("Q3 2012", "AMD expects revenue to decrease 1 percent, plus or minus 3 percent, sequentially for the third quarter of 2012.", (-4.0, 2.0)),
    "Q3 2012": ("Q4 2012", "For the fourth quarter of 2012, AMD expects revenue to decrease 9 percent, plus or minus 4 percent, sequentially.", (-13.0, -5.0)),
    "Q4 2012": ("Q1 2013", "AMD expects revenue to decrease 9 percent, plus or minus three percent, sequentially for the first quarter of 2013.", (-12.0, -6.0)),
    "Q1 2013": ("Q2 2013", "For the second quarter of 2013, AMD expects revenue to increase 2 percent, plus or minus 3 percent, sequentially.", (-1.0, 5.0)),
    "Q2 2013": ("Q3 2013", "For the third quarter of 2013, AMD expects revenue to increase 22 percent, plus or minus 3 percent, sequentially.", (19.0, 25.0)),
    "Q3 2013": ("Q4 2013", "For the fourth quarter of 2013, AMD expects revenue to increase 5 percent, plus or minus 3 percent, sequentially.", (2.0, 8.0)),
}


def year_ago(q):
    return f"{q[:2]} {int(q[-4:]) - 1}"


def level_guide(**g):
    lv = g["level_m"]
    g["yoy_pct"] = [r1(pct(g["prior_sales_m"], x)) for x in lv]
    return g


GUIDES = []
for qt, (nq, w) in WORDS.items():
    pr = PRQ[qt]
    GUIDES.append(dict(fy=int(nq[-4:]), published=pr["published"], source=pr["source"], doc=f"{qt} release", quarter=nq,
                       words=quote(PREL[qt], w)))
for qt, (nq, w, (lo, hi)) in SEQ.items():
    pr = PRQ[qt]
    p = PREL[qt]
    ya = PRQ[year_ago(nq)]
    base = pr["raw"]["sales_m"]
    has_cfo = norm(CFO) in norm(text(p)) or norm(CFO2) in norm(text(p))
    disp = ("'flat' read as 0% on the latest quarter's revenue (the SPGI and MMM 'flat is 0' rule, as for the Q3 2008 release's "
            "'roughly flat')" if lo == hi == 0 else
            "a stated sequential change plus or minus a stated amount, read as a range on the latest quarter's revenue (the MU "
            "plus-or-minus form)")
    if has_cfo:
        disp += ("; '" + quote(p, CFO if norm(CFO) in norm(text(p)) else CFO2) +
                 "' (a web page, not a filing: unused)")
    GUIDES.append(level_guide(fy=int(nq[-4:]), published=pr["published"], source=pr["source"], doc=f"{qt} release", quarter=nq,
                              seq_pct=[lo, hi], base_quarter=qt, base_sales_m=base,
                              level_m=[round(base * (1 + lo / 100), 2), round(base * (1 + hi / 100), 2)],
                              prior_label=ya["quarter"], prior_sales_m=ya["raw"]["sales_m"], prior_source=ya["source"],
                              quote=quote(p, w), display=disp))
# the 8-K of 2011-01-10: preliminary Q4 2010 revenue, an estimate for a quarter that had ended, read as its guide (the TMO rule)
sid_p1, P1 = source("0001193125-11-005156", "eightk", "EX-99.1*.rows.txt",
                    "AMD 8-K of 2011-01-10 (exhibit 99.1): 'AMD Announces Certain Preliminary Fourth Quarter 2010 Results'",
                    "the preliminary Q4 2010 revenue for the quarter just ended (read as its guide, the TMO rule)")
ya = PRQ["Q4 2009"]
GUIDES.append(level_guide(
    fy=2010, published=SOURCES[sid_p1]["published"], source=sid_p1, doc="8-K of 2011-01-10", quarter="Q4 2010",
    level_stated=True, level_m=[1650.0, 1650.0], prior_label="Q4 2009", prior_sales_m=ya["raw"]["sales_m"], prior_source=ya["source"],
    quote=quote(P1, "Fourth quarter revenue increased 2 percent sequentially to approximately $1.65 billion and gross margin was "
                    "approximately 45 percent."),
    display=("'" + quote(P1, "In addition, the company reaffirms its 2011 annual financial guidance as disclosed at its Financial "
                             "Analyst Day last November.") + "' (that guidance is in no filing: unused); the gross margin words "
                             "display only"),
    estimate_after_end=("an estimate for the quarter that ended on December 25, 2010, made before its print: read as that quarter's "
                        "guide (the TMO rule for an estimate of a quarter just ended)")))
# the 8-K of 2012-10-11: preliminary Q3 2012 revenue, the same rule
sid_p2, P2 = source("0001193125-12-421061", "eightk", "EX-99.1*.rows.txt",
                    "AMD 8-K of 2012-10-11 (exhibit 99.1): preliminary third quarter 2012 results",
                    "the preliminary Q3 2012 revenue for the quarter just ended (read as its guide, the TMO rule)")
ya, base = PRQ["Q3 2011"], PRQ["Q2 2012"]["raw"]["sales_m"]
GUIDES.append(level_guide(
    fy=2012, published=SOURCES[sid_p2]["published"], source=sid_p2, doc="8-K of 2012-10-11", quarter="Q3 2012",
    seq_pct=[-10.0, -10.0], base_quarter="Q2 2012", base_sales_m=base,
    level_m=[round(base * 0.9, 2), round(base * 0.9, 2)], prior_label="Q3 2011", prior_sales_m=ya["raw"]["sales_m"],
    prior_source=ya["source"],
    quote=quote(P2, "AMD (NYSE:AMD) today announced that revenue for the third quarter ended September 29, 2012 is expected to "
                    "decrease approximately 10 percent sequentially."),
    display=("'" + quote(P2, "The company previously forecasted third quarter 2012 revenue to decrease 1 percent, plus or minus 3 "
                             "percent, sequentially.") + "'; the gross margin and operating expense words display only"),
    estimate_after_end=("an estimate for the quarter that ended on September 29, 2012, made before its print: read as that quarter's "
                        "guide (the TMO rule for an estimate of a quarter just ended)")))
GUIDES.sort(key=lambda g: (g["published"], int(g["source"][3:])))

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
# HISTORY VINTAGES: the FY2009-FY2012 10-Ks (each year from the latest filing that reports it; FY2004 and the years a 10-K's
# five-year data no longer print are carried from the vintage before)
# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
TENK = {2009: "0001193125-10-035218", 2010: "0001193125-11-040392", 2011: "0001193125-12-075837", 2012: "0001193125-13-069422"}
DIV = {2009: "We have never paid any cash dividends on our common stock and have no present plans to do so.",
       2010: "Currently, we do not have any plans to pay dividends on our common stock.",
       2011: "Currently, we do not have any plans to pay dividends on our common stock.",
       2012: "Currently, we do not have any plans to pay dividends on our common stock."}
FIRST = {2009: "We are a global semiconductor company that designs and sells microprocessors, chipsets and graphics processors.",
         2010: "We are a global semiconductor company with facilities around the world.",
         2011: "We are a global semiconductor company with facilities around the world.",
         2012: "We are a global semiconductor company with facilities around the world."}
CYC = {y: "The semiconductor industry is highly cyclical and has experienced severe downturns that materially adversely affected, "
          "and may in the future materially adversely affect, our business." for y in (2009, 2010, 2011)}
CYC[2012] = ("The semiconductor industry is highly cyclical and has experienced severe downturns that have materially adversely "
             "affected, and may in the future materially adversely affect, our business.")
INTEL = "Intel Corporation’s dominance of the microprocessor market and its aggressive business practices may limit our ability to compete effectively."
NYSE = "Our common stock (symbol “AMD”) is listed on the New York Stock Exchange."
CLOUD_Q = {2011: "Examples of servers include web servers, e-mail servers, print servers and cloud computing servers.",
           2012: ("In October 2012, we announced that we will design 64-bit ARM® technology-based processors in addition to our x86 "
                  "processors for multiple markets, starting with cloud and data center servers.")}
BUSINESS = {
    2009: "x86 microprocessors, chipsets and embedded processors (Computing Solutions) and graphics (Graphics); GLOBALFOUNDRIES consolidated as the Foundry segment in 2009",
    2010: "x86 microprocessors, APUs, chipsets and embedded processors (Computing Solutions) and graphics (Graphics); GLOBALFOUNDRIES under the equity method",
    2011: "x86 microprocessors, APUs, chipsets and embedded processors (Computing Solutions) and graphics (Graphics); the GLOBALFOUNDRIES investment at cost",
    2012: "x86 microprocessors, APUs, chipsets and embedded processors and SeaMicro servers (Computing Solutions) and graphics and game console royalties (Graphics)",
}


def why(p, y):
    return (f"'{quote(p, FIRST[y])}' '{quote(p, INTEL)}' '{quote(p, CYC[y])}' The 10-K calls the semiconductor industry cyclical, not "
            "AMD's own business (the AVGO and MU reading: DURABLE, label only)")   # the theme clause is the builder's (live themes)


def fy_ends(ys):
    out = {}
    for y in ys:
        d = dt.date(y, 12, 31)
        out[str(y)] = (d - dt.timedelta((d.weekday() - 5) % 7)).isoformat()
    return out


VINTAGES = []
prev = BASE["history_vintages"][-1]
for y, acc in TENK.items():
    sid, p = source(acc, "tenk", "10-K*.rows.txt", f"AMD FY{y} 10-K",
                    f"the FY{y} history vintage (EPS, net revenue, diluted shares, margins, segments, cash flow, Items 1, 1A and 5)")
    six = block(p, "Five Years Ended", ["ITEM 7."])
    re_, e = row_in(p, six, "Continuing operations", 1)       # diluted, from continuing operations
    rr, rv = row_in(p, six, "Net revenue")
    rs_, sh = row_in(p, six, "Diluted", 0, after="Shares used in per share calculation")
    yrs = [str(y - k) for k in range(5)]
    assert len(e) == len(rv) == len(sh) == 5, (y, e, rv, sh)
    st = block(p, "Consolidated Statements of Operations", ["Consolidated Balance Sheets", "Consolidated Statements of Comprehensive"])
    rg, gmv = row_in(p, st, "Gross margin")
    ro, op = first_label(p, st, ["Operating income (loss)", "Operating income"])
    rt, tx = first_label(p, st, ["Provision (benefit) for income taxes", "Provision for income taxes"])
    segt = block(p, "The following table provides a summary of net revenue and operating income (loss) by segment",
                 ["Operating income (loss):"])
    ls_all = text(p).split("\n")
    i0 = next(k for k, l in enumerate(ls_all) if "The following table provides a summary of net revenue and operating income (loss) by segment" in l)
    rpt = ls_all[i0:i0 + 30]
    rpt_r, ptv = first_label(p, rpt, ["Income (loss) from continuing operations before income taxes",
                                      "Income from continuing operations before income taxes"])
    groups = []
    seg_rows = []
    for nm in ("Computing Solutions", "Graphics", "All Other"):
        sr, sv = row_in(p, segt, nm)
        seg_rows.append(sr)
        if sv[0] is None or sv[0] == 0:
            continue
        groups.append([nm, round(sv[0] / 1000, 3), r1(pct(sv[1], sv[0])) if sv[1] else None])
    rc, cfo = row_in(p, text(p).split("\n"), "Net cash provided by (used in) operating activities")
    rk, cap = row_in(p, text(p).split("\n"), "Purchases of property, plant and equipment")
    rcs, cash = row_in(p, text(p).split("\n"), "Total cash and cash equivalents and marketable securities")
    epsd = dict(zip(yrs, e))
    revd = dict(zip(yrs, rv))
    shd = dict(zip(yrs, sh))
    eps_norm = {k: v for k, v in prev["eps_normalized"].items() if k not in epsd}
    eps_src = {k: v for k, v in prev["eps_sources"].items() if k not in epsd}
    for k in ("2004", "2005", "2011"):
        if k in epsd and epsd[k] is not None and epsd[k] > 0 and not (k == "2011" and y < 2011):
            eps_norm[k], eps_src[k] = epsd[k], sid
    excl = {}
    for k, v in prev["eps_excluded"].items():
        excl[k] = v if k not in epsd else None
    for k, v in epsd.items():
        if k in ("2004", "2005", "2011"):
            continue
        assert k in ("2006", "2007", "2008", "2009", "2010", "2012"), k
        if k in ("2009", "2010"):
            why_x = ("a year distorted by the Intel legal settlement (the mirror test; the Q4 2009 release)" if k == "2009" else
                     "a year distorted by the GLOBALFOUNDRIES deconsolidation gain and the Samsung settlement (the mirror test; "
                     "the Q4 2010 release)")
            latest = int(k) == y
            excl[k] = (f"{eps_txt(v)} a diluted share from continuing operations (FY{y} 10-K), {why_x}, "
                       + ("excluded as the latest year" if latest else "a gap"))
        else:
            latest = int(k) == y
            excl[k] = (f"a loss: {eps_txt(v)} a diluted share from continuing operations (FY{y} 10-K), "
                       + ("no figure excluding only one-offs, excluded as the latest year" if latest else "a gap"))
    excl = {k: v for k, v in sorted(excl.items()) if v is not None}
    rev = {**{k: v for k, v in prev["revenue_usd_b"].items() if k not in revd}, **{k: round(v / 1000, 3) for k, v in revd.items()}}
    rev_src = {**{k: v for k, v in prev["revenue_sources"].items() if k not in revd}, **{k: sid for k in revd}}
    shs = {**{k: v for k, v in prev["diluted_shares_m"].items() if k not in shd}, **shd}
    shs_src = {**{k: v for k, v in prev["shares_sources"].items() if k not in shd}, **{k: sid for k in shd}}
    rev, rev_src = dict(sorted(rev.items())), dict(sorted(rev_src.items()))
    shs, shs_src = dict(sorted(shs.items())), dict(sorted(shs_src.items()))
    eps_norm, eps_src = dict(sorted(eps_norm.items())), dict(sorted(eps_src.items()))
    carried = sorted(set(eps_src) - {k for k, v in eps_src.items() if v == sid})
    cur_rev, prev_rev = revd[str(y)], revd[str(y - 1)]
    V = dict(prev)
    V.update(
        published=SOURCES[sid]["published"], sources=[sid], fy_label=f"FY{y % 100:02d}",
        why=why(p, y),
        eps_normalized=eps_norm, eps_sources=eps_src, eps_excluded=excl,
        revenue_usd_b=rev, revenue_sources=rev_src, diluted_shares_m=shs, shares_sources=shs_src,
        fiscal_year_ends=fy_ends([y - 2, y - 1, y]),
        normalization=("GAAP diluted EPS from continuing operations, each year from the latest filing that reports it: "
                       + ", ".join(f"FY{k[2:]} " + ("the FY" + str(y) + " 10-K" if eps_src[k] == sid else "carried from "
                                                   + SOURCES.get(eps_src[k], BASE['sources'].get(eps_src[k], {})).get('title', eps_src[k]))
                                   for k in eps_norm)
                       + "; FY2004 and FY2005's listed items small fractions of their income, as before"
                       + ("; FY2011 kept: its listed items net to $150M of benefits against $345M of continuing income without them "
                          "(neither test met, every listed line summed)" if "2011" in eps_norm else "")),
        prev_fy_op_margin=r2(op[0] / cur_rev * 100),
        prev_fy_op_margin_note=f"FY{y % 100:02d} operating income (loss) ${op[0]:,.0f}M / net revenue ${cur_rev:,.0f}M (FY{y} 10-K)",
        prev_fy_pretax_margin=r2(ptv[0] / cur_rev * 100),
        prev_fy_pretax_margin_note=(f"FY{y % 100:02d} income (loss) from continuing operations before income taxes ${ptv[0]:,.0f}M / "
                                    f"net revenue ${cur_rev:,.0f}M (FY{y} 10-K, the segment table)"),
        prev_fy_gross_margin=r2(gmv[0] / cur_rev * 100), prev_fy_sales_growth=r1(pct(prev_rev, cur_rev)),
        tax_rate=round(tx[0] / ptv[0], 4),
        tax_note=f"FY{y % 100:02d} income tax provision (benefit) ${tx[0]:,.0f}M / pre-tax ${ptv[0]:,.0f}M (FY{y} 10-K)",
        fcf_b=round((cfo[0] + cap[0]) / 1000, 3), fcf_label=f"FY{y % 100:02d}",
        fcf_note=(f"net cash provided by (used in) operating activities ${cfo[0]:,.0f}M less purchases of property, plant and "
                  f"equipment ${-cap[0]:,.0f}M"),
        cash_b=round(cash[0] / 1000, 3), dividend_annual=0.0,
        dividend_note=f"none: '{quote(p, DIV[y])}' (FY{y} 10-K)",
        cash_return_text=f"no dividend ('{DIV[y]}', FY{y} 10-K) and no repurchase program",
        business_line=BUSINESS[y],
        groups=groups,
        groups_basis=(f"FY{y % 100:02d} segment net revenue (FY{y} 10-K)"
                      + ("; the Foundry segment's $1,101M and its equal intersegment elimination net to zero" if y == 2009 else "")),
        exchange_quote=quote(p, NYSE),
        rows=dict(eps=re_, sales=rr, shares=rs_, oi=ro, pt=rpt_r, gm=rg, tax=rt, cfo=rc, capex=rk, cash=rcs, segments=seg_rows),
    )
    for k in ("cloud_quote", "cloud_doc"):
        V.pop(k, None)
    if y in CLOUD_Q:
        V["cloud_quote"], V["cloud_doc"] = quote(p, CLOUD_Q[y]), f"FY{y} 10-K"
    VINTAGES.append(V)
    prev = V

# ── other filings read (dated; display only, no model input) ──
sid_gf, P_GF = source("0001193125-10-079621", "eightk", "8-K*.rows.txt",
                      "AMD 8-K of 2010-04-08 (Item 8.01): the GLOBALFOUNDRIES deconsolidation gain",
                      "the approximately $325 million deconsolidation gain the Q1 2010 print includes (adds nothing)")
quote(P_GF, "Based on this analysis, in the fiscal quarter ended March 27, 2010, the Company will recognize a non-cash, one-time gain "
            "related to the deconsolidation of approximately $325 million in the Other income (expense), net line on its "
            "Consolidated Statement of Operations.")

# ── assemble: every earlier fact unchanged, appended in publication order ──
F = copy.deepcopy(BASE)
F["_doc_2008_2009"] = F.pop("_doc")
F["_doc_2010_2013"] = (
    "2010-2013 appended by retro/generators/amd/gen_amd_1013.py from the filings accepted 2010-01-01 to 2013-12-31 (a full-data "
    "batch: www.sec.gov and data.sec.gov served a generic client name on 2026-12-02); every earlier fact unchanged (asserted). "
    "Vintages: the FY2009-FY2012 10-Ks, each year from the latest filing that reports it, the years their five-year data no longer "
    "print carried. Prints: the Q4 2009 to Q3 2013 releases, every one after the close; the year-ago quarters' inventories from "
    "their 10-Qs. FY2009 and FY2010 are excluded as distorted by one-off benefits (the mirror test), FY2012 as a loss; FY2011 is "
    "kept. Guides: the next quarter's revenue, in words to the Q1 2011 release, then a sequential change plus or minus a stated "
    "amount; the preliminary-results 8-Ks of 2011-01-10 and 2012-10-11 are estimates for quarters just ended.")
F["sources"].update(SOURCES)
F["sources"] = dict(sorted(F["sources"].items(), key=lambda kv: int(kv[0][3:])))
F["history_vintages"] += VINTAGES
F["prints"] += PRINTS
F["guides"] += GUIDES
for k in ("rule_t", "events", "company_names", "splits", "listings", "dividends", "price_basis", "ticker", "fiscal_calendar"):
    assert F[k] == BASE0[k], k
for k in ("history_vintages", "prints", "guides"):
    assert F[k][:len(BASE0[k])] == BASE0[k], k
    assert all(x["published"] >= "2010-01-01" for x in F[k][len(BASE0[k]):]), k
    assert [x["published"] for x in F[k]] == sorted(x["published"] for x in F[k]), (k, "publication order")
assert all(F["sources"][k] == v for k, v in BASE0["sources"].items())
assert all(s["published"] <= CUT for k, s in SOURCES.items())
order = ["_doc_2008_2009", "_doc_2010_2013"] + [k for k in BASE0 if k != "_doc"]
F = {k: F[k] for k in order}

out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(D, "checklist_amd_1013.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        same = fh.read() == out
    print("AMD.json reproduced byte for byte" if same else "AMD.json DIFFERS from the generator's output")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
print(f"wrote {OUT}: +{len(SOURCES)} sources, +{len(VINTAGES)} vintages, +{len(PRINTS)} prints, +{len(GUIDES)} guides; "
      f"{sum(len(v) for v in CHECKLIST.values())} quoted strings -> {os.path.join(D, 'checklist_amd_1013.json')}")
for pr in PRINTS:
    print(pr["quarter"], pr["published"], pr["sales_pct"], pr["gross_margin_bp"], pr["opex_gap_pp"], pr["inventory_gap_pp"],
          pr["op_margin_bp"], pr["eps_q"], pr["diluted_shares_m"], pr.get("fy_actual", {}).get("eps_normalized"))
for v in VINTAGES:
    print(v["fy_label"], v["published"], v["eps_normalized"], list(v["eps_excluded"]), v["revenue_usd_b"], v["diluted_shares_m"],
          v["prev_fy_op_margin"], v["tax_rate"], v["groups"])
for g in GUIDES:
    print(g["published"], g["doc"], g["quarter"], g.get("yoy_pct"), g.get("words", "")[:50])
