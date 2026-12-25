#!/usr/bin/env python3
"""Extend retro/facts/FDX.json to 2014-2017 from FedEx Corporation's own filings. The sheet of gen_fdx.py and gen_fdx_2010.py (every fact published by
2013-12-31) is the base: its hash is asserted, so no earlier fact can change, and later entries already in the sheet are dropped and generated again.

Every raw figure is read from its own filing by row label and position (percent columns are never read as figures); every rate, margin, change and range is computed;
every quoted sentence is asserted word for word in its own filing and written with the rows to the verbatim checklist. The downloads (keep them outside the repo):

    python3 retro/tools/edgar.py index 1048911 <dir>
    python3 retro/tools/edgar.py fetch 1048911 <dir> --from 2013-09-01 --to 2017-12-31 --forms 10-K 10-K/A 8-K 8-K/A 10-Q

    python3 -I retro/generators/fdx/gen_fdx_2014.py --filings <dir>
    python3 -I retro/tools/verbatim.py <dir>/checklist_fdx_2014.json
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

ET, BASE_CUT, CUT, CIK = ZoneInfo("America/New_York"), "2013-12-31", "2017-12-31", 1048911
SHEET = os.path.join(REPO, "retro", "facts", "FDX.json")
BASE_SHA = "dab5fa38194acfee37e1b94730a9bce9cd9263d7e26881e1af16b1e7823601dd"   # sha256 of the 2008-2013 facts (canonical JSON)
LISTS = ("history_vintages", "prints", "guides", "eps_guides", "quarter_guides", "dividends", "events", "company_names", "listings", "splits")
facts = json.load(open(SHEET, encoding="utf-8"))
facts["sources"] = {k: v for k, v in facts["sources"].items() if v["published"] <= BASE_CUT}
for k_ in LISTS:
    facts[k_] = [x for x in facts[k_] if x["published"] <= BASE_CUT]
_h = hashlib.sha256(json.dumps({k: v for k, v in facts.items() if k != "_doc"}, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
assert _h == BASE_SHA, ("the 2008-2013 facts differ from gen_fdx_2010.py's sheet", _h)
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
    line = re.sub(r"\(\$ \| ([\d.,]+)\)", r"(\1)", line)                                  # "($ | 0.26)", a loss split over two cells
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


def prt(sid, acc, fy, q, release, own=None, eo=None, oi_own=None, ch="", ground_total=False, tnt=False):
    """One earnings release. own: (EPS, year-ago EPS, the rows or sentences that print them without the listed items; a figure equal to the reported one needs none); eo: the
    words for it; oi_own: (operating income, year-ago operating income, rows) without the listed items, None where the release's figure is as reported; ground_total: FedEx
    SmartPost is merged into FedEx Ground and the release prints their total only; tnt: the TNT Express segment's own revenue row."""
    p = path(acc, "EX-99.1__*.rows.txt")
    quarter = f"Q{q} FY{fy % 100:02d}"
    src(sid, acc, f"FedEx {quarter} results (8-K exhibit 99.1, the press release of {release})", f"{quarter}: revenues, operating income, diluted EPS and shares, average daily "
        "package volumes at FedEx Express and FedEx Ground, the U.S. domestic package yield; the outlook")
    REL[(fy, q)], ACC[sid] = p, acc
    top, ex = dict(anchors=(HEAD,), until=EXPR), (EXPR, r"^Average Daily Package Volume")
    rv, t1 = row(p, r"Total Revenue", **top)
    oi, t2 = row(p, r"Total Operating Income( \(Loss\))?1?", **top)
    eps, t3 = row(p, r"Diluted Earnings Per Share1?", **top)
    sh, t4 = row(p, r"(Weighted Average (Diluted )?Common and )?Common Equivalent Shares", **top)
    y = r"^(YIELD|Yield \(Revenue Per Package\):)"
    dom, t5 = row(p, r"Total U\.S\. Domestic Package", ex, until=y)
    ip, t6 = row(p, r"Total International Export Package", ex, until=y)
    yl, t7 = row(p, r"U\.S\. Domestic Composite", (EXPR, r"^Average Daily Package Volume", y), until=GRND)
    gv, t8 = (row(p, r"Average Daily Package Volume \(000s\)", (GRND, r"^OPERATING STATISTICS"), until=FRT) if ground_total else
              row(p, r"FedEx Ground", (GRND, r"^OPERATING STATISTICS", r"^Average Daily Package Volume"), until=FRT))
    assert 4000 < gv[0] < 9000 and 2400 < dom[0] < 3000 and 500 < ip[0] < 850, (quarter, t5, t6, t8)
    rows = {"revenue": t1, "operating_income": t2, "eps": t3, "shares": t4, "express_domestic": t5, "ip": t6, "yield": t7, "ground": t8}
    e, eps_words, oo = list(eps), "", list(oi)
    if own:
        e = list(own[:2])
        rows["eps_own"] = [quote(p, s) for s in own[2]]
        assert all(any(f"{x:.2f}" in s for s in own[2]) or x == r for x, r in zip(e, eps)), (quarter, own)
        eps_words = f" without the listed items, the release's own figures (reported {f2(eps[0])} vs {f2(eps[1])})"
    if eo:
        eps_words = eo
    if oi_own:
        rows["oi_own"] = [quote(p, r) for r in oi_own[2]]
        assert all(any(cells_of(r)[1] == f"{x:,.0f}" for r in oi_own[2]) for x in oi_own[:2] if x is not None), (quarter, oi_own)
        oo = [x if x is not None else o for x, o in zip(oi_own[:2], oi)]
        ch = f", the release's figures without the listed items where it prints them (reported {fm(oi[0])} vs {fm(oi[1])})" + ch
    r = {"rev_m": rv[0], "rev_prior_m": rv[1], "express_k": dom[0], "express_prior_k": dom[1], "ground_k": gv[0], "ground_prior_k": gv[1], "ip_k": ip[0],
         "ip_prior_k": ip[1], "yield_usd": yl[0], "yield_prior_usd": yl[1], "oi_m": oo[0], "oi_prior_m": oo[1], "eps_q": e[0], "eps_q_prior": e[1], "dil_sh_m": sh[0]}
    a, b = dom[0] + gv[0], dom[1] + gv[1]
    gn, tn = "FedEx Ground, FedEx SmartPost included," if ground_total else "FedEx Ground", ""
    if tnt:
        t, rows["tnt_revenue"] = row(p, r"TNT Express segment", **top)
        assert t[1] == 0, quarter
        tn = f", ${t[0]:,.0f}M of it from TNT Express, acquired in May 2016"
    d = {"quarter": quarter, "fy": fy, "q": q, "published": SOURCES[sid]["published"], "source": sid, "release": release, "release_time": SOURCES[sid]["filed"], "raw": r,
         "rows": rows, "sales_b": round(rv[0] / 1000, 3), "sales_pct": pct1(rv[1], rv[0]), "dom_pct": pct1(b, a), "ip_pct": pct1(ip[1], ip[0]), "yield_pct": pct1(yl[1], yl[0]),
         "opm": mg(oo[0], rv[0]), "opm_bp": round((mg(oo[0], rv[0]) - mg(oo[1], rv[1])) * 100, 1), "eps_q": e[0], "eps_q_prior": e[1], "diluted_shares_m": sh[0],
         "sales_note": f"revenues ${rv[0]:,.0f}M vs ${rv[1]:,.0f}M a year earlier{tn}",
         "dom_note": f"U.S. domestic packages a day {a:,.0f}K vs {b:,.0f}K (FedEx Express {dom[0]:,.0f}K vs {dom[1]:,.0f}K, {gn} {gv[0]:,.0f}K vs {gv[1]:,.0f}K)",
         "ip_note": f"International export packages (International Priority and Economy) a day {ip[0]:,.0f}K vs {ip[1]:,.0f}K",
         "yield_note": f"FedEx Express U.S. domestic revenue per package ${yl[0]:.2f} vs ${yl[1]:.2f}",
         "margin_note": f"operating income {fm(oo[0])} vs {fm(oo[1])}{ch}", "eps_note": f"diluted {f2(e[0])} vs {f2(e[1])}{eps_words}",
         "next_print": NEXT[q], "source_title": SOURCES[sid]["title"], "ip_line": "International export"}
    if oi_own:
        d["oi_own"] = True
    PR.append(d)


