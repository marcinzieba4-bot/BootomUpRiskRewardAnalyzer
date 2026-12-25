#!/usr/bin/env python3
"""Extend retro/facts/FDX.json to 2018-2021 from FedEx Corporation's own filings. The sheet of gen_fdx.py, gen_fdx_2010.py and gen_fdx_2014.py (every fact
published by 2017-12-31) is the base: its hash is asserted, so no earlier fact can change, and later entries already in the sheet are dropped and generated again.

Every raw figure is read from its own filing by row label and position (percent columns are never read as figures); every rate, margin, change and range is computed;
every quoted sentence is asserted word for word in its own filing and written with the rows to the verbatim checklist. The downloads (keep them outside the repo):

    python3 retro/tools/edgar.py index 1048911 <dir>
    python3 retro/tools/edgar.py fetch 1048911 <dir> --from 2017-09-01 --to 2021-12-31 --forms 10-K 10-K/A 8-K 8-K/A 10-Q

    python3 -I retro/generators/fdx/gen_fdx_2018.py --filings <dir>
    python3 -I retro/tools/verbatim.py <dir>/checklist_fdx_2018.json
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

ET, BASE_CUT, CUT, CIK = ZoneInfo("America/New_York"), "2017-12-31", "2021-12-31", 1048911
SHEET = os.path.join(REPO, "retro", "facts", "FDX.json")
BASE_SHA = "b277d090c29d6408d1b0f2e7de8016985e1324fd92425f7a1f5d4674c9fa89e3"   # sha256 of the 2008-2017 facts (canonical JSON)
LISTS = ("history_vintages", "prints", "guides", "eps_guides", "quarter_guides", "dividends", "events", "company_names", "listings", "splits")
facts = json.load(open(SHEET, encoding="utf-8"))
facts["sources"] = {k: v for k, v in facts["sources"].items() if v["published"] <= BASE_CUT}
for k_ in LISTS:
    facts[k_] = [x for x in facts[k_] if x["published"] <= BASE_CUT]
_h = hashlib.sha256(json.dumps({k: v for k, v in facts.items() if k != "_doc"}, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
assert _h == BASE_SHA, ("the 2008-2017 facts differ from gen_fdx_2014.py's sheet", _h)
BASE = copy.deepcopy(facts)
SOURCES, V, PR, EG, GD = (facts[k] for k in ("sources", "history_vintages", "prints", "eps_guides", "guides"))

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


pct1 = lambda a, b: round((b / a - 1) * 100, 1) + 0.0      # (no negative zero)
mg = lambda x, n: round(x / n * 100 + 0.0, 2)
f2 = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
fm = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"
NEXT = {1: "Q2 print (December)", 2: "Q3 print (March)", 3: "Q4 and full-year print (June)", 4: "Q1 print (September)"}
HEAD, EXPR, GRND, FRT = r"^FEDEX CORP\. FINANCIAL HIGHLIGHTS", r"^FEDEX EXPRESS SEGMENT FINANCIAL", r"^FEDEX GROUND SEGMENT FINANCIAL", r"^FEDEX FREIGHT SEGMENT FINANCIAL"
REL, ACC = {}, {}
DAYS22 = ", both years on the release's new count of operating days"
RULES19 = "; both on the pension presentation rules in effect from fiscal 2019"


def own_row(p, oi, eps):
    """The release's reconciliation row 'Non-GAAP measure' with this operating income and this EPS."""
    hits = [l for l in text(p)[1] if (c := cells_of(l)) and re.fullmatch(r"Non-GAAP measure\d?", c[0]) and len(c) >= 5 and c[1].strip("$") == f"{oi:,}" and c[-1].strip("$") == f"{eps:.2f}"]
    assert len(set(hits)) == 1, (os.path.basename(p), oi, eps, hits)
    return quote(p, hits[0])


