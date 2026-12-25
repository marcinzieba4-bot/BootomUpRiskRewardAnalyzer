#!/usr/bin/env python3
"""How far each AIG 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/aig/sens_aig_2010.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_aig as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("AIG"), load_series("^GSPC")
dates = weekly_dates("2010-01-04", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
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


def classify_all(facts, engine, tag, mod=B):
    out = os.path.join(OUT, tag)
    shutil.rmtree(out, ignore_errors=True)
    res = {}
    for d in dates:
        with contextlib.redirect_stdout(io.StringIO()):
            mod.build(d, facts, raw, spx, engine, out)
        mp = os.path.join(out, d, "model.py")
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf):
                g = runpy.run_path(mp, run_name="__retro__")
        except ZeroDivisionError:            # a floor multiple of 0 (yearly lows under 1x): the engine cannot run
            res[d] = ("NOT BUILDABLE", "NOT BUILDABLE")
            continue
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
json.dump(base, open(os.path.join(OUT, "main_aig_2010.json"), "w"), indent=0)
V = {}


def edit(fn, vint=None):
    """A copy of the fact sheet with fn applied to every vintage of 2010-2013 (or to those `vint` accepts)."""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        if v["published"] >= "2010-01-01" and (vint is None or vint(v)):
            fn(v)
    return f


def put(v, y, e):
    """Set one fiscal year's EPS in a vintage that reports the year."""
    if y in v["eps_normalized"] or y in v["eps_excluded"]:
        v["eps_excluded"].pop(y, None)
        v["eps_normalized"] = dict(sorted({**v["eps_normalized"], y: e}.items()))


def drop(v, y):
    if v["eps_normalized"].pop(y, None) is not None:
        v["eps_excluded"][y] = "excluded for the sensitivity"


GAAP10 = {"AG61": 14.75, "AG70": 14.75, "AG75": 16.02, "AG85": 16.50}       # FY2010 and FY2011 from continuing operations, as reported
GAAP11 = {"AG70": 8.60, "AG75": 9.65, "AG85": 10.03}
src = lambda v: v["sources"][0]
V["FY2010 kept at GAAP (the AIA gain in it)"] = (edit(lambda v: put(v, "2010", GAAP10[src(v)]), lambda v: src(v) in GAAP10), engine0, B)
V["FY2011 kept at GAAP (the tax allowance release in it)"] = (edit(lambda v: put(v, "2011", GAAP11[src(v)]), lambda v: src(v) in GAAP11), engine0, B)


def both(v):
    if src(v) in GAAP10:
        put(v, "2010", GAAP10[src(v)])
    if src(v) in GAAP11:
        put(v, "2011", GAAP11[src(v)])


V["FY2010 and FY2011 kept at GAAP"] = (edit(both), engine0, B)
# the company's 'normalized' $2.62 of 2010, public with the Q1 2011 10-Q: a copy of the FY2010 vintage from that day, and in every later one
f = edit(lambda v: put(v, "2010", 2.62), lambda v: v["published"] > "2011-03-01")
c = copy.deepcopy(next(v for v in f["history_vintages"] if src(v) == "AG61"))
c["published"] = "2011-05-06"
put(c, "2010", 2.62)
f["history_vintages"].insert([src(v) for v in f["history_vintages"]].index("AG61") + 1, c)
V["FY2010 at the company's normalized $2.62 from 2011-05-06"] = (f, engine0, B)
OP11 = {"AG70": 1.02, "AG75": 1.02, "AG85": 1.16}


def oper(v):
    put(v, "2011", OP11[src(v)])
    if src(v) == "AG85":
        put(v, "2012", 3.93)


V["FY2011 and FY2012 at the company's after-tax operating figures"] = (edit(oper, lambda v: src(v) in OP11), engine0, B)
V["FY2007 excluded as distorted (FY06's EPS stands)"] = (edit(lambda v: drop(v, "2007")), engine0, B)


def net(v):              # EPS on net income before cumulative effects, discontinued operations in: the 10-Ks' and recasts' own rows
    for y, e in {"2005": 79.86, "2006": 106.92, "2007": 38.97 if src(v) in ("AG75", "AG85") else 47.73}.items():
        if v["eps_published"].get(y, "") >= "2010-01-01":
            put(v, y, e)
    if src(v) == "AG85":
        put(v, "2012", 2.04)


V["EPS with discontinued operations in"] = (edit(net), engine0, B)
f = copy.deepcopy(facts0)
f["history_vintages"] = [v for v in f["history_vintages"] if src(v) not in ("AG52", "AG57", "AG75")]
V["the three recasts not vintages"] = (f, engine0, B)
FWD = '    fwd = [latest["ytd_sales_pct"] if ytd else latest["sales_pct"]] * 2\n'
V["BASE's revenue growth capped at +100%"] = (facts0, engine0, variant_module((FWD, FWD + '    fwd = [min(x, 100.0) for x in fwd]\n')))
V["BASE on premium growth"] = (facts0, engine0, variant_module((FWD, '    fwd = [latest["npe_pct"]] * 2\n')))
W = '    window = [d for d in days if d > minus_years(as_of, 10) and'
V["a five-year P/E window"] = (facts0, engine0, variant_module((W, W.replace("10)", "5)"))))


def flat(v):
    v["diluted_shares_m"] = {y: 130.0 for y in v["diluted_shares_m"]}
    v["shares_published"] = {y: v["published"] for y in v["shares_published"]}


V["a flat share history"] = (edit(flat), engine0, B)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["quarter"] in ("Q1 2011", "Q2 2011"):
        p["raw"]["bvps"], p["raw"]["bvps_prior"] = {"Q1 2011": (47.66, 45.18), "Q2 2011": (49.18, 45.25)}[p["quarter"]]
        p["bvps_pct"] = B.derived(p["raw"])["bvps_pct"]
V["book value pro forma for the recapitalization in Q1 and Q2 2011"] = (f, engine0, B)
NEG = "REV_YOY           = [REVENUE_HIST[y] / REVENUE_HIST[y - 1] - 1 for y in _RY[1:] if y - 1 in REVENUE_HIST]"
assert engine0.count(NEG) == 1
V["no revenue growth rate over a negative year"] = (facts0, engine0.replace(NEG, NEG[:-1] + " and REVENUE_HIST[y - 1] > 0]"), B)
for lab, vals in (("BEAR", ("-1.0", "1490.0", "-10.0", "3.0", "-1240.0")), ("XBULL", ("24.0", "-1560.0", "24.0", "21.0", "520.0"))):
    e = engine0
    for key, val in zip(("npe_pct", "cr_bp", "nii_pct", "bvps_pct", "pretax_margin_bp"), vals):
        assert e.count(f'_val("{key}")') == 1, key
        e = e.replace(f'_val("{key}")', val)
    V[f"every data signal at its {lab} value"] = (facts0, e, B)
import multiprocessing  # noqa: E402


def job(i):
    name, (f, e, m) = list(V.items())[i]
    c, t, mv, span = diff(base, classify_all(f, e, f"v{i}", m))
    return f"{name}: {c} classes, {t} tiers {mv} {span or ''}"


with multiprocessing.get_context("fork").Pool(4) as pool:
    for line in pool.imap(job, range(len(V))):
        print(line, flush=True)
