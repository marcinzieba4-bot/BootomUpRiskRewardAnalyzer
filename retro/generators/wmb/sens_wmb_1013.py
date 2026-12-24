#!/usr/bin/env python3
"""How far each WMB 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/wmb/sens_wmb_1013.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_wmb as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("WMB"), load_series("^GSPC")
dates = weekly_dates("2010-01-01", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_wmb with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_wmb_variant")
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
json.dump(base, open(os.path.join(OUT, "main_wmb_1013.json"), "w"), indent=0)
V = {}
NEW = lambda x: x["published"] >= "2010-01-01"
# 1. the releases' ranges after (or including) mark-to-market adjustments used as EPS guides (with the others; the latest wins), on the
# basis of the vintage public at their date
f = copy.deepcopy(facts0)
g2 = [{**{k: g[k] for k in ("fy", "published", "source", "doc", "eps_guide", "quote")}, "basis": b, "basis_quote": g["basis_note"]}
      for g in f["display_guides"] for b in ("B2", "B3", "B3a")]
f["eps_guides"] = sorted(f["eps_guides"] + g2, key=lambda g: (g["published"], g["fy"]))
V["the after-MTM ranges used as EPS guides (latest of either kind)"] = (f, engine0, B)
# 2. no EPS guide used: the last full year's EPS stands on every date (the rollover rule)
f = copy.deepcopy(facts0)
f["eps_guides"] = [g for g in f["eps_guides"] if not (g["fy"] >= 2010)]
V["no EPS guide used: the last full year's EPS"] = (f, engine0, B)
# 3. the Arkoma recast read as no change of basis: the 8-K of 2011-06-01 keeps the FY2010 10-K's figures for 2005-2009 (the B3
# recurring 2008 $2.18 and 2009 $0.90) and the B3 guides stay usable
f = copy.deepcopy(facts0)
vs = f["history_vintages"]
i10 = next(i for i, v in enumerate(vs) if v["published"] == "2011-02-25")
i11 = next(i for i, v in enumerate(vs) if v["published"] == "2011-06-02")
for y in ("2005", "2006", "2007", "2008", "2009"):
    vs[i11]["eps_normalized"][y] = vs[i10]["eps_normalized"][y]
vs[i11]["basis"] = "B3"
for p in f["prints"]:
    if p["basis"] == "B3a":
        p["basis"] = "B3"
V["the Arkoma recast read as no change of basis (B3 figures and guides kept)"] = (f, engine0, B)
# 4. FY2010 kept at the Q4 2010 release's adjusted $1.28 (after mark-to-market adjustments) instead of excluded as a loss
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if "2010" in v.get("eps_excluded", {}):
        v["eps_excluded"].pop("2010")
        v["eps_normalized"]["2010"] = 1.28
for p in f["prints"]:
    a = p.get("fy_actual")
    if a and a.get("excluded"):
        a.pop("excluded")
        a["eps"] = 1.28
V["FY2010 at the after-MTM adjusted $1.28, not excluded"] = (f, engine0, B)
# 5. GAAP EPS throughout the new vintages and full years (the company's recurring and adjusted figures unused); a GAAP loss excluded
f = copy.deepcopy(facts0)
for v in [v for v in f["history_vintages"] if NEW(v)]:
    v["eps_normalized"] = {y: e for y, e in v["eps_gaap"].items() if e > 0 and y not in v.get("eps_excluded", {})}
for p in [p for p in f["prints"] if NEW(p)]:
    a = p.get("fy_actual")
    if a and a["eps"] is not None:
        a["eps"] = a["eps_gaap"]
    for r in (a or {}).get("restates", {}).values():
        r["eps"] = r["eps_gaap"]
V["GAAP EPS throughout"] = (f, engine0, B)
# 6. the WPX Energy spin-off read as a split (Yahoo's adjusted series, every earlier price divided by 1.2267)
mod = variant_module('        px = {d: (tuple(v * yahoo[x["effective"]] for v in hlc) if d < x["effective"] else hlc) for d, hlc in px.items()}\n',
                     '        pass\n')
V["the spin-off read as a split (Yahoo's adjusted prices before 2012-01-03)"] = (facts0, engine0, mod)
# 7. a five-year window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]\n',
                     '    window = [d for d in days if d > minus_years(as_of, 5) and d >= h["pe_window_start"]]\n')
V["a five-year window"] = (facts0, engine0, mod)
# 8./9. every data signal at its BEAR or XBULL value (the n/r segments included)
for lab, vals in (("BEAR", ("-81.0", "-134.0", "-72.0", "-4710.0", "-9060.0")), ("XBULL", ("179.0", "982.0", "385.0", "540.0", "2610.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["mid_pct"])', '_f(LATEST["ep_pct"])', '_f(LATEST["sales_pct"])', '_f(LATEST["opm_bp"])',
                         '_f(LATEST["ptm_bp"])'), vals):
        assert key in blk
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
# 10. the n/r segments (Midstream from Q1 2010, E&P from Q4 2011) at BEAR instead of BASE
e = engine0
i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
blk = e[i0:i1].replace('_f(LATEST["mid_pct"])', '(-999.0 if LATEST["mid_pct"] is None else LATEST["mid_pct"])').replace(
    '_f(LATEST["ep_pct"])', '(-999.0 if LATEST["ep_pct"] is None else LATEST["ep_pct"])')
V["the n/r segment signals at BEAR"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
