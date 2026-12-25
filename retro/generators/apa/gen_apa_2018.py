#!/usr/bin/env python3
"""Extend retro/facts/APA.json with 2018-2021 (filings that count from 2018-01-01 to 2021-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_apa.py, gen_apa_2010.py and gen_apa_2014.py: each raw figure is read from its own row by label (the row text is
kept in the fact), every rate, margin and change is computed, every quotation is asserted present in its own filing word for word, and a verbatim
checklist is written. No filing accepted after 2021-12-31 is downloaded or cited. Two registrants file in these years: Apache Corporation (CIK 6769)
and, from 2021-03-01, its new parent APA Corporation (CIK 1841666). The downloads (keep them outside the repository), one folder each:

    python3 retro/tools/edgar.py index 6769 <dir>/6769; python3 retro/tools/edgar.py index 1841666 <dir>/1841666
    python3 retro/tools/edgar.py fetch 6769 <dir>/6769 --from 2018-01-01 --to 2021-12-31 --forms 8-K 10-Q 10-K 25
    python3 retro/tools/edgar.py fetch 6769 <dir>/6769 --from 2018-01-01 --to 2021-12-31 --acc 0001193125-20-097206 0001193125-18-346303
    python3 retro/tools/edgar.py fetch 1841666 <dir>/1841666 --from 2021-01-01 --to 2021-12-31 --forms 8-K 8-K12B 10-Q

    python3 -I retro/generators/apa/gen_apa_2018.py --filings <dir> [--facts-in <2008-2017 sheet>] [--out retro/facts/APA.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_apa_2018.json

--facts-in is the 2008-2017 sheet gen_apa_2014.py writes; without it the sheet on disk is cut back to its facts of 2008-2017. Either way its
SHA-256 must be the committed 2008-2017 sheet's.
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
START, CUT, OLD_END = "2018-01-01", "2021-12-31", "2017-12-31"
OLD_SHA = "ecfdca9040e0550174ef43d8fe3d27b0d9bd8a794bd858cf3dc74269f6175917"
APACHE, PARENT = 6769, 1841666
ROWS = {r[3]: (r, cik) for cik in (PARENT, APACHE) for r in json.load(open(os.path.join(SP, str(cik), "allrows.json")))}
chart = retro_tool.chart("APA")
off = chart["meta"]["gmtoffset"]
_q = chart["indicators"]["quote"][0]
PX = {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(): (h, l, c) for t, h, l, c in zip(chart["timestamp"], _q["high"], _q["low"], _q["close"])
      if h is not None}
TDAYS = sorted(PX)
LISTS = ("history_vintages", "prints", "guides", "dividends", "listings", "events", "splits", "distributions", "company_names", "deals")
dump = lambda o: json.dumps(o, ensure_ascii=False, indent=1) + "\n"


def cut_back(f):
    """The sheet with the facts published by OLD_END only."""
    f = copy.deepcopy(f)
    f["sources"] = {k: s for k, s in f["sources"].items() if s["published"] <= OLD_END}
    for k in LISTS:
        f[k] = [x for x in f[k] if x["published"] <= OLD_END]
    f["price_check_pct"] = {k: v for k, v in f["price_check_pct"].items() if int(k[2:6]) <= 2016}
    return f


old = cut_back(json.load(open(A.facts_in or A.out, encoding="utf-8")))
assert hashlib.sha256(dump(old).encode()).hexdigest() == OLD_SHA, "the 2008-2017 facts differ from the committed 2008-2017 sheet"
f = copy.deepcopy(old)
CHECK, TEXT, LAST_ROW = {}, {}, []


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", "*", acc, pat))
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
    r = ROWS[acc][0]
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
                         "url": f"https://www.sec.gov/Archives/edgar/data/{ROWS[acc][1]}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


sp = lambda s: f["sources"][s]["published"]  # noqa: E731
pct1 = lambda a, b: round((b / a - 1) * 100, 1) + 0.0          # + 0.0: no "-0.0"
usd = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"
mil = lambda v: f"${v:,.0f}M" if v >= 0 else f"$({-v:,.0f})M"
DAYS = lambda y, q: (dt.date(y + (q == 4), q * 3 % 12 + 1, 1) - dt.date(y, q * 3 - 2, 1)).days  # noqa: E731
YEAR = lambda y: (dt.date(y + 1, 1, 1) - dt.date(y, 1, 1)).days  # noqa: E731

# ── the quarterly prints: the earnings releases (8-K exhibit 99.1), each figure against the year-ago quarter as the release shows it ──
PR = []
NEXT = {1: "Q2 print (around the start of August)", 2: "Q3 print (around the start of November)", 3: "Q4 and full-year print (in February)",
        4: "Q1 print (around the start of May)"}
OPS, EXP = r"^REVENUES AND OTHER:", r"^(COSTS AND|OPERATING) EXPENSES:"
E = "EX-99.1__*.rows.txt"
PTX = r"NET INCOME( \(LOSS\))?( FROM CONTINUING OPERATIONS)? BEFORE INCOME TAXES"
CEPS = r"Diluted net income( \(loss\))? from continuing operations per share"
PER = r"^NET (INCOME|LOSS)( \(LOSS\))? PER COMMON SHARE"
WASH = r"^WEIGHTED.AVERAGE NUMBER OF COMMON"
# lines inside "revenues and other" that are not production revenues, in the statements' words
EXTRA = {"deriv": (r"Derivative instrument (gains?( \(loss(es)?\))?|losses)(, net)?", "derivative instrument gains or losses"),
         "divest": (r"Gain( \(loss\))? on divestitures?(, net)?", "gains or losses on divestitures"),
         "purch": (r"Purchased oil and gas sales", "sales of purchased oil and gas"),
         "gom": (r"Loss on previously sold Gulf of Mexico properties", "a loss on previously sold Gulf of Mexico properties")}


def revenues(p, n):
    """The statement's revenues total: the last row without a label between the revenue and the expense headings."""
    L = text(p)[1]
    i0 = next(i for i, x in enumerate(L) if re.search(OPS, x))
    i1 = next(i for i, x in enumerate(L) if i > i0 and re.search(EXP, x))
    return figures(p, [x for x in L[i0:i1] if "|" in x and NUM.match(x.split("|")[0].strip())][-1], n, 0)


