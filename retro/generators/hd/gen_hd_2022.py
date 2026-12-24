#!/usr/bin/env python3
"""Extend retro/facts/HD.json (The Home Depot, Inc., NYSE: HD, CIK 354950) with 2022-2026 (to 2026-12-18) from the company's own filings.

The committed 2008-2021 sheet is the base: every fact published by 2021-12-31 is taken from the sheet on disk and must hash to OLD_SHA, the
sheet gen_hd_2018.py writes, so no earlier fact can change. The new facts are only appended, with gen_hd.py's readers (its helper part is run
in memory): each figure from its own labelled row, every rate computed, every quoted sentence asserted in its own filing word for word and
written to <dir>/checklist_hd_2022.json. No filing accepted after 2026-12-18 is read. New here: 10-Ks without a five-year summary (three years
from the income statement, older ones from the last 10-K that reports them), guides given as percent changes without the dollars, 'flat' read as
0%, and a merchandising table with the net sales outside the main segment. The sheet's '_doc' is left alone, so the older generators still
recognize their own base. The downloads (keep them outside the repository):

    python3 retro/tools/edgar.py index 354950 <dir>
    python3 retro/tools/edgar.py fetch 354950 <dir> --from 2022-01-01 --to 2026-12-18 --forms 10-K 10-Q 8-K 8-K/A
    python3 retro/tools/edgar.py fetch 354950 <dir> --from 2025-06-30 --to 2025-06-30 --forms "SC TO-C"

    python3 -I retro/generators/hd/gen_hd_2022.py --filings <dir> [--out retro/facts/HD.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_hd_2022.json
"""
import copy
import datetime as dt
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OLD_SHA = "8d1796cdefea02d83262652f706f52941aaeffa19f9335129a1a3f3a338cb887"
START, END = "2022-01-01", "2026-12-18"
with open(os.path.join(HERE, "gen_hd.py"), encoding="utf-8") as _fh:
    _head = _fh.read().split("# ── sources: the annual reports")[0]
g = {"__file__": os.path.join(HERE, "gen_hd.py"), "__name__": "gen_hd", "__doc__": __doc__}
exec(compile(_head, g["__file__"], "exec"), g)
g["CUT"] = END                                   # pub() refuses a filing that counts from a later day
A, SP, path, text, quote, num, NUM, src, SOURCES, CHECK, LAST_ROW, pct1 = (g[k] for k in (
    "A", "SP", "path", "text", "quote", "num", "NUM", "src", "SOURCES", "CHECK", "LAST_ROW", "pct1"))
NAME = "The Home Depot, Inc."
dump = lambda o: json.dumps(o, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(os.path.dirname(os.path.dirname(HERE)), "facts", "HD.json"), encoding="utf-8") as fh:
    F = json.load(fh)


def cut_back(f):
    """the sheet as it stood before this range: every fact published by 2021-12-31"""
    o = {}
    for k, x in f.items():
        if isinstance(x, list):
            x = [y for y in x if y["published"] < START]
        elif k == "sources":
            x = {i: s for i, s in x.items() if s["published"] < START}
        o[k] = x
    return o


OLD = cut_back(F)
assert hashlib.sha256(dump(OLD).encode()).hexdigest() == OLD_SHA, "the 2008-2021 facts differ from the committed 2008-2021 sheet"
F = copy.deepcopy(OLD)
V20 = OLD["history_vintages"][-1]                # the FY2020 vintage: the older years, each from the last 10-K that reports it
r1 = lambda s: re.sub(r"\s+", " ", s).strip()
cells = lambda x: [c.strip() for c in x.split("|")]
rate_txt = lambda v: next(f"${v:.{k}f}" for k in (2, 3, 5) if round(v, k) == round(v, 7))


def dollars(p, label, n):
    """the first row of the filing with this label and exactly n figures, all of them dollars (the percent-of-sales table has more cells)"""
    for x in map(r1, text(p)[2]):
        c = cells(x)
        if re.fullmatch(label, c[0]) and "%" not in x and len(c) == n + 1 and all(NUM.match(z) for z in c[1:]) and max(abs(num(z)) for z in c[1:]) > 100:
            CHECK.setdefault(p, []).append(x)
            return [num(z) for z in c[1:]]
    raise AssertionError((os.path.basename(p), label, n))


# ── the vintages: the FY2021 to FY2025 10-Ks. None has a five-year summary: each gives the three years of its own income statement ──
K = {}
for y, sid, acc in ((2021, "HD89", "0000354950-22-000070"), (2022, "HD90", "0000354950-23-000059"), (2023, "HD91", "0000354950-24-000062"), (2024, "HD92", "0000354950-25-000085"),
                    (2025, "HD93", "0001628280-26-019436")):
    src(sid, acc, f"{NAME} FY{y} 10-K", f"history vintage FY{y}: {y - 2}-{y}; the 'why'; the dividend; online competition")
    K[y] = (sid, path(acc, "10-K__*.rows.txt"))
    assert not any(r1(x) == "SELECTED FINANCIAL DATA" for x in text(K[y][1])[2]), y


def three(y):
    """the three fiscal years of the 10-K's income statement, and the comparable sales of its results table"""
    p = K[y][1]
    lines = [r1(x) for x in text(p)[2]]
    i0 = next(i for i, x in enumerate(lines) if x == "CONSOLIDATED STATEMENTS OF EARNINGS" and any(re.match(r"Diluted earnings per share \|", z) for z in lines[i:i + 45]))
    assert any(f"{y} | {y - 1} | {y - 2}" in x for x in lines[i0:i0 + 8]), y
    out = {}
    for k, label in (("rev", "Net sales"), ("eps", "Diluted earnings per share"), ("sh", "Diluted weighted average common shares")):
        x = next(x for x in lines[i0:] if cells(x)[0] == label)
        CHECK.setdefault(p, []).append(x)
        v = [num(c) for c in cells(x)[1:]]
        assert len(v) == 3, (y, label, v)
        out[k] = {str(y - i): z for i, z in enumerate(v)}
    x = next(x for x in lines if re.match(r"Comparable sales \(% change\)( \(1\))? \|", x))
    CHECK[p].append(x)
    out["comps"] = {str(y - i): num(re.sub(r"%", "", c)) for i, c in enumerate(cells(x)[1:4])}
    return out


