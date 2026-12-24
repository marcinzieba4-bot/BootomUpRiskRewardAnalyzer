#!/usr/bin/env python3
"""ORLY sensitivities, 2010-2013 (retro/README.md, "ORLY 2010-2013"): rebuild the 209 dates with one encoding changed, classify them offline and
count the classes and tiers that move. No outcome is read. The variants use figures of the sheet or, where named, of a filing public on the date.

    python3 retro/generators/orly/sens_orly_2010.py <scratch folder> [variant numbers]     # no number: all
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
dates = weekly_dates("2010-01-01", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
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


def eps_2009(f):
    for v in f["history_vintages"]:
        if "2009" in v["eps_normalized"]:
            v["eps_normalized"]["2009"] = 2.23
    for p in f["prints"]:
        if p["quarter"] == "Q4 FY09":
            p["fy_actual"]["eps_normalized"] = 2.23


def gaap(f):
    for v in f["history_vintages"]:
        v["eps_normalized"] = dict(v["eps_gaap"])
    for p in f["prints"]:
        if p.get("fy_actual"):
            p["fy_actual"]["eps_normalized"] = p["fy_actual"]["eps_gaap"]
    for g in f["guides"]:
        if "eps_guide_gaap" in g:
            g["eps_guide"] = g["eps_guide_gaap"]


GAAP_M = {2010: 712776 / 5397525, 2011: 866766 / 5788816}      # reported operating income over sales


def margin_reported(f):
    for p in f["prints"]:
        r = p["raw"]
        if "opinc_reported_k" in r:
            r["opinc_k"], r["opinc_prior_k"] = r["opinc_reported_k"], r["opinc_reported_prior_k"]
            m, m0 = r["opinc_k"] / r["sales_k"] * 100, r["opinc_prior_k"] / r["sales_prior_k"] * 100
            p["op_margin"], p["op_margin_bp"] = round(m, 2), round((m - m0) * 100, 1)
        a = p.get("fy_actual")
        if a and a["fy"] in GAAP_M:
            a["op_margin"] = round(GAAP_M[a["fy"]] * 100, 2)
    for v in f["history_vintages"]:
        y = max(map(int, v["eps_normalized"]))
        if y in GAAP_M:
            v["prev_fy_op_margin"] = round(GAAP_M[y] * 100, 2)


def leap(f):
    for p in f["prints"]:
        p["comps_pct"] = {"Q1 FY12": 6.1, "Q1 FY13": 1.9}.get(p["quarter"], p["comps_pct"])


def dateline(f):
    """each release from the trading day after the evening it was announced for ("after 5:30 pm Central Time")"""
    d = {"OR37": "2010-02-18", "OR38": "2010-04-29", "OR39": "2010-07-29", "OR40": "2010-10-28", "OR41": "2011-02-17", "OR42": "2011-04-28", "OR43": "2011-07-28", "OR44": "2011-10-27",
         "OR45": "2012-02-09", "OR46": "2012-04-26", "OR47": "2012-07-26", "OR48": "2012-10-25", "OR49": "2013-02-07", "OR50": "2013-04-25", "OR51": "2013-07-25", "OR52": "2013-10-24"}
    for x in f["prints"] + f["guides"]:
        if x["source"] in d:
            x["published"] = f["sources"][x["source"]]["published"] = d[x["source"]]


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
V = [("comparable store sales in place of sales growth in every print (BASE to 2011-02-18, the growth signal throughout)", facts(comps_growth), engine0, [SP]),
     ("no sales and margin guide used: the latest quarter's growth and margin change to the end", facts(NOGUIDE), engine0, None),
     ("the sales guide kept, no guided margin step", facts0, eng(MC, "MARGIN_CONTRIB    = 0.0"), None),
     ("2009 EPS at the reported $2.23 (as the later comparisons show it)", facts(eps_2009), engine0, None),
     ("EPS as reported throughout, history and guides", facts(gaap), engine0, None),
     ("operating margins as reported", facts(margin_reported), engine0, None),
     ("no EPS guide used, the last full year's figure standing", facts(drop("eps_guide")), engine0, None),
     ("releases dated by the evening announced for them (same 209 dates)", facts(dateline), engine0, None),
     ("comparable store sales without the leap day (Q1 FY12, Q1 FY13)", facts(leap), engine0, None),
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
        mp = os.path.join(OUT, "main_orly_2010.json")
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
