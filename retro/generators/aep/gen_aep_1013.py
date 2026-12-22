#!/usr/bin/env python3
"""Extend retro/facts/AEP.json with 2010-2013 (filings accepted 2010-01-01 to 2013-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_aep.py: only the parent's consolidated figures and per-share data are read from the combined filings
(each table asserted directly under the "AMERICAN ELECTRIC POWER COMPANY, INC. AND SUBSIDIARY COMPANIES" heading); each raw figure is
read from its own labelled row (the row text is kept in the fact and written to the verbatim checklist); every rate, margin and change
is computed, never typed; every quoted sentence is asserted present in its own filing word for word. The release tables change their
column order (the year-ago column first to Q1 2010, the current one first from Q2 2010), so every column is located from its own
header row, never by position. Only filings accepted on or before 2013-12-31 are read. The downloads (keep them outside the repo, e.g.
the session scratchpad):

    python3 retro/tools/edgar.py index 4904 <dir>
    python3 retro/tools/edgar.py fetch 4904 <dir> --from 2009-12-01 --to 2013-12-31 --forms 8-K 8-K/A 10-Q 10-K

    python3 -I retro/generators/aep/gen_aep_1013.py --filings <dir> [--facts-in <2008-2009 sheet>] [--out retro/facts/AEP.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_aep_1013.json

--facts-in is the 2008-2009 sheet gen_aep.py writes (default: retro/facts/AEP.json, which must then hold 2008-2009 only). What the
batch reads and decides is in retro/README.md, "AEP 2010-2013". Later ranges append the same way (a gen_aep_1417.py reading this sheet),
keeping every source id and fact written here.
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
CIK = 4904
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("AEP")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "AEP.json"), encoding="utf-8"))
assert all(s["published"] <= "2009-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2009 sheet"
f = copy.deepcopy(old)
CHECK = {}
TEXT = {}
AEPHEAD = "AMERICAN ELECTRIC POWER COMPANY, INC. AND SUBSIDIARY COMPANIES"


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def text(p):
    if p not in TEXT:
        raw = open(p, encoding="utf-8", errors="replace").read().replace(" ", " ")
        TEXT[p] = (re.sub(r"\s+", " ", raw), raw.splitlines())
    return TEXT[p]


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    assert re.sub(r"\s+", " ", s) in text(p)[0], (os.path.basename(p), s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def num(t):
    t = t.replace(",", "").replace("$", "").replace(" ", "").replace("%", "").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


NUMCELL = re.compile(r"^\(?-?\$?\s*(\d[\d,]*(\.\d+)?|\.\d+)%?\)?%?$|^[—–-]$")
NOTE = re.compile(r"^(\([a-z]\))+$|^[a-e]$")


def cells_of(line):
    line = re.sub(r"\(\$ \| ([\d.,]+)\)", r"(\1)", line)
    line = re.sub(r"\$ \| ", "", line)
    line = re.sub(r"\$ (?=[\d(])", "", line)
    return [c.strip() for c in line.split("|")]


def row(p, label, anchor=None, after=None, n=None, start=0, stop=None):
    """The first row of a converted filing whose label matches `label` (a regex on the first cell), at or after `start` and the
    first line matching `anchor` (then `after`), whose other cells are numbers (footnote markers dropped); returns (numbers, the
    row's text, its line index). The row goes to the checklist."""
    lines = text(p)[1]
    i = start
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(lines)) if re.search(a, lines[k]))
    for k in range(i, stop if stop is not None else len(lines)):
        cells = cells_of(lines[k])
        rest = [c for c in cells[1:] if c and not NOTE.match(c)]
        if re.fullmatch(label, cells[0]) and rest and all(NUMCELL.match(c) for c in rest):
            vals = [num(c) for c in rest]
            if n is None or len(vals) == n:
                CHECK.setdefault(p, []).append(lines[k])
                return vals, lines[k], k
    raise AssertionError((os.path.basename(p), label, anchor, after))


def aep_anchor(p, heading):
    """The line index of the first `heading` directly under the parent's own heading (the combined filing's AEP section)."""
    lines = text(p)[1]
    for k in range(1, len(lines)):
        if re.search(heading, lines[k]) and lines[k - 1].strip() == AEPHEAD:
            return k
    raise AssertionError((os.path.basename(p), heading))


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
    if (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    elif (t.hour, t.minute) < (16, 0):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    assert START <= day <= CUT, (acc, day)
    return day, when


SOURCES = {}
_n = [max(int(k[2:]) for k in old["sources"])]


def src(acc, title, supports):
    _n[0] += 1
    sid = f"AE{_n[0]}"
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 2)
g1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)   # over a loss's |value| (CAT)
mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)
usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"

