#!/usr/bin/env python3
"""How far each SHEL 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read. Variants run in parallel processes.

    python3 retro/generators/shel/sens_shel_2018.py <scratch-out>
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
raw, spx = load_series("SHEL"), load_series("^GSPC")
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_shel with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_shel_variant")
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
json.dump(base, open(os.path.join(OUT, "main_shel_2018.json"), "w"), indent=0)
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


def gross(f):
    """the 2020 quarters on the basis of their year-ago figures: revenue plus the reduction each release states for contracts reported net from
    2020-01-01 (their purchases fall with it, so pre-tax income stands), and oil products sales on the stated comparable basis"""
    for p in f["prints"]:
        if p["fy"] == 2020:
            r = p["raw"]
            r["rev_m"] += float(re.search(r"a reduction of \$([\d,]+) million", p["sales_note"]).group(1).replace(",", ""))
            r["pps_kbd"] = float(re.search(r"Sales volumes would be ([\d,]+) thousand", p["sales_note"]).group(1).replace(",", ""))
            pct = lambda a, b: round((b / a - 1) * 100, 1)
            m, m0 = r["pretax_m"] / r["rev_m"] * 100, r["pretax_prior_m"] / r["rev_prior_m"] * 100
            p.update(sales_b=r["rev_m"] / 1000, sales_pct=pct(r["rev_prior_m"], r["rev_m"]), pretax_margin=round(m, 2), pretax_margin_bp=round((m - m0) * 100, 1),
                     product_sales_pct=pct(r["pps_prior_kbd"], r["pps_kbd"]))
    return f


def early(f):
    """the Q2 2019 results on the day of the London release"""
    for p in f["prints"]:
        if p["quarter"] == "Q2 2019":
            p["published"] = "2019-08-01"
    f["sources"][next(p["source"] for p in f["prints"] if p["quarter"] == "Q2 2019")]["published"] = "2019-08-01"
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
V["2009 excluded, its days out of the window"] = (out(F0(), "2009"), engine0, None)
V["2017-2019 derived without their identified items ($4.02, $5.01, $4.20)"] = (eps(F0(), {"2017": 4.02, "2018": 5.01, "2019": 4.20}), engine0, None)
# the company's current-cost-of-supplies EPS, basic, twice the Q4 releases' figure (to 2016 as in sens_shel_2014.py; 2020 is a loss on it too, so it stays out);
# then without its identified items from 2010, the years for which a Q4 release prints it a share, 2020 with them
CCS = {"2006": 7.88, "2007": 8.78, "2008": 10.16, "2009": 3.20, "2010": 6.08, "2011": 9.22, "2012": 8.64, "2013": 5.32, "2014": 6.04, "2015": 1.22, "2016": 0.90,
       "2017": 2.94, "2018": 5.76, "2019": 3.78}
EXI = {**CCS, "2010": 5.90, "2011": 7.94, "2012": 8.04, "2013": 6.20, "2014": 7.14, "2015": 3.38, "2016": 1.84, "2017": 3.84, "2018": 5.16, "2019": 4.08, "2020": 1.24}
V["current-cost-of-supplies EPS for 2006-2019, 2015 in"] = (eps(F0(), CCS), engine0, None)
V["the same without identified items from 2010, 2020 in"] = (eps(F0(), EXI), engine0, None)
V["2020's revenue and product sales on the year-ago basis (contracts reported net from 2020 added back)"] = (gross(F0()), engine0, None)
V["the Q2 2019 results from 2019-08-01, the day of the London release"] = (early(F0()), engine0, None)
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
