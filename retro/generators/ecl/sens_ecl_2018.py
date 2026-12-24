#!/usr/bin/env python3
"""How far each ECL 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder, four processes) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/ecl/sens_ecl_2018.py <scratch-out> [part of a variant's name]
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
raw, spx = load_series("ECL"), load_series("^GSPC")
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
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
json.dump(base, open(os.path.join(OUT, "main_ecl_2018.json"), "w"), indent=0)
V = {}


OLD = '    fwd = [latest["fc_pct"]] * 2\n'
by = lambda d: variant_module(OLD, f'    fwd = [{d!r}.get(latest["quarter"], latest["fc_pct"])] * 2\n')
# 1. the releases' growth adjusted for acquisitions and divestitures, as stated; 2. sales as reported
ACQ = {"Q3 2017": 3, "Q4 2017": 6, "Q1 2018": 6, "Q2 2018": 5, "Q3 2018": 7, "Q4 2018": 6, "Q1 2019": 3, "Q2 2019": 4, "Q3 2019": 2, "Q4 2019": 1,
       "Q1 2020": 2, "Q2 2020": -14, "Q3 2020": -8, "Q4 2020": -8, "Q1 2021": -8, "Q2 2021": 12, "Q3 2021": 8}
V["BASE on growth adjusted for acquisitions, as stated, in every quarter"] = (facts0, engine0, by(ACQ))
V["BASE on the latest quarter's sales growth as reported"] = (facts0, engine0, variant_module(OLD, '    fwd = [latest["sales_pct"]] * 2\n'))
# 3. the supply sales to the separated business (Corporate) out of both quarters
CORP = {"Q2 2020": (12.3, 0), "Q3 2020": (48.2, 0), "Q4 2020": (41.9, 0), "Q1 2021": (33.2, 0), "Q2 2021": (35.0, 12.3), "Q3 2021": (35.9, 47.2)}
raw_ = {p["quarter"]: p["raw"] for p in facts0["prints"]}
V["BASE without the supply sales to ChampionX"] = (facts0, engine0, by(
    {q: round(((raw_[q]["fc_m"] - a) / (raw_[q]["fc_prior_m"] - b) - 1) * 100, 1) for q, (a, b) in CORP.items()}))
# 4. the Q1 2020 print on the continuing basis of the 8-K of 2020-07-24, exhibit 99.4 (3,039.8 against 2,918.9), on 2020-07-24
V["Q1 2020's growth from continuing operations on 2020-07-24"] = (facts0, engine0, variant_module(
    OLD, '    fwd = [round((3039.8 / 2918.9 - 1) * 100, 1) if as_of == "2020-07-24" else latest["fc_pct"]] * 2\n'))
# 5. no net buyback term
e = engine0
a_ = 'BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0'
assert e.count(a_) == 1
V["no net buyback term"] = (facts0, e.replace(a_, a_ + '\nBUYBACK = 0.0'), B)
# 6. GAAP EPS in every year of the history (continuing operations where the vintage is), the ranges kept
f = copy.deepcopy(facts0)
GAAP = {"2003": 0.99, "2004": 1.09, "2005": 1.23, "2006": 1.43, "2007": 1.70, "2008": 1.80, "2009": 1.74, "2010": 2.23, "2011": 1.91, "2012": 2.35,
        "2013": 3.16, "2014": 3.93, "2015": 3.32, "2016": 4.14}
LATE = {("2017", 4.69): 5.13, ("2017", 4.68): 5.12, ("2017", 4.1): 4.60, ("2018", 5.25): 4.88, ("2018", 4.58): 4.27, ("2019", 5.82): 5.33,
        ("2019", 5.12): 4.87, ("2020", 4.02): 3.33}
for v in f["history_vintages"]:
    for y in v["eps_normalized"]:
        v["eps_normalized"][y] = GAAP.get(y) or LATE.get((y, v["eps_normalized"][y]), v["eps_normalized"][y])
for p in f["prints"]:
    if "fy_actual" in p:
        x = p["fy_actual"]
        x["eps_normalized"] = GAAP.get(str(x["fy"])) or LATE.get((str(x["fy"]), x["eps_normalized"]), x["eps_normalized"])
V["GAAP EPS in every year of the history"] = (f, engine0, B)
# 7. ... and the ranges less the special charges the releases quantify per share, midpoint (a derived figure; discrete tax items mostly unquantified)
f = copy.deepcopy(f)
NET = {("Q3 2017 release", 2017): .08, ("8-K of 2018-01-23", 2017): -.43, ("8-K of 2018-01-23", 2018): .135, ("Q4 2017 release", 2018): .135,
       ("Q1 2018 release", 2018): .135, ("Q2 2018 release", 2018): .35, ("Q3 2018 release", 2018): .40, ("8-K of 2019-02-04", 2018): .24,
       ("8-K of 2019-02-04", 2019): .40, ("Q4 2018 release", 2019): .40, ("Q1 2019 release", 2019): .45, ("Q2 2019 release", 2019): .65,
       ("Q3 2019 release", 2019): .65, ("Q4 2019 release", 2020): .50}
for g in f["guides"]:
    if "eps_guide" in g:
        g["eps_guide"] = [round(x - NET.get((g["doc"], g["fy"]), 0), 3) for x in g["eps_guide"]]
V["GAAP history and the ranges less the expected special items"] = (f, engine0, B)
# 8. no EPS guide at all
f = copy.deepcopy(facts0)
f["guides"] = []
V["no EPS guide"] = (f, engine0, B)
# 9./10. the 2020 range withdrawn only by the release that says guidance 'remains suspended' (2020-04-28), or never
f = copy.deepcopy(facts0)
w = next(g for g in f["guides"] if "withdrawn_quote" in g)
q1 = next(g for g in f["guides"] if g["doc"] == "Q1 2020 release")
q1["withdrawn_quote"] = w.pop("withdrawn_quote")
V["the 2020 range withdrawn on 2020-04-28, not 2020-03-18"] = (f, engine0, B)
f = copy.deepcopy(f)
next(g for g in f["guides"] if "withdrawn_quote" in g).pop("withdrawn_quote")
V["the 2020 range never withdrawn"] = (f, engine0, B)
# 11. 2021's words read as a number: 'above 2019 results from continuing operations' as $5.12 from the Q4 2020 release
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g["fy"] == 2021:
        g.update(eps_guide=[5.12, 5.12], eps_guide_note="a bound read as a number")
V["2021 at the bound of the words, 2019's $5.12"] = (f, engine0, B)
# 12. the two recasts of July and September 2020 ignored: 2010-2019 stay as the FY2019 10-K prints them until FY2020's print
KEEP = ("eps_normalized", "revenue_usd_b", "diluted_shares_m")
f = copy.deepcopy(facts0)
vs = {v["published"]: v for v in f["history_vintages"]}
for d in ("2020-07-24", "2020-09-28"):
    vs[d].update({k: copy.deepcopy(vs["2020-03-02"][k]) for k in KEEP})
V["the recasts of 2020 ignored until the FY2020 print"] = (f, engine0, B)
# 13. no seam: growth across the last year with ChampionX and the first without it left out of BEAR, BULL and XBULL (years with it dropped from the
# growth rules, kept in the P/E window)
e = engine0
a_ = 'EPS_YOY           = ['
assert e.count(a_) == 1 and e.count("_FY = sorted(EPS_NORM)") == 1
cut = "_FY = sorted(EPS_NORM)"
V["growth rules on the years from continuing operations only (no seam)"] = (facts0, e.replace(
    cut, "_FY = [y for y in sorted(EPS_NORM) if y >= (2018 if EPS_NORM.get(2018) == 4.58 and EPS_NORM.get(2017) == 4.68 else 2017 if EPS_NORM.get(2017) == 4.1 else 0)]"),
    B)
# 14. continuing operations from the split-off itself: the July 2020 vintage in force from 2020-06-03
f = copy.deepcopy(facts0)
v = next(v for v in f["history_vintages"] if v["published"] == "2020-07-24")
v["published"] = "2020-06-03"
f["sources"][v["sources"][0]]["published"] = "2020-06-03"
for k in ("eps_published", "shares_published"):
    v[k] = {y: min(x, "2020-06-03") for y, x in v[k].items()}
V["the July 2020 recast in force from the split-off (2020-06-03)"] = (f, engine0, B)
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
