#!/usr/bin/env python3
"""How far each ASML 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/asml/sens_asml.py SCRATCH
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
import build_asml as B  # noqa: E402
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
        mod = types.ModuleType("build_asml_variant")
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
        for k in ("eps_normalized", "revenue_eur_b", "diluted_shares_m"):
            h[k] = {y: v for y, v in h[k].items() if int(y) >= y0}


def fy08(eps):
    def fn(f):
        f["history_vintages"][2]["eps_normalized"]["2008"] = eps
        next(p for p in f["prints"] if p["quarter"] == "Q4 FY08")["fy_actual"]["eps_normalized"] = eps
    return fn


def reported_margins(f):
    """Q4 2008's margins with the charges in."""
    p = next(p for p in f["prints"] if p["quarter"] == "Q4 FY08")
    r = p["raw"]
    for k, x in (("gross_margin", "gross_profit"), ("op_margin", "op_income")):
        del r[k + "_ex"]
        v, v0 = r[x + "_k"] / r["sales_k"] * 100, r[x + "_prior_k"] / r["sales_prior_k"] * 100
        p.update({k: round(v, 2), k + "_bp": round((v - v0) * 100, 1)})


def level(g, x, prior, label):
    for k in ("bound", "fy_growth_pct"):
        g.pop(k, None)
    g.update(level_m=[x, x], prior_sales_m=prior, prior_source=g["source"], prior_label=label, yoy_pct=[round((x / prior - 1) * 100 + 0.0, 1)] * 2)


# systems times the average price of each outlook, plus the service and option sales of the quarter just reported (EUR millions), against the year-ago quarter
SHIP = {"2007-10-17": (55 * 15.0 + 91.1, 1067.5), "2008-01-16": (50 * 16.3 + 120.1, 960.2), "2008-04-16": (42 * 17.0 + 99.2, 930.2), "2008-07-16": (37 * 15.6 + 118.6, 934.4), "2008-10-15": (26 * 16.5 + 105.8, 954.9)}


def shipments(f):
    for g in f["guides"]:
        if g["published"] in SHIP:
            x, p = SHIP[g["published"]]
            level(g, round(x), p, "a year before")


def words(*keys):
    return lambda f: [g.pop(k, None) for g in f["guides"] for k in keys]


def bound_as(x):
    def fn(f):
        g = next(g for g in f["guides"] if g.get("bound"))
        f["guides"].remove(g) if x is None else level(g, x, 696.5, "Q3 FY08")
    return fn


# diluted EPS of the last four quarters as printed at each release; the sum turns negative with the June 2009 quarter
TTM = {"Q3 FY07": 1.41, "Q4 FY07": 1.45, "Q1 FY08": 1.46, "Q2 FY08": 1.57, "Q3 FY08": 1.39, "Q4 FY08": 0.74, "Q1 FY09": 0.14}
TTM_PAIR = [("    eps_now = eps_hist[last_fy]\n", f"    eps_now = {TTM!r}.get(latest['quarter'], eps_hist[last_fy])\n")]
win = lambda n: [("d > minus_years(as_of, 10) and", f"d > minus_years(as_of, {n}) and")]
sig = lambda v: [(f'float(LATEST["{k}"]), {b}', f"{v if b == 'True' else -v}, {b}") for k, b in (("sales_pct", "True"), ("gross_margin_bp", "True"), ("opex_gap_pp", "False"))] + [
    ('None if LATEST["inventory_gap_pp"] is None else float(LATEST["inventory_gap_pp"]), False', f"{-v}, False"), ('else float(LATEST["op_margin_bp"]), True', f"else {v}, True")]
FLAT = "-math.inf,"
V = [
    ("main", facts0, engine0, [], None),
    ("a three-year P/E window", facts0, engine0, win(3), None),
    ("a two-year P/E window", facts0, engine0, win(2), None),
    ("the history and the window from FY2005", facts_with(lambda f: start(f, 2005)), engine0, [], None),
    ("the history and the window from FY2006", facts_with(lambda f: start(f, 2006)), engine0, [], None),
    ("FY2008 at EUR 0.97, without its charges", facts_with(fy08(0.97)), engine0, [], None),
    ("FY2008 at EUR 0.81, without its charges and one-off tax income", facts_with(fy08(0.81)), engine0, [], None),
    ("FY2008 left out as a distorted year (FY2007's EPS stands in 2009)", facts_with(lambda f: ([h["eps_excluded"].update({"2008": "x"}) or h["eps_normalized"].pop("2008") for h in f["history_vintages"][2:]],
        [p["fy_actual"].update(eps_normalized=None, excluded_note="x") for p in f["prints"] if p["quarter"] == "Q4 FY08"])), engine0, [], None),
    ("the last four quarters' EPS as current-year EPS while positive (to 2009-07-10)", facts0, engine0, TTM_PAIR, None),
    ("the vendor's factor for October 2007 left in", facts_with(lambda f: (f["price_series_fix"].update(factor=[1, 1]), f["price_basis"].update(high_low={}))), engine0, [], None),
    ("Q4 2008 margins as reported", facts_with(reported_margins), engine0, [], None),
    ("shipments times selling prices read as next-quarter sales", facts_with(shipments), engine0, [], None),
    ("the FY2008 sales outlooks read as words", facts_with(words("fy_growth_pct")), engine0, [], None),
    ("every sales outlook read as words", facts_with(words("fy_growth_pct", "level_m")), engine0, [], None),
    ("the outlook of July 2009 (EUR 450 million) standing to October", facts_with(bound_as(None)), engine0, [], None),
    ("'above EUR 500 million' read as EUR 500 million", facts_with(bound_as(500)), engine0, [], None),
    ("no net buyback in BASE", facts0, sub(engine0, [("BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0", "BUYBACK           = 0.0")]), [], None),
    ("BULL and XBULL growth at BASE's rate", facts0, sub(engine0, [("_CAGR_ALL if _CAGR_ALL is not None else -math.inf,", FLAT), ("max(_RUNS) if _RUNS else -math.inf,", FLAT)]), [], None),
    ("BEAR at flat EPS", facts0, sub(engine0, [("min([0.0] + EPS_YOY),", "0.0,")]), [], None),
    ("every data signal at BEAR", facts0, sub(engine0, sig(-99999.0)), [], None),
    ("every data signal at XBULL", facts0, sub(engine0, sig(99999.0)), [], None),
]
K, N = map(int, os.environ.get("PART", "0/1").split("/"))      # every nth variant, the main case with each part
V = V[:1] + V[1:][K::N]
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
