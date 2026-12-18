#!/usr/bin/env python3
"""How far each DUK 2014-2017 judgement call moves the classes: rebuild the 208 dates of 2014-2017 with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/duk/sens_duk_1417.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_duk as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = (open(B.ENGINE, encoding="utf-8").read(), open(B.ENGINE2, encoding="utf-8").read())
raw, spx = load_series("DUK"), load_series("^GSPC")
dates = weekly_dates("2014-01-06", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 208
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_duk with one passage of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_duk_variant")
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



NOCHECK = ("    for p in [p for p in facts[\"prints\"] if p[\"published\"] <= as_of]:      # each print as published must match its raw figures\n"
           "        check_print(p)\n")
base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers, flush=True)
json.dump(base, open(os.path.join(OUT, "main.json"), "w"), indent=0)
V = {}
V["the Spectra distribution as a split (Yahoo's adjusted prices before 2007-01-03)"] = (facts0, engine0, variant_module(
    '        px = {d: (tuple(v * yahoo[x["effective"]] for v in hlc) if d < x["effective"] else hlc) for d, hlc in px.items()}',
    '        pass'))
V["the P/E window from 2007-01-03 (no day priced with Spectra)"] = (facts0, engine0, variant_module(
    '    window = [d for d in days if d > minus_years(as_of, 10) and (not pe_start or d >= pe_start)]',
    '    window = [d for d in days if d > minus_years(as_of, 10) and d >= "2007-01-03"]'))
V["a five-year P/E window"] = (facts0, engine0, variant_module(
    '    window = [d for d in days if d > minus_years(as_of, 10) and (not pe_start or d >= pe_start)]',
    '    window = [d for d in days if d > minus_years(as_of, 5) and (not pe_start or d >= pe_start)]'))
# the 2016 (from Q1 2016) and 2017 ranges display only (no range read as on a usable measure)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    g.pop("measure_note", None)
g17 = next(g for g in f["guides"] if g["fy"] == 2017)
f["basis_statements"] += [{"fy": 2017, "published": g17["published"], "source": g17["source"], "quote": "", "note": "sensitivity: display only"}]
V["the 2016-2017 ranges display only (the measure change unused)"] = (f, engine0, B)
# every 2014-2017 range used as published (no basis statement from 2014), the history GAAP
f = copy.deepcopy(facts0)
f["basis_statements"] = [b for b in f["basis_statements"] if b["fy"] < 2014]
V["every 2014-2017 range used as published (history GAAP)"] = (f, engine0, B)
# the 2016 range used only from the Q4 2015 release on (as published, February to May 2016 too)
f = copy.deepcopy(facts0)
f["basis_statements"] = [b for b in f["basis_statements"] if b["fy"] != 2016]
V["the 2016 range used from 2016-02-18 (no basis statement for 2016)"] = (f, engine0, B)
# the company's adjusted EPS as the history from 2013 (the measure read as excluding one-offs only), prints adjusted, ranges used
ADJ = {"2013": 4.35, "2014": 4.55, "2015": 4.54, "2016": 4.69}
f = copy.deepcopy(facts0)
f["basis_statements"] = [b for b in f["basis_statements"] if b["fy"] < 2014]
for v in f["history_vintages"]:
    for y, x in ADJ.items():
        if y in v["eps_normalized"] and v["published"] >= "2014-01-01":
            v["eps_normalized"][y] = x
for p in f["prints"]:
    if p["published"] >= "2014-01-01":
        p["eps_q"], p["eps_q_prior"] = p["eps_op"], p["eps_op_prior"]
        p["eps_pct"] = B.eps_growth(p["eps_q_prior"], p["eps_q"])
        if p.get("fy_actual"):
            p["fy_actual"]["eps_normalized"] = ADJ[str(p["fy"])]
            p["fy_actual"]["restates"] = {}
V["the adjusted EPS from 2013 (history, Q4 years, prints) with every range used"] = (f, engine0, variant_module(NOCHECK, ""))
# the Q4 releases' restatements of the two earlier years unused (each year waits for the 10-K)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p.get("fy_actual") and p["published"] >= "2014-01-01":
        p["fy_actual"]["restates"] = {}
V["the Q4 releases' restated earlier years unused"] = (f, engine0, B)
# the franchise signal from Q4 2016 (the realigned segments) read as n/r (BASE)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if (p["fy"], p["q"]) >= (2016, 4):
        p["usfeg_pct"] = 2.0
V["the franchise signal from Q4 2016 at BASE (n/r)"] = (f, engine0, variant_module(NOCHECK, ""))
for lab, vals in (("BEAR", ("-8.0", "-6.0", "-14.0", "-24.0", "-920.0")), ("XBULL", ("21.0", "3.0", "55.0", "44.0", "560.0"))):
    es = []
    for e in engine0:
        i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
        blk = e[i0:i1]
        for key, val in zip(('float(LATEST["usfeg_pct"])', 'float(LATEST["gwh_pct"])', 'float(LATEST["sales_pct"])', 'float(LATEST["eps_pct"])'), vals):
            assert key in blk
            blk = blk.replace(key, val)
        k = 'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["margin_bp"])'
        assert k in blk
        blk = blk.replace(k, vals[4])
        es.append(e[:i0] + blk + e[i1:])
    V[f"every data signal at its {lab} value"] = (facts0, tuple(es), B)
for name, (f, e, m) in list(V.items())[int(os.environ.get("SENS_SKIP", "0")):]:
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
