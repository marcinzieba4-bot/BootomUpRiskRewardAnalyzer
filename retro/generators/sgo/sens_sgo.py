#!/usr/bin/env python3
"""How far each SGO 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/sgo/sens_sgo.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_sgo as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("SGO.PA"), load_series("^GSPC")
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()


def variant_module(*pairs):
    """A copy of build_sgo with passages of its source replaced (the module on disk is untouched): variant_module(old, new, ...)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in zip(pairs[::2], pairs[1::2]):
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_sgo_variant")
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


base = classify_all(facts0, engine0, "main" + os.environ.get("PART", "0/1")[0])
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers)
json.dump(base, open(os.path.join(OUT, "main_sgo.json"), "w"), indent=0)
V = {}
def reported(f):
    """the company's EPS before the one-offs are left out: disposal results, write-downs and the glass fines stay in"""
    for v in f["history_vintages"]:
        v["eps_normalized"] = dict(v["eps_reported"])
    for p in f["prints"]:
        if "fy_actual" in p:
            v = next(v for v in f["history_vintages"] if v["fy_label"] == p["fy_actual"]["fy_label"])
            p["fy_actual"]["eps_normalized"] = v["eps_reported"][str(p["fy_actual"]["fy"])]
    return f


def start_with(f, y0):
    for v in f["history_vintages"]:
        for k in ("eps_normalized", "revenue_eur_b", "shares_m"):
            v[k] = {y: x for y, x in v[k].items() if int(y) >= y0}
        v["pe_window_start"] = f"{y0}-01-01"
    return f


V["the company's EPS as reported (fines, disposals, write-downs in)"] = (reported(copy.deepcopy(facts0)), engine0, B)
V["IFRS years only: history and window from 2004"] = (start_with(copy.deepcopy(facts0), 2004), engine0, B)
# the rights issue: Euronext's coefficient (0.9085, first implied by the document of 2009-03-26) on every per-share figure and price before it
c = facts0["record"]["rights_coefficient_2009"]["value"]
V["rights issue: Euronext's coefficient on EPS and earlier prices, from 2009-02-23"] = (facts0, engine0, variant_module(
    "    eps_now = eps_hist[last_fy] ", f"""    if as_of >= "2009-02-23":
        eps_hist = {{y: e * {c} for y, e in eps_hist.items()}}
        px = {{d: (tuple(v * {c} for v in hlc) if d < "2009-02-23" else hlc) for d, hlc in px.items()}}
    eps_now = eps_hist[last_fy] """, "check_price_basis(facts, px, as_of)", "pass"))
V["rights issue: FY08 recurring net income on 490.6M shares, from 2009-02-23"] = (facts0, engine0, variant_module(
    "    eps_now = eps_hist[last_fy] ", """    if as_of >= "2009-02-23":
        eps_hist = {**eps_hist, 2008: round(1914 / 490.6, 4)}
    eps_now = eps_hist[last_fy] """))
V["BASE on reported sales growth throughout"] = (facts0, engine0, variant_module('    g_now = latest["fwd_pct"]\n', '    g_now = latest["sales_pct"]\n'))
e = engine0.replace('"BASE":  FWD_MID + MARGIN_CONTRIB + BUYBACK,', '"BASE":  FWD_MID + MARGIN_CONTRIB,')
assert e != engine0
V["no net share change in BASE"] = (facts0, e, B)
e = engine0.replace('proxy = sum(score_signal(cv, bf, blf, xf, hib) * w', 'proxy = sum(score_signal(None if LATEST["quarter"][1] in "13" and "(half)" in nm else cv, bf, blf, xf, hib) * w')
e = e.replace('for (_, _, _, bf, blf, xf, cv, hib, _), w in zip(SIGNALS, WEIGHTS))\n    sca =', 'for (nm, _, _, bf, blf, xf, cv, hib, _), w in zip(SIGNALS, WEIGHTS))\n    sca =')
assert e.count("nm, _, _") == 1 and '"(half)" in nm' in e
V["half-year results not reported (BASE) on the sales-only prints"] = (facts0, e, B)
V["a three-year P/E window"] = (facts0, engine0, variant_module('if d > minus_years(as_of, 10)', 'if d > minus_years(as_of, 3)'))
V["FY07's 'at least +20%' as a point"] = (facts0, engine0, variant_module(
    "    eps_now = eps_hist[last_fy] ", '    eps_now = round(eps_hist[last_fy] * 1.2, 3) if ga and "au moins +20%" in ga["words"] else eps_hist[last_fy] '))
f = copy.deepcopy(facts0)
f["prints"] = [p for p in f["prints"] if p["quarter"] != "Q2 2008"]
f["guides"] = [g for g in f["guides"] if g["doc"] != "Q2 2008 document"]
V["no H1 2008 print (its text survives in a copy filed later)"] = (f, engine0, B)
for lab, vals in (("BEAR", ("-14.0", "-120.0", "-19.0", "-16.0", "-21.0")), ("XBULL", ("29.0", "80.0", "30.0", "33.0", "23.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('float(LATEST["sales_pct"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])',
                         'float(LATEST["op_pct"])', 'float(LATEST["rec_pct"])', 'float(LATEST["cf_pct"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
PART = [int(x) for x in os.environ.get("PART", "0/1").split("/")]      # PART=k/n runs every nth variant (independent parts)
for name, (f, e, m) in list(V.items())[PART[0]::PART[1]]:
    r = classify_all(f, e, f"v{PART[0]}", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