SUMM = {y: three(y) for y in K}
KEYS = {"rev": "revenue_usd_b", "eps": "eps_gaap", "sh": "diluted_shares_m"}
for y in K:                                      # no later 10-K moves a figure of an earlier one, or of the FY2020 vintage
    for k, d in SUMM[y].items():
        assert all(SUMM[z][k].get(yy, v) == v for z in SUMM for yy, v in d.items()), (y, k)
        if k in KEYS:
            assert all(V20[KEYS[k]].get(yy, w) == w for yy, v in d.items() for w in [round(v / 1000, 3) if k == "rev" else v]), (y, k)
quote(K[2024][1], "The 53rd week in fiscal 2024 added approximately $2.5 billion of net sales and increased diluted earnings per share by approximately $0.30.")
OLDW = {w[:4]: w for w in V20["normalization"].split("; ") if re.match(r"20\d\d ", w)}     # the FY2020 vintage's words on each older year
assert sorted(OLDW) == ["2012"] + [str(y) for y in range(2014, 2021)], sorted(OLDW)
OLDW.update({"2021": "2021 as reported", "2022": "2022 as reported", "2023": "2023 as reported", "2024": "2024 as reported (53 weeks), about $0.30 from the 53rd week included", "2025": "2025 as reported"})


def vint(last, whyq, capital, repo, divq, ends):
    sid, p = K[last]
    y, y0, fl, k10 = str(last), str(last - 1), f"FY{last % 100:02d}", f"FY{last} 10-K"
    ys = [str(k) for k in range(last - 9, last + 1)]
    # each year from the latest 10-K published by then that reports it: a 10-K of this range, else the FY2020 vintage's own source
    frm = {k: max((z for z in SUMM if z <= last and k in SUMM[z]["rev"]), default=None) for k in ys}
    ids = {k: K[frm[k]][0] if frm[k] else V20["eps_sources"][k] for k in ys}
    val = lambda k: {yy: SUMM[frm[yy]][k][yy] if frm[yy] else V20[KEYS[k]][yy] for yy in ys}
    gaap = val("eps")
    norm = {yy: V20["eps_normalized"].get(yy, gaap[yy]) for yy in ys}     # 2012 keeps the company's figure without the one-offs
    rev, gp0, op0 = (dollars(p, lab, 3) for lab in ("Net sales", "Gross profit", "Operating income"))
    ebt, tax = dollars(p, "Earnings before provision for income taxes", 3)[0], dollars(p, "Provision for income taxes", 3)[0]
    ni, gp, op = dollars(p, "Interest and other, net", 3)[0], gp0[0], op0[0]
    assert rev[:2] == [SUMM[last]["rev"][y], SUMM[last]["rev"][y0]] and abs(op - ni - ebt) < 1.5, last
    cf = dollars(p, "Net cash provided by operating activities", 3)[0]
    lines = [r1(x) for x in text(p)[2]]
    cx = -dollars(p, "Capital expenditures", 3)[0]
    quote(p, "ur fiscal year is a 52- or 53-week period ending on the Sunday nearest to January 31")
    for yy, d in ends.items():
        weeks = 53 if yy == "2024" else 52
        quote(p, f"iscal year ended {dt.date.fromisoformat(d):%B} {int(d[8:])}, {d[:4]} (includes {weeks} weeks)")
    # the net sales of the merchandising departments, in dollars that add up to net sales (from fiscal 2024 with the net sales outside the main segment)
    i0 = next(i for i, x in enumerate(lines) if x.startswith("The following table presents net sales by merchandising department"))
    i1 = next(i for i, x in enumerate(lines) if i > i0 and re.match(r"(Net sales|Total) \| ", x))
    grp = [(re.sub(r" \(1\)$", "", c[0]), num(c[1]), num(c[3]), x) for x in lines[i0 + 1:i1] for c in [cells(x)] if len(c) == 7 and NUM.match(c[1]) and not c[0].startswith("Primary segment")]
    assert len(grp) == (14 if last < 2024 else 17) and [sum(z[k] for z in grp) for k in (1, 2)] == rev[:2], (sid, len(grp), [sum(z[k] for z in grp) for k in (1, 2)], rev)
    CHECK[p] += [z[3] for z in grp]
    names = {"Other net sales": "Other net sales (SRS)"}
    st = re.search(r"\d,\d{3}", quote(p, re.search(rf"As of the end of fiscal {y}, we operated \d,\d{{3}} stores", text(p)[0]).group(0))).group(0)
    div = float(re.search(r"to \$(\d\.\d\d) per share", quote(p, divq)).group(1))
    older = [i for i in dict.fromkeys(ids[k] for k in ys) if i != sid]
    # who reports what: the 10-Ks behind the ten years, newest first
    by = {}
    for k in ys:
        t = re.search(r"FY(\d{4}) 10-K", (SOURCES | OLD["sources"])[ids[k]]["title"]).group(1)
        by.setdefault(t, []).append(k)
    span = lambda v: v[0] if len(v) == 1 else f"{v[0]}-{v[-1]}"
    norm_txt = ("diluted EPS, each year from the latest 10-K that reports it: " + ", ".join(f"FY{t} ({span(v)})" for t, v in sorted(by.items(), reverse=True)) + "; " + "; ".join(OLDW[k] for k in ys if k in OLDW))
    return {"published": SOURCES[sid]["published"], "sources": [sid] + older, "company": NAME, "exchange": "NYSE", "fy_label": fl,
            # the theme clause follows the theme's status on the date (the builder adds it)
            "why": "Home Depot: " + "; ".join(f"'{quote(p, s)}'" for s in whyq) + f" (the {k10}'s own words): a home improvement retailer whose demand follows housing and home improvement spending by its own account",
            "why_theme_tail": True,
            "fiscal_year_ends": ends, "eps_gaap": gaap, "eps_normalized": norm, "eps_sources": ids, "revenue_usd_b": {k: v if v < 1000 else round(v / 1000, 3) for k, v in val("rev").items()},
            "diluted_shares_m": val("sh"), "normalization": norm_txt, "pe_window_start": None, "margin_signal_name": "Operating margin change",
            "prev_fy_op_margin": round(op / rev[0] * 100, 2), "prev_fy_op_margin_note": f"{fl} operating income ${op:,.0f}M / net sales ${rev[0]:,.0f}M ({k10})",
            "prev_fy_gross_margin": round(gp / rev[0] * 100, 2), "prev_fy_sales_growth": pct1(rev[1], rev[0]), "prev_fy_comps": SUMM[last]["comps"][y],
            "prev_fy_stores": f"{st} stores", "tax_rate": round(tax / ebt, 4), "tax_note": f"{fl} effective rate: provision ${tax:,.0f}M / pre-tax earnings ${ebt:,.0f}M ({k10})",
            "net_interest_b": round(ni / 1000, 3), "net_interest_note": f"{fl} interest and other, net ({k10})", "fcf_b": round((cf - cx) / 1000, 3), "fcf_label": fl,
            "fcf_note": f"net cash provided by operating activities ${cf:,.0f}M less capital expenditures ${cx:,.0f}M", "cash_return_text": capital, "capital_quote": quote(p, repo),
            "business_line": "home improvement stores" + (" and specialty trade distribution" if last >= 2024 else ""),
            "groups": [[names.get(n, n), round(a / 1000, 3), pct1(b, a) if b else None] for n, a, b, _ in grp],
            "groups_basis": f"{fl} merchandising departments" + (" and other net sales" if last >= 2024 else "") + f" ({k10})",
            "dividend_annual": round(div * 4, 5), "dividend_note": f"{rate_txt(div * 4)} a year: {rate_txt(div)} a quarter, announced in February {last + 1} ({k10})"}


