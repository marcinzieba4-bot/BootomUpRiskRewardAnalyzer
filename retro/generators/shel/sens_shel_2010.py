#!/usr/bin/env python3
"""How far each SHEL 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read. Variants run in parallel processes.

    python3 retro/generators/shel/sens_shel_2010.py <scratch-out>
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
dates = weekly_dates("2010-01-01", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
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
json.dump(base, open(os.path.join(OUT, "main_shel_2010.json"), "w"), indent=0)
V = {}


def eps(f, kv):
    """set the EPS of the years kv names, on the ADR, in every vintage and Q4 print"""
    for v in f["history_vintages"]:
        v["eps_normalized"].update({y: e for y, e in kv.items() if y in v["eps_normalized"]})
    for p in f["prints"]:
        if "fy_actual" in p and str(p["fy_actual"]["fy"]) in kv:
            p["fy_actual"]["eps_normalized"] = kv[str(p["fy_actual"]["fy"])]
    return f


FWD = '    fwd = [latest["sales_pct"]] * 2\n'
NOW = "    eps_now = eps_hist[last_fy]\n"
W10 = "if d > minus_years(as_of, 10) and"
W5 = "if d > minus_years(as_of, 5) and"
# 1. the history keeps eleven years between a Q4 release and its 20-F (the CVX reading)
V["eleven years between a Q4 release and its 20-F"] = (facts0, engine0, ("while len(reported(h)) > 10:", "while False:"))
# 2./3. the company's current-cost-of-supplies EPS, basic, twice the Q4 releases' figure (2006-2008 as in sens_shel.py); then without
# its identified items for 2010-2012, the years for which a Q4 release prints it a share
CCS = {"2006": 7.88, "2007": 8.78, "2008": 10.16, "2009": 3.20, "2010": 6.08, "2011": 9.22, "2012": 8.64}
V["current-cost-of-supplies EPS for 2006-2012"] = (eps(copy.deepcopy(facts0), CCS), engine0, None)
V["the same, 2010-2012 without identified items ($5.90, $7.94, $8.04)"] = (eps(copy.deepcopy(facts0), {**CCS, "2010": 5.90, "2011": 7.94, "2012": 8.04}), engine0, None)


def no2009(f):
    """2009 out of the EPS history, its days out of the window"""
    for v in f["history_vintages"]:
        if v["eps_normalized"].pop("2009", None):
            v["eps_excluded"] = {"2009": "TEST"}
    for p in f["prints"]:
        if p["quarter"] == "Q4 2009":
            p["fy_actual"].update(eps_normalized=None, excluded_note="TEST")
    return f


def ifrs(f):
    """history and window from 2004, IFRS years only"""
    for v in f["history_vintages"]:
        for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
            v[k] = {y: x for y, x in v[k].items() if y >= "2004"}
        v["pe_window_start"] = "2004-01-01"
    return f


V["2009 excluded, its days out of the window"] = (no2009(copy.deepcopy(facts0)), engine0, None)
V["history and window from 2004, IFRS only"] = (ifrs(copy.deepcopy(facts0)), engine0, None)
V["BASE on the latest quarter's oil-equivalent production growth"] = (facts0, engine0, (FWD, '    fwd = [latest["production_pct"]] * 2\n'))
V["the last four reported quarters' EPS as the anchor (not an r2 rule)"] = (facts0, engine0, (NOW, "    eps_now = round(sum(p['eps_q'] for p in public[-4:]), 2)\n"))
V["a five-year P/E window"] = (facts0, engine0, (W10, W5))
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
