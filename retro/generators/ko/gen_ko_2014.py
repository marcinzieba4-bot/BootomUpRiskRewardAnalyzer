#!/usr/bin/env python3
"""Extend retro/facts/KO.json with 2014-2017 from The Coca-Cola Company's own filings (edgar.py's converted documents).

It loads the sheet, keeps the facts of 2008-2013 (gen_ko.py's and gen_ko_2010.py's, asserted unchanged by a hash) and appends the facts
published from 2014-01-01 to 2017-12-31. As before every figure is read from its own labelled row, every rate and change is computed, every
quoted sentence is found in its own filing and written to the verbatim checklist. The downloads (keep them outside the repository):

    python3 retro/tools/edgar.py index 21344 <dir>
    python3 retro/tools/edgar.py fetch 21344 <dir> --from 2014-01-01 --to 2017-12-31 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A

    python3 -I retro/generators/ko/gen_ko_2014.py --filings <dir> [--out retro/facts/KO.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_ko_2014.json

gen_ko.py and gen_ko_2010.py keep only the facts of their own ranges: run them with --out on a copy of the sheet.

What changes against 2010-2013 (retro/README.md, "KO 2014-2017"): three layouts of the release (the total company in one row to Q3 2014, one
line per figure to Q2 2016, one row again from Q3 2016) with the row of growth excluding currency renamed "Comparable Currency Neutral"; numeric
outlooks for organic revenue and comparable EPS, measures the method does not use ('off_basis', display only); two segment recasts; the ECOMMERCE,
STREAMING and ENERGY_TRANSITION readings ('theme_notes'). EPS and margins stay GAAP while every release lists economic hedges (asserted).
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
_ap.add_argument("--out", default=os.path.join(REPO, "retro", "facts", "KO.json"))
_ap.add_argument("--check", action="store_true", help="compare with the sheet on disk, write nothing")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT = "2014-01-01", "2017-12-31"
CIK = 21344
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("KO")
off = chart["meta"]["gmtoffset"]
_q = chart["indicators"]["quote"][0]
PX = {}                                            # (high, low): no split after 2012-08-13 in Yahoo's data, so the series is as traded
assert retro_tool.split_factor(chart, "2012-08-13") == 1
for t, h, l in zip(chart["timestamp"], _q["high"], _q["low"]):
    if h is not None:
        d = dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
        if "2012-08-13" <= d <= CUT:
            PX[d] = (h, l)
TDAYS = sorted(PX)
# ── the sheet of 2008-2013, unchanged ──
BASE_SHA = "46ef1c4ef42f3f40dca83feda26a86f1fee6e64137f75b526d2f93bf60353f15"
with open(A.out, encoding="utf-8") as fh:
    BASE = json.load(fh)
LISTS = ("history_vintages", "prints", "guides", "dividends", "deals", "listings", "events", "splits", "distributions", "company_names")
for k in LISTS:
    BASE[k] = [x for x in BASE[k] if x["published"] < START]
BASE["sources"] = {k: v for k, v in BASE["sources"].items() if v["published"] < START}
BASE["price_check_pct"] = {k: v for k, v in BASE["price_check_pct"].items() if re.match(r"FY20(0[689]|1[012]) ", k)}
BASE.pop("_doc")
SHA = hashlib.sha256(json.dumps(BASE, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
assert SHA == BASE_SHA, ("a fact of 2008-2013 changed", SHA)
CHECK, TEXT, LAST_ROW = {}, {}, []


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def text(p):
    if p not in TEXT:
        with open(p, encoding="utf-8" if p.endswith(".rows.txt") else "latin-1", errors="replace") as fh:
            raw = fh.read()
        TEXT[p] = (re.sub(r"\s+", " ", raw), raw.split("\n"))
    return TEXT[p]


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    assert re.sub(r"\s+", " ", s) in text(p)[0], (p, s[:140])
    if s not in CHECK.setdefault(p, []):
        CHECK[p].append(s)
    return s


def num(t):
    t = t.replace(",", "").replace("$", "").strip()
    if t in ("—", "--", "–", "-"):
        return 0.0
    neg = t.startswith("(")
    v = float(t.strip("()"))
    return -v if neg else v


NUM = re.compile(r"^\$?\s*\(?\$?[\d,]*\.?\d+\)?$|^\$?\s*[—–-]$")


def cells(x):
    return [num(c) for c in (c.strip() for c in x.split("|")) if NUM.match(c)]


def row(p, label, n=None, after=None, nth=0):
    """The figures of the row whose first cell matches `label` (a regular expression), the nth such row after the line matching
    `after`: cells that are not figures are dropped, a dash is zero. n: how many figures the row must hold."""
    lines = text(p)[1]
    i0 = next(i for i, x in enumerate(lines) if re.search(after, x)) + 1 if after else 0
    hits = [x for x in lines[i0:] if "|" in x and re.fullmatch(label, x.split("|")[0].strip())]
    assert len(hits) > nth, (os.path.basename(p), label, after)
    x = re.sub(r"\s+", " ", hits[nth]).strip()
    v = cells(x.split("|", 1)[1])
    assert n is None or len(v) == n, (os.path.basename(p), x, v, n)
    CHECK.setdefault(p, []).append(x)
    LAST_ROW.append(x)
    return v


def after_items(v, tol):
    """A reconciliation row: reported, the items impacting comparability, then the figure after considering them (the first cell that
    equals the sum of those before it). Returns (reported, after)."""
    j = next(j for j in range(1, len(v)) if abs(v[j] - sum(v[:j])) <= tol)
    return v[0], v[j]


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day;
    a time of exactly 00:00 ET (EDGAR gives the date only) counts as before the open."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
    if (t.hour, t.minute) == (0, 0):
        when = f"filed {r[0]} (EDGAR gives the date only; counted as before the open)"
    elif (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    elif (t.hour, t.minute) < (16, 0):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    assert day <= CUT, acc
    return day, when


SOURCES = {}
D = {}
NAME = "The Coca-Cola Company"


def src(sid, acc, title, supports, pat=None):
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    if pat:
        D[sid] = path(acc, pat)
    return sid


pct1 = lambda a, b: round((b / a - 1) * 100, 1) + 0.0
usd = lambda v: f"${v:.2f}"
K, E1 = "10-K__*.rows.txt", "EX-99.1__*.rows.txt"


def recon(p, rev, oi, eps):
    """the reconciliation tables: revenues, operating income and EPS after the items, from the first operating table that starts from this
    revenue and operating income and the first EPS table that starts from this EPS"""
    ls = [re.sub(r"\s+", " ", x).strip() for x in text(p)[1]]
    pairs = []
    for i, x in enumerate(ls):
        if x.startswith("Reported (GAAP) |"):
            j = next(j for j in range(i, len(ls)) if re.match(r"(After Considering Items|Comparable) \(Non-GAAP\) \|", ls[j]))
            pairs.append((cells(x.split("|", 1)[1]), cells(ls[j].split("|", 1)[1]), x, ls[j]))
    ops = [q for q in pairs if q[0][0] == rev and q[0][-1] == oi]
    es = [q for q in pairs if q[0][-1] == eps and 0 < q[0][-1] < 10]
    assert ops and es, (os.path.basename(p), rev, oi, eps)
    for q in (ops[0], es[0]):
        for y in q[2:]:
            CHECK.setdefault(p, []).append(y)
            LAST_ROW.append(y)
    return ops[0][1][0], ops[0][1][-1], es[0][1][-1]


# ── the quarterly prints ─────────────────────────────────────────────────────────────────────────────────────────────────────
PR = []
NEXT = {1: "Q2 print (July)", 2: "Q3 print (October)", 3: "Q4 and full-year print (February)", 4: "Q1 print (April)"}
OLDFX = r"% Change — Currency Neutral After Considering Items ?\(Non-GAAP\)"
NEWFX = r"% Change — Comparable Currency Neutral \(Non-GAAP\)"
FA = {}


def company_table(p, fy, q, year=False):
    """(unit case volume, stated revenue growth or None, structural points, their name) for the quarter or the full year, by layout"""
    if (fy, q) <= (2014, 3):
        after = rf"^Year Ended December 31, {fy}$" if year else None
        a = row(p, "Total Company", after=after)
        s = row(p, "Total Company", 7, after=after, nth=1)         # concentrate, price/mix, currency, structural, revenues, two adjusted
        assert s[4] == a[1], (p, a, s)
        return a[0], a[1], s[3], "structural changes"
    if (fy, q) <= (2016, 2):
        i = 1 if year else 0
        lab = "Structural Changes" if (fy, q) == (2014, 4) else r"Acquisitions & Divestitures(, Net)?" if (fy, q) <= (2015, 4) else "Acquisitions, Divestitures and Structural Items, Net"
        return row(p, "Unit Case Volume")[i], None, row(p, lab)[i], "structural changes" if (fy, q) == (2014, 4) else "acquisitions, divestitures and structural changes"
    after = r"^Operating (Results|Review) – (Year|Twelve Months) Ended" if year else None
    c = row(p, "Consolidated", 7, after=after)                     # concentrate, price/mix, currency, structural, revenues, organic, unit cases
    return c[6], c[4], c[3], "acquisitions, divestitures and structural items"


def says(p, vq, v):
    quote(p, vq)
    if "|" in vq:                                  # no sentence gives the total: the table's own row (unit case volume is its first or last cell)
        assert cells(vq.split("|", 1)[1])[0 if vq.startswith("Unit Case Volume") else -1] == v, vq
    elif v:
        assert re.search(rf"\b{abs(v)}%", vq) and (v > 0 or "declined" in vq), (vq, v)
    else:
        assert "even" in vq, vq


def prt(sid, acc, q, fy, release, vquote, volume, fx, eps_gaap, fya=None):
    p = path(acc, E1)
    quarter = f"Q{q} {fy}"
    src(sid, acc, f"Coca-Cola {quarter} results (8-K exhibit 99.1)", f"{quarter}: unit case volume, net operating revenues, costs, operating income and EPS "
        "as reported and after items impacting comparability, cash and debt")
    D[sid] = p
    day, when = SOURCES[sid]["published"], SOURCES[sid]["filed"]
    assert "before the open" in when, (quarter, when)
    assert "economic hedg" in text(p)[0], (quarter, "GAAP stands while the items include the hedge mark-to-market")
    k0 = len(LAST_ROW)
    tm = r"^Three Months Ended$"
    three = lambda lab: row(p, lab, 3, after=tm)  # noqa: E731
    rev, cogs, sga, oi = (three(x) for x in ("Net Operating Revenues", "Cost of goods sold", "Selling, general and administrative expenses", "Operating Income"))
    reval = int(rev[2])
    rev, cogs, sga, oi = (x[:2] for x in (rev, cogs, sga, oi))
    assert pct1(rev[1], rev[0]) - 0.55 < reval < pct1(rev[1], rev[0]) + 0.55, (quarter, rev, reval)
    DE, SH = r"Diluted Net Income Per Share\d?", r"Average Shares Outstanding — Diluted\d?"
    e = row(p, DE, after=tm)[:2]
    assert e == list(eps_gaap), (quarter, e)
    aft = [recon(p, r, o, x) for r, o, x in zip(rev, oi, e)]
    adj, ec = [a[1] for a in aft], [a[2] for a in aft]
    sh = row(p, SH, 2, after=tm)[0]
    bs = r"Condensed Consolidated Balance Sheets"
    bal = lambda lab: row(p, lab, 2, after=bs)[0]  # noqa: E731
    cash = [bal(x) for x in ("Cash and cash equivalents", "Short-term investments", "Marketable securities")]
    debt = [bal(x) for x in ("Loans and notes payable", "Current maturities of long-term debt", "Long-[Tt]erm [Dd]ebt")]
    v, g, st, stl = company_table(p, fy, q)
    assert v == volume and g in (None, reval), (quarter, v, g, reval)
    says(p, vquote, volume)
    late = (fy, q) >= (2016, 3)
    assert row(p, NEWFX if late else OLDFX)[0] == fx, (quarter, row(p, NEWFX if late else OLDFX))
    fxq = f"% Change — {'Comparable Currency Neutral' if late else 'Currency Neutral After Considering Items'} (Non-GAAP): net operating revenues {fx}"
    gm, gm0 = (1 - cogs[0] / rev[0]) * 100, (1 - cogs[1] / rev[1]) * 100
    raw = {"rev_m": rev[0], "rev_prior_m": rev[1], "cogs_m": cogs[0], "cogs_prior_m": cogs[1], "sga_m": sga[0], "sga_prior_m": sga[1],
           "oi_m": oi[0], "oi_prior_m": oi[1], "oi_gaap_m": oi[0], "oi_gaap_prior_m": oi[1], "stated_growth": reval, "stated_exfx": fx}
    m, m0 = oi[0] / rev[0] * 100, oi[1] / rev[1] * 100
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "release": release, "release_time": when, "source": sid, "basis": "GAAP",
         "raw": raw, "rows": [], "volume_pct": volume, "volume_quote": vquote, "sales_b": round(rev[0] / 1000, 3), "sales_pct": pct1(rev[1], rev[0]),
         "sales_exfx_pct": fx, "structural_pts": int(st), "gross_margin": round(gm, 2), "gross_margin_prior": round(gm0, 2), "gross_bp": round((gm - gm0) * 100 + 0.0, 1),
         "sga_pct": pct1(sga[1], sga[0]), "sga_gap": round((sga[0] / sga[1] - rev[0] / rev[1]) * 100 + 0.0, 1), "op_margin": round(m, 2), "op_margin_prior": round(m0, 2),
         "margin_bp": round((m - m0) * 100 + 0.0, 1), "eps_q": e[0], "eps_q_prior": e[1], "eps_q_gaap": e[0], "eps_q_gaap_prior": e[1],
         "eps_pct": pct1(e[1], e[0]), "diluted_shares_m": sh, "cash_b": round(sum(cash) / 1000, 3),
         "debt_note": f"loans, notes and long-term debt ${sum(debt) / 1e3:.3f}B",
         "rev_note": f"net operating revenues ${rev[0]:,.0f}M vs ${rev[1]:,.0f}M a year earlier; {fx:+d}% excluding currency ('{fxq}')",
         "volume_note": f"unit case volume {volume:+d}% ('{vquote}')", "cash_label": "Cash, short-term investments and marketable securities",
         "margin_note": (f"operating income as reported ${oi[0]:,.0f}M vs ${oi[1]:,.0f}M (after items impacting comparability, a hedge mark-to-market among them, "
                         f"${adj[0]:,.0f}M vs ${adj[1]:,.0f}M)"),
         "eps_note": f"diluted EPS as reported {usd(e[0])} vs {usd(e[1])} (after those items {usd(ec[0])} vs {usd(ec[1])})", "next_print": NEXT[q]}
    if stl != "structural changes":
        d["structural_label"] = stl
    if fya:
        ye = r"^Year Ended$"
        yr = {k: row(p, lab, after=ye)[:2] for k, lab in (("rev", "Net Operating Revenues"), ("oi", "Operating Income"), ("pt", "Income Before Income Taxes"), ("tax", "Income taxes"))}
        g, shy = row(p, DE, after=ye)[:2], row(p, SH, 2, after=ye)[0]
        cf, cx = row(p, "Net cash provided by operating activities", 2)[0], -row(p, "Purchases of property, plant and equipment", 2)[0]
        _, oa, c = recon(p, yr["rev"][0], yr["oi"][0], g[0])
        says(p, fya["vquote"], fya["volume"])
        assert company_table(p, fy, q, year=True)[0] == fya["volume"], quarter
        fl = f"FY{fy % 100:02d}"
        oo = yr["oi"][0]
        d["fy_actual"] = {"fy": fy, "fy_label": fl, "eps": g[0], "eps_gaap": g[0], "basis": "GAAP", "eps_company": c,
                          "revenue_usd_b": round(yr["rev"][0] / 1000, 6), "diluted_shares_m": shy, "margin": round(oo / yr["rev"][0] * 100, 2),
                          "margin_note": f"{fl} GAAP operating income ${oo:,.0f}M (after items impacting comparability ${oa:,.0f}M) / net operating revenues "
                                         f"${yr['rev'][0]:,.0f}M (Q4 {fy} release)",
                          "check_pretax_margin": round(yr["pt"][0] / yr["rev"][0] * 100, 2), "check_note": f"{fl} GAAP income before income taxes ${yr['pt'][0]:,.0f}M / net operating revenues",
                          "tax_rate": round(yr["tax"][0] / yr["pt"][0], 4), "tax_note": f"{fl} income taxes ${yr['tax'][0]:,.0f}M / GAAP pre-tax ${yr['pt'][0]:,.0f}M (Q4 {fy} release)",
                          "sales_growth": pct1(yr["rev"][1], yr["rev"][0]), "volume": fya["volume"], "cash_b": d["cash_b"], "fcf_b": round((cf - cx) / 1000, 3),
                          "fcf_note": f"operating cash flow ${cf:,.0f}M less purchases of property, plant and equipment ${cx:,.0f}M (Q4 {fy} release)",
                          "note": f"GAAP {usd(g[0])}: GAAP stands, as for FY2010 (the company's {usd(c)} after items impacting comparability also leaves out the hedge mark-to-market)"}
        assert g[0] / c > 0.5 and c / g[0] > 0.5, (quarter, "the AAPL FY2002 test and its mirror")
        FA[fy] = dict(eps=g[0], gaap=g[0], prior=g[1], company=c, oi=oo, oi_after=oa, src=sid)
    d["rows"] = list(dict.fromkeys(LAST_ROW[k0:]))
    PR.append(d)


TCC = "The Coca-Cola Company reported "
prt("KO54", "0000021344-14-000005", 4, 2013, "Feb 18", TCC + "worldwide volume growth of 2% for the full year and 1% for the fourth quarter.", 1, -1, (0.38, 0.41),
    {"volume": 2, "vquote": TCC + "worldwide volume growth of 2% for the full year and 1% for the fourth quarter."})
prt("KO56", "0000021344-14-000012", 1, 2014, "Apr 15", TCC + "worldwide volume growth of 2% for the first quarter", 2, 0, (0.36, 0.39))
prt("KO57", "0000021344-14-000027", 2, 2014, "Jul 22", TCC + "worldwide volume growth of 3% for the second quarter", 3, 0, (0.58, 0.59))
prt("KO59", "0000021344-14-000034", 3, 2014, "Oct 21", TCC + "global volume growth of 1% in the third quarter", 1, 0, (0.48, 0.54))
prt("KO60", "0000021344-15-000002", 4, 2014, "Feb 10", "Global volume growth of 2% for the full year and 1% in the quarter", 1, 3, (0.17, 0.38),
    {"volume": 2, "vquote": "Global volume growth of 2% for the full year and 1% in the quarter"})
prt("KO62", "0000021344-15-000008", 1, 2015, "Apr 22", "Unit Case Volume | 1", 1, 7, (0.35, 0.36))
prt("KO63", "0000021344-15-000029", 2, 2015, "Jul 22", "Global volume growth of 2%", 2, 4, (0.71, 0.58))
prt("KO65", "0000021344-15-000038", 3, 2015, "Oct 21", "Global volume grew 3%", 3, 3, (0.33, 0.48))
prt("KO66", "0000021344-16-000046", 4, 2015, "Feb 9", "Global volume grew 3% in the quarter and 2% for the full year.", 3, -2, (0.28, 0.17),
    {"volume": 2, "vquote": "Global volume grew 3% in the quarter and 2% for the full year."})
prt("KO69", "0000021344-16-000056", 1, 2016, "Apr 20", "Global volume grew 2%.", 2, 1, (0.34, 0.35))
prt("KO70", "0000021344-16-000063", 2, 2016, "Jul 27", "Global volume grew 1% year to date and was even in the quarter.", 0, -3, (0.79, 0.71))
prt("KO72", "0000021344-16-000072", 3, 2016, "Oct 26", "Consolidated | 1 | 1 | (2) | (8) | (7) | 3 | 1", 1, -5, (0.24, 0.33))
prt("KO73", "0000021344-17-000003", 4, 2016, "Feb 9", "Total unit case volume declined 1% for the quarter and grew 1% for the full year.", -1, -4, (0.13, 0.28),
    {"volume": 1, "vquote": "Total unit case volume declined 1% for the quarter and grew 1% for the full year."})
prt("KO75", "0000021344-17-000014", 1, 2017, "Apr 25", "Total unit case volume was even", 0, -10, (0.27, 0.34))
prt("KO76", "0000021344-17-000023", 2, 2017, "Jul 26", "Total unit case volume was even", 0, -14, (0.32, 0.79))
prt("KO77", "0000021344-17-000029", 3, 2017, "Oct 25", "Total unit case volume was even", 0, -14, (0.33, 0.24))

# ── the 10-Ks and the two recasts ────────────────────────────────────────────────────────────────────────────────────────────
F13 = src("KO55", "0000021344-14-000008", f"{NAME} FY2013 10-K", "history vintage FY2013 (2009-2013); the dividend; the 'why'; the theme readings", K)
F14 = src("KO61", "0000021344-15-000005", f"{NAME} FY2014 10-K", "history vintage FY2014 (2010-2014); the dividend; the 'why'; the theme readings; the African bottler", K)
F15 = src("KO67", "0000021344-16-000050", f"{NAME} FY2015 10-K", "history vintage FY2015 (2011-2015); the dividend; the 'why'; the theme readings", K)
R16 = src("KO68", "0000021344-16-000053", "Coca-Cola 8-K of 2016-03-30 (exhibit 99.1): reclassified operating segment data", "the segment lines as recast", E1)
S16 = src("KO71", "0000021344-16-000067", "Coca-Cola 8-K of 2016-09-19 (exhibit 99.1): reclassified operating segment data", "the segment lines as recast", E1)
F16 = src("KO74", "0000021344-17-000009", f"{NAME} FY2016 10-K", "history vintage FY2016 (2012-2016); the dividend; the 'why'; the theme readings", K)
EURA, REST = ["Eurasia and Africa", "Europe"], ["Latin America", "North America", "Asia Pacific", "Bottling Investments", "Corporate"]
SEG = {2013: EURA + REST[:2] + ["Pacific"] + REST[3:], 2014: EURA + REST, 2015: EURA + REST, 2016: ["Europe, Middle East and Africa"] + REST}
SQ = lambda s: re.sub(r"[^a-z]", "", s.lower().replace("&", "and"))  # noqa: E731


def third(p, nth, names):
    ls = text(p)[1]
    i = [i for i, x in enumerate(ls) if re.match(r"Third [Pp]arty ?\|", x)][nth]
    head = next(x for x in reversed(ls[:i]) if x.strip().endswith("Consolidated"))
    assert [SQ(x) for x in head.split("|")] == [SQ(x) for x in names + ["Eliminations", "Consolidated"]], head
    v = row(p, r"Third [Pp]arty", len(names) + 2, nth=nth)
    assert v[-2] == 0 and abs(sum(v[:-1]) - v[-1]) < 0.5, v
    return v[:-2]


def stmt(p, label):
    """the statement of income or cash flows row: three years, no percentage column"""
    for x in text(p)[1]:
        if "|" in x and "%" not in x and re.fullmatch(label, x.split("|")[0].strip()):
            v = cells(x.split("|", 1)[1])
            if len(v) == 3:
                x = re.sub(r"\s+", " ", x).strip()
                CHECK.setdefault(p, []).append(x)
                return v
    raise AssertionError((os.path.basename(p), label))



TESTS = {str(y): f"GAAP {usd(FA[y]['gaap'])} against the company's {usd(FA[y]['company'])} after its items (Q4 {y} release): kept" for y in FA}
P0 = BASE["history_vintages"][-1]["normalization"]
NORM10 = P0.split("; 2003 $")[0]
assert NORM10.endswith("(the PEP 2008 core rule)")
PAIRS = {}                                         # 2003-2009: the company's figure and GAAP, per share as first published
for v in BASE["history_vintages"]:
    for k, x in re.findall(r"(20\d\d) (\$[\d.]+ \(GAAP \$[\d.]+\))", v["normalization"]):
        assert PAIRS.setdefault(k, x) == x
V = []


def themes(p, last):
    """the readings of the themes live from 2015: each on this 10-K's own words"""
    t = text(p)[0]
    e = quote(p, "in developed markets, discounters and value stores, as well as the volume of transactions through e-commerce, are growing at a rapid pace")
    assert len(re.findall(r"e-?commerce", t, re.I)) == 1, last
    assert not re.search(r"\bcloud\b|\bstreaming\b|crude oil|\bcoal\b|refiner|oil and gas", t, re.I), last
    return {"ECOMMERCE": f"the FY{last} 10-K names e-commerce once, in its risk factor on the retail landscape, as a growing channel for its drinks: '{e}'",
            "STREAMING": f"the FY{last} 10-K does not contain the word (asserted)",
            "ENERGY_TRANSITION": f"the FY{last} 10-K names no business in crude oil, coal or refining (asserted)"}


