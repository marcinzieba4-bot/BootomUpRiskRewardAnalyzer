#!/usr/bin/env python3
"""Extend retro/facts/ECL.json with 2014-2017 (filings accepted 2014-02-21 to 2017-10-31), asserting that every earlier fact is unchanged.
Same discipline as gen_ecl_2010.py: each raw figure is read from its own labelled row of a named table (the row text is kept in the fact
and written to the verbatim checklist), every rate, margin and change is computed, and every quote is asserted word for word in its own
filing. Only filings accepted on or before 2017-12-31 are read. The downloads (keep them outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 31462 <dir>
    python3 retro/tools/edgar.py fetch 31462 <dir> --from 2014-01-01 --to 2017-12-31 --forms 8-K 8-K/A 10-K 10-K/A

    python3 -I retro/generators/ecl/gen_ecl_2014.py --filings <dir> --facts-in <2008-2013 sheet> [--out retro/facts/ECL.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_ecl_2014.json

--facts-in is the 2008-2013 sheet gen_ecl_2010.py writes (default: retro/facts/ECL.json, which must then hold 2008-2013 only). What the
batch reads and decides is in retro/README.md, "ECL 2014-2017".
"""
import argparse
import copy
import datetime as dt
import glob
import json
import math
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
CIK = 31462
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("ECL")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK = {}
TEXT = {}


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def flat(s):
    s = s.replace("|", " ").replace("$", " ")
    s = re.sub(r"\.{3,}", " ", s)
    s = re.sub(r"</?(S|C|TABLE|CAPTION|PAGE|FN|F\d)>", " ", s)
    s = " ".join(t for t in s.split() if not re.fullmatch(r"[-=_]{3,}", t))
    return s


