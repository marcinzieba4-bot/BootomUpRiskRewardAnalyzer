#!/usr/bin/env python3
"""How far each DE 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read. The helpers are sens_de.py's own, taken from its source.

    python3 retro/generators/de/sens_de_2010.py SCRATCH
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "sens_de.py"), encoding="utf-8").read()
_h = _src[_src.index("import contextlib"):_src.index("def turf(f):")]
for a, b in (('"2008-01-01", "2009-12-31"', '"2010-01-01", "2013-12-31"'), ("len(dates) == 105", "len(dates) == 209")):
    assert _h.count(a) == 1, a
    _h = _h.replace(a, b)
exec(compile(_h, os.path.join(HERE, "sens_de.py"), "exec"))


def company(f, y, printed):
    """Year y's figure without one-offs replaced by 'printed', on the printed basis, in every vintage that holds the year."""
    for d in [v["eps_detail"] for v in f["history_vintages"]]:
        if y in d and d[y]["basis"] != "GAAP":
            d[y]["printed"] = printed
    for v in f["history_vintages"]:
        v["eps_normalized"] = {k: round(d["printed"] / d["divided_by"], 4) for k, d in v["eps_detail"].items()}
    for p in f["prints"]:
        if p.get("fy_actual", {}).get("eps_source") and str(p["fy"]) == y:
            p["fy_actual"]["eps_normalized"] = printed


def gaap(f, y):
    company(f, y, {"2006": 6.16, "2009": 2.06}[y])


def ni(f, doc, v):
    for g in f["guides"]:
        if g["doc"] == doc:
            g["ni_m"], g["eps"] = v, round(v / g["shares_m"], 3)


def healthcare(f):
    """From the 8-K of 2010-03-25 the FY2010 outlook less the tax charge of about $150M the company says it leaves out."""
    g = copy.deepcopy(next(g for g in f["guides"] if g["doc"] == "Q1 FY10 release"))
    g.update(published="2010-03-26", ni_m=1150, eps=round(1150 / g["shares_m"], 3))
    f["guides"].insert(1 + next(i for i, x in enumerate(f["guides"]) if x["doc"] == "Q1 FY10 release"), g)


def end(f, i):
    for g in f["guides"]:
        if "q_sales_range" in g:
            v = g.pop("q_sales_range")[i]
            g.update(q_sales_pct=v, q_sales_lc=v - (g["q_currency_pp"] or 0))


def nocur(f, only_slides=False):
    for g in f["guides"]:
        if not only_slides or "currency_quote" in g:
            g.update(q_currency_pp=None, q_sales_lc=g["q_sales_pct"])


def shares(f):
    s = {v["fy_label"]: v["diluted_shares_m"][max(v["diluted_shares_m"])] for v in f["history_vintages"]}
    for g in f["guides"]:
        if g["ni_m"] and g["fy"] >= 2010:
            g["shares_m"] = s[f"FY{(g['fy'] - 1) % 100:02d}"]
            g["eps"] = round(g["ni_m"] / g["shares_m"], 3)


def drop(f, last):
    start(f, last + 1)


