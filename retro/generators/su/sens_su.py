#!/usr/bin/env python3
"""How far each SU 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/su/sens_su.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_su as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
for _k in ("history_vintages", "prints", "guides", "dividends", "notes"):      # this range's facts only: the sheet now runs on to later years
    facts0[_k] = [x for x in facts0[_k] if x["published"] <= "2009-12-31"]
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("SU.PA"), load_series("^GSPC")
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()


def variant_module(*pairs):
    """A copy of build_su with passages of its source replaced (the module on disk is untouched): variant_module(old, new, ...)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in zip(pairs[::2], pairs[1::2]):
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_su_variant")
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
json.dump(base, open(os.path.join(OUT, "main_su.json"), "w"), indent=0)
V = {}


def years(f, fn):
    """change every vintage's and every results print's EPS history with fn(year, value)"""
    for v in f["history_vintages"]:
        v["eps_normalized"] = {y: fn(y, x) for y, x in v["eps_normalized"].items()}
    for p in f["prints"]:
        if "fy_actual" in p:
            p["fy_actual"]["eps_normalized"] = fn(str(p["fy_actual"]["fy"]), p["fy_actual"]["eps_normalized"])
    return f


def start_with(f, y0):
    for v in f["history_vintages"]:
        for k in ("eps_normalized", "revenue_eur_b", "shares_m"):
            v[k] = {y: x for y, x in v[k].items() if int(y) >= y0}
        v["pe_window_start"] = f"{y0}-01-01"
    return f


BASIC = {"1997": 2.30, "1998": 2.71, "1999": 3.23, "2000": 4.18, "2001": 2.25, "2002": 1.85, "2003": 1.94, "2004": 3.73, "2005": 4.56, "2006": 5.95, "2007": 6.78, "2008": 7.02}
V["basic instead of diluted EPS"] = (years(copy.deepcopy(facts0), lambda y, x: BASIC[y]), engine0, B)
V["IFRS years only: history and window from 2004"] = (start_with(copy.deepcopy(facts0), 2004), engine0, B)
# French GAAP years before goodwill amortization, per diluted share, from the reports' own per-share tables (1997: EUR 89.3M on basic shares)
GW = {"1997": 0.61, "1998": 0.56, "1999": 0.81, "2000": 0.95, "2001": 0.91, "2002": 0.84, "2003": 0.85}
V["French GAAP years before goodwill amortization (as IFRS counts them)"] = (years(copy.deepcopy(facts0), lambda y, x: round(x + GW.get(y, 0), 2)), engine0, B)
V["2004 in French GAAP (2.55), IFRS from 2005"] = (years(copy.deepcopy(facts0), lambda y, x: 2.55 if y == "2004" else x), engine0, B)
e = engine0.replace("for y in _FY[1:] if y - 2 in EPS_NORM]", "for y in _FY[1:] if y - 2 in EPS_NORM and not (y - 2 < 2004 <= y)]")
assert e != engine0
V["the 2003-2004 accounting seam left out of XBULL"] = (facts0, e, B)
def without(f, y0):
    for v in f["history_vintages"]:
        for k in ("eps_normalized", "revenue_eur_b", "shares_m"):
            v[k].pop(y0, None)
    return f
V["2001 left out of the history (its days out of the window)"] = (without(copy.deepcopy(facts0), "2001"), engine0, variant_module(
    'window = [d for d in days if ', 'window = [d for d in days if d[:4] != "2001" and '))
e = engine0.replace("MARGIN_CONTRIB    = (FY_MARGIN_BASE - PREV_FY_MARGIN) / FY_MARGIN_BASE if MARGIN_GUIDED else 0.0", "MARGIN_CONTRIB    = 0.0")
assert e != engine0
V["no guided margin step in BASE (the signal keeps it)"] = (facts0, e, B)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    g.pop("margin_pct", None)
V["the EBITA margin objectives as words (no step, the signal on the results)"] = (f, engine0, B)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if "margin_base" in g and g["fy"] == 2009:
        g["margin_base"] = 15.04
V["the 2009 margin objective against FY08's margin after restructuring costs"] = (f, engine0, B)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    g.pop("org_pct", None)
V["BASE on the latest quarter's organic growth, sales objectives ignored"] = (f, engine0, B)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g["fy"] == 2009 and g.get("org_pct") == [-15.0, -5.0]:
        g.pop("org_pct")
V["the 2009 scenarios (-5% to -15%) as words"] = (f, engine0, B)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    for b, k in (("org_bound", "org_pct"), ("margin_bound", "margin_pct")):
        if b in g and g["fy"] == 2008:
            g[k] = [g[b], g[b]]
    if g["fy"] == 2008 and "margin_pct" in g:
        g.setdefault("margin_base", 14.8), g.setdefault("margin_base_note", "x"), g.setdefault("margin_base_source", "SU15")
V["the 2008 minimums (8%, 15%) as figures"] = (f, engine0, B)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g["fy"] == 2009 and g["published"] >= "2009-07-31":
        g["org_pct"] = [-17.9, -17.9]
V["the words of July 2009 (second half in line with the first) as -17.9%"] = (f, engine0, B)
e = engine0.replace('"BASE":  FWD_MID + MARGIN_CONTRIB + BUYBACK,', '"BASE":  FWD_MID + MARGIN_CONTRIB,')
assert e != engine0
V["no net share change in BASE"] = (facts0, e, B)
V["a three-year P/E window"] = (facts0, engine0, variant_module('if d > minus_years(as_of, 10)', 'if d > minus_years(as_of, 3)'))
V["a five-year P/E window"] = (facts0, engine0, variant_module('if d > minus_years(as_of, 10)', 'if d > minus_years(as_of, 5)'))
f = copy.deepcopy(facts0)
f["price_basis"]["rights_issue_2007"]["factor"] = 1.0
V["prices before March 2007 as Yahoo holds them (1.2% lower)"] = (f, engine0, variant_module('    check_price_basis(facts, px, as_of)\n    facts', '    facts'))
# the Q1 2008 sales release came out on 2008-04-21; the gazette's figures as if known that day (its organic growth stays unknown)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["quarter"] == "Q1 2008":
        p["published"] = "2008-04-21"
V["the Q1 2008 sales as if known from their release day, 2008-04-21"] = (f, engine0, variant_module('        assert s["published"] <= as_of, (as_of, s["id"])', '        pass'))
f = copy.deepcopy(facts0)
f["prints"] = [p for p in f["prints"] if p["quarter"] != "Q1 2008"]
V["no Q1 2008 print at all"] = (f, engine0, B)
i0, i1 = engine0.index('    ("EPS growth (basic)"'), engine0.index('    ("Operating cash flow growth"')
V["EPS growth unscored (BASE)"] = (facts0, engine0[:i0] + engine0[i0:i1].replace('float(LATEST["eps_pct"])', "None") + engine0[i1:], B)
for lab, vals in (("BEAR", ("-25.0", "-480.0", "-18.0", "-112.0", "-17.0")), ("XBULL", ("18.0", "140.0", "11.0", "32.0", "34.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('float(LATEST["sales_pct"])', 'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["ebita_margin_bp"])',
                         '_f(LATEST["org_pct"])', 'float(LATEST["eps_pct"])', 'float(LATEST["cf_pct"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
PART = [int(x) for x in os.environ.get("PART", "0/1").split("/")]      # PART=k/n runs every nth variant (independent parts)
for name, (f, e, m) in list(V.items())[PART[0]::PART[1]]:
    r = classify_all(f, e, f"v{PART[0]}", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
