#!/usr/bin/env python3
"""TSLA controls (retro/README.md, "TSLA"): alter one value of each dated fact and check that nothing dated before its publication changes.
In memory and a temporary folder; nothing in the repository changes.

    python3 retro/generators/tsla/controls_tsla.py

The gate: each vintage's and each Q4 release's latest full year set to a positive EPS must change the gate's result from its publication until
the next vintage (or the 10-K that replaces the Q4 year) and nowhere else; each interim's figure may change only the refusals that name it.
The models: each print's revenue, deliveries, automotive cost and full year; the two vintages' figures and quoted words; each outlook
statement; each delivery release; the split. A change must leave every model dated before the fact's publication as it was, and the script says
whether the first weekly date on or after it changes.
"""
import contextlib, copy, io, json, os, shutil, sys, tempfile
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_tsla as B  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402

facts0 = json.load(open(B.FACTS, encoding="utf-8"))
for _k, _v in facts0.items():          # this script tests the facts of 2008-2021; controls_tsla_2226.py the later ones
    if isinstance(_v, list):
        facts0[_k] = [x for x in _v if x["published"] <= "2021-12-31"]
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("TSLA"), load_series("^GSPC")
tsla = B.trading_days("TSLA")
allw = B.weekly_dates("2008-01-01", "2020-12-31", spx) + weekly_dates("2021-01-01", "2021-12-31", sorted(spx), facts0["prints"])
g = lambda d, f: B.gate(d, f, {k: c for k, c in tsla.items() if k <= d})
g0 = {d: g(d, facts0) for d in allw}
bad = n = first_hit = inert = 0


def report(name, pub, changed, dates, want=None):
    global bad, n, first_hit, inert
    first = min((d for d in dates if d >= pub), default=None)
    early = [d for d in changed if d < pub]
    ok = not early and (want is None or changed == want)
    n += 1
    bad += not ok
    first_hit += first in changed
    inert += not changed
    print(f"{'ok  ' if ok else 'FAIL'} {name} (published {pub}): {len(changed)} dates change" + (f", {changed[0]} .. {changed[-1]}" if changed else "")
          + ("" if first in changed or not changed else f"; not the first date on or after it ({first})") + (f"; EARLY {early[:3]}" if early else ""), flush=True)


vs = facts0["history_vintages"]
for i, v in enumerate(vs):
    y = max(int(k) for k, p in v["periods"].items() if p["months"] == 12)
    f = copy.deepcopy(facts0)
    e = f["history_vintages"][i]["periods"][str(y)]
    e["eps_diluted"] = 1.0 if e["eps_diluted"] <= 0 else -1.0
    nxt = min([w["published"] for w in vs[i + 1:]] + ["9999"])
    report(f"gate: {v['fy_label']} vintage's {y}", v["published"], [d for d in allw if g(d, f) != g0[d]], allw, [d for d in allw if v["published"] <= d < nxt and (g0[d] or e["eps_diluted"] < 0)])
for i, a in enumerate(facts0["q4_actuals"]):
    f = copy.deepcopy(facts0)
    p = f["q4_actuals"][i]["period"]
    p["eps_diluted"] = 1.0 if p["eps_diluted"] <= 0 else -1.0
    end = min(w["published"] for w in vs if str(a["fy"]) in w["periods"])
    report(f"gate: Q4 {a['fy']} release's year", a["published"], [d for d in allw if g(d, f) != g0[d]], allw, [d for d in allw if a["published"] <= d < end and (g0[d] or p["eps_diluted"] < 0)])
for i, x in enumerate(facts0["interims"]):
    f = copy.deepcopy(facts0)
    f["interims"][i]["ytd_eps_diluted"] += 50.0
    ch = [d for d in allw if g(d, f) != g0[d]]
    assert all(g(d, f) for d in ch), "an interim let a date pass"
    report(f"gate: Q{x['q']} {x['fy']} interim", x["published"], ch, allw)

dates = [d for d in allw if not g0[d]]
tmp = tempfile.mkdtemp()


def build_all(f):
    res = {}
    with contextlib.redirect_stdout(io.StringIO()):
        for d in dates:
            B.build(d, f, raw, spx, engine, tmp)
            res[d] = open(os.path.join(tmp, d, "model.py"), encoding="utf-8").read()
    return res


base = build_all(facts0)


def model(name, pub, fn):
    f = copy.deepcopy(facts0)
    fn(f)
    r = build_all(f)
    report("model: " + name, pub, [d for d in dates if r[d] != base[d]], dates)


def raw_change(i, key, by):
    def fn(f):
        p = f["prints"][i]
        p["raw"][key] += by
        p.update(B.derived(p["raw"]))
    return fn


for i, p in enumerate(facts0["prints"]):
    for key, by in (("rev_m", 100), ("deliveries", 1000), ("auto_cost_m", 50), ("opex_m", 50), ("cash_m", 500)):
        model(f"{p['quarter']} print, {key}", p["published"], raw_change(i, key, by))
    if p.get("fy_actual"):
        model(f"{p['quarter']} print, the year's EPS", p["published"], lambda f, i=i: f["prints"][i]["fy_actual"].update(eps_gaap=0.65))
        model(f"{p['quarter']} print, the prior quarter", p["published"], lambda f, i=i: f["prints"][i]["prior_quarter"].update(sales_pct=1.0))
for i, v in enumerate(vs):
    if "words" not in v:
        continue
    for k in v["words"]:
        model(f"{v['fy_label']} 10-K, its words '{k}'", v["published"], lambda f, i=i, k=k: f["history_vintages"][i]["words"].update({k: "CTRL"}))
    model(f"{v['fy_label']} 10-K, its dividend sentence", v["published"], lambda f, i=i: f["history_vintages"][i].update(no_dividend_quote="CTRL"))
    if v["eps_normalized"]:
        model(f"{v['fy_label']} 10-K, its EPS", v["published"], lambda f, i=i: f["history_vintages"][i].update(eps_normalized={"2020": 0.65}))
        model(f"{v['fy_label']} 10-K, its revenue", v["published"], lambda f, i=i: f["history_vintages"][i].update(revenue_usd_b={"2020": 32.0}))
for key in ("guides", "deliveries"):
    for i, x in enumerate(facts0[key]):
        model(f"{key} {x['source']} {x.get('about') or x['quarter']}", x["published"],
              lambda f, key=key, i=i: f[key][i].update({"quote": "CTRL"} if key == "guides" else {"deliveries": 1}))
model("the split's label", facts0["splits"][0]["published"], lambda f: f["splits"][0].update(label="CTRL"))
shutil.rmtree(tmp)
print(f"{n} controls: {n - bad} pass, {bad} fail; {first_hit} change the first weekly date on or after publication, {inert} change none")
sys.exit(1 if bad else 0)