def vint(sid, last, whys, rel):
    """one 10-K vintage on the chain: the years it reports replace the earlier 10-K's, the oldest year leaves"""
    p, prev = D[sid], (V or BASE["history_vintages"])[-1]
    y, fl = str(last), f"FY{last % 100:02d}"
    v = {k: copy.deepcopy(prev[k]) for k in ("company", "exchange", "business_line", "margin_signal_name", "eps_normalized", "eps_sources", "eps_gaap", "eps_gaap_sources",
                                             "revenue_usd_b", "revenue_sources", "diluted_shares_m", "shares_sources", "eps_company", "eps_company_sources")}
    five = [str(last - k) for k in range(5)]
    six = r"^SUMMARY OF OPERATIONS"
    rev, eps = row(p, "Net operating revenues", 5, after=six), row(p, "Diluted net income", 5, after=six)
    sh = stmt(p, "AVERAGE SHARES OUTSTANDING ASSUMING DILUTION")
    eps3 = stmt(p, r"DILUTED NET INCOME PER SHARE\d?")
    assert eps3 == eps[:3] and stmt(p, "NET OPERATING REVENUES") == rev[:3], sid
    for k, r, e in zip(five, rev, eps):
        if k in v["eps_gaap"]:
            assert abs(e - v["eps_gaap"][k]) < 0.0051 and abs(r / 1e3 - v["revenue_usd_b"][k]) < 1e-9, (sid, k, e, r)
        v["eps_gaap"][k], v["eps_gaap_sources"][k] = e, sid
        v["revenue_usd_b"][k], v["revenue_sources"][k] = round(r / 1e3, 6), sid
        if int(k) >= 2010:
            v["eps_normalized"][k], v["eps_sources"][k] = e, sid
    for k, s in zip(five, sh):
        v["diluted_shares_m"][k], v["shares_sources"][k] = s, sid
    v["eps_company"][y], v["eps_company_sources"][y] = FA[last]["company"], FA[last]["src"]
    for k in ("eps_normalized", "eps_sources", "eps_gaap", "eps_gaap_sources", "revenue_usd_b", "revenue_sources", "diluted_shares_m", "shares_sources"):
        v[k] = {a: v[k][a] for a in sorted(v[k]) if int(a) > last - 10}
        assert len(v[k]) == 10, (sid, k)
    oi, pt, tax = stmt(p, "OPERATING INCOME"), stmt(p, "INCOME BEFORE INCOME TAXES"), stmt(p, "Income taxes")
    cf, cx = stmt(p, "Net cash provided by operating activities")[0], -stmt(p, "Purchases of property, plant and equipment")[0]
    two = [next(cells(z.split("|", 1)[1]) for z in text(p)[1] if z.split("|")[0].strip() == lab and len(cells(z.split("|", 1)[1])) == 2)[0]
           for lab in ("Cash and cash equivalents", "Short-term investments", "Marketable securities")]
    seg = [third(p, 0, SEG[last]), third(p, 1, SEG[last])]
    assert [sum(s) for s in seg] == rev[:2], sid
    wi = next(i for i, x in enumerate(text(p)[1]) if x.startswith("Worldwide |"))
    vol = int(text(p)[1][wi].split("|")[1].strip().rstrip("%"))
    assert "Unit Cases" in text(p)[1][wi - 1].split("|")[1], sid
    fa = FA[last]
    assert fa["oi"] == oi[0] and (fa["gaap"], fa["prior"]) == (eps[0], eps[1]), sid
    assert not re.search(r"cyclical", text(p)[0], re.I), sid
    v.update({"eps_excluded": {}, "eps_basis": {k: "GAAP" for k in v["eps_normalized"] if int(k) >= 2010},
              "one_off_test": {k: x for k, x in {**prev["one_off_test"], **{k: x for k, x in TESTS.items() if int(k) <= last}}.items() if int(k) > last - 10},
              "published": SOURCES[sid]["published"], "sources": [], "fy_label": fl, "pe_window_start": None,
              "prev_fy_margin": round(oi[0] / rev[0] * 100, 2),
              "prev_fy_margin_note": f"{fl} GAAP operating income ${oi[0]:,.0f}M (after items impacting comparability ${fa['oi_after']:,.0f}M) / net operating revenues "
                                     f"${rev[0]:,.0f}M (Q4 {last} release)",
              "check_pretax_margin": round(pt[0] / rev[0] * 100, 2), "check_note": f"{fl} GAAP income before income taxes ${pt[0]:,.0f}M / net operating revenues",
              "tax_rate": round(tax[0] / pt[0], 4), "tax_note": f"{fl} income taxes ${tax[0]:,.0f}M / GAAP pre-tax ${pt[0]:,.0f}M (FY{last} 10-K)",
              "prev_fy_sales_growth": pct1(rev[1], rev[0]), "prev_fy_volume": vol, "franchise_source": f"FY{last} 10-K",
              "cash_b": round(sum(two) / 1e3, 3), "fcf_b": round((cf - cx) / 1e3, 3), "fcf_label": fl,
              "fcf_note": f"operating cash flow ${cf:,.0f}M less purchases of property, plant and equipment ${cx:,.0f}M (FY{last} 10-K)",
              "groups": [[n, round(a / 1e3, 6), pct1(b, a)] for n, a, b in zip(SEG[last], *seg)],
              "groups_basis": f"{fl} revenues from third parties by operating segment (FY{last} 10-K)", "kind": "DURABLE",
              "why": " ".join(f"'{quote(p, s)}'" for s in whys) + (f" (the FY{last} 10-K's own words; it does not call its business or its markets cyclical, "
                                                                 "so DURABLE, the MU rule)"),
              "cloud_note": f"the FY{last} 10-K does not contain the word cloud (asserted)", "theme_notes": themes(p, last)})
    v["normalization"] = NORM10 + "; " + ", ".join(f"{k} {PAIRS[k]}" for k in sorted(PAIRS) if last - 10 < int(k) <= 2009) + (
        " (these per share as first published, before the split of 2012); ") + ", ".join(f"{k} GAAP {usd(v['eps_gaap'][k])}" for k in sorted(v["eps_basis"]))
    v["sources"] = [sid] + sorted({*v["eps_sources"].values(), *v["revenue_sources"].values(), *v["shares_sources"].values(), rel} - {sid}, key=lambda s: int(s[2:]))
    a = next(q["fy_actual"] for q in PR if q["quarter"] == f"Q4 {last}")
    for k, w in (("eps", v["eps_normalized"][y]), ("eps_gaap", v["eps_gaap"][y]), ("revenue_usd_b", v["revenue_usd_b"][y]), ("diluted_shares_m", v["diluted_shares_m"][y]),
                 ("margin", v["prev_fy_margin"]), ("tax_rate", v["tax_rate"]), ("fcf_b", v["fcf_b"]), ("volume", v["prev_fy_volume"]), ("cash_b", v["cash_b"]),
                 ("check_pretax_margin", v["check_pretax_margin"]), ("sales_growth", v["prev_fy_sales_growth"])):
        assert a[k] == w, (sid, k, a[k], w)
    V.append(v)


