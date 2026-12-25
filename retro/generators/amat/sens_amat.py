#!/usr/bin/env python3
"""How far each AMAT 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/amat/sens_amat.py SCRATCH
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
import build_amat as B  # noqa: E402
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
        mod = types.ModuleType("build_amat_variant")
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


def start(f, y0):
    """The history from y0 and the P/E window from the day after the year before it ended."""
    for h in f["history_vintages"]:
        h["pe_window_start"] = (B.fiscal_year_end(y0 - 1) + B.dt.timedelta(1)).isoformat()
        for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
            h[k] = {y: v for y, v in h[k].items() if int(y) >= y0}


def each_eps(f, eps, last_full=True):
    """Put these years' EPS in every vintage that holds them, and in the Q4 releases' full-year actuals."""
    for h in f["history_vintages"]:
        h["eps_normalized"].update({y: v for y, v in eps.items() if y in h["eps_normalized"]})
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and str(a["fy"]) in eps and a["eps_normalized"] is not None:
            a["eps_normalized"] = eps[str(a["fy"])]


def fy03_gap(f):
    """U.S. GAAP throughout: FY2003's loss leaves the history alone, the years before it stay."""
    each_eps(f, {"2002": 0.16, "2004": 0.78})
    for h in f["history_vintages"]:
        del h["eps_normalized"]["2003"]
        h["eps_excluded"] = {**h["eps_excluded"], "2003": "a loss under U.S. GAAP"}


def fy03_loss(f):
    """U.S. GAAP throughout: FY2003's loss takes the years before it (the PFE 2003, MU and LRCX rule)."""
    each_eps(f, {"2004": 0.78})
    start(f, 2004)


def fy09_in(f):
    """FY2009 at the company's $0.03, which also leaves out stock compensation and amortization."""
    for h in f["history_vintages"]:
        if h["eps_excluded"]:
            h.update(eps_excluded={}, eps_normalized={**h["eps_normalized"], "2009": 0.03})
    for p in f["prints"]:
        if p.get("fy_actual", {}).get("fy") == 2009:
            p["fy_actual"]["eps_normalized"] = 0.03
            del p["fy_actual"]["excluded_note"]


def guide_of(f, quarter):
    return next(g for g in f["guides"] if g["quarter"] == quarter and "yoy_pct" in g)


def drop(f, *quarters):
    f["guides"] = [g for g in f["guides"] if not (g["quarter"] in quarters and "yoy_pct" in g)]


def call_targets(f):
    """The targets of the November 12, 2008 call (net sales down 25 to 35 percent on the quarter before), known only from the 8-K of 2009-02-02, from the results on."""
    g = copy.deepcopy(guide_of(f, "Q1 FY09"))
    prev = next(p for p in f["prints"] if p["quarter"] == "Q4 FY08")
    lv = [round(prev["raw"]["sales_k"] * (1 + x / 100)) for x in (-35, -25)]
    del g["level_stated"]
    g.update(published=prev["published"], source=prev["source"], doc="call", seq_stated=True, seq_pct=[-35, -25], level_k=lv, prev_label="Q4 FY08", prev_sales_k=prev["raw"]["sales_k"],
             yoy_pct=[round((x / g["prior_sales_k"] - 1) * 100 + 0.0, 1) for x in lv])
    f["guides"].insert(0, g)


def thirty(f):
    """The release's "more than 30 percent" for fiscal 2010 read as +30%, in place of the next quarter's range."""
    g = guide_of(f, "Q1 FY10")
    lv = round(g["prior_sales_k"] * 1.3)
    del g["seq_stated"], g["seq_pct"]
    g.update(level_stated=True, level_k=[lv, lv], yoy_pct=[round((lv / g["prior_sales_k"] - 1) * 100 + 0.0, 1)] * 2)


# the last four quarters' EPS under U.S. GAAP by the latest print, while positive (the sum is zero with the April 2009 quarter)
_q = {"Q1 FY07": 0.29, "Q2 FY07": 0.29, **{p["quarter"]: p["eps_q"] for p in facts0["prints"]}}
_k = list(_q)
TTM = {_k[i]: round(sum(_q[x] for x in _k[i - 3:i + 1]), 2) for i in range(3, len(_k))}
TTM = {k: v for k, v in TTM.items() if v > 0 and k in ("Q4 FY07", "Q1 FY08", "Q2 FY08", "Q3 FY08", "Q4 FY08", "Q1 FY09")}
TTM_PAIR = [("    eps_now = eps_hist[last_fy]\n", f"    eps_now = {TTM!r}.get(latest['quarter'], eps_hist[last_fy])\n")]
sig = lambda v: [(f'float(LATEST["{k}"]), {b}', f"{v if b == 'True' else -v}, {b}") for k, b in (("sales_pct", "True"), ("gross_margin_bp", "True"), ("opex_gap_pp", "False"))] + [
    ('None if LATEST["inventory_gap_pp"] is None else float(LATEST["inventory_gap_pp"]), False', f"{-v}, False"), ('else float(LATEST["op_margin_bp"]), True', f"else {v}, True")]
