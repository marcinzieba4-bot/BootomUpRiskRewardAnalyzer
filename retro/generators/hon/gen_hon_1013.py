#!/usr/bin/env python3
"""Extend retro/facts/HON.json with 2010-2013 (filings accepted 2009-12-01 to 2013-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_hon.py: each raw figure is read from its own labelled row of a named table (the row text is kept in
the fact and written to the verbatim checklist), every rate, margin and change is computed, and every quoted sentence is asserted
present in its own filing word for word. Only filings accepted on or before 2013-12-31 are read. The downloads (keep them outside the
repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 773840 <dir>
    python3 retro/tools/edgar.py fetch 773840 <dir> --from 2009-12-01 --to 2013-12-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q

    python3 -I retro/generators/hon/gen_hon_1013.py --filings <dir> [--facts-in <2008-2009 sheet>] [--out retro/facts/HON.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_hon_1013.json

--facts-in is the 2008-2009 sheet gen_hon.py writes (default: retro/facts/HON.json, which must then hold 2008-2009 only).
What the batch reads and decides is in retro/README.md, "HON 2010-2013".
"""
import argparse
import copy
import datetime as dt
import glob
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True)
_ap.add_argument("--facts-in")
_ap.add_argument("--out")
_ap.add_argument("--checklist")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT = "2010-01-01", "2013-12-31"
CIK = 773840
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("HON")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "HON.json"), encoding="utf-8"))
assert all(s["published"] <= "2009-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2009 sheet"
f = copy.deepcopy(old)
CHECK = {}
TEXT = {}
norm = lambda s: re.sub(r"\s+", " ", s).strip()


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def lines(p):
    if p not in TEXT:
        TEXT[p] = open(p, encoding="utf-8", errors="replace").read().splitlines()
    return TEXT[p]


def joined(p):
    return norm(" ".join(lines(p)))


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    assert norm(s) in joined(p), (os.path.basename(p), s[:120])
    CHECK.setdefault(p, []).append(s)
    return norm(s)


def num(t):
    t = t.replace(",", "").replace("$", "").replace("~", "").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


NUMCELL = re.compile(r"^\(?-?(?=[\d.])(\d[\d,]*)?(\.\d+)?\)?$|^[—–-]$")


def row(p, label, anchor=None, after=None, n=None):
    """The first row whose label matches `label` (a regex on the first cell), at or after the first line matching `anchor` (and then
    `after`), whose other cells are numbers; returns (numbers, the row's text). The row goes to the checklist."""
    ls = lines(p)
    i = 0
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(ls)) if re.search(a, ls[k]))
    for k in range(i, len(ls)):
        cells = [c.strip() for c in ls[k].split("|")]
        cells = cells[:1] + [c for c in cells[1:] if c not in ("~$", "~", "$", "~ $")]   # '~$ | 2.98': approximately, as printed
        if re.fullmatch(label, cells[0]) and len(cells) > 1 and all(NUMCELL.match(c) for c in cells[1:] if c):
            vals = [num(c) for c in cells[1:] if c]
            if n is None or len(vals) == n:
                CHECK.setdefault(p, []).append(ls[k])
                return vals, ls[k]
    raise AssertionError((os.path.basename(p), label, anchor, after))


