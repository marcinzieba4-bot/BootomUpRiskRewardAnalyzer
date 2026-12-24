#!/usr/bin/env python3
"""How far each OXY 2014-2017 judgement call moves the classes: rebuild the 208 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read. Variants run in parallel processes.

    python3 retro/generators/oxy/sens_oxy_2014.py <scratch-out> [first [last]]    # variants by number, to split the run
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
dates = weekly_dates("2014-01-06", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 208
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
json.dump(base, open(os.path.join(OUT, "main_oxy_2014.json"), "w"), indent=0)
V = {}
# GAAP EPS from continuing operations, diluted (the net figure where the releases of 2015-2017 print no other), each from the latest filing that prints it, by
# publication: 2003-2004 before the split of August 2006; 2013 again without California from the Q4 2014 release; 2010-2012 without it only basic in the FY2014 10-K,
# used there ($4.65, $6.79, $4.72)
GAAP = {"2003": 4.12, "2004": 6.00, "2005": 6.16, "2006": 4.88, "2007": 6.03, "2008": 8.74, "2009": 3.87, "2010": 5.61, "2011": 8.16, "2012": 5.71, "2013": 7.34, "2014": -0.18,
        "2015": -10.64, "2016": -1.31}
LATER = {"2010": 4.65, "2011": 6.79, "2012": 4.72, "2013": 6.12}


def history(own, later=None, out=()):
    """every vintage and Q4 print with `own` EPS by year, a year in `later` at that figure from the 2014 results on; a loss, or a year in `out`, excluded"""
    later = later or {}
    f = copy.deepcopy(facts0)
    val = lambda y, pub, v: None if y in out else later[y] if y in later and pub > "2015" else own.get(y, v)
    for v in f["history_vintages"]:
        for y in list(v["eps_normalized"]):
            x = val(y, v["published"], v["eps_normalized"][y])
            if x is None or x <= 0:
                del v["eps_normalized"][y]
                v["eps_excluded"][y] = "a loss: left out in this variant"
            else:
                v["eps_normalized"][y] = x
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and p["published"] >= "2014":
            x = val(str(a["fy"]), p["published"], a["eps"])
            if x is None or x <= 0:
                a["eps"], a["eps_excluded"] = -1.0, "a loss: left out in this variant"
            else:
                a["eps"] = x
            for y in list(a["restates"]):
                x = val(y, p["published"], a["restates"][y])
                if x is None or x <= 0:
                    del a["restates"][y]
                else:
                    a["restates"][y] = x
    return f


V["FY2015 left out too, FY2014's $4.83 stands from 2016-02-05"] = (history({}, out=("2015",)), engine0, None)
V["GAAP EPS from continuing operations throughout (2014, 2015 and 2016 losses)"] = (history(GAAP, LATER), engine0, None)
V["the loss year's days kept in the window on the current EPS"] = (facts0, engine0, ("    window = [d for d in window if fy(d) not in excluded]\n",
                                                                                    "    eps.update({y: eps_now for y in excluded})\n"))
V["the distributions read as splits (one footing for the window's prices)"] = (facts0, engine0, ("tuple(v * x[\"yahoo_factor\"] for v in hlc) if d < x[\"effective\"] else hlc", "hlc"))
V["current EPS at the mean of the usable years from 2016-02-05"] = (facts0, engine0, ("    eps_now = eps_hist[last_fy]\n",
                                                                                   "    eps_now = round(sum(eps_hist.values()) / len(eps_hist), 2) if as_of > '2016-02-04' else eps_hist[last_fy]\n"))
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
        for line in pool.imap(one, range(int(sys.argv[2]) if len(sys.argv) > 2 else 0, min(len(V), int(sys.argv[3]) + 1 if len(sys.argv) > 3 else len(V)))):
            print(line)
