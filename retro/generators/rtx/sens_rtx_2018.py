#!/usr/bin/env python3
"""How far each RTX 2018-2021 judgement call moves the classes: rebuild the 179 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/rtx/sens_rtx_2018.py SCRATCH [PART PARTS]     # e.g. 0 2 and 1 2 for two halves, each with the main case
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
dates = B.weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
refused = [d for d in dates if B.gate(d, facts0)]
dates = [d for d in dates if d not in refused]
assert (len(dates), len(refused)) == (179, 30)
tax = T.load_taxonomy()
# the change of the segment margin on the company's adjusted figures, bp (gen_rtx_2018.py writes them to DIR/adjusted_margins_2018.json)
ADJ_BP = {'Q4 2017': -90.0, 'Q1 2018': -21.0, 'Q2 2018': -76.0, 'Q3 2018': -87.0, 'Q4 2018': -111.0, 'Q1 2019': 10.0, 'Q2 2019': 79.0, 
          'Q3 2019': 113.0, 'Q4 2019': 66.0, 'Q1 2020': -24.0, 'Q2 2020': -1096.0, 'Q3 2020': -998.0, 'Q4 2020': -603.0, 'Q1 2021': -739.0, 
          'Q2 2021': 555.0, 'Q3 2021': 389.0}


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
    late = pairs in (SEAM, ALONE) or any(name.startswith(x) for x in LATE)      # a variant that cannot touch a date before the recast 8-K
    for d in (refused if name == "REFUSED" else [d for d in dates if d >= "2020-10-28"] if late else dates):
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


WITH = {2010: (4.55, 52.275, 923.0), 2011: (4.70, 48.526, 907.0), 2012: (4.78, 51.101, 907.0), 2013: (5.75, 56.6, 915.0), 2014: (6.46, 57.9, 912.0)}


def recast(f):
    return [h for h in f["history_vintages"] if h.get("basis")]


def set_eps(h, y, eps):
    h["eps_normalized"] = dict(sorted({**h["eps_normalized"], str(y): eps}.items()))
    h["eps_detail"][str(y)] = {"printed": eps, "source": "UT104", "divided_by": 1}
    h["eps_excluded"].pop(str(y), None)


def keep(f, years):
    """A distorted year kept at its reported figure on the basis without Carrier and Otis."""
    for h in recast(f):
        for y in years:
            set_eps(h, y, {2015: 1.02, 2018: 1.50}[y])


def only_2019(f):
    """The HON 2010 reading: 2018 takes the years before it, so the history and the window start with 2019."""
    for h in recast(f):
        for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
            h[k] = {y: x for y, x in h[k].items() if y >= "2019"}
        h["eps_excluded"] = {y: x for y, x in h["eps_excluded"].items() if y > "2019"}
        h["pe_window_start"] = "2019-01-01"


def with_2020(f, eps=2.73):
    """2020 in at a figure, from the Q4 2020 release."""
    for h in recast(f):
        if h["fy_label"] == "FY20":
            set_eps(h, 2020, eps)
    a = next(p for p in f["prints"] if p["quarter"] == "Q4 2020")["fy_actual"]
    a.pop("excluded_note")
    a.update(eps_normalized=eps)


def new_basis(f):
    """The company's adjusted EPS on the definition of July 2020: 2019 $4.95, 2020 $2.73 and the 2021 ranges."""
    for h in recast(f):
        set_eps(h, 2019, 4.95)
    with_2020(f)
    adj_guides(f)


def adj_guides(f):
    guides(f, lambda g: g.update(eps_guide=g["adj_only"], eps_guide_note="adjusted") if g.get("adj_only") else None)


def reported_eps(f):
    """2014-2019 as reported; the guides stay the company's adjusted ranges."""
    r = {}
    for h in f["history_vintages"]:
        for y, d in h["eps_detail"].items():
            if "reported" in d:
                r[y] = d["printed"] = h["eps_normalized"][y] = d["reported"]
    for p in f["prints"]:
        a = p.get("fy_actual", {})
        if a.get("fy") in (2015, 2016, 2017, 2018, 2019):
            a["eps_normalized"] = r[str(a["fy"])]
            for y, x in a.get("restates", {}).items():
                x["eps"] = r[y]


def ex2009(f):
    for h in f["history_vintages"]:
        if "2009" in h["eps_normalized"]:
            h["eps_normalized"]["2009"] = round(h["eps_normalized"]["2009"] + 0.46, 4)
            h["eps_detail"]["2009"]["printed"] = round(h["eps_detail"]["2009"]["printed"] + 0.46, 4)


def no_collins(f):
    """The base-business guide of October 2018 kept to the Q4 2018 release."""
    f["guides"] = [g for g in f["guides"] if g["source"] != "UT88"]


def neutral_segment(f):
    for p in f["prints"]:
        if p["carrier_pct"] is not None and p.get("carrier_name"):
            p["raw"].update(carrier_m=100, carrier_prior_m=100)
            p["carrier_pct"] = 0.0


