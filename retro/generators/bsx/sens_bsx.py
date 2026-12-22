#!/usr/bin/env python3
"""How far each BSX 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/bsx/sens_bsx.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_bsx as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("BSX"), load_series("^GSPC")
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_bsx with one passage of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_bsx_variant")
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
json.dump(base, open(os.path.join(OUT, "main_bsx.json"), "w"), indent=0)
V = {}
# 1. GAAP throughout (purchased research and development read as recurring, the LLY reading): 2002-2004 at GAAP, 2005 distorted by
#    the AAPL FY2002 test ($894M of after-tax special charges against $628M of net income) and, as the later years are losses, out by
#    its own days only (the MU FY2006 note)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["eps_normalized"] = {y: v["eps_gaap"][y] for y in ("2002", "2003", "2004")}
    v["eps_excluded"] = {"2005": "distorted", **v["eps_excluded"]}
V["GAAP throughout (2005 excluded by the AAPL test)"] = (f, engine0, B)
# 2. the company's adjusted EPS throughout (amortization and stock compensation read as one-offs): 2006 $1.12 (Q4 2006 release), 2007
#    $0.77 (Q4 2007 release), 2008 $0.81 (Q4 2008 release), and the FY2009 adjusted guides as current-year EPS
f = copy.deepcopy(facts0)
adj = {"2006": 1.12, "2007": 0.77, "2008": 0.81}
for v in f["history_vintages"]:
    for y in list(v["eps_excluded"]):
        v["eps_normalized"][y] = adj[y]
    v["eps_excluded"] = {}
for p in f["prints"]:
    if p.get("fy_actual"):
        p["fy_actual"]["eps_normalized"] = adj[str(p["fy_actual"]["fy"])]
for g in f["guides"]:
    g["eps_guide"] = list(g["eps_adj"])
mod2 = variant_module('            assert a["eps_normalized"] is None, (as_of, "every Q4 print of 2007-2008 reports a loss year")\n'
                      '            h.update(eps_excluded={**h.get("eps_excluded", {}), y: a["excluded_note"]},\n',
                      '            h.update(eps_normalized={**h["eps_normalized"], y: a["eps_normalized"]},\n')
V["adjusted EPS throughout (amortization as a one-off)"] = (f, engine0, mod2)
# 3. no next-quarter guide: BASE on the latest quarter's constant-currency growth
mod = variant_module('    qg = latest["q_guide"]\n', '    qg = {**latest["q_guide"], "lc_range": [latest["lc_pct"]] * 2, "lc_quote": "CONTROL"}\n')
V["BASE on the latest quarter's constant-currency growth"] = (facts0, engine0, mod)
# 4. the Q2 2009 guide by the dollar level rule (its stated constant-currency range unused)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    p["q_guide"].pop("lc_range", None)
V["Q2 2009 guide on the dollar level rule"] = (f, engine0, B)
# 5. no net buyback term (the Guidant shares not read as dilution)
e = engine0.replace("BUYBACK           = _cagr(SHARES_HIST[max(SHARES_HIST)], SHARES_HIST[min(SHARES_HIST)], max(SHARES_HIST) - min(SHARES_HIST))",
                    "BUYBACK           = 0.0")
assert e != engine0
V["no net buyback term"] = (facts0, e, B)
# 6./7. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-29.0", "-17.0", "-31.0", "-1190.0", "-11470.0")), ("XBULL", ("82.0", "37.0", "62.0", "470.0", "3210.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["us_pct"])', '_f(LATEST["intl_pct"])', 'float(LATEST["sales_pct"])',
                         'float(LATEST["gross_margin_bp"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["pretax_margin_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
# 8. the restating 8-Ks unused (the prints as first released)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    p.pop("restated", None)
V["the restating 8-Ks unused"] = (f, engine0, B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