def recast(sid, names, n, j, j0, cq):
    """a segment recast 8-K: the lines move, no consolidated figure does. n columns, FY2015 in column j, FY2014 in j0"""
    v = copy.deepcopy(V[-1])
    p = D[sid]
    quote(path(ROWS_ACC[sid], "8-K__*.rows.txt"), cq)
    lab = {"Eurasia and Africa": "Eurasia & Africa", "Europe, Middle East and Africa": "Europe, Middle East & Africa"}
    tp = r"^Net Operating Revenues — Third Party$"
    rc = [row(p, lab.get(x, x), n, after=tp) for x in names]
    tot = row(p, "Consolidated", n, after=tp)
    assert [tot[j], tot[j0]] == [v["revenue_usd_b"]["2015"] * 1e3, v["revenue_usd_b"]["2014"] * 1e3]
    assert abs(sum(r[j] for r in rc) - tot[j]) < 0.5 and abs(sum(r[j0] for r in rc) - tot[j0]) < 0.5
    g = [[x, round(r[j] / 1e3, 6), pct1(r[j0], r[j])] for x, r in zip(names, rc)]
    assert g != v["groups"]
    day = SOURCES[sid]["published"]
    v.update(published=day, sources=[sid] + v["sources"], groups=g, recast=True,
             groups_basis=f"FY15 revenues from third parties by operating segment, as recast (8-K of {day})")
    V.append(v)


