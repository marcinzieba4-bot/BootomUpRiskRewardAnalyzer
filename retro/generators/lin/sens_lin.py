#!/usr/bin/env python3
"""How far each LIN 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (into a scratch
folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/lin/sens_lin.py <scratch-out>
"""
import collections, contextlib, copy, io, json, multiprocessing, os, runpy, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_lin as B  # noqa: E402
import retro_tool as T  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series("LIN"), B.load_series("^GSPC")
dates = B.weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()
SRC = open(B.__file__, encoding="utf-8").read()


def module(old, new):
    """A copy of build_lin with one piece of its source replaced (the module on disk is untouched)."""
    assert SRC.count(old) == 1, old
    m = types.ModuleType("build_lin_variant")
    m.__file__ = B.__file__
    exec(compile(SRC.replace(old, new), B.__file__, "exec"), m.__dict__)
    return m


def facts(fn):
    f = copy.deepcopy(facts0)
    fn(f)
    return f


def history(over):
    """The history's EPS replaced for the years in `over` (per share as each filing prints it, before the split to 2002)."""
    def fn(f):
        for v in f["history_vintages"]:
            v["eps_normalized"].update({y: e for y, e in over.items() if y in v["eps_normalized"]})
        for p in f["prints"]:
            if str(p.get("fy_actual", {}).get("fy")) in over:
                p["fy_actual"]["eps_normalized"] = over[str(p["fy_actual"]["fy"])]
    return facts(fn)


def usd(add):
    """2009's sales guide without the currency (and pass-through) effect the Q1 2009 release states, from that release on."""
    def fn(f):
        for g in f["guides"]:
            if g["fy"] == 2009 and g["published"] >= "2009-04-29":
                g["rev_guide_usd_b"] = [round(x + add / 100 * 10.796, 5) for x in g["rev_guide_usd_b"]]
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
W = "d > minus_years(as_of, 10) and (not h"
G = 'ge, gr, gq = stated("eps_guide"), stated("rev_guide_pct", "rev_guide_usd_b"), stated("q_eps_guide")'
V = {
    "main": (facts0, engine0, None),
    "a five-year P/E window": (facts0, engine0, (W, W.replace("10", "5"))),
    "GAAP EPS in the history (FY1997 $2.53, FY2005 $2.22, FY2008 $3.80)": (history({"1997": 2.53, "2005": 2.22, "2008": 3.80}), engine0, None),
    "FY2000 and FY2001 without their charges (derived: $2.98 and $2.99 before the split)":
        (history({"2000": 1.49, "2001": 1.495}), engine0, None),
    "FY2005 at the $2.42 'comparable' with option expense (derived from the Q4 2006 release's 24%)": (history({"2005": 2.42}), engine0, None),
    "BASE on the latest quarter's sales growth without currency, no guide used":
        (facts0, engine0, (G, G + "\n    gr = None")),
    "BASE on the 2009 guide without the stated 9% currency effect": (usd(9), engine0, None),
    "BASE on the 2009 guide without the stated currency and pass-through effects (12%)": (usd(12), engine0, None),
    "last year's EPS instead of the EPS guides": (facts0, engine0, (G, G + "\n    ge = None")),
    "every data signal at its BEAR value": (facts0, signals([TH[k][0] for k in ("lc", "eps", "sales", "op_margin", "roc")]), None),
    "every data signal at its XBULL value": (facts0, signals([TH[k][3] for k in ("lc", "eps", "sales", "op_margin", "roc")]), None),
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
