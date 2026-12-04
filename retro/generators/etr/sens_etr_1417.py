#!/usr/bin/env python3
"""How far each ETR 2014-2017 judgement call moves the classes: rebuild the 208 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/etr/sens_etr_1417.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_etr as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("ETR"), load_series("^GSPC")
dates = weekly_dates("2014-01-06", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 208
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_etr with one passage of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_etr_variant")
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
base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers, flush=True)
json.dump(base, open(os.path.join(OUT, "main.json"), "w"), indent=0)
V = {}
NEW = lambda x: x["published"] >= "2014-01-01"          # the facts of this batch
# 1. 2013 and 2014 at GAAP ($3.99, $5.22): the Vermont Yankee decision's costs, the HCM and the spin-merge expenses read as recurring.
#    (2015 and 2016 at GAAP are losses, $(0.99) and $(3.26): the ETR builder has no encoding for a loss year inside the history, so that
#    reading is not built; README "ETR 2014-2017")
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if NEW(v):
        for y, g in (("2013", 3.99), ("2014", 5.22)):
            if y in v["eps_normalized"]:
                v["eps_normalized"][y] = g
for p in f["prints"]:
    if NEW(p) and p.get("fy_actual") and p["fy_actual"]["fy"] in (2013, 2014):
        p["fy_actual"]["eps_normalized"] = p["fy_actual"]["raw"]["eps_as_reported"]
V["2013 and 2014 at GAAP ($3.99, $5.22: the closure decision's costs read as recurring)"] = (f, engine0, B)
# 2. the tax items the company keeps in both bases read as one-offs: 2015 $4.30, 2016 $5.12; the guides revised for them back to the
#    range without them (FY2016 from 2016-08-02: $6.60-7.40 less $2.01; FY2017 from 2017-08-02: $6.80-7.40 less $2.05; FY2015's
#    Q3 revision, which names tax benefits without a figure, back to $5.10-5.90)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if NEW(v):
        for y, x in (("2015", 4.30), ("2016", 5.12)):
            if y in v["eps_normalized"]:
                v["eps_normalized"][y] = x
for p in f["prints"]:
    if NEW(p) and p.get("fy_actual") and p["fy_actual"]["fy"] in (2015, 2016):
        p["fy_actual"]["eps_normalized"] = {2015: 4.30, 2016: 5.12}[p["fy_actual"]["fy"]]
for g in f["guides"]:
    if NEW(g):
        if g["fy"] == 2016 and g["eps_lo"] == 6.60:
            g["eps_lo"], g["eps_hi"] = round(6.60 - 2.01, 2), round(7.40 - 2.01, 2)
        if g["fy"] == 2017 and g["eps_lo"] == 6.80:
            g["eps_lo"], g["eps_hi"] = 4.75, 5.35
        if g["fy"] == 2015 and g["eps_lo"] == 5.50:
            g["eps_lo"], g["eps_hi"] = 5.10, 5.90
V["the tax items read as one-offs (2015 $4.30, 2016 $5.12; the revised guides without them)"] = (f, engine0, B)
# 3. the Q3 2015 'around $6.00' as a point guide
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if NEW(g) and g["fy"] == 2015 and g["eps_lo"] == 5.50:
        g["eps_lo"] = g["eps_hi"] = 6.00
V["the Q3 2015 'around $6.00' read as a point guide"] = (f, engine0, B)
# 4. no EPS guide: the last full year's EPS stands on every date (the rollover rule)
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if not NEW(g) and g["fy"] < 2014]
V["no EPS guide (the last full year's EPS on every date)"] = (f, engine0, B)
# 5. the margin change of the quarters whose special items exceed $0.40 a share in either column at 0bp (the impairments out of the
#    as-reported margin)
f = copy.deepcopy(facts0)
big = [p["quarter"] for p in f["prints"] if NEW(p) and any(abs(a) > 0.40 or abs(b) > 0.40 for _, a, b in p["special_items"])]
for p in f["prints"]:
    if p["quarter"] in big:
        p["margin_bp"] = 0.0
V[f"the margin change at 0bp in the impairment quarters ({', '.join(big)})"] = (f, engine0, variant_module(NOCHECK, ""))
# 6./7. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-15.0", "-7.0", "-55.0", "-67.0", "-1270.0")), ("XBULL", ("3.0", "5.0", "33.0", "44.0", "240.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('float(LATEST["kwh_pct"])', 'float(LATEST["seg_pct"])', 'float(LATEST["sales_pct"])', 'float(LATEST["eps_pct"])'), vals):
        assert key in blk
        blk = blk.replace(key, val)
    k = 'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["margin_bp"])'
    assert k in blk
    blk = blk.replace(k, vals[4])
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
# 8. a five-year P/E window
V["a five-year P/E window"] = (facts0, engine0, variant_module(
    "    window = [d for d in days if d > minus_years(as_of, 10) and (not pe_start or d >= pe_start)]",
    "    window = [d for d in days if d > minus_years(as_of, 5) and (not pe_start or d >= pe_start)]"))
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
