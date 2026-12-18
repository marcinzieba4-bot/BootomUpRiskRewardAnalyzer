#!/usr/bin/env python3
"""How far each EXC 2018-2021 judgement call moves the classes: rebuild the 209 dates of 2018-2021 with one encoding changed (in memory,
into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/exc/sens_exc_1821.py <scratch-out>

The alternative figures are the filings' own (each printed beside a value gen_exc.py, gen_exc_1013.py or gen_exc_1417.py reads): the
adjusted (non-GAAP) operating EPS of 2006-2008 (the Q4 2006-2008 releases: 3.22, 4.31, 4.20), of 2009-2012 (the Q4 2009-2012 releases'
twelve-month reconciliations: 4.12, 4.06, 4.16, 2.85), of 2013-2016 (the Q4 2013-2016 releases': 2.50, 2.39, 2.49, 2.68) and of
2017-2020 (the Q4 2017-2020 releases' reconciliations by business unit: 2.60, 3.12, 3.22, 3.22); FY2017 without its listed one-offs is
gen_exc_1821.py's $2.67 (a derived figure, no filing prints it).
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_exc as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("EXC"), load_series("^GSPC")
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209, len(dates)
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_exc with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_exc_variant")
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
json.dump(base, open(os.path.join(OUT, "main_exc_1821.json"), "w"), indent=0)
by_year = {}
for d in dates:
    by_year.setdefault(d[:4], {}).setdefault(base[d][0], 0)
    by_year[d[:4]][base[d][0]] += 1
print("by year:", by_year)
V = {}
WIN_LINE = ('    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"] and fiscal_year(d) not in gaps]\n')


def variant_lines(pairs):
    """A copy of build_exc with several lines of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in pairs:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_exc_variant")
    m.__file__ = B.__file__
    exec(compile(src, B.__file__, "exec"), m.__dict__)
    return m


def drop_exclusion(f):
    for v in f["history_vintages"]:
        v.pop("eps_excluded", None)
    for p in f["prints"]:
        p.get("fy_actual", {}).pop("excluded", None)




def set_year(f, y, val):
    for v in f["history_vintages"]:
        if y in v["eps_normalized"] and v["published"] >= "2018-02-09":
            v["eps_normalized"][y] = v["eps_gaap"][y] = val
    for p in f["prints"]:
        if p.get("fy_actual", {}).get("fy") == int(y):
            p["fy_actual"]["eps_normalized"] = p["fy_actual"]["eps_gaap"] = val


def exclude_year(f, y, why="PLANTED for the sensitivity: excluded"):
    for v in f["history_vintages"]:
        if y in v["eps_normalized"] and v["published"] >= "2018-02-09":
            v.setdefault("eps_excluded", {})[y] = why
    for p in f["prints"]:
        if p.get("fy_actual", {}).get("fy") == int(y):
            p["fy_actual"]["excluded"] = why


# 1. FY2017 without its listed one-offs (the Tax Act's remeasurement among them): a derived $2.67
f = copy.deepcopy(facts0)
set_year(f, "2017", 2.67)
V["FY2017 at a derived $2.67 (without its listed one-offs)"] = (f, engine0, B)
# 2. FY2017 excluded as distorted (the mirror test applied to the tax benefit alone, $1.37 against $2.60)
f = copy.deepcopy(facts0)
exclude_year(f, "2017")
V["FY2017 excluded"] = (f, engine0, B)
# 3. FY2020 excluded as distorted (the closest call of the batch: $2.01 against $3.60 without its listed one-offs)
f = copy.deepcopy(facts0)
exclude_year(f, "2020")
V["FY2020 excluded"] = (f, engine0, B)
# 4. FY2016 kept at GAAP (the 2014-2017 deciding call)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v.pop("eps_excluded", None)
for p in f["prints"]:
    p.get("fy_actual", {}).pop("excluded", None)
V["FY2016 kept at GAAP"] = (f, engine0, B)
# 5. the company's adjusted (non-GAAP) operating EPS throughout: the history (2006-2020) and every adjusted range as the field
ADJ = {"2006": 3.22, "2007": 4.31, "2008": 4.20, "2009": 4.12, "2010": 4.06, "2011": 4.16, "2012": 2.85, "2013": 2.50, "2014": 2.39,
       "2015": 2.49, "2016": 2.68, "2017": 2.60, "2018": 3.12, "2019": 3.22, "2020": 3.22}
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v.pop("eps_excluded", None)
    v["eps_normalized"] = {y: ADJ.get(y, x) for y, x in v["eps_normalized"].items()}
for p in f["prints"]:
    if "fy_actual" in p:
        p["fy_actual"].pop("excluded", None)
        p["fy_actual"]["eps_normalized"] = ADJ[str(p["fy"])]
f["eps_guides"] = ([dict(g, eps_guide=g["adjusted_shown"]) for g in f["eps_guides"] if "adjusted_shown" in g]
                   + [g for g in f["eps_guides"] if g["basis"] == "adjusted"])
for g in f["eps_guides"]:
    g["basis"] = "GAAP"
    g.pop("adjusted_shown", None)
f["eps_guides"].sort(key=lambda g: (g["published"], int(g["source"][2:])))
V["adjusted (non-GAAP) operating EPS throughout (history 2006-2020 and guides)"] = (f, engine0, B)
# 6. the 2018-2021 adjusted ranges as the field on the GAAP history (a mixed basis)
f = copy.deepcopy(facts0)
for g in f["eps_guides"]:
    if g["basis"] == "adjusted" and g["published"] >= "2018-01-01":
        g["basis"] = "GAAP"
V["the 2018-2021 adjusted ranges as the field on the GAAP history"] = (f, engine0, B)
# 7. the deliveries signal on PECO alone where ComEd's are not reported (Q4 2018-Q3 2019) instead of n/r
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["raw"]["comed_gwh"] is None:
        p["raw"]["comed_gwh"] = p["raw"]["comed_prior_gwh"] = 0.0
        p["dlv_pct"] = B.g1(p["raw"]["peco_prior_gwh"], p["raw"]["peco_gwh"])
V["deliveries on PECO alone where ComEd's are n/r (Q4 2018-Q3 2019)"] = (f, engine0, B)
# 8. a five-year P/E window
mod8 = variant_lines([(WIN_LINE, WIN_LINE.replace("minus_years(as_of, 10)", "minus_years(as_of, 5)"))])
V["a five-year P/E window"] = (facts0, engine0, mod8)
# 9./10. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-3.0", "-5.0", "-15.0", "-1380.0", "-116.0")), ("XBULL", ("16.0", "5.0", "9.0", "890.0", "105.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["nuc_pct"])', '_f(LATEST["dlv_pct"])', '_f(LATEST["sales_pct"])', '_f(LATEST["opm_bp"])',
                         '_f(LATEST["eps_pct"])'), vals):
        assert key in blk
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
