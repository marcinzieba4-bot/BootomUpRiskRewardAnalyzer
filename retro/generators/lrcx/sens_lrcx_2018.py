#!/usr/bin/env python3
"""How far each LRCX 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/lrcx/sens_lrcx_2018.py SCRATCH
"""
import contextlib
import copy
import io
import json
import os
import re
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
dates = B.weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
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


def year_out(f, y):
    """A year left out as a distorted one."""
    for h in f["history_vintages"]:
        if y in h["eps_normalized"]:
            del h["eps_normalized"][y]
            h["eps_excluded"] = {**h["eps_excluded"], y: "distorted"}
    for p in f["prints"]:
        if str(p.get("fy_actual", {}).get("fy")) == y:
            p["fy_actual"].update(eps_normalized=None, excluded_note="distorted")


def without_items(f, new):
    """Years at their EPS without the listed one-offs (derived: no filing prints it)."""
    for h in f["history_vintages"]:
        h["eps_normalized"].update({y: v for y, v in new.items() if y in h["eps_normalized"]})
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and str(a["fy"]) in new:
            a["eps_normalized"] = new[str(a["fy"])]


def company_margins(f):
    """The company's non-GAAP margins (amortization of acquired intangible assets left out) for both quarters, as printed to a tenth of a point."""
    own = {}
    for p in f["prints"]:
        m = re.search(r"\(gross ([\d.]+)%, operating ([\d.]+)%\)", p.get("margin_note") or "")
        if m:
            own[p["quarter"]] = (float(m[1]), float(m[2]))
    for p in f["prints"]:
        ago = f"{p['quarter'][:5]}{int(p['quarter'][-2:]) - 1:02d}"
        if p["published"] < "2018" or p["quarter"] not in own or ago not in own:
            continue
        r = p["raw"]
        for k, a, n in (("gross_margin", "gross_adj", 0), ("op_margin", "op_adj", 1)):
            r[a + "_k"], r[a + "_prior_k"] = own[p["quarter"]][n] / 100 * r["sales_k"], own[ago][n] / 100 * r["sales_prior_k"]
            v, v0 = r[a + "_k"] / r["sales_k"] * 100, r[a + "_prior_k"] / r["sales_prior_k"] * 100
            p.update({k: round(v + 0.0, 2), k + "_bp": round((v - v0) * 100 + 0.0, 1)})


def old_standard(f):
    """The September 2018 quarter's revenue and cost without ASC 606 (the Q1 FY19 10-Q)."""
    p = next(p for p in f["prints"] if p["quarter"] == "Q1 FY19")
    r = p["raw"]
    g = 2082397 - 1166858
    r.update(op_adj_k=r["op_adj_k"] - (r["gross_adj_k"] - g), gross_adj_k=g, sales_k=2082397)
    pct, r1 = (lambda x, y: (y / x - 1) * 100), (lambda x: round(x + 0.0, 1))
    gr = pct(r["sales_prior_k"], r["sales_k"])
    gm, om = g / 2082397 * 100, r["op_adj_k"] / 2082397 * 100
    p.update(sales_pct=r1(gr), seq_pct=r1(pct(r["sales_prev_q_k"], r["sales_k"])), opex_gap_pp=r1(pct(r["rd_prior_k"] + r["sga_prior_k"], r["rd_k"] + r["sga_k"]) - gr),
             inventory_gap_pp=r1(pct(r["inventory_prior_k"], r["inventory_k"]) - gr), gross_margin=round(gm, 2), op_margin=round(om, 2),
             gross_margin_bp=r1((gm - r["gross_adj_prior_k"] / r["sales_prior_k"] * 100) * 100), op_margin_bp=r1((om - r["op_adj_prior_k"] / r["sales_prior_k"] * 100) * 100))


def from_fy10(f):
    """The history and the window from FY2010 (FY2009 taking the years before it, the PFE 2003 rule)."""
    late = [h for h in f["history_vintages"] if h["published"] >= "2010-08-01"]
    start({"history_vintages": late}, 2010)
    for h in late:
        h["eps_excluded"] = {}


def from_fy14(f):
    """The history and the window from FY2014, once it is in a 10-K (the Novellus years left out)."""
    late = [h for h in f["history_vintages"] if h["published"] >= "2014-08-01"]
    start({"history_vintages": late}, 2014)
    for h in late:
        h["eps_excluded"] = {}


