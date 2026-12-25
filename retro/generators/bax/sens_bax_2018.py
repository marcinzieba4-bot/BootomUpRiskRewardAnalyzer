#!/usr/bin/env python3
"""How far each BAX 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/bax/sens_bax_2018.py <scratch-out> [first last]     # a slice of the variants, to run slices one after another
"""
import contextlib
import copy
import functools
import io
import json
import os
import re
import runpy
import shutil
import sys
import types
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1]
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
import build_bax as B  # noqa: E402
import retro_tool as T  # noqa: E402

facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series("BAX"), B.load_series("^GSPC")
dates = B.weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def with_source(*pairs):
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in pairs:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_bax_variant")
    m.__file__ = B.__file__
    exec(compile(src, B.__file__, "exec"), m.__dict__)
    return m


def signals_at(vals):
    i, j = engine0.index("SIGNALS = ["), engine0.index('(THEME_SIGNAL_NAME, "/4"')
    b = engine0[i:j]
    b = b.replace('round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else _f(LATEST["gross_margin_bp"])', str(vals[3]))
    for k, v in zip(("cc_pct", "eps_pct", "sales_pct", None, "bio_cc_pct"), vals):
        if k:
            assert b.count(f'_f(LATEST["{k}"])') == 1
            b = b.replace(f'_f(LATEST["{k}"])', str(v))
    return engine0[:i] + b + engine0[j:]


new = lambda xs, day="2017-12-31": [x for x in xs if x["published"] > day]
WIN = "if d > minus_years(as_of, 10) and (not h"
SCALE = "        px = {d: (tuple(v * dist[\"yahoo_factor\"] for v in hlc) if d < dist[\"effective\"] else hlc) for d, hlc in px.items()}\n"
PE = "    pe = {d: px[d][2] / eps[fy(d)] for d in window}\n"
AFTER, RESTATED = "2015-07-01", "2020-03-17"
ADJ = {2014: 1.28, 2015: 1.38, 2016: 1.96, 2017: 2.48, 2018: 3.05, 2019: 3.31, 2020: 3.09}      # the company's figure, from its Q4 releases ...
ADJ_R = {2018: 2.91}                                                                          # ... and as the Q4 FY19 release restates it


def rework(f, y, eps, since="0000", out=None):
    """One history year at another EPS (None: left out) in every vintage, and Q4 release, from a day on."""
    for v in f["history_vintages"]:
        if v["published"] >= since and str(y) in v["revenue_usd_b"]:
            v["eps_normalized"].pop(str(y), None)
            v.setdefault("eps_excluded", {}).pop(str(y), None)
            if eps is None:
                v["eps_excluded"][str(y)] = "variant"
            else:
                v["eps_normalized"] = dict(sorted({**v["eps_normalized"], str(y): eps(v) if callable(eps) else eps}.items()))
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and a["fy"] == y and p["published"] >= since:
            a.pop("excluded", None)
            if eps is None:
                a["excluded"] = "variant"
            else:
                a["eps_normalized"] = eps(p) if callable(eps) else eps