def inside(p, label):
    """Whether the first statement of operations holds a row `label` between its revenue and expense headings."""
    L = text(p)[1]
    i0 = next(i for i, x in enumerate(L) if re.search(OPS, x))
    i1 = next(i for i, x in enumerate(L) if i > i0 and re.search(EXP, x))
    return any(re.fullmatch(label, x.split("|")[0].strip()) for x in L[i0:i1] if "|" in x)


def volumes(p, q, after):
    """The company's total daily volume after a heading: the quarter, the year-ago quarter, the year, the year before (None where not given). From the
    Q3 2014 release the table also shows the quarter before and percent changes ("5%", "NM"), which are dropped."""
    x = re.sub(r"\s+", " ", rows_of(p, r"Total ?(\(\d\))?", after=after)[0]).strip()
    v = [num(c.strip()) for c in x.split("|")[1:] if NUM.match(c.strip())]
    CHECK.setdefault(p, []).append(x)
    LAST_ROW.append(x)
    assert len(v) == {True: {2: 2, 3: 3}, False: {4: 4, 5: 5}}[q == 1].get(len(v)), (p, x)
    return {2: lambda: (v[0], v[1], None, None), 3: lambda: (v[0], v[2], None, None), 4: lambda: tuple(v), 5: lambda: (v[0], v[2], v[3], v[4])}[len(v)]()


def debt_of(p, word):
    """The balance sheet's debt of one maturity: one line, or Apache's and Altus's own (from the Q3 2019 release)."""
    L = text(p)[1]
    i0 = next(i for i, x in enumerate(L) if re.fullmatch(r"Cash and cash equivalents", x.split("|")[0].strip()))
    i1 = next(i for i, x in enumerate(L) if i > i0 and re.match(r"Common shares outstanding", x))
    hits = [x for x in L[i0:i1] if "|" in x and re.fullmatch(rf"{word} [Dd]ebt ?(- ?(Apache ?\*?|Altus))?", x.split("|")[0].strip())]
    assert 1 <= len(hits) <= 2, (p, word, hits)
    return sum(figures(p, x, 2)[0] for x in hits)


def prt(acc, q, fy):
    p, quarter = path(acc, E), f"Q{q} {fy}"
    who = "APA Corporation" if ROWS[acc][1] == PARENT else "Apache"
    n = 2 if q == 1 else 4
    sid = src(acc, f"{who} {quarter} results (8-K exhibit 99.1)", f"{quarter}: revenues, production, lease operating expenses, pre-tax income, diluted EPS, cash and debt")
    day, when = sp(sid), f["sources"][sid]["filed"]
    m_ = re.search(r"H(?:ouston|OUSTON), (\w+)\.? (\d+), (\d{4}) ?[—–]", text(p)[0])
    assert m_ and int(m_[3]) == fy + (q == 4), (acc, "release date")
    assert "(In millions, except per share data)" in text(p)[0], (acc, "one unit")
    k0 = len(LAST_ROW)
    oil, gas, boed, ngl = (volumes(p, q, x) for x in (r"^OIL VOLUME", r"^NATURAL GAS VOLUME", r"^BOE per day", r"^NGL VOLUME"))
    rate = lambda i: round((oil[i] + ngl[i] + gas[i] / 6) / 1000, 3)      # thousand Boe a day, gas at 6,000 cubic feet a barrel
    assert all(abs(rate(i) * 1000 - boed[i]) < 3 for i in range(4 if q == 4 else 2)), (quarter, "the release's own total")
    rev = revenues(p, n)
    loe, pt = row(p, "Lease operating expenses", n, after=OPS), row(p, PTX, n, after=OPS)
    cont = bool(rows_of(p, CEPS))
    e = row(p, CEPS, n) if cont else row(p, "Diluted", n, after=PER)
    inc = row(p, r"NET (INCOME|LOSS)( \(LOSS\))? ATTRIBUTABLE TO COMMON STOCK", n, after=OPS)
    sh = row(p, "Diluted", n, after=WASH)
    # Q4 2020 and Q3 2020: the diluted figure also carries the effect of Altus's preferred units, so it is below the basic one
    assert all(abs(inc[i] / sh[i] - e[i]) < (0.07 if quarter == "Q4 2020" else 0.045) for i in range(2)), (quarter, inc, sh, e)
    cash, debt, std = row(p, "Cash and cash equivalents", 2)[0], debt_of(p, "Long-term"), debt_of(p, "Current")
    ex = {k: row(p, rx, n, after=OPS) for k, (rx, _) in EXTRA.items() if inside(p, rx)}
    a = row(p, r"Adjusted [Ee]arnings \(Non-GAAP\)", 8)[3::4]
    assert rows_of(p, r"Unrealized derivative instrument .*"), quarter
    days, days0 = DAYS(fy, q), DAYS(fy - 1, q)
    b, b0 = round(rate(0) * days / 1000, 4), round(rate(1) * days0 / 1000, 4)
    m, m0 = pt[0] / rev[0] * 100, pt[1] / rev[1] * 100
    u, u0 = loe[0] / b, loe[1] / b0
    g = pct1(e[1], e[0]) if e[1] > 0 else round((e[0] - e[1]) / abs(e[1]) * 100 + 0.0, 1)
    parts = [f"{EXTRA[k][1]} of {mil(v[0])} vs {mil(v[1])}" for k, v in ex.items()]
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "release": f"{m_[1][:3]} {m_[2]}", "release_time": when, "source": sid,
         "raw": {"rev_m": rev[0], "rev_prior_m": rev[1], "pretax_m": pt[0], "pretax_prior_m": pt[1], "boe_d": rate(0), "boe_d_prior": rate(1), "days": days,
                 "days_prior": days0, "boe_mm": b, "boe_prior_mm": b0, "loe_m": loe[0], "loe_prior_m": loe[1]}, "rows": LAST_ROW[k0:],
         "sales_b": round(rev[0] / 1000, 3), "sales_pct": pct1(rev[1], rev[0]), "boe_pct": pct1(rate(1), rate(0)), "loe_boe": round(u, 2),
         "loe_pct": pct1(u0, u), "pretax_margin": round(m + 0.0, 2), "pretax_margin_prior": round(m0 + 0.0, 2),
         "margin_bp": round((m - m0) * 100 + 0.0, 1), "eps_q": e[0], "eps_q_prior": e[1], "eps_pct": g, "diluted_shares_m": sh[0],
         "shares_label": "diluted shares", "cash_b": round(cash / 1000, 3), "debt_note": f"long-term debt ${debt / 1e3:.3f}B and short-term debt ${std / 1e3:.3f}B",
         "rev_note": f"revenues ${rev[0]:,.0f}M vs ${rev[1]:,.0f}M a year earlier" + (", with " + (", ".join(parts[:-1]) + " and " if len(parts) > 1 else "") + parts[-1] + " in them" if parts else ""),
         "boe_note": f"production {rate(0):.1f} thousand Boe a day vs {rate(1):.1f} (the noncontrolling interest's share of Egypt included)",
         "loe_note": f"lease operating expenses ${loe[0]:,.0f}M, ${u:.2f} a Boe vs ${u0:.2f}",
         "eps_note": f"GAAP diluted EPS {'from continuing operations ' if cont else ''}{usd(e[0])} vs {usd(e[1])}", "next_print": NEXT[q],
         "adj_note": f"the company's 'adjusted earnings' of {usd(a[0])} a diluted share vs {usd(a[1])}, which leave out unrealized derivative results as well as one-offs"}
    for k, v in ex.items():
        d["raw"].update({f"{k}_m": v[0], f"{k}_prior_m": v[1]})
    PR.append(d)
    return p, sid