# ── the filings ────────────────────────────────────────────────────────────────────────────────────────────────────────────────
TENK = {2009: "0000004904-10-000018", 2010: "0000004904-11-000023", 2011: "0000004904-12-000013", 2012: "0000004904-13-000025"}
TENQ = {(2010, 1): "0000004904-10-000063", (2010, 2): "0000004904-10-000112", (2010, 3): "0000004904-10-000143",
        (2011, 1): "0000004904-11-000074", (2011, 2): "0000004904-11-000110", (2011, 3): "0000004904-11-000140",
        (2012, 1): "0000004904-12-000032", (2012, 2): "0000004904-12-000054", (2012, 3): "0000004904-12-000077",
        (2013, 1): "0000004904-13-000050", (2013, 2): "0000004904-13-000072", (2013, 3): "0000004904-13-000083"}
REL = [("0001144204-10-003997", 2009, 4, "Jan 28", "Q1 print (late April)"),
       ("0001144204-10-022838", 2010, 1, "Apr 29", "Q2 print (late July)"),
       ("0001144204-10-040227", 2010, 2, "Jul 30", "Q3 print (late October)"),
       ("0001144204-10-054329", 2010, 3, "Oct 19", "Q4 print (late January)"),
       ("0001144204-11-004522", 2010, 4, "Jan 28", "Q1 print (late April)"),
       ("0001144204-11-023311", 2011, 1, "Apr 21", "Q2 print (late July)"),
       ("0001144204-11-042716", 2011, 2, "Jul 29", "Q3 print (late October)"),
       ("0001144204-11-059335", 2011, 3, "Oct 26", "Q4 print (late January)"),
       ("0001144204-12-004270", 2011, 4, "Jan 27", "Q1 print (late April)"),
       ("0001144204-12-022822", 2012, 1, "Apr 20", "Q2 print (late July)"),
       ("0001144204-12-040254", 2012, 2, "Jul 20", "Q3 print (late October)"),
       ("0001144204-12-057435", 2012, 3, "Oct 24", "Q4 print (late January)"),
       ("0001144204-13-009497", 2012, 4, "Feb 15", "Q1 print (late April)"),
       ("0001144204-13-024096", 2013, 1, "Apr 26", "Q2 print (late July)"),
       ("0001144204-13-041051", 2013, 2, "Jul 25", "Q3 print (late October)"),
       ("0001144204-13-056361", 2013, 3, "Oct 23", "Q4 print (late January)")]

# sources, in publication order within each kind (ids continue from the 2008-2009 sheet's AE34)
KSID = {fy: src(acc, f"American Electric Power FY{fy} 10-K (annual report, exhibit 13)",
                f"history vintage FY{fy}; the Q4 {fy} quarter (Unaudited Quarterly Financial Information); the 'why'")
        for fy, acc in TENK.items()}
RSID = {}
for acc, fy, q, *_ in REL:
    RSID[acc] = src(acc, f"AEP Q{q} {fy} earnings (8-K exhibit 99.1)", f"the Q{q} {fy} print and its earnings guidance")
QSID = {k: src(acc, f"American Electric Power Q{k[1]} {k[0]} 10-Q (condensed consolidated statements of income)",
               f"the Q{k[1]} {k[0]} quarter's revenues, operating income and dividend") for k, acc in TENQ.items()}
G8K = {"0000004904-10-000130": src("0000004904-10-000130", "American Electric Power 8-K of 2010-10-19 (Item 7.01, exhibit 99.1)",
                                   "FY2011 ongoing EPS guidance $3.00-3.20"),
       "0000006879-12-000010": src("0000006879-12-000010", "American Electric Power 8-K of 2012-02-21 (Item 7.01)",
                                   "FY2012 ongoing EPS guidance $3.05-3.25 (first filed; announced in an unfiled press release of "
                                   "February 10, 2012)")}
for s_ in SOURCES.values():
    assert s_["published"] >= START

# ── the history vintages: the FY2009-FY2012 10-Ks' exhibit 13 ────────────────────────────────────────────────────────────────────
v_old = old["history_vintages"][-1]
WHY_HOLD = ("It is a public utility holding company that owns, directly or indirectly, all of the outstanding common stock of its "
            "public utility subsidiaries and varying percentages of other subsidiaries.")
WHY_SEASON = "The sale of electric power is generally a seasonal business."
LISTING = "AEP common stock is traded principally on the New York Stock Exchange."
BUSINESS = v_old["business_line"]
EXH = {fy: path(acc, "EX-13__*.rows.txt") for fy, acc in TENK.items()}
K10 = {fy: path(acc, "10-K__*.rows.txt") for fy, acc in TENK.items()}


ITEMS = [(2009, "; 2009's reapplication of cost-of-service regulation in SWEPCo's Texas jurisdiction"),
         (2010, "; 2010's cost-reduction (restructuring) program, the Virginia disallowance of the Mountaineer carbon capture costs and "
                "the Medicare Part D subsidy's tax change"),
         (2011, "; 2011's Texas Supreme Court stranded-cost decision, plant retirements and impairments (Sporn 5, the Muskingum River 5 "
                "scrubber, Turk), carbon capture and the Enron bankruptcy litigation settlement"),
         (2012, "; 2012's Ohio plant impairments, the restructuring program, the Turk cost cap and the UK windfall taxes")]


