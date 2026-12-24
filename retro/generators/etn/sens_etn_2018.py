#!/usr/bin/env python3
"""How far each ETN 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read. PART/PARTS runs a share of the variants, for parallel calls.

    python3 retro/generators/etn/sens_etn_2018.py SCRATCH [PART PARTS]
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
dates = B.weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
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
# 2010 on the basis of the 2011 split. From 2021 its adjusted earnings leave out intangible amortization too, which this history does not (2020: $0.67)
OPS = {"2008": 0.155, "2009": 0.16, "2010": 0.08, "2011": 0.03, "2012": 0.48, "2013": 0.23, "2014": 0.91, "2015": 0.07, "2016": 0.01, "2019": 0.42, "2020": 0.75}


def later(f):
    return [x for x in f["prints"] if x["published"] >= "2018-01-01"]


def add(f, items, guides=False):
    """EPS before the given items, by year; with the guides on the company's adjusted basis."""
    for v in f["history_vintages"]:
        if v["published"] >= "2017-01-01":
            for y in v["eps_normalized"]:
                v["eps_normalized"][y] = round(v["eps_normalized"][y] + items.get(y, 0), 4)
    for x in f["recasts"]:
        if x["fy"] == 2016:
            x["eps_normalized"] = round(x["eps_normalized"] + items.get("2016", 0), 4)
    for p in later(f):
        if "fy_actual" in p:
            a = p["fy_actual"]
            a["eps_normalized"] = round(a["eps_normalized"] + items.get(str(a["fy"]), 0), 4)
    for g in f["guides"]:
        if guides and "op_eps_guide" in g:
            g["eps_guide"] = g["op_eps_guide"]


def quarters(f, items):
    """Change a quarter's EPS and pre-tax income ($M), in its own print and as the year-ago quarter of the next year's."""
    for qn, (e, pt) in items.items():
        for name, s_ in ((qn, ""), (f"{qn[:5]}{int(qn[-2:]) + 1}", "_prior")):
            for p in f["prints"]:
                if p["quarter"] == name and p["published"] >= "2018-01-01":
                    p["raw"]["eps" + s_] = round(p["raw"]["eps" + s_] + e, 2)
                    p["raw"]["pt" + s_] += pt
                    p.update(B.derived(p["raw"]))


def guide_change(f, fy, by, since="2018-01-01", until="2099"):
    for g in f["guides"]:
        if g["fy"] == fy and "eps_guide" in g and since <= g["published"] <= until:
            g["eps_guide"] = [round(x + by, 4) for x in g["eps_guide"]]


def award(f):
    """The arbitration award of August 2018 off the year's guide from its 8-K ($.47) until the release that leaves it out."""
    i, g = next((i, g) for i, g in enumerate(f["guides"]) if g["source"] == "ET76")
    f["guides"].insert(i + 1, {k: v for k, v in g.items() if k in ("fy", "source", "doc")} | {"published": "2018-08-30", "quote": "", "eps_guide": [round(x - 0.47, 4) for x in g["eps_guide"]], "eps_note": "v"})


def nine_months(f):
    """2021 as nine months reported ($3.97) plus the fourth quarter's range of net income per share."""
    next(g for g in f["guides"] if g["source"] == "ET96").update(eps_guide=[5.25, 5.35], eps_note="v")


def withdrawn(f, fields):
    g = next(g for g in f["guides"] if "withdrawn" in g)
    g["withdrawn"] = fields


HEAD = "    if gq:\n        fwd, fwd_period"
NOW = lambda expr, cond="True": [(HEAD, f"    if {cond}:\n        fwd = {expr}\n        fwd_period, fwd_short, fwd_label, fwd_note = 'v', 'v', 'v', 'v'\n    elif gq:\n        fwd, fwd_period")]
q = {p["quarter"]: p["eps_q"] / (2 if p["published"] < "2011-03-01" else 1) for p in facts0["prints"]}
QS = [p["quarter"] for p in facts0["prints"]]
TTM = {QS[i]: round(sum(q[x] for x in QS[i - 3:i + 1]), 4) for i in range(3, len(QS))}
TT = f"    eps_now = {TTM!r}[latest['quarter']] * (1 if as_of >= '2011-03-01' else 2)\n"
sig = lambda v: [(f'float(LATEST["{k}"])', v) for k in ("organic_pct", "eps_pct", "sales_pct", "pt_margin_bp")] + \
    [('round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])', v)]
