#!/usr/bin/env python3
"""How far each MCD judgement call moves the classes: rebuild a range's dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/mcd/sens_mcd.py SCRATCH                              # 2008-2009, 105 dates
    python3 retro/generators/mcd/sens_mcd.py SCRATCH 2010-01-01 2013-12-31       # 2010-2013, 209 dates
    python3 retro/generators/mcd/sens_mcd.py SCRATCH 2014-01-06 2017-12-31       # 2014-2017, 208 dates
    python3 retro/generators/mcd/sens_mcd.py SCRATCH 2018-01-01 2021-12-31       # 2018-2021, 209 dates
    python3 retro/generators/mcd/sens_mcd.py SCRATCH 2022-01-01 2026-12-18       # 2022-2026, 259 dates
"""
import contextlib
import copy
import functools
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
import build_mcd as B  # noqa: E402
import retro_tool as T  # noqa: E402

T.chart = functools.lru_cache(None)(T.chart)
OUT = sys.argv[1]
FROM, TO = sys.argv[2:4] if len(sys.argv) > 3 else ("2008-01-01", "2009-12-31")
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series("MCD"), B.load_series("^GSPC")
dates = B.weekly_dates(FROM, TO, sorted(raw), facts0["prints"])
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
        mod = types.ModuleType("build_mcd_variant")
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


def eps(**ys):
    """The history with other EPS figures for some years (y2007=1.93), in every vintage and full-year release."""
    f = copy.deepcopy(facts0)
    ys = {k[1:]: v for k, v in ys.items()}
    for h in f["history_vintages"]:
        h["eps_normalized"].update({y: v for y, v in ys.items() if y in h["eps_normalized"]})
    for p in f["prints"]:
        x = p.get("fy_actual")
        if x and str(x["fy"]) in ys:
            x["eps_normalized"] = ys[str(x["fy"])]
        for y in (x or {}).get("restates", {}):
            if y in ys:
                x["restates"][y]["eps_normalized"] = ys[y]
    return f


q = {"Q4 FY06": 0.61, "Q1 FY07": 0.63, **{p["quarter"]: p["eps_q"] for p in facts0["prints"]}}        # year-ago columns of the Q4 FY07 and Q1 FY08 releases
QS = list(q)
TTM = {QS[i]: round(sum(q[x] for x in QS[i - 3:i + 1]), 2) for i in range(3, len(QS))}
MONTHS = [(m["published"], m["comps_pct"]) for m in facts0["monthly_sales_not_used"]]
KEYS = ("restaurant_margin_bp", "revenue_cc", "systemwide_cc", "op_margin_bp")
sig = lambda v: [(f'float(LATEST["{k}"])', v) for k in KEYS] + [('3.0, 7.0, LATEST["comps_pct"]', f"3.0, 7.0, {v}")]


def without_items():
    """The operating margin change without the one-off items the releases list (derived): Q4 2009 to Q1 2011 from the impairment row, 2015 to 2017 from the
    amounts in the releases' own words (Q4 2015's from the Q4 2016 release), from Q4 2017 the releases' impairment row."""
    f = copy.deepcopy(facts0)
    items = {"Q4 FY09": (-62.0, 5.0), "Q1 FY10": (30.8, 1.2), "Q4 FY10": (-12.1, -62.0), "Q1 FY11": (0.0, 30.8),
             "Q1 FY15": (195.0, 0.0), "Q2 FY15": (45.0, 0.0), "Q4 FY15": (-61.0, 0.0), "Q1 FY16": (0.0, 195.0), "Q2 FY16": (230.0, 45.0), "Q3 FY16": (128.0, 0.0),
             "Q4 FY16": (-16.0, -61.0), "Q2 FY17": (0.0, 230.0), "Q3 FY17": (-739.0, 128.0)}
    items.update({p["quarter"]: tuple(p["impairment_and_other_m"]) for p in f["prints"] if "impairment_and_other_m" in p and "op_income_reported_m" not in p})     # from Q4 2017 the row itself; Q1 2021 and every quarter from Q1 2022 are without them
    for p in f["prints"]:
        if p["quarter"] in items:
            r = p["raw"]
            r["op_income_m"] = [round(o + i, 1) for o, i in zip(r["op_income_m"], items[p["quarter"]])]
            m = [o / v for o, v in zip(r["op_income_m"], r["revenue_m"])]
            p.update(op_margin=round(m[0] * 100, 2), op_margin_bp=round((m[0] - m[1]) * 1e4, 1))
    return f


def as_reported():
    """The operating margin of Q1 2021 and of every quarter from Q1 2022 as reported, with the listed items in both columns."""
    f = copy.deepcopy(facts0)
    for p in f["prints"]:
        if "op_income_reported_m" in p:
            r, i = p["raw"], p["impairment_and_other_m"]
            r["op_income_m"] = [round(o - x, 1) for o, x in zip(r["op_income_m"], i)] if p["quarter"] != "Q1 FY21" else [p["op_income_reported_m"], r["op_income_m"][1]]
            m = [o / v for o, v in zip(r["op_income_m"], r["revenue_m"])]
            p.update(op_margin=round(m[0] * 100, 2), op_margin_bp=round((m[0] - m[1]) * 1e4, 1))
    return f


