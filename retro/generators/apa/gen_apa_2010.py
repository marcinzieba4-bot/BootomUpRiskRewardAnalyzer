#!/usr/bin/env python3
"""Extend retro/facts/APA.json with 2010-2013 (filings that count from 2010-01-01 to 2013-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_apa.py: each raw figure is read from its own row by label (the row text is kept in the fact), every rate,
margin and change is computed, every quotation is asserted present in its own filing word for word, and a verbatim checklist is written. No
filing after 2013-12-31 is cited. The downloads (keep them outside the repository):

    python3 retro/tools/edgar.py index 6769 <dir>
    python3 retro/tools/edgar.py fetch 6769 <dir> --from 2010-01-01 --to 2014-01-10 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A

    python3 -I retro/generators/apa/gen_apa_2010.py --filings <dir> [--facts-in <2008-2009 sheet>] [--out retro/facts/APA.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_apa_2010.json

--facts-in is the 2008-2009 sheet gen_apa.py writes; without it the sheet on disk is cut back to its facts of 2008-2009. Either way its
SHA-256 must be the committed 2008-2009 sheet's.
"""
import argparse
import copy
import datetime as dt
import glob
import hashlib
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
_ap.add_argument("--out", default=os.path.join(REPO, "retro", "facts", "APA.json"))
_ap.add_argument("--check", action="store_true", help="compare with the sheet on disk, write nothing")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT, OLD_END = "2010-01-01", "2013-12-31", "2009-12-31"
OLD_SHA = "8d97c644f59f4c4a225da035b6387213c7159bcafac66b8048ca029aeafce49c"
CIK, NAME = 6769, "Apache Corporation"
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("APA")
off = chart["meta"]["gmtoffset"]
_q = chart["indicators"]["quote"][0]
PX = {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(): (h, l) for t, h, l in zip(chart["timestamp"], _q["high"], _q["low"])
      if h is not None}
TDAYS = sorted(PX)
LISTS = ("history_vintages", "prints", "guides", "dividends", "listings", "events", "splits", "distributions", "company_names")
dump = lambda o: json.dumps(o, ensure_ascii=False, indent=1) + "\n"


def cut_back(f):
    """The sheet with the facts published by OLD_END only."""
    f = copy.deepcopy(f)
    f["sources"] = {k: s for k, s in f["sources"].items() if s["published"] <= OLD_END}
    for k in LISTS:
        f[k] = [x for x in f[k] if x["published"] <= OLD_END]
    f.pop("deals", None)
    f["price_check_pct"] = {k: v for k, v in f["price_check_pct"].items() if int(k[2:6]) <= 2008}
    return f


old = cut_back(json.load(open(A.facts_in or A.out, encoding="utf-8")))
assert hashlib.sha256(dump(old).encode()).hexdigest() == OLD_SHA, "the 2008-2009 facts differ from the committed 2008-2009 sheet"
f = copy.deepcopy(old)
CHECK, TEXT, LAST_ROW = {}, {}, []


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def text(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            raw = fh.read()
        TEXT[p] = (re.sub(r"\s+", " ", raw), raw.split("\n"))
    return TEXT[p]


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    assert re.sub(r"\s+", " ", s) in text(p)[0], (p, s[:140])
    CHECK.setdefault(p, []).append(s)
    return s


def num(t):
    t = t.replace(",", "").replace("$", "").strip()
    if t in ("—", "--", "–", "-"):
        return 0.0
    v = float(t.strip("()"))
    return -v if t.startswith("(") else v


NUM = re.compile(r"^\$?\s*\(?\$?[\d,]*\.?\d+\)?$|^[—–-]$")


def rows_of(p, label, after=None):
    lines, i0 = text(p)[1], 0
    if after:
        i0 = next(i for i, x in enumerate(lines) if re.search(after, x)) + 1
    return [x for x in lines[i0:] if "|" in x and re.fullmatch(label, x.split("|")[0].strip())]


def figures(p, x, n, skip=1):
    x = re.sub(r"\s+", " ", x).strip()
    v = [num(c) for c in (c.strip() for c in x.split("|")[skip:]) if NUM.match(c)]
    assert len(v) == n, (os.path.basename(p), x, v, n)
    CHECK.setdefault(p, []).append(x)
    LAST_ROW.append(x)
    return v


def row(p, label, n, after=None, nth=0):
    """The n figures of the nth row whose first cell matches `label` after the line matching `after` (percent changes dropped)."""
    hits = rows_of(p, label, after)
    assert len(hits) > nth, (os.path.basename(p), label, after)
    return figures(p, hits[nth], n)


def total(p, n, after):
    """The first row without a label (its first cell is a figure) after the line matching `after`: a statement's total line."""
    lines = text(p)[1]
    i0 = next(i for i, x in enumerate(lines) if re.search(after, x)) + 1
    return figures(p, next(x for x in lines[i0:] if "|" in x and NUM.match(x.split("|")[0].strip())), n, 0)


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): at or after 16:00 ET, the next trading day."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, " + ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session")
    assert START <= day <= CUT, acc
    return day, when


