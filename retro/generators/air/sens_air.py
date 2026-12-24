#!/usr/bin/env python3
"""How far each AIR 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/air/sens_air.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_air as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("AIR.PA"), load_series("^GSPC")
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
for _k in ("history_vintages", "prints", "guides", "dividends", "notes"):      # this range only: later facts change none of its dates
    facts0[_k] = [x for x in facts0[_k] if x["published"] <= "2009-12-31"]
assert len(dates) == 105
tax = T.load_taxonomy()


def variant_module(*pairs):
    """A copy of build_air with passages of its source replaced (the module on disk is untouched): variant_module(old, new, ...)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in zip(pairs[::2], pairs[1::2]):
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_air_variant")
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
json.dump(base, open(os.path.join(OUT, "main_air.json"), "w"), indent=0)
V = {}


def alter(fn):
    f = copy.deepcopy(facts0)
    fn(f)
    return f


def reported(f):
    """EPS as reported: 2002 (a loss), 2006 and 2007 stay out"""
    for v in f["history_vintages"]:
        r = {y: x for y, x in v["eps_reported"].items() if x > 0 and y != "2006"}
        v["eps_normalized"], v["eps_excluded"] = r, {**v["eps_excluded"], "2002": "a loss as reported"}


def keep_2006(f):
    for v in f["history_vintages"]:
        v["eps_normalized"] = dict(sorted({**v["eps_normalized"], "2006": 0.12}.items()))
        v["eps_excluded"].pop("2006")


def first_print_2001(f):
    for v in f["history_vintages"]:
        v["eps_normalized"]["2001"] = 1.16


def from_2001(f):
    for v in f["history_vintages"]:
        v["revenue_eur_b"].pop("2000", None)
        v["eps_excluded"].pop("2000", None)


V["EPS as reported (2002 out as a loss)"] = (alter(reported), engine0, B)
V["2006 kept at its €0.12"] = (alter(keep_2006), engine0, B)
V["2001 at the €1.16 first printed"] = (alter(first_print_2001), engine0, B)
V["history without the pro forma year 2000"] = (alter(from_2001), engine0, B)
now = '    q2, g_now = latest["quarter"][:2], latest["sales_pct"]\n'
V["2009's 'in line with 2008' read as 0% growth"] = (facts0, engine0, variant_module(now, now + "    g_now = 0.0 if ga and ga['fy'] == 2009 else g_now\n"))
V["the outlooks as points: 2007 at 0%, 2008 at €40 billion, 2009 at 0%"] = (facts0, engine0, variant_module(
    now, now + "    g_now = {2007: 0.0, 2008: round((40 / last_rev - 1) * 100, 1), 2009: 0.0}[ga['fy']] if ga else g_now\n"))
e = engine0.replace('"BASE":  FWD_MID + MARGIN_CONTRIB + BUYBACK,', '"BASE":  FWD_MID + MARGIN_CONTRIB,')
assert e != engine0
V["no net share change in BASE"] = (facts0, e, B)
V["a three-year P/E window"] = (facts0, engine0, variant_module('if d > minus_years(as_of, 10)', 'if d > minus_years(as_of, 3)'))


def signals(vals=None, thr=None):
    """the engine with the data signals at given values, or with other EBIT* and cash thresholds"""
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index('(THEME_SIGNAL_NAME, "/4"')
    blk = e[i0:i1]
    keys = ('float(LATEST["sales_pct"])', 'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["ebit_margin_bp"])',
            'float(LATEST["book_pct"])', 'float(LATEST["deliv_pct"])', 'float(LATEST["fcf_margin_bp"])')
    for k, v in zip(keys, vals or ()):
        assert k in blk, k
        blk = blk.replace(k, v)
    for old, new in (thr or {}).items():
        assert old in blk, old
        blk = blk.replace(old, new)
    return e[:i0] + blk + e[i1:]


V["every data signal at its BEAR value"] = (facts0, signals(("-12.0", "-1470.0", "-21.0", "-18.0", "-840.0")), B)
V["every data signal at its XBULL value"] = (facts0, signals(("27.0", "260.0", "39.0", "18.0", "520.0")), B)
# rule T to 2005: EBIT* margin -27.9, -73.1, 35.2, 257.4, 68.1; cash margin (from 2003) 517.9, -143.8, 87.2
V["margin and cash thresholds without 2006"] = (facts0, signals(thr={"-1470.0, -730.0, 0.0, 260.0": "-180.0, -70.0, 40.0, 260.0", "-840.0, -430.0, -30.0, 520.0": "-370.0, -140.0, 90.0, 520.0"}), B)
PART = [int(x) for x in os.environ.get("PART", "0/1").split("/")]      # PART=k/n runs every nth variant (independent parts)
for name, (f, e, m) in list(V.items())[PART[0]::PART[1]]:
    r = classify_all(f, e, f"v{PART[0]}", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
