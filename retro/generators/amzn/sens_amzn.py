#!/usr/bin/env python3
"""How far each AMZN 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read. Four processes.

    python3 retro/generators/amzn/sens_amzn.py <scratch-out>
"""
import contextlib
import copy
import io
import json
import math
import multiprocessing
import os
import runpy
import shutil
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_amzn as B  # noqa: E402
import retro_tool as T  # noqa: E402

OUT = sys.argv[1]
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series("AMZN"), B.load_series("^GSPC")
dates = B.weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()
V = {"main": (facts0, engine0)}


def variant(name, fn=None, engine=engine0):
    f = copy.deepcopy(facts0)
    if fn:
        fn(f)
    V[name] = (f, engine)


def swap(e, old, new):
    assert e.count(old) == 1, old
    return e.replace(old, new)


def fy03(f):        # the FY2006 and FY2007 10-Ks print 2003's $0.08, $5,264M and 419M shares; the FY2008 vintage takes them from there
    for v in f["history_vintages"]:
        v["eps_normalized"] = {"2003": 0.08, **v["eps_normalized"]}
        v["revenue_usd_b"] = {"2003": 5.264, **v["revenue_usd_b"]}
        v["diluted_shares_m"] = {"2003": 419.0, **v["diluted_shares_m"]}
        v["pe_window_start"] = "2003-01-01"


def no04(f):
    for v in f["history_vintages"]:
        for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
            v[k].pop("2004")
        v["pe_window_start"] = "2005-01-01"


def at04(f):        # derived: ($588.451M - $245M) / 424.757M diluted shares
    for v in f["history_vintages"]:
        v["eps_normalized"]["2004"] = round((588.451 - 245.0) / 424.757, 2)


def latest_q(col):
    def fn(f):
        for g in f["guides"]:
            if g.get("level_stated"):
                p = next(p for p in f["prints"] if p["source"] == g["source"])
                x = [p[col]] * 2
                g["level_m"] = [round(g["prior_sales_m"] * (1 + y / 100), 6) for y in x]
                g["yoy_pct"] = [round((y / g["prior_sales_m"] - 1) * 100 + 0.0, 1) for y in g["level_m"]]
    return fn


def low_end(i):
    def fn(f):
        for g in f["guides"]:
            if g.get("level_stated"):
                g["level_m"] = [g["level_m"][i]] * 2
                g["yoy_pct"] = [g["yoy_pct"][i]] * 2
    return fn


def long_rev(f):
    r = facts0["rule_t"]["sales"]["raw"]
    add = {y: r[y]["sales"][1] / (1e6 if int(y) <= 2001 else 1e3) for y in map(str, range(1998, 2004))}
    for y in ("1998", "1999", "2000", "2001"):
        assert add[y] > 0.5
    add["2002"], add["2003"] = 3.933, 5.264
    for v in f["history_vintages"]:
        first = max(int(y) for y in v["revenue_usd_b"]) - 9
        v["revenue_usd_b"] = {**{y: round(x, 6) for y, x in add.items() if int(y) >= first}, **v["revenue_usd_b"]}


def ex_items(f):    # operating income without the $53M gain (Q2 2008) and the $51M settlement (Q2 2009, 'substantially all')
    for p in f["prints"]:
        r = p["raw"]
        if p["quarter"] == "Q2 2008":
            r["op_income_m"] -= 53
        elif p["quarter"] == "Q2 2009":
            r["op_income_m"] += 51
            r["op_income_prior_m"] -= 53
        else:
            continue
        om, om0 = r["op_income_m"] / r["sales_m"] * 100, r["op_income_prior_m"] / r["sales_prior_m"] * 100
        p["op_margin"], p["op_margin_bp"] = round(om, 2), round((om - om0) * 100 + 0.0, 1)




