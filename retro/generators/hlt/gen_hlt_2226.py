#!/usr/bin/env python3
"""Extend retro/facts/HLT.json (Hilton Worldwide Holdings Inc., CIK 1585689, NYSE then Nasdaq: HLT) with 2022-2026 from the company's own filings.

The 2013-2021 sheet (gen_hlt.py, gen_hlt_1821.py) is the base: every earlier fact is asserted unchanged, and this script only appends
(retro/README.md, "HLT 2022-2026"). As before, each figure is read from its own row by label, every rate, margin and one-off test is computed
here, never typed, and every quoted sentence is asserted in its own filing. Only filings accepted by 2026-12-18 are read: the twenty earnings
releases of Q4 2021 to Q3 2026 (statement, system-wide statistics, Adjusted EBITDA margin table, reconciliation of special items, outlook), the
FY2021-FY2025 10-Ks (statements, earnings per share and segment notes, cash flow, the durability and theme words), the 8-K of 2026-10-20 on the
listing, and every other 8-K by item and opening text. Run:

    python3 retro/tools/edgar.py index 1585689 <dir>
    python3 retro/tools/edgar.py fetch 1585689 <dir> --from 2022-01-01 --to 2026-12-18 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
    python3 -I retro/generators/hlt/gen_hlt_2226.py --filings <dir>            # appends to retro/facts/HLT.json
    python3 -I retro/generators/hlt/gen_hlt_2226.py --filings <dir> --check    # compares with the committed sheet instead
    python3 -I retro/tools/verbatim.py <dir>/checklist_hlt_2226.json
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
_ap.add_argument("--filings", required=True, help="folder edgar.py wrote (allrows.json, tenk/, tenq/, eightk/); outside the repo")
_ap.add_argument("--check", action="store_true", help="compare with the committed sheet instead of writing it")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

OUT = os.path.join(REPO, "retro", "facts", "HLT.json")
START, CUT = "2022-01-01", "2026-12-18"
ET = ZoneInfo("America/New_York")
CIK = 1585689
LISTS = ("history_vintages", "restatements", "prints", "guide_words", "guides", "dividends", "buyback_programs", "events", "splits", "distributions",
         "company_names", "theme_reads", "deals")
with open(OUT, encoding="utf-8") as fh:
    COMMITTED = json.load(fh)


def base_of(f):
    """The 2013-2021 part of a sheet: every fact published before 2022."""
    b = copy.deepcopy(f)
    b["sources"] = {k: v for k, v in b["sources"].items() if v["published"] < START}
    for k in LISTS:
        b[k] = [x for x in b[k] if x["published"] < START]
    b.pop("adds_nothing_2226", None)
    b.pop("listings", None)
    return b


BASE = base_of(COMMITTED)
if not A.check:
    assert BASE == COMMITTED, "the committed sheet already holds 2022-2026: run with --check, or start from the 2013-2021 sheet"
assert len(BASE["sources"]) == 50 and len(BASE["prints"]) == 32 and len(BASE["history_vintages"]) == 11 and BASE["prints"][-1]["quarter"] == "Q3 2021"
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("^GSPC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK, TEXT = {}, {}


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def path(acc, pattern):
    hits = [p for sub in ("tenk", "eightk", "tenq") for p in glob.glob(os.path.join(SP, sub, acc, pattern))]
    assert len(hits) == 1, (acc, pattern, hits)
    return hits[0]


def lines(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            TEXT[p] = [norm(x) for x in fh.read().split("\n")]
    return TEXT[p]


def quote(p, s):
    assert norm(s) in norm(" ".join(lines(p))), (p, s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def num(c):
    c = c.strip().replace(",", "").replace("$", "").replace(" ", "")
    if c in ("--", "—", "-", "―", "–"):
        return 0.0
    neg = c.startswith("(") and c.endswith(")")
    return -float(c.strip("()")) if neg else float(c.strip("()"))


def cells(x):
    """The numeric cells of a row, the label and the percentages left out."""
    out = []
    for c in x.split("|")[1:]:
        c = c.strip()
        if not c or c.endswith("%"):
            continue
        try:
            out.append(num(c))
        except ValueError:
            continue
    return out


def at(p, start_re, nth=0, lo=0):
    """The index of the nth line from lo on that matches the pattern at its start."""
    hits = [i for i, x in enumerate(lines(p)) if i >= lo and re.match(start_re, x)]
    assert hits, (p, start_re, lo)
    return hits[nth]


def take(p, i, n):
    """The numeric cells of line i (at least n), the line kept in the checklist."""
    CHECK.setdefault(p, []).append(lines(p)[i])
    v = cells(lines(p)[i])
    assert len(v) >= n, (p, lines(p)[i])
    return v


def published(acc):
    """The acceptance-time rule: accepted at or after 16:00 ET, the next trading day; otherwise that day."""
    r = FILINGS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if t.hour >= 16 or day not in TDAYS:
        day = next(d for d in TDAYS if d > day)
    assert START <= r[0] <= CUT, acc
    when = "after the close" if t.hour >= 16 else ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session")
    return day, f"{t:%Y-%m-%d %H:%M} ET ({when})"


pct = lambda a, b: round(round((b / a - 1) * 100, 2), 1)
usd = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"

# ── the filings ──────────────────────────────────────────────────────────────
KACC = {2021: "0001585689-22-000013", 2022: "0001585689-23-000036", 2023: "0001585689-24-000027", 2024: "0001585689-25-000008", 2025: "0001585689-26-000007"}
NASDAQ = "0001585689-26-000045"
RELS = [("Q4 2021", 2021, 4, "0001585689-22-000009"), ("Q1 2022", 2022, 1, "0001585689-22-000079"), ("Q2 2022", 2022, 2, "0001585689-22-000136"),
        ("Q3 2022", 2022, 3, "0001585689-22-000160"), ("Q4 2022", 2022, 4, "0001585689-23-000032"), ("Q1 2023", 2023, 1, "0001585689-23-000098"),
        ("Q2 2023", 2023, 2, "0001585689-23-000152"), ("Q3 2023", 2023, 3, "0001585689-23-000191"), ("Q4 2023", 2023, 4, "0001585689-24-000023"),
        ("Q1 2024", 2024, 1, "0001585689-24-000099"), ("Q2 2024", 2024, 2, "0001585689-24-000160"), ("Q3 2024", 2024, 3, "0001585689-24-000189"),
        ("Q4 2024", 2024, 4, "0001585689-25-000006"), ("Q1 2025", 2025, 1, "0001585689-25-000086"), ("Q2 2025", 2025, 2, "0001585689-25-000144"),
        ("Q3 2025", 2025, 3, "0001585689-25-000158"), ("Q4 2025", 2025, 4, "0001585689-26-000005"), ("Q1 2026", 2026, 1, "0001585689-26-000031"),
        ("Q2 2026", 2026, 2, "0001585689-26-000042"), ("Q3 2026", 2026, 3, "0001585689-26-000049")]
R = {q: acc for q, _, _, acc in RELS}
EXH, K = "EX-99.1__*", "10-K__*"
ORDER = []
for _q, _fy, _qn, _acc in RELS:
    if _q == "Q3 2026":
        ORDER.append((NASDAQ, "8-K__*", "Hilton 8-K of 2026-10-20: the listing to move from the NYSE to Nasdaq"))
    ORDER.append((_acc, EXH, None))
    if _qn == 4:
        ORDER.append((KACC[_fy], K, f"Hilton FY{_fy} 10-K"))
NEW_SOURCES, SID, P, DAY = {}, {}, {}, {}
for n, (acc, pattern, title) in enumerate(ORDER, 51):
    p = path(acc, pattern + ".rows.txt")
    day, filed = published(acc)
    name = os.path.basename(p).split("__")[1].replace(".rows.txt", "")
    title = title or f"Hilton {next(q for q in R if R[q] == acc)} earnings release (8-K, exhibit 99.1)"
    NEW_SOURCES[f"HLT{n}"] = {"published": day, "filed": filed, "title": title,
                              "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{name}.htm"}
    SID[acc], P[acc], DAY[acc] = f"HLT{n}", p, day
assert [s["published"] for s in NEW_SOURCES.values()] == sorted(s["published"] for s in NEW_SOURCES.values())
KS = {y: (acc, P[acc]) for y, acc in KACC.items()}

# ── the releases ─────────────────────────────────────────────────────────────
STATEMENT = r"(CONDENSED )?CONSOLIDATED STATEMENTS OF OPERATIONS( AND)?$"
SPECIAL = r"NET INCOME.*ADJUSTED FOR SPECIAL ITEMS( AND)?$"


def release(p, q):
    """One quarter with the year-ago quarter the release sets beside it (the first two cells of a row)."""
    s = at(p, STATEMENT)
    raw = {}
    raw["rev_m"], raw["rev_prior_m"] = take(p, at(p, r"Total revenues \|", 0, s), 2)[:2]
    parts = [take(p, at(p, rx, 0, s), 2) for rx in (r"Franchise and licensing fees \|", r"Base and other management fees \|", r"Incentive management fees \|", r"Other revenues \|")]
    raw["fees_m"], raw["fees_prior_m"] = (sum(v[k] for v in parts) for k in (0, 1))
    raw["mf_fees_m"], raw["mf_fees_prior_m"] = (sum(v[k] for v in parts[:3]) for k in (0, 1))
    t = at(p, r"System-wide \|")
    head = " ".join(lines(p)[at(p, r"COMPARABLE.*HOTEL OPERATING STATISTICS$"):t])
    assert "Three Months Ended" in head and "Year Ended" not in head and "Six Months" not in head and "Nine Months" not in head, (q, head[:200])
    v = [num(re.sub(r"\)%$", ")", c.strip()).rstrip("%")) for c in lines(p)[t].split("|")[1:] if c.strip() and c.strip() not in ("pts.", "pts")]
    CHECK.setdefault(p, []).append(lines(p)[t])
    assert len(v) == 6, (q, lines(p)[t])
    raw["occupancy"], raw["occupancy_pts"], raw["revpar"], raw["revpar_pct"] = v[0], v[1], v[4], v[5]
    m = at(p, r"Total revenues, as adjusted \|")
    raw["rev_ex_m"], raw["rev_ex_prior_m"] = take(p, m, 2)[:2]
    raw["aebitda_m"], raw["aebitda_prior_m"] = take(p, at(p, r"Adjusted EBITDA \|", 0, m), 2)[:2]
    CHECK[p].append(lines(p)[at(p, r"Adjusted EBITDA margin \|", 0, m)])
    printed = float(re.search(r"\| ([\d.]+)%", CHECK[p][-1]).group(1))
    assert abs(raw["aebitda_m"] / raw["rev_ex_m"] * 100 - printed) < 0.2, (q, "the release's own margin, on unrounded figures")
    n0 = at(p, SPECIAL, 0, s)
    gq = take(p, at(p, r"Diluted EPS, as reported(\(\d\))? \|", 0, n0), 2)
    aq = take(p, at(p, r"Diluted EPS, adjusted for special items(\(\d\))? \|", 0, n0), 2)
    ni = take(p, at(p, r"Net income( \(loss\))?, adjusted for special items \|", 0, n0), 2)
    nr = take(p, at(p, r"Net income( \(loss\))? attributable to Hilton stockholders, as reported \|", 0, n0), 2)
    raw["eps_q"], raw["eps_q_prior"], raw["eps_adj"], raw["eps_adj_prior"] = gq[0], gq[1], aq[0], aq[1]
    i = at(p, r"Net other (\(revenues\) )?expenses( \(revenues\))? from managed and franchised properties \||Reimbursed expenses(\(\d\))? \||Other expenses from managed and franchised properties\(\d\) \|", 0, n0)
    take(p, i, 2)            # the reconciling line of every quarter that keeps the company's adjusted figure off the section's basis
    ws = at(p, r"Weighted average shares outstanding", 0, s)
    raw["dil_sh_m"] = take(p, at(p, r"Diluted(\(1\))? \|", 0, ws), 2)[0]
    year = {"eps_gaap": gq[2], "eps_gaap_prior": gq[3], "eps_adj": aq[2], "eps_adj_prior": aq[3], "ni": nr[2], "ni_prior": nr[3], "ni_adj": ni[2],
            "ni_adj_prior": ni[3]} if q[:2] == "Q4" else None
    return raw, year


def derived(r):
    m = lambda a, b: a / b * 100
    return {"sales_b": round(r["rev_m"] / 1000, 4), "sales_pct": pct(r["rev_prior_m"], r["rev_m"]), "fees_pct": pct(r["fees_prior_m"], r["fees_m"]),
            "revpar_pct": r["revpar_pct"], "occupancy": r["occupancy"], "occupancy_bp": round(r["occupancy_pts"] * 100, 1),
            "ebitda_margin": round(m(r["aebitda_m"], r["rev_ex_m"]), 2),
            "ebitda_margin_bp": round((m(r["aebitda_m"], r["rev_ex_m"]) - m(r["aebitda_prior_m"], r["rev_ex_prior_m"])) * 100, 1)}


QN = {1: "First", 2: "Second", 3: "Third", 4: "Fourth"}


def guide_of(p, head):
    """One period of the outlook: the GAAP and adjusted EPS ranges, RevPAR against the year before, Adjusted EBITDA and net unit growth. No release of the
    range guides fees or revenues, so there is no fee range to read."""
    i = at(p, re.escape(head) + "$", 0, at(p, "Outlook$"))
    sec = []
    for x in lines(p)[i + 1:]:
        if re.match(r"(Full Year|First Quarter|Second Quarter|Third Quarter|Fourth Quarter) 20\d\d$|Conference Call$", x):
            break
        sec.append(x)
    assert not [x for x in sec if re.search(r"fee revenue|total revenue", x, re.I)], (p, head, "a fee or revenue guide to encode")

    def find(rx, must=True):
        x = next((x for x in sec if re.search(rx, x)), None)
        assert x or not must, (p, head, rx)
        if x:
            quote(p, x)
        return re.search(rx, x) if x else None
    two = lambda m: [float(m.group(1).replace(",", "")), float(m.group(2).replace(",", ""))]
    gaap = find(r"Diluted EPS(?:, before special items,)? is projected to be between \$(\d+\.\d+) and \$(\d+\.\d+)")
    adj = find(r"Diluted EPS, adjusted for special items, is projected to be between \$(\d+\.\d+) and \$(\d+\.\d+)")
    eb = find(r"Adjusted EBITDA is projected to be between \$([\d,]+) million and \$([\d,]+) million")
    rv = r"System-wide comparable RevPAR, on a currency neutral basis, is (?:expected|projected) to "
    rng, upto = find(rv + r"increase between ([\d.]+) percent and ([\d.]+) percent compared to", False), find(rv + r"be flat to an increase of ([\d.]+) percent", False)
    one, flat = find(rv + r"increase approximately ([\d.]+) percent", False), find(rv + r"be roughly flat", False)
    words = find(rv + r"be (flat to modestly down) compared to", False)
    assert [bool(x) for x in (rng, upto, one, flat, words)].count(True) == 1, (p, head, sec)
    g = {"gaap": two(gaap), "adj": two(adj), "aebitda": two(eb), "before": "before special items" in gaap.group(0),
         "revpar": two(rng) if rng else [0.0, float(upto.group(1))] if upto else [float(one.group(1))] * 2 if one else [0.0, 0.0] if flat else None}
    if words:
        g["revpar_words"] = words.group(1)
    nug = [x for x in sec if "Net unit growth" in x]
    if nug:
        m = re.search(r"between ([\d.]+) percent and ([\d.]+) percent|approximately ([\d.]+) percent", quote(p, nug[0]))
        g["units"] = [float(m.group(1)), float(m.group(2))] if m.group(1) else [float(m.group(3))] * 2
    return g


CAVEATS = {"Q4 2023": ["due to the timing to close and integrate with participating SLH hotels, our outlook does not include the effect of this partnership"],
           "Q1 2024": ["Hilton's outlook does not include the effect of the planned acquisition of Graduate Hotels"],
           "Q1 2026": ["Projected second quarter year over year growth rates for profitability measures are impacted by one-time fees and favorable timing items specific to the "
                       "second quarter of 2025, as well as the outsized impact of anticipated lower Middle East RevPAR"],
           "Q2 2026": ["Outlook reflects expected third quarter benefits from the World Cup and favorable calendar shifts, while the fourth quarter is expected to be affected by "
                       "unfavorable calendar shifts and midterm elections"],
           "Q3 2026": ["Third quarter benefited from the World Cup and favorable calendar and holiday shifts; the fourth quarter is expected to be affected by midterm elections and "
                       "increased impact from the Middle East"]}
prints, YEAR = [], {}
for q, fy, qn, acc in RELS:
    p = P[acc]
    raw, year = release(p, q)
    gfy, gq = fy + (qn == 4), qn % 4 + 1
    x = {"quarter": q, "fy": fy, "q": qn, "published": DAY[acc], "source": SID[acc], "release": DAY[acc],
         "release_time": NEW_SOURCES[SID[acc]]["filed"], "raw": raw, **derived(raw), "shares_note": "the quarter's diluted shares, as the release prints them",
         "next_print": f"Q{gq} {gfy} results (the release date was not yet public)"}
    if q == "Q4 2021":       # no outlook yet: unit growth only, words that no rule reads
        assert not [z for z in lines(p) if re.match(r"Outlook$|(Full Year|(First|Second|Third|Fourth) Quarter) 20\d\d$", z)], (q, "an outlook to read")
        x["guide"] = None
        x["no_guide_note"] = quote(p, "Full year 2022 net unit growth is expected to be approximately 5 percent")
    else:
        y, n = guide_of(p, f"Full Year {gfy}"), guide_of(p, f"{QN[gq]} Quarter {gfy}")
        x["guide"] = {"fy": gfy, "eps": y["gaap"], "revpar": y["revpar"], "quarter": f"Q{gq} {gfy}", "q_eps": n["gaap"], "q_revpar": n["revpar"], "eps_basis": "GAAP",
                      "eps_adj": y["adj"], "q_eps_adj": n["adj"], "aebitda": y["aebitda"], "q_aebitda": n["aebitda"], "units": y["units"]}
        assert y["before"] == n["before"] == (q == "Q1 2022")
        if not y["before"]:
            x["guide"]["measure"] = "(GAAP)"
        if "revpar_words" in n:
            x["guide"]["q_revpar_words"] = n["revpar_words"]
        if q in CAVEATS:
            x["guide"]["caveat"] = quote(p, CAVEATS[q][0])
    prints.append(x)
    if year:
        YEAR[fy] = {**year, "source": SID[acc], "published": DAY[acc], "acc": acc}
assert all("before the open" in x["release_time"] for x in prints)
assert all(a["raw"]["eps_q_prior"] == next(b["raw"]["eps_q"] for b in [*BASE["prints"], *prints] if (b["fy"], b["q"]) == (a["fy"] - 1, a["q"]))
           for a in prints if a["quarter"] != "Q4 2021"), "a year-ago EPS restated"

# ── the annual data: three-year statements and notes (Item 6 is reserved from the FY2021 10-K) ─────
yrs3 = lambda y: tuple(str(k) for k in range(y, y - 3, -1))
REV, EPS, SHR, NET, PTI = {}, {}, {}, {}, {}
for y, (_, p) in KS.items():
    s, e = [i for i, x in enumerate(lines(p)) if x == "CONSOLIDATED STATEMENTS OF OPERATIONS"][-1], at(p, r"Diluted EPS:$")
    if y == 2021:
        assert "Item 6. [Reserved]" in lines(p)
    tri = lambda rx, lo, nth=0: dict(zip(yrs3(y), take(p, at(p, rx, nth, lo), 3)))
    REV[y], PTI[y] = tri(r"Total revenues \|", s), tri(r"Income( \(loss\))? before income taxes \|", s)
    NET[y] = tri(r"Net income( \(loss\))? \|", s)
    SHR[y], EPS[y] = tri(r"Weighted average shares outstanding(\(1\))? \|", e), tri(r"Diluted EPS(\(1\))? \|", e)
    assert YEAR[y]["eps_gaap"] == EPS[y][str(y)] and YEAR[y]["eps_gaap_prior"] == EPS[y][str(y - 1)], y
assert EPS[2021]["2020"] == -2.58 and SHR[2021]["2020"] == 277      # FY2020 revised: $(2.56) on 279 million shares before
B7 = BASE["history_vintages"][-1]
assert all(REV[2021][k] == round(B7["revenue_usd_b"][k] * 1000) for k in ("2019", "2020"))
assert all(REV[y][str(k)] == REV[y - 1][str(k)] and EPS[y][str(k)] == EPS[y - 1][str(k)] for y in range(2022, 2026) for k in (y - 2, y - 1)), "a year recast"

RECUR = (r"Net other |Other (revenues|expenses) from managed|Cost reimbursement revenues|Reimbursed expenses|Purchase accounting amortization|FF&E replacement reserves|"
         r"Special items:")


def listed(y):
    """The AAPL FY2002 test and its AVGO mirror on every line of the Q4 release's table but those that recur each quarter, before any tax effect."""
    a, p = YEAR[y], P[R[f"Q4 {y}"]]
    n0 = at(p, SPECIAL)
    lo, end = at(p, r"Special items:", 0, n0), at(p, r"Total special items before taxes", 0, n0)
    L = {}
    for i in range(lo, end):
        if not re.match(RECUR, lines(p)[i]):
            v = take(p, i, 4)[2]
            if v:
                L[re.sub(r"\(\d\)$", "", lines(p)[i].split("|")[0].strip()).lower()] = v
    core = a["ni"] + sum(L.values())
    c, b = sum(v for v in L.values() if v > 0), -sum(v for v in L.values() if v < 0)
    bad = (c > b and a["ni"] < core / 2) or (b > c and a["ni"] > 2 * core)
    return {"fy": y, "net_income_m": a["ni"], "listed_charges_m": c, "listed_benefits_m": b,
            "items_m": "; ".join(f"{n} {v:+.0f}" for n, v in L.items()) + " ($ million before tax, the Q4 release's one-off lines)", "eps_gaap": a["eps_gaap"],
            "core_m": round(core, 1), "distorted": bad, "company_figure": None, "kept": not bad and a["ni"] > 0, "source": a["source"]}


