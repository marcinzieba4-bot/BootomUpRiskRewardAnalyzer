#!/usr/bin/env python3
"""How far each GE 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/ge/sens_ge_2022.py SCRATCH
"""
import contextlib
import copy
import functools
import io
import json
import os
import runpy
import shutil
import sys
import types
from collections import Counter
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
import build_ge as B  # noqa: E402
import retro_tool as T  # noqa: E402

OUT = sys.argv[1]
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
B.retro_tool.chart = functools.lru_cache(maxsize=None)(B.retro_tool.chart)      # the cached response is parsed once, not per date
dates = B.weekly_dates("2022-01-03", "2026-12-18", sorted(raw), facts0["prints"])
assert len(dates) == 259
tax = T.load_taxonomy()


def sub(text, pairs):
    for old, new in pairs:
        assert text.count(old) == 1, old
        text = text.replace(old, new)
    return text


def run(v):
    name, facts, eng, pairs = v
    out = os.path.join(OUT, "".join(c if c.isalnum() else "_" for c in name)[:60])
    shutil.rmtree(out, ignore_errors=True)
    mod = B
    if pairs:
        mod = types.ModuleType("build_ge_variant")
        mod.__file__ = B.__file__
        exec(compile(sub(open(B.__file__, encoding="utf-8").read(), pairs), B.__file__, "exec"), mod.__dict__)
    res = {}
    for d in dates:
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            mod.build(d, facts, raw, spx, eng, out)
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


def guide(f, fy, published, source, eps):
    f["guides"].append(dict(next(x for x in f["guides"] if x["source"] == source), fy=fy, published=published, eps_guide=[eps, eps], eps_guide_note="variant", note=None))
    f["guides"].sort(key=lambda x: x["published"])


# midpoints of the ranges for Adjusted EPS, from the filing that prints each
MID = [("2021-10-26", 2021, 1.95), ("2022-01-25", 2022, 3.15), ("2022-10-25", 2022, 2.60), ("2023-01-24", 2023, 1.80), ("2023-04-25", 2023, 1.85), ("2023-07-25", 2023, 2.20), ("2023-10-24", 2023, 2.60),
       ("2024-04-23", 2024, 3.925), ("2024-07-23", 2024, 4.075), ("2024-10-22", 2024, 4.275), ("2025-01-23", 2025, 5.275), ("2025-07-17", 2025, 5.70), ("2025-10-21", 2025, 6.10), ("2026-01-22", 2026, 7.25),
       ("2026-07-16", 2026, 7.75), ("2026-10-20", 2026, 8.05)]


def own(ranges):
    def fn(f):
        for day, fy, eps in ranges:
            guide(f, fy, day, "GE112", eps)
    return fn


def years(eps):
    """Years at figures of their own: {year: [(from, EPS), ...]}, each vintage and Q4 release at the latest one public on its day; before the first the year stays as it is."""
    def at(y, day):
        v = [e for d, e in eps.get(y, []) if d <= day]
        return v[-1] if v else None

    def fn(f):
        for p in f["prints"]:
            a = p.get("fy_actual") or {}
            v = at(a.get("fy"), p["published"])
            if v is not None:
                a["eps_normalized"] = v
                a.pop("excluded_note", 0), a.pop("excluded_source", 0)
            for y, r in a.get("restates", {}).items():
                if at(int(y), p["published"]) is not None:
                    r["eps_normalized"] = at(int(y), p["published"])
        for h in f["history_vintages"]:
            for y in eps:
                v = at(y, h["published"])
                if v is not None and str(y) in {**h["eps_excluded"], **h["eps_normalized"]}:
                    h["eps_excluded"].pop(str(y), 0)
                    h["eps_normalized"] = dict(sorted({**h["eps_normalized"], str(y): v}.items()))
                    h["eps_detail"][str(y)] = {"printed": v, "source": "GE112", "divided_by": 1}
    return fn


both = lambda *fs: lambda f: [g(f) for g in fs]
ADJ = {2021: [("2022-01-25", 1.71)], 2022: [("2023-01-24", 2.62), ("2023-02-15", 0.77), ("2025-02-03", 1.92)], 2023: [("2024-01-23", 2.81), ("2025-01-23", 2.95)]}
ADJ2 = {**ADJ, 2024: [("2025-01-23", 4.60)], 2025: [("2026-01-22", 6.37)]}


