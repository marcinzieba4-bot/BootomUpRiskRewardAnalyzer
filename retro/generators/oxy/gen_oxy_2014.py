#!/usr/bin/env python3
"""Extend retro/facts/OXY.json with 2014-2017 (filings that count from 2014-01-01 to 2017-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_oxy.py and gen_oxy_2010.py: each raw figure is read from its own row by label (the row text is kept in the
fact), every rate, margin and change is computed, every quotation is asserted present in its own filing word for word, and a verbatim checklist
is written. No filing after 2017-12-31 is cited. The downloads (keep them outside the repository):

    python3 retro/tools/edgar.py index 797468 <dir>
    python3 retro/tools/edgar.py fetch 797468 <dir> --from 2014-01-01 --to 2017-12-31 --forms 8-K 8-K/A 10-Q 10-K 10-K/A

    python3 -I retro/generators/oxy/gen_oxy_2014.py --filings <dir> [--facts-in <2008-2013 sheet>] [--out retro/facts/OXY.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_oxy_2014.json

--facts-in is the 2008-2013 sheet gen_oxy_2010.py writes; without it the sheet on disk is cut back to its facts of 2008-2013. Either way its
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
_ap.add_argument("--out", default=os.path.join(REPO, "retro", "facts", "OXY.json"))
_ap.add_argument("--check", action="store_true", help="compare with the sheet on disk, write nothing")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT, OLD_END = "2014-01-01", "2017-12-31", "2013-12-31"
OLD_SHA = "369e03647f72ee5ebb6dc39a75b514d5ab8995ac4b01061cc20fb0d6c47d8fa6"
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
OWN_KEYS = ("FY2014 10-K", "FY2016 10-K")            # this range's price checks


def cut_back(f):
    """The sheet with the facts published by OLD_END only."""
    f = copy.deepcopy(f)
    f["sources"] = {k: s for k, s in f["sources"].items() if s["published"] <= OLD_END}
    for k in LISTS:
        f[k] = [x for x in f[k] if x["published"] <= OLD_END]
    f["price_check_pct"] = {k: v for k, v in f["price_check_pct"].items() if not k.startswith(OWN_KEYS)}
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

def table(p, label, n, after=None, nth=0):
    """A row of the quarterly schedules in use from the Q2 2015 release: last year's quarters and year, then this year's quarters (and the year to date)."""
    v = row(p, label, 5 + n, after, nth)
    return v


def total_sales(p, n):
    """The net sales total, a row without a label: the line after the segment eliminations in the consolidated statement."""
    lines = text(p)[1]
    i = next(i for i, x in enumerate(lines) if x.strip() == "Net sales")
    i = next(j for j in range(i, i + 8) if lines[j].startswith("Eliminations |")) + 1
    x = re.sub(r"\s+", " ", lines[i]).strip()
    v = [num(c) for c in (c.strip() for c in x.split("|")) if NUM.match(c)]
    assert len(v) == 5 + n and len(x.split("|")) == 5 + n, (p, x)
    CHECK.setdefault(p, []).append(x)
    LAST_ROW.append("Net sales, total: " + x)
    return v


def chg(a, b):
    """a change over the year-ago figure; over a year-ago loss's absolute value (the CAT rule, build_oxy.py's check_print)"""
    return pct1(a, b) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)


# ── the quarterly prints: the earnings releases (8-K exhibit 99.1; to Q2 2014 also the remarks, 99.2, and schedules, 99.3) ──
PR, ACC, PCORE = [], {}, {}
PRODUCTION = r"^SUMMARY OF OPERATING STATISTICS - PRODUCTION"       # not the table of sales volumes beside it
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
         "eps_note": f"core results per diluted share {usd(e)} vs {usd(e0)} ({r['gaap_word']} {usd(g)} vs {usd(g0)})", "next_print": next_print(quarter)}
    if "fya" in r:
        d["fy_actual"] = r["fya"]
    d["rows"] = LAST_ROW[r["k0"]:]
    PR.append(d)
    ACC[quarter] = acc


def full_year(fy, quarter, eps, restated, rev, sh, pt, tax, prod, chem, cash_b, fcf_b, fcf_note, note, rrev=None):
    fl = f"FY{fy % 100:02d}"
    a = {"fy": fy, "fy_label": fl, "eps": eps, "restates": {str(fy - 1): restated}, "eps_basis": "core results per diluted share", "revenue_usd_b": round(rev[0] / 1000, 6),
         "diluted_shares_m": sh, "margin": round(pt / rev[0] * 100, 2), "margin_note": f"{fl} pre-tax income {mil(pt)} / net sales ${rev[0]:,.0f}M ({quarter} release)",
         "tax_rate": round(tax / pt, 4), "tax_note": f"{fl} income taxes {mil(tax)} / pre-tax {mil(pt)} ({quarter} release)",
         "sales_growth": pct1(rev[1], rev[0]), "prod": prod[0], "prod_pct": pct1(prod[1], prod[0]), "chem": chem[0], "chem_pct": pct1(chem[1], chem[0]),
         "cash_b": cash_b, "fcf_b": round(fcf_b, 3), "fcf_note": fcf_note, "note": note}
    if rrev:
        a["restates_revenue"] = {str(fy - 1): round(rrev / 1000, 6)}
    if eps <= 0:
        a["eps_excluded"] = LOSS
    return a


SUP = "{}: net sales, chemical net sales, production, pre-tax income, core results per share{}"
CONT = "GAAP from continuing operations"


def early(acc, q, fy, cash):
    """Q4 2013 to Q2 2014: the layout of 2010-2013, with a supplement (exhibit 99.3) that prints core results per share and pre-tax income"""
    p, sc, p3, quarter, n = exhibit(acc, 1), exhibit(acc, 2), exhibit(acc, 3), f"Q{q} {fy}", 2 if q == 1 else 4
    sid, k0 = src(acc, f"Occidental {quarter} results (8-K exhibits 99.1 to 99.3)", SUP.format(quarter, ", cash and debt")), len(LAST_ROW)
    rev, chem = row(p, "Net [Ss]ales", n), row(p, "Chemical", n)
    prod = row(p, r"Barrels of Oil Equivalent \(MBOE\)", n, after=PRODUCTION)
    pt, sh = row(p3, "Pre-tax income", 3 if q == 1 else 5), row(p, "DILUTED", n)
    debt = row(p3, r"Long-Term Debt \(including current maturities\)", 2)[0]
    gaap = row(p, "Income from continuing operations", n, after=r"^DILUTED EARNINGS PER COMMON SHARE")
    e = row(p3, "EPS - Diluted", 2)
    core = row(p3, r"Core Results \(millions\)", 2)
    assert abs(core[0] / sh[0] - e[0]) < 0.02, (quarter, "core results over diluted shares")
    quote(sc, cash[1])
    r = dict(sid=sid, k0=k0, rev=rev[:2], chem=chem[:2], prod=prod[:2], pt=(pt[0], pt[2]), eps=e, gaap=gaap[:2], shares=sh[0], cash_b=cash[0],
             debt_note=f"total debt ${debt / 1e3:.3f}B", prod_basis="continuing operations", gaap_word=CONT)
    if q == 4:
        cy, tax, cx, cf = row(p, "TOTAL CORE RESULTS", 4, nth=1), row(p3, "Total", 5, after=r"^Pre-tax income"), row(p, "CAPITAL EXPENDITURES", 4), row(p3, r"Cash Flow from Operations \(millions\)", 2)
        for s in ("Asset impairments and related items | 607 | 1,731", "Carbocloro sale gain | (131) | -", "Plains Pipeline sale gain and other | (1,030) | -", "consultants (b) | 55 | -",
                  "Litigation reserves | - | 20", "Tax effect of pre-tax adjustments | 179 | (636)", "Discontinued operations, net (c) | 19 | 37"):
            quote(p, s)
        assert 0.5 < gaap[2] / cy[1] < 2, "far from the AAPL FY2002 test and its mirror"
        r["fya"] = full_year(fy, quarter, cy[1], cy[3], rev[2:], sh[2], pt[3], tax[3], prod[2:], chem[2:], cash[0], (cf[0] - cx[2]) / 1000,
                             f"operating cash flow ${cf[0]:,.0f}M, as rounded there, less capital expenditures ${cx[2]:,.0f}M ({quarter} release)",
                             f"core results of {usd(cy[1])} a diluted share (GAAP {usd(gaap[2])} from continuing operations); {fy - 1} at the {usd(cy[3])} of the same table")
    add(acc, q, fy, r)


early("0000797468-14-000002", 4, 2013, (3.4, "our cash balance was $3.4 billion at December 31."))
early("0001104659-14-034360", 1, 2014, (2.3, "our cash balance was $2.3 billion at March 31."))
early("0001104659-14-055288", 2, 2014, (2.4, "our cash balance was $2.4 billion at June 30."))


# Q3 2014: exhibit 99.1 alone, without a balance sheet
def q3_2014():
    acc, quarter = "0001104659-14-073219", "Q3 2014"
    p, sid, k0 = exhibit(acc, 1), src(acc, f"Occidental {quarter} results (8-K exhibit 99.1)", SUP.format(quarter, "")), len(LAST_ROW)
    rev, chem = row(p, "Net Sales", 4), row(p, "Chemical", 4, after=r"^SEGMENT NET SALES")
    prod, sh = row(p, r"Barrels of Oil Equivalent \(MBOE\)", 4, after=PRODUCTION), row(p, "DILUTED", 4)
    gaap = row(p, "Income from continuing operations", 4, after=r"^DILUTED EARNINGS PER COMMON SHARE")
    ic = row(p, r"Income from Continuing Operations \(a\)", 4, after=r"^SEGMENT EARNINGS - PRE-TAX")
    tx = row(p, "Income taxes", 4, after=r"^SEGMENT EARNINGS - PRE-TAX")
    e, e0 = row(p, "Diluted Earnings Per Common Share", 2)[1], row(p, "Diluted Earnings Per Common Share", 2, nth=1)[1]
    last = PR[-1]
    assert "balance sheet" not in text(p)[0].lower() and last["quarter"] == "Q2 2014"
    pt = tuple(a - b for a, b in zip(ic[:2], tx[:2]))
    assert pt[1] == next(x for x in old["prints"] if x["quarter"] == "Q3 2013")["raw"]["pretax_m"]
    add(acc, 3, 2014, dict(sid=sid, k0=k0, rev=rev[:2], chem=chem[:2], prod=prod[:2], pt=pt, eps=(e, e0), gaap=gaap[:2], shares=sh[0], cash_b=last["cash_b"],
                           debt_note=last["debt_note"] + ", both at the end of June, as this release prints no balance sheet", prod_basis="continuing operations", gaap_word=CONT))


q3_2014()


# Q4 2014 and Q1 2015: California Resources in discontinued operations, 2013 and 2014 restated in the release
def spun(acc, q, fy, heads, n, bal):
    p, quarter = exhibit(acc, 1), f"Q{q} {fy}"
    sid, k0 = src(acc, f"Occidental {quarter} results (8-K exhibit 99.1)", SUP.format(quarter, ", cash and debt")), len(LAST_ROW)
    rev, chem = row(p, "Net Sales", n), row(p, "Chemical", n, after=r"^(NET SALES \||SEGMENT NET SALES)")
    prod, sh = row(p, "Total Production", n), row(p, "DILUTED", n)
    gaap = row(p, r"Income (\(loss\) )?from continuing operations", n, after=r"^DILUTED EARNINGS PER COMMON SHARE")
    pt, eps, tax = [], [], []
    for h in heads:                               # each period's table before tax allocations: reported income, significant items, core results
        tx = row(p, "(Unallocated taxes|Taxes)", None, after=h)[0]
        ic = row(p, r"Income (\(loss\) )?from continuing operations", 3, after=h)[0]
        pt.append(ic - tx)
        tax.append(-tx)
        eps.append(row(p, "Diluted Earnings [Pp]er Common Share", 2, after=h)[1])
    r = dict(sid=sid, k0=k0, rev=rev[:2], chem=chem[:2], prod=prod[:2], pt=pt[:2], eps=eps[:2], gaap=gaap[:2], shares=sh[0], gaap_word=CONT,
             prod_basis="continuing operations, without California", **bal(p))
    if q == 4:
        s = "Operating cash flow from continuing operations, excluding capital accruals was $9.4 billion and the company spent $8.7 billion for capital expenditures, net of partner"
        quote(p, s)
        for w in ("4,766 | (b)", "(b) Domestic asset impairments.", "Foreign | 2,935 | 1,066 | (c) | 4,001", "(1,351) | (f)", "(h) Joslyn impairment and CRC investment MTM adjustments."):
            quote(p, w)
        core = row(p, "Net Income", 3, after=heads[2])[2]
        assert abs(core / sh[2] - eps[2]) < 0.02
        r["fya"] = full_year(fy, quarter, eps[2], eps[3], rev[2:], sh[2], pt[2], tax[2], prod[2:], chem[2:], r["cash_b"], 9.4 - 8.7,
                             f"operating cash flow of $9.4B from continuing operations less capital spending of $8.7B, both as rounded there ({quarter} release)",
                             f"core results of {usd(eps[2])} a diluted share (GAAP {usd(gaap[2])} from continuing operations); {fy - 1} at the {usd(eps[3])} of the same release, both now "
                             "without the California operations, moved to discontinued operations", rev[3])
    add(acc, q, fy, r)


_row = row


def row(p, label, n, after=None, nth=0):  # noqa: F811
    """row(), or with n=None the figures of the row, however many (a tax row with or without an adjustment)"""
    if n is not None:
        return _row(p, label, n, after, nth)
    for k in (3, 2, 1):
        try:
            return _row(p, label, k, after, nth)
        except AssertionError as err:
            if len(err.args[0]) != 4:
                raise
    raise AssertionError((p, label))


def bal_q4(p):
    quote(p, "Year-end 2014 cash balance of $7.8 billion exceeds total debt of $6.8 billion")
    return {"cash_b": 7.8, "debt_note": "total debt $6.8B, both as rounded there"}


def bal_q1(p):
    c, rc, cm, ltd = (row(p, k, 2)[0] for k in ("Cash and cash equivalents", "Restricted cash", "Current maturities of long-term debt", "LONG-TERM DEBT, NET"))
    return {"cash_b": round(c / 1e3, 3), "debt_note": f"restricted cash ${rc / 1e3:.3f}B, total debt ${(cm + ltd) / 1e3:.3f}B"}


spun("0001104659-15-005176", 4, 2014, (r"^FOURTH QUARTER 2014$", r"^FOURTH QUARTER 2013$", r"^TWELVE MONTHS 2014$", r"^TWELVE MONTHS 2013$"), 4, bal_q4)
spun("0001104659-15-034476", 1, 2015, (r"^FIRST QUARTER 2015$", r"^FIRST QUARTER 2014$"), 2, bal_q1)
LOSS = "a loss: $(1.01) a diluted share on the company's own core results, $(0.75) GAAP"


# Q2 2015 on: the schedules by quarter
ONE_OFFS = {  # the year's significant items before tax, in the Q4 release's own detail (the one-off test of the section's EPS rule; no recurring fair value change)
    2015: ["Asset impairments and related items | - | (471) | - | (4,295) | (4,766) | (264) | 14 | (1,852) | (1,355) | (3,457)",
           "Asset impairments and related items | - | - | - | (1,066) | (1,066) | (46) | (1) | (1,438) | (3,565) | (5,050)",
           "Asset sale gain | - | - | - | - | - | - | - | 98 | - | 98", "Asset impairments and related items | 66 | 78 | (50) | (63) | 31 | (10) | 3 | (7) | (1,245) | (1,259)",
           "Asset impairments | - | - | - | (1,358) | (1,358) | - | - | (5) | (230) | (235)", "Severance, spin-off costs and other items | - | (16) | (21) | (24) | (61) | (14) | (6) | (95) | (3) | (118)"],
    2016: ["Asset sales gains (losses) | (13) | 18 | - | 5 | 10 | 48 | - | 59 | - | 107", "Asset sale gains | - | - | 98 | - | 98 | 88 | - | - | - | 88",
           "Asset impairments and related items | (10) | 3 | (7) | (1,245) | (1,259) | - | - | (160) | - | (160)",
           "Asset impairments and related items (a) | - | - | (5) | (230) | (235) | (78) | - | - | (541) | (619)", "(a) The Q4 2016 amount represented a reserve for doubtful accounts."]}
def sched(acc, q, fy, prod_row):
    p, quarter, n = exhibit(acc, 1), f"Q{q} {fy}", q + 1
    sid, k0 = src(acc, f"Occidental {quarter} results (8-K exhibit 99.1)", SUP.format(quarter, ", cash and debt")), len(LAST_ROW)
    pick = lambda v: (v[5 + q - 1], v[q - 1])  # noqa: E731
    year = lambda v: (v[5 + q], v[4])  # noqa: E731
    rev, chem = total_sales(p, n), table(p, "Chemical", n, after=r"^Net sales$")
    prod = table(p, *prod_row[:1], n, after=prod_row[1])
    eps, gaap = table(p, r"Core EPS - Diluted \(\$/share\)", n), table(p, r"Reported EPS - Diluted \(\$/share\)", n)
    core, sh = table(p, r"Core (Income \(Loss\) )?\(\$ millions\)", n), table(p, r"Diluted \(millions\)", n)
    H = r"^Reported (Income|Results) \|"
    pt = table(p, r"Pre-tax [Ii]ncome( \(Loss\))?", n, after=H)
    fed, fgn = table(p, "Federal and state", n, after=H), table(p, "Foreign", n, after=r"^Taxes$")
    fgn = table(p, "Foreign", n, after=H, nth=1)                 # the second row of that name: taxes, after the oil and gas line
    ic = table(p, "Income (\\(Loss\\) )?From Continuing Operations", n, after=H)
    i = 5 + q - 1
    assert all(abs(pt[j] + fed[j] + fgn[j] - ic[j]) < 1.5 for j in (i, q - 1, 4)), (quarter, "pre-tax income, taxes and income from continuing operations")
    assert abs(core[i] / sh[i] - eps[i]) < 0.02
    B = r"^CURRENT ASSETS$"
    c, rc, cm, ltd = (row(p, k, 4 + q, after=B)[-1] for k in ("Cash and cash equivalents", "Restricted cash", "Current maturities of long-term debt", "LONG-TERM DEBT, NET")) if (fy, q) < (2017, 1) else \
        (row(p, "Cash and cash equivalents", 4 + q, after=B)[-1], 0.0, *(row(p, k, 4 + q, after=B)[-1] for k in ("Current maturities of long-term debt", "LONG-TERM DEBT, NET")))
    r = dict(sid=sid, k0=k0, rev=pick(rev), chem=pick(chem), prod=pick(prod), pt=pick(pt), eps=pick(eps), gaap=pick(gaap), shares=sh[i], cash_b=round(c / 1e3, 3),
             debt_note=(f"restricted cash ${rc / 1e3:.3f}B, " if rc else "") + f"total debt ${(cm + ltd) / 1e3:.3f}B", prod_basis="as reported, sold operations in",
             gaap_word="GAAP, net income")
    if q == 4:
        cf, cx = table(p, "Operating - continuing operations", n), table(p, "Capital expenditures", n)
        for s in ONE_OFFS[fy]:
            quote(p, s)
        gy, ey = year(gaap), year(eps)
        r["fya"] = full_year(fy, quarter, ey[0], ey[1], year(rev), sh[5 + q], pt[9], -(fed[9] + fgn[9]), year(prod), year(chem), r["cash_b"], (cf[9] + cx[9]) / 1000,
                             f"operating cash flow from continuing operations {mil(cf[9])} less capital expenditures {mil(-cx[9])} ({quarter} release)",
                             f"core results of {usd(ey[0])} a diluted share (GAAP {usd(gy[0])}, net income); {fy - 1} at the {usd(ey[1])} of the same table"
                             + ("; a loss on the company's own figure, so the year is excluded" if ey[0] <= 0 else ""))
        assert ey[0] > 0 or LOSS == f"a loss: {usd(ey[0])} a diluted share on the company's own core results, {usd(gy[0])} GAAP"
    add(acc, q, fy, r)


BOE = (r"Barrels of Oil Equivalent \(MBOE\)", None)
REP = (r"Worldwide \(MBOE/D\)", r"^Production - Reported$")
for a_ in (("0001104659-15-054610", 2, 2015, BOE), ("0001104659-15-073258", 3, 2015, BOE), ("0001104659-16-093778", 4, 2015, BOE),
           ("0001104659-16-117954", 1, 2016, ("TOTAL REPORTED PRODUCTION", r"^REPORTED NET MBOE")), ("0001104659-16-136332", 2, 2016, REP), ("0001104659-16-153503", 3, 2016, REP),
           ("0001104659-17-007592", 4, 2016, REP), ("0001104659-17-029630", 1, 2017, REP), ("0001104659-17-048858", 2, 2017, REP), ("0001104659-17-065207", 3, 2017, REP)):
    sched(*a_)
Q = {p["quarter"]: p for p in PR}
f["prints"] += PR
FA = {y: Q[f"Q4 {y}"]["fy_actual"] for y in (2013, 2014, 2015, 2016)}
assert [(a["eps"], *a["restates"].values()) for a in FA.values()] == [(6.95, 7.09), (4.83, 5.76), (0.12, 4.83), (-1.01, 0.12)]

# ── history vintages: the FY2013-FY2016 10-Ks, the ten fiscal years to the latest one, each year from the latest filing that reports it ──
VV = {2013: "Volatile global and local commodity pricing strongly affects Occidental’s results of operations."}
VV[2014] = VV[2015] = VV[2016] = "Volatile global and local commodity pricing strongly affect Occidental’s results of operations."
CS = {2013: "Occidental’s financial results correlate closely to the prices it obtains for its products, particularly oil and, to a lesser extent, natural gas and NGLs, and its chemical products."}
CS[2014] = CS[2015] = CS[2016] = CS[2013].replace("’", "'")
PRODL = {2013: r"Total Production \(MBOE\) \(a,b\)", 2014: r"Total Production \(MBOE\) \(a\)", 2015: r"Total Production \(MBOE\) \(a\)", 2016: r"Total Production \(MBOE\) \(a\)"}
RESV = {2014: "Occidental had proved reserves at year-end 2014 of 2,819 million BOE", 2015: "Occidental had proved reserves at year-end 2015 of 2,200 million BOE",
        2016: "Occidental had proved reserves at year-end 2016 of 2,406 million BOE"}
GHG = {2014: "Occidental could face risks of project execution, increased costs and taxes and lower demand for and restrictions or prohibition on the use of its products as a result of legislation, "
             "regulations or policies that seek to control or reduce the production, use or emissions of “greenhouse gases” (GHG), to control or reduce the production or consumption of fossil fuels, "
             "or to increase the use of renewable or alternative energy sources.",
       2015: "Consequently, legislation and regulatory programs designed to reduce emissions of greenhouse gases could have an adverse effect on Occidental’s business, financial condition and results "
             "of operations.",
       2016: "Consequently, government actions designed to reduce emissions of greenhouse gases could have an adverse effect on Occidental’s business, financial condition and results of operations."}
CLD = "Use of the internet, cloud services and other public networks exposes Occidental’s business to cyber-attacks"
prev = old["history_vintages"][-1]


def reads(p, fy):
    """each live theme read on the 10-K's own words (the FCX and COP 2014-2017 encoding)"""
    t = text(p)[0].lower()
    assert not [w for w in ("e-commerce", "ecommerce", "amazon", "streaming") if w in t], fy
    if fy == 2016:
        cloud = f"out of scope, the 10-K names cloud services once, as a network it uses: '{quote(p, CLD)}'"
        assert t.count("cloud") == 1
    else:
        assert "cloud" not in t
        cloud = "out of scope, the 10-K does not contain the word cloud"
    o = {"OFFSHORE": "out of scope, offshore delivery of consulting and IT services is not an oil and gas producer's business", "CLOUD": cloud,
         "ECOMMERCE": "out of scope, the 10-K names neither e-commerce nor Amazon", "STREAMING": "out of scope, the 10-K does not contain the word streaming"}
    if fy >= 2014:
        n = re.search(r"of ([\d,]+) million BOE", quote(p, RESV[fy]))[1]
        o["ENERGY_TRANSITION"] = f"in scope, the 10-K counts {n} million barrels of oil equivalent of proved oil and gas reserves and names climate policy as a risk"
    return o


