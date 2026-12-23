#!/usr/bin/env python3
"""How far each LIN 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (into a scratch
folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/lin/sens_lin_2018.py <scratch-out>
"""
import collections, contextlib, copy, functools, io, json, multiprocessing, os, runpy, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_lin as B  # noqa: E402
import retro_tool as T  # noqa: E402
T.chart = functools.lru_cache(None)(T.chart)                    # read once: the builders never change them
T.load_taxonomy = functools.lru_cache(None)(T.load_taxonomy)
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series("LIN"), B.load_series("^GSPC")
dates = B.weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()
SRC = open(B.__file__, encoding="utf-8").read()


def module(*pairs):
    """A copy of build_lin with pieces of its source replaced (the module on disk is untouched)."""
    s = SRC
    for old, new in pairs:
        assert s.count(old) == 1, old
        s = s.replace(old, new)
    m = types.ModuleType("build_lin_variant")
    m.__file__ = B.__file__
    exec(compile(s, B.__file__, "exec"), m.__dict__)
    return m


def facts(fn):
    f = copy.deepcopy(facts0)
    fn(f)
    return f


def history(over):
    """The history's EPS replaced for the years in `over`, on the basis each vintage carries (2000-2003 before or after the split)."""
    def fn(f):
        for v in f["history_vintages"]:
            v["eps_normalized"].update({y: e for y, e in over.items() if y in v["eps_normalized"]})
        for p in f["prints"]:
            if str(p.get("fy_actual", {}).get("fy")) in over:
                p["fy_actual"]["eps_normalized"] = over[str(p["fy_actual"]["fy"])]
    return facts(fn)


def lc_at(quarter, pct):
    """A quarter with no currency figure of its own, given sales growth without currency of pct."""
    def fn(f):
        p = next(p for p in f["prints"] if p["quarter"] == quarter)
        p["raw"].pop("fx_m", None)
        p["raw"]["lc_stated"], p["lc_pct"] = pct, float(pct)
    return fn


def set_print(p, **raw):
    """A print's raw figures replaced and every derived field re-derived, as check_print does."""
    r = p["raw"]
    r.update(raw)
    g = lambda a, b: None if a is None else round((b / a - 1) * 100 + 0.0, 1)
    m, m0 = round(r["oi_m"] / r["rev_m"] * 100, 2), None if r["oi_prior_m"] is None else round(r["oi_prior_m"] / r["rev_prior_m"] * 100, 2)
    p.update(sales_b=round(r["rev_m"] / 1000, 3), sales_pct=g(r["rev_prior_m"], r["rev_m"]), lc_pct=B.lc_of(r), op_margin=m,
             op_margin_bp=None if m0 is None else round((m - m0) * 100, 1), eps_q=r["eps_q"], eps_q_prior=r["eps_q_prior"],
             eps_pct=g(r["eps_q_prior"], r["eps_q"]), roc=r["roc"],
             roc_bp=None if r["roc_prior"] is None else round((r["roc"] - r["roc_prior"]) * 100 + 0.0, 1))


# the company's adjusted figures (this quarter and the year-ago one: operating profit, EPS, return on capital), each release's own table
ADJQ = {"Q1 2019": (1222, 1206, 1.69, 1.51, None, None), "Q2 2019": (1319, 1246, 1.83, 1.63, None, None), "Q3 2019": (1384, 1188, 1.94, 1.54, None, None),
        "Q4 2019": (1347, 1156, 1.89, 1.51, 11.6, None), "Q1 2020": (1352, 1222, 1.89, 1.69, 12.1, None), "Q2 2020": (1317, 1319, 1.90, 1.83, 12.3, None),
        "Q3 2020": (1515, 1384, 2.15, 1.94, 12.8, None), "Q4 2020": (1613, 1347, 2.30, 1.89, 13.4, 11.6), "Q1 2021": (1688, 1352, 2.49, 1.89, 14.5, 12.1),
        "Q2 2021": (1837, 1317, 2.70, 1.90, 15.7, 12.3), "Q3 2021": (1810, 1515, 2.73, 2.15, 16.7, 12.8)}


def adjusted_signals(f):
    for p in f["prints"]:
        if p["quarter"] in ADJQ:
            a = ADJQ[p["quarter"]]
            set_print(p, oi_m=a[0], oi_prior_m=a[1], eps_q=a[2], eps_q_prior=a[3], roc=a[4], roc_prior=a[5])


def as_published_2019(f):
    """2019 as reported against Praxair alone (the 'acquisitions stay in growth' reading): the 10-Q's reported currency effect."""
    R = {"Q1 2019": (6944, 2983, 609, 653, 0.79, 1.59, -3), "Q2 2019": (7204, 3044, 669, 689, 0.94, 1.65, -2),
         "Q3 2019": (7000, 3008, 1000, 669, 1.34, 1.58, -1), "Q4 2019": (7080, 5801, 655, 3236, 0.94, 6.22, -2)}
    for p in f["prints"]:
        if p["quarter"] in R:
            a = R[p["quarter"]]
            p["raw"].pop("lc_stated", None)
            p["raw"]["fx_pct"] = a[6]
            p.setdefault("fx_source", p["source"])
            set_print(p, rev_m=a[0], rev_prior_m=a[1], oi_m=a[2], oi_prior_m=a[3], eps_q=a[4], eps_q_prior=a[5])


def include_2018(eps):
    def fn(f):
        for v in f["history_vintages"]:
            if v.pop("eps_excluded", None):
                e = {**v["eps_normalized"], "2018": eps}
                v["eps_normalized"] = {y: e[y] for y in sorted(e)}
                v["eps_published"]["2018"] = "2019-03-18"
    return fn


