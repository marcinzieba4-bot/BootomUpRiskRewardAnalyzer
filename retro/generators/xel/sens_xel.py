#!/usr/bin/env python3
"""How far each XEL 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/xel/sens_xel.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_xel as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("XEL"), load_series("^GSPC")
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_xel with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_xel_variant")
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
json.dump(base, open(os.path.join(OUT, "main_xel.json"), "w"), indent=0)
V = {}


def hist(f, fn):
    for v in f["history_vintages"]:
        fn(v)
# 1. 2002 at its GAAP EPS with NRG ($(5.77) diluted, net income): a loss, so it takes the years before it and the history and the P/E
#    window start with 2003 (the loss rule), had NRG's losses been read into the year
f = copy.deepcopy(facts0)
def _l(v):
    for k in ("eps_normalized", "eps_gaap", "revenue_usd_b", "diluted_shares_m", "fiscal_year_ends"):
        for y in [y for y in list(v[k]) if y <= "2002"]:
            v[k].pop(y)
    v["pe_window_start"] = "2003-01-01"
hist(f, _l)
V["2002 at GAAP net EPS with NRG (a loss): history and window from 2003"] = (f, engine0, B)
# 2. 1997-1998 (with NRG, as first published) out of the history: the history and the window from 1999, NRG out of every year
f = copy.deepcopy(facts0)
def _n(v):
    for k in ("eps_normalized", "eps_gaap", "revenue_usd_b", "diluted_shares_m", "fiscal_year_ends"):
        for y in ("1997", "1998"):
            v[k].pop(y, None)
    v["pe_window_start"] = "1999-01-01"
hist(f, _n)
V["1997-1998 (with NRG) out: history and window from 1999"] = (f, engine0, B)
# 3. ongoing EPS for 2006 and 2007 ($1.30, $1.43: PSRI's COLI earnings and the settlement out) and the quarters' ongoing figures unused
f = copy.deepcopy(facts0)
def _o(v):
    if "2006" in v["eps_normalized"]:
        v["eps_normalized"]["2006"] = 1.30
    if "2007" in v["eps_normalized"]:
        v["eps_normalized"]["2007"] = 1.43
hist(f, _o)
for p in f["prints"]:
    if p.get("fy_actual", {}).get("fy") == 2007:
        p["fy_actual"]["eps_normalized"] = 1.43
V["ongoing EPS for 2006-2007 ($1.30, $1.43)"] = (f, engine0, B)
# 4. GAAP for 2008 ($1.46 instead of the ongoing $1.45)
f = copy.deepcopy(facts0)
def _g(v):
    if "2008" in v["eps_normalized"]:
        v["eps_normalized"]["2008"] = 1.46
hist(f, _g)
for p in f["prints"]:
    if p.get("fy_actual", {}).get("fy") == 2008:
        p["fy_actual"]["eps_normalized"] = 1.46
V["GAAP $1.46 for 2008"] = (f, engine0, B)
# 5. the FY2007 range used as published (no basis statement)
f = copy.deepcopy(facts0)
for g in f["eps_guides"]:
    g.pop("display_only_from", None)
V["the FY2007 range $1.38-1.42 used (no basis statement)"] = (f, engine0, B)
# 6. no EPS guide used: the last full year's EPS on every date
f = copy.deepcopy(facts0)
f["eps_guides"] = []
V["no EPS guide used: the last full year's EPS"] = (f, engine0, B)
# 7. the Q2 and Q3 2007 prints as their releases showed them (the 10-Q/A restatements unused)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    p.pop("restated", None)
V["the 10-Q/A restatements of Q2-Q3 2007 unused"] = (f, engine0, B)
# 8./9. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-1.0", "-44.0", "-2180.0", "-410.0", "-54.0")), ("XBULL", ("6.0", "19.0", "1000.0", "240.0", "75.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["rse_pct"])', '_f(LATEST["sales_pct"])', '_f(LATEST["opm_bp"])', '_f(LATEST["nm_bp"])',
                         '_f(LATEST["eps_pct"])'), vals):
        assert key in blk
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
# 10. a five-year P/E window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]\n',
                     '    window = [d for d in days if d > minus_years(as_of, 5) and d >= h["pe_window_start"]]\n')
V["a five-year P/E window"] = (facts0, engine0, mod)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
