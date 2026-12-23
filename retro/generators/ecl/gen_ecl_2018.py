#!/usr/bin/env python3
"""Extend retro/facts/ECL.json with 2018-2021 (filings accepted 2018-01-23 to 2021-10-26), asserting that every earlier fact is unchanged.
Same discipline as gen_ecl_2014.py: each raw figure is read from its own labelled row of a named table (the row text is kept in the fact
and written to the verbatim checklist), every rate, margin and change is computed, and every quote is asserted word for word in its own
filing. Only filings accepted on or before 2021-12-31 are read. The downloads (keep them outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 31462 <dir>
    python3 retro/tools/edgar.py fetch 31462 <dir> --from 2018-01-01 --to 2021-12-31 --forms 8-K 8-K/A 10-K 10-K/A

    python3 -I retro/generators/ecl/gen_ecl_2018.py --filings <dir> --facts-in <2008-2017 sheet> [--out retro/facts/ECL.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_ecl_2018.json

--facts-in is the 2008-2017 sheet gen_ecl_2014.py writes (default: retro/facts/ECL.json, which must then hold 2008-2017 only). What the
batch reads and decides is in retro/README.md, "ECL 2018-2021".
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
START, CUT = "2018-01-01", "2021-12-31"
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


ZW = "\u200b"                                      # filings from 2020 fill empty cells with zero-width spaces


def text(p):
    if p not in TEXT:
        with open(p, encoding="utf-8" if p.endswith(".rows.txt") else "latin-1", errors="replace") as fh:
            raw = fh.read()
        TEXT[p] = (re.sub(r"\s+", " ", raw.replace(ZW, "")), re.sub(r"\s+", " ", raw), raw.splitlines())
    return TEXT[p]


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed, zero-width spaces dropped); added to the checklist."""
    s1 = re.sub(r"\s+", " ", s)
    assert s1 in text(p)[0], (os.path.basename(p), s[:120])
    if s1 in text(p)[1]:
        CHECK.setdefault(p, []).append(s)
    else:                                         # a zero-width space inside: the raw stretch goes to the checklist
        rx = re.compile((ZW + "*").join(re.escape(c) for c in s1))
        CHECK.setdefault(p, []).append(rx.search(text(p)[1]).group(0))
    return s


def num(t):
    t = t.replace(",", "").replace("$", "").replace("%", "").replace(" ", "").rstrip("*")
    if t in ("—", "--", "–", "-", "", "NM"):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


def cells(line):
    """A converted row's label and its cells that hold something, a split negative ('(6.0 | )%') joined back."""
    line = re.sub(r"\(([\d.,]+)[ |]*\)", r"(\1)", line.replace(ZW, ""))
    cs = [c.strip() for c in line.split("|")]
    return cs[:1] + [c for c in cs[1:] if c]


def tidy(line):
    return " | ".join(cells(line))


NUMCELL = re.compile(r"^\(?\$?\s*\(?-?[\d,]+(\.\d+)?\)?%?$|^\$?\s*[—–-]%?$|^(\*|NM)$")


def find(p, label, anchor=None, after=None, n=None, nth=1, ok=None):
    """The nth row of a converted filing whose first cell matches `label` (a regex), at or after the first line matching `anchor` (and
    then `after`), whose other cells are numbers and pass `ok`; returns (numbers, the tidied row). The raw row goes to the checklist."""
    lines = text(p)[2]
    i = 0
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(lines)) if re.search(a, lines[k].replace(ZW, "")))
    seen = 0
    for k in range(i, len(lines)):
        cs = cells(lines[k])
        if re.fullmatch(label, cs[0]) and len(cs) > 1 and all(NUMCELL.match(c) for c in cs[1:]):
            vals = [num(c) for c in cs[1:]]
            if (n is None or len(vals) == n) and (ok is None or ok(vals)):
                seen += 1
                if seen == nth:
                    CHECK.setdefault(p, []).append(lines[k])
                    return vals, tidy(lines[k])
    raise AssertionError((os.path.basename(p), label, anchor, after, n, nth))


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


