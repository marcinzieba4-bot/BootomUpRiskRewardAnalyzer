#!/usr/bin/env python3
"""How far each VLO 2014-2017 judgement call moves the classes: rebuild the 208 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read. Four processes, about a minute.

    python3 retro/generators/vlo/sens_vlo_2014.py <scratch-out>
"""
import contextlib
import copy
import io
import json
import multiprocessing
import os
import runpy
import shutil
import sys
import types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_vlo as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("VLO"), load_series("^GSPC")
dates = weekly_dates("2014-01-06", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 208
tax = T.load_taxonomy()


def variant_module(subs):
    """A copy of build_vlo with lines of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in subs:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_vlo_variant")
    m.__file__ = B.__file__
    exec(compile(src, B.__file__, "exec"), m.__dict__)
    return m


def vint(fn, q4=None):
    """The fact sheet with fn applied to every vintage from the FY2012 10-K on (in force until 2014-02-27) and q4 to every Q4 print of the range."""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        if v["published"] >= "2013-01-01":
            fn(v)
    for p in f["prints"]:
        if q4 and p.get("fy_actual") and p["published"] >= "2014-01-01":
            q4(p["fy_actual"])
    return f


def start(y0):
    def fn(v):
        for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "eps_excluded"):
            v[k] = {y: x for y, x in v[k].items() if y >= str(y0)}
        v["pe_window_start"] = f"{y0}-01-01"
    return fn


def put(new):
    return lambda v: v["eps_normalized"].update({y: e for y, e in new.items() if y in v["eps_normalized"]})


GAAP = {2013: 4.96, 2014: 6.97, 2015: 7.99, 2016: 4.94}


def gaap(a):
    a["eps_normalized"] = 4.97 if a["fy"] == 2013 else GAAP[a["fy"]]
    if a.get("restates"):
        a["restates"] = {"2013": 4.96}


def in09(v):
    """2009 in at $0.03: its $273M loss (Q4 2010 release) before the $151M of asset impairments and the $140M accrual for Aruba, over 541M shares"""
    if "2009" in v["revenue_usd_b"]:
        v["eps_normalized"] = dict(sorted({**v["eps_normalized"], "2009": 0.03}.items()))
        v["eps_published"]["2009"], v["eps_excluded"] = "2011-01-26", {}


def no_recast(v):
    """2010 to 2012 as reported before the Aruba refinery left continuing operations"""
    v["eps_normalized"].update({y: e for y, e in {"2010": 1.62, "2011": 3.69, "2012": 3.75}.items() if y in v["eps_normalized"]})


def eps12(v):
    if v["fy_label"] in ("FY12", "FY13"):
        v["eps_normalized"]["2012"] = 5.59


def reprint(f, tm=False):
    """Pre-tax margins without the CST Brands gain (Q4 2013), the LIFO gain (Q4 2014) and the inventory write-down and its reversal (Q4 2015 to Q2 2016),
    in the quarter and in the year-ago quarter a year later; or the Q4 2014 throughput margin per barrel as the release's note adjusts it."""
    add = {"Q4 2013": -325, "Q4 2014": -233, "Q4 2015": 790, "Q1 2016": -293, "Q2 2016": -454}
    for p in f["prints"]:
        r = p["raw"]
        if tm and p["quarter"] == "Q4 2014":
            r.update(tm=11.17, tm_prior=11.20)
            p["tmargin_pct"] = round((11.17 / 11.20 - 1) * 100, 1)
        if not tm and p["published"] >= "2014-01-01":
            q, y = p["quarter"].split()
            r["pretax_m"] += add.get(p["quarter"], 0)
            r["pretax_prior_m"] += add.get(f"{q} {int(y) - 1}", 0)
            m, m0 = r["pretax_m"] / r["rev_m"] * 100, r["pretax_prior_m"] / r["rev_prior_m"] * 100
            p.update(pretax_margin=round(m, 2), pretax_margin_bp=round((m - m0) * 100, 1))
    return f


V = {}
NO08 = [('    vintages = [v for v in facts["history_vintages"]', """    for v_ in facts["history_vintages"]:            # variant: 2008 out, 2007's EPS stands for its days
        if "2008" in v_["eps_normalized"]:
            v_["eps_normalized"]["2008"] = 7.79
    vintages = [v for v in facts["history_vintages"]""")]
SPLIT = [('if d < x["effective"] else hlc)', 'if False else hlc)')]
FWD = '    fwd = [latest["sales_pct"]] * 2\n'
V["GAAP for 2013 to 2016 ($4.96, $6.97, $7.99, $4.94)"] = (vint(put({str(y): e for y, e in GAAP.items()}), gaap), engine0, None)
V["2009 back in at a derived $0.03"] = (vint(in09), engine0, None)
V["2007's $7.79 in place of 2008's figure"] = (facts0, engine0, NO08)
V["2008 at the $5.42 of the Q4 2008 release"] = (vint(put({"2008": 5.42})), engine0, None)
V["2012 at a derived $5.59, before the impairments and severance, until the FY2014 10-K"] = (vint(eps12), engine0, None)
V["2010 to 2012 as first reported, with the Aruba refinery"] = (vint(no_recast), engine0, None)
V["2013 less four months of retail (derived, $0.10)"] = (vint(put({"2013": 4.31}), lambda a: a.update(eps_normalized=4.32) if a["fy"] == 2013 else a.update(restates={"2013": 4.31}) if a["fy"] == 2014 else None), engine0, None)
V["history and window from 2010"] = (vint(start(2010)), engine0, None)
V["the distribution read as a split (Yahoo's factor kept)"] = (facts0, engine0, SPLIT)
V["BASE on the latest quarter's throughput volume growth"] = (facts0, engine0, [(FWD, '    fwd = [latest["throughput_pct"]] * 2\n')])
V["no net share change in BASE"] = (facts0, engine0.replace("BUYBACK           = _cagr(", "BUYBACK           = 0 * _cagr("), None)
V["a five-year P/E window"] = (facts0, engine0, [("if d > minus_years(as_of, 10) and", "if d > minus_years(as_of, 5) and")])
V["pre-tax margins without the CST Brands gain and the inventory items"] = (reprint(copy.deepcopy(facts0)), engine0, None)
V["Q4 2014's throughput margin per barrel as adjusted in its release"] = (reprint(copy.deepcopy(facts0), tm=True), engine0, None)
for lab in ("BEAR", "XBULL"):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, f_ in (('float(LATEST["throughput_pct"])', "throughput"), ('float(LATEST["tmargin_pct"])', "tmargin"), ('float(LATEST["sales_pct"])', "revenue"),
                    ('float(LATEST["opex_pct"])', "opex"),
                    ('round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["pretax_margin_bp"])', "pretax_margin")):
        assert blk.count(key) == 1, key
        blk = blk.replace(key, str(float(facts0["rule_t"][f_]["thresholds"][lab])))
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], None)
JOBS = [(None, k) for k in range(4)] + [(n, k) for n in V for k in range(4)]


