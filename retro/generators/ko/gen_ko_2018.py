#!/usr/bin/env python3
"""Extend retro/facts/KO.json with 2018-2021 from The Coca-Cola Company's own filings (edgar.py's converted documents).

It loads the sheet, keeps the facts of 2008-2017 (gen_ko.py's, gen_ko_2010.py's and gen_ko_2014.py's, asserted unchanged by a hash) and
appends the facts published from 2018-01-01 to 2021-12-31. As before every figure is read from its own labelled row, every rate and change is
computed, every quoted sentence is found in its own filing and written to the verbatim checklist. The downloads (keep them outside the repository):

    python3 retro/tools/edgar.py index 21344 <dir>
    python3 retro/tools/edgar.py fetch 21344 <dir> --from 2018-01-01 --to 2021-12-31 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A

    python3 -I retro/generators/ko/gen_ko_2018.py --filings <dir> [--out retro/facts/KO.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_ko_2018.json

The earlier generators keep only the facts of their own ranges: run them with --out on a copy of the sheet.

What changes against 2014-2017 (retro/README.md, "KO 2018-2021"): FY2017 leaves the EPS history (the AAPL FY2002 test on its Q4 release: the tax
law's charge exceeds the year's income); EPS is from continuing operations while the African bottler is a discontinued one (to 2019-06-27); four
recast 8-Ks; the 2019 outlooks guide net revenues excluding currency, acquisitions included, the model's own measure ('revenue_guide').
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
START, CUT = "2018-01-01", "2021-12-31"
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
# ── the sheet of 2008-2017, unchanged ──
BASE_SHA = "f2dc437d8c6f5d61bc6be274f83fc869a43608a3b8e2e6c12fd9aab3a22ca14d"
with open(A.out, encoding="utf-8") as fh:
    BASE = json.load(fh)
LISTS = ("history_vintages", "prints", "guides", "dividends", "deals", "listings", "events", "splits", "distributions", "company_names")
for k in LISTS:
    BASE[k] = [x for x in BASE[k] if x["published"] < START]
BASE["sources"] = {k: v for k, v in BASE["sources"].items() if v["published"] < START}
BASE["price_check_pct"] = {k: v for k, v in BASE["price_check_pct"].items() if re.match(r"FY20(0[689]|1[01246]) ", k)}
BASE.pop("_doc")
SHA = hashlib.sha256(json.dumps(BASE, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
assert SHA == BASE_SHA, ("a fact of 2008-2017 changed", SHA)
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
CONT = lambda fy, q: (fy, q) >= (2017, 4) and (fy, q) <= (2019, 1)      # noqa: E731  the African bottler is a discontinued operation in these releases
DISC = "the African bottler apart, as a discontinued operation"
TAX17 = None                                       # FY2017's reason, set from its own release below


def company_table(p, fy, q, year=False):
    """(unit case volume, stated revenue growth, structural points, their name) for the quarter or the full year, from the total company's row"""
    after = r"^Operating (Results|Review) – (Year|Twelve Months) Ended" if year else None
    n = 8 if fy == 2018 else 7                     # concentrate, price/mix, currency, structural, (2018: accounting changes,) revenues, organic, unit cases
    c = row(p, "Consolidated", n, after=after)
    assert c[-3] == 0 or abs(sum(c[:-3]) - c[-3]) <= 2, (p, c)
    return c[-1], c[-3], c[3], "acquisitions, divestitures and structural items"


def says(p, vq, v):
    quote(p, vq)
    if "|" in vq:                                  # no sentence gives the total: the table's own row (unit case volume is its first or last cell)
        assert cells(vq.split("|", 1)[1])[-1] == v, vq
    elif v:
        assert re.search(rf"\b{abs(v)}%", vq) and (v > 0 or "declined" in vq.lower()), (vq, v)
    else:
        assert "even" in vq.lower(), vq


def growth(a, b):
    return pct1(a, b) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)      # over a loss's absolute value (the AEP rule)


