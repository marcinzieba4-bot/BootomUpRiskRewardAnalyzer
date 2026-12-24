#!/usr/bin/env python3
"""How far each GILD 2014-2017 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier, by sens_gild.py's machinery. No outcome is read.

    python3 retro/generators/gild/sens_gild_2014.py <scratch-out>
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
facts0["prints"] = [p for p in facts0["prints"] if p["published"] < "2018-01-01"]         # later ranges stay out
facts0["guides"] = [g for g in facts0["guides"] if g["published"] < "2018-01-01"]
facts0["history_vintages"] = [v for v in facts0["history_vintages"] if "2013-01-01" <= v["published"] < "2018-01-01"]
S.dates = S.weekly_dates("2014-01-01", "2017-12-31", sorted(S.raw), facts0["prints"])
assert len(S.dates) == 209 and len(facts0["history_vintages"]) == 5
S.facts0 = facts0                                   # S.history edits copies of the whole sheet
PRE, POST = "2010-01-27", "2013-02-28"              # publication dates before and after the 2013 split: the variants' EPS basis
Q4 = {p["fy"]: p for p in facts0["prints"] if "fy_actual" in p}
NONGAAP = {fy: float(re.search(r"company's non-GAAP \$([\d.]+) ", p["fy_actual"]["normalization_note"]).group(1)) for fy, p in Q4.items() if fy >= 2009}


def sbc_out(eps, v):
    """the company's non-GAAP EPS from 2006 (2006 $1.36 and 2007 $1.81 as the 2007 releases give them, 2008 $2.19 from the Q4 2009 release)"""
    for y, e in {2006: 1.36, 2007: 1.81, 2008: 2.19, **NONGAAP}.items():
        if str(y) in eps:
            eps[str(y)], v["eps_published"][str(y)] = e, PRE if y < 2012 else POST


def sbc_facts():
    f = S.history(sbc_out)
    for p in f["prints"]:
        if "fy_actual" in p and p["fy"] >= 2009:
            p["fy_actual"]["eps_normalized"] = NONGAAP[p["fy"]]
    return f


def guides(edit):
    f = copy.deepcopy(facts0)
    f["guides"] = [g for g in f["guides"] if edit(g) is not False]
    return f


def on_total(g):
    """the ex-Sovaldi range read on all of 2013's product sales"""
    ex = g.pop("excludes", None)
    if ex:
        g["prior_product_sales_m"] = round(g["prior_product_sales_m"] + ex["prior_m"], 3)


def no_dividend():
    f = copy.deepcopy(facts0)
    f["dividends"] = []
    for v in f["history_vintages"]:
        v["dividend_annual"] = 0.0
    return f


gaap = lambda eps, v: [eps.pop(y) for y in [y for y in eps if int(y) < 2007]]
LC, G = '    g_now = latest["lc_pct"]\n', '        g_now = sum(fwd) / 2\n'
NOW = "    eps_now = eps_hist[last_fy]\n"
TTM = '    eps_now = round(sum(p["eps_q"] for p in public[-4:]), 2)      # variant: the last four reported quarters\n'
V = [("main", facts0, engine0, []),
     ("the 2014 guide without Sovaldi read on all of 2013's product sales", guides(on_total), engine0, []),
     ("the 2014 guide without Sovaldi not used (the latest quarter's growth to 2014-07-23)", guides(lambda g: "excludes" not in g), engine0, []),
     ("no product sales guide at all (the latest quarter's growth throughout)", guides(lambda g: False), engine0, []),
     ("BASE growth 0% (no revenue carried forward)", facts0, engine0, [(LC, "    g_now = 0.0\n"), (G, "        g_now, fwd = 0.0, [0.0, 0.0]\n")]),
     ("current EPS = the last four reported quarters, not the last full year", facts0, engine0, [(NOW, TTM)]),
     ("GAAP EPS throughout (the 2006 loss takes the years before it: the history and the window from 2007)", S.history(gaap), engine0, []),
     ("the company's non-GAAP basis from 2006 (stock compensation and acquisition costs out)", sbc_facts(), engine0, []),
     ("the history and the window from 2009", S.history(S.drop_before(2009)), engine0, []),
     ("a five-year P/E window", facts0, engine0, [("d > minus_years(as_of, 10)", "d > minus_years(as_of, 5)")]),
     ("no net buyback term", facts0, engine0.replace("BUYBACK           = _cagr(", "BUYBACK           = 0 * _cagr("), []),
     ("no dividend", no_dividend(), engine0, [])] + [(n, facts0, e, x) for n, _, e, x in S.V[-2:]]
assert V[-1][0].startswith("every data signal") and V[10][2] != engine0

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
