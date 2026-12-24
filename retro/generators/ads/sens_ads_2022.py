#!/usr/bin/env python3
"""How far each ADS 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (in memory, into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read.

    PART=k/n python3 retro/generators/ads/sens_ads_2022.py SCRATCH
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
START, END = "2022-01-03", "2026-12-18"
DATES = B.weekly_dates(START, END, sorted(raw), facts0["prints"])
assert len(DATES) == 259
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


def keep(**eps):
    """Excluded years back in the history and the window, at these EPS."""
    def fn(f):
        for v in f["history_vintages"]:
            for y, x in eps.items():
                if y[1:] in v.get("eps_excluded", {}):
                    v["eps_excluded"].pop(y[1:])
                    v["eps_normalized"][y[1:]] = x
            v["eps_normalized"] = dict(sorted(v["eps_normalized"].items()))
    return edit(fn)


def drop(*ys):
    """Further years out, as distorted ones."""
    def fn(f):
        for v in f["history_vintages"]:
            for y in ys:
                if v["eps_normalized"].pop(str(y), None) is not None:
                    v.setdefault("eps_excluded", {})[str(y)] = "sensitivity"
    return edit(fn)


def with_reebok(f):
    """EPS with discontinued operations for 2020-2025."""
    for v in f["history_vintages"]:
        if v["published"] > "2022-01-01":
            for y in v["eps_normalized"]:
                if y >= "2020":
                    v["eps_normalized"][y] = v["eps_reported"][y]


def fact_sheet_counts(f):
    """The net income outlooks of 2022 over the diluted count of the latest quarter (fact sheets)."""
    n = {"first-quarter 2022 release": 188.749, "release of 26 July 2022": 188.749, "half-year 2022 release": 184.304, "release of 20 October 2022": 184.304, "nine-month 2022 release": 181.618}
    for g in f["guides"]:
        if g["doc"] in n:
            g["ni_shares_m"] = n[g["doc"]]
            g["eps"] = [round(x / g["ni_shares_m"], 2) for x in g["ni_m"]]


def no_margin(docs):
    return edit(lambda f: [g.pop("op_margin", None) for g in f["guides"] if g["fy"] == 2022 and (docs is None or g["doc"] in docs)])


def op_eps(f):
    """An EPS from each operating profit outlook (2024 on), with the year before's ratio of net income to operating profit (2025: 2024's; 2024: 2021's)."""
    ratio = {2024: 1450 / 1986, 2025: 756 / 1337, 2026: 1332 / 2056}
    shares = {2024: 178.558, 2025: 178.563, 2026: 178.565}
    for g in f["guides"]:
        if g["fy"] >= 2024:
            v = [float(x.replace(",", "")) for x in __import__("re").findall(r"operating profit (?:around )?€([\d,]+)M(?: to €([\d,]+)M)?", g["words"])[0] if x]
            g["eps"] = [round(x * ratio[g["fy"]] / shares[g["fy"]], 2) for x in (v[0], v[-1])]


# the outlooks' words on sales as figures
WORDS = {"release of 26 July 2022": 6.0, "half-year 2022 release": 6.0, "release of 20 October 2022": 5.0, "nine-month 2022 release": 2.0, "annual 2022 release": -8.0, "first-quarter 2023 release": -8.0, "release of 24 July 2023": -5.0,
         "half-year 2023 release": -5.0, "release of 17 October 2023": -2.0, "nine-month 2023 release": -2.0, "annual 2023 release": 5.0, "release of 16 April 2024": 6.0, "first-quarter 2024 release": 6.0, "release of 16 July 2024": 8.0,
         "half-year 2024 release": 8.0, "annual 2024 release": 8.0, "first-quarter 2025 release": 8.0, "half-year 2025 release": 8.0, "annual 2025 release": 8.0, "first-quarter 2026 release": 8.0}


def words_as_figures(docs=None):
    def fn(f):
        for g in f["guides"]:
            if g["doc"] in WORDS and (docs is None or g["doc"] in docs):
                g["sales_cn"] = [WORDS[g["doc"]]] * 2
    return edit(fn)


LOSS = 'if False:                          #'
G22 = '"BASE":  FWD_MID + MARGIN_CONTRIB + BUYBACK,'
V = {}
V["FY2022 kept at EUR 1.25 (not a distorted year)"] = (keep(y2022=1.25), engine0, B)
V["FY2022 kept at EUR 3.16 (without the one-off costs)"] = (keep(y2022=3.16), engine0, B)
V["FY2023 kept at EUR 0.45 (without EUR 200M of one-off costs)"] = (keep(y2023=0.45), engine0, B)
V["FY2022 at EUR 3.16 and FY2023 at EUR 0.45"] = (keep(y2022=3.16, y2023=0.45), engine0, B)
V["FY2020 out too"] = (drop(2020), engine0, B)
V["BEAR growth at 0% (no bad year)"] = (facts0, swap('"BEAR":  min([0.0] + EPS_YOY),', '"BEAR":  0.0,'), B)
V["EPS with discontinued operations (2020 on)"] = (edit(with_reebok), engine0, B)
V["no net income outlook used: the last full year's EPS"] = (facts0, engine0, variant_module(NOEPS, 'if False:\n        lo, hi'))
V["an EPS from the operating profit outlooks, 2024 on"] = (edit(op_eps), engine0, B)
V["2022's outlooks over the fact sheets' quarterly share counts"] = (edit(fact_sheet_counts), engine0, B)
V["no guided margin step"] = (facts0, engine0, variant_module(NOMG, "margin_guided = False"))
V["BASE growth floored at -100%"] = (facts0, swap(G22, '"BASE":  max(-1.0, FWD_MID + MARGIN_CONTRIB + BUYBACK),'), B)
V["the sales words of July to November 2022 as figures (6, 6, 5, 2%)"] = (words_as_figures(("release of 26 July 2022", "half-year 2022 release", "release of 20 October 2022", "nine-month 2022 release")), engine0, B)
V["all sales words as figures"] = (words_as_figures(), engine0, B)
V["no sales outlook used: growth so far"] = (facts0, engine0, variant_module(NOSA, LOSS))
V["BASE on sales growth in euros"] = (facts0, engine0, variant_module(FW, 'fwd = [latest["sales_pct"]] * 2', NOSA, LOSS))
V["BASE at 0% growth"] = (facts0, engine0, variant_module(FW, "fwd = [0.0] * 2", NOSA, LOSS))
V["a three-year P/E window"] = (facts0, engine0, variant_module(W, "if d > minus_years(as_of, 3)"))
V["a five-year P/E window"] = (facts0, engine0, variant_module(W, "if d > minus_years(as_of, 5)"))
V["no net share change in BASE"] = (facts0, swap(G22, '"BASE":  FWD_MID + MARGIN_CONTRIB,'), B)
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

base = classify_all(facts0, engine0, f"main{PART[0]}")
if PART[0] == 0:
    print("main:", tally(v[0] for v in base.values()), tally(v[1] for v in base.values()), flush=True)
jobs = list(V.items())
for name, (f, e, m) in jobs[PART[0]::PART[1]]:
    r = classify_all(f, e, f"v{PART[0]}", m)
    ch = [d for d in DATES if r[d][0] != base[d][0]]
    print(f"{name}: {len(ch)} classes, {sum(r[d][1] != base[d][1] for d in DATES)} tiers {tally(base[d][0] + '->' + r[d][0] for d in ch)} {(ch[0], ch[-1]) if ch else ''}", flush=True)