TEST = {**B7["one_off_tests"], **{str(y): listed(y) for y in KS}}
assert all(TEST[str(y)]["kept"] for y in KS), TEST
EXCL20 = B7["eps_excluded"]["2020"] + "; the Q4 2021 release and the FY2021 10-K revise the loss to $(2.58), on 277 million shares"
quote(P[R["Q4 2021"]], "and 277 million for the year ended December 31, 2020")

# ── the segments, cash flow and words ──
FEE, OWN = r"Management and franchise(\(\d\))* \|", r"Ownership(\(\d\))* \|"
MAN = r"(Other revenues from managed and franchised properties|Cost reimbursement revenues) \|"


def groups_at(p, y):
    """Segment revenues, and the statement's cost reimbursements of managed and franchised hotels, with their growth."""
    j = at(p, r"Segment revenues \|")
    f = lambda i: take(p, i, 2)[:2]
    a, b, tot, man = f(j - 2), f(j - 1), f(j), f(at(p, MAN, 0, at(p, r"CONSOLIDATED STATEMENTS OF OPERATIONS$")))
    assert re.match(FEE, lines(p)[j - 2]) and re.match(OWN, lines(p)[j - 1]) and a[0] + b[0] == tot[0] and a[1] + b[1] == tot[1], (y, a, b, tot)
    return [[n, v[0], pct(v[1], v[0])] for n, v in (("Management and franchise", a), ("Ownership", b), ("Hotel cost reimbursements", man))]


