#!/usr/bin/env python3
"""How far each PPG 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (into a scratch
folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/ppg/sens_ppg.py <scratch-out> [--jobs 4]
"""
import contextlib
import copy
import io
import json
import multiprocessing as mp
import os
import runpy
import shutil
import sys
import types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
JOBS = int(sys.argv[sys.argv.index("--jobs") + 1]) if "--jobs" in sys.argv else 4
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_ppg as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("PPG"), load_series("^GSPC")
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()


def variant_module(*edits):
    """A copy of build_ppg with passages of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in edits:
        assert src.count(old) == 1, (src.count(old), old)
        src = src.replace(old, new)
    m = types.ModuleType("build_ppg_variant")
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
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    shutil.rmtree(out, ignore_errors=True)
    return res


def each_eps(f, fn):
    """Apply fn(year, eps, published) to every annual EPS of the sheet: vintages, Q4 prints and the recast of 2006."""
    for v in f["history_vintages"]:
        for y in list(v["eps_normalized"]):
            v["eps_normalized"][y] = fn(y, v["eps_normalized"][y], v["published"])
    for r in f["history_restatements"]:
        for y in list(r["eps_normalized"]):
            r["eps_normalized"][y] = fn(y, r["eps_normalized"][y], r["published"])
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a:
            a["eps_normalized"] = fn(str(a["fy"]), a["eps_normalized"], p["published"])
            a["restates_eps"] = {y: fn(y, e, p["published"]) for y, e in a["restates_eps"].items()}


GAAP = {"1998": 4.48, "1999": 3.23, "2000": 3.57, "2001": 2.29}
ORGANIC = {q: {x["quarter"]: x for x in facts0["fx_effects"]}[q]["total_pct"] - o for q, o in     # the 10-Qs' other points: currency,
           {"Q3 2007": 8.0, "Q1 2008": 36.0, "Q2 2008": 37.0, "Q3 2008": 32.0, "Q1 2009": -13.0,   # acquisitions and the divested
            "Q2 2009": -12.0, "Q3 2009": -8.5}.items()}                                            # automotive glass sales


def variants():
    V = {}
    # 1. 2002 excluded as a loss (its figure excluding charges unread): the history and the window start after it
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
            v[k] = {y: x for y, x in v[k].items() if y > "2002"}
        v["pe_window_start"] = "2003-01-01"
    V["2002 excluded as a loss: history and window from 2003"] = (f, engine0, B)
    # 2. GAAP in 1998-2001, 2002 still at the company's $2.80 (its GAAP is a loss)
    f = copy.deepcopy(facts0)
    each_eps(f, lambda y, e, pub: GAAP.get(y, e))
    V["GAAP EPS in 1998-2001"] = (f, engine0, B)
    # 3. the releases' adjusted EPS from continuing operations for 2006 (Q4 2007 release), 2007 and 2008 too
    f = copy.deepcopy(facts0)

    def adj(y, e, pub):
        if y == "2006" and pub >= "2008-01-17":
            return 4.80
        if y == "2007":
            return 5.34 if pub >= "2009-01-16" else 5.03
        return 4.59 if y == "2008" else e
    each_eps(f, adj)
    V["the releases' adjusted EPS for 2006-2008"] = (f, engine0, B)
    # 4. 2006 left at its total-company $4.27 on the first two dates (the 8-K of 2007-11-02 unread)
    f = copy.deepcopy(facts0)
    f["history_restatements"] = []
    V["the 8-K's recast of 2006 unread"] = (f, engine0, B)
    # 5. BASE on net sales growth as reported throughout
    f = copy.deepcopy(facts0)
    f["fx_effects"] = []
    V["BASE on net sales growth as reported"] = (f, engine0, B)
    # 6. BASE on volume and price alone from each 10-Q's date (without currency, acquisitions and the divested business)
    f = copy.deepcopy(facts0)
    by = {p["quarter"]: p for p in f["prints"]}
    for x in f["fx_effects"]:
        if x["quarter"] in ORGANIC:
            x["fx_pct"] = round(by[x["quarter"]]["sales_pct"] - ORGANIC[x["quarter"]], 1)
    V["BASE on volume and price alone from each 10-Q"] = (f, engine0, B)
    # 7. a five-year P/E window
    V["a five-year P/E window"] = (facts0, engine0, [('    window = [d for d in days if d > minus_years(as_of, 10)',
                                                     '    window = [d for d in days if d > minus_years(as_of, 5)')])
    # 8. the pre-tax margin's rule T with the asbestos charge of 2002 ($755 million, its own line) added back
    rt = copy.deepcopy(facts0["rule_t"]["pretax_margin"])
    for y, k in (("2002", 1), ("2003", 0)):
        rt["raw"][y]["pretax_m"][k] += 755.0
        rt["values"][y] = B.rule_t_value("pretax_margin", rt["raw"][y])
    v = sorted(rt["values"].values())
    med = (v[4] + v[5]) / 2
    r10 = lambda x: B.math.floor(x / 10 + 0.5) * 10
    th = (r10(2 * v[0] - med), r10(v[0]), r10(med), r10(v[-1]))
    rt["thresholds"] = dict(zip(("BEAR", "BASE", "BULL", "XBULL"), th))
    f = copy.deepcopy(facts0)
    f["rule_t"]["pretax_margin"] = rt
    e = engine0.replace("-1620.0, -850.0, -80.0, 1000.0", ", ".join(f"{x:.1f}" for x in th))
    assert e != engine0
    V[f"pre-tax margin thresholds without the 2002 asbestos charge {th}"] = (f, e, [('"pretax_margin": (-1620, -850, -80, 1000)}',
                                                                                     f'"pretax_margin": {th}}}')])
    # 9./10. every data signal at its BEAR or XBULL value
    keys = ('_f(LATEST["coat_pct"])', 'float(LATEST["gross_margin_bp"])', 'float(LATEST["sales_pct"])', '_f(LATEST["chem_pct"])',
            'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["pretax_margin_bp"])')
    for lab, vals in (("BEAR", ("-19.0", "-220.0", "-16.0", "-18.0", "-1620.0")), ("XBULL", ("17.0", "50.0", "9.0", "18.0", "1000.0"))):
        i0, i1 = engine0.index("SIGNALS = ["), engine0.index('(THEME_SIGNAL_NAME, "/4"')
        blk = engine0[i0:i1]
        for key, val in zip(keys, vals):
            assert key in blk, key
            blk = blk.replace(key, val)
        V[f"every data signal at its {lab} value"] = (facts0, engine0[:i0] + blk + engine0[i1:], B)
    return V


def job(name):
    if name == "main":
        return name, classify_all(facts0, engine0, "main")
    f, e, m = variants()[name]
    return name, classify_all(f, e, "v%d" % list(variants()).index(name), variant_module(*m) if isinstance(m, list) else m)


if __name__ == "__main__":
    with mp.Pool(JOBS) as pool:
        res = dict(pool.imap(job, ["main", *variants()]))
    base = res.pop("main")
    cnt = lambda k: {s: sum(x[k] == s for x in base.values()) for s in sorted({x[k] for x in base.values()})}
    print("main:", cnt(0), cnt(1))
    for name, r in res.items():
        ch = [d for d in dates if r[d][0] != base[d][0]]
        mv = {}
        for d in ch:
            k = f"{base[d][0]}->{r[d][0]}"
            mv[k] = mv.get(k, 0) + 1
        print(f"{name}: {len(ch)} classes, {sum(r[d][1] != base[d][1] for d in dates)} tiers {mv} {(ch[0], ch[-1]) if ch else ''}")
