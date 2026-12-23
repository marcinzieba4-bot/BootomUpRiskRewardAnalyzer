#!/usr/bin/env python3
"""Extend retro/facts/KO.json with 2022-2026 from The Coca-Cola Company's own filings (edgar.py's converted documents).

It loads the sheet, keeps the facts of 2008-2021 (gen_ko.py's, gen_ko_2010.py's, gen_ko_2014.py's and gen_ko_2018.py's, asserted unchanged by a
hash) and appends the facts published from 2022-01-01 to 2026-12-18. As before every figure is read from its own labelled row, every rate and change
is computed, every quoted sentence is found in its own filing and written to the verbatim checklist. The downloads (keep them outside the repository):

    python3 retro/tools/edgar.py index 21344 <dir>
    python3 retro/tools/edgar.py fetch 21344 <dir> --from 2022-01-01 --to 2026-12-18 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A

    python3 -I retro/generators/ko/gen_ko_2022.py --filings <dir> [--out retro/facts/KO.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_ko_2022.json

The earlier generators keep only the facts of their own ranges: run them with --out on a copy of the sheet.

What changes against 2018-2021 (retro/README.md, "KO 2022-2026"): no operation is a discontinued one, so EPS is the total; the 10-Ks print three
years and no price table; the segment Global Ventures ends (8-K of 2025-03-27); GENAI and GLP1 are read, and GLP1 joins the watch list from the FY2023
10-K, the first that names weight-loss drugs ('events'); every numeric outlook is for organic revenue and comparable EPS (display only).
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
START, CUT = "2022-01-01", "2026-12-18"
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
# ── the sheet of 2008-2021, unchanged ──
BASE_SHA = "220151a7f1cc0c730b3a30650dc4f717aaf28879cfe54fced70f44b6e3019fe6"
with open(A.out, encoding="utf-8") as fh:
    BASE = json.load(fh)
LISTS = ("history_vintages", "prints", "guides", "dividends", "deals", "listings", "events", "splits", "distributions", "company_names")
for k in LISTS:
    BASE[k] = [x for x in BASE[k] if x["published"] < START]
BASE["sources"] = {k: v for k, v in BASE["sources"].items() if v["published"] < START}
BASE.pop("_doc")
SHA = hashlib.sha256(json.dumps(BASE, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
assert SHA == BASE_SHA, ("a fact of 2008-2021 changed", SHA)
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
usd = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"      # a loss per share as the filings print it
K, E1 = "10-K__*.rows.txt", "EX-99.1__*.rows.txt"


def per_share(line):
    """the row's EPS: its last figure with two decimals (a footnote mark may follow it)"""
    return [num(c.strip()) for c in line.split("|")[1:] if re.fullmatch(r"\$?\s*\(?\d+\.\d\d\)?", c.strip())][-1:]


def recon(p, rev, oi, eps):
    """the reconciliation tables: revenues, operating income and EPS after the items, from the first operating table that starts from this
    revenue and operating income and the first EPS table that starts from this EPS"""
    ls = [re.sub(r"\s+", " ", x).strip() for x in text(p)[1]]
    pairs = []
    for i, x in enumerate(ls):
        if x.startswith("Reported (GAAP) |"):
            j = next(j for j in range(i, len(ls)) if re.match(r"Comparable \(Non-GAAP\) \|", ls[j]))
            pairs.append((x, ls[j]))
    c = lambda x: cells(x.split("|", 1)[1])  # noqa: E731
    ops = [q for q in pairs if c(q[0])[0] == rev and c(q[0])[-1] == oi]
    es = [q for q in pairs if per_share(q[0]) == [eps] and per_share(q[1])]
    assert ops and es, (os.path.basename(p), rev, oi, eps)
    for q in (ops[0], es[0]):
        for y in q:
            CHECK.setdefault(p, []).append(y)
            LAST_ROW.append(y)
    return c(ops[0][1])[0], c(ops[0][1])[-1], per_share(es[0][1])[0]


# ── the quarterly prints ─────────────────────────────────────────────────────────────────────────────────────────────────────
PR = []
NEXT = {1: "Q2 print (July)", 2: "Q3 print (October)", 3: "Q4 and full-year print (February)", 4: "Q1 print (April)"}
FXROW = r"% Change — Comparable Currency Neutral \(Non-GAAP\)"
FA = {}


def company_table(p, fy, q, year=False):
    """(unit case volume, stated revenue growth, structural points, their name) for the quarter or the full year, from the total company's row"""
    after = r"^Operating (Results|Review) – (Year|Twelve Months) Ended" if year else None
    c = row(p, "Consolidated", 7, after=after)      # concentrate, price/mix, currency, structural, revenues, organic, unit cases
    assert abs(sum(c[:4]) - c[4]) <= 2, (p, c)
    head = next(x for x in text(p)[1] if x.startswith("Percent Change |"))
    if "Acquisitions, Divestitures and Structural Changes, Net" in head:
        return c[-1], c[4], c[3], "acquisitions, divestitures and structural items"
    assert "| Acquisitions and Divestitures |" in head and (fy, q) >= (2025, 4), head
    return c[-1], c[4], c[3], "acquisitions and divestitures"


