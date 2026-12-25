#!/usr/bin/env python3
"""How far each GE 2014-2017 judgement call moves the classes: rebuild the 208 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/ge/sens_ge_2014.py SCRATCH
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
dates = B.weekly_dates("2014-01-06", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 208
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


def ttm(f):
    """The last four quarters' diluted EPS as each release prints them, for the year that has begun, unless they hold the charges of Q1 2015."""
    P = f["prints"]
    for i, p in enumerate(P):
        four = P[i - 3:i + 1]
        if p["fy"] >= 2014 and p["q"] < 4 and not any(x["quarter"] == "Q1 2015" for x in four):
            guide(f, p["fy"], p["published"], "GE54", round(sum(x["eps_q"] for x in four), 2))


def fy15(eps):
    """2015 in the history at a figure of its own instead of excluded."""
    def fn(f):
        for p in f["prints"]:
            a = p.get("fy_actual") or {}
            if a.get("fy") == 2015:
                a["eps_normalized"] = eps
                a.pop("excluded_note"), a.pop("excluded_source")
        for h in f["history_vintages"]:
            if "2015" in h["eps_excluded"]:
                h["eps_excluded"] = {}
                h["eps_normalized"] = dict(sorted({**h["eps_normalized"], "2015": eps}.items()))
                h["eps_detail"]["2015"] = {"printed": eps, "source": "GE70", "divided_by": 1}
    return fn


def no_restates(f):
    for p in f["prints"]:
        (p.get("fy_actual") or {}).pop("restates", None)


def no_recast(f):
    f["history_vintages"] = [h for h in f["history_vintages"] if h["doc"] not in ("8-K of May 8, 2015", "8-K of August 7, 2015")]


def cut(f):
    f["dividends"].append(dict(f["dividends"][-1], published="2017-11-13", quarterly=0.12))


FWD = '        fwd = [latest["sales_pct"]] * 2\n'
EX = {"Q1 2015": -3.1}      # the release's own growth without the GE Capital exit impacts
sig = lambda v: [(f'_f(LATEST["{k}"])', v) for k in ("ind_pct", "fin_pct", "sales_pct", "segm_bp", "ptm_bp")]
WIN = lambda n: [("d > minus_years(as_of, 10) and", f"d > minus_years(as_of, {n}) and")]
GD = lambda fy, day, eps: facts_with(lambda f: guide(f, fy, day, "GE54", eps))
V = [
    ("main", facts0, engine0, []),
    ("the last four quarters' EPS instead of the last full year's (not where they hold Q1 2015)", facts_with(ttm), engine0, []),
    ("2017 at $1.65, the target on its own basis", GD(2017, "2017-02-27", 1.65), engine0, []),
    ("2017 at $1.41, that target less the company's two estimates", GD(2017, "2017-02-27", 1.41), engine0, []),
    ("2015 at $1.15, the industrial businesses alone", GD(2015, "2015-04-10", 1.15), engine0, []),
    ("2015 in the history at $0.17, as reported", facts_with(fy15(0.17)), engine0, []),
    ("2015 in the history at $0.94, with the $7.7 billion of charges added back", facts_with(fy15(0.94)), engine0, []),
    ("2015 in the history at $1.31, Industrial operating + Verticals", facts_with(fy15(1.31)), engine0, []),
    ("the 8-Ks of May and August 2015 not vintages", facts_with(no_recast), engine0, []),
    ("the year before not restated by the Q4 releases", facts_with(no_restates), engine0, []),
    ("BASE without the GE Capital exit impacts in Q1 2015, as the release prints it", facts0, engine0, [(FWD, f'        fwd = [{EX!r}.get(latest["quarter"], latest["sales_pct"])] * 2\n')]),
    ("BASE flat instead of the latest quarter's growth", facts0, engine0, [(FWD, "        fwd = [0.0] * 2\n")]),
    ("BASE on the last full year's revenue growth", facts0, engine0, [(FWD, '        fwd = [h["prev_fy_sales_growth"]] * 2\n')]),
    ("BEAR without the fall of 2009 (the next worst year)", facts0, sub(engine0, [("for y in _FY[1:] if y - 1 in EPS_NORM]\n_RY", "for y in _FY[1:] if y - 1 in EPS_NORM and y != 2009]\n_RY")]), []),
    ("no change in the share count in BASE", facts0, sub(engine0, [("BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0", "BUYBACK           = 0.0")]), []),
    ("$0.12 a quarter from 2017-11-13 (no filing of the range states it)", facts_with(cut), engine0, []),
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
