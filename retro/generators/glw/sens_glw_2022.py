#!/usr/bin/env python3
"""How far each GLW 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (into a scratch folder) and classify
offline with retro_tool's own classifier. No outcome is read. The machinery (sub, run, facts_with, hist14, drop, reyoy, the signal replacements) is
that of the four older scripts.

    python3 retro/generators/glw/sens_glw_2022.py SCRATCH [FIRST LAST]        # variants FIRST to LAST only (0-based), to split the work
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "sens_glw_2018.py"), encoding="utf-8").read()
exec(compile(_src[:_src.index("V = [\n")], os.path.join(HERE, "sens_glw_2018.py"), "exec"))
dates = B.weekly_dates("2022-01-03", "2026-12-18", sorted(raw), facts0["prints"])
assert len(dates) == 259
GAAP22 = {**GAAP18, 2021: 1.28, 2022: 1.54, 2023: None, 2024: None, 2025: 1.83}
CORE22 = {**CORE18, 2021: 2.07, 2022: 2.09, 2023: 1.70, 2024: 1.96, 2025: 2.52}
PLAIN22 = {2023: 1.15, 2024: 1.10}          # without the plain one-offs alone (gen_glw_2022.py prints them): both years would pass the one-off test on that reading
H = lambda new, y0=2006, base=GAAP22: facts_with(hist14({**base, **new}, y0))
S0 = {p["quarter"]: p["raw"]["sales_m"] for p in facts0["prints"]}


def reported22(f):
    for g in f["guides"]:
        if g["published"] >= "2022":
            reyoy(g, S0[g["prior_label"]])


def yen25(f):          # the guides of April to October 2025 are at 120 yen, their base at 107: about 3 points of growth, on display sales of a quarter of the total
    for g in f["guides"]:
        if g["quarter"] in ("Q2 FY25", "Q3 FY25", "Q4 FY25"):
            g["prior_sales_m"] = round(g["prior_sales_m"] * 0.97)
            reyoy(g)


V = [
    ("main", facts0, engine0, [], None),
    ("2023 kept at $0.68, 2024 out", H({2023: 0.68}), engine0, [], None),
    ("2024 kept at $0.58, 2023 out", H({2024: 0.58}), engine0, [], None),
    ("2023 and 2024 kept as reported", H({2023: 0.68, 2024: 0.58}), engine0, [], None),
    ("2023 and 2024 without the plain one-offs alone ($1.15, $1.10), the rest GAAP", H(PLAIN22), engine0, [], None),
    ("2023 and 2024 at the core $1.70 and $1.96, the rest GAAP", H({2023: 1.70, 2024: 1.96}), engine0, [], None),
    ("2016 kept at $3.23", H({2016: 3.23}), engine0, [], None),
    ("2016, 2017 and 2020 at the core figure, the rest GAAP", H({2016: 1.55, 2017: 1.72, 2020: 1.39}), engine0, [], None),
    ("all five distorted years at the core figure, the rest GAAP", H({2016: 1.55, 2017: 1.72, 2020: 1.39, 2023: 1.70, 2024: 1.96}), engine0, [], None),
    ("the company's EPS throughout", facts_with(hist14(CORE22, 2003)), engine0, [], None),
    ("the distorted years' days kept in the window at the year before", facts0, engine0, KEEP, None),
    ("the last four quarters' EPS as current-year EPS", facts0, engine0, [(EN, f"    eps_now = {T4!r}[latest['quarter']] or eps_hist[last_fy]\n")], None),
    ("the last four quarters' core EPS as current-year EPS, the history GAAP", facts0, engine0, [(EN, f"    eps_now = {C4!r}[latest['quarter']]\n")], None),
    ("no guide used: the latest quarter's growth as reported", drop("guides", lambda x: x["published"] >= "2021-10"), engine0, [], None),
    ("the guides against reported instead of core sales", facts_with(reported22), engine0, [], None),
    ("the guide update of July 2024 left out", drop("guides", lambda x: "July 8, 2024" in x["doc"]), engine0, [], None),
    ("the guides of 2025 three points higher (the yen rate)", facts_with(yen25), engine0, [], None),
    ("no net buyback in BASE", facts0, sub(engine0, NOBB), [], None),
    BASERATE,
    ("a five-year P/E window", facts0, engine0, WIN(5), None),
    ("a three-year P/E window", facts0, engine0, WIN(3), None),
    ("the core EPS throughout and a five-year window", facts_with(hist14(CORE22, 2003)), engine0, WIN(5), None),
    ("every data signal at BEAR", facts0, sub(engine0, sig(-99999.0)), [], None),
    ("every data signal at XBULL", facts0, sub(engine0, sig(99999.0)), [], None),
]
if __name__ == "__main__":
    lo, hi = (int(z) for z in sys.argv[2:4]) if len(sys.argv) > 3 else (1, len(V) - 1)
    W = [V[0]] + [v for v in V[lo:hi + 1] if v[0] != "main"]
    if lo <= 1:
        print("last four quarters' EPS:", {q: TTM[q] for q in order[-21:]}, "core:", {q: C4[q] for q in order[-21:]})
    with Pool(min(4, os.cpu_count() or 1)) as pool:
        R = dict(pool.map(run, W, chunksize=1))
    base = R["main"]
    if lo <= 1:
        print("main:", dict(Counter(x[0] for x in base.values())), dict(Counter(x[1] for x in base.values())))
    for name, *_ in W[1:]:
        r = R[name]
        ch = [d for d in dates if r[d][0] != base[d][0]]
        print(f"{name}: {len(ch)} classes {dict(Counter(f'{base[d][0]}->{r[d][0]}' for d in ch))} {ch[0] + '..' + ch[-1] if ch else ''}; "
              f"{sum(r[d][1] != base[d][1] for d in dates)} tiers", flush=True)
