#!/usr/bin/env python3
"""How far each CSCO 2014-2017 judgement call moves the classes: rebuild the 208 dates with one encoding changed (in a scratch folder)
and classify offline with retro_tool's own classifier. No outcome is read. Give variant indexes to run a part (parts can run side by side).

    python3 retro/generators/csco/sens_csco_1417.py <scratch-out> [variant index ...]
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
dates = weekly_dates("2014-01-06", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 208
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
    """The history with some years' EPS replaced, in the vintages and in the Q4 prints' full years."""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        v["eps_normalized"].update({y: x for y, x in new.items() if y in v["eps_normalized"]})
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and str(a["fy"]) in new:
            a["eps_normalized"] = new[str(a["fy"])]
    return f


NONGAAP = {"2006": 1.10, "2007": 1.34, "2008": 1.56, "2009": 1.35, "2010": 1.61, "2011": 1.62, "2012": 1.85, "2013": 2.02, "2014": 2.06, "2015": 2.21,
          "2016": 2.36, "2017": 2.39}   # as the Q4 releases print them (FY16 and FY17 excluding the video business sold)


V = {}
RG = [i for i, g in enumerate(facts0["guides"]) if "row" in g]
# 0. the releases' ranges unused: the latest quarter's growth stands on every date
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if "row" not in g]
V["the revenue ranges unused: the latest quarter's growth"] = (f, engine0, B)
# 1. the ranges that leave out the sold video business put on the reported year-ago quarter (derived for this test only: the release's own
#    dollar figure for that business in the year-ago quarter, taken off the base the growth is applied to)
f = copy.deepcopy(facts0)
CPE_M = {"Q2 FY16": (361, 11936), "Q3 FY16": (519, 12137), "Q4 FY16": (487, 12843), "Q1 FY17": (411, 12682), "Q2 FY17": (93, 11927)}
for i in RG:
    g = f["guides"][i]
    if g["quarter"] in CPE_M:
        out, base_m = CPE_M[g["quarter"]]
        assert any(p["raw"]["sales_m"] == base_m for p in facts0["prints"]), g["quarter"]
        g["yoy_pct"] = [round(((1 + x / 100) * (base_m - out) / base_m - 1) * 100, 1) for x in g["yoy_pct"]]
V["the ranges put on the reported year-ago quarter"] = (f, engine0, B)
# 2. the quarter's guided GAAP operating margin (its midpoint, from the Q4 FY16 release) read as method r2's step from the year-ago
#    quarter's operating margin, in place of no step
MG = {"Q1 FY17": (21, 22), "Q2 FY17": (22.5, 23.5), "Q3 FY17": (23, 24), "Q4 FY17": (22.5, 23.5), "Q1 FY18": (23.5, 24.5), "Q2 FY18": (23, 24)}
f = copy.deepcopy(facts0)
om = {p["quarter"]: p["op_margin"] for p in facts0["prints"]}
for i in RG:
    g = f["guides"][i]
    if g["quarter"] in MG:
        a = om[f"{g['quarter'][:5]}{int(g['quarter'][5:]) - 1:02d}"]
        step = (sum(MG[g["quarter"]]) / 2 - a) / a * 100
        g["yoy_pct"] = [round(x + step, 2) for x in g["yoy_pct"]]
V["a step from the quarters' GAAP operating margin guides"] = (f, engine0, B)
# 3. the 10-Q's 'decline' of 2014-02-21 and 2013-11-22 read as 0%
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g["published"] >= "2013-11-01" and "row" not in g:
        g["yoy_pct"] = [0.0, 0.0]
V["the 10-Qs' 'decline' read as 0%"] = (f, engine0, B)
# 4. FY2014-FY2017 without their listed one-offs: derived for this test only (pre-tax items taxed at the year's own rate; no company figure
#    excludes only them): FY14 +655 +418 +416, FY15 +489 +188 -164, FY16 +267 -253 and 593 of tax benefits, FY17 +756
V["FY14-FY17 without their one-offs (derived)"] = (eps_at({
    "2014": round(1.49 + (655 + 418 + 416) * (1 - 0.1917) / 5281, 2), "2015": round(1.75 + (489 + 188 - 164) * (1 - 0.1982) / 5146, 2),
    "2016": round(2.11 + ((267 - 253) * (1 - 0.1688) - 593) / 5088, 2), "2017": round(1.90 + 756 * (1 - 0.218) / 5049, 2)}), engine0, B)
# 5. every year at the releases' non-GAAP EPS (without share-based compensation and amortization), FY2004-FY2005 GAAP
V["FY2006-FY2017 at the releases' non-GAAP EPS"] = (eps_at(NONGAAP), engine0, B)
# 6./7. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-48.0", "-2840.0", "37.0", "69.0", "-5200.0")), ("XBULL", ("55.0", "1380.0", "-9.0", "-33.0", "2440.0"))):
    i0, i1 = engine0.index("SIGNALS = ["), engine0.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = engine0[i0:i1]
    for key, val in zip(('float(LATEST["sales_pct"])', 'float(LATEST["gross_margin_bp"])', 'float(LATEST["opex_gap_pp"])',
                         'float(LATEST["inventory_gap_pp"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])'), vals):
        assert blk.count(key) == 1, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, engine0[:i0] + blk + engine0[i1:], B)
# 8. a five-year P/E window
V["a five-year P/E window"] = (facts0, engine0, variant(
    ("window = [d for d in days if d > minus_years(as_of, 10) and", "window = [d for d in days if d > minus_years(as_of, 5) and")))
# 9. the frozen thresholds' data signals as built, with no dividend (the dividend enters text and the conservative return only)
f = copy.deepcopy(facts0)
f["dividends"] = []
for v in f["history_vintages"]:
    v["dividend_annual"] = 0.0
V["no dividend"] = (f, engine0, B)
# 10. CLOUD and the 2015 themes left out of the text
V["CLOUD read as out of scope"] = (facts0, engine0, variant(('if "CLOUD" in {k for _, k, _ in live}:', "if False:")))
# 11. FY2013's tax benefits and FY2011's charges taken out as well, as in the 2010-2013 test
V["FY11 at $1.29 and FY13 at $1.68 (derived)"] = (eps_at({"2011": 1.29, "2013": 1.68}), engine0, B)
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
