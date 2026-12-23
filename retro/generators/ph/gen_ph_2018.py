#!/usr/bin/env python3
"""
Extend retro/facts/PH.json (Parker-Hannifin Corporation, NYSE: PH, CIK 76334) with 2018-2021, asserting every 2008-2017 fact unchanged
(retro/README.md, "PH 2018-2021"). The readers (need(), row(), num(), prices()) are gen_ph.py's own, taken from its source.

    python3 retro/tools/edgar.py index 76334 DIR
    python3 retro/tools/edgar.py fetch 76334 DIR --from 2018-01-01 --to 2021-12-31 --forms 8-K 8-K/A 10-Q 10-K
    python3 -I retro/generators/ph/gen_ph_2018.py DIR         # -> retro/facts/PH.json, DIR/checklist_ph_2018.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_ph_2018.json

The sheet is read as it stands and cut at 2017-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_ph_2014.py writes. To rebuild from
nothing, run gen_ph.py, gen_ph_2010.py, gen_ph_2014.py, then this file. Every figure is read from its own row by label. Asserted: the segments add to
sales and to segment operating income; each year-ago quarter equals that quarter's own release, or the recast table of the release that changes the
inventory method (fiscal 2020 and 2021, income and EPS only); the quarters add to the year; each full year agrees between the Q4 release and the 10-K;
the company's adjusted EPS equals the reported one and its listed items; the EPS ranges are the same in the release and on the slides; each stated
company total of the guides is compared with what its segments give; the FY2018 10-K's quarterly high and low prices equal Yahoo's. Only filings dated
to 2021-12-31 are read.

EPS basis. To the Q3 FY20 release the company's adjusted figure leaves out one-offs only, and it is used. The Q4 FY20 release (2020-08-06) announces that
the adjusted figure will also leave out the amortization of acquired intangibles, which recurs, so from the fiscal 2021 guide on the reported figures are
used, for the guides, the segment margin ranges and the year (the SYK 2014 and HON 2024 rule); fiscal 2020 keeps the $10.79 that release prints with the
amortization in. No figure is derived by putting the amortization back.

Extending: write the next generator the same way (a new BASE_SHA, a later RANGE_END).
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_ph.py"), encoding="utf-8").read()
_part = lambda a, b: _src[_src.index(a):_src.index(b)]
exec(compile("import datetime as dt\n" + _part("import glob", "# ── sources: accession"), os.path.join(HERE, "gen_ph.py"), "exec"))

RANGE_START, RANGE_END = "2018-01-01", "2021-12-31"
BASE_SHA = "7c3fb74cce9c2e502eb9be3cf7ea7ae0e6e0bb89374f0e5c800af3981c1cb560"
X2 = "(8-K, exhibits 99.1 and 99.2)"
SRC = {
    "PN63": ("0000076334-18-000006", "eightk", f"Q2 FY2018 results {X2}", "the Q2 FY18 print, the first figures on the U.S. tax law and the raised FY2018 adjusted EPS range"),
    "PN64": ("0000076334-18-000041", "eightk", f"Q3 FY2018 results {X2}", "the Q3 FY18 print and the raised FY2018 ranges"),
    "PN65": ("0000076334-18-000069", "eightk", f"Q4 and full-year FY2018 results {X2}", "the Q4 FY18 print, the FY2018 figures, the first FY2019 ranges and the dividend of $0.76 a quarter"),
    "PN66": ("0000076334-18-000087", "tenk", "FY2018 Form 10-K", "the FY2018 history vintage: fiscal 2014-2018; the dividend rate of $3.04 a year"),
    "PN67": ("0000076334-18-000115", "eightk", f"Q1 FY2019 results {X2}", "the Q1 FY19 print and the raised FY2019 ranges"),
    "PN68": ("0000076334-19-000012", "eightk", f"Q2 FY2019 results {X2}", "the Q2 FY19 print, the raised FY2019 EPS range and the lowered sales range"),
    "PN69": ("0000076334-19-000044", "eightk", f"Q3 FY2019 results {X2}", "the Q3 FY19 print and the narrowed FY2019 EPS range"),
    "PN70": ("0000076334-19-000064", "eightk", f"Q4 and full-year FY2019 results {X2}", "the Q4 FY19 print, the FY2019 figures, the first FY2020 ranges and the dividend of $0.88 a quarter"),
    "PN71": ("0000076334-19-000096", "tenk", "FY2019 Form 10-K", "the FY2019 history vintage: fiscal 2015-2019; the dividend rate of $3.52 a year"),
    "PN72": ("0000076334-19-000127", "eightk", f"Q1 FY2020 results {X2}", "the Q1 FY20 print and the revised FY2020 ranges, the first with LORD and Exotic Metals"),
    "PN73": ("0000076334-20-000004", "eightk", f"Q2 FY2020 results {X2}", "the Q2 FY20 print and the raised FY2020 EPS range"),
    "PN74": ("0000076334-20-000044", "eightk", f"Q3 FY2020 results {X2}", "the Q3 FY20 print and the withdrawal of the FY2020 guide"),
    "PN75": ("0000076334-20-000072", "eightk", f"Q4 and full-year FY2020 results {X2}", "the Q4 FY20 print, the FY2020 figures and the first FY2021 ranges"),
    "PN76": ("0000076334-20-000099", "tenk", "FY2020 Form 10-K", "the FY2020 history vintage: fiscal 2016-2020; the dividend rate of $3.52 a year"),
    "PN77": ("0000076334-20-000128", "eightk", f"Q1 FY2021 results {X2}", "the Q1 FY21 print and the raised FY2021 ranges"),
    "PN78": ("0000076334-21-000026", "eightk", f"Q2 FY2021 results {X2}", "the Q2 FY21 print and the raised FY2021 ranges"),
    "PN79": ("0000076334-21-000097", "eightk", f"Q3 FY2021 results {X2}", "the Q3 FY21 print and the raised FY2021 ranges"),
    "PN80": ("0000076334-21-000140", "eightk", f"Q4 and full-year FY2021 results {X2}", "the Q4 FY21 print, the FY2021 figures, the first FY2022 ranges and the dividend of $1.03 a quarter"),
    "PN81": ("0000076334-21-000187", "tenk", "FY2021 Form 10-K", "the FY2021 history vintage: fiscal 2019-2021; the dividend rate of $4.12 a year"),
    "PN82": ("0000076334-21-000222", "eightk", f"Q1 FY2022 results {X2}", "the Q1 FY22 print and the raised FY2022 ranges"),
}
exec(compile(_part("FILE, TXT, ROWS, CHECK", "PX = prices()"), "gen_ph.py (readers)", "exec"))
_load = load


def load(key):
    """gen_ph.py's reader; the annual report is inside the 10-K, without an exhibit 13."""
    if key in TXT:
        return key
    if SRC[key.partition(":")[0]][1] == "tenk" and ":" not in key:
        k = _load(key + ":body")
        FILE[key], TXT[key], ROWS[key] = FILE[k], TXT[k], ROWS[k]
        return key
    return _load(key)


