#!/usr/bin/env python3
"""How far each ADS 2014-2017 judgement call moves the classes: rebuild the 208 dates with one encoding changed (in memory, into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read.

    PART=k/n python3 retro/generators/ads/sens_ads_2014.py SCRATCH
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
START, END = "2014-01-06", "2017-12-31"
DATES = B.weekly_dates(START, END, sorted(raw), facts0["prints"])
assert len(DATES) == 208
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


def without(y):
    """A year out of the history (method r2's distorted year): its EPS leaves the growth rules; the builder keeps its days out of the window."""
    def fn(f):
        for v in f["history_vintages"]:
            v["eps_normalized"].pop(str(y), None)
    return edit(fn)


W, FW = "if d > minus_years(as_of, 10)", 'fwd = [latest["cn_pct"]] * 2'
NOEPS, NOMG, NOSA = 'if field["eps"]:\n        lo, hi', "margin_guided = margin_guide is not None", 'if field["sales_cn"]:                          #'
NOW = "eps_now = round((lo + hi) / 2, 4)"
# the middle of each outlook's words for sales; the figures of 2016 and 2017 stand
WORDS = {"annual 2013 release": 8.0, "first-quarter 2014 release": 8.0, "ad hoc release of 31 July 2014": 6.5, "half-year 2014 release": 6.5, "nine-month 2014 release": 6.5, "annual 2014 release": 5.0,
         "first-quarter 2015 release": 5.0, "half-year 2015 release": 5.0, "nine-month 2015 release": 8.0}


def bounds(f):
    """'Up to 7.5%' and 'up to 9.2%' (from the 8.6% it implies) read as levels, 'at least stable' as 6.5%."""
    for g in f["guides"]:
        if g["doc"] == "annual 2015 release":
            g["op_margin"] = [6.47, 6.47]
        elif "'up to 7.5%'" in g["words"]:
            g["op_margin"] = [7.5, 7.5]
        elif "'up to 9.2%'" in g["words"]:
            g.update(op_margin=[9.2, 9.2], op_margin_base=8.6, op_margin_base_note="implied")


def basis(f):
    """Continuing and discontinued operations together, goodwill impairment still out: the company's own second figure."""
    for v in f["history_vintages"]:
        v["eps_normalized"].update({y: x for y, x in (("2013", 4.01), ("2014", 2.72), ("2015", 3.32)) if y in v["eps_normalized"]})


def shares(f, m):
    """The net income outlooks of 2016 and 2017 over another diluted share count."""
    for g in f["guides"]:
        if "ni_m" in g and g["fy"] in m:
            g["ni_shares_m"] = m[g["fy"]]
            g["eps"] = [round(x / m[g["fy"]], 2) for x in g["ni_m"]]


def with_goodwill(f):
    for v in f["history_vintages"]:
        v["eps_normalized"].update({y: x for y, x in (("2012", 2.52), ("2013", 3.76 if v["fy_label"] == "FY13" else 3.68), ("2014", 2.67), ("2015", 3.37)) if y in v["eps_normalized"]})


def raw_stock(f):
    for p in f["prints"]:
        if "inv_kept_pct" in p["raw"]:
            r = p["raw"]
            del r["inv_kept_pct"]
            p.update(inventory_pct=round((r["inv"][0] / r["inv"][1] - 1) * 100, 1), inventory_gap=round((r["inv"][0] / r["inv"][1] - r["sales"][0] / r["sales"][1]) * 100, 1))


V = {}
OUT09 = variant_module(W, "if fy(d) != 2009 and d > minus_years(as_of, 10)")
V["FY2009 out of the history and the window (as a distorted year)"] = (without(2009), engine0, OUT09)
V["BEAR growth at 0% (no bad year)"] = (facts0, swap('"BEAR":  min([0.0] + EPS_YOY),', '"BEAR":  0.0,'), B)
V["EPS with discontinued operations (2013-2015)"] = (edit(basis), engine0, B)
V["EPS with goodwill impairment (2012-2015)"] = (edit(with_goodwill), engine0, B)
V["no EPS or net income outlook used: the last full year's EPS"] = (facts0, engine0, variant_module(NOEPS, 'if False:\n        lo, hi'))
V["low end of the EPS range"] = (facts0, engine0, variant_module(NOW, "eps_now = lo"))
V["high end of the EPS range"] = (facts0, engine0, variant_module(NOW, "eps_now = hi"))
V["the net income growth outlooks of 2015 as words (no field)"] = (edit(lambda f: [[g.pop(k) for k in ("eps", "ni_m", "ni_shares_m")] for g in f["guides"] if g["fy"] == 2015]), engine0, B)
V["2016 and 2017 net income over the basic counts (200.2M, 204M)"] = (edit(lambda f: shares(f, {2016: 200.188, 2017: 204.0})), engine0, B)
V["2016 net income over the later diluted count (206.1M)"] = (edit(lambda f: shares(f, {2016: 206.147})), engine0, B)
V["no guided margin step"] = (facts0, engine0, variant_module(NOMG, "margin_guided = False"))
V["the bounds ('at least', 'up to') as levels"] = (edit(bounds), engine0, B)
V["the margin of July 2017 on the reported base (8.4% from 7.7%)"] = (edit(lambda f: [(g.pop("op_margin"), g.pop("op_margin_base"), g.pop("op_margin_base_note")) for g in f["guides"] if "op_margin_base" in g]), engine0, B)
V["the sales outlook words as figures (2014 and 2015)"] = (facts0, engine0, variant_module(FW, f"fwd = [{WORDS!r}.get(ga['doc'] if ga else '', latest['cn_pct'])] * 2"))
V["no sales outlook used in 2016 and 2017: growth so far"] = (facts0, engine0, variant_module(NOSA, "if False:                          #"))
V["'high teens' as 18%"] = (edit(lambda f: [g.update(sales_cn=[18.0, 18.0]) for g in f["guides"] if "high teens" in g["words"]]), engine0, B)
V["BASE on sales growth in euros"] = (facts0, engine0, variant_module(FW, 'fwd = [latest["sales_pct"]] * 2', NOSA, "if False:                          #"))
V["BASE at 0% growth"] = (facts0, engine0, variant_module(FW, "fwd = [0.0] * 2", NOSA, "if False:                          #"))
V["a three-year P/E window"] = (facts0, engine0, variant_module(W, "if d > minus_years(as_of, 3)"))
V["a five-year P/E window"] = (facts0, engine0, variant_module(W, "if d > minus_years(as_of, 5)"))
V["no net share change in BASE"] = (facts0, swap('"BASE":  FWD_MID + MARGIN_CONTRIB + BUYBACK,', '"BASE":  FWD_MID + MARGIN_CONTRIB,'), B)
V["inventories against the unrestated year before"] = (edit(raw_stock), engine0, B)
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
V["every data signal at XBULL and FY2009 out"] = (without(2009), V["every data signal at its XBULL value"][1], OUT09)

base = classify_all(facts0, engine0, f"main{PART[0]}")
if PART[0] == 0:
    print("main:", tally(v[0] for v in base.values()), tally(v[1] for v in base.values()), flush=True)
jobs = list(V.items())
for name, (f, e, m) in jobs[PART[0]::PART[1]]:
    r = classify_all(f, e, f"v{PART[0]}", m)
    ch = [d for d in DATES if r[d][0] != base[d][0]]
    print(f"{name}: {len(ch)} classes, {sum(r[d][1] != base[d][1] for d in DATES)} tiers {tally(base[d][0] + '->' + r[d][0] for d in ch)} {(ch[0], ch[-1]) if ch else ''}", flush=True)