BIG = "The Home Depot, Inc. is the world’s largest home improvement retailer based on net sales for fiscal {}"
HSG = "Our financial performance depends significantly on the stability of the housing and home improvement markets"
VIN = [
    vint(2021, [BIG.format(2021), HSG], "$14.8 billion paid for share repurchases in 2021", "fund cash payments of $14.8 billion for share repurchases", "In February 2022, we announced a 15% increase in our quarterly cash dividend to $1.90 per share.",
         {"2020": "2021-01-31", "2021": "2022-01-30"}),
    vint(2022, [BIG.format(2022), HSG], "$6.7 billion paid for share repurchases in 2022", "$7.8 billion for dividends and $6.7 billion for share repurchases", "In February 2023, we announced a 10% increase in our quarterly cash dividend to $2.09 per share.",
         {"2021": "2022-01-30", "2022": "2023-01-29"}),
    vint(2023, [BIG.format(2023), HSG], "$8.0 billion paid for share repurchases in 2023", "$8.4 billion for dividends and $8.0 billion for share repurchases", "In February 2024, we announced a 7.7% increase in our quarterly cash dividend to $2.25 per share.",
         {"2022": "2023-01-29", "2023": "2024-01-28"}),
    vint(2024, [BIG.format(2024), HSG], "$0.6 billion of share repurchases in 2024, paused in March 2024", "funded $649 million of share repurchases, prior to pausing share repurchases in March 2024",
         "In February 2025, we announced a 2.2% increase in our quarterly cash dividend to $2.30 per share.", {"2023": "2024-01-28", "2024": "2025-02-02"}),
    vint(2025, [BIG.format(2025), HSG], "share repurchases paused since March 2024", "We paused share repurchases in March 2024 and have not resumed share repurchase activity as of February 1, 2026.",
         "In February 2026, we announced a 1.3% increase in our quarterly cash dividend to $2.33 per share.", {"2024": "2025-02-02", "2025": "2026-02-01"})]

# ── e-commerce: each 10-K's own words on online competition (the LOW and WMT encoding); the other themes' words are read and not recorded ──
EVENTS = []
NETC = "The internet facilitates competitive entry, price transparency, and comparison shopping, increasing the level of competition we face."
AIC = "Online and other digital capabilities, as well as AI tools, facilitate competitive entry, price transparency, and comparison shopping, increasing the level of competition we face."
ON1 = "Online sales, which consist of sales generated online through our websites for products picked up in our stores or delivered to customer locations, "
ON2 = "Online sales, which consist of sales generated online through our websites and mobile applications for products picked up at our stores or delivered to customer locations, "
for y, rq, sq in ((2021, NETC, ON1 + "represented 13.7% of net sales and grew by 9.4% during fiscal 2021 compared to fiscal 2020."),
                  (2022, NETC, ON2 + "represented 14.2% of net sales and grew by 7.4% during fiscal 2022 compared to fiscal 2021."),
                  (2023, NETC, ON2 + "represented 14.8% of net sales and increased by 1.1% during fiscal 2023 compared to fiscal 2022."),
                  (2024, NETC, ON2 + "represented 15.1% of net sales and increased by 6.6% during fiscal 2024 compared to fiscal 2023"),
                  (2025, AIC, "Online sales represented 15.9% of net sales during fiscal 2025 and increased by 8.7% compared to fiscal 2024.")):
    sid, p = K[y]
    sh, gr = re.findall(r"(\d+(?:\.\d+)?%)", quote(p, sq))
    EVENTS.append({"id": sid, "published": SOURCES[sid]["published"], "theme": "ECOMMERCE", "kind": "ecommerce_company_acknowledged", "doc": f"FY{y} 10-K",
                   "risk_quote": quote(p, rq), "risk_short": "'" + rq.split(", increasing")[0] + "'", "offering": f"it sells online itself: online sales were {sh} of fiscal {y} net sales, up {gr}",
                   "offering_short": f"online sales were {sh} of fiscal {y} net sales, up {gr}"})
    t = text(p)[0]
    # EV, CRYPTO, STREAMING and GLP1: no word of theirs in any of the 10-Ks; artificial intelligence from the FY2023 10-K, never as a substitute for what the company sells
    assert not re.search(r"\b([Ss]treaming|[Bb]itcoin|[Cc]rypto\w*|[Bb]lockchain|[Dd]igital currenc\w+|[Ee]lectric vehicles?|EVs?|GLP-?1|[Oo]besity|semaglutide)\b", t), y
    assert bool(re.search(r"[Aa]rtificial intelligence", t)) == (y >= 2023), y
