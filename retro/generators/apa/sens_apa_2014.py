#!/usr/bin/env python3
"""How far each APA 2014-2017 judgement call moves the classes: rebuild the 208 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read. Variants run in parallel processes.

    python3 retro/generators/apa/sens_apa_2014.py <scratch-out>
"""
import contextlib, copy, io, json, multiprocessing, os, re, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_apa as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("APA"), load_series("^GSPC")
dates = weekly_dates("2014-01-06", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 208
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_apa with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_apa_variant")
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
json.dump(base, open(os.path.join(OUT, "main_apa_2014.json"), "w"), indent=0)
V = {}
P = lambda f, q: next(p for p in f["prints"] if p["quarter"] == q)["fy_actual"]  # noqa: E731
FC15, SE = "2016-02-29", "2016-08-05"         # the FY2015 10-K (Australia out too); the 8-K on the successful efforts method


def eps_as(vals):
    """Each (year, EPS or None for excluded, first vintage date, last vintage date) set in the vintages between the two dates and in the year's own Q4 print"""
    f = copy.deepcopy(facts0)
    for y, v, a_, b_ in vals:
        q = [p for p in f["prints"] if p["quarter"] == f"Q4 {y}" and p.get("fy_actual")]
        if q and a_ <= q[0]["published"] <= b_:
            a = q[0]["fy_actual"]
            a.pop("eps_excluded", None)
            a.update({"eps_excluded": "variant"} if v is None else {"eps": v})
        for h in f["history_vintages"]:
            if a_ <= h["published"] <= b_ and (str(y) in h["eps_normalized"] or str(y) in h["eps_excluded"]):
                h["eps_normalized"].pop(str(y), None)
                h["eps_excluded"].pop(str(y), None)
                (h["eps_excluded"] if v is None else h["eps_normalized"])[str(y)] = "variant" if v is None else v
    return f


BETW = ("    assert set(between) <= set(excluded) & set(reason), (as_of, \"an excluded year needs its reason in the label\")\n",
        "    reason = {y: 'variant' for y in range(2006, 2019)}\n")
A0, Z = "2009-01-01", "2017-12-31"
V["FY2012 excluded once restated (from 2016-02-29): FY13's $4.74, then FY11's $4.48 stand"] = (eps_as([(2012, None, FC15, Z)]), engine0, BETW)
V["FY2012 excluded on every date"] = (eps_as([(2012, None, A0, Z)]), engine0, BETW)
V["FY2012 at $1.24, its restated income over its shares, from 2016-08-05"] = (eps_as([(2012, 1.24, SE, Z)]), engine0, BETW)
V["the successful efforts recast left out: $9.54, $3.41 and $4.74 stand for 2011-2013"] = (eps_as([(2011, 9.54, SE, Z), (2012, 3.41, SE, Z), (2013, 4.74, SE, Z)]), engine0, BETW)
V["Argentina and Australia left in to 2016-08-04 ($8.46, $11.47, $4.92, $5.50)"] = (eps_as([(2010, 8.46, "2014-07-01", "2016-08-04"), (2011, 11.47, "2014-07-01", "2016-08-04"),
                                                                                        (2012, 4.92, "2014-07-01", "2016-08-04"), (2013, 5.50, "2014-07-01", "2016-08-04")]), engine0, BETW)
OWN = [(2008, 11.22, A0, Z), (2009, 5.59, A0, Z), (2010, 8.94, A0, Z), (2011, 11.83, A0, Z), (2012, 9.48, A0, Z), (2013, 7.92, A0, Z), (2014, 5.94, A0, "2016-02-01"), (2014, 5.21, "2016-02-02", Z)]
V["every year at the company's own adjusted figure where positive (full cost)"] = (eps_as(OWN), engine0, BETW)
V["FY2014 alone at the company's $5.94, then $5.21, to 2016-08-04"] = (eps_as([(2014, 5.94, A0, "2016-02-01"), (2014, 5.21, "2016-02-02", "2016-08-04")]), engine0, BETW)
V["FY2008 and FY2009 at the company's $11.22 and $5.59"] = (eps_as([(2008, 11.22, A0, Z), (2009, 5.59, A0, Z)]), engine0, BETW)
FWD = '    fwd = [latest["sales_pct"]] * 2\n'
V["BASE on the latest quarter's production growth"] = (facts0, engine0, (FWD, '    fwd = [latest["boe_pct"]] * 2\n'))
for lab, keys in (("revenue and margin without gains or losses on divestitures", ["divest"]), ("revenue and margin without the derivative line", ["deriv"]),
                  ("revenue and margin without either", ["divest", "deriv"])):
    f = copy.deepcopy(facts0)
    for p in f["prints"]:
        r = p["raw"]
        for k in keys:
            if f"{k}_m" in r:
                c, c0 = r[f"{k}_m"], r[f"{k}_prior_m"]
                r.update(rev_m=r["rev_m"] - c, rev_prior_m=r["rev_prior_m"] - c0, pretax_m=r["pretax_m"] - c, pretax_prior_m=r["pretax_prior_m"] - c0)
                m, m0 = r["pretax_m"] / r["rev_m"] * 100, r["pretax_prior_m"] / r["rev_prior_m"] * 100
                p.update(sales_b=round(r["rev_m"] / 1000, 3), sales_pct=round((r["rev_m"] / r["rev_prior_m"] - 1) * 100, 1) + 0.0, pretax_margin=round(m, 2) + 0.0,
                         pretax_margin_prior=round(m0, 2) + 0.0, margin_bp=round((m - m0) * 100, 1) + 0.0)
    V[lab] = (f, engine0, None)
f = copy.deepcopy(facts0)                         # Item 6's oil and gas production revenues for the years it reports, no seam in 2012-2013
for h in f["history_vintages"]:
    new = {FC15: {"2011": 14.603, "2012": 14.854, "2013": 14.771, "2014": 12.691, "2015": 6.383}, SE: {"2011": 14.632, "2012": 14.965, "2013": 14.825, "2014": 12.795, "2015": 6.51},
           "2017-02-24": {"2011": 14.632, "2012": 14.965, "2013": 14.825, "2014": 12.795, "2015": 6.51, "2016": 5.367}}.get(h["published"], {})
    h["revenue_usd_b"].update(new)
V["the revenue history on oil and gas production revenues from 2011 (from 2016-02-29)"] = (f, engine0, None)
for a, b, lab in (("[0.20, 0.20,", "[0.40, 0.00,", "the cost signal out, its weight on production"), ("[0.20, 0.20,", "[0.00, 0.40,", "production out, its weight on the cost signal")):
    assert engine0.count(a) == 1
    V[lab] = (facts0, engine0.replace(a, b), None)
V["a five-year P/E window"] = (facts0, engine0, ("if d > minus_years(as_of, 10) and", "if d > minus_years(as_of, 5) and"))
# every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-14.0", "35.0", "-70.0", "-99.0", "-8960.0")), ("XBULL", ("32.0", "-11.0", "98.0", "236.0", "5470.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    keys = ['float(LATEST["boe_pct"])', 'float(LATEST["loe_pct"])', 'float(LATEST["sales_pct"])', 'float(LATEST["eps_pct"])',
            'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["margin_bp"])']
    for key, val in zip(keys, vals):
        assert blk.count(key) == 1, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], None)


def one(i):
    name = list(V)[i]
    f, e, sub = V[name]
    c, t, mv, span = diff(base, classify_all(f, e, f"v{i}", variant_module(*sub) if sub else B))
    return f"{name}: {c} classes, {t} tiers {mv} {span or ''}"


if __name__ == "__main__":
    with multiprocessing.get_context("fork").Pool(4) as pool:
        for line in pool.imap(one, range(len(V))):
            print(line)
