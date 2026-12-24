#!/usr/bin/env python3
"""How far each RHM 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/rhm/sens_rhm.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_rhm as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series("RHM.DE"), B.load_series("^GSPC")
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()


def variant_module(*pairs):
    """A copy of build_rhm with passages of its source replaced (the module on disk is untouched): variant_module(old, new, ...)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in zip(pairs[::2], pairs[1::2]):
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_rhm_variant")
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
json.dump(base, open(os.path.join(OUT, "main_rhm.json"), "w"), indent=0)
V = {}
EPS_LINE = "    eps_now = eps_hist[last_fy]\n"


def early(f, only_2002, eps02=None):
    """2001 and 2002 put back into every vintage's history (Annual Report 2006 and 2002 figures)."""
    for v in f["history_vintages"]:
        v["eps_normalized"] = {"2001": 0.56, **({"2002": eps02} if eps02 else {}), **v["eps_normalized"]}
        v["revenue_eur_b"] = {"2001": 4.603, "2002": 4.571, **v["revenue_eur_b"]}
        v["shares_m"] = {"2001": 36.0, "2002": 36.0, **v["shares_m"]}
        v["excluded_years"] = {"2002": v["excluded_before_start"]["2002"]} if only_2002 else {}
        v["pe_window_start"] = "2001-01-01"
    return f


def with_eps(m):
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        v["eps_normalized"].update({y: x for y, x in m.items() if y in v["eps_normalized"]})
    return f


V["2002 leaves alone with its own days (2001 at 0.56 back in, window from 2001)"] = (early(copy.deepcopy(facts0), True), engine0, B)
V["2002 kept as reported at 6.81 (window from 2001)"] = (early(copy.deepcopy(facts0), False, 6.81), engine0, B)
V["2002 at the preference share's adjusted 1.83 before goodwill (window from 2001)"] = (early(copy.deepcopy(facts0), False, 1.83), engine0, B)
V["2003 and 2004 at the adjusted figures of the preference share less its 0.06 (2.15, 2.81)"] = (with_eps({"2003": 2.15, "2004": 2.81}), engine0, B)
f = copy.deepcopy(facts0)
for g_ in f["guides"]:
    for k in ("sales_b", "sales_growth", "sales_quote", "sales_word"):
        g_.pop(k, None)
V["the 2007 sales figure read as words"] = (f, engine0, B)
f = copy.deepcopy(facts0)
for g_ in f["guides"]:
    if g_["fy"] == 2009 and g_["published"] >= "2009-05-11":      # Defence 1.9; Automotive 0.5 below 2008's 2.055
        g_.update(sales_b=3.455, sales_growth=round((3.455 / 3.869 - 1) * 100, 1), sales_quote="sum of the two sectors' forecasts", sales_word="about")
V["the 2009 sector sales forecasts summed (3.455 billion, -10.7%) from 2009-05-11"] = (f, engine0, B)
V["current-year EPS scaled with the EBIT forecast (2009: about 100 before one-offs)"] = (facts0, engine0, variant_module(EPS_LINE, EPS_LINE + (
    "    _k = [r for d, y, r in (('2007-11-13', 2007, 255 / 215), ('2008-03-20', 2008, 285 / 270), ('2008-10-24', 2008, 255 / 270), "
    "('2009-05-11', 2009, 100 / 246)) if d <= as_of and y == cur_fy]\n    eps_now *= _k[-1] if _k else 1.0\n")))
V["current-year EPS scaled with the EBIT forecast in 2007-2008 only"] = (facts0, engine0, variant_module(EPS_LINE, EPS_LINE + (
    "    _k = [r for d, y, r in (('2007-11-13', 2007, 255 / 215), ('2008-03-20', 2008, 285 / 270), ('2008-10-24', 2008, 255 / 270)) "
    "if d <= as_of and y == cur_fy]\n    eps_now *= _k[-1] if _k else 1.0\n")))
e = engine0.replace('"BASE":  FWD_MID + MARGIN_CONTRIB + BUYBACK,', '"BASE":  FWD_MID + MARGIN_CONTRIB,')
assert e != engine0
V["no net buyback in BASE"] = (facts0, e, B)
V["a five-year P/E window"] = (facts0, engine0, variant_module('if d > minus_years(as_of, 10)', 'if d > minus_years(as_of, 5)'))
V["the price rows without volume kept"] = (facts0, engine0, "novol")
e = engine0.replace('-580.0, -280.0, 20.0, 200.0', '-770.0, -380.0, 20.0, 430.0')
assert e != engine0
V["the EBIT margin's rule T with the changes of 2002 and 2003"] = (facts0, e, B)
for lab, vals in (("BEAR", ("-23.0", "-51.0", "-40.0", "-580.0", "-55.0")), ("XBULL", ("26.0", "35.0", "9.0", "200.0", "10.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["df_pct"])', '_f(LATEST["au_pct"])', 'float(LATEST["sales_pct"])', 'float(LATEST["ebit_margin_bp"])', '_f(LATEST["bl_pct"])'), vals):
        assert blk.count(key) == 1, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
PART = [int(x) for x in os.environ.get("PART", "0/1").split("/")]      # PART=k/n runs every nth variant (independent parts)
for name, (f, e, m) in list(V.items())[PART[0]::PART[1]]:
    keep = raw
    if m == "novol":
        raw, m = B._load_series("RHM.DE"), B
        B.check_price_basis, chk = (lambda *a_: None), B.check_price_basis      # the 2004 low is a repeated row there
    r = classify_all(f, e, f"v{PART[0]}", m)
    if raw is not keep:
        raw, B.check_price_basis = keep, chk
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
