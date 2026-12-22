#!/usr/bin/env python3
"""How far each DHR 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/dhr/sens_dhr_1013.py <scratch-out>

The GAAP figures the variants use are each release's and 10-K's own (retro/README.md, "DHR 2010-2013"; the fact sheet quotes them in the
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
dates = weekly_dates("2010-01-01", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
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
json.dump(base, open(os.path.join(OUT, "main_dhr_1013.json"), "w"), indent=0)
by_pub = {v["published"]: v for v in facts0["history_vintages"]}
V = {}
# 1. GAAP diluted EPS throughout (history, Q4 full years, prints and the FY2013 guides), the company's adjusted figures unused
GAAP_Y = {"2009-02-26": {"2006": 3.44, "2007": 3.72, "2008": 3.95},
          "2010-02-25": {"2006": 3.44, "2007": 3.72, "2008": 3.95, "2009": 3.46},
          "2011-02-24": {"2006": 3.44, "2007": 3.72, "2008": 3.95, "2009": 1.73, "2010": 2.64},
          "2011-04-21": {"2006": 3.44, "2007": 3.72},
          "2012-02-24": {"2006": 3.44, "2010": 2.53, "2011": 2.77},
          "2013-02-22": {"2006": 3.44, "2010": 2.53, "2011": 2.77}}
GAAP_Q = {"Q3 2009": (1.05, 1.11), "Q4 2009": (0.80, 0.92), "Q1 2010": (0.89, 0.72), "Q2 2010": (0.55, 0.44), "Q3 2010": (0.95, 0.53),
          "Q4 2010": (0.69, 0.40), "Q1 2011": (0.61, 0.43), "Q2 2011": (0.65, 0.53), "Q3 2011": (0.74, 0.93), "Q4 2011": (0.79, 0.66),
          "Q1 2012": (0.73, 0.61), "Q2 2012": (0.84, 0.64), "Q3 2012": (0.77, 0.73), "Q4 2012": (0.89, 0.79), "Q1 2013": (0.98, 0.73),
          "Q2 2013": (0.87, 0.84), "Q3 2013": (0.84, 0.77)}
GAAP_FY = {2009: (3.46, {}), 2010: (2.64, {}), 2011: (2.77, {"2010": 2.53}), 2012: (3.23, {})}
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for y, e in GAAP_Y.get(v["published"], {}).items():
        v["eps_normalized"][y] = e
for p in f["prints"]:
    if p["quarter"] in GAAP_Q:
        e, e0 = GAAP_Q[p["quarter"]]
        p["raw"].update(eps_q=e, eps_q_prior=e0)
        p.update(eps_q=e, eps_q_prior=e0, eps_pct=round((e / e0 - 1) * 100 + 0.0, 1))
    a = p.get("fy_actual")
    if a and a["fy"] in GAAP_FY:
        a["eps_normalized"], a["restates"] = GAAP_FY[a["fy"]]
        a["basis"] = "GAAP"
for g in f["guides"]:
    if g.get("gaap_range"):
        g["eps_guide"], g["basis"] = g["gaap_range"], "GAAP"
V["GAAP EPS throughout (no adjusted figure, the FY2013 GAAP ranges)"] = (f, engine0, B)
# 2. the recast vintage of 2011-04-21 keeps the FY2010 vintage's 2008-2010 (adjusted, with Pacific Scientific Aerospace)
f = copy.deepcopy(facts0)
v6, v7 = [v for v in f["history_vintages"] if v["published"] in ("2011-02-24", "2011-04-21")]
for y in ("2008", "2009", "2010"):
    v7["eps_normalized"][y], v7["eps_published"][y] = v6["eps_normalized"][y], v6["eps_published"][y]
V["the recast vintage's 2008-2010 at the FY2010 vintage's adjusted figures"] = (f, engine0, B)
# 3. no EPS guide read (the rollover rule on every date)
f = copy.deepcopy(facts0)
f["guides"] = []
V["no EPS guide read (the last full year's EPS on every date)"] = (f, engine0, B)
# 4. the FY2013 guides at their GAAP ranges (the Apex gain and the retroactive tax items in)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g.get("gaap_range"):
        g["eps_guide"], g["basis"] = g["gaap_range"], "GAAP"
V["the FY2013 guides at their GAAP ranges"] = (f, engine0, B)
# 5. 2007-2009 at the earlier-basis adjusted figures in the FY2011 and FY2012 vintages (not GAAP from continuing operations)
f = copy.deepcopy(facts0)
v6 = [v for v in f["history_vintages"] if v["published"] == "2011-02-24"][0]
for v in f["history_vintages"]:
    if v["published"] in ("2012-02-24", "2013-02-22"):
        for y in ("2007", "2008", "2009"):
            if y in v["eps_normalized"]:
                v["eps_normalized"][y], v["eps_published"][y] = v6["eps_normalized"][y], v6["eps_published"][y]
V["2007-2009 at the earlier-basis adjusted figures"] = (f, engine0, B)
# 6. no net buyback term
e4 = engine0.replace("BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0",
                     "BUYBACK           = 0.0")
assert e4 != engine0
V["no net buyback term"] = (facts0, e4, B)
# 7. a five-year P/E window
mod5 = variant_module(('    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]\n',
                       '    window = [d for d in days if d > minus_years(as_of, 5) and (not h["pe_window_start"] or d >= h["pe_window_start"])]\n'))
V["a five-year P/E window"] = (facts0, engine0, mod5)
# 8. BASE on reported sales growth (the latest quarter's) instead of core growth
mod6 = variant_module(('    fwd = [latest["organic_pct"]] * 2\n', '    fwd = [latest["sales_pct"]] * 2\n'))
V["BASE on the latest quarter's reported sales growth"] = (facts0, engine0, mod6)
# 9./10. every data signal at its BEAR or XBULL value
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