def prt(sid, acc, q, fy, release, vquote, volume, fx, eps_gaap, fya=None):
    p = path(acc, E1)
    quarter = f"Q{q} {fy}"
    src(sid, acc, f"Coca-Cola {quarter} results (8-K exhibit 99.1)", f"{quarter}: unit case volume, net operating revenues, costs, operating income and EPS "
        "as reported and after items impacting comparability, cash and debt")
    D[sid] = p
    cont = CONT(fy, q)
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
    DE = r"Diluted net income( \(loss\))? per share from continuing operations\d?" if cont else r"Diluted Net Income Per Share\d?"
    SH = r"Average Shares Outstanding (— Diluted|Assuming Dilution)\d?"
    e = row(p, DE, after=tm)[:2]
    assert e == list(eps_gaap), (quarter, e)
    aft = [recon(p, r, o, x) for r, o, x in zip(rev, oi, e)]
    adj, ec = [a[1] for a in aft], [a[2] for a in aft]
    sh = row(p, SH, after=tm)[0]
    bs = r"Condensed Consolidated Balance Sheets"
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
         "eps_note": f"diluted EPS{' from continuing operations' if cont else ''} as reported {usd(e[0])} vs {usd(e[1])} (after those items {usd(ec[0])} vs {usd(ec[1])})", "next_print": NEXT[q]}
    if stl != "structural changes":
        d["structural_label"] = stl
    if fya:
        ye = r"^Year Ended$"
        yr = {k: row(p, lab, after=ye)[:2] for k, lab in (("rev", "Net Operating Revenues"), ("oi", "Operating Income"), ("pt", f"Income {'from Continuing Operations ' if cont else ''}Before Income Taxes"),
                                                                     ("tax", f"Income taxes{' from continuing operations' if cont else ''}"))}
        g, shy = row(p, DE, after=ye)[:2], row(p, SH, after=ye)[0]
        cf, cx = row(p, "Net [Cc]ash [Pp]rovided by [Oo]perating [Aa]ctivities", 2)[0], -row(p, "Purchases of property, plant and equipment", 2)[0]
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
                          "note": f"GAAP {usd(g[0])}{' from continuing operations' if cont else ''}: GAAP stands, as for FY2010 (the company's {usd(c)} after items impacting comparability also leaves out the hedge mark-to-market)"}
        if fy == 2017:                             # the AAPL FY2002 test: the listed one-offs exceed the year's income
            global TAX17
            r17 = next(x for x in text(p)[1] if x.startswith("Certain Tax Matters |") and per_share(x) == [0.83])
            CHECK[p].append(re.sub(r"\s+", " ", r17).strip())
            ni = row(p, r"Net Income from Continuing Operations", after=ye)[0]
            quote(p, "the Company recorded a net provisional tax charge of $3,610 million as a result of the Tax Reform Act")
            assert ni == 1182 and g[0] < 0.5 * (g[0] + 0.83)
            TAX17 = lambda ni_, e_, c_: (f"a net charge of $3,610M for the tax law of December 2017 exceeds the year's net income of ${ni_:,.0f}M (GAAP {usd(e_)} a share, "  # noqa: E731
                                         f"less than half of what it would be without the charge); the company's {usd(c_)} also leaves out a hedge mark-to-market")
            d["fy_actual"]["excluded"] = TAX17(ni, g[0], c)
            d["fy_actual"]["note"] = f"left out: {d['fy_actual']['excluded']}"
        else:
            assert g[0] / c > 0.5 and c / g[0] > 0.5, (quarter, "the AAPL FY2002 test and its mirror")
        FA[fy] = dict(eps=g[0], gaap=g[0], prior=g[1], company=c, oi=oo, oi_after=oa, src=sid)
    d["rows"] = list(dict.fromkeys(LAST_ROW[k0:]))
    PR.append(d)


prt("KO82", "0000021344-18-000004", 4, 2017, "Feb 16", "Total unit case volume was even for the quarter and full year.", 0, -20, (-0.66, 0.13),
    {"volume": 0, "vquote": "Total unit case volume was even for the quarter and full year."})
prt("KO85", "0000021344-18-000018", 1, 2018, "Apr 24", "Total unit case volume grew 3%", 3, -19, (0.31, 0.27))
prt("KO86", "0000021344-18-000029", 2, 2018, "Jul 25", "Unit case volume grew 2%.", 2, -9, (0.53, 0.32))
prt("KO88", "0000021344-18-000039", 3, 2018, "Oct 30", "Unit case volume grew 2%", 2, -6, (0.54, 0.33))
prt("KO91", "0000021344-19-000010", 4, 2018, "Feb 14", "Consolidated | 1 | 4 | (5) | (8) | 2 | (6) | 5 | 0", 0, -1, (0.18, -0.66),
    {"volume": 2, "vquote": "Consolidated | 3 | 2 | (1) | (16) | 2 | (10) | 5 | 2"})
prt("KO94", "0000021344-19-000022", 1, 2019, "Apr 23", "Consolidated | 1 | 5 | (6) | 5 | 5 | 6 | 2", 2, 12, (0.38, 0.31))
prt("KO96", "0000021344-19-000031", 2, 2019, "Jul 23", "Consolidated | 4 | 2 | (6) | 6 | 6 | 6 | 3", 3, 12, (0.61, 0.54))
prt("KO98", "0001628280-19-012399", 3, 2019, "Oct 18", "Consolidated | (2) | 6 | (3) | 6 | 8 | 5 | 2", 2, 11, (0.60, 0.44))
prt("KO99", "0000021344-20-000002", 4, 2019, "Jan 30", "Consolidated | 2 | 5 | (2) | 12 | 16 | 7 | 3", 3, 18, (0.47, 0.20),
    {"volume": 2, "vquote": "Consolidated | 1 | 5 | (4) | 7 | 9 | 6 | 2"})
prt("KO102", "0000021344-20-000011", 1, 2020, "Apr 21", "unit case volume declined 1%", -1, 1, (0.64, 0.39))
prt("KO103", "0000021344-20-000037", 2, 2020, "Jul 21", "Global Unit Case Volume Declined 16%", -16, -26, (0.41, 0.61))
prt("KO104", "0000021344-20-000044", 3, 2020, "Oct 22", "Global Unit Case Volume Declined 4%", -4, -6, (0.40, 0.60))
G20 = "Global Unit Case Volume Declined 3% for the Quarter and 6% for the Full Year"
prt("KO105", "0000021344-21-000003", 4, 2020, "Feb 10", G20, -3, -3, (0.34, 0.47), {"volume": -6, "vquote": G20})
prt("KO107", "0000021344-21-000011", 1, 2021, "Apr 19", "Global Unit Case Volume Was Even", 0, 5, (0.52, 0.64))
prt("KO109", "0000021344-21-000021", 2, 2021, "Jul 21", "Global Unit Case Volume Grew 18%", 18, 37, (0.61, 0.41))
prt("KO110", "0000021344-21-000027", 3, 2021, "Oct 27", "Global Unit Case Volume Grew 6%", 6, 14, (0.57, 0.40))

