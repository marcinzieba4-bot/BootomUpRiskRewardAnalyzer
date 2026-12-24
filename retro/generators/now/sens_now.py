#!/usr/bin/env python3
"""How far each NOW judgement call moves the classes: rebuild the 288 dates with one encoding changed (in memory, into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/now/sens_now.py <scratch-out> [--part K/N]
"""
import collections, contextlib, copy, io, json, os, re, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_now as B  # noqa: E402
import retro_tool as T  # noqa: E402
OUT = sys.argv[1]
K, N = (int(x) for x in (sys.argv[sys.argv.index("--part") + 1] if "--part" in sys.argv else "1/1").split("/"))
F0 = json.load(open(B.FACTS, encoding="utf-8"))
ENG = open(B.ENGINE, encoding="utf-8").read()
RAW, SPX = B.load_series("NOW"), B.load_series("^GSPC")
DATES = [d for d in B.dates_of("2008-01-01", B.LAST_BUILT, F0, RAW, SPX) if not B.gate(d, F0, RAW)]
TAX = T.load_taxonomy()


def module(pairs):
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in pairs:
        assert src.count(old) == 1, (src.count(old), old)
        src = src.replace(old, new)
    m = types.ModuleType("build_now_variant")
    m.__file__ = B.__file__
    exec(compile(src, B.__file__, "exec"), m.__dict__)
    return m


def engine(pairs):
    e = ENG
    for old, new in pairs:
        assert e.count(old) == 1, (e.count(old), old)
        e = e.replace(old, new)
    return e


def run(facts=F0, eng=ENG, mod=B, tag="x"):
    out = os.path.join(OUT, f"{tag}{K}")
    shutil.rmtree(out, ignore_errors=True)
    res = {}
    for d in DATES:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            mod.build(d, facts, RAW, SPX, eng, out)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], TAX)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    shutil.rmtree(out, ignore_errors=True)
    return res


def facts_with(fn):
    f = copy.deepcopy(F0)
    fn(f)
    return f


def shares(first):
    def fn(f):
        pub = {2011: 28.095, 2012: 73.909}
        for v in f["history_vintages"]:
            for y in (2011, 2012):
                if y >= first and (y == 2011 or v["fy_label"] != "FY11"):
                    v["diluted_shares_m"] = {str(y): pub[y], **v["diluted_shares_m"]}
        for p in f["prints"]:
            if p.get("fy_actual"):
                p["fy_actual"]["shares_comparable"] = True
    return fn


def fiscal_rev(f):
    for v in f["history_vintages"]:
        v["revenue_usd_b"]["2011"] = 0.092641
    for p in f["prints"]:
        if p.get("fy_actual"):
            p["fy_actual"].pop("prior_revenue_usd_b", None)


def spot(f):
    for g in f["guides"]:
        g.pop("cc_growth_pct", None)


def eps(v_):
    def fn(f):
        for v in f["history_vintages"]:
            v["eps_normalized"]["2011"] = v_
    return fn


NONGAAP = {2015: 0.40, 2016: 0.70}


def nongaap(f):
    for v in f["history_vintages"]:
        for y, e in NONGAAP.items():
            if str(y) in v["eps_excluded"]:
                v["eps_excluded"].pop(str(y))
                v["eps_normalized"][str(y)] = e
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and a["fy"] in NONGAAP:
            a["eps_kept"] = NONGAAP[a["fy"]]


NG_MOD = [('assert a["eps_gaap"] <= 0, (p["quarter"], "a positive year needs its one-off test encoded")', 'pass'),
          ('h.update(eps_excluded={**h["eps_excluded"], y: a["excluded_note"]},',
           'h.update(**({"eps_normalized": {**h["eps_normalized"], y: a["eps_kept"]}} if "eps_kept" in a else {"eps_excluded": {**h["eps_excluded"], y: a["excluded_note"]}}),'),
          ("assert last_fy == 2011 and len(eps_hist) == 1", "pass")]
SIG = re.search(r"SIGNALS = \[\n(.*?)\n\]", ENG, re.S).group(0)


def sigs(col):
    """Every data signal's current value set to its BEAR or XBULL threshold."""
    return engine([("scored = [\n", f"SIGNALS = [(n, u, a, b, c, d, (a if {col!r} == 'bear' else d) if u != '/4' else v, h, t) for n, u, a, b, c, d, v, h, t in SIGNALS]\nscored = [\n")])


def early(x, vals):
    unit, low = B.RULE_T_KEYS[x]
    return vals


