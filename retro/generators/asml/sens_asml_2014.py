#!/usr/bin/env python3
"""How far each ASML 2014-2017 judgement call moves the classes: rebuild the 208 dates with one encoding changed (into a scratch folder) and classify
offline with retro_tool's own classifier. No outcome is read. The helpers are sens_asml.py's and sens_asml_2010.py's own, taken from their sources.

    PART=k/n python3 retro/generators/asml/sens_asml_2014.py SCRATCH      # every nth variant, the main case with each part
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src, _src10 = (open(os.path.join(HERE, f), encoding="utf-8").read() for f in ("sens_asml.py", "sens_asml_2010.py"))
_part = lambda a, b, s=_src: s[s.index(a):s.index(b)]
exec(compile(_part("import contextlib", "dates = B.weekly_dates("), "sens_asml.py (set-up)", "exec"))
dates = B.weekly_dates("2014-01-06", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 208
exec(compile(_part("tax = T.load_taxonomy()", "def fy08(eps):"), "sens_asml.py (helpers)", "exec"))
exec(compile(_part("win = lambda n:", "FLAT = "), "sens_asml.py (window, signals)", "exec"))
exec(compile(_part("FLAT = \"-math", "def reported_base(f):", _src10), "sens_asml_2010.py (one year's EPS)", "exec"))
exec(compile(_part("def words(f):", "def q4_2011(how):", _src10), "sens_asml_2010.py (words)", "exec"))
exec(compile(_part("_e = {p[", "V = [", _src10), "sens_asml_2010.py (four quarters, cap, buyback)", "exec"))
exec(compile(_part("def level(g, x, prior, label):", "# systems times"), "sens_asml.py (level)", "exec"))


def net_rd(f):
    """R&D net of the customers' contributions, in both quarters compared."""
    oth = {}
    for p in f["prints"]:
        m = re.search(r"other income of €([\d.]+)M", p["margin_note"])
        oth[p["quarter"]] = round(float(m.group(1)) * 1000) if m else 0
    for p in f["prints"]:
        if p["fy"] < 2013:
            continue
        r = p["raw"]
        r["rd_k"] -= oth[p["quarter"]]
        r["rd_prior_k"] -= oth[f"{p['quarter'][:2]} FY{p['fy'] % 100 - 1:02d}"]
        g, o = ((a / b - 1) * 100 for a, b in ((r["sales_k"], r["sales_prior_k"]), (r["rd_k"] + r["sga_k"], r["rd_prior_k"] + r["sga_prior_k"])))
        p.update(opex_pct=round(o, 1), opex_gap_pp=round(o - g, 1))


def year_first(f):
    """The year's net sales instead of the next quarter's where a release gives both: EUR 5.6 billion for 2014 (from 2014-07-16), +25% for 2017 (from 2017-07-19)."""
    for g in f["guides"]:
        if g["published"] in ("2014-07-16", "2014-10-15"):
            for k in ("level_m", "yoy_pct", "prior_sales_m", "prior_source", "prior_label"):
                g.pop(k, None)
            g.update(fy_level_m=[5600, 5600], fy_prior_sales_m=5245.3, fy_growth_pct=[round((5600 / 5245.3 - 1) * 100, 1)] * 2)
        elif g["published"] in ("2017-07-19", "2017-10-18"):
            for k in ("level_m", "yoy_pct", "prior_sales_m", "prior_source", "prior_label"):
                g.pop(k, None)
            g.update(fy_growth_pct=[25, 25])


def factors(n):
    def fn(f):
        for x in ([f["price_series_fix"]] + f["later_price_series_fixes"])[-n:]:
            x.update(factor=[1, 1])
        f["price_basis"].update(high_low={})
    return fn


V = [
    ("main", facts0, engine0, [], None),
    ("a three-year P/E window", facts0, engine0, win(3), None),
    ("a two-year P/E window", facts0, engine0, win(2), None),
    ("the history and the window from FY2006", facts_with(lambda f: start(f, 2006)), engine0, [], None),
    ("the history and the window from FY2010", facts_with(lambda f: start(f, 2010)), engine0, [], None),
    ("FY2008 at EUR 0.97, without its charges", facts_with(eps(2008, 0.97)), engine0, [], None),
    ("FY2008 left out as a distorted year too", facts_with(eps(2008, None)), engine0, [], None),
    ("FY2009 kept, at its last quarter's EUR 0.12, instead of left out", facts_with(eps(2009, 0.12)), engine0, [], None),
    ("FY2012 at EUR 2.50, without its tax benefit and the costs of the offer", facts_with(eps(2012, 2.50)), engine0, [], None),
    ("FY2013 at EUR 2.56, without the costs and the accounting of the purchase of Cymer", facts_with(eps(2013, 2.56)), engine0, [], None),
    ("FY2016 at EUR 3.41, without the currency gain and the costs of the purchase of HMI", facts_with(eps(2016, 3.41)), engine0, [], None),
    ("the last four quarters' EPS as current-year EPS", facts0, engine0, TTM_PAIR, None),
    ("the vendor's factor of November 2012 left in", facts_with(factors(1)), engine0, [], None),
    ("both vendor's factors left in", facts_with(factors(2)), engine0, [], None),
    ("research costs net of the customers' contributions", facts_with(net_rd), engine0, [], None),
    ("every sales outlook read as words", facts_with(words), engine0, [], None),
    ("the outlook's growth capped at +30%, rule T's median", facts0, sub(engine0, CAP), [], None),
    ("the year's sales outlook before the next quarter's, 2014 and 2017", facts_with(year_first), engine0, [], None),
    ("no net buyback in BASE", facts0, sub(engine0, BUY), [], None),
    ("BULL and XBULL growth at BASE's rate", facts0, sub(engine0, [("_CAGR_ALL if _CAGR_ALL is not None else -math.inf,", FLAT), ("max(_RUNS) if _RUNS else -math.inf,", FLAT)]), [], None),
    ("BEAR at flat EPS", facts0, sub(engine0, [("min([0.0] + EPS_YOY),", "0.0,")]), [], None),
    ("every data signal at BEAR", facts0, sub(engine0, sig(-99999.0)), [], None),
    ("every data signal at XBULL", facts0, sub(engine0, sig(99999.0)), [], None),
]
exec(compile(_src[_src.index("K, N = map(int, os.environ"):], "sens_asml.py (main)", "exec"))
