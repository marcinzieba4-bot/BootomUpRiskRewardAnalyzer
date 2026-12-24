#!/usr/bin/env python3
"""How far each LIN 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (into a scratch
folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/lin/sens_lin_2010.py <scratch-out>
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
dates = B.weekly_dates("2010-01-04", "2013-12-31", sorted(raw), facts0["prints"])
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


def q412(lc_pct):
    """The fourth quarter of 2012 with a currency effect that puts its sales growth without currency at lc_pct."""
    def fn(f):
        p = next(p for p in f["prints"] if p["quarter"] == "Q4 2012")
        p["raw"].pop("fx_m")
        p["raw"]["fx_pct"], p["fx_source"] = round(p["sales_pct"] - lc_pct, 1), p["source"]
        p["lc_pct"] = B.lc_of(p["raw"])
    return facts(fn)


def underlying(f):
    for g in f["guides"]:
        if g["doc"] == "Q4 2011 release":
            g["rev_guide_pct"] = [8, 12]


def roc_as_released(f):
    """The year-ago return on capital as the year-ago release printed it, before the method changed."""
    by = {p["quarter"]: p for p in f["prints"]}
    for q in ("Q4 2012", "Q1 2013", "Q2 2013"):
        p = by[q]
        p["raw"]["roc_prior"] = by[f"{q[:3]}{int(q[3:]) - 1}"]["roc"]
        p["roc_bp"] = round((p["roc"] - p["raw"]["roc_prior"]) * 100 + 0.0, 1)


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
L = 'fwd = [latest["lc_pct"]] * 2'
LP = 'fwd = [latest["lc_pct"] if latest["lc_pct"] is not None else public[i - 1]["lc_pct"]] * 2'
V = {
    "main": (facts0, engine0, ()),
    "a five-year P/E window": (facts0, engine0, ((W, W.replace("10", "5")),)),
    "GAAP EPS in the history (FY2005 $2.22, FY2008 $3.80, FY2009 $4.01, FY2010 $3.84, FY2011 $5.45, FY2012 $5.61)":
        (history({"2005": 2.22, "2008": 3.80, "2009": 4.01, "2010": 3.84, "2011": 5.45, "2012": 5.61}), engine0, ()),
    "FY2010 alone at GAAP ($3.84)": (history({"2010": 3.84}), engine0, ()),
    "FY2000 and FY2001 without their charges (derived: $1.49 and $1.495 after the split)":
        (history({"2000": 1.49, "2001": 1.495}), engine0, ()),
    "FY2005 at the $2.42 the FY2009 10-K prints, with pro forma option expense": (history({"2005": 2.42}), engine0, ()),
    "BASE on the latest quarter's sales growth without currency, no guide used (Q4 2012: the quarter before)":
        (facts0, engine0, ((G, G + "\n    gr = None"), (L, LP))),
    "BASE on the 'underlying' 8-12% of the Q4 2011 release": (facts(underlying), engine0, ()),
    "last year's EPS instead of the EPS guides": (facts0, engine0, ((G, G + "\n    ge = None"),)),
    "Q4 2012's missing sales growth without currency at the BEAR threshold": (q412(TH["lc"][0]), engine0, ()),
    "Q4 2012's missing sales growth without currency at the BULL threshold": (q412(TH["lc"][2]), engine0, ()),
    "the year-ago return on capital as first released (Q4 2012 to Q2 2013)": (facts(roc_as_released), engine0, ()),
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