PX = prices()
DAYS = sorted(PX)

# ── the 2008-2017 sheet ──
sheet = json.load(open(OUT, encoding="utf-8"))
early = lambda x: x["published"] < RANGE_START
sheet["sources"] = {k: v for k, v in sheet["sources"].items() if early(v)}
for k in ("history_vintages", "prints", "guides", "dividends", "events", "company_names", "listings"):
    sheet[k] = [x for x in sheet[k] if early(x)]
base_text = json.dumps(sheet, ensure_ascii=False, indent=1) + "\n"
assert hashlib.sha256(base_text.encode()).hexdigest() == BASE_SHA, "a 2008-2017 fact differs from gen_ph_2014.py's sheet"

for sid, (acc, folder, title, supports) in SRC.items():
    r = ACC[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day, how = t.date().isoformat(), f"accepted {t:%Y-%m-%d %H:%M} ET"
    if t.hour >= 16:
        day = min(d for d in DAYS if d > day)
        how += ", after the close: counted from the next trading day"
    else:
        how += ", before the open" if (t.hour, t.minute) < (9, 30) else ", before the close"
        assert day in PX, (sid, day, "not a trading day")
    assert RANGE_START <= day <= RANGE_END
    sheet["sources"][sid] = {"published": day, "filed": how, "title": f"Parker-Hannifin Corporation, {title} (accession {acc})",
                             "url": f"https://www.sec.gov/Archives/edgar/data/76334/{acc.replace('-', '')}/{r[4]}", "supports": supports}
SOURCES = sheet["sources"]
pub = lambda sid: SOURCES[sid]["published"]
assert [pub(s) for s in SRC] == sorted(pub(s) for s in SRC)
r4 = lambda v: round(v, 4)
pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)
fm = lambda v: f"${v:,.1f}M" if v >= 0 else f"$({-v:,.1f})M"
M = lambda v: round(v / 1000, 3)
NAMES = {"na": "Diversified Industrial North America", "intl": "Diversified Industrial International", "aero": "Aerospace Systems"}
SEG_ROWS = [("na", "North America"), ("intl", "International"), ("aero", "Aerospace Systems")]
KS = ("na", "intl", "aero")

# ── prints and guides ──
PRINTS = [("Q2 FY18", "PN63"), ("Q3 FY18", "PN64"), ("Q4 FY18", "PN65"), ("Q1 FY19", "PN67"), ("Q2 FY19", "PN68"), ("Q3 FY19", "PN69"), ("Q4 FY19", "PN70"),
          ("Q1 FY20", "PN72"), ("Q2 FY20", "PN73"), ("Q3 FY20", "PN74"), ("Q4 FY20", "PN75"), ("Q1 FY21", "PN77"), ("Q2 FY21", "PN78"), ("Q3 FY21", "PN79"),
          ("Q4 FY21", "PN80"), ("Q1 FY22", "PN82")]
REC = "before approximately ${} million of business realignment expenses and ${} million of Clarcor costs, before tax"
LEFT = {   # what the company's adjusted range leaves out, in the release's and the slides' words
    "PN63": REC.format(58, 52) + ", without the $1.65 a share of one-time adjustments of the U.S. tax reform and the gain on the sale and write-down of assets",
    "PN64": REC.format(50, 45) + ", without the one-time impact of the U.S. tax reform and the gain on the sale and write-down of assets",
    "PN65": REC.format(22, 13), "PN67": REC.format(22, 13),
    "PN68": REC.format(19, 16) + ", and without an income tax expense of $14 million related to the U.S. tax reform",
    "PN69": REC.format(16, 14) + ", and without an income tax expense of $14 million related to the U.S. tax reform",
    "PN70": "before approximately $20 million of business realignment expenses, before tax, without the pending acquisitions of LORD and Exotic Metals",
    "PN72": "before approximately $40 million of business realignment expenses, $27 million of costs to achieve and $200 million of one-time acquisition expenses, before tax, with LORD and Exotic Metals",
    "PN73": "before approximately $40 million of business realignment expenses, $27 million of costs to achieve and $185 million of one-time acquisition expenses, before tax, with LORD and Exotic Metals"}
# from the fiscal 2021 guide the reported range is used; what it holds
HELD = {"PN75": "after approximately $65 million of business realignment expenses, $19 million of costs to achieve and $321 million of amortization of acquired intangibles, before tax",
        "PN77": "after approximately $60 million of business realignment expenses, $18 million of costs to achieve and $322 million of amortization of acquired intangibles, and with a gain of approximately $101 million on the sale of land, before tax",
        "PN78": "after approximately $60 million of business realignment expenses, $15 million of costs to achieve and $322 million of amortization of acquired intangibles, and with a gain of approximately $101 million on the sale of land, before tax",
        "PN79": "after approximately $50 million of business realignment expenses, $13 million of costs to achieve and $324 million of amortization of acquired intangibles, and with a gain of approximately $101 million on the sale of land, before tax",
        "PN80": "after approximately $35 million of business realignment expenses, $7 million of LORD costs to achieve and $320 million of amortization of acquired intangibles, before tax",
        "PN82": "after $52 million of acquisition-related expenses, approximately $35 million of business realignment expenses, $7 million of LORD costs to achieve and $320 million of amortization of acquired intangibles, before tax"}
