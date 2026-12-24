#!/usr/bin/env python3
"""How far each ASML 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (into a scratch folder) and classify
offline with retro_tool's own classifier. No outcome is read. The helpers are those of the earlier sens_asml files, taken from their sources.

    PART=k/n python3 retro/generators/asml/sens_asml_2022.py SCRATCH      # every nth variant, the main case with each part; under a minute a part of 8
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src, _src10, _src14, _src18 = (open(os.path.join(HERE, f), encoding="utf-8").read() for f in ("sens_asml.py", "sens_asml_2010.py", "sens_asml_2014.py", "sens_asml_2018.py"))
_part = lambda a, b, s=_src: s[s.index(a):s.index(b)]
exec(compile(_part("import contextlib", "dates = B.weekly_dates("), "sens_asml.py (set-up)", "exec"))
dates = B.weekly_dates("2022-01-03", "2026-12-18", sorted(raw), facts0["prints"])
assert len(dates) == 259
exec(compile(_part("tax = T.load_taxonomy()", "def fy08(eps):"), "sens_asml.py (helpers)", "exec"))
exec(compile(_part("win = lambda n:", "FLAT = "), "sens_asml.py (window, signals)", "exec"))
exec(compile(_part("FLAT = \"-math", "def reported_base(f):", _src10), "sens_asml_2010.py (one year's EPS)", "exec"))
exec(compile(_part("def words(f):", "def q4_2011(how):", _src10), "sens_asml_2010.py (words)", "exec"))
exec(compile(_part("_e = {p[", "V = [", _src10), "sens_asml_2010.py (four quarters, cap, buyback)", "exec"))
exec(compile(_part("def factors(n):", "\nV = [\n", _src14), "sens_asml_2014.py (factors)", "exec"))
KEEP = ("level_m", "yoy_pct", "prior_sales_m", "prior_source", "prior_label", "withheld")
# a year's net sales beside the quarter's in each release: growth in percent, or a level in EUR millions and the year before's; "over 25%" is one-sided, so no figure
YEAR = {"2022-01-19": 20, "2022-04-20": 20, "2022-07-20": 10, "2022-10-19": (21100, 21100, 18611.0), "2023-07-19": 30, "2023-10-18": 30, "2024-01-24": 0, "2024-04-17": 0, "2024-07-17": 0, "2024-10-15": (28000, 28000, 27558.5),
        "2025-01-29": (30000, 35000, 28262.9), "2025-04-16": (30000, 35000, 28262.9), "2025-07-16": 15, "2025-10-15": 15, "2026-01-28": (34000, 39000, 32667.3), "2026-04-15": (36000, 40000, 32667.3),
        "2026-07-15": (43000, 45000, 32667.3), "2026-10-14": (44000, 45000, 32667.3)}


def year_first(f):
    """The year's net sales instead of the next quarter's level, where a release gives them as a figure."""
    for g in f["guides"]:
        x = YEAR.get(g["published"])
        if x is not None:
            for k in KEEP:
                g.pop(k, None)
            g.update(fy=int(g["published"][:4]), fy_growth_pct=[x, x] if isinstance(x, int) else [round((v / x[2] - 1) * 100 + 0.0, 1) for v in x[:2]])


def fast_shipments(f):
    """The EUR 2 billion of sales shipped but not counted in the outlook for Q1 2022 added to it."""
    g = next(g for g in f["guides"] if g["published"] == "2022-01-19")
    g["level_m"] = [x + 2000 for x in g["level_m"]]
    g["yoy_pct"] = [round((x / g["prior_sales_m"] - 1) * 100 + 0.0, 1) for x in g["level_m"]]


def no_gain(f):
    """Q4 2021's operating result without the gain of EUR 213.7 million, in its own quarter and as the year-ago figure of Q4 2022."""
    for p in f["prints"]:
        r, k = p["raw"], {"Q4 FY21": "op_income_k", "Q4 FY22": "op_income_prior_k"}.get(p["quarter"])
        if k:
            r[k] -= 213700
            om, om0 = r["op_income_k"] / r["sales_k"] * 100, r["op_income_prior_k"] / r["sales_prior_k"] * 100
            p.update(op_margin=round(om, 2), op_margin_bp=round((om - om0) * 100 + 0.0, 1))


def interims(f):
    """The dividend as four times the last quarterly interim from each interim's release (from July 2022)."""
    for d, s, x in (("2022-07-20", "AM105", 1.37), ("2023-07-19", "AM111", 1.45), ("2024-07-17", "AM116", 1.52), ("2025-07-16", "AM122", 1.60), ("2026-07-15", "AM127", 1.88)):
        f["dividends"].append({"published": d, "source": s, "annual": round(4 * x, 2), "note": "x"})
    f["dividends"].sort(key=lambda v: v["published"])


V = [
    ("main", facts0, engine0, [], None),
    ("a three-year P/E window", facts0, engine0, win(3), None),
    ("a two-year P/E window", facts0, engine0, win(2), None),
    ("a five-year P/E window", facts0, engine0, win(5), None),
    ("the history and the window from FY2013", facts_with(lambda f: start(f, 2013)), engine0, [], None),
    ("the history and the window from FY2016", facts_with(lambda f: start(f, 2016)), engine0, [], None),
    ("FY2021 at EUR 13.81, without the gain on Berliner Glas subsidiaries", facts_with(eps(2021, 13.81)), engine0, [], None),
    ("FY2012 at EUR 2.50, without its tax benefit", facts_with(eps(2012, 2.50)), engine0, [], None),
    ("FY2018 at EUR 6.35, without the charge for Nikon after tax", facts_with(eps(2018, 6.35)), engine0, [], None),
    ("the last four quarters' EPS as current-year EPS", facts0, engine0, TTM_PAIR, None),
    ("the vendor's factor of November 2012 left in", facts_with(factors(1)), engine0, [], None),
    ("every sales outlook read as words", facts_with(words), engine0, [], None),
    ("the outlook's growth capped at +30%", facts0, sub(engine0, CAP), [], None),
    ("the year's sales before the next quarter's where given as a figure", facts_with(year_first), engine0, [], None),
    ("the outlook for Q1 2022 with the EUR 2 billion of fast shipments", facts_with(fast_shipments), engine0, [], None),
    ("Q4 2021's operating margin without the gain on Berliner Glas subsidiaries", facts_with(no_gain), engine0, [], None),
    ("quarterly interim dividends times four from their release", facts_with(interims), engine0, [], None),
    ("no net buyback in BASE", facts0, sub(engine0, BUY), [], None),
    ("BULL and XBULL growth at BASE's rate", facts0, sub(engine0, [("_CAGR_ALL if _CAGR_ALL is not None else -math.inf,", FLAT), ("max(_RUNS) if _RUNS else -math.inf,", FLAT)]), [], None),
    ("BEAR at flat EPS", facts0, sub(engine0, [("min([0.0] + EPS_YOY),", "0.0,")]), [], None),
    ("every data signal at BEAR", facts0, sub(engine0, sig(-99999.0)), [], None),
    ("every data signal at XBULL", facts0, sub(engine0, sig(99999.0)), [], None),
]
exec(compile(_src[_src.index("K, N = map(int, os.environ"):], "sens_asml.py (main)", "exec"))
