#!/usr/bin/env python3
"""How far each ADBE 2014-2017 judgement call moves the classes: rebuild the 208 built dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/adbe/sens_adbe_1417.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_adbe as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("ADBE"), load_series("^GSPC")
dates = sorted(d for d in os.listdir(B.OUT) if "2014-01-01" <= d <= "2017-12-31")
assert len(dates) == 208
tax = T.load_taxonomy()
SRC = open(B.__file__, encoding="utf-8").read()


def variant_module(*pairs):
    """A copy of build_adbe with passages of its source replaced (the module on disk is untouched)."""
    src = SRC
    for old, new in pairs:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_adbe_variant")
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
print("main:", cnt, tiers, flush=True)
json.dump(base, open(os.path.join(OUT, "main_adbe_1417.json"), "w"), indent=0)
NEW = lambda g: g["published"] >= "2014-01-01"
V = {}
# 1. no restatement: the Q4 FY14 print as the release published it on every date (the FY2014 10-K's revision unused)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    p.pop("restated", None)
V["the Q4 FY14 print unrevised (the 10-K's restatement unused)"] = (f, engine0, B)
# 2. every fiscal-year EPS target of the range unused (FY2014's ~$0.27 of the Q4 FY13 release and FY2017's ~$2.85): the last full year's EPS
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g["fy"] in (2014, 2017):
        g.pop("eps_guide", None)
V["no fiscal-year EPS target (FY2014's and FY2017's points unused)"] = (f, engine0, B)
# 3. FY2014's point dropped from the Q1 FY14 release on (the website targets read as superseding it)
V["FY2014's point only to the Q1 FY14 print"] = (facts0, engine0, variant_module(
    ('    ge = stated("eps_guide")\n',
     '    ge = stated("eps_guide")\n    if ge and ge["fy"] == 2014 and as_of >= "2014-03-19":\n        ge = None\n')))
# 4. the Q4 FY16 exhibit 99.2 unused (no filed target in the whole range)
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if g.get("doc") != "Q4 FY16 release (exhibit 99.2)"]
V["the Q4 FY16 exhibit 99.2 targets unused"] = (f, engine0, B)
# 5. the unfiled-target weeks at 0% BASE (the outlook neither up nor down) instead of the latest quarter's growth
V["the unfiled-target weeks at 0% BASE"] = (facts0, engine0, variant_module(
    ('        fwd = [latest["sales_pct"]] * 2\n',
     '        fwd = [0.0, 0.0] if [g for g in facts["guides"] if g["published"] <= as_of and g.get("quarter") == next_q\n'
     '                             and g.get("outlook_elsewhere")] else [latest["sales_pct"]] * 2\n')))
# 6. a five-year P/E window
V["a five-year P/E window"] = (facts0, engine0, variant_module(
    ("    window = [d for d in days if d > minus_years(as_of, 10)]\n",
     "    window = [d for d in days if d > minus_years(as_of, 5)]\n")))
# 7./8. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-25.0", "-49.0", "-1240.0", "29.0", "-3440.0")), ("XBULL", ("31.0", "141.0", "410.0", "-12.0", "1160.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('float(LATEST["sales_pct"])', 'float(LATEST["deferred_pct"])', 'float(LATEST["gross_margin_bp"])',
                         'float(LATEST["opex_gap_pp"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
