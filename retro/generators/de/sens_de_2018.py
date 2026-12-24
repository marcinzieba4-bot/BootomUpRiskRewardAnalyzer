#!/usr/bin/env python3
"""How far each DE 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read. The helpers are sens_de.py's and sens_de_2010.py's own, taken from their source.

    python3 retro/generators/de/sens_de_2018.py SCRATCH [PART/PARTS]      # PART/PARTS, e.g. 1/3: every third variant from the first on
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "sens_de.py"), encoding="utf-8").read()
_s10 = open(os.path.join(HERE, "sens_de_2010.py"), encoding="utf-8").read()
_h = _src[_src.index("import contextlib"):_src.index("def turf(f):")]
for a, b in (('"2008-01-01", "2009-12-31"', '"2018-01-01", "2021-12-31"'), ("len(dates) == 105", "len(dates) == 209")):
    assert _h.count(a) == 1, a
    _h = _h.replace(a, b)
exec(compile(_h, os.path.join(HERE, "sens_de.py"), "exec"))
exec(compile(_s10[_s10.index("def company(f, y, printed):"):_s10.index("def healthcare(f):")], "sens_de_2010.py", "exec"))


def ni(f, doc, v):
    """The net income outlook of one release at another figure, in $M."""
    for g in f["guides"]:
        if g["doc"] == doc:
            g.pop("ni_range", None), g.pop("ni_gaap_m", None)
            g["ni_m"], g["eps"] = v, round(v / g["shares_m"], 3)


def tax_in(f):
    """The FY2018 outlooks with the tax-law charges in, and 2018 and 2019 at GAAP."""
    for doc, v in (("Q1 FY18 release", 2100), ("Q2 FY18 release", 2300), ("Q3 FY18 release", 2360)):
        ni(f, doc, v)
    company(f, "2018", 7.24), company(f, "2019", 10.15)


def ends(f, i):
    for g in f["guides"]:
        if "ni_range" in g:
            ni(f, g["doc"], g["ni_range"][i])
        if "q_sales_range" in g:
            v = g.pop("q_sales_range")[i]
            g.update(q_sales_pct=v, q_sales_lc=v - (g["q_currency_pp"] or 0))


def shares(f):
    s = {v["fy_label"]: v["diluted_shares_m"][max(v["diluted_shares_m"])] for v in f["history_vintages"]}
    for g in f["guides"]:
        if g.get("ni_m") and g["fy"] >= 2018:
            g["shares_m"] = s[f"FY{(g['fy'] - 1) % 100:02d}"]
            g["eps"] = round(g["ni_m"] / g["shares_m"], 3)


def loss_shares(f):
    """The Q1 FY2018 outlook over 328.2M shares, the count behind the release's adjusted $1.31 a share ($430.0M), not the loss quarter's basic one."""
    for g in f["guides"]:
        if g["doc"] == "Q1 FY18 release":
            g["shares_m"], g["eps"] = 328.2, round(g["ni_m"] / 328.2, 3)


def nocur(f):
    for g in f["guides"]:
        if not g.get("withdrawn"):
            g.update(q_currency_pp=None, q_sales_lc=g["q_sales_pct"], fy_currency_pp=None)


def wirtgen(f):
    """The next quarter's growth without the points the releases say Wirtgen adds."""
    for g in f["guides"]:
        w = {"Q4 FY17 release": 6, "Q1 FY18 release": 16, "Q2 FY18 release": 18, "Q3 FY18 release": 12}.get(g["doc"])
        if w:
            g["q_sales_pct"] -= w
            g["q_sales_lc"] -= w
            if "q_sales_range" in g:
                g["q_sales_range"] = [x - w for x in g["q_sales_range"]]


def drop(f, key, pred):
    f[key] = [x for x in f[key] if not pred(x)]


