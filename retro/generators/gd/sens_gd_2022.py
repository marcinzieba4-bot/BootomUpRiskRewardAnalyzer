#!/usr/bin/env python3
"""How far each GD 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/gd/sens_gd_2022.py SCRATCH [1,2,3]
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
import build_gd as B  # noqa: E402
import retro_tool as T  # noqa: E402

OUT = sys.argv[1]
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
dates = B.weekly_dates("2022-01-03", "2026-12-18", sorted(raw), facts0["prints"])
assert len(dates) == 259
tax = T.load_taxonomy()


def sub(text, pairs):
    for old, new in pairs:
        assert text.count(old) == 1, (text.count(old), old)
        text = text.replace(old, new)
    return text


def run(v):
    name, facts, eng, pairs = v
    out = os.path.join(OUT, "".join(c if c.isalnum() else "_" for c in name)[:60])
    shutil.rmtree(out, ignore_errors=True)
    mod = B
    if pairs:
        mod = types.ModuleType("build_gd_variant")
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


def set_year(f, eps, frm="2020-01-01"):
    """another figure for a year's EPS in every vintage and Q4 print published from a day on"""
    for h in f["history_vintages"]:
        for y, v in eps.items():
            if y in h["eps_normalized"] and h["published"] >= frm:
                h["eps_detail"][y].update(printed=v, divided_by=1)
                h["eps_normalized"][y] = h["eps_detail"][y]["figure"] = v
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and str(a["fy"]) in eps and p["published"] >= frm:
            a["eps_normalized"] = eps[str(a["fy"])]


# the sales the 10-Ks and 10-Qs expect by segment, in $bn (a range at its middle), against the last full year
LEVEL = {"Q2 2021 10-Q": (8.2 + 10.6 + 7.4 + 13.0, 37.925), "FY2021 10-K": (8.4 + 10.8 + 7.2 + 12.9, 38.469), "Q2 2022 10-Q": (8.6 + 10.8 + 7.1 + 12.9, 38.469), "FY2022 10-K": (10.4 + 10.9 + 7.3 + 12.55, 39.407),
         "Q2 2023 10-Q": (10.2 + 11.8 + 7.8 + 12.7, 39.407), "FY2023 10-K": (12 + 12.85 + 8.5 + 13, 42.272), "Q2 2024 10-Q": (12.7 + 13.6 + 8.7 + 13, 42.272), "Q3 2024 10-Q": (12.3 + 13.9 + 8.7 + 13, 42.272),
         "FY2024 10-K": (12.7 + 15 + 9.1 + 13.5, 47.716), "Q2 2025 10-Q": (12.9 + 15.6 + 9.2 + 13.5, 47.716), "Q3 2025 10-Q": (13.2 + 16 + 9.2 + 13.5, 47.716), "FY2025 10-K": (13.6 + 17.5 + 9.65 + 13.8, 52.55), "Q2 2026 10-Q": (13.8 + 18 + 9.8 + 14.1, 52.55)}
assert set(LEVEL) == {g["doc"] for g in facts0["group_guides"] if g["published"] >= "2021-07-28"}
SUM = {k: round((a / b - 1) * 100, 1) for k, (a, b) in LEVEL.items()}


def guides_with(*drop):
    """the 2026 guides without some of their fields"""
    def fn(f):
        f["guides"] = [{k: v for k, v in g.items() if g["fy"] != 2026 or not k.startswith(drop)} for g in f["guides"]]
    return facts_with(fn)