def cash(p):
    i = at(p, r"Capital expenditures for property and equipment \| \(")
    o = [k for k, x in enumerate(lines(p)) if k < i and re.match(r"Net cash provided by operating activities \|", x)][-1]
    return round((take(p, o, 3)[0] + take(p, i, 3)[0]) / 1000, 4)


CYC = "The hospitality industry is cyclical, and demand generally follows, on a lagged basis, key macroeconomic indicators."
FIXED = "costs of running a hotel, including personnel costs, rent, property taxes, insurance and utilities, tend to be more fixed than variable."
OTA = "A significant percentage of hotel rooms for individual guests are booked through internet travel intermediaries"
SHARING = "home and apartment sharing services"
quote(P[R["Q4 2025"]], "Reimbursed expenses")


def norm_words(y):
    first = max(2012, y - 9)
    span = f"FY{first % 100}-FY17" if first < 2017 else "FY17"
    s = (f"diluted EPS adjusted for special items (the company's figure) for {span}, GAAP from FY18: under the revenue standard of 2018 the company's adjusted figure also leaves out "
         "the balance of reimbursed costs of managed and franchised properties, an item of every quarter, so it no longer excludes only one-offs; FY17 stays at the Q4 2017 release's "
         "$2.00, the last figure that does (GAAP $3.32 on the new standard, with a $600 million tax benefit)")
    if first < 2016:
        old = f"FY{first % 100}-FY15 hold" if first < 2015 else "FY15 holds"
        s += (f"; {old} Park Hotels & Resorts and Hilton Grand Vacations, as no filing to date prints an adjusted figure without the two; FY16 is $1.16 without them, a seam as published")
    return s