def says(p, vq, v):
    quote(p, vq)
    if v:
        assert re.search(rf"\b{abs(v)}%", vq) and (v > 0 or f"Declined {-v}%" in vq), (vq, v)
    else:
        assert "even" in vq.lower(), vq


def cash_words(p, fy):
    """a payment that the year's cash flow carries and the company sets apart, in its own words (display only)"""
    s = {2024: "primarily due to a $6.0 billion deposit made to the U.S. Internal Revenue Service", 2025: "which reflects $6.1 billion of the contingent consideration payment made during the "
         "first quarter in conjunction with the acquisition of fairlife, LLC"}.get(fy)
    return f": '{quote(p, s)}'" if s else ""


def growth(a, b):
    return pct1(a, b) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)      # over a loss's absolute value (the AEP rule)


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
    DE, SH = r"Diluted Net Income Per Share\d?", "Average Shares Outstanding Assuming Dilution"
    e = row(p, DE, after=tm)[:2]
    assert e == list(eps_gaap), (quarter, e)
    aft = [recon(p, r, o, x) for r, o, x in zip(rev, oi, e)]
    adj, ec = [a[1] for a in aft], [a[2] for a in aft]
    sh = row(p, SH, after=tm)[0]
    bs = r"(?i)^(condensed )?consolidated balance sheets?"
    bal = lambda lab: row(p, lab, 2, after=bs)[0]  # noqa: E731
    cash = [bal(x) for x in ("Cash and cash equivalents", "Short-term investments", "Marketable securities")]
    debt = [bal(x) for x in ("Loans and notes payable", "Current maturities of long-term debt", "Long-[Tt]erm [Dd]ebt")]
    v, g, st, stl = company_table(p, fy, q)
    assert v == volume and g == reval, (quarter, v, g, reval)
    says(p, vquote, volume)
    assert row(p, FXROW)[0] == fx, (quarter, row(p, FXROW))
    fxq = f"% Change — Comparable Currency Neutral (Non-GAAP): net operating revenues {fx}"
    gm, gm0 = (1 - cogs[0] / rev[0]) * 100, (1 - cogs[1] / rev[1]) * 100
    raw = {"rev_m": rev[0], "rev_prior_m": rev[1], "cogs_m": cogs[0], "cogs_prior_m": cogs[1], "sga_m": sga[0], "sga_prior_m": sga[1],
           "oi_m": oi[0], "oi_prior_m": oi[1], "oi_gaap_m": oi[0], "oi_gaap_prior_m": oi[1], "stated_growth": reval, "stated_exfx": fx}
    m, m0 = oi[0] / rev[0] * 100, oi[1] / rev[1] * 100
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "release": release, "release_time": when, "source": sid, "basis": "GAAP",
         "raw": raw, "rows": [], "volume_pct": volume, "volume_quote": vquote, "sales_b": round(rev[0] / 1000, 3), "sales_pct": pct1(rev[1], rev[0]),
         "sales_exfx_pct": fx, "structural_pts": int(st), "gross_margin": round(gm, 2), "gross_margin_prior": round(gm0, 2), "gross_bp": round((gm - gm0) * 100 + 0.0, 1),
         "sga_pct": pct1(sga[1], sga[0]), "sga_gap": round((sga[0] / sga[1] - rev[0] / rev[1]) * 100 + 0.0, 1), "op_margin": round(m, 2), "op_margin_prior": round(m0, 2),
         "margin_bp": round((m - m0) * 100 + 0.0, 1), "eps_q": e[0], "eps_q_prior": e[1], "eps_q_gaap": e[0], "eps_q_gaap_prior": e[1],
         "eps_pct": growth(e[1], e[0]), "diluted_shares_m": sh, "cash_b": round(sum(cash) / 1000, 3),
         "debt_note": f"loans, notes and long-term debt ${sum(debt) / 1e3:.3f}B",
         "rev_note": f"net operating revenues ${rev[0]:,.0f}M vs ${rev[1]:,.0f}M a year earlier; {fx:+d}% excluding currency ('{fxq}')",
         "volume_note": f"unit case volume {volume:+d}% ('{vquote}')", "cash_label": "Cash, short-term investments and marketable securities",
         "margin_note": (f"operating income as reported ${oi[0]:,.0f}M vs ${oi[1]:,.0f}M (after items impacting comparability, a hedge mark-to-market among them, "
                         f"${adj[0]:,.0f}M vs ${adj[1]:,.0f}M)"),
         "eps_note": f"diluted EPS as reported {usd(e[0])} vs {usd(e[1])} (after those items {usd(ec[0])} vs {usd(ec[1])})", "next_print": NEXT[q]}
    d["structural_label"] = stl
    if fya:
        ye = r"^Year Ended$"
        yr = {k: row(p, lab, after=ye)[:2] for k, lab in (("rev", "Net Operating Revenues"), ("oi", "Operating Income"), ("pt", "Income Before Income Taxes"),
                                                                     ("tax", "Income taxes"))}
        g, shy = row(p, DE, after=ye)[:2], row(p, SH, after=ye)[0]
        cf, cx = row(p, r"Net Cash Provided by( \(Used in\))? Operating Activities", 2)[0], -row(p, "Purchases of property, plant and equipment", 2)[0]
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
                          "fcf_note": f"operating cash flow ${cf:,.0f}M less purchases of property, plant and equipment ${cx:,.0f}M (Q4 {fy} release{cash_words(p, fy)})",
                          "note": f"GAAP {usd(g[0])}: GAAP stands, as for FY2010 (the company's {usd(c)} after items impacting comparability also leaves out the hedge mark-to-market)"}
        assert g[0] / c > 0.5 and c / g[0] > 0.5, (quarter, "the AAPL FY2002 test and its mirror")
        FA[fy] = dict(eps=g[0], gaap=g[0], prior=g[1], company=c, oi=oo, oi_after=oa, src=sid)
    d["rows"] = list(dict.fromkeys(LAST_ROW[k0:]))
    PR.append(d)


