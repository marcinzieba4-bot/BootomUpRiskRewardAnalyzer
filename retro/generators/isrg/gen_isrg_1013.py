#!/usr/bin/env python3
"""Extend retro/facts/ISRG.json with 2010-2013 (filings accepted 2009-12-01 to 2013-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_isrg.py: each raw figure is read from its own labelled row of a named table of its own filing (the
row text is kept in the fact and written to the verbatim checklist), every rate, margin and change is computed, and every quote is
asserted present in its own filing word for word. Only filings accepted on or before 2013-12-31 are read. The downloads (keep them
outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 1035267 <dir>
    python3 retro/tools/edgar.py fetch 1035267 <dir> --from 2009-12-01 --to 2014-01-01 --forms 8-K 8-K/A 10-Q 10-K 10-K/A

    python3 -I retro/generators/isrg/gen_isrg_1013.py --filings <dir> [--facts-in <2008-2009 sheet>] [--out retro/facts/ISRG.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_isrg_1013.json

--facts-in is the 2008-2009 sheet gen_isrg.py writes (default: retro/facts/ISRG.json, which must then hold 2008-2009 only). What the
batch reads and decides is in retro/README.md, "ISRG 2010-2013". Later batches append with their own generator (gen_isrg_1417.py and
on), asserting every fact written here unchanged.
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
CIK = 1035267
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("ISRG")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "ISRG.json"), encoding="utf-8"))
assert all(s["published"] <= "2009-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2009 sheet"
f = copy.deepcopy(old)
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
    if (t.hour, t.minute) >= (16, 0) or day not in TDAYS:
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

# ── sources: the FY2009-FY2012 10-Ks, the Q4 2009 to Q3 2013 earnings releases, the 8-K of 2013-07-08 (preliminary second quarter
# 2013 revenue) and the repurchase 8-Ks; source ids continue the 2008-2009 sheet's (IS1-IS18) ──
TENK = {2009: "0001193125-10-016932", 2010: "0001193125-11-020229", 2011: "0001193125-12-039226", 2012: "0001193125-13-036675"}
REL = {"Q4 2009": "0001193125-10-009747", "Q1 2010": "0001193125-10-084368", "Q2 2010": "0001193125-10-162807",
       "Q3 2010": "0001193125-10-231715", "Q4 2010": "0001193125-11-011073", "Q1 2011": "0001193125-11-102341",
       "Q2 2011": "0001193125-11-191342", "Q3 2011": "0001193125-11-273838", "Q4 2011": "0001193125-12-017048",
       "Q1 2012": "0001193125-12-166273", "Q2 2012": "0001193125-12-307486", "Q3 2012": "0001193125-12-424562",
       "Q4 2012": "0001193125-13-019202", "Q1 2013": "0001193125-13-160744", "Q2 2013": "0001193125-13-294353",
       "Q3 2013": "0001035267-13-000037"}
PRELIM13 = "0001193125-13-285051"    # the 8-K of 2013-07-08: preliminary second quarter 2013 results
BUYBACKS = {"0001193125-10-165189": "2010-07-23", "0001193125-11-027629": "2011-02-08", "0001193125-11-286677": "2011-10-28",
            "0001193125-13-117818": "2013-03-20", "0001193125-13-306652": "2013-07-29"}
SID = {}
sources = f["sources"]
n0 = len(sources)
assert n0 == 18 and list(sources) == [f"IS{i}" for i in range(1, 19)], "the 2008-2009 sheet's sources IS1-IS18"


def src(acc, title, supports):
    sid = f"IS{len(sources) + 1}"
    d, _ = pub(acc)
    assert START <= d <= CUT, (acc, d)
    sources[sid] = {"published": d, "filed": filed(acc), "title": title, "url": url(acc), "supports": supports}
    SID[acc] = sid
    return sid


for q, acc in REL.items():
    if q == "Q4 2009":
        src(acc, f"Intuitive Surgical, Inc. {q} earnings release (8-K, exhibit 99.1)",
            f"{q} print: revenue by product line, the unaudited consolidated statements of income, the year's actuals")
for y in (2009, 2010, 2011, 2012):
    src(TENK[y], f"Intuitive Surgical, Inc. FY{y} 10-K",
        f"history vintage: Item 6 (revenue, diluted EPS and shares, {y - 4}-{y}), the statements of income and cash flows, the "
        f"MD&A revenue table")
    for q, acc in REL.items():          # the releases between this 10-K and the next
        nxt = TENK.get(y + 1)
        if q != "Q4 2009" and pub(TENK[y])[0] < pub(acc)[0] and (nxt is None or pub(acc)[0] < pub(nxt)[0]):
            src(acc, f"Intuitive Surgical, Inc. {q} earnings release (8-K, exhibit 99.1)",
                f"{q} print: revenue by product line, the unaudited consolidated statements of income" +
                (", the year's actuals" if q.startswith("Q4") else ""))
assert set(REL.values()) <= set(SID), "every release has a source"
src(PRELIM13, "Intuitive Surgical, Inc. 8-K of 2013-07-08 (exhibit 99.1, preliminary second quarter 2013 results)",
    "the Q2 2013 revenue estimate (a guide for the quarter just ended)")
for acc, d in BUYBACKS.items():
    src(acc, f"Intuitive Surgical, Inc. 8-K of {d} (exhibit 99.1, share repurchase program)",
        "a repurchase authorization (text only)")

# ── history vintages: the FY2009-FY2012 10-Ks; each year from the latest filing that reports it, the years Item 6 no longer prints
# (back to FY2004, the history's first year) carried from the latest earlier vintage ──
P = {y: path(TENK[y], "10-K__*.rows.txt") for y in TENK}
I6 = r"^ITEM 6"
BIZ09 = ("We design, manufacture and market da Vinci Surgical Systems, EndoWrist instruments, and surgical accessories, which we "
         "believe are enabling a new generation of surgery.")
BIZ10 = ("We design, manufacture and market da Vinci Surgical Systems, which are advanced surgical systems that we believe represent a "
         "new generation of surgery.")
BIZ11 = ("Intuitive designs, manufactures and markets da Vinci Surgical Systems and related instruments and accessories, which taken "
         "together, are advanced surgical systems that we believe represent a new generation of surgery.")
why_q = {2009: BIZ09, 2010: BIZ10, 2011: BIZ11, 2012: BIZ11}
RISK = "ECONOMIC CONDITIONS COULD MATERIALLY ADVERSELY AFFECT OUR COMPANY."
DIV_Q = {2009: ("We have never declared or paid any cash dividends. We currently expect to retain earnings for use in the operation "
                "and expansion of our business, and therefore do not anticipate paying any cash dividends in the foreseeable future."),
         2011: ("We have never declared or paid any cash dividends on our common stock. We intend to retain earnings for use in the "
                "operation and expansion of our business.")}
DIV_Q[2010], DIV_Q[2012] = DIV_Q[2009], DIV_Q[2011]
NO_DISCRETE = quote(P[2012], "There were no significant discrete tax benefits for years ended December 31, 2008 through December 31, 2011.")
vintages = f["history_vintages"]
assert [v["published"] for v in vintages] == ["2007-02-15", "2008-02-15", "2009-02-09"], "the 2008-2009 sheet's three vintages"
for y in (2009, 2010, 2011, 2012):
    p = P[y]
    st = r"^CONSOLIDATED STATEMENTS OF INCOME"
    unit = re.search(r"\(In (thousands|millions)", "\n".join(text(p)[1][next(k for k, l in enumerate(text(p)[1]) if re.search(I6, l)):][:12]))
    k6 = 1e6 if unit.group(1) == "thousands" else 1e3      # to USD billions
    ks = 1e3 if unit.group(1) == "thousands" else 1.0      # shares to millions
    rev, rr = row(p, r"Revenue", I6)
    eps, er = row(p, r"Diluted", I6, nth=1)
    sh, sr = row(p, r"Diluted", I6, nth=2)
    yrs = list(range(y, y - 5, -1))
    assert len(rev) == len(eps) == len(sh) == 5 and all(e > 0 for e in eps)
    rows = [rr, er, sr]
    srev, srr = row(p, r"Total revenue", st)
    oi, oir = row(p, r"Income from operations", st)
    pti, ptr = row(p, r"Income before (income )?taxes", st)
    tax, txr = row(p, r"Income tax expense", st)
    ocf, ocr = row(p, r"Net cash provided by operating activities\.?", r"^CONSOLIDATED STATEMENTS OF CASH FLOWS")
    cap, cpr = row(p, r"Purchase of property.*", r"^CONSOLIDATED STATEMENTS OF CASH FLOWS")
    assert srev[0] == rev[0], (y, srev, rev)
    rows += [srr, oir, ptr, txr, ocr, cpr]
    TAB = r"^Revenue \| " + str(y) + r"|summarizes our revenue"
    ia, ir = row(p, r"Instruments and accessories", TAB)
    sy, syr = row(p, r"Systems", TAB)
    sv, svr = row(p, r"Services?", TAB)
    assert round(ia[0] + sy[0] + sv[0], 1) == round(srev[0], 1), (y, "the product lines must add to total revenue")
    rows += [ir, syr, svr]
    div = quote(p, DIV_Q[y])
    assert "cyclical" not in text(p)[0].lower() and "cloud" not in text(p)[0].lower()
    why = f"'{quote(p, why_q[y])}' The economic risk factor: '{quote(p, RISK)}' (the word 'cyclical' does not occur in this 10-K)"
    prev = vintages[-1]                                   # the latest earlier vintage
    keep = list(range(2004, y + 1))
    carried = [yy for yy in keep if yy not in yrs]
    eps_n = {str(yy): (eps[yrs.index(yy)] if yy in yrs else prev["eps_normalized"][str(yy)]) for yy in keep}
    rev_n = {str(yy): (round(rev[yrs.index(yy)] / k6, 6) if yy in yrs else prev["revenue_usd_b"][str(yy)]) for yy in keep}
    sh_n = {str(yy): (round(sh[yrs.index(yy)] / ks, 3) if yy in yrs else prev["diluted_shares_m"][str(yy)]) for yy in keep}
    for yy in yrs:                                         # a year this 10-K reprints: the same figure, to its rounding
        if str(yy) in prev["eps_normalized"]:
            assert eps_n[str(yy)] == prev["eps_normalized"][str(yy)], (y, yy, "a restated EPS: decide an encoding first")
            assert abs(rev_n[str(yy)] - prev["revenue_usd_b"][str(yy)]) < 0.00006, (y, yy, "a restated revenue")
            assert abs(sh_n[str(yy)] - prev["diluted_shares_m"][str(yy)]) < 0.06, (y, yy, "restated shares")
    cf = (f"; {', '.join(str(c) for c in carried)} carried from the latest earlier vintage ({prev['sources'][0]}, the FY"
          f"{prev['fy_label'][2:]} 10-K's own figures)" if carried else "")
    v = {"published": pub(TENK[y])[0], "sources": [SID[TENK[y]]], "company": "Intuitive Surgical, Inc.", "exchange": "NASDAQ",
         "business_line": "da Vinci Surgical Systems, instruments and accessories, and service",
         "eps_normalized": eps_n,
         "eps_first_excluded": {"2003": (
             "a loss: diluted net loss per share $(0.41) (the FY2007 10-K, Item 6, the latest filing that reports it), and "
             "every earlier year a loss too (the FY2003 10-K, Item 6: FY1999-FY2002 $(7.61) to $(1.01) after the 2003 reverse split; "
             "revenue was first recognized in 1999); a loss year has no P/E, and the last loss year takes "
             "the years before it (the MU FY2003 rule), so the history starts with FY2004 and the P/E window on 2004-01-01")},
         "revenue_usd_b": rev_n, "diluted_shares_m": sh_n,
         "carried_from": {str(c): prev["sources"][0] for c in carried},
         "normalization": ("GAAP diluted EPS, each year from the latest filing that reports it: the releases' non-GAAP measures "
                           "(2006 and Q1 2007) remove stock-based compensation, which recurs (the AVGO, PFE, V and AMGN rule), and no "
                           "filing publishes a year excluding only one-offs; FY05 kept at $2.51 with its $22.2M one-time deferred tax "
                           "benefit (under half of the year's $71.9M without it, so the mirror of the AAPL FY2002 test is not met); "
                           "FY04 kept with its $1.1M Goleta shutdown charges; FY2004-FY2005 were taxed at little or nothing (the "
                           "valuation allowance), fully taxed from 2006, as published" +
                           ("; FY12 kept with its $46.5M of discrete tax benefits (under half of the year's $610.1M without them)"
                            if y >= 2012 else "") + cf +
                           (f"; from this 10-K, figures in USD millions and shares to 0.1 million: the rounded figures replace the "
                            f"exact ones for the years it reprints" if unit.group(1) == "millions" else "")),
         "fy_label": f"FY{y % 100:02d}",
         "prev_fy_op_margin": mgn(oi[0], srev[0]), "prev_fy_op_margin_note": f"FY{y % 100:02d} income from operations on revenue, as reported",
         "prev_fy_pretax_margin": mgn(pti[0], srev[0]),
         "prev_fy_pretax_margin_note": f"FY{y % 100:02d} income before {'income ' if y < 2012 else ''}taxes on revenue, as reported",
         "tax_rate": round(tax[0] / pti[0], 4), "tax_note": f"FY{y % 100:02d} income tax expense on income before {'income ' if y < 2012 else ''}taxes",
         "prev_fy_sales_growth": pct(rev[0], rev[1]), "prev_fy_ia_growth": pct(ia[0], ia[1]),
         "prev_fy_sys_growth": pct(sy[0], sy[1]),
         "dividend_annual": 0.0, "dividend_note": f"no dividend: '{div}' ({SID[TENK[y]]})",
         "groups": [["Instruments and accessories", ia[0] / (1000 if k6 == 1e6 else 1), pct(ia[0], ia[1])],
                    ["Systems", sy[0] / (1000 if k6 == 1e6 else 1), pct(sy[0], sy[1])],
                    ["Services", sv[0] / (1000 if k6 == 1e6 else 1), pct(sv[0], sv[1])]],
         "groups_basis": f"{y} revenue by product line (USD millions, the MD&A table)",
         "why": why, "ocf_b": round(ocf[0] / k6, 3), "capex_b": round(-cap[0] / k6, 3),
         "fcf_b": round((ocf[0] + cap[0]) / k6, 3), "fcf_label": f"FY{y % 100:02d}",
         "capex_label": cells(cpr)[0],
         "cash_return_text": "no repurchase program", "pe_window_start": "2004-01-01",
         "cloud_note": f"the FY{y} 10-K does not name cloud computing (the word 'cloud' does not occur in it)",
         "rows": rows}
    vintages.append(v)

# ── prints: each against the year-ago quarter in the release's own columns (this quarter, the prior quarter, the year-ago one) ──
STMT = r"STATEMENTS OF INCOME"
NEXT = {q: f"Q{int(q[1]) % 4 + 1} {int(q[3:]) + (1 if q[1] == '4' else 0)} print" for q in REL}
prints = f["prints"]
assert [p["quarter"] for p in prints][-1] == "Q3 2009"
for q, acc in REL.items():
    p = path(acc, "EX-99*.rows.txt")
    sc = 1000.0 if q == "Q4 2009" else 1.0              # the Q4 2009 release prints USD thousands, the later ones USD millions
    take = lambda lab, nth=1: row(p, lab, STMT, n=3, nth=nth)
    rev, rr = take(r"Total revenue( \(1\))?")
    gp, gr = take(r"Gross profit")
    oi, orr = take(r"Income from operations( \(2\))?")
    pti, pr = take(r"Income before (income )?taxes( \(3\))?")
    eps, er = take(r"Diluted( \(1\))?", 1)
    sh, sr = take(r"Diluted( \(1\))?", 2)
    ia, ir = take(r"Instruments (&|and) [Aa]ccessories")
    sy, syr = take(r"Systems")
    c, cy = 0, 2
    raw = {"rev_m": rev[c] / sc, "rev_prior_m": rev[cy] / sc, "ia_m": ia[c] / sc, "ia_prior_m": ia[cy] / sc, "sys_m": sy[c] / sc,
           "sys_prior_m": sy[cy] / sc, "gp_m": gp[c] / sc, "gp_prior_m": gp[cy] / sc, "oi_m": oi[c] / sc, "oi_prior_m": oi[cy] / sc,
           "pti_m": pti[c] / sc, "pti_prior_m": pti[cy] / sc, "eps_q": eps[c], "eps_q_prior": eps[cy], "dil_sh_m": sh[c] / sc}
    g, g0 = mgn(raw["gp_m"], raw["rev_m"]), mgn(raw["gp_prior_m"], raw["rev_prior_m"])
    m, m0 = mgn(raw["oi_m"], raw["rev_m"]), mgn(raw["oi_prior_m"], raw["rev_prior_m"])
    t, t0 = mgn(raw["pti_m"], raw["rev_m"]), mgn(raw["pti_prior_m"], raw["rev_prior_m"])
    fy, qq = int(q[3:]), int(q[1])
    d, tm = pub(acc)
    pr_ = {"quarter": q, "fy": fy, "q": qq, "source": SID[acc], "published": d, "release_time": filed(acc),
           "release": tm.date().isoformat(), "raw": raw, "sales_b": round(raw["rev_m"] / 1000, 4),
           "sales_pct": pct(raw["rev_m"], raw["rev_prior_m"]), "ia_pct": pct(raw["ia_m"], raw["ia_prior_m"]),
           "sys_pct": pct(raw["sys_m"], raw["sys_prior_m"]), "gm": g, "gm_bp": round((g - g0) * 100, 1), "opm": m,
           "opm_bp": round((m - m0) * 100, 1), "ptm": t, "ptm_bp": round((t - t0) * 100, 1), "eps_q": raw["eps_q"],
           "eps_q_prior": raw["eps_q_prior"], "eps_pct": pct(raw["eps_q"], raw["eps_q_prior"]),
           "diluted_shares_m": raw["dil_sh_m"], "rows": [rr, gr, orr, pr, er, sr, ir, syr], "next_print": NEXT[q],
           "note": ("GAAP figures as the release reports them (it publishes no figure excluding a one-off), the year-ago quarter from "
                    "its own column; instruments and accessories and systems from the statement of income's product lines (USD "
                    + ("thousands)" if sc > 1 else "millions)"))}
    if q == "Q1 2010":
        pr_["note"] += ("; the year-ago quarter as reported, with the Si upgrade deferral (the release: '" + quote(
            p, "Had the $20.1 million of revenue not been deferred, the total revenue and diluted earnings per share during the three "
               "months ended March 31, 2009 would have been $208.5 million and $1.02, respectively.") + "')")
    if q in ("Q2 2010", "Q3 2010"):
        s = {"Q2 2010": "Revenue recognized in the second quarter of 2009 related to the first quarter 2009 revenue deferral increased net "
                        "income in the second quarter of 2009 by approximately $8 million, or $0.22 per diluted share.",
             "Q3 2010": "Revenue recognized in the third quarter of 2009 related to the first quarter 2009 revenue deferral increased net "
                        "income in the third quarter of 2009 by approximately $4 million, or $0.09 per diluted share."}[q]
        pr_["note"] += "; the year-ago quarter as reported, with the deferred Si upgrade revenue recognized in it ('" + quote(p, s) + "')"
    if q == "Q3 2012":
        pr_["note"] += ("; '" + quote(p, "Included in net income are one-time tax benefits of approximately $38 million, including "
                                         "reserve reversals associated with the lapse of statutes of limitations.") +
                        "' (no per-share figure without them is published: EPS as reported)")
    if q == "Q3 2013":
        pr_["note"] += ("; '" + quote(p, "Income tax expense for the third quarter of 2013 and the third quarter of 2012 included discrete "
                                         "tax benefits of $26 million and $35 million, respectively, associated with the expiration of "
                                         "the statutes of limitations in multiple jurisdictions.") + "' (EPS as reported)")
    if q == "Q2 2013":
        pr_["note"] += ("; the release reports revenue '" + quote(p, "consistent with its July 8th release") + "'")
    if q.startswith("Q4"):
        yt = lambda lab, nth=1: row(p, lab, STMT, n=2, nth=nth)
        yrev, yr = yt(r"Total revenue( \(1\))?")
        yoi, yor = yt(r"Income from operations( \(2\))?")
        ypti, ypr = yt(r"Income before (income )?taxes( \(3\))?")
        ytax, ytr = yt(r"Provision for income taxes( \(3\))?|Income tax expense( \(3\))?")
        yeps, yer = yt(r"Diluted( \(1\))?", 1)
        ysh, ysr = yt(r"Diluted( \(1\))?", 2)
        yia, yir = yt(r"Instruments (&|and) [Aa]ccessories")
        ysy, ysyr = yt(r"Systems")
        pr_["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": yeps[0],
                            "revenue_usd_b": round(yrev[0] / sc / 1e3, 6),
                            "diluted_shares_m": round(ysh[0] / sc, 3), "op_margin": mgn(yoi[0], yrev[0]),
                            "pretax_margin": mgn(ypti[0], yrev[0]),
                            "pretax_margin_note": f"FY{fy % 100:02d} income before taxes on revenue, as reported ({SID[acc]})",
                            "tax_rate": round(ytax[0] / ypti[0], 4),
                            "tax_note": f"FY{fy % 100:02d} provision for income taxes on income before taxes",
                            "sales_growth": pct(yrev[0], yrev[1]), "ia_growth": pct(yia[0], yia[1]), "sys_growth": pct(ysy[0], ysy[1]),
                            "normalization_note": f"FY{fy % 100:02d} ${yeps[0]:.2f} diluted, the {q} release's twelve-month statement (GAAP)",
                            "rows": [yr, yor, ypr, ytr, yer, ysr, yir, ysyr]}
    prints.append(pr_)

# ── one-off tests (the AAPL FY2002 test and its mirror) on the items the 10-Ks list: 2009-2011 none ('no significant discrete tax
# benefits'), 2012 the $46.5M of discrete tax benefits ──
p12 = path(REL["Q4 2012"], "EX-99*.rows.txt")
tq = quote(p12, "The 2012 tax provision includes discrete tax benefits totaling $46.5 million, which is comprised of $38.0 million "
                "associated with the third quarter reversal of unrecognized tax benefits in conjunction with the expiration of certain "
                "statutes of limitations, and $8.5 million of benefits associated with certain previously unrecognized tax benefits as a "
                "result of a new IRS guidance issued in the first quarter.")
ni12, _ = row(P[2012], r"Net income \(1\)", I6)
f["one_off_tests"]["2009-2011"] = {"source": SID[TENK[2012]], "charges_m": 0.0, "gains_m": 0.0, "quote": NO_DISCRETE}
f["one_off_tests"]["2012"] = {"source": SID[REL["Q4 2012"]], "charges_m": 0.0, "gains_m": 46.5, "net_income_m": ni12[0], "quote": tq}
for y in ("2009-2011", "2012"):
    t = f["one_off_tests"][y]
    t["distorted"] = bool(t.get("net_income_m")) and (t["charges_m"] > t["net_income_m"] or t["gains_m"] > t["net_income_m"] - t["gains_m"])
    assert not t["distorted"], (y, t)

# ── guides: the 8-K of 2013-07-08's preliminary second quarter revenue, an estimate for a quarter just ended (the TMO and AMD rule, as
# the 8-K of 2009-01-07 was read); no other filing of 2010-2013 states a revenue, EPS or margin outlook in numbers ──
pp = path(PRELIM13, "EX-99*.rows.txt")
q2q = quote(pp, "The Company expects revenue for the second quarter of 2013 of approximately $575 million, up approximately 7% from "
                "$537 million for the second quarter of 2012.")
callq = quote(pp, "at which point the Company will discuss in more detail the results of the quarter and guidance for the remainder of "
                  "2013.")
f["guides"].append({"fy": 2013, "published": pub(PRELIM13)[0], "source": SID[PRELIM13], "doc": "8-K of 2013-07-08", "quote": q2q,
                    "q_rev_guide": [{"quarter": "Q2 2013", "pct": [7, 7],
                                     "basis": "the preliminary revenue of the quarter just ended against the second quarter of 2012, as "
                                              "stated (an estimate for a quarter just ended read as its guide: the TMO and AMD rule)"}],
                    "call_note": callq})
# ── capital return: the repurchase authorizations, text from their dates ──
BQ = {"0001193125-10-165189": "today announced that its board of directors has authorized the company to repurchase up to an "
                              "additional $150 million of the Company’s outstanding common stock.",
      "0001193125-11-027629": "today announced that its board of directors has authorized the company to repurchase up to $400 million "
                              "of the Company’s outstanding common stock.",
      "0001193125-11-286677": "today announced that its board of directors has authorized the Company to repurchase an additional $500 "
                              "million of the Company’s outstanding common stock.",
      "0001193125-13-117818": "today announced that its board of directors has authorized the Company to repurchase an additional $1 "
                              "billion of the Company’s outstanding common stock.",
      "0001193125-13-306652": "today announced that its Board of Directors has authorized the Company to repurchase an additional $779 "
                              "million of the Company’s outstanding common stock."}
for acc, s in BQ.items():
    f["buyback_programs"].append({"published": pub(acc)[0], "source": SID[acc], "text": quote(path(acc, "EX-99*.rows.txt"), s)})
asr = quote(path("0001193125-13-306652", "EX-99*.rows.txt"),
            "In connection with this share repurchase authorization, the Company entered into an accelerated share repurchase program "
            "(the “ASR Program”) with Goldman, Sachs & Co., (“Goldman”) pursuant to which Intuitive Surgical will repurchase $500 million "
            "of its common stock from Goldman.")
f["buyback_programs"][-1]["text"] += " " + asr

# ── the listing: Nasdaq: ISRG on every date (each release) ──
for q, acc in REL.items():
    quote(path(acc, "EX-99*.rows.txt"), "Intuitive Surgical, Inc. (NASDAQ: ISRG)")

# ── every earlier fact unchanged ──
for k in old:
    if k in ("sources", "history_vintages", "prints", "guides", "buyback_programs", "one_off_tests"):
        continue
    assert f[k] == old[k], k
for k in ("history_vintages", "prints", "guides", "buyback_programs"):
    assert f[k][:len(old[k])] == old[k], k
assert all(f["sources"][s] == old["sources"][s] for s in old["sources"])
assert all(f["one_off_tests"][s] == old["one_off_tests"][s] for s in old["one_off_tests"])
for s in f["sources"].values():
    assert s["published"] <= CUT
f["_doc"] = old["_doc"].replace("gen_isrg.py (2008-2009)", "gen_isrg.py (2008-2009) and gen_isrg_1013.py (2010-2013)")

out = A.out or os.path.join(REPO, "retro", "facts", "ISRG.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
cl = A.checklist or os.path.join(SP, "checklist_isrg_1013.json")
with open(cl, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
print(f"{out}: {len(f['sources'])} sources, {len(f['history_vintages'])} vintages, {len(f['prints'])} prints, {len(f['guides'])} guides; "
      f"checklist {sum(len(v) for v in CHECK.values())} strings -> {cl}")
for pr in prints[-16:]:
    print(pr["quarter"], pr["published"], pr["sales_pct"], pr["ia_pct"], pr["sys_pct"], pr["gm_bp"], pr["opm_bp"], pr["eps_q"], pr["eps_pct"],
          pr.get("fy_actual", {}).get("eps_normalized"))
for v in vintages[3:]:
    print(v["published"], v["eps_normalized"], v["diluted_shares_m"], v["prev_fy_op_margin"], v["tax_rate"], v["groups"])