def company_eps(f):
    """The company's full-year non-GAAP EPS, which it prints for FY2016 to FY2018 (it leaves out recurring amortization)."""
    without_items(f, {"2016": 6.37, "2017": 9.98, "2018": 17.87})


def no_dividend(f):
    f["dividends"] = []
    for h in f["history_vintages"]:
        h["dividend_annual"] = 0.0


TTM_PAIR = [("    eps_now = eps_hist[last_fy]\n",
             "    _t = [p.get('eps_gaap') for p in public[-4:]]\n    eps_now = round(sum(_t), 2) if None not in _t and sum(_t) > 0 else eps_hist[last_fy]\n")]
FWD = 'FWD_MID           = sum(FWD_GUIDE) / 2 / 100'
WIN = "d > minus_years(as_of, 10) and"
sig = lambda v: [(f'float(LATEST["{k}"]), {b}', f"{v if b == 'True' else -v}, {b}") for k, b in (("sales_pct", "True"), ("gross_margin_bp", "True"), ("opex_gap_pp", "False"))] + [
    ('None if LATEST["inventory_gap_pp"] is None else float(LATEST["inventory_gap_pp"]), False', f"{-v}, False"), ('else float(LATEST["op_margin_bp"]), True', f"else {v}, True")]
V = [
    ("main", facts0, engine0, [], None),
    ("FY2013 left out as distorted (the one-off test before tax)", facts_with(lambda f: year_out(f, "2013")), engine0, [], None),
    ("the years at their EPS without the listed one-offs, amortization kept", facts_with(lambda f: without_items(f, {"2012": 1.87, "2013": 1.28, "2014": 3.57, "2015": 4.11, "2016": 5.42, "2017": 9.02, "2018": 16.88, "2019": 13.89, "2020": 15.59, "2021": 26.93})), engine0, [], None),
    ("FY2018 alone at $16.88, without the tax reform and its other listed items", facts_with(lambda f: without_items(f, {"2018": 16.88})), engine0, [], None),
    ("FY2016 to FY2018 at the company's $6.37, $9.98 and $17.87", facts_with(company_eps), engine0, [], None),
    ("no gap: FY2009 taking the years before it (the history and the window from FY2010)", facts_with(from_fy10), engine0, [], None),
    ("the history and the window from FY2014", facts_with(from_fy14), engine0, [], None),
    ("the last four quarters' GAAP EPS as current-year EPS while positive", facts0, engine0, TTM_PAIR, None),
    ("BULL and XBULL growth at BASE's rate", facts0, sub(engine0, [("_CAGR_ALL if _CAGR_ALL is not None else -math.inf,", "-math.inf,"), ("max(_RUNS) if _RUNS else -math.inf,", "-math.inf,")]), [], None),
    ("BASE's revenue growth at most +50%", facts0, sub(engine0, [(FWD, "FWD_MID           = min(0.5, sum(FWD_GUIDE) / 2 / 100)")]), [], None),
    ("BASE's revenue growth at most +20%", facts0, sub(engine0, [(FWD, "FWD_MID           = min(0.2, sum(FWD_GUIDE) / 2 / 100)")]), [], None),
    ("BASE's revenue growth at most +20%, BULL and XBULL at BASE's rate", facts0, sub(engine0, [(FWD, "FWD_MID           = min(0.2, sum(FWD_GUIDE) / 2 / 100)"), ("_CAGR_ALL if _CAGR_ALL is not None else -math.inf,", "-math.inf,"), ("max(_RUNS) if _RUNS else -math.inf,", "-math.inf,")]), [], None),
    ("a five-year P/E window", facts0, engine0, [(WIN, "d > minus_years(as_of, 5) and")], None),
    ("a three-year P/E window", facts0, engine0, [(WIN, "d > minus_years(as_of, 3) and")], None),
    ("the company's non-GAAP margins", facts_with(company_margins), engine0, [], None),
    ("no revenue guide: the latest quarter's revenue growth", facts_with(lambda f: f.update(guides=[g for g in f["guides"] if not (g.get("level_stated") and g["published"] > "2010")])), engine0, [], None),
    ("no dividend", facts_with(no_dividend), engine0, [], None),
    ("the guide withdrawn on 2020-03-17 kept", facts_with(lambda f: f.update(guides=[g for g in f["guides"] if "withdrawn" not in g])), engine0, [], None),
    ("the September 2018 quarter without ASC 606", facts_with(old_standard), engine0, [], None),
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
