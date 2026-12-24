#!/usr/bin/env python3
"""How far each MA 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/ma/sens_ma.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_ma as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("MA"), load_series("^GSPC")
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()


def variant_module(*pairs):
    """A copy of build_ma with lines of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in pairs:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_ma_variant")
    m.__file__ = B.__file__
    exec(compile(src, B.__file__, "exec"), m.__dict__)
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
json.dump(base, open(os.path.join(OUT, "main_ma.json"), "w"), indent=0)
V = {}
# a Q4 print whose year is excluded (for the GAAP variant): the V builder's own handling
EXCL = (('            assert a["eps_normalized"] is not None, (p["quarter"], "an excluded Q4 year needs its encoding decided first")\n',
         '            if a["eps_normalized"] is None:\n'
         '                h.update(eps_excluded={**h.get("eps_excluded", {}), y: "a GAAP loss"})\n'),
        ('                     eps_normalized={**h["eps_normalized"], y: a["eps_normalized"]},',
         '                     eps_normalized={**h["eps_normalized"], **({y: a["eps_normalized"]} if a["eps_normalized"] is not None else {})},'))
# 1. GAAP throughout (the special items read as recurring): FY2005 $1.98 and FY2007 $8.00 kept; FY2006 $0.37 a distorted year by the
#    AAPL FY2002 test (the $395M stock donation alone exceeds its $50M net income; no figure excluding only one-offs then), excluded;
#    FY2008 $(1.95) a loss, excluded
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    e = v["eps_normalized"]
    e["2005"] = 1.98
    e.pop("2006", None)
    v["eps_excluded"] = {"2006": "GAAP $0.37, a distorted year (the AAPL FY2002 test)"}
    if "2007" in e:
        e["2007"] = 8.00
    if "2008" in e:
        e.pop("2008")
        v["eps_excluded"]["2008"] = "GAAP $(1.95), a loss"
for p in f["prints"]:
    a = p.get("fy_actual")
    if a and a["fy"] == 2007:
        a["eps_normalized"] = 8.00
    if a and a["fy"] == 2008:
        a["eps_normalized"] = None
V["GAAP EPS throughout (FY2006 distorted, FY2008 a loss, both excluded)"] = (f, engine0, variant_module(*EXCL))
# 2. FY2007 at GAAP $8.00 only (the World Cup settlement and the $3.4M litigation reserve left in)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if "2007" in v["eps_normalized"]:
        v["eps_normalized"]["2007"] = 8.00
for p in f["prints"]:
    if (p.get("fy_actual") or {}).get("fy") == 2007:
        p["fy_actual"]["eps_normalized"] = 8.00
V["FY2007 at GAAP $8.00"] = (f, engine0, B)
# 3. the special items left in the prints' operating margin and expense signal (as published, GAAP)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    p["raw"]["special_m"] = p["raw"]["special_prior_m"] = 0.0
    p.update(B.derived(p["raw"]))
V["special items left in the margin and expense signals"] = (f, engine0, B)
# 4. the longer-term performance objectives (8-K of 2008-05-29: "Average annual net revenue growth of 12 - 15%") read as a revenue guide
V["the 12-15% longer-term objective as BASE's revenue guide from 2008-05-29"] = (facts0, engine0, variant_module(
    ('    fwd = [latest["sales_pct"]] * 2\n',
     '    fwd = [12.0, 15.0] if as_of >= "2008-05-29" else [latest["sales_pct"]] * 2\n')))
# 5-6. every signal at its BEAR value, or at its XBULL value
for tag, idx in (("BEAR", 2), ("XBULL", 5)):
    e = engine0
    for key in ("sales_pct", "net_to_gross_bp", "opex_gap_pp", "receivables_gap_pp"):
        line = next(l for l in e.split("\n") if f'float(LATEST["{key}"])' in l)
        vals = line.split("(")[1].split(",")
        e = e.replace(f'float(LATEST["{key}"])', vals[idx].strip(), 1)
    e = e.replace('float(LATEST["op_margin_bp"])', {"BEAR": "-1440.0", "XBULL": "700.0"}[tag], 1)
    V[f"every signal at its {tag} value"] = (facts0, e, B)
res = {}
for name, (f, e, mod) in V.items():
    r = classify_all(f, e, name.split()[0] + str(len(res)), mod)
    res[name] = diff(base, r)
    print(f"{name}: {res[name][0]} classes, {res[name][1]} tiers, {res[name][2]}, {res[name][3]}")
json.dump({k: list(v) for k, v in res.items()}, open(os.path.join(OUT, "sens_ma.json"), "w"), indent=1)
