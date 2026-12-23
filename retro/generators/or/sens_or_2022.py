#!/usr/bin/env python3
"""How far each OR 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    PART=k/n python3 retro/generators/or/sens_or_2022.py <scratch-out>      # every nth variant; the parts can run side by side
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
dates = weekly_dates("2022-01-01", "2026-12-18", sorted(raw), facts0["prints"])
assert len(dates) == 259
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
V["the Europe zone not scored (BASE)"] = (f, engine0, B)
ADJ = {"Q1 2024": 8.1, "Q2 2025": 3.7, "Q3 2025": 4.9, "Q1 2026": 6.7, "Q2 2026": 6.3, "Q3 2026": 7.7}      # each in its own quarter's release
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["quarter"] in ADJ:
        p["lfl_pct"] = ADJ[p["quarter"]]
V["BASE on the adjusted like-for-like growth where a release gives one"] = (f, engine0, B)
f = copy.deepcopy(facts0)                    # the year to date (first half, nine months, year) instead of the single quarter, as the releases state it
YTD = {"Q4 2021": 16.1, "Q2 2022": 13.5, "Q3 2022": 12.0, "Q4 2022": 10.9, "Q2 2023": 13.3, "Q3 2023": 12.6, "Q4 2023": 11.0, "Q2 2024": 7.3, "Q3 2024": 6.0, "Q4 2024": 5.1,
       "Q2 2025": 3.0, "Q3 2025": 3.4, "Q4 2025": 4.0, "Q2 2026": 6.8, "Q3 2026": 6.9}
for p in f["prints"]:
    if p["quarter"] in YTD:
        p["lfl_pct"] = YTD[p["quarter"]]
V["BASE on like-for-like growth of the year to date"] = (f, engine0, B)
V["the current year's EPS raised by the first half's growth once the half is out"] = (facts0, engine0, variant_module('    eps_now = eps_hist[last_fy] ', '    eps_now = round(eps_hist[last_fy] * (1 + (latest["eps_pct"] if latest["period"].startswith("H1") else 0) / 100), 2) '))
f = copy.deepcopy(facts0)                    # FY21 without the 22.26M shares cancelled on 10 February 2022: the company's own "over 4%"
V["FY21 EPS raised 4% for the cancelled Nestlé shares, February 2022 to February 2023"] = (f, engine0, variant_module('    eps_now = eps_hist[last_fy] ', '    eps_now = eps_hist[last_fy] * (1.04 if last_fy == 2021 and as_of >= "2022-02-10" else 1) '))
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
