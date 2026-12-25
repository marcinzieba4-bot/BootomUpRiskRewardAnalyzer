#!/usr/bin/env python3
"""Extend retro/facts/APA.json with 2014-2017 (filings that count from 2014-01-01 to 2017-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_apa.py and gen_apa_2010.py: each raw figure is read from its own row by label (the row text is kept in the
fact), every rate, margin and change is computed, every quotation is asserted present in its own filing word for word, and a verbatim checklist
is written. No filing after 2017-12-31 is cited. The downloads (keep them outside the repository):

    python3 retro/tools/edgar.py index 6769 <dir>
    python3 retro/tools/edgar.py fetch 6769 <dir> --from 2014-01-01 --to 2018-01-10 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A

    python3 -I retro/generators/apa/gen_apa_2014.py --filings <dir> [--facts-in <2008-2013 sheet>] [--out retro/facts/APA.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_apa_2014.json

--facts-in is the 2008-2013 sheet gen_apa_2010.py writes; without it the sheet on disk is cut back to its facts of 2008-2013. Either way its
SHA-256 must be the committed 2008-2013 sheet's.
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
START, CUT, OLD_END = "2014-01-01", "2017-12-31", "2013-12-31"
OLD_SHA = "54f0055dd26e6cd22bacf5b57748079919abfd6b6b5770b9641d66eb86ad9a6f"
CIK, NAME = 6769, "Apache Corporation"
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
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
    f["price_check_pct"] = {k: v for k, v in f["price_check_pct"].items() if int(k[2:6]) <= 2012}
    return f


old = cut_back(json.load(open(A.facts_in or A.out, encoding="utf-8")))
assert hashlib.sha256(dump(old).encode()).hexdigest() == OLD_SHA, "the 2008-2013 facts differ from the committed 2008-2013 sheet"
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
NEXT = {1: "Q2 print (around the start of August)", 2: "Q3 print (around the start of November)", 3: "Q4 and full-year print (in February)",
        4: "Q1 print (around the start of May)"}
OPS, EXP = r"^REVENUES AND OTHER:", r"^(COSTS AND|OPERATING) EXPENSES:"
E = "EX-99.1__*.rows.txt"
PTX = r"((NET )?INCOME( \(LOSS\))?|LOSS)( FROM CONTINUING OPERATIONS)? BEFORE INCOME TAXES"
CONT = r"Net income( \(loss\))? from continuing operations attributable to common shareholders"
CEPS = r"Diluted net income( \(loss\))? from continuing operations per share"
WASH = r"^WEIGHTED.AVERAGE NUMBER OF COMMON"
DVL, DIV = r"Derivative instrument gains \(losses\)(, net)?", r"Gain( \(loss\))? on divestiture"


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


def prt(acc, q, fy, fya=None):
    p, quarter = path(acc, E), f"Q{q} {fy}"
    n = 2 if q == 1 else 4
    sid = src(acc, f"Apache {quarter} results (8-K exhibit 99.1)", f"{quarter}: revenues, production, lease operating expenses, pre-tax income, diluted EPS, cash and debt")
    day, when = sp(sid), f["sources"][sid]["filed"]
    m_ = re.search(r"H(?:ouston|OUSTON), (\w+)\.? (\d+), (\d{4}) ?[—–]", text(p)[0])
    assert m_ and int(m_[3]) == fy + (q == 4), (acc, "release date")
    assert "(In millions, except per share data)" in text(p)[0], (acc, "one unit")
    k0 = len(LAST_ROW)
    oil, gas, boed = (volumes(p, q, x) for x in (r"^OIL VOLUME", r"^NATURAL GAS VOLUME", r"^BOE per day"))
    has_ngl = any(re.match(r"NGL VOLUME", x) for x in text(p)[1])
    liq = volumes(p, q, r"^NGL VOLUME" if has_ngl else r"^TOTAL LIQUIDS")
    rate = lambda i: round(((oil[i] if has_ngl else 0) + liq[i] + gas[i] / 6) / 1000, 3)      # thousand Boe a day, gas at 6,000 cubic feet a barrel
    assert all(abs(rate(i) * 1000 - boed[i]) < 3 for i in range(4 if q == 4 else 2)), (quarter, "the release's own total")
    rev = revenues(p, n)
    loe, pt = row(p, "Lease operating expenses", n, after=OPS), row(p, PTX, n, after=OPS)
    cont = bool(rows_of(p, CEPS))                                  # a release that shows a discontinued operation: EPS from continuing operations
    e = row(p, CEPS, n) if cont else row(p, "Diluted", n, after=r"^(DILUTED )?NET INCOME( \(LOSS\))? PER COMMON SHARE")
    inc = row(p, CONT, n) if rows_of(p, CONT) else row(p, r"(NET )?INCOME( \(LOSS\))? ATTRIBUTABLE TO COMMON STOCK", n, after=OPS)
    sh = row(p, "Diluted", n, after=WASH)
    pref = row(p, "Preferred stock dividends", n, after=OPS) if rows_of(p, "Preferred stock dividends", after=OPS) else [0.0] * n
    assert all(min(abs(inc[i] / sh[i] - e[i]), abs((inc[i] + pref[i]) / sh[i] - e[i])) < 0.045 for i in range(n)), (quarter, inc, pref, sh, e)
    cash, debt = row(p, "Cash and [Cc]ash [Ee]quivalents", 2)[0], row(p, "Long-[Tt]erm [Dd]ebt", 2)[0]
    if rows_of(p, "Short-Term Debt"):
        std = row(p, "Short-Term Debt", 2)[0]
    else:                                                          # no short-term line on the balance sheet: the net debt table's, where there is one
        std = row(p, "Current debt", 4 if (fy, q) != (2015, 2) else 3)[0] if rows_of(p, "Current debt") else 0.0
    dv = row(p, DVL, n, after=OPS) if inside(p, DVL) else None
    gd = row(p, DIV, n, after=OPS) if inside(p, DIV) else None
    AEPS = r"Adjusted Earnings Per Share ?[—–‑-] ?Diluted \(Non-GAAP\)"
    if rows_of(p, AEPS):
        a = row(p, AEPS, n)[:2]
    else:                                                          # from the Q3 2016 release: before tax, tax, after tax and per share, for both quarters
        a = row(p, r"Adjusted [Ee]arnings \(Non-GAAP\)", 8)[3::4]
    fx = bool(rows_of(p, r"Unrealized foreign currency fluctuation impact on deferred tax expense"))
    assert fx == (day < "2015-08-01"), quarter
    days, days0 = DAYS(fy, q), DAYS(fy - 1, q)
    b, b0 = round(rate(0) * days / 1000, 4), round(rate(1) * days0 / 1000, 4)
    m, m0 = pt[0] / rev[0] * 100, pt[1] / rev[1] * 100
    u, u0 = loe[0] / b, loe[1] / b0
    g = pct1(e[1], e[0]) if e[1] > 0 else round((e[0] - e[1]) / abs(e[1]) * 100 + 0.0, 1)
    parts = [t for t in (f"derivative instrument gains or losses of {mil(dv[0])} vs {mil(dv[1])}" if dv else "",
                         f"gains or losses on divestitures of {mil(gd[0])} vs {mil(gd[1])}" if gd else "") if t]
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "release": f"{m_[1][:3]} {m_[2]}", "release_time": when, "source": sid,
         "raw": {"rev_m": rev[0], "rev_prior_m": rev[1], "pretax_m": pt[0], "pretax_prior_m": pt[1], "boe_d": rate(0), "boe_d_prior": rate(1), "days": days,
                 "days_prior": days0, "boe_mm": b, "boe_prior_mm": b0, "loe_m": loe[0], "loe_prior_m": loe[1]}, "rows": LAST_ROW[k0:],
         "sales_b": round(rev[0] / 1000, 3), "sales_pct": pct1(rev[1], rev[0]), "boe_pct": pct1(rate(1), rate(0)), "loe_boe": round(u, 2),
         "loe_pct": pct1(u0, u), "pretax_margin": round(m + 0.0, 2), "pretax_margin_prior": round(m0 + 0.0, 2),
         "margin_bp": round((m - m0) * 100 + 0.0, 1), "eps_q": e[0], "eps_q_prior": e[1], "eps_pct": g, "diluted_shares_m": sh[0],
         "shares_label": "diluted shares", "cash_b": round(cash / 1000, 3), "debt_note": f"long-term debt ${debt / 1e3:.3f}B and short-term debt ${std / 1e3:.3f}B",
         "rev_note": f"revenues ${rev[0]:,.0f}M vs ${rev[1]:,.0f}M a year earlier" + (", with " + " and ".join(parts) + " in them" if parts else ""),
         "boe_note": f"production {rate(0):.1f} thousand Boe a day vs {rate(1):.1f} (the noncontrolling interest's share of Egypt included)",
         "loe_note": f"lease operating expenses ${loe[0]:,.0f}M, ${u:.2f} a Boe vs ${u0:.2f}",
         "eps_note": f"GAAP diluted EPS {'from continuing operations ' if cont else ''}{usd(e[0])} vs {usd(e[1])}", "next_print": NEXT[q],
         "adj_note": f"the company's 'adjusted earnings' of {usd(a[0])} a diluted share vs {usd(a[1])}"
                     + (", which leave out foreign currency effects on deferred taxes in both quarters" if fx else ", its own figure without the items its release lists")}
    if dv:
        d["raw"].update(deriv_m=dv[0], deriv_prior_m=dv[1])
    if gd:
        d["raw"].update(divest_m=gd[0], divest_prior_m=gd[1])
    if fya:
        assert q == 4
        fl, B, B0 = f"FY{fy % 100:02d}", rate(2) * YEAR(fy) / 1000, rate(3) * YEAR(fy - 1) / 1000
        cur, dfd = (row(p, rf"{w} income tax provision( \(benefit\))?", 4, after=OPS)[2] for w in ("Current", "Deferred"))
        OCF = r"Net cash provided by operating activities excluding discontinued operations"
        cf, tx = row(p, OCF if rows_of(p, OCF) else r"Net cash provided by operating activities", 4)[2], cur + dfd
        if fy == 2013:
            cx, cxt = row(p, r"Capital Expenditures, excluding Acquisitions \(1\)", 4)[2], "capital expenditures"
        else:
            cx = row(p, "Exploration and Development", 4)[2] + row(p, "GTP Facilities", 4)[2]
            cxt = "exploration and development costs and gathering, transmission and processing facilities"
        c, c0 = loe[2] / B, loe[3] / B0
        y = {"fy": fy, "fy_label": fl, "eps": e[2], "revenue_usd_b": round(rev[2] / 1000, 6), "diluted_shares_m": sh[2],
             "margin": round(pt[2] / rev[2] * 100, 2), "margin_note": f"{fl} income before income taxes {mil(pt[2])} / revenues ${rev[2]:,.0f}M ({quarter} release)",
             "tax_rate": round(tx / pt[2], 4), "tax_note": f"{fl} income taxes {mil(tx)} / pre-tax {mil(pt[2])} ({quarter} release)",
             "sales_growth": pct1(rev[3], rev[2]), "boe": round(B, 1), "boe_pct": pct1(B0, B), "loe": round(c, 2), "loe_pct": pct1(c0, c), "cash_b": d["cash_b"],
             "fcf_b": round((cf - cx) / 1000, 3), "fcf_note": f"operating cash flow ${cf:,.0f}M less {cxt} ${cx:,.0f}M, acquisitions apart ({quarter} release)",
             "note": fya["note"]}
        assert (e[2], round(inc[2])) == (fya["eps"], fya["net"]), (quarter, e[2], inc[2])
        if e[2] <= 0:
            y["eps_excluded"] = fya["excl"]
        else:                                     # the AAPL FY2002 test and its AVGO mirror on the release's own listed after-tax one-offs
            one_off_test(p, quarter, inc[2], fya["items"], 4, 2, fya["sum"])
        d["rows"] = LAST_ROW[k0:]
        d["fy_actual"] = y
    PR.append(d)
    return p, sid


def one_off_test(p, what, income, items, n, col, want):
    got = 0.0
    for lab, v in items:
        x = row(p, lab, n)[col]
        assert round(x) == v, (what, lab, x)
        got += x
    ratio = income / (income + got)
    assert 0.5 < ratio < 2 and round(got) == want, (what, ratio, got)
    print(what, "one-offs", got, "income", income, "share of the income without them", round(ratio, 4))


OWN14 = ("the company's own 'adjusted earnings' of $5.94 (Q4 2014 release) also leave out the foreign currency effect on deferred taxes and unrealized derivative gains, listed for 2013 "
         "as well, so no figure excludes only the one-offs (the PEP core-earnings rule)")
OWN14B = ("the company's own 'adjusted earnings' of $5.94 (Q4 2014 release) and $5.21 (Q4 2015 release) also leave out unrealized derivative gains, which it left out in 2013 as well, so no "
          "figure excludes only the one-offs (the PEP core-earnings rule)")
OWNDAYS = "its own days leave the P/E window"
X14 = f"a loss: $(12.72) a diluted share from continuing operations after write-downs and impairments of $7,358M before tax; {OWN14}; {OWNDAYS}"
X15 = ("a loss: $(59.16) a diluted share from continuing operations after write-downs and impairments of $27,437M before tax, and $(0.34) on the company's own 'adjusted earnings' (Q4 2015 "
       f"release): a loss either way; {OWNDAYS}")
X16 = f"a loss: $(3.62) a diluted share from continuing operations, and $(1.13) on the company's own 'adjusted earnings' (Q4 2016 release): a loss either way; {OWNDAYS}"
N13 = ("GAAP diluted EPS $5.50; the one-offs the release lists come to $963M after tax (oil and gas property write-downs $659M, deferred tax on distributed foreign earnings $225M, deferred "
       "tax adjustments $58M and costs of acquisitions, divestitures and transition $21M) against $2,188M of income, which is 69% of the year without them, so the year passes the AAPL FY2002 test")
P413, S413 = prt("0001193125-14-050047", 4, 2013, {"eps": 5.50, "net": 2188, "sum": 963, "note": N13, "items": [
    ("Oil & gas property write-downs, net of tax", 659), ("Deferred tax on distributed foreign earnings", 225), ("Deferred tax adjustments", 58),
    ("Acquisitions, divestitures & transition, net of tax", 21)]})
P114, S114 = prt("0001193125-14-189034", 1, 2014)
P214, S214 = prt("0001193125-14-288937", 2, 2014)
P314, S314 = prt("0001193125-14-399946", 3, 2014)
P414, S414 = prt("0001193125-15-045868", 4, 2014, {"eps": -12.72, "net": -4886, "excl": X14, "note": "a loss, excluded"})
assert row(P414, "Additional", 4)[2] + row(P414, "Impairments", 4, after=OPS)[2] == 7358 and row(P414, AE_ := r"Adjusted Earnings Per Share ?[—–‑-] ?Diluted \(Non-GAAP\)", 4)[2] == 5.94
P115, S115 = prt("0001193125-15-176356", 1, 2015)
P215, S215 = prt("0001193125-15-280377", 2, 2015)
P315, S315 = prt("0001193125-15-367615", 3, 2015)
P415, S415 = prt("0001193125-16-477409", 4, 2015, {"eps": -59.16, "net": -22348, "excl": X15, "note": "a loss, excluded"})
assert row(P415, "Additional", 4)[2] + row(P415, "Impairments", 4, after=OPS)[2] == 27437 and row(P415, AE_, 4)[2:] == [-0.34, 5.21]
P116, S116 = prt("0001193125-16-579146", 1, 2016)
P216, S216 = prt("0001193125-16-671237", 2, 2016)
P316, S316 = prt("0001193125-16-758388", 3, 2016)
P416, S416 = prt("0001193125-17-053330", 4, 2016)
assert row(P416, r"Adjusted Earnings \(Non-GAAP\)", 8, nth=1)[3] == -1.13
P117, S117 = prt("0001193125-17-157723", 1, 2017)
P217, S217 = prt("0001193125-17-247046", 2, 2017)
P317, S317 = prt("0001193125-17-330477", 3, 2017)
Q = {p["quarter"]: p for p in PR}
f["prints"] += PR

# ── history vintages: the FY2013-FY2016 10-Ks and the two 8-Ks that recast one (Argentina discontinued; successful efforts), the ten fiscal years to the
# latest one, each year from the latest filing that reports it ──
prev = f["history_vintages"][-1]
assert prev["fy_label"] == "FY12"
EXCL08, EXCL09 = prev["eps_excluded"]["2008"], prev["eps_excluded"]["2009"]
WHY1 = ("Apache Corporation, a Delaware corporation formed in 1954, is an independent energy company that explores for, develops, and produces natural gas, crude oil, and natural gas "
        "liquids.")
WHY2 = ("The Company’s revenues, earnings, cash flow, capital investments and, ultimately, future rate of growth are highly dependent on the prices we receive for our crude oil, "
        "natural gas and NGLs")
MARKS = ("the releases' 'adjusted earnings' leave out the foreign currency effect on deferred tax expense in each period shown as well, so they do not exclude only one-offs and "
         "GAAP stands (the PEP core-earnings rule)")
MARKS2 = ("the releases' 'adjusted earnings' left out the foreign currency effect on deferred tax expense to the Q1 2015 release and unrealized derivative results for 2013 and 2014, so for no "
          "kept year do they exclude only one-offs and GAAP stands (the PEP core-earnings rule)")
assert MARKS in prev["normalization"]
ITEM = {2004: "a $71M litigation provision in 2004", 2006: "a $174M gain on the sale of the China business in 2006",
        2010: "merger, acquisition and transition costs of $183M in 2010"}
N11 = "2011's one-offs net to $216M after tax beside $4,508M of income (Q4 2011 release)"
N12 = next(s for s in prev["normalization"].split("; 2012: ")[1:])
WD, DA, AQ = r"Oil & gas property write-downs, net of tax\(1\)", "Deferred tax adjustments", r"Acquisitions, divestitures, and transition, net of tax\(3\)"
UK, DF = "U.K. income tax adjustments", "Deferred tax on distributed foreign earnings"
N12R = ("2012: the one-offs listed without Argentina come to $1,775M after tax (oil and gas property write-downs $1,427M, deferred tax adjustments $211M, U.K. income tax $118M and "
        "transition costs $19M) against $1,911M of income from continuing operations, which is 52% of the year without them, so the year passes the AAPL FY2002 test by a narrow margin")
N13R = "2013's come to $759M against $2,380M, 76% of the year without them"
KEEP = "this filing lists no one-offs for 2012, so that verdict stands (the ENI 2012 reading of a restated year)"
SE = "8-K of 2016-08-04 recasting the FY2015 10-K"


def vintage(acc, fy, ex, tests, recast=None, k10=None, cont=True, gaap="", themes=False):
    """One vintage. `recast`: the words that name an 8-K with a recast Item 6 and statements (the business sentences stay the 10-K's, `k10`)."""
    global prev
    p = path(acc, E if recast else "10-K__*.rows.txt")
    k, fl, y = f"FY{fy}", f"FY{fy % 100:02d}", str(fy)
    doc = recast or f"{k} 10-K"
    sid = src(acc, f"{NAME} {doc}" + (" (exhibit 99.1)" if recast else ""), f"history vintage {k} ({fy - 9}-{fy})" + ("" if recast else "; the dividend; the 'why'"))
    pk = k10 or p
    low = text(pk)[0].lower()
    assert not re.search(r"cyclical|commodity business", low) and "cloud" not in low, k
    SEL = r"^Income Statement Data"
    yrs, yr3 = [str(fy - i) for i in range(5)], [str(fy - i) for i in range(3)]
    eps5, rev3 = row(p, "Diluted", 5, after=SEL), revenues(p, 3)
    revs = dict(zip(yr3, rev3))
    if rows_of(p, "Total revenues", after=SEL):                    # to the FY2014 10-K; later tables print oil and gas production revenues only
        r5 = row(p, "Total revenues", 5, after=SEL)
        assert r5[:3] == rev3, k
        revs = dict(zip(yrs, r5))
    sh3 = row(p, "Diluted", 3, after=WASH)
    o = {}
    for name, new, was in (("eps_normalized", dict(zip(yrs, eps5)), "eps_sources"), ("revenue_usd_b", {t: round(x / 1e3, 6) for t, x in revs.items()}, "revenue_sources"),
                           ("diluted_shares_m", dict(zip(yr3, sh3)), "shares_sources")):
        o[name], o[was] = {}, {}
        for t in map(str, range(fy - 9, fy + 1)):
            if t in new:
                o[name][t], o[was][t] = new[t], sid
            elif t in prev[name]:
                o[name][t], o[was][t] = prev[name][t], prev[was][t]
    ex = {t: why for t, why in {"2008": EXCL08, "2009": EXCL09, **ex}.items() if int(t) > fy - 10}
    for t in ex:
        if t in dict(zip(yrs, eps5)):
            assert o["eps_normalized"].pop(t) < 0 and usd(dict(zip(yrs, eps5))[t]) in ex[t] or t == "2009", (doc, t)
            o["eps_sources"].pop(t)
    assert all(v > 0 for v in o["eps_normalized"].values()) and set(o["eps_normalized"]) | set(ex) == {str(t) for t in range(fy - 9, fy + 1)}, (doc, o["eps_normalized"])
    pt = row(p, PTX, 3, after=OPS)[0]
    tx = sum(row(p, rf"{w} income tax (provision|benefit)( \((benefit|provision)\))?", 3, after=OPS)[0] for w in ("Current", "Deferred"))
    COCF = "NET CASH PROVIDED BY CONTINUING OPERATING ACTIVITIES"
    cf = row(p, COCF if rows_of(p, COCF) else "NET CASH PROVIDED BY OPERATING ACTIVITIES", 3)[0]
    cx = -(row(p, "Additions to oil and gas property", 3)[0] + row(p, "Additions to gas gathering, transmission,? and processing facilities", 3)[0])
    ca = row(p, r"CASH AND CASH EQUIVALENTS AT END OF (YEAR|PERIOD)", 3)[0]
    g = {lab: tuple(row(p, x, 3, after=OPS)[:2]) for lab, x in (("Oil", "Oil revenues"), ("Natural gas", "(Natural g|G)as revenues"), ("Natural gas liquids", "Natural gas liquids revenues"))}
    g["Other revenues"] = tuple(round(rev3[i] - sum(v[i] for v in list(g.values())[:3]), 3) for i in range(2))
    boe = re.sub(r"\s+", " ", rows_of(p, r"Total ?(\(\d\))?", after=r"^BOE per day")[0]).strip()        # Item 7's table: percent changes between the years
    CHECK.setdefault(p, []).append(boe)
    bd = [v for v in (num(c.strip()) for c in boe.split("|")[1:] if NUM.match(c.strip())) if v > 1000]
    assert len(bd) == 3, (k, boe)
    B = [round(bd[i] * YEAR(fy - i) / 1e6, 4) for i in range(2)]
    lb = row(p, r"Lease operating (expenses?\(1\)|expense|costs)", 6)[3:]
    loe3 = row(p, "Lease operating expenses", 3, after=OPS)
    assert all(abs(loe3[i] / B[i] - lb[i]) < 0.03 for i in range(2)), (k, loe3, B, lb)      # FY2016: the printed $7.85 fits 365 days, not 366
    a = Q[f"Q4 {fy}"].get("fy_actual")
    if a and not recast:                                           # the 10-K repeats the year its release printed
        assert eps5[0] == a["eps"] and rev3[0] == round(a["revenue_usd_b"] * 1e3, 3) and sh3[0] == a["diluted_shares_m"] and round(B[0], 1) == a["boe"], (k, eps5, rev3, a)
    kept = [s for t, s in ITEM.items() if fy - 9 <= t <= fy]
    order = [sid] + [s for w in ("eps_sources", "revenue_sources", "shares_sources") for s in reversed(list(o[w].values()))]
    notes = [s for s in ["AP18", "AP24", "AP28", "AP32", "AP36", S413, S414 if fy >= 2014 else None, S415 if fy >= 2015 else None, S416 if fy >= 2016 else None] if s]
    if recast or fy >= 2015:
        notes += [s for s in (KSRC.get("8K14"), KSRC.get(fy)) if s and s != sid]
    vv = {"company": NAME, "exchange": "NYSE", "business_line": prev["business_line"], "margin_signal_name": prev["margin_signal_name"], **o, "eps_excluded": ex,
          "eps_first_excluded": {}, "published": sp(sid), "sources": list(dict.fromkeys(order)), "note_sources": list(dict.fromkeys(notes)), "fy_label": fl, "pe_window_start": None,
          "prev_fy_margin": round(pt / rev3[0] * 100, 2), "prev_fy_margin_note": f"{fl} income before income taxes {mil(pt)} / total revenues ${rev3[0]:,.0f}M ({doc})",
          "tax_rate": round(tx / pt, 4), "tax_note": f"{fl} provision for income taxes {mil(tx)} / pre-tax {mil(pt)} ({doc})",
          "prev_fy_sales_growth": pct1(rev3[1], rev3[0]), "prev_fy_boe": round(B[0], 1), "prev_fy_boe_pct": pct1(B[1], B[0]), "prev_fy_loe": lb[0],
          "prev_fy_loe_pct": pct1(lb[1], lb[0]), "franchise_source": doc, "cash_b": round(ca / 1e3, 3), "fcf_b": round((cf - cx) / 1e3, 3), "fcf_label": fl,
          "fcf_note": f"operating cash flow ${cf:,.0f}M less additions to oil and gas property and to gathering, transmission and processing facilities ${cx:,.0f}M ({doc})",
          "groups": [[lab, round(v[0] / 1e3, 6), pct1(v[1], v[0]) if v[1] > 0 else round((v[0] - v[1]) / abs(v[1]) * 100 + 0.0, 1)] for lab, v in g.items()],
          "groups_basis": f"{fl} revenues by product ({doc})", "kind": "DURABLE",
          "why": f"'{quote(pk, WHY1)}' '{quote(pk, WHY2)}' (the {k} 10-K's own words; it does not call its business or its markets cyclical, so DURABLE, the MU rule)",
          "normalization": "GAAP diluted EPS " + ("from continuing operations " if cont else "") + "before the cumulative effect of accounting changes, on the shares after the 2-for-1 split of "
          f"January 2004, each year from the latest filing that reports it so{gaap}; {MARKS2 if fy >= 2015 else MARKS}; the kept years' listed items are small against their income: "
          f"{', '.join(kept)}" + "".join("; " + s for s in tests),
          "cloud_words": f"the {k} 10-K does not contain the word 'cloud'"}
    if themes:                                                     # ECOMMERCE (2015-01-01), STREAMING (2015-08-04), ENERGY_TRANSITION (2015-12-12): each 10-K read
        for w in ("e-commerce", "amazon", "television", "broadcast", "streaming"):
            assert w not in low, (k, w)
        nr = low.count("retail")
        assert nr == 0 or (nr == 1 and "retail inventory method" in low), (k, nr)
        vv["theme_words"] = {"ECOMMERCE": f"the {k} 10-K contains none of the words 'retail', 'e-commerce' and 'Amazon'" if nr == 0 else
                             f"the {k} 10-K contains neither 'e-commerce' nor 'Amazon' and uses 'retail' once, for the '{quote(pk, 'retail inventory method')}' of accounting",
                             "STREAMING": "nor 'television', 'broadcast' or 'streaming'"}
    if themes and fy >= 2014:                                      # the first vintage in scope on ENERGY_TRANSITION's 2015-12-12
        vv["transition_quote"] = quote(pk, "Certain countries where we operate, including Canada and the United Kingdom, either tax or assess some form of greenhouse gas (GHG) related fees on "
                                       "our operations. Exposure has not been material to date, although a change in existing regulations could adversely affect our cash flows and results of "
                                       "operations.")
    f["history_vintages"].append(vv)
    prev = vv
    return p, sid


KSRC = {}
ARG = "; Argentina, sold on March 12, 2014, is out of 2009 to 2013 (discontinued operations) and in the years before"
ARG4 = "; Argentina, sold on March 12, 2014, is out of 2010 to 2014 (discontinued operations) and in the years before"
AUS = ("; Argentina and Australia, sold in 2014 and 2015, are out of 2011 to 2015 (discontinued operations), Argentina alone out of 2010, and both in the years before")
AUS6 = ("; Argentina and Australia, sold in 2014 and 2015, are out of 2011 to 2015 (discontinued operations), Argentina alone out of 2010, and both in the years before; 2011 to 2015 are on the "
        "successful efforts method, adopted in the second quarter of 2016, and 2006, 2007 and 2010 on full cost, which no filing recasts")
AUS7 = ("; Argentina and Australia, sold in 2014 and 2015, are out of 2011 to 2016 (discontinued operations), Argentina alone out of 2010, and both in the years before; 2011 to 2016 are on the "
        "successful efforts method, adopted in the second quarter of 2016, and 2007 and 2010 on full cost, which no filing recasts")
PER = lambda e, i, s: (f"2012's ${e:.2f} is the figure as the table prints it, although its income of ${i:,.0f}M over {s:,.0f}M diluted shares would be ${i / s:.2f}")   # noqa: E731
K13, S13 = vintage("0001193125-14-077668", 2013, {}, [N11, "2012: " + N12, "2013: " + N13.split("; ", 1)[1] + " (Q4 2013 release)"], cont=False)
KSRC[2013] = S13
R13 = path("0001193125-14-271806", E)
for w, inc_, items, col, want in (("2013 without Argentina", 2380, [(WD, 541), (DF, 225), (AQ, 21), (DA, -28)], 0, 759),
                                  ("2012 without Argentina", 1911, [(WD, 1427), (AQ, 19), (UK, 118), (DA, 211)], 1, 1775)):
    assert row(R13, CONT, 3, after=OPS)[col] == inc_
    one_off_test(R13, w, inc_, items, 3, col, want)
R13, S13R = vintage("0001193125-14-271806", 2013, {}, [N11, N12R, N13R + " (8-K of 2014-07-17)"], recast="8-K of 2014-07-17 recasting the FY2013 10-K", k10=K13, gaap=ARG, themes=True)
KSRC["8K14"] = S13R
K14, S14 = vintage("0001193125-15-070388", 2014, {"2014": X14}, [N11, N12R + " (8-K of 2014-07-17)", N13R], gaap=ARG4, themes=True)
XA = {"2014": f"a loss: $(9.93) a diluted share from continuing operations after write-downs and impairments of $6,920M before tax; {OWN14B}; {OWNDAYS}", "2015": X15}
K15, S15 = vintage("0001193125-16-481920", 2015, XA, [N11, N12R + " (8-K of 2014-07-17), a figure restated here without Australia; " + KEEP, N13R + " (the same)", PER(3.41, 1258, 391)],
                   gaap=AUS, themes=True)
KSRC[2015] = S15
assert row(K15, "Additional", 3, after=OPS)[1] + row(K15, "Impairments", 3, after=OPS)[1] == 6920
S13X = f"a loss: $(0.24) a diluted share from continuing operations on the successful efforts method, on which no filing publishes a figure without one-offs; {OWNDAYS}"
OWN14C = OWN14B.replace("the company's own", "on the full cost method the company's own")
XB = {"2013": S13X, "2014": f"a loss: $(17.32) a diluted share from continuing operations after impairments of $7,102M before tax; {OWN14C}; {OWNDAYS}",
      "2015": f"a loss: $(28.70) a diluted share from continuing operations after impairments of $9,472M before tax; $(0.34) on the company's own 'adjusted earnings' on the full cost method "
              f"(Q4 2015 release), a loss either way; {OWNDAYS}"}
KEEPSE = (" (8-K of 2014-07-17), a figure restated here without Australia and on the successful efforts method; " + KEEP)
R15, S15R = vintage("0001673379-16-000014", 2015, XB, [N11, N12R + KEEPSE, PER(1.00, 484, 391)], recast=SE, k10=K15, gaap=AUS6, themes=True)
assert row(R15, "Impairments", 3, after=OPS) == [9472, 7102, 1443]
XC = {**XB, "2016": X16}
K16, S16 = vintage("0001673379-17-000004", 2016, XC, [N11, N12R + KEEPSE, PER(1.00, 484, 391)], gaap=AUS7, themes=True)
for p_, i_ in ((K15, 1258), (R15, 484), (K16, 484)):
    LAB = r"Net income \(loss\) from continuing operations attributable to common shareholders"
    assert row(p_, LAB, 5, after=r"^Income Statement Data")[4 if p_ == K16 else 3] == i_
assert f["history_vintages"][-3]["diluted_shares_m"]["2012"] == f["history_vintages"][-1]["diluted_shares_m"]["2012"] == 391

# ── the outlooks in numbers (display only) ──
VOL, CAP = "a volume, no input of method r2 (the XOM production rule)", "a capital budget, no input of method r2"
assert {VOL, CAP} == {g["unused"] for g in f["guides"]}


def outlook(sid, p, doc, fy, s, unused=VOL):
    f["guides"].append({"fy": fy, "published": sp(sid), "source": sid, "doc": doc, "display": quote(p, s), "unused": unused})


outlook(S13, K13, "FY2013 10-K", 2014, "Our initial 2014 capital budget is approximately $11.6 billion, or $11.1 billion excluding expenditures attributable to a one-third noncontrolling "
        "interest in Egypt.", CAP)
outlook(S314, P314, "Q3 2014 release", 2014, "2014 onshore North American liquids growth anticipated at the high end of previously disclosed guidance range of 15-18 percent, adjusted for "
        "asset sales")
outlook(S414, P414, "Q4 2014 release", 2015, "Onshore North American production in 2015 is projected to be relatively flat from 2014 average production of approximately 302,000 boe per day, as "
        "adjusted for 2014 asset sales.")
outlook(S215, P215, "Q2 2015 release", 2015, "we are raising our full-year 2015 North American production guidance to 305,000 to 308,000 boe per day and are updating our International and "
        "Offshore production guidance to a range of 164,000 to 168,000 boe per day.")
outlook(S315, P315, "Q3 2015 release", 2015, "The company is increasing its full-year 2015 North American onshore production guidance to a range of 307,000 to 309,000 boe per day, which is up "
        "from prior guidance of 305,000 to 308,000 boe per day.")
outlook(S415, P415, "Q4 2015 release", 2016, "pro forma production is projected to be in a range of 263 to 273 Mboe per day, which represents a decline of 12 to 15 percent compared to 2015.")
outlook(S116, P116, "Q1 2016 release", 2016, "Apache is also raising full-year 2016 total pro forma production guidance (excluding Egypt noncontrolling interest and tax barrels) by 5,000 Boe per "
        "day to 438,000 to 458,000 Boe per day.")
outlook(S316, P316, "Q3 2016 release", 2016, "the company expects to end 2016 at the high end of North American Onshore production guidance of 268,000 to 278,000 Boe per day and at the midpoint "
        "of International and Offshore production guidance of 170,000 to 180,000 Boe per day.")
outlook(S416, P416, "Q4 2016 release", 2017, "the company expects total company production to increase by approximately 10 percent annually from the fourth quarter of 2016 to the fourth quarter "
        "of 2018.")
outlook(S117, P117, "Q1 2017 release", 2017, "the company updated its 2017 North American production guidance to 256,000 to 264,000 Boe per day.")
f["guides"].sort(key=lambda g: (g["published"], g["fy"]))

# ── dividends and repurchases, dated records ──
rec = lambda sid, note, cap: {"published": sp(sid), "source": sid, "quarterly": 0.25, "note": note, "capital": cap}  # noqa: E731
DD = "DIVIDENDS DECLARED PER COMMON SHARE"
for p_, n_ in ((P114, 2), (P214, 4), (P314, 4), (P414, 4), (P115, 2), (P215, 4), (P315, 4), (P415, 4), (P116, 2), (P216, 4), (P316, 4), (P416, 4), (P117, 2), (P217, 4), (P317, 4)):
    assert row(p_, DD, n_)[0] == 0.25, p_
f["dividends"] += [
    rec(S413, "$0.25 a quarter: '" + quote(P413, "2014 quarterly dividend increased 25 percent to $0.25 per share") + "'",
        "dividend raised to $0.25 a quarter; '" + quote(P413, "11.2 million shares repurchased for $1 billion during 2013") + "'"),
    rec(S314, "$0.25 a quarter: dividends declared of $0.25 a common share in the quarter (Q3 2014 release)", "dividend $0.25 a quarter; '"
        + quote(P314, "This brings total shares repurchased as of Sept. 30 to approximately 32 million of the 40 million shares authorized.") + "'"),
    rec(S14, "$0.25 a quarter: '" + quote(K14, "The Company paid common stock dividends of $0.95 per share in 2014, $0.77 per share in 2013, and $0.66 per share in 2012.") + "'",
        "dividend $0.25 a quarter; repurchases: '" + quote(K14, "through December 31, 2014, has repurchased a total of 32.2 million shares at an average price of $88.96 per share.") + "'"),
    rec(S15, "$0.25 a quarter: '" + quote(K15, "The Company paid common stock dividends of $1.00 per share in 2015, $0.95 per share in 2014, and $0.77 per share in 2013.") + "'",
        "dividend $0.25 a quarter; repurchases: 'through December 31, 2014, had repurchased a total of 32.2 million shares at an average price of $88.96 per share', the same total as a year before"),
    rec(S16, "$0.25 a quarter: '" + quote(K16, "The Company paid common stock dividends of $1.00 per share in 2016, $1.00 per share in 2015, and $0.95 per share in 2014.") + "'",
        "dividend $0.25 a quarter; repurchases: 'through December 31, 2014, had repurchased a total of 32.2 million shares at an average price of $88.96 per share', the same total as two years before")]
quote(K15, "through December 31, 2014, had repurchased a total of 32.2 million shares at an average price of $88.96 per share")
quote(K16, "through December 31, 2014, had repurchased a total of 32.2 million shares at an average price of $88.96 per share")

# ── sales, pending deals and the new play: text only, each from the first Apache filing read that states it ──
TQ = "10-Q__*.rows.txt"
ACC = {"LU": "0001193125-14-192306", "AU": "0001193125-15-177807", "CA": "0001673379-17-000021", "CC": "0001673379-17-000027"}
SD = {k: src(ACC[k], f"Apache {t}", s) for k, t, s in (("LU", "Q1 2014 10-Q", "a pending sale"), ("AU", "Q1 2015 10-Q", "a completed sale and a pending one"), ("CA", "Q2 2017 10-Q", "a pending sale"),
                                                       ("CC", "Q3 2017 10-Q", "a completed sale"))}
X = lambda k, s: quote(path(ACC[k], TQ), s)  # noqa: E731
deal = lambda sid, status, t: {"published": sp(sid), "source": sid, "status": status, "text": t}  # noqa: E731
new = [
    deal(S413, "completed", "sales, completed in 2013: '" + quote(P413, "exiting production on the Gulf of Mexico Shelf, streamlining our Canada position and establishing our partnership with Sinopec "
         "in Egypt") + "'"),
    deal(S13, "pending", "a sale, pending: '" + quote(K13, "On February 12, 2014, Apache subsidiaries announced an agreement to sell all of its operations in Argentina to YPF Sociedad Anónima (YPF) for "
         "cash consideration of $800 million plus the assumption of $52 million of bank debt.") + "' The sale of a third of the Egyptian business to Sinopec was completed in November 2013"),
    deal(S114, "completed", "sales, completed: '" + quote(P114, "completing the sale of our Argentina operations and selected conventional natural gas properties in Western Canada") + "'"),
    deal(SD["LU"], "pending", "a sale, pending: '" + X("LU", "On May 8, 2014, Apache announced the sale of its Lucius and Heidelberg development projects and 11 primary term deepwater exploration "
         "blocks in the Gulf of Mexico to a subsidiary of Freeport-McMoRan Oil & Gas for $1.4 billion.") + "' Argentina was sold on March 12, 2014"),
    deal(S214, "planned", "a sale, completed: '" + quote(P214, "completing the sale of the non-producing Lucius and Heidelberg deepwater developments") + "'; planned: '" + quote(P214, "Apache intends to "
         "completely exit the Wheatstone and Kitimat LNG projects.") + "'"),
    deal(S414, "pending", "a sale, pending: '" + quote(P414, "In December, Apache entered into an agreement to sell its interests in the Wheatstone and Kitimat LNG projects along with certain other "
         "upstream assets in Australia.") + "' A sale, completed: '" + quote(P414, "On Dec. 31, 2014, Apache completed the previously announced sale of non-core properties in the Anadarko Basin and "
         "southern Louisiana and received net proceeds of $1.3 billion.") + "'"),
    deal(S115, "pending", "a sale, completed: '" + quote(P115, "the company closed the previously announced sale of its Wheatstone and Kitimat LNG projects to Woodside Petroleum for $3.7 billion of "
         "net proceeds.") + "'; '" + quote(P115, "the pending Australian asset sale") + "'"),
    deal(SD["AU"], "pending", "a sale, pending: '" + X("AU", "In April 2015, Apache announced the agreement to sell its Australian subsidiary Apache Energy Limited to a consortium of private equity funds "
         "managed by Macquarie Capital Group Limited and Brookfield Asset Management Inc. for cash consideration of $2.1 billion.") + "' The two LNG projects were sold in April 2015"),
    deal(S215, "completed", "sales, completed: '" + quote(P215, "Apache closed the sales of its LNG business and its remaining oil and gas assets in Australia") + "'"),
    deal(S415, "completed", "sales, completed: '" + quote(P415, "Apache completed the sale of its Yara Pilbara fertilizer plant in Australia and three North American gas processing facilities for total "
         "proceeds of $531 million.") + "'"),
    deal(S316, "announced", "no deal, but a new play, in no reserve or revenue figure yet: '" + quote(P316, "Apache announced the discovery of an immense unconventional play in the Delaware Basin, "
         "Alpine High.") + "'"),
    deal(S217, "announced", "a sale, announced: '" + quote(P217, "Announced the strategic exit from Canada, which streamlines the portfolio, increases leverage to the Permian and positively impacts "
         "financial metrics; revised 2017 guidance accordingly") + "'"),
    deal(SD["CA"], "pending", "a sale, pending: '" + X("CA", "In July 2017, Apache announced three separate transactions to sell its subsidiary Apache Canada Ltd. (ACL) and its Canadian operations for "
         "aggregate cash proceeds of approximately $713 million, subject to foreign exchange movements and customary closing adjustments.") + "'"),
    deal(SD["CC"], "completed", "a sale, completed: '" + X("CC", "In August of 2017, Apache completed the sale of its remaining Canadian operations for aggregate cash proceeds of approximately $478 "
         "million.") + "'")]
f["deals"] += sorted(new, key=lambda x: x["published"])

# ── the price series against the 10-Ks' own NYSE tables ──
QN = {"First": (1, 3), "Second": (4, 6), "Third": (7, 9), "Fourth": (10, 12)}


def gap(p, year, col, closes=False):
    """Closes: the FY2015 and FY2016 10-Ks' tables print the highest and lowest closing prices of 2015 and 2016."""
    worst, (ih, il) = 0, (2, 2) if closes else (0, 1)
    for q_, (a, b) in QN.items():
        v = [num(c.strip()) for c in rows_of(p, f"{q_} Quarter")[0].split("|")[1:] if NUM.match(c.strip())]
        v = [x for x in v if x > 20]
        hi, lo = v[2 * col], v[2 * col + 1]
        ds = [d for d in TDAYS if d[:4] == str(year) and a <= int(d[5:7]) <= b]
        worst = max(worst, abs(max(PX[d][ih] for d in ds) / hi - 1), abs(min(PX[d][il] for d in ds) / lo - 1))
    return round(worst * 100, 2)


for k_ in (K13, K14, K15):
    quote(k_, "was traded on the New York and Chicago Stock Exchanges and the NASDAQ National Market under the symbol “APA.”")
quote(K16, "was traded on the New York and Chicago Stock Exchanges and the NASDAQ Global Select Market under the symbol “APA.”")
for lab, p_, y_, c_ in (("FY2013 10-K, 2013", K13, 2013, 0), ("FY2014 10-K, 2014", K14, 2014, 0), ("FY2016 10-K, 2015 (closing prices)", K16, 2015, 1),
                           ("FY2016 10-K, 2016 (closing prices)", K16, 2016, 0)):
    f["price_check_pct"][lab] = gap(p_, y_, c_, "closing" in lab)
print("largest gap between Yahoo's quarterly highs and lows and the 10-Ks', %:", f["price_check_pct"])

f["sources"] = dict(sorted(f["sources"].items(), key=lambda x: int(x[0][2:])))
assert dump(cut_back(f)) == dump(old), "an earlier fact changed"
js = dump(f)
json.dump(CHECK, open(os.path.join(SP, "checklist_apa_2014.json"), "w"), ensure_ascii=False, indent=1)
if A.check:
    same = open(A.out, encoding="utf-8").read() == js
    print("identical" if same else "DIFFERS")
    sys.exit(0 if same else 1)
with open(A.out, "w", encoding="utf-8") as fh:
    fh.write(js)
for p in PR:
    print(p["quarter"], p["published"], p["release_time"][8:30], p["sales_b"], p["sales_pct"], "boe", p["boe_pct"], "loe", p["loe_boe"], p["loe_pct"], "m", p["pretax_margin"],
          p["margin_bp"], "eps", p["eps_q"], p["eps_q_prior"], p["eps_pct"], p["diluted_shares_m"], p["cash_b"], p["debt_note"], p["adj_note"][35:70], (p.get("fy_actual") or {}).get("fcf_note", ""))
for v in f["history_vintages"][7:]:
    print(v["published"], v["eps_normalized"], list(v["eps_excluded"]), v["revenue_usd_b"], v["diluted_shares_m"], v["groups"], v["prev_fy_margin"], v["tax_rate"], v["fcf_b"], v["prev_fy_boe"],
          v["prev_fy_boe_pct"], v["prev_fy_loe"], v["prev_fy_loe_pct"], v["sources"], v["note_sources"])
for x in f["dividends"][-5:] + f["deals"][-14:] + f["guides"][-10:]:
    print(x["published"], x["source"], x.get("quarterly", ""), (x.get("text") or x.get("display") or "")[:90])
