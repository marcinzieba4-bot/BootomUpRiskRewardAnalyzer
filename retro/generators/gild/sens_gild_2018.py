#!/usr/bin/env python3
"""How far each GILD 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier, by sens_gild.py's machinery. No outcome is read.

    python3 retro/generators/gild/sens_gild_2018.py <scratch-out>
"""
import copy
import json
import os
import re
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sens_gild as S  # noqa: E402  (reads the scratch folder from sys.argv)

facts0, engine0 = json.load(open(S.B.FACTS, encoding="utf-8")), S.engine0
for _k in ("prints", "guides"):                     # later ranges stay out
    facts0[_k] = [x for x in facts0[_k] if x["published"] < "2022-01-01"]
facts0["history_vintages"] = [v for v in facts0["history_vintages"] if "2017-01-01" <= v["published"] < "2022-01-01"]
S.dates = S.weekly_dates("2018-01-01", "2021-12-31", sorted(S.raw), facts0["prints"])
assert len(S.dates) == 209 and len(facts0["history_vintages"]) == 5
S.facts0 = facts0
Q4 = {p["fy"]: p for p in facts0["prints"] if "fy_actual" in p and p["fy"] >= 2009}
NONGAAP = {2008: 1.095, 2009: 1.53, 2010: 1.845, 2011: 1.93}            # the base's figures on the post-split basis
for _fy, _p in Q4.items():
    _m = re.search(r"non-GAAP \$([\d.]+) ", _p["fy_actual"].get("excluded") or _p["fy_actual"]["normalization_note"])
    if _fy >= 2012:
        NONGAAP[_fy] = float(_m.group(1))


def keep(years, eps=None):
    """years excluded by the test put back, at GAAP or at eps[year]"""
    f = copy.deepcopy(facts0)
    val = lambda y, g: (eps or {}).get(y, g)
    for v in f["history_vintages"]:
        for y in [y for y in v.get("eps_excluded", {}) if int(y) in years]:
            v["eps_excluded"].pop(y)
            v["eps_normalized"] = dict(sorted({**v["eps_normalized"], y: val(int(y), v["eps_gaap"][y])}.items()))
            v["eps_published"][y] = v["published"]
    for p in f["prints"]:
        if p.get("fy_actual", {}).get("excluded") and p["fy"] in years:
            p["fy_actual"].pop("excluded")
            p["fy_actual"]["eps_normalized"] = val(p["fy"], p["fy_actual"]["eps_gaap"])
    return f


def drop(year):
    """a year kept by the test excluded instead"""
    f = copy.deepcopy(facts0)
    y = str(year)
    for v in f["history_vintages"]:
        if y in v["eps_normalized"]:
            v["eps_normalized"].pop(y), v["eps_published"].pop(y)
            v["eps_excluded"][y] = "variant"
    for p in f["prints"]:
        if "fy_actual" in p and p["fy"] == year:
            p["fy_actual"]["excluded"] = "variant"
    return f


def nongaap():
    """the company's non-GAAP EPS throughout, history and 2020-2021 ranges (stock compensation is back in from 2020)"""
    f = keep((2017, 2020), NONGAAP)
    for v in f["history_vintages"]:
        for y in v["eps_normalized"]:
            v["eps_normalized"][y] = NONGAAP.get(int(y), v["eps_normalized"][y])
            v["eps_published"][y] = v["published"]
    for p in f["prints"]:
        if "fy_actual" in p and p["fy"] in NONGAAP and p["fy"] >= 2012:
            p["fy_actual"]["eps_normalized"] = NONGAAP[p["fy"]]
    for g in f["guides"]:
        if "eps_guide" in g:
            g["eps_guide"] = g["eps_adj"]
            g.pop("distorted", None)
    return f


def guides(edit):
    f = copy.deepcopy(facts0)
    f["guides"] = [g for g in f["guides"] if edit(g) is not False]
    return f


def regions():
    """U.S. and international total product sales instead of antivirals, from the Q2 2018 release"""
    f = copy.deepcopy(facts0)
    pct = lambda a, b: round((a / b - 1) * 100, 1)
    for p in f["prints"]:
        if p["quarter"] in TOTAL:
            u, u0, i, i0 = TOTAL[p["quarter"]]
            p["raw"].update(us_m=u, us_prior_m=u0, intl_m=i - 0.001, intl_prior_m=i0 - 0.001)
            p.update(us_pct=pct(u, u0), intl_pct=pct(i - 0.001, i0 - 0.001))
    return f


