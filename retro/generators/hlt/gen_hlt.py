#!/usr/bin/env python3
"""Generate retro/facts/HLT.json (Hilton Worldwide Holdings Inc., CIK 1585689, NYSE: HLT) for 2013-2017 from the filings.

The discipline of the other generators (retro/README.md, "HLT"): each figure from its own row by label, each quoted sentence asserted
present in its own filing, every derived figure (growth rate, margin, one-off test, rule-T value) computed here, never typed, and a
verbatim checklist written. Hilton's shares began trading on 2013-12-12. The sheet holds: the last amendment of the S-1 and the prospectus
(five years of statements, a pro forma 2012 EPS only, unused); the sixteen earnings releases of Q4 2013 to Q3 2017; the FY2013-FY2016 10-Ks
and the 8-K of 2017-05-24 that recasts the last one for the spin-offs; the 8-Ks on the Waldorf Astoria New York sale, on the spin-offs of
Park Hotels & Resorts and Hilton Grand Vacations and on the 1-for-3 reverse split; the dividends and the repurchase program the filings
state; the filings' own words for the durability call; and the rule-T values of the filings public on the first buildable date
(2014-02-28). Run:

    python3 retro/tools/edgar.py index 1585689 <dir>
    python3 retro/tools/edgar.py fetch 1585689 <dir> --from 2013-09-01 --to 2018-02-28 --forms 8-K 8-K/A 10-Q 10-K 10-K/A S-1 S-1/A 424B4
    python3 -I retro/generators/hlt/gen_hlt.py --filings <dir> [--out retro/facts/HLT.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_hlt.json

Later ranges (2018-2021, 2022-2026) append with their own gen_hlt_<range>.py, asserting this sheet's facts unchanged: the lists are ordered
by date and every key the builder reads is already present (empty where unused).
"""
import argparse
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
_ap.add_argument("--filings", required=True, help="folder edgar.py wrote (allrows.json, tenk/, tenq/, eightk/, other/); outside the repo")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/HLT.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_hlt.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
CUT = "2017-12-31"
CIK = 1585689
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("^GSPC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK, TEXT = {}, {}


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def path(acc, pattern):
    hits = [p for sub in ("tenk", "eightk", "tenq", "other") for p in glob.glob(os.path.join(SP, sub, acc, pattern))]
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
    """The numeric cells of a row (the label left out); percentages and the ')%' tails of split negatives are not numbers here."""
    out = []
    parts = x.split("|")[1:]
    for k, c in enumerate(parts):
        c = c.strip()
        nxt = parts[k + 1].strip() if k + 1 < len(parts) else ""
        if not c or c.endswith("%") or c.startswith(")") or nxt.startswith(")"):
            continue
        try:
            out.append(num(c))
        except ValueError:
            continue
    return out


def pcells(x):
    """The percentage cells of a row, as numbers ('(0.4%)' is -0.4; '--' is 0)."""
    out = []
    for c in x.split("|")[1:]:
        c = c.strip()
        m = re.fullmatch(r"(\()?(-?[\d.]+)%(\))?", c)
        if m:
            out.append(-float(m.group(2)) if m.group(1) else float(m.group(2)))
        elif c == "--":
            out.append(0.0)
    return out


def anchor(ls, after):
    if not after:
        return 0
    exact = [i for i, x in enumerate(ls) if x == after]      # a heading that is a whole line first, else the first line holding it
    return exact[0] if exact else next(i for i, x in enumerate(ls) if after.lower() in x.lower())


def rowline(p, labels, after=None, start=None):
    labels = (labels,) if isinstance(labels, str) else labels
    ls = lines(p)
    i0 = start if start is not None else anchor(ls, after)
    for i in range(i0, len(ls)):
        if ls[i].split("|")[0].strip() in labels:
            CHECK.setdefault(p, []).append(ls[i])
            return ls[i]
    raise AssertionError((p, labels, after))


def row(p, labels, after=None, n=None, start=None):
    v = cells(rowline(p, labels, after, start))
    assert n is None or len(v) >= n, (p, labels, v)
    return v


def published(acc):
    """The acceptance-time rule: accepted at or after 16:00 ET, the next trading day; otherwise that day."""
    r = FILINGS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if t.hour >= 16 or day not in TDAYS:
        day = next(d for d in TDAYS if d > day)
    assert r[0] <= CUT, acc
    when = "after the close" if t.hour >= 16 else ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session")
    return day, f"{t:%Y-%m-%d %H:%M} ET ({when})"


pct = lambda a, b: round(round((b / a - 1) * 100, 2), 1)


# ── the filings ──────────────────────────────────────────────────────────────
S1A, PROSP = "0001193125-13-458382", "0001193125-13-473211"
K13, K14, K15, K16 = "0001585689-14-000006", "0001585689-15-000032", "0001585689-16-000161", "0001585689-17-000038"
RECAST, Q114Q = "0001585689-17-000136", "0001585689-14-000016"
WANY, WANY_DONE = "0001193125-14-364049", "0001585689-15-000009"
SPIN, SPIN_DONE = "0001193125-16-784419", "0001193125-17-001901"
RELS = [("Q4 2013", 2013, 4, "0001585689-14-000004"), ("Q1 2014", 2014, 1, "0001585689-14-000014"),
        ("Q2 2014", 2014, 2, "0001585689-14-000033"), ("Q3 2014", 2014, 3, "0001445305-14-004638"),
        ("Q4 2014", 2014, 4, "0001585689-15-000029"), ("Q1 2015", 2015, 1, "0001585689-15-000058"),
        ("Q2 2015", 2015, 2, "0001585689-15-000078"), ("Q3 2015", 2015, 3, "0001585689-15-000110"),
        ("Q4 2015", 2015, 4, "0001585689-16-000159"), ("Q1 2016", 2016, 1, "0001585689-16-000174"),
        ("Q2 2016", 2016, 2, "0001585689-16-000202"), ("Q3 2016", 2016, 3, "0001585689-16-000219"),
        ("Q4 2016", 2016, 4, "0001585689-17-000036"), ("Q1 2017", 2017, 1, "0001585689-17-000129"),
        ("Q2 2017", 2017, 2, "0001585689-17-000163"), ("Q3 2017", 2017, 3, "0001585689-17-000198")]
R = {q: acc for q, _, _, acc in RELS}
EXH, K = "EX-99.1__*", "10-K__*"
ORDER = [   # the source ids follow the dates of publication
    (S1A, "S-1_A__*", "Hilton Worldwide S-1, Amendment No. 4"), (PROSP, "424B4__*", "Hilton Worldwide prospectus of 2013-12-11 (424B4)"),
    (R["Q4 2013"], EXH, None), (K13, K, "Hilton Worldwide FY2013 10-K"), (R["Q1 2014"], EXH, None),
    (Q114Q, "10-Q__*", "Hilton Worldwide 10-Q for Q1 2014"), (R["Q2 2014"], EXH, None),
    (WANY, "8-K__*", "Hilton Worldwide 8-K of 2014-10-06: agreement to sell the Waldorf Astoria New York"), (R["Q3 2014"], EXH, None),
    (WANY_DONE, "8-K__*", "Hilton Worldwide 8-K of 2015-02-11: the Waldorf Astoria New York sold"), (R["Q4 2014"], EXH, None),
    (K14, K, "Hilton Worldwide FY2014 10-K"), (R["Q1 2015"], EXH, None), (R["Q2 2015"], EXH, None), (R["Q3 2015"], EXH, None),
    (R["Q4 2015"], EXH, None), (K15, K, "Hilton Worldwide FY2015 10-K"), (R["Q1 2016"], EXH, None), (R["Q2 2016"], EXH, None),
    (R["Q3 2016"], EXH, None), (SPIN, EXH, "Hilton 8-K of 2016-12-05, exhibit 99.1: the spin-offs and the reverse split approved"),
    (SPIN_DONE, "8-K__*", "Hilton 8-K of 2017-01-04: the spin-offs and the reverse split completed"), (R["Q4 2016"], EXH, None),
    (K16, K, "Hilton FY2016 10-K"), (R["Q1 2017"], EXH, None),
    (RECAST, "EX-99.3__*", "Hilton 8-K of 2017-05-24: Items 6, 7 and 8 of the FY2016 10-K revised for the spin-offs (exhibits 99.1 to 99.3)"),
    (R["Q2 2017"], EXH, None), (R["Q3 2017"], EXH, None)]
SOURCES, SID, P, DAY = {}, {}, {}, {}
for n, (acc, pattern, title) in enumerate(ORDER, 1):
    p = path(acc, pattern + ".rows.txt")
    day, filed = published(acc)
    name = os.path.basename(p).split("__")[1].replace(".rows.txt", "")
    title = title or f"Hilton {next(q for q in R if R[q] == acc)} earnings release (8-K, exhibit 99.1)"
    SOURCES[f"HLT{n}"] = {"published": day, "filed": filed, "title": title,
                          "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{name}.htm"}
    SID[acc], P[acc], DAY[acc] = f"HLT{n}", p, day
assert [s["published"] for s in SOURCES.values()] == sorted(s["published"] for s in SOURCES.values()), [s["published"] for s in SOURCES.values()]
s1a, pro, k13, k14, k15, k16, rec = (P[a] for a in (S1A, PROSP, K13, K14, K15, K16, RECAST))
rec6 = path(RECAST, "EX-99.1__*.rows.txt")
ser = lambda v, ys: dict(zip(ys, v))
yrs = lambda a, b: tuple(str(y) for y in range(a, b - 1, -1))
usd = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"


def at(p, start_re, nth=0, lo=0):
    """The index of the nth line (the first by default) from lo on that matches the pattern at its start."""
    hits = [i for i, x in enumerate(lines(p)) if i >= lo and re.match(start_re, x)]
    assert hits, (p, start_re, lo)
    return hits[nth]


def take(p, i, n):
    """The numeric cells of line i (at least n), the line kept in the checklist."""
    CHECK.setdefault(p, []).append(lines(p)[i])
    v = cells(lines(p)[i])
    assert len(v) >= n, (p, lines(p)[i])
    return v


# ── the releases ─────────────────────────────────────────────────────────────
MAN = "Other revenues from managed and franchised properties"


def release(p, q, fy):
    """One quarter, with the year-ago quarter the release sets beside it, from the release's own tables (the first two cells of a row; in
    2017 the last cell, the pro forma column, which is the comparison the release's words and guides make)."""
    pf = fy == 2017                      # columns: as reported | year-ago as reported | adjustments | year-ago pro forma
    two = lambda v: (v[0], v[-1]) if pf else (v[0], v[1])
    s = at(p, r"(CONDENSED )?CONSOLIDATED STATEMENTS OF OPERATIONS( AND)?$")
    g = lambda rx, lo=s, n=2: two(take(p, at(p, rx, 0, lo), n))
    raw = {}
    rep = {}
    raw["rev_m"], raw["rev_prior_m"] = g(r"Total revenues \|")
    if pf:
        parts = [take(p, at(p, rx, 0, s), 3) for rx in (r"Franchise fees \|", r"Base and other management fees \|", r"Incentive management fees \|", r"Other revenues \|")]
        raw["fees_m"], raw["fees_prior_m"] = sum(v[0] for v in parts), sum(v[-1] for v in parts)
        rep["fees_prior_m"] = sum(v[1] for v in parts)
        rep["rev_prior_m"] = take(p, at(p, r"Total revenues \|", 0, s), 3)[1]
    else:
        raw["fees_m"], raw["fees_prior_m"] = g(r"Management and franchise fees and other \|")
    # the comparable system-wide statistics: occupancy, its change in points, ADR, its change, RevPAR, its change
    t = at(p, r"System-wide \|")
    head = " ".join(lines(p)[at(p, r"COMPARABLE.*HOTEL OPERATING STATISTICS$"):t])
    assert "Three Months Ended" in head and "Year Ended" not in head, (q, head[:200])
    v = [num(re.sub(r"%$|\)%$", lambda m: ")" if ")" in m.group(0) else "", c.strip())) for c in lines(p)[t].split("|")[1:] if c.strip() and c.strip() != "pts."]
    CHECK.setdefault(p, []).append(lines(p)[t])
    assert len(v) == 6, (q, lines(p)[t])
    raw["occupancy"], raw["occupancy_pts"], raw["revpar"], raw["revpar_pct"] = v[0], v[1], v[4], v[5]
    # the Adjusted EBITDA margin table: revenues without the pass-through line, then Adjusted EBITDA
    m = at(p, r"Total revenues, excluding other revenues from managed and franchised properties \|")
    a = next(i for i in range(m + 1, m + 3) if re.match(r"Adjusted EBITDA(\(1\))? \|", lines(p)[i]))
    raw["rev_ex_m"], raw["rev_ex_prior_m"] = two(take(p, m, 2))
    raw["aebitda_m"], raw["aebitda_prior_m"] = two(take(p, a, 2))
    if pf:
        rep["rev_ex_prior_m"], rep["aebitda_prior_m"] = take(p, m, 3)[1], take(p, a, 3)[1]
    # per share: GAAP and the company's figure adjusted for special items, from the reconciliation
    n0 = at(p, r".*ADJUSTED FOR SPECIAL ITEMS( AND)?$", 0, s)
    e1 = at(p, r"((Basic and d|D)iluted EPS|Diluted (earnings|loss)[^|]*per share)( from continuing operations)?,? as reported \|", 0, n0)
    e2 = at(p, r"(Basic and d|D)iluted EPS, adjusted for special items \|", 0, n0)
    ni = at(p, r"Net income, adjusted for special items \|", 0, n0)
    gq, aq, nq = take(p, e1, 2), take(p, e2, 2), take(p, ni, 2)
    raw["eps_q"], raw["eps_q_prior"] = gq[0], gq[1]
    raw["eps_adj"], raw["eps_adj_prior"] = aq[0], aq[1]
    if pf:
        pe = take(p, at(p, r"Diluted EPS, adjusted for special items, including pro forma adjustments\(5\) \|", 0, e2), 1)
        rep["eps_adj_prior"], raw["eps_adj_prior"] = aq[1], pe[0]
    ws = [i for i, x in enumerate(lines(p)) if i > s and re.match(r"Weighted average shares outstanding", x)]
    raw["dil_sh_m"] = take(p, at(p, r"(Basic and d|D)iluted \|", 0, ws[0]), 1)[0] if ws else None
    year = {"eps_gaap": gq[2], "eps_gaap_prior": gq[3], "eps": aq[2], "eps_prior": aq[3], "ni_adj": nq[2], "ni_adj_prior": nq[3]} if q[:2] == "Q4" else None
    if pf:
        raw["as_reported"] = rep
    return raw, year


def derived(r):
    m = lambda a, b: a / b * 100
    return {"sales_b": round(r["rev_m"] / 1000, 4), "sales_pct": pct(r["rev_prior_m"], r["rev_m"]), "fees_pct": pct(r["fees_prior_m"], r["fees_m"]),
            "revpar_pct": r["revpar_pct"], "occupancy": r["occupancy"], "occupancy_bp": round(r["occupancy_pts"] * 100, 1),
            "ebitda_margin": round(m(r["aebitda_m"], r["rev_ex_m"]), 2),
            "ebitda_margin_bp": round((m(r["aebitda_m"], r["rev_ex_m"]) - m(r["aebitda_prior_m"], r["rev_ex_prior_m"])) * 100, 1)}


QN = {1: "First", 2: "Second", 3: "Third", 4: "Fourth"}
rng = lambda m: [float(m.group(1).replace(",", "")), float(m.group(2).replace(",", ""))]


def section(p, head):
    """The guide lines under a heading of the Outlook ('Full Year 2014', 'First Quarter 2014'), to the next heading."""
    i = at(p, re.escape(head) + "$", 0, at(p, "Outlook$"))
    out = []
    for x in lines(p)[i + 1:]:
        if re.match(r"(Full Year|First Quarter|Second Quarter|Third Quarter|Fourth Quarter) 20\d\d$|Conference Call$|Outlook for Post-spin", x):
            break
        out.append(x)
    return out


def guide_of(p, head):
    sec = section(p, head)
    find = lambda rx: next(((x, re.search(rx, x)) for x in sec if re.search(rx, x)), None)
    eps = find(r"Diluted EPS, adjusted for special items, is projected to be between \$(\d+\.\d+) and \$(\d+\.\d+)")
    fee = find(r"Management and franchise fee(?:s| revenue) (?:is|are) (?:projected|expected) to increase (?:approximately )?(?:between )?([\d.]+) percent (?:to|and) ([\d.]+) percent(?: compared to [^.]*)?")
    rp = find(r"System-wide RevPAR is expected to increase between ([\d.]+) percent and ([\d.]+) percent")
    flat = find(r"System-wide RevPAR is expected to be flat to up (([\d.]+)) percent")
    assert eps and fee and (rp or flat), (p, head, sec)
    for x, _ in filter(None, (eps, fee, rp, flat)):
        quote(p, x)
    return {"eps": rng(eps[1]), "fees": rng(fee[1]), "revpar": rng(rp[1]) if rp else [0.0, float(flat[1].group(1))],
            "fees_quote": fee[1].group(0)}


prints, YEAR = [], {}
for q, fy, qn, acc in RELS:
    p = P[acc]
    raw, year = release(p, q, fy)
    gfy, gq = fy + (qn == 4), qn % 4 + 1
    y, n = guide_of(p, f"Full Year {gfy}"), guide_of(p, f"{QN[gq]} Quarter {gfy}")
    shares_note = "the quarter's diluted shares, as the release prints them"
    if raw["dil_sh_m"] is None:
        if q == "Q4 2013":
            raw["dil_sh_m"] = row(k13, "Weighted average shares outstanding (basic and diluted)", n=5)[0]
            shares_note = "the year's average, FY2013 10-K; the release prints no share count"
        else:
            assert q == "Q1 2014"
            i = at(P[Q114Q], r"Diluted EPS:")
            raw["dil_sh_m"] = take(P[Q114Q], at(P[Q114Q], r"Weighted average shares outstanding", 0, i), 2)[0]
            shares_note = "the quarter's diluted shares from its 10-Q; the release prints no share count"
    x = {"quarter": q, "fy": fy, "q": qn, "published": DAY[acc], "source": SID[acc], "release": DAY[acc],
         "release_time": SOURCES[SID[acc]]["filed"], "raw": raw, **derived(raw), "shares_note": shares_note,
         "next_print": f"Q{gq} {gfy} results (the release date was not yet public)",
         "guide": {"fy": gfy, "eps": y["eps"], "fees": y["fees"], "revpar": y["revpar"],
                   "quarter": f"Q{gq} {gfy}", "q_eps": n["eps"], "q_fees": n["fees"], "q_revpar": n["revpar"], "q_fees_quote": n["fees_quote"]}}
    if "10-K" in shares_note or "10-Q" in shares_note:
        x["shares_source"] = SID[K13 if q == "Q4 2013" else Q114Q]
    if fy == 2017:
        x["comparison_note"] = ("year-ago figures are the release's pro forma 2016 quarter, as if the spin-offs had come on 2016-01-01 (its own comparison; "
                                "RevPAR and occupancy are system-wide and need none)")
        quote(p, "pro forma")
    prints.append(x)
    if year:
        YEAR[fy] = {**year, "source": SID[acc], "published": DAY[acc], "acc": acc}
assert all("before the open" in x["release_time"] for x in prints)
i9 = at(pro, r"System-wide$", 0, at(pro, r"During the nine months ended September 30, 2013, we experienced system-wide improvement"))
r9 = at(pro, r"RevPAR \| 100\.19 \| 5\.3%", 0, i9)
CHECK[pro].append(lines(pro)[r9]) if pro in CHECK else CHECK.update({pro: [lines(pro)[r9]]})
prints[0]["prior_quarter"] = {"quarter": "the first nine months of 2013, prospectus", "source": SID[PROSP], "revpar_pct": pcells(lines(pro)[r9])[0]}

# ── the annual data ──────────────────────────────────────────────────────────
Y13, Y14, Y15, Y16 = yrs(2013, 2009), yrs(2014, 2010), yrs(2015, 2011), yrs(2016, 2012)
sel = lambda p: at(p, r"Item 6\. Selected Financial Data$")
five = lambda p, lab, ys, lo=None: ser(row(p, lab, start=lo if lo is not None else sel(p), n=5)[:5], ys)
T13, T14, T15, T16 = (five(k, "Total revenues", y) for k, y in ((k13, Y13), (k14, Y14), (k15, Y15), (k16, Y16)))
N13 = five(k13, "Net income (loss) attributable to Hilton stockholders", Y13)
N14, N15, N16 = (five(k, "Net income attributable to Hilton stockholders", y) for k, y in ((k14, Y14), (k15, Y15), (k16, Y16)))
E13 = five(k13, "Basic and diluted earnings (losses) per share", Y13)
E14 = five(k14, "Basic and diluted earnings per share", Y14)
E15 = five(k15, "Diluted", Y15, at(k15, r"Earnings per share:$", 0, sel(k15)))
E16 = five(k16, "Diluted", Y16, at(k16, r"Earnings per share\(1\):$", 0, sel(k16)))
S13 = five(k13, "Weighted average shares outstanding (basic and diluted)", Y13)
S14 = five(k14, "Weighted average shares outstanding - diluted", Y14)
S15 = five(k15, "Diluted", Y15, at(k15, r"Weighted average shares outstanding:$", 0, sel(k15)))
S16 = ser(take(k16, at(k16, r"Weighted average shares outstanding \|", 0, at(k16, r"Diluted EPS:$")), 3)[:3], yrs(2016, 2014))
TR = five(rec6, "Total revenues", Y16)
NR = five(rec6, "Income (loss) from continuing operations, net of taxes", Y16)
ER = five(rec6, "Diluted", Y16)
for a, b in ((T14, T13), (T15, T14), (T16, T15), (N14, N13), (N15, N14), (N16, N15), (E14, E13), (E15, E14), (S14, S13), (S15, S14)):
    assert all(a[y] == b[y] for y in a if y in b), (a, b)
P5 = yrs(2012, 2008)                                # the prospectus: 2012, 2011, 2010, 2009, 2008 after two nine-month columns
psel = at(pro, r"SELECTED FINANCIAL DATA$")
p5 = lambda lab: ser(row(pro, lab, start=psel, n=7)[2:7], P5)
TP, FP = p5("Total revenues"), p5("Management and franchise fees and other")
F13 = five(k13, "Management and franchise fees and other", Y13)
assert all(TP[y] == T13[y] and FP[y] == F13[y] for y in P5 if y in T13)
for y, z in ((2013, E13), (2014, E14), (2015, E15), (2016, E16)):
    assert YEAR[y]["eps_gaap"] == z[str(y)], y
assert (YEAR[2014]["eps_prior"], YEAR[2015]["eps_prior"]) == (YEAR[2013]["eps"], YEAR[2014]["eps"])

# ── one-off tests (the AAPL FY2002 test and its AVGO mirror, the listed items summed, after tax) ──
quote(pro, "The statutory tax rate of 38.4% is a blended U.S. federal and state income tax rate.")
TAX = 0.384
eb = at(pro, r"Gain on debt restructuring\(a\) \|")          # the reconciliation of Adjusted EBITDA: 9M 2013, 9M 2012, 2012, 2011, 2010
gain10 = -take(pro, eb, 5)[4]
imp = take(pro, at(pro, r"Impairment losses \|", 0, eb), 5)
impq = take(pro, at(pro, r"Impairment loss included in equity in earnings \(losses\) from unconsolidated affiliates \|", 0, eb), 5)
legal10 = 150.0
quote(pro, "Includes $150 million of legal settlement expense, including a cash payment of $75 million, for the year ended December 31, 2010.")
ins11 = 20.0
quote(pro, "In 2011, we recorded a one-time $20 million insurance recovery related to a prior year legal settlement.")
val11 = 182.0
quote(k13, "we released valuation allowances of $182 million against our deferred tax assets related to our U.S. foreign tax credits.")


def one_off(y, ni, charges, benefits, tax_benefit, eps, src, items):
    c, b = round(charges * (1 - TAX), 1), round(benefits * (1 - TAX) + tax_benefit, 1)
    core = ni + c - b
    distorted = (c > b and ni < core / 2) or (b > c and ni > 2 * core)
    return {"fy": int(y), "net_income_m": ni, "listed_charges_m": c, "listed_benefits_m": b, "items_m": items, "eps_gaap": eps, "core_m": round(core, 1),
            "distorted": distorted, "company_figure": None, "kept": not distorted and ni > 0, "source": src}


def by_company(y):
    """A year whose release publishes the figure without the special items it names: that figure is used (the ACN rule)."""
    a = YEAR[y]
    ni = {2013: N13, 2014: N14, 2015: N15, 2016: N16}[y][str(y)]
    return {"fy": y, "net_income_m": ni, "eps_gaap": a["eps_gaap"], "core_m": a["ni_adj"], "distorted": ni < a["ni_adj"] / 2 or ni > 2 * a["ni_adj"],
            "company_figure": a["eps"], "kept": True, "items_m": "the release's table of special items", "source": a["source"]}


TEST = {"2009": one_off("2009", N13["2009"], 475.0, 0, 0, E13["2009"], SID[K13], "impairment losses of $475 million (Item 6)"),
        "2010": one_off("2010", N13["2010"], legal10 + imp[4] + impq[4], gain10, 0, E13["2010"], SID[PROSP],
                        f"a ${gain10:.0f} million gain on debt restructuring; a $150 million legal settlement and ${imp[4] + impq[4]:.0f} million of impairments"),
        "2011": one_off("2011", N13["2011"], imp[3] + impq[3], ins11, val11, E13["2011"], SID[PROSP],
                        f"a release of $182 million of valuation allowances and a $20 million insurance recovery; ${imp[3] + impq[3]:.0f} million of impairments"),
        "2012": {"fy": 2012, "net_income_m": N13["2012"], "eps_gaap": E13["2012"], "core_m": YEAR[2013]["ni_adj_prior"], "distorted": False,
                 "company_figure": YEAR[2013]["eps_prior"], "kept": True, "items_m": "the release's table of special items", "source": YEAR[2013]["source"]},
        **{str(y): by_company(y) for y in (2013, 2014, 2015, 2016)}}
assert impq[3] == 141 and [TEST[str(y)]["kept"] for y in range(2009, 2017)] == [False, False] + [True] * 6, TEST
EXCL = {"2009": f"a loss, {usd(E13['2009'])} GAAP, with $475 million of impairment losses, and a loss without them; no adjusted figure is published",
        "2010": f"distorted by a one-off benefit: a ${gain10:.0f} million gain on debt restructuring against ${N13['2010']:.0f} million of net income; without the listed "
                "items the year is a loss, and no figure without them is published"}
ADJ = {"2011": E13["2011"], "2012": YEAR[2013]["eps_prior"], "2013": YEAR[2013]["eps"], "2014": YEAR[2014]["eps"], "2015": YEAR[2015]["eps"]}
QUOTED = {2013: "conversion of private company share-based compensation into stock in connection with the initial public offering",
          2014: "related to costs incurred in connection with the secondary equity offerings by certain selling stockholders",
          2015: "deferred tax benefit resulting from transactions involving the conversion of certain U.S. subsidiaries from corporations to limited liability companies",
          2016: "aggregate tax charge of $513 million incurred in the fourth quarter related to a corporate restructuring executed before the spin-offs"}
ITEMS = {2013: "the share-based compensation converted at the initial public offering, a gain on debt extinguishment, a valuation allowance released",
         2014: "share-based compensation from before the offering, gains on hotels acquired and sold, secondary offering costs",
         2015: "the gains on the Waldorf Astoria New York and Hilton Sydney sales, a $640 million deferred tax benefit, share-based compensation from before the offering",
         2016: "a $513 million tax charge of a corporate restructuring, spin-off and financing costs, tax reserves released"}
for y, t in QUOTED.items():
    quote(P[YEAR[y]["acc"]], t)

# ── the segments, taxes, cash flow ──
FEE, OWN = r"Management and franchise(\(\d\))* \|", r"Ownership(\(\d\))* \|"


def groups_at(p, y, ts=True):
    """Segment revenues, and the cost reimbursements of managed and franchised hotels, with their growth."""
    j = at(p, r"Segment revenues \|")
    lo = max(i for i in range(j) if re.match(r"(Year [Ee]nded|Year Ended|2016 \| 2015|\(in millions\)|Revenues:)", lines(p)[i]))
    f = lambda rx, a=lo: take(p, at(p, rx, 0, a), 2)[:2]
    out = [["Management and franchise", *f(FEE)], ["Ownership", *f(OWN)]] + ([["Timeshare", *f(r"Timeshare \|")]] if ts else [])
    tot = take(p, j, 2)[:2]
    assert abs(sum(x[1] for x in out) - tot[0]) <= 1 and abs(sum(x[2] for x in out) - tot[1]) <= 1, (y, out, tot)
    out.append(["Hotel cost reimbursements", *f(re.escape(MAN) + r" \|", j)])
    return [[n, a, pct(b, a)] for n, a, b in out]


def cash(p):
    i = at(p, r"Capital expenditures for property and equipment \| \(")
    o = [k for k, x in enumerate(lines(p)) if k < i and re.match(r"Net cash provided by operating activities \|", x)][-1]
    return round((take(p, o, 3)[0] + take(p, i, 3)[0]) / 1000, 4)


# ── the filings' own words ──
CYC = "The hospitality industry is cyclical and demand generally follows, on a lagged basis, key macroeconomic indicators."
FIX = "The costs of running a hotel tend to be more fixed than variable."
OTA = {K13: "A significant percentage of hotel rooms for individual guests is booked through internet travel intermediaries.",
       **{k: "A significant percentage of hotel rooms for individual guests are booked through internet travel intermediaries" for k in (K14, K15, K16)}}
SHARING = {K15: "home and apartment sharing services", K16: "home and apartment sharing services"}
THREAT = "these intermediaries may be able to obtain higher commissions, reduced room rates or other significant concessions from us or our franchisees"
quote(k13, "If such bookings increase, " + THREAT)

SHARES_NOTE = ("diluted, millions; the shares of before the December 2013 offering are those of the 9,205,128-for-1 split the 10-K applies, and the offering "
               "sold 64 million new ones")
quote(k13, "we sold 64,102,564 shares of common stock")
quote(k13, "we used the number of shares from our 9,205,128-for-1 stock split to compute earnings per share")
REV_NOTE = "total revenues, the cost reimbursements of managed and franchised hotels in, as Item 6 prints them"


def periods(eps, rev, ni, ys):
    return {y: {"issuer": "Hilton Worldwide Holdings Inc.", "start": f"{y}-01-01", "end": f"{y}-12-31", "months": 12, "revenue_m": rev[y], "net_income_m": ni[y],
                "eps_diluted": eps[y], "eps_pro_forma": None} for y in sorted(ys)}


NONE = {str(y): {"issuer": "Hilton Worldwide Holdings Inc.", "start": f"{y}-01-01", "end": f"{y}-12-31", "months": 12, "revenue_m": TP[str(y)],
                 "net_income_m": None, "eps_diluted": None, "eps_pro_forma": None} for y in range(2008, 2013)}
pfe = {}
for p in (s1a, pro):
    i = at(p, r"For the Year Ended December 31, 2012$", 0, at(p, r"Unaudited Pro Forma Condensed Consolidated Statement of Operations$"))
    pfe[p] = take(p, at(p, r"Basic and diluted \|", 0, i), 1)[0]
assert pfe[s1a] == pfe[pro] and not [x for x in lines(pro) if re.search(r"per share", x, re.I) and re.match(r"(Historical|Basic|Diluted) ", x) and re.search(r"\| 0\.38|\| 3,5", x)]
empty = {"eps_normalized": {}, "eps_gaap": {}, "eps_excluded": {}, "one_off_tests": {}, "revenue_usd_b": {}, "diluted_shares_m": {}}
vint = []
for acc, kind in ((S1A, "last amendment of the S-1"), (PROSP, "prospectus")):
    per = json.loads(json.dumps(NONE))
    per["2012"]["eps_pro_forma"] = pfe[pro]
    vint.append({"published": DAY[acc], "source": SID[acc], "kind": kind, "periods": per, **empty})


def vintage(acc, p, y, rev, eps, ni, shares, own, extra=(), **kw):
    """A 10-K's vintage: the years it reports, the company's adjusted EPS of each from the latest release that publishes it, and the years an
    older filing alone reports."""
    ys = [str(k) for k in range(2011, y + 1)]
    ex = {k: EXCL[k] for k in EXCL if k in eps}
    a = YEAR[y]
    rel_rev = {2013: T13, 2014: T14, 2015: T15, 2016: T16}[y][str(y)]
    pti = row(p, "Income before income taxes", start=at(p, r"(CONDENSED )?CONSOLIDATED STATEMENTS OF OPERATIONS$"), n=2) if acc != RECAST else \
        row(p, "Income from continuing operations before income taxes", n=2)
    norm_ = {k: kw["adj"][k] for k in ys}
    gaap = {k: kw["gaap"][k] for k in ys}
    v = {"published": DAY[acc], "source": SID[acc], "kind": kw.get("kind", "10-K"), "fy_label": f"FY{y % 100}", "also_sources": sorted({a["source"], *extra}, key=lambda s: int(s[3:])),
         "periods": periods(own["eps"], own["rev"], own["ni"], own["eps"]),
         "eps_normalized": norm_, "eps_gaap": gaap, "eps_published": kw["eps_pub"], "gaap_published": kw["gaap_pub"], "eps_excluded": ex,
         "one_off_tests": {k: TEST[k] for k in sorted({*ys, *ex})},
         "revenue_usd_b": {k: round(rev[k] / 1000, 4) for k in ys}, "diluted_shares_m": {k: shares[k] for k in ys}, "shares_published": kw["sh_pub"],
         "revenue_note": kw.get("rev_note", REV_NOTE), "shares_note": SHARES_NOTE,
         "normalization": kw["norm"], "check_year": y, "adj_net_margin": round(a["ni_adj"] / rel_rev * 100, 2),
         "prev_fy_pretax_margin": round(pti[0] / own["rev"][str(y)] * 100, 2), "prev_fy_sales_growth": pct(own["rev"][str(y - 1)], own["rev"][str(y)]),
         "groups": kw["groups"], "groups_basis": kw["groups_basis"], "fcf_b": cash(p), "fcf_label": f"FY{y % 100}",
         "words_from": kw["words_from"], "why_quotes": [quote(kw["words"], CYC), quote(kw["words"], FIX)], "ota_quote": quote(kw["words"], OTA[kw["words_acc"]])}
    if acc == K13:     # cash from two banks for loyalty points, in the year's operating cash flow
        quote(p, "we sold Hilton HHonors points to American Express Travel Related Services Company, Inc. (\"Amex\") and Citibank, N.A. (\"Citi\") for $400 million and $250 million, respectively, in cash.")
        v["fcf_note"] = "with $650 million from loyalty points sold in advance"
    if kw["words_acc"] in SHARING:
        v["sharing_quote"] = quote(kw["words"], SHARING[kw["words_acc"]])
    return v


def norm_text(y):
    t = ("diluted EPS adjusted for the special items each Q4 release names (the company's figure) from FY12, GAAP for FY11, for which none is published; "
         "FY11 passes the one-off test on the listed items summed; left out by the company: ")
    return t + "; ".join(f"FY{k % 100} {ITEMS[k]}" for k in range(2013, y + 1))


pub = lambda **k: {y[1:]: d for y, d in k.items()}
D = DAY
rel = {y: YEAR[y]["published"] for y in YEAR}
G = {y: groups_at(p, y) for y, p in ((2013, k13), (2014, k14), (2015, k15), (2016, k16))}
basis = lambda y, d: f"{y} revenues by segment, and the cost reimbursements of managed and franchised hotels ({d}); fees between segments are in"
vint.append(vintage(K13, k13, 2013, T13, E13, N13, S13, {"eps": E13, "rev": T13, "ni": N13}, [SID[PROSP]], adj=ADJ, gaap=E13,
                    eps_pub=pub(_2011=D[K13], _2012=rel[2013], _2013=rel[2013]), gaap_pub={}, sh_pub={}, norm=norm_text(2013),
                    groups=G[2013], groups_basis=basis(2013, "FY2013 10-K"), words=k13, words_acc=K13, words_from="FY2013 10-K"))
vint.append(vintage(K14, k14, 2014, T14, E14, N14, S14, {"eps": E14, "rev": T14, "ni": N14}, [YEAR[2013]["source"], SID[PROSP]], adj=ADJ, gaap=E14,
                    eps_pub=pub(_2011=D[K14], _2012=rel[2013], _2013=rel[2014], _2014=rel[2014]), gaap_pub={}, sh_pub={}, norm=norm_text(2014),
                    groups=G[2014], groups_basis=basis(2014, "FY2014 10-K"), words=k14, words_acc=K14, words_from="FY2014 10-K"))
vint.append(vintage(K15, k15, 2015, T15, E15, N15, S15, {"eps": E15, "rev": T15, "ni": N15}, [YEAR[2013]["source"], YEAR[2014]["source"], SID[PROSP]], adj=ADJ,
                    gaap=E15, eps_pub=pub(_2011=D[K15], _2012=rel[2013], _2013=rel[2014], _2014=rel[2015], _2015=rel[2015]), gaap_pub={}, sh_pub={},
                    norm=norm_text(2015), groups=G[2015], groups_basis=basis(2015, "FY2015 10-K"), words=k15, words_acc=K15, words_from="FY2015 10-K"))
SP_ADJ = {**ADJ, "2015": YEAR[2016]["eps_prior"], "2016": YEAR[2016]["eps"]}
old = [YEAR[y]["source"] for y in (2013, 2014, 2015)] + [SID[K15], SID[PROSP]]
ep16 = pub(_2011=D[K15], _2012=rel[2013], _2013=rel[2014], _2014=rel[2015], _2015=rel[2016], _2016=rel[2016])
sh16 = {**{y: S15[y] for y in ("2011", "2012", "2013")}, **S16}
shp = {y: D[K15] for y in ("2011", "2012", "2013")}
vint.append(vintage(K16, k16, 2016, {**T16, "2011": T15["2011"]}, E16, N16, sh16, {"eps": E16, "rev": T16, "ni": N16}, old, adj=SP_ADJ,
                    gaap={**E16, "2011": E15["2011"]}, eps_pub=ep16, gaap_pub={"2011": D[K15]}, sh_pub=shp,
                    norm=norm_text(2016) + ("; these figures hold Park Hotels & Resorts and Hilton Grand Vacations, spun off on 2017-01-03, and the FY17 guide does "
                                            "not ('" + quote(P[R["Q4 2016"]], "The Full Year 2017 and First Quarter 2017 outlooks include the effects of the spin-offs of Park and HGV.") + "')"),
                    groups=G[2016], groups_basis=basis(2016, "FY2016 10-K"), words=k16, words_acc=K16, words_from="FY2016 10-K"))
GR = groups_at(rec, 2016, ts=False)
vint.append(vintage(RECAST, rec, 2016, {**TR, "2011": T15["2011"]}, ER, NR, sh16, {"eps": ER, "rev": TR, "ni": NR}, old + [SID[K16]], adj=SP_ADJ,
                    gaap={**ER, "2011": E15["2011"]}, eps_pub=ep16, gaap_pub={"2011": D[K15]}, sh_pub=shp, kind="8-K recasting the FY2016 10-K",
                    norm=norm_text(2016) + ("; these figures hold Park Hotels & Resorts and Hilton Grand Vacations, as no filing to date prints a full year's adjusted EPS "
                                            "without them, and the FY17 guide does not; the GAAP figures beside them in the recast are of continuing operations"),
                    rev_note=("total revenues of continuing operations, without Park Hotels & Resorts and Hilton Grand Vacations, from 2012 (the 8-K of 2017-05-24); 2011 is "
                              "carried from the FY2015 10-K with them in, a seam as published"),
                    groups=GR, groups_basis=basis(2016, "8-K of 2017-05-24, continuing operations"), words=k16, words_acc=K16, words_from="FY2016 10-K"))
assert ER["2016"] < 0 and vint[-1]["eps_normalized"]["2016"] > 0      # the recast year is a loss under GAAP; the company's own figure is a profit
quote(rec6, "All periods presented have been restated to reflect the combined results of operations and financial position of Park Hotels & Resorts Inc. and "
            "Hilton Grand Vacations Inc. as discontinued operations")

# a Q4 release's own full year, for a date between it and its 10-K (none falls there in 2014-2017: the 10-Ks came on or a day after the release)
for x in prints:
    if x["q"] == 4:
        y = x["fy"]
        v = next(v for v in vint if v.get("check_year") == y)
        x["fy_actual"] = {"fy": y, "eps": YEAR[y]["eps"], "eps_gaap": YEAR[y]["eps_gaap"], "revenue_m": v["periods"][str(y)]["revenue_m"],
                          "diluted_shares_m": v["diluted_shares_m"][str(y)], "adj_net_margin": v["adj_net_margin"], "pretax_margin": v["prev_fy_pretax_margin"],
                          "sales_growth": v["prev_fy_sales_growth"], "one_off_test": TEST[str(y)], "excluded": False, "restates_eps": {str(y - 1): YEAR[y]["eps_prior"]},
                          "note": f"FY{y % 100} ${YEAR[y]['eps']:.2f} adjusted for special items (GAAP {usd(YEAR[y]['eps_gaap'])}), left out: {ITEMS[y]}"}

# ── rule T: the annual changes of the filings public on the first buildable date ──
m = lambda a, b: a / b * 100
yw = lambda p, head: at(p, r"RevPAR \|", 0, at(p, r"System-wide$", 0, at(p, head)))
i11 = at(pro, r"2011 \| 2010 \| \$ change \| % change$")
i12 = at(pro, r"2012 \| 2011 \| \$ change \| % change$")
i13 = at(k13, r"During the year ended December 31, 2013, we experienced occupancy increases")
rp, oc = {}, {}
for y, p, i in (("2011", pro, i11), ("2012", pro, i12), ("2013", k13, i13)):
    s = at(p, r"System-wide$", 0, i)
    a, b = lines(p)[s + 1], lines(p)[s + 3]
    assert a.startswith("Occupancy |") and b.startswith("RevPAR |"), (y, a, b)
    CHECK.setdefault(p, []).extend([a, b])
    rp[y] = pcells(b)[0]
    oc[y] = round(float(re.search(r"\| (-?[\d.]+)( \||% pts)", a[a.index("%") + 1:]).group(1)) * 100, 1)
assert rp == {"2011": 5.9, "2012": 5.7, "2013": 5.2} and oc == {"2011": 210.0, "2012": 190.0, "2013": 130.0}, (rp, oc)
chg = lambda d, lo, hi: {str(y): round((d[str(y)] / d[str(y - 1)] - 1) * 100, 2) for y in range(lo, hi + 1)}
FE, TV = {**FP, "2013": F13["2013"]}, {**TP, "2013": T13["2013"]}
rel4 = P[R["Q4 2013"]]
ae = {**ser(take(pro, at(pro, r"Adjusted EBITDA \|", 0, eb), 5)[2:5], yrs(2012, 2010)), "2013": take(rel4, at(rel4, r"Adjusted EBITDA\(1\) \|"), 4)[2]}
ex = {y: TV[y] - {**p5(MAN), "2013": row(k13, MAN, start=sel(k13), n=5)[0]}[y] for y in ("2010", "2011", "2012", "2013")}
mg = {y: ae[y] / ex[y] * 100 for y in ex}


def thresholds(vals, unit):
    v = sorted(vals.values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    f = lambda x: math.floor(x / unit + 0.5) * unit
    return {"BEAR": f(2 * v[0] - med), "BASE": f(v[0]), "BULL": f(med), "XBULL": f(v[-1])}


def rt(vals, unit, name, src):
    return {"unit": unit, "unit_name": name, "lower_is_better": False, "values": vals, "source": src, "thresholds": thresholds(vals, unit)}


rule_t = {"revpar": rt(rp, 1, "%", SID[PROSP]), "fees": rt(chg(FE, 2009, 2013), 1, "%", SID[PROSP]), "revenue": rt(chg(TV, 2009, 2013), 1, "%", SID[PROSP]),
          "occupancy": rt(oc, 10, "bp", SID[PROSP]),
          "ebitda_margin": rt({str(y): round((mg[str(y)] - mg[str(y - 1)]) * 100, 1) for y in (2011, 2012, 2013)}, 10, "bp", SID[PROSP])}

# ── dividends, repurchases, deals, the split and the distributions ──
q215, q117 = P[R["Q2 2015"]], P[R["Q1 2017"]]
dividends = [
    {"published": DAY[R["Q2 2015"]], "source": SID[R["Q2 2015"]], "quarterly": 0.07, "annual": 0.28, "note": "the first dividend",
     "quote": quote(q215, "initiated a regular quarterly cash dividend with the announcement on July 29, 2015 of a dividend of $0.07 per share")},
    {"published": DAY[R["Q1 2017"]], "source": SID[R["Q1 2017"]], "quarterly": 0.15, "annual": 0.60, "note": "the first rate after the spin-offs",
     "quote": quote(q117, "Hilton's board of directors authorized a regular quarterly cash dividend of $0.15 per share of common stock")}]
programs = [{"published": DAY[R["Q1 2017"]], "source": SID[R["Q1 2017"]], "text": "a repurchase program of up to $1 billion",
             "quote": quote(q117, "In February 2017, Hilton's board of directors authorized a stock repurchase program of up to $1 billion of the Company's common stock.")}]
sp, spd = P[SPIN], P[SPIN_DONE]
WA, SO = "Waldorf Astoria New York sale", "spin-offs of the real estate and timeshare businesses"
deals = [
    {"published": DAY[WANY], "source": SID[WANY], "deal": WA, "status": "agreed",
     "quote": quote(P[WANY], "entered into an agreement to sell the Waldorf Astoria New York for a purchase price of $1.95 billion")},
    {"published": DAY[WANY_DONE], "source": SID[WANY_DONE], "deal": WA, "status": "closed",
     "quote": quote(P[WANY_DONE], "closed the previously announced sale of the Waldorf Astoria New York to the Buyer for a purchase price of $1.95 billion")},
    {"published": DAY[R["Q4 2015"]], "source": SID[R["Q4 2015"]], "deal": SO, "status": "planned",
     "quote": quote(P[R["Q4 2015"]], "spinning off the bulk of our real estate business as a publicly traded REIT and by spinning our timeshare business as a separate publicly traded company")},
    {"published": DAY[SPIN], "source": SID[SPIN], "deal": SO, "status": "approved",
     "quote": quote(sp, "a distribution of one share of Park common stock for each five shares of Hilton common stock and one share of HGV common stock for each 10 shares of Hilton common stock")},
    {"published": DAY[SPIN_DONE], "source": SID[SPIN_DONE], "deal": SO, "status": "closed",
     "quote": quote(spd, "the Company completed the previously announced separation of its business into three independent, publicly traded companies")}]
EFF = "2017-01-04"
quote(spd, "The Common Stock began trading on a reverse split-adjusted basis on the NYSE at the opening of trading on January 4, 2017.")
quote(spd, "converted every three shares of the Company’s issued and outstanding Common Stock or shares held in treasury into one share of Common Stock")
quote(spd, "Hilton stockholders received one share of Park common stock for every five shares of Hilton common stock held at the close of business on the Record Date "
           "and one share of HGV common stock for every ten shares of Hilton common stock held at the close of business on the Record Date")
splits = [{"published": DAY[SPIN], "source": SID[SPIN], "ratio": 1 / 3, "ratio_text": "1-for-3 reverse split", "effective": EFF, "completed_source": SID[SPIN_DONE],
           "quote": quote(sp, "Every three shares of Hilton will be automatically combined into one share of Hilton common stock")}]
distributions = [{"published": DAY[SPIN], "source": SID[SPIN], "effective": EFF, "completed_source": SID[SPIN_DONE], "kind": "spin-off",
                  "name": "Park Hotels & Resorts and Hilton Grand Vacations", "yahoo_ratio": [1000, 2052], "split_ratio": 1 / 3,
                  "shares_per_old_share": {"Park Hotels & Resorts (PK)": 0.2, "Hilton Grand Vacations (HGV)": 0.1},
                  "note": ("one Park share for every five and one HGV share for every ten Hilton shares held on 2016-12-15, distributed on 2017-01-03 before the "
                           "1-for-3 reverse split of the same evening; Yahoo books the two together as one 1000:2052 split on 2017-01-04: the reverse split (1:3) times the "
                           "distributions (3000:2052, x1.462). From that date the distributions' part is undone for the days before it, so each earlier price is the price as "
                           "traded, times three for the reverse split; per-share facts published before it are times three too, and the history keeps the two "
                           "businesses until a filing restates it (the HON, DHR and MMM rule)")}]

# ── the themes ──
NOT = {"CLOUD": "out of scope: its scope names on-premise hardware, storage, databases and data-center outsourcing, and Hilton runs hotels",
       "ECOMMERCE": "out of scope: its scope names physical retail, malls, grocery and distribution; the online threat this 10-K names is internet travel intermediaries, "
                    "a cost of selling the same rooms",
       "STREAMING": "out of scope: its scope names linear TV networks and pay-TV bundles, and the 10-K has no word 'streaming'",
       "ENERGY_TRANSITION": "out of scope: its scope names oil, gas and coal reserves and refining"}
theme_reads = []
for acc, y in ((K13, 2013), (K14, 2014), (K15, 2015), (K16, 2016)):
    text = " ".join(lines(P[acc])).lower()
    assert "streaming" not in text and "decarboni" not in text and "generative" not in text
    for th, w in NOT.items():
        theme_reads.append({"theme": th, "published": DAY[acc], "source": SID[acc], "doc": f"FY{y} 10-K", "reading": w})

listing = {"first_trading_day": "2013-12-12", "exchange": "NYSE", "symbol": "HLT", "source": SID[PROSP], "published": DAY[PROSP],
           "quote": quote(pro, "Our common stock has been approved for listing on the New York Stock Exchange, or NYSE, under the symbol “HLT.”"),
           "no_market_quote": quote(pro, "Prior to this offering there has been no public market for our common stock."),
           "price_quote": quote(pro, "The initial public offering price per share is $20.00 per share."), "pro_forma_eps_2012": pfe[pro]}
adds_nothing = [
    "S-1 of 2013-09-12 and its amendments No. 1 to 3 (superseded by No. 4 and the prospectus)",
    "8-K 2013-12-17 (the offering completed), 8-K 2014-02-24, 2015-05-14, 2015-08-10, 2015-09-18, 2015-09-24, 2017-03-01, 2017-05-26, 2017-09-01, 2017-09-26 (officers, directors, pay)",
    "8-K 2014-07-03 (controlled company, notes), 2014-12-08 (notes), 2015-05-08, 2016-05-06, 2016-10-07 (votes; the last approves reverse split ratios of 1-for-2 to 1-for-4 to choose from)",
    "8-K 2016-06-02 (the Form 10s of the two spin-offs filed), 2016-08-02, 2016-08-08, 2016-08-12, 2016-08-18, 2016-09-23, 2016-10-14, 2016-11-14, 2016-11-23 (loans and notes)",
    "8-K 2016-10-24 (Blackstone sells 25% of the shares to HNA at $26.25: holders' shares, no company figure)",
    "8-K 2016-12-08 (the investor day's press release: capital return that 'could total $3.0 to $4.5 billion between 2017 and 2019', no guide of a year's revenue, EPS or fees; the slides are not filed)",
    "8-K 2017-03-13 (pro forma statements), 2017-03-17, 2017-03-22, 2017-06-12, 2017-10-02 (by-laws, notes, sales by Blackstone), 2017-07-26 on other events, 2017-11-17 (by-laws)",
    "the 10-Qs beyond the Q1 2014 share count: the releases carry every figure the models use"]
sheet = {
    "_doc": "Dated fact sheet for HLT (Hilton Worldwide Holdings Inc.), generated by retro/generators/hlt/gen_hlt.py from the filings; every value "
            "carries its source and publication date. Rules and calls: retro/README.md, \"HLT\". Never edit by hand; a later batch appends with "
            "its own generator.",
    "ticker": "HLT", "company": "Hilton Worldwide Holdings Inc.",
    "price_basis": "the close as traded on the day; from 2017-01-04 the days before it are times three for the 1-for-3 reverse split",
    "series_start": "2013-12-12", "listing": listing, "sources": SOURCES, "history_vintages": vint, "restatements": [], "prints": prints,
    "guide_words": [], "guides": [], "dividends": dividends, "buyback_programs": programs, "events": [], "splits": splits, "distributions": distributions,
    "company_names": [], "theme_reads": theme_reads, "deals": deals, "adds_nothing": adds_nothing, "rule_t": rule_t,
    "rule_t_sources": [SID[PROSP], SID[R["Q4 2013"]], SID[K13]]}
out = A.out or os.path.join(REPO, "retro", "facts", "HLT.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(sheet, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_hlt.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({p: sorted(set(v)) for p, v in CHECK.items()}, fh, ensure_ascii=False, indent=1)
print(f"{out}: {len(SOURCES)} sources, {len(vint)} vintages, {len(prints)} prints; {ck}: {sum(len(set(v)) for v in CHECK.values())} strings")