# ── the 10-Ks and the four recasts ────────────────────────────────────────────────────────────────────────────────────────────
TK = "the dividend; the 'why'; the theme readings"
F17 = src("KO83", "0000021344-18-000008", f"{NAME} FY2017 10-K", "history vintage FY2017 (2013-2017); " + TK, K)
R18 = src("KO84", "0000021344-18-000012", "Coca-Cola 8-K of 2018-04-04 (exhibit 99.1): reclassified segment data and statements of income", "the segment lines and operating income as recast", E1)
F18 = src("KO92", "0000021344-19-000014", f"{NAME} FY2018 10-K", "history vintage FY2018 (2014-2018); " + TK, K)
R19 = src("KO93", "0000021344-19-000019", "Coca-Cola 8-K of 2019-04-01 (exhibit 99.1): reclassified operating segment data", "the segment lines as recast", E1)
A19 = src("KO95", "0001628280-19-008450", "Coca-Cola 8-K of 2019-06-28 (exhibit 99.1): the African bottler within continuing operations", "the statements of income and segment lines as recast", E1)
S19 = src("KO97", "0000021344-19-000039", "Coca-Cola 8-K of 2019-09-20 (exhibit 99.1): the FY2018 annual report as recast", "the cash flows as recast", E1)
F19 = src("KO100", "0000021344-20-000006", f"{NAME} FY2019 10-K", "history vintage FY2019 (2015-2019); " + TK, K)
F20 = src("KO106", "0000021344-21-000008", f"{NAME} FY2020 10-K", "history vintage FY2020 (2018-2020); " + TK, K)
OLD6 = ["Europe, Middle East and Africa", "Latin America", "North America", "Asia Pacific", "Bottling Investments", "Corporate"]
NEW7 = OLD6[:4] + ["Global Ventures"] + OLD6[4:]
SEG = {2017: OLD6, 2018: OLD6, 2019: NEW7, 2020: NEW7}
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



TESTS = {str(y): f"GAAP {usd(FA[y]['gaap'])} against the company's {usd(FA[y]['company'])} after its items (Q4 {y} release): " + ("left out: the tax law's charge "
         "exceeds the year's income" if y == 2017 else "kept") for y in FA}
NORM10, _rest = BASE["history_vintages"][-1]["normalization"].split("; 2007 $")
assert NORM10.endswith("(the PEP 2008 core rule)")
PAIRS = {}                                         # 2003-2009: the company's figure and GAAP, per share as first published
for v in BASE["history_vintages"]:
    for k, x in re.findall(r"(20\d\d) (\$[\d.]+ \(GAAP \$[\d.]+\))", v["normalization"]):
        assert PAIRS.setdefault(k, x) == x
V = []


def themes(p, last):
    """the readings of the live themes: each on this 10-K's own words"""
    t = text(p)[0]
    doc = f"the FY{last} 10-K"
    i0 = next(i for i, x in enumerate(text(p)[1]) if re.match(r"ITEM 1A\. RISK FACTORS", x) and i > 100)
    i1 = next(i for i, x in enumerate(text(p)[1]) if i > i0 and re.match(r"ITEM 1B\.", x))
    heads = [x for x in text(p)[1][i0:i1] if 30 < len(x) < 330]
    assert len(heads) > 40 and not [x for x in heads if re.search(r"e-?commerce", x, re.I)], (last, "a risk-factor heading names e-commerce")
    if last == 2017:
        assert len(re.findall(r"e-?commerce", t, re.I)) == 1
        e = ("once, in its risk factor on the retail landscape, as a growing channel for its drinks: '" +
             quote(p, "in developed markets, discounters and value stores, as well as the volume of transactions through e-commerce, are growing at a rapid pace") + "'")
        cloud = f"{doc} does not contain the word cloud (asserted)"
        assert not re.search(r"\bcloud\b", t, re.I)
    else:
        e = ("in the text of its risk factors, as a channel its drinks are sold through and in no heading: '" +
             quote(p, "Our industry is also being affected by the rapid growth in sales through e-commerce retailers, e-commerce websites, mobile commerce applications and "
                      "subscription services, which may result in a shift away from physical retail operations to digital channels") + "'")
        cloud = f"{doc} names cloud only as a service the company buys: '" + quote(p, "third-party providers of data hosting or cloud services") + "'"
        assert len(re.findall(r"\bcloud\b", t, re.I)) == 2, last
    assert not re.search(r"\bstreaming\b|crude oil|\bcoal\b|refiner|oil and gas|electric vehicle|crypto|blockchain|digital currenc", t, re.I), last
    n = {"ECOMMERCE": f"{doc} names e-commerce {e}", "STREAMING": f"{doc} does not contain the word (asserted)",
         "ENERGY_TRANSITION": f"{doc} names no business in crude oil, coal or refining (asserted)"}
    if last >= 2018:                               # live from 2020
        n["EV"] = f"{doc} does not mention electric vehicles (asserted)"
    if last >= 2019:                               # live from 2020-10-21
        n["CRYPTO"] = f"{doc} does not mention cryptocurrencies (asserted)"
    return n, cloud


