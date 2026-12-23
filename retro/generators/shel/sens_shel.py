#!/usr/bin/env python3
"""How far each SHEL 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read. Variants run in parallel processes.

    python3 retro/generators/shel/sens_shel.py <scratch-out>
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
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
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
json.dump(base, open(os.path.join(OUT, "main_shel.json"), "w"), indent=0)
V = {}
def vint(fn):
    """the fact sheet with fn applied to every vintage and to every Q4 print's full year"""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        fn(v)
    return f


def eps(f, kv):
    """set the EPS of the years kv names, on the ADR, in every vintage and Q4 print"""
    for v in f["history_vintages"]:
        v["eps_normalized"].update({y: e for y, e in kv.items() if y in v["eps_normalized"]})
    for p in f["prints"]:
        if "fy_actual" in p and str(p["fy_actual"]["fy"]) in kv:
            p["fy_actual"]["eps_normalized"] = kv[str(p["fy_actual"]["fy"])]
    return f


def start(y0):
    def fn(v):
        for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
            v[k] = {y: x for y, x in v[k].items() if y >= y0}
        v["pe_window_start"] = f"{y0}-01-01"
    return fn


def with1998(v):
    """1998 (and 1997) back in: 60% of the Group's net income (1997 as first reported, 1998 as restated) over 2,144.3M Royal Dutch shares"""
    first = int(v["fy_label"][2:]) + 2000 - 9
    old = {"1997": (round(0.6 * 7753 / 2144.296, 4), 128.155), "1998": (round(0.6 * 103 / 2144.296, 4), 93.692)}
    for y, (e, r) in old.items():
        if int(y) >= first:
            v["eps_normalized"] = dict(sorted({**v["eps_normalized"], y: e}.items()))
            v["revenue_usd_b"] = dict(sorted({**v["revenue_usd_b"], y: r}.items()))
            v["pe_window_start"] = None


# 1. discontinued operations and accounting changes left in
V["EPS as reported, discontinued operations and accounting changes in"] = (
    eps(copy.deepcopy(facts0), {"2000": 3.61, "2002": 2.82, "2003": 3.62, "2004": 5.48, "2005": 7.56}), engine0, None)
# 2. the company's diluted EPS on current cost of supplies, for the years its releases of 2008 and 2009 give
V["current-cost-of-supplies EPS for 2006-2008 ($7.88, $8.78, $10.16)"] = (
    eps(copy.deepcopy(facts0), {"2006": 7.88, "2007": 8.78, "2008": 10.16}), engine0, None)
# 3. 1998 kept
V["1998 kept at its restated income ($0.03 an ADR), 1997 with it"] = (vint(with1998), engine0, None)
# 4./5. a shorter history
V["history and window from 2001, no Royal Dutch per-share figures"] = (vint(start("2001")), engine0, None)
V["history and window from 2004, IFRS only"] = (vint(start("2004")), engine0, None)
# 6. BASE on the latest quarter's production growth instead of revenue growth (the XOM test)
FWD = '    fwd = [latest["sales_pct"]] * 2\n'
V["BASE on the latest quarter's oil-equivalent production growth"] = (facts0, engine0, (FWD, '    fwd = [latest["production_pct"]] * 2\n'))
# 7. a five-year P/E window
V["a five-year P/E window"] = (facts0, engine0, ("if d > minus_years(as_of, 10) and", "if d > minus_years(as_of, 5) and"))
# 8./9. every data signal at its BEAR or XBULL value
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
    if lab == "BEAR":
        V["a five-year P/E window and every data signal at BEAR together"] = (facts0, e[:i0] + blk + e[i1:], ("if d > minus_years(as_of, 10) and", "if d > minus_years(as_of, 5) and"))


def one(i):
    name = list(V)[i]
    f, e, sub = V[name]
    c, t, mv, span = diff(base, classify_all(f, e, f"v{i}", variant_module(*sub) if sub else B))
    return f"{name}: {c} classes, {t} tiers {mv} {span or ''}"


if __name__ == "__main__":
    with multiprocessing.get_context("fork").Pool(4) as pool:
        for line in pool.imap(one, range(len(V))):
            print(line)
