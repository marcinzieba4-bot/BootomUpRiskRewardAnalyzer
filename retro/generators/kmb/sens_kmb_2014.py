#!/usr/bin/env python3
"""How far each KMB 2014-2017 judgement call moves the classes: rebuild the 208 dates with one encoding changed (into a scratch folder)
and classify offline with retro_tool's own classifier. No outcome is read. The variants run in four processes.

    python3 retro/generators/kmb/sens_kmb_2014.py <scratch-out>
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
dates = B.weekly_dates("2014-01-06", "2017-12-31", sorted(raw), F0["prints"])
assert len(dates) == 208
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


LATE = [v for v in F0["history_vintages"] if v["published"] >= "2014-11-05"]
GAAP = {y: e for v in F0["history_vintages"] for y, e in v["eps_gaap"].items()}      # the latest vintage's: continuing operations from 2010
OLDG = {y: e for v in F0["history_vintages"] if v not in LATE for y, e in v["eps_gaap"].items()}


def eps_vint(f, m, late):
    """The history's EPS replaced only in the vintages from the recast of 2014-11-05 on (late) or in those before it."""
    for v in f["history_vintages"]:
        if (v["published"] >= "2014-11-05") == late:
            v["eps_normalized"].update({y: e for y, e in m.items() if y in v["eps_normalized"]})
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and (p["published"] >= "2014-11-05") == late and str(a["fy"]) in m:
            a["eps"] = m[str(a["fy"])]


def reported(f, years=lambda y: True):
    eps_vint(f, {y: e for y, e in OLDG.items() if years(y)}, False)
    eps_vint(f, {y: e for y, e in GAAP.items() if years(y)}, True)


adj = lambda g: g["kind"] == "eps" and g["basis"] != "reported" and g["fy"] > 2013
V_("EPS as reported in every history year (guides as published)", reported)
V_("EPS as reported in every history year, no adjusted EPS guide", lambda f: (reported(f), drop(f, adj)))
V_("EPS as reported in 2013-2016 only (guides as published)", lambda f: reported(f, lambda y: y >= "2013"))
V_("from the recast, 2010-2012 as reported from continuing operations ($4.11, $3.52, $3.91)",
   lambda f: eps_vint(f, {"2010": 4.11, "2011": 3.52, "2012": 3.91}, True))
V_("from the recast, 2010-2012 adjusted less the discontinued part, derived ($4.34, $4.33, $4.74)",
   lambda f: eps_vint(f, {"2010": 4.34, "2011": 4.33, "2012": 4.74}, True))
V_("2013 with the health care business ($5.77) in every vintage", lambda f: eps_vint(f, {"2013": 5.77}, True))
V_("the total FY2014 range ($5.93-6.03) after the spin-off", lambda f: drop(f, lambda g: g.get("basis") == "continuing"))
V_("the recast 8-K not read (no vintage of 2014-11-05, the total FY2014 range)",
   lambda f: (f.update(history_vintages=[v for v in f["history_vintages"] if v["published"] != "2014-11-05"]), drop(f, lambda g: g.get("basis") == "continuing")))
V_("2009 without its severance costs, derived ($4.74)", lambda f: eps_all(f, {"2009": 4.74}))
V_("no EPS guide: the last full year's EPS", lambda f: drop(f, lambda g: g["kind"] == "eps" and g["fy"] > 2013))


def words(f):
    """The guides restated in words, read as numbers: organic sales at the low end (3%) in 2016, similar or up slightly (0-1%) in 2017,
    earnings per share at the low end ($6.20) in 2017."""
    for g in f["guides"]:
        if g["kind"] == "fy_org_words" and g["fy"] > 2013:
            g.update(kind="fy_org", org_pct=[3, 3] if g["fy"] == 2016 else [0, 1])
            del g["why"]
        if g["kind"] == "eps" and "low end" in g.get("note", "") and g["fy"] == 2017:
            g["eps_guide"] = [6.2, 6.2]


V_("the guides' words read as numbers (organic 3% in 2016, 0-1% in 2017; EPS $6.20 in 2017)", words)
V_("BASE on the latest quarter's organic growth throughout", lambda f: drop(f, lambda g: g["kind"] == "fy_org"))
V_("BASE on the net sales range of the year, currency in", lambda f: [drop(f, lambda g: g["kind"] == "fy_org")]
   + [g.update(for_base="x") for g in f["guides"] if g["kind"] == "fy_sales"])


def regross(f, pick):
    for p in f["prints"]:
        x = pick(p)
        if x:
            r = p["raw"]
            r["gross_m"], r["gross_prior_m"] = x
            mg = lambda a, b: round(a / b * 100 + 0.0, 2)
            p["gm"] = mg(x[0], r["sales_m"])
            p["gm_bp"] = round((p["gm"] - mg(x[1], r["sales_prior_m"])) * 100, 1)


import re  # noqa: E402


def gross_reported(p):
    """(this quarter's, the year-ago quarter's) gross profit as reported, from the release's income statement row."""
    n = [float(x.replace(",", "")) for x in re.findall(r"\| ([\d,]+)(?= \|)", p["rows"]["gross"].split(" // ")[0] + " |")[:2]]
    assert n[0] == p["raw"].get("gross_reported_m", p["raw"]["gross_m"]), p["quarter"]
    return n


V_("the gross margin as reported throughout", lambda f: regross(f, lambda p: gross_reported(p) if p["published"] > "2013-12-31" else None))


def org(f):
    for p in f["prints"]:
        if p["raw"].pop("acq_exit", None):
            p["org_pct"] = round(p["raw"]["table_total"] - p["raw"]["currency"], 1)


V_("organic growth net of currency alone (restructuring volume in)", org)
SAID = {"Q4 2013": 5, "Q1 2014": 4, "Q2 2014": 5, "Q3 2014": 4, "Q4 2014": 3, "Q1 2015": 5, "Q2 2015": 4, "Q3 2015": 5, "Q4 2015": 5, "Q1 2016": 2,
        "Q2 2016": 3, "Q3 2016": 0, "Q4 2016": 1, "Q1 2017": -1, "Q2 2017": -1, "Q3 2017": 0}


def said(f):
    """Organic growth as the release's words round it: the currency points moved by the difference."""
    for p in f["prints"]:
        if p["quarter"] in SAID:
            p["raw"]["currency"] = round(p["raw"]["table_total"] - p["raw"].get("acq_exit", 0.0) - SAID[p["quarter"]], 1)
            p["org_pct"] = round(p["raw"]["table_total"] - p["raw"]["currency"] - p["raw"].get("acq_exit", 0.0) + 0.0, 1)


V_("organic growth as the releases' words round it", said)
D = "    before = lambda d: math.prod(x[\"yahoo_factor\"] for x in dists if d < x[\"effective\"])\n"
V["the health care spin-off read as a split (Yahoo's adjusted prices)"] = (F0, E0, patched(D, "    before = lambda d: 1.0\n"))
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