W = "The Coca-Cola Company is the world's largest beverage company."
R2 = "The nonalcoholic beverage segment of the commercial beverage industry is highly competitive"
OB = "Obesity concerns may reduce demand for some of our products."
ROWS_ACC = {"KO68": "0000021344-16-000053", "KO71": "0000021344-16-000067"}
vint(F13, 2013, [W, R2, OB], "KO54")
vint(F14, 2014, [W, R2, OB], "KO60")
vint(F15, 2015, [W, R2, OB], "KO66")
recast(R16, SEG[2015], 11, 4, 9, 'effective January 1, 2016, The Coca-Cola Company (the "Company") transferred Coca-Cola Refreshments\' ("CCR") bottling and associated supply chain '
       "operations in the United States and Canada from the Company's North America operating segment to its Bottling Investments operating segment.")
recast(S16, SEG[2016], 13, 6, 11, 'effective August 1, 2016, The Coca-Cola Company (the "Company") formed a new Europe, Middle East and Africa operating group')
vint(F16, 2016, [W, R2, "Obesity and other health-related concerns may reduce demand for some of our products."], "KO73")

# ── outlook sentences, display only ──
GUIDES = []


def outlook(sid, fy, s, unused, off_basis=None):
    """off_basis: what the release's numeric outlook measures, when it gives one: organic revenue leaves out acquisitions and divestitures, comparable
    EPS the hedge mark-to-market, so neither is the model's measure (the PEP rule)"""
    g = {"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": SOURCES[sid]["title"].split(" results")[0].replace("Coca-Cola ", "") + " release",
         "display": quote(D[sid], s), "unused": unused}
    if off_basis:
        g["off_basis"] = off_basis
    GUIDES.append(g)


