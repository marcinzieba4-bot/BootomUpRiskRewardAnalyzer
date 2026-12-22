#!/usr/bin/env python3
"""How far each GILD 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier, by the machinery of sens_gild.py and sens_gild_2018.py. No outcome
is read.

    python3 retro/generators/gild/sens_gild_2022.py <scratch-out> [K/N]      # K/N: every N-th variant from the K-th, for parts in turn
"""
import copy
import json
import os
import re
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sens_gild_2018 as P  # noqa: E402  (keep, drop, guides, no_dividend and the source patches)
S = P.S

facts0, engine0 = json.load(open(S.B.FACTS, encoding="utf-8")), S.engine0
facts0["history_vintages"] = [v for v in facts0["history_vintages"] if v["published"] >= "2021-01-01"]
S.dates = S.weekly_dates("2022-01-01", "2026-12-18", sorted(S.raw), facts0["prints"])
assert len(S.dates) == 259 and len(facts0["history_vintages"]) == 6
S.facts0 = P.facts0 = facts0
NONGAAP = {k: v for k, v in P.NONGAAP.items()}
for _p in facts0["prints"]:
    if "fy_actual" in _p and _p["fy"] >= 2021:
        NONGAAP[_p["fy"]] = float(re.search(r"non-GAAP \$([\d.]+) ", _p["fy_actual"].get("excluded") or _p["fy_actual"]["normalization_note"]).group(1))


def nongaap():
    """the company's non-GAAP EPS throughout, history and ranges, each year as first published"""
    f = P.keep((2017, 2020, 2024), NONGAAP)
    for v in f["history_vintages"]:
        for y in v["eps_normalized"]:
            v["eps_normalized"][y] = NONGAAP[int(y)]
            v["eps_published"][y] = v["published"]
    for p in f["prints"]:
        if "fy_actual" in p and p["fy"] in NONGAAP and p["fy"] >= 2012:
            p["fy_actual"]["eps_normalized"] = NONGAAP[p["fy"]]
    for g in f["guides"]:
        if "eps_guide" in g:
            g["eps_guide"] = g["eps_adj"]
            g.pop("distorted", None)
    return f


def deals():
    """the 8-Ks that put a number on an acquisition's effect on the year's EPS set the February range aside from their own dates"""
    f = copy.deepcopy(facts0)
    for doc, day in (("Q4 2023 release", "2024-03-22"), ("Q4 2025 release", "2026-04-28")):
        i = next(i for i, g in enumerate(f["guides"]) if g["doc"] == doc)
        f["guides"].insert(i + 1, {**f["guides"][i], "published": day, "distorted": "variant"})
    return f


def stated(g):
    """the 2026 loss ranges without the acquired research a share the same release states"""
    x = {"Q1 2026 release": 9.50, "Q2 2026 release": 9.08, "Q3 2026 release": 9.88}.get(g["doc"])
    if x:
        g["eps_guide"] = [round(v + x, 2) for v in g["eps_guide"]]


def regions():
    """U.S. and international total product sales instead of antivirals"""
    f = copy.deepcopy(facts0)
    pct = lambda a, b: round((a / b - 1) * 100, 1)
    for p in f["prints"]:
        if p["quarter"] in TOTAL:
            u, u0, t, t0 = TOTAL[p["quarter"]]
            i, i0 = t - u - 0.001, t0 - u0 - 0.001
            p["raw"].update(us_m=u, us_prior_m=u0, intl_m=i, intl_prior_m=i0)
            p.update(us_pct=pct(u, u0), intl_pct=pct(i, i0))
    return f