WITHDRAWN = "For that reason, we are withdrawing our earnings guidance for fiscal year 2020."
AMORT = "going forward, Parker will include intangible asset amortization expense related to acquisitions as a line item in its adjustments to earnings."
NEXT = {1: "Q2 FY{0} print (January or February)", 2: "Q3 FY{0} print (April or May)", 3: "Q4 FY{0} print (August)", 4: "Q1 FY{1} print (October or November)"}
QEND = {1: "September 30", 2: "December 31", 3: "March 31", 4: "June 30"}
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
PTI = "Income before income taxes"
DIL = r"Average shares outstanding during period ?[-–—] ?Diluted"
by = {p["quarter"]: p for p in sheet["prints"]}
out, guides = [], []


def order(sid, where):
    g = re.search(rf"Orders (?:(increased|declined|decreased) (\d+)%|were flat) {where}", TXT[load(sid)])
    assert g, (sid, where)
    need(sid, g[0])
    return 0.0 if g[1] is None else float(g[2]) * (1 if g[1] == "increased" else -1)


def adj_total(sid, rev, sop):
    """The slides' company line of adjusted segment margin for the quarter: [$M, %, year-ago $M, %], found by the quarter's own sales and segment operating income."""
    for g in re.finditer(r"Adjusted (?:\$ )?([\d,]+)\$? ([\d.]+) ?% (?:\$ )?([\d,]+)\$? ([\d.]+) ?%", TXT[load(f"{sid}:slides")]):
        v = [num(x) for x in g.groups()]
        if abs(v[0] / (rev[0] / 1000) * 100 - v[1]) < 0.07 and abs(v[2] / (rev[1] / 1000) * 100 - v[3]) < 0.07 and v[0] * 1000 > sop[0] and v[2] * 1000 > sop[1]:
            need(f"{sid}:slides", g[0])
            return v
    raise SystemExit(f"{sid}: no adjusted segment margin")


def recon(sid, eps, n, q):
    """The release's reconciliation: {item: values}, adjusted EPS. Reported EPS plus the items gives the adjusted figure."""
    i_a, a = row(sid, "Earnings per diluted share", n)
    assert a == eps, (sid, "the reconciliation starts from reported EPS")
    i_z, A = row(sid, "Adjusted earnings per diluted share", n, i_a)
    items = {}
    for i in range(i_a + 1, i_z):
        lab, v = cells(sid, i)
        if sid == "PN64" and lab == "Acquisition-related expenses" and len(v) == 3:      # the filing leaves the third cell (nine months, fiscal 2018) empty
            v = [v[0], v[1], 0.0, v[2]]
        if len(v) >= n:
            need(sid, ROWS[sid][i])
            items[re.sub(r"(?<=adjustments)1$", "", lab)] = v[:n]
    for j in range(n):
        assert abs(eps[j] + sum(v[j] for v in items.values()) - A[j]) < 0.0151, (sid, j, eps[j], items, A[j])
    return items, A


