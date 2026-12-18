#!/usr/bin/env python3
"""How far each TMO 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/tmo/sens_tmo.py <scratch-out>

The figures the variants use that the fact sheet does not carry (FY1997-FY1999 EPS, revenues and diluted shares; FY2005 for an FY2006
exclusion) are each year's figures from the latest filing that reports it, read in the same session (retro/README.md, "TMO").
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
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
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
json.dump(base, open(os.path.join(OUT, "main_tmo.json"), "w"), indent=0)
V = {}
# 1. FY1999 kept (its $65.2M charge against its pre-tax income of $124.8M rather than its $38.8M income from continuing operations):
#    the history and the window run the ten fiscal years (FY1997 $0.87, FY2001 10-K; FY1998 $0.55, FY2002 10-K; FY1999 $0.23, FY2003
#    10-K; revenues $1,811.5M, $1,880.9M, $2,294.6M; diluted shares 176.1M (FY1999 10-K), 163.0M (FY2000), 158.2M (FY2001))
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["eps_normalized"] = {"1997": 0.87, "1998": 0.55, "1999": 0.23, **v["eps_normalized"]}
    v["revenue_usd_b"] = {"1997": 1.8115, "1998": 1.8809, "1999": 2.2946, **v["revenue_usd_b"]}
    v["diluted_shares_m"] = {"1997": 176.1, "1998": 163.0, "1999": 158.2, **v["diluted_shares_m"]}
    v["fiscal_year_ends"] = {"1997": "1998-01-03", "1998": "1999-01-02", "1999": "2000-01-01", **v["fiscal_year_ends"]}
    last = max(int(y) for y in v["eps_normalized"])
    for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "fiscal_year_ends"):   # the ten fiscal years to the latest
        v[k] = {y: x for y, x in v[k].items() if int(y) > last - 10}
    v["pe_window_start"], v["eps_first_excluded"] = None, {}
V["FY1999 kept (the ten years, no excluded year)"] = (f, engine0, B)
# 2. FY2001 excluded too (its charges alone, $107.4M, against its $76.0M income): the history and the window start with FY2002
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "fiscal_year_ends"):
        v[k] = {y: x for y, x in v[k].items() if int(y) >= 2002}
    v["pe_window_start"] = "2001-12-30"
V["FY2001 excluded on its charges alone (history from FY2002)"] = (f, engine0, B)
# 3. FY2006 excluded as distorted ($160.0M of charges against $166.3M): the latest year on the FY2006 vintage (its own days leave
#    the window, FY05's $1.21 stands), then a gap (EPS growth only between years in the history)
f = copy.deepcopy(facts0)
mod3 = variant_module(
    ('    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]\n',
     '    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]\n'
     '    window = [d for d in window if fy(d) != 2006]\n'),
    ('    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}\n',
     '    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})} | {2006}\n'),
    ('    assert all(fy(d) in eps for d in window), (as_of, "P/E window needs EPS for every fiscal year")\n', ''))
for v in f["history_vintages"]:
    v["eps_normalized"].pop("2006")
V["FY2006 excluded as distorted (then a gap)"] = (f, engine0, mod3)
# 4. the adjusted EPS guides' midpoints as current-FY EPS (the non-GAAP guide, which also removes recurring amortization)
mod4 = variant_module(('    eps_now = eps_hist[last_fy]            #', '    eps_now = round(sum(ga["eps_adj"]) / 2, 3) if ga else eps_hist[last_fy]  #'))
V["the adjusted EPS guides' midpoints as current-FY EPS"] = (facts0, engine0, mod4)
# 5. the revenue guides in dollars read as growth on the last full year's reported revenues (the UNH, LLY and HON rule) instead of the
#    growth the release states (for FY2007: against FY2006's reported $3.79B with Fisher from 2006-11-09)
mod5 = variant_module(('        fwd = list(gr["rev_growth"])\n',
                       '        fwd = [round((x / last_rev - 1) * 100, 2) for x in gr["rev_guide_usd_b"]]\n'))
V["the dollar revenue guides read as growth on the last reported year"] = (facts0, engine0, mod5)
# 6. no net buyback term (the merger's 2006-2007 share issuance not read as dilution in BASE)
e6 = engine0.replace("BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0",
                     "BUYBACK           = 0.0")
assert e6 != engine0
V["no net buyback term (the merger shares not read as dilution)"] = (facts0, e6, B)
# 7. organic growth n/r on the prints against pro forma 2006 (Q4 2006 to Q4 2007): scored at BASE
mod7 = variant_module(('    for p in [p for p in facts["prints"] if p["published"] <= as_of]:   # a print public on AS_OF must match its raw figures\n'
                       '        check_print(p)\n', ''), every=(("{latest['organic_pct']:+.1f}%", "{latest['organic_pct']}%"),))
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["fy"] == 2007 or p["quarter"] == "Q4 2006":
        p["organic_pct"] = None
V["organic growth n/r on the prints against pro forma 2006"] = (f, engine0, mod7)
# 8. a five-year P/E window
mod8 = variant_module(('    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]\n',
                       '    window = [d for d in days if d > minus_years(as_of, 5) and (not h["pe_window_start"] or d >= h["pe_window_start"])]\n'))
V["a five-year P/E window"] = (facts0, engine0, mod8)
# 9./10. every data signal at its BEAR or XBULL value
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
