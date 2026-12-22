#!/usr/bin/env python3
"""How far each DHR 2014-2017 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/dhr/sens_dhr_1417.py <scratch-out>

The GAAP figures the variants use are each release's and 10-K's own (retro/README.md, "DHR 2014-2017"; the fact sheet quotes them in the
prints' notes and the vintages' eps_adjusted notes).
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_dhr as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("DHR"), load_series("^GSPC")
dates = weekly_dates("2014-01-01", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209, len(dates)
tax = T.load_taxonomy()


def variant_module(*pairs, every=()):
    """A copy of build_dhr with lines of its source replaced (the module on disk is untouched); `every` replaces each occurrence."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in pairs:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    for old, new in every:
        assert old in src, old
        src = src.replace(old, new)
    m = types.ModuleType("build_dhr_variant")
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


base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers)
json.dump(base, open(os.path.join(OUT, "main_dhr_1417.json"), "w"), indent=0)
V = {}
in_range = lambda x: "2014-01-01" <= x["published"] <= "2017-12-31"
# 1. GAAP diluted EPS throughout (history, Q4 full years and prints): FY2013 $3.80 and FY2014 $3.63, 2006, 2010 and 2011 at GAAP
GAAP_Y = {"2014-02-21": {"2006": 3.44, "2010": 2.53, "2011": 2.77, "2013": 3.80},
          "2015-02-26": {"2006": 3.44, "2010": 2.53, "2011": 2.77, "2013": 3.80, "2014": 3.63},
          "2015-11-25": {"2006": 3.44}, "2016-02-25": {"2006": 3.44}}
GAAP_Q = {"Q1 2014": (0.81, 0.98), "Q4 2014": (0.92, 1.11)}
GAAP_FY = {2013: 3.80, 2014: 3.63}
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for y, e in GAAP_Y.get(v["published"], {}).items():
        v["eps_normalized"][y] = e
for p in f["prints"]:
    if in_range(p) and p["quarter"] in GAAP_Q:
        e, e0 = GAAP_Q[p["quarter"]]
        p["raw"].update(eps_q=e, eps_q_prior=e0)
        p.update(eps_q=e, eps_q_prior=e0, eps_pct=round((e / e0 - 1) * 100 + 0.0, 1))
    a = p.get("fy_actual")
    if a and in_range(p) and a["fy"] in GAAP_FY:
        a["eps_normalized"], a["basis"] = GAAP_FY[a["fy"]], "GAAP"
V["GAAP EPS throughout (FY2013 $3.80, FY2014 $3.63, the Q1 and Q4 2014 prints)"] = (f, engine0, B)
# 2. the company's adjusted ranges (amortization removed) as the guides
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g.get("adj_range"):
        g["eps_guide"], g["basis"] = g["adj_range"], "adjusted"
V["the adjusted ranges (amortization out) as the guides"] = (f, engine0, B)
# 3. the company's adjusted EPS throughout from 2015 (history, Q4 full years and guides; amortization removed)
f = copy.deepcopy(facts0)
ADJ_Y = {"2016-02-25": {"2014": 3.97, "2015": 4.30}, "2017-02-23": {"2015": 2.98, "2016": 3.61}}
for v in f["history_vintages"]:
    for y, e in ADJ_Y.get(v["published"], {}).items():
        v["eps_normalized"][y] = e
for p in f["prints"]:
    a = p.get("fy_actual")
    if a and a["fy"] == 2015:
        a["eps_normalized"], a["restates"], a["restates_label"] = 4.30, {"2014": 3.97}, "adjusted"
    if a and a["fy"] == 2016:
        a["eps_normalized"], a["restates"] = 3.61, {"2015": 2.98}
for g in f["guides"]:
    if g.get("adj_range"):
        g["eps_guide"], g["basis"] = g["adj_range"], "adjusted"
V["the adjusted EPS (amortization out) as history and guides from 2015"] = (f, engine0, B)
# 4. the ex-Fortive guides unused until the history restates (FY2016E stays the Q1 2016 range with Fortive to the Q4 2016 print)
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if g["source"] not in ("DH69", "DH70")]
V["the ex-Fortive FY2016 guides unused (the Q1 2016 range with Fortive stands)"] = (f, engine0, B)
# 5. the Fortive distribution read as a split (Yahoo's adjusted prices before 2016-07-05)
modd = variant_module(('        px = {d: (tuple(v * yahoo[x["effective"]] for v in hlc) if d < x["effective"] else hlc) for d, hlc in px.items()}\n',
                       '        pass\n'))
V["the Fortive distribution read as a split"] = (facts0, engine0, modd)
# 6. no core revenue guide (BASE the latest quarter's core growth in 2014-2015 too)
f = copy.deepcopy(facts0)
f["rev_guides"] = []
V["no core revenue guide (BASE the latest quarter)"] = (f, engine0, B)
# 7. the Q4 2013 print at the adjusted $0.96 against the year-ago GAAP $0.89
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["quarter"] == "Q4 2013":
        p["raw"]["eps_q"] = p["eps_q"] = 0.96
        p["eps_pct"] = round((0.96 / 0.89 - 1) * 100 + 0.0, 1)
V["the Q4 2013 print at the adjusted $0.96"] = (f, engine0, B)
# 8. the recast vintage of 2015-11-25 keeps the FY2014 vintage's adjusted 2013-2014 (not GAAP from continuing operations)
f = copy.deepcopy(facts0)
v11, v12 = [v for v in f["history_vintages"] if v["published"] in ("2015-02-26", "2015-11-25")]
for y in ("2010", "2011", "2012", "2013", "2014"):
    v12["eps_normalized"][y], v12["eps_published"][y] = v11["eps_normalized"][y], v11["eps_published"][y]
V["the recast vintage's 2010-2014 at the FY2014 vintage's figures"] = (f, engine0, B)
# 9. no net buyback term
e4 = engine0.replace("BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0",
                     "BUYBACK           = 0.0")
assert e4 != engine0
V["no net buyback term"] = (facts0, e4, B)
# 10. a five-year P/E window
mod5 = variant_module(('    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]\n',
                       '    window = [d for d in days if d > minus_years(as_of, 5) and (not h["pe_window_start"] or d >= h["pe_window_start"])]\n'))
V["a five-year P/E window"] = (facts0, engine0, mod5)
# 11. BASE on reported sales growth (the latest quarter's) where no guide is read
mod6 = variant_module(('    fwd = [latest["organic_pct"]] * 2\n', '    fwd = [latest["sales_pct"]] * 2\n'))
V["BASE on the latest quarter's reported sales growth"] = (facts0, engine0, mod6)
# 12./13. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-2.0", "-44.0", "-16.0", "-290.0", "-220.0")), ("XBULL", ("9.0", "39.0", "30.0", "210.0", "190.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["organic_pct"])', '_f(LATEST["eps_pct"])', '_f(LATEST["sales_pct"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else _f(LATEST["opm_bp"])',
                         '_f(LATEST["nm_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