words = lambda items, j: ", ".join(f"{k if re.match(r'U\.S\.|Clarcor|L(?:ord|ORD)|Exotic', k) else k.lower() if k.startswith('(Gain)') else k[0].lower() + k[1:]} {'-' if v[j] < 0 else ''}${abs(v[j]):.2f}" for k, v in items.items() if v[j])
RECAST = {}
for qn, sid in PRINTS:
    q, fy = int(qn[1]), 2000 + int(qn[-2:])
    n = 2 if q == 1 else 4
    load(sid)
    _, rev = row(sid, "Net sales", n)
    i_p, pti = row(sid, PTI, n)
    _, tax = row(sid, "Income taxes", n, i_p)
    i_n, nall = row(sid, "Net income", n, i_p)
    _, nci = row(sid, "Less: Noncontrolling interests", n, i_n)
    _, ni = row(sid, "Net income attributable to common shareholders", n, i_n)
    _, eps = row(sid, "Diluted earnings per share", n)
    _, sh = row(sid, DIL, n)
    _, div = row(sid, "Cash dividends per common share", n)
    for j in range(n):
        assert abs(pti[j] - tax[j] - nall[j]) <= 1 and abs(nall[j] - nci[j] - ni[j]) <= 1 and abs(ni[j] * 1000 / sh[j] - eps[j]) < 0.0101, (sid, j, "income")
    ind = [i for i, l in enumerate(ROWS[sid]) if norm(l) == "Diversified Industrial:"]
    tot_i, sop = row(sid, "Total segment operating income", n)
    s0, o0 = [i for i in ind if i < tot_i][-2:]
    S = {k: row(sid, re.escape(lbl), n, s0, stop=o0)[1] for k, lbl in SEG_ROWS}
    O = {k: row(sid, re.escape(lbl), n, o0, stop=tot_i)[1] for k, lbl in SEG_ROWS}
    for j in range(n):
        assert abs(sum(v[j] for v in S.values()) - rev[j]) <= 1 and abs(sum(v[j] for v in O.values()) - sop[j]) <= 1, (sid, j, "segments")
    _, cash = row(sid, "Cash and cash equivalents", 2)
    _, notes = row(sid, "Notes payable(?: and long-term debt payable within one year)?", 2)
    _, ltd = row(sid, "Long-term debt", 2)
    items, A = recon(sid, eps, n, q)
    amort = "Acquired intangible asset amortization expense" in items
    assert amort == (fy >= 2021), (sid, "the company's adjusted basis")
    raw = {"rev_m": M(rev[0]), "rev_prior_m": M(rev[1]), "na_m": M(S["na"][0]), "na_prior_m": M(S["na"][1]), "intl_m": M(S["intl"][0]), "intl_prior_m": M(S["intl"][1]),
           "sp_m": M(sop[0]), "sp_prior_m": M(sop[1]), "pti_m": M(pti[0]), "pti_prior_m": M(pti[1]),
           "eps_printed": eps[0], "eps_prior_printed": eps[1], "dil_sh_printed_m": round(sh[0] / 1e6, 3), "split_factor": 1}
    if amort:
        am = items["Acquired intangible asset amortization expense"]
        co, co0 = eps[0], eps[1]
        enote = (f"diluted ${co:.2f} vs ${co0:.2f} as reported; the company's adjusted figures (${A[0]:.2f} vs ${A[1]:.2f}) also leave out the amortization of acquired intangibles "
                 f"(${am[0]:.2f} vs ${am[1]:.2f} a share before tax), which recurs, and are not used; the release's other items this quarter: {words({k: v for k, v in items.items() if v is not am}, 0)}")
        mnote = ""
    else:
        co, co0 = A[0], A[1]
        raw["eps_company"], raw["eps_prior_company"] = co, co0
        enote = f"diluted ${co:.2f} vs ${co0:.2f}, the company's adjusted figures (${eps[0]:.2f} vs ${eps[1]:.2f} as reported; the release's items this quarter: {words(items, 0)})"
        at = adj_total(sid, rev, sop)
        raw["sp_adj_m"], raw["sp_adj_prior_m"] = at[0], at[2]
        mnote = f", segment margin {at[1]:.1f}% vs {at[3]:.1f}% as adjusted on the slides"
    o_tot = order(sid, "for total Parker")
    o_seg = [(nm, order(sid, f"in the {nm} {'Segment' if nm.startswith('Aero') else 'businesses'}" + (" on a rolling 12-month average basis" if nm.startswith("Aero") else ""))) for nm in NAMES.values()]
    lifo = (fy, q) in ((2021, 4), (2022, 1))           # the year-ago quarter recast for the change of inventory method
    p = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid,
         "release": f"{MON[int(pub(sid)[5:7]) - 1]} {int(pub(sid)[8:])}", "release_time": f"8-K {SOURCES[sid]['filed']}", "raw": raw,
         "sales_b": round(raw["rev_m"] / 1000, 3), "sales_pct": pct(rev[1], rev[0]), "na_pct": pct(S["na"][1], S["na"][0]), "intl_pct": pct(S["intl"][1], S["intl"][0]),
         "segm": mg(sop[0], rev[0]), "segm_bp": round((mg(sop[0], rev[0]) - mg(sop[1], rev[1])) * 100, 1),
         "ptm": mg(pti[0], rev[0]), "ptm_bp": round((mg(pti[0], rev[0]) - mg(pti[1], rev[1])) * 100, 1),
         "orders_pct": o_tot, "eps_q": co, "eps_q_prior": co0, "diluted_shares_m": round(sh[0] / 1e6, 3),
         "sales_note": f"net sales {fm(M(rev[0]))} vs {fm(M(rev[1]))} a year earlier; Aerospace Systems {pct(S['aero'][1], S['aero'][0]):+.1f}%",
         "seg_note": (f"total orders {o_tot:+.0f}% (" + ", ".join(f"{nm} {v:+.0f}%" + (" on a rolling 12 months" if nm.startswith("Aerospace") else "") for nm, v in o_seg)
                      + "), at constant currency and without acquisitions, as the release states them"),
         "margin_note": f"total segment operating income {fm(M(sop[0]))} vs {fm(M(sop[1]))}{mnote}, income before taxes {fm(M(pti[0]))} vs {fm(M(pti[1]))}"
                        + (" (the year-ago quarter as recast for the change of inventories from the LIFO to the FIFO method)" if lifo else "")
                        + (" (with a gain on the sale of land)" if sid == "PN78" else ""),
         "eps_note": enote, "cash_note": f"cash {fm(M(cash[0]))}, notes payable and long-term debt {fm(M(notes[0] + ltd[0]))} on {QEND[q]}",
         "next_print": NEXT[q].format(f"{fy % 100:02d}", f"{fy % 100 + 1:02d}"), "seg_names": {"na": NAMES["na"], "intl": NAMES["intl"]}}
    need(sid, "constant currency exchange rates, with the prior year restated to the current-year rates.")
    need(sid, "All exclude acquisitions until they can be reflected in both the numerator and denominator.")
    a = by[f"Q{q} FY{fy % 100 - 1:02d}"]["raw"]        # the year-ago quarter is that quarter's own release
    for k in ("rev_m", "na_m", "intl_m", "sp_m") + (() if lifo else ("pti_m",)):
        assert abs(raw[k.replace("_m", "_prior_m")] - a[k]) < 0.0015, (qn, k, raw[k.replace("_m", "_prior_m")], a[k])
    if sid == "PN80":                                  # the change of inventory method, with the quarters of both years recast
        need(sid, "During the fourth quarter of fiscal 2021, the company voluntarily changed its method of accounting for certain domestic inventory previously valued by the LIFO method to the FIFO method.")
        i21 = next(i for i, l in enumerate(ROWS[sid]) if norm(l) == "LIFO ACCOUNTING CHANGE")
        for y in (2021, 2020):
            i_, v_ = row(sid, PTI, 4, i21, nth=2021 - y)
            RECAST[y] = {"pti": v_, "eps": row(sid, "Diluted", 4, i_)[1]}
        assert RECAST[2021]["pti"][3] == pti[0] and RECAST[2021]["eps"][3] == eps[0]
    if lifo:
        assert (RECAST[fy - 1]["pti"][q - 1], RECAST[fy - 1]["eps"][q - 1]) == (pti[1], eps[1]), (qn, "the recast year-ago quarter")
    else:
        assert abs(eps[1] - a["eps_printed"]) < 0.0051, (qn, "year-ago EPS")
    if not amort and "eps_company" in a:
        assert co0 == a["eps_company"], (qn, co0, a["eps_company"])
    if q == 4:
        ytd = [by[f"Q{k} FY{fy % 100:02d}"] for k in (1, 2, 3)]
        for k, v in (("rev_m", rev), ("pti_m", pti), ("sp_m", sop)):
            three = sum(RECAST[2021]["pti"][:3]) / 1000 if (fy, k) == (2021, "pti_m") else sum(x["raw"][k] for x in ytd)
            assert abs(three + raw[k] - M(v[2])) < 0.0045, (qn, k, "quarters")
        ly = f"FY{fy % 100:02d}"
        fa = {"fy": fy, "fy_label": ly, "eps_normalized": eps[2] if amort else A[2], "gaap_eps": eps[2], "revenue_usd_b": round(rev[2] / 1e6, 6),
              "diluted_shares_m": round(sh[2] / 1e6, 3), "sales_growth": pct(rev[3], rev[2]),
              "pretax_margin": mg(pti[2], rev[2]), "pretax_margin_note": f"{ly} income before taxes {fm(M(pti[2]))} / net sales {fm(M(rev[2]))} ({qn} release), as reported",
              "tax_rate": r4(tax[2] / pti[2]), "tax_note": f"{ly} income taxes {fm(M(tax[2]))} on the same income", "op_margin_reported": mg(sop[2], rev[2])}
        left = {2018: "business realignment, Clarcor costs, a net loss on the sale and writedown of assets and the one-time impact of the U.S. tax reform",
                2019: "business realignment, Clarcor and LORD costs and a tax expense related to the U.S. tax reform",
                2020: "business realignment, LORD and Exotic Metals costs, acquisition expenses and a favorable tax settlement", 2021: None}[fy]
        if fy <= 2019:                                 # the next guide's margins are before the same kind of costs: the year's margin on the company's adjusted basis
            if fy == 2018:
                sadj = num(re.search(r"\$ ([\d,]+) 16\.2 %", need(f"{sid}:slides", "Adjusted $ 670 17.5 % $ 588 16.8 % $ 2,322 16.2 %"))[1])
                doc, what = f"{qn} slides", "business realignment and Clarcor costs"
            else:
                i_y = max(i for i in range(len(ROWS[sid])) if cells(sid, i)[0] == "Total segment operating income" and cells(sid, i)[1][:1] == [sop[2]])
                sadj = row(sid, "Adjusted total segment operating income", 1, i_y)[1][0] / 1000
                doc, what = f"{qn} release", "business realignment, Clarcor and LORD costs"
            fa["op_margin"] = round(sadj / (rev[2] / 1000) * 100, 2)
            fa["op_margin_note"] = f"{ly} total segment operating income before {what} {fm(sadj)} ({doc}) / net sales {fm(M(rev[2]))}; {mg(sop[2], rev[2]):.2f}% as reported"
            assert abs(sadj * 1000 - sop[2]) / rev[2] < 0.02 and sadj * 1000 > sop[2]
        else:                                          # the next guide's margins are used as reported, and so is the year's
            fa["op_margin"] = mg(sop[2], rev[2])
            fa["op_margin_note"] = f"{ly} total segment operating income {fm(M(sop[2]))} / net sales {fm(M(rev[2]))} ({qn} release), as reported, the basis of the margin range used"
        if fy == 2020:
            need(sid, AMORT)
        fa["normalization_note"] = (f"{ly} the company's ${A[2]:.2f} without {left} (${eps[2]:.2f} GAAP, {qn} release)" if not amort else
                                    f"{ly} ${eps[2]:.2f} GAAP: the company's adjusted ${A[2]:.2f} also leaves out the amortization of acquired intangibles, which recurs ({qn} release)")
        if amort:                                      # GAAP kept: the listed items without the amortization stay far under half of the year's income (both one-off tests)
            it = {k: v[2] for k, v in items.items() if k not in ("Acquired intangible asset amortization expense", "Tax effect of adjustments")}
            up, dn = sum(v for v in it.values() if v > 0), -sum(v for v in it.values() if v < 0)
            assert up < eps[2] / 2 and dn < (eps[2] - dn) / 2
            ONE = {"source": sid, "item_k": round(-(up - dn) * sh[2] / 1000), "income_k": ni[2],
                   "note": "business realignment, costs to achieve, acquisition expenses and a gain on the sale of land, net, before tax: the per-share items times diluted shares"}
        p["fy_actual"] = fa
    by[qn] = p
    p["_div"] = div[0]
    out.append(p)

    # ── the guide ──
    gfy = fy + 1 if q == 4 else fy
    if sid == "PN74":                                  # no range stands (the LOW 2020 rule)
        need(sid, WITHDRAWN)
        assert not re.search(r"guidance[^.]*in the range|Range \$", TXT[sid] + TXT[load(f"{sid}:slides")])
        guides.append({"fy": gfy, "published": pub(sid), "source": sid, "doc": f"{qn} release", "quote": WITHDRAWN, "withdrawn": True})
        continue
    w = need(sid, re.search(r"the company has (?:revised|increased|issued|maintained) guidance for earnings.*? on an adjusted basis\.", TXT[sid])[0])
    vals = [float(x) for x in re.findall(r"\$(\d+\.\d\d)", w)]
    assert len(vals) == 4 and vals[0] < vals[1] and vals[2] < vals[3], (sid, vals)
    rep, adj = vals[:2], vals[2:]
    new = gfy >= 2021
    for x in re.findall(r"\$(\d+) million", LEFT.get(sid, "") + HELD.get(sid, "")):     # the amounts named beside the range are the release's own
        assert re.search(rf"\${x} million", TXT[sid]), (sid, x)
    sl = load(f"{sid}:slides")
    t = TXT[sl]
    N1 = r"\(?\d*\.?\d+\)?%"
    rng = rf"~? ?({N1}) - ({N1})"
    val = lambda x: num(x.replace("%", ""))
    i = max(m.start() for m in re.finditer(rf"FY(?:20)?{gfy % 100} Guidance (?:Including Acquisitions |Increased |Issued )?EPS Midpoint", t))
    u = t[i:i + 2600]
    lab = "Diversified Industrial North America {0} Diversified Industrial International {0} Aerospace Systems {0} (?:Total )?Parker {0}"
    m = re.search(lab.format(rng + " " + rng), u[u.index("Segment Operating Margins"):])
    margins = [[sorted(val(x) for x in m.groups()[4 * k + 2 * b:4 * k + 2 * b + 2]) for k in range(4)] for b in (0, 1)]      # as reported, as adjusted
    need(sl, m[0])
    head = u[:u.index("Segment Operating Margins")]
    if fy == 2018 and q < 4:                           # sales growth is printed after the table
        z = re.search(r"Range \$[\d.]+ - \$[\d.]+ \$[\d.]+ - \$[\d.]+ [\d.]+ M " + " ".join([rng] * 4), u)
        sales = [sorted(val(x) for x in z.groups()[2 * k:2 * k + 2]) for k in range(4)]
    elif sid == "PN65":                                # total growth, then organic growth
        z = re.search(lab.format(rng + " " + rng), head)
        assert "Total Growth Organic Growth" in head
        sales = [sorted(val(x) for x in z.groups()[4 * k:4 * k + 2]) for k in range(4)]
    else:
        z = re.search(lab.format(rng), head)
        sales = [sorted(val(x) for x in z.groups()[2 * k:2 * k + 2]) for k in range(4)]
    need(sl, z[0])
    need(sl, f"Range ${rep[0]:.2f} - ${rep[1]:.2f} ${adj[0]:.2f} - ${adj[1]:.2f}")
    margin = margins[0 if new else 1]
    base = {k: S[k][2] for k in KS} if q == 4 else dict(S_last) if out[1:] else {k: v * 1000 for k, v in sheet["guides"][-1]["seg_base_m"].items()}
    S_last = dict(base)
    g = {"fy": gfy, "published": pub(sid), "source": sid, "doc": f"{qn} release", "quote": w, "eps_guide": rep if new else adj,
         "eps_guide_note": (f"as reported, {HELD[sid]}; the company's adjusted ${adj[0]:.2f}-{adj[1]:.2f} also leaves out that amortization, which recurs, and is not used" if new else
                            f"the company's adjusted range, {LEFT[sid]}; ${rep[0]:.2f}-{rep[1]:.2f} as reported"),
         "seg_sales_guide": dict(zip(KS, sales)), "seg_margin_guide": dict(zip(KS, margin)), "seg_base_m": {k: M(v) for k, v in base.items()},
         "seg_guide_doc": f"the slides filed with the {qn} release (exhibit 99.2)", "seg_names": NAMES, "total_sales_guide": sales[3], "total_margin_guide": margin[3]}
    if new:
        g["eps_guide_company"], g["total_margin_company"] = adj, margins[1][3]
        g["total_note"] = "margins as reported, as the slides state"
    else:
        g["eps_guide_published"], g["total_margin_reported"] = rep, margins[0][3]
        g["total_note"] = "margins before " + ("business realignment charges and Clarcor costs" if gfy <= 2019 else "business realignment charges" if sid == "PN70" else
                                               "business realignment charges, integration costs and acquisition expenses") + ", as the slides state"
    sb = sum(base.values())
    for j in (0, 1):                                   # the company's range against what its segments give
        s_ = sum(base[k] * g["seg_sales_guide"][k][j] for k in KS) / sb
        w_ = {k: base[k] * (1 + g["seg_sales_guide"][k][j] / 100) for k in KS}
        m_ = sum(w_[k] * g["seg_margin_guide"][k][j] for k in KS) / sum(w_.values())
        if abs(s_ - sales[3][j]) >= 0.5 or abs(m_ - margin[3][j]) >= 0.3:
            print("total against its segments:", sid, j, round(s_, 2), sales[3][j], round(m_, 2), margin[3][j])
            assert abs(s_ - sales[3][j]) < 1.0 and abs(m_ - margin[3][j]) < 0.7, (sid, j)
    guides.append(g)

