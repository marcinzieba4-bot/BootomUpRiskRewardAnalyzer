#!/usr/bin/env python3
"""How far each EBAY 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/ebay/sens_ebay_2022.py <scratch-out> [--part 1/4] [--only WORDS]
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
dates = weekly_dates("2022-01-03", "2026-12-18", sorted(raw), facts0["prints"])
assert len(dates) == 259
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
    year_at({"2011": 2.03, "2012": 2.36, "2013": 2.71, "2014": 1.89, "2015": 1.83, "2016": 1.88, "2017": 2.00, "2018": 2.32, "2019": 2.29, "2020": 3.41}, "2021-02-05")(f)
    year_at({"2020": 3.32, "2021": 4.02}, "2022-02-24")(f)
    year_at({"2022": 4.11}, "2023-02-23")(f)
    year_at({"2023": 4.24}, "2024-02-28")(f)
    year_at({"2024": 4.88}, "2025-02-27")(f)
    year_at({"2025": 5.52}, "2026-02-19")(f)
    for g in f["guides"]:
        if g.get("eps_guide"):
            g["eps_guide"] = g["eps_non_gaap"]


FXN = {"Q1 FY22": (-7, -5), "Q2 FY22": (-9, -7), "Q3 FY22": (-5, -2), "Q4 FY22": (-4, -1), "Q1 FY23": (0, 2), "Q2 FY23": (1, 4), "Q3 FY23": (2, 4), "Q4 FY23": (-1, 2), "Q1 FY24": (0, 2), "Q2 FY24": (-1, 1),
       "Q3 FY24": (1, 3), "Q4 FY24": (-1, 1), "Q1 FY25": (-1, 1), "Q2 FY25": (-1, 2), "Q3 FY25": (3, 5), "Q4 FY25": (8, 10), "Q1 FY26": (13, 15), "Q2 FY26": (8, 10), "Q3 FY26": (8, 10), "Q4 FY26": (7, 9)}      # the releases' own currency-neutral growth


def fx_neutral(f):
    for g in f["guides"]:
        if g["quarter"] in FXN and g["published"] > "2022":
            g["yoy_pct"] = [float(x) for x in FXN[g["quarter"]]]


def no_loss_guides(f):        # the last range above zero stands
    n = 0
    for g in f["guides"]:
        if g.get("eps_guide") and sum(g["eps_guide"]) < 0:
            g.pop("eps_guide"), g.pop("eps_row"), g.pop("eps_non_gaap")
            n += 1
    assert n == 3


def four_quarters(f, only_standing=True):     # four times the guided quarter's GAAP EPS wherever no year's range above zero is in force
    for g in f["guides"]:
        if g["published"] > "2022" and (not g.get("eps_guide") or sum(g["eps_guide"]) < 0):
            g.update(eps_guide=[round(4 * x, 2) for x in g["eps_q_gaap"]], eps_row="four times the quarter", eps_non_gaap=g["eps_q_non_gaap"])
            if not g.get("rev_guide_m"):
                g.update(rev_guide_m=[4 * x for x in g["level_m"]], rev_quote="four times the quarter")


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
add("the history and the window from FY2018", from_year(2018), src=variant_source((TEN, "True")))
add("the guided losses dropped (February 2022's $3.15-3.35 stands)", no_loss_guides)
add("four times the guided quarter's EPS wherever no yearly range above zero is in force", four_quarters)
DER = {"2021": 3.89, "2022": 4.59, "2023": 2.16}
add("FY2021, FY2022 and FY2023 at derived figures ($3.89, $4.59, $2.16: income without the listed items, before their tax, over the diluted shares of the non-GAAP table)", year_at(DER, "2022-02-24"))
add("FY2021 kept at $0.38", year_at({"2021": 0.38}, "2022-02-24"))
add("FY2023 kept at $5.21", year_at({"2023": 5.21}, "2024-02-28"))
add("the November 2023 range unused (FY2020's $3.46 stands)", guide_range(lambda g: g["published"] == "2023-11-08", [-2.0, -1.0]))      # read as a range that gives no P/E
add("FY2020 out too (FY2019's $1.68 stands where no range is in force)", year_out("2020", "2021-02-04"))
add("non-GAAP EPS from FY2011, non-GAAP ranges", non_gaap)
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
