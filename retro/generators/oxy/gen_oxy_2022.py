#!/usr/bin/env python3
"""Extend retro/facts/OXY.json with 2022-2026 (filings that count from 2022-01-01 to 2026-12-18), asserting that every earlier fact is
unchanged. Same discipline as gen_oxy_2018.py: each raw figure is read from its own row by label (the row text is kept in the
fact), every rate, margin and change is computed, every quotation is asserted present in its own filing word for word, and a verbatim checklist
is written. No filing after 2026-12-18 is cited. The downloads (keep them outside the repository):

    python3 retro/tools/edgar.py index 797468 <dir>
    python3 retro/tools/edgar.py fetch 797468 <dir> --from 2022-01-01 --to 2026-12-18 --forms 8-K 8-K/A 10-Q 10-K 10-K/A

    python3 -I retro/generators/oxy/gen_oxy_2022.py --filings <dir> [--facts-in <2008-2021 sheet>] [--out retro/facts/OXY.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_oxy_2022.json

--facts-in is the 2008-2021 sheet gen_oxy_2018.py writes; without it the sheet on disk is cut back to its facts of 2008-2021. Either way its
SHA-256 must be the committed 2008-2021 sheet's.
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
START, CUT, OLD_END = "2022-01-01", "2026-12-18", "2021-12-31"
OLD_SHA = "059a641f996de0bb892a64841d7dbb8f12d14282ef74b6e8583e5c8876ad165d"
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


def cut_back(f):
    """The sheet with the facts published by OLD_END only."""
    f = copy.deepcopy(f)
    f["sources"] = {k: s for k, s in f["sources"].items() if s["published"] <= OLD_END}
    for k in LISTS:
        f[k] = [x for x in f[k] if x["published"] <= OLD_END]
    return f


old = cut_back(json.load(open(ARGS.facts_in or ARGS.out, encoding="utf-8")))
assert hashlib.sha256(dump(old).encode()).hexdigest() == OLD_SHA, "the 2008-2021 facts differ from the committed 2008-2021 sheet"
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
    if len(v) > n and 7 <= n < 10 and not any(v[n - 1:-1]):       # a table with a dash for quarters still to come, before the year to date
        v = v[:n - 1] + v[-1:]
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


# ── the quarterly prints: the earnings releases (8-K exhibit 99.1), all accepted after the close ──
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
         "rows": None, "sales_b": round(rev / 1000, 3), "sales_pct": pct1(rev0, rev), "prod_pct": pct1(prod0, prod), "chem_pct": None if chem is None else pct1(chem0, chem),
         "pretax_margin": round(m + 0.0, 2), "pretax_margin_prior": round(m0 + 0.0, 2), "margin_bp": round((m - m0) * 100 + 0.0, 1),
         "eps_q": e, "eps_q_prior": e0, "eps_pct": chg(e0, e), "diluted_shares_m": r["shares"], "cash_b": r["cash_b"], "debt_note": r["debt_note"],
         "rev_note": f"net sales ${rev:,.0f}M vs ${rev0:,.0f}M a year earlier" + r.get("rev_words", ""),
         "prod_note": f"production {prod:,.0f} thousand BOE a day vs {prod0:,.0f}, {r['prod_basis']}",
         "chem_note": "no chemical net sales reported (OxyChem is a discontinued operation)" if chem is None else f"chemical net sales ${chem:,.0f}M vs ${chem0:,.0f}M",
         "eps_note": f"{r['word']} per diluted share {usd(e)} vs {usd(e0)} ({r['gaap_word']} {usd(g)} vs {usd(g0)})" + r.get("eps_words", ""), "next_print": next_print(quarter)}
    if "also" in r:
        d["also_sources"] = r["also"]                                # the year-ago figures' own filing
    if "recast" in r:
        d["recast"] = r["recast"]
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
         "sales_growth": pct1(rev[1], rev[0]), "prod": prod[0], "prod_pct": pct1(prod[1], prod[0]), "chem": chem and chem[0], "chem_pct": chem and pct1(chem[1], chem[0]),
         "cash_b": cash_b, "fcf_b": round((cf + cx) / 1000, 3),
         "fcf_note": f"operating cash flow from continuing operations {mil(cf)} less capital expenditures {mil(-cx)} ({quarter} release)", "note": note}
    if round(rev[1] / 1000, 6) != REV[fy - 1]:                      # the release restates the year before (2024, without OxyChem)
        a["restates_revenue"] = {str(fy - 1): round(rev[1] / 1000, 6)}
    REV[fy], REV[fy - 1] = round(rev[0] / 1000, 6), round(rev[1] / 1000, 6)
    if eps <= 0:
        a["eps_excluded"] = LOSS[fy]
    return a


SUP = "{}: net sales, chemical net sales, production, pre-tax income, core or adjusted results per share, cash and debt"
LOSS = {2020: old["history_vintages"][-1]["eps_excluded"]["2020"]}
REV = {2020: old["history_vintages"][-1]["revenue_usd_b"]["2020"]}
ONE_OFFS = {  # the year's items before tax, in the Q4 release's own detail (the one-off test of the section's EPS rule); every list also holds derivative marks to market
    2021: ["Asset impairments | (282) | (5,514) | (21) | (87) | (5,904) | (135) | (21) | (17) | (109) | (282)", "Oil, gas and CO2 derivative gains (losses), net | 870 | 53 | 136 | 31 | 1,090 | (40) | (140) | (97) | (3) | (280)",
           "Derivative gains (losses), net | 251 | 54 | (20) | (188) | 97 | 15 | (180) | (11) | (76) | (252)", "Anadarko acquisition-related costs | (148) | (149) | (5) | (37) | (339) | (41) | (52) | (29) | (31) | (153)",
           "Interest rate swap gains (losses), net | (669) | 4 | 88 | 149 | (428) | 399 | (223) | (26) | (28) | 122", "Discontinued operations, net of taxes (a) | — | (1,415) | 80 | 37 | (1,298) | (445) | 3 | (2) | (24) | (468)"],
    2022: ["Derivative gains (losses), net | 15 | (180) | (11) | (76) | (252) | (198) | 96 | (84) | (73) | (259)", "Interest rate swap gains (losses), net | 399 | (223) | (26) | (28) | 122 | 135 | 127 | 70 | (15) | 317",
           "Early debt extinguishment | — | — | (88) | (30) | (118) | (18) | 179 | (18) | 6 | 149", "Income tax impact of legal entity reorganization | — | — | — | — | — | 2,594 | — | — | 123 | 2,717"],
    2023: ["Asset sales gains, net - Domestic | 125 | 12 | 10 | 1 | 148 | — | — | 142 | — | 142", "Asset impairments - Domestic | — | — | — | — | — | — | (209) | — | — | (209)",
           "Carbon Engineering fair value gain | — | — | — | — | — | — | — | — | 283 | 283", "Derivative gains (losses), net (a) | (198) | 96 | (84) | (73) | (259) | (8) | 48 | (81) | 27 | (14)",
           "Maxus receivable valuation allowance adjustment | — | (22) | — | — | (22) | — | 260 | — | — | 260", "Preferred stock redemption premium | — | — | — | — | — | (80) | (65) | (42) | — | (187)"],
    2024: ["Gains (losses) on sales of assets and other, net | — | — | 142 | — | 142 | — | — | (572) | (13) | (585)", "Asset impairments | — | (209) | — | — | (209) | — | — | — | (334) | (334)",
           "Gains on sales of assets and other, net (a) | — | — | 51 | — | 51 | 122 | 35 | 490 | — | 647", "Derivative gains (losses), net (a) | (8) | 48 | (81) | 27 | (14) | (91) | 5 | 142 | (88) | (32)",
           "Passaic environmental reserve | — | — | — | — | — | — | — | — | (925) | (925)"],
    2025: ["Losses on sales of assets and other, net | — | — | (572) | (13) | (585) | — | — | (52) | (47) | (99)", "Derivative gains (losses), net (a) | (91) | 5 | 142 | (88) | (32) | (84) | 95 | (31) | (9) | (29)",
           "Asset impairments and other charges (a,b) | — | — | (21) | — | (21) | — | (162) | — | (325) | (487)", "Gains on sales of assets and other, net (a) | 122 | 35 | 490 | — | 647 | — | — | — | 301 | 301",
           "Discontinued operations, net of taxes | 177 | — | — | (799) | (622) | (23) | — | — | (260) | (283)"]}


def total_sales(p, n):
    """The net sales total: the 'Total' line after the segment eliminations in the consolidated statement."""
    lines = text(p)[1]
    i = next(i for i, x in enumerate(lines) if x.strip() == "Net sales")
    i = next(j for j in range(i, i + 8) if lines[j].startswith("Eliminations |")) + 1
    x = re.sub(r"\s+", " ", lines[i]).strip()
    v = [num(c) for c in (c.strip() for c in x.split("|")) if NUM.match(c)]
    if len(v) > 5 + n and not any(v[4 + n:-1]):
        v = v[:4 + n] + v[-1:]
    assert len(v) == 5 + n and x.startswith("Total | "), (p, x)
    CHECK.setdefault(p, []).append(x)
    LAST_ROW.append("Net sales, total: " + x)
    return v


def sched(acc, q, fy):
    """a release by quarterly schedules: last year's quarters and year, then this year's quarters and the year (to date)"""
    p, quarter, n = exhibit(acc, 1), f"Q{q} {fy}", q + 1
    k0, sid = len(LAST_ROW), src(acc, f"Occidental {quarter} results (8-K exhibit 99.1)", SUP.format(quarter))
    i, S1 = 5 + q - 1, r"^SCHEDULE 1$"
    pick = lambda v: v and (v[i], v[q - 1])  # noqa: E731
    year = lambda v: v and (v[5 + q], v[4])  # noqa: E731
    T = lambda label, after=S1, nth=0: row(p, label, 5 + n, after, nth)  # noqa: E731
    has = lambda label: any(re.fullmatch(label, x.split("|")[0].strip()) for x in text(p)[1] if "|" in x)  # noqa: E731
    rev, chem, r = total_sales(p, n), None, {}
    if (fy, q) < (2025, 4):                                          # OxyChem's own line, until the release that moves it to discontinued operations
        chem = T("Chemical", r"^Net sales$")
    else:
        assert not has("Chemical"), quarter
    if quarter == "Q4 2022":                                         # this release's statement repeats 2020's net sales in its 2021 columns
        o, Q21 = exhibit(ACC["Q4 2021"], 1), next(x["source"] for x in PR if x["quarter"] == "Q4 2021")
        k = len(LAST_ROW)
        rev21, chem21 = total_sales(o, 5), row(o, "Chemical", 10, r"^Net sales$")
        LAST_ROW[k:] = ["the Q4 2021 release: " + x for x in LAST_ROW[k:]]
        assert rev[:5] == rev21[:5] and chem[:5] == chem21[:5], "the 2021 columns hold 2020's figures"
        assert (rev21[9], chem21[9]) == (25956.0, 5246.0)
        rev, chem = rev21[5:] + rev[5:], chem21[5:] + chem[5:]
        r["also"] = [Q21]
        r["rev_words"] = " (2021's figures from the Q4 2021 release: the statement in this one repeats 2020's net sales in its 2021 columns)"
    prod = T(r"Worldwide( - Continuing Operations| Production) \(MBOE/D\)")
    eps, gaap = T(r"Adjusted EPS - Diluted \(Non-GAAP\) \(\$/share\)( \(c\))?"), T(r"Reported EPS - Diluted \(\$/share\)")
    core = T(r"Adjusted income( \(loss\))? attributable to common stockholders \(Non-GAAP\)( \(b\))?")
    sh = T("DILUTED") if quarter == "Q3 2023" else T(r"Diluted \(millions\)")       # that release's summary has no share counts: the statement's
    two = (fy, q) <= (2023, 2) or (2024, 4) <= (fy, q) <= (2025, 3)                   # a second count, for the adjusted figure
    csh = T(r"Diluted \(millions\)", nth=1) if two else sh
    H = r"^Reported Income( \(Loss\))? \|"
    pt = T(r"Income( \(loss\))?( from continuing operations)? before taxes", H)
    fed = T("Federal and state", H)
    fgn = T("International", H, 1)                                   # the second row of that name: taxes, after the oil and gas line
    ic = T(r"(Net income|Income( \(loss\))? from continuing operations)", H)
    assert all(abs(pt[j] + fed[j] + fgn[j] - ic[j]) < 1.5 for j in (i, q - 1, 4)), (quarter, "pre-tax income, taxes and income from continuing operations")
    assert abs(core[i] / csh[i] - eps[i]) < 0.03, (quarter, core[i], csh[i], eps[i])
    B = r"^CURRENT ASSETS$"
    bal = lambda label: row(p, label, 4 + q, after=B)[-1]  # noqa: E731
    c, cm, ltd = bal("Cash and cash equivalents"), bal("Current maturities of long-term debt"), bal("LONG-TERM DEBT, NET")
    rc = bal("Restricted cash and restricted cash equivalents") if has("Restricted cash and restricted cash equivalents") else 0.0
    r.update(sid=sid, k0=k0, rev=pick(rev), chem=pick(chem) or (None, None), prod=pick(prod), pt=pick(pt), eps=pick(eps), gaap=pick(gaap), shares=sh[i], cash_b=round(c / 1e3, 3),
             debt_note=(f"restricted cash ${rc / 1e3:.3f}B, " if rc else "") + f"total debt ${(cm + ltd) / 1e3:.3f}B",
             prod_basis="continuing operations", word="adjusted income" if fy < 2026 else "adjusted income from continuing operations",
             gaap_word="GAAP, net income of the common stockholders")
    if quarter == "Q1 2026":                                         # the reconciliation restates 2025 without OxyChem; the summary still prints it with OxyChem
        a3 = T(r"Adjusted diluted earnings per share \(Non-GAAP\) - Continuing Operations", r"^SCHEDULE 3a$")
        i3 = T("Adjusted income from continuing operations attributable to common stockholders", r"^SCHEDULE 3a$")
        assert eps[4] == 2.21 and a3[4] == 1.67 and a3[5] == eps[5] and abs(i3[4] / sh[4] - a3[4]) < 0.01
        r["recast"] = {"eps": {"2025": a3[4]}, "eps_basis": "adjusted income from continuing operations per diluted share",
                       "note": f"FY2025 restated to {usd(a3[4])}, the figure from continuing operations, without OxyChem, in the Q1 2026 release's reconciliation (the release's summary still prints {usd(eps[4])}, with OxyChem)"}
        r["eps_words"] = f"; the year-ago figure is the summary's, with OxyChem: the reconciliation gives {mil(i3[0])} from continuing operations for that quarter"
    if q == 4:
        cont = " from continuing operations" if fy == 2025 else ""
        cf, cx = T("Operating cash flow" + cont), T(r"Capital expenditures( \(see detail below\))?")
        for x in ONE_OFFS[fy]:
            quote(p, x)
        gy, ey = year(gaap), year(eps)
        assert ey[0] > 0 and (ey[1] > 0) == (fy > 2021), "every year of the range is a profit; 2020 is still a loss in the Q4 2021 release"
        r["fya"] = full_year(fy, quarter, r["word"] + " per diluted share", ey[0], ey[1], year(rev), sh[9], pt[9], -(fed[9] + fgn[9]), year(prod), year(chem), r["cash_b"], cf[9], cx[9],
                             f"{r['word']} of {usd(ey[0])} a diluted share (GAAP {usd(gy[0])}, net income); {fy - 1} at the {usd(ey[1])} of the same table"
                             + (", still a loss and excluded" if ey[1] <= 0 else "") + "; the figure also leaves out marks to market on derivatives"
                             + (" and holds the results of OxyChem, a discontinued operation" if fy == 2025 else ""))
    add(acc, q, fy, r)


for a_ in (("0000797468-22-000007", 4, 2021), ("0000797468-22-000017", 1, 2022), ("0000797468-22-000029", 2, 2022), ("0000797468-22-000035", 3, 2022), ("0000797468-23-000009", 4, 2022),
           ("0000797468-23-000030", 1, 2023), ("0000797468-23-000074", 2, 2023), ("0000797468-23-000091", 3, 2023), ("0000797468-24-000033", 4, 2023), ("0000797468-24-000093", 1, 2024),
           ("0000797468-24-000134", 2, 2024), ("0000797468-24-000163", 3, 2024), ("0000797468-25-000028", 4, 2024), ("0000797468-25-000075", 1, 2025), ("0000797468-25-000109", 2, 2025),
           ("0001628280-25-051056", 3, 2025), ("0001628280-26-009054", 4, 2025), ("0001628280-26-030567", 1, 2026), ("0001628280-26-053377", 2, 2026), ("0001628280-26-072193", 3, 2026)):
    sched(*a_)
Q = {p["quarter"]: p for p in PR}
f["prints"] += PR
FA = {y: Q[f"Q4 {y}"]["fy_actual"] for y in (2021, 2022, 2023, 2024, 2025)}
assert [(a["eps"], *a["restates"].values()) for a in FA.values()] == [(2.55,), (9.35, 2.55), (3.70, 9.35), (3.46, 3.70), (2.21, 3.46)]
# what each release prints for the year-ago quarter against what was first published for it (a restatement, or a slip in either)
was_ = {p["quarter"]: p for p in f["prints"]}
for p_ in PR:
    o_ = was_[f"Q{p_['q']} {p_['fy'] - 1}"]
    df = [(k, p_["raw"][k + a], o_["raw"][k + b]) for k, a, b in (("rev", "_prior_m", "_m"), ("pretax", "_prior_m", "_m"), ("chem", "_prior_m", "_m"), ("prod", "_prior_mboed", "_mboed")) if p_["raw"][k + a] != o_["raw"][k + b]]
    df += [("eps", p_["eps_q_prior"], o_["eps_q"])] * (p_["eps_q_prior"] != o_["eps_q"])
    if df:
        print("restated year-ago quarter in", p_["quarter"], df)

# ── history vintages: the FY2021-FY2025 10-Ks, the ten fiscal years to the latest one, each year from the latest filing that reports it ──
VV = {y: "Volatile global and local commodity pricing strongly affect Occidental’s results of operations." for y in (2021, 2022, 2023)}
VV[2024] = VV[2021].replace("affect", "affects")
VV[2025] = VV[2024].replace("Occidental’s", "the Company’s")
CS = {y: "Occidental’s financial results correlate closely to the prices it obtains for its products, particularly oil and, to a lesser extent, NGL, natural gas and its chemical products." for y in (2021, 2022, 2023)}
CS[2024] = CS[2021].replace("its chemical", "chemical")
CS[2025] = "The Company’s financial results correlate closely to the prices it obtains for its products, particularly oil and, to a lesser extent, NGL and natural gas."
RESV = {y: f"Occidental had proved reserves from continuing operations at year-end {y} of {n} MMboe" for y, n in ((2021, "3,512"), (2022, "3,817"), (2023, "3,982"), (2024, "4,612"))}
RESV[2025] = "The Company had proved reserves from continuing operations at year-end 2025 of 4,603 MMboe"
GHG = {2021: "Consequently, government actions designed to reduce GHG emissions could have an adverse effect on Occidental’s business, financial condition, results of operations, cash flows and reserves.",
       2022: "Consequently, governmental actions designed to reduce GHG emissions could have an adverse effect on Occidental’s businesses, financial condition, results of operations, cash flows and reserves.",
       2023: "Consequently, government actions designed to reduce GHG emissions could cause Occidental to make changes with respect to its business plan, operations and assets that may impact its business and "
             "financial performance and could have an adverse effect on its businesses, financial condition, results of operations, cash flows and reserves.",
       2025: "Consequently, actions designed to reduce GHG or other air emissions could cause the Company to make changes with respect to its business plan, operations or assets that may have an adverse effect "
             "on its financial condition, results of operations, cash flows and reserves."}
GHG[2024] = GHG[2023]
CLD = {2021: ("names cloud services once, as a network it uses", "Use of the internet, cloud services, mobile communication systems and other public networks exposes Occidental’s business and that of other third parties "
              "with whom Occidental does business to cyber attacks."),
       2023: ("names cloud services once, as a network it uses", "Use of the internet, cloud services, mobile communication systems and other public networks exposes Occidental’s businesses and those of third parties"),
       2024: ("names the cloud only as a network it uses and as third parties that hold its data", "In addition, Occidental has exposure to cybersecurity risks where its data and proprietary information are collected, "
              "hosted, and/or processed by third-party cloud and service providers."),
       2025: ("names the cloud only as third parties that hold its data", "The Company also has exposure to cybersecurity risks where its systems, data and proprietary information are accessed, collected, hosted and/or "
              "processed by third-party cloud and other service providers.")}
CLD[2022] = CLD[2021]
AI = {2024: "Further, as its competitors use or develop new technologies (including with respect to their generative artificial intelligence capabilities), Occidental may be placed at a competitive disadvantage",
      2025: "As competitors develop or adopt new technologies (including artificial intelligence), the Company may be placed at a disadvantage"}
PRODL = {y: "Total Production from Ongoing Operations" for y in (2021, 2022, 2023)}
PRODL[2024] = PRODL[2025] = r"Total Production \(Mboe/d\) \(a\)"
prev = old["history_vintages"][-1]


def reads(p, fy):
    """each live theme read on the 10-K's own words (the FCX and COP encoding)"""
    t = " ".join(x for x in text(p)[1] if x.count(" ") * 40 >= len(x)).lower()      # without the lines of machine tags
    assert not [w for w in ("e-commerce", "ecommerce", "amazon", "streaming", "electric vehicle", "electric car", "cryptocurrenc", "blockchain", "bitcoin", "digital currenc", "glp-1", "obesity", "weight loss",
                            "weight-loss") if w in t], fy
    assert (t.count("cloud") == 1) == ("once" in CLD[fy][0] or fy == 2025), (fy, t.count("cloud"))
    assert bool(re.search(r"artificial intelligence|generative (ai|artificial)|\bai\b", t)) == (fy in AI), fy
    n = re.search(r"of ([\d,]+) MMboe", quote(p, RESV[fy]))[1]
    o = {"OFFSHORE": "out of scope, offshore delivery of consulting and IT services is not an oil and gas producer's business",
         "CLOUD": f"out of scope, the 10-K {CLD[fy][0]}: '{quote(p, CLD[fy][1])}'",
         "ECOMMERCE": "out of scope, the 10-K names neither e-commerce nor Amazon", "STREAMING": "out of scope, the 10-K does not contain the word streaming",
         "ENERGY_TRANSITION": f"in scope, the 10-K counts {n} million barrels of oil equivalent of proved oil and gas reserves and names climate policy as a risk",
         "EV": "out of scope, the company makes no vehicles or parts for them and retails no fuel, and the 10-K does not name electric vehicles",
         "CRYPTO": "out of scope, the company runs no payments network, bank or exchange, and the 10-K names neither cryptocurrencies nor blockchains",
         "GENAI": "out of scope, the company sells oil and gas, not software, services or information, and the 10-K " + (       # the FY2021 10-K is in force on the live date
             f"names artificial intelligence only as a technology competitors may use better and a tool of cybercriminals: '{quote(p, AI[fy])}'" if fy == 2024 else
             f"names artificial intelligence only as a technology competitors may adopt, a tool of cybercriminals and one of its own tools: '{quote(p, AI[fy])}'" if fy == 2025 else
             "does not name artificial intelligence")}
    if fy >= 2022:                                    # the first 10-K in force on GLP1's live date
        o["GLP1"] = "out of scope, the company sells no food, drinks or medical devices, and the 10-K names no obesity drug"
    return o


