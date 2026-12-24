#!/usr/bin/env python3
"""How far each CSCO 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/csco/sens_csco.py <scratch-out> [variant index ...]
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT, only = sys.argv[1], sys.argv[2:]      # a subset of the variants by index, so they can run in parallel
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_csco as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("CSCO"), load_series("^GSPC")
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()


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


base = classify_all(facts0, engine0, "main" + "".join(only))
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers)
json.dump(base, open(os.path.join(OUT, "main_csco.json"), "w"), indent=0)
V = {}
YRS = ("eps_normalized", "revenue_usd_b", "diluted_shares_m")
# 0./1. the years before the FY2001 loss kept (ten years to each vintage's latest; FY1998-FY2000 on the basis after the 2000 split, from
#       the FY2001 and FY2003 10-Ks' five-year tables), FY2001 a gap ('ex-FY01'), or at the FY2001 annual report's pro forma $0.41
OLD = {1998: (0.20, 8.489, 6658.0), 1999: (0.29, 12.173, 7062.0), 2000: (0.36, 18.928, 7438.0), 2001: (0.41, 22.293, 7544.0)}
for name, last in (("FY2001 leaves only itself (FY1998-FY2000 kept, ten years ex-FY01)", 2000), ("FY2001 at its pro forma $0.41 (ten years)", 2001)):
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        top = max(int(y) for y in v["eps_normalized"])
        first = max(1998, top - 9)
        for y, x in OLD.items():
            if y >= first:
                for k, val in zip(YRS, x):
                    if k != "eps_normalized" or y <= last:
                        v[k][str(y)] = val
        if last == 2000:
            v["eps_excluded"]["2001"] = "a loss"
        v["pe_window_start"] = (B.fiscal_year_end(first - 1) + B.dt.timedelta(1)).isoformat()
    V[name] = (f, engine0, B)
# 2. FY2002 left out too (its $858M write-down of quoted investments; the year fails the test, so this is a stress, not a reading)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for k in YRS:
        v[k].pop("2002")
    v["pe_window_start"] = "2002-07-28"
V["FY2002 left out: history and window from FY2003"] = (f, engine0, B)
# 3. FY2004 after the cumulative effect of the accounting change
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["eps_normalized"]["2004"] = 0.62
V["FY2004 at $0.62, after the cumulative effect"] = (f, engine0, B)
# 4. the share-based compensation seam: FY2006-FY2009 at the releases' non-GAAP EPS (which also removes amortization), FY2002-FY2005 GAAP
f = copy.deepcopy(facts0)
NG = {"2006": 1.10, "2007": 1.34, "2008": 1.56, "2009": 1.35}
for v in f["history_vintages"]:
    v["eps_normalized"].update({y: x for y, x in NG.items() if y in v["eps_normalized"]})
for p in f["prints"]:
    if "fy_actual" in p:
        p["fy_actual"]["eps_normalized"] = NG[str(p["fy_actual"]["fy"])]
V["FY2006-FY2009 at the releases' non-GAAP EPS"] = (f, engine0, B)
src = open(B.__file__, encoding="utf-8").read()


def variant(old, new):
    assert src.count(old) == 1, old
    m = types.ModuleType("build_csco_variant")
    m.__file__ = B.__file__
    exec(compile(src.replace(old, new), B.__file__, "exec"), m.__dict__)
    return m


# 5. the 10-Qs' words on a revenue decline read as a 0% guide where the latest quarter still grew
V["the 10-Qs' words read as a 0% guide when the latest quarter grew"] = (facts0, engine0, variant(
    'fwd = [latest["sales_pct"]] * 2', 'fwd = [min(latest["sales_pct"], 0.0) if w else latest["sales_pct"]] * 2'))
# 6./7. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-48.0", "-2840.0", "37.0", "69.0", "-5200.0")), ("XBULL", ("55.0", "1380.0", "-9.0", "-33.0", "2440.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('float(LATEST["sales_pct"])', 'float(LATEST["gross_margin_bp"])', 'float(LATEST["opex_gap_pp"])',
                         'float(LATEST["inventory_gap_pp"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])'), vals):
        assert blk.count(key) == 1, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
# 8. a five-year P/E window
old = "window = [d for d in days if d > minus_years(as_of, 10) and"
V["a five-year P/E window"] = (facts0, engine0, variant(old, old.replace("10)", "5)")))
V = {k: x for i, (k, x) in enumerate(V.items()) if not only or str(i) in only}
for name, (f, e, mod) in V.items():
    r = classify_all(f, e, "v" + "".join(only), mod)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
