#!/usr/bin/env python3
"""How far each ORCL 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/orcl/sens_orcl.py SCRATCH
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
import build_orcl as B  # noqa: E402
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
        mod = types.ModuleType("build_orcl_variant")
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


def window(f, y0, early=()):
    """The history from fiscal y0 and the P/E window from its first day; 'early' adds years the exclusion of fiscal 2000 leaves out."""
    for h in f["history_vintages"]:
        last = max(int(y) for y in h["eps_normalized"])
        h["pe_window_start"] = f"{y0 - 1}-06-01"
        for y, e, r, n in early:
            if int(y) > last - 10:
                for k, v in (("eps_normalized", e), ("revenue_usd_b", r), ("diluted_shares_m", n)):
                    if v is not None:
                        h[k] = dict(sorted({**h[k], y: v}.items()))
        for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
            h[k] = {y: v for y, v in h[k].items() if int(y) >= y0}


# fiscal 1998-2000 on today's share basis: EPS and revenue from the five-year tables of the FY2002-FY2004 10-Ks, diluted shares from the FY2000 and FY2001 10-Ks
E98, E99, E00 = ("1998", 0.14, 7.233, 5998.352), ("1999", 0.22, 8.939, 5936.9), ("2000", 1.05, 10.231, 5996.0)
NO00 = [("    window = [d for d in days if d > minus_years(as_of, 10)", "    window = [d for d in days if fiscal_year(d) != 2000 and d > minus_years(as_of, 10)")]
Q = {"Q3 FY07": 0.20, "Q4 FY07": 0.31, "Q2 FY07": 0.18, **{p["quarter"]: p["eps_q"] for p in facts0["prints"]}}
QS = ["Q2 FY07", "Q3 FY07", "Q4 FY07"] + [p["quarter"] for p in facts0["prints"]]
TTM = {QS[i]: round(sum(Q[x] for x in QS[i - 3:i + 1]), 2) for i in range(3, len(QS))}
NG = {2007: 1.01, 2008: 1.30, 2009: 1.44}      # the releases' full-year non-GAAP EPS
SIG = ("lic_pct", "sup_pct", "sales_pct", "def_pct", "op_margin_bp")
sig = lambda v: [(f'float(LATEST["{k}"])', v) for k in SIG]
CC = [(f'"lic_pct", "sup_pct", "def_pct", "op_margin", "op_margin_bp",\n', f'"lic_pct", "sup_pct", "def_pct", "op_margin", "op_margin_bp", "lic_cc_pct", "sup_cc_pct",\n')]
CCE = [('float(LATEST["lic_pct"])', 'float(LATEST["lic_cc_pct"])'), ('float(LATEST["sup_pct"])', 'float(LATEST["sup_cc_pct"])'), ('float(LATEST["sales_pct"])', 'float(LATEST["sales_cc_pct"])')]
EPSNOW = "    eps_now = eps_hist[last_fy]\n"
V = [
    ("main", facts0, engine0, [], None),
    ("fiscal 2000 alone left out: history and window from fiscal 1998", facts_with(lambda f: window(f, 1998, (E98, E99, ("2000", None) + E00[2:]))), engine0, NO00, None),
    ("fiscal 2000 kept at $1.05, history from fiscal 1998", facts_with(lambda f: window(f, 1998, (E98, E99, E00))), engine0, [], None),
    ("history and window from fiscal 2002", facts_with(lambda f: window(f, 2002)), engine0, [], None),
    ("history and window from fiscal 2003", facts_with(lambda f: window(f, 2003)), engine0, [], None),
    ("a five-year P/E window", facts0, engine0, [("d > minus_years(as_of, 10) and", "d > minus_years(as_of, 5) and")], None),
    ("BASE on revenue growth in US dollars", facts0, engine0, [('fwd = [latest["sales_cc_pct"]] * 2', 'fwd = [latest["sales_pct"]] * 2')], None),
    ("the last four quarters' EPS as current-year EPS", facts0, engine0, [(EPSNOW, f"    eps_now = {TTM!r}[latest['quarter']]\n")], None),
    ("the last year's non-GAAP EPS as current-year EPS, GAAP history", facts0, engine0, [(EPSNOW, f"    eps_now = {NG!r}[last_fy]\n")], None),
    ("no net buyback in BASE", facts0, sub(engine0, [("BUYBACK           = _cagr(SHARES_HIST[max(SHARES_HIST)], SHARES_HIST[min(SHARES_HIST)], max(SHARES_HIST) - min(SHARES_HIST))", "BUYBACK           = 0.0")]), [], None),
    ("license, support and revenue signals in constant currency", facts0, sub(engine0, CCE), CC, None),
    ("every data signal at BEAR", facts0, sub(engine0, sig("-9999.0")), [], None),
    ("every data signal at XBULL", facts0, sub(engine0, sig("9999.0")), [], None),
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