def revenue_words(y):
    return ("total revenues of continuing operations; from 2016 the figures follow the revenue standard adopted in 2018, a seam as published" if y - 9 < 2016 else
            "total revenues, every year on the revenue standard adopted in 2018")


def vintage(y, prev):
    acc, p = KS[y]
    ys = [str(k) for k in range(y - 9, y + 1)]
    carry = lambda key, dates, new: ({k: new.get(k, prev[key].get(k)) for k in ys},
                                     {k: (DAY[acc] if k in new else prev[dates].get(k, prev["published"])) for k in ys})
    rev = {k: (REV[y][k] / 1000 if k in REV[y] else prev["revenue_usd_b"][k]) for k in ys}
    gaap, gaap_pub = carry("eps_gaap", "gaap_published", EPS[y])
    sh, sh_pub = carry("diluted_shares_m", "shares_published", SHR[y])
    norm_ = {k: (YEAR[int(k)]["eps_gaap"] if int(k) in YEAR else prev["eps_normalized"].get(k)) for k in ys if k != "2020"}
    npub = {k: (YEAR[int(k)]["published"] if int(k) in YEAR else prev["eps_published"].get(k)) for k in norm_}
    assert None not in norm_.values() and None not in npub.values()
    a = YEAR[y]
    every = {**BASE["sources"], **NEW_SOURCES}
    used = {*npub.values(), *gaap_pub.values(), *sh_pub.values(), prev["published"]}      # the filings that still print a year of this vintage
    also = sorted((s for s, v in every.items() if v["published"] in used and s != SID[acc] and ("10-K" in v["title"] or "earnings release" in v["title"] or "recast" in v["title"])),
                  key=lambda s: int(s[3:]))
    fyl = f"FY{y % 100}"
    return {"published": DAY[acc], "source": SID[acc], "kind": "10-K", "fy_label": fyl, "also_sources": also,
            "periods": {k: {"issuer": "Hilton Worldwide Holdings Inc.", "start": f"{k}-01-01", "end": f"{k}-12-31", "months": 12, "revenue_m": REV[y][k],
                            "net_income_m": NET[y][k], "eps_diluted": EPS[y][k], "eps_pro_forma": None} for k in sorted(EPS[y])},
            "eps_normalized": norm_, "eps_gaap": gaap, "eps_published": npub, "gaap_published": gaap_pub, "eps_excluded": {"2020": EXCL20},
            "one_off_tests": {k: TEST[k] for k in ys},
            "revenue_usd_b": {k: round(v, 4) for k, v in rev.items()}, "diluted_shares_m": sh, "shares_published": sh_pub,
            "revenue_note": revenue_words(y), "shares_note": B7["shares_note"] if y - 9 < 2014 else "diluted, millions, the weighted average of each year as the filings print it",
            "normalization": norm_words(y), "check_year": y,
            "adj_net_margin": round(a["ni"] / REV[y][str(y)] * 100, 2),
            "prev_fy_pretax_margin": round(PTI[y][str(y)] / REV[y][str(y)] * 100, 2), "prev_fy_sales_growth": pct(REV[y][str(y - 1)], REV[y][str(y)]),
            "groups": groups_at(p, y), "groups_basis": f"{y} revenues by segment, and the cost reimbursements of managed and franchised hotels (FY{y} 10-K); fees between segments are in",
            "fcf_b": cash(p), "fcf_label": fyl, "words_from": f"FY{y} 10-K",
            "why_quotes": [quote(p, CYC), quote(p, FIXED if y == 2025 else "The " + FIXED)], "ota_quote": quote(p, OTA), "sharing_quote": quote(p, SHARING), "eps_basis": "GAAP"}


