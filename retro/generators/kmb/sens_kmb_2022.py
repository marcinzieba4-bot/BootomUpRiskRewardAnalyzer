#!/usr/bin/env python3
"""How far each KMB 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (into a scratch folder)
and classify offline with retro_tool's own classifier. No outcome is read. The variants run in four processes.

    python3 retro/generators/kmb/sens_kmb_2022.py <scratch-out> [K/N]      # K/N: every Nth variant from the Kth
"""
import contextlib, copy, io, json, multiprocessing as mp, os, pickle, re, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_kmb as B  # noqa: E402
import retro_tool as T  # noqa: E402
F0 = json.load(open(B.FACTS, encoding="utf-8"))
E0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series("KMB"), B.load_series("^GSPC")
dates = B.weekly_dates("2022-01-03", "2026-12-18", sorted(raw), F0["prints"])
assert len(dates) == 259
raw, spx = ({d: v for d, v in x.items() if d > "2011"} for x in (raw, spx))      # the ten-year window and more
B.copy = types.SimpleNamespace(deepcopy=lambda x: pickle.loads(pickle.dumps(x)))      # the same copy of plain data, faster
_chart = T.chart("KMB")
T.chart = B.retro_tool.chart = lambda *a, **k: _chart
tax = T.load_taxonomy()


def patched(old, new):
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_kmb_variant")
    m.__file__ = B.__file__
    exec(compile(src.replace(old, new), B.__file__, "exec"), m.__dict__)
    m.copy = B.copy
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
    for g in f["guides"]:                   # the converted ranges stand as numbers, so a variant may change the year they were applied to
        g.pop("eps_growth", None), g.pop("growth_base", None)
    fn(f)
    V[name] = (f, E0, B)


def eps_all(f, m, test=lambda v: True):
    for v in f["history_vintages"]:
        if test(v):
            v["eps_normalized"].update({y: e for y, e in m.items() if y in v["eps_normalized"]})
    for p in f["prints"]:
        if "fy_actual" in p and str(p["fy_actual"]["fy"]) in m and test(p):
            p["fy_actual"]["eps"] = m[str(p["fy_actual"]["fy"])]


def drop(f, test):
    f["guides"] = [g for g in f["guides"] if not test(g)]


NEW = lambda g: g["fy"] > 2021 and g["published"] > "2022"


def reported(f, years=lambda y: True):
    for v in f["history_vintages"]:
        v["eps_normalized"].update({y: e for y, e in v["eps_gaap"].items() if years(y)})
    for p in f["prints"]:
        if "fy_actual" in p and years(str(p["fy_actual"]["fy"])):
            p["fy_actual"]["eps"] = p["fy_actual"]["eps_gaap"]


V_("converted growth ranges as plain numbers (must move nothing)", lambda f: None)
V_("EPS as reported in every history year (guides as published)", reported)
V_("EPS as reported in every history year, no EPS guide", lambda f: (reported(f), drop(f, lambda g: g["kind"] == "eps" and NEW(g))))
V_("EPS as reported in 2021-2025 only (guides as published)", lambda f: reported(f, lambda y: y >= "2021"))
V_("2012 as reported from continuing operations ($3.91)", lambda f: eps_all(f, {"2012": 3.91}))
CONT = {"2022": 4.81, "2023": 5.67, "2024": 6.16, "2025": 6.12}
ATT = {"2022": 5.63, "2023": 6.57, "2024": 7.30, "2025": 7.53}
V_("EPS with the joint venture business kept after 2026-08-04 ($7.53)", lambda f: eps_all(f, ATT))
V_("EPS from continuing operations already from the recast of 2025-07-25", lambda f: eps_all(f, CONT, lambda x: x["published"] >= "2025-07-25"))
V_("no guided margin step in 2023", lambda f: drop(f, lambda g: g["kind"] == "fy_margin"))
V_("no EPS guide: the last full year's EPS", lambda f: drop(f, lambda g: g["kind"] == "eps" and NEW(g)))


def add(f, q, kind, **kw):
    """A numeric reading beside the words of release q (placed after them, so it is the latest)."""
    i = max(i for i, g in enumerate(f["guides"]) if g["doc"] == f"{q} release")
    b = {k: f["guides"][i][k] for k in ("fy", "published", "source", "doc", "quote")}
    f["guides"].insert(i + 1, {**b, "kind": kind, **kw})


