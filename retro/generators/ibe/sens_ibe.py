#!/usr/bin/env python3
"""How far each IBE 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/ibe/sens_ibe.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_ibe as B  # noqa: E402
import retro_tool as T  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
dates = B.weekly_dates("2008-01-01", "2009-12-31", sorted(B.trading_days(B.SYMBOL)), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()


def variant_module(pairs):
    """A copy of build_ibe with lines of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in pairs:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_ibe_variant")
    m.__file__ = B.__file__
    exec(compile(src, B.__file__, "exec"), m.__dict__)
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
V = []

f = copy.deepcopy(facts0)                       # (1) the ~25% read as words (no field)
f["eps_guides"] = [g for g in f["eps_guides"] if g["kind"] != "growth_point"]
V.append(("the Energy East deck's '~25%' read as words (no EPS guide)", f, engine0, B))
f = copy.deepcopy(facts0)                       # (2) the bound read as a 27% point
for g in f["eps_guides"]:
    if g["kind"] == "bound":
        g.update(kind="growth_point", growth_pct=27.0)
V.append(("the Q3 2008 'por encima del 27%' read as a 27% point", f, engine0, B))
f = copy.deepcopy(facts0)                       # (3) FY2007 EPS from the stated +14% on FY06's €0.461 at the Q4 2007 print
for p in f["prints"]:
    if p["quarter"] == "Q4 2007":
        p.pop("fy_eps_later")
        p["fy_actual"] = {"fy": 2007, "fy_label": "FY07", "eps_normalized": round(0.461 * 1.14, 4), "revenue_eur_b": 17.468,
                          "diluted_shares_m": 4482.841867, "sales_growth": 58.5, "net_profit_m": 2353.7,
                          "normalization_note": "sensitivity: FY06's 0.461 x 1.14"}
V.append(("FY2007 EPS at FY06 x 1.14 from the Q4 2007 print (4 dates)", f, engine0, B))
f = copy.deepcopy(facts0)                       # (4) the Q4 2008 report's year at the accounts' 0.584 from its date
for p in f["prints"]:
    if p["quarter"] == "Q4 2008":
        p["fy_actual"]["eps_normalized"] = 0.584
V.append(("FY2008 at €0.584 (the accounts') from the Q4 2008 report", f, engine0, B))
eng = engine0.replace("BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0",
                      "BUYBACK           = 0.0")
assert eng != engine0
V.append(("no net share change in BASE (the 2007 ScottishPower share issue left out)", facts0, eng, B))
f = copy.deepcopy(facts0)                       # (6) BASE at 0% on the quarters against a year-ago quarter without ScottishPower
for p in f["prints"]:
    if p["quarter"] in ("Q2 2007", "Q3 2007", "Q4 2007", "Q1 2008"):
        p["sales_pct"] = 0.0
V.append(("BASE at 0% on Q2 2007-Q1 2008 (year-ago quarters without ScottishPower)", f, engine0,
          variant_module([("        assert abs(p[k] - v) < 1e-9, (p[\"quarter\"], k, p[k], v)",
                           "        assert k == 'sales_pct' or abs(p[k] - v) < 1e-9, (p[\"quarter\"], k, p[k], v)")])))
for lab, vals in (("BEAR", ("-26.0", "7.0", "-770.0", "-720.0", "13.0")), ("XBULL", ("35.0", "17.0", "480.0", "500.0", "20.0"))):
    e = engine0                                  # (7) every data signal at its BEAR or XBULL value
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["sales_pct"])', '_f(LATEST["gm_pct"])', '_f(LATEST["opm_bp"])', '_f(LATEST["ptm_bp"])',
                         '_f(LATEST["np_pct"])'), vals):
        assert key in blk
        blk = blk.replace(key, val)
    V.append((f"every data signal at its {lab} value", facts0, e[:i0] + blk + e[i1:], B))
f = copy.deepcopy(facts0)                       # (8) the year-to-date figures instead of the derived quarter
for p in f["prints"]:
    r = p["raw"]
    for k in ("rev", "gm", "ebit", "pbt", "np"):
        r[f"{k}_m"], r[f"{k}_prior_m"] = p["ytd"][k]
V.append(("the year-to-date figures for the signals and BASE", f, engine0,
          variant_module([("        check_print(p)\n    assert rule_t", "        pass\n    assert rule_t")])))
for name, f, eng, mod in V:
    if name == "the year-to-date figures for the signals and BASE":
        for p in f["prints"]:                    # the rates on the YTD figures
            r = p["raw"]
            p.update(sales_b=round(r["rev_m"] / 1000, 4), sales_pct=B.g1(r["rev_prior_m"], r["rev_m"]), gm_pct=B.g1(r["gm_prior_m"], r["gm_m"]),
                     opm=round(B.mg(r["ebit_m"], r["rev_m"]), 2),
                     opm_bp=round((B.mg(r["ebit_m"], r["rev_m"]) - B.mg(r["ebit_prior_m"], r["rev_prior_m"])) * 100, 1),
                     ptm=round(B.mg(r["pbt_m"], r["rev_m"]), 2),
                     ptm_bp=round((B.mg(r["pbt_m"], r["rev_m"]) - B.mg(r["pbt_prior_m"], r["rev_prior_m"])) * 100, 1),
                     np_pct=B.g1(r["np_prior_m"], r["np_m"]))
    n, t, mv, span = diff(base, classify_all(f, eng, name[:20].replace(" ", "_").replace("'", ""), mod))
    print(f"{name}: {n} classes, {t} tiers move {mv} {span or ''}")
