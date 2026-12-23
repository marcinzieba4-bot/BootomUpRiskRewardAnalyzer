#!/usr/bin/env python3
"""How far each CVX 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read. Variants run in parallel processes.

    python3 retro/generators/cvx/sens_cvx_2018.py <scratch-out> [K/N]   # K/N: every Nth variant only
"""
import contextlib, copy, io, json, multiprocessing, os, re, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_cvx as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("CVX"), load_series("^GSPC")
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_cvx with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_cvx_variant")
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
json.dump(base, open(os.path.join(OUT, "main_cvx.json"), "w"), indent=0)
V = {}


def without(y):
    """year y excluded as distorted: out of the history (the NKE FY2018 rule), its own days out of the P/E window"""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        if y in v["eps_normalized"]:
            del v["eps_normalized"][y]
            v["eps_excluded"] = {**v.get("eps_excluded", {}), y: "variant"}
    for p in f["prints"]:
        if p.get("fy_actual", {}).get("fy") == int(y):
            p["fy_actual"].update(eps_normalized=None, excluded_note="variant")
    return f


def annual(y, eps):
    """another EPS for year y, in the Q4 release's full-year actuals and in every vintage (an excluded year comes back in)"""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        if y in v["eps_normalized"] or y in v.get("eps_excluded", {}):
            v["eps_normalized"][y] = eps
            v.get("eps_excluded", {}).pop(y, None)
    for p in f["prints"]:
        if p.get("fy_actual", {}).get("fy") == int(y):
            p["fy_actual"]["eps_normalized"] = eps
    return f


def adjusted(y18, y19):
    """other figures for 2018 and 2019 from the release of 2020-01-31 on (None: 2019 excluded); GAAP $7.74 stands for 2018 before it"""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        if "2019" in v["eps_normalized"]:
            v["eps_normalized"]["2018"] = y18
            if y19 is None:
                del v["eps_normalized"]["2019"]
                v["eps_excluded"] = {**v["eps_excluded"], "2019": "variant"}
            else:
                v["eps_normalized"]["2019"] = y19
    for p in f["prints"]:
        if p.get("fy_actual", {}).get("fy") == 2019:
            p["fy_actual"].update(eps_normalized=y19, restates={"2018": y18}, **({"excluded_note": "variant"} if y19 is None else {}))
    return f


# 1. no company figure used: 2019 at GAAP is distorted ($8,660M of net special-item charges against $2,924M of net income), so it is excluded
V["GAAP only: 2019 excluded as distorted, FY18's GAAP $7.74 stands"] = (adjusted(7.74, None), engine0, None)
V["GAAP only, 2019 kept in at $1.54"] = (adjusted(7.74, 1.54), engine0, None)
V["2019 at the company's $6.27, 2018 left at GAAP $7.74"] = (adjusted(7.74, 6.27), engine0, None)
# 2. special items out, currency effects left in, derived: ($2,924M + $8,660M) / 1,895.126M and ($14,824M + $1,240M) / 1,914.107M shares
V["2018 and 2019 without special items only, derived ($8.39, $6.11)"] = (adjusted(round((14824 + 1240) / 1914.107, 2), round((2924 + 8660) / 1895.126, 2)), engine0, None)
# 3. 2017 without the items its release names, derived: ($9,195M - $2,020M - $1,440M + $840M) / 1,897.6M shares
V["2017 derived without its tax benefits, gains and charges"] = (annual("2017", round((9195 - 2020 - 1440 + 840) / next(
    p["fy_actual"]["diluted_shares_m"] for p in facts0["prints"] if p["quarter"] == "Q4 2017"), 2)), engine0, None)
# 4. 2016 kept in at the derived figure of sens_cvx_2014.py; 2015 excluded too
V["2016 derived without its named charges and gains ($1.01), kept in"] = (annual("2016", 1.01), engine0, None)
V["2015 excluded: out of the history, its days out of the window"] = (without("2015"), engine0, None)
# 5. the 2009 trough out of the history and the window
V["2009 excluded: out of the history, its days out of the window"] = (without("2009"), engine0, None)
# 6. BASE on the latest quarter's production growth instead of revenue growth (the XOM test)
FWD = '    fwd = [latest["sales_pct"]] * 2\n'
V["BASE on the latest quarter's oil-equivalent production growth"] = (facts0, engine0, (FWD, '    fwd = [latest["production_pct"]] * 2\n'))
# 7. a five-year P/E window
V["a five-year P/E window"] = (facts0, engine0, ("if d > minus_years(as_of, 10) and", "if d > minus_years(as_of, 5) and"))
# 8. (a sum at or below zero, in 2020, keeps the last full year) the EPS anchor: the four quarters reported by AS_OF instead of the last full year (no such rule in r2; shown for scale)
V["trailing four quarters' EPS as the current year's"] = (facts0, engine0, ("    eps_now = eps_hist[last_fy]\n",
    "    q4_ = round(sum([p['eps_q'] for p in facts['prints'] if p['published'] <= as_of][-4:]), 2)\n    eps_now = q4_ if q4_ > 0 else eps_hist[last_fy]\n"))
# 9. without the energy-transition factor pair (it nets to zero)
SIG = '        sig_name = "Energy transition: net effect on hydrocarbon demand"\n'
V["without the energy-transition factor pair"] = (facts0, engine0, (SIG, "        factors = []\n" + SIG))
# 10./11. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-8.0", "-16.0", "-74.0", "-15.0", "-1270.0")), ("XBULL", ("6.0", "7.0", "39.0", "6.0", "630.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    keys = ['float(LATEST["production_pct"])', 'float(LATEST["product_sales_pct"])', 'float(LATEST["sales_pct"])', 'float(LATEST["refinery_pct"])',
            'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["pretax_margin_bp"])']
    for key, val in zip(keys, vals):
        assert blk.count(key) == 1, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], None)


def one(i):
    name = list(V)[i]
    f, e, sub = V[name]
    c, t, mv, span = diff(base, classify_all(f, e, f"v{sys.argv[2].replace(chr(47), chr(95)) if len(sys.argv) > 2 else 0}_{i}", variant_module(*sub) if sub else B))
    return f"{name}: {c} classes, {t} tiers {mv} {span or ''}"


if __name__ == "__main__":
    if len(sys.argv) > 2:
        k, n = map(int, sys.argv[2].split("/"))
        V = dict(list(V.items())[k - 1::n])
    with multiprocessing.get_context("fork").Pool(4) as pool:
        for line in pool.imap(one, range(len(V))):
            print(line)
