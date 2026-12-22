#!/usr/bin/env python3
"""How far each AZN 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/azn/sens_azn_2010.py <scratch-out> [k/n]     # k/n: every n-th variant from the k-th (run the shares side by side)
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
K, N = (int(x) for x in (sys.argv[2] if len(sys.argv) > 2 else "0/1").split("/"))
OUT = os.path.join(OUT, f"share{K}")
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_azn as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("AZN"), load_series("^GSPC")
dates = weekly_dates("2010-01-04", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_azn with one passage of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_azn_variant")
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
json.dump(base, open(os.path.join(OUT, "main_azn.json"), "w"), indent=0)
V = {}
EPSNOW = "    eps_now = eps_hist[last_fy]\n"
GUIDED = "    eps_now = round(sum(ga['eps_adj']) / 2, 3) if ga else eps_hist[last_fy]\n"


def with_eps(vals):
    """The facts with some years' EPS replaced in every vintage and Q4 print that reports them: {year: value}."""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        v["eps_normalized"].update({y: e for y, e in vals.items() if y in v["eps_normalized"]})
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and str(a["fy"]) in vals:
            a["eps_normalized"] = vals[str(a["fy"])]
    return f


# 1. the company's Core EPS target as current-year EPS where there is one (2013 has none), history unchanged
V["the Core EPS targets as current-year EPS"] = (facts0, engine0, variant_module(EPSNOW, GUIDED))
# 2. Core EPS throughout: 2006-2008 as in sens_azn.py, 2009 $6.32, 2010 $6.71, 2011 $7.28, 2012 $6.41 (the Q4 releases), and the targets
V["Core EPS throughout (2006-2012 and the targets)"] = (with_eps(
    {"2006": 3.92, "2007": 4.38, "2008": 5.10, "2009": 6.32, "2010": 6.71, "2011": 7.28, "2012": 6.41}), engine0, variant_module(EPSNOW, GUIDED))
# 3. 2011 less the Astra Tech gain, $7.30 - $1.08 (a figure no filing prints)
V["2011 at $6.22, less the Astra Tech gain"] = (with_eps({"2011": 6.22}), engine0, B)
# 4. every year as reported, exceptional items included
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["eps_normalized"] = dict(v["eps_statutory"])
V["EPS as reported in every year (exceptional items in)"] = (f, engine0, B)
# 5. the history and the P/E window from 2003, the first year under IFRS
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
        v[k] = {y: x for y, x in v[k].items() if int(y) >= 2003}
    v["pe_window_start"] = "2003-01-01"
V["history and window from 2003 (IFRS only)"] = (f, engine0, B)
# 6. a five-year P/E window
WIN = "    window = [d for d in days if d > minus_years(as_of, 10)"
V["a five-year P/E window"] = (facts0, engine0, variant_module(WIN, WIN.replace("10)", "5)")))
# 7. the sales guides' words read as ranges at constant exchange rates
WORDS = (("up to a mid", [-5.0, 0.0]), ("flat to a low", [-3.0, 0.0]), ("a low single-digit decline", [-3.0, -1.0]), ("low double-digit range", [-13.0, -10.0]),
         ("low to mid-teens", [-15.0, -11.0]), ("mid-to-high single", [-9.0, -5.0]))
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g["published"] >= "2010-01-01" and g.get("note"):
        rng = next(r for w, r in WORDS if w in g["note"])
        g.update(rev_lc_pct=rng, rev_label="sales growth at constant exchange rates", rev_quote=g["note"])
V["the sales guides' words read as ranges"] = (f, engine0, B)
# 8. BASE on the quarter's growth as reported in dollars
V["BASE on reported growth in dollars"] = (facts0, engine0, variant_module('fwd = [latest["lc_pct"]] * 2', 'fwd = [latest["sales_pct"]] * 2'))
# 9. the latest two payments as the annual dividend
f = copy.deepcopy(facts0)
f["dividends"] += [{"published": p, "source": s, "annual": a, "note": n} for p, s, a, n in (
    ("2010-07-29", "AZ21", 2.41, "0.70 + 1.71"), ("2011-07-28", "AZ26", 2.70, "0.85 + 1.85"),
    ("2012-07-26", "AZ31", 2.85, "0.90 + 1.95"), ("2013-08-01", "AZ37", 2.80, "0.90 + 1.90"))]
V["the latest two payments as the annual dividend"] = (f, engine0, B)
# 10./11. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-23.0", "1.0", "1.0", "-250.0", "-600.0")), ("XBULL", ("16.0", "19.0", "14.0", "190.0", "520.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["us_pct"])', '_f(LATEST["intl_pct"])', 'float(LATEST["sales_pct"])', 'float(LATEST["gross_margin_bp"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["pretax_margin_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
# 12. the lowest-multiple reading: a five-year window with every data signal at BEAR
V["a five-year window and every data signal at BEAR together"] = (facts0, V["every data signal at its BEAR value"][1], V["a five-year P/E window"][2])
# 13. every data signal at XBULL and 2011 less the gain: the highest reading of 2013
V["2011 less the Astra Tech gain and every data signal at XBULL together"] = (V["2011 at $6.22, less the Astra Tech gain"][0], V["every data signal at its XBULL value"][1], B)
for i, (name, (f, e, m)) in enumerate(V.items()):
    if i % N != K:
        continue
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
