#!/usr/bin/env python3
"""How far each PEG 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/peg/sens_peg.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_peg as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("PEG"), load_series("^GSPC")
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_peg with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_peg_variant")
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
json.dump(base, open(os.path.join(OUT, "main_peg.json"), "w"), indent=0)
V = {}
# 1. 2002 at the company's ongoing EPS ($3.70, the Q4 2003 release: excluding the Argentine write-down and the Argentine businesses'
#    operating loss) instead of GAAP $1.94, in every vintage
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if "2002" in v["eps_normalized"]:
        v["eps_normalized"]["2002"] = 3.70
        v["eps_published"]["2002"] = f["sources"]["PG12"]["published"]
V["2002 at the company's ongoing $3.70"] = (f, engine0, B)
# 2. GAAP throughout: the history and the Q4 prints' years at GAAP EPS from continuing operations, and no guide (PSEG gives no GAAP range)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["eps_normalized"] = dict(v["eps_gaap"])
    v["eps_published"] = dict(v["eps_gaap_published"])
for p in f["prints"]:
    if "fy_actual" in p:
        p["fy_actual"]["eps_normalized"] = p["fy_actual"]["eps_gaap"]
f["eps_guides"] = []
V["GAAP EPS from continuing operations throughout, no guide"] = (f, engine0, B)
# 3. no EPS guide used: the last full year's operating EPS on every date (the rollover rule)
f = copy.deepcopy(facts0)
f["eps_guides"] = []
V["no EPS guide used: the last full year's operating EPS"] = (f, engine0, B)
# 4. the FY2009 guide used to the year's end (the recurring basis of the Q1-Q3 2009 releases not read)
f = copy.deepcopy(facts0)
for g in f["eps_guides"]:
    g.pop("basis_recurring", None)
V["the FY2009 operating guide used on its new basis"] = (f, engine0, B)
# 5. the 2009 prints' EPS signal on operating EPS (both quarters without the NDT fund's and MTM results) instead of GAAP
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["eps_basis"] == "reported":
        r = p["raw"]
        p.update(eps_basis="operating", eps_q=r["eps_op_q"], eps_q_prior=r["eps_op_q_prior"], eps_pct=B.g1(r["eps_op_q_prior"], r["eps_op_q"]))
V["the 2009 prints' EPS signal on operating EPS"] = (f, engine0, B)
# 6. 2008 at GAAP from continuing operations ($1.93, the lease transaction reserves read as recurring), in the Q4 2008 print and the vintage
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if "2008" in v["eps_normalized"]:
        v["eps_normalized"]["2008"] = v["eps_gaap"]["2008"]
for p in f["prints"]:
    if p.get("fy_actual", {}).get("fy") == 2008:
        p["fy_actual"]["eps_normalized"] = p["fy_actual"]["eps_gaap"]
V["2008 at GAAP $1.93 (the lease reserves as recurring)"] = (f, engine0, B)
# 7./8. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-78.0", "-60.0", "-10.0", "-1740.0", "-105.0")), ("XBULL", ("22.0", "41.0", "35.0", "320.0", "92.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["power_pct"])', '_f(LATEST["pseg_pct"])', '_f(LATEST["sales_pct"])', '_f(LATEST["opm_bp"])',
                         '_f(LATEST["eps_pct"])'), vals):
        assert key in blk
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
# 9. a five-year P/E window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]\n',
                     '    window = [d for d in days if d > minus_years(as_of, 5) and d >= h["pe_window_start"]]\n')
V["a five-year P/E window"] = (facts0, engine0, mod)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
