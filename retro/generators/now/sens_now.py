#!/usr/bin/env python3
"""How far each NOW judgement call moves the classes: rebuild a range's dates with one encoding changed (in memory, into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/now/sens_now.py <scratch-out> [--part K/N] [--only 1,2] [--range 2022-01-01 2026-12-18]     # the default range
    python3 retro/generators/now/sens_now.py <scratch-out> [--part K/N] --range 2018-01-01 2021-12-31       # the second range's table
    python3 retro/generators/now/sens_now.py <scratch-out> [--part K/N] --range 2012-06-29 2017-12-31       # the first range's table
"""
import collections, contextlib, copy, functools, io, json, os, re, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_now as B  # noqa: E402
import retro_tool as T  # noqa: E402
T.chart = functools.lru_cache(None)(T.chart)                  # read once: the builder and the classifier only read them
T.load_taxonomy = functools.lru_cache(None)(T.load_taxonomy)
OUT = sys.argv[1]
K, N = (int(x) for x in (sys.argv[sys.argv.index("--part") + 1] if "--part" in sys.argv else "1/1").split("/"))
F0 = json.load(open(B.FACTS, encoding="utf-8"))
ENG = open(B.ENGINE, encoding="utf-8").read()
RAW, SPX = B.load_series("NOW"), B.load_series("^GSPC")
START, END = sys.argv[sys.argv.index("--range") + 1:][:2] if "--range" in sys.argv else ("2022-01-01", "2026-12-18")
DATES = [d for d in B.dates_of(START, END, F0, RAW, SPX) if not B.gate(d, F0, RAW)]
ONLY = [int(x) for x in sys.argv[sys.argv.index("--only") + 1].split(",")] if "--only" in sys.argv else []     # variant numbers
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
        if mod.gate(d, facts, RAW):
            res[d] = ("REFUSED", "REFUSED")
            continue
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


def guides18(fn):
    """fn on each subscription revenue guide (from the Q4 2017 release)."""
    def go(f):
        for g in f["guides"]:
            if g.get("line"):
                fn(g)
    return go


def cc_as_reported(f):
    spot(f)
    for g in f["guides"]:
        if g.get("line"):
            g["cc_growth_pct"] = [round((x / g["year_ago_sub_k"] - 1) * 100, 2) for x in g["sub_k"]]
    for p in f["prints"]:
        if p.get("no_outlook_quote"):
            p["cc_sales_pct"] = p["sales_pct"]


def fy_guide(g):
    g["cc_growth_pct"] = g["fy_cc_growth_pct"]


def ago_606(f):
    """The 2017 balances of Q1-Q3 at December 2017's Topic 606 ratio (an estimate: no filing restates them)."""
    q = {p["quarter"]: p for p in f["prints"]}
    r = q["Q4 2018"]["raw"]["deferred_prior_k"] / q["Q4 2017"]["raw"]["deferred_k"]
    for k in ("Q1 2018", "Q2 2018", "Q3 2018"):
        q[k]["raw"]["deferred_prior_k"] *= r
        q[k].update(B.derived(q[k]["raw"]))


def keep_2019(eps_):
    """2019 kept in the history at a given EPS, instead of excluded by the mirror test."""
    def fn(f):
        for v in f["history_vintages"]:
            if v["eps_excluded"].pop("2019", None):
                v["eps_normalized"]["2019"] = eps_
        for p in f["prints"]:
            if p["quarter"] == "Q4 2019":
                a = p["fy_actual"]
                a.pop("excluded_note")
                a.update(eps_gaap=eps_, normalization="variant", one_off_test={"items_k": {}, "benefits_k": 0, "charges_k": 0, "net_income_k": 1, "mirror_fails": False, "charges_fail": False})
    return fn


def drop_2020(f):
    for v in f["history_vintages"]:
        if v["eps_normalized"].pop("2020", None):
            v["eps_excluded"]["2020"] = "distorted"
    for p in f["prints"]:
        if p["quarter"] == "Q4 2020":
            p["fy_actual"].update(excluded_note="distorted")
            p["fy_actual"]["one_off_test"].update(charges_fail=True, items_k={"x": -1e9}, charges_k=1e9)


def fiscal_rev(f):
    for v in f["history_vintages"]:
        v["revenue_usd_b"]["2011"] = 0.092641
    for p in f["prints"]:
        if p.get("fy_actual"):
            p["fy_actual"].pop("prior_revenue_usd_b", None)


def spot(f):
    for g in f["guides"]:
        if not g.get("line"):
            g.pop("cc_growth_pct", None)


