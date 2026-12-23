#!/usr/bin/env python3
"""Extend retro/facts/DVN.json with 2014-2017 (filings that count from 2014-01-01 to 2017-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_dvn.py and gen_dvn_2010.py: each raw figure is read from its own row by label (the row text is kept in the
fact), every rate, margin and change is computed, every quotation is asserted present in its own filing word for word, and a verbatim
checklist is written. No filing after 2017-12-31 is cited. The downloads (keep them outside the repository):

    python3 retro/tools/edgar.py index 1090012 <dir>
    python3 retro/tools/edgar.py fetch 1090012 <dir> --from 2014-01-02 --to 2018-01-10 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A

    python3 -I retro/generators/dvn/gen_dvn_2014.py --filings <dir> [--facts-in <2008-2013 sheet>] [--out retro/facts/DVN.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_dvn_2014.json

--facts-in is the 2008-2013 sheet gen_dvn_2010.py writes; without it the sheet on disk is cut back to its facts of 2008-2013. Either way its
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
_ap.add_argument("--out", default=os.path.join(REPO, "retro", "facts", "DVN.json"))
_ap.add_argument("--check", action="store_true", help="compare with the sheet on disk, write nothing")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT, OLD_END = "2014-01-01", "2017-12-31", "2013-12-31"
OLD_SHA = "58bb136f677e9b32be15f7d0995442f33d4cbf3e1fe6057b926a271c656fe555"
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
    f["price_check_pct"] = {k: v for k, v in f["price_check_pct"].items() if k[:6] in ("FY2004", "FY2006", "FY2008", "FY2010", "FY2012")}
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


def row(p, label, n, after=None, nth=0):
    """The n figures of the nth row whose first cell matches `label` after the line matching `after` (percent changes dropped)."""
    hits = rows_of(p, label, after)
    assert len(hits) > nth, (os.path.basename(p), label, after)
    x = re.sub(r"\s+", " ", hits[nth]).strip()
    v = [num(c) for c in (c.strip() for c in x.split("|")[1:]) if NUM.match(c)]
    assert len(v) == n, (os.path.basename(p), x, v, n)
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
OPS, BAL = r"^CONSOLIDATED STATEMENTS OF (OPERATIONS|EARNINGS)", r"^CONSOLIDATED BALANCE SHEETS"
CFS = r"^CONSOLIDATED STATEMENTS OF CASH FLOWS"
TOP = r"Total (operating revenues|revenues and other)"
PTL = r"(Earnings \(loss\)|Earnings|Loss)( from continuing operations)? before income taxes"
CONT = r"(Net earnings \(loss\)|Net earnings|Net loss) attributable to Devon"
DERL = r"Oil, gas and NGL derivatives"
GAIN = r"(Gains on asset sales|Asset dispositions and other)"
OCF = r"Net cash from operating activities"
ADJ = r"(Adjusted|Core)( diluted)? (earnings|loss)( \(loss\))? per share( attributable to Devon)? \([Nn]on-GAAP\)"
CORE = r"Core earnings( \(loss\))? attributable to Devon \(Non-GAAP\)( \(1\))?"
qdays = lambda q, y: (dt.date(y + (q == 4), q % 4 * 3 + 1, 1) - dt.date(y, q * 3 - 2, 1)).days  # noqa: E731
ydays = lambda y: (dt.date(y + 1, 1, 1) - dt.date(y, 1, 1)).days  # noqa: E731


def prt(acc, q, fy, per_boe=None, fya=None):
    p, quarter, y2 = path(acc, "EX-99.1__*.rows.txt"), f"Q{q} {fy}", f"FY{fy % 100:02d}"
    n = 2 if q == 1 else 4                        # the quarter's two columns first, then the year to date's
    sid = src(acc, f"Devon {quarter} results (8-K exhibit 99.1)", f"{quarter}: revenues, production, lease operating expenses, pre-tax earnings, "
              "diluted EPS from continuing operations, cash and debt" + ("; production guidance" if (fy, q) >= (2014, 3) else ""))
    day, when = f["sources"][sid]["published"], f["sources"][sid]["filed"]
    m_ = re.search(r"OKLAHOMA CITY ?[—–-] ?(\w+)\.? ?(\d+), (\d{4})", text(p)[0])
    assert m_, (acc, "release date")
    k0 = len(LAST_ROW)
    days = [qdays(q, fy), qdays(q, fy - 1), ydays(fy), ydays(fy - 1)]
    daily = None
    if (q, fy) == (4, 2013):                      # the last release that tabulates the period's total production
        boe = row(p, "Total Oil Equivalent", 4)
    else:                                         # MBoe a day from Q1 2014: over the period's own days
        daily = row(p, "Total Oil Equivalent", n) if fy == 2014 else row(p, "Total", n, after=r"^Oil equivalent \(MBoe/d\)")
        boe = [round(x * d / 1000, 4) for x, d in zip(daily, days)]
    rev, dv = row(p, TOP, n, after=OPS), row(p, DERL, n, after=OPS)
    gain = row(p, GAIN, n, after=OPS) if rows_of(p, GAIN, after=OPS) and "Total revenues and other" in text(p)[0] else [0.0] * n
    loe, pt = row(p, "Lease operating expenses", n, after=OPS), row(p, PTL, n, after=OPS)
    if (q, fy) == (4, 2013):
        cont = row(p, r"Earnings \(loss\) from continuing operations", n, after=OPS)
    else:
        cont = row(p, CONT, n, after=OPS)
    own = r"Diluted earnings \(loss\) from continuing operations per share"
    e = row(p, own, n, after=OPS) if rows_of(p, own, after=OPS) else row(p, "Diluted", n, after=r"^Net (earnings \(loss\)|loss) per share attributable to Devon")
    sh = row(p, "Diluted", n, after=r"^Weighted average common shares outstanding")
    for a, b, c in zip(cont, sh, e):              # the EPS belongs to the row it is read beside
        assert abs(a / b - c) < max(0.05, abs(c) * 0.02), (quarter, a, b, c)
    cash = row(p, "Cash and cash equivalents", 2, after=BAL)[0]
    if rows_of(p, "Short-term investments", after=BAL):
        cash += row(p, "Short-term investments", 2, after=BAL)[0]
    three = (fy, q) >= (2015, 2)                  # Devon U.S. & Canada, EnLink, consolidated
    dd = row(p, r"Total debt \(GAAP\)", 3 if three else 2)
    debt = f"total debt ${dd[-1] / 1e3:.3f}B, ${dd[1] / 1e3:.3f}B of it EnLink's" if three else f"total debt ${dd[0] / 1e3:.3f}B"
    if (fy, q) < (2016, 2):
        adj = row(p, ADJ, 1)[0]
    else:                                         # the table's last column is per share, after noncontrolling interests
        adj = row(p, CORE, 4)[-1]
    m, m0 = pt[0] / rev[0] * 100, pt[1] / rev[1] * 100
    u, u0 = loe[0] / boe[0], loe[1] / boe[1]
    if per_boe:                                   # the release's own figure for the quarter
        quote(p, per_boe[0])
        assert abs(u - per_boe[1]) < 0.025, (quarter, u, per_boe)
    eq, eq0 = e[0], e[1]
    g = pct1(eq0, eq) if eq0 > 0 else round((eq - eq0) / abs(eq0) * 100 + 0.0, 1)
    raw = {"rev_m": rev[0], "rev_prior_m": rev[1], "pretax_m": pt[0], "pretax_prior_m": pt[1], "boe_mm": boe[0], "boe_prior_mm": boe[1],
           "loe_m": loe[0], "loe_prior_m": loe[1], "deriv_m": dv[0], "deriv_prior_m": dv[1]}
    if any(gain[:2]):
        raw.update(gains_m=gain[0], gains_prior_m=gain[1])
    if daily:
        raw.update(boe_d=daily[0], boe_d_prior=daily[1], days=days[0], days_prior=days[1])
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "release": f"{m_[1][:3]} {m_[2]}", "release_time": when, "source": sid,
         "raw": raw, "rows": LAST_ROW[k0:],
         "sales_b": round(rev[0] / 1000, 3), "sales_pct": pct1(rev[1], rev[0]), "boe_pct": pct1(boe[1], boe[0]), "loe_boe": round(u, 2),
         "loe_pct": pct1(u0, u), "pretax_margin": round(m + 0.0, 2), "pretax_margin_prior": round(m0 + 0.0, 2),
         "margin_bp": round((m - m0) * 100 + 0.0, 1), "eps_q": eq, "eps_q_prior": eq0, "eps_pct": g, "diluted_shares_m": sh[0],
         "shares_label": "diluted shares", "cash_b": round(cash / 1000, 3), "debt_note": debt,
         "rev_note": f"revenues ${rev[0]:,.0f}M vs ${rev[1]:,.0f}M a year earlier, with oil and gas derivatives of {mil(dv[0])} vs {mil(dv[1])} in them"
                     + (f" and gains and losses on asset sales of {mil(gain[0])} vs {mil(gain[1])}" if any(gain[:2]) else ""),
         "boe_note": f"production {boe[0]:.1f} MMBoe vs {boe[1]:.1f}" + (f" ({daily[0]:g} vs {daily[1]:g} MBoe a day)" if daily else ""),
         "loe_note": f"lease operating expenses ${loe[0]:,.0f}M, ${u:.2f} a Boe vs ${u0:.2f}",
         "eps_note": f"GAAP diluted EPS from continuing operations {usd(eq)} vs {usd(eq0)}", "next_print": NEXT[q],
         "adj_note": f"the company's figure without the items it says analysts exclude, {usd(adj)} per diluted share for the quarter"}
    if fya:
        assert q == 4
        tx = row(p, r"Income tax expense( \(benefit\))?", 4, after=OPS)
        mino = row(p, r"Net earnings( \(loss\))? attributable to noncontrolling interests", 4, after=OPS) if fy > 2013 else [0.0] * 4
        assert all(abs(a - b - c - k) < 1.5 for a, b, c, k in zip(pt, cont, tx, mino)), (quarter, tx)
        cf, cx = row(p, OCF, 4, after=CFS), row(p, r"Capital expenditures", 4, after=CFS)
        d["rows"] = LAST_ROW[k0:]
        fl = (loe[2] / boe[2], loe[3] / boe[3])
        a = {"fy": fy, "fy_label": y2, "eps": e[2], "revenue_usd_b": round(rev[2] / 1000, 6), "diluted_shares_m": sh[2],
             "margin": round(pt[2] / rev[2] * 100, 2), "margin_note": f"{y2} pre-tax {'loss' if pt[2] < 0 else 'earnings'} from continuing "
             f"operations {mil(pt[2])} / revenues ${rev[2]:,.0f}M ({quarter} release)",
             "tax_rate": round(tx[2] / pt[2], 4), "tax_note": f"{y2} income tax {mil(tx[2])} / pre-tax {mil(pt[2])} ({quarter} release)",
             "sales_growth": pct1(rev[3], rev[2]), "boe": round(boe[2], 1), "boe_pct": pct1(boe[3], boe[2]), "loe": round(fl[0], 2), "loe_pct": pct1(fl[1], fl[0]),
             "cash_b": d["cash_b"], "fcf_b": round((cf[2] + cx[2]) / 1000, 3),
             "fcf_note": f"operating cash flow ${cf[2]:,.0f}M less capital expenditures ${-cx[2]:,.0f}M ({quarter} release)", "note": fya["note"]}
        assert fya["eps"] == e[2] and fya["net"] == cont[2], (quarter, e[2], cont[2])
        if e[2] > 0:                              # the AAPL FY2002 test and its AVGO mirror on the release's own listed after-tax items
            without = cont[2] - fya["items"]
            assert 0.5 < cont[2] / without < 2, (quarter, cont[2], without)
        else:
            a["eps_excluded"] = fya["excl"]
        for s in fya["quotes"]:
            quote(p, s)
        d["fy_actual"] = a
    PR.append(d)
    return p, d


OUT = "; its own days leave the P/E window"
CORE_RULE = "so no figure excludes only the one-offs (the PEP core-earnings rule)" + OUT
EXCL13_P = ("a loss: $(0.06) a diluted share from continuing operations after asset impairments of $1,976M; the release gives no full-year figure without its "
            "listed items, and the quarter's list also removes derivatives and other financial instruments, " + CORE_RULE)
EXCL13 = ("a loss: $(0.06) a diluted share from continuing operations after asset impairments of $1,976M ($1,353M after tax); the FY2013 10-K's adjusted $4.26 also "
          "removes derivatives and other financial instruments, removed in 2012 and 2011 as well, " + CORE_RULE)
EXCL15 = ("a loss: $(35.55) a diluted share from continuing operations after asset impairments of $20,820M ($13,923M after tax); the Q4 2015 release's core $2.52 a "
          "diluted share also removes fair value changes in financial instruments and foreign currency, removed in earlier years as well, " + CORE_RULE)
EXCL16_P = ("a loss: $(6.52) a diluted share from continuing operations after asset impairments of $4,975M, with gains on asset sales of $1,893M in revenues; the release "
            "gives no full-year figure without its listed items, and the quarter's list also removes fair value changes in financial instruments and foreign currency, "
            + CORE_RULE)
EXCL16 = ("a loss: $(6.52) a diluted share from continuing operations after asset impairments ($3,599M after tax), with gains on asset sales in revenues; the FY2016 10-K's "
          "core figure, without these items and the fair value changes in financial instruments and foreign currency, is a loss too, $(0.08); its own days leave the P/E "
          "window")
P413, _ = prt("0001193125-14-058126", 4, 2013, None, {"eps": -0.06, "net": -20, "excl": EXCL13_P, "note": "a loss, excluded", "quotes": [
    "Asset impairments | 16 | 896 | 1,976 | 2,024", "Derivatives and other financial instruments | 105 | 67"]})
P114, _ = prt("0001193125-14-186441", 1, 2014)
P214, _ = prt("0001193125-14-297099", 2, 2014)
P314, _ = prt("0001193125-14-396282", 3, 2014)
P414, _ = prt("0000950123-15-003326", 4, 2014, ("of $9.29 per Boe in the fourth quarter", 9.29), {"eps": 3.91, "net": 1607, "items": 1607 - 2017, "note":
    "GAAP diluted EPS from continuing operations $3.91; the after-tax items the release lists for the year (impairments of $1,948M, fair value changes, asset sale gains, "
    "restructuring, debt retirement) net to $(410)M beside $1,607M of earnings, so the AAPL FY2002 test and its mirror are not met, read as for FY2010 on all the listed "
    "items; without the $1,231M of fair value changes among them the other items would net to $1,641M of charges, just over the year's earnings", "quotes": [
        "Asset impairments | 1,953 | 1,948 Fair value changes in financial instruments and foreign currency | (1,945) | (1,231) Gain on asset sales and related repatriation | "
        "(955) | (421) Investment in EnLink deferred income tax | — | 48 Restructuring costs | 46 | 35 Early retirement of debt | 48 | 31 Core earnings attributable to "
        "Devon (Non-GAAP) | 2,017"]})
assert -1948 + 1231 + 421 - 48 - 35 - 31 == 1607 - 2017
P115, _ = prt("0001193125-15-172197", 1, 2015, ("to $8.97 per Boe", 8.97))
P215, _ = prt("0001193125-15-276630", 2, 2015)
P315, _ = prt("0001193125-15-364346", 3, 2015, ("to $8.14 per Boe", 8.14))
P415, _ = prt("0001193125-16-465383", 4, 2015, ("$7.66 per Boe in the fourth quarter", 7.66), {"eps": -35.55, "net": -14454, "excl": EXCL15, "note": "a loss, excluded",
    "quotes": ["Asset impairments | 20,820 | 13,923", "Core diluted earnings per share attributable to Devon (non-GAAP) | 2.52",
               "Fair value changes in financial instruments and foreign currency | 1,967 | 1,346"]})
P116, _ = prt("0001193125-16-575083", 1, 2016)
P216, _ = prt("0001193125-16-668378", 2, 2016)
P316, _ = prt("0001193125-16-755373", 3, 2016)
P416, _ = prt("0001193125-17-043410", 4, 2016, None, {"eps": -6.52, "net": -3302, "excl": EXCL16_P, "note": "a loss, excluded", "quotes": [
    "Asset impairments | 124 | 5,341 | 4,975 | 20,820", "Asset dispositions and other | 542 | — | 1,893 | —",
    "Fair value changes in financial instruments and foreign currency | 69 | 62 | 59 | 0.11"]})
P117, _ = prt("0001193125-17-153973", 1, 2017, ("$7.62 per Boe", 7.62))
P217, _ = prt("0001193125-17-244271", 2, 2017)
P317, _ = prt("0001193125-17-327164", 3, 2017)
Q = {p["quarter"]: p for p in f["prints"] + PR}
f["prints"] += PR

# ── history vintages: the FY2013-FY2016 10-Ks, the ten fiscal years to the latest one, each year from the latest filing that reports it ──
L2 = ("Devon Energy Corporation (“Devon”) is a leading independent energy company engaged primarily in the exploration, development and production of oil, natural gas "
      "and NGLs.")
L3 = "Devon is a leading independent energy company engaged primarily in the exploration, development and production of oil, natural gas and NGLs."
R2 = ("Our financial results are highly dependent on the general supply and demand for oil, gas and NGLs, which impact the prices we ultimately realize on our "
      "sales of these commodities.")
R3 = R2.replace("Our financial results are", "Our financial results and the value of our properties are")
R4 = R2.replace("Our financial results are", "Our financial condition, results of operations and the value of our properties are")
CYC = ("Oil and gas prices have historically been cyclical and, for any particular 12-month period, can be either higher or lower than our long-term price "
       "forecast")
T1 = "Therefore, demand for our products could be reduced by imposition of caps and penalties on our customers."
T3 = ("Severe limitations on greenhouse gas emissions could also adversely affect demand for oil and natural gas, which could have a material adverse effect our "
      "profitability, financial condition and liquidity.")
T4 = ("Limitations on greenhouse gas emissions could also adversely affect demand for oil and gas, which could have a material adverse effect on our profitability, "
      "financial condition and liquidity.")
MARKS = ("the releases' list of items 'typically excluded by securities analysts' carries changes in the fair value of derivatives and other financial "
         "instruments in every period, so a figure without the list does not exclude only one-offs and GAAP stands (the PEP core-earnings rule)")
prev = f["history_vintages"][-1]
assert MARKS in prev["normalization"]
D_ = r"[–-]"


def vintage(acc, fy, lead, risk, climate):
    global prev
    p, k, y2, y, y0 = path(acc, "10-K__*.rows.txt"), f"FY{fy}", f"FY{fy % 100:02d}", str(fy), str(fy - 1)
    sid, q4 = src(acc, f"{NAME} {k} 10-K", f"history vintage {k} ({fy - 4}-{fy}); the 'why' and the kind"), Q[f"Q4 {fy}"]
    a, yrs = q4["fy_actual"], [str(fy - i) for i in range(5)]
    SEL, ST = r"^Item 6\. ?\|? ?Selected Financial Data *$", rf"^{TOP} \|"
    rev = dict(zip(yrs, row(p, r"(Operating revenues|Total revenues and other \(1\))", 5, after=SEL)))
    eps = dict(zip(yrs, row(p, rf"Earnings \(loss\)( per share)? from continuing operations( per share attributable to Devon)? {D_} Diluted( \(1\))?", 5, after=SEL)))
    sh = dict(zip(yrs, row(p, rf"Weighted average common shares outstanding {D_} Diluted", 5, after=SEL)))
    o = {}
    for name, new, was in (("eps_normalized", eps, "eps_sources"), ("revenue_usd_b", {t: round(x / 1e3, 6) for t, x in rev.items()}, "revenue_sources"),
                           ("diluted_shares_m", sh, "shares_sources")):
        o[name], o[was] = {}, {}
        for t in [str(t) for t in range(fy - 9, fy + 1)]:
            if t in new:
                o[name][t], o[was][t] = new[t], sid
            elif t in prev[name]:
                o[name][t], o[was][t] = prev[name][t], prev[was][t]
    ex = {t: x for t, x in prev["eps_excluded"].items() if int(t) >= fy - 9}
    ex.update({t: x for t, x in (("2013", EXCL13), ("2015", EXCL15), ("2016", EXCL16)) if int(t) <= fy})
    for t, was in (("2009", -6.20), ("2012", -0.47), ("2013", -0.06), ("2015", -35.55), ("2016", -6.52)):
        if t in eps:
            assert o["eps_normalized"].pop(t) == was, (fy, t)
            o["eps_sources"].pop(t)
    assert set(o["eps_normalized"]) | set(ex) == {str(t) for t in range(fy - 9, fy + 1)}, (fy, o["eps_normalized"])
    assert (eps[y], rev[y], sh[y]) == (a["eps"], round(a["revenue_usd_b"] * 1e3, 3), a["diluted_shares_m"]), (fy, eps[y], sh[y])
    assert len(o["eps_normalized"]) >= 2, (fy, "usable years")
    pt, tx = row(p, PTL, 3, after=ST), row(p, r"Total income tax expense \(benefit\)", 3, after=ST)
    cf, cx = row(p, OCF, 3, after=ST)[0], -row(p, "Capital expenditures", 3, after=ST)[0]
    ca = row(p, "Cash and cash equivalents", 2, after=ST)[0]
    lb = row(p, "Total", 3, after=r"^LOE per Boe:")
    s1, s0 = ([s[0] + s[1]] + s[2:] for s in (row(p, f"{t} sales", 5) for t in (y, y0)))      # oil and bitumen together
    mk, dv = row(p, "Marketing and midstream revenues", 3, after=r"^Oil, gas and NGL derivatives \| [^|]+ \| [^|]+ \| [^|]+$" if fy == 2016 else None), row(p, DERL, 3)
    g = {"Gas": (s1[1], s0[1]), "Oil": (s1[0], s0[0]), "Marketing, midstream and derivatives": (mk[0] + dv[0], mk[1] + dv[1]), "Natural gas liquids": (s1[2], s0[2])}
    if fy == 2016:                                # the first statement with asset sale gains among the revenues
        ga = row(p, "Asset dispositions and other", 3)
        assert ga[1] == 0
        g["Asset dispositions and other"] = (ga[0], 0.0)
    assert abs(sum(v[0] for v in g.values()) - rev[y]) < 1.5 and abs(sum(v[1] for v in g.values()) - rev[y0]) < 1.5, (fy, g)
    low = text(p)[0].lower()
    absent = lambda *w: not [x for x in w if x in low]  # noqa: E731
    assert absent("cloud", "e-commerce", "amazon", "retail", "television", "streaming", "broadcast"), p
    assert abs(cf / 1e3 - cx / 1e3 - a["fcf_b"]) < 0.0011 and abs(a["loe"] - lb[0]) < 0.011, (fy, cf, cx, a["fcf_b"], lb, a["loe"])
    loss = pt[0] < 0
    order = [sid] + [s for w in ("eps_sources", "revenue_sources", "shares_sources") for s in reversed(list(o[w].values()))]
    first = fy - 9
    lost = [Q[f"Q4 {t}"]["source"] for t in ex if f"Q4 {t}" in Q]
    vv = {"company": NAME, "exchange": "NYSE", "business_line": prev["business_line"], "margin_signal_name": "Pre-tax margin change", **o, "eps_excluded": ex,
          "eps_first_excluded": {}, "published": sp(sid), "sources": list(dict.fromkeys(order)),
          "note_sources": list(dict.fromkeys(lost + [q4["source"]])), "fy_label": y2,
          "pe_window_start": None, "prev_fy_margin": round(pt[0] / rev[y] * 100, 2),
          "prev_fy_margin_note": f"{y2} {'loss' if loss else 'earnings'} from continuing operations before income taxes {mil(pt[0])} / total revenues "
                                 f"${rev[y]:,.0f}M ({k} 10-K)",
          "tax_rate": round(tx[0] / pt[0], 4), "tax_note": f"{y2} income tax {'benefit' if tx[0] < 0 else 'expense'} ${abs(tx[0]):,.0f}M / pre-tax {mil(pt[0])} ({k} 10-K)",
          "prev_fy_sales_growth": pct1(rev[y0], rev[y]), "prev_fy_boe": a["boe"], "prev_fy_boe_pct": a["boe_pct"], "prev_fy_loe": lb[0],
          "prev_fy_loe_pct": pct1(lb[1], lb[0]), "franchise_source": f"{k} 10-K; production from the Q4 {fy} release",
          "cash_b": round(ca / 1e3, 3), "fcf_b": round((cf - cx) / 1e3, 3), "fcf_label": y2,
          "fcf_note": f"operating cash flow ${cf:,.0f}M less capital expenditures ${cx:,.0f}M ({k} 10-K)",
          "groups": [[lab, round(v[0] / 1e3, 6), pct1(v[1], v[0]) if v[1] else None] for lab, v in g.items()], "groups_basis": f"{y2} revenues by product ({k} 10-K)",
          "kind": "CYCLICAL", "why": f"'{quote(p, lead)}' '{quote(p, risk)}' '{quote(p, CYC)}' (the {k} 10-K's own words; it calls the prices it sells at "
                                     "cyclical, so CYCLICAL, the CB rule)",
          "normalization": "GAAP diluted EPS from continuing operations before the cumulative effect of accounting changes, each year from the latest filing that "
          f"reports it; {MARKS}; {fy - 4}-{fy} from the {k} 10-K (Egypt, West Africa and the other international operations discontinued)"
          f", {first}-{fy - 5} from the earlier ones; each kept year from 2010 was tested for one-offs on its own Q4 release",
          "cloud_words": f"the {k} 10-K does not contain the word 'cloud'",
          "theme_words": {"ECOMMERCE": f"the {k} 10-K contains none of the words 'retail', 'e-commerce' and 'Amazon'",
                          "STREAMING": "nor 'television', 'broadcast' or 'streaming'"},
          "transition_quote": quote(p, climate)}
    f["history_vintages"].append(vv)
    prev = vv
    return p, sid


K13, S13 = vintage("0001193125-14-076267", 2013, L2, R2, T1)
K14, S14 = vintage("0001193125-15-056497", 2014, L2, R2, T1)
K15, S15 = vintage("0001193125-16-466687", 2015, L3, R3, T3)
K16, S16 = vintage("0001564590-17-001607", 2016, L3, R4, T4)
quote(K13, "Total asset impairments | 1,976 | 1,353")
quote(K13, "Adjusted earnings per share (Non-GAAP) | 4.26 | 3.22 | 6.17")
quote(K13, "Derivatives and other financial instruments | 131 | (425) | (546)")
quote(K16, "Core earnings (loss) attributable to Devon (Non-GAAP) | 35 | — | (38) | (0.08)")
quote(K16, "Asset impairments | 4,996 | 3,599 | 3,176 | 6.28")

# ── the forecasts of oil, gas and NGL production (display only): Item 7.01 8-Ks to August 2014, then the releases' own guidance tables ──
UNUSED = "a volume forecast, no input of method r2 (the XOM production rule)"
assert UNUSED == f["guides"][-1]["unused"]
E8, FL = "8-K__*.rows.txt", "Devon 8-K: forward-looking estimates, "


def outlook(sid, p, doc, fy, s):
    f["guides"].append({"fy": fy, "published": sp(sid), "source": sid, "doc": doc, "display": quote(p, s), "unused": UNUSED})


F814 = {}
for acc, when_, s in (
        ("0001193125-14-058369", "February 2014", "Set forth below are our daily production and price realization estimates for the first quarter and full year 2014."),
        ("0001193125-14-186985", "updated May 2014", "Set forth below are our daily production and price realization estimates for the second quarter and full year 2014."),
        ("0001193125-14-297580", "updated August 2014", "Set forth below are our daily production and price realization estimates for the third quarter and full year 2014.")):
    s_ = src(acc, FL + when_, "forecast of production")
    F814[when_] = s_
    outlook(s_, path(acc, E8), f"8-K of {ROWS[acc][0]}, by product and area, no total", 2014, s)
GT = {(4, 2014): "QF", (1, 2015): "QF", (2, 2015): "QF", (3, 2014): "Q", (3, 2015): "Q", (4, 2015): "QF", (1, 2016): "QF", (2, 2016): "QF", (3, 2016): "Q", (4, 2016): "QF",
      (1, 2017): "QF", (2, 2017): "QF", (3, 2017): "Q"}
for d in PR:
    kind = GT.get((d["q"], d["fy"]))
    if not kind:
        continue
    acc = f["sources"][d["source"]]["url"].split("/")[-1][:-4]
    p, nq = path(acc, "EX-99.1__*.rows.txt"), d["q"] % 4 + 1
    i0 = next(i for i, x in enumerate(text(p)[1]) if x.startswith("PRODUCTION GUIDANCE"))
    tail = text(p)[1][i0:]
    assert f"Quarter {nq}" in " ".join(tail[:2]) and ("Full Year" in " ".join(tail[:2])) == (kind == "QF"), (d["quarter"], tail[:2])
    j0 = next(j for j, x in enumerate(tail) if re.match(r"(Total Boe|Oil equivalent) \(MBoe/d\)", x))
    x = next(x for x in tail[j0:] if x.startswith("Total |"))
    x = re.sub(r"\s+", " ", x).strip()
    assert len(x.split("|")) == (5 if kind == "QF" else 3), x
    outlook(d["source"], p, f"{d['quarter']} release's guidance table, MBoe a day, low and high for the {['first', 'second', 'third', 'fourth'][nq - 1]} quarter"
            + (" and for the full year" if kind == "QF" else ""), d["fy"] + (d["q"] == 4), x)
f["guides"].sort(key=lambda g: (g["published"], g["fy"]))

# ── dividends, repurchases and the share issue, dated records ──
AOFF = "0001193125-16-471746"
SOFF = src(AOFF, "Devon 8-K: public offering of common stock (Item 1.01)", "the share issue of February 2016")
BOFF = path(AOFF, E8)
rec = lambda sid, q, note, cap: {"published": sp(sid), "source": sid, "quarterly": q, "note": note, "capital": cap}  # noqa: E731
src_of = lambda quarter: Q[quarter]["source"]  # noqa: E731
for p in (K14, K15, K16):
    assert "repurchase program" not in text(p)[0].lower(), p
C49 = "we conducted a $3.5 billion share repurchase program that we completed in the fourth quarter of 2011"
ISS = quote(BOFF, "The Offering, including the issuance and sale of the additional shares under the Option, closed on February 22, 2016.")
quote(BOFF, "69,000,000 shares of the Company’s common stock, par value $0.10 per share (“Common Stock”), at a price to the public of $18.75 per share")
quote(BOFF, "10,350,000 additional shares of Common Stock on the same terms")
R06 = quote(P415, "declared a quarterly cash dividend of $0.06 per share on the Company’s common stock for the second quarter of 2016")
f["dividends"] += [
    rec(S13, 0.22, "$0.22 a quarter: '" + quote(K13, "Devon increased the dividend rate to $0.22 per share in the second quarter of 2013.") + "'", f"dividend $0.22 a quarter; '{quote(K13, C49)}'"),
    rec(src_of("Q1 2014"), 0.24, "$0.24 a quarter: '" + quote(P114, "Also in the first quarter, the company announced a 9 percent increase to its quarterly cash dividend from "
        "$0.22 per share to $0.24 per share.") + "'", "dividend raised to $0.24 a quarter; no repurchase program is named"),
    rec(S14, 0.24, "$0.24 a quarter: '" + quote(K14, "In the second quarter of 2014, we increased our quarterly dividend to $0.24 per share.") + "'",
        "dividend $0.24 a quarter; no repurchase program is named"),
    rec(src_of("Q4 2015"), 0.06, f"$0.06 a quarter: '{R06}'", "dividend cut to $0.06 a quarter from $0.24; no repurchase program is named"),
    rec(SOFF, 0.06, f"$0.06 a quarter: '{R06}' (Q4 2015 release)", "dividend cut to $0.06 a quarter from $0.24; Devon sold 79.35 million new shares at $18.75 to the public: "
        f"'{ISS}'"),
    rec(S16, 0.06, "$0.06 a quarter: '" + quote(K16, "In response to the depressed commodity price environment, we reduced our quarterly dividend to $0.06 per share in the "
        "second quarter of 2016.") + "'", "dividend $0.06 a quarter; '" + quote(K16, "In February 2016, we issued 79 million shares of our common stock to the public, inclusive "
        "of 10 million shares sold as part of the underwriters’ option.") + "'")]
assert sp(S15) == sp(src_of("Q4 2015")) and "to $0.06 per share" in text(K15)[0]
f["dividends"].sort(key=lambda x: x["published"])

# ── asset sales, purchases and closings: text only, each from the first Devon filing read that states it ──
AGC, AEL, AFX, APR = "0001193125-14-078444", "0001193125-14-091869", "0001193125-15-396563", "0001193125-15-401501"
SGC = src(AGC, "Devon 8-K: GeoSouthern purchase completed (Item 2.01)", "a completed purchase")
SEL_ = src(AEL, "Devon 8-K: combination with Crosstex completed (Items 1.01 and 2.01)", "a completed combination")
SFX = src(AFX, "Devon 8-K: agreement to buy Felix Energy (Item 3.02)", "a pending purchase, part paid in shares")
SPR = src(APR, "Devon 8-K: Powder River Basin purchase, part paid in shares (Item 3.02)", "a pending purchase")
SQ117 = src("0001564590-17-008268", "Devon Q1 2017 10-Q", "a plan to sell assets")
deal = lambda sid, status, t: {"published": sp(sid), "source": sid, "status": status, "text": t}  # noqa: E731
BM, BA = path("0001193125-14-186985", E8), path("0001193125-14-297580", E8)
f["deals"] += [
    deal(S13, "pending", "pending, in no figure: '" + quote(K13, "we agreed to sell the majority of our Canadian conventional assets to Canadian Natural Resources Limited for "
         "approximately $2.8 billion ($3.125 billion in Canadian dollars)") + "'; the purchase of GeoSouthern's Eagle Ford assets for $6 billion and the combination of the U.S. "
         "midstream business with Crosstex's"),
    deal(SGC, "completed", "completed: '" + quote(path(AGC, E8), "On February 28, 2014, the Acquisition closed as contemplated by the Purchase Agreement.") + "' (GeoSouthern's Eagle Ford "
         "assets, about $6 billion); pending: the sale of Canadian conventional assets and the combination with Crosstex"),
    deal(SEL_, "completed", "completed: '" + quote(path(AEL, E8), "On March 7, 2014, pursuant to the terms of the Merger Agreement, Crosstex Merger Sub merged with and into "
         "Crosstex, with Crosstex surviving and becoming a wholly-owned subsidiary of EnLink Midstream LLC") + "', the midstream company Devon controls and consolidates; pending: the sale "
         "of Canadian conventional assets"),
    deal(F814["updated May 2014"], "completed", "completed: '" + quote(BM, "On April 1, 2014, we completed the sale of our Canadian conventional assets to Canadian Natural "
         "Resources Limited.") + "'"),
    deal(F814["updated August 2014"], "pending", "pending: '" + quote(BA, "on June 30, 2014, we reached an agreement to sell our U.S. non-core assets to Linn Energy and expect the "
         "transaction to close in the third quarter of 2014") + "'"),
    deal(src_of("Q3 2014"), "completed", "completed: '" + quote(P314, "On Aug. 29, Devon closed the sale of its U.S. non-core assets for $2.3 billion") + "'"),
    deal(SFX, "pending", "pending, in no figure: '" + quote(path(AFX, E8), "the Buyer agreed to acquire all of the issued and outstanding membership interests of Felix Energy "
         "Holdings, LLC, in exchange for (i) $850,000,000 in cash") + "' and 23,470,000 new shares, '" + quote(path(AFX, E8), "expected to close in January 2016") + "'"),
    deal(SPR, "pending", "pending, in no figure: assets '" + quote(path(APR, E8), "primarily located in the Powder River Basin in Wyoming, in exchange for total consideration of "
         "$600 million") + "', half in new shares, and Felix Energy for $850 million and 23,470,000 new shares"),
    deal(src_of("Q4 2015"), "completed", "completed: '" + quote(P415, "Both acquisitions are now complete, with the Powder River transaction closing on Dec. 17, 2015, and the STACK "
         "transaction closing on Jan. 7, 2016.") + "' Planned sales: 'a target of $2 billion to $3 billion in divestiture proceeds in 2016'"),
    deal(src_of("Q1 2016"), "pending", "pending: '" + quote(P116, "announcing the sale of its non-core Mississippian assets in northern Oklahoma for $200 million, which is expected to "
         "close in the second quarter") + "', of planned sales of $2 billion to $3 billion"),
    deal(src_of("Q2 2016"), "pending", "agreed or closed sales of $3.2 billion; pending: '" + quote(P216, "Subsequent to quarter end, the Company announced an agreement to sell its 50 percent "
         "interest in the Access Pipeline for CAD $1.4 billion, or USD $1.1 billion.") + "'"),
    deal(src_of("Q3 2016"), "completed", "completed: '" + quote(P316, "During the quarter, the company closed on the sale of non-core assets in the Midland Basin, East Texas and Granite "
         "Wash for $1.8 billion.") + "' (the gain is in the quarter's revenues) and, on 2016-10-06, its half of the Access Pipeline for $1.1 billion"),
    deal(src_of("Q4 2016"), "completed", "completed: '" + quote(P416, "This accretive transaction officially completed Devon’s $3.2 billion non-core asset divestiture program.")
         + "' (the Access Pipeline sale of 2016-10-06)"),
    deal(SQ117, "planned", "a plan, in no figure: '" + quote(path("0001564590-17-008268", "10-Q__*.rows.txt"), "In May 2017, we announced our intent to divest approximately $1 billion of "
         "upstream assets.") + "'"),
    deal(src_of("Q2 2017"), "pending", "pending: '" + quote(P217, "announcing the sale of its non-core Lavaca County assets in the Eagle Ford for $205 million, which is expected to close by "
         "the end of 2017") + "', of planned sales of $1 billion"),
    deal(src_of("Q3 2017"), "completed", "completed: Lavaca County at the end of the quarter; '" + quote(P317, "In the third quarter, the divestiture program progressed with an additional "
         "$80 million of asset sales, increasing overall proceeds to $420 million to date.") + "'")]
quote(P415, "with a target of $2 billion to $3 billion in divestiture proceeds in 2016")
quote(path(AFX, E8), "23,470,000 shares of the Company’s common stock")
quote(path(APR, E8), "$300,000,000 in cash")
quote(P316, "on Oct. 6, 2016, the company closed on the sale of its 50 percent interest in the Access Pipeline for USD $1.1 billion")
quote(P317, "Due to the closing of the Lavaca County assets at the end of the quarter")
f["deals"].sort(key=lambda x: x["published"])

# ── the price series against the 10-Ks' own NYSE tables ──
ENDS = {"March 31": (1, 3), "June 30": (4, 6), "September 30": (7, 9), "December 31": (10, 12)}


def price_check(p, ys):
    worst = 0
    for y in ys:
        for e, (a, b) in ENDS.items():
            hi, lo = row(p, f"(Quarter Ended )?{e}, {y}", 3)[:2]
            ds = [d for d in TDAYS if d[:4] == str(y) and a <= int(d[5:7]) <= b]
            worst = max(worst, abs(max(PX[d][0] for d in ds) / hi - 1), abs(min(PX[d][1] for d in ds) / lo - 1))
    return round(worst * 100, 2)


f["price_check_pct"]["FY2014 10-K, 2013-2014"] = price_check(K14, (2013, 2014))
f["price_check_pct"]["FY2016 10-K, 2015-2016"] = price_check(K16, (2015, 2016))
print("largest gap between Yahoo's quarterly highs and lows and the 10-Ks', %:", f["price_check_pct"])

f["sources"] = dict(sorted(f["sources"].items(), key=lambda x: int(x[0][2:])))
assert dump(cut_back(f)) == dump(old), "an earlier fact changed"
js = dump(f)
json.dump(CHECK, open(os.path.join(SP, "checklist_dvn_2014.json"), "w"), ensure_ascii=False, indent=1)
if A.check:
    same = open(A.out, encoding="utf-8").read() == js
    print("identical" if same else "DIFFERS")
    sys.exit(0 if same else 1)
with open(A.out, "w", encoding="utf-8") as fh:
    fh.write(js)
for p in PR:
    print(p["quarter"], p["published"], p["release"], p["sales_b"], p["sales_pct"], "boe", p["boe_pct"], "loe", p["loe_boe"], p["loe_pct"], "m", p["pretax_margin"],
          p["margin_bp"], "eps", p["eps_q"], p["eps_q_prior"], p["eps_pct"], p["diluted_shares_m"], p["cash_b"], p["debt_note"], p["adj_note"][60:85])
for v in f["history_vintages"][7:]:
    print(v["published"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["groups"], v["prev_fy_margin"], v["tax_rate"], v["fcf_b"], v["prev_fy_boe"],
          v["prev_fy_loe"], v["prev_fy_loe_pct"], list(v["eps_excluded"]), v["sources"], v["note_sources"])
for x in f["dividends"][-6:] + f["deals"][-16:] + f["guides"][-16:]:
    print(x["published"], x["source"], x.get("quarterly", ""), x.get("fy", ""), (x.get("text") or x.get("display") or "")[:90])