def ttm(f):
    """The last four quarters' diluted EPS as the releases print them, where it is a profit."""
    P = f["prints"]
    for i, p in enumerate(P):
        if (p["fy"], p["q"]) >= (2021, 3) and p["q"] < 4:
            s = sum(x["eps_q"] * (8 if x["published"] < "2021-08-02" else 1) for x in P[i - 3:i + 1])
            if s > 0.005:
                guide(f, p["fy"], p["published"], "GE112", round(s, 2))


def without(*docs):
    return lambda f: f.update(history_vintages=[h for h in f["history_vintages"] if h["doc"] not in docs])


def june(f):
    """Q1 2024 without GE Vernova as the 8-K of June 21, 2024 prints it, against Q1 2023 in the 8-K of April 11 (billions)."""
    P = f["prints"]
    i = next(n for n, p in enumerate(P) if p["quarter"] == "Q1 2024")
    p = copy.deepcopy(P[i])
    p["published"] = "2024-06-21"
    p["raw"].update(rev_m=9000.0, rev_prior_m=7800.0)
    r, mg = p["raw"], lambda x, v: round(x / v * 100 + 0.0, 2)
    p.update(sales_b=9.0, sales_pct=15.4, segm=mg(r["sp_m"], 9000), segm_bp=round((mg(r["sp_m"], 9000) - mg(r["sp_prior_m"], 7800)) * 100 + 0.0, 1),
             ptm=mg(r["pti_m"], 9000), ptm_bp=round((mg(r["pti_m"], 9000) - mg(r["pti_prior_m"], 7800)) * 100, 1))
    P.insert(i + 1, p)


FWD = '        fwd = [latest["sales_pct"]] * 2\n'
sig = lambda v: [(f'_f(LATEST["{k}"])', v) for k in ("ind_pct", "fin_pct", "sales_pct", "segm_bp", "ptm_bp")]
WIN = lambda n: [("d > minus_years(as_of, 10) and", f"d > minus_years(as_of, {n}) and")]
LEFT = [('if d < x["effective"] else hlc for', 'if d < x["effective"] and x["effective"] < "2022" else hlc for')]
HIST = '    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}\n'
SCALE = [(HIST, HIST + '    eps_hist = {y: round(v / math.prod(x["yahoo_numerator"] / x["yahoo_denominator"] for x in dist if x["effective"] > "2022" and y < int(x["effective"][:4])), 4) for y, v in eps_hist.items()}\n')]
V = [
    ("main", facts0, engine0, []),
    ("current-year EPS from the ranges for Adjusted EPS, history unchanged", facts_with(own(MID)), engine0, []),
    ("2021-2023 in the history at Adjusted EPS, no range used", facts_with(years(ADJ)), engine0, []),
    ("2021-2025 at Adjusted EPS and the ranges used", facts_with(both(years(ADJ2), own(MID))), engine0, []),
    ("2022 back at $0.97 from the FY2024 10-K", facts_with(years({2022: [("2025-02-03", 0.97)]})), engine0, []),
    ("2023 in the history as reported", facts_with(years({2023: [("2024-01-23", 7.98), ("2024-04-11", 8.33)]})), engine0, []),
    ("the last four quarters' EPS where it is a profit", facts_with(ttm), engine0, []),
    ("Yahoo's two spin-off factors left in the prices", facts0, engine0, LEFT),
    ("those factors left in and the EPS of the years before each spin-off divided by them", facts0, engine0, LEFT + SCALE),
    ("the two furnished 8-Ks not vintages", facts_with(without("8-K of February 15, 2023", "8-K of April 11, 2024")), engine0, []),
    ("none of the three recast 8-Ks a vintage", facts_with(without("8-K of February 15, 2023", "8-K of April 25, 2023", "8-K of April 11, 2024")), engine0, []),
    ("Q1 2024 without GE Vernova from the 8-K of June 21, 2024", facts_with(june), engine0, []),
    ("the financial side not reported instead of insurance revenues", facts0, sub(engine0, [('_f(LATEST["fin_pct"])', "None")]), []),
    ("BASE flat instead of the latest quarter's growth", facts0, engine0, [(FWD, "        fwd = [0.0] * 2\n")]),
    ("BASE on the last full year's revenue growth", facts0, engine0, [(FWD, '        fwd = [h["prev_fy_sales_growth"]] * 2\n')]),
    ("no change in the share count in BASE", facts0, sub(engine0, [("BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0", "BUYBACK           = 0.0")]), []),
    ("a five-year P/E window", facts0, engine0, WIN(5)),
    ("a three-year P/E window", facts0, engine0, WIN(3)),
    ("every data signal at BEAR", facts0, sub(engine0, sig("-9999.0")), []),
    ("every data signal at XBULL", facts0, sub(engine0, sig("9999.0")), []),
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
