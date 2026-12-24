#!/usr/bin/env python3
"""How far each AIR 2022-2026 judgement call moves the classes: rebuild the 137 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    PART=0/4 python3 retro/generators/air/sens_air_2022.py <scratch-out>
"""
import contextlib, copy, io, json, os, re, runpy, shutil, sys, types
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
dates = [d for d in weekly_dates("2022-01-01", "2026-12-18", sorted(raw), facts0["prints"]) if not B.refused(d, facts0)]
assert len(dates) == 137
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


def out(y):
    def fn(f):
        for v in f["history_vintages"]:
            if str(y) in v["eps_normalized"]:
                v["eps_normalized"].pop(str(y))
                v["eps_excluded"] = dict(sorted({**v["eps_excluded"], str(y): "VARIANT"}.items()))
    return fn


def both(*fns):
    return lambda f: [fn(f) for fn in fns]


def units(f):
    """aircraft on order in place of the order book in euros: each print's own two counts"""
    for p in f["prints"]:
        if p["published"] >= "2018-04-01" and p.get("book_note"):
            a, b = [float(x.replace(",", "")) for x in re.match(r"([\d,]+) aircraft on order at .* against ([\d,]+) a year before", p["book_note"]).groups()]
            p["raw"].update(book_m=a, book_prior_m=b)
            p.update(book_b=round(a / 1000, 3), book_pct=round((a / b - 1) * 100, 1))


def q4_2024(f):
    """the deliveries of Q4 2024, 269 against 247, which only documents of later dates or out of reach give"""
    for p in f["prints"]:
        if p["quarter"] == "Q4 2024":
            p["raw"].update(deliv=269, deliv_prior=247)
            p.update(deliv_pct=round((269 / 247 - 1) * 100, 1))


rec = facts0["record_2022_2026"]
back = {y: round(rec["eps_as_reported"][str(y)] - rec["net_adjustments_m"][str(y)] * 0.75 / rec["average_shares_m"][str(y)], 2) for y in range(2021, 2026)}
V[f"2021 to 2025 with their net adjustments taken out after 25% tax, derived ({', '.join(f'{v:.2f}' for v in back.values())})"] = (alter(both(*[year(y, v) for y, v in back.items()])), engine0, B)
sp = round(rec["eps_as_reported"]["2024"] + 1300 * 0.75 / rec["average_shares_m"]["2024"], 2)
V[f"2024 with the €1.3 billion of space charges added back after tax (€{sp:.2f}, derived)"] = (alter(year(2024, sp)), engine0, B)
V["2023 out"] = (alter(out(2023)), engine0, B)
V["2016 kept at its €1.29"] = (alter(year(2016, 1.29)), engine0, B)
V["2019 kept at €3.06 (derived from the three-year average of the 2019 report)"] = (alter(year(2019, 3.06)), engine0, B)
V["2020 kept at €0.53 (net adjustments added back, derived)"] = (alter(year(2020, 0.53)), engine0, B)
V["2012 as reported (€1.50), no seam at 2013"] = (alter(both(year(2011, 1.27), year(2012, 1.50))), engine0, B)
V["no net share change in BASE"] = (facts0, engine0.replace('BUYBACK           = _cagr(', 'BUYBACK           = 0.0 * _cagr('), B)
V["aircraft on order as the order book signal"] = (alter(units), engine0, B)
V["deliveries of Q4 2024 at +8.9%"] = (alter(q4_2024), engine0, B)
V["a three-year P/E window"] = (facts0, engine0, variant_module("if d > minus_years(as_of, 10)", "if d > minus_years(as_of, 3)"))
scale = "    eps_guides, rev_guides = [g for g in guides"
V["current-FY EPS scaled with the adjusted EBIT outlook"] = (facts0, engine0, variant_module(scale, """    d_ = ga["doc"] if ga else ""
    f_ = {2022: 5.5 / 4.865, 2025: 7.0 / 5.354, 2026: 7.5 / 7.128}.get(cur_fy)
    if cur_fy == 2021:
        f_ = 4.5 / 5.834
    eps_now = round(eps_now * f_, 2) if f_ else eps_now
""" + scale))
now = "    fy_rev_b = last_rev * (1 + g_now / 100)\n"
V["BASE growth held within 20% either way"] = (facts0, engine0, variant_module(now, "    g_now = max(-20.0, min(20.0, g_now))\n    fwd = [g_now] * 2\n" + now))
V["BASE growth 0% throughout"] = (facts0, engine0, variant_module(now, "    g_now = 0.0\n    fwd = [g_now] * 2\n" + now))
V["BEAR at the 0% cap instead of the worst year"] = (facts0, engine0.replace('"BEAR":  min([0.0] + EPS_YOY),', '"BEAR":  0.0,'), B)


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