def vintage(fy, ong, carried):
    """One 10-K vintage: the parent's five-year selected data, statement of income and statement of cash flows, and Item 1's words.
    `ong` maps each year to (ongoing or operating EPS, its source id, the row or sentence that holds it); the history keeps the ten
    fiscal years to the latest one."""
    p, k = EXH[fy], K10[fy]
    sid = KSID[fy]
    k0 = aep_anchor(p, r"^SELECTED CONSOLIDATED FINANCIAL DATA")
    rev, rrev, _ = row(p, "Total Revenues", start=k0)
    oi5, roi5, _ = row(p, "Operating Income", start=k0)
    cont, rcont, _ = row(p, r"Income Before Discontinued Operations(, Extraordinary Loss and Cumulative Effect of Accounting Change| and "
                         r"Extraordinary (Loss|Items))", start=k0, after=r"^Basic Earnings")
    sh, rsh, _ = row(p, r"Weighted Average Number of Basic Shares Outstanding \(in millions\)", start=k0)
    dps, rdps, _ = row(p, r"Cash Dividends (Paid|Declared) per AEP Common Share", start=k0)
    assert len(rev) == len(oi5) == len(cont) == len(sh) == len(dps) == 5
    dlab = re.match(r"Cash Dividends (Paid|Declared)", rdps).group(1).lower()
    ks = aep_anchor(p, r"^CONSOLIDATED STATEMENTS OF INCOME")
    uo, ruo, _ = row(p, "Utility Operations", start=ks)
    trev, rtrev, _ = row(p, "TOTAL REVENUES", start=ks)
    oi3, _, _ = row(p, "OPERATING INCOME", start=ks)
    pti, rpti, _ = row(p, r"INCOME BEFORE INCOME TAX EXPENSE AND EQUITY EARNINGS", start=ks)
    tax, rtax, _ = row(p, "Income Tax Expense", start=ks)
    kc = aep_anchor(p, r"^CONSOLIDATED STATEMENTS OF CASH FLOWS")
    ocf, rocf, _ = row(p, r"Net Cash Flows from Operating Activities", start=kc)
    capex, rcapex, _ = row(p, "Construction Expenditures", start=kc)
    divp, rdivp, _ = row(p, "Dividends Paid on Common Stock", start=kc)
    assert trev[0] == rev[0] and oi3[0] == oi5[0], (fy, "the statement's revenue and operating income equal the selected data's")
    for s_ in (WHY_HOLD, WHY_SEASON):
        quote(k, s_)
    quote(p, LISTING)
    for t_ in (text(k)[0], text(p)[0]):
        low = t_.lower()
        assert "cyclical" not in low, (fy, "a 10-K that says cyclical")
        assert "cloud" not in low and "offshore" not in low, (fy, "a 10-K that names a live theme's words")
    yrs = list(range(fy, fy - 5, -1))
    gaap, revs, shs, rsrc = (dict(carried[x]) for x in ("eps_gaap", "revenue", "shares", "revenue_sources"))
    for i, y in enumerate(yrs):
        gaap[str(y)] = cont[i]
        revs[str(y)] = round(rev[i] / 1000, 3)
        shs[str(y)] = sh[i]
        rsrc[str(y)] = sid
    keep = [str(y) for y in sorted(ong) if y > fy - 10]
    eps_n = {y: ong[int(y)][0] for y in keep}
    eps_s = {y: ong[int(y)][1] for y in keep}
    first_excl = {y: t for y, t in old["history_vintages"][-1]["eps_first_excluded"].items() if str(int(y) + 1) in keep}
    other = trev[0] - uo[0]
    v = {"published": SOURCES[sid]["published"],
         "sources": [sid] + sorted({s_ for s_ in list(eps_s.values()) + [rsrc[y] for y in keep] if s_ != sid},
                                   key=lambda x: int(x[2:])),
         "company": "American Electric Power Company, Inc.", "exchange": "NYSE", "symbol": "AEP", "business_line": BUSINESS,
         "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {y: f"{y}-12-31" for y in keep},
         "eps_normalized": eps_n, "eps_gaap": {y: gaap[y] for y in keep}, "eps_sources": eps_s,
         "eps_first_excluded": first_excl,
         "revenue_usd_b": {y: revs[y] for y in keep}, "revenue_sources": {y: rsrc[y] for y in keep},
         "diluted_shares_m": {y: shs[y] for y in keep}, "shares_sources": {y: rsrc[y] for y in keep},
         "shares_note": v_old["shares_note"],
         "normalization": (("the company's ongoing EPS ('operating earnings' from the Q2 2012 release)" if fy >= 2012 else
                            "the company's ongoing EPS")
                           + " (GAAP earnings excluding the special items each Q4 release lists, every one a one-off: dispositions, "
                           "impairments, discontinued operations, accounting changes, regulatory and litigation settlements, severance"
                           + "".join(t for y_, t in ITEMS if y_ <= fy) + "), each year from the latest release that prints it (the ACN "
                           "rule), from 2002; the ten fiscal years to the latest one"
                           + ("; 2001 at GAAP basic EPS from continuing operations before extraordinary items and cumulative effects (no "
                              "filing prints a figure excluding one-offs for it; its listed items are far from the one-off tests)"
                              if "2001" in keep else "")),
         "pe_window_start": v_old["pe_window_start"],
         "prev_fy_op_margin": mg(oi5[0], rev[0]),
         "prev_fy_op_margin_note": f"FY{fy % 100:02d} operating income ${oi5[0]:,.0f}M / total revenues ${rev[0]:,.0f}M (selected data)",
         "check_pretax_margin": mg(pti[0], trev[0]),
         "check_pretax_note": (f"FY{fy % 100:02d} income before income tax expense and equity earnings ${pti[0]:,.0f}M / revenues "
                               f"${trev[0]:,.0f}M"),
         "tax_rate": round(tax[0] / pti[0], 4),
         "tax_note": f"FY{fy % 100:02d} income tax expense ${tax[0]:,.0f}M / pre-tax income ${pti[0]:,.0f}M",
         "prev_fy_sales_growth": round((rev[0] / rev[1] - 1) * 100, 1),
         "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((ocf[0] + capex[0]) / 1000, 2),
         "fcf_note": (f"net cash flows from operating activities ${ocf[0]:,.0f}M less construction expenditures ${-capex[0]:,.0f}M "
                      "(the utilities' environmental, generation and transmission build-out)"),
         "cash_return_text": (f"dividends paid on common stock ${-divp[0]:,.0f}M in {fy} (${dps[0]:.2f} a share {dlab}); no "
                              "repurchase program in the statement of cash flows"),
         "dividend_annual": dps[0],
         "dividend_note": f"${dps[0]:.2f} a share {dlab} in {fy} (the FY{fy % 100:02d} 10-K's selected data)",
         "groups": [["Utility Operations", round(uo[0] / 1000, 3), round((uo[0] / uo[1] - 1) * 100, 1)],
                    ["Other (generation and marketing, river operations, other)", round(other / 1000, 3),
                     round((other / (trev[1] - uo[1]) - 1) * 100, 1)]],
         "groups_basis": f"FY{fy % 100:02d} revenues by line (the statement of income: Utility Operations and the rest of the total)",
         "margin_signal_name": "EPS growth (ongoing)",
         "kind": "DURABLE",
         "kind_text": v_old["kind_text"],
         "why": (f"'{WHY_HOLD}' '{WHY_SEASON}' (the FY{fy} 10-K's own words; no AEP 10-K of FY2006-FY{fy} uses the word cyclical, so "
                 "DURABLE, the MU rule)"),
         "rows": [rrev, roi5, rcont, rsh, rdps, ruo, rtrev, rpti, rtax, rocf, rcapex, rdivp]}
    return v, {"eps_gaap": gaap, "revenue": revs, "shares": shs, "revenue_sources": rsrc}


