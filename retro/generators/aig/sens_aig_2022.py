#!/usr/bin/env python3
"""How far each AIG 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/aig/sens_aig_2022.py <scratch-out>
"""
import contextlib, copy, io, json, multiprocessing, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_aig as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("AIG"), load_series("^GSPC")
dates = weekly_dates("2022-01-03", "2026-12-18", sorted(raw), facts0["prints"])
assert len(dates) == 259
tax = T.load_taxonomy()


def variant_module(*pairs):
    """A copy of build_aig with lines of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in pairs:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_aig_variant")
    m.__file__ = B.__file__
    exec(compile(src, B.__file__, "exec"), m.__dict__)
    return m


def classify(facts, engine, tag, mod=B):
    out = os.path.join(OUT, tag)
    shutil.rmtree(out, ignore_errors=True)
    res = {}
    for d in dates:
        with contextlib.redirect_stdout(io.StringIO()):
            mod.build(d, facts, raw, spx, engine, out)
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf):
                g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        except ZeroDivisionError:            # a floor multiple of 0 (yearly lows under 1x): the engine cannot run
            res[d] = ("NOT BUILDABLE", "NOT BUILDABLE")
            continue
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    shutil.rmtree(out, ignore_errors=True)
    return res


def edit(fn, vint=None):
    """A copy of the fact sheet with fn applied to every vintage of 2021 on (the FY2020 10-K is in force to 2022-02-11)."""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        if v["published"] >= "2021-01-01" and (vint is None or vint(v)):
            fn(v)
    return f


def put(y, e):
    def fn(v):
        if y in v["eps_normalized"] or y in v["eps_excluded"]:
            v["eps_excluded"].pop(y, None)
            v["eps_normalized"] = dict(sorted({**v["eps_normalized"], y: e}.items()))
    return fn


def drop(y):
    def fn(v):
        if v["eps_normalized"].pop(y, None) is not None:
            v["eps_excluded"][y] = "excluded for the sensitivity"
    return fn


def seq(*fns):
    return lambda v: [fn(v) for fn in fns]


RC, K24 = "2024-06-25", "2025-02-14"          # the recast 8-K's vintage, then the FY2024 10-K's
old_ = lambda v: v["published"] < RC            # vintages with Corebridge in every year
new_ = lambda v: v["published"] >= RC

V = {}
V["FY2022 excluded for the Fortitude derivative gain (to 2025-02-13)"] = (edit(drop("2022"), lambda v: v["published"] < K24), engine0, B)
V["FY2022 at a derived $5.51 (then $5.44) without that gain"] = (edit(lambda v: put("2022", 5.51 if v["fy_label"] == "FY22" else 5.44)(v), lambda v: v["published"] < K24), engine0, B)
f = edit(put("2021", 2.38), new_)                    # the pro forma statements of the 8-K of 2024-06-13
for v in f["history_vintages"]:
    if v["published"] == RC:
        put("2022", 3.51)(v)
V["FY2021 (and FY2022 to 2025-02-13) at the pro forma figures without Corebridge"] = (f, engine0, B)
f = edit(drop("2021"), new_)
for v in f["history_vintages"]:
    if v["published"] == RC:
        drop("2022")(v)
V["FY2021 (and FY2022 to 2025-02-13) excluded once Corebridge is out"] = (f, engine0, B)
OLD = {"EPS_YOY           = [EPS_NORM[y] / EPS_NORM[y - 1] - 1 for y in _FY[1:] if y - 1 in EPS_NORM]": ("if y - 1 in EPS_NORM]", "if y - 1 in EPS_NORM and not y - 1 < _BR <= y]"),
       "REV_YOY           = [REVENUE_HIST[y] / REVENUE_HIST[y - 1] - 1 for y in _RY[1:] if y - 1 in REVENUE_HIST]": ("in REVENUE_HIST]", "in REVENUE_HIST and not y - 1 < _BR <= y]"),
       "for y in _FY[1:] if y - 2 in EPS_NORM]": ("EPS_NORM]", "EPS_NORM and not y - 2 < _BR <= y]")}
e = engine0
for a_, (x_, y_) in OLD.items():
    assert e.count(a_) == 1, a_
    e = e.replace(a_, a_.replace(x_, y_))
e = e.replace("import math\n", f'import math\n_BR = 0 if AS_OF < "{RC}" else 2023 if AS_OF < "{K24}" else 2022\n', 1)
V["no yearly change measured across the Corebridge break"] = (facts0, e, B)
f = copy.deepcopy(facts0)
f["history_vintages"] = [v for v in f["history_vintages"] if v["published"] != RC]
V["the recast 8-K of 2024-06-24 not a vintage"] = (f, engine0, B)
f = copy.deepcopy(facts0)                            # Q1 2024 against Q1 2023 as that 8-K recasts both, from its day
p = next(p for p in f["prints"] if p["quarter"] == "Q1 2024")
p2 = copy.deepcopy(p)
p2["raw"].update(revenue_m=6763.0, revenue_prior_m=6709.0, npe_m=5871.0, npe_prior_m=6376.0, nii_m=979.0, nii_prior_m=844.0, pretax_m=1058.0, pretax_prior_m=402.0)
p2.update(B.derived(p2["raw"]))
f["prints"].insert(f["prints"].index(p) + 1, {**p2, "published": RC, "release_time": "after the close: the next trading day"})
V["Q1 2024 as that 8-K recasts it"] = (f, engine0, B)
f = edit(seq(put("2022", 12.94), put("2023", 4.98)), new_)       # net income per share, Corebridge in
for v in f["history_vintages"]:
    if v["published"] >= K24:
        drop("2024")(v)                              # $(2.17), a loss
V["EPS with discontinued operations in (2024 then a loss)"] = (f, engine0, B)
A16 = {"2016": 0.36, "2017": 2.34, "2018": 1.17, "2019": 4.59, "2020": 2.52, "2021": 5.12}
OPS = {"2012": 3.93, "2013": 4.56, "2014": 4.58, "2015": 2.19}


def adj(v, more=()):
    late = {"FY20": {}, "FY21": {}, "FY22": {"2022": 4.55}, "FY23": {"2022": 5.12, "2023": 6.79 if v["published"] < RC else 4.39},
            "FY24": {"2022": 2.69, "2023": 4.42, "2024": 4.95}, "FY25": {"2022": 2.69, "2023": 4.42, "2024": 4.95, "2025": 7.09}}[v["fy_label"]]
    for y, e_ in {**dict(more), **A16, **late}.items():
        if y in v["eps_normalized"] or y in v["eps_excluded"]:
            put(y, e_)(v)


V["FY2016 on at the company's adjusted after-tax figures"] = (edit(adj), engine0, B)
V["every year at the company's adjusted after-tax figures"] = (edit(lambda v: adj(v, OPS)), engine0, B)
V["FY2021 to FY2025 at the company's figures, the rest as built"] = (edit(lambda v: [v["eps_normalized"].update({y: x}) for y, x in {
    "2021": 5.12, "2022": {"FY22": 4.55, "FY23": 5.12}.get(v["fy_label"], 2.69), "2023": 4.42 if v["published"] >= K24 else 4.39 if v["published"] >= RC else 6.79, "2024": 4.95, "2025": 7.09}.items()
    if y in v["eps_normalized"]]), engine0, B)
V["FY2015 excluded as distorted by the reserve charge"] = (edit(drop("2015")), engine0, B)
V["FY2012 excluded as distorted by the ILFC loss"] = (edit(drop("2012")), engine0, B)
V["FY2016 at the company's after-tax operating $0.36"] = (edit(put("2016", 0.36)), engine0, B)
V["FY2017 at a derived $0.64 without the Tax Act charge"] = (edit(put("2017", 0.64)), engine0, B)
V["FY2018 kept at GAAP $0.04"] = (edit(put("2018", 0.04)), engine0, B)
V["FY2020 at a derived $1.08 without the losses on businesses sold"] = (edit(put("2020", 1.08)), engine0, B)
f = copy.deepcopy(facts0)              # the weeks between a release and its 10-Q or 10-K: everything from the release's day
for p in f["prints"]:
    if p["published"] >= "2022-01-01" and p["release"] < p["published"]:
        for v in f["history_vintages"]:
            if v["published"] == p["published"]:
                v["published"] = p["release"]
                for key in ("eps_published", "shares_published"):
                    v[key] = {y: min(x, p["release"]) for y, x in v[key].items()}
                for s in v["sources"]:
                    f["sources"][s]["published"] = p["release"]
        for s in p["extra_sources"]:
            f["sources"][s]["published"] = p["release"]
        p["published"], p["release_time"] = p["release"], "after the close: the next trading day"
V["every quarter counted from its release"] = (f, engine0, B)
FWD = '    fwd = [latest["ytd_sales_pct"] if ytd else latest["sales_pct"]] * 2\n'
V["BASE on premium growth"] = (facts0, engine0, variant_module((FWD, '    fwd = [latest["npe_pct"]] * 2\n')))
W = '    window = [d for d in days if d > minus_years(as_of, 10) and'
V["a five-year P/E window"] = (facts0, engine0, variant_module((W, W.replace("10)", "5)"))))


def flat(v):
    v["diluted_shares_m"] = {y: 900.0 for y in v["diluted_shares_m"]}
    v["shares_published"] = {y: v["published"] for y in v["shares_published"]}


V["a flat share history"] = (edit(flat), engine0, B)


f = copy.deepcopy(facts0)              # net investment income without the income on the assets held for Fortitude Re (the statements' own line)
NII = {"Q1 2022": (2946, 3171), "Q2 2022": (2416, 3168), "Q3 2022": (2513, 3220), "Q1 2023": (3087, 2946), "Q2 2023": (3280, 2416), "Q3 2023": (3292, 2513), "Q1 2024": (3535, 3087),
       "Q2 2024": (957, 812), "Q3 2024": (922, 827), "Q1 2025": (1065, 940), "Q2 2025": (1427, 957), "Q3 2025": (743, 922), "Q1 2026": (689, 1065), "Q2 2026": (1091, 1427), "Q3 2026": (1084, 743)}
for p in f["prints"]:
    if p["quarter"] in NII:
        p["raw"]["nii_m"], p["raw"]["nii_prior_m"] = NII[p["quarter"]]
        p["nii_pct"] = B.derived(p["raw"])["nii_pct"]
V["net investment income without the assets held for Fortitude Re (first three quarters)"] = (f, engine0, B)
for lab, vals in (("BEAR", ("-1.0", "1490.0", "-10.0", "3.0", "-1240.0")), ("XBULL", ("24.0", "-1560.0", "24.0", "21.0", "520.0"))):
    e = engine0
    for key, val in zip(("npe_pct", "cr_bp", "nii_pct", "bvps_pct", "pretax_margin_bp"), vals):
        assert e.count(f'_val("{key}")') == 1, key
        e = e.replace(f'_val("{key}")', val)
    V[f"every data signal at its {lab} value"] = (facts0, e, B)


def job(i):
    if i < 0:
        return classify(facts0, engine0, "main")
    f, e, m = list(V.values())[i]
    return classify(f, e, f"v{i}", m)


if __name__ == "__main__":
    with multiprocessing.get_context("fork").Pool(4) as pool:
        base, *rest = pool.map(job, range(-1, len(V)), chunksize=1)
    cnt = lambda k: {s: sum(base[d][k] == s for d in dates) for s in sorted({base[d][k] for d in dates})}
    print("main:", cnt(0), cnt(1))
    for name, res in zip(V, rest):
        ch = [d for d in dates if base[d][0] != res[d][0]]
        mv = {}
        for d in ch:
            k = f"{base[d][0]}->{res[d][0]}"
            mv[k] = mv.get(k, 0) + 1
        print(f"{name}: {len(ch)} classes, {sum(base[d][1] != res[d][1] for d in dates)} tiers {mv} {(ch[0], ch[-1]) if ch else ''}", flush=True)