def one_offs(p, what, income, items, unreal, adjusted, nth=1):
    """The after-tax items of the release's full-year table (before tax, tax, after tax and per share, for two years), the first year's. The table must add up to the
    company's adjusted figure with the unrealized derivative line `unreal`; the sum of the one-offs without that line, which recurs, comes back."""
    after = r"^For the Year ?Ended ?(December 31, \d{4})? ?\| ?For the Year ?Ended"
    got = 0.0
    for lab, v in items:
        x = row(p, lab, 8, after=after)[2]
        assert x == v, (what, lab, x)
        got += x
    u = row(p, r"Unrealized derivative instrument .*", 8, after=after)[2]
    a = row(p, r"Adjusted Earnings \(Non-GAAP\)", 8, after=after)
    assert u == unreal and abs(income + got + u - a[2]) <= 1 and a[3] == adjusted, (what, got, u, a)
    print(what, "income", income, "one-offs after tax", got, "without them", income + got, "reported / without", round(income / (income + got), 3) if income + got else None)
    return got


P417, S417 = prt("0001193125-18-053647", 4, 2017)
P118, S118 = prt("0001193125-18-149744", 1, 2018)
P218, S218 = prt("0001193125-18-235848", 2, 2018)
P318, S318 = prt("0001193125-18-315080", 3, 2018)
P418, S418 = prt("0001193125-19-055978", 4, 2018)
P119, S119 = prt("0001193125-19-134133", 1, 2019)
P219, S219 = prt("0001193125-19-210070", 2, 2019)
P319, S319 = prt("0001193125-19-279890", 3, 2019)
P419, S419 = prt("0001193125-20-051470", 4, 2019)
P120, S120 = prt("0001193125-20-135873", 1, 2020)
P220, S220 = prt("0001193125-20-204055", 2, 2020)
P320, S320 = prt("0001193125-20-286359", 3, 2020)
P420, S420 = prt("0001193125-21-055923", 4, 2020)
P121, S121 = prt("0001193125-21-152738", 1, 2021)
P221, S221 = prt("0001193125-21-237229", 2, 2021)
P321, S321 = prt("0001193125-21-319571", 3, 2021)
Q = {p["quarter"]: p for p in PR}
f["prints"] += PR

# ── the one-off tests, each on the year's own Q4 release: the AAPL FY2002 test and its mirror for benefits ──
VA, AI, TR, LX = "Valuation allowance and other tax adjustments", "Asset impairments", "Transaction, reorganization & separation costs", "Loss on extinguishment of debt"
DV_ = r"\(?Gain\)?(/\(?[Ll]oss\)?)? on divestitures(, net)?"
O17 = one_offs(P417, "2017", 1304, [(VA, -994), (DV_, -432), (AI, 165), (TR, 9), (LX, 1)], 39, 0.24)
assert O17 == -1251 and 1304 / (1304 + O17) > 2                # one-off benefits larger than the year's income without them
O18 = one_offs(P418, "2018", 40, [(AI, 562), (r"Noncontrolling interest & tax barrel impact on Egypt adj", -21), (VA, 72), (LX, 75), ("Modification of stock comp plans", 30), (TR, 21), (DV_, -18)],
               -82, 1.77)
assert O18 == 721 and 40 / (40 + O18) < 0.5                    # one-off charges larger than the year's income
O19 = one_offs(P419, "2019", -3553, [(AI, 2818), ("Noncontrolling interest impact on Altus impairments", -214), (VA, 854), (LX, 59), (TR, 39), (DV_, -34)], 33, 0.00)
assert row(P419, "Impairments", 4, after=OPS)[2] == 2949 and row(P420, "Impairments", 4, after=OPS)[2] == 4501
one_offs(P420, "2020", -4860, [("Asset and unproved leasehold impairments", 3746), (r"Noncontrolling interest & tax barrel impact on Egypt adjustments", -179), (VA, 925),
                               (r"\(Gain\)/Loss on extinguishment of debt", -126), ("Noncontrolling interest on Altus preferred units embedded derivative", -6), (TR, 42), (DV_, -23),
                               ("Drilling contract termination charges", 5)], 69, -1.08)

