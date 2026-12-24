#!/usr/bin/env python3
"""How far each TXN 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/txn/sens_txn.py SCRATCH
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


def start(f, y0):
    """The history from y0 and the P/E window from its first day."""
    for h in f["history_vintages"]:
        h["pe_window_start"] = f"{y0}-01-01"
        for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
            h[k] = {y: v for y, v in h[k].items() if int(y) >= y0}


# the ten years to the latest with 2001 and 2002 as gaps: continuing operations as the FY2000 to FY2003 reports print them (with the business sold in 2006)
OLD = {"1998": (0.26, 8.875, 1711.145), "1999": (0.83, 9.759, 1749.659), "2000": (1.73, 11.875, 1791.63), "2001": (None, 8.201, 1734.506), "2002": (None, 7.509, 1733.343)}


def gaps(f):
    """The losses of 2001 and 2002 leave only themselves: 1998-2000 stay in the history and the window opens ten years back (from 1998)."""
    for h in f["history_vintages"]:
        n = max(int(y) for y in h["eps_normalized"])
        old = {y: v for y, v in OLD.items() if int(y) > n - 10}
        h["pe_window_start"] = "1998-01-01"
        h["eps_excluded"] = {y: "a loss" for y, v in old.items() if v[0] is None}
        h["eps_normalized"] = {**{y: v[0] for y, v in old.items() if v[0]}, **h["eps_normalized"]}
        h["revenue_usd_b"] = {**{y: v[1] for y, v in old.items()}, **h["revenue_usd_b"]}
        h["diluted_shares_m"] = {**{y: v[2] for y, v in old.items()}, **h["diluted_shares_m"]}


def reported_margin(f):
    """The operating margin as reported, restructuring charges included."""
    for p in f["prints"]:
        r = p["raw"]
        r["op_adj_m"] = r["op_income_m"]
        om, om0 = r["op_adj_m"] / r["sales_m"] * 100, r["op_adj_prior_m"] / r["sales_prior_m"] * 100
        p.update(op_margin=round(om + 0.0, 2), op_margin_bp=round((om - om0) * 100 + 0.0, 1))


def eps_of(y, e):
    def fn(f):
        for h in f["history_vintages"]:
            if y in h["eps_normalized"]:
                h["eps_normalized"][y] = e
        for p in f["prints"]:
            if str(p.get("fy_actual", {}).get("fy")) == y:
                p["fy_actual"]["eps_normalized"] = e
    return fn


def planned(f):
    """The dividend from the day it is planned."""
    f["notes"] = [n for n in f["notes"] if n["topic"] != "dividend"]
    for d, (s, i) in zip(f["dividends"][1:], (("2007-09-21", "TI16"), ("2008-09-22", "TI27"), ("2009-09-18", "TI39"))):
        d.update(published=s, source=i)


# the last four quarters' EPS from continuing operations as reported, by the latest print
E4 = [0.45, 0.35, 0.42, 0.52, 0.54, 0.49, 0.44, 0.43, 0.08, 0.01, 0.20, 0.42]          # Q4 FY06 .. Q3 FY09
A4 = [0.45, 0.35, 0.42, 0.52, 0.54, 0.49, 0.44, 0.43, 0.21, 0.07, 0.25, 0.42]          # the same without restructuring charges where a release gives it
LQ = ["Q3 FY07", "Q4 FY07", "Q1 FY08", "Q2 FY08", "Q3 FY08", "Q4 FY08", "Q1 FY09", "Q2 FY09", "Q3 FY09"]
TTM, TTA = ({q: round(sum(e[i:i + 4]), 2) for i, q in enumerate(LQ)} for e in (E4, A4))
for q, i in zip(LQ, range(3, 12)):
    p_ = next(p for p in facts0["prints"] if p["quarter"] == q)
    assert (p_["eps_gaap"], p_["eps_q"]) == (E4[i], A4[i]), q
ttm = lambda t: [("    eps_now = eps_hist[last_fy]\n", f"    eps_now = {t!r}[latest['quarter']]\n")]
NOBB = [("BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0", "BUYBACK           = 0.0")]
sig = lambda v: [(f'float(LATEST["{k}"]), {b}', f"{v if b == 'True' else -v}, {b}") for k, b in (("sales_pct", "True"), ("gross_margin_bp", "True"), ("opex_gap_pp", "False"))] + [
    ('None if LATEST["inventory_gap_pp"] is None else float(LATEST["inventory_gap_pp"]), False', f"{-v}, False"), ('else float(LATEST["op_margin_bp"]), True', f"else {v}, True")]
W = lambda n: [("d > minus_years(as_of, 10) and", f"d > minus_years(as_of, {n}) and")]
V = [
    ("main", facts0, engine0, [], None),
    ("BULL and XBULL growth at BASE's rate", facts0, sub(engine0, [("_CAGR_ALL if _CAGR_ALL is not None else -math.inf,", "-math.inf,"), ("max(_RUNS) if _RUNS else -math.inf,", "-math.inf,")]), [], None),
    ("the losses of 2001 and 2002 as gaps, 1998-2000 kept", facts_with(gaps), engine0, [], None),
    ("the history and the window from 2004", facts_with(lambda f: start(f, 2004)), engine0, [], None),
    ("a three-year P/E window", facts0, engine0, W(3), None),
    ("a two-year P/E window", facts0, engine0, W(2), None),
    ("the last four quarters' EPS as current-year EPS", facts0, engine0, ttm(TTM), None),
    ("the same without restructuring charges", facts0, engine0, ttm(TTA), None),
    ("2008 at $1.58, its quarters without restructuring charges", facts_with(eps_of("2008", 1.58)), engine0, [], None),
    ("2003 at $0.40, without the Micron stock", facts_with(eps_of("2003", 0.40)), engine0, [], None),
    ("the operating margin as reported", facts_with(reported_margin), engine0, [], None),
    ("the mid-quarter updates left out", facts_with(lambda f: f.update(guides=[g for g in f["guides"] if "8-K" not in g["doc"]])), engine0, [], None),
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
