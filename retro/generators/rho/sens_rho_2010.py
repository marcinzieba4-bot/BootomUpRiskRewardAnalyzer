#!/usr/bin/env python3
"""How far each RHO 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/rho/sens_rho_2010.py <scratch-out>      (PART=k/n runs every nth variant)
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
dates = B.weekly_dates("2010-01-01", "2013-12-31", sorted(raw), facts0["prints"])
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
json.dump(base, open(os.path.join(OUT, "main_rho_2010.json"), "w"), indent=0)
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
new = lambda v: v["published"] >= "2011-01-01"
RST = lambda v: v["published"] == "2013-03-21"
# after tax and minorities, a share: impairments of intangible assets (reports of 2010-2012): 255/859, 482/857, 97/851, 539/855
IMP = {"2009": 0.30, "2010": 0.56, "2011": 0.11, "2012": 0.63}
CORE = {"2004": 5.72, "2005": 7.84, "2006": 9.86, "2007": 11.85, "2008": 11.04, "2009": 12.19}      # Core EPS as the finance reports print it; later years below
CORE2 = {"2009": 12.34, "2010": 12.78, "2011": 12.30, "2012": 13.62}
V["Core EPS from 2004 (amortisation out)"] = (years(copy.deepcopy(facts0), lambda v, y, x: 13.49 if RST(v) and y == "2012" else CORE2[y] if new(v) and y in CORE2 else CORE.get(y, x)), engine0, B)
V["EPS with the impairments of intangible assets kept too, from 2009"] = (years(copy.deepcopy(facts0), lambda v, y, x: round(x - IMP[y], 2) if new(v) and y in IMP else x), engine0, B)
V["EPS as reported from 2009 (one-offs in)"] = (years(copy.deepcopy(facts0), lambda v, y, x: ORIG[v["published"]]["eps_reported"][y] if y >= "2009" else x), engine0, B)
V["EPS as reported in 2003-2012, window from 2003"] = (start_with(years(copy.deepcopy(facts0), lambda v, y, x: ORIG[v["published"]]["eps_reported"][y]), 2003), engine0, B)
V["2009 as its own report prints it (11.37) in every vintage"] = (years(copy.deepcopy(facts0), lambda v, y, x: 11.37 if y == "2009" else x), engine0, B)
f = copy.deepcopy(facts0)
f["history_vintages"] = [v for v in f["history_vintages"] if v["published"] != "2013-03-21"]
V["2012 not restated for IAS 19"] = (f, engine0, B)
V["history and window from 2003, after the reported loss of 2002"] = (start_with(copy.deepcopy(facts0), 2003), engine0, B)
W = "if d > minus_years(as_of, 10)"
V["a three-year P/E window"] = (facts0, engine0, variant_module(W, "if d > minus_years(as_of, 3)"))
V["a five-year P/E window"] = (facts0, engine0, variant_module(W, "if d > minus_years(as_of, 5)"))
# the non-voting equity security against the bearer share at year-end, from the annual reports' price tables (closing prices)
NES = {1999: 18900 / 26000, 2000: 16510 / 20100, 2001: 118.5 / 136, 2002: 96.35 / 175, 2003: 124.75 / 171.5, 2004: 130.9 / 150, 2005: 197.3 / 219.2, 2006: 218.5 / 247.5, 2007: 195.6 / 213,
       2008: 162.5 / 168.7, 2009: 175.8 / 181, 2010: 137 / 142.8, 2011: 159.2 / 166.6, 2012: 184 / 186.9}
V["the multiples of the non-voting equity security (each day's price times the ratio at the last year-end)"] = (facts0, engine0, variant_module(
    "    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}", f"    px = {{d: tuple(v * fx * {NES!r}.get(int(d[:4]) - 1, 1) for v in hlc) for d, hlc in raw.items()}}",
    "    check_price_basis(facts, px, as_of)\n", ""))
FWD = 'fwd = [latest["lc_pct"]] * 2'
V["BASE on sales growth in francs"] = (facts0, engine0, variant_module(FWD, 'fwd = [latest["sales_pct"]] * 2'))
V["BASE at 0% growth"] = (facts0, engine0, variant_module(FWD, "fwd = [0.0] * 2"))
EXT = {"Q1 2010": 9.0, "Q2 2010": 5.0, "Q3 2010": 6.0, "Q4 2010": 5.0, "Q1 2011": 2.0, "Q2 2011": 2.0, "Q3 2011": 2.0, "Q4 2011": 2.0, "Q1 2012": 3.0}      # the Group without Tamiflu, where stated
V["BASE on growth without Tamiflu where stated"] = (facts0, engine0, variant_module(FWD, f'fwd = [{EXT!r}.get(latest["quarter"], latest["lc_pct"])] * 2'))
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
low = V["every data signal at its BEAR value"][1]
V["a five-year window and every data signal at BEAR"] = (facts0, low, variant_module(W, "if d > minus_years(as_of, 5)"))
V["a five-year window, every data signal at BEAR and BASE at 0% growth"] = (facts0, low, variant_module(W, "if d > minus_years(as_of, 5)", FWD, "fwd = [0.0] * 2"))
PART = [int(x) for x in os.environ.get("PART", "0/1").split("/")]      # PART=k/n runs every nth variant (independent parts)
for name, (f, e, m, *rest) in list(V.items())[PART[0]::PART[1]]:
    r = classify_all(f, e, f"v{PART[0]}", m, *rest)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
