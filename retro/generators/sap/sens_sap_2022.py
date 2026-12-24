#!/usr/bin/env python3
"""How far each SAP 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    PART=0/4 python3 retro/generators/sap/sens_sap_2022.py <scratch-out>        (PART=k/n: every nth variant)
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
dates = weekly_dates("2022-01-03", "2026-12-18", sorted(raw), facts0["prints"])
assert len(dates) == 259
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
FROM = "2022-01-01"


def guides(fn):
    f = C()
    for g_ in f["guides"]:
        if g_["published"] >= FROM:
            fn(g_)
    return f


OP_BASE = {"SA115": 30.87, 2022: 27.84, 2023: 29.52, 2024: 31.21, 2025: 34.18, 2026: 36.80}      # the year before's total revenue, EUR billions (January 2023: with Qualtrics)
PRIOR = {"SA115": 26.0, 2022: 29.6, 2023: 27.1, 2024: 20.9, 2025: 23.9, 2026: 28.3}                # the year before's non-IFRS operating margin on the outlook's own definition
OP_MID = {"SA108": 8.025, "SA109": 8.025, "SA112": 8.025, "SA113": 7.75, "SA114": 7.75, "SA115": 8.95, "SA118": 8.75, "SA119": 8.8, "SA120": 8.8, "SA121": 7.75, "SA124": 7.75, "SA125": 7.75,
          "SA126": 7.9, "SA127": 10.45, "SA129": 10.45, "SA130": 10.45, "SA131": 10.45, "SA132": 12.1, "SA134": 12.1, "SA135": 12.0, "SA136": 12.0}      # the operating profit outlook's midpoint
prelim = lambda g_: g_["source"] == "SA108" and g_["fy"] == 2021


def implied(g_):
    """The operating profit outlook's midpoint over the year before's revenue grown at the outlook's rate."""
    if not prelim(g_):
        of = lambda t: t.get(g_["source"], t[g_["fy"]])
        m = round(OP_MID[g_["source"]] / (of(OP_BASE) * (1 + sum(g_["growth"]) / 200)) * 100, 2)
        g_.update(margin=[m, m], margin_base=of(PRIOR), margin_base_note="derived", margin_item_pp=0.0, margin_quote="derived")


def by_date(fn):
    """fn(published, year, EPS) for every year of every vintage and Q4 print."""
    f = C()
    for v in f["history_vintages"]:
        v["eps_normalized"] = {y: fn(v["published"], y, x) for y, x in v["eps_normalized"].items()}
    for p in f["prints"]:
        if "fy_actual" in p:
            p["fy_actual"]["eps_normalized"] = fn(p["published"], str(p["fy"]), p["fy_actual"]["eps_normalized"])
    return f


OLD = {"2009": 1.68, "2010": 2.27, "2011": 2.83, "2012": 3.03, "2013": 3.35, "2014": 3.50, "2015": 3.77, "2016": 3.89, "2017": 4.44, "2018": 4.35, "2019": 5.11, "2020": 5.41, "2021": 6.73}


def non_ifrs(pub, y, x):
    """SAP's own non-IFRS EPS (basic) as each report prints it; from FY2024 on its new definition, which takes in share-based pay (2023: 3.72)."""
    if y == "2022":
        return 4.08 if pub < "2023-04-21" else 4.03
    if y == "2023":
        return 5.01 if pub < "2024-02-29" else 5.04 if pub < "2025-01-01" else 3.72
    return {**OLD, "2024": 4.53, "2025": 6.14 if pub >= "2026-02-26" else 6.15}.get(y, x)


recast = next(i for i, v in enumerate(facts0["history_vintages"]) if v["published"] == "2023-04-21")
# each release's own table: the non-IFRS margin's change (bp); software, support, total and services revenue at constant currencies, non-IFRS (%)
NON_IFRS_BP = {'Q3 FY21': -90.0, 'Q4 FY21': -580.0, 'Q1 FY22': -370.0, 'Q2 FY22': -650.0, 'Q3 FY22': -400.0, 'Q4 FY22': -30.0, 'Q1 FY23': 40.0, 'Q2 FY23': 400.0, 'Q3 FY23': 170.0, 'Q4 FY23': -210.0,
    'Q1 FY24': 130.0, 'Q2 FY24': 410.0, 'Q3 FY24': 370.0, 'Q4 FY24': 270.0, 'Q1 FY25': 820.0, 'Q2 FY25': 500.0, 'Q3 FY25': 180.0, 'Q4 FY25': 320.0, 'Q1 FY26': 280.0, 'Q2 FY26': -70.0, 'Q3 FY26': 120.0}
