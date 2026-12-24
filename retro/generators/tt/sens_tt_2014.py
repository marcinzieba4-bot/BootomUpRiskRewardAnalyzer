#!/usr/bin/env python3
"""How far each TT 2014-2017 judgement call moves the classes: rebuild the 209 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read. Give variant numbers to run a part (0 is the base, always run).

    python3 retro/generators/tt/sens_tt_2014.py SCRATCH [N ...]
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
dates = B.weekly_dates("2014-01-01", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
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


def vintages(f):
    return [h for h in f["history_vintages"] if h["published"] >= "2013-12"]


def set_eps(f, y, v, frm="2014", to="2018"):
    """The year's EPS in every vintage and print published in [frm, to) that holds it."""
    for h in vintages(f):
        if frm <= h["published"] < to and y in h["revenue_usd_b"]:
            h["eps_normalized"] = {k: x for k, x in sorted({**h["eps_normalized"], y: v}.items())}
            h["eps_detail"][y] = {**h["eps_detail"].get(y, {"source": h["sources"][0], "divided_by": 1}), "printed": v}
            h.get("eps_excluded", {}).pop(y, None)
    for p in f["prints"]:
        if frm <= p["published"] < to:
            if "fy_actual" in p and str(p["fy"]) == y:
                p["fy_actual"]["eps_normalized"] = v
            if y in p.get("restates", {}):
                p["restates"][y]["eps_normalized"] = v


def leave_out(f, y):
    for h in vintages(f):
        if h["eps_normalized"].pop(y, None) is not None:
            h["eps_detail"].pop(y)
            h["eps_excluded"] = {**h.get("eps_excluded", {}), y: "x"}


def start(f, y0):
    for h in vintages(f):
        for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "eps_detail", "shares_detail"):
            h[k] = {y: v for y, v in h[k].items() if int(y) >= y0}


def gaap(f):
    for y, v in (("2012", 2.49), ("2013", 2.08), ("2014", 3.27), ("2015", 2.57), ("2016", 5.52)):
        set_eps(f, y, v)


def each_guide(f, fn):
    for x in f["guides"]:
        if x["published"] >= "2014":
            fn(x)


REP = {"IR72": (4, 5), "IR74": (4, 5), "IR76": (4, 5), "IR77": (2, 3), "IR78": (0, 2), "IR80": (2, 4), "IR81": (2, 2), "IR82": (0, 1)}     # the next quarter as reported


def as_reported(x):
    if x["source"] in REP:
        x["q_guide"] = {**x["q_guide"], "growth": list(REP[x["source"]])}
    if x["source"] in ("IR84", "IR86"):
        x["fy_growth"] = [2, 2]


def margin(f, src, step):
    for x in f["guides"]:
        if x["source"] == src:
            x.update(op_margin_step_bp=step, op_margin_guide=None, op_margin_scope="x")


V_ = {"variant": True}
sig = lambda v: [(f'_f(LATEST["{k}"])', f"_f({v})") for k in ("ind_pct", "sales_pct")]
MSIG = 'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else _f(LATEST["op_margin_bp"])'
allsig = lambda v: sub(engine0, sig(v) + [(MSIG, v)])
ended = lambda v: sub(engine0, [(f'_f(LATEST["{k}"])', f"_f({v})") for k in ("clim_pct", "sec_pct")])
BUY = [l for l in engine0.splitlines() if l.startswith("BUYBACK ")][0]
WIN = "d > minus_years(as_of, 10) and"
CLIM = [('LATEST = {k: latest[k] for k in ("quarter",', 'LATEST = {"clima": C_pct(latest), **{k: latest[k] for k in ("quarter",'), ('"eps_q", "eps_q_prior")}', '"eps_q", "eps_q_prior")}}'),
        ("rng = lambda lo, hi:", 'C_pct = lambda p: pct(p["raw"]["climate_prior_m"], p["raw"]["climate_m"]) if "climate_m" in p["raw"] else p["clim_pct"]\nrng = lambda lo, hi:')]
fv = {**facts0, **V_}
W = lambda fn: {**facts_with(fn), **V_}
V = [
    ("main", facts0, engine0, []),
    ("BASE on the guides as reported, currency and purchases in", W(lambda f: each_guide(f, as_reported)), engine0, []),
    ("2009 and 2010 at the company's figures with Allegion, $1.65 and $2.36", W(lambda f: (set_eps(f, "2009", 1.65), set_eps(f, "2010", 2.36))), engine0, []),
    ("2008 left out", W(lambda f: leave_out(f, "2008")), engine0, []),
    ("the history and the window from 2009, without Allegion throughout", W(lambda f: start(f, 2009)), engine0, []),
    ("2011 left out on every date", W(lambda f: leave_out(f, "2011")), engine0, []),
    ("2011 at the slide's $2.08 from the FY2013 10-K on", W(lambda f: set_eps(f, "2011", 2.08)), engine0, []),
    ("2012 to 2016 at GAAP", W(gaap), engine0, []),
    ("no EPS guide used", W(lambda f: each_guide(f, lambda x: x.update(eps_guide=None))), engine0, []),
    ("BASE on the latest quarter's growth as reported", W(lambda f: each_guide(f, lambda x: x.update(q_guide=None, fy_growth=None))), engine0, []),
    ("no guided margin step", W(lambda f: each_guide(f, lambda x: x.update(op_margin_step_bp=None, op_margin_guide=None))), engine0, []),
    ("2014 at the 85-100bp a year the slides of 2013 target for 2014-2016", W(lambda f: margin(f, "IR67", [85, 100])), engine0, []),
    ("2017's margin guide on 2016 as published, 11.91%", W(lambda f: margin(f, "IR87", [49, 89])), engine0, []),
    ("no net buyback in BASE", fv, sub(engine0, [(BUY, "BUYBACK           = 0.0")]), []),
    ("a five-year P/E window", fv, engine0, [(WIN, "d > minus_years(as_of, 5) and")]),
    ("a three-year P/E window", fv, engine0, [(WIN, "d > minus_years(as_of, 3) and")]),
    ("the Climate Control signal read on the Climate segment", fv, sub(engine0, [('_f(LATEST["clim_pct"])', '_f(LATEST["clima"])')]), CLIM),
    ("the two ended signals at BEAR", fv, ended("-9999.0"), []),
    ("the two ended signals at XBULL", fv, ended("9999.0"), []),
    ("every reported signal at BEAR", fv, allsig("-9999.0"), []),
    ("every reported signal at XBULL", fv, allsig("9999.0"), []),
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
