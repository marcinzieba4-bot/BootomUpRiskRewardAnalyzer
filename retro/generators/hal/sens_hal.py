#!/usr/bin/env python3
"""How far each HAL 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/hal/sens_hal.py SCRATCH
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
import build_hal as B  # noqa: E402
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
        mod = types.ModuleType("build_hal_variant")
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


def set_eps(f, y, v):
    for h in f["history_vintages"]:
        if y in h["eps_normalized"]:
            h["eps_normalized"][y] = v
            h["eps_detail"][y]["printed"] = v * h["eps_detail"][y]["divided_by"]
    for p in f["prints"]:
        if str(p.get("fy_actual", {}).get("fy")) == y:
            p["fy_actual"]["eps_normalized"] = v


def start(f, y0):
    """The history and the P/E window from y0 (the exclusion of the years before it)."""
    for h in f["history_vintages"]:
        h["pe_window_start"] = f"{y0}-01-01"
        for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "eps_detail", "shares_detail"):
            h[k] = {y: v for y, v in h[k].items() if int(y) >= y0}


def restated(f, y, k, v):
    for p in f["prints"]:
        if y in p.get("restates", {}):
            p["restates"][y][k] = v


def without(f, y):
    """No restatement of the year: the 10-K's figure stands until the next 10-K."""
    for p in f["prints"]:
        if y in p.get("restates", {}):
            del p["restates"][y]
            if not p["restates"]:
                for k in ("restates", "restates_note", "restates_vintage"):
                    p.pop(k, None)


def with_1998(f):
    """1998 at the company's $1.67 before special charges, on net income with the equipment group, and 1997 at $0.755; the window from 1998."""
    for h in f["history_vintages"]:
        h["pe_window_start"] = "1998-01-01"
        first = min(h["eps_normalized"])
        if first == "1999" and max(h["eps_normalized"]) < "2008":
            for y, e, r, s in (("1998", 0.835, 14.504, 878.0),):
                h["eps_normalized"] = {y: e, **h["eps_normalized"]}
                h["revenue_usd_b"] = {y: r, **h["revenue_usd_b"]}
                h["diluted_shares_m"] = {y: s, **h["diluted_shares_m"]}


q = {p["quarter"]: p["eps_q"] for p in facts0["prints"]}
q.update({"Q4 2006": 0.61, "Q1 2007": 0.52})                 # the year-ago columns of the Q4 2007 and Q1 2008 releases
QS = ["Q4 2006", "Q1 2007", "Q2 2007", "Q3 2007", "Q4 2007", "Q1 2008", "Q2 2008", "Q3 2008", "Q4 2008", "Q1 2009", "Q2 2009", "Q3 2009"]
TTM = {QS[i]: round(sum(q[x] for x in QS[i - 3:i + 1]), 2) for i in range(3, len(QS))}
sig = lambda v: [(f'float(LATEST["{k}"])', v) for k in ("na_pct", "intl_pct", "sales_pct", "seg_margin_bp", "op_margin_bp")]
INTL20 = [("    fwd = [latest[\"sales_pct\"]] * 2\n", "    fwd = [20.0 if \"target_quote\" in latest else latest[\"sales_pct\"]] * 2\n")]
V = [
    ("main", facts0, engine0, [], None),
    ("2002 excluded: the history and the window from 2003", facts_with(lambda f: start(f, 2003)), engine0, [], None),
    ("1998 at the company's $1.67 before special charges (0.835 after the split), with the equipment group", facts_with(with_1998), engine0, [], None),
    ("the history and the window from 2004", facts_with(lambda f: start(f, 2004)), engine0, [], None),
    ("FY2008 at the 10-K's $2.17 throughout 2009", facts_with(lambda f: without(f, "2008")), engine0, [], None),
    ("FY2006 at $2.07 without KBR on the first dates", facts_with(lambda f: [set_eps(f, "2006", 2.07)]), engine0, [], None),
    ("the last four quarters' EPS as current-year EPS", facts0, engine0, [("    eps_now = eps_hist[last_fy]\n", f"    eps_now = {TTM!r}[latest['quarter']]\n")], None),
    ("a five-year P/E window", facts0, engine0, [("d > minus_years(as_of, 10) and", "d > minus_years(as_of, 5) and")], None),
    ("a three-year P/E window", facts0, engine0, [("d > minus_years(as_of, 10) and", "d > minus_years(as_of, 3) and")], None),
    ("BASE at the 20% target for revenue outside North America where a release states it", facts0, engine0, INTL20, None),
    ("no net buyback in BASE", facts0, sub(engine0, [("BUYBACK           = _cagr(SHARES_HIST[max(SHARES_HIST)], SHARES_HIST[min(SHARES_HIST)], max(SHARES_HIST) - min(SHARES_HIST))", "BUYBACK           = 0.0")]), [], None),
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
