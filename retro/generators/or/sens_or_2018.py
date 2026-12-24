#!/usr/bin/env python3
"""How far each OR 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    PART=k/n python3 retro/generators/or/sens_or_2018.py <scratch-out>      # every nth variant; the parts can run side by side
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_or as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("OR.PA"), load_series("^GSPC")
_chart = T.chart("OR.PA")                    # read once: no variant changes a price
T.chart = lambda *a, **k: _chart
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(*pairs):
    """A copy of build_or with passages of its source replaced (the module on disk is untouched): variant_module(old, new, ...)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in zip(pairs[::2], pairs[1::2]):
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_or_variant")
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


base = classify_all(facts0, engine0, "main" + os.environ.get("PART", "0/1")[0])
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers)
json.dump(base, open(os.path.join(OUT, "main_or.json"), "w"), indent=0)
V = {}


def years(f, fn):
    """change every vintage's and every results print's EPS history with fn(year, value)"""
    for v in f["history_vintages"]:
        v["eps_normalized"] = {y: fn(y, x) for y, x in v["eps_normalized"].items()}
    for p in f["prints"]:
        if "fy_actual" in p:
            p["fy_actual"]["eps_normalized"] = fn(str(p["fy_actual"]["fy"]), p["fy_actual"]["eps_normalized"])
    return f


REP = {k: x for v in facts0["history_vintages"] for k, x in v["eps_reported"].items()}
V["EPS as reported from 2004 (capital gains, impairment, restructuring in)"] = (years(copy.deepcopy(facts0), lambda y, x: REP.get(y, x)), engine0, B)
f = copy.deepcopy(facts0)                    # The Body Shop left in 2015 and 2016, as those years' own releases printed them
FIRST_EPS, FIRST_REV = {"2015": 6.18, "2016": 6.46}, {"2015": 25.2574, "2016": 25.8371}
for v in f["history_vintages"]:
    if v["published"] >= "2017-07-27":
        for y in FIRST_EPS:
            if y in v["eps_normalized"]:
                v["eps_normalized"][y], v["revenue_eur_b"][y] = FIRST_EPS[y], FIRST_REV[y]
V["2015 and 2016 as first published, The Body Shop in"] = (f, engine0, B)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p.get("weu_name"):
        p["weu_pct"] = None
V["Western Europe not scored once the zones are redrawn (BASE)"] = (f, engine0, B)
f = copy.deepcopy(facts0)
for p in f["prints"]:                        # the half-year's own like-for-like growth instead of the second quarter's
    if p["quarter"] in ("Q2 2020", "Q2 2021"):
        p["lfl_pct"] = {"Q2 2020": -11.7, "Q2 2021": 20.7}[p["quarter"]]
V["BASE on the half-year's like-for-like growth in the summers of 2020 and 2021"] = (f, engine0, B)
f = copy.deepcopy(facts0)
for p in f["prints"]:                        # 2021 against 2019, a year: the two-year growth the releases state (+9.3% nine months, +6.6% first half) halved
    if p["quarter"] in ("Q2 2021", "Q3 2021"):
        p["lfl_pct"] = {"Q2 2021": 3.3, "Q3 2021": 4.6}[p["quarter"]]
V["BASE on half the two-year growth in the second half of 2021"] = (f, engine0, B)
f = copy.deepcopy(facts0)
for d in f["dividends"]:
    if d["published"] == "2020-05-25":
        d["published"] = "2020-05-12"
f["sources"] = copy.deepcopy(f["sources"])
f["sources"][next(k for k, x in f["sources"].items() if x["published"] == "2020-05-25")]["published"] = "2020-05-12"
V["the dividend of 3.85 from 12 May 2020, the board's own day"] = (f, engine0, B)
f = copy.deepcopy(facts0)
for p in f["prints"]:                        # the release gives first-half 2019 operating profit growth without IFRS 16: +11.3% instead of +12.1%
    if p["period"] == "H1 2019":
        h = p["raw"]["results"]
        h["op"][0] = round(h["op"][1] * 1.113, 1)
        m = h["op"][0] / h["sales"][0] * 100
        p.update(op_margin=round(m, 2), op_margin_bp=round((m - h["op"][1] / h["sales"][1] * 100) * 100, 1))
V["first-half 2019 margin without IFRS 16"] = (f, engine0, B)
f = copy.deepcopy(facts0)                    # the 22.26M shares to be bought back from Nestlé taken off at once: the company's own "over 4%"
V["FY20 EPS raised 4% for the Nestlé buyback, from 8 December 2021"] = (f, engine0, variant_module('    eps_now = eps_hist[last_fy] ', '    eps_now = eps_hist[last_fy] * (1.04 if as_of >= "2021-12-08" else 1) '))
V["BASE on reported sales growth"] = (facts0, engine0, variant_module('fwd = [latest["lfl_pct"]] * 2', 'fwd = [latest["sales_pct"]] * 2'))
e = engine0.replace('"BASE":  FWD_MID + MARGIN_CONTRIB + BUYBACK,', '"BASE":  FWD_MID + MARGIN_CONTRIB,')
assert e != engine0
V["no net share change in BASE"] = (facts0, e, B)
V["a three-year P/E window"] = (facts0, engine0, variant_module('if d > minus_years(as_of, 10)', 'if d > minus_years(as_of, 3)'))
V["a five-year P/E window"] = (facts0, engine0, variant_module('if d > minus_years(as_of, 10)', 'if d > minus_years(as_of, 5)'))
# like-for-like group growth instead of reported growth: 2004-2006 +6.2%, +4.8%, +5.8% give rule T 4 / 5 / 6 / 6
e = engine0.replace('-12.0, -2.0, 8.0, 18.0, float(LATEST["sales_pct"])', '4.0, 5.0, 6.0, 6.0, float(LATEST["lfl_pct"])')
assert e != engine0
V["group like-for-like growth scored instead of reported growth"] = (facts0, e, B)
f = copy.deepcopy(facts0)
last = None
for p in f["prints"]:
    if p["period"].startswith("H1") and last:
        p.update({k: copy.deepcopy(last[k]) for k in ("period", "gross_margin", "gross_margin_bp", "op_margin", "op_margin_bp", "eps", "eps_prior", "eps_pct")})
        p["raw"]["results"] = copy.deepcopy(last["raw"]["results"])
    elif not p["period"].startswith("H1"):
        last = p
V["each results signal on the full year only (half-years left out)"] = (f, engine0, B)
f = copy.deepcopy(facts0)
for d in f["dividends"]:
    if d["published"] >= "2012-02-13":
        d["annual"] = round(d["annual"] * 1.1, 2)
for v in f["history_vintages"]:
    if v["published"] >= "2012-02-13":
        v["dividend_annual"] = round(v["dividend_annual"] * 1.1, 2)
V["the loyalty dividend (+10%) throughout"] = (f, engine0, B)
for lab, vals in (("BEAR", ("-12.0", "-60.0", "-2.0", "-30.0", "-14.0")), ("XBULL", ("18.0", "140.0", "4.0", "100.0", "25.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('float(LATEST["sales_pct"])', 'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])',
                         '_f(LATEST["weu_pct"])', 'float(LATEST["gross_margin_bp"])', 'float(LATEST["eps_pct"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
PART = [int(x) for x in os.environ.get("PART", "0/1").split("/")]      # PART=k/n runs every nth variant (independent parts)
for name, (f, e, m) in list(V.items())[PART[0]::PART[1]]:
    r = classify_all(f, e, f"v{PART[0]}", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
