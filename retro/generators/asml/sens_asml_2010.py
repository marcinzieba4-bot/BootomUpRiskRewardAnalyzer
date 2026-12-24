#!/usr/bin/env python3
"""How far each ASML 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (into a scratch folder) and classify
offline with retro_tool's own classifier. No outcome is read. The helpers (sub, run, facts_with, start) are sens_asml.py's own, taken from its source.

    PART=k/n python3 retro/generators/asml/sens_asml_2010.py SCRATCH      # every nth variant, the main case with each part
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "sens_asml.py"), encoding="utf-8").read()
_part = lambda a, b: _src[_src.index(a):_src.index(b)]
exec(compile(_part("import contextlib", "dates = B.weekly_dates("), "sens_asml.py (set-up)", "exec"))
dates = B.weekly_dates("2010-01-04", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
exec(compile(_part("tax = T.load_taxonomy()", "def fy08(eps):"), "sens_asml.py (helpers)", "exec"))
exec(compile(_part("win = lambda n:", "FLAT = "), "sens_asml.py (window, signals)", "exec"))
FLAT = "-math.inf,"


def eps(y, x):
    """One year's EPS in the releases and the vintages (None: left out as a distorted year)."""
    def fn(f):
        for h in f["history_vintages"]:
            if x is not None and str(y) in h["eps_excluded"]:
                h["eps_excluded"].pop(str(y))
                h["eps_normalized"] = {k: v for k, v in sorted({**h["eps_normalized"], str(y): x}.items())}
            elif str(y) in h["eps_normalized"]:
                if x is None:
                    h["eps_normalized"].pop(str(y))
                    h["eps_excluded"][str(y)] = "x"
                else:
                    h["eps_normalized"][str(y)] = x
        for p in f["prints"]:
            if p.get("fy_actual", {}).get("fy") == y:
                p["fy_actual"].pop("excluded_note", None)
                p["fy_actual"].update(eps_normalized=x, **({"excluded_note": "x"} if x is None else {}))
    return fn


def reported_base(f):
    """Q4 2009 against Q4 2008's margins with the charges in."""
    p = next(p for p in f["prints"] if p["quarter"] == "Q4 FY09")
    r = p["raw"]
    for k, x in (("gross_margin", "gross_profit"), ("op_margin", "op_income")):
        del r[k + "_prior_ex"]
        p[k + "_bp"] = round((r[x + "_k"] / r["sales_k"] - r[x + "_prior_k"] / r["sales_prior_k"]) * 10000, 1)


def net_rd(f):
    """R&D net of the customers' contributions."""
    for q, x in (("Q1 FY13", 14200), ("Q2 FY13", 16300), ("Q3 FY13", 16700)):
        p = next(p for p in f["prints"] if p["quarter"] == q)
        r = p["raw"]
        r["rd_k"] -= x
        g, o = ((a / b - 1) * 100 for a, b in ((r["sales_k"], r["sales_prior_k"]), (r["rd_k"] + r["sga_k"], r["rd_prior_k"] + r["sga_prior_k"])))
        p.update(opex_pct=round(o, 1), opex_gap_pp=round(o - g, 1))


def words(f):
    for g in f["guides"]:
        for k in ("fy_growth_pct", "level_m", "fy_level_m"):
            g.pop(k, None)


def q4_2011(how):
    def fn(f):
        y = next(g for g in f["guides"] if "fy_level_m" in g)
        f["guides"].remove(y)
        if how == "level":
            g = next(g for g in f["guides"] if g.get("bound") and g["quarter"] == "Q4 FY11")
            del g["bound"]
            g.update(level_m=[1100, 1100], prior_sales_m=1521.4, prior_source=g["source"], prior_label="Q4 FY10", yoy_pct=[round((1100 / 1521.4 - 1) * 100, 1)] * 2)
    return fn


_e = {p["quarter"]: p["eps_q"] for p in facts0["prints"]}
_q = list(_e)
TTM = {q: round(sum(_e[x] for x in _q[i - 3:i + 1]), 2) for i, q in enumerate(_q) if i >= 3}
TTM = {q: v for q, v in TTM.items() if v > 0}
TTM_PAIR = [("    eps_now = eps_hist[last_fy]\n", f"    eps_now = {TTM!r}.get(latest['quarter'], eps_hist[last_fy])\n")]
CAP = [("FWD_MID           = sum(FWD_GUIDE) / 2 / 100 ", "FWD_MID           = min(0.30, sum(FWD_GUIDE) / 2 / 100) ")]
BUY = [("BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0", "BUYBACK           = 0.0")]
V = [
    ("main", facts0, engine0, [], None),
    ("a three-year P/E window", facts0, engine0, win(3), None),
    ("a two-year P/E window", facts0, engine0, win(2), None),
    ("the history and the window from FY2005", facts_with(lambda f: start(f, 2005)), engine0, [], None),
    ("the history and the window from FY2006", facts_with(lambda f: start(f, 2006)), engine0, [], None),
    ("FY2008 at EUR 0.97, without its charges", facts_with(eps(2008, 0.97)), engine0, [], None),
    ("FY2008 left out as a distorted year too (FY2007's EPS stands in 2010)", facts_with(eps(2008, None)), engine0, [], None),
    ("FY2009 kept, at its last quarter's EUR 0.12, instead of left out", facts_with(eps(2009, 0.12)), engine0, [], None),
    ("FY2012 at EUR 2.78, without the shares issued to customers", facts_with(eps(2012, 2.78)), engine0, [], None),
    ("FY2012 at EUR 2.50, without its tax benefit and the costs of the offer", facts_with(eps(2012, 2.50)), engine0, [], None),
    ("the last four quarters' EPS as current-year EPS while positive", facts0, engine0, TTM_PAIR, None),
    ("the vendor's factor of November 2012 left in", facts_with(lambda f: (f["later_price_series_fixes"][0].update(factor=[1, 1]), f["price_basis"].update(high_low={}))), engine0, [], None),
    ("both vendor's factors left in", facts_with(lambda f: ([x.update(factor=[1, 1]) for x in [f["price_series_fix"], *f["later_price_series_fixes"]]], f["price_basis"].update(high_low={}))), engine0, [], None),
    ("Q4 2009 margins against Q4 2008's as reported", facts_with(reported_base), engine0, [], None),
    ("research costs net of the customers' contributions", facts_with(net_rd), engine0, [], None),
    ("every sales outlook read as words", facts_with(words), engine0, [], None),
    ("the outlook's growth capped at +30%, rule T's median", facts0, sub(engine0, CAP), [], None),
    ("Q4 2011: the year's sales outlook not used", facts_with(q4_2011("words")), engine0, [], None),
    ("Q4 2011: 'above EUR 1.1 billion' read as EUR 1.1 billion", facts_with(q4_2011("level")), engine0, [], None),
    ("no net buyback in BASE", facts0, sub(engine0, BUY), [], None),
    ("BULL and XBULL growth at BASE's rate", facts0, sub(engine0, [("_CAGR_ALL if _CAGR_ALL is not None else -math.inf,", FLAT), ("max(_RUNS) if _RUNS else -math.inf,", FLAT)]), [], None),
    ("BEAR at flat EPS", facts0, sub(engine0, [("min([0.0] + EPS_YOY),", "0.0,")]), [], None),
    ("every data signal at BEAR", facts0, sub(engine0, sig(-99999.0)), [], None),
    ("every data signal at XBULL", facts0, sub(engine0, sig(99999.0)), [], None),
]
exec(compile(_src[_src.index("K, N = map(int, os.environ"):], "sens_asml.py (main)", "exec"))