_K = ("software", "support", "sales", "services")
CC = {q: dict(zip(_K, map(float, v))) for q, v in {'Q3 FY21': (-8, 1, 5, -6), 'Q4 FY21': (-17, 1, 3, 0), 'Q1 FY22': (-36, 1, 7, 7), 'Q2 FY22': (-38, 0, 5, 7), 'Q3 FY22': (-42, -2, 5, 11),
    'Q4 FY22': (-39, -1, 1, 10), 'Q1 FY23': (-13, -1, 9, 11), 'Q2 FY23': (-24, -1, 8, 7), 'Q3 FY23': (-14, -1, 9, 4), 'Q4 FY23': (-6, -1, 9, 4), 'Q1 FY24': (-25, -1, 9, 1), 'Q2 FY24': (-27, -3, 10, 6),
    'Q3 FY24': (-14, -2, 10, -2), 'Q4 FY24': (-19, 1, 10, 2), 'Q1 FY25': (-10, -3, 11, -2), 'Q2 FY25': (-13, -3, 12, -2), 'Q3 FY25': (-42, -5, 11, 6), 'Q4 FY25': (-31, -7, 9, 0),
    'Q1 FY26': (-33, -6, 12, -1), 'Q2 FY26': (-32, -7, 11, -2), 'Q3 FY26': (-9, -6, 12, -5)}.items()}
LATEST = "    latest = prints[-1]\n"
V["non-IFRS EPS for every year (FY2021 6.73, FY2022 4.08 and 4.03, FY2023 5.01, 5.04 and 3.72, FY2024 4.53, FY2025 6.15 and 6.14)"] = (by_date(non_ifrs), engine0, B)
V["FY2021 without the net gains on equity securities (derived at the year's tax rate: 2.85, 3.84 without Qualtrics)"] = (
    by_date(lambda p, y, x: x if y != "2021" else 2.85 if x < 5 else 3.84), engine0, B)
V["FY2022 without the net equity losses and restructuring (derived: 2.57, 3.57 without Qualtrics)"] = (by_date(lambda p, y, x: x if y != "2022" else 2.57 if x < 2 else 3.57), engine0, B)
V["FY2024 without its restructuring charges (derived at the year's tax rate: 4.41)"] = (eps(C(), {"2024": 4.41}), engine0, B)
V["FY2025 without the net equity gains and the Teradata provision (derived: 5.87)"] = (eps(C(), {"2025": 5.87}), engine0, B)
V["FY2021, FY2022, FY2024 and FY2025 all without those items"] = (by_date(lambda p, y, x: {"2021": 2.85 if x < 5 else 3.84, "2022": 2.57 if x < 2 else 3.57, "2024": 4.41, "2025": 5.87}.get(y, x)), engine0, B)
for y in (2021, 2022, 2024):
    V[f"FY{y} left out with its days"] = (C(), engine0, without(y))
f = C()
del f["history_vintages"][recast]
V["the recast of April 2023 not read as a vintage (1.94 stands for 2022 until January 2024)"] = (f, engine0, B)
V["EPS from all operations, Qualtrics included (2021 4.46, 2022 1.94, 2023 5.17 and 5.20)"] = (
    by_date(lambda p, y, x: {"2021": 4.46, "2022": 1.94, "2023": 5.17 if p < "2024-02-29" else 5.20}.get(y, x)), engine0, B)
V["2021 at 4.46 with Qualtrics to the end, not the restated 5.45"] = (eps(C(), {"2021": 4.46}), engine0, B)
V["a five-year P/E window"] = (C(), engine0, variant_module("if d > minus_years(as_of, 10)", "if d > minus_years(as_of, 5)"))
V["a three-year P/E window"] = (C(), engine0, variant_module("if d > minus_years(as_of, 10)", "if d > minus_years(as_of, 3)"))
V["the margin step derived from the operating profit outlook"] = (guides(implied), engine0, B)
V["the preliminary figures of January 2022 read as words"] = (guides(lambda g_: prelim(g_) and (g_.pop("margin", None), g_.pop("growth"))), engine0, B)
V["BASE on the quarter's total revenue growth as reported, not the outlook"] = (C(), engine0, variant_module(
    "    fy_rev_b = last_rev * (1 + sum(fwd) / 200)\n", '    fwd = [latest["sales_pct"]] * 2\n    fy_rev_b = last_rev * (1 + sum(fwd) / 200)\n'))
V["the margin signal on the non-IFRS margin"] = (C(), engine0, variant_module(
    LATEST, LATEST + f'    latest["op_margin_bp"] = {NON_IFRS_BP!r}[latest["quarter"]]\n'))
V["the four revenue signals at constant currencies"] = (C(), engine0, variant_module(
    LATEST, LATEST + f'    latest.update({{k + "_pct": v for k, v in {CC!r}[latest["quarter"]].items()}})\n'))
f = C()
for sid, day in (("SA112", "2022-04-25"), ("SA118", "2023-04-24")):
    for x in [x for x in f["prints"] + f["guides"] if x["source"] == sid] + [f["sources"][sid]] + [v for v in f["history_vintages"] if sid in v["sources"] and v["published"] == facts0["sources"][sid]["published"]]:
        x["published"] = day
V["the two releases on a weekly date not used that day (2022-04-22, 2023-04-21)"] = (f, engine0, B)
f = C()
for x in f["history_vintages"]:
    if x["dividend_annual"] == 1.95:
        x["dividend_annual"] = 2.45
for x in f["dividends"]:
    if x["annual"] == 1.95:
        x["annual"] = 2.45
V["the special dividend of 0.50 for the 50th anniversary in the rate"] = (f, engine0, B)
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