def eps(v_):
    def fn(f):
        for v in f["history_vintages"]:
            v["eps_normalized"]["2011"] = v_
    return fn


NONGAAP = {2015: 0.40, 2016: 0.70, 2017: 1.19, 2018: 2.49, 2019: 3.32, 2020: 4.63, 2021: 5.92, 2022: 7.59, 2023: 10.78, 2024: 13.92, 2025: 3.51}     # as each year's own Q4 release prints it


def nongaap(f):
    for v in f["history_vintages"]:
        for y, e in NONGAAP.items():
            if str(y) in v["eps_excluded"] or str(y) in v["eps_normalized"]:
                v["eps_excluded"].pop(str(y), None)
                v["eps_normalized"][str(y)] = e
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and a["fy"] in NONGAAP:
            a["eps_kept"] = NONGAAP[a["fy"]]


ANY = [("    assert sorted(eps_hist) in EPS_YEARS or ASU_ONE_OFF, (as_of, sorted(eps_hist))\n", "")]
ENG2 = [("            assert engine.count(a_) == 1, a_\n", "")]
NG_MOD = [('usable = a["eps_gaap"] > 0 and one_off_check(a)', 'usable = "eps_kept" in a'),
          ('y: a["eps_gaap"]}} if usable', 'y: a["eps_kept"]}} if usable')] + ANY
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
LINE = "    # ── market statistics, prices truncated at AS_OF ──\n"
STEP = [(LINE, "    margin_guided = bool(g and sum(g.get('fy_gaap_margin_pct') or [0]))\n    fy_margin_base = g['fy_gaap_margin_pct'][0] if margin_guided else h[\"prev_fy_op_margin\"]\n")]
POS = [("        margin_guided = mg > 0 and m0 > 0\n", "        margin_guided = mg > 0\n")]
NOSTEP = [("        margin_guided = mg > 0 and m0 > 0\n", "        margin_guided = False\n")]
SIGONLY = [("MARGIN_CONTRIB    = (FY_MARGIN_BASE - PREV_FY_MARGIN) / FY_MARGIN_BASE if MARGIN_GUIDED else 0.0", "MARGIN_CONTRIB    = 0.0")]
LATESTG = [(LINE, "    fwd = [latest.get(FWDKEY, latest['sales_pct'])] * 2\n" + LINE)]


def latest_growth(key):
    return module([(a, b.replace("FWDKEY", repr(key))) for a, b in LATESTG])


def asu():
    m = module(ANY)
    m.ASU_ONE_OFF = True
    return m


CAGR = [("_CAGR_ALL         = _cagr(EPS_NORM[_FY[0]], EPS_NORM[_FY[-1]], _FY[-1] - _FY[0]) if len(_FY) > 1 else None", "_CAGR_ALL         = None")]
V18 = [
    ("fiscal 2011 excluded for the accounting change (--asu-one-off)", lambda: run(mod=asu())),
    ("2019 kept at its GAAP $3.18, no mirror test", lambda: run(facts_with(keep_2019(3.18)), mod=module(ANY))),
    ("2019 kept at the non-GAAP $3.32", lambda: run(facts_with(keep_2019(3.32)), mod=module(ANY))),
    ("2020 excluded too, $0.08 to the end", lambda: run(facts_with(drop_2020))),
    ("no CAGR from fiscal 2011 to 2020: BULL at BASE's rate", lambda: run(eng=engine(CAGR))),
    ("no guided margin step at all", lambda: run(mod=module(NOSTEP))),
    ("the guided margin as the signal only, no step in BASE", lambda: run(eng=engine(SIGONLY))),
    ("the step also from 2018's loss margin (1% guided for 2019)", lambda: run(mod=module(POS))),
    ("BASE on the latest quarter's total growth in constant currency", lambda: run(mod=latest_growth("cc_sales_pct"))),
    ("BASE on the latest quarter's subscription growth as reported", lambda: run(mod=latest_growth("sub_pct"))),
    ("BASE on the fiscal-year subscription guide's growth", lambda: run(facts_with(guides18(fy_guide)))),
    ("every growth as reported, no constant currency", lambda: run(facts_with(cc_as_reported))),
    ("the 2017 balances of Q1-Q3 at an estimated Topic 606 level", lambda: run(facts_with(ago_606))),
] if "2018" <= START < "2022" else []


