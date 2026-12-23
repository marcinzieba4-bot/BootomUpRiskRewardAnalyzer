#!/usr/bin/env python3
"""How far each ECL 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder, four processes) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/ecl/sens_ecl_2010.py <scratch-out> [part of a variant's name]
"""
import contextlib, copy, io, json, multiprocessing, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_ecl as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("ECL"), load_series("^GSPC")
dates = weekly_dates("2010-01-04", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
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
json.dump(base, open(os.path.join(OUT, "main_ecl_2010.json"), "w"), indent=0)
V = {}


def prints(f, qs):
    return [p for p in f["prints"] if p["quarter"] in qs]


def derive(p):
    r = p["raw"]
    pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
    p.update(fc_pct=pct(r["fc_prior_m"], r["fc_m"]), sales_pct=pct(r.get("rev_comp_m", r["rev_prior_m"]), r["rev_m"]))


Y12 = ("Q1 2012", "Q2 2012", "Q3 2012", "Q4 2012")
OLD = '    fwd = [latest["fc_pct"]] * 2\n'
# 1. 2012's growth as published, against 2011 as reported (Nalco in: the consolidated rule of 2008)
f = copy.deepcopy(facts0)
for p in prints(f, Y12):
    p["raw"]["fc_prior_m"] = p["raw"]["fc_prior_reported_m"]
    del p["raw"]["rev_comp_m"]
    derive(p)
V["2012's growth against 2011 as reported (Nalco in)"] = (f, engine0, B)
# 2. Champion out of 2013: the releases' acquisition-adjusted growth (Q1 +3%, Q2 +6%, Q3 +5%) in BASE
mod = variant_module(OLD, '    fwd = [{"Q1 2013": 3, "Q2 2013": 6, "Q3 2013": 5}.get(latest["quarter"], latest["fc_pct"])] * 2\n')
V["BASE on 2013's acquisition-adjusted growth (Champion out)"] = (facts0, engine0, mod)
# 3. every quarter's growth excluding acquisitions, as stated (the pro forma rates in 2012)
mod = variant_module(OLD, '    fwd = [{"Q4 2009": 1, "Q1 2011": 4, "Q2 2011": 5, "Q3 2011": 3, "Q4 2011": 4, "Q1 2013": 3, "Q2 2013": 6, "Q3 2013": 5}'
                          '.get(latest["quarter"], latest["fc_pct"])] * 2\n')
V["BASE on growth excluding acquisitions, as stated, in every quarter"] = (facts0, engine0, mod)
# 4. BASE on sales growth as reported
V["BASE on the latest quarter's sales growth as reported"] = (facts0, engine0, variant_module(OLD, '    fwd = [latest["sales_pct"]] * 2\n'))
# 5. no net buyback term from the merger year on (the shares issued to Nalco's and Champion's holders not read as dilution)
e = engine0
a_ = 'BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0'
assert e.count(a_) == 1
V["no net buyback term when the history holds 2012's shares"] = (facts0, e.replace(a_, a_ + '\nif 2012 in SHARES_HIST:\n    BUYBACK = 0.0'), B)
# 6. the years to 2006 as reported in the FY2010-FY2012 vintages (the 2008-2009 encoding kept)
f = copy.deepcopy(facts0)
REP = {"2000": 0.76, "2001": 0.68, "2002": 0.76, "2003": 0.99, "2004": 1.09, "2005": 1.23, "2006": 1.43}
for v in f["history_vintages"]:
    for y, x in REP.items():
        if y in v["eps_normalized"]:
            v["eps_normalized"][y] = x
V["EPS to 2006 as reported (not the summaries' adjusted row)"] = (f, engine0, B)
# 7. GAAP EPS for 2007-2012 in the history, the ranges kept
f = copy.deepcopy(facts0)
GAAP = {"2007": 1.70, "2008": 1.80, "2009": 1.74, "2010": 2.23, "2011": 1.91, "2012": 2.35}
for v in f["history_vintages"]:
    for y, x in {**{k: z for k, z in REP.items()}, **GAAP}.items():
        if y in v["eps_normalized"]:
            v["eps_normalized"][y] = x
for p in f["prints"]:
    if "fy_actual" in p:
        p["fy_actual"]["eps_normalized"] = GAAP[str(p["fy_actual"]["fy"])]
V["GAAP EPS in every year of the history"] = (f, engine0, B)
# 8. ... and the ranges less the special charges the releases expect per share (a derived figure)
f = copy.deepcopy(f)
CH = {"Q4 2009 release": .03, "Q1 2010 release": .03, "Q2 2010 release": .03, "Q3 2010 release": .035, "Q4 2010 release": .25, "Q1 2011 release": .25,
      "8-K of 2011-07-20": .25, "Q2 2011 release": .225, "Q3 2011 release": .45, "Q4 2011 release": .60, "Q1 2012 release": .625,
      "Q2 2012 release": .65, "Q3 2012 release": .60, "Q4 2012 release": .35, "Q1 2013 release": .45, "Q2 2013 release": .45,
      "8-K of 2013-09-12": .45, "Q3 2013 release": .35}
for g in f["guides"]:
    c = CH.get(g["doc"], {"8-K of 2012-01-20": {2011: .45, 2012: .60}, "8-K of 2013-01-08": {2012: .60, 2013: .35}}.get(g["doc"], {}).get(g["fy"], 0))
    g["eps_guide"] = [round(x - c, 3) for x in g["eps_guide"]]
V["GAAP history and the ranges less the expected special charges"] = (f, engine0, B)
# 9. no EPS guide at all
f = copy.deepcopy(facts0)
f["guides"] = []
V["no EPS guide"] = (f, engine0, B)
# 10. 2012's operating margin change against the 8-K of 2012-04-27's pro forma 2011
mod = variant_module('    LATEST = {k: latest.get(k) for k in latest_keys}\n',
                     '    LATEST = {k: latest.get(k) for k in latest_keys}\n    if latest["quarter"][3:] == "2012":\n'
                     '        LATEST.update(op_margin_bp={"Q1 2012": 94.0, "Q2 2012": 120.0, "Q3 2012": 156.0, "Q4 2012": 292.0}[latest["quarter"]])\n')
V["2012's operating margin change against adjusted pro forma 2011"] = (facts0, engine0, mod)
# 11. a five-year P/E window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]\n',
                     '    window = [d for d in days if d > minus_years(as_of, 5) and (not h["pe_window_start"] or d >= h["pe_window_start"])]\n')
V["a five-year P/E window"] = (facts0, engine0, mod)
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