# ── history vintages: the FY2017-FY2020 10-Ks, the ten fiscal years to the latest one, each year from the latest filing that reports it ──
prev = f["history_vintages"][-1]
assert prev["fy_label"] == "FY16"
OWNDAYS = "its own days leave the P/E window"
RECUR = "also leaves out unrealized derivative results, which recur, so no figure excludes only the one-offs (the PEP core-earnings rule)"
X = {**prev["eps_excluded"],
     "2017": ("the mirror, for benefits, of the AAPL FY2002 test: $3.41 a diluted share, $1,304M of income, of which listed one-offs make up $1,251M after tax (valuation allowance and other tax "
              "adjustments $994M and gains on divestitures $432M, less asset impairments $165M, reorganization costs $9M and a debt loss of $1M), so $53M without them; the Q4 2017 release's "
              f"$0.24 of 'adjusted earnings' {RECUR}; excluded, {OWNDAYS}"),
     "2018": ("the AAPL FY2002 test: $0.11 a diluted share, $40M of income after $721M of listed one-offs after tax (asset impairments $562M, a loss on extinguishment of debt $75M, tax adjustments "
              "$72M, stock plan changes $30M and reorganization costs $21M, less gains on divestitures $18M and an Egyptian adjustment of $21M); the Q4 2018 release's $1.77 of 'adjusted "
              f"earnings' {RECUR}; excluded, {OWNDAYS}"),
     "2019": (f"a loss: $(9.43) a diluted share after impairments of $2,949M before tax; the Q4 2019 release's 'adjusted earnings' of $2M, $0.00 a share, {RECUR.replace('leaves', 'leave')}, and "
              f"without the listed one-offs alone the year is a loss of $31M; {OWNDAYS}"),
     "2020": f"a loss: $(12.86) a diluted share after impairments of $4,501M before tax, and $(1.08) on the company's own 'adjusted earnings' (Q4 2020 release): a loss either way; {OWNDAYS}"}
assert -3553 + O19 == -31
WHY1 = {2020: ("Apache Corporation, a Delaware corporation formed in 1954, is an independent energy company that explores for, develops, and produces natural gas, crude oil, and NGLs.")}
WHY1_ = ("Apache Corporation, a Delaware corporation formed in 1954, is an independent energy company that explores for, develops, and produces natural gas, crude oil, and natural gas "
         "liquids.")
WHY2_ = ("The Company’s revenues, earnings, cash flow, capital investments and, ultimately, future rate of growth are highly dependent on the prices {} for {} crude oil, "
         "natural gas and NGLs")
_n = prev["normalization"]
T10 = "merger, acquisition and transition costs of $183M in 2010"
T11 = "2011's one-offs net to $216M after tax beside $4,508M of income (Q4 2011 release)"
T12 = _n[_n.index("2012: the one-offs listed without Argentina"):_n.index("; 2012's $1.00 is the figure")]
T12B = _n[_n.index("2012's $1.00 is the figure"):]
assert T10 in _n and T11 in _n and T12.endswith("(the ENI 2012 reading of a restated year)") and "this filing lists no one-offs for 2012" in T12
T12 = T12.replace("a figure restated here without Australia", "a figure restated since without Australia").replace("this filing lists no one-offs for 2012", "the filings that restate it list no one-offs for 2012")
KSRC14 = next(s for s, x in f["sources"].items() if x["title"].startswith("Apache Corporation 8-K of 2014-07-17"))
LOE = r"Lease operating expenses(\(1\))?"
GPT = r"Additions to (gas|Altus) gathering, (transmission, and processing|processing, and transmission \(GPT\)) facilities"


