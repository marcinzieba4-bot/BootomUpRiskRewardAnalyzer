#!/usr/bin/env python3
"""Extend retro/facts/ECL.json with 2010-2013 (filings accepted 2010-02-11 to 2013-10-29), asserting that every earlier fact is unchanged.
Same discipline as gen_ecl.py: each raw figure is read from its own labelled row of a named table (the row text is kept in the fact and
written to the verbatim checklist), every rate, margin and change is computed, and every quote is asserted word for word in its own
filing. Only filings accepted on or before 2013-12-31 are read. The downloads (keep them outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 31462 <dir>
    python3 retro/tools/edgar.py fetch 31462 <dir> --from 2010-01-01 --to 2013-12-31 --forms 8-K 8-K/A 10-K 10-K/A

    python3 -I retro/generators/ecl/gen_ecl_2010.py --filings <dir> [--facts-in <2008-2009 sheet>] [--out retro/facts/ECL.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_ecl_2010.json

--facts-in is the 2008-2009 sheet gen_ecl.py writes (default: retro/facts/ECL.json, which must then hold 2008-2009 only). What the
batch reads and decides is in retro/README.md, "ECL 2010-2013".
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
START, CUT = "2010-01-01", "2013-12-31"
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
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


def cells(line):
    """A converted row's cells, with the converter's split negative cells ('(6.0 | )%') joined back."""
    line = re.sub(r"\(([\d.,]+) \| \)%?", r"(\1)", line)
    return [c.strip() for c in line.split("|")]


NUMCELL = re.compile(r"^\(?-?[\d,]+(\.\d+)?\)?%?$|^[—–-]%?$")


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
pct1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)


def typed(p, line, *toks):
    """One converted row, word for word in its filing, whose cells hold the typed tokens in order (for rows with '$' cells); returns
    the numbers."""
    quote(p, line)
    cs = cells(line)[1:]
    assert cs[:len(toks)] == list(toks), (line, toks)
    return [num(t) for t in toks]

old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "ECL.json"), encoding="utf-8"))
assert all(s["published"] <= "2009-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2009 sheet"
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
REL = {"Q4 2009": "0001104659-10-006268", "Q1 2010": "0001104659-10-021981", "Q2 2010": "0001104659-10-039650",
       "Q3 2010": "0001104659-10-053634", "Q4 2010": "0001104659-11-007934", "Q1 2011": "0001104659-11-022278",
       "Q2 2011": "0001104659-11-040998", "Q3 2011": "0001104659-11-057561", "Q4 2011": "0001104659-12-013626",
       "Q1 2012": "0001104659-12-030989", "Q2 2012": "0001104659-12-052491", "Q3 2012": "0001104659-12-072132",
       "Q4 2012": "0001104659-13-014141", "Q1 2013": "0001104659-13-034789", "Q2 2013": "0001104659-13-057586",
       "Q3 2013": "0001104659-13-078562"}
TEN = {2009: "0001104659-10-010302", 2010: "0001104659-11-010321", 2011: "0001104659-12-014104", 2012: "0001104659-13-014387"}
OTHER = {
    "2011-07-20": ("0001047469-11-006458", "EX-99.1__*.rows.txt", "the Nalco merger announcement (Items 1.01 and 2.02, exhibit 99.1)",
                   "the raised 2011 EPS range"),
    "2011-12-02": ("0001104659-11-067315", "EX-99.3__*.rows.txt", "Items 2.01 and 8.01, exhibit 99.3: the dividend increase",
                   "the quarterly dividend of $0.20"),
    "2012-01-20": ("0001104659-12-003153", "EX-99__*.rows.txt", "Items 2.02 and 2.05, exhibit 99: restructuring and outlook",
                   "the 2011 EPS point and the 2012 EPS range"),
    "2012-04-27": ("0001104659-12-029423", "EX-99.1__*.rows.txt", "Item 7.01, exhibit 99.1: unaudited pro forma 2011 information",
                   "2011 pro forma net sales with Nalco (display only)"),
    "2012-12-07": ("0001104659-12-082587", "8-K__*.rows.txt", "Item 8.01: the dividend increase", "the quarterly dividend of $0.23"),
    "2013-01-08": ("0001104659-13-001125", "EX-99__*.rows.txt", "Items 2.02 and 7.01, exhibit 99: the 2013 outlook",
                   "the 2013 EPS range and the 2012 range restated"),
    "2013-04-26": ("0001104659-13-033252", "EX-99.1__*.rows.txt", "Item 7.01, exhibit 99.1: the revised reportable segments",
                   "2012 net sales by the segments reported from the first quarter of 2013"),
    "2013-09-12": ("0001104659-13-069381", "8-K__*.rows.txt", "Item 7.01: the investor presentation", "the 2013 EPS range confirmed")}
for key, acc in sorted([(k, a) for k, a in REL.items()] + [(k, a) for k, a in TEN.items()] + [(k, v[0]) for k, v in OTHER.items()],
                       key=lambda x: ROWS[x[1]][1]):
    if key in REL:
        add(key, acc, "EX-99*.rows.txt", f"Ecolab {key} earnings release (8-K Item 2.02, exhibit 99)",
            f"the {key} print: the statement of income, the operating segment information, the diluted EPS table, the business outlook")
    elif key in TEN:
        add(key, acc, "EX-13*.rows.txt", f"Ecolab Inc. FY{key} 10-K (exhibit 13, the annual report)", f"history vintage FY{key}")
    else:
        add(key, acc, OTHER[key][1], f"Ecolab 8-K of {key} ({OTHER[key][2]})", OTHER[key][3])
RP = {q: EX[q][0] for q in REL}
SID = {k: v[1] for k, v in EX.items()}
D = {y: EX[y][0] for y in TEN}
TK = {y: path(TEN[y], "10-K__*.rows.txt") for y in TEN}

# ── the prints ──
SI = r"^CONSOLIDATED STATEMENT OF INCOME"
SEG = r"^(OPERATING|REPORTABLE) SEGMENT INFORMATION"
PRO = ("Q1 2012", "Q2 2012", "Q3 2012", "Q4 2012")   # the releases that compare against pro forma 2011 with Nalco 'to provide a meaningful comparison'
# special gains and charges, this year and a year ago: the statement's line, the part in cost of sales, the part in net sales
SPECIAL = {"Q4 2009": ((10.2, 31.5), (3.2, 0), (0, 0)), "Q1 2010": ((3.5, 26.5), (0, 8.0), (0, 0)), "Q2 2010": ((0.6, 25.0), (0, 0.1), (0, 0)),
           "Q3 2010": ((-5.1, 5.4), (0, 1.3), (0, 0)), "Q4 2010": ((8.5, 10.2), (0, 3.2), (0, 0)), "Q1 2011": ((14.6, 3.5), (0.8, 0), (0, 0)),
           "Q2 2011": ((30.1, 0.6), (0, 0), (0, 0)), "Q3 2011": ((23.3, -5.1), (4.5, 0), (0, 0)),
           "Q4 2011": ((63.0, 8.5), (3.6, 0), (29.6, 0)), "Q1 2012": ((41.4, 14.6), (76.0, 0.8), (0, 0)),
           "Q2 2012": ((41.6, 30.1), (3.1, 0), (0, 0)), "Q3 2012": ((28.0, 23.3), (3.2, 4.5), (0, 0)),
           "Q4 2012": ((34.7, 63.0), (11.6, 3.6), (0, 29.6)), "Q1 2013": ((49.7, 41.4), (2.0, 76.0), (0, 0)),
           "Q2 2013": ((73.6, 41.6), (15.2, 3.1), (0, 0)), "Q3 2013": ((27.8, 28.0), (6.3, 3.2), (0, 0))}
FYSP = {2009: (67.1, 12.6, 0), 2010: (7.5, 0, 0), 2011: (131.0, 8.9, 29.6), 2012: (145.7, 93.9, 0)}     # the year's: line, cost of sales, net sales
WORDS = {
    "Q4 2009": "measured in fixed currencies, sales rose 2%. Excluding the impact of a change in distributor incentive programs and "
               "acquisitions and divestitures, fixed currency sales increased 1%.",
    "Q1 2010": "measured in fixed currencies, sales rose 2%.", "Q2 2010": "measured in fixed currencies, sales rose 3%.",
    "Q3 2010": "measured in fixed currencies, sales rose 3%.", "Q4 2010": "measured in fixed currencies, sales rose 2%.",
    "Q1 2011": "reported and fixed currency sales rose 6% to $1.5 billion in the first quarter of 2011; adjusted for acquisitions, sales rose 4%.",
    "Q2 2011": "when measured in fixed currencies, sales rose 8%. Adjusted for currency and acquisitions, sales rose 5%.",
    "Q3 2011": "when measured in fixed currencies, sales rose 6%. Adjusted for currency and acquisitions, sales rose 3%.",
    "Q4 2011": "Ecolab sales, as measured in fixed currencies and adjusted for special charges, Nalco and all other acquisitions, rose 4%.",
    "Q1 2012": "First quarter 2012 fixed currency sales rose 9% compared with first quarter 2011 pro forma fixed currency sales.",
    "Q2 2012": "Second quarter 2012 fixed currency sales rose 6% compared with second quarter 2011 pro forma fixed currency sales.",
    "Q3 2012": "Third quarter 2012 fixed currency sales rose 7% compared with third quarter 2011 pro forma fixed currency sales.",
    "Q4 2012": "fourth quarter 2012 fixed currency sales rose 7% compared with fourth quarter 2011 pro forma adjusted fixed currency sales.",
    "Q1 2013": "Ecolab’s reported and fixed currency sales rose 2% to a record $2.9 billion in the first quarter of 2013. When adjusted for "
               "acquisitions and divestitures, first quarter 2013 fixed currency sales rose 3%.",
    "Q2 2013": "Fixed currency sales rose 14%. Second quarter 2013 acquisition adjusted fixed currency sales rose 6%.",
    "Q3 2013": "Fixed currency sales rose 16%. Third quarter 2013 acquisition adjusted fixed currency sales rose 5%."}
STATED = {"Q4 2009": 2, "Q1 2010": 2, "Q2 2010": 3, "Q3 2010": 3, "Q4 2010": 2, "Q1 2011": 6, "Q2 2011": 8, "Q3 2011": 6, "Q4 2011": 7,
          "Q1 2012": 9, "Q2 2012": 6, "Q3 2012": 7, "Q4 2012": 7, "Q1 2013": 2, "Q2 2013": 14, "Q3 2013": 16}   # Q4 2011: the table's subtotal
half = lambda x: math.floor(abs(x) + 0.5) * (1 if x >= 0 else -1)
AEPS = r"Adjusted diluted earnings per share( \(Non-GAAP\))?"


def special(p, label, *vals):
    """The first row after the statement of income whose label matches and whose first numbers are `vals`; to the checklist."""
    ls = text(p)[2]
    i = next(k for k in range(len(ls)) if re.search(SI, ls[k]))
    for k in range(i, i + 90):
        cs = cells(ls[k])
        if re.fullmatch(label, cs[0]) and all(NUMCELL.match(c) for c in cs[1:] if c and c != "NM"):
            v = [num(c) for c in cs[1:] if c and c != "NM"]
            if v[:len(vals)] == [float(x) for x in vals]:
                CHECK.setdefault(p, []).append(ls[k])
                return ls[k]
    raise AssertionError((os.path.basename(p), label, vals))


PRINTS = []
for q in REL:
    p, sid = RP[q], SID[q]
    qn, fy = int(q[1]), int(q[3:])
    ns_, t1 = row(p, r"Net sales( \(1\))?", SI)
    cs_, t2 = row(p, r"Cost of sales( \(1\))?", SI)
    sg_, t3 = row(p, r"Selling, general and administrative expenses", SI)
    oi_, t4 = row(p, r"Operating income", SI)
    ep_, t5 = row(p, r"Diluted", SI)
    sh_, t6 = row(p, r"Diluted", SI, after=r"(?i)^Weighted-average common shares outstanding")
    (sp, sp0), (sc, sc0), (ss, ss0) = SPECIAL[q]
    rows_ = [t1, t2, t3, special(p, r"Special (\(gains\)|gains) and charges( \(1\))?", sp, sp0)]
    if sc or sc0:
        rows_.append(special(p, r"Subtotal( cost of sales)?", sc, sc0))
    if ss or ss0:
        rows_.append(special(p, r"Subtotal net sales", ss, ss0))
    rows_ += [t4, t5, t6]
    for j, s_ in ((0, sp), (1, sp0)):
        assert abs(ns_[j] - cs_[j] - sg_[j] - s_ - oi_[j]) < 0.21, (q, j)
    st_, t7 = row(p, r"Subtotal at fixed currency rates", SEG)
    ef_, t8 = row(p, r"Effect of foreign currency translation|Currency impact", SEG)
    co_, t9 = row(p, r"Consolidated", SEG)
    rows_ += [t7, t8, t9]
    assert abs(co_[0] - ns_[0]) < 0.06 and abs(co_[1] - ns_[1]) < 0.06, q
    pro = q in PRO
    if q == "Q4 2011":                            # the table's fixed-rate subtotal is legacy Ecolab; Nalco's month and the charge follow
        nal, t10 = row(p, r"Nalco subtotal", SEG)
        cor, t11 = row(p, r"Corporate", SEG)
        rows_ += [t10, t11]
        assert abs(st_[0] + ef_[0] + nal[0] + cor[0] - ns_[0]) < 0.11 and abs(st_[1] + ef_[1] - ns_[1]) < 0.11 and cor[0] == -ss
        fc, fc0 = st_[0], st_[1]
    elif pro:                                     # reported this year, reported a year ago, pro forma a year ago
        assert abs(st_[0] + ef_[0] - ns_[0]) < 0.11 and abs(st_[1] + ef_[1] - ns_[1]) < 0.11 and abs(st_[2] + ef_[2] - co_[2]) < 0.11, q
        fc, fc0 = st_[0], round(st_[2] + ss0, 1)  # before the special charge in net sales, as the release's 'adjusted' comparison
    else:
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
    if ss or ss0:
        raw.update(special_sales_m=ss, special_sales_prior_m=ss0)
    if pro:
        raw.update(rev_comp_m=co_[2], fc_prior_reported_m=st_[1])
    n0, n1 = ns_[0] + ss, ns_[1] + ss0            # net sales before a special charge booked in them
    oix, oix0 = oi_[0] + sp + sc + ss, oi_[1] + sp0 + sc0 + ss0
    m, m0 = round(oix / n0 * 100, 2), round(oix0 / n1 * 100, 2)
    g, g0 = round((n0 - cs_[0] + sc) / n0 * 100, 2), round((n1 - cs_[1] + sc0) / n1 * 100, 2)
    pr = {"quarter": q, "fy": fy, "q": qn, "source": sid, "published": PUB[q], "release_time": SOURCES[sid]["filed"], "release": PUB[q],
          "raw": raw, "sales_b": round(ns_[0] / 1000, 4), "sales_pct": pct1(co_[2] if pro else ns_[1], ns_[0]), "fc_pct": fcp,
          "op_margin": m, "op_margin_bp": round((m - m0) * 100 + 0.0, 1), "gross_margin": g,
          "gross_margin_bp": round((g - g0) * 100 + 0.0, 1), "eps_q": eps, "eps_q_prior": eps0, "eps_pct": pct1(eps0, eps),
          "diluted_shares_m": sh_[0], "rows": rows_, "next_print": f"Q{qn % 4 + 1} {fy + (1 if qn == 4 else 0)} print"}
    tot, tot0 = round(sp + sc + ss, 1), round(sp0 + sc0 + ss0, 1)
    sgn = lambda x: f"a ${abs(x):.1f}M net {'charge' if x > 0 else 'gain'}" if x else "none"
    extra = ""
    if pro:
        quote(p, "In order to provide a meaningful comparison of the results of operations, where")
        extra = (f"; both sales growth rates are against the release's pro forma {fy - 1} with Nalco, which it uses 'to provide a meaningful "
                 f"comparison' (against the year as reported: fixed currency {pct1(st_[1], st_[0]):+.1f}%, net sales {pct1(ns_[1], ns_[0]):+.1f}%); "
                 "the margin changes are against the year as reported, before the merger")
        pr["basis"] = f"against pro forma {fy - 1} with Nalco"
    if q == "Q4 2011":
        extra = ("; the segment table gives +6.5% for Ecolab without Nalco, merged on December 1; net sales, margins and shares hold Nalco's "
                 "one month, the adjusted EPS leaves it out")
        quote(p, "the Nalco merger which closed December 1, 2011")
        pr["basis"] = "Ecolab without Nalco"
    pr["note"] = (f"special gains and charges {sgn(tot)} (a year ago {sgn(tot0)}); diluted EPS ${ep_[0]:.2f} as reported (${ep_[1]:.2f} a year "
                  f"ago); the release: '{words}'{extra}")
    PRINTS.append(pr)
P = {p["quarter"]: p for p in PRINTS}
assert [P[q]["eps_q"] for q in REL] == [0.55, 0.41, 0.56, 0.66, 0.60, 0.45, 0.64, 0.75, 0.70, 0.50, 0.72, 0.87, 0.89, 0.60, 0.86, 1.04]
_prior = {x["quarter"]: x["eps_q"] for x in old["prints"]} | {q: P[q]["eps_q"] for q in REL}
for q in REL:                                     # each year-ago EPS is the figure the year-ago release printed
    assert P[q]["eps_q_prior"] == _prior[f"{q[:3]}{int(q[3:]) - 1}"], q
quote(RP["Q4 2009"], "Reported full year 2009 EPS $1.74, -3%; adjusted EPS $1.99, +7%, excluding special gains and charges and discrete tax items")
quote(RP["Q4 2011"], "Record adjusted EPS $0.70, +17% excluding special gains and charges, discrete tax items and Nalco merger impact")

# 2011 pro forma net sales with Nalco: the base a growth rate against pro forma 2011 applies to while 2011 is the last full year (display)
_pf, _pft = row(EX["2012-04-27"][0], r"Consolidated", r"^UNAUDITED PRO FORMA SEGMENT INFORMATION", after=r"^For the Twelve Months ended December 31, 2011", n=5)
assert _pf[4] == 11283.9
for q in ("Q1 2012", "Q2 2012", "Q3 2012"):
    P[q]["pf_base"] = {"fy": 2011, "rev_b": round(_pf[4] / 1000, 4), "source": SID["2012-04-27"], "note": "2011 pro forma net sales with Nalco",
                       "row": _pft}

# a Q4 print's full-year actuals: they extend the history from the release until the 10-K (the rollover rule)
for y, e_ in ((2009, 1.99), (2010, 2.23), (2011, 2.54), (2012, 2.98)):
    q = f"Q4 {y}"
    p = RP[q]
    ns_, _ = row(p, r"Net sales( \(1\))?", SI)
    oi_, _ = row(p, r"Operating income", SI)
    pt_, _ = row(p, r"Income before income taxes", SI)
    tx_, _ = row(p, r"Provision for income taxes", SI)
    ep_, _ = row(p, r"Diluted", SI)
    sh_, _ = row(p, r"Diluted", SI, after=r"(?i)^Weighted-average common shares outstanding")
    st_, _ = row(p, r"Subtotal at fixed currency rates", SEG)
    v, t = row(p, AEPS, r"^SUPPLEMENTAL DILUTED", nth=2)
    i = 3                                         # quarter, year-ago quarter, change, year, year-ago year
    sp, sc, ss = FYSP[y]
    assert v[6] == e_ and len(v) == 7, (q, v)
    if y == 2012:                                 # quarter: this year, a year ago, pro forma, two changes; then the year's five
        fcg, fc_note = pct1(st_[7] + SPECIAL["Q4 2012"][2][1], st_[5]), " (against pro forma 2011 with Nalco)"
    else:
        fcg, fc_note = pct1(st_[4], st_[3]), " (without Nalco)" if y == 2011 else ""
    P[q]["fy_actual"] = {
        "fy": y, "fy_label": f"FY{y % 100:02d}", "eps_normalized": e_, "revenue_usd_b": round(ns_[i] / 1000, 4), "diluted_shares_m": sh_[i],
        "op_margin": round((oi_[i] + sp + sc + ss) / (ns_[i] + ss) * 100, 2), "pretax_margin": round(pt_[i] / ns_[i] * 100, 2),
        "pretax_margin_note": f"FY{y % 100:02d} income before income taxes on net sales, as reported ({P[q]['source']})",
        "tax_rate": round(tx_[i] / pt_[i], 4), "tax_note": f"FY{y % 100:02d} provision for income taxes on income before income taxes",
        "sales_growth": pct1(ns_[i + 1], ns_[i]), "fc_growth": fcg,
        "normalization_note": f"FY{y % 100:02d} ${e_:.2f}, the {q} release's figure excluding special gains and charges"
                              f"{', discrete tax items and the Nalco merger impact' if y == 2011 else ' and discrete tax items'} (GAAP ${ep_[i]:.2f})",
        "rows": [t]}
    if fc_note:
        P[q]["fy_actual"]["fc_growth_note"] = fc_note
assert P["Q4 2011"]["fy_actual"]["sales_growth"] == 11.6 and P["Q4 2012"]["fy_actual"]["sales_growth"] == 74.1, "full-year columns"

# ── the history vintages: each 10-K's eleven-year summary ──
HEAD = "Summary Operating and Financial Data"
KEYS = {"total": r"Total \|", "cogs": r"Cost of sales \(", "sga": r"Selling, general and administrative expenses \|",
        "special": r"Special \(gains\) and charges \|", "oi": r"Operating income \|", "ni": r"Income from continuing operations \|",
        "eps": r"Diluted - continuing operations \|", "sh": r"Weighted-average common shares outstanding - diluted \|"}
SPY = {(2009, 1): [2009, 2008, 2007], (2010, 1): [2010, 2009, 2008, 2007], (2011, 1): [2011, 2010, 2009, 2008], (2012, 1): [2012, 2011, 2010, 2009],
       (2010, 2): [2004, 2003, 2002, 2001, 2000], (2011, 2): [2007, 2004, 2003, 2002, 2001], (2012, 2): [2008, 2007, 2004, 2003, 2002]}
CS = {2012: 93.9, 2011: 8.9, 2009: 12.6, 2004: -0.1, 2003: -0.1, 2002: 9.0, 2001: -0.6, 2000: 1.9}


def summary(y):
    p = D[y]
    ls = text(p)[2]
    i0 = next(k for k, s in enumerate(ls) if s.startswith(HEAD))
    out = {k: {} for k in list(KEYS) + ["adj"]}

    def take(rx, a, ys, k, nth=1):
        hits = [n for n in range(a, a + 62) if re.match(rx, ls[n])]
        n = hits[nth - 1]
        CHECK.setdefault(p, []).append(ls[n])
        v = [num(c) for c in cells(ls[n])[1:] if c]
        assert len(v) == len(ys), (y, k, ls[n], ys)
        out[k].update(zip(ys, v))

    halves = [(1, i0, [y - j for j in range(4)])]
    if y > 2009:
        i1 = next(k for k in range(i0 + 20, len(ls)) if re.match(rf"DECEMBER 31 .*\| {y - 4} \| {y - 5} \|", ls[k]))
        halves.append((2, i1, [y - 4 - j for j in range(7)]))
    for h_, a, ys in halves:
        for k, rx in KEYS.items():
            take(rx, a, SPY[(y, h_)] if k == "special" else ys, k)
        if y > 2009:                              # 'Earnings per share, as adjusted (Non-GAAP)': the second diluted continuing row
            assert any(ls[n].startswith("Earnings per share, as adjusted (Non-GAAP)") for n in range(a, a + 40))
            take(KEYS["eps"], a, ys, "adj", nth=2)
    if y == 2009:                                 # the converter splits this table: the second half's rows carry no labels
        ys = [2005 - j for j in range(7)]
        assert "2005 | 2004 | 2003 | 2002 | 2001 | 2000 | 1999" in ls
        for k, s, yy in (("total", "4,534.8 | 4,185.0 | 3,761.8 | 3,403.6 | 2,320.7 | 2,230.7 | 2,049.8", ys),
                         ("cogs", "2,248.8 | 2,033.5 | 1,846.6 | 1,688.7 | 1,121.1 | 1,056.9 | 963.9", ys),
                         ("sga", "1,743.0 | 1,656.1 | 1,458.7 | 1,302.9 | 896.4 | 862.4 | 803.0", ys),
                         ("special", "4.5 | 0.4 | 37.0 | 0.8 | (20.7)", [2004, 2003, 2002, 2001, 2000]),
                         ("oi", "543.0 | 490.9 | 456.1 | 375.0 | 302.4 | 332.1 | 282.9", ys),
                         ("ni", "320.1 | 283.7 | 261.7 | 199.8 | 179.3 | 202.6 | 172.1", ys),
                         ("eps", "1.23 | 1.09 | 0.99 | 0.76 | 0.68 | 0.76 | 0.63", ys),
                         ("sh", "260.1 | 260.4 | 262.7 | 261.6 | 259.9 | 263.9 | 268.8", ys)):
            assert s in ls, s
            CHECK.setdefault(p, []).append(s)
            out[k].update(zip(yy, [num(c) for c in cells(s)]))
    for yy in range(y - 9, y + 1):                # identities
        out["special"].setdefault(yy, 0.0)
        assert abs(out["total"][yy] - out["cogs"][yy] - out["sga"][yy] - out["special"][yy] - out["oi"][yy]) < 0.31, (y, yy)
        assert abs(out["ni"][yy] / out["sh"][yy] - out["eps"][yy]) < 0.021, (y, yy)   # income before the noncontrolling interest
    return out


SUM = {y: summary(y) for y in TEN}
prev = old["history_vintages"][-1]
for y in (2000, 2001, 2002, 2003, 2004, 2005, 2006):          # the as-reported EPS is the 2008-2009 sheet's, year by year
    assert SUM[2009]["eps"][y] == prev["eps_normalized"][str(y)] == (SUM[2010]["eps"][y] if y > 1999 else None), y
for y in range(2003, 2013):                       # the adjusted row is one series across the summaries, and the releases' own figures
    vals = {SUM[w]["adj"][y] for w in (2010, 2011, 2012) if y in SUM[w]["adj"]}
    assert len(vals) == 1, (y, vals)
COMPANY = {2007: (1.66, "EC15"), 2008: (1.86, "EC19"), 2009: (1.99, SID["Q4 2009"])}
for y, (e_, _) in list(COMPANY.items()) + [(2010, (2.23, 0)), (2011, (2.54, 0)), (2012, (2.98, 0))]:
    assert SUM[2012]["adj"][y] == e_, y
quote(D[2010], "Earnings per share, as adjusted (Non-GAAP) amounts exclude the impact of special gains and charges and discrete tax items.")
quote(D[2010], "Results for 2004 through 2000 have been restated to reflect the effect of retroactive application of ASC 718")
for y in (2011, 2012):
    quote(D[y], "amounts exclude the impact of special (gains) and charges, discrete tax items and for 2011, post merger legacy Nalco activity.")
WHO = {2009: "Ecolab develops and markets premium products and services for the hospitality, foodservice, healthcare and industrial markets.",
       2011: "The combined company develops and markets premium programs, products and services for the hospitality, foodservice, healthcare, "
             "industrial and energy markets in more than 160 countries.",
       2012: "We develop and market premium programs, products and services for the hospitality, foodservice, healthcare, industrial and energy "
             "markets in approximately 170 countries."}
WHO[2010] = WHO[2009]
RISK = "Our results depend upon the continued vitality of the markets we serve:"
COMP = {y: f"Our competitive market is made up of numerous {'' if y == 2009 else 'global, '}national, regional and local competitors." for y in TEN}
for y in TK:                                      # no 10-K of the range calls the business cyclical or names the cloud
    for w in ("cyclical", "cloud"):
        assert w not in (text(TK[y])[0] + text(D[y])[0]).lower(), (y, w)
DIVQ = {2009: ("2009 | $0.1400 | $0.1400 | $0.1400 | $0.1550 | $0.5750", 0.155), 2010: ("2010 | 0.1550 | 0.1550 | 0.1550 | 0.1750 | 0.6400", 0.175),
        2011: ("2011 | 0.1750 | 0.1750 | 0.1750 | 0.2000 | 0.7250", 0.20), 2012: ("2012 | 0.2000 | 0.2000 | 0.2000 | 0.2300 | 0.8300", 0.23)}
DIVW = {2009: "In December 2009, we increased our indicated annual dividend rate for the 18th consecutive year.",
        2010: "In December 2010, we increased our indicated annual dividend rate by 13%.",
        2011: "In December 2011, we increased our indicated annual dividend rate by 14%.",
        2012: "In December 2012, we increased our indicated annual dividend rate by 15%."}
BUY = {2009: "As of December 31, 2009, 2,720,784 shares remained to be purchased under the company’s repurchase authority.",
       2010: "As of December 31, 2010, 5,354,783 shares remained to be purchased under the company’s repurchase authority.",
       2011: "As of December 31, 2011, 18,532,979 shares remained to be repurchased under the company’s repurchase authorization.",
       2012: "As of December 31, 2012, 15,810,096 shares remained to be repurchased under the company’s repurchase authorization"}
US, OS, IN = "U.S. Cleaning & Sanitizing", "U.S. Other Services", "International"
GR = {2009: [(US, "Cleaning & Sanitizing | 2,663 | 2,661 | 2,351 | 0% | 13%"), (OS, "Other Services | 450 | 469 | 450 | (4) | 4"),
             (IN, "International | 2,675 | 2,651 | 2,492 | 1 | 6")],
      2010: [(US, "Cleaning & Sanitizing | 2,722 | 2,663 | 2,661 | 2% | 0%"), (OS, "Other Services | 449 | 450 | 469 | 0 | (4)"),
             (IN, "International | 3,016 | 2,922 | 2,895 | 3 | 1")],
      2011: [(US, "U.S. Cleaning & Sanitizing | 2,930 | 2,722 | 2,663 | 8% | 2%"), (OS, "U.S. Other Services | 457 | 449 | 450 | 2 | 0"),
             (IN, "International | 3,111 | 2,932 | 2,837 | 6 | 3"), ("Water Services", "Water Services | 67 | — | —"),
             ("Paper Services", "Paper Services | 34 | — | —"), ("Energy Services", "Energy Services | 93 | — | —")],
      2012: [(US, "U.S. Cleaning & Sanitizing | 2,992.9 | 2,839.0 | * | 5%"), (OS, "U.S. Other Services | 474.6 | 457.1 | 4"),
             ("International Cleaning, Sanitizing & Other Services", "Int’l Cleaning, Sanitizing & Other Services | 3,175.8 | 3,027.4 | * | 5"),
             ("Global Water", "Global Water | 2,087.4 | 2,014.0 | * | 4"), ("Global Paper", "Global Paper | 805.4 | 811.8 | * | (1)"),
             ("Global Energy", "Global Energy | 2,268.0 | 1,873.4 | * | 21")]}
GB = {y: f"{y} net sales by reportable segment at management's fixed currency rates" for y in TEN}
GB[2011] += " (Water, Paper and Energy hold Nalco's month of December)"
GB[2012] += " (growth against pro forma 2011 with Nalco)"
MERGED = {"business_line": "Water, hygiene and energy technologies and services for hospitality, foodservice, healthcare, industrial and energy markets",
          "trade": "water, hygiene and energy services", "key_buyers": "Restaurants, hotels, hospitals, food\n  plants, paper mills and energy producers"}
VINT = []
for y in TEN:
    p, sid = D[y], SID[y]
    s_ = SUM[y]
    yrs = range(y - 9, y + 1)
    fa = P[f"Q4 {y}"]["fy_actual"]
    if y == 2009:                                 # its summary prints no adjusted row: the 2008-2009 encoding, year by year
        eps = {k: COMPANY.get(k, (s_["eps"][k],))[0] for k in yrs}
        srcs = {k: COMPANY[k][1] if k in COMPANY else sid for k in yrs}
        norm = prev["normalization"] + "; " + fa["normalization_note"]
    else:                                         # the summary's own adjusted row, every year on its restated basis (the ACN rule)
        eps, srcs = {k: s_["adj"][k] for k in yrs}, {k: sid for k in yrs}
        norm = (f"diluted EPS from continuing operations as adjusted by the company, the FY{y} 10-K's eleven-year summary: excluding special "
                f"gains and charges and discrete tax items{'' if y == 2010 else ', and for FY11 legacy Nalco after the merger'}; the years to "
                f"2004 restated for ASC 718; GAAP FY{y % 100:02d} ${s_['eps'][y]:.2f}")
    pt_, _ = row(p, r"Income before income taxes", r"(?i)^CONSOLIDATED STATEMENT OF INCOME", n=3)
    tx_, _ = row(p, r"Provision for income taxes", r"(?i)^CONSOLIDATED STATEMENT OF INCOME", n=3)
    ocf, _ = row(p, r"Cash provided by operating activities", n=3)
    cap, _ = row(p, r"Capital expenditures", n=3)
    sp, sc, ss = FYSP[y]
    assert s_["special"][y] == sp and CS.get(y, 0) == sc
    opm = round((s_["oi"][y] + sp + sc + ss) / (s_["total"][y] + ss) * 100, 2)
    assert opm == fa["op_margin"] and eps[y] == fa["eps_normalized"] and s_["total"][y] == round(fa["revenue_usd_b"] * 1000, 1), y
    gr = []
    for name, line in GR[y]:
        quote(p, line)
        assert line in text(p)[2], line
        x1, x0 = (num(c) for c in cells(line)[1:3])
        gr.append([name, round(x1 / 1000, 3), pct1(x0, x1) if x0 else None])
    who, risk, comp = quote(TK[y], WHO[y]), quote(TK[y], RISK).rstrip(":"), quote(TK[y], COMP[y])
    v = {"published": PUB[y], "sources": [sid] + sorted({x for x in srcs.values() if x != sid}, key=lambda s: int(s[2:])),
         "company": "Ecolab Inc.", "exchange": "NYSE", "business_line": prev["business_line"],
         "fiscal_year_ends": {str(k): f"{k}-12-31" for k in yrs},
         "eps_normalized": {str(k): eps[k] for k in yrs},
         "eps_published": {str(k): (SOURCES.get(srcs[k]) or old["sources"][srcs[k]])["published"] for k in yrs},
         "eps_sources": {str(k): srcs[k] for k in yrs}, "normalization": norm,
         "revenue_usd_b": {str(k): round(s_["total"][k] / 1000, 4) for k in yrs},
         "diluted_shares_m": {str(k): round(s_["sh"][k], 1) for k in yrs}, "shares_published": {str(k): PUB[y] for k in yrs},
         "fy_label": f"FY{y % 100:02d}", "prev_fy_op_margin": opm,
         "prev_fy_op_margin_note": f"FY{y % 100:02d} operating income before special gains and charges on net sales ({sid})",
         "prev_fy_pretax_margin": round(pt_[0] / s_["total"][y] * 100, 2),
         "prev_fy_pretax_margin_note": f"FY{y % 100:02d} income before income taxes on net sales, as reported",
         "tax_rate": round(tx_[0] / pt_[0], 4), "tax_note": f"FY{y % 100:02d} provision for income taxes on income before income taxes",
         "prev_fy_sales_growth": pct1(s_["total"][y - 1], s_["total"][y]), "prev_fy_fc_growth": fa["fc_growth"],
         "dividend_annual": round(DIVQ[y][1] * 4, 2),
         "dividend_note": f"${DIVQ[y][1]:.4g} a quarter, the rate declared for the fourth quarter of {y}: '{quote(p, DIVW[y])}' ({sid})",
         "dividend_row": quote(p, DIVQ[y][0]), "groups": gr, "groups_basis": GB[y],
         "why": f"'{who}' A risk factor: '{risk}'; another: '{comp}' The FY{y} 10-K does not contain the word cyclical",
         "ocf_b": round(ocf[0] / 1000, 4), "capex_b": round(-cap[0] / 1000, 4), "fcf_b": round((ocf[0] + cap[0]) / 1000, 4),
         "fcf_label": f"FY{y % 100:02d}", "cash_return_text": quote(p, BUY[y]).rstrip("."), "pe_window_start": None,
         "cloud_note": f"the FY{y} 10-K does not contain the word cloud"}
    if "fc_growth_note" in fa:
        v["fc_growth_note"] = fa["fc_growth_note"]
    if y >= 2011:
        v.update(MERGED)
    VINT.append(v)
# the segments regrouped for 2013: the 8-K of 2013-04-26 recasts 2012 (the MSFT recast rule: a vintage of its own; only the groups move)
p, sid = EX["2013-04-26"]
quote(p, "Effective in the first quarter of 2013, the company changed its reportable segments")
quote(p, "a comparison of the company’s reported results for 2012 against reported results for 2011 is not entirely meaningful.")
gr = []
for name, line, line0 in (("Global Industrial", "Global Industrial | — | 4,762.2 | 4,762.2 | — | 569.5 | 569.5", "Global Industrial | — | — | — | — | 4,623.3 | 4,623.3"),
                          ("Global Institutional", "Global Institutional | — | 4,063.2 | 4,063.2 | — | 700.7 | 700.7",
                           "Global Institutional | — | — | — | — | 3,852.0 | 3,852.0"),
                          ("Global Energy", "Global Energy | 2,268.0 | 7.4 | 2,275.4 | 360.1 | 0.6 | 360.7",
                           "Global Energy | 92.3 | 1,824.8 | (43.7) | 1,873.4 | 8.8 | 1,882.2"),
                          ("Other", "Other | — | 736.3 | 736.3 | — | 103.0 | 103.0", "Other | — | — | — | — | 701.4 | 701.4")):
    x1, x0 = num(cells(quote(p, line))[3]), num(cells(quote(p, line0))[6])
    gr.append([name, round(x1 / 1000, 3), pct1(x0, x1)])
assert abs(sum(g_[1] for g_ in gr) - 11.8371) < 0.0021
quote(p, "Consolidated | 11,838.7 | — | 11,838.7 | 1,289.3 | — | 1,289.3")      # no consolidated figure moves
r_ = copy.deepcopy(VINT[-1])
r_.update(published=PUB["2013-04-26"], sources=[sid] + r_["sources"], groups=gr,
          groups_basis="2012 net sales by the segments reported from the first quarter of 2013, at fixed currency rates (growth against pro forma "
                       "2011 with Nalco)")
VINT.append(r_)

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
        for s in comp[1:]:
            quote(p, s)
        g["q_components"] = f"{comp[0]} gross margin and SG&A ratio: '{comp[1]}', '{comp[2]}'"
    G.append(g)


XS = "excluding special gains and charges and discrete tax items"
XN = "excluding special gains and charges, discrete tax items and the Nalco merger"
CONT = "Ecolab continues to expect adjusted earnings per share, which exclude special gains and charges and discrete tax items, for the full year ending "
guide(2010, "Q4 2009", ["Ecolab expects adjusted earnings per share, which exclude special gains and charges and discrete tax items, for the full year "
      "ending December 31, 2010 to be in the $2.17 to $2.25 range."], 2.17, 2.25, XS, "Ecolab expects modest sales growth in the first quarter 2010 over the first",
      ("Q1 2010", "Gross margin | approx. 50%", "SG&A % of sales | 39% - 40%"))
guide(2010, "Q1 2010", ["Ecolab now expects adjusted earnings per share, which exclude special gains and charges and discrete tax items, for the full year "
      "ending December 31, 2010 to be in the $2.21 to $2.26 range."], 2.21, 2.26, XS,
      "Ecolab expects continued sales growth in fixed currencies in the second quarter 2010 over the second quarter 2009; currency translation is "
      "expected to have a favorable effect on reported sales.", ("Q2 2010", "Gross Margins | 50% - 51 %", "SG&A % of Sales | approx. 38%"))
guide(2010, "Q2 2010", [CONT + "December 31, 2010 to be in the $2.21 to $2.26 range."], 2.21, 2.26, XS,
      "Ecolab expects continued sales growth in fixed currencies in the third quarter 2010 over the third quarter 2009; currency translation is "
      "expected to have an unfavorable effect on reported sales.", ("Q3 2010", "Gross Margins | approx. 51%", "SG&A % of sales | 36%-37%"))
guide(2010, "Q3 2010", ["Ecolab narrowed its forecasted range for adjusted earnings per share, which exclude special gains and charges and discrete tax "
      "items, for the full year ending December 31, 2010 to be in the $2.22 to $2.24 range from the previous forecast of $2.21 to $2.26."], 2.22, 2.24, XS,
      "Ecolab expects continued sales growth in fixed currencies in the fourth quarter 2010 over the fourth quarter 2009.",
      ("Q4 2010", "Gross Margins | approx. 51%", "SG&A % of sales | approx. 37%"))
guide(2011, "Q4 2010", ["Ecolab expects adjusted earnings per share, which exclude special gains and charges and discrete tax items, for the full year "
      "ending December 31, 2011 to be in the $2.47 to $2.53 range."], 2.47, 2.53, XS,
      "Ecolab expects improved sales growth in the first quarter 2011; currency translation is expected to have a favorable effect on reported sales.",
      ("Q1 2011", "Gross Margins | 49% - 50%", "SG&A % of sales | 38% - 39%"))
guide(2011, "Q1 2011", ["now expects adjusted earnings per share to be in the $2.49 to $2.53 range for the full year ending December 31, 2011."],
      2.49, 2.53, XS, "Ecolab expects improved year-over-year sales growth in the second quarter 2011.",
      ("Q2 2011", "Gross Margins | approx. 50%", "SG&A % of Sales | 36% - 37%"))
guide(2011, "2011-07-20", ["Ecolab has raised its full year 2011 adjusted earnings per share forecast, before consideration of the transaction, to $2.52 to "
      "$2.56 from $2.49 to $2.53."], 2.52, 2.56, XN)
guide(2011, "Q2 2011", ["Excluding the potential impact of our recently announced merger with Nalco and special gains and charges and discrete tax items, "
      "Ecolab now expects adjusted earnings per share to be in the $2.52 to $2.56 range, up 13% to 15% for the full year ending December 31, 2011."],
      2.52, 2.56, XN, "Ecolab expects improved year-over-year sales growth in the third quarter 2011.",
      ("Q3 2011", "Adjusted Gross Margins | 50% - 51%", "SG&A % of Sales | 35% - 36%"))
guide(2011, "Q3 2011", ["Ecolab now expects adjusted earnings per share, excluding the anticipated impact of the Nalco merger, to be in the $2.53 to $2.55 "
      "range, up 13% to 14% compared to 2010 adjusted earnings per share."], 2.53, 2.55, XN,
      "Ecolab expects improved year-over-year sales growth in the fourth quarter 2011.",
      ("Q4 2011", "Adjusted Gross Margins | 50% - 51%", "SG&A % of Sales | 35% - 36%"))
guide(2011, "2012-01-20", ["Ecolab expects adjusted diluted earnings per share, excluding the impact of the Nalco merger, to rise 14% to $2.54 for the year "
      "ended December 31, 2011."], 2.54, 2.54, XN)
guide(2012, "2012-01-20", ["has established a forecast range of $2.95 - $3.05 per diluted share."], 2.95, 3.05, XS)
R12 = "Ecolab continues to expect 2012 full-year adjusted earnings per share in a $2.95 to $3.05 range, representing a 16% to 20% increase over the prior year."
guide(2012, "Q4 2011", [R12], 2.95, 3.05, XS,
      "The underlying business growth is projected to be strong when compared with the combined companies’ pro forma first quarter 2011 performance; we "
      "look for upper single-digit sales growth",
      ("Q1 2012", "Adjusted Gross Margins, excluding special gains and charges | approx. 46%", "SG&A % of Sales, including impact of purchase accounting | 35%-36%"))
guide(2012, "Q1 2012", [R12], 2.95, 3.05, XS,
      "When compared with the combined companies’ pro forma second quarter 2011 performance, we look for mid-to-upper single digit sales growth",
      ("Q2 2012", "Adjusted Gross Margins, excluding special gains and charges | approx. 46%",
       "SG&A % of Sales, including impact of purchase accounting | approx. 33%"))
guide(2012, "Q2 2012", ["Ecolab narrowed its 2012 full-year adjusted earnings per share forecast to $2.95 to $3.02, representing a 16% to 19% increase over "
      "the prior year."], 2.95, 3.02, XS,
      "When compared with the combined companies’ pro forma third quarter 2011 performance, we look for mid single-digit fixed currency sales growth",
      ("Q3 2012", "Adjusted Gross Margins, excluding special gains and charges | approx. 46%",
       "SG&A % of Sales, including impact of purchase accounting | 32% - 33%"))
guide(2012, "Q3 2012", ["Ecolab narrowed its 2012 full-year adjusted earnings per share forecast to $2.96 to $3.00, representing a 17% to 18% increase over "
      "the prior year."], 2.96, 3.00, XS,
      "When compared with the combined companies’ fourth quarter 2011 pro forma performance, we look for mid single-digit fixed currency sales growth",
      ("Q4 2012", "Adjusted Gross Margins, excluding special gains and charges | 46% - 47%",
       "SG&A % of Sales, including impact of purchase accounting | approx. 32%"))
guide(2012, "2013-01-08", ["Ecolab expects to deliver full year 2012 adjusted diluted earnings per share in the $2.96 to $3.00 range"], 2.96, 3.00, XS)
XC = XS + ", without Champion"
guide(2013, "2013-01-08", ["Ecolab expects 2013 adjusted diluted earnings per share, excluding special gains and charges and discrete tax items, to be in a "
      "$3.38 to $3.48 range,"], 3.38, 3.48, XC)
quote(EX["2013-01-08"][0], "excluding the accretive impact of the pending Champion acquisition")
guide(2013, "Q4 2012", ["Ecolab continues to expect 2013 full-year adjusted earnings per share — excluding expected accretion from the Champion acquisition — "
      "in a $3.38 to $3.48 range, representing a 13% to 17% increase over the prior year."], 3.38, 3.48, XC,
      "When compared with the first quarter 2012 performance, we look for the first quarter 2013 to show moderate consolidated fixed currency sales growth.",
      ("Q1 2013", "Adjusted Gross Margins, excluding special gains and charges | approx. 46%", "SG&A % of Sales | 34% to 35%"))
guide(2013, "Q1 2013", ["Ecolab expects 2013 full-year adjusted earnings per share — including expected accretion from the Champion acquisition — in a $3.45 to "
      "$3.55 range, representing a 16% to 19% increase over the prior year."], 3.45, 3.55, XS + ", with Champion",
      "we look for the second quarter 2013 to show double-digit fixed currency sales growth, with acquisition-adjusted fixed currency sales growth in the "
      "mid-single digits", ("Q2 2013", "Adjusted Gross Margin, excluding special gains and charges | 45% to 46%", "SG&A % of Sales | 32% to 33%"))
guide(2013, "Q2 2013", ["Ecolab increased its 2013 full-year adjusted earnings per share forecast to the $3.48 to $3.56 range, representing a 17% to 19% "
      "increase over the prior year."], 3.48, 3.56, XS, None,
      ("Q3 2013", "Adjusted Gross Margin, excluding special gains and charges | approx. 46%", "SG&A % of Sales | 31% to 32%"))
guide(2013, "2013-09-12", ["re-confirming its 2013 full-year adjusted earnings per share forecast range of $3.48 to $3.56, representing a 17% to 19% increase "
      "over the prior year."], 3.48, 3.56, XS)
guide(2013, "Q3 2013", ["Ecolab narrowed its 2013 full-year adjusted earnings per share forecast to the $3.51 to $3.55 range, representing a 18% to 19% increase "
      "over the prior year."], 3.51, 3.55, XS, None,
      ("Q4 2013", "Adjusted Gross Margin, excluding special gains and charges | approx. 46%", "SG&A % of Sales | 31% to 32%"))

# ── dividends declared in an 8-K after the vintage (the OKE rule); each quote stops before a later year ──
DIVS = [{"published": PUB["2011-12-02"], "source": SID["2011-12-02"], "quarterly": 0.20,
         "quote": quote(EX["2011-12-02"][0], "increased the company’s quarterly cash dividend by 14% to $0.20 per common share"),
         "note": "$0.20 a quarter, declared on December 1, 2011"},
        {"published": PUB["2012-12-07"], "source": SID["2012-12-07"], "quarterly": 0.23,
         "quote": quote(EX["2012-12-07"][0], "declaration of an increased quarterly cash dividend of $0.23 per share"),
         "note": "$0.23 a quarter, announced on December 6, 2012"}]

# Yahoo's series against the summaries' annual price ranges
quote(D[2012], "Annual common stock price range | 72.79-57.44 | 58.13-43.81 | 52.46-40.66 | 47.88-29.27")
q_ = chart["indicators"]["quote"][0]
for y, (hi, lo) in {2012: (72.79, 57.44), 2011: (58.13, 43.81), 2010: (52.46, 40.66), 2009: (47.88, 29.27)}.items():
    ix = [i for i, t in enumerate(chart["timestamp"]) if dt.datetime.fromtimestamp(t + off, dt.timezone.utc).year == y and q_["high"][i] is not None]
    yh, yl = max(q_["high"][i] for i in ix), min(q_["low"][i] for i in ix)
    assert abs(yh / hi - 1) < 0.015 and abs(yl / lo - 1) < 0.015, (y, yh, hi, yl, lo)

# ── assemble, asserting every earlier fact is unchanged ──
for k in old:
    assert f[k] == old[k]
f["sources"].update(SOURCES)
f["history_vintages"] += VINT
f["prints"] += PRINTS
f["guides"] += G
f["dividends"] += DIVS
f["_doc"] = old["_doc"].replace("for the 2008-2009 retrospective, generated by retro/generators/ecl/gen_ecl.py",
                                "for the 2008-2013 retrospective, generated by retro/generators/ecl/gen_ecl.py (2008-2009) and gen_ecl_2010.py "
                                "(2010-2013)")
assert f["_doc"] != old["_doc"]
for k, x in old.items():
    if isinstance(x, list):
        assert f[k][:len(x)] == x, k
    elif isinstance(x, dict):
        assert all(f[k][i] == x[i] for i in x), k
out = A.out or os.path.join(REPO, "retro", "facts", "ECL.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_ecl_2010.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(SOURCES)} sources, +{len(VINT)} vintages, +{len(PRINTS)} prints, +{len(G)} guides, +{len(DIVS)} dividends; checklist "
      f"{sum(map(len, CHECK.values()))} strings -> {ck}")
for x in PRINTS:
    print(f"  {x['quarter']} {x['published']} fc {x['fc_pct']:+.1f} sales {x['sales_pct']:+.1f} eps {x['eps_q']:.2f}/{x['eps_q_prior']:.2f} "
          f"({x['eps_pct']:+.1f}) om {x['op_margin']:.2f} ({x['op_margin_bp']:+.0f}bp) gm {x['gross_margin']:.2f} ({x['gross_margin_bp']:+.0f}bp) "
          f"sh {x['diluted_shares_m']}")
for v in VINT:
    print(f"  vintage {v['fy_label']} {v['published']} eps {list(v['eps_normalized'].values())} om {v['prev_fy_op_margin']} fcg {v['prev_fy_fc_growth']} "
          f"groups {v['groups']}")
