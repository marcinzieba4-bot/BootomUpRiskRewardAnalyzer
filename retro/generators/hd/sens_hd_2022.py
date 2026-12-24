#!/usr/bin/env python3
"""How far each HD 2022-2026 encoding choice moves the classes (retro/README.md, "HD 2022-2026"): the 259 dates are rebuilt in a scratch folder
with one choice changed and classified; the repository is untouched and no outcome is read.

    python3 retro/generators/hd/sens_hd_2022.py <scratch folder>
"""
import contextlib, copy, io, json, multiprocessing, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_hd as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("HD"), load_series("^GSPC")
dates = weekly_dates("2022-01-03", "2026-12-18", sorted(raw), facts0["prints"])
assert len(dates) == 259
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_hd with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_hd_variant")
    m.__file__ = B.__file__
    exec(compile(src.replace(old, new), B.__file__, "exec"), m.__dict__)
    return m


def classify_all(facts, engine, tag, mod=B):
    out = os.path.join(OUT, tag)
    shutil.rmtree(out, ignore_errors=True)
    res = {}
    for d in dates:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            mod.build(d, facts, raw, spx, engine, out)
            buf.truncate(0)
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    return res


def facts(fn):
    f = copy.deepcopy(facts0)
    fn(f)
    return f


P = lambda f, q: next(p for p in f["prints"] if p["quarter"] == q)
G = lambda f, doc: next(g for g in f["guides"] if g["doc"] == doc)
V = {}


def reprint(p):
    """a print's rates re-derived from its (altered) raw figures, as check_print expects them"""
    r = p["raw"]
    p["sales_pct"] = r.get("company_growth_pct", round((r["rev_m"] / r["rev_prior_m"] - 1) * 100, 1))
    p["inventory_gap_pp"] = round(p["inventory_pct"] - p["sales_pct"], 1)


def norm(f, year, v):
    for p in f["prints"]:
        if p.get("fy_actual", {}).get("fy") == year:
            p["fy_actual"]["eps_normalized"] = v
    for h in f["history_vintages"]:
        if str(year) in h["eps_normalized"]:
            h["eps_normalized"][str(year)] = v


def v_items(f):
    """fiscal 2017-2020 without the one-off items whose per-share size a release or 10-K gives (the 2018-2021 variant), derived"""
    for y, v in ((2017, 7.46), (2018, 9.89), (2020, 12.63)):
        norm(f, y, v)


V["fiscal 2017, 2018 and 2020 EPS without the sized one-offs ($7.46, $9.89, $12.63, derived)"] = (facts(v_items), engine0, None)
V["fiscal 2012 at the reported $3.00"] = (facts(lambda f: norm(f, 2012, 3.00)), engine0, None)


def v_adj(f):
    """the company's adjusted figures (without the amortization of acquired intangibles) from the release that first gives them: guides from 2024-08-13, fiscal 2023 at $15.25
    and 14.33% from the Q3 FY24 release (here from the FY2024 vintage), fiscal 2024 and 2025 at $15.24 and $14.69, the quarters' EPS and margins"""
    for doc, base, eps, om, m0 in (("Q2 FY24", 15.25, (-3, -1), (13.8, 13.9), 14.33), ("Q3 FY24", 15.25, (-1, -1), (13.8, 13.8), 14.33), ("Q4 FY24", 15.24, (-2, -2), (13.4, 13.4), 13.76), ("Q1 FY25", 15.24, (-2, -2), (13.4, 13.4), 13.76),
                                   ("Q2 FY25", 15.24, (-2, -2), (13.4, 13.4), 13.76), ("Q3 FY25", 15.24, (-5, -5), (13.0, 13.0), 13.76), ("Q4 FY25", 14.69, (0, 4), (12.8, 13.0), 13.05), ("Q1 FY26", 14.69, (0, 4), (12.8, 13.0), 13.05),
                                   ("Q2 FY26", 14.69, (0, 4), (12.8, 13.0), 13.05), ("Q3 FY26", 14.69, (2, 2), (12.8, 12.8), 13.05)):
        G(f, doc + " release").update(eps_guide=[round(base * (1 + x / 100), 2) for x in eps], op_margin_guide_pct=list(om), fy_margin_guide_base=m0)
    for q, v in (("Q4 FY24", 15.24), ("Q4 FY25", 14.69)):
        P(f, q)["fy_actual"]["eps_normalized"] = v
    for h in f["history_vintages"]:
        if h["fy_label"] in ("FY24", "FY25"):
            for y, v in (("2023", 15.25), ("2024", 15.24), ("2025", 14.69)):
                if y in h["eps_normalized"]:
                    h["eps_normalized"][y] = v


