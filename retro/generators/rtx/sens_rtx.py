#!/usr/bin/env python3
"""How far each RTX 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/rtx/sens_rtx.py SCRATCH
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
import build_rtx as B  # noqa: E402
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
        mod = types.ModuleType("build_rtx_variant")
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


def guides(f, fn):
    for g in f["guides"]:
        fn(g)


def add_guide(f, fy, published, source, **kw):
    g = dict(next(x for x in f["guides"] if x["source"] == source), fy=fy, published=published, eps_guide=None, eps_guide_note=None, rev_guide_usd_b=None, note=None)
    g.update(kw)
    f["guides"].append(g)
    f["guides"].sort(key=lambda x: x["published"])


def rev_where(source, v):
    return lambda f: guides(f, lambda g: g.update(rev_guide_usd_b=v) if g["source"] == source else None)


def fas142(f):
    """2000 and 2001 on the company's figures without goodwill amortization (FY2004 10-K, $3.92 and $4.25 before the 2005 split)."""
    set_eps(f, "2000", 1.96), set_eps(f, "2001", 2.125)


sig = lambda v: [(f'_f(LATEST["{k}"])', v) for k in ("carrier_pct", "pw_pct", "sales_pct", "segm_bp", "ptm_bp")]
WIN = lambda n: [("d > minus_years(as_of, 10) and", f"d > minus_years(as_of, {n}) and")]
MID5 = [('        fwd = [latest["sales_pct"]] * 2\n', '        fwd = [5.0 if cur_fy == 2008 else latest["sales_pct"]] * 2\n')]
V = [
    ("main", facts0, engine0, [], None),
    ("1999 at $1.53, a figure computed without its charges (no filing publishes it)", facts_with(lambda f: set_eps(f, "1999", 1.53)), engine0, [], None),
    ("the history and the window from 2000", facts_with(lambda f: start(f, 2000)), engine0, [], None),
    ("2000 and 2001 without goodwill amortization", facts_with(fas142), engine0, [], None),
    ("no revenue guide: the latest quarter's growth throughout", facts_with(lambda f: guides(f, lambda g: g.update(rev_guide_usd_b=None))), engine0, [], None),
    ("5% for 2008 ('mid-single digit organic') instead of Q4 2007's growth", facts0, engine0, MID5, None),
    ("$60B for 2008 from July 2008 ('more than $60 billion')", facts_with(rev_where("UT16", [60, 60])), engine0, [], None),
    ("2009 revenue without the $1B of the accounting change", facts_with(lambda f: guides(f, lambda g: g.update(rev_guide_usd_b=[g["rev_guide_usd_b"][0] - 1] * 2) if g["source"] in ("UT20", "UT21", "UT22") else None)), engine0, [], None),
    ("no EPS guide: the last full year's EPS throughout", facts_with(lambda f: guides(f, lambda g: g.update(eps_guide=None))), engine0, [], None),
    ("$4.00-4.50 for 2009 from the 8-K of March 13, 2009 (it states no EPS)", facts_with(lambda f: guides(f, lambda g: g.update(eps_guide=[4.0, 4.5], eps_guide_note="variant") if g["source"] == "UT20" else None)), engine0, [], None),
    ("$0.385 a quarter from October 2008", facts_with(lambda f: f["dividends"].insert(1, dict(f["dividends"][1], published="2008-10-16", source="UT17"))), engine0, [], None),
    ("a five-year P/E window", facts0, engine0, WIN(5), None),
    ("a three-year P/E window", facts0, engine0, WIN(3), None),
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
