#!/usr/bin/env python3
"""How far each IBE 2014-2017 judgement call moves the classes: rebuild the 208 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/ibe/sens_ibe_1417.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_ibe as B  # noqa: E402
import retro_tool as T  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
dates = B.weekly_dates("2014-01-06", "2017-12-31", sorted(B.trading_days(B.SYMBOL)), facts0["prints"])
assert len(dates) == 208
tax = T.load_taxonomy()


def variant_module(pairs):
    """A copy of build_ibe with lines of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in pairs:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_ibe_variant")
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
V = []
# (1) FY2013 excluded (the mirror test read gross: the +1.535 revaluation and +49 tax items against the year without them), as the
#     latest year and then a gap, its days out of the window (the NKE FY2018 encoding)
V.append(("FY2013 excluded (the mirror test on the gross benefits)", facts0, engine0, variant_module([
    ('    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}',
     '    eps_hist = {int(k): v for k, v in h["eps_normalized"].items() if k != "2013"}'),
    ("    window = [d for d in days if d > minus_years(as_of, 10) and d >= first_day]",
     "    window = [d for d in days if d > minus_years(as_of, 10) and d >= first_day and not d.startswith('2013')]")])))
# (2) the company's recurring net profit ('Beneficio Neto Recurrente') for 2013-2016, EPS scaled by recurring over reported
REC = {"2013": 2174.4 / 2571.8, "2014": 2112.9 / 2326.5, "2015": 2261.4 / 2421.6, "2016": 2531.7 / 2705.0}
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for y, r in REC.items():
        if y in v["eps_normalized"]:
            v["eps_normalized"][y] = round(v["eps_normalized"][y] * r, 4)
for p in f["prints"]:
    a = p.get("fy_actual")
    if a and str(a["fy"]) in REC:
        a["eps_normalized"] = round(a["eps_normalized"] * REC[str(a["fy"])], 4)
V.append(("2013-2016 EPS at the recurring net profit", f, engine0, B))
f = copy.deepcopy(facts0)                       # (3) the Investor Day 2014's 2014 net profit point unused
f["eps_guides"] = [g for g in f["eps_guides"] if g["kind"] != "np_point"]
V.append(("the 2014 net profit point (≈2.300) unused", f, engine0, B))
f = copy.deepcopy(facts0)                       # (4) the Q1 2016 ~5% unused
f["eps_guides"] = [g for g in f["eps_guides"] if g["kind"] != "np_growth_point"]
V.append(("the 2016 ~5% unused", f, engine0, B))
f = copy.deepcopy(facts0)                       # (5) the H1 2016 bound not read (the ~5% stands to the Q4 2016 print)
f["eps_guides"] = [g for g in f["eps_guides"] if not (g["kind"] == "bound" and g["fy"] == 2016)]
V.append(("the H1 2016 bound unread (the ~5% stands)", f, engine0, B))
f = copy.deepcopy(facts0)                       # (6) the history not cut to ten years (every year from 2004 kept)
v13 = [v for v in f["history_vintages"] if v["source"] == "IB57"][0]
for v in f["history_vintages"]:
    if v["source"] in ("IB64", "IB74", "IB84"):
        for k in ("eps_normalized", "eps_published", "revenue_eur_b", "diluted_shares_m", "shares_published", "net_profit_m", "eps_source"):
            v[k] = {**{y: x for y, x in v13[k].items() if y not in v[k]}, **v[k]}
V.append(("the history not cut to ten years (from 2004)", f, engine0,
          variant_module([("    while len(h[\"eps_normalized\"]) > 10:", "    while len(h[\"eps_normalized\"]) > 99:")])))
eng = engine0.replace("BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0",
                      "BUYBACK           = 0.0")
assert eng != engine0
V.append(("no net share change in BASE", facts0, eng, B))
V.append(("a five-year P/E window", facts0, engine0,
          variant_module([("window = [d for d in days if d > minus_years(as_of, 10) and d >= first_day]",
                           "window = [d for d in days if d > minus_years(as_of, 5) and d >= first_day]")])))
for lab, vals in (("BEAR", ("-26.0", "7.0", "-770.0", "-720.0", "13.0")), ("XBULL", ("35.0", "17.0", "480.0", "500.0", "20.0"))):
    e = engine0                                  # every data signal at its BEAR or XBULL value
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["sales_pct"])', '_f(LATEST["gm_pct"])', '_f(LATEST["opm_bp"])', '_f(LATEST["ptm_bp"])',
                         '_f(LATEST["np_pct"])'), vals):
        assert key in blk
        blk = blk.replace(key, val)
    V.append((f"every data signal at its {lab} value", facts0, e[:i0] + blk + e[i1:], B))
for name, f, eng, mod in V:
    n, t, mv, span = diff(base, classify_all(f, eng, name[:20].replace(" ", "_").replace("'", "").replace("(", ""), mod))
    print(f"{name}: {n} classes, {t} tiers move {mv} {span or ''}", flush=True)