def vintage(acc, fy):
    global prev
    p, k, fl, y, y0 = path(acc, "10-K__*.rows.txt"), f"FY{fy}", f"FY{fy % 100:02d}", str(fy), str(fy - 1)
    sid, q4 = src(acc, f"{NAME} {k} 10-K", f"history vintage {k} ({fy - 4}-{fy}); the dividend; the 'why'"), Q[f"Q4 {fy}"]
    a, yrs = q4["fy_actual"], [str(fy - i) for i in range(5)]
    rev = dict(zip(yrs, row(p, "Net sales", 5)))
    sh = dict(zip(yrs, row(p, "Total diluted weighted average common shares", 3)))
    eps = {**({y: a["eps"]} if a["eps"] > 0 else {}), **a["restates"]}
    o = {}
    for name, new, was, s in (("eps_normalized", eps, "eps_sources", q4["source"]), ("revenue_usd_b", {t: round(x / 1e3, 6) for t, x in rev.items()}, "revenue_sources", sid),
                              ("diluted_shares_m", sh, "shares_sources", sid)):
        o[name], o[was] = {}, {}
        for t in [str(t) for t in range(fy - 9, fy + 1)]:
            if name == "eps_normalized" and t not in new and t not in prev[name]:
                assert (t, a["eps"]) == ("2016", -1.01)
                continue
            o[name][t], o[was][t] = (new[t], s) if t in new else (prev[name][t], prev[was][t])
    pt = row(p, r"INCOME (\(LOSS\) )?BEFORE INCOME TAXES AND OTHER ITEMS", 3)
    tx = [-x for x in row(p, r"(Provision for|\(Provision for\) benefit from) domestic and foreign income taxes", 3)]
    cont = fy >= 2014                                                # from the FY2014 10-K capital expenditures are without California's
    cf = row(p, "Operating cash flow from continuing operations" if cont else "Net cash provided by operating activities", 3)[0]
    cx = -row(p, "Capital expenditures", 5)[0]                       # Item 6
    ca = row(p, "Cash and cash equivalents", 2)[0]
    g = {lab: row(p, lab, 3)[:2] for lab in ("Oil and Gas", "Chemical")}
    m, el = row(p, "Midstream and Marketing", 3)[:2], row(p, r"Eliminations \(a\)", 3)[:2]
    g["Midstream and marketing, net of eliminations"] = [rev[t] - g["Oil and Gas"][i] - g["Chemical"][i] for i, t in enumerate((y, y0))]
    assert all(abs(g["Midstream and marketing, net of eliminations"][i] - m[i] - el[i]) < 1.5 for i in (0, 1)), fy
    pr = row(p, PRODL[fy], 3)
    assert (rev[y], pr[0], g["Chemical"][0]) == (round(a["revenue_usd_b"] * 1e3, 3), a["prod"], a["chem"]), (fy, "the release and the 10-K agree")
    assert abs(sh[y] - a["diluted_shares_m"]) < 0.35, fy             # 2014: 781.4 in the release, 781.1 in the 10-K
    assert not re.search(r"cyclical|commodit(y|ies) business|core (results|earnings|income)", text(p)[0], re.I), sid
    seam = "; from 2009 without the Argentine operations (discontinued), the years before with them" + (
        {2014: "; 2013 and 2014 without the California operations (discontinued)", 2013: ""}.get(fy, "; from 2013 without the California operations (discontinued)")
        + (", the years before with them" if fy >= 2014 else ""))
    basic = "2004 on basic shares, the only per-share figure published, from 2005 on diluted shares" if fy == 2013 else "on diluted shares"
    es = sorted(set(o["eps_sources"].values()), key=lambda s: -int(s[2:]))
    if q4["source"] not in es:
        es = [q4["source"]] + es
    vv = {"company": NAME, "exchange": "NYSE", "business_line": prev["business_line"], "margin_signal_name": "Pre-tax margin change", **o,
          "eps_excluded": {y: LOSS} if a["eps"] <= 0 else {}, "eps_first_excluded": {}, "published": sp(sid), "sources": [sid] + es,
          "note_sources": sorted(({s for w in ("revenue_sources", "shares_sources") for s in o[w].values()}) - {sid, *es}, key=lambda s: -int(s[2:])),
          "fy_label": fl, "pe_window_start": None, "prev_fy_margin": round(pt[0] / rev[y] * 100, 2),
          "prev_fy_margin_note": f"{fl} income before taxes and other items {mil(pt[0])} / net sales ${rev[y]:,.0f}M ({k} 10-K)",
          "tax_rate": round(tx[0] / pt[0], 4), "tax_note": f"{fl} income taxes {mil(tx[0])} / pre-tax {mil(pt[0])} ({k} 10-K)",
          "prev_fy_sales_growth": pct1(rev[y0], rev[y]), "prev_fy_prod": pr[0], "prev_fy_prod_pct": pct1(pr[1], pr[0]), "prev_fy_chem": g["Chemical"][0],
          "prev_fy_chem_pct": pct1(g["Chemical"][1], g["Chemical"][0]), "franchise_source": f"{k} 10-K", "last_eps_basis": "core results per diluted share",
          "cash_b": round(ca / 1e3, 3), "fcf_b": round((cf - cx) / 1e3, 3), "fcf_label": fl,
          "fcf_note": f"operating cash flow {'from continuing operations ' if cont else ''}${cf:,.0f}M less capital expenditures ${cx:,.0f}M ({k} 10-K)",
          "groups": [[lab, round(v[0] / 1e3, 6), pct1(v[1], v[0])] for lab, v in g.items()], "groups_basis": f"{fl} net sales by segment ({k} 10-K)",
          "kind": "DURABLE", "why": f"'{quote(p, VV[fy])}' '{quote(p, CS[fy])}' (the {k} 10-K's own words; it does not call its business or its markets cyclical, so DURABLE, the MU rule)",
          "normalization": "the company's earnings per share excluding significant items ('earnings before special items', then 'core earnings' or 'core results'), each year from the "
                           f"latest filing that prints it per share (the ACN, XOM and COP rule): {basic}{seam}; each year from 2009 was tested for one-offs on its own Q4 release"
                           + ("; 2016 excluded, a loss on the company's own core results too" if a["eps"] <= 0 else ""),
          "theme_reads": reads(p, fy)}
    if fy == 2013:
        vv["cloud_words"] = f"the {k} 10-K does not contain the word 'cloud'"
    else:
        vv["reserves_words"] = "counts " + re.search(r"of ([\d,]+ million) BOE", RESV[fy])[1] + f" barrels of oil equivalent of proved reserves at the end of {fy}"
        vv["transition_quote"] = quote(p, GHG[fy])
    f["history_vintages"].append(vv)
    prev = vv
    return p, sid


