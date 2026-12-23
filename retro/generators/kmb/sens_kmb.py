#!/usr/bin/env python3
"""How far each KMB 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (into a scratch folder)
and classify offline with retro_tool's own classifier. No outcome is read. The variants run in four processes.

    python3 retro/generators/kmb/sens_kmb.py <scratch-out>
"""
import contextlib, copy, io, json, multiprocessing as mp, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_kmb as B  # noqa: E402
import retro_tool as T  # noqa: E402
F0 = json.load(open(B.FACTS, encoding="utf-8"))
E0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series("KMB"), B.load_series("^GSPC")
dates = B.weekly_dates("2008-01-01", "2009-12-31", sorted(raw), F0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()


def patched(old, new):
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_kmb_variant")
    m.__file__ = B.__file__
    exec(compile(src.replace(old, new), B.__file__, "exec"), m.__dict__)
    return m


def classify(item):
    tag, (facts, engine, mod) = item
    out = os.path.join(OUT, tag)
    shutil.rmtree(out, ignore_errors=True)
    res = {}
    for d in dates:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            mod.build(d, facts, raw, spx, engine, out)
            buf.seek(0), buf.truncate()
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    shutil.rmtree(out)
    return res


V = {"main": (F0, E0, B)}


def V_(name, fn):
    f = copy.deepcopy(F0)
    fn(f)
    V[name] = (f, E0, B)


def eps_all(f, m):
    for v in f["history_vintages"]:
        v["eps_normalized"].update({y: e for y, e in m.items() if y in v["eps_normalized"]})
    for p in f["prints"]:
        if "fy_actual" in p and str(p["fy_actual"]["fy"]) in m:
            p["fy_actual"]["eps"] = m[str(p["fy_actual"]["fy"])]


def drop(f, test):
    f["guides"] = [g for g in f["guides"] if not test(g)]


GAAP = {y: e for v in F0["history_vintages"] for y, e in v["eps_gaap"].items()}
V_("EPS as reported in every history year (guides as published)", lambda f: eps_all(f, GAAP))
V_("EPS as reported in every history year, no EPS guide (every 2007-2008 range is adjusted)",
   lambda f: (eps_all(f, GAAP), drop(f, lambda g: g["kind"] == "eps" and g["basis"] == "adjusted")))
V_("EPS as reported in 2005-2008 only", lambda f: eps_all(f, {y: e for y, e in GAAP.items() if y >= "2005"}))
V_("2000 and 2001 at the company's $3.32 and $3.27 (another basis)", lambda f: eps_all(f, {"2000": 3.32, "2001": 3.27}))
V_("no EPS guide: the last full year's EPS", lambda f: drop(f, lambda g: g["kind"] == "eps"))
V_("the 8-K of 2008-07-14 unread until the Q2 2008 release", lambda f: drop(f, lambda g: g["doc"] == "8-K of 2008-07-14" and g["kind"] == "eps"))
V_("BASE on the latest quarter's organic growth throughout", lambda f: drop(f, lambda g: g["kind"] == "fy_org" or "for_base" in g))
V_("BASE on the net sales range of the year, currency in", lambda f: [drop(f, lambda g: g["kind"] == "fy_org")]
   + [g.update(for_base="x") for g in f["guides"] if g["kind"] == "fy_sales"])
V_("the FY2009 words read as +1-3% until the Q1 2009 print", lambda f: f["guides"].insert(
    next(i for i, g in enumerate(f["guides"]) if g["published"] > "2009-01-26"), {"kind": "fy_org", "fy": 2009, "published": "2009-01-26", "source": F0["prints"][6]["source"], "doc": "x", "quote": "x", "org_pct": [1, 3]}))
W = '    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]\n'
V["a five-year P/E window"] = (F0, E0, patched(W, W.replace("10)", "5)")))
for lab, k in (("BEAR", 0), ("XBULL", 3)):
    i0, i1 = E0.index("\nSIGNALS = [\n"), E0.index('THEME_SIGNAL_NAME, "/4"')
    blk = E0[i0:i1]
    for key, s in (('_f(LATEST["org_pct"])', "org"), ('_f(LATEST["vol_pct"])', "vol"), ('_f(LATEST["sales_pct"])', "sales"), ('_f(LATEST["gm_bp"])', "gross_margin"),
                   ('round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else _f(LATEST["opm_bp"])', "op_margin")):
        assert blk.count(key) == 1, key
        blk = blk.replace(key, str(float(B.ENGINE_THRESHOLDS[s][k])))
    V[f"every data signal at its {lab} value"] = (F0, E0[:i0] + blk + E0[i1:], B)


def run(i):
    return classify((f"v{i}", list(V.values())[i]))


with mp.get_context("fork").Pool(4) as pool:
    res = dict(zip(V, pool.map(run, range(len(V)), chunksize=1)))
base = res.pop("main")
cnt = {}
for d in dates:
    cnt[base[d]] = cnt.get(base[d], 0) + 1
print("main:", cnt)
for name, r in res.items():
    ch = [d for d in dates if base[d][0] != r[d][0]]
    mv = {}
    for d in ch:
        k = f"{base[d][0]}->{r[d][0]}"
        mv[k] = mv.get(k, 0) + 1
    print(f"{name}: {len(ch)} classes {mv} {(ch[0], ch[-1]) if ch else ''}, {sum(base[d][1] != r[d][1] for d in dates)} tiers")
