#!/usr/bin/env python3
"""How far each ABT 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/abt/sens_abt_1821.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_abt as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("ABT"), load_series("^GSPC")
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(*pairs):
    """A copy of build_abt with passages of its source replaced (the module on disk is untouched): variant_module(old, new, ...)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in zip(pairs[::2], pairs[1::2]):
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_abt_variant")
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
print("main:", cnt, tiers)
json.dump(base, open(os.path.join(OUT, "main_abt_1821.json"), "w"), indent=0)
V = {}
NEW = lambda x: x["published"] >= "2018-01-01"
V17 = next(v for v in facts0["history_vintages"] if v["fy_label"] == "FY17")
NOCUT = ("        if y < max(reported(h)):\n            # (ABT 2018-2021)", "        if False:\n            # (ABT 2018-2021)")
# 1. 2017 kept at GAAP $0.20 (2016 then takes the years before it: the history from 2017)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if NEW(v):
        v["eps_normalized"]["2017"] = 0.20
        v["revenue_usd_b"].setdefault("2017", V17["revenue_usd_b"]["2017"]); v["diluted_shares_m"].setdefault("2017", V17["diluted_shares_m"]["2017"])
        v["eps_excluded"] = {k: t for k, t in v.get("eps_excluded", {}).items() if k != "2017"}
        if v["fy_label"] != "FY17":
            v["eps_first_excluded"] = {"2016": "control"}
            v["pe_window_start"] = "2017-01-01"
        for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
            v[k] = dict(sorted(v[k].items()))
for p in f["prints"]:
    if p.get("fy_actual", {}).get("excluded") and NEW(p):
        p["fy_actual"].pop("excluded")
V["2017 kept at GAAP $0.20"] = (f, engine0, B)
# 2. 2016 and 2017 as gaps only (the history keeps 2013-2015, the window runs from 2013 less their days)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if NEW(v) and v["fy_label"] != "FY17":
        for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
            v[k] = dict(sorted({**{y: x for y, x in V17[k].items() if y in ("2013", "2014", "2015", "2016", "2017") and
                                   (k != "eps_normalized" or y in V17["eps_normalized"])}, **v[k]}.items()))
        v["eps_excluded"] = dict(V17["eps_excluded"]); v["eps_first_excluded"] = dict(V17["eps_first_excluded"])
        v["pe_window_start"] = "2013-01-01"
V["2016 and 2017 as gaps only"] = (f, engine0, variant_module(*NOCUT))
# 3. the adjusted basis (the company's EPS excluding specified items, from each Q4 release, and the adjusted ranges)
ADJ = {"2013": 1.64, "2014": 1.98, "2015": 2.15, "2016": 2.20, "2017": 2.50, "2018": 2.88, "2019": 3.24, "2020": 3.65}
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if NEW(v):
        for k in ("revenue_usd_b", "diluted_shares_m"):
            v[k] = dict(sorted({**{y: x for y, x in V17[k].items()}, **v[k]}.items()))
        v["eps_normalized"] = {y: ADJ[y] for y in v["revenue_usd_b"]}
        v.pop("eps_excluded", None)
        v["eps_first_excluded"] = dict(V17["eps_first_excluded"]); v["pe_window_start"] = "2013-01-01"
for p in f["prints"]:
    a = p.get("fy_actual")
    if a and NEW(p):
        a["eps_normalized"] = ADJ[str(a["fy"])]
        a.pop("excluded", None)
for g in f["guides"]:
    if NEW(g) and g.get("eps_adj"):
        g["eps_guide"] = list(g["eps_adj"])
V["the adjusted basis (history and guides)"] = (f, engine0, B)
# 4. the adjusted ranges alone as current-year EPS (history GAAP)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if NEW(g) and g.get("eps_adj"):
        g["eps_guide"] = list(g["eps_adj"])
V["adjusted guides as current-year EPS (history GAAP)"] = (f, engine0, B)
# 5. the organic sales growth guides unused (BASE the latest quarter's growth)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    g.pop("rev_guide", None)
V["the organic sales guides unused"] = (f, engine0, B)
# 6. the 2020 suspension not read (the Q4 2019 guides stand)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    g.pop("withdrawn", None)
V["the 2020 suspension not read"] = (f, engine0, B)
# 7. the 'at least' bounds read as points
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g.get("eps_bound"):
        x = float(g["eps_bound"].split("at least $")[1][:4]); g["eps_guide"] = [x, x]
V["the 'at least' bounds as points"] = (f, engine0, B)
# 8. BASE on reported sales growth (exchange and, in 2018, Alere in)
mod = variant_module('    g_now = latest["lc_pct"]\n', '    g_now = latest["sales_pct"]\n')
V["BASE on reported sales growth (quarters)"] = (facts0, engine0, mod)
# 8. a five-year P/E window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10)', '    window = [d for d in days if d > minus_years(as_of, 5)')
V["a five-year P/E window"] = (facts0, engine0, mod)
# 7./8. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-20.0", "-6.0", "-7.0", "-460.0", "-3260.0")), ("XBULL", ("17.0", "21.0", "18.0", "400.0", "920.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["us_pct"])', '_f(LATEST["intl_pct"])', 'float(LATEST["sales_pct"])',
                         'float(LATEST["gross_margin_bp"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["pretax_margin_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
