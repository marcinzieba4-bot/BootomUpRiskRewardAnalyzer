#!/usr/bin/env python3
"""How far each ADS 2008-2009 judgement call moves the classes: rebuild the 35 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/ads/sens_ads.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_ads as B  # noqa: E402
import retro_tool as T  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series("ADS.DE"), B.load_series("^GSPC")
dates = B.weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 35
tax = T.load_taxonomy()


def variant_module(*pairs):
    """A copy of build_ads with passages of its source replaced (the module on disk is untouched): variant_module(old, new, ...)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in zip(pairs[::2], pairs[1::2]):
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_ads_variant")
    m.__file__ = B.__file__
    exec(compile(src, B.__file__, "exec"), m.__dict__)
    return m


def classify_all(facts, engine, tag, mod=B, raw=raw):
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


base = classify_all(facts0, engine0, "main" + os.environ.get("PART", "0/1")[0])
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers)
json.dump(base, open(os.path.join(OUT, "main_ads.json"), "w"), indent=0)
V = {}


def years(f, fn):
    """change every vintage's EPS history with fn(year, value)"""
    for v in f["history_vintages"]:
        v["eps_normalized"] = {y: fn(y, x) for y, x in v["eps_normalized"].items()}
    return f


def start_with(f, y0):
    for v in f["history_vintages"]:
        for k in ("eps_normalized", "revenue_eur_b", "shares_m"):
            v[k] = {y: x for y, x in v[k].items() if int(y) >= y0}
        v["pe_window_start"] = f"{y0}-01-01"
    return f


REP = {k: x for v in facts0["history_vintages"] for k, x in v["eps_reported"].items()}
W, F = "if d > minus_years(as_of, 10)", 'fwd = [latest["cn_pct"]] * 2'
M = 'margin_guided = latest["margin_guide"] is not None and latest["fy"] == cur_fy'
V["EPS with discontinued operations in 2004 and 2005 (1.64, 1.93)"] = (years(copy.deepcopy(facts0), lambda y, x: REP[y]), engine0, B)
V["a three-year P/E window"] = (facts0, engine0, variant_module(W, "if d > minus_years(as_of, 3)"))
V["a five-year P/E window"] = (facts0, engine0, variant_module(W, "if d > minus_years(as_of, 5)"))
V["history and window from 2004 (IFRS restated, Salomon out)"] = (start_with(copy.deepcopy(facts0), 2004), engine0, B)
V["BASE on sales growth in euros"] = (facts0, engine0, variant_module(F, 'fwd = [latest["sales_pct"]] * 2'))
V["BASE at 0% growth"] = (facts0, engine0, variant_module(F, "fwd = [0.0] * 2"))
V["the outlook words as figures (2008: +8%; 2009: -3%)"] = (facts0, engine0, variant_module(F, "fwd = [{2008: 8.0, 2009: -3.0}[cur_fy]] * 2"))
V["no guided margin step from the nine-month 2008 release"] = (facts0, engine0, variant_module(M, "margin_guided = False"))
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["quarter"] == "Q4 2007":
        p["margin_guide"] = 9.5
V["'at least 9.5 %' read as a level for 2008"] = (f, engine0, variant_module(M, 'margin_guided = latest["margin_guide"] is not None'))
V["'at least 15 %' net income growth read as 2008 EPS (€633.7M over the latest diluted shares)"] = (facts0, engine0, variant_module(
    "    eps_now = eps_hist[last_fy] ", '    eps_now = round(551 * 1.15 / latest["shares_m"], 2) if cur_fy == 2008 else eps_hist[last_fy] '))
V["the nine-month EPS of 2008 (2.78) as the year's"] = (facts0, engine0, variant_module("    eps_now = eps_hist[last_fy] ", '    eps_now = latest["eps"] if latest["quarter"] == "Q3 2008" else eps_hist[last_fy] '))
e = engine0.replace('"BASE":  FWD_MID + MARGIN_CONTRIB + BUYBACK,', '"BASE":  FWD_MID + MARGIN_CONTRIB,')
assert e != engine0
V["no net share change in BASE"] = (facts0, e, B)
f = copy.deepcopy(facts0)
q = facts0["q3_2008"]
for p in f["prints"]:
    if p["quarter"] == "Q3 2008":
        (s0, s1), (g0, g1), (o0, o1) = q["sales_m"], q["gross_m"], q["op_m"]
        p.update(gross_margin_bp=round((g0 / s0 - g1 / s1) * 1e4, 1), op_margin_bp=round((o0 / s0 - o1 / s1) * 1e4, 1), inventory_gap=round((1812 / 1596 - s0 / s1) * 100, 1))
V["the third quarter of 2008 alone instead of the nine months"] = (f, engine0, variant_module("        check_print(p)\n", "        pass\n"))
f = copy.deepcopy(facts0)
rt = f["rule_t"]["sales_cn"]
rt["values"]["2006"] = rt["raw"]["2006"]["stated"] = 53.0
rt["thresholds"] = {"BEAR": 1, "BASE": 5, "BULL": 10, "XBULL": 53}
ok = variant_module('"sales_cn": (1, 5, 10, 14)', '"sales_cn": (1, 5, 10, 53)')
V["Reebok's first year in the sales thresholds (2006: +53%)"] = (f, engine0.replace('"% YoY", 1.0, 5.0, 10.0, 14.0', '"% YoY", 1.0, 5.0, 10.0, 53.0'), ok)
for lab, vals in (("BEAR", ("-3.0", "-740.0", "1.0", "35.0", "-410.0")), ("XBULL", ("9.0", "230.0", "14.0", "-29.0", "110.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["backlog_pct"])', '_f(LATEST["gross_margin_bp"])', '_f(LATEST["cn_pct"])', '_f(LATEST["inventory_gap"])', 'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
M3 = variant_module(W, "if d > minus_years(as_of, 3)")
low = V["every data signal at its BEAR value"][1]
V["a three-year window and every data signal at BEAR"] = (facts0, low, M3)
V["a three-year window, every data signal at BEAR and BASE at 0% growth"] = (facts0, low, variant_module(W, "if d > minus_years(as_of, 3)", F, "fwd = [0.0] * 2"))
PART = [int(x) for x in os.environ.get("PART", "0/1").split("/")]      # PART=k/n runs every nth variant (independent parts)
for name, (f, e, m, *rest) in list(V.items())[PART[0]::PART[1]]:
    r = classify_all(f, e, f"v{PART[0]}", m, *rest)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
if PART[0] == 0:                                   # the refused dates, had they been built on the print before the one not reached
    m = variant_module('if known < u["published"] <= as_of or u["published"] <= as_of < u.get("until", "")), None)', "if False), None)")
    skipped = [d for d in B._weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"] + facts0["unreached_prints"]) if d not in dates
               and d > "2008-05"]      # the nine dates of January and February 2008 have no earlier print of 2007 to stand on
    dates = skipped
    r = classify_all(facts0, engine0, "refused", m)
    n = {}
    for v in r.values():
        n[v] = n.get(v, 0) + 1
    print(f"the {len(skipped)} refused dates on the print before: {n}")
