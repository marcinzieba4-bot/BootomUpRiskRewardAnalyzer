#!/usr/bin/env python3
"""How far each LRCX 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/lrcx/sens_lrcx_2010.py SCRATCH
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
dates = B.weekly_dates("2010-01-01", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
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


def from_fy10(f):
    """The history and the window from FY2010 once it is in a 10-K (FY2009 taking the years before it, the PFE 2003 rule)."""
    late = [h for h in f["history_vintages"] if h["published"] >= "2010-08-01"]
    start({"history_vintages": late}, 2010)
    for h in late:
        h["eps_excluded"] = {}


def fy13_out(f):
    """FY2013 left out as a distorted year (the test read before tax: 42%)."""
    for h in f["history_vintages"]:
        if "2013" in h["eps_normalized"]:
            del h["eps_normalized"]["2013"]
            h["eps_excluded"]["2013"] = "distorted"
    for p in f["prints"]:
        if p.get("fy_actual", {}).get("fy") == 2013:
            p["fy_actual"].update(eps_normalized=None, excluded_note="distorted")


def without_items(f, new):
    """Years at their EPS without the listed one-offs (derived: no filing prints it)."""
    for h in f["history_vintages"]:
        h["eps_normalized"].update({y: v for y, v in new.items() if y in h["eps_normalized"]})
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and str(a["fy"]) in new:
            a["eps_normalized"] = new[str(a["fy"])]


CO = {"Q4 FY12": (312662, 97892), "Q1 FY13": (402347, 118091), "Q2 FY13": (380475, 98976), "Q3 FY13": (370658, 74656), "Q4 FY13": (438823, 141775), "Q1 FY14": (456709, 164822)}


def company_margins(f):
    """The company's non-GAAP margins after June 2012 too (amortization of acquired intangible assets left out), both quarters."""
    by = {p["quarter"]: p for p in f["prints"]}
    m = lambda x, y: x / y * 100
    for q, (g, o) in CO.items():
        p, ago = by[q], f"{q[:5]}{int(q[-2:]) - 1:02d}"
        r = p["raw"]
        g0, o0 = CO.get(ago) or (by[ago]["raw"]["gross_adj_k"], by[ago]["raw"]["op_adj_k"])
        r.update(gross_adj_k=g, op_adj_k=o, gross_adj_prior_k=g0, op_adj_prior_k=o0)
        for k, a in (("gross_margin", "gross_adj"), ("op_margin", "op_adj")):
            v, v0 = m(r[a + "_k"], r["sales_k"]), m(r[a + "_prior_k"], r["sales_prior_k"])
            p.update({k: round(v + 0.0, 2), k + "_bp": round((v - v0) * 100 + 0.0, 1)})


def standalone(f):
    """June 2012 revenue without Novellus's twenty days ($716.0M, the release)."""
    p = next(p for p in f["prints"] if p["quarter"] == "Q4 FY12")
    r = p["raw"]
    r["sales_k"] = 715971
    pct = lambda a, b: (b / a - 1) * 100
    r1 = lambda x: round(x + 0.0, 1)
    g = pct(r["sales_prior_k"], r["sales_k"])
    gm, om = r["gross_adj_k"] / r["sales_k"] * 100, r["op_adj_k"] / r["sales_k"] * 100
    p.update(sales_pct=r1(g), seq_pct=r1(pct(r["sales_prev_q_k"], r["sales_k"])), gross_margin=round(gm, 2), op_margin=round(om, 2),
             gross_margin_bp=r1((gm - r["gross_adj_prior_k"] / r["sales_prior_k"] * 100) * 100), op_margin_bp=r1((om - r["op_adj_prior_k"] / r["sales_prior_k"] * 100) * 100),
             opex_gap_pp=r1(pct(r["rd_prior_k"] + r["sga_prior_k"], r["rd_k"] + r["sga_k"]) - g), inventory_gap_pp=r1(pct(r["inventory_prior_k"], r["inventory_k"]) - g))