FWD = "        fwd = [latest[\"sales_pct\"]] * 2\n"
SUMMED = [(FWD, FWD + "        if ggs:\n            fwd = [" + repr(SUM) + "[ggs[-1][\"doc\"]]] * 2\n")]
YEAR = [(FWD, "        fwd = [h[\"prev_fy_sales_growth\"]] * 2\n")]
# 2012 left out as a loss: its EPS leaves the history, its days leave the P/E window (the XOM FY2020 and NKE FY2018 rule)
LEAVE = lambda y: [("    reported = lambda h: {int(k) for k in h[\"eps_normalized\"]}\n", "    reported = lambda h: {int(k) for k in h[\"revenue_usd_b\"]}\n"),
                 ("    eps_hist = {int(k): v for k, v in h[\"eps_normalized\"].items()}\n", "    eps_hist = {int(k): v for k, v in h[\"eps_normalized\"].items() if k != \"" + y + "\"}\n"),
                 ("    assert all(fy(d) in eps for d in window), (as_of, \"P/E window needs EPS for every fiscal year\")\n", "    window = [d for d in window if fy(d) in eps]\n")]
# the last four reported quarters' EPS as current-year EPS (company figures where the prints hold them)
TTM = [("        eps_now = eps_hist[last_fy]\n", "        eps_now = round(sum(p[\"eps_q\"] for p in public[-4:]), 2)\n")]
sig = lambda v: [(f'float(LATEST["{k}"])', v) for k in ("backlog_pct", "sales_pct", "op_pct", "eps_pct", "op_margin_bp")]
yrs = lambda n: [("d > minus_years(as_of, 10) and", f"d > minus_years(as_of, {n}) and")]
V = [
    ("main", facts0, engine0, []),
    ("2026 on the last full year's EPS, no EPS guide used", guides_with("eps_"), engine0, []),
    ("2026 revenue outlook not used: the latest quarter's growth for BASE", guides_with("rev_"), engine0, []),
    ("2026 operating margin outlook not used: no guided step", guides_with("op_margin_"), engine0, []),
    ("neither of the two", guides_with("rev_", "op_margin_"), engine0, []),
    ("2017 as reported, with the charge from tax reform ($9.77)", facts_with(lambda f: set_year(f, {"2017": 9.77})), engine0, []),
    ("2012 left out of the history as a loss", facts0, engine0, LEAVE("2012")),
    ("2015 and 2016 on the old revenue standard ($9.08, $9.87)", facts_with(lambda f: set_year(f, {"2015": 9.08, "2016": 9.87})), engine0, []),
    ("the last four quarters' EPS as current-year EPS", facts0, engine0, TTM),
    ("the sales expected by segment summed for BASE", facts0, engine0, SUMMED),
    ("the last full year's sales growth for BASE instead of the latest quarter's", facts0, engine0, YEAR),
    ("a five-year P/E window", facts0, engine0, yrs(5)),
    ("a three-year P/E window", facts0, engine0, yrs(3)),
    ("no net buyback in BASE", facts0, sub(engine0, [("BUYBACK           = _cagr(SHARES_HIST[max(SHARES_HIST)], SHARES_HIST[min(SHARES_HIST)], max(SHARES_HIST) - min(SHARES_HIST))", "BUYBACK           = 0.0")]), []),
    ("every data signal at BEAR", facts0, sub(engine0, sig("-9999.0")), []),
    ("every data signal at XBULL", facts0, sub(engine0, sig("9999.0")), []),
]
if __name__ == "__main__":
    pick = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else range(1, len(V))      # variants to run, for a run in parts
    V = [V[0]] + [V[i] for i in pick]
    with Pool(min(4, os.cpu_count() or 1)) as pool:
        R = dict(pool.map(run, V, chunksize=1))
    base = R["main"]
    print("main:", dict(Counter(x[0] for x in base.values())), dict(Counter(x[1] for x in base.values())))
    for name, *_ in V[1:]:
        r = R[name]
        ch = [d for d in dates if r[d][0] != base[d][0]]
        print(f"{name}: {len(ch)} classes {dict(Counter(f'{base[d][0]}->{r[d][0]}' for d in ch))} {ch[0] + '..' + ch[-1] if ch else ''} {dict(Counter(d[:4] for d in ch))}; "
              f"{sum(r[d][1] != base[d][1] for d in dates)} tiers")