# ── dividends: each new quarterly rate from the first filing that states it in numbers ──
rate = sheet["dividends"][-1]["quarterly"]
DIVS = {s: (v, f"The current annual dividend rate is ${v:.2f} per common share.") for s, v in {"PN66": 3.04, "PN71": 3.52, "PN76": 3.52, "PN81": 4.12}.items()}
seq = sorted([(pub(p["source"]), p["source"], p["_div"], p["quarter"]) for p in out] + [(pub(s), s, round(v[0] / 4, 4), None) for s, v in DIVS.items()])
divs = []
for day, sid, v, qn in seq:
    if v != rate:
        assert v > rate and qn, (sid, v, rate)
        divs.append({"published": day, "source": sid, "quarterly": v, "quote": norm(ROWS[sid][row(sid, "Cash dividends per common share", 2)[0]]),
                     "note": f"${v:.2f} a quarter ({qn} release)"})
        rate = v

# ── vintages: a year from the new 10-K that reports it, an older one from the vintage before; the company's own figure for a year keeps its place ──
BUS = ("Parker-Hannifin Corporation is a leading worldwide diversified manufacturer of motion and control technologies and systems, providing precision "
       "engineered solutions for a wide variety of mobile, industrial and aerospace markets.")
RISK = {2018: "The Company may be subject to risks arising from uncertainty in worldwide and regional economic conditions."}
RISK2 = "Risks arising from uncertainty in worldwide and regional economic conditions may harm our business and make it difficult to project long-term performance."
CLIM = r"Increased regulation of greenhouse gas emissions and other climate change concerns could subject (?:the Company|us) to additional costs and restrictions"
CO = {y: next(p for p in out if p["quarter"] == f"Q4 FY{y % 100}") for y in (2018, 2019, 2020, 2021)}
CO_NOTE = {2013: "without restructuring", 2014: "without the joint-venture gain, asset write downs and restructuring", 2015: "without business realignment and voluntary retirement expenses",
           2016: "without business realignment", 2017: "without business realignment and acquisition expenses",
           2018: "without business realignment, Clarcor costs, a net loss on the sale and writedown of assets and the one-time impact of the U.S. tax reform",
           2019: "without business realignment, Clarcor and LORD costs and a tax expense related to the U.S. tax reform",
           2020: "without business realignment, LORD and Exotic Metals costs, acquisition expenses and a favorable tax settlement, with the amortization of acquired intangibles in it"}
