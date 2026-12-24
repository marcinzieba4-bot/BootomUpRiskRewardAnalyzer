#!/usr/bin/env python3
"""How far each NOT 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/not/sens_not_2022.py <scratch-out> [k/n]     # k/n: every n-th variant from the k-th (run the shares side by side)
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
K, N = (int(x) for x in (sys.argv[2] if len(sys.argv) > 2 else "0/1").split("/"))
OUT = os.path.join(OUT, f"share{K}")
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_not as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series(B.SYMBOL), load_series("^GSPC")
dates = weekly_dates("2022-01-03", "2026-12-18", sorted(raw), facts0["prints"])
assert len(dates) == 259
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_not with one passage of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_not_variant")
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
json.dump(base, open(os.path.join(OUT, "main_not.json"), "w"), indent=0)
V = {}


def with_eps(vals):
    """The facts with some years' EPS replaced in every vintage and Q4 print that reports them: {year: value}."""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        v["eps_normalized"].update({y: e for y, e in vals.items() if y in v["eps_normalized"]})
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and str(a["fy"]) in vals:
            a["eps_normalized"] = vals[str(a["fy"])]
    return f


SENS = facts0["sensitivity"]
CORE = {**SENS["core_basic_eps_2010_2013"], **SENS["core_basic_eps_2014_2017"], **SENS["core_basic_eps_2018_2021"], **SENS["core_basic_eps_2022_2026"]}
assert {str(y) for y in range(2011, 2026)} <= set(CORE)


def vintages(fn):
    """The facts with fn(vintage) applied to each vintage."""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        fn(v)
    return f


late = lambda v: v["published"] > "2022-01-01"               # the FY2021-FY2025 vintages, 2021 excluded
apart = lambda v: v["published"] > "2024-01-01"              # the FY2023-FY2025 vintages, without Sandoz from 2021


def kept21(e_before, e_after=None):
    """2021 back in the history at a figure (before and after the FY2023 20-F)."""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        if late(v):
            v.pop("eps_excluded")
            v["eps_normalized"] = dict(sorted({**v["eps_normalized"], "2021": (e_after or e_before) if apart(v) else e_before}.items()))
    for p in f["prints"]:
        if p["quarter"] == "Q4 2021":
            p["fy_actual"].update(eps_normalized=e_before)
            p["fy_actual"].pop("excluded_note")
    return f


# 1. 2021, the excluded year
V["2021 kept as reported ($10.63, then $10.14)"] = (kept21(10.63, 10.14), engine0, B)
V["2021 at the reported figure less the gain ($4.19, then $3.70; our arithmetic)"] = (kept21(round(10.63 - 14556 / 2260, 2), round(10.14 - 14556 / 2260, 2)), engine0, B)
f = kept21(3.86)
for v in f["history_vintages"]:                              # printed from 2023-02-01 on: the vintage before it keeps the exclusion
    if late(v) and v["published"] < "2023-01-01":
        v["eps_excluded"] = {"2021": "a distorted year"}
        v["eps_normalized"].pop("2021")
for p in f["prints"]:
    if p["quarter"] == "Q4 2021":
        p["fy_actual"].update(eps_normalized=None, excluded_note="a distorted year")
V["2021 at the company's basic $3.86 without Roche from the FY2022 20-F on"] = (f, engine0, B)
# 2. the company's core basic EPS in every year (2022 without Sandoz from the FY2023 20-F; 2021 as first printed)
core = kept21(CORE["2021"])
for v in core["history_vintages"]:
    v["eps_normalized"].update({y: e for y, e in CORE.items() if y in v["eps_normalized"]})
    if v["published"] > "2020-01-01" and "2018" in v["eps_normalized"]:
        v["eps_normalized"]["2018"] = SENS["core_basic_eps_restated_2018_2021"]["2018"]
    if apart(v) and "2022" in v["eps_normalized"]:
        v["eps_normalized"]["2022"] = SENS["core_basic_eps_restated_2022_2026"]["2022"]
for p in core["prints"]:
    a = p.get("fy_actual")
    if a and str(a["fy"]) in CORE:
        a["eps_normalized"] = CORE[str(a["fy"])]
V["the company's core basic EPS in every year"] = (core, engine0, B)
# 3. the Group's total EPS in every year, the gains of 2015, 2019, 2021 and 2023 in
f = vintages(lambda v: (v.update(eps_normalized=dict(v["eps_statutory"])), v.pop("eps_excluded", None)))
for p in f["prints"]:
    a = p.get("fy_actual")
    if a and a["eps_normalized"] is None:
        a["eps_normalized"] = 10.63
        a.pop("excluded_note")
V["the Group's total EPS in every year, the gains of 2015, 2019, 2021 and 2023 in"] = (f, engine0, B)
# 4. 2018 and its joint-venture gain
V["2018 without the net gain on the GSK joint venture ($3.03; our arithmetic)"] = (
    vintages(lambda v: v["eps_normalized"].update({"2018": round(v["eps_normalized"]["2018"] - 5700 / 2344, 2)}) if "2018" in v["eps_normalized"] else None), engine0, B)


