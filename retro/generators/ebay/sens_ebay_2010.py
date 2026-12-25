#!/usr/bin/env python3
"""How far each EBAY 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/ebay/sens_ebay_2010.py <scratch-out> [--part 1/4] [--only WORDS]
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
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


def drop_year(*ys):       # a year out of the EPS history from its own Q4 release on, its days out of the window
    def fn(f):
        for v in f["history_vintages"]:
            for y in map(str, ys):
                if v["eps_normalized"].pop(y, None) is not None:
                    v["eps_published"].pop(y)
                    v.setdefault("eps_excluded", {})[y] = {"reason": "variant"}
        for p in f["prints"]:
            if p.get("fy_actual") and p["fy"] in ys:
                p["fy_actual"]["eps_normalized"] = None
    return fn


def year_at(eps):         # years of the history at other figures
    def fn(f):
        for v in f["history_vintages"]:
            v["eps_normalized"].update({y: e for y, e in eps.items() if y in v["eps_normalized"]})
        for p in f["prints"]:
            if p.get("fy_actual") and str(p["fy"]) in eps and p["fy_actual"]["eps_normalized"] is not None:
                p["fy_actual"]["eps_normalized"] = eps[str(p["fy"])]
    return fn


def guide_range(when, rng):
    def fn(f):
        for g in f["guides"]:
            if when(g):
                g["eps_guide"] = rng
    return fn


def non_gaap(f):          # the company's non-GAAP EPS from FY2006, its non-GAAP ranges
    x = {"2006": 1.05, "2007": 1.53, "2008": 1.71, "2009": 1.58, "2010": 1.73, "2011": 2.03, "2012": 2.36}
    for v in f["history_vintages"]:
        if v.pop("eps_excluded", None):
            v["eps_normalized"]["2007"], v["eps_published"]["2007"] = 0, "2008-02-29"
    year_at(x)(f)
    for p in f["prints"]:
        if p["quarter"] == "Q4 FY07":
            p["fy_actual"]["eps_normalized"] = x["2007"]
    for g in f["guides"]:
        if g.get("eps_guide"):
            g["eps_guide"] = g["eps_non_gaap"]


def ex_skype(f):          # the 2010 quarters' revenue guides as the company states their growth without Skype
    for g in f["guides"]:
        y = {"Q1 FY10": [12, 18], "Q2 FY10": [11, 14], "Q3 FY10": [4, 6]}.get(g["quarter"])
        if g["quarter"] == "Q4 FY10":       # no growth stated: the range against the year-ago revenue without Skype, $2,258.9M (Q4 FY10 release, one quarter later)
            y = [round((x / 2258.906 - 1) * 100, 1) for x in g["level_m"]]
        if y:
            g["yoy_pct"] = y


def no_joltid(f):         # the $343.2M settlement out of general and administrative expense and operating income
    for p in f["prints"]:
        s = {"Q4 FY09": "", "Q4 FY10": "_prior"}.get(p["quarter"])
        if s is None:
            continue
        r = p["raw"]
        r[f"opex{s}_k"] -= 343199
        r[f"op_income{s}_k"] += 343199
        g = lambda a, b: (a / b - 1) * 100
        om, om0 = r["op_income_k"] / r["sales_k"] * 100, r["op_income_prior_k"] / r["sales_prior_k"] * 100
        p.update(op_margin=round(om, 2), op_margin_bp=round((om - om0) * 100, 1), opex_pct=round(g(r["opex_k"], r["opex_prior_k"]), 1),
                 opex_gap_pp=round(g(r["opex_k"], r["opex_prior_k"]) - g(r["sales_k"], r["sales_prior_k"]), 1))


def from_year(y0):
    def fn(f):
        for v in f["history_vintages"]:
            v["pe_window_start"] = f"{y0}-01-01"
            v["eps_normalized"] = {y: e for y, e in v["eps_normalized"].items() if int(y) >= y0}
    return fn


TEN = 'ys == set(range(max(ys) - HISTORY_YEARS + 1, max(ys) + 1))'
WIN = 'd > minus_years(as_of, 10) and d >= h["pe_window_start"]'
gain = lambda g: g["fy"] == 2011 and "eps_guide_note" in g
add("FY2009 out by the gain alone", drop_year(2009))
add("FY2011 out by the gain alone", drop_year(2011))
add("FY2009 and FY2011 out by the gains alone", drop_year(2009, 2011))
add("FY2009 at $1.04 and FY2011 at $1.38 (each year's net income without its net items over its shares, derived)", year_at({"2009": 1.04, "2011": 1.38}))
add("the 2011 ranges with the gain unused (April's $1.53-1.58 stands)", guide_range(gain, [1.53, 1.58]))
add("the 2011 ranges with the gain unused, FY2011 out", lambda f: (guide_range(gain, [1.53, 1.58])(f), drop_year(2011)(f)))
add("the GSI effect of March 28, 2011 taken off the January range", lambda f: f["guides"].insert(
    next(i for i, g in enumerate(f["guides"]) if g["doc"].startswith("Q1 FY11")),
    dict(next(g for g in f["guides"] if g["doc"].startswith("Q4 FY10")), published="2011-03-28", eps_guide=[1.22, 1.31])))
add("non-GAAP EPS from FY2006, non-GAAP ranges", non_gaap)
add("the 2010 revenue guides without Skype in the year-ago quarter", ex_skype, src=variant_source(("        check_guide(g)\n", "        pass\n")))
add("the Joltid settlement out of the expense and margin signals", no_joltid)
add("history and window from 2003", from_year(2003), src=variant_source((TEN, "True")))
add("a five-year P/E window", src=variant_source((WIN, "d > minus_years(as_of, 5)")))
add("a three-year P/E window", src=variant_source((WIN, "d > minus_years(as_of, 3)")))
add("BASE on the latest quarter's revenue growth", src=variant_source(('    fwd = list(g["yoy_pct"])\n', '    fwd = [latest["sales_pct"]] * 2\n')))
add("no net buyback in BASE", engine=engine0.replace("FWD_MID + MARGIN_CONTRIB + BUYBACK,", "FWD_MID + MARGIN_CONTRIB,"))
add("the 8-K of July 20, 2012 ignored", lambda f: f.update(guides=[g for g in f["guides"] if "updates" not in g]))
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
