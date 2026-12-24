#!/usr/bin/env python3
"""How far each SAP 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    PART=0/4 python3 retro/generators/sap/sens_sap_2010.py <scratch-out>        (PART=k/n: every nth variant)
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
dates = weekly_dates("2010-01-01", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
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
FROM = "2010-01-01"


def guides(fn):
    f = C()
    for g_ in f["guides"]:
        if g_["published"] >= FROM:
            fn(g_)
    return f


def margin(g_, m, base):
    g_.update(margin=[m, m], margin_base=base, margin_base_note="derived", margin_item_pp=0.0, margin_quote="derived")


def implied(g_):
    """The operating profit outlook's midpoint over the year before's non-IFRS revenue grown at the outlook's (or the stated 10%) rate."""
    if g_["fy"] == 2012 and g_.get("growth") and "margin" not in g_:
        margin(g_, round(5.15 / (14.26 * (1 + sum(g_["growth"]) / 200)) * 100, 2), 33.0)
    if g_["fy"] == 2013:
        margin(g_, round(5.90 / (16.303 * (1 + sum(g_.get("growth", [10, 10])) / 200)) * 100, 2), 32.0)


def at_least(g_):
    if g_.pop("growth_ends", None):
        g_.update(growth=[10.0, 10.0], growth_quote="at least 10%")


def organic(g_):
    if g_.get("growth") == [9.0, 11.0]:
        g_["growth"] = [6.0, 8.0]
    if g_["fy"] == 2012 and g_.get("growth") in ([10.0, 12.0], [10.5, 12.5]):
        g_["growth"] = [8.0, 10.0]


PRELIM = {"SA23", "SA29", "SA36", "SA45"}
NON_IFRS_BP = {"Q4 FY11": 0.0, "Q1 FY12": -80.0, "Q2 FY12": -80.0, "Q3 FY12": -200.0, "Q4 FY12": -80.0, "Q1 FY13": 0.0, "Q2 FY13": -20.0, "Q3 FY13": 80.0}      # each release's own table
V["FY2010 and FY2011 without the TomorrowNow litigation (derived: 2.04 and 2.52)"] = (eps(C(), {"2010": 2.04, "2011": 2.52}), engine0, B)
V["the company's non-IFRS EPS for FY2009 to FY2012 (1.68, 2.27, 2.83, 3.03)"] = (eps(C(), {"2009": 1.68, "2010": 2.27, "2011": 2.83, "2012": 3.03}), engine0, B)
V["no seam: U.S. GAAP EPS kept for FY2006 to FY2009 (1.53, 1.60, 1.62, 1.53)"] = (eps(C(), {"2006": 1.53, "2007": 1.60, "2008": 1.62, "2009": 1.53}), engine0, B)
V["FY2002 left out with its days"] = (C(), engine0, without(2002))
V["FY2011 left out with its days"] = (C(), engine0, without(2011))
V["a five-year P/E window"] = (C(), engine0, variant_module("if d > minus_years(as_of, 10)", "if d > minus_years(as_of, 5)"))
V["a three-year P/E window"] = (C(), engine0, variant_module("if d > minus_years(as_of, 10)", "if d > minus_years(as_of, 3)"))
V["the margin step of 2012 and 2013 derived from the operating profit outlook"] = (guides(implied), engine0, B)
V["the 2010 margin step against 29.2%, the 2009 margin without its restructuring charges"] = (guides(lambda g_: g_.get("margin_base") == 27.4 and g_.update(margin_base=29.2)), engine0, B)
V["every margin outlook read as words"] = (guides(lambda g_: g_.pop("margin", None)), engine0, B)
V["'at least 10%' (July 2013 on) read as +10%"] = (guides(at_least), engine0, B)
V["the outlooks of 2010 and 2012 without Sybase, SuccessFactors and Ariba"] = (guides(organic), engine0, B)
V["the January preliminary figures read as words"] = (guides(lambda g_: g_["source"] in PRELIM and (g_.pop("margin", None), g_.pop("growth"))), engine0, B)
V["BASE on the quarter's total revenue growth as reported, not the outlook"] = (C(), engine0, variant_module(
    "    fy_rev_b = last_rev * (1 + sum(fwd) / 200)\n", '    fwd = [latest["sales_pct"]] * 2\n    fy_rev_b = last_rev * (1 + sum(fwd) / 200)\n'))
V["the margin signal of 2012 and 2013 on the non-IFRS margin"] = (C(), engine0, variant_module(
    "    latest = prints[-1]\n", f'    latest = prints[-1]\n    latest["op_margin_bp"] = {NON_IFRS_BP!r}.get(latest["quarter"], latest["op_margin_bp"])\n'))
f = C()
for x in f["prints"] + f["guides"] + [f["sources"]["SA48"]]:
    if x.get("source") == "SA48" or x is f["sources"]["SA48"]:
        x["published"] = "2013-04-22"
V["the Q1 2013 release not used on its own day (2013-04-19)"] = (f, engine0, B)
f = C()
for sid, day in (("SA34", "2011-10-14"), ("SA36", "2012-01-13")):
    f["sources"][sid]["published"] = day
    next(g_ for g_ in f["guides"] if g_["source"] == sid).update(published=day, hour=B.PUBLIC)
V["the two Friday releases without an hour used on their own day (2011-10-14, 2012-01-13)"] = (f, engine0, B)
f = C()
for x in f["dividends"]:
    x["annual"] = {2011: 1.10}.get(x["fy"], x["annual"])
for v in f["history_vintages"]:
    if v["fy_label"] == "FY11":
        v["dividend_annual"] = 1.10
V["the special dividend of 2012 counted in the rate"] = (f, engine0, B)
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