G = "Global Unit Case Volume "
prt("KO111", "0000021344-22-000004", 4, 2021, "Feb 10", G + "Grew 9% for the Quarter and 8% for the Full Year", 9, 10, (0.56, 0.34),
    {"volume": 8, "vquote": G + "Grew 9% for the Quarter and 8% for the Full Year"})
prt("KO113", "0000021344-22-000013", 1, 2022, "Apr 25", G + "Grew 8%", 8, 20, (0.64, 0.52))
prt("KO114", "0000021344-22-000030", 2, 2022, "Jul 26", G + "Grew 8%", 8, 18, (0.44, 0.61))
prt("KO115", "0000021344-22-000038", 3, 2022, "Oct 25", G + "Grew 4%", 4, 18, (0.65, 0.57))
prt("KO116", "0000021344-23-000005", 4, 2022, "Feb 14", G + "Declined 1% for the Quarter and Grew 5% for the Full Year", -1, 15, (0.47, 0.56),
    {"volume": 5, "vquote": G + "Declined 1% for the Quarter and Grew 5% for the Full Year"})
prt("KO118", "0000021344-23-000017", 1, 2023, "Apr 24", G + "Grew 3%", 3, 11, (0.72, 0.64))
prt("KO119", "0000021344-23-000045", 2, 2023, "Jul 26", G + "Was Even", 0, 10, (0.59, 0.44))
prt("KO120", "0000021344-23-000057", 3, 2023, "Oct 24", G + "Grew 2%", 2, 10, (0.71, 0.65))
prt("KO122", "0000021344-24-000004", 4, 2023, "Feb 13", G + "Grew 2% for the Quarter and 2% for the Full Year", 2, 11, (0.46, 0.47),
    {"volume": 2, "vquote": G + "Grew 2% for the Quarter and 2% for the Full Year"})
prt("KO124", "0000021344-24-000013", 1, 2024, "Apr 30", G + "Grew 1%", 1, 9, (0.74, 0.72))
prt("KO126", "0000021344-24-000037", 2, 2024, "Jul 23", G + "Grew 2%", 2, 10, (0.56, 0.59))
prt("KO127", "0000021344-24-000056", 3, 2024, "Oct 23", G + "Declined 1%", -1, 4, (0.66, 0.71))
prt("KO128", "0000021344-25-000005", 4, 2024, "Feb 11", G + "Grew 2% for the Quarter and 1% for the Full Year", 2, 9, (0.51, 0.46),
    {"volume": 1, "vquote": G + "Grew 2% for the Quarter and 1% for the Full Year"})
prt("KO131", "0000021344-25-000024", 1, 2025, "Apr 29", G + "Grew 2%", 2, 3, (0.77, 0.74))
prt("KO132", "0000021344-25-000054", 2, 2025, "Jul 22", G + "Declined 1%", -1, 4, (0.88, 0.56))
prt("KO133", "0001628280-25-045577", 3, 2025, "Oct 21", G + "Grew 1%", 1, 5, (0.86, 0.66))
prt("KO134", "0001628280-26-006642", 4, 2025, "Feb 10", G + "Grew 1% for the Quarter and was Even for the Full Year", 1, 4, (0.53, 0.51),
    {"volume": 0, "vquote": G + "Grew 1% for the Quarter and was Even for the Full Year"})
prt("KO136", "0001628280-26-027723", 1, 2026, "Apr 28", G + "Grew 3%", 3, 9, (0.91, 0.77))
prt("KO137", "0001628280-26-049922", 2, 2026, "Jul 28", G + "Grew 5%", 5, 5, (1.03, 0.88))
prt("KO138", "0001628280-26-067403", 3, 2026, "Oct 27", G + "Grew 5%", 5, 7, (0.93, 0.86))

# ── the 10-Ks and the recast ───────────────────────────────────────────────────────────────────────────────────────────────────
TK = "the dividend; the 'why'; the theme readings"
F = {fy: src(sid, acc, f"{NAME} FY{fy} 10-K", f"history vintage FY{fy} ({fy - 2}-{fy}); " + TK, K) for fy, sid, acc in (
    (2021, "KO112", "0000021344-22-000009"), (2022, "KO117", "0000021344-23-000011"), (2023, "KO123", "0000021344-24-000009"),
    (2024, "KO129", "0000021344-25-000011"), (2025, "KO135", "0001628280-26-010047"))}