variant("FY2003 kept at GAAP $0.08: history and window from FY2003", fy03)
variant("FY2004 excluded too (the tax benefit): history and window from FY2005", no04)
variant("FY2004 at $0.81, derived without the tax benefit", at04)
variant("BASE on the latest quarter's reported growth, not the guide", latest_q("sales_pct"))
variant("BASE on the latest quarter's growth excluding exchange rates", latest_q("sales_lc_pct"))
variant("BASE on the low end of each guide", low_end(0))
variant("BASE on the high end of each guide", low_end(1))
variant("the growth factor's median over ten years of net sales", long_rev)
variant("operating income without the 2008 gain and the 2009 settlement", ex_items)
variant("the sales signal on growth excluding exchange rates", None, swap(engine0, 'float(LATEST["sales_pct"]), True', 'float(LATEST["sales_lc_pct"]), True'))
e = swap(engine0, 'MARGIN_CONTRIB    = (FY_MARGIN_BASE - PREV_FY_MARGIN) / FY_MARGIN_BASE if MARGIN_GUIDED else 0.0',
         'MARGIN_CONTRIB    = (OPM_G - PREV_FY_MARGIN) / OPM_G if OPM_G else 0.0')
e = e.replace("import math\n", "import math\nOPM_G = 0.0\nif 'operating income guide' in CATALYST_3 and CATALYST_3.startswith('(3) The FY'):\n"
              "    _a, _b = CATALYST_3.split('$')[1].split('M')[0].split('-')\n    OPM_G = (float(_a.replace(',', '')) + float(_b.replace(',', ''))) / 2 / 1000 / FY_REVENUE_B * 100\n", 1)
variant("a margin step derived from the full-year operating income and net sales guides", None, e)
for lab, vals in (("BEAR", ("-7.0", "-790.0", "143.0", "1252.0", "-4200.0")), ("XBULL", ("839.0", "600.0", "-328.0", "-89.0", "1890.0"))):
    x = engine0
    i0, i1 = x.index("SIGNALS = ["), x.index('THEME_SIGNAL_NAME, "/4"')
    blk = x[i0:i1]
    for key, val in zip(('float(LATEST["sales_pct"])', 'float(LATEST["gross_margin_bp"])', 'float(LATEST["opex_gap_pp"])',
                         'float(LATEST["inventory_gap_pp"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])'), vals):
        blk = swap(blk, key, val)
    variant(f"every data signal at its {lab} value", None, x[:i0] + blk + x[i1:])


def late_t():       # rule T on 2000-2006 only, the start-up years out
    x = engine0
    for k, (unit, lower) in B.RULE_T_KEYS.items():
        v = sorted(y for q, y in facts0["rule_t"][k]["values"].items() if int(q) >= 2000)
        med = v[len(v) // 2]
        worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
        r = lambda z: float(math.floor(z / unit + 0.5) * unit)
        new = (r(worst + (worst - med)), r(worst), r(med), r(best))
        old = tuple(float(z) for z in B.ENGINE_THRESHOLDS[k])
        x = swap(x, ", ".join(map(str, old)), ", ".join(map(str, new)))
    return x


variant("rule T on 2000-2006, the start-up years out", None, late_t())


def classify_all(name):
    f, eng = V[name]
    out = os.path.join(OUT, f"v{list(V).index(name)}")
    shutil.rmtree(out, ignore_errors=True)
    res = {}
    for d in dates:
        with contextlib.redirect_stdout(io.StringIO()):
            B.build(d, f, raw, spx, eng, out)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    shutil.rmtree(out, ignore_errors=True)
    return res


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    with multiprocessing.Pool(4) as pool:
        res = dict(zip(V, pool.map(classify_all, V, chunksize=1)))
    base = res["main"]
    cnt = {}
    for d in dates:
        for x in base[d]:
            cnt[x] = cnt.get(x, 0) + 1
    print("main:", cnt)
    for name in list(V)[1:]:
        r, mv = res[name], {}
        ch = [d for d in dates if r[d][0] != base[d][0]]
        for d in ch:
            k = f"{base[d][0]}->{r[d][0]}"
            mv[k] = mv.get(k, 0) + 1
        print(f"{name}: {len(ch)} classes, {sum(r[d][1] != base[d][1] for d in dates)} tiers {mv} {(ch[0], ch[-1]) if ch else ''}")
