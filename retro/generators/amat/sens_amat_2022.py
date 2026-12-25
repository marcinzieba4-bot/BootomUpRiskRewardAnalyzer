#!/usr/bin/env python3
"""How far each AMAT 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read. The helpers are sens_amat.py's and sens_amat_2010.py's own.

    python3 retro/generators/amat/sens_amat_2022.py SCRATCH [PART/PARTS]      # e.g. 1/4: every fourth variant, for runs in parts
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_part = lambda f, a, b: (lambda s: s[s.index(a):s.index(b)])(open(os.path.join(HERE, f), encoding="utf-8").read())
exec(compile(_part("sens_amat.py", "import contextlib", "def fy09_in(f)").replace('"2008-01-01", "2009-12-31"', '"2022-01-03", "2026-12-18"').replace("== 105", "== 259"), "sens_amat.py (helpers)", "exec"))
exec(compile(_part("sens_amat_2010.py", "def bring_back(eps)", "def company(f)"), "sens_amat_2010.py (bring_back)", "exec"))
exec(compile(_part("sens_amat_2010.py", "def no_outlook(f", "# the last four quarters"), "sens_amat_2010.py (no_outlook)", "exec"))
exec(compile(_part("sens_amat_2010.py", "CAP = lambda c", "V = [\n"), "sens_amat_2010.py (edits)", "exec"))
CO = {"2006": 1.15, "2007": 1.33, "2008": 0.87, "2010": 0.88, "2011": 1.30, "2014": 1.07, "2015": 1.19, "2016": 1.75, "2017": 3.25, "2018": 4.45, "2019": 3.04, "2020": 4.17, "2021": 6.84, "2022": 7.70, "2023": 8.05, "2024": 8.65, "2025": 9.42, "2026": 12.89}


def no_restated(f):
    for p in f["prints"]:
        p.get("fy_actual", {}).pop("restated", None)


def every_eps(f, eps):
    """These years' EPS wherever they stand; the restatement of a release does not overrule them."""
    each_eps(f, eps)
    for p in f["prints"]:
        for y, x in p.get("fy_actual", {}).get("restated", {}).items():
            x["eps_normalized"] = eps.get(y, x["eps_normalized"])


def company(f):
    """The company's non-GAAP figures of FY2006-FY2026 (stock pay out to FY2009, amortization out throughout); FY2009 stays out."""
    every_eps(f, CO)
    bring_back({"2012": 0.75, "2013": 0.59})(f)


def bis(f):
    """The company's own estimate of October 2, 2025 ($110 million less net revenue in Q4 FY25) taken off the outlook from its day."""
    import copy
    i = next(i for i, g in enumerate(f["guides"]) if g["quarter"] == "Q4 FY25" and "yoy_pct" in g)
    n = next(x for x in f["notes"] if x["source"] == "AT161")
    g = copy.deepcopy(f["guides"][i])
    g.update(published=n["published"], source="AT161", level_k=[x - 110000 for x in g["level_k"]])
    g["yoy_pct"] = [round((x / g["prior_sales_k"] - 1) * 100 + 0.0, 1) for x in g["level_k"]]
    f["guides"].insert(next(k for k, x in enumerate(f["guides"]) if x["published"] > n["published"]), g)


NOW = "    eps_now = eps_hist[last_fy]\n"
_q = {p["quarter"]: p["eps_q"] for p in facts0["prints"]}
_k = list(_q)
TTM = {_k[i]: round(sum(_q[x] for x in _k[i - 3:i + 1]), 2) for i in range(3, len(_k)) if int(_k[i][-2:]) >= 21}
ONE = {"2014": 0.94, "2015": 1.05, "2016": 1.59, "2017": 3.09, "2018": 4.27, "2019": 2.99, "2020": 4.12, "2021": 6.80, "2022": 7.66, "2023": 8.01, "2024": 8.60, "2025": 9.37, "2026": 12.73}
V = [
    ("FY2025 alone at $9.37 without its listed one-off items", facts_with(lambda f: every_eps(f, {"2025": 9.37})), engine0, [], None),
    ("FY2018 alone at $4.27 without its listed one-off items", facts_with(lambda f: every_eps(f, {"2018": 4.27})), engine0, [], None),
    ("FY2014-FY2026 without their listed one-off items", facts_with(lambda f: every_eps(f, ONE)), engine0, [], None),
    ("the company's non-GAAP figures for FY2006-FY2026", facts_with(company), engine0, [], None),
    ("FY2017 and FY2018 as first reported, $3.17 and $3.23, throughout", facts_with(lambda f: every_eps(f, {"2017": 3.17, "2018": 3.23})), engine0, [], None),
    ("FY2012 and FY2013 at the reported $0.09 and $0.21", facts_with(bring_back({"2012": 0.09, "2013": 0.21})), engine0, [], None),
    ("FY2012 and FY2013 at $0.54 and $0.45, without their listed one-off items", facts_with(bring_back({"2012": 0.54, "2013": 0.45})), engine0, [], None),
    ("FY2012 and FY2013 at the company's non-GAAP $0.75 and $0.59", facts_with(bring_back({"2012": 0.75, "2013": 0.59})), engine0, [], None),
    ("the last four quarters' EPS as current-year EPS throughout", facts0, engine0, [(NOW, f"    eps_now = {TTM!r}.get(latest['quarter'], eps_hist[last_fy])\n")], None),
    ("the history and the window from FY2014", facts_with(lambda f: start(f, 2014)), engine0, [], None),
    ("a five-year P/E window", facts0, engine0, WIN(5), None),
    ("a three-year P/E window", facts0, engine0, WIN(3), None),
    ("a two-year P/E window", facts0, engine0, WIN(2), None),
    ("the releases' outlooks left out: the latest quarter's growth throughout", facts_with(no_outlook), engine0, [], None),
    ("the revision of October 12, 2022 ignored: the August range kept", facts_with(lambda f: f.update(guides=[g for g in f["guides"] if g["source"] != "AT137"])), engine0, [], None),
    ("the $110 million of October 2, 2025 taken off the Q4 FY25 outlook", facts_with(bis), engine0, [], None),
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
        by = Counter(d[:4] for d in ch)
        print(f"{name}: {len(ch)} classes, by year {dict(sorted(by.items()))}, {dict(Counter(f'{base[d][0]}->{r[d][0]}' for d in ch))} {ch[0] + '..' + ch[-1] if ch else ''}; "
              f"{sum(r[d][1] != base[d][1] for d in dates)} tiers")