def variant(name):
    f, e, m = copy.deepcopy(facts0), engine0, B
    if name == "the company's EPS without amortization from FY2014, its ranges as guides":
        for y in ADJ:
            rework(f, y, lambda x, y=y: ADJ_R.get(y, ADJ[y]) if x["published"] >= RESTATED else ADJ[y])
        for p in new(f["prints"]):
            r = p["raw"]
            r["eps_q"], r["eps_q_prior"] = r["adj_eps"], r["adj_eps_prior"]
            p.update(eps_q=r["eps_q"], eps_q_prior=r["eps_q_prior"], eps_pct=None if r["eps_q"] is None else round((r["eps_q"] / r["eps_q_prior"] - 1) * 100 + 0.0, 1))
        for g in new(f["guides"], "2017-01-01"):
            if "eps_guide_amort" in g:
                g["eps_guide"], g["eps_guide_note"] = g["eps_guide_amort"], "variant"
            elif g["source"] == "BX109":
                g["eps_guide"] = [3.02, 3.05]
    elif name == "reported EPS in every year of the history":
        for v in f["history_vintages"]:
            v["eps_normalized"] = {y: v["eps_reported"][y] for y in v["eps_normalized"]}
    elif name == "the last full year's EPS on every date":
        for g in f["guides"]:
            g.pop("eps_guide", None)
            g.setdefault("eps_unused", "variant")
    elif name == "the EPS range of July 2019 void from the release of 2019-10-24 (FY2018 stands)":
        m = with_source(('    ge, gr = stated("eps_guide"), stated("rev_guide_cc")\n',
                         '    ge, gr = stated("eps_guide"), stated("rev_guide_cc")\n    void = cur_fy == 2019 and as_of >= "2019-10-24"\n    ge = None if void else ge\n'),
                        ('    unused = unused["eps_unused"] if unused and not ge else None\n', '    unused = "variant" if void else unused["eps_unused"] if unused and not ge else None\n'))
    elif name == "the pension charge of the 8-K of 2019-10-09 taken off the EPS range ($1.09)":
        f["guides"].append({"fy": 2019, "published": "2019-10-10", "source": "BX106", "doc": "variant", "eps_guide": [1.72, 1.80], "eps_guide_note": "variant", "eps_quote": "variant"})
        f["guides"].sort(key=lambda g: g["published"])
    elif name == "the October 2020 EPS range kept (the 8-K of 2020-11-06 not used)":
        f["guides"] = [g for g in f["guides"] if g["source"] != "BX109"]
    elif name == "the restated years already from 2019-10-24 (hindsight: their EPS was not public)":
        v18 = next(v for v in f["history_vintages"] if v["source"] == "BX81")
        w = copy.deepcopy(v18)
        w["published"] = "2019-10-24"
        w["eps_normalized"].update({"2015": 0.46, "2017": 1.10, "2018": 2.84})
        w["dividend_annual"] = 0.88
        f["history_vintages"].insert(f["history_vintages"].index(v18) + 1, w)
    elif name == "the preliminary Q4 2019 sales of 2020-01-13 used (+7%, +8.5%; BASE at the 2020 range of 4-5%)":
        q = copy.deepcopy(next(p for p in f["prints"] if p["quarter"] == "Q3 FY19"))
        q["published"] = "2020-01-13"
        q["raw"].update(rev_m=3039.0, rev_prior_m=2841.0, cc_pct=8.5)
        r, gm = q["raw"], lambda c, n: round((n - c) / n * 100, 2)
        q.update(sales_b=3.039, sales_pct=round((3039 / 2841 - 1) * 100, 1), cc_pct=8.5, gross_margin=gm(r["cost_m"], 3039), gross_margin_bp=round((gm(r["cost_m"], 3039) - gm(r["cost_prior_m"], 2841)) * 100, 1))
        q["source"] = "BX107"
        f["prints"].insert([p["quarter"] for p in f["prints"]].index("Q4 FY19"), q)
        f["guides"].append({"fy": 2019, "published": "2020-01-13", "source": "BX107", "doc": "variant", "q_guide_cc": [4, 5], "q_period": "Q4 FY19", "q_quote": "variant"})
        f["guides"].sort(key=lambda g: g["published"])
    elif name == "the operational range of July 2020 for BASE (0-3%)":
        for g in f["guides"]:
            if g["doc"] == "Q2 FY20 release":
                g["rev_guide_cc"] = [0, 3]
    elif name == "FY2013 kept at $0.57":
        rework(f, 2013, 0.57)
    elif name == "FY2015 out once restated ($0.46)":
        rework(f, 2015, None, RESTATED)
    elif name == "FY2016 kept at $9.01, then $8.96":
        rework(f, 2016, lambda x: 8.96 if x["published"] >= RESTATED else 9.01)
    elif name == "FY2017 out as distorted by the tax reform":
        rework(f, 2017, None)
    elif name == "the distribution read as a split (Yahoo's factor kept)":
        m = with_source((SCALE, ""))
    elif name == "the P/E window from the distribution on":
        m = with_source((WIN, f'if d > minus_years(as_of, 10) and d >= "{AFTER}" and (not h'))
    elif name == "one footing: window days of the restated years priced without the business":
        m = with_source((PE, '    pe = {d: px[d][2] / (1.841 if d < dist["effective"] and fy(d) >= 2011 else 1) / eps[fy(d)] for d in window}\n'))
    elif name == "the history and the window from FY2011 (no year with the business)":
        for v in f["history_vintages"]:
            if v["published"] >= "2016-02-26":
                v["pe_window_start"] = "2011-01-01"
                for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
                    v[k] = {y: x for y, x in v[k].items() if int(y) >= 2011}
    elif name in ("the latest quarter's growth at constant rates on every date", "BASE at 0% growth on every date"):
        by = {p["quarter"]: p for p in f["prints"]}
        for g in f["guides"]:
            if g["doc"][:7] in by:
                g["q_guide_cc"] = [0, 0] if "0%" in name else [by[g["doc"][:7]]["cc_pct"]] * 2
                g.setdefault("q_period", f"Q{int(g['doc'][1]) % 4 + 1} FY{int(g['doc'][5:7]) + (g['doc'][1] == '4'):02d}")
    elif name.startswith("a P/E window of"):
        m = with_source((WIN, WIN.replace("10)", name.split()[4] + ")")))
    elif name == "every data signal at BEAR":
        e = signals_at((-8.0, -30.0, -2.0, -680.0, -14.0))
    elif name == "every data signal at XBULL":
        e = signals_at((16.0, 20.0, 13.0, 410.0, 22.0))
    elif name != "main":
        raise SystemExit(name)
    out, res = os.path.join(OUT, re.sub(r"\W+", "_", name)[:60]), {}
    shutil.rmtree(out, ignore_errors=True)
    for d in dates:
        buf = io.StringIO()
        with contextlib.redirect_stdout(io.StringIO()):
            m.build(d, f, raw, spx, e, out)
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    shutil.rmtree(out, ignore_errors=True)
    return res


