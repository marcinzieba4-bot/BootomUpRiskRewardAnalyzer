#!/usr/bin/env python3
"""Extend retro/facts/ECL.json with 2022-2026 (filings accepted 2022-01-20 to 2026-10-27), asserting that every earlier fact is unchanged.
Same discipline as gen_ecl_2018.py: each raw figure is read from its own labelled row of a named table (the row text is kept in the fact
and written to the verbatim checklist), every rate, margin and change is computed, and every quote is asserted word for word in its own
filing. Only filings accepted on or before 2026-12-18 are read. The downloads (keep them outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 31462 <dir>
    python3 retro/tools/edgar.py fetch 31462 <dir> --from 2022-01-01 --to 2026-12-18 --forms 8-K 8-K/A 10-K 10-K/A

    python3 -I retro/generators/ecl/gen_ecl_2022.py --filings <dir> --facts-in <2008-2021 sheet> [--out retro/facts/ECL.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_ecl_2022.json

--facts-in is the 2008-2021 sheet gen_ecl_2018.py writes (default: retro/facts/ECL.json, which must then hold 2008-2021 only). What the
batch reads and decides is in retro/README.md, "ECL 2022-2026".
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
START, CUT = "2022-01-01", "2026-12-18"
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
assert all(s["published"] <= "2021-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2021 sheet"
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
REL = {"Q4 2021": "0001558370-22-001159", "Q1 2022": "0001558370-22-005934", "Q2 2022": "0001558370-22-011020", "Q3 2022": "0001558370-22-015728",
       "Q4 2022": "0001558370-23-001231", "Q1 2023": "0001558370-23-007574", "Q2 2023": "0001558370-23-012641", "Q3 2023": "0001558370-23-017063",
       "Q4 2023": "0001558370-24-001019", "Q1 2024": "0001558370-24-006197", "Q2 2024": "0001558370-24-010319", "Q3 2024": "0001558370-24-013805",
       "Q4 2024": "0001558370-25-000782", "Q1 2025": "0001558370-25-005743", "Q2 2025": "0001558370-25-009695", "Q3 2025": "0001104659-25-102859",
       "Q4 2025": "0001104659-26-012358", "Q1 2026": "0001104659-26-049822", "Q2 2026": "0001628280-26-049933", "Q3 2026": "0001628280-26-067418"}
TEN = {2021: "0001558370-22-002059", 2022: "0001558370-23-001969", 2023: "0001558370-24-001581", 2024: "0001558370-25-001263", 2025: "0001104659-26-018357"}
EVT = {"2022-01-20": ("0001558370-22-000335", "Ecolab 8-K of 2022-01-20 (Item 2.02, exhibit 99.1: fourth quarter and full-year 2021 EPS expected)",
                      "the 2021 EPS growth range"),
       "2024-03-15": ("0001558370-24-003421", "Ecolab 8-K of 2024-03-15 (Item 2.02: 2023 and 2022 by the reportable segments of 2024)",
                      "history vintage: Pest Elimination a segment of its own, no consolidated figure changed"),
       "2025-03-28": ("0001558370-25-004009", "Ecolab 8-K of 2025-03-28 (Item 2.02: 2024 and 2023 by the reportable segments of 2025)",
                      "history vintage: Global Water and Global Life Sciences, no consolidated figure changed"),
       "2026-03-20": ("0001104659-26-032446", "Ecolab 8-K of 2026-03-20 (Item 2.02, exhibit 99.1: the agreement to buy CoolIT Systems, the 2026 EPS range)",
                      "the 2026 EPS range")}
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

# ── the prints ──
SI = r"^CONSOLIDATED STATEMENTS? OF INCOME"
SEG = r"^REPORTABLE SEGMENT INFORMATION"
CONT = ["Q4 2021"]                                                     # the last release with the separated ChampionX business in a comparative year
SC = {"Q4 2021": (17.7, 2.6), "Q1 2022": (52.9, 19.6), "Q2 2022": (1.7, 3.7), "Q3 2022": (7.1, 52.9), "Q4 2022": (8.2, 17.7), "Q1 2023": (3.2, 52.9),
      "Q2 2023": (8.1, 1.7), "Q3 2023": (5.9, 7.1), "Q4 2023": (5.3, 8.2), "Q1 2024": (1.6, 3.2), "Q2 2024": (0.7, 8.1), "Q3 2024": (0.9, 5.9),
      "Q4 2024": (2.1, 5.3), "Q1 2025": (4.8, 1.6), "Q2 2025": (2.5, 0.7), "Q3 2025": (0.3, 0.9), "Q4 2025": (0.1, 2.1), "Q1 2026": (11.3, 4.8),
      "Q2 2026": (4.7, 2.5), "Q3 2026": (1.5, 0.3)}                    # special charges in cost of sales
FYSP = {2021: (102.6, 93.9), 2022: (140.5, 69.9), 2023: (111.4, 22.5), 2024: (-188.9, 5.3), 2025: (154.9, 7.7)}   # the year's: the statement's line, cost of sales
PY = " when compared to the prior year."
AQ = "acquisition adjusted fixed currency sales increased "
O = lambda n, a, b: f"Ecolab’s {n} quarter reported sales increased {a}% and organic sales increased {b}%{PY}"
WORDS = {"Q4 2021": f"Ecolab’s fourth quarter reported and fixed currency sales increased 10% and {AQ}9%{PY}",
         "Q1 2022": f"Ecolab’s first quarter reported sales increased 13%, fixed currency sales increased 16% and {AQ}12%{PY}",
         "Q2 2022": f"Ecolab’s second quarter reported sales increased 13%, fixed currency sales increased 17% and {AQ}13%{PY}",
         "Q3 2022": f"Ecolab’s third quarter reported sales increased 10%, fixed currency sales increased 16%, and {AQ}13%{PY}",
         "Q4 2022": f"Ecolab’s fourth quarter reported sales increased 9%, fixed currency sales increased 15%, and {AQ}12%{PY}",
         "Q1 2023": O("first", 9, 13), "Q2 2023": O("second", 8, 9), "Q3 2023": O("third", 8, 7), "Q4 2023": O("fourth", 7, 6),
         "Q1 2024": "Ecolab’s first quarter reported sales and organic sales both increased 5%" + PY, "Q2 2024": O("second", 3, 4),
         "Q3 2024": "Ecolab’s third quarter reported sales increased 1%, including a 2% unfavorable impact from the sale of the global surgical solutions business and a "
                    "1% unfavorable impact from foreign currency exchange. Organic sales increased 4%",
         "Q4 2024": O("fourth", 2, 4),
         "Q1 2025": "Ecolab’s first quarter reported sales decreased 2%, including a 2% unfavorable impact from the sale of the global surgical solutions business and a "
                    "2% unfavorable impact from currency translation. Organic sales increased 3%",
         "Q2 2025": "Ecolab’s second quarter reported sales increased 1%, including a 2% unfavorable impact from the sale of the global surgical solutions business. "
                    "Organic sales increased 3%" + PY,
         "Q3 2025": "Ecolab’s third quarter reported sales increased 4%. Organic sales increased 3%" + PY,
         "Q4 2025": "Ecolab’s fourth quarter reported sales increased 5%. Organic sales increased 3%" + PY,
         "Q1 2026": "Ecolab’s first quarter reported sales increased 10%. Organic sales growth accelerated to 4%" + PY,
         "Q2 2026": "Ecolab’s second quarter reported sales increased 10% and organic sales growth accelerated to 5%.",
         "Q3 2026": "Ecolab’s third quarter reported sales increased 13% and organic sales growth accelerated to 7%."}
half = lambda x: math.floor(abs(x) + 0.5) * (1 if x >= 0 else -1)
AEPS = r"Adjusted diluted earnings per share \(Non-GAAP\)"
SUP = r"^SUPPLEMENTAL DILUTED"
SUPM = r"^SUPPLEMENTAL NON-GAAP RECONCILIATIONS"
MONTH = {"Q4 2021": ("Purolite", 12.0, 7.6), "Q4 2025": ("Ovivo Electronics", 3.7, 3.5)}      # net sales and cost of sales the adjusted figures leave out
AT = {1: 0, 2: 1, 3: 3, 4: 5}                      # a quarter's column: the running total follows each quarter from the second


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
    c_, t11 = find(p, r"Subtotal \(a\)", SI)
    (sp, sp0), (sc, sc0) = two(s_), SC[q]
    assert two(c_) == [sc, sc0], (q, c_)
    rows_ = [t1, t2, t3, t4, t11, t5, t6, t7]
    for j, x in ((0, sp), (1, sp0)):
        assert abs(ns_[j] - cs_[j] - sg_[j] - x - oi_[j]) < 0.21, (q, j)
    st_, t8 = find(p, r"Subtotal at fixed currency rates", SEG)
    ef_, t9 = find(p, r"Currency impact", SEG)
    co_, t10 = find(p, r"Consolidated reported GAAP net sales", SEG)
    rows_ += [t8, t9, t10]
    assert two(co_) == two(ns_), q
    assert abs(st_[0] + ef_[0] - ns_[0]) < 0.11 and abs(st_[1] + ef_[1] - ns_[1]) < 0.11, (q, "the segments add to net sales")
    fc, fc0 = two(st_)
    assert half((fc / fc0 - 1) * 100) == st_[2], (q, (fc / fc0 - 1) * 100, st_[2])
    words = quote(p, WORDS[q])
    v0, u0 = find(p, AEPS, SUP)
    v1, u1 = find(p, AEPS, SUP, nth=2)
    col = AT[qn]
    assert len(v0) == 7 and not any(v1[col + (2 if qn > 1 else 1):]), (q, v0, v1)   # later quarters are blank or $0.00
    eps, eps0 = v1[col], v0[col]
    rows_ += [u0, u1]
    raw = {"rev_m": ns_[0], "rev_prior_m": ns_[1], "cogs_m": cs_[0], "cogs_prior_m": cs_[1], "oi_m": oi_[0], "oi_prior_m": oi_[1],
           "special_m": sp, "special_prior_m": sp0, "special_cogs_m": sc, "special_cogs_prior_m": sc0, "eps_q": eps, "eps_q_prior": eps0,
           "eps_gaap": ep_[0], "eps_gaap_prior": ep_[1], "dil_sh_m": sh_[0], "fc_m": fc, "fc_prior_m": fc0}
    m, m0 = round((oi_[0] + sp + sc) / ns_[0] * 100, 2), round((oi_[1] + sp0 + sc0) / ns_[1] * 100, 2)
    g, g0 = round((ns_[0] - cs_[0] + sc) / ns_[0] * 100, 2), round((ns_[1] - cs_[1] + sc0) / ns_[1] * 100, 2)
    v, t = find(p, r"Non-GAAP adjusted gross margin")                    # each release prints the adjusted gross margin: it agrees with the computed one
    ga = g
    if q in MONTH:                                # the adjusted margin leaves out a business bought in the quarter's last weeks: so does the check
        x, _ = find(p, rf"Impact of {MONTH[q][0]} on net sales", SUPM)
        y, _ = find(p, rf"Impact of {MONTH[q][0]} on cost of sales", SUPM)
        assert (abs(x[0]), abs(y[0])) == MONTH[q][1:], (q, x, y)
        n = ns_[0] - abs(x[0])
        ga = round((n - cs_[0] + sc + abs(y[0])) / n * 100, 2)
    assert abs(v[0] - ga) < 0.056 and abs(v[1] - g0) < 0.056, (q, v, ga, g0)
    pr = {"quarter": q, "fy": fy, "q": qn, "source": sid, "published": PUB[q], "release_time": SOURCES[sid]["filed"], "release": PUB[q],
          "raw": raw, "sales_b": round(ns_[0] / 1000, 4), "sales_pct": pct1(ns_[1], ns_[0]), "fc_pct": pct1(fc0, fc),
          "op_margin": m, "op_margin_bp": round((m - m0) * 100 + 0.0, 1), "gross_margin": g,
          "gross_margin_bp": round((g - g0) * 100 + 0.0, 1), "eps_q": eps, "eps_q_prior": eps0, "eps_pct": pct1(eps0, eps),
          "diluted_shares_m": sh_[0], "rows": rows_, "next_print": f"Q{qn % 4 + 1} {fy + (1 if qn == 4 else 0)} print"}
    tot, tot0 = round(sp + sc, 1), round(sp0 + sc0, 1)
    sgn = lambda x: f"a ${abs(x):.1f}M net {'charge' if x > 0 else 'gain'}" if x else "none"
    extra = ""
    if q in CONT:
        pr["basis"] = "from continuing operations"
        extra = ("; continuing operations in both quarters; Purolite, bought on December 1, 2021, is in net sales and out of the company's adjusted EPS "
                 f"('{quote(p, 'excluding special gains and charges, discrete tax items and the impact of the Purolite transaction, were $1.28')}')")
    if q == "Q4 2025":
        x, tx = find(p, r"Impact of Ovivo Electronics on diluted EPS", SUPM)
        rows_.append(tx)
        extra = f"; Ovivo Electronics, bought in the quarter, is in net sales and out of the company's adjusted EPS (${x[0]:.2f} a share)"
    pr["note"] = (f"special gains and charges {sgn(tot)} (a year ago {sgn(tot0)}); diluted EPS ${ep_[0]:.2f} as reported (${ep_[1]:.2f} a year "
                  f"ago); the release: '{words}'{extra}")
    PRINTS.append(pr)
P = {p["quarter"]: p for p in PRINTS}
assert [P[q]["eps_q"] for q in REL] == [1.28, 0.82, 1.10, 1.30, 1.27, 0.88, 1.24, 1.54, 1.55, 1.34, 1.68, 1.83, 1.81, 1.50, 1.89, 2.07, 2.08, 1.70, 2.09, 2.18]
# each year-ago EPS is the figure the year-ago release printed (no filing of the range revises one)
_prior = {x["quarter"]: x["eps_q"] for x in old["prints"]} | {q: P[q]["eps_q"] for q in REL}
for q in REL:
    assert P[q]["eps_q_prior"] == _prior[f"{q[:3]}{int(q[3:]) - 1}"], (q, P[q]["eps_q_prior"])

# a Q4 print's full-year actuals: they extend the history from the release until the 10-K (the rollover rule)
AE = {2021: 4.69, 2022: 4.49, 2023: 5.21, 2024: 6.65, 2025: 7.53}
for y, e_ in AE.items():
    q = f"Q4 {y}"
    p, c = RP[q], q in CONT
    ns_, _ = find(p, r"Net sales", SI)
    oi_, _ = find(p, r"Operating income", SI)
    pt_, _ = find(p, r"Income before income taxes", SI)
    tx_, _ = find(p, r"Provision for income taxes", SI)
    s_, _ = find(p, r"Special \(gains\) and charges \(\d\)", SI)
    c_, _ = find(p, r"Subtotal \(a\)", SI)
    ep_, _ = (find(p, r"Continuing operations", SI, after=r"^Diluted") if c else find(p, r"Diluted", SI))
    sh_, _ = find(p, r"Diluted", SI, after=r"^Weighted-average common shares outstanding")
    st_, tf = find(p, r"Subtotal at fixed currency rates", SEG, ok=lambda v: v[0] > 9000)
    v, t = find(p, AEPS, SUP, nth=2)
    sp, sc = FYSP[y]
    assert v[6] == e_ and len(v) == 7 and s_[2] == sp and c_[2] == sc, (q, v, s_, c_)
    i = 3                                         # quarter, year-ago quarter, change, year, year-ago year
    P[q]["fy_actual"] = {
        "fy": y, "fy_label": f"FY{y % 100:02d}", "eps_normalized": e_, "revenue_usd_b": round(ns_[i] / 1000, 4), "diluted_shares_m": sh_[i],
        "op_margin": round((oi_[i] + sp + sc) / ns_[i] * 100, 2), "pretax_margin": round(pt_[i] / ns_[i] * 100, 2),
        "pretax_margin_note": f"FY{y % 100:02d} income before income taxes on net sales, as reported ({P[q]['source']})",
        "tax_rate": round(tx_[i] / pt_[i], 4), "tax_note": f"FY{y % 100:02d} provision for income taxes on income before income taxes",
        "sales_growth": pct1(ns_[i + 1], ns_[i]), "fc_growth": pct1(st_[1], st_[0]),
        "normalization_note": f"FY{y % 100:02d} ${e_:.2f}, the {q} release's figure {'from continuing operations ' if c else ''}excluding special gains "
                              f"and charges and discrete tax items (GAAP ${ep_[i]:.2f})",
        "rows": [t, tf]}
P["Q4 2021"]["fy_actual"]["fc_growth_note"] = " (both from continuing operations)"
assert [P[f"Q4 {y}"]["fy_actual"]["sales_growth"] for y in TEN] == [8.0, 11.4, 8.0, 2.7, 2.2], "full-year columns"
# the one-off tests of each year (the AAPL FY2002 rule and its mirror): net special and discrete items per share, GAAP against adjusted
for y, gaap in ((2021, 3.91), (2022, 3.81), (2023, 4.79), (2024, 7.37), (2025, 7.28)):
    assert AE[y] / 2 < gaap < 2 * AE[y], y
    assert f"(GAAP ${gaap:.2f})" in P[f"Q4 {y}"]["fy_actual"]["normalization_note"], y

# ── the history vintages: no five-year table from the FY2021 10-K (Item 6 is reserved): each 10-K gives the three years of its income
# statement and of its adjusted EPS table, and an earlier year keeps the latest filing that reported it ──
RISK = "Our results depend upon the continued vitality of the markets we serve"
COMP = "First, we compete with a small number of large companies selling directly or through distributors on a national or international scale."
TRUST = "A trusted partner for millions of customers, we are a global "
OFFER = "offering water, hygiene and infection prevention solutions and services that protect people and the resources vital to life."
WHO = {2021: "With 2021 sales of $12.7 billion, we are a global leader in water, hygiene and infection prevention solutions and services.",
       2022: TRUST + "sustainability leader " + OFFER, 2023: TRUST + "sustainability leader " + OFFER, 2024: TRUST + "sustainability leader " + OFFER,
       2025: TRUST + "leader in water, hygiene and infection prevention solutions and services that protect people and the resources vital to life."}
CLIMATE = {2021: "We have not determined that any of these laws directly impact Ecolab at the present time", 2022: "These laws may directly impact the Company.",
           2023: "We are or may become subject to many of these laws.", 2024: "We are or may become subject to many of these laws.",
           2025: "We are or may become subject to many of these laws."}
DOWN = {2021: "one of the leading global providers of products and programs for specialty chemical applications to downstream refineries and petrochemical operations",
        2022: "one of the leading global providers of products and programs for specialty chemical applications to downstream refineries and petrochemicals operations"}
WT = "one of the leading global suppliers of products and programs for chemical applications within the industrial water treatment and petroleum refining industries"
DOWN.update({2023: WT, 2024: WT, 2025: WT})
RB = "Mr. Duijser joined RB from Amazon.com, Inc., a global service provider for e-commerce, cloud computing, digital streaming, and artificial intelligence"
CYBER = "breaches in our systems or in the systems of strategic vendors, including cloud providers"
AIR = {2023: "technological developments by our competitors, including in the area of artificial intelligence, will not place certain of our products, technology or "
             "services at a competitive disadvantage in the future",
       2024: "We are increasingly incorporating AI capabilities into the development of technologies and our business operations, and into our products and services.",
       2025: "We are increasingly incorporating AI capabilities into the development of technologies and our business operations, and into our products and services."}
HITECH = {y: "global high technology serving customers including data centers and microelectronics" for y in (2021, 2022, 2023, 2024)}
HITECH[2025] = "global high technology serving customers, including data centers and microelectronics"
DOC = {k: EX[k][0] for k in TEN}
NAME = {k: f"the FY{k} 10-K" for k in TEN}
for k, p in DOC.items():                          # what the 10-Ks do and do not say
    t = text(p)[0].lower()
    for w in ("cyclical", "electronic commerce", "cord-cutting", "decarbon", "paris agreement", "electric vehicle", "electric-vehicle", "crypto", "blockchain",
              "bitcoin", "digital currenc", "generative", "glp-1", "obesity", "semaglutide", "weight loss", "weight-loss"):
        assert w not in t, (k, w)
    n = {w: t.count(w) for w in ("cloud", "amazon", "e-commerce", "streaming", "artificial intelligence")}
    want = {2021: (1, 1, 1, 1, 1), 2022: (1, 1, 1, 1, 1), 2023: (1, 0, 0, 0, 1), 2024: (1, 0, 0, 0, 2), 2025: (1, 0, 0, 0, 3)}[k]
    assert tuple(n.values()) == want, (k, n)
    quote(p, RB if k in (2021, 2022) else CYBER)
    quote(p, HITECH[k])
    assert "Item 6. [Reserved]" in text(p)[0], k
DIVQ = {2021: ([0.48, 0.48, 0.48, 0.51, 1.95], "We increased our quarterly cash dividend 6% in December 2021"),
        2022: ([0.51, 0.51, 0.51, 0.53, 2.06], "In December 2022 we increased our quarterly cash dividend by 4% to $0.53 per share"),
        2023: ([0.53, 0.53, 0.53, 0.57, 2.16], "In December 2023 we increased our quarterly cash dividend by 8% to $0.57 per share"),
        2024: ([0.57, 0.57, 0.57, 0.65, 2.36], "In December 2024 we increased our quarterly cash dividend by 14% to $0.65 per share"),
        2025: ([0.65, 0.65, 0.65, 0.73, 2.68], "In December 2025 we increased our quarterly cash dividend by 12% to $0.73 per share")}
BUY = {2021: "5,850,187", 2022: "12,917,097", 2023: "12,917,097", 2024: "8,781,585", 2025: "5,896,821"}
ISTMT = r"(?i)^CONSOLIDATED STATEMENTS? OF INCOME$"
SEG20 = ("Global Industrial", "Global Institutional & Specialty", "Global Healthcare & Life Sciences", "Other", "Corporate")
SEG24 = ("Global Industrial", "Global Institutional & Specialty", "Global Healthcare & Life Sciences", "Global Pest Elimination", "Corporate")
SEG25 = ("Global Water", "Global Institutional & Specialty", "Global Life Sciences", "Global Pest Elimination")


def three(last):
    """The three years of net sales and diluted shares of the statement of income, and of the adjusted EPS table."""
    p = DOC[last]
    ys = [last, last - 1, last - 2]
    ns, _ = find(p, r"Net sales", ISTMT, n=3)
    sh, _ = find(p, r"Diluted", ISTMT, after=r"^Weighted-average common shares outstanding", n=3)
    ae, _ = find(p, r"Non-GAAP adjusted diluted EPS( from continuing operations)?", n=5)
    return {"total": dict(zip(ys, ns)), "sh": dict(zip(ys, sh)), "adj": dict(zip(ys, ae))}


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


def segs(p, names, n, i, j, sub=r"Subtotal at fixed currency( rates)?"):
    """Each segment's net sales at fixed rates in columns i and j, checked against the subtotal row; a segment gone from the latest year is left out."""
    gr, tot = [], [0, 0]
    for name in names:
        v, _ = find(p, re.escape(name), n=n)
        if v[i]:
            gr.append([name, round(v[i] / 1000, 3), pct1(v[j], v[i]) if v[j] else None])
        tot[0] += v[i]
        tot[1] += v[j]
    s, _ = find(p, sub, n=n)
    assert abs(tot[0] - s[i]) < 0.21 and abs(tot[1] - s[j]) < 0.21, (os.path.basename(p), tot, s)
    return gr, pct1(s[j], s[i])