# fiscal 2017's adjusted figures also leave out the amortization of TNT Express's intangible assets, a recurring cost: its quarters stand as reported, each year-ago figure
# at the company's own where the release prints it without one-off items alone (the ACN rule figure by figure)
AM = " (this year's as reported: the release's {} also leaves out recurring amortization)"
prt("FX52", "0001193125-14-105250", 2014, 3, "March 19, 2014", own=(1.23, 1.23, ["Excluding the realignment costs, last year’s third quarter earnings were $1.23 per diluted share."]),
    ch=" after, a year earlier, $47M of business realignment costs")
prt("FX53", "0001193125-14-240047", 2014, 4, "June 18, 2014", own=(2.46, 2.13, ["Non-GAAP Measure | 1,098 | 9.6% | 679 | 2.13"]), oi_own=(None, 1098, ["Non-GAAP Measure | 1,098 | 9.6% | 679 | 2.13"]))
prt("FX54", "0001193125-14-343729", 2015, 1, "September 17, 2014")
prt("FX55", "0001193125-14-444570", 2015, 2, "December 17, 2014")
prt("FX56", "0001193125-15-096123", 2015, 3, "March 18, 2015")
prt("FX57", "0001193125-15-225279", 2015, 4, "June 17, 2015", own=(2.66, 2.54, ["Non-GAAP measure | 1,275 | 10.5% | 753 | 2.66", "Non-GAAP measure | 1,220 | 10.3% | 753 | 2.54"]),
    oi_own=(1275, 1220, ["Non-GAAP measure | 1,275 | 10.5% | 753 | 2.66", "Non-GAAP measure | 1,220 | 10.3% | 753 | 2.54"]))
prt("FX58", "0001193125-15-320905", 2016, 1, "September 16, 2015", own=(2.42, 2.12, ["Non-GAAP measure | 996 | 8.5% | 612 | 2.12"]),
    oi_own=(None, 996, ["Non-GAAP measure | 996 | 8.5% | 612 | 2.12"]), ground_total=True)