ONE = "one component of revenue, not a revenue guide"
WORDS = "an EPS outlook in words, on the company's basis"
ORG = "organic revenue leaves out acquisitions, divestitures and structural changes"
CMP = "comparable EPS also leaves out a hedge mark-to-market"
OB1 = "organic revenue growth and comparable currency neutral EPS growth, measures the model does not use"
OB2 = "organic revenue growth and comparable EPS, measures the model does not use"
outlook("KO54", 2014, "The bottling transactions completed in 2013 are anticipated to have an unfavorable 1% structural impact on both our full-year 2014 net revenues and operating "
        "income.", ONE)
outlook("KO56", 2014, "The bottling transactions completed in 2013 are anticipated to have an unfavorable 1% structural impact on both our full-year 2014 net revenues and operating "
        "income, with the full impact occurring in the first half of the year.", ONE)
outlook("KO57", 2014, "We now expect the impact of structural items, including the new provision in Venezuela, to be a 1 to 2 point headwind on net revenues and an approximate 3 point "
        "headwind on operating income during the second half of the year.", ONE)
outlook("KO59", 2014, "the Company expects to be below its long-term EPS growth target for 2014.", WORDS)
for sid in ("KO60", "KO62"):
    outlook(sid, 2015, "the Company expects full-year comparable currency neutral EPS growth to be mid single digits, roughly in line with our growth rate in 2014.", WORDS)
