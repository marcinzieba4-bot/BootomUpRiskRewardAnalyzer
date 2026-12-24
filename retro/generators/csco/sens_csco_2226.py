#!/usr/bin/env python3
"""How far each CSCO 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (in a scratch folder)
and classify offline with retro_tool's own classifier. No outcome is read. Give variant indexes to run a part (parts can run side by side).

    python3 retro/generators/csco/sens_csco_2226.py <scratch-out> [variant index ...]
"""
import contextlib, copy, io, json, os, re, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT, only = sys.argv[1], sys.argv[2:]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_csco as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("CSCO"), load_series("^GSPC")
dates = weekly_dates("2022-01-03", "2026-12-18", sorted(raw), facts0["prints"])
assert len(dates) == 259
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
           "2016": 2.36, "2017": 2.39, "2018": 2.60, "2019": 3.10, "2020": 3.21, "2021": 3.22,
          "2022": 3.36, "2023": 3.89, "2024": 3.73, "2025": 3.81, "2026": 4.33}   # as the Q4 releases print them (FY16, FY17 and
#                                                                                    FY19 excluding the video businesses sold)
V = {}
RG = [i for i, g in enumerate(facts0["guides"]) if "row" in g and g["published"] >= "2022-01-01"]
# 0. FY2018 without the Tax Act's charge (derived for this test only: (110 + 10,400) / 4,881 = $2.15), so the year and its days are back
V["FY2018 at $2.15 without the Tax Act's charge (derived)"] = (eps_at({"2018": round((110 + 10400) / 4881, 2)}), engine0, B)
# 1. FY2018 kept at GAAP: a stress, against the AAPL FY2002 test
V["FY2018 kept at GAAP $0.02 (a stress)"] = (eps_at({"2018": 0.02}), engine0, B)
# 2. the fiscal-year EPS and revenue guides unused: the last full year's EPS stands
f = copy.deepcopy(facts0)
f["fy_guides"] = []
V["the fiscal-year guides unused"] = (f, engine0, B)
# 3. FY2019-FY2021 without their listed one-offs (derived for this test only; pre-tax items taxed at the year's own rate): FY19 the $872M
#    tax charge, $322M of restructuring and the $400M settlement, FY20 $481M and FY21 $886M of restructuring
ONE19 = {"2019": round(2.61 + (872 + (322 - 400) * (1 - 0.2025)) / 4453, 2), "2020": round(2.64 + 481 * (1 - 0.1973) / 4254, 2),
         "2021": round(2.50 + 886 * (1 - 0.2014) / 4236, 2)}
V["FY19-FY21 without their one-offs (derived)"] = (eps_at(ONE19), engine0, B)
# 4. FY2022-FY2026 without theirs (derived for this test only; pre-tax items taxed at the year's own rate): FY22 $6M, FY23 $531M and FY24 $789M
#    of restructuring; FY25 $744M, the $355M supplier settlement (less its $82M of tax) and the $720M tax benefit (on the 10-K's $2.55, the
#    release's $2.61 without the settlement); FY26 $693M and $1,245M of other income, mostly gains on investments
ONE22 = {"2022": round(2.82 + 6 * (1 - 0.1841) / 4192, 2), "2023": round(3.07 + 531 * (1 - 0.1766) / 4105, 2),
         "2024": round(2.54 + 789 * (1 - 0.1564) / 4062, 2), "2025": round(2.55 + (744 * (1 - 0.0829) + 355 - 82 - 720) / 3998, 2),
         "2026": round(3.33 + (693 - 1245) * (1 - 0.1713) / 3987, 2)}
V["FY22-FY26 without their one-offs (derived)"] = (eps_at(ONE22), engine0, B)
# 5. every year at the releases' non-GAAP EPS, the fiscal-year guides at their non-GAAP ranges' midpoints
f = eps_at(NONGAAP)
for g in f["fy_guides"]:
    m = re.match(r"Non-GAAP EPS \$([\d.]+) [-–] \$([\d.]+)", g["display"])
    lo, hi = float(m.group(1)), float(m.group(2))
    g.update(eps_range=[lo, hi], eps_center=round((lo + hi) / 2, 4))
V["every year at the releases' non-GAAP EPS"] = (f, engine0, B)
# 6. the releases' ranges unused: the latest quarter's growth stands on every date
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if "row" not in g]
V["the revenue ranges unused: the latest quarter's growth"] = (f, engine0, B)
# 7. the FY2025 10-K's revision of the Q4 FY25 release unused (the print's quarter as released; the 10-K's year stays)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    p.pop("restated", None)
V["the revision of the Q4 FY25 print unused"] = (f, engine0, B)
# 8. the quarter's guided GAAP operating margin (its midpoint) read as a step from the year-ago quarter's operating margin
MG = {"Q2 FY22": (26, 27), "Q3 FY22": (26.5, 27.5), "Q4 FY22": (25, 27), "Q1 FY23": (25.5, 26.5), "Q2 FY23": (22.5, 23.5), "Q3 FY23": (25.5, 26.5),
      "Q4 FY23": (26.5, 27.5), "Q1 FY24": (27, 28), "Q2 FY24": (22.5, 23.5), "Q3 FY24": (20.5, 21.5), "Q4 FY24": (18.5, 19.5), "Q1 FY25": (14, 15),
      "Q2 FY25": (20, 21), "Q3 FY25": (21, 22), "Q4 FY25": (22, 23), "Q1 FY26": (21.5, 22.5), "Q2 FY26": (22.5, 23.5), "Q3 FY26": (24, 25),
      "Q4 FY26": (23, 24), "Q1 FY27": (28, 29), "Q2 FY27": (27, 28)}
f = copy.deepcopy(facts0)
om = {p["quarter"]: p["op_margin"] for p in facts0["prints"]}
for g in f["guides"]:
    if g["quarter"] in MG:
        a = om[f"{g['quarter'][:5]}{int(g['quarter'][5:]) - 1:02d}"]
        step = (sum(MG[g["quarter"]]) / 2 - a) / a * 100
        g["yoy_pct"] = [round(x + step, 2) for x in g["yoy_pct"]]
        if "usd_b" in g:                   # a dollar range: the step goes into the growth, the dollars leave the test
            del g["usd_b"], g["year_ago_m"]
            g["row"] = "Revenue"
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