def vintage(acc, fy):
    global prev
    p, k, fl, y, y0 = path(acc, "10-K__*.rows.txt"), f"FY{fy}", f"FY{fy % 100:02d}", str(fy), str(fy - 1)
    sid, q4 = src(acc, f"{NAME} {k} 10-K", f"history vintage {k} ({fy - 2}-{fy}); the dividend; the 'why'"), Q[f"Q4 {fy}"]
    a, yrs = q4["fy_actual"], [str(fy - i) for i in range(3)]        # no table of selected data any more: the statements' three years
    rev = dict(zip(yrs, row(p, "Net sales", 3)))
    sh = dict(zip(yrs, row(p, "Total diluted weighted[ -]average common shares", 3)))
    eps = {y: a["eps"], **a["restates"]}
    excl = {t: x for t, x in prev["eps_excluded"].items() if int(t) > fy - 10}
    o = {}
    for name, new, was, s in (("eps_normalized", eps, "eps_sources", q4["source"]), ("revenue_usd_b", {t: round(x / 1e3, 6) for t, x in rev.items()}, "revenue_sources", sid),
                              ("diluted_shares_m", sh, "shares_sources", sid)):
        o[name], o[was] = {}, {}
        for t in [str(t) for t in range(fy - 9, fy + 1)]:
            if name == "eps_normalized" and t in excl:
                assert t not in new
                continue
            o[name][t], o[was][t] = (new[t], s) if t in new else (prev[name][t], prev[was][t])
    pt = row(p, r"Income (\(loss\) )?from continuing operations before income taxes", 3)
    tx = [-x for x in row(p, r"Income tax (expense|benefit \(expense\))", 3)]
    cf, cx = row(p, "Operating cash flow from continuing operations", 3)[0], -row(p, "Capital expenditures", 3)[0]
    ca = row(p, "Cash and cash equivalents", 2)[0]
    chem = fy < 2025                                  # OxyChem, a segment to the FY2024 10-K
    assert chem or a["chem"] is None
    g = {lab: row(p, pat, 3)[:2] for lab, pat in (("Oil and Gas", "Oil and gas"), ("Chemical", "Chemical")) if chem or lab != "Chemical"}
    m, el = row(p, "Midstream and marketing", 3)[:2], row(p, "Eliminations", 3)[:2]
    g["Midstream and marketing, net of eliminations"] = [rev[t] - sum(v[i] for v in g.values()) for i, t in enumerate((y, y0))]
    assert all(abs(g["Midstream and marketing, net of eliminations"][i] - m[i] - el[i]) < 1.5 for i in (0, 1)), fy
    pr = row(p, PRODL[fy], 3)
    c0, c1 = g["Chemical"] if chem else (None, None)
    assert (rev[y], pr[0], c0) == (round(a["revenue_usd_b"] * 1e3, 3), a["prod"], a["chem"]), (fy, "the release and the 10-K agree")
    assert abs(sh[y] - a["diluted_shares_m"]) < 0.05, fy
    assert not re.search(r"cyclical|commodit(y|ies) business|core (results|earnings|income)", text(p)[0], re.I), sid
    seam = "; from 2013 without the California operations (discontinued), the years before with them" if fy - 9 < 2013 else ""
    if fy == 2025:
        seam += "; each year as published with the chemical business (OxyChem), a discontinued operation in the FY2025 10-K, whose net sales are without it from 2023"
    lost = " and ".join(sorted(excl))
    es = sorted(set(o["eps_sources"].values()), key=lambda s: -int(s[2:]))
    if q4["source"] not in es:
        es = [q4["source"]] + es
    label = "income from continuing operations before taxes"
    vv = {"company": NAME, "exchange": "NYSE", "business_line": prev["business_line"] if chem else "oil and gas exploration and production; midstream and marketing", "margin_signal_name": "Pre-tax margin change", **o,
          "eps_excluded": excl, "eps_first_excluded": {}, "published": sp(sid), "sources": [sid] + es,
          "note_sources": sorted(({s for w in ("revenue_sources", "shares_sources") for s in o[w].values()}) - {sid, *es}, key=lambda s: -int(s[2:])),
          "fy_label": fl, "pe_window_start": None, "prev_fy_margin": round(pt[0] / rev[y] * 100, 2),
          "prev_fy_margin_note": f"{fl} {label} {mil(pt[0])} / net sales ${rev[y]:,.0f}M ({k} 10-K)",
          "tax_rate": round(tx[0] / pt[0], 4), "tax_note": f"{fl} income taxes {mil(tx[0])} / pre-tax {mil(pt[0])} ({k} 10-K)",
          "prev_fy_sales_growth": pct1(rev[y0], rev[y]), "prev_fy_prod": pr[0], "prev_fy_prod_pct": pct1(pr[1], pr[0]), "prev_fy_chem": c0,
          "prev_fy_chem_pct": pct1(c1, c0) if chem else None, "franchise_source": f"{k} 10-K", "last_eps_basis": a["eps_basis"],
          "cash_b": round(ca / 1e3, 3), "fcf_b": round((cf - cx) / 1e3, 3), "fcf_label": fl,
          "fcf_note": f"operating cash flow from continuing operations ${cf:,.0f}M less capital expenditures ${cx:,.0f}M ({k} 10-K)",
          "groups": [[lab, round(v[0] / 1e3, 6), pct1(v[1], v[0])] for lab, v in g.items()], "groups_basis": f"{fl} net sales by segment ({k} 10-K)",
          "kind": "DURABLE", "why": f"'{quote(p, VV[fy])}' '{quote(p, CS[fy])}' (the {k} 10-K's own words; it does not call its business or its markets cyclical, so DURABLE, the MU rule)",
          "normalization": "the company's earnings per share excluding significant items ('earnings before special items', then 'core earnings' or 'core results'"
                           + ", 'adjusted income' from the Q3 2019 release, whose list also holds marks to market on derivatives"
                           + "), each year from the latest filing that prints it per share (the ACN, XOM and COP rule): on diluted shares" + seam
                           + "; each year was tested for one-offs on its own Q4 release; " + lost + " excluded, " + ("a loss" if len(excl) == 1 else "losses")
                           + " on the company's own figure too",
          "theme_reads": reads(p, fy)}
    vv["reserves_words"] = "counts " + re.search(r"of ([\d,]+) MM", RESV[fy])[1] + f" million barrels of oil equivalent of proved reserves at the end of {fy}"
    vv["transition_quote"] = quote(p, GHG[fy])
    f["history_vintages"].append(vv)
    prev = vv
    return p, sid