prt("FX59", "0001193125-15-404873", 2016, 2, "December 16, 2015", own=(2.58, 2.16, ["Non-GAAP measure | 1,196 | 9.6% | 729 | 2.58", "Non-GAAP measure | 1,022 | 8.6% | 622 | 2.16"]),
    oi_own=(1196, 1022, ["Non-GAAP measure | 1,196 | 9.6% | 729 | 2.58", "Non-GAAP measure | 1,022 | 8.6% | 622 | 2.16"]), ground_total=True)
prt("FX60", "0001193125-16-506700", 2016, 3, "March 16, 2016", own=(2.51, 2.03, ["Non-GAAP measure | 1,160 | 9.2% | 692 | 2.51", "Non-GAAP measure | 971 | 8.3% | 586 | 2.03"]),
    oi_own=(1160, 971, ["Non-GAAP measure | 1,160 | 9.2% | 692 | 2.51", "Non-GAAP measure | 971 | 8.3% | 586 | 2.03"]), ground_total=True)
prt("FX61", "0001193125-16-627833", 2016, 4, "June 21, 2016", own=(3.30, 2.66, ["Non-GAAP measure3 | 1,506 | 11.7% | 508 | 897 | 3.30", "Non-GAAP measure3 | 1,275 | 10.5% | $ 426 | $ 753 | 2.66"]),
    oi_own=(1506, 1275, ["Non-GAAP measure3 | 1,506 | 11.7% | 508 | 897 | 3.30", "Non-GAAP measure3 | 1,275 | 10.5% | $ 426 | $ 753 | 2.66"]), ground_total=True)
prt("FX62", "0001193125-16-714818", 2017, 1, "September 20, 2016", eo=", as reported (the release's $2.90 for this year also leaves out recurring amortization)", ground_total=True, tnt=True,
    ch=", as reported, after TNT Express integration and restructuring costs of $68M")
prt("FX63", "0001193125-16-798888", 2017, 2, "December 20, 2016", own=(2.59, 2.58, ["Non-GAAP measure | 1,196 | 9.6% | 387 | 729 | 2.58"]),
    eo=", the year-ago figure without the listed items (reported $2.44)" + AM.format("$2.80"), oi_own=(None, 1196, ["Non-GAAP measure | 1,196 | 9.6% | 387 | 729 | 2.58"]),
    ch=AM.format("$1,234M"), ground_total=True, tnt=True)
prt("FX64", "0001193125-17-090825", 2017, 3, "March 21, 2017", own=(2.07, 2.51, ["Non-GAAP measure | 1,160 | 9.2% | 388 | 692 | 2.51"]),
    eo=", the year-ago figure without the listed items (reported $1.84)" + AM.format("$2.35"), oi_own=(None, 1160, ["Non-GAAP measure | 1,160 | 9.2% | 388 | 692 | 2.51"]),
    ch=AM.format("$1,119M"), ground_total=True, tnt=True)
prt("FX65", "0001193125-17-208195", 2017, 4, "June 20, 2017", own=(3.75, 3.30, ["Non-GAAP measure | 1,506 | 11.7% | 508 | 897 | 3.30"]),
    eo=", the year-ago figure without the listed items (reported $(0.26))" + AM.format("$4.25"), oi_own=(None, 1506, ["Non-GAAP measure | 1,506 | 11.7% | 508 | 897 | 3.30"]),
    ch=AM.format("$1,762M"), ground_total=True, tnt=True)
prt("FX66", "0001193125-17-288350", 2018, 1, "September 19, 2017", own=(2.51, 2.82, ["Non-GAAP measure | 1,236 | 8.1% | 418 | 683 | 2.51", "Non-GAAP measure | 1,332 | 9.1% | 450 | 760 | 2.82"]),
    oi_own=(1236, 1332, ["Non-GAAP measure | 1,236 | 8.1% | 418 | 683 | 2.51", "Non-GAAP measure | 1,332 | 9.1% | 450 | 760 | 2.82"]), ground_total=True)
prt("FX67", "0001193125-17-373624", 2018, 2, "December 19, 2017", own=(3.18, 2.77, ["Non-GAAP measure | 1,384 | 8.5% | 395 | 866 | 3.18", "Non-GAAP measure | 1,225 | 8.2% | 386 | 750 | 2.77"]),
    oi_own=(1384, 1225, ["Non-GAAP measure | 1,384 | 8.5% | 395 | 866 | 3.18", "Non-GAAP measure | 1,225 | 8.2% | 386 | 750 | 2.77"]), ground_total=True)
for k_, amt in (((2017, 1), "2.90"), ((2017, 2), "2.80"), ((2017, 3), "2.35"), ((2017, 4), "4.25")):      # the figures the notes name, and the amortization they leave out
    quote(REL[k_], {"2.90": "Non-GAAP measure | 1,360 | 9.3% | 457 | 780 | 2.90", "2.80": "Non-GAAP measure | 1,234 | 8.3% | 389 | 757 | 2.80",
                    "2.35": "Non-GAAP measure | 1,119 | 7.5% | 355 | 638 | 2.35", "4.25": "Non-GAAP measure | 1,762 | 11.2% | 487 | 1,154 | 4.25"}[amt])