# ── the earnings releases (the prints) ─────────────────────────────────────────────────────────────────────────────────────────
def cols(header, fy):
    """(current, prior) column indexes in a release header row: years as '2010 | 2009 | Variance ...' or 'Q2 10 | Q2 09 | ...' or
    '2Q 12 | 2Q 11 | ...' (a leading label cell dropped)."""
    cells = [c for c in cells_of(header) if c]
    if not re.search(r"\d", cells[0]) or cells[0] in ("GAAP Earnings", "Operating Earnings", "ENERGY & DELIVERY SUMMARY"):
        cells = cells[1:]
    yy = [re.search(r"(\d{2,4})$", c) for c in cells[:2]]
    ys = [int(m.group(1)) % 100 for m in yy]
    assert sorted(ys) == [(fy - 1) % 100, fy % 100], (header, fy)
    return ys.index(fy % 100), ys.index((fy - 1) % 100)


SHARE_PAT = re.compile(r"(\d+) ?mm(?: shares)?(?: in)? (Q\d \d{4}|\d+ mo\. \d{4}|YTD \d{4})")


def shares(line, fy, q):
    got = {lab: float(n) for n, lab in SHARE_PAT.findall(re.sub(r"\s+", " ", line))}
    qq = got[f"Q{q} {fy}"]
    yr = got.get(f"12 mo. {fy}", got.get(f"YTD {fy}")) if q == 4 else None
    return qq, yr