def rule_t_without_2008():
    import math
    th = {}
    for k, (unit, lower) in B.RULE_T_KEYS.items():
        v = sorted(x for y, x in F0["rule_t"][k]["values"].items() if y != "2008")
        med, (worst, best) = v[1], ((v[-1], v[0]) if lower else (v[0], v[-1]))
        r = lambda x: float(math.floor(x / unit + 0.5) * unit)
        th[k] = (r(worst + (worst - med)), r(worst), r(med), r(best))
    names = {"subscription": '"Subscription revenue growth", "% YoY", ', "deferred": '"Deferred revenue growth", "% YoY", ', "gross_margin": '"Gross margin change", "bp YoY", ',
             "opex_gap": '"Opex growth less revenue", "pp", ', "op_margin": 'MARGIN_SIGNAL_NAME, "bp YoY", '}
    return engine([(n + ", ".join(str(float(x)) for x in B.ENGINE_THRESHOLDS[k]), n + ", ".join(map(str, th[k]))) for k, n in names.items()]), th


HALF = [("BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0])",
         "BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0] + (0.5 if _SY[0] == 2011 else 0))")]
STEP = [("    margin_guided = False\n    fy_margin_base = h[\"prev_fy_op_margin\"]",
         "    margin_guided = bool(g and g.get('fy_gaap_margin_pct'))\n    fy_margin_base = g['fy_gaap_margin_pct'][0] if margin_guided else h[\"prev_fy_op_margin\"]")]
V = [
    ("diluted shares as published from fiscal 2011, one year a label", lambda: run(facts_with(shares(2011)))),
    ("the same, on the 18 months from June 2011 to December 2012", lambda: run(facts_with(shares(2011)), engine(HALF))),
    ("diluted shares from 2012", lambda: run(facts_with(shares(2012)))),
    ("no net share change at all", lambda: run(eng=engine([("BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0", "BUYBACK           = 0.0")]))),
    ("2011 revenue at fiscal 2011 ($92.6M) instead of the calendar year", lambda: run(facts_with(fiscal_rev))),
    ("the guides at reported rates, no constant currency", lambda: run(facts_with(spot))),
    ("BASE on the latest quarter's revenue growth, no guide", lambda: run(mod=module([('        fwd = g.get("cc_growth_pct") or spot\n', '        fwd = [latest["sales_pct"]] * 2\n')]))),
    ("loss years' own days kept in the P/E window, on $0.08", lambda: run(mod=module([("    window = [d for d in window if fy(d) not in excluded]\n", "    gone, eps = [], {**eps, **{y: eps_now for y in excluded}}\n")]))),
    ("the company's non-GAAP EPS for 2015 ($0.40) and 2016 ($0.70)", lambda: run(facts_with(nongaap), mod=module(NG_MOD))),
    ("fiscal 2011 at the pro forma $0.09", lambda: run(facts_with(eps(0.09)))),
    ("scenario EPS to four decimals instead of cents", lambda: run(eng=engine([("* (1 + g) ** 2, 2) for k, g in SCENARIO_CAGR.items()}", "* (1 + g) ** 2, 4) for k, g in SCENARIO_CAGR.items()}"), ("round(SCENARIO_EPS[k] * eps_mult, 2)", "round(SCENARIO_EPS[k] * eps_mult, 4)")]))),
    ("the below-zero GAAP margin guides as the margin signal only", lambda: run(mod=module(STEP), eng=engine([("MARGIN_CONTRIB    = (FY_MARGIN_BASE - PREV_FY_MARGIN) / FY_MARGIN_BASE if MARGIN_GUIDED else 0.0", "MARGIN_CONTRIB    = 0.0")]))),
    ("the below-zero GAAP margin guides through the frozen step", lambda: run(mod=module(STEP))),
    ("rule T without fiscal 2008, the first change", lambda: run(eng=rule_t_without_2008()[0], mod=module([]))),
    ("every data signal at its BEAR value", lambda: run(eng=sigs("bear"))),
    ("every data signal at its XBULL value", lambda: run(eng=sigs("xbull"))),
]
base = run(tag="base")
for d, (st, sg) in base.items():
    a = json.load(open(os.path.join(B.OUT, d, "analysis.json"), encoding="utf-8"))
    assert a["classification"]["price_state"] == st, d
for j, (name, fn) in enumerate(V):
    if j % N != K - 1:
        continue
    r = fn()
    ch = [d for d in DATES if r[d][0] != base[d][0]]
    mv = collections.Counter(f"{base[d][0]} to {r[d][0]}" for d in ch)
    print(f"{j + 1:>2} | {name} | {len(ch)} classes" + (f" ({ch[0]} to {ch[-1]}: {dict(mv)})" if ch else "") + f" | {sum(r[d][1] != base[d][1] for d in DATES)} tiers "
          f"{dict(collections.Counter(r[d][1] for d in DATES if r[d][1] != base[d][1]))}")