def keep_2023(eps_):
    """2023 kept in the history at a given EPS (on its own share basis), instead of excluded by the mirror test."""
    def fn(f):
        for v in f["history_vintages"]:
            if v["eps_excluded"].pop("2023", None):
                v["eps_sources"]["2023"] = v["excluded_sources"].pop("2023")
                v["eps_normalized"] = dict(sorted({**v["eps_normalized"], "2023": round(eps_ / 5, 2) if v["fy_label"] == "FY25" else eps_}.items()))
        for p in f["prints"]:
            if p["quarter"] == "Q4 2023":
                a = p["fy_actual"]
                a.pop("excluded_note")
                a.update(eps_gaap=eps_, normalization="variant", one_off_test={"items_k": {}, "benefits_k": 0, "charges_k": 0, "net_income_k": 1, "mirror_fails": False, "charges_fail": False})
    return fn


def nongaap22(f):
    """Every year from 2015 at the company's non-GAAP EPS, as its own Q4 release prints it (2025's after the split)."""
    for v in f["history_vintages"]:
        for y in sorted(set(v["eps_excluded"]) | set(v["eps_normalized"])):
            if int(y) in NONGAAP:
                src = v.get("excluded_sources", {}).pop(y, None) or v["eps_sources"].get(y) or v["sources"][0]
                v["eps_excluded"].pop(y, None)
                v["eps_sources"][y] = src
                new = v["fy_label"] == "FY25" and y in ("2023", "2024")
                v["eps_normalized"][y] = NONGAAP[int(y)] / 5 if new else NONGAAP[int(y)]
        v["eps_normalized"] = dict(sorted(v["eps_normalized"].items()))
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and a["fy"] in NONGAAP:
            a["eps_kept"] = NONGAAP[a["fy"]]


def no_deals(f):
    """The 2026 guides without the growth the releases ascribe to Moveworks (about 1 point) and Armis (about 1.25)."""
    for g in f["guides"]:
        less = {"Q1 2026": 1.0, "Q2 2026": 1.25, "Q3 2026": 1.25, "Q4 2026": 1.25}.get(g["quarter"])
        if less:
            g["cc_growth_pct"] = [x - less for x in g["cc_growth_pct"]]


def window(years):
    return module([("d > minus_years(as_of, 10) and d >= h", f"d > minus_years(as_of, {years}) and d >= h")])


CAGR22 = [("_CAGR_ALL         = _cagr(EPS_NORM[_FY[0]], EPS_NORM[_FY[-1]], _FY[-1] - _FY[0]) if len(_FY) > 1 else None", "_CAGR_ALL         = None"),
          ("_RUNS             = [_cagr(EPS_NORM[y - 2], EPS_NORM[y], 2) for y in _FY[1:] if y - 2 in EPS_NORM]", "_RUNS             = []")]
