#!/usr/bin/env python3
"""How far each AIR 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    PART=0/4 python3 retro/generators/air/sens_air_2018.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_air as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
PART = [int(x) for x in os.environ.get("PART", "0/1").split("/")]      # PART=k/n runs every nth variant (independent parts)
OUT = os.path.join(sys.argv[1], f"p{PART[0]}")
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("AIR.PA"), load_series("^GSPC")
_chart = B.retro_tool.chart(B.SYMBOL)
B.retro_tool.chart = lambda *a, **k: _chart
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(*pairs):
    """A copy of build_air with passages of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in zip(pairs[::2], pairs[1::2]):
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_air_variant")
    m.__file__ = B.__file__
    exec(compile(src, B.__file__, "exec"), m.__dict__)
    return m


def classify_all(facts, engine, mod=B):
    shutil.rmtree(OUT, ignore_errors=True)
    res = {}
    for d in dates:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            mod.build(d, facts, raw, spx, engine, OUT)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(os.path.join(OUT, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    return res


base = classify_all(facts0, engine0)
if PART[0] == 0:
    for d in dates:                                    # the offline classifier must give what the committed run gives
        a = json.load(open(os.path.join(B.OUT, d, "analysis.json"), encoding="utf-8"))
        assert (a["classification"]["price_state"], a["legacy_signal_short"]) == base[d], d
    n = lambda i: {k: sum(v[i] == k for v in base.values()) for k in sorted({v[i] for v in base.values()})}
    print("main:", n(0), n(1), flush=True)
V = {}


def alter(fn):
    f = copy.deepcopy(facts0)
    fn(f)
    return f


def year(y, eps):
    """The year's EPS in the history (an excluded year returns to it)"""
    def fn(f):
        for v in f["history_vintages"]:
            if str(y) in v["eps_normalized"] or str(y) in v["eps_excluded"]:
                v["eps_excluded"].pop(str(y), None)
                v["eps_normalized"] = dict(sorted({**v["eps_normalized"], str(y): eps}.items()))
        for p in f["prints"]:
            x = p.get("fy_actual")
            if x and x["fy"] == y:
                x["eps_normalized"] = eps
            if p.get("eps_restated", {}).get("fy") == y:
                p.pop("eps_restated")
    return fn


def reported(f):
    """2010 to 2012 as reported: no figure before one-offs in the history, so no seam between 2012 and 2013"""
    for y, e in ((2010, 0.68), (2011, 1.27), (2012, 1.50)):
        year(y, e)(f)


def out(y):
    def fn(f):
        for p in f["prints"]:
            x = p.get("fy_actual")
            if x and x["fy"] == y:
                x.update(eps_normalized=None, excluded_note="VARIANT", normalization_note=f"FY{y % 100} is excluded: VARIANT")
            if p.get("eps_restated", {}).get("fy") == y:
                p.pop("eps_restated")
    return fn


def both(*fns):
    return lambda f: [fn(f) for fn in fns]


def units(f):
    """aircraft on order in place of the order book in euros, where the release gives them"""
    u = f["record_2018_2021"]["aircraft_on_order"]
    end = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
    old = {"2017-03-31": 6744, "2017-06-30": 6771, "2017-09-30": 6691, "2017-12-31": 7265}      # as the releases of 2018 print them
    for p in f["prints"]:
        k = f"{p['fy']}-{end[p['q']]}"
        if p["published"] >= "2018-04-01" and k in u:
            a, b = u[k], {**old, **u}[f"{p['fy'] - 1}-{end[p['q']]}"]
            p["raw"].update(book_m=float(a), book_prior_m=float(b))
            p.update(book_b=round(a / 1000, 3), book_pct=round((a / b - 1) * 100, 1))


def derived_shares(f):
    """net income over EPS, as each release prints them"""
    n = {2013: 1465 / 1.85, 2014: 2343 / 2.99, 2015: 2696 / 3.43, 2016: 995 / 1.29, 2017: 2873 / 3.71, 2018: 3054 / 3.94, 2019: 1362 / 1.75, 2020: 1133 / 1.45}
    for p in f["prints"]:
        x = p.get("fy_actual")
        if x and x["fy"] in n:
            x["shares_m"] = round(n[x["fy"]], 3)


avg19 = round(3 * 3.35 - 3.05 - 3.94, 2)                    # what the 2019 report's three-year average leaves for 2019 beside the two years as restated and reported
V["2016 kept at its €1.29"] = (alter(year(2016, 1.29)), engine0, B)
V["2017 out (its gains read alone, not net of its charges)"] = (alter(out(2017)), engine0, B)
V["2017 not restated (€3.71 throughout)"] = (alter(lambda f: [p.pop("eps_restated", None) for p in f["prints"] if p.get("eps_restated", {}).get("fy") == 2017]), engine0, B)
V[f"2019 kept at €{avg19:.2f} (derived from the three-year average of the 2019 report)"] = (alter(year(2019, avg19)), engine0, B)
V["2020 kept at €0.53 (net adjustments added back after 29.9% tax, derived)"] = (alter(year(2020, round((-1133 + 2216 * (1 - 0.299)) / (1133 / 1.45), 2))), engine0, B)
V["2010 to 2012 as reported in the history, no seam at 2013"] = (alter(reported), engine0, B)
V["average share counts of 2013 to 2020 derived from net income and EPS"] = (alter(derived_shares), engine0, B)
V["aircraft on order as the order book signal"] = (alter(units), engine0, B)
V["a three-year P/E window"] = (facts0, engine0, variant_module("if d > minus_years(as_of, 10)", "if d > minus_years(as_of, 3)"))
scale = "    eps_guides, rev_guides = [g for g in guides"
V["current-FY EPS scaled with the adjusted EBIT outlook"] = (facts0, engine0, variant_module(scale, """    d_ = ga["doc"] if ga else ""
    f_ = {2018: 1.2, 2019: 1.15}.get(cur_fy)
    if cur_fy == 2020 and d_ == "full-year 2019 release":
        f_ = 7.5 / 5.834
    if cur_fy == 2021 and ga:
        f_ = {"first-half 2021 release": 4.0, "nine-month 2021 release": 4.5}.get(d_, 2.0) / 5.834
    eps_now = round(eps_now * f_, 2) if f_ else eps_now
""" + scale))
now = "    fy_rev_b = last_rev * (1 + g_now / 100)\n"
V["BASE growth held within 20% either way"] = (facts0, engine0, variant_module(now, "    g_now = max(-20.0, min(20.0, g_now))\n    fwd = [g_now] * 2\n" + now))
V["BASE growth 0% throughout"] = (facts0, engine0, variant_module(now, "    g_now = 0.0\n    fwd = [g_now] * 2\n" + now))
V["2017's revenues at the rounded €59 billion from 2018-04-09"] = (facts0, engine0, variant_module("    last_count = h[", "    if as_of >= '2018-04-09' and h['revenue_eur_b'].get('2017') == 66.767:\n        h['revenue_eur_b'] = {**h['revenue_eur_b'], '2017': 59.0}\n    last_count = h["))
V["no worst year from the change of basis (BEAR at the 0% cap)"] = (facts0, engine0.replace('"BEAR":  min([0.0] + EPS_YOY),', '"BEAR":  0.0,'), B)


def signals(vals):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index('(THEME_SIGNAL_NAME, "/4"')
    blk = e[i0:i1]
    for k, v in zip(('float(LATEST["sales_pct"])', 'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["ebit_margin_bp"])', 'float(LATEST["book_pct"])',
                     'float(LATEST["deliv_pct"])', 'float(LATEST["fcf_margin_bp"])'), vals):
        assert k in blk, k
        blk = blk.replace(k, v)
    return e[:i0] + blk + e[i1:]


V["every data signal at its BEAR value"] = (facts0, signals(("-12.0", "-1470.0", "-21.0", "-18.0", "-840.0")), B)
V["every data signal at its XBULL value"] = (facts0, signals(("27.0", "260.0", "39.0", "18.0", "520.0")), B)
for name, (f, e, m) in list(V.items())[PART[0]::PART[1]]:
    r = classify_all(f, e, m)
    mv = {}
    for d in dates:
        if r[d][0] != base[d][0]:
            k = f"{base[d][0]}->{r[d][0]}"
            mv[k] = mv.get(k, 0) + 1
    ch = [d for d in dates if r[d][0] != base[d][0]]
    print(f"{name}: {len(ch)} classes, {sum(r[d][1] != base[d][1] for d in dates)} tiers {mv} {(ch[0], ch[-1]) if ch else ''}", flush=True)
shutil.rmtree(OUT, ignore_errors=True)