# (release, organic words in numbers, the EPS words' growth in numbers less the stated currency effect, the base)
WORDS = [("Q4 2023", (2, 5), (3, 5), 6.57), ("Q1 2024", (4, 6), (4, 6), 6.57), ("Q2 2024", (4, 6), (8, 11), 6.57), ("Q3 2024", None, (8.5, 11.5), 6.57),
         ("Q4 2024", (2, 3), (1.25, 4.25), 7.30), ("Q1 2025", (1.75, 1.75), (-3, -1), 7.30), ("Q2 2025", (2, 3), (0.5, 3.5), 7.30),
         ("Q3 2025", (2, 2), (0.5, 3.5), 7.30), ("Q4 2025", (2, 3), (1.3, 1.3), 7.53), ("Q1 2026", (2.5, 3.5), (1.7, 1.7), 7.53),
         ("Q2 2026", (1, 1), (7, 9), 6.12), ("Q3 2026", (0.7, 0.7), (7, 9), 6.12)]


def words(f, org, eps):
    for q, o, e, b in WORDS:
        if org and o:
            add(f, q, "fy_org", org_pct=list(o))
        if eps:
            add(f, q, "eps", eps_guide=[round(b * (1 + x / 100), 4) for x in e], basis="adjusted")


V_("the 2024-2026 words read as numbers: organic sales", lambda f: words(f, True, False))
V_("the 2024-2026 words read as numbers: EPS", lambda f: words(f, False, True))
V_("the 2024-2026 words read as numbers: both", lambda f: words(f, True, True))
V_("BASE on the latest quarter's organic growth throughout", lambda f: drop(f, lambda g: g["kind"] == "fy_org"))
V_("BASE on the net sales range of the year, where one is given", lambda f: [drop(f, lambda g: g["kind"] == "fy_org" and g["fy"] in (2022, 2023))]
   + [g.update(for_base="x") for g in f["guides"] if g["kind"] == "fy_sales"])
V_("the recasts of 2025 not read (sales with the joint venture business to the FY2025 10-K)",
   lambda f: f.update(history_vintages=[v for v in f["history_vintages"] if v["published"] not in ("2025-07-25", "2025-12-04")]))


def october(f):
    """The preliminary third quarter of 2026 as a print of its own day (its volume points are the later release's)."""
    p = next(p for p in f["prints"] if p["quarter"] == "Q3 2026")
    p.update(published="2026-10-15", source=next(p for p in f["prints"] if p["quarter"] == "Q2 2026")["source"])


V_("the preliminary results of 2026-10-15 read as a print", october)


def regross(f):
    for p in f["prints"]:
        if p["published"] > "2022":
            r = p["raw"]
            n = [float(x.replace(",", "")) for x in re.findall(r"\| ([\d,]+)(?= \|)", p["rows"]["gross"] + " |")[:2]]
            assert n[0] == r["gross_reported_m"], p["quarter"]
            r["gross_m"], r["gross_prior_m"] = n
            mg = lambda a, b: round(a / b * 100 + 0.0, 2)
            p["gm"] = mg(n[0], r["sales_m"])
            p["gm_bp"] = round((p["gm"] - mg(n[1], r["sales_prior_m"])) * 100, 1)


V_("the gross margin as reported throughout", regross)


def org(f):
    for p in f["prints"]:
        if p["raw"].pop("acq_exit", None):
            p["org_pct"] = round(p["raw"]["table_total"] - p["raw"]["currency"], 1)


V_("organic growth net of currency alone (acquired and exited sales in)", org)
SAID = [3, 10, 9, 5, 5, 5, 5, 5, 3, 6, 4, 1, 2.3, -1.6, 3.9, 2.5, 2.1, 2.5, -0.1, -1.3]


def said(f):
    """Organic growth as the release's own column states it: the currency points moved by the difference."""
    ps = [p for p in f["prints"] if p["published"] > "2022"]
    for p, x in zip(ps, SAID, strict=True):
        r = p["raw"]
        assert f"{abs(x)}" in p["rows"]["change"], (p["quarter"], x)
        r["currency"] = round(r["table_total"] - r.get("acq_exit", 0.0) - x, 1)
        p["org_pct"] = round(r["table_total"] - r["currency"] - r.get("acq_exit", 0.0) + 0.0, 1)


V_("organic growth as the releases' own column states it", said)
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


if len(sys.argv) > 2:
    k, n = map(int, sys.argv[2].split("/"))
    V = {x: V[x] for i, x in enumerate(V) if x == "main" or i % n == k - 1}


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