quote(K[2025][1], "some of those technologies, such as generative and agentic AI tools, may dramatically change customer shopping and buying habits")

# ── the quarterly prints: the earnings releases (8-K exhibit 99.1), each figure against the year-ago quarter as the same release shows it ──
PR = []
NEXT = {1: "Q2 FY{f} print (mid-August)", 2: "Q3 FY{f} print (mid-November)", 3: "Q4 FY{f} print (late February)", 4: "Q1 FY{g} print (mid-to-late May)"}
MON = "January February March April May June July August September October November December".split()
SPAN = {1: "the first quarter", 2: "the first six months", 3: "the first nine months"}
ORD = {1: "first", 2: "second", 3: "third", 4: "fourth"}
SRS = src("HD94", "0001104659-24-040163", f"{NAME} 8-K, agreement to acquire SRS Distribution Inc. (exhibit 99.1)", "the purchase of SRS Distribution, its price and its funding")
GMS = src("HD95", "0001104659-25-063843", f"{NAME} Schedule TO-C, agreement for SRS Distribution to acquire GMS Inc. (exhibit 99.1)", "the purchase of GMS and its price")
REL = {}


def first2(p, label, nth=0):
    x = [r1(z) for z in text(p)[2] if "|" in z and re.fullmatch(label, cells(z)[0])][nth]
    CHECK.setdefault(p, []).append(x)
    LAST_ROW.append(x)
    return [num(c) for c in cells(x)[1:] if NUM.match(c)]


