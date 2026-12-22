#!/usr/bin/env python3
"""How far each ISRG 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/isrg/sens_isrg_1821.py <scratch-out>

The figures the variants use that the fact sheet does not carry are the company's own, from the filings read in the same session
(retro/README.md, "ISRG 2018-2021"): GAAP FY2012 $15.98 and FY2013 $16.73 (Item 6, before the 2017 split); FY2017's per-share
effects of the 2017 Tax Act ($2.73) and its certain one-time tax benefits ($0.52) (the Q4 2017 release's twelve-month footnote; a year
without them is derived, never published); FY2016-FY2017 as first published ($6.24, $5.67, before the ASC 606 restatement); and the
COVID-19 Customer Relief Program's revenue reductions ($59 million in Q2 2020, $23 million in Q3 2020, the releases' own figures).
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_isrg as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("ISRG"), load_series("^GSPC")
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(*pairs):
    """A copy of build_isrg with lines of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in pairs:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_isrg_variant")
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


def rederive(p):
    r = p["raw"]
    mg = lambda x, y: round(x / y * 100, 2)
    gr = lambda x, y: round((x / y - 1) * 100 + 0.0, 1)
    g, g0 = mg(r["gp_m"], r["rev_m"]), mg(r["gp_prior_m"], r["rev_prior_m"])
    m, m0 = mg(r["oi_m"], r["rev_m"]), mg(r["oi_prior_m"], r["rev_prior_m"])
    t, t0 = mg(r["pti_m"], r["rev_m"]), mg(r["pti_prior_m"], r["rev_prior_m"])
    p.update(sales_b=round(r["rev_m"] / 1000, 4), sales_pct=gr(r["rev_m"], r["rev_prior_m"]), ia_pct=gr(r["ia_m"], r["ia_prior_m"]),
             sys_pct=gr(r["sys_m"], r["sys_prior_m"]), gm=g, gm_bp=round((g - g0) * 100, 1), opm=m, opm_bp=round((m - m0) * 100, 1),
             ptm=t, ptm_bp=round((t - t0) * 100, 1))


base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers, flush=True)
json.dump(base, open(os.path.join(OUT, "main_isrg_1821.json"), "w"), indent=0)
V = {}
# 1. FY2017 without the Tax Act charge and its one-time tax benefits (derived per share, never published)
f = copy.deepcopy(facts0)
adj = 2.73 - 0.52
for v in f["history_vintages"]:
    if "2017" in v["eps_normalized"]:
        v["eps_normalized"]["2017"] = round(v["eps_normalized"]["2017"] + adj, 2)
for p in f["prints"]:
    a = p.get("fy_actual", {})
    if a.get("fy") == 2017:
        a["eps_normalized"] = round(a["eps_normalized"] + adj, 2)
    if "2017" in a.get("restates", {}):
        a["restates"]["2017"] = round(a["restates"]["2017"] + adj, 2)
V["FY2017 without the Tax Act and its one-time tax benefits (derived, +$2.21)"] = (f, engine0, B)
# 2. the ASC 606 restatement unused (FY2016-FY2017 as first published)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if v["published"] >= "2019-01-01":
        for y, e in (("2016", 6.24), ("2017", 5.67)):
            if y in v["eps_normalized"]:
                v["eps_normalized"][y] = e
for p in f["prints"]:
    p.get("fy_actual", {}).pop("restates", None) if p["quarter"] == "Q4 2018" else None
V["the ASC 606 restatement unused (FY16 $6.24, FY17 $5.67)"] = (f, engine0, B)
# 3. GAAP throughout (FY2012 $15.98 and FY2013 $16.73, the 2014-2017 call)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for y, e in (("2012", 15.98), ("2013", 16.73)):
        if y in v["eps_normalized"] and v["published"] >= "2018-01-01":
            v["eps_normalized"][y] = e
V["GAAP FY2012-FY2013 (the 2014-2017 call)"] = (f, engine0, B)
# 4. the preliminary-results estimates unused (2018-2021)
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if g["published"] < "2018-01-01" or "q_rev_guide" not in g]
V["the preliminary-results 8-Ks' quarter estimates unused"] = (f, engine0, B)
# 5. the procedure growth estimates read as the year's revenue guide (the 2020 one until its withdrawal)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if "procedure_growth" in g:
        g["rev_growth"], g["rev_basis"] = g.pop("procedure_growth"), "procedure growth (variant)"
        g.pop("revenue_words", None)
for g in f["guides"]:
    if "withdrawn" in g:
        g["rev_growth"], g["rev_basis"] = [0, 0], "withdrawn (variant: BASE falls back to the latest quarter)"
f2 = copy.deepcopy(f)
m5 = variant_module(('    gr = next((g for g in reversed(guides) if "rev_growth" in g), None)',
                     '    gr = next((g for g in reversed(guides) if "rev_growth" in g), None)\n'
                     '    gr = None if gr and gr.get("withdrawn") else gr'),
                    ('        assert "withdrawn" not in g or set(g) == {"fy", "published", "source", "doc", "quote", "withdrawn"}, (g["doc"], "a withdrawal alone")', ''))
V["the procedure growth estimates as the year's revenue guide"] = (f2, engine0, m5)
# 6. the Customer Relief Program's revenue reductions added back (Q2-Q3 2020 and their year-ago columns in Q2-Q3 2021)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    add = {"Q2 2020": ("", 59.0), "Q3 2020": ("", 23.0), "Q2 2021": ("prior", 59.0), "Q3 2021": ("prior", 23.0)}.get(p["quarter"])
    if add:
        suf = "_prior_m" if add[0] else "_m"
        x = add[1] / (3 if (add[0] and p["quarter"] == "Q3 2021") else 1) * 0 + add[1]
        for k in ("rev", "gp", "oi", "pti"):
            p["raw"][k + suf] = round(p["raw"][k + suf] + x, 1)
        rederive(p)
mod6 = variant_module(('        check_print(p)', '        pass'))
V["the Customer Relief Program added back (Q2-Q3 2020 and their year-ago columns)"] = (f, engine0, mod6)
# 7. no net buyback term
e4 = engine0.replace("BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0",
                     "BUYBACK           = 0.0")
assert e4 != engine0
V["no net buyback term"] = (facts0, e4, B)
# 8. a five-year P/E window
V["a five-year P/E window"] = (facts0, engine0, variant_module(
    ('    window = [d for d in days if d > minus_years(as_of, 10) and', '    window = [d for d in days if d > minus_years(as_of, 5) and')))
# 9./10. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("43.0", "-8.0", "-9.0", "-1800.0", "-760.0")), ("XBULL", ("102.0", "65.0", "161.0", "10810.0", "2260.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["ia_pct"])', '_f(LATEST["sys_pct"])', '_f(LATEST["sales_pct"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else _f(LATEST["opm_bp"])',
                         '_f(LATEST["gm_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
