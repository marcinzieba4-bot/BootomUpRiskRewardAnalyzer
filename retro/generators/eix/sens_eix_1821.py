#!/usr/bin/env python3
"""How far each EIX 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/eix/sens_eix_1821.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_eix as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
engine20 = open(B.ENGINE2, encoding="utf-8").read()
raw, spx = load_series("EIX"), load_series("^GSPC")
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()
os.makedirs(OUT, exist_ok=True)


def variant_module(old, new):
    """A copy of build_eix with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_eix_variant")
    m.__file__ = B.__file__
    exec(compile(src.replace(old, new), B.__file__, "exec"), m.__dict__)
    return m


def classify_all(facts, engine, tag, mod=B, engine2=None):
    out = os.path.join(OUT, tag)
    shutil.rmtree(out, ignore_errors=True)
    e2 = os.path.join(OUT, f"{tag}_eix2.tmpl")
    with open(e2, "w", encoding="utf-8") as fh:
        fh.write(engine2 or engine20)
    keep, mod.ENGINE2 = mod.ENGINE2, e2
    res = {}
    try:
        for d in dates:
            with contextlib.redirect_stdout(io.StringIO()):
                mod.build(d, facts, raw, spx, engine, out)
            mp = os.path.join(out, d, "model.py")
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                g = runpy.run_path(mp, run_name="__retro__")
            q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
            res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    finally:
        mod.ENGINE2 = keep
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
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers, flush=True)
json.dump(base, open(os.path.join(OUT, "main_eix_1821.json"), "w"), indent=0)
V = {}
g1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)
CORE = {"2019": 4.70, "2020": 4.52}          # the Q4 2019 and Q4 2020 releases' core EPS (the reconciliation tables)


def core_prints(f):
    """The prints from the Q3 2019 release back on core earnings (the basis change unused)."""
    f.pop("basis_change", None)
    for p in f["prints"]:
        if p.pop("basis", None):
            p.pop("basis_note")
            r = p["raw"]
            r["sce_m"], r["sce_prior_m"] = r.pop("core_sce_m"), r.pop("core_sce_prior_m")
            r["eps_q"], r["eps_q_prior"] = r.pop("core_eps_q"), r.pop("core_eps_q_prior")
            p.update(sce_pct=g1(r["sce_prior_m"], r["sce_m"]), eps_q=r["eps_q"], eps_q_prior=r["eps_q_prior"],
                     eps_pct=g1(r["eps_q_prior"], r["eps_q"]))


# 1. core EPS throughout (the Wildfire Insurance Fund amortization read as a one-off): FY2019-FY2020 at the company's core EPS, the core
#    ranges from the Q3 2019 release as fields, the prints' SCE and EPS signals on core
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for y, c in CORE.items():
        if y in v["eps_normalized"]:
            v["eps_normalized"][y] = c
    v["margin_signal_name"] = "EPS growth (core)"
for g in f["eps_guides"]:
    g.pop("no_field", None)
core_prints(f)
V["core EPS throughout (the Wildfire Insurance Fund amortization read as a one-off)"] = (f, engine0, B)
# 2. the basic (GAAP-labelled) ranges from the Q3 2019 release as the field, as published (they include non-core items to date only)
f = copy.deepcopy(facts0)
dg = {(g["fy"], g["published"]): g for g in f["display_guides"]}
for g in f["eps_guides"]:
    if g.pop("no_field", None):
        g["eps_guide"] = dg[(g["fy"], g["published"])]["eps_guide"]
V["the basic ranges from the Q3 2019 release as guides"] = (f, engine0, B)
# 3. FY2020 excluded as distorted on its charges alone (the $899M after-tax 2017/2018 wildfire charge against $739M of net income),
#    as the latest year (its days out of the window; FY19's GAAP $3.78 the last full year)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if "2020" in v["eps_normalized"]:
        del v["eps_normalized"]["2020"]
        v["eps_excluded"] = {"2020": "distorted on its wildfire charges alone"}
V["FY2020 excluded (the wildfire charges alone against its net income)"] = (f, engine0, B)
# 4. FY2018 at GAAP (the 2017/2018 wildfire charges read as recurring): a loss, excluded as the latest year and then a gap
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if "2018" in v["eps_normalized"]:
        del v["eps_normalized"]["2018"]
        v["eps_excluded"] = {"2018": "a GAAP loss"}
V["FY2018 at GAAP (a loss, excluded): the wildfire charges read as recurring"] = (f, engine0, B)
# 5. the prints' SCE and EPS signals kept on core (the history and guides as decided)
f = copy.deepcopy(facts0)
core_prints(f)
V["the prints' SCE and EPS signals kept on core"] = (f, engine0, B)
# 6. EMG at its BEAR value on every print (n/r read as lost)
e, e2 = engine0, engine20
for x in ("e", "e2"):
    t = locals()[x]
    assert t.count('_f(LATEST["emg_pct"])') == 1
    t = t.replace('_f(LATEST["emg_pct"])', '(_f(LATEST["emg_pct"]) if LATEST["emg_pct"] is not None else -113.0)')
    if x == "e":
        e = t
    else:
        e2 = t
V["EMG at its BEAR value where n/r"] = (facts0, e, B, e2)
# 7./8. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-1036.0", "-113.0", "-14.0", "-7320.0", "-69.0")), ("XBULL", ("216.0", "168.0", "17.0", "7110.0", "109.0"))):
    outs = []
    for t in (engine0, engine20):
        i0, i1 = t.index("SIGNALS = ["), t.index("THEME_SIGNAL_NAME, \"/4\"")
        blk = t[i0:i1]
        for key, val in zip(('_f(LATEST["sce_pct"])', '_f(LATEST["emg_pct"])', '_f(LATEST["sales_pct"])', '_f(LATEST["opm_bp"])',
                             '_f(LATEST["eps_pct"])'), vals):
            assert key in blk
            blk = blk.replace(key, val)
        outs.append(t[:i0] + blk + t[i1:])
    V[f"every data signal at its {lab} value"] = (facts0, outs[0], B, outs[1])
# 9. a five-year P/E window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]\n',
                     '    window = [d for d in days if d > minus_years(as_of, 5) and d >= h["pe_window_start"]]\n')
V["a five-year P/E window"] = (facts0, engine0, mod)
# 10. no EPS guide used at all (the FY2019 core ranges of May and July 2019 unused too)
f = copy.deepcopy(facts0)
f["eps_guides"] = [g for g in f["eps_guides"] if g["published"] < "2018-01-01"]
V["no EPS guide used (the May and July 2019 core ranges too)"] = (f, engine0, B)
for name, t in V.items():
    f, e, m = t[:3]
    e2 = t[3] if len(t) > 3 else None
    r = classify_all(f, e, "v", m, e2)
    c, ti, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {ti} tiers {mv} {span or ''}", flush=True)
