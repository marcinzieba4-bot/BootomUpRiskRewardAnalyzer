#!/usr/bin/env python3
"""How far each SAP 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    PART=0/4 python3 retro/generators/sap/sens_sap_2018.py <scratch-out>        (PART=k/n: every nth variant)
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
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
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
FROM = "2018-01-01"


def guides(fn):
    f = C()
    for g_ in f["guides"]:
        if g_["published"] >= FROM:
            fn(g_)
    return f


OP_BASE = {2018: 23.46, 2019: 24.74, 2020: 27.63, 2021: 27.34}      # the year before's non-IFRS total revenue, EUR billions
PRIOR = {2018: 28.9, 2019: 29.0, 2020: 29.7, 2021: 30.3}             # the year before's non-IFRS operating margin, each release's own table
OP_MID = {"SA78": 7.4, "SA81": 7.425, "SA82": 7.45, "SA83": 7.475, "SA84": 7.85, "SA87": 7.95, "SA88": 7.95, "SA89": 7.95, "SA90": 7.95, "SA91": 9.1, "SA94": 8.4, "SA95": 8.4,
          "SA96": 8.4, "SA97": 8.4, "SA98": 8.3, "SA99": 8.0, "SA100": 8.0, "SA103": 8.0, "SA104": 8.0, "SA105": 8.1, "SA106": 8.2, "SA107": 8.2}      # the operating profit outlook's midpoint
prelim = lambda g_: g_["source"] == "SA99" and g_["fy"] == 2020


def implied(g_):
    """The operating profit outlook's midpoint over the year before's non-IFRS revenue grown at the outlook's rate."""
    if not prelim(g_):
        m = round(OP_MID[g_["source"]] / (OP_BASE[g_["fy"]] * (1 + sum(g_["growth"]) / 200)) * 100, 2)
        g_.update(margin=[m, m], margin_base=PRIOR[g_["fy"]], margin_base_note="derived", margin_item_pp=0.0, margin_quote="derived")


TOTAL = {"SA78": (5, 7), "SA81": (5.5, 7.5), "SA82": (6, 7.5), "SA83": (7.5, 8.5), "SA91": (6, 8), "SA94": (1, 3), "SA95": (1, 3), "SA96": (1, 3), "SA97": (1, 3),
         "SA98": (-1.6, 0.6)}      # 2018 and 2020; the outlooks for 2019 and 2021 give no figure


def total(g_):
    if g_["source"] in TOTAL:
        g_["growth"] = [float(x) for x in TOTAL[g_["source"]]]


def level_as_words(g_):
    if g_["source"] == "SA98":
        g_.pop("growth"), g_.pop("growth_quote")
        g_["growth_ends"] = True


# each release's own table: the non-IFRS margin's change (bp); software, support, total and services revenue at constant currencies, non-IFRS (%)
NON_IFRS_BP = {'Q3 FY17': -120.0, 'Q4 FY17': -60.0, 'Q1 FY18': 80.0, 'Q2 FY18': 10.0, 'Q3 FY18': -40.0, 'Q4 FY18': -50.0, 'Q1 FY19': 50.0, 'Q2 FY19': 0.0, 'Q3 FY19': 170.0, 'Q4 FY19': 110.0,
    'Q1 FY20': -130.0, 'Q2 FY20': 180.0, 'Q3 FY20': 100.0, 'Q4 FY20': 140.0, 'Q1 FY21': 470.0, 'Q2 FY21': -30.0, 'Q3 FY21': -90.0}
_K = ("software", "support", "sales", "services")
CC = {q: dict(zip(_K, map(float, v))) for q, v in {'Q3 FY17': (3, 4, 8, 5), 'Q4 FY17': (-1, 5, 6, 8), 'Q1 FY18': (-2, 5, 9, 5), 'Q2 FY18': (-5, 7, 10, 10), 'Q3 FY18': (-8, 6, 10, 12),
    'Q4 FY18': (8, 3, 13, 21), 'Q1 FY19': (1, 4, 12, 11), 'Q2 FY19': (-6, 2, 8, 5), 'Q3 FY19': (-4, 3, 10, 11), 'Q4 FY19': (-6, 2, 6, 6), 'Q1 FY20': (-31, 2, 5, 6), 'Q2 FY20': (-18, 2, 1, -9),
    'Q3 FY20': (-19, 1, 0, -11), 'Q4 FY20': (-11, 0, -2, -16), 'Q1 FY21': (11, 0, 2, -14), 'Q2 FY21': (-13, 1, 3, -7), 'Q3 FY21': (-8, 1, 5, -6)}.items()}
LATEST = "    latest = prints[-1]\n"
V["non-IFRS EPS for FY2009 to FY2020 (1.68, 2.27, 2.83, 3.03, 3.35, 3.50, 3.77, 3.89, 4.44, 4.35, 5.11, 5.41)"] = (eps(C(), {
    "2009": 1.68, "2010": 2.27, "2011": 2.83, "2012": 3.03, "2013": 3.35, "2014": 3.50, "2015": 3.77, "2016": 3.89, "2017": 4.44, "2018": 4.35, "2019": 5.11, "2020": 5.41}), engine0, B)
V["FY2019 without its restructuring charges (derived at the year's tax rate: 3.47)"] = (eps(C(), {"2019": 3.47}), engine0, B)
V["FY2020 without the gains on equity investments (derived at the year's tax rate: 3.51)"] = (eps(C(), {"2020": 3.51}), engine0, B)
V["FY2010, FY2011 and FY2014 without the litigation (derived: 2.04, 2.52, 2.93)"] = (eps(C(), {"2010": 2.04, "2011": 2.52, "2014": 2.93}), engine0, B)
V["FY2011 left out with its days"] = (C(), engine0, without(2011))
V["a five-year P/E window"] = (C(), engine0, variant_module("if d > minus_years(as_of, 10)", "if d > minus_years(as_of, 5)"))
V["a three-year P/E window"] = (C(), engine0, variant_module("if d > minus_years(as_of, 10)", "if d > minus_years(as_of, 3)"))
V["the margin step derived from the operating profit outlook"] = (guides(implied), engine0, B)
V["the outlook for total revenue instead, where it has a range (2018, 2020)"] = (guides(total), engine0, B)
V["the level of October 2020 read as no range (BASE on the quarter's +2%)"] = (guides(level_as_words), engine0, B)
V["the preliminary figures of January 2021 read as words"] = (guides(lambda g_: prelim(g_) and (g_.pop("margin", None), g_.pop("growth"))), engine0, B)
V["BASE on the quarter's total revenue growth as reported, not the outlook"] = (C(), engine0, variant_module(
    "    fy_rev_b = last_rev * (1 + sum(fwd) / 200)\n", '    fwd = [latest["sales_pct"]] * 2\n    fy_rev_b = last_rev * (1 + sum(fwd) / 200)\n'))
V["the margin signal on the non-IFRS margin"] = (C(), engine0, variant_module(
    LATEST, LATEST + f'    latest["op_margin_bp"] = {NON_IFRS_BP!r}[latest["quarter"]]\n'))
V["the four revenue signals at constant currencies"] = (C(), engine0, variant_module(
    LATEST, LATEST + f'    latest.update({{k + "_pct": v for k, v in {CC!r}[latest["quarter"]].items()}})\n'))
f = C()
for x in [x for x in f["prints"] + f["guides"] if x["source"] == "SA100"] + [f["sources"]["SA100"]]:
    x["published"] = "2021-02-01"
V["the release on a weekly date not used that day (2021-01-29)"] = (f, engine0, B)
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
