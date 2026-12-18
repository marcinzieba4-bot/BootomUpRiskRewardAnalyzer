#!/usr/bin/env python3
"""How far each EXC 2010-2013 judgement call moves the classes: rebuild the 209 dates of 2010-2013 with one encoding changed (in memory,
into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/exc/sens_exc_1013.py <scratch-out>

The alternative figures are the filings' own (each printed beside a value gen_exc.py or gen_exc_1013.py reads): the adjusted (non-GAAP)
operating EPS of 2006-2008 (the Q4 2006-2008 releases: 3.22, 4.31, 4.20) and of 2009-2012 (the Q4 2009-2012 releases' twelve-month
reconciliations: 4.12, 4.06, 4.16, 2.85); FY2012 without all its listed items but the marks (gen_exc_1013.py's ALT12: $3.30).
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_exc as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("EXC"), load_series("^GSPC")
dates = weekly_dates("2010-01-04", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209, len(dates)
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_exc with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_exc_variant")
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


def add_years(v, rows, start):
    for y, e_, r_, s_ in rows:
        v["eps_normalized"] = dict(sorted({y: e_, **v["eps_normalized"]}.items()))
        v["eps_gaap"] = dict(sorted({y: e_, **v["eps_gaap"]}.items()))
        v["revenue_usd_b"] = dict(sorted({y: r_, **v["revenue_usd_b"]}.items()))
        v["diluted_shares_m"] = dict(sorted({y: s_, **v["diluted_shares_m"]}.items()))
        v["fiscal_year_ends"] = dict(sorted({y: f"{y}-12-31", **v["fiscal_year_ends"]}.items()))
    v["pe_window_start"] = start



base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers)
json.dump(base, open(os.path.join(OUT, "main_exc_1013.json"), "w"), indent=0)
by_year = {}
for d in dates:
    by_year.setdefault(d[:4], {}).setdefault(base[d][0], 0)
    by_year[d[:4]][base[d][0]] += 1
print("by year:", by_year)
V = {}
EPS_LINE = '    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}\n'
WIN_LINE = '    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]\n'


def variant_lines(pairs):
    """A copy of build_exc with several lines of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in pairs:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_exc_variant")
    m.__file__ = B.__file__
    exec(compile(src, B.__file__, "exec"), m.__dict__)
    return m


# 1. FY2012 excluded by the AAPL FY2002 test with the amortization of the commodity contract intangibles read as a one-off ($1.42
#    against $3.30 without the listed items): as the latest year it leaves the history and its own days leave the window, so FY11's
#    $3.75 stands for FY2013 (the NKE FY2018 rule)
mod1 = variant_lines([(EPS_LINE, EPS_LINE.replace(".items()}", '.items() if k != "2012"}')),
                      (WIN_LINE, WIN_LINE.replace('h["pe_window_start"]]', 'h["pe_window_start"] and not (d[:4] == "2012" and 2012 in reported(h))]'))])
V["FY2012 excluded (the commodity contract amortization as a one-off)"] = (facts0, engine0, mod1)
# 2. the company's adjusted (non-GAAP) operating EPS throughout: the history (2006-2012) and every adjusted range as the field
ADJ = {"2006": 3.22, "2007": 4.31, "2008": 4.20, "2009": 4.12, "2010": 4.06, "2011": 4.16, "2012": 2.85}
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["eps_normalized"] = {y: ADJ.get(y, x) for y, x in v["eps_normalized"].items()}
for p in f["prints"]:
    if "fy_actual" in p:
        p["fy_actual"]["eps_normalized"] = ADJ[str(p["fy"])]
f["eps_guides"] = ([dict(g, eps_guide=g["adjusted_shown"]) for g in f["eps_guides"] if "adjusted_shown" in g]
                   + [g for g in f["eps_guides"] if g["basis"] == "adjusted"])
for g in f["eps_guides"]:
    g["basis"] = "GAAP"
    g.pop("adjusted_shown", None)
f["eps_guides"].sort(key=lambda g: (g["published"], int(g["source"][2:])))
V["adjusted (non-GAAP) operating EPS throughout (history 2006-2012 and guides)"] = (f, engine0, B)
# 3. the 2010-2013 adjusted ranges as the field on the GAAP history (a mixed basis)
f = copy.deepcopy(facts0)
for g in f["eps_guides"]:
    if g["basis"] == "adjusted" and g["published"] >= "2010-01-01":
        g["basis"] = "GAAP"
V["the 2010-2013 adjusted ranges as the field on the GAAP history"] = (f, engine0, B)
# 4. BASE at 0% on the four merger quarters (Q2 2012-Q1 2013, against year-ago quarters without Constellation)
mod4 = variant_lines([("    fwd = [sales_pct] * 2\n",
                       '    fwd = [0.0 if latest["quarter"] in ("Q2 2012", "Q3 2012", "Q4 2012", "Q1 2013") else sales_pct] * 2\n')])
V["BASE at 0% on the merger quarters (Q2 2012-Q1 2013)"] = (facts0, engine0, mod4)
# 5. the merger's shares not read as dilution: FY2012's diluted shares at FY2011's
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if "2012" in v["diluted_shares_m"]:
        v["diluted_shares_m"]["2012"] = v["diluted_shares_m"]["2011"]
for p in f["prints"]:
    if p.get("fy_actual", {}).get("fy") == 2012:
        p["fy_actual"]["diluted_shares_m"] = 665.0
V["the merger shares not read as dilution (FY2012 shares at FY2011's)"] = (f, engine0, B)
# 6. a five-year P/E window
mod6 = variant_lines([(WIN_LINE, WIN_LINE.replace("minus_years(as_of, 10)", "minus_years(as_of, 5)"))])
V["a five-year P/E window"] = (facts0, engine0, mod6)
# 7./8. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-3.0", "-5.0", "-15.0", "-1380.0", "-116.0")), ("XBULL", ("16.0", "5.0", "9.0", "890.0", "105.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["nuc_pct"])', '_f(LATEST["dlv_pct"])', '_f(LATEST["sales_pct"])', '_f(LATEST["opm_bp"])',
                         '_f(LATEST["eps_pct"])'), vals):
        assert key in blk
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
