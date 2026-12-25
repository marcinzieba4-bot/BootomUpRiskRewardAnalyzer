#!/usr/bin/env python3
"""How far each AMAT 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read. The helpers are sens_amat.py's own, taken from its source.

    python3 retro/generators/amat/sens_amat_2010.py SCRATCH [PART/PARTS]      # e.g. 1/3: every third variant, for parallel runs
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "sens_amat.py"), encoding="utf-8").read()
_part = lambda a, b: _src[_src.index(a):_src.index(b)]
exec(compile(_part("import contextlib", "def fy09_in(f)").replace('"2008-01-01", "2009-12-31"', '"2010-01-04", "2013-12-31"').replace("== 105", "== 209"), "sens_amat.py (helpers)", "exec"))


def bring_back(eps):
    """These excluded years at these figures, in every vintage and Q4 release that reports them."""
    def fn(f):
        for h in f["history_vintages"]:
            for y, e in eps.items():
                if y in h["eps_excluded"]:
                    del h["eps_excluded"][y]
                    h["eps_normalized"][y] = e
        for p in f["prints"]:
            a = p.get("fy_actual")
            if a and str(a["fy"]) in eps and a["eps_normalized"] is None:
                a["eps_normalized"] = eps[str(a["fy"])]
                del a["excluded_note"]
    return fn


def company(f):
    """The company's non-GAAP figures of FY2006-FY2013 (stock pay out to FY2009, amortization out throughout); FY2009 stays out."""
    each_eps(f, {"2006": 1.15, "2007": 1.33, "2008": 0.87, "2010": 0.88, "2011": 1.30})
    bring_back({"2012": 0.75, "2013": 0.59})(f)


def no_outlook(f, sources=None):
    f["guides"] = [g for g in f["guides"] if not ("yoy_pct" in g and g["quarter"].startswith("Q") and g["published"] >= "2010-01-01" and (sources is None or g["source"] in sources))]


# the last four quarters' EPS under U.S. GAAP by the latest print, while positive
_q = {p["quarter"]: p["eps_q"] for p in facts0["prints"]}
_k = list(_q)
TTM = {_k[i]: round(sum(_q[x] for x in _k[i - 3:i + 1]), 2) for i in range(3, len(_k))}
TTM = {k: v for k, v in TTM.items() if v > 0 and int(k[-2:]) >= 10}
NOW = "    eps_now = eps_hist[last_fy]\n"
YR = lambda v: [(NOW, f"    eps_now = {v} if '2012-05-18' <= as_of < '2012-11-16' else eps_hist[last_fy]\n")]
CAP = lambda c: sub(engine0, [("FWD_MID           = sum(FWD_GUIDE) / 2 / 100", f"FWD_MID           = min({c}, sum(FWD_GUIDE) / 2 / 100)")])
FLAT = [("_CAGR_ALL if _CAGR_ALL is not None else -math.inf,", "-math.inf,"), ("max(_RUNS) if _RUNS else -math.inf,", "-math.inf,")]
WIN = lambda n: [("d > minus_years(as_of, 10) and", f"d > minus_years(as_of, {n}) and")]
sig = lambda v: [(f'float(LATEST["{k}"]), {b}', f"{v if b == 'True' else -v}, {b}") for k, b in (("sales_pct", "True"), ("gross_margin_bp", "True"), ("opex_gap_pp", "False"))] + [
    ('None if LATEST["inventory_gap_pp"] is None else float(LATEST["inventory_gap_pp"]), False', f"{-v}, False"), ('else float(LATEST["op_margin_bp"]), True', f"else {v}, True")]
V = [
    ("U.S. GAAP throughout: FY2003's loss takes the years before it, the history from FY2004", facts_with(lambda f: (each_eps(f, {"2004": 0.78}), start(f, 2004))), engine0, [], None),
    ("U.S. GAAP throughout: FY2003's loss a gap, the years before it kept", facts_with(lambda f: (each_eps(f, {"2002": 0.16, "2004": 0.78}), [(h["eps_normalized"].pop("2003", None), h.update(eps_excluded={**h["eps_excluded"], "2003": "a loss under U.S. GAAP"})) for h in f["history_vintages"] if "2003" in h["eps_normalized"]])), engine0, [], None),
    ("FY2012 and FY2013 at the reported $0.09 and $0.21", facts_with(bring_back({"2012": 0.09, "2013": 0.21})), engine0, [], None),
    ("FY2013 alone at the reported $0.21 (the near case)", facts_with(bring_back({"2013": 0.21})), engine0, [], None),
    ("FY2012 and FY2013 at $0.54 and $0.45, without their listed one-off items", facts_with(bring_back({"2012": 0.54, "2013": 0.45})), engine0, [], None),
    ("FY2012 and FY2013 at the company's non-GAAP $0.75 and $0.59", facts_with(bring_back({"2012": 0.75, "2013": 0.59})), engine0, [], None),
    ("the company's non-GAAP figures for FY2006-FY2013", facts_with(company), engine0, [], None),
    ("the last four quarters' EPS as current-year EPS while positive", facts0, engine0, [(NOW, f"    eps_now = {TTM!r}.get(latest['quarter'], eps_hist[last_fy])\n")], None),
    ("fiscal 2012 at $0.72, the high end less the $0.23 of charges, from May to November 2012", facts0, engine0, YR(0.72), None),
    ("the history and the window from FY2004", facts_with(lambda f: start(f, 2004)), engine0, [], None),
    ("the history and the window from FY2005", facts_with(lambda f: start(f, 2005)), engine0, [], None),
    ("a five-year P/E window", facts0, engine0, WIN(5), None),
    ("a three-year P/E window", facts0, engine0, WIN(3), None),
    ("a two-year P/E window", facts0, engine0, WIN(2), None),
    ("the releases' outlooks left out: the latest quarter's growth throughout", facts_with(no_outlook), engine0, [], None),
    ("'approximately flat' read as words", facts_with(lambda f: no_outlook(f, ("AT66",))), engine0, [], None),
    ("BASE's revenue growth at most +50%", facts0, CAP(0.5), [], None),
    ("BASE's revenue growth at most +20%", facts0, CAP(0.2), [], None),
    ("BASE's revenue growth at most +20%, BULL and XBULL at BASE's rate", facts0, sub(CAP(0.2), FLAT), [], None),
    ("BULL and XBULL growth at BASE's rate", facts0, sub(engine0, FLAT), [], None),
    ("no net buyback in BASE", facts0, sub(engine0, [("BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0", "BUYBACK           = 0.0")]), [], None),
    ("every data signal at BEAR", facts0, sub(engine0, sig(-9999.0)), [], None),
    ("every data signal at XBULL", facts0, sub(engine0, sig(9999.0)), [], None),
]
if __name__ == "__main__":
    i, n = map(int, sys.argv[2].split("/")) if len(sys.argv) > 2 else (1, 1)
    V = [("main", facts0, engine0, [], None)] + V[i - 1::n]
    if i == 1:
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
