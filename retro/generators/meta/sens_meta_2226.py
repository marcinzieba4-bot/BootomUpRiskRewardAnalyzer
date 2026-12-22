#!/usr/bin/env python3
"""How far each META judgement call moves the classes in 2022-2026: rebuild the 256 dates (2022-01-07 to 2026-11-27) with one encoding
changed (in memory, into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/meta/sens_meta_2226.py <scratch-out>

An engine variant is applied to both engines (meta_engine.py.tmpl and the None-tolerant meta2 copy the builder uses for the prints
without Facebook monthly active users), the second through a variant of the builder that reads a scratch copy.
"""
import contextlib, copy, io, json, math, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_meta as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
engine20 = open(B.ENGINE2, encoding="utf-8").read()
raw, spx = load_series("META"), load_series("^GSPC")
dates = weekly_dates("2022-01-01", "2026-11-27", sorted(raw), facts0["prints"])
assert len(dates) == 256, len(dates)
tax = T.load_taxonomy()
_n = [0]


def variant_module(pairs, engine2=None):
    """A copy of build_meta with lines of its source replaced (the module on disk is untouched); with `engine2`, a scratch copy of
    the meta2 engine is the one it reads."""
    src = open(B.__file__, encoding="utf-8").read()
    if engine2 is not None:
        _n[0] += 1
        e2 = os.path.join(OUT, f"meta2_variant_{_n[0]}.tmpl")
        open(e2, "w", encoding="utf-8").write(engine2)
        pairs = list(pairs) + [('ENGINE2 = os.path.join(HERE, "templates", "meta2_engine.py.tmpl")', f"ENGINE2 = {e2!r}")]
    for old, new in pairs:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_meta_variant")
    m.__file__ = B.__file__
    exec(compile(src, B.__file__, "exec"), m.__dict__)
    return m


def engine_variant(pairs, both=True):
    """(main engine, the builder that reads the matching meta2 copy)"""
    e, e2 = engine0, engine20
    for old, new in pairs:
        assert e.count(old) == 1, old
        e = e.replace(old, new)
        if both:
            assert e2.count(old) == 1, old
            e2 = e2.replace(old, new)
    return e, variant_module([], e2)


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
    shutil.rmtree(out, ignore_errors=True)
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
    y = by_year.setdefault(d[:4], {})
    y[base[d][0]] = y.get(base[d][0], 0) + 1
print("main:", cnt, tiers, by_year, flush=True)
json.dump(base, open(os.path.join(OUT, "main_meta_2226.json"), "w"), indent=0)
V = {}


def with_eps(years):
    f = copy.deepcopy(facts0)
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and str(a["fy"]) in years:
            a["eps_normalized"] = years[str(a["fy"])]
    for v in f["history_vintages"]:
        for y, x in years.items():
            if y in v["eps_normalized"]:
                v["eps_normalized"][y] = x
    return f


# 1. the years with listed one-offs at figures derived from the per-share effects the releases give (no filing publishes them):
#    FY2022 $9.83 ($8.59 + Q4 2022's $1.24), FY2023 $15.56 ($14.87 + Q1 2023's $0.44 + Q2 2023's $0.25; the other quarters' effects
#    and the legal accrual's are not given), FY2025 $29.69 ($23.49 + Q3 2025's $6.20)
V["FY22, FY23, FY25 at derived figures without the one-offs"] = (with_eps({"2022": 9.83, "2023": 15.56, "2025": 29.69}), engine0, B)
V["FY2025 alone at the derived $29.69"] = (with_eps({"2025": 29.69}), engine0, B)
# 2. Family daily active people growth in the monthly active user signal's place from Q1 2024 (the company's successor metric)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if "dap_pct" in p and p["mau_pct"] is None:
        p["mau_pct"] = p["dap_pct"]
V["Family DAP growth in the MAU signal from Q1 2024"] = (f, engine0, B)
# 3. every 2022-2026 next-quarter revenue range unused (the latest quarter's growth, the UNP rule)
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if g["published"] < "2022-01-01"]
V["2022-2026 revenue guides unused"] = (f, engine0, B)
# 4. FY2012 kept at GAAP $0.01 (its days back in the window wherever a vintage still holds it)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if "2012" in v.get("eps_excluded", {}):
        v["eps_excluded"] = {}
        v["eps_normalized"]["2012"] = 0.01
