#!/usr/bin/env python3
"""How far each PCG 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/pcg/sens_pcg_1821.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_pcg as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("PCG"), load_series("^GSPC")
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_pcg with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_pcg_variant")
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
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers)
json.dump(base, open(os.path.join(OUT, "main_pcg_1821.json"), "w"), indent=0)
V = {}
NEW = [v for v in facts0["history_vintages"] if v["published"] >= "2018-01-01"]

# 1. the GAAP ranges unused (the EIX 2019-2021 reading: no range of 2020-2021 gives a field), so the last full year's EPS (FY19's non-GAAP
#    core $3.93) stands from the FY2019 10-K
f = copy.deepcopy(facts0)
f["gaap_guides"] = []
V["the GAAP ranges unused (FY19's $3.93 stands)"] = (f, engine0, B)
# 2. a loss-midpoint GAAP range keeps the last positive range instead of giving no field (the CRM 2012 alternative)
f = copy.deepcopy(facts0)
keep = []
for g in f["gaap_guides"]:
    if sum(g["eps_guide"]) <= 0:
        prev = [x for x in keep if x["fy"] == g["fy"] and sum(x["eps_guide"]) > 0]
        if prev:
            keep.append(dict(prev[-1], published=g["published"], source=g["source"], doc=g["doc"]))
            continue
    keep.append(g)
f["gaap_guides"] = keep
V["a loss-midpoint GAAP range keeps the last positive range"] = (f, engine0, B)
# 3. the Wildfire Fund amortization read as a one-off: FY2020 at its non-GAAP core $1.61 (kept), the core ranges as the guides
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if "2020" in v.get("eps_excluded", {}):
        del v["eps_excluded"]["2020"]
        v["eps_normalized"]["2020"] = 1.61
        v["eps_basis"]["2020"] = "CORE"
        v["eps_sources"]["2020"] = "PC82"
        v["eps_rows"]["2020"] = "SENSITIVITY"
f["eps_guides"] = f["eps_guides"] + [{k: g[k] for k in ("fy", "published", "source", "doc", "eps_guide", "quote")} for g in f["core_guides"]]
f["eps_guides"].sort(key=lambda g: g["published"])
f["gaap_guides"], f["core_guides"] = [], []
V["the Wildfire Fund amortization as a one-off: FY2020 core $1.61, core ranges as guides (history and guides)"] = (f, engine0, B)
# 4. every item impacting comparability (non-core item) of 2011-2019 read as recurring: those years at GAAP, the 2018 and 2019 losses
#    excluded (so FY17's GAAP $3.21 anchors 2019-2021); the GAAP ranges as before
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if v["published"] < "2018-01-01":
        continue
    for y in [y for y in list(v["eps_normalized"]) if 2011 <= int(y) <= 2019]:
        if v["eps_gaap"][y] > 0:
            v["eps_normalized"][y] = v["eps_gaap"][y]
            v["eps_basis"][y] = "GAAP"
        else:
            for k in ("eps_normalized", "eps_basis", "eps_sources", "eps_rows"):
                v[k].pop(y)
            v.setdefault("eps_excluded", {})[y] = "SENSITIVITY: a GAAP loss"
V["non-core items of 2011-2019 as recurring: GAAP, the 2018-2019 losses excluded"] = (f, engine0, B)
# 5./6. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-1123.0", "-17.0", "-16.0", "-14390.0", "-125.0")), ("XBULL", ("340.0", "12.0", "59.0", "7780.0", "60.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["util_pct"])', '_f(LATEST["elec_pct"])', '_f(LATEST["sales_pct"])', '_f(LATEST["opm_bp"])',
                         '_f(LATEST["eps_pct"])'), vals):
        assert key in blk
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
# 7. the Utility's earnings at their BEAR value where not reported (every date of the range), instead of BASE
e = engine0
assert e.count('_f(LATEST["util_pct"])') == 1
e = e.replace('_f(LATEST["util_pct"])', '(_f(LATEST["util_pct"]) if LATEST["util_pct"] is not None else -1123.0)')
V["the Utility's earnings at BEAR where n/r"] = (facts0, e, B)
# 8. a five-year P/E window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]\n',
                     '    window = [d for d in days if d > minus_years(as_of, 5) and d >= h["pe_window_start"]]\n')
V["a five-year P/E window"] = (facts0, engine0, mod)
# 9. no buyback term from the Plan's share issuance: the FY2020 vintage's 2020 share count at 2019's (the dilution unread)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if "2020" in v["diluted_shares_m"]:
        v["diluted_shares_m"]["2020"] = v["diluted_shares_m"]["2019"]
V["the 2020 share issuance unread in the buyback term"] = (f, engine0, B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
