#!/usr/bin/env python3
"""How far each CL 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/cl/sens_cl_2018.py <scratch-out>
"""
from multiprocessing import Pool
import contextlib, copy, functools, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_cl as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
T.chart, T.load_taxonomy = functools.lru_cache(None)(T.chart), functools.lru_cache(None)(T.load_taxonomy)      # read once per process
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("CL"), load_series("^GSPC")
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


BASECHECK = next(ln for ln in open(B.__file__, encoding="utf-8").read().splitlines(True) if "the growth range must sit on" in ln)
FREE = True


def variant_module(old, new):
    """A copy of build_cl with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    src = src.replace(BASECHECK, "        pass\n") if FREE else src      # a year's EPS moved away from the range's own base
    assert src.count(old) == 1, old
    m = types.ModuleType("build_cl_variant")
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
json.dump(base, open(os.path.join(OUT, "main_cl_2018.json"), "w"), indent=0)
V = {}
GAAP = {"2004": 2.33, "2005": 2.43, "2006": 2.46, "2007": 3.20, "2008": 3.66, "2010": 4.31, "2011": 4.94, "2012": 5.15,
        "2013": 2.38, "2014": 2.36, "2015": 1.52, "2016": 2.72,
        "2017": 2.28, "2018": 2.75, "2019": 2.75, "2020": 3.14}      # to 2012 on the share basis before the 2013 split, as published


def swap(table):
    """The fact sheet with some years' EPS replaced in every vintage and Q4 print (each on the share basis it was published on)."""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        for y, e in table.items():
            if y in v["eps_normalized"]:
                v["eps_normalized"][y] = e
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a:
            a["eps_normalized"] = table.get(str(a["fy"]), a["eps_normalized"])
            if "prior_eps" in a:
                a["prior_eps"].update(was=f["history_vintages"][0]["eps_normalized"]["2006"], eps=table.get("2006", a["prior_eps"]["eps"]))
    return f


NOP = ("SYMBOL = \"CL\"\n", "SYMBOL = \"CL\"\n")
V["GAAP EPS for 2008-2020 (the 2018 and 2020 ranges still on $2.87 and $2.83)"] = (swap(GAAP), engine0, NOP)
V["2017 alone at GAAP ($2.28, with the tax charge)"] = (swap({"2017": 2.28}), engine0, NOP)
V["the EPS growth ranges of 2018 and 2020 ignored (the last full year's EPS stands)"] = (facts0, engine0, ('    ge = gw if gw and "eps_guide" in gw else None\n', '    ge = None\n'))
f_ = copy.deepcopy(facts0)
for p_ in f_["prints"]:                          # the acquisitions out of the volume
    if p_["published"] >= "2018-01-01":
        p_["volume_pct"] = p_["raw"]["volume_pct"] = p_["raw"]["organic_volume_pct"]
V["the volume signal without the acquisitions"] = (f_, engine0, None)
f_ = copy.deepcopy(facts0)
for p_ in f_["prints"]:                          # 2018's year-ago operating profit on the basis its own release printed
    if p_["published"] >= "2018-01-01" and p_["fy"] == 2018:
        o_ = next(x for x in f_["prints"] if x["quarter"] == f"{p_['quarter'][:2]} 2017")
        p_["raw"]["ex_oi_prior_m"] = o_["raw"]["ex_oi_m"]
        m_ = lambda a_, b_: round(a_ / b_ * 100, 2)
        p_["op_margin_bp"] = round((p_["op_margin"] - m_(p_["raw"]["ex_oi_prior_m"], p_["raw"]["ex_rev_prior_m"])) * 100 + 0.0, 1)
V["2018's margin change against the year-ago figure before the pension reclassification"] = (f_, engine0, None)
f_ = copy.deepcopy(facts0)
for g_ in f_["guides"]:
    g_.pop("organic_guide", None)
    g_.pop("sales_guide", None)
V["the organic ranges ignored (BASE on the latest quarter throughout)"] = (f_, engine0, None)
f_ = copy.deepcopy(facts0)
for g_ in f_["guides"]:
    g_.pop("withdrawn", None)
V["the 2020 withdrawal ignored (3-5% stands to 2021-01-22)"] = (f_, engine0, None)
f_ = copy.deepcopy(facts0)
for g_ in f_["guides"]:
    if g_["doc"] == "Q2 2019 release":
        g_["organic_guide"] = [3, 4]
    if g_["doc"] in ("Q1 2018 release", "Q2 2018 release", "Q3 2018 release"):
        g_["organic_guide"] = [1, 3]
    if g_["doc"] == "Q4 2017 release":
        g_["organic_guide"] = [2, 4]
    if g_["doc"] == "Q3 2020 release":
        g_["organic_guide"] = [6, 6]
V["the organic words read as numbers (2018: 3%, then 2%; Q2 2019: 3-4%; Q3 2020: 6%)"] = (f_, engine0, None)
OLD = '    fwd = [latest["organic_pct"]] * 2\n'
# "low double-digit" 11%, "mid-single-digit" 5% and -5%, "low to mid-single-digit" 3%, "mid to high-single-digit" 6.5% and its lower end 5%
V["the EPS words read as numbers (2018: +11%, +5%; 2019: -5%; 2020: +3%; 2021: +6.5%, +5%)"] = (facts0, engine0, (
    '    eps_label = f"{fy_e}: no EPS',
    '    if gw and not ge:\n        eps_now = round(eps_now * {"Q4 2017": 1.11, "Q1 2018": 1.11, "Q2 2018": 1.05, "Q4 2018": 0.95, "Q1 2019": 0.95, "Q2 2019": 0.95, '
    '"Q3 2019": 0.95, "Q4 2019": 1.03, "Q4 2020": 1.065, "Q1 2021": 1.065, "Q2 2021": 1.05, "Q3 2021": 1.05}.get(gw["doc"][:7], 1.0), 4)\n    eps_label = f"{fy_e}: no EPS'))
W = '    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]\n'
V["a five-year P/E window"] = (facts0, engine0, (W, W.replace("as_of, 10", "as_of, 5")))
V["a seven-year P/E window"] = (facts0, engine0, (W, W.replace("as_of, 10", "as_of, 7")))
for lab, vals in (("BEAR", ("2.0", "2.0", "-6.0", "-340.0", "-60.0")), ("XBULL", ("9.0", "7.0", "8.0", "170.0", "160.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["organic_pct"])', '_f(LATEST["volume_pct"])', '_f(LATEST["sales_pct"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else _f(LATEST["op_margin_bp"])',
                         '_f(LATEST["gross_margin_bp"])'), vals):
        assert blk.count(key) == 1, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], None)


def run(name):
    f, e, edit = V[name]
    r = classify_all(f, e, "v" + str(list(V).index(name)), variant_module(*edit) if edit else B)
    return diff(base, r)


with Pool(4) as pool:
    for name, (c, t, mv, span) in zip(V, pool.imap(run, V)):
        print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