def src(acc, title, supports):
    sid = f"AP{max(int(k[2:]) for k in f['sources']) + 1}"
    day, when = pub(acc)
    f["sources"][sid] = {"published": day, "filed": when, "title": title,
                         "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


sp = lambda s: f["sources"][s]["published"]  # noqa: E731
pct1 = lambda a, b: round((b / a - 1) * 100, 1) + 0.0          # + 0.0: no "-0.0"
usd = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"
mil = lambda v: f"${v:,.0f}M" if v >= 0 else f"$({-v:,.0f})M"
DAYS = lambda y, q: (dt.date(y + (q == 4), q * 3 % 12 + 1, 1) - dt.date(y, q * 3 - 2, 1)).days  # noqa: E731
YEAR = lambda y: (dt.date(y + 1, 1, 1) - dt.date(y, 1, 1)).days  # noqa: E731

# ── the quarterly prints: the earnings releases (8-K exhibit 99.1), each figure against the year-ago quarter as the release shows it ──
PR = []
NEXT = {1: "Q2 print (around the end of July)", 2: "Q3 print (around the start of November)", 3: "Q4 and full-year print (mid-February)",
        4: "Q1 print (around the start of May)"}
OPS = r"^REVENUES AND OTHER:"
FXL = r"(Foreign currency|Unrealized foreign currency) fluctuation impact on deferred tax expense"
E = "EX-99.1__*.rows.txt"


def prt(acc, q, fy, fya=None):
    p, quarter = path(acc, E), f"Q{q} {fy}"
    n = 2 if q == 1 else 4
    sid = src(acc, f"Apache {quarter} results (8-K exhibit 99.1)", f"{quarter}: revenues, production, lease operating expenses, pre-tax income, diluted EPS, cash and debt")
    day, when = sp(sid), f["sources"][sid]["filed"]
    m_ = re.search(r"H(?:ouston|OUSTON), (\w+)\.? (\d+), (\d{4}) ?[—–]", text(p)[0])
    assert m_ and int(m_[3]) == fy + (q == 4), (acc, "release date")
    unit = 1e3 if "(In thousands, except per share data)" in text(p)[0] else 1.0      # thousands to the Q3 2010 release, then millions
    assert (unit == 1.0) == ("(In millions, except per share data)" in text(p)[0]), (acc, "one unit")
    k0 = len(LAST_ROW)
    M = lambda v: [round(x / unit, 6) for x in v]  # noqa: E731
    oil, gas, ngl, boed = (row(p, "Total", n, after=x) for x in (r"^OIL VOLUME", r"^NATURAL GAS VOLUME", r"^NGL VOLUME", r"^BOE per day"))
    rate = lambda i: round((oil[i] + ngl[i] + gas[i] / 6) / 1000, 3)          # thousand Boe a day, gas at 6,000 cubic feet a barrel
    assert all(abs(rate(i) * 1000 - boed[i]) < 3 for i in range(n)), (quarter, "the release's own total")
    rev = M(total(p, n, r"^Oil and gas production revenues"))
    loe, pt = M(row(p, "Lease operating expenses", n, after=OPS)), M(row(p, r"INCOME( \(LOSS\))? BEFORE INCOME TAXES", n, after=OPS))
    e = row(p, "Diluted", n, after=r"^NET INCOME( \(LOSS\))? PER COMMON SHARE")
    inc = M(row(p, r"INCOME( \(LOSS\))? ATTRIBUTABLE TO COMMON STOCK", n, after=OPS))
    sh = M(row(p, "DILUTED SHARES OUTSTANDING", n) if rows_of(p, "DILUTED SHARES OUTSTANDING") else
           row(p, "Diluted", n, after=r"^WEIGHTED.AVERAGE NUMBER OF COMMON ?SHARES OUTSTANDING"))
    pref = M(row(p, "Preferred stock dividends", n, after=OPS)) if rows_of(p, "Preferred stock dividends", after=OPS) else [0.0] * n
    assert all(min(abs(inc[i] / sh[i] - e[i]), abs((inc[i] + pref[i]) / sh[i] - e[i])) < 0.02 for i in range(n)), (quarter, inc, pref, sh, e)
    cash = M(row(p, "Cash and Cash Equivalents", 2))[0]
    if rows_of(p, "Short-term Investments"):
        cash += M(row(p, "Short-term Investments", 2))[0]
    debt, std = M(row(p, "Long-Term Debt", 2))[0], M(row(p, r"Short-[Tt]erm Debt", 2))[0]
    DVL = r"Derivative instrument gains \(losses\), net"       # a line of its own from the Q2 2013 release
    dv = M(row(p, DVL, n, after=OPS)) if rows_of(p, DVL, after=OPS) else None
    assert bool(dv) == (fy == 2013 and q > 1), quarter
    a = row(p, r"Adjusted Earnings Per Share ?[—–‑-] ?Diluted \(Non-GAAP\)", n) if fy > 2010 else \
        row(p, "Diluted", n, after=r"^Adjusted Earnings Per Share \(Non-GAAP\)")
    assert all(x != 0 for x in row(p, FXL, n)[:2]), quarter
    days, days0 = DAYS(fy, q), DAYS(fy - 1, q)
    b, b0 = round(rate(0) * days / 1000, 4), round(rate(1) * days0 / 1000, 4)
    m, m0 = pt[0] / rev[0] * 100, pt[1] / rev[1] * 100
    u, u0 = loe[0] / b, loe[1] / b0
    g = pct1(e[1], e[0]) if e[1] > 0 else round((e[0] - e[1]) / abs(e[1]) * 100 + 0.0, 1)
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "release": f"{m_[1][:3]} {m_[2]}", "release_time": when, "source": sid,
         "raw": {"rev_m": rev[0], "rev_prior_m": rev[1], "pretax_m": pt[0], "pretax_prior_m": pt[1], "boe_d": rate(0), "boe_d_prior": rate(1), "days": days,
                 "days_prior": days0, "boe_mm": b, "boe_prior_mm": b0, "loe_m": loe[0], "loe_prior_m": loe[1]}, "rows": LAST_ROW[k0:],
         "sales_b": round(rev[0] / 1000, 3), "sales_pct": pct1(rev[1], rev[0]), "boe_pct": pct1(rate(1), rate(0)), "loe_boe": round(u, 2),
         "loe_pct": pct1(u0, u), "pretax_margin": round(m + 0.0, 2), "pretax_margin_prior": round(m0 + 0.0, 2),
         "margin_bp": round((m - m0) * 100 + 0.0, 1), "eps_q": e[0], "eps_q_prior": e[1], "eps_pct": g, "diluted_shares_m": sh[0],
         "shares_label": "diluted shares", "cash_b": round(cash / 1000, 3), "debt_note": f"long-term debt ${debt / 1e3:.3f}B and short-term debt ${std / 1e3:.3f}B",
         "rev_note": f"revenues ${rev[0]:,.0f}M vs ${rev[1]:,.0f}M a year earlier"
                     + (f", with derivative instrument gains or losses of {mil(dv[0])} vs {mil(dv[1])} in them" if dv else ""),
         "boe_note": f"production {rate(0):.1f} thousand Boe a day vs {rate(1):.1f}", "loe_note": f"lease operating expenses ${loe[0]:,.0f}M, ${u:.2f} a Boe vs ${u0:.2f}",
         "eps_note": f"GAAP diluted EPS {usd(e[0])} vs {usd(e[1])}", "next_print": NEXT[q],
         "adj_note": f"the company's 'adjusted earnings' of {usd(a[0])} a diluted share vs {usd(a[1])}, which leave out foreign currency effects on deferred taxes in both quarters"}
    if dv:
        d["raw"].update(deriv_m=dv[0], deriv_prior_m=dv[1])
    if fya:
        assert q == 4
        fl, B, B0 = f"FY{fy % 100:02d}", rate(2) * YEAR(fy) / 1000, rate(3) * YEAR(fy - 1) / 1000
        cur, dfd = (M(row(p, rf"{w} income tax provision( \(benefit\))?", 4, after=OPS))[2] for w in ("Current", "Deferred"))
        cf, tx = M(row(p, "Net cash provided by operating activities", 4))[2], cur + dfd
        if fy == 2009:
            cx = sum(M(row(p, f"{w} exploration and development", 4))[2] for w in ("North America", "International"))
            cxt = "exploration and development costs incurred"
        else:
            cx, cxt = M(row(p, r"Capital Expenditures, excluding [Aa]cquisitions.*", 4))[2], "capital expenditures"
        c, c0 = loe[2] / B, loe[3] / B0
        y = {"fy": fy, "fy_label": fl, "eps": e[2], "revenue_usd_b": round(rev[2] / 1000, 6), "diluted_shares_m": sh[2],
             "margin": round(pt[2] / rev[2] * 100, 2), "margin_note": f"{fl} income before income taxes {mil(pt[2])} / revenues ${rev[2]:,.0f}M ({quarter} release)",
             "tax_rate": round(tx / pt[2], 4), "tax_note": f"{fl} income taxes {mil(tx)} / pre-tax {mil(pt[2])} ({quarter} release)",
             "sales_growth": pct1(rev[3], rev[2]), "boe": round(B, 1), "boe_pct": pct1(B0, B), "loe": round(c, 2), "loe_pct": pct1(c0, c), "cash_b": d["cash_b"],
             "fcf_b": round((cf - cx) / 1000, 3), "fcf_note": f"operating cash flow ${cf:,.0f}M less {cxt} ${cx:,.0f}M, acquisitions apart ({quarter} release)",
             "note": fya["note"]}
        assert (e[2], round(inc[2])) == (fya["eps"], fya["net"]), (quarter, e[2], inc[2])
        items = 0.0
        for lab, v in fya["items"]:
            got = M(row(p, lab, 4))[2]
            assert round(got) == v, (quarter, lab, got)
            items += got
        if e[2] <= 0:
            y["eps_excluded"] = fya["excl"]
        else:                                     # the AAPL FY2002 test and its AVGO mirror on the release's own listed after-tax one-offs
            ratio = inc[2] / (inc[2] + items)
            assert 0.5 < ratio < 2 and round(items) == fya["sum"], (quarter, ratio, items)
            print(quarter, "one-offs", items, "income", inc[2], "share of the income without them", round(ratio, 4))
        d["rows"] = LAST_ROW[k0:]
        d["fy_actual"] = y
    PR.append(d)
    return p, sid


