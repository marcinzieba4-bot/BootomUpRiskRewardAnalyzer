#!/usr/bin/env python3
"""How far each SGO 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/sgo/sens_sgo_2018.py <scratch-out>      # PART=k/n: every nth variant; ONLY=text: those whose name holds it
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_sgo as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("SGO.PA"), load_series("^GSPC")
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(*pairs):
    """A copy of build_sgo with passages of its source replaced (the module on disk is untouched): variant_module(old, new, ...)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in zip(pairs[::2], pairs[1::2]):
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_sgo_variant")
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
json.dump(base, open(os.path.join(OUT, "main_sgo_2018.json"), "w"), indent=0)
V = {}
def reported(f):
    """the company's EPS before the one-offs are left out: disposal results, write-downs and the glass fines stay in"""
    for v in f["history_vintages"]:
        v["eps_normalized"] = dict(v["eps_reported"])
    for p in f["prints"]:
        if "fy_actual" in p:
            v = next(v for v in f["history_vintages"] if v["fy_label"] == p["fy_actual"]["fy_label"])
            p["fy_actual"]["eps_normalized"] = v["eps_reported"][str(p["fy_actual"]["fy"])]
    return f



V["the company's EPS as reported (fines, disposals, write-downs in)"] = (reported(copy.deepcopy(facts0)), engine0, B)
V["BASE on reported sales growth throughout"] = (facts0, engine0, variant_module('    g_now = latest["fwd_pct"]\n', '    g_now = latest["sales_pct"]\n'))
e = engine0.replace('"BASE":  FWD_MID + MARGIN_CONTRIB + BUYBACK,', '"BASE":  FWD_MID + MARGIN_CONTRIB,')
assert e != engine0
V["no net share change in BASE"] = (facts0, e, B)
e = engine0.replace('proxy = sum(score_signal(cv, bf, blf, xf, hib) * w', 'proxy = sum(score_signal(None if LATEST["quarter"][1] in "13" and "(half)" in nm else cv, bf, blf, xf, hib) * w')
e = e.replace('for (_, _, _, bf, blf, xf, cv, hib, _), w in zip(SIGNALS, WEIGHTS))\n    sca =', 'for (nm, _, _, bf, blf, xf, cv, hib, _), w in zip(SIGNALS, WEIGHTS))\n    sca =')
assert e.count("nm, _, _") == 1 and '"(half)" in nm' in e
V["half-year results not reported (BASE) on the sales-only prints"] = (facts0, e, B)
V["a three-year P/E window"] = (facts0, engine0, variant_module('if d > minus_years(as_of, 10)', 'if d > minus_years(as_of, 3)'))
# the rights issue: Euronext's coefficient (0.9085, implied by the document of March 2009) on the per-share figures and prices before it
c = facts0["record"]["rights_coefficient_2009"]["value"]
V["rights issue: Euronext's coefficient on the EPS of 2008 and before and on the prices before 2009-02-23"] = (facts0, engine0, variant_module(
    "    eps_now = eps_hist[last_fy] ", f"""    eps_hist = {{y: e * {c} if y <= 2008 else e for y, e in eps_hist.items()}}
    px = {{d: (tuple(v * {c} for v in hlc) if d < "2009-02-23" else hlc) for d, hlc in px.items()}}
    eps_now = eps_hist[last_fy] """))
f = copy.deepcopy(facts0)                          # the EPS the releases print from February 2012: shares in circulation
CIRC = {"2010": 2.54, "2011": 3.30, "2012": 2.00, "2013": 1.86, "2014": 1.74, "2015": 2.09, "2016": 2.53, "2017": 2.96, "2018": 3.18, "2019": 3.53, "2020": 2.74}
for p in f["prints"]:
    if "fy_actual" in p and p["published"] > "2014-01-01":
        p["fy_actual"]["eps_normalized"] = {2013: 1.86, 2014: 1.97, 2015: 2.09, 2016: 2.53, 2017: 2.96, 2018: 3.18, 2019: 3.53, 2020: 2.74}[p["fy_actual"]["fy"]]
for v in f["history_vintages"]:
    if v["published"] > "2013-01-01":
        c = {**CIRC, **({"2012": 2.14} if v["fy_label"] == "FY12" else {}), **({"2014": 1.97} if v["fy_label"] == "FY14" else {})}
        v["eps_normalized"].update({y: x for y, x in c.items() if y in v["eps_normalized"]})
V["EPS on the shares in circulation (2010 on), as the releases print it"] = (f, engine0, B)
V["Q4 2020 sales 'over 6%' up (release of 6 January 2021) as +6.0% in BASE"] = (facts0, engine0, variant_module(
    '    g_now = latest["fwd_pct"]\n', '    g_now = 6.0 if ga and ga["doc"] == "release of 6 January 2021" else latest["fwd_pct"]\n'))