R25 = src("KO130", "0000021344-25-000019", "Coca-Cola 8-K of 2025-03-27 (exhibit 99.1): reclassified operating segment and corporate data", "the segment lines as recast", E1)
OLD6 = ["Europe, Middle East and Africa", "Latin America", "North America", "Asia Pacific", "Bottling Investments", "Corporate"]
NEW7 = OLD6[:4] + ["Global Ventures"] + OLD6[4:]
SEG = {2021: NEW7, 2022: NEW7, 2023: NEW7, 2024: NEW7, 2025: OLD6}
SQ = lambda s: re.sub(r"[^a-z]", "", s.lower().replace("&", "and"))  # noqa: E731


def third(p, nth, names):
    ls = text(p)[1]
    i = [i for i, x in enumerate(ls) if re.match(r"Third [Pp]arty ?\|", x)][nth]
    head = next(x for x in reversed(ls[:i]) if x.strip().endswith("Consolidated"))
    hs = [SQ(x).replace("emea", "europemiddleeastandafrica") for x in head.split("|")]
    total = "operatingsegmentstotal" in hs         # the FY2025 10-K adds the segments up before Corporate
    v = row(p, r"Third [Pp]arty", len(names) + 2 + total, nth=nth)
    if total:
        i = hs.index("operatingsegmentstotal")
        assert sum(v[:i]) == v[i], v
        hs.pop(i), v.pop(i)
    assert hs == [SQ(x) for x in names + ["Eliminations", "Consolidated"]], head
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
NORM10, _rest = BASE["history_vintages"][-1]["normalization"].split("; 2011 GAAP $")
assert NORM10.endswith("(the PEP 2008 core rule)")
X17 = BASE["history_vintages"][-1]["eps_excluded"]["2017"]      # FY2017's reason, as recast on 2019-06-28
V = []


def risk_heads(p):
    ls = text(p)[1]
    i0 = next(i for i, x in enumerate(ls) if re.match(r"ITEM 1A\. RISK FACTORS", x) and i > 100)
    i1 = next(i for i, x in enumerate(ls) if i > i0 and re.match(r"ITEM 1B\.", x))
    return [x for x in ls[i0:i1] if 30 < len(x) < 330]


DRUG = r"weight[- ]loss|GLP-?1|semaglutide|anti-?obesity"
AI = r"artificial intelligence|\bAI\b"


def themes(p, last):
    """the readings of the live themes: each on this 10-K's own words"""
    t = text(p)[0]
    doc = f"the FY{last} 10-K"
    heads = risk_heads(p)
    assert len(heads) > 40 and not [x for x in heads if re.search(r"e-?commerce|artificial|weight", x, re.I)], (last, "a risk-factor heading names the theme")
    e = ("in the text of its risk factors, as a channel its drinks are sold through and in no heading: '" +
         quote(p, "Our industry is also being affected by the rapid growth in sales through e-commerce retailers, e-commerce websites, mobile commerce applications and "
                  "subscription services, which may result in a shift away from physical retail operations to digital channels") + "'")
    cloud = f"{doc} names cloud only as a service the company buys: '" + quote(p, "third-party providers of data hosting or cloud services") + "'"
    assert len(re.findall(r"\bcloud\b", t, re.I)) == 2, last
    assert not re.search(r"\bstreaming\b|crude oil|\bcoal\b|refiner|oil and gas|electric vehicle|crypto|blockchain|digital currenc", t, re.I), last
    n = {"ECOMMERCE": f"{doc} names e-commerce {e}", "STREAMING": f"{doc} does not contain the word (asserted)",
         "ENERGY_TRANSITION": f"{doc} names no business in crude oil, coal or refining (asserted)",
         "EV": f"{doc} does not mention electric vehicles (asserted)", "CRYPTO": f"{doc} does not mention cryptocurrencies (asserted)"}
    assert len(re.findall(AI, t)) == {2021: 1, 2022: 1, 2023: 4, 2024: 7, 2025: 9}[last], (last, "a new mention of artificial intelligence: read it")
    n["GENAI"] = (f"{doc} names artificial intelligence as a tool of its own, not as a substitute for its drinks: '" +
                  quote(p, ("digitizing" if last == 2021 else "digitalizing") + " operations through the use of data, artificial intelligence, automation, robotics and digital devices to increase "
                        "efficiency and productivity") + "'")
    if last == 2025:                               # a channel, not a substitute (the PEP reading)
        n["GENAI"] += ", and in the ways shoppers find brands: '" + quote(p, "The increasing use of data analytics, automation and artificial intelligence across digital platforms is further "
                                                                          "reshaping how consumers discover, evaluate and engage with brands.") + "'"
    if last <= 2022:                               # in scope, off the list until a filing of the company names the drugs (the PEP GLP1 rule)
        assert not re.search(DRUG, t, re.I), last
        n["GLP1"] = f"{doc} names obesity as a risk and no weight-loss drug (asserted)"
    else:
        assert len(re.findall(DRUG, t, re.I)) == 1, last
        n["GLP1"] = f"{doc} names weight-loss drugs among its risks"
        EVENTS.append({"id": F[last], "published": SOURCES[F[last]]["published"], "source": F[last], "theme": "GLP1", "kind": "glp1_company_acknowledged", "doc": f"FY{last} 10-K",
                       "heading": quote(p, OB), "risk_quote": quote(p, "the effects or perceived effects of the usage of weight-loss drugs on consumption patterns"),
                       "risk_short": "'the usage of weight-loss drugs' named among the concerns that can reduce demand for its sweetened beverages",
                       "offering": quote(p, "low- and no-calorie products")})
        assert OB in heads, last
    return n, cloud


