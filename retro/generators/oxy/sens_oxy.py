#!/usr/bin/env python3
"""How far each OXY 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read. Variants run in parallel processes.

    python3 retro/generators/oxy/sens_oxy.py <scratch-out>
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
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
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
json.dump(base, open(os.path.join(OUT, "main_oxy.json"), "w"), indent=0)
V = {}
# GAAP EPS from continuing operations, diluted (1999 basic: the 10-Ks of FY2002 and FY2003 print no other), each from the latest filing read that prints
# it; 1999-2004 before the split of August 2006 (2004: the FY2006 10-K's $3.00 after it)
GAAP = {"1999": 1.28, "2000": 4.22, "2001": 3.15, "2002": 3.12, "2003": 4.12, "2004": 6.00, "2005": 6.16, "2006": 5.15, "2007": 6.05, "2008": 8.33}
CORE99 = 37 / 355.073                                      # FY2002 10-K: core earnings of $37M in 1999, over the basic shares


def history(own, first=None):
    """every vintage and Q4 print with `own` EPS by year; first: the history and the window start with that year"""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        for y, e in own.items():
            if y in v["eps_normalized"]:
                v["eps_normalized"][y] = 4.88 if y == "2006" and v["published"] > "2008" else e     # restated in the Q4 2007 release
        if first:
            for y in [y for y in v["eps_normalized"] if y < first]:
                del v["eps_normalized"][y]
            v["pe_window_start"] = f"{first}-01-01"
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a:
            if str(a["fy"]) in own:
                a["eps"] = own[str(a["fy"])]
            for y in list(a.get("restates", {})):
                a["restates"][y] = 4.88 if y == "2006" and y in own else own.get(y, a["restates"][y])
    return f


V["GAAP diluted EPS from continuing operations throughout"] = (history(GAAP), engine0, None)
V["FY2008 at GAAP $8.33"] = (history({"2008": 8.33}), engine0, None)
V["1999 at the FY2002 10-K's core earnings of $37M ($0.10 a share before the split, derived)"] = (history({"1999": CORE99}), engine0, None)
V["1999 excluded too, the history and the window from 2000"] = (history({}, "2000"), engine0, None)
f = history({})
for p in f["prints"]:
    if p.get("fy_actual"):
        p["fy_actual"]["restates"] = {}
for v in f["history_vintages"]:
    v["eps_normalized"]["2006"] = 5.05
V["2006 kept at $5.05 (not restated to $4.78)"] = (f, engine0, None)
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
