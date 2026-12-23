#!/usr/bin/env python3
"""How far each ECL 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (in memory, into a
scratch folder, four processes) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/ecl/sens_ecl_2022.py <scratch-out> [part of a variant's name]
"""
import contextlib, copy, functools, io, json, multiprocessing, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_ecl as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402

T.chart = functools.lru_cache(None)(T.chart)     # build() reads it once a date and never changes it
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = {d: v for d, v in load_series("ECL").items() if d >= "2011-01-01"}, load_series("^GSPC")   # the ten-year windows need no earlier price
dates = weekly_dates("2022-01-03", "2026-12-18", sorted(raw), facts0["prints"])
assert len(dates) == 259
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_ecl with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_ecl_variant")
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
json.dump(base, open(os.path.join(OUT, "main_ecl_2022.json"), "w"), indent=0)
V = {}


OLD = '    fwd = [latest["fc_pct"]] * 2\n'
by = lambda d: variant_module(OLD, f'    fwd = [{d!r}.get(latest["quarter"], latest["fc_pct"])] * 2\n')
# 1. the releases' growth adjusted for acquisitions and divestitures (from 2023 "organic"), as stated; 2. sales as reported (2026's guides stay)
ORG = {"Q3 2021": 8, "Q4 2021": 9, "Q1 2022": 12, "Q2 2022": 13, "Q3 2022": 13, "Q4 2022": 12, "Q1 2023": 13, "Q2 2023": 9, "Q3 2023": 7, "Q4 2023": 6,
       "Q1 2024": 5, "Q2 2024": 4, "Q3 2024": 4, "Q4 2024": 4, "Q1 2025": 3, "Q2 2025": 3, "Q3 2025": 3, "Q4 2025": 3, "Q1 2026": 4, "Q2 2026": 5, "Q3 2026": 7}
V["BASE on organic growth, as stated, in every quarter without a guide"] = (facts0, engine0, by(ORG))
V["BASE on the latest quarter's sales growth as reported"] = (facts0, engine0, variant_module(OLD, '    fwd = [latest["sales_pct"]] * 2\n'))


def strip(*keys, when=lambda g: True):
    f = copy.deepcopy(facts0)
    for g in f["guides"]:
        if when(g):
            for k in keys:
                g.pop(k, None)
    return f


# 3. to 6. the 2026 guides in numbers
V["2026's organic guides unread (the latest quarter's fixed-currency growth)"] = (strip("fy_organic", "q_organic"), engine0, B)
f = copy.deepcopy(facts0)
next(g for g in f["guides"] if g["doc"] == "Q1 2026 release").update(fy_organic=[5.0, 5.5], fy_organic_quote="the slides' halves, +4% and +6% to 7%")
V["2026 organic at 5.0-5.5% from the Q1 2026 slides' two halves"] = (f, engine0, B)
V["the second-half range unread (3-4% for the year stands to the Q3 2026 print)"] = (strip("q_organic", when=lambda g: g["doc"] == "Q2 2026 release"), engine0, B)
V["2026's margin guide unread"] = (strip("margin_step_bp", "margin_pct"), engine0, B)
f = strip("margin_step_bp", "margin_pct", "fy_organic", "q_organic")
V["none of 2026's sales and margin guides"] = (f, engine0, B)
# 7. no net buyback term
e = engine0
a_ = 'BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0'
assert e.count(a_) == 1
V["no net buyback term"] = (facts0, e.replace(a_, a_ + '\nBUYBACK = 0.0'), B)
# 8. 2021's growth range unread: 2020's $4.02 stands to the Q4 2021 print
V["2021's growth range unread"] = (strip("eps_guide", when=lambda g: g["fy"] == 2021), engine0, B)


def words(d):
    """EPS words read as a number: {release: EPS}."""
    f = copy.deepcopy(facts0)
    for g in f["guides"]:
        if g["doc"] in d:
            g.update(eps_guide=[d[g["doc"]]] * 2, eps_guide_note="words read as a number")
    return f


# 9. 2022's 'low-teens' as +13% on $4.69, then 'modest gains' as +3%; 10. 2023 as the reported quarters plus the fourth quarter's range
V["2022's words as numbers (+13%, then +3% on $4.69)"] = (words({"Q4 2021 release": 5.30, "Q1 2022 release": 5.30, "Q2 2022 release": 4.83, "Q3 2022 release": 4.50}),
                                                         engine0, B)