def pub(acc):
    """The date a filing counts from: EDGAR's UTC acceptance time in ET; at or after 16:00, the next trading day."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    elif (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    assert START <= day <= CUT, (acc, day)
    return day, when


def src(sid, acc, title, supports):
    day, when = pub(acc)
    assert sid not in f["sources"], sid
    f["sources"][sid] = {"published": day, "filed": when, "title": title,
                         "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


g1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)
mg = lambda x, s: round(x / s * 100 + 0.0, 2)
fm = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"
fe = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"

# ── the filings ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────
K09, K10, K11, K12 = "0000930413-10-000784", "0000930413-11-000961", "0000930413-12-000976", "0000930413-13-000907"
PENSION = "0000930413-10-005660"                                  # the 8-K of 2010-11-16: mark-to-market pension accounting
D = {"F2009": path(K09, "10-K__*.rows.txt"), "F2010": path(K10, "10-K__*.rows.txt"), "F2011": path(K11, "10-K__*.rows.txt"),
     "F2012": path(K12, "10-K__*.rows.txt"), "P8K": path(PENSION, "EX-99.1__*.rows.txt")}
F2009 = src("HN24", K09, "Honeywell International FY2009 10-K", "history vintage FY2009 (the pension accounting then in use); the 'why'")
F2010 = src("HN25", K10, "Honeywell International FY2010 10-K", "history vintage FY2010: 2006-2010 restated for the mark-to-market "
            "pension accounting (Item 6, Note 1); FY2008 at $1.08 with the $3,290M pension mark-to-market adjustment; the 'why'")
F2011 = src("HN26", K11, "Honeywell International FY2011 10-K", "history vintage FY2011: 2007-2011 from continuing operations (the "
            "Consumer Products Group in discontinued operations); the 'why'")
F2012 = src("HN27", K12, "Honeywell International FY2012 10-K", "history vintage FY2012; the 'why'")
P8K = src("HN28", PENSION, "Honeywell 8-K (Item 2.02): change in pension accounting (exhibit 99.1)",
          "the mark-to-market pension accounting, applied retrospectively: revised reported EPS for 2008 ($1.08) and 2009 ($2.05), "
          "2008's $3,290M and 2009's $741M fourth-quarter MTM adjustments; the revised 2010 guide (~$1.86 with the anticipated MTM "
          "adjustment, ~$2.98 without it)")
SID = {"F2009": F2009, "F2010": F2010, "F2011": F2011, "F2012": F2012}
for _k in ("F2009", "F2010", "F2011", "F2012"):         # the builder's CLOUD reading says no 10-K of the range uses the word cloud
    assert "cloud" not in joined(D[_k]).lower(), _k

# ── the pension accounting change (8-K of 2010-11-16) and its retrospective restatement ─────────────────────────────────────────
p8 = D["P8K"]
Q_MTM = quote(p8, "The change in accounting will be applied retrospectively to prior periods (see attached exhibits).")
Q_MTM_REC = quote(p8, "2) any mark-to-market gains and losses recognized annually, in the fourth quarter of each year, consisting of "
                      "amounts outside the corridor driven by changes in discount rates and/or the difference between actual and "
                      "assumed returns on plan assets.")
Q_MTM_GUIDE = quote(p8, "Earnings Guidance Will Exclude Any Potential MTM Adjustment")
rev_eps, t_rev_eps = row(p8, r"Revised Guidance / Reported", r"^EPS \| 2010E \| 2009 \| 2008$")
assert rev_eps == [1.86, 2.05, 1.08], rev_eps
mtm_8k, t_mtm_8k = row(p8, r"4Q MTM Adjustment", r"^MTM Accounting$", n=3)
assert mtm_8k == [-3290, -741, -1411], mtm_8k
pti_8k, t_pti_8k = row(p8, r"Income from Continuing Operations Before Taxes", r"^MTM Accounting$", n=3)
tax_8k, t_tax_8k = row(p8, r"Tax \(Expense\)/Benefit", r"^MTM Accounting$", n=3)
ni_8k, t_ni_8k = row(p8, r"Net Income Attributable to Honeywell", r"^MTM Accounting$", n=3)
assert pti_8k == [600, 2049, 1866] and ni_8k == [806, 1548, 1453], (pti_8k, ni_8k)
g10x, t_g10x = row(p8, r"Earnings per share of common stock - assuming dilution, excluding mark-to-market pension adjustment",
                   r"^Reconciliation of Earnings per share to Earnings per share, excluding the mark-to-market")
assert g10x == [0.85, 2.98], g10x

# the FY2010 10-K's Note 1 (2008 and 2009 as previously reported, revised and the effect of the change) and its reconciliation
k10 = D["F2010"]
N1 = r"^This change has been reported through retrospective application of the new policy to all periods presented"
r08 = row(k10, r"Earnings per share of common stock-assuming dilution", N1, r"^Year Ended December 31, 2008$", n=3)
r09 = row(k10, r"Earnings per share of common stock-assuming dilution", N1, r"^Year Ended December 31, 2009$", n=3)
assert r08[0] == [3.76, 1.08, -2.68] and r09[0] == [2.85, 2.05, -0.80], (r08, r09)
ni08 = row(k10, r"Net income attributable to Honeywell", N1, r"^Year Ended December 31, 2008$", n=3)
assert ni08[0] == [2792, 806, -1986], ni08
mtm10k, t_mtm10k = row(k10, r"Pension mark to market adjustment\(2\)\(3\)", r"(?i)^A reconciliation of segment profit to", n=3)
assert mtm10k == [-471, -741, -3290], mtm10k
FY08_EXCL = ("distorted by the pension mark-to-market adjustment (the AAPL FY2002 test of method r2): Honeywell's mark-to-"
             "market pension accounting, applied retrospectively ('" + Q_MTM + "', the 8-K of 2010-11-16), puts a $3,290M fourth-quarter "
             "MTM adjustment into 2008 ('" + t_mtm_8k + "'), larger than the year's $806M net income attributable to Honeywell ('"
             + t_ni_8k + "'; GAAP $1.08 a diluted share, '" + t_rev_eps + "'), and no filing publishes 2008's EPS excluding only it on "
             "the new basis (the FY2009 10-K's $3.76 is the earlier pension accounting, not a figure without the adjustment: the CAT "
             "2014-2017 rule); the MTM adjustment is read as a one-off, as the company's own measure and guides exclude it (the CAT "
             "rule); a distorted year that is not the latest takes the years before it (method r2: the P/E window starts after it; "
             "the MU and OKE rule), so from 2010-11-16 the history and the P/E window start with FY2009")

# ── history vintages ─────────────────────────────────────────────────────────────────────────────────────────────────────────────
I6 = r"^Item 6\.( \|)? Selected Financial Data$"
SEGNOTE = r"^Note \d+\s*[—.-]+\s*Segment Financial Data"
RECON = r"(?i)^A reconciliation of segment profit to"
STMT = r"(?i)^Consolidated Statement of Operations$"
CFS = r"(?i)^Consolidated Statement of Cash Flows$"
QNOTE = r"^Note \d+\s*[—.-]+\s*Unaudited Quarterly Financial Information"
EPSNOTE = r"^Note \d+\s*[—.-]+\s*Earnings (\(Loss\) )?Per Share"


def stmt(fk, label, n=3):
    return row(D[fk], label, STMT, n=n)


def seg_sales(fk):
    """Each segment's net sales, the last two years, from the segment note: a plain row (FY2009 10-K) or the segment's 'Total' row
    under its product and service lines (FY2010 10-K on)."""
    p, ls = D[fk], lines(D[fk])
    i0 = next(k for k in range(len(ls)) if re.search(SEGNOTE, ls[k]))
    out = []
    for lab in ("Aerospace", "Automation and Control Solutions", "Specialty Materials|Performance Materials and Technologies",
                "Transportation Systems"):
        k = next(k for k in range(i0, len(ls)) if re.fullmatch(lab, ls[k].split("|")[0].strip()))
        name = ls[k].split("|")[0].strip()
        cells = [c.strip() for c in ls[k].split("|")]
        if len(cells) == 1:                                             # the label alone: its 'Total' row follows
            k = next(j for j in range(k + 1, k + 6) if ls[j].startswith("Total |"))
            cells = [c.strip() for c in ls[k].split("|")]
        v = [num(c) for c in cells[1:] if c]
        assert len(v) == 3, (fk, lab, ls[k])
        CHECK.setdefault(p, []).append(ls[k])
        out.append([name, round(v[0] / 1000, 3), round((v[0] / v[1] - 1) * 100 + 0.0, 1)])
    return out


def seg_profit(fk):
    p, ls = D[fk], lines(D[fk])
    i0 = next(k for k in range(len(ls)) if re.search(RECON, ls[k]))
    v, t = row(p, r"Segment [Pp]rofit", RECON, n=3)
    return v


def eps_note_shares(fk):
    v, t = row(D[fk], r"Total (weighted )?average (number of common |diluted )?shares( outstanding)?", EPSNOTE, r"^Assuming Dilution", n=3)
    return [x / 1e6 if x > 1e5 else x for x in v]


def item6(fk, cont):
    """Item 6: net sales and diluted EPS (from continuing operations where the table splits it), five years."""
    rv, tr = row(D[fk], r"Net sales", I6, n=5)
    if cont:
        ep, te = row(D[fk], r"Income from continuing operations", I6, r"^Assuming dilution:?$", n=5)
    else:
        ep, te = row(D[fk], r"Assuming dilution", I6, n=5)
    return ep, rv


def why(fk, pct, y):
    lead = quote(D[fk], "Honeywell International Inc. (Honeywell) is a diversified technology and manufacturing company, serving "
                        "customers worldwide with aerospace products and services, control, sensing and security technologies for "
                        "buildings, homes and industry, turbochargers, automotive products, specialty chemicals, electronic and advanced "
                        "materials, process technology for refining and petrochemicals, and energy efficient products and solutions for "
                        "homes, business and transportation.")
    cyc = quote(D[fk], f"The operating results of our Aerospace segment, which generated {pct} percent of our consolidated revenues in "
                       f"{y}, are directly tied to cyclical industry and economic conditions")
    return (f"'{lead}' '{cyc}' (the FY{y} 10-K's own words: the Aerospace segment's results are 'directly tied to cyclical industry "
            "and economic conditions', so CYCLICAL, the CAT, CB and NEM rule; the kind changes the class label only)")


def divq(fk, y):
    v, t = row(D[fk], r"Dividends paid( per share)?", QNOTE, n=10 if fk == "F2009" else 5)
    q = v[3]
    return q, (f"${q:g} a quarter (FY{y} 10-K, quarterly financial information, 'Dividends paid' each quarter of {y}: '{t}'; a rate "
               "counts from the first filing that states it)")


def vintage(fk, fy, eps, eps_src, rev, rev_src, sh, sh_src, normalization, first_excl, window_start, pct):
    rv = stmt(fk, r"Net sales")[0]
    sp = seg_profit(fk)
    pti = stmt(fk, r"Income (from continuing operations )?before taxes")[0]
    tax = stmt(fk, r"Tax expense( \(benefit\))?")[0]
    cfo = row(D[fk], r"Net cash provided by operating activities", CFS, n=3)[0]
    cx = row(D[fk], r"Expenditures for property, plant and equipment", CFS, n=3)[0]
    rp = row(D[fk], r"Repurchases of common stock", CFS, n=3)[0]
    dq, dnote = divq(fk, fy)
    m = lambda a, b: round(a / b * 100 + 0.0, 2)
    v = {
        "published": f["sources"][SID[fk]]["published"],
        "sources": sorted({SID[fk]} | set(eps_src.values()) | set(rev_src.values()) | set(sh_src.values()), key=lambda s: -int(s[2:])),
        "company": "Honeywell International Inc.", "exchange": "NYSE", "symbol": "HON",
        "business_line": "aerospace; automation and control solutions; specialty materials; transportation systems"
        if fy < 2011 else "aerospace; automation and control solutions; performance materials and technologies; transportation systems",
        "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {str(y): f"{y}-12-31" for y in eps},
        "eps_normalized": {str(y): v for y, v in sorted(eps.items())}, "eps_sources": {str(y): s for y, s in sorted(eps_src.items())},
        "eps_excluded": {}, "eps_first_excluded": first_excl,
        "revenue_usd_b": {str(y): round(v / 1000, 6) for y, v in sorted(rev.items())},
        "revenue_sources": {str(y): s for y, s in sorted(rev_src.items())},
        "diluted_shares_m": {str(y): round(v, 3) for y, v in sorted(sh.items())},
        "shares_sources": {str(y): s for y, s in sorted(sh_src.items())},
        "shares_note": "diluted average shares, millions (each 10-K's earnings per share note, total average shares assuming dilution)",
        "normalization": normalization, "pe_window_start": window_start,
        "prev_fy_op_margin": m(sp[0], rv[0]),
        "prev_fy_op_margin_note": (f"FY{fy % 100:02d} total segment profit ${sp[0]:,.0f}M / net sales ${rv[0]:,.0f}M (FY{fy} 10-K), the "
                                   "segment margin, Honeywell's own measure"),
        "check_pretax_margin": m(pti[0], rv[0]),
        "check_pretax_note": f"FY{fy % 100:02d} income from continuing operations before taxes ${pti[0]:,.0f}M / net sales ${rv[0]:,.0f}M (FY{fy} 10-K)",
        "tax_rate": round(tax[0] / pti[0], 4),
        "tax_note": f"FY{fy % 100:02d} tax expense ${tax[0]:,.0f}M / income from continuing operations before taxes ${pti[0]:,.0f}M (FY{fy} 10-K)",
        "prev_fy_sales_growth": round((rv[0] / rv[1] - 1) * 100 + 0.0, 1),
        "dividend_annual": round(dq * 4, 4), "dividend_note": dnote,
        "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((cfo[0] + cx[0]) / 1000, 3),
        "fcf_note": f"net cash provided by operating activities ${cfo[0]:,.0f}M less expenditures for property, plant and equipment ${-cx[0]:,.0f}M (FY{fy} 10-K)",
        "cash_return_text": f"repurchases of common stock ${-rp[0]:,.0f}M in {fy} (FY{fy} 10-K's statement of cash flows)",
        "groups": seg_sales(fk), "groups_basis": f"FY{fy % 100:02d} segment net sales (FY{fy} 10-K segment note)",
        "margin_signal_name": "Pre-tax margin change",
        "kind": "CYCLICAL", "kind_text": "A diversified industrial whose Aerospace segment is tied to cyclical conditions",
        "why": why(fk, pct, fy),
    }
    return v


OLDV = old["history_vintages"]
FIRST = dict(OLDV[-1]["eps_first_excluded"])                       # 2002 and 2001, as the 2008-2009 sheet states them
V = []

# FY2009 10-K (the pension accounting then in use): EPS 2005-2009 from Item 6, 2003-2004 from the FY2008 vintage (its sources)
e09, r09i = item6("F2009", False)
assert e09 == [2.85, 3.76, 3.16, 2.51, 1.84], e09
sh09 = eps_note_shares("F2009")
p08 = OLDV[-1]
CHG09 = row(D["F2009"], r"Total net repositioning and other charges", r"(?i)^Note \d+\s*[—.-]+\s*Repositioning and Other Charges", n=3)[0]
assert CHG09 == [478, 1012, 543], CHG09
inc09 = row(D["F2009"], r"Income from continuing operations", I6, n=5) if False else None
V.append(vintage(
    "F2009", 2009,
    {2003: p08["eps_normalized"]["2003"], 2004: p08["eps_normalized"]["2004"], 2005: e09[4], 2006: e09[3], 2007: e09[2], 2008: e09[1],
     2009: e09[0]},
    {2003: p08["eps_sources"]["2003"], 2004: p08["eps_sources"]["2004"], **{y: F2009 for y in range(2005, 2010)}},
    {2003: p08["revenue_usd_b"]["2003"] * 1000, 2004: p08["revenue_usd_b"]["2004"] * 1000, 2005: r09i[4], 2006: r09i[3], 2007: r09i[2],
     2008: r09i[1], 2009: r09i[0]},
    {2003: p08["revenue_sources"]["2003"], 2004: p08["revenue_sources"]["2004"], **{y: F2009 for y in range(2005, 2010)}},
    {**{int(y): v for y, v in p08["diluted_shares_m"].items() if int(y) < 2007}, 2007: sh09[2], 2008: sh09[1], 2009: sh09[0]},
    {**{int(y): s for y, s in p08["shares_sources"].items() if int(y) < 2007}, 2007: F2009, 2008: F2009, 2009: F2009},
    ("diluted EPS from continuing operations, each year from the latest filing that reports it, GAAP: no year from 2003 has listed "
     "one-off items near its income (the FY2009 10-K's total net repositioning and other charges, pre-tax, are $543M, $1,012M and $478M "
     "in 2007-2009, against income from continuing operations of $2,153M to $2,792M; 2008's charges are offset by the $623M pre-tax gain "
     "on the Consumables Solutions sale), and Honeywell publishes no annual EPS excluding them"),
    FIRST, "2003-01-01", 35))
assert V[0]["diluted_shares_m"]["2006"] == p08["diluted_shares_m"]["2006"]

# the 8-K of 2010-11-16: a vintage of its own (the MSFT recast rule): it republishes 2008 and 2009 on the new pension accounting;
# 2008 is distorted and takes the years before it, so the history is FY2009 alone (the bounds rule); revenue and shares follow it
v = copy.deepcopy(V[0])
v.update({
    "published": f["sources"][P8K]["published"], "sources": [P8K, F2009],
    "eps_normalized": {"2009": rev_eps[1]}, "eps_sources": {"2009": P8K},
    "eps_first_excluded": {"2008": FY08_EXCL, **FIRST},
    "revenue_usd_b": {"2009": V[0]["revenue_usd_b"]["2009"]}, "revenue_sources": {"2009": F2009},
    "diluted_shares_m": {"2009": V[0]["diluted_shares_m"]["2009"]}, "shares_sources": {"2009": F2009},
    "fiscal_year_ends": {"2009": "2009-12-31"},
    "normalization": ("FY09 $2.05, GAAP diluted EPS on the mark-to-market pension accounting, as the 8-K of 2010-11-16 republishes it "
                      f"('{t_rev_eps}'; $2.85 on the earlier accounting): its $741M MTM adjustment is under its $1,548M net income, so the "
                      "year is not distorted, and no filing yet publishes 2009 excluding only it; the 8-K restates EPS only, so net sales, "
                      "shares, the segment margin and the cash flow stay the FY2009 10-K's"),
    "pe_window_start": "2009-01-01",
    "check_pretax_margin": round(pti_8k[1] / (V[0]["revenue_usd_b"]["2009"] * 1000) * 100 + 0.0, 2),
    "check_pretax_note": (f"FY09 income from continuing operations before taxes ${pti_8k[1]:,.0f}M on the mark-to-market accounting "
                          f"(8-K of 2010-11-16, '{t_pti_8k}') / net sales ${V[0]['revenue_usd_b']['2009'] * 1000:,.0f}M (FY2009 10-K)"),
    "tax_rate": round(-tax_8k[1] / pti_8k[1], 4),
    "tax_note": f"FY09 tax expense ${-tax_8k[1]:,.0f}M / income before taxes ${pti_8k[1]:,.0f}M on the mark-to-market accounting (8-K of 2010-11-16)",
})
V.append(v)

# the company's EPS excluding the pension MTM adjustment, from the Q4 releases (read below): 2009 $2.69 and 2010 $3.00 (Q4 2010),
# 2011 $4.05 (Q4 2011), 2012 $4.48 (Q4 2012); each stays in every later vintage (the UNH FY2007-FY2008 and CAT 2013 rule)
CO = {}                                                              # year -> (eps, source, row text)


def norm_text(fy, gaap):
    """The vintage's normalization note: only the years it holds."""
    bits = "; ".join(f"FY{y % 100:02d} ${CO[y][0]:.2f} (GAAP {fe(gaap[y])}, {CO[y][1]})" for y in sorted(CO) if y <= fy)
    return ("from 2009, the company's diluted EPS excluding the pension mark-to-market adjustment, from the Q4 release that first prints "
            "each year, in every later vintage (the CAT 2014-2017 rule: the adjustment is a one-off, as the company's own measure and "
            "guides exclude it; the ACN rule), on the company's basis, net income attributable to Honeywell: " + bits)


