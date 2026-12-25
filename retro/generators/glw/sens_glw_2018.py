#!/usr/bin/env python3
"""How far each GLW 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (into a scratch folder) and classify
offline with retro_tool's own classifier. No outcome is read. The machinery (sub, run, facts_with, hist14, drop, the signal replacements) is that of
sens_glw.py, sens_glw_2010.py and sens_glw_2014.py.

    python3 retro/generators/glw/sens_glw_2018.py SCRATCH [FIRST LAST]        # variants FIRST to LAST only (0-based), to split the work
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "sens_glw_2014.py"), encoding="utf-8").read()
_src = _src.replace('dates = B.weekly_dates("2014-01-06", "2017-12-31", sorted(raw), facts0["prints"])\nassert len(dates) == 208', 'dates = B.weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])\nassert len(dates) == 209')
exec(compile(_src[:_src.index("V = [\n")], os.path.join(HERE, "sens_glw_2014.py"), "exec"))
assert len(dates) == 209
GAAP18 = {**GAAP14, 2017: None, 2018: 1.13, 2019: 1.07, 2020: None}
# core: 2014 at 93 yen, 2015 to 2017 at 99, from 2018 at 107 (2017 is $1.60 at 107 yen)
CORE18 = {**CORE14, 2017: 1.72, 2018: 1.78, 2019: 1.76, 2020: 1.39}
# the last four quarters; a sum of loss quarters below zero has no P/E, so the last full year stands on those prints
T4 = {q: v if v > 0 else None for q, v in TTM.items()}
QC = {p["quarter"]: float(re.search(r"core figure.*? is \$([\d.]+) against", p["eps_note"])[1]) for p in facts0["prints"] if "core figure" in p["eps_note"]}
C4 = {q: round(sum(QC[x] for x in order[i - 3:i + 1]), 2) for i, q in enumerate(order) if i > 2 and all(x in QC for x in order[i - 3:i + 1])}
# sales of companies bought or newly consolidated, $M a quarter: 3M's Communications Market Division, $200M in the seven months from June 2018 (FY2018 10-K), so about $86M a quarter
# and $57M in the two months of Q2 2019 before its first year was full; Hemlock $31M in Q3 2020 and $163M in Q4 2020 (releases), the last taken for each quarter of 2021
CMD = 200 / 7
BOUGHT = {"Q3 FY18": 3 * CMD, "Q4 FY18": 3 * CMD, "Q1 FY19": 3 * CMD, "Q2 FY19": 2 * CMD, "Q3 FY20": 31, "Q4 FY20": 163}
BOUGHT_G = {("FY18", 11300): 200, ("Q1 FY21", 3000): 163, ("Q2 FY21", 3300): 163, ("Q3 FY21", 3500): 163 - 31}


def reyoy(g, prior=None):
    if prior:
        g["prior_sales_m"] = prior
    g["yoy_pct"] = [round((x / g["prior_sales_m"] - 1) * 100 + 0.0, 1) for x in g["level_m"]]


def organic18(f):
    for g in f["guides"]:
        a = BOUGHT_G.get((g["quarter"], g["level_m"][0]))
        if a:
            g["level_m"] = [x - a for x in g["level_m"]]
            reyoy(g)
    for p in f["prints"]:
        q = p["quarter"]
        if q in BOUGHT:
            x = next(x for x in f["fx_effects"] if x["quarter"] == q)
            now, was = (int(z.replace(",", "")) for z in re.search(r" of \$([\d,]+)M against \$([\d,]+)M", x["doc"]).groups())
            x["sales_pct_ex_fx"], x["published"], x["source"] = round(((now - BOUGHT[q]) / was - 1) * 100, 1), p["published"], p["source"]
    f["fx_effects"].sort(key=lambda x: x["published"])


def reported_base(f):
    s = {p["quarter"]: p["raw"]["sales_m"] for p in f["prints"]}
    for g in f["guides"]:
        if g["published"] >= "2018":
            reyoy(g, 10116 if g["quarter"] == "FY18" else s[g["quarter"].replace("21", "20")])


def core_q120(f):
    next(x for x in f["fx_effects"] if x["quarter"] == "Q1 FY20")["sales_pct_ex_fx"] = round((2529 / 2850 - 1) * 100, 1)


def full_shares(f):          # the preferred shares counted in both years, as the core tables of the two Q4 releases count them
    for h in [*f["history_vintages"], *[p["fy_actual"] for p in f["prints"] if "fy_actual" in p]]:
        d = h["diluted_shares_m"]
        if isinstance(d, dict):
            d.update({y: v for y, v in SH.items() if y in d})
        elif str(h["fy"]) in SH:
            h["diluted_shares_m"] = SH[str(h["fy"])]


SH = {"2017": 1021.0, "2020": 887.0}
WIN = lambda n: [("d > minus_years(as_of, 10)", f"d > minus_years(as_of, {n})")]
CUT = "2018-01-01"
V = [
    ("main", facts0, engine0, [], None),
    ("2017 at the company's core $1.72, the rest GAAP", facts_with(hist14({**GAAP18, 2017: 1.72}, 2006)), engine0, [], None),
    ("2017 without the Tax Act alone ($1.30), the rest GAAP", facts_with(hist14({**GAAP18, 2017: 1.30}, 2006)), engine0, [], None),
    ("2020 kept at $0.54", facts_with(hist14({**GAAP18, 2020: 0.54}, 2006)), engine0, [], None),
    ("2020 at the company's core $1.39, the rest GAAP", facts_with(hist14({**GAAP18, 2020: 1.39}, 2006)), engine0, [], None),
    ("2016 kept at $3.23", facts_with(hist14({**GAAP18, 2016: 3.23}, 2006)), engine0, [], None),
    ("2016 at $1.55, 2017 at $1.72 and 2020 at $1.39, the rest GAAP", facts_with(hist14({**GAAP18, 2016: 1.55, 2017: 1.72, 2020: 1.39}, 2006)), engine0, [], None),
    ("the company's EPS throughout (special items to 2011, core from 2012)", facts_with(hist14(CORE18, 2003)), engine0, [], None),
    ("the distorted years' days kept in the window at the year before", facts0, engine0, KEEP, None),
    ("the last four quarters' EPS as current-year EPS where positive", facts0, engine0, [(EN, f"    eps_now = {T4!r}[latest['quarter']] or eps_hist[last_fy]\n")], None),
    ("the last four quarters' core EPS as current-year EPS, the history GAAP", facts0, engine0, [(EN, f"    eps_now = {C4!r}[latest['quarter']]\n")], None),
    ("the 2018 sales guide left out: the latest quarter's growth", drop("guides", lambda x: x["quarter"] == "FY18"), engine0, [], None),
    ("the guides of 2021 left out: the latest quarter's growth", drop("guides", lambda x: x["published"] >= "2021"), engine0, [], None),
    ("the guides against reported instead of core sales", facts_with(reported_base), engine0, [], None),
    ("growth without bought and newly consolidated companies", facts_with(organic18), engine0, [], None),
    ("growth as reported, currency left in", drop("fx_effects", lambda x: x["published"] >= CUT), engine0, [], None),
    ("Q1 2020 growth on core sales (the contract adjustment out too)", facts_with(core_q120), engine0, [], None),
    ("the share counts of 2017 and 2020 with the preferred shares in", facts_with(full_shares), engine0, [], None),
    ("no net buyback in BASE", facts0, sub(engine0, NOBB), [], None),
    BASERATE,
    ("a five-year P/E window", facts0, engine0, WIN(5), None),
    ("a three-year P/E window", facts0, engine0, WIN(3), None),
    ("the core EPS throughout and a five-year window", facts_with(hist14(CORE18, 2003)), engine0, WIN(5), None),
    ("every data signal at BEAR", facts0, sub(engine0, sig(-99999.0)), [], None),
    ("every data signal at XBULL", facts0, sub(engine0, sig(99999.0)), [], None),
]
if __name__ == "__main__":
    lo, hi = (int(z) for z in sys.argv[2:4]) if len(sys.argv) > 3 else (1, len(V) - 1)
    W = [V[0]] + [v for v in V[lo:hi + 1] if v[0] != "main"]
    if lo <= 1:
        print("last four quarters' EPS:", {q: TTM[q] for q in order[-17:]}, "core:", {q: C4[q] for q in order[-17:]})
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
