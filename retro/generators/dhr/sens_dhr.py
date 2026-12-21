#!/usr/bin/env python3
"""How far each DHR 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/dhr/sens_dhr.py <scratch-out>

The GAAP figures the variants use are each release's and 10-K's own (retro/README.md, "DHR"; the fact sheet quotes them in the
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
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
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
json.dump(base, open(os.path.join(OUT, "main_dhr.json"), "w"), indent=0)
V = {}
# 1. GAAP diluted EPS throughout (history, Q4 full years and prints), the company's adjusted figures unused
GAAP_Q = {"Q4 2006": (1.00, 0.78), "Q1 2007": (0.78, 0.67), "Q2 2007": (0.96, 0.98), "Q3 2007": (1.03, 0.82), "Q4 2007": (0.97, 0.99),
          "Q1 2008": (0.83, 0.77), "Q2 2008": (1.09, 0.95), "Q3 2008": (1.11, 1.03), "Q4 2008": (0.92, 0.97), "Q1 2009": (0.72, 0.83),
          "Q2 2009": (0.89, 1.09), "Q3 2009": (1.05, 1.11)}
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    gaap = {"2006": 3.48 if v["published"] == "2007-03-01" else 3.44, "2007": 3.72, "2008": 3.95}
    for y in v.get("eps_adjusted", {}):
        v["eps_normalized"][y] = gaap[y]
for p in f["prints"]:
    e, e0 = GAAP_Q[p["quarter"]]
    p["raw"].update(eps_q=e, eps_q_prior=e0)
    p.update(eps_q=e, eps_q_prior=e0, eps_pct=round((e / e0 - 1) * 100 + 0.0, 1))
    if "fy_actual" in p:
        p["fy_actual"]["eps_normalized"] = {2007: 3.72, 2008: 3.95}[p["fy_actual"]["fy"]]
        p["fy_actual"]["restates"] = {}
V["GAAP EPS throughout (no adjusted figure)"] = (f, engine0, B)
# 2. the recast vintage keeps FY2006 at the Q4 2006 release's adjusted $3.24 (with the power quality business), not GAAP $3.44
f = copy.deepcopy(facts0)
f["history_vintages"][1]["eps_normalized"]["2006"] = 3.24
V["the recast vintage's FY2006 at the earlier-basis adjusted $3.24"] = (f, engine0, B)
# 3. FY2005 at the company's adjusted $2.66 (with pro forma stock option expense) in every vintage
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["eps_normalized"]["2005"] = 2.66
V["FY2005 at the adjusted $2.66 (pro forma stock option expense)"] = (f, engine0, B)
# 4. no net buyback term
e4 = engine0.replace("BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0",
                     "BUYBACK           = 0.0")
assert e4 != engine0
V["no net buyback term"] = (facts0, e4, B)
# 5. a five-year P/E window
mod5 = variant_module(('    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]\n',
                       '    window = [d for d in days if d > minus_years(as_of, 5) and (not h["pe_window_start"] or d >= h["pe_window_start"])]\n'))
V["a five-year P/E window"] = (facts0, engine0, mod5)
# 6. BASE on reported sales growth (the latest quarter's) instead of core growth
mod6 = variant_module(('    fwd = [latest["organic_pct"]] * 2\n', '    fwd = [latest["sales_pct"]] * 2\n'))
V["BASE on the latest quarter's reported sales growth"] = (facts0, engine0, mod6)
# 7./8. every data signal at its BEAR or XBULL value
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