# ── the quarterly prints: the earnings releases (8-K exhibit 99), each figure against the year-ago quarter as the release shows it ──
NEXT = {1: "Q2 print (late July)", 2: "Q3 print (late October)", 3: "Q4 and full-year print (late January)", 4: "Q1 print (late April)"}
RST = r"Consolidated Statement of Operations"
SEG = r"^(Honeywell International Inc\. )?Segment Data"
PR = []


def prt(sid, acc, quarter, fy, q, release):
    p = path(acc, "EX-99*.rows.txt")
    day, when = pub(acc)
    f["sources"][sid] = {"published": day, "filed": when, "title": f"Honeywell {quarter} results (8-K exhibit 99)",
                         "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt",
                         "supports": f"{quarter}: net sales, the Aerospace and Automation and Control Solutions segments' net sales, "
                                     "total segment profit, income before taxes, diluted EPS and diluted shares, against the year-ago "
                                     "quarter; the outlook"}
    rv, t_rv = row(p, r"Net sales", RST)
    pti, t_pt = row(p, r"Income (\(loss\) )?(from continuing operations )?before taxes", RST)
    ep, t_e = row(p, r"Earnings per share of common stock - assuming dilution( \(B\))?|Income (\(loss\) )?from continuing operations",
                  RST, r"Earnings per share of common stock - assuming dilution")
    sh, t_s = row(p, r"(Weighted average number of shares outstanding ?- )?assuming dilution", RST,
                  r"^Weighted average number of shares outstanding ?-")
    ae, t_a = row(p, r"Aerospace", SEG)
    ac, t_c = row(p, r"Automation and Control Solutions", SEG)
    sp, t_p = row(p, r"Total [Ss]egment [Pp]rofit", SEG)
    tot, t_t = row(p, r"Total", SEG)
    assert tot[:2] == rv[:2], (quarter, "segment total against net sales")
    cash, t_k = row(p, r"Cash and cash equivalents", r"Consolidated Balance Sheet")
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": release, "release_time": when,
         "raw": {"rev_m": rv[0], "rev_prior_m": rv[1], "aero_m": ae[0], "aero_prior_m": ae[1], "acs_m": ac[0], "acs_prior_m": ac[1],
                 "sp_m": sp[0], "sp_prior_m": sp[1], "pti_m": pti[0], "pti_prior_m": pti[1], "eps_q": ep[0], "eps_q_prior": ep[1],
                 "dil_sh_m": sh[0]},
         "rows": {"net_sales": t_rv, "pretax": t_pt, "eps": t_e, "shares": t_s, "aerospace": t_a, "acs": t_c, "segment_profit": t_p,
                  "segment_total": t_t, "cash": t_k}}
    r = d["raw"]
    d.update({"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": g1(r["rev_prior_m"], r["rev_m"]),
              "aero_pct": g1(r["aero_prior_m"], r["aero_m"]), "acs_pct": g1(r["acs_prior_m"], r["acs_m"]),
              "segm": mg(r["sp_m"], r["rev_m"]), "segm_bp": round((mg(r["sp_m"], r["rev_m"]) - mg(r["sp_prior_m"], r["rev_prior_m"])) * 100, 1),
              "ptm": mg(r["pti_m"], r["rev_m"]), "ptm_bp": round((mg(r["pti_m"], r["rev_m"]) - mg(r["pti_prior_m"], r["rev_prior_m"])) * 100, 1),
              "eps_q": r["eps_q"], "eps_q_prior": r["eps_q_prior"], "diluted_shares_m": r["dil_sh_m"],
              "sales_note": f"net sales {fm(r['rev_m'])} vs {fm(r['rev_prior_m'])} a year earlier",
              "seg_note": (f"Aerospace {fm(r['aero_m'])} vs {fm(r['aero_prior_m'])}, Automation and Control Solutions {fm(r['acs_m'])} vs "
                           f"{fm(r['acs_prior_m'])}"),
              "margin_note": (f"total segment profit {fm(r['sp_m'])} vs {fm(r['sp_prior_m'])}, income before taxes {fm(r['pti_m'])} vs "
                              f"{fm(r['pti_prior_m'])}"),
              "eps_note": f"diluted {fe(r['eps_q'])} vs {fe(r['eps_q_prior'])}",
              "cash_note": f"cash and cash equivalents {fm(cash[0])} at the quarter's end",
              "next_print": NEXT[q], "source_title": f["sources"][sid]["title"]})
    if q == 4:                         # the Q4 release's twelve-month columns: the full year, until the 10-K (the UNH and CB builders)
        assert len(rv) == 4
        tax, _ = row(p, r"Tax expense( \(benefit\))?", RST)
        if fy == 2009:                  # the earlier pension accounting: GAAP, as the 2008-2009 batch
            eps_fy, note = ep[2], (f"FY09 ${ep[2]:.2f} from the {quarter} release's twelve months (GAAP diluted EPS, no item excluded), "
                                   "until the 10-K")
        else:                           # the company's EPS excluding the pension MTM adjustment
            x, tx = row(p, r"(Earnings per share of common stock - assuming dilution,?\s*)?excluding [Mm]ark-to-[Mm]arket pension expense",
                        r"Below is a reconciliation of Earnings per share to Earnings per share, excluding mark-to-market")
            g, tg = row(p, r"Earnings per share of common stock - assuming dilution",
                        r"Below is a reconciliation of Earnings per share to Earnings per share, excluding mark-to-market")
            assert len(x) == 4 and len(g) == 4, (quarter, x, g)
            eps_fy = x[2]
            CO[fy] = (x[2], sid, tx)
            if fy - 1 not in CO:
                CO[fy - 1] = (x[3], sid, tx)
            assert CO[fy - 1][0] == x[3], (quarter, "a restated prior-year company figure", CO[fy - 1], x[3])
            note = (f"FY{fy % 100:02d} ${x[2]:.2f}, the company's diluted EPS excluding the pension mark-to-market adjustment ('{tx}'; "
                    f"GAAP {fe(g[2])}), from the {quarter} release's twelve months, until the 10-K")
            d["fy_actual_gaap_eps"] = g[2]
        d["fy_actual"] = {
            "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": eps_fy, "revenue_usd_b": round(rv[2] / 1000, 6),
            "diluted_shares_m": sh[2], "op_margin": mg(sp[2], rv[2]),
            "op_margin_note": f"FY{fy % 100:02d} total segment profit {fm(sp[2])} / net sales {fm(rv[2])} ({quarter} release), the segment margin",
            "pretax_margin": mg(pti[2], rv[2]),
            "pretax_margin_note": f"FY{fy % 100:02d} income before taxes {fm(pti[2])} / net sales {fm(rv[2])} ({quarter} release)",
            "tax_rate": round(tax[2] / pti[2], 4),
            "tax_note": f"FY{fy % 100:02d} tax expense {fm(tax[2])} / income before taxes {fm(pti[2])}",
            "sales_growth": round((rv[2] / rv[3] - 1) * 100 + 0.0, 1),
            "normalization_note": note}
    PR.append(d)
    return p