def vintage(acc, fy, ratio_printed):
    global prev
    p = path(acc, "10-K__*.rows.txt")
    k, fl = f"FY{fy}", f"FY{fy % 100:02d}"
    doc, low = f"{k} 10-K", text(p)[0].lower()
    sid = src(acc, f"{NAME} {doc}", f"history vintage {k} ({fy - 9}-{fy}); the dividend; the 'why'")
    assert not re.search(r"cyclical|commodity business", low), k
    yrs, yr3 = [str(fy - i) for i in range(5)], [str(fy - i) for i in range(3)]
    if fy < 2020:
        eps = dict(zip(yrs, row(p, "Diluted", 5, after=r"^Income Statement Data")))
        lab = r"Diluted net income \(loss\) from continuing operations per share" if rows_of(p, CEPS) or fy < 2019 else "Diluted"
        assert list(eps.values())[:3] == row(p, lab, 3, after=PER if lab == "Diluted" else OPS), k
    else:                                                          # Item 6 is omitted: the statements' three years (the ACN FY21 rule)
        quote(p, "SELECTED FINANCIAL DATA Omitted.")
        eps = dict(zip(yr3, row(p, "Diluted", 3, after=PER)))
    rev3, sh3 = revenues(p, 3), row(p, "Diluted", 3, after=WASH)
    o = {}
    for name, new, was in (("eps_normalized", eps, "eps_sources"), ("revenue_usd_b", {t: round(x / 1e3, 6) for t, x in zip(yr3, rev3)}, "revenue_sources"),
                           ("diluted_shares_m", dict(zip(yr3, sh3)), "shares_sources")):
        o[name], o[was] = {}, {}
        for t in map(str, range(fy - 9, fy + 1)):
            if t in new:
                o[name][t], o[was][t] = new[t], sid
            elif t in prev[name]:
                o[name][t], o[was][t] = prev[name][t], prev[was][t]
    ex = {t: why for t, why in X.items() if fy - 9 <= int(t) <= fy}
    for t in ex:
        if t in eps:
            assert usd(o["eps_normalized"].pop(t)) in ex[t], (doc, t)
            o["eps_sources"].pop(t)
    assert all(v > 0 for v in o["eps_normalized"].values()) and set(o["eps_normalized"]) | set(ex) == {str(t) for t in range(fy - 9, fy + 1)}, (doc, o["eps_normalized"])
    pt = row(p, PTX, 3, after=OPS)[0]
    tx = sum(row(p, rf"{w} income tax (provision|benefit)( \((benefit|provision)\))?", 3, after=OPS)[0] for w in ("Current", "Deferred"))
    COCF = "NET CASH PROVIDED BY CONTINUING OPERATING ACTIVITIES"
    cf = row(p, COCF if rows_of(p, COCF) else "NET CASH PROVIDED BY OPERATING ACTIVITIES", 3)[0]
    cx = -(row(p, "Additions to oil and gas property", 3)[0] + row(p, GPT, 3)[0])
    ca = row(p, r"CASH AND CASH EQUIVALENTS AT END OF PERIOD", 3)[0]
    PRODUCTS = (("Oil", "Oil revenues"), ("Natural gas", "Natural gas revenues"), ("Natural gas liquids", "Natural gas liquids revenues"))
    if fy < 2020:
        g = {lab: tuple(row(p, x, 3, after=OPS)[:2]) for lab, x in PRODUCTS}
    else:                                                          # the statement gives production revenues in one line: the products are the segment note's totals, a table a year
        g = {lab: tuple(row(p, x, 6, after=OPS, nth=i)[-1] for i in range(2)) for lab, x in PRODUCTS}
        assert [sum(v[i] for v in g.values()) for i in range(2)] == row(p, "Oil, natural gas, and natural gas liquids production revenues", 3, after=OPS)[:2]
    g["Other revenues"] = tuple(round(rev3[i] - sum(v[i] for v in list(g.values())[:3]), 3) for i in range(2))
    boe = re.sub(r"\s+", " ", rows_of(p, r"Total ?(\(\d\))?", after=r"^BOE per day")[0]).strip()        # Item 7's table: percent changes between the years
    CHECK.setdefault(p, []).append(boe)
    bd = [v for v in (num(c.strip()) for c in boe.split("|")[1:] if NUM.match(c.strip())) if v > 1000]
    assert len(bd) == 3, (k, boe)
    B = [round(bd[i] * YEAR(fy - i) / 1e6, 4) for i in range(2)]
    loe3 = row(p, "Lease operating expenses", 3, after=OPS)
    lb = [round(loe3[i] / B[i], 2) for i in range(2)]
    if ratio_printed:                                              # to the FY2017 10-K Item 7 prints the cost per Boe; later tables print dollars only
        pr = row(p, LOE, 6)[3:]
        assert all(abs(lb[i] - pr[i]) < 0.03 for i in range(2)), (k, pr, lb)
        lb = pr
    r_ = Q[f"Q4 {fy}"]["rows"]
    assert any(f" | {rev3[0]:,.0f} | " in x and NUM.match(x.split("|")[0].strip()) for x in r_), (k, "the 10-K repeats the revenues its release printed")
    order = [sid] + [s for w in ("eps_sources", "revenue_sources", "shares_sources") for s in reversed(list(o[w].values()))]
    first = {2008: "AP18", 2009: "AP24", 2010: "AP28", 2011: "AP32", 2012: "AP36", 2014: "AP59", 2015: "AP63", 2016: "AP67", 2017: S417, 2018: S418, 2019: S419, 2020: S420}
    notes = [s for y, s in first.items() if fy - 9 <= y <= fy] + [KSRC14]
    basis = ("; Argentina and Australia, sold in 2014 and 2015, are out of 2011 and the years after it (discontinued operations)"
             + (", Argentina alone out of 2010" if fy < 2020 else "") + "; 2011 and the years after it are on the successful efforts method, adopted in the second quarter of 2016"
             + (", and 2010 on full cost, which no filing recasts" if fy < 2020 else ""))
    cw = low.count("cloud")
    assert cw == (2 if fy in (2018, 2019) else 0), (k, cw)
    vv = {"company": NAME, "exchange": "NYSE", "business_line": prev["business_line"], "margin_signal_name": prev["margin_signal_name"], **o, "eps_excluded": ex,
          "eps_first_excluded": {}, "published": sp(sid), "sources": list(dict.fromkeys(order)), "note_sources": list(dict.fromkeys(notes)), "fy_label": fl, "pe_window_start": None,
          "prev_fy_margin": round(pt / rev3[0] * 100, 2), "prev_fy_margin_note": f"{fl} income before income taxes {mil(pt)} / total revenues and other ${rev3[0]:,.0f}M ({doc})",
          "tax_rate": round(tx / pt, 4), "tax_note": f"{fl} provision for income taxes {mil(tx)} / pre-tax {mil(pt)} ({doc})",
          "prev_fy_sales_growth": pct1(rev3[1], rev3[0]), "prev_fy_boe": round(B[0], 1), "prev_fy_boe_pct": pct1(B[1], B[0]), "prev_fy_loe": lb[0],
          "prev_fy_loe_pct": pct1(lb[1], lb[0]), "franchise_source": doc, "cash_b": round(ca / 1e3, 3), "fcf_b": round((cf - cx) / 1e3, 3), "fcf_label": fl,
          "fcf_note": f"operating cash flow ${cf:,.0f}M less additions to oil and gas property and to gathering, processing and transmission facilities ${cx:,.0f}M ({doc})",
          "groups": [[lab, round(v[0] / 1e3, 6), pct1(v[1], v[0]) if v[1] > 0 else round((v[0] - v[1]) / abs(v[1]) * 100 + 0.0, 1)] for lab, v in g.items()],
          "groups_basis": f"{fl} revenues by product ({doc})", "kind": "DURABLE",
          "why": f"'{quote(p, WHY1.get(fy, WHY1_))}' '{quote(p, WHY2_.format('we receive', 'our') if fy < 2019 else WHY2_.format('the Company receives', 'its'))}' (the {k} 10-K's own words; it "
                 "does not call its business or its markets cyclical, so DURABLE, the MU rule)",
          "normalization": "GAAP diluted EPS from continuing operations, each year from the latest filing that reports it so" + basis + "; the releases' 'adjusted earnings' leave out unrealized "
          "derivative results, and to the Q1 2015 release the foreign currency effect on deferred tax expense, so for no kept year do they exclude only one-offs and GAAP stands (the PEP "
          "core-earnings rule); the kept years' one-offs: " + "; ".join(([T10] if fy < 2020 else []) + [T11, T12, T12B]),
          "cloud_words": f"the {k} 10-K does not contain the word 'cloud'" if not cw else
                         f"the {k} 10-K uses 'cloud' only for an accounting standard ('{quote(p, 'Implementation Costs Incurred in a Cloud Computing Arrangement')}')"}
    for w in ("retail", "e-commerce", "amazon", "television", "broadcast", "streaming", "electric vehicle", "electric car", "crypto", "bitcoin", "blockchain"):
        assert w not in low, (k, w)
    vv["theme_words"] = {"ECOMMERCE": f"the {k} 10-K contains none of the words 'retail', 'e-commerce' and 'Amazon'", "STREAMING": "nor 'television', 'broadcast' or 'streaming'"}
    if fy >= 2018:                                                 # the vintages in scope on EV's 2020-01-01 and CRYPTO's 2020-10-21
        vv["theme_words"].update(EV="nor 'electric vehicle'", CRYPTO="nor 'crypto', 'bitcoin' or 'blockchain'")
    vv["transition_quote"] = quote(p, "Certain countries where we operate, including the United Kingdom, either tax or assess some form of greenhouse gas (GHG) related fees on our operations. "
                                      "Exposure has not been material to date, although a change in existing regulations could adversely affect our cash flows and results of operations.")
    f["history_vintages"].append(vv)
    prev = vv
    return p, sid