def prt(sid, acc, q, fy, end, comps, comps_note=None, capital=None, stores=None, year_txt="as reported", margin_note=None, note=None, quotes=(), extra=()):
    """comps: the comparable sales change, asserted in the release's sentence. note: words on the quarter's reported EPS and the sentences they rest on.
    extra: other filings the print's text rests on (published by the print's own day)."""
    p = REL[sid] = path(acc, "EX-99*__*.rows.txt")
    f2 = f"{fy % 100:02d}"
    quarter = f"Q{q} FY{f2}"
    src(sid, acc, f"{NAME} {quarter} results (8-K exhibit 99.1)", f"{quarter}: net sales, gross profit, operating income, comparable sales, transactions, ticket, inventories, diluted EPS, the fiscal {fy + (q == 4)} outlook"
        + (", the full year" if q == 4 else ""))
    day, when = SOURCES[sid]["published"], SOURCES[sid]["filed"]
    assert "before the open" in when, (quarter, when)
    k0 = len(LAST_ROW)
    rv, gp, op, e, sh = first2(p, "Net sales"), first2(p, "Gross profit"), first2(p, "Operating income"), first2(p, "Diluted earnings per share"), first2(p, "Diluted weighted average common shares")
    iv, ca = first2(p, "Merchandise inventories"), first2(p, "Cash and cash equivalents")
    assert not any(cells(x)[0].lower() == "short-term investments" for x in text(p)[2]), quarter
    tr, tk = first2(p, r"Customer transactions \(in millions\)( \(\d\))?"), first2(p, r"Average ticket( \(\d\))?")
    raw = {"rev_m": rv[0], "rev_prior_m": rv[1], "gp_m": gp[0], "gp_prior_m": gp[1], "op_m": op[0], "op_prior_m": op[1], "margin_rev_m": rv[0], "margin_rev_prior_m": rv[1],
           "inv_m": iv[0], "inv_prior_m": iv[1], "diluted_shares_m": sh[0], "transactions_m": [tr[0], tr[1]], "ticket_usd": [tk[0], tk[1]]}
    d = {}
    adj = [x for x in map(r1, text(p)[2]) if x.startswith("Adjusted diluted earnings per share (Non-GAAP) |")]
    assert bool(adj) == ((fy, q) >= (2024, 2)), quarter
    en = [note[0]] if note else []
    for s in (note or ())[1:]:
        quote(p, s)
    if adj:                                       # the company's adjusted figures leave out only the amortization of acquired intangibles, which recurs: words beside the reported ones
        om = next(x for x in map(r1, text(p)[2]) if re.match(r"Adjusted operating margin \(Non-GAAP\)", x))
        CHECK[p] += [adj[0], om]
        quote(p, "excludes the impact of amortization expense from acquired intangible assets")
        en.append(f"as reported, the amortization of acquired intangibles in it (the release's figures without it: ${num(cells(adj[0])[1]):.2f}, operating margin {cells(om)[1]})")
    if margin_note:
        d["margin_note"] = margin_note
    if en:
        d["eps_note"] = "; ".join(en)
    for s in quotes:
        quote(p, s)
    if extra:
        assert all(SOURCES[i]["published"] <= day for i in extra), quarter
        d["extra_sources"] = list(extra)
    gr = pct1(rv[1], rv[0])
    m, m0 = gp[0] / rv[0] * 100, gp[1] / rv[1] * 100
    o, o0 = op[0] / rv[0] * 100, op[1] / rv[1] * 100
    ip = pct1(iv[1], iv[0])
    quote(p, f"omparable sales for the {ORD[q]} quarter of fiscal {fy} {'increased' if comps > 0 else 'decreased'} {abs(comps)}{' percent' if day < '2023-05' else '%'}")
    qs = []
    if capital:
        capital, qs = capital[0], [quote(p, s) for s in capital[1:]]
    if fy < 2026:
        bb = -first2(p, "Repurchases of common stock")[0]
        back = (f"${bb:,.0f} million of" if bb else "no") + f" shares repurchased in {SPAN.get(q, 'all')} of fiscal {fy}"
    else:                                         # the fiscal 2026 releases' cash flow statements have no such row
        assert not any(cells(r1(x))[0] == "Repurchases of common stock" for x in text(p)[2]), quarter
        back = f"no share repurchases in the cash flow statement for {SPAN[q]} of fiscal {fy}"
    capital = back + (f", {capital}" if capital else "")
    tf = lambda v: f"{v:,.1f}"
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": f"{MON[int(day[5:7]) - 1]} {int(day[8:])}", "release_time": when, "period_end": end,
         "raw": raw, "sales_b": round(rv[0] / 1000, 3), "sales_pct": gr, "gross_margin": round(m, 2), "gross_margin_bp": round((m - m0) * 100, 1) + 0.0,
         "op_margin": round(o, 2), "op_margin_bp": round((o - o0) * 100, 1) + 0.0, "inventory_pct": ip, "inventory_gap_pp": round(ip - gr, 1) + 0.0,
         "comps_pct": comps, "comps_note": f"comparable sales {comps:+.1f}%" + (f" ({comps_note})" if comps_note else ""),
         "volumes": f"customer transactions {tf(tr[0])}M ({pct1(tr[1], tr[0]):+.1f}%), average ticket ${tk[0]:.2f} ({pct1(tk[1], tk[0]):+.1f}%)",
         "eps_q": e[0], "eps_q_prior": e[1], "diluted_shares_m": sh[0], "cash_b": round(ca[0] / 1000, 3), "cash_return_text": capital,
         "next_print": NEXT[q].format(f=f2, g=f"{(fy + 1) % 100:02d}"), **d, "rows": LAST_ROW[k0:], "quotes": qs}
    if q == 4:
        full = {}
        for k, lab in (("rev", "Net sales"), ("gp", "Gross profit"), ("op", "Operating income"), ("ni", "Interest and other, net"), ("ebt", "Earnings before provision for income taxes"),
                       ("tax", "Provision for income taxes"), ("eps", "Diluted earnings per share"), ("sh", "Diluted weighted average common shares")):
            first2(p, lab)                        # quarter, year-ago, change, year, prior year, change
            x = cells(LAST_ROW[-1])[1:]
            assert len(x) == 6, (quarter, k, x)
            full[k] = (num(x[3]), num(x[4]))
        Y, yy = {k: v[0] for k, v in full.items()}, str(fy - 1)
        # the release restates no sales or EPS of the year before, and the 10-K repeats the year
        ref = (V20["revenue_usd_b"][yy], V20["eps_gaap"][yy]) if yy in V20["eps_gaap"] else (round(SUMM[fy - 1]["rev"][yy] / 1000, 3), SUMM[fy - 1]["eps"][yy])
        assert (round(full["rev"][1] / 1000, 3), full["eps"][1]) == ref and (Y["rev"], Y["eps"], Y["sh"]) == tuple(SUMM[fy][k][str(fy)] for k in ("rev", "eps", "sh")), quarter
        assert abs(Y["op"] - Y["ni"] - Y["ebt"]) < 1.5, quarter
        quote(p, f"ompany operated a total of {stores[0]} retail stores")
        cs = quote(p, f"Comparable sales for fiscal {fy} {'increased' if stores[1] > 0 else 'decreased'} {abs(stores[1])}")
        fl = f"FY{f2}"
        assert cs and stores[1] == SUMM[fy]["comps"][str(fy)], quarter
        om = {"op_margin": round(Y["op"] / Y["rev"] * 100, 2)}
        d["fy_actual"] = {"fy": fy, "fy_label": fl, "eps_normalized": Y["eps"], "revenue_usd_b": round(Y["rev"] / 1000, 3), "diluted_shares_m": Y["sh"],
                          "normalization_note": f"{fl} diluted EPS ${Y['eps']:.2f} {year_txt}, from the {quarter} release", **om,
                          "op_margin_note": f"{fl} operating income ${Y['op']:,.0f}M / net sales ${Y['rev']:,.0f}M ({quarter} release)",
                          "gross_margin": round(Y["gp"] / Y["rev"] * 100, 2), "sales_growth": pct1(full["rev"][1], full["rev"][0]), "comps_pct": stores[1], "stores": f"{stores[0]} stores",
                          "tax_rate": round(Y["tax"] / Y["ebt"], 4), "tax_note": f"{fl} effective rate: provision ${Y['tax']:,.0f}M / pre-tax ${Y['ebt']:,.0f}M", "net_interest_b": round(Y["ni"] / 1000, 3)}
        d["fy_gaap"] = {"eps": Y["eps"], **om, "note": f"{fl} operating income ${Y['op']:,.0f}M / net sales ${Y['rev']:,.0f}M as reported ({quarter} release)"}
    PR.append(d)


NOHDS = "the transaction and ticket figures leave out HD Supply"
NOSRS = "net sales include SRS Distribution, acquired on June 18, 2024; the transaction and ticket figures leave out it and HD Supply"
prt("HD96", "0000354950-22-000025", 4, 2021, "2022-01-30", 8.1, "net sales include HD Supply for the whole quarter, in the year-ago quarter only from December 24, 2020; " + NOHDS, stores=("2,317", 11.4))
prt("HD97", "0000354950-22-000125", 1, 2022, "2022-05-01", 2.2, NOHDS)
prt("HD98", "0000354950-22-000185", 2, 2022, "2022-07-31", 5.8, NOHDS)
prt("HD99", "0000354950-22-000219", 3, 2022, "2022-10-30", 4.3, NOHDS)
prt("HD100", "0000354950-23-000025", 4, 2022, "2023-01-29", -0.3, NOHDS, stores=("2,322", 3.1))
prt("HD101", "0000354950-23-000110", 1, 2023, "2023-04-30", -4.5, NOHDS)
prt("HD102", "0000354950-23-000180", 2, 2023, "2023-07-30", -2.0, NOHDS, capital=("a new $15 billion authorization", "authorized a new $15 billion share repurchase program effective August 15, 2023, replacing its previous authorization."))
prt("HD103", "0000354950-23-000228", 3, 2023, "2023-10-29", -3.1, NOHDS)
prt("HD104", "0000354950-24-000031", 4, 2023, "2024-01-28", -3.5, NOHDS, stores=("2,335", -3.2))
sp, gp_ = path("0001104659-24-040163", "EX-99.1__*.rows.txt"), path("0001104659-25-063843", "EX-99.1__*.rows.txt")
quote(sp, "for a total enterprise value (including net debt) of approximately $18.25 billion")
quote(sp, "The transaction is expected to be funded through cash on hand and debt.")
prt("HD105", "0000354950-24-000118", 1, 2024, "2024-04-28", -2.8, NOHDS, capital=("an agreement to buy SRS Distribution for about $18.25 billion, to be funded with cash and debt",
    "in March, the Company entered into a definitive agreement to acquire SRS Distribution Inc. (SRS)"), extra=[SRS])
