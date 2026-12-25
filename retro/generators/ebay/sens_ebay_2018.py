#!/usr/bin/env python3
"""How far each EBAY 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/ebay/sens_ebay_2018.py <scratch-out> [--part 1/4] [--only WORDS]
"""
import contextlib, copy, io, json, os, re, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
K, N = map(int, sys.argv[sys.argv.index("--part") + 1].split("/")) if "--part" in sys.argv else (1, 1)
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_ebay as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("EBAY"), load_series("^GSPC")
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()
SRC = open(B.__file__, encoding="utf-8").read()


def variant_source(*pairs):
    src = SRC
    for old, new in pairs:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    return src


def classify_all(facts, engine, src):
    m = types.ModuleType("build_ebay_variant")
    m.__file__ = B.__file__
    exec(compile(src, B.__file__, "exec"), m.__dict__)
    out, res = os.path.join(OUT, f"part{os.getpid()}"), {}
    shutil.rmtree(out, ignore_errors=True)
    for d in dates:
        with contextlib.redirect_stdout(io.StringIO()):
            m.build(d, facts, raw, spx, engine, out)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    shutil.rmtree(out)
    return res


V = []


def add(name, fn=None, engine=engine0, src=SRC):
    f = copy.deepcopy(facts0)
    if fn:
        fn(f)
    V.append((name, f, engine, src))


def year_at(eps, since="2008-01-01", drop=()):     # years at other figures (an excluded year returns), in filings published from 'since' on
    def fn(f):
        for v in f["history_vintages"]:
            if v["published"] < since:
                continue
            for y, e in eps.items():
                if y in v["revenue_usd_b"]:
                    v.get("eps_excluded", {}).pop(y, None)
                    v["eps_normalized"][y] = e
                    v["eps_published"].setdefault(y, v["published"])
            v["eps_normalized"] = dict(sorted(v["eps_normalized"].items()))
        for p in f["prints"]:
            if p.get("fy_actual") and str(p["fy"]) in eps and p["published"] >= since:
                p["fy_actual"]["eps_normalized"] = eps[str(p["fy"])]
    return fn


def guide_range(when, rng):
    def fn(f):
        n = 0
        for g in f["guides"]:
            if when(g):
                g["eps_guide"], n = rng, n + 1
        assert n
    return fn


def non_gaap(f):          # the company's non-GAAP EPS and ranges; each year as the filing in force last gives it
    year_at({"2008": 1.71, "2009": 1.58, "2010": 1.73, "2011": 2.03, "2012": 2.36, "2013": 2.71, "2014": 1.89, "2015": 1.83, "2016": 1.88, "2017": 2.00, "2018": 2.32, "2019": 2.83, "2020": 3.41}, "2017-01-01")(f)
    year_at({"2019": 2.29}, "2020-10-02")(f)
    for g in f["guides"]:
        if g.get("eps_guide"):
            g["eps_guide"] = g["eps_non_gaap"]


FXN = {"Q1 FY18": (7, 9), "Q2 FY18": (6, 8), "Q3 FY18": (5, 7), "Q4 FY18": (4, 5), "Q1 FY19": (0, 2), "Q2 FY19": (2, 4), "Q3 FY19": (1, 3), "Q4 FY19": (-1, 1), "Q1 FY20": (-1, 1),
       "Q2 FY20": (2, 6), "Q3 FY20": (14, 17), "Q4 FY20": (19, 22), "Q1 FY21": (35, 37), "Q2 FY21": (8, 10), "Q3 FY21": (6, 8), "Q4 FY21": (3, 5)}      # the releases' own currency-neutral growth


def fx_neutral(f):
    for g in f["guides"]:
        if g["quarter"] in FXN and g["level_m"] and not (g.get("updates") and g["quarter"] == "Q2 FY20"):      # the update of June 4, 2020 gives none
            g["yoy_pct"] = [float(x) for x in FXN[g["quarter"]]]


def year_out(y, since):
    def fn(f):
        for v in f["history_vintages"]:
            if v["published"] >= since and y in v["eps_normalized"]:
                v["eps_normalized"].pop(y), v["eps_published"].pop(y)
                v["eps_excluded"][y] = {}
        for p in f["prints"]:
            if p.get("fy_actual") and str(p["fy"]) == y and p["published"] >= since:
                p["fy_actual"]["eps_normalized"] = None
    return fn


RECASTS = ("2020-04-09", "2020-10-02", "2021-07-14")


def no_recasts(f):
    f["history_vintages"] = [v for v in f["history_vintages"] if v["published"] not in RECASTS]
    f["print_recasts"] = [r for r in f["print_recasts"] if r["published"] not in RECASTS]


def four_quarters(f):     # 2021 on four times the guided quarter's GAAP EPS
    for g in f["guides"]:
        if g["fy"] == 2021:
            g.update(eps_guide=[round(4 * x, 2) for x in g["eps_q_gaap"]], eps_row="four times the quarter", eps_non_gaap=g["eps_q_non_gaap"], rev_guide_m=[4 * x for x in g["level_m"]], rev_quote="four times the quarter")


def first_quarter_as_reported(f):
    g = next(g for g in f["guides"] if g["published"] == "2018-02-01")
    g.update(prior_sales_m=2217.0, yoy_pct=[round((x / 2217 - 1) * 100, 1) for x in g["level_m"]])


def from_year(y0):
    def fn(f):
        for v in f["history_vintages"]:
            v["pe_window_start"] = f"{y0}-01-01"
            v["eps_normalized"] = {y: e for y, e in v["eps_normalized"].items() if int(y) >= y0}
    return fn