EXCL09 = ("a loss: $(0.87) a diluted share after a full cost write-down of $2,818M before tax and $1,981M after tax; the Q4 2009 release's $5.59 of 'adjusted "
          "earnings' also leaves out the foreign currency effect on deferred taxes, listed for 2008 as well, so no figure excludes only the one-offs (the PEP "
          "core-earnings rule); its own days leave the P/E window")
WD, MA = r"Additional depletion, net of tax", r"Merger, acquisitions (and|&) transition( costs)?, net of tax"
N10 = "GAAP diluted EPS $8.46; the one-offs the release lists, $120M of merger, acquisition and transition costs after tax, are small beside $3,000M of income"
N11 = ("GAAP diluted EPS $11.47; the one-offs the release lists (a U.K. tax-rate rise of $218M, an impairment of $60M and merger costs of $13M after tax, and a deferred tax "
       "benefit of $75M) net to $216M beside $4,508M of income")
N12 = ("GAAP diluted EPS $4.92; the one-offs the release lists come to $1,790M after tax (oil and gas property write-downs $1,427M, deferred tax adjustments $226M, U.K. income tax "
       "$118M and merger costs $19M) against $1,925M of income: less than the income, which is 52% of the year without them, so the year passes the AAPL FY2002 test by a "
       "narrow margin and stays at GAAP")
