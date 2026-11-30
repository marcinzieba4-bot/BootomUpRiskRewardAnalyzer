#!/usr/bin/env python3
"""How far each NFLX 2014-2017 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/nflx/sens_nflx_1417.py <scratch-out>
"""
import contextlib, copy, io, json, os, re, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_nflx as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
engine20 = open(B.ENGINE2, encoding="utf-8").read()
engine30 = open(B.ENGINE3, encoding="utf-8").read()
raw, spx = load_series("NFLX"), load_series("^GSPC")
dates = weekly_dates("2014-01-01", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()
os.makedirs(OUT, exist_ok=True)


def variant_module(old=None, new=None, engine2=None, engine3=None):
    """A copy of build_nflx with one line of its source replaced and/or another nflx2 engine (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    if old:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_nflx_variant")
    m.__file__ = B.__file__
    exec(compile(src, B.__file__, "exec"), m.__dict__)
    if engine2:
        p = os.path.join(OUT, "engine2_variant.tmpl")
        open(p, "w", encoding="utf-8").write(engine2)
        m.ENGINE2 = p
    if engine3:
        p = os.path.join(OUT, "engine3_variant.tmpl")
        open(p, "w", encoding="utf-8").write(engine3)
        m.ENGINE3 = p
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
print("main:", cnt, tiers, flush=True)
json.dump(base, open(os.path.join(OUT, "main_nflx_1417.json"), "w"), indent=0)
V = {}
# 1. the subscriber signal n/r throughout (the global streaming members of the summary table unused, as in 2013)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["subs_note"].startswith("global streaming members"):
        p["raw"]["subs_k"] = p["raw"]["subs_prior_k"] = None
        p.update(subs_m=None, subs_pct=None, subs_note="n/r (test only)")
V["global streaming members unused (subscribers n/r)"] = (f, engine0, B)
# 2. the total streaming revenue forecast (Q1 2014 to Q4 2016 letters) read as the next-quarter guide against the year-ago quarter's
#    streaming revenue in the same table (its second column), DVD left out (test only)
f = copy.deepcopy(facts0)
add = []
for g in f["guides"]:
    if g.get("segments_only") and g.get("segment_lines") and g["published"] >= "2014-01-01" and "total streaming" in g["quote"]:
        ln = g["segment_lines"][0]
        cells = [float(c.replace(",", "")) for c in ln.split(" | ")[1:]]
        lv, ya = cells[-1], cells[1]
        add.append({**g, "segments_only": False, "level_stated": True, "level_m": [lv, lv], "prior_label": "streaming a year earlier",
                    "prior_sales_m": ya, "prior_source": g["source"], "prior_row": ln,
                    "yoy_pct": [round((lv / ya - 1) * 100 + 0.0, 1)] * 2, "quote": "streaming only (test only)"})
print("streaming guides:", [(g["quarter"], g["level_m"], g["yoy_pct"]) for g in add], flush=True)
f["guides"] += add
f["guides"].sort(key=lambda g: g["published"])
V["total streaming revenue forecast as the next-quarter guide"] = (f, engine0, B)
# 3. no FY2017 margin step
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g["fy"] == 2017:
        g.pop("op_margin_guide", None)
V["no FY2017 operating margin step"] = (f, engine0, B)
# 4. the consolidated point forecasts of 2017 unused (the latest quarter's revenue growth)
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if not (g.get("level_stated") and g["published"] >= "2017-01-01")]
V["the 2017 consolidated revenue forecasts unused"] = (f, engine0, B)
# 5. a five-year P/E window
V["a five-year P/E window"] = (facts0, engine0, variant_module("if d > minus_years(as_of, 10) and", "if d > minus_years(as_of, 5) and"))
# 6./7. every data signal at its BEAR or XBULL value (all three engines)
for lab, vals in (("BEAR", ("29.0", "20.0", "-860.0", "26.0", "-3310.0")), ("XBULL", ("173.0", "-150.0", "2030.0", "-55.0", "43910.0"))):
    es = []
    for e, fl in ((engine0, "float"), (engine20, "_f"), (engine30, "_f")):
        i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
        blk = e[i0:i1]
        for key, val in zip((f'{fl}(LATEST["subs_pct"])', f'{fl}(LATEST["churn_bp"])', f'{fl}(LATEST["gross_margin_bp"])',
                             f'{fl}(LATEST["sac_pct"])', 'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])'),
                            vals):
            assert key in blk, key
            blk = blk.replace(key, val)
        es.append(e[:i0] + blk + e[i1:])
    V[f"every data signal at its {lab} value"] = (facts0, es[0], variant_module(engine2=es[1], engine3=es[2]))
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