ps = [p["quarter"] for p in facts0["prints"]]
eq = {p["quarter"]: p["eps_q"] for p in facts0["prints"]}
TTM = {ps[i]: round(sum(eq[x] for x in ps[i - 3:i + 1]), 3) for i in range(3, len(ps))}
sig = lambda v: [(f'float(LATEST["{k}"])', v) for k in ("ag_pct", "cf_pct", "sales_pct", "eop_margin_bp", "pt_margin_bp")]
WIN = "d > minus_years(as_of, 10)]"
FWD = '    fwd = [x - (g_["q_currency_pp"] or 0) for x in g_.get("q_sales_range", [g_["q_sales_pct"]] * 2)]\n'
LATE = [('assert g_["published"] == latest["published"] and g_["next_q"]', 'assert g_["next_q"]')]
FW = facts_with
V = [
    ("main", facts0, engine0, [], None),
    ("the net income outlook display only, the last full year's EPS standing", facts0, engine0, [("NI_GUIDE_AS_EPS = True ", "NI_GUIDE_AS_EPS = False ")], None),
    ("the last four quarters' EPS as current-year EPS", facts0, engine0, [('        eps_now = n_["eps"]\n', f"        eps_now = {TTM!r}[latest['quarter']]\n")], None),
    ("the outlook over the last full year's diluted shares", FW(shares), engine0, [], None),
    ("FY2010 at nine months plus the fourth-quarter outlook ($1,783M) from August 2010", FW(lambda f: ni(f, "Q3 FY10 release", 1783)), engine0, [], None),
    ("the FY2010 outlook less the $150M tax charge from 2010-03-26", FW(healthcare), engine0, LATE, None),
    ("the May 2010 outlook without the $130M tax charge it includes ($1,730M)", FW(lambda f: ni(f, "Q2 FY10 release", 1730)), engine0, [], None),
    ("2006 and 2009 at GAAP ($3.08, $2.06)", FW(lambda f: (gaap(f, "2006"), gaap(f, "2009"))), engine0, [], None),
    ("2009 alone at GAAP", FW(lambda f: gaap(f, "2009")), engine0, [], None),
    ("2009 at $2.91, the Welland closing out too", FW(lambda f: company(f, "2009", 2.91)), engine0, [], None),
    ("FY2010 without the tax charge ($4.65, derived)", FW(lambda f: set_eps(f, "2010", 4.65)), engine0, [], None),
    ("2001 excluded: the history and the window from fiscal 2002", FW(lambda f: drop(f, 2001)), engine0, [(WIN, "d > max(minus_years(as_of, 10), '2001-10-31')]")], None),
    ("2001 and 2002 excluded: the history and the window from fiscal 2003", FW(lambda f: drop(f, 2002)), engine0, [(WIN, "d > max(minus_years(as_of, 10), '2002-10-31')]")], None),
    ("BASE on the outlook as reported, currency in", FW(nocur), engine0, [], None),
    ("BASE without the currency effect that only the slides state", FW(lambda f: nocur(f, True)), engine0, [], None),
    ("BASE at the low end of each range", FW(lambda f: end(f, 0)), engine0, [], None),
    ("BASE at the high end of each range", FW(lambda f: end(f, 1)), engine0, [], None),
    ("BASE on the full-year sales outlook without currency", facts0, engine0, [(FWD, '    fwd = [g_["fy_sales_pct"] - (g_["fy_currency_pp"] or 0)] * 2\n')], None),
    ("BASE on the latest quarter's equipment sales growth, no outlook", facts0, engine0, [(FWD, '    fwd = [latest["sales_pct"]] * 2\n')], None),
    ("a five-year P/E window", facts0, engine0, [(WIN, "d > minus_years(as_of, 5)]")], None),
    ("a three-year P/E window", facts0, engine0, [(WIN, "d > minus_years(as_of, 3)]")], None),
    ("no net buyback in BASE", facts0, sub(engine0, [("BUYBACK           = _cagr(SHARES_HIST[max(SHARES_HIST)], SHARES_HIST[min(SHARES_HIST)], max(SHARES_HIST) - min(SHARES_HIST))", "BUYBACK           = 0.0")]), [], None),
    ("net sales and revenues, credit included, in place of equipment net sales", facts0, sub(engine0, [('float(LATEST["sales_pct"])', 'float(LATEST["rev_pct"])')]), [], None),
    ("every data signal at BEAR", facts0, sub(engine0, sig("-9999.0")), [], None),
    ("every data signal at XBULL", facts0, sub(engine0, sig("9999.0")), [], None),
]
if __name__ == "__main__":
    print("last four quarters' EPS:", TTM)
    with Pool(min(4, os.cpu_count() or 1)) as pool:
        R = dict(pool.map(run, V, chunksize=1))
    base = R["main"]
    print("main:", dict(Counter(x[0] for x in base.values())), dict(Counter(x[1] for x in base.values())))
    for name, *_ in V[1:]:
        r = R[name]
        ch = [d for d in dates if r[d][0] != base[d][0]]
        print(f"{name}: {len(ch)} classes {dict(Counter(f'{base[d][0]}->{r[d][0]}' for d in ch))} {ch[0] + '..' + ch[-1] if ch else ''}; "
              f"{sum(r[d][1] != base[d][1] for d in dates)} tiers")
