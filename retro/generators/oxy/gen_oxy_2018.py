#!/usr/bin/env python3
"""Extend retro/facts/OXY.json with 2018-2021 (filings that count from 2018-01-01 to 2021-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_oxy_2014.py: each raw figure is read from its own row by label (the row text is kept in the
fact), every rate, margin and change is computed, every quotation is asserted present in its own filing word for word, and a verbatim checklist
is written. No filing after 2021-12-31 is cited. The downloads (keep them outside the repository):

    python3 retro/tools/edgar.py index 797468 <dir>
    python3 retro/tools/edgar.py fetch 797468 <dir> --from 2018-01-01 --to 2021-12-31 --forms 8-K 8-K/A 10-Q 10-K 10-K/A

    python3 -I retro/generators/oxy/gen_oxy_2018.py --filings <dir> [--facts-in <2008-2017 sheet>] [--out retro/facts/OXY.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_oxy_2018.json

--facts-in is the 2008-2017 sheet gen_oxy_2014.py writes; without it the sheet on disk is cut back to its facts of 2008-2017. Either way its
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
_ap.add_argument("--out", default=os.path.join(REPO, "retro", "facts", "OXY.json"))
_ap.add_argument("--check", action="store_true", help="compare with the sheet on disk, write nothing")
ARGS = _ap.parse_args()
SP = os.path.abspath(ARGS.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT, OLD_END = "2018-01-01", "2021-12-31", "2017-12-31"
OLD_SHA = "1c618e5f8c1a07174714e6bfc21a1c6264464a050c6b83aa93e049413dfa2e52"
CIK = 797468
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("OXY")
off = chart["meta"]["gmtoffset"]
_q = chart["indicators"]["quote"][0]
day_of = lambda t: dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()  # noqa: E731
PX = {day_of(t): (h, l, c) for t, h, l, c in zip(chart["timestamp"], _q["high"], _q["low"], _q["close"]) if h is not None}
LATER = {day_of(v["date"]): v["numerator"] / v["denominator"] for v in chart["events"]["splits"].values()}   # Yahoo's factors, by date
TRADED = lambda d: __import__("math").prod(x for e, x in LATER.items() if e > d)      # Yahoo's price times this is the price as traded  # noqa: E731
TDAYS = sorted(PX)
LISTS = ("history_vintages", "prints", "guides", "dividends", "listings", "events", "splits", "distributions", "company_names", "deals")
dump = lambda o: json.dumps(o, ensure_ascii=False, indent=1) + "\n"  # noqa: E731
OWN_KEYS = ("FY2017 10-K",)            # this range's price checks


def cut_back(f):
    """The sheet with the facts published by OLD_END only."""
    f = copy.deepcopy(f)
    f["sources"] = {k: s for k, s in f["sources"].items() if s["published"] <= OLD_END}
    for k in LISTS:
        f[k] = [x for x in f[k] if x["published"] <= OLD_END]
    f["price_check_pct"] = {k: v for k, v in f["price_check_pct"].items() if not k.startswith(OWN_KEYS)}
    return f


old = cut_back(json.load(open(ARGS.facts_in or ARGS.out, encoding="utf-8")))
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
    if t in ("—", "--", "–", "-", "―"):
        return 0.0
    v = float(t.strip("()"))
    return -v if t.startswith("(") else v


NUM = re.compile(r"^\$?\s*\(?\$?[\d,]*\.?\d+\)?$|^[—–―-]$")


def row(p, label, n, after=None, nth=0):
    """The n figures of the nth row whose first cell matches `label` after the line matching `after` (footnotes and percent changes dropped)."""
    lines, i0 = text(p)[1], 0
    if after:
        i0 = next(i for i, x in enumerate(lines) if re.search(after, x)) + 1
    hits = [x for x in lines[i0:] if "|" in x and re.fullmatch(label, x.split("|")[0].strip())]
    assert len(hits) > nth, (os.path.basename(p), label, after)
    x = re.sub(r"\s+", " ", hits[nth]).strip()
    v = [num(c) for c in (c.strip() for c in x.split("|")[1:]) if NUM.match(c)]
    if len(v) == 10 and 7 <= n < 10 and not any(v[n - 1:9]):      # a table with a dash for each quarter still to come
        v = v[:n - 1] + v[9:]
    assert len(v) == n, (os.path.basename(p), x, v, n)
    CHECK.setdefault(p, []).append(x)
    LAST_ROW.append(x)
    return v


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): at or after 16:00 ET, the next trading day."""
    t = dt.datetime.fromisoformat(ROWS[acc][1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, " + ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session")
    assert START <= day <= CUT, acc
    return day, when


def src(acc, title, supports):
    sid = f"OX{max(int(k[2:]) for k in f['sources']) + 1}"
    day, when = pub(acc)
    f["sources"][sid] = {"published": day, "filed": when, "title": title,
                         "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


sp = lambda s: f["sources"][s]["published"]  # noqa: E731
pct1 = lambda a, b: round((b / a - 1) * 100, 1) + 0.0          # noqa: E731   + 0.0: no "-0.0"
usd = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"  # noqa: E731
mil = lambda v: f"${v:,.0f}M" if v >= 0 else f"$({-v:,.0f})M"  # noqa: E731
NAME = "Occidental Petroleum Corporation"
exhibit = lambda acc, k: path(acc, f"EX-99.{k}__*.rows.txt")  # noqa: E731


def chg(a, b):
    """a change over the year-ago figure; over a year-ago loss's absolute value (the CAT rule, build_oxy.py's check_print)"""
    return pct1(a, b) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)


# ── the quarterly prints: the earnings releases (8-K exhibit 99.1), all accepted after the close but the Q1 2019 one ──
PR, ACC = [], {}
MONTH = lambda d: ("early", "mid", "late")[min(2, (int(d[8:]) - 1) // 10)] + " " + dt.date.fromisoformat(d).strftime("%B")  # noqa: E731


def next_print(quarter):
    """the next print, at the part of the month in which that quarter's release came a year before"""
    q, y = int(quarter[1]), int(quarter[-4:])
    nq, ny = q % 4 + 1, y + (q == 4)
    was = [p for p in old["prints"] + PR if p["quarter"] == f"Q{nq} {ny - 1}"]
    d = dt.datetime.strptime(f"{was[0]['release']} {was[0]['published'][:4]}", "%b %d %Y").date().isoformat()
    return f"Q{nq} {'and full-year ' if nq == 4 else ''}print ({MONTH(d)})"


def release_day(p, acc):
    m = re.search(r"(?:For Immediate Release: |HOUSTON *[—–-]+ *)(\w+) (\d+), (\d{4})", text(p)[0])
    assert m, (acc, "release date")
    return f"{m[1][:3]} {m[2]}"


def add(acc, q, fy, r):
    """One print from its raw figures `r`."""
    p, quarter = exhibit(acc, 1), f"Q{q} {fy}"
    sid, day, when = r["sid"], f["sources"][r["sid"]]["published"], f["sources"][r["sid"]]["filed"]
    (rev, rev0), (chem, chem0), (prod, prod0), (pt, pt0), (e, e0), (g, g0) = (r[k] for k in ("rev", "chem", "prod", "pt", "eps", "gaap"))
    m, m0 = pt / rev * 100, pt0 / rev0 * 100
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "release": release_day(p, acc), "release_time": when, "source": sid,
         "raw": {"rev_m": rev, "rev_prior_m": rev0, "pretax_m": pt, "pretax_prior_m": pt0, "prod_mboed": prod, "prod_prior_mboed": prod0, "chem_m": chem, "chem_prior_m": chem0},
         "rows": None, "sales_b": round(rev / 1000, 3), "sales_pct": pct1(rev0, rev), "prod_pct": pct1(prod0, prod), "chem_pct": pct1(chem0, chem),
         "pretax_margin": round(m + 0.0, 2), "pretax_margin_prior": round(m0 + 0.0, 2), "margin_bp": round((m - m0) * 100 + 0.0, 1),
         "eps_q": e, "eps_q_prior": e0, "eps_pct": chg(e0, e), "diluted_shares_m": r["shares"], "cash_b": r["cash_b"], "debt_note": r["debt_note"],
         "rev_note": f"net sales ${rev:,.0f}M vs ${rev0:,.0f}M a year earlier",
         "prod_note": f"production {prod:,.0f} thousand BOE a day vs {prod0:,.0f}, {r['prod_basis']}",
         "chem_note": f"chemical net sales ${chem:,.0f}M vs ${chem0:,.0f}M",
         "eps_note": f"{r['word']} per diluted share {usd(e)} vs {usd(e0)} ({r['gaap_word']} {usd(g)} vs {usd(g0)})", "next_print": next_print(quarter)}
    if "fya" in r:
        d["fy_actual"] = r["fya"]
    d["rows"] = LAST_ROW[r["k0"]:]
    PR.append(d)
    ACC[quarter] = acc


def full_year(fy, quarter, basis, eps, was, rev, sh, pt, tax, prod, chem, cash_b, cf, cx, note):
    fl = f"FY{fy % 100:02d}"
    a = {"fy": fy, "fy_label": fl, "eps": eps, "restates": {str(fy - 1): was} if was > 0 else {}, "eps_basis": basis, "revenue_usd_b": round(rev[0] / 1000, 6),
         "diluted_shares_m": sh, "margin": round(pt / rev[0] * 100, 2), "margin_note": f"{fl} pre-tax income {mil(pt)} / net sales ${rev[0]:,.0f}M ({quarter} release)",
         "tax_rate": round(tax / pt, 4), "tax_note": f"{fl} income taxes {mil(tax)} / pre-tax {mil(pt)} ({quarter} release)",
         "sales_growth": pct1(rev[1], rev[0]), "prod": prod[0], "prod_pct": pct1(prod[1], prod[0]), "chem": chem[0], "chem_pct": pct1(chem[1], chem[0]),
         "cash_b": cash_b, "fcf_b": round((cf + cx) / 1000, 3),
         "fcf_note": f"operating cash flow from continuing operations {mil(cf)} less capital expenditures {mil(-cx)} ({quarter} release)", "note": note}
    if round(rev[1] / 1000, 6) != REV[fy - 1]:                      # the release restates the year before (2019, with Algeria back in continuing operations)
        a["restates_revenue"] = {str(fy - 1): round(rev[1] / 1000, 6)}
    REV[fy], REV[fy - 1] = round(rev[0] / 1000, 6), round(rev[1] / 1000, 6)
    if eps <= 0:
        a["eps_excluded"] = LOSS[fy]
    return a


SUP = "{}: net sales, chemical net sales, production, pre-tax income, core or adjusted results per share, cash and debt"
LOSS = {2016: old["history_vintages"][-1]["eps_excluded"]["2016"], 2020: "a loss: $(3.91) a diluted share on the company's own adjusted income, $(17.06) GAAP"}
REV = {2016: old["history_vintages"][-1]["revenue_usd_b"]["2016"]}
ONE_OFFS = {  # the year's items before tax, in the Q4 release's own detail (the one-off test of the section's EPS rule); 2019's and 2020's lists also hold marks to market
    2017: ["Asset sales gains (losses) | 48 | - | 59 | - | 107 | - | 510 | 81 | 56 | 647", "Asset impairments and related items | - | - | - | 24 | 24 | - | - | - | (397) | (397)",
           "Asset and equity investment gains (losses) | - | - | - | - | - | - | 94 | - | - | 94", "Asset impairments and related items | - | - | (160) | - | (160) | - | - | - | (120) | (120)",
           "Taxes (b) | 33 | - | 36 | 355 | 424 | - | (216) | (28) | 636 | 392", "The 2017 amount included benefits recognized due to the change in federal tax law and tax rate."],
    2018: ["Asset impairments and related items | - | - | - | (4) | (4) | - | - | (196) | (220) | (416)", "Asset and equity investment gains | - | 94 | - | - | 94 | - | - | 902 | 5 | 907"],
    2019: ["Asset impairments | - | - | - | - | - | - | - | (285) | (3) | (288)", "Oil collars MTM | - | - | - | - | - | - | - | 75 | (182) | (107)",
           "WES stand up and other asset impairments | - | - | - | - | - | - | - | - | (1,002) | (1,002)", "Interest rate swap MTM, net | - | - | - | - | - | - | - | - | 30 | 30",
           "Anadarko acquisition-related costs | - | - | - | - | - | - | (50) | (924) | (673) | (1,647)", "Bridge loan financing fees | - | - | - | - | - | - | (57) | (65) | - | (122)",
           "Interest rate swap MTM, net | - | - | - | - | - | - | - | (53) | 175 | 122", "Warrants gains MTM | - | - | - | - | - | - | - | 20 | 61 | 81"],
    2020: ["Asset impairments | — | — | (285) | (3) | (288) | (282) | (5,514) | (21) | (87) | (5,904)", "Oil and natural gas collars MTM | — | — | 75 | (182) | (107) | 952 | 5 | 110 | (3) | 1,064",
           "WES stand up and other asset impairments | — | — | — | (1,002) | (1,002) | (1,458) | (7) | (2,729) | — | (4,194)",
           "Interest rate swap MTM, net | — | — | (53) | 175 | 122 | (669) | 4 | 88 | 149 | (428)", "Warrants gains MTM | — | — | 20 | 61 | 81 | 84 | (79) | — | — | 5"]}


def total_sales(p, n):
    """The net sales total: the line after the segment eliminations in the consolidated statement (without a label to 2019, 'Total' from 2020)."""
    lines = text(p)[1]
    i = next(i for i, x in enumerate(lines) if x.strip() == "Net sales")
    i = next(j for j in range(i, i + 8) if lines[j].startswith("Eliminations |")) + 1
    x = re.sub(r"\s+", " ", lines[i]).strip()
    v = [num(c) for c in (c.strip() for c in x.split("|")) if NUM.match(c)]
    assert len(v) == 5 + n and (len(x.split("|")) == 5 + n or x.startswith("Total | ")), (p, x)
    CHECK.setdefault(p, []).append(x)
    LAST_ROW.append("Net sales, total: " + x)
    return v


def sched(acc, q, fy):
    """a release by quarterly schedules: last year's quarters and year, then this year's quarters and the year (to date)"""
    p, quarter, n, adj = exhibit(acc, 1), f"Q{q} {fy}", q + 1, (fy, q) >= (2019, 3)
    k0, sid = len(LAST_ROW), src(acc, f"Occidental {quarter} results (8-K exhibit 99.1)", SUP.format(quarter))
    i, word, S1 = 5 + q - 1, "Adjusted" if adj else "Core", r"^SCHEDULE 1$"
    pick = lambda v: (v[i], v[q - 1])  # noqa: E731
    year = lambda v: (v[5 + q], v[4])  # noqa: E731
    T = lambda label, after=S1, nth=0: row(p, label, 5 + n, after, nth)  # noqa: E731
    rev, chem = total_sales(p, n), T("Chemical", r"^Net sales$")
    prod = T(r"Worldwide - Continuing Operations \(M\w+(/D)?\)") if adj else T(r"Worldwide \(MBOE/D\)", r"^Production - Reported$")
    eps, gaap = T(word + r" EPS - Diluted( \(Non-GAAP\))? \(\$/share\)"), T(r"Reported EPS - Diluted \(\$/share\)")
    core = T(r"Adjusted (income|loss|income \(loss\)) attributable to common stockholders( \(Non-GAAP\))?( \(\$ millions\))?" if adj else r"Core Income( \(Loss\))?( \(Non-GAAP\))? \(\$ millions\)")
    sh = T(r"Diluted \(millions\)")
    two = (fy, q) >= (2021, 2)                                      # from the Q2 2021 release a second count, for the adjusted figure
    csh = T(r"Diluted \(millions\)", nth=1) if two else sh
    H = r"^Reported (Results|Income \(Loss\)) \|"
    pt = T(r"(Pre-tax Income( \(Loss\))?|Income \(loss\) from continuing operations before taxes)", H)
    fed = T("Federal and state", H)
    fgn = T("(Foreign|International)", H, 1)                         # the second row of that name: taxes, after the oil and gas line
    ic = T(r"(Net Income|Income \([Ll]oss\) [Ff]rom [Cc]ontinuing [Oo]perations)", H)
    assert all(abs(pt[j] + fed[j] + fgn[j] - ic[j]) < 1.5 for j in (i, q - 1, 4)), (quarter, "pre-tax income, taxes and income from continuing operations")
    assert abs(core[i] / csh[i] - eps[i]) < 0.02, (quarter, core[i], csh[i], eps[i])
    B = r"^CURRENT ASSETS$"
    bal = lambda label: row(p, label, 4 + q, after=B)[-1]  # noqa: E731
    c, cm = bal("Cash and cash equivalents"), bal("Current maturities of long-term debt")
    rc = bal("Restricted cash and restricted cash equivalents") if adj else 0.0
    ltd = bal("Long-term debt, net - Occidental") + bal("Long-term debt, net - WES Midstream") if (2019, 3) <= (fy, q) <= (2020, 4) else bal("LONG-TERM DEBT, NET")
    r = dict(sid=sid, k0=k0, rev=pick(rev), chem=pick(chem), prod=pick(prod), pt=pick(pt), eps=pick(eps), gaap=pick(gaap), shares=sh[i], cash_b=round(c / 1e3, 3),
             debt_note=(f"restricted cash ${rc / 1e3:.3f}B, " if rc else "") + f"total debt ${(cm + ltd) / 1e3:.3f}B",
             prod_basis="continuing operations" if adj else "as reported, sold operations in", word="adjusted income" if adj else "core results",
             gaap_word="GAAP, net income of the common stockholders" if adj else "GAAP, net income")
    if q == 4:
        cf, cx = T("Operating (- continuing operations|cash flow)"), T("Capital expenditures")
        for s in ONE_OFFS[fy]:
            quote(p, s)
        gy, ey = year(gaap), year(eps)
        assert (ey[1] > 0) or ey[1] == -1.01, "the year before, still a loss in this release"
        r["fya"] = full_year(fy, quarter, r["word"] + " per diluted share", ey[0], ey[1], year(rev), sh[9], pt[9], -(fed[9] + fgn[9]), year(prod), year(chem), r["cash_b"], cf[9], cx[9],
                             f"{r['word']} of {usd(ey[0])} a diluted share (GAAP {usd(gy[0])}, net income); {fy - 1} at the {usd(ey[1])} of the same table"
                             + (", still a loss and excluded" if ey[1] <= 0 else "")
                             + ("; a loss on the company's own figure, so the year is excluded" if ey[0] <= 0 else "")
                             + ("; the figure also leaves out marks to market on oil collars, interest rate swaps and warrants" if adj else ""))
        assert ey[0] > 0 or LOSS[fy] == f"a loss: {usd(ey[0])} a diluted share on the company's own adjusted income, {usd(gy[0])} GAAP"
    add(acc, q, fy, r)


for a_ in (("0001104659-18-009023", 4, 2017), ("0001104659-18-031309", 1, 2018), ("0001104659-18-050512", 2, 2018), ("0001104659-18-065986", 3, 2018), ("0001104659-19-007510", 4, 2018),
           ("0001104659-19-026944", 1, 2019), ("0001104659-19-043003", 2, 2019), ("0001104659-19-059568", 3, 2019), ("0001104659-20-026174", 4, 2019), ("0000797468-20-000008", 1, 2020),
           ("0000797468-20-000026", 2, 2020), ("0000797468-20-000032", 3, 2020), ("0000797468-21-000005", 4, 2020), ("0000797468-21-000016", 1, 2021), ("0000797468-21-000027", 2, 2021),
           ("0000797468-21-000035", 3, 2021)):
    sched(*a_)
Q = {p["quarter"]: p for p in PR}
f["prints"] += PR
FA = {y: Q[f"Q4 {y}"]["fy_actual"] for y in (2017, 2018, 2019, 2020)}
assert [(a["eps"], *a["restates"].values()) for a in FA.values()] == [(0.89,), (5.01, 0.89), (1.45, 5.01), (-3.91, 1.45)]

# ── history vintages: the FY2017-FY2020 10-Ks, the ten fiscal years to the latest one, each year from the latest filing that reports it ──
VV = "Volatile global and local commodity pricing strongly affect Occidental’s results of operations."
CS = {2017: "Occidental's financial results correlate closely to the prices it obtains for its products, particularly oil and, to a lesser extent, natural gas and NGLs, and its chemical products."}
CS[2018] = CS[2017].replace("NGLs", "NGL")
CS[2019] = CS[2018].replace("'", "’")
CS[2020] = "Occidental’s financial results correlate closely to the prices it obtains for its products, particularly oil and, to a lesser extent, NGL and its chemical products and natural gas."
RESV = {2017: "Occidental had proved reserves at year-end 2017 of 2,598 million BOE", 2018: "Occidental had proved reserves at year-end 2018 of 2,752 million BOE",
        2019: "Occidental had proved reserves from continuing operations at year-end 2019 of 3,827 million barrels of oil equivalent",
        2020: "Occidental had proved reserves from continuing operations at year-end 2020 of 2,911 MMboe"}
GHG = {2017: "Consequently, government actions designed to reduce emissions of greenhouse gases could have an adverse effect on Occidental’s business, financial condition and results of operations."}
GHG[2018] = GHG[2019] = GHG[2020] = GHG[2017].replace("financial condition and results of operations", "financial condition, results of operations, cash flows and reserves")
CLD = {2017: "Use of the internet, cloud services and other public networks exposes Occidental’s business and that of other third parties with whom Occidental does business to cyber-attacks"}
CLD[2018] = CLD[2019] = CLD[2017].replace("cloud services and", "cloud services, mobile communication systems and")
CLD[2020] = CLD[2018].replace("cyber-attacks", "cyber attacks")
PRODL = {2017: r"Total Production \(MBOE\) \(a\)", 2018: r"Total Production \(MBOE\) \(a\)", 2019: "Total Production from Ongoing Operations", 2020: "Total Production from Ongoing Operations"}
prev = old["history_vintages"][-1]


def reads(p, fy):
    """each live theme read on the 10-K's own words (the FCX and COP encoding)"""
    t = text(p)[0].lower()
    assert not [w for w in ("e-commerce", "ecommerce", "amazon", "streaming", "electric vehicle", "electric car", "cryptocurrenc", "blockchain", "bitcoin", "digital currenc") if w in t], fy
    assert t.count("cloud") == 1, fy
    n = re.search(r"of ([\d,]+) (million|MMboe)", quote(p, RESV[fy]))[1]
    o = {"OFFSHORE": "out of scope, offshore delivery of consulting and IT services is not an oil and gas producer's business",
         "CLOUD": f"out of scope, the 10-K names cloud services once, as a network it uses: '{quote(p, CLD[fy])}'",
         "ECOMMERCE": "out of scope, the 10-K names neither e-commerce nor Amazon", "STREAMING": "out of scope, the 10-K does not contain the word streaming",
         "ENERGY_TRANSITION": f"in scope, the 10-K counts {n} million barrels of oil equivalent of proved oil and gas reserves and names climate policy as a risk"}
    if fy >= 2018:                                    # the first 10-K in force on EV's live date
        o["EV"] = "out of scope, the company makes no vehicles or parts for them and retails no fuel, and the 10-K does not name electric vehicles"
    if fy >= 2019:                                    # the first 10-K in force on CRYPTO's
        o["CRYPTO"] = "out of scope, the company runs no payments network, bank or exchange, and the 10-K names neither cryptocurrencies nor blockchains"
    return o


def vintage(acc, fy):
    global prev
    p, k, fl, y, y0 = path(acc, "10-K__*.rows.txt"), f"FY{fy}", f"FY{fy % 100:02d}", str(fy), str(fy - 1)
    sid, q4 = src(acc, f"{NAME} {k} 10-K", f"history vintage {k} ({fy - 4}-{fy}); the dividend; the 'why'"), Q[f"Q4 {fy}"]
    a, yrs = q4["fy_actual"], [str(fy - i) for i in range(5)]
    rev = dict(zip(yrs, row(p, "Net sales", 5)))
    sh = dict(zip(yrs, row(p, "Total diluted weighted[ -]average common shares", 3)))
    eps = {**({y: a["eps"]} if a["eps"] > 0 else {}), **a["restates"]}
    excl = {t: x for t, x in {**prev["eps_excluded"], **({y: LOSS[fy]} if a["eps"] <= 0 else {})}.items() if int(t) > fy - 10}
    o = {}
    for name, new, was, s in (("eps_normalized", eps, "eps_sources", q4["source"]), ("revenue_usd_b", {t: round(x / 1e3, 6) for t, x in rev.items()}, "revenue_sources", sid),
                              ("diluted_shares_m", sh, "shares_sources", sid)):
        o[name], o[was] = {}, {}
        for t in [str(t) for t in range(fy - 9, fy + 1)]:
            if name == "eps_normalized" and t in excl:
                assert t not in new
                continue
            o[name][t], o[was][t] = (new[t], s) if t in new else (prev[name][t], prev[was][t])
    new_form = fy >= 2019                             # the statement of the FY2019 10-K puts equity income and the marks on swaps and warrants before this line
    pt = row(p, r"Income (\(loss\) )?from continuing operations before income taxes" if new_form else r"INCOME (\(LOSS\) )?BEFORE INCOME TAXES AND OTHER ITEMS", 3)
    tx = [-x for x in row(p, r"Income tax (expense|benefit \(expense\))" if new_form else r"\(Provision for\) benefit from domestic and foreign income taxes", 3)]
    cf, cx = row(p, "Operating cash flow from continuing operations", 3)[0], -row(p, "Capital expenditures", 5)[0]
    ca = row(p, "Cash and cash equivalents", 2)[0]
    g = {lab: row(p, pat, 3)[:2] for lab, pat in (("Oil and Gas", "Oil and [Gg]as"), ("Chemical", "Chemical"))}
    m, el = row(p, "(Midstream and [Mm]arketing|Marketing and Midstream)", 3)[:2], row(p, r"Eliminations( \(a\))?", 3)[:2]
    g["Midstream and marketing, net of eliminations"] = [rev[t] - g["Oil and Gas"][i] - g["Chemical"][i] for i, t in enumerate((y, y0))]
    assert all(abs(g["Midstream and marketing, net of eliminations"][i] - m[i] - el[i]) < 1.5 for i in (0, 1)), fy
    pr = row(p, PRODL[fy], 3)
    assert (rev[y], pr[0], g["Chemical"][0]) == (round(a["revenue_usd_b"] * 1e3, 3), a["prod"], a["chem"]), (fy, "the release and the 10-K agree")
    assert abs(sh[y] - a["diluted_shares_m"]) < 0.05, fy
    assert not re.search(r"cyclical|commodit(y|ies) business|core (results|earnings|income)", text(p)[0], re.I), sid
    seam = ("; from 2009 without the Argentine operations (discontinued), the years before with them" if fy == 2017 else "") + (
        "; from 2013 without the California operations (discontinued), the years before with them")
    lost = " and ".join(sorted(excl))
    es = sorted(set(o["eps_sources"].values()), key=lambda s: -int(s[2:]))
    if q4["source"] not in es:
        es = [q4["source"]] + es
    label = "income before taxes and other items" if not new_form else "income from continuing operations before taxes"
    vv = {"company": NAME, "exchange": "NYSE", "business_line": prev["business_line"], "margin_signal_name": "Pre-tax margin change", **o,
          "eps_excluded": excl, "eps_first_excluded": {}, "published": sp(sid), "sources": [sid] + es,
          "note_sources": sorted(({s for w in ("revenue_sources", "shares_sources") for s in o[w].values()}) - {sid, *es}, key=lambda s: -int(s[2:])),
          "fy_label": fl, "pe_window_start": None, "prev_fy_margin": round(pt[0] / rev[y] * 100, 2),
          "prev_fy_margin_note": f"{fl} {label} {mil(pt[0])} / net sales ${rev[y]:,.0f}M ({k} 10-K)",
          "tax_rate": round(tx[0] / pt[0], 4), "tax_note": f"{fl} income taxes {mil(tx[0])} / pre-tax {mil(pt[0])} ({k} 10-K)",
          "prev_fy_sales_growth": pct1(rev[y0], rev[y]), "prev_fy_prod": pr[0], "prev_fy_prod_pct": pct1(pr[1], pr[0]), "prev_fy_chem": g["Chemical"][0],
          "prev_fy_chem_pct": pct1(g["Chemical"][1], g["Chemical"][0]), "franchise_source": f"{k} 10-K", "last_eps_basis": a["eps_basis"],
          "cash_b": round(ca / 1e3, 3), "fcf_b": round((cf - cx) / 1e3, 3), "fcf_label": fl,
          "fcf_note": f"operating cash flow from continuing operations ${cf:,.0f}M less capital expenditures ${cx:,.0f}M ({k} 10-K)",
          "groups": [[lab, round(v[0] / 1e3, 6), pct1(v[1], v[0])] for lab, v in g.items()], "groups_basis": f"{fl} net sales by segment ({k} 10-K)",
          "kind": "DURABLE", "why": f"'{quote(p, VV)}' '{quote(p, CS[fy])}' (the {k} 10-K's own words; it does not call its business or its markets cyclical, so DURABLE, the MU rule)",
          "normalization": "the company's earnings per share excluding significant items ('earnings before special items', then 'core earnings' or 'core results'"
                           + (", 'adjusted income' from the Q3 2019 release, whose list also holds marks to market on oil collars, interest rate swaps and warrants" if fy >= 2019 else "")
                           + "), each year from the latest filing that prints it per share (the ACN, XOM and COP rule): on diluted shares" + seam
                           + "; each year was tested for one-offs on its own Q4 release; " + lost + " excluded, " + ("a loss" if len(excl) == 1 else "losses")
                           + " on the company's own figure too",
          "theme_reads": reads(p, fy)}
    vv["reserves_words"] = "counts " + re.search(r"of ([\d,]+) ", RESV[fy])[1] + f" million barrels of oil equivalent of proved reserves at the end of {fy}"
    vv["transition_quote"] = quote(p, GHG[fy])
    f["history_vintages"].append(vv)
    prev = vv
    return p, sid


K17, S17 = vintage("0000797468-18-000005", 2017)
K18, S18 = vintage("0000797468-19-000004", 2018)
K19, S19 = vintage("0000797468-20-000004", 2019)
K20, S20 = vintage("0000797468-21-000009", 2020)

# ── other filings ──
form = lambda acc: path(acc, "8-K__*.rows.txt")  # noqa: E731
rp = lambda x: exhibit(ACC[x], 1)  # noqa: E731
A = {"bid": ("0000950157-19-000473", "the proposal to acquire Anadarko (Item 8.01, exhibit 99.1)", "a proposed acquisition"),
     "pref": ("0000950157-19-000529", "Berkshire Hathaway's preferred stock and warrant (Items 1.01, 3.02 and 8.01)", "the financing of the proposal"),
     "total": ("0000950157-19-000537", "the agreement to sell Anadarko's African assets to Total and the revised proposal (Items 1.01, 5.03 and 8.01)", "a planned sale; the revised terms"),
     "merger": ("0000950157-19-000572", "the merger agreement with Anadarko (Items 1.01 and 8.01)", "the agreed acquisition"),
     "psa": ("0000950157-19-000836", "the purchase and sale agreement with Total (Item 1.01)", "the agreed sale"),
     "close": ("0000950157-19-000864", "completion of the acquisition of Anadarko (Items 1.01, 2.01, 3.03 and 8.01)", "the completed acquisition; the shares issued"),
     "apc": ("0001140361-19-014971", "Anadarko legacy asset guidance (Item 7.01)", "an outlook for production"),
     "pre3": ("0001140361-19-018395", "preliminary third quarter results (Item 2.02)", "an outlook for production"),
     "pre4": ("0001140361-20-002770", "preliminary fourth quarter results (Item 2.02)", "an outlook for production"),
     "ghana": ("0001140361-20-012186", "Total's waiver on the Ghana assets (Items 1.01 and 7.01)", "a planned sale given up"),
     "wts": ("0001140361-20-016673", "the warrant agreement for the distribution to common stockholders (Item 1.01)", "the ratio, the record date and the distribution date of the warrants"),
     "wtd": ("0001140361-20-017320", "the distribution of the warrants (Item 8.01)", "the completed distribution")}
A = {k: (acc, src(acc, f"Occidental 8-K: {t}", s)) for k, (acc, t, s) in sorted(A.items(), key=lambda x: pub(x[1][0])[0])}
q10 = {k: (acc, src(acc, f"{NAME} {k} 10-Q", "the dividend rate")) for k, acc in (("Q1 2020", "0000797468-20-000010"), ("Q2 2020", "0000797468-20-000027"))}

# ── the outlooks: production and chemical segment earnings, display only ──
U_P = "a volume outlook, no input of method r2 (the XOM production rule)"
U_C = "one segment's earnings, no input of method r2 (the MSFT segment rule)"
assert {g["unused"] for g in old["guides"]} == {U_P, U_C}


def outlook(fy, q, s, quarter=None, k=None, kind="production"):
    p, sid, doc = (rp(quarter), Q[quarter]["source"], f"{quarter} release") if quarter else (form(A[k][0]), A[k][1], f"8-K filed {ROWS[A[k][0]][0]}")
    f["guides"].append({"fy": fy, "q": q, "kind": kind, "published": sp(sid), "source": sid, "doc": doc, "display": quote(p, s), "unused": U_P if kind == "production" else U_C})


outlook(2018, None, "2018 capital budget of $3.9 billion and estimated production growth of 8 to 12 percent, with 40 percent annual growth in Permian Resources", "Q4 2017")
outlook(2019, None, "2019 estimated production growth of 9 to 11%, with 30+% annual growth in Permian Resources", "Q4 2018")
outlook(2019, 3, "Anadarko Legacy Asset Guidance Third Quarter 2019 U.S. Production: 585 – 630 Mboed", k="apc")
outlook(2019, 3, "Reported production from continuing operations for the third quarter of 2019 is expected to be 1,100 – 1,120 MBOED", k="pre3")
outlook(2019, 4, "Occidental expects to report production from continuing operations for the fourth quarter of 2019 of 1,402 thousand barrels of oil equivalent per day (MBOED)", k="pre4")
outlook(2020, None, "Annual production is expected to grow 2% in 2020 with the full-year capital budget of $5.2 - $5.4 billion.", k="pre4")
outlook(2020, None, "In light of the market disruption caused by COVID-19, full-year 2020 guidance has been withdrawn", "Q1 2020")
outlook(2021, None, "$2.9 billion capital budget to sustain 2021 production in line with the fourth quarter of 2020", "Q4 2020")
outlook(2021, None, "Raised total year pre-tax guidance for OxyChem to $1.0 billion", "Q1 2021", kind="chemical")
outlook(2021, None, "OxyChem on track for record earnings with total year pre-tax guidance of $1.25 billion", "Q2 2021", kind="chemical")
outlook(2021, None, "OxyChem generated record earnings and increased total year pre-tax guidance to $1.45 billion", "Q3 2021", kind="chemical")
f["guides"].sort(key=lambda g: (g["published"], g["fy"], g["q"] or 0, g["kind"]))

# ── dividends and repurchases, dated records: each rate from the first filing read that states it ──
rec = lambda sid, q, note, cap: {"published": sp(sid), "source": sid, "quarterly": q, "note": note, "capital": cap}  # noqa: E731
dq = lambda p, s: "'" + quote(p, s) + "'"  # noqa: E731
DV = lambda x, n: row(rp(x), "DIVIDENDS PER COMMON SHARE", 5 + n)  # noqa: E731
assert DV("Q2 2018", 3)[6] == 0.77 and DV("Q3 2018", 4)[7] == 0.78 and DV("Q2 2019", 3)[6] == 0.78 and DV("Q3 2019", 4)[7] == 0.79 and DV("Q1 2020", 2)[5] == 0.79 and DV("Q2 2020", 3)[6] == 0.01
TQ = lambda acc: path(acc, "10-Q__*.rows.txt")  # noqa: E731
f["dividends"] += [
    rec(S17, 0.77, "$0.77 a quarter: " + dq(K17, "On February 8, 2018, a quarterly dividend of $0.77 per share was declared on the common stock"),
        "dividend $0.77 a quarter; " + dq(K17, "No shares were purchased under the program in 2017 and 2016.")),
    rec(Q["Q1 2018"]["source"], 0.77, "$0.77 a quarter: the first quarter's in the Q1 2018 release's table of dividends per share",
        "dividend $0.77 a quarter; " + dq(rp("Q1 2018"), "Intend to resume share repurchase program in 2018")),
    rec(Q["Q2 2018"]["source"], 0.77, "$0.77 a quarter: the second quarter's in the Q2 2018 release's table of dividends per share; the release says only that the dividend was raised",
        dq(rp("Q2 2018"), "Increased dividend for 16th consecutive year") + "; " + dq(rp("Q2 2018"), "Share repurchases targeted at over $2 billion in the next 12 to 18 months")),
    rec(Q["Q3 2018"]["source"], 0.78, "$0.78 a quarter: the third quarter's in the Q3 2018 release's table of dividends per share",
        "dividend raised to $0.78 a quarter; " + dq(rp("Q3 2018"), "Share repurchases of $887 million")),
    rec(S18, 0.78, "$0.78 a quarter: " + dq(K18, "Occidental's current annual dividend rate of $3.12 per share"),
        "dividend $0.78 a quarter; a repurchase program of 185 million shares " + dq(K18, "of which 46.9 million may yet be purchased under the repurchase program.")),
    rec(Q["Q3 2019"]["source"], 0.79, "$0.79 a quarter: the third quarter's in the Q3 2019 release's table of dividends per share",
        "dividend raised to $0.79 a quarter; " + dq(rp("Q3 2019"), "Returned $600 million to shareholders")),
    rec(S19, 0.79, "$0.79 a quarter: " + dq(K19, "Occidental’s current annualized dividend rate of $3.16 per share"),
        "dividend $0.79 a quarter; a repurchase program of 185 million shares " + dq(K19, "of which 44.2 million may yet be purchased under the repurchase program.")),
    rec(q10["Q1 2020"][1], 0.11, "$0.11 a quarter: " + dq(TQ(q10["Q1 2020"][0]), "our Board of Directors approved a reduction in our quarterly dividend to $0.11 per share from $0.79 per share, effective July 2020"),
        "dividend cut to $0.11 a quarter from July 2020; a repurchase program of 185 million shares (FY2019 10-K)"),
    rec(q10["Q2 2020"][1], 0.01, "$0.01 a quarter: " + dq(TQ(q10["Q2 2020"][0]), "Reduced the quarterly common stock dividend to $0.01 per share from $0.79 per share, effective July 2020"),
        "dividend cut to $0.01 a quarter; a repurchase program of 185 million shares (FY2019 10-K)"),
    rec(S20, 0.01, "$0.01 a quarter: " + dq(K20, "Occidental’s current annualized dividend rate is $0.04 per share."),
        "dividend $0.01 a quarter; " + dq(K20, "In 2020, no shares were purchased under the program."))]

# ── sales, purchases, Anadarko, its financing and the warrants: text only, each from the first filing read that makes it public ──
deal = lambda sid, t: {"published": sp(sid), "source": sid, "text": t}  # noqa: E731
R = lambda x: Q[x]["source"]  # noqa: E731
F8 = lambda k, s: dq(form(A[k][0]), s)  # noqa: E731
f["deals"] += [
    deal(R("Q2 2018"), "announced, in no figure: " + dq(rp("Q2 2018"), "Occidental has agreed to monetize certain non-core domestic midstream assets")),
    deal(R("Q3 2018"), "completed: " + dq(rp("Q3 2018"), "In September 2018, Occidental closed on the sale of certain domestic midstream assets for total consideration of $2.6 billion")
         + "; the end of a contract: " + dq(rp("Q3 2018"), "Qatar Petroleum’s decision to take over operatorship and ownership of the Idd El-Shargi North Dome offshore field in Qatar upon the contract "
                                                          "expiration in October 2019")),
    deal(A["bid"][1], "a proposal, in no figure: " + F8("bid", "its proposal (the “Proposal”) to acquire Anadarko Petroleum Corporation (“Anadarko”) for $76.00 per Anadarko share")),
    deal(A["pref"][1], "a proposal and its financing, in no figure: " + F8("pref", "Occidental has agreed to issue and sell to the Investor, and the Investor has agreed to purchase from Occidental for an "
         "aggregate purchase price of $10 billion in cash: (1) 100,000 shares of a new series of preferred stock") + " (the investor is Berkshire Hathaway)"),
    deal(A["total"][1], "a proposal, its financing and a sale tied to it, in no figure: " + dq(path(A["total"][0], "EX-99.1__*.rows.txt"), "to acquire Anadarko for $76.00 per share comprised of $59.00 in cash "
         "and 0.2934 shares of Occidental common stock per share of Anadarko common stock.") + "; $10 billion of preferred stock for Berkshire Hathaway; Anadarko's African assets to Total "
         + F8("total", "for $8.8 billion in cash")),
    deal(A["merger"][1], "agreed, in no figure: " + F8("merger", "Merger Subsidiary will merge with and into Anadarko (the “Merger”), with Anadarko as the surviving corporation.") + " Anadarko's holders receive "
         + F8("merger", "$59.00 in cash (without interest) and 0.2934 of a share of common stock of Occidental") + " for each share"),
    deal(R("Q2 2019"), "agreed, in no figure: Anadarko (" + dq(rp("Q2 2019"), "Anadarko shareholder vote scheduled for August 8; acquisition anticipated to close promptly thereafter") + "); a venture: "
         + dq(rp("Q2 2019"), "Formed strategic partnership with Ecopetrol to develop Midland Basin acreage for proceeds of $750 million in cash plus $750 million of carried capital")),
    deal(A["psa"][1], "agreed, in no figure: the merger with Anadarko, and " + F8("psa", "Occidental has agreed to sell to Total all of the assets, liabilities, businesses and operations of Anadarko Petroleum "
         "Corporation (“Anadarko”) in each of Algeria, Ghana, Mozambique and South Africa")),
    deal(A["close"][1], "completed on 2019-08-08, in no figure yet: the acquisition of Anadarko; " + F8("close", "Occidental issued approximately 146,131,233 shares of Occidental Common Stock to former holders of "
         "Anadarko Common Stock")),
    deal(R("Q3 2019"), "completed: " + dq(rp("Q3 2019"), "Completed acquisition of Anadarko on August 8") + " (in the figures from that day) and "
         + dq(rp("Q3 2019"), "Completed $3.9 billion sale of Mozambique and divested Plains interests for $650 million")),
    deal(A["ghana"][1], "a sale given up: " + F8("ghana", "Total and Occidental executed a waiver of Occidental’s obligation to sell and Total’s obligation to purchase the Ghana assets")),
    deal(A["wts"][1], "a distribution to come: warrants on Occidental's own shares, " + F8("wts", "The Warrants will be distributed on August 3, 2020, to the holders of record of Common Stock as of the close of "
         "business on July 6, 2020") + ", 0.125 for each share, " + F8("wts", "at an initial exercise price of $22.00 per share.") + " Prices stay as traded"),
    deal(A["wtd"][1], "a distribution made: " + F8("wtd", "On August 3, 2020, Occidental Petroleum Corporation (the “Company”) distributed 114,734,500 warrants") + ", 0.125 for each share, exercise price $22.00; "
         "prices stay as traded"),
    deal(R("Q3 2020"), "announced or completed: " + dq(rp("Q3 2020"), "the announced divestitures of onshore Colombia and mineral and surface acreage in Wyoming, Colorado and Utah")),
    deal(R("Q4 2020"), "completed: " + dq(rp("Q4 2020"), "Excluding Colombia, which was sold in December") + " and " + dq(rp("Q4 2020"), "the sale of non-core assets in the Permian Basin")),
    deal(R("Q1 2021"), "completed: " + dq(rp("Q1 2021"), "Closed $0.5 billion of asset sales, including non-core assets in the DJ Basin")),
    deal(R("Q2 2021"), "a sale: " + dq(rp("Q2 2021"), "Advanced divestiture progress with Permian Basin non-strategic acreage sale")),
    deal(R("Q3 2021"), "completed: " + dq(rp("Q3 2021"), "Completed large-scale divestiture program with the sale of Ghana in October"))]
assert LATER == {"2006-08-16": 2.0, "2014-12-01": 1.042, "2016-02-25": 10000 / 9983}, ("Yahoo books the warrants of 2020-08-03 as no factor", LATER)
assert [d["published"] for d in f["deals"]] == sorted(d["published"] for d in f["deals"])


# ── the price series against the last 10-K that tabulates quarterly prices ──
def price_check(p, ys):
    """the largest gap in %"""
    worst = 0
    for i, y in enumerate(ys):
        hi, lo = row(p, "High", 4, nth=i), row(p, "Low", 4, nth=i)
        for q in range(4):
            ds = [d for d in TDAYS if d[:4] == str(y) and (int(d[5:7]) - 1) // 3 == q]
            worst = max(worst, abs(max(PX[d][0] * TRADED(d) for d in ds) / hi[q] - 1), abs(min(PX[d][1] * TRADED(d) for d in ds) / lo[q] - 1))
    return round(worst * 100, 2)


f["price_check_pct"].update({"FY2017 10-K, 2017 and 2016": price_check(K17, (2017, 2016))})
print("largest gap between Yahoo's quarterly highs and lows, as traded, and the 10-Ks', %:", f["price_check_pct"])

assert dump(cut_back(f)) == dump(old), "an earlier fact changed"
f["_doc"] = old["_doc"]
js = dump(f)
json.dump(CHECK, open(os.path.join(SP, "checklist_oxy_2018.json"), "w"), ensure_ascii=False, indent=1)
if ARGS.check:
    same = open(ARGS.out, encoding="utf-8").read() == js
    print("identical" if same else "DIFFERS")
    sys.exit(0 if same else 1)
with open(ARGS.out, "w", encoding="utf-8") as fh:
    fh.write(js)
for p in PR:
    r = p["raw"]
    print(p["quarter"], p["published"], p["release"], r["rev_m"], r["rev_prior_m"], p["sales_pct"], "prod", r["prod_mboed"], r["prod_prior_mboed"], p["prod_pct"], "chem", p["chem_pct"], "pt", r["pretax_m"],
          r["pretax_prior_m"], "m", p["pretax_margin"], p["margin_bp"], "eps", p["eps_q"], p["eps_q_prior"], p["eps_pct"], p["diluted_shares_m"], p["cash_b"], p["debt_note"], "|", p["next_print"])
for a in FA.values():
    print(a)
for v in f["history_vintages"][-4:]:
    print(v["published"], v["eps_normalized"], v["eps_excluded"], v["revenue_usd_b"], v["diluted_shares_m"], v["groups"], v["prev_fy_margin"], v["tax_rate"], v["fcf_b"], v["prev_fy_prod"], v["prev_fy_prod_pct"],
          v["prev_fy_chem_pct"], v["cash_b"], v["sources"], v["note_sources"])
for d in f["dividends"][-10:]:
    print(d["published"], d["quarterly"])
for d in f["deals"][-18:]:
    print(d["published"], d["text"][:110])
