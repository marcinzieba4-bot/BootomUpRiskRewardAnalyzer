#!/usr/bin/env python3
"""How far each XEL 2014-2017 judgement call moves the classes: rebuild the 208 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/xel/sens_xel_1417.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_xel as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("XEL"), load_series("^GSPC")
dates = weekly_dates("2014-01-06", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 208
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_xel with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_xel_variant")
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
cnt, tiers, by_year = {}, {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
    by_year.setdefault(d[:4], {}).setdefault(base[d][0], 0)
    by_year[d[:4]][base[d][0]] += 1
print("main:", cnt, tiers)
print("by year:", by_year)
json.dump(base, open(os.path.join(OUT, "main_xel_1417.json"), "w"), indent=0)
V = {}
NEW = lambda v: v["published"] >= "2014-01-01"
# 1. no EPS guide used: the last full year's EPS on every date
f = copy.deepcopy(facts0)
f["eps_guides"] = []
V["no EPS guide used: the last full year's EPS"] = (f, engine0, B)
# 2. GAAP for 2013 and 2015 ($1.91, $1.94) instead of the company's ongoing figures
GAAP = {"2013": 1.91, "2015": 1.94}
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for y, e in GAAP.items():
        if y in v["eps_normalized"]:
            v["eps_normalized"][y] = e
for p in f["prints"]:
    a = p.get("fy_actual")
    if a and str(a["fy"]) in GAAP:
        a["eps_normalized"] = GAAP[str(a["fy"])]
V["GAAP for 2013 and 2015 ($1.91, $1.94)"] = (f, engine0, B)
# 3. the 2014-2017 prints' EPS at GAAP (the release's diluted EPS) instead of the ongoing figures where reconciled
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["published"] >= "2014-01-01" and "ongoing" in p["eps_note"]:
        e0, e1 = (float(x.strip("$()")) for x in p["eps_note"].split("GAAP ")[1].split(" on net")[0].split(" vs "))
        p["raw"].update(eps_q=e0, eps_q_prior=e1)
        p.update(B.derived(p["raw"]))
V["the 2014-2017 prints' EPS at GAAP"] = (f, engine0, B)
# 4. the narrowed ranges unused (each year's first range stands all year)
f = copy.deepcopy(facts0)
seen = set()
keep = []
for g in f["eps_guides"]:
    if g["published"] >= "2013-10-01" and g["fy"] in seen and g["eps_guide"] != [x for x in keep if x["fy"] == g["fy"]][-1]["eps_guide"]:
        continue
    seen.add(g["fy"])
    keep.append(g)
f["eps_guides"] = keep
V["the narrowed ranges unused (the first range stands)"] = (f, engine0, B)
# 6./7. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-1.0", "-44.0", "-2180.0", "-410.0", "-54.0")), ("XBULL", ("6.0", "19.0", "1000.0", "240.0", "75.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["rse_pct"])', '_f(LATEST["sales_pct"])', '_f(LATEST["opm_bp"])', '_f(LATEST["nm_bp"])',
                         '_f(LATEST["eps_pct"])'), vals):
        assert key in blk
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
# 8. a five-year P/E window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]\n',
                     '    window = [d for d in days if d > minus_years(as_of, 5) and d >= h["pe_window_start"]]\n')
V["a five-year P/E window"] = (facts0, engine0, mod)
# 9. the Q4 prints' full years unused before the 10-Ks (the vintages only)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["published"] >= "2014-01-01":
        p.pop("fy_actual", None)
mod9 = variant_module('        assert p["q"] != 4 or p["fy"] in reported(h), (as_of, p["quarter"], "a Q4 print ahead of its 10-K needs full-year actuals")\n',
                      '        pass\n')
V["the Q4 prints' full years unused (the 10-Ks only)"] = (f, engine0, mod9)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
