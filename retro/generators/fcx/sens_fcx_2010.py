#!/usr/bin/env python3
"""How far each FCX 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read. Variants run in parallel processes.

    python3 retro/generators/fcx/sens_fcx_2010.py <scratch-out>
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
dates = weekly_dates("2010-01-01", "2013-12-31", sorted(raw), facts0["prints"])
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


def eps(y, x, first):
    """fiscal year y's EPS at x (on the post-split basis) from the Q4 print published on or after `first`; None: excluded"""
    f = copy.deepcopy(facts0)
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


# 1. FY2008 without its listed impairments and inventory write-downs, derived ($4.57 before the split; no filing publishes it), in every
#    vintage from the Q4 2008 release on
V["FY2008 derived without its impairments and inventory write-downs ($2.285 after the split)"] = (
    eps("2008", round((-29.72 + 17.34 + 15.69 + 1.26) / 2, 4), "2009-01-01"), engine0, None)
# 2. the company's adjusted $7.16 and $9.48 for FY2008 and FY2007 (the Q4 2008 release)
f = eps("2008", 3.58, "2009-01-01")
for v in f["history_vintages"]:
    if v["published"] >= "2009-01-01" and "2007" in v["eps_normalized"]:
        v["eps_normalized"]["2007"] = 9.48 if v["published"] < "2011-02-02" else 4.74
V["FY2008 and FY2007 at the company's adjusted $7.16 and $9.48 (before the split)"] = (f, engine0, None)
# 3. BASE on copper sold growth instead of revenue growth (the XOM production test)
FWD = '    fwd = [latest["sales_pct"]] * 2\n'
V["BASE on the latest quarter's copper sold growth"] = (facts0, engine0, (FWD, '    fwd = [latest["cu_pct"]] * 2\n'))
# 4. a five-year P/E window
V["a five-year P/E window"] = (facts0, engine0, ("if d > minus_years(as_of, 10) and", "if d > minus_years(as_of, 5) and"))
# 5. the supplemental dividends counted as a rate for a year from each (post-split: $0.50, $0.50, $1.00)
f = copy.deepcopy(facts0)
for d in f["dividends"]:
    d["quarterly"] += {"2010-12-09": 0.25, "2011-04-20": 0.125, "2013-06-03": 0.25}.get(d["published"], 0)
V["the supplemental dividends counted in the annual rate"] = (f, engine0, None)
# 6. the share history from 2008 on only (the Phelps Dodge shares of 2007 and the 2009 offering out of the buyback)
V["no net dilution (BUYBACK 0)"] = (facts0, engine0.replace("BUYBACK           = _cagr(", "BUYBACK           = 0.0 * _cagr("), None)
assert V["no net dilution (BUYBACK 0)"][1] != engine0
# 7. DURABLE instead of CYCLICAL: a label, checked to move no price state
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["kind"] = "DURABLE"
V["DURABLE instead of CYCLICAL"] = (f, engine0, None)
# 8. Q2 2013's EPS without the $0.32 of gains on the acquisitions, derived
f = copy.deepcopy(facts0)
p = next(p for p in f["prints"] if p["quarter"] == "Q2 2013")
p["eps_q"] = 0.17
p["eps_pct"] = round((0.17 / p["eps_q_prior"] - 1) * 100, 1)
V["Q2 2013 EPS without the gains on the acquisitions ($0.17, derived)"] = (f, engine0, None)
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
        json.dump(base, open(os.path.join(OUT, "main_fcx_2010.json"), "w"), indent=0)
        for name, res in zip(V, it):
            c, t, mv, span = diff(base, res)
            print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
