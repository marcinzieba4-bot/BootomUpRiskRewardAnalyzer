#!/usr/bin/env python3
"""How far each TT 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read. Give variant numbers to run a part (0 is the base, always run).

    python3 retro/generators/tt/sens_tt.py SCRATCH [N ...]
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
import build_tt as B  # noqa: E402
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


def run(job):
    (name, facts, eng, pairs), k = job
    out = os.path.join(OUT, f"sens_{abs(hash(name))}_{k}")
    mod = B
    if pairs:
        mod = types.ModuleType("build_tt_variant")
        mod.__file__ = B.__file__
        exec(compile(sub(open(B.__file__, encoding="utf-8").read(), pairs), B.__file__, "exec"), mod.__dict__)
    res = {}
    for d in dates[k::4]:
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


def set_eps(f, vals):
    """{year: EPS after the split} in every vintage that holds the year."""
    for h in f["history_vintages"]:
        for y, v in vals.items():
            if y in h["eps_normalized"]:
                h["eps_normalized"][y] = v
                h["eps_detail"][y]["printed"] = v * h["eps_detail"][y]["divided_by"]


def start(f, y0):
    for h in f["history_vintages"]:
        for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "eps_detail", "shares_detail"):
            h[k] = {y: v for y, v in h[k].items() if int(y) >= y0}


def as_reported_2006(f):
    """The first vintage as the FY2006 10-K reports it, with the businesses sold in 2007."""
    h = f["history_vintages"][0]
    set_eps({"history_vintages": [h]}, {"2004": 2.36, "2005": 3.09, "2006": 3.31})
    h["revenue_usd_b"].update({"2004": 9.3936, "2005": 10.5469, "2006": 11.4093})


def guide(f, src, **kw):
    for g in f["guides"]:
        if g["source"] == src:
            g.update(kw)


def each_guide(f, fn):
    for g in f["guides"]:
        fn(g)


def dollars(f):
    """The quarter guides from Q2 2008 in dollars against the year-ago quarter as published, Trane's revenue as growth."""
    for src, q, lo, hi, ago in (("IR26", "Q3 2008", 4.4, 4.5, 2.2390), ("IR28", "Q4 2008", 4.1, 4.1, 2.3233), ("IR29", "Q4 2008", 3.7, 3.7, 2.3233), ("IR30", "Q1 2009", 3.1, 3.2, 2.1633),
                                ("IR32", "Q1 2009", 2.9, 2.9, 2.1633), ("IR33", "Q2 2009", 3.5, 3.7, 3.0808)):
        guide(f, src, q_guide={"quarter": q, "growth": [round((v / ago - 1) * 100, 1) for v in (lo, hi)], "basis": "dollars on the quarter a year earlier as published"})


sig = lambda v: [(f'_f(LATEST["{k}"])', f"_f({v})") for k in ("clim_pct", "ind_pct", "sec_pct", "sales_pct")]
MSIG = 'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else _f(LATEST["op_margin_bp"])'
allsig = lambda v: sub(engine0, sig(v) + [(MSIG, v)])
BUY = [l for l in engine0.splitlines() if l.startswith("BUYBACK ")][0]
WIN = "d > minus_years(as_of, 10) and"
V = [
    ("main", facts0, engine0, []),
    ("2001 and 2002 at the company's adjusted $1.53 and $2.45 (0.765 and 1.225 after the split), with the businesses later sold", facts_with(lambda f: set_eps(f, {"2001": 0.765, "2002": 1.225})), engine0, []),
    ("the history and the window from 2002", facts_with(lambda f: start(f, 2002)), engine0, []),
    ("January 2008 on the FY2006 10-K as reported, with the businesses sold", facts_with(as_reported_2006), engine0, []),
    ("FY2007 EPS at the total guide, $3.55-3.60", facts_with(lambda f: guide(f, "IR18", eps_guide=[3.55, 3.60])), engine0, []),
    ("the FY2008 EPS guide only from the closing of the Trane purchase", facts_with(lambda f: each_guide(f, lambda g: g["source"] in ("IR21", "IR23") and g.update(eps_guide=None) or g["source"] == "IR25" and g.update(eps_guide=[3.8, 3.9], eps_note="x"))), engine0, []),
    ("no EPS guide used", facts_with(lambda f: each_guide(f, lambda g: g.update(eps_guide=None))), engine0, []),
    ("the March 30, 2009 sentence not read as a guide for EPS", facts_with(lambda f: guide(f, "IR32", eps_guide=None)), engine0, []),
    ("quarter guides in dollars on the year-ago quarter as published", facts_with(dollars), engine0, []),
    ("BASE on the latest quarter's growth as reported", facts_with(lambda f: each_guide(f, lambda g: g.update(q_guide=None, fy_growth=None))), engine0, []),
    ("BASE on the fiscal-year growth guide where one stands", facts_with(lambda f: each_guide(f, lambda g: g["fy_growth"] and g.update(q_guide=None))), engine0, []),
    ("no guided margin step", facts_with(lambda f: each_guide(f, lambda g: g.update(op_margin_step_bp=None, op_margin_guide=None))), engine0, []),
    ("no net buyback in BASE", facts0, sub(engine0, [(BUY, "BUYBACK           = 0.0")]), []),
    ("a five-year P/E window", facts0, engine0, [(WIN, "d > minus_years(as_of, 5) and")]),
    ("a three-year P/E window", facts0, engine0, [(WIN, "d > minus_years(as_of, 3) and")]),
    ("every data signal at BEAR", facts0, allsig("-9999.0"), []),
    ("every data signal at XBULL", facts0, allsig("9999.0"), []),
]
if __name__ == "__main__":
    pick = [0] + [int(x) for x in sys.argv[2:]] if sys.argv[2:] else range(len(V))
    R = {}
    with Pool(min(4, os.cpu_count() or 1)) as pool:
        for name, r in pool.imap_unordered(run, [(V[i], k) for i in pick for k in range(4)], chunksize=1):
            R.setdefault(name, {}).update(r)
    base = R["main"]
    print("main:", dict(Counter(x[0] for x in base.values())), dict(Counter(x[1] for x in base.values())))
    for i in list(pick)[1:]:
        r = R[V[i][0]]
        ch = [d for d in dates if r[d][0] != base[d][0]]
        print(f"{i} {V[i][0]}: {len(ch)} classes {dict(Counter(f'{base[d][0]}->{r[d][0]}' for d in ch))} {ch[0] + '..' + ch[-1] if ch else ''}; "
              f"{sum(r[d][1] != base[d][1] for d in dates)} tiers")
