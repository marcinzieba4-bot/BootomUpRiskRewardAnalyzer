#!/usr/bin/env python3
"""How far each NOT 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/not/sens_not_2018.py <scratch-out> [k/n]     # k/n: every n-th variant from the k-th (run the shares side by side)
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
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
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
CORE = {**SENS["adjusted_basic_eps"], **SENS["core_basic_eps_2010_2013"], **SENS["core_basic_eps_2014_2017"], **SENS["core_basic_eps_2018_2021"]}
assert {str(y) for y in range(2008, 2021)} <= set(CORE)


def vintages(fn):
    """The facts with fn(vintage) applied to each vintage."""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        fn(v)
    return f


late = lambda v: v["published"] > "2020-01-01"               # the FY2019 and FY2020 vintages, without Alcon from 2015
# 1. the company's adjusted, later core, basic EPS in every year (2018 without Alcon from the release that restates it; 2015-2017 as first printed)
core = with_eps(CORE)
for v in core["history_vintages"]:
    if late(v):
        v["eps_normalized"]["2018"] = SENS["core_basic_eps_restated_2018_2021"]["2018"]
V["the company's core basic EPS in every year"] = (core, engine0, B)
# 2. 2018 without the $5.7 billion net gain on the GSK joint venture, over that year's 2,344 million diluted shares: our arithmetic, no published figure
V["2018 without the net gain on the GSK joint venture ($2.95, then $3.03)"] = (
    vintages(lambda v: v["eps_normalized"].update({"2018": round(v["eps_normalized"]["2018"] - 5700 / 2344, 2)}) if "2018" in v["eps_normalized"] else None), engine0, B)


def drop18(v):
    """2018 left out as a distorted year, its own days with it. In the FY2019 and FY2020 vintages the rule would also take every year before it,
    which leaves one or two years and no growth to measure (this engine has no encoding for that), so there the year leaves alone."""
    if "2018" in v["eps_normalized"]:
        v["eps_excluded"] = {"2018": "a distorted year"}
        v["eps_normalized"].pop("2018")


V["2018 left out as a distorted year"] = (vintages(drop18), engine0, B)
# 3. the Group's total EPS in every year, the gains of 2015 and 2019 in
V["the Group's total EPS in every year (2015 $7.29 and 2019 $5.06, the gains in)"] = (vintages(lambda v: v.update(eps_normalized=dict(v["eps_statutory"]))), engine0, B)


def from15(v):
    if late(v):
        for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
            v[k] = {y: x for y, x in v[k].items() if int(y) >= 2015}
        v["pe_window_start"] = "2015-01-01"


V["history and window from 2015, one set of businesses from the FY2019 20-F"] = (vintages(from15), engine0, B)
# 4. a five-year P/E window
WIN = "    window = [d for d in days if d > minus_years(as_of, 10)"
FIVE = variant_module(WIN, WIN.replace("10)", "5)"))
V["a five-year P/E window"] = (facts0, engine0, FIVE)
# 5. Yahoo's factor for the Alcon spin-off kept: the days before it scaled down
UNDO = "px = {d: (tuple(v * yahoo[x[\"effective\"]] for v in hlc) if d < x[\"effective\"] else hlc) for d, hlc in px.items()}"
V["Yahoo's spin-off factor kept, earlier prices without Alcon's value"] = (facts0, engine0, variant_module(UNDO, "pass"))
# 6. 'broadly in line with' (the outlook for 2017) read as words
GR = 'gr = next((g for g in reversed(guides) if "rev_lc_pct" in g), None)     # the sales guide in numbers'
V["'broadly in line with' read as words, not 0%"] = (facts0, engine0, variant_module(GR, "gr = None"))
# 7. every outlook's words read as figures
WORDS = (("low to mid", 3.0), ("mid to high", 6.5), ("mid-single", 5.0), ("mid single", 5.0), ("high-single", 8.0), ("in line with", 0.0))
LC = 'fwd = [latest["lc_pct"]] * 2'
V["every outlook's words read as figures"] = (facts0, engine0, variant_module(LC, f'fwd = [next(x for w, x in {WORDS!r} if w in said["words"])] * 2'))
# 8. BASE on the quarter's growth as reported in dollars
V["BASE on reported growth in dollars"] = (facts0, engine0, variant_module(LC, 'fwd = [latest["sales_pct"]] * 2'))
# 9. the pre-tax margin signal without the $5,790M pre-tax gain on the GSK joint venture (Q2 2018, and the year-ago column of Q2 2019)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    k = {"Q2 2018": "pretax_m", "Q2 2019": "pretax_prior_m"}.get(p["quarter"])
    if k:
        r_ = p["raw"]
        r_[k] -= 5790
        m1, m0 = r_["pretax_m"] / r_["rev_m"] * 100, r_["pretax_prior_m"] / r_["rev_prior_m"] * 100
        p.update(pretax_margin=round(m1, 2), pretax_margin_bp=round((m1 - m0) * 100, 1))
V["the pre-tax margin of Q2 2018 and Q2 2019 without the joint-venture gain"] = (f, engine0, B)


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
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