EVENTS = []


def norm_text(v):
    return (NORM10 + "; " + ", ".join(f"{k} GAAP {usd(v['eps_gaap'][k])}" for k in sorted(v["eps_basis"])) + f"; 2017 left out ({v['eps_excluded']['2017']})")


KEEP = ("eps_normalized", "eps_sources", "eps_gaap", "eps_gaap_sources", "revenue_usd_b", "revenue_sources", "diluted_shares_m", "shares_sources")


def vint(sid, last, whys, rel):
    """one 10-K vintage on the chain: the years it reports replace the earlier 10-K's, the oldest year leaves"""
    p, prev = D[sid], (V or BASE["history_vintages"])[-1]
    y, fl = str(last), f"FY{last % 100:02d}"
    v = {k: copy.deepcopy(prev[k]) for k in ("company", "exchange", "business_line", "margin_signal_name", *KEEP, "eps_company", "eps_company_sources")}
    eps = stmt(p, r"Diluted Net Income Per Share\d?")
    rev, sh = stmt(p, "Net Operating Revenues"), stmt(p, "Average Shares Outstanding — Diluted")
    for k, (r, e) in enumerate(zip(rev, eps)):
        k = str(last - k)
        if k in v["eps_gaap"]:                     # no 10-K of the range moves a year that the vintage before it reports
            assert abs(e - v["eps_gaap"][k]) < 0.0051 and abs(r / 1e3 - v["revenue_usd_b"][k]) < 1e-9, (sid, k, e, r)
        v["eps_gaap"][k], v["eps_gaap_sources"][k] = e, sid
        v["revenue_usd_b"][k], v["revenue_sources"][k] = round(r / 1e3, 6), sid
        v["eps_normalized"][k], v["eps_sources"][k] = e, sid
    for k, x in enumerate(sh):
        v["diluted_shares_m"][str(last - k)], v["shares_sources"][str(last - k)] = x, sid
    v["eps_company"][y], v["eps_company_sources"][y] = FA[last]["company"], FA[last]["src"]
    v["eps_excluded"] = {"2017": X17}
    for k in ("eps_normalized", "eps_sources"):
        v[k].pop("2017", None)
    for k in KEEP:
        v[k] = {a: v[k][a] for a in sorted(v[k]) if int(a) > last - 10}
        assert len(v[k]) == 10 - (k in ("eps_normalized", "eps_sources")), (sid, k)
    oi = stmt(p, "Operating Income")
    pt = stmt(p, "Income Before Income Taxes")
    tax = stmt(p, "Income taxes")
    cf, cx = stmt(p, "Net Cash Provided by Operating Activities")[0], -stmt(p, "Purchases of property, plant and equipment")[0]
    two = [next(cells(z.split("|", 1)[1]) for z in text(p)[1] if z.split("|")[0].strip() == lab and len(cells(z.split("|", 1)[1])) == 2)[0]
           for lab in ("Cash and cash equivalents", "Short-term investments", "Marketable securities")]
    seg = [third(p, 0, SEG[last]), third(p, 1, SEG[last])]
    assert [sum(x) for x in seg] == rev[:2], sid
    wi = next(i for i, x in enumerate(text(p)[1]) if x.startswith("Worldwide |"))
    vol = int(num(text(p)[1][wi].split("|")[1].strip().replace("%", "")))
    assert "Unit Cases" in text(p)[1][wi - 1], sid
    fa = FA[last]
    assert fa["oi"] == oi[0] and (fa["gaap"], fa["prior"]) == (eps[0], eps[1]), sid
    assert not re.search(r"cyclical", text(p)[0], re.I), sid
    tn, cloud = themes(p, last)
    v.update({"eps_basis": {k: "GAAP" for k in v["eps_normalized"] if int(k) >= 2010},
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
              "why": " ".join(f"'{quote(p, x)}'" for x in whys) + (f" (the FY{last} 10-K's own words; it does not call its business or its markets cyclical, "
                                                                 "so DURABLE, the MU rule)"),
              "cloud_note": cloud, "theme_notes": tn})
    v["normalization"] = norm_text(v)
    v["sources"] = [sid] + sorted({*v["eps_sources"].values(), *v["revenue_sources"].values(), *v["shares_sources"].values(), rel} - {sid}, key=lambda x: int(x[2:]))
    a = next(q["fy_actual"] for q in PR if q["quarter"] == f"Q4 {last}")
    for k, w in (("eps", eps[0]), ("eps_gaap", v["eps_gaap"][y]), ("revenue_usd_b", v["revenue_usd_b"][y]), ("diluted_shares_m", v["diluted_shares_m"][y]),
                 ("margin", v["prev_fy_margin"]), ("tax_rate", v["tax_rate"]), ("fcf_b", v["fcf_b"]), ("volume", v["prev_fy_volume"]), ("cash_b", v["cash_b"]),
                 ("check_pretax_margin", v["check_pretax_margin"]), ("sales_growth", v["prev_fy_sales_growth"])):
        assert a[k] == w, (sid, k, a[k], w)
    V.append(v)


