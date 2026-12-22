#!/usr/bin/env python3
"""How far each ECL 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/ecl/sens_ecl.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_ecl as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("ECL"), load_series("^GSPC")
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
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


def guides_where(f, doc, fy):
    gs = [g for g in f["guides"] if g["doc"] == doc and g["fy"] == fy]
    assert len(gs) == 1, (doc, fy)
    return gs[0]


base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers)
json.dump(base, open(os.path.join(OUT, "main_ecl.json"), "w"), indent=0)
V = {}
# 1. GAAP EPS for 2007 and 2008 (the company's figures excluding special gains and charges and discrete tax items replaced)
GAAP = {"2007": 1.70, "2008": 1.80}
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for y, e in GAAP.items():
        if y in v["eps_normalized"]:
            v["eps_normalized"][y] = e
for p in f["prints"]:
    if "fy_actual" in p:
        p["fy_actual"]["eps_normalized"] = GAAP[str(p["fy_actual"]["fy"])]
V["GAAP EPS for 2007 and 2008"] = (f, engine0, B)
# 2. ... and the 2009 ranges less the special charges the releases state per share (a derived figure: $0.20-0.22, then $0.21-0.23)
f = copy.deepcopy(f)
guides_where(f, "Q1 2009 release", 2009)["eps_guide"] = [1.74, 1.84]
guides_where(f, "Q2 2009 release", 2009)["eps_guide"] = [1.74, 1.80]
guides_where(f, "Q3 2009 release", 2009)["eps_guide"] = [1.76, 1.79]
V["GAAP history and the 2009 ranges less the stated charges"] = (f, engine0, B)
# 3. no EPS guide at all (the last full year's EPS stands)
f = copy.deepcopy(facts0)
f["guides"] = []
V["no EPS guide"] = (f, engine0, B)
# 4. BASE on the latest quarter's sales growth as reported instead of fixed currencies
OLD = '    fwd = [latest["fc_pct"]] * 2\n'
V["BASE on the latest quarter's sales growth as reported"] = (facts0, engine0, variant_module(OLD, '    fwd = [latest["sales_pct"]] * 2\n'))
# 5. BASE on the releases' own words: the stated fixed-currency growth excluding acquisitions and divestitures (0% where 'flat' or
#    'level'; Q3 2007 states only the total)
mod = variant_module(OLD, '    fwd = [{"Q3 2007": 7, "Q4 2007": 7, "Q1 2008": 6, "Q2 2008": 5, "Q3 2008": 7, "Q4 2008": 5}.get(latest["quarter"], 0)] * 2\n')
V["BASE on fixed-currency growth excluding acquisitions, as stated"] = (facts0, engine0, mod)
# 6. a guided margin step from the next quarter's gross margin and SG&A ranges (a derived figure: their midpoints' difference against
#    the year-ago quarter's operating margin before special items)
STEP = {"Q3 2007": 50.5 - 39 - 11.46, "Q4 2007": 49.5 - 39 - 11.83, "Q1 2008": 49.5 - 37.5 - 12.70, "Q2 2008": 48.5 - 36.5 - 14.11,
        "Q3 2008": 48.5 - 37.5 - 11.54, "Q4 2008": 48.5 - 38.5 - 11.15, "Q1 2009": 48.5 - 36.5 - 12.18, "Q2 2009": 50.5 - 35.5 - 13.11,
        "Q3 2009": 50.5 - 37 - 11.55}
mod = variant_module('    margin_guided, fy_margin_base = False, h["prev_fy_op_margin"]\n',
                     f'    margin_guided, fy_margin_base = True, round(h["prev_fy_op_margin"] + {STEP!r}[latest["quarter"]], 3)\n')
V["a margin step derived from the next quarter's gross margin and SG&A ranges"] = (facts0, engine0, mod)
# 6b. rule T with 2002 as consolidated (fixed-currency +49.0%, net sales +46.7%): the thresholds it would give
e = engine0
for a_, b_ in (('"% YoY", -1.0, 4.0, 8.0, 18.0, _f(LATEST["fc_pct"])', '"% YoY", -2.0, 4.0, 9.0, 49.0, _f(LATEST["fc_pct"])'),
               ('"% YoY", -1.0, 4.0, 9.0, 15.0, _f(LATEST["sales_pct"])', '"% YoY", -2.0, 4.0, 10.0, 47.0, _f(LATEST["sales_pct"])')):
    assert e.count(a_) == 1, a_
    e = e.replace(a_, b_)
V["rule T with 2002 as consolidated"] = (facts0, e, B)
# 7. a five-year P/E window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]\n',
                     '    window = [d for d in days if d > minus_years(as_of, 5) and (not h["pe_window_start"] or d >= h["pe_window_start"])]\n')
V["a five-year P/E window"] = (facts0, engine0, mod)
# 8./9. every data signal at its BEAR or XBULL value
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
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
