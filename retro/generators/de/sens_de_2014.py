#!/usr/bin/env python3
"""How far each DE 2014-2017 judgement call moves the classes: rebuild the 208 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read. The helpers are sens_de.py's and sens_de_2010.py's own, taken from their source.

    python3 retro/generators/de/sens_de_2014.py SCRATCH [PART/PARTS]      # PART/PARTS, e.g. 1/3: every third variant from the first on
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "sens_de.py"), encoding="utf-8").read()
_s10 = open(os.path.join(HERE, "sens_de_2010.py"), encoding="utf-8").read()
_h = _src[_src.index("import contextlib"):_src.index("def turf(f):")]
for a, b in (('"2008-01-01", "2009-12-31"', '"2014-01-06", "2017-12-31"'), ("len(dates) == 105", "len(dates) == 208")):
    assert _h.count(a) == 1, a
    _h = _h.replace(a, b)
exec(compile(_h, os.path.join(HERE, "sens_de.py"), "exec"))
exec(compile(_s10[_s10.index("def company(f, y, printed):"):_s10.index("def healthcare(f):")] + _s10[_s10.index("def nocur(f"):_s10.index("def drop(f, last):")], "sens_de_2010.py", "exec"))


def siteone_gain(f):
    """From the FY2016 10-K the FY2017 outlook plus the $66M gain it says the outlook leaves out."""
    g = copy.deepcopy(next(g for g in f["guides"] if g["doc"] == "Q4 FY16 release"))
    g.update(published="2016-12-19", ni_m=1466, eps=round(1466 / g["shares_m"], 3))
    f["guides"].insert(1 + next(i for i, x in enumerate(f["guides"]) if x["doc"] == "Q4 FY16 release"), g)


def no_gains(f):
    """The outlooks without the after-tax gains on SiteOne booked or announced by then (derived; the FY2016 ones from the 10-Q's and the release's figure)."""
    for doc, v in (("Q3 FY16 release", 1350 - 47), ("Q1 FY17 release", 1500 - 66), ("Q2 FY17 release", 2000 - 66 - 111), ("Q3 FY17 release", 2075 - 66 - 111 - 59)):
        ni(f, doc, v)


def no_wirtgen(f):
    ni(f, "Q4 FY17 release", 2575)
    points(f, {"Q4 FY17 release": 6})


def points(f, d):
    """The next quarter's growth without the points a purchase adds (+) or a sale takes away (-), as the release or its slides state them."""
    for g in f["guides"]:
        if g["doc"] in d:
            g["q_sales_pct"] -= d[g["doc"]]
            g["q_sales_lc"] -= d[g["doc"]]


