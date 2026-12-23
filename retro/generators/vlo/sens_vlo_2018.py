#!/usr/bin/env python3
"""How far each VLO 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read. Four processes, about a minute.

    python3 retro/generators/vlo/sens_vlo_2018.py <scratch-out>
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
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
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
    """The fact sheet with fn applied to every vintage from the FY2016 10-K on (in force until 2018-02-28) and q4 to every Q4 print of the range."""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        if v["published"] >= "2017-01-01":
            fn(v)
    for p in f["prints"]:
        if q4 and p.get("fy_actual") and p["published"] >= "2018-01-01":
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


GAAP = {2013: 4.96, 2014: 6.97, 2015: 7.99, 2016: 4.94, 2017: 9.16, 2018: 7.29, 2019: 5.84}


def gaap(a):
    if a["fy"] in GAAP:                           # 2020 is a loss either way
        a["eps_normalized"] = GAAP[a["fy"]]
    if a.get("restates"):
        a["restates"] = {"2018": 7.29}


def in09(v):
    """2009 in at $0.03: its $273M loss (Q4 2010 release) before the $151M of asset impairments and the $140M accrual for Aruba, over 541M shares"""
    if "2009" in v["revenue_usd_b"]:
        v["eps_normalized"] = dict(sorted({**v["eps_normalized"], "2009": 0.03}.items()))
        v["eps_published"]["2009"] = "2011-01-26"
        v["eps_excluded"] = {y: x for y, x in v["eps_excluded"].items() if y != "2009"}


def no_recast(v):
    """2010 to 2012 as reported before the Aruba refinery left continuing operations"""
    v["eps_normalized"].update({y: e for y, e in {"2010": 1.62, "2011": 3.69, "2012": 3.75}.items() if y in v["eps_normalized"]})


def reprint(f):
    """Pre-tax margins without the inventory items of 2020 (write-down, its reversal, the LIFO charge) and the blender's tax credit of Q4 2019, in the quarter and
    in the year-ago quarter a year later"""
    add = {"Q4 2019": -449, "Q1 2020": 2542, "Q2 2020": -2248, "Q3 2020": -313 + 326, "Q4 2020": -104}
    for p in f["prints"]:
        r = p["raw"]
        if p["published"] >= "2018-01-01":
            q, y = p["quarter"].split()
            r["pretax_m"] += add.get(p["quarter"], 0)
            r["pretax_prior_m"] += add.get(f"{q} {int(y) - 1}", 0)
            m, m0 = r["pretax_m"] / r["rev_m"] * 100, r["pretax_prior_m"] / r["rev_prior_m"] * 100
            p.update(pretax_margin=round(m, 2), pretax_margin_bp=round((m - m0) * 100, 1))
    return f


V = {}
SPLIT = [('if d < x["effective"] else hlc)', 'if False else hlc)')]
FWD = '    fwd = [latest["sales_pct"]] * 2\n'
KEEP20 = [("    window = [d for d in window if fy(d) not in excluded]\n", "    eps = {**eps, 2020: 5.70} if 2020 in excluded else eps\n    window = [d for d in window if fy(d) not in excluded or fy(d) == 2020]\n")]
NO19 = [("    eps_now = eps_hist[last_fy]\n", "    eps_now = eps_hist[last_fy] if 2020 not in excluded else eps_hist[2018]\n")]
TWO = [(FWD, """    ago = next((x for x in facts["prints"] if x["q"] == latest["q"] and x["fy"] == latest["fy"] - 1), None)
    fwd = [((1 + latest["sales_pct"] / 100) * (1 + ago["sales_pct"] / 100)) ** 0.5 * 100 - 100] * 2
""")]
V["GAAP for 2013 to 2019 ($9.16, $7.29 and $5.84 for the last three)"] = (vint(put({str(y): e for y, e in GAAP.items()}), gaap), engine0, None)
V["2017 alone at GAAP $9.16, the tax benefit in"] = (vint(put({"2017": 9.16}), lambda a: a.update(eps_normalized=9.16) if a["fy"] == 2017 else None), engine0, None)
V["2018 at the $7.37 of the Q4 2018 release throughout"] = (vint(put({"2018": 7.37}), lambda a: a.update(restates={"2018": 7.37}) if a["fy"] == 2019 else None), engine0, None)
V["2020 out, its days kept in the window on 2019's $5.70"] = (facts0, engine0, KEEP20)
V["2018's $7.55 as current EPS in place of 2019's $5.70 once 2020 is out"] = (facts0, engine0, NO19)
V["2009 back in at a derived $0.03, until the FY2019 10-K"] = (vint(in09), engine0, None)
V["2010 to 2012 as first reported, with the Aruba refinery"] = (vint(no_recast), engine0, None)
V["history and window from 2010 (2008 out)"] = (vint(start(2010)), engine0, None)
V["history and window from 2014 (every year with retail out)"] = (vint(start(2014)), engine0, None)
V["the distribution read as a split (Yahoo's factor kept)"] = (facts0, engine0, SPLIT)
V["BASE on the latest quarter's throughput volume growth"] = (facts0, engine0, [(FWD, '    fwd = [latest["throughput_pct"]] * 2\n')])
V["BASE on the yearly rate of the latest quarter's revenue over two years"] = (facts0, engine0, TWO)
V["no net share change in BASE"] = (facts0, engine0.replace("BUYBACK           = _cagr(", "BUYBACK           = 0 * _cagr("), None)
V["a five-year P/E window"] = (facts0, engine0, [("if d > minus_years(as_of, 10) and", "if d > minus_years(as_of, 5) and")])
V["pre-tax margins without the inventory items of 2020 and the tax credit of Q4 2019"] = (reprint(copy.deepcopy(facts0)), engine0, None)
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
