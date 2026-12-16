#!/usr/bin/env python3
"""How far each DUK 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/duk/sens_duk.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_duk as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("DUK"), load_series("^GSPC")
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_duk with one passage of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_duk_variant")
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


NOCHECK = ("    for p in [p for p in facts[\"prints\"] if p[\"published\"] <= as_of]:      # each print as published must match its raw figures\n"
           "        check_print(p)\n")
base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers, flush=True)
json.dump(base, open(os.path.join(OUT, "main.json"), "w"), indent=0)
V = {}
# 1. the Spectra Energy distribution read as a split: Yahoo's adjusted prices before 2007-01-03 (the window's earlier days without Spectra)
V["the Spectra distribution as a split (Yahoo's adjusted prices before 2007-01-03)"] = (facts0, engine0, variant_module(
    '        px = {d: (tuple(v * yahoo[x["effective"]] for v in hlc) if d < x["effective"] else hlc) for d, hlc in px.items()}',
    '        pass'))
# 2. the P/E window only from the spin-off (2007-01-03): no day priced with Spectra
V["the P/E window from 2007-01-03 (no day priced with Spectra)"] = (facts0, engine0, variant_module(
    '    pe_start = f"{lead + 1}-01-01" if lead else None',
    '    pe_start = "2007-01-03"'))
# 3. the incentive targets used as published (no basis statement: the marks read as harmless)
f = copy.deepcopy(facts0)
f["basis_statements"] = []
V["the incentive targets used as published (the marks reading undone)"] = (f, engine0, B)
# 4. no EPS target at all (the incentive targets read as no guide)
f = copy.deepcopy(facts0)
f["guides"] = []
V["no EPS target (the incentive targets read as no guide)"] = (f, engine0, B)
# 5. GAAP EPS from continuing operations throughout (2006 $0.91, 2007 $1.22 then $1.20, the prints as reported), no target
f = copy.deepcopy(facts0)
f["guides"] = []
for v in f["history_vintages"]:
    for y, x in (("2006", 0.91), ("2007", 1.20)):
        if y in v["eps_normalized"]:
            v["eps_normalized"][y] = x
for p in f["prints"]:
    p["eps_q"], p["eps_q_prior"] = p["eps_gaap"], p["eps_gaap_prior"]
    p["eps_pct"] = round(round((p["eps_q"] / p["eps_q_prior"] - 1) * 100, 2), 1)
    if p.get("fy_actual") and p["fy"] == 2007:
        p["fy_actual"]["eps_normalized"] = 1.22
        p["fy_actual"]["restates"] = {}
    for r in p.get("revisions", []):
        r.update(fy_eps=1.20, eps_q=p["eps_q"], eps_pct=p["eps_pct"])
V["GAAP EPS throughout (ongoing figures and targets unused)"] = (f, engine0, variant_module(NOCHECK, ""))
# 6. the adjusted measure read as usable: 2008 at $1.21, the targets as fields, the prints' EPS on the company's measure
f = copy.deepcopy(facts0)
f["basis_statements"] = []
for v in f["history_vintages"]:
    if "2008" in v["eps_normalized"]:
        v["eps_normalized"]["2008"] = 1.21
for p in f["prints"]:
    p["eps_q"], p["eps_q_prior"] = p["eps_op"], p["eps_op_prior"]
    p["eps_pct"] = round(round((p["eps_q"] / p["eps_q_prior"] - 1) * 100, 2), 1)
    if p.get("fy_actual") and p["fy"] == 2008:
        p["fy_actual"]["eps_normalized"] = 1.21
V["the adjusted measure as usable (the marks as one-offs)"] = (f, engine0, variant_module(NOCHECK, ""))
# 7./8. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-8.0", "-6.0", "-14.0", "-24.0", "-920.0")), ("XBULL", ("21.0", "3.0", "55.0", "44.0", "560.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('float(LATEST["usfeg_pct"])', 'float(LATEST["gwh_pct"])', 'float(LATEST["sales_pct"])', 'float(LATEST["eps_pct"])'), vals):
        assert key in blk
        blk = blk.replace(key, val)
    k = 'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["margin_bp"])'
    assert k in blk
    blk = blk.replace(k, vals[4])
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
