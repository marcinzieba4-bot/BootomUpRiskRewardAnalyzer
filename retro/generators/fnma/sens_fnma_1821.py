#!/usr/bin/env python3
"""How far each FNMA 2018-2021 judgement call moves the classes, and a control on each new notice and theme reading. The 209 dates are rebuilt
with one encoding changed (in memory, into a scratch folder) and classified offline with retro_tool's own classifier. No outcome is read. The
runner is sens_fnma.py's.

    python3 retro/generators/fnma/sens_fnma_1821.py <scratch-out>
"""
import contextlib
import copy
import io
import os
import shutil
import sys
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sens_fnma as M  # noqa: E402

M.dates = M.B.weekly_dates("2018-01-01", "2021-12-31", sorted(M.raw), M.sheet["prints"])
# the facts to the end of 2021 alone: a later range extends the sheet
facts0 = {k: [x for x in v if x["published"] <= "2021-12-31"] if isinstance(v, list) else v for k, v in M.sheet.items()}
engine0, START = M.engine0, "2018-01-01"
V = {"main": (facts0, engine0)}


def job(x):
    """A control only needs the models' text, so they are built, not run; every other variant is run and classified."""
    i, name, facts, engine = x
    if not name.startswith("control"):
        return M.run((i, facts, engine))
    out, res = os.path.join(M.OUT, f"v{i}"), {}
    for d in M.dates:
        with contextlib.redirect_stdout(io.StringIO()):
            M.B.build(d, facts, M.raw, M.spx, engine, out)
        res[d] = (None, None, open(os.path.join(out, d, "model.py"), encoding="utf-8").read())
    shutil.rmtree(out)
    return res


def variant(name, change, engine=None):
    f = copy.deepcopy(facts0)
    change(f)
    engine = engine or engine0
    if not name.startswith("control"):           # a P/E floor or median under 1x rounds down to 0, which the engine cannot divide by: held at 1x
        for a in ("EPP_MIN_PE = float(", "CONS_EXIT_PE  = float("):
            assert engine.count(a) == 1, a
            engine = engine.replace(a, a.replace("float(", "max(1.0, "))
    V[name] = (f, engine)


def drop(y, anchor):                # one year read as distorted: out with its own days
    def g(f):
        for v in f["history_vintages"][-5:]:
            if y in v["eps_normalized"]:
                v["eps_normalized"].pop(y)
                v["eps_excluded"][y] = "left out in this variant"
                if "2020" in v["eps_excluded"]:       # the builder's words for a $0.00 year expect FY2019 before it
                    v["eps_excluded"]["2020"] = "left out"
                v["anchor_shares_m"] = v["diluted_shares_m"].get(anchor, 972.0)
    return g


def eps(values):
    def g(f):
        for v in f["history_vintages"][-5:]:
            for y, x in values.items():
                if y in v["revenue_usd_b"]:
                    v["eps_normalized"][y] = x
                    v["eps_excluded"].pop(y, None)
    return g


NET = {"2012": 17224 / 5893, "2013": 83963 / 5762, "2014": 14208 / 5762, "2015": 10954 / 5762, "2016": 12313 / 5893, "2017": 2463 / 5762, "2018": 15959 / 5893,
       "2019": 14160 / 5893, "2020": 11805 / 5893}
variant("FY2012 left out", drop("2012", "2016"))
variant("FY2016 left out (the anchor is FY2012's $0.24 to February 2019)", drop("2016", "2012"))
variant("FY2018 left out (the anchor stays FY2016's $0.01 to February 2020)", drop("2018", "2016"))
variant("FY2019 left out (the anchor stays FY2018's $0.57)", drop("2019", "2018"))
variant("FY2020 kept, unrounded ($15M over 5,893M shares, $0.0025)", eps({"2020": 15 / 5893}))
variant("FY2016 and FY2019 EPS unrounded ($0.0131, $0.0324)", eps({"2016": 77 / 5893, "2019": 191 / 5893}))
variant("EPS on net income before Treasury's part, FY2012 to FY2020", eps(NET))
variant("no net share change in BASE", lambda f: [v.update(diluted_shares_m={y: 1000.0 for y in v["diluted_shares_m"]}) for v in f["history_vintages"]])
a = '"BASE":  FWD_MID + MARGIN_CONTRIB + BUYBACK,'
assert a in engine0
variant("BASE growth 0%", lambda f: None, engine0.replace(a, '"BASE":  0.0,'))
m = 'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["pretax_margin_bp"])'
for lab, vals in (("BEAR", (-71.0, 820.0, 142.0, 46.0, -6120.0)), ("XBULL", (39.0, -270.0, -27.0, -18.0, 2190.0))):
    e = engine0
    for k, x in zip(('float(LATEST["sales_pct"])', 'float(LATEST["credit_cost_bp"])', 'float(LATEST["expense_gap_pp"])',
                     'float(LATEST["delinquency_pct"])', m), vals):
        assert e.count(k) == 1, k
        e = e.replace(k, str(x))
    variant(f"every data signal at its {lab} value", lambda f: None, e)
for i, n in enumerate(facts0["notices"]):
    if n["published"] >= START:
        variant(f"control: notice {n['published']} ({n['topic']})", lambda f, i=i: f["notices"][i].update(text="CTRL"))
for i, v in enumerate(facts0["history_vintages"]):
    if v["published"] >= START:
        variant(f"control: the CLOUD reading of the {v['fy_label']} vintage", lambda f, i=i: f["history_vintages"][i].update(cloud_note="CTRL"))
        for t in v["theme_notes"]:
            variant(f"control: the {t} reading of the {v['fy_label']} vintage", lambda f, i=i, t=t: f["history_vintages"][i]["theme_notes"].update({t: "CTRL"}))

if __name__ == "__main__":
    with Pool(min(4, os.cpu_count() or 1)) as pool:
        R = dict(zip(V, pool.map(job, [(i, n, *x) for i, (n, x) in enumerate(V.items())], chunksize=1)))
    base = R["main"]
    for name, r in list(R.items())[1:]:
        if name.startswith("control"):
            ch = [d for d in M.dates if r[d][2] != base[d][2]]
            print(f"{name}: {len(ch)} models change, first {ch[0] if ch else '-'}, last {ch[-1] if ch else '-'}")
            continue
        mv = {}
        for d in M.dates:
            if r[d][0] != base[d][0]:
                mv.setdefault(f"{base[d][0]}->{r[d][0]}", []).append(d)
        print(f"{name}: {sum(map(len, mv.values()))} classes, {sum(r[d][1] != base[d][1] for d in M.dates)} tiers",
              {k: (len(x), x[0], x[-1]) for k, x in mv.items()})
