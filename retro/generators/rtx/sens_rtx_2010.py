#!/usr/bin/env python3
"""How far each RTX 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/rtx/sens_rtx_2010.py SCRATCH [PART PARTS]     # e.g. 0 2 and 1 2 for two halves, each with the main case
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
dates = B.weekly_dates("2010-01-01", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def sub(text, pairs):
    for old, new in pairs:
        assert text.count(old) == 1, old
        text = text.replace(old, new)
    return text


def run(v):
    name, facts, eng, pairs, prices = v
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
            mod.build(d, facts, prices or raw, spx, eng, out)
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


def add_guide(f, fy, published, source, **kw):
    g = dict(next(x for x in f["guides"] if x["source"] == source), fy=fy, published=published, eps_guide=None, eps_guide_note=None, rev_guide_usd_b=None, note=None)
    g.update(kw)
    f["guides"].append(g)
    f["guides"].sort(key=lambda x: x["published"])


def neutral_segment(f):
    for p in f["prints"]:
        if p.get("carrier_name"):                # growth of 0%: BASE on Carrier's thresholds
            p["raw"].update(carrier_m=100, carrier_prior_m=100)
            p["carrier_pct"] = 0.0


def drop(f, key, test):
    f[key] = [x for x in f[key] if not test(x)]


def base_guide_kept(f):
    guides(f, lambda g: g.update(eps_guide=None, rev_guide_usd_b=None) if g["source"] == "UT39" else None)


def ex2009(f):
    """The $0.46 the Q4 2009 release gives, added back."""
    for h in f["history_vintages"]:
        if "2009" in h["eps_normalized"]:
            h["eps_normalized"]["2009"] = round(h["eps_normalized"]["2009"] + 0.46, 4)
            h["eps_detail"]["2009"]["printed"] = round(h["eps_detail"]["2009"]["printed"] + 0.46, 4)
    for p in f["prints"]:
        a = p.get("fy_actual", {})
        if a.get("fy") == 2009:
            a["eps_normalized"] += 0.46
        if "2009" in a.get("restates", {}):
            a["restates"]["2009"]["eps"] += 0.46


def no_restates(f):
    for p in f["prints"]:
        p.get("fy_actual", {}).pop("restates", None)


sig = lambda v: [(f'_f(LATEST["{k}"])', v) for k in ("carrier_pct", "pw_pct", "sales_pct", "segm_bp", "ptm_bp")]
WIN = lambda n: [("d > minus_years(as_of, 10) and", f"d > minus_years(as_of, {n}) and")]
FLAT = [('        fwd = [latest["sales_pct"]] * 2\n', '        fwd = [0.5 if cur_fy == 2010 else latest["sales_pct"]] * 2\n')]
V = [
    ("main", facts0, engine0, [], None),
    ("the first signal neutral (BASE) once Carrier is part of a larger segment", facts_with(neutral_segment), engine0, [], None),
    ("no vintage from the 8-K of March 15, 2012 (its guide on the FY2011 10-K's 2011)", facts_with(lambda f: drop(f, "history_vintages", lambda v: v["doc"].startswith("8-K"))), engine0, [], None),
    ("the base-business guide kept to the Q1 2012 release", facts_with(base_guide_kept), engine0, [], None),
    ("0.5% for early 2010 ('flat to slight organic') instead of Q4 2009's growth", facts0, engine0, FLAT, None),
    ("$5.20-5.35 for 2011 from mid-March 2011 (named by the Q1 2011 release, in no filing before it)", facts_with(lambda f: add_guide(f, 2011, "2011-03-17", "UT30", eps_guide=[5.20, 5.35], eps_guide_note="variant")), engine0, [], None),
    ("no year restated by a Q4 release before the 10-K", facts_with(no_restates), engine0, [], None),
    ("2009 at $4.58 ($4.46 in the FY2012 10-K's recast), without its charges net of gains", facts_with(ex2009), engine0, [], None),
    ("no revenue guide: the latest quarter's growth throughout", facts_with(lambda f: guides(f, lambda g: g.update(rev_guide_usd_b=None))), engine0, [], None),
    ("no EPS guide: the last full year's EPS throughout", facts_with(lambda f: guides(f, lambda g: g.update(eps_guide=None))), engine0, [], None),
    ("a five-year P/E window", facts0, engine0, WIN(5), None),
    ("a three-year P/E window", facts0, engine0, WIN(3), None),
    ("no net buyback in BASE", facts0, sub(engine0, [("BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0", "BUYBACK           = 0.0")]), [], None),
    ("every data signal at BEAR", facts0, sub(engine0, sig("-9999.0")), [], None),
    ("every data signal at XBULL", facts0, sub(engine0, sig("9999.0")), [], None),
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
