#!/usr/bin/env python3
"""How far each RHO 2022-2026 judgement call moves the classes: rebuild the 207 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/rho/sens_rho_2022.py <scratch-out>      (PART=k/n runs every nth variant)

The last part also builds the 52 refused dates two ways, as a check only: with 2023 as the Finance Report 2024 gives it a year later, and at 2022.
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
dates = B.weekly_dates("2022-01-03", "2026-12-18", sorted(raw), facts0["prints"])
assert len(dates) == 207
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


def classify_all(facts, engine, tag, mod=B, raw=raw, dates=dates):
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
json.dump(base, open(os.path.join(OUT, "main_rho_2022.json"), "w"), indent=0)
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
# after tax and minorities, a share: impairments of intangible assets and goodwill (reports of 2010-2024, the tables of 2025): 255/859, 482/857, 97/851, 539/855, 519/863, 1580/863, 47/862, 1141/860, 2645/860, 3097/860, 1570/864, 578/865, 534/860, 2402/808, 1123/804, 4400/802, 296/803
IMP = {"2009": 0.30, "2010": 0.56, "2011": 0.11, "2012": 0.63, "2013": 0.60, "2014": 1.83, "2015": 0.05, "2016": 1.33, "2017": 3.08, "2018": 3.60, "2019": 1.82, "2020": 0.67, "2021": 0.62, "2022": 2.97, "2023": 1.40, "2024": 5.49, "2025": 0.37}
CORE = {"2004": 5.72, "2005": 7.84, "2006": 9.86, "2007": 11.85, "2008": 11.04, "2009": 12.34, "2010": 12.78, "2011": 12.30, "2012": 13.49, "2013": 14.27, "2014": 14.29, "2015": 13.49, "2016": 14.53, "2017": 15.34, "2018": 18.14, "2019": 20.16, "2020": 19.16, "2021": 19.81, "2022": 20.30, "2023": 18.57, "2024": 18.80, "2025": 19.46}
new = lambda v: v["published"] >= "2011-01-01"
V["Core EPS from 2004 (amortisation out)"] = (years(copy.deepcopy(facts0), lambda v, y, x: CORE.get(y, x) if new(v) else x), engine0, B)
V["EPS with the impairments of intangible assets kept too, from 2009"] = (years(copy.deepcopy(facts0), lambda v, y, x: round(x - IMP[y], 2) if new(v) and y in IMP else x), engine0, B)
V["EPS as reported from 2009 (one-offs in)"] = (years(copy.deepcopy(facts0), lambda v, y, x: ORIG[v["published"]]["eps_reported"][y] if y >= "2009" else x), engine0, B)
V["EPS as reported in every year"] = (years(copy.deepcopy(facts0), lambda v, y, x: ORIG[v["published"]]["eps_reported"][y]), engine0, B)
V["2014 without the filgrastim gain (CHF 428M before tax, no tax taken) and 2016 without the pension income (341M after tax)"] = (years(copy.deepcopy(facts0), lambda v, y, x: {"2014": round(13.75 - 428 / 863, 2), "2016": round(13.49 - 341 / 860, 2)}.get(y, x)), engine0, B)
# without the US tax reform Core EPS grew 8% at constant rates in 2018, not 19%: its gain is taken as 11 points of 2017's 15.34, in 2018 and every year after it
V["2018-2025 without the lower US tax (CHF 1.69 a share)"] = (years(copy.deepcopy(facts0), lambda v, y, x: round(x - 1.69, 2) if y >= "2018" else x), engine0, B)
# the tax disputes resolved in 2023 took about 5 points off the growth of Core EPS in 2024 (Finance Report 2024): 5% of 18.57 is taken off 2023
V["2023 without the tax disputes resolved (CHF 0.93 a share)"] = (years(copy.deepcopy(facts0), lambda v, y, x: round(x - 0.93, 2) if y == "2023" else x), engine0, B)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["shares_m"] = {y: x + 53.309 if y >= "2022" else x for y, x in v["shares_m"].items()}
V["the share history as if Novartis' 53.3 million shares had not been bought (net share change in BASE only)"] = (f, engine0, B)
W = "if d > minus_years(as_of, 10)"
V["a three-year P/E window"] = (facts0, engine0, variant_module(W, "if d > minus_years(as_of, 3)"))
V["a five-year P/E window"] = (facts0, engine0, variant_module(W, "if d > minus_years(as_of, 5)"))
# the non-voting equity security against the bearer share at year-end, from the annual reports' price tables (closing prices)
NES = {1999: 18900 / 26000, 2000: 16510 / 20100, 2001: 118.5 / 136, 2002: 96.35 / 175, 2003: 124.75 / 171.5, 2004: 130.9 / 150, 2005: 197.3 / 219.2, 2006: 218.5 / 247.5, 2007: 195.6 / 213,
       2008: 162.5 / 168.7, 2009: 175.8 / 181, 2010: 137 / 142.8, 2011: 159.2 / 166.6, 2012: 184 / 186.9, 2013: 249.2 / 247.4, 2014: 269.9 / 267.75, 2015: 276.4 / 276.75, 2016: 232.6 / 238, 2017: 246.5 / 246.2, 2018: 243.4 / 239.4, 2019: 314 / 307.6, 2020: 309 / 310, 2021: 379.1 / 408.8, 2022: 290.5 / 358.4,
       2023: 244.5 / 261.4, 2024: 255.5 / 270.6, 2025: 255.5 / 270.6}      # no document on hand prints the end of 2025: the ratio of 2024 stands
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
if PART[0] == PART[1] - 1:      # the 52 refused dates, a check only: nothing of it enters a model
    every = B._weekly_dates("2022-01-03", "2026-12-18", sorted(raw), facts0["prints"] + facts0["unreached_prints"])
    refused = [d for d in every if d not in dates]
    assert len(refused) == 52
    open_ = copy.deepcopy(facts0)
    open_["unreached_prints"] = [u for u in open_["unreached_prints"] if "until" not in u]
    f = copy.deepcopy(open_)
    i, v24 = next((i, v) for i, v in enumerate(f["history_vintages"]) if v["fy_label"] == "FY24")
    v = copy.deepcopy(f["history_vintages"][i - 1])
    y9 = lambda k: {**{y: x for y, x in v[k].items() if y >= "2014"}, "2023": v24[k]["2023"]}
    v.update(published="2024-02-01", fy_label="FY23", pe_window_start="2014-01-01", eps_normalized=y9("eps_normalized"), eps_reported=y9("eps_reported"), revenue_chf_b=y9("revenue_chf_b"), shares_m=y9("shares_m"),
             prev_fy_op_margin=31.56, prev_fy_rec_margin=24.29, prev_fy_sales_growth=-7.2, prev_fy_op_growth=-12.8, prev_fy_eps_growth=-7.8, tax_rate=0.1222, fcf_label="FY23", cf_b=16.095, fcf_b=11.446, net_debt_b=18.699,
             groups=[["Pharmaceuticals", 44.612, 6.0], ["Diagnostics", 14.104, -13.0]], dividend_annual=9.6)
    f["history_vintages"].insert(i, v)
    j = next(k for k, p in enumerate(f["prints"]) if p["quarter"] == "Q1 2024")
    p = copy.deepcopy(f["prints"][j - 1])
    p.update(quarter="Q4 2023", published="2024-02-01", source="RH142", span="full year 2023", sales_b=58.716, sales_pct=-7.2, lc_pct=1.0, pharma_pct=6.0, diag_pct=-13.0, period="FY 2023", op_margin=31.56, op_margin_bp=-200.8,
             eps=17.74, eps_prior=19.25, eps_pct=-7.8, shares_m=804.0, raw={"results": {"sales": [58716.0, 63281.0], "op": [18529.0, 21240.0], "eps": [17.74, 19.25]}}, next_print="Q1 2024 print (first-quarter sales, April)")
    f["prints"].insert(j, p)
    q = f["prints"][j + 1]      # the first quarter of 2024 stands at the full year 2023
    q.update({k: p[k] for k in ("period", "op_margin", "op_margin_bp", "eps", "eps_prior", "eps_pct", "shares_m", "raw")})
    for name, g in (("the 52 refused dates with 2023 as the Finance Report 2024 gives it", f), ("the 52 refused dates standing at the full year 2022", open_)):
        r = classify_all(g, engine0, f"x{PART[0]}", dates=refused)
        runs, last = [], None
        for d in refused:
            if r[d] != last:
                runs.append(f"{d} {'/'.join(r[d])}")
                last = r[d]
        c = {}
        for x in r.values():
            c[x[0]] = c.get(x[0], 0) + 1
        print(f"{name}: {c}; {'; '.join(runs)}", flush=True)