vint = []
for y in KS:
    vint.append(vintage(y, vint[-1] if vint else B7))
assert "2015" in vint[3]["eps_normalized"] and min(vint[4]["eps_normalized"]) == "2016"
for x in prints:            # a Q4 release's own full year; the 10-K of the same day replaces it, so no weekly date falls between the two
    if x["q"] == 4:
        y = x["fy"]
        v = next(v for v in vint if v["check_year"] == y)
        assert v["published"] == x["published"]
        x["fy_actual"] = {"fy": y, "eps": YEAR[y]["eps_gaap"], "eps_gaap": YEAR[y]["eps_gaap"], "revenue_m": REV[y][str(y)], "diluted_shares_m": SHR[y][str(y)],
                          "adj_net_margin": v["adj_net_margin"], "pretax_margin": v["prev_fy_pretax_margin"], "sales_growth": v["prev_fy_sales_growth"],
                          "one_off_test": TEST[str(y)], "excluded": False, "restates_eps": {}, "note": f"FY{y % 100} {usd(YEAR[y]['eps_gaap'])} GAAP"}

# ── dividends, repurchases, deals, the listing ──
D22 = R["Q1 2022"]
dividends = [{"published": DAY[D22], "source": SID[D22], "quarterly": 0.15, "annual": 0.6, "note": "resumed",
              "quote": quote(P[D22], "In May 2022, Hilton's board of directors authorized a quarterly cash dividend of $0.15 per share of common stock")}]