K21, S21 = vintage("0000797468-22-000008", 2021)
K22, S22 = vintage("0000797468-23-000011", 2022)
K23, S23 = vintage("0000797468-24-000034", 2023)
K24, S24 = vintage("0000797468-25-000029", 2024)
K25, S25 = vintage("0001628280-26-009059", 2025)

# ── other filings ──
form = lambda acc: path(acc, "8-K__*.rows.txt")  # noqa: E731
rp = lambda x: exhibit(ACC[x], 1)  # noqa: E731
A = {"crown": ("0001140361-23-057344", "the agreement to acquire CrownRock (Items 1.01, 3.02 and 7.01)", "the agreed acquisition; the planned dividend"),
     "ftc": ("0000797468-24-000005", "the FTC's second request on CrownRock (Item 8.01)", "the agreed acquisition's review"),
     "hsr": ("0000797468-24-000125", "the end of the waiting period on CrownRock, and Ecopetrol (Item 8.01)", "the agreed acquisition; a possible partner"),
     "eco": ("0001140361-24-035206", "Ecopetrol's decision on CrownRock (Item 8.01)", "a possible partner's decision"),
     "closed": ("0000797468-24-000130", "completion of the CrownRock acquisition (Items 1.01, 2.01, 3.02 and 7.01)", "the completed acquisition; the shares issued"),
     "wts": ("0001140361-25-006670", "the temporary cut of the warrants' exercise price (Items 1.01, 3.03 and 8.01)", "the warrants' terms"),
     "oxychem": ("0001140361-25-037058", "the agreement to sell OxyChem to Berkshire Hathaway (Item 7.01)", "the agreed sale"),
     "sold": ("0001628280-26-000153", "completion of the OxyChem sale (Items 2.01 and 7.01)", "the completed sale")}