def release(acc, fy, q):
    p = path(acc, "EX-99.1__*.rows.txt")
    L = text(p)[1]
    kh = next(k for k, l in enumerate(L) if re.match(r"^20\d\d \| 20\d\d \| Variance", l))
    ci, pi = cols(L[kh], fy)
    rv, rrv, _ = row(p, r"Revenue \(\$ ?in billions\)", start=kh)
    ke = next(k for k in range(kh, len(L)) if L[k].startswith("EPS ($):"))
    eg, reg, _ = row(p, "GAAP", start=ke)
    eo, reo, _ = row(p, "(Ongoing|Operating)", start=ke)
    measure = re.match(r"(Ongoing|Operating)", reo).group(1).lower()
    sh_line = next(l for l in L[ke:] if l.startswith("EPS based on"))
    CHECK.setdefault(p, []).append(sh_line)
    qsh, ysh = shares(sh_line, fy, q)
    # Utility Operations' ongoing (operating) earnings: the ongoing segment summary to Q1 2012, the 'Operating Earnings' half of the
    # segment summary from Q2 2012
    ks = next(k for k, l in enumerate(L) if l.startswith("SUMMARY ONGOING RESULTS BY SEGMENT") or l.startswith("Operating Earnings | "))
    kseg = ks if L[ks].startswith("Operating Earnings | ") else ks + 1
    if not L[kseg].startswith("Operating Earnings | "):
        kseg = next(k for k in range(ks, ks + 4) if re.match(r"^Q\d \d\d \|", L[k]))
    sci, spi = cols(L[kseg], fy)
    uv, ru, _ = row(p, "Utility Operations", start=kseg, stop=kseg + 3)
    kt = next(k for k, l in enumerate(L) if l.startswith("Three Months Ending"))
    kkh = next(k for k in range(kt, kt + 4) if L[k].startswith("ENERGY & DELIVERY SUMMARY"))
    kci, kpi = cols(L[kkh], fy)
    kv, rk, _ = row(p, r"Total (Domestic )?Retail \(a\)", start=kkh, stop=kkh + 10)
    transmission = any(l.startswith("Transmission Operations | ") for l in L[kseg:kseg + 4])
    out = {"p": p, "rev": (rv[ci], rv[pi]), "eg": (eg[ci], eg[pi]), "eo": (eo[ci], eo[pi]), "util": (uv[sci], uv[spi]),
           "kwh": (kv[kci], kv[kpi]), "qsh": qsh, "rows": {"revenue": rrv, "eps_gaap": reg, "eps_ongoing": reo, "shares": sh_line,
                                                            "utility": ru, "kwh": rk},
           "measure": measure, "transmission": transmission, "header": L[kh]}
    if q == 4:
        out["fy_rev"] = (rv[3 + ci], rv[3 + pi])
        out["fy_eo"] = (eo[3 + ci], eo[3 + pi])
        out["fy_eg"] = (eg[3 + ci], eg[3 + pi])
        out["fy_sh"] = ysh
    return out


def statement(fy, q):
    """The quarter's revenues and operating income (current, year-ago) and, from a 10-Q, the quarter's dividend per share."""
    if q != 4:
        p = path(TENQ[(fy, q)], "10-Q__*.rows.txt")
        ks = aep_anchor(p, r"^CONDENSED CONSOLIDATED STATEMENTS OF INCOME")
        rv, rr, _ = row(p, "TOTAL REVENUES", start=ks)
        oi, ro, _ = row(p, "OPERATING INCOME", start=ks)
        dv, rd, _ = row(p, r"CASH DIVIDENDS (PAID|DECLARED) PER SHARE", start=ks)
        return ({"rev_m": rv[0], "rev_prior_m": rv[1], "oi_m": oi[0], "oi_prior_m": oi[1], "rows": [rr, ro, rd]}, dv[0], rd,
                QSID[(fy, q)], f"the Q{q} {fy} 10-Q")
    p = EXH[fy]
    ka = next(k for k, l in enumerate(text(p)[1]) if re.match(r"^1[78]\.( \|)? UNAUDITED QUARTERLY FINANCIAL INFORMATION", l))
    kc = next(k for k in range(ka, len(text(p)[1])) if text(p)[1][k].startswith(f"{fy} Quarterly Periods Ended"))
    kp = next(k for k in range(ka, len(text(p)[1])) if text(p)[1][k].startswith(f"{fy - 1} Quarterly Periods Ended"))
    rv, rr, _ = row(p, "(Total )?Revenues", start=kc, n=4)
    oi, ro, _ = row(p, r"Operating Income", start=kc, n=4)
    rv0, rr0, _ = row(p, "(Total )?Revenues", start=kp, n=4)
    oi0, ro0, _ = row(p, r"Operating Income", start=kp, n=4)
    return ({"rev_m": rv[3], "rev_prior_m": rv0[3], "oi_m": oi[3], "oi_prior_m": oi0[3], "rows": [rr, ro, rr0, ro0]}, None, None,
            KSID[fy], f"the FY{fy} 10-K quarterly data")


