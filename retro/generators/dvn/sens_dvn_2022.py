#!/usr/bin/env python3
"""How far each DVN 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read. Variants run in parallel processes.

    python3 retro/generators/dvn/sens_dvn_2022.py <scratch-out>
"""
import contextlib, copy, io, json, multiprocessing, os, re, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_dvn as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("DVN"), load_series("^GSPC")
dates = weekly_dates("2022-01-01", "2026-12-18", sorted(raw), facts0["prints"])
assert len(dates) == 259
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


def vint(change):
    """Every vintage of the range changed by `change(v, eps, excluded)`; the years stay ten"""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        if v["published"] >= "2022":
            change(v, v["eps_normalized"], v["eps_excluded"])
    return f


def keep(years):
    """The years at the EPS given, in every vintage of the range whose ten years hold them"""
    def change(v, eps, ex):
        for y, e in years.items():
            if y in eps or y in ex:
                ex.pop(y, None)
                eps[y] = e
        v["eps_normalized"] = dict(sorted(eps.items()))
    return vint(change)


def growth(value, both=True):
    """The prints with `value(p)`'s rate as their revenue growth (BASE, and the revenue signal where `both`)"""
    f = copy.deepcopy(facts0)
    for p in f["prints"]:
        if p["published"] >= "2021-11":           # the first dates of 2022 run on the Q3 2021 print
            p["sales_pct"] = round(value(p), 1) + 0.0
    return f


def reprint(f, change):
    """Revenue changed by `change`, every rate re-derived"""
    for p in f["prints"]:
        r = p["raw"]
        if "deriv_m" in r and p["published"] >= "2021-11":
            a, b = change(r)
            r["rev_m"], r["rev_prior_m"] = r["rev_m"] - a, r["rev_prior_m"] - b
            m, m0 = r["pretax_m"] / r["rev_m"] * 100, r["pretax_prior_m"] / r["rev_prior_m"] * 100
            p.update(sales_b=round(r["rev_m"] / 1000, 3), sales_pct=round((r["rev_m"] / r["rev_prior_m"] - 1) * 100, 1) + 0.0,
                     pretax_margin=round(m + 0.0, 2), pretax_margin_prior=round(m0 + 0.0, 2), margin_bp=round((m - m0) * 100 + 0.0, 1))
    return f


pc = lambda a, b: (a / b - 1) * 100               # noqa: E731
names = lambda f: ", ".join(f"{p['quarter']} {p['sales_pct']:+.1f}%" for p in f["prints"] if p["published"] >= "2021-11")  # noqa: E731
NOCHECK = ("def check_print(p):\n", "def check_print(p):\n    return\n\n\ndef unused_check(p):\n")
V["the one-off test without the fair value changes (they recur): FY17 $0.06 and FY18 $1.42 kept while in the ten years; FY21 to FY25 pass on both readings"] = (
    keep({"2017": 0.06, "2018": 1.42}), engine0, None)
V["(FY18 alone kept at $1.42)"] = (keep({"2018": 1.42}), engine0, None)
CORE = {"2012": 3.22, "2015": 0.26, "2017": 0.13, "2018": 0.57, "2019": 1.08, "2021": 3.53, "2022": 8.31, "2023": 5.71, "2024": 4.82, "2025": 3.92}
V["the company's figures without its listed items, where a filing gives a positive one"] = (keep(CORE), engine0, None)
V["(from FY2021 only, the older years out)"] = (keep({y: e for y, e in CORE.items() if y >= "2021"}), engine0, None)
FWD = '    fwd = [latest["sales_pct"]] * 2\n'
V["BASE on the latest quarter's production growth"] = (facts0, engine0, (FWD, '    fwd = [latest["boe_pct"]] * 2\n'))
f = reprint(copy.deepcopy(facts0), lambda r: (r["deriv_m"], r["deriv_prior_m"]))
V["revenue without the derivative line: " + names(f)] = (f, engine0, None)
# oil, gas and NGL sales, the quarter and the year ago (each release's row of that name)
SALES = {"Q3 2021": (2635, 678), "Q4 2021": (2985, 786), "Q1 2022": (3175, 1757), "Q2 2022": (4100, 2154), "Q3 2022": (3668, 2635), "Q4 2022": (3139, 2985),
         "Q1 2023": (2679, 3175), "Q2 2023": (2493, 4100), "Q3 2023": (2882, 3668), "Q4 2023": (2737, 3139), "Q1 2024": (2629, 2679),
         "Q2 2024": (2796, 2493), "Q3 2024": (2665, 2882), "Q4 2024": (3086, 2737), "Q1 2025": (3126, 2629), "Q2 2025": (2710, 2796),
         "Q3 2025": (2809, 2665), "Q4 2025": (2578, 3086), "Q1 2026": (2977, 3126), "Q2 2026": (5106, 2710), "Q3 2026": (5939, 2809),
}
f = growth(lambda p: pc(*SALES[p["quarter"]]))
V["BASE and the revenue signal on oil, gas and NGL sales alone: " + names(f)] = (f, engine0, NOCHECK)


def per_share(p):
    """Revenue per diluted share: the quarter's and the year-ago quarter's counts, from the release's own row"""
    r = [x for x in p["rows"] if x.startswith("Diluted |")][-1].split("|")[1:]
    n = [float(x.replace(",", "")) for x in r]
    assert n[-5] == p["diluted_shares_m"], p["quarter"]
    return pc(p["raw"]["rev_m"] / n[-5], p["raw"]["rev_prior_m"] / n[-1])


f = growth(per_share)
V["BASE and the revenue signal on revenue per diluted share (the mergers paid in shares): " + names(f)] = (f, engine0, NOCHECK)
V["no net buyback (the share counts of the WPX merger out of BASE)"] = (facts0, re.sub(r"(?m)^BUYBACK .*$", "BUYBACK = 0.0", engine0), None)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if v["published"] >= "2022":                  # participating securities out of every count: the 10-Ks' notes
        v["diluted_shares_m"].update({y: n for y, n in {"2019": 401.0, "2020": 377.0, "2021": 665.0, "2022": 653.0}.items() if y in v["diluted_shares_m"]})
V["diluted shares without participating securities from 2019 on"] = (f, engine0, None)
V["a five-year P/E window"] = (facts0, engine0, ("if d > minus_years(as_of, 10) and", "if d > minus_years(as_of, 5) and"))
f = copy.deepcopy(facts0)
DECL = {"2021-11-03": 0.84, "2022-02-16": 1.00, "2022-05-03": 1.27, "2022-08-01": 1.55, "2022-08-02": 1.55, "2022-11-02": 1.35, "2023-02-15": 0.89, "2023-05-09": 0.72, "2023-08-02": 0.49,
        "2023-11-08": 0.77, "2024-02-28": 0.44, "2024-05-02": 0.35, "2024-08-07": 0.44}
for d in f["dividends"]:
    d["quarterly"] = DECL.get(d["published"], d["quarterly"])
V["the dividend rate: fixed and variable declared, times four (the FCX rule)"] = (f, engine0, None)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if v["published"] >= "2021":
        v["kind"] = "CYCLICAL"
V["CYCLICAL instead of DURABLE"] = (f, engine0, None)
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
