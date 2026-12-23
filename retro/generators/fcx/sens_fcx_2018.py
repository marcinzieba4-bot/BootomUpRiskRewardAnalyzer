#!/usr/bin/env python3
"""How far each FCX 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read. Variants run in parallel processes.

    python3 retro/generators/fcx/sens_fcx_2018.py <scratch-out>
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
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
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
ADJ = {"2017": (1.17, "2018-01-01"), "2018": (1.52, "2019-01-01"), "2019": (0.02, "2020-01-01"), "2020": (0.54, "2021-01-01")}


def adj(*years):
    f = C()
    for y in years:
        eps(f, y, *ADJ[y])
    return f


# 1. the company's adjusted figures, each from its own Q4 release: FY2017 $1.17, FY2018 $1.52, FY2019 $0.02 (GAAP: a loss), FY2020 $0.54
V["FY2019 at the company's adjusted $0.02"] = (adj("2019"), engine0, None)
V["FY2020 at the company's adjusted $0.54"] = (adj("2020"), engine0, None)
V["FY2017 and FY2018 at the company's adjusted $1.17 and $1.52"] = (adj("2017", "2018"), engine0, None)
V["FY2017-FY2020 all at the company's adjusted figures"] = (adj("2017", "2018", "2019", "2020"), engine0, None)
V["FY2014 and FY2016 at the company's adjusted $1.96 and $0.23"] = (eps(eps(C(), "2014", 1.96, "2015-01-01"), "2016", 0.23, "2017-01-01"), engine0, None)
# 2. FY2020 excluded, FY2018's EPS kept as the anchor of 2021
f = C()
for x in f["prints"]:
    if x.get("fy_actual", {}).get("fy") == 2020:
        x["fy_actual"].update(eps=-9.99, eps_excluded="a loss: SENS")
for v in f["history_vintages"]:
    if v["eps_normalized"].pop("2020", None) is not None:
        v["eps_excluded"]["2020"] = "a loss: SENS"
V["FY2020 excluded, FY2018's $1.79 kept in 2021"] = (f, engine0, None)
# 3. the 8-K/A of 2019-02-07 not a revision of the print
f = C()
f["prints"] = [p for p in f["prints"] if not p.get("corrects")]
V["the 8-K/A of 2019-02-07 left out until the 10-K"] = (f, engine0, None)
# 4. BASE on copper sold growth instead of revenue growth (the XOM production test)
FWD = '    fwd = [latest["sales_pct"]] * 2\n'
V["BASE on the latest quarter's copper sold growth"] = (facts0, engine0, (FWD, '    fwd = [latest["cu_pct"]] * 2\n'))
# 5. a five-year P/E window
V["a five-year P/E window"] = (facts0, engine0, ("if d > minus_years(as_of, 10) and", "if d > minus_years(as_of, 5) and"))
# 6. the net dilution out of BASE
V["no net dilution (BUYBACK 0)"] = (facts0, engine0.replace("BUYBACK           = _cagr(", "BUYBACK           = 0.0 * _cagr("), None)
assert V["no net dilution (BUYBACK 0)"][1] != engine0
# 7. the variable dividend for 2022 counted in the rate from the Q3 2021 10-Q
f = C()
f["dividends"][-1]["quarterly"] = 0.15
V["the 2022 variable dividend in the rate ($0.60)"] = (f, engine0, None)
# 7b. the FY2019 10-K, accepted two seconds before the close of 2020-02-14, from the next trading day
f = C()
next(v for v in f["history_vintages"] if v["published"] == "2020-02-14")["published"] = "2020-02-18"
V["the FY2019 10-K from 2020-02-18"] = (f, engine0, None)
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


def with_engine0(e):
    """The same signal substitution in the None-tolerant copy the builder opens for Q4 2020."""
    z = open(B.ENGINE0, encoding="utf-8").read()
    if e == engine0:
        return None
    if "0.0 * _cagr(" in e:
        return z.replace("BUYBACK           = _cagr(", "BUYBACK           = 0.0 * _cagr(")
    i0, i1 = e.index("SIGNALS = ["), e.index('THEME_SIGNAL_NAME, "/4"')
    j0, j1 = z.index("SIGNALS = ["), z.index('THEME_SIGNAL_NAME, "/4"')
    return z[:j0] + e[i0:i1] + z[j1:]


def one(i):
    if i < 0:
        return classify_all(facts0, engine0, "main")
    name = list(V)[i]
    f, e, sub = V[name]
    z = with_engine0(e)
    if z:
        os.makedirs(OUT, exist_ok=True)
        B.ENGINE0 = os.path.join(OUT, f"engine0_{i}.tmpl")       # this process's copy only
        with open(B.ENGINE0, "w", encoding="utf-8") as fh:
            fh.write(z)
    return classify_all(f, e, f"v{i}", variant_module(*sub) if sub else B)


if __name__ == "__main__":
    with multiprocessing.get_context("fork").Pool(os.cpu_count(), maxtasksperchild=1) as pool:
        it = pool.imap(one, range(-1, len(V)))
        base = next(it)
        cnt, tiers = {}, {}
        for d in dates:
            cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
            tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
        print("main:", cnt, tiers)
        json.dump(base, open(os.path.join(OUT, "main_fcx_2018.json"), "w"), indent=0)
        for name, res in zip(V, it):
            c, t, mv, span = diff(base, res)
            print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
