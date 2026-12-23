#!/usr/bin/env python3
"""Extend retro/facts/OXY.json with 2010-2013 (filings that count from 2010-01-01 to 2013-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_oxy.py: each raw figure is read from its own row by label (the row text is kept in the fact), every rate,
margin and change is computed, every quotation is asserted present in its own filing word for word, and a verbatim checklist is written. No
filing after 2013-12-31 is cited. The downloads (keep them outside the repository):

    python3 retro/tools/edgar.py index 797468 <dir>
    python3 retro/tools/edgar.py fetch 797468 <dir> --from 2010-01-01 --to 2013-12-31 --forms 8-K 8-K/A 10-Q 10-K 10-K/A

    python3 -I retro/generators/oxy/gen_oxy_2010.py --filings <dir> [--facts-in <2008-2009 sheet>] [--out retro/facts/OXY.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_oxy_2010.json

--facts-in is the 2008-2009 sheet gen_oxy.py writes; without it the sheet on disk is cut back to its facts of 2008-2009. Either way its
SHA-256 must be the committed 2008-2009 sheet's.
"""
import argparse
import copy
import datetime as dt
import glob
import hashlib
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
_ap.add_argument("--out", default=os.path.join(REPO, "retro", "facts", "OXY.json"))
_ap.add_argument("--check", action="store_true", help="compare with the sheet on disk, write nothing")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT, OLD_END = "2010-01-01", "2013-12-31", "2009-12-31"
OLD_SHA = "7a755b9d7454096d866a70ae406cbe0616a5f645f4be281e389e51aaf3c6059f"
CIK = 797468
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("OXY")
off = chart["meta"]["gmtoffset"]
_q = chart["indicators"]["quote"][0]
PX = {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(): (h, l, c) for t, h, l, c in
      zip(chart["timestamp"], _q["high"], _q["low"], _q["close"]) if h is not None}
FX = retro_tool.split_factor(chart, CUT)                      # Yahoo's factors after the range: its series times this is the price as traded
TDAYS = sorted(PX)
LISTS = ("history_vintages", "prints", "guides", "dividends", "listings", "events", "splits", "distributions", "company_names")
dump = lambda o: json.dumps(o, ensure_ascii=False, indent=1) + "\n"  # noqa: E731


def cut_back(f):
    """The sheet with the facts published by OLD_END only."""
    f = copy.deepcopy(f)
    f["sources"] = {k: s for k, s in f["sources"].items() if s["published"] <= OLD_END}
    for k in LISTS:
        f[k] = [x for x in f[k] if x["published"] <= OLD_END]
    f.pop("deals", None)
    f["price_check_pct"] = {k: v for k, v in f["price_check_pct"].items() if k[:6] in ("FY2005", "FY2006", "FY2008")}
    return f


