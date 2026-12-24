#!/usr/bin/env python3
"""How far each QCOM 2014-2017 judgement call moves the classes: rebuild the 208 dates with one encoding changed (in memory, into a scratch
folder) and classify offline with retro_tool's own classifier. No outcome is read. Four processes, about a minute.

    python3 retro/generators/qcom/sens_qcom_2014.py <scratch-out>

The helpers (src_with, classify_all, set_years, scale_print, reprior) are sens_qcom_2010.py's own, run up to its list of variants.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "sens_qcom_2010.py"), encoding="utf-8") as _fh:
    _s = _fh.read()
_s = _s[:_s.index("\nSPECTRUM = {")].replace('weekly_dates("2010-01-04", "2013-12-31"', 'weekly_dates("2014-01-06", "2017-12-31"').replace("len(dates) == 209", "len(dates) == 208")
with open(os.path.join(HERE, "sens_qcom_2010.py"), encoding="utf-8") as _fh:
    _t = _fh.read()
_s += "\n" + _t[_t.index("\ndef drop_2009(f)"):_t.index("\ndef week53(f)")]
exec(compile(_s, "sens_qcom_2010.py", "exec"))

G15 = ("8-K of February 9, 2015", "Q2 FY15 release", "Q3 FY15 release")      # the fiscal 2015 ranges with the NDRC charge in them
by_doc = lambda f, d: next(g for g in f["guides"] if g["doc"] == d)


def shift_docs(docs, dx):
    def fn(f):
        for d in docs:
            g = by_doc(f, d)
            g["eps_guide"] = [round(x + dx, 2) for x in g["eps_guide"]]
    return fn


def both(*fns):
    def fn(f):
        for x in fns:
            x(f)
    return fn


TOTAL = {"2007": 1.95, "2008": 1.90, "2009": 0.95, "2010": 1.96, "2011": 2.52, "2012": 3.51, "2014": 4.65}


def non_gaap(f):          # the company's own figures where the releases print them, GAAP before fiscal 2006
    set_years(lambda v: {"2006": 1.64, "2007": 2.01, "2008": 2.25, "2009": 1.31, "2010": 2.46, "2011": 3.20, "2012": 3.71, "2013": 4.51, "2014": 5.27, "2015": 4.66, "2016": 4.44, "2017": 4.28})(f)
    for g in f["guides"]:
        if g.get("eps_guide") and g["published"] >= "2013-11-01":
            t = g["eps_non_gaap"]
            g["eps_guide"] = [4.85, 5.05] if "8-K" in g["doc"] else [float(x) for x in re.findall(r"\d+\.\d+", t)][-2:]


def drop_2017(f):         # the latest year out as a distorted one (the NKE FY2018 encoding): revenue and shares stay, fiscal 2016's EPS stands
    for v in f["history_vintages"]:
        v["eps_normalized"].pop("2017", None)
    for p in f["prints"]:
        if p["quarter"] == "Q4 FY17":
            p.pop("fy_actual")


def from_year2(y0):
    def fn(f):
        for v in f["history_vintages"]:
            if v["published"] < "2013-01-01":      # not in force on any date of the range
                continue
            for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
                v[k] = {y: x for y, x in v[k].items() if int(y) >= y0}
            v["pe_window_start"] = max(v["pe_window_start"], B.fiscal_year_end(y0 - 1))
    return fn


def blackberry(f):        # the $974M reduction to revenue out of Q2 FY17's own print
    scale_print(print_(f, "Q2 FY17"), less=-974.0)


def lg_licences(f):       # $266M (Q2 FY16) and $235M (Q3 FY16) of one-off licence revenue out of their prints, the year-ago columns and the guides against them
    for q, qn, prev, amt in (("Q2 FY16", "Q2 FY17", "Q1 FY17", 266.0), ("Q3 FY16", "Q3 FY17", "Q2 FY17", 235.0)):
        scale_print(print_(f, q), less=amt)
        p = print_(f, qn)
        for x in ("sales_prior_m", "gross_profit_prior_m", "op_income_prior_m"):
            p["raw"][x] -= amt
        scale_print(p)
        g = guide(f, prev)
        reprior(g, g["prior_sales_m"] - amt)


def april_cut(f):         # a bound, not a fact: no filing gives the amount
    g = guide(f, "Q2 FY17")
    g["level_m"] = [x - 500.0 for x in g["level_m"]]
    reprior(g, g["prior_sales_m"])


LAST = ('        eps_now = eps_hist[last_fy]\n', '        eps_now = round(sum(p["eps_q"] for p in public[-4:]), 6)\n')
add("FY2017 out of the history as a distorted year (FY2016's $3.81 stands)", drop_2017, src=src_with(
    *FREE, ('    cur_fy = max(eps_hist) + 1\n', '    cur_fy = max(int(y) for y in h["revenue_usd_b"]) + 1\n'),
    ('d >= h["pe_window_start"]]\n', 'd >= h["pe_window_start"] and not (cur_fy == 2018 and fiscal_year(d) == 2017)]\n')))
add("FY2017 without its three listed items ($3.14, derived)", set_years(lambda v: {"2017": 3.14}))
add("the fiscal 2015 ranges from February 2015 without the $0.58 NDRC charge the filing states in them (derived)", shift_docs(G15, 0.58))
add("the same, and FY2015 without its listed items in the history ($3.97, derived)", both(shift_docs(G15, 0.58), set_years(lambda v: {"2015": 3.97})))
add("the fiscal 2014 ranges less the $0.25 Omnitracs gain (derived)", shift_docs(("Q1 FY14 release", "Q2 FY14 release", "Q3 FY14 release"), -0.25))
add("total GAAP EPS in the history, discontinued operations included", set_years(lambda v: TOTAL))
add("the company's non-GAAP EPS for FY2006-FY2017 and its non-GAAP guides", non_gaap)
add("the last four quarters' EPS where no yearly range is given (from 2015-11-06)", src=src_with(LAST))
add("FY2009 without the settlement, the fine and the tax benefit ($1.57, derived)", set_years(lambda v: {"2009": 1.57}))
add("FY2009 out of the history as a distorted year", drop_2009, src=src_with(*FREE, ('d >= h["pe_window_start"]]\n', 'd >= h["pe_window_start"] and fiscal_year(d) != 2009]\n')))
add("the history and the window from FY2010 (after FY2009)", from_year2(2010), src=src_with(*FREE))
add("Q2 FY17 without the $974M BlackBerry reduction to revenue", blackberry)
add("Q2 and Q3 FY16 without $266M and $235M of one-off licence revenue", lg_licences)
add("a hypothetical $0.5B off the Q3 FY17 revenue range (the unfiled April 2017 update; the amount is in no filing)", april_cut)
add("a guided margin step derived from the operating income and revenue ranges of one release (FY2015)", src=src_with(
    ('    margin_guided, fy_margin_base = False, h["prev_fy_op_margin"]\n',
     '    go = go if go and go.get("rev_guide_m") else None\n    margin_guided = bool(go)\n'
     '    fy_margin_base = round(sum(go["op_income_guide_m"]) / sum(go["rev_guide_m"]) * 100, 4) if go else h["prev_fy_op_margin"]\n')))
for lab, new in (("no next-quarter range (BASE on the latest quarter's growth)", '[latest["sales_pct"]] * 2'), ("BASE at the low end of the next-quarter range", '[min(g["yoy_pct"])] * 2'),
                 ("BASE at the high end of the next-quarter range", '[max(g["yoy_pct"])] * 2')):
    add(lab, src=src_with(('        fwd = list(g["yoy_pct"])\n', f'        fwd = {new}\n')))
add("a three-year P/E window", src=src_with(('d > minus_years(as_of, 10) and d >= h["pe_window_start"]', 'd > minus_years(as_of, 3)')))
exec(compile(_t[_t.index("KEYS = ('float(LATEST"):], "sens_qcom_2010.py", "exec"))       # the signal bounds, BULL at BASE's rate, the runner and its table
