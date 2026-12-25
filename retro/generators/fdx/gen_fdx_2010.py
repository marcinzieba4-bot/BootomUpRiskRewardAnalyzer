#!/usr/bin/env python3
"""Extend retro/facts/FDX.json to 2010-2013 from FedEx Corporation's own filings. The sheet of gen_fdx.py (2008-2009: every fact published by 2009-12-31)
is the base: its hash is asserted, so no earlier fact can change, and later entries already in the sheet are dropped and generated again.

Every raw figure is read from its own filing by row label and position (percent columns are never read as figures); every rate, margin, change and range is computed;
every quoted sentence is asserted word for word in its own filing and written with the rows to the verbatim checklist. The downloads (keep them outside the repo):

    python3 retro/tools/edgar.py index 1048911 <dir>
    python3 retro/tools/edgar.py fetch 1048911 <dir> --from 2010-01-01 --to 2013-12-31 --forms 10-K 10-K/A 8-K 8-K/A 10-Q

    python3 -I retro/generators/fdx/gen_fdx_2010.py --filings <dir>
    python3 -I retro/tools/verbatim.py <dir>/checklist_fdx_2010.json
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

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True)
_ap.add_argument("--out")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET, BASE_CUT, CUT, CIK = ZoneInfo("America/New_York"), "2009-12-31", "2013-12-31", 1048911
SHEET = os.path.join(REPO, "retro", "facts", "FDX.json")
BASE_SHA = "db0c45ee8c15ae9ea02e7c95340d71a5642fc312c792351bf04aa71354dbbdae"   # sha256 of the 2008-2009 facts (canonical JSON)
LISTS = ("history_vintages", "prints", "guides", "eps_guides", "quarter_guides", "dividends", "events", "company_names", "listings", "splits")
facts = json.load(open(SHEET, encoding="utf-8"))
facts["sources"] = {k: v for k, v in facts["sources"].items() if v["published"] <= BASE_CUT}
for k_ in LISTS:
    facts[k_] = [x for x in facts[k_] if x["published"] <= BASE_CUT]
_h = hashlib.sha256(json.dumps({k: v for k, v in facts.items() if k != "_doc"}, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
assert _h == BASE_SHA, ("the 2008-2009 facts differ from gen_fdx.py's sheet", _h)
BASE = copy.deepcopy(facts)
SOURCES, V, PR, EG, QG, DIV = (facts[k] for k in ("sources", "history_vintages", "prints", "eps_guides", "quarter_guides", "dividends"))

ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("FDX")
off, _q = chart["meta"]["gmtoffset"], chart["indicators"]["quote"][0]
PX = {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(): (h, l, c)
      for t, h, l, c in zip(chart["timestamp"], _q["high"], _q["low"], _q["close"]) if c is not None}
TDAYS = sorted(PX)
CHECK, TEXT = {}, {}


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def text(p):
    if p not in TEXT:
        raw = open(p, encoding="utf-8", errors="replace").read()
        TEXT[p] = (re.sub(r"\s+", " ", raw), raw.splitlines())
    return TEXT[p]


def quote(p, s):
    assert re.sub(r"\s+", " ", s) in text(p)[0], (os.path.basename(p), s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def num(t):
    t = t.replace(",", "").replace("$", "").strip()
    if t in ("—", "--", "–", "-"):
        return 0.0
    return -float(t.strip("()")) if t.startswith("(") else float(t)


NUM = re.compile(r"^\(?\$?\(?[\d,]*\.?\d+\)?$|^[—–-]$")


def cells_of(line):
    return [c.strip() for c in re.sub(r"\((\$?[\d.,]+) \| (%?)\)", r"(\1\2)", line).split("|")]


def row(p, label, anchors=(), until=None, at=(1, 2)):
    """The first row whose first cell matches `label` after the lines matching `anchors` in turn and before `until`; the figures at the cell positions `at`
    (each must be a figure, never a percent), and the row, which goes to the checklist."""
    lines, i = text(p)[1], 0
    for a in anchors:
        i = next(j for j in range(i, len(lines)) if re.search(a, lines[j]))
    end = next((j for j in range(i + 1, len(lines)) if until and re.search(until, lines[j])), len(lines))
    for j in range(i, end):
        c = cells_of(lines[j])
        if re.fullmatch(label, c[0], re.I) and len(c) > max(at):
            assert all(NUM.match(c[k]) for k in at), (os.path.basename(p), lines[j], at)
            CHECK.setdefault(p, []).append(lines[j])
            return [num(c[k]) for k in at], lines[j]
    raise AssertionError((os.path.basename(p), label, anchors))


def pub(acc):
    """The acceptance-time rule: at or after 16:00 ET, or on a day without trading, the next trading day."""
    t = dt.datetime.fromisoformat(ROWS[acc][1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if t.hour >= 16 or day not in PX:
        day = min(d for d in TDAYS if d > day)
    when = f"accepted {t:%Y-%m-%d %H:%M} ET, " + ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session" if t.hour < 16 else f"after the close: counts from {day}")
    assert BASE_CUT < day <= CUT
    return day, when


def src(sid, acc, title, supports):
    assert sid not in SOURCES, sid
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
mg = lambda x, n: round(x / n * 100 + 0.0, 2)
f2 = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
fm = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"
NEXT = {1: "Q2 print (December)", 2: "Q3 print (March)", 3: "Q4 and full-year print (June)", 4: "Q1 print (September)"}
HEAD, EXPR, GRND, FRT = r"^FEDEX CORP\. FINANCIAL HIGHLIGHTS", r"^FEDEX EXPRESS SEGMENT FINANCIAL", r"^FEDEX GROUND SEGMENT FINANCIAL", r"^FEDEX FREIGHT SEGMENT FINANCIAL"
REL, ACC = {}, {}


def prt(sid, acc, fy, q, release, own=None, oi_own=None, ch="", export=False):
    """One earnings release. own: (EPS, year-ago EPS, the sentence or row that prints them without the listed items); oi_own: operating income without the charges in the two
    quarters where the release prints it (None: as reported in both), as ((figure, regex of its row), (year-ago figure or None)); export: the release splits its former
    International Priority line, so the line of the same scope, Total International Export Package, is read."""
    p = path(acc, "EX-99.1__*.rows.txt")
    quarter = f"Q{q} FY{fy % 100:02d}"
    src(sid, acc, f"FedEx {quarter} results (8-K exhibit 99.1, the press release of {release})", f"{quarter}: revenues, operating income, diluted EPS and shares, average daily "
        "package volumes at FedEx Express and FedEx Ground, the U.S. domestic package yield; the outlook")
    REL[(fy, q)], ACC[sid] = p, acc
    top, ex = dict(anchors=(HEAD,), until=EXPR), (EXPR, r"^Average Daily Package Volume")
    rv, t1 = row(p, r"Total Revenue", **top)
    oi, t2 = row(p, r"Total Operating Income( \(Loss\))?", **top)
    eps, t3 = row(p, r"Diluted Earnings Per Share", **top)
    sh, t4 = row(p, r"Weighted Average (Diluted )?Common and Common Equivalent Shares", **top)
    y = r"^(YIELD|Revenue Per Package:|Yield \(Revenue Per Package\):)"
    dom, t5 = row(p, r"Total U\.S\. Domestic Package", ex, until=y)
    ip, t6 = row(p, r"Total International Export Package" if export else r"International Priority\d?", ex, until=y)
    yl, t7 = row(p, r"Total U\.S\. Domestic Package|U\.S\. Domestic Composite", (EXPR, r"^Average Daily Package Volume", y), until=GRND)
    gv, t8 = row(p, r"FedEx Ground", (GRND, r"^OPERATING STATISTICS", r"^Average Daily Package Volume"), until=FRT)
    assert gv[0] > 3000 and dom[0] > 2000 and 400 < ip[0] < 700, (quarter, t5, t6, t8)
    rows = {"revenue": t1, "operating_income": t2, "eps": t3, "shares": t4, "express_domestic": t5, "ip": t6, "yield": t7, "ground": t8}
    e, eo, oo = list(eps), "", list(oi)
    if own:
        e = list(own[:2])
        rows["eps_own"] = quote(p, own[2])
        assert all(f"{x:.2f}" in own[2] or x in eps for x in e), (quarter, own)
        eo = f" without the listed items, the release's own figures (reported {f2(eps[0])} vs {f2(eps[1])})"
    if oi_own:
        rows["oi_own"] = [quote(p, r) for r in oi_own[2]]
        assert all(any(cells_of(r)[1] == f"{x:,.0f}" for r in oi_own[2]) for x in oi_own[:2] if x is not None), (quarter, oi_own)
        oo = [x if x is not None else o for x, o in zip(oi_own[:2], oi)]
        ch = f", the release's figures without the listed charges where it prints them (reported {fm(oi[0])} vs {fm(oi[1])})"
    r = {"rev_m": rv[0], "rev_prior_m": rv[1], "express_k": dom[0], "express_prior_k": dom[1], "ground_k": gv[0], "ground_prior_k": gv[1], "ip_k": ip[0],
         "ip_prior_k": ip[1], "yield_usd": yl[0], "yield_prior_usd": yl[1], "oi_m": oo[0], "oi_prior_m": oo[1], "eps_q": e[0], "eps_q_prior": e[1], "dil_sh_m": sh[0]}
    a, b = dom[0] + gv[0], dom[1] + gv[1]
    ipn = "International export packages (International Priority and Economy)" if export else "International Priority packages"
    d = {"quarter": quarter, "fy": fy, "q": q, "published": SOURCES[sid]["published"], "source": sid, "release": release, "release_time": SOURCES[sid]["filed"], "raw": r,
         "rows": rows, "sales_b": round(rv[0] / 1000, 3), "sales_pct": pct1(rv[1], rv[0]), "dom_pct": pct1(b, a), "ip_pct": pct1(ip[1], ip[0]), "yield_pct": pct1(yl[1], yl[0]),
         "opm": mg(oo[0], rv[0]), "opm_bp": round((mg(oo[0], rv[0]) - mg(oo[1], rv[1])) * 100, 1), "eps_q": e[0], "eps_q_prior": e[1], "diluted_shares_m": sh[0],
         "sales_note": f"revenues ${rv[0]:,.0f}M vs ${rv[1]:,.0f}M a year earlier",
         "dom_note": f"U.S. domestic packages a day {a:,.0f}K vs {b:,.0f}K (FedEx Express {dom[0]:,.0f}K vs {dom[1]:,.0f}K, FedEx Ground {gv[0]:,.0f}K vs {gv[1]:,.0f}K)",
         "ip_note": f"{ipn} a day {ip[0]:,.0f}K vs {ip[1]:,.0f}K",
         "yield_note": f"FedEx Express U.S. domestic revenue per package ${yl[0]:.2f} vs ${yl[1]:.2f}",
         "margin_note": f"operating income {fm(oo[0])} vs {fm(oo[1])}{ch}", "eps_note": f"diluted {f2(e[0])} vs {f2(e[1])}{eo}",
         "next_print": NEXT[q], "source_title": SOURCES[sid]["title"]}
    if export:
        d["ip_line"] = "International export"
    if oi_own:
        d["oi_own"] = True
    PR.append(d)


prt("FX29", "0000950123-10-025780", 2010, 3, "March 18, 2010")
prt("FX30", "0000950123-10-058498", 2010, 4, "June 16, 2010", own=(1.33, 0.64, "Excluding these charges, fourth quarter earnings were $0.64 per diluted share a year ago."),
    ch=" after charges of $18M and, a year earlier, $1,204M")
prt("FX31", "0000950123-10-086528", 2011, 1, "September 16, 2010")
prt("FX32", "0000950123-10-114068", 2011, 2, "December 16, 2010", own=(1.16, 1.10, "Excluding certain charges described below, second quarter earnings were $1.16 per diluted share, "
    "compared to $1.10 per diluted share a year ago."), ch=" after the costs of combining FedEx Freight and FedEx National LTL and a $66M legal reserve")
prt("FX33", "0000950123-11-026205", 2011, 3, "March 17, 2011", own=(0.81, 0.76, "third quarter earnings were $0.81 per diluted share, compared to $0.76 per diluted share a year ago."),
    ch=" after the costs of combining FedEx Freight and FedEx National LTL")
prt("FX34", "0000950123-11-060656", 2011, 4, "June 22, 2011")
prt("FX35", "0000950123-11-085924", 2012, 1, "September 22, 2011")
prt("FX36", "0000950123-11-103106", 2012, 2, "December 15, 2011", own=(1.57, 1.16, "Excluding those one-time charges, earnings were $1.16 per diluted share a year ago."),
    ch="; the year-ago quarter is after the FedEx Freight combination costs and a $66M legal reserve")
prt("FX37", "0001193125-12-126383", 2012, 3, "March 22, 2012", own=(1.55, 0.81, "Excluding these one-time items, earnings were $1.55 per diluted share in the third quarter, compared to $0.81 per "
    "diluted share a year ago."), ch=" with the reversal of a $66M legal reserve and, a year earlier, after the FedEx Freight combination costs")
prt("FX38", "0001193125-12-274567", 2012, 4, "June 19, 2012", own=(1.99, 1.75, "Excluding this charge, earnings were $1.99 per diluted share in the fourth quarter compared to $1.75 per diluted share a "
    "year ago."), oi_own=(990, None, ["Non-GAAP Measure | 990 | 9.0% | 634 | 1.99 | 415 | 6.1%"]))
prt("FX39", "0001193125-12-394682", 2013, 1, "September 18, 2012", export=True)
prt("FX40", "0001193125-12-507405", 2013, 2, "December 19, 2012", export=True)
prt("FX41", "0001193125-13-116150", 2013, 3, "March 20, 2013", own=(1.23, 1.55, "Non-GAAP Measure | 1.23 | 1.55 | 1.99"),
    ch=" after $47M of business realignment costs and, a year earlier, with the reversal of a $66M legal reserve", export=True)
prt("FX42", "0001193125-13-263455", 2013, 4, "June 19, 2013", own=(2.13, 1.99, "Diluted EPS | $2.13 | $0.95 | $1.99 | $1.73"),
    oi_own=(1098, 990, ["Non-GAAP Measure | 1,098 | 9.6% | 679 | 2.13", "Non-GAAP Measure | 990 | 9.0% | 634 | 1.99 | 415 | 6.1%"]), export=True)
prt("FX43", "0001193125-13-369813", 2014, 1, "September 18, 2013", export=True)
prt("FX44", "0001193125-13-476901", 2014, 2, "December 18, 2013", export=True)
quote(REL[(2011, 2)], "The operating loss in the quarter largely resulted from $86 million of costs associated with the combination of the FedEx Freight and FedEx National LTL operations")
quote(REL[(2011, 3)], "the segment incurred one-time costs of $43 million during the quarter")
quote(REL[(2012, 3)], "the reversal of a $66 million reserve associated with a legal matter.")
quote(REL[(2013, 3)], "excluding business realignment costs totaling $47 million")
quote(REL[(2012, 3)], "3 | - International Priority includes FedEx International Priority® and FedEx International Economy® packages and envelopes.")
# each year-ago figure against that quarter's own release: revenues and U.S. volumes equal; the export line of fiscal 2013 equals fiscal 2012's International Priority line (one scope)
byq = {(p["fy"], p["q"]): p for p in PR}
for (fy, q), p in byq.items():
    o = byq.get((fy - 1, q))
    if o and fy >= 2010 and p["source"] not in BASE["sources"]:
        for a_, b_ in (("rev_prior_m", "rev_m"), ("express_prior_k", "express_k"), ("ip_prior_k", "ip_k"), ("yield_prior_usd", "yield_usd"), ("ground_prior_k", "ground_k")):
            if p["raw"][a_] != o["raw"][b_]:
                print("year-ago figure differs from its own release:", p["quarter"], a_, p["raw"][a_], o["raw"][b_])
        assert p["raw"]["rev_prior_m"] == o["raw"]["rev_m"] and p["raw"]["ip_prior_k"] == o["raw"]["ip_k"], (fy, q)

# ── a Q4 release's full year: it extends the history until the 10-K ('fy_actual'); operating income and the charges in the release's own reconciliation where it prints them ──
Q4X = {2010: (3.76, None, None, "2010 $3.76 as reported (the release lists an $18 million goodwill charge and prints no EPS without it)", None),
       2011: (4.90, None, None, "2011 $4.90, the release's non-GAAP measure without the FedEx Freight combination costs and the legal reserve (GAAP $4.57)", "Non-GAAP Measure | 4.90"),
       2012: (6.59, 3277, (91, 57), "2012 $6.59, the release's non-GAAP measure without the aircraft impairment and the legal reserve reversal (GAAP $6.41)", "Non-GAAP Measure | 3,277 | 7.7% | 2,089 | 6.59"),
       2013: (6.23, 3211, (660, 416), "2013 $6.23, the release's non-GAAP measure without the business realignment program and the aircraft impairment (GAAP $4.91)",
              "Non-GAAP Measure | 3,211 | 7.3% | 1,977 | 6.23")}
SEGS = ("FedEx Express segment", "FedEx Ground segment", "FedEx Freight segment", "FedEx Services segment", "Other & eliminations")
SEGTAB = {}
for fy, (eps, oi_x, chg, note, qrow) in Q4X.items():
    p, z = REL[(fy, 4)], dict(anchors=(HEAD,), until=EXPR, at=(4, 5))
    g = lambda l: row(p, l, **z)[0]
    rv, oi, pt, tx, sh, ep = g("Total Revenue"), g(r"Total Operating Income( \(Loss\))?"), g(r"Pretax Income( \(Loss\))?"), g("Provision for Income Taxes"), g(
        r"Weighted Average (Diluted )?Common and Common Equivalent Shares"), g("Diluted Earnings Per Share")
    if qrow:
        quote(p, qrow)
        assert f"{eps:.2f}" in qrow
    else:
        assert ep[0] == eps
    if oi_x:           # the listed items add up: GAAP + charges = the release's own operating income, and net of tax its own EPS
        assert oi[0] + chg[0] == oi_x and abs(eps - ep[0] - chg[1] / sh[0]) < 0.02, (fy, oi, chg)
    lab, s = f"FY{fy % 100:02d}", byq[(fy, 4)]["source"]
    pre, net = chg or (0, 0)
    asr = ", as reported" if not oi_x else f", the release's figure without the listed items (reported ${oi[0]:,.0f}M)"
    byq[(fy, 4)]["fy_actual"] = {
        "fy": fy, "fy_label": lab, "eps": eps, "revenue_usd_b": round(rv[0] / 1000, 3), "diluted_shares_m": sh[0], "sales_growth": pct1(rv[1], rv[0]),
        "margin": mg(oi_x or oi[0], rv[0]), "margin_note": f"{lab} operating income ${oi_x or oi[0]:,.0f}M / revenues ${rv[0]:,.0f}M{asr} ({s}, the Q4 {lab} release)",
        "pretax_margin": mg(pt[0] + pre, rv[0]), "pretax_note": f"{lab} pre-tax income ${pt[0]:,.0f}M{f' + the listed items of ${pre:,.0f}M' if pre else ', as reported'} / revenues ${rv[0]:,.0f}M ({s})",
        "tax_rate": round((tx[0] + pre - net) / (pt[0] + pre), 4),
        "tax_note": f"{lab} provision for income taxes and pre-tax income, " + (f"both without the listed items (${pre:,.0f}M, ${net:,.0f}M net of tax; {s})" if pre else f"as reported ({s})"), "note": note}
    SEGTAB[fy] = [(n, row(p, re.escape(n), (HEAD, r"^Revenue:"), r"^Total Revenue", at=(4, 5))[0]) for n in SEGS]
    assert abs(sum(x[1][0] for x in SEGTAB[fy]) - rv[0]) < 1.5, fy

# ── the 10-Ks: history vintages ──
TENK = {2010: ("FX45", "0000950123-10-065730"), 2011: ("FX46", "0000950123-11-065246"), 2012: ("FX47", "0001193125-12-303558"), 2013: ("FX48", "0001193125-13-290858")}
# the company's figures without one-off items, each from the latest filing that prints it by the 10-K's date
OWN = {2010: {2009: (3.76, "FX30")}, 2011: {2009: (3.76, "FX30"), 2011: (4.90, "FX34")}, 2012: {2009: (3.76, "FX30"), 2011: (4.90, "FX38"), 2012: (6.59, "FX38")},
       2013: {2009: (3.76, "FX30"), 2011: (4.90, "FX38"), 2012: (6.59, "FX42"), 2013: (6.23, "FX42")}}
quote(REL[(2010, 4)], "Non-GAAP Measure | 3.76 | 0.64")
quote(REL[(2012, 4)], "Diluted EPS | $6.41 | $6.59 | $4.57 | $4.90")
quote(REL[(2013, 4)], "Diluted EPS | $6.23 | $4.91 | $6.59 | $6.41")
CHG = {2011: (199, 104, "FY2011 10-K"), 2012: (91, 57, "the Q4 FY12 release"), 2013: (660, 416, "the Q4 FY13 release")}
OWN_NOTE = {2009: "2009 $3.76 without the fourth quarter's impairment and other charges (GAAP $0.31), from the Q4 FY10 release",
            2011: "2011 $4.90 without the FedEx Freight combination costs and the legal reserve (GAAP $4.57), from the Q4 {} release",
            2012: "2012 $6.59 without the aircraft impairment and the legal reserve reversal (GAAP $6.41), from the Q4 {} release",
            2013: "2013 $6.23 without the business realignment program and the aircraft impairment (GAAP $4.91), from the Q4 {} release"}
OLD_NOTES = {n[0]: n[1] for n in BASE["history_vintages"][-1]["eps_notes"] if n[0]}
LISTED = {2001: "2001 ($0.27 of charges)", 2002: "2002 (airline compensation)", 2005: "2005 (a net $0.06)", 2010: "2010 (an $18M goodwill charge)"}
DIVQ = {2010: (0.12, "On June 7, 2010, our Board of Directors declared a quarterly dividend of $0.12 per share of common stock, an increase of $0.01 per share."),
        2011: (0.13, "On June 6, 2011, our Board of Directors declared a quarterly dividend of $0.13 per share of common stock"),
        2012: (0.14, "On June 4, 2012, our Board of Directors declared a quarterly dividend of $0.14 per share of common stock"),
        2013: (0.15, "On June 3, 2013, our Board of Directors declared a quarterly dividend of $0.15 per share of common stock")}
PRICE_N = 0
QEND = {1: (6, 8), 2: (9, 11), 3: (12, 2), 4: (3, 5)}


def price_check(p):
    """Each fiscal quarter's high and low in the 10-K against the price series as traded."""
    global PRICE_N
    yr, k = None, retro_tool.split_factor(chart, CUT)
    for l in text(p)[1]:
        m = re.search(r"Fiscal Year Ended May 31, (\d{4})", l, re.I)
        yr = int(m.group(1)) if m else yr
        c = cells_of(l)
        m = re.fullmatch(r"(First|Second|Third|Fourth) Quarter", c[0], re.I)
        if m and yr and len(c) >= 3 and NUM.match(c[1]) and NUM.match(c[2]) and 20 < num(c[2]) < num(c[1]) < 200:
            a, b = QEND[["first", "second", "third", "fourth"].index(m.group(1).lower()) + 1]
            lo, hi = f"{yr - 1 if a >= 6 else yr}-{a:02d}-01", f"{yr - 1 if b >= 6 else yr}-{b:02d}-31"
            days = [d for d in TDAYS if lo <= d <= hi]
            h_, l_ = max(PX[d][0] for d in days) * k, min(PX[d][1] for d in days) * k
            assert max(abs(h_ / num(c[1]) - 1), abs(l_ / num(c[2]) - 1)) < 0.012, (yr, c, h_, l_)
            PRICE_N += 1


