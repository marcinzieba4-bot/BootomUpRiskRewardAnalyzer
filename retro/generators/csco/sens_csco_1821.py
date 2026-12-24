#!/usr/bin/env python3
"""How far each CSCO 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in a scratch folder)
and classify offline with retro_tool's own classifier. No outcome is read. Give variant indexes to run a part (parts can run side by side).

    python3 retro/generators/csco/sens_csco_1821.py <scratch-out> [variant index ...]
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT, only = sys.argv[1], sys.argv[2:]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_csco as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("CSCO"), load_series("^GSPC")
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()
src = open(B.__file__, encoding="utf-8").read()


def classify_all(facts, engine, tag, mod=B):
    out = os.path.join(OUT, tag)
    shutil.rmtree(out, ignore_errors=True)
    res = {}
    for d in dates:
        with contextlib.redirect_stdout(io.StringIO()):
            mod.build(d, facts, raw, spx, engine, out)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    shutil.rmtree(out, ignore_errors=True)
    return res


def variant(*pairs):
    s = src
    for old, new in pairs:
        assert s.count(old) == 1, old
        s = s.replace(old, new)
    m = types.ModuleType("build_csco_variant")
    m.__file__ = B.__file__
    exec(compile(s, B.__file__, "exec"), m.__dict__)
    return m


def eps_at(new):
    """The history with some years' EPS replaced, in the vintages and in the Q4 prints' full years; a figure for FY2018 brings the year back."""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        for y, x in new.items():
            if y in v["eps_normalized"] or y in v.get("eps_excluded", {}):
                v["eps_normalized"][y] = x
                v.get("eps_excluded", {}).pop(y, None)
        v["eps_normalized"] = dict(sorted(v["eps_normalized"].items()))
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and str(a["fy"]) in new:
            a["eps_normalized"] = new[str(a["fy"])]
    return f


NONGAAP = {"2006": 1.10, "2007": 1.34, "2008": 1.56, "2009": 1.35, "2010": 1.61, "2011": 1.62, "2012": 1.85, "2013": 2.02, "2014": 2.06, "2015": 2.21,
           "2016": 2.36, "2017": 2.39, "2018": 2.60, "2019": 3.10, "2020": 3.21, "2021": 3.22}   # as the Q4 releases print them (FY16, FY17 and
#                                                                                    FY19 excluding the video businesses sold)
V = {}
RG = [i for i, g in enumerate(facts0["guides"]) if "row" in g and g["published"] >= "2018-01-01"]
# 0. FY2018 without the Tax Act's charge (derived for this test only: (110 + 10,400) / 4,881 = $2.15), so the year and its days are back
V["FY2018 at $2.15 without the Tax Act's charge (derived)"] = (eps_at({"2018": round((110 + 10400) / 4881, 2)}), engine0, B)
# 1. FY2018 kept at GAAP: a stress, against the AAPL FY2002 test
V["FY2018 kept at GAAP $0.02 (a stress)"] = (eps_at({"2018": 0.02}), engine0, B)
# 2. the fiscal-year EPS and revenue guides unused: FY2021's $2.50 stands for FY2022
f = copy.deepcopy(facts0)
f["fy_guides"] = []
V["the FY2022 guide unused"] = (f, engine0, B)
# 3. FY2019-FY2021 without their listed one-offs (derived for this test only; pre-tax items taxed at the year's own rate): FY19 the $872M
#    tax charge, $322M of restructuring and the $400M settlement, FY20 $481M and FY21 $886M of restructuring
ONE19 = {"2019": round(2.61 + (872 + (322 - 400) * (1 - 0.2025)) / 4453, 2), "2020": round(2.64 + 481 * (1 - 0.1973) / 4254, 2),
         "2021": round(2.50 + 886 * (1 - 0.2014) / 4236, 2)}
V["FY19-FY21 without their one-offs (derived)"] = (eps_at(ONE19), engine0, B)
# 4. FY2014-FY2017 without theirs as well (the 2014-2017 test's figures)
V["FY14-FY17 without their one-offs (derived)"] = (eps_at({"2014": 1.72, "2015": 1.83, "2016": 2.00, "2017": 2.02}), engine0, B)
# 5. every year at the releases' non-GAAP EPS, the FY2022 guide at its non-GAAP range's midpoint ($3.38-3.45)
f = eps_at(NONGAAP)
for g in f["fy_guides"]:
    assert g["display"] == "Non-GAAP EPS $3.38 - $3.45", g["display"]
    g.update(eps_range=[3.38, 3.45], eps_center=3.415)
V["every year at the releases' non-GAAP EPS"] = (f, engine0, B)
# 6. the releases' ranges unused: the latest quarter's growth stands on every date
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if "row" not in g]
V["the revenue ranges unused: the latest quarter's growth"] = (f, engine0, B)
# 7. the ranges that leave out the sold video software business put on the reported year-ago quarter (the releases' own dollar figures)
f = copy.deepcopy(facts0)
SPVSS_M = {"Q2 FY19": (230, 11887), "Q3 FY19": (219, 12463), "Q4 FY19": (206, 12844), "Q1 FY20": (168, 13072)}
for i in RG:
    g = f["guides"][i]
    if g["quarter"] in SPVSS_M:
        out, base_m = SPVSS_M[g["quarter"]]
        assert any(p["raw"]["sales_m"] == base_m for p in facts0["prints"]), g["quarter"]
        g["yoy_pct"] = [round(((1 + x / 100) * (base_m - out) / base_m - 1) * 100, 1) for x in g["yoy_pct"]]
V["the ranges put on the reported year-ago quarter"] = (f, engine0, B)
# 8. the quarter's guided GAAP operating margin (its midpoint) read as a step from the year-ago quarter's operating margin
MG = {"Q2 FY18": (23, 24), "Q3 FY18": (24, 25), "Q4 FY18": (24, 25), "Q1 FY19": (27.5, 28.5), "Q2 FY19": (24.5, 25.5), "Q3 FY19": (25.5, 26.5), "Q4 FY19": (26, 27),
      "Q1 FY20": (25.5, 26.5), "Q2 FY20": (27, 28), "Q3 FY20": (26, 27), "Q4 FY20": (25.5, 26.5), "Q1 FY21": (18, 19), "Q2 FY21": (24.5, 25.5),
      "Q3 FY21": (27, 28), "Q4 FY21": (25.5, 26.5), "Q1 FY22": (25, 26), "Q2 FY22": (26, 27)}
f = copy.deepcopy(facts0)
om = {p["quarter"]: p["op_margin"] for p in facts0["prints"]}
for g in f["guides"]:
    if g["quarter"] in MG:
        a = om[f"{g['quarter'][:5]}{int(g['quarter'][5:]) - 1:02d}"]
        step = (sum(MG[g["quarter"]]) / 2 - a) / a * 100
        g["yoy_pct"] = [round(x + step, 2) for x in g["yoy_pct"]]
V["a step from the quarters' GAAP operating margin guides"] = (f, engine0, B)
# 9./10. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-48.0", "-2840.0", "37.0", "69.0", "-5200.0")), ("XBULL", ("55.0", "1380.0", "-9.0", "-33.0", "2440.0"))):
    i0, i1 = engine0.index("SIGNALS = ["), engine0.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = engine0[i0:i1]
    for key, val in zip(('float(LATEST["sales_pct"])', 'float(LATEST["gross_margin_bp"])', 'float(LATEST["opex_gap_pp"])',
                         'float(LATEST["inventory_gap_pp"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])'), vals):
        assert blk.count(key) == 1, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, engine0[:i0] + blk + engine0[i1:], B)
# 11. a five-year P/E window
V["a five-year P/E window"] = (facts0, engine0, variant(
    ("window = [d for d in days if d > minus_years(as_of, 10) and", "window = [d for d in days if d > minus_years(as_of, 5) and")))
# 12. the frozen thresholds' data signals as built, with no dividend (the dividend enters text and the conservative return only)
f = copy.deepcopy(facts0)
f["dividends"] = []
for v in f["history_vintages"]:
    v["dividend_annual"] = 0.0
V["no dividend"] = (f, engine0, B)
# 13. CLOUD left out of the text
V["CLOUD read as out of scope"] = (facts0, engine0, variant(('if "CLOUD" in {k for _, k, _ in live}:', "if False:")))
run = {k: x for i, (k, x) in enumerate(V.items()) if not only or str(i) in only}
tag = "".join(only)
base = classify_all(facts0, engine0, "main" + tag)
if not only or "0" in only:
    for i in (0, 1):
        c = {}
        for d in dates:
            c[base[d][i]] = c.get(base[d][i], 0) + 1
        print("main:", c)
for name, (f, e, mod) in run.items():
    r = classify_all(f, e, "v" + tag, mod)
    ch, mv, tm = [d for d in dates if r[d][0] != base[d][0]], {}, {}
    for d in dates:
        for i, m in ((0, mv), (1, tm)):
            if r[d][i] != base[d][i]:
                m[f"{base[d][i]}->{r[d][i]}"] = m.get(f"{base[d][i]}->{r[d][i]}", 0) + 1
    print(f"{name}: {len(ch)} classes {mv}, {sum(tm.values())} tiers {tm}", (ch[0], ch[-1]) if ch else "", flush=True)