P409, S409 = prt("0000950123-10-013973", 4, 2009, {"eps": -0.87, "net": -292, "items": [(WD, 1981)], "excl": EXCL09, "note": "a loss, excluded"})
quote(P409, "For the year ending Dec. 31, Apache reported adjusted earnings of $1.9 billion or $5.59 per share compared with $3.8 billion or $11.22 per share in 2008.")
assert row(P409, "Additional", 4)[2] == 2818161
P110, S110 = prt("0000950123-10-040179", 1, 2010)
P210, S210 = prt("0000950123-10-066579", 2, 2010)
P310, S310 = prt("0000950123-10-100611", 3, 2010)
P410, S410 = prt("0000950123-11-014991", 4, 2010, {"eps": 8.46, "net": 3000, "items": [(MA, 120)], "sum": 120, "note": N10})
P111, S111 = prt("0000950123-11-040625", 1, 2011)
P211, S211 = prt("0000950123-11-072644", 2, 2011)
P311, S311 = prt("0000950123-11-094644", 3, 2011)
P411, S411 = prt("0001193125-12-064566", 4, 2011, {"eps": 11.47, "net": 4508, "sum": 216, "note": N11, "items": [
    ("U.K. tax rate increase impact", 218), ("Oil and gas asset impairment of Chile, net of tax", 60), (MA, 13), ("Deferred tax adjustments", -75)]})
P112, S112 = prt("0001193125-12-207038", 1, 2012)
P212, S212 = prt("0001193125-12-330738", 2, 2012)
P312, S312 = prt("0001193125-12-445600", 3, 2012)
P412, S412 = prt("0001193125-13-058151", 4, 2012, {"eps": 4.92, "net": 1925, "sum": 1790, "note": N12, "items": [
    ("Canada and other oil & gas property write-down, net of tax", 1427), ("Deferred tax adjustments", 226), ("U.K. income tax adjustments", 118), (MA, 19)]})
P113, S113 = prt("0001193125-13-209353", 1, 2013)
P213, S213 = prt("0001193125-13-314132", 2, 2013)
P313, S313 = prt("0001193125-13-431752", 3, 2013)
Q = {p["quarter"]: p for p in PR}
assert (Q["Q4 2010"]["raw"]["boe_d_prior"], Q["Q1 2010"]["raw"]["boe_d_prior"]) == (Q["Q4 2009"]["raw"]["boe_d"], 548.279)
f["prints"] += PR

# ── history vintages: the FY2009-FY2012 10-Ks, the ten fiscal years to the latest one, each year from the latest filing that reports it ──
prev = f["history_vintages"][-1]
WHY1 = ("Apache Corporation, a Delaware corporation formed in 1954, is an independent energy company that explores for, develops and produces natural gas, crude oil and natural "
        "gas liquids.", "Apache Corporation, a Delaware corporation formed in 1954, is an independent energy company that explores for, develops, and produces natural gas, "
        "crude oil, and natural gas liquids.")
WHY2 = ("The Company’s revenues, earnings, cash flow, capital investments and, ultimately, future rate of growth are highly dependent on the prices we receive for our crude oil, "
        "natural gas and NGLs", "The Company’s revenues, earnings, cash flow, capital investments, and, ultimately, future rate of "
        "growth are highly dependent on the prices we receive for our crude oil, natural gas, and NGLs")
MARKS = ("the releases' 'adjusted earnings' leave out the foreign currency effect on deferred tax expense in each period shown as well, so they do not exclude only one-offs and "
         "GAAP stands (the PEP core-earnings rule)")
EXCL08 = prev["eps_excluded"]["2008"].replace("excluded as the latest year, its own days", "excluded, its own days")
assert EXCL08 != prev["eps_excluded"]["2008"] and MARKS in prev["normalization"]
ITEM = {2001: "impairments of $65M in 2001", 2002: "impairments of $20M in 2002", 2004: "a $71M litigation provision in 2004", 2006: "a $174M gain on the sale of the China "
        "business in 2006", 2010: "merger, acquisition and transition costs of $183M in 2010"}


