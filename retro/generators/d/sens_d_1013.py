#!/usr/bin/env python3
"""How far each D 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/d/sens_d_1013.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_d as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("D"), load_series("^GSPC")
dates = weekly_dates("2010-01-04", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_d with one passage of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_d_variant")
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


NOCHECK = ("    for p in public:                               # a print public on AS_OF must match its raw figures\n"
           "        check_print(p)\n")
NR_LOOSE = variant_module('        assert engine.count(old) == 1, ("an n/r edit must match the engine once", old)\n', "")
base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers, flush=True)
json.dump(base, open(os.path.join(OUT, "main.json"), "w"), indent=0)
by_year = {}
for d in dates:
    by_year.setdefault(d[:4], {}).setdefault(base[d][0], 0)
    by_year[d[:4]][base[d][0]] += 1
print("by year:", by_year, flush=True)
V = {}
PR = {(p["fy"], p["q"]): p for p in facts0["prints"]}
# 1. the 2011-2013 operating guides used as published all year (no basis statement from 2010 on)
f = copy.deepcopy(facts0)
f["basis_statements"] = [b for b in f["basis_statements"] if b["published"] < "2010-01-01"]
V["the 2011-2013 operating guides used as published (no basis statement)"] = (f, engine0, B)
# 2. the decommissioning trusts' net gains read as a one-off: no 2013 statement, and 2009 at the operating $3.27 in the vintages from
#    the FY2010 10-K (the Q1 2010 release relabels Peoples' results as discontinued operations); 2011 and 2012 stay GAAP (Kewaunee's and
#    the plants' own results)
f = copy.deepcopy(facts0)
f["basis_statements"] = [b for b in f["basis_statements"] if b["fy"] != 2013]
for v in f["history_vintages"]:
    if v["published"] >= "2011-01-01" and "2009" in v["eps_normalized"]:
        v["eps_normalized"]["2009"] = 3.27
V["the decommissioning trusts' net gains read as a one-off"] = (f, engine0, B)
# 3. operating EPS throughout 2009-2012 (the plants' and Kewaunee's own results and the trusts' gains read as one-offs): every
#    2010-2013 guide used, 2009 $3.27, 2011 $3.05, 2012 $3.05 kept
f = copy.deepcopy(facts0)
f["basis_statements"] = [b for b in f["basis_statements"] if b["published"] < "2010-01-01"]
OPS = {"2009": 3.27, "2011": 3.05, "2012": 3.05}
for v in f["history_vintages"]:
    if v["published"] >= "2010-01-01":
        for y, e in OPS.items():
            if y in v["eps_normalized"]:
                v["eps_normalized"][y] = e
        v.pop("eps_excluded", None)
for p in f["prints"]:
    a = p.get("fy_actual")
    if a and p["published"] >= "2010-01-01":
        a["eps_normalized"] = a["raw"]["eps_op"][0]
        a.pop("excluded", None)
    for r in p.get("revisions", []):
        r.pop("fy_eps", None)
V["operating EPS throughout 2009-2012"] = (f, engine0, B)
# 4. GAAP EPS from continuing operations for every year from 2009 (2010 at GAAP too: $5.02, then $5.20; the Q4 2010 print's year at its
#    reported $4.68, revised to $4.76)
f = copy.deepcopy(facts0)
GAAP10 = {"FY10": 5.02, "FY11": 5.02, "FY12": 5.20}
for v in f["history_vintages"]:
    if v["fy_label"] in GAAP10:
        v["eps_normalized"]["2010"] = GAAP10[v["fy_label"]]
a = PR[(2010, 4)]["fy_actual"]
for p in f["prints"]:
    if (p["fy"], p["q"]) == (2010, 4):
        p["fy_actual"]["eps_normalized"] = p["fy_actual"]["raw"]["eps_gaap"][0]
        p["fy_actual"]["eps_basis"] = "as-reported"
        p["revisions"][0]["fy_eps"] = p["revisions"][0]["fy_eps_gaap"]
V["GAAP EPS for every year from 2009 (2010 too)"] = (f, engine0, B)
# 5. FY2012 kept at GAAP (no exclusion: the Q4 2012 release's $1.01, then the 10-K's $0.57)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v.pop("eps_excluded", None) if v["fy_label"] == "FY12" else None
for p in f["prints"]:
    if p.get("fy_actual"):
        p["fy_actual"].pop("excluded", None)
V["FY2012 kept at GAAP (not excluded)"] = (f, engine0, B)
# 6. a 2010 statement from the Q2 2010 release (the trusts' $12M and $(12)M listed for 2010, net $0)
f = copy.deepcopy(facts0)
q2 = PR[(2010, 2)]
f["basis_statements"].append({"fy": 2010, "published": q2["published"], "source": q2["source"], "quote": "", "what": "the trusts' net gains",
                              "note": "sensitivity"})
V["a 2010 basis statement from the Q2 2010 release"] = (f, engine0, B)
# 7. no EPS guide at all
f = copy.deepcopy(facts0)
f["guides"] = []
V["no EPS guide (the last full year's EPS on every date)"] = (f, engine0, B)
# 8./9. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-46.0", "-52.0", "-47.0", "-25.0", "-540.0")), ("XBULL", ("29.0", "19.0", "68.0", "27.0", "340.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('float(LATEST["gen_pct"])', 'float(LATEST["infra_pct"])', 'float(LATEST["sales_pct"])', 'float(LATEST["eps_pct"])'), vals):
        assert key in blk
        blk = blk.replace(key, val)
    k = 'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["margin_bp"])'
    assert k in blk
    blk = blk.replace(k, vals[4])
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], NR_LOOSE)
# 10. a five-year P/E window
V["a five-year P/E window"] = (facts0, engine0, variant_module(
    "    window = [d for d in days if d > minus_years(as_of, 10) and (not pe_start or d >= pe_start) and fiscal_year(d) not in gaps]",
    "    window = [d for d in days if d > minus_years(as_of, 5) and (not pe_start or d >= pe_start) and fiscal_year(d) not in gaps]"))
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