NAME = "Apache Corporation"
K17, S17 = vintage("0001673379-18-000008", 2017, True)
K18, S18 = vintage("0001733037-19-000004", 2018, False)
K19, S19 = vintage("0001733037-20-000004", 2019, False)
K20, S20 = vintage("0001673379-21-000007", 2020, False)
assert [v["eps_normalized"] for v in f["history_vintages"][-4:]] == [{"2010": 8.37, "2011": 4.48, "2012": 1.0}] * 3 + [{"2011": 4.48, "2012": 1.0}]

# ── the filings behind the dividend cut, the listings, the new parent and the deals ──
TQ, K8 = "10-Q__*.rows.txt", "8-K*__*.rows.txt"
ACC = {"KA": ("0001193125-18-242765", E, "Apache and Kayne Anderson Acquisition Corp. announce Altus Midstream (8-K exhibit 99.1)", "a pending transaction"),
       "13D": ("0001193125-18-346303", "SC 13D__*.rows.txt", "Apache Schedule 13D on Altus Midstream Company", "a completed transaction"),
       "OK": ("0001733037-19-000009", TQ, "Apache Q1 2019 10-Q", "a pending sale"),
       "PX": ("0001193125-20-097206", "DEF 14A__*.rows.txt", "Apache 2020 proxy statement (DEF 14A)", "the dividend cut of March 2020 and the 2020 capital budget"),
       "25": ("0001193125-20-163490", "25__*.rows.txt", "Apache Form 25 on the New York Stock Exchange listing", "the withdrawal from the New York Stock Exchange"),
       "DL": ("0001193125-20-153182", K8, "Apache 8-K on its stock exchange listings", "the planned withdrawal from the New York and Chicago exchanges"),
       "HC": ("0001193125-21-001037", E, "Apache Corporation announces a holding company, APA Corporation (8-K exhibit 99.1)", "a planned reorganization"),
       "12B": ("0001193125-21-063695", "8-K12B__*.rows.txt", "APA Corporation 8-K12B on the holding company reorganization", "the new parent company"),
       "BCP": ("0001673379-21-000029", TQ, "APA Corporation Q3 2021 10-Q", "a pending combination of Altus Midstream; the dividend and repurchases")}
SD = {k: src(a, t, s) for k, (a, _, t, s) in ACC.items()}
XQ = lambda k, s: quote(path(ACC[k][0], ACC[k][1]), s)  # noqa: E731

# ── the outlooks in numbers (display only) ──
VOL, CAP = "a volume, no input of method r2 (the XOM production rule)", "a capital budget, no input of method r2"
assert {VOL, CAP} == {g["unused"] for g in f["guides"]}


def outlook(sid, p, doc, fy, s, unused=VOL):
    f["guides"].append({"fy": fy, "published": sp(sid), "source": sid, "doc": doc, "display": quote(p, s), "unused": unused})


outlook(S417, P417, "Q4 2017 release", 2018, "Projects 7 percent to 13 percent adjusted production growth worldwide and 9 percent oil growth in the Permian.")
outlook(S118, P118, "Q1 2018 release", 2018, "Solid operational execution and strong well performance in the first quarter is prompting Apache to raise its 2018 U.S. production guidance range to "
        "250,000 BOE to 258,000 BOE per day from a previous range of 245,000 BOE to 255,000 BOE per day")
outlook(S218, P218, "Q2 2018 release", 2018, "The updated guidance of 260,000 BOE per day is above the high-end of the previous range of 250,000 to 258,000 BOE per day.")
outlook(S318, P318, "Q3 2018 release", 2018, "Strong execution and well performance in the third quarter are prompting the company to raise its 2018 U.S. production guidance to 262,000 BOE per day.")
outlook(S318, P318, "Q3 2018 release", 2019, "The company expects 2019 production levels at the high-end of previously announced 2019 guidance of 410,000 to 440,000 BOE per day.")
outlook(S418, P418, "Q4 2018 release", 2019, "the company projects total adjusted production growth rates of 6 to 10 percent from fourth-quarter 2018 to fourth-quarter 2019, with 12 to 16 percent in "
        "the U.S., and 5 percent for Permian oil.")
outlook(S419, P419, "Q4 2019 release", 2020, "Establishing 2020 upstream capital investment budget of $1.6 billion to $1.9 billion, a 26% year-over-year decrease at the midpoint; projecting flat to "
        "low single digit corporate oil growth on an adjusted basis.", CAP)
outlook(SD["PX"], path(*ACC["PX"][:2]), "2020 proxy statement", 2020, "Reducing capital spending from $2.4 billion in 2019 to a range of $1.0 billion to $1.2 billion in 2020", CAP)
outlook(S120, P120, "Q1 2020 release", 2020, "Revised 2020 upstream capital budget following oil price collapse to approximately $1.1 billion; down nearly 55% from 2019", CAP)
outlook(S320, P320, "Q3 2020 release", 2020, "reduced full-year 2020 capital outlook to $1.0 billion", CAP)
outlook(S320, P320, "Q3 2020 release", 2021, "Looking ahead to 2021, we anticipate an upstream capital budget of $1 billion or less, which is based on a WTI oil price of approximately $40 per "
        "barrel, and a Henry Hub natural gas price of $2.75.", CAP)