def company_figures(guides):
    """Linde plc's adjusted EPS in the history (2018 $6.35, 2019 $7.34, 2020 $8.23), with its adjusted ranges as the current year's EPS or not."""
    def fn(f):
        include_2018(6.35)(f)
        for y, e in (("2019", 7.34), ("2020", 8.23)):
            for v in f["history_vintages"]:
                if y in v["eps_normalized"]:
                    v["eps_normalized"][y] = e
            for p in f["prints"]:
                if str(p.get("fy_actual", {}).get("fy")) == y:
                    p["fy_actual"]["eps_normalized"] = e
        for g in f["guides"]:
            if guides and "adj_eps_guide" in g:
                g["eps_guide"], g["eps_guide_note"] = g.pop("adj_eps_guide"), "adjusted"
    return fn


def chain(*fns):
    def fn(f):
        for x in fns:
            x(f)
    return facts(fn)


def signals(vals):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index('(THEME_SIGNAL_NAME, "/4"')
    blk = e[i0:i1]
    for key, val in zip(("lc_pct", "eps_pct", "sales_pct", "op_margin_bp", "roc_bp"), vals):
        k = f'_f(LATEST["{key}"])'
        assert blk.count(k) == 1, key
        blk = blk.replace(k, f"{val:.1f}")
    return e[:i0] + blk + e[i1:]


TH = B.ENGINE_THRESHOLDS
KEYS = ("lc", "eps", "sales", "op_margin", "roc")
W = "d > minus_years(as_of, 10) and (not h"
GAAP = {"2008": 3.80, "2009": 4.01, "2010": 3.84, "2011": 5.45, "2012": 5.61, "2013": 5.87, "2014": 5.73, "2015": 5.35, "2016": 5.21, "2017": 4.32}
BB = 'BUYBACK           = _cagr('
assert engine0.count(BB) == 1
NODIL = engine0.replace(BB, 'BUYBACK           = 0.0 if max(SHARES_HIST) >= 2018 else _cagr(')
V = {
    "main": (facts0, engine0, ()),
    "a five-year P/E window": (facts0, engine0, ((W, W.replace("10", "5")),)),
    "the company's adjusted EPS in the history (2018-2020) and its adjusted ranges as the year's EPS": (facts(company_figures(True)), engine0, ()),
    "the same with the adjusted figures in the signals too": (chain(company_figures(True), adjusted_signals), engine0, ()),
    "the same, and the merger's share issue left out of BASE's buyback": (chain(company_figures(True), adjusted_signals), NODIL, ()),
    "the company's adjusted EPS in the history, no range used": (facts(company_figures(False)), engine0, ()),
    "FY2018 kept at GAAP ($12.79)": (facts(include_2018(12.79)), engine0, ()),
    "FY2018 alone at the company's $6.35": (facts(include_2018(6.35)), engine0, ()),
    "the merger's share issue left out of BASE's buyback (0% from the FY2018 vintage)": (facts0, NODIL, ()),
    "adjusted figures in the signals from Q1 2019": (facts(adjusted_signals), engine0, ()),
    "2019's quarters as reported against Praxair alone, in BASE and the signals": (facts(as_published_2019), engine0, ()),
    "GAAP EPS in the history (all ten adjusted years to 2017)": (history(GAAP), engine0, ()),
    "FY2017 alone at GAAP ($4.32, with the tax law's charge)": (history({"2017": 4.32}), engine0, ()),
    "BASE on 0% (no sales guide exists)":
        (facts0, engine0, (("        fwd_kind = f\"no {fy_now} sales guide{none}", "        fwd = [0.0, 0.0]\n        fwd_kind = f\"no {fy_now} sales guide{none}"),)),
    "the missing currency figures of Q4 2017, Q4 2018 and Q4 2020 at BEAR": (chain(*[lc_at(q, TH["lc"][0]) for q in ("Q4 2017", "Q4 2018", "Q4 2020")]), engine0, ()),
    "the missing currency figures of Q4 2017, Q4 2018 and Q4 2020 at BULL": (chain(*[lc_at(q, TH["lc"][2]) for q in ("Q4 2017", "Q4 2018", "Q4 2020")]), engine0, ()),
    "every data signal at its BEAR value": (facts0, signals([TH[k][0] for k in KEYS]), ()),
    "every data signal at its XBULL value": (facts0, signals([TH[k][3] for k in KEYS]), ()),
}


def classify_all(name):
    f, engine, rep = V[name]
    mod = module(*rep) if rep else B
    out = os.path.join(OUT, f"v{list(V).index(name)}")
    res = {}
    for d in dates:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            mod.build(d, f, raw, spx, engine, out)
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    return name, res


if __name__ == "__main__":
    with multiprocessing.get_context("fork").Pool(min(4, os.cpu_count() or 1)) as pool:
        R = dict(pool.map(classify_all, V, chunksize=1))
    base = R.pop("main")
    print("main:", dict(collections.Counter(x[0] for x in base.values())), dict(collections.Counter(x[1] for x in base.values())))
    for name, r in R.items():
        ch = [d for d in dates if base[d][0] != r[d][0]]
        mv = dict(collections.Counter(f"{base[d][0]}->{r[d][0]}" for d in ch))
        print(f"{name}: {len(ch)} classes, {sum(base[d][1] != r[d][1] for d in dates)} tiers {mv} {(ch[0], ch[-1]) if ch else ''}")