TEN = 'ys == set(range(max(ys) - HISTORY_YEARS + 1, max(ys) + 1))'
WIN = 'd > minus_years(as_of, 10) and d >= h["pe_window_start"]'
PXL = '        px = {d: tuple(v * k for v in hlc) if d < dist["effective"] else hlc for d, hlc in px.items()}\n'
PEL = '    pe = {d: px[d][2] / eps[fy(d)] for d in window}\n'
drop = lambda day: (lambda f: f.update(guides=[g for g in f["guides"] if g["published"] != day]))
add("the distribution of PayPal read as a split (Yahoo's factor kept)", src=variant_source((PXL, "        pass\n")))
add("the P/E window from the distribution on", src=variant_source((WIN, 'd > minus_years(as_of, 10) and d >= dist["effective"]')))
add("one footing: window days of FY2011-FY2015 before the distribution priced without PayPal", src=variant_source(
    (PEL, '    pe = {d: px[d][2] / (k if "2011-01-01" <= d < dist["effective"] else 1) / eps[fy(d)] for d in window}\n')))
add("the history and the window from FY2012 (no year with PayPal in its EPS)", from_year(2012), src=variant_source((TEN, "True")))
add("FY2017 at $1.56 (its income without the listed items over its non-GAAP share count, derived)", year_at({"2017": 1.56}, "2018-01-01"))
add("FY2016 and FY2017 at derived figures ($1.13, $1.56)", year_at({"2016": 1.13, "2017": 1.56}, "2017-01-01"))
add("FY2018 out from its own release", year_out("2018", "2019-01-30"))
add("FY2018 out from the FY2020 10-K (the close call)", year_out("2018", "2021-02-05"))
add("FY2020 out from its own release (2021 on FY2020's $3.54, $3.46 all the same)", year_out("2020", "2021-02-04"), src=variant_source(
    ("        assert last_fy == cur_fy - 1, (as_of", "        eps_hist, last_fy = {**eps_hist, 2020: 3.54 if as_of < '2021-07-14' else 3.46}, 2020\n        assert last_fy == cur_fy - 1, (as_of"),
    ("    eps = {**eps_hist, cur_fy: eps_now} ", "    eps_hist.pop(2020, None) if cur_fy == 2021 else None\n    eps = {**eps_hist, cur_fy: eps_now} ")))
add("the three recast 8-Ks unused until the next 10-K or release", no_recasts)
add("2021 on four times the guided quarter's EPS", four_quarters)
add("the October 2018 range unused (July's $1.91-2.01 stands)", guide_range(lambda g: g["published"] == "2018-10-31", [1.91, 2.01]))
add("the first quarter of 2018 against the year-ago figure as first reported", first_quarter_as_reported)
add("the update of February 13, 2020 ignored", drop("2020-02-14"))
add("the update of June 4, 2020 ignored", drop("2020-06-04"))
add("non-GAAP EPS from FY2008, non-GAAP ranges", non_gaap)
add("currency-neutral growth guides", fx_neutral, src=variant_source(("        check_guide(g)\n", "        pass\n")))
add("a five-year P/E window", src=variant_source((WIN, "d > minus_years(as_of, 5)")))
add("a three-year P/E window", src=variant_source((WIN, "d > minus_years(as_of, 3)")))
add("BASE on the latest quarter's revenue growth", src=variant_source(('    fwd = list(g["yoy_pct"])\n', '    fwd = [latest["sales_pct"]] * 2\n')))
add("no net buyback in BASE", engine=engine0.replace("FWD_MID + MARGIN_CONTRIB + BUYBACK,", "FWD_MID + MARGIN_CONTRIB,"))
for lab, vals in (("BEAR", ("-10.0", "-29.0", "-1450.0", "82.0", "-3420.0")), ("XBULL", ("161.0", "1257.0", "410.0", "-27.0", "1060.0"))):
    i0, i1 = engine0.index("SIGNALS = ["), engine0.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = engine0[i0:i1]
    for key, val in zip(('float(LATEST["sales_pct"])', 'float(LATEST["gmv_pct"])', 'float(LATEST["gross_margin_bp"])', 'float(LATEST["opex_gap_pp"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    add(f"every data signal at its {lab} value", engine=engine0[:i0] + blk + engine0[i1:])

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    disk = {d: json.load(open(os.path.join(B.OUT, d, "analysis.json"))) for d in dates}
    base = {d: (a["classification"]["price_state"], a["legacy_signal_short"]) for d, a in disk.items()}
    if K == 1 and "--only" not in sys.argv:
        assert classify_all(facts0, engine0, SRC) == base, "the main case differs from the committed analyses"
        print("main case reproduces the committed classes", flush=True)
    if "--only" in sys.argv:          # the variants whose name holds the given words
        V = [v for v in V if sys.argv[sys.argv.index("--only") + 1] in v[0]]
    for name, f, engine, src in V[K - 1::N]:
        r = classify_all(f, engine, src)
        ch = [d for d in dates if r[d][0] != base[d][0]]
        mv = {}
        for d in ch:
            k = f"{base[d][0]}->{r[d][0]}"
            mv[k] = mv.get(k, 0) + 1
        print(f"{name}: {len(ch)} classes, {sum(base[d][1] != r[d][1] for d in dates)} tiers {mv or ''} {(ch[0], ch[-1]) if ch else ''}", flush=True)
