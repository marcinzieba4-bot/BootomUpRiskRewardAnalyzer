#!/usr/bin/env python3
"""How far each TXN 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/txn/sens_txn_2018.py SCRATCH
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
import build_txn as B  # noqa: E402
import retro_tool as T  # noqa: E402

OUT = sys.argv[1]
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
dates = B.weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def sub(text, pairs):
    for old, new in pairs:
        assert text.count(old) == 1, old
        text = text.replace(old, new)
    return text


def run(v):
    name, facts, eng, pairs, prices = v
    out = os.path.join(OUT, "".join(c if c.isalnum() else "_" for c in name)[:60])
    shutil.rmtree(out, ignore_errors=True)
    mod = B
    if pairs:
        mod = types.ModuleType("build_txn_variant")
        mod.__file__ = B.__file__
        exec(compile(sub(open(B.__file__, encoding="utf-8").read(), pairs), B.__file__, "exec"), mod.__dict__)
    res = {}
    for d in dates:
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            mod.build(d, facts, prices or raw, spx, eng, out)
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


def eps_of(y, e):
    def fn(f):
        for h in f["history_vintages"]:
            if y in h["eps_normalized"]:
                h["eps_normalized"][y] = e
        for p in f["prints"]:
            if str(p.get("fy_actual", {}).get("fy")) == y:
                p["fy_actual"]["eps_normalized"] = e
    return fn


def years(m):
    return lambda f: [eps_of(y, e)(f) for y, e in m.items()]


def margins(f):
    """The operating margin of both quarters without the lines for restructuring and acquisition charges."""
    for p in f["prints"]:
        if p["published"] < "2017-10-01":
            continue
        r = p["raw"]
        for a, k in (("", ""), ("_prior", "_prior")):
            r[f"op_adj{a}_m"] = r[f"gross_profit{k}_m"] - r[f"rd{k}_m"] - r[f"sga{k}_m"]
        om, om0 = r["op_adj_m"] / r["sales_m"] * 100, r["op_adj_prior_m"] / r["sales_prior_m"] * 100
        p.update(op_margin=round(om + 0.0, 2), op_margin_bp=round((om - om0) * 100 + 0.0, 1))


def planned(f):
    """The dividend from the day it is planned."""
    f["notes"] = [n for n in f["notes"] if n["topic"] != "dividend"]
    new = [("2017-09-22", "TI118", 0.62), ("2018-09-21", "TI125", 0.77), ("2019-09-20", "TI131", 0.90), ("2020-09-18", "TI137", 1.02), ("2021-09-16", "TI144", 1.15)]
    assert all(f["sources"][i]["published"] == s for s, i, _ in new)
    f["dividends"] = [d for d in f["dividends"] if d["published"] < "2017-09-01"] + [{"published": s, "source": i, "quarterly": r, "note": f"${r:.2f} a quarter: planned"} for s, i, r in new]


# the last four quarters' EPS as reported, by the latest print, and the same without the per-share effects that the releases state for items outside their outlooks
P = facts0["prints"]
LQ = [p["quarter"] for p in P if p["published"] >= "2017-10-01"]
i0 = [p["quarter"] for p in P].index(LQ[0])
STATED = {"Q4 FY16": -0.14, "Q1 FY17": -0.08, "Q3 FY17": -0.02, "Q4 FY17": 0.75, "Q1 FY18": -0.14, "Q2 FY18": -0.03, "Q4 FY18": -0.01, "Q1 FY19": -0.04, "Q2 FY19": -0.07, "Q3 FY19": -0.09, "Q4 FY19": -0.01,
          "Q1 FY20": -0.10, "Q2 FY20": -0.33, "Q4 FY20": -0.16, "Q1 FY21": -0.02, "Q2 FY21": -0.06}
TTM = {q: round(sum(p["eps_gaap"] for p in P[i0 + i - 3:i0 + i + 1]), 2) for i, q in enumerate(LQ)}
TTA = {q: round(sum(p["eps_gaap"] + STATED.get(p["quarter"], 0) for p in P[i0 + i - 3:i0 + i + 1]), 2) for i, q in enumerate(LQ)}
# full years: the same effects taken out of each year (to 2016 as in sens_txn_2014.py; 2017 also with the charge alone taken out), and acquisition charges added back at each year's own tax rate (my sums, not the company's)
CLEAN = {"2008": 1.56, "2009": 1.26, "2010": 2.48, "2011": 2.20, "2012": 1.65, "2013": 1.78, "2014": 2.48, "2015": 2.73, "2016": 3.34, "2017": 4.26, "2018": 5.41, "2019": 5.03, "2020": 5.38}
E0 = {str(p["fy"]): p["fy_actual"]["eps_normalized"] for p in P if p.get("fy_actual")}
assert all(round(E0[y] + sum(STATED.get(f"Q{j} FY{y[2:]}", 0) for j in (1, 2, 3, 4)), 2) == CLEAN[y] for y in ("2017", "2018", "2019", "2020"))
ACQ = {"2011": 1.88 + 426 * 0.757 / 1171, "2012": 1.51 + 471 * 0.909 / 1146, "2013": 1.91 + 341 * 0.785 / 1113, "2014": 2.57 + 330 * 0.728 / 1080, "2015": 2.82 + 329 * 0.708 / 1043, "2016": 3.48 + 319 * 0.729 / 1021,
       "2017": 3.61 + 318 * 0.606 / 1012, "2018": 5.59 + 318 * 0.835 / 990, "2019": 5.24 + 288 * 0.876 / 952, "2020": 5.97 + 198 * 0.930 / 933}
ttm = lambda t: [("    eps_now = eps_hist[last_fy]\n", f"    eps_now = {t!r}[latest['quarter']]\n")]
NOBB = [("BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0", "BUYBACK           = 0.0")]
sig = lambda v: [(f'float(LATEST["{k}"]), {b}', f"{v if b == 'True' else -v}, {b}") for k, b in (("sales_pct", "True"), ("gross_margin_bp", "True"), ("opex_gap_pp", "False"))] + [
    ('None if LATEST["inventory_gap_pp"] is None else float(LATEST["inventory_gap_pp"]), False', f"{-v}, False"), ('else float(LATEST["op_margin_bp"]), True', f"else {v}, True")]
W = lambda n: [("d > minus_years(as_of, 10) and", f"d > minus_years(as_of, {n}) and")]
V = [
    ("main", facts0, engine0, [], None),
    ("BULL and XBULL growth at BASE's rate", facts0, sub(engine0, [("_CAGR_ALL if _CAGR_ALL is not None else -math.inf,", "-math.inf,"), ("max(_RUNS) if _RUNS else -math.inf,", "-math.inf,")]), [], None),
    ("a five-year P/E window", facts0, engine0, W(5), None),
    ("a three-year P/E window", facts0, engine0, W(3), None),
    ("a two-year P/E window", facts0, engine0, W(2), None),
    ("the last four quarters' EPS as current-year EPS", facts0, engine0, ttm(TTM), None),
    ("the last four quarters' EPS and a five-year window", facts0, engine0, ttm(TTM) + W(5), None),
    ("the last four quarters' EPS and a three-year window", facts0, engine0, ttm(TTM) + W(3), None),
    ("the same without the items outside the outlooks", facts0, engine0, ttm(TTA), None),
    ("the last four quarters' EPS and a two-year window", facts0, engine0, ttm(TTM) + W(2), None),
    ("full years without the effects stated or shown", facts_with(years(CLEAN)), engine0, [], None),
    ("full years without acquisition charges", facts_with(years({y: round(e, 2) for y, e in ACQ.items()})), engine0, [], None),
    ("the operating margin without charges and gains", facts_with(margins), engine0, [], None),
    ("2017 without the tax charge of its fourth quarter", facts_with(years({"2017": 4.36})), engine0, [], None),
    ("the 8-K of July 17, 2018 left out", facts_with(lambda f: f.update(guides=[g for g in f["guides"] if g["source"] != "TI123"])), engine0, [], None),
    ("the outlook of April 2020 left out", facts_with(lambda f: f.update(guides=[g for g in f["guides"] if g["source"] != "TI135"])), engine0, [], None),
    ("no revenue guide used", facts_with(lambda f: f.update(guides=[])), engine0, [], None),
    ("no net buyback in BASE", facts0, sub(engine0, NOBB), [], None),
    ("the dividend from the day it is planned", facts_with(planned), engine0, [], None),
    ("every data signal at BEAR", facts0, sub(engine0, sig(-99999.0)), [], None),
    ("every data signal at XBULL", facts0, sub(engine0, sig(99999.0)), [], None),
]
if __name__ == "__main__":
    print("last four quarters' EPS:", TTM, TTA)
    with Pool(min(4, os.cpu_count() or 1)) as pool:
        R = dict(pool.map(run, V, chunksize=1))
    base = R["main"]
    print("main:", dict(Counter(x[0] for x in base.values())), dict(Counter(x[1] for x in base.values())))
    for name, *_ in V[1:]:
        r = R[name]
        ch = [d for d in dates if r[d][0] != base[d][0]]
        print(f"{name}: {len(ch)} classes {dict(Counter(f'{base[d][0]}->{r[d][0]}' for d in ch))} {ch[0] + '..' + ch[-1] if ch else ''}; "
              f"{sum(r[d][1] != base[d][1] for d in dates)} tiers")