prev = old["history_vintages"][-1]
VINT = []
OLDER = "each earlier year as the latest 10-K that reported it prints it"
EXC = "excluding special gains and charges and discrete tax items, and for FY21 the month of Purolite"
SEAM = "include the separated ChampionX business, a seam"
BL, TR, KB = prev["business_line"], prev["trade"], prev["key_buyers"]
assert TR == "water, hygiene and infection prevention services" and KB == "Restaurants, hotels, hospitals, food\n  plants and paper mills"


def tenk(last, names):
    global prev
    p, sid, day, d = DOC[last], SID[last], PUB[last], NAME[last]
    new = three(last)
    v = carry(prev, last, new, sid, day)
    fy, cont = f"FY{last % 100:02d}", last == 2021
    ns_, _ = find(p, r"Net sales", ISTMT, n=3)
    oi_, _ = find(p, r"Operating income", ISTMT, n=3)
    s_, _ = find(p, r"Special \(gains\) and charges", ISTMT, n=3)
    pt_, _ = find(p, r"Income before income taxes", ISTMT, n=3)
    tx_, _ = find(p, r"Provision for income taxes", ISTMT, n=3)
    ep_, _ = (find(p, r"Continuing operations", ISTMT, after=r"^Diluted", n=3) if cont else find(p, r"Diluted", ISTMT, n=3))
    ocf, _ = find(p, r"Cash provided by operating activities" + (" - continuing operations" if cont else ""), n=3)
    cap, _ = find(p, r"Capital expenditures", n=3)
    sp, sc = FYSP[last]
    fa = P[f"Q4 {last}"]["fy_actual"]
    assert s_[0] == sp and new["adj"][last] == fa["eps_normalized"] and ns_[0] == round(fa["revenue_usd_b"] * 1000, 1), (last, s_, ns_)
    dv, dq = DIVQ[last]
    x, drow = find(p, str(last), n=5, ok=lambda v: v[0] < 1)
    assert x == dv, (last, x)
    gr, fcg = segs(p, names, 5, 0, 1)
    wh, rk, cp = quote(p, WHO[last]), quote(p, RISK), quote(p, COMP)
    seam = last - 9 <= 2016
    exc = EXC
    exc += " and for FY25 the weeks of Ovivo Electronics" if last == 2025 else ""
    v.update({
        "published": day, "company": "Ecolab Inc.", "exchange": "NYSE", "business_line": BL,
        "normalization": f"diluted EPS as adjusted by the company, the non-GAAP table of {d} ({last - 2}-{last}), 2017 on from continuing operations"
                         + (f"; {last - 9}{'-2016' if last < 2025 else ''} {SEAM if last < 2025 else SEAM.replace('include', 'includes')}" if seam else "")
                         + f"; {OLDER}: {exc}; GAAP {fy} ${ep_[0]:.2f}"
                         + (" from continuing operations" if cont else ""),
        "fy_label": fy, "prev_fy_op_margin": round((oi_[0] + sp + sc) / ns_[0] * 100, 2),
        "prev_fy_op_margin_note": f"{fy} operating income before special gains and charges on net sales ({sid})",
        "prev_fy_pretax_margin": round(pt_[0] / ns_[0] * 100, 2),
        "prev_fy_pretax_margin_note": f"{fy} income before income taxes on net sales, as reported", "tax_rate": round(tx_[0] / pt_[0], 4),
        "tax_note": f"{fy} provision for income taxes on income before income taxes", "prev_fy_sales_growth": pct1(ns_[1], ns_[0]), "prev_fy_fc_growth": fcg,
        "dividend_annual": round(dv[3] * 4, 2),
        "dividend_note": f"${dv[3]:.2f} a quarter, the rate declared for the fourth quarter of {last}: '{quote(p, dq)}' ({sid})",
        "dividend_row": drow, "groups": gr, "groups_basis": f"{last} net sales by reportable segment at management's fixed currency rates",
        "why": f"'{wh}' A risk factor: '{rk}'; on competition: '{cp}' {d[0].upper() + d[1:]} does not contain the word cyclical",
        "ocf_b": round(ocf[0] / 1000, 4), "capex_b": round(-cap[0] / 1000, 4), "fcf_b": round((ocf[0] + cap[0]) / 1000, 4), "fcf_label": fy,
        "cash_return_text": quote(p, f"As of December 31, {last}, {BUY[last]} shares remained to be repurchased under the Company’s repurchase authorization"),
        "pe_window_start": None, "trade": TR, "key_buyers": KB,
        "cloud_note": f"{d} has the word cloud only in " + ("an officer's biography" if last <= 2022 else f"a cybersecurity risk factor ('{CYBER}')"),
        "retail_note": f"ECOMMERCE: retail is one of the sectors whose hygiene it serves, and {d} names " +
                       (f"Amazon and e-commerce only in an officer's biography ('{RB.split(', a global')[0]}')" if last <= 2022 else "neither e-commerce nor Amazon"),
        "energy_note": f"ENERGY_TRANSITION names the reserves and the refining, which it does not own: it is '{quote(p, DOWN[last])}', and of climate-change laws {d} "
                       f"says '{quote(p, CLIMATE[last])}'",
        "ev_note": f"EV: {d} does not mention electric vehicles, and it sells treatment chemicals to refineries, not fuel or vehicle parts",
        "crypto_note": f"CRYPTO: it processes no payments, and {d} names no cryptocurrency or blockchain",
        "ai_note": f"GENAI names software seats, IT services, information and education, which it does not sell: it sells mainly chemicals, equipment and service visits, "
                   f"its '{quote(p, HITECH[last])}' cools and purifies the water of those who run or build computers, and {d} " +
                   ("has artificial intelligence only in an officer's biography" if last <= 2022 else f"says of artificial intelligence '{quote(p, AIR[last])}'"),
        "glp1_note": f"GLP1 names snacks, beverages and medical devices, which it does not sell: it cleans and treats water for food and beverage plants and restaurants, and {d} "
                     "mentions neither obesity nor GLP-1 drugs"})
    if cont:
        v["fc_growth_note"] = " (from continuing operations)"
    VINT.append(v)
    prev = v
    return v


