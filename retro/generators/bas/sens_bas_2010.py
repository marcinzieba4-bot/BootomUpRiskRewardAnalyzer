#!/usr/bin/env python3
"""How far each BAS 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    PART=0/4 python3 retro/generators/bas/sens_bas_2010.py <scratch-out>     # PART=k/n: every nth variant
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_bas as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("BAS.DE"), load_series("^GSPC")
dates = weekly_dates("2010-01-01", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(*pairs):
    """A copy of build_bas with passages of its source replaced (the module on disk is untouched): variant_module(old, new, ...)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in zip(pairs[::2], pairs[1::2]):
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_bas_variant")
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


PART = [int(x) for x in os.environ.get("PART", "0/1").split("/")]      # PART=k/n runs every nth variant (independent parts)
base = classify_all(facts0, engine0, f"main{PART[0]}")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers, flush=True)
V = {}


def with_eps(vals):
    """The EPS of some years replaced (as published on another basis), in every vintage and full-year actual."""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        for y, x in vals.items():
            if y in v["eps_normalized"] and v["published"] >= "2010-01-01":
                v["eps_normalized"][y] = x
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and str(a["fy"]) in vals and p["published"] >= "2010-01-01":
            a["eps_normalized"] = vals[str(a["fy"])]
    return f


f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["eps_normalized"], v["excluded_years"] = dict(v["eps_as_reported"]), {}
f["history_vintages"][-1]["eps_normalized"]["2012"] = 5.25
V["2001 kept as reported"] = (f, engine0, B)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for k in ("eps_normalized", "revenue_eur_b", "shares_m"):
        v[k] = {y: x for y, x in v[k].items() if int(y) >= 2004}
    v["excluded_years"], v["pe_window_start"] = {}, "2004-01-01"
V["IFRS years only: history and window from 2004"] = (f, engine0, B)
f = with_eps({"2009": 3.01, "2010": 5.73, "2011": 6.26, "2012": 5.71})
f["history_vintages"][-1]["eps_normalized"]["2012"] = 5.64
V["the company's adjusted EPS for 2009-2012 (3.01, 5.73, 6.26, 5.71; 5.64 restated)"] = (f, engine0, B)
V["2009 alone at the adjusted EPS of 3.01"] = (with_eps({"2009": 3.01}), engine0, B)


def without_2009(f):
    ex = {"note": "2009 left out (sensitivity)", "source": "BF22"}
    for v in f["history_vintages"]:
        if "2009" in v["eps_normalized"]:
            del v["eps_normalized"]["2009"]
            v["excluded_years"]["2009"] = ex
    return f


f = without_2009(copy.deepcopy(facts0))
V["2009 excluded as distorted, from the Report 2010 on"] = (f, engine0, B)
f = copy.deepcopy(facts0)
for g_ in f["guides"]:
    for k in ("sales_b", "sales_growth", "sales_quote", "sales_word"):
        if g_["published"] >= "2010-01-01":
            g_.pop(k, None)
V["the 2010 sales figure read as words"] = (f, engine0, B)
L_ = '        g_now = latest["lc_pct"]\n'
# the floor 'more than EUR 8 billion' of EBIT before special items on 63 billion of sales, against 4,852 on 50,693 in 2009: a guided step
e = engine0.replace("MARGIN_CONTRIB    = (FY_MARGIN_BASE - PREV_FY_MARGIN) / FY_MARGIN_BASE if MARGIN_GUIDED else 0.0",
                    "MARGIN_CONTRIB    = (12.70 - 9.57) / 12.70 if FWD_GUIDE_LABEL == 'FY10 sales outlook' else 0.0")
assert e != engine0
V["the 2010 EBIT floor (more than 8 billion) as a margin guide"] = (facts0, e, B)
f = copy.deepcopy(facts0)
f["history_vintages"] = [v for v in f["history_vintages"] if v["published"] != "2013-03-25"]
f["guides"] = [g_ for g_ in f["guides"] if g_["published"] != "2013-03-25"]
V["2012 as first reported (the restated figures of March 2013 left out)"] = (f, engine0, B)
f = copy.deepcopy(facts0)
f["history_vintages"][-1]["revenue_eur_b"]["2012"] = 78.729
V["restated 2012 EPS, but the sales history on one basis"] = (f, engine0, B)
V["BASE on reported sales growth"] = (facts0, engine0, variant_module(L_, L_.replace("lc_pct", "sales_pct")))
V["BASE on sales growth without currencies and acquisitions"] = (facts0, engine0, variant_module(
    L_, '        g_now = latest["lc_pct"] - (latest["raw"]["portfolio_points"] or 0.0)\n'))
V["the Q4 prints less the year's currency points (+0.6, +4.7, -2, +4)"] = (facts0, engine0, variant_module(
    L_, '        g_now = latest["lc_pct"] - {"Q4 2009": 0.6, "Q4 2010": 4.7, "Q4 2011": -2.0, "Q4 2012": 4.0}.get(latest["quarter"], 0.0)\n'))
e = engine0.replace('"BASE":  FWD_MID + MARGIN_CONTRIB + BUYBACK,', '"BASE":  FWD_MID + MARGIN_CONTRIB,')
assert e != engine0
V["no net buyback in BASE"] = (facts0, e, B)
V["a five-year P/E window"] = (facts0, engine0, variant_module('if d > minus_years(as_of, 10)', 'if d > minus_years(as_of, 5)'))
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    nxt = {"2009-03-13": ("2010-02-26", 1.70), "2010-03-12": ("2011-02-25", 2.20)}.get(v["published"])
    if nxt:
        v["_div"] = nxt
V["the dividend from the Q4 report, two weeks before the annual report"] = (f, engine0, variant_module(
    '    dividend = h["dividend_annual"] / k_\n', '    dividend = h["dividend_annual"] / k_\n    dv = h.pop("_div", None)\n'
    '    dividend = dv[1] if dv and dv[0] <= as_of else dividend\n'))
for lab, vals in (("BEAR", ("-103.0", "-84.0", "-26.0", "-940.0", "-1100.0")), ("XBULL", ("168.0", "216.0", "23.0", "500.0", "630.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["og_pct"])', '_f(LATEST["ch_pct"])', 'float(LATEST["sales_pct"])', 'float(LATEST["ebit_margin_bp"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["pretax_margin_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in list(V.items())[PART[0]::PART[1]]:
    r = classify_all(f, e, f"v{PART[0]}", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
