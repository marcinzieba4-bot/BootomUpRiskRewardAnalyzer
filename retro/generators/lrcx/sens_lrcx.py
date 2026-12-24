#!/usr/bin/env python3
"""How far each LRCX 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/lrcx/sens_lrcx.py SCRATCH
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
import build_lrcx as B  # noqa: E402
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
        mod = types.ModuleType("build_lrcx_variant")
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


def restated_first(f):
    """FY2004-FY2006 as the FY2007 10-K restates them, on the first 13 dates too (published only on 2008-04-01)."""
    f["history_vintages"][0]["eps_normalized"] = {y: v for y, v in f["history_vintages"][1]["eps_normalized"].items() if y != "2007"}


def fy07_ended(f):
    """FY2007 reported with no EPS on the first 13 dates: FY2008 is the current year and FY2007's own days leave the P/E window."""
    f["history_vintages"][0]["eps_excluded"] = {"2007": "no net income published"}


def gaap_margins(f):
    """Both quarters' margins under U.S. GAAP, items included."""
    m = lambda x, y: x / y * 100
    for p in f["prints"] + [x for x in f["print_revisions"] if "raw" in x]:
        r = p["raw"]
        if p.get("selected_only"):
            continue
        r.update(gross_adj_k=r["gross_profit_k"], gross_adj_prior_k=r["gross_profit_prior_k"], op_adj_k=r["op_income_k"], op_adj_prior_k=r["op_income_prior_k"])
        for k, a in (("gross_margin", "gross_adj"), ("op_margin", "op_adj")):
            v, v0 = m(r[a + "_k"], r["sales_k"]), m(r[a + "_prior_k"], r["sales_prior_k"])
            p.update({k: round(v + 0.0, 2), k + "_bp": round((v - v0) * 100 + 0.0, 1)})


def shipments_guide(f):
    """The 10-Q's range for June 2008 shipments ($490-530 million) read as a revenue range."""
    g = f["guides"][0]
    for k in ("words",):
        del g[k]
    q4 = next(p for p in f["prints"] if p["quarter"] == "Q4 FY08")
    g.update(level_stated=True, level_k=[490000, 530000], prior_label="Q4 FY07", prior_sales_k=q4["raw"]["sales_prior_k"], prior_source="LR14", quote="", display="",
             yoy_pct=[round((x / q4["raw"]["sales_prior_k"] - 1) * 100, 1) for x in (490000, 530000)])


def fy08_ongoing(f):
    """FY2008 at $3.59, the sum of its quarters with the 'ongoing' figure where one is printed (1.18, 0.94, 0.87, 0.60)."""
    for h in f["history_vintages"]:
        if "2008" in h["eps_normalized"]:
            h["eps_normalized"]["2008"] = 3.59
    for p in f["prints"]:
        if p.get("fy_actual", {}).get("fy") == 2008:
            p["fy_actual"]["eps_normalized"] = 3.59


# the last four quarters whose EPS a filing had printed (U.S. GAAP), by the latest print; the sum turns negative with the March 2009 quarter
TTM = {"Q1 FY08": 4.41, "Q2 FY08": 4.41, "Q3 FY08": 4.19, "Q4 FY08": 3.48, "Q1 FY09": 2.37, "Q2 FY09": 1.27}
TTM_PAIR = [("    eps_now = eps_hist[last_fy]\n", f"    eps_now = {TTM!r}.get(latest['quarter'], eps_hist[last_fy]) if not (latest['quarter'] == 'Q2 FY08' and latest['eps_q'] is not None) else 4.52\n")]
sig = lambda v: [(f'float(LATEST["{k}"]), {b}', f"{v if b == 'True' else -v}, {b}") for k, b in (("sales_pct", "True"), ("gross_margin_bp", "True"), ("opex_gap_pp", "False"))] + [
    ('None if LATEST["inventory_gap_pp"] is None else float(LATEST["inventory_gap_pp"]), False', f"{-v}, False"), ('else float(LATEST["op_margin_bp"]), True', f"else {v}, True")]
V = [
    ("main", facts0, engine0, [], None),
    ("FY2007 taken as reported without an EPS on the first 13 dates (FY2008 the current year)", facts_with(fy07_ended), engine0, [], None),
    ("FY2004-FY2006 as restated on the first 13 dates", facts_with(restated_first), engine0, [], None),
    ("the last four quarters' EPS as current-year EPS while positive (to 2009-04-17)", facts0, engine0, TTM_PAIR, None),
    ("the history and the window from FY2005", facts_with(lambda f: start(f, 2005)), engine0, [], None),
    ("the window from FY2005, the history as it is", facts_with(lambda f: [h.update(pe_window_start="2004-06-28") for h in f["history_vintages"]]), engine0, [], None),
    ("a three-year P/E window", facts0, engine0, [("d > minus_years(as_of, 10) and", "d > minus_years(as_of, 3) and")], None),
    ("a two-year P/E window", facts0, engine0, [("d > minus_years(as_of, 10) and", "d > minus_years(as_of, 2) and")], None),
    ("FY2008 at $3.59, its quarters without the listed items", facts_with(fy08_ongoing), engine0, [], None),
    ("margins under U.S. GAAP, items included", facts_with(gaap_margins), engine0, [], None),
    ("the guide of 2008-12-19 left out", facts_with(lambda f: f["guides"].pop(1)), engine0, [], None),
    ("June 2008 shipments guide read as revenue", facts_with(shipments_guide), engine0, [], None),
    ("no net buyback in BASE", facts0, sub(engine0, [("BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0", "BUYBACK           = 0.0")]), [], None),
    ("BULL and XBULL growth at BASE's rate", facts0, sub(engine0, [("_CAGR_ALL if _CAGR_ALL is not None else -math.inf,", "-math.inf,"), ("max(_RUNS) if _RUNS else -math.inf,", "-math.inf,")]), [], None),
    ("every data signal at BEAR", facts0, sub(engine0, sig(-9999.0)), [], None),
    ("every data signal at XBULL", facts0, sub(engine0, sig(9999.0)), [], None),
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