K13, S13 = vintage("0000797468-14-000011", 2013)
K14, S14 = vintage("0000797468-15-000003", 2014)
K15, S15 = vintage("0000797468-16-000017", 2015)
K16, S16 = vintage("0000797468-17-000003", 2016)

# ── the outlooks in the releases and their filed remarks: production and chemical segment earnings, display only ──
U_P = "a volume outlook, no input of method r2 (the XOM production rule)"
U_C = "one segment's earnings, no input of method r2 (the MSFT segment rule)"
assert {g["unused"] for g in old["guides"]} == {U_P, U_C}


def outlook(quarter, items):
    for kind, fy, q, s, k in items:
        f["guides"].append({"fy": fy, "q": q, "kind": kind, "published": Q[quarter]["published"], "source": Q[quarter]["source"], "doc": f"{quarter} {'remarks' if k == 2 else 'release'}",
                            "display": quote(exhibit(ACC[quarter], k), s), "unused": U_P if kind == "production" else U_C})


outlook("Q4 2013", [("production", 2014, None, "we expect our companywide production volumes to grow to between 780,000 and 790,000 barrels per day compared to 763,000 barrels per day in 2013", 2),
                    ("chemical", 2014, 1, "We expect first quarter 2014 earnings to be $100 million.", 2)])