quote(REL[(2017, 1)], "the company incurred TNT Express integration and Outlook restructuring program costs of $68 million")
quote(REL[(2017, 2)], "We will also have recurring intangible asset amortization expenses.")
quote(REL[(2016, 1)], "FedEx SmartPost was merged into FedEx Ground on August 31, 2015.")
quote(REL[(2015, 4)], "The segment reporting change reflects this credit.")
# each year-ago figure against that quarter's own release: revenues equal, and the volumes where the line keeps its scope; every difference is printed
byq = {(p["fy"], p["q"]): p for p in PR}
for (fy, q), p in byq.items():
    o = byq.get((fy - 1, q))
    if o and p["source"] not in BASE["sources"]:
        for a_, b_ in (("rev_prior_m", "rev_m"), ("express_prior_k", "express_k"), ("ip_prior_k", "ip_k"), ("yield_prior_usd", "yield_usd"), ("ground_prior_k", "ground_k")):
            if p["raw"][a_] != o["raw"][b_]:
                print("year-ago figure differs from its own release:", p["quarter"], a_, p["raw"][a_], o["raw"][b_])
        assert p["raw"]["rev_prior_m"] == o["raw"]["rev_m"] and p["raw"]["express_prior_k"] == o["raw"]["express_k"], (fy, q)

# ── a Q4 release's full year: it extends the history until the 10-K ('fy_actual'); the figures without one-off items are the release's own reconciliation ──
Q4X = {2014: (6.75, None, None, "2014 $6.75 as reported (the release lists no item in the year)", None),
       2015: (8.95, 4264, 2572, "2015 $8.95, the release's non-GAAP measure without the year-end pension remeasurement, the aircraft impairment, the legal reserve and the credit of the segment "
              "reporting change (GAAP $3.65)", "Non-GAAP measure | 4,264 | 9.0% | 2,572 | 8.95"),
       2016: (10.80, 5014, 3016, "2016 $10.80, the release's non-GAAP measure without the year-end pension remeasurement, legal matters and the TNT Express acquisition (GAAP $6.51)",
              "Non-GAAP measure3 | 5,014 | 10.0% | 1,678 | 3,016 | 10.80"),
       2017: (11.07, None, None, "2017 $11.07 as reported, after $0.91 of TNT Express integration costs and $0.14 of legal charges (the release's $12.30 without them also leaves out $0.21 of recurring "
              "amortization, so it does not remove one-off items alone)", None)}
quote(REL[(2017, 4)], "Non-GAAP measure | 5,475 | 9.1% | 1,687 | 3,330 | 12.30")
for s_ in ("TNT Express integration expenses4 | 327 | 0.5% | 82 | 245 | 0.91", "TNT Express intangible asset amortization | 74 | 0.1% | 17 | 57 | 0.21",
           "FedEx Trade Networks legal matters | 39 | 0.1% | 15 | 24 | 0.09", "FedEx Ground legal matters | 22 | — | 9 | 13 | 0.05"):
    quote(REL[(2017, 4)], s_)
SEGS = {2014: ("FedEx Express segment", "FedEx Ground segment", "FedEx Freight segment", "FedEx Services segment", "Other & eliminations"),
        2015: ("FedEx Express segment", "FedEx Ground segment", "FedEx Freight segment", "FedEx Services segment", "Eliminations and other")}
SEGS.update({2016: SEGS[2015], 2017: ("FedEx Express segment", "TNT Express segment") + SEGS[2015][1:]})
SEGTAB, CHG = {}, {}
for fy, (eps, oi_x, ni_x, note, qrow) in Q4X.items():
    p, z = REL[(fy, 4)], dict(anchors=(HEAD,), until=EXPR, at=(4, 5))
    g = lambda l: row(p, l, **z)[0]
    rv, oi, pt, tx = g("Total Revenue"), g(r"Total Operating Income( \(Loss\))?\d?"), g(r"Pretax Income( \(Loss\))?\d?"), g(r"Provision for Income Taxes\d?")
    ni, sh, ep = g(r"Net Income( \(Loss\))?\d?"), g(r"(Weighted Average (Diluted )?Common and )?Common Equivalent Shares"), g(r"Diluted Earnings Per Share\d?")
    pre = net = 0
    if qrow:
        quote(p, qrow)
        assert f"{eps:.2f}" in qrow and f"{oi_x:,}" in qrow and f"{ni_x:,}" in qrow
        pre, net = oi_x - oi[0], ni_x - ni[0]
        assert abs(eps - ep[0] - net / sh[0]) < 0.02, (fy, pre, net)
    else:
        assert ep[0] == eps
    CHG[fy] = (pre, net)
    lab, s = f"FY{fy % 100:02d}", byq[(fy, 4)]["source"]
    asr = ", as reported" if not oi_x else f", the release's figure without the listed items (reported ${oi[0]:,.0f}M)"
    byq[(fy, 4)]["fy_actual"] = {
        "fy": fy, "fy_label": lab, "eps": eps, "revenue_usd_b": round(rv[0] / 1000, 3), "diluted_shares_m": sh[0], "sales_growth": pct1(rv[1], rv[0]),
        "margin": mg(oi_x or oi[0], rv[0]), "margin_note": f"{lab} operating income ${oi_x or oi[0]:,.0f}M / revenues ${rv[0]:,.0f}M{asr} ({s}, the Q4 {lab} release)",
        "pretax_margin": mg(pt[0] + pre, rv[0]), "pretax_note": f"{lab} pre-tax income ${pt[0]:,.0f}M{f' + the listed items of ${pre:,.0f}M' if pre else ', as reported'} / revenues ${rv[0]:,.0f}M ({s})",
        "tax_rate": round((tx[0] + pre - net) / (pt[0] + pre), 4),
        "tax_note": f"{lab} provision for income taxes and pre-tax income, " + (f"both without the listed items (${pre:,.0f}M, ${net:,.0f}M net of tax; {s})" if pre else f"as reported ({s})"), "note": note}
    SEGTAB[fy] = [(n, row(p, re.escape(n), (HEAD, r"^Revenue:"), r"^Total Revenue", at=(4, 5))[0]) for n in SEGS[fy]]
    assert abs(sum(x[1][0] for x in SEGTAB[fy]) - rv[0]) < 1.5, fy