def prt(sid, acc, fy, q, release, eps_own, oi_own, ch="", dn=""):
    """One earnings release. eps_own, oi_own: this quarter's and the year-ago quarter's EPS and operating income without the listed items, the release's own reconciliation; ch, dn: words
    added to the margin and the packages note."""
    p = path(acc, "EX-99.1__*.rows.txt")
    quarter = f"Q{q} FY{fy % 100:02d}"
    src(sid, acc, f"FedEx {quarter} results (8-K exhibit 99.1, the press release of {release})", f"{quarter}: revenues, operating income, diluted EPS and shares, average daily "
        "package volumes at FedEx Express and FedEx Ground, the U.S. domestic package yield; the outlook")
    REL[(fy, q)], ACC[sid] = p, acc
    top, ex = dict(anchors=(HEAD,), until=EXPR), (EXPR, r"^Average Daily Package Volume")
    rv, t1 = row(p, r"Total Revenue", **top)
    oi, t2 = row(p, r"Total Operating Income( \(Loss\))?\d?", **top)
    eps, t3 = row(p, r"Diluted( \(Loss\))? Earnings( \(Loss\))? Per Share\d?", **top)
    sh, t4 = row(p, r"(Weighted Average (Diluted )?Common and )?Common Equivalent Shares", **top)
    y = r"^(YIELD|Yield \(Revenue Per Package\):)"
    dom, t5 = row(p, r"Total U\.S\. Domestic Package", ex, until=y)
    ip, t6 = row(p, r"Total International Export Package", ex, until=y)
    yl, t7 = row(p, r"U\.S\. Domestic Composite", (EXPR, r"^Average Daily Package Volume", y), until=GRND)
    gv, t8 = row(p, r"(Average Daily Package Volume \(000s\)|Total Average Daily Package Volume)", (GRND, r"^OPERATING STATISTICS"), until=FRT)
    assert 7000 < gv[0] < 14000 and 2400 < dom[0] < 3800 and 700 < ip[0] < 1200 and 15 < yl[0] < 22, (quarter, t5, t6, t7, t8)
    rows = {"revenue": t1, "operating_income": t2, "eps": t3, "shares": t4, "express_domestic": t5, "ip": t6, "yield": t7, "ground": t8}
    own = [own_row(p, oi_own[i], eps_own[i]) for i in (0, 1)]
    rows["eps_own"] = rows["oi_own"] = own
    r = {"rev_m": rv[0], "rev_prior_m": rv[1], "express_k": dom[0], "express_prior_k": dom[1], "ground_k": gv[0], "ground_prior_k": gv[1], "ip_k": ip[0], "ip_prior_k": ip[1],
         "yield_usd": yl[0], "yield_prior_usd": yl[1], "oi_m": float(oi_own[0]), "oi_prior_m": float(oi_own[1]), "eps_q": eps_own[0], "eps_q_prior": eps_own[1], "dil_sh_m": sh[0]}
    a, b = dom[0] + gv[0], dom[1] + gv[1]
    PR.append({
        "quarter": quarter, "fy": fy, "q": q, "published": SOURCES[sid]["published"], "source": sid, "release": release, "release_time": SOURCES[sid]["filed"], "raw": r,
        "rows": rows, "sales_b": round(rv[0] / 1000, 3), "sales_pct": pct1(rv[1], rv[0]), "dom_pct": pct1(b, a), "ip_pct": pct1(ip[1], ip[0]), "yield_pct": pct1(yl[1], yl[0]),
        "opm": mg(oi_own[0], rv[0]), "opm_bp": round((mg(oi_own[0], rv[0]) - mg(oi_own[1], rv[1])) * 100, 1), "eps_q": eps_own[0], "eps_q_prior": eps_own[1], "diluted_shares_m": sh[0],
        "sales_note": f"revenues ${rv[0]:,.0f}M vs ${rv[1]:,.0f}M a year earlier",
        "dom_note": f"U.S. domestic packages a day {a:,.0f}K vs {b:,.0f}K (FedEx Express {dom[0]:,.0f}K vs {dom[1]:,.0f}K, FedEx Ground, its economy packages included, {gv[0]:,.0f}K vs {gv[1]:,.0f}K{dn})",
        "ip_note": f"International export packages (International Priority and Economy) a day {ip[0]:,.0f}K vs {ip[1]:,.0f}K",
        "yield_note": f"FedEx Express U.S. domestic revenue per package ${yl[0]:.2f} vs ${yl[1]:.2f}",
        "margin_note": f"operating income {fm(oi_own[0])} vs {fm(oi_own[1])}, the release's figures without the listed items (reported {fm(oi[0])} vs {fm(oi[1])}){ch}",
        "eps_note": f"diluted {f2(eps_own[0])} vs {f2(eps_own[1])} without the listed items, the release's own figures (reported {f2(eps[0])} vs {f2(eps[1])})",
        "next_print": NEXT[q], "source_title": SOURCES[sid]["title"], "ip_line": "International export", "oi_own": True})


prt("FX73", "0001193125-18-089170", 2018, 3, "March 20, 2018", (3.72, 2.30), (1107, 1103))
prt("FX74", "0001193125-18-196882", 2018, 4, "June 19, 2018", (5.91, 4.19), (1997, 1742))
prt("FX75", "0001193125-18-275289", 2019, 1, "September 17, 2018", (3.46, 2.51), (1192, 1090), RULES19)
prt("FX76", "0001193125-18-352112", 2019, 2, "December 18, 2018", (4.03, 3.18), (1328, 1237), RULES19)
prt("FX77", "0001193125-19-079639", 2019, 3, "March 19, 2019", (3.03, 3.72), (984, 964), RULES19)
prt("FX78", "0001193125-19-181200", 2019, 4, "June 25, 2019", (5.01, 5.91), (1716, 1845), RULES19)
prt("FX79", "0001193125-19-246880", 2020, 1, "September 17, 2019", (3.05, 3.46), (1048, 1192))
prt("FX80", "0001193125-19-316255", 2020, 2, "December 17, 2019", (2.51, 4.03), (684, 1328))
prt("FX81", "0001564590-20-011415", 2020, 3, "March 17, 2020", (1.41, 3.03), (483, 984))
prt("FX82", "0001564590-20-031270", 2020, 4, "June 30, 2020", (2.53, 5.01), (907, 1716))
prt("FX83", "0001564590-20-043607", 2021, 1, "September 15, 2020", (4.87, 3.05), (1639, 1048))
prt("FX84", "0001564590-20-057456", 2021, 2, "December 17, 2020", (4.83, 2.51), (1513, 684))
prt("FX85", "0001564590-21-014163", 2021, 3, "March 18, 2021", (3.47, 1.41), (1064, 483))
prt("FX86", "0001564590-21-034278", 2021, 4, "June 24, 2021", (5.01, 2.53), (1967, 907))
prt("FX87", "0001564590-21-048478", 2022, 1, "September 21, 2021", (4.37, 4.87), (1494, 1639), dn=DAYS22)
prt("FX88", "0001564590-21-060575", 2022, 2, "December 16, 2021", (4.83, 4.83), (1675, 1513), dn=DAYS22)
quote(REL[(2019, 1)], "new pension accounting rules are now in effect and fiscal 2018 results have been recast to reflect application of the new rules. The new rules have no effect on net income or earnings per share.")
quote(REL[(2018, 3)], "1 - | Operating statistics include only the operations of FedEx Ground (including FedEx SmartPost).")
for k_ in ((2022, 1), (2022, 2)):
    quote(REL[k_], "volumes are calculated on a 7-day-per-week basis. Prior year statistical information has been revised to conform to the current year "
          "presentation.")
