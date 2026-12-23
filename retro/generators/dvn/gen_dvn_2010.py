#!/usr/bin/env python3
"""Extend retro/facts/DVN.json with 2010-2013 (filings that count from 2010-01-01 to 2013-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_dvn.py: each raw figure is read from its own row by label (the row text is kept in the fact), every rate,
margin and change is computed, every quotation is asserted present in its own filing word for word, and a verbatim checklist is written. No
filing after 2013-12-31 is cited. The downloads (keep them outside the repository):

    python3 retro/tools/edgar.py index 1090012 <dir>
    python3 retro/tools/edgar.py fetch 1090012 <dir> --from 2010-01-01 --to 2014-01-10 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A

    python3 -I retro/generators/dvn/gen_dvn_2010.py --filings <dir> [--facts-in <2008-2009 sheet>] [--out retro/facts/DVN.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_dvn_2010.json

--facts-in is the 2008-2009 sheet gen_dvn.py writes; without it the sheet on disk is cut back to its facts of 2008-2009. Either way its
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
_ap.add_argument("--out", default=os.path.join(REPO, "retro", "facts", "DVN.json"))
_ap.add_argument("--check", action="store_true", help="compare with the sheet on disk, write nothing")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT, OLD_END = "2010-01-01", "2013-12-31", "2009-12-31"
OLD_SHA = "f4ed7883488d9e4811d0ead4ec9ad156c4c39a5f9ab5fa6e684f315bff664ac7"
CIK = 1090012
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("DVN")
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
    f["price_check_pct"] = {k: v for k, v in f["price_check_pct"].items() if k[:6] in ("FY2004", "FY2006", "FY2008")}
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
OPS, BAL = r"^CONSOLIDATED STATEMENTS OF OPERATIONS", r"^CONSOLIDATED BALANCE SHEETS"
PTL = r"(Earnings \(loss\)|Earnings|\(Loss\) earnings) from continuing operations before income tax(es| expense)"
CONT = r"(Earnings \(loss\)|Earnings|\(Loss\) earnings) from continuing operations"
EPSL = r"(Earnings \(loss\)|\(Loss\) earnings) from continuing operations per share"
DERL = r"(Net gain( \(loss\))? on oil and gas derivative financial instruments|Oil,? (and )?gas,?( and NGL)? derivatives)"
OCF = r"Net cash (provided by|from) operating activities"
EXC = re.compile(r"[Ee]xcluding (?:these |the )?adjusting items, (?:Devon|the company) earned \$[\d.,]+ (?:billion|million),? or \$(\d\.\d\d) per diluted (?:common )?share")


def prt(acc, q, fy, gap=None, fya=None):
    p, quarter, y2 = path(acc, "EX-99.1__*.rows.txt"), f"Q{q} {fy}", f"FY{fy % 100:02d}"
    n = 2 if q == 1 else 4
    i = 2 if q == 4 and fy < 2012 else 0          # the Q4 releases to 2011 print the year first, then the quarter
    j = 2 - i                                     # a Q4 release's full-year columns
    sid = src(acc, f"Devon {quarter} results (8-K exhibit 99.1)", f"{quarter}: revenues, production, lease operating expenses, pre-tax earnings, "
              "diluted EPS from continuing operations, cash and debt")
    day, when = f["sources"][sid]["published"], f["sources"][sid]["filed"]
    m_ = re.search(r"OKLAHOMA CITY ?[—–-] ?(\w+) (\d+), (\d{4})", text(p)[0])
    assert m_, (acc, "release date")
    k0 = len(LAST_ROW)
    boe = row(p, "Total Oil Equivalent", n)
    rev, dv = row(p, "Total revenues", n, after=OPS), row(p, DERL, n, after=OPS)
    loe, pt = row(p, "Lease operating expenses", n, after=OPS), row(p, PTL, n, after=OPS)
    cont = row(p, CONT, n, after=OPS)
    own = r"Diluted earnings( \(loss\))? from continuing operations per share"      # the row's own word, or the heading above it
    e = row(p, own, n, after=OPS) if rows_of(p, own, after=OPS) else row(p, EPSL, n, after=r"^Diluted net (\(loss\) )?earnings( \(loss\))? per share")
    sh = row(p, "Diluted", n, after=r"^Weighted average common shares outstanding")
    assert abs(cont[i] / sh[i] - e[i]) < 0.05, (quarter, cont[i], sh[i], e[i])      # the EPS belongs to the row it is read beside
    cash = row(p, "Cash and cash equivalents", 2, after=BAL)[0]
    if rows_of(p, "Short-term investments", after=BAL):
        cash += row(p, "Short-term investments", 2, after=BAL)[0]
    debt = row(p, r"Total debt \(GAAP\)", 2)[0]
    hit = EXC.search(text(p)[0])
    adj = hit.group(1) if hit and q != 4 else None
    if hit and q != 4:
        quote(p, hit.group(0))
    if fya and fya.get("adj"):
        quote(p, fya["adj"][0])
        adj = fya["adj"][1]
    if adj is None:                               # the reconciliation table of the later releases
        adj = f"{row(p, r'Adjusted diluted earnings per share .Non-GAAP.', 1)[0]:.2f}"
    m, m0 = pt[i] / rev[i] * 100, pt[i + 1] / rev[i + 1] * 100
    u, u0 = loe[i] / boe[i], loe[i + 1] / boe[i + 1]
    eq, eq0 = e[i], e[i + 1]
    g = pct1(eq0, eq) if eq0 > 0 else round((eq - eq0) / abs(eq0) * 100 + 0.0, 1)
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "release": f"{m_[1][:3]} {m_[2]}", "release_time": when, "source": sid,
         "raw": {"rev_m": rev[i], "rev_prior_m": rev[i + 1], "pretax_m": pt[i], "pretax_prior_m": pt[i + 1], "boe_mm": boe[i], "boe_prior_mm": boe[i + 1],
                 "loe_m": loe[i], "loe_prior_m": loe[i + 1], "deriv_m": dv[i], "deriv_prior_m": dv[i + 1]}, "rows": LAST_ROW[k0:],
         "sales_b": round(rev[i] / 1000, 3), "sales_pct": pct1(rev[i + 1], rev[i]), "boe_pct": pct1(boe[i + 1], boe[i]), "loe_boe": round(u, 2),
         "loe_pct": pct1(u0, u), "pretax_margin": round(m + 0.0, 2), "pretax_margin_prior": round(m0 + 0.0, 2),
         "margin_bp": round((m - m0) * 100 + 0.0, 1), "eps_q": eq, "eps_q_prior": eq0, "eps_pct": g, "diluted_shares_m": sh[i],
         "shares_label": "diluted shares", "cash_b": round(cash / 1000, 3), "debt_note": f"total debt ${debt / 1e3:.3f}B",
         "rev_note": f"revenues ${rev[i]:,.0f}M vs ${rev[i + 1]:,.0f}M a year earlier, with oil and gas derivatives of {mil(dv[i])} vs {mil(dv[i + 1])} in them",
         "boe_note": f"production {boe[i]:.1f} MMBoe vs {boe[i + 1]:.1f}" + (f" ('{quote(p, gap)}')" if gap else ""),
         "loe_note": f"lease operating expenses ${loe[i]:,.0f}M, ${u:.2f} a Boe vs ${u0:.2f}",
         "eps_note": f"GAAP diluted EPS from continuing operations {usd(eq)} vs {usd(eq0)}", "next_print": NEXT[q],
         "adj_note": f"the company's figure without the items it says analysts exclude, ${adj} per diluted share for the quarter, discontinued operations in"}
    if fya:
        assert q == 4
        if fy <= 2010:
            tx = row(p, r"Total income tax (\(benefit\) expense|expense \(benefit\))", 4, after=OPS)
        else:                                     # current and deferred only, no total
            tx = [a + b for a, b in zip(*(row(p, rf"{w} income tax .*", 4, after=OPS) for w in ("Current", "Deferred")))]
        assert all(abs(a - b - c) < 1.5 for a, b, c in zip(pt, cont, tx)), (quarter, tx)
        cf = row(p, OCF, 2 if fy == 2009 else 4)
        cx = row(p, r"Capital expenditures", 2 if fy == 2009 else 4)
        d["rows"] = LAST_ROW[k0:]
        fl = (loe[j] / boe[j], loe[j + 1] / boe[j + 1])
        a = {"fy": fy, "fy_label": y2, "eps": e[j], "revenue_usd_b": round(rev[j] / 1000, 6), "diluted_shares_m": sh[j],
             "margin": round(pt[j] / rev[j] * 100, 2), "margin_note": f"{y2} pre-tax {'loss' if pt[j] < 0 else 'earnings'} from continuing "
             f"operations {mil(pt[j])} / revenues ${rev[j]:,.0f}M ({quarter} release)",
             "tax_rate": round(tx[j] / pt[j], 4), "tax_note": f"{y2} income tax {mil(tx[j])} / pre-tax {mil(pt[j])} ({quarter} release)",
             "sales_growth": pct1(rev[j + 1], rev[j]), "boe": boe[j], "boe_pct": pct1(boe[j + 1], boe[j]), "loe": round(fl[0], 2), "loe_pct": pct1(fl[1], fl[0]),
             "cash_b": d["cash_b"], "fcf_b": round((cf[j if fy > 2009 else 0] + cx[j if fy > 2009 else 0]) / 1000, 3),
             "fcf_note": f"operating cash flow ${cf[j if fy > 2009 else 0]:,.0f}M less capital expenditures ${-cx[j if fy > 2009 else 0]:,.0f}M ({quarter} release)",
             "note": fya["note"]}
        assert fya["eps"] == e[j] and fya["net"] == cont[j], (quarter, e[j], cont[j])
        if e[j] > 0:                              # the AAPL FY2002 test and its AVGO mirror on the release's own listed after-tax items
            without = cont[j] - fya["items"]
            assert 0.5 < cont[j] / without < 2, (quarter, cont[j], without)
        else:
            a["eps_excluded"] = fya["excl"]
        for s in fya["quotes"]:
            quote(p, s)
        d["fy_actual"] = a
    PR.append(d)
    return p, d


GOM_Q2 = "The most significant component of this production decline was the impact of property divestitures in the Gulf of Mexico."
GOM_Q3 = "a decrease in production following the Gulf of Mexico properties that were divested in the second quarter of 2010"
GOM_Y = "a decrease in production resulting from the Gulf of Mexico properties that were divested"
EXCL09 = ("a loss: $(6.20) a diluted share from continuing operations after a $6,408M full cost write-down ($4,085M after tax); the Q4 2009 release's "
          "'$4.03 per diluted common share in 2009' without its adjusting items also removes the changes in the fair value of derivatives, listed in "
          "earlier years as well, and takes in discontinued operations, so no figure excludes only the one-offs (the PEP core-earnings rule); its own days "
          "leave the P/E window")
EXCL12 = ("a loss: $(0.47) a diluted share from continuing operations after asset impairments of $2,024M ($1,308M after tax); the Q4 2012 release's "
          "adjusted $3.26 a diluted share also removes the changes in the fair value of derivatives, removed in earlier years as well, so no figure excludes "
          "only the one-offs (the PEP core-earnings rule); its own days leave the P/E window")
P409, _ = prt("0000950123-10-013583", 4, 2009, None, {"eps": -6.20, "net": -2753, "excl": EXCL09, "note": "a loss, excluded", "adj": (
    "Excluding adjusting items, the company earned $713 million, or $1.60 per diluted common share in the fourth quarter of 2009.", "1.60"), "quotes": [
        "Excluding the reduction of carrying value of oil and gas properties and other adjusting items, Devon earned $1.8 billion or $4.03 per diluted common "
        "share in 2009.", "Reduction of the carrying value of oil and gas properties | (6,408) | — | (2,323) | (2,323) | (4,085) | —",
        "Change in fair value of oil and gas derivative instruments | (121) | — | (44) | (44) | (77) | —"]})
P110, _ = prt("0000950123-10-044155", 1, 2010)
P210, _ = prt("0000950123-10-072227", 2, 2010, GOM_Q2)
P310, _ = prt("0000950123-10-099843", 3, 2010, GOM_Q3)
P410, _ = prt("0000950123-11-014526", 4, 2010, GOM_Y, {"eps": 5.29, "net": 2333, "items": -204, "adj": (
    "Excluding these adjusting items, the company earned $683 million, or $1.57 per diluted common share.", "1.57"), "note": "GAAP diluted EPS from continuing "
    "operations $5.29; the after-tax items the release lists for continuing operations net to $(204)M beside $2,333M of earnings, far from the AAPL FY2002 test "
    "and its mirror; the gains on the international sales are in discontinued operations", "quotes": ["Totals | (183) | 452 | (431) | 21 | (204) | (535)"]})
P111, _ = prt("0000950123-11-044351", 1, 2011)
P211, _ = prt("0000950123-11-071973", 2, 2011)
P311, _ = prt("0000950123-11-094196", 3, 2011)
P411, _ = prt("0001193125-12-062523", 4, 2011, None, {"eps": 5.10, "net": 2134, "items": -744, "note": "GAAP diluted EPS from continuing operations $5.10; the "
    "one full-year item the release names is a $744M tax charge on foreign earnings assumed to be repatriated, beside $2,134M of earnings after it, far from the "
    "AAPL FY2002 test; the gain on the sale of the Brazilian assets is in discontinued operations", "quotes": [
        "This unusually high tax rate resulted from a $744 million charge related to foreign earnings assumed to be repatriated under U.S. tax law."]})
P112, _ = prt("0001193125-12-202863", 1, 2012)
P212, _ = prt("0001193125-12-327302", 2, 2012)
P312, _ = prt("0001193125-12-456101", 3, 2012)
P412, _ = prt("0001193125-13-066368", 4, 2012, None, {"eps": -0.47, "net": -185, "excl": EXCL12, "note": "a loss, excluded", "quotes": [
    "Asset impairments | 2,024 | 1,308", "Oil, gas and NGL derivatives | 177 | 112", "Adjusted diluted earnings per share (Non-GAAP) | 3.26"]})
P113, _ = prt("0001193125-13-190205", 1, 2013)
P213, _ = prt("0001193125-13-323203", 2, 2013)
P313, _ = prt("0001193125-13-429234", 3, 2013)
Q = {p["quarter"]: p for p in PR}
f["prints"] += PR

# ── history vintages: the FY2009-FY2012 10-Ks, the ten fiscal years to the latest one, each year from the latest filing that reports it ──
L1 = "Devon is one of North America’s leading independent oil and gas exploration and production companies."
L2 = "Devon Energy Corporation (“Devon”) is a leading independent energy company engaged primarily in the exploration, development and production of oil, natural gas and NGLs."
R1 = "Our financial results are highly dependent on the prices of and demand for oil, gas and NGLs."
R2 = ("Our financial results are highly dependent on the general supply and demand for oil, gas and NGLs, which impact the prices we ultimately realize on our "
      "sales of these commodities.")
CYC = ("Oil and gas prices have historically been cyclical and, for any particular 12-month period, can be either higher or lower than our long-term price "
       "forecast")
MARKS = ("the releases' list of items 'typically excluded by securities analysts' carries changes in the fair value of derivatives and other financial "
         "instruments in every period, so a figure without the list does not exclude only one-offs and GAAP stands (the PEP core-earnings rule)")
prev = f["history_vintages"][-1]


def vintage(acc, fy, lead, risk):
    global prev
    p, k, y2, y, y0 = path(acc, "10-K__*.rows.txt"), f"FY{fy}", f"FY{fy % 100:02d}", str(fy), str(fy - 1)
    sid, q4 = src(acc, f"{NAME} {k} 10-K", f"history vintage {k} ({fy - 4}-{fy}); the 'why' and the kind"), Q[f"Q4 {fy}"]
    a, yrs = q4["fy_actual"], [str(fy - i) for i in range(5)]
    SEL, ST = r"^Item 6\. ?\|? ?Selected Financial Data *$", r"^Total revenues \|"
    rev = dict(zip(yrs, row(p, "Revenues", 5, after=SEL)))
    v = row(p, CONT, 5, after=r"^Diluted net \(loss\) earnings per share:") if fy == 2009 else \
        row(p, r"Earnings \(loss\) per share from continuing ?operations [—-] Diluted", 5, after=SEL)
    eps = dict(zip(yrs, v))
    if fy >= 2011:                                # Item 6 tabulates the diluted share count
        sh, shs = dict(zip(yrs, row(p, r"Weighted average common shares ?outstanding [—-] Diluted", 5, after=SEL))), sid
    else:                                         # it does not: the latest year's count from the Q4 release, the others as they stood
        sh, shs = {y: a["diluted_shares_m"]}, q4["source"]
    o = {}
    for name, new, was, s in (("eps_normalized", eps, "eps_sources", sid), ("revenue_usd_b", {t: round(x / 1e3, 6) for t, x in rev.items()}, "revenue_sources", sid),
                              ("diluted_shares_m", sh, "shares_sources", shs)):
        o[name], o[was] = {}, {}
        for t in [str(t) for t in range(max(2003, fy - 9), fy + 1)]:
            if t in new:
                o[name][t], o[was][t] = new[t], s
            elif t in prev[name]:
                o[name][t], o[was][t] = prev[name][t], prev[was][t]
    ex = {}
    for t, was in (("2008", -6.86), ("2009", -6.20), ("2012", -0.47)):
        if t in eps:
            assert o["eps_normalized"].pop(t) == was, (fy, t)
            o["eps_sources"].pop(t)
        if int(t) <= fy:
            ex[t] = {"2008": "a loss: $(6.86) a diluted share from continuing operations, the international operations discontinued ($(6.95) as first reported), "
                     "after a full cost write-down of $9.9 billion ($6.7 billion after tax); the Q4 2008 release's '$9.91 per diluted common share in 2008' also "
                     "removes the changes in the fair value of derivatives and takes in discontinued operations, so no figure excludes only the one-offs (the PEP "
                     "core-earnings rule); its own days leave the P/E window", "2009": EXCL09, "2012": EXCL12}[t]
    assert set(o["eps_normalized"]) | set(ex) == {str(t) for t in range(max(2003, fy - 9), fy + 1)}, (fy, o["eps_normalized"])
    assert (eps[y], rev[y]) == (a["eps"], round(a["revenue_usd_b"] * 1e3, 3)) and abs(sh[y] - a["diluted_shares_m"]) <= 1, (fy, eps[y], sh[y], a["diluted_shares_m"])
    pt = row(p, PTL, 3, after=ST)
    tx = row(p, r"Total income tax expense( \(benefit\))?", 3, after=ST)
    cf, cx = row(p, OCF, 5 if fy == 2009 else 3)[0], -row(p, "Capital expenditures", 3)[0]
    ca = row(p, "Cash and cash equivalents", 2)[0]
    lb = row(p, "Total", 3, after=r"^(Lease operating expenses|LOE) per Boe:")
    s1, s0 = (row(p, f"{t} sales", 5 if fy == 2012 else 4) for t in (y, y0))
    if fy == 2012:                                # the first table to split oil from bitumen: added back together
        s1, s0 = ([s[0] + s[1]] + s[2:] for s in (s1, s0))
    mk, dv = row(p, "Marketing and midstream revenues", 3), row(p, DERL, 3, after=r"^Oil, gas and NGL sales \|" if fy == 2009 else None)
    if fy > 2009:
        assert dv[0] == row(p, DERL, 3, after=r"^Oil, gas and NGL sales \| [\d,]+ \| [\d,]+ \| [\d,]+$")[0]
    g = {"Gas": (s1[1], s0[1]), "Oil": (s1[0], s0[0]), "Marketing, midstream and derivatives": (mk[0] + dv[0], mk[1] + dv[1]), "Natural gas liquids": (s1[2], s0[2])}
    assert abs(sum(v[0] for v in g.values()) - rev[y]) < 1.5 and abs(sum(v[1] for v in g.values()) - rev[y0]) < 1.5, (fy, g)
    cloud = None
    if fy >= 2011:
        assert "cloud" not in text(p)[0].lower(), p
        cloud = f"the {k} 10-K does not contain the word 'cloud'"
    assert (cf, cx) == (round(a["fcf_b"] * 1e3 + cx, 0), cx) and a["loe"] == lb[0] or abs(a["loe"] - lb[0]) < 0.011, (fy, cf, cx, a["fcf_b"], lb, a["loe"])
    first = max(2003, fy - 9)
    fx = {t: x for t, x in prev["eps_first_excluded"].items() if int(t) >= fy - 9}
    loss = pt[0] < 0
    order = [sid] + [s for w in ("eps_sources", "revenue_sources", "shares_sources") for s in reversed(list(o[w].values()))]
    vv = {"company": NAME, "exchange": "NYSE", "business_line": prev["business_line"], "margin_signal_name": "Pre-tax margin change", **o, "eps_excluded": ex,
          "eps_first_excluded": fx, "published": sp(sid), "sources": list(dict.fromkeys(order)),
          "note_sources": list(dict.fromkeys((["DV6", "DV3", "DV2"] if fx else []) + ["DV23", Q["Q4 2009"]["source"]] + [q4["source"]])), "fy_label": y2,
          "pe_window_start": "2003-01-01" if fx else None, "prev_fy_margin": round(pt[0] / rev[y] * 100, 2),
          "prev_fy_margin_note": f"{y2} {'loss' if loss else 'earnings'} from continuing operations before income taxes {mil(pt[0])} / total revenues "
                                 f"${rev[y]:,.0f}M ({k} 10-K)",
          "tax_rate": round(tx[0] / pt[0], 4), "tax_note": f"{y2} income tax {'benefit' if loss else 'expense'} ${abs(tx[0]):,.0f}M / pre-tax {mil(pt[0])} ({k} 10-K)",
          "prev_fy_sales_growth": pct1(rev[y0], rev[y]), "prev_fy_boe": a["boe"], "prev_fy_boe_pct": a["boe_pct"], "prev_fy_loe": lb[0],
          "prev_fy_loe_pct": pct1(lb[1], lb[0]), "franchise_source": f"{k} 10-K; production from the Q4 {fy} release",
          "cash_b": round(ca / 1e3, 3), "fcf_b": round((cf - cx) / 1e3, 3), "fcf_label": y2,
          "fcf_note": f"operating cash flow ${cf:,.0f}M less capital expenditures ${cx:,.0f}M ({k} 10-K)",
          "groups": [[lab, round(v[0] / 1e3, 6), pct1(v[1], v[0])] for lab, v in g.items()], "groups_basis": f"{y2} revenues by product ({k} 10-K)",
          "kind": "CYCLICAL", "why": f"'{quote(p, lead)}' '{quote(p, risk)}' '{quote(p, CYC)}' (the {k} 10-K's own words; it calls the prices it sells at "
                                     "cyclical, so CYCLICAL, the CB rule)",
          "normalization": "GAAP diluted EPS from continuing operations before the cumulative effect of accounting changes, each year from the latest filing that "
          f"reports it; {MARKS}; {fy - 4}-{fy} from the {k} 10-K (Egypt, West Africa and the other international operations discontinued)"
          + (f", {first}-{fy - 5} from the earlier ones" if fy - 5 >= first else "") + "; each kept year from 2010 was tested for one-offs on its own Q4 release"
          * (fy >= 2010)}
    if cloud:
        vv["cloud_words"] = cloud
    f["history_vintages"].append(vv)
    prev = vv
    return p, sid


K09, S09 = vintage("0000950123-10-017093", 2009, L1, R1)
K10, S10 = vintage("0000950123-11-018537", 2010, L1, R2)
K11, S11 = vintage("0001193125-12-077085", 2011, L2, R2)
K12, S12 = vintage("0001193125-13-068817", 2012, L2, R2)

# ── the forecasts of oil, gas and NGL production (display only) ──
UNUSED = "a volume forecast, no input of method r2 (the XOM production rule)"
assert UNUSED == f["guides"][-1]["unused"]
E8, FL = "8-K__*.rows.txt", "Devon 8-K: forward-looking estimates, "


def outlook(sid, p, doc, fy, s):
    f["guides"].append({"fy": fy, "published": sp(sid), "source": sid, "doc": doc, "display": quote(p, s), "unused": UNUSED})


outlook(S09, K09, "FY2009 10-K", 2010, "We estimate that our combined oil, gas and NGL production will total approximately 231 to 235 MMBoe.")
F812 = {}
for acc, when_, fy, s in (
        ("0000950123-10-072253", "updated August 2010", 2010, "We estimate that our combined oil, gas and NGL production will total approximately 223 to 224 MMBoe."),
        ("0000950123-11-014578", "February 2011", 2011, "We estimate that our combined oil, gas and NGL production will total approximately 236 to 240 MMBoe."),
        ("0000950123-11-072052", "updated August 2011", 2011, "We estimate that our combined oil, gas and NGL production will total approximately 238 to 240 MMBoe."),
        ("0001193125-12-062803", "February 2012", 2012, "We estimate that our combined oil, gas and NGL production will total 253 to 257 MMBoe (690 to 700 MBoepd)."),
        ("0001193125-12-327804", "updated August 2012", 2012, "We estimate that our combined oil, gas and NGL production will total 253 to 257 MMBoe (690 to 700 MBoepd)."),
        ("0001193125-12-456593", "fourth quarter of 2012", 2012, "We estimate that our combined fourth quarter 2012 oil, gas and NGL production will total 670 to 680 MBoepd."),
        ("0001193125-13-066632", "February 2013", 2013, "Set forth below are our daily production and price realization estimates for the first quarter and full year 2013.")):
    s_ = src(acc, FL + when_, "forecast of production" + ("; dividend rate" if when_ == "February 2012" else ""))
    F812[when_] = s_
    outlook(s_, path(acc, E8), f"8-K of {ROWS[acc][0]}", fy, s)
f["guides"].sort(key=lambda g: (g["published"], g["fy"]))
E13 = path("0001193125-13-066632", E8)
assert not re.search(r"^Total.*\| 6\d\d", "\n".join(text(E13)[1][:60]), re.M)        # the 2013 estimates give no total

# ── dividends and repurchases, dated records ──
A510 = "0000950123-10-044155"
Q111, Q113 = "0000950123-11-044695", "0001193125-13-192272"
S510 = src(A510, "Devon 8-K: share repurchase authorization (Item 8.01)", "repurchase program of May 2010")
SQ111 = src(Q111, "Devon Q1 2011 10-Q", "dividend rate, repurchase program")
SQ113 = src(Q113, "Devon Q1 2013 10-Q", "dividend rate")
B510, T111, T113 = path(A510, E8), path(Q111, "10-Q__*.rows.txt"), path(Q113, "10-Q__*.rows.txt")
E212 = path("0001193125-12-062803", E8)
R16 = "With the current $0.16 per share quarterly dividend rate"
rec = lambda sid, q, note, cap: {"published": sp(sid), "source": sid, "quarterly": q, "note": note, "capital": cap}  # noqa: E731
assert "repurchase program" not in text(T113)[0].lower()
C49 = "we conducted a $3.5 billion share repurchase program that we completed in the fourth quarter of 2011"
f["dividends"] += [
    rec(S09, 0.16, f"$0.16 a quarter: '{quote(K09, R16)}'", f"dividend $0.16 a quarter; of the two repurchase programs, '{quote(K09, 'Both programs expired on December 31, 2009.')}'"),
    rec(S510, 0.16, f"$0.16 a quarter: '{R16}' (FY2009 10-K)", "dividend $0.16 a quarter; '" + quote(B510, "On May 4, 2010, Devon’s Board of Directors authorized the "
        "repurchase of up to $3.5 billion of the Company’s common stock.") + "'"),
    rec(S10, 0.16, f"$0.16 a quarter: '{quote(K10, R16)}'", "dividend $0.16 a quarter; the $3.5 billion repurchase program: '" + quote(K10, "As of December 31, 2010, we had "
        "repurchased 18.3 million common shares for $1.2 billion, or $65.58 per share under this program.") + "'"),
    rec(SQ111, 0.17, "$0.17 a quarter: '" + quote(T111, "In March 2011, we announced an increase of our quarterly cash dividend to $0.17 per share that will begin in the "
        "second quarter of 2011.") + "'", "dividend raised to $0.17 a quarter; the $3.5 billion repurchase program: '" + quote(T111, "Through April 25, 2011, we had "
        "repurchased 28.3 million shares for $2.1 billion, or $72.98 per share.") + "'"),
    rec(F812["February 2012"], 0.20, "$0.20 a quarter: '" + quote(E212, "Quarterly per share dividend rate | 0.20") + "'", "dividend raised to $0.20 a quarter; the $3.5 "
        "billion repurchase program was completed on November 16, 2011 (Q4 2011 release)"),
    rec(S12, 0.20, "$0.20 a quarter: '" + quote(K12, "further increased the dividend rate to $0.20 per share in the first quarter of 2012.") + "'",
        f"dividend $0.20 a quarter; '{quote(K12, C49)}'"),
    rec(SQ113, 0.22, "$0.22 a quarter: '" + quote(T113, "In the first quarter of 2013, we announced a 10% increase for our quarterly dividend to $0.22 per share beginning in "
        "the second quarter of 2013.") + "'", "dividend raised to $0.22 a quarter; no repurchase program is named")]
quote(P411, "On November 16, 2011, the company completed its $3.5 billion share repurchase program announced in May of 2010.")

# ── asset sales, joint ventures and pending deals: text only, each from the first Devon filing read that states it ──
A610, AMLP, ACX, AGS = "0000950123-10-057808", "0001193125-13-249565", "0001193125-13-405678", "0001193125-13-451341"
QT112, QT212 = "0001193125-12-204049", "0001193125-12-329113"
S610 = src(A610, "Devon 8-K: sale of the Gulf of Mexico shelf assets completed (Item 2.01)", "a completed sale")
SJ1 = src(QT112, "Devon Q1 2012 10-Q", "the joint venture with Sinopec")
SJ2 = src(QT212, "Devon Q2 2012 10-Q", "the joint venture with Sumitomo, pending")
SM = src(AMLP, "Devon 8-K: plan for a midstream master limited partnership (exhibit 99.1)", "a plan")
SCX = src(ACX, "Devon 8-K: agreements to combine midstream assets with Crosstex (Item 1.01)", "a pending combination")
SGS = src(AGS, "Devon 8-K: agreement to buy GeoSouthern's Eagle Ford assets (Item 1.01, exhibit 99.1)", "a pending purchase")
B610, EM, BGS = path(A610, E8), path(AMLP, "EX-99.1__*.rows.txt"), path(AGS, "EX-99.1__*.rows.txt")
BCX, BGI = path(ACX, E8), path(AGS, E8)
CXQ = quote(BCX, "On October 21, 2013, Devon Energy Corporation, a Delaware corporation (the “Company”) entered into an Agreement and Plan of Merger (the “Merger Agreement”)")
src_of = lambda quarter: Q[quarter]["source"]  # noqa: E731
deal = lambda sid, status, t: {"published": sp(sid), "source": sid, "status": status, "text": t}  # noqa: E731
f["deals"] = [
    deal(src_of("Q4 2009"), "planned", "planned sales, in no figure until they close: '" + quote(P409, "We expect to receive after-tax proceeds of $4.5 billion to $7.5 "
         "billion as we divest our offshore and international properties this year.") + "' (the international ones already in discontinued operations)"),
    deal(src_of("Q1 2010"), "pending", "sales agreed or closed: '" + quote(P110, "To date, the company has announced sale agreements for the majority of its divestiture "
         "assets with aggregate proceeds totaling $9.9 billion, before taxes.") + "'"),
    deal(S610, "completed", "completed: '" + quote(B610, "On June 9, 2010, we completed the sale of our shallow water oil and gas assets in the Gulf of Mexico to Apache "
         "Corporation.") + "'"),
    deal(src_of("Q3 2010"), "completed", "completed: '" + quote(P310, "During the third quarter of 2010, Devon completed the sale of its assets in Azerbaijan and China.")
         + "' Pending: Brazil, 'under a $3.2 billion contract'"),
    deal(src_of("Q2 2011"), "completed", "completed: '" + quote(P211, "In May, the company closed the $3.2 billion sale of its Brazilian operations.") + "' (a gain in "
         "discontinued operations)"),
    deal(S11, "pending", "a joint venture, pending: '" + quote(K11, "In January 2012, Devon announced a transaction with Sinopec International Petroleum Exploration & "
         "Production Corporation that Devon expects to close in the first quarter of 2012.") + "'"),
    deal(SJ1, "completed", "a joint venture, closed: '" + quote(path(QT112, "10-Q__*.rows.txt"), "In April 2012, we closed our previously announced $2.5 billion joint venture "
         "transaction with Sinopec.") + "'"),
    deal(SJ2, "pending", "a joint venture, pending: '" + quote(path(QT212, "10-Q__*.rows.txt"), "In August 2012, Devon announced a transaction with Sumitomo Corporation that "
         "Devon expects to close in the third quarter of 2012.") + "'"),
    deal(src_of("Q3 2012"), "completed", "joint ventures, closed: '" + quote(P312, "$533 million in cash payments from the closing of its joint venture agreement with Sumitomo "
         "and other minor asset sales") + "' in the third quarter, Sinopec's in April 2012"),
    deal(SM, "planned", "a plan, in no figure: '" + quote(EM, "its board of directors has approved a plan to form a publicly traded midstream master limited partnership (MLP).") + "'"),
    deal(SCX, "pending", f"pending, in no figure: '{CXQ}' to combine its U.S. midstream business with Crosstex's"),
    deal(SGS, "pending", "pending, in no figure: '" + quote(BGS, "a definitive agreement to acquire GeoSouthern Energy’s assets in the Eagle Ford oil play for $6 billion in cash")
         + "', '" + quote(BGI, "expected to close in the first quarter of 2014") + "'; and the combination of its U.S. midstream business with Crosstex's (8-K of 2013-10-22)")]
quote(P310, "under a $3.2 billion contract")
f["deals"].sort(key=lambda x: x["published"])

# ── the price series against the 10-Ks' own NYSE tables ──
ENDS = {"March 31": (1, 3), "June 30": (4, 6), "September 30": (7, 9), "December 31": (10, 12)}


def price_check(p, ys):
    worst = 0
    for y in ys:
        for e, (a, b) in ENDS.items():
            hi, lo = row(p, f"Quarter Ended {e}, {y}", 3)[:2]
            ds = [d for d in TDAYS if d[:4] == str(y) and a <= int(d[5:7]) <= b]
            worst = max(worst, abs(max(PX[d][0] for d in ds) / hi - 1), abs(min(PX[d][1] for d in ds) / lo - 1))
    return round(worst * 100, 2)


f["price_check_pct"]["FY2010 10-K, 2009-2010"] = price_check(K10, (2009, 2010))
f["price_check_pct"]["FY2012 10-K, 2011-2012"] = price_check(K12, (2011, 2012))
print("largest gap between Yahoo's quarterly highs and lows and the 10-Ks', %:", f["price_check_pct"])

f["sources"] = dict(sorted(f["sources"].items(), key=lambda x: int(x[0][2:])))
assert dump(cut_back(f)) == dump(old), "an earlier fact changed"
js = dump(f)
json.dump(CHECK, open(os.path.join(SP, "checklist_dvn_2010.json"), "w"), ensure_ascii=False, indent=1)
if A.check:
    same = open(A.out, encoding="utf-8").read() == js
    print("identical" if same else "DIFFERS")
    sys.exit(0 if same else 1)
with open(A.out, "w", encoding="utf-8") as fh:
    fh.write(js)
for p in PR:
    print(p["quarter"], p["published"], p["release"], p["sales_b"], p["sales_pct"], "boe", p["boe_pct"], "loe", p["loe_boe"], p["loe_pct"], "m", p["pretax_margin"],
          p["margin_bp"], "eps", p["eps_q"], p["eps_q_prior"], p["eps_pct"], p["diluted_shares_m"], p["cash_b"], p["debt_note"], p["adj_note"][60:75])
for v in f["history_vintages"][3:]:
    print(v["published"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["groups"], v["prev_fy_margin"], v["tax_rate"], v["fcf_b"], v["prev_fy_boe"],
          v["prev_fy_loe"], v["prev_fy_loe_pct"], list(v["eps_excluded"]), list(v["eps_first_excluded"]), v["sources"], v["note_sources"])
for x in f["dividends"][-7:] + f["deals"] + f["guides"][-8:]:
    print(x["published"], x["source"], x.get("quarterly", ""), (x.get("text") or x.get("display") or "")[:70])
