#!/usr/bin/env python3
"""How far each ISRG 2022-2026 judgement call moves the classes: rebuild the 258 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/isrg/sens_isrg_2226.py <scratch-out>

The figures the variants use that the fact sheet does not carry are the company's own, from the filings read in the same session
(retro/README.md, "ISRG 2022-2026"): GAAP FY2012 $15.98 and FY2013 $16.73 (Item 6, before the 2017 split); the Q3 2026 release's
litigation charges ($454.9 million in selling, general and administrative expenses, $1.00 a diluted share net of tax, its footnotes).
The non-GAAP gross margin variant reads each outlook's range and the prior year's non-GAAP margin the outlook states ("compared to
69.1% in 2024") as a guided margin step on the last full year's GAAP operating margin (a mixed basis, tested for scale only).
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
dates = weekly_dates("2022-01-03", "2026-12-11", sorted(raw), facts0["prints"])
assert len(dates) == 258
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
json.dump(base, open(os.path.join(OUT, "main_isrg_2226.json"), "w"), indent=0)
V = {}
# 1. a five-year P/E window
V["a five-year P/E window"] = (facts0, engine0, variant_module(
    ('    window = [d for d in days if d > minus_years(as_of, 10) and', '    window = [d for d in days if d > minus_years(as_of, 5) and')))
# 2./3. every data signal at its BEAR or XBULL value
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
# 4. no net buyback term
e4 = engine0.replace("BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0",
                     "BUYBACK           = 0.0")
assert e4 != engine0
V["no net buyback term"] = (facts0, e4, B)
# 5. GAAP FY2012-FY2013 (the 2014-2017 call; in the window to the FY2022 10-K)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for y, e in (("2012", 15.98), ("2013", 16.73)):
        if y in v["eps_normalized"] and v["published"] >= "2022-01-01":
            v["eps_normalized"][y] = e
V["GAAP FY2012-FY2013 (the 2014-2017 call)"] = (f, engine0, B)
# 6. the preliminary-results 8-Ks' quarter estimates unused (2022-2026)
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if g["published"] < "2022-01-01" or "q_rev_guide" not in g]
V["the preliminary-results 8-Ks' quarter estimates unused"] = (f, engine0, B)
# 7. the procedure growth estimates read as the year's revenue guide
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if "procedure_growth" in g and g["published"] >= "2021-01-01":
        g["rev_growth"], g["rev_basis"] = g.pop("procedure_growth"), "procedure growth (variant)"
        for k in ("revenue_words", "cost_outlook", "procedure_words"):
            g.pop(k, None)
m7 = variant_module(('        assert "withdrawn" not in g or set(g) == {"fy", "published", "source", "doc", "quote", "withdrawn"}, (g["doc"], "a withdrawal alone")', ''))
V["the procedure growth estimates as the year's revenue guide"] = (f, engine0, m7)
# 8. the Q3 2026 print without its litigation charges ($454.9M pre-tax, $1.00 a share net of tax)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["quarter"] == "Q3 2026":
        for k in ("oi_m", "pti_m"):
            p["raw"][k] = round(p["raw"][k] + 454.9, 1)
        p["raw"]["eps_q"] = round(p["raw"]["eps_q"] + 1.00, 2)
        p["eps_q"] = p["raw"]["eps_q"]
        p["eps_pct"] = round((p["eps_q"] / p["eps_q_prior"] - 1) * 100 + 0.0, 1)
        rederive(p)
V["the Q3 2026 print without its litigation charges"] = (f, engine0, variant_module(('        check_print(p)', '        pass')))
# 9. the non-GAAP gross margin outlooks read as a guided margin step on the GAAP operating margin (mixed basis, scale only)
m9 = variant_module(('    gp = next((g for g in reversed(guides) if "procedure_growth" in g), None)   # (ISRG 2014-2017) display only',
                     '    gp = next((g for g in reversed(guides) if "procedure_growth" in g), None)   # (ISRG 2014-2017) display only\n'
                     '    import re as _re\n'
                     '    _pri = [_re.search(r"compared to ([\\d.]+)% in", c) for g_ in guides for c in g_.get("cost_outlook", [])[:1]]\n'
                     '    _pri = [float(x.group(1)) for x in _pri if x]\n'
                     '    _m = _re.search(r"range of ([\\d.]+)% (?:and|to) ([\\d.]+)%", gp["cost_outlook"][0]) if gp and gp.get("cost_outlook") else None\n'
                     '    if _m and _pri:\n'
                     '        margin_guided, fy_margin_base = True, h["prev_fy_op_margin"] + (float(_m.group(1)) + float(_m.group(2))) / 2 - _pri[0]'))
V["the non-GAAP gross margin outlooks as a guided margin step"] = (facts0, engine0, m9)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
