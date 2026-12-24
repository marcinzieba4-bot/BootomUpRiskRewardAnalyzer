#!/usr/bin/env python3
"""How far each SHEL 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read. Variants run in parallel processes.

    python3 retro/generators/shel/sens_shel_2022.py <scratch-out>
"""
import contextlib, copy, functools, io, json, multiprocessing, os, re, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_shel as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
T.chart, T.load_taxonomy = functools.cache(T.chart), functools.cache(T.load_taxonomy)   # read only: parsed once instead of once a model
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
engine2 = open(B.ENGINE_NR, encoding="utf-8").read()       # the engine of the prints without a total of oil products sales
raw, spx = load_series("SHEL"), load_series("^GSPC")
dates = weekly_dates("2022-01-03", "2026-12-18", sorted(raw), facts0["prints"])
assert len(dates) == 259
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_shel with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert old is None or src.count(old) == 1, old
    m = types.ModuleType("build_shel_variant")
    m.__file__ = B.__file__
    exec(compile(src.replace(old, new) if old else src, B.__file__, "exec"), m.__dict__)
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
json.dump(base, open(os.path.join(OUT, "main_shel_2022.json"), "w"), indent=0)
V = {}


def eps(f, kv):
    """set the EPS of the years kv names, on the ADR, in every vintage and Q4 print; an excluded year named there returns"""
    for v in f["history_vintages"]:
        yrs = [y for y in v["revenue_usd_b"] if y in kv]
        v["eps_normalized"] = dict(sorted({**v["eps_normalized"], **{y: kv[y] for y in yrs}}.items()))
        if v.get("eps_excluded"):
            v["eps_excluded"] = {y: n for y, n in v["eps_excluded"].items() if y not in kv}
    for p in f["prints"]:
        if "fy_actual" in p and str(p["fy_actual"]["fy"]) in kv:
            p["fy_actual"]["eps_normalized"] = kv[str(p["fy_actual"]["fy"])]
            for c in p.get("corrected", []):
                c["fy_actual"].pop("eps_normalized", None)
        if "fy_actual" in p:
            p["fy_actual"].pop("restates", None)
    return f


def out(f, y):
    """year y out of the EPS history, its days out of the window"""
    for v in f["history_vintages"]:
        if v["eps_normalized"].pop(y, None):
            v["eps_excluded"] = {**v.get("eps_excluded", {}), y: "TEST"}
    for p in f["prints"]:
        if p["quarter"] == f"Q4 {y}":
            p["fy_actual"].update(eps_normalized=None, excluded_note="TEST")
    return f


def marketing(f):
    """from Q1 2024 the change in the Marketing sales volumes stands for oil products sales (the sheet: not reported)"""
    for p in f["prints"]:
        if p["raw"]["pps_kbd"] is None:
            a, b = re.search(r"Marketing sales volumes \(([\d,]+) thousand b/d vs ([\d,]+),", p["sales_note"]).groups()
            r = p["raw"]
            r["pps_kbd"], r["pps_prior_kbd"] = float(a.replace(",", "")), float(b.replace(",", ""))
            p["product_sales_pct"] = round((r["pps_kbd"] / r["pps_prior_kbd"] - 1) * 100, 1)
    return f


def gaap2020(f, x):
    """2020 back in the history at x, its excluded note gone"""
    return eps(f, {"2020": x})


FWD = '    fwd = [latest["sales_pct"]] * 2\n'
NOW = "    eps_now = eps_hist[last_fy]\n"
W10 = "if d > minus_years(as_of, 10) and"
W5 = "if d > minus_years(as_of, 5) and"
F0 = lambda: copy.deepcopy(facts0)
V["2020 at the company's Adjusted Earnings a share, current-cost basis ($1.24)"] = (gaap2020(F0(), 1.24), engine0, None)
V["2020 derived without its identified items ($0.79)"] = (gaap2020(F0(), 0.79), engine0, None)
V["2015 kept at its reported $0.60"] = (eps(F0(), {"2015": 0.60}), engine0, None)
V["2016 excluded too, its days out of the window"] = (out(F0(), "2016"), engine0, None)
V["2022 excluded, its days out of the window"] = (out(F0(), "2022"), engine0, None)
V["2021-2025 derived without their identified items ($5.72, $11.08, $8.12, $7.38, $6.02)"] = (
    eps(F0(), {"2021": 5.72, "2022": 11.08, "2023": 8.12, "2024": 7.38, "2025": 6.02}), engine0, None)
# the company's Adjusted Earnings a share, basic, twice the Q4 releases' figure (to 2020 as in sens_shel_2018.py)
EXI = {"2012": 8.04, "2013": 6.20, "2014": 7.14, "2015": 3.38, "2016": 1.84, "2017": 3.84, "2018": 5.16, "2019": 4.08, "2020": 1.24,
       "2021": 4.98, "2022": 10.86, "2023": 8.40, "2024": 7.52, "2025": 6.30}
V["the company's Adjusted Earnings a share for every year, 2015 and 2020 in"] = (eps(F0(), EXI), engine0, None)
V["Marketing sales volumes as oil products sales from Q1 2024"] = (marketing(F0()), engine0, None)
V["BASE on the latest quarter's oil-equivalent production growth"] = (facts0, engine0, (FWD, '    fwd = [latest["production_pct"]] * 2\n'))
V["the last four reported quarters' EPS as the anchor (not an r2 rule)"] = (facts0, engine0, (NOW, "    eps_now = max(0.01, round(sum(p['eps_q'] for p in public[-4:]), 2))\n"))
V["a five-year P/E window"] = (facts0, engine0, (W10, W5))
V["no energy-transition factor pair"] = (facts0, engine0, ("        factors = [(f\"Lower-carbon", "        factors = [] and [(f\"Lower-carbon"))
for lab, vals in (("BEAR", ("-12.0", "-18.0", "-42.0", "-15.0", "-960.0")), ("XBULL", ("6.0", "20.0", "42.0", "13.0", "260.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    keys = ['float(LATEST["production_pct"])', 'float(LATEST["product_sales_pct"])', 'float(LATEST["sales_pct"])', 'float(LATEST["chemical_sales_pct"])',
            'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["pretax_margin_bp"])']
    for key, val in zip(keys, vals):
        assert blk.count(key) == 1, key
        blk = blk.replace(key, val)
    e2 = engine2
    j0, j1 = e2.index("SIGNALS = ["), e2.index("THEME_SIGNAL_NAME, \"/4\"")
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], None, e2[:j0] + blk + e2[j1:])


def one(i):
    name = list(V)[i]
    f, e, sub, *nr = V[name]
    m = variant_module(*(sub or (None, None)))
    if nr:
        m.ENGINE_NR = os.path.join(OUT, f"nr{i}.tmpl")
        open(m.ENGINE_NR, "w", encoding="utf-8").write(nr[0])
    c, t, mv, span = diff(base, classify_all(f, e, f"v{i}", m))
    return f"{name}: {c} classes, {t} tiers {mv} {span or ''}"


if __name__ == "__main__":
    with multiprocessing.get_context("fork").Pool(4) as pool:
        for line in pool.imap(one, range(len(V))):
            print(line)
