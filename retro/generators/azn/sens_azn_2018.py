#!/usr/bin/env python3
"""How far each AZN 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/azn/sens_azn_2018.py <scratch-out> [k/n]     # k/n: every n-th variant from the k-th (run the shares side by side)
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
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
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
YES = lambda f: [v for v in f["history_vintages"] if v["published"] >= "2018-01-01"]
# 1. 2019 kept at $1.03 throughout (the distorted-year test not applied to the 20-F's figures)
f = copy.deepcopy(facts0)
for v in YES(f):
    v["eps_normalized"] = dict(v["eps_statutory"])
    v.pop("eps_excluded", None)
V["2019 kept at $1.03 throughout"] = (f, engine0, B)
KEPT = f
# 2. 2019 excluded from the Q4 2019 release on, three dates earlier
V["2019 excluded from its release on"] = (with_eps({"2019": None}), engine0, B)
# 3. 2014 excluded too, the close call of 2014-2017; 4. 2013, 2014 and 2019 excluded
V["2014 excluded as well"] = (with_eps({"2014": None}), engine0, B)
V["2013 and 2014 excluded as well"] = (with_eps({"2013": None, "2014": None}), engine0, B)
# 5. Core EPS throughout (the Q4 releases); 2019 enters, as Core EPS leaves its one-offs out
CORE = {"2008": 5.10, "2009": 6.32, "2010": 6.71, "2011": 7.28, "2012": 6.41, "2013": 5.05, "2014": 4.28, "2015": 4.26, "2016": 4.31, "2017": 4.28, "2018": 3.46, "2019": 3.50, "2020": 4.02}
f = with_eps(CORE)
for v in YES(f):
    if v.pop("eps_excluded", None):
        v["eps_normalized"]["2019"] = CORE["2019"] / 2
        v["eps_normalized"] = dict(sorted(v["eps_normalized"].items()))
V["Core EPS throughout, history and standing EPS"] = (f, engine0, B)
CORES = f
# 6. the Core EPS targets of 2018, 2019 and 2021 as current-year EPS, on Core history and on reported history
TGT = variant_module("    eps_now = eps_hist[last_fy]\n", "    eps_now = round(sum(ga['eps_adj']) / 2, 4) if ga else eps_hist[last_fy]\n")
V["Core EPS throughout, the targets as current-year EPS"] = (CORES, engine0, TGT)
V["the Core EPS targets as current-year EPS on reported history"] = (facts0, engine0, TGT)
# 7. 2011 less the Astra Tech gain; 8. 2017 less the one-off deferred tax benefit ($617M / 1,267M shares)
V["2011 at $6.17, less the Astra Tech gain"] = (with_eps({"2011": 6.17}), engine0, B)
V["2017 at $1.88, less the one-off tax benefit"] = (with_eps({"2017": 1.88}), engine0, B)
# 9. product sales as the revenue line throughout
PS = {"2011": 33.591, "2012": 27.973, "2013": 25.711, "2014": 26.095, "2015": 23.641, "2016": 21.319, "2017": 20.152, "2018": 21.049, "2019": 23.565, "2020": 25.890}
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
# 10. every guide's words read as a range at constant exchange rates
WORDS = {"Q4 2017": [1, 3], "Q1 2018": [1, 3], "Q2 2018": [1, 3], "Q3 2018": [1, 3], "Q4 2018": [7, 9], "Q1 2019": [7, 9], "Q2 2019": [10, 13], "Q3 2019": [11, 16],
         "Q4 2019": [7, 13], "Q1 2020": [7, 13], "Q2 2020": [7, 13], "Q3 2020": [7, 13], "Q4 2020": [11, 14], "Q1 2021": [11, 14], "Q2 2021": [21, 24], "Q3 2021": [24, 29]}
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g["published"] >= "2018-01-01":
        g.update(rev_lc_pct=[float(x) for x in WORDS[g["doc"][:7]]], rev_label="sales growth at constant exchange rates", rev_quote="words")
V["the sales guides' words read as ranges"] = (f, engine0, B)
# 11. Q3 2021's growth without Alexion: its $1,311M of revenue out of $9,866M leaves +30% actual, +28% less the release's 2-point currency gap
f = copy.deepcopy(facts0)
next(p for p in f["prints"] if p["quarter"] == "Q3 2021")["lc_pct"] = 28.0
V["BASE on Q3 2021's growth without Alexion (+28%)"] = (f, engine0, B)
NOALX = f
# 11b. the 2021 quarters' growth without the pandemic vaccine, as the releases give it at constant exchange rates
f = copy.deepcopy(facts0)
for p in f["prints"]:
    p["lc_pct"] = {"Q1 2021": 7.0, "Q2 2021": 12.0, "Q3 2021": 32.0}.get(p["quarter"], p["lc_pct"])
V["BASE on 2021's growth without the pandemic vaccine"] = (f, engine0, B)
# 12. BASE on the quarter's growth as reported in dollars
V["BASE on reported growth in dollars"] = (facts0, engine0, variant_module('fwd = [latest["lc_pct"]] * 2', 'fwd = [latest["sales_pct"]] * 2'))
# 13. a five-year P/E window
WIN = "    window = [d for d in days if d > minus_years(as_of, 10)"
V["a five-year P/E window"] = (facts0, engine0, variant_module(WIN, WIN.replace("10)", "5)")))
# 14./15. every data signal at its BEAR or XBULL value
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
BE = V["every data signal at its BEAR value"][1]
FIVE = V["a five-year P/E window"][2]
V["2019 kept and every data signal at XBULL together"] = (KEPT, XB, B)
V["Core EPS throughout and a five-year window together"] = (CORES, engine0, FIVE)
V["growth without Alexion and every data signal at BEAR together"] = (NOALX, BE, B)
V["a five-year window and every data signal at BEAR together"] = (facts0, BE, FIVE)
for i, (name, (f, e, m)) in enumerate(V.items()):
    if i % N != K:
        continue
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