def text(p):
    if p not in TEXT:
        with open(p, encoding="utf-8" if p.endswith(".rows.txt") else "latin-1", errors="replace") as fh:
            raw = fh.read()
        TEXT[p] = (re.sub(r"\s+", " ", raw), flat(raw), raw.splitlines())
    return TEXT[p]


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    assert re.sub(r"\s+", " ", s) in text(p)[0], (os.path.basename(p), s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def num(t):
    t = t.replace(",", "").replace("$", "").replace("%", "").rstrip("*").strip()
    if t in ("—", "--", "–", "-", "", "NM"):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


def cells(line):
    """A converted row's cells, with the converter's split negative cells ('(6.0 | )%') joined back."""
    line = re.sub(r"\(([\d.,]+) \| \)%?", r"(\1)", line)
    return [c.strip() for c in line.split("|")]


NUMCELL = re.compile(r"^\$?\s*\(?-?[\d,]+(\.\d+)?\)?%?$|^\$?\s*[—–-]%?$|^(\*|NM)$")


def row(p, label, anchor=None, after=None, n=None, nth=1):
    """The nth row of a converted HTML filing whose first cell matches `label` (a regex), at or after the first line matching
    `anchor` (and then `after`), whose other cells are numbers; returns (numbers, the row's text). The row goes to the checklist."""
    lines = text(p)[2]
    i = 0
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(lines)) if re.search(a, lines[k]))
    seen = 0
    for k in range(i, len(lines)):
        cs = cells(lines[k])
        if re.fullmatch(label, cs[0]) and len(cs) > 1 and all(NUMCELL.match(c) for c in cs[1:] if c):
            vals = [num(c) for c in cs[1:] if c]
            if n is None or len(vals) == n:
                seen += 1
                if seen == nth:
                    CHECK.setdefault(p, []).append(lines[k])
                    return vals, lines[k]
    raise AssertionError((os.path.basename(p), label, anchor, after, nth))


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day;
    a time of exactly 00:00 ET (EDGAR gives the date only) counts as before the open."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
    if (t.hour, t.minute) == (0, 0) or r[1].endswith("T05:00:00.000Z"):
        when = f"filed {r[0]} (EDGAR gives the filing date only; counted as before the open)"
        day = r[0]
    elif (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    elif (t.hour, t.minute) < (16, 0):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    assert START <= day <= CUT, (acc, day)
    return day, when


SOURCES = {}


def src(sid, acc, title, supports):
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct2 = lambda a, b: round((b / a - 1) * 100 + 0.0, 2)
pct1 = lambda a, b: round((b / a - 1) * 100, 1) + 0.0      # never "-0.0"


def typed(p, line, *toks):
    """One converted row, word for word in its filing, whose cells hold the typed tokens in order (for rows with '$' cells); returns
    the numbers."""
    quote(p, line)
    cs = cells(line)[1:]
    assert cs[:len(toks)] == list(toks), (line, toks)
    return [num(t) for t in toks]

old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "ECL.json"), encoding="utf-8"))
assert all(s["published"] <= "2013-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2013 sheet"
f = copy.deepcopy(old)
NEXT = [max(int(k[2:]) for k in old["sources"]) + 1]
EX, PUB = {}, {}


def add(key, acc, pat, title, supports):
    """Register a filing under a key: its document's path, its source id (in the order added) and its publication date."""
    sid = src(f"EC{NEXT[0]}", acc, title, supports)
    NEXT[0] += 1
    EX[key] = (path(acc, pat), sid)
    PUB[key] = SOURCES[sid]["published"]


# ── sources, in filing order ──
REL = {"Q4 2013": "0001104659-14-012070", "Q1 2014": "0001104659-14-030999", "Q2 2014": "0001104659-14-054198",
       "Q3 2014": "0001104659-14-074191", "Q4 2014": "0001104659-15-013272", "Q1 2015": "0001104659-15-030781",
       "Q2 2015": "0001104659-15-053636", "Q3 2015": "0001104659-15-074715", "Q4 2015": "0001104659-16-099071",
       "Q1 2016": "0001558370-16-005144", "Q2 2016": "0001558370-16-007080", "Q3 2016": "0001558370-16-008926",
       "Q4 2016": "0001558370-17-000689", "Q1 2017": "0001558370-17-003223", "Q2 2017": "0001558370-17-005550",
       "Q3 2017": "0001558370-17-007763"}
TEN = {2013: "0001104659-14-014489", 2014: "0001104659-15-014788", 2015: "0001558370-16-003581", 2016: "0001558370-17-000944"}
HARVEY = "0001558370-17-006927"
for key, acc in sorted([(k, a) for k, a in REL.items()] + [(k, a) for k, a in TEN.items()] + [("2017-09-05", HARVEY)],
                       key=lambda x: ROWS[x[1]][1]):
    if key in REL:                                # one exhibit 99 to the second quarter of 2015, then 99.1 (the slides and script are 99.2 and 99.3)
        one = ROWS[acc][0] < "2015-08-01"
        add(key, acc, "EX-99__*.rows.txt" if one else "EX-99.1__*.rows.txt",
            f"Ecolab {key} earnings release (8-K Item 2.02, exhibit 99{'' if one else '.1'})",
            f"the {key} print: the statement of income, the reportable segment information, the diluted EPS table, the business outlook")
    elif key in TEN:
        add(key, acc, "EX-13*.rows.txt" if key < 2015 else "10-K__*.rows.txt",
            f"Ecolab Inc. FY{key} 10-K" + (" (exhibit 13, the annual report)" if key < 2015 else ""), f"history vintage FY{key}")
    else:
        add(key, acc, "EX-99.1__*.rows.txt", "Ecolab 8-K of 2017-09-05 (Item 7.01, exhibit 99.1: the effects of Hurricane Harvey)",
            "the 2017 EPS range restated, with words on its lower end")
RP = {q: EX[q][0] for q in REL}
SID = {k: v[1] for k, v in EX.items()}
D = {y: EX[y][0] for y in TEN}
TK = {y: path(TEN[y], "10-K__*.rows.txt") for y in TEN}

# ── the prints ──
SI = r"^CONSOLIDATED STATEMENT OF INCOME"
SEG = r"^REPORTABLE SEGMENT INFORMATION"
# special gains and charges, this year and a year ago: the statement's line, the part in cost of sales
SPECIAL = {"Q4 2013": ((20.2, 34.7), (19.7, 11.6)), "Q1 2014": ((29.6, 49.7), (6.0, 2.0)), "Q2 2014": ((-6.1, 73.6), (1.1, 15.2)),
           "Q3 2014": ((7.0, 27.8), (0.8, 6.3)), "Q4 2014": ((38.3, 20.2), (6.4, 19.7)), "Q1 2015": ((7.8, 29.6), (0.6, 6.0)),
           "Q2 2015": ((65.6, -6.1), (11.0, 1.1)), "Q3 2015": ((142.7, 7.0), (23.8, 0.8)), "Q4 2015": ((198.7, 38.3), (45.1, 6.4)),
           "Q1 2016": ((6.3, 7.8), (0, 0.6)), "Q2 2016": ((26.2, 65.6), (61.9, 11.0)), "Q3 2016": ((3.2, 142.7), (0, 23.8)),
           "Q4 2016": ((3.8, 198.7), (4.1, 45.2)), "Q1 2017": ((6.2, 6.3), (1.5, 0)), "Q2 2017": ((36.8, 26.2), (24.4, 61.9)),
           "Q3 2017": ((4.9, 3.2), (0.3, 0))}
FYSP = {2013: (171.3, 43.2), 2014: (68.8, 14.3), 2015: (414.8, 80.6), 2016: (39.5, 66.0)}     # the year's: line, cost of sales
WORDS = {
    "Q4 2013": "Fixed currency sales rose 18%. Fourth quarter 2013 acquisition adjusted fixed currency sales rose 6%.",
    "Q1 2014": "Fixed currency sales rose 18%. First quarter 2014 acquisition adjusted fixed currency sales rose 5%.",
    "Q2 2014": "Fixed currency sales rose 8%; acquisition adjusted fixed currency sales rose 5%.",
    "Q3 2014": "Fixed currency sales and acquisition adjusted fixed currency sales also increased 6%.",
    "Q4 2014": "Fourth quarter 2014 fixed currency and acquisition adjusted fixed currency sales rose 6%.",
    "Q1 2015": "Fixed currency sales rose 4%.",
    "Q2 2015": "Fixed currency and acquisition adjusted fixed currency sales rose 2%.",
    "Q3 2015": "Fixed currency sales rose 1% and acquisition adjusted fixed currency sales were flat.",
    "Q4 2015": "Fixed currency sales declined 1% and acquisition adjusted fixed currency sales declined 1%.",
    "Q1 2016": "Fixed currency sales were flat and acquisition adjusted fixed currency sales declined 2%.",
    "Q2 2016": "fixed currency sales increased 1%. Acquisition adjusted fixed currency sales decreased 1%.",
    "Q3 2016": "fixed currency sales increased 1%. Acquisition adjusted fixed currency sales were flat to the prior year.",
    "Q4 2016": "Ecolab's fourth quarter reported and fixed currency sales decreased 2% and 1%, respectively. Acquisition adjusted fixed currency sales "
               "declined 1% when compared to the prior year.",
    "Q1 2017": "Ecolab's first quarter reported and fixed currency sales both increased 2%. Acquisition adjusted fixed currency sales increased 2% when "
               "compared to the prior year.",
    "Q2 2017": "fixed currency sales increased 5%. Acquisition adjusted fixed currency sales increased 4% when compared to the prior year.",
    "Q3 2017": "fixed currency sales increased 5%. Acquisition adjusted fixed currency sales increased 3% when compared to the prior year."}
STATED = dict(zip(REL, (18, 18, 8, 6, 6, 4, 2, 1, -1, 0, 1, 1, -1, 2, 5, 5)))
half = lambda x: math.floor(abs(x) + 0.5) * (1 if x >= 0 else -1)
AEPS = r"Adjusted diluted earnings per share \(Non-GAAP\)"
VEN = "Fixed currency amounts also reflect all Venezuelan bolivar operations, prior to the deconsolidation of our Venezuelan operations"


def special(p, label, *vals):
    """The first row after the statement of income whose label matches and whose first numbers are `vals`; to the checklist."""
    ls = text(p)[2]
    i = next(k for k in range(len(ls)) if re.search(SI, ls[k]))
    for k in range(i, i + 50):
        cs = cells(ls[k])
        if re.fullmatch(label, cs[0]) and all(NUMCELL.match(c) for c in cs[1:] if c):
            v = [num(c) for c in cs[1:] if c]
            if v[:len(vals)] == [float(x) for x in vals]:
                CHECK.setdefault(p, []).append(ls[k])
                return ls[k]
    raise AssertionError((os.path.basename(p), label, vals))


PRINTS = []
for q in REL:
    p, sid = RP[q], SID[q]
    qn, fy = int(q[1]), int(q[3:])
    ns_, t1 = row(p, r"Net sales", SI)
    cs_, t2 = row(p, r"Cost of sales( \(1\))?", SI)
    sg_, t3 = row(p, r"Selling, general and administrative expenses", SI)
    oi_, t4 = row(p, r"Operating income", SI)
    ep_, t5 = row(p, r"Diluted", SI)
    sh_, t6 = row(p, r"Diluted", SI, after=r"(?i)^Weighted-average common shares outstanding")
    (sp, sp0), (sc, sc0) = SPECIAL[q]
    rows_ = [t1, t2, t3, special(p, r"Special \(gains\) and charges( \(1\))?", sp, sp0)]
    if sc or sc0:                                 # a quarter with one item in cost of sales prints no subtotal
        rows_.append(special(p, r"Subtotal|Restructuring( charges)?|Inventory fair value step-up", sc, sc0))
    rows_ += [t4, t5, t6]
    for j, s_ in ((0, sp), (1, sp0)):
        assert abs(ns_[j] - cs_[j] - sg_[j] - s_ - oi_[j]) < 0.21, (q, j)
    st_, t7 = row(p, r"Subtotal at fixed currency rates", SEG)
    ef_, t8 = row(p, r"Currency impact", SEG)
    co_, t9 = row(p, r"Consolidated( reported GAAP net sales)?", SEG)
    rows_ += [t7, t8, t9]
    assert abs(co_[0] - ns_[0]) < 0.06 and abs(co_[1] - ns_[1]) < 0.06, q
    assert abs(st_[0] + ef_[0] - ns_[0]) < 0.11 and abs(st_[1] + ef_[1] - ns_[1]) < 0.11, (q, "the segments add to net sales")
    fc, fc0 = st_[0], st_[1]
    fcp = pct1(fc0, fc)
    assert half((fc / fc0 - 1) * 100) == STATED[q], (q, (fc / fc0 - 1) * 100, STATED[q])
    words = quote(p, WORDS[q])
    v0, u0 = row(p, AEPS, r"^SUPPLEMENTAL DILUTED")
    v1, u1 = row(p, AEPS, r"^SUPPLEMENTAL DILUTED", nth=2)
    col = {1: 0, 2: 1, 3: 3, 4: 5}[qn]
    assert len(v0) == 7 and len(v1) == col + (2 if qn > 1 else 1), (q, v0, v1)   # the running total follows each quarter from the second
    eps, eps0 = v1[col], v0[col]
    rows_ += [u0, u1]
    raw = {"rev_m": ns_[0], "rev_prior_m": ns_[1], "cogs_m": cs_[0], "cogs_prior_m": cs_[1], "oi_m": oi_[0], "oi_prior_m": oi_[1],
           "special_m": sp, "special_prior_m": sp0, "special_cogs_m": sc, "special_cogs_prior_m": sc0, "eps_q": eps, "eps_q_prior": eps0,
           "eps_gaap": ep_[0], "eps_gaap_prior": ep_[1], "dil_sh_m": sh_[0], "fc_m": fc, "fc_prior_m": fc0}
    m, m0 = round((oi_[0] + sp + sc) / ns_[0] * 100, 2), round((oi_[1] + sp0 + sc0) / ns_[1] * 100, 2)
    g, g0 = round((ns_[0] - cs_[0] + sc) / ns_[0] * 100, 2), round((ns_[1] - cs_[1] + sc0) / ns_[1] * 100, 2)
    pr = {"quarter": q, "fy": fy, "q": qn, "source": sid, "published": PUB[q], "release_time": SOURCES[sid]["filed"], "release": PUB[q],
          "raw": raw, "sales_b": round(ns_[0] / 1000, 4), "sales_pct": pct1(ns_[1], ns_[0]), "fc_pct": fcp,
          "op_margin": m, "op_margin_bp": round((m - m0) * 100 + 0.0, 1), "gross_margin": g,
          "gross_margin_bp": round((g - g0) * 100 + 0.0, 1), "eps_q": eps, "eps_q_prior": eps0, "eps_pct": pct1(eps0, eps),
          "diluted_shares_m": sh_[0], "rows": rows_, "next_print": f"Q{qn % 4 + 1} {fy + (1 if qn == 4 else 0)} print"}
    tot, tot0 = round(sp + sc, 1), round(sp0 + sc0, 1)
    sgn = lambda x: f"a ${abs(x):.1f}M net {'charge' if x > 0 else 'gain'}" if x else "none"
    extra = ""
    if fy == 2016:                                # the year-ago quarter holds Venezuela, deconsolidated at the end of 2015
        quote(p, VEN)
        extra = "; the year-ago quarter holds the Venezuelan operations deconsolidated at the end of 2015, at the company's fixed rate"
    pr["note"] = (f"special gains and charges {sgn(tot)} (a year ago {sgn(tot0)}); diluted EPS ${ep_[0]:.2f} as reported (${ep_[1]:.2f} a year "
                  f"ago); the release: '{words}'{extra}")
    PRINTS.append(pr)
P = {p["quarter"]: p for p in PRINTS}
assert [P[q]["eps_q"] for q in REL] == [1.04, 0.74, 1.03, 1.21, 1.20, 0.80, 1.08, 1.28, 1.22, 0.77, 1.08, 1.28, 1.25, 0.80, 1.13, 1.37]
_prior = {x["quarter"]: x["eps_q"] for x in old["prints"]} | {q: P[q]["eps_q"] for q in REL}
for q in REL:                                     # each year-ago EPS is the figure the year-ago release printed
    assert P[q]["eps_q_prior"] == _prior[f"{q[:3]}{int(q[3:]) - 1}"], q
for q in ("Q3 2016", "Q4 2016", "Q1 2017", "Q2 2017", "Q3 2017"):    # the releases that print an adjusted gross margin agree with the computed one
    v, t = row(RP[q], r"Non-GAAP adjusted gross margin")
    assert abs(v[0] - P[q]["gross_margin"]) < 0.051 and abs(v[1] - (P[q]["gross_margin"] - P[q]["gross_margin_bp"] / 100)) < 0.051, (q, v)
v, t = row(RP["Q4 2013"], r"Operating Income")     # and the adjusted operating income of the Q4 2013 release
assert v[3] == round(470.6 + 20.2 + 19.7, 1) and v[4] == round(395.8 + 34.7 + 11.6, 1), v

# a Q4 print's full-year actuals: they extend the history from the release until the 10-K (the rollover rule)
FC16 = "Subtotal at fixed currency rates | 12,955.0 | 12,914.3 | 0% | 13,152.8 | 13,545.1 | (3)%"
for y, e_ in ((2013, 3.54), (2014, 4.18), (2015, 4.37), (2016, 4.37)):
    q = f"Q4 {y}"
    p = RP[q]
    ns_, _ = row(p, r"Net sales", SI)
    oi_, _ = row(p, r"Operating income", SI)
    pt_, _ = row(p, r"Income before income taxes", SI)
    tx_, _ = row(p, r"Provision for income taxes", SI)
    ep_, _ = row(p, r"Diluted", SI)
    sh_, _ = row(p, r"Diluted", SI, after=r"(?i)^Weighted-average common shares outstanding")
    st_, _ = row(p, r"Subtotal at fixed currency rates", SEG)
    v, t = row(p, AEPS, r"^SUPPLEMENTAL DILUTED", nth=2)
    i = 3                                         # quarter, year-ago quarter, change, year, year-ago year
    sp, sc = FYSP[y]
    assert v[6] == e_ and len(v) == 7, (q, v)
    fcg = pct1(*reversed(typed(p, FC16, "12,955.0", "12,914.3"))) if y == 2016 else pct1(st_[4], st_[3])   # 2016's year has its own table
    P[q]["fy_actual"] = {
        "fy": y, "fy_label": f"FY{y % 100:02d}", "eps_normalized": e_, "revenue_usd_b": round(ns_[i] / 1000, 4), "diluted_shares_m": sh_[i],
        "op_margin": round((oi_[i] + sp + sc) / ns_[i] * 100, 2), "pretax_margin": round(pt_[i] / ns_[i] * 100, 2),
        "pretax_margin_note": f"FY{y % 100:02d} income before income taxes on net sales, as reported ({P[q]['source']})",
        "tax_rate": round(tx_[i] / pt_[i], 4), "tax_note": f"FY{y % 100:02d} provision for income taxes on income before income taxes",
        "sales_growth": pct1(ns_[i + 1], ns_[i]), "fc_growth": fcg,
        "normalization_note": f"FY{y % 100:02d} ${e_:.2f}, the {q} release's figure excluding special gains and charges and discrete tax items "
                              f"(GAAP ${ep_[i]:.2f})",
        "rows": [t]}
P["Q4 2013"]["fy_actual"]["fc_growth_note"] = " (Champion in from April 2013)"
P["Q4 2016"]["fy_actual"]["fc_growth_note"] = " (2015 holds the Venezuelan operations deconsolidated at its end)"
assert [P[f"Q4 {y}"]["fy_actual"]["sales_growth"] for y in TEN] == [11.9, 7.7, -5.1, -2.9], "full-year columns"

# ── the history vintages: the eleven-year summaries of the FY2013 and FY2014 annual reports, then five years of selected data in the
# FY2015 and FY2016 10-Ks (an earlier year keeps the latest 10-K that reported it) ──
KEYS = {"total": r"(Total|Net sales( \(including special.*)?) \| \$?\d", "cogs": r"Cost of sales \(", "sga": r"Selling, general and administrative expenses",
        "special": r"Special \(gains\) and charges \|", "oi": r"Operating income \|",
        "eps": r"Diluted - net income \||Diluted earnings per share, as reported \(GAAP\) \|",
        "adj": r"Diluted - net income \||Diluted earnings per share, as adjusted \(Non-GAAP\)",
        "sh": r"Weighted-average common shares outstanding [-–] diluted \|"}
CS = {2016: 66.0, 2015: 80.6, 2014: 14.3, 2013: 43.2, 2012: 93.9, 2011: 8.9}


def summary(y):
    p = D[y]
    ls = text(p)[2]
    n_ = 4 if y < 2015 else 5
    h = next(k for k, s in enumerate(ls) if s.startswith("Summary Operating and Financial Data" if y < 2015 else "Item 6. Selected Financial Data.")
             and not s.endswith(tuple("0123456789")))     # not the table of contents
    a = next(k for k, s in enumerate(ls) if k >= h and re.match(rf"DECEMBER 31 .*\| {y} \| {y - 1} \||December 31, millions, .*\| {y} \| {y - 1} \|", s))
    ys = [y - j for j in range(n_)]
    out = {}
    for k, rx in KEYS.items():
        hits = [n for n in range(a, a + 35) if re.match(rx, ls[n])]
        assert hits, (y, k)
        n = hits[1 if k == "adj" and y < 2015 else 0]   # the annual reports' second diluted row is 'Earnings per share, as adjusted'
        CHECK.setdefault(p, []).append(ls[n])
        v = [num(c) for c in cells(ls[n])[1:] if c]
        assert len(v) == n_, (y, k, ls[n])
        out[k] = dict(zip(ys, v))
    assert y > 2014 or any(ls[n].startswith("Earnings per share, as adjusted (Non-GAAP)") for n in range(a, a + 35))
    if y < 2015:                                  # the second half's rows: the converter shifts some labels, so each is found by its values,
        o = old["history_vintages"][-1]           # which must be those of the 2008-2013 sheet, year by year
        for k, key, f_ in (("total", "revenue_usd_b", lambda x: f"{x * 1000:,.1f}"), ("adj", "eps_normalized", lambda x: f"{x:.2f}"),
                           ("sh", "diluted_shares_m", lambda x: f"{x:.1f}")):
            want = [f_(o[key][str(yy)]) for yy in range(y - n_, 2002, -1) if yy >= y - n_ - 6]
            n = next(n for n in range(a + 45, a + 110) if cells(ls[n])[1:len(want) + 1] == want)
            CHECK.setdefault(p, []).append(ls[n])
            out[k].update({yy: float(w.replace(",", "")) for yy, w in zip(range(y - n_, 2002, -1), want)})
    for yy in ys:                                 # identities
        if yy != 2010:
            assert abs(out["total"][yy] - out["cogs"][yy] - out["sga"][yy] - out["special"][yy] - out["oi"][yy]) < 0.31, (y, yy)
    return out


SUM = {y: summary(y) for y in TEN}
quote(D[2013], "Earnings per share, as adjusted (Non-GAAP) amounts exclude the impact of special (gains) and charges, discrete tax items and for 2011, "
               "post merger legacy Nalco activity.")
for y, e_ in ((2009, 1.99), (2010, 2.23), (2011, 2.54), (2012, 2.98), (2013, 3.54), (2014, 4.18), (2015, 4.37), (2016, 4.37)):
    assert {SUM[w]["adj"][y] for w in SUM if y in SUM[w]["adj"]} == {e_}, y     # one series across the four 10-Ks
LEAD = ", we are the global leader in water, hygiene and energy technologies and services that protect people and vital resources."
WHO = {y: f"With {y} sales of ${s} billion{LEAD}" for y, s in ((2013, "13.3"), (2014, "14"), (2015, "13.5"), (2016, "13.2"))}
RISK = "Our results depend upon the continued vitality of the markets we serve"
COMP = "Our competitive market is made up of numerous global, national, regional and local competitors."
SERVES = "serves the process chemicals and water treatment needs of the global petroleum and petrochemical industries"
CLIMATE = "None of these laws and regulations directly apply to Ecolab at the present time"
FEES = "Customer's Accounting for Fees Paid in a Cloud Computing Arrangement"
for y in TK:                                      # what the 10-Ks do not say
    t = (text(TK[y])[0] + " " + text(D[y])[0]).lower()
    for w in ("cyclical", "e-commerce", "ecommerce", "electronic commerce", "amazon", "streaming", "cord-cutting", "decarbon", "paris agreement"):
        assert w not in t, (y, w)
    n = text(TK[y])[0].lower().count("cloud")
    assert "cloud" not in t if y < 2015 else (n == 2 and re.search(r"Cloud Computing Arrangement.{0,80}customer in a cloud computing arrangement", text(TK[y])[0])), (y, n)
DIVQ = {2013: ("2013 | 0.2300 | 0.2300 | 0.2300 | 0.2750 | 0.9650", 0.275, 20), 2014: ("2014 | 0.2750 | 0.2750 | 0.2750 | 0.3300 | 1.1550", 0.33, 20),
        2015: ("2015 | $0.330 | $0.330 | $0.330 | $0.350 | $1.340", 0.35, 6), 2016: ("2016 | $0.350 | $0.350 | $0.350 | $0.370 | $1.420", 0.37, 6)}
BUY = {2013: "As of December 31, 2013, 12,713,632 shares remained to be repurchased under the company’s repurchase authorization.",
       2014: "As of December 31, 2014, 9,166,298 shares remained to be repurchased under the company’s repurchase authorization.",
       2015: "In February 2015, we announced a $1.0 billion share repurchase program, of which $382 million remains to be repurchased as of December 31, 2015.",
       2016: "As of December 31, 2016, 16,772,526 shares remained to be repurchased under the Company’s repurchase authorization."}
NAMES = ("Global Industrial", "Global Institutional", "Global Energy", "Other")
GR = {2013: ("4,905.1 | 4,762.2 | 2,036.6", "4,202.5 | 4,063.2 | 3,852.0", "3,532.8 | 2,275.4 | 100.5", "715.0 | 736.3 | 701.4"),
      2014: ("4,886.7 | 4,742.8 | 4,614.1", "4,314.5 | 4,152.5 | 4,017.5", "4,283.3 | 3,427.3 | 2,223.5", "750.3 | 709.3 | 730.6"),
      2015: ("$4,857.8 | $4,623.2 | $4,487.3", "4,393.2 | 4,157.9 | 3,998.0", "3,825.7 | 4,145.0 | 3,320.1", "773.4 | 731.1 | 691.2"),
      2016: ("$4,617.1 | $4,485.5 | $4,261.9", "4,495.6 | 4,210.9 | 3,982.8", "3,035.8 | 3,470.8 | 3,815.8", "806.5 | 747.1 | 705.2")}
prev = old["history_vintages"][-1]
VINT = []
for y in TEN:
    p, sid = D[y], SID[y]
    yrs = range(y - 9, y + 1)
    fa = P[f"Q4 {y}"]["fy_actual"]
    frm = {k: max(w for w in SUM if w <= y and k in SUM[w]["adj"]) for k in yrs}      # the latest 10-K public then that reports the year
    val = lambda key, k: SUM[frm[k]][key][k]
    used = sorted(set(frm.values()), reverse=True)
    assert used == {2013: [2013], 2014: [2014], 2015: [2015, 2014], 2016: [2016, 2015, 2014]}[y]
    where = (f"the FY{y} 10-K's eleven-year summary" if y < 2015 else f"the selected financial data of the FY{y} 10-K ({y - 4}-{y}), "
             + (f"of the FY2015 10-K (2011) " if y == 2016 else "") + f"and the FY2014 10-K's eleven-year summary ({y - 9}-2010)")
    norm = (f"diluted EPS as adjusted by the company, {where}: excluding special gains and charges and discrete tax items, and for FY11 legacy "
            f"Nalco after the merger; GAAP FY{y % 100:02d} ${SUM[y]['eps'][y]:.2f}")
    pt_, _ = row(p, r"Income before income taxes", r"(?i)^CONSOLIDATED STATEMENT OF INCOME", n=3)
    tx_, _ = row(p, r"Provision for income taxes", r"(?i)^CONSOLIDATED STATEMENT OF INCOME", n=3)
    ocf, _ = row(p, r"Cash provided by operating activities", n=3)
    cap, _ = row(p, r"Capital expenditures", n=3)
    sp, sc = FYSP[y]
    s_ = SUM[y]
    assert s_["special"][y] == sp and CS[y] == sc
    quote(p, f"${sc:.1f} in {y}")                 # the summary's own footnote: special charges in cost of sales
    opm = round((s_["oi"][y] + sp + sc) / s_["total"][y] * 100, 2)
    assert opm == fa["op_margin"] and s_["adj"][y] == fa["eps_normalized"] and s_["total"][y] == round(fa["revenue_usd_b"] * 1000, 1), y
    gr = []
    for name, line in zip(NAMES, GR[y]):
        line = quote(p, f"{name} | {line}")
        x1, x0 = (num(c) for c in cells(line)[1:3])
        gr.append([name, round(x1 / 1000, 3), pct1(x0, x1)])
    who, risk = quote(TK[y], WHO[y]), quote(TK[y], RISK)
    if y == 2014:                                 # a page break (page 21) runs through the sentence: its two parts, as printed
        assert COMP.replace("regional and ", "regional and 21 ") in text(TK[y])[0]
        for part in COMP.split("regional and "):
            quote(TK[y], part if part.startswith("local") else part + "regional and")
        comp = COMP
    else:
        comp = quote(TK[y], COMP)
    share = round(gr[2][1] / sum(g_[1] for g_ in gr) * 100)
    ids = [SID[w] for w in used]
    v = {"published": PUB[y], "sources": ids, "company": "Ecolab Inc.", "exchange": "NYSE", "business_line": prev["business_line"],
         "fiscal_year_ends": {str(k): f"{k}-12-31" for k in yrs},
         "eps_normalized": {str(k): val("adj", k) for k in yrs},
         "eps_published": {str(k): PUB[frm[k]] for k in yrs},
         "eps_sources": {str(k): SID[frm[k]] for k in yrs}, "normalization": norm,
         "revenue_usd_b": {str(k): round(val("total", k) / 1000, 4) for k in yrs},
         "diluted_shares_m": {str(k): round(val("sh", k), 1) for k in yrs}, "shares_published": {str(k): PUB[frm[k]] for k in yrs},
         "fy_label": f"FY{y % 100:02d}", "prev_fy_op_margin": opm,
         "prev_fy_op_margin_note": f"FY{y % 100:02d} operating income before special gains and charges on net sales ({sid})",
         "prev_fy_pretax_margin": round(pt_[0] / s_["total"][y] * 100, 2),
         "prev_fy_pretax_margin_note": f"FY{y % 100:02d} income before income taxes on net sales, as reported",
         "tax_rate": round(tx_[0] / pt_[0], 4), "tax_note": f"FY{y % 100:02d} provision for income taxes on income before income taxes",
         "prev_fy_sales_growth": pct1(s_["total"][y - 1], s_["total"][y]), "prev_fy_fc_growth": fa["fc_growth"],
         "dividend_annual": round(DIVQ[y][1] * 4, 2),
         "dividend_note": f"${DIVQ[y][1]:.4g} a quarter, the rate declared for the fourth quarter of {y}: "
                          f"'{quote(p, f'In December {y}, we increased our indicated annual dividend rate by {DIVQ[y][2]}%.')}' ({sid})",
         "dividend_row": quote(p, DIVQ[y][0]), "groups": gr,
         "groups_basis": f"{y} net sales by reportable segment at management's fixed currency rates" + (" (Champion in from April 10, 2013)" if y == 2013 else ""),
         "why": f"'{who}' A risk factor: '{risk}'; another: '{comp}' The FY{y} 10-K does not contain the word cyclical",
         "ocf_b": round(ocf[0] / 1000, 4), "capex_b": round(-cap[0] / 1000, 4), "fcf_b": round((ocf[0] + cap[0]) / 1000, 4),
         "fcf_label": f"FY{y % 100:02d}", "cash_return_text": quote(p, BUY[y]).rstrip("."), "pe_window_start": None,
         "trade": prev["trade"], "key_buyers": prev["key_buyers"],
         "cloud_note": f"the FY{y} 10-K does not contain the word cloud" if y < 2015 else
                       f"the FY{y} 10-K has the word cloud only in an accounting standard's entry ('{quote(TK[y], FEES)}')",
         "retail_note": f"ECOMMERCE: retail is one of the sectors whose hygiene it serves, and the FY{y} 10-K names neither e-commerce nor Amazon",
         "energy_note": f"ENERGY_TRANSITION names the reserves and the refining, which it does not own: Global Energy ({share}% of {y} net sales at fixed "
                        f"rates) '{quote(TK[y], SERVES)}', and of climate-change laws the FY{y} 10-K says '{quote(TK[y], CLIMATE)}'"}
    if "fc_growth_note" in fa:
        v["fc_growth_note"] = fa["fc_growth_note"]
    VINT.append(v)

# ── guides: the fiscal-year EPS range excluding special gains and charges and discrete tax items; sales in words, the next quarter's
# gross margin and SG&A ratio as components: text only ──
G = []


def guide(fy, key, quotes, lo, hi, note, sales=None, comp=None):
    p, sid = EX[key]
    doc = f"{key} release" if key in REL else f"8-K of {key}"
    g = {"fy": fy, "published": PUB[key], "source": sid, "doc": doc, "quote": " ".join(quote(p, s) for s in quotes), "eps_guide": [lo, hi],
         "eps_guide_note": note}
    assert f"{lo:.2f}" in g["quote"] and f"{hi:.2f}" in g["quote"], (doc, fy)
    if sales:
        g["rev_words"] = quote(p, sales)
    if comp:
        a, b = f"{GMX} | {comp[1]}", f"SG&A % of Sales | {comp[2]}"
        ls = text(p)[2]                           # the quarter's table is the second of the outlook
        n = [k for k, s in enumerate(ls) if s.startswith(GMX)]
        assert len(n) == 2 and ls[n[1]] == a and ls[n[1] + 1] == b, (key, [ls[k:k + 2] for k in n])
        quote(p, a), quote(p, b)
        g["q_components"] = f"{comp[0]} gross margin and SG&A ratio: '{a}', '{b}'"
    G.append(g)


GMX = "Adjusted Gross Margin, excluding special gains and charges"
XS = "excluding special gains and charges and discrete tax items"
guide(2014, "Q4 2013", ["Ecolab expects 2014 full-year adjusted earnings per share forecast in the $4.10 to $4.20 range, representing a 16% to 19% increase over "
      "the prior year."], 4.10, 4.20, XS, "When compared with the 2013 performance, we look for further solid fixed currency sales growth",
      ("Q1 2014", "approx. 46%", "approx. 34%"))
guide(2014, "Q1 2014", ["Ecolab continues to expect 2014 full-year adjusted earnings per share forecast in the $4.10 to $4.20 range, representing a 16% to 19% "
      "increase over the prior year."], 4.10, 4.20, XS, "When compared with the 2013 performance, we expect further solid fixed currency sales growth",
      ("Q2 2014", "approx. 46%", "approx. 33%"))
guide(2014, "Q2 2014", ["Ecolab now expects its 2014 full-year adjusted earnings per share forecast to be in the $4.14 to $4.20 range, representing a 17% to 19% "
      "increase over the prior year."], 4.14, 4.20, XS, None, ("Q3 2014", "approx. 47%", "approx. 32%"))
guide(2014, "Q3 2014", ["Ecolab now expects its 2014 full-year adjusted earnings per share to be in the $4.16 to $4.20 range, representing an 18% to 19% increase "
      "over the prior year."], 4.16, 4.20, XS, None, ("Q4 2014", "46% - 47%", "31% - 32%"))
guide(2015, "Q4 2014", ["Ecolab expects 2015 full-year adjusted earnings per share to rise to the $4.50 to $4.70 range, representing an 8% to 12% increase over "
      "the prior year."], 4.50, 4.70, XS, "When compared with the 2014 performance, we expect further solid fixed currency sales growth with improved growth in our "
      "Institutional, Industrial and Other segments and slower fixed currency sales gains in our Energy segment.",
      ("Q1 2015", "approx. 46%", "approx. 34%"))
guide(2015, "Q1 2015", ["Ecolab revised its forecast and now expects 2015 full-year adjusted earnings per share in the $4.45 to $4.60 range, representing a 6% to "
      "10% increase over the prior year."], 4.45, 4.60, XS, "When compared with the 2014 performance, we expect further solid fixed currency sales growth with "
      "improved growth in our Institutional, Industrial and Other segments and lower fixed currency sales in our Energy segment.",
      ("Q2 2015", "approx. 47%", "approx. 33%"))
guide(2015, "Q2 2015", ["Ecolab’s 2015 full-year adjusted earnings per share forecast remains in the $4.45 to $4.60 range, representing a 6% to 10% increase over "
      "the prior year."], 4.45, 4.60, XS, "When compared with the 2014 performance, we expect further solid fixed currency sales growth with steady to improved growth "
      "in our Global Institutional, Global Industrial and Other segments and lower fixed currency sales in our Global Energy segment.",
      ("Q3 2015", "47% - 48%", "approx. 31%"))
guide(2015, "Q3 2015", ["Ecolab now expects its 2015 full-year adjusted earnings per share to be in the $4.35 to $4.45 range, representing a 4% to 6% increase over "
      "the prior year."], 4.35, 4.45, XS, "When compared with our 2014 performance, we expect mid-single digit fixed currency sales growth with improved growth in our "
      "Global Institutional, Global Industrial and Other segments and a high-single digit decline in our Global Energy segment.",
      ("Q4 2015", "47% - 48%", "approx. 31%"))
guide(2016, "Q4 2015", ["with adjusted earnings per share in the $4.35 to $4.55 range."], 4.35, 4.55, XS,
      "When compared with our 2015 performance, we expect mid-single digit fixed currency sales growth in our Institutional, Industrial and Other segments with Energy "
      "segment sales modestly below those of 2015.", ("Q1 2016", "approx. 47%", "approx. 35%"))
guide(2016, "Q1 2016", ["Ecolab continues to expect full year 2016 adjusted EPS growth in the $4.35 to $4.55 range."], 4.35, 4.55, XS,
      "When compared with our 2015 performance, we expect mid-single digit acquisition adjusted fixed currency sales growth in our Global Institutional, Global "
      "Industrial and Other segments with a mid to upper single digit decline in Global Energy segment sales.", ("Q2 2016", "approx. 48%", "approx. 33%"))
guide(2016, "Q2 2016", ["Ecolab expects full year 2016 adjusted diluted earnings per share growth in the $4.35 to $4.50 range, compared with full year 2015 adjusted "
      "diluted earnings per share of $4.37."], 4.35, 4.50, XS,
      "When compared with our 2015 performance, we expect mid-single digit acquisition adjusted fixed currency sales growth in our Global Institutional, Global "
      "Industrial and Other segments with an approximate 10% decline in Global Energy segment sales.", ("Q3 2016", "48% to 49%", "approx. 32%"))
guide(2016, "Q3 2016", ["Ecolab expects full year 2016 adjusted diluted earnings per share growth in the $4.35 to $4.45 range, compared with full year 2015 adjusted "
      "diluted earnings per share of $4.37."], 4.35, 4.45, XS,
      "When compared with our 2015 performance, we expect good acquisition adjusted fixed currency sales growth in our Global Institutional, Global Industrial and "
      "Other segments with a low double-digit decline in Global Energy segment sales.", ("Q4 2016", "48% to 49%", "approx. 31%"))
R17 = "Ecolab expects full year 2017 adjusted diluted earnings per share in the $4.70 to $4.90 range, rising 8% to 12%."
W17 = ("When compared with our 2016 performance, we expect improved acquisition adjusted fixed currency sales growth in our Global Institutional, Global "
       "Industrial and Other segments with {} Global Energy segment sales.")
guide(2017, "Q4 2016", [R17], 4.70, 4.90, XS, W17.format("stabilizing"), ("Q1 2017", "approx. 47%", "approx. 35%"))
guide(2017, "Q1 2017", [R17], 4.70, 4.90, XS, W17.format("stabilizing"), ("Q2 2017", "47% to 48%", "approx. 33%"))
guide(2017, "Q2 2017", [R17], 4.70, 4.90, XS, W17.format("increased"), ("Q3 2017", "approx. 48%", "31% to 32%"))
guide(2017, "2017-09-05", ["and likely on the lower end of our full year 2017 range of $4.70 to $4.90."], 4.70, 4.90,
      XS + ", 'likely on the lower end' after Hurricane Harvey")
guide(2017, "Q3 2017", ["Ecolab revised full year 2017 adjusted diluted earnings per share to reflect the impact of the hurricanes and the sale of a business to the "
      "$4.65 to $4.75 range, rising 6% to 9%."], 4.65, 4.75, XS, W17.format("increased"), ("Q4 2017", "approx. 48%", "31% to 32%"))

# Yahoo's series against the annual price ranges of the FY2014 summary and the FY2016 selected data
quote(D[2014], "Annual common stock price range | 118.46-97.65 | 108.34-71.99 | 72.79-57.44 | 58.13-43.81")
quote(D[2016], "Annual common stock price range | $ 124.60 - | $ 122.48 - | $ 118.46 - | $ 108.34 - | $ 72.79 -")
quote(D[2016], "98.62 | 97.78 | 97.65 | 71.99 | 57.44")
q_ = chart["indicators"]["quote"][0]
for y, (hi, lo) in {2016: (124.60, 98.62), 2015: (122.48, 97.78), 2014: (118.46, 97.65), 2013: (108.34, 71.99)}.items():
    ix = [i for i, t in enumerate(chart["timestamp"]) if dt.datetime.fromtimestamp(t + off, dt.timezone.utc).year == y and q_["high"][i] is not None]
    yh, yl = max(q_["high"][i] for i in ix), min(q_["low"][i] for i in ix)
    print(f"  price range {y}: Yahoo {yh:.2f}-{yl:.2f}, the 10-K {hi}-{lo}")
    assert abs(yh / hi - 1) < 0.015 and abs(yl / lo - 1) < 0.015, (y, yh, hi, yl, lo)

# ── assemble, asserting every earlier fact is unchanged ──
f["sources"].update(SOURCES)
f["history_vintages"] += VINT
f["prints"] += PRINTS
f["guides"] += G
f["_doc"] = old["_doc"].replace("for the 2008-2013 retrospective, generated by retro/generators/ecl/gen_ecl.py (2008-2009) and gen_ecl_2010.py "
                                "(2010-2013)", "for the 2008-2017 retrospective, generated by retro/generators/ecl/gen_ecl.py (2008-2009), "
                                "gen_ecl_2010.py (2010-2013) and gen_ecl_2014.py (2014-2017)")
assert f["_doc"] != old["_doc"]
for k, x in old.items():
    if isinstance(x, list):
        assert f[k][:len(x)] == x, k
    elif isinstance(x, dict):
        assert all(f[k][i] == x[i] for i in x), k
    elif k != "_doc":
        assert f[k] == x, k
out = A.out or os.path.join(REPO, "retro", "facts", "ECL.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_ecl_2014.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(SOURCES)} sources, +{len(VINT)} vintages, +{len(PRINTS)} prints, +{len(G)} guides; checklist "
      f"{sum(map(len, CHECK.values()))} strings -> {ck}")
for x in PRINTS:
    print(f"  {x['quarter']} {x['published']} fc {x['fc_pct']:+.1f} sales {x['sales_pct']:+.1f} eps {x['eps_q']:.2f}/{x['eps_q_prior']:.2f} "
          f"({x['eps_pct']:+.1f}) om {x['op_margin']:.2f} ({x['op_margin_bp']:+.0f}bp) gm {x['gross_margin']:.2f} ({x['gross_margin_bp']:+.0f}bp) "
          f"sh {x['diluted_shares_m']}")
for v in VINT:
    print(f"  vintage {v['fy_label']} {v['published']} eps {list(v['eps_normalized'].values())} om {v['prev_fy_op_margin']} fcg {v['prev_fy_fc_growth']} "
          f"groups {v['groups']}")