A = {k: (acc, src(acc, f"Occidental 8-K: {t}", s)) for k, (acc, t, s) in sorted(A.items(), key=lambda x: pub(x[1][0])[0])}
TQ3 = ("0000797468-23-000092", src("0000797468-23-000092", f"{NAME} Q3 2023 10-Q", "the purchase of Carbon Engineering"))

# ── the outlooks: production and chemical segment earnings, display only ──
U_P = "a volume outlook, no input of method r2 (the XOM production rule)"
U_C = "one segment's earnings, no input of method r2 (the MSFT segment rule)"
assert {g["unused"] for g in old["guides"]} == {U_P, U_C}


def outlook(fy, q, s, quarter=None, k=None, kind="production"):
    p, sid, doc = (rp(quarter), Q[quarter]["source"], f"{quarter} release") if quarter else (form(A[k][0]), A[k][1], f"8-K filed {ROWS[A[k][0]][0]}")
    f["guides"].append({"fy": fy, "q": q, "kind": kind, "published": sp(sid), "source": sid, "doc": doc, "display": quote(p, s), "unused": U_P if kind == "production" else U_C})


outlook(2022, None, "total year pre-tax earnings guidance increased to between $2.1 billion to $2.4 billion", "Q1 2022", kind="chemical")
outlook(2022, None, "adjusted mid-point total year pre-tax earnings guidance to $2.3 billion", "Q2 2022", kind="chemical")
outlook(2023, None, "full-year production guidance raised to 1,195 Mboed", "Q1 2023")
outlook(2023, None, "OxyChem approximated guidance with pre-tax income of $472 million; full-year guidance raised to $1.5 billion", "Q1 2023", kind="chemical")
outlook(2023, None, "full-year production guidance raised to 1,210 Mboed", "Q2 2023")
outlook(2023, None, "full-year production guidance raised 11 Mboed", "Q3 2023")
outlook(2024, None, "Maintaining full-year production guidance, excluding CrownRock, even with the expected divestiture of 15 Mboed in the fourth quarter", "Q2 2024")
f["guides"].sort(key=lambda g: (g["published"], g["fy"], g["q"] or 0, g["kind"]))