def excl(v):
    """FY2017 leaves the EPS history; its GAAP figure, revenues and shares stay"""
    v["eps_excluded"] = {}
    if "2017" in v["eps_gaap"]:
        v["eps_normalized"].pop("2017", None)
        v["eps_sources"].pop("2017", None)
        e = v["eps_gaap"]["2017"]
        v["eps_excluded"]["2017"] = TAX17(*{0.27: (1182, 0.27, 1.91), 0.29: (1283, 0.29, 1.92)}[e])


def norm_text(v, last):
    old = ", ".join(f"{k} {PAIRS[k]}" for k in sorted(PAIRS) if last - 10 < int(k) <= 2009)
    return (NORM10 + "; " + (old + " (these per share as first published, before the split of 2012); " if old else "")
            + ", ".join(f"{k} GAAP {usd(v['eps_gaap'][k])}" for k in sorted(v["eps_basis"]))
            + (f"; 2017 left out ({v['eps_excluded']['2017']})" if v["eps_excluded"] else "")
            + (f"; {', '.join(k for k in v['eps_gaap'] if v['eps_gaap'][k] == 1.57)} from continuing operations, {DISC}" if 1.57 in v["eps_gaap"].values() else ""))


KEEP = ("eps_normalized", "eps_sources", "eps_gaap", "eps_gaap_sources", "revenue_usd_b", "revenue_sources", "diluted_shares_m", "shares_sources")


def vint(sid, last, whys, rel):
    """one 10-K vintage on the chain: the years it reports replace the earlier 10-K's, the oldest year leaves"""
    p, prev = D[sid], (V or BASE["history_vintages"])[-1]
    y, fl, cont = str(last), f"FY{last % 100:02d}", last in (2017, 2018)
    v = {k: copy.deepcopy(prev[k]) for k in ("company", "exchange", "business_line", "margin_signal_name", *KEEP, "eps_company", "eps_company_sources")}
    eps3 = stmt(p, r"Diluted net income per share from continuing operations\d?" if cont else r"Diluted Net Income Per Share\d?")
    rev3, sh = stmt(p, "NET OPERATING REVENUES|Net Operating Revenues"), stmt(p, "(?i:average shares outstanding — diluted)")
    if last < 2020:                                # the FY2020 10-K has no five-year table: its statement of income's three years
        six = r"^(?i:SUMMARY OF OPERATIONS)"
        rev, eps = row(p, "Net operating revenues", 5, after=six), row(p, r"Diluted net income from continuing operations\d?" if cont else "Diluted net income", 5, after=six)
        assert eps[:3] == eps3 and rev[:3] == rev3, sid
    else:
        rev, eps = rev3, eps3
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
    excl(v)
    for k in KEEP:
        v[k] = {a: v[k][a] for a in sorted(v[k]) if int(a) > last - 10}
        assert len(v[k]) == 10 - (k in ("eps_normalized", "eps_sources")), (sid, k)
    assert set(v["eps_excluded"]) == {"2017"}
    oi = stmt(p, "OPERATING INCOME|Operating Income")
    pt = stmt(p, "INCOME FROM CONTINUING OPERATIONS BEFORE INCOME TAXES|Income Before Income Taxes")
    tax = stmt(p, "Income taxes from continuing operations" if cont else "Income taxes")
    cf, cx = stmt(p, "(?i:Net cash provided by operating activities)")[0], -stmt(p, "Purchases of property, plant and equipment")[0]
    two = [next(cells(z.split("|", 1)[1]) for z in text(p)[1] if z.split("|")[0].strip() == lab and len(cells(z.split("|", 1)[1])) == 2)[0]
           for lab in ("Cash and cash equivalents", "Short-term investments", "Marketable securities")]
    seg = [third(p, 0, SEG[last]), third(p, 1, SEG[last])]
    to_disc = {2017: (42, 0), 2018: (564, 42)}.get(last, (0, 0))      # sales to the discontinued bottler are between segments, in no segment's third-party line
    assert [sum(x) + d for x, d in zip(seg, to_disc)] == rev[:2], sid
    if last in (2017, 2018):
        assert row(p, "Intersegment")[7] == to_disc[0], sid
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
    v["normalization"] = norm_text(v, last)
    v["sources"] = [sid] + sorted({*v["eps_sources"].values(), *v["revenue_sources"].values(), *v["shares_sources"].values(), rel} - {sid}, key=lambda x: int(x[2:]))
    a = next(q["fy_actual"] for q in PR if q["quarter"] == f"Q4 {last}")
    for k, w in (("eps", eps[0]), ("eps_gaap", v["eps_gaap"][y]), ("revenue_usd_b", v["revenue_usd_b"][y]), ("diluted_shares_m", v["diluted_shares_m"][y]),
                 ("margin", v["prev_fy_margin"]), ("tax_rate", v["tax_rate"]), ("fcf_b", v["fcf_b"]), ("volume", v["prev_fy_volume"]), ("cash_b", v["cash_b"]),
                 ("check_pretax_margin", v["check_pretax_margin"]), ("sales_growth", v["prev_fy_sales_growth"])):
        assert a[k] == w, (sid, k, a[k], w)
    assert a.get("excluded") == v["eps_excluded"].get(y), sid
    V.append(v)