for q in list(R)[2:]:            # the rate stands in every later release
    text = " ".join(lines(P[R[q]]))
    assert set(re.findall(r"(?:regular quarterly cash |^)dividend of \$(\d\.\d\d) per share", text)) <= {"0.15"} and "cash dividend of $0.15 per share of common stock" in text, q
programs = [{"published": DAY[D22], "source": SID[D22], "text": "share repurchases resumed in March 2022",
             "quote": quote(P[D22], "In March 2022, the Company resumed share repurchases, which, along with dividend payments, had been suspended to preserve cash during the pandemic.")}]
for q, month, amount, s in (("Q4 2022", "November 2022", "2.5", "In November 2022, Hilton's board of directors authorized an additional $2.5 billion for share repurchases"),
                            ("Q4 2023", "November 2023", "3.0", "In November 2023, Hilton's board of directors authorized an additional $3.0 billion for share repurchases"),
                            ("Q4 2024", "November 2024", "3.5", "In November 2024, our board of directors authorized an additional $3.5 billion for share repurchases"),
                            ("Q4 2025", "January 2026", "3.5", "In January 2026, our board of directors authorized an additional $3.5 billion for share repurchases")):
    programs.append({"published": DAY[R[q]], "source": SID[R[q]], "text": f"a repurchase program with ${amount} billion added in {month}", "quote": quote(P[R[q]], s)})
