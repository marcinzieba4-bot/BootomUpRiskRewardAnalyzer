#!/usr/bin/env python3
"""How far each SLB 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (into a scratch folder) and classify
offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/slb/sens_slb_2010.py SCRATCH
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
dates = B.weekly_dates("2010-01-01", "2013-12-31", sorted(raw), facts0["prints"])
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
    for h in f["history_vintages"]:
        for y, d in h["eps_detail"].items():
            set_eps(f, y, d["gaap"], [h["fy_label"]])
    for p in f["prints"]:
        a = p.get("fy_actual", {})
        if a:
            a["eps_normalized"] = a["eps_gaap"]
            for x in a.get("restates", {}).values():
                x["eps_normalized"] = x["eps_gaap"]


def unrestated(f):
    set_eps(f, "2011", 3.66)
    for p in f["prints"]:
        if "restates" in p.get("fy_actual", {}):
            p["fy_actual"]["restates"]["2011"].update(eps_normalized=3.66, revenue_usd_b=39.54)


def area_forms(kind):
    def fn(f):
        for p in f["prints"]:
            if "area_update" in p:
                if kind == "pro forma":
                    p.pop("area_update")
                else:                                # the 10-Q's figures from the release on: not public then, a test of the three first dates only
                    p["area_update"].update(published=p["published"], source=p["source"])
    return fn


# the acquired revenue out of the latest quarter's growth: the company's pro forma year-ago revenue (8-K of 2011-01-21) for Q4 2010 to Q3 2011 (2009's
# fourth quarter from the same table), and Q3 2010 less the $810M the release gives for one month of Smith
PRO_FORMA = {"Q3 2010": (6845 - 810) / 5430, "Q4 2010": 9067 / 7797, "Q1 2011": 8716 / 7798, "Q2 2011": 9621 / 8260, "Q3 2011": 10229 / 8343}
q = {p["quarter"]: p["eps_q"] for p in facts0["prints"]}
QS = [p["quarter"] for p in facts0["prints"]]
TTM = {QS[i]: round(sum(q[x] for x in QS[i - 3:i + 1]), 2) for i in range(3, len(QS))}
sig = lambda v: [(f'float(LATEST["{k}"])', v) for k in ("na_pct", "intl_pct", "sales_pct", "ofs_margin_bp", "pretax_margin_bp")]
FWD = '    fwd = [latest["sales_pct"]] * 2\n'
BUY = "BUYBACK           = _cagr(SHARES_HIST[max(SHARES_HIST)], SHARES_HIST[min(SHARES_HIST)], max(SHARES_HIST) - min(SHARES_HIST))"
V = [
    ("main", facts0, engine0, []),
    ("BASE on pro forma growth for Q3 2010 to Q3 2011 (without the acquired revenue)", facts0, engine0, [(FWD, f'    fwd = [round(({PRO_FORMA!r}.get(latest["quarter"], 1 + latest["sales_pct"] / 100) - 1) * 100, 1)] * 2\n')]),
    ("GAAP diluted EPS from continuing operations in every year", facts_with(gaap), engine0, []),
    ("2010 at the FY2012 10-K's GAAP $3.37 in that vintage (strictly on its basis)", facts_with(lambda f: set_eps(f, "2010", 3.37, ["FY12"])), engine0, []),
    ("2011 kept at $3.66 with Distribution", facts_with(unrestated), engine0, []),
    ("the pro forma year-ago areas kept after the 10-Qs of 2011", facts_with(area_forms("pro forma")), engine0, []),
    ("the 10-Qs' year-ago areas on the release days of 2011", facts_with(area_forms("10-Q")), engine0, []),
    ("a five-year P/E window", facts0, engine0, [("d > minus_years(as_of, 10) and", "d > minus_years(as_of, 5) and")]),
    ("the last four quarters' EPS as current-year EPS", facts0, engine0, [("    eps_now = eps_hist[last_fy]\n", f"    eps_now = {TTM!r}[latest['quarter']]\n")]),
    ("no net dilution in BASE", facts0, sub(engine0, [(BUY, "BUYBACK           = 0.0")]), []),
    ("every data signal at BEAR", facts0, sub(engine0, sig("-9999.0")), []),
    ("every data signal at XBULL", facts0, sub(engine0, sig("9999.0")), []),
]
if __name__ == "__main__":
    print("last four quarters' EPS:", TTM)
    print("pro forma growth:", {k: round((v - 1) * 100, 1) for k, v in PRO_FORMA.items()})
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