V["FY2012 kept at GAAP $0.01"] = (f, engine0, B)
# 5. no dividend (the 2024-2026 rate left out)
f = copy.deepcopy(facts0)
f["dividends"] = []
for v in f["history_vintages"]:
    v["dividend_annual"] = 0.0
V["no dividend"] = (f, engine0, B)
# 6. a five-year P/E window instead of ten
V["five-year P/E window"] = (facts0, engine0, variant_module([(
    "window = [d for d in days if d > minus_years(as_of, 10) and d >= h[\"pe_window_start\"]]",
    "window = [d for d in days if d > minus_years(as_of, 5) and d >= h[\"pe_window_start\"]]")]))
# 7. BASE without the net buyback
e, m = engine_variant([(
    "BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0",
    "BUYBACK           = 0.0")])
V["no net buyback in BASE"] = (facts0, e, m)
# 8-9. every signal at its BEAR value, and at its XBULL value (the theme slot stays at BASE)
for name, idx in (("signals at BEAR", 2), ("signals at XBULL", 5)):
    e, m = engine_variant([(
        "WEIGHTS = [0.20, 0.20, 0.15, 0.15, 0.15, 0.15]",
        "WEIGHTS = [0.20, 0.20, 0.15, 0.15, 0.15, 0.15]\nSIGNALS = [s[:6] + (s[%d],) + s[7:] for s in SIGNALS[:5]] + SIGNALS[5:]" % idx)])
    V[name] = (facts0, e, m)
# 10. rule T without the start-up year (the 2007-2008 change): thresholds from 2009-2011 for the four statement signals
rt = facts0["rule_t"]
new_th = {}
for k in ("revenue", "gross_margin", "opex_gap", "op_margin"):
    unit, lower = B.RULE_T_KEYS[k]
    v = sorted(x for y, x in rt[k]["values"].items() if y != "2008")
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
    r = lambda x: math.floor(x / unit + 0.5) * unit
    new_th[k] = (r(worst + (worst - med)), r(worst), r(med), r(best))
f = copy.deepcopy(facts0)
for k, t in new_th.items():
    f["rule_t"][k]["values"].pop("2008")
    f["rule_t"][k]["raw"].pop("2008")
    f["rule_t"][k]["thresholds"] = dict(zip(("BEAR", "BASE", "BULL", "XBULL"), t))
old = {k: B.ENGINE_THRESHOLDS[k] for k in new_th}
names = {"revenue": '("Revenue growth", "% YoY", ', "gross_margin": '("Gross margin change", "bp YoY", ',
         "opex_gap": '("Opex growth less revenue", "pp", ', "op_margin": '(MARGIN_SIGNAL_NAME, "bp YoY", '}
pairs = [(names[k] + ", ".join(f"{float(x)}" for x in old[k]), names[k] + ", ".join(f"{float(x)}" for x in new_th[k])) for k in new_th]
e, e2 = engine0, engine20
for a, b in pairs:
    assert e.count(a) == 1 and e2.count(a) == 1, a
    e, e2 = e.replace(a, b), e2.replace(a, b)
mod = variant_module([("ENGINE_THRESHOLDS = {", "ENGINE_THRESHOLDS = {**{"), (
    '"op_margin": (-4620, -500, 3630, 6080)}\n',
    '"op_margin": (-4620, -500, 3630, 6080)}, **' + repr(new_th) + "}\n")], e2)
V["rule T without the 2007-2008 change"] = (f, e, mod)
print("rule T 2009-2011:", new_th, flush=True)
res = {}
for name, (f, e, mod) in V.items():
    r = classify_all(f, e, "v", mod)
    n, nt, mv, span = diff(base, r)
    res[name] = {"classes": n, "tiers": nt, "moves": mv, "span": span}
    print(f"{name}: {n} classes, {nt} tiers, {mv}, {span}", flush=True)
json.dump(res, open(os.path.join(OUT, "sens_meta_2226.json"), "w"), indent=1)