V["the company's adjusted EPS and margins from August 2024"] = (facts(v_adj), engine0, None)


def v_flatwords(f):
    G(f, "Q4 FY21 release").pop("op_margin_guide_bp")
    G(f, "Q4 FY22 release").pop("rev_guide")


V["'approximately flat' read as words (fiscal 2022's margin, fiscal 2023's sales)"] = (facts(v_flatwords), engine0, None)


def v_words(f):
    """the EPS and sales words read as figures: low single digits 2%, mid-single digits 5%, slightly positive 1%"""
    for q, b, x in (("Q4 FY21", 15.53, 2), ("Q1 FY22", 15.53, 5), ("Q2 FY22", 15.53, 5), ("Q3 FY22", 15.53, 5), ("Q4 FY22", 16.69, -5)):
        G(f, q + " release").update(eps_guide=[round(b * (1 + x / 100), 2)] * 2, eps_guide_note="VARIANT")
    G(f, "Q4 FY21 release").update(rev_guide=[1, 1], rev_guide_note="VARIANT")


V["the words of fiscal 2022 and February 2023 read as figures (EPS +2%, +5%, -5%; sales +1%; derived)"] = (facts(v_words), engine0, None)


def v_weeks(f):
    """fiscal 2024 on 52 weeks: $14.61 for the year, its guides without the $0.30 and $2.3 billion (1.5 points) of the extra week; fiscal 2025's sales guides on equal weeks"""
    norm(f, 2024, 14.61)
    for g in f["guides"]:
        if g["fy"] == 2024:
            g["eps_guide"], g["rev_guide"] = [x - 0.30 for x in g["eps_guide"]], [x - 1.5 for x in g["rev_guide"]]
        if g["fy"] == 2025:
            g["rev_guide"] = [x + 1.6 for x in g["rev_guide"]]


V["fiscal 2024 and its guides without the 53rd week, fiscal 2025's sales guides on equal weeks (derived)"] = (facts(v_weeks), engine0, None)


def v_week(f):
    for q, a, b in (("Q4 FY24", 2500, 0), ("Q4 FY25", 0, 2500)):
        r = P(f, q)["raw"]
        r["company_growth_pct"] = round(((r["rev_m"] - a) / (r["rev_prior_m"] - b) - 1) * 100, 1)
        reprint(P(f, q))


V["Q4 FY24 and Q4 FY25 sales growth on 13 weeks against 13 (derived)"] = (facts(v_week), engine0, None)


def v_deals(f):
    """the sales guides without the acquisitions whose share the company sizes: $6.4 billion of SRS in fiscal 2024 (4.2 points), $2.0 billion of GMS in fiscal 2025 (1.3 points)"""
    for q, x in (("Q2 FY24", 4.2), ("Q3 FY24", 4.2), ("Q3 FY25", 1.3)):
        g = G(f, q + " release")
        g["rev_guide"] = [z - x for z in g["rev_guide"]]


V["the sales guides without SRS (fiscal 2024) and GMS (fiscal 2025) (derived)"] = (facts(v_deals), engine0, None)


