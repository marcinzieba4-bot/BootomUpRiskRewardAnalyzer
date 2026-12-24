#!/usr/bin/env python3
"""How far each ETN 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read. PART/PARTS runs a share of the variants, for parallel calls.

    python3 retro/generators/etn/sens_etn_2022.py SCRATCH [PART PARTS]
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
import build_etn as B  # noqa: E402
import retro_tool as T  # noqa: E402

OUT = sys.argv[1]
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
dates = B.weekly_dates("2022-01-01", "2026-12-18", sorted(raw), facts0["prints"])
assert len(dates) == 259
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
        mod = types.ModuleType("build_etn_variant")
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


def drop(f, *keys):
    for g in f["guides"]:
        for k in keys:
            g.pop(k, None)


# per share after tax, as published: what the company's operating or adjusted earnings leave out beside the one-offs already out of 2017 and 2018, years to
# 2010 on the basis of the 2011 split. ADJ is its definition from 2021 (intangible amortization out too), published from 2020 on ($4.91, $6.62, $7.57, $9.12,
# $10.80, $12.07); earlier years have only the older one, which is the seam of this variant
OPS = {"2011": 0.03, "2012": 0.48, "2013": 0.23, "2014": 0.91, "2015": 0.07, "2016": 0.01, "2019": 0.42}
ADJ = {**OPS, "2020": 1.42, "2021": 1.28, "2022": 1.43, "2023": 1.10, "2024": 1.30, "2025": 1.62}
DEAL = {"2020": 0.75, "2021": 0.38, "2022": 0.44, "2023": 0.21, "2024": 0.46, "2025": 0.63}      # deal and restructuring items alone, amortization left in
GDEAL = {"ET97": .30, "ET99": .35, "ET100": .39, "ET101": .53, "ET102": .27, "ET104": .23, "ET105": .31, "ET106": .29, "ET107": .42, "ET109": .42, "ET110": .43, "ET111": .44,
         "ET112": .36, "ET114": .53, "ET115": .57, "ET116": .68, "ET118": .42, "ET121": 1.21, "ET123": 1.30, "ET125": 1.45}      # the same items in each guide's reconciliation


def add(f, items, guides=None):
    """EPS before the given items, by year; 'guides' changes each guide."""
    for v in f["history_vintages"]:
        if v["published"] >= "2021-01-01":
            for y in v["eps_normalized"]:
                v["eps_normalized"][y] = round(v["eps_normalized"][y] + items.get(y, 0), 4)
    for p in f["prints"]:
        if "fy_actual" in p and p["published"] >= "2022-01-01":
            a = p["fy_actual"]
            a["eps_normalized"] = round(a["eps_normalized"] + items.get(str(a["fy"]), 0), 4)
    for g in f["guides"]:
        if guides and "op_eps_guide" in g and g["fy"] >= 2021:
            g["eps_guide"] = guides(g)


def with_deals(g):
    d = GDEAL.get(g["source"], 0.38 if g["fy"] == 2021 else None)
    return [round(x + d, 4) for x in g["eps_guide"]]


def no_gain(f):
    """The $617M gain on the hydraulics business out of Q3 2021's pre-tax income (in its own print and as the year-ago quarter)."""
    for p in f["prints"]:
        for qn, k in (("Q3 FY21", "pt"), ("Q3 FY22", "pt_prior")):
            if p["quarter"] == qn:
                p["raw"][k] -= 617
                p.update(B.derived(p["raw"]))


def without_hydraulics(f):
    """2021's net sales without the business sold that year."""
    for v in f["history_vintages"]:
        if "2021" in v["revenue_usd_b"]:
            v["revenue_usd_b"]["2021"] -= 1.3
    for p in f["prints"]:
        if p["quarter"] == "Q4 FY21":
            p["fy_actual"]["revenue_usd_b"] -= 1.3


