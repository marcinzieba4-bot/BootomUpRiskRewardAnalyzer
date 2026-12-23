#!/usr/bin/env python3
"""How far each FCX 2014-2017 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read. Variants run in parallel processes.

    python3 retro/generators/fcx/sens_fcx_2014.py <scratch-out>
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
dates = weekly_dates("2014-01-01", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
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


V = {}


def eps(f, y, x, first):
    """fiscal year y's EPS at x (on the post-split basis) from the first print or vintage published on or after `first`"""
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and a["fy"] == int(y) and p["published"] >= first:
            a["eps"] = x * (2 if p["published"] < "2011-02-02" else 1)
            a.pop("eps_excluded", None)
    for v in f["history_vintages"]:
        if v["published"] >= first and (y in v["eps_normalized"] or y in v["eps_excluded"]):
            v["eps_excluded"].pop(y, None)
            v["eps_normalized"][y] = x * (2 if v["published"] < "2011-02-02" else 1)
            v["eps_sources"][y] = v["sources"][0]
    return f


C = lambda: copy.deepcopy(facts0)
# 1. the loss years at the company's adjusted figures: $1.96 for FY2014 (Q4 2014 release) and $0.23 for FY2016 (Q4 2016 release); FY2015's
#    $(0.08) is a loss and stays out
V["FY2014 at the company's adjusted $1.96"] = (eps(C(), "2014", 1.96, "2015-01-01"), engine0, None)
V["FY2014 and FY2016 at the company's adjusted $1.96 and $0.23"] = (eps(eps(C(), "2014", 1.96, "2015-01-01"), "2016", 0.23, "2017-01-01"), engine0, None)
# 2. FY2008 without its listed impairments and inventory write-downs, derived ($2.285 after the split; no filing publishes it)
V["FY2008 derived without its impairments and inventory write-downs ($2.285)"] = (eps(C(), "2008", 2.285, "2009-01-01"), engine0, None)
# 3. BASE on copper sold growth instead of revenue growth (the XOM production test)
FWD = '    fwd = [latest["sales_pct"]] * 2\n'
V["BASE on the latest quarter's copper sold growth"] = (facts0, engine0, (FWD, '    fwd = [latest["cu_pct"]] * 2\n'))
# 4. a five-year P/E window
V["a five-year P/E window"] = (facts0, engine0, ("if d > minus_years(as_of, 10) and", "if d > minus_years(as_of, 5) and"))
# 5. the 8-K of 2016-11-09 (Tenke Fungurume discontinued) not a vintage
f = C()
f["history_vintages"] = [v for v in f["history_vintages"] if v["published"] != "2016-11-10"]
V["the recast of 2016-11-09 not a vintage"] = (f, engine0, None)
# 6. the net dilution out of BASE
V["no net dilution (BUYBACK 0)"] = (facts0, engine0.replace("BUYBACK           = _cagr(", "BUYBACK           = 0.0 * _cagr("), None)
assert V["no net dilution (BUYBACK 0)"][1] != engine0
# 7. the dividend cut of March 2015 from the day it was declared instead of the first filing that states it
f = C()
next(d for d in f["dividends"] if d["published"] == "2015-04-23")["published"] = "2015-03-25"
f["dividends"].sort(key=lambda d: d["published"])
for d in f["dividends"]:
    if d["published"] == "2015-03-25":
        d["source"] = "FC1"
V["the dividend cut from 2015-03-25"] = (f, engine0, None)
# 8. DURABLE instead of CYCLICAL: a label, checked to move no price state
f = C()
for v in f["history_vintages"]:
    v["kind"] = "DURABLE"
V["DURABLE instead of CYCLICAL"] = (f, engine0, None)
# 9./10. every data signal at its BEAR or XBULL value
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
    if i < 0:
        return classify_all(facts0, engine0, "main")
    name = list(V)[i]
    f, e, sub = V[name]
    return classify_all(f, e, f"v{i}", variant_module(*sub) if sub else B)


if __name__ == "__main__":
    with multiprocessing.get_context("fork").Pool(os.cpu_count()) as pool:
        it = pool.imap(one, range(-1, len(V)))
        base = next(it)
        cnt, tiers = {}, {}
        for d in dates:
            cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
            tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
        print("main:", cnt, tiers)
        json.dump(base, open(os.path.join(OUT, "main_fcx_2014.json"), "w"), indent=0)
        for name, res in zip(V, it):
            c, t, mv, span = diff(base, res)
            print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
