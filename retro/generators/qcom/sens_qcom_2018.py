#!/usr/bin/env python3
"""How far each QCOM 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a scratch
folder) and classify offline with retro_tool's own classifier. No outcome is read. Four processes, about a minute.

    python3 retro/generators/qcom/sens_qcom_2018.py <scratch-out>

The helpers (src_with, classify_all, set_years, scale_print, reprior) are sens_qcom_2010.py's own, run up to its list of variants.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "sens_qcom_2010.py"), encoding="utf-8") as _fh:
    _t = _fh.read()
_s = _t[:_t.index("\nSPECTRUM = {")].replace('weekly_dates("2010-01-04", "2013-12-31"', 'weekly_dates("2018-01-01", "2021-12-31"')
_s += "\n" + _t[_t.index("\ndef scale_print(p"):_t.index("\ndef week53(f)")]
exec(compile(_s, "sens_qcom_2010.py", "exec"))


def years(m, keep=lambda v: True):
    """EPS of some years replaced (a number: in the history at it; None: out of it, its own days out of the window too)."""
    def fn(f):
        for v in [v for v in f["history_vintages"] if v["published"] >= "2017-11-01"]:      # the earlier ones are not in force on any date of the range
            ys = set(v["revenue_usd_b"])
            for y, e in m.items():
                if y in ys and keep(v):
                    v["eps_normalized"].pop(y, None)
                    v.setdefault("eps_excluded", {}).pop(y, None)
                    if e is None:
                        v["eps_excluded"][y] = "variant"
                    else:
                        v["eps_normalized"][y] = e
        for p in f["prints"]:
            p.pop("fy_actual", None)       # each 10-K came the same evening
    return fn


def both(*fns):
    def fn(f):
        for x in fns:
            x(f)
    return fn


GP = ("sales_prior_m", "gross_profit_prior_m", "op_income_prior_m")


def print_less(f, q, qn, amt):
    """An amount of revenue out of a quarter's own print and out of the year-ago column a year later."""
    if q:
        scale_print(print_(f, q), less=amt)
    if qn:
        p = print_(f, qn)
        for x in GP:
            p["raw"][x] -= amt
        scale_print(p)


def guides_without(f):    # the two ranges at the releases' own non-GAAP revenue rows, and the two later ranges against a year-ago quarter without the settlement
    for q, lv, back in (("Q2 FY19", [4700.0, 5500.0], 0.0), ("Q2 FY20", None, 4723.0), ("Q3 FY20", [5500.0, 6300.0], 0.0), ("Q3 FY21", None, 1841.0)):
        g = guide(f, q)
        if lv:
            g["level_m"] = lv
        reprior(g, g["prior_sales_m"] - back)


def prints_without(f):
    print_less(f, "Q3 FY19", "Q3 FY20", 4723.0)
    print_less(f, "Q4 FY20", "Q4 FY21", 1841.0)


def blackberry(f):        # the $974M reduction of Q2 FY17 out of the year-ago quarter of the Q2 FY18 range and print
    g = guide(f, "Q1 FY18")
    reprior(g, g["prior_sales_m"] + 974.0)
    print_less(f, None, "Q2 FY18", -974.0)


def week14(f):            # the 14-week quarter (Q4 FY18) at 13/14 of its figures
    scale_print(print_(f, "Q4 FY18"), cur=13 / 14)
    scale_print(print_(f, "Q4 FY19"), prior=13 / 14)
    g = guide(f, "Q3 FY19")
    reprior(g, g["prior_sales_m"] * 13 / 14)


def unrevised(f):
    f["history_vintages"] = [v for v in f["history_vintages"] if v["published"] != "2019-01-31"]
    years({"2017": 1.65})(f)


def feb2018(lo, hi):      # the estimate of the 8-K of February 20, 2018 (it assumes that NXP closes) read as a guide for fiscal 2019
    def fn(f):
        f["guides"].append(dict(fy=2019, published="2018-02-20", source="QC80", doc="8-K of February 20, 2018", eps_guide=[lo, hi], eps_quote="variant", eps_guide_note="variant", eps_non_gaap="variant", eps_adjustments="variant"))
        f["guides"].sort(key=lambda g: g["published"])
    return fn


