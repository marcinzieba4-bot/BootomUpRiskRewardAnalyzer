#!/usr/bin/env python3
"""How far each GE 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/ge/sens_ge_2010.py SCRATCH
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
dates = B.weekly_dates("2010-01-04", "2013-12-31", sorted(raw), facts0["prints"])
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


def ttm(f):
    """The last four quarters' diluted EPS as each release prints them, for the year that has begun, instead of the last full year's."""
    P = f["prints"]
    for i, p in enumerate(P):
        if p["fy"] >= 2010 and p["q"] < 4:
            guide(f, p["fy"], p["published"], "GE28", round(sum(x["eps_q"] for x in P[i - 3:i + 1]), 2))


def fy11(f):
    """2011 without the $0.08 of the preferred stock redemption."""
    for p in f["prints"]:
        a = p.get("fy_actual") or {}
        if a.get("fy") == 2011:
            a["eps_normalized"] = 1.31
        if "2011" in a.get("restates", {}):
            a["restates"]["2011"]["eps_normalized"] = 1.32
    for h in f["history_vintages"]:
        if "2011" in h["eps_normalized"]:
            v = round(h["eps_normalized"]["2011"] + 0.08, 2)
            h["eps_normalized"]["2011"] = v
            h["eps_detail"]["2011"].update(printed=v)


def no_restates(f):
    for p in f["prints"]:
        (p.get("fy_actual") or {}).pop("restates", None)


FWD = '        fwd = [latest["sales_pct"]] * 2\n'
EX = {"Q2 2011": 7.0, "Q3 2011": 12.0, "Q4 2011": 4.0, "Q1 2012": 4.0}      # each release's own growth without NBC Universal
sig = lambda v: [(f'_f(LATEST["{k}"])', v) for k in ("ind_pct", "fin_pct", "sales_pct", "segm_bp", "ptm_bp")]
WIN = lambda n: [("d > minus_years(as_of, 10) and", f"d > minus_years(as_of, {n}) and")]
STEP = [("MARGIN_CONTRIB    = (FY_MARGIN_BASE - PREV_FY_MARGIN) / FY_MARGIN_BASE if MARGIN_GUIDED else 0.0",
         "MARGIN_CONTRIB    = (0.005 if FY_E == 'FY2012E' else 0.007) / (PREV_FY_MARGIN / 100) if 'industrial segments:' in GUIDE_TEXT else 0.0")]
V = [
    ("main", facts0, engine0, []),
    ("the last four quarters' EPS instead of the last full year's", facts_with(ttm), engine0, []),
    ("2012 at $1.35, a tenth above 2011 ('double-digit')", facts_with(lambda f: guide(f, 2012, "2012-01-20", "GE42", 1.353)), engine0, []),
    ("2011 without the $0.08 of the preferred stock redemption", facts_with(fy11), engine0, []),
    ("the year before not restated by the Q4 releases", facts_with(no_restates), engine0, []),
    ("no segment recast", facts_with(lambda f: f.update(segment_recasts=[])), engine0, []),
    ("BASE without NBC Universal in the four quarters from Q2 2011, as the releases state it", facts0, engine0, [(FWD, f'        fwd = [{EX!r}.get(latest["quarter"], latest["sales_pct"])] * 2\n')]),
    ("BASE flat instead of the latest quarter's growth", facts0, engine0, [(FWD, "        fwd = [0.0] * 2\n")]),
    ("BASE on the last full year's revenue growth", facts0, engine0, [(FWD, '        fwd = [h["prev_fy_sales_growth"]] * 2\n')]),
    ("the industrial segments' margin step (+50bp, +70bp) as the company's", facts0, sub(engine0, STEP), []),
    ("BEAR without the fall of 2009 (the next worst year)", facts0, sub(engine0, [("for y in _FY[1:] if y - 1 in EPS_NORM]\n_RY", "for y in _FY[1:] if y - 1 in EPS_NORM and y != 2009]\n_RY")]), []),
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