outlook("Q1 2014", [("production", 2014, 2, "In the second quarter, excluding Hugoton, we expect Domestic production will increase between 6,000 and 8,000 BOE per day on a sequential quarterly basis.", 2),
                    ("chemical", 2014, 2, "We expect second quarter 2014 earnings to be about $130 million.", 2)])
outlook("Q2 2014", [("production", 2014, 3, "Excluding the Hugoton, total companywide production in the third quarter is expected to increase by 15,000 to 17,000 BOE per day sequentially, or at an "
                     "annualized rate of about 8 percent.", 2),
                    ("chemical", 2014, 3, "We expect our third quarter pre-tax earnings to be about $150 million", 2)])
outlook("Q4 2014", [("production", 2015, None, "Oil and gas production is expected to grow 6 to 10 percent in 2015", 1)])
outlook("Q1 2015", [("production", 2015, None, "we are raising our guidance for 2015 average production to grow between 60,000 and 80,000 BOE per day compared to the 2014 rate of 591,000 BOE per day.", 1)])
outlook("Q4 2015", [("production", 2016, None, "Our 2016 capital program is expected to be no more than $3.0 billion with production growth of 2 to 4 percent from ongoing operations.", 1)])
outlook("Q2 2016", [("production", 2016, None, "should translate into full-year production growth at the high end of our 4 to 6 percent guidance", 1)])
f["guides"].sort(key=lambda g: (g["published"], g["fy"], g["q"] or 0, g["kind"]))