sig = lambda v: [(f'_f(LATEST["{k}"])', v) for k in ("carrier_pct", "pw_pct", "sales_pct", "segm_bp", "ptm_bp")]
WIN = lambda n: [("d > minus_years(as_of, 10) and", f"d > minus_years(as_of, {n}) and")]
MARGIN = [('_f(LATEST["segm_bp"])', f'{ADJ_BP!r}[LATEST["quarter"]] if LATEST["quarter"] in {ADJ_BP!r} else _f(LATEST["segm_bp"])')]
NOBUY = [("BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0", "BUYBACK           = 0.0")]
BOUNDS = [("REV_MEDIAN_GROWTH = _median(REV_YOY) ", "REV_MEDIAN_GROWTH = _median(REV_YOY) if REV_YOY else FWD_MID_ "),
          ("REV_YOY           = [", "FWD_MID_ = sum(FWD_GUIDE) / 200\nREV_YOY           = [")]      # method r2's bounds rule: one revenue year, a neutral growth factor
# every year from the latest filing that reports it, on whichever basis, and every day of the window on that EPS (the PFE, HON and MMM seam)
SEAM = [("            if int(y) < int(y0):\n                v[d][y] = round(x * k[d][1], 4)", "            if int(y) < int(y0) and not (d == 'eps_normalized' and y in v['eps_excluded']):\n                v[d][y] = x"),
        ("eps_of = lambda d: k_eps[min(fiscal_year(d), max(k_eps))] if d < since else own[fy(d)]", "eps_of = lambda d: eps[fy(d)]"),
        ("window = [d for d in window if d < since or fy(d) not in excluded]", "window = [d for d in window if fy(d) not in excluded]")]
ALONE = [("            if int(y) < int(y0):\n", "            if False:\n"), ('        v["diluted_shares_m"].setdefault(y, x)\n', "        pass\n"), SEAM[1], SEAM[2]]
# the refused dates, built on the FY2019 10-K's $8.26 with Carrier and Otis against the price without them
REFUSED = [("        assert not gate(as_of, facts), gate(as_of, facts)\n", ""),
           ("    if dists:                                          # the years without the distributed", "    if dists and h.get('basis'):                       # the years without the distributed"),
           ("    if dists:                                          # each day's close over", "    if dists and kv:                                   # each day's close over"),
           ("    if dists:\n        (ye, ke)", "    if dists and kv:\n        (ye, ke)")]
LATE = ("2018 kept", "2015 kept", "2015 and 2018", "2020 in at", "the company's adjusted EPS of the new", "the adjusted 2021")
V = [
    ("main", facts0, engine0, []),
    ("the seam: each year from the latest filing, whichever its basis (PFE, HON, MMM)", facts0, engine0, SEAM),
    ("FY2019 alone, by the bounds rule (HON 2010)", facts_with(only_2019), sub(engine0, BOUNDS), ALONE),
    ("2018 kept at $1.50 without Carrier and Otis", facts_with(lambda f: keep(f, [2018])), engine0, []),
    ("2015 kept at $1.02 without them", facts_with(lambda f: keep(f, [2015])), engine0, []),
    ("2015 and 2018 kept", facts_with(lambda f: keep(f, [2015, 2018])), engine0, []),
    ("2020 in at the company's $2.73", facts_with(with_2020), engine0, []),
    ("the company's adjusted EPS of the new definition: $4.95, $2.73 and the 2021 ranges", facts_with(new_basis), engine0, []),
    ("the adjusted 2021 ranges as the EPS guide, the history as built", facts_with(adj_guides), engine0, []),
    ("2014-2019 EPS as reported, the guides adjusted", facts_with(reported_eps), engine0, []),
    ("no guide with Rockwell Collins in it for 2018", facts_with(no_collins), engine0, []),
    ("the segment margin change on the company's adjusted figures", facts0, sub(engine0, MARGIN), []),
    ("the first signal neutral (BASE)", facts_with(neutral_segment), engine0, []),
    ("2009 without its charges net of gains ($0.46 added back)", facts_with(ex2009), engine0, []),
    ("no revenue guide: the latest quarter's growth throughout", facts_with(lambda f: guides(f, lambda g: g.update(rev_guide_usd_b=None))), engine0, []),
    ("no EPS guide: the last full year's EPS throughout", facts_with(lambda f: guides(f, lambda g: g.update(eps_guide=None))), engine0, []),
    ("a five-year P/E window", facts0, engine0, WIN(5)),
    ("a three-year P/E window", facts0, engine0, WIN(3)),
    ("no net buyback in BASE", facts0, sub(engine0, NOBUY), []),
    ("every data signal at BEAR", facts0, sub(engine0, sig("-9999.0")), []),
    ("every data signal at XBULL", facts0, sub(engine0, sig("9999.0")), []),
    ("REFUSED", facts0, engine0, REFUSED),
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
        if name == "REFUSED":
            print("the 30 refused dates built on $8.26:", dict(Counter(x[0] for x in r.values())), dict(Counter(x[1] for x in r.values())))
            continue
        r = {**base, **r}
        ch = [d for d in dates if r[d][0] != base[d][0]]
        print(f"{name}: {len(ch)} classes {dict(Counter(f'{base[d][0]}->{r[d][0]}' for d in ch))} {ch[0] + '..' + ch[-1] if ch else ''}; "
              f"{sum(r[d][1] != base[d][1] for d in dates)} tiers")
