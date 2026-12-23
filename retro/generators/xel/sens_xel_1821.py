#!/usr/bin/env python3
"""How far each XEL 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/xel/sens_xel_1821.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_xel as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("XEL"), load_series("^GSPC")
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_xel with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_xel_variant")
    m.__file__ = B.__file__
    exec(compile(src.replace(old, new), B.__file__, "exec"), m.__dict__)
    return m


def classify_all(facts, engine, tag, mod=B):
    out = os.path.join(OUT, tag)
    shutil.rmtree(out, ignore_errors=True)
    res = {}
    for d in dates:
        with contextlib.redirect_stdout(io.StringIO()):
            mod.build(d, facts, raw, spx, engine, out)
        mp = os.path.join(out, d, "model.py")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(mp, run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    return res


def diff(a, b):
    mv = {}
    for d in dates:
        if a[d][0] != b[d][0]:
            k = f"{a[d][0]}->{b[d][0]}"
            mv[k] = mv.get(k, 0) + 1
    ch = [d for d in dates if a[d][0] != b[d][0]]
    return len(ch), sum(a[d][1] != b[d][1] for d in dates), mv, (ch[0], ch[-1]) if ch else None


base = classify_all(facts0, engine0, "main")
cnt, tiers, by_year = {}, {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
    by_year.setdefault(d[:4], {}).setdefault(base[d][0], 0)
    by_year[d[:4]][base[d][0]] += 1
print("main:", cnt, tiers)
print("by year:", by_year)
json.dump(base, open(os.path.join(OUT, "main_xel_1821.json"), "w"), indent=0)
V = {}
# 1. no EPS guide used: the last full year's EPS on every date
f = copy.deepcopy(facts0)
f["eps_guides"] = []
V["no EPS guide used: the last full year's EPS"] = (f, engine0, B)
# 2. GAAP $2.25 for 2017 instead of the ongoing $2.30
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if "2017" in v["eps_normalized"]:
        v["eps_normalized"]["2017"] = 2.25
for p in f["prints"]:
    if p.get("fy_actual", {}).get("fy") == 2017:
        p["fy_actual"]["eps_normalized"] = 2.25
V["GAAP for 2017 ($2.25)"] = (f, engine0, B)
# 3. Q4 2017 and Q4 2018 (its year-ago quarter) at GAAP
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["quarter"] in ("Q4 2017", "Q4 2018"):
        p["raw"].update(zip(("eps_q", "eps_q_prior"), {"Q4 2017": (0.37, 0.45), "Q4 2018": (0.42, 0.37)}[p["quarter"]]))
        p.update(B.derived(p["raw"]))
V["the Q4 2017 and Q4 2018 prints' EPS at GAAP"] = (f, engine0, B)
# 4. the raised and narrowed ranges unused (each year's first range stands all year)
f = copy.deepcopy(facts0)
first = {}
f["eps_guides"] = [g for g in f["eps_guides"] if g["eps_guide"] == first.setdefault(g["fy"], g["eps_guide"])]
V["the raised and narrowed ranges unused (the first range stands)"] = (f, engine0, B)
# 5. the dividend as the releases round it ($0.41, $0.46), and each new rate from the 10-K that announces it
f = copy.deepcopy(facts0)
for d in f["dividends"]:
    p = [p for p in f["prints"] if p["source"] == d["source"]]
    if d["published"] >= "2018-01-01":
        d["quarterly"] = p[0]["raw"]["dps_q"]
V["the dividends as the releases round them"] = (f, engine0, B)
f = copy.deepcopy(facts0)
for v, q in zip([v for v in f["history_vintages"] if v["published"] >= "2018-01-01"], (0.38, 0.405, 0.43, 0.4575)):
    f["dividends"].append({"published": v["published"], "quarterly": q, "source": v["sources"][0], "note": "the 10-K's announced rate"})
f["dividends"].sort(key=lambda d: d["published"])
V["each new dividend rate from its 10-K"] = (f, engine0, B)
# 5b. BASE at 0% on the revenue growth of Q1 2021 and of Q2 2021 (the winter storm's gas costs and their recovery)
for qs in (("Q1 2021",), ("Q1 2021", "Q2 2021", "Q3 2021")):
    m = variant_module('    fwd = [sales_pct] * 2\n', f'    fwd = [0.0 if latest["quarter"] in {qs!r} else sales_pct] * 2\n')
    V[f"BASE at 0% on the revenue growth of {', '.join(qs)}"] = (facts0, engine0, m)
# 6./7. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-1.0", "-44.0", "-2180.0", "-410.0", "-54.0")), ("XBULL", ("6.0", "19.0", "1000.0", "240.0", "75.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["rse_pct"])', '_f(LATEST["sales_pct"])', '_f(LATEST["opm_bp"])', '_f(LATEST["nm_bp"])',
                         '_f(LATEST["eps_pct"])'), vals):
        assert key in blk
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
# 8. a five-year P/E window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]\n',
                     '    window = [d for d in days if d > minus_years(as_of, 5) and d >= h["pe_window_start"]]\n')
V["a five-year P/E window"] = (facts0, engine0, mod)
# 9. the Q4 prints' full years unused before the 10-Ks (the vintages only)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["published"] >= "2018-01-01":
        p.pop("fy_actual", None)
mod9 = variant_module('        assert p["q"] != 4 or p["fy"] in reported(h), (as_of, p["quarter"], "a Q4 print ahead of its 10-K needs full-year actuals")\n',
                      '        pass\n')
V["the Q4 prints' full years unused (the 10-Ks only)"] = (f, engine0, mod9)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