def seg_lines(p, names, n, j, j0, after):
    lab = lambda x: x.replace("Middle East and Africa", "Middle East & Africa")  # noqa: E731
    rc = [row(p, lab(x), n, after=after) for x in names]
    tot = row(p, "Consolidated", n, after=after)
    assert abs(sum(r[j] for r in rc) - tot[j]) < 0.5 and abs(sum(r[j0] for r in rc) - tot[j0]) < 0.5
    return [[x, round(r[j] / 1e3, 6), pct1(r[j0], r[j])] for x, r in zip(names, rc)], tot[j], tot[j0]


def recast(sid, fl, cq, g=None, **moved):
    """a recast 8-K, a vintage from its own day: only what the filing moves changes"""
    v = copy.deepcopy(V[-1])
    quote(path(ROWS_ACC[sid], "8-K__*.rows.txt"), cq)
    day = SOURCES[sid]["published"]
    v.update(published=day, sources=[sid] + v["sources"], recast=True, **moved)
    if g:
        assert g != v["groups"], sid
        v.update(groups=g, groups_basis=f"{fl} revenues from third parties by operating segment, as recast (8-K of {day})")
    V.append(v)
    return v


W = "The Coca-Cola Company is the world's largest beverage company."
W2 = "The Coca-Cola Company is the world's largest nonalcoholic beverage company."
R2 = "The nonalcoholic beverage segment of the commercial beverage industry is highly competitive"
OB = "Obesity and other health-related concerns may reduce demand for some of our products."
ROWS_ACC = {"KO84": "0000021344-18-000012", "KO93": "0000021344-19-000019", "KO95": "0001628280-19-008450", "KO97": "0000021344-19-000039"}
vint(F17, 2017, [W, R2, OB], "KO82")
# 2018-04-04: the segment lines, and operating income without the pension costs other than service cost
p = D[R18]
g18, t17, t16 = seg_lines(p, OLD6, 6, 4, 5, r"^Reported Net Operating Revenues — Third Party$")
assert (t17, t16) == (35368, 41863)
o17 = row(p, "Consolidated", 6, after=r"^Reported Operating Income \(Loss\)$")[4]
recast(R18, "FY17", "the Company reclassified the non–service cost components of net periodic pension cost and net periodic postretirement benefit cost, along with certain other "
       "benefit plan charges and curtailment charges, from operating income to other income (loss) – net in our statements of income.", g18,
       prev_fy_margin=round(o17 / 35410 * 100, 2), prev_fy_margin_note=f"FY17 GAAP operating income ${o17:,.0f}M as recast for pension costs / net operating revenues $35,410M "
       f"(8-K of {SOURCES[R18]['published']})")
vint(F18, 2018, [W2, R2, OB], "KO91")
# 2019-04-01: the new segment, Global Ventures
g19, t18, t17 = seg_lines(D[R19], NEW7, 11, 4, 9, r"^Net Operating Revenues — Third Party$")
assert (t18, t17) == (31292, 35368)
recast(R19, "FY18", 'effective January 1, 2019, The Coca-Cola Company (the "company") established a new operating segment, Global Ventures', g19)
# 2019-06-28: the African bottler back in continuing operations, FY2017 and FY2018
p = D[A19]
inc = {k: row(p, lab, 8) for k, lab in (("rev", "Net Operating Revenues"), ("oi", "Operating Income"), ("pt", "Income Before Income Taxes"), ("tax", "Income taxes"),
                                        ("ni", r"Consolidated Net Income \(Loss\)"), ("eps", r"Diluted Net Income \(Loss\) Per Share 1"), ("sh", "Average Shares Outstanding Assuming Dilution"),
                                        ("co", r"Comparable Diluted Net Income Per Share \(Non-GAAP\)"))}
gaf, t18, t17 = seg_lines(p, NEW7, 8, 5, 7, r"^Net Operating Revenues — Third Party$")
f = {k: (x[5], x[7]) for k, x in inc.items()}      # FY2018, FY2017
assert f["rev"] == (t18, t17) and f["eps"] == (1.5, 0.29) and f["ni"][1] == 1283 and f["co"] == (2.08, 1.92) and f["sh"] == (4299, 4324)
cb = [row(p, lab, 6)[4] for lab in ("Cash and cash equivalents", "Short-term investments", "Marketable securities")]
v = recast(A19, "FY18", "the company will begin presenting the financial results of CCBA within its results from continuing operations in the second quarter of 2019.", gaf,
           prev_fy_margin=round(f["oi"][0] / f["rev"][0] * 100, 2),
           prev_fy_margin_note=f"FY18 GAAP operating income ${f['oi'][0]:,.0f}M / net operating revenues ${f['rev'][0]:,.0f}M, as recast with the African bottler (8-K of {SOURCES[A19]['published']})",
           check_pretax_margin=round(f["pt"][0] / f["rev"][0] * 100, 2), check_note=f"FY18 GAAP income before income taxes ${f['pt'][0]:,.0f}M / net operating revenues, as recast",
           tax_rate=round(f["tax"][0] / f["pt"][0], 4), tax_note=f"FY18 income taxes ${f['tax'][0]:,.0f}M / GAAP pre-tax ${f['pt'][0]:,.0f}M, as recast (8-K of {SOURCES[A19]['published']})",
           prev_fy_sales_growth=pct1(f["rev"][1], f["rev"][0]), franchise_source=f"FY2018 10-K; revenues as recast, 8-K of {SOURCES[A19]['published']}", cash_b=round(sum(cb) / 1e3, 3))