RL = {}
for sid, acc, qq, fy, q, rel in (
        ("HN29", "0000930413-10-000378", "Q4 2009", 2009, 4, "Jan 29"), ("HN30", "0000930413-10-002042", "Q1 2010", 2010, 1, "Apr 23"),
        ("HN31", "0000930413-10-004038", "Q2 2010", 2010, 2, "Jul 23"), ("HN32", "0000930413-10-005182", "Q3 2010", 2010, 3, "Oct 22"),
        ("HN33", "0000930413-11-000474", "Q4 2010", 2010, 4, "Jan 28"), ("HN34", "0000930413-11-002887", "Q1 2011", 2011, 1, "Apr 20"),
        ("HN35", "0000930413-11-004872", "Q2 2011", 2011, 2, "Jul 22"), ("HN36", "0000930413-11-006742", "Q3 2011", 2011, 3, "Oct 21"),
        ("HN37", "0000930413-12-000308", "Q4 2011", 2011, 4, "Jan 27"), ("HN38", "0000930413-12-002311", "Q1 2012", 2012, 1, "Apr 20"),
        ("HN39", "0000930413-12-003972", "Q2 2012", 2012, 2, "Jul 18"), ("HN40", "0000930413-12-005797", "Q3 2012", 2012, 3, "Oct 19"),
        ("HN41", "0000930413-13-000350", "Q4 2012", 2012, 4, "Jan 25"), ("HN42", "0000930413-13-002323", "Q1 2013", 2013, 1, "Apr 19"),
        ("HN43", "0000930413-13-003890", "Q2 2013", 2013, 2, "Jul 19"), ("HN44", "0000930413-13-004986", "Q3 2013", 2013, 3, "Oct 18")):
    RL[qq] = prt(sid, acc, qq, fy, q, rel)
