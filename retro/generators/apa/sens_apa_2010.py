#!/usr/bin/env python3
"""How far each APA 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read. Variants run in parallel processes.

    python3 retro/generators/apa/sens_apa_2010.py <scratch-out>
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
dates = weekly_dates("2010-01-04", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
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
json.dump(base, open(os.path.join(OUT, "main_apa_2010.json"), "w"), indent=0)
V = {}
P = lambda f, q: next(p for p in f["prints"] if p["quarter"] == q)["fy_actual"]  # noqa: E731


def eps_as(vals):
    """The years in `vals` at another EPS (None: excluded) in the history from their own Q4 print and in every later vintage"""
    f = copy.deepcopy(facts0)
    for y, v in vals.items():
        if y > 2008:
            a = P(f, f"Q4 {y}")
            a.pop("eps_excluded", None)
            a["eps"] = v if v is not None else a["eps"]
            if v is None:
                a["eps_excluded"] = "variant"
        for h in f["history_vintages"]:
            if h["published"] >= ("2009-03-03" if y == 2008 else f"{y + 1}-02-15") and (str(y) in h["eps_normalized"] or str(y) in h["eps_excluded"]):
                h["eps_normalized"].pop(str(y), None)
                h["eps_excluded"].pop(str(y), None)
                if v is None:
                    h["eps_excluded"][str(y)] = "variant"
                else:
                    h["eps_normalized"][str(y)] = v
    return f


BETW = ("    assert between in ([], [2008], [2008, 2009]), (as_of, \"an excluded year needs its reason in the label\")\n    reason = {2008: \"distorted by its write-down\", 2009: \"a loss after a write-down\"}\n",
        "    reason = {y: 'variant' for y in range(2007, 2014)}\n")
V["FY2008 to FY2012 at the company's $11.22, $5.59, $8.94, $11.83 and $9.48"] = (eps_as({2008: 11.22, 2009: 5.59, 2010: 8.94, 2011: 11.83, 2012: 9.48}), engine0, BETW)
V["FY2008 and FY2009 at the company's $11.22 and $5.59"] = (eps_as({2008: 11.22, 2009: 5.59}), engine0, BETW)
V["FY2009 alone at the company's $5.59"] = (eps_as({2009: 5.59}), engine0, BETW)
V["FY2008 and FY2009 derived without their write-downs only ($12.91, $5.00)"] = (eps_as({2008: 12.91, 2009: round((-291.692 + 1981.398) / 337.737, 2)}), engine0, BETW)
V["FY2008 kept at GAAP $2.09"] = (eps_as({2008: 2.09}), engine0, BETW)
V["FY2012 excluded, FY2011's $11.47 stands"] = (eps_as({2012: None}), engine0, BETW)
V["FY2012 at the company's $9.48"] = (eps_as({2012: 9.48}), engine0, BETW)
V["FY2012 without its write-downs only ($8.45)"] = (eps_as({2012: 8.45}), engine0, BETW)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["eps_normalized"].update({y: x for y, x in {"2000": 2.46, "2003": 3.43, "2004": 5.03}.items() if y in v["eps_normalized"]})
V["EPS net of the accounting changes ($2.46, $3.43, $5.03)"] = (f, engine0, None)
FWD = '    fwd = [latest["sales_pct"]] * 2\n'
V["BASE on the latest quarter's production growth"] = (facts0, engine0, (FWD, '    fwd = [latest["boe_pct"]] * 2\n'))
f = copy.deepcopy(facts0)
for p in f["prints"]:
    r = p["raw"]
    if "deriv_m" in r:                            # the derivative line out of revenues and pre-tax income
        r.update(rev_m=r["rev_m"] - r["deriv_m"], rev_prior_m=r["rev_prior_m"] - r["deriv_prior_m"], pretax_m=r["pretax_m"] - r["deriv_m"],
                 pretax_prior_m=r["pretax_prior_m"] - r["deriv_prior_m"])
        m, m0 = r["pretax_m"] / r["rev_m"] * 100, r["pretax_prior_m"] / r["rev_prior_m"] * 100
        p.update(sales_b=round(r["rev_m"] / 1000, 3), sales_pct=round((r["rev_m"] / r["rev_prior_m"] - 1) * 100, 1), pretax_margin=round(m, 2),
                 pretax_margin_prior=round(m0, 2), margin_bp=round((m - m0) * 100, 1))
V["revenue and margin without the derivative line of 2013"] = (f, engine0, None)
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