def vintage(acc, fy, w1, w2):
    global prev
    p, k, fl, y, y0 = path(acc, "10-K__*.rows.txt"), f"FY{fy}", f"FY{fy % 100:02d}", str(fy), str(fy - 1)
    sid, q4 = src(acc, f"{NAME} {k} 10-K", f"history vintage {k} ({fy - 9}-{fy}); the dividend; the 'why'"), Q[f"Q4 {fy}"]
    a, unit = q4["fy_actual"], 1e3 if fy == 2009 else 1.0
    M = lambda v: [round(x / unit, 6) for x in v]  # noqa: E731
    low = text(p)[0].lower()
    assert not re.search(r"cyclical|commodity business", low) and "cloud" not in low, k
    SEL = r"^ITEM 6\. ?\|"
    yrs = [str(fy - i) for i in range(5)]
    rev5, eps5 = M(row(p, "Total revenues", 5, after=SEL)), row(p, "Diluted", 5, after=r"^Income Statement Data")
    sh3 = M(row(p, r"Income( \(loss\))? attributable to common stock, including assumed conversions", 9)[1::3])
    o = {}
    for name, new, was in (("eps_normalized", dict(zip(yrs, eps5)), "eps_sources"), ("revenue_usd_b", {t: round(x / 1e3, 6) for t, x in zip(yrs, rev5)}, "revenue_sources"),
                           ("diluted_shares_m", dict(zip(yrs, sh3)), "shares_sources")):
        o[name], o[was] = {}, {}
        for t in map(str, range(fy - 9, fy + 1)):
            if t in new:
                o[name][t], o[was][t] = new[t], sid
            elif t in prev[name]:
                o[name][t], o[was][t] = prev[name][t], prev[was][t]
    ex = {}
    for t, val, why in (("2008", 2.09, EXCL08), ("2009", -0.87, EXCL09)):
        if t in dict(zip(yrs, eps5)):
            assert o["eps_normalized"].pop(t) == val, (fy, t)
            o["eps_sources"].pop(t)
        ex[t] = why
    assert set(o["eps_normalized"]) | set(ex) == {str(t) for t in range(fy - 9, fy + 1)}, (fy, o["eps_normalized"])
    for t in o["eps_normalized"]:                 # no year is restated by a later 10-K
        assert t not in prev["eps_normalized"] or prev["eps_normalized"][t] == o["eps_normalized"][t], (fy, t)
    assert eps5[0] == a["eps"] and abs(rev5[0] - a["revenue_usd_b"] * 1e3) < 0.001 and sh3[0] == a["diluted_shares_m"], (fy, eps5, rev5, sh3)
    PTX = r"INCOME( \(LOSS\))? BEFORE INCOME TAXES"
    pt = M(row(p, PTX, 3))[0]
    tx = sum(M(row(p, rf"{w} income tax provision( \(benefit\))?", 3))[0] for w in ("Current", "Deferred"))
    cf = M(row(p, "NET CASH PROVIDED BY OPERATING ACTIVITIES", 3))[0]
    cx = -(M(row(p, "Additions to oil and gas property", 3))[0] + M(row(p, "Additions to (gas )?gathering, transmission,? and processing facilities", 3))[0])
    ca = M(row(p, r"CASH AND CASH EQUIVALENTS AT END OF (YEAR|PERIOD)", 3))[0]
    g = {}
    for lab, h in (("Oil", r"^(Total )?(Crude )?Oil Revenues"), ("Natural gas", r"^(Total|Natural) Gas Revenues"), ("Natural gas liquids", r"^(Natural Gas Liquids|NGLs?).*Revenues ?:?( |\|)*$")):
        r_ = rows_of(p, r"Total ?(\(\d\))?", after=h)[0]
        v = [num(c.strip()) for c in r_.split("|")[1:] if NUM.match(c.strip())]
        assert len(v) == 3, (k, r_)
        x = re.sub(r"\s+", " ", r_).strip()
        CHECK.setdefault(p, []).append(x)
        g[lab] = (v[0], v[1])
    pr = M(row(p, "Oil and gas production revenues", 3))
    assert abs(sum(v[0] for v in g.values()) - pr[0]) < 1.6 and abs(sum(v[1] for v in g.values()) - pr[1]) < 1.6, (k, g, pr)
    g["Other revenues"] = (round(rev5[0] - pr[0], 3), round(rev5[1] - pr[1], 3))
    vol = [row(p, r"Total ?(\(\d\))?", 3, after=h) for h in (r"^Oil Volume", r"^Natural Gas Volume", r"^(NGL|Natural Gas Liquids \(NGL\)) Volume")]
    B = [round((vol[0][i] + vol[2][i] + vol[1][i] / 6) * YEAR(fy - i) / 1e6, 4) for i in range(2)]
    lb = row(p, "Lease operating (expenses|costs)", 6)[3:]
    assert round(B[0], 1) == a["boe"] and abs(lb[0] - a["loe"]) < 0.011, (k, B, a["boe"], lb, a["loe"])
    kept = [s for t, s in ITEM.items() if fy - 9 <= t <= fy]
    tests = [s for t, s in ((2011, "2011's one-offs net to $216M after tax beside $4,508M of income (Q4 2011 release)"), (2012, "2012: " + N12.split("; ", 1)[1] + " (Q4 2012 release)")) if t <= fy]
    order = [sid] + [s for w in ("eps_sources", "revenue_sources", "shares_sources") for s in reversed(list(o[w].values()))]
    vv = {"company": NAME, "exchange": "NYSE", "business_line": prev["business_line"], "margin_signal_name": prev["margin_signal_name"], **o, "eps_excluded": ex,
          "eps_first_excluded": {}, "published": sp(sid), "sources": list(dict.fromkeys(order)),
          "note_sources": list(dict.fromkeys(["AP18", S409] + [Q[f"Q4 {t}"]["source"] for t in range(2010, fy + 1)])), "fy_label": fl, "pe_window_start": None,
          "prev_fy_margin": round(pt / rev5[0] * 100, 2), "prev_fy_margin_note": f"{fl} income before income taxes {mil(pt)} / total revenues ${rev5[0]:,.0f}M ({k} 10-K)",
          "tax_rate": round(tx / pt, 4), "tax_note": f"{fl} provision for income taxes {mil(tx)} / pre-tax {mil(pt)} ({k} 10-K)",
          "prev_fy_sales_growth": pct1(rev5[1], rev5[0]), "prev_fy_boe": round(B[0], 1), "prev_fy_boe_pct": pct1(B[1], B[0]), "prev_fy_loe": lb[0],
          "prev_fy_loe_pct": pct1(lb[1], lb[0]), "franchise_source": f"{k} 10-K", "cash_b": round(ca / 1e3, 3), "fcf_b": round((cf - cx) / 1e3, 3), "fcf_label": fl,
          "fcf_note": f"operating cash flow ${cf:,.0f}M less additions to oil and gas property and to gathering, transmission and processing facilities ${cx:,.0f}M ({k} 10-K)",
          "groups": [[lab, round(v[0] / 1e3, 6), pct1(v[1], v[0]) if v[1] > 0 else round((v[0] - v[1]) / abs(v[1]) * 100 + 0.0, 1)] for lab, v in g.items()], "groups_basis": f"{fl} revenues by product ({k} 10-K)",
          "kind": "DURABLE", "why": f"'{quote(p, w1)}' '{quote(p, w2)}' (the {k} 10-K's own words; it does not call its business or its markets cyclical, so DURABLE, the MU rule)",
          "normalization": "GAAP diluted EPS before the cumulative effect of accounting changes, on the shares after the 2-for-1 split of January 2004, each year from the latest "
          f"filing that reports it so; {MARKS}; the kept years' listed items are small against their income: {', '.join(kept)}" + "".join("; " + s for s in tests)}
    if fy >= 2011:
        vv["cloud_words"] = f"the {k} 10-K does not contain the word 'cloud'"
    f["history_vintages"].append(vv)
    prev = vv
    return p, sid