old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "ECL.json"), encoding="utf-8"))
assert all(s["published"] <= "2017-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2017 sheet"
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
REL = {"Q4 2017": "0001558370-18-000772", "Q1 2018": "0001558370-18-003587", "Q2 2018": "0001558370-18-005930",
       "Q3 2018": "0001558370-18-008013", "Q4 2018": "0001558370-19-000728", "Q1 2019": "0001558370-19-003538",
       "Q2 2019": "0001558370-19-006498", "Q3 2019": "0001558370-19-009260", "Q4 2019": "0001558370-20-000876",
       "Q1 2020": "0001558370-20-004432", "Q2 2020": "0001558370-20-008479", "Q3 2020": "0001558370-20-011768",
       "Q4 2020": "0001558370-21-001022", "Q1 2021": "0001558370-21-004851", "Q2 2021": "0001558370-21-009307",
       "Q3 2021": "0001558370-21-013476"}
TEN = {2017: "0001558370-18-000999", 2018: "0001558370-19-001379", 2019: "0001558370-20-001788", 2020: "0001558370-21-001916"}
EVT = {"2018-01-23": ("0001558370-18-000180", "Ecolab 8-K of 2018-01-23 (Items 2.02 and 7.01, exhibit 99.1: the U.S. tax law, 2017 and 2018 EPS ranges)",
                      "the 2017 and 2018 EPS ranges"),
       "2018-04-18": ("0001558370-18-003046", "Ecolab 8-K of 2018-04-18 (Item 2.02: 2017 and 2016 revised for the new revenue and pension standards)",
                      "history vintage: 2016 and 2017 revised, the segments at 2018 fixed rates"),
       "2019-02-04": ("0001558370-19-000341", "Ecolab 8-K of 2019-02-04 (Items 2.02, 2.05, 7.01 and 8.01, exhibit 99.1: the plan to spin off Upstream Energy, "
                      "2018 and 2019 EPS)", "the 2018 EPS and the 2019 EPS range"),
       "2020-03-18": ("0001558370-20-002876", "Ecolab 8-K of 2020-03-18 (Item 7.01, exhibit 99.1: COVID-19 and the full-year forecast)",
                      "the 2020 EPS range withdrawn"),
       "2020-04-20": ("0001558370-20-004073", "Ecolab 8-K of 2020-04-20 (Item 2.02: 2019 and 2018 by the reportable segments of 2020)",
                      "history vintage: the segments regrouped, no consolidated figure changed"),
       "2020-07-24": ("0001558370-20-008370", "Ecolab 8-K of 2020-07-24 (Item 2.02: 2019 and 2018 with the ChampionX business as discontinued operations)",
                      "history vintage: 2018 and 2019 from continuing operations"),
       "2020-09-25": ("0001558370-20-011283", "Ecolab 8-K of 2020-09-25 (Item 8.01, exhibit 99.1: the 2019 Form 10-K recast for discontinued operations "
                      "and the segments of 2020)", "history vintage: 2017 to 2019 from continuing operations")}
for key, acc in sorted([(k, a) for k, a in REL.items()] + [(k, a) for k, a in TEN.items()] + [(k, x[0]) for k, x in EVT.items()],
                       key=lambda x: ROWS[x[1]][1]):
    if key in REL:
        add(key, acc, "EX-99.1__*.rows.txt", f"Ecolab {key} earnings release (8-K Item 2.02, exhibit 99.1)",
            f"the {key} print: the statement of income, the reportable segment information, the diluted EPS table, the business outlook")
    elif key in TEN:
        add(key, acc, "10-K__*.rows.txt", f"Ecolab Inc. FY{key} 10-K", f"history vintage FY{key}")
    else:
        add(key, acc, "EX-99.1__*.rows.txt", EVT[key][1], EVT[key][2])
RP = {q: EX[q][0] for q in REL}
SID = {k: v[1] for k, v in EX.items()}
XP = lambda key, n: path(EVT[key][0], f"EX-99.{n}__*.rows.txt")        # an 8-K's other exhibits

# ── the prints ──
SI = r"^CONSOLIDATED STATEMENTS? OF INCOME"
SEG = r"^REPORTABLE SEGMENT INFORMATION"
CONT = [q for q in REL if (int(q[3:]), int(q[1])) >= (2020, 2)]        # the releases that show the ChampionX business as discontinued operations
SC = {"Q4 2017": (17.8, 4.1), "Q1 2018": (0, 1.5), "Q2 2018": (-0.1, 24.4), "Q3 2018": (3.6, 0.3), "Q4 2018": (5.8, 17.8), "Q1 2019": (3.6, 0),
      "Q2 2019": (7.9, -0.1), "Q3 2019": (11.3, 3.6), "Q4 2019": (15.7, 5.8), "Q1 2020": (9.1, 3.6), "Q2 2020": (27.0, 7.8), "Q3 2020": (9.5, 11.4),
      "Q4 2020": (2.6, 15.7), "Q1 2021": (19.6, 9.1), "Q2 2021": (3.7, 27.0), "Q3 2021": (52.9, 9.5)}       # special charges in cost of sales
CORP = {"Q2 2020": (12.3, 0.0), "Q3 2020": (48.2, 0.0), "Q4 2020": (41.9, 0.0), "Q1 2021": (33.2, 0.0), "Q2 2021": (35.0, 12.3), "Q3 2021": (35.9, 47.2)}
FYSP = {2017: (-3.7, 44.0), 2018: (126.7, 9.3), 2019: (211.6, 38.5), 2020: (179.6, 48.2)}     # the year's: the statement's line, cost of sales
AQ = "Acquisition and divestiture adjusted fixed currency sales "
PY = " when compared to the prior year."
W = lambda n, a, b, c: f"Ecolab's {n} quarter reported sales increased {a}% and fixed currency sales increased {b}%. {AQ}increased {c}%{PY}"
WORDS = {"Q4 2017": W("fourth", 9, 7, 6), "Q1 2018": W("first", 10, 6, 6), "Q2 2018": W("second", 7, 4, 5), "Q3 2018": W("third", 5, 6, 7),
         "Q4 2018": W("fourth", 3, 6, 6), "Q1 2019": W("first", 1, 4, 3), "Q2 2019": W("second", 2, 5, 4), "Q3 2019": W("third", 2, 3, 2),
         "Q4 2019": W("fourth", 2, 3, 1) + " Excluding the ChampionX business, acquisition adjusted fixed currency sales increased 3%.",
         "Q1 2020": W("first", 2, 3, 2) + " Excluding the Upstream Energy business, acquisition adjusted fixed currency sales increased 3%.",
         "Q2 2020": f"Ecolab's second quarter reported sales decreased 15% and fixed currency sales decreased 13%. {AQ}decreased 14%{PY}",
         "Q3 2020": f"Ecolab's third quarter reported and fixed currency sales both decreased 6%. {AQ}decreased 8%{PY}",
         "Q4 2020": f"Ecolab's fourth quarter reported and fixed currency sales both decreased 6%. {AQ}decreased 8%{PY}",
         "Q1 2021": f"Ecolab's first quarter reported sales decreased 4%, fixed currency sales decreased 6% and acquisition adjusted fixed currency sales decreased 8%{PY}",
         "Q2 2021": f"Ecolab's second quarter reported sales increased 18%, fixed currency sales increased 13% and acquisition adjusted fixed currency sales increased 12%{PY}",
         "Q3 2021": f"Ecolab's third quarter reported sales increased 10%, with fixed currency and acquisition adjusted fixed currency sales both increasing 8%{PY}"}
STATED = dict(zip(REL, (7, 6, 4, 6, 6, 4, 5, 3, 3, 3, -13, -6, -6, -6, 13, 8)))
half = lambda x: math.floor(abs(x) + 0.5) * (1 if x >= 0 else -1)
AEPS = r"Adjusted diluted earnings per share \(Non-GAAP\)"
SUP = r"^SUPPLEMENTAL DILUTED"
STD = "; the year-ago quarter as the release revises it for the new revenue and pension standards"


def cogs_special(p, sc, sc0):
    """The row of special charges in cost of sales: the footnote table's first subtotal, or its only item."""
    return find(p, r"Subtotal( \(a\))?|Acquisition and integration costs \(a\)", SI, ok=lambda v: v[:2] == [float(sc), float(sc0)])[1]


PRINTS = []
for q in REL:
    p, sid = RP[q], SID[q]
    qn, fy = int(q[1]), int(q[3:])
    two = lambda v: v[:2]
    ns_, t1 = find(p, r"Net sales", SI)
    cs_, t2 = find(p, r"Cost of sales \(\d\)", SI)
    sg_, t3 = find(p, r"Selling, general and administrative expenses", SI)
    s_, t4 = find(p, r"Special \(gains\) and charges \(\d\)", SI)
    oi_, t5 = find(p, r"Operating income", SI)
    ep_, t6 = (find(p, r"Continuing operations", SI, after=r"^Diluted") if q in CONT else find(p, r"Diluted", SI))
    sh_, t7 = find(p, r"Diluted", SI, after=r"^Weighted-average common shares outstanding")
    (sp, sp0), (sc, sc0) = two(s_), SC[q]
    rows_ = [t1, t2, t3, t4, cogs_special(p, sc, sc0), t5, t6, t7]
    for j, x in ((0, sp), (1, sp0)):
        assert abs(ns_[j] - cs_[j] - sg_[j] - x - oi_[j]) < 0.21, (q, j)
    st_, t8 = find(p, r"Subtotal at fixed currency rates", SEG)
    ef_, t9 = find(p, r"Currency impact", SEG)
    co_, t10 = find(p, r"Consolidated reported GAAP net sales", SEG)
    rows_ += [t8, t9, t10]
    assert two(co_) == two(ns_), q
    assert abs(st_[0] + ef_[0] - ns_[0]) < 0.11 and abs(st_[1] + ef_[1] - ns_[1]) < 0.11, (q, "the segments add to net sales")
    fc, fc0 = two(st_)
    assert half((fc / fc0 - 1) * 100) == STATED[q] == st_[2], (q, (fc / fc0 - 1) * 100, STATED[q])
    words = quote(p, WORDS[q])
    v0, u0 = find(p, AEPS, SUP)
    v1, u1 = find(p, AEPS, SUP, nth=2)
    col = {1: 0, 2: 1, 3: 3, 4: 5}[qn]
    assert len(v0) == 7 and len(v1) == col + (2 if qn > 1 else 1), (q, v0, v1)   # the running total follows each quarter from the second
    eps, eps0 = v1[col], v0[col]
    rows_ += [u0, u1]
    raw = {"rev_m": ns_[0], "rev_prior_m": ns_[1], "cogs_m": cs_[0], "cogs_prior_m": cs_[1], "oi_m": oi_[0], "oi_prior_m": oi_[1],
           "special_m": sp, "special_prior_m": sp0, "special_cogs_m": sc, "special_cogs_prior_m": sc0, "eps_q": eps, "eps_q_prior": eps0,
           "eps_gaap": ep_[0], "eps_gaap_prior": ep_[1], "dil_sh_m": sh_[0], "fc_m": fc, "fc_prior_m": fc0}
    m, m0 = round((oi_[0] + sp + sc) / ns_[0] * 100, 2), round((oi_[1] + sp0 + sc0) / ns_[1] * 100, 2)
    g, g0 = round((ns_[0] - cs_[0] + sc) / ns_[0] * 100, 2), round((ns_[1] - cs_[1] + sc0) / ns_[1] * 100, 2)
    v, t = find(p, r"Non-GAAP adjusted gross margin")                    # each release prints the adjusted gross margin: it agrees with the computed one
    assert abs(v[0] - g) < 0.056 and abs(v[1] - g0) < 0.056, (q, v, g, g0)
    pr = {"quarter": q, "fy": fy, "q": qn, "source": sid, "published": PUB[q], "release_time": SOURCES[sid]["filed"], "release": PUB[q],
          "raw": raw, "sales_b": round(ns_[0] / 1000, 4), "sales_pct": pct1(ns_[1], ns_[0]), "fc_pct": pct1(fc0, fc),
          "op_margin": m, "op_margin_bp": round((m - m0) * 100 + 0.0, 1), "gross_margin": g,
          "gross_margin_bp": round((g - g0) * 100 + 0.0, 1), "eps_q": eps, "eps_q_prior": eps0, "eps_pct": pct1(eps0, eps),
          "diluted_shares_m": sh_[0], "rows": rows_, "next_print": f"Q{qn % 4 + 1} {fy + (1 if qn == 4 else 0)} print"}
    tot, tot0 = round(sp + sc, 1), round(sp0 + sc0, 1)
    sgn = lambda x: f"a ${abs(x):.1f}M net {'charge' if x > 0 else 'gain'}" if x else "none"
    extra = STD if fy == 2018 else ""
    if q in CONT:
        pr["basis"] = "from continuing operations"
        k_, tk = find(p, r"Corporate", SEG)       # sales at fixed rates to the separated business under its supply agreements
        assert two(k_) == list(CORP[q]), (q, k_)
        rows_.append(tk)
        extra = (f"; continuing operations in both quarters, without the separated ChampionX business; Corporate's ${k_[0]:.1f}M of supply sales to "
                 f"it are in ({f'${k_[1]:.1f}M' if k_[1] else 'none'} a year ago)")
    elif q == "Q1 2020":
        extra = "; the Upstream Energy business is in both quarters"
    pr["note"] = (f"special gains and charges {sgn(tot)} (a year ago {sgn(tot0)}); diluted EPS ${ep_[0]:.2f} as reported (${ep_[1]:.2f} a year "
                  f"ago); the release: '{words}'{extra}")
    PRINTS.append(pr)
P = {p["quarter"]: p for p in PRINTS}
assert [P[q]["eps_q"] for q in REL] == [1.39, 0.91, 1.27, 1.53, 1.54, 1.03, 1.42, 1.71, 1.66, 1.13, 0.65, 1.15, 1.23, 0.81, 1.22, 1.38]
# each year-ago EPS is the figure the year-ago release printed, or the one an 8-K had revised by then
v, t = find(XP("2018-04-18", 2), r"Revised Non-GAAP adjusted diluted EPS")
assert v == [0.80, 1.12, 1.38, 1.38, 4.68]
R18 = {f"Q{i + 1} 2017": x for i, x in enumerate(v[:4])}
v, t = find(XP("2020-07-24", 2), r"Non-GAAP adjusted diluted EPS from continuing operations")
assert v == [0.88, 1.27, 1.52, 1.45, 5.12, 0.99]
R20 = {f"Q{i + 1} 2019": x for i, x in enumerate(v[:4])} | {"Q1 2020": v[5]}
_prior = {x["quarter"]: x["eps_q"] for x in old["prints"]} | {q: P[q]["eps_q"] for q in REL}
for q in REL:
    yq = f"{q[:3]}{int(q[3:]) - 1}"
    want = R18[yq] if yq in R18 else R20[yq] if yq in R20 and q in CONT else _prior[yq]
    assert P[q]["eps_q_prior"] == want, (q, P[q]["eps_q_prior"], want)

# a Q4 print's full-year actuals: they extend the history from the release until the 10-K (the rollover rule)
for y, e_ in ((2017, 4.69), (2018, 5.25), (2019, 5.82), (2020, 4.02)):
    q = f"Q4 {y}"
    p, c = RP[q], q in CONT
    ns_, _ = find(p, r"Net sales", SI)
    oi_, _ = find(p, r"Operating income", SI)
    pt_, _ = find(p, r"Income before income taxes", SI)
    tx_, _ = find(p, r"Provision for income taxes", SI)
    s_, _ = find(p, r"Special \(gains\) and charges \(\d\)", SI)
    ep_, _ = (find(p, r"Continuing operations", SI, after=r"^Diluted") if c else find(p, r"Diluted", SI))
    sh_, _ = find(p, r"Diluted", SI, after=r"^Weighted-average common shares outstanding")
    st_, tf = find(p, r"Subtotal at fixed currency rates", SEG, ok=lambda v: v[0] > 9000)
    v, t = find(p, AEPS, SUP, nth=2)
    i = 3                                         # quarter, year-ago quarter, change, year, year-ago year
    sp, sc = FYSP[y]
    assert v[6] == e_ and len(v) == 7 and s_[2] == sp, (q, v, s_)
    P[q]["fy_actual"] = {
        "fy": y, "fy_label": f"FY{y % 100:02d}", "eps_normalized": e_, "revenue_usd_b": round(ns_[i] / 1000, 4), "diluted_shares_m": sh_[i],
        "op_margin": round((oi_[i] + sp + sc) / ns_[i] * 100, 2), "pretax_margin": round(pt_[i] / ns_[i] * 100, 2),
        "pretax_margin_note": f"FY{y % 100:02d} income before income taxes on net sales, as reported ({P[q]['source']})",
        "tax_rate": round(tx_[i] / pt_[i], 4), "tax_note": f"FY{y % 100:02d} provision for income taxes on income before income taxes",
        "sales_growth": pct1(ns_[i + 1], ns_[i]), "fc_growth": pct1(st_[1], st_[0]),
        "normalization_note": f"FY{y % 100:02d} ${e_:.2f}, the {q} release's figure {'from continuing operations ' if c else ''}excluding special gains "
                              f"and charges and discrete tax items (GAAP ${ep_[i]:.2f})",
        "rows": [t, tf]}
P["Q4 2020"]["fy_actual"]["fc_growth_note"] = " (both from continuing operations)"
assert [P[f"Q4 {y}"]["fy_actual"]["sales_growth"] for y in TEN] == [5.2, 6.0, 1.6, -6.1], "full-year columns"
# the one-off tests of each year (the AAPL FY2002 rule and its mirror): net special and discrete items per share, GAAP against adjusted
for y, gaap, adj in ((2017, 5.13, 4.69), (2018, 4.88, 5.25), (2019, 5.33, 5.82), (2020, 3.33, 4.02)):
    assert adj / 2 < gaap < 2 * adj, y

# ── the history vintages: five years of selected data in each 10-K and in the recast 10-K of 2020-09-25; an earlier year keeps the latest
# filing that reported it, and the 8-Ks that recast a year replace that year alone ──
RISK = "Our results depend upon the continued vitality of the markets we serve"
COMP = {2017: "Our competitive market is made up of numerous global, national, regional and local competitors.",
        2018: "First, we compete with a small number of large companies selling directly or through distributors on a national or international scale."}
PEOPLE = " that protect people and vital resources."
WHO = {2017: "With 2017 sales of $13.8 billion, we are the global leader in water, hygiene and energy technologies and services" + PEOPLE,
       2018: "With 2018 sales of $14.7 billion, we are the global leader in water, hygiene and energy technologies and services" + PEOPLE,
       2019: "With 2019 sales of $14.9 billion, we believe we are the global leader in water, hygiene and energy technologies and services" + PEOPLE,
       "2020-09-25": "With 2019 sales of $12.6 billion, we believe we are a global leader in water and hygiene technologies, infection prevention solutions and "
                     "services" + PEOPLE,
       2020: "With 2020 sales of $11.8 billion, we believe we are the global leader in water, hygiene and infection prevention solutions and services."}
SERVES = "serves the process chemicals and water treatment needs of the global petroleum and petrochemical industries"
CLIMATE = "None of these laws and regulations directly apply to Ecolab at the present time"
CLIMATE20 = "We have not determined that any of these laws directly impact Ecolab at the present time"
UPDOWN = "leading global providers of specialty chemicals to the upstream oil and gas industry, and downstream refineries and petrochemical operations"
DOWN = "leading global providers of specialty chemicals to downstream refineries and petrochemical operations"
CCA = "Customer’s Accounting for Implementation Costs Incurred in a Cloud Computing Arrangement That Is a Service Contract"
RB = "Mr. Duijser joined RB from Amazon.com, Inc."
DOC = {k: EX[k][0] for k in (2017, 2018, 2019, "2020-09-25", 2020)}
NAME = {k: f"the FY{k} 10-K" for k in TEN} | {"2020-09-25": "the recast 2019 10-K (8-K of 2020-09-25)"}
for k, p in DOC.items():                          # what the 10-Ks do not say
    t = text(p)[0].lower()
    for w in ("cyclical", "electronic commerce", "cord-cutting", "decarbon", "paris agreement", "electric vehicle", "electric-vehicle", "crypto", "blockchain",
              "bitcoin", "digital currenc"):
        assert w not in t, (k, w)
    n = {w: t.count(w) for w in ("cloud", "amazon", "e-commerce", "streaming")}
    want = {2017: (0, 0, 0, 0), 2018: (1, 0, 0, 0), 2019: (1, 1, 0, 0), "2020-09-25": (1, 1, 0, 0), 2020: (2, 1, 1, 1)}[k]
    assert tuple(n.values()) == want, (k, n)
    if want[1]:
        quote(p, RB)
    if want[0]:
        quote(p, CCA)
quote(DOC[2020], "Amazon.com, Inc., a global service provider for e-commerce, cloud computing, digital streaming, and artificial intelligence")
DIVQ = {2017: ([0.37, 0.37, 0.37, 0.41, 1.52], 11), 2018: ([0.41, 0.41, 0.41, 0.46, 1.69], 12), 2019: ([0.46, 0.46, 0.46, 0.47, 1.85], 2),
        2020: ([0.47, 0.47, 0.47, 0.48, 1.89], 2)}
BUY = {2017: "12,358,110", 2018: "8,651,394", 2019: "6,805,010", 2020: "6,239,946"}
ISTMT = r"(?i)^CONSOLIDATED STATEMENTS? OF INCOME$"
OLDSEG = ("Global Industrial", "Global Institutional", "Global Energy", "Other")
R20SEG = ("Global Industrial", "Global Institutional", "Global Healthcare and Life Sciences", "Upstream Energy", "Other")
NEWSEG = ("Global Industrial", "Global Institutional & Specialty", "Global Healthcare & Life Sciences", "Other")


def selected(key, last):
    """The five years of net sales and adjusted EPS, and the income statement's three years of diluted shares."""
    p = DOC[key]
    hdr = r"\| 2017 \| 2016 \| 2015 \| 2014 \| 2013" if key == 2017 else rf"\| {last} \(1\) \| {last - 1} \(2\) \| {last - 2} \(3\)"
    ls = [tidy(x) for x in text(p)[2]]
    a = next(k for k, s in enumerate(ls) if re.search(hdr, s))
    CHECK.setdefault(p, []).append(text(p)[2][a])
    five = [last - j for j in range(5)]
    def r(rx, n=5):
        k = next(k for k in range(a, a + 60) if re.fullmatch(rx, cells(ls[k])[0]) and len(cells(ls[k])) == n + 1)
        CHECK.setdefault(p, []).append(text(p)[2][k])
        return [num(c) for c in cells(ls[k])[1:]]
    out = {"total": dict(zip(five, r(r"Net sales"))),
           "adj": dict(zip(five, r(r"Diluted earnings per share, as adjusted \(Non-GAAP\) \(2\)|Adjusted diluted earnings per share( from continuing "
                                   r"operations)? \(Non-GAAP\)")))}
    if key == 2017:
        out["sh"] = dict(zip(five, r(r"Weighted-average common shares outstanding - diluted")))
    else:
        v, _ = find(p, r"Diluted", ISTMT, after=r"^Weighted-average common shares outstanding", n=3)
        out["sh"] = dict(zip(five, v))
    return out


def carry(prev, last, new, sid, day):
    """The ten years to `last`: each year from the newest filing that reports it, else as the previous vintage carries it."""
    v = {}
    for name, key, unit in (("eps_normalized", "adj", 1), ("revenue_usd_b", "total", 1000), ("diluted_shares_m", "sh", 1)):
        d = {str(k): (round(new[key][k] / unit, 4) if k in new[key] else prev[name][str(k)]) for k in range(last - 9, last + 1)}
        v[name] = d
    ys = [str(k) for k in range(last - 9, last + 1)]
    v["eps_published"] = {k: day if int(k) in new["adj"] else prev["eps_published"][k] for k in ys}
    v["eps_sources"] = {k: sid if int(k) in new["adj"] else prev["eps_sources"][k] for k in ys}
    v["shares_published"] = {k: day if int(k) in new["sh"] else prev["shares_published"][k] for k in ys}
    v["sources"] = [sid] + sorted({s for s in v["eps_sources"].values()} - {sid}, key=lambda s: -int(s[2:]))
    v["fiscal_year_ends"] = {k: f"{k}-12-31" for k in ys}
    return v


def segs(p, names, anchor=None, n=5, i=0, j=1, sub=r"Subtotal at fixed currency( rates)?", nth=1):
    """Each segment's net sales at fixed rates in columns i and j, checked against the subtotal row."""
    gr, tot = [], [0, 0]
    for name in names:
        v, _ = find(p, re.escape(name), anchor, n=n, nth=nth, after=None if name == names[0] else "^" + re.escape(names[0]) + r" \|")
        gr.append([name, round(v[i] / 1000, 3), pct1(v[j], v[i]) if v[j] else None])   # no prior year: the engine says so
        tot[0] += v[i]
        tot[1] += v[j]
    s, _ = find(p, sub, anchor, n=n, nth=nth)
    assert abs(tot[0] - s[i]) < 0.21 and abs(tot[1] - s[j]) < 0.21, (os.path.basename(p), tot, s)
    return gr, pct1(s[j], s[i])


EV = "EV: {d} does not mention electric vehicles, and it sells treatment chemicals to refineries ('{q}'), not fuel or vehicle parts"
CR = "CRYPTO: it processes no payments, and {d} names no cryptocurrency or blockchain"
prev = old["history_vintages"][-1]
VINT = []


def tenk(key, last, names, trade, buyers, line, cont):
    global prev
    p, sid, day, d = DOC[key], SID[key], PUB[key], NAME[key]
    new = selected(key, last)
    v = carry(prev, last, new, sid, day)
    fy = f"FY{last % 100:02d}"
    ns_, _ = find(p, r"(Total net sales|Net sales)", ISTMT, n=3)
    oi_, _ = find(p, r"Operating income", ISTMT, n=3)
    s_, _ = find(p, r"Special \(gains\) and charges", ISTMT, n=3)
    pt_, _ = find(p, r"Income before income taxes", ISTMT, n=3)
    tx_, _ = find(p, r"Provision for income taxes", ISTMT, n=3)
    ep_, _ = (find(p, r"Continuing operations", ISTMT, after=r"^Diluted", n=3) if cont else find(p, r"Diluted", ISTMT, n=3))
    ocf, _ = find(p, r"Cash provided by operating activities" + (" - continuing operations" if cont else ""), n=3)
    cap, _ = find(p, r"Capital expenditures", n=3)
    sp, sc = (FYSP[last] if key in TEN else (120.2, 38.5))
    for part in ((39.3, 8.9) if key == 2020 else (sc,)):              # FY2020: product and equipment, service and lease
        quote(p, f"special charges of ${part:.1f} in {last}")
    assert key != 2020 or round(39.3 + 8.9, 1) == sc
    assert s_[0] == sp and ns_[0] == new["total"][last], (key, s_, ns_)
    if key in TEN:
        fa = P[f"Q4 {last}"]["fy_actual"]
        assert new["adj"][last] == fa["eps_normalized"] and ns_[0] == round(fa["revenue_usd_b"] * 1000, 1), key
    dv, dp = DIVQ[last]
    x, drow = find(p, str(last), r"we increased our indicated annual dividend rate", n=5)
    assert x == dv, (key, x)
    gr, fcg = segs(p, names)
    wh, rk = quote(p, WHO[key]), quote(p, RISK)
    cp = quote(p, COMP[2017] if key == 2017 else COMP[2018])
    share = {g[0]: round(g[1] / sum(z[1] for z in gr) * 100) for g in gr}
    if cont:
        en = (f"ENERGY_TRANSITION names the reserves and the refining, which it does not own: without the separated upstream business it is among the "
              f"'{quote(p, DOWN)}', and of climate-change laws {d} says '{quote(p, CLIMATE20 if key == 2020 else CLIMATE)}'")
    else:
        en = (f"ENERGY_TRANSITION names the reserves and the refining, which it does not own: Global Energy ({share['Global Energy']}% of {last} net sales at "
              f"fixed rates) '{quote(p, SERVES)}', and of climate-change laws {d} says '{quote(p, CLIMATE)}'")
    v.update({
        "published": day, "company": "Ecolab Inc.", "exchange": "NYSE", "business_line": line,
        "normalization": NORM[key], "fy_label": fy, "prev_fy_op_margin": round((oi_[0] + sp + sc) / ns_[0] * 100, 2),
        "prev_fy_op_margin_note": f"{fy} operating income before special gains and charges on net sales ({sid})",
        "prev_fy_pretax_margin": round(pt_[0] / ns_[0] * 100, 2),
        "prev_fy_pretax_margin_note": f"{fy} income before income taxes on net sales, as reported", "tax_rate": round(tx_[0] / pt_[0], 4),
        "tax_note": f"{fy} provision for income taxes on income before income taxes", "prev_fy_sales_growth": pct1(ns_[1], ns_[0]), "prev_fy_fc_growth": fcg,
        "dividend_annual": round(dv[3] * 4, 2),
        "dividend_note": f"${dv[3]:.2f} a quarter, the rate declared for the fourth quarter of {last}: "
                         f"'{quote(p, f'In December {last}, we increased our indicated annual dividend rate by {dp}%.')}' ({sid})",
        "dividend_row": drow, "groups": gr, "groups_basis": f"{last} net sales by reportable segment at management's fixed currency rates",
        "why": f"'{wh}' A risk factor: '{rk}'; {'another' if key == 2017 else 'on competition'}: '{cp}' {d[0].upper() + d[1:]} does not contain the word cyclical",
        "ocf_b": round(ocf[0] / 1000, 4), "capex_b": round(-cap[0] / 1000, 4), "fcf_b": round((ocf[0] + cap[0]) / 1000, 4),
        "fcf_label": fy + (" (continuing operations)" if cont else ""),
        "cash_return_text": quote(p, f"As of December 31, {last}, {BUY[last]} shares remained to be repurchased under the Company’s repurchase authorization"),
        "pe_window_start": None, "trade": trade, "key_buyers": buyers,
        "cloud_note": f"{d} does not contain the word cloud" if key == 2017 else
                      f"{d} has the word cloud only in an accounting standard's entry ('{CCA}')" + (" and an officer's biography" if key == 2020 else ""),
        "retail_note": f"ECOMMERCE: retail is one of the sectors whose hygiene it serves, and {d} " +
                       ("names neither e-commerce nor Amazon" if key in (2017, 2018) else
                        f"names Amazon{' and e-commerce' if key == 2020 else ''} only in an officer's biography ('{RB}')"),
        "energy_note": en})
    if key != 2017:
        v["ev_note"] = EV.format(d=d, q=quote(p, DOWN if cont else UPDOWN))
        v["crypto_note"] = CR.format(d=d)
    if cont:
        v["fc_growth_note"] = " (from continuing operations)"
    VINT.append(v)
    prev = v
    assert v["eps_normalized"][str(last)] == new["adj"][last]
    return v


def recast(key, base, last, new, over, extra_sources=()):
    """An 8-K that revises years of the vintage in force: those years and the stated fields change, the rest is carried."""
    global prev
    v = {k: x for k, x in base.items()}
    v.update(carry(base, last, new, SID[key], PUB[key]))
    v["sources"] = [SID[key]] + [s for s in base["sources"] if s != SID[key]]
    v["published"] = PUB[key]
    v.update(over)
    VINT.append(v)
    prev = v
    return v


BL = "Water, hygiene and energy technologies and services for hospitality, foodservice, healthcare, industrial and energy markets"
BL20 = "Water, hygiene and infection prevention solutions and services for food, healthcare, hospitality and industrial markets"
TR, TR20 = "water, hygiene and energy services", "water, hygiene and infection prevention services"
KB, KB20 = prev["key_buyers"], "Restaurants, hotels, hospitals, food\n  plants and paper mills"
assert prev["business_line"] == BL and prev["trade"] == TR
EXC = "excluding special gains and charges and discrete tax items, and for FY11 legacy Nalco after the merger"
OLDER = "each earlier year as the latest 10-K that reported it prints it"
NORM = {2017: f"diluted EPS as adjusted by the company, the selected financial data of the FY2017 10-K (2013-2017), {OLDER}: {EXC}; GAAP FY17 $5.13",
        "2018-04-18": f"diluted EPS as adjusted by the company, 2017 as the 8-K of 2018-04-18 revises it for the new revenue and pension standards (4.68 for 4.69), "
                      f"{OLDER}: {EXC}; GAAP FY17 $5.12",
        2018: f"diluted EPS as adjusted by the company, the selected financial data of the FY2018 10-K (2014-2018; 2016 on with the new revenue standard), {OLDER}: "
              f"{EXC}; GAAP FY18 $4.88",
        2019: f"diluted EPS as adjusted by the company, the selected financial data of the FY2019 10-K (2015-2019; 2016 on with the new revenue standard), {OLDER}: "
              f"{EXC}; GAAP FY19 $5.33",
        "2020-07-24": f"diluted EPS as adjusted by the company, 2018 and 2019 from continuing operations as the 8-K of 2020-07-24 recasts them (4.58 for 5.25, 5.12 for "
                      f"5.82); 2010-2017 include the separated ChampionX business, a seam; {OLDER}: {EXC}; GAAP FY19 $4.87 from continuing operations",
        "2020-09-25": f"diluted EPS as adjusted by the company, 2017-2019 from continuing operations as the 8-K of 2020-09-25 recasts them (4.10 for 4.68, 4.58, 5.12); "
                      f"2010-2016 include the separated ChampionX business, a seam; {OLDER}: {EXC}; GAAP FY19 $4.87 from continuing operations",
        2020: f"diluted EPS as adjusted by the company, the selected financial data of the FY2020 10-K (2016-2020), 2017 on from continuing operations; 2011-2016 "
              f"include the separated ChampionX business, a seam; {OLDER}: {EXC}; GAAP FY20 $3.33 from continuing operations"}

# FY2017, and 2016-2017 revised for the new standards (8-K of 2018-04-18)
b = tenk(2017, 2017, OLDSEG, TR, KB, BL, False)
x1, x3, x5 = (XP("2018-04-18", n) for n in (1, 3, 5))
tn, _ = find(x1, r"Total net sales")
oi, _ = find(x1, r"Operating income")
pt, _ = find(x1, r"Income before income taxes")
tx, _ = find(x1, r"Provision for income taxes")
sh, _ = find(x1, r"Diluted", after=r"^Weighted-average common shares outstanding")
ae, _ = find(x5, r"Revised Non-GAAP adjusted diluted EPS")
sp, sc = FYSP[2017]
R17, R16 = tn[3], tn[7]
assert (R17, R16, oi[3], pt[3], ae, sh) == (13835.9, 13151.8, 1950.1, 1762.4, [4.68, 4.37], [294.0, 294.0, 296.7, 296.7]), (tn, oi, pt, ae, sh)
quote(x1, "Total cost of sales includes special charges of $44.0 million and $66.0 million in 2017 and 2016, respectively")
gr = []
for name in OLDSEG:
    a_, _ = find(x3, name, ok=lambda v: len(v) >= 4)
    b_, _ = find(x3, name, ok=lambda v: len(v) >= 4, nth=3)               # net sales 2017, operating income 2017, net sales 2016
    gr.append([name, round(a_[-1] / 1000, 3), pct1(b_[-1], a_[-1])])
s1, _ = find(x3, r"Subtotal at fixed currency")
s2, _ = find(x3, r"Subtotal at fixed currency", nth=3)
assert (s1[-1], s2[-1]) == (14230.0, 13543.5) and abs(sum(g[1] for g in gr) * 1000 - s1[-1]) < 1.1
recast("2018-04-18", b, 2017, {"adj": {2017: 4.68, 2016: 4.37}, "total": {2017: R17, 2016: R16}, "sh": {2017: sh[0], 2016: sh[2]}}, {
    "normalization": NORM["2018-04-18"], "prev_fy_op_margin": round((oi[3] + sp + sc) / R17 * 100, 2),
    "prev_fy_op_margin_note": f"FY17 operating income before special gains and charges on net sales, revised for the new standards ({SID['2018-04-18']})",
    "prev_fy_pretax_margin": round(pt[3] / R17 * 100, 2), "prev_fy_pretax_margin_note": "FY17 income before income taxes on net sales, revised for the new standards",
    "tax_rate": round(tx[3] / pt[3], 4), "prev_fy_sales_growth": pct1(R16, R17), "prev_fy_fc_growth": pct1(s2[-1], s1[-1]), "groups": gr,
    "groups_basis": "2017 net sales by reportable segment at management's 2018 fixed currency rates, revised for the new revenue standard"})

tenk(2018, 2018, OLDSEG, TR, KB, BL, False)
b = tenk(2019, 2019, OLDSEG, TR, KB, BL, False)

# the segments of 2020 (8-K of 2020-04-20): a vintage of its own, no consolidated figure moves
x1 = EX["2020-04-20"][0]
gr = []
for name in R20SEG:
    v, _ = find(x1, name, n=8)
    gr.append([name, round(v[3] / 1000, 3), pct1(v[7], v[3])])
s1, _ = find(x1, r"Subtotal at fixed currency rates", n=8)
t1, _ = find(x1, r"Total reported GAAP net sales", n=8)
assert (s1[3], s1[7], t1[3], t1[7]) == (14952.1, 14438.8, 14906.3, 14668.2) and abs(sum(g[1] for g in gr) * 1000 - s1[3]) < 1.1
K8 = path(EVT["2020-04-20"][0], "8-K__*.rows.txt")
ELIM = quote(K8, "elimination of the Global Energy reportable segment")
b20 = recast("2020-04-20", b, 2019, {"adj": {}, "total": {}, "sh": {}}, {
    "groups": gr, "groups_basis": "2019 net sales by the reportable segments of 2020, at management's 2020 fixed currency rates",
    "prev_fy_fc_growth": pct1(s1[7], s1[3]),
    "energy_note": f"ENERGY_TRANSITION names the reserves and the refining, which it does not own: the 8-K of 2020-04-20 reports the '{ELIM}', with Upstream Energy "
                   f"({round(gr[3][1] / sum(g[1] for g in gr) * 100)}% of 2019 net sales at fixed rates) on its own and the downstream business in Global Industrial, and of "
                   f"climate-change laws the FY2019 10-K says '{CLIMATE}'"})

# 2018 and 2019 from continuing operations (8-K of 2020-07-24): the ChampionX business separated on 2020-06-03
x1, x3, x5 = (XP("2020-07-24", n) for n in (1, 3, 5))
ns, _ = find(x1, r"Net sales", n=6)
oi, _ = find(x1, r"Operating income", n=6)
pt, _ = find(x1, r"Income before income taxes", n=6)
tx, _ = find(x1, r"Provision for income taxes", n=6)
s_, _ = find(x1, r"Special \(gains\) and charges", n=6)
sh, _ = find(x1, r"Diluted", after=r"^Weighted-average common shares outstanding", n=4)
c_, _ = find(x5, r"Special \(gains\) and charges", after=r"^Cost of sales", n=3)
ae, _ = find(x5, r"Non-GAAP adjusted diluted EPS from continuing operations", n=3)
aoi, _ = find(x5, r"Non-GAAP adjusted operating income from continuing operations", n=3)
assert (ns[2], ns[5], ae, c_) == (12562.0, 12222.1, [0.99, 5.12, 4.58], [9.1, 38.5, 4.8]) and round(oi[2] + s_[2] + c_[1], 1) == aoi[1], (ns, oi, s_, c_, aoi)
NOWSEG = ("Global Industrial", "Global Institutional", "Global Healthcare and Life Sciences", "Other")
gr = []
for name in NOWSEG:                               # net sales and operating income of the quarter, then of 2019, then of 2018
    a_, _ = find(x3, name, after=r"Twelve Months Ended December 31, 2019", n=3)
    b_, _ = find(x3, name, after=r"Twelve Months Ended December 31, 2018", n=3)
    gr.append([name, round(a_[2] / 1000, 3), pct1(b_[2], a_[2])])
s1, _ = find(x3, r"Subtotal at fixed currency", after=r"Twelve Months Ended December 31, 2019", n=3)
s2, _ = find(x3, r"Subtotal at fixed currency", after=r"Twelve Months Ended December 31, 2018", n=3)
assert (s1[2], s2[2]) == (12597.4, 12014.7) and abs(sum(g[1] for g in gr) * 1000 - s1[2]) < 1.1
K8 = path(EVT["2020-07-24"][0], "8-K__*.rows.txt")
SPLIT = quote(K8, "On June 3, 2020, Ecolab Inc. (“Ecolab” or “the Company”) completed the previously announced separation of its Upstream Energy business")
SEP = SPLIT.replace("Ecolab Inc. (“Ecolab” or “the Company”) ", "it ")
recast("2020-07-24", b20, 2019, {"adj": {2019: 5.12, 2018: 4.58}, "total": {2019: ns[2], 2018: ns[5]}, "sh": {2019: sh[1], 2018: sh[3]}}, {
    "normalization": NORM["2020-07-24"], "prev_fy_op_margin": round((oi[2] + s_[2] + c_[1]) / ns[2] * 100, 2),
    "prev_fy_op_margin_note": f"FY19 operating income from continuing operations before special gains and charges on net sales ({SID['2020-07-24']})",
    "prev_fy_pretax_margin": round(pt[2] / ns[2] * 100, 2), "prev_fy_pretax_margin_note": "FY19 income before income taxes from continuing operations on net sales",
    "tax_rate": round(tx[2] / pt[2], 4), "tax_note": "FY19 provision for income taxes on income before income taxes, continuing operations",
    "prev_fy_sales_growth": pct1(ns[5], ns[2]), "prev_fy_fc_growth": pct1(s2[2], s1[2]), "fc_growth_note": " (from continuing operations)", "groups": gr,
    "groups_basis": "2019 net sales from continuing operations by reportable segment at management's 2020 fixed currency rates",
    "fcf_label": "FY19 (with the separated business)", "business_line": "Water and hygiene technologies and services for hospitality, foodservice, healthcare and industrial markets",
    "trade": "water and hygiene services", "key_buyers": KB20,
    "why": b20["why"] + "; that 10-K still holds the Upstream Energy business, whose separation in an exchange of shares was completed on June 3, 2020 (8-K of 2020-07-24)",
    "energy_note": "ENERGY_TRANSITION names the reserves and the refining, which it does not own: the 8-K of 2020-07-24 reports the separated Upstream Energy business as "
                   f"discontinued operations, and of climate-change laws the FY2019 10-K says '{CLIMATE}'"})

# 2017-2019 from continuing operations, the 2019 Form 10-K's items recast (8-K of 2020-09-25), and FY2020
v = tenk("2020-09-25", 2019, NEWSEG, TR20, KB20, BL20, True)
quote(DOC["2020-09-25"], "Selected financial data for 2016 and 2015 are not presented on a comparable basis as they have not been recast for discontinued operations.")
v["groups_basis"] = "2019 net sales from continuing operations by reportable segment at management's fixed currency rates"
tenk(2020, 2020, NEWSEG + ("Corporate",), TR20, KB20, BL20, True)
VINT[-1]["groups_basis"] = "2020 net sales from continuing operations by reportable segment at management's fixed currency rates"
seq = [list(v["eps_normalized"].values())[-4:] for v in VINT]
assert seq == [[4.18, 4.37, 4.37, 4.69], [4.18, 4.37, 4.37, 4.68], [4.37, 4.37, 4.68, 5.25], [4.37, 4.68, 5.25, 5.82], [4.37, 4.68, 5.25, 5.82],
               [4.37, 4.68, 4.58, 5.12], [4.37, 4.10, 4.58, 5.12], [4.10, 4.58, 5.12, 4.02]], seq
assert [v["published"] for v in VINT] == sorted(v["published"] for v in VINT)

# ── guides: the fiscal-year EPS range excluding special gains and charges and discrete tax items; sales in words, the next quarter's
# gross margin and SG&A ratio as components: text only. The 2020 range is withdrawn; 2021 has none ──
G = []
GMX = "Adjusted Gross Margin, excluding special gains and charges"
XS = "excluding special gains and charges and discrete tax items"


def guide(fy, key, quotes, lo=None, hi=None, note=XS, sales=None, comp=None, **kw):
    p, sid = EX[key]
    doc = f"{key} release" if key in REL else f"8-K of {key}"
    g = {"fy": fy, "published": PUB[key], "source": sid, "doc": doc, "quote": " ".join(quote(p, s) for s in quotes)}
    if lo:
        g.update(eps_guide=[lo, hi], eps_guide_note=note)
        assert f"{lo:.2f}" in g["quote"] and f"{hi:.2f}" in g["quote"], (doc, fy)
    if sales:
        g["rev_words"] = quote(p, sales)
    for k, s in kw.items():
        g[k] = quote(p, s)
    if comp:
        a, b = f"{GMX} | {comp[1]}", f"SG&A % of Sales | {comp[2]}"
        ls = text(p)[2]                           # the quarter's table is the second of the outlook
        n = [k for k, s in enumerate(ls) if s.startswith(GMX)]
        assert len(n) == 2 and [tidy(x) for x in ls[n[1]:n[1] + 2]] == [a, b], (key, [ls[k:k + 2] for k in n])
        CHECK.setdefault(p, []).extend(ls[n[1]:n[1] + 2])
        g["q_components"] = f"{comp[0]} gross margin and SG&A ratio: '{a}', '{b}'"
    G.append(g)


guide(2017, "2018-01-23", ["Full year 2017 adjusted diluted earnings per share is expected to rise 7% to 8% to the $4.68 to $4.70 range."], 4.68, 4.70)
guide(2018, "2018-01-23", ["Including the expected tax benefit, Ecolab expects 2018 adjusted diluted earnings per share to rise approximately 12% to 16% to the $5.25 to "
      "$5.45 range, excluding special gains and charges and discrete tax items"], 5.25, 5.45)
S18 = "When compared with our 2017 performance, we expect improved acquisition adjusted fixed currency sales growth in all of our segments."
guide(2018, "Q4 2017", ["Ecolab expects full year 2018 adjusted diluted earnings per share in the $5.25 to $5.45 range, rising 12% to 16%."], 5.25, 5.45, sales=S18,
      comp=("Q1 2018", "approx. 46%", "34% to 35%"))
guide(2018, "Q1 2018", ["Ecolab raised its forecast for full year 2018 adjusted diluted earnings per share to the $5.30 to $5.50 range, representing a 13% to 18% increase "
      "over 2017."], 5.30, 5.50, sales=S18, comp=("Q2 2018", "approx. 42%", "approx. 28%"))
guide(2018, "Q2 2018", ["Ecolab continues to expect full year 2018 adjusted diluted earnings per share in the $5.30 to $5.50 range, representing a 13% to 18% increase over "
      "2017."], 5.30, 5.50, sales=S18, comp=("Q3 2018", "approx. 42%", "approx. 26%"))
guide(2018, "Q3 2018", ["Ecolab reduced its full year 2018 adjusted diluted earnings per share forecast to the $5.20 to $5.30 range, representing a 11% to 13% increase over "
      "2017."], 5.20, 5.30, sales=S18, comp=("Q4 2018", "approx. 41%", "approx. 25%"))
guide(2018, "2019-02-04", ["Full year 2018 diluted earnings per share are expected to be $5.01; adjusted diluted earnings per share are expected to rise 12% to $5.25."],
      5.25, 5.25)
guide(2019, "2019-02-04", ["Ecolab expects 2019 adjusted diluted earnings per share to rise 10% to 14% to the $5.80 to $6.00 range, excluding special gains and charges and "
      "discrete tax items."], 5.80, 6.00)
S19 = "When compared with our 2018 performance, we expect continued good acquisition adjusted fixed currency sales growth{}."
NOSPIN = XS + "; the release: '{}'"
guide(2019, "Q4 2018", ["Ecolab expects full year 2019 adjusted diluted earnings per share in the $5.80 to $6.00 range, rising 10% to 14% over 2018."], 5.80, 6.00,
      NOSPIN.format(quote(RP["Q4 2018"], "does not reflect impacts from the planned separation of the Upstream Energy business")), S19.format(" in all of our segments"),
      ("Q1 2019", "approx. 40%", "28% to 29%"))
UPS = NOSPIN.format("continues to include the Upstream Energy business")
R19 = "Ecolab continues to expect full year 2019 adjusted diluted earnings per share in the $5.80 to $6.00 range, rising 10% to 14% over 2018."
for q, more, comp in (("Q1 2019", " in all of our segments", ("Q2 2019", "approx. 42%", "27% to 28%")), ("Q2 2019", "", ("Q3 2019", "42% to 43%", "25% to 26%"))):
    quote(RP[q], "continues to include the Upstream Energy business")
    guide(2019, q, [R19], 5.80, 6.00, UPS, S19.format(more), comp)
quote(RP["Q3 2019"], "continues to include the Upstream Energy business")
guide(2019, "Q3 2019", ["Ecolab narrowed its full year 2019 adjusted diluted earnings per share forecast to the $5.80 to $5.90 range, +10% to +12% over 2018"], 5.80, 5.90, UPS,
      S19.format(""), ("Q4 2019", "approx. 42%", "approx. 25%"))
ls = [tidy(x) for x in text(RP["Q4 2019"])[2]]
n = [k for k, s in enumerate(ls) if s.startswith(GMX)]
guide(2020, "Q4 2019", ["Ecolab expects full year 2020 adjusted diluted earnings per share in the $6.33 to $6.53 range, rising 9% to 12% over 2019."], 6.33, 6.53,
      NOSPIN.format(quote(RP["Q4 2019"], "continues to include the ChampionX business")),
      "We expect good acquisition adjusted fixed currency sales growth in 2020 as improving volume gains and continued pricing benefit sales.",
      ("Q1 2020", *(ls[n[1] + j].split(" | ")[1] for j in (0, 1))))
guide(2020, "2020-03-18", ["as a result of COVID-19 will negatively impact full-year results."],
      withdrawn_quote="it is not yet able to estimate and forecast the extent of the negative impact on its results of operations for the full year")
guide(2020, "Q1 2020", ["do not provide an adequate basis for us to provide either quarterly or annual earnings forecasts, so our forward earnings guidance remains suspended."],
      sales="We expect our second quarter will see the most significant impact from COVID-19 effects", no_guide_quote="our forward earnings guidance remains suspended")
NOB = "do not yet provide an adequate basis for us to provide either quarterly or annual earnings forecasts"
guide(2020, "Q2 2020", [NOB], sales="We expect a gradual sequential improvement from second quarter levels through the second half", no_guide_quote=NOB)
guide(2020, "Q3 2020", [NOB], sales="We expect sequential improvement from third quarter levels", no_guide_quote=NOB)
NOB = "does not yet present an adequate basis for us to provide either quarterly or annual earnings forecasts"
guide(2021, "Q4 2020", [NOB], sales="we believe that our strengthened business will deliver full year 2021 earnings above 2019 results from continuing operations",
      no_guide_quote=NOB)
guide(2021, "Q1 2021", [NOB], sales="continue to look for strong year-on-year growth for the full year 2021 with earnings per share above 2019 earnings per share from continuing "
      "operations excluding the estimated $0.15 per share impact of the Texas freeze", no_guide_quote=NOB)
W21 = "We continue to look for full year 2021 diluted earnings per share to exceed 2019 diluted earnings per share from continuing operations"
guide(2021, "Q2 2021", [W21], sales=W21)
W21 = "We continue to expect the full year 2021 to show a strong earnings increase over 2020"
guide(2021, "Q3 2021", [W21], sales=W21)
for q in ("Q2 2021", "Q3 2021"):                  # no range for the year in either
    assert not re.search(r"\$\d\.\d\d to \$\d\.\d\d", text(RP[q])[0]), q

# no 8-K of the range states a new quarterly rate (every 8-K and exhibit searched), so the 10-Ks give it
for p in glob.glob(os.path.join(SP, "eightk", "*", "*.rows.txt")):
    if "XML__" not in p and "0001558370-20-011283" not in p:
        assert not re.search(r"(?i)(declared|increased?|raised?)[^.]{0,80}(quarterly|annual)[^.]{0,30}dividend", text(p)[0]), p

# Yahoo's series against the FY2017 10-K's price range and, after it, the average prices paid of the 10-Ks' repurchase tables
quote(DOC[2017], "Annual common stock price range | $137.96 to")
quote(DOC[2017], "$117.29 | $98.62 | $97.78")
q_ = chart["indicators"]["quote"][0]
day = [dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat() for t in chart["timestamp"]]


def yahoo(pre):
    ix = [i for i, d in enumerate(day) if d.startswith(pre) and q_["high"][i] is not None]
    return min(q_["low"][i] for i in ix), max(q_["high"][i] for i in ix)


lo, hi = yahoo("2017")
assert abs(hi / 137.96 - 1) < 0.015 and abs(lo / 117.29 - 1) < 0.015, (lo, hi)
for y in (2018, 2019, 2020):
    for mo, mm in (("October", "10"), ("November", "11"), ("December", "12")):
        rw = next(tidy(x) for x in text(DOC[y])[2] if re.match(rf"{mo} 1-3[01], {y}", x.replace(ZW, "")))
        avg = next((num(c) for c in rw.split(" | ")[1:] if re.fullmatch(r"\$?\d{3}\.\d{4}", c)), None)
        lo, hi = yahoo(f"{y}-{mm}")
        assert avg is None or lo <= avg <= hi, (y, mo, avg, lo, hi)
        print(f"  {mo} {y}: average price paid {avg}, Yahoo {lo:.2f}-{hi:.2f}")

# ── assemble, asserting every earlier fact is unchanged ──
f["sources"].update(SOURCES)
f["history_vintages"] += VINT
f["prints"] += PRINTS
f["guides"] += G
f["_doc"] = old["_doc"].replace("for the 2008-2017 retrospective", "for the 2008-2021 retrospective").replace(
    "gen_ecl_2010.py (2010-2013) and gen_ecl_2014.py (2014-2017)", "gen_ecl_2010.py (2010-2013), gen_ecl_2014.py (2014-2017) and gen_ecl_2018.py (2018-2021)")
assert f["_doc"].count("2021") == 2
for k, x in old.items():
    if isinstance(x, list):
        assert f[k][:len(x)] == x, k
    elif isinstance(x, dict):
        assert all(f[k][i] == x[i] for i in x), k
    elif k != "_doc":
        assert f[k] == x, k
out = A.out or os.path.join(REPO, "retro", "facts", "ECL.json")
assert ZW not in json.dumps(f, ensure_ascii=False)
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_ecl_2018.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(SOURCES)} sources, +{len(VINT)} vintages, +{len(PRINTS)} prints, +{len(G)} guides; checklist "
      f"{sum(map(len, CHECK.values()))} strings -> {ck}")
for x in PRINTS:
    print(f"  {x['quarter']} {x['published']} fc {x['fc_pct']:+.1f} sales {x['sales_pct']:+.1f} eps {x['eps_q']:.2f}/{x['eps_q_prior']:.2f} "
          f"({x['eps_pct']:+.1f}) om {x['op_margin']:.2f} ({x['op_margin_bp']:+.0f}bp) gm {x['gross_margin']:.2f} ({x['gross_margin_bp']:+.0f}bp) "
          f"sh {x['diluted_shares_m']}")
for v in VINT:
    print(f"  vintage {v['fy_label']} {v['published']} {v['sources']} eps {list(v['eps_normalized'].values())} rev {list(v['revenue_usd_b'].values())[-4:]} om {v['prev_fy_op_margin']} "
          f"fcg {v['prev_fy_fc_growth']} div {v['dividend_annual']} groups {v['groups']}")