assert CO[2009][0] == 2.69 and CO[2010][0] == 3.00 and CO[2011][0] == 4.05 and CO[2012][0] == 4.48, CO
# the Q4 2010 release first prints 2009 excluding the MTM adjustment: it restates FY09 ($2.05 on the 8-K) until the FY2010 10-K
q410 = next(p for p in PR if p["quarter"] == "Q4 2010")
q410["fy_actual"]["restates"] = {"2009": {"eps": CO[2009][0], "note": (f"FY09 ${CO[2009][0]:.2f}, the company's diluted EPS excluding "
                                                                      f"the pension mark-to-market adjustment ('{CO[2009][2]}'; GAAP $2.05)")}}
Q_PROFORMA = quote(RL["Q4 2010"], "We believe this measure is useful to investors and management in understanding our ongoing operations "
                                  "and in analysis of ongoing operating trends.")
Q_DISC = quote(RL["Q2 2011"], "earnings in the range of $3.85-4.00 per share (including discontinued operations)")
Q_CPG = quote(D["F2012"], "For the year ended December 31, 2011, income from discontinued operations includes a $178 million, net of tax "
                          "gain, resulting from the sale of the CPG business which funded a portion of the 2011 repositioning actions.")

# FY2010 10-K: 2006-2010 restated for the pension accounting (Item 6, five years); the history from FY2009 (2008 distorted)
e10, r10i = item6("F2010", False)
assert e10 == [2.59, 2.05, 1.08, 3.35, 2.76], e10
sh10 = eps_note_shares("F2010")
GAAP = {2009: e10[1], 2010: e10[0]}
V.append(vintage(
    "F2010", 2010, {2009: CO[2009][0], 2010: CO[2010][0]}, {2009: CO[2009][1], 2010: CO[2010][1]},
    {2009: r10i[1], 2010: r10i[0]}, {2009: F2010, 2010: F2010}, {2009: sh10[1], 2010: sh10[0]}, {2009: F2010, 2010: F2010},
    norm_text(2010, GAAP) + "; FY08 $1.08 on the FY2010 10-K's restatement ('" + r08[1] + "', its Note 1), with the $3,290M "
    "adjustment ('" + t_mtm10k + "')", {"2008": FY08_EXCL, **FIRST}, "2009-01-01", 32))