TOTAL = {q: (u, u0, round(t - u, 1), round(t0 - u0, 1)) for q, u, u0, t, t0 in (          # 'Total product sales – U.S.', the releases' summaries
    ("Q2 2018", 4069, 4982, 5540, 7046), ("Q3 2018", 4131, 4542, 5455, 6402), ("Q4 2018", 4470, 4135, 5681, 5837), ("Q1 2019", 3796, 3527, 5200, 5001),
    ("Q2 2019", 4054, 4069, 5607, 5540), ("Q3 2019", 4199, 4131, 5516, 5455), ("Q4 2019", 4516, 4470, 5796, 5681), ("Q1 2020", 3989, 3796, 5467, 5200),
    ("Q2 2020", 3770, 4054, 5067, 5607), ("Q3 2020", 5076, 4199, 6493, 5516), ("Q4 2020", 5306, 4516, 7328, 5796), ("Q1 2021", 4240, 3989, 6340, 5467),
    ("Q2 2021", 4213, 3770, 6152, 5067), ("Q3 2021", 5479, 5076, 7356, 6493))}


def no_dividend():
    f = copy.deepcopy(facts0)
    f["dividends"] = []
    for v in f["history_vintages"]:
        v["dividend_annual"] = 0.0
    return f


LC, G = '    g_now = latest["lc_pct"]\n', '        g_now = sum(fwd) / 2\n'
NOW = "    eps_now = eps_hist[last_fy]\n"
TTM = '''    _t = round(sum(p["eps_q"] for p in public[-4:]), 2)      # variant: the last four reported quarters, where they are a profit
    eps_now = _t if _t > 0 else eps_hist[last_fy]
'''
CUT = [('    latest = prints[-1]\n', '    latest = prints[-1]\n'
        '    for y in sorted(int(k) for k in h.get("eps_excluded", {})):\n        if y < max(reported(h)) and [k for k in h["eps_normalized"] if int(k) > y]:\n'
        '            h["eps_excluded"] = {k: v for k, v in h["eps_excluded"].items() if int(k) > y}\n            h.update({k: {a: b for a, b in h[k].items() '
        'if int(a) > y} for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m")}, pe_window_start=f"{y + 1}-01-01")\n')]
V = [("main", facts0, engine0, []),
     ("FY2017, once not the latest year, takes the years before it (history and window from 2018, the MRK 2017 reading)", facts0, engine0, CUT),
     ("FY2017 kept at GAAP $3.51", keep((2017,)), engine0, []),
     ("FY2020 kept at GAAP $0.10", keep((2020,)), engine0, []),
     ("FY2019 excluded as distorted too", drop(2019), engine0, []),
     ("the Q2 2020 GAAP range used as published (midpoint $1.53)", guides(lambda g: g.pop("distorted", None) and None), engine0, []),
     ("no GAAP EPS range used (the last full year stands throughout)", guides(lambda g: [g.pop(k, None) for k in ("eps_guide",)] and None), engine0, []),
     ("current EPS without a range = the last four reported quarters (where a profit)", facts0, engine0, [(NOW, TTM)]),
     ("the company's non-GAAP EPS throughout, history and ranges", nongaap(), engine0, []),
     ("no product sales guide (the latest quarter's growth throughout)", facts0, engine0, [(G, '        g_now = latest["lc_pct"]\n        fwd = [g_now] * 2\n')]),
     ("BASE growth 0% (no revenue carried forward)", facts0, engine0, [(LC, "    g_now = 0.0\n"), (G, "        g_now, fwd = 0.0, [0.0, 0.0]\n")]),
     ("U.S. and international total product sales instead of antivirals", regions(), engine0, []),
     ("a five-year P/E window", facts0, engine0, [("d > minus_years(as_of, 10)", "d > minus_years(as_of, 5)")]),
     ("no net buyback term", facts0, engine0.replace("BUYBACK           = _cagr(", "BUYBACK           = 0 * _cagr("), []),
     ("no dividend", no_dividend(), engine0, [])] + [(n, facts0, e, x) for n, _, e, x in S.V[-2:]]
assert V[-1][0].startswith("every data signal") and V[13][2] != engine0

if __name__ == "__main__":
    os.makedirs(S.OUT, exist_ok=True)
    print("non-GAAP EPS used:", NONGAAP)
    with ProcessPoolExecutor(min(4, os.cpu_count() or 1)) as ex:
        base = None
        for name, r in ex.map(S.classify_all, [(*v, k) for k, v in enumerate(V)]):
            if base is None:
                base = r
                print("main:", {s: sum(x[0] == s for x in r.values()) for s in ("CHEAP", "FAIR", "RICH")}, flush=True)
                continue
            mv = {}
            for d in S.dates:
                if base[d][0] != r[d][0]:
                    mv.setdefault(f"{base[d][0]}->{r[d][0]}", []).append(d)
            print(f"{name}: {sum(map(len, mv.values()))} classes, {sum(base[d][1] != r[d][1] for d in S.dates)} tiers "
                  + str({k: (len(x), x[0], x[-1]) for k, x in mv.items()}), flush=True)
