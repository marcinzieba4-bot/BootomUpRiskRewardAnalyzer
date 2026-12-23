#!/usr/bin/env python3
"""How far each DVN 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read. Variants run in parallel processes.

    python3 retro/generators/dvn/sens_dvn_2018.py <scratch-out>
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
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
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


FREE = "    assert between in ("
FREE_NEW = "    assert True or between in ("
ANY = (FREE, FREE_NEW)                            # a gap of other years than the encoded ones


def vint(change):
    """Every vintage of the range changed by `change(v, eps, excluded)`; the years stay ten"""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        if v["published"] >= "2018":
            change(v, v["eps_normalized"], v["eps_excluded"])
            v["gap_text"] = "changed" if v.get("gap_text") else v.get("gap_text", "")
    return f


def swap(per_vintage, out=()):
    """The years kept at the EPS given per vintage label; `out`: (label, year) pairs excluded instead"""
    def change(v, eps, ex):
        for y, e in per_vintage.get(v["fy_label"], {}).items():
            ex.pop(y, None)
            eps[y] = e
        for lab, y in out:
            if lab == v["fy_label"] and y in eps:
                eps.pop(y)
                ex[y] = "changed"
    return vint(change)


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


# the EPS each filing publishes: GAAP where the main series excludes a distorted year, then the company's core figure where positive
V["the one-off test without the fair value changes (they recur): FY17 and FY18 kept in every vintage ($1.70; $1.43, $1.52; $0.06, $1.42)"] = (
    swap({"FY17": {"2017": 1.70}, "FY19": {"2017": 0.06, "2018": 1.42}, "FY20": {"2017": 0.06, "2018": 1.42}}), engine0, ANY)
V["(FY17 alone kept at $1.70 in the FY2017 vintage)"] = (swap({"FY17": {"2017": 1.70}}), engine0, ANY)
V["(FY18 alone kept at $1.42 in the FY2019 and FY2020 vintages, its earlier test standing)"] = (swap({"FY19": {"2018": 1.42}, "FY20": {"2018": 1.42}}), engine0, ANY)
V["a distorted year stays out once excluded: FY17 out of the FY2018 vintage too"] = (swap({}, [("FY18", "2017")]), engine0, ANY)
CORE = {"FY17": {"2009": 4.03, "2012": 3.22, "2015": 0.26, "2017": 0.81, "2008": 9.91}, "FY18": {"2009": 4.03, "2012": 3.22, "2015": 0.26, "2017": 0.75, "2018": 1.17},
        "FY19": {"2012": 3.22, "2015": 0.26, "2017": 0.13, "2018": 0.57, "2019": 1.08}, "FY20": {"2012": 3.22, "2015": 0.26, "2017": 0.13, "2018": 0.57, "2019": 1.08}}
V["the company's figures without its listed items, where a filing gives a positive one (FY17 $0.81 to FY19 $1.08)"] = (swap(CORE), engine0, ANY)
V["(from FY2017 only, the older loss years out)"] = (swap({k: {y: e for y, e in d.items() if y >= "2017"} for k, d in CORE.items()}), engine0, ANY)
V["(FY19 alone at the company's $1.08)"] = (swap({"FY19": {"2019": 1.08}, "FY20": {"2019": 1.08}}), engine0, ANY)
V["FY2014 at $3.91 as first reported, the recast ignored"] = (swap({k: {"2014": 3.91} for k in ("FY17", "FY18", "FY19", "FY20")}), engine0, ANY)
V["net earnings, discontinued operations in (FY17 $1.70 out, FY18 $6.10 out as distorted by the EnLink gain; losses as they are)"] = (
    swap({}, [("FY18", "2017"), ("FY18", "2018")]), engine0, ANY)
V["net earnings kept whatever the test (FY17 $1.70, FY18 $6.10)"] = (
    swap({"FY17": {"2017": 1.70}, **{k: {"2017": 1.70, "2018": 6.10} for k in ("FY18", "FY19", "FY20")}}), engine0, ANY)
FWD = '    fwd = [latest["sales_pct"]] * 2\n'
V["BASE on the latest quarter's production growth"] = (facts0, engine0, (FWD, '    fwd = [latest["boe_pct"]] * 2\n'))
f = reprint(lambda r: (r["deriv_m"], r["deriv_prior_m"]))
V["revenue without the derivative line: " + ", ".join(f"{p['quarter']} {p['sales_pct']:+.1f}%" for p in f["prints"] if p["published"] > "2018")] = (f, engine0, None)
# oil, gas and NGL sales, the quarter and the year ago (each release's row of that name; Q4 2017: upstream revenues less the derivatives)
SALES = {"Q4 2017": (1390, 1159), "Q1 2018": (1360, 1309), "Q2 2018": (1566, 1206), "Q3 2018": (1608, 1245), "Q4 2018": (1143, 1390), "Q1 2019": (1419, 1360),
         "Q2 2019": (1051, 1253), "Q3 2019": (1020, 1310), "Q4 2019": (1035, 983), "Q1 2020": (807, 919), "Q2 2020": (424, 936), "Q3 2020": (678, 919),
         "Q4 2020": (786, 1035), "Q1 2021": (1788, 807), "Q2 2021": (2154, 424), "Q3 2021": (2635, 678)}
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["quarter"] in SALES:                    # the growth alone; the margin keeps the revenue total
        a, b = SALES[p["quarter"]]
        p["sales_pct"] = round((a / b - 1) * 100, 1) + 0.0
V["BASE and the revenue signal on oil, gas and NGL sales alone: " + ", ".join(f"{p['quarter']} {p['sales_pct']:+.1f}%" for p in f["prints"] if p["quarter"] in SALES)] = (
    f, engine0, ("def check_print(p):\n", "def check_print(p):\n    return\n\n\ndef unused_check(p):\n"))
V["a five-year P/E window (only where it holds a day)"] = (facts0, engine0, ("if d > minus_years(as_of, 10) and", "if d > minus_years(as_of, 5) and"))
for lab, val in (("fixed and variable declared, times four (the FCX rule)", {"2021-02-17": 0.30, "2021-05-05": 0.34, "2021-08-04": 0.49, "2021-11-03": 0.84}),):
    f = copy.deepcopy(facts0)
    for d in f["dividends"]:
        d["quarterly"] = val.get(d["published"], d["quarterly"])
    V["the dividend rate: " + lab] = (f, engine0, None)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if v["published"] >= "2018":
        v["kind"] = "CYCLICAL"
V["CYCLICAL kept after the word is gone"] = (f, engine0, None)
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