outlook(S420, P420, "Q4 2020 release", 2021, "In 2021, Apache plans to invest $1.1 billion in upstream oil and gas capital, approximately $200 million for exploration and $900 million for production "
        "and development activities.", CAP)
f["guides"].sort(key=lambda g: (g["published"], g["fy"]))

# ── dividends and repurchases, dated records ──
rec = lambda sid, rate, note, cap: {"published": sp(sid), "source": sid, "quarterly": rate, "note": note, "capital": cap}  # noqa: E731
DD = "DIVIDENDS DECLARED PER COMMON SHARE"
for p_, n_, v_ in ((P417, 4, .25), (P118, 2, .25), (P218, 4, .25), (P318, 4, .25), (P418, 4, .25), (P119, 2, .25), (P219, 4, .25), (P319, 4, .25), (P419, 4, .25), (P120, 2, .025),
                   (P220, 4, .025), (P320, 4, .025), (P420, 4, .025), (P121, 2, .025), (P221, 4, .025), (P321, 4, .0625)):
    assert row(p_, DD, n_)[0] == v_, p_
BB = "had repurchased a total of 40 million shares at an average price of $79.18 per share."
CUT_ = XQ("PX", "Reducing the dividend by 90 percent effective for all dividends payable after March 12, 2020")
assert round(0.25 * (1 - 0.90), 3) == 0.025
f["dividends"] += [
    rec(S17, .25, "$0.25 a quarter: '" + quote(K17, "For each of the years ended December 31, 2017, 2016, and 2015, the Company paid common stock dividends of $1.00 per share.") + "'",
        "dividend $0.25 a quarter; repurchases: '" + quote(K17, "through December 31, 2017, had repurchased a total of 32.2 million shares at an average price of $88.96 per share.")
        + "', the same total as three years before"),
    rec(S318, .25, "$0.25 a quarter: dividends declared of $0.25 a common share in the quarter (Q3 2018 release)", "dividend $0.25 a quarter; '" + quote(P318, "Resumed share buyback program "
        "during the third quarter; announced additional share repurchase authorization of 40 million shares.") + "'"),
    rec(S18, .25, "$0.25 a quarter: '" + quote(K18, "For each of the years ended December 31, 2018, 2017, and 2016, the Company paid common stock dividends of $1.00 per share.") + "'",
        "dividend $0.25 a quarter; repurchases: 'through December 31, 2018, " + BB + "'"),
    rec(S19, .25, "$0.25 a quarter: '" + quote(K19, "For each of the years ended December 31, 2019, 2018, and 2017, the Company paid common stock dividends of $1.00 per share.") + "'",
        "dividend $0.25 a quarter; repurchases: 'through December 31, 2019, " + BB + "', the same total as a year before"),
    rec(SD["PX"], .025, f"$0.025 a quarter, 10 percent of the $0.25 before: '{CUT_}' (2020 proxy statement)", "dividend cut by 90 percent to $0.025 a quarter; no repurchases since 2018"),
    rec(S120, .025, "$0.025 a quarter: dividends declared of $0.025 a common share in the quarter (Q1 2020 release)", "dividend $0.025 a quarter; '" + quote(P120, "Reduced the company’s quarterly "
        "dividend by 90% and outlined plans to use the $340 million of cash retained annually from the dividend reduction to further strengthen the company’s financial position") + "'"),
    rec(S20, .025, "$0.025 a quarter: '" + quote(K20, "For the year ended December 31, 2020, the Company declared common stock dividends of $0.10 per share.") + "'",
        "dividend $0.025 a quarter; repurchases: 'through December 31, 2020, " + BB + "', the same total as two years before"),
    rec(S321, .125, "$0.125 a quarter: '" + quote(P321, "Increasing annualized dividend from $0.25 to $0.50 per share") + "' (Q3 2021 release)", "dividend raised to $0.125 a quarter; '"
        + quote(P321, "Committing to return a minimum of 60% of Free Cash Flow to shareholders through dividends and stock repurchases") + "'"),
    rec(SD["BCP"], .125, "$0.125 a quarter: '" + XQ("BCP", "approved an increase in its quarterly dividend from $0.025 per share to $0.0625 per share and, in the fourth quarter of 2021, approved a "
        "further increase to $0.125 per share.") + "' (Q3 2021 10-Q)", "dividend $0.125 a quarter; '" + XQ("BCP", "The Company repurchased 14.7 million shares at an average price of $26.50 per "
        "share in October 2021, and as of October 31, 2021, the Company had remaining authorization to repurchase up to 65.3 million shares.") + "'")]
for k_, y_ in ((K18, "and through December 31, 2018, "), (K19, "and through December 31, 2019, "), (K20, "and, through December 31, 2020, ")):
    quote(k_, y_ + BB)

# ── the listing: the New York and Chicago listings withdrawn, the Nasdaq one kept ──
NQ = XQ("DL", "while continuing to list the Common Stock solely on the Nasdaq")
XQ("25", "NEW YORK STOCK EXCHANGE")
f["listings"].append({"published": sp(SD["25"]), "effective": "2020-06-18", "exchange": "Nasdaq", "symbol": "APA", "source": SD["25"],
                      "note": "on the Nasdaq Global Select Market alone, ten days after the Form 25 of 2020-06-08 (Rule 12d2-2) that withdrew the New York listing; "
                              f"the 8-K of 2020-05-27 withdraws from New York and Chicago '{NQ}'"})
quote(K20, "is traded on the Nasdaq Global Select Market (Nasdaq) under the symbol “APA.”")

# ── the new parent company ──
f["company_names"].append({"published": sp(SD["12B"]), "effective": "2021-03-01", "company": "APA Corporation", "source": SD["12B"], "quote": XQ("12B", "APA replaced Apache as the public company "
                           "trading on the Nasdaq Global Select Market (the “Nasdaq”) under the ticker symbol “APA”.")})
XQ("12B", "each outstanding share of Apache common stock, par value $0.625 per share (“Apache Common Stock”), was automatically converted into one share of APA Common Stock")

