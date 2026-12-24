#!/usr/bin/env python3
"""How far each XEL 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/xel/sens_xel_1013.py <scratch-out>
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
dates = weekly_dates("2010-01-04", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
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
cnt, tiers, by_year = {}, {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
    by_year.setdefault(d[:4], {}).setdefault(base[d][0], 0)
    by_year[d[:4]][base[d][0]] += 1
print("main:", cnt, tiers)
print("by year:", by_year)
json.dump(base, open(os.path.join(OUT, "main_xel_1013.json"), "w"), indent=0)
V = {}
NEW = lambda v: v["published"] >= "2010-01-01"
# 1. no EPS guide used: the last full year's EPS on every date
f = copy.deepcopy(facts0)
f["eps_guides"] = []
V["no EPS guide used: the last full year's EPS"] = (f, engine0, B)
# 2. GAAP from continuing operations for 2009, 2010 and 2012 ($1.49, $1.61, $1.85) instead of the company's ongoing figures
GAAP = {"2009": 1.49, "2010": 1.61, "2012": 1.85}
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for y, e in GAAP.items():
        if y in v["eps_normalized"]:
            v["eps_normalized"][y] = e
for p in f["prints"]:
    a = p.get("fy_actual")
    if a and str(a["fy"]) in GAAP:
        a["eps_normalized"] = GAAP[str(a["fy"])]
V["GAAP for 2009, 2010 and 2012 ($1.49, $1.61, $1.85)"] = (f, engine0, B)
# 3. the 2010-2013 prints' EPS at GAAP (the release's diluted EPS) instead of the ongoing figures where reconciled
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["published"] >= "2010-01-01" and "ongoing" in p["eps_note"]:
        e0, e1 = (float(x.strip("$()")) for x in p["eps_note"].split("GAAP ")[1].split(" on net")[0].split(" from")[0].split(" vs "))
        p["raw"].update(eps_q=e0, eps_q_prior=e1)
        p.update(B.derived(p["raw"]))
V["the 2010-2013 prints' EPS at GAAP"] = (f, engine0, B)
# 4. 'upper half' and 'lower half' words read as the half-range they name (2010, 2011, 2013 upper; 2012 lower)
f = copy.deepcopy(facts0)
for y, lo_hi, pub in ((2010, [1.60, 1.65], "2010-10-28"), (2011, [1.70, 1.75], "2011-10-27"), (2012, [1.75, 1.80], "2012-01-12"),
                      (2013, [1.90, 1.95], "2013-10-24")):
    f["eps_guides"].append({"fy": y, "published": pub, "source": "XE26", "doc": "words read as a range", "eps_guide": lo_hi,
                            "quote": "SENSITIVITY"})
f["eps_guides"].sort(key=lambda g: (g["published"], g["fy"]))
V["the half-range words read as ranges"] = (f, engine0, B)
# 5. 2002 at its GAAP net EPS with NRG (a loss): the history and the window from 2003 (the 2008 call, still in the window to 2012)
f = copy.deepcopy(facts0)
def _l(v):
    for k in ("eps_normalized", "eps_gaap", "revenue_usd_b", "diluted_shares_m", "fiscal_year_ends"):
        for y in [y for y in list(v[k]) if y <= "2002"]:
            v[k].pop(y)
    v["pe_window_start"] = "2003-01-01"
for v in f["history_vintages"]:
    _l(v)
V["2002 at GAAP net EPS with NRG (a loss): history and window from 2003"] = (f, engine0, B)
# 6./7. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-1.0", "-44.0", "-2180.0", "-410.0", "-54.0")), ("XBULL", ("6.0", "19.0", "1000.0", "240.0", "75.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["rse_pct"])', '_f(LATEST["sales_pct"])', '_f(LATEST["opm_bp"])', '_f(LATEST["nm_bp"])',
                         '_f(LATEST["eps_pct"])'), vals):
        assert key in blk
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
# 8. a five-year P/E window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]\n',
                     '    window = [d for d in days if d > minus_years(as_of, 5) and d >= h["pe_window_start"]]\n')
V["a five-year P/E window"] = (facts0, engine0, mod)
# 9. the Q4 prints' full years unused before the 10-Ks (the vintages only)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["published"] >= "2010-01-01":
        p.pop("fy_actual", None)
mod9 = variant_module('        assert p["q"] != 4 or p["fy"] in reported(h), (as_of, p["quarter"], "a Q4 print ahead of its 10-K needs full-year actuals")\n',
                      '        pass\n')
V["the Q4 prints' full years unused (the 10-Ks only)"] = (f, engine0, mod9)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