# ── dividends and repurchases, dated records: each rate from the first filing read that states it ──
rec = lambda sid, q, note, cap: {"published": sp(sid), "source": sid, "quarterly": q, "note": note, "capital": cap}  # noqa: E731
dq = lambda p, s: "'" + quote(p, s) + "'"  # noqa: E731
DV = lambda x, n: row(rp(x), "DIVIDENDS PER COMMON SHARE", 5 + n)  # noqa: E731
for x_, y_ in {"Q4 2021": 0.01, "Q1 2022": 0.13, "Q2 2022": 0.13, "Q3 2022": 0.13, "Q4 2022": 0.13, "Q1 2023": 0.18, "Q2 2023": 0.18, "Q3 2023": 0.18, "Q4 2023": 0.18, "Q1 2024": 0.22, "Q2 2024": 0.22,
               "Q3 2024": 0.22, "Q4 2024": 0.22, "Q1 2025": 0.24, "Q2 2025": 0.24, "Q3 2025": 0.24, "Q4 2025": 0.24, "Q1 2026": 0.26, "Q2 2026": 0.26, "Q3 2026": 0.28}.items():
    assert DV(x_, int(x_[1]) + 1)[4 + int(x_[1])] == y_, x_
TABLE = lambda x, q: rec(Q[x]["source"], q, f"${q:.2f} a quarter: the quarter's in the {x} release's table of dividends per share", "")  # noqa: E731