def job(j):
    """One variant (None: the main case) on every fourth date."""
    name, k = JOBS[j]
    f, e, sub = V[name] if name else (facts0, engine0, None)
    mod, out, res = variant_module(sub) if sub else B, os.path.join(OUT, f"j{j}"), {}
    shutil.rmtree(out, ignore_errors=True)
    for d in dates[k::4]:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            mod.build(d, f, raw, spx, e, out)
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    shutil.rmtree(out, ignore_errors=True)
    return res


if __name__ == "__main__":
    got = {}
    with multiprocessing.get_context("fork").Pool(4) as pool:
        for (name, _), res in zip(JOBS, pool.imap(job, range(len(JOBS)))):
            got.setdefault(name, {}).update(res)
    base = got.pop(None)
    count = lambda i: {k: sum(x[i] == k for x in base.values()) for k in sorted({x[i] for x in base.values()})}
    print("main:", count(0), count(1))
    for name, b in got.items():
        ch = [d for d in dates if base[d][0] != b[d][0]]
        mv = {}
        for d in ch:
            mv[f"{base[d][0]}->{b[d][0]}"] = mv.get(f"{base[d][0]}->{b[d][0]}", 0) + 1
        print(f"{name}: {len(ch)} classes, {sum(base[d][1] != b[d][1] for d in dates)} tiers {mv} {(ch[0], ch[-1]) if ch else ''}")