def recast(key, names, year, tail):
    """An 8-K that regroups the segments of the vintage in force: no consolidated figure moves."""
    global prev
    p, b = EX[key][0], prev
    v = dict(b)
    v.update(carry(b, year, {"adj": {}, "total": {}, "sh": {}}, SID[key], PUB[key]))
    v["sources"] = [SID[key]] + [s for s in b["sources"] if s != SID[key]]
    gr, fcg = segs(p, names, 8, 3, 7)
    t, _ = find(p, r"Total reported GAAP net sales", n=8)
    assert t[3] == round(b["revenue_usd_b"][str(year)] * 1000, 1), (key, t)
    v.update({"published": PUB[key], "groups": gr, "prev_fy_fc_growth": fcg,
              "groups_basis": f"{year} net sales by the reportable segments of {year + 1}, at management's {year + 1} fixed currency rates"})
    quote(path(EVT[key][0], "8-K__*.rows.txt"), tail)
    VINT.append(v)
    prev = v
    return v


tenk(2021, SEG20)
tenk(2022, SEG20)
tenk(2023, SEG20)
recast("2024-03-15", SEG24, 2023, "is now reported as the stand-alone Global Pest Elimination reportable segment")
tenk(2024, SEG24)
recast("2025-03-28", SEG25 + ("Corporate",), 2024, "Global Life Sciences was elevated to a standalone reportable segment.")
tenk(2025, SEG25)
seq = [list(v["eps_normalized"].values())[-5:] for v in VINT]
assert seq == [[4.10, 4.58, 5.12, 4.02, 4.69], [4.58, 5.12, 4.02, 4.69, 4.49], [5.12, 4.02, 4.69, 4.49, 5.21], [5.12, 4.02, 4.69, 4.49, 5.21],
               [4.02, 4.69, 4.49, 5.21, 6.65], [4.02, 4.69, 4.49, 5.21, 6.65], [4.69, 4.49, 5.21, 6.65, 7.53]], seq