V = [
    ("main", facts0, engine0, [], None),
    ("the company's adjusted EPS throughout, history and guides", facts_with(lambda f: add(f, OPS, True)), engine0, [], None),
    ("2017 as reported, with the gain and the tax-law income", facts_with(lambda f: add(f, {"2017": 2.03})), engine0, [], None),
    ("2018 as reported, with the arbitration decision", facts_with(lambda f: add(f, {"2018": -0.48})), engine0, [], None),
    ("2017 and 2018 as reported, years and quarters", facts_with(lambda f: (add(f, {"2017": 2.03, "2018": -0.48}), quarters(f, {"Q3 FY17": (1.89, 1077), "Q4 FY17": (0.14, 0), "Q3 FY18": (-0.48, -275)}))), engine0, [], None),
    ("2019 before its charges, 5.76", facts_with(lambda f: add(f, {"2019": 0.51})), engine0, [], None),
    ("2020 before its charges, 4.24", facts_with(lambda f: add(f, {"2020": 0.75})), engine0, [], None),
    ("2019's guides with no charges deducted", facts_with(lambda f: [g.update(eps_guide=g["op_eps_guide"]) for g in f["guides"] if g["fy"] == 2019 and "op_eps_guide" in g]), engine0, [], None),
    ("February 2020's guide less 2019's charges of $.42", facts_with(lambda f: guide_change(f, 2020, -0.42)), engine0, [], None),
    ("the withdrawal of April 2020 ignored", facts_with(lambda f: withdrawn(f, [])), engine0, [], None),
    ("the withdrawal read as EPS only, the organic outlook standing", facts_with(lambda f: withdrawn(f, ["eps_guide"])), engine0, [], None),
    ("2021 as nine months plus the fourth quarter's range", facts_with(nine_months), engine0, [], None),
    ("the 2018 award off the guide from its 8-K", facts_with(award), engine0, [], None),
    ("pre-tax margins without the gains on businesses sold", facts_with(lambda f: quarters(f, {"Q1 FY20": (0, -221), "Q3 FY21": (0, -617)})), engine0, [], None),
    ("BASE with currency and deals", facts0, engine0, NOW("[x + (gx['fx'] if gx else 0) + (gd['deals'] if gd else 0) for x in gs['organic']]", "gs and (gx or gd)"), None),
    ("BASE with the currency effect", facts0, engine0, NOW("[x + gx['fx'] for x in gs['organic']]", "gs and gx"), None),
    ("BASE on the latest quarter's organic growth", facts0, engine0, NOW("[latest['organic_pct']] * 2"), None),
    ("no EPS guide: the last full year's EPS", facts_with(lambda f: drop(f, "eps_guide", "eps_note")), engine0, [], None),
    ("the last four quarters' EPS as current-year EPS", facts0, engine0, [(HEAD, TT + HEAD)], None),
    ("a five-year P/E window", facts0, engine0, [("d > minus_years(as_of, 10) and", "d > minus_years(as_of, 5) and")], None),
    ("no net buyback in BASE", facts0, sub(engine0, [("BUYBACK           = _cagr(SHARES_HIST[max(SHARES_HIST)], SHARES_HIST[min(SHARES_HIST)], max(SHARES_HIST) - min(SHARES_HIST))", "BUYBACK           = 0.0")]), [], None),
    ("the 2009 recession year outside the BEAR and XBULL growth rules", facts0, sub(engine0, [("for y in _FY[1:] if y - 1 in EPS_NORM]", "for y in _FY[1:] if y - 1 in EPS_NORM and y != 2009]"),
        ("for y in _FY[2:] if y - 2 in EPS_NORM)", "for y in _FY[2:] if y - 2 in EPS_NORM and y - 2 != 2009)")]), [], None),
    ("BULL measured from 2010 where 2009 is the first year", facts0, sub(engine0, [('"BULL":  _cagr(EPS_NORM[_FY[0]], EPS_NORM[_FY[-1]], _FY[-1] - _FY[0]),', '"BULL":  _cagr(EPS_NORM[max(_FY[0], 2010)], EPS_NORM[_FY[-1]], _FY[-1] - max(_FY[0], 2010)) if _FY[0] == 2009 else _cagr(EPS_NORM[_FY[0]], EPS_NORM[_FY[-1]], _FY[-1] - _FY[0]),')]), [], None),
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
