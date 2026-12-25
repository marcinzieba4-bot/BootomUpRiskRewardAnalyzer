#!/usr/bin/env python3
"""How far each AMAT 2014-2017 judgement call moves the classes: rebuild the 208 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read. The helpers are sens_amat.py's and sens_amat_2010.py's own.

    python3 retro/generators/amat/sens_amat_2014.py SCRATCH [PART/PARTS]      # e.g. 1/3: every third variant, for parallel runs
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_part = lambda f, a, b: (lambda s: s[s.index(a):s.index(b)])(open(os.path.join(HERE, f), encoding="utf-8").read())
exec(compile(_part("sens_amat.py", "import contextlib", "def fy09_in(f)").replace('"2008-01-01", "2009-12-31"', '"2014-01-06", "2017-12-31"').replace("== 105", "== 208"), "sens_amat.py (helpers)", "exec"))
exec(compile(_part("sens_amat_2010.py", "def bring_back(eps)", "def company(f)"), "sens_amat_2010.py (bring_back)", "exec"))
exec(compile(_part("sens_amat_2010.py", "def no_outlook(f", "# the last four quarters"), "sens_amat_2010.py (no_outlook)", "exec"))
exec(compile(_part("sens_amat_2010.py", "CAP = lambda c", "V = [\n"), "sens_amat_2010.py (edits)", "exec"))
CO = {"2006": 1.15, "2007": 1.33, "2008": 0.87, "2010": 0.88, "2011": 1.30, "2014": 1.07, "2015": 1.19, "2016": 1.75, "2017": 3.25}


def company(f):
    """The company's non-GAAP figures of FY2006-FY2017 (stock pay out to FY2009, amortization out throughout); FY2009 stays out."""
    each_eps(f, CO)
    bring_back({"2012": 0.75, "2013": 0.59})(f)


NOW = "    eps_now = eps_hist[last_fy]\n"
_q = {p["quarter"]: p["eps_q"] for p in facts0["prints"]}
_k = list(_q)
TTM = {_k[i]: round(sum(_q[x] for x in _k[i - 3:i + 1]), 2) for i in range(3, len(_k)) if int(_k[i][-2:]) >= 13}
TTM13 = {k: v for k, v in TTM.items() if k in ("Q4 FY13", "Q1 FY14", "Q2 FY14", "Q3 FY14")}
HIST = '    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}   # reported history only: the rules use this\n'
LONG = [(HIST, '    eps_hist = {**({2007: 1.2} if max(int(k) for k in h["eps_normalized"]) == 2017 else {}), **{int(k): v for k, v in h["eps_normalized"].items()}}\n')]
V = [
    ("FY2012 and FY2013 at the reported $0.09 and $0.21", facts_with(bring_back({"2012": 0.09, "2013": 0.21})), engine0, [], None),
    ("FY2012 and FY2013 at $0.54 and $0.45, without their listed one-off items", facts_with(bring_back({"2012": 0.54, "2013": 0.45})), engine0, [], None),
    ("FY2012 and FY2013 at the company's non-GAAP $0.75 and $0.59", facts_with(bring_back({"2012": 0.75, "2013": 0.59})), engine0, [], None),
    ("FY2013 alone at the reported $0.21 (the near case)", facts_with(bring_back({"2013": 0.21})), engine0, [], None),
    ("the company's non-GAAP figures for FY2006-FY2017", facts_with(company), engine0, [], None),
    ("FY2014-FY2017 at $0.94, $1.05, $1.59 and $3.09, without their listed one-off items", facts_with(lambda f: each_eps(f, {"2014": 0.94, "2015": 1.05, "2016": 1.59, "2017": 3.09})), engine0, [], None),
    ("FY2014 at the release's $0.90 throughout", facts_with(lambda f: each_eps(f, {"2014": 0.90})), engine0, [], None),
    ("U.S. GAAP throughout: FY2004 at $0.78", facts_with(lambda f: each_eps(f, {"2004": 0.78})), engine0, [], None),
    ("the last four quarters' EPS as current-year EPS throughout", facts0, engine0, [(NOW, f"    eps_now = {TTM!r}.get(latest['quarter'], eps_hist[last_fy])\n")], None),
    ("the last four quarters' EPS until the FY2014 results only, in place of $1.45", facts0, engine0, [(NOW, f"    eps_now = {TTM13!r}.get(latest['quarter'], eps_hist[last_fy])\n")], None),
    ("the history and the window from FY2010", facts_with(lambda f: start(f, 2010)), engine0, [], None),
    ("FY2007 kept in the EPS history from 2017-11-17 (its fall to FY2008 is BEAR)", facts0, engine0, LONG, None),
    ("a five-year P/E window", facts0, engine0, WIN(5), None),
    ("a three-year P/E window", facts0, engine0, WIN(3), None),
    ("a two-year P/E window", facts0, engine0, WIN(2), None),
    ("the releases' outlooks left out: the latest quarter's growth throughout", facts_with(no_outlook), engine0, [], None),
    ("'up a couple of percentage points' read as words", facts_with(lambda f: no_outlook(f, ("AT82",))), engine0, [], None),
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
        a = [d for d in ch if d < "2014-11-14"]
        print(f"{name}: {len(ch)} classes, {len(a)} of them before 2014-11-14, {dict(Counter(f'{base[d][0]}->{r[d][0]}' for d in ch))} {ch[0] + '..' + ch[-1] if ch else ''}; "
              f"{sum(r[d][1] != base[d][1] for d in dates)} tiers")
