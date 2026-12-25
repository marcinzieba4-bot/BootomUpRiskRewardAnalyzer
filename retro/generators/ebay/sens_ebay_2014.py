#!/usr/bin/env python3
"""How far each EBAY 2014-2017 judgement call moves the classes: rebuild the 208 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/ebay/sens_ebay_2014.py <scratch-out> [--part 1/4] [--only WORDS]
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


def non_gaap(f):          # the company's non-GAAP EPS from FY2006 and its non-GAAP ranges; 2014-2016 without PayPal once the releases give them so
    x = {"2006": 1.05, "2007": 1.53, "2008": 1.71, "2009": 1.58, "2010": 1.73, "2011": 2.03, "2012": 2.36, "2013": 2.71, "2014": 2.95, "2015": 1.83, "2016": 1.88}
    year_at(x)(f)
    year_at({"2014": 1.89}, "2016-02-02")(f)
    for g in f["guides"]:
        if g.get("eps_guide"):
            g["eps_guide"] = g["eps_non_gaap"]


def fx_neutral(f):        # after the distribution, the company's own currency-neutral growth in place of the dollar range's
    n = 0
    for g in f["guides"]:
        m = re.search(r"FX-Neutral growth of (\d+)% - (\d+)%", g["quote"])
        if m and g["level_m"]:
            g["yoy_pct"], n = [float(x) for x in m.groups()], n + 1
    assert n == 10, n


def from_year(y0, since):
    def fn(f):
        for v in f["history_vintages"]:
            if v["published"] >= since:
                v["pe_window_start"] = f"{y0}-01-01"
                v["eps_normalized"] = {y: e for y, e in v["eps_normalized"].items() if int(y) >= y0}
    return fn


def alone_early(f):       # the guide for eBay alone from the release's own day
    i = next(i for i, g in enumerate(f["guides"]) if g["published"] == "2015-07-16" and "from" not in g)
    f["guides"][i] = {k: x for k, x in f["guides"][i + 1].items() if k != "from"}


def summed(f):            # the two companies' ranges added for the one date before the distribution
    g = next(g for g in f["guides"] if g["published"] == "2015-07-16" and "from" not in g)
    g.update(eps_guide=[2.29, 2.40], eps_row="sum", eps_non_gaap=[2.95, 3.04])


TEN = 'ys == set(range(max(ys) - HISTORY_YEARS + 1, max(ys) + 1))'
WIN = 'd > minus_years(as_of, 10) and d >= h["pe_window_start"]'
PXL = '        px = {d: tuple(v * k for v in hlc) if d < dist["effective"] else hlc for d, hlc in px.items()}\n'
PEL = '    pe = {d: px[d][2] / eps[fy(d)] for d in window}\n'
add("the distribution read as a split (Yahoo's factor kept)", src=variant_source((PXL, "        pass\n")))
add("the P/E window from the distribution on", src=variant_source((WIN, 'd > minus_years(as_of, 10) and d >= (dist["effective"] if dist else h["pe_window_start"])')))
add("one footing: from the FY2015 10-K on, window days of FY2011-FY2015 priced without PayPal", src=variant_source(
    (PEL, '    pe = {d: px[d][2] / (k if dist and h["published"] >= "2016-02-02" and "2011-01-01" <= d < dist["effective"] else 1) / eps[fy(d)] for d in window}\n')))
add("linked bases: each window day before the distribution on the EPS of the whole company", src=variant_source(
    (PEL, '    old_ = {2012: 1.99, 2013: 2.18, 2015: 2.245}\n    pe = {d: px[d][2] / (old_.get(fy(d), eps[fy(d)]) if dist and d < dist["effective"] else eps[fy(d)]) for d in window}\n')))
add("the January 2014 range kept (the tax charge out of the current year)", guide_range(lambda g: g["fy"] == 2014 and g.get("eps_guide") == [0.04, 0.09], [2.40, 2.45]))
add("FY2014 kept at $0.04 under the FY2014 10-K", lambda f: [
    (v["eps_excluded"].pop("2014"), v["eps_normalized"].update({"2014": 0.04}), v["eps_published"].update({"2014": v["published"]})) for v in f["history_vintages"] if v["published"] == "2015-02-06"])
add("FY2014 at $2.44 (its net income without the tax charge over its shares, derived), $1.74 without PayPal", lambda f: (year_at({"2014": 2.44})(f), year_at({"2014": 1.74}, "2016-02-02")(f)))
add("FY2011 kept at $2.11 on the restated basis", year_at({"2011": 2.11}, "2016-02-02"))
add("FY2016 kept at $6.37", year_at({"2016": 6.37}))
add("FY2016 at $1.13 (its income without the listed items over its shares, derived)", year_at({"2016": 1.13}))
add("the ranges of October and November 2016 with the share-sale gain unused (July's $1.60-1.65 stands)", guide_range(lambda g: g["fy"] == 2016 and g["published"] >= "2016-10-20", [1.60, 1.65]))
add("the guide for eBay alone from 2015-07-16", alone_early)
add("the ranges for eBay and PayPal added on 2015-07-17", summed)
add("the 8-K of August 14, 2015 ignored (the second quarter with PayPal in the signals)", lambda f: f.update(print_recasts=f["print_recasts"][:1]))
add("the restated years unused until the FY2016 10-K", lambda f: f.update(history_vintages=[
    dict(v, **{k: {**{y: x for y, x in v[k].items() if y == "2015"}, **{y: x for y, x in W[k].items() if int(y) >= 2006}} for k in ("eps_normalized", "eps_published", "revenue_usd_b", "diluted_shares_m", "shares_published")},
         eps_excluded={"2007": {}, "2014": {}}) if v["published"] == "2016-02-02" else v for W in [next(w for w in f["history_vintages"] if w["published"] == "2015-02-06")] for v in f["history_vintages"]]))
add("the history and the window from FY2011 once restated (no seam)", from_year(2011, "2016-02-02"), src=variant_source((TEN, "True")))
add("non-GAAP EPS from FY2006, non-GAAP ranges", non_gaap)
add("currency-neutral growth guides after the distribution", fx_neutral, src=variant_source(("        check_guide(g)\n", "        pass\n")))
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
