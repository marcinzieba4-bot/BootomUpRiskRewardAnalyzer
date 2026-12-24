#!/usr/bin/env python3
"""How far each TMO 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/tmo/sens_tmo_1013.py <scratch-out>

The variants change only encodings of facts the sheet carries (retro/README.md, "TMO 2010-2013").
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_tmo as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("TMO"), load_series("^GSPC")
dates = weekly_dates("2010-01-01", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(*pairs, every=()):
    """A copy of build_tmo with lines of its source replaced (the module on disk is untouched); `every` replaces each occurrence."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in pairs:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    for old, new in every:
        assert old in src, old
        src = src.replace(old, new)
    m = types.ModuleType("build_tmo_variant")
    m.__file__ = B.__file__
    exec(compile(src, B.__file__, "exec"), m.__dict__)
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
json.dump(base, open(os.path.join(OUT, "main_tmo_1013.json"), "w"), indent=0)
V = {}
# 1. the adjusted EPS guides' midpoints as current-FY EPS (the non-GAAP guide, which also removes recurring amortization)
mod1 = variant_module(('    eps_now = eps_hist[last_fy]            #', '    eps_now = round(sum(ga["eps_adj"]) / 2, 3) if ga else eps_hist[last_fy]  #'))
V["the adjusted EPS guides' midpoints as current-FY EPS"] = (facts0, engine0, mod1)
# 2. the revenue guides in dollars read as growth on the last full year's reported revenues instead of the growth the release states
mod2 = variant_module(('        fwd = list(gr["rev_growth"])\n',
                       '        fwd = [round((x / last_rev - 1) * 100, 2) for x in gr["rev_guide_usd_b"]]\n'))
V["the dollar revenue guides read as growth on the last reported year"] = (facts0, engine0, mod2)
# 3. no net buyback term (the 2006-2007 merger shares in the ten-year share CAGR not read as dilution)
e3 = engine0.replace("BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0",
                     "BUYBACK           = 0.0")
assert e3 != engine0
V["no net buyback term"] = (facts0, e3, B)
# 4. the two discontinued-operations recasts (8-Ks of 2011-07-12 and 2012-08-10) not read as vintages
f = copy.deepcopy(facts0)
f["history_vintages"] = [v for v in f["history_vintages"] if v["published"] not in ("2011-07-12", "2012-08-10")]
V["the 2011 and 2012 recasts not read as vintages"] = (f, engine0, B)
# 5. organic growth computed from the components where the release states it (Q2 2012 on)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    r = p["raw"]
    if "organic_stated" in r:
        if p["quarter"] == "Q3 2012":       # the release states no pro forma total for the quarter: n/r
            continue
        r.pop("organic_stated")
        p["organic_pct"] = round(r["growth_pct"] - r["fx_pct"] - r["acq_pct"] + 0.0, 1)
V["organic growth from the components where the release states it"] = (f, engine0, B)
# 6. organic growth n/r on the prints against a pro forma base (Q2 2011 to Q3 2012): scored at BASE
mod6 = variant_module(('    for p in [p for p in facts["prints"] if p["published"] <= as_of]:   # a print public on AS_OF must match its raw figures\n'
                       '        check_print(p)\n', ''), every=(("{latest['organic_pct']:+.1f}%", "{latest['organic_pct']}%"),))
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["quarter"] in ("Q2 2011", "Q3 2011", "Q4 2011", "Q1 2012", "Q2 2012", "Q3 2012"):
        p["organic_pct"] = None
V["organic growth n/r on the prints against a pro forma base"] = (f, engine0, mod6)
# 7. no dividend (the 2012-2013 rates left out)
f = copy.deepcopy(facts0)
f["dividends"] = []
for v in f["history_vintages"]:
    v["dividend_annual"] = 0.0
V["no dividend"] = (f, engine0, B)
# 8. FY2001 excluded on its charges alone (the 2008-2009 batch's largest call; the history from FY2002 while FY2001 is in it)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "fiscal_year_ends"):
        v[k] = {y: x for y, x in v[k].items() if int(y) >= 2002}
    v["pe_window_start"] = "2001-12-30"
V["FY2001 excluded on its charges alone (history from FY2002)"] = (f, engine0, B)
# 9. a five-year P/E window
mod9 = variant_module(('    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]\n',
                       '    window = [d for d in days if d > minus_years(as_of, 5) and (not h["pe_window_start"] or d >= h["pe_window_start"])]\n'))
V["a five-year P/E window"] = (facts0, engine0, mod9)
# 10./11. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-14.0", "-73.0", "-22.0", "-1630.0", "-940.0")), ("XBULL", ("7.0", "185.0", "44.0", "490.0", "1040.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["organic_pct"])', '_f(LATEST["eps_pct"])', '_f(LATEST["sales_pct"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else _f(LATEST["opm_bp"])',
                         '_f(LATEST["ptm_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