def seg_lines(p, names, n, j, j0, after):
    lab = lambda x: x.replace("Middle East and Africa", "Middle East & Africa")  # noqa: E731
    rc = [row(p, lab(x), n, after=after) for x in names]
    tot = row(p, "Consolidated", n, after=after)
    assert abs(sum(r[j] for r in rc) - tot[j]) < 0.5 and abs(sum(r[j0] for r in rc) - tot[j0]) < 0.5
    return [[x, round(r[j] / 1e3, 6), pct1(r[j0], r[j])] for x, r in zip(names, rc)], tot[j], tot[j0]


W = "The Coca-Cola Company is a total beverage company"
R2 = "The commercial beverage industry is highly competitive"
OB = "Obesity and other health-related concerns may reduce demand for some of our products."
for y_, rel in ((2021, "KO111"), (2022, "KO116"), (2023, "KO122"), (2024, "KO128")):
    vint(F[y_], y_, [W, R2, OB], rel)
# 2025-03-27 (after the close): the segment Global Ventures ends; a vintage from its own day, only the lines change
g25, t24, t23 = seg_lines(D[R25], OLD6, 11, 4, 9, r"^Net Operating Revenues — Third Party$")
assert (t24, t23) == (47061, 45754)
quote(path("0000021344-25-000019", "8-K__*.rows.txt"), "The changes in the operating segment structure discussed above do not reclassify nor restate the company’s previously reported consolidated financial results "
      "for any period.")
v = copy.deepcopy(V[-1])
v.update(published=SOURCES[R25]["published"], sources=[R25] + v["sources"], recast=True, groups=g25,
         groups_basis="FY24 revenues from third parties by operating segment, as recast (8-K of 2025-03-27)")
V.append(v)
# the 8-K of 2025-06-26 repeats these lines in the annual report's statements and moves no consolidated figure: no vintage
p = path("0000021344-25-000047", "EX-99.1__*.rows.txt")
assert third(p, 0, OLD6) == [round(x[1] * 1e3) for x in g25] and stmt(p, "Net Operating Revenues") == [47061, 45754, 43004] and stmt(p, "Operating Income") == [9992, 11311, 10909]
assert stmt(p, r"Diluted Net Income Per Share\d?") == [2.46, 2.47, 2.19] and stmt(p, "Net Cash Provided by Operating Activities")[0] == 6805
CHECK.pop(p)
vint(F[2025], 2025, [W, R2, OB], "KO134")
# no filing of the company names a weight-loss drug before the FY2023 10-K (8-K exhibits, 10-Qs and 10-Ks of the range)
for f_ in glob.glob(os.path.join(SP, "*", "*", "*.rows.txt")):
    acc_ = f_.split(os.sep)[-2]
    if ROWS[acc_][0] < SOURCES[F[2023]]["published"] and "XML__" not in f_:
        assert not re.search(DRUG, open(f_, encoding="utf-8").read(), re.I), f_

# ── outlooks: every numeric one is for organic revenue and comparable EPS, display only (the PEP rule) ──
GUIDES = []
ORG = "organic revenue leaves out acquisitions, divestitures and structural changes"
CMP = "comparable EPS also leaves out a hedge mark-to-market"
OB2 = "organic revenue growth and comparable EPS, measures the model does not use"
TAXQ = r"does not include the impact of (the )?ongoing tax litigation with the (U\.S\. Internal Revenue Service|IRS), if the company were not to prevail"


def outlook(sid, fy, s, eps, more=()):
    p = D[sid]
    tax = re.search(TAXQ, text(p)[0]).group(0)
    unused = f"{ORG}; the EPS outlook is '{quote(p, eps)}', and {CMP}; the guided tax rate '{quote(p, tax)}'" + "".join(f"; {lead}: '{quote(p, q)}'" for lead, q in more)
    assert not re.search(r"\d%[^.|]{0,40}comparable currency neutral net revenues|net revenues \(non-GAAP\) growth of", text(p)[0]), (sid, "a guide of the model's own measure: encode it")
    GUIDES.append({"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": SOURCES[sid]["title"].split(" results")[0].replace("Coca-Cola ", "") + " release",
                   "display": quote(p, s), "unused": unused, "off_basis": OB2})


ORGQ = "The company expects to deliver organic revenue (non-GAAP) growth of {}"
def both(cn, c, base):  # noqa: E302
    return f"the company expects to deliver comparable currency neutral EPS (non-GAAP) growth of {cn} and comparable EPS (non-GAAP) growth of {c}, versus {base}."


