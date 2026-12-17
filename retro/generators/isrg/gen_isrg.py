#!/usr/bin/env python3
"""Generate retro/facts/ISRG.json (2008-2009) from Intuitive Surgical, Inc.'s own filings (edgar.py's converted documents).

Intuitive Surgical, Inc. (Nasdaq: ISRG, CIK 1035267). Every raw figure is read from its labelled row of a named table of its own filing
(the converted HTML rows: the FY2003-FY2008 10-Ks, every earnings release); the row text is kept in the fact and written to the
verbatim checklist. Every rate, margin, change and rule-T value is computed, never typed; every quoted sentence is asserted present in
its own filing word for word and written to the verbatim checklist (retro/tools/verbatim.py). Only filings accepted on or before
2009-12-31 are read. The downloads (keep them outside the repo, e.g. in the session scratchpad):

    python3 retro/tools/edgar.py index 1035267 <dir>
    python3 retro/tools/edgar.py fetch 1035267 <dir> --from 2000-06-01 --to 2006-09-30 --forms 10-K 10-K405 10-K/A 424B4
    python3 retro/tools/edgar.py fetch 1035267 <dir> --from 2004-10-01 --to 2006-09-30 --forms 8-K
    python3 retro/tools/edgar.py fetch 1035267 <dir> --from 2006-10-01 --to 2010-01-20 --forms 8-K 8-K/A 10-Q 10-K 10-K/A

    python3 -I retro/generators/isrg/gen_isrg.py --filings <dir> [--out retro/facts/ISRG.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_isrg.json

Later batches append to the sheet with their own generator (gen_isrg_1013.py and on), asserting every fact written here unchanged.
"""
import argparse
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
_ap.add_argument("--out")
_ap.add_argument("--checklist")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
CUT = "2009-12-31"
CIK = 1035267
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("ISRG")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK = {}
TEXT = {}


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def text(p):
    if p not in TEXT:
        with open(p, encoding="utf-8") as fh:
            raw = fh.read()
        TEXT[p] = (re.sub(r"\s+", " ", raw), raw.splitlines())
    return TEXT[p]


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    assert re.sub(r"\s+", " ", s) in text(p)[0], (os.path.basename(p), s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def num(t):
    t = t.replace(",", "").replace("$", "").replace("%", "").rstrip("*").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


def cells(line):
    line = re.sub(r"\(([\d.,]+) \| \)%?", r"(\1)", line)
    return [c.strip() for c in line.split("|")]


NUMCELL = re.compile(r"^\(?-?[\d,]*\.?\d+\)?%?$|^[—–-]%?$")


def row(p, label, anchor=None, n=None, nth=1, keep_pct=False):
    """The nth row of a converted HTML filing whose first cell matches `label` (a regex), at or after the first line matching
    `anchor`, whose other cells are numbers (footnote markers dropped); returns (numbers, the row's text)."""
    lines = text(p)[1]
    i = 0 if anchor is None else next(k for k in range(len(lines)) if re.search(anchor, lines[k]))
    seen = 0
    for k in range(i, len(lines)):
        cs = cells(lines[k])
        rest = [c for c in cs[1:] if c and not re.fullmatch(r"\(\d\)", c)]
        if re.fullmatch(label, cs[0]) and rest and all(NUMCELL.match(c) for c in rest):
            vals = [num(c) for c in rest if keep_pct or not c.endswith("%")]
            if n is None or len(vals) == n:
                seen += 1
                if seen == nth:
                    CHECK.setdefault(p, []).append(lines[k])
                    return vals, lines[k]
    raise AssertionError((os.path.basename(p), label, anchor, nth))


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
    return day, t


def filed(acc):
    d, t = pub(acc)
    when = ("after the close" if (t.hour, t.minute) >= (16, 0) else "before the open" if (t.hour, t.minute) < (9, 30)
            else "during the session")
    return f"accepted {t.strftime('%Y-%m-%d %H:%M')} ET, {when}" + (f"; counts from {d}, public before the open of that day" if d != t.date().isoformat() else "")


def url(acc):
    return f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt"


pct = lambda a, b: round((a / b - 1) * 100 + 0.0, 1)
mgn = lambda a, b: round(a / b * 100, 2)

# ── sources ──────────────────────────────────────────────────────────────────
TENK = {2003: "0001193125-04-040493", 2004: "0001193125-05-052547", 2005: "0001193125-06-055046", 2006: "0001193125-07-032981",
        2007: "0001193125-08-031448", 2008: "0001193125-09-021360"}
REL = {"Q2 2007": "0001193125-07-158221", "Q3 2007": "0001193125-07-221276", "Q4 2007": "0001193125-08-016932",
       "Q1 2008": "0001193125-08-083670", "Q2 2008": "0001193125-08-155275", "Q3 2008": "0001193125-08-211632",
       "Q4 2008": "0001193125-09-009708", "Q1 2009": "0001193125-09-080209", "Q2 2009": "0001193125-09-153116",
       "Q3 2009": "0001193125-09-210349"}
PRELIM = "0001193125-09-002545"      # the 8-K of 2009-01-07: preliminary Q4 2008 revenue and the 2009 revenue expectation
BUYBACK = "0001193125-09-046427"     # the 8-K of 2009-03-06: the $300 million repurchase authorization
SID = {}
sources = {}


def src(acc, title, supports):
    sid = f"IS{len(sources) + 1}"
    d, _ = pub(acc)
    assert d <= CUT, (acc, d)
    sources[sid] = {"published": d, "filed": filed(acc), "title": title, "url": url(acc), "supports": supports}
    SID[acc] = sid
    return sid


for y in (2003, 2004, 2005):
    src(TENK[y], f"Intuitive Surgical, Inc. FY{y} 10-K",
        "rule T: Item 6 (sales, gross profit, income (loss) from operations) and the MD&A revenue table (instruments and "
        "accessories, systems)")
for y in (2006, 2007, 2008):
    src(TENK[y], f"Intuitive Surgical, Inc. FY{y} 10-K",
        f"history vintage: Item 6 (revenue, diluted EPS and shares, {y - 4}-{y}), the statements of "
        f"{'operations' if y == 2006 else 'income'} and cash flows, the MD&A revenue table" + (", rule T" if y == 2006 else ""))
for q, acc in REL.items():
    src(acc, f"Intuitive Surgical, Inc. {q} earnings release (8-K, exhibit 99.1)",
        f"{q} print: revenue by product line, the unaudited consolidated statement of income" +
        (", the year's actuals" if q.startswith("Q4") else ""))
src(PRELIM, "Intuitive Surgical, Inc. 8-K of 2009-01-07 (exhibit 99.1, preliminary fourth quarter 2008 revenue)",
    "the Q4 2008 revenue estimate (a guide for the quarter just ended) and the 2009 revenue expectation")
src(BUYBACK, "Intuitive Surgical, Inc. 8-K of 2009-03-05 (exhibit 99.1, share repurchase program)",
    "the $300 million repurchase authorization (text only)")

# ── rule T over 1997-2006 (the decade of the vintage public on 2008-01-04): each year's change from the latest 10-K reporting both
# years; revenue was first recognized in 1999, the product-line split is first tabulated in the FY2003 10-K (2001-2003) ──
P = {y: path(TENK[y], "10-K__*.rows.txt") for y in TENK}
I6 = r"^ITEM 6"
item6 = {}
for y in (2003, 2004, 2005):
    rev, rr = row(P[y], r"Sales", I6)
    gp, gr = row(P[y], r"Gross profit", I6)
    oi, orr = row(P[y], r"(Loss|Income \(loss\)) from operations", I6)
    item6[y] = {"years": list(range(y, y - 5, -1)), "rev": rev, "gp": gp, "oi": oi, "rows": [rr, gr, orr]}
rev6, rr6 = row(P[2006], r"Revenue", I6)
gp6, gr6 = row(P[2006], r"Gross profit", I6)
oi6, or6 = row(P[2006], r"Income from operations", r"CONSOLIDATED STATEMENTS OF OPERATIONS")
rv6s, rv6r = row(P[2006], r"Total revenue", r"CONSOLIDATED STATEMENTS OF OPERATIONS")
assert rv6s == rev6[:3]
item6[2006] = {"years": [2006, 2005, 2004, 2003, 2002], "rev": rev6, "gp": gp6, "oi": oi6 + [None, None], "rows": [rr6, gr6, or6]}
mdna = {}
MD = r"^(Revenue|Sales) \(\$ Millions\) \||^Revenue \| 2006"
for y in (2003, 2004, 2005, 2006):
    ia, ir = row(P[y], r"Instruments(/| and )[Aa]ccessories", MD)
    sy, sr = row(P[y], r"Systems", MD)
    mdna[y] = {"years": [y, y - 1, y - 2], "ia": ia, "sys": sy, "rows": [ir, sr]}


def latest_pair(tab, key, y):
    """The latest 10-K whose table holds both y-1 and y (a figure of None: not in that table)."""
    for k in sorted(tab, reverse=True):
        t = tab[k]
        if y in t["years"] and y - 1 in t["years"]:
            a, b = t[key][t["years"].index(y)], t[key][t["years"].index(y - 1)]
            if a is not None and b is not None:
                return k, b, a
    raise AssertionError((key, y))


rule_t = {}
spec = {"ia": ("mdna", "ia", range(2002, 2007)), "systems": ("mdna", "sys", range(2002, 2007)),
        "sales": ("item6", "rev", range(2000, 2007)), "gross_margin": ("item6", "gp", range(2000, 2007)),
        "op_margin": ("item6", "oi", range(2000, 2007))}
for k, (tab, key, yrs) in spec.items():
    vals, raw = {}, {}
    for y in yrs:
        f, a0, a1 = latest_pair(mdna if tab == "mdna" else item6, key, y)
        sid = SID[TENK[f]]
        if tab == "mdna":
            v = round((a1 / a0 - 1) * 100 + 0.0, 2)
            raw[str(y)] = {"source": sid, "amount_m": [a0, a1]}
        elif k == "sales":
            v = round((a1 / a0 - 1) * 100 + 0.0, 2)
            raw[str(y)] = {"source": sid, "revenues_k": [a0, a1]}
        else:                                   # the margin from the same 10-K's revenue
            t = item6[f]
            r0, r1 = t["rev"][t["years"].index(y - 1)], t["rev"][t["years"].index(y)]
            m0, m1 = mgn(a0, r0), mgn(a1, r1)
            v = round((m1 - m0) * 100 + 0.0, 1)
            raw[str(y)] = {"source": sid, ("gp_k" if k == "gross_margin" else "oi_k"): [a0, a1], "revenues_k": [r0, r1],
                           "margin_pct": [m0, m1]}
        vals[str(y)] = v
    unit = 1 if k in ("ia", "systems", "sales") else 10
    rule_t[k] = {"unit": unit, "lower_is_better": False, "values": vals, "raw": raw}


def thresholds(k):
    unit, v = rule_t[k]["unit"], sorted(rule_t[k]["values"].values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    worst, best = v[0], v[-1]
    import math
    r = lambda x: math.floor(x / unit + 0.5) * unit
    return {"BEAR": r(worst + (worst - med)), "BASE": r(worst), "BULL": r(med), "XBULL": r(best)}


for k in rule_t:
    rule_t[k]["thresholds"] = thresholds(k)
rule_t["_rows"] = {SID[TENK[y]]: item6.get(y, {}).get("rows", []) + mdna.get(y, {}).get("rows", []) for y in (2003, 2004, 2005, 2006)}

# ── history vintages: the FY2006, FY2007 and FY2008 10-Ks; FY2003 and every earlier year are losses, so the history starts with FY2004 ──
BIZ = ("We design, manufacture and market the da Vinci Surgical Systems, which are advanced surgical systems that we believe represent a "
       "new generation of surgery.")
why_q = {2006: BIZ,
         2007: BIZ.replace("we believe represent", "we believe, represent"),
         2008: BIZ.replace("market the da Vinci", "market da Vinci").replace("we believe represent", "we believe, represent")}
risk_q = {2006: None,
          2007: "GENERAL ECONOMIC CONDITIONS MAY CAUSE OUR CUSTOMERS TO DELAY BUYING OUR PRODUCTS RESULTING IN LOWER REVENUES.",
          2008: "ECONOMIC CONDITIONS COULD CONTINUE TO MATERIALLY ADVERSELY AFFECT THE COMPANY."}
DIV_Q = ("We have never declared or paid any cash dividends. We currently expect to retain earnings for use in the operation and "
         "expansion of our business, and therefore do not anticipate paying any cash dividends in the foreseeable future.")
vintages = []
for y in (2006, 2007, 2008):
    p = P[y]
    st = r"CONSOLIDATED STATEMENTS OF (OPERATIONS|INCOME)"
    rev, rr = row(p, r"Revenue", I6)
    eps, er = row(p, r"Diluted", I6, nth=1)
    sh, sr = row(p, r"Diluted", I6, nth=2)
    yrs = list(range(y, y - 5, -1))
    loss = [yy for yy, e in zip(yrs, eps) if e < 0]
    assert all(yy <= 2003 for yy in loss)
    keep = [yy for yy in yrs if yy >= 2004]
    rows = [rr, er, sr]
    srev, srr = row(p, r"Total revenue", st)
    oi, oir = row(p, r"Income from operations", st)
    pti, ptr = row(p, r"Income before income taxes", st)
    tax, txr = row(p, r"Income tax expense( \(benefit\))?", st)
    ocf, ocr = row(p, r"Net cash provided by operating activities", r"CONSOLIDATED STATEMENTS OF CASH FLOWS")
    cap, cpr = row(p, r"Acquisition of property and equipment", r"CONSOLIDATED STATEMENTS OF CASH FLOWS")
    assert srev[0] == rev[0]
    rows += [srr, oir, ptr, txr, ocr, cpr]
    ia, ir = row(p, r"Instruments and accessories", r"^Revenue \| " + str(y))
    sy, syr = row(p, r"Systems", r"^Revenue \| " + str(y))
    sv, svr = row(p, r"Services?( and training)?", r"^Revenue \| " + str(y))
    rows += [ir, syr, svr]
    div = quote(p, DIV_Q)
    why = f"'{quote(p, why_q[y])}'"
    why += (f" The economic risk factor: '{quote(p, risk_q[y])}'" if risk_q[y] else
            " (no risk factor on economic conditions in this 10-K)")
    why += " (the word 'cyclical' does not occur in this 10-K)"
    assert "cyclical" not in text(p)[0].lower()
    v = {"published": pub(TENK[y])[0], "sources": [SID[TENK[y]]], "company": "Intuitive Surgical, Inc.", "exchange": "NASDAQ",
         "business_line": "da Vinci Surgical Systems, instruments and accessories, and service",
         "eps_normalized": {str(yy): eps[yrs.index(yy)] for yy in sorted(keep)},
         "eps_first_excluded": {"2003": (
             f"a loss: diluted net loss per share $(0.41) (the FY{min(y, 2007)} 10-K, Item 6, the latest filing that reports it), and "
             "every earlier year a loss too (the FY2003 10-K, Item 6: FY1999-FY2002 $(7.61) to $(1.01) after the 2003 reverse split; "
             "revenue was first recognized in 1999); a loss year has no P/E, and the last loss year takes "
             "the years before it (the MU FY2003 rule), so the history starts with FY2004 and the P/E window on 2004-01-01")},
         "revenue_usd_b": {str(yy): round(rev[yrs.index(yy)] / 1e6, 6) for yy in sorted(keep)},
         "diluted_shares_m": {str(yy): sh[yrs.index(yy)] / 1000 for yy in sorted(keep)},
         "normalization": ("GAAP diluted EPS, each year from the latest filing that reports it: the releases' non-GAAP measures "
                           f"({'2006' if y == 2006 else '2006 and Q1 2007'}) remove stock-based compensation, which recurs (the AVGO, PFE, V and AMGN rule), and no "
                           "filing publishes a year excluding only one-offs; FY05 kept at $2.51 with its $22.2M one-time deferred tax "
                           "benefit (under half of the year's $71.9M without it, so the mirror of the AAPL FY2002 test is not met); "
                           "FY04 kept with its $1.1M Goleta shutdown charges; FY2004-FY2005 were taxed at "
                           "little or nothing (the valuation allowance), fully taxed from 2006, as published"),
         "fy_label": f"FY{y % 100:02d}",
         "prev_fy_op_margin": mgn(oi[0], srev[0]), "prev_fy_op_margin_note": f"FY{y % 100:02d} income from operations on revenue, as reported",
         "prev_fy_pretax_margin": mgn(pti[0], srev[0]),
         "prev_fy_pretax_margin_note": f"FY{y % 100:02d} income before income taxes on revenue, as reported",
         "tax_rate": round(tax[0] / pti[0], 4), "tax_note": f"FY{y % 100:02d} income tax expense on income before income taxes",
         "prev_fy_sales_growth": pct(rev[0], rev[1]), "prev_fy_ia_growth": pct(ia[0], ia[1]),
         "prev_fy_sys_growth": pct(sy[0], sy[1]),
         "dividend_annual": 0.0, "dividend_note": f"no dividend: '{div}' ({SID[TENK[y]]})",
         "groups": [["Instruments and accessories", ia[0], pct(ia[0], ia[1])], ["Systems", sy[0], pct(sy[0], sy[1])],
                    ["Services" if y > 2006 else "Service and training", sv[0], pct(sv[0], sv[1])]],
         "groups_basis": f"{y} revenue by product line (USD millions, the MD&A table)",
         "why": why, "ocf_b": round(ocf[0] / 1e6, 3), "capex_b": round(-cap[0] / 1e6, 3),
         "fcf_b": round((ocf[0] + cap[0]) / 1e6, 3), "fcf_label": f"FY{y % 100:02d}",
         "cash_return_text": "no repurchase program", "pe_window_start": "2004-01-01", "rows": rows}
    vintages.append(v)

# ── prints: each against the year-ago quarter in the release's own columns ──
STMT = r"STATEMENTS OF INCOME"
COLS = {"Q2 2007": (0, 1), "Q3 2007": (0, 2), "Q4 2007": (0, 2), "Q1 2008": (0, 1), "Q2 2008": (0, 1), "Q3 2008": (0, 1),
        "Q4 2008": (0, 2), "Q1 2009": (0, 2), "Q2 2009": (0, 2), "Q3 2009": (0, 2)}
NEXT = {q: f"Q{int(q[1]) % 4 + 1} {int(q[3:]) + (1 if q[1] == '4' else 0)} print" for q in REL}
prints = []
for q, acc in REL.items():
    p = path(acc, "EX-99*.rows.txt")
    c, cy = COLS[q]
    take = lambda lab, nth=1: row(p, lab, STMT, nth=nth)
    rev, rr = take(r"Total revenue( \(1\))?")
    gp, gr = take(r"Gross profit")
    oi, orr = take(r"Income from operations")
    pti, pr = take(r"Income before income taxes")
    eps, er = take(r"Diluted( \(1\))?", 1)
    sh, sr = take(r"Diluted", 2)
    if q in ("Q4 2008", "Q1 2009", "Q2 2009", "Q3 2009"):      # the statement prints the product lines (USD thousands)
        ia, ir = take(r"Instruments & Accessories")
        sy, syr = take(r"Systems")
        ia_m, ia0_m, sy_m, sy0_m = ia[c] / 1000, ia[cy] / 1000, sy[c] / 1000, sy[cy] / 1000
        line_basis = "the statement of income's product lines (USD thousands)"
    else:                                                      # the revenue table (USD millions): this quarter, the year-ago one
        ia, ir = row(p, r"Instruments/Accessories")
        sy, syr = row(p, r"Systems")
        ia_m, ia0_m, sy_m, sy0_m = ia[0], ia[1], sy[0], sy[1]
        line_basis = "the release's revenue table (USD millions)"
    raw = {"rev_m": rev[c] / 1000, "rev_prior_m": rev[cy] / 1000, "ia_m": ia_m, "ia_prior_m": ia0_m, "sys_m": sy_m,
           "sys_prior_m": sy0_m, "gp_m": gp[c] / 1000, "gp_prior_m": gp[cy] / 1000, "oi_m": oi[c] / 1000, "oi_prior_m": oi[cy] / 1000,
           "pti_m": pti[c] / 1000, "pti_prior_m": pti[cy] / 1000, "eps_q": eps[c], "eps_q_prior": eps[cy], "dil_sh_m": sh[c] / 1000}
    g, g0 = mgn(raw["gp_m"], raw["rev_m"]), mgn(raw["gp_prior_m"], raw["rev_prior_m"])
    m, m0 = mgn(raw["oi_m"], raw["rev_m"]), mgn(raw["oi_prior_m"], raw["rev_prior_m"])
    t, t0 = mgn(raw["pti_m"], raw["rev_m"]), mgn(raw["pti_prior_m"], raw["rev_prior_m"])
    fy, qq = int(q[3:]), int(q[1])
    d, tm = pub(acc)
    rel_day = tm.date().isoformat()
    pr_ = {"quarter": q, "fy": fy, "q": qq, "source": SID[acc], "published": d, "release_time": filed(acc), "release": rel_day,
           "raw": raw, "sales_b": round(raw["rev_m"] / 1000, 4), "sales_pct": pct(raw["rev_m"], raw["rev_prior_m"]),
           "ia_pct": pct(ia_m, ia0_m), "sys_pct": pct(sy_m, sy0_m), "gm": g, "gm_bp": round((g - g0) * 100, 1), "opm": m,
           "opm_bp": round((m - m0) * 100, 1), "ptm": t, "ptm_bp": round((t - t0) * 100, 1), "eps_q": raw["eps_q"],
           "eps_q_prior": raw["eps_q_prior"], "eps_pct": pct(raw["eps_q"], raw["eps_q_prior"]),
           "diluted_shares_m": raw["dil_sh_m"], "rows": [rr, gr, orr, pr, er, sr, ir, syr], "next_print": NEXT[q],
           "note": (f"GAAP figures as the release reports them (it publishes no figure excluding a one-off), the year-ago quarter from "
                    f"its own column; instruments and accessories and systems from {line_basis}")}
    if q == "Q1 2009":
        pr_["note"] += ("; " + quote(p, "The deferrals reduced first quarter 2009 system revenue by $18.0 million and accessory "
                                        "revenue by $2.1 million.") + " (the release; the revenue is deferred, not a charge, and "
                        "the print stays as reported)")
    if q == "Q2 2009":
        pr_["note"] += ("; '" + quote(p, "Second quarter of 2009 systems revenue included recognition of $12.4 million of revenue that "
                                         "was originally deferred in the first quarter of 2009.") + "' (as reported)")
    if q == "Q3 2009":
        pr_["note"] += "; the remaining first-quarter deferral recognized in the quarter, as reported"
    if q.startswith("Q4"):
        yrev, yr = row(p, r"Total revenue", STMT, n=2)
        yoi, yor = row(p, r"Income from operations", STMT, n=2)
        ypti, ypr = row(p, r"Income before income taxes", STMT, n=2)
        ytax, ytr = row(p, r"Provision for income taxes|Income tax expense", STMT, n=2)
        yeps, yer = row(p, r"Diluted", STMT, n=2, nth=1)
        ysh, ysr = row(p, r"Diluted", STMT, n=2, nth=2)
        yia, yir = row(p, r"Instruments/Accessories")
        ysy, ysyr = row(p, r"Systems")
        assert len(yia) == 6 and len(ysy) == 6
        pr_["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": yeps[0], "revenue_usd_b": round(yrev[0] / 1e6, 6),
                            "diluted_shares_m": ysh[0] / 1000, "op_margin": mgn(yoi[0], yrev[0]), "pretax_margin": mgn(ypti[0], yrev[0]),
                            "pretax_margin_note": f"FY{fy % 100:02d} income before income taxes on revenue, as reported ({SID[acc]})",
                            "tax_rate": round(ytax[0] / ypti[0], 4),
                            "tax_note": f"FY{fy % 100:02d} provision for income taxes on income before income taxes",
                            "sales_growth": pct(yrev[0], yrev[1]), "ia_growth": pct(yia[3], yia[4]), "sys_growth": pct(ysy[3], ysy[4]),
                            "normalization_note": f"FY{fy % 100:02d} ${yeps[0]:.2f} diluted, the {q} release's twelve-month statement (GAAP)",
                            "rows": [yr, yor, ypr, ytr, yer, ysr, yir, ysyr]}
    prints.append(pr_)

# ── guides: the 8-K of 2009-01-07 is the one numeric outlook filed in the range (every release gives its outlook on the call) ──
pp = path(PRELIM, "EX-99*.rows.txt")
q4q = quote(pp, "today announced preliminary fourth quarter 2008 revenue of approximately $232 million, increasing 22% from $189 "
                "million for the fourth quarter of 2007.")
fyq = quote(pp, "The Company expects revenue to increase approximately 15% in 2009 reflecting increased instrument, accessory and "
                "service revenue, while systems revenue is expected to remain relatively flat.")
callq = quote(pp, "at which point the Company will discuss in more detail the results of the quarter and guidance for 2009.")
guides = [
    {"fy": 2008, "published": pub(PRELIM)[0], "source": SID[PRELIM], "doc": "8-K of 2009-01-07",
     "quote": q4q, "q_rev_guide": [{"quarter": "Q4 2008", "pct": [22, 22],
                                    "basis": "the preliminary revenue of the quarter just ended against the fourth quarter of 2007, as "
                                             "stated (an estimate for a quarter just ended read as its guide: the TMO and AMD rule)"}]},
    {"fy": 2009, "published": pub(PRELIM)[0], "source": SID[PRELIM], "doc": "8-K of 2009-01-07",
     "quote": fyq, "rev_growth": [15, 15], "rev_basis": "2008 revenue, as stated ('approximately 15%', a point)",
     "call_note": callq},
]
# ── capital return: the 2009 repurchase authorization, text from its date ──
bp = path(BUYBACK, "EX-99*.rows.txt")
buyback_programs = [{"published": pub(BUYBACK)[0], "source": SID[BUYBACK],
                     "text": quote(bp, "today announced that its board of directors has authorized the repurchase of up to $300 "
                                       "million of the Company’s outstanding common stock.")}]

# ── the 1-for-2 reverse split of 2003-07-01 (Yahoo's 1:2 factor, inside the ten years before every date of the range) ──
splits = [{"effective": "2003-07-01", "ratio": 0.5, "source": SID[TENK[2003]], "published": pub(TENK[2003])[0],
           "quote": quote(P[2003], "after giving effect to the 1-for-2 reverse stock split effective July 1, 2003"),
           "note": "every per-share figure a model reads was published after it (the FY2004 10-K on), so it restates nothing"}]
listing_q = quote(path(REL["Q2 2007"], "EX-99*.rows.txt"), "Intuitive Surgical, Inc. (NASDAQ: ISRG)")
listings = [{"exchange": "NASDAQ", "symbol": "ISRG", "source": SID[REL["Q2 2007"]], "published": pub(REL["Q2 2007"])[0],
             "quote": listing_q}]

# the one-off tests on each year's listed items (the AAPL FY2002 test: listed charges larger than the year's net income; its mirror:
# listed benefits larger than the income without them); FY2006 lists none
one_off_tests = {
    "2004": {"source": SID[TENK[2005]], "charges_m": 1.1, "gains_m": 0.0, "net_income_m": 23.478,
             "quote": quote(P[2005], "Research and development expenses for 2004 included $1.1 million of non-recurring charges "
                                     "associated with shutting down the former Computer Motion Goleta, California site.")},
    "2005": {"source": SID[TENK[2006]], "charges_m": 0.0, "gains_m": 22.2, "net_income_m": 94.134,
             "quote": quote(P[2006], "Our 2005 income tax included a one-time deferred tax benefit of $22.2 million related to the "
                                     "reversal of the valuation allowance against our deferred tax assets in the fourth quarter.")},
}
for y, t in one_off_tests.items():
    t["distorted"] = t["charges_m"] > t["net_income_m"] or t["gains_m"] > t["net_income_m"] - t["gains_m"]
    assert not t["distorted"], (y, t)

facts = {
    "_doc": ("Intuitive Surgical, Inc. (Nasdaq: ISRG, CIK 1035267): dated facts for the 2008-2026 retrospective, generated by "
             "retro/generators/isrg/gen_isrg.py (2008-2009) from the company's own filings; every value carries its source and the "
             "source's publication date (EDGAR acceptance time, retro/README.md 'ISRG'). Read by retro/build_isrg.py."),
    "ticker": "ISRG", "sources": sources, "splits": splits, "listings": listings, "company_names": [],
    "history_vintages": vintages, "prints": prints, "guides": guides, "dividends": [], "events": [],
    "buyback_programs": buyback_programs, "one_off_tests": one_off_tests, "rule_t": rule_t,
}
out = A.out or os.path.join(REPO, "retro", "facts", "ISRG.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
cl = A.checklist or os.path.join(SP, "checklist_isrg.json")
with open(cl, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
print(f"{out}: {len(sources)} sources, {len(vintages)} vintages, {len(prints)} prints, {len(guides)} guides; "
      f"checklist {sum(len(v) for v in CHECK.values())} strings -> {cl}")
for k in ("ia", "systems", "sales", "gross_margin", "op_margin"):
    print(k, rule_t[k]["values"], rule_t[k]["thresholds"])