# FY2011 10-K: CPG in discontinued operations (2007-2011 restated from continuing operations; net sales without CPG)
e11, r11i = item6("F2011", True)
assert e11 == [2.35, 2.49, 1.98, 1.06, 3.27], e11
sh11 = eps_note_shares("F2011")
GAAP.update({2009: e11[2], 2010: e11[1], 2011: e11[0]})
cpg_note = ("; the company's figures are on net income attributable to Honeywell, so 2011's $4.05 includes the Consumer Products Group's "
            "discontinued operations ($0.26 a share, with the gain on its sale: '" + Q_CPG + "'), as the company's own measure does from "
            "the Q2 2011 release ('" + Q_DISC + "'); net sales are from continuing operations, as the FY2011 10-K restates them (a seam)")
V.append(vintage(
    "F2011", 2011, {2009: CO[2009][0], 2010: CO[2010][0], 2011: CO[2011][0]}, {y: CO[y][1] for y in (2009, 2010, 2011)},
    {2009: r11i[2], 2010: r11i[1], 2011: r11i[0]}, {y: F2011 for y in (2009, 2010, 2011)},
    {2009: sh11[2], 2010: sh11[1], 2011: sh11[0]}, {y: F2011 for y in (2009, 2010, 2011)},
    norm_text(2011, GAAP) + cpg_note + "; FY08 $1.06 from continuing operations on the FY2011 10-K", {"2008": FY08_EXCL, **FIRST},
    "2009-01-01", 31))
# FY2012 10-K
e12, r12i = item6("F2012", True)
assert e12 == [3.69, 2.35, 2.49, 1.98, 1.06], e12
sh12 = eps_note_shares("F2012")
GAAP.update({2012: e12[0]})
V.append(vintage(
    "F2012", 2012, {y: CO[y][0] for y in (2009, 2010, 2011, 2012)}, {y: CO[y][1] for y in (2009, 2010, 2011, 2012)},
    {2009: r12i[3], 2010: r12i[2], 2011: r12i[1], 2012: r12i[0]}, {y: F2012 for y in (2009, 2010, 2011, 2012)},
    {2009: sh11[2], 2010: sh12[2], 2011: sh12[1], 2012: sh12[0]}, {2009: F2011, 2010: F2012, 2011: F2012, 2012: F2012},
    norm_text(2012, GAAP) + cpg_note + "; FY08 $1.06 from continuing operations on the FY2012 10-K", {"2008": FY08_EXCL, **FIRST},
    "2009-01-01", 32))
for v in V[2:]:
    assert min(v["eps_normalized"]) == "2009" and all(x > 0 for x in v["eps_normalized"].values())
# each Q4 release's full year agrees with the 10-K that follows it (net sales; shares within 0.6M; GAAP EPS)
for q, v, cont in (("Q4 2009", V[0], False), ("Q4 2010", V[2], False), ("Q4 2011", V[3], True), ("Q4 2012", V[4], True)):
    a = next(x for x in PR if x["quarter"] == q)
    y = str(a["fy_actual"]["fy"])
    assert a["fy_actual"]["revenue_usd_b"] == v["revenue_usd_b"][y], q
    assert abs(a["fy_actual"]["diluted_shares_m"] - v["diluted_shares_m"][y]) < 0.6, (q, a["fy_actual"]["diluted_shares_m"])
    assert a["fy_actual"]["eps_normalized"] == v["eps_normalized"][y], q
    assert a["published"] < v["published"], q

