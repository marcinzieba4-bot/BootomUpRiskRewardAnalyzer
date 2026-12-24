#!/usr/bin/env python3
"""TSLA 2022-2026 controls (retro/README.md, "TSLA 2022-2026"): alter one value of each fact published from 2022 on and check that no model dated
before its publication changes, and which later ones do. In memory and temporary folders; nothing in the repository changes.

    python3 retro/generators/tsla/controls_tsla_2226.py            # every control, in as many processes as there are cores
"""
import contextlib, copy, io, json, multiprocessing, os, shutil, sys, tempfile
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_tsla as B  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
import functools, retro_tool
for _n in ("load_taxonomy", "chart"):      # read once per process: the files do not change during a run
    setattr(retro_tool, _n, functools.lru_cache(None)(getattr(retro_tool, _n)))

START, END = "2022-01-03", "2026-12-18"
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("TSLA"), load_series("^GSPC")
tsla = B.trading_days("TSLA")
dates = weekly_dates(START, END, sorted(spx), facts0["prints"])
g = lambda d, f: B.gate(d, f, {k: c for k, c in tsla.items() if k <= d})
new = lambda k: [(i, x) for i, x in enumerate(facts0[k]) if x["published"] >= START]


def build_all(f):
    tmp, res = tempfile.mkdtemp(), {}
    with contextlib.redirect_stdout(io.StringIO()):
        for d in dates:
            B.build(d, f, raw, spx, engine, tmp)
            res[d] = open(os.path.join(tmp, d, "model.py"), encoding="utf-8").read()
    shutil.rmtree(tmp)
    return res


def put(path, val):
    """A change of one value: `path` leads to it, `val` is the new value or a function of the old one."""
    def fn(f):
        x = f
        for k in path[:-1]:
            x = x[k]
        x[path[-1]] = val(x[path[-1]]) if callable(val) else val
        if path[0] == "prints" and path[2] == "raw":
            f["prints"][path[1]].update(B.derived(f["prints"][path[1]]["raw"]))
    return fn


C = []         # (name, published, the change)
for i, p in new("prints"):
    for key, by in (("rev_m", 100), ("deliveries", 1000), ("auto_cost_m", 50), ("opex_m", 50), ("op_m", 50), ("cash_m", 500), ("eps_q", 0.07)):
        C.append((f"{p['quarter']} print, {key}", p["published"], put(("prints", i, "raw", key), lambda v, by=by: v + by)))
    for key in ("asp_text", "non_gaap_text", "next_print"):
        C.append((f"{p['quarter']} print, {key}", p["published"], put(("prints", i, key), "CTRL")))
    if p.get("fy_actual"):
        C.append((f"{p['quarter']} print, the year's EPS", p["published"], put(("prints", i, "fy_actual", "eps_gaap"), lambda v: v + 0.07)))
for i, v in new("history_vintages"):
    for k in v["words"]:
        C.append((f"{v['fy_label']} 10-K, its words '{k}'", v["published"], put(("history_vintages", i, "words", k), "CTRL")))
    y = max(v["eps_normalized"])
    C.append((f"{v['fy_label']} 10-K, its dividend sentence", v["published"], put(("history_vintages", i, "no_dividend_quote"), "CTRL")))
    for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
        C.append((f"{v['fy_label']} 10-K, {k} of {y}", v["published"], put(("history_vintages", i, k, y), lambda x: x * 1.1)))
for key in ("guides", "deliveries"):
    for i, x in new(key):
        C.append((f"{key} {x['source']} {x.get('about') or x['quarter']}", x["published"],
                  put((key, i, "quote" if key == "guides" else "deliveries"), "CTRL" if key == "guides" else 1)))
for i, x in new("splits"):
    C.append(("the split's label", x["published"], put(("splits", i, "label"), "CTRL")))
BASE = build_all(facts0)


def one(j):
    name, pub, fn = C[j]
    f = copy.deepcopy(facts0)
    fn(f)
    r = build_all(f)
    return j, [d for d in dates if r[d] != BASE[d]]


if __name__ == "__main__":
    assert not [d for d in dates if g(d, facts0)]
    bad = n = first_hit = inert = 0

    def report(name, pub, ch, want=None):
        global bad, n, first_hit, inert
        first = min((d for d in dates if d >= pub), default=None)
        early = [d for d in ch if d < pub]
        ok = not early and (want is None or ch == want)
        n, bad, first_hit, inert = n + 1, bad + (not ok), first_hit + (first in ch), inert + (not ch)
        if not ok or not ch or first not in ch:
            print(f"{'ok  ' if ok else 'FAIL'} {name} (published {pub}): {len(ch)} dates change" + (f", {ch[0]} .. {ch[-1]}" if ch else "")
                  + (f"; not the first date on or after it ({first})" if ch and first not in ch else "") + (f"; EARLY {early[:3]}" if early else ""), flush=True)
    # the gate: a vintage with no positive year refuses its dates until the next Q4 update or 10-K, and no other
    for i, v in new("history_vintages"):
        f = copy.deepcopy(facts0)
        for p in f["history_vintages"][i]["periods"].values():
            p["eps_diluted"] = -1.0
        end = min([x["published"] for k in ("history_vintages", "q4_actuals") for _, x in new(k) if x["published"] > v["published"]] + ["9999"])
        report(f"gate: {v['fy_label']} vintage's years", v["published"], [d for d in dates if g(d, f)], [d for d in dates if v["published"] <= d < end])
    with multiprocessing.get_context("fork").Pool(os.cpu_count()) as pool:
        got = dict(pool.imap_unordered(one, range(len(C))))
    for j, (name, pub, _) in enumerate(C):
        report("model: " + name, pub, got[j])
    print(f"{n} controls: {n - bad} pass, {bad} fail; {first_hit} change the first weekly date on or after publication, {inert} change none")
    sys.exit(1 if bad else 0)