G1, G2 = R["Q1 2024"], R["Q2 2024"]
deals = [{"published": DAY[G1], "source": SID[G1], "deal": "Graduate Hotels brand acquisition", "status": "planned",
          "quote": quote(P[G1], "Announced the planned acquisition of the Graduate Hotels brand, including the expected addition of approximately 35 franchised hotels")},
         {"published": DAY[G1], "source": SID[G1], "deal": "Sydell Group controlling interest (the NoMad brand)", "status": "closed",
          "quote": quote(P[G1], "In April 2024, acquired a controlling financial interest in the Sydell Group, which owns the NoMad brand")},
         {"published": DAY[G2], "source": SID[G2], "deal": "Graduate Hotels brand acquisition", "status": "closed",
          "quote": quote(P[G2], "Completed the acquisition of the Graduate Hotels brand in May")}]
for acc, p in ((a, path(a, "8-K__*.rows.txt")) for a in ("0001585689-24-000057", "0001585689-24-000060", "0001585689-24-000062")):      # no earlier 8-K names them
    assert not re.search("Graduate|Sydell|NoMad", " ".join(lines(p))), acc
assert "Sydell" not in " ".join(lines(KS[2023][1]))
listings = [{"published": DAY[NASDAQ], "effective": "2026-11-05", "exchange": "NASDAQ", "source": SID[NASDAQ],
             "quote": quote(P[NASDAQ], "the listing and trading of the Common Stock on the NYSE will end at market close on November 4, 2026, and that trading will begin on Nasdaq at "
                                       "market open on November 5, 2026")}]
