#!/usr/bin/env python3
"""How far each RHO 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/rho/sens_rho_2018.py <scratch-out>      (PART=k/n runs every nth variant)
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_rho as B  # noqa: E402
import retro_tool as T  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series("RO.SW"), B.load_series("^GSPC")
dates = B.weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(*pairs):
    """A copy of build_rho with passages of its source replaced (the module on disk is untouched): variant_module(old, new, ...)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in zip(pairs[::2], pairs[1::2]):
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_rho_variant")
    m.__file__ = B.__file__
    exec(compile(src, B.__file__, "exec"), m.__dict__)
    return m


def classify_all(facts, engine, tag, mod=B, raw=raw):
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


base = classify_all(facts0, engine0, "main" + os.environ.get("PART", "0/1")[0])
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers)
json.dump(base, open(os.path.join(OUT, "main_rho_2018.json"), "w"), indent=0)
V = {}


def years(f, fn):
    """change every vintage's EPS history with fn(vintage, year, value); the results of a print stay"""
    for v in f["history_vintages"]:
        v["eps_normalized"] = {y: fn(v, y, x) for y, x in v["eps_normalized"].items()}
    return f


def start_with(f, y0):
    for v in f["history_vintages"]:
        for k in ("eps_normalized", "revenue_chf_b", "shares_m"):
            v[k] = {y: x for y, x in v[k].items() if int(y) >= y0}
        v["pe_window_start"] = max(v["pe_window_start"], f"{y0}-01-01")
    return f


ORIG = {v["published"]: v for v in json.load(open(B.FACTS, encoding="utf-8"))["history_vintages"]}
# after tax and minorities, a share: impairments of intangible assets and goodwill (reports of 2010-2020): 255/859, 482/857, 97/851, 539/855, 519/863, 1580/863, 47/862, 1141/860, 2645/860, 3097/860, 1570/864, 578/865
IMP = {"2009": 0.30, "2010": 0.56, "2011": 0.11, "2012": 0.63, "2013": 0.60, "2014": 1.83, "2015": 0.05, "2016": 1.33, "2017": 3.08, "2018": 3.60, "2019": 1.82, "2020": 0.67}
CORE = {"2004": 5.72, "2005": 7.84, "2006": 9.86, "2007": 11.85, "2008": 11.04, "2009": 12.34, "2010": 12.78, "2011": 12.30, "2012": 13.49, "2013": 14.27, "2014": 14.29, "2015": 13.49, "2016": 14.53, "2017": 15.34, "2018": 18.14, "2019": 20.16, "2020": 19.16}
new = lambda v: v["published"] >= "2011-01-01"
V["Core EPS from 2004 (amortisation out)"] = (years(copy.deepcopy(facts0), lambda v, y, x: CORE.get(y, x) if new(v) else x), engine0, B)
V["EPS with the impairments of intangible assets kept too, from 2009"] = (years(copy.deepcopy(facts0), lambda v, y, x: round(x - IMP[y], 2) if new(v) and y in IMP else x), engine0, B)
V["EPS as reported from 2009 (one-offs in)"] = (years(copy.deepcopy(facts0), lambda v, y, x: ORIG[v["published"]]["eps_reported"][y] if y >= "2009" else x), engine0, B)
V["EPS as reported in every year"] = (years(copy.deepcopy(facts0), lambda v, y, x: ORIG[v["published"]]["eps_reported"][y]), engine0, B)
V["2014 without the filgrastim gain (CHF 428M before tax, no tax taken) and 2016 without the pension income (341M after tax)"] = (years(copy.deepcopy(facts0), lambda v, y, x: {"2014": round(13.75 - 428 / 863, 2), "2016": round(13.49 - 341 / 860, 2)}.get(y, x)), engine0, B)
# without the US tax reform Core EPS grew 8% at constant rates in 2018, not 19%: its gain is taken as 11 points of 2017's 15.34, in 2018 and every year after it
V["2018-2020 without the lower US tax (CHF 1.69 a share)"] = (years(copy.deepcopy(facts0), lambda v, y, x: round(x - 1.69, 2) if y >= "2018" else x), engine0, B)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["quarter"] in ("Q2 2019", "Q3 2019"):      # Core EPS of the release of 25 July 2019, CHF 11.12 (9.84); it gives no Core operating profit in francs, so the margin stays
        p.update(eps=11.12, eps_prior=9.84, eps_pct=13.0)
        p["raw"]["results"]["eps"] = [11.12, 9.84]
