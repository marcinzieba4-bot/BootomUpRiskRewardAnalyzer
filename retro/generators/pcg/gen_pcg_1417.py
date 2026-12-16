#!/usr/bin/env python3
"""Extend retro/facts/PCG.json with 2014-2017 (filings accepted 2014-01-01 to 2017-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_pcg.py and gen_pcg_1013.py: each raw figure is read from its own labelled row of a named table (the
row text is kept in the fact and written to the verbatim checklist), every rate, margin and change is computed, and every quote is
asserted present in its own filing word for word. Only filings accepted on or before 2017-12-31 are read (and the Q3 2013 release, PC43,
for the nine months the Q4 2013 print subtracts). The downloads (keep them outside the repo, e.g. the session scratchpad), beside the ones
gen_pcg.py and gen_pcg_1013.py list:

    python3 retro/tools/edgar.py index 1004980 <dir>
    python3 retro/tools/edgar.py fetch 1004980 <dir> --from 2013-10-30 --to 2017-12-31 --forms 8-K 8-K/A 10-K 10-K/A

    python3 -I retro/generators/pcg/gen_pcg_1417.py --filings <dir> [--facts-in <2008-2013 sheet>] [--out retro/facts/PCG.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_pcg_1417.json

--facts-in is the 2008-2013 sheet gen_pcg_1013.py writes (default: retro/facts/PCG.json, which must then hold 2008-2013 only). What
the batch reads and decides is in retro/README.md, "PCG 2014-2017". Later ranges append the same way (a gen_pcg_1821.py reading this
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
START, CUT = "2014-01-01", "2017-12-31"
CIK = 1004980
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("PCG")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "PCG.json"), encoding="utf-8"))
assert all(s["published"] <= "2013-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2013 sheet"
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
    t = t.replace(",", "").replace("$", "").replace(" ", "").replace("~", "").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


NUMCELL = re.compile(r"^\$?\s*\(?-?\$?\s*(\d[\d,]*(\.\d+)?|\.\d+)\)?\*?$|^[—–-]{1,2}$")


def cells_of(line):
    line = re.sub(r"\(\$ \| ([\d.,]+)\)", r"(\1)", line)
    line = re.sub(r"\$ \| ", "", line)
    return [c.strip() for c in line.split("|")]


def anchor_at(p, pat, follow, within=3):
    """The line index of the first line matching `pat` followed within `within` lines by a line matching `follow` (a statement's own
    heading, not a table of contents entry)."""
    ls = lines(p)
    for k, ln in enumerate(ls):
        if re.search(pat, ln) and any(re.search(follow, x) for x in ls[k + 1:k + 1 + within]):
            return k
    raise AssertionError((os.path.basename(p), pat, follow))


def row(p, label, anchor=None, after=None, n=None, start=0, drop=(), stop=None):
    """The first row of a converted filing whose label matches `label` (a regex on the first cell), at or after the first line matching
    `anchor` (and then `after`), whose other cells are numbers (footnote cells in `drop` left out); returns (numbers, the row's text, its
    line index). The row goes to the checklist."""
    ls = lines(p)
    i = start
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(ls)) if re.search(a, ls[k]))
    for k in range(i, stop or len(ls)):
        cells = [c for c in cells_of(ls[k]) if c not in drop]
        if re.fullmatch(label, cells[0]) and len(cells) > 1 and all(NUMCELL.match(c) for c in cells[1:] if c):
            vals = [num(c.rstrip("*")) for c in cells[1:] if c]
            if n is None or len(vals) == n:
                CHECK.setdefault(p, []).append(ls[k])
                return vals, ls[k], k
    raise AssertionError((os.path.basename(p), label, anchor, after, n))


def pub(acc, lo=START):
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
    assert lo <= day <= CUT, (acc, day)
    return day, when


SOURCES = f["sources"]


def src(sid, acc, title, supports):
    assert sid not in SOURCES
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


g1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)   # over a loss's |value| (CAT)
mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)
usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
m = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"

# ── the releases and 10-Ks of the range, in date order ──────────────────────────────────────────────────────────────────────────────
REL = [("PC44", "0001004980-14-000020", "Q4 2013", 2013, 4, "Feb 11", "Q1 print (early May)"),
       ("PC46", "0001004980-14-000041", "Q1 2014", 2014, 1, "May 1", "Q2 print (late July or early August)"),
       ("PC47", "0001004980-14-000067", "Q2 2014", 2014, 2, "Jul 31", "Q3 print (late October or early November)"),
       ("PC48", "0001004980-14-000089", "Q3 2014", 2014, 3, "Oct 28", "Q4 print (mid February)"),
       ("PC49", "0001004980-15-000005", "Q4 2014", 2014, 4, "Feb 10", "Q1 print (late April or early May)"),
       ("PC51", "0001004980-15-000035", "Q1 2015", 2015, 1, "Apr 29", "Q2 print (late July or early August)"),
       ("PC52", "0001140361-15-028916", "Q2 2015", 2015, 2, "Jul 29", "Q3 print (late October or early November)"),
       ("PC53", "0001140361-15-038724", "Q3 2015", 2015, 3, "Oct 28", "Q4 print (mid February)"),
       ("PC54", "0001140361-16-053830", "Q4 2015", 2015, 4, "Feb 18", "Q1 print (early May)"),
       ("PC56", "0001140361-16-063169", "Q1 2016", 2016, 1, "May 4", "Q2 print (late July or early August)"),
       ("PC57", "0001140361-16-073622", "Q2 2016", 2016, 2, "Jul 28", "Q3 print (late October or early November)"),
       ("PC58", "0001140361-16-084821", "Q3 2016", 2016, 3, "Nov 4", "Q4 print (mid February)"),
       ("PC59", "0001193125-17-045959", "Q4 2016", 2016, 4, "Feb 16", "Q1 print (early May)"),
       ("PC61", "0001193125-17-153004", "Q1 2017", 2017, 1, "May 2", "Q2 print (late July or early August)"),
       ("PC62", "0001193125-17-237505", "Q2 2017", 2017, 2, "Jul 27", "Q3 print (late October or early November)"),
       ("PC63", "0001193125-17-330329", "Q3 2017", 2017, 3, "Nov 2", "Q4 print (mid February)")]
TENK = {2013: ("PC45", "0001004980-14-000023", "EX-13*.rows.txt", "10-K__*.rows.txt"),
        2014: ("PC50", "0001004980-15-000010", "10-K__form10k.rows.txt", "10-K__form10k.rows.txt"),
        2015: ("PC55", "0001004980-16-000065", "10-K__form10k.rows.txt", "10-K__form10k.rows.txt"),
        2016: ("PC60", "0001004980-17-000006", "10-K__form10k.rows.txt", "10-K__form10k.rows.txt")}
for sid, acc, qtr, fy, qn, rel, nxt in REL:
    src(sid, acc, f"PG&E Corporation {qtr} results (8-K exhibit 99.1)", f"the {qtr} print, its EPS guidance and items impacting comparability")
    if qn == 4:
        tsid, tacc, _, _ = TENK[fy]
        src(tsid, tacc, f"PG&E Corporation FY{fy} 10-K (combined with Pacific Gas and Electric Company"
            + ("; annual report, exhibit 13)" if fy == 2013 else ")"), f"history vintage FY{fy}; the 'why'")
DIV = [("PC64", "0001140361-16-066588", "8-K of 2016-05-23 (dividend increase)"),
       ("PC65", "0001140361-17-023109", "8-K of 2017-05-31 (dividend increase)"),
       ("PC66", "0001193125-17-375028", "8-K of 2017-12-20 (dividend suspension)")]
for sid, acc, title in DIV:
    src(sid, acc, f"PG&E Corporation {title}", "the quarterly common stock dividend")
# every release came before the open; a Q4 release's 10-K is public by the first weekly date after it (the first trading day after the
# release), so no Q4 print extends a vintage
for sid, acc, qtr, fy, qn, rel, nxt in REL:
    assert "before the open" in SOURCES[sid]["filed"], (qtr, SOURCES[sid]["filed"])
    if qn == 4:
        nxt_day = min(d for d in TDAYS if d > SOURCES[sid]["published"])
        assert SOURCES[TENK[fy][0]]["published"] <= nxt_day, (qtr, "a Q4 print ahead of its 10-K: encode fy_actual")
rel_path = lambda acc: sorted(glob.glob(os.path.join(SP, "*", acc, "EX-99.*1_*.rows.txt")))[0]
RP = {sid: rel_path(acc) for sid, acc, *_ in REL}
RP["PC43"] = rel_path("0001004980-13-000080")
ST = r"(?i)^(Condensed )?Consolidated Statements of Income$"
CO = r"(PG&E Corporation(’s|'s)? )?"
EFO_C = CO + r"Earnings from Operations \(\d+\)"
GAAP_C = CO + r"Earnings on a GAAP basis"
REC_C = r"^Reconciliation of PG&E Corporation"
REC_U = r"^Reconciliation of Pacific Gas and Electric Company"

# ── why the company's earnings from operations stand (the ACN rule as decided in 2008, the natural gas matters read as one-offs in
# 2010-2013): every item impacting comparability of 2014-2017 is a one-off the company lists: the natural gas matters (pipeline-related
# expenses, disallowed capital, the CPUC's San Bruno fines and penalties, legal and regulatory expenses, third-party claims, insurance
# recoveries), the Hinkley environmental-related costs, the Butte fire's costs net of insurance (a wildfire's third-party claims, as the
# San Bruno accident's were read), the 2015 GT&S rate case's capital disallowance and its revenue for 2015 recorded in 2016 (a prior
# year's revenue), the Diablo Canyon settlement-related disallowance and the derivative litigation settlement's net benefit ──
Q_GUIDE_ASSUME = quote(RP["PC63"], "On a non-GAAP basis, the guidance range for projected 2017 earnings from operations remains unchanged at "
                       "$3.55 to $3.75 per share, which assumes no material financial impact from the Northern California wildfires "
                       "beyond the direct restoration and repair costs, the insurance reinstatement and some legal expenses.")
Q_EFO14 = quote(RP["PC44"], "PG&E Corporation discloses historical financial results based on “earnings from operations” in order to provide "
                "a measure that allows investors to compare the underlying financial performance of the business from one period to "
                "another, exclusive of items that management believes do not reflect the normal course of operations.")
Q_BUTTE = quote(RP["PC56"], "PG&E Corporation is adjusting its previously issued guidance range for projected GAAP earnings to $2.41 to $2.73 "
                "per share, to reflect estimated costs associated with the Butte fire.")

# ── the prints ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────
NINE, YEAR, ITEMS = {}, {}, {}


def stmt(p):
    k0 = anchor_at(p, ST, r"\(in millions|\(Unaudited\)|^Year ended|^Three Months", 4)
    el, rel_, _ = row(p, "Electric", start=k0)
    rev, rrev, _ = row(p, "Total operating revenues", start=k0)
    oi, roi, _ = row(p, "Operating Income", start=k0)
    pti, rpti, _ = row(p, r"(Income|Loss|Income \(Loss\)) Before Income Taxes", start=k0)
    tx, rtx, _ = row(p, r"Income tax .*", start=k0)
    eg, reg, ke = row(p, "Net Earnings Per Common Share, Diluted", start=k0)
    sh, rsh, _ = row(p, "Weighted Average Common Shares Outstanding, Diluted", start=k0)
    try:            # the Q4 releases' statements print no dividend row
        dv, rdv, kd = row(p, "Dividends Declared Per Common Share", start=k0, stop=ke + 3)
    except AssertionError:
        dv, rdv = None, None
    return (el, rev, oi, pti, dv, eg, sh, tx), (rel_, rrev, roi, rpti, rdv, reg, rsh, rtx)


def recon(p, qn):
    """PG&E Corporation's earnings from operations row and the items impacting comparability of the period (labels of the rows
    between the GAAP row and the earnings-from-operations row whose cells are as many as theirs; a label split over two lines is
    joined); from Q1 2017 the table starts from GAAP earnings, so the two rows are found in either order."""
    k = next(i for i, ln in enumerate(lines(p)) if re.search(REC_C, ln))
    ce, rce, ke = row(p, EFO_C, start=k)
    ga, rga, kg = row(p, GAAP_C, start=k)
    assert abs(ke - kg) < 25, (p, ke, kg)
    lab, lab_y = [], []
    ls = lines(p)
    for i in range(min(ke, kg) + 1, max(ke, kg)):
        cs = cells_of(ls[i])
        vals = [c for c in cs[1:] if c]
        if len(vals) != len(ce) or not all(NUMCELL.match(c) for c in vals):
            continue
        name = cs[0]
        if name[:1].islower():
            name = cells_of(ls[i - 1])[0] + " " + name
        name = re.sub(r"\s*\(\d\)", "", name).strip()
        v = [num(c) for c in vals]
        if v[0]:
            lab.append(name)
        if qn == 4 and v[4]:
            lab_y.append(name)
    assert not any(re.search(REC_U, ln) for ln in ls), (p, "a Utility reconciliation: read it")
    return ce, rce, ga, lab, lab_y


v43, r43 = stmt(RP["PC43"])
NINE[2013] = {"el": v43[0][2:4], "rev": v43[1][2:4], "oi": v43[2][2:4], "pti": v43[3][2:4], "dv": v43[4][2:4], "sid": "PC43"}
assert NINE[2013]["rev"] == [11623, 11210], NINE[2013]
PRINTS = []
for sid, acc, qtr, fy, qn, rel, nxt in REL:
    p = RP[sid]
    (el, rev, oi, pti, dv, eg, sh, tx), (rel_, rrev, roi, rpti, rdv, reg, rsh, rtx) = stmt(p)
    ce, rce, ga, lab, lab_y = recon(p, qn)
    ITEMS[sid], ITEMS[sid + "y"] = lab, lab_y
    fig = None
    if qn == 3:      # the nine months, for the next Q4
        NINE[fy] = {"el": el[2:4], "rev": rev[2:4], "oi": oi[2:4], "pti": pti[2:4], "dv": dv[2:4], "sid": sid}
    if qn == 4:
        YEAR[fy] = {"el": el, "rev": rev, "oi": oi, "pti": pti, "eg": eg, "sh": sh, "tx": tx, "sid": sid,
                    "rows": [rel_, rrev, roi, rpti, reg, rsh, rtx]}
        n9 = NINE[fy]
        q = lambda yv, nv: [yv[0] - nv[0], yv[1] - nv[1]]
        el, rev, oi, pti = q(el, n9["el"]), q(rev, n9["rev"]), q(oi, n9["oi"]), q(pti, n9["pti"])
        dv = None if dv is None else q(dv, n9["dv"])     # the year's dividends less the nine months' (where the statement prints them)
        nine_q = next((r_[2] for r_ in REL if r_[0] == n9["sid"]), "Q3 2013")
        fig = f"the fourth quarter is the year less the {nine_q} release's nine months"
        sh_basis = "diluted, the year's (the release prints no fourth-quarter count)"
    else:
        sh_basis = "diluted"
    e_q, e_q0 = (ce[6], ce[7]) if False else (ce[2], ce[3])
    dq = None if dv is None else round(dv[0], 3)
    raw = {"rev_m": rev[0], "rev_prior_m": rev[1], "elec_m": el[0], "elec_prior_m": el[1], "oi_m": oi[0], "oi_prior_m": oi[1],
           "pti_m": pti[0], "pti_prior_m": pti[1], "util_m": None, "util_prior_m": None, "eps_q": e_q, "eps_q_prior": e_q0,
           "eps_gaap_q": None if qn == 4 else eg[0], "eps_gaap_q_prior": None if qn == 4 else eg[1], "dil_sh_m": sh[0],
           "dividend_q": dq}
    opm, opm0 = mg(oi[0], rev[0]), mg(oi[1], rev[1])
    ptm, ptm0 = mg(pti[0], rev[0]), mg(pti[1], rev[1])
    items_txt = ("; items impacting comparability excluded: " + ", ".join(lab)) if lab else "; no item impacting comparability"
    if dq is None:
        div_note = "the release's statement of income prints no dividend row"
    else:
        div_note = (f"dividends declared {usd(dq)} a share in the quarter"
                    + (" (the statement's rounding of $0.455)" if abs(dq - 0.455) < 0.0051 and dq != 0.455 else ""))
    pr = {
        "quarter": qtr, "fy": fy, "q": qn, "published": SOURCES[sid]["published"], "source": sid, "release": rel,
        "release_time": SOURCES[sid]["filed"],
        "raw": raw, "rows": {"electric": rel_, "revenues": rrev, "operating_income": roi, "pretax": rpti, "shares": rsh, "dividend": rdv,
                             "eps_gaap": reg, "eps_from_operations": rce, "utility_from_operations": None},
        "sales_b": round(rev[0] / 1000, 3), "sales_pct": g1(rev[1], rev[0]),
        "util_pct": None, "elec_pct": g1(el[1], el[0]),
        "opm": opm, "opm_bp": round((opm - opm0) * 100, 1), "ptm": ptm, "ptm_bp": round((ptm - ptm0) * 100, 1),
        "eps_q": e_q, "eps_q_prior": e_q0, "eps_pct": g1(e_q0, e_q), "diluted_shares_m": sh[0], "shares_note": sh_basis,
        "sales_note": f"total operating revenues {m(rev[0])} vs {m(rev[1])} a year earlier",
        "util_note": ("Pacific Gas and Electric Company earnings from operations not reported (the release reconciles PG&E Corporation's "
                      "only, from Q1 2013): n/r"),
        "elec_note": f"electric operating revenues {m(el[0])} vs {m(el[1])}",
        "margin_note": f"operating income {m(oi[0])}, " + ("loss" if pti[0] < 0 else "income") + f" before income taxes {m(pti[0])}",
        "eps_note": (f"from operations {usd(e_q)} vs {usd(e_q0)}"
                     + (f" (GAAP net {usd(eg[0])} vs {usd(eg[1])})" if qn != 4 else f" (the year's GAAP net {usd(eg[0])} vs {usd(eg[1])})")
                     + items_txt),
        "div_note": div_note,
        "next_print": nxt, "source_title": f"PG&E Corporation {qtr} results (8-K exhibit 99.1)"}
    if fig:
        pr["figures_source"] = fig
        pr["figures_sources"] = [NINE[fy]["sid"]]
    PRINTS.append(pr)
for p_ in PRINTS:
    print(p_["quarter"], p_["published"], p_["eps_q"], p_["eps_q_prior"], p_["sales_pct"], p_["elec_pct"], p_["opm_bp"],
          p_["raw"]["dividend_q"], ITEMS[p_["source"]])

# ── the history vintages FY2013-FY2016: the ten fiscal years to the latest one (2004-2013 to 2007-2016, every one at the company's
# earnings from operations from the latest Q4 release that prints it), GAAP EPS and revenue from each 10-K's five-year selected data,
# diluted shares from its three-year statement of income, earlier years carried ──
v12 = old["history_vintages"][-1]
assert v12["fy_label"] == "FY12"
SEL = r"^(ITEM 6\. )?SELECTED FINANCIAL DATA$"
STMT = r"^CONSOLIDATED STATEMENTS OF INCOME$"
CFS = r"^CONSOLIDATED STATEMENTS OF CASH FLOWS$"
RISK = {2013: r"^RISK FACTORS$", 2014: r"^Risks Related to", 2015: r"^Risks Related to", 2016: r"^Risks Related to"}
H = {int(y): (v12["eps_normalized"][y], v12["eps_sources"][y], v12["eps_rows"][y], v12["eps_basis"][y]) for y in v12["eps_normalized"]}
CARRY = {"eps_gaap": dict(v12["eps_gaap"]), "revenue": dict(v12["revenue_usd_b"]), "shares": dict(v12["diluted_shares_m"]),
         "revenue_sources": dict(v12["revenue_sources"]), "shares_sources": dict(v12["shares_sources"])}
THEME_SCOPE = {k: t["scope"] for k, t in retro_tool.load_taxonomy()["themes"].items()}
V = []
NO_RESERVES = r"proved reserves|oil and gas reserves|oil and natural gas reserves|natural gas reserves|coal reserves|refinery|refineries"


def vintage(fy, hist, carried):
    sid, acc, ex13, tenk = TENK[fy]
    p, k = path(acc, ex13), path(acc, tenk)
    ksel = anchor_at(p, SEL, r"^\(in millions, except per share amounts\)", 2)
    rev, rrev, _ = row(p, "Operating revenues", start=ksel)
    cont, rcont, _ = row(p, r"(Earnings per common share from continuing )?operations, diluted|Net earnings per common share, diluted",
                         start=ksel)
    assert len(rev) == len(cont) == 5, (fy, rev, cont)
    yrs = list(range(fy, fy - 5, -1))
    kst = anchor_at(p, STMT, r"^\(in millions, except per share amounts\)", 3)
    el, rel, _ = row(p, "Electric", start=kst)
    ga, rga, _ = row(p, "Natural gas", start=kst)
    trev, rtrev, _ = row(p, "Total operating revenues", start=kst)
    oi, roi, _ = row(p, "Operating Income", start=kst)
    pti, rpti, _ = row(p, "Income Before Income Taxes", start=kst)
    tax, rtax, _ = row(p, r"Income tax (\(benefit\) )?provision( \(benefit\))?", start=kst)
    sh, rsh, _ = row(p, r"Weighted Average Common Shares Outstanding, Diluted", start=kst)
    kcf = anchor_at(p, CFS, r"^\(in millions\)", 3)
    ocf, rocf, _ = row(p, "Net cash provided by operating activities", start=kcf)
    capex, rcapex, _ = row(p, "Capital expenditures", start=kcf)
    divp, rdivp, _ = row(p, r"Common stock dividends paid( \(\d\))?", start=kcf)
    iss, riss, _ = row(p, "Common stock issued", start=kcf)
    assert not [ln for ln in lines(p) if ln.startswith("Common stock repurchased")], (fy, "a repurchase row: encode it")
    assert trev[0] == rev[0], (fy, "the statement's revenue equals the selected data's")
    hold = quote(k, next(mm.group(0) for mm in [re.search(r"PG&E Corporation, incorporated in California in 1995, is a holding company[^.]*\.",
                                                           joined(k))]))
    kr = next(i for i, ln in enumerate(lines(p)) if re.search(RISK[fy], ln) and not re.search(r"\|", ln))
    if fy == 2013:
        kr = [i for i, ln in enumerate(lines(p)) if re.search(RISK[fy], ln)][-1]
    first_risk = quote(p, re.split(r"(?<=\.)(?<!Item 7\.)\s+(?=[A-Z(])", lines(p)[kr + 1].strip())[0])
    listing = quote(k, next(mm.group(0) for mm in [re.search(r"PG&E Corporation common stock is listed on [^.]*\.", joined(k))]))
    text = (joined(p) + " " + joined(k)).lower() if p != k else joined(k).lower()
    assert "cyclical" not in text, (fy, "a 10-K that says cyclical")
    for w in ("e-commerce", "ecommerce", "streaming"):
        assert w not in text, (fy, w, "read the theme on its words")
    assert not re.search(NO_RESERVES, text), (fy, "reserves or a refinery: read ENERGY_TRANSITION on its words")
    cloud = re.findall(r"[^.]*cloud[^.]*", joined(p) + (" " + joined(k) if p != k else ""), flags=re.I)
    if cloud:        # the FY2015 and FY2016 10-Ks: the accounting standard on cloud computing arrangements only
        std = quote(p, "Customer’s Accounting for Fees Paid in a Cloud Computing Arrangement")
        assert all("Cloud Computing Arrangement" in c or "cloud computing arrangements" in c for c in cloud), (fy, cloud)
        cloud_read = (f"the FY{fy} 10-K names the cloud only in an accounting standard ('{std}'), a cost PG&E Corporation accounts for, "
                      "not a market it serves")
    else:
        cloud_read = f"the FY{fy} 10-K does not contain the word cloud"
    reads = {"CLOUD": cloud_read,
             "ECOMMERCE": f"the FY{fy} 10-K does not contain the words e-commerce or streaming",
             "STREAMING": f"the FY{fy} 10-K does not contain the words e-commerce or streaming",
             "ENERGY_TRANSITION": (f"PG&E Corporation holds no oil, gas or coal reserves and no refinery (the FY{fy} 10-K names none): it buys "
                                   "the natural gas and electricity it delivers through regulated rates")}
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
    assert set(basis.values()) == {"EFO"}, (fy, basis)
    v = {"published": SOURCES[sid]["published"],
         "sources": sorted({sid} | set(eps_s.values()) | {rev_s[y] for y in keep} | {sh_s[y] for y in keep}, key=lambda x: int(x[2:])),
         "company": "PG&E Corporation", "exchange": "NYSE", "symbol": "PCG",
         "business_line": v12["business_line"],
         "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {y: f"{y}-12-31" for y in keep},
         "eps_normalized": eps_n, "eps_gaap": {y: gaap[y] for y in keep}, "eps_sources": eps_s, "eps_basis": basis,
         "eps_rows": {y: hist[int(y)][2] for y in keep},
         "eps_first_excluded": {},
         "revenue_usd_b": {y: revs[y] for y in keep}, "revenue_sources": {y: rev_s[y] for y in keep},
         "diluted_shares_m": {y: shs[y] for y in keep}, "shares_sources": {y: sh_s[y] for y in keep},
         "shares_note": v12["shares_note"],
         "normalization": ("diluted EPS (PG&E Corporation's measure), at the company's earnings from operations per share where every item "
                           "impacting comparability of the year is a one-off (every year of the ten), each year from the latest filing "
                           "that prints it (the ACN rule); the ten fiscal years to the latest one"),
         "pe_window_start": "2001-01-01",
         "prev_fy_op_margin": mg(oi[0], trev[0]),
         "prev_fy_op_margin_note": f"FY{fy % 100:02d} operating income ${oi[0]:,.0f}M / total operating revenues ${trev[0]:,.0f}M (the statement of income)",
         "check_pretax_margin": mg(pti[0], trev[0]),
         "check_pretax_note": f"FY{fy % 100:02d} income before income taxes ${pti[0]:,.0f}M / revenues ${trev[0]:,.0f}M",
         "tax_rate": round(tax[0] / pti[0], 4),
         "tax_note": (f"FY{fy % 100:02d} income tax " + ("benefit" if tax[0] < 0 else "provision")
                      + f" ${abs(tax[0]):,.0f}M / pre-tax income ${pti[0]:,.0f}M"),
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
         "why": (f"'{hold}' '{first_risk}' (the FY{fy} 10-K's own words, its first risk factor; no PG&E Corporation 10-K of FY2006-FY{fy} "
                 "uses the word cyclical, so DURABLE, the MU, SO, NEE and EIX rule)"),
         "theme_quotes": {"CLOUD_absent": cloud_read},
         "theme_reads": reads,
         "listing_quote": listing,
         "rows": [rrev, rcont, rel, rga, rtrev, roi, rpti, rtax, rsh, rocf, rcapex, rdivp, riss]}
    return v, {"eps_gaap": gaap, "revenue": revs, "shares": shs, "revenue_sources": rev_s, "shares_sources": sh_s}


carry = CARRY
for fy in (2013, 2014, 2015, 2016):
    rsid = next(s_ for s_, a_, q_, y_, n_, *_ in REL if y_ == fy and n_ == 4)
    ce, rce, _ = row(RP[rsid], EFO_C, anchor=REC_C)
    H[fy] = (ce[6], rsid, rce, "EFO")
    assert H[fy - 1][0] == ce[7], (fy, "the prior year's earnings from operations as the earlier release printed it")
    v, carry = vintage(fy, H, carry)
    V.append(v)
    print("vintage", fy, v["eps_normalized"], v["eps_gaap"], v["revenue_usd_b"])
assert {y: V[-1]["eps_normalized"][y] for y in ("2013", "2014", "2015", "2016")} == {"2013": 2.72, "2014": 3.50, "2015": 3.12, "2016": 3.76}
f["history_vintages"] = old["history_vintages"] + V

# ── EPS guides: each release's guidance table, the earnings from operations range for every year (the history's measure), the GAAP
# range with the estimated items impacting comparability shown only; the Q4 2013 and Q4 2014 releases give no range for the year
# ('not at this time providing guidance'), recorded as words ──
EFO_ROW = r"(Estimated )?EPS( Guidance)? on an Earnings from Operations Basis( \(\d+\))?"
GAAP_ROW = r"Estimated EPS on a GAAP Basis( \(\d+\))?"
G, DG, NG = [], [], []


def sentence_with(p, lo, hi, fy, years):
    """The sentence of the release's text that states the year's range (a guidance paragraph, one converted line), quoted; where the
    release guides one year only, a sentence that states the range without naming the year."""
    pats = [f"${lo:.2f}-${hi:.2f}", f"${lo:.2f} to ${hi:.2f}", f"${lo:.2f} - ${hi:.2f}"]
    for need_year in (True, False):
        if not need_year and len(years) > 1:
            break
        for ln in lines(p):
            if "|" in ln or not any(x in ln for x in pats) or "not publicly" in ln:
                continue
            for s_ in re.split(r"(?<=\.)\s+(?=[A-Z(])", ln):
                if any(x in s_ for x in pats) and (str(fy) in s_ or not need_year):
                    s_ = s_.strip()
                    e = max(s_.find(x) + len(x) for x in pats if x in s_)
                    k = s_.find(" and ", e)
                    if k > 0 and re.search(r"20\d\d", s_[k:]) and str(fy) in s_[:k]:
                        s_ = s_[:k]
                    return quote(p, s_)
    return None


for sid, acc, qtr, fy0, qn, rel, nxt in REL:
    p = RP[sid]
    ls = lines(p)
    hdr = [k for k, ln in enumerate(ls) if re.search(r"^PG&E Corporation(’s|'s)? [^|]*Guidance$", ln)]
    if not hdr:
        nog = [s_ for ln in ls if "|" not in ln for s_ in re.split(r"(?<=\.)\s+(?=[A-Z(])", ln) if "not at this time providing guidance" in s_]
        assert qtr in ("Q4 2013", "Q1 2014", "Q2 2014", "Q4 2014"), (qtr, "a release without a guidance table")
        if nog:
            NG.append({"fy": fy0 + 1, "published": SOURCES[sid]["published"], "source": sid, "doc": f"{qtr} release",
                       "quote": quote(p, nog[0].strip())})
        continue
    a = hdr[0]
    heads = [(k, int(mm.group(1))) for k in range(a, min(a + 60, len(ls))) for mm in [re.match(r"^(20\d\d) EPS Guidance", ls[k])] if mm]
    years = [y for _, y in heads]
    for j, (k, gy) in enumerate(heads):
        stop = heads[j + 1][0] if j + 1 < len(heads) else min(k + 30, len(ls))
        lo_hi, rr, k1 = row(p, EFO_ROW, start=k, n=2, stop=stop)
        gv, rg, k2 = row(p, GAAP_ROW, start=k, n=2, stop=stop)
        names = [re.sub(r"\s*\(\d+\)", "", cells_of(x)[0]).strip() for x in ls[min(k1, k2) + 1:max(k1, k2)]]
        names = [x for x in names if x and not x.startswith("Estimated Items")]
        q_ = sentence_with(p, lo_hi[0], lo_hi[1], gy, years) or rr
        doc = f"{qtr} release"
        G.append({"fy": gy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "eps_guide": lo_hi, "quote": q_})
        DG.append({"fy": gy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "eps_guide": gv,
                   "quote": sentence_with(p, gv[0], gv[1], gy, years) or rg,
                   "basis_note": ("GAAP diluted EPS, with the items impacting comparability the company estimates (" + ", ".join(names) + ")"
                                  if names else "GAAP diluted EPS; the company estimates no item impacting comparability for the year")})
for g_ in G:
    print("guide", g_["fy"], g_["published"], g_["eps_guide"], g_["quote"][:170])
for g_ in DG:
    print("gaap", g_["fy"], g_["published"], g_["eps_guide"], g_["basis_note"][:140])
for g_ in NG:
    print("words", g_["fy"], g_["published"], g_["quote"][:200])
assert [(g_["fy"], g_["eps_guide"]) for g_ in G] == [(2014, [3.45, 3.55]), (2015, [3.50, 3.70]), (2015, [2.90, 3.10]), (2015, [3.00, 3.10]),
                                                     (2016, [3.65, 3.85]), (2016, [3.65, 3.85]), (2016, [3.65, 3.85]), (2016, [3.65, 3.85]),
                                                     (2017, [3.55, 3.75]), (2017, [3.55, 3.75]), (2017, [3.55, 3.75]), (2017, [3.55, 3.75]),
                                                     (2017, [3.55, 3.75])], G
assert [g_["fy"] for g_ in NG] == [2014, 2015], NG
f["eps_guides"] = old["eps_guides"] + G
f["display_guides"] = old["display_guides"] + DG
f["guide_words"] = NG

# ── dividends: $0.455 a quarter to the 8-K of 2016-05-23 ($0.49), the 8-K of 2017-05-31 ($0.53, after the close), suspended by the 8-K of
# 2017-12-20 (after the close) beginning with the fourth quarter of 2017 ──
dp = {sid: path(acc, "8-K__*.rows.txt") for sid, acc, _ in DIV}
Q_D16 = quote(dp["PC64"], "Also effective May 23, 2016, the Board of Directors of PG&E Corporation adopted a new annual common stock cash "
              "dividend of $1.96 per share ($0.49 per share quarterly), an increase from the current annual cash dividend of $1.82 per share "
              "($0.455 per share quarterly)")
Q_D17 = quote(dp["PC65"], "On May 31, 2017, the Board of Directors of PG&E Corporation approved a new annual common stock cash dividend of "
              "$2.12 per share ($0.53 per share quarterly), an increase from the current annual cash dividend of $1.96 per share ($0.49 per "
              "share quarterly)")
# the sentence goes on to the Utility's preferred stock and a period ending in the next year, so it is quoted in two fragments
Q_D18 = (quote(dp["PC66"], "On December 20, 2017, the Boards of Directors of PG&E Corporation (the “Corporation”) and its subsidiary, "
               "Pacific Gas and Electric Company (the “Utility”), determined to suspend quarterly cash dividends on both the Corporation’s "
               "common stock, beginning with the fourth quarter of 2017,") + " ... "
         + quote(dp["PC66"], "due to uncertainty related to causes and potential liabilities associated with the extraordinary October 2017 "
                 "Northern California wildfires."))
for p_ in PRINTS:
    d_ = p_["raw"]["dividend_q"]
    assert d_ is None or d_ in (0.45, 0.46, 0.49, 0.53), (p_["quarter"], d_)
f["dividends"] = old["dividends"] + [
    {"published": SOURCES["PC64"]["published"], "quarterly": 0.49, "source": "PC64",
     "note": f"$0.49 a quarter, $1.96 a year: the 8-K of 2016-05-23: '{Q_D16}'"},
    {"published": SOURCES["PC65"]["published"], "quarterly": 0.53, "source": "PC65",
     "note": f"$0.53 a quarter, $2.12 a year: the 8-K of 2017-05-31: '{Q_D17}'"},
    {"published": SOURCES["PC66"]["published"], "quarterly": 0.0, "source": "PC66",
     "note": f"nil: the 8-K of 2017-12-20 suspends the dividend: '{Q_D18}'"}]
f["listings"] = old["listings"] + [{"symbol": "PCG", "exchange": "NYSE", "published": SOURCES["PC50"]["published"],
                                    "effective": SOURCES["PC50"]["published"], "source": "PC50",
                                    "note": f"{V[1]['listing_quote']} (the FY2014 10-K; the releases say 'NYSE: PCG')"}]
f["prints"] = old["prints"] + PRINTS
f["eps_notes"] = dict(old["eps_notes"], efo_definition_2014=Q_EFO14, butte_fire_2016=Q_BUTTE, efo_guide_wildfires_2017=Q_GUIDE_ASSUME)
f["_doc"] = old["_doc"].replace("gen_pcg_1013.py (2010-2013)", "gen_pcg_1013.py (2010-2013) and gen_pcg_1417.py (2014-2017)")
assert "gen_pcg_1417.py" in f["_doc"], f["_doc"]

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
ck = A.checklist or os.path.join(SP, "checklist_pcg_1417.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"wrote {out}: {len(SOURCES)} sources, {len(f['history_vintages'])} vintages, {len(f['prints'])} prints, {len(f['eps_guides'])} guides; "
      f"checklist {ck} ({sum(len(s) for s in CHECK.values())} strings)")