def v_refund(f):
    """Q2 FY26 gross and operating profit without the $685 million of tariff refunds that the 10-Q of 2026-08-24 sizes"""
    p = P(f, "Q2 FY26")
    r = p["raw"]
    r["gp_m"] -= 685
    r["op_m"] -= 685
    for k, a in (("gross_margin", "gp"), ("op_margin", "op")):
        m, m0 = r[a + "_m"] / r["margin_rev_m"] * 100, r[a + "_prior_m"] / r["margin_rev_prior_m"] * 100
        p[k], p[k + "_bp"] = round(m, 2), round((m - m0) * 100, 1)


V["Q2 FY26 margins without the $685 million of tariff refunds (derived)"] = (facts(v_refund), engine0, None)
for k, lab in ((0, "low"), (1, "high")):
    V[f"every guide range at its {lab} end"] = (facts(lambda f, k=k: [g.update({x: [g[x][k]] * 2 for x in ("eps_guide", "rev_guide", "op_margin_guide_pct") if x in g}) for g in f["guides"] if g["fy"] >= 2022]), engine0, None)


def v_nomargin(f):
    for g in f["guides"]:
        for k in ("op_margin_guide_bp", "op_margin_guide_pct"):
            g.pop(k, None)


V["no guided margin step (the latest quarter's margin change as the signal)"] = (facts(v_nomargin), engine0, None)
V["no ECOMMERCE on the watch list"] = (facts(lambda f: f.update(events=[])), engine0, None)


def v_noguide(f):
    for g in f["guides"]:
        for k in ("rev_guide", "rev_guide_base_b"):
            g.pop(k, None)


V["the latest quarter's sales growth instead of the fiscal-year guide"] = (facts(v_noguide), engine0, None)
V["a five-year P/E window"] = (facts0, engine0, ("if d > minus_years(as_of, 10) and", "if d > minus_years(as_of, 5) and"))
FL = "EPP_MIN_PE = float(math.floor(_median([pe for _, pe, _ in YEARLY_MIN_PE])))"
assert engine0.count(FL) == 1
V["the EPP floor at the 10th-percentile P/E"] = (facts0, engine0.replace(FL, 'EPP_MIN_PE = float(math.floor(PE_PCTL["p10"]))'), None)
for lab, vals in (("BEAR", ("-9.0", "-180.0", "7.0", "26.0", "-220.0")), ("XBULL", ("10.0", "120.0", "27.0", "-13.0", "110.0"))):
    i0, i1 = engine0.index("SIGNALS = ["), engine0.index("THEME_SIGNAL_NAME, \"/4\"")
    if lab == "BEAR":                             # sales growth's BASE floor is 7%: a value below it scores BEAR
        vals = ("-9.0", "-180.0", "6.0", "26.0", "-220.0")
    blk = engine0[i0:i1]
    for key, val in zip(('LATEST["comps_pct"]', 'float(LATEST["gross_margin_bp"])', 'float(LATEST["sales_pct"])', 'LATEST["inventory_gap_pp"]',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])'), vals):
        assert blk.count(key) == 1, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, engine0[:i0] + blk + engine0[i1:], None)


def one(i):
    if i < 0:
        return i, classify_all(facts0, engine0, "main")
    f, e, sub = V[list(V)[i]]
    return i, classify_all(f, e, f"v{i}", variant_module(*sub) if sub else B)


if __name__ == "__main__":
    with multiprocessing.get_context("fork").Pool(4) as pool:
        res = dict(pool.imap_unordered(one, range(-1, len(V))))
    base = res[-1]
    n = lambda k: {c: sum(v[k] == c for v in base.values()) for c in sorted({v[k] for v in base.values()})}
    print("main:", n(0), n(1))
    for i, name in enumerate(V):
        ch = [d for d in dates if base[d][0] != res[i][d][0]]
        mv = {}
        for d in ch:
            k = f"{base[d][0]}->{res[i][d][0]}"
            mv[k] = mv.get(k, 0) + 1
        print(f"{name}: {len(ch)} classes, {sum(base[d][1] != res[i][d][1] for d in dates)} tiers {mv} {(ch[0], ch[-1]) if ch else ''}")
