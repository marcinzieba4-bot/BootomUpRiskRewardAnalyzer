#!/usr/bin/env python3
"""How far each MMM 2014-2017 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/mmm/sens_mmm_1417.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_mmm as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("MMM"), load_series("^GSPC")
dates = weekly_dates("2014-01-01", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_mmm with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_mmm_variant")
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


def guides_where(f, doc, fy):
    gs = [g for g in f["guides"] if g["doc"] == doc and g["fy"] == fy]
    assert len(gs) == 1, (doc, fy)
    return gs[0]


base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers)
json.dump(base, open(os.path.join(OUT, "main_mmm_1417.json"), "w"), indent=0)
V = {}
NEW = lambda x: x["published"] >= "2014-01-01"
# 1. GAAP EPS in the history (the company's figures of 2005-2010 replaced by the GAAP figures the 10-Ks' Item 6 print)
GAAP = {"2005": 4.02, "2006": 5.06, "2007": 5.60, "2008": 4.89, "2009": 4.52, "2010": 5.63}
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if NEW(v):
        for y, e in GAAP.items():
            if y in v["eps_normalized"]:
                v["eps_normalized"][y] = e
V["GAAP EPS in the history (2005-2010)"] = (f, engine0, B)
# 2. FY2015 at a derived $7.72 excluding the restructuring (its $0.14 added back), and 3. the Q4 2015 print at GAAP
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if NEW(v) and "2015" in v["eps_normalized"]:
        v["eps_normalized"]["2015"] = 7.72
for p in f["prints"]:
    if p["quarter"] == "Q4 2015":
        p["fy_actual"]["eps_normalized"] = 7.72
V["FY2015 at a derived $7.72 excluding the restructuring"] = (f, engine0, B)


def reprint(p, oi, eps):
    r = p["raw"]
    r["oi_m"], r["eps_q"] = oi, eps
    m, m0 = round(oi / r["rev_m"] * 100, 2), round(r["oi_prior_m"] / r["rev_prior_m"] * 100, 2)
    p.update(op_margin=m, op_margin_bp=round((m - m0) * 100, 1), eps_q=eps,
             eps_pct=round((eps / r["eps_q_prior"] - 1) * 100 + 0.0, 1))


f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["quarter"] == "Q4 2015":
        reprint(p, p["raw"]["oi_gaap_m"], p["raw"]["eps_gaap"])
V["the Q4 2015 print at GAAP (the restructuring in)"] = (f, engine0, B)
# 4. the Q2 2017 print without the stated net benefit ($273M of operating income, $0.33 a share)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["quarter"] == "Q2 2017":
        reprint(p, p["raw"]["oi_m"] - 273, round(p["raw"]["eps_q"] - 0.33, 2))
V["the Q2 2017 print without the net divestiture benefit"] = (f, engine0, B)
# 5. the FY2015 guides at GAAP (Q3 2015's $7.60-7.65 instead of the range excluding the restructuring)
f = copy.deepcopy(facts0)
guides_where(f, "Q3 2015 release", 2015)["eps_guide"] = [7.60, 7.65]
V["the Q3 2015 FY2015 range at GAAP"] = (f, engine0, B)
# 6. the 8-K of 2015-12-15's 'approximately $7.55' and 'approximately 1 percent' read as words (the Q3 2015 ranges stand)
f = copy.deepcopy(facts0)
g = guides_where(f, "8-K of 2015-12-15", 2015)
g.pop("eps_guide"); g.pop("rev_guide_lc"); g["eps_words"] = "approximately $7.55 (read as words)"
V["the December 2015 points read as words"] = (f, engine0, B)
# 7. the FY2017 ranges without the divestiture gains (Q1 2017 less the stated $0.05-0.10; Q2 and Q3 2017 less Q2's $0.33)
f = copy.deepcopy(facts0)
for doc, less in (("Q1 2017 release", 0.075), ("Q2 2017 release", 0.33), ("Q3 2017 release", 0.33)):
    g = guides_where(f, doc, 2017)
    g["eps_guide"] = [round(x - less, 3) for x in g["eps_guide"]]
V["the FY2017 ranges without the divestiture gains"] = (f, engine0, B)
# 8. no organic local-currency sales guide (BASE on the latest quarter's local-currency sales)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if NEW(g):
        g.pop("rev_guide_lc", None)
V["no local-currency sales guide (BASE on the latest quarter)"] = (f, engine0, B)
# 9. 'approximately flat' (Q3 2016) read as words (the 0-1 percent range stands)
f = copy.deepcopy(facts0)
guides_where(f, "Q3 2016 release", 2016).pop("rev_guide_lc")
V["'approximately flat' read as words"] = (f, engine0, B)
# 10. the local-currency sales signal on organic local-currency sales (acquisitions out)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if NEW(p):
        org = [r for r in p["rows"] if r.startswith("Organic local-currency sales |")]
        x = float(org[0].split("|")[-1].strip().strip("%").replace("(", "-").replace(")", "").replace("—", "0"))
        p["lc_pct"] = p["raw"]["lc_pct"] = x
V["local-currency sales on the organic figure"] = (f, engine0, B)
# 11. the dividend 8-K of 2014-12-16 ignored (the FY2013 vintage's rate stands to the FY2014 10-K)
f = copy.deepcopy(facts0)
f["dividends"] = [d for d in f["dividends"] if not NEW(d)]
V["no dividend from the 8-K of 2014-12-16"] = (f, engine0, B)
# 12. a five-year P/E window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]\n',
                     '    window = [d for d in days if d > minus_years(as_of, 5) and (not h["pe_window_start"] or d >= h["pe_window_start"])]\n')
V["a five-year P/E window"] = (facts0, engine0, mod)
# 13./14. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-7.0", "-24.0", "-14.0", "-300.0", "-3.0")), ("XBULL", ("11.0", "24.0", "12.0", "260.0", "1.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["lc_pct"])', '_f(LATEST["eps_pct"])', '_f(LATEST["sales_pct"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else _f(LATEST["op_margin_bp"])',
                         '_f(LATEST["price_pct"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