for k, i in (("2018", 0), ("2017", 1)):
    v["eps_gaap"][k], v["eps_gaap_sources"][k] = f["eps"][i], A19
    v["revenue_usd_b"][k], v["revenue_sources"][k] = round(f["rev"][i] / 1e3, 6), A19
    v["eps_company"][k], v["eps_company_sources"][k] = f["co"][i], A19
v["eps_normalized"]["2018"], v["eps_sources"]["2018"] = f["eps"][0], A19
excl(v)
v["normalization"] = norm_text(v, 2018) + f"; 2017 and 2018 as recast with the African bottler in continuing operations (8-K of {SOURCES[A19]['published']})"
# 2019-09-20: the same statements in the recast annual report; only the cash flows are new
p = D[S19]
assert stmt(p, "NET OPERATING REVENUES")[:2] == list(f["rev"]) and stmt(p, "OPERATING INCOME")[:2] == list(f["oi"]) and stmt(p, r"DILUTED NET INCOME PER SHARE\d?")[:2] == list(f["eps"])
assert third(p, 0, NEW7) == [round(x[1] * 1e3) for x in gaf]
cf, cx = stmt(p, "Net cash provided by operating activities")[0], -stmt(p, "Purchases of property, plant and equipment")[0]
recast(S19, "FY18", "update historical consolidated financial information and related disclosures and certain forward-looking statements contained in the 2018 Form 10-K to reflect the "
       "inclusion of the financial results of CCBA within the Company's results from continuing operations", fcf_b=round((cf - cx) / 1e3, 3),
       fcf_note=f"operating cash flow ${cf:,.0f}M less purchases of property, plant and equipment ${cx:,.0f}M, as recast (8-K of {SOURCES[S19]['published']})")
vint(F19, 2019, [W2, R2, OB], "KO99")
vint(F20, 2020, ["The Coca-Cola Company is a total beverage company", "The nonalcoholic and alcoholic beverage segments of the commercial beverage industry are highly competitive", OB], "KO105")

# ── outlooks: display only, but for the 2019 revenue guide ──
GUIDES = []
W20 = src("KO101", "0001104659-20-036458", "Coca-Cola 8-K of 2020-03-20 (Item 8.01): the full-year guidance is no longer expected to be met", "the withdrawn outlook", "8-K__*.rows.txt")


def outlook(sid, fy, s, unused, off_basis=None, rev=None, fx=None, doc=None):
    """off_basis: what the release's numeric outlook measures when it is not the model's measure (the PEP rule). rev: a guide of net revenues excluding currency with
    acquisitions, divestitures and structural items in, the measure the model's own growth row has (percent, low and high); fx: the guided currency effect"""
    g = {"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc or SOURCES[sid]["title"].split(" results")[0].replace("Coca-Cola ", "") + " release",
         "display": quote(D[sid], s), "unused": unused}
    if off_basis:
        g["off_basis"] = off_basis
    if rev:
        lo, hi = rev
        assert re.search(rf"\b{lo}%" + (rf" to {hi}%" if hi != lo else "") + " growth in comparable currency neutral net revenues", s), s
        g["revenue_guide"] = list(rev)
        g["revenue_fx"] = list(fx[0])
        q = quote(D[sid], fx[1])
        assert all(f"{-x}%" in q for x in fx[0]), q
    GUIDES.append(g)


ORG = "organic revenue leaves out acquisitions, divestitures and structural changes"
CMP = "comparable EPS also leaves out a hedge mark-to-market"
OB2 = "organic revenue growth and comparable EPS, measures the model does not use"


def eps_words(sid, s):
    return f"{ORG}; the EPS outlook is '{quote(D[sid], s)}', and {CMP}"


E18 = "Comparable EPS from continuing operations (non-GAAP): 8% to 10% growth versus $1.91 in 2017"
for sid, s in (("KO82", "Approximately 4% growth in organic revenues (non-GAAP)"), ("KO85", "Approximately 4% growth in organic revenues (non-GAAP)"),
               ("KO86", "At least 4% growth in organic revenues (non-GAAP)"), ("KO88", "At least 4% growth in organic revenues (non-GAAP)")):
    outlook(sid, 2018, s, eps_words(sid, E18), OB2)
