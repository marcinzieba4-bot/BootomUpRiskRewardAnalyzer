#!/usr/bin/env python3
"""How far each MRVL 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/mrvl/sens_mrvl.py SCRATCH
"""
import contextlib
import copy
import io
import json
import math
import os
import runpy
import shutil
import sys
import types
from collections import Counter
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
import build_mrvl as B  # noqa: E402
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
        mod = types.ModuleType("build_mrvl_variant")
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


def eps_of(f, y, e):
    """A loss year brought back into the EPS history at the given figure, in every vintage and Q4 print that reports it."""
    for h in f["history_vintages"]:
        if str(y) in h["eps_excluded"]:
            del h["eps_excluded"][str(y)]
            h["eps_normalized"] = dict(sorted({**h["eps_normalized"], str(y): e}.items()))
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and a["fy"] == y:
            a["eps_normalized"] = e
            a.pop("excluded_note", None)


def non_gaap(f):
    """FY2007-FY2009 at the company's non-GAAP $0.56, $0.44 and $0.76, which also leave out stock-based compensation and amortization."""
    for y, e in ((2007, 0.56), (2008, 0.44)):
        eps_of(f, y, e)
    for h in f["history_vintages"]:
        if "2009" in h["eps_normalized"]:
            h["eps_normalized"]["2009"] = 0.76
    for p in f["prints"]:
        if p.get("fy_actual", {}).get("fy") == 2009:
            p["fy_actual"]["eps_normalized"] = 0.76


def no_numbers(f, which=None):
    f["guides"] = [g for g in f["guides"] if "words" in g or (which and g["source"] != which)]


def thresholds(first):
    """Rule T from the fiscal year 'first' on: the fact sheet's values cut and the engine's lines with them."""
    f = copy.deepcopy(facts0)
    out = {}
    for k, r in f["rule_t"].items():
        r["values"] = {y: v for y, v in r["values"].items() if int(y) >= first}
        r["raw"] = {y: v for y, v in r["raw"].items() if int(y) >= first}
        v, unit, low = sorted(r["values"].values()), r["unit"], r["lower_is_better"]
        n = len(v)
        med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        worst, best = (v[-1], v[0]) if low else (v[0], v[-1])
        out[k] = tuple(math.floor(x / unit + 0.5) * unit for x in (2 * worst - med, worst, med, best))
        r["thresholds"] = dict(zip(("BEAR", "BASE", "BULL", "XBULL"), out[k]))
    line = lambda t: ", ".join(str(float(x)) for x in t)
    pairs = [(line(B.ENGINE_THRESHOLDS[k]), line(t)) for k, t in out.items()]
    i, j = (lambda t: (t.index("ENGINE_THRESHOLDS = {"), t.index("RULE_T_KEYS")))(open(B.__file__, encoding="utf-8").read())
    return f, sub(engine0, pairs), [(open(B.__file__, encoding="utf-8").read()[i:j], f"ENGINE_THRESHOLDS = {out!r}\n")], out


# the last four quarters' GAAP EPS by the latest print, as the releases print them; negative or zero until the Q2 FY09 print
TTM = {"Q3 FY08": None, "Q4 FY08": None, "Q1 FY09": None, "Q2 FY09": 0.21, "Q3 FY09": 0.33, "Q4 FY09": 0.22, "Q1 FY10": 0.05, "Q2 FY10": None, "Q3 FY10": 0.11}
assert all(v is None or round(sum(e), 2) == v for v, e in ((TTM["Q2 FY09"], (.11, .11, 0, -.01)), (TTM["Q3 FY09"], (.11, .11, .11, 0)), (TTM["Q4 FY09"], (-.11, .11, .11, .11)), (TTM["Q3 FY10"], (.31, .09, -.18, -.11))))
TTM_PAIR = [("    eps_now = eps_hist[last_fy]\n", f"    eps_now = {TTM!r}.get(latest['quarter']) or eps_hist[last_fy]\n    if latest['quarter'] == 'Q1 FY10' and latest['eps_q'] == -0.18:\n        eps_now = eps_hist[last_fy]\n")]
sig = lambda v: [(f'float(LATEST["{k}"]), {b}', f"{v if b == 'True' else -v}, {b}") for k, b in (("sales_pct", "True"), ("gross_margin_bp", "True"), ("opex_gap_pp", "False"), ("inventory_gap_pp", "False"))] + [
    ('else float(LATEST["op_margin_bp"]), True', f"else {v}, True")]
BB = [("BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0", "BUYBACK           = 0.0")]
LOW = [("_CAGR_ALL if _CAGR_ALL is not None else -math.inf,", "-math.inf,"), ("max(_RUNS) if _RUNS else -math.inf,", "-math.inf,")]
RT0, RT1 = thresholds(2001), thresholds(2002)
V = [
    ("main", facts0, engine0, [], None),
    ("FY2007 at $0.09, its loss before the accounting change without the $77.8M research charge", facts_with(lambda f: eps_of(f, 2007, 0.09)), engine0, [], None),
    ("the company's non-GAAP EPS for FY2007-FY2009 (FY2005-FY2006 at GAAP)", facts_with(non_gaap), engine0, [], None),
    ("the last four quarters' EPS as current-year EPS while positive", facts0, engine0, TTM_PAIR, None),
    ("FY2005 out of the history and the window", facts_with(lambda f: start(f, 2006)), engine0, [], None),
    ("a three-year P/E window", facts0, engine0, [("d > minus_years(as_of, 10) and", "d > minus_years(as_of, 3) and")], None),
    ("the estimate of 2008-11-03 left out", facts_with(lambda f: no_numbers(f, "MV18")), engine0, [], None),
    ("no numeric guide on any date", facts_with(no_numbers), engine0, [], None),
    ("Q1 FY10 without the legal settlement of June 2009", facts_with(lambda f: f["print_revisions"].clear()), engine0, [], None),
    ("no net buyback in BASE", facts0, sub(engine0, BB), [], None),
    ("BULL and XBULL growth at BASE's rate", facts0, sub(engine0, LOW), [], None),
    (f"rule T from FY2001 {RT0[3]}", RT0[0], RT0[1], RT0[2], None),
    (f"rule T from FY2002 {RT1[3]}", RT1[0], RT1[1], RT1[2], None),
    ("every data signal at BEAR", facts0, sub(engine0, sig(-999999.0)), [], None),
    ("every data signal at XBULL", facts0, sub(engine0, sig(999999.0)), [], None),
]
if __name__ == "__main__":
    with Pool(min(4, os.cpu_count() or 1)) as pool:
        R = dict(pool.map(run, V, chunksize=1))
    base = R["main"]
    print("main:", dict(Counter(x[0] for x in base.values())), dict(Counter(x[1] for x in base.values())))
    for name, *_ in V[1:]:
        r = R[name]
        ch = [d for d in dates if r[d][0] != base[d][0]]
        print(f"{name}: {len(ch)} classes {dict(Counter(f'{base[d][0]}->{r[d][0]}' for d in ch))} {ch[0] + '..' + ch[-1] if ch else ''}; "
              f"{sum(r[d][1] != base[d][1] for d in dates)} tiers")
