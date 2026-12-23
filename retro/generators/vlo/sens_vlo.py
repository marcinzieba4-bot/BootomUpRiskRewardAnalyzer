#!/usr/bin/env python3
"""How far each VLO 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read. Variants run in parallel processes.

    python3 retro/generators/vlo/sens_vlo.py <scratch-out>
"""
import contextlib, copy, io, json, multiprocessing, os, re, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_vlo as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("VLO"), load_series("^GSPC")
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_vlo with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_vlo_variant")
    m.__file__ = B.__file__
    exec(compile(src.replace(old, new), B.__file__, "exec"), m.__dict__)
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


base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers)
json.dump(base, open(os.path.join(OUT, "main_vlo.json"), "w"), indent=0)
V = {}
def vint(fn, q4=None):
    """the fact sheet with fn applied to every vintage's EPS (as published) and q4 to every Q4 print's full-year actuals"""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        fn(v)
    for p in f["prints"]:
        if q4 and p.get("fy_actual"):
            q4(p["fy_actual"])
    return f


def put(**kv):
    kv = {y[1:]: e for y, e in kv.items()}
    return lambda v: v["eps_normalized"].update({y: e for y, e in kv.items() if y in v["eps_normalized"]})


def start(y0):
    def fn(v):
        for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
            v[k] = {y: x for y, x in v[k].items() if y >= str(y0)}
        v["pe_window_start"] = f"{y0}-01-01"
    return fn


def gaap(v):
    """GAAP 1999-2007 on each figure's own share basis; 1998's loss leaves the history and the window; 2008 stays at $5.42 (its GAAP is a loss)"""
    new = {"2003": 5.09, "2004": 6.53, "2005": 6.10 if v["fy_label"] == "FY06" else 5.90, "2006": 8.64 if v["fy_label"] == "FY06" else 8.36, "2007": 7.72}
    v["eps_normalized"].update({y: e for y, e in new.items() if y in v["eps_normalized"]})
    if "1998" in v["eps_normalized"]:
        start(1999)(v)


def gaap_q4(a):
    if a["fy"] == 2007:
        a["eps_normalized"], a["restates"] = 7.72, {"2006": 8.36}


NO08 = ('    vintages = [v for v in facts["history_vintages"]', """    for v_ in facts["history_vintages"]:            # variant: 2008 out, 2007's EPS stands for its days and after
        if "2008" in v_["eps_normalized"]:
            v_["eps_normalized"]["2008"] = v_["eps_normalized"]["2007"]
    for p_ in facts["prints"]:
        if p_.get("fy_actual", {}).get("fy") == 2008:
            p_["fy_actual"]["eps_normalized"] = 7.79
    vintages = [v for v in facts["history_vintages"]""")
V["GAAP in every year (1998's loss out, history from 1999; 2008 at $5.42)"] = (vint(gaap, gaap_q4), engine0, None)
V["2007's $7.79 for 2008 and after, in place of $5.42"] = (facts0, engine0, NO08)
V["1998 out: history and window from 1999"] = (vint(lambda v: start(1999)(v) if "1998" in v["eps_normalized"] else None), engine0, None)
V["history and window from 2000 (1998 and 1999 out)"] = (vint(start(2000)), engine0, None)
V["history and window from 2003 (2002 out too)"] = (vint(start(2003)), engine0, None)
V["the 2005 figure at GAAP without the Lima refinery ($5.90)"] = (vint(lambda v: v["eps_normalized"].update({"2005": 5.90}) if v["fy_label"] != "FY06" else None), engine0, None)
FWD = '    fwd = [latest["sales_pct"]] * 2\n'
V["BASE on the latest quarter's throughput volume growth"] = (facts0, engine0, (FWD, '    fwd = [latest["throughput_pct"]] * 2\n'))
V["no net share change in BASE (the mergers' shares left out)"] = (facts0, engine0.replace("BUYBACK           = _cagr(", "BUYBACK           = 0 * _cagr("), None)
V["a five-year P/E window"] = (facts0, engine0, ("if d > minus_years(as_of, 10) and", "if d > minus_years(as_of, 5) and"))


def nogw(f):
    p = next(x for x in f["prints"] if x["quarter"] == "Q4 2008")
    r = p["raw"]
    r["pretax_m"] += 4069
    m, m0 = r["pretax_m"] / r["rev_m"] * 100, r["pretax_prior_m"] / r["rev_prior_m"] * 100
    p.update(pretax_margin=round(m, 2), pretax_margin_bp=round((m - m0) * 100, 1))
    return f


def norest(f):
    for p in f["prints"]:
        p.pop("restated", None)
    return f


V["Q4 2008's pre-tax margin without the goodwill impairment"] = (nogw(copy.deepcopy(facts0)), engine0, None)
V["Q3 2009 as its release printed it"] = (norest(copy.deepcopy(facts0)), engine0, None)
for lab, k in (("BEAR", "BEAR"), ("XBULL", "XBULL")):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, f_ in (('float(LATEST["throughput_pct"])', "throughput"), ('float(LATEST["tmargin_pct"])', "tmargin"), ('float(LATEST["sales_pct"])', "revenue"),
                    ('float(LATEST["opex_pct"])', "opex"),
                    ('round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["pretax_margin_bp"])', "pretax_margin")):
        assert blk.count(key) == 1, key
        blk = blk.replace(key, str(float(facts0["rule_t"][f_]["thresholds"][k])))
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], None)


def one(i):
    name = list(V)[i]
    f, e, sub = V[name]
    c, t, mv, span = diff(base, classify_all(f, e, f"v{i}", variant_module(*sub) if sub else B))
    return f"{name}: {c} classes, {t} tiers {mv} {span or ''}"


if __name__ == "__main__":
    with multiprocessing.get_context("fork").Pool(4) as pool:
        for line in pool.imap(one, range(len(V))):
            print(line)
