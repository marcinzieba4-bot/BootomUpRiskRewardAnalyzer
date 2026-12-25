#!/usr/bin/env python3
"""How far each GD 2014-2017 judgement call moves the classes: rebuild the 208 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/gd/sens_gd_2014.py SCRATCH [1,2,3]
"""
import contextlib
import copy
import io
import json
import os
import runpy
import shutil
import sys
import types
from collections import Counter
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
import build_gd as B  # noqa: E402
import retro_tool as T  # noqa: E402

OUT = sys.argv[1]
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
dates = B.weekly_dates("2014-01-06", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 208
tax = T.load_taxonomy()


def sub(text, pairs):
    for old, new in pairs:
        assert text.count(old) == 1, (text.count(old), old)
        text = text.replace(old, new)
    return text


def run(v):
    name, facts, eng, pairs = v
    out = os.path.join(OUT, "".join(c if c.isalnum() else "_" for c in name)[:60])
    shutil.rmtree(out, ignore_errors=True)
    mod = B
    if pairs:
        mod = types.ModuleType("build_gd_variant")
        mod.__file__ = B.__file__
        exec(compile(sub(open(B.__file__, encoding="utf-8").read(), pairs), B.__file__, "exec"), mod.__dict__)
    res = {}
    for d in dates:
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            mod.build(d, facts, raw, spx, eng, out)
            buf.seek(0), buf.truncate()
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    shutil.rmtree(out)
    return name, res


def facts_with(fn):
    f = copy.deepcopy(facts0)
    fn(f)
    return f


def set_year(f, eps, rev=None, frm="2014-01-01"):
    """another figure for a year's EPS (and revenue) in every vintage and Q4 print published from a day on"""
    for h in f["history_vintages"]:
        for y, v in eps.items():
            if y in h["eps_normalized"] and h["published"] >= frm:
                h["eps_detail"][y].update(printed=v, divided_by=1)
                h["eps_normalized"][y] = h["eps_detail"][y]["figure"] = v
                if rev:
                    h["revenue_usd_b"][y] = rev[y]
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and str(a["fy"]) in eps and p["published"] >= frm:
            a["eps_normalized"] = eps[str(a["fy"])]
            if rev:
                a["revenue_usd_b"] = rev[str(a["fy"])]


def early_guides(f):
    """The ranges the July releases of 2015, 2016 and 2017 replace, given on the January calls: no filing holds them before July."""
    for d, y, lo, hi in (("2015-01-28", 2015, 8.05, 8.10), ("2016-01-27", 2016, 9.20, 9.20), ("2017-01-27", 2017, 9.50, 9.55)):
        g = next(g for g in f["guides"] if g["fy"] == y)
        f["guides"].append({**g, "published": d, "eps_guide": [lo, hi], "source": next(p["source"] for p in f["prints"] if p["published"] == d), "doc": "January call"})
    f["guides"].sort(key=lambda g: g["published"])


def sales_adjusted(f):
    p = next(p for p in f["prints"] if p["quarter"] == "Q4 2013")
    r = p["raw"]
    r["rev_prior_m"] = r["margin_rev_prior_m"]
    p.update(sales_pct=round((r["rev_m"] / r["rev_prior_m"] - 1) * 100, 1))


# the sales growth the 10-Ks and 10-Qs expect by group, read as numbers (a range at its middle; a level in dollars against the year before; 'near' and 'flat' 0, 'slightly' 1%)
G = ["Aerospace", "Combat Systems", "Marine Systems", "Information Systems and Technology"]
SUM = {"Q3 2013 10-Q": (17, -20, 0, -1), "FY2013 10-K": (11, -4.25, 2.5, -19), "Q1 2014 10-Q": (11, -4.25, 2.5, -19), "Q2 2014 10-Q": (8, -6.9, 4.5, -15), "Q3 2014 10-Q": (8, -6.9, 7, -12),
       "FY2014 10-K": (8, 0, 2.25, -5.5), "Q1 2015 10-Q": (8, 0, 2.25, -5.5), "Q2 2015 10-Q": (6, 0, 7, 0), "Q3 2015 10-Q": (4, 0, 7, 0),
       "FY2015 10-K": (2, 1, 0, 0), "Q1 2016 10-Q": (-1, 1, 0, 0), "Q2 2016 10-Q": (-3.4, 1, 2, 1), "Q3 2016 10-Q": (-4.5, 1, 2, 1),
       "FY2016 10-K": (6, 6.5, -1, 1), "Q1 2017 10-Q": (6, 6.5, -1, 1), "Q2 2017 10-Q": (3.6, 7, 0.3, 0), "Q3 2017 10-Q": (3, 6.7, 0, 0)}
FWD = "        fwd = [latest[\"sales_pct\"]] * 2\n"
SUMMED = [(FWD, FWD + "        if ggs:\n            b_ = {n: v for n, v, _ in h[\"groups\"]}\n"
           "            fwd = [round(sum(b_[n] * g for n, g in zip(" + repr(G) + ", " + repr(SUM) + "[ggs[-1][\"doc\"]])) / sum(b_.values()), 1)] * 2\n")]
YEAR = [(FWD, "        fwd = [h[\"prev_fy_sales_growth\"]] * 2\n")]
ANCHOR = [("        eps_now = round(sum(ge[\"eps_guide\"]) / 2, 3)\n", "        eps_now = eps_hist[last_fy]\n")]
# 2012 left out as a loss: its EPS leaves the history, its days leave the P/E window (the XOM FY2020 and NKE FY2018 rule)
OUT12 = [("    reported = lambda h: {int(k) for k in h[\"eps_normalized\"]}\n", "    reported = lambda h: {int(k) for k in h[\"revenue_usd_b\"]}\n"),
         ("    eps_hist = {int(k): v for k, v in h[\"eps_normalized\"].items()}\n", "    eps_hist = {int(k): v for k, v in h[\"eps_normalized\"].items() if k != \"2012\"}\n"),
         ("    assert all(fy(d) in eps for d in window), (as_of, \"P/E window needs EPS for every fiscal year\")\n",
          "    window = [d for d in window if fy(d) in eps]\n")]
sig = lambda v: [(f'float(LATEST["{k}"])', v) for k in ("backlog_pct", "sales_pct", "op_pct", "eps_pct", "op_margin_bp")]
# the Q4 2013 quarter against the loss as reported: growth out of a loss has no rate, so those three signals stand at their best
LOSS = [("    latest = prints[-1]\n    i = public.index(latest)\n", "    latest = prints[-1]\n    i = public.index(latest)\n    if latest[\"quarter\"] == \"Q4 2013\":\n        latest = {**latest, \"op_pct\": 999.0, \"eps_pct\": 999.0, \"op_margin_bp\": 3490.6}\n")]
yrs = lambda n: [("d > minus_years(as_of, 10) and", f"d > minus_years(as_of, {n}) and")]
V = [
    ("main", facts0, engine0, []),
    ("the last full year's EPS instead of the guide as current-year EPS", facts0, engine0, ANCHOR),
    ("2012 left out of the history as a loss", facts0, engine0, OUT12),
    ("2012 at $6.34 (derived: $6.48 less the $0.14 a share the FY2014 10-K moves to discontinued operations)", facts_with(lambda f: set_year(f, {"2012": 6.34}, frm="2015-02-09")), engine0, []),
    ("the Q4 2013 quarter against the loss as reported (operating earnings, EPS and margin at their best level)", facts0, engine0, LOSS),
    ("Q4 2013 net sales against Q4 2012 before the contract accrual (-1.7%)", facts_with(sales_adjusted), engine0, []),
    ("2015 and 2016 on the revenue standard of 2017 ($9.29, $8.64) from 2017-01-27", facts_with(lambda f: set_year(f, {"2015": 9.29, "2016": 8.64}, {"2015": 31.781, "2016": 30.561}, "2017-01-27")), engine0, []),
    ("the EPS ranges of the January calls of 2015 to 2017 (no filing holds them before July)", facts_with(early_guides), engine0, []),
    ("the growth expected by group summed for BASE", facts0, engine0, SUMMED),
    ("the last full year's sales growth for BASE instead of the latest quarter's", facts0, engine0, YEAR),
    ("a five-year P/E window", facts0, engine0, yrs(5)),
    ("a three-year P/E window", facts0, engine0, yrs(3)),
    ("no net buyback in BASE", facts0, sub(engine0, [("BUYBACK           = _cagr(SHARES_HIST[max(SHARES_HIST)], SHARES_HIST[min(SHARES_HIST)], max(SHARES_HIST) - min(SHARES_HIST))", "BUYBACK           = 0.0")]), []),
    ("every data signal at BEAR", facts0, sub(engine0, sig("-9999.0")), []),
    ("every data signal at XBULL", facts0, sub(engine0, sig("9999.0")), []),
]
if __name__ == "__main__":
    pick = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else range(1, len(V))      # variants to run, for a run in parts
    V = [V[0]] + [V[i] for i in pick]
    with Pool(min(4, os.cpu_count() or 1)) as pool:
        R = dict(pool.map(run, V, chunksize=1))
    base = R["main"]
    print("main:", dict(Counter(x[0] for x in base.values())), dict(Counter(x[1] for x in base.values())))
    for name, *_ in V[1:]:
        r = R[name]
        ch = [d for d in dates if r[d][0] != base[d][0]]
        print(f"{name}: {len(ch)} classes {dict(Counter(f'{base[d][0]}->{r[d][0]}' for d in ch))} {ch[0] + '..' + ch[-1] if ch else ''}; "
              f"{sum(r[d][1] != base[d][1] for d in dates)} tiers")