# the divisions' sales outlooks from the Q4 FY2019 release on, currency out, weighted by the last full year's sales (derived; the main case adds nothing up)
A20, C20, P21, S21, C21, P22, S22, C22 = 23666, 11220, 12962, 9363, 8947, 16509, 11860, 11368
wt = lambda *x: round(sum(w * g for w, g in x) / sum(w for w, _ in x), 1)
usd = lambda lo, hi, base, cur: ((lo + hi) / 2 / base - 1) * 100 - cur
DIV = {"Q4 FY19": wt((A20, -7.5 + 1), (C20, -12.5 + 1)), "Q1 FY20": wt((A20, -7.5 + 1), (C20, -12.5 + 1)), "Q2 FY20": wt((A20, -12.5 + 2), (C20, -35 + 2)), "Q3 FY20": wt((A20, -10 + 2), (C20, -25 + 1)),
       "Q4 FY20": wt((22325, 12.5 - 1), (C21, 7.5 - 1)), "Q1 FY21": wt((P21, usd(15500, 16500, P21, 1)), (S21, usd(10500, 11500, S21, 3)), (C21, usd(10500, 11000, C21, 2))),
       "Q2 FY21": wt((P21, 27.5 - 2), (S21, 22.5 - 3), (C21, 27.5 - 2)), "Q3 FY21": wt((P21, 27.5 - 2), (S21, 25 - 3), (C21, 30 - 2)), "Q4 FY21": wt((P22, 22.5), (S22, 17.5 + 1), (C22, 12.5))}
ps = [p["quarter"] for p in facts0["prints"]]
eq = {p["quarter"]: p["eps_q"] for p in facts0["prints"]}
eq.update({"Q1 FY18": 1.31, "Q2 FY18": 3.14, "Q3 FY18": 2.59, "Q4 FY18": 2.30, "Q3 FY19": 2.71, "Q4 FY19": 2.14})      # the releases' figures without the tax-law adjustments
TTM = {ps[i]: round(sum(eq[x] for x in ps[i - 3:i + 1]), 3) for i in range(3, len(ps))}
sig = lambda v: [(f'float(LATEST["{k}"])', v) for k in ("ag_pct", "cf_pct", "sales_pct", "eop_margin_bp", "pt_margin_bp")]
WIN = "d > minus_years(as_of, 10)]"
LQ = '        fwd = [latest["sales_pct"]] * 2\n'
QF = '    if g_["q_sales_pct"] is not None:\n'
NRQ = 'for a, b in ((\'float(LATEST["ag_pct"])\', "None"),'
NOTFARM = 'for a, b in ((\'(MARGIN_SIGNAL_NAME, "bp YoY"\', \'(MARGIN_SIGNAL_NAME, "bp YoY"\'),'      # the farm signal is already at the bound: nothing to replace
FY = 'fy = lambda d: min(int(d[:4]) + (d[5:7] >= "11"), cur_fy)'
FYS = ('fy = lambda d: min(int(d[:4]) + (d > {"2013": "2013-10-27", "2014": "2014-11-02", "2015": "2015-11-01", "2016": "2016-10-30", "2017": "2017-10-29", "2018": "2018-10-28", "2019": "2019-11-03", '
       '"2020": "2020-11-01"}.get(d[:4], d[:4] + "-10-31")), cur_fy)')