# ── dividends and repurchases, dated records: each rate from the first filing read that states it ──
A8F, A8O, A8C = "0000797468-14-000007", "0001104659-14-070524", "0000797468-14-000082"
S8F = src(A8F, "Occidental 8-K: the California separation, the Hugoton sale, the dividend and repurchase increases (Items 5.02, 7.01 and 8.01)", "dividend rate; a planned separation and sale")
S8O = src(A8O, "Occidental 8-K: the board approves the spin-off of California Resources (Items 1.01 and 8.01)", "the ratio, the record date and the expected distribution date")
S8C = src(A8C, "Occidental 8-K: completion of the spin-off of California Resources (Items 1.01, 2.01 and 7.01)", "the distribution of 2014-11-30")
P8F = path(A8F, "EX-99.2__*.rows.txt")
C8F, C8O, C8C = (path(a, "8-K__*.rows.txt") for a in (A8F, A8O, A8C))
rec = lambda sid, q, note, cap: {"published": sp(sid), "source": sid, "quarterly": q, "note": note, "capital": cap}  # noqa: E731
dq = lambda p, s: "'" + quote(p, s) + "'"  # noqa: E731
QR = lambda x: (Q[x]["source"], exhibit(ACC[x], 1))  # noqa: E731
C185 = "Occidental's share repurchase program of 185 million shares."
C76 = "Oxy’s Board authorized an increase of the company’s dividend to an annual rate of $3.04 per share."
(S1505, P1505), (S1608, P1608), (S1711, P1711) = QR("Q1 2015"), QR("Q2 2016"), QR("Q3 2017")
assert table(P1711, "DIVIDENDS PER COMMON SHARE", 4)[7] == 0.77
f["dividends"] += [
    rec(S8F, 0.72, "$0.72 a quarter: " + dq(P8F, "The Board raised the Company’s dividend by $.08 to $.72 per quarter, or an annual rate of $2.88 per share"),
        "dividend raised to $0.72 a quarter; " + dq(P8F, "The Board also has authorized the repurchase of an additional 30 million shares of the Company’s common stock.")),
    rec(S13, 0.72, "$0.72 a quarter: " + dq(K13, "On February 13, 2014, a quarterly dividend of $0.72 per share was declared on the common stock"),
        "dividend raised to $0.72 a quarter; " + dq(K13, "In February 2014, Occidental increased the number of shares authorized for its share repurchase program by 30 million from 95 million shares")),
    rec(S14, 0.72, "$0.72 a quarter: " + dq(K14, "On February 11, 2015, a quarterly dividend of $0.72 per share was declared on the common stock"),
        "dividend $0.72 a quarter; " + dq(K14, C185)),
    rec(S1505, 0.75, "$0.75 a quarter: " + dq(P1505, "Dividend increased for the thirteenth consecutive year from $2.88 to $3.00 annualized"),
        "dividend raised to $0.75 a quarter; a repurchase program of 185 million shares (FY2014 10-K)"),
    rec(S15, 0.75, "$0.75 a quarter: " + dq(K15, "On February 18, 2016, a quarterly dividend of $0.75 per share was declared on the common stock"),
        "dividend $0.75 a quarter; " + dq(K15, C185)),
    rec(S1608, 0.76, "$0.76 a quarter: " + dq(P1608, C76), "dividend raised to $0.76 a quarter; a repurchase program of 185 million shares (FY2015 10-K)"),
    rec(S16, 0.76, "$0.76 a quarter: " + dq(K16, "On February 16, 2017, a quarterly dividend of $0.76 per share was declared on the common stock"),
        "dividend $0.76 a quarter; " + dq(K16, "No shares were purchased under the program in 2016.")),
    rec(S1711, 0.77, "$0.77 a quarter: the third quarter's in the Q3 2017 release's table of dividends per share",
        "dividend raised to $0.77 a quarter; a repurchase program of 185 million shares (FY2016 10-K)")]

