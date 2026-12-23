#!/usr/bin/env python3
"""How far each VLO 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read. Four processes, about two minutes.

    python3 retro/generators/vlo/sens_vlo_2010.py <scratch-out>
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
dates = weekly_dates("2010-01-01", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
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
    """The fact sheet with fn applied to every vintage from the FY2009 10-K on and q4 to every Q4 print's full-year actuals of the range."""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        if v["published"] >= "2010-01-01":
            fn(v)
    for p in f["prints"]:
        if q4 and p.get("fy_actual") and p["published"] >= "2010-01-01":
            q4(p["fy_actual"])
    return f


def start(y0, first="FY09"):
    def fn(v):
        if v["fy_label"] < first:
            return
        for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "eps_excluded"):
            v[k] = {y: x for y, x in v[k].items() if y >= str(y0)}
        v["pe_window_start"] = f"{y0}-01-01"
    return fn


def put(first, **kv):
    def fn(v):
        if v["fy_label"] >= first:
            v["eps_normalized"].update({y[1:]: e for y, e in kv.items() if y[1:] in v["eps_normalized"]})
    return fn


def gaap(v):
    """GAAP from continuing operations as the 10-K in force prints it; 2008 is a loss at GAAP and stays at $5.35; before-split figures as published"""
    new = {"2003": 5.09, "2004": 6.53, "2005": 5.83, "2006": 7.95 if v["fy_label"] == "FY09" else 7.69, "2007": 7.40 if v["fy_label"] == "FY09" else 7.31}
    v["eps_normalized"].update({y: e for y, e in new.items() if y in v["eps_normalized"]})


def in09(v):
    """2009 in at $0.03: its $273M loss (Q4 2010 release) before the $151M of asset impairments and the $140M accrual for Aruba, over 541M shares"""
    if v["fy_label"] >= "FY10":
        v["eps_normalized"] = dict(sorted({**v["eps_normalized"], "2009": 0.03}.items()))
        v["eps_published"]["2009"], v["eps_excluded"] = "2011-01-26", {}


def margins(f):
    """2012's pre-tax margins, and those they are compared with a year later, before the asset impairment losses and Aruba's severance"""
    add = {"Q1 2012": (611, 0), "Q3 2012": (345 + 41, 0), "Q4 2012": (58, 0), "Q1 2013": (0, 611), "Q3 2013": (0, 345 + 41)}
    for p in f["prints"]:
        if p["quarter"] in add:
            r = p["raw"]
            r["pretax_m"] += add[p["quarter"]][0]
            r["pretax_prior_m"] += add[p["quarter"]][1]
            m, m0 = r["pretax_m"] / r["rev_m"] * 100, r["pretax_prior_m"] / r["rev_prior_m"] * 100
            p.update(pretax_margin=round(m, 2), pretax_margin_bp=round((m - m0) * 100, 1))
    return f


def eps12(a):
    if a["fy"] == 2012:
        a["eps_normalized"] = 5.59


def eps08(a):
    if a["fy"] == 2009:
        a["restates"] = {"2008": 5.42}


V = {}
NO08 = [('    vintages = [v for v in facts["history_vintages"]', """    for v_ in facts["history_vintages"]:            # variant: 2008 out, 2007's EPS stands for its days and after
        if "2008" in v_["eps_normalized"]:
            v_["eps_normalized"]["2008"] = v_["eps_normalized"]["2007"]
    for p_ in facts["prints"]:
        if p_.get("fy_actual", {}).get("fy") == 2008:
            p_["fy_actual"]["eps_normalized"] = 7.79
        if p_.get("fy_actual", {}).get("fy") == 2009:
            p_["fy_actual"]["restates"] = {}
    vintages = [v for v in facts["history_vintages"]""")]
NORET = [('    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}\n', '''    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    if dists:
        eps_hist[2012] -= 0.41
''')]
SPLIT = [('if d < x["effective"] else hlc)', 'if False else hlc)')]
FWD = '    fwd = [latest["sales_pct"]] * 2\n'
V["2009 back in at a derived $0.03, from the FY2010 10-K"] = (vint(in09), engine0, None)
V["history and window from 2010 once three years follow the loss (FY2012 10-K on)"] = (vint(start(2010, "FY12")), engine0, None)
V["2008 at the $5.42 of the Q4 2008 release"] = (vint(put("FY09", y2008=5.42), eps08), engine0, None)
V["2007's $7.79 in place of 2008's figure"] = (facts0, engine0, NO08)
V["GAAP for 2003 to 2007 as the 10-K in force recasts it"] = (vint(gaap), engine0, None)
V["2012 at a derived $5.59, before the impairments and severance"] = (vint(put("FY12", y2012=5.59), eps12), engine0, None)
V["history and window from 2003 (2000 to 2002 out)"] = (vint(start(2003)), engine0, None)
V["the distribution read as a split (Yahoo's factor kept)"] = (facts0, engine0, SPLIT)
V["2012's EPS less the retail segment's income ($0.41, derived) once distributed"] = (facts0, engine0, NORET)
V["BASE on the latest quarter's throughput volume growth"] = (facts0, engine0, [(FWD, '    fwd = [latest["throughput_pct"]] * 2\n')])
V["no net share change in BASE"] = (facts0, engine0.replace("BUYBACK           = _cagr(", "BUYBACK           = 0 * _cagr("), None)
V["a five-year P/E window"] = (facts0, engine0, [("if d > minus_years(as_of, 10) and", "if d > minus_years(as_of, 5) and")])
V["pre-tax margins before the impairments and severance of 2012"] = (margins(copy.deepcopy(facts0)), engine0, None)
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