ps = [p["quarter"] for p in facts0["prints"]]
eq = {p["quarter"]: p["eps_q"] for p in facts0["prints"]}
TTM = {ps[i]: round(sum(eq[x] for x in ps[i - 3:i + 1]), 3) for i in range(3, len(ps))}
sig = lambda v: [(f'float(LATEST["{k}"])', v) for k in ("ag_pct", "cf_pct", "sales_pct", "eop_margin_bp", "pt_margin_bp")]
WIN = "d > minus_years(as_of, 10)]"
FWD = '    fwd = [x - (g_["q_currency_pp"] or 0) for x in g_.get("q_sales_range", [g_["q_sales_pct"]] * 2)]\n'
LATE = [('assert g_["published"] == latest["published"] and g_["next_q"]', 'assert g_["next_q"]')]
FY = 'fy = lambda d: min(int(d[:4]) + (d[5:7] >= "11"), cur_fy)'
FYS = ('fy = lambda d: min(int(d[:4]) + (d > {"2013": "2013-10-27", "2014": "2014-11-02", "2015": "2015-11-01", "2016": "2016-10-30", "2017": "2017-10-29"}.get(d[:4], d[:4] + "-10-31")), cur_fy)')
FW = facts_with
V = [
    ("main", facts0, engine0, [], None),
    ("the net income outlook display only, the last full year's EPS standing", facts0, engine0, [("NI_GUIDE_AS_EPS = True ", "NI_GUIDE_AS_EPS = False ")], None),
    ("the last four quarters' EPS as current-year EPS", facts0, engine0, [('        eps_now = n_["eps"]\n', f"        eps_now = {TTM!r}[latest['quarter']]\n")], None),
    ("the outlook over the last full year's diluted shares", FW(shares), engine0, [], None),
    ("the FY2017 outlook plus the $66M SiteOne gain from the FY2016 10-K", FW(siteone_gain), engine0, LATE, None),
    ("the FY2016 and FY2017 outlooks without the SiteOne gains (derived)", FW(no_gains), engine0, [], None),
    ("FY2017 without the SiteOne gains ($5.95, derived)", FW(lambda f: set_eps(f, "2017", 5.95)), engine0, [], None),
    ("the FY2018 outlook and sales growth without Wirtgen ($2,575M, +29%)", FW(no_wirtgen), engine0, [], None),
    ("BASE without the points of the sold landscapes and water businesses", FW(lambda f: points(f, {"Q1 FY14 release": -3, "Q2 FY14 release": -4, "Q3 FY14 release": -4, "Q4 FY14 release": -2})), engine0, [], None),
    ("2006 and 2009 at GAAP ($3.08, $2.06)", FW(lambda f: (gaap(f, "2006"), gaap(f, "2009"))), engine0, [], None),
    ("2009 alone at GAAP", FW(lambda f: gaap(f, "2009")), engine0, [], None),
    ("the P/E window by the company's fiscal year-ends of 2013 to 2017", facts0, engine0, [(FY, FYS)], None),
    ("BASE on the outlook as reported, currency in", FW(nocur), engine0, [], None),
    ("BASE without the currency effect that only the slides state", FW(lambda f: nocur(f, True)), engine0, [], None),
    ("BASE on the full-year sales outlook without currency", facts0, engine0, [(FWD, '    fwd = [g_["fy_sales_pct"] - (g_["fy_currency_pp"] or 0)] * 2\n')], None),
    ("BASE on the latest quarter's equipment sales growth, no outlook", facts0, engine0, [(FWD, '    fwd = [latest["sales_pct"]] * 2\n')], None),
    ("a five-year P/E window", facts0, engine0, [(WIN, "d > minus_years(as_of, 5)]")], None),
    ("a three-year P/E window", facts0, engine0, [(WIN, "d > minus_years(as_of, 3)]")], None),
    ("no net buyback in BASE", facts0, sub(engine0, [("BUYBACK           = _cagr(SHARES_HIST[max(SHARES_HIST)], SHARES_HIST[min(SHARES_HIST)], max(SHARES_HIST) - min(SHARES_HIST))", "BUYBACK           = 0.0")]), [], None),
    ("net sales and revenues, financial services included, in place of equipment net sales", facts0, sub(engine0, [('float(LATEST["sales_pct"])', 'float(LATEST["rev_pct"])')]), [], None),
    ("every data signal at BEAR", facts0, sub(engine0, sig("-9999.0")), [], None),
    ("every data signal at XBULL", facts0, sub(engine0, sig("9999.0")), [], None),
]
if __name__ == "__main__":
    if len(sys.argv) > 2:
        a_, n_ = map(int, sys.argv[2].split("/"))
        V = V[:1] + V[1:][a_ - 1::n_]
    with Pool(min(4, os.cpu_count() or 1)) as pool:
        R = dict(pool.map(run, V, chunksize=1))
    base = R["main"]
    print("main:", dict(Counter(x[0] for x in base.values())), dict(Counter(x[1] for x in base.values())))
    for name, *_ in V[1:]:
        r = R[name]
        ch = [d for d in dates if r[d][0] != base[d][0]]
        print(f"{name}: {len(ch)} classes {dict(Counter(f'{base[d][0]}->{r[d][0]}' for d in ch))} {ch[0] + '..' + ch[-1] if ch else ''}; "
              f"{sum(r[d][1] != base[d][1] for d in dates)} tiers")