outlook("KO63", 2015, "our full-year comparable currency neutral growth expectations remain unchanged.", WORDS)
outlook("KO65", 2015, "We expect full-year 2015 comparable currency neutral EPS growth of 5%, in line with the range we laid out at the beginning of the year.",
        CMP + " and the currency", "comparable currency neutral EPS growth, a measure the model does not use")


def eps_words(sid, s):
    return f"{ORG}; the EPS outlook is '{quote(D[sid], s)}', and {CMP}"


outlook("KO66", 2016, "The Company expects organic revenue to be up 4% to 5% in 2016, in line with our long-term target. The net impact of acquisitions and divestitures is expected to be "
        "a 4 to 5 point headwind", eps_words("KO66", "the Company expects full-year comparable currency neutral EPS growth to be 4% to 6%"), OB1)
outlook("KO69", 2016, "The Company continues to expect organic revenue to be up 4% to 5% in 2016, in line with our long-term target. The net impact of acquisitions, divestitures and "
        "structural items on comparable net revenues is expected to be a 4 to 5 point headwind",
        eps_words("KO69", "the Company expects full-year comparable currency neutral EPS growth to be 4% to 6%"), OB1)
outlook("KO70", 2016, "The Company now expects organic revenues to be up 3% in 2016. The net impact of acquisitions, divestitures and structural items on net revenues is expected to be a "
        "6 to 7 point headwind", eps_words("KO70", "the Company expects full-year comparable EPS to be down 4% to 7% versus prior year’s comparable EPS of $2.00."), OB2)
