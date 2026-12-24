#!/usr/bin/env python3
"""How far each RTX 2014-2017 judgement call moves the classes: rebuild the 209 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/rtx/sens_rtx_2014.py SCRATCH [PART PARTS]     # e.g. 0 2 and 1 2 for two halves, each with the main case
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
import build_rtx as B  # noqa: E402
import retro_tool as T  # noqa: E402

OUT = sys.argv[1]
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
dates = B.weekly_dates("2014-01-01", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()
# the change of the segment margin on the company's adjusted figures, bp (gen_rtx_2014.py writes them to DIR/adjusted_margins.json)
ADJ_BP = {"Q4 2013": 196.0, "Q1 2014": 90.0, "Q2 2014": 87.0, "Q3 2014": 57.0, "Q4 2014": 126.0, "Q1 2015": 26.0, "Q2 2015": -49.0, "Q3 2015": -41.0,
          "Q4 2015": -112.0, "Q1 2016": -104.0, "Q2 2016": -30.0, "Q3 2016": -106.0, "Q4 2016": -46.0, "Q1 2017": -75.0, "Q2 2017": -109.0, "Q3 2017": -78.0}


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
        mod = types.ModuleType("build_rtx_variant")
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


def guides(f, fn):
    for g in f["guides"]:
        fn(g)


def neutral_segment(f):
    for p in f["prints"]:
        if p.get("carrier_name"):                # growth of 0%: BASE on Carrier's thresholds
            p["raw"].update(carrier_m=100, carrier_prior_m=100)
            p["carrier_pct"] = 0.0


def reported_eps(f):
    """2014-2016 as reported from continuing operations; the guides stay the company's adjusted ranges."""
    r = {}
    for h in f["history_vintages"]:
        for y, d in h["eps_detail"].items():
            if "reported" in d:
                r[y] = d["printed"] = h["eps_normalized"][y] = d["reported"]
    for p in f["prints"]:
        a = p.get("fy_actual", {})
        if a.get("fy") in (2015, 2016):
            a["eps_normalized"] = r[str(a["fy"])]
            for y, x in a.get("restates", {}).items():
                x["eps"] = r[y]


def ex2009(f):
    for h in f["history_vintages"]:
        if "2009" in h["eps_normalized"]:
            h["eps_normalized"]["2009"] = round(h["eps_normalized"]["2009"] + 0.46, 4)
            h["eps_detail"]["2009"]["printed"] = round(h["eps_detail"]["2009"]["printed"] + 0.46, 4)


def with_sikorsky(f, sales):
    """$6.45-6.60 with Sikorsky (Q2 2015 release) to the Q3 2015 release; sales: $65-66 billion stand as long."""
    guides(f, lambda g: g.update(eps_guide=[6.45, 6.60], **({"rev_guide_usd_b": None} if sales else {})) if g["source"] in ("UT62", "UT63") else None)


def without_from_june(f):
    guides(f, lambda g: g.update(eps_guide=[6.35, 6.55], rev_guide_usd_b=[58, 59]) if g["source"] == "UT61" else None)


def no_restates(f):
    for p in f["prints"]:
        p.get("fy_actual", {}).pop("restates", None)


def drop_reaffirm(f):
    f["guides"] = [g for g in f["guides"] if g["source"] not in ("UT56", "UT63", "UT65", "UT70", "UT72", "UT79")]


sig = lambda v: [(f'_f(LATEST["{k}"])', v) for k in ("carrier_pct", "pw_pct", "sales_pct", "segm_bp", "ptm_bp")]
WIN = lambda n: [("d > minus_years(as_of, 10) and", f"d > minus_years(as_of, {n}) and")]
# 2014 without Sikorsky by the FY2014 10-K's segment table: 65.100 less 7.451 (the Q4 2015 release then prints 57.900, eliminations included)
LIKE = [("    last_rev = rev[max(rev)]\n", "    last_rev = rev[max(rev)] - (7.451 if '2015-07-21' <= as_of < '2016-01-27' else 0)\n")]
MARGIN = [('_f(LATEST["segm_bp"])', f'{ADJ_BP!r}[LATEST["quarter"]] if LATEST["quarter"] in {ADJ_BP!r} else _f(LATEST["segm_bp"])')]
V = [
    ("main", facts0, engine0, []),
    ("2014-2016 EPS as reported ($6.65, $4.53, $6.13), the guides adjusted", facts_with(reported_eps), engine0, []),
    ("the 2015 sales guide without Sikorsky read on 2014 without it ($57.649B)", facts0, engine0, LIKE),
    ("$6.45-6.60 with Sikorsky from July to October 2015, the sales guide as built", facts_with(lambda f: with_sikorsky(f, False)), engine0, []),
    ("$6.45-6.60 and $65-66B with Sikorsky from July to October 2015", facts_with(lambda f: with_sikorsky(f, True)), engine0, []),
    ("the figures without Sikorsky already from June 15, 2015", facts_with(without_from_june), engine0, []),
    ("the segment margin change on the company's adjusted figures", facts0, sub(engine0, MARGIN), []),
    ("the first signal neutral (BASE)", facts_with(neutral_segment), engine0, []),
    ("no year restated by a Q4 release before the 10-K", facts_with(no_restates), engine0, []),
    ("no 8-K guide outside the releases but June 2015's", facts_with(drop_reaffirm), engine0, []),
    ("2009 without its charges net of gains ($0.46 added back)", facts_with(ex2009), engine0, []),
    ("no revenue guide: the latest quarter's growth throughout", facts_with(lambda f: guides(f, lambda g: g.update(rev_guide_usd_b=None))), engine0, []),
    ("no EPS guide: the last full year's EPS throughout", facts_with(lambda f: guides(f, lambda g: g.update(eps_guide=None))), engine0, []),
    ("a five-year P/E window", facts0, engine0, WIN(5)),
    ("a three-year P/E window", facts0, engine0, WIN(3)),
    ("no net buyback in BASE", facts0, sub(engine0, [("BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0", "BUYBACK           = 0.0")]), []),
    ("every data signal at BEAR", facts0, sub(engine0, sig("-9999.0")), []),
    ("every data signal at XBULL", facts0, sub(engine0, sig("9999.0")), []),
]
if len(sys.argv) > 2:
    k, n = int(sys.argv[2]), int(sys.argv[3])
    V = V[:1] + V[1:][k::n]
    OUT = os.path.join(OUT, f"part{k}")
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
