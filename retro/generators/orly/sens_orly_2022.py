#!/usr/bin/env python3
"""ORLY sensitivities, 2022-2026 (retro/README.md, "ORLY 2022-2026"): rebuild the 259 dates with one encoding changed, classify them offline and
count the classes and tiers that move. No outcome is read. The variants use figures of the sheet or, where named, of a filing public on the date.

    python3 retro/generators/orly/sens_orly_2022.py <scratch folder> [variant numbers]     # no number: all
"""
import contextlib, copy, io, json, multiprocessing, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_orly as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("ORLY"), load_series("^GSPC")
dates = weekly_dates("2022-01-03", "2026-12-18", sorted(raw), facts0["prints"])
assert len(dates) == 259
tax = T.load_taxonomy()


def variant_module(subs):
    """A copy of build_orly with lines of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in subs:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_orly_variant")
    m.__file__ = B.__file__
    exec(compile(src, B.__file__, "exec"), m.__dict__)
    return m


def one_date(a):
    facts, engine, tag, subs, d = a
    out = os.path.join(OUT, tag)
    mod = variant_module(subs) if subs else B
    with contextlib.redirect_stdout(io.StringIO()):
        mod.build(d, facts, raw, spx, engine, out)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
    q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
    return d, q["price_state"], g["RESULT"]["signal_short"], round(g["RESULT"]["rules"]["scenario_cagr"]["BASE"] * 100, 1)


def facts(fn):
    f = copy.deepcopy(facts0)
    fn(f)
    return f


SP = ('sp = round((r["sales_k"] / r["sales_prior_k"] - 1) * 100, 1)', 'sp = p["sales_pct"]')


def comps_growth(f):
    for p in f["prints"]:
        p["sales_pct"] = p["comps_pct"]
        p["inventory_gap_pp"] = round(p["inventory_pct"] - p["comps_pct"], 1)


def drop(*keys):
    def fn(f):
        for g in f["guides"]:
            for k in keys:
                g.pop(k, None)
    return fn


def eps_year(y, less):
    """a year without an amount per share before the split (derived; no filing prints it), in every 10-K vintage and in its Q4 release"""
    def fn(f):
        for h in f["history_vintages"]:
            if str(y) in h["eps_normalized"]:
                h["eps_normalized"][str(y)] += less / (15 if h["published"] > "2025-06-10" else 1)
        for p in f["prints"]:
            if p.get("fy_actual") and p["fy_actual"]["fy"] == y:
                p["fy_actual"]["eps_normalized"] += less
    return fn


def charges(f):
    """2022 and 2024 without their fourth-quarter charges, after each year's own tax rate over its diluted shares"""
    eps_year(2022, 28 * (1 - 0.2237) / 64.962)(f)
    eps_year(2024, 35 * (1 - 0.2162) / 58.705)(f)


def tariff(f):
    """the last FY26 guide without the $39 million of tariff refunds, after tax over the quarter's diluted shares"""
    g = f["guides"][-1]
    assert g["source"] == "OR140"
    g["eps_guide"] = [x - 39 * (1 - 0.227) / 812.201 for x in g["eps_guide"]]


def exact(f):
    """the FY2025 10-K's rounded split-adjusted EPS of 2016-2024 replaced by the earlier 10-Ks' figures over 15"""
    a, b = f["history_vintages"][-2:]
    for y in b["eps_normalized"]:
        if y in a["eps_normalized"]:
            b["eps_normalized"][y] = round(a["eps_normalized"][y] / 15, 4)


def gaap(f):
    for v in f["history_vintages"]:
        v["eps_normalized"] = dict(v["eps_gaap"])
    for p in f["prints"]:
        if p.get("fy_actual"):
            p["fy_actual"]["eps_normalized"] = p["fy_actual"]["eps_gaap"]
    for g in f["guides"]:
        if "eps_guide_gaap" in g:
            g["eps_guide"] = g["eps_guide_gaap"]


FL = "EPP_MIN_PE = float(math.floor(_median([pe for _, pe, _ in YEARLY_MIN_PE])))"
BB = "BUYBACK           = _cagr(SHARES_HIST[max(SHARES_HIST)], SHARES_HIST[min(SHARES_HIST)], max(SHARES_HIST) - min(SHARES_HIST))"
MC = "MARGIN_CONTRIB    = (FY_MARGIN_BASE - PREV_FY_MARGIN) / FY_MARGIN_BASE if MARGIN_GUIDED else 0.0"


