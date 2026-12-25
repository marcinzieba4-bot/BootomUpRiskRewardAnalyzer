#!/usr/bin/env python3
"""How far each GLW 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/glw/sens_glw.py SCRATCH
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
import build_glw as B  # noqa: E402
import retro_tool as T  # noqa: E402

OUT = sys.argv[1]
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
dates = B.weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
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
        mod = types.ModuleType("build_glw_variant")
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


def history(eps, y0):
    """The EPS history as given (year -> EPS, None to leave a year out) from y0, with the P/E window from its first day; sales and shares as the 10-Ks report them."""
    REV = {"2003": (3.09, 1274.0), "2004": (3.854, 1386.0), "2005": (4.579, 1535.0)}

    def fn(f):
        for h in f["history_vintages"]:
            n = max(int(y) for y in [*h["eps_normalized"], *h["eps_excluded"]])
            h["pe_window_start"] = f"{y0}-01-01"
            h["eps_normalized"] = {str(y): eps[y] for y in range(y0, n + 1) if eps.get(y) is not None}
            h["eps_excluded"] = {} if eps.get(2008) is not None else h["eps_excluded"]
            for k, j in (("revenue_usd_b", 0), ("diluted_shares_m", 1)):
                h[k] = {**{str(y): REV[str(y)][j] for y in range(y0, 2006)}, **h[k]}
        for p in f["prints"]:
            a = p.get("fy_actual")
            if a and eps.get(a["fy"]) is not None:
                a["eps_normalized"] = eps[a["fy"]]
                a.pop("excluded_note", None)
    return fn


GAAP = {2004: None, 2005: 0.38, 2006: 1.16, 2007: 1.34, 2008: None}
OWN = {2003: 0.10, 2004: 0.45, 2005: 0.86, 2006: 1.12, 2007: 1.41, 2008: 1.53}          # excluding special items, as the Q4 releases of 2004 to 2008 print them (2002 is a loss on that basis too)
# the last four quarters' EPS by the latest print: as reported, and excluding special items
E4 = [0.41, 0.20, 0.30, 0.38, 0.45, 0.64, 2.01, 0.49, 0.16, 0.01, 0.39, 0.41]          # Q4 FY06 .. Q3 FY09
A4 = [0.31, 0.28, 0.34, 0.38, 0.40, 0.44, 0.49, 0.46, 0.13, 0.10, 0.39, 0.42]
LQ = ["Q3 FY07", "Q4 FY07", "Q1 FY08", "Q2 FY08", "Q3 FY08", "Q4 FY08", "Q1 FY09", "Q2 FY09", "Q3 FY09"]
TTM, TTA = ({q: round(sum(e[i:i + 4]), 2) for i, q in enumerate(LQ)} for e in (E4, A4))
for q, i in zip(LQ, range(3, 12)):
    p_ = next(p for p in facts0["prints"] if p["quarter"] == q)
    assert p_["eps_gaap"] == E4[i] and p_["eps_note"].endswith(f"is ${A4[i]:.2f}"), q
EN = "    eps_now = eps_hist[last_fy]\n"
ttm = lambda t: [(EN, f"    eps_now = {t!r}[latest['quarter']]\n")]
GUIDE07 = [(EN, "    eps_now = 1.39 if cur_fy == 2007 else eps_hist[last_fy]\n")]
KEEP08 = [("    window = [d for d in window if fy(d) not in excluded]\n", "    eps = {**{y: eps_hist[max(eps_hist)] for y in excluded}, **eps}\n")]
NOBB = [("BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0", "BUYBACK           = 0.0")]
sig = lambda v: [(f'float(LATEST["{k}"]), {b}', f"{v if b == 'True' else -v}, {b}") for k, b in (("sales_pct", "True"), ("gross_margin_bp", "True"), ("opex_gap_pp", "False"))] + [
    ('None if LATEST["inventory_gap_pp"] is None else float(LATEST["inventory_gap_pp"]), False', f"{-v}, False"), ('else float(LATEST["op_margin_bp"]), True', f"else {v}, True")]
V = [
    ("main", facts0, engine0, [], None),
    ("the company's EPS excluding special items: 2003-2008, the window from 2003", facts_with(history(OWN, 2003)), engine0, [], None),
    ("the same, with the EPS guide for 2007 ($1.38-1.40) as current-year EPS", facts_with(history(OWN, 2003)), engine0, GUIDE07, None),
    ("2005 kept at $0.38, the window from 2005", facts_with(history(GAAP, 2005)), engine0, [], None),
    ("2008 kept at $3.32", facts_with(history({**GAAP, 2008: 3.32}, 2006)), engine0, [], None),
    ("2008 at the company's $1.53", facts_with(history({**GAAP, 2008: 1.53}, 2006)), engine0, [], None),
    ("2008 out, its days kept in the window at $1.34", facts0, engine0, KEEP08, None),
    ("the EPS guide for 2007 before special items as current-year EPS", facts0, engine0, GUIDE07, None),
    ("the last four quarters' EPS as current-year EPS", facts0, engine0, ttm(TTM), None),
    ("the same excluding special items", facts0, engine0, ttm(TTA), None),
    ("BULL and XBULL growth at BASE's rate", facts0, sub(engine0, [("_CAGR_ALL if _CAGR_ALL is not None else -math.inf,", "-math.inf,"), ("max(_RUNS) if _RUNS else -math.inf,", "-math.inf,")]), [], None),
    ("the update of November 2007 left out", facts_with(lambda f: f.update(guides=[g for g in f["guides"] if "8-K" not in g["doc"]])), engine0, [], None),
    ("no revenue guide used", facts_with(lambda f: f.update(guides=[])), engine0, [], None),
    ("growth as reported, currency left in", facts_with(lambda f: f.update(fx_effects=[])), engine0, [], None),
    ("no net buyback in BASE", facts0, sub(engine0, NOBB), [], None),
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