NAMES = ["the company's EPS without amortization from FY2014, its ranges as guides", "reported EPS in every year of the history", "the last full year's EPS on every date",
         "the EPS range of July 2019 void from the release of 2019-10-24 (FY2018 stands)", "the pension charge of the 8-K of 2019-10-09 taken off the EPS range ($1.09)",
         "the October 2020 EPS range kept (the 8-K of 2020-11-06 not used)", "the restated years already from 2019-10-24 (hindsight: their EPS was not public)",
         "the preliminary Q4 2019 sales of 2020-01-13 used (+7%, +8.5%; BASE at the 2020 range of 4-5%)",
         "the operational range of July 2020 for BASE (0-3%)", "FY2013 kept at $0.57", "FY2015 out once restated ($0.46)", "FY2016 kept at $9.01, then $8.96",
         "FY2017 out as distorted by the tax reform", "the distribution read as a split (Yahoo's factor kept)", "the P/E window from the distribution on",
         "one footing: window days of the restated years priced without the business",
         "the history and the window from FY2011 (no year with the business)", "the latest quarter's growth at constant rates on every date", "BASE at 0% growth on every date",
         "a P/E window of 5 years", "a P/E window of 3 years", "every data signal at BEAR", "every data signal at XBULL"]
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    T.chart = functools.lru_cache(None)(T.chart)
    names = ["main"] + (NAMES[int(sys.argv[2]):int(sys.argv[3])] if len(sys.argv) > 3 else NAMES)
    with ProcessPoolExecutor(4) as ex:
        R = dict(zip(names, ex.map(variant, names)))
    base = R.pop("main")
    count = lambda k: {s: sum(v[k] == s for v in base.values()) for s in sorted({v[k] for v in base.values()})}
    print("main:", count(0), count(1))
    for n, r in R.items():
        ch = [d for d in dates if r[d][0] != base[d][0]]
        mv = {}
        for d in ch:
            mv[f"{base[d][0]}->{r[d][0]}"] = mv.get(f"{base[d][0]}->{r[d][0]}", 0) + 1
        print(f"{n}: {len(ch)} classes, {sum(r[d][1] != base[d][1] for d in dates)} tiers {mv or ''} {(ch[0], ch[-1]) if ch else ''}")