old = cut_back(json.load(open(A.facts_in or A.out, encoding="utf-8")))
assert hashlib.sha256(dump(old).encode()).hexdigest() == OLD_SHA, "the 2008-2009 facts differ from the committed 2008-2009 sheet"
f = copy.deepcopy(old)
CHECK, TEXT, LAST_ROW = {}, {}, []


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def text(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            raw = fh.read()
        TEXT[p] = (re.sub(r"\s+", " ", raw), raw.split("\n"))
    return TEXT[p]


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    assert re.sub(r"\s+", " ", s) in text(p)[0], (p, s[:140])
    CHECK.setdefault(p, []).append(s)
    return s


def num(t):
    t = t.replace(",", "").replace("$", "").strip()
    if t in ("—", "--", "–", "-", "―"):
        return 0.0
    v = float(t.strip("()"))
    return -v if t.startswith("(") else v


NUM = re.compile(r"^\$?\s*\(?\$?[\d,]*\.?\d+\)?$|^[—–―-]$")


def row(p, label, n, after=None, nth=0):
    """The n figures of the nth row whose first cell matches `label` after the line matching `after` (footnotes and percent changes dropped)."""
    lines, i0 = text(p)[1], 0
    if after:
        i0 = next(i for i, x in enumerate(lines) if re.search(after, x)) + 1
    hits = [x for x in lines[i0:] if "|" in x and re.fullmatch(label, x.split("|")[0].strip())]
    assert len(hits) > nth, (os.path.basename(p), label, after)
    x = re.sub(r"\s+", " ", hits[nth]).strip()
    v = [num(c) for c in (c.strip() for c in x.split("|")[1:]) if NUM.match(c)]
    assert len(v) == n, (os.path.basename(p), x, v, n)
    CHECK.setdefault(p, []).append(x)
    LAST_ROW.append(x)
    return v


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): at or after 16:00 ET, the next trading day."""
    t = dt.datetime.fromisoformat(ROWS[acc][1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, " + ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session")
    assert START <= day <= CUT, acc
    return day, when


def src(acc, title, supports):
    sid = f"OX{max(int(k[2:]) for k in f['sources']) + 1}"
    day, when = pub(acc)
    f["sources"][sid] = {"published": day, "filed": when, "title": title,
                         "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


sp = lambda s: f["sources"][s]["published"]  # noqa: E731
pct1 = lambda a, b: round((b / a - 1) * 100, 1) + 0.0          # noqa: E731   + 0.0: no "-0.0"
usd = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"  # noqa: E731
mil = lambda v: f"${v:,.0f}M" if v >= 0 else f"$({-v:,.0f})M"  # noqa: E731
NAME = "Occidental Petroleum Corporation"
exhibit = lambda acc, k: path(acc, f"EX-99.{k}__*.rows.txt")  # noqa: E731

# ── the quarterly prints: the earnings releases (8-K exhibits 99.1 to 99.3), each figure against the year-ago quarter as the release shows it ──
PR = []
NEXT = {1: "Q2 print (late July)", 2: "Q3 print (late October)", 3: "Q4 and full-year print (late January)", 4: "Q1 print (late April)"}
PRODUCTION = r"^SUMMARY OF OPERATING STATISTICS - PRODUCTION"       # not the table of sales volumes beside it
CORE_LIST = {  # the year's significant items, every line of the release's list (the one-off test of the section's EPS rule)
    2009: ["Asset impairments | 170 | 599", "Rig contract terminations | 8 | 58", "Railcar leases | 15 | -", "Severance accruals | 40 | -", "Tax effect of pre-tax adjustments | (77) | (238)",
           "Discontinued operations, net ** | 12 | (18)"],
    2010: ["Asset impairments | 275 | -", "Benefit from foreign tax credit carry-forwards | (80) | -", "Tax effect of pre-tax adjustments | (100) | (22)", "Discontinued operations, net ** | 39 | 236"],
    2011: ["Libya exploration write-off | 35 | -", "Gain on sale of Colombia pipeline interest | (22) | -", "Foreign tax | 29 | -", "Premium on debt extinguishments | 163 | -",
           "State income tax charge | 33 | -", "Tax effect of pre-tax adjustments | (50) | (100)", "Discontinued operations, net ** | (131) | 39"],
    2012: ["Asset impairments and related items | 1,731 | -", "Litigation reserves | 20 | -", "Tax effect of pre-tax adjustments | (636) | (50)", "Discontinued operations, net ** | 37 | (131)"]}


def prt(acc, q, fy, cash, fya=None):
    p, sc, p3 = (exhibit(acc, k) for k in (1, 2, 3))
    quarter, n = f"Q{q} {fy}", 2 if q == 1 else 4
    sid = src(acc, f"Occidental {quarter} results (8-K exhibits 99.1 to 99.3)", f"{quarter}: net sales, chemical net sales, production, pre-tax income, core results per share, cash and debt")
    day, when = f["sources"][sid]["published"], f["sources"][sid]["filed"]
    m_ = re.search(r"(?:For Immediate Release: |LOS ANGELES, )(\w+) (\d+), (\d{4})", text(p)[0])
    assert m_, (acc, "release date")
    k0 = len(LAST_ROW)
    rev, chem = row(p, "Net [Ss]ales", n), row(p, "Chemical", n)
    prod = row(p, r"Total Worldwide Production - MBOE|Barrels of Oil Equivalent \(MBOE\)", n, after=PRODUCTION)
    pt = row(p3, "Pre-tax income", 3 if q == 1 else 5)                 # the quarter, the quarter before, the year-ago quarter, the year, the year before
    sh = row(p, "DILUTED", n)
    own = any(re.match(r"Total Debt \|", x) for x in text(p3)[1])      # to Q4 2010 the schedule totals debt; then one line holds all of it
    debt = row(p3, "Total Debt" if own else r"Long-Term Debt \(including (short-term borrowings|current maturities)\)", 2)[0]
    gaap = row(p, "Income from continuing operations", n, after=r"^DILUTED EARNINGS PER COMMON SHARE")
    core = row(p, "TOTAL CORE RESULTS", 4)
    e, e0 = core[1], core[3]
    assert abs(core[0] / sh[0] - e) < 0.02, (quarter, "core results over diluted shares")
    quote(sc, cash[1])
    m, m0 = pt[0] / rev[0] * 100, pt[2] / rev[1] * 100
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "release": f"{m_[1][:3]} {m_[2]}", "release_time": when, "source": sid,
         "raw": {"rev_m": rev[0], "rev_prior_m": rev[1], "pretax_m": pt[0], "pretax_prior_m": pt[2], "prod_mboed": prod[0], "prod_prior_mboed": prod[1],
                 "chem_m": chem[0], "chem_prior_m": chem[1]}, "rows": None,
         "sales_b": round(rev[0] / 1000, 3), "sales_pct": pct1(rev[1], rev[0]), "prod_pct": pct1(prod[1], prod[0]), "chem_pct": pct1(chem[1], chem[0]),
         "pretax_margin": round(m + 0.0, 2), "pretax_margin_prior": round(m0 + 0.0, 2), "margin_bp": round((m - m0) * 100 + 0.0, 1),
         "eps_q": e, "eps_q_prior": e0, "eps_pct": pct1(e0, e), "diluted_shares_m": sh[0], "cash_b": cash[0], "debt_note": f"total debt ${debt / 1e3:.3f}B",
         "rev_note": f"net sales ${rev[0]:,.0f}M vs ${rev[1]:,.0f}M a year earlier",
         "prod_note": f"production {prod[0]:,.0f} thousand BOE a day vs {prod[1]:,.0f}" + (", continuing operations" if (fy, q) >= (2010, 4) else ""),
         "chem_note": f"chemical net sales ${chem[0]:,.0f}M vs ${chem[1]:,.0f}M",
         "eps_note": f"core results per diluted share {usd(e)} vs {usd(e0)} (GAAP from continuing operations {usd(gaap[0])} vs {usd(gaap[1])})", "next_print": NEXT[q]}
    if fya is not None:
        assert q == 4
        tot = row(p3, "Total", 5, after=r"^Pre-tax income")            # reported income taxes, the same table
        cy = row(p, "TOTAL CORE RESULTS", 4, nth=1)
        cx = row(p, "CAPITAL EXPENDITURES", 4)
        cf = row(p3, "Cash Flow from Operations", 2)
        for s in CORE_LIST[fy]:
            quote(p, s)
        assert 0.5 < gaap[2] / cy[1] < 2, (fy, "far from the AAPL FY2002 test and its mirror")
        fl = f"FY{fy % 100:02d}"
        d["fy_actual"] = {
            "fy": fy, "fy_label": fl, "eps": cy[1], "restates": {str(fy - 1): cy[3]}, "eps_basis": "core results per diluted share", "revenue_usd_b": round(rev[2] / 1000, 6),
            "diluted_shares_m": sh[2], "margin": round(pt[3] / rev[2] * 100, 2), "margin_note": f"{fl} pre-tax income {mil(pt[3])} / net sales ${rev[2]:,.0f}M ({quarter} release)",
            "tax_rate": round(tot[3] / pt[3], 4), "tax_note": f"{fl} income taxes ${tot[3]:,.0f}M / pre-tax {mil(pt[3])} ({quarter} release)",
            "sales_growth": pct1(rev[3], rev[2]), "prod": prod[2], "prod_pct": pct1(prod[3], prod[2]), "chem": chem[2], "chem_pct": pct1(chem[3], chem[2]),
            "cash_b": cash[0], "fcf_b": round((cf[0] - cx[2]) / 1000, 3),
            "fcf_note": f"operating cash flow ${cf[0]:,.0f}M, as rounded there, less capital expenditures ${cx[2]:,.0f}M ({quarter} release)",
            "note": f"core results of {usd(cy[1])} a diluted share (GAAP {usd(gaap[2])} from continuing operations); {fy - 1} at the {usd(cy[3])} of the same table" + fya}
    d["rows"] = LAST_ROW[k0:]
    PR.append(d)
    return sid


A409 = "0000797468-10-000002"
A410 = "0000797468-11-000005"
ACC = {}
for acc, q, fy, cash, fya in (
        (A409, 4, 2009, (1.2, "to $1.2 billion at December 31."), " (two cents of rounding and share count, no change of basis)"),
        ("0000797468-10-000033", 1, 2010, (1.9, "to $1.9 billion at March 31."), None),
        ("0000797468-10-000082", 2, 2010, (2.3, "to $2.3 billion at June 30."), None),
        ("0000797468-10-000102", 3, 2010, (2.1, "to $2.1 billion at September 30."), None),
        (A410, 4, 2010, (2.6, "to $2.6 billion at December 31."), ", now without the Argentine operations, moved to discontinued operations in this release"),
        ("0000797468-11-000034", 1, 2011, (2.1, "to $2.1 billion at March 31."), None),
        ("0000797468-11-000079", 2, 2011, (2.0, "a $2.0 billion cash balance at June 30."), None),
        ("0000797468-11-000095", 3, 2011, (4.0, "a $4.0 billion cash balance at September 30."), None),
        ("0000797468-12-000002", 4, 2011, (3.8, "a $3.8 billion cash balance at December 31."), ""),
        ("0001104659-12-028819", 1, 2012, (3.8, "a $3.8 billion cash balance at March 31."), None),
        ("0000797468-12-000062", 2, 2012, (4.4, "a $4.4 billion cash balance at June 30."), None),
        ("0000797468-12-000083", 3, 2012, (3.8, "a $3.8 billion cash balance at September 30."), None),
        ("0000797468-13-000004", 4, 2012, (1.6, "a $1.6 billion cash balance at December 31."), ""),
        ("0000797468-13-000025", 1, 2013, (2.1, "a $2.1 billion cash balance at March 31."), None),
        ("0000797468-13-000075", 2, 2013, (3.1, "our cash balance was $3.1 billion at June 30."), None),
        ("0000797468-13-000103", 3, 2013, (3.8, "our cash balance was $3.8 billion at September 30."), None)):
    if fy == 2009:                                 # 2008's $8.94 against the $8.95 of the release a year before
        fya = " ($8.95 as first published)"
    prt(acc, q, fy, cash, fya)
    ACC[f"Q{q} {fy}"] = acc
Q = {p["quarter"]: p for p in PR}
f["prints"] += PR
FA = {y: Q[f"Q4 {y}"]["fy_actual"] for y in (2009, 2010, 2011, 2012)}
assert [(a["eps"], *a["restates"].values()) for a in FA.values()] == [(3.78, 8.94), (5.72, 3.92), (8.39, 5.72), (7.09, 8.39)]
assert [p["fy_actual"]["eps"] for p in old["prints"] if p.get("fy_actual")] == [5.25, 8.95]

# ── history vintages: the FY2009-FY2012 10-Ks, the ten fiscal years to the latest one, each year from the latest filing that reports it ──
VV = "Volatile global and local commodity pricing strongly affects Occidental’s results of operations."
CS = {2009: "Occidental’s financial results typically correlate closely to the prices it obtains for its products.",
      2011: "Occidental’s financial results correlate closely to the prices it obtains for its products, particularly oil and gas.",
      2012: "Occidental’s financial results correlate closely to the prices it obtains for its products, particularly oil and, to a lesser extent, natural gas and its chemical products."}
CS[2010] = CS[2009]
prev = old["history_vintages"][-1]
assert not prev["eps_first_excluded"] and prev["pe_window_start"] is None
PRODL = {2009: r"Total Production \(MBOE\) \(b\)", 2010: r"Total Production from Continuing Operations \(MBOE\)", 2011: r"Total Production \(MBOE\) \(a,c\)",
         2012: r"Total Production \(MBOE\) \(a,c\)"}


def vintage(acc, fy):
    global prev
    p, k, fl, y, y0 = path(acc, "10-K__*.rows.txt"), f"FY{fy}", f"FY{fy % 100:02d}", str(fy), str(fy - 1)
    sid, q4 = src(acc, f"{NAME} {k} 10-K", f"history vintage {k} ({fy - 4}-{fy}); the dividend; the 'why'"), Q[f"Q4 {fy}"]
    a, yrs = q4["fy_actual"], [str(fy - i) for i in range(5)]
    rev = dict(zip(yrs, row(p, "Net sales", 5)))
    sh = dict(zip(yrs, row(p, "Total diluted weighted average common shares", 3)))
    eps = {y: a["eps"], **a["restates"]}
    o = {}
    for name, new, was, s in (("eps_normalized", eps, "eps_sources", q4["source"]), ("revenue_usd_b", {t: round(x / 1e3, 6) for t, x in rev.items()}, "revenue_sources", sid),
                              ("diluted_shares_m", sh, "shares_sources", sid)):
        o[name], o[was] = {}, {}
        for t in [str(t) for t in range(fy - 9, fy + 1)]:
            o[name][t], o[was][t] = (new[t], s) if t in new else (prev[name][t], prev[was][t])
    pt = row(p, r"(?i)income before income taxes and other items", 3)
    tx = [abs(x) for x in row(p, "Provision for domestic and foreign income taxes", 3)]
    cf = row(p, "Net cash provided by operating activities", 3)[0]
    cx = -row(p, "Capital expenditures", 5)[0]                    # Item 6; the cash-flow statement prints the same figure
    ca = row(p, "Cash and cash equivalents", 2)[0]
    g = {lab: row(p, lab, 3)[:2] for lab in ("Oil and Gas", "Chemical")}
    m = row(p, r"(Midstream, Marketing and Other|Midstream and Marketing)( \([a-z]\))?", 3)[:2]
    el = row(p, r"Eliminations \(a\)", 3)[:2]
    g["Midstream and marketing, net of eliminations"] = [rev[t] - g["Oil and Gas"][i] - g["Chemical"][i] for i, t in enumerate((y, y0))]
    assert all(abs(g["Midstream and marketing, net of eliminations"][i] - m[i] - el[i]) < 1.5 for i in (0, 1)), fy
    pr = row(p, PRODL[fy], 3)
    assert (rev[y], sh[y], g["Chemical"][0]) == (round(a["revenue_usd_b"] * 1e3, 3), a["diluted_shares_m"], a["chem"]), (fy, "the release and the 10-K agree")
    assert not re.search(r"cyclical|commodit(y|ies) business", text(p)[0], re.I), sid
    argentina = {2009: "", 2010: "; 2009 and 2010 without the Argentine operations (discontinued), the years before with them"}.get(
        fy, "; from 2009 without the Argentine operations (discontinued), the years before with them")
    basic = f"{fy - 9}-2004 on basic shares, the only per-share figure published, from 2005 on diluted shares" if fy - 9 < 2004 else \
        "2004 on basic shares, the only per-share figure published, from 2005 on diluted shares" if fy - 9 == 2004 else "on diluted shares"
    es = sorted(set(o["eps_sources"].values()), key=lambda s: -int(s[2:]))
    vv = {"company": NAME, "exchange": "NYSE", "business_line": prev["business_line"], "margin_signal_name": "Pre-tax margin change", **o, "eps_excluded": {},
          "eps_first_excluded": {}, "published": sp(sid), "sources": [sid] + es,
          "note_sources": sorted(({s for w in ("revenue_sources", "shares_sources") for s in o[w].values()}) - {sid, *es}, key=lambda s: -int(s[2:])),
          "fy_label": fl, "pe_window_start": None, "prev_fy_margin": round(pt[0] / rev[y] * 100, 2),
          "prev_fy_margin_note": f"{fl} income before taxes and other items {mil(pt[0])} / net sales ${rev[y]:,.0f}M ({k} 10-K)",
          "tax_rate": round(tx[0] / pt[0], 4), "tax_note": f"{fl} income taxes ${tx[0]:,.0f}M / pre-tax {mil(pt[0])} ({k} 10-K)",
          "prev_fy_sales_growth": pct1(rev[y0], rev[y]), "prev_fy_prod": pr[0], "prev_fy_prod_pct": pct1(pr[1], pr[0]), "prev_fy_chem": g["Chemical"][0],
          "prev_fy_chem_pct": pct1(g["Chemical"][1], g["Chemical"][0]), "franchise_source": f"{k} 10-K", "last_eps_basis": "core results per diluted share",
          "cash_b": round(ca / 1e3, 3), "fcf_b": round((cf - cx) / 1e3, 3), "fcf_label": fl,
          "fcf_note": f"operating cash flow ${cf:,.0f}M less capital expenditures ${cx:,.0f}M ({k} 10-K)",
          "groups": [[lab, round(v[0] / 1e3, 6), pct1(v[1], v[0])] for lab, v in g.items()], "groups_basis": f"{fl} net sales by segment ({k} 10-K)",
          "kind": "DURABLE", "why": f"'{quote(p, VV)}' '{quote(p, CS[fy])}' (the {k} 10-K's own words; it does not call its business or its markets cyclical, so DURABLE, the MU rule)",
          "normalization": "the company's earnings per share excluding significant items ('earnings before special items', then 'core earnings' or 'core results'), each year from the "
                           f"latest filing that prints it per share (the ACN, XOM and COP rule): {basic}{argentina}; each year from 2009 was tested for one-offs on its own Q4 release"}
    if fy >= 2011:
        assert "cloud" not in text(p)[0].lower(), p
        vv["cloud_words"] = f"the {k} 10-K does not contain the word 'cloud'"
    f["history_vintages"].append(vv)
    prev = vv
    return p, sid


K09, S09 = vintage("0000797468-10-000020", 2009)
K10, S10 = vintage("0000797468-11-000026", 2010)
K11, S11 = vintage("0000797468-12-000016", 2011)
K12, S12 = vintage("0000797468-13-000011", 2012)

# ── the outlooks in the releases and their filed remarks (8-K exhibits 99.1 and 99.2): production and chemical segment earnings, display only ──
U_P = "a volume outlook, no input of method r2 (the XOM production rule)"
U_C = "one segment's earnings, no input of method r2 (the MSFT segment rule)"
assert {g["unused"] for g in old["guides"]} == {U_P, U_C}


def outlook(quarter, items):
    for kind, fy, q, s, *ex in items:
        k = ex[0] if ex else 2
        f["guides"].append({"fy": fy, "q": q, "kind": kind, "published": Q[quarter]["published"], "source": Q[quarter]["source"], "doc": f"{quarter} {'remarks' if k == 2 else 'release'}",
                            "display": quote(exhibit(ACC[quarter], k), s), "unused": U_P if kind == "production" else U_C})


CHM = "The chemical segment "
outlook("Q4 2009", [("production", 2010, None, "We expect the 2010 production to increase by 5 percent to 8 percent.", 1),
                    ("production", 2010, 1, "We expect oil and gas sales volumes to increase from the reformatted fourth quarter 2009 amount of 722,000 BOE/day to about 730,000 to 740,000 "
                     "BOE/day at about current oil prices."),
                    ("chemical", 2010, 1, "Chemical earnings for the first quarter are expected to be in the range of $30 million to $50 million.")])
outlook("Q1 2010", [("production", 2010, 2, "We expect oil and gas sales volumes to be in the range of 750,000 to 760,000 BOE/day at about current oil prices, with production slightly "
                     "above these levels."), ("chemical", 2010, 2, "chemical segment is expected to provide about $80 million of earnings in the second quarter.")])
outlook("Q2 2010", [("production", 2010, 3, "We expect oil and gas production and sales volumes to be in the range of 750,000 to 760,000 BOE/day at about current oil prices."),
                    ("chemical", 2010, 3, CHM + "is expected to provide earnings for the third quarter of about $125 million.")])
outlook("Q3 2010", [("production", 2010, 4, "We expect oil and gas production and sales volumes to be in the range of 760,000 to 770,000 BOE/day at third quarter average oil prices."),
                    ("chemical", 2010, 4, CHM + "is expected to provide earnings for the fourth quarter of $100 to $120 million.")])
outlook("Q4 2010", [("production", 2011, 1, "We expect the first quarter oil and gas production volumes to be between 740,000 and 750,000 BOE/day at fourth quarter average oil prices "
                     "of $85.00 WTI."), ("chemical", 2011, 1, CHM + "is expected to provide earnings for the first quarter of about $125 million.")])
outlook("Q1 2011", [("production", 2011, 2, "Total sales volumes are expected to be about 725,000 BOE per day, which do not include any volumes from Iraq or Libya."),
                    ("chemical", 2011, 2, CHM + "second quarter earnings are expected to be comparable to the first quarter.")])
outlook("Q2 2011", [("production", 2011, 3, "Including this lifting, we expect sales volumes to be about 725,000 BOE per day at $95 WTI."),
                    ("chemical", 2011, 3, CHM + "third quarter earnings are expected to moderate to about $225 million, mostly due to seasonal factors.")])
outlook("Q3 2011", [("production", 2011, 4, "At quarter-end prices, we expect total production to increase to around 745,000 BOE per day as a result of the 3,000 to 4,000 BOE per day per "
                     "month coming from domestic production."),
                    ("chemical", 2011, 4, CHM + "fourth quarter earnings, which are historically the weakest quarter, are expected to be about $100 million.")])
outlook("Q4 2011", [("production", 2012, None, "If the production growth rate continued at a comparable pace in the second half of the year, our year-over-year average domestic production "
                     "growth would be between 8 and 10 percent in 2012."),
                    ("production", 2012, 1, "At current prices, we expect total first quarter sales volumes to be comparable to the fourth quarter of 2011 volumes, depending on the scheduling "
                     "of liftings."), ("chemical", 2012, 1, CHM + "first quarter earnings are expected to be about $165 million with seasonal demand improvement expected in the second "
                                       "and third quarters.")])
outlook("Q1 2012", [("production", 2012, 2, "We expect our domestic production to grow by 3,000 to 4,000 barrels per day each month from the current quarterly average"),
                    ("chemical", 2012, 2, CHM + "second quarter earnings are estimated to be about $175 million.")])
outlook("Q2 2012", [("production", 2012, 3, "Over the past year, we have generally achieved our 6,000 to 8,000 barrel a day quarter-over-quarter domestic production increase. We expect that we "
                     "will achieve the high end of this range of increase through the rest of the year"),
                    ("chemical", 2012, 3, CHM + "third quarter earnings are estimated to be about $175 million.")])
outlook("Q3 2012", [("production", 2012, 4, "Over the past year, we have achieved our goal of increasing domestic production by 6,000 to 8,000 barrels equivalent per day quarter-over-quarter. "
                     "We expect our fourth quarter oil production to grow by about this much."),
                    ("chemical", 2012, 4, "We estimate fourth quarter earnings will be about $140 million, or slightly lower than the third quarter.")])
outlook("Q4 2012", [("production", 2013, None, "Domestically, we expect oil production for all of 2013 to grow by about 8 percent to 10 percent from the 2012 average."),
                    ("production", 2013, 1, "Internationally, at current prices we expect production to be lower in the first quarter due to a planned turnaround in Qatar."),
                    ("chemical", 2013, 1, CHM + "first quarter 2013 earnings are expected to be about $150 million.")])
outlook("Q1 2013", [("production", 2013, 2, "Internationally, excluding Iraq, at current prices we expect production to be higher in the second quarter, back to around the fourth quarter of 2012 "
                     "levels, with the increase coming mainly from the resumption of production in Qatar."),
                    ("chemical", 2013, 2, CHM + "second quarter 2013 earnings are expected to be about $170 million")])
outlook("Q2 2013", [("production", 2013, 3, "we expect that our second half average domestic oil production will be about 6,000 to 8,000 barrels a day higher than the first half average"),
                    ("chemical", 2013, 3, "We expect third quarter 2013 earnings to improve to approximately $170 million")])
outlook("Q3 2013", [("production", 2013, 4, "Internationally, we expect total production to be about flat in the fourth quarter of the year compared to the third quarter volumes"),
                    ("chemical", 2013, 4, "We expect fourth quarter 2013 earnings to decline to approximately $100 million")])
f["guides"].sort(key=lambda g: (g["published"], g["fy"], g["q"] or 0, g["kind"]))

# ── dividends and repurchases, dated records: each rate from the first filing read that states it ──
A8D = "0000797468-10-000126"
SQ2 = src("0000797468-10-000098", "Occidental Q2 2010 10-Q", "dividends declared")
S8D = src(A8D, "Occidental 8-K: sale of the Argentine operations, purchases, dividend increase (Items 7.01 and 8.01, exhibit 99.1)", "dividend rate; a pending sale and purchases")
assert row(path("0000797468-10-000098", "10-Q__*.rows.txt"), "DIVIDENDS PER COMMON SHARE", 4)[0] == 0.38
P8D = path(A8D, "EX-99.1__*.rows.txt")
C95 = "Occidental has had a 95 million share authorization in place since 2008 for its share repurchase program"
C95B = "Occidental has had a 95 million share repurchase program authorized since 2008"
rec = lambda sid, q, note, cap: {"published": sp(sid), "source": sid, "quarterly": q, "note": note, "capital": cap}  # noqa: E731
dq = lambda p, s: "'" + quote(p, s) + "'"  # noqa: E731
f["dividends"] += [
    rec(S09, 0.33, "$0.33 a quarter: " + dq(K09, "On February 11, 2010, a quarterly dividend of $0.33 per share ($1.32 on an annualized basis) was declared on the common stock"),
        f"dividend $0.33 a quarter; {dq(K09, C95)}"),
    rec(SQ2, 0.38, "$0.38 a quarter: declared in the second quarter (Q2 2010 10-Q)", "dividend raised to $0.38 a quarter; a repurchase program of 95 million shares"),
    rec(S8D, 0.46, "$0.46 a quarter: " + dq(P8D, "the Board has agreed to increase our common dividend rate by 21 percent from 38 cents per quarter to 46 cents per quarter effective with the "
        "April 15th payment."), "dividend to rise to $0.46 a quarter, the formal declaration due in February; a repurchase program of 95 million shares"),
    rec(S10, 0.46, "$0.46 a quarter: " + dq(K10, "On February 10, 2011, a quarterly dividend of $0.46 per share ($1.84 on an annualized basis) was declared on the common stock"),
        f"dividend $0.46 a quarter; {dq(K10, C95)}"),
    rec(S11, 0.54, "$0.54 a quarter: " + dq(K11, "On February 9, 2012, a quarterly dividend of $0.54 per share was declared on the common stock"),
        f"dividend raised to $0.54 a quarter; {dq(K11, C95B)}"),
    rec(S12, 0.64, "$0.64 a quarter: " + dq(K12, "On February 14, 2013, a quarterly dividend of $0.64 per share was declared on the common stock"),
        f"dividend raised to $0.64 a quarter; {dq(K12, C95B)}")]

# ── sales, purchases, the Abu Dhabi project and the strategic review: text only, each from the first filing that makes it public ──
ASH, ASR = "0000797468-11-000003", "0000797468-13-000100"
SSH = src(ASH, "Occidental 8-K: selected for the Shah gas field, Abu Dhabi (Items 7.01 and 8.01)", "a new project")
SSR = src(ASR, "Occidental 8-K: initial phase of the strategic review (Item 8.01, exhibit 99.1)", "planned sales")
deal = lambda sid, t: {"published": sp(sid), "source": sid, "text": t}  # noqa: E731
f["deals"] = [
    deal(S8D, "pending, in no figure: " + dq(path(A8D, "8-K__*.rows.txt"), "it had executed an agreement with a subsidiary of China Petrochemical Corporation (Sinopec) to sell Occidental’s "
         "Argentine oil and gas operations for after-tax proceeds of approximately $2.5 billion.") + "; " + dq(P8D, "it had executed agreements to purchase oil and gas properties in South "
         "Texas and North Dakota for about $3.2 billion.")),
    deal(SSH, "a project, in no figure: " + dq(path(ASH, "8-K__*.rows.txt"), "Under the terms of the new agreement in principle, Oxy will hold a 40-percent participating interest in a 30-year "
         "contract.") + " (the Shah gas field, Abu Dhabi); the sale of the Argentine operations is pending"),
    deal(Q["Q4 2010"]["source"], "the Argentine operations are in discontinued operations from this release, the sale pending: " + dq(exhibit(A410, 2), "we anticipate the Argentina and South "
         "Texas transactions to close by the end of this quarter.")),
    deal(Q["Q1 2011"]["source"], "completed: " + dq(exhibit(ACC["Q1 2011"], 1), "The first quarter of 2011 includes a $144 million after-tax gain from the sale of the Argentina operations.")
         + " (in discontinued operations, out of core results)"),
    deal(SSR, "planned, in no figure: " + dq(path(ASR, "EX-99.1__*.rows.txt"), "Pursue the sale of a minority interest in the Middle East/North Africa operations in a financially efficient "
         "manner.") + " " + dq(path(ASR, "EX-99.1__*.rows.txt"), "Pursue strategic alternatives for select Midcontinent assets, including oil and gas interests in the Williston Basin, Hugoton "
                               "Field, Piceance Basin and other Rocky Mountain assets."))]
f["deals"].sort(key=lambda x: x["published"])


# ── the price series against the 10-Ks' own price tables ──
def price_check(p, ys, closes=()):
    """the largest gap in %; a year in `closes` is tabulated on closing prices (the FY2010 10-K's 2010: all eight figures equal the closes)"""
    worst = 0
    for i, y in enumerate(ys):
        hi, lo = row(p, "High", 4, nth=i), row(p, "Low", 4, nth=i)
        for q in range(4):
            ds = [d for d in TDAYS if d[:4] == str(y) and (int(d[5:7]) - 1) // 3 == q]
            a, b = (2, 2) if y in closes else (0, 1)
            worst = max(worst, abs(max(PX[d][a] for d in ds) * FX / hi[q] - 1), abs(min(PX[d][b] for d in ds) * FX / lo[q] - 1))
    return round(worst * 100, 2)


f["price_check_pct"].update({"FY2010 10-K, 2010 (closing prices) and 2009": price_check(K10, (2010, 2009), (2010,)), "FY2012 10-K, 2012 and 2011": price_check(K12, (2012, 2011))})
print("largest gap between Yahoo's quarterly highs and lows, as traded, and the 10-Ks', %:", f["price_check_pct"])
quote(K12, "New York Stock Exchange")

assert dump(cut_back(f)) == dump(old), "an earlier fact changed"
f["_doc"] = old["_doc"]
js = dump(f)
json.dump(CHECK, open(os.path.join(SP, "checklist_oxy_2010.json"), "w"), ensure_ascii=False, indent=1)
if A.check:
    same = open(A.out, encoding="utf-8").read() == js
    print("identical" if same else "DIFFERS")
    sys.exit(0 if same else 1)
with open(A.out, "w", encoding="utf-8") as fh:
    fh.write(js)
for p in PR:
    print(p["quarter"], p["published"], p["release"], p["sales_b"], p["sales_pct"], "prod", p["raw"]["prod_mboed"], p["prod_pct"], "chem", p["chem_pct"], "m", p["pretax_margin"],
          p["margin_bp"], "eps", p["eps_q"], p["eps_q_prior"], p["eps_pct"], p["diluted_shares_m"], p["cash_b"], p["debt_note"])
for v in f["history_vintages"][-4:]:
    print(v["published"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["groups"], v["prev_fy_margin"], v["tax_rate"], v["fcf_b"], v["prev_fy_prod"], v["prev_fy_prod_pct"],
          v["prev_fy_chem_pct"], v["cash_b"], v["sources"], v["note_sources"])
for d in f["dividends"][-6:]:
    print(d["published"], d["quarterly"])
for d in f["deals"]:
    print(d["published"], d["text"][:90])