prt("HD106", "0000354950-24-000189", 2, 2024, "2024-07-28", -3.3, "net sales include about $1.3 billion from SRS Distribution, acquired on June 18, 2024, about six weeks; the transaction and ticket figures leave out it and HD Supply",
    quotes=["Total sales include $1.3 billion from the recent acquisition of SRS Distribution Inc. (SRS), which represents approximately six weeks of sales in the quarter.", "related to the SRS acquisition of $39 million"])
prt("HD107", "0000354950-24-000227", 3, 2024, "2024-10-27", -1.3, NOSRS, quotes=["related to SRS which was acquired on June 18, 2024."])
prt("HD108", "0000354950-25-000030", 4, 2024, "2025-02-02", 0.8, "the 14th week added about $2.5 billion to net sales; comparable sales leave it out; " + NOSRS, note=("with about $0.30 from the 14th week in it", "The 14th week added approximately $0.30 to diluted earnings per share for the quarter and the year."),
    year_txt="as reported (53 weeks), about $0.30 from the 53rd week included", stores=("2,347", -1.8), quotes=["The 14th week added approximately $2.5 billion in sales for the quarter and the year. The additional week is not included in comparable sales results for the quarter or the year."])
prt("HD109", "0000354950-25-000133", 1, 2025, "2025-05-04", -0.3, NOSRS)
quote(gp_, "to purchase all outstanding shares of GMS common stock for $110 per share")
quote(gp_, "implying a total enterprise value (including net debt) of approximately $5.5 billion")
prt("HD110", "0000354950-25-000195", 2, 2025, "2025-08-03", 1.0, NOSRS, capital=("an agreement of June 30, 2025 to buy GMS Inc. for about $5.5 billion, debt included",), extra=[GMS])
prt("HD111", "0000354950-25-000238", 3, 2025, "2025-11-02", 0.2, "net sales include about $900 million from GMS Inc., about eight weeks; " + NOSRS,
    quotes=["Total sales include approximately $900 million from the recent acquisition of GMS Inc. (GMS), which represents approximately eight weeks of sales in the quarter."])
prt("HD112", "0000354950-26-000026", 4, 2025, "2026-02-01", 0.4, "the year-ago quarter had a 14th week, about $2.5 billion of net sales; " + NOSRS, note=("against a year-ago quarter with about $0.30 from its 14th week",
    "The 14th week in fiscal 2024 added approximately $0.30 to diluted earnings per share to the fourth quarter and the year."), stores=("2,359", 0.3), quotes=["The 14th week in fiscal 2024 added approximately $2.5 billion of sales to the fourth quarter and the year."])
prt("HD113", "0000354950-26-000101", 1, 2026, "2026-05-03", 0.6, NOSRS)
prt("HD114", "0000354950-26-000145", 2, 2026, "2026-08-02", 1.7, NOSRS)
prt("HD115", "0000354950-26-000184", 3, 2026, "2026-11-01", 2.2, NOSRS)
assert [p["quarter"] for p in PR] == [f"Q{q} FY{y}" for y in range(21, 27) for q in (1, 2, 3, 4) if (21, 4) <= (y, q) <= (26, 3)]

# ── guides: one per release. The company gives the EPS as a percent change; the dollars are computed on the prior year's reported EPS ──
GUIDES = []
FYG = {y: next(p for p in PR if p["quarter"] == f"Q4 FY{(y - 1) % 100:02d}")["fy_gaap"] for y in range(2022, 2027)}      # the prior year as reported
two = lambda x: sorted(x) if isinstance(x, tuple) else [x, x]
DOC = lambda sid: f"{next(x for x in PR if x['source'] == sid)['quarter']} release"
r2 = lambda x: round(x + 1e-9, 2)


def stated(x, q):
    """the figure is in the quotation: 'flat' for zero"""
    return "flat" in q if x == 0 else re.search(rf"(?<![\d.])({re.escape(f'{abs(x):.1f}')}|{re.escape(f'{abs(x):g}')})(%| percent)", q)