def drop18(v):
    if "2018" in v["eps_normalized"]:
        v["eps_excluded"] = {**v.get("eps_excluded", {}), "2018": "a distorted year"}
        v["eps_normalized"].pop("2018")


V["2018 left out as a distorted year"] = (vintages(drop18), engine0, B)


def from21(v):
    """History and window from 2022, one set of businesses (2021 is excluded) from the FY2023 20-F."""
    if apart(v):
        for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
            v[k] = {y: x for y, x in v[k].items() if int(y) >= 2022}
        v["pe_window_start"] = "2022-01-01"
        v.pop("eps_excluded")


V["history and window from 2022, without Sandoz throughout, from the FY2023 20-F"] = (vintages(from21), engine0, B)
# 5. a five-year P/E window
WIN = "    window = [d for d in days if d > minus_years(as_of, 10)"
FIVE = variant_module(WIN, WIN.replace("10)", "5)"))
V["a five-year P/E window"] = (facts0, engine0, FIVE)
# 6. every outlook's words read as figures
WORDS = (("low to mid", 3.0), ("low-to-mid", 3.0), ("mid- to high", 6.5), ("high single to low double", 9.5), ("low double", 11.0), ("mid-single", 5.0), ("mid single", 5.0),
         ("high single", 8.0), ("low single", 2.0))
LC = 'fwd = [latest["lc_pct"]] * 2'
V["every outlook's words read as figures"] = (facts0, engine0, variant_module(LC, f'fwd = [next(x for w, x in {WORDS!r} if w in said["words"])] * 2'))
# 7. BASE on the quarter's growth as reported in dollars
V["BASE on reported growth in dollars"] = (facts0, engine0, variant_module(LC, 'fwd = [latest["sales_pct"]] * 2'))
# 8. the pre-tax margin signal without the Roche gain (Q4 2021, and the year-ago column of Q4 2022) and the $1.9 billion charge of Q3 2026
f = copy.deepcopy(facts0)
for p in f["prints"]:
    k = {"Q4 2021": ("pretax_m", -14556), "Q4 2022": ("pretax_prior_m", -14556), "Q3 2026": ("pretax_m", 1900)}.get(p["quarter"])
    if k:
        r_ = p["raw"]
        r_[k[0]] += k[1]
        m1, m0 = r_["pretax_m"] / r_["rev_m"] * 100, r_["pretax_prior_m"] / r_["rev_prior_m"] * 100
        p.update(pretax_margin=round(m1, 2), pretax_margin_bp=round((m1 - m0) * 100, 1))
V["the pre-tax margin without the Roche gain (Q4 2021, Q4 2022) and the charge of Q3 2026"] = (f, engine0, B)
# 9. the prices before 2023-10-04 without Sandoz's value (its first close over the last close of the Novartis ADS with it)
UNDO = "    lost = {d for d in yahoo if"
V["earlier prices without Sandoz's value (5.3%)"] = (facts0, engine0, variant_module(
    UNDO, '    if as_of >= "2023-10-04":\n        px = {d: (tuple(v * (1 - 5.304 / 99.46) for v in hlc) if d < "2023-10-04" else hlc) for d, hlc in px.items()}\n' + UNDO))


def signals(eng, vals):
    """Every data signal at a value."""
    i0, i1 = eng.index("SIGNALS = ["), eng.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = eng[i0:i1]
    keys = ('_f(LATEST["us_pct"])', '_f(LATEST["intl_pct"])', 'float(LATEST["sales_pct"])', 'float(LATEST["gross_margin_bp"])',
            'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["pretax_margin_bp"])')
    for key, val in zip(keys, vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    return eng[:i0] + blk + eng[i1:]


BEAR, XBULL = ("7.0", "7.0", "8.0", "-410.0", "-550.0"), ("19.0", "22.0", "19.0", "140.0", "230.0")
V["every data signal at its BEAR value"] = (facts0, signals(engine0, BEAR), B)
V["every data signal at its XBULL value"] = (facts0, signals(engine0, XBULL), B)
V["a five-year window and every data signal at BEAR together"] = (facts0, signals(engine0, BEAR), FIVE)
V["core EPS and every data signal at XBULL together"] = (core, signals(engine0, XBULL), B)
for i, (name, (f, e, m)) in enumerate(V.items()):
    if i % N != K:
        continue
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    years = {}
    for d in dates:
        if base[d][0] != r[d][0]:
            years.setdefault(d[:4], {}).setdefault(f"{base[d][0]}->{r[d][0]}", []).append(d)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''} by year { {y: {k: len(v) for k, v in m_.items()} for y, m_ in years.items()} }", flush=True)