PRINTS, DIV, RELD = [], [], {}
for acc, fy, q, rel, nxt in REL:
    r_ = release(acc, fy, q)
    RELD[(fy, q)] = r_
    st, dv, rd, qsid, qdoc = statement(fy, q)
    sid = RSID[acc]
    m, M = r_["measure"], r_["measure"].capitalize()
    raw = {"rev_b_release": r_["rev"][0], "rev_b_release_prior": r_["rev"][1], "util_m": r_["util"][0], "util_prior_m": r_["util"][1],
           "kwh_m": r_["kwh"][0], "kwh_prior_m": r_["kwh"][1], "eps_q": r_["eo"][0], "eps_q_prior": r_["eo"][1],
           "eps_gaap_q": r_["eg"][0], "eps_gaap_q_prior": r_["eg"][1], "dil_sh_m": r_["qsh"]}
    uo, ku = r_["util"], r_["kwh"]
    tnote = (" (Transmission Operations a segment of its own from the Q1 2012 release; both columns as this release shows them)"
             if r_["transmission"] else "")
    pr = {
        "quarter": f"Q{q} {fy}", "fy": fy, "q": q, "published": SOURCES[sid]["published"], "source": sid, "release": rel,
        "release_time": SOURCES[sid]["filed"], "raw": raw, "rows": r_["rows"],
        "sales_b": r_["rev"][0], "sales_pct": g1(r_["rev"][1], r_["rev"][0]), "util_pct": g1(uo[1], uo[0]),
        "kwh_pct": g1(ku[1], ku[0]), "eps_q": r_["eo"][0], "eps_q_prior": r_["eo"][1], "eps_pct": g1(r_["eo"][1], r_["eo"][0]),
        "diluted_shares_m": r_["qsh"],
        "sales_note": f"revenue ${r_['rev'][0]:.1f}B vs ${r_['rev'][1]:.1f}B a year earlier (the release, to $0.1 billion)",
        "util_note": f"Utility Operations {m} earnings ${uo[0]:,.0f}M vs ${uo[1]:,.0f}M{tnote}",
        "kwh_note": f"total retail sales {ku[0]:,.0f} vs {ku[1]:,.0f} million KWH",
        "eps_note": f"{m} {usd(r_['eo'][0])} vs {usd(r_['eo'][1])} (GAAP {usd(r_['eg'][0])} vs {usd(r_['eg'][1])})",
        "next_print": nxt, "source_title": SOURCES[sid]["title"],
        "stmt": {"published": SOURCES[qsid]["published"], "source": qsid, **st,
                 "sales_pct": g1(st["rev_prior_m"], st["rev_m"]), "opm": mg(st["oi_m"], st["rev_m"]),
                 "opm_bp": round((mg(st["oi_m"], st["rev_m"]) - mg(st["oi_prior_m"], st["rev_prior_m"])) * 100, 1),
                 "note": (f"revenues ${st['rev_m']:,.0f}M vs ${st['rev_prior_m']:,.0f}M, operating income ${st['oi_m']:,.0f}M vs "
                          f"${st['oi_prior_m']:,.0f}M ({qdoc})")}}
    assert pr["stmt"]["published"] >= pr["published"], (pr["quarter"], "the statements follow the release")
    if q == 4:      # the release's full year, until the 10-K (accepted weeks later)
        rvy, eoy, egy = r_["fy_rev"], r_["fy_eo"], r_["fy_eg"]
        pr["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": eoy[0], "eps_gaap": egy[0],
                           "revenue_usd_b": rvy[0], "diluted_shares_m": r_["fy_sh"],
                           "sales_growth": round((rvy[0] / rvy[1] - 1) * 100, 1),
                           "normalization_note": (f"FY{fy % 100:02d} {m} ${eoy[0]:.2f} (GAAP ${egy[0]:.2f}), revenue ${rvy[0]:.1f}B (to "
                                                  f"$0.1 billion) and {r_['fy_sh']:.0f} million shares from the Q4 {fy} release "
                                                  "until the 10-K")}
    PRINTS.append(pr)
    if dv is not None:
        lab = re.match(r"CASH DIVIDENDS (PAID|DECLARED)", rd).group(1).lower()
        DIV.append({"published": SOURCES[qsid]["published"], "quarterly": dv, "source": qsid,
                    "note": f"${dv:.2f} a quarter, ${dv * 4:.2f} a year: the Q{q} {fy} 10-Q's cash dividends {lab} per share for the quarter"})

# every Q4 release comes weeks before its 10-K (asserted), so its year extends the vintage until then
for (fy, q), r_ in RELD.items():
    if q == 4:
        assert SOURCES[RSID[[a for a, y, qq, *_ in REL if (y, qq) == (fy, 4)][0]]]["published"] < SOURCES[KSID[fy]]["published"]

# the ongoing (operating) EPS each Q4 release prints for its year and the year before (each year from the latest release that prints it)
ONGV = {}
for fy in (2009, 2010, 2011, 2012):
    r_ = RELD[(fy, 4)]
    rid = RSID[[a for a, y, qq, *_ in REL if (y, qq) == (fy, 4)][0]]
    ONGV[fy] = (r_["fy_eo"][0], rid, r_["rows"]["eps_ongoing"])
    ONGV[(fy, "prior")] = (r_["fy_eo"][1], rid, r_["rows"]["eps_ongoing"])