assert [v["published"] for v in VINT] == sorted(v["published"] for v in VINT)
# the other yearly tables at new fixed rates (8-Ks of 2022-03-30, 2023-04-05 and 2026-03-27) keep the segment lines and the consolidated net sales: no vintage
for acc, names, tot in (("0001558370-22-004741", SEG20, 12733.1), ("0001558370-23-005492", SEG20, 14187.8), ("0001104659-26-035705", SEG25, 16081.2)):
    x = path(acc, "EX-99.1__*.rows.txt")
    segs(x, names, 8, 3, 7)
    assert find(x, r"Total reported GAAP net sales", n=8)[0][3] == tot, acc

# ── guides: the fiscal-year EPS range excluding special gains and charges and discrete tax items; from the Q4 2025 release organic sales and
# the operating margin in numbers. A quarter's EPS range is text only, as are growth words ("low-teens", "modest gains") ──
G = []
XS = "excluding special gains and charges and discrete tax items"


def guide(fy, key, quotes, lo=None, hi=None, note=XS, sales=None, qeps=None, **kw):
    p, sid = EX[key]
    doc = f"{key} release" if key in REL else f"8-K of {key}"
    g = {"fy": fy, "published": PUB[key], "source": sid, "doc": doc, "quote": " ".join(quote(p, s) for s in quotes)}
    if lo:
        g.update(eps_guide=[lo, hi], eps_guide_note=note)
        if "eps_growth_pct" not in kw:
            assert f"{lo:.2f}" in g["quote"] and f"{hi:.2f}" in g["quote"], (doc, fy)
    if sales:
        g["rev_words"] = quote(p, sales)
    if qeps:                                      # the next quarter's EPS range: text only
        s = quote(p, f"adjusted diluted earnings per share in the ${qeps[1]:.2f} to ${qeps[2]:.2f} range")
        g["q_eps"] = f"{qeps[0]} EPS: '{s}'"
    for k, s in kw.items():
        g[k] = quote(p, s) if k.endswith("_quote") else s
    G.append(g)