outlook("KO72", 2016, "3% growth in organic revenues (non-GAAP)", eps_words("KO72", "Comparable EPS (non-GAAP) 4% to 7% decline versus $2.00 in 2015"), OB2)
for sid, s in (("KO73", "Comparable EPS (non-GAAP) 1% to 4% decline versus $1.91 in 2016"), ("KO75", "Comparable EPS (non-GAAP): 1% to 3% decline versus $1.91 in 2016"),
               ("KO76", "Comparable EPS (non-GAAP): Even to 2% decline versus $1.91 in 2016"), ("KO77", "Comparable EPS (non-GAAP): Even to 2% decline versus $1.91 in 2016")):
    outlook(sid, 2017, "Approximately 3% growth in organic revenues (non-GAAP)", eps_words(sid, s), OB2)

# ── dividends and repurchases: the rate from the first filing read that states it ──
money = lambda q: f"{q:.2f}" if abs(q * 100 - round(q * 100)) < 1e-9 else f"{q:.3f}"  # noqa: E731
RISE = "Board of Directors increased our quarterly dividend by {} percent, raising it to ${} per share"
QD = {.305: (F13, RISE.format(9, "0.305")), .33: (F14, RISE.format(8, "0.33")), .35: (F15, RISE.format(6, "0.35")), .37: (F16, RISE.format(6, "0.37"))}
DIV = []


def cap(sid, q, s):
    if q == .28:                                   # the FY2012 10-K's rate, the last record of 2013's
        fs, note = BASE["dividends"][-1]["rate_source"], BASE["dividends"][-1]["note"]
        assert BASE["dividends"][-1]["quarterly"] == .28
    else:
        fs, fq = QD[q]
        note = f"${money(q)} a quarter: '{quote(D[fs], fq)}' ({SOURCES[fs]['title'].replace(NAME + ' ', '')})"
    t = SOURCES[sid]["title"].replace(NAME + " ", "").replace("Coca-Cola ", "").replace(" results (8-K exhibit 99.1)", " release")
    DIV.append({"published": SOURCES[sid]["published"], "source": sid, "rate_source": fs, "quarterly": q, "note": note,
                "capital": f"dividend ${money(q)} a quarter; repurchases: '{quote(D[sid], s)}' ({t})"})


PLAN = "the Board of Directors authorized a new share repurchase program of up to 500 million shares of the Company's common stock on October 18, 2012"
cap("KO54", .28, "In 2014, we are targeting net share repurchases of $2.5 to $3.0 billion.")
cap(F13, .305, PLAN)
for sid in ("KO56", "KO57"):
    cap(sid, .305, "In 2014, we are targeting net share repurchases of $2.5 to $3.0 billion.")
cap("KO59", .305, "We are now targeting full-year 2014 net share repurchases of $2.5 billion.")
cap("KO60", .305, "We are targeting full-year 2015 net share repurchases of $2.0 to $3.0 billion.")
cap(F14, .33, PLAN)
cap("KO62", .33, "We are targeting full-year 2015 net share repurchases of $2.0 to $3.0 billion.")
cap("KO63", .33, "We are now targeting full-year 2015 net share repurchases of $2.0 to $2.5 billion.")
cap("KO65", .33, "We expect full-year 2015 net share repurchases of $2.0 to $2.5 billion.")
cap("KO66", .33, "We are targeting full-year 2016 net share repurchases of $2.0 to $2.5 billion.")
cap(F15, .35, PLAN)
for sid in ("KO69", "KO70"):
    cap(sid, .35, "We are targeting full-year 2016 net share repurchases of $2.0 to $2.5 billion.")
cap("KO72", .35, "Net share repurchases (non-GAAP): $2.0 billion to $2.5 billion")
cap("KO73", .35, "Net share repurchases (non-GAAP): Approximately $2.0 billion")
cap(F16, .37, "In 2012, the Board of Directors authorized a share repurchase program of up to 500 million shares of the Company's common stock.")
for sid in ("KO75", "KO76", "KO77"):
    cap(sid, .37, "Net share repurchases (non-GAAP): Approximately $2.0 billion")
DIV.sort(key=lambda d: d["published"])

