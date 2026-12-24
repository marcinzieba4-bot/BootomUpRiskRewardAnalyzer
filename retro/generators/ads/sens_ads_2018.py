#!/usr/bin/env python3
"""How far each ADS 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read.

    PART=k/n python3 retro/generators/ads/sens_ads_2018.py SCRATCH
"""
import contextlib
import copy
import io
import json
import os
import runpy
import shutil
import sys
import types

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_ads as B  # noqa: E402
import retro_tool as T  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series("ADS.DE"), B.load_series("^GSPC")
START, END = "2018-01-01", "2021-12-31"
DATES = B.weekly_dates(START, END, sorted(raw), facts0["prints"])
assert len(DATES) == 209
tax = T.load_taxonomy()
PART = [int(x) for x in os.environ.get("PART", "0/1").split("/")]


def variant_module(*pairs):
    """A copy of build_ads with passages of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in zip(pairs[::2], pairs[1::2]):
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_ads_variant")
    m.__file__ = B.__file__
    exec(compile(src, B.__file__, "exec"), m.__dict__)
    return m


def swap(old, new):
    assert engine0.count(old) == 1, old
    return engine0.replace(old, new)


def classify_all(facts, engine, tag, mod=B, dates=DATES):
    out = os.path.join(OUT, tag)
    shutil.rmtree(out, ignore_errors=True)
    res = {}
    for d in dates:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            mod.build(d, facts, raw, spx, engine, out)
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    return res


def tally(v):
    n = {}
    for x in v:
        n[x] = n.get(x, 0) + 1
    return n


def edit(fn):
    f = copy.deepcopy(facts0)
    fn(f)
    return f


def without(*years):
    """Years out of the history (method r2's distorted year): their EPS leaves the growth rules; the builder keeps their days out of the window."""
    def fn(f):
        for v in f["history_vintages"]:
            for y in years:
                v["eps_normalized"].pop(str(y), None)
    return edit(fn)


W, FW = "if d > minus_years(as_of, 10)", 'fwd = [latest["cn_pct"]] * 2'
NOEPS, NOMG, NOSA = 'if field["eps"]:\n        lo, hi', "margin_guided = margin_guide is not None", 'if field["sales_cn"]:                          #'
NOW = "eps_now = round((lo + hi) / 2, 4)"
REP = "reported = lambda h: {int(k) for k in h[\"eps_normalized\"]}"


def out(*ys):
    """The builder with the years' own days out of the P/E window, and the current year still the one after the last full year of revenue."""
    return variant_module(W, f"if (fy(d) not in {ys!r}) and d > minus_years(as_of, 10)", REP, 'reported = lambda h: {int(k) for k in h["revenue_eur_b"]}')


def guides(docs, **k):
    """The outlooks of these documents with other fields."""
    def fn(f):
        n = 0
        for g in f["guides"]:
            if g["doc"] in docs or (g["fy"], None) in docs:
                g.update(k)
                n += 1
        assert n
    return edit(fn)


def lease(f):
    """The 2019 outlook with the effect of the new lease standard: EUR 1,845M to 1,915M."""
    for g in f["guides"]:
        if g["fy"] == 2019 and "ni_m" in g:
            g["ni_m"] = [1845.0, 1915.0]
            g["eps"] = [round(x / g["ni_shares_m"], 2) for x in g["ni_m"]]


def annual_counts(f):
    """The net income outlooks over the annual reports' share counts alone (the half-year reports not read)."""
    for g in f["guides"]:
        if "ni_m" in g and g["fy"] > 2017:
            g["ni_shares_m"] = {2018: 204.241, 2019: 202.045, 2020: 197.613, 2021: 195.162}[g["fy"]]
            g["eps"] = [round(x / g["ni_shares_m"], 2) for x in g["ni_m"]]


def eps_of(m):
    def fn(f):
        for v in f["history_vintages"]:
            v["eps_normalized"].update({y: x for y, x in m.items() if y in v["eps_normalized"] and int(v["fy_label"][2:]) >= 17})
    return edit(fn)


def withdrawn_from(doc):
    """The outlook of 2020 ends with a later document (None: never)."""
    def fn(f):
        on = False
        for g in f["guides"]:
            if "withdrawn" in g:
                on = on or g["doc"] == doc
                if not on:
                    g.pop("withdrawn")
    return edit(fn)


def reported_base(f):
    for g in f["guides"]:
        for k in ("op_margin_base", "op_margin_base_note", "sales_base_b"):
            if g["fy"] == 2021:
                g.pop(k, None)


def stock(f):
    """The inventories of 2021 as growing with sales: the balance sheet leaves Reebok's out of the latest date only."""
    for p in f["prints"]:
        if p["fy"] == 2021:
            p["raw"]["inv_kept_pct"] = p["sales_pct"]
            p["inventory_pct"] = p["sales_pct"]
            p["inventory_gap"] = round(p["sales_pct"] - (p["raw"]["sales"][0] / p["raw"]["sales"][1] - 1) * 100, 1)


WORDS = {"annual 2020 release": 16.0, "first-quarter 2021 release": 18.0, "half-year 2021 release": 20.0, "nine-month 2021 release": 18.0}      # the outlook's words of 2021 as figures
V = {}
V["FY2009 out of the history and the window (as a distorted year)"] = (without(2009), engine0, out(2009))
V["FY2020 out of the history and the window (as a distorted year)"] = (without(2020), engine0, out(2020))
V["FY2020 without the EUR 500M of charges, after tax (EPS 4.06)"] = (eps_of({"2020": 4.06}), engine0, B)
V["BEAR growth at 0% (no bad year)"] = (facts0, swap('"BEAR":  min([0.0] + EPS_YOY),', '"BEAR":  0.0,'), B)
V["2017 with the one-time tax effect (EPS 6.63)"] = (eps_of({"2017": 6.63}), engine0, B)
V["EPS with discontinued operations (2016-2020)"] = (eps_of({"2016": 4.99, "2017": 5.75, "2018": 8.42, "2019": 10.00, "2020": 2.21}), engine0, B)
V["no net income outlook used: the last full year's EPS"] = (facts0, engine0, variant_module(NOEPS, 'if False:\n        lo, hi'))
V["low end of the net income outlook"] = (facts0, engine0, variant_module(NOW, "eps_now = lo"))
V["high end of the net income outlook"] = (facts0, engine0, variant_module(NOW, "eps_now = hi"))
V["the 2019 outlook with the new lease standard"] = (edit(lease), engine0, B)
V["outlooks over the annual reports' share counts alone"] = (edit(annual_counts), engine0, B)
V["the 2020 outlook ends with the first-quarter release"] = (withdrawn_from("first-quarter 2020 release"), engine0, B)
V["the 2020 outlook never ends"] = (withdrawn_from(None), engine0, B)
V["no guided margin step"] = (facts0, engine0, variant_module(NOMG, "margin_guided = False"))
V["no guided margin step in 2021"] = (edit(lambda f: [g.pop("op_margin") for g in f["guides"] if g["fy"] == 2021]), engine0, B)
V["the 2021 outlook on the reported base (margin 3.78%, sales EUR 19.84B)"] = (edit(reported_base), engine0, B)
V["the 2021 sales words as figures (16, 18, 20, 18%)"] = (facts0, engine0, variant_module(FW, f"fwd = [{WORDS!r}.get(ga['doc'] if ga else '', latest['cn_pct'])] * 2"))
V["no sales outlook used: growth so far"] = (facts0, engine0, variant_module(NOSA, "if False:                          #"))
V["BASE on sales growth in euros"] = (facts0, engine0, variant_module(FW, 'fwd = [latest["sales_pct"]] * 2', NOSA, "if False:                          #"))
V["BASE at 0% growth"] = (facts0, engine0, variant_module(FW, "fwd = [0.0] * 2", NOSA, "if False:                          #"))
V["a three-year P/E window"] = (facts0, engine0, variant_module(W, "if d > minus_years(as_of, 3)"))
V["a five-year P/E window"] = (facts0, engine0, variant_module(W, "if d > minus_years(as_of, 5)"))
V["no net share change in BASE"] = (facts0, swap('"BASE":  FWD_MID + MARGIN_CONTRIB + BUYBACK,', '"BASE":  FWD_MID + MARGIN_CONTRIB,'), B)
V["the inventories of 2021 growing with sales (Reebok's stock out of the latest date only)"] = (edit(stock), engine0, B)
V["the dividend not suspended in 2020"] = (edit(lambda f: [d.update(annual=3.85) for d in f["dividends"] if d["annual"] == 0]), engine0, B)
B_ROW = '_f(LATEST["backlog_pct"])'
V["the order backlogs, no longer published, at XBULL"] = (facts0, swap(B_ROW, "9.0"), B)
V["the order backlogs, no longer published, at BEAR"] = (facts0, swap(B_ROW, "-3.0"), B)
for lab, vals in (("BEAR", ("-3.0", "-740.0", "1.0 - 1", "35.0", "-410.0")), ("XBULL", ("9.0", "230.0", "14.0", "-29.0", "110.0"))):
    i0, i1 = engine0.index("SIGNALS = ["), engine0.index('(THEME_SIGNAL_NAME, "/4"')
    blk = engine0[i0:i1]
    for key, val in zip((B_ROW, '_f(LATEST["gross_margin_bp"])', '_f(LATEST["cn_pct"])', '_f(LATEST["inventory_gap"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, engine0[:i0] + blk + engine0[i1:], B)
V["FY2020 out and no guided margin step in 2021, together"] = (edit(lambda f: ([g.pop("op_margin") for g in f["guides"] if g["fy"] == 2021], [v["eps_normalized"].pop("2020", None) for v in f["history_vintages"]])), engine0, out(2020))

base = classify_all(facts0, engine0, f"main{PART[0]}")
if PART[0] == 0:
    print("main:", tally(v[0] for v in base.values()), tally(v[1] for v in base.values()), flush=True)
jobs = list(V.items())
for name, (f, e, m) in jobs[PART[0]::PART[1]]:
    r = classify_all(f, e, f"v{PART[0]}", m)
    ch = [d for d in DATES if r[d][0] != base[d][0]]
    print(f"{name}: {len(ch)} classes, {sum(r[d][1] != base[d][1] for d in DATES)} tiers {tally(base[d][0] + '->' + r[d][0] for d in ch)} {(ch[0], ch[-1]) if ch else ''}", flush=True)
