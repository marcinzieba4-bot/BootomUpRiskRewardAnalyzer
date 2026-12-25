#!/usr/bin/env python3
"""How far each FNMA 2008-2009 judgement call moves the classes, and a control on each notice. The 105 dates are rebuilt with one encoding
changed (in memory, into a scratch folder) and classified offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/fnma/sens_fnma.py <scratch-out>
"""
import contextlib
import copy
import io
import json
import os
import runpy
import shutil
import sys
from multiprocessing import Pool

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_fnma as B  # noqa: E402
import retro_tool as T  # noqa: E402

sheet = json.load(open(B.FACTS, encoding="utf-8"))
# the facts of 2008-2009 alone: a later range extends the sheet (sens_fnma_1013.py reads the whole of it)
facts0 = {k: [x for x in v if x["published"] <= "2009-12-31"] if isinstance(v, list) else v for k, v in sheet.items()}
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
dates = B.weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
tax = T.load_taxonomy()


def run(job):
    i, facts, engine = job
    out = os.path.join(OUT, f"v{i}")
    shutil.rmtree(out, ignore_errors=True)
    res = {}
    for d in dates:
        with contextlib.redirect_stdout(io.StringIO()):
            B.build(d, facts, raw, spx, engine, out)
        text = open(os.path.join(out, d, "model.py"), encoding="utf-8").read()
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"], text)
    shutil.rmtree(out)
    return res


V = {"main": (facts0, engine0)}
# 1. EPS after extraordinary items and cumulative effects (the headline figure)
f = copy.deepcopy(facts0)
NET = {"1998": 3.23, "1999": 3.72, "2000": 4.29, "2001": 5.71, "2002": 3.81, "2003": 8.08, "2004": 4.94, "2005": 6.01, "2006": 3.65}
for v in f["history_vintages"]:
    v["eps_normalized"] = {y: NET[y] for y in v["eps_normalized"]}
V["EPS after extraordinary items and cumulative effects"] = (f, engine0)
# 2. the history from 2002, the first restated year (1998-2001 as first filed left out)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
        v[k] = {y: x for y, x in v[k].items() if int(y) >= 2002}
    v["pe_window_start"] = "2002-01-01"
V["history and price window from 2002"] = (f, engine0)
# 3. FY06's income over the latest quarter's diluted shares (the anchor on the current share count)
e = engine0.replace("import math\n", "import math\n_K = SHARES_HIST[2006] / (SHARES_DIL_B * 1000) if SHARES_DIL_B > 2 else 1.0\nEPP_TODAY_EPS *= _K\n"
                    "PE_PCTL = {k: v for k, v in PE_PCTL.items()}\n", 1)
V["the anchor over the latest quarter's diluted shares, from Q3 2008"] = (facts0, e)
# 4. no net share issuance in BASE
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["diluted_shares_m"] = {y: 1000.0 for y in v["diluted_shares_m"]}
V["no net share change in BASE"] = (f, engine0)
# 5. BASE growth 0 in place of the latest quarter's revenue growth
a = '"BASE":  FWD_MID + MARGIN_CONTRIB + BUYBACK,'
assert a in engine0
V["BASE growth 0%"] = (facts0, engine0.replace(a, '"BASE":  0.0,'))
# 6. every data signal at its BEAR or XBULL value
m = 'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["pretax_margin_bp"])'
for lab, vals in (("BEAR", (-71.0, 820.0, 142.0, 46.0, -6120.0)), ("XBULL", (39.0, -270.0, -27.0, -18.0, 2190.0))):
    e = engine0
    for k, x in zip(('float(LATEST["sales_pct"])', 'float(LATEST["credit_cost_bp"])', 'float(LATEST["expense_gap_pp"])',
                     'float(LATEST["delinquency_pct"])', m), vals):
        assert e.count(k) == 1, k
        e = e.replace(k, str(x))
    V[f"every data signal at its {lab} value"] = (facts0, e)
NV = len(V)
for i, n in enumerate(facts0["notices"]):
    f = copy.deepcopy(facts0)
    f["notices"][i]["text"] = "CTRL"
    V[f"control: notice of {n['published']} ({n['topic']})"] = (f, engine0)

if __name__ == "__main__":
    with Pool(min(4, os.cpu_count() or 1)) as pool:
        R = dict(zip(V, pool.map(run, [(i, *x) for i, x in enumerate(V.values())], chunksize=1)))
    base = R["main"]
    for name, r in list(R.items())[1:]:
        if name.startswith("control"):
            ch = [d for d in dates if r[d][2] != base[d][2]]
            print(f"{name}: {len(ch)} models change, first {ch[0] if ch else '-'}, last {ch[-1] if ch else '-'}")
            continue
        mv = {}
        for d in dates:
            if r[d][0] != base[d][0]:
                mv.setdefault(f"{base[d][0]}->{r[d][0]}", []).append(d)
        print(f"{name}: {sum(map(len, mv.values()))} classes, {sum(r[d][1] != base[d][1] for d in dates)} tiers",
              {k: (len(x), x[0], x[-1]) for k, x in mv.items()})