RU = "the suspension of its business in Russia is counted in the outlook"
outlook("KO111", 2022, ORGQ.format("7% to 8%."), both("8% to 10%", "5% to 6%", "$2.32 in 2021"))
outlook("KO113", 2022, ORGQ.format("7% to 8%."), both("8% to 10%", "5% to 6%", "$2.32 in 2021"), [(RU, "1% to 2% impact to net revenues and operating income")])
outlook("KO114", 2022, ORGQ.format("12% to 13%."), both("14% to 15%", "5% to 6%", "$2.32 in 2021"), [(RU, "1% to 2% impact to net revenues and operating income")])
outlook("KO115", 2022, ORGQ.format("14% to 15%."), both("15% to 16%", "6% to 7%", "$2.32 in 2021"), [(RU, "1% impact to net revenues and operating income")])
outlook("KO116", 2023, ORGQ.format("7% to 8%."), both("7% to 9%", "4% to 5%", "$2.48 in 2022"))
outlook("KO118", 2023, ORGQ.format("7% to 8%."), both("7% to 9%", "4% to 5%", "$2.48 in 2022"))
outlook("KO119", 2023, ORGQ.format("8% to 9%."), both("9% to 11%", "5% to 6%", "$2.48 in 2022"))
outlook("KO120", 2023, ORGQ.format("10% to 11%."), both("13% to 14%", "7% to 8%", "$2.48 in 2022"))
outlook("KO122", 2024, ORGQ.format("6% to 7%."), both("8% to 10%", "4% to 5%", "$2.69 in 2023"))
CE = "The company expects comparable EPS (non-GAAP) growth of {}"
outlook("KO124", 2024, ORGQ.format("8% to 9%"), CE.format("4% to 5%, versus $2.69 in 2023."))
outlook("KO126", 2024, ORGQ.format("9% to 10%"), CE.format("5% to 6%, versus $2.69 in 2023."))
DEP = "a deposit on the disputed tax was paid"
outlook("KO127", 2024, ORGQ.format("approximately 10%"), CE.format("5% to 6%, versus $2.69 in 2023."), [(DEP, "a $6.0 billion payment made to the IRS related to ongoing tax litigation")])
outlook("KO128", 2025, ORGQ.format("5% to 6%."), CE.format("2% to 3%, versus $2.88 in 2024."), [(DEP, "a $6.0 billion deposit made to the U.S. Internal Revenue Service (“IRS”) related to ongoing tax litigation")])
outlook("KO131", 2025, ORGQ.format("5% to 6%."), CE.format("2% to 3%, versus $2.88 in 2024."))
outlook("KO132", 2025, ORGQ.format("5% to 6%."), CE.format("approximately 3% versus $2.88 in 2024."))
outlook("KO133", 2025, ORGQ.format("5% to 6%."), CE.format("approximately 3% versus $2.88 in 2024."))
C26 = "The company expects to deliver comparable currency neutral EPS excluding acquisitions and divestitures (non-GAAP) growth of {} and comparable EPS (non-GAAP) growth of {} versus $3.00 in 2025."
outlook("KO134", 2026, ORGQ.format("4% to 5%."), C26.format("5% to 6%", "7% to 8%"))
outlook("KO136", 2026, ORGQ.format("4% to 5%."), C26.format("6% to 7%", "8% to 9%"))
outlook("KO137", 2026, "Organic revenues (non-GAAP) | Approx. 5% growth", "Comparable EPS (non-GAAP) | 9% to 10% growth")
outlook("KO138", 2026, "Organic revenues (non-GAAP) | At least 5% growth", "Comparable EPS (non-GAAP) | At least 11% growth")

# ── dividends and repurchases: the rate from the first filing read that states it ──
money = lambda q: f"{q:.3f}" if round(q, 2) != q else f"{q:.2f}"  # noqa: E731
UP = "Board of Directors increased our regular quarterly dividend to ${} per share"
QD = {.44: F[2021], .46: F[2022], .485: F[2023], .51: F[2024], .53: F[2025]}
DIV = []


def cap(sid, q, s):
    if q == .42:                                   # the FY2020 10-K's rate, the last record of 2021's
        fs, note = BASE["dividends"][-1]["rate_source"], BASE["dividends"][-1]["note"]
        assert BASE["dividends"][-1]["quarterly"] == .42
    else:
        fs = QD[q]
        note = f"${money(q)} a quarter: '{quote(D[fs], UP.format(money(q)))}' ({SOURCES[fs]['title'].replace(NAME + ' ', '')})"
    t = SOURCES[sid]["title"].replace(NAME + " ", "").replace("Coca-Cola ", "").replace(" results (8-K exhibit 99.1)", " release")
    DIV.append({"published": SOURCES[sid]["published"], "source": sid, "rate_source": fs, "quarterly": q, "note": note,
                "capital": f"dividend ${money(q)} a quarter; repurchases: '{quote(D[sid], s)}' ({t})"})