# each year-ago figure against that quarter's own release; every difference is printed (the signals compare within one release)
byq = {(p["fy"], p["q"]): p for p in PR}
for (fy, q), p in byq.items():
    o = byq.get((fy - 1, q))
    if o and p["source"] not in BASE["sources"]:
        for a_, b_ in (("rev_prior_m", "rev_m"), ("express_prior_k", "express_k"), ("ip_prior_k", "ip_k"), ("yield_prior_usd", "yield_usd"), ("ground_prior_k", "ground_k"), ("oi_prior_m", "oi_m"), ("eps_q_prior", "eps_q")):
            if p["raw"][a_] != o["raw"][b_]:
                print("year-ago figure differs from its own release:", p["quarter"], a_, p["raw"][a_], o["raw"][b_])
        assert p["raw"]["rev_prior_m"] == o["raw"]["rev_m"], (fy, q)

# ── a Q4 release's full year: it extends the history until the 10-K ('fy_actual'), at the release's own reconciliation without the listed items ──
Q4X = {2018: (15.31, 5725, "2018 $15.31, the release's non-GAAP measure without the $4.22 benefit of remeasured deferred taxes (Tax Cuts and Jobs Act), the FedEx Supply Chain impairments, TNT Express "
              "integration expenses, legal matters and the year-end pension remeasurement (GAAP $16.79)"),
       2019: (15.52, 5220, "2019 $15.52, the release's non-GAAP measure without the year-end pension remeasurement, TNT Express integration expenses, business realignment costs and a legal matter (GAAP $2.03)"),
       2020: (9.50, 3122, "2020 $9.50, the release's non-GAAP measure without the year-end pension remeasurement, the goodwill and other impairments and TNT Express integration expenses (GAAP $4.90)"),
       2021: (18.17, 6183, "2021 $18.17, the release's non-GAAP measure without the pension remeasurements, the loss on debt extinguishment, TNT Express integration expenses and business realignment costs "
              "(GAAP $19.45)")}
SEGS = ("FedEx Express segment", "FedEx Ground segment", "FedEx Freight segment", "FedEx Services segment", "Other and eliminations")
SEGTAB, CHG = {}, {}
item = lambda pre: f"the listed items of ${pre:,.0f}M" if pre > 0 else f"the listed items, a net gain of ${-pre:,.0f}M"
plus = lambda pre: (" + " if pre > 0 else " less ") + item(pre)
for fy, (eps, oi_x, note) in Q4X.items():
    p, z = REL[(fy, 4)], dict(anchors=(HEAD,), until=EXPR, at=(4, 5))
    g = lambda l: row(p, l, **z)[0]
    rv, oi, pt = g("Total Revenue"), g(r"Total Operating Income( \(Loss\))?\d?"), g(r"(Pretax Income( \(Loss\))?|Pretax \(Loss\) Income|(\(Loss\) )?Income (\(Loss\) )?Before Income Taxes)\d?")
    tx, ni = g(r"Provision for Income Taxes( \(Benefit\))?\d?"), g(r"Net( \(Loss\))? Income( \(Loss\))?\d?")
    sh, ep = g(r"(Weighted Average (Diluted )?Common and )?Common Equivalent Shares"), g(r"Diluted( \(Loss\))? Earnings( \(Loss\))? Per Share\d?")
    qrow = own_row(p, oi_x, eps)
    tx_x, ni_x = (num(x) for x in cells_of(qrow)[-3:-1])
    pre, net = (tx_x - tx[0]) + (ni_x - ni[0]), ni_x - ni[0]
    assert abs(eps - ep[0] - net / sh[0]) < 0.05 and abs(pt[0] - tx[0] - ni[0]) < 1.5, (fy, pre, net)
    CHG[fy] = (pre, net)
    lab, s = f"FY{fy % 100:02d}", byq[(fy, 4)]["source"]
    byq[(fy, 4)]["fy_actual"] = {
        "fy": fy, "fy_label": lab, "eps": eps, "revenue_usd_b": round(rv[0] / 1000, 3), "diluted_shares_m": sh[0], "sales_growth": pct1(rv[1], rv[0]), "margin": mg(oi_x, rv[0]),
        "margin_note": f"{lab} operating income ${oi_x:,.0f}M / revenues ${rv[0]:,.0f}M, the release's figure without the listed items (reported ${oi[0]:,.0f}M) ({s}, the Q4 {lab} release)",
        "pretax_margin": mg(pt[0] + pre, rv[0]), "pretax_note": f"{lab} pre-tax income ${pt[0]:,.0f}M{plus(pre)} / revenues ${rv[0]:,.0f}M ({s})", "tax_rate": round(tx_x / (pt[0] + pre), 4),
        "tax_note": f"{lab} provision for income taxes and pre-tax income, both without the listed items (${tx_x:,.0f}M and ${pt[0] + pre:,.0f}M; {s})", "note": note}
    SEGTAB[fy] = [(n, row(p, re.escape(n) + r"\d?", (HEAD, r"^Revenue:"), r"^Total Revenue", at=(4, 5))[0]) for n in SEGS]
    assert abs(sum(x[1][0] for x in SEGTAB[fy]) - rv[0]) < 1.5, fy
