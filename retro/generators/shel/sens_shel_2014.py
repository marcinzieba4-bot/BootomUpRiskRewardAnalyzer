#!/usr/bin/env python3
"""How far each SHEL 2014-2017 judgement call moves the classes: rebuild the 208 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read. Variants run in parallel processes.

    python3 retro/generators/shel/sens_shel_2014.py <scratch-out>
"""
import contextlib, copy, io, json, multiprocessing, os, re, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_shel as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("SHEL"), load_series("^GSPC")
dates = weekly_dates("2014-01-06", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 208
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_shel with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_shel_variant")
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
json.dump(base, open(os.path.join(OUT, "main_shel_2014.json"), "w"), indent=0)
V = {}


def eps(f, kv):
    """set the EPS of the years kv names, on the ADR, in every vintage and Q4 print; an excluded year named there returns"""
    for v in f["history_vintages"]:
        yrs = [y for y in v["revenue_usd_b"] if y in kv]
        v["eps_normalized"] = dict(sorted({**v["eps_normalized"], **{y: kv[y] for y in yrs}}.items()))
        if v.get("eps_excluded"):
            v["eps_excluded"] = {y: n for y, n in v["eps_excluded"].items() if y not in kv}
    for p in f["prints"]:
        if "fy_actual" in p and str(p["fy_actual"]["fy"]) in kv:
            p["fy_actual"]["eps_normalized"] = kv[str(p["fy_actual"]["fy"])]
            for c in p.get("corrected", []):
                c["fy_actual"].pop("eps_normalized", None)
        if "fy_actual" in p:
            p["fy_actual"].pop("restates", None)
    return f


def out(f, y):
    """year y out of the EPS history, its days out of the window"""
    for v in f["history_vintages"]:
        if v["eps_normalized"].pop(y, None):
            v["eps_excluded"] = {**v.get("eps_excluded", {}), y: "TEST"}
    for p in f["prints"]:
        if p["quarter"] == f"Q4 {y}":
            p["fy_actual"].update(eps_normalized=None, excluded_note="TEST")
    return f


def plain(f, key):
    """the Q4 2014 results as first reported, or 2012 as first reported until the FY2013 20-F"""
    for p in f["prints"]:
        if key in p:
            p.pop(key)
        if key in p.get("fy_actual", {}):
            p["fy_actual"].pop(key)
    return f


FWD = '    fwd = [latest["sales_pct"]] * 2\n'
NOW = "    eps_now = eps_hist[last_fy]\n"
W10 = "if d > minus_years(as_of, 10) and"
W5 = "if d > minus_years(as_of, 5) and"
F0 = lambda: copy.deepcopy(facts0)
V["2015 kept at its reported $0.60"] = (eps(F0(), {"2015": 0.60}), engine0, None)
V["2015 derived without its identified items ($2.74)"] = (eps(F0(), {"2015": 2.74}), engine0, None)
V["2016 derived without its identified items ($2.08)"] = (eps(F0(), {"2016": 2.08}), engine0, None)
V["2016 excluded too, its days out of the window (2014's $4.72 stands)"] = (out(F0(), "2016"), engine0, None)
V["2009 excluded, its days out of the window"] = (out(F0(), "2009"), engine0, None)
# the company's current-cost-of-supplies EPS, basic, twice the Q4 releases' figure (to 2012 as in sens_shel_2010.py); then without its identified
# items from 2010, the years for which a Q4 release prints it a share
CCS = {"2006": 7.88, "2007": 8.78, "2008": 10.16, "2009": 3.20, "2010": 6.08, "2011": 9.22, "2012": 8.64, "2013": 5.32, "2014": 6.04, "2015": 1.22, "2016": 0.90}
EXI = {**CCS, "2010": 5.90, "2011": 7.94, "2012": 8.04, "2013": 6.20, "2014": 7.14, "2015": 3.38, "2016": 1.84}
V["current-cost-of-supplies EPS for 2006-2016, 2015 in"] = (eps(F0(), CCS), engine0, None)
V["the same, 2010-2016 without identified items"] = (eps(F0(), EXI), engine0, None)
V["2012 as first reported until the FY2013 20-F"] = (plain(F0(), "restates"), engine0, None)
V["the Q4 2014 results without their corrections"] = (plain(F0(), "corrected"), engine0, None)
V["the 6-K of 2016-01-20's income range ($1.6-2.0 billion, $0.56 an ADR) as the 2015 EPS on 2016-01-22 and 2016-01-29"] = (
    facts0, engine0, (NOW, '    eps_now = 0.56 if as_of in ("2016-01-22", "2016-01-29") else eps_hist[last_fy]\n'))
V["BASE on the latest quarter's oil-equivalent production growth"] = (facts0, engine0, (FWD, '    fwd = [latest["production_pct"]] * 2\n'))
V["the last four reported quarters' EPS as the anchor (not an r2 rule)"] = (facts0, engine0, (NOW, "    eps_now = max(0.01, round(sum(p['eps_q'] for p in public[-4:]), 2))\n"))
V["a five-year P/E window"] = (facts0, engine0, (W10, W5))
V["no energy-transition factor pair"] = (facts0, engine0, ("        factors = [(f\"Lower-carbon", "        factors = [] and [(f\"Lower-carbon"))
for lab, vals in (("BEAR", ("-12.0", "-18.0", "-42.0", "-15.0", "-960.0")), ("XBULL", ("6.0", "20.0", "42.0", "13.0", "260.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    keys = ['float(LATEST["production_pct"])', 'float(LATEST["product_sales_pct"])', 'float(LATEST["sales_pct"])', 'float(LATEST["chemical_sales_pct"])',
            'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["pretax_margin_bp"])']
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
