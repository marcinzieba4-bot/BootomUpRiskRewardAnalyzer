#!/usr/bin/env python3
"""How far each UPS 2010-2013 judgement call moves the classes: rebuild the 2010-2013 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/ups/sens_ups_1013.py <scratch-out>
"""
import contextlib, copy, io, json, os, re, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_ups as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("UPS"), load_series("^GSPC")
dates = weekly_dates("2010-01-01", "2013-12-31", sorted(raw), facts0["prints"])
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_ups with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_ups_variant")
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


def as_reported(p):
    """A print on the release's reported rows (no 'As adjusted income data'), every derived field re-derived."""
    rows, r = p["rows"], p["raw"]
    if "operating_profit_adjusted" not in rows:
        return
    n = lambda t: [float(c.strip().replace(",", "").replace("(", "-").replace(")", "")) for c in t.split("|")[1:3]]
    r["oi_m"], r["oi_prior_m"] = n(rows["operating_profit"])
    r["pti_m"], r["pti_prior_m"] = n(rows["pretax"])
    r["intl_m"], r["intl_prior_m"] = n(rows["intl"])
    r["eps_q"], r["eps_q_prior"] = n(rows["eps"])
    g = lambda x, y: round((y / x - 1) * 100 + 0.0, 1) if x > 0 else round((y - x) / abs(x) * 100 + 0.0, 1)
    mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)
    p.update(intl_pct=g(r["intl_prior_m"], r["intl_m"]), opm=mg(r["oi_m"], r["rev_m"]),
             opm_bp=round((mg(r["oi_m"], r["rev_m"]) - mg(r["oi_prior_m"], r["rev_prior_m"])) * 100, 1), ptm=mg(r["pti_m"], r["rev_m"]),
             ptm_bp=round((mg(r["pti_m"], r["rev_m"]) - mg(r["pti_prior_m"], r["rev_prior_m"])) * 100, 1),
             eps_q=r["eps_q"], eps_q_prior=r["eps_q_prior"])
    p.pop("restated", None)


base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers)
json.dump(base, open(os.path.join(OUT, "main_ups_1013.json"), "w"), indent=0)
by_year = {}
for d in dates:
    by_year.setdefault(d[:4], {}).setdefault(base[d][0], 0)
    by_year[d[:4]][base[d][0]] += 1
print("by year:", by_year)
V = {}
RECAST = "2012-01-27"
# 1. the pension accounting change not carried back: 2007-2010 keep the company's figures on the earlier basis (4.11, 3.50, 2.31, 3.56)
#    in every vintage, and the 8-K of 2012-01-27 is no vintage
f = copy.deepcopy(facts0)
f["history_vintages"] = [v for v in f["history_vintages"] if v["published"] != RECAST]
for v in f["history_vintages"]:
    v["eps_normalized"].update({k: x for k, x in {"2007": 4.11, "2008": 3.50, "2009": 2.31, "2010": 3.56}.items() if k in v["eps_normalized"]})
V["2007-2010 on the earlier pension basis (no recast)"] = (f, engine0, B)
# 2. 2009-2011 at GAAP as each latest filing prints them (earlier basis 2.14 and 3.48; from the recast 1.96, 3.33, 3.84); 2012 stays at
#    the company's $4.53, as GAAP $0.83 fails the AAPL FY2002 test and the builder has no excluded-year encoding
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    g = {"2009": 2.14, "2010": 3.48} if v["published"] < RECAST else {"2009": 1.96, "2010": 3.33, "2011": 3.84}
    if v["published"] >= "2010-01-01":
        v["eps_normalized"].update({k: x for k, x in g.items() if k in v["eps_normalized"]})
for q, e in (("Q4 2009", 2.14), ("Q4 2010", 3.48), ("Q4 2011", 3.84)):
    next(p for p in f["prints"] if p["quarter"] == q)["fy_actual"]["eps"] = e
V["2009-2011 at GAAP (2012 kept)"] = (f, engine0, B)
# 3. the ranges stated as growth not converted (read as words: the last numeric range stands)
f = copy.deepcopy(facts0)
for g in f["eps_guides"]:
    if "eps_growth" in g:
        g.pop("eps_growth"); g.pop("eps_guide"); g["words"] = True
V["growth-stated ranges read as words"] = (f, engine0, B)
# 4. the pre-announcement 8-Ks (2010-04-14, 2013-07-12) not read as guides
f = copy.deepcopy(facts0)
f["eps_guides"] = [g for g in f["eps_guides"] if not g["doc"].startswith("8-K of 201")]
V["pre-announcement 8-Ks not read as guides"] = (f, engine0, B)
# 3. the prints on the releases' reported rows instead of the 'As adjusted' rows (signals and quarter EPS)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    as_reported(p)
V["prints as reported (no adjusted rows)"] = (f, engine0, B)
# 5. no EPS guide: the last full year's EPS stands
f = copy.deepcopy(facts0)
f["eps_guides"] = []
V["no EPS guide used: the last full year's EPS"] = (f, engine0, B)
# 6. BASE on the latest quarter's U.S. domestic volume growth instead of revenue growth as reported
mod = variant_module('    fwd = [latest["sales_pct"]] * 2\n', '    fwd = [latest["adv_pct"]] * 2\n')
V["BASE on U.S. domestic volume growth instead of revenue"] = (facts0, engine0, mod)
# 7. a five-year P/E window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]\n',
                     '    window = [d for d in days if d > minus_years(as_of, 5) and d >= h["pe_window_start"]]\n')
V["a five-year P/E window"] = (facts0, engine0, mod)
# 8./9. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-7.0", "-171.0", "-8.0", "-470.0", "-800.0")), ("XBULL", ("5.0", "667.0", "16.0", "480.0", "860.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["adv_pct"])', '_f(LATEST["intl_pct"])', '_f(LATEST["sales_pct"])', '_f(LATEST["opm_bp"])',
                         '_f(LATEST["ptm_bp"])'), vals):
        assert key in blk
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