# 2021: a growth range on the year before's published EPS (the PG rule): 16% to 17% on $4.02
W21 = "For the full year 2021, this would yield 16% to 17% adjusted diluted earnings per share growth"
b20 = old["history_vintages"][-1]["eps_normalized"]["2020"]
assert b20 == 4.02
guide(2021, "2022-01-20", [W21], round(b20 * 1.16, 2), round(b20 * 1.17, 2),
      "excluding special gains and charges, discrete tax items and Purolite: the growth of 16% to 17% it expects, on 2020's $4.02", eps_growth_pct=[16, 17])
assert G[-1]["eps_guide"] == [4.66, 4.7]
LT = "deliver continued strong sales gains with adjusted diluted earnings per share growth reaching low-teens levels"
guide(2022, "Q4 2021", [LT], sales=LT)
LT = "deliver low-teens growth in adjusted diluted earnings per share for the full year 2022"
guide(2022, "Q1 2022", [LT], sales=LT)
LT = "we expect the fourth quarter to show accelerating earnings growth, resulting in modest gains in full year 2022 adjusted earnings per share"
guide(2022, "Q2 2022", [LT], sales=LT)
LT = "resulting in fourth quarter adjusted diluted earnings per share approaching last year’s $1.28"
guide(2022, "Q3 2022", [LT], sales=LT)
S23 = "deliver quarterly adjusted earnings per share growth that accelerates towards our low double-digit historical performance"
guide(2023, "Q4 2022", [S23], sales="The Company expects double-digit growth in adjusted operating income, driven by continued robust sales growth",
      qeps=("Q1 2023", 0.82, 0.90))
