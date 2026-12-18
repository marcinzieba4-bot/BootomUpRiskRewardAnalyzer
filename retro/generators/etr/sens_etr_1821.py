#!/usr/bin/env python3
"""How far each ETR 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/etr/sens_etr_1821.py <scratch-out>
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
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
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
NEW = lambda x: x["published"] >= "2018-01-01"          # the facts of this batch
ADJ_EPS = {"2019": 5.40, "2020": 5.66}                  # the Q4 2019 and Q4 2020 releases' adjusted EPS (the whole EWC business out)
# the EWC contribution to as-reported EPS for the guided year that each adjusted guide's filing estimates (words beside the range; the
# hurricane 8-Ks of 2020-09-22 and 2021-09-22 state none, so the latest earlier estimate for the year is carried)
EWC_EST = {"2019-02-20": -1.25, "2019-05-01": -1.20, "2019-07-31": -0.95, "2019-10-30": -0.70, "2020-02-19": -0.40, "2020-05-11": -1.25,
           "2020-07-29": -0.55, "2020-10-28": -0.30, "2021-02-24": -1.45, "2021-04-28": -1.70, "2021-08-04": -1.10, "2021-11-03": -0.80}


def set_year(f, y, val):
    for v in f["history_vintages"]:
        if NEW(v) and y in v["eps_normalized"]:
            v["eps_normalized"][y] = val
    for p in f["prints"]:
        if NEW(p) and p.get("fy_actual") and str(p["fy_actual"]["fy"]) == y:
            p["fy_actual"]["eps_normalized"] = val


# 1. the company's adjusted EPS read as usable (2019 $5.40, 2020 $5.66, and every adjusted guide as the year's field)
f = copy.deepcopy(facts0)
for y, x in ADJ_EPS.items():
    set_year(f, y, x)
for g in f["guides"]:
    g.pop("unused", None)
V["the adjusted EPS (the EWC business out) as the years and the guides"] = (f, engine0, B)
# 2. the adjusted guides with the release's EWC estimate added back (a derived as-reported range), the years at GAAP as built
f = copy.deepcopy(facts0)
est = None
for g in f["guides"]:
    if "unused" in g:
        est = EWC_EST.get(g["published"], est)
        g.pop("unused")
        g["eps_lo"], g["eps_hi"] = round(g["eps_lo"] + est, 2), round(g["eps_hi"] + est, 2)
V["the adjusted guides plus the release's estimate of EWC's as-reported contribution (derived)"] = (f, engine0, B)
# 3. no EPS guide (the FY2018 operational ranges too): the last full year's EPS on every date
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if not NEW(g)]
V["no EPS guide (the last full year's EPS on every date)"] = (f, engine0, B)
# 4. the tax items kept in both bases read as one-offs (2017 $5.30 = $7.20 less EWC's $2.07 plus UP&O's $0.17; 2018 $6.04 = $7.31 less
#    UP&O's $1.27; the Q3 2018 revision back to $6.25-6.85)
f = copy.deepcopy(facts0)
set_year(f, "2017", 5.30)
set_year(f, "2018", 6.04)
for g in f["guides"]:
    if NEW(g) and g["fy"] == 2018 and g["eps_lo"] == 6.75:
        g["eps_lo"], g["eps_hi"] = 6.25, 6.85
V["the 2017-2018 tax items read as one-offs (2017 $5.30, 2018 $6.04; the Q3 2018 revision undone)"] = (f, engine0, B)
# 5. 2017 and 2018 at GAAP ($2.28, $4.63: the exit decision's costs and the tax reform read as recurring)
f = copy.deepcopy(facts0)
set_year(f, "2017", 2.28)
set_year(f, "2018", 4.63)
V["2017 and 2018 at GAAP ($2.28, $4.63)"] = (f, engine0, B)
# 6. the Q4 2019 print's EPS growth by the plain formula on its year-ago loss (-633.3%, BEAR) instead of on the loss's absolute value
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["quarter"] == "Q4 2019":
        p["eps_pct"] = round(round((p["eps_q"] / p["eps_q_prior"] - 1) * 100, 2), 1)
V["the Q4 2019 EPS growth by the plain formula on its year-ago loss"] = (f, engine0, variant_module(NOCHECK, ""))
# 7. the as-reported margin change at 0bp in the quarters with special items or EWC adjustments over $0.40 a share in either column
f = copy.deepcopy(facts0)
big = [p["quarter"] for p in f["prints"] if NEW(p) and any(abs(a) > 0.40 or abs(b) > 0.40 for _, a, b in p["special_items"])]
for p in f["prints"]:
    if p["quarter"] in big:
        p["margin_bp"] = 0.0
V[f"the margin change at 0bp in the quarters with large items ({', '.join(big)})"] = (f, engine0, variant_module(NOCHECK, ""))
# 8./9. every data signal at its BEAR or XBULL value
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
# 10. a five-year P/E window
V["a five-year P/E window"] = (facts0, engine0, variant_module(
    "    window = [d for d in days if d > minus_years(as_of, 10) and (not pe_start or d >= pe_start)]",
    "    window = [d for d in days if d > minus_years(as_of, 5) and (not pe_start or d >= pe_start)]"))
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