CEP = "comparable EPS, a measure the model does not use"
E19 = "-1% to 1% growth versus $2.08 in 2018 in comparable EPS (non-GAAP)"
for sid, s, e, r, x in (
        ("KO91", "12% to 13% growth in comparable currency neutral net revenues (non-GAAP) including an 8% to 9% tailwind from acquisitions, divestitures and structural items",
         "Comparable EPS from continuing operations (non-GAAP): -1% to 1% growth versus $2.08 in 2018", (12, 13), ((-4, -3), "Comparable net revenues (non-GAAP): 3% to 4% currency headwind")),
        ("KO94", "12% to 13% growth in comparable currency neutral net revenues (non-GAAP), including an 8% to 9% tailwind from acquisitions, divestitures and structural items",
         "-1% to 1% growth versus $2.08 in 2018 in comparable EPS from continuing operations (non-GAAP)", (12, 13), ((-4, -3), "Comparable net revenues (non-GAAP): 3% to 4% currency headwind")),
        ("KO96", "12% growth in comparable currency neutral net revenues (non-GAAP), including a 7% tailwind from acquisitions, divestitures and structural items", E19, (12, 12),
         ((-4, -4), "Comparable net revenues (non-GAAP): 4% currency headwind")),
        ("KO98", "At least 12% growth in comparable currency neutral net revenues (non-GAAP), including a 7% tailwind from acquisitions, divestitures and structural items", E19, (12, 12),
         ((-5, -4), "Comparable net revenues (non-GAAP): 4% to 5% currency headwind"))):
    outlook(sid, 2019, s, f"the EPS outlook is '{quote(D[sid], e)}', and {CMP}", CEP, r, x)
outlook("KO99", 2020, "The company expects to deliver approximately 5% growth in organic revenues (non-GAAP)",
        eps_words("KO99", "the company expects to deliver comparable EPS (non-GAAP) of approximately $2.25 versus $2.11 in 2019, a 7% increase."), OB2)
outlook(W20, 2020, "we do not expect to achieve our previously provided full year guidance", "the outlook is withdrawn, with no figure in its place", doc="8-K of 2020-03-20")
for sid in ("KO102", "KO103", "KO104"):
    outlook(sid, 2020, "there is uncertainty around its ultimate impact; therefore, the company's full year financial and operating results cannot be reasonably estimated at this time.",
            "no figure for the year's revenues or EPS")
TC = quote(D["KO105"], "Tax Court issued an opinion in the company's 2015 litigation with the Internal Revenue Service (IRS) involving transfer pricing tax adjustments.")
outlook("KO105", 2021, "The company expects to deliver organic revenue (non-GAAP) percentage growth of high single digits.",
        eps_words("KO105", "the company expects to deliver comparable EPS (non-GAAP) percentage growth of high single digits to low double digits versus $1.95 in 2020.")
        + f"; the release also reports the tax dispute: '{TC}'", OB2)
IRS = "; the outlook leaves out '{}'"
for sid, s, e in (("KO107", "The company expects to deliver organic revenue (non-GAAP) percentage growth of high single digits.",
                   "the company expects to deliver comparable EPS (non-GAAP) percentage growth of high single digits to low double digits versus $1.95 in 2020."),
                  ("KO109", "The company expects to deliver organic revenue (non-GAAP) growth of 12% to 14%.",
                   "the company expects to deliver comparable EPS (non-GAAP) growth of 13% to 15% versus $1.95 in 2020."),
                  ("KO110", "The company expects to deliver organic revenue (non-GAAP) growth of 13% to 14%.",
                   "the company expects to deliver comparable EPS (non-GAAP) growth of 15% to 17% versus $1.95 in 2020.")):
    outlook(sid, 2021, s, eps_words(sid, e) + IRS.format(quote(D[sid], "any potential payments related to the ongoing tax litigation with the U.S. Internal Revenue Service")), OB2)
GUIDES.sort(key=lambda g: g["published"])

# ── dividends and repurchases: the rate from the first filing read that states it ──
money = lambda q: f"{q:.2f}"  # noqa: E731
QD = {.39: (F17, "Board of Directors increased our quarterly dividend by 5 percent, raising it to $0.39 per share"),
      .40: (F18, "Board of Directors increased our regular quarterly dividend by 2.6 percent, raising it to $0.40 per share"),
      .41: (F19, "Board of Directors increased our regular quarterly dividend to $0.41 per share"),
      .42: (F20, "Board of Directors increased our regular quarterly dividend to $0.42 per share")}
DIV = []


def cap(sid, q, s):
    if q == .37:                                   # the FY2016 10-K's rate, the last record of 2017's
        fs, note = BASE["dividends"][-1]["rate_source"], BASE["dividends"][-1]["note"]
        assert BASE["dividends"][-1]["quarterly"] == .37
    else:
        fs, fq = QD[q]
        note = f"${money(q)} a quarter: '{quote(D[fs], fq)}' ({SOURCES[fs]['title'].replace(NAME + ' ', '')})"
    t = SOURCES[sid]["title"].replace(NAME + " ", "").replace("Coca-Cola ", "").replace(" results (8-K exhibit 99.1)", " release")
    DIV.append({"published": SOURCES[sid]["published"], "source": sid, "rate_source": fs, "quarterly": q, "note": note,
                "capital": f"dividend ${money(q)} a quarter; repurchases: '{quote(D[sid], s)}' ({t})"})


PLAN = "In 2012, the Board of Directors authorized a share repurchase program of up to 500 million shares of the Company's common stock."
B1 = "Net share repurchases (non-GAAP): Approximately $1.0 billion"
cap("KO82", .37, B1)
cap(F17, .39, PLAN)
for sid in ("KO85", "KO86", "KO88"):
    cap(sid, .39, B1)
