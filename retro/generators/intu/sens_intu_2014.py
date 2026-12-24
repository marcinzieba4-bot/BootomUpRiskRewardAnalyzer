#!/usr/bin/env python3
"""How far each INTU 2014-2017 judgement call moves the classes: rebuild the 208 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/intu/sens_intu_2014.py <scratch-out> [--part 1/2]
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
    facts0[k] = [x for x in facts0[k] if x["published"] <= "2017-12-31"]
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("INTU"), load_series("^GSPC")
dates = weekly_dates("2014-01-06", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 208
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


def no_gain(f):       # derived: $46M (FY2014) and $173M (FY2016, "$0.68 per share" in the quarter; $0.65 over the year's shares) of gains on businesses sold
    for g in f["guides"]:
        if g["fy"] == 2014:
            shift(g, 0.16)
        elif g["doc"] == "Q3 FY16 release":
            shift(g, 0.65)


def no_charge(f):     # derived: the May 2015 range plus the goodwill charge's $0.93 a share
    shift(one(f, "Q3 FY15 release"), -0.93)


def eps_nongaap(f):   # the guide's own non-GAAP range as current-FY EPS against the GAAP history (a mixed basis; for the size of the choice only)
    for g in f["guides"]:
        if g["published"] >= "2014-01-01":
            g["eps_guide"] = [float(x) for x in g["eps_non_gaap"].replace("non-GAAP ", "").split(" to ")]


def no_fy2015(f):     # FY2015 out of the growth measures: its EPS put on the line between FY2014 and FY2016 or the FY2016 guide
    for v in f["history_vintages"]:
        if "2015" in v["eps_normalized"]:
            e = v["eps_normalized"]
            e["2015"] = round((e["2014"] + e["2016"]) / 2, 2) if "2016" in e else e["2014"]
    for p in f["prints"]:
        if p["quarter"] == "Q4 FY15":
            p["fy_actual"]["eps_normalized"] = 2.96


def one(f, dname):
    return next(g for g in f["guides"] if g["doc"] == dname)


def rebase(g, prior):
    g.pop("yoy_stated", None), g.pop("growth_quote", None)
    g.update(prior_sales_m=prior, yoy_pct=[round((x / prior - 1) * 100 + 0.0, 1) for x in g["level_m"]])


def as_it_stands(f):  # the August 2015 range against the year-ago release's figure, the businesses for sale still in it
    rebase(one(f, "Q4 FY15 release"), 672.0)


def stated_only(f):   # the documents' own rates kept after the 10-K prints the quarter
    for g in f["guides"]:
        g.pop("prior_updates", None)


def no_8k(f):
    f["guides"] = [g for g in f["guides"] if not (g["doc"].startswith("8-K") and g["published"] >= "2014-01-01")]


def total_eps(f):
    for v in f["history_vintages"]:
        v["eps_normalized"] = dict(v["eps_total"])
    for p in f["prints"]:
        if p.get("fy_actual"):
            p["fy_actual"]["eps_normalized"] = p["fy_actual"]["eps_total"]


FIRST = {"2011": (2.17, 3.449), "2012": (2.51, 3.808), "2013": (2.72, 4.171), "2014": (2.96, 4.506)}


def not_recast(f):    # FY2011-FY2014 as the FY2014 10-K had them, before the FY2015 10-K's recast
    for v in f["history_vintages"][8:]:
        for y, (e, r) in FIRST.items():
            if y in v["eps_normalized"]:
                v["eps_normalized"][y], v["revenue_usd_b"][y] = e, r


def dollar_margin(f):
    for g in f["guides"]:
        g.update(op_margin_guide_pct=[round(sum(g["op_income_guide_m"]) / sum(g["rev_guide_m"]) * 100, 2)] * 2, margin_row="(derived)")


def no_div(f):
    f["dividends"] = []
    for v in f["history_vintages"]:
        v["dividend_annual"] = 0.0


add("the GAAP ranges less the gains on businesses sold (derived figures)", no_gain)
add("the May 2015 range without the goodwill charge (derived: plus $0.93)", no_charge)
add("the non-GAAP ranges as current-FY EPS", eps_nongaap)
add("FY2015's EPS on the line between its neighbours (no fall, no rebound)", no_fy2015)
add("the August 2015 range against the year-ago figure as it stands", as_it_stands)
add("the document's own growth rates kept after the 10-K", stated_only)
add("the two 8-Ks between releases left out", no_8k)
add("total GAAP EPS, discontinued operations included, in the history", total_eps)
add("no recast of FY2011-FY2014 from the FY2015 vintage on", not_recast)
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