HEAD = "    if gq:\n        fwd, fwd_period"
YEAR = lambda expr, cond="True": [(HEAD, f"    if {cond}:\n        fwd = {expr}\n        fwd_period, fwd_short, fwd_label, fwd_note = 'v', 'v', 'v', 'v'\n    elif gq:\n        fwd, fwd_period")]
q = {p["quarter"]: p["eps_q"] / (2 if p["published"] < "2011-03-01" else 1) for p in facts0["prints"]}
QS = [p["quarter"] for p in facts0["prints"]]
TTM = {QS[i]: round(sum(q[x] for x in QS[i - 3:i + 1]), 4) for i in range(3, len(QS))}
TT = f"    eps_now = {TTM!r}[latest['quarter']] * (1 if as_of >= '2011-03-01' else 2)\n"
sig = lambda v: [(f'float(LATEST["{k}"])', v) for k in ("organic_pct", "eps_pct", "sales_pct", "pt_margin_bp")] + \
    [('round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])', v)]
RECENT = lambda n: [("BUYBACK           = _cagr(SHARES_HIST[max(SHARES_HIST)], SHARES_HIST[min(SHARES_HIST)], max(SHARES_HIST) - min(SHARES_HIST))", n)]
V = [
    ("main", facts0, engine0, [], None),
    ("the company's adjusted EPS throughout, history and guides", facts_with(lambda f: add(f, ADJ, lambda g: g["op_eps_guide"])), engine0, [], None),
    ("EPS before deal and restructuring items, 2020 on, history and guides", facts_with(lambda f: add(f, DEAL, with_deals)), engine0, [], None),
    ("2020 before its charges, 4.24", facts_with(lambda f: add(f, {"2020": 0.75})), engine0, [], None),
    ("2017 and 2018 as reported", facts_with(lambda f: add(f, {"2017": 2.03, "2018": -0.48})), engine0, [], None),
    ("BASE on the year's organic outlook, never the next quarter's", facts0, engine0, YEAR("gs['organic']", "gs"), None),
    ("BASE on the latest quarter's organic growth", facts0, engine0, YEAR("[latest['organic_pct']] * 2"), None),
    ("no guided margin step", facts_with(lambda f: drop(f, "seg_margin")), engine0, [], None),
    ("no EPS guide: the last full year's EPS", facts_with(lambda f: drop(f, "eps_guide", "eps_note")), engine0, [], None),
    ("the last four quarters' EPS as current-year EPS", facts0, engine0, [(HEAD, TT + HEAD)], None),
    ("a five-year P/E window", facts0, engine0, [("d > minus_years(as_of, 10) and", "d > minus_years(as_of, 5) and")], None),
    ("no net buyback in BASE", facts0, sub(engine0, RECENT("BUYBACK           = 0.0")), [], None),
    ("the 2020 pandemic year outside the BEAR and XBULL growth rules", facts0, sub(engine0, [("for y in _FY[1:] if y - 1 in EPS_NORM]", "for y in _FY[1:] if y - 1 in EPS_NORM and y != 2020]"),
        ("for y in _FY[2:] if y - 2 in EPS_NORM)", "for y in _FY[2:] if y - 2 in EPS_NORM and y - 2 != 2020)")]), [], None),
    ("pre-tax margins without the gain on the hydraulics business", facts_with(no_gain), engine0, [], None),
    ("2021's net sales without the hydraulics business", facts_with(without_hydraulics), engine0, [], None),
    ("no recast vintage in October 2026", facts_with(lambda f: f["history_vintages"].pop()), engine0, [], None),
    ("every data signal at BEAR", facts0, sub(engine0, sig("-99999.0")), [], None),
    ("every data signal at XBULL", facts0, sub(engine0, sig("99999.0")), [], None),
]
if __name__ == "__main__":
    part, parts = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, 1)
    todo = [V[0]] + V[1:][part::parts]
    R = dict(map(run, todo)) if parts > 1 else dict(Pool(4).map(run, todo, chunksize=1))
    base = R["main"]
    if not part:
        print("last four quarters' EPS:", TTM)
        print("main:", dict(Counter(x[0] for x in base.values())), dict(Counter(x[1] for x in base.values())))
    for name, *_ in todo[1:]:
        r = R[name]
        ch = [d for d in dates if r[d][0] != base[d][0]]
        print(f"{name}: {len(ch)} classes {dict(Counter(f'{base[d][0]}->{r[d][0]}' for d in ch))} {ch[0] + '..' + ch[-1] if ch else ''}; "
              f"{sum(r[d][1] != base[d][1] for d in dates)} tiers")
