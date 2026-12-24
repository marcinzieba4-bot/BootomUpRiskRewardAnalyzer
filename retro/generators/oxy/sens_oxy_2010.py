#!/usr/bin/env python3
"""How far each OXY 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read. Variants run in parallel processes.

    python3 retro/generators/oxy/sens_oxy_2010.py <scratch-out>
"""
import contextlib, copy, io, json, multiprocessing, os, re, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_oxy as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("OXY"), load_series("^GSPC")
dates = weekly_dates("2010-01-01", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_oxy with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_oxy_variant")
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
json.dump(base, open(os.path.join(OUT, "main_oxy_2010.json"), "w"), indent=0)
V = {}
# GAAP EPS from continuing operations, diluted, each from the latest filing that prints it: 2000-2003 before the split of August 2006 (the vintages' sources tell the
# builder which to halve); 2008 and 2009 again without the Argentine operations from the FY2010 filings
GAAP = {"2000": 4.22, "2001": 3.15, "2002": 3.12, "2003": 4.12, "2004": 6.00, "2005": 6.16, "2006": 4.88, "2007": 6.03, "2008": 8.32, "2009": 3.59, "2010": 5.61, "2011": 8.16, "2012": 5.71}
LATER = {"2008": 8.74, "2009": 3.87}                         # the FY2010 10-K (2008) and the Q4 2010 release (2009)


def history(own, later=None):
    """every vintage and Q4 print with `own` EPS by year, a year in `later` at that figure from the filing that restates it"""
    later = later or {}
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        for y in v["eps_normalized"]:
            if y in later and v["published"] > "2011":
                v["eps_normalized"][y] = later[y]
            elif y in own:
                v["eps_normalized"][y] = own[y]
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a:
            if str(a["fy"]) in own:
                a["eps"] = own[str(a["fy"])]
            for y in list(a.get("restates", {})):
                a["restates"][y] = later[y] if y in later and y != "2008" and p["published"] > "2011" else own.get(y, a["restates"][y])
    return f


V["GAAP diluted EPS from continuing operations throughout"] = (history(GAAP, LATER), engine0, None)
V["FY2012 at GAAP $5.71"] = (history({"2012": 5.71}), engine0, None)
V["2009 kept at $3.78 (not restated to $3.92 without Argentina)"] = (history({"2009": 3.78}), engine0, None)
FWD = '    fwd = [latest["sales_pct"]] * 2\n'
V["BASE on the latest quarter's production growth"] = (facts0, engine0, (FWD, '    fwd = [latest["prod_pct"]] * 2\n'))
R_BB = "_cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0"
assert engine0.count(R_BB) == 1
V["no net share term"] = (facts0, engine0.replace(R_BB, "0.0"), None)
V["a five-year P/E window"] = (facts0, engine0, ("if d > minus_years(as_of, 10) and", "if d > minus_years(as_of, 5) and"))
W = "WEIGHTS = [0.20, 0.20, 0.15, 0.15, 0.15, 0.15]"
assert engine0.count(W) == 1
V["chemical net sales out, its weight on production"] = (facts0, engine0.replace(W, "WEIGHTS = [0.40, 0.00, 0.15, 0.15, 0.15, 0.15]"), None)
# every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-11.0", "-66.0", "-53.0", "-85.0", "-1850.0")), ("XBULL", ("14.0", "26.0", "52.0", "422.0", "1090.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    keys = ['float(LATEST["prod_pct"])', 'float(LATEST["chem_pct"])', 'float(LATEST["sales_pct"])', 'float(LATEST["eps_pct"])',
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