V["2023 from the Q3 2023 print as three quarters plus the fourth quarter's range ($5.19)"] = (words({"Q3 2023 release": 5.19}), engine0, B)
V["2023 at +10%, then +15% on $4.49 (its growth words)"] = (words({"Q4 2022 release": 4.94, "Q1 2023 release": 4.94, "Q2 2023 release": 5.16, "Q3 2023 release": 5.19}),
                                                         engine0, B)
# 11. GAAP EPS in every year of the history (continuing operations where the vintage is), the ranges kept
f = copy.deepcopy(facts0)
GAAP = {"2003": 0.99, "2004": 1.09, "2005": 1.23, "2006": 1.43, "2007": 1.70, "2008": 1.80, "2009": 1.74, "2010": 2.23, "2011": 1.91, "2012": 2.35,
        "2013": 3.16, "2014": 3.93, "2015": 3.32, "2016": 4.14, "2021": 3.91, "2022": 3.81, "2023": 4.79, "2024": 7.37, "2025": 7.28}
LATE = {("2017", 4.1): 4.60, ("2018", 4.58): 4.27, ("2019", 5.12): 4.87, ("2020", 4.02): 3.33}
for v in f["history_vintages"]:
    for y in v["eps_normalized"]:
        v["eps_normalized"][y] = GAAP.get(y) or LATE.get((y, v["eps_normalized"][y]), v["eps_normalized"][y])
for p in f["prints"]:
    if "fy_actual" in p:
        x = p["fy_actual"]
        x["eps_normalized"] = GAAP.get(str(x["fy"])) or LATE.get((str(x["fy"]), x["eps_normalized"]), x["eps_normalized"])
V["GAAP EPS in every year of the history"] = (f, engine0, B)
# 12. ... and the ranges less the special items the releases quantify per share, midpoint (a derived figure; discrete tax items unquantified)
f = copy.deepcopy(f)
NET = {"8-K of 2022-01-20": .78, "Q4 2023 release": .125, "Q1 2024 release": .15, "Q2 2024 release": .25, "Q3 2024 release": -.59, "Q4 2024 release": .275,
       "Q1 2025 release": .275, "Q2 2025 release": .275, "Q3 2025 release": .34, "Q4 2025 release": .575, "8-K of 2026-03-20": .575, "Q1 2026 release": .625,
       "Q2 2026 release": .775, "Q3 2026 release": .83}
for g in f["guides"]:
    if "eps_guide" in g and g["doc"] in NET:
        g["eps_guide"] = [round(x - NET[g["doc"]], 3) for x in g["eps_guide"]]
V["GAAP history and the ranges less the expected special items"] = (f, engine0, B)
# 13. no EPS guide at all
V["no EPS guide"] = (strip("eps_guide"), engine0, B)
# 14. no seam: the years with ChampionX (to 2016) left out of BEAR, BULL and XBULL, kept in the P/E window
e = engine0
cut = "_FY = sorted(EPS_NORM)"
assert e.count(cut) == 1
V["growth rules on the years from continuing operations only (no seam)"] = (facts0, e.replace(cut, "_FY = [y for y in sorted(EPS_NORM) if y >= 2017]"), B)
# 15. a five-year P/E window
WIN = '    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]\n'
V["a five-year P/E window"] = (facts0, engine0, variant_module(WIN, WIN.replace("10)", "5)")))
# 16./17. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-1.0", "-35.0", "-1.0", "-210.0", "-190.0")), ("XBULL", ("18.0", "30.0", "15.0", "80.0", "120.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["fc_pct"])', '_f(LATEST["eps_pct"])', '_f(LATEST["sales_pct"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else _f(LATEST["op_margin_bp"])',
                         '_f(LATEST["gross_margin_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)


if len(sys.argv) > 2:                             # only the variants whose name holds the text given
    V = {k: x for k, x in V.items() if sys.argv[2] in k}


def one(name):
    f, e, m = V[name]
    return name, diff(base, classify_all(f, e, "v" + str(list(V).index(name)), m))


with multiprocessing.get_context("fork").Pool(4) as pool:
    for name, (c, t, mv, span) in pool.imap(one, list(V)):
        print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