for fy, (sid, acc) in TENK.items():
    p, prev = path(acc, "10-K__*.rows.txt"), V[-1]
    src(sid, acc, f"FedEx Corporation 10-K for fiscal {fy}", f"history vintage FY{fy}; cash flow, dividend; the 'why'")
    price_check(p)
    sel = r"^" + r" \| ".join(rf"{y} ?(\(\d\))?" for y in range(fy, fy - 5, -1)) + "$"
    five = dict(anchors=(sel,), at=(1, 2, 3, 4, 5))
    rev, t = row(p, "Revenues", **five)
    oi, _ = row(p, "Operating income", **five)
    pt, _ = row(p, "Income before income taxes", **five)
    ep, _ = row(p, "Diluted", **five)
    sh, _ = row(p, "Average common and common equivalent shares outstanding", **five)
    new = {}
    for name, vals, k in (("eps_normalized", ep, 1), ("revenue_usd_b", [round(x / 1000, 3) for x in rev], 1), ("diluted_shares_m", sh, 1)):
        d = {y: prev[name][str(y)] for y in range(fy - 9, fy - 4)}                 # older years: the latest 10-K that reports them, already in the vintage before
        d.update({fy - i: v for i, v in enumerate(vals)})
        new[name] = d
    ids = {n: {**{y: prev[n][str(y)] for y in range(fy - 9, fy - 4)}, **{fy - i: sid for i in range(5)}} for n in ("eps_sources", "revenue_sources", "shares_sources")}
    for y in range(fy - 9, fy + 1):                                                 # a company figure without one-off items stands where a filing prints it
        if y in OWN[fy]:
            new["eps_normalized"][y], ids["eps_sources"][y] = OWN[fy][y]
        elif y in OLD_NOTES:
            new["eps_normalized"][y], ids["eps_sources"][y] = prev["eps_normalized"][str(y)], prev["eps_sources"][str(y)]
    keep = lambda d: {str(y): v for y, v in sorted(d.items())}
    inc, CF = r"^CONSOLIDATED STATEMENTS OF INCOME$", r"^CONSOLIDATED STATEMENTS OF CASH FLOWS$"
    tax = row(p, "Provision for income taxes", (inc,), at=(1,))[0][0]
    cfo, cx, dv = (row(p, l, (CF,), at=(1,))[0][0] for l in ("Cash provided by operating activities", "Capital expenditures", "Dividends paid"))
    lab, rv, op = f"FY{fy % 100:02d}", rev[0], Q4X[fy][1] or oi[0]
    pre, net, cw = CHG.get(fy, (0, 0, ""))
    if fy == 2011:
        quote(p, "Results for 2011 include charges of approximately $199 million ($104 million, net of tax and applicable variable incentive compensation impacts, or $0.33 per diluted share)")
    notes = [[y, OWN_NOTE[y].format("FY" + str({"FX30": 10, "FX34": 11, "FX38": 12, "FX42": 13}[OWN[fy][y][1]]))] if y in OWN[fy] else [y, OLD_NOTES[y]]
             for y in range(fy - 9, fy + 1) if y in OWN[fy] or y in OLD_NOTES]
    li = [LISTED[y] for y in range(fy - 9, fy + 1) if y in LISTED]
    notes.append([None, "the other years GAAP: the filings list items in " + (", ".join(li[:-1]) + " and " + li[-1]) + " but print no EPS without them"])
    dq, dq_t = DIVQ[fy]
    quote(p, dq_t)
    lead = quote(p, "FedEx Corporation (“FedEx”) provides a broad portfolio of transportation, e-commerce and business services through companies competing collectively, operating "
                    "independently and managed collaboratively, under the respected FedEx brand.")
    cyc = quote(p, "The transportation industry is highly cyclical and especially susceptible to trends in economic activity" + (", such as the recent global recession." if fy < 2013 else "."))
    segs = [[n.replace(" segment", "").replace(" & ", " and "), round(c[0] / 1000, 3), pct1(c[1], c[0]) if c[1] > 0 else None] for n, c in SEGTAB[fy]]
    q4 = byq[(fy, 4)]
    used = {*ids["eps_sources"].values(), *ids["revenue_sources"].values(), *ids["shares_sources"].values()} - {sid}
    V.append({
        "published": SOURCES[sid]["published"], "sources": [sid] + sorted(used, key=lambda s: -int(s[2:])), "company": "FedEx Corporation", "exchange": "NYSE", "symbol": "FDX",
        "business_line": prev["business_line"], "fy_label": lab, "fiscal_year_ends": {str(y): f"{y}-05-31" for y in range(fy - 9, fy + 1)},
        "eps_normalized": keep(new["eps_normalized"]), "eps_sources": keep(ids["eps_sources"]), "eps_excluded": {},
        "revenue_usd_b": keep(new["revenue_usd_b"]), "revenue_sources": keep(ids["revenue_sources"]), "diluted_shares_m": keep(new["diluted_shares_m"]), "shares_sources": keep(ids["shares_sources"]),
        "shares_note": prev["shares_note"], "normalization": prev["normalization"], "eps_notes": notes, "pe_window_start": None,
        "prev_fy_op_margin": mg(op, rv), "prev_fy_op_margin_note": f"{lab} operating income ${op:,.0f}M / revenues ${rv:,.0f}M, " + (
            f"as reported (FY{fy} 10-K)" if op == oi[0] else f"the Q4 {lab} release's figure without the listed items (reported ${oi[0]:,.0f}M, FY{fy} 10-K)"),
        "check_pretax_margin": mg(pt[0] + pre, rv), "check_pretax_note": f"{lab} income before income taxes ${pt[0]:,.0f}M" + (f" + the listed items of ${pre:,.0f}M ({cw})" if pre else "") +
        f" / revenues ${rv:,.0f}M (FY{fy} 10-K)",
        "tax_rate": round((tax + pre - net) / (pt[0] + pre), 4),
        "tax_note": (f"{lab} provision for income taxes and income before income taxes, both without the listed items (${pre:,.0f}M, ${net:,.0f}M net of tax)" if pre else
                     f"{lab} provision for income taxes ${tax:,.0f}M / income before income taxes ${pt[0]:,.0f}M") + f" (FY{fy} 10-K)",
        "prev_fy_sales_growth": pct1(rev[1], rv), "dividend_annual": round(dq * 4, 2), "dividend_note": f"${dq:.2f} a quarter, ${dq * 4:.2f} a year: '{dq_t}' (FY{fy} 10-K)",
        "fcf_label": lab, "fcf_b": round((cfo + cx) / 1000, 3), "fcf_note": f"cash provided by operating activities ${cfo:,.0f}M less capital expenditures ${-cx:,.0f}M (FY{fy} 10-K)",
        "cash_return_text": f"dividends paid ${-dv:,.0f}M in {lab} (FY{fy} 10-K's statement of cash flows)",
        "groups": segs, "groups_basis": f"{lab} segment revenues, eliminations as their own line (the Q4 {lab} release's table, {q4['published']})",
        "margin_signal_name": prev["margin_signal_name"], "kind": "CYCLICAL", "kind_text": prev["kind_text"],
        "why": f"'{lead}' '{cyc}' (the FY{fy} 10-K's own words: its risk factors call the industry highly cyclical, so CYCLICAL, the CB rule)"})
    a = q4["fy_actual"]
    assert (a["eps"], a["revenue_usd_b"], a["diluted_shares_m"]) == (new["eps_normalized"][fy], round(rv / 1000, 3), sh[0]), fy
    assert all(len(V[-1][n]) == 10 for n in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"))


# ── EPS ranges: fiscal-year figures without the announced items (the ACN rule for a guide given with and without them) ──
def eguide(fy, sid, s, lo, hi, own=None, growth=None):
    q = int(SOURCES[sid]["title"][7])
    p = path(ACC[sid], "EX-99.1__*.rows.txt")
    g = {"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": SOURCES[sid]["title"].split(" results")[0].replace("FedEx ", "") + " release", "quote": quote(p, s)}
    if own:
        quote(p, own)
    if growth:         # guided as growth on the last full year's EPS (the NKE and WMT rule): the range is the company's rates on its own figure
        base = growth
        assert f"{lo}% to {hi}%" in s
        g.update(eps_growth=[lo, hi], eps_growth_base=base, eps_guide=[round(base * (1 + lo / 100), 3), round(base * (1 + hi / 100), 3)])
    else:
        assert f"{lo:.2f}" in s and f"{hi:.2f}" in s
        g["eps_guide"] = [lo, hi]
    assert q
    EG.append(g)


eguide(2010, "FX29", "FedEx expects earnings per share of $1.17 to $1.37 per diluted share in the fourth quarter, and $3.60 to $3.80 for fiscal 2010, which reflect the current market outlook "
       "for fuel prices and a continued modest recovery in the global economy.", 3.60, 3.80)
eguide(2011, "FX30", "FedEx projects earnings to be $0.85 to $1.05 per diluted share in the first quarter and $4.40 to $5.00 per diluted share for fiscal 2011.", 4.40, 5.00)
eguide(2011, "FX31", "FedEx projects earnings to be $1.15 to $1.35 per diluted share in the second quarter and $4.80 to $5.25 per diluted share for fiscal 2011, up from the company’s previous "
       "estimate of $4.60 to $5.20 per diluted share.", 4.80, 5.25, own="This guidance excludes any FedEx Freight combination costs")
eguide(2011, "FX32", "FedEx projects earnings to be $0.95 to $1.15 per diluted share in the third quarter and $5.00 to $5.30 per diluted share for fiscal 2011, up from the company’s previous "
       "estimate of $4.80 to $5.25 per diluted share.", 5.00, 5.30, own="This guidance excludes any FedEx Freight combination costs and the second quarter legal reserve")
eguide(2011, "FX33", "FedEx projects earnings to be $1.66 to $1.83 per diluted share in the fourth quarter and an adjusted $4.83 to $5.00 per diluted share for fiscal 2011.", 4.83, 5.00,
       own="The annual guidance excludes FedEx Freight combination costs and a second quarter legal reserve.")
eguide(2012, "FX34", "FedEx projects earnings to be $1.40 to $1.60 per diluted share in the first quarter and $6.35 to $6.85 per diluted share for fiscal 2012.", 6.35, 6.85)
eguide(2012, "FX35", "FedEx projects earnings to be $1.40 to $1.60 per diluted share in the second quarter and $6.25 to $6.75 per diluted share for fiscal 2012, compared to the company’s previous "
       "full year forecast of $6.35 to $6.85 per diluted share.", 6.25, 6.75)
eguide(2012, "FX36", "FedEx projects earnings to be $1.25 to $1.45 per diluted share in the third quarter and reconfirms its forecast of $6.25 to $6.75 per diluted share for fiscal 2012.", 6.25, 6.75)
eguide(2012, "FX37", "FedEx projects earnings to be $1.75 to $2.00 per diluted share in the fourth quarter and an adjusted $6.35 to $6.60 per diluted share for fiscal 2012.", 6.35, 6.60,
       own="Including the FedEx Express legal reserve reversal, earnings are expected to be $6.43 to $6.68 per diluted share for fiscal 2012.")
eguide(2013, "FX38", "FedEx projects earnings to be $1.45 to $1.60 per diluted share in the first quarter and $6.90 to $7.40 per diluted share for fiscal 2013.", 6.90, 7.40)
eguide(2013, "FX39", "FedEx projects earnings to be $1.30 to $1.45 per diluted share in the second quarter and $6.20 to $6.60 per diluted share for fiscal 2013, compared to the company’s previous "
       "full year forecast of $6.90 to $7.40 per diluted share.", 6.20, 6.60)
eguide(2013, "FX40", "FedEx projects earnings to be $1.25 to $1.45 per diluted share in the third quarter and reaffirms its forecast of $6.20 to $6.60 per diluted share for fiscal", 6.20, 6.60,
       own="2013 before charges related to the company’s previously announced voluntary buyout program.")
eguide(2013, "FX41", "FedEx projects earnings to be an adjusted $1.90 to $2.10 per diluted share in the fourth quarter and an adjusted $6.00 to $6.20 per diluted share for fiscal 2013 before charges "
       "related to the company’s business realignment.", 6.00, 6.20)
eguide(2014, "FX42", "For fiscal 2014, the company projects earnings per share growth of 7% to 13% from fiscal 2013 adjusted results.", 7, 13, growth=6.23)
eguide(2014, "FX43", "FedEx reaffirmed its forecast of full-year earnings per share growth of 7% to 13% from last year’s adjusted results.", 7, 13, growth=6.23)
eguide(2014, "FX44", "FedEx is increasing its forecast of full-year earnings per share growth to 8% to 14% above last year’s adjusted results, compared to its previous growth range of 7% to 13%.",
       8, 14, growth=6.23)
_a = "0001193125-12-379374"
src("FX49", _a, "FedEx 8-K: first quarter earnings below the forecast (exhibit 99.1, the press release of September 4, 2012)", "the first quarter FY13 EPS range")
QG.append({"published": SOURCES["FX49"]["published"], "source": "FX49", "fy": 2013, "doc": "8-K of 2012-09-04",
           "quote": quote(path(_a, "EX-99.1__*.rows.txt"), "earnings for the first quarter ended August 31, 2012 are expected to be in the range of $1.37 to $1.43 per diluted share, compared to $1.46 per "
                                                           "diluted share last year.")})

# ── dividends: $0.12 and $0.13 are first stated by the FY2010 and FY2011 10-Ks; $0.14 and $0.15 by an 8-K six weeks before the 10-K ──
for sid, acc, rate, day, ttl in (("FX50", "0001193125-12-258743", 0.14, "June 4, 2012", "aircraft retirements, an impairment charge and the dividend"),
                                 ("FX51", "0001193125-13-245432", 0.15, "June 3, 2013", "aircraft retirements, an impairment charge and the dividend")):
    src(sid, acc, f"FedEx 8-K: {ttl} (exhibit 99.1, the press release of {day})", f"the quarterly dividend of ${rate:.2f}")
    s = quote(path(acc, "EX-99.1__*.rows.txt"), f"The Board of Directors today declared a quarterly cash dividend of ${rate:.2f} per share on FedEx Corporation common stock, an increase of $0.01 per share "
                                                "over the previous dividend payment.")
    iso = dt.datetime.strptime(day, "%B %d, %Y").date().isoformat()
    DIV.append({"published": SOURCES[sid]["published"], "quarterly": rate, "source": sid, "note": f"${rate:.2f} a quarter, ${rate * 4:.2f} a year: '{s}' (8-K of {iso})"})

# no 10-K or 10-Q of the range states a fiscal-year EPS range
for p in glob.glob(os.path.join(SP, "ten[kq]", "*", "10-[KQ]__*.rows.txt")):
    assert not re.search(r"(earnings|EPS)[^.]{0,120}\$ ?\d\.\d\d (to|and) \$?\d\.\d\d per diluted share", text(p)[0]), p
for k_ in LISTS:
    facts[k_].sort(key=lambda x: x["published"])
    assert facts[k_][:len(BASE[k_])] == BASE[k_], k_
assert all(s["published"] <= CUT for s in SOURCES.values()) and all(SOURCES[k] == v for k, v in BASE["sources"].items())
facts["_doc"] = BASE["_doc"].replace("gen_fdx.py from", "gen_fdx.py (2008-2009) and gen_fdx_2010.py (2010-2013) from") if "gen_fdx_2010" not in BASE["_doc"] else BASE["_doc"]
with open(A.out or SHEET, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = os.path.join(SP, "checklist_fdx_2010.json")
json.dump(CHECK, open(ck, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"{len(V)} vintages, {len(PR)} prints, {len(EG)} EPS guides, {len(SOURCES)} sources; {sum(len(v) for v in CHECK.values())} quotes in {ck}; {PRICE_N} quarterly high-low pairs match")
for p in PR[len(BASE["prints"]):]:
    print(p["quarter"], p["published"], p["sales_pct"], p["dom_pct"], p["ip_pct"], p["yield_pct"], p["opm"], p["opm_bp"], p["eps_q"], p["eps_q_prior"], p["margin_note"][:70])
for v in V[len(BASE["history_vintages"]):]:
    print(v["published"], v["eps_normalized"], v["prev_fy_op_margin"], v["check_pretax_margin"], v["tax_rate"], v["dividend_annual"], v["fcf_b"], v["groups"], v["sources"])
for g in EG[len(BASE["eps_guides"]):]:
    print(g["published"], g["fy"], g["eps_guide"])