guide(2023, "Q1 2023", [S23], sales="The Company expects double-digit growth in organic operating income, driven by continued robust sales growth",
      qeps=("Q2 2023", 1.15, 1.25))
S23 = "deliver mid-teens growth in adjusted diluted earnings per share in the second half of 2023"
guide(2023, "Q2 2023", [S23], sales="The Company expects robust sales and earnings growth driven by continued pricing and new business gains", qeps=("Q3 2023", 1.45, 1.55))
S23 = "the company expects to deliver continued pricing, volume growth, year-over-year gross margin expansion of 250 to 300 basis points"
guide(2023, "Q3 2023", [S23], sales=S23, qeps=("Q4 2023", 1.48, 1.58))
F = "Ecolab {} full year {} adjusted diluted earnings per share {} the ${:.2f} {} ${:.2f} range"
Y = lambda verb, y, lo, hi, mid="in", to="to": [F.format(verb, y, mid, lo, to, hi)]
guide(2024, "Q4 2023", Y("expects", 2024, 6.10, 6.50), 6.10, 6.50, sales="Ecolab expects sales growth, driven by new business gains and continued value-based pricing",
      qeps=("Q1 2024", 1.27, 1.37))
guide(2024, "Q1 2024", Y("expects", 2024, 6.40, 6.70, to="-"), 6.40, 6.70, qeps=("Q2 2024", 1.62, 1.72))
SURG = "this range includes an unfavorable {} from the sale of {} global surgical solutions business"
guide(2024, "Q2 2024", Y("expects", 2024, 6.50, 6.70, "to improve further to"), 6.50, 6.70,
      XS + "; the release: '" + quote(RP["Q2 2024"], SURG.format("impact in the second half of 2024", "Ecolab’s")) + "'",
      "Ecolab expects continued solid sales growth, driven by value pricing and new business gains.", ("Q3 2024", 1.75, 1.85))