# ── guides: Honeywell's fiscal-year EPS range (or point) and net sales guide in dollars, from the releases and the 8-K of 2010-11-16;
# from Q2 2012 also the fiscal-year segment margin range (a guided margin step) ──
GD = []


def guide(fy, sid, doc, s, eps=None, rev=None, note=None, segm=None, gnote=None):
    acc = next(a for a in ROWS if f["sources"][sid]["url"].endswith(f"{a}.txt"))
    p = path(acc, "EX-99*.rows.txt")
    qt = quote(p, s)
    g = {"fy": fy, "published": f["sources"][sid]["published"], "source": sid, "doc": doc, "quote": qt,
         "eps_guide": eps, "eps_guide_note": note or ("GAAP diluted EPS range, as published" if eps else None),
         "rev_guide_usd_b": rev, "note": gnote}
    if segm:
        g["seg_margin_guide"] = segm
    GD.append(g)
    return p


def trow(sid, label, n):
    acc = next(a for a in ROWS if f["sources"][sid]["url"].endswith(f"{a}.txt"))
    return row(path(acc, "EX-99*.rows.txt"), label, r"(?i)^Full[- ]Year Guidance$", n=n)


guide(2010, "HN29", "Q4 2009 release", "Honeywell also reaffirmed its previously stated 2010 sales guidance of $31.3-32.2 billion, "
      "earnings per share of $2.20-2.40, and free cash flow of $2.4-2.7 billion", eps=[2.20, 2.40], rev=[31.3, 32.2])
p = guide(2010, "HN30", "Q1 2010 release", "Honeywell now expects 2010 sales of $31.5 -32.3 billion and earnings in the range of "
          "$2.30 -2.45 per share versus a previous estimate of $2.20 -2.40 per share.", eps=[2.30, 2.45], rev=[31.5, 32.3])
x = quote(p, "Earnings per share of common stock - assuming dilution, excluding pension expense | 0.68 | 0.56 | ~$3.07 - $3.22")
GD[-1]["note"] = (f"the reported range; the release's range excluding all pension expense ('{x}') also removes the recurring pension "
                  "cost, so it is display only (the PEP 2008 core rule)")
guide(2010, "HN31", "Q2 2010 release", "Honeywell expects 2010 sales of $32.4 -32.9 billion, earnings in the range of $2.40 -2.50 per "
      "share on a reported basis ($3.14 -3.24, excluding non-cash pension expense)", eps=[2.40, 2.50], rev=[32.4, 32.9],
      gnote="the reported range; the range excluding non-cash pension expense removes the recurring pension cost, display only")
guide(2010, "HN32", "Q3 2010 release", "Honeywell now forecasts 2010 sales of approximately $33 billion and earnings of approximately "
      "$2.52 per share on a reported basis ($3.26, excluding non-cash pension expense)", eps=[2.52, 2.52], rev=[33.0, 33.0],
      gnote="the reported point; the figure excluding non-cash pension expense removes the recurring pension cost, display only")
guide(2010, "HN28", "8-K of 2010-11-16", "Earnings per share for 2010 are now expected to be approximately $1.86 per share including "
      "both elements of pension expense under MTM accounting, versus the prior estimate of approximately $2.52.", eps=[2.98, 2.98],
      rev=[33.0, 33.0], note=("the company's figure without the anticipated mark-to-market adjustment ('" + t_mtm_8k.split(" | ")[0]
                              + "' of $1.12 a share): '" + quote(D["P8K"], "Earnings per share of common stock - assuming dilution, "
                              "excluding mark-to-market pension adjustment | ~$ | 0.85 | ~$ | 2.98") + "' (the ACN rule for a guide "
                              "given with and without an announced item)"),
      gnote="sales: '" + quote(D["P8K"], "The company’s 2010 full year guidance for sales of approximately $33 billion, and free cash "
                                         "flow of approximately $3.5 billion (cash flow from operations of approximately $4.1 billion), "
                                         "is unchanged.") + "'")
guide(2011, "HN33", "Q4 2010 release", "Honeywell raised its 2011 earnings guidance to $3.60-3.80 per share, up from $3.50-3.70 per share, "
      "excluding any mark-to-market pension adjustment. The company also reaffirmed its previously-stated 2011 sales guidance of "
      "$35.0-36.0 billion (excluding the impact of the anticipated Discontinued Operations accounting treatment of CPG)",
      eps=[3.60, 3.80], rev=[35.0, 36.0], note="the company's range excluding any pension mark-to-market adjustment (its only basis)")
guide(2011, "HN34", "Q1 2011 release", "Honeywell now expects 2011 sales of $36.0 -36.6 billion, up from $35.0 -36.0 billion, reflecting "
      "an increase of 8-10% over 2010; and earnings in the range of $3.80 -3.95 per share versus a previous estimate of $3.60 -3.80 per "
      "share, an increase of 27-32% over 2010 proforma EPS of $3.00 (in each case, this excludes any mark-to-market pension adjustments).",
      eps=[3.80, 3.95], rev=[36.0, 36.6], note="the company's range excluding any pension mark-to-market adjustment (its only basis)")
guide(2011, "HN35", "Q2 2011 release", "Honeywell now expects 2011 sales of $36.1-36.7 billion, an increase of 12-14% over 2010, which "
      "excludes CPG sales now reported in discontinued operations in both periods; and earnings in the range of $3.85-4.00 per share "
      "(including discontinued operations)", eps=[3.85, 4.00], rev=[36.1, 36.7],
      note="the company's range excluding any pension mark-to-market adjustment, discontinued operations included (its only basis)",
      gnote="sales without CPG, read against the last full year's net sales as the history publishes them (the LOW 2011 and PFE rule)")
guide(2011, "HN36", "Q3 2011 release", "· 2011 proforma earnings per share of $4.00 - 4.05, up 33 - 35% over 2010", eps=[4.00, 4.05],
      note="the company's range excluding any pension mark-to-market adjustment (its only basis)")
