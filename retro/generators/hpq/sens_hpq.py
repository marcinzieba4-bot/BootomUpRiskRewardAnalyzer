#!/usr/bin/env python3
"""How far each HPQ 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/hpq/sens_hpq.py <scratch-out> [variant index ...]
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT, only = sys.argv[1], sys.argv[2:]      # a subset of the variants by index, so they can run in parallel
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_hpq as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("HPQ"), load_series("^GSPC")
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
json.dump(base, open(os.path.join(OUT, "main_hpq.json"), "w"), indent=0)
V = {}
YRS = ("eps_normalized", "revenue_usd_b", "diluted_shares_m")
src = open(B.__file__, encoding="utf-8").read()


def variant(*changes):
    t = src
    for old, new in changes:
        assert t.count(old) == 1, old
        t = t.replace(old, new)
    m = types.ModuleType("build_hpq_variant")
    m.__file__ = B.__file__
    exec(compile(t, B.__file__, "exec"), m.__dict__)
    return m


# the years before the FY2002 loss kept (ten years to each vintage's latest; FY1998-FY2001 on the basis after the 2000 split, before the
# cumulative effect of an accounting change, from the FY2002 and FY2004 10-Ks' five-year tables and statements), FY2002 a gap. Prices
# before June 2000 are of Hewlett-Packard with Agilent, which these earnings leave out: a stress, not a reading
OLD = {1998: (1.26, 39.330, 2125.0), 1999: (1.49, 42.371, 2105.0), 2000: (1.73, 48.870, 2077.0), 2001: (0.35, 45.226, 1974.0)}
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    first = max(1998, max(int(y) for y in v["eps_normalized"]) - 9)
    for y, x in OLD.items():
        if y >= first:
            for k, val in zip(YRS, x):
                v[k][str(y)] = val
    v["pe_window_start"] = f"{first - 1}-11-01"
GAP = ('window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]',
       'window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"] and fy(d) in eps]')
SPLIT = ("assert window[0] > max(YAHOO_SPLITS)", "assert True or window[0] > max(YAHOO_SPLITS)")
V["FY2002 leaves only itself (FY1998-FY2001 kept)"] = (f, engine0, variant(GAP, SPLIT))
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for k in YRS:
        v[k].pop("2005")
V["FY2005 excluded too (its days leave the window)"] = (f, engine0, variant(GAP))
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for k in YRS:
        v[k].pop("2003")
    v["pe_window_start"] = "2003-11-01"
V["history and window from FY2004"] = (f, engine0, B)
# the releases' non-GAAP EPS where the releases read print it (FY2006-FY2009), and the non-GAAP ranges beside each GAAP range
f = copy.deepcopy(facts0)
NG = {"2006": 2.38, "2007": 2.93, "2008": 3.62, "2009": 3.85}
RNG = {(3.12, 3.17): (3.32, 3.37), (3.26, 3.30): (3.50, 3.54), (3.30, 3.34): (3.54, 3.58), (3.38, 3.53): (3.88, 4.03), (3.19, 3.31): (3.76, 3.88),
       (3.02, 3.16): (3.76, 3.88), (3.09, 3.09): (3.82, 3.82), (3.60, 3.70): (4.20, 4.30), (3.65, 3.75): (4.25, 4.35)}
for v in f["history_vintages"]:
    v["eps_normalized"].update({y: x for y, x in NG.items() if y in v["eps_normalized"]})
for p in f["prints"]:
    if "fy_actual" in p:
        p["fy_actual"]["eps_normalized"] = NG[str(p["fy_actual"]["fy"])]
for g in f["fy_guides"]:
    g["eps_range"] = list(RNG[tuple(g["eps_range"])])
V["the releases' non-GAAP EPS from FY2006 on, and their ranges"] = (f, engine0, B)
f = copy.deepcopy(facts0)
f["fy_guides"] = []
V["no EPS guide used: the last full year's EPS stands"] = (f, engine0, B)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    for k in ("fx_points", "fx_quote", "lc_stated_pct", "lc_quote"):
        g.pop(k, None)
    g["yoy_pct"] = list(g["reported_pct"])
V["revenue guides as reported, currency left in"] = (f, engine0, B)
f = copy.deepcopy(facts0)
f["guides"] = []
V["no revenue guide used: the latest quarter's growth"] = (f, engine0, B)
f = copy.deepcopy(facts0)
pre = {"2008-05-13", "2008-11-18", "2009-11-12"}
f["guides"] = [g for g in f["guides"] if g["published"] not in pre]
f["fy_guides"] = [g for g in f["fy_guides"] if g["published"] not in pre]
V["the three preliminary-results 8-Ks unused"] = (f, engine0, B)
V["the new year's EPS range from the preliminary Q4 8-Ks on"] = (facts0, engine0, variant(
    ('fyg = [g for g in fy_guides if g["fy"] == cur_fy]',
     'fyg = [g for g in fy_guides if g["fy"] == cur_fy or (g["fy"] == cur_fy + 1 and any(x["published"] in ("2008-11-18", "2009-11-12") and '
     'x["fy"] == g["fy"] for x in fy_guides) and nq0 == 3)]'),
    ("    # ── current-FY EPS: the midpoint", "    nq0 = nq\n    # ── current-FY EPS: the midpoint")))
b_ = "BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0"
assert engine0.count(b_) == 1
V["no net buyback in BASE"] = (facts0, engine0.replace(b_, "BUYBACK           = 0.0"), B)
# every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-25.0", "-450.0", "20.0", "22.0", "-320.0")), ("XBULL", ("29.0", "90.0", "-10.0", "-24.0", "580.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('float(LATEST["sales_pct"])', 'float(LATEST["gross_margin_bp"])', 'float(LATEST["opex_gap_pp"])',
                         'float(LATEST["inventory_gap_pp"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])'), vals):
        assert blk.count(key) == 1, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
old = "window = [d for d in days if d > minus_years(as_of, 10) and"
V["a five-year P/E window"] = (facts0, engine0, variant((old, old.replace("10)", "5)"))))
V["a three-year P/E window"] = (facts0, engine0, variant((old, old.replace("10)", "3)"))))
V = {k: x for i, (k, x) in enumerate(V.items()) if not only or str(i) in only}
for name, (f, e, mod) in V.items():
    r = classify_all(f, e, "v" + "".join(only), mod)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