guide(2024, "Q3 2024", Y("expects", 2024, 6.60, 6.70, "to improve further to"), 6.60, 6.70,
      XS + "; the release: '" + quote(RP["Q3 2024"], SURG.format("$0.08 per share impact in the second half of 2024", "the")) + "'",
      "Ecolab expects continued solid sales growth, driven by value pricing and new business gains.", ("Q4 2024", 1.75, 1.85))
guide(2025, "Q4 2024", Y("expects", 2025, 7.42, 7.62, "to improve further to"), 7.42, 7.62,
      sales="currency translation is expected to have an approximate 3% unfavorable impact on Ecolab’s 2025 reported sales growth", qeps=("Q1 2025", 1.47, 1.53))
S25 = "Ecolab expects to outperform its end markets by converting strong new business wins"
for q, x in (("Q1 2025", ("Q2 2025", 1.84, 1.94)), ("Q2 2025", ("Q3 2025", 2.02, 2.12))):
    guide(2025, q, Y("continues to expect", 2025, 7.42, 7.62), 7.42, 7.62, sales=S25, qeps=x)
guide(2025, "Q3 2025", ["Ecolab is sharpening its 2025 adjusted EPS range to between $7.48 and $7.58"], 7.48, 7.58,
      sales="The company remains focused on outperforming its end markets by delivering best-in-class value to customers", qeps=("Q4 2025", 2.02, 2.12))
