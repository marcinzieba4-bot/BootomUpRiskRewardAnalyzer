#!/usr/bin/env python3
"""Extend retro/facts/FDX.json to 2022-2026 from FedEx Corporation's own filings. The sheet of gen_fdx.py, gen_fdx_2010.py, gen_fdx_2014.py and gen_fdx_2018.py (every
fact published by 2021-12-31) is the base: its hash is asserted, so no earlier fact can change, and later entries already in the sheet are dropped and generated again.

Every raw figure is read from its own filing by row label and position (percent columns are never read as figures); every rate, margin, change and range is computed;
every quoted sentence is asserted word for word in its own filing and written with the rows to the verbatim checklist. The downloads (keep them outside the repo):

    python3 retro/tools/edgar.py index 1048911 <dir>
    python3 retro/tools/edgar.py fetch 1048911 <dir> --from 2021-09-01 --to 2026-12-18 --forms 10-K 10-K/A 8-K 8-K/A 10-Q

    python3 -I retro/generators/fdx/gen_fdx_2022.py --filings <dir>
    python3 -I retro/tools/verbatim.py <dir>/checklist_fdx_2022.json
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

ET, BASE_CUT, CUT, CIK = ZoneInfo("America/New_York"), "2021-12-31", "2026-12-18", 1048911
SHEET = os.path.join(REPO, "retro", "facts", "FDX.json")
BASE_SHA = "c55ba003fd8a4ec83f2b8c32fae51b22194c40a00935d7d3394e23dc16017b5a"   # sha256 of the 2008-2021 facts (canonical JSON)
LISTS = ("history_vintages", "prints", "guides", "eps_guides", "quarter_guides", "dividends", "events", "company_names", "listings", "splits")
facts = json.load(open(SHEET, encoding="utf-8"))
facts.pop("distributions", None)                       # a key of this range
facts["sources"] = {k: v for k, v in facts["sources"].items() if v["published"] <= BASE_CUT}
for k_ in LISTS:
    facts[k_] = [x for x in facts[k_] if x["published"] <= BASE_CUT]
_h = hashlib.sha256(json.dumps({k: v for k, v in facts.items() if k != "_doc"}, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
assert _h == BASE_SHA, ("the 2008-2021 facts differ from gen_fdx_2018.py's sheet", _h)
BASE = copy.deepcopy(facts)
facts["distributions"] = []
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
HEAD = r"^FEDEX CORP\. FINANCIAL HIGHLIGHTS"
EXPR, GRND, FRT = r"^FEDEX EXPRESS SEGMENT FINANCIAL", r"^FEDEX GROUND SEGMENT FINANCIAL", r"^FEDEX FREIGHT SEGMENT FINANCIAL"
FEC = r"^FEDERAL EXPRESS SEGMENT FINANCIAL"
REL, ACC, OWNROWS = {}, {}, {}
FN = r"(\(\d\)|\d)?"                                         # a footnote mark after a row's label


def release_path(acc):
    hits = glob.glob(os.path.join(SP, "*", acc, "EX-99__*.rows.txt")) or [path(acc, "EX-99.1__*.rows.txt")]
    assert len(hits) == 1, hits
    return hits[0]


def own_rows(p):
    """The release's consolidated reconciliation rows 'Non-GAAP measure' in order: operating income, margin, tax, net income, diluted EPS. A Q4 release prints quarter, year, year-ago quarter,
    year before; any other the quarter and its year-ago quarter."""
    out = []
    for l in text(p)[1]:
        c = cells_of(l)
        if re.fullmatch(r"Non-GAAP measure\d?", c[0]) and len(c) == 6:
            quote(p, l)
            oi, tx, ni, ep = (num(c[k]) for k in (1, 3, 4, 5))
            out.append({"oi": oi, "tax": tx, "ni": ni, "eps": ep, "row": l})
    return out


def prt(sid, acc, fy, q, release, scope, calendar=False):
    """One earnings release. scope: 'express' while the release prints FedEx Express and FedEx Ground apart, 'federal' from the merged Federal Express segment on, 'split' once that segment is split in two."""
    p = release_path(acc)
    quarter = f"Q{q} {fy}" if calendar else f"Q{q} FY{fy % 100:02d}"
    src(sid, acc, f"FedEx {quarter} results (8-K exhibit 99.1, the press release of {release})", f"{quarter}: revenues, operating income, diluted EPS and shares, average daily "
        "package volumes and yields; the outlook")
    REL[(fy, q, calendar)], ACC[sid] = p, acc
    own = OWNROWS[sid] = own_rows(p)
    assert len(own) == (4 if q == 4 else 2), (quarter, len(own))
    mine, prior = own[0], own[2 if q == 4 else 1]
    top = dict(anchors=(r"^CONDENSED CONSOLIDATED STATEMENTS OF INCOME" if calendar else HEAD,), until={"express": EXPR, "federal": FEC, "split": r"^CONDENSED CONSOLIDATED BALANCE"}[scope])
    rv, t1 = row(p, r"Total Revenue", **top)
    oi, t2 = row(p, r"Total Operating Income( \(Loss\))?" + FN, **top)
    eps, t3 = row(p, r"Continuing operations" if calendar else r"Diluted( \(Loss\))? Earnings( \(Loss\))? Per Share" + FN, **top)
    sh, t4 = row(p, r"(Weighted Average (Diluted )?Common and )?Common Equivalent Shares", **top)
    rows = {"revenue": t1, "operating_income": t2, "eps": t3, "shares": t4}
    if scope == "express":
        ex, y = (EXPR, r"^Average Daily Package Volume"), r"^Yield \(Revenue Per Package\):"
        dom, t5 = row(p, r"Total U\.S\. Domestic Package", ex, until=y)
        ip, t6 = row(p, r"Total International Export Package", ex, until=y)
        yl, t7 = row(p, r"U\.S\. Domestic Composite", (*ex, y), until=GRND)
        gv, t8 = row(p, r"Total Average Daily Package Volume", (GRND, r"^OPERATING STATISTICS"), until=FRT)
        rows.update(express_domestic=t5, ip=t6, ground=t8)
        rows["yield"] = t7
        note = (f"(FedEx Express {dom[0]:,.0f}K vs {dom[1]:,.0f}K, FedEx Ground, its economy packages included, {gv[0]:,.0f}K vs {gv[1]:,.0f}K)")
        yname, inote = "FedEx Express U.S. domestic revenue per package", "International export packages (International Priority and Economy) a day"
    else:
        # the merged segment prints one U.S. total and the two service levels that made up the old FedEx Express domestic line; the yield keeps that line's scope (their volume-weighted mean)
        start = (FEC,) if scope == "federal" else (r"^EXPRESS U\.S\. DOMESTIC SEGMENT", r"^PACKAGE STATISTICS")
        vol, yld = r"^(Average daily package volume \(ADV\)|Avg\. daily package volume \(ADV\))", r"^Revenue per package \(yield\)"
        pr, t5 = row(p, r"U\.S\. priority", (*start, vol), until=yld)
        de, t5b = row(p, r"U\.S\. deferred", (*start, vol), until=yld)
        tot, t8 = row(p, r"Total U\.S\. domestic ADV", (*start, vol), until=yld)
        yp, t7 = row(p, r"U\.S\. priority", (*start, vol, yld))
        yd, t7b = row(p, r"U\.S\. deferred", (*start, vol, yld))
        if scope == "federal":
            ip, t6 = row(p, r"Total international export ADV", (*start, vol), until=yld)
            rows["ip"] = t6
        else:                                                                          # no printed export total: the sum of the two lines it held
            i_ = (r"^EXPRESS INTERNATIONAL SEGMENT", r"^PACKAGE STATISTICS", vol)
            (a1, a2), t6 = row(p, r"International priority", i_, until=yld)
            (b1, b2), t6b = row(p, r"International economy", i_, until=yld)
            ip = [a1 + b1, a2 + b2]
            rows["ip"] = [t6, t6b]
        dom = [pr[i] + de[i] for i in (0, 1)]
        gv = [tot[i] - dom[i] for i in (0, 1)]
        yl = [round((pr[i] * yp[i] + de[i] * yd[i]) / dom[i], 2) for i in (0, 1)]
        rows.update(express_domestic=[t5, t5b], ground=t8)
        rows["yield"] = [t7, t7b]
        note = f"(priority and deferred services {dom[0]:,.0f}K vs {dom[1]:,.0f}K, ground services {gv[0]:,.0f}K vs {gv[1]:,.0f}K)"
        yname = "U.S. priority and deferred revenue per package, weighted by volume,"
        inote = "International export packages (International Priority and Economy) a day"
    assert 7000 < gv[0] < 14000 and 2300 < dom[0] < 3800 and 700 < ip[0] < 1300 and 18 < yl[0] < 28, (quarter, dom, gv, ip, yl)
    rows["eps_own"] = rows["oi_own"] = [mine["row"], prior["row"]]
    r = {"rev_m": rv[0], "rev_prior_m": rv[1], "express_k": dom[0], "express_prior_k": dom[1], "ground_k": gv[0], "ground_prior_k": gv[1], "ip_k": ip[0], "ip_prior_k": ip[1],
         "yield_usd": yl[0], "yield_prior_usd": yl[1], "oi_m": mine["oi"], "oi_prior_m": prior["oi"], "eps_q": mine["eps"], "eps_q_prior": prior["eps"], "dil_sh_m": sh[0]}
    a, b = dom[0] + gv[0], dom[1] + gv[1]
    of = " from continuing operations" if calendar else ""
    x = {
        "quarter": quarter, "fy": fy, "q": q, "published": SOURCES[sid]["published"], "source": sid, "release": release, "release_time": SOURCES[sid]["filed"], "raw": r,
        "rows": rows, "sales_b": round(rv[0] / 1000, 3), "sales_pct": pct1(rv[1], rv[0]), "dom_pct": pct1(b, a), "ip_pct": pct1(ip[1], ip[0]), "yield_pct": pct1(yl[1], yl[0]),
        "opm": mg(mine["oi"], rv[0]), "opm_bp": round((mg(mine["oi"], rv[0]) - mg(prior["oi"], rv[1])) * 100, 1), "eps_q": mine["eps"], "eps_q_prior": prior["eps"], "diluted_shares_m": sh[0],
        "sales_note": f"revenues{of} ${rv[0]:,.0f}M vs ${rv[1]:,.0f}M a year earlier",
        "dom_note": f"U.S. domestic packages a day {a:,.0f}K vs {b:,.0f}K {note}",
        "ip_note": f"{inote} {ip[0]:,.0f}K vs {ip[1]:,.0f}K",
        "yield_note": f"{yname} ${yl[0]:.2f} vs ${yl[1]:.2f}",
        "margin_note": f"operating income {fm(mine['oi'])} vs {fm(prior['oi'])}, the release's figures without the listed items (reported {fm(oi[0])} vs {fm(oi[1])})",
        "eps_note": f"diluted{of} {f2(mine['eps'])} vs {f2(prior['eps'])} without the listed items, the release's own figures (reported {f2(eps[0])} vs {f2(eps[1])})",
        "next_print": NEXT[q], "source_title": SOURCES[sid]["title"], "ip_line": "International export", "oi_own": True}
    if scope != "express":
        x["us_lines"] = "one total"
    PR.append(x)
    return x


prt("FX94", "0000950170-22-004091", 2022, 3, "March 17, 2022", "express")
prt("FX95", "0000950170-22-012036", 2022, 4, "June 23, 2022", "express")
prt("FX96", "0000950170-22-018764", 2023, 1, "September 22, 2022", "express")
prt("FX97", "0000950170-22-026826", 2023, 2, "December 20, 2022", "express")
prt("FX98", "0000950170-23-008463", 2023, 3, "March 16, 2023", "express")
prt("FX99", "0000950170-23-028931", 2023, 4, "June 20, 2023", "express")
prt("FX100", "0000950170-23-048991", 2024, 1, "September 20, 2023", "express")
prt("FX101", "0000950170-23-071485", 2024, 2, "December 19, 2023", "express")
prt("FX102", "0000950170-24-034726", 2024, 3, "March 21, 2024", "express")
prt("FX103", "0000950170-24-077290", 2024, 4, "June 25, 2024", "express")
prt("FX104", "0000950170-24-108098", 2025, 1, "September 19, 2024", "federal")
prt("FX105", "0000950170-24-138448", 2025, 2, "December 19, 2024", "federal")
prt("FX106", "0000950170-25-042661", 2025, 3, "March 20, 2025", "federal")
prt("FX107", "0001048911-25-000005", 2025, 4, "June 24, 2025", "federal")
prt("FX108", "0001048911-25-000042", 2026, 1, "September 18, 2025", "federal")
prt("FX109", "0001048911-25-000076", 2026, 2, "December 18, 2025", "federal")
prt("FX110", "0001048911-26-000010", 2026, 3, "March 19, 2026", "federal")
q4_26 = prt("FX111", "0001048911-26-000050", 2026, 4, "June 23, 2026", "federal")
q3_cal = prt("FX112", "0001048911-26-000128", 2026, 3, "October 28, 2026", "split", calendar=True)
# from June 1, 2026 the fiscal year ends on December 31: the Q4 FY26 release guides calendar 2026, and the next quarter reported on its own is July to September 2026
q4_26.update(guides_calendar=2026, next_label="Q3 2026", next_print="Q3 2026 print (the quarter to September, the first on the calendar-year basis)")
q3_cal.update(calendar=True, next_label="Q4 2026", next_print="Q4 2026 print (the quarter to December)")
# each year-ago figure against that quarter's own release; every difference is printed (the signals compare within one release)
byq = {(p["fy"], p["q"]): p for p in PR if not p.get("calendar")}
for (fy, q), p in byq.items():
    o = byq.get((fy - 1, q))
    if o and p["source"] not in BASE["sources"]:
        for a_, b_ in (("rev_prior_m", "rev_m"), ("express_prior_k", "express_k"), ("ip_prior_k", "ip_k"), ("yield_prior_usd", "yield_usd"), ("ground_prior_k", "ground_k"), ("oi_prior_m", "oi_m"), ("eps_q_prior", "eps_q")):
            if p["raw"][a_] != o["raw"][b_]:
                print("year-ago figure differs from its own release:", p["quarter"], a_, p["raw"][a_], o["raw"][b_])
        assert p["raw"]["rev_prior_m"] == o["raw"]["rev_m"], (fy, q)

# ── a Q4 release's full year: it extends the history until the 10-K ('fy_actual'), at the release's own reconciliation without the listed items ──
WITHOUT = {2022: "the pension remeasurements, business realignment costs, a FedEx Ground legal matter and TNT Express integration expenses (GAAP $14.33)",
           2023: "the year-end pension remeasurement, business optimization costs, goodwill and other asset impairments, business realignment costs and a FedEx Ground legal matter (GAAP $15.48)",
           2024: "the year-end pension remeasurement, business optimization costs, aircraft impairments, a remeasurement of state deferred taxes and a FedEx Ground legal matter (GAAP $17.21)",
           2025: "the year-end pension remeasurement, business optimization costs, regulatory and legal matters, FedEx Freight spin-off costs and aircraft impairments (GAAP $16.81)",
           2026: "the year-end pension remeasurement, FedEx Freight spin-off costs, business optimization costs, fiscal year change costs, aircraft impairments and a regulatory matter (GAAP $18.55)"}
OWN_EPS = {2022: 20.61, 2023: 14.96, 2024: 17.80, 2025: 18.19, 2026: 20.24}
SEG_A = ("FedEx Express segment", "FedEx Ground segment", "FedEx Freight segment", "FedEx Services segment", "Other and eliminations")
SEG_B = ("Federal Express segment", "FedEx Freight segment", "Other and eliminations")
SEGTAB, CHG, Q4OI, Q4NOTE = {}, {}, {}, {}
item = lambda pre: f"the listed items of ${pre:,.0f}M" if pre > 0 else f"the listed items, a net gain of ${-pre:,.0f}M"
plus = lambda pre: (" + " if pre > 0 else " less ") + item(pre)
for fy, why in WITHOUT.items():
    p, s = REL[(fy, 4, False)], byq[(fy, 4)]["source"]
    own, z = OWNROWS[s][1], dict(anchors=(HEAD,), until=EXPR if fy < 2025 else FEC, at=(4, 5))
    g = lambda l: row(p, l + FN, **z)[0]
    rv, oi, pt = g("Total Revenue"), g(r"Total Operating Income"), g(r"Income Before Income Taxes")
    tx, ni = g(r"Provision for Income Taxes"), g(r"Net Income")
    sh, ep = g(r"(Weighted Average (Diluted )?Common and )?Common Equivalent Shares"), g(r"Diluted Earnings Per Share")
    eps, oi_x, tx_x, ni_x = own["eps"], own["oi"], own["tax"], own["ni"]
    assert eps == OWN_EPS[fy] and f"GAAP ${ep[0]:.2f}" in why, (fy, eps, ep)
    if fy > 2022:                                                                        # the release prints the year before as its own Q4 release did
        assert OWNROWS[s][3]["eps"] == OWN_EPS[fy - 1], fy
    pre, net = (tx_x - tx[0]) + (ni_x - ni[0]), ni_x - ni[0]
    assert abs(eps - ep[0] - net / sh[0]) < 0.06 and abs(pt[0] - tx[0] - ni[0]) < 1.5, (fy, pre, net)
    CHG[fy], Q4OI[fy] = (pre, net), oi_x
    lab = f"FY{fy % 100:02d}"
    byq[(fy, 4)]["fy_actual"] = {
        "fy": fy, "fy_label": lab, "eps": eps, "revenue_usd_b": round(rv[0] / 1000, 3), "diluted_shares_m": sh[0], "sales_growth": pct1(rv[1], rv[0]), "margin": mg(oi_x, rv[0]),
        "margin_note": f"{lab} operating income ${oi_x:,.0f}M / revenues ${rv[0]:,.0f}M, the release's figure without the listed items (reported ${oi[0]:,.0f}M) ({s}, the Q4 {lab} release)",
        "pretax_margin": mg(pt[0] + pre, rv[0]), "pretax_note": f"{lab} pre-tax income ${pt[0]:,.0f}M{plus(pre)} / revenues ${rv[0]:,.0f}M ({s})", "tax_rate": round(tx_x / (pt[0] + pre), 4),
        "tax_note": f"{lab} provision for income taxes and pre-tax income, both without the listed items (${tx_x:,.0f}M and ${pt[0] + pre:,.0f}M; {s})",
        "note": f"{fy} ${eps:.2f}, the release's non-GAAP measure without {why}"}
    SEGTAB[fy] = [(n, row(p, re.escape(n) + FN, (HEAD, r"^Revenue:"), r"^Total Revenue", at=(4, 5))[0]) for n in (SEG_A if fy < 2025 else SEG_B)]
    assert abs(sum(x[1][0] for x in SEGTAB[fy]) - rv[0]) < 1.5, fy
assert OWNROWS["FX95"][3]["eps"] == 18.17

# ── the history vintages: five 10-Ks, the recast 8-K of September 3, 2024 (segment lines) and that of July 21, 2026 (calendar years, FedEx Freight in discontinued operations) ──
TENK = {2022: ("FX113", "0000950170-22-012762"), 2023: ("FX114", "0000950170-23-033201"), 2024: ("FX115", "0000950170-24-083577"), 2025: ("FX117", "0001048911-25-000011"),
        2026: ("FX118", "0001048911-26-000105")}
RECAST24, RECAST26 = ("FX116", "0000950170-24-102826"), ("FX119", "0001048911-26-000108")
Q4SRC = {fy: byq[(fy, 4)]["source"] for fy in WITHOUT}
OWN_NOTE = {2021: "2021 $18.17 without the pension remeasurements, the loss on debt extinguishment, TNT Express integration expenses and business realignment costs (GAAP $19.45), from the Q4 {} release",
            **{y: f"{y} ${OWN_EPS[y]:.2f} without {w}, from the Q4 {{}} release" for y, w in WITHOUT.items()}}
OWN_ALL = {2021: 18.17, **OWN_EPS}
OLD_NOTES = {n[0]: n[1] for n in BASE["history_vintages"][-1]["eps_notes"] if n[0] and n[0] < 2021}
_div = lambda d, q, more="": f"On {d}, our Board of Directors declared a quarterly cash dividend of ${q:.2f} per share of common stock{more}."
DIVQ = {2022: (1.15, _div("June 14, 2022", 1.15)), 2023: (1.26, _div("April 5, 2023", 1.26)), 2024: (1.38, _div("June 10, 2024", 1.38)), 2025: (1.45, _div("June 9, 2025", 1.45)),
        2026: (1.22, _div("June 8, 2026", 1.22))}
LEAD = {2022: "FedEx provides a broad portfolio of transportation, e-commerce, and business services through operating companies competing collectively, operating collaboratively, and innovating "
              "digitally, under the respected FedEx brand.",
        2023: "FedEx provides customers and businesses worldwide with a broad portfolio of transportation, e-commerce, and business services, offering integrated business solutions through operating "
              "companies competing collectively, operating collaboratively, and innovating digitally as one FedEx.",
        2024: "FedEx provides customers and businesses worldwide with a broad portfolio of transportation, e-commerce, and business services, offering integrated business solutions utilizing its "
              "flexible, efficient, and intelligent global network."}
LEAD[2025] = LEAD[2026] = LEAD[2024]
EC = {2022: "FedEx Freight Direct, a service to meet the needs of the growing e-commerce market for delivery of heavy, bulky products to or through the door for residences and businesses.",
      2023: "We made significant investments in our service network in recent years to build out our infrastructure and services to meet increased e-commerce demand.",
      2024: "With the recent significant growth of e-commerce and as our service mix continues to shift to deferred services, we are continuing to evolve to improve our operational efficiency",
      2025: "U.S. ground home delivery/economy package volume increased 5% in 2025, also primarily due to strong growth in e-commerce.",
      2026: "FedEx Office has prioritized e-commerce and digital offerings as a growth opportunity for the enterprise/large, medium, and small business customers we serve."}
AMZN = {2022: "some high-volume package shippers, such as Amazon.com, are developing and implementing in-house delivery capabilities and utilizing independent contractors for deliveries, and may be "
              "considered competitors."}
AMZN[2023] = AMZN[2022]
AMZN[2024] = AMZN[2022].replace("independent contractors for deliveries", "independent contractors and delivery service providers for deliveries")
AMZN[2025] = ("some high-volume package shippers, such as Amazon.com, are developing and implementing in-house delivery capabilities and utilizing independent contractors and delivery service providers "
              "for deliveries, and may be considered competitors")
AMZN[2026] = AMZN[2025]
EVQ = {2022: "In 2021 FedEx Express agreed to purchase 500 electric vehicles from General Motors’ BrightDrop",
       2023: "FedEx Express continues to expand its electric vehicle fleet through its relationship with General Motors’ BrightDrop",
       2024: "We plan to transition the entire FedEx parcel pickup-and-delivery fleet to zero tailpipe emissions electric vehicles by calendar 2040",
       2025: "We have already built over 1,000 charging stations across our global facilities to support the electrification of our own pickup-and-delivery fleet",
       2026: "50% of all purchase orders issued for our owned PUD fleet were for electric vehicles"}
AIQ = {2022: "we enhanced tracking capabilities on fedex.com based on an advanced machine learning and artificial intelligence model developed by FedEx Dataworks",
       2023: "advancements in technology, such as advanced safety systems; automated package sorting, handling, and delivery; autonomous delivery; third-party supply chain insight and management; "
             "artificial intelligence; vehicle platooning; alternative fuel vehicles; and digitization of freight services, may necessitate that we increase investments in order to remain competitive",
       2024: "our competitors may implement emerging technologies, including artificial intelligence applications, more quickly and more successfully than us",
       2025: "our competitors may implement emerging technologies, including artificial intelligence applications, more quickly and more successfully than us",
       2026: "Our competitors may also adopt AI technologies more quickly or more effectively than we do."}
SHN = BASE["history_vintages"][-1]["shares_note"].replace("then the FY2021 10-K's note", "then the later 10-Ks' notes")
assert SHN != BASE["history_vintages"][-1]["shares_note"]
keep = lambda d: {str(y): v for y, v in sorted(d.items())}


def recast_2024():
    """The 8-K of September 3, 2024 recasts fiscal 2023 and 2024 for one Federal Express segment (FedEx Express, FedEx Ground and FedEx Services) and the freight business as it now stands: the segment
    lines move, no consolidated figure does. A vintage from its own day."""
    sid, acc = RECAST24
    p, v = path(acc, "EX-99.1__*.rows.txt"), copy.deepcopy(V[-1])
    src(sid, acc, "FedEx 8-K: fiscal 2023 and 2024 recast for the Federal Express segment (exhibit 99.1)", "fiscal 2024 segment revenues as recast; the history vintage of the recast")
    z = dict(anchors=(r"^Years ended May 31", r"^Revenue:"), until=r"^Operating Expenses")
    seg = [(n, row(p, re.escape(n), **z)[0]) for n in SEG_B]
    tot, ep = row(p, "Total Revenue", **z)[0], row(p, "Diluted Earnings Per Share", (r"^Years ended May 31",))[0]
    assert tot == [90155, 87693] and ep == [15.48, 17.21] and sum(c[1] for _, c in seg) == tot[1]
    v.update(published=SOURCES[sid]["published"], sources=[sid] + v["sources"], groups=[[n.replace(" segment", ""), round(c[1] / 1000, 3), pct1(c[0], c[1])] for n, c in seg],
             groups_basis=f"FY24 segment revenues as recast for the segments in place since June 2024, other businesses and eliminations as one line (8-K of 2024-09-03, {SOURCES[sid]['published']})")
    V.append(v)


def recast_2026():
    """The 8-K of July 21, 2026 recasts calendar 2024 and 2025: FedEx Freight in discontinued operations, the year ending on December 31. A vintage from its own day (the COP and HPQ rule for a business that
    a filing takes out; the HPQ reading of the seam it leaves). The older years stay the fiscal years to May they were published for; June to December 2023 belongs to neither calendar year and keeps the EPS
    of fiscal 2024, the reported year it fell in. The exhibit prints no average share count, so the share history stays that of the FY2026 10-K."""
    sid, acc = RECAST26
    p, v = path(acc, "EX-99.1__*.rows.txt"), copy.deepcopy(V[-1])
    src(sid, acc, "FedEx 8-K: calendar 2024 and 2025 recast, FedEx Freight in discontinued operations (exhibit 99.1)", "calendar 2024 and 2025 revenues, operating income and EPS from continuing operations; "
        "the history vintage of the recast")
    z = dict(anchors=(r"^Years ended December 31",))
    rv, oi, pt, tx = (row(p, l, **z)[0] for l in ("TOTAL REVENUE", "TOTAL OPERATING INCOME", "INCOME BEFORE INCOME TAXES", "PROVISION FOR INCOME TAXES"))
    ni = row(p, "NET INCOME FROM CONTINUING OPERATIONS", **z)[0]
    ep = row(p, "Continuing operations", (r"^Years ended December 31", r"^BASIC EARNINGS PER COMMON SHARE"))[0]
    own = []
    for y in (2025, 2024):
        l = next(l for l in text(p)[1][next(i for i, x in enumerate(text(p)[1]) if x.startswith(f"FULL YEAR CALENDAR {y}")):] if l.startswith("Non-GAAP measure") and len(cells_of(l)) == 6)
        c = cells_of(quote(p, l))
        own.append([num(c[k]) for k in (1, 3, 4, 5)])
    assert ep == [14.62, 10.74] and [o[3] for o in own] == [14.83, 12.18], (ep, own)
    seg = [(n, row(p, re.escape(n), z["anchors"], r"^TOTAL REVENUE")[0]) for n in ("Express U.S. Domestic segment", "Express International segment", "Corporate, other, and eliminations")]
    assert abs(sum(c[0] for _, c in seg) - rv[0]) < 1.5
    oi_x, tx_x, ni_x, _ = own[0]
    pre = (tx_x - tx[0]) + (ni_x - ni[0])
    years = range(2016, 2024)
    base = [w for w in V if w["fy_label"] == "FY25"][-1]                                 # fiscal 2016 is the FY2025 vintage's oldest year
    for k in ("eps_normalized", "eps_sources", "revenue_usd_b", "revenue_sources"):
        v[k] = {str(y): (v[k] if str(y) in v[k] else base[k])[str(y)] for y in years}
    v["eps_normalized"].update({"2024": 12.18, "2025": 14.83})
    v["revenue_usd_b"].update({"2024": round(rv[1] / 1000, 3), "2025": round(rv[0] / 1000, 3)})
    for k in ("eps_sources", "revenue_sources"):
        v[k].update({"2024": sid, "2025": sid})
    notes = {n[0]: n[1] for w in (base, V[-1]) for n in w["eps_notes"]}
    used = {*v["eps_sources"].values(), *v["revenue_sources"].values(), *v["shares_sources"].values(), V[-1]["sources"][0], Q4SRC[2024]} - {sid}
    quote(path(acc, "8-K__*.rows.txt"), "Effective June 1, 2026, FedEx Corporation (“FedEx”) changed its fiscal year end from May 31 to December 31.")
    v.update(
        published=SOURCES[sid]["published"], sources=[sid] + sorted(used, key=lambda s: -int(s[2:])), fy_label="CY25", calendar_from=2024,
        business_line=AFTER, fiscal_year_ends={**{str(y): f"{y}-05-31" for y in years}, "2024": "2024-12-31", "2025": "2025-12-31"},
        transition_eps={"from": "2023-06-01", "to": "2023-12-31", "eps": OWN_EPS[2024], "source": Q4SRC[2025], "note": "June to December 2023 at fiscal 2024's $17.80, the reported year it fell in: the recast "
                        "calendar years start with 2024"},
        normalization=v["normalization"] + "; the years to 2023 are fiscal years to May, with FedEx Freight; 2024 and 2025 are calendar years from continuing operations, without it",
        eps_notes=[[y, notes[y]] for y in years] + [
            [2024, "calendar 2024 $12.18 without the pension remeasurement, business optimization and realignment costs, aircraft impairments, state tax effects and a legal matter (GAAP $10.74), the recast 8-K"],
            [2025, "calendar 2025 $14.83 without the pension remeasurement, business optimization and realignment costs, regulatory and legal matters, aircraft impairments and fiscal year change costs (GAAP $14.62), "
                   "the recast 8-K"]],
        prev_fy_op_margin=mg(oi_x, rv[0]), prev_fy_op_margin_note=f"calendar 2025 operating income ${oi_x:,.0f}M / revenues ${rv[0]:,.0f}M from continuing operations, the recast 8-K's figure without the listed items "
                                                                  f"(reported ${oi[0]:,.0f}M)",
        check_pretax_margin=mg(pt[0] + pre, rv[0]), check_pretax_note=f"calendar 2025 income before income taxes ${pt[0]:,.0f}M{plus(pre)} / revenues ${rv[0]:,.0f}M, continuing operations (8-K of 2026-07-21)",
        tax_rate=round(tx_x / (pt[0] + pre), 4), tax_note=f"calendar 2025 provision for income taxes and income before income taxes, both without the listed items (${tx_x:,.0f}M and ${pt[0] + pre:,.0f}M) (8-K of 2026-07-21)",
        prev_fy_sales_growth=pct1(rv[1], rv[0]), groups=[[n.replace(" segment", ""), round(c[0] / 1000, 3), pct1(c[1], c[0])] for n, c in seg],
        groups_basis=f"CY25 segment revenues from continuing operations, other businesses and eliminations as one line (8-K of 2026-07-21, {SOURCES[sid]['published']})",
        shares_note=v["shares_note"] + "; fiscal years to May, as the recast prints no average share count",
        fcf_note=v["fcf_note"].replace(" (FY2026 10-K)", ", FedEx Freight included (FY2026 10-K)"))
    assert len(v["eps_normalized"]) == len(v["revenue_usd_b"]) == 10 and "Freight included" in v["fcf_note"]
    V.append(v)


BEFORE = BASE["history_vintages"][-1]["business_line"]
AFTER = "express and ground package delivery, air freight, and office, print and support services"
for fy, (sid, acc) in TENK.items():
    if fy == 2025:
        recast_2024()
    p, prev = path(acc, "10-K__*.rows.txt"), V[-1]
    src(sid, acc, f"FedEx Corporation 10-K for fiscal {fy}", f"history vintage FY{fy}; cash flow, dividend; the 'why'")
    inc, CF, at = r"^CONSOLIDATED STATEMENTS OF INCOME$", r"^CONSOLIDATED STATEMENTS OF CASH FLOWS$", (1, 2, 3)
    st, eps_note = dict(anchors=(inc,), at=at), dict(anchors=(r"^NOTE \d+: COMPUTATION OF EARNINGS PER SHARE$",), at=at)
    rev, oi, pt = (row(p, l, **st)[0] for l in ("REVENUE", "OPERATING INCOME", "INCOME BEFORE INCOME TAXES"))
    ep = row(p, "Diluted earnings per common share", **eps_note)[0]
    sh = row(p, "Weighted-average diluted shares|Weighted-average common shares for diluted earnings per common share", **eps_note)[0]
    assert ep == [{2020: 4.90, 2021: 19.45, 2022: 14.33, 2023: 15.48, 2024: 17.21, 2025: 16.81, 2026: 18.55}[y] for y in range(fy, fy - 3, -1)], (fy, ep)
    new = {}
    for name, vals in (("eps_normalized", ep), ("revenue_usd_b", [round(x / 1000, 3) for x in rev]), ("diluted_shares_m", sh)):
        d = {y: prev[name][str(y)] for y in range(fy - 9, fy - 2)}                       # older years: the latest 10-K that reports them, already in the vintage before
        d.update({fy - i: v for i, v in enumerate(vals)})
        new[name] = d
        if name != "eps_normalized":                                                    # no 10-K restates an earlier year's revenues or shares
            assert all(d[y] == prev[name][str(y)] for y in range(fy - 2, fy)), (fy, name)
    ids = {k: {**{y: prev[k][str(y)] for y in range(fy - 9, fy - 2)}, **{fy - i: sid for i in range(3)}} for k in ("eps_sources", "revenue_sources", "shares_sources")}
    lab_of, notes = {}, []
    for y in range(fy - 9, fy + 1):                                                     # the company's figure without one-off items, from the latest Q4 release that prints it
        if y in OWN_ALL:
            r_ = min(max(y + 1, 2022), fy)                                               # a Q4 release prints its year and the one before
            new["eps_normalized"][y], ids["eps_sources"][y] = OWN_ALL[y], Q4SRC[r_]
            assert OWN_ALL[y] in [o["eps"] for o in OWNROWS[Q4SRC[r_]]]
            notes.append([y, OWN_NOTE[y].format(f"FY{r_ % 100}")])
        else:
            new["eps_normalized"][y], ids["eps_sources"][y] = prev["eps_normalized"][str(y)], prev["eps_sources"][str(y)]
            notes.append([y, OLD_NOTES[y]])
    tax = row(p, r"PROVISION FOR INCOME TAXES", (inc,), at=(1,))[0][0]
    cfo, cx, dv = (row(p, l, (CF,), at=(1,))[0][0] for l in ("Cash provided by operating activities", "Capital expenditures", "Dividends paid"))
    lab, rv, op = f"FY{fy % 100:02d}", rev[0], Q4OI[fy]
    pre, net = CHG[fy]
    dq, dq_t = DIVQ[fy]
    quote(p, dq_t), quote(p, LEAD[fy])
    cyc = quote(p, "The transportation industry is highly cyclical and especially susceptible to trends in economic activity.")
    whole = text(p)[0]
    assert not re.search(r"crypto(?!graph)|bitcoin|digital currenc|GLP-1|weight.loss drug", whole, re.I), fy
    assert not re.search(r"generative", whole, re.I), fy                                # no 10-K of the range names generative AI
    segs = [[k.replace(" segment", ""), round(c[0] / 1000, 3), pct1(c[1], c[0]) if c[1] > 0 else None] for k, c in SEGTAB[fy]]
    q4 = byq[(fy, 4)]
    used = {*ids["eps_sources"].values(), *ids["revenue_sources"].values(), *ids["shares_sources"].values()} - {sid}
    V.append({
        "published": SOURCES[sid]["published"], "sources": [sid] + sorted(used, key=lambda s: -int(s[2:])), "company": "FedEx Corporation", "exchange": "NYSE", "symbol": "FDX",
        "business_line": BEFORE if fy < 2026 else AFTER, "fy_label": lab, "fiscal_year_ends": {str(y): f"{y}-05-31" for y in range(fy - 9, fy + 1)},
        "eps_normalized": keep(new["eps_normalized"]), "eps_sources": keep(ids["eps_sources"]), "eps_excluded": {},
        "revenue_usd_b": keep(new["revenue_usd_b"]), "revenue_sources": keep(ids["revenue_sources"]), "diluted_shares_m": keep(new["diluted_shares_m"]), "shares_sources": keep(ids["shares_sources"]),
        "shares_note": SHN, "normalization": prev["normalization"], "eps_notes": notes, "pe_window_start": None,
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
        "ecommerce_quote": quote(p, EC[fy]), "shipper_quote": quote(p, AMZN[fy]), "ev_quote": quote(p, EVQ[fy]), "ai_quote": quote(p, AIQ[fy])})
    a = q4["fy_actual"]
    assert (a["eps"], a["revenue_usd_b"], a["diluted_shares_m"], a["margin"], a["tax_rate"], a["pretax_margin"]) == (
        new["eps_normalized"][fy], round(rv / 1000, 3), sh[0], mg(op, rv), V[-1]["tax_rate"], V[-1]["check_pretax_margin"]), (fy, a, V[-1]["tax_rate"], sh)
    assert all(len(V[-1][k]) == 10 for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "eps_notes"))
recast_2026()

# ── prices as traded: the average price each 10-K and 10-Q prints for a month of repurchases lies in the traded range of the months around it ──
PRICE_N, k_ = 0, retro_tool.split_factor(chart, "2025-12-31")
for p in sorted(glob.glob(os.path.join(SP, "ten[kq]", "*", "10-[KQ]__*.rows.txt"))):
    for l in text(p)[1]:
        m = re.match(r"(Jan|Feb|Mar|Apr|May|June?|July?|Aug|Sept?|Oct|Nov|Dec)[a-z]*\.? 1-\d+, (20\d\d) \| [\d,]+ \| \$?([\d.]+) \|", l)
        if m and "2022-01" <= f"{m[2]}-{'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split().index(m[1][:3]) + 1:02d}" < "2026-06":
            mo = f"{m[2]}-{'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split().index(m[1][:3]) + 1:02d}"
            i = TDAYS.index(next(d for d in TDAYS if d[:7] == mo))
            days = TDAYS[max(0, i - 65):i + 65]                                          # an accelerated agreement's average spans its whole term
            assert min(PX[d][1] for d in days) * k_ <= float(m[3]) <= max(PX[d][0] for d in days) * k_, (l, os.path.basename(p))
            PRICE_N += 1

# ── EPS ranges: figures without one-off items alone (the ACN rule for a guide given with and without them) ──
doc = lambda sid: SOURCES[sid]["title"].split(" results")[0].replace("FedEx ", "") + " release"
rel = lambda sid: release_path(ACC[sid])


def eguide(fy, sid, s, lo, hi, **kw):
    assert f"{lo:.2f}" in s and f"{hi:.2f}" in s
    EG.append({"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc(sid), "quote": quote(rel(sid), s), "eps_guide": [lo, hi], **kw})


MTM = "before the MTM retirement plans accounting adjustments"
eguide(2022, "FX94", "Earnings per diluted share of $20.50 to $21.50 before (i) the year-end MTM retirement plans accounting adjustment, and excluding (ii) estimated TNT Express integration expenses, (iii) "
       "estimated costs associated with business realignment activities", 20.50, 21.50)
eguide(2023, "FX95", "Earnings per diluted share of $22.50 to $24.50 before the MTM retirement plans accounting adjustments and costs related to business optimization initiatives, and excluding estimated costs "
       "associated with business realignment activities", 22.50, 24.50)
eguide(2023, "FX97", "Earnings per diluted share of $13.00 to $14.00 before the MTM", 13.00, 14.00)
quote(rel("FX97"), "retirement plans accounting adjustments and excluding estimated costs related to business optimization initiatives and business realignment activities;")
eguide(2023, "FX98", f"Earnings per diluted share of $14.60 to $15.20 {MTM} and excluding estimated costs related to business optimization initiatives and costs related to business realignment activities", 14.60, 15.20)
eguide(2024, "FX99", f"Earnings per diluted share of $15.00 to $17.00 {MTM} and $16.50 to $18.50 after also excluding costs related to business optimization initiatives", 16.50, 18.50)
eguide(2024, "FX100", f"Earnings per diluted share of $17.00 to $18.50 {MTM} after also excluding costs related to business optimization initiatives", 17.00, 18.50)
eguide(2024, "FX101", f"Earnings per diluted share of $17.00 to $18.50 {MTM} after also excluding costs related to business optimization initiatives", 17.00, 18.50)
eguide(2024, "FX102", f"Earnings per diluted share of $17.25 to $18.25 {MTM} after also excluding costs related to business optimization initiatives", 17.25, 18.25)
eguide(2025, "FX103", f"Earnings per diluted share of $18.25 to $20.25 {MTM} and $20.00 to $22.00 after also excluding costs related to business optimization initiatives", 20.00, 22.00)
eguide(2025, "FX104", "$20.00 to $21.00 per share after also excluding costs related to business optimization initiatives", 20.00, 21.00)
eguide(2025, "FX105", "$19.00 to $20.00 per share after also excluding costs related to business optimization initiatives", 19.00, 20.00)
eguide(2025, "FX106", "$18.00 to $18.60 per share after excluding costs related to business optimization initiatives, international regulatory and legacy FedEx Ground legal matters, and the planned spin-off of "
       "FedEx Freight", 18.00, 18.60)
eguide(2026, "FX108", "$17.20 to $19.00 after also excluding costs related to business optimization initiatives, the planned spin-off of FedEx Freight, and the planned change in the company's fiscal year end", 17.20, 19.00)
eguide(2026, "FX109", "$17.80 to $19.00 after also excluding costs related to the planned spin-off of FedEx Freight, business optimization initiatives, the planned change in the company's fiscal year end, and an "
       "international regulatory matter", 17.80, 19.00)
eguide(2026, "FX110", "$19.30 to $20.10 after also excluding costs related to the planned spin-off of FedEx Freight, business optimization initiatives, the planned change in the company's fiscal year end, and an "
       "international regulatory matter", 19.30, 20.10)
eguide(2026, "FX111", "Adjusted Diluted EPS(Continuing Operations) | $16.90 to $18.10", 16.90, 18.10, calendar=True)
eguide(2026, "FX112", "Adjusted Diluted EPS(Continuing Operations) | $18.00 to $18.60", 18.00, 18.60, calendar=True)
quote(rel("FX111"), "For calendar year 2026, FedEx Corporation is forecasting:")


# ── revenue: a guide in numbers for the next quarter (method r2's first choice) or the year; words give no figure ──
def guide(fy, sid, s, name=None, p=None, **kw):
    GD.append({"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": name or doc(sid), "quote": quote(p or rel(sid), s), **kw})


PRE = src("FX120", "0000950170-22-018545", "FedEx 8-K: preliminary first-quarter fiscal 2023 results and outlook (exhibit 99.1, the press release of September 15, 2022)",
          "the fiscal 2023 earnings forecast withdrawn; the second quarter's revenue and EPS")
pp = path("0000950170-22-018545", "EX-99.1__*.rows.txt")
guide(2023, PRE, "FedEx is withdrawing its fiscal year 2023 earnings forecast provided on June 23, 2022.", "8-K of 2022-09-15", pp, eps_status="withdrawn")
base23 = byq[(2022, 2)]["raw"]["rev_m"]
q2g = [pct1(base23, 23500.0), pct1(base23, 24000.0)]
guide(2023, PRE, "For the second quarter of fiscal 2023, FedEx is currently expecting revenue of $23.5 billion to $24.0 billion", "8-K of 2022-09-15", pp, rev_growth=q2g, period="Q2 FY23",
      rev_basis=f"$23.5-24.0 billion against ${base23:,.0f}M in Q2 FY22")
guide(2023, "FX96", "Second quarter fiscal 2023 revenue of $23.5 to $24.0 billion", rev_growth=q2g, period="Q2 FY23", rev_basis=f"$23.5-24.0 billion against ${base23:,.0f}M in Q2 FY22")
facts["quarter_guides"] += [
    {"published": SOURCES[PRE]["published"], "source": PRE, "fy": 2023, "doc": "8-K of 2022-09-15", "quote": quote(pp, "earnings per diluted share excluding costs related to business optimization initiatives and business "
                                                                                                               "realignment activities of $2.75 or greater.")},
    {"published": SOURCES["FX96"]["published"], "source": "FX96", "fy": 2023, "doc": doc("FX96"), "quote": quote(rel("FX96"), "earnings per diluted share excluding costs related to business optimization initiatives and "
                                                                                                                 "business realignment activities of $2.75 or greater;")}]
guide(2024, "FX99", "Flat to low-single-digit-percent revenue growth year over year", rev_words=True)
guide(2024, "FX100", "Approximately flat revenue year over year", rev_growth=[0.0, 0.0])
guide(2024, "FX101", "A low-single-digit percentage decline in revenue year over year", rev_words=True)
guide(2024, "FX102", "A low-single-digit percentage decline in revenue year over year", rev_words=True)
guide(2025, "FX103", "A low-to-mid single-digit percent revenue growth year over year", rev_words=True)
guide(2025, "FX104", "A low single-digit percentage revenue growth rate year over year", rev_words=True)
guide(2025, "FX105", "Approximately flat revenue year over year", rev_growth=[0.0, 0.0])
guide(2025, "FX106", "Revenue flat to slightly down year over year", rev_words=True)
guide(2026, "FX107", "A flat to 2% revenue growth rate year over year", rev_growth=[0.0, 2.0], period="Q1 FY26")
quote(rel("FX107"), "For the first quarter of fiscal 2026, FedEx is forecasting:")
facts["quarter_guides"].append({"published": SOURCES["FX107"]["published"], "source": "FX107", "fy": 2026, "doc": doc("FX107"), "quote": quote(
    rel("FX107"), "Diluted earnings per share of $2.90 to $3.50, and $3.40 to $4.00 after excluding costs related to business optimization initiatives and the planned spin-off of FedEx Freight.")})
guide(2026, "FX108", "A 4% to 6% revenue growth rate year over year", rev_growth=[4.0, 6.0])
guide(2026, "FX109", "A 5% to 6% revenue growth rate year over year", rev_growth=[5.0, 6.0])
guide(2026, "FX110", "A 6.0% to 6.5% revenue growth rate year over year", rev_growth=[6.0, 6.5])
guide(2026, "FX111", "Revenue Growth | ~11% YoY", rev_growth=[11.0, 11.0], calendar=True)
guide(2026, "FX112", "Revenue Growth | ~12% YoY", rev_growth=[12.0, 12.0], calendar=True)
quote(rel("FX111"), "The baseline for the calendar year 2026 financial metrics is the calendar year 2025 preliminary recasted results from continuing operations, which reflects FedEx Freight as discontinued operations.")

# ── dividends declared in an 8-K or a release before the 10-K that repeats them ──
src("FX121", "0001193125-22-173823", "FedEx 8-K: quarterly dividend and governance changes (exhibit 99.1, the press release of June 14, 2022)", "the quarterly dividend")
dt_ = quote(path("0001193125-22-173823", "EX-99.1__*.rows.txt"), "the FedEx Board of Directors declared a quarterly cash dividend of $1.15 per share on its common stock.")
facts["dividends"].append({"published": SOURCES["FX121"]["published"], "quarterly": 1.15, "source": "FX121", "note": f"$1.15 a quarter, $4.60 a year: '{dt_}' (8-K of 2022-06-14)"})
dt_ = quote(rel("FX107"), "5% increase ($0.28 per share) in the annual dividend on its common stock, to $5.80 per share.")
facts["dividends"].append({"published": SOURCES["FX107"]["published"], "quarterly": 1.45, "source": "FX107", "note": f"$1.45 a quarter, $5.80 a year: '{dt_}' (the Q4 FY25 release)"})

# ── the distribution of FedEx Freight (June 1, 2026): a distribution, not a split (the ABT, COP and HPQ rule) ──
src("FX122", "0001104659-26-060233", "FedEx 8-K: the FedEx Freight distribution declared (Item 8.01, May 13, 2026)", "the ratio, the record date and the retained interest")
src("FX123", "0001104659-26-068519", "FedEx 8-K: the FedEx Freight spin-off completed (Item 2.01, June 1, 2026)", "the completion")
quote(path("0001104659-26-060233", "8-K__*.rows.txt"), "the FedEx Board of Directors declared a pro rata dividend of 80.1% of the outstanding shares of common stock of FedEx Freight to FedEx’s stockholders of record as of the "
      "close of business on May 15, 2026")
done = quote(path("0001104659-26-068519", "8-K__*.rows.txt"), "Each FedEx stockholder received one share of FedEx Freight common stock for every two shares of FedEx common stock held of record as of the close of business on May 15, 2026.")
assert SOURCES["FX123"]["published"] == "2026-06-01" and "before the open" in SOURCES["FX123"]["filed"]
facts["distributions"].append({"published": SOURCES["FX123"]["published"], "effective": "2026-06-01", "source": "FX123", "yahoo_factor": [1241.0, 1000.0], "of": "FedEx Freight", "business_line": AFTER, "text": done,
                               "note": "one FedEx Freight share for every two FedEx shares, 80.1% of that company; a distribution, not a split: every price before 2026-06-01 stays as traded, with FedEx Freight"})
src("FX124", "0001193125-25-017263", "FedEx 8-K: the fiscal year end moves to December 31 (Item 5.03, January 30, 2025)", "the fiscal year change, effective June 1, 2026")
quote(path("0001193125-25-017263", "8-K__*.rows.txt"), "approved a change in the Company’s fiscal year end from May 31 to December 31. The fiscal year change will be effective June 1, 2026.")
facts["calendar_change"] = {"published": SOURCES["FX124"]["published"], "source": "FX124", "effective": "2026-06-01", "note": "the fiscal year ends on December 31 from June 1, 2026"}

# no 10-K or 10-Q of the range states a fiscal-year EPS range, and no other 8-K a guide
for p in glob.glob(os.path.join(SP, "ten[kq]", "*", "10-[KQ]__*.rows.txt")):
    assert not re.search(r"(earnings|EPS)[^.]{0,120}\$ ?\d+\.\d\d (to|and) \$?\d+\.\d\d per diluted share", text(p)[0]), p
for k_ in LISTS:
    facts[k_].sort(key=lambda x: x["published"])
    assert facts[k_][:len(BASE[k_])] == BASE[k_], k_
assert all(s["published"] <= CUT for s in SOURCES.values()) and all(SOURCES[k] == v for k, v in BASE["sources"].items())
facts["_doc"] = BASE["_doc"] if "gen_fdx_2022" in BASE["_doc"] else BASE["_doc"].replace("gen_fdx_2014.py (2014-2017) and gen_fdx_2018.py (2018-2021) from", "gen_fdx_2014.py (2014-2017), gen_fdx_2018.py (2018-2021) and gen_fdx_2022.py (2022-2026) from")
assert "gen_fdx_2022" in facts["_doc"]
with open(A.out or SHEET, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = os.path.join(SP, "checklist_fdx_2022.json")
json.dump(CHECK, open(ck, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"{len(V)} vintages, {len(PR)} prints, {len(EG)} EPS guides, {len(GD)} other guides, {len(SOURCES)} sources; {sum(len(v) for v in CHECK.values())} quotes in {ck}; {PRICE_N} monthly repurchase prices inside the traded range")
for p in PR[len(BASE["prints"]):]:
    print(p["quarter"], p["published"], p["sales_pct"], p["dom_pct"], p["ip_pct"], p["yield_pct"], p["opm"], p["opm_bp"], p["eps_q"], p["eps_q_prior"], p["raw"]["yield_usd"])
for v in V[len(BASE["history_vintages"]):]:
    print(v["published"], v["fy_label"], v["eps_normalized"], v["prev_fy_op_margin"], v["check_pretax_margin"], v["tax_rate"], v["dividend_annual"], v["fcf_b"], v["groups"])
for g in EG[len(BASE["eps_guides"]):] + GD[len(BASE["guides"]):]:
    print(g["published"], g["fy"], {k: x for k, x in g.items() if k in ("eps_guide", "rev_growth", "period", "rev_words", "eps_status", "calendar")})