# the Q4 FY15 release restates fiscal 2014 on the new pension accounting without its items ($7.05; the 8-K of June 12, 2015 recast it to $7.48)
quote(REL[(2015, 4)], "Non-GAAP measure | 3,593 | 7.9% | 2,190 | 7.05")
byq[(2015, 4)]["fy_actual"]["prior_eps"] = {"fy": 2014, "eps": 7.05, "was": 7.48, "note": "2014 $7.05, the release's non-GAAP measure on the new pension accounting without the year-end "
                                            "remeasurement and the credit of the segment reporting change (GAAP $7.48 on that accounting, $6.75 before it)"}

# ── the history vintages: four 10-Ks and the recast 8-K of June 12, 2015 ──
TENK = {2014: ("FX68", "0001193125-14-267851"), 2015: ("FX69", "0001193125-15-252494"), 2016: ("FX70", "0001193125-16-650267"), 2017: ("FX71", "0000950123-17-006152")}
RECAST = ("FX72", "0001193125-15-221238")
# the company's figures without one-off items, each from the latest filing that prints it by the 10-K's date
_o = {2009: (3.76, "FX30"), 2011: (4.90, "FX38"), 2012: (6.59, "FX42"), 2013: (6.23, "FX53")}
OWN = {2014: _o, 2015: {**_o, 2014: (7.05, "FX57"), 2015: (8.95, "FX57")}, 2016: {**_o, 2014: (7.05, "FX57"), 2015: (8.95, "FX61"), 2016: (10.80, "FX61")},
       2017: {**_o, 2014: (7.05, "FX57"), 2015: (8.95, "FX61"), 2016: (10.80, "FX65")}}
quote(REL[(2014, 4)], "Non-GAAP Measure | 3,211 | 7.3% | 1,977 | 6.23")
quote(REL[(2016, 4)], "Non-GAAP measure3 | 4,264 | 9.0% | 1,451 | 2,572 | 8.95")
quote(REL[(2017, 4)], "Non-GAAP measure | 5,014 | 10.0% | 1,678 | 3,016 | 10.80")
RQ = {"FX30": "FY10", "FX38": "FY12", "FX42": "FY13", "FX53": "FY14", "FX57": "FY15", "FX61": "FY16", "FX65": "FY17"}
OWN_NOTE = {2009: "2009 $3.76 without the fourth quarter's impairment and other charges (GAAP $0.31), from the Q4 {} release",
            2011: "2011 $4.90 without the FedEx Freight combination costs and the legal reserve (GAAP $4.57), from the Q4 {} release",
            2012: "2012 $6.59 without the aircraft impairment and the legal reserve reversal (GAAP $6.41), from the Q4 {} release",
            2013: "2013 $6.23 without the business realignment program and the aircraft impairment (GAAP $4.91), from the Q4 {} release",
            2014: "2014 $7.05 without the year-end pension remeasurement and the credit of the segment reporting change (GAAP $7.48), from the Q4 {} release",
            2015: "2015 $8.95 without the year-end pension remeasurement, the aircraft impairment, the legal reserve and the credit of the segment reporting change (GAAP $3.65), from the Q4 {} release",
            2016: "2016 $10.80 without the year-end pension remeasurement, legal matters and the TNT Express acquisition (GAAP $6.51), from the Q4 {} release"}
SEAM = ("2011-2013 stay on the pension accounting they were published on: the FY2015 10-K recasts them to $4.06, $(0.70) and $8.55 with each year's remeasurement of the plans in them, "
        "and no filing prints them recast without it")
SEAM16 = SEAM.replace("the FY2015 10-K recasts them", "the FY2015 10-K recast them")
OLD_NOTES = {n[0]: n[1] for n in BASE["history_vintages"][-1]["eps_notes"] if n[0]}
LISTED = {2005: "2005 (a net $0.06)", 2010: "2010 (an $18M goodwill charge)"}
GAAP17 = "2017 $11.07 as reported, after TNT Express integration costs and legal charges (the Q4 FY17 release's $12.30 also leaves out recurring amortization)"
DIVQ = {2014: (0.20, "On June 9, 2014, our Board of Directors declared a quarterly dividend of $0.20 per share of common stock, an increase of $0.05 per common share from the prior quarter’s dividend."),
        2015: (0.25, "On June 8, 2015, our Board of Directors declared a quarterly dividend of $0.25 per share of common stock, an increase of $0.05 per common share from the prior quarter’s dividend."),
        2016: (0.40, "On June 6, 2016, our Board of Directors declared a quarterly dividend of $0.40 per share of common stock, an increase of $0.15 per common share from the prior quarter’s dividend."),
        2017: (0.50, "On June 12, 2017, our Board of Directors declared a quarterly dividend of $0.50 per share of common stock, an increase of $0.10 per common share from the prior quarter’s dividend.")}
