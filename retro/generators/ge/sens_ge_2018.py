#!/usr/bin/env python3
"""How far each GE 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/ge/sens_ge_2018.py SCRATCH
"""
import contextlib
import copy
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
dates = B.weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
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


SPLIT = "2021-08-02"      # an EPS figure put in for a date from then on is on the shares after the reverse split
KS = {2017: "GE84", 2018: "GE93", 2019: "GE100", 2020: "GE106"}


def own(ranges):
    """Current-year EPS from the midpoint of each range for Adjusted EPS, until it is withdrawn."""
    def fn(f):
        for day, fy, eps in ranges:
            guide(f, fy, day, "GE85", eps)
    return fn


MID = [("2018-02-26", 2018, 1.035), ("2019-07-31", 2019, 0.60), ("2020-01-29", 2020, 0.55), ("2021-01-26", 2021, 0.20), (SPLIT, 2021, 1.60), ("2021-10-26", 2021, 1.95)]


def years(eps):
    """Excluded years in the history at figures of their own: {year: (from its Q4 release, from each later vintage or restatement)}."""
    def fn(f):
        for p in f["prints"]:
            a = p.get("fy_actual") or {}
            if a.get("fy") in eps and a["fy"] >= 2017:
                a["eps_normalized"] = eps[a["fy"]][0]
                a.pop("excluded_note"), a.pop("excluded_source")
            for y, r in a.get("restates", {}).items():
                if int(y) in eps and r["eps_normalized"] is None:
                    r["eps_normalized"] = eps[int(y)][1]
        for h in f["history_vintages"]:
            for y, (first, later) in eps.items():
                if str(y) in h["eps_excluded"] and h["published"] >= "2018-01-01":
                    del h["eps_excluded"][str(y)]
                    v = first if h["published"] < f"{y + 2}-01-01" else later
                    h["eps_normalized"] = dict(sorted({**h["eps_normalized"], str(y): v}.items()))
                    h["eps_detail"][str(y)] = {"printed": v, "source": KS[y], "divided_by": 1}
    return fn


both = lambda *fs: lambda f: [g(f) for g in fs]
ADJ = {2017: (1.05, 1.00), 2018: (0.65, 0.57), 2019: (0.65, 0.61)}
PEN = {2017: (0.82, 0.82), 2018: (0.40, 0.32), 2019: (0.39, 0.35)}       # Adjusted EPS less the non-operating benefit costs it leaves out


def ttm(f):
    """The last four quarters' diluted EPS as the releases print them, where it is a profit."""
    P = f["prints"]
    for i, p in enumerate(P):
        if p["fy"] >= 2018 and p["q"] < 4:
            s = sum(x["eps_q"] * (8 if x["published"] < SPLIT <= p["published"] else 1) for x in P[i - 3:i + 1])
            if s > 0.005:
                guide(f, p["fy"], p["published"], "GE85", round(s, 2))
                if p["published"] < SPLIT and p["fy"] == 2021 and p["q"] == 2:
                    guide(f, 2021, SPLIT, "GE85", round(s * 8, 2))


def no_recast(f):
    f["history_vintages"] = [h for h in f["history_vintages"] if h["doc"] != "8-K of April 13, 2018"]


def fy16(eps):
    """2016 at one figure throughout, with no restatement."""
    def fn(f):
        for h in f["history_vintages"]:
            if h["published"] >= "2018-01-01":
                h["eps_normalized"]["2016"] = h["eps_detail"]["2016"]["printed"] = eps
    return fn


def late_dividend(f):
    f["dividends"] = [dict(d, published="2019-01-31") if d["source"] == "GE92" else d for d in f["dividends"]]


FWD = '        fwd = [latest["sales_pct"]] * 2\n'
sig = lambda v: [(f'_f(LATEST["{k}"])', v) for k in ("ind_pct", "fin_pct", "sales_pct", "segm_bp", "ptm_bp")]
WIN = lambda n: [("d > minus_years(as_of, 10) and", f"d > minus_years(as_of, {n}) and")]
BEARX = lambda ys: sub(engine0, [("for y in _FY[1:] if y - 1 in EPS_NORM]\n_RY", f"for y in _FY[1:] if y - 1 in EPS_NORM and y not in {ys}]\n_RY")])
V = [
    ("main", facts0, engine0, []),
    ("current-year EPS from the ranges for Adjusted EPS, history unchanged", facts_with(own(MID)), engine0, []),
    ("2017-2019 in the history at Adjusted EPS, no range used", facts_with(years(ADJ)), engine0, []),
    ("2017-2019 at Adjusted EPS and the ranges used", facts_with(both(years(ADJ), own(MID))), engine0, []),
    ("2017-2020 at Adjusted EPS (2020 $0.01) and the ranges used", facts_with(both(years({**ADJ, 2020: (0.01, 0.01)}), own(MID))), engine0, []),
    ("2017-2019 at Adjusted EPS less the benefit costs it leaves out", facts_with(years(PEN)), engine0, []),
    ("2020 in the history at $0.59, as reported", facts_with(years({2020: (0.59, 0.59)})), engine0, []),
    ("the last four quarters' EPS where it is a profit", facts_with(ttm), engine0, []),
    ("2016 at $1.00 throughout, never restated", facts_with(fy16(1.00)), engine0, []),
    ("the 8-K of April 13, 2018 not a vintage", facts_with(no_recast), engine0, []),
    ("BASE flat instead of the latest quarter's growth", facts0, engine0, [(FWD, "        fwd = [0.0] * 2\n")]),
    ("BASE on the last full year's revenue growth", facts0, engine0, [(FWD, '        fwd = [h["prev_fy_sales_growth"]] * 2\n')]),
    ("BEAR without the seam between 2010 and 2011", facts0, BEARX("(2011,)"), []),
    ("BEAR without the seam and the fall of 2009", facts0, BEARX("(2009, 2011)"), []),
    ("no change in the share count in BASE", facts0, sub(engine0, [("BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0", "BUYBACK           = 0.0")]), []),
    ("$0.12 a quarter kept to the Q4 2018 release", facts_with(late_dividend), engine0, []),
    ("Yahoo's factor for the Wabtec distribution left in the prices", facts0, engine0, [('if d < x["effective"] else hlc for', 'if False else hlc for')]),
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
