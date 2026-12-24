#!/usr/bin/env python3
"""How far each TT 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read. Give variant numbers to run a part (0 is the base, always run).

    python3 retro/generators/tt/sens_tt_2018.py SCRATCH [N ...]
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
dates = B.weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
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


def W(fn):
    f = copy.deepcopy(facts0)
    fn(f)
    return {**f, "variant": True}


vintages = lambda f: [h for h in f["history_vintages"] if h["published"] >= "2017"]


def set_eps(f, y, v, frm="2017", to="2022"):
    """The year's EPS in every vintage and print published in [frm, to) that holds it."""
    for h in vintages(f):
        if frm <= h["published"] < to and y in h["eps_normalized"]:
            h["eps_normalized"][y] = v
            h["eps_detail"][y] = {**h["eps_detail"][y], "divided_by": 1, "printed": v}
    for p in f["prints"]:
        if frm <= p["published"] < to and "fy_actual" in p and str(p["fy"]) == y:
            p["fy_actual"]["eps_normalized"] = v


def leave_out(f, *ys):
    for h in vintages(f):
        for y in ys:
            if h["eps_normalized"].pop(y, None) is not None:
                h["eps_detail"].pop(y)
                h["eps_excluded"] = {**h.get("eps_excluded", {}), y: "x"}


def cut(f, y0, frm):
    """Vintages from 'frm' on start at y0."""
    for h in vintages(f):
        if h["published"] >= frm:
            for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "eps_detail", "shares_detail"):
                h[k] = {y: v for y, v in h[k].items() if int(y) >= y0}


def gaap(f):
    for y, v in (("2012", 2.49), ("2013", 2.08), ("2014", 3.27), ("2015", 2.57)):
        set_eps(f, y, v)
    for y, a, b in (("2016", 5.52, 4.67), ("2017", 5.14, 4.16), ("2018", 5.43, 4.03), ("2019", 5.61, 4.69)):
        set_eps(f, y, a, to="2020-03-06")
        set_eps(f, y, b, frm="2020-03-06")
    set_eps(f, "2020", 4.02)
    set_eps(f, "2016", 5.52, frm="2020-03-06", to="2021-02")


def as_published(f):
    """No 8-K of March 2020: the FY2019 history with Industrial until the FY2020 10-K."""
    f["history_vintages"] = [h for h in f["history_vintages"] if h["published"] not in ("2020-03-06", "2020-04-08")]
    f["history_vintages"][-2]["theme_reads"]["CRYPTO"] = "x"


def each_guide(f, fn):
    for x in f["guides"]:
        if x["published"] >= "2017":
            fn(x)


def drop(f, *src):
    f["guides"] = [x for x in f["guides"] if x["source"] not in src]


def margin2020(f):
    for x in f["guides"]:
        if x["source"] == "IR104":
            x.update(op_margin_step_bp=[30, 70], op_margin_scope="x")


REP = {"IR84": 2, "IR86": 2, "IR91": 5.25, "IR94": 9.5, "IR96": 4.5, "IR113": 10.5, "IR114": 13.5, "IR115": 13.5}      # the year as reported
rep = lambda x: x.update(fy_growth=[REP[x["source"]]] * 2) if x["source"] in REP else None
sig = lambda v, ks=("ind_pct", "sales_pct"): [(f'_f(LATEST["{k}"])', f"_f({v})") for k in ks]
MSIG = 'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else _f(LATEST["op_margin_bp"])'
nrsig = lambda v: sub(engine0, [(f'_f(LATEST["{k}"])', f'(_f({v}) if LATEST["{k}"] is None else _f(LATEST["{k}"]))') for k in ("clim_pct", "sec_pct", "ind_pct")])
BUYB = [l for l in engine0.splitlines() if l.startswith("BUYBACK ")][0]
WIN = "d > minus_years(as_of, 10) and"
fv = {**facts0, "variant": True}
V = [
    ("main", facts0, engine0, []),
    ("2008 left out", W(lambda f: leave_out(f, "2008")), engine0, []),
    ("2009 left out", W(lambda f: leave_out(f, "2009")), engine0, []),
    ("2008 and 2009 left out", W(lambda f: leave_out(f, "2008", "2009")), engine0, []),
    ("2012 to 2020 at GAAP", W(gaap), engine0, []),
    ("2017 at the company's $4.51, with Industrial, from March 2020 on", W(lambda f: set_eps(f, "2017", 4.51, frm="2020-03")), engine0, []),
    ("2016 at the company's $4.13, with Industrial, in the FY2020 10-K's history", W(lambda f: set_eps(f, "2016", 4.13, frm="2021")), engine0, []),
    ("the history and the window from 2017 once Industrial is out", W(lambda f: cut(f, 2017, "2020-03")), engine0, []),
    ("the history with Industrial until the FY2020 10-K", W(as_published), engine0, []),
    ("no EPS guide used", W(lambda f: each_guide(f, lambda x: x.update(eps_guide=None))), engine0, []),
    ("BASE on the latest quarter's growth as reported", W(lambda f: each_guide(f, lambda x: x.update(fy_growth=None, fy_revenue_b=None))), engine0, []),
    ("BASE on the guides as reported", W(lambda f: each_guide(f, rep)), engine0, []),
    ("the 2020 guide used only from the separation", W(lambda f: drop(f, "IR102")), engine0, []),
    ("the 2020 guide not used", W(lambda f: drop(f, "IR102", "IR104")), engine0, []),
    ("the suspension not read as a withdrawal", W(lambda f: drop(f, "IR108", "IR109")), engine0, []),
    ("the 2020 Climate segment margin guide as the company's step", W(margin2020), engine0, []),
    ("no guided margin step (January 2018)", W(lambda f: each_guide(f, lambda x: x.update(op_margin_step_bp=None))), engine0, []),
    ("no net buyback in BASE", fv, sub(engine0, [(BUYB, "BUYBACK           = 0.0")]), []),
    ("a five-year P/E window", fv, engine0, [(WIN, "d > minus_years(as_of, 5) and")]),
    ("a three-year P/E window", fv, engine0, [(WIN, "d > minus_years(as_of, 3) and")]),
    ("the ended signals at BEAR", fv, nrsig("-9999.0"), []),
    ("the ended signals at XBULL", fv, nrsig("9999.0"), []),
    ("every reported signal at BEAR", fv, sub(engine0, [('_f(LATEST["ind_pct"])', '(None if LATEST["ind_pct"] is None else -9999.0)')] + sig("-9999.0", ("sales_pct",)) + [(MSIG, "-9999.0")]), []),
    ("every reported signal at XBULL", fv, sub(engine0, [('_f(LATEST["ind_pct"])', '(None if LATEST["ind_pct"] is None else 9999.0)')] + sig("9999.0", ("sales_pct",)) + [(MSIG, "9999.0")]), []),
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