V22 = [
    ("2023 kept at its GAAP $8.42, no mirror test", lambda: run(facts_with(keep_2023(8.42)), mod=module(ANY))),
    ("2023 kept at $3.31, GAAP less the tax benefit (derived; no filing prints it)", lambda: run(facts_with(keep_2023(3.31)), mod=module(ANY))),
    ("the company's non-GAAP EPS from 2015", lambda: run(facts_with(nongaap22), mod=module(NG_MOD))),
    ("no guided margin step at all", lambda: run(mod=module(NOSTEP))),
    ("the guided margin as the signal only, no step in BASE", lambda: run(eng=engine(SIGONLY))),
    ("BULL and XBULL at BASE's rate, no EPS CAGR or run", lambda: run(eng=engine(CAGR22))),
    ("a five-year P/E window", lambda: run(mod=window(5))),
    ("a three-year P/E window", lambda: run(mod=window(3))),
    ("the last year's days only (one-year window)", lambda: run(mod=window(1))),
    ("2023's own days kept in the window, on 2022's $1.60", lambda: run(mod=module([("    window = [d for d in window if fy(d) not in excluded]\n", "    window, eps = [d for d in window if fy(d) not in excluded or fy(d) == 2023], {**eps, **({2023: eps_hist[2022]} if 2022 in eps_hist else {})}\n")]))),
    ("BASE on the latest quarter's total growth in constant currency", lambda: run(mod=latest_growth("cc_sales_pct"))),
    ("BASE on the latest quarter's subscription growth as reported", lambda: run(mod=latest_growth("sub_pct"))),
    ("BASE on the fiscal-year subscription guide's growth", lambda: run(facts_with(guides18(fy_guide)))),
    ("every growth as reported, no constant currency", lambda: run(facts_with(cc_as_reported))),
    ("the 2026 guides without the growth from Moveworks and Armis", lambda: run(facts_with(no_deals))),
    ("no net share change at all", lambda: run(eng=engine([("BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0", "BUYBACK           = 0.0")]))),
    ("an eleven-year history between a Q4 release and its 10-K", lambda: run(mod=module([("    if len(reported(h)) > 10:\n", "    if False:\n")] + ANY))),
    ("rule T without fiscal 2008, the first change", lambda: run(eng=rule_t_without_2008()[0], mod=module([]))),
    ("scenario EPS to four decimals instead of cents", lambda: run(eng=engine([("* (1 + g) ** 2, 2) for k, g in SCENARIO_CAGR.items()}", "* (1 + g) ** 2, 4) for k, g in SCENARIO_CAGR.items()}"), ("round(SCENARIO_EPS[k] * eps_mult, 2)", "round(SCENARIO_EPS[k] * eps_mult, 4)")]))),
    ("every data signal at its BEAR value", lambda: run(eng=sigs("bear"))),
    ("every data signal at its XBULL value", lambda: run(eng=sigs("xbull"))),
] if START >= "2022" else []
V = V22 or V18 + [
    ("diluted shares as published from fiscal 2011, one year a label", lambda: run(facts_with(shares(2011)))),
    ("the same, on the 18 months from June 2011 to December 2012", lambda: run(facts_with(shares(2011)), engine(HALF))),
    ("diluted shares from 2012", lambda: run(facts_with(shares(2012)))),
    ("no net share change at all", lambda: run(eng=engine([("BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0", "BUYBACK           = 0.0")]))),
    ("2011 revenue at fiscal 2011 ($92.6M) instead of the calendar year", lambda: run(facts_with(fiscal_rev))),
    ("the total revenue guides (to 2017) at reported rates, no constant currency", lambda: run(facts_with(spot))),
    ("BASE on the latest quarter's revenue growth, no guide", lambda: run(mod=latest_growth("sales_pct"))),
    ("loss years' own days kept in the P/E window, on $0.08", lambda: run(mod=module([("    window = [d for d in window if fy(d) not in excluded]\n", "    gone, eps = [], {**eps, **{y: 0.08 for y in excluded}}\n")]))),
    ("the company's non-GAAP EPS from 2015 ($0.40, $0.70, $1.19, $2.49, $3.32, $4.63)", lambda: run(facts_with(nongaap), mod=module(NG_MOD))),
    ("fiscal 2011 at the pro forma $0.09", lambda: run(facts_with(eps(0.09)))),
    ("scenario EPS to four decimals instead of cents", lambda: run(eng=engine([("* (1 + g) ** 2, 2) for k, g in SCENARIO_CAGR.items()}", "* (1 + g) ** 2, 4) for k, g in SCENARIO_CAGR.items()}"), ("round(SCENARIO_EPS[k] * eps_mult, 2)", "round(SCENARIO_EPS[k] * eps_mult, 4)")]))),
    ("the below-zero GAAP margin guides as the margin signal only", lambda: run(mod=module(STEP), eng=engine([("MARGIN_CONTRIB    = (FY_MARGIN_BASE - PREV_FY_MARGIN) / FY_MARGIN_BASE if MARGIN_GUIDED else 0.0", "MARGIN_CONTRIB    = 0.0")]))),
    ("every non-zero GAAP margin guide through the frozen step", lambda: run(mod=module(STEP))),
    ("rule T without fiscal 2008, the first change", lambda: run(eng=rule_t_without_2008()[0], mod=module([]))),
    ("every data signal at its BEAR value", lambda: run(eng=sigs("bear"))),
    ("every data signal at its XBULL value", lambda: run(eng=sigs("xbull"))),
]
base = run(tag="base")
for d, (st, sg) in base.items():
    a = json.load(open(os.path.join(B.OUT, d, "analysis.json"), encoding="utf-8"))
    assert a["classification"]["price_state"] == st, d
if K == 1:
    print("base", dict(collections.Counter(v[0] for v in base.values())), dict(collections.Counter(v[1] for v in base.values())))
for j, (name, fn) in enumerate(V):
    if j % N != K - 1 or (ONLY and j + 1 not in ONLY):
        continue
    r = fn()
    ch = [d for d in DATES if r[d][0] != base[d][0]]
    mv = collections.Counter(f"{base[d][0]} to {r[d][0]}" for d in ch)
    print(f"{j + 1:>2} | {name} | {len(ch)} classes" + (f" ({ch[0]} to {ch[-1]}: {dict(mv)})" if ch else "") + f" | {sum(r[d][1] != base[d][1] for d in DATES)} tiers "
          f"{dict(collections.Counter(r[d][1] for d in DATES if r[d][1] != base[d][1]))}")