# ── the California Resources spin-off and the later distribution of the shares kept: `distributions`, Yahoo's factors undone ──
CRC = "California Resources, the California oil and gas business"
AIS = "0000797468-16-000020"
SIS = src(AIS, "Occidental 8-K: information statement on the distribution of its remaining California Resources shares (Item 8.01)", "terms of the special stock dividend")
quote(K15, "In February 2016, Occidental declared a special stock dividend for all of its 71.5 million shares of common stock of California Resources to stockholders of record as of February 29, 2016, "
           "to be distributed on March 24, 2016.")
quote(C8C, "received 0.4 shares of California Resources common stock for each share of Occidental common stock held as of the Record Date.")
assert LATER == {"2006-08-16": 2.0, "2014-12-01": 1.042, "2016-02-25": 10000 / 9983}, LATER
f["distributions"] += [
    {"published": sp(S8C), "effective": "2014-12-01", "yahoo_factor": 1.042, "source": S8C, "kind": "spin-off", "of": CRC,
     "note": "0.4 California Resources shares for every Occidental share, distributed on 2014-11-30; not a split: prices before 2014-12-01 stay as traded",
     "why": "California Resources, the California oil and gas business, was distributed to shareholders on 2014-11-30",
     "eps_note": "with the California oil and gas business, as no full year without it is public yet"},
    {"published": sp(S15), "effective": "2016-02-25", "yahoo_factor": 10000 / 9983, "source": S15, "kind": "special stock dividend", "of": "the California Resources shares kept at the spin-off",
     "note": "all 71.5 million California Resources shares still held, to holders of record of 2016-02-29; not a split: prices before 2016-02-25 stay as traded"}]

