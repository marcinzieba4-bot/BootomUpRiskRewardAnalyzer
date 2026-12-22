#!/usr/bin/env python3
"""How far each AZN 2014-2017 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/azn/sens_azn_2014.py <scratch-out> [k/n]     # k/n: every n-th variant from the k-th (run the shares side by side)
"""
import contextlib, copy, io, json, os, re, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
K, N = (int(x) for x in (sys.argv[2] if len(sys.argv) > 2 else "0/1").split("/"))
OUT = os.path.join(OUT, f"share{K}")
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_azn as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("AZN"), load_series("^GSPC")
dates = weekly_dates("2014-01-01", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_azn with one passage of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_azn_variant")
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


base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers)
json.dump(base, open(os.path.join(OUT, "main_azn.json"), "w"), indent=0)
V = {}
SPLIT = facts0["splits"][0]["effective"]
per = lambda x: 2 if x["published"] >= SPLIT else 1             # facts published from the ratio change on are stored per ADS


def with_eps(vals):
    """The facts with some years' EPS (per ordinary share) replaced in every vintage and Q4 print of the range that reports them; None: the
    year is excluded (the NKE FY2018 encoding)."""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        for y, e in vals.items():
            if y in v["eps_normalized"]:
                if e is None:
                    del v["eps_normalized"][y]
                    v.setdefault("eps_excluded", {})[y] = "variant"
                else:
                    v["eps_normalized"][y] = e / per(v)
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and str(a["fy"]) in vals:
            e = vals[str(a["fy"])]
            a.update(eps_normalized=None if e is None else e / per(p), excluded_note="variant")
    return f


_on_basis = B.on_basis


def on_basis_excluded(facts, as_of):
    """build_unp.on_basis with an excluded year's missing EPS (None, which it cannot divide) kept missing."""
    gone = {p["quarter"] for p in facts["prints"] if p.get("fy_actual") and p["fy_actual"]["eps_normalized"] is None}
    put = lambda fs, e: {**fs, "prints": [{**p, "fy_actual": {**p["fy_actual"], "eps_normalized": e}} if p["quarter"] in gone else p for p in fs["prints"]]}
    out, ids = _on_basis(put(facts, 0.0), as_of)
    return put(out, None), ids


B.on_basis = on_basis_excluded
# 1. the PFE measure of the distorted-year test (every listed item but amortization, restructuring counted): 2014 excluded, 2013 kept
V["2014 excluded as a distorted year"] = (with_eps({"2014": None}), engine0, B)
# 2. every listed item counted, amortization included: 2013 excluded as well
V["2013 and 2014 excluded as distorted years"] = (with_eps({"2013": None, "2014": None}), engine0, B)
# 3. Core EPS throughout: 2006-2012 as in the earlier scripts, 2013 $5.05, 2014 $4.28, 2015 $4.26, 2016 $4.31 (the Q4 releases)
CORE = {"2006": 3.92, "2007": 4.38, "2008": 5.10, "2009": 6.32, "2010": 6.71, "2011": 7.28, "2012": 6.41, "2013": 5.05, "2014": 4.28, "2015": 4.26, "2016": 4.31}
V["Core EPS throughout (2006-2016)"] = (with_eps(CORE), engine0, B)
# 4. 2013 and 2014 without the listed one-offs ($2.04 + $1.05, $0.98 + $0.90), figures no filing prints
V["2013 at $3.09 and 2014 at $1.88, without the listed one-offs"] = (with_eps({"2013": 3.09, "2014": 1.88}), engine0, B)
# 5. 2011 less the Astra Tech gain, $7.25 - $1.08
V["2011 at $6.17, less the Astra Tech gain"] = (with_eps({"2011": 6.17}), engine0, B)
# 6. product sales as the revenue line throughout
PS = {"2011": 33.591, "2012": 27.973, "2013": 25.711, "2014": 26.095, "2015": 23.641, "2016": 21.319}
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["revenue_usd_b"].update({y: x for y, x in PS.items() if y in v["revenue_usd_b"]})
for p in f["prints"]:
    w = p["raw"]
    if w["rev_m"] != w["ps_m"]:
        w.update(rev_m=w["ps_m"], rev_prior_m=w["ps_prior_m"])
        t, t0 = w["pretax_m"] / w["rev_m"] * 100, w["pretax_prior_m"] / w["rev_prior_m"] * 100
        p.update(sales_b=round(w["rev_m"] / 1000, 3), sales_pct=round((w["rev_m"] / w["rev_prior_m"] - 1) * 100, 1), pretax_margin=round(t, 2),
                 pretax_margin_bp=round((t - t0) * 100, 1), lc_pct=float(re.search(r"product sales alone ([+-]\d+)%", p["lc_note"]).group(1)))
        if p.get("fy_actual"):
            p["fy_actual"]["revenue_usd_b"] = PS[str(p["fy"])]
V["product sales as the revenue line throughout"] = (f, engine0, B)
# 7. the two 'in line with' guides read as words: BASE on the latest quarter
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g["published"] >= "2014-01-01":
        g.pop("rev_lc_pct", None)
V["the two 'in line with' guides read as words"] = (f, engine0, B)
# 8. every guide's words read as a range at constant exchange rates
WORDS = (("low-to-mid single digit percentage decline", [-5.0, -1.0]), ("mid single-digit percent at CER", [-6.0, -4.0]), ("decline by low single-digit", [-3.0, -1.0]),
         ("low to mid single-digit percentage decline", [-5.0, -1.0]), ("increase in low single digits", [1.0, 3.0]))
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g["published"] >= "2014-01-01" and "rev_lc_pct" not in g:
        t = g.pop("rev_withdrawn", None) or g["note"]
        g.update(rev_lc_pct=next(x for w, x in WORDS if w in t), rev_label="sales growth at constant exchange rates", rev_quote=t)
V["the sales guides' words read as ranges"] = (f, engine0, B)
# 9. BASE on the quarter's growth as reported in dollars
V["BASE on reported growth in dollars"] = (facts0, engine0, variant_module('fwd = [latest["lc_pct"]] * 2', 'fwd = [latest["sales_pct"]] * 2'))
# 10. a five-year P/E window
WIN = "    window = [d for d in days if d > minus_years(as_of, 10)"
V["a five-year P/E window"] = (facts0, engine0, variant_module(WIN, WIN.replace("10)", "5)")))
# 11./12. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-23.0", "1.0", "1.0", "-250.0", "-600.0")), ("XBULL", ("16.0", "19.0", "14.0", "190.0", "520.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["us_pct"])', '_f(LATEST["intl_pct"])', 'float(LATEST["sales_pct"])', 'float(LATEST["gross_margin_bp"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["pretax_margin_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
XB = V["every data signal at its XBULL value"][1]
V["2014 excluded and every data signal at XBULL together"] = (V["2014 excluded as a distorted year"][0], XB, B)
V["Core EPS throughout and every data signal at XBULL together"] = (V["Core EPS throughout (2006-2016)"][0], XB, B)
V["Core EPS throughout and a five-year window together"] = (V["Core EPS throughout (2006-2016)"][0], engine0, V["a five-year P/E window"][2])
for i, (name, (f, e, m)) in enumerate(V.items()):
    if i % N != K:
        continue
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