TTM_PAIR = [("    eps_now = eps_hist[last_fy]\n",
             "    _t = [p.get('eps_gaap') for p in public[-4:]]\n    eps_now = round(sum(_t), 2) if None not in _t and sum(_t) > 0 else eps_hist[last_fy]\n")]
FWD = 'FWD_MID           = sum(FWD_GUIDE) / 2 / 100'
WIN = "d > minus_years(as_of, 10) and"
sig = lambda v: [(f'float(LATEST["{k}"]), {b}', f"{v if b == 'True' else -v}, {b}") for k, b in (("sales_pct", "True"), ("gross_margin_bp", "True"), ("opex_gap_pp", "False"))] + [
    ('None if LATEST["inventory_gap_pp"] is None else float(LATEST["inventory_gap_pp"]), False', f"{-v}, False"), ('else float(LATEST["op_margin_bp"]), True', f"else {v}, True")]
V = [
    ("main", facts0, engine0, [], None),
    ("FY2013 left out as distorted (the one-off test before tax)", facts_with(fy13_out), engine0, [], None),
    ("FY2013 at $1.28, without its listed one-offs", facts_with(lambda f: without_items(f, {"2013": 1.28})), engine0, [], None),
    ("FY2012 at $1.87 and FY2013 at $1.28, without their listed one-offs", facts_with(lambda f: without_items(f, {"2012": 1.87, "2013": 1.28})), engine0, [], None),
    ("the last four quarters' GAAP EPS as current-year EPS while positive", facts0, engine0, TTM_PAIR, None),
    ("BULL and XBULL growth at BASE's rate", facts0, sub(engine0, [("_CAGR_ALL if _CAGR_ALL is not None else -math.inf,", "-math.inf,"), ("max(_RUNS) if _RUNS else -math.inf,", "-math.inf,")]), [], None),
    ("BASE's revenue growth at most +50%", facts0, sub(engine0, [(FWD, "FWD_MID           = min(0.5, sum(FWD_GUIDE) / 2 / 100)")]), [], None),
    ("BASE's revenue growth at most +20%", facts0, sub(engine0, [(FWD, "FWD_MID           = min(0.2, sum(FWD_GUIDE) / 2 / 100)")]), [], None),
    ("BASE's revenue growth at most +20%, BULL and XBULL at BASE's rate", facts0, sub(engine0, [(FWD, "FWD_MID           = min(0.2, sum(FWD_GUIDE) / 2 / 100)"), ("_CAGR_ALL if _CAGR_ALL is not None else -math.inf,", "-math.inf,"), ("max(_RUNS) if _RUNS else -math.inf,", "-math.inf,")]), [], None),
    ("the history and the window from FY2005", facts_with(lambda f: start(f, 2005)), engine0, [], None),
    ("the history and the window from FY2010, from 2010-08-27", facts_with(from_fy10), engine0, [], None),
    ("a five-year P/E window", facts0, engine0, [(WIN, "d > minus_years(as_of, 5) and")], None),
    ("a three-year P/E window", facts0, engine0, [(WIN, "d > minus_years(as_of, 3) and")], None),
    ("margins under U.S. GAAP throughout", facts_with(gaap_margins), engine0, [], None),
    ("the company's non-GAAP margins after June 2012 too", facts_with(company_margins), engine0, [], None),
    ("June 2012 revenue without Novellus", facts_with(standalone), engine0, [], None),
    ("the two revenue guides of 2013 left out", facts_with(lambda f: f.update(guides=[g for g in f["guides"] if not (g.get("level_stated") and g["published"] > "2010")])), engine0, [], None),
    ("no net buyback in BASE", facts0, sub(engine0, [("BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0", "BUYBACK           = 0.0")]), [], None),
    ("every data signal at BEAR", facts0, sub(engine0, sig(-9999.0)), [], None),
    ("every data signal at XBULL", facts0, sub(engine0, sig(9999.0)), [], None),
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
