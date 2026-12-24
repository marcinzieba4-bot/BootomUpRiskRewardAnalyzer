#!/usr/bin/env python3
"""How far each LIN 2014-2017 judgement call moves the classes: rebuild the 209 dates with one encoding changed (into a scratch
folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/lin/sens_lin_2014.py <scratch-out>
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
dates = B.weekly_dates("2014-01-01", "2017-12-31", sorted(raw), facts0["prints"])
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


def q416(lc_pct):
    """The fourth quarter of 2016 with a currency effect that puts its sales growth without currency at lc_pct."""
    def fn(f):
        p = next(p for p in f["prints"] if p["quarter"] == "Q4 2016")
        p["raw"].pop("fx_m")
        p["raw"]["lc_stated"], p["lc_pct"] = lc_pct, float(lc_pct)
    return facts(fn)


def roc_with_items(f):
    """Q2 and Q3 2017 on the return on capital that includes the charges, both sides from the same release."""
    by = {p["quarter"]: p for p in f["prints"]}
    for q, now, ago in (("Q2 2017", 11.5, 12.1), ("Q3 2017", 12.0, 11.6)):
        p = by[q]
        p["roc"] = p["raw"]["roc"] = now
        p["raw"]["roc_prior"], p["roc_bp"] = ago, round((now - ago) * 100 + 0.0, 1)


def ex_currency_guides(f):
    """The dollar sales guides without the currency effect each release or its successor states: about -3% (2014), -6% and -10% (2015)."""
    fx = {"Q4 2013 release": 3, "Q1 2014 release": 3, "Q2 2014 release": 3, "Q3 2014 release": 3, "Q4 2014 release": 6, "Q1 2015 release": 10}
    base = {2014: 11.925, 2015: 12.273}
    for g in f["guides"]:
        if g["doc"] in fx and "rev_guide_usd_b" in g:
            g["rev_guide_usd_b"] = [round(x + base[g["fy"]] * fx[g["doc"]] / 100, 3) for x in g["rev_guide_usd_b"]]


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
G = 'ge, gr, gq = stated("eps_guide"), stated("rev_guide_pct", "rev_guide_usd_b"), stated("q_eps_guide")'
G15 = G + "\n    gr = None if gr and gr['published'] < latest['published'] else gr"
GAAP = {"2005": 2.22, "2008": 3.80, "2009": 4.01, "2010": 3.84, "2011": 5.45, "2012": 5.61, "2013": 5.87, "2014": 5.73, "2015": 5.35, "2016": 5.21}
V = {
    "main": (facts0, engine0, ()),
    "a five-year P/E window": (facts0, engine0, ((W, W.replace("10", "5")),)),
    "GAAP EPS in the history (all ten adjusted years)": (history(GAAP), engine0, ()),
    "FY2013-FY2016 alone at GAAP ($5.87, $5.73, $5.35, $5.21)": (history({y: e for y, e in GAAP.items() if y >= "2013"}), engine0, ()),
    "FY2010 alone at GAAP ($3.84)": (history({"2010": 3.84}), engine0, ()),
    "FY2005 at the $2.42 the FY2009 10-K prints, with pro forma option expense": (history({"2005": 2.42}), engine0, ()),
    "last year's EPS instead of the EPS guides": (facts0, engine0, ((G, G + "\n    ge = None"),)),
    "BASE on the latest quarter's sales growth without currency throughout, no guide used": (facts0, engine0, ((G, G + "\n    gr = None"),)),
    "the April 2015 sales guide dropped once a later release gives none (Q2 2015 on)": (facts0, engine0, ((G, G15),)),
    "the 2014 and 2015 sales guides without their stated currency effect": (facts(ex_currency_guides), engine0, ()),
    "BASE on 0% where no sales guide exists (2016-2017)":
        (facts0, engine0, (("        fwd_kind = f\"no {fy_now} sales guide{none}", "        fwd = [0.0, 0.0]\n        fwd_kind = f\"no {fy_now} sales guide{none}"),)),
    "Q4 2016's sales growth at the release's 2% without currency and cost pass-through": (q416(2), engine0, ()),
    "Q4 2016's missing sales growth without currency at the BEAR threshold": (q416(TH["lc"][0]), engine0, ()),
    "Q4 2016's missing sales growth without currency at the BULL threshold": (q416(TH["lc"][2]), engine0, ()),
    "Q2 and Q3 2017 return on capital with the charges": (facts(roc_with_items), engine0, ()),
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