assert ONGV[(2009, "prior")][0] == v_old["eps_normalized"]["2008"], "the Q4 2009 release's 2008 equals the FY2008 vintage's"
ONG = {int(y): (e, v_old["eps_sources"][y], None) for y, e in v_old["eps_normalized"].items()}
V = []
carry = {"eps_gaap": dict(v_old["eps_gaap"]), "revenue": dict(v_old["revenue_usd_b"]), "shares": dict(v_old["diluted_shares_m"]),
         "revenue_sources": dict(v_old["revenue_sources"])}
for fy in (2009, 2010, 2011, 2012):
    ONG[fy - 1] = ONGV[(fy, "prior")]
    ONG[fy] = ONGV[fy]
    v, carry = vintage(fy, ONG, carry)
    V.append(v)
for v_ in V:
    for d_ in ("eps_gaap", "revenue_usd_b", "diluted_shares_m", "revenue_sources", "shares_sources"):
        v_[d_] = dict(sorted(v_[d_].items()))
    for fa in [p["fy_actual"] for p in PRINTS if "fy_actual" in p]:
        if str(fa["fy"]) in v_["eps_normalized"]:
            assert v_["eps_normalized"][str(fa["fy"])] == fa["eps_normalized"], (v_["fy_label"], fa["fy"], "the 10-K year equals the release's")

# ── EPS guides: the ongoing (operating) EPS ranges and points (the company gives no GAAP equivalent) ─────────────────────────────
G, W = [], []