S26 = "Ecolab expects reported sales to increase 7% to 9% and organic sales to increase 3% to 4% in 2026"
guide(2026, "Q4 2025", Y("expects", 2026, 8.43, 8.63, "to improve further to"), 8.43, 8.63, sales=S26, qeps=("Q1 2026", 1.67, 1.73),
      fy_organic=[3.0, 4.0], fy_organic_quote=S26, fy_reported=[7.0, 9.0], fy_reported_quote=S26,
      margin_step_bp=[100.0, 150.0], margin_quote="along with 100 to 150 basis points of operating income margin expansion")
NOCOOL = "For the full-year 2026, excluding the impact of CoolIT, Ecolab continues to expect adjusted diluted earnings per share in the $8.43 to $8.63 range"
guide(2026, "2026-03-20", [NOCOOL], 8.43, 8.63, XS + " and the purchase of CoolIT Systems it announces")
S26 = "Organic sales growth is expected to accelerate to the 6% to 7% range in the second half of the year"
X26 = "Ecolab expects 2026 reported sales to increase 9% to 11%."
quote(RP["Q1 2026"], "In total, Ecolab continues to expect full year 2026 adjusted diluted earnings per share in the $8.43 to")
guide(2026, "Q1 2026", ["8.43 to 7 $8.63 range, rising 12% to 15%"], 8.43, 8.63,
      XS + "; the release: '" + quote(RP["Q1 2026"], "This outlook excludes the impact of the recently announced acquisition of CoolIT Systems") + "'", S26,
      ("Q2 2026", 2.02, 2.12), fy_reported=[9.0, 11.0], fy_reported_quote=X26, margin_pct=[19.0, 19.0],
      margin_quote="The company anticipates adjusted operating income margin to expand to approximately 19% in 2026")
H26 = "Ecolab is raising its expectations for full year 2026 adjusted diluted earnings per share to the $8.05 to $8.25 range"
guide(2026, "Q2 2026", [H26], 8.05, 8.25,
      XS + "; the release: '" + quote(RP["Q2 2026"], "a short-term impact from non-cash amortization and financing costs of the CoolIT acquisition") + "'",
      "Ecolab expects reported sales in the second half of 2026 to increase 12% to 14%.", ("Q3 2026", 2.13, 2.23),
      q_organic=[6.0, 7.0], q_organic_quote=S26, q_organic_period="H2 2026")
S26 = "Organic sales growth in the fourth quarter of 2026 is expected to remain strong in the 6% to 7% range."
guide(2026, "Q3 2026", ["Ecolab expects full year 2026 adjusted diluted earnings per share to be in the $8.10 to $8.20 range"], 8.10, 8.20,
      XS + "; the release: '" + quote(RP["Q3 2026"], "an approximate 6 percentage point short-term headwind to adjusted earnings per share growth from CoolIT "
                                                    "acquisition-related amortization and financing costs") + "'",
      "Ecolab expects reported sales in the fourth quarter of 2026 to increase 12% to 14%.", ("Q4 2026", 2.13, 2.23),
      q_organic=[6.0, 7.0], q_organic_quote=S26, q_organic_period="Q4 2026")
# no release of 2022 or 2023 gives a range for the year
for q in list(REL)[:8]:
    assert not re.search(r"(?i)full[ -]year 202[23][^.]{0,120}\$\d\.\d\d (to|-) \$\d\.\d\d", text(RP[q])[0]), q

# no 8-K of the range states a new quarterly rate (every 8-K and exhibit searched), so the 10-Ks give it
for p in glob.glob(os.path.join(SP, "eightk", "*", "*.rows.txt")):
    if "XML__" not in p:
        assert not re.search(r"(?i)(declared|increased?|raised?)[^.]{0,80}(quarterly|annual)[^.]{0,30}dividend", text(p)[0]), p

# Yahoo's series against the average prices paid of the 10-Ks' fourth-quarter repurchase tables (no table prints a year's range)
q_ = chart["indicators"]["quote"][0]
day = [dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat() for t in chart["timestamp"]]


def yahoo(pre):
    ix = [i for i, d in enumerate(day) if d.startswith(pre) and q_["high"][i] is not None]
    return min(q_["low"][i] for i in ix), max(q_["high"][i] for i in ix)


for y in TEN:
    for mo, mm in (("October", "10"), ("November", "11"), ("December", "12")):
        rw = next((tidy(x) for x in text(DOC[y])[2] if re.match(rf"{mo} 1-3[01], {y}", x.replace(ZW, ""))), None)
        avg = rw and next((num(c) for c in rw.split(" | ")[1:] if re.fullmatch(r"\$?\d{3}\.\d{2,4}", c)), None)
        lo, hi = yahoo(f"{y}-{mm}")
        assert avg is None or lo * 0.999 <= avg <= hi * 1.001, (y, mo, avg, lo, hi)
        print(f"  {mo} {y}: average price paid {avg}, Yahoo {lo:.2f}-{hi:.2f}")

# ── assemble, asserting every earlier fact is unchanged ──
f["sources"].update(SOURCES)
f["history_vintages"] += VINT
f["prints"] += PRINTS
f["guides"] += G
f["_doc"] = old["_doc"].replace("for the 2008-2021 retrospective", "for the 2008-2026 retrospective").replace(
    "gen_ecl_2014.py (2014-2017) and gen_ecl_2018.py (2018-2021)", "gen_ecl_2014.py (2014-2017), gen_ecl_2018.py (2018-2021) and gen_ecl_2022.py (2022-2026)")
assert f["_doc"].count("2026") == 2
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
ck = A.checklist or os.path.join(SP, "checklist_ecl_2022.json")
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