# the Q4 FY18 release prints fiscal 2017 without its one-off items alone ($12.09): the recurring amortization that the $12.30 of June 2017 also left out stays in
own_row(REL[(2018, 4)], 5401, 12.09)
byq[(2018, 4)]["fy_actual"]["prior_eps"] = {"fy": 2017, "eps": 12.09, "was": 11.07, "note": "2017 $12.09, the release's non-GAAP measure without TNT Express integration expenses, legal matters and the year-end "
                                            "pension remeasurement, recurring amortization left in (GAAP $11.07)"}
own_row(REL[(2019, 4)], 5137, 15.31), own_row(REL[(2020, 4)], 5220, 15.52), own_row(REL[(2021, 4)], 3122, 9.50)

# ── the history vintages: four 10-Ks and the recast 8-K of September 6, 2018 ──
TENK = {2018: ("FX89", "0001564590-18-016877"), 2019: ("FX90", "0001564590-19-025065"), 2020: ("FX91", "0001564590-20-032775"), 2021: ("FX92", "0001564590-21-037031")}
RECAST = ("FX93", "0001193125-18-268251")
# the company's figures without one-off items, each from the latest filing that prints it by the 10-K's date (2009-2016: the earlier vintages' own)
OWN = {2018: {2017: (12.09, "FX74"), 2018: (15.31, "FX74")}, 2019: {2017: (12.09, "FX74"), 2018: (15.31, "FX78"), 2019: (15.52, "FX78")}}
OWN[2020] = {2017: (12.09, "FX74"), 2018: (15.31, "FX78"), 2019: (15.52, "FX82"), 2020: (9.50, "FX82")}
OWN[2021] = {2017: (12.09, "FX74"), 2018: (15.31, "FX78"), 2019: (15.52, "FX82"), 2020: (9.50, "FX86"), 2021: (18.17, "FX86")}
RQ = {"FX74": "FY18", "FX78": "FY19", "FX82": "FY20", "FX86": "FY21"}
OWN_NOTE = {2017: "2017 $12.09 without TNT Express integration expenses, legal matters and the year-end pension remeasurement, recurring amortization left in (GAAP $11.07), from the Q4 {} release",
            2018: "2018 $15.31 without the $4.22 benefit of remeasured deferred taxes (Tax Cuts and Jobs Act), the FedEx Supply Chain impairments, TNT Express integration expenses, legal matters and the "
                  "year-end pension remeasurement (GAAP $16.79), from the Q4 {} release",
            2019: "2019 $15.52 without the year-end pension remeasurement, TNT Express integration expenses, business realignment costs and a legal matter (GAAP $2.03), from the Q4 {} release",
            2020: "2020 $9.50 without the year-end pension remeasurement, the goodwill and other impairments and TNT Express integration expenses (GAAP $4.90), from the Q4 {} release",
            2021: "2021 $18.17 without the pension remeasurements, the loss on debt extinguishment, TNT Express integration expenses and business realignment costs (GAAP $19.45), from the Q4 {} release"}
OLD_NOTES = {n[0]: n[1] for n in BASE["history_vintages"][-1]["eps_notes"] if n[0] and n[0] != 2017}
REST = BASE["history_vintages"][-1]["eps_notes"][-1]
assert REST[0] is None and "2010" in REST[1]
_div = lambda d, q, more="": f"On {d}, our Board of Directors declared a quarterly dividend of ${q:.2f} per share of common stock{more}."
DIVQ = {2018: (0.65, _div("June 11, 2018", 0.65, ", an increase of $0.15 per share from the prior quarter’s dividend")), 2019: (0.65, _div("June 10, 2019", 0.65)),
        2020: (0.65, _div("June 15, 2020", 0.65)), 2021: (0.75, _div("June 14, 2021", 0.75))}
LEAD = {y: "FedEx provides a broad portfolio of transportation, e-commerce and business services through companies competing collectively, operating independently and managed collaboratively, "
           "under the respected FedEx brand." for y in (2018, 2019, 2020)}
LEAD[2021] = ("FedEx provides a broad portfolio of transportation, e-commerce and business services through operating companies competing collectively, operating collaboratively and innovating "
              "digitally, under the respected FedEx brand.")
