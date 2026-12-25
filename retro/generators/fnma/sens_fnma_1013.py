#!/usr/bin/env python3
"""How far each FNMA 2010-2013 judgement call moves the classes, and a control on each new notice, listing record and the CLOUD reading. The 209
dates are rebuilt with one encoding changed (in memory, into a scratch folder) and classified offline with retro_tool's own classifier. No outcome is
read. The runner is sens_fnma.py's.

    python3 retro/generators/fnma/sens_fnma_1013.py <scratch-out>
"""
import copy
import os
import sys
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sens_fnma as M  # noqa: E402

M.dates = M.B.weekly_dates("2010-01-04", "2013-12-31", sorted(M.raw), M.sheet["prints"])
# the facts to the end of 2013 alone: a later range extends the sheet (sens_fnma_1417.py)
facts0 = {k: [x for x in v if x["published"] <= "2013-12-31"] if isinstance(v, list) else v for k, v in M.sheet.items()}
engine0, START = M.engine0, "2010-01-01"
new = lambda f, k: [x for x in f[k] if x["published"] >= START]
V = {"main": (facts0, engine0)}


def variant(name, change, engine=None):
    f = copy.deepcopy(facts0)
    change(f)
    V[name] = (f, engine or engine0)


def drop12(f):                      # FY2012 read as distorted: out with its own days, the anchor stays FY2006
    v = f["history_vintages"][-1]
    v["eps_excluded"]["2012"] = "left out in this variant"
    v["eps_normalized"].pop("2012")
    v["anchor_shares_m"] = 972.0


def eps12(x):
    def g(f):
        f["history_vintages"][-1]["eps_normalized"]["2012"] = x
    return g


def from2002(f):
    for v in new(f, "history_vintages") + [f["history_vintages"][-5]]:
        for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
            v[k] = {y: x for y, x in v[k].items() if int(y) >= 2002}
        v["pe_window_start"] = "2002-01-01"


def basis10(f):                     # the 2010 growth rates across the consolidation: the quarter's growth on the quarter before instead
    for p in new(f, "prints"):
        if p["fy"] == 2010:
            r = p["raw"]
            r["revenue_prior_m"] = r["revenue_m"]
            p.update(M.B.derived(r))


variant("FY2012 left out (the anchor stays FY2006's $3.64)", drop12)
variant("FY2012 EPS before the $4,224M undistributed to Treasury ($0.95)", eps12(round((1397 + 4224) / 5893, 2)))
variant("history and price window from 2002", from2002)
variant("no revenue change in 2010 (the two bases not compared)", basis10)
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
for kind, key in (("notices", "text"), ("listings", "exchange")):
    for i, n in enumerate(facts0[kind]):
        if n["published"] >= START:
            variant(f"control: {kind} {n['published']} ({n.get('topic', n.get('symbol'))})", lambda f, i=i, kind=kind, key=key: f[kind][i].update({key: "CTRL"}))
for i, v in enumerate(facts0["history_vintages"]):
    if v.get("cloud_note"):
        variant(f"control: the CLOUD reading of the {v['fy_label']} vintage", lambda f, i=i: f["history_vintages"][i].update(cloud_note="CTRL"))

if __name__ == "__main__":
    with Pool(min(4, os.cpu_count() or 1)) as pool:
        R = dict(zip(V, pool.map(M.run, [(i, *x) for i, x in enumerate(V.values())], chunksize=1)))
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
