#!/usr/bin/env python3
"""Extend retro/facts/DVN.json with 2018-2021 (filings that count from 2018-01-01 to 2021-12-31), asserting that every earlier fact is
unchanged. Same discipline as the earlier generators: each raw figure is read from its own row by label (the row text is kept in the fact),
every rate, margin, change and one-off test is computed, every quotation is asserted present in its own filing word for word, and a verbatim
checklist is written. No filing after 2021-12-31 is cited. The downloads (keep them outside the repository):

    python3 retro/tools/edgar.py index 1090012 <dir>
    python3 retro/tools/edgar.py fetch 1090012 <dir> --from 2018-01-01 --to 2022-01-10 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A

    python3 -I retro/generators/dvn/gen_dvn_2018.py --filings <dir> [--facts-in <2008-2017 sheet>] [--out retro/facts/DVN.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_dvn_2018.json

--facts-in is the 2008-2017 sheet gen_dvn_2014.py writes; without it the sheet on disk is cut back to its facts of 2008-2017. Either way its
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
_ap.add_argument("--out", default=os.path.join(REPO, "retro", "facts", "DVN.json"))
_ap.add_argument("--check", action="store_true", help="compare with the sheet on disk, write nothing")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT, OLD_END = "2018-01-01", "2021-12-31", "2017-12-31"
OLD_SHA = "2e70b80f68ce78ed99350501a48459e401469f8223914d4557cf75ca87598f40"
CIK = 1090012
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("DVN")
off = chart["meta"]["gmtoffset"]
_q = chart["indicators"]["quote"][0]
PX = {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(): (h, l) for t, h, l in zip(chart["timestamp"], _q["high"], _q["low"])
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
    f["price_check_pct"] = {k: v for k, v in f["price_check_pct"].items() if k[:6] in ("FY2004", "FY2006", "FY2008", "FY2010", "FY2012", "FY2014", "FY2016")}
    return f


old = cut_back(json.load(open(A.facts_in or A.out, encoding="utf-8")))
assert hashlib.sha256(dump(old).encode()).hexdigest() == OLD_SHA, "the 2008-2017 facts differ from the committed 2008-2017 sheet"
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


def row(p, label, n, after=None, nth=0):
    """The n figures (None: however many) of the nth row whose first cell matches `label` after the line matching `after` (percent changes dropped)."""
    hits = rows_of(p, label, after)
    assert len(hits) > nth, (os.path.basename(p), label, after)
    x = re.sub(r"\s+", " ", hits[nth]).strip()
    v = [num(c) for c in (c.strip() for c in x.split("|")[1:]) if NUM.match(c)]
    assert n is None or len(v) == n, (os.path.basename(p), x, v, n)
    CHECK.setdefault(p, []).append(x)
    LAST_ROW.append(x)
    return v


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
    sid = f"DV{max(int(k[2:]) for k in f['sources']) + 1}"
    day, when = pub(acc)
    f["sources"][sid] = {"published": day, "filed": when, "title": title,
                         "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


sp = lambda s: f["sources"][s]["published"]  # noqa: E731
pct1 = lambda a, b: round((b / a - 1) * 100, 1) + 0.0          # + 0.0: no "-0.0"
usd = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"
mil = lambda v: f"${v:,.0f}M" if v >= 0 else f"$({-v:,.0f})M"
NAME = "Devon Energy Corporation"

# ── the quarterly prints: the earnings releases (8-K exhibit 99.1), each figure against the year-ago quarter as the release shows it ──
PR = []
NEXT = {1: "Q2 print (early August)", 2: "Q3 print (early November)", 3: "Q4 and full-year print (mid-February)", 4: "Q1 print (early May)"}
OPS, BAL = r"^CONSOLIDATED STATEMENTS OF EARNINGS( \(LEGACY DEVON\))?$", r"^CONSOLIDATED BALANCE SHEETS"
PTL = r"(Earnings \(loss\)|Earnings|Loss)( from continuing operations)? before income taxes"
CONT = r"(Net earnings \(loss\)|Net earnings|Net loss) from continuing operations"
NETD = r"(Net earnings \(loss\)|Net earnings|Net loss) attributable to Devon"
CORE = r"Core (earnings|loss)( \(loss\))?( attributable to Devon)? \(Non-GAAP\)"
qdays = lambda q, y: (dt.date(y + (q == 4), q % 4 * 3 + 1, 1) - dt.date(y, q * 3 - 2, 1)).days  # noqa: E731
ydays = lambda y: (dt.date(y + 1, 1, 1) - dt.date(y, 1, 1)).days  # noqa: E731
OILEQ = r"^(Total oil|Oil) equivalent \(MBoe/d\)"


def prt(acc, q, fy, ex, n, j, boe, note=""):
    """One release: `ex` the exhibit with the statements, `n` their columns, the quarter's figure first and the year-ago quarter's in column `j`;
    `boe` = (labels summed, columns, the year-ago column) of the production rows after the oil-equivalent header"""
    p, quarter = path(acc, f"{ex}__*.rows.txt"), f"Q{q} {fy}"
    sid = src(acc, f"Devon {quarter} results (8-K exhibits 99.1{'' if ex == 'EX-99.1' else ' and ' + ex[3:]})", f"{quarter}: revenues, production, lease operating expenses, pre-tax earnings, "
              "diluted EPS from continuing operations, cash and debt; production guidance")
    day, when = f["sources"][sid]["published"], f["sources"][sid]["filed"]
    m_ = re.search(r"OKLAHOMA CITY ?[—–-] ?(\w+)\.? ?(\d+), (\d{4})", text(path(acc, "EX-99.1__*.rows.txt"))[0])
    assert m_, (acc, "release date")
    k0 = len(LAST_ROW)
    pick = lambda v: (v[0], v[j])  # noqa: E731
    if boe is None:                               # Q1 2018: the first table has the quarter alone, so the five-quarter trend's fourth total
        x = row(p, "Total", 5, after="^PRODUCTION TREND", nth=3)
        assert row(p, "Total", 1, after=OILEQ) == [x[4]]
        daily = (x[4], x[0])
    else:
        labels, bn, bj = boe
        v = [row(p, lab, bn, after=OILEQ) for lab in labels]
        daily = (sum(x[0] for x in v), sum(x[bj] for x in v))
    days = (qdays(q, fy), qdays(q, fy - 1))
    vol = [round(x * d / 1000, 4) for x, d in zip(daily, days)]
    rev = pick(row(p, "Total revenues", n, after=OPS))
    if (fy, q) == (2017, 4):                      # the statement has no derivative line: the cash flow statement's adjustment, sign reversed
        dv = tuple(-x for x in row(p, "Commodity derivatives", 4)[:2])
    elif (fy, q) < (2020, 2):                     # settlements and valuation changes, printed under upstream revenues
        a, b = (pick(row(p, f"Derivative {t}", n, after=OPS)) for t in ("cash settlements", "valuation changes"))
        dv = (a[0] + b[0], a[1] + b[1])
    else:
        dv = pick(row(p, r"Oil, gas and NGL derivatives \(1\)", n, after=OPS))
    loe, pt = pick(row(p, "Lease operating expense", n, after=OPS)), pick(row(p, PTL, n, after=OPS))
    cont = pick(row(p, CONT if (fy, q) >= (2018, 2) else NETD, n, after=OPS))
    if (fy, q) < (2018, 2):
        e = row(p, "Diluted", n, after=OPS)
    elif (fy, q) < (2019, 4):
        e = row(p, r"Diluted (loss|earnings|earnings \(loss\)) from continuing operations per share", n, after=OPS)
    else:
        e = row(p, "Continuing operations", n, after=r"^(Basic and )?Diluted (net )?earnings \(loss\) per share:")
    e = pick(e)
    SH = r"Weighted average common shares outstanding"
    sh = pick(row(p, SH + " - basic and diluted", n) if (fy, q) == (2019, 1) else row(p, "Diluted", n, after="^" + SH))
    for a, b, c in zip(cont, sh, e):              # the EPS belongs to the row it is read beside
        assert abs(a / b - c) < max(0.05, abs(c) * 0.02), (quarter, a, b, c)
    if (fy, q) >= (2020, 4):                      # the balance sheet takes restricted cash in: the cash flow statement's reconciliation
        cash = row(p, "Cash(, cash equivalents and restricted cash| and cash equivalents)", 5, after="^Reconciliation of cash, cash equivalents and restricted cash:")[0]
    else:
        cash = row(p, "Cash and cash equivalents", 2, after=BAL)[0]
    enlink = (fy, q) <= (2018, 1)                 # Devon U.S. & Canada, EnLink, consolidated
    dd = [x for x in rows_of(p, r"Total debt( \(GAAP\))?(\(1\))?")][0]
    dd = row(p, r"Total debt( \(GAAP\))?(\(1\))?", len([c for c in dd.split("|")[1:] if NUM.match(c.strip())]))
    debt = f"total debt ${dd[-1] / 1e3:.3f}B, ${dd[1] / 1e3:.3f}B of it EnLink's" if enlink else f"total debt ${dd[0] / 1e3:.3f}B"
    x = re.sub(r"\s+", " ", rows_of(p, CORE)[0])
    adj = row(p, CORE, len(x.split("|")) - 1)[-1]  # the first table (continuing operations where there are two), its last column per share
    m, m0 = pt[0] / rev[0] * 100, pt[1] / rev[1] * 100
    u, u0 = loe[0] / vol[0], loe[1] / vol[1]
    eq, eq0 = e
    g = pct1(eq0, eq) if eq0 > 0 else round((eq - eq0) / abs(eq0) * 100 + 0.0, 1)
    PR.append({"quarter": quarter, "fy": fy, "q": q, "published": day, "release": f"{m_[1][:3]} {m_[2]}", "release_time": when, "source": sid,
               "raw": {"rev_m": rev[0], "rev_prior_m": rev[1], "pretax_m": pt[0], "pretax_prior_m": pt[1], "boe_mm": vol[0], "boe_prior_mm": vol[1],
                       "loe_m": loe[0], "loe_prior_m": loe[1], "deriv_m": dv[0], "deriv_prior_m": dv[1],
                       "boe_d": daily[0], "boe_d_prior": daily[1], "days": days[0], "days_prior": days[1]},
               "rows": LAST_ROW[k0:], "sales_b": round(rev[0] / 1000, 3), "sales_pct": pct1(rev[1], rev[0]), "boe_pct": pct1(vol[1], vol[0]), "loe_boe": round(u, 2),
               "loe_pct": pct1(u0, u), "pretax_margin": round(m + 0.0, 2), "pretax_margin_prior": round(m0 + 0.0, 2),
               "margin_bp": round((m - m0) * 100 + 0.0, 1), "eps_q": eq, "eps_q_prior": eq0, "eps_pct": g, "diluted_shares_m": sh[0],
               "shares_label": "diluted shares", "cash_b": round(cash / 1000, 3), "debt_note": debt,
               "rev_note": f"revenues ${rev[0]:,.0f}M vs ${rev[1]:,.0f}M a year earlier, with oil and gas derivatives of {mil(dv[0])} vs {mil(dv[1])} in them" + note,
               "boe_note": f"production {vol[0]:.1f} MMBoe vs {vol[1]:.1f} ({daily[0]:g} vs {daily[1]:g} MBoe a day)",
               "loe_note": f"lease operating expenses ${loe[0]:,.0f}M, ${u:.2f} a Boe vs ${u0:.2f}",
               "eps_note": f"GAAP diluted EPS from continuing operations {usd(eq)} vs {usd(eq0)}", "next_print": NEXT[q],
               "adj_note": f"the company's figure without the items it says analysts exclude, {usd(adj)} per diluted share for the quarter"})
    return p


T1, T3 = (("Total",), 4, 1), (("New Devon", r"U\.S\. divest assets"), 4, 1)
T5 = (("Total",), 5, 4)
SE = "; both quarters by the successful efforts method, adopted in the fourth quarter of 2017"
A606 = "; from January 2018 processing fees are in production expenses instead of netted from sales, the year-ago quarter as reported"
P417 = prt("0001193125-18-050576", 4, 2017, "EX-99.1", 4, 1, T1, SE)
P118 = prt("0001193125-18-146564", 1, 2018, "EX-99.1", 2, 1, None, A606)
P218 = prt("0001193125-18-233170", 2, 2018, "EX-99.1", 4, 1, T1, "; EnLink is in discontinued operations in both quarters" + A606)
P318 = prt("0001193125-18-319585", 3, 2018, "EX-99.1", 4, 1, T1, "; EnLink is in discontinued operations in both quarters" + A606)
P418 = prt("0001193125-19-044388", 4, 2018, "EX-99.4", 4, 1, T1, "; EnLink is in discontinued operations in the year-ago quarter" + A606)
P119 = prt("0001193125-19-129498", 1, 2019, "EX-99.3", 2, 1, (("Total",), 2, 1))
CAN = "; Canada is in discontinued operations in both quarters, and out of the production shown"
P219 = prt("0001193125-19-214098", 2, 2019, "EX-99.3", 4, 1, T3, CAN)
P319 = prt("0001193125-19-284744", 3, 2019, "EX-99.3", 5, 4, (("New Devon", r"U\.S\. divest assets"), 5, 4), CAN)
BAR = "; Canada and the Barnett Shale are in discontinued operations in both quarters, and out of the production shown"
P419 = prt("0001193125-20-040578", 4, 2019, "EX-99.3", 6, 5, T5, BAR)
P120 = prt("0001564590-20-021326", 1, 2020, "EX-99.3", 5, 4, T5, BAR)
P220 = prt("0001193125-20-209396", 2, 2020, "EX-99.3", 5, 4, T5, BAR)
P320 = prt("0001193125-20-281183", 3, 2020, "EX-99.3", 5, 4, T5, BAR)
P420 = prt("0001193125-21-045354", 4, 2020, "EX-99.3", 5, 4, T5, "; Devon alone, before the merger with WPX of January 7, 2021")
WPX = "; WPX is in the figures from the merger of January 7, 2021, and not in the year-ago quarter"
P121 = prt("0001193125-21-150039", 1, 2021, "EX-99.2", 5, 4, T5, WPX)
P221 = prt("0001193125-21-234972", 2, 2021, "EX-99.2", 5, 4, T5, WPX)
P321 = prt("0001193125-21-316952", 3, 2021, "EX-99.2", 5, 4, T5, WPX)
quote(P417, "All reported financial results contained within this release reflect this change in accounting policy.")
quote(P420, "CONSOLIDATED STATEMENTS OF EARNINGS (LEGACY DEVON)")
Q = {p["quarter"]: p for p in f["prints"] + PR}
f["prints"] += PR
# every Q4 release counts from the same day as its 10-K, which therefore supplies the full year on every date: no full-year actuals on the prints

# ── history vintages: the FY2017-FY2020 10-Ks, the ten fiscal years to the latest one, each year from the latest filing that reports it ──
LEAD = "Devon is a leading independent energy company engaged primarily in the exploration, development and production of oil, natural gas and NGLs."
RISK = ("Our financial condition, results of operations and the value of our properties are highly dependent on the general supply and demand for oil, gas and NGLs, "
        "which impact the prices we ultimately realize on our sales of these commodities.")
C17 = ("Limitations on greenhouse gas emissions could also adversely affect demand for oil and gas, which could lower the value of our reserves and have a material "
       "adverse effect on our profitability, financial condition and liquidity.")
C18 = ("These and the other regulatory, social and market risks relating to climate change described above could result in unexpected costs, increase our operating "
       "expense and reduce the demand for our products, which in turn could lower the value of our reserves and have a material adverse effect on our profitability, "
       "financial condition and liquidity.")
C19 = C18.replace("have a material adverse effect", "have an adverse effect")
OUT = "; its own days leave the P/E window"
CORE_RULE = "fair value changes, which recur in every period, so no figure excludes only the one-offs (the PEP core-earnings rule)" + OUT
prev = f["history_vintages"][-1]
MARKS = prev["normalization"].split("; ")[1]
assert "typically excluded by securities analysts" in MARKS
E9, E12 = prev["eps_excluded"]["2009"], prev["eps_excluded"]["2012"]


def tested(gaap, core, reading):
    """The AAPL FY2002 test and its AVGO mirror on every after-tax item the filing lists (the FY2010, FY2011 and FY2014 reading of this sheet): reported
    earnings over the earnings without them; distorted under a half or over two"""
    r = gaap / core
    assert (0.5 <= r <= 2) == (reading == "kept"), (gaap, core, r)
    return r


def vintage(acc, fy, n, ex_new, climate, tests, groups, theme, cloud, gap):
    """n: the years of Item 6 (5) or of the statements (3)"""
    global prev
    p, k, y2, y, y0 = path(acc, "10-K__*.rows.txt"), f"FY{fy}", f"FY{fy % 100:02d}", str(fy), str(fy - 1)
    sid, q4 = src(acc, f"{NAME} {k} 10-K", f"history vintage {k} ({fy - n + 1}-{fy}); the 'why' and the kind"), Q[f"Q4 {fy}"]
    assert sp(sid) == q4["published"], (fy, "the Q4 release and the 10-K count from the same day")
    yrs = [str(fy - i) for i in range(n)]
    ST = r"^Total revenues \|[^|]+\|[^|]+\|[^|]+$"      # the statement's own row, the first with three years
    if n == 5:
        SEL = r"^Item 6\. Selected Financial Data *$"
        rev = dict(zip(yrs, row(p, r"Total revenues( \(1\))?", 5, after=SEL)))
        eps = dict(zip(yrs, row(p, r"Diluted \([12]\)", 5, after=SEL)))
    else:
        rev = dict(zip(yrs, row(p, "Total revenues", 3)))
        eps = dict(zip(yrs, row(p, "Diluted earnings \\(loss\\) from continuing operations per share", 3, after=ST)))
    sh = {}                                       # the 10-K tabulates no diluted average with participating securities: the Q4 release's statement
    if fy < 2020:
        r = path(f["sources"][q4["source"]]["url"].split("/")[-1][:-4], {2017: "EX-99.1", 2018: "EX-99.4", 2019: "EX-99.3"}[fy] + "__*.rows.txt")
        v = row(r, "Diluted", 6 if fy == 2019 else 4, after="^Weighted average common shares outstanding")
        sh = {y: v[4]} if fy == 2019 else {y: v[2], y0: v[3]}
        shs = q4["source"]
    else:                                         # a loss: the basic count, participating securities in, as the releases print it
        v = row(p, "Common shares outstanding - total", 3)
        assert v[1] == prev["diluted_shares_m"]["2019"], v
        sh, shs = {y: v[0]}, sid
    o = {}
    for name, new, was, by in (("eps_normalized", eps, "eps_sources", sid), ("revenue_usd_b", {t: round(x / 1e3, 6) for t, x in rev.items()}, "revenue_sources", sid),
                               ("diluted_shares_m", sh, "shares_sources", shs)):
        o[name], o[was] = {}, {}
        for t in [str(t) for t in range(fy - 9, fy + 1)]:
            if t in new:
                o[name][t], o[was][t] = new[t], by
            elif t in prev[name]:
                o[name][t], o[was][t] = prev[name][t], prev[was][t]
    ex = {t: x for t, x in prev["eps_excluded"].items() if int(t) >= fy - 9}
    for t, (was, x) in ex_new.items():
        assert eps[t] == was, (fy, t, eps[t])
        ex[t] = x
    for t in eps:
        if t not in ex_new:
            ex.pop(t, None)                       # a year this 10-K reports is read anew
    for t in ex:
        o["eps_normalized"].pop(t, None)
        o["eps_sources"].pop(t, None)
    assert set(o["eps_normalized"]) | set(ex) == {str(t) for t in range(fy - 9, fy + 1)}, (fy, o["eps_normalized"])
    assert all(v > 0 for v in o["eps_normalized"].values()) and set(o["revenue_usd_b"]) == set(o["diluted_shares_m"]) == {str(t) for t in range(fy - 9, fy + 1)}
    pt, tx = row(p, PTL, 3, after=ST), row(p, r"Income tax expense( \(benefit\))?", 3, after=ST)
    cf = row(p, "Net cash from operating activities( - continuing operations)?", 3, after=ST)[0]
    cx = -row(p, "Capital expenditures", 3, after=ST)[0]
    bd = row(p, "Total", 2, after=r"^Combined \(MBoe/d\)")
    vol = (round(bd[0] * ydays(fy) / 1000, 1), round(bd[-1] * ydays(fy - 1) / 1000, 1))
    lb = row(p, "LOE", 2, after="^Per Boe:")
    lo = row(p, "LOE", 2, after="^Production Expenses$")
    assert abs(lo[0] / (bd[0] * ydays(fy) / 1000) - lb[0]) < 0.015, (fy, lo, bd, lb)
    g = groups(p)
    assert abs(sum(v[0] for v in g.values()) - rev[y]) < 1.5 and abs(sum(v[1] for v in g.values()) - rev[y0]) < 1.5, (fy, g)
    low = text(p)[0].lower()
    for w in ("cyclical", "commodity business", "e-commerce", "amazon", "retail", "television", "streaming", "broadcast", "crypto", "blockchain", "bitcoin"):
        assert w not in low, (fy, w)
    assert low.count("cloud") == cloud[0] and low.count("electric vehicle") == theme[0], fy
    loss = pt[0] < 0
    lost = [Q[f"Q4 {t}"]["source"] for t in ex if f"Q4 {t}" in Q]
    order = [sid] + [s for w in ("eps_sources", "revenue_sources", "shares_sources") for s in reversed(list(o[w].values()))]
    words = {"ECOMMERCE": f"the {k} 10-K contains none of the words 'retail', 'e-commerce' and 'Amazon'", "STREAMING": "nor 'television', 'broadcast' or 'streaming'"}
    if fy >= 2018:                                # EV live from 2020-01-01, CRYPTO from 2020-10-21: read on the 10-K in force then
        words.update(EV=theme[1], CRYPTO="nor 'crypto', 'blockchain' or 'bitcoin'")
    vv = {"company": NAME, "exchange": "NYSE", "business_line": prev["business_line"] if fy == 2017 else "oil and gas exploration, production and marketing",
          "margin_signal_name": "Pre-tax margin change", **o, "eps_excluded": dict(sorted(ex.items())),
          "eps_first_excluded": {}, "one_off_tests": tests(p), "published": sp(sid), "sources": list(dict.fromkeys(order)),
          "note_sources": list(dict.fromkeys(lost + [q4["source"]])), "fy_label": y2,
          "pe_window_start": None, "prev_fy_margin": round(pt[0] / rev[y] * 100, 2),
          "prev_fy_margin_note": f"{y2} {'loss' if loss else 'earnings'} from continuing operations before income taxes {mil(pt[0])} / total revenues "
                                 f"${rev[y]:,.0f}M ({k} 10-K)",
          "tax_rate": round(tx[0] / pt[0], 4), "tax_note": f"{y2} income tax {'benefit' if tx[0] < 0 else 'expense'} ${abs(tx[0]):,.0f}M / pre-tax {mil(pt[0])} ({k} 10-K)",
          "prev_fy_sales_growth": pct1(rev[y0], rev[y]), "prev_fy_boe": vol[0], "prev_fy_boe_pct": pct1(vol[1], vol[0]), "prev_fy_loe": lb[0],
          "prev_fy_loe_pct": pct1(lb[1], lb[0]), "franchise_source": f"{k} 10-K",
          "cash_b": q4["cash_b"], "fcf_b": round((cf - cx) / 1e3, 3), "fcf_label": y2,
          "fcf_note": f"operating cash flow ${cf:,.0f}M less capital expenditures ${cx:,.0f}M" + (", continuing operations" if fy > 2017 else "") + f" ({k} 10-K)",
          "groups": [[lab, round(v[0] / 1e3, 6), pct1(v[1], v[0])] for lab, v in g.items()], "groups_basis": f"{y2} revenues by product ({k} 10-K)",
          "kind": "DURABLE", "why": f"'{quote(p, LEAD)}' '{quote(p, RISK)}' (the {k} 10-K's own words; it does not call its business or its markets cyclical, so "
                                    "DURABLE, the MU rule)",
          "normalization": "GAAP diluted EPS from continuing operations before the cumulative effect of accounting changes, each year from the latest filing that "
          f"reports it; {MARKS}; {fy - n + 1}-{fy} from the {k} 10-K ({BASIS[fy]}), {fy - 9}-{fy - n} from the earlier ones (to 2012 by the full cost method, as published); each "
          "year was tested for one-offs on the items the latest filing lists for it",
          "cloud_words": cloud[1], "theme_words": words, "transition_quote": quote(p, climate), "gap_text": gap}
    f["history_vintages"].append(vv)
    prev = vv
    return p, sid


BASIS = {2017: "recast to the successful efforts method", 2018: "successful efforts, EnLink discontinued", 2019: "successful efforts, EnLink, Canada and the Barnett Shale discontinued",
         2020: "successful efforts, EnLink, Canada and the Barnett Shale discontinued"}


def core(p, i, gaap_row, core_row, reading):
    quote(p, gaap_row)
    quote(p, core_row)
    a, b = (num(x.split("|")[3]) for x in (gaap_row, core_row))
    return {"year": i, "earnings_m": a, "without_listed_items_m": b, "ratio": round(tested(a, b, reading), 3), "reading": reading}


def groups17(p):
    s = [r for r in rows_of(p, "Oil, gas and NGL sales") if len(r.split("|")) == 4]
    a, b = num(s[0].split("|")[3]), num(s[1].split("|")[3])
    quote(p, re.sub(r"\s+", " ", s[0]))
    quote(p, re.sub(r"\s+", " ", s[1]))
    d = row(p, "Total", 2, after=r"^Valuation changes \| 104")
    mk = row(p, "Marketing and midstream revenues", 3)
    return {"Oil, gas and natural gas liquids": (a, b), "Marketing, midstream and derivatives": (mk[0] + d[0], mk[1] + d[1])}


def groups18(p):
    s = [r for r in rows_of(p, "Oil, gas and NGL sales") if len(r.split("|")) == 4]
    a, b = num(s[0].split("|")[3]), num(s[1].split("|")[3])
    quote(p, re.sub(r"\s+", " ", s[0]))
    quote(p, re.sub(r"\s+", " ", s[1]))
    d, mk = row(p, "Total", 2, after=r"^Valuation changes \| 692"), row(p, "Marketing revenues", 2)
    return {"Oil, gas and natural gas liquids": (a, b), "Marketing and derivatives": (mk[0] + d[0], mk[1] + d[1])}


def groups19(p):
    A = "^The following table presents revenue from contracts with customers that are disaggregated"
    x = {t: row(p, lab, None, after=A) for t, lab in (("Oil", "Oil"), ("Gas", "Gas"), ("Natural gas liquids", "NGL"))}
    st = r"^(Upstream revenues|Oil, gas and NGL sales) \|[^|]+\|[^|]+\|[^|]+$"      # the statement's first row
    st = [y for y in text(p)[1] if re.search(st, y) and num(y.split("|")[1]) in (3355, 2695)][0]
    three = "3,355" not in st
    d = row(p, "Oil, gas and NGL derivatives", 3 if three else 2, after="^" + re.escape(st) if three else A)
    mk = row(p, "Marketing and midstream revenues", 3, after="^" + re.escape(st))
    return {**{t: (v[0], v[1]) for t, v in x.items()}, "Marketing, midstream and derivatives": (mk[0] + d[0], mk[1] + d[1])}


L13 = ("a loss: $(2.34) a diluted share from continuing operations, recast by the FY2017 10-K from the full cost to the successful efforts method ($(0.06) before)" + OUT)
L14 = ("a loss: $(2.08) a diluted share from continuing operations, recast by the FY2017 10-K from the full cost to the successful efforts method, which turns the "
       "earnings of $3.91 first reported into a loss" + OUT)
L15 = ("a loss: $(31.72) a diluted share from continuing operations, recast to the successful efforts method, after asset and exploration impairments of $11,131M after tax; the "
       "10-K's core $0.26 also removes " + CORE_RULE)
L16 = "a loss: $(2.09) a diluted share from continuing operations, recast to the successful efforts method; the 10-K's core figure is a loss too, $(0.73)" + OUT
D17 = ("distorted by one-off benefits: $1.70 a diluted share, $898M, of which the items the FY2017 10-K lists (asset sale gains, U.S. tax reform, a valuation allowance, a legal "
       "entity restructuring and fair value changes, less impairments) are $471M after tax; reported earnings are 2.10 times the $427M without them, over the double of the "
       "AAPL FY2002 test's mirror (the AVGO rule); the core $0.81 also removes " + CORE_RULE)
K17, S17 = vintage("0001564590-18-002582", 2017, 5, {"2013": (-2.34, L13), "2014": (-2.08, L14), "2015": (-31.72, L15), "2016": (-2.09, L16), "2017": (1.70, D17)}, C17,
                   lambda p: [core(p, 2017, "Earnings attributable to Devon (GAAP) | 896 | 1,078 | 898 | 1.70", "Core earnings attributable to Devon (Non-GAAP) | 686 | 510 | 427 | 0.81", "excluded")],
                   groups17, (0, ""), (0, "the FY2017 10-K does not contain the word 'cloud'"), "FY12-FY16 excluded: losses; FY17 excluded: one-off benefits over half its earnings")
assert 898 - 427 == 138 - 146 + 112 + 76 + 201 + 86 + 4
quote(K17, "Core earnings attributable to Devon (Non-GAAP) | 162 | 189 | 111 | 0.26")
quote(K17, "Core loss attributable to Devon (Non-GAAP) | (554) | (329) | (367) | (0.73)")
quote(K17, "Asset and exploration impairments | 17,914 | 11,955 | 11,131 | 27.37")
quote(K17, "In the fourth quarter of 2017, we changed our method of accounting for our oil and gas exploration and development activities from the full cost method to the successful efforts method.")

B18 = " a diluted share from continuing operations, successful efforts, EnLink discontinued"
K18, S18 = vintage("0001564590-19-003382", 2018, 5, {
    "2014": (-2.49, "a loss: $(2.49)" + B18 + " (earnings of $3.91 as first reported, by the full cost method)" + OUT),
    "2015": (-30.09, "a loss: $(30.09)" + B18 + OUT),
    "2016": (-1.14, "a loss: $(1.14)" + B18 + "; the 10-K's core figure is a loss too, $(0.73)" + OUT)}, C18,
    lambda p: [core(p, 2018, "Earnings attributable to Devon (GAAP) | 920 | 764 | 764 | 1.52", "Core earnings attributable to Devon (Non-GAAP) | 726 | 587 | 587 | 1.17", "kept"),
               core(p, 2017, "Earnings attributable to Devon (GAAP) | 773 | 758 | 758 | 1.43", "Core earnings attributable to Devon (Non-GAAP) | 559 | 397 | 397 | 0.75", "kept")],
    groups18, (0, "nor 'electric vehicle'"), (2, "the FY2018 10-K uses 'cloud' only in naming an accounting rule on cloud computing arrangements"), "")
quote(K18, "Core loss attributable to Devon (Non-GAAP) | (604) | (370) | (371) | (0.73)")
quote(K18, "Customer’s Accounting for Implementation Costs Incurred in a Cloud Computing Arrangement That is a Service Contract")

B19 = " a diluted share from continuing operations, successful efforts, EnLink, Canada and the Barnett Shale discontinued"
D18 = ("distorted by one-off benefits once Canada and the Barnett Shale are discontinued: $1.42 a diluted share, $714M, of which the items the FY2019 10-K lists for the year (fair value "
       "changes and asset sale gains, less impairments, debt retirement and restructuring) are $427M after tax; reported earnings are 2.49 times the $287M without them, over the double "
       "of the AAPL FY2002 test's mirror (the AVGO rule); the core $0.57 also removes " + CORE_RULE)
D17B = ("distorted once Canada and the Barnett Shale are discontinued: $0.06 a diluted share, $33M, under half of the $72M without the items the FY2019 10-K lists for the year (impairments "
        "and fair value changes, less asset sale gains; the AAPL FY2002 test); the core $0.13 also removes " + CORE_RULE)
L19 = ("a loss: $(0.21)" + B19 + ", after fair value changes in financial instruments of $480M after tax; the 10-K's core $1.08 also removes " + CORE_RULE)
EVW = "and names electric vehicles only among the 'technological advances affecting energy consumption and production' that move prices"
GAP = "FY12-FY16 and FY19 excluded: losses; FY17 and FY18 excluded: distorted by one-offs"
T18 = ("Earnings attributable to Devon (GAAP) | 944 | 714 | 714 | 1.42", "Core earnings attributable to Devon (Non-GAAP) | 394 | 287 | 287 | 0.57", "excluded")
K19, S19 = vintage("0001564590-20-005182", 2019, 5, {
    "2015": (-19.66, "a loss: $(19.66)" + B19 + OUT), "2016": (-1.72, "a loss: $(1.72)" + B19 + OUT), "2017": (0.06, D17B), "2018": (1.42, D18), "2019": (-0.21, L19)}, C19,
    lambda p: [core(p, 2018, *T18), core(p, 2017, "Earnings attributable to Devon (GAAP) | 40 | 33 | 33 | 0.06", "Core earnings attributable to Devon (Non-GAAP) | 108 | 72 | 72 | 0.13", "excluded")],
    groups19, (1, EVW), (0, "the FY2019 10-K does not contain the word 'cloud'"), GAP)
quote(K19, "Core earnings attributable to Devon (Non-GAAP) | 570 | 443 | 441 | 1.08")
quote(K19, "Fair value changes in financial instruments | 623 | 480 | 480 | 1.19")
quote(K19, "technological advances affecting energy consumption and production, including with respect to electric vehicles")

D18B = D18.replace("the FY2019 10-K lists", "the FY2020 10-K lists")
L20 = ("a loss: $(6.78)" + B19 + ", after asset and exploration impairments of $2,207M after tax; the 10-K's core figure is a loss too, $(0.18)" + OUT)
K20, S20 = vintage("0001564590-21-006239", 2020, 3, {"2018": (1.42, D18B), "2019": (-0.21, L19), "2020": (-6.78, L20)}, C19, lambda p: [core(p, 2018, *T18)],
                   groups19, (2, "and names electric vehicles only among the 'technological advances affecting energy consumption and production' that move prices and in a federal procurement order"),
                   (0, "the FY2020 10-K does not contain the word 'cloud'"), "FY12-FY16, FY19 and FY20 excluded: losses; FY17 and FY18 excluded: distorted by one-offs")
quote(K20, "Core loss attributable to Devon (Non-GAAP) | (34) | (56) | (65) | (0.18)")
quote(K20, "Core earnings attributable to Devon (Non-GAAP) | 570 | 443 | 441 | 1.08")
quote(K20, "Asset and exploration impairments | 2,847 | 2,207 | 2,207 | 5.87")
quote(K20, "technological advances affecting energy consumption and production, including with respect to electric vehicles")
quote(K20, "an order directing federal agencies to procure electric vehicles")

# ── the forecasts of oil, gas and NGL production (display only): the releases' own guidance tables ──
UNUSED = "a volume forecast, no input of method r2 (the XOM production rule)"
assert UNUSED == f["guides"][-1]["unused"]
FULL = {(4, 2017), (1, 2018), (2, 2018), (4, 2018), (1, 2019), (2, 2019), (4, 2019), (1, 2020), (2, 2020), (1, 2021), (2, 2021)}
for d in PR:
    acc, nq, k = f["sources"][d["source"]]["url"].split("/")[-1][:-4], d["q"] % 4 + 1, (d["q"], d["fy"])
    p = [x for x in glob.glob(os.path.join(SP, "*", acc, "EX-99*__*.rows.txt")) if re.search(r"^PRODUCTION GUIDANCE", open(x, encoding="utf-8").read(), re.M)]
    assert len(p) == 1, (acc, p)
    p = p[0]
    tail = text(p)[1][next(i for i, x in enumerate(text(p)[1]) if x.startswith("PRODUCTION GUIDANCE")):]
    hd = " ".join(tail[:2])
    if k == (4, 2020):
        assert "Full Year" in hd and "Quarter" not in hd, hd
        span = " for the full year, WPX included from January 7, 2021"
    else:
        assert f"Quarter {nq}" in hd and ("Full Year" in hd) == (k in FULL), (d["quarter"], hd)
        span = f" for the {['first', 'second', 'third', 'fourth'][nq - 1]} quarter" + (" and for the full year" if k in FULL else "")
    j0 = next(j for j, x in enumerate(tail) if re.match(OILEQ, x))
    x = tail[j0] if tail[j0].count("|") >= 2 else next(x for x in tail[j0:] if re.match(r"Total( – retained assets)? \|", x))
    x = re.sub(r"\s+", " ", x).strip()
    assert len(x.split("|")) == (5 if k in FULL else 3), x
    f["guides"].append({"fy": d["fy"] + (d["q"] == 4), "published": sp(d["source"]), "source": d["source"], "doc": f"{d['quarter']} release's guidance table, MBoe a day, low and high" + span,
                        "display": quote(p, x), "unused": UNUSED})
f["guides"].sort(key=lambda g: (g["published"], g["fy"]))

# ── dividends and repurchases, dated records: the quarterly rate, from September 2020 the fixed one; special and variable dividends are text ──
src_of = lambda quarter: Q[quarter]["source"]  # noqa: E731
rec = lambda sid, q, note, cap: {"published": sp(sid), "source": sid, "quarterly": q, "note": note, "capital": cap}  # noqa: E731
X1 = lambda acc: path(acc, "EX-99.1__*.rows.txt")  # noqa: E731
E8 = "8-K__*.rows.txt"
AEN, AEC, ACA, ACC, ABA, ABM, AWP, ABC, AVO, AWC = ("0001193125-18-186899", "0001193125-18-220645", "0001193125-19-162861", "0001193125-19-188543", "0001193125-19-317560", "0001564590-20-016686",
                                                    "0001193125-20-255422", "0001193125-20-262518", "0001193125-20-330300", "0001193125-21-004318")
SEN = src(AEN, "Devon 8-K: agreement to sell the interests in EnLink (Items 1.01 and 7.01)", "a pending sale; the repurchase program")
SEC_ = src(AEC, "Devon 8-K: EnLink sale completed (Item 2.01)", "a completed sale")
SCA = src(ACA, "Devon 8-K: agreement to sell the Canadian business (Item 1.01)", "a pending sale")
SCC = src(ACC, "Devon 8-K: Canadian sale completed (Item 2.01)", "a completed sale")
SBA = src(ABA, "Devon 8-K: agreement to sell the Barnett Shale assets (Items 1.01 and 2.06)", "a pending sale")
SBM = src(ABM, "Devon 8-K: Barnett Shale sale amended (Item 1.01)", "a pending sale, amended")
SQ2 = src("0001564590-20-036568", "Devon Q2 2020 10-Q", "a special dividend")
SWP = src(AWP, "Devon 8-K: merger agreement with WPX Energy (Items 1.01 and 7.01)", "a pending merger; the fixed plus variable dividend")
SBC = src(ABC, "Devon 8-K: Barnett Shale sale completed (Item 2.01)", "a completed sale")
SVO = src(AVO, "Devon 8-K: stockholders approve the share issue for the merger (Item 5.07)", "a pending merger")
SWC = src(AWC, "Devon 8-K: merger with WPX Energy completed (Item 2.01)", "a completed merger, paid in shares")
Q220 = path("0001564590-20-036568", "10-Q__*.rows.txt")
FX = "; the rate counts the fixed dividend only: the variable one is set each quarter on the cash flow of the quarter before, and special dividends are no rate either (the LYB rule)"
P119A, P418A, P419A, P320A, P420A, P121A, P221A, P321A = (path(a, "EX-99.1__*.rows.txt") for a in ("0001193125-19-129498", "0001193125-19-044388", "0001193125-20-040578", "0001193125-20-281183",
                                                          "0001193125-21-045354", "0001193125-21-150039", "0001193125-21-234972", "0001193125-21-316952"))
R08 = quote(P118, "approved a 33 percent increase to its quarterly common stock dividend to $0.08 per share, compared to the prior rate of $0.06 per share.")
R09 = quote(P418A, "The new quarterly dividend rate will be $0.09 per share, compared to the prior quarterly dividend of $0.08 per share.")
R11 = quote(P419A, "approved a 22 percent increase to its quarterly common stock dividend to $0.11 per share, compared to the prior rate of $0.09 per share.")
RFX = quote(X1(AWP), "The fixed dividend is paid quarterly at a rate of $0.11 per share and the target payout is approximately 10 percent of operating cash flow.")
VAR = quote(X1(AWP), "up to 50 percent of the remaining free cash flow on a quarterly basis will be distributed to shareholders through a variable distribution.")
f["dividends"] += [
    rec(src_of("Q4 2017"), 0.06, "$0.06 a quarter, unchanged: the rate of the FY2016 10-K", "dividend $0.06 a quarter; '" + quote(P417, "Looking beyond our initial priority of reducing up to $1.5 billion of "
        "debt from our upstream business, we plan to return excess cash flow from operations or divestitures to shareholders through both opportunistic share buybacks and dividend growth.") + "'"),
    rec(src_of("Q1 2018"), 0.08, f"$0.08 a quarter from the second quarter of 2018: '{R08}'", "dividend raised to $0.08 a quarter; '" + quote(P118, "As of the end of April, Devon had repurchased 6.2 "
        "million shares under the program at a total cost of $204 million") + "' of a $1 billion program"),
    rec(SEN, 0.08, f"$0.08 a quarter: '{R08}' (Q1 2018 release)", "dividend $0.08 a quarter; '" + quote(X1(AEN), "Devon’s board of directors has increased the size of the company’s share-repurchase "
        "authorization to $4 billion.") + "'"),
    rec(src_of("Q2 2018"), 0.08, f"$0.08 a quarter: '{R08}' (Q1 2018 release)", "dividend $0.08 a quarter; '" + quote(P218, "At the end of July, Devon had repurchased 24 million shares, or nearly 5 percent of "
        "outstanding shares, at a total cost of approximately $1 billion.") + "' of a $4 billion program"),
    rec(src_of("Q3 2018"), 0.08, f"$0.08 a quarter: '{R08}' (Q1 2018 release)", "dividend $0.08 a quarter; '" + quote(P318, "To date, Devon has repurchased 67 million shares, or nearly 13 percent of outstanding "
        "shares, at a total cost of approximately $2.7 billion.") + "'"),
    rec(src_of("Q4 2018"), 0.09, f"$0.09 a quarter from the second quarter of 2019: '{R09}'", "dividend raised to $0.09 a quarter; '" + quote(P418A, "authorized a $1 billion increase to the company’s previously "
        "announced $4 billion share-repurchase program, bringing the total repurchase program to $5 billion.") + "'"),
    rec(src_of("Q4 2019"), 0.11, f"$0.11 a quarter from the second quarter of 2020: '{R11}'", "dividend raised to $0.11 a quarter; '" + quote(P419A, "In the fourth quarter, Devon’s board of directors authorized a "
        "new $1 billion share-repurchase program") + "'"),
    rec(SQ2, 0.11, f"$0.11 a quarter: '{R11}' (Q4 2019 release); the special dividend is not a rate", "dividend $0.11 a quarter; '" + quote(Q220, "On August 4, 2020, our Board of Directors approved a $0.26 per share "
        "(approximately $100 million total) special dividend to be payable as of October 1, 2020, to holders of record as of August 14, 2020.") + "'"),
    rec(SWP, 0.11, f"$0.11 a quarter: '{RFX}'{FX}", f"dividend $0.11 a quarter, and from the closing of the merger '{VAR}'"),
    rec(src_of("Q4 2020"), 0.11, "$0.11 a quarter: '" + quote(P420A, "The variable dividend is in addition to Devon’s previously declared fixed quarterly dividend of $0.11 per share.") + f"'{FX}",
        "fixed dividend $0.11 a quarter; '" + quote(P420A, "declared an industry-first variable cash dividend of $128 million, or $0.19 per share.") + "'"),
    rec(src_of("Q1 2021"), 0.11, "$0.11 a quarter: '" + quote(P121A, "Both the fixed quarterly dividend of $0.11 per share and the variable dividend of $0.23 per share are payable on Jun. 30, 2021") + f"'{FX}",
        "fixed dividend $0.11 a quarter; '" + quote(P121A, "declared a fixed-plus-variable dividend of $0.34 per share based on the company’s first quarter financial performance.") + "'"),
    rec(src_of("Q2 2021"), 0.11, f"$0.11 a quarter: the fixed part of the $0.49 declared{FX}", "fixed dividend $0.11 a quarter; '" + quote(P221A, "Devon’s board declared a fixed-plus-variable dividend of $0.49 per share.") + "'"),
    rec(src_of("Q3 2021"), 0.11, f"$0.11 a quarter: the fixed part of the $0.84 declared{FX}", "fixed dividend $0.11 a quarter; '" + quote(P321A, "Devon’s board declared a fixed-plus-variable dividend of $0.84 per share.")
        + "'; '" + quote(P321A, "the authorization of a $1.0 billion share-repurchase program.") + "'")]
quote(P221, "Fixed quarterly dividend ($0.11/share)")
quote(P321, "Fixed quarterly dividend ($0.11/share)")
f["dividends"].sort(key=lambda x: x["published"])

# ── asset sales, the merger and closings: text only, each from the first Devon filing read that states it ──
deal = lambda sid, status, t: {"published": sp(sid), "source": sid, "status": status, "text": t}  # noqa: E731
f["deals"] += [
    deal(S17, "planned", "a plan, in no figure: '" + quote(K17, "We further enhanced our financial strength by completing approximately $415 million of our announced $1 billion asset divestiture program in 2017. "
         "We anticipate closing the remaining divestitures in 2018.") + "'"),
    deal(src_of("Q1 2018"), "pending", "agreed or closed sales of $1.1 billion, of a target above $5 billion: '" + quote(P118, "In March, Devon advanced this divestiture goal by announcing the sale of its Johnson County asset in "
         "the southern portion of the Barnett Shale position for $553 million.") + "'"),
    deal(SEN, "pending", "pending, EnLink still consolidated in every figure shown: '" + quote(X1(AEN), "entered into an agreement to sell its aggregate ownership interests in EnLink Midstream Partners, LP (NYSE: ENLK) and "
         "EnLink Midstream, LLC (NYSE: ENLC) to an affiliate of Global Infrastructure Partners") + "' for $3.125 billion"),
    deal(SEC_, "completed", "completed: '" + quote(path(AEC, E8), "On July 18, 2018, the transactions contemplated by the Purchase Agreement were completed") + "', the sale of the interests in EnLink for $3.125 billion; "
         "EnLink is still consolidated in the latest release's figures"),
    deal(src_of("Q2 2018"), "completed", "completed: '" + quote(P218, "In mid-July, Devon completed the sale of its ownership interests in EnLink Midstream Partners, LP (NYSE: ENLK) and EnLink Midstream, LLC (NYSE: ENLC) for "
         "$3.125 billion.") + "'"),
    deal(src_of("Q3 2018"), "completed", "completed: '" + quote(P318, "To date, total proceeds from Devon’s divestiture program have now reached $4.7 billion") + "', the EnLink interests among them"),
    deal(src_of("Q4 2018"), "planned", "a plan, Canada and the Barnett Shale still in every figure shown: '" + quote(P418A, "The company expects to complete the separation of its Canadian and Barnett Shale assets by the end of 2019.") + "'"),
    deal(SCA, "pending", "pending, Canada still in every figure shown: '" + quote(path(ACA, E8), "agreed to sell substantially all of their oil and gas assets and operations in Canada to the Purchaser for CAD$3,775,000,000 in "
         "cash") + "' (Canadian Natural Resources); the separation of the Barnett Shale assets planned"),
    deal(SCC, "completed", "completed: '" + quote(path(ACC, E8), "On June 27, 2019, the transactions contemplated by the Purchase Agreement were completed, pursuant to which the Sellers received proceeds, net of purchase price "
         "adjustments, of CAD $3.4 billion (USD $2.6 billion) from the Purchaser.") + "' (the Canadian business, still in the latest release's figures); the separation of the Barnett Shale assets planned"),
    deal(src_of("Q2 2019"), "completed", "completed: the sale of the Canadian business for USD $2.6 billion, on June 27, 2019; the separation of the Barnett Shale assets planned"),
    deal(SBA, "pending", "pending, the Barnett Shale still in every figure shown: '" + quote(path(ABA, E8), "agreed to sell its Barnett Shale assets (the “Assets”) to the Purchaser for $770 million in cash") + "' (BKV); '" +
         quote(path(ABA, E8), "The Company expects to recognize a non-cash, pre-tax charge to earnings of approximately $650 million to $750 million in the fourth quarter of 2019") + "'"),
    deal(src_of("Q4 2019"), "pending", "pending: the sale of the Barnett Shale assets to BKV for $770 million, agreed on December 17, 2019; the assets are in discontinued operations"),
    deal(SBM, "pending", "pending: the Barnett Shale sale amended, '" + quote(path(ABM, E8), "reducing the amount of the closing payment from $770 million to $570 million") + "' with earnout payments, and the closing moved to "
         "December 31, 2020"),
    deal(src_of("Q2 2020"), "pending", "pending: the Barnett Shale sale for $570 million; '" + quote(path("0001193125-20-209396", "EX-99.1__*.rows.txt"), "Accelerating Barnett Shale closing to Oct. 1, 2020, from previously scheduled "
         "date of Dec. 31, 2020") + "'"),
    deal(SWP, "pending", "pending, in no figure: a merger with WPX Energy, '" + quote(path(AWP, E8), "structured as an all-stock merger of equals") + "', each WPX share for '" + quote(path(AWP, E8), "0.5165 (the “Exchange Ratio”) "
         "shares of common stock, par value $0.10 per share, of the Company") + "'; the Barnett Shale sale for $570 million"),
    deal(SBC, "completed", "completed: '" + quote(path(ABC, E8), "On October 1, 2020, the transaction contemplated by the Amended Agreement was completed, pursuant to which the Seller received proceeds, net of purchase price "
         "adjustments, of $490 million from the Purchaser") + "' (the Barnett Shale assets); pending, in no figure: the all-stock merger with WPX Energy, 0.5165 Devon shares for each WPX share"),
    deal(SVO, "pending", "pending, in no figure: the all-stock merger with WPX Energy, 0.5165 Devon shares for each WPX share, approved by the stockholders; '" + quote(path(AVO, E8), "the Company expects the closing of the "
         "transactions contemplated by the Merger Agreement to occur on or about January 7, 2021.") + "'"),
    deal(SWC, "completed", "completed on January 7, 2021, in no figure or share count shown yet: the all-stock merger with WPX Energy, 0.5165 Devon shares for each WPX share"),
    deal(src_of("Q4 2020"), "completed", "completed on January 7, 2021, in no figure or share count of the quarter: the all-stock merger with WPX Energy, 0.5165 Devon shares for each WPX share"),
    deal(src_of("Q1 2021"), "completed", "completed on January 7, 2021: the all-stock merger with WPX Energy, in the figures and the share count from that day")]
quote(P118, "Devon is targeting asset divestiture proceeds in excess of $5 billion.")
quote(P118, "have increased total divestiture proceeds over the past year to $1.1 billion.")
quote(path(AEN, E8), "for aggregate consideration of $3,125,000,000")
quote(path(ABM, E8), "an extension of the scheduled closing date from April 15, 2020 to December 31, 2020")
quote(path(AWC, E8), "Merger Agreement")
quote(path("0001193125-21-046154", "8-K_A__*.rows.txt"), "on January 7, 2021, East Merger Sub, Inc.")
f["deals"].sort(key=lambda x: x["published"])

# ── the price series against the last 10-K that tabulates quarterly prices ──
ENDS = {"March 31": (1, 3), "June 30": (4, 6), "September 30": (7, 9), "December 31": (10, 12)}
worst = 0
for y in (2016, 2017):
    for e, (a, b) in ENDS.items():
        hi, lo = row(K17, f"{e}, {y}", 3)[:2]
        ds = [d for d in TDAYS if d[:4] == str(y) and a <= int(d[5:7]) <= b]
        worst = max(worst, abs(max(PX[d][0] for d in ds) / hi - 1), abs(min(PX[d][1] for d in ds) / lo - 1))
f["price_check_pct"]["FY2017 10-K, 2016-2017"] = round(worst * 100, 2)
print("largest gap between Yahoo's quarterly highs and lows and the 10-Ks', %:", f["price_check_pct"])

f["sources"] = dict(sorted(f["sources"].items(), key=lambda x: int(x[0][2:])))
assert dump(cut_back(f)) == dump(old), "an earlier fact changed"
js = dump(f)
json.dump(CHECK, open(os.path.join(SP, "checklist_dvn_2018.json"), "w"), ensure_ascii=False, indent=1)
if A.check:
    same = open(A.out, encoding="utf-8").read() == js
    print("identical" if same else "DIFFERS")
    sys.exit(0 if same else 1)
with open(A.out, "w", encoding="utf-8") as fh:
    fh.write(js)
for p in PR:
    print(p["quarter"], p["published"], p["release"], p["sales_b"], p["sales_pct"], "boe", p["raw"]["boe_d"], p["raw"]["boe_d_prior"], p["boe_pct"], "loe", p["loe_boe"], p["loe_pct"], "m",
          p["pretax_margin"], p["margin_bp"], "eps", p["eps_q"], p["eps_q_prior"], p["eps_pct"], p["diluted_shares_m"], p["cash_b"], p["debt_note"], p["adj_note"][60:85],
          p["raw"]["deriv_m"], p["raw"]["deriv_prior_m"])
for v in f["history_vintages"][11:]:
    print(v["published"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["groups"], v["prev_fy_margin"], v["tax_rate"], v["fcf_b"], v["prev_fy_boe"],
          v["prev_fy_boe_pct"], v["prev_fy_loe"], v["prev_fy_loe_pct"], list(v["eps_excluded"]), v["one_off_tests"], v["sources"], v["note_sources"])
for x in f["dividends"][-13:] + f["deals"][-20:] + f["guides"][-16:]:
    print(x["published"], x["source"], x.get("quarterly", ""), x.get("fy", ""), (x.get("text") or x.get("display") or "")[:90])
