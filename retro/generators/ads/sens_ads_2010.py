#!/usr/bin/env python3
"""How far each ADS 2010-2013 judgement call moves the classes: rebuild the 53 dates with one encoding changed (in memory, into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read.

    PART=k/n python3 retro/generators/ads/sens_ads_2010.py SCRATCH [--refused]      # --refused: only the refused dates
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
START, END = "2010-01-01", "2013-12-31"
DATES = B.weekly_dates(START, END, sorted(raw), facts0["prints"])
assert len(DATES) == 53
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
NOEPS, NOMG = 'if field["eps"]:\n        lo, hi', "margin_guided = margin_guide is not None"
WORDS = {"Annual Report 2009": 3.0, "ad hoc release of 22 April 2010": 3.0, "Annual Report 2010": 6.0, "Annual Report 2011": 6.0, "Annual Report 2012": 5.0, "half-year report 2013": 3.5, "ad hoc release of 19 September 2013": 2.0, "nine-month 2013 release": 2.0}
V = {}
V["FY2009 out of the history and the window (as a distorted year)"] = (without(2009), engine0, variant_module(W, "if fy(d) != 2009 and d > minus_years(as_of, 10)"))
V["2012 with the goodwill impairment (2.52)"] = (edit(lambda f: [v["eps_normalized"].update({"2012": 2.52}) for v in f["history_vintages"] if "2012" in v["eps_normalized"]]), engine0, B)
V["2011 as first published (3.20) in the 2012 vintage"] = (edit(lambda f: [v["eps_normalized"].update({"2011": 3.20}) for v in f["history_vintages"] if "2012" in v["eps_normalized"]]), engine0, B)
V["EPS with discontinued operations in 2004 and 2005"] = (edit(lambda f: [v["eps_normalized"].update({y: v["eps_reported"][y] for y in ("2004", "2005") if y in v["eps_normalized"]}) for v in f["history_vintages"]]), engine0, B)
V["no EPS outlook used: the last full year's EPS"] = (facts0, engine0, variant_module(NOEPS, 'if False:\n        lo, hi'))
V["low end of the EPS range"] = (facts0, engine0, variant_module("eps_now = round((lo + hi) / 2, 4)", "eps_now = lo"))
V["high end of the EPS range"] = (facts0, engine0, variant_module("eps_now = round((lo + hi) / 2, 4)", "eps_now = hi"))
V["no guided margin step"] = (facts0, engine0, variant_module(NOMG, "margin_guided = False"))
V["'approaching' read as no level (2012 and 2013)"] = (edit(lambda f: [g.pop("op_margin") for g in f["guides"] if g["doc"] in ("Annual Report 2011", "Annual Report 2012", "half-year report 2013")]), engine0, B)
V["the outlook words as figures (+3, +6, +6, +5, +3.5, +2%)"] = (facts0, engine0, variant_module(FW, f"fwd = [{WORDS!r}[ga['doc']]] * 2"))
V["BASE on sales growth in euros"] = (facts0, engine0, variant_module(FW, 'fwd = [latest["sales_pct"]] * 2'))
V["BASE at 0% growth"] = (facts0, engine0, variant_module(FW, "fwd = [0.0] * 2"))
V["a three-year P/E window"] = (facts0, engine0, variant_module(W, "if d > minus_years(as_of, 3)"))
V["a five-year P/E window"] = (facts0, engine0, variant_module(W, "if d > minus_years(as_of, 5)"))
V["no net share change in BASE"] = (facts0, swap('"BASE":  FWD_MID + MARGIN_CONTRIB + BUYBACK,', '"BASE":  FWD_MID + MARGIN_CONTRIB,'), B)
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
V["BEAR growth at 0% (no bad year)"] = (facts0, swap('"BEAR":  min([0.0] + EPS_YOY),', '"BEAR":  0.0,'), B)

base = classify_all(facts0, engine0, f"main{PART[0]}")
if PART[0] == 0:
    print("main:", tally(v[0] for v in base.values()), tally(v[1] for v in base.values()), flush=True)
jobs = list(V.items())
for name, (f, e, m) in ([] if "--refused" in sys.argv else jobs[PART[0]::PART[1]]):
    r = classify_all(f, e, f"v{PART[0]}", m)
    ch = [d for d in DATES if r[d][0] != base[d][0]]
    print(f"{name}: {len(ch)} classes, {sum(r[d][1] != base[d][1] for d in DATES)} tiers {tally(base[d][0] + '->' + r[d][0] for d in ch)} {(ch[0], ch[-1]) if ch else ''}", flush=True)
# the refused dates, had they been built on the document before the one not reached (from the Annual Report 2009 on)
every = B._weekly_dates(START, END, sorted(raw), facts0["prints"] + facts0["unreached_prints"])
skipped = [d for d in every if d not in DATES and d > "2010-03-24"][PART[0]::PART[1]]
m = variant_module('if known < u["published"] <= as_of or u["published"] <= as_of < u.get("until", "")), None)', "if False), None)")
early = edit(lambda f: f["theme_reads"].insert(0, {**f["theme_reads"][0], "published": "2012-03-13", "source": "AD14"}))      # the Annual Report 2011 names no cloud either
r = classify_all(early, engine0, f"refused{PART[0]}", m, skipped)
print(f"refused dates on the document before (part {PART[0]}, {len(skipped)}): {tally(v[0] for v in r.values())}")