def margin_level(fn):
    """The outlooks with another operating margin level: fn(guide) gives the figure, or None for words."""
    f = copy.deepcopy(facts0)
    for g in f["guides"]:
        if g["published"] < "2022":
            continue
        g.pop("op_margin_guide_pct", None)
        v = fn(g)
        if v is not None:
            g.update(op_margin_guide_pct=[v, v], margin_quote="variant", margin_note="variant")
    return f


def rate_from(day, q):
    f = copy.deepcopy(facts0)
    next(d for d in f["dividends"] if d["quarterly"] == q)["published"] = day
    next(v for v in f["sources"].values() if v["published"] == "2026-02-12")["published"] = day       # the source's date moves with it, in this variant only
    return f


def words_as_level(g):
    if g["fy"] == 2023:
        return {"Q4 FY22": 45.0, "Q1 FY23": 45.0, "Q2 FY23": 46.0, "Q3 FY23": 47.0}[g["doc"][:7]]
    return (45.0 if g["published"] >= "2022-05-16" else 42.5) if g["fy"] == 2022 else 47.0


FWD = '    fwd = [latest["revenue_cc"]] * 2\n'
WIN = "d > minus_years(as_of, 10)]"
V = [
    ("main", facts0, engine0, []),
    ("1998, 2001, 2002 and 2007 at reported EPS", eps(y1998=1.10, y2001=1.25, y2002=0.78, y2007=1.93), engine0, []),
    ("2007 alone at the reported $1.93", eps(y2007=1.93), engine0, []),
    ("1998, 2001 and 2002 at reported EPS, 2007 at $3.23", eps(y1998=1.10, y2001=1.25, y2002=0.78), engine0, []),
    ("2003 without its charges too ($1.44, derived)", eps(y2003=1.44), engine0, []),
    ("2007 also without the $0.26 tax benefit ($2.97, derived)", eps(y2007=2.97), engine0, []),
    ("2008 without the $0.09 Pret gain ($3.67, derived)", eps(y2008=3.67), engine0, []),
    ("every item the 10-Ks list per share out of 2003-2010 (derived)", eps(y2003=1.44, y2004=1.92, y2005=1.97, y2006=2.37, y2007=2.97, y2008=3.67, y2009=3.98, y2010=4.60), engine0, []),
    ("2009 without its $0.13 of listed gains ($3.98, derived)", eps(y2009=3.98), engine0, []),
    ("2010 without its $0.02 net charge ($4.60, derived)", eps(y2010=4.60), engine0, []),
    ("2014 without its $0.54 of listed items ($5.36, derived)", eps(y2014=5.36), engine0, []),
    ("2015 without its $0.18 of listed items ($4.98, derived)", eps(y2015=4.98), engine0, []),
    ("2016 without its $0.32 of charges in Q2 and Q3 ($5.76, derived)", eps(y2016=5.76), engine0, []),
    ("2014, 2015 and 2016 without them (derived)", eps(y2014=5.36, y2015=4.98, y2016=5.76), engine0, []),
    ("the 2016 target of 5-7% operating income growth as BASE growth in 2016", facts0, engine0, [(FWD, '    fwd = [6.0 if cur_fy == 2016 else latest["revenue_cc"]] * 2\n')]),
    ("2016 without its $0.28 of charges ($5.72, derived from the FY2017 10-K)", eps(y2016=5.72), engine0, []),
    ("2017 at the reported $6.37", eps(y2017=6.37), engine0, []),
    ("2018 at the reported $7.54", eps(y2018=7.54), engine0, []),
    ("2019 at the reported $7.88", eps(y2019=7.88), engine0, []),
    ("2020 at the reported $6.31", eps(y2020=6.31), engine0, []),
    ("2017 to 2020 as reported", eps(y2017=6.37, y2018=7.54, y2019=7.88, y2020=6.31), engine0, []),
    ("2020 left out of the history as a distorted year (2021 on 2019's $7.84)", facts0, engine0, [("    eps_now = eps_hist[cur_fy - 1]\n", "    eps_now = eps_hist[cur_fy - 1]\n    if cur_fy == 2021:\n        eps_now = 7.84\n        eps_hist = {y: v for y, v in eps_hist.items() if y != 2020}\n"),
        ('        pe = {d: px[d][2] / eps[fy(d)] for d in window}\n'.strip() + "\n", 'eps.setdefault(2020, 7.84)\n    pe = {d: px[d][2] / eps[fy(d)] for d in window}\n'), ('    assert all(fy(d) in eps for d in window), (as_of, "P/E window needs EPS for every fiscal year")\n', "")]),
    ("the 2021 margin words (low-to-mid 40% range) as a 42.5% guide", facts0, engine0, [("    margin_guided = bool(gm)\n", "    margin_guided = bool(gm) or cur_fy == 2021\n"), ('/ 2, 4) if gm else h["prev_fy_op_margin"]\n', '/ 2, 4) if gm else 42.5 if cur_fy == 2021 else h["prev_fy_op_margin"]\n')]),
    ("2021 at the reported $10.04", eps(y2021=10.04), engine0, []),
    ("2022 at the reported $8.33", eps(y2022=8.33), engine0, []),
    ("2023 at the reported $11.56", eps(y2023=11.56), engine0, []),
    ("2024 at the reported $11.39", eps(y2024=11.39), engine0, []),
    ("2025 at the reported $11.95", eps(y2025=11.95), engine0, []),
    ("2017 to 2025 as reported", eps(y2017=6.37, y2018=7.54, y2019=7.88, y2020=6.31, y2021=10.04, y2022=8.33, y2023=11.56, y2024=11.39, y2025=11.95), engine0, []),
    ("2020 left out of the history and the P/E window as a distorted year", facts0, engine0, [
        ('    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}\n', '    eps_hist = {int(k): v for k, v in h["eps_normalized"].items() if k != "2020" or as_of < "2022"}\n'),
        (f"    window = [d for d in days if d > minus_years(as_of, 10)]\n", '    window = [d for d in days if d > minus_years(as_of, 10) and (d[:4] != "2020" or as_of < "2022")]\n')]),
    ("no operating margin guide read in 2023", margin_level(lambda g: None), engine0, []),
    ("the 2023 margin level with the restructuring charges in it (45%, from October 46%)", margin_level(lambda g: None if g["fy"] != 2023 else 46.0 if g["doc"] == "Q3 FY23 release" else 45.0), engine0, []),
    ("every margin outlook in words as a level (42.5%, 45%, 47%)", margin_level(words_as_level), engine0, []),
    ("the quarters' operating margin as reported, from Q1 2022", as_reported(), engine0, []),
    ("the $1.86 dividend from the Q3 2025 release's day", rate_from("2025-11-05", 1.86), engine0, []),
    ("the Q2 2021 growth against a closed quarter averaged with Q2 2020's (+2.9% a year)", facts0, engine0, [(FWD, '    fwd = [2.9 if latest["quarter"] == "Q2 FY21" else latest["revenue_cc"]] * 2\n')]),
    ("operating margin change without the listed one-off items (derived)", without_items(), engine0, []),
    ("the July 2012 words on operating income as 6% growth in BASE", facts0, engine0, [(FWD, '    fwd = [6.0 if latest["quarter"] == "Q2 FY12" else latest["revenue_cc"]] * 2\n')]),
    ("the last four quarters' EPS as current-year EPS", facts0, engine0, [("    eps_now = eps_hist[cur_fy - 1]\n", f"    eps_now = {TTM!r}[latest['quarter']]\n")]),
    ("BASE on revenue growth as reported", facts0, engine0, [(FWD, '    fwd = [latest["revenue_pct"]] * 2\n')]),
    ("BASE on Systemwide sales growth excluding currency", facts0, engine0, [(FWD, '    fwd = [latest["systemwide_cc"]] * 2\n')]),
    ("the latest monthly comparable sales as the signal", facts0, engine0, [
        ('LATEST          = {R({k: latest.get(k) for k in latest_keys})}', 'LATEST          = {R({**{k: latest.get(k) for k in latest_keys}, "comps_pct": next((c for p, c in reversed(MONTHS) if latest["published"] < p <= as_of), latest["comps_pct"])})}'),
        ('LAST_SPLIT = "1999-03-08"', f'MONTHS = {MONTHS!r}\nLAST_SPLIT = "1999-03-08"')]),
    ("no net buyback in BASE", facts0, sub(engine0, [("BUYBACK           = _cagr(SHARES_HIST[max(SHARES_HIST)], SHARES_HIST[min(SHARES_HIST)], max(SHARES_HIST) - min(SHARES_HIST))", "BUYBACK           = 0.0")]), []),
    ("a five-year P/E window", facts0, engine0, [(WIN, "d > minus_years(as_of, 5)]")]),
    ("a three-year P/E window", facts0, engine0, [(WIN, "d > minus_years(as_of, 3)]")]),
    ("every data signal at BEAR", facts0, sub(engine0, sig("-9999.0")), []),
    ("every data signal at XBULL", facts0, sub(engine0, sig("9999.0")), []),
]
if __name__ == "__main__":
    print("last four quarters' EPS:", TTM)
    with Pool(min(4, os.cpu_count() or 1)) as pool:
        R = dict(pool.imap_unordered(run, V))
    base = R["main"]
    print("main:", dict(Counter(x[0] for x in base.values())), dict(Counter(x[1] for x in base.values())))
    for name, *_ in V[1:]:
        r = R[name]
        ch = [d for d in dates if r[d][0] != base[d][0]]
        print(f"{name}: {len(ch)} classes {dict(Counter(f'{base[d][0]}->{r[d][0]}' for d in ch))} {ch[0] + '..' + ch[-1] if ch else ''}; "
              f"{sum(r[d][1] != base[d][1] for d in dates)} tiers")
