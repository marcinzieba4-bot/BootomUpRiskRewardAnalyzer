#!/usr/bin/env python3
"""How far each DVN 2014-2017 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read. Variants run in parallel processes.

    python3 retro/generators/dvn/sens_dvn_2014.py <scratch-out>
"""
import contextlib, copy, io, json, multiprocessing, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_dvn as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("DVN"), load_series("^GSPC")
dates = weekly_dates("2014-01-01", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_dvn with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_dvn_variant")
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
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    return res


V = {}


def keep(years, note=None):
    """The excluded years in `years` kept at the EPS given, from their Q4 print on"""
    f = copy.deepcopy(facts0)
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and str(a["fy"]) in years:
            a["eps"] = years[str(a["fy"])]
            a.pop("eps_excluded", None)
    for v in f["history_vintages"]:
        for y, e in years.items():
            if y in v["eps_excluded"]:
                v["eps_excluded"].pop(y)
                v["eps_normalized"][y] = e
            elif y in v["eps_normalized"]:
                v["eps_normalized"][y] = e
    return f


MONEY = ("    assert between in ([], [2008], [2008, 2009], [2012], [2012, 2013], [2015], [2015, 2016]), (as_of", "    assert True, (as_of")


def drop(year, text):
    """A kept year excluded instead, from its Q4 print on"""
    f = copy.deepcopy(facts0)
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and str(a["fy"]) == year:
            a["eps"], a["eps_excluded"] = -1.0, text
    for v in f["history_vintages"]:
        if v["eps_normalized"].pop(year, None) is not None:
            v["eps_excluded"][year] = text
    return f


def reprint(change):
    """The prints with their revenue changed by `change` and every rate re-derived"""
    f = copy.deepcopy(facts0)
    for p in f["prints"]:
        r = p["raw"]
        if "deriv_m" in r:
            r["rev_m"], r["rev_prior_m"] = r["rev_m"] - change(r)[0], r["rev_prior_m"] - change(r)[1]
            m, m0 = r["pretax_m"] / r["rev_m"] * 100, r["pretax_prior_m"] / r["rev_prior_m"] * 100
            p.update(sales_b=round(r["rev_m"] / 1000, 3), sales_pct=round((r["rev_m"] / r["rev_prior_m"] - 1) * 100, 1) + 0.0,
                     pretax_margin=round(m + 0.0, 2), pretax_margin_prior=round(m0 + 0.0, 2), margin_bp=round((m - m0) * 100 + 0.0, 1))
    return f


# the company's own figures: FY2008 and FY2009 as in sens_dvn_2010.py; FY2011 $6.17, FY2012 $3.22 and FY2013 $4.26 (FY2013 10-K); FY2014 $4.91 and
# FY2015 $2.52 (FY2015 10-K); FY2010 derived from its Q4 release: continuing earnings of $2,333M and listed items of $(204)M over 441M shares
V["FY2014 excluded (its listed items without the fair value changes): FY11's $5.10 stays"] = (drop("2014", "a distorted year"), engine0, MONEY)
V["FY2014 at the company's $4.91"] = (keep({"2014": 4.91}), engine0, None)
V["FY2013 alone at the company's $4.26"] = (keep({"2013": 4.26}), engine0, MONEY)
V["FY2015 alone at the company's $2.52"] = (keep({"2015": 2.52}), engine0, MONEY)
V["every year from FY2008 at the company's figure where positive (FY2016's $(0.08) stays out)"] = (
    keep({"2008": 9.91, "2009": 4.03, "2010": round((2333 + 204) / 441, 2), "2011": 6.17, "2012": 3.22, "2013": 4.26, "2014": 4.91, "2015": 2.52}), engine0, MONEY)
FWD = '    fwd = [latest["sales_pct"]] * 2\n'
V["BASE on the latest quarter's production growth"] = (facts0, engine0, (FWD, '    fwd = [latest["boe_pct"]] * 2\n'))
f = reprint(lambda r: (r["deriv_m"], r["deriv_prior_m"]))
V["revenue without the derivative line: " + ", ".join(f"{p['quarter']} {p['sales_pct']:+.1f}%" for p in f["prints"] if p["published"] > "2014")] = (f, engine0, None)
f = reprint(lambda r: (r.get("gains_m", 0.0), r.get("gains_prior_m", 0.0)))
V["revenue without the asset sale gains: " + ", ".join(f"{p['quarter']} {p['sales_pct']:+.1f}%" for p in f["prints"] if "gains_m" in p["raw"])] = (f, engine0, None)
# oil, gas and NGL sales, the quarter and the year ago (each release's row of that name): without derivatives, marketing and asset sale gains
SALES = {"Q4 2013": (2155, 1883), "Q1 2014": (2557, 1804), "Q2 2014": (2679, 2222), "Q3 2014": (2588, 2341), "Q4 2014": (2086, 2155), "Q1 2015": (1339, 2557),
         "Q2 2015": (1587, 2679), "Q3 2015": (1338, 2588), "Q4 2015": (1118, 2086), "Q1 2016": (825, 1339), "Q2 2016": (1085, 1587), "Q3 2016": (1113, 1338),
         "Q4 2016": (1159, 1118), "Q1 2017": (1309, 825), "Q2 2017": (1206, 1085), "Q3 2017": (1245, 1113)}
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["quarter"] in SALES:                    # the growth alone; the margin keeps the revenue total
        a, b = SALES[p["quarter"]]
        p["sales_pct"] = round((a / b - 1) * 100, 1) + 0.0
V["BASE and the revenue signal on oil, gas and NGL sales alone: " + ", ".join(f"{p['quarter']} {p['sales_pct']:+.1f}%" for p in f["prints"] if p["quarter"] in SALES)] = (
    f, engine0, ("def check_print(p):\n", "def check_print(p):\n    return\n\n\ndef unused_check(p):\n"))
V["a five-year P/E window"] = (facts0, engine0, ("if d > minus_years(as_of, 10) and", "if d > minus_years(as_of, 5) and"))
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if v["published"] > "2010":
        v["eps_normalized"].update({y: e for y, e in {"2005": 6.19, "2006": 5.87, "2007": 6.97}.items() if y in v["eps_normalized"]})
V["2005-2007 as before the international operations were discontinued ($6.97 for 2007)"] = (f, engine0, None)
for lab, vals in (("BEAR", ("-34.0", "27.0", "-81.0", "-4.0", "-12430.0")), ("XBULL", ("49.0", "-14.0", "127.0", "42.0", "6360.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(['float(LATEST["boe_pct"])', 'float(LATEST["loe_pct"])', 'float(LATEST["sales_pct"])', 'float(LATEST["eps_pct"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["margin_bp"])'], vals):
        assert blk.count(key) == 1, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], None)


def one(i):
    if i < 0:
        return classify_all(facts0, engine0, "main")
    f, e, sub = V[list(V)[i]]
    try:
        return classify_all(f, e, f"v{i}", variant_module(*sub) if sub else B)
    except (AssertionError, KeyError, ValueError) as x:
        return repr(x)


if __name__ == "__main__":
    with multiprocessing.get_context("fork").Pool(4) as pool:
        base, *rest = pool.map(one, range(-1, len(V)), chunksize=1)
    cnt, tiers = {}, {}
    for d in dates:
        cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
        tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
    print("main:", cnt, tiers)
    for name, b in zip(V, rest):
        if isinstance(b, str):
            print(name, "FAILED", b)
            continue
        mv = {}
        ch = [d for d in dates if base[d][0] != b[d][0]]
        for d in ch:
            k = f"{base[d][0]}->{b[d][0]}"
            mv[k] = mv.get(k, 0) + 1
        print(f"{name}: {len(ch)} classes, {sum(base[d][1] != b[d][1] for d in dates)} tiers {mv} {(ch[0], ch[-1]) if ch else ''}")
