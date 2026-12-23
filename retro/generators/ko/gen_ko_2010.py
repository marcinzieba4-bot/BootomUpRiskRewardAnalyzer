#!/usr/bin/env python3
"""Extend retro/facts/KO.json with 2010-2013 from The Coca-Cola Company's own filings (edgar.py's converted documents).

It loads the sheet, keeps the facts of 2008-2009 (gen_ko.py's, asserted unchanged by a hash) and appends the facts published from
2010-01-01 to 2013-12-31. As in gen_ko.py every figure is read from its own labelled row, every rate and change is computed, every quoted
sentence is found in its own filing and written to the verbatim checklist. The downloads (keep them outside the repository):

    python3 retro/tools/edgar.py index 21344 <dir>
    python3 retro/tools/edgar.py fetch 21344 <dir> --from 2010-01-01 --to 2013-12-31 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A

    python3 -I retro/generators/ko/gen_ko_2010.py --filings <dir> [--out retro/facts/KO.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_ko_2010.json

What changes against 2008-2009 (retro/README.md, "KO 2010-2013"): from the Q4 2010 release the company's figures after items impacting
comparability also leave out the mark-to-market of hedges of future transactions, a timing item, so from FY2010 EPS and from that print
the margin and the quarter's EPS are GAAP (the PEP 2008 core rule); the 2-for-1 split of 2012; a per-share recast and a segment recast.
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
START, CUT = "2010-01-01", "2013-12-31"
CIK = 21344
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("KO")
off = chart["meta"]["gmtoffset"]
_q = chart["indicators"]["quote"][0]
PX = {}                                            # (high, low) on the basis after the 2012 split; doubled before it, as traded
SPLIT_DAY = "2012-08-13"
for t, h, l in zip(chart["timestamp"], _q["high"], _q["low"]):
    if h is not None:
        d = dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
        if "2008-01-01" <= d <= CUT:
            k = retro_tool.split_factor(chart, CUT)
            PX[d] = (h * k, l * k)
TDAYS = sorted(PX)
# ── the sheet of 2008-2009, unchanged ──
BASE_SHA = "f1df29c6586681de96f21d4a14c5ce7dc51c31a05533780498deed3e2855c74d"
with open(A.out, encoding="utf-8") as fh:
    BASE = json.load(fh)
LISTS = ("history_vintages", "prints", "guides", "dividends", "deals", "listings", "events", "splits", "distributions", "company_names")
for k in LISTS:
    BASE[k] = [x for x in BASE[k] if x["published"] < START]
BASE["sources"] = {k: v for k, v in BASE["sources"].items() if v["published"] < START}
BASE["price_check_pct"] = {k: v for k, v in BASE["price_check_pct"].items() if re.match(r"FY200[68] ", k)}
BASE.pop("_doc")
assert hashlib.sha256(json.dumps(BASE, sort_keys=True, ensure_ascii=False).encode()).hexdigest() == BASE_SHA, "a fact of 2008-2009 changed"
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
HEDGE = ("unrealized mark-to-market gains of $29 million related to non-designated hedges that are associated with underlying transactions "
         "expected to occur in a future period")
CORE = f"the company's figures after items also leave out '{HEDGE}' (Q4 2010 release), a timing item, so GAAP stands (the PEP 2008 core rule)"


def recon_old(p, oi, eps):
    """the reconciliation table (one line per caption) with this GAAP operating income and diluted EPS:
    (revenues, operating income, EPS) after the items"""
    ls = text(p)[1]
    lab = lambda x: re.sub(r"\s+", " ", x.split("|")[0]).strip()  # noqa: E731
    for i, x in enumerate(ls):
        if "|" not in x or lab(x) != "Operating Income":
            continue
        v = cells(x.split("|", 1)[1])
        if len(v) < 3 or v[0] != oi or not any(abs(v[j] - sum(v[:j])) <= 1 for j in range(1, len(v))):
            continue
        e = next(y for y in ls[i:] if re.match(r"Diluted Net Income Per Share \|", y))
        ev = cells(e.split("|", 1)[1])
        if ev[0] != eps:
            continue
        r = next(y for y in reversed(ls[:i]) if lab(y) == "Net Operating Revenues")
        for y in (r, x, e):
            y = re.sub(r"\s+", " ", y).strip()
            CHECK.setdefault(p, []).append(y)
            LAST_ROW.append(y)
        return after_items(cells(r.split("|", 1)[1]), 1)[1], after_items(v, 1)[1], after_items(ev, 0.021)[1]
    raise AssertionError((os.path.basename(p), oi, eps, "no reconciliation table"))


def recon_new(p, k, rev, oi, eps):
    """the later layout (one column per caption): the k-th operating table and the k-th EPS table (0 the period, 1 the year before)"""
    ls = [re.sub(r"\s+", " ", x).strip() for x in text(p)[1]]
    pairs = []
    for i, x in enumerate(ls):
        if re.match(r"Reported \(GAAP\)( — As Adjusted)?\d? \|", x):
            j = next(j for j in range(i, len(ls)) if ls[j].startswith("After Considering Items (Non-GAAP) |"))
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
NEXT = {1: "Q2 print (mid-July)", 2: "Q3 print (mid-October)", 3: "Q4 and full-year print (mid-February)", 4: "Q1 print (mid-April)"}
GAAP_FROM = (2010, 4)
ROWFX = r"% Change (-|—) Currency Neutral After Considering Items \(Non-GAAP\)"
FA = {}


def prt(sid, acc, q, fy, release, vquote, volume, fx, reval, eps_gaap, structural, fya=None):
    p = path(acc, E1)
    quarter = f"Q{q} {fy}"
    gaap = (fy, q) >= GAAP_FROM
    src(sid, acc, f"Coca-Cola {quarter} results (8-K exhibit 99.1)", f"{quarter}: unit case volume, net operating revenues, costs, operating income and EPS "
        "as reported and after items impacting comparability, cash and debt")
    D[sid] = p
    day, when = SOURCES[sid]["published"], SOURCES[sid]["filed"]
    assert "before the open" in when, (quarter, when)
    hedged = bool(re.search(r"non-?designated", text(p)[0], re.I))
    assert hedged == gaap, (quarter, "the hedge mark-to-market is among the items from the Q4 2010 release, not before")
    k0 = len(LAST_ROW)
    tm = r"^Three Months Ended$"
    three = lambda lab: row(p, lab, after=tm)[:2]  # noqa: E731
    rev, cogs, sga, oi = (three(x) for x in ("Net Operating Revenues", "Cost of goods sold", "Selling, general and administrative expenses", "Operating Income"))
    assert pct1(rev[1], rev[0]) - 0.55 < reval < pct1(rev[1], rev[0]) + 0.55, (quarter, rev, reval)
    DE, SH = r"Diluted Net Income Per Share ?(\*|[\d,]+)?", r"Average Shares Outstanding ?[—-] ?Diluted ?(\*|[\d,]+)?"
    e = row(p, DE, after=tm)[:2]
    assert e == list(eps_gaap), (quarter, e)
    old = (fy, q) <= (2011, 1)
    aft = [recon_old(p, o, x) if old else recon_new(p, k, r, o, x) for k, (r, o, x) in enumerate(zip(rev, oi, e))]
    adj, ec = [a[1] for a in aft], [a[2] for a in aft]
    sh = row(p, SH, after=tm)[0]
    bs = r"Condensed Consolidated Balance Sheets"
    bal = lambda lab: row(p, lab, 2, after=bs)[0]  # noqa: E731
    cash = [bal("Cash and cash equivalents")] + ([bal("Short-term investments")] if (fy, q) != (2009, 4) else []) + [bal("Marketable securities")]
    debt = [bal(x) for x in ("Loans and notes payable", "Current maturities of long-term debt", "Long-Term Debt")]
    tc = row(p, "Total Company")
    assert tc[:2] == [volume, reval], (quarter, tc)
    quote(p, vquote)
    assert re.search(rf"\b{volume}%", vquote), quarter
    if (fy, q) <= (2010, 4):
        fxq = quote(p, f"Currency neutral net operating revenue growth after considering items impacting comparability is {fx}%.")
    elif (fy, q) == (2011, 1):                      # the first table, one line per caption: its last column
        i = next(i for i, x in enumerate(text(p)[1]) if x.strip() == "Currency Neutral:")
        quote(p, "% Change - Currency Neutral After Considering Items (Non-GAAP)*")
        x = next(x for x in text(p)[1][i:] if x.startswith("Net Operating Revenues |"))
        assert cells(x.split("|", 1)[1])[-1] == fx and len(cells(x.split("|", 1)[1])) == 6, x
        fxq = f"% Change - Currency Neutral After Considering Items (Non-GAAP): net operating revenues {fx}"
        CHECK[p].append(x.strip())
    else:
        assert row(p, ROWFX)[0] == fx, (quarter, row(p, ROWFX))
        fxq = f"% Change - Currency Neutral After Considering Items (Non-GAAP): net operating revenues {fx}"
    st = None
    if structural:
        st, sq = structural
        if sq == "row":
            assert row(p, r"% Structural Impact")[0] == st, quarter
        else:
            quote(p, sq)
    gm, gm0 = (1 - cogs[0] / rev[0]) * 100, (1 - cogs[1] / rev[1]) * 100
    use, den = (oi, rev) if gaap else (adj, [aft[0][0], aft[1][0]])
    raw = {"rev_m": rev[0], "rev_prior_m": rev[1], "cogs_m": cogs[0], "cogs_prior_m": cogs[1], "sga_m": sga[0], "sga_prior_m": sga[1],
           "oi_m": use[0], "oi_prior_m": use[1], "oi_gaap_m": oi[0], "oi_gaap_prior_m": oi[1], "stated_growth": reval, "stated_exfx": fx}
    assert den[0] == rev[0], (quarter, "an item in this quarter's revenues")
    if den[1] != rev[1]:
        raw["oi_rev_prior_m"] = den[1]             # the year-ago quarter's revenues after the items, the base of its margin after the items
    m, m0 = use[0] / den[0] * 100, use[1] / den[1] * 100
    x = ec if not gaap else e
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "release": release, "release_time": when, "source": sid, "basis": "GAAP" if gaap else "after items",
         "raw": raw, "rows": [], "volume_pct": volume, "volume_quote": vquote, "sales_b": round(rev[0] / 1000, 3), "sales_pct": pct1(rev[1], rev[0]),
         "sales_exfx_pct": fx, "structural_pts": st, "gross_margin": round(gm, 2), "gross_margin_prior": round(gm0, 2), "gross_bp": round((gm - gm0) * 100 + 0.0, 1),
         "sga_pct": pct1(sga[1], sga[0]), "sga_gap": round((sga[0] / sga[1] - rev[0] / rev[1]) * 100 + 0.0, 1), "op_margin": round(m, 2), "op_margin_prior": round(m0, 2),
         "margin_bp": round((m - m0) * 100 + 0.0, 1), "eps_q": x[0], "eps_q_prior": x[1], "eps_q_gaap": e[0], "eps_q_gaap_prior": e[1],
         "eps_pct": pct1(x[1], x[0]), "diluted_shares_m": sh, "cash_b": round(sum(cash) / 1000, 3),
         "debt_note": f"loans, notes and long-term debt ${sum(debt) / 1e3:.3f}B",
         "rev_note": f"net operating revenues ${rev[0]:,.0f}M vs ${rev[1]:,.0f}M a year earlier; {fx:+d}% excluding currency ('{fxq}')",
         "volume_note": f"unit case volume {volume:+d}% ('{vquote}')"}
    if len(cash) == 3:
        d["cash_label"] = "Cash, short-term investments and marketable securities"
    if gaap:
        d["margin_note"] = (f"operating income as reported ${oi[0]:,.0f}M vs ${oi[1]:,.0f}M (after items impacting comparability, a hedge mark-to-market among them, "
                            f"${adj[0]:,.0f}M vs ${adj[1]:,.0f}M)")
        d["eps_note"] = f"diluted EPS as reported {usd(e[0])} vs {usd(e[1])} (after those items {usd(ec[0])} vs {usd(ec[1])})"
    else:
        d["margin_note"] = f"operating income after items impacting comparability ${adj[0]:,.0f}M vs ${adj[1]:,.0f}M (GAAP ${oi[0]:,.0f}M vs ${oi[1]:,.0f}M)"
        if den[1] != rev[1]:
            d["margin_note"] += f", the year-ago quarter without entities deconsolidated under new accounting guidance (revenues ${den[1]:,.0f}M)"
        d["eps_note"] = f"diluted EPS after items impacting comparability {usd(ec[0])} vs {usd(ec[1])} (GAAP {usd(e[0])} vs {usd(e[1])})"
    d["next_print"] = NEXT[q]
    if fya:
        ye = r"^Year Ended$"
        yr = {k: row(p, lab, after=ye)[:2] for k, lab in (("rev", "Net Operating Revenues"), ("oi", "Operating Income"), ("pt", "Income Before Income Taxes"), ("tax", "Income taxes"))}
        g, shy = row(p, DE, after=ye)[:2], row(p, SH, after=ye)[0]
        cf, cx = row(p, "Net cash provided by operating activities", 2)[0], -row(p, "Purchases of property, plant and equipment", 2)[0]
        _, oa, c = recon_old(p, yr["oi"][0], g[0]) if old else recon_new(p, 0, yr["rev"][0], yr["oi"][0], g[0])
        quote(p, fya["quote"])
        assert usd(c) in fya["quote"] and usd(g[0]) in fya["quote"], (c, g)
        assert re.search(rf"\b{fya['volume']}%", quote(p, fya["vquote"])) and row(p, "Total Company", nth=1)[0] == fya["volume"]
        fl = f"FY{fy % 100:02d}"
        oo = yr["oi"][0] if gaap else oa
        d["fy_actual"] = {"fy": fy, "fy_label": fl, "eps": g[0] if gaap else c, "eps_gaap": g[0], "basis": d["basis"], "eps_company": c,
                          "revenue_usd_b": round(yr["rev"][0] / 1000, 6), "diluted_shares_m": shy, "margin": round(oo / yr["rev"][0] * 100, 2),
                          "margin_note": (f"{fl} GAAP operating income ${oo:,.0f}M (after items impacting comparability ${oa:,.0f}M)" if gaap else
                                          f"{fl} operating income after items impacting comparability ${oa:,.0f}M (GAAP ${yr['oi'][0]:,.0f}M)")
                          + f" / net operating revenues ${yr['rev'][0]:,.0f}M (Q4 {fy} release)",
                          "check_pretax_margin": round(yr["pt"][0] / yr["rev"][0] * 100, 2), "check_note": f"{fl} GAAP income before income taxes ${yr['pt'][0]:,.0f}M / net operating revenues",
                          "tax_rate": round(yr["tax"][0] / yr["pt"][0], 4), "tax_note": f"{fl} income taxes ${yr['tax'][0]:,.0f}M / GAAP pre-tax ${yr['pt'][0]:,.0f}M (Q4 {fy} release)",
                          "sales_growth": pct1(yr["rev"][1], yr["rev"][0]), "volume": fya["volume"], "cash_b": d["cash_b"], "fcf_b": round((cf - cx) / 1000, 3),
                          "fcf_note": f"operating cash flow ${cf:,.0f}M less purchases of property, plant and equipment ${cx:,.0f}M (Q4 {fy} release)",
                          "note": (f"GAAP {usd(g[0])}: " + (CORE if fy == 2010 else "GAAP stands, as for FY2010") + f"; '{fya['quote']}'") if gaap else
                          f"{usd(c)} after items impacting comparability (GAAP {usd(g[0])}): '{fya['quote']}'"}
        FA[fy] = dict(eps=d["fy_actual"]["eps"], gaap=g[0], prior=g[1], company=c, oi=oo, oi_after=oa, src=sid)
    d["rows"] = list(dict.fromkeys(LAST_ROW[k0:]))
    PR.append(d)


prt("KO30", "0001104659-10-005529", 4, 2009, "Feb 9", "Strong worldwide unit case volume growth of 5% in the quarter and 3% for the full year", 5, 0, 5, (0.66, 0.43), None,
    {"quote": "Full year reported EPS was $2.93, up 18%, while comparable EPS was down 3% to $3.06 reflecting a negative currency impact.", "volume": 3,
     "vquote": "Strong worldwide unit case volume growth of 5% in the quarter and 3% for the full year"})
prt("KO32", "0001104659-10-020556", 1, 2010, "Apr 20", "Solid worldwide unit case volume growth of 3% in the quarter", 3, 1, 5, (0.69, 0.58),
    (-2, "reflecting a 2% impact due to the deconsolidation of certain entities required by a change in accounting guidance"))
prt("KO33", "0001104659-10-038783", 2, 2010, "Jul 21", "Strong worldwide volume growth of 5% in the quarter", 5, 5, 5, (1.02, 0.88),
    (-2, "offset by a 2% impact due to the deconsolidation of certain entities required by a change in accounting guidance"))
prt("KO35", "0001104659-10-052708", 3, 2010, "Oct 19", "Strong worldwide volume growth of 5% in the quarter", 5, 8, 5, (0.88, 0.81),
    (-3, "a negative 3% impact due to the deconsolidation of certain entities required by a change in accounting guidance"))
prt("KO36", "0001104659-11-005743", 4, 2010, "Feb 9", "Strong worldwide volume growth of 6% in the quarter and 5% for the full year", 6, 45, 40, (2.46, 0.66),
    (37, "a 37% benefit from structural changes, principally related to the CCE transaction"),
    {"quote": "Full-year reported EPS was $5.06, with comparable EPS at $3.49, up 14%.", "volume": 5,
     "vquote": "Strong worldwide volume growth of 6% in the quarter and 5% for the full year"})
prt("KO38", "0001104659-11-022266", 1, 2011, "Apr 26", "Worldwide volume grew a strong 6% in the quarter", 6, 38, 40, (0.82, 0.69), None)
prt("KO39", "0001104659-11-039543", 2, 2011, "Jul 19", "Strong worldwide volume growth of 6% in both the quarter and year-to-date", 6, 41, 47, (1.20, 1.02), None)
prt("KO40", "0001104659-11-056480", 3, 2011, "Oct 18", "The Coca-Cola Company reported worldwide volume growth of 5% in the quarter", 5, 40, 45, (0.95, 0.88), None)
prt("KO41", "0001104659-12-007148", 4, 2011, "Feb 7", "The Coca-Cola Company reported worldwide volume growth of 5% for the full year and 3% during the quarter.", 3, 6, 5, (0.72, 2.46), None,
    {"quote": "Full-year reported EPS of $3.69 and Q4 reported EPS of $0.72 Full-year comparable EPS of $3.84, up 10%", "volume": 5, "vquote": "The Coca-Cola Company reported worldwide volume growth of 5% for the full year and 3% during the quarter."})
prt("KO43", "0000021344-12-000017", 1, 2012, "Apr 17", "The Coca-Cola Company reported worldwide volume growth of 5% for the first quarter", 5, 7, 6, (0.89, 0.82), None)
prt("KO44", "0000021344-12-000034", 2, 2012, "Jul 17", "The Coca-Cola Company reported strong worldwide volume growth of 4% in the second quarter", 4, 7, 3, (1.21, 1.20), None)
prt("KO47", "0000021344-12-000048", 3, 2012, "Oct 16", "The Coca-Cola Company reported strong worldwide volume growth of 4% in the third quarter", 4, 6, 1, (0.50, 0.48), None)
prt("KO48", "0000021344-13-000003", 4, 2012, "Feb 12", "Global volume grew 3% in the quarter", 3, 5, 4, (0.41, 0.36), None,
    {"quote": "Full-year reported EPS was $1.97, up 6%, and comparable EPS was $2.01, up 5%.", "volume": 4, "vquote": "Strong full-year global volume growth of 4%"})
prt("KO51", "0000021344-13-000012", 1, 2013, "Apr 16", "The Coca-Cola Company reported worldwide volume growth of 4% for the first quarter", 4, 1, -1, (0.39, 0.45), None)
prt("KO52", "0000021344-13-000036", 2, 2013, "Jul 16", "The Coca-Cola Company reported worldwide volume growth of 1% in the second quarter", 1, -1, -3, (0.59, 0.61), (-2, "row"))
prt("KO53", "0000021344-13-000044", 3, 2013, "Oct 15", "The Coca-Cola Company reported worldwide volume growth of 2% in the third quarter", 2, 0, -3, (0.54, 0.50), (-4, "row"))

# ── the 10-Ks and the two recasts ────────────────────────────────────────────────────────────────────────────────────────────
F09 = src("KO31", "0001047469-10-001476", f"{NAME} FY2009 10-K", "history vintage FY2009 (2005-2009); the dividend; the 'why'; the agreement with Coca-Cola Enterprises", K)
F10 = src("KO37", "0001047469-11-001506", f"{NAME} FY2010 10-K", "history vintage FY2010 (2006-2010); the dividend; the 'why'", K)
F11 = src("KO42", "0000021344-12-000007", f"{NAME} FY2011 10-K", "history vintage FY2011 (2007-2011); the dividend; the 'why'", K)
S12 = src("KO46", "0000021344-12-000040", "Coca-Cola 8-K of 2012-08-23 (exhibit 99.1): share and per-share data for the split", "FY2011 per share as recast", E1)
F12 = src("KO49", "0000021344-13-000007", f"{NAME} FY2012 10-K", "history vintage FY2012 (2008-2012, as adjusted); the dividend; the 'why'", K)
R13 = src("KO50", "0000021344-13-000009", "Coca-Cola 8-K of 2013-03-21 (exhibit 99.1): reclassified operating segment data", "the segment lines as recast", E1)
N13 = path("0000021344-13-000052", E1)            # the 8-K of 2013-10-24 repeats the recast lines: asserted, not a vintage
V9 = ["Eurasia and Africa", "Europe", "Latin America", "North America", "Pacific", "Bottling Investments", "Corporate"]


def third(p, nth):
    v = row(p, r"Third [Pp]arty", nth=nth)
    if len(v) == len(V9) + 3:                      # a footnote mark after Pacific
        assert v.pop(V9.index("Pacific") + 1) == 1, v
    assert len(v) == len(V9) + 2 and v[-2] == 0 and abs(sum(v[:-1]) - v[-1]) < 0.5, v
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


TESTS = {"2009": "$2.93 against the company's $3.06 after its items (Q4 2009 release): kept",
         "2010": "GAAP $5.06, with a $2.06 gain on the Coca-Cola Enterprises transaction and $0.01 of transaction gains (Q4 2010 release): 1.7 times the EPS without "
                 "those gains, under the mirror test's double, so kept as reported; the company's $3.49 also leaves out the hedge mark-to-market",
         "2011": "GAAP $3.69 against the company's $3.84 after its items (Q4 2011 release): kept",
         "2012": "GAAP $1.97 against the company's $2.01 after its items (Q4 2012 release): kept"}
assert 5.06 / (5.06 - 2.06 - 0.01) < 2
NORM09 = BASE["history_vintages"][-1]["normalization"].split("; 2002 $")[0]
FIRST = "from 2002 the company's figure 'after considering items impacting comparability' (each Q4 release: impairments, restructuring, equity investees' items, "
assert FIRST in NORM09
NORM10 = ("diluted EPS before changes in accounting principles; from 2002 to 2009 the company's figure 'after considering items impacting comparability' (each Q4 release: "
          "impairments, restructuring, equity investees' items, transaction gains, certain tax matters; the PEP rule), before 2002 GAAP, as no filing read gives the year's "
          f"figure without its items; from 2010 GAAP: {CORE}")
COMP = {k: [v, BASE["history_vintages"][-1]["eps_gaap"][k]] for k, v in BASE["history_vintages"][-1]["eps_normalized"].items() if k >= "2002"}
COMP["2009"] = [FA[2009]["company"], FA[2009]["gaap"]]
V = []


def vint(sid, last, whys, rel, post=1.0):
    """one 10-K vintage on the chain: the years it reports replace the earlier 10-K's, the oldest year leaves. post: the ratio between
    this 10-K's per-share basis and the previous vintage's (0.5 after the 2012 split)"""
    p, prev = D[sid], (V or BASE["history_vintages"])[-1]
    y, y0, fl = str(last), str(last - 1), f"FY{last % 100:02d}"
    v = {k: copy.deepcopy(prev[k]) for k in ("company", "exchange", "business_line", "margin_signal_name", "eps_normalized", "eps_sources", "eps_gaap",
                                             "revenue_usd_b", "revenue_sources", "diluted_shares_m", "shares_sources")}
    v["eps_gaap_sources"] = copy.deepcopy(prev.get("eps_gaap_sources", prev["shares_sources"]))
    v.update(eps_company=copy.deepcopy(prev.get("eps_company", {})), eps_company_sources=copy.deepcopy(prev.get("eps_company_sources", {})))
    five = [str(last - k) for k in range(5)]
    six = r"^SUMMARY OF OPERATIONS"
    rev, eps = row(p, "Net operating revenues", 5, after=six), row(p, "Diluted net income", 5, after=six)
    sh = stmt(p, "AVERAGE SHARES OUTSTANDING ASSUMING DILUTION")
    eps3 = stmt(p, r"DILUTED NET INCOME PER SHARE\d?")
    assert eps3 == eps[:3] and stmt(p, "NET OPERATING REVENUES") == rev[:3], sid
    for k, r, e in zip(five, rev, eps):
        if k in v["eps_gaap"]:                    # a year already reported: the split's half and the restated pension accounting only
            b = v["eps_gaap"][k] * (post if SOURCES.get(v["eps_gaap_sources"][k], {"published": "2000"})["published"] < SPLIT_DAY else 1)
            assert abs(e - b) < 0.0151, (sid, k, e, b)
            assert abs(r / 1e3 - v["revenue_usd_b"][k]) < 1e-9, (sid, k)
        v["eps_gaap"][k], v["eps_gaap_sources"][k] = e, sid
        v["revenue_usd_b"][k], v["revenue_sources"][k] = round(r / 1e3, 6), sid
        if int(k) >= 2010:
            v["eps_normalized"][k], v["eps_sources"][k] = e, sid
    for k, s in zip(five, sh):
        v["diluted_shares_m"][k], v["shares_sources"][k] = s, sid
    if last == 2009:
        v["eps_normalized"]["2009"], v["eps_sources"]["2009"] = FA[2009]["company"], FA[2009]["src"]
    else:
        v["eps_company"][y], v["eps_company_sources"][y] = FA[last]["company"], FA[last]["src"]
    for k in ("eps_normalized", "eps_sources", "eps_gaap", "eps_gaap_sources", "revenue_usd_b", "revenue_sources", "diluted_shares_m", "shares_sources"):
        v[k] = {a: v[k][a] for a in sorted(v[k]) if int(a) > last - 10}
        assert len(v[k]) == 10, (sid, k)
    oi, pt, tax = stmt(p, "OPERATING INCOME"), stmt(p, "INCOME BEFORE INCOME TAXES"), stmt(p, "Income taxes")
    cf, cx = stmt(p, "Net cash provided by operating activities")[0], -stmt(p, "Purchases of property, plant and equipment")[0]
    bs = r"^CONSOLIDATED BALANCE SHEETS$"
    two = [x for lab in ("Cash and cash equivalents", "Short-term investments", "Marketable securities")
           for x in [next(cells(z.split("|", 1)[1]) for z in text(p)[1] if z.split("|")[0].strip() == lab and len(cells(z.split("|", 1)[1])) == 2)[0]]]
    seg = [third(p, 0), third(p, 1)]
    assert [sum(s) for s in seg] == rev[:2], sid
    vol = [int(x.strip().rstrip("%")) for x in next(x for x in text(p)[1] if x.startswith("Worldwide |")).split("|")[1:]]
    head = text(p)[1][next(i for i, x in enumerate(text(p)[1]) if x.startswith("Worldwide |")) - 1]
    assert "Unit Cases" in head, head
    ga = last >= 2010
    fa = FA[last]
    assert fa["oi"] == oi[0] or not ga, (sid, "the 10-K's operating income is the release's")
    assert (fa["gaap"], fa["prior"]) == (eps[0], eps[1]), sid
    assert not re.search(r"cyclical", text(p)[0], re.I), sid
    v.update({"eps_excluded": {}, "eps_basis": {k: "GAAP" for k in v["eps_normalized"] if int(k) >= 2010},
              "one_off_test": {k: x for k, x in {**prev["one_off_test"], **{k: x for k, x in TESTS.items() if int(k) <= last}}.items() if int(k) > last - 10},
              "published": SOURCES[sid]["published"], "sources": [], "fy_label": fl, "pe_window_start": None,
              "prev_fy_margin": round((oi[0] if ga else fa["oi_after"]) / rev[0] * 100, 2),
              "prev_fy_margin_note": (f"{fl} GAAP operating income ${oi[0]:,.0f}M (after items impacting comparability ${fa['oi_after']:,.0f}M)" if ga else
                                      f"{fl} operating income after items impacting comparability ${fa['oi_after']:,.0f}M (GAAP ${oi[0]:,.0f}M)")
              + f" / net operating revenues ${rev[0]:,.0f}M (Q4 {last} release)",
              "check_pretax_margin": round(pt[0] / rev[0] * 100, 2), "check_note": f"{fl} GAAP income before income taxes ${pt[0]:,.0f}M / net operating revenues",
              "tax_rate": round(tax[0] / pt[0], 4), "tax_note": f"{fl} income taxes ${tax[0]:,.0f}M / GAAP pre-tax ${pt[0]:,.0f}M (FY{last} 10-K)",
              "prev_fy_sales_growth": pct1(rev[1], rev[0]), "prev_fy_volume": vol[0], "franchise_source": f"FY{last} 10-K",
              "cash_b": round(sum(two) / 1e3, 3), "fcf_b": round((cf - cx) / 1e3, 3), "fcf_label": fl,
              "fcf_note": f"operating cash flow ${cf:,.0f}M less purchases of property, plant and equipment ${cx:,.0f}M (FY{last} 10-K)",
              "groups": [[n, round(a / 1e3, 6), pct1(b, a)] for n, a, b in zip(V9, *seg)],
              "groups_basis": f"{fl} revenues from third parties by operating segment (FY{last} 10-K)", "kind": "DURABLE",
              "why": " ".join(f"'{quote(p, s)}'" for s in whys) + (f" (the FY{last} 10-K's own words; it does not call its business or its markets cyclical, "
                                                                 "so DURABLE, the MU rule)")})
    pairs = [k for k in sorted(COMP) if last - 10 < int(k) <= last]
    v["normalization"] = (NORM10 if ga else NORM09) + "; " + ", ".join(f"{k} {usd(COMP[k][0])} (GAAP {usd(COMP[k][1])})" for k in pairs) + (
        " (these per share as first published, before the split of 2012); " if post != 1 else "; " if ga else "") + (
        ", ".join(f"{k} GAAP {usd(v['eps_gaap'][k])}" for k in sorted(v["eps_basis"])) if ga else "")
    v["sources"] = [sid] + sorted({*v["eps_sources"].values(), *v["revenue_sources"].values(), *v["shares_sources"].values(), rel} - {sid}, key=lambda s: int(s[2:]))
    if last >= 2011:                               # live from 2012-10-30: every vintage a model of that date or later can read
        assert "cloud" not in text(p)[0].lower(), sid
        v["cloud_note"] = f"the FY{last} 10-K does not contain the word cloud (asserted)"
    a = next((q["fy_actual"] for q in PR if q["quarter"] == f"Q4 {last}"))
    for k, w in (("eps", v["eps_normalized"][y]), ("eps_gaap", v["eps_gaap"][y]), ("revenue_usd_b", v["revenue_usd_b"][y]), ("diluted_shares_m", v["diluted_shares_m"][y]),
                 ("margin", v["prev_fy_margin"]), ("tax_rate", v["tax_rate"]), ("fcf_b", v["fcf_b"]), ("volume", v["prev_fy_volume"]), ("cash_b", v["cash_b"]),
                 ("check_pretax_margin", v["check_pretax_margin"]), ("sales_growth", v["prev_fy_sales_growth"])):
        assert a[k] == w, (sid, k, a[k], w)
    V.append(v)


OB = "Obesity and other health concerns may reduce demand for some of our products."
R1 = "The nonalcoholic beverages segment of the commercial beverages industry is highly competitive."
R2 = "The nonalcoholic beverage segment of the commercial beverage industry is highly competitive."
vint(F09, 2009, ["The Coca-Cola Company is the world's leading owner and marketer of nonalcoholic beverage brands and the world's largest manufacturer, distributor and "
                 "marketer of concentrates and syrups used to produce nonalcoholic beverages.", R1, OB], "KO30")
vint(F10, 2010, ["The Coca-Cola Company is the world's largest nonalcoholic beverage company.", R1, OB], "KO36")
vint(F11, 2011, ["The Coca-Cola Company is the world's largest beverage company.", R2, OB], "KO41")
# the 8-K of 2012-08-23: FY2011 per share after the split and a change in pension accounting (a consolidated figure moves: its own vintage)
v = copy.deepcopy(V[-1])
p = D[S12]
e = row(p, "Diluted net income per share", 7)
c = row(p, r"Diluted net income per share after considering items impacting comparability \(non-GAAP\)", 7)
s = row(p, "Average shares outstanding assuming dilution", 7)
quote(p, "Effective January 1, 2012, the Company elected to change our accounting methodology for determining the market-related value of assets for our U.S. qualified "
         "defined benefit pension plans.")
assert abs(e[4] - v["eps_gaap"]["2011"] / 2) < 0.0051 and s[4] == 2 * v["diluted_shares_m"]["2011"], (e, s)
for k, x in (("eps_normalized", e[4]), ("eps_gaap", e[4]), ("eps_company", c[4]), ("diluted_shares_m", s[4])):
    v[k]["2011"] = x
    v[{"eps_normalized": "eps_sources", "eps_gaap": "eps_gaap_sources", "eps_company": "eps_company_sources", "diluted_shares_m": "shares_sources"}[k]]["2011"] = S12
v.update(published=SOURCES[S12]["published"], sources=[S12] + v["sources"],
         normalization=v["normalization"].replace("2011 GAAP $3.69", f"2011 GAAP {usd(e[4])} (8-K of 2012-08-23: after the split and a change in pension accounting; $3.69 before)")
         .replace("; 2010 GAAP $5.06", "; 2010 GAAP $5.06 (all these per share as first published, before the split of 2012)"))
assert usd(e[4]) in v["normalization"] and "(all these" in v["normalization"]
V.append(v)
vint(F12, 2012, ["The Coca-Cola Company is the world's largest beverage company.", R2, OB], "KO48", post=0.5)
# the 8-K of 2013-03-21: the segment lines after India and South West Asia moved to Pacific (the lines move: its own vintage)
v = copy.deepcopy(V[-1])
p = D[R13]
lab = {"Eurasia and Africa": "Eurasia & Africa"}
quote(p, "effective January 1, 2013, the Company transferred our India and South West Asia business unit from the Eurasia and Africa operating segment to the Pacific operating")
rc = [row(p, lab.get(n, n), 15, after=r"Third Party$") for n in V9]
g = [[n, round(r[14] / 1e3, 6), pct1(r[9], r[14])] for n, r in zip(V9, rc)]
assert abs(sum(r[14] for r in rc) - v["revenue_usd_b"]["2012"] * 1e3) < 0.5 and abs(sum(r[9] for r in rc) - v["revenue_usd_b"]["2011"] * 1e3) < 0.5
assert g != v["groups"]
assert [third(N13, 0), third(N13, 1)] == [[r[14] for r in rc], [r[9] for r in rc]], "the 8-K of 2013-10-24 repeats these lines"
v.update(published=SOURCES[R13]["published"], sources=[R13] + v["sources"], groups=g,
         groups_basis="FY12 revenues from third parties by operating segment, as recast (8-K of 2013-03-21)")
V.append(v)

# ── the split of 2012 ──
S_SPLIT = src("KO45", "0001104659-12-051772", "Coca-Cola 8-K of 2012-07-27 (Item 5.03): the two-for-one stock split", "the split's record and distribution dates", "8-K__*.rows.txt")
SPLITS = [{"published": SOURCES[S_SPLIT]["published"], "source": S_SPLIT, "effective": SPLIT_DAY, "ratio": 2, "label": "two-for-one",
           "quote": quote(D[S_SPLIT], "The record date for the two-for-one stock split is July 27, 2012, and the additional shares will be distributed on or about August 10, 2012."),
           "note": "effective on Yahoo's split date, the trading day after the distribution"}]

# ── outlook sentences, display only ──
GUIDES = []
UNUSED = "a tax rate, no input of method r2"
FXU = "a currency effect on operating income, no field"


def outlook(sid, fy, s, unused=UNUSED):
    GUIDES.append({"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": SOURCES[sid]["title"].split(" results")[0].replace("Coca-Cola ", "") + " release",
                   "display": quote(D[sid], s), "unused": unused})


outlook("KO30", 2010, "The Company anticipates that its underlying effective tax rate on operations for the full year 2010 will be in the range of 23.0% to 23.5%.")
outlook("KO36", 2011, "For 2011, we expect our underlying effective tax rate on operations to be in the range of 23.5% to 24.5%.")
for sid in ("KO38", "KO39", "KO40"):
    outlook(sid, 2011, "For 2011, we expect our underlying effective tax rate on operations to be 24.0%.")
outlook("KO41", 2012, "For 2012, we expect our underlying effective tax rate on operations to be in the range of 24.0% to 25.0%.")
outlook("KO43", 2012, "we continue to estimate currencies will have a mid single-digit unfavorable impact on operating income for full-year 2012", FXU)
outlook("KO44", 2012, "we estimate the unfavorable currency impact on full-year 2012 operating income to be at the high end of a mid single-digit range", FXU)
outlook("KO47", 2012, "we estimate currency will have a mid single-digit unfavorable impact on operating income in the fourth quarter and for the full year.", FXU)
outlook("KO48", 2013, "we estimate currency will have a 4% unfavorable impact on operating income for the first quarter of 2013 and a 1% unfavorable impact for the full year.", FXU)
outlook("KO51", 2013, "We anticipate that the Philippine bottling transaction, together with the previously announced pending bottling transaction in Brazil, will have a 3% "
        "structural impact on our full-year 2013 net revenues.", "one component of revenue, not a revenue guide")
outlook("KO52", 2013, "We anticipate that the Philippine bottling transaction, together with the bottling transaction in Brazil which closed earlier this month, will reduce our "
        "full-year 2013 net revenues by 3%.", "one component of revenue, not a revenue guide")
outlook("KO53", 2013, "we estimate currency will have a 5% to 6% unfavorable impact on comparable operating income for the fourth quarter and a 4% unfavorable impact for the full "
        "year.", FXU)

# ── dividends and repurchases: the rate from the first filing read that states it, on that filing's share basis ──
QD = {.44: (F09, "At its February 2010 meeting, our Board of Directors increased our quarterly dividend by 7 percent, raising it to $0.44 per share"),
      .47: (F10, "At its February 2011 meeting, our Board of Directors increased our quarterly dividend by 7 percent, raising it to $0.47 per share"),
      .51: (F11, "At its February 2012 meeting, our Board of Directors increased our quarterly dividend by 8.5 percent, raising it to $0.51 per share"),
      .28: (F12, "At its February 2013 meeting, our Board of Directors increased our quarterly dividend by 10 percent, raising it to $0.28 per share")}
DIV = []


def cap(sid, q, s):
    if q == .41:                                   # the FY2008 10-K's rate, the last record of 2009's
        fs, note = BASE["dividends"][-1]["rate_source"], BASE["dividends"][-1]["note"]
    else:
        fs, fq = QD[q]
        note = f"${q:.2f} a quarter: '{quote(D[fs], fq)}' ({SOURCES[fs]['title'].replace(NAME + ' ', '')})"
    t = SOURCES[sid]["title"].replace(NAME + " ", "").replace("Coca-Cola ", "").replace(" results (8-K exhibit 99.1)", " release")
    DIV.append({"published": SOURCES[sid]["published"], "source": sid, "rate_source": fs, "quarterly": q, "note": note,
                "capital": f"dividend ${q:.2f} a quarter; repurchases: '{quote(D[sid], s)}' ({t})"})


PLAN = "On July 20, 2006, the Board of Directors of the Company authorized a share repurchase program of up to 300 million shares of the Company's common stock."
cap("KO30", .41, "For the full year, we repurchased $1.5 billion of our stock.")
cap(F09, .44, PLAN)
cap("KO32", .44, "There were no share repurchases during the first quarter due to the pending Coca-Cola Enterprises (CCE) transaction.")
cap("KO33", .44, "There were no share repurchases during the first half of 2010 (except for minimal treasury share activity related to employee benefit plans) due to the "
    "proposed acquisition of Coca-Cola Enterprises’ North American bottling business.")
cap("KO35", .44, "However, we expect to repurchase approximately $2 billion in shares by the end of 2010.")
cap("KO36", .44, "In 2011, we expect to repurchase $2.0 to $2.5 billion in stock over the course of the year as part of our share repurchase program.")
cap(F10, .47, PLAN)
cap("KO39", .47, "However, we are planning to purchase at least $2.5 billion in shares under our existing share repurchase program by year end.")
cap("KO40", .47, "We are now planning to increase our share repurchase program with a plan to purchase at least $2.5 billion to $3.0 billion in net shares by year end.")
cap("KO41", .47, "In 2012, we are targeting net share repurchases of an additional $2.5 to $3.0 billion for the full year.")
cap(F11, .51, PLAN)
for sid in ("KO43", "KO44"):
    cap(sid, .51, "These repurchases are in line with the targeted range of $2.5 to $3.0 billion in net share repurchases for the full year.")
cap("KO47", .51, "Year-to-date net share repurchases totaled $2.3 billion.")
cap("KO48", .51, "In 2013, we are targeting net share repurchases of $3.0 to $3.5 billion for the full year.")
cap(F12, .28, "the Board of Directors authorized a new share repurchase program of up to 500 million shares of the Company's common stock on October 18, 2012.")
for sid in ("KO51", "KO52", "KO53"):
    cap(sid, .28, "We are targeting net share repurchases of $3.0 to $3.5 billion for the full year.")
DIV.sort(key=lambda d: d["published"])

# ── announced and closed deals: text only ──
S_CCE = src("KO34", "0001341004-10-001678", "Coca-Cola 8-K of 2010-10-05 (Item 2.01): the Coca-Cola Enterprises acquisition completed", "the completion on 2010-10-02", "8-K__*.rows.txt")
deal = lambda sid, status, lead, s, doc: {"published": SOURCES[sid]["published"], "source": sid, "status": status, "text": f"{lead}: '{quote(D[sid], s)}' ({doc})"}  # noqa: E731
DEALS = [deal(F09, "pending", "the North American business of Coca-Cola Enterprises, agreed",
              "On February 25, 2010, we entered into a definitive agreement with CCE that will result in the acquisition of the assets and liabilities of CCE's North American "
              "operations", "FY2009 10-K"),
         deal(S_CCE, "completed", "the North American business of Coca-Cola Enterprises, closed",
              "on October 2, 2010, The Coca-Cola Company (the “Company”) completed its previously announced acquisition of the North American operations of Coca-Cola "
              "Enterprises Inc.", "8-K of 2010-10-05"),
         deal("KO48", "pending", "bottlers leaving consolidation",
              "bottler-led consolidation announced in Japan and Brazil, and a majority interest in our Philippine bottling operations sold to Coca-Cola FEMSA (transaction completed "
              "in January 2013).", "Q4 2012 release"),
         deal("KO52", "completed", "bottlers that left consolidation",
              "the Philippine bottling transaction, together with the bottling transaction in Brazil that closed earlier this month, will have a 1% structural impact on our full-year "
              "2013 operating income", "Q2 2013 release")]

# ── the price series against the 10-Ks' own price tables ──
QM = {"First": (1, 3), "Second": (4, 6), "Third": (7, 9), "Fourth": (10, 12)}


def price_check(p, ys_, k):
    worst = 0
    for n, y in enumerate(ys_):
        for e, (a, b) in QM.items():
            hi, lo = row(p, rf"{e} quarter ?[\d,]*", 3, after=r"high and low market prices", nth=n)[:2]
            ds = [d for d in TDAYS if d[:4] == str(y) and a <= int(d[5:7]) <= b]
            worst = max(worst, abs(max(PX[d][0] for d in ds) * k / hi - 1), abs(min(PX[d][1] for d in ds) * k / lo - 1))
    return round(worst * 100, 2)


CHK = {f"FY{y} 10-K, {y} and {y - 1}": price_check(D[s], (y, y - 1), k) for s, y, k in ((F09, 2009, 2), (F10, 2010, 2), (F11, 2011, 2), (F12, 2012, 1))}
print("largest gap between the quarterly highs and lows and the 10-Ks', %:", CHK)
assert max(CHK.values()) < 1.5, CHK

OUT = {"_doc": "Dated facts for the KO retrospectives (retro/README.md, 'KO'). Generated by retro/generators/ko/gen_ko.py (2008-2009) and gen_ko_2010.py (2010-2013) from the "
               "company's filings; do not edit by hand."}
new = {"history_vintages": V, "prints": PR, "guides": GUIDES, "dividends": DIV, "deals": DEALS, "splits": SPLITS}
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
json.dump({p: list(dict.fromkeys(s)) for p, s in CHECK.items()}, open(os.path.join(SP, "checklist_ko_2010.json"), "w"), ensure_ascii=False, indent=1)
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