# ── announced and closed deals: text only ──
E8 = "8-K__*.rows.txt"
S_GM = src("KO78", "0001341004-14-000091", "Coca-Cola 8-K of 2014-02-06 (Item 8.01): agreements with Green Mountain Coffee Roasters", "the agreed equity position", E8)
S_MN = src("KO79", "0001341004-14-000716", "Coca-Cola 8-K of 2014-08-20 (Item 8.01): agreements with Monster Beverage", "the agreed exchange of brands and stake", E8)
S_EP = src("KO80", "0000903423-15-000480", "Coca-Cola 8-K of 2015-08-06 (Item 8.01): the Western European bottling combination", "the agreed combination", E8)
S_GQ = src("KO81", "0000021344-14-000016", f"{NAME} Q1 2014 10-Q", "the purchase of the agreed equity position in Green Mountain Coffee Roasters", "10-Q__*.rows.txt")
deal = lambda sid, status, lead, s, doc: {"published": SOURCES[sid]["published"], "source": sid, "status": status, "text": f"{lead}: '{quote(D[sid], s)}' ({doc})"}  # noqa: E731
DEALS = [deal(S_GM, "pending", "a stake in Green Mountain Coffee Roasters (GMCR), agreed",
              "the acquisition by a wholly owned subsidiary of the Company of an approximately 10% equity position in GMCR", "8-K of 2014-02-06"),
         deal(S_GQ, "completed", "the stake in Green Mountain Coffee Roasters (GMCR), bought",
              "On February 27, 2014, the Company purchased 16,684,139 newly issued shares in GMCR for approximately $1,265 million", "Q1 2014 10-Q"),
         deal(S_MN, "pending", "the energy brands to Monster Beverage and a stake in it, agreed",
              "the Company will acquire an approximate 16.7% ownership interest in Monster and will become Monster’s preferred global distribution partner", "8-K of 2014-08-20"),
         deal(F14, "pending", "the South African bottler into a pan-African one, agreed (the exchange with Monster is still pending)",
              "Upon completion of the proposed merger, the Company will have an ownership of 11 percent in the bottler which will be called Coca-Cola Beverages Africa Limited.",
              "FY2014 10-K"),
         deal("KO63", "completed", "the Monster Beverage transaction, closed",
              "the Company sold its global energy drink business to Monster; acquired Monster's non-energy drink business; acquired an equity interest in Monster", "Q2 2015 release"),
         deal(S_EP, "pending", "the German bottler into a Western European one, agreed",
              "providing for the combination of the bottling operations of CCE, CCIP and Coca-Cola Erfrischungsgetränke Aktiengesellschaft, a wholly-owned subsidiary of the Company, into "
              "a new Western European bottler, CCEP", "8-K of 2015-08-06"),
         deal("KO66", "pending", "the company's own bottlers to be refranchised",
              "We are now committed to refranchising 100% of our Company-owned bottling territories in North America, by the end of 2017, including all of our cold-fill production "
              "facilities.", "Q4 2015 release"),
         deal("KO70", "completed", "the German bottler left consolidation",
              "the deconsolidation of our German bottling operations as a result of their being merged to create Coca-Cola European Partners", "Q2 2016 release"),
         deal("KO73", "pending", "the bottlers in the United States and China to be refranchised",
              "We remain on track to complete the refranchising of our Company-owned bottling operations in the United States by the end of 2017. In China, we signed a definitive agreement "
              "with COFCO Coca-Cola Beverages Limited and Swire Beverages Holdings Limited to refranchise all existing Company-owned bottling operations.", "Q4 2016 release"),
         deal("KO75", "completed", "the Chinese bottlers sold",
              "In China, we closed the majority of previously announced bottler refranchising transactions on April 1, 2017.", "Q1 2017 release"),
         deal("KO77", "completed", "the African bottler, a majority interest held for a time",
              "a key transition of bottling assets was completed in early October, which resulted in the Company obtaining a majority interest in Coca-Cola Beverages Africa", "Q3 2017 release")]

# ── the price series against the 10-Ks' own price tables ──
QE = {2013: ("03-29", "06-28", "09-27", "12-31"), 2014: ("03-28", "06-27", "09-26", "12-31"), 2015: ("04-03", "07-03", "10-02", "12-31"),
      2016: ("04-01", "07-01", "09-30", "12-31")}      # the company's quarter ends: its table follows them, not the calendar (2015-10-02's low is Q3's)


def price_check(p, ys_, k):
    worst = 0
    for n, y in enumerate(ys_):
        for i, e in enumerate(("First", "Second", "Third", "Fourth")):
            hi, lo = row(p, rf"{e} quarter ?[\d,]*", 3, after=r"high and low market prices", nth=n)[:2]
            a = QE[y][i - 1] if i else "00-00"
            ds = [d for d in TDAYS if d[:4] == str(y) and a < d[5:] <= QE[y][i]]
            worst = max(worst, abs(max(PX[d][0] for d in ds) * k / hi - 1), abs(min(PX[d][1] for d in ds) * k / lo - 1))
    return round(worst * 100, 2)


CHK = {f"FY{y} 10-K, {y} and {y - 1}": price_check(D[s], (y, y - 1), k) for s, y, k in ((F14, 2014, 1), (F16, 2016, 1))}
print("largest gap between the quarterly highs and lows and the 10-Ks', %:", CHK)
assert max(CHK.values()) < 0.1, CHK

OUT = {"_doc": "Dated facts for the KO retrospectives (retro/README.md, 'KO'). Generated by retro/generators/ko/gen_ko.py (2008-2009), gen_ko_2010.py (2010-2013) and "
               "gen_ko_2014.py (2014-2017) from the company's filings; do not edit by hand."}
new = {"history_vintages": V, "prints": PR, "guides": GUIDES, "dividends": DIV, "deals": DEALS}
for k, b in BASE.items():
    if k == "sources":
        OUT[k] = dict(sorted({**b, **SOURCES}.items(), key=lambda x: int(x[0][2:])))
    elif k == "price_check_pct":
        OUT[k] = {**b, **CHK}
    else:
        OUT[k] = b + sorted(new.get(k, []), key=lambda x: x["published"]) if k in LISTS else b
for k in LISTS:
    assert [x["published"] for x in OUT[k]] == sorted(x["published"] for x in OUT[k]), k
ids = [i for i in sorted(SOURCES, key=lambda x: int(x[2:])) if int(i[2:]) <= 77]      # KO78-KO81, the deals' filings, come after
assert [SOURCES[i]["published"] for i in ids] == sorted(SOURCES[i]["published"] for i in ids), "source ids follow the dates"
js = json.dumps(OUT, ensure_ascii=False, indent=1) + "\n"
json.dump({p: list(dict.fromkeys(s)) for p, s in CHECK.items()}, open(os.path.join(SP, "checklist_ko_2014.json"), "w"), ensure_ascii=False, indent=1)
if A.check:
    same = open(A.out, encoding="utf-8").read() == js
    print("identical" if same else "DIFFERS")
    sys.exit(0 if same else 1)
with open(A.out, "w", encoding="utf-8") as fh:
    fh.write(js)
for q in PR:
    print(q["quarter"], q["published"], q["basis"], q["sales_b"], q["sales_pct"], "exfx", q["sales_exfx_pct"], "vol", q["volume_pct"], "st", q["structural_pts"], "gm", q["gross_margin"],
          q["gross_bp"], "sga", q["sga_gap"], "om", q["op_margin"], q["margin_bp"], "eps", q["eps_q"], q["eps_q_prior"], q["diluted_shares_m"], q["cash_b"], q["margin_note"], q["eps_note"])
for v in V:
    print(v["published"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["groups"], v["prev_fy_margin"], v["tax_rate"], v["fcf_b"], v["prev_fy_volume"], v["cash_b"], v["sources"])