EC = {2014: "E-commerce continues to be a catalyst for the other three trends and is a vital growth engine for businesses, as the Internet is increasingly being used to purchase goods and services.",
      2016: "E-commerce continues to be a catalyst for the other trends below and is a vital growth engine for businesses, as the internet is increasingly being used to purchase goods and services."}
EC.update({2015: EC[2014], 2017: EC[2016]})
AMZN = {2016: "some high volume package shippers, such as Amazon.com, are developing in-house delivery capabilities, which could in turn reduce our revenues and market share."}
AMZN[2017] = AMZN[2016]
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
        if m and yr and len(c) >= 3 and NUM.match(c[1]) and NUM.match(c[2]) and 80 < num(c[2]) < num(c[1]) < 300:
            a, b = QEND[["first", "second", "third", "fourth"].index(m.group(1).lower()) + 1]
            lo, hi = f"{yr - 1 if a >= 6 else yr}-{a:02d}-01", f"{yr - 1 if b >= 6 else yr}-{b:02d}-31"
            days = [d for d in TDAYS if lo <= d <= hi]
            h_, l_ = max(PX[d][0] for d in days) * k, min(PX[d][1] for d in days) * k
            assert max(abs(h_ / num(c[1]) - 1), abs(l_ / num(c[2]) - 1)) < 0.012, (yr, c, h_, l_)
            PRICE_N += 1


def recast_vintage():
    """The 8-K of June 12, 2015 recasts fiscal 2013 and 2014 for mark-to-market pension accounting: a vintage from its own day (a recast 8-K that moves a consolidated figure)."""
    sid, acc = RECAST
    p, v = path(acc, "EX-99.2__*.rows.txt"), copy.deepcopy(V[-1])
    src(sid, acc, "FedEx 8-K: mark-to-market pension accounting adopted (exhibits 99.1 and 99.2, the press release of June 12, 2015 and the summary statements of income as adjusted)",
        "fiscal 2013 and 2014 as recast; the history vintage of the recast")
    y14, y13 = r"^For the Year Ended May 31, 2014", r"^For the Year Ended May 31, 2013"
    z = dict(anchors=(y14,), until=y13, at=(1,))
    pt, tx, ep = (row(p, l, **z)[0][0] for l in ("Income Before Income Taxes", "Provision for Income Taxes", "Diluted Earnings per Common Share"))
    oi = row(p, "Operating Income", (y14,), y13, at=(5,))[0][0]
    e13 = row(p, "Diluted Earnings per Common Share", (y13,), at=(1,))[0][0]
    assert (oi, pt, tx, ep, e13) == (3815, 3658, 1334, 7.48, 8.55)
    quote(path(acc, "EX-99.1__*.rows.txt"), "it has adopted mark-to-market pension accounting for its defined benefit pension and other postretirement plans.")
    rv = v["revenue_usd_b"]["2014"] * 1000
    v["eps_normalized"]["2014"], v["eps_sources"]["2014"] = ep, sid
    notes = [n for n in v["eps_notes"] if n[0] is not None and n[0] != 2013]
    n13 = next(n[1] for n in v["eps_notes"] if n[0] == 2013)
    v.update(published=SOURCES[sid]["published"], sources=[sid] + v["sources"], prev_fy_op_margin=mg(oi, rv), check_pretax_margin=mg(pt, rv), tax_rate=round(tx / pt, 4),
             prev_fy_op_margin_note=f"FY14 operating income ${oi:,.0f}M as recast for mark-to-market pension accounting (8-K of 2015-06-12) / revenues ${rv:,.0f}M (FY2014 10-K)",
             check_pretax_note=f"FY14 income before income taxes ${pt:,.0f}M as recast (8-K of 2015-06-12) / revenues ${rv:,.0f}M (FY2014 10-K)",
             tax_note=f"FY14 provision for income taxes ${tx:,.0f}M / income before income taxes ${pt:,.0f}M, as recast (8-K of 2015-06-12)",
             eps_notes=notes + [[2013, n13 + "; $8.55 as recast, with a gain on the plans in it, and no filing prints it recast without one"],
                                [2014, "2014 $7.48 as recast for mark-to-market pension accounting by the 8-K of 2015-06-12 ($6.75 before)"]] + [n for n in v["eps_notes"] if n[0] is None])
    V.append(v)