V["the EPS signal of H1 2019 on the Core basis of its release"] = (f, engine0, B)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["quarter"] in ("Q2 2019", "Q3 2019"):      # what the Half-Year Report 2020 states for H1 2019, published a year later: a check of the stand-in, never an input
        h = {"sales": [30469.0, 28111.0], "op": [11626.0, 10534.0], "eps": [10.36, 9.24]}
        m = [h["op"][i] / h["sales"][i] * 100 for i in (0, 1)]
        p["raw"]["results"] = h
        p.update(op_margin=round(m[0], 2), op_margin_bp=round((m[0] - m[1]) * 100, 1), eps=10.36, eps_prior=9.24, eps_pct=round((10.36 / 9.24 - 1) * 100, 1))
V["the results of H1 2019 as the Half-Year Report 2020 gives them a year later"] = (f, engine0, B)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["quarter"] == "Q3 2021":
        p["shares_m"] = 862.0 - 53.309
V["the share count of Q3 2021 without the 53.3 million shares of Novartis (display only)"] = (f, engine0, B)
W = "if d > minus_years(as_of, 10)"
V["a three-year P/E window"] = (facts0, engine0, variant_module(W, "if d > minus_years(as_of, 3)"))
V["a five-year P/E window"] = (facts0, engine0, variant_module(W, "if d > minus_years(as_of, 5)"))
# the non-voting equity security against the bearer share at year-end, from the annual reports' price tables (closing prices)
NES = {1999: 18900 / 26000, 2000: 16510 / 20100, 2001: 118.5 / 136, 2002: 96.35 / 175, 2003: 124.75 / 171.5, 2004: 130.9 / 150, 2005: 197.3 / 219.2, 2006: 218.5 / 247.5, 2007: 195.6 / 213,
       2008: 162.5 / 168.7, 2009: 175.8 / 181, 2010: 137 / 142.8, 2011: 159.2 / 166.6, 2012: 184 / 186.9, 2013: 249.2 / 247.4, 2014: 269.9 / 267.75, 2015: 276.4 / 276.75, 2016: 232.6 / 238, 2017: 246.5 / 246.2, 2018: 243.4 / 239.4, 2019: 314 / 307.6, 2020: 309 / 310}
V["the multiples of the non-voting equity security (each day's price times the ratio at the last year-end)"] = (facts0, engine0, variant_module(
    "    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}", f"    px = {{d: tuple(v * fx * {NES!r}.get(int(d[:4]) - 1, 1) for v in hlc) for d, hlc in raw.items()}}",
    "    check_price_basis(facts, px, as_of)\n", ""))
FWD = 'fwd = [latest["lc_pct"]] * 2'
V["BASE on sales growth in francs"] = (facts0, engine0, variant_module(FWD, 'fwd = [latest["sales_pct"]] * 2'))
V["BASE at 0% growth"] = (facts0, engine0, variant_module(FWD, "fwd = [0.0] * 2"))
e = engine0.replace('"BASE":  FWD_MID + MARGIN_CONTRIB + BUYBACK,', '"BASE":  FWD_MID + MARGIN_CONTRIB,')
assert e != engine0
V["no net share change in BASE"] = (facts0, e, B)
for lab, vals in (("BEAR", ("-6.0", "-510.0", "-11.0", "0.0", "-49.0")), ("XBULL", ("31.0", "250.0", "25.0", "12.0", "38.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["sales_pct"])', 'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])',
                         '_f(LATEST["pharma_pct"])', '_f(LATEST["diag_pct"])', '_f(LATEST["eps_pct"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
low, high = V["every data signal at its BEAR value"][1], V["every data signal at its XBULL value"][1]
V["a five-year window and every data signal at BEAR"] = (facts0, low, variant_module(W, "if d > minus_years(as_of, 5)"))
V["a five-year window and every data signal at XBULL"] = (facts0, high, variant_module(W, "if d > minus_years(as_of, 5)"))
PART = [int(x) for x in os.environ.get("PART", "0/1").split("/")]      # PART=k/n runs every nth variant (independent parts)
for name, (f, e, m, *rest) in list(V.items())[PART[0]::PART[1]]:
    r = classify_all(f, e, f"v{PART[0]}", m, *rest)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
