#!/usr/bin/env python3
"""How far each DE 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read. The helpers are the earlier sens_de files' own, taken from their source.

    python3 retro/generators/de/sens_de_2022.py SCRATCH [PART/PARTS]      # PART/PARTS, e.g. 1/3: every third variant from the first on
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "sens_de.py"), encoding="utf-8").read()
_s10 = open(os.path.join(HERE, "sens_de_2010.py"), encoding="utf-8").read()
_s18 = open(os.path.join(HERE, "sens_de_2018.py"), encoding="utf-8").read()
_h = _src[_src.index("import contextlib"):_src.index("def turf(f):")]
for a, b in (('"2008-01-01", "2009-12-31"', '"2022-01-03", "2026-12-18"'), ("len(dates) == 105", "len(dates) == 259")):
    assert _h.count(a) == 1, a
    _h = _h.replace(a, b)
exec(compile(_h, os.path.join(HERE, "sens_de.py"), "exec"))
exec(compile(_s10[_s10.index("def company(f, y, printed):"):_s10.index("def gaap(f, y):")], "sens_de_2010.py", "exec"))
exec(compile(_s18[_s18.index("def ni(f, doc, v):"):_s18.index("def tax_in(f):")] + _s18[_s18.index("def ends(f, i):"):_s18.index("def loss_shares(f):")], "sens_de_2018.py", "exec"))


def shift(f, doc, by):
    ni(f, doc, next(g["ni_m"] for g in f["guides"] if g["doc"] == doc) + by)


def without_items(f):
    """2022 to 2026 without the listed special items, taken as net income (derived: the company prints no such figure, and some are before tax)."""
    t = f["history_vintages"][-1]["one_off_test"]
    sh = f["history_vintages"][-1]["diluted_shares_m"]
    for y in ("2022", "2023", "2024", "2025", "2026"):
        set_eps(f, y, round((t[y]["income_m"] - t[y]["item_m"]) / sh[y], 2))


def refund(f):
    set_eps(f, "2026", round((4860 - 383) / 270.8, 2))


# the divisions' sales outlooks, currency out, weighted by the last full year's sales (derived; the main case adds nothing up): midpoint, currency for each
W = {p["fy"]: [x[1] for x in p["fy_actual"]["groups"][:3]] for p in facts0["prints"] if "fy_actual" in p and p["fy"] >= 2021}
O = {"Q1 FY22": ((27.5, -2), (15, -2), (12.5, -2)), "Q2 FY22": ((27.5, -1), (15, -3), (12.5, -2)), "Q3 FY22": ((27.5, -2), (12.5, -3), (10, -3)), "Q4 FY22": ((17.5, -1), (2.5, -2), (10, -1)),
     "Q1 FY23": ((20, 0), (2.5, 0), (12.5, 0)), "Q2 FY23": ((20, 0), (5, -1), (15, 0)), "Q3 FY23": ((20, 0), (5, -1), (17.5, 0)), "Q4 FY23": ((-17.5, 0), (-12.5, 0), (-10, 0)),
     "Q1 FY24": ((-20, 0), (-12.5, 0), (-7.5, 0)), "Q2 FY24": ((-22.5, 0), (-22.5, 0), (-7.5, 0)), "Q3 FY24": ((-22.5, 0), (-22.5, 0), (-12.5, 0)), "Q4 FY24": ((-15, -0.5), (-10, 0.5), (-12.5, 0)),
     "Q1 FY25": ((-17.5, -2.5), (-10, -1.5), (-12.5, -1.5)), "Q2 FY25": ((-17.5, -1.5), (-12.5, 0), (-12.5, 0)), "Q3 FY25": ((-17.5, -1), (-10, 0.5), (-12.5, 0)), "Q4 FY25": ((-7.5, 1.5), (10, 1), (10, 1)),
     "Q1 FY26": ((-7.5, 3), (15, 2), (15, 2)), "Q2 FY26": ((-7.5, 3), (15, 1), (20, 2)), "Q3 FY26": ((-10, 2.5), (15, 0.5), (20, 1.5)), "Q4 FY26": ((10, -1.5), (0, -1), (5, -1)), "Q4 FY21": ((22.5, 0), (17.5, -1), (12.5, 0))}
DIV = {}
for q, o in O.items():
    w = W[2000 + int(q[-2:]) - (q[1] != "4")]
    DIV[q] = round(sum(a * (m - c) for a, (m, c) in zip(w, o)) / sum(w), 1)
ps = [p["quarter"] for p in facts0["prints"]]
eq = {p["quarter"]: p["eps_q"] for p in facts0["prints"]}
TTM = {ps[i]: round(sum(eq[x] for x in ps[i - 3:i + 1]), 3) for i in range(3, len(ps))}
sig = lambda v: [(f'float(LATEST["{k}"])', v) for k in ("ag_pct", "cf_pct", "sales_pct", "eop_margin_bp", "pt_margin_bp")]
WIN = "d > minus_years(as_of, 10)]"
LQ = '        fwd = [latest["sales_pct"]] * 2\n'
NRQ = 'for a, b in ((\'float(LATEST["ag_pct"])\', "None"),'
NOTFARM = 'for a, b in ((\'(MARGIN_SIGNAL_NAME, "bp YoY"\', \'(MARGIN_SIGNAL_NAME, "bp YoY"\'),'
FY = 'fy = lambda d: min(int(d[:4]) + (d[5:7] >= "11"), cur_fy)'
FYS = ('fy = lambda d: min(int(d[:4]) + (d > {"2013": "2013-10-27", "2014": "2014-11-02", "2015": "2015-11-01", "2016": "2016-10-30", "2017": "2017-10-29", "2018": "2018-10-28", "2019": "2019-11-03", '
       '"2020": "2020-11-01", "2021": "2021-10-31", "2022": "2022-10-30", "2023": "2023-10-29", "2024": "2024-10-27", "2025": "2025-11-02", "2026": "2026-11-01"}.get(d[:4], d[:4] + "-10-31")), cur_fy)')
FW = facts_with
V = [
    ("main", facts0, engine0, [], None),
    ("the net income outlook display only, the last full year's EPS standing", facts0, engine0, [("NI_GUIDE_AS_EPS = True ", "NI_GUIDE_AS_EPS = False ")], None),
    ("the last four quarters' EPS as current-year EPS", facts0, engine0, [('        eps_now = n_["eps"]\n', f"        eps_now = {TTM!r}[latest['quarter']]\n")], None),
    ("the outlook over the last full year's diluted shares", FW(shares), engine0, [], None),
    ("net income ranges at the low end", FW(lambda f: ends(f, 0)), engine0, [], None),
    ("net income ranges at the high end", FW(lambda f: ends(f, 1)), engine0, [], None),
    ("the Q2 FY2022 outlook without the $220M gain (derived)", FW(lambda f: shift(f, "Q2 FY22 release", -220)), engine0, [], None),
    ("the FY2027 outlook without the pension charge, $325M (derived)", FW(lambda f: shift(f, "Q4 FY26 release", 325)), engine0, [], None),
    ("2018 and 2019 at GAAP ($7.24, $10.15)", FW(lambda f: (company(f, "2018", 7.24), company(f, "2019", 10.15))), engine0, [], None),
    ("2022 to 2026 without the listed special items (derived)", FW(without_items), engine0, [], None),
    ("2026 without the tariff recoveries (derived)", FW(refund), engine0, [], None),
    ("BASE on the divisions' outlooks added up (derived)", facts0, engine0, [(LQ, f"        fwd = [{DIV!r}[latest['quarter']]] * 2\n")], None),
    ("the P/E window by the company's fiscal year-ends of 2013 to 2026", facts0, engine0, [(FY, FYS)], None),
    ("a five-year P/E window", facts0, engine0, [(WIN, "d > minus_years(as_of, 5)]")], None),
    ("a three-year P/E window", facts0, engine0, [(WIN, "d > minus_years(as_of, 3)]")], None),
    ("no net buyback in BASE", facts0, sub(engine0, [("BUYBACK           = _cagr(SHARES_HIST[max(SHARES_HIST)], SHARES_HIST[min(SHARES_HIST)], max(SHARES_HIST) - min(SHARES_HIST))", "BUYBACK           = 0.0")]), [], None),
    ("the farm signal on the two segments added up", facts0, engine0, [(NRQ, "for a, b in (('float(LATEST[\"ag_pct\"])', repr(round((sum(x[1] for x in p['ag_split']) / sum(x[2] for x in p['ag_split']) - 1) * 100, 1))),")], None),
    ("the farm signal at BEAR", facts0, engine0, [(NRQ, "for a, b in (('float(LATEST[\"ag_pct\"])', '-9999.0'),")], None),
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
