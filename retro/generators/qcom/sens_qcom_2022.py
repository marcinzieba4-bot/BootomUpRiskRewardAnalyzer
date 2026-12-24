#!/usr/bin/env python3
"""How far each QCOM 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (in memory, into a scratch
folder) and classify offline with retro_tool's own classifier. No outcome is read. Four processes, about two minutes.

    python3 retro/generators/qcom/sens_qcom_2022.py <scratch-out>

The helpers are sens_qcom_2018.py's own (years, both, print_less) and, through it, sens_qcom_2010.py's, run up to its list of variants.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "sens_qcom_2018.py"), encoding="utf-8") as _fh:
    _u = _fh.read()
_u = _u[:_u.index("\nadd(\"FY2018 in the history without")].replace('weekly_dates("2018-01-01", "2021-12-31"', 'weekly_dates("2022-01-03", "2026-12-18"')
_u = _u.replace('_s += "\\n" + _t[', '_s = _s.replace("== 209", "== 259")\n_s += "\\n" + _t[')
exec(compile(_u, "sens_qcom_2018.py", "exec"))


def week14b(f):           # the 14-week quarter (Q4 FY24) at 13/14 of its figures, in its own range too
    scale_print(print_(f, "Q4 FY24"), cur=13 / 14)
    scale_print(print_(f, "Q4 FY25"), prior=13 / 14)
    g = guide(f, "Q3 FY25")
    reprior(g, g["prior_sales_m"] * 13 / 14)
    g = guide(f, "Q3 FY24")
    g["level_m"] = [x * 13 / 14 for x in g["level_m"]]
    reprior(g, g["prior_sales_m"])


def dispute(f):           # the settled licensing dispute ($143M) out of the Q2 FY25 range (its non-GAAP row), print and year-ago quarter
    g = guide(f, "Q1 FY25")
    g["level_m"] = [10200.0, 11000.0]
    reprior(g, g["prior_sales_m"])
    print_less(f, "Q2 FY25", "Q2 FY26", 143.0)
    g = guide(f, "Q1 FY26")
    reprior(g, g["prior_sales_m"] - 143.0)


KEEP25 = ('    window = [d for d in window if fy(d) not in excluded]\n',
          '    window = [d for d in window if fy(d) not in excluded or fy(d) == 2025]\n    eps.update({y: eps_hist[2024] for y in excluded if y == 2025})\n')
NG = {**NONGAAP, "2022": 12.53, "2023": 8.43, "2024": 10.22, "2025": 12.03, "2026": 10.54}
add("FY2025 in the history at its GAAP $5.01", years({"2025": 5.01}))
add("FY2025 in the history without the tax charge ($10.30 on the release's $5.29, derived)", years({"2025": 10.30}))
add("FY2025 in the history at the company's non-GAAP $12.03", years({"2025": 12.03}))
add("FY2025's own days kept in the P/E window, at FY2024's EPS", src=src_with(KEEP25))
add("FY2026 without the tax benefit ($7.38, derived)", years({"2026": 7.38}))
add("FY2026 out of the history as a distorted year (FY2024's $8.94 stands)", years({"2026": None}))
add("FY2025 and FY2026 both without the tax item ($10.30, $7.38; derived)", years({"2025": 10.30, "2026": 7.38}))
add("FY2017 out of the history (its own days too)", years({"2017": None}))
add("FY2017 without its three listed items ($3.13, derived)", years({"2017": 3.13}))
add("FY2018 in the history without its listed items ($2.46, derived)", years({"2018": 2.46}))
add("FY2018 in the history at the company's non-GAAP $3.69", years({"2018": 3.69}))
add("FY2019 out of the history (the benefits-only reading)", years({"2019": None}))
add("FY2019 without its listed items, net ($1.96, derived)", years({"2019": 1.96}))
add("FY2022 without the reversed fine ($10.44, derived)", years({"2022": 10.44}))
add("FY2023 without the restructuring charges ($7.05, derived)", years({"2023": 7.05}))
add("EPS on net income, discontinued operations included (FY2022-FY2024)", years({"2022": 11.37, "2023": 6.42, "2024": 8.97}))
add("every year from FY2017 without its listed items (derived)", years({"2017": 3.13, "2018": 2.46, "2019": 1.96, "2020": 3.15, "2022": 10.44, "2023": 7.05, "2025": 10.30, "2026": 7.38}))
add("the company's non-GAAP EPS for FY2006-FY2026", years(NG))
add("the last four quarters' EPS (the last full year's where they sum to a loss)", src=src_with(LAST))
add("the 14-week quarter (Q4 FY24) at 13/14 of its figures and range", week14b)
add("Q2 FY25 without the $143M of the settled dispute, range and print", dispute)
for lab, new in (("no next-quarter range (BASE on the latest quarter's growth)", '[latest["sales_pct"]] * 2'), ("BASE at the low end of the next-quarter range", '[min(g["yoy_pct"])] * 2'),
                 ("BASE at the high end of the next-quarter range", '[max(g["yoy_pct"])] * 2')):
    add(lab, src=src_with(('        fwd = list(g["yoy_pct"])\n', f'        fwd = {new}\n')))
for n_, w_ in ((3, "three"), (5, "five")):
    add(f"a {w_}-year P/E window", src=src_with(('d > minus_years(as_of, 10) and d >= h["pe_window_start"]', f'd > minus_years(as_of, {n_})')))
exec(compile(_t[_t.index("KEYS = ('float(LATEST"):], "sens_qcom_2010.py", "exec"))       # the signal bounds, BULL at BASE's rate, the runner and its table
