#!/usr/bin/env python3
"""How far each GILD 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier, by sens_gild.py's machinery. No outcome is read.

    python3 retro/generators/gild/sens_gild_2010.py <scratch-out>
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
S.dates = S.weekly_dates("2010-01-04", "2013-12-31", sorted(S.raw), facts0["prints"])
assert len(S.dates) == 209
facts0["history_vintages"] = facts0["history_vintages"][1:]     # the FY2006 10-K is behind every date here and holds no year from 2007
S.facts0 = facts0                                   # S.history edits copies of the whole sheet
PRE = "2010-01-27"                                  # a publication date between the 2007 and 2013 splits: the variants' EPS basis
Q4 = {p["fy"]: p for p in facts0["prints"] if "fy_actual" in p}
NONGAAP = {fy: float(re.search(r"company's non-GAAP \$([\d.]+) ", p["fy_actual"]["normalization_note"]).group(1)) for fy, p in Q4.items() if fy >= 2009}


def sbc_out(eps, v):
    """the company's non-GAAP EPS from 2006 (2006 $1.36 and 2007 $1.81 as the 2007 releases give them, 2008 $2.19 from the Q4 2009 release)"""
    for y, e in {2006: 1.36, 2007: 1.81, 2008: 2.19, **{y: e for y, e in NONGAAP.items() if y < 2012}}.items():
        if str(y) in eps:
            eps[str(y)], v["eps_published"][str(y)] = e, PRE
    if "2012" in eps:
        eps["2012"] = NONGAAP[2012]


def first_published(eps, v):
    """FY07-FY08 before the 2009 change in accounting"""
    for y, e in (("2007", 1.68), ("2008", 2.10)):
        if y in eps:
            eps[y], v["eps_published"][y] = e, PRE


def q4(f, edit):
    for p in f["prints"]:
        if "fy_actual" in p and p["fy"] >= 2009:
            edit(p["fy_actual"], p["fy"])
    return f


def guides_from_the_calls():
    """each year's first guide from the Q4 print whose conference call gave it, the figure as the later release prints it"""
    f = copy.deepcopy(facts0)
    for g, q in zip([g for g in f["guides"] if g["doc"].startswith("Q1")], ("Q4 2010", "Q4 2012")):
        p = next(p for p in f["prints"] if p["quarter"] == q)
        g.update(published=p["published"], source=p["source"], prior_source=p["source"])
    return f


gaap = lambda eps, v: [eps.pop(y) for y in [y for y in eps if int(y) < 2007]]
no_guides = copy.deepcopy(facts0)
no_guides["guides"] = []
LC = '    g_now = latest["lc_pct"]\n'
G = '        g_now = sum(fwd) / 2\n'
V = [("main", facts0, engine0, []),
     ("GAAP EPS throughout (the 2006 loss takes the years before it: the history and the window from 2007)", S.history(gaap), engine0, []),
     ("the company's non-GAAP basis from 2006 (stock compensation and acquisition costs out)",
      q4(S.history(sbc_out), lambda a, fy: (a.update(eps_normalized=NONGAAP[fy]), a.get("restates", {}).get("2008", {}).update(eps=2.19))), engine0, []),
     ("FY07-FY08 as first published ($1.68, $2.10)", q4(S.history(first_published), lambda a, fy: a.pop("restates", None)), engine0, []),
     ("the history and the window from 2005", S.history(S.drop_before(2005)), engine0, []),
     ("no product sales guide (the latest quarter's growth throughout)", no_guides, engine0, []),
     ("the guides from the conference calls' dates (2011-01-26, 2013-02-05)", guides_from_the_calls(), engine0, []),
     ("BASE on reported revenue growth", facts0, engine0, [(LC, '    g_now = latest["sales_pct"]\n')]),
     ("BASE growth 0% (no revenue carried forward)", facts0, engine0, [(LC, "    g_now = 0.0\n"), (G, "        g_now, fwd = 0.0, [0.0, 0.0]\n")]),
     ("a five-year P/E window", facts0, engine0, [("d > minus_years(as_of, 10)", "d > minus_years(as_of, 5)")]),
     ("no net buyback term", facts0, engine0.replace("BUYBACK           = _cagr(", "BUYBACK           = 0 * _cagr("), [])] + [(n, facts0, e, x) for n, _, e, x in S.V[-2:]]
assert V[-1][0].startswith("every data signal")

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
