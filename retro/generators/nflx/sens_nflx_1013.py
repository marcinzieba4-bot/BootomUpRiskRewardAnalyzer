#!/usr/bin/env python3
"""How far each NFLX 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/nflx/sens_nflx_1013.py <scratch-out>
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
raw, spx = load_series("NFLX"), load_series("^GSPC")
dates = weekly_dates("2010-01-04", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()
os.makedirs(OUT, exist_ok=True)


def variant_module(old=None, new=None, engine2=None):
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
json.dump(base, open(os.path.join(OUT, "main_nflx_1013.json"), "w"), indent=0)
V = {}
# 1. the letters' segment revenue ranges summed into a consolidated next-quarter guide wherever every revenue segment is guided (the
#    Q4 2010 to Q4 2012 letters; from the Q1 2013 letter the DVD segment has no revenue range), against the year-ago quarter
f = copy.deepcopy(facts0)
prints = {p["quarter"]: p for p in f["prints"]}
add = []
for g in f["guides"]:
    if g.get("segments_only") and g.get("segment_lines"):
        rv = [ln for ln in g["segment_lines"] if re.sub(r"^• \| ", "", ln).startswith("Revenue")]
        nseg = sum(1 for ln in g["segment_lines"] if re.match(r"(Domestic|International)( Streaming| DVD)?:?$|Our (domestic|international) guidance", ln))
        if len(rv) < nseg:
            continue
        lo = hi = 0.0
        for ln in rv:
            x = [float(v) for v in re.findall(r"\$?\s?([\d.]+)\s?m(?:illion)?", ln.replace("$", "$ "))][:2]
            assert len(x) == 2, ln
            lo, hi = lo + x[0], hi + x[1]
        qq = g["quarter"]
        ya = prints[f"{qq[:2]} {int(qq[3:]) - 1}"]
        pm = round(ya["raw"]["sales_k"] / 1000, 3)
        add.append({**g, "segments_only": False, "level_stated": True, "level_m": [round(lo, 3), round(hi, 3)], "prior_label": ya["quarter"],
                    "prior_sales_m": pm, "prior_source": ya["source"], "prior_row": ya["rows"]["rev"],
                    "yoy_pct": [round((x / pm - 1) * 100 + 0.0, 1) for x in (lo, hi)], "quote": "summed (test only)"})
print("summed guides:", [(g["quarter"], g["level_m"], g["yoy_pct"]) for g in add], flush=True)
f["guides"] += add
f["guides"].sort(key=lambda g: g["published"])
V["segment revenue ranges summed into a next-quarter guide"] = (f, engine0, B)
# 2. no FY2010 margin step
f = copy.deepcopy(facts0)
for g in f["guides"]:
    g.pop("op_margin_guide", None)
V["no FY2010 operating margin step"] = (f, engine0, B)
# 3. the domestic churn and subscriber acquisition cost of 2011 read as n/r
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["fy"] == 2011:
        for k in ("churn_pct", "churn_prior_pct", "sac_usd", "sac_prior_usd"):
            p["raw"][k] = None
        p.update(churn_pct=None, churn_bp=None, sac_usd=None, sac_pct=None)
V["2011 domestic churn and SAC as n/r"] = (f, engine0, B)
# 4. the Q4 2011 restatement unused (the release's figures stand)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    p.pop("restated", None)
V["Q4 2011 restatement unused"] = (f, engine0, B)
# 5. no EPS guide (the FY2010 ranges unused: the last full year's EPS)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    g.pop("eps_guide", None)
V["no EPS guide used: the last full year's EPS"] = (f, engine0, B)
# 6. a five-year P/E window
V["a five-year P/E window"] = (facts0, engine0, variant_module("if d > minus_years(as_of, 10) and", "if d > minus_years(as_of, 5) and"))
# 7./8. every data signal at its BEAR or XBULL value (both engines)
for lab, vals in (("BEAR", ("29.0", "20.0", "-860.0", "26.0", "-3310.0")), ("XBULL", ("173.0", "-150.0", "2030.0", "-55.0", "43910.0"))):
    es = []
    for e, fl in ((engine0, "float"), (engine20, "_f")):
        i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
        blk = e[i0:i1]
        for key, val in zip((f'{fl}(LATEST["subs_pct"])', f'{fl}(LATEST["churn_bp"])', f'{fl}(LATEST["gross_margin_bp"])',
                             f'{fl}(LATEST["sac_pct"])', 'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])'),
                            vals):
            assert key in blk, key
            blk = blk.replace(key, val)
        es.append(e[:i0] + blk + e[i1:])
    V[f"every data signal at its {lab} value"] = (facts0, es[0], variant_module(engine2=es[1]))
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