K09, S09 = vintage("0000950123-10-018311", 2009, WHY1[0], WHY2[0])
K10, S10 = vintage("0000950123-11-019900", 2010, WHY1[0], WHY2[0])
K11, S11 = vintage("0001193125-12-086217", 2011, WHY1[1], WHY2[1])
K12, S12 = vintage("0001193125-13-085083", 2012, WHY1[1], WHY2[0])

# ── the outlooks in numbers (display only) ──
VOL = "a volume, no input of method r2 (the XOM production rule)"
assert VOL == f["guides"][-1]["unused"]


def outlook(sid, p, doc, fy, s):
    f["guides"].append({"fy": fy, "published": sp(sid), "source": sid, "doc": doc, "display": quote(p, s), "unused": VOL})


outlook(S409, P409, "Q4 2009 release", 2010, "In 2010, we anticipate continued growth of 5 to 10 percent as we ramp up drilling activity across our portfolio and commence production from "
        "earlier discoveries.")
outlook(S110, P110, "Q1 2010 release", 2010, "As they are closed, production from the Mariner and Devon transactions will add to Apache’s previously announced forecast of 5-10 percent "
        "production growth.")
outlook(S310, P310, "Q3 2010 release", 2010, "In December, after the acquisition activity is expected to be completed, we forecast production to exceed 775,000 boe per day, or 35 percent "
        "above the December 2009 level")
outlook(S10, K10, "FY2010 10-K", 2011, "Based on the current capital spending budget and the acquisitions completed during 2010, Apache expects to increase overall production in 2011 "
        "between 13 percent and 17 percent from full-year 2010 production levels.")
outlook(S411, P411, "Q4 2011 release", 2012, "Based on our current capital program, we anticipate production will increase in the range of 7-13 percent in 2012.")
outlook(S112, P112, "Q1 2012 release", 2012, "Apache confirmed its projected 2012 production growth forecast of 7 percent to 13 percent from full-year 2011 production levels, after "
        "adjusting for 2011 divestitures.")
outlook(S212, P212, "Q2 2012 release", 2012, "Apache anticipates achieving its long-term global growth forecast of 6 to 9 percent in 2012 from 2011, net of 11,000 boe per day from assets in "
        "Canada and East Texas sold in the second half of 2011.")
outlook(S12, K12, "FY2012 10-K", 2013, "Apache’s current capital budget is estimated to deliver an increase in 2013 production between 3 percent and 5 percent from full-year 2012 "
        "production levels.")
outlook(S113, P113, "Q1 2013 release", 2013, "remains on track to achieve its full-year guidance of 3 to 5 percent production growth. This production guidance has not been adjusted for any "
        "variances associated with future divestitures.")
f["guides"].sort(key=lambda g: (g["published"], g["fy"]))

# ── dividends and repurchases, dated records ──
rec = lambda sid, q, note, cap: {"published": sp(sid), "source": sid, "quarterly": q, "note": note, "capital": cap}  # noqa: E731
for k_ in (K09, K10, K11, K12):
    assert not re.search(r"15 million shares|repurchase program", text(k_)[0]), k_
NOBB = "10-K names no repurchase program"
R30 = quote(P113, "Additional proceeds are intended to be used to repurchase approximately $2 billion of Apache common shares under a 30-million-share repurchase program authorized by the "
            "Board of Directors.")
f["dividends"] += [
    rec(S09, 0.15, "$0.15 a quarter: '" + quote(K09, "The Company paid common stock dividends of $.60, $.70 and $.60 per share in 2009, 2008 and 2007, respectively.") + "'",
        f"dividend $0.15 a quarter; the FY2009 {NOBB}"),
    rec(S10, 0.15, "$0.15 a quarter: '" + quote(K10, "The Company paid common stock dividends of $.60, $.60 and $.70 per share in 2010, 2009 and 2008, respectively.") + "'",
        f"dividend $0.15 a quarter; the FY2010 {NOBB}"),
    rec(S411, 0.17, "$0.17 a quarter: '" + quote(P411, "Apache recently announced that it has increased the regular quarterly cash dividend on the company’s common shares by 13 percent to 17 "
        "cents per share.") + "'", "dividend raised to $0.17 a quarter; the release names no repurchase program"),
    rec(S11, 0.17, "$0.17 a quarter: '" + quote(K11, "approved a 13-percent increase to $0.17 per share for the regular quarterly cash dividend on the Company’s common shares.") + "'",
        f"dividend raised to $0.17 a quarter; the FY2011 {NOBB}"),
    rec(S12, 0.20, "$0.20 a quarter: '" + quote(K12, "approved a further 18-percent increase to $0.20 per share for the regular quarterly cash dividend on the Company’s common shares.") + "'",
        f"dividend raised to $0.20 a quarter; the FY2012 {NOBB}"),
    rec(S113, 0.20, "$0.20 a quarter: 'DIVIDENDS DECLARED PER COMMON SHARE | 0.20'", f"dividend $0.20 a quarter; '{R30}'"),
    rec(S313, 0.20, "$0.20 a quarter: dividends declared of $0.20 a common share in the quarter (Q3 2013 release)", "dividend $0.20 a quarter; the 30-million-share repurchase program: '"
        + quote(P313, "We’ve already repurchased nearly 8 million shares of Apache common stock") + "'")]