RESTATED = {("PN81", 2020): (9.29, 9.26), ("PN81", 2019): (11.48, 11.57)}      # reported EPS before and after the change of inventory method; the company's figures are not reprinted on that basis
VINT, moved = [], []
prior = sheet["history_vintages"][-1]
for sid, y in (("PN66", 2018), ("PN71", 2019), ("PN76", 2020), ("PN81", 2021)):
    ly = f"FY{y % 100:02d}"
    load(sid)
    n5 = 5 if y < 2021 else 3                          # the FY2021 10-K has no five-year table: its statement of income
    a0, sales = row(sid, "Net [Ss]ales", n5)
    if y == 2021:
        a0, sales = row(sid, "Net Sales", 3)
    _, eps = row(sid, "Diluted earnings per share", n5, a0)
    sh = [x / 1000 for x in row(sid, r"Diluted - weighted-average common shares, assuming exercise of (?:stock|equity)-based awards", 3)[1]]
    for word in ("cyclical", "cloud", "e-commerce", "ecommerce", "online", "on-line", "streaming", "electric vehicle", "electrif", "battery-electric", "crypto", "blockchain", "bitcoin", "digital currenc"):
        assert not re.search(rf"\b{word}", TXT[sid], re.I), (sid, "the word", word)
    ind = [i for i, l in enumerate(ROWS[sid]) if norm(l) == "Diversified Industrial:"]
    tot_i, segop = row(sid, "Total segment operating income", 3)
    s0, o0 = [i for i in ind if i < tot_i][-2:]
    SG = {k: row(sid, re.escape(lbl), 3, s0, stop=o0)[1] for k, lbl in SEG_ROWS}
    assert all(abs(sum(v[j] for v in SG.values()) - sales[j]) <= 1 for j in range(3)), sid
    i_p, pti = row(sid, PTI, 3)
    _, tax = row(sid, r"Income taxes(?: \(Note \d\))?", 3, i_p)
    assert row(sid, PTI, 3, tot_i)[1] == pti
    H = {k: dict(prior[k]) for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "eps_detail", "shares_detail")}
    for i in range(n5):
        k = str(y - i)
        fa = CO[y - i]["fy_actual"] if y - i >= 2018 else None
        was = fa["gaap_eps"] if fa else H["eps_detail"][k]["gaap"]
        if (sid, y - i) in RESTATED:
            assert (was, eps[i]) == RESTATED[(sid, y - i)], (sid, k, was, eps[i])
        else:
            assert was == eps[i], (sid, k, was, eps[i])
        co = fa["eps_normalized"] if fa else H["eps_normalized"][k]
        new_ = (co, round(sales[i] / 1e6, 6), round(sh[i] / 1000, 3) if i < 3 else H["diluted_shares_m"][k])
        if k in H["eps_normalized"]:
            old_ = tuple(H[f][k] for f in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"))
            if old_ != new_:
                moved.append((sid, k, old_, new_))
        H["eps_normalized"][k], H["revenue_usd_b"][k], H["diluted_shares_m"][k] = new_
        if y - i == 2021:
            H["eps_detail"][k] = {"printed": eps[i], "source": sid, "divided_by": 1, "gaap": eps[i], "basis": "GAAP"}
        elif fa:
            H["eps_detail"][k] = {"printed": co, "source": CO[y - i]["source"], "divided_by": 1, "gaap": eps[i], "basis": f"{CO_NOTE[y - i]}, as the company published it"}
        if i < 3:
            H["shares_detail"][k] = {"printed_m": round(sh[i] / 1000, 6), "source": sid, "times": 1}
    keep = [str(n) for n in range(y - 9, y + 1)]
    H = {k: {n: v[n] for n in keep} for k, v in H.items()}
    a = CO[y]["fy_actual"]
    assert (H["eps_normalized"][str(y)], H["revenue_usd_b"][str(y)]) == (a["eps_normalized"], a["revenue_usd_b"]) and abs(H["diluted_shares_m"][str(y)] - a["diluted_shares_m"]) < 0.002, (sid, a)
    assert (mg(pti[0], sales[0]), r4(tax[0] / pti[0]), mg(segop[0], sales[0]), pct(sales[1], sales[0])) == (a["pretax_margin"], a["tax_rate"], a["op_margin_reported"], a["sales_growth"]), sid
    ws = [need(sid, BUS), need(sid, RISK.get(y, RISK2))]
    clim = need(sid, re.search(CLIM, TXT[sid])[0])
    dist = need(sid, re.search(r"Diversified Industrial Segment products are marketed primarily through field sales employees and [^.]*independent distributor[^.]*\.", TXT[sid])[0])
    cars = need(sid, re.search(r"cars and light trucks?", TXT[sid])[0])
    _, cfo = row(sid, "Net cash provided by operating activities", 3)
    _, cx = row(sid, "Capital expenditures", 3)
    _, rp = row(sid, "Payments for common shares", 3)
    need(sid, DIVS[sid][1])
    items = []
    for n in keep:
        d_ = H["eps_detail"][n]
        if d_["printed"] != d_["gaap"]:
            items.append(f"FY{n[2:]} the company's ${d_['printed']:.2f} {CO_NOTE[int(n)]} (${d_['gaap']:.2f} GAAP" + (", restated for the change of inventory method" if (sid, int(n)) in RESTATED else "") + ")")
    if y == 2021:
        items.append("FY21 is GAAP, as the company's adjusted figure also leaves out the amortization of acquired intangibles, which recurs")
    srcs = [sid] + [s for s in dict.fromkeys([CO[y]["source"]] + [d_["source"] for k in reversed(keep) for d_ in (H["eps_detail"][k], H["shares_detail"][k])]) if s != sid]
    tests = {k: v for k, v in prior["one_off_test"].items() if k in keep}
    if y == 2021:
        tests["2021"] = ONE
    VINT.append({"published": pub(sid), "doc": SRC[sid][2], "sources": srcs, "fy_label": ly, "company": "Parker-Hannifin Corporation",
                 "business_line": "motion and control products (Diversified Industrial; Aerospace Systems)",
                 "fiscal_year_ends": {k: f"{k}-06-30" for k in keep}, "eps_normalized": H["eps_normalized"], "eps_excluded": {}, "revenue_usd_b": H["revenue_usd_b"],
                 "diluted_shares_m": H["diluted_shares_m"], "eps_detail": H["eps_detail"], "shares_detail": H["shares_detail"],
                 "normalization": "diluted EPS from continuing operations, GAAP, each year from the latest 10-K that reports it, except where the company published a figure without one-offs: " + "; ".join(items),
                 "shares_note": "average diluted shares, millions (the 10-Ks' five-year summaries and earnings-per-share notes)",
                 "pe_window_start": prior["pe_window_start"], "one_off_test": tests,
                 "prev_fy_sales_growth": a["sales_growth"], "prev_fy_op_margin": a["op_margin"], "prev_fy_op_margin_note": a["op_margin_note"] + f" (FY{y} 10-K)",
                 "check_pretax_margin": a["pretax_margin"], "check_pretax_note": f"{ly} income before taxes {fm(M(pti[0]))} / net sales {fm(M(sales[0]))} (FY{y} 10-K), as reported",
                 "tax_rate": a["tax_rate"], "tax_note": f"{ly} income taxes {fm(M(tax[0]))} on the same income (FY{y} 10-K)",
                 "fcf_label": ly, "fcf_b": round((cfo[0] + cx[0]) / 1e6, 3),
                 "fcf_note": f"net cash provided by operating activities {fm(M(cfo[0]))} less capital expenditures {fm(M(-cx[0]))}",
                 "cash_return_text": f"{fm(M(-rp[0]))} paid for common shares in {ly}",
                 "groups": [[NAMES[k], M(SG[k][0]), pct(SG[k][1], SG[k][0])] for k in KS], "groups_basis": f"{ly} segment net sales, $M (FY{y} 10-K segment table)",
                 "dividend_annual": DIVS[sid][0], "dividend_note": f"${DIVS[sid][0]:.2f} a year, the current annual rate (FY{y} 10-K)",
                 "margin_signal_name": "Pre-tax margin change", "kind": "DURABLE", "kind_text": "A diversified industrial manufacturer",
                 "why": f"DURABLE: a diversified manufacturer that no 10-K to date calls cyclical. The FY{y} 10-K: '" + ws[0].rstrip(".") + "'; its risk factors: '" + ws[1].rstrip(".") + "'",
                 "cloud_note": f"the FY{y} 10-K does not use the word cloud, and Parker sells none of the products in that scope",
                 "ecommerce_note": (f"ECOMMERCE's 'distribution' is read as the retail and consumer distribution it displaces, which Parker does not run: the FY{y} 10-K says '"
                                    + dist.rstrip(".") + "', and never uses the words e-commerce or online"),
                 "streaming_note": "Parker owns no networks and sells no pay-TV",
                 "transition_note": (f"Parker holds no oil, gas or coal reserves and refines nothing (oil and gas is one of the markets it sells to), and the FY{y} 10-K's climate words name costs, not lost "
                                     f"markets: '{clim}'"),
                 "ev_note": (f"EV's 'auto parts suppliers' is read as companies that live on cars: the FY{y} 10-K names '{cars}' as one of many end markets of the industrial businesses, "
                             "and electric vehicles nowhere"),
                 "crypto_note": f"Parker is no payments network, bank or exchange, and the FY{y} 10-K names no cryptocurrency or blockchain"})
    prior = VINT[-1]
for m in moved:
    print("a year the new 10-K moves:", m)

# ── prices: the quarterly highs and lows of the FY2018 10-K, the last to print them, against Yahoo's ──
FQ = [("07-01", "09-30", -1), ("10-01", "12-31", -1), ("01-01", "03-31", 0), ("04-01", "06-30", 0)]
pc, off_ = 0, []
i = next(i for i, l in enumerate(ROWS[load("PN66")]) if re.match(r"2018 \| High \| ", norm(l)))
for hl, line, agg in ((0, i, max), (1, i + 1, min)):
    need("PN66", ROWS["PN66"][line])
    v = cells("PN66", line)[1][:4]
    for k, (a, b, off) in enumerate(FQ):
        x, w = v[k], agg(PX[d][hl] for d in DAYS if f"{2018 + off}-{a}" <= d <= f"{2018 + off}-{b}")
        pc += 1
        if abs(x / w - 1) > 0.012:
            off_.append((2018, k + 1, "HL"[hl], x, round(w, 2)))
print("price checks:", pc, "off by more than 1.2%:", off_)

for p in out:
    p.pop("_div")
sheet["history_vintages"] += VINT
sheet["prints"] += out
sheet["guides"] += guides
sheet["dividends"] += divs
if "--check" in sys.argv:
    same = json.load(open(OUT, encoding="utf-8")) == json.loads(json.dumps(sheet))
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(sheet, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(DIR, "checklist_ph_2018.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{len(SRC)} new sources, {len(VINT)} vintages, {len(out)} prints, {len(guides)} guides, {len(divs)} dividends, {sum(map(len, CHECK.values()))} strings on the checklist")
