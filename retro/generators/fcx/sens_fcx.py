#!/usr/bin/env python3
"""How far each FCX 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read. Variants run in parallel processes.

    python3 retro/generators/fcx/sens_fcx.py <scratch-out>
"""
import contextlib, copy, io, json, multiprocessing, os, re, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_fcx as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("FCX"), load_series("^GSPC")
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_fcx with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_fcx_variant")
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
json.dump(base, open(os.path.join(OUT, "main_fcx.json"), "w"), indent=0)
V = {}
VINT, Q408 = "2009-02-27", "Q4 2008"


def fy08(eps, fy07=None):
    """FY2008 kept at `eps` from the Q4 2008 print (and FY2007 at `fy07` from the FY2008 10-K vintage)"""
    f = copy.deepcopy(facts0)
    a = next(p for p in f["prints"] if p["quarter"] == Q408)["fy_actual"]
    a["eps"] = eps
    a.pop("eps_excluded")
    for v in f["history_vintages"]:
        if v["published"] >= VINT:
            v["eps_normalized"].update({"2008": eps, **({"2007": fy07} if fy07 else {})})
            v["eps_excluded"] = {}
    return f


# 1. the company's adjusted net income per share for FY2008 ($7.16) and FY2007 ($9.48), first published in the Q4 2008 release
V["FY2008 and FY2007 at the company's adjusted $7.16 and $9.48 (from the Q4 2008 release and the FY2008 10-K)"] = (fy08(7.16, 9.48), engine0, None)
# 2. FY2008 without its listed impairments and inventory write-downs, derived (no filing publishes it)
V["FY2008 derived without its impairments and inventory write-downs ($4.57)"] = (fy08(round(-29.72 + 17.34 + 15.69 + 1.26, 2)), engine0, None)
# 3. BASE on the latest quarter's copper sold growth instead of revenue growth (the XOM production test)
FWD = '    fwd = [latest["sales_pct"]] * 2\n'
V["BASE on the latest quarter's copper sold growth"] = (facts0, engine0, (FWD, '    fwd = [latest["cu_pct"]] * 2\n'))
# 4. BASE on the releases' own pro forma revenue growth, Phelps Dodge in both years (Q3 2007 $5,066M vs $4,779M, Q4 2007 $4,094M vs
#    $4,587M, Q1 2008 $5,672M vs $4,570M)
PF = {"Q3 2007": round((5066 / 4779 - 1) * 100, 1), "Q4 2007": round((4094 / 4587 - 1) * 100, 1), "Q1 2008": round((5672 / 4570 - 1) * 100, 1)}
V[f"BASE on the releases' pro forma revenue growth {PF}"] = (facts0, engine0, (FWD, f'    fwd = [{PF!r}.get(latest["quarter"], latest["sales_pct"])] * 2\n'))
# 5. a five-year P/E window
V["a five-year P/E window"] = (facts0, engine0, ("if d > minus_years(as_of, 10) and", "if d > minus_years(as_of, 5) and"))
# 6. EPS after the cumulative effect of accounting changes in 2002 and 2003
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["eps_normalized"].update({"2002": 0.87, "2003": 0.97})
V["2002 and 2003 EPS after the accounting changes ($0.87, $0.97)"] = (f, engine0, None)
# 7./8. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-48.0", "106.0", "-30.0", "-135.0", "-1090.0")), ("XBULL", ("47.0", "-33.0", "76.0", "449.0", "2450.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    keys = ['float(LATEST["cu_pct"])', 'float(LATEST["cost_chg"])', 'float(LATEST["sales_pct"])', 'float(LATEST["eps_pct"])',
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