V["the 2021 margin floor (2018's 7.7% + 1 point, 8.7%) as a guided margin step"] = (facts0, engine0, variant_module(
    "    margin_guided = False ", '    margin_guided = bool(ga and "7.7%" in ga["translation"])\n    _x = 0  #',
    '    fy_margin_base = h["prev_fy_op_margin"]\n', '    fy_margin_base = 8.7 if margin_guided else h["prev_fy_op_margin"]\n'))
f = copy.deepcopy(facts0)                          # 2021's growth against 2019, per year (the releases print both)
V19 = {"Q1 2021": 9.0, "Q2 2021": 14.7, "Q3 2021": 13.3}
for p in f["prints"]:
    if p["quarter"] in V19:
        p["fwd_pct"] = p["lfl_pct"] = round(((1 + V19[p["quarter"]] / 100) ** 0.5 - 1) * 100, 1)
V["2021's like-for-like growth against 2019, per year, in BASE"] = (f, engine0, B)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if v["published"] > "2020-01-01":
        v["eps_normalized"]["2018"] = 3.16
V["2018 as first published (before IFRS 16)"] = (f, engine0, B)
CFV = copy.deepcopy(facts0)
for p in CFV["prints"]:
    if p["half"] in ("H2 2019", "H1 2020", "H2 2020", "H1 2021"):
        p["raw"]["half"]["cf"] = [92.0, 100.0]
        p["cf_pct"] = -8.0
V["the computed cash measure (from the 2019 results) at its BASE floor instead"] = (CFV, engine0, B)
f = copy.deepcopy(facts0)
w = {k for k, x in f["sources"].items() if x["published"] >= "2018-01-01" and ("wendelgroup" in x["url"] or "bnains" in x["url"])}
assert len(w) == 3
f["prints"] = [p for p in f["prints"] if p["source"] not in w or p["quarter"] == "Q4 2017"]      # the 2017 document repeats the 2017 results
f["guides"], f["dividends"], f["notes"] = ([x for x in f[k] if x["source"] not in w] for k in ("guides", "dividends", "notes"))
V["without the H1 2018 results and the Q3 2018 sales read on other sites"] = (f, engine0, B)
f = copy.deepcopy(facts0)
f["dividends"] = [x for x in f["dividends"] if x["annual"] != 0.0]
V["the 2019 dividend (1.38) kept after its cancellation"] = (f, engine0, B)
for yy in (2018, 2020):                            # a year whose reported EPS is under half the recurring one, left out of the growth measures
    e = engine0.replace("for y in _FY[1:] if y - 1 in EPS_NORM]", f"for y in _FY[1:] if y - 1 in EPS_NORM and {yy} not in (y, y - 1)]").replace(
        "for y in _FY[1:] if y - 2 in EPS_NORM]", f"for y in _FY[1:] if y - 2 in EPS_NORM and {yy} not in (y, y - 2)]")
    assert e != engine0
    V[f"{yy} left out of the growth measures (BEAR, XBULL)"] = (facts0, e, B)
f = copy.deepcopy(facts0)
for t in f["theme_reads"]:
    if t["theme"] == "ECOMMERCE":
        t["applies"] = False
V["ECOMMERCE not on the watch list"] = (f, engine0, B)
# 2009 left out of BEAR's worst year and of XBULL's best two-year run (it keeps its days in the P/E window)
e = engine0.replace("for y in _FY[1:] if y - 1 in EPS_NORM]", "for y in _FY[1:] if y - 1 in EPS_NORM and 2009 not in (y, y - 1)]").replace(
    "for y in _FY[1:] if y - 2 in EPS_NORM]", "for y in _FY[1:] if y - 2 in EPS_NORM and 2009 not in (y, y - 2)]")
assert e != engine0
V["2009 left out of the growth measures (BEAR, XBULL)"] = (facts0, e, B)
for lab, vals in (("BEAR", ("-14.0", "-120.0", "-19.0", "-16.0", "-21.0")), ("XBULL", ("29.0", "80.0", "30.0", "33.0", "23.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('float(LATEST["sales_pct"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])',
                         'float(LATEST["op_pct"])', 'float(LATEST["rec_pct"])', 'float(LATEST["cf_pct"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
PART = [int(x) for x in os.environ.get("PART", "0/1").split("/")]      # PART=k/n runs every nth variant (independent parts)
for name, (f, e, m) in [x for x in V.items() if os.environ.get("ONLY", "") in x[0]][PART[0]::PART[1]]:
    r = classify_all(f, e, f"v{PART[0]}", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
