#!/usr/bin/env python3
"""How far each AMD 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/amd/sens_amd_1013.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types  # noqa: E401
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_amd as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("AMD"), load_series("^GSPC")
dates = weekly_dates("2010-01-04", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_amd with one passage of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_amd_variant")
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
print("main:", cnt, tiers, flush=True)
json.dump(base, open(os.path.join(OUT, "main_amd_1013.json"), "w"), indent=0)
V = {}
P = {p["quarter"]: i for i, p in enumerate(facts0["prints"])}
VI = {v["published"]: i for i, v in enumerate(facts0["history_vintages"])}
# 1. FY2010 kept at GAAP $0.64: the $462M share of GLOBALFOUNDRIES' results read as a listed one-off, so its listed items net to $172M
#    of benefits against $299M without them (neither test met)
f = copy.deepcopy(facts0)
f["prints"][P["Q4 2010"]]["fy_actual"]["eps_normalized"] = 0.64
for v in f["history_vintages"]:
    if v["published"] >= "2011-02-22":
        v["eps_normalized"]["2010"] = 0.64
        v["eps_normalized"] = dict(sorted(v["eps_normalized"].items()))
        v["eps_excluded"].pop("2010")
V["FY2010 kept at GAAP $0.64 (the GLOBALFOUNDRIES share a listed item)"] = (f, engine0, B)
# 2. FY2011 excluded: the $492M dilution gain alone exceeds the $3M of continuing income without it (charges not netted)
f = copy.deepcopy(facts0)
f["prints"][P["Q4 2011"]]["fy_actual"]["eps_normalized"] = None
f["prints"][P["Q4 2011"]]["fy_actual"]["excluded_note"] = "distorted by the dilution gain (sensitivity)"
for v in f["history_vintages"]:
    if v["published"] >= "2012-02-24":
        v["eps_normalized"].pop("2011")
        v["eps_excluded"]["2011"] = "distorted by the dilution gain (sensitivity)"
        v["eps_excluded"] = dict(sorted(v["eps_excluded"].items()))
V["FY2011 excluded on the dilution gain alone"] = (f, engine0, B)
# 3. FY2009 kept at GAAP $0.45 (the Intel settlement in)
f = copy.deepcopy(facts0)
f["prints"][P["Q4 2009"]]["fy_actual"]["eps_normalized"] = 0.45
for v in f["history_vintages"]:
    if v["published"] >= "2010-02-22":
        v["eps_normalized"]["2009"] = 0.45
        v["eps_normalized"] = dict(sorted(v["eps_normalized"].items()))
        v["eps_excluded"].pop("2009")
V["FY2009 kept at GAAP $0.45"] = (f, engine0, B)
# 4. the literal PFE 2003 reading once FY2011 returns: the gap years take FY2004-FY2005 with them, so the history is FY2011 alone
#    and the window starts after FY2010 ended (2010-12-26)
mod4 = variant_module(
    '    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}   # reported history only: the rules use this',
    '    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}   # reported history only: the rules use this\n'
    '    if 2011 in eps_hist:\n'
    '        eps_hist = {y: v for y, v in eps_hist.items() if y >= 2011}\n'
    '        h["pe_window_start"] = "2010-12-26"')
V["FY2004-FY2005 taken out with the gap years once FY2011 returns"] = (facts0, engine0, mod4)
# 5. no numeric guide (the latest quarter's revenue growth on every date)
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if "words" in g or g["published"] < "2010-01-01"]
V["no numeric guide in 2010-2013"] = (f, engine0, B)
# 6. the preliminary-results estimates (2011-01-10, 2012-10-11) not read as guides
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if not (g.get("estimate_after_end") and g["published"] >= "2010-01-01")]
V["the 2011 and 2012 preliminary estimates not guides"] = (f, engine0, B)
# 7. 'approximately flat' (the Q3 2010 release) read as words
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if not (g["published"] == "2010-10-15" and "seq_pct" in g)]
V["'approximately flat' as words"] = (f, engine0, B)
# 8. a five-year P/E window
mod8 = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and',
                      '    window = [d for d in days if d > minus_years(as_of, 5) and')
V["a five-year P/E window"] = (facts0, engine0, mod8)
# 9./10. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-76.0", "-2830.0", "89.0", "220.0", "-8630.0")), ("XBULL", ("63.0", "1460.0", "-57.0", "-72.0", "3880.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('float(LATEST["sales_pct"])', 'float(LATEST["gross_margin_bp"])', 'float(LATEST["opex_gap_pp"])',
                         'float(LATEST["inventory_gap_pp"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    try:
        r = classify_all(f, e, "v", m)
    except (AssertionError, SystemExit) as x:
        print(f"{name}: cannot build ({x})", flush=True)
        continue
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
