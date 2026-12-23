#!/usr/bin/env python3
"""How far each ECL 2014-2017 judgement call moves the classes: rebuild the 208 dates with one encoding changed (in memory, into a
scratch folder, four processes) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/ecl/sens_ecl_2014.py <scratch-out> [part of a variant's name]
"""
import contextlib, copy, functools, io, json, multiprocessing, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_ecl as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402

T.chart = functools.lru_cache(None)(T.chart)     # build() reads it once a date and never changes it
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("ECL"), load_series("^GSPC")
dates = weekly_dates("2014-01-06", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 208
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_ecl with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_ecl_variant")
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
json.dump(base, open(os.path.join(OUT, "main_ecl_2014.json"), "w"), indent=0)
V = {}


OLD = '    fwd = [latest["fc_pct"]] * 2\n'
AFTER = '    LATEST = {k: latest.get(k) for k in latest_keys}\n'
# 1. Champion out of BASE until its anniversary (April 2014): the releases' acquisition-adjusted growth, as stated
ACQ = {"Q3 2013": 5, "Q4 2013": 6, "Q1 2014": 5, "Q2 2014": 5, "Q3 2014": 6, "Q4 2014": 6, "Q2 2015": 2, "Q3 2015": 0, "Q4 2015": -1, "Q1 2016": -2,
       "Q2 2016": -1, "Q3 2016": 0, "Q4 2016": -1, "Q1 2017": 2, "Q2 2017": 4, "Q3 2017": 3}
CH = {k: ACQ[k] for k in ("Q3 2013", "Q4 2013", "Q1 2014", "Q2 2014")}
V["Champion out of BASE to Q2 2014 (stated growth excluding acquisitions)"] = (
    facts0, engine0, variant_module(OLD, f'    fwd = [{CH!r}.get(latest["quarter"], latest["fc_pct"])] * 2\n'))
# 2. every quarter's growth excluding acquisitions, as stated (from 2016 it also leaves out Venezuela)
V["BASE on growth excluding acquisitions, as stated, in every quarter"] = (
    facts0, engine0, variant_module(OLD, f'    fwd = [{ACQ!r}.get(latest["quarter"], latest["fc_pct"])] * 2\n'))
# 3. BASE on sales growth as reported
V["BASE on the latest quarter's sales growth as reported"] = (facts0, engine0, variant_module(OLD, '    fwd = [latest["sales_pct"]] * 2\n'))
# 4. BASE on the releases' words for the year read as a number from Q3 2015 (mid-single digit outside Energy, Energy as worded: a derived blend)
WD = {"Q3 2015": 1, "Q4 2015": 3, "Q1 2016": 2, "Q2 2016": 1, "Q3 2016": 1, "Q4 2016": 4, "Q1 2017": 4, "Q2 2017": 5, "Q3 2017": 5}
V["BASE on the year's words read as a blend from Q3 2015 (derived)"] = (
    facts0, engine0, variant_module(OLD, f'    fwd = [{WD!r}.get(latest["quarter"], latest["fc_pct"])] * 2\n'))
# 5. no net buyback term (the shares issued to Nalco's and Champion's holders not read as dilution)
e = engine0
a_ = 'BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0'
assert e.count(a_) == 1
V["no net buyback term"] = (facts0, e.replace(a_, a_ + '\nBUYBACK = 0.0'), B)
# 6. GAAP EPS in every year of the history, the ranges kept
f = copy.deepcopy(facts0)
GAAP = {"2003": 0.99, "2004": 1.09, "2005": 1.23, "2006": 1.43, "2007": 1.70, "2008": 1.80, "2009": 1.74, "2010": 2.23, "2011": 1.91, "2012": 2.35,
        "2013": 3.16, "2014": 3.93, "2015": 3.32, "2016": 4.14}
for v in f["history_vintages"]:
    for y, x in GAAP.items():
        if y in v["eps_normalized"]:
            v["eps_normalized"][y] = x
for p in f["prints"]:
    if "fy_actual" in p:
        p["fy_actual"]["eps_normalized"] = GAAP[str(p["fy_actual"]["fy"])]
V["GAAP EPS in every year of the history"] = (f, engine0, B)
# 7. ... and the ranges less the net special and discrete items the releases expect per share (a derived figure; 'immaterial' is nil)
f = copy.deepcopy(f)
NET = {"Q3 2013 release": .35, "Q4 2013 release": .25, "Q1 2014 release": .25, "Q2 2014 release": .25, "Q3 2014 release": .25, "Q4 2014 release": .20,
       "Q1 2015 release": .20, "Q2 2015 release": .20, "Q3 2015 release": .65, "Q2 2016 release": .18, "Q3 2016 release": .20, "Q4 2016 release": .06,
       "Q1 2017 release": .06, "Q2 2017 release": .08, "8-K of 2017-09-05": .08, "Q3 2017 release": .08}
for g in f["guides"]:
    g["eps_guide"] = [round(x - NET.get(g["doc"], 0), 3) for x in g["eps_guide"]]
V["GAAP history and the ranges less the expected special items"] = (f, engine0, B)
# 8. no EPS guide at all
f = copy.deepcopy(facts0)
f["guides"] = []
V["no EPS guide"] = (f, engine0, B)
# 9. the words of 2017-09-05 as a number: the range's lower end
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g["doc"] == "8-K of 2017-09-05":
        g["eps_guide"] = [4.70, 4.70]
V["the 8-K of 2017-09-05 at the range's lower end, $4.70"] = (f, engine0, B)
# 10. a five-year P/E window
WIN = '    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]\n'
V["a five-year P/E window"] = (facts0, engine0, variant_module(WIN, WIN.replace("10)", "5)")))
# 12./13. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-1.0", "-35.0", "-1.0", "-210.0", "-190.0")), ("XBULL", ("18.0", "30.0", "15.0", "80.0", "120.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["fc_pct"])', '_f(LATEST["eps_pct"])', '_f(LATEST["sales_pct"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else _f(LATEST["op_margin_bp"])',
                         '_f(LATEST["gross_margin_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)


if len(sys.argv) > 2:                             # only the variants whose name holds the text given
    V = {k: x for k, x in V.items() if sys.argv[2] in k}


def one(name):
    f, e, m = V[name]
    return name, diff(base, classify_all(f, e, "v" + str(list(V).index(name)), m))


with multiprocessing.get_context("fork").Pool(4) as pool:
    for name, (c, t, mv, span) in pool.imap(one, list(V)):
        print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
