#!/usr/bin/env python3
"""How far each CSCO 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in a scratch folder)
and classify offline with retro_tool's own classifier. No outcome is read. Give variant indexes to run a part (parts can run side by side).

    python3 retro/generators/csco/sens_csco_1013.py <scratch-out> [variant index ...]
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
dates = weekly_dates("2010-01-04", "2013-12-31", sorted(raw), facts0["prints"])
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
    """The history with some years' EPS replaced, in the vintages and in the Q4 prints' full years."""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        v["eps_normalized"].update({y: x for y, x in new.items() if y in v["eps_normalized"]})
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and str(a["fy"]) in new:
            a["eps_normalized"] = new[str(a["fy"])]
    return f


V = {}
# 0. the 10-Q's 'relatively flat' as words only: the latest quarter's growth stands
f = copy.deepcopy(facts0)
for g in f["guides"]:
    g.pop("yoy_pct", None)
V["the Q4 FY11 'relatively flat' as words, not 0%"] = (f, engine0, B)
# 1. every 10-Q's words read as a figure: 'slower' and 'decline' as 0% too
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g["published"] >= "2010-01-01":
        g["yoy_pct"] = [0.0, 0.0]
V["the other 10-Qs' words read as 0% as well"] = (f, engine0, B)
# 2. FY11 without the restructuring charges and FY13 without the net tax benefits: derived for this test only, from the net-of-tax amounts
#    the filings print ($694M over 5,563M diluted shares; $983M over 5,380M), no company figure excludes only them
V["FY11 at $1.29 and FY13 at $1.68 (derived, the one-offs taken out)"] = (eps_at({"2011": round(1.17 + 694 / 5563, 2), "2013": round(1.86 - 983 / 5380, 2)}),
                                                                         engine0, B)
# 3. FY2006-FY2013 at the releases' non-GAAP EPS (without share-based compensation and amortization), FY2002-FY2005 GAAP
V["FY2006-FY2013 at the releases' non-GAAP EPS"] = (eps_at({"2006": 1.10, "2007": 1.34, "2008": 1.56, "2009": 1.35, "2010": 1.61, "2011": 1.62,
                                                          "2012": 1.85, "2013": 2.02}), engine0, B)
# 4. the 8-K of 2011-03-09 unused (segment lines only)
f = copy.deepcopy(facts0)
f["history_vintages"] = [v for v in f["history_vintages"] if v["published"] != "2011-03-09"]
V["the segment recast unused"] = (f, engine0, B)
# 5. no dividend
f = copy.deepcopy(facts0)
f["dividends"] = []
for v in f["history_vintages"]:
    v["dividend_annual"] = 0.0
V["no dividend"] = (f, engine0, B)
# 6. FY2002 left out while it is in the history (a stress, the year passes the one-off test)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if "2002" in v["eps_normalized"]:
        for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
            v[k].pop("2002")
        v.update(pe_window_start="2002-07-28", eps_first_excluded=facts0["history_vintages"][0]["eps_first_excluded"])   # the text stays
V["FY2002 left out: history and window from FY2003"] = (f, engine0, B)
# 7./8. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-48.0", "-2840.0", "37.0", "69.0", "-5200.0")), ("XBULL", ("55.0", "1380.0", "-9.0", "-33.0", "2440.0"))):
    i0, i1 = engine0.index("SIGNALS = ["), engine0.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = engine0[i0:i1]
    for key, val in zip(('float(LATEST["sales_pct"])', 'float(LATEST["gross_margin_bp"])', 'float(LATEST["opex_gap_pp"])',
                         'float(LATEST["inventory_gap_pp"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])'), vals):
        assert blk.count(key) == 1, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, engine0[:i0] + blk + engine0[i1:], B)
# 9. a five-year P/E window (the FY2001 text rule reads the ten-year start, so it is switched off for the test)
V["a five-year P/E window"] = (facts0, engine0, variant(
    ("window = [d for d in days if d > minus_years(as_of, 10) and", "window = [d for d in days if d > minus_years(as_of, 5) and")))
# 10. CLOUD left off the watch list (text only)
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