# ── sales, purchases, the spin-off and the Ecuador award: text only, each from the first filing read that makes it public ──
S1406, S1601, S1610 = (src("0001104659-14-044268", "Occidental 8-K: California Resources files its Form 10 (Item 7.01)", "a planned spin-off"),
                       src("0001193125-16-431766", "Occidental 8-K: terms of payment of the Ecuador award (Item 8.01, exhibit 99.1)", "the payment terms"),
                       src("0001193125-16-753488", "Occidental 8-K: purchases in the Permian Basin (Item 7.01, exhibit 99.1)", "purchases of about $2 billion"))
P1610, P1601 = path("0001193125-16-753488", "EX-99.1__*.rows.txt"), path("0001193125-16-431766", "EX-99.1__*.rows.txt")
rp = lambda x, k=1: exhibit(ACC[x], k)  # noqa: E731
deal = lambda sid, t: {"published": sp(sid), "source": sid, "text": t}  # noqa: E731
f["deals"] += [
    deal(S8F, "announced, in no figure: " + dq(C8F, "it has reached a definitive agreement to sell its Hugoton Field assets to an undisclosed buyer for pre-tax proceeds of $1.4 billion.") + " "
         + dq(C8F, "The Board of Directors has authorized the separation of Occidental’s California assets into an independent and separately traded company.")),
    deal(Q["Q1 2014"]["source"], "completed: " + dq(rp("Q1 2014", 2), "On April 30, we closed the sale of our Hugoton assets for $1.3 billion.") + "; planned, in no figure: "
         + dq(rp("Q1 2014", 2), "Completion of the separation of the California business is expected to occur in the fourth quarter of this year.")),
    deal(S1406, "planned, in no figure: " + dq(path("0001104659-14-044268", "EX-99.1__*.rows.txt"), "California Resources Corporation (CRC), has filed a Registration Statement on Form 10")
         + " (the spin-off of the California oil and gas business)"),
    deal(S8O, "approved, in no figure: " + dq(C8O, "On October 2, 2014, the Board of Directors of the Company approved the Spin-Off.") + " " + dq(
        C8O, "The Company’s shareholders will receive 0.4 shares of California Resources’ common stock for every one share of the Company’s common stock held at the close of business November 17, 2014")),
    deal(S8C, "completed: " + dq(C8C, "On November 30, 2014, Occidental effected the Distribution and California Resources is now an independent public company") + "; the figures of the releases to date still carry it"),
    deal(Q["Q4 2014"]["source"], "California is in discontinued operations from this release: " + dq(rp("Q4 2014"), "The spin-off of California Resources Corporation was completed on November 30, 2014 and "
         "its financial and operational results have been classified as discontinued operations.")),
    deal(Q["Q3 2015"]["source"], "planned, in no figure but the impairments: " + dq(rp("Q3 2015"), "We have made a strategic decision to exit the Williston Basin and will continue to evaluate and minimize our "
         "involvement in non-core operations in the Middle East and North Africa.")),
    deal(S1601, "an arbitration award: " + dq(P1601, "Ecuador will pay Occidental a total of approximately $1 billion.")),
    deal(Q["Q4 2015"]["source"], "completed: " + dq(rp("Q4 2015"), "The sale of our Williston Basin assets closed on November 20, 2015.")),
    deal(SIS, "a distribution of the shares kept at the spin-off: " + dq(path(AIS, "8-K__*.rows.txt"), "The special stock dividend will be made on March 24, 2016 to stockholders of record as of February 29, 2016.")
         + " (all 71.5 million California Resources shares Occidental still owned)"),
    deal(Q["Q1 2016"]["source"], "completed: " + dq(rp("Q1 2016"), "we completed the sale of the Piceance Basin assets on March 1, 2016")),
    deal(S1610, "completed purchases: " + dq(P1610, "it has acquired producing and non-producing leasehold acreage in the Permian Basin from private sellers.") + " " + dq(
        P1610, "The total purchase price for these transactions is approximately $2 billion, which has been funded from existing cash on hand.")),
    deal(Q["Q1 2017"]["source"], "completed: " + dq(rp("Q1 2017"), "In April 2017, Occidental completed the sale of its South Texas gas properties.")),
    deal(Q["Q2 2017"]["source"], "completed: " + dq(rp("Q2 2017"), "Acquired working interests in low decline, low capital intensity EOR production, while monetizing low priority non-strategic acreage"))]
