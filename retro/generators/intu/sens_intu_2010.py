#!/usr/bin/env python3
"""How far each INTU 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/intu/sens_intu_2010.py <scratch-out> [--part 1/2]
"""
import contextlib, copy, io, json, multiprocessing, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
K, N = map(int, (sys.argv[sys.argv.index("--part") + 1] if "--part" in sys.argv else "1/1").split("/"))
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_intu as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
for k in ("history_vintages", "prints", "guides", "dividends"):
    facts0[k] = [x for x in facts0[k] if x["published"] <= "2013-12-31"]
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("INTU"), load_series("^GSPC")
dates = weekly_dates("2010-01-04", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()
SRC = open(B.__file__, encoding="utf-8").read()


def variant_source(*pairs):
    src = SRC
    for old, new in pairs:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    return src


def classify_all(args):
    name, facts, engine, src = args
    m = types.ModuleType("build_intu_variant")
    m.__file__ = B.__file__
    exec(compile(src, B.__file__, "exec"), m.__dict__)
    out = os.path.join(OUT, str(os.getpid()))
    shutil.rmtree(out, ignore_errors=True)
    res = {}
    for d in dates:
        with contextlib.redirect_stdout(io.StringIO()):
            m.build(d, facts, raw, spx, engine, out)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    shutil.rmtree(out)
    return name, res


V = [("main", facts0, engine0, SRC)]


def add(name, fn=None, engine=engine0, src=SRC):
    f = copy.deepcopy(facts0)
    if fn:
        fn(f)
    V.append((name, f, engine, src))


def shift(g, x):
    g["eps_guide"] = [round(e - x, 2) for e in g["eps_guide"]]


def no_gain(f):       # derived: $0.11 (IRES), $0.11 (Intuit Websites, from the February 2013 range on), $46M over the diluted shares (IFS)
    for g in f["guides"]:
        if g.get("eps_guide") and "2010-01-01" < g["published"]:
            if g["fy"] == 2010 or (g["fy"] == 2013 and g["published"] >= "2013-02-22"):
                shift(g, 0.11)
            elif g["fy"] == 2014:
                shift(g, 0.16)


def one(f, dname):
    return next(g for g in f["guides"] if g["doc"] == dname)


def rebase(g, prior):
    g.pop("yoy_stated", None), g.pop("growth_quote", None)
    g.update(prior_sales_m=prior, yoy_pct=[round((x / prior - 1) * 100 + 0.0, 1) for x in g["level_m"]])


def q4fy09(f):        # the figure first printed in August 2010: what the May 2010 dates could not know
    rebase(one(f, "Q3 FY10 release"), 457.0)


def as_it_stands(f):  # every seam against the latest filing's figure, the business sold still in it
    for d, p in (("Q2 FY10 release", 1434.408), ("Q4 FY10 release", 493.0), ("Q4 FY12 release", 594.0), ("8-K of 2013-08-01", 651.0),
                 ("Q4 FY13 release", 647.0)):
        rebase(one(f, d), p)


def stated_only(f):   # the documents' own rates kept after the 10-K prints the quarter
    for g in f["guides"]:
        g.pop("prior_updates", None)


def no_8k(f):
    f["guides"] = [g for g in f["guides"] if not g["doc"].startswith("8-K")]


def total_eps(f):
    for v in f["history_vintages"]:
        v["eps_normalized"] = dict(v["eps_total"])
    for p in f["prints"]:
        if p.get("fy_actual"):
            p["fy_actual"]["eps_normalized"] = p["fy_actual"]["eps_total"]


FIRST = {"2008": (1.32, 2.993), "2009": (1.35, 3.109), "2010": (1.66, 3.455), "2011": (2.0, 3.851), "2012": (2.52, 4.151)}


def not_recast(f):    # each year as its own 10-K first reported it
    for v in f["history_vintages"][5:]:
        for y, (e, r) in FIRST.items():
            if y != max(v["eps_normalized"]):
                v["eps_normalized"][y], v["revenue_usd_b"][y] = e, r


def fy2002(f):
    for v in f["history_vintages"]:
        if max(v["eps_normalized"]) < "2012":
            v["eps_normalized"] = {"2002": 0.12, **v["eps_normalized"]}
            v["eps_published"]["2002"] = "2006-09-15"
            v["revenue_usd_b"] = {"2002": 1.310325, **v["revenue_usd_b"]}
            v["diluted_shares_m"] = {"2002": 217.897, **v["diluted_shares_m"]}
            v["shares_sources"]["2002"] = "IN8"
            v["eps_first_excluded"].pop("2002")
            v["pe_window_start"] = "2001-08-01"


def dollar_margin(f):
    for g in f["guides"]:
        g.update(op_margin_guide_pct=[round(sum(g["op_income_guide_m"]) / sum(g["rev_guide_m"]) * 100, 2)] * 2, margin_row="(derived)")


def no_div(f):
    f["dividends"] = []
    for v in f["history_vintages"]:
        v["dividend_annual"] = 0.0


add("the GAAP ranges less the gains on businesses sold (derived figures)", no_gain)
add("Q4 FY10's range against Q4 FY09 without real estate, first printed in August 2010", q4fy09)
add("every range against the latest filing's year-ago figure as it stands", as_it_stands)
add("the documents' own growth rates kept after the 10-K", stated_only)
add("the three 8-Ks between releases left out", no_8k)
add("total GAAP EPS, discontinued operations included, in the history", total_eps)
add("no recast of FY2008-FY2012 in the FY2012 and FY2013 vintages", not_recast)
add("FY2002 kept at GAAP $0.12, the window from August 2001", fy2002,
    src=variant_source(('assert first == max(int(y) for y in v["eps_first_excluded"]) + 1 or', 'assert True or')))
add("a margin step derived from the dollar ranges", dollar_margin)
add("no dividend (display and the conservative case)", no_div)
add("no next-quarter range (BASE on the latest quarter's growth)",
    src=variant_source(('    fwd = list(g["yoy_pct"])\n', '    fwd = [latest["sales_pct"]] * 2\n')))
add("a three-year P/E window", src=variant_source(('d > minus_years(as_of, 10) and d >= h["pe_window_start"]', 'd > minus_years(as_of, 3)')))
add("a five-year P/E window", src=variant_source(('d > minus_years(as_of, 10) and d >= h["pe_window_start"]', 'd > minus_years(as_of, 5)')))
for lab, vals in (("BEAR", ("-18.0", "-9.0", "-840.0", "11.0", "-1540.0")), ("XBULL", ("36.0", "158.0", "300.0", "-16.0", "1690.0"))):
    i0, i1 = engine0.index("SIGNALS = ["), engine0.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = engine0[i0:i1]
    for key, val in zip(('float(LATEST["sales_pct"])', 'float(LATEST["deferred_pct"])', 'float(LATEST["gross_margin_bp"])', 'float(LATEST["opex_gap_pp"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    add(f"every data signal at its {lab} value", engine=engine0[:i0] + blk + engine0[i1:])
V = V[:1] + V[1:][K - 1::N]

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    with multiprocessing.get_context("fork").Pool(4) as pool:
        R = dict(pool.map(classify_all, V, chunksize=1))
    base = R["main"]
    for name, *_ in V:
        r = R[name]
        ch = [d for d in dates if r[d][0] != base[d][0]]
        mv = {}
        for d in ch:
            k = f"{base[d][0]}->{r[d][0]}"
            mv[k] = mv.get(k, 0) + 1
        if name == "main":
            print("main:", {s: sum(x[0] == s for x in r.values()) for s in {x[0] for x in r.values()}}, {s: sum(x[1] == s for x in r.values()) for s in {x[1] for x in r.values()}})
            on_disk = {d: json.load(open(os.path.join(B.OUT, d, "analysis.json")))["classification"]["price_state"] for d in dates}
            assert all(on_disk[d] == r[d][0] for d in dates), "the main case differs from the committed analyses"
        else:
            print(f"{name}: {len(ch)} classes, {sum(base[d][1] != r[d][1] for d in dates)} tiers {mv or ''} {(ch[0], ch[-1]) if ch else ''}")