def at_values(vals):
    i0, i1 = engine0.index("SIGNALS = ["), engine0.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = engine0[i0:i1]
    keys = ['LATEST["comps_pct"]', 'float(LATEST["gross_margin_bp"])', 'float(LATEST["sales_pct"])', 'float(LATEST["inventory_gap_pp"])',
            'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])']
    for key, val in zip(keys, vals):
        assert blk.count(key) == 1, key
        blk = blk.replace(key, val)
    return engine0[:i0] + blk + engine0[i1:]


def eng(old, new):
    assert engine0.count(old) == 1, old
    return engine0.replace(old, new)


five = [("if d > minus_years(as_of, 10)]", "if d > minus_years(as_of, 5)]")]
NOGUIDE = drop("rev_guide_usd_b", "op_margin_guide_pct")
UNROUNDED = eng("int(round(SCENARIO_EPS[k] * eps_mult * pe[k]))", "SCENARIO_EPS[k] * eps_mult * pe[k]").replace("SCENARIO_EPS = {k: round(EPP_TODAY_EPS * (1 + g) ** 2, 2)", "SCENARIO_EPS = {k: round(EPP_TODAY_EPS * (1 + g) ** 2, 6)")
NOLIST = [("THEME_FACTORS   = {R(factors)}", "THEME_FACTORS   = []")]
V = [("comparable store sales in place of sales growth in every print (the growth signal; the guide still sets BASE)", facts(comps_growth), engine0, [SP]),
     ("no sales and margin guide used: the latest quarter's growth and margin change to the end", facts(NOGUIDE), engine0, None),
     ("the sales guide kept, no guided margin step", facts0, eng(MC, "MARGIN_CONTRIB    = 0.0"), None),
     ("no EPS guide used, the last full year's figure standing", facts(drop("eps_guide")), engine0, None),
     ("EPS as reported throughout, history and guides", facts(gaap), engine0, None),
     ("2017 at a derived $12.08, without the $0.59 of the tax law", facts(eps_year(2017, -0.59)), engine0, None),
     ("2022 and 2024 without their fourth-quarter charges (derived)", facts(charges), engine0, None),
     ("the last FY26 guide without the tariff refunds (derived)", facts(tariff), engine0, None),
     ("the FY2025 10-K's EPS of 2016-2024 unrounded (the earlier figures over 15)", facts(exact), engine0, None),
     ("scenario prices unrounded (the engine rounds them to a dollar, scenario EPS to a cent)", facts0, UNROUNDED, None),
     ("ECOMMERCE without its factor pair", facts0, engine0, NOLIST),
     ("a five-year P/E window", facts0, engine0, five),
     ("the EPP floor at the 10th-percentile P/E", facts0, eng(FL, 'EPP_MIN_PE = float(math.floor(PE_PCTL["p10"]))'), None),
     ("no share-count term in BASE", facts0, eng(BB, "BUYBACK           = 0.0"), None),
     ("every data signal at its BEAR value", facts0, at_values(("0.0", "-170.0", "4.0", "51.0", "-520.0")), None),
     ("every data signal at its XBULL value", facts0, at_values(("10.0", "130.0", "95.0", "-8.0", "130.0")), None)]


def run(pool, tag, f, e, subs):
    shutil.rmtree(os.path.join(OUT, tag), ignore_errors=True)
    return {d: r for d, *r in pool.map(one_date, [(f, e, tag, subs, d) for d in dates], chunksize=8)}


if __name__ == "__main__":
    with multiprocessing.get_context("fork").Pool(4) as pool:
        mp = os.path.join(OUT, "main_orly_2022.json")
        want = [int(x) for x in sys.argv[2:]] or range(len(V))
        base = run(pool, "main", facts0, engine0, None)
        json.dump(base, open(mp, "w"), indent=0)
        for i in want:
            name, f, e, subs = V[i]
            r = run(pool, f"v{i}", f, e, subs)
            mv, ch = {}, [d for d in dates if base[d][0] != r[d][0]]
            for d in ch:
                k = f"{base[d][0]}->{r[d][0]}"
                mv[k] = mv.get(k, 0) + 1
            print(f"{i} {name}: {len(ch)} classes, {sum(base[d][1] != r[d][1] for d in dates)} tiers {mv} {(ch[0], ch[-1]) if ch else ''}", flush=True)