def guide(sid, fy, sales=None, om=None, eps=None, eps_extra="", rev_note=None, words=None, quotes=()):
    """sales, om, eps: (the release's line, a figure or (low, high)). eps_extra: words after the EPS note. words: fields for what is said in words only"""
    p, b, x = REL[sid], FYG[fy], {}
    for k, v in (("s", sales), ("m", om), ("e", eps)):
        if v:
            quote(p, v[0])
            assert all(stated(z, v[0]) for z in two(v[1])), (sid, v)
    for s in quotes:
        quote(p, s)
    qs = [v[0] for v in (sales, om, eps) if v] + list(quotes)
    if eps:
        pc = two(eps[1])
        assert ("decline" in eps[0]) == (pc[0] < 0), sid
        pcs = f"{pc[0]:+g}%" if pc[0] == pc[1] else f"{pc[0]:+g}% to {pc[1]:+g}%".replace("+0%", "0%")
        x.update(eps_guide=[r2(b["eps"] * (1 + z / 100)) for z in pc], eps_guide_pct=pc, eps_guide_base=b["eps"], eps_guide_note=f"about {pcs} from fiscal {fy - 1}'s reported ${b['eps']:.2f}{eps_extra}")
    if sales:
        x.update(rev_guide=two(sales[1]), rev_guide_note=rev_note or "as published")
        assert ("decline" in sales[0]) == (x["rev_guide"][0] < 0), sid
    if om:                                        # a level, stepped from the prior year's reported margin (the fiscal 2010 encoding)
        lv = two(om[1])
        x.update(op_margin_guide_pct=lv, fy_margin_guide_base=b["op_margin"], fy_margin_guide_note=b["note"], margin_note="'" + re.search(r"(approximately|between) \d.*?(%|percent)( (to|and) [\d.]+%)?", om[0]).group(0) + "'")
    for k, (w, s) in (words or {}).items():
        quote(p, s)
        qs.append(s)
        x[k] = w
    GUIDES.append({"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": DOC(sid), "quotes": qs, **x})


# fiscal 2022: words first; a sales and a margin figure from May 2022, the EPS in words all year
guide("HD96", 2022, words={"fy_words": ("diluted EPS growth 'to be low single digits'", "Diluted earnings-per-share-growth to be low single digits"),
                          "rev_words": ("'Sales growth and comparable sales growth to be slightly positive'", "Sales growth and comparable sales growth to be slightly positive")})
quote(REL["HD96"], "Operating margin approximately flat with fiscal 2021")
GUIDES[-1].update(op_margin_guide_bp=[0, 0], fy_margin_guide_base=FYG[2022]["op_margin"], fy_margin_guide_note=FYG[2022]["note"], margin_note="'approximately flat with fiscal 2021'")     # 'flat' is 0
GUIDES[-1]["quotes"].append("Operating margin approximately flat with fiscal 2021")
MID = {"fy_words": ("diluted EPS growth 'to be mid-single digits'", "Diluted earnings-per-share-percent-growth to be mid-single digits")}
S3, M154 = ("Total sales growth and comparable sales growth of approximately 3.0 percent", 3.0), ("Operating margin of approximately 15.4 percent", 15.4)
guide("HD97", 2022, S3, M154, words=MID)
guide("HD98", 2022, S3, M154, words=MID, rev_note="reaffirmed")
guide("HD99", 2022, None, M154, words=MID, quotes=["Comparable sales growth of approximately 3.0 percent"])          # comparable sales only: the total sales figure stands
# fiscal 2023
guide("HD100", 2023, ("Sales growth and comparable sales growth to be approximately flat compared to fiscal 2022", 0.0), ("Operating margin rate of approximately 14.5 percent", 14.5), rev_note="'approximately flat'",
      words={"fy_words": ("diluted EPS decline 'to be mid-single digits'", "Diluted earnings-per-share-percent-decline to be mid-single digits")})
for sid, s, m, e, n in (("HD101", (-2.0, -5.0), (14.3, 14.0), (-7.0, -13.0), None), ("HD102", (-2.0, -5.0), (14.3, 14.0), (-7.0, -13.0), "reaffirmed"), ("HD103", (-3.0, -4.0), (14.2, 14.1), (-9.0, -11.0), None)):
    guide(sid, 2023, (f"Sales and comparable sales to decline between {-s[0]:g}% and {-s[1]:g}% compared to fiscal 2022", s), (f"Operating margin rate to be between {m[0]}% and {m[1]}%", m),
          (f"Diluted earnings-per-share-percent-decline between {-e[0]:g}% and {-e[1]:g}% compared to fiscal 2022", e), rev_note=n)
# fiscal 2024, 53 weeks
W53 = ", about $0.30 from the 53rd week included"
WQ = ["53rd week projected to add approximately $2.3 billion to total sales", "53rd week expected to contribute approximately $0.30 of diluted earnings per share"]
G24 = (("Total sales growth of approximately 1.0% including the 53rd week", 1.0), ("Operating margin of approximately 14.1%", 14.1), ("53-week diluted earnings-per-share-percent growth of approximately 1.0%", 1.0))
guide("HD104", 2024, *G24, W53, "the 53rd week, about $2.3 billion, included", quotes=WQ)
guide("HD105", 2024, *G24, W53, "reaffirmed, the 53rd week included, SRS Distribution not", quotes=WQ + ["Since the acquisition has not closed, the following guidance does not reflect any impacts from the SRS acquisition"])
ADJ = "; the adjusted guide, {} from ${}, leaves out the amortization of acquired intangibles"
SQ = "SRS expected to contribute approximately $6.4 billion in incremental sales"
guide("HD106", 2024, ("Total sales to increase between 2.5% and 3.5% including the 53rd week", (2.5, 3.5)), ("Operating margin rate to be between 13.5% to 13.6%", (13.5, 13.6)), ("53-week diluted earnings-per-share-percent decline between 2% and 4%", (-2.0, -4.0)),
      W53 + "; the adjusted guide, -1% to -3%, leaves out the amortization of acquired intangibles", "the 53rd week and about $6.4 billion from SRS Distribution included", quotes=WQ + [SQ, "adjusted(1), (3) diluted earnings-per-share to decline between 1% and 3%"])
guide("HD107", 2024, ("Total sales to increase approximately 4% including SRS and the 53rd week", 4.0), ("Operating margin of approximately 13.5%", 13.5), ("53-week diluted earnings-per-share to decline approximately 2% from $15.11 in fiscal 2023", -2.0),
      W53 + ADJ.format("about -1%", "15.25"), "the 53rd week and about $6.4 billion from SRS Distribution included", quotes=WQ + [SQ, "53-week adjusted(1) diluted earnings-per-share to decline approximately 1% from $15.25 in fiscal 2023"])