# ── deals: text only, each from the first Apache or APA filing read that states it ──
deal = lambda sid, status, t: {"published": sp(sid), "source": sid, "status": status, "text": t}  # noqa: E731
new = [
    deal(SD["KA"], "pending", "a transaction, pending: '" + XQ("KA", "an agreement pursuant to which Apache will contribute its midstream assets at Alpine High to Altus Midstream LP, a partnership "
         "jointly owned by Apache and KAAC.") + "' '" + XQ("KA", "Apache will own approximately 71 percent of Altus Midstream") + "'"),
    deal(SD["13D"], "completed", "a transaction, completed: '" + XQ("13D", "On November 9, 2018 (the “Closing Date”), the Issuer consummated the acquisition of") + "' Apache's midstream assets at "
         "Alpine High (the issuer is Altus Midstream Company, which Apache controls and consolidates)"),
    deal(S119, "pending", "sales, pending: '" + quote(P119, "Secured sales agreements for approximately $300 million of noncore assets; progressing additional sales") + "'"),
    deal(SD["OK"], "pending", "sales, pending: '" + XQ("OK", "In March 2019, Apache entered into an agreement to sell certain non-core assets in Oklahoma for $245 million, subject to normal and "
         "customary closing adjustments.") + "'"),
    deal(S219, "completed", "sales, completed: '" + quote(P219, "Closed on the sale of midcontinent assets in two separate transactions in May and July, comprising approximately $560 million of cash "
         "proceeds, after customary closing adjustments.") + "'"),
    deal(S419, "completed", "a joint venture, signed: '" + quote(P419, "Signed a 50-50 joint venture agreement with Total S.A. for Block 58 offshore Suriname that significantly reduces Apache’s "
         "potential large-scale appraisal and development capital requirements") + "'; no reserve or revenue figure holds the block yet"),
    deal(SD["HC"], "planned", "no deal, but a planned reorganization: '" + XQ("HC", "Upon its formation, APA Corporation, the new holding company, will replace Apache Corporation as the public company "
         "trading on the Nasdaq stock exchange.") + "'"),
    deal(SD["12B"], "completed", "no deal, but a reorganization, completed: '" + XQ("12B", "Apache became a wholly-owned subsidiary of APA Corporation, a Delaware corporation (“APA”), and APA "
         "replaced Apache as the public company trading on the Nasdaq Global Select Market (the “Nasdaq”) under the ticker symbol “APA”.") + "' One share for one, with the same consolidated business"),
    deal(S121, "announced", "no deal, but new contract terms, agreed in principle: '" + quote(P121, "Reached agreement in principle in May to modernize Egypt Production Sharing Contracts.") + "'"),
    deal(S221, "pending", "no deal, but new contract terms in Egypt, pending: '" + quote(P221, "The agreement has been finalized and signed by the Egyptian Ministry of Petroleum and Mineral Resources "
         "and the Egyptian General Petroleum Corporation and is proceeding through the next stages of the approval process.") + "'"),
    deal(SD["BCP"], "pending", "a combination, pending: '" + XQ("BCP", "On October 21, 2021, ALTM announced that it will combine with privately-owned BCP Raptor Holdco LP (BCP) in an all-stock "
         "transaction.") + "' (ALTM is Altus Midstream Company)")]
f["deals"] += sorted(new, key=lambda x: x["published"])

# ── the price series against the last NYSE table a 10-K prints ──
QN = {"First": (1, 3), "Second": (4, 6), "Third": (7, 9), "Fourth": (10, 12)}
worst = 0
for q_, (a_, b_) in QN.items():
    v = [num(c.strip()) for c in rows_of(K17, f"{q_} Quarter")[0].split("|")[1:] if NUM.match(c.strip())]
    CHECK.setdefault(K17, []).append(re.sub(r"\s+", " ", rows_of(K17, f"{q_} Quarter")[0]).strip())
    ds = [d for d in TDAYS if d[:4] == "2017" and a_ <= int(d[5:7]) <= b_]
    worst = max(worst, abs(max(PX[d][2] for d in ds) / v[0] - 1), abs(min(PX[d][2] for d in ds) / v[1] - 1))
f["price_check_pct"]["FY2017 10-K, 2017 (closing prices)"] = round(worst * 100, 2)
print("largest gap between Yahoo's quarterly closing highs and lows and the 10-K's, %:", round(worst * 100, 2))

f["sources"] = dict(sorted(f["sources"].items(), key=lambda x: int(x[0][2:])))
assert dump(cut_back(f)) == dump(old), "an earlier fact changed"
js = dump(f)
json.dump(CHECK, open(os.path.join(SP, "checklist_apa_2018.json"), "w"), ensure_ascii=False, indent=1)
if A.check:
    same = open(A.out, encoding="utf-8").read() == js
    print("identical" if same else "DIFFERS")
    sys.exit(0 if same else 1)
with open(A.out, "w", encoding="utf-8") as fh:
    fh.write(js)
for p in PR:
    print(p["quarter"], p["published"], p["release_time"][8:30], p["sales_b"], p["sales_pct"], "boe", p["boe_pct"], "loe", p["loe_boe"], p["loe_pct"], "m", p["pretax_margin"],
          p["margin_bp"], "eps", p["eps_q"], p["eps_q_prior"], p["eps_pct"], p["diluted_shares_m"], p["cash_b"], p["debt_note"], p["rev_note"][28:], p["adj_note"][35:70])
for v in f["history_vintages"][-4:]:
    print(v["published"], v["eps_normalized"], list(v["eps_excluded"]), v["revenue_usd_b"], v["diluted_shares_m"], v["groups"], v["prev_fy_margin"], v["tax_rate"], v["fcf_b"], v["prev_fy_boe"],
          v["prev_fy_boe_pct"], v["prev_fy_loe"], v["prev_fy_loe_pct"], v["sources"], v["note_sources"])
for x in f["dividends"][-9:] + f["deals"][-11:] + f["guides"][-12:]:
    print(x["published"], x["source"], x.get("quarterly", ""), (x.get("text") or x.get("display") or "")[:90])
