#!/usr/bin/env python3
"""How far each EBAY 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/ebay/sens_ebay.py <scratch-out>
"""
import contextlib, copy, io, json, multiprocessing, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_ebay as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("EBAY"), load_series("^GSPC")
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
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
    m = types.ModuleType("build_ebay_variant")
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


PUB07 = "2008-02-29"


def fy2007(eps):      # FY2007 in the history at a given figure
    def fn(f):
        for v in f["history_vintages"]:
            if v.pop("eps_excluded", None):
                v["eps_normalized"]["2007"] = eps
                v["eps_published"]["2007"] = PUB07
        for p in f["prints"]:
            if p["quarter"] == "Q4 FY07":
                p["fy_actual"]["eps_normalized"] = eps
    return fn


def guide07(rng):     # the October 2007 range (with the impairment) replaced
    def fn(f):
        for g in f["guides"]:
            if g["quarter"] == "Q4 FY07":
                g["eps_guide"] = rng
    return fn


def non_gaap(f):      # the company's non-GAAP EPS from FY2006 on, its non-GAAP ranges
    x = {"2006": 1.05, "2007": 1.53, "2008": 1.71}
    fy2007(1.53)(f)
    for v in f["history_vintages"]:
        v["eps_normalized"].update({y: e for y, e in x.items() if y in v["eps_normalized"]})
    for p in f["prints"]:
        if p.get("fy_actual"):
            p["fy_actual"]["eps_normalized"] = x[str(p["fy"])]
    for g in f["guides"]:
        if g.get("eps_guide"):
            g["eps_guide"] = g["eps_non_gaap"]


UNROUNDED = {1997: 7061 / 169550, 1998: 7273 / 233519, 1999: 9567 / 546066, 2000: 48294 / 1121384, 2001: 90448 / 1122380}      # each on its filing's share basis


def unrounded(f):
    for v in f["history_vintages"]:
        for y, e in UNROUNDED.items():
            if str(y) in v["eps_normalized"]:
                v["eps_normalized"][str(y)] = e


def from_year(y0):    # the history and the P/E window from fiscal y0 (the first years' cents out)
    def fn(f):
        for v in f["history_vintages"]:
            v["pe_window_start"] = f"{y0}-01-01"
            v["eps_normalized"] = {y: e for y, e in v["eps_normalized"].items() if int(y) >= y0}
    return fn


def margins(f, how):
    for x in f["history_vintages"] + [p["fy_actual"] for p in f["prints"] if p.get("fy_actual")]:
        if how == "reported":
            x["prev_fy_op_margin_like" if "prev_fy_op_margin_like" in x else "op_margin_like"] = x.get("prev_fy_op_margin", x.get("op_margin"))
    for g in f["guides"]:
        if how == "reported":
            g.pop("margin_like_pct", None), g.pop("margin_charge_k", None)
        elif how == "none":
            for k in ("op_margin_guide_pct", "margin_row", "margin_like_pct", "margin_charge_k"):
                g.pop(k, None)


TEN = 'ys == set(range(max(ys) - HISTORY_YEARS + 1, max(ys) + 1))'
add("FY2007 kept at GAAP $0.25", fy2007(0.25))
add("FY2007 at $1.26, derived from the charge's $1.01", fy2007(1.26))
add("the October 2007 range less the charge (July's $1.08-1.12)", guide07([1.08, 1.12]))
add("the October 2007 range unused (FY06's $0.79)", guide07([0.79, 0.79]))
add("non-GAAP EPS from FY2006, non-GAAP ranges", non_gaap)
add("EPS of 1997-2001 unrounded", unrounded)
add("history and window from 2001", from_year(2001), src=variant_source((TEN, "True")))
add("history and window from 2002", from_year(2002), src=variant_source((TEN, "True")))
add("history and window from 2003", from_year(2003), src=variant_source((TEN, "True")))
add("the guided margin step from the margins as reported", lambda f: margins(f, "reported"))
add("no guided margin step", lambda f: margins(f, "none"))
add("BASE on the latest quarter's revenue growth", src=variant_source(('    fwd = list(g["yoy_pct"])\n', '    fwd = [latest["sales_pct"]] * 2\n')))
add("a five-year P/E window", src=variant_source(('d > minus_years(as_of, 10) and d >= h["pe_window_start"]', 'd > minus_years(as_of, 5)')))
add("a three-year P/E window", src=variant_source(('d > minus_years(as_of, 10) and d >= h["pe_window_start"]', 'd > minus_years(as_of, 3)')))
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