FW = facts_with
V = [
    ("main", facts0, engine0, [], None),
    ("the net income outlook display only, the last full year's EPS standing", facts0, engine0, [("NI_GUIDE_AS_EPS = True ", "NI_GUIDE_AS_EPS = False ")], None),
    ("the last four quarters' EPS (without tax-law adjustments) as current-year EPS", facts0, engine0, [('        eps_now = n_["eps"]\n', f"        eps_now = {TTM!r}[latest['quarter']]\n")], None),
    ("the outlook over the last full year's diluted shares", FW(shares), engine0, [], None),
    ("the Q1 FY2018 outlook over 328.2M shares, not the loss quarter's 322.8M", FW(loss_shares), engine0, [], None),
    ("the FY2018 outlooks with the tax-law charges in, 2018 and 2019 at GAAP", FW(tax_in), engine0, [], None),
    ("2009 at GAAP ($2.06)", FW(lambda f: gaap(f, "2009")), engine0, [], None),
    ("FY2020 without impairments and separation costs ($10.14, derived)", FW(lambda f: set_eps(f, "2020", 10.14)), engine0, [], None),
    ("the withdrawal of March 2020 ignored, the February outlook standing", FW(lambda f: drop(f, "guides", lambda g: g.get("withdrawn"))), engine0, [], None),
    ("net income ranges and sales ranges at the low end", FW(lambda f: ends(f, 0)), engine0, [], None),
    ("net income ranges and sales ranges at the high end", FW(lambda f: ends(f, 1)), engine0, [], None),
    ("BASE on the divisions' outlooks added up (derived), from November 2019", facts0, engine0, [(LQ, f"        fwd = [{DIV!r}[latest['quarter']]] * 2\n")], None),
    ("BASE on the latest quarter's growth throughout", facts0, engine0, [(QF, "    if False:\n"), ("    elif fy_g is not None:   ", "    elif False:   ")], None),
    ("BASE on the full-year outlook from January 2018 to October 2019", facts0, engine0, [(QF, "    if False:\n")], None),
    ("BASE on the outlook as reported, currency in", FW(nocur), engine0, [], None),
    ("BASE without Wirtgen's points, 2018", FW(wirtgen), engine0, [], None),
    ("the P/E window by the company's fiscal year-ends of 2013 to 2020", facts0, engine0, [(FY, FYS)], None),
    ("a five-year P/E window", facts0, engine0, [(WIN, "d > minus_years(as_of, 5)]")], None),
    ("a three-year P/E window", facts0, engine0, [(WIN, "d > minus_years(as_of, 3)]")], None),
    ("no net buyback in BASE", facts0, sub(engine0, [("BUYBACK           = _cagr(SHARES_HIST[max(SHARES_HIST)], SHARES_HIST[min(SHARES_HIST)], max(SHARES_HIST) - min(SHARES_HIST))", "BUYBACK           = 0.0")]), [], None),
    ("the farm signal on the two new segments added up, 2021", facts0, engine0, [(NRQ, "for a, b in (('float(LATEST[\"ag_pct\"])', repr(round((sum(x[1] for x in p['ag_split']) / sum(x[2] for x in p['ag_split']) - 1) * 100, 1))),")], None),
    ("the farm signal at BEAR, 2021", facts0, engine0, [(NRQ, "for a, b in (('float(LATEST[\"ag_pct\"])', '-9999.0'),")], None),
    ("net sales and revenues, financial services included, in place of equipment net sales", facts0, sub(engine0, [('float(LATEST["sales_pct"])', 'float(LATEST["rev_pct"])')]), [], None),
    ("every data signal at BEAR", facts0, sub(engine0, sig("-9999.0")), [(NRQ, NOTFARM)], None),
    ("every data signal at XBULL", facts0, sub(engine0, sig("9999.0")), [(NRQ, NOTFARM)], None),
]
if __name__ == "__main__":
    if len(sys.argv) > 2:
        a_, n_ = map(int, sys.argv[2].split("/"))
        V = V[:1] + V[1:][a_ - 1::n_]
    print("divisions added up:", DIV)
    with Pool(min(4, os.cpu_count() or 1)) as pool:
        R = dict(pool.map(run, V, chunksize=1))
    base = R["main"]
    print("main:", dict(Counter(x[0] for x in base.values())), dict(Counter(x[1] for x in base.values())))
    for name, *_ in V[1:]:
        r = R[name]
        ch = [d for d in dates if r[d][0] != base[d][0]]
        print(f"{name}: {len(ch)} classes {dict(Counter(f'{base[d][0]}->{r[d][0]}' for d in ch))} {ch[0] + '..' + ch[-1] if ch else ''}; "
              f"{sum(r[d][1] != base[d][1] for d in dates)} tiers", flush=True)