# fiscal 2025, 52 weeks against 53
for sid, s, m, e, a, n in (("HD108", 2.8, 13.0, "3%", "2%", "52 weeks against 53"), ("HD109", 2.8, 13.0, "3%", "2%", "reaffirmed, 52 weeks against 53"), ("HD110", 2.8, 13.0, "3%", "2%", "reaffirmed, 52 weeks against 53"),
                           ("HD111", 3.0, 12.6, "6.0%", "5.0%", "52 weeks against 53, about $2.0 billion from GMS Inc. included")):
    guide(sid, 2025, (f"Total sales growth of approximately {s}%", s), (f"Operating margin of approximately {m}%", m), (f"Diluted earnings-per-share to decline approximately {e} from $14.91 in fiscal 2024", -float(e[:-1])),
          ", 52 weeks against 53" + ADJ.format(f"about -{a}", "15.24"), n, quotes=["a 52-week year compared to fiscal 2024, a 53-week year", f"diluted earnings-per-share to decline approximately {a} from $15.24 in fiscal 2024"]
          + (["GMS expected to contribute approximately $2.0 billion in incremental sales"] if sid == "HD111" else []))
# fiscal 2026
G26 = (("Total sales growth of approximately 2.5% to 4.5%", (2.5, 4.5)), ("Operating margin of approximately 12.4% to 12.6%", (12.4, 12.6)), ("Diluted earnings-per-share to grow approximately flat to 4.0% from $14.23 in fiscal 2025", (0.0, 4.0)))
A26 = "diluted earnings-per-share to grow approximately flat to 4.0% from $14.69 in fiscal 2025"
A0 = ADJ.format("about 0% to +4%", "14.69")
guide("HD112", 2026, *G26, A0, quotes=[A26])
guide("HD113", 2026, *G26, A0, "reaffirmed", quotes=[A26])
guide("HD114", 2026, *G26, "; it includes IEEPA tariff refunds, expected to offset part of unplanned costs" + A0, "reaffirmed",
      quotes=[A26, "Guidance includes IEEPA tariff refunds, which are expected to partially offset unplanned fuel, energy, and other product input costs throughout the fiscal year."])
guide("HD115", 2026, ("Total sales growth of approximately 4.5%", 4.5), ("Operating margin of approximately 12.4%", 12.4), ("Diluted earnings-per-share to grow approximately 1.5% from $14.23 in fiscal 2025", 1.5), ADJ.format("about +2.0%", "14.69"),
      quotes=["diluted earnings-per-share to grow approximately 2.0% from $14.69 in fiscal 2025"])
assert [x["source"] for x in GUIDES] == [p["source"] for p in PR]

# ── dividends: each from the release that announces it (the 10-Qs' tables confirm the rate) ──
DIV = []
for sid, rate, s in (("HD96", 1.90, "its board of directors approved a 15 percent increase in its quarterly dividend to $1.90 per share"), ("HD100", 2.09, "its board of directors approved a 10 percent increase in its quarterly dividend to $2.09 per share"),
                     ("HD104", 2.25, "its board of directors approved a 7.7% increase in its quarterly dividend to $2.25 per share"), ("HD108", 2.30, "its board of directors approved a 2.2% increase in its quarterly dividend to $2.30 per share"),
                     ("HD112", 2.33, "its board of directors approved a 1.3% increase in its quarterly dividend to $2.33 per share")):
    pr = next(x for x in PR if x["source"] == sid)
    DIV.append({"published": pr["published"], "source": sid, "quarterly": rate, "note": f"{rate_txt(rate * 4)} a year: {rate_txt(rate)} declared for the quarter ({pr['quarter']} release)", "quote": quote(REL[sid], s)})
for acc, r in (("0000354950-22-000158", 1.90), ("0000354950-22-000193", 1.90), ("0000354950-22-000239", 1.90), ("0000354950-23-000144", 2.09), ("0000354950-23-000185", 2.09), ("0000354950-23-000240", 2.09), ("0000354950-24-000152", 2.25),
               ("0000354950-24-000201", 2.25), ("0000354950-24-000240", 2.25), ("0000354950-25-000165", 2.30), ("0000354950-25-000217", 2.30), ("0001628280-25-053868", 2.30), ("0001628280-26-038247", 2.33), ("0001628280-26-058715", 2.33),
               ("0001628280-26-075287", 2.33)):
    x = next(r1(z) for z in text(path(acc, "10-Q__*.rows.txt"))[2] if cells(z)[0] == "Cash dividends per share" and "|" in z)
    assert num(cells(x)[1]) == r, (acc, x)

for s in SOURCES:
    assert s not in OLD["sources"]
F["sources"] = dict(sorted({**F["sources"], **SOURCES}.items(), key=lambda x: int(x[0][2:])))
F["history_vintages"] += VIN
F["prints"] += PR
F["guides"] += GUIDES
F["dividends"] += DIV
F["events"] += EVENTS
assert dump(cut_back(F)) == dump(OLD), "an earlier fact changed"
js = dump(F)
json.dump(CHECK, open(os.path.join(SP, "checklist_hd_2022.json"), "w"), ensure_ascii=False, indent=1)
if A.check:
    same = open(A.out, encoding="utf-8").read() == js
    print("identical" if same else "DIFFERS")
    sys.exit(0 if same else 1)
with open(A.out, "w", encoding="utf-8") as fh:
    fh.write(js)
for p in PR:
    print(p["quarter"], p["published"], p["release_time"][-16:], p["sales_b"], p["sales_pct"], "comp", p["comps_pct"], "gm", p["gross_margin"], p["gross_margin_bp"], "om", p["op_margin"], p["op_margin_bp"], "inv", p["inventory_pct"],
          p["inventory_gap_pp"], "eps", p["eps_q"], p["eps_q_prior"], p["diluted_shares_m"], p["cash_b"], p["volumes"], "|", p["cash_return_text"], "|", p.get("eps_note"))
    if "fy_actual" in p:
        print("   ", p["fy_actual"])
for x in GUIDES:
    print(x["fy"], x["published"], x["doc"], {k: v for k, v in x.items() if k not in ("quotes", "fy", "published", "doc", "source")})
for v in VIN:
    print({k: x for k, x in v.items() if k not in ("why", "groups")})
