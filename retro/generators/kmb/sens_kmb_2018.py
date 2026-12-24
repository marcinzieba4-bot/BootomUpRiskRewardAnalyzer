#!/usr/bin/env python3
"""How far each KMB 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (into a scratch folder)
and classify offline with retro_tool's own classifier. No outcome is read. The variants run in four processes.

    python3 retro/generators/kmb/sens_kmb_2018.py <scratch-out>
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
dates = B.weekly_dates("2018-01-01", "2021-12-31", sorted(raw), F0["prints"])
assert len(dates) == 209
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


GAAP = {y: e for v in F0["history_vintages"] for y, e in v["eps_gaap"].items()}      # the latest vintage's: continuing operations from 2010
NEW = lambda g: g["fy"] > 2017 and g["published"] > "2018"


def reported(f, years=lambda y: True):
    eps_all(f, {y: e for y, e in GAAP.items() if years(y)})


V_("EPS as reported in every history year (guides as published)", reported)
V_("EPS as reported in every history year, no adjusted EPS guide", lambda f: (reported(f), drop(f, lambda g: g["kind"] == "eps" and NEW(g))))
V_("EPS as reported in 2017-2020 only (guides as published)", lambda f: reported(f, lambda y: y >= "2017"))
V_("2010-2012 as reported from continuing operations ($4.11, $3.52, $3.91)", lambda f: eps_all(f, {"2010": 4.11, "2011": 3.52, "2012": 3.91}))
V_("2010-2012 adjusted less the discontinued part, derived ($4.34, $4.33, $4.74)", lambda f: eps_all(f, {"2010": 4.34, "2011": 4.33, "2012": 4.74}))
V_("the withdrawal of 2020-04-22 ignored (the January 2020 ranges stand)", lambda f: drop(f, lambda g: g["kind"] == "withdrawn"))
V_("the withdrawal voids the EPS range only (BASE keeps January's organic 2%)", lambda f: f["guides"].insert(
    [g["kind"] for g in f["guides"]].index("withdrawn") + 1, dict(next(g for g in f["guides"] if g["kind"] == "fy_org" and g["fy"] == 2020),
                                                                   published="2020-04-22")))
V_("the recast 8-K of 2018-02-22 not read", lambda f: f.update(history_vintages=[v for v in f["history_vintages"] if v["published"] != "2018-02-22"]))
V_("no EPS guide: the last full year's EPS", lambda f: drop(f, lambda g: g["kind"] == "eps" and NEW(g)))
V_("BASE on the latest quarter's organic growth throughout", lambda f: drop(f, lambda g: g["kind"] == "fy_org"))
V_("BASE on the net sales range of the year, currency and Softex in", lambda f: [drop(f, lambda g: g["kind"] == "fy_org")]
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


V_("the gross margin as reported throughout", lambda f: regross(f, lambda p: gross_reported(p) if p["published"] > "2017-12-31" else None))


def org(f):
    for p in f["prints"]:
        if p["raw"].pop("acq_exit", None):
            p["org_pct"] = round(p["raw"]["table_total"] - p["raw"]["currency"], 1)


V_("organic growth net of currency alone (acquired and exited sales in)", org)


def said(f):
    """Organic growth as the release's own column rounds it: the currency points moved by the difference."""
    for p in f["prints"]:
        if p["published"] > "2018":
            x = B_num(p["rows"]["change"])
            p["raw"]["currency"] = round(p["raw"]["table_total"] - p["raw"].get("acq_exit", 0.0) - x, 1)
            p["org_pct"] = round(p["raw"]["table_total"] - p["raw"]["currency"] - p["raw"].get("acq_exit", 0.0) + 0.0, 1)


def B_num(row):
    c = row.split(" | ")[-1].strip()
    return 0.0 if c == "—" else -float(c.strip("()")) if c.startswith("(") else float(c)


V_("organic growth as the releases' own column rounds it", said)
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