GD[-1]["rev_guide_usd_b"] = [36.5, 36.7]
GD[-1]["note"] = "sales: '" + quote(RL["Q3 2011"], "· 2011 sales of $36.5 - 36.7 billion, up approximately 13% over 2010") + "'"
guide(2012, "HN37", "Q4 2011 release", "While we expect a more challenging macro environment ahead in 2012, primarily driven by softness in "
      "Europe impacting the short-cycle businesses, we’re confident that Honeywell is well positioned to continue to outperform,",
      gnote=("a 2012 outlook in words only (no 2012 range or level in numbers in the release, and no other filing by its date "
             "states one): no field, so FY11's EPS and the latest quarter's sales growth stand"))
for sid, doc in (("HN38", "Q1 2012 release"), ("HN39", "Q2 2012 release"), ("HN40", "Q3 2012 release"), ("HN41", "Q4 2012 release"),
                 ("HN42", "Q1 2013 release"), ("HN43", "Q2 2013 release"), ("HN44", "Q3 2013 release")):
    fy = 2012 if sid in ("HN38", "HN39", "HN40") else 2013
    ncol = 3 if sid != "HN41" else 2
    acc = next(a for a in ROWS if f["sources"][sid]["url"].endswith(f"{a}.txt"))
    p = path(acc, "EX-99*.rows.txt")
    ls = lines(p)
    i0 = next(k for k in range(len(ls)) if re.fullmatch(r"(?i)Full[- ]Year Guidance", ls[k].strip()))
    tab = {}
    for k in range(i0 + 1, i0 + 14):
        cells = [c.strip() for c in ls[k].split("|")]
        if cells[0] in ("Sales", "Segment Margin", "Earnings Per Share1", "Earnings Per Share2", "Earnings Per Share") or \
                cells[0].startswith("Earnings Per Share"):
            tab.setdefault(cells[0], (cells, ls[k]))
    rev_cells, rev_line = tab["Sales"]
    eps_key = next(k for k in tab if k.startswith("Earnings Per Share") and "Continuing" not in k)
    eps_cells, eps_line = tab[eps_key]
    cur = ncol - 2                                                 # the revised (current) column
    rng = lambda s: [float(x) for x in re.findall(r"\d+\.\d+", s.replace("$", ""))]
    rv_g, ep_g = rng(rev_cells[1 + cur]), rng(eps_cells[1 + cur])
    assert len(rv_g) == 2 and len(ep_g) == 2, (sid, rev_cells, eps_cells)
    segm = None
    if "Segment Margin" in tab:
        sm_cells, sm_line = tab["Segment Margin"]
        segm = rng(sm_cells[1 + cur])
        assert len(segm) == 2, (sid, sm_cells)
    s = quote(p, eps_line)
    quote(p, rev_line)
    fn = quote(p, next(l for l in ls[i0:i0 + 16] if re.search(r"(?i)Proforma, V% (/ bps |/ BPS )?Exclude", l)))
    GD.append({"fy": fy, "published": f["sources"][sid]["published"], "source": sid, "doc": doc, "quote": s,
               "eps_guide": ep_g, "eps_guide_note": "the company's proforma range, excluding any pension mark-to-market adjustment ('"
                                                    + fn + "'; its only basis)",
               "rev_guide_usd_b": rv_g, "note": "sales: '" + rev_line + "'" + (f"; segment margin: '{sm_line}'" if segm else "")})
    if segm:
        GD[-1]["seg_margin_guide"] = segm
        CHECK[p].append(sm_line)
for g in GD:
    g.setdefault("note", None)
    g.pop("gnote", None)

# ── dividends: each quarterly rate from the first filing that states it in numbers (the Q1 10-Qs) ──
DV = []
for sid, acc, quarter, qv in (("HN45", "0000930413-10-002069", "Q1 2010", 0.3025), ("HN46", "0000930413-11-002923", "Q1 2011", 0.3325),
                              ("HN47", "0000930413-12-002323", "Q1 2012", 0.3725), ("HN48", "0000930413-13-002334", "Q1 2013", 0.41)):
    day, when = pub(acc)
    f["sources"][sid] = {"published": day, "filed": when, "title": f"Honeywell {quarter} 10-Q",
                         "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt",
                         "supports": f"the quarterly dividend rate, ${qv:g} a share ('Cash dividends per share of common stock')"}
    v_, t = row(path(acc, "10-Q__*.rows.txt"), r"Cash dividends per share of common stock", RST)
    assert v_[0] == qv, (quarter, v_)
    DV.append({"published": day, "quarterly": qv, "source": sid,
               "note": f"${qv:g} a quarter, ${qv * 4:g} a year: '{t}' (the {quarter} 10-Q's statement of operations, {day})"})

# ── assemble: the 2008-2009 facts unchanged, the new ones appended ──
for k in ("prints", "guides", "dividends", "history_vintages"):
    assert all(x["published"] <= "2009-12-31" for x in old[k])
f["history_vintages"] = old["history_vintages"] + V
f["prints"] = old["prints"] + PR
f["guides"] = old["guides"] + GD
f["dividends"] = old["dividends"] + DV
f["_doc"] = old["_doc"].replace("Generated by retro/generators/hon/gen_hon.py", "Generated by retro/generators/hon/gen_hon.py "
                                "(2008-2009) and gen_hon_1013.py (2010-2013)")
f["sources"] = dict(sorted(f["sources"].items(), key=lambda kv: int(kv[0][2:])))
for k in old:
    if k not in ("sources", "prints", "guides", "dividends", "history_vintages", "_doc"):
        assert f[k] == old[k], k
for k, s in old["sources"].items():
    assert f["sources"][k] == s, k
assert all(s["published"] <= CUT for s in f["sources"].values())
out = A.out or os.path.join(REPO, "retro", "facts", "HON.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_hon_1013.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({k: v for k, v in CHECK.items() if v}, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(V)} vintages, +{len(PR)} prints, +{len(GD)} guides, +{len(DV)} dividends; "
      f"{sum(len(v) for v in CHECK.values())} quotes in {ck}")
for p in PR:
    print(p["quarter"], p["published"], p["release_time"][-40:], p["sales_pct"], p["aero_pct"], p["acs_pct"], p["segm_bp"], p["ptm_bp"],
          p["eps_q"], p["eps_q_prior"], p["diluted_shares_m"], p.get("fy_actual", {}).get("eps_normalized"))
for v in V:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["prev_fy_op_margin"],
          v["check_pretax_margin"], v["tax_rate"], v["dividend_annual"], v["pe_window_start"], v["groups"])
for g in GD:
    print(g["fy"], g["published"], g["doc"], g["eps_guide"], g["rev_guide_usd_b"], g.get("seg_margin_guide"))
