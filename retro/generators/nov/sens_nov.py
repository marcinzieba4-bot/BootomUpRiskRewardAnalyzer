#!/usr/bin/env python3
"""How far each NOV 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a scratch
folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/nov/sens_nov.py <scratch-out>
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
import build_nov as B  # noqa: E402
import retro_tool as T  # noqa: E402

OUT = sys.argv[1]
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
dates = B.weekly_dates("2008-01-01", "2009-12-31", sorted(B.trading_days(B.SYMBOL)), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()


def sub(text, pairs):
    for old, new in pairs:
        assert text.count(old) == 1, old
        text = text.replace(old, new)
    return text


def module(pairs):
    if not pairs:
        return B
    m = types.ModuleType("build_nov_variant")
    m.__file__ = B.__file__
    exec(compile(sub(open(B.__file__, encoding="utf-8").read(), pairs), B.__file__, "exec"), m.__dict__)
    return m


def run(v):
    name, facts, eng, pairs, prices = v
    out = os.path.join(OUT, "".join(c if c.isalnum() else "_" for c in name)[:60])
    shutil.rmtree(out, ignore_errors=True)
    mod, res = module(pairs), {}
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


OPERATING = {2006: 9119.0, 2007: 8942.0, 2008: 12373.0}      # operating profit as reported (the annual reports' summaries)
EPS_LINE = "    eps_now = round(eps_hist[last_fy], 4)\n"
DERIVED = [(EPS_LINE, EPS_LINE + f'''    _c = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy][-1]["sens_components"]
    _sh = {{"Q3 2007": 318.2 * 2, "Q4 2007": 629.6, "Q1 2008": 626.3, "Q2 2008": 623.5, "Q3 2008": 618.6, "Q4 2008": 614.4, "Q1 2009": 612.7, "Q2 2009": 607.9,
           "Q3 2009": 601.4}}[latest["quarter"]]
    eps_now = round(({OPERATING!r}[last_fy] * (1 + _c["op_growth_pct"] / 100) + _c["net_financials_m"]) * (1 - _c["tax_pct"] / 100) / _sh, 4)
''')]


def words(f):
    for g in f["guides"]:
        if g["kind"] == "point":
            p = [p for p in f["prints"] if p["published"] <= g["published"]][-1]
            g["sales_lc"] = [p["sales_pct"]] * 2


def reported_margin(f):
    for p in f["prints"]:
        r = p["raw"]
        r["opx_m"], r["opx_prior_m"] = r["op_m"], r["op_prior_m"]
        m = lambda s: r[f"op{s}_m"] / r[f"sales{s}_m"] * 100
        p.update(op_margin=round(m(""), 2), op_margin_bp=round((m("") - m("_prior")) * 100 + 0.0, 1))


def eps_2007(f):
    e = round(6452 * 1.25 / 636.4, 2)
    for v in f["history_vintages"]:
        if "2007" in v["eps_normalized"]:
            v["eps_normalized"]["2007"] = e
    for p in f["prints"]:
        if p.get("fy_actual", {}).get("fy") == 2007:
            p["fy_actual"]["eps_normalized"] = e


def kroner(f):
    for g in f["guides"]:
        g["sales_lc"] = g["sales_dkk"]


sig = lambda k: [('_f = lambda v: None if v is None else float(v)', '_f = lambda v: None if v is None else ' + k)]
V = [
    ("main", facts0, engine0, [], None),
    ("current-year EPS derived from the outlook's operating profit, financial and tax figures", facts0, engine0, DERIVED, None),
    ("the 'slightly more than' and 'at the level of' 10% points as words (BASE on the quarter's sales growth)", facts_with(words), engine0, [], None),
    ("BASE on the outlook's growth in kroner", facts_with(kroner), engine0, [], None),
    ("the operating margin as reported, with the AERx costs", facts_with(reported_margin), engine0, [], None),
    ("FY2007 EPS at the stated +25% net profit without Dako and AERx (12.67)", facts_with(eps_2007), engine0, [], None),
    ("no net buyback in BASE", facts0, sub(engine0, [("BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0", "BUYBACK           = 0.0")]), [], None),
    ("a five-year P/E window", facts0, engine0, [("d > minus_years(as_of, 10) and", "d > minus_years(as_of, 5) and")], None),
    ("every data signal at BEAR", facts0, sub(engine0, sig("-9999.0")), [], None),
    ("every data signal at XBULL", facts0, sub(engine0, sig("9999.0")), [], None),
    ("Yahoo's rows from 2001-04-05 with nothing excluded", facts0, engine0, [], B._load_series(B.SYMBOL)),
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
