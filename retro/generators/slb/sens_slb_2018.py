#!/usr/bin/env python3
"""How far each SLB 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (into a scratch folder) and classify
offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/slb/sens_slb_2018.py SCRATCH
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
import build_slb as B  # noqa: E402
import retro_tool as T  # noqa: E402

OUT = sys.argv[1]
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
source0 = open(B.__file__, encoding="utf-8").read()
raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
dates = B.weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def sub(text, pairs):
    for old, new in pairs:
        assert text.count(old) == 1, old
        text = text.replace(old, new)
    return text


def run(job):
    name, facts, eng, pairs, part = job
    out = os.path.join(OUT, "".join(c if c.isalnum() else "_" for c in name)[:60] + f"_{part}")
    shutil.rmtree(out, ignore_errors=True)
    mod = B
    if pairs:
        mod = types.ModuleType("build_slb_variant")
        mod.__file__ = B.__file__
        exec(compile(sub(source0, pairs), B.__file__, "exec"), mod.__dict__)
    res = {}
    for d in dates[part::4]:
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


def set_eps(f, y, v, vintages=None):
    for h in f["history_vintages"]:
        if y in h["eps_normalized"] and (vintages is None or h["fy_label"] in vintages):
            h["eps_normalized"][y] = v
            h["eps_detail"][y]["printed"] = v * h["eps_detail"][y]["divided_by"]


def gaap(f):
    """GAAP in every year whose GAAP figure is a profit; the loss years (2016, 2017, 2019 and 2020) keep the company's figure here, and the
    variants below leave them out."""
    for h in f["history_vintages"]:
        for y, d in h["eps_detail"].items():
            if d["gaap"] > 0:
                set_eps(f, y, d["gaap"], [h["fy_label"]])
    for p in f["prints"]:
        a = p.get("fy_actual", {})
        if a and a["eps_gaap"] > 0:
            a["eps_normalized"] = a["eps_gaap"]


def iran_out(f):
    """2009-2011 less the difference between the two GAAP figures (with and without the operations in Iran): no filing publishes these."""
    for y, v in (("2009", 2.78 - 0.11), ("2010", 2.86 - 0.17), ("2011", 3.61 - 0.15)):
        set_eps(f, y, round(v, 2))


def without(years):
    """The years left out of the EPS history and their days out of the P/E window; the last year kept stands as the current one's EPS."""
    return [('    eps_now = eps_hist[last_fy]\n', f'    eps_hist = {{y: v for y, v in eps_hist.items() if y not in {years!r}}}\n    eps_now = eps_hist[max(eps_hist)]\n'),
            ('or d >= h["pe_window_start"])]', 'or d >= h["pe_window_start"]) and fy(d) in eps]')]


# revenue without the North America businesses sold in the fourth quarter of 2020, whose year-ago revenue the 2021 releases give
SOLD = {"Q1 2021": 5223 / (7455 - 659), "Q2 2021": 5634 / (5356 - 159), "Q3 2021": 5847 / (5258 - 245)}
FLAT = {"Q2 2020": 5356 / 8541}      # 'flat sequential revenue on a global basis' read as a guide for the third quarter of 2020
q = {p["quarter"]: p["eps_q"] for p in facts0["prints"]}
QS = [p["quarter"] for p in facts0["prints"]]
TTM = {QS[i]: round(sum(q[x] for x in QS[i - 3:i + 1]), 2) for i in range(3, len(QS))}
sig = lambda v: [(f'float(LATEST["{k}"])', v) for k in ("na_pct", "intl_pct", "sales_pct", "ofs_margin_bp", "pretax_margin_bp")]
FWD = '    fwd = [latest["sales_pct"]] * 2\n'
BUY = "BUYBACK           = _cagr(SHARES_HIST[max(SHARES_HIST)], SHARES_HIST[min(SHARES_HIST)], max(SHARES_HIST) - min(SHARES_HIST))"
GROW = lambda t: [(FWD, f'    fwd = [round(({t!r}.get(latest["quarter"], 1 + latest["sales_pct"] / 100) - 1) * 100, 1)] * 2\n')]
V = [
    ("main", facts0, engine0, []),
    ("BASE without the businesses sold in 2020, Q1 to Q3 2021", facts0, engine0, GROW(SOLD)),
    ("the Q2 2020 release's 'flat sequential revenue' read as a guide", facts0, engine0, GROW(FLAT)),
    ("GAAP diluted EPS in every year with a GAAP profit", facts_with(gaap), engine0, []),
    ("the four GAAP loss years left out", facts0, engine0, without((2016, 2017, 2019, 2020))),
    ("2020 left out, 2019's $1.47 standing", facts0, engine0, without((2020,))),
    ("2016 left out", facts0, engine0, without((2016,))),
    ("2009-2011 less the operations in Iran (an estimate)", facts_with(iran_out), engine0, []),
    ("a five-year P/E window", facts0, engine0, [("d > minus_years(as_of, 10) and", "d > minus_years(as_of, 5) and")]),
    ("the last four quarters' EPS as current-year EPS", facts0, engine0, [("    eps_now = eps_hist[last_fy]\n", f"    eps_now = {TTM!r}[latest['quarter']]\n")]),
    ("no net dilution in BASE", facts0, sub(engine0, [(BUY, "BUYBACK           = 0.0")]), []),
    ("every data signal at BEAR", facts0, sub(engine0, sig("-9999.0")), []),
    ("every data signal at XBULL", facts0, sub(engine0, sig("9999.0")), []),
]
if __name__ == "__main__":
    print("last four quarters' EPS:", TTM)
    print("growth without the businesses sold, and flat:", {k: round((v - 1) * 100, 1) for k, v in {**SOLD, **FLAT}.items()})
    R = {}
    with Pool(os.cpu_count() or 1) as pool:
        for name, res in pool.imap_unordered(run, [(*v, i) for v in V for i in range(4)]):
            R.setdefault(name, {}).update(res)
    base = R["main"]
    print("main:", dict(Counter(x[0] for x in base.values())), dict(Counter(x[1] for x in base.values())))
    for name, *_ in V[1:]:
        r = R[name]
        ch = [d for d in dates if r[d][0] != base[d][0]]
        print(f"{name}: {len(ch)} classes {dict(Counter(f'{base[d][0]}->{r[d][0]}' for d in ch))} {ch[0] + '..' + ch[-1] if ch else ''}; "
              f"{sum(r[d][1] != base[d][1] for d in dates)} tiers")