cap("KO111", .42, "In 2021, the company did not repurchase any shares under the existing share repurchase authorization.")
cap(F[2021], .44, "During 2021 and 2020, the Company did not repurchase common stock under the share repurchase plan authorized by our Board of Directors.")
cap("KO116", .44, "In 2022, the company issued $0.8 billion of shares in connection with the exercise of stock options by employees, and the company purchased $1.4 billion of shares.")
cap(F[2022], .46, "During 2022, the total cash outflow for treasury stock purchases was $1,418 million.")
cap("KO120", .46, "The company continues to expect to repurchase shares to offset dilution resulting from employee stock-based compensation plans and may also use a portion of the proceeds we expect to "
    "receive from nonoperating activities to repurchase additional shares.")
cap("KO122", .46, "In 2023, the company issued $0.5 billion of shares in connection with the exercise of stock options by employees and purchased $2.3 billion of shares.")
cap(F[2023], .485, "During 2023, the total cash outflow for treasury stock purchases was $2,289 million.")
cap("KO128", .485, "In 2024, the company issued $0.7 billion of shares in connection with the exercise of stock options by employees and purchased $1.8 billion of shares.")
cap(F[2024], .51, "During 2024, the total cash outflow for treasury stock purchases was $1,795 million.")
cap("KO134", .51, "In 2025, the company issued $0.3 billion of shares in connection with the exercise of stock options by employees and purchased $0.7 billion of shares.")
cap(F[2025], .53, "During 2025, the total cash outflow for treasury stock purchases was $746 million.")

# ── announced and closed deals: text only ──
Q8 = "10-Q__*.rows.txt"
S_PH = src("KO121", "0000021344-23-000060", f"{NAME} Q3 2023 10-Q", "the bottlers in the Philippines and Bangladesh held for sale", Q8)
S_PD = src("KO125", "0000021344-24-000017", f"{NAME} Q1 2024 10-Q", "the bottlers in the Philippines, Bangladesh and parts of India sold", Q8)
deal = lambda sid, status, lead, s, doc: {"published": SOURCES[sid]["published"], "source": sid, "status": status, "text": f"{lead}: '{quote(D[sid], s)}' ({doc})"}  # noqa: E731
DEALS = [deal("KO111", "completed", "the rest of the sports drink company BODYARMOR, bought", "The company acquired the remaining 85% ownership interest in BODYARMOR, a line of sports performance and hydration "
              "beverages, in November 2021 for $5.6 billion.", "Q4 2021 release"),
         deal("KO116", "completed", "bottlers in Cambodia, Egypt and Vietnam sold", "The company also announced the refranchising of company-owned bottling operations in Vietnam, which was completed in January 2023",
              "Q4 2022 release"),
         deal(S_PH, "pending", "bottlers to be sold", "As of September 29, 2023, the Company’s bottling operations in the Philippines and Bangladesh met the criteria to be classified as held for sale.", "Q3 2023 10-Q"),
         deal("KO122", "pending", "bottlers to be sold", "received regulatory approval to sell its bottling operations in the Philippines to CCEP and Aboitiz Equity Ventures, which is expected to close towards the end of "
              "February 2024.", "Q4 2023 release"),
         deal(S_PD, "completed", "bottlers sold", "In January and February 2024, the Company refranchised our bottling operations in certain territories in India, and in February 2024, the Company refranchised our bottling "
              "operations in Bangladesh and the Philippines.", "Q1 2024 10-Q"),
         deal("KO133", "pending", "the African bottler to be sold", "Today, Coca-Cola HBC AG (“CCHBC”) entered into a definitive agreement to acquire a controlling interest in Coca-Cola Beverages Africa Pty Ltd (“CCBA”) "
              "from the company and Gutsche Family Investments.", "Q3 2025 release"),
         deal("KO138", "pending", "the African bottler to be sold", "Current column assumes the pending sale of our bottling operations in Africa closes during the fourth quarter of 2026", "Q3 2026 release")]

OUT = {"_doc": "Dated facts for the KO retrospectives (retro/README.md, 'KO'). Generated by retro/generators/ko/gen_ko.py (2008-2009), gen_ko_2010.py (2010-2013), "
               "gen_ko_2014.py (2014-2017), gen_ko_2018.py (2018-2021) and gen_ko_2022.py (2022-2026) from the company's filings; do not edit by hand."}
new = {"history_vintages": V, "prints": PR, "guides": GUIDES, "dividends": DIV, "deals": DEALS, "events": EVENTS}
for k, b in BASE.items():
    if k == "sources":
        OUT[k] = dict(sorted({**b, **SOURCES}.items(), key=lambda x: int(x[0][2:])))
    else:
        OUT[k] = b + sorted(new.get(k, []), key=lambda x: x["published"]) if k in LISTS else b
for k in LISTS:
    assert [x["published"] for x in OUT[k]] == sorted(x["published"] for x in OUT[k]), k
ids = sorted(SOURCES, key=lambda x: int(x[2:]))
assert [SOURCES[i]["published"] for i in ids] == sorted(SOURCES[i]["published"] for i in ids), "source ids follow the dates"
js = json.dumps(OUT, ensure_ascii=False, indent=1) + "\n"
json.dump({p: list(dict.fromkeys(s)) for p, s in CHECK.items()}, open(os.path.join(SP, "checklist_ko_2022.json"), "w"), ensure_ascii=False, indent=1)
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