quote(P[NASDAQ], "where it will continue to trade under the stock symbol “HLT.”")

# ── the themes ──
NOT = {r["theme"]: r["reading"] for r in BASE["theme_reads"]}
GEN = "out of scope: its scope names software seats, IT services, information, search, education and mobility, "
theme_reads = []
for y, (acc, p) in KS.items():
    text = " ".join(lines(p)).lower()
    assert not [w for w in ("streaming", "electric vehicle", "cryptocurr", "blockchain", "bitcoin", "glp-1", "obesity") if w in text], y
    ai = "We are incorporating artificial intelligence technologies into our processes."
    assert ("artificial intelligence" in text) == (y >= 2023), y
    if y >= 2023:
        quote(p, ai)
    NOT["GENAI"] = GEN + (f"and the 10-K names no substitute for a hotel stay; it says of the technology: '{ai}'" if y >= 2023 else "and the 10-K has no word of artificial intelligence")
    if y >= 2022:
        NOT["GLP1"] = "out of scope: its scope names snacks, beverages and medical devices, and the 10-K has no word of such drugs"
    for th, w in NOT.items():
        theme_reads.append({"theme": th, "published": DAY[acc], "source": SID[acc], "doc": f"FY{y} 10-K", "reading": w})

adds_nothing = [
    "8-K 2022-05-25, 2023-05-22, 2024-05-17, 2025-05-16 (with charter and by-law amendments), 2026-05-18 (with the incentive plan) (votes)",
    "8-K 2022-09-08, 2023-09-18, 2023-12-05, 2024-12-13, 2025-03-04, 2026-05-05 (officers, directors, pay)",
    "8-K 2023-01-05, 2023-11-08, 2024-03-25, 2024-03-27, 2024-06-14, 2024-09-09, 2025-07-07, 2025-12-02, 2025-12-11, 2026-03-18, 2026-05-11 (credit agreement and notes)",
    "8-K 2024-03-19 (the investor day's slides, with 'a 3-year model', are on the company's website and were not filed: no source)",
    "the partnership with Small Luxury Hotels of the World (2024-02-07): distribution, no purchase; its hotels are in the later prints and guides",
    "new brands named in the releases (they are in the unit growth guides and the anachronism list)",
    "the 10-Qs: the releases carry every figure the models use"]

f = copy.deepcopy(BASE)
f["sources"].update(NEW_SOURCES)
for k, new in (("history_vintages", vint), ("prints", prints), ("dividends", dividends), ("buyback_programs", programs), ("theme_reads", theme_reads), ("deals", deals)):
    f[k] = f[k] + new
f["listings"] = listings
f["adds_nothing_2226"] = adds_nothing
assert base_of(f) == BASE, "an earlier fact changed"
for k in LISTS:
    assert [x["published"] for x in f[k]] == sorted(x["published"] for x in f[k]), k
ck = os.path.join(SP, "checklist_hlt_2226.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({p: sorted(set(v)) for p, v in CHECK.items()}, fh, ensure_ascii=False, indent=1)
if A.check:
    assert f == COMMITTED, "the regenerated sheet differs from the committed one"
    print("the regenerated sheet equals the committed one")
else:
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(f, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
print(f"{len(NEW_SOURCES)} new sources, {len(vint)} vintages, {len(prints)} prints; {ck}: {sum(len(set(v)) for v in CHECK.values())} strings")