def held(x, q, s, lead="dividend"):
    """a release's rate from its own table, with its own words on repurchases"""
    o = TABLE(x, q)
    o["capital"] = f"{lead} ${q:.2f} a quarter; " + dq(rp(x), s)
    return o


f["dividends"] += [
    rec(S21, 0.01, "$0.01 a quarter: " + dq(K21, "Occidental’s current annualized dividend rate is $0.04 per share."),
        "dividend $0.01 a quarter; " + dq(K21, "Occidental intends to continue strengthening its financial position while returning additional cash to shareholders through an increase in the common dividend and a "
                                               "reactivated share repurchase program.")),
    rec(Q["Q1 2022"]["source"], 0.13, "$0.13 a quarter: the first quarter's in the Q1 2022 release's table of dividends per share, the first filing read that states the raised rate",
        "dividend raised to $0.13 a quarter from $0.01; a reactivated share repurchase program (FY2021 10-K)"),
    held("Q2 2022", 0.13, "Repurchased over 18 million shares for approximately $1.1 billion through August 1, 2022"),
    held("Q3 2022", 0.13, "year-to-date repurchases of 41.8 million shares for $2.6 billion through November 7, 2022"),
    rec(S22, 0.18, "$0.18 a quarter: " + dq(K22, "In February 2023, the Board of Directors declared a regular quarterly dividend of $0.18 per share on common stock"),
        "dividend raised to $0.18 a quarter; " + dq(K22, "In February 2023, the Board authorized a new share repurchase program of up to $3.0 billion of Occidental’s shares of common stock.")),
    held("Q1 2023", 0.18, "Repurchased $752 million of common stock, accounting for over 25% of the $3.0 billion repurchase program"),
    held("Q2 2023", 0.18, "Repurchased $425 million of common stock, with year-to-date purchases accounting for nearly 40% of the $3.0 billion repurchase program"),
    held("Q3 2023", 0.18, "Repurchased $600 million of common stock, with year-to-date purchases accounting for approximately 60% of the $3.0 billion repurchase program"),
    rec(A["crown"][1], 0.22, "$0.22 a quarter: " + dq(form(A["crown"][0]), "Occidental’s intention to increase the quarterly common stock dividend per share by $0.04 to $0.22 beginning with the February 2024 declaration"),
        "a dividend of $0.22 a quarter planned from February 2024 ($0.18 paid); a $3.0 billion repurchase program, about 60% used (Q3 2023 release)"),
    rec(S23, 0.22, "$0.22 a quarter: " + dq(K23, "In February 2024, the Board of Directors declared a regular quarterly dividend of $0.22 per share on common stock"),
        "dividend raised to $0.22 a quarter; " + dq(K23, "As of December 31, 2023, $1.2 billion remained of Occidental’s $3.0 billion share repurchase program")),
    rec(S24, 0.24, "$0.24 a quarter: " + dq(K24, "On February 18, 2025, the Board of Directors declared a regular quarterly dividend of $0.24 per share on common stock"),
        "dividend raised to $0.24 a quarter; " + dq(K24, "As of December 31, 2024, $1.2 billion remained of Occidental’s $3.0 billion share repurchase program")),
    rec(S25, 0.26, "$0.26 a quarter: " + dq(K25, "On February 18, 2026, the Board of Directors declared a regular quarterly dividend of $0.26 per share on common stock"),
        "dividend raised to $0.26 a quarter; " + dq(K25, "There were no share repurchases under the Company’s share repurchase program in 2025.")),
    rec(Q["Q2 2026"]["source"], 0.28, "$0.28 a quarter: " + dq(rp("Q2 2026"), "Increased quarterly dividend by an additional 8% this year to $0.28 per share, payable October 15, 2026"),
        "dividend raised to $0.28 a quarter; " + dq(rp("Q2 2026"), "Reduced principal debt by $1.9 billion to $11.8 billion, advancing toward the $10.0 billion milestone"))]