EC = {2018: "E-commerce continues to be a catalyst for the other trends below and is a vital growth engine for businesses, as the internet is increasingly being used to purchase goods and services.",
      2020: "Residential e-commerce is the fastest growing area of our business, as the internet is increasingly being used to purchase goods and services.",
      2021: "The acceleration of trends experienced in 2021 in response to the COVID-19 pandemic highlights the importance of our ongoing strategic e-commerce initiatives"}
EC[2019] = EC[2018]
AMZN = {2018: "some high volume package shippers, such as Amazon.com, are developing and implementing in-house delivery capabilities and utilizing independent contractors for deliveries, which could in "
              "turn reduce our revenues and market share.",
        2019: "Moreover, if customers, such as Amazon.com, further develop or expand internal capabilities for the services we provide, it will reduce our revenue and could negatively impact our financial "
              "condition and results of operations."}
AMZN[2020] = ("Moreover, if high-volume package shippers further develop or expand internal capabilities for the services we provide, it may reduce our revenue and could negatively impact our financial condition "
              "and results of operations.")
AMZN[2021] = AMZN[2020]
EVQ = {2019: "FedEx Express expects to add 1,000 Chanje V8100 electric delivery vehicles to its fleet by the end of 2020.",
       2020: "FedEx Express is adding 1,000 Chanje V8100 electric delivery vehicles to its fleet.", 2021: "In 2021 FedEx Express agreed to purchase 500 electric vehicles from General Motors’ BrightDrop"}
PRICE_N = 0
QEND = {1: (6, 8), 2: (9, 11), 3: (12, 2), 4: (3, 5)}


def price_check(p):
    """Each fiscal quarter's high and low in the 10-K against the price series as traded (the 10-Ks print no such table after fiscal 2018)."""
    global PRICE_N
    yr, k = None, retro_tool.split_factor(chart, CUT)
    for l in text(p)[1]:
        m = re.match(r"Fiscal Year Ended May 31, (\d{4})$", l, re.I)
        yr = int(m.group(1)) if m else yr
        c = cells_of(l)
        m = re.fullmatch(r"(First|Second|Third|Fourth) Quarter", c[0], re.I)
        if m and yr and len(c) >= 3 and NUM.match(c[1]) and NUM.match(c[2]) and 80 < num(c[2]) < num(c[1]) < 400:
            a, b = QEND[["first", "second", "third", "fourth"].index(m.group(1).lower()) + 1]
            lo, hi = f"{yr - 1 if a >= 6 else yr}-{a:02d}-01", f"{yr - 1 if b >= 6 else yr}-{b:02d}-31"
            days = [d for d in TDAYS if lo <= d <= hi]
            h_, l_ = max(PX[d][0] for d in days) * k, min(PX[d][1] for d in days) * k
            assert max(abs(h_ / num(c[1]) - 1), abs(l_ / num(c[2]) - 1)) < 0.012, (yr, c, h_, l_)
            PRICE_N += 1


def recast_vintage():
    """The 8-K of September 6, 2018 recasts fiscal 2017 and 2018 for the pension presentation rules of fiscal 2019: operating income moves, EPS does not. A vintage from its own day (a
    recast 8-K that moves a consolidated figure); its margin is the 7.8% that the Q4 FY18 release prints on those rules without the listed items."""
    sid, acc = RECAST
    p, v = path(acc, "EX-99.1__*.rows.txt"), copy.deepcopy(V[-1])
    src(sid, acc, "FedEx 8-K: fiscal 2017 and 2018 results recast for new pension accounting rules (exhibit 99.1)", "fiscal 2018 operating income as recast; the history vintage of the recast")
    y18, y17 = r"^For the Year Ended May 31, 2018", r"^For the Year Ended May 31, 2017"
    oi = row(p, r"Operating Income \(Loss\)", (y18,), y17, at=(5,))[0][0]
    ep = row(p, "Diluted Earnings per Common Share", (y18,), y17, at=(1,))[0][0]
    assert (oi, ep) == (4272, 16.79)
    quote(REL[(2018, 4)], "Recast non-GAAP measure7 | 7.8%")
    rv = v["revenue_usd_b"]["2018"] * 1000
    v.update(published=SOURCES[sid]["published"], sources=[sid] + v["sources"], prev_fy_op_margin=7.8,
             prev_fy_op_margin_note=f"FY18 operating margin on the pension presentation rules of fiscal 2019, without the listed items (the Q4 FY18 release's recast figure; {mg(oi, rv):.2f}% with them: "
                                    f"operating income ${oi:,.0f}M as recast, 8-K of 2018-09-06, / revenues ${rv:,.0f}M)")
    V.append(v)