def guide(fy, sid, doc, rng, p, q_, measure="ongoing"):
    g = {"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "eps_guide": rng, "quote": quote(p, q_)}
    if measure != "ongoing":
        g["measure"] = measure
    G.append(g)


RG = {(2009, 4): [(2010, [2.80, 3.20], "AEP reaffirmed its ongoing guidance range for 2010 of between $2.80 and $3.20 per share.")],
      (2010, 1): [(2010, [2.80, 3.20], "AEP reaffirmed its ongoing guidance range for 2010 of between $2.80 and $3.20 per share.")],
      (2010, 2): [(2010, [2.80, 3.20], "AEP reaffirmed its ongoing guidance range for 2010 of between $2.80 and $3.20 per share.")],
      (2010, 3): [(2010, [2.95, 3.05], "AEP narrowed its ongoing earnings guidance range for 2010 to between $2.95 and $3.05 per share")],
      (2010, 4): [(2011, [3.00, 3.20], "AEP reaffirmed its ongoing guidance range for 2011 of between $3.00 and $3.20 per share.")],
      (2011, 1): [(2011, [3.00, 3.20], "AEP reaffirmed its ongoing guidance range for 2011 of between $3.00 and $3.20 per share."),
                  (2012, [3.25, 3.25], "AEP also reaffirmed its 2012 earnings midpoint estimate of $3.25 per share.")],
      (2011, 2): [(2011, [3.00, 3.20], "AEP reaffirmed its ongoing guidance range for 2011 of between $3.00 and $3.20 per share."),
                  (2012, [3.25, 3.25], "The company also reaffirmed its 2012 ongoing earnings midpoint estimate of $3.25 per share.")],
      (2011, 3): [(2011, [3.07, 3.17], "AEP tightened its ongoing earnings guidance range for 2011 to between $3.07 and $3.17 per share "
                                       "from the previous guidance range of between $3.00 and $3.20 per share.")],
      (2012, 4): [(2013, [3.05, 3.25], "Simultaneous with today's earnings release, management established 2013 operating earnings "
                                       "guidance of $3.05 to $3.25 per share.")],
      (2013, 1): [(2013, [3.05, 3.25], "AEP reaffirmed its operating earnings guidance range for 2013 of $3.05 to $3.25 per share.")],
      (2013, 2): [(2013, [3.05, 3.25], "AEP reaffirmed its operating earnings guidance range for 2013 of $3.05 to $3.25 per share.")],
      (2013, 3): [(2013, [3.15, 3.25], "AEP narrowed its operating earnings guidance range for 2013 from $3.05 to $3.25 per share to a "
                                       "range of $3.15 to $3.25 per share.")]}
# the 8-K of 2010-10-19 (first filing of the 2011 range) and the 8-K of 2012-02-21 (first filing of the 2012 range)
gp = path("0000004904-10-000130", "EX-99.1*.rows.txt")
guide(2011, G8K["0000004904-10-000130"], "8-K of 2010-10-19 (Item 7.01, exhibit 99.1)", [3.00, 3.20], gp,
      "The company also is expected to announce it has established an ongoing earnings guidance range for 2011 of between $3.00 and "
      "$3.20 per share.")
gp = path("0000006879-12-000010", "8-K__*.rows.txt")
guide(2012, G8K["0000006879-12-000010"], "8-K of 2012-02-21 (Item 7.01)", [3.05, 3.25], gp,
      "the Company will reaffirm its prior guidance of on-going earnings of $3.05 to $3.25 per share established for the 2012 fiscal "
      "year, as most recently stated in a Press Release issued on February 10, 2012.")
for acc, fy, q, *_ in REL:
    for gfy, rng, q_ in RG.get((fy, q), []):
        guide(gfy, RSID[acc], f"Q{q} {fy} release", rng, RELD[(fy, q)]["p"], q_,
              RELD[(fy, q)]["measure"] if RELD[(fy, q)]["measure"] == "operating" else "ongoing")
# the Q4 2012 release's exhibit 99.2: the 2014 range (a later year; never current in 2010-2013)
acc12 = "0001144204-13-009497"
guide(2014, RSID[acc12], "Q4 2012 release (exhibit 99.2)", [3.15, 3.45], path(acc12, "EX-99.2__*.rows.txt"),
      "The company established its operating earnings guidance range (earnings excluding special items) for 2013 of $3.05 to $3.25 per "
      "share and a 2014 operating earnings guidance range of $3.15 to $3.45 per share supported by an earnings growth rate of 4 percent "
      "to 6 percent.", "operating")
# the 2012 guidance withdrawn (the Q1 2012 release), suspended through the Q3 2012 release
WD = {(2012, 1): "In light of the decision by the Public Utilities Commission of Ohio (PUCO) to terminate the previously approved "
                 "stipulation agreement in February 2012, management is not reaffirming its 2012 ongoing earnings guidance of $3.05 to "
                 "$3.25 per share.",
      (2012, 2): "Our earnings guidance for 2012 remains suspended because of the ongoing Ohio regulatory proceedings,",
      (2012, 3): "Our earnings guidance for 2012 remains suspended because of the ongoing Ohio regulatory proceedings."}
for acc, fy, q, *_ in REL:
    if (fy, q) in WD:
        W.append({"fy": 2012, "published": SOURCES[RSID[acc]]["published"], "source": RSID[acc], "doc": f"Q{q} {fy} release",
                  "quote": quote(RELD[(fy, q)]["p"], WD[(fy, q)])})
# the Q4 2011 release's words on 2012 (no number; the midpoint estimate stands until the 8-K of 2012-02-21)
Q4_11_WORDS = quote(RELD[(2011, 4)]["p"], "AEP will announce its 2012 ongoing earnings guidance, capital spending plans and other "
                    "information during a meeting with financial analysts and investors on Feb. 10 in New York.")
for (fy, q), r_ in RELD.items():
    quote(r_["p"], "Therefore, AEP is not able to provide a corresponding GAAP equivalent for earnings guidance.") if (fy, q) not in (
        (2011, 4), (2012, 1), (2012, 2), (2012, 3)) else None

f["sources"] = {**old["sources"], **SOURCES}
f["history_vintages"] = old["history_vintages"] + V
f["prints"] = old["prints"] + PRINTS
f["eps_guides"] = old["eps_guides"] + sorted(G, key=lambda g: (g["published"], int(g["source"][2:]), g["fy"]))
f["eps_guide_withdrawals"] = W
f["eps_guide_words"] = [{"fy": 2012, "published": SOURCES[RSID["0001144204-12-004270"]]["published"],
                         "source": RSID["0001144204-12-004270"], "doc": "Q4 2011 release", "quote": Q4_11_WORDS}]
f["dividends"] = old["dividends"] + DIV
f["_doc"] = old["_doc"].replace("(2008-2009)", "(2008-2009) and gen_aep_1013.py (2010-2013)")
for k in ("guides", "events", "company_names", "listings", "rule_t", "price_basis", "splits", "distributions", "eps_guide_basis"):
    assert f[k] == old[k]
for k, v in old.items():          # every earlier fact unchanged
    if isinstance(v, list):
        assert f[k][:len(v)] == v, k
    elif isinstance(v, dict) and k != "_doc":
        assert all(f[k][kk] == vv for kk, vv in v.items()), k
out = A.out or os.path.join(REPO, "retro", "facts", "AEP.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_aep_1013.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({k: v for k, v in CHECK.items() if v}, fh, ensure_ascii=False, indent=1)
for p in PRINTS:
    print(p["quarter"], p["published"], p["sales_pct"], p["util_pct"], p["kwh_pct"], p["eps_q"], p["eps_q_prior"], p["stmt"]["published"],
          p["stmt"]["sales_pct"], p["stmt"]["opm_bp"], p.get("fy_actual", {}).get("eps_normalized"))
for v in V:
    print(v["fy_label"], v["published"], v["eps_normalized"])
for g in G:
    print(g["fy"], g["published"], g["doc"], g["eps_guide"])
print(f"wrote {out}: {len(SOURCES)} new sources, {len(V)} vintages, {len(PRINTS)} prints, {len(G)} guides, {len(W)} withdrawals, "
      f"{len(DIV)} dividends; checklist {ck} ({sum(len(s) for s in CHECK.values())} strings)")