V = [
    ("main", facts0, engine0, [], None),
    ("U.S. GAAP throughout: FY2003's loss takes the years before it, the history from FY2004", facts_with(fy03_loss), engine0, [], None),
    ("U.S. GAAP throughout: FY2003's loss a gap, FY1998-FY2002 kept", facts_with(fy03_gap), engine0, [], None),
    ("FY2002 and FY2004 under U.S. GAAP, FY2003 at $0.13", facts_with(lambda f: each_eps(f, {"2002": 0.16, "2004": 0.78})), engine0, [], None),
    ("FY2001 at $0.55, without its printed $0.09 of one-off items", facts_with(lambda f: each_eps(f, {"2001": 0.55})), engine0, [], None),
    ("FY2006-FY2008 at the company's non-GAAP $1.15, $1.33 and $0.87", facts_with(lambda f: each_eps(f, {"2006": 1.15, "2007": 1.33, "2008": 0.87})), engine0, [], None),
    ("FY2009 at the company's $0.03 (from 2009-11-13)", facts_with(fy09_in), engine0, [], None),
    ("the last four quarters' EPS as current-year EPS while positive (to 2009-05-08)", facts0, engine0, TTM_PAIR, None),
    ("the history and the window from FY2002", facts_with(lambda f: start(f, 2002)), engine0, [], None),
    ("the window from FY2002, the history as it is", facts_with(lambda f: [h.update(pe_window_start="2001-10-29") for h in f["history_vintages"]]), engine0, [], None),
    ("a five-year P/E window", facts0, engine0, [("d > minus_years(as_of, 10) and", "d > minus_years(as_of, 5) and")], None),
    ("a three-year P/E window", facts0, engine0, [("d > minus_years(as_of, 10) and", "d > minus_years(as_of, 3) and")], None),
    ("a two-year P/E window", facts0, engine0, [("d > minus_years(as_of, 10) and", "d > minus_years(as_of, 2) and")], None),
    ("the preliminary figure of 2009-02-02 left out", facts_with(lambda f: drop(f, "Q1 FY09")), engine0, [], None),
    ("the targets of the November 2008 call from the results on", facts_with(call_targets), engine0, [], None),
    ("the transcript's Q1 FY10 range left out", facts_with(lambda f: drop(f, "Q1 FY10")), engine0, [], None),
    ("'more than 30 percent' for fiscal 2010 read as +30%", facts_with(thirty), engine0, [], None),
    ("no net buyback in BASE", facts0, sub(engine0, [("BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0", "BUYBACK           = 0.0")]), [], None),
    ("BULL and XBULL growth at BASE's rate", facts0, sub(engine0, [("_CAGR_ALL if _CAGR_ALL is not None else -math.inf,", "-math.inf,"), ("max(_RUNS) if _RUNS else -math.inf,", "-math.inf,")]), [], None),
    ("every data signal at BEAR", facts0, sub(engine0, sig(-9999.0)), [], None),
    ("every data signal at XBULL", facts0, sub(engine0, sig(9999.0)), [], None),
]
if __name__ == "__main__":
    print("last four quarters' EPS:", TTM)
    with Pool(min(4, os.cpu_count() or 1)) as pool:
        R = dict(pool.map(run, V, chunksize=1))
    base = R["main"]
    print("main:", dict(Counter(x[0] for x in base.values())), dict(Counter(x[1] for x in base.values())))
    for name, *_ in V[1:]:
        r = R[name]
        ch = [d for d in dates if r[d][0] != base[d][0]]
        print(f"{name}: {len(ch)} classes {dict(Counter(f'{base[d][0]}->{r[d][0]}' for d in ch))} {ch[0] + '..' + ch[-1] if ch else ''}; "
              f"{sum(r[d][1] != base[d][1] for d in dates)} tiers")