TOTAL = {q: tuple(x) for q, *x in (                  # 'Total product sales – U.S.' and total product sales, the releases' summaries
    ("Q4 2021", 5244, 5306, 7160, 7328), ("Q1 2022", 4329, 4240, 6534, 6340), ("Q2 2022", 4254, 4213, 6138, 6152), ("Q3 2022", 4900, 5479, 6978, 7356),
    ("Q4 2022", 5234, 5244, 7333, 7160), ("Q1 2023", 4434, 4329, 6306, 6534), ("Q2 2023", 4777, 4254, 6564, 6138), ("Q3 2023", 4985, 4900, 6994, 6978),
    ("Q4 2023", 5180, 5234, 7070, 7333), ("Q1 2024", 4609, 4434, 6647, 6306), ("Q2 2024", 4916, 4777, 6912, 6564), ("Q3 2024", 5433, 4985, 7515, 6994),
    ("Q4 2024", 5550, 5180, 7536, 7070), ("Q1 2025", 4631, 4609, 6613, 6647), ("Q2 2025", 5038, 4916, 7054, 6912), ("Q3 2025", 5274, 5433, 7345, 7515),
    ("Q4 2025", 5873, 5550, 7903, 7536), ("Q1 2026", 4926, 4631, 6946, 6613), ("Q2 2026", 5601, 5038, 7627, 7054), ("Q3 2026", 6361, 5274, 8289, 7345))}
V = [("main", facts0, engine0, []),
     ("FY2022 excluded as distorted too", P.drop(2022), engine0, []),
     ("FY2024 kept at GAAP $0.38", P.keep((2024,)), engine0, []),
     ("each excluded year, once not the latest, takes the years before it (history and window from 2021, then from 2025)", facts0, engine0, P.CUT),
     ("the 2024 GAAP ranges used as published (midpoints $0.30, $0.15, $0.15)", P.guides(lambda g: g.pop("distorted", None) and None), engine0, []),
     ("the 2026 loss ranges without the acquired research the releases state", P.guides(stated), engine0, []),
     ("the February ranges of 2024 and 2026 set aside from the acquisition 8-Ks", deals(), engine0, []),
     ("no GAAP EPS range used (the last full year stands throughout)", P.guides(lambda g: [g.pop("eps_guide", None)] and None), engine0, []),
     ("current EPS without a range = the last four reported quarters (where a profit)", facts0, engine0, [(P.NOW, P.TTM)]),
     ("the company's non-GAAP EPS throughout, history and ranges", nongaap(), engine0, []),
     ("no product sales guide (the latest quarter's growth throughout)", facts0, engine0, [(P.G, '        g_now = latest["lc_pct"]\n        fwd = [g_now] * 2\n')]),
     ("BASE growth 0% (no revenue carried forward)", facts0, engine0, [(P.LC, "    g_now = 0.0\n"), (P.G, "        g_now, fwd = 0.0, [0.0, 0.0]\n")]),
     ("U.S. and international total product sales instead of antivirals", regions(), engine0, []),
     ("a five-year P/E window", facts0, engine0, [("d > minus_years(as_of, 10)", "d > minus_years(as_of, 5)")]),
     ("no net buyback term", facts0, engine0.replace("BUYBACK           = _cagr(", "BUYBACK           = 0 * _cagr("), []),
     ("no dividend", P.no_dividend(), engine0, [])] + [(n, facts0, e, x) for n, _, e, x in P.V[-2:]]
assert V[-1][0].startswith("every data signal") and V[14][2] != engine0

if __name__ == "__main__":
    os.makedirs(S.OUT, exist_ok=True)
    k, n = map(int, (sys.argv[2] if len(sys.argv) > 2 else "0/1").split("/"))
    print("non-GAAP EPS used:", NONGAAP)
    with ProcessPoolExecutor(min(4, os.cpu_count() or 1)) as ex:
        base = None
        jobs = [(*V[0], 0)] + [(*v, i) for i, v in enumerate(V[1:], 1) if (i - 1) % n == k]
        for name, r in ex.map(S.classify_all, jobs):
            if base is None:
                base = r
                print("main:", {s: sum(x[0] == s for x in r.values()) for s in ("CHEAP", "FAIR", "RICH")}, flush=True)
                continue
            mv = {}
            for d in S.dates:
                if base[d][0] != r[d][0]:
                    mv.setdefault(f"{base[d][0]}->{r[d][0]}", []).append(d)
            print(f"{name}: {sum(map(len, mv.values()))} classes, {sum(base[d][1] != r[d][1] for d in S.dates)} tiers "
                  + str({k_: (len(x), x[0], x[-1]) for k_, x in mv.items()}), flush=True)