NOSUS = (('        assert sus and qg, (as_of, "no fiscal-year revenue range', '        assert qg, (as_of, "no fiscal-year revenue range'),)
LAST = ('        eps_now = eps_hist[last_fy]\n', '        eps_now = round(sum(p["eps_q"] for p in public[-4:]), 6)\n        eps_now = eps_now if eps_now > 0 else eps_hist[last_fy]\n')
KEEP18 = ('    window = [d for d in window if fy(d) not in excluded]\n', '    eps.update({y: eps_now if y > last_fy else eps_hist[y - 1] for y in excluded})\n')
NONGAAP = {"2006": 1.64, "2007": 2.01, "2008": 2.25, "2009": 1.31, "2010": 2.46, "2011": 3.20, "2012": 3.71, "2013": 4.51, "2014": 5.27, "2015": 4.66, "2016": 4.44, "2017": 4.28, "2018": 3.69, "2019": 3.54, "2020": 4.19, "2021": 8.54}
add("FY2018 in the history without its listed items ($2.46, derived)", years({"2018": 2.46}))
add("FY2018 in the history at the company's non-GAAP $3.69", years({"2018": 3.69}))
add("FY2018's own days kept in the P/E window, at FY2017's EPS", src=src_with(KEEP18))
add("FY2017 out of the history too (FY2016's $3.81 stands)", years({"2017": None}))
add("FY2017 without its three listed items ($3.13, derived)", years({"2017": 3.13}))
add("FY2019 out of the history (the benefits-only reading; FY2017's $1.64 stands)", years({"2019": None}))
add("FY2019 without its listed items, net ($1.96, derived)", years({"2019": 1.96}))
add("FY2020 without the Huawei item ($3.15, derived)", years({"2020": 3.15}))
add("FY2018, FY2019 and FY2020 all without their listed items (derived)", years({"2018": 2.46, "2019": 1.96, "2020": 3.15}))
add("the FY2019 estimate of February 2018 as a guide ($4.47-5.22)", feb2018(4.47, 5.22), src=src_with(*NOSUS))
add("the same less the $0.08 of accretion it gives for NXP ($4.39-5.14)", feb2018(4.39, 5.14), src=src_with(*NOSUS))
add("the revision of January 2019 ignored", unrevised)
add("the guided ranges without the Apple and Huawei settlements (the releases' non-GAAP revenue)", guides_without)
add("the prints without the two settlements", prints_without)
add("ranges and prints without the two settlements", both(guides_without, prints_without))
add("Q2 FY17 without the BlackBerry reduction, as the year-ago quarter", blackberry)
add("the 14-week quarter (Q4 FY18) at 13/14 of its figures", week14)
add("the last four quarters' EPS (the last full year's where they sum to a loss)", src=src_with(LAST))
add("the company's non-GAAP EPS for FY2006-FY2021", years(NONGAAP))
add("FY2009 without the settlement, the fine and the tax benefit ($1.57, derived)", years({"2009": 1.57}))
add("FY2009 out of the history as a distorted year", years({"2009": None}))
for lab, new in (("no next-quarter range (BASE on the latest quarter's growth)", '[latest["sales_pct"]] * 2'), ("BASE at the low end of the next-quarter range", '[min(g["yoy_pct"])] * 2'),
                 ("BASE at the high end of the next-quarter range", '[max(g["yoy_pct"])] * 2')):
    add(lab, src=src_with(('        fwd = list(g["yoy_pct"])\n', f'        fwd = {new}\n')))
add("a three-year P/E window", src=src_with(('d > minus_years(as_of, 10) and d >= h["pe_window_start"]', 'd > minus_years(as_of, 3)')))
exec(compile(_t[_t.index("KEYS = ('float(LATEST"):], "sens_qcom_2010.py", "exec"))       # the signal bounds, BULL at BASE's rate, the runner and its table
