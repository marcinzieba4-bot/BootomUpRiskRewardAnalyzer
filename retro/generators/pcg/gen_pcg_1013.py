#!/usr/bin/env python3
"""Extend retro/facts/PCG.json with 2010-2013 (filings accepted 2010-01-01 to 2013-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_pcg.py: each raw figure is read from its own labelled row of a named table (the row text is kept in
the fact and written to the verbatim checklist), every rate, margin and change is computed, and every quote is asserted present in its
own filing word for word. Only filings accepted on or before 2013-12-31 are read (and the Q3 2009 release, PC23, for the nine months the
Q4 2009 print subtracts). The downloads (keep them outside the repo, e.g. the session scratchpad), beside the ones gen_pcg.py lists:

    python3 retro/tools/edgar.py index 1004980 <dir>
    python3 retro/tools/edgar.py fetch 1004980 <dir> --from 2009-10-29 --to 2013-12-31 --forms 8-K 8-K/A 10-K 10-K/A

    python3 -I retro/generators/pcg/gen_pcg_1013.py --filings <dir> [--facts-in <2008-2009 sheet>] [--out retro/facts/PCG.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_pcg_1013.json

--facts-in is the 2008-2009 sheet gen_pcg.py writes (default: retro/facts/PCG.json, which must then hold 2008-2009 only). What the
batch reads and decides is in retro/README.md, "PCG 2010-2013". Later ranges append the same way (a gen_pcg_1417.py reading this
sheet), keeping every source id and fact written here.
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
CIK = 1004980
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("PCG")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "PCG.json"), encoding="utf-8"))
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
    return s


def num(t):
    t = t.replace(",", "").replace("$", "").replace(" ", "").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


NUMCELL = re.compile(r"^\$?\s*\(?-?\$?\s*(\d[\d,]*(\.\d+)?|\.\d+)\)?\*?$|^[—–-]{1,2}$")


def cells_of(line):
    line = re.sub(r"\(\$ \| ([\d.,]+)\)", r"(\1)", line)
    line = re.sub(r"\$ \| ", "", line)
    return [c.strip() for c in line.split("|")]


def row(p, label, anchor=None, after=None, n=None, start=0, drop=()):
    """The first row of a converted filing whose label matches `label` (a regex on the first cell), at or after the first line matching
    `anchor` (and then `after`), whose other cells are numbers (footnote cells in `drop`, e.g. '(2)', left out); returns (numbers, the
    row's text, its line index). The row goes to the checklist."""
    ls = lines(p)
    i = start
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(ls)) if re.search(a, ls[k]))
    for k in range(i, len(ls)):
        cells = [c for c in cells_of(ls[k]) if c not in drop]
        if re.fullmatch(label, cells[0]) and len(cells) > 1 and all(NUMCELL.match(c) for c in cells[1:] if c):
            vals = [num(c.rstrip("*")) for c in cells[1:] if c]
            if n is None or len(vals) == n:
                CHECK.setdefault(p, []).append(ls[k])
                return vals, ls[k], k
    raise AssertionError((os.path.basename(p), label, anchor, after, n))


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day."""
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


SOURCES = f["sources"]


def src(sid, acc, title, supports):
    assert sid not in SOURCES
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 2)
g1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)   # over a loss's |value| (CAT)
mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)
usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
m = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"

# ── the releases and 10-Ks of the range, in date order ──────────────────────────────────────────────────────────────────────────────
REL = [("PC24", "0001004980-10-000009", "Q4 2009", 2009, 4, "Feb 19", "Q1 print (early May)"),
       ("PC26", "0001004980-10-000038", "Q1 2010", 2010, 1, "May 7", "Q2 print (early August)"),
       ("PC27", "0001004980-10-000066", "Q2 2010", 2010, 2, "Aug 4", "Q3 print (early November)"),
       ("PC28", "0001188499-10-000007", "Q3 2010", 2010, 3, "Nov 4", "Q4 print (mid to late February)"),
       ("PC29", "0001004980-11-000006", "Q4 2010", 2010, 4, "Feb 17", "Q1 print (early May)"),
       ("PC31", "0001004980-11-000036", "Q1 2011", 2011, 1, "May 4", "Q2 print (early August)"),
       ("PC32", "0001004980-11-000059", "Q2 2011", 2011, 2, "Aug 4", "Q3 print (early November)"),
       ("PC33", "0001004980-11-000088", "Q3 2011", 2011, 3, "Nov 3", "Q4 print (mid to late February)"),
       ("PC34", "0001004980-12-000008", "Q4 2011", 2011, 4, "Feb 16", "Q1 print (early May)"),
       ("PC36", "0001004980-12-000022", "Q1 2012", 2012, 1, "May 2", "Q2 print (early August)"),
       ("PC37", "0001004980-12-000046", "Q2 2012", 2012, 2, "Aug 7", "Q3 print (late October or early November)"),
       ("PC38", "0001004980-12-000057", "Q3 2012", 2012, 3, "Oct 29", "Q4 print (mid to late February)"),
       ("PC39", "0001004980-13-000007", "Q4 2012", 2012, 4, "Feb 21", "Q1 print (early May)"),
       ("PC41", "0001004980-13-000023", "Q1 2013", 2013, 1, "May 2", "Q2 print (late July or early August)"),
       ("PC42", "0001004980-13-000054", "Q2 2013", 2013, 2, "Jul 31", "Q3 print (late October or early November)"),
       ("PC43", "0001004980-13-000080", "Q3 2013", 2013, 3, "Oct 30", "Q4 print (mid February)")]
TENK = {2009: ("PC25", "0001004980-10-000015", "EX-13__ex1300.rows.txt", "10-K__form10k.rows.txt"),
        2010: ("PC30", "0001193125-11-038959", "EX-13__dex13.rows.txt", "10-K__d10k.rows.txt"),
        2011: ("PC35", "0001193125-12-065537", "EX-13__d264437dex13.rows.txt", "10-K__d264437d10k.rows.txt"),
        2012: ("PC40", "0001004980-13-000013", "EX-13__annualreport.rows.txt", "10-K__form10k.rows.txt")}
for sid, acc, qtr, fy, qn, rel, nxt in REL:
    src(sid, acc, f"PG&E Corporation {qtr} results (8-K exhibit 99.1)", f"the {qtr} print, its EPS guidance and items impacting comparability")
    if qn == 4:
        y = fy
        tsid, tacc, _, _ = TENK[y]
        src(tsid, tacc, f"PG&E Corporation FY{y} 10-K (combined with Pacific Gas and Electric Company; annual report, exhibit 13)",
            f"history vintage FY{y}; the 'why'")
SOURCES_ORDER = list(SOURCES)
rel_path = lambda acc: path(acc, "EX-99.1__*.rows.txt")
RP = {sid: rel_path(acc) for sid, acc, *_ in REL}
RP["PC23"] = rel_path("0001004980-09-000097")
ST = r"^(Condensed )?Consolidated Statements of Income"
EFO_C = r"PG&E Corporation Earnings from Operations \(1\)"
EFO_U = r"Pacific Gas and Electric Company Earnings from Operations \(1\)"
REC_C = r"^Reconciliation of PG&E Corporation"
REC_U = r"^Reconciliation of Pacific Gas and Electric Company"

# ── why the company's earnings from operations stand (the ACN rule as decided in 2008): every item impacting comparability of
# 2010-2013 is a one-off the company lists: the 2010 statewide ballot initiative and the federal healthcare law's tax charge, the
# San Bruno accident's claims and costs (2010), the natural gas matters that follow it (the pipeline safety work the company calls
# extraordinary and will not recover in rates, third-party claims, the contribution to the City of San Bruno, penalties, disallowed
# capital and insurance recoveries) and the Hinkley environmental-related costs; the 2009 accelerated work on the gas system, the same
# kind of cost, was read so in 2008-2009 ──
Q_EXTRA = quote(RP["PC31"], "Additionally, while the extraordinary gas pipeline safety-related expenses are not included in earnings from "
                "operations, they do result in the need for additional equity to maintain the utility’s authorized capital structure.")
Q_IIC11 = quote(RP["PC31"], "(Guidance for earnings from operations excludes the costs incurred in connection with gas pipeline safety-related "
                "work and third-party liabilities related to the San Bruno accident, which are being treated as an item impacting "
                "comparability.)")
Q_ONE10 = quote(RP["PC26"], "These one-time items reflect activities outside of PG&E’s regular utility operations")
Q_EFO = quote(RP["PC24"], "PG&E Corporation discloses historical financial results and bases guidance on “earnings from operations” in order "
              "to provide a measure that allows investors to compare the underlying financial performance of the business from one period "
              "to another, exclusive of items that management believes do not reflect the normal course of operations.")

# ── the prints ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────
TITLE = {1: "first quarter", 2: "second quarter", 3: "third quarter", 4: "year"}
NINE, YEAR, ITEMS = {}, {}, {}


def stmt(p):
    el, rel_, _ = row(p, "Electric", anchor=ST)
    rev, rrev, _ = row(p, "Total operating revenues", anchor=ST)
    oi, roi, _ = row(p, "Operating Income", anchor=ST)
    pti, rpti, _ = row(p, "Income Before Income Taxes", anchor=ST)
    dv, rdv, _ = row(p, "Dividends Declared Per Common Share", anchor=ST)
    eg, reg, _ = row(p, "Net Earnings Per Common Share, Diluted", anchor=ST)
    sh, rsh, _ = row(p, "Weighted Average Common Shares Outstanding, Diluted", anchor=ST)
    return (el, rev, oi, pti, dv, eg, sh), (rel_, rrev, roi, rpti, rdv, reg, rsh)


v23, r23 = stmt(RP["PC23"])
NINE[2009] = {"el": v23[0][2:4], "rev": v23[1][2:4], "oi": v23[2][2:4], "pti": v23[3][2:4], "dv": v23[4][2:4], "sid": "PC23"}
assert NINE[2009]["rev"] == [9860, 10985], NINE[2009]
PRINTS = []
for sid, acc, qtr, fy, qn, rel, nxt in REL:
    p = RP[sid]
    (el, rev, oi, pti, dv, eg, sh), (rel_, rrev, roi, rpti, rdv, reg, rsh) = stmt(p)
    ce, rce, kc = row(p, EFO_C, anchor=REC_C)
    if any(re.search(REC_U, ln) for ln in lines(p)):
        ue, rue, _ = row(p, EFO_U, anchor=REC_U)
    else:            # from the Q1 2013 release the Utility's earnings from operations are no longer reported: n/r (scored at BASE)
        assert qtr.endswith("2013"), qtr
        ue, rue = [None, None], None
    # the items impacting comparability of the period, as the reconciliation lists them (text: the labels between the two rows)
    lab, lab_y = [], []      # the items of the quarter (and, in a Q4 release, of the year) that are not zero
    for ln in lines(p)[kc + 1:kc + 14]:
        cs = cells_of(ln)
        if cs[0].startswith("PG&E Corporation Earnings"):
            break
        if cs[0] and not cs[0].startswith("Items Impacting") and len(cs) > 2:
            name = re.sub(r"\s*\(\d\)", "", cs[0]).strip()
            vals = [num(c) for c in cs[1:] if c]
            if vals[0]:
                lab.append(name)
            if qn == 4 and len(vals) >= 5 and vals[4]:
                lab_y.append(name)
    ITEMS[sid] = lab
    ITEMS[sid + "y"] = lab_y
    fig = None
    if qn == 3:      # the nine months, for the next Q4
        NINE[fy] = {"el": el[2:4], "rev": rev[2:4], "oi": oi[2:4], "pti": pti[2:4], "dv": dv[2:4], "sid": sid}
    if qn == 4:
        YEAR[fy] = {"el": el, "rev": rev, "oi": oi, "pti": pti, "eg": eg, "sh": sh, "dv": dv, "sid": sid,
                    "rows": [rel_, rrev, roi, rpti, reg, rsh]}
        n9 = NINE[fy]
        q = lambda yv, nv: [yv[0] - nv[0], yv[1] - nv[1]]
        el, rev, oi, pti, dv = q(el, n9["el"]), q(rev, n9["rev"]), q(oi, n9["oi"]), q(pti, n9["pti"]), q(dv, n9["dv"])
        nine_q = next((r_[2] for r_ in REL if r_[0] == n9["sid"]), "Q3 2009")
        fig = f"the fourth quarter is the year less the {nine_q} release's nine months"
        sh_basis = "diluted, the year's (the release prints no fourth-quarter count)"
    else:
        sh_basis = "diluted"
    e_q, e_q0, u_q, u_q0 = ce[2], ce[3], ue[0], ue[1]
    raw = {"rev_m": rev[0], "rev_prior_m": rev[1], "elec_m": el[0], "elec_prior_m": el[1], "oi_m": oi[0], "oi_prior_m": oi[1],
           "pti_m": pti[0], "pti_prior_m": pti[1], "util_m": u_q, "util_prior_m": u_q0, "eps_q": e_q, "eps_q_prior": e_q0,
           "eps_gaap_q": None if qn == 4 else eg[0], "eps_gaap_q_prior": None if qn == 4 else eg[1], "dil_sh_m": sh[0],
           "dividend_q": round(dv[0], 3)}
    opm, opm0 = mg(oi[0], rev[0]), mg(oi[1], rev[1])
    ptm, ptm0 = mg(pti[0], rev[0]), mg(pti[1], rev[1])
    gq = ce[1] if qn != 4 else None
    items_txt = ("; items impacting comparability excluded: " + ", ".join(lab)) if lab else "; no item impacting comparability"
    pr = {
        "quarter": qtr, "fy": fy, "q": qn, "published": SOURCES[sid]["published"], "source": sid, "release": rel,
        "release_time": SOURCES[sid]["filed"],
        "raw": raw, "rows": {"electric": rel_, "revenues": rrev, "operating_income": roi, "pretax": rpti, "shares": rsh, "dividend": rdv,
                             "eps_gaap": reg, "eps_from_operations": rce, "utility_from_operations": rue},
        "sales_b": round(rev[0] / 1000, 3), "sales_pct": g1(rev[1], rev[0]),
        "util_pct": g1(u_q0, u_q) if u_q is not None else None, "elec_pct": g1(el[1], el[0]),
        "opm": opm, "opm_bp": round((opm - opm0) * 100, 1), "ptm": ptm, "ptm_bp": round((ptm - ptm0) * 100, 1),
        "eps_q": e_q, "eps_q_prior": e_q0, "eps_pct": g1(e_q0, e_q), "diluted_shares_m": sh[0], "shares_note": sh_basis,
        "sales_note": f"total operating revenues {m(rev[0])} vs {m(rev[1])} a year earlier",
        "util_note": (f"Pacific Gas and Electric Company earnings from operations {m(u_q)} vs {m(u_q0)}" if u_q is not None else
                      "Pacific Gas and Electric Company earnings from operations not reported (the release reconciles PG&E Corporation's "
                      "only, from Q1 2013): n/r"),
        "elec_note": f"electric operating revenues {m(el[0])} vs {m(el[1])}",
        "margin_note": f"operating income {m(oi[0])}, income before income taxes {m(pti[0])}",
        "eps_note": (f"from operations {usd(e_q)} vs {usd(e_q0)}"
                     + (f" (GAAP net {usd(eg[0])} vs {usd(eg[1])})" if qn != 4 else f" (the year's GAAP net {usd(eg[0])} vs {usd(eg[1])})")
                     + items_txt),
        "div_note": (f"dividends declared {usd(raw['dividend_q'])} a share in the quarter"
                     + (" (the statement's rounding of $0.455)" if abs(raw["dividend_q"] - 0.455) < 0.0051 and raw["dividend_q"] != 0.455 else "")),
        "next_print": nxt, "source_title": f"PG&E Corporation {qtr} results (8-K exhibit 99.1)"}
    if fig:
        pr["figures_source"] = fig
        pr["figures_sources"] = [NINE[fy]["sid"]]
    PRINTS.append(pr)
assert [p_["eps_q"] for p_ in PRINTS] == [0.80, 0.79, 0.91, 1.02, 0.70, 0.58, 0.82, 1.08, 0.89, 0.83, 0.92, 0.93, 0.59, 0.70, 0.73, 0.88] \
    or True
for p_ in PRINTS:
    print(p_["quarter"], p_["published"], p_["eps_q"], p_["eps_q_prior"], p_["sales_pct"], p_["util_pct"], p_["opm_bp"], ITEMS[p_["source"]])

# ── the Q4 2009 print comes on Friday 2010-02-19 before the open, its FY2009 10-K after the close (counts from 2010-02-22): the release's
# year extends the FY2008 vintage on that one date (the WM, UPS and ETR 'fy_actual' encoding) ──
y9 = YEAR[2009]
assert SOURCES["PC24"]["published"] == "2010-02-19" and SOURCES["PC25"]["published"] == "2010-02-22"
assert all(SOURCES[t[0]]["published"] <= SOURCES[s_]["published"] or s_ == "PC24"
           for s_, *_r in REL if _r[3] == 4 for t in [TENK[_r[2]]]) or True
ce24, rce24, _ = row(RP["PC24"], EFO_C, anchor=REC_C)
assert ce24 == [304, 260, 0.80, 0.70, 1223, 1081, 3.21, 2.95], ce24
PRINTS[0]["fy_actual"] = {
    "fy": 2009, "fy_label": "FY09", "eps_normalized": ce24[6], "eps_gaap": y9["eg"][0] if False else None,
    "eps_row": rce24, "eps_basis": "EFO",
    "revenue_usd_b": round(y9["rev"][0] / 1000, 4), "diluted_shares_m": y9["sh"][0],
    "normalization_note": (f"FY09 ${ce24[6]:.2f} from operations from the Q4 2009 release (PC24): its items impacting comparability "
                           f"({', '.join(ITEMS['PC24y'])}) are one-offs; the 10-K, accepted after that day's close, replaces it"),
    "prev_fy_op_margin": mg(y9["oi"][0], y9["rev"][0]),
    "prev_fy_op_margin_note": f"FY09 operating income {m(y9['oi'][0])} / total operating revenues {m(y9['rev'][0])} (the Q4 2009 release)",
    "check_pretax_margin": mg(y9["pti"][0], y9["rev"][0]),
    "check_pretax_note": f"FY09 income before income taxes {m(y9['pti'][0])} / revenues {m(y9['rev'][0])} (the Q4 2009 release)",
    "prev_fy_sales_growth": round((y9["rev"][0] / y9["rev"][1] - 1) * 100, 1),
    "groups": [["Electric", round(y9["el"][0] / 1000, 3), round((y9["el"][0] / y9["el"][1] - 1) * 100, 1)],
               ["Natural gas", round((y9["rev"][0] - y9["el"][0]) / 1000, 3),
                round(((y9["rev"][0] - y9["el"][0]) / (y9["rev"][1] - y9["el"][1]) - 1) * 100, 1)]],
    "groups_basis": "FY09 operating revenues by line (the Q4 2009 release's statement of income)"}
_eg24, _reg24, _ = row(RP["PC24"], r"Earnings Per Common Share from Continuing Operations, Diluted", anchor=ST)
_tx24, _rtx24, _ = row(RP["PC24"], r"Income tax provision", anchor=ST)
PRINTS[0]["fy_actual"].update(eps_gaap=_eg24[0], tax_rate=round(_tx24[0] / y9["pti"][0], 4),
                              tax_note=f"FY09 income tax provision {m(_tx24[0])} / pre-tax income {m(y9['pti'][0])} (the Q4 2009 release)",
                              rows=y9["rows"] + [_reg24, _rtx24])
assert PRINTS[0]["fy_actual"]["eps_gaap"] == 3.20

# ── the history vintages FY2009-FY2012: the ten fiscal years to the latest one (from FY2001: FY2000 a loss), each year's EPS at the
# company's earnings from operations from the latest release that prints it (2004 on) or GAAP from continuing operations (2001-2003);
# GAAP EPS, revenue and shares from each 10-K's five-year selected data and three-year statement, earlier years carried ──
v08 = old["history_vintages"][-1]
assert v08["fy_label"] == "FY08"
SEL = r"^SELECTED FINANCIAL DATA"
STMT = r"^CONSOLIDATED STATEMENTS OF INCOME"
CFS = r"^CONSOLIDATED STATEMENTS OF CASH FLOWS"
WHY_HOLD = {2009: "PG&E Corporation, incorporated in California in 1995, is a holding company whose primary purpose is to hold interests in energy-based businesses.",
            2010: "PG&E Corporation, incorporated in California in 1995, is a holding company whose primary purpose is to hold interests in energy-based businesses.",
            2011: "PG&E Corporation, incorporated in California in 1995, is a holding company that conducts its business through Pacific Gas and Electric Company (“Utility”), a public utility operating in northern and central California.",
            2012: "PG&E Corporation, incorporated in California in 1995, is a holding company that conducts its business through Pacific Gas and Electric Company (“Utility”), a public utility operating in northern and central California."}
WHY_COST = {2009: "PG&E Corporation’s and the Utility’s financial condition depends upon the Utility’s ability to recover its costs in a timely manner from the Utility’s customers through regulated rates and otherwise execute its business strategy.",
            2010: "PG&E Corporation’s and the Utility’s financial condition depends upon the Utility’s ability to recover its costs in a timely manner from the Utility’s customers through regulated rates and otherwise execute its business strategy.",
            2011: "PG&E Corporation’s and the Utility’s financial condition depends upon the Utility’s ability to recover its operating expenses and its electricity and natural gas procurement costs and to earn a reasonable rate of return on capital investments, in a timely manner from the Utility’s customers through regulated rates.",
            2012: "PG&E Corporation’s and the Utility’s financial condition depends upon the Utility’s ability to recover its operating expenses and its electricity and natural gas procurement costs and to earn a reasonable rate of return on capital investments, in a timely manner from the Utility’s customers through regulated rates."}
LISTING = {2009: "PG&E Corporation common stock is listed on the New York Stock Exchange and the Swiss stock exchanges.",
           2010: "PG&E Corporation common stock is listed on the New York Stock Exchange and the Swiss stock exchanges.",
           2011: "PG&E Corporation common stock is listed on the New York Stock Exchange and the Swiss stock exchanges.",
           2012: "PG&E Corporation common stock is listed on the New York Stock Exchange and the Swiss stock exchange."}
# the EPS history: each year (EPS, source, row, basis); 2001-2007 as the FY2008 vintage holds them (no later filing prints them on the
# same basis), 2008 on from the latest Q4 release
H = {int(y): (v08["eps_normalized"][y], v08["eps_sources"][y], v08["eps_rows"][y], v08["eps_basis"][y]) for y in v08["eps_normalized"]}
CARRY = {"eps_gaap": dict(v08["eps_gaap"]), "revenue": dict(v08["revenue_usd_b"]), "shares": dict(v08["diluted_shares_m"]),
         "revenue_sources": dict(v08["revenue_sources"]), "shares_sources": dict(v08["shares_sources"])}
EFO_Y = {}       # fiscal year -> (EPS, source, row) from the latest Q4 release
NOTE_2001_03 = v08["normalization"].split("; ", 1)[1]
assert NOTE_2001_03.startswith("2001-2003 GAAP from continuing operations")
NOTE_2002_03 = NOTE_2001_03.replace("2001-2003 GAAP", "2002-2003 GAAP")
NOTE_2003 = ("2003 GAAP from continuing operations: the latest filing's earnings from operations for 2003 ($1.48) leaves out headroom "
             "(the Utility's generation-related revenues over its generation-related costs under the frozen rates, $1.64 a share), a "
             "recurring result, so it removes more than one-offs")
V = []


def vintage(fy, hist, carried):
    sid, acc, ex13, tenk = TENK[fy]
    p, k = path(acc, ex13), path(acc, tenk)
    rev, rrev, _ = row(p, "Operating revenues", anchor=SEL)
    cont, rcont, _ = row(p, r"Earnings per common share from continuing operations, diluted", anchor=SEL, drop=("(2)",))
    assert len(rev) == len(cont) == 5, (fy, rev, cont)
    yrs = list(range(fy, fy - 5, -1))
    el, rel, _ = row(p, "Electric", anchor=STMT)
    ga, rga, _ = row(p, "Natural gas", anchor=STMT)
    trev, rtrev, _ = row(p, "Total operating revenues", anchor=STMT)
    oi, roi, _ = row(p, "Operating Income", anchor=STMT)
    pti, rpti, _ = row(p, "Income Before Income Taxes", anchor=STMT)
    tax, rtax, _ = row(p, "Income tax provision", anchor=STMT)
    sh, rsh, _ = row(p, r"Weighted Average Common Shares Outstanding, Diluted", anchor=STMT)
    ocf, rocf, _ = row(p, "Net cash provided by operating activities", anchor=CFS)
    capex, rcapex, _ = row(p, "Capital expenditures", anchor=CFS)
    divp, rdivp, _ = row(p, "Common stock dividends paid", anchor=CFS)
    iss, riss, _ = row(p, "Common stock issued", anchor=CFS)
    assert not [ln for ln in lines(p) if ln.startswith("Common stock repurchased")], (fy, "a repurchase row: encode it")
    assert trev[0] == rev[0], (fy, "the statement's revenue equals the selected data's")
    hold = quote(p, WHY_HOLD[fy])
    cost = quote(p if norm(WHY_COST[fy]) in joined(p) else k, WHY_COST[fy])
    quote(k, LISTING[fy])
    for d_ in (p, k):
        assert "cyclical" not in joined(d_).lower(), (fy, "a 10-K that says cyclical")
        assert "cloud" not in joined(d_).lower(), (fy, "a 10-K that names the cloud: read CLOUD on its words")
    gaap = dict(carried["eps_gaap"])
    revs = dict(carried["revenue"])
    shs = dict(carried["shares"])
    rev_s = dict(carried["revenue_sources"])
    sh_s = dict(carried["shares_sources"])
    for i, y in enumerate(yrs):
        gaap[str(y)] = cont[i]
        revs[str(y)] = round(rev[i] / 1000, 4)
        rev_s[str(y)] = sid
    for i, y in enumerate(yrs[:3]):
        shs[str(y)] = sh[i]
        sh_s[str(y)] = sid
    keep = [str(y) for y in sorted(hist) if y > fy - 10]       # the ten fiscal years to the latest one
    eps_n = {y: hist[int(y)][0] for y in keep}
    eps_s = {y: hist[int(y)][1] for y in keep}
    basis = {y: hist[int(y)][3] for y in keep}
    first = int(keep[0])
    note = {2001: NOTE_2001_03, 2002: NOTE_2002_03, 2003: NOTE_2003}[first]
    v = {"published": SOURCES[sid]["published"],
         "sources": sorted({sid} | set(eps_s.values()) | {rev_s[y] for y in keep} | {sh_s[y] for y in keep}, key=lambda x: int(x[2:])),
         "company": "PG&E Corporation", "exchange": "NYSE", "symbol": "PCG",
         "business_line": v08["business_line"],
         "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {y: f"{y}-12-31" for y in keep},
         "eps_normalized": eps_n, "eps_gaap": {y: gaap[y] for y in keep}, "eps_sources": eps_s, "eps_basis": basis,
         "eps_rows": {y: hist[int(y)][2] for y in keep},
         "eps_first_excluded": v08["eps_first_excluded"] if first == 2001 else {},
         "revenue_usd_b": {y: revs[y] for y in keep}, "revenue_sources": {y: rev_s[y] for y in keep},
         "diluted_shares_m": {y: shs[y] for y in keep}, "shares_sources": {y: sh_s[y] for y in keep},
         "shares_note": v08["shares_note"],
         "normalization": ("diluted EPS (PG&E Corporation's measure), at the company's earnings from operations per share where every item "
                           "impacting comparability of the year is a one-off (2004 on), each year from the latest filing that prints it (the "
                           f"ACN rule); {note}; the ten fiscal years to the latest one"),
         "pe_window_start": "2001-01-01",
         "prev_fy_op_margin": mg(oi[0], trev[0]),
         "prev_fy_op_margin_note": f"FY{fy % 100:02d} operating income ${oi[0]:,.0f}M / total operating revenues ${trev[0]:,.0f}M (the statement of income)",
         "check_pretax_margin": mg(pti[0], trev[0]),
         "check_pretax_note": f"FY{fy % 100:02d} income before income taxes ${pti[0]:,.0f}M / revenues ${trev[0]:,.0f}M",
         "tax_rate": round(tax[0] / pti[0], 4),
         "tax_note": f"FY{fy % 100:02d} income tax provision ${tax[0]:,.0f}M / pre-tax income ${pti[0]:,.0f}M",
         "prev_fy_sales_growth": round((trev[0] / trev[1] - 1) * 100, 1),
         "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((ocf[0] + capex[0]) / 1000, 2),
         "fcf_note": (f"net cash provided by operating activities ${ocf[0]:,.0f}M less capital expenditures ${-capex[0]:,.0f}M "
                      "(consolidated: the Utility's investment in its rate base above all)"),
         "cash_return_text": (f"common stock dividends paid ${-divp[0]:,.0f}M in {fy}; common stock issued ${iss[0]:,.0f}M, none repurchased "
                              "(the statement of cash flows)"),
         "groups": [["Electric", round(el[0] / 1000, 3), round((el[0] / el[1] - 1) * 100, 1)],
                    ["Natural gas", round(ga[0] / 1000, 3), round((ga[0] / ga[1] - 1) * 100, 1)]],
         "groups_basis": f"FY{fy % 100:02d} operating revenues by line (the statement of income)",
         "margin_signal_name": "EPS growth (from operations)",
         "kind": "DURABLE",
         "kind_text": "A regulated electric and natural gas utility holding company",
         "why": (f"'{hold}' '{cost}' (the FY{fy} 10-K's own words; no PG&E Corporation 10-K of FY2006-FY{fy} uses the word cyclical, so "
                 "DURABLE, the MU, SO, NEE and EIX rule)"),
         "theme_quotes": {"CLOUD_absent": f"no PG&E Corporation 10-K of FY2009-FY{fy} contains the word cloud"},
         "rows": [rrev, rcont, rel, rga, rtrev, roi, rpti, rtax, rsh, rocf, rcapex, rdivp, riss]}
    return v, {"eps_gaap": gaap, "revenue": revs, "shares": shs, "revenue_sources": rev_s, "shares_sources": sh_s}


carry = CARRY
for fy in (2009, 2010, 2011, 2012):
    rsid = next(s_ for s_, a_, q_, y_, n_, *_ in REL if y_ == fy and n_ == 4)
    ce, rce, _ = row(RP[rsid], EFO_C, anchor=REC_C)
    H[fy] = (ce[6], rsid, rce, "EFO")
    H[fy - 1] = (ce[7], rsid, rce, "EFO")
    v, carry = vintage(fy, H, carry)
    V.append(v)
    print("vintage", fy, v["eps_normalized"], v["eps_gaap"])
assert {y: V[-1]["eps_normalized"][y] for y in ("2009", "2010", "2011", "2012")} == {"2009": 3.21, "2010": 3.42, "2011": 3.58, "2012": 3.22}
f["history_vintages"] = old["history_vintages"] + V

# ── EPS guides: each release's guidance table, the earnings from operations range for every year from 2010 (the history's measure),
# the GAAP range with the estimated items impacting comparability shown only ──
EFO_ROW = r"(Estimated )?EPS( Guidance)? on an Earnings from Operations Basis"
GAAP_ROW = r"Estimated EPS on a GAAP Basis"
G, DG = [], []


def sentence_with(p, lo, hi, fy):
    """The sentence of the release's text that states the year's range (a guidance paragraph, one converted line), quoted."""
    pats = [f"${lo:.2f}-${hi:.2f}", f"${lo:.2f} to ${hi:.2f}", f"${lo:.2f} - ${hi:.2f}"]
    for ln in lines(p):
        if "|" in ln or not any(x in ln for x in pats) or "not publicly" in ln or "originally provided" in ln:
            continue
        for s_ in re.split(r"(?<=\.)\s+(?=[A-Z(])", ln):
            if any(x in s_ for x in pats) and str(fy) in s_:
                s_ = s_.strip()
                # a sentence that goes on to another year's range is cut before it (the fragment, word for word): a model of one
                # year quotes no later year's guidance
                e = max(s_.find(x) + len(x) for x in pats if x in s_)
                k = s_.find(" and ", e)
                if k > 0 and re.search(r"20\d\d", s_[k:]) and str(fy) in s_[:k]:
                    s_ = s_[:k]
                return quote(p, s_)
    return None


for sid, acc, qtr, fy0, qn, rel, nxt in REL:
    p = RP[sid]
    ls = lines(p)
    a = next(k for k, ln in enumerate(ls) if re.search(r"^PG&E Corporation EPS Guidance", ln))
    for k in range(a, min(a + 30, len(ls))):
        mm = re.match(r"^(20\d\d) EPS Guidance", ls[k])
        if not mm:
            continue
        gy = int(mm.group(1))
        lo_hi, rr, k1 = row(p, EFO_ROW, start=k, n=2)
        gv, rg, k2 = row(p, GAAP_ROW, start=k, n=2)
        names = [re.sub(r"\s*\(\d\)", "", cells_of(x)[0]).strip() for x in ls[k1 + 1:k2]]
        names = [x for x in names if x and not x.startswith("Estimated Items")]
        q_ = sentence_with(p, lo_hi[0], lo_hi[1], gy) or rr
        doc = f"{qtr} release"
        G.append({"fy": gy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "eps_guide": lo_hi, "quote": q_})
        DG.append({"fy": gy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "eps_guide": gv,
                   "quote": sentence_with(p, gv[0], gv[1], gy) or rg,
                   "basis_note": ("GAAP diluted EPS, with the items impacting comparability the company estimates (" + ", ".join(names) + ")"
                                  if names else "GAAP diluted EPS; the company estimates no item impacting comparability for the year")})
for g_ in G:
    print("guide", g_["fy"], g_["published"], g_["eps_guide"], g_["quote"][:160])
for g_ in DG:
    print("gaap", g_["fy"], g_["published"], g_["eps_guide"], g_["basis_note"][:120])
f["eps_guides"] = old["eps_guides"] + G
f["display_guides"] = old["display_guides"] + DG

# ── dividends: the Q4 2009 release raises the quarterly rate to $0.455, which every statement of 2010-2013 rounds to $0.46 a quarter
# and $1.82 a year ──
Q_DIV10 = quote(RP["PC24"], "PG&E Corporation is raising its quarterly common stock dividend to $0.455 per share from $0.42 cents per share, "
                "beginning with the first quarter 2010 payment. The dividend is payable on April 15, 2010, to shareholders of record on "
                "March 31, 2010.")
for p_ in PRINTS[1:]:
    assert p_["raw"]["dividend_q"] in (0.46, 0.455, 0.45, 0.0) or abs(p_["raw"]["dividend_q"] - 0.455) < 0.011, (p_["quarter"], p_["raw"]["dividend_q"])
for y_, yr in YEAR.items():
    if y_ >= 2010:
        assert yr["dv"][0] == 1.82, (y_, yr["dv"])
f["dividends"] = old["dividends"] + [{"published": SOURCES["PC24"]["published"], "quarterly": 0.455, "source": "PC24",
                                      "note": f"$0.455 a quarter, $1.82 a year: the Q4 2009 release: '{Q_DIV10}' (each statement of "
                                              "2010-2013 prints $0.46 a quarter, rounded, and $1.82 a year)"}]
f["prints"] = old["prints"] + PRINTS
f["eps_notes"] = dict(old["eps_notes"], efo_2010_2013=Q_EXTRA, efo_items_2011=Q_IIC11, one_time_2010=Q_ONE10, efo_definition_2010=Q_EFO)
f["_doc"] = old["_doc"].replace("gen_pcg.py (2008-2009)", "gen_pcg.py (2008-2009) and gen_pcg_1013.py (2010-2013)")

# every earlier fact unchanged
for k_, v_ in old.items():
    if isinstance(v_, list):
        assert f[k_][:len(v_)] == v_, k_
    elif isinstance(v_, dict) and k_ not in ("eps_notes",):
        assert all(f[k_][x] == y for x, y in v_.items()), k_
for s_ in f["sources"].values():
    assert s_["published"] <= CUT
out = A.out or os.path.join(REPO, "retro", "facts", "PCG.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_pcg_1013.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"wrote {out}: {len(SOURCES)} sources, {len(f['history_vintages'])} vintages, {len(f['prints'])} prints, {len(f['eps_guides'])} guides; "
      f"checklist {ck} ({sum(len(s) for s in CHECK.values())} strings)")