f["deals"].sort(key=lambda x: x["published"])


# ── the price series against the 10-Ks' own price tables ──
def price_check(p, ys):
    """the largest gap in %"""
    worst = 0
    for i, y in enumerate(ys):
        hi, lo = row(p, "High", 4, nth=i), row(p, "Low", 4, nth=i)
        for q in range(4):
            ds = [d for d in TDAYS if d[:4] == str(y) and (int(d[5:7]) - 1) // 3 == q]
            worst = max(worst, abs(max(PX[d][0] * TRADED(d) for d in ds) / hi[q] - 1), abs(min(PX[d][1] * TRADED(d) for d in ds) / lo[q] - 1))
    return round(worst * 100, 2)


f["price_check_pct"].update({"FY2014 10-K, 2014 and 2013": price_check(K14, (2014, 2013)), "FY2016 10-K, 2016 and 2015": price_check(K16, (2016, 2015))})
print("largest gap between Yahoo's quarterly highs and lows, as traded, and the 10-Ks', %:", f["price_check_pct"])

assert dump(cut_back(f)) == dump(old), "an earlier fact changed"
f["_doc"] = old["_doc"]
js = dump(f)
json.dump(CHECK, open(os.path.join(SP, "checklist_oxy_2014.json"), "w"), ensure_ascii=False, indent=1)
if A.check:
    same = open(A.out, encoding="utf-8").read() == js
    print("identical" if same else "DIFFERS")
    sys.exit(0 if same else 1)
with open(A.out, "w", encoding="utf-8") as fh:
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
for d in f["dividends"][-8:]:
    print(d["published"], d["quarterly"])
for d in f["deals"][-14:]:
    print(d["published"], d["text"][:110])