# ── sales, purchases, CrownRock, the warrants and OxyChem: text only, each from the first filing read that makes it public ──
deal = lambda sid, t: {"published": sp(sid), "source": sid, "text": t}  # noqa: E731
R = lambda x: Q[x]["source"]  # noqa: E731
F8 = lambda k, s: dq(form(A[k][0]), s)  # noqa: E731
f["deals"] += [
    deal(R("Q1 2022"), "completed: " + dq(rp("Q1 2022"), "The first quarter of 2022 oil and gas income included $125 million of pre-tax gains related to the sale of non-core domestic onshore oil and gas leases.")),
    deal(R("Q1 2023"), "preferred stock, not a business: " + dq(rp("Q1 2023"), "Triggered the redemption of $647 million of preferred stock, initiating the next phase of shareholder return framework")),
    deal(R("Q2 2023"), "preferred stock, not a business: " + dq(rp("Q2 2023"), "Triggered the redemption of $522 million of preferred stock, bringing year-to-date redemptions to nearly $1.2 billion or 12% of preferred equity")),
    deal(TQ3[1], "agreed: " + dq(path(TQ3[0], "10-Q__*.rows.txt"), "In August 2023, Occidental entered into an agreement with Carbon Engineering Ltd., its equity method investee, to purchase the remaining 67.83% interest not "
         "already owned by Occidental or its affiliates") + "; a venture: " + dq(rp("Q3 2023"), "Secured joint venture partner for first Direct Air Capture plant")),
    deal(A["crown"][1], "agreed, in no figure: " + dq(path(A["crown"][0], "EX-99.1__*.rows.txt"), "to acquire Midland-based oil and gas producer CrownRock L.P., a joint venture of CrownQuest Operating LLC and Lime Rock "
         "Partners, for cash and stock in a transaction valued at approximately $12.0 billion, including the assumption of CrownRock’s debt.")),
    deal(A["ftc"][1], "agreed, in no figure: CrownRock, for approximately $12.0 billion; " + F8("ftc", "On January 19, 2024, Occidental and the Sellers each received a request for additional information and documentary "
         "material (each, a “Second Request”) from the FTC in connection with the FTC’s review of the Acquisition.")),
    deal(A["hsr"][1], "agreed, in no figure: CrownRock; " + F8("hsr", "The Acquisition is expected to close in August 2024") + "; " + F8("hsr", "Occidental and Ecopetrol are engaged in discussions regarding a structure for "
         "Ecopetrol’s potential acquisition of an undivided thirty percent (30%) interest in the CrownRock assets")),
    deal(A["eco"][1], "agreed, in no figure: CrownRock, without a partner: " + F8("eco", "On July 31, 2024, Ecopetrol informed Occidental that it has decided not to acquire any interest in the CrownRock assets.")),
    deal(A["closed"][1], "completed on 2024-08-01, in no figure yet: the acquisition of CrownRock; " + F8("closed", "the aggregate consideration for the Transactions was approximately $12.4 billion, consisting of approximately "
         "$9.4 billion in cash (inclusive of certain working capital and other customary purchase price adjustments), 29,560,619 shares of Common Stock")),
    deal(R("Q3 2024"), "completed: CrownRock on 2024-08-01 (in the figures from that day); sales: " + dq(rp("Q3 2024"), "gains on the sale of common units representing limited partner interests in Western Midstream Partners, LP "
         "(WES) of $490 million") + " and " + dq(rp("Q3 2024"), "losses on sales of assets and other, net of $572 million, primarily related to the sale of non-core U.S. onshore assets")),
    deal(A["wts"][1], "the warrants on Occidental's own shares: the exercise price of $22.00 " + F8("wts", "was temporarily reduced to $21.30 if the Warrants are exercised pursuant to the terms and conditions of the Offer to "
         "Exercise Warrants")),
    deal(R("Q1 2025"), "completed: " + dq(rp("Q1 2025"), "Closed asset sales of $1.3 billion in the first quarter and repaid debt of $2.3 billion to date in 2025")),
    deal(R("Q2 2025"), "announced or completed: " + dq(rp("Q2 2025"), "Announcing $950 million of additional divestitures since the start of the second quarter of 2025, of which approximately $370 million has already closed.")),
    deal(A["oxychem"][1], "agreed, in no figure: " + F8("oxychem", "Berkshire Hathaway has agreed to acquire from Occidental, by or through one or more of its subsidiaries, all of the issued and outstanding equity interests in "
         "Occidental Chemical Corporation, which holds Occidental’s chemical business, in an all-cash transaction (the “Transaction”) for $9.7 billion")),
    deal(A["sold"][1], "completed, in no figure yet: the sale of the chemical business (OxyChem) to Berkshire Hathaway; " + F8("sold", "On January 2, 2026, and pursuant to the Purchase Agreement, Occidental completed the "
         "Divestiture for $9.7 billion in cash"))]