assert row(P113, "DIVIDENDS DECLARED PER COMMON SHARE", 2)[0] == 0.20 and row(P313, "DIVIDENDS DECLARED PER COMMON SHARE", 4)[0] == 0.20

# ── acquisitions, share issues, sales and pending deals: text only, each from the first Apache filing read that states it ──
E8 = "8-K__*.rows.txt"
ACC = {"ME": "0000950123-10-035172", "PX": "0000950123-10-067486", "UP": "0000950123-10-069144", "PB": "0000950123-10-076203", "CA": "0000950123-10-092821",
       "EG": "0000950123-10-101781", "MC": "0000950123-10-105080", "BE": "0000950123-11-086884", "CO": "0001193125-12-019907", "FW": "0001193125-13-389858",
       "SI": "0001193125-13-434948"}
SD = {k: src(ACC[k], f"Apache {t}", s) for k, t, s in (
    ("ME", "8-K: merger agreement with Mariner Energy (exhibit 99.1)", "a pending acquisition"), ("PX", "8-K: pricing of the share offerings (exhibit 99.1)", "shares issued"),
    ("UP", "8-K: the share offerings completed (exhibit 99.1)", "shares issued"), ("PB", "8-K: BP's Permian Basin properties acquired (Item 2.01)", "a completed acquisition"),
    ("CA", "8-K: BP's western Canada business acquired (exhibit 99.1)", "a completed acquisition"),
    ("EG", "8-K/A: BP's Western Desert properties acquired (exhibit 99.1)", "a completed acquisition"),
    ("MC", "8-K: merger with Mariner Energy completed (exhibit 99.1)", "a completed acquisition"), ("BE", "8-K: agreement to acquire Mobil North Sea (exhibit 99.1)", "a pending acquisition"),
    ("CO", "8-K: agreement to acquire Cordillera Energy Partners III (Item 3.02, exhibit 99.1)", "a pending acquisition"),
    ("FW", "8-K: sale of the Gulf of Mexico Shelf business completed (Item 2.01)", "a completed sale"), ("SI", "Q3 2013 10-Q", "the pending sale of a stake in the Egypt business"))}
X = lambda k, s, pat=E: quote(path(ACC[k], pat), s)  # noqa: E731
deal = lambda sid, status, t: {"published": sp(sid), "source": sid, "status": status, "text": t}  # noqa: E731
X("BE", "Apache North Sea Limited has agreed to acquire")
BPQ = quote(path("0000950123-10-066579", E8), "for aggregate consideration of approximately $7.0 billion")
f["deals"] = [
    deal(SD["ME"], "pending", "pending, in no figure: '" + X("ME", "Under the agreement, Mariner shareholders will receive, in aggregate, 0.17043 of a share of Apache common stock and $7.80 "
         "in cash for each outstanding share of Mariner’s common stock") + "', '" + X("ME", "approximately $2.7 billion. Apache also will assume $1.2 billion in debt.") + "'"),
    deal(S110, "pending", "pending, in no figure: '" + quote(P110, "Apache recently announced that it has agreed to merge with Mariner Energy") + "'; '" + quote(P110, "Apache also announced it "
         "will acquire additional Gulf Shelf assets from Devon Energy Corp. that add production of 19,000 boe per day") + "'"),
    deal(S210, "pending", "pending, in no figure: three agreements to acquire BP properties in the Permian Basin, western Canada and Egypt '" + BPQ + "', and the merger with Mariner Energy"),
    deal(SD["PX"], "announced", "shares issued to help pay for the BP properties: '" + X("PX", "Apache said it has priced its offering of 23 million shares of common stock at a public offering "
         "price of $88.00 per share, or approximately $2.0 billion.") + "' '" + X("PX", "Apache also sold 22 million depositary shares for $1.1 billion.") + "'"),
    deal(SD["UP"], "completed", "shares issued: '" + X("UP", "increased the size of the common stock offering from 23 million shares to 26.45 million shares. The common stock offering was priced "
         "at $88 per share.") + "' (to help pay for the BP properties, pending, as is the merger with Mariner Energy)"),
    deal(SD["PB"], "completed", "completed: '" + X("PB", "completed the previously announced acquisition of BP plc’s oil and gas operations, acreage and infrastructure in the Permian Basin of West "
         "Texas and New Mexico", E8) + "'; BP's properties in Canada and Egypt and Mariner Energy pending"),
    deal(SD["CA"], "completed", "completed: '" + X("CA", "its subsidiary has completed its acquisition of substantially all of BP’s upstream natural gas business in western Alberta and British "
         "Columbia.") + "' BP's Egyptian properties and Mariner Energy pending"),
    deal(SD["EG"], "completed", "completed: '" + X("EG", "a subsidiary has completed its acquisition of BP’s oil and gas operations, acreage and infrastructure in Egypt’s Western Desert.") + "' Mariner "
         "Energy pending"),
    deal(SD["MC"], "completed", "completed: '" + X("MC", "Apache issued approximately 17.5 million shares of its common stock and paid approximately $800 million in cash to Mariner stockholders. "
         "Apache also assumed Mariner’s debt with current fair value of approximately $1.6 billion.") + "'"),
    deal(SD["BE"], "pending", "pending, in no figure: Apache's subsidiary '" + X("BE", "has agreed to acquire Exxon Mobil Corporation’s Mobil North Sea LLC assets — including the Beryl field and "
         "related properties — for $1.75 billion.") + "'"),
    deal(SD["CO"], "pending", "pending, in no figure: '" + X("CO", "it has agreed to acquire Cordillera Energy Partners III LLC") + "' '" + X("CO", "for $2.85 billion.") + "'; Apache '" + X(
         "CO", "will issue an aggregate of 6,272,667 shares of common stock to the members of Cordillera Energy Partners III LLC at the closing of the acquisition.", E8) + "'"),
    deal(S112, "completed", "completed: '" + quote(P112, "With the recently completed acquisition of Cordillera Energy Partners III, Apache more than doubled its position in the Anadarko wash play")
         + "'"),
    deal(S412, "completed", "completed: '" + quote(P412, "a company subsidiary completed a transaction with Chevron Canada Ltd., to jointly build and operate the Kitimat LNG project") + "'"),
    deal(S113, "planned", "planned sales, in no figure until they close: '" + quote(P113, "Apache also announced a plan to divest $4 billion in assets by year-end 2013.") + "'"),
    deal(S213, "pending", "a sale, pending: '" + quote(P213, "we announced an agreement to sell our Gulf of Mexico Shelf properties to Fieldwood Energy LLC, an affiliate of Riverstone Holdings, for "
         "$3.75 billion and Fieldwood’s assumption of all asset retirement obligations for these properties") + "'"),
    deal(SD["FW"], "completed", "a sale, completed: the Gulf of Mexico Shelf business to Fieldwood '" + X("FW", "for a purchase price of $3.75 billion", E8) + "'; '" + X("FW", "The transaction closed "
         "on September 30, 2013.", E8) + "'"),
    deal(S313, "pending", "a sale, pending: '" + quote(P313, "announced a significant partnership with Sinopec in Egypt, which we expect to close by the end of this year") + "'; the Gulf of Mexico Shelf "
         "business was sold on September 30, 2013 (8-K of 2013-10-03)"),
    deal(SD["SI"], "pending", "a sale, pending: '" + X("SI", "Apache will receive $3.1 billion in cash, subject to customary closing adjustments, in exchange for Sinopec gaining a 33 percent minority "
         "participation in Apache’s Egypt oil and gas business.", "10-Q__*.rows.txt") + "'; the Gulf of Mexico Shelf business was sold on September 30, 2013 (8-K of 2013-10-03)")]
