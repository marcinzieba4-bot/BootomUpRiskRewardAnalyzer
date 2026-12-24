#!/usr/bin/env python3
"""How far each ASML 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (into a scratch folder) and classify
offline with retro_tool's own classifier. No outcome is read. The helpers are those of the earlier sens_asml files, taken from their sources.

    PART=k/n python3 retro/generators/asml/sens_asml_2018.py SCRATCH      # every nth variant, the main case with each part; about a minute a part of 8
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src, _src10, _src14 = (open(os.path.join(HERE, f), encoding="utf-8").read() for f in ("sens_asml.py", "sens_asml_2010.py", "sens_asml_2014.py"))
_part = lambda a, b, s=_src: s[s.index(a):s.index(b)]
exec(compile(_part("import contextlib", "dates = B.weekly_dates("), "sens_asml.py (set-up)", "exec"))
dates = B.weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
exec(compile(_part("tax = T.load_taxonomy()", "def fy08(eps):"), "sens_asml.py (helpers)", "exec"))
exec(compile(_part("win = lambda n:", "FLAT = "), "sens_asml.py (window, signals)", "exec"))
exec(compile(_part("FLAT = \"-math", "def reported_base(f):", _src10), "sens_asml_2010.py (one year's EPS)", "exec"))
exec(compile(_part("def words(f):", "def q4_2011(how):", _src10), "sens_asml_2010.py (words)", "exec"))
exec(compile(_part("_e = {p[", "V = [", _src10), "sens_asml_2010.py (four quarters, cap, buyback)", "exec"))
exec(compile(_part("def factors(n):", "\nV = [\n", _src14), "sens_asml_2014.py (factors)", "exec"))
KEEP = ("level_m", "yoy_pct", "prior_sales_m", "prior_source", "prior_label", "withheld")


def not_restated(f):
    """FY2016 and FY2017 as first reported throughout (EUR 3.44 and 4.91)."""
    with_20f(f)
    for h in f["history_vintages"]:
        for y, e, r in (("2016", 3.44, 6.794752), ("2017", 4.91, 9.0528)):
            if y in h["eps_normalized"]:
                h["eps_normalized"][y], h["revenue_eur_b"][y] = e, r


def with_20f(f):
    """The restated years only from the 20-F of 2019-02-06."""
    for p in f["prints"]:
        p.get("fy_actual", {}).pop("restates", None)
        p.get("fy_actual", {}).pop("restates_note", None)


def april_2020(x):
    """The withheld outlook of 2020-04-15 read as sales at x times the year-ago quarter's."""
    def fn(f):
        g = next(g for g in f["guides"] if g.get("withheld"))
        del g["withheld"]
        level(g, round(2567.9 * x, 1), 2567.9, "Q2 FY19")
    return fn


exec(compile(_part("def level(g, x, prior, label):", "# systems times"), "sens_asml.py (level)", "exec"))


def year_first(f):
    """2021's growth for the year ("towards 30%", "around 35%", "approaching 35%") instead of the next quarter's level."""
    for g in f["guides"]:
        x = {"2021-04-21": 30, "2021-07-21": 35, "2021-10-20": 35}.get(g["published"])
        if x:
            for k in KEEP:
                g.pop(k, None)
            g.update(fy=2021, fy_growth_pct=[x, x])


def net_rd(f):
    """R&D net of the customers' contributions in both quarters compared (nil from 2018)."""
    oth = {p["quarter"]: round(float(m.group(1)) * 1000) for p in f["prints"] if (m := re.search(r"other income of €([\d.]+)M", p["margin_note"]))}
    for p in f["prints"]:
        if p["fy"] in (2017, 2018):
            r = p["raw"]
            r["rd_k"] -= oth.get(p["quarter"], 0)
            r["rd_prior_k"] -= oth.get(f"{p['quarter'][:2]} FY{p['fy'] % 100 - 1:02d}", 0)
            g, o = ((a / b - 1) * 100 for a, b in ((r["sales_k"], r["sales_prior_k"]), (r["rd_k"] + r["sga_k"], r["rd_prior_k"] + r["sga_prior_k"])))
            p.update(opex_pct=round(o, 1), opex_gap_pp=round(o - g, 1))


def interims(f):
    """The dividend as the sum of the last final and the last interim from each interim's release."""
    for d, s, x in (("2019-10-16", "AM86", 3.15), ("2020-10-14", "AM92", 2.55), ("2021-10-20", "AM99", 3.35)):
        f["dividends"].append({"published": d, "source": s, "annual": x, "note": "x"})
    f["dividends"].sort(key=lambda v: v["published"])


V = [
    ("main", facts0, engine0, [], None),
    ("a three-year P/E window", facts0, engine0, win(3), None),
    ("a two-year P/E window", facts0, engine0, win(2), None),
    ("the history and the window from FY2010", facts_with(lambda f: start(f, 2010)), engine0, [], None),
    ("the history and the window from FY2013", facts_with(lambda f: start(f, 2013)), engine0, [], None),
    ("FY2008 left out as a distorted year too", facts_with(eps(2008, None)), engine0, [], None),
    ("FY2009 kept, at its last quarter's EUR 0.12, instead of left out", facts_with(eps(2009, 0.12)), engine0, [], None),
    ("FY2016 and FY2017 as first reported throughout", facts_with(not_restated), engine0, [], None),
    ("FY2016 and FY2017 restated only from the 20-F of 2019-02-06", facts_with(with_20f), engine0, [], None),
    ("FY2018 at EUR 6.35, without the charge for Nikon after tax", facts_with(eps(2018, 6.35)), engine0, [], None),
    ("FY2019 at EUR 5.82, taxed at FY2018's rate", facts_with(eps(2019, 5.82)), engine0, [], None),
    ("the last four quarters' EPS as current-year EPS", facts0, engine0, TTM_PAIR, None),
    ("the vendor's factor of November 2012 left in", facts_with(factors(1)), engine0, [], None),
    ("every sales outlook read as words", facts_with(words), engine0, [], None),
    ("the outlook's growth capped at +30%", facts0, sub(engine0, CAP), [], None),
    ("the withheld outlook of April 2020 read as flat sales", facts_with(april_2020(1.0)), engine0, [], None),
    ("the withheld outlook of April 2020 read as sales down 20%", facts_with(april_2020(0.8)), engine0, [], None),
    ("the outlook of January 2020 standing in spite of the update of 2020-03-30", facts_with(lambda f: f["guides"].remove(next(g for g in f["guides"] if g["source"] == "AM89"))), engine0, [], None),
    ("the year's sales growth before the next quarter's in 2021", facts_with(year_first), engine0, [], None),
    ("research costs net of the customers' contributions", facts_with(net_rd), engine0, [], None),
    ("interim dividends counted from their release", facts_with(interims), engine0, [], None),
    ("no net buyback in BASE", facts0, sub(engine0, BUY), [], None),
    ("BULL and XBULL growth at BASE's rate", facts0, sub(engine0, [("_CAGR_ALL if _CAGR_ALL is not None else -math.inf,", FLAT), ("max(_RUNS) if _RUNS else -math.inf,", FLAT)]), [], None),
    ("BEAR at flat EPS", facts0, sub(engine0, [("min([0.0] + EPS_YOY),", "0.0,")]), [], None),
    ("every data signal at BEAR", facts0, sub(engine0, sig(-99999.0)), [], None),
    ("every data signal at XBULL", facts0, sub(engine0, sig(99999.0)), [], None),
]
exec(compile(_src[_src.index("K, N = map(int, os.environ"):], "sens_asml.py (main)", "exec"))
