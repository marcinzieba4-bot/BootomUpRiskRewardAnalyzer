#!/usr/bin/env python3
"""How far each GD 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/gd/sens_gd_2010.py SCRATCH [1,2,3]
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
dates = B.weekly_dates("2010-01-04", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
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


Q412 = lambda f: next(p for p in f["prints"] if p["quarter"] == "Q4 2012")


def set_eps(f, eps):
    for h in f["history_vintages"]:
        for y, v in eps.items():
            if y in h["eps_normalized"]:
                h["eps_detail"][y].update(printed=v, divided_by=1 if y >= "2002" else 2)
                h["eps_normalized"][y] = h["eps_detail"][y]["figure"] = round(v / h["eps_detail"][y]["divided_by"], 4)
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and str(a["fy"]) in eps:
            a["eps_normalized"] = eps[str(a["fy"])]


def as_reported(f):
    """The Q4 2012 quarter as reported: an operating loss and a loss per share."""
    p = Q412(f)
    r = p["raw"]
    r.pop("margin_rev_m"), p.pop("eps_reported")
    r["op_m"] = r.pop("op_reported_m")
    m, m0 = r["op_m"] / r["rev_m"] * 100, r["op_prior_m"] / r["rev_prior_m"] * 100
    p.update(eps_q=-6.07, eps_pct=round((-6.07 / 1.68 - 1) * 100, 1), op_pct=round((r["op_m"] / r["op_prior_m"] - 1) * 100, 1), op_margin=round(m, 2), op_margin_bp=round((m - m0) * 100, 1))


def sales_adjusted(f):
    p = Q412(f)
    r = p["raw"]
    r["rev_m"] = r["margin_rev_m"]
    p.update(sales_b=round(r["rev_m"] / 1000, 3), sales_pct=round((r["rev_m"] / r["rev_prior_m"] - 1) * 100, 1))


def basic_shares(f):
    Q412(f)["fy_actual"]["diluted_shares_m"] = 353.3
    for h in f["history_vintages"]:
        if "2012" in h["diluted_shares_m"]:
            h["diluted_shares_m"]["2012"] = h["shares_detail"]["2012"]["printed_m"] = 353.3


# the sales growth the 10-Ks and 10-Qs expect by group, read as numbers (a range at its middle; a level in dollars against the year before; 'near' and 'flat' 0, 'slightly' 1%)
G = ["Aerospace", "Combat Systems", "Marine Systems", "Information Systems and Technology"]
SUM = {"FY2008 10-K": (22.5, 22.5, 5.5, 8), "Q1 2009 10-Q": (0, 22.5, 5.5, 8), "Q2 2009 10-Q": (-5, 22, 16, 8), "Q3 2009 10-Q": (-4, 21, 15, 8.5),
       "FY2009 10-K": (3, 4.5, 7.5, 8.5), "Q1 2010 10-Q": (3, 4.5, 7.5, 8.5), "Q2 2010 10-Q": (3, -1, 5, 8.5), "Q3 2010 10-Q": (5, -6.7, 5, 8.25),
       "FY2010 10-K": (15.5, 1.4, 0, 4), "Q1 2011 10-Q": (15.5, 1.4, 0, 4), "Q2 2011 10-Q": (14.5, 1.4, 0, 0), "Q3 2011 10-Q": (13, 1.4, 0, -2.5),
       "FY2011 10-K": (15, -3.7, -1, 0), "Q1 2012 10-Q": (15, -3.7, -1, -5), "Q2 2012 10-Q": (15, -3.7, -1, -7), "Q3 2012 10-Q": (16.5, -3.7, -1, -8.5),
       "FY2012 10-K": (16, -6, 2, -5), "Q1 2013 10-Q": (16, -8, 0, -5), "Q2 2013 10-Q": (17, -15, 0, -2), "Q3 2013 10-Q": (17, -20, 0, -1)}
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
yrs = lambda n: [("d > minus_years(as_of, 10) and", f"d > minus_years(as_of, {n}) and")]
V = [
    ("main", facts0, engine0, []),
    ("the last full year's EPS instead of the guide as current-year EPS", facts0, engine0, ANCHOR),
    ("2012 left out of the history as a loss", facts0, engine0, OUT12),
    ("the Q4 2012 quarter's EPS, operating earnings and margin as reported", facts_with(as_reported), engine0, []),
    ("Q4 2012 net sales before the contract accrual (-9.8%)", facts_with(sales_adjusted), engine0, []),
    ("2012 diluted shares as the 10-K prints them (353.3M, no dilution in a loss year)", facts_with(basic_shares), engine0, []),
    ("2000 and 2001 as reported ($4.44, $4.59 before the split)", facts_with(lambda f: set_eps(f, {"2000": 4.44, "2001": 4.59})), engine0, []),
    ("2011 without the completions charges ($7.29, derived: $189M at the year's tax rate)", facts_with(lambda f: set_eps(f, {"2011": 7.29})), engine0, []),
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
