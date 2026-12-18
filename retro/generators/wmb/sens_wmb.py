#!/usr/bin/env python3
"""How far each WMB 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/wmb/sens_wmb.py <scratch-out>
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
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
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
json.dump(base, open(os.path.join(OUT, "main_wmb.json"), "w"), indent=0)
V = {}
# 1. FY2004 kept at GAAP on each vintage's basis ($0.28; $0.22 on the Venezuela basis): the history and the P/E window from 2004-01-01
f = copy.deepcopy(facts0)
I6_2004 = {"WB10": (0.28, 8.4075), "WB11": (0.28, 8.408), "WB12": (0.28, 8.343), "WB13": (0.28, 8.343), "WB14": (0.22, 8.194)}
for v in f["history_vintages"]:
    key = next(s for s in v["sources"] if s in I6_2004)
    e, r = I6_2004[key]
    v["eps_normalized"] = {"2004": e, **v["eps_normalized"]}
    v["eps_gaap"] = {"2004": e, **v["eps_gaap"]}
    v["revenue_usd_b"] = {"2004": r, **v["revenue_usd_b"]}
    v["diluted_shares_m"] = {"2004": 535.611, **v["diluted_shares_m"]}
    v["fiscal_year_ends"] = {"2004": "2004-12-31", **v["fiscal_year_ends"]}
    v["pe_window_start"] = "2004-01-01"
    v["eps_first_excluded"] = {k: t for k, t in v["eps_first_excluded"].items() if k != "2004"}
V["FY2004 kept at GAAP: history and window from 2004-01-01"] = (f, engine0, B)
# 2. no recurring EPS guide: the last full year's EPS stands on every date (the rollover rule; the 8-Ks' 'Recurring EPS' unused)
f = copy.deepcopy(facts0)
f["eps_guides"] = []
V["no EPS guide used: the last full year's EPS"] = (f, engine0, B)
# 3. the releases' ranges after mark-to-market adjustments used as the EPS guide (with the recurring ones; the latest wins)
f = copy.deepcopy(facts0)
g2 = [{**{k: g[k] for k in ("fy", "published", "source", "doc", "eps_guide", "quote")}, "basis": b, "basis_quote": g["basis_note"]}
      for g in f["display_guides"] for b in ("B2", "B3")]
f["eps_guides"] = sorted(f["eps_guides"] + g2, key=lambda g: (g["published"], g["fy"]))
V["the after-MTM ranges used as EPS guides (latest of either kind)"] = (f, engine0, B)
# 4. GAAP EPS throughout (the company's recurring figures unused), the Q4 prints' full years at GAAP
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["eps_normalized"] = dict(v["eps_gaap"])
for p in f["prints"]:
    if "fy_actual" in p:
        p["fy_actual"]["eps"] = p["fy_actual"]["eps_gaap"]
V["GAAP EPS throughout"] = (f, engine0, B)
# 5. the Venezuela-basis vintage keeps the earlier basis's recurring figures (2006 $0.89, 2007 $1.44) instead of its own GAAP
f = copy.deepcopy(facts0)
f["history_vintages"][-1]["eps_normalized"].update({"2006": 0.89, "2007": 1.44})
V["the 8-K of 2009-08-27 keeping 2006 $0.89 and 2007 $1.44"] = (f, engine0, B)
# 6. BASE on the latest quarter's Midstream segment profit growth instead of revenue growth as reported
mod = variant_module('    fwd = [latest["sales_pct"]] * 2\n', '    fwd = [latest["mid_pct"]] * 2\n')
V["BASE on the latest quarter's Midstream segment profit growth"] = (facts0, engine0, mod)
# 7./8. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-81.0", "-134.0", "-72.0", "-4710.0", "-9060.0")), ("XBULL", ("179.0", "982.0", "385.0", "540.0", "2610.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["mid_pct"])', '_f(LATEST["ep_pct"])', '_f(LATEST["sales_pct"])', '_f(LATEST["opm_bp"])',
                         '_f(LATEST["ptm_bp"])'), vals):
        assert key in blk
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
