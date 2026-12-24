#!/usr/bin/env python3
"""How far each TT 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read. Give variant numbers to run a part (0 is the base, always run).

    python3 retro/generators/tt/sens_tt_2010.py SCRATCH [N ...]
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
dates = B.weekly_dates("2010-01-04", "2013-12-31", sorted(raw), facts0["prints"])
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
    return [h for h in f["history_vintages"] if h["published"] >= "2010"]


def set_eps(f, y, v, frm="2010", to="2014"):
    """The year's EPS in every vintage and print published in [frm, to) that holds it."""
    for h in vintages(f):
        if y in h["eps_normalized"] and frm <= h["published"] < to:
            h["eps_normalized"][y] = v
            h["eps_detail"][y]["printed"] = v * h["eps_detail"][y]["divided_by"]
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


def guide(f, src, **kw):
    for x in f["guides"]:
        if x["source"] == src:
            x.update(kw)


def each_guide(f, fn):
    for x in f["guides"]:
        fn(x)


def ex_hussmann(f):
    """The dollar guides on the year-ago quarter without Hussmann (its revenue in the tables of the Q3 and Q4 2011 releases)."""
    for src, lo, hi, base in (("IR51", 3525, 3625, 3711.7 - 267.0), ("IR52", 2975, 3075, 3273.8 - 213.1), ("IR54", 3800, 3900, 4091.4 - 286.8), ("IR55", 3600, 3700, 3910.1 - 281.8), ("IR56", 3400, 3500, 3506.7 - 36.8)):
        for x in f["guides"]:
            if x["source"] == src:
                x["q_guide"]["growth"] = [round((v / base - 1) * 100, 1) for v in (lo, hi)]


def drop(f, key, src):
    f[key] = [x for x in f[key] if x.get("source") != src and src not in x.get("sources", [])[:1]]


def with_allegion(f):
    drop(f, "guides", "IR64"), drop(f, "history_vintages", "IR65")


def eps11(f, v):
    h = f["history_vintages"][-1]
    h["eps_normalized"] = {**{y: x for y, x in h["eps_normalized"].items() if y < "2011"}, "2011": v, "2012": h["eps_normalized"]["2012"]}
    h["eps_detail"]["2011"] = {"printed": v, "source": "IR65", "divided_by": 1}
    h["eps_excluded"] = {}


def no_recast(f):
    for p in f["prints"]:
        if p["source"] in ("IR48", "IR51"):
            p.pop("restates"), p.pop("restates_note")


def dollars_to_year(f):
    for x in f["guides"]:
        if x["q_guide"] and x["q_guide"]["basis"].startswith("in dollars"):
            x["q_guide"] = None


V_ = {"variant": True}
CL = '("Climate Control revenue growth", "% YoY", -4.0, 1.0, 6.0, 67.0, _f(LATEST["clim_pct"])'
clim = lambda v: sub(engine0, [(CL, CL.replace('_f(LATEST["clim_pct"])', v))])
sig = lambda v: [(f'_f(LATEST["{k}"])', f"_f({v})") for k in ("ind_pct", "sec_pct", "sales_pct")]
MSIG = 'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else _f(LATEST["op_margin_bp"])'
allsig = lambda v: sub(engine0, sig(v) + [(MSIG, v)])
BUY = [l for l in engine0.splitlines() if l.startswith("BUYBACK ")][0]
WIN = "d > minus_years(as_of, 10) and"
CSOL = [('LATEST = {k: latest[k] for k in ("quarter",', 'LATEST = {"csol": B_pct(latest), **{k: latest[k] for k in ("quarter",'), ('"eps_q", "eps_q_prior")}', '"eps_q", "eps_q_prior")}}'),
        ("rng = lambda lo, hi:", 'B_pct = lambda p: pct(p["raw"]["csol_prior_m"], p["raw"]["csol_m"]) if "csol_m" in p["raw"] else p["clim_pct"]\nrng = lambda lo, hi:')]
fv = {**facts0, **V_}
W = lambda fn: {**facts_with(fn), **V_}
V = [
    ("main", facts0, engine0, []),
    ("FY2010 EPS guide of February 2010 with restructuring, $1.95-2.35", W(lambda f: guide(f, "IR38", eps_guide=[1.95, 2.35])), engine0, []),
    ("2009 at GAAP $1.41 in the FY2009 vintage", W(lambda f: set_eps(f, "2009", 1.41, "2010", "2011")), engine0, []),
    ("2009 at the company's $1.65 on every date", W(lambda f: set_eps(f, "2009", 1.65)), engine0, []),
    ("2008 left out", W(lambda f: leave_out(f, "2008")), engine0, []),
    ("2010 at GAAP, $2.23 and $2.24", W(lambda f: (set_eps(f, "2010", 2.23, "2010", "2011-06"), set_eps(f, "2010", 2.23, "2011-10", "2012"), set_eps(f, "2010", 2.24, "2012", "2013-12"))), engine0, []),
    ("2010 not restated for Hussmann from July to October 2011", W(no_recast), engine0, []),
    ("2011 left out before December 2013 too", W(lambda f: leave_out(f, "2011")), engine0, []),
    ("the history and the window from 2002", W(lambda f: start(f, 2002)), engine0, []),
    ("dollar guides on the year-ago quarter without Hussmann", W(ex_hussmann), engine0, []),
    ("BASE on the fiscal-year guide where the quarter's is in dollars", W(dollars_to_year), engine0, []),
    ("BASE on the latest quarter's growth as reported", W(lambda f: each_guide(f, lambda x: x.update(q_guide=None, fy_growth=None))), engine0, []),
    ("no EPS guide used", W(lambda f: each_guide(f, lambda x: x.update(eps_guide=None))), engine0, []),
    ("December 2013 with Allegion in the guide and the history", W(with_allegion), engine0, []),
    ("December 2013: the guide without Allegion, the history with it", W(lambda f: drop(f, "history_vintages", "IR65")), engine0, []),
    ("December 2013: 2011 at the pro forma $0.35", W(lambda f: eps11(f, 0.35)), engine0, []),
    ("December 2013: 2011 at the company's $2.82, with Allegion", W(lambda f: eps11(f, 2.82)), engine0, []),
    ("no guided margin step", W(lambda f: each_guide(f, lambda x: x.update(op_margin_step_bp=None, op_margin_guide=None))), engine0, []),
    ("no net buyback in BASE", fv, sub(engine0, [(BUY, "BUYBACK           = 0.0")]), []),
    ("a five-year P/E window", fv, engine0, [(WIN, "d > minus_years(as_of, 5) and")]),
    ("a three-year P/E window", fv, engine0, [(WIN, "d > minus_years(as_of, 3) and")]),
    ("the Climate Control signal read on Climate Solutions", fv, clim('_f(LATEST["csol"])'), CSOL),
    ("the Climate Control signal at BEAR", fv, clim("-9999.0"), []),
    ("the Climate Control signal at XBULL", fv, clim("9999.0"), []),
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
