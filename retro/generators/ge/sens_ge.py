#!/usr/bin/env python3
"""How far each GE 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/ge/sens_ge.py SCRATCH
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
import build_ge as B  # noqa: E402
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
        mod = types.ModuleType("build_ge_variant")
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
    """The history and the P/E window from y0 (the exclusion of the years before it)."""
    for h in f["history_vintages"]:
        h["pe_window_start"] = f"{y0}-01-01"
        for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "eps_detail", "shares_detail"):
            h[k] = {y: v for y, v in h[k].items() if int(y) >= y0}


def guides(f, fn):
    for g in f["guides"]:
        fn(g)


def add_guide(f, fy, published, source, **kw):
    g = dict(next(x for x in f["guides"] if x["source"] == source), fy=fy, published=published, eps_guide=None, eps_guide_note=None, rev_guide_usd_b=None, note=None)
    g.update(kw)
    f["guides"].append(g)
    f["guides"].sort(key=lambda x: x["published"])


def ttm(f):
    """No guide for the company in 2009: the last four quarters' diluted EPS as each release prints them, instead of FY08's (a guide record per release)."""
    P = f["prints"]
    for i, p in enumerate(P):
        if p["fy"] == 2009:
            v = round(sum(x["eps_q"] for x in P[i - 3:i + 1]), 2)
            add_guide(f, 2009, p["published"], "GE22", doc=p["quarter"] + " release", eps_guide=[v, v], eps_guide_note="variant")


sig = lambda v: [(f'_f(LATEST["{k}"])', v) for k in ("ind_pct", "fin_pct", "sales_pct", "segm_bp", "ptm_bp")]
WIN = lambda n: [("d > minus_years(as_of, 10) and", f"d > minus_years(as_of, {n}) and")]
FLAT = [('        fwd = [latest["sales_pct"]] * 2\n', '        fwd = [0.0 if cur_fy == 2009 else latest["sales_pct"]] * 2\n')]
MED = [('        fwd = [latest["sales_pct"]] * 2\n', '        fwd = [h["prev_fy_sales_growth"]] * 2\n')]
drop = lambda sid: lambda f: f.update(history_vintages=[v for v in f["history_vintages"] if v["sources"][0] not in sid])
at3 = lambda f: [h["eps_normalized"].update({"2003": 1.26}) or h["eps_detail"]["2003"].update(printed=1.26) for h in f["history_vintages"] if h["sources"][0] == "GE11"]
V = [
    ("main", facts0, engine0, [], None),
    ("2009 on the last four quarters' EPS instead of FY08's $1.78", facts_with(ttm), engine0, [], None),
    ("$1.39 for 2009, computed from the framework with 2008's other lines", facts_with(lambda f: guides(f, lambda g: g.update(eps_guide=[1.39, 1.39], eps_guide_note="variant") if g["source"] == "GE22" else None)), engine0, [], None),
    ("$2.42 for 2008 from January 2008 ('at least $2.42')", facts_with(lambda f: guides(f, lambda g: g.update(eps_guide=[2.42, 2.42], eps_guide_note="variant") if g["source"] == "GE14" else None)), engine0, [], None),
    ("$2.00 for 2008 from the Q3 release ('~$20 billion' over its diluted shares)", facts_with(lambda f: guides(f, lambda g: g.update(eps_guide=[2.006, 2.006], eps_guide_note="variant") if g["source"] == "GE21" else None)), engine0, [], None),
    ("no EPS guide: the last full year's EPS throughout", facts_with(lambda f: guides(f, lambda g: g.update(eps_guide=None))), engine0, [], None),
    ("the 8-K of October 8, 2008 not a vintage", facts_with(drop(("GE20",))), engine0, [], None),
    ("2003 at the October 2007 8-K's printed $1.26", facts_with(at3), engine0, [], None),
    ("BASE flat in 2009 instead of the latest quarter's fall", facts0, engine0, FLAT, None),
    ("BASE on the last full year's revenue growth", facts0, engine0, MED, None),
    ("$0.31 a quarter kept until the Q2 2009 release prints $0.10", facts_with(lambda f: f["dividends"][2].update(published="2009-07-17", source="GE26")), engine0, [], None),
    ("a five-year P/E window", facts0, engine0, WIN(5), None),
    ("a three-year P/E window", facts0, engine0, WIN(3), None),
    ("the history and the window from 2001", facts_with(lambda f: start(f, 2001)), engine0, [], None),
    ("no net buyback in BASE", facts0, sub(engine0, [("BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0", "BUYBACK           = 0.0")]), [], None),
    ("every data signal at BEAR", facts0, sub(engine0, sig("-9999.0")), [], None),
    ("every data signal at XBULL", facts0, sub(engine0, sig("9999.0")), [], None),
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