for fy, (sid, acc) in TENK.items():
    if fy == 2019:
        recast_vintage()
    p, prev = path(acc, "10-K__*.rows.txt"), V[-1]
    src(sid, acc, f"FedEx Corporation 10-K for fiscal {fy}", f"history vintage FY{fy}; cash flow, dividend; the 'why'")
    price_check(p)
    inc, CF = r"^CONSOLIDATED STATEMENTS OF INCOME$", r"^CONSOLIDATED STATEMENTS OF CASH FLOWS$"
    n = 5 if fy < 2021 else 3                                                       # the FY2021 10-K omits the five-year table: its statements give three years
    at = tuple(range(1, n + 1))
    if n == 5:
        sel = r"^" + r" \| ".join(rf"{y} ?(\(\d\))*" for y in range(fy, fy - 5, -1)) + "$"
        five = dict(anchors=(r"^SELECTED FINANCIAL DATA$", sel), at=at)
        shz, dil = dict(five, label="Average common and common equivalent shares outstanding"), "Diluted"
    else:
        quote(p, "The information required by Item 301 and Item 302 of Regulation S-K has been omitted as we have elected to early adopt the changes to Item 301 and Item 302 of Regulation S-K")
        five = dict(anchors=(inc,), at=at)
        shz, dil = dict(anchors=(r"^NOTE 12: COMPUTATION OF EARNINGS PER SHARE$", r"^2021 \| 2020 \| 2019$"), at=at, label="Weighted-average diluted shares"), "Diluted earnings per common share"
    rev = row(p, "Revenues?", **five)[0]
    oi = row(p, r"Operating income(\(\d\))?", **five)[0]
    pt = row(p, r"Income before income taxes", **five)[0]
    ep = row(p, dil, **five)[0]
    sh = row(p, shz.pop("label"), **shz)[0]
    assert ep == [2.03 if y == 2019 else {2014: 7.48, 2015: 3.65, 2016: 6.51, 2017: 11.07, 2018: 16.79, 2020: 4.90, 2021: 19.45}[y] for y in range(fy, fy - n, -1)], (fy, ep)
    new = {}
    for name, vals in (("eps_normalized", ep), ("revenue_usd_b", [round(x / 1000, 3) for x in rev]), ("diluted_shares_m", sh)):
        d = {y: prev[name][str(y)] for y in range(fy - 9, fy - n + 1)}             # older years: the latest 10-K that reports them, already in the vintage before
        d.update({fy - i: v for i, v in enumerate(vals)})
        new[name] = d
        if name != "eps_normalized":                                                # no 10-K restates an earlier year's revenues or shares
            assert all(d[y] == prev[name][str(y)] for y in range(fy - n + 1, fy)), (fy, name)
    ids = {k: {**{y: prev[k][str(y)] for y in range(fy - 9, fy - n + 1)}, **{fy - i: sid for i in range(n)}} for k in ("eps_sources", "revenue_sources", "shares_sources")}
    for y in range(fy - 9, fy + 1):                                                 # a company figure without one-off items stands where a filing prints it
        if y in OWN[fy]:
            new["eps_normalized"][y], ids["eps_sources"][y] = OWN[fy][y]
        elif y in OLD_NOTES:
            new["eps_normalized"][y], ids["eps_sources"][y] = prev["eps_normalized"][str(y)], prev["eps_sources"][str(y)]
    keep = lambda d: {str(y): v for y, v in sorted(d.items())}
    tax = row(p, r"Provision for income taxes( \(benefit\))?", (inc,), at=(1,))[0][0]
    cfo, cx, dv = (row(p, l, (CF,), at=(1,))[0][0] for l in ("Cash provided by operating activities", "Capital expenditures", "Dividends paid"))
    lab, rv, op = f"FY{fy % 100:02d}", rev[0], Q4X[fy][1]
    pre, net = CHG[fy]
    notes = [[y, OWN_NOTE[y].format(RQ[OWN[fy][y][1]])] if y in OWN[fy] else [y, OLD_NOTES[y]] for y in range(fy - 9, fy + 1) if y in OWN[fy] or y in OLD_NOTES]
    if fy - 9 <= 2010:
        notes.append(REST)
    else:
        assert len(notes) == 10, fy                                                 # every year of the ten stands at the company's own figure
    dq, dq_t = DIVQ[fy]
    quote(p, dq_t), quote(p, LEAD[fy])
    cyc = quote(p, "The transportation industry is highly cyclical and especially susceptible to trends in economic activity.")
    assert not re.search(r"crypto|bitcoin|digital currenc", text(p)[0], re.I), fy
    segs = [[k.replace(" segment", ""), round(c[0] / 1000, 3), pct1(c[1], c[0]) if c[1] > 0 else None] for k, c in SEGTAB[fy]]
    q4 = byq[(fy, 4)]
    used = {*ids["eps_sources"].values(), *ids["revenue_sources"].values(), *ids["shares_sources"].values()} - {sid}
    V.append({
        "published": SOURCES[sid]["published"], "sources": [sid] + sorted(used, key=lambda s: -int(s[2:])), "company": "FedEx Corporation", "exchange": "NYSE", "symbol": "FDX",
        "business_line": prev["business_line"], "fy_label": lab, "fiscal_year_ends": {str(y): f"{y}-05-31" for y in range(fy - 9, fy + 1)},
        "eps_normalized": keep(new["eps_normalized"]), "eps_sources": keep(ids["eps_sources"]), "eps_excluded": {},
        "revenue_usd_b": keep(new["revenue_usd_b"]), "revenue_sources": keep(ids["revenue_sources"]), "diluted_shares_m": keep(new["diluted_shares_m"]), "shares_sources": keep(ids["shares_sources"]),
        "shares_note": prev["shares_note"] if fy < 2021 else prev["shares_note"].replace("selected financial data)", "selected financial data to fiscal 2018, then the FY2021 10-K's note on earnings per share)"),
        "normalization": prev["normalization"], "eps_notes": notes, "pe_window_start": None,
        "prev_fy_op_margin": mg(op, rv), "prev_fy_op_margin_note": f"{lab} operating income ${op:,.0f}M / revenues ${rv:,.0f}M, the Q4 {lab} release's figure without the listed items (reported ${oi[0]:,.0f}M, FY{fy} 10-K)",
        "check_pretax_margin": mg(pt[0] + pre, rv), "check_pretax_note": f"{lab} income before income taxes ${pt[0]:,.0f}M{plus(pre)} (the Q4 {lab} release) / revenues ${rv:,.0f}M (FY{fy} 10-K)",
        "tax_rate": round((tax + pre - net) / (pt[0] + pre), 4),
        "tax_note": f"{lab} provision for income taxes and income before income taxes, both without the listed items (${tax + pre - net:,.0f}M and ${pt[0] + pre:,.0f}M) (FY{fy} 10-K, the Q4 {lab} release)",
        "prev_fy_sales_growth": pct1(rev[1], rv), "dividend_annual": round(dq * 4, 2), "dividend_note": f"${dq:.2f} a quarter, ${dq * 4:.2f} a year: '{dq_t}' (FY{fy} 10-K)",
        "fcf_label": lab, "fcf_b": round((cfo + cx) / 1000, 3), "fcf_note": f"cash provided by operating activities ${cfo:,.0f}M less capital expenditures ${-cx:,.0f}M (FY{fy} 10-K)",
        "cash_return_text": f"dividends paid ${-dv:,.0f}M in {lab} (FY{fy} 10-K's statement of cash flows)",
        "groups": segs, "groups_basis": f"{lab} segment revenues, other businesses and eliminations as one line (the Q4 {lab} release's table, {q4['published']})",
        "margin_signal_name": prev["margin_signal_name"], "kind": "CYCLICAL", "kind_text": prev["kind_text"],
        "why": f"'{LEAD[fy]}' '{cyc}' (the FY{fy} 10-K's own words: its risk factors call the industry highly cyclical, so CYCLICAL, the CB rule)",
        "ecommerce_quote": quote(p, EC[fy]), "shipper_quote": quote(p, AMZN[fy])})
    if fy in EVQ:
        V[-1]["ev_quote"] = quote(p, EVQ[fy])
    a = q4["fy_actual"]
    assert (a["eps"], a["revenue_usd_b"], a["diluted_shares_m"], a["margin"], a["tax_rate"], a["pretax_margin"]) == (
        new["eps_normalized"][fy], round(rv / 1000, 3), sh[0], mg(op, rv), V[-1]["tax_rate"], V[-1]["check_pretax_margin"]), (fy, a, V[-1]["tax_rate"])
    assert all(len(V[-1][k]) == 10 for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"))
assert V[-1]["shares_note"] != V[-2]["shares_note"]


# ── EPS ranges: fiscal-year figures without one-off items alone (the ACN rule for a guide given with and without them) ──
doc = lambda sid: SOURCES[sid]["title"].split(" results")[0].replace("FedEx ", "") + " release"


def eguide(fy, sid, s, lo, hi):
    p = path(ACC[sid], "EX-99.1__*.rows.txt")
    assert f"{lo:.2f}" in s and f"{hi:.2f}" in s
    EG.append({"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc(sid), "quote": quote(p, s), "eps_guide": [lo, hi]})


eguide(2018, "FX73", "The fiscal 2018 earnings forecast before year-end MTM pension accounting adjustments and excluding the estimate of the remeasurement of the company’s net U.S. deferred tax liability, "
       "expenses related to TNT Express integration and certain first quarter FedEx Trade Networks legal matters is now $15.00 to $15.40 per diluted share.", 15.00, 15.40)
eguide(2019, "FX74", "Earnings of $17.00 to $17.60 per diluted share before year-end MTM retirement plan accounting adjustments and excluding TNT Express integration expenses", 17.00, 17.60)
eguide(2019, "FX75", "Earnings of $17.20 to $17.80 per diluted share before year-end MTM retirement plan accounting adjustments and excluding TNT Express integration expenses", 17.20, 17.80)
eguide(2019, "FX76", "Earnings of $15.50 to $16.60 per diluted share before year-end MTM retirement plan accounting adjustments and excluding TNT Express integration expenses, charges related to a FedEx Ground "
       "legal matter, charges associated with the voluntary employee buyout program", 15.50, 16.60)
eguide(2019, "FX77", "Earnings of $15.10 to $15.90 per diluted share before year-end MTM retirement plan accounting adjustments and excluding TNT Express integration expenses, costs related to a FedEx Ground "
       "legal matter, costs associated with business realignment activities", 15.10, 15.90)
eguide(2020, "FX79", "earnings of $11.00 to $13.00 per diluted share before the year-end MTM retirement plan accounting adjustment and excluding TNT Express integration expenses.", 11.00, 13.00)
eguide(2020, "FX80", "earnings of $10.25 to $11.50 per diluted share before the year-end MTM retirement plan accounting adjustment and excluding TNT Express integration expenses and aircraft impairment "
       "charges.", 10.25, 11.50)
eguide(2021, "FX85", "Earnings of $17.60 to $18.20 per diluted share before (i) the year-end MTM retirement plan accounting adjustment and (ii) debt refinancing costs that may be incurred and excluding (iii) TNT "
       "Express integration expenses; (iv) costs associated with business realignment activities", 17.60, 18.20)
eguide(2022, "FX86", "Earnings per diluted share of $20.50 to $21.50 before the MTM retirement plan accounting adjustments and excluding estimated TNT Express integration expenses and costs associated with "
       "business realignment activities", 20.50, 21.50)
eguide(2022, "FX87", "Earnings per diluted share of $19.75 to $21.00 before the MTM retirement plan accounting adjustments and excluding estimated TNT Express integration expenses and costs associated with "
       "business realignment activities", 19.75, 21.00)
eguide(2022, "FX88", "Earnings per diluted share of $20.50 to $21.50 before (i) the year-end MTM retirement plans accounting adjustment, and excluding (ii) estimated TNT Express integration expenses, (iii) "
       "estimated costs associated with business realignment activities", 20.50, 21.50)


# ── fiscal-year guides of revenue growth and of the operating margin (without the listed items, against the 7.8% the company gives on the same basis), and statements about the EPS forecast ──
def guide(fy, sid, s, **kw):
    p = path(ACC[sid], "EX-99.1__*.rows.txt")
    for k in ("margin_quote", "base_quote"):
        if k in kw:
            quote(p, kw[k])
    GD.append({"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc(sid), "quote": quote(p, s), **kw})


M85 = "Operating margin of approximately 8.5% excluding TNT Express integration expenses"
quote(REL[(2018, 4)], "(compared to a recast fiscal 2018 operating margin of 7.8% excluding TNT Express integration expenses and FedEx Supply Chain goodwill and other asset impairment charges)")
quote(REL[(2019, 1)], "FedEx has increased its fiscal 2019 earnings per share outlook and reaffirms its other financial targets for the year")
for sid in ("FX74", "FX75"):
    guide(2019, sid, "Revenue growth of approximately 9%", rev_growth=[9.0, 9.0], op_margin=8.5, op_margin_base=7.8, margin_quote=M85)
guide(2020, "FX78", "A mid-single-digit percentage point decline in diluted earnings per share prior to the year-end MTM retirement plan accounting adjustment and excluding estimated TNT Express integration "
      "expenses compared with fiscal 2019’s adjusted earnings of $15.52 per diluted share", eps_status="words")
guide(2020, "FX81", "We are suspending our fiscal 2020 earnings forecast for our consolidated and segment results due to the uncertainty caused by the coronavirus pandemic", eps_status="suspended")
guide(2021, "FX82", "FedEx is not providing an earnings forecast for fiscal 2021 as the timing and pace of an economic recovery are uncertain", eps_status="none")
for sid in ("FX83", "FX84"):
    guide(2021, sid, "FedEx is not providing an earnings forecast for fiscal 2021", eps_status="none")

# no 10-K or 10-Q of the range states a fiscal-year EPS range or a new dividend rate before the 10-K that gives it
for p in glob.glob(os.path.join(SP, "ten[kq]", "*", "10-[KQ]__*.rows.txt")):
    assert not re.search(r"(earnings|EPS)[^.]{0,120}\$ ?\d+\.\d\d (to|and) \$?\d+\.\d\d per diluted share", text(p)[0]), p
for p in glob.glob(os.path.join(SP, "eightk", "*", "*.rows.txt")):
    assert not re.search(r"declared a quarterly dividend|quarterly (cash )?dividend of \$", text(p)[0]), p
for k_ in LISTS:
    facts[k_].sort(key=lambda x: x["published"])
    assert facts[k_][:len(BASE[k_])] == BASE[k_], k_
assert all(s["published"] <= CUT for s in SOURCES.values()) and all(SOURCES[k] == v for k, v in BASE["sources"].items())
facts["_doc"] = BASE["_doc"].replace("gen_fdx_2010.py (2010-2013) and gen_fdx_2014.py (2014-2017) from", "gen_fdx_2010.py (2010-2013), gen_fdx_2014.py (2014-2017) and gen_fdx_2018.py (2018-2021) from")
assert "gen_fdx_2018" in facts["_doc"]
with open(A.out or SHEET, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = os.path.join(SP, "checklist_fdx_2018.json")
json.dump(CHECK, open(ck, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"{len(V)} vintages, {len(PR)} prints, {len(EG)} EPS guides, {len(GD)} other guides, {len(SOURCES)} sources; {sum(len(v) for v in CHECK.values())} quotes in {ck}; {PRICE_N} quarterly high-low pairs match")
for p in PR[len(BASE["prints"]):]:
    print(p["quarter"], p["published"], p["sales_pct"], p["dom_pct"], p["ip_pct"], p["yield_pct"], p["opm"], p["opm_bp"], p["eps_q"], p["eps_q_prior"], p["margin_note"][:60])
for v in V[len(BASE["history_vintages"]):]:
    print(v["published"], v["eps_normalized"], v["prev_fy_op_margin"], v["check_pretax_margin"], v["tax_rate"], v["dividend_annual"], v["fcf_b"], v["groups"], v["sources"])
for g in EG[len(BASE["eps_guides"]):] + GD:
    print(g["published"], g["fy"], {k: x for k, x in g.items() if k in ("eps_guide", "rev_growth", "op_margin", "op_margin_base", "eps_status")})