OFFS = "hare repurchases to offset dilution from employee stock-based compensation plans"
cap("KO91", .39, "S" + OFFS)
cap(F18, .40, PLAN)
for sid in ("KO94", "KO96"):
    cap(sid, .40, "S" + OFFS)
cap("KO98", .40, "Expect s" + OFFS)
cap(F19, .41, "In 2019, our Board of Directors authorized a new plan for the Company to purchase up to an additional 150 million shares of our common stock.")
cap(F20, .42, "During 2020, the Company did not repurchase common stock under the share repurchase plan authorized by our Board of Directors.")

# ── announced and closed deals: text only ──
Q8 = "10-Q__*.rows.txt"
S_CO = src("KO87", "0001104659-18-054636", "Coca-Cola 8-K of 2018-08-31 (exhibit 99.1): the agreement to buy Costa Limited", "the agreed purchase", E1)
S_CA = src("KO89", "0000021344-18-000042", f"{NAME} Q3 2018 10-Q", "the sale of the Canadian bottlers", Q8)
S_CC = src("KO90", "0001104659-19-001190", "Coca-Cola 8-K of 2019-01-08 (exhibit 99.1): the purchase of Costa Limited completed", "the completed purchase", E1)
S_AF = src("KO108", "0001552781-21-000224", "Coca-Cola 8-K of 2021-04-19 (exhibit 99.1): the African bottler to be listed", "the planned listing", E1)
deal = lambda sid, status, lead, s, doc: {"published": SOURCES[sid]["published"], "source": sid, "status": status, "text": f"{lead}: '{quote(D[sid], s)}' ({doc})"}  # noqa: E731
D["KO95w"] = path(ROWS_ACC["KO95"], "8-K__*.rows.txt")
DEALS = [deal(S_CO, "pending", "the coffee company Costa, agreed", "The acquisition of Costa from parent company Whitbread PLC is valued at $5.1 billion", "8-K of 2018-08-31"),
         deal(S_CA, "pending", "the bottlers in Canada sold (the purchase of the coffee company Costa is still pending)",
              "On September 28, 2018, the Company completed its North America refranchising with the sale of its Canadian bottling operations.", "Q3 2018 10-Q"),
         deal(S_CC, "completed", "the coffee company Costa, bought",
              "it has completed the acquisition of Costa Limited from Whitbread PLC. The $4.9 billion transaction follows approval from regulatory authorities", "8-K of 2019-01-08"),
         {"published": SOURCES[A19]["published"], "source": A19, "status": "completed", "text": "the African bottler, a discontinued operation since 2017, will be kept: '" + quote(
             D["KO95w"], "The company now intends to maintain its majority stake in CCBA for the foreseeable future.") + f"' (8-K of {SOURCES[A19]['published']})"},
         deal("KO99", "completed", "the rest of the dairy company fairlife, bought", "the company acquired full ownership of the value-added dairy business, fairlife, LLC.", "Q4 2019 release"),
         deal(S_AF, "pending", "the African bottler to be listed", "The Coca-Cola Company and Coca-Cola Beverages Africa (CCBA) today announced plans to list CCBA as a publicly traded company.",
              "8-K of 2021-04-19")]

# ── the price series against the 10-Ks' own price tables ──
QE = {2016: ("04-01", "07-01", "09-30", "12-31"), 2017: ("03-31", "06-30", "09-29", "12-31")}      # the company's quarter ends; later 10-Ks give no price table


def price_check(p, ys_, k):
    worst = 0
    for n, y in enumerate(ys_):
        for i, e in enumerate(("First", "Second", "Third", "Fourth")):
            hi, lo = row(p, rf"{e} quarter ?[\d,]*", 3, after=r"high and low market prices", nth=n)[:2]
            a = QE[y][i - 1] if i else "00-00"
            ds = [d for d in TDAYS if d[:4] == str(y) and a < d[5:] <= QE[y][i]]
            worst = max(worst, abs(max(PX[d][0] for d in ds) * k / hi - 1), abs(min(PX[d][1] for d in ds) * k / lo - 1))
    return round(worst * 100, 2)


CHK = {f"FY{y} 10-K, {y} and {y - 1}": price_check(D[s], (y, y - 1), k) for s, y, k in ((F17, 2017, 1),)}
print("largest gap between the quarterly highs and lows and the 10-Ks', %:", CHK)
assert max(CHK.values()) < 0.1, CHK

OUT = {"_doc": "Dated facts for the KO retrospectives (retro/README.md, 'KO'). Generated by retro/generators/ko/gen_ko.py (2008-2009), gen_ko_2010.py (2010-2013), "
               "gen_ko_2014.py (2014-2017) and gen_ko_2018.py (2018-2021) from the company's filings; do not edit by hand."}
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
ids = sorted(SOURCES, key=lambda x: int(x[2:]))
assert [SOURCES[i]["published"] for i in ids] == sorted(SOURCES[i]["published"] for i in ids), "source ids follow the dates"
js = json.dumps(OUT, ensure_ascii=False, indent=1) + "\n"
json.dump({p: list(dict.fromkeys(s)) for p, s in CHECK.items()}, open(os.path.join(SP, "checklist_ko_2018.json"), "w"), ensure_ascii=False, indent=1)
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