for fy, (sid, acc) in TENK.items():
    if fy == 2015:
        recast_vintage()
    p, prev = path(acc, "10-K__*.rows.txt"), V[-1]
    src(sid, acc, f"FedEx Corporation 10-K for fiscal {fy}", f"history vintage FY{fy}; cash flow, dividend; the 'why'")
    price_check(p)
    sel = r"^" + r" \| ".join(rf"{y} ?(\(\d\))*" for y in range(fy, fy - 5, -1)) + "$"
    five = dict(anchors=(r"^SELECTED FINANCIAL DATA$", sel), at=(1, 2, 3, 4, 5))
    rev, t = row(p, "Revenues", **five)
    oi, _ = row(p, r"Operating income( \(loss\))?", **five)
    pt, _ = row(p, r"Income( \(loss\))? before income taxes", **five)
    ep, _ = row(p, "Diluted", **five)
    sh, _ = row(p, "Average common and common equivalent shares outstanding", **five)
    if fy == 2015:
        assert ep == [3.65, 7.48, 8.55, -0.70, 4.06]
    new = {}
    for name, vals in (("eps_normalized", ep), ("revenue_usd_b", [round(x / 1000, 3) for x in rev]), ("diluted_shares_m", sh)):
        d = {y: prev[name][str(y)] for y in range(fy - 9, fy - 4)}                 # older years: the latest 10-K that reports them, already in the vintage before
        d.update({fy - i: v for i, v in enumerate(vals)})
        new[name] = d
        if name != "eps_normalized":                                                # no 10-K restates an earlier year's revenues or shares
            assert all(d[y] == prev[name][str(y)] for y in range(fy - 4, fy)), (fy, name)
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
    pre, net = CHG[fy]
    cw = f"the Q4 {lab} release"
    notes = [[y, OWN_NOTE[y].format(RQ[OWN[fy][y][1]])] if y in OWN[fy] else [y, OLD_NOTES[y]] for y in range(fy - 9, fy + 1) if y in OWN[fy] or y in OLD_NOTES]
    if fy >= 2015:
        next(n for n in notes if n[0] == 2013)[1] += "; " + (SEAM if fy == 2015 else SEAM16)
    if fy == 2017:
        notes.append([2017, GAAP17])
    li = [LISTED[y] for y in range(fy - 9, fy + 1) if y in LISTED]
    notes.append([None, "the other years GAAP: the filings list items in " + " and ".join(li) + " but print no EPS without them"])
    dq, dq_t = DIVQ[fy]
    quote(p, dq_t)
    lead = quote(p, ("FedEx Corporation (“FedEx”)" if fy < 2017 else "FedEx") + " provides a broad portfolio of transportation, e-commerce and business services through companies competing collectively, "
                 "operating independently and managed collaboratively, under the respected FedEx brand.")
    cyc = quote(p, "The transportation industry is highly cyclical and especially susceptible to trends in economic activity.")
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
        "why": f"'{lead}' '{cyc}' (the FY{fy} 10-K's own words: its risk factors call the industry highly cyclical, so CYCLICAL, the CB rule)",
        "ecommerce_quote": quote(p, EC[fy])})
    if fy in AMZN:
        V[-1]["shipper_quote"] = quote(p, AMZN[fy])
    a = q4["fy_actual"]
    assert (a["eps"], a["revenue_usd_b"], a["diluted_shares_m"], a["margin"], a["tax_rate"]) == (new["eps_normalized"][fy], round(rv / 1000, 3), sh[0], mg(op, rv), V[-1]["tax_rate"]), fy
    assert all(len(V[-1][n]) == 10 for n in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"))
for s_ in ("a gain of $1.4 billion ($835 million, net of tax, or $2.63 per diluted share) in 2013 and losses of $3.9 billion ($2.5 billion, net of tax, or $7.76 per diluted share) in 2012",):
    quote(path(TENK[2015][1], "10-K__*.rows.txt"), s_)


# ── EPS ranges: fiscal-year figures without one-off items alone (the ACN rule for a guide given with and without them) ──
def eguide(fy, sid, s, lo, hi, own=None):
    p = path(ACC[sid], "EX-99.1__*.rows.txt")
    assert f"{lo:.2f}" in s and f"{hi:.2f}" in s
    if own:
        quote(p, own)
    EG.append({"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": SOURCES[sid]["title"].split(" results")[0].replace("FedEx ", "") + " release", "quote": quote(p, s),
               "eps_guide": [lo, hi]})


eguide(2014, "FX52", "FedEx projects earnings to be $2.25 to $2.50 per diluted share in the fourth quarter and $6.55 to $6.80 per diluted share for fiscal 2014.", 6.55, 6.80)
eguide(2015, "FX53", "For fiscal 2015, FedEx projects earnings to be $8.50 to $9.00 per diluted share.", 8.50, 9.00)
eguide(2015, "FX54", "FedEx reaffirmed its fiscal 2015 earnings forecast of $8.50 to $9.00 per diluted share.", 8.50, 9.00)
eguide(2015, "FX55", "The company reaffirms its fiscal 2015 earnings forecast of $8.50 to $9.00 per diluted share.", 8.50, 9.00)
eguide(2015, "FX56", "FedEx projects earnings to be $8.80 to $8.95 per diluted share for fiscal 2015.", 8.80, 8.95)
eguide(2016, "FX57", "For fiscal 2016, FedEx projects adjusted earnings to be $10.60 to $11.10 per diluted share before year-end mark-to-market pension accounting adjustments", 10.60, 11.10)
eguide(2016, "FX58", "FedEx now projects adjusted earnings for fiscal 2016 to be $10.40 to $10.90 per diluted share before year-end mark-to-market pension accounting adjustments", 10.40, 10.90)
eguide(2016, "FX59", "FedEx reaffirms its adjusted fiscal 2016 earnings outlook of $10.40 to $10.90 per diluted share before year-end mark-to-market pension accounting adjustments", 10.40, 10.90,
       own="excludes the independent contractor legal settlements and any TNT-related costs or operating results.")
eguide(2016, "FX60", "FedEx is tightening its adjusted earnings forecast to $10.70 to $10.90 per diluted share for fiscal 2016 before year-end mark-to-market pension accounting adjustments", 10.70, 10.90)
eguide(2017, "FX61", "Adjusted earnings for fiscal 2017 are projected to be $11.75 to $12.25 per diluted share excluding TNT Express financial results net of integration expenses and financing costs, "
       "and the mark-to-market pension accounting adjustments.", 11.75, 12.25)
# fiscal 2017 from its first quarter: the range before the year-end remeasurement only; the higher range also leaves out recurring amortization
eguide(2017, "FX62", "Adjusted earnings for fiscal 2017 are projected to be $10.85 to $11.35 per diluted share before year-end mark-to-market pension accounting adjustments.", 10.85, 11.35,
       own="Excluding TNT Express-related integration and Outlook restructuring program costs and TNT Express intangible asset amortization, FedEx forecasts fiscal 2017 earnings of $11.85 to $12.35 per diluted share.")
eguide(2017, "FX63", "Before year-end MTM pension accounting adjustments, earnings for fiscal 2017 are now projected to be $10.95 to $11.45 per diluted share.", 10.95, 11.45,
       own="remains $11.85 to $12.35 per diluted share.")
eguide(2017, "FX64", "Before year-end MTM pension accounting adjustments, earnings are now projected to be $10.80 to $11.30 per diluted share for fiscal 2017.", 10.80, 11.30,
       own="remains $11.85 to $12.35 per diluted share for fiscal 2017.")
# fiscal 2018: the amortization stays in ("These forecasts include ..."), so the range without the integration costs removes one-off items alone
eguide(2018, "FX65", "The earnings forecast before year-end MTM pension accounting adjustments and excluding TNT Express integration expenses, including restructuring charges, is $13.20 to $14.00 per "
       "diluted share for fiscal 2018.", 13.20, 14.00, own="These forecasts include an estimated $65 million of TNT Express intangible asset amortization expense.")
eguide(2018, "FX66", "The earnings forecast before year-end MTM pension accounting adjustments and excluding expenses related to TNT Express integration and certain first quarter FedEx Trade Networks legal "
       "matters is now $12.00 to $12.80 per diluted share for fiscal 2018.", 12.00, 12.80)
eguide(2018, "FX67", "The fiscal 2018 earnings forecast before year-end MTM pension accounting adjustments and excluding expenses related to TNT Express integration and certain first quarter FedEx Trade "
       "Networks legal matters is now $12.70 to $13.30 per diluted share.", 12.70, 13.30)

# no 10-K or 10-Q of the range states a fiscal-year EPS range, and no other 8-K a dividend rate or a range
for p in glob.glob(os.path.join(SP, "ten[kq]", "*", "10-[KQ]__*.rows.txt")):
    assert not re.search(r"(earnings|EPS)[^.]{0,120}\$ ?\d+\.\d\d (to|and) \$?\d+\.\d\d per diluted share", text(p)[0]), p
for k_ in LISTS:
    facts[k_].sort(key=lambda x: x["published"])
    assert facts[k_][:len(BASE[k_])] == BASE[k_], k_
assert all(s["published"] <= CUT for s in SOURCES.values()) and all(SOURCES[k] == v for k, v in BASE["sources"].items())
facts["_doc"] = BASE["_doc"].replace("(2008-2009) and gen_fdx_2010.py (2010-2013) from", "(2008-2009), gen_fdx_2010.py (2010-2013) and gen_fdx_2014.py (2014-2017) from")
assert "gen_fdx_2014" in facts["_doc"]
with open(A.out or SHEET, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = os.path.join(SP, "checklist_fdx_2014.json")
json.dump(CHECK, open(ck, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"{len(V)} vintages, {len(PR)} prints, {len(EG)} EPS guides, {len(SOURCES)} sources; {sum(len(v) for v in CHECK.values())} quotes in {ck}; {PRICE_N} quarterly high-low pairs match")
for p in PR[len(BASE["prints"]):]:
    print(p["quarter"], p["published"], p["sales_pct"], p["dom_pct"], p["ip_pct"], p["yield_pct"], p["opm"], p["opm_bp"], p["eps_q"], p["eps_q_prior"], p["margin_note"][:70])
for v in V[len(BASE["history_vintages"]):]:
    print(v["published"], v["eps_normalized"], v["prev_fy_op_margin"], v["check_pretax_margin"], v["tax_rate"], v["dividend_annual"], v["fcf_b"], v["groups"], v["sources"])
for g in EG[len(BASE["eps_guides"]):]:
    print(g["published"], g["fy"], g["eps_guide"])