f["deals"].sort(key=lambda x: (x["published"], x["source"] == SD["SI"]))

# ── the price series against the 10-Ks' own NYSE tables, and the listing ──
QN = {"First": (1, 3), "Second": (4, 6), "Third": (7, 9), "Fourth": (10, 12)}


def gap(p, year, col):
    worst = 0
    for q_, (a, b) in QN.items():
        v = [num(c.strip()) for c in rows_of(p, f"{q_} Quarter")[0].split("|")[1:] if NUM.match(c.strip())]
        v = [x for x in v if x > 20]
        hi, lo = v[2 * col], v[2 * col + 1]
        ds = [d for d in TDAYS if d[:4] == str(year) and a <= int(d[5:7]) <= b]
        worst = max(worst, abs(max(PX[d][0] for d in ds) / hi - 1), abs(min(PX[d][1] for d in ds) / lo - 1))
    return round(worst * 100, 2)


for k_ in (K09, K10, K11, K12):
    quote(k_, "was traded on the New York and Chicago Stock Exchanges and the NASDAQ National Market under the symbol “APA.”")
for lab, p_, y_, c_ in (("FY2010 10-K, 2009", K10, 2009, 1), ("FY2010 10-K, 2010", K10, 2010, 0), ("FY2012 10-K, 2011", K12, 2011, 1), ("FY2012 10-K, 2012", K12, 2012, 0)):
    f["price_check_pct"][lab] = gap(p_, y_, c_)
print("largest gap between Yahoo's quarterly highs and lows and the 10-Ks', %:", f["price_check_pct"])

f["sources"] = dict(sorted(f["sources"].items(), key=lambda x: int(x[0][2:])))
assert dump(cut_back(f)) == dump(old), "an earlier fact changed"
js = dump(f)
json.dump(CHECK, open(os.path.join(SP, "checklist_apa_2010.json"), "w"), ensure_ascii=False, indent=1)
if A.check:
    same = open(A.out, encoding="utf-8").read() == js
    print("identical" if same else "DIFFERS")
    sys.exit(0 if same else 1)
with open(A.out, "w", encoding="utf-8") as fh:
    fh.write(js)
for p in PR:
    print(p["quarter"], p["published"], p["release"], p["sales_b"], p["sales_pct"], "boe", p["boe_pct"], "loe", p["loe_boe"], p["loe_pct"], "m", p["pretax_margin"],
          p["margin_bp"], "eps", p["eps_q"], p["eps_q_prior"], p["eps_pct"], p["diluted_shares_m"], p["cash_b"], p["debt_note"], p["adj_note"][35:70], (p.get("fy_actual") or {}).get("fcf_note", ""))
for v in f["history_vintages"][3:]:
    print(v["published"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["groups"], v["prev_fy_margin"], v["tax_rate"], v["fcf_b"], v["prev_fy_boe"], v["prev_fy_boe_pct"],
          v["prev_fy_loe"], v["prev_fy_loe_pct"], v["sources"], v["note_sources"])
for x in f["dividends"][-7:] + f["deals"] + f["guides"][-9:]:
    print(x["published"], x["source"], x.get("quarterly", ""), (x.get("text") or x.get("display") or "")[:90])
