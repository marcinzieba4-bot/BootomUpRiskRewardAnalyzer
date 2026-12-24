#!/usr/bin/env python3
"""How far each SAP 2014-2017 judgement call moves the classes: rebuild the 208 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    PART=0/4 python3 retro/generators/sap/sens_sap_2014.py <scratch-out>        (PART=k/n: every nth variant)
"""
import contextlib, copy, datetime as dt, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_sap as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series(B.SYMBOL), load_series("^GSPC")
dates = weekly_dates("2014-01-06", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 208
tax = T.load_taxonomy()
_chart = T.chart(B.SYMBOL)      # read once
T.chart = lambda *a, **k: _chart


def variant_module(*pairs):
    """A copy of build_sap with passages of its source replaced (the module on disk is untouched): variant_module(old, new, ...)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in zip(pairs[::2], pairs[1::2]):
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_sap_variant")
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
json.dump(base, open(os.path.join(OUT, "main_sap.json"), "w"), indent=0)
V = {}


def eps(f, new):
    """EPS of single years replaced in every vintage and Q4 print that holds them."""
    for v in f["history_vintages"]:
        v["eps_normalized"] = {y: new.get(y, x) for y, x in v["eps_normalized"].items()}
    for p in f["prints"]:
        if "fy_actual" in p:
            p["fy_actual"]["eps_normalized"] = new.get(str(p["fy"]), p["fy_actual"]["eps_normalized"])
    return f


def without(y):
    """The year leaves the EPS history and its days the P/E window."""
    return variant_module('    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}\n',
                          f'    eps_hist = {{int(k): v for k, v in h["eps_normalized"].items() if int(k) != {y}}}\n',
                          "and fy(d) >= first_eps", f"and fy(d) >= first_eps and fy(d) != {y}")


C = lambda: copy.deepcopy(facts0)
FROM = "2014-01-01"


def guides(fn):
    f = C()
    for g_ in f["guides"]:
        if g_["published"] >= FROM:
            fn(g_)
    return f


OP_BASE = {2014: 16.90, 2015: 17.58, 2016: 20.80, 2017: 22.07}      # the year before's non-IFRS total revenue, EUR billions
OP_MID = {"SA57": 5.7, "SA71": 6.6, "SA77": 6.925}                   # the operating profit outlook's midpoint, EUR billions, where it moved
OP_YEAR = {2014: 5.9, 2015: 5.75, 2016: 6.55, 2017: 6.9}
PRIOR = {2014: 32.6, 2015: 32.1, 2016: 30.5, 2017: 30.0}             # the year before's non-IFRS operating margin, each release's own table
PRELIM = {"SA51", "SA58", "SA65"}


def implied(g_):
    """The operating profit outlook's midpoint over the year before's non-IFRS revenue grown at the outlook's rate."""
    if g_["source"] not in PRELIM or g_["fy"] == 2016:
        m = round(OP_MID.get(g_["source"], OP_YEAR[g_["fy"]]) / (OP_BASE[g_["fy"]] * (1 + sum(g_["growth"]) / 200)) * 100, 2)
        g_.update(margin=[m, m], margin_base=PRIOR[g_["fy"]], margin_base_note="derived", margin_item_pp=0.0, margin_quote="derived")


TOTAL = {"SA72": (23.2, 23.6), "SA75": (23.2, 23.6), "SA76": (23.3, 23.7), "SA77": (23.4, 23.8)}


def total(g_):
    if g_["source"] in TOTAL:
        g_["growth"] = [round((x / 22.07 - 1) * 100, 2) for x in TOTAL[g_["source"]]]


# each release's own table: the non-IFRS margin's change (bp); software, support, total and services revenue at constant currencies, non-IFRS (%)
NON_IFRS_BP = {'Q4 FY13': 210.0, 'Q1 FY14': 0.0, 'Q2 FY14': 80.0, 'Q3 FY14': -20.0, 'Q4 FY14': -210.0, 'Q1 FY15': -130.0, 'Q2 FY15': -180.0, 'Q3 FY15': 60.0,
    'Q4 FY15': -300.0, 'Q1 FY16': -10.0, 'Q2 FY16': 90.0, 'Q3 FY16': -190.0, 'Q4 FY16': -70.0, 'Q1 FY17': -70.0, 'Q2 FY17': -170.0, 'Q3 FY17': -120.0}
CC = {'Q4 FY13': {'software': 4.0, 'support': 10.0, 'sales': 7.0, 'services': -4.0}, 'Q1 FY14': {'software': 1.0, 'support': 9.0, 'sales': 6.0, 'services': -4.0},
    'Q2 FY14': {'software': 1.0, 'support': 9.0, 'sales': 5.0, 'services': -6.0}, 'Q3 FY14': {'software': -3.0, 'support': 9.0, 'sales': 5.0, 'services': -6.0},
    'Q4 FY14': {'software': -5.0, 'support': 8.0, 'sales': 4.0, 'services': -2.0}, 'Q1 FY15': {'software': 1.0, 'support': 7.0, 'sales': 10.0, 'services': 0.0},
    'Q2 FY15': {'software': -7.0, 'support': 7.0, 'sales': 8.0, 'services': 3.0}, 'Q3 FY15': {'software': 4.0, 'support': 6.0, 'sales': 10.0, 'services': 2.0},
    'Q4 FY15': {'software': 11.0, 'support': 6.0, 'sales': 11.0, 'services': 2.0}, 'Q1 FY16': {'software': -10.0, 'support': 5.0, 'sales': 6.0, 'services': 6.0},
    'Q2 FY16': {'software': 10.0, 'support': 6.0, 'sales': 9.0, 'services': 0.0}, 'Q3 FY16': {'software': 2.0, 'support': 6.0, 'sales': 8.0, 'services': 7.0},
    'Q4 FY16': {'software': 0.0, 'support': 5.0, 'sales': 5.0, 'services': -1.0}, 'Q1 FY17': {'software': 10.0, 'support': 3.0, 'sales': 8.0, 'services': 6.0},
    'Q2 FY17': {'software': 4.0, 'support': 4.0, 'sales': 9.0, 'services': 15.0}, 'Q3 FY17': {'software': 3.0, 'support': 4.0, 'sales': 8.0, 'services': 5.0}}
LATEST = "    latest = prints[-1]\n"
V["non-IFRS EPS for FY2009 to FY2016 (1.68, 2.27, 2.83, 3.03, 3.35, 3.50, 3.77, 3.89)"] = (eps(C(), {
    "2009": 1.68, "2010": 2.27, "2011": 2.83, "2012": 3.03, "2013": 3.35, "2014": 3.50, "2015": 3.77, "2016": 3.89}), engine0, B)
V["FY2010, FY2011 and FY2014 without the litigation (derived: 2.04, 2.52, 2.93)"] = (eps(C(), {"2010": 2.04, "2011": 2.52, "2014": 2.93}), engine0, B)
V["FY2015 without its restructuring charges (derived at the year's tax rate: 2.96)"] = (eps(C(), {"2015": 2.96}), engine0, B)
V["FY2011 left out with its days"] = (C(), engine0, without(2011))
V["a five-year P/E window"] = (C(), engine0, variant_module("if d > minus_years(as_of, 10)", "if d > minus_years(as_of, 5)"))
V["a three-year P/E window"] = (C(), engine0, variant_module("if d > minus_years(as_of, 10)", "if d > minus_years(as_of, 3)"))
V["the margin step derived from the operating profit outlook"] = (guides(implied), engine0, B)
V["the 2017 outlook for total revenue instead of cloud and software revenue"] = (guides(total), engine0, B)
V["the January preliminary figures read as words"] = (guides(lambda g_: g_["source"] in PRELIM and g_["fy"] != 2016 and (g_.pop("margin", None), g_.pop("growth"))), engine0, B)
V["BASE on the quarter's total revenue growth as reported, not the outlook"] = (C(), engine0, variant_module(
    "    fy_rev_b = last_rev * (1 + sum(fwd) / 200)\n", '    fwd = [latest["sales_pct"]] * 2\n    fy_rev_b = last_rev * (1 + sum(fwd) / 200)\n'))
V["the margin signal on the non-IFRS margin"] = (C(), engine0, variant_module(
    LATEST, LATEST + f'    latest["op_margin_bp"] = {NON_IFRS_BP!r}.get(latest["quarter"], latest["op_margin_bp"])\n'))
V["the four revenue signals at constant currencies"] = (C(), engine0, variant_module(
    LATEST, LATEST + f'    latest.update({{k + "_pct": v for k, v in {CC!r}.get(latest["quarter"], {{}}).items()}})\n'))
f = C()
for old, new in (("SA54", "2014-04-22"), ("SA66", "2016-01-25"), ("SA71", "2016-10-24")):
    for x in [x for x in f["prints"] + f["guides"] if x["source"] == old] + [f["sources"][old]]:
        x["published"] = new
V["the three releases on a weekly date not used that day (2014-04-17, 2016-01-22, 2016-10-21)"] = (f, engine0, B)
f = C()
for sid, day in (("SA51", "2014-01-10"), ("SA68", "2016-04-08")):
    f["sources"][sid]["published"] = day
    next(g_ for g_ in f["guides"] if g_["source"] == sid).update(published=day, hour=B.PUBLIC)
V["the two Friday releases without an hour used on their own day (2014-01-10, 2016-04-08)"] = (f, engine0, B)
e = engine0.replace('"BASE":  FWD_MID + MARGIN_CONTRIB + BUYBACK,', '"BASE":  FWD_MID + MARGIN_CONTRIB,')
assert e != engine0
V["no net buyback in BASE"] = (C(), e, B)
for lab, vals in (("BEAR", ("-30.0", "-1.0", "-22.0", "-35.0", "-1200.0")), ("XBULL", ("27.0", "44.0", "23.0", "27.0", "510.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('float(LATEST["software_pct"])', 'float(LATEST["support_pct"])', 'float(LATEST["sales_pct"])', 'float(LATEST["services_pct"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (C(), e[:i0] + blk + e[i1:], B)
PART = [int(x) for x in os.environ.get("PART", "0/1").split("/")]      # PART=k/n runs every nth variant (independent parts)
for name, (f, e, m) in list(V.items())[PART[0]::PART[1]]:
    r = classify_all(f, e, f"v{PART[0]}", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