assert LATER == {"2006-08-16": 2.0, "2014-12-01": 1.042, "2016-02-25": 10000 / 9983}, ("Yahoo books the warrants of 2020-08-03 as no factor", LATER)
assert [d["published"] for d in f["deals"]] == sorted(d["published"] for d in f["deals"])


# Yahoo's dividends since 2022 (labels only, never an input) against the amounts the releases declare, by quarter of the ex-date
paid = {}
for v in chart["events"]["dividends"].values():
    if "2022-01-01" <= day_of(v["date"]) <= CUT:
        paid.setdefault(f"Q{(int(day_of(v['date'])[5:7]) + 2) // 3} {day_of(v['date'])[:4]}", []).append(v["amount"])
declared = {x: DV(x, int(x[1]) + 1)[4 + int(x[1])] for x in Q if x != "Q4 2021"}
assert all(paid[x] == [y] for x, y in declared.items()) and set(paid) - set(declared) == {"Q4 2026"} and paid["Q4 2026"] == [0.28], paid

assert dump(cut_back(f)) == dump(old), "an earlier fact changed"
f["_doc"] = old["_doc"]
js = dump(f)
json.dump(CHECK, open(os.path.join(SP, "checklist_oxy_2022.json"), "w"), ensure_ascii=False, indent=1)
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
for v in f["history_vintages"][-5:]:
    print(v["published"], v["eps_normalized"], v["eps_excluded"], v["revenue_usd_b"], v["diluted_shares_m"], v["groups"], v["prev_fy_margin"], v["tax_rate"], v["fcf_b"], v["prev_fy_prod"], v["prev_fy_prod_pct"],
          v["prev_fy_chem_pct"], v["cash_b"], v["sources"], v["note_sources"])
for d in f["dividends"][-13:]:
    print(d["published"], d["quarterly"])
for d in f["deals"][-15:]:
    print(d["published"], d["text"][:110])
