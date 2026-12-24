#!/usr/bin/env python3
"""How far each QCOM 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a scratch
folder) and classify offline with retro_tool's own classifier. No outcome is read. Four processes, about a minute.

    python3 retro/generators/qcom/sens_qcom_2010.py <scratch-out>
"""
import contextlib, copy, io, json, multiprocessing, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_qcom as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("QCOM"), load_series("^GSPC")
dates = weekly_dates("2010-01-04", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()
SRC = open(B.__file__, encoding="utf-8").read()


def src_with(*pairs):
    s = SRC
    for old, new in pairs:
        assert s.count(old) == 1, old
        s = s.replace(old, new)
    return s


def classify_all(args):
    name, facts, engine, src = args
    m = types.ModuleType("build_qcom_variant")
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


# the builder's checks on the first year and on gaps, switched off for the variants that drop a year
FREE = (('        if not v["eps_first_excluded"]:      # (QCOM 2010-2013)', '        if True:\n            continue\n        if not v["eps_first_excluded"]:      # (QCOM 2010-2013)'),)
guide = lambda f, q: next(g for g in f["guides"] if g["doc"] == f"{q} release")
print_ = lambda f, q: next(p for p in f["prints"] if p["quarter"] == q)
r1 = lambda x: round(x + 0.0, 1)


def set_years(m):
    def fn(f):
        for v in f["history_vintages"]:
            for y, e in m(v).items():
                if y in v["eps_normalized"]:
                    v["eps_normalized"][y] = e
        for p in f["prints"]:
            a = p.get("fy_actual")
            if a:      # the 10-K of the same day replaces it; kept equal so that nothing depends on the order
                a["eps_normalized"] = next(v for v in f["history_vintages"] if v["fy_label"] == a["fy_label"])["eps_normalized"][str(a["fy"])]
    return fn


recast = lambda v: v["published"] >= "2011-11-01"


def shift(docs):
    def fn(f):
        for q, d in docs.items():
            g = guide(f, q)
            g["eps_guide"] = [round(x + d, 2) for x in g["eps_guide"]]
    return fn


SPECTRUM = {"Q1 FY12": -0.44, "Q2 FY12": -0.44, "Q3 FY12": -0.44}


def total_eps(f):
    set_years(lambda v: {"2002": 0.22, "2003": 0.51, "2007": 1.95, "2008": 1.90, "2009": 0.95, "2010": 1.96, "2011": 2.52, "2012": 3.51})(f)


def non_gaap(f):          # the company's own figures where the releases print them (fiscal 2006-2013), GAAP before
    set_years(lambda v: {"2006": 1.64, "2007": 2.01, "2008": 2.25, "2009": 1.31, "2010": 2.46, "2011": 3.20, "2012": 3.71, "2013": 4.51})(f)
    ng = {"Q4 FY09": [2.10, 2.30], "Q1 FY10": [2.10, 2.30], "Q2 FY10": [2.21, 2.32], "Q3 FY10": [2.33, 2.37], "Q4 FY10": [2.63, 2.77], "Q1 FY11": [2.91, 3.05], "Q2 FY11": [3.05, 3.13],
          "Q3 FY11": [3.15, 3.20], "Q4 FY11": [3.42, 3.62], "Q1 FY12": [3.55, 3.75], "Q2 FY12": [3.61, 3.76], "Q3 FY12": [3.61, 3.67], "Q4 FY12": [4.12, 4.32], "Q1 FY13": [4.25, 4.45],
          "Q2 FY13": [4.40, 4.55], "Q3 FY13": [4.48, 4.56], "Q4 FY13": [4.95, 5.15]}
    for q, e in ng.items():
        assert all(f"{x:.2f}" in guide(f, q)["eps_non_gaap"] for x in e), q
        guide(f, q)["eps_guide"] = e


def from_year(y0):
    def fn(f):
        for v in f["history_vintages"]:
            for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
                v[k] = {y: x for y, x in v[k].items() if int(y) >= y0}
            v["pe_window_start"] = max(v["pe_window_start"], B.fiscal_year_end(y0 - 1))
    return fn


def drop_2009(f):
    for v in f["history_vintages"]:
        v["eps_normalized"].pop("2009", None)


def scale_print(p, cur=1.0, prior=1.0, less=0.0):
    """The print's sales figures scaled (or a dollar amount taken off sales, gross profit and operating income) and its rates derived again."""
    r = p["raw"]
    k = cur
    r["sales_m"] = r["sales_m"] * k - less
    r["gross_profit_m"] = r["gross_profit_m"] * k - less
    r["opex_m"] *= k
    r["op_income_m"] = r["op_income_m"] * k - less
    for x in ("sales_prior_m", "gross_profit_prior_m", "opex_prior_m", "op_income_prior_m"):
        r[x] *= prior
    pct = lambda a, b: (b / a - 1) * 100
    gm, gm0 = r["gross_profit_m"] / r["sales_m"] * 100, r["gross_profit_prior_m"] / r["sales_prior_m"] * 100
    om, om0 = r["op_income_m"] / r["sales_m"] * 100, r["op_income_prior_m"] / r["sales_prior_m"] * 100
    sg, ox, ig = pct(r["sales_prior_m"], r["sales_m"]), pct(r["opex_prior_m"], r["opex_m"]), pct(r["inventory_prior_m"], r["inventory_m"])
    p.update(sales_b=round(r["sales_m"] / 1000, 4), sales_pct=r1(sg), seq_pct=r1(pct(r["sales_prev_q_m"], r["sales_m"])), gross_margin=round(gm + 0.0, 2), gross_margin_bp=r1((gm - gm0) * 100),
             op_margin=round(om + 0.0, 2), op_margin_bp=r1((om - om0) * 100), opex_pct=r1(ox), opex_gap_pp=r1(ox - sg), inventory_gap_pp=r1(ig - sg))


def reprior(g, prior):
    g["prior_sales_m"] = prior
    g["yoy_pct"] = [r1((x / prior - 1) * 100) for x in g["level_m"]]


def week53(f):            # the 14-week quarter at 13/14 of its figures, in its own print and as the year-ago quarter
    scale_print(print_(f, "Q4 FY12"), cur=13 / 14)
    scale_print(print_(f, "Q4 FY13"), prior=13 / 14)
    g = guide(f, "Q3 FY13")
    reprior(g, g["prior_sales_m"] * 13 / 14)


def licences(f):          # the $401M of revenue of prior quarters out of Q2 FY11, in its own print and as the year-ago quarter
    scale_print(print_(f, "Q2 FY11"), less=401.0)
    p = print_(f, "Q2 FY12")
    for x in ("sales_prior_m", "gross_profit_prior_m", "op_income_prior_m"):
        p["raw"][x] -= 401.0
    scale_print(p)
    g = guide(f, "Q1 FY12")
    reprior(g, g["prior_sales_m"] - 401.0)


add("the FY2012 ranges less the $0.44 spectrum gain the releases state in them (derived)", shift(SPECTRUM))
add("FY2011 and FY2012 ranges both without discontinued operations (the FY2011 range of July 2011 plus the $0.19 loss booked to June; derived)", shift({**SPECTRUM, "Q3 FY11": 0.19}))
add("total GAAP EPS in the history, discontinued operations included", total_eps)
add("the four years to FY2010 as first printed after the FY2011 10-K too", set_years(lambda v: {"2007": 1.95, "2008": 1.90, "2009": 0.95, "2010": 1.96} if recast(v) else {}))
add("the company's non-GAAP EPS for FY2006-FY2013 and its non-GAAP guides", non_gaap)
add("FY2009 without the settlement, the fine and the tax benefit ($1.45, recast $1.57; derived)", set_years(lambda v: {"2009": 1.57 if recast(v) else 1.45}))
add("FY2009 out of the history as a distorted year", drop_2009, src=src_with(
    *FREE, ('d >= h["pe_window_start"]]\n', 'd >= h["pe_window_start"] and fiscal_year(d) != 2009]\n')))
add("FY2002 left out too (the history and the window from FY2003)", from_year(2003), src=src_with(*FREE))
add("FY2002 and FY2003 left out (from FY2004)", from_year(2004), src=src_with(*FREE))
add("a guided margin step derived from the operating income and revenue ranges of one release", src=src_with(
    ('    margin_guided, fy_margin_base = False, h["prev_fy_op_margin"]\n',
     '    margin_guided = bool(go)\n    fy_margin_base = round(sum(go["op_income_guide_m"]) / sum(go["rev_guide_m"]) * 100, 4) if go else h["prev_fy_op_margin"]\n')))
add("the 14-week quarter (Q4 FY12) at 13/14 of its figures", week53)
add("Q2 FY11 without the $401M of licence revenue of prior quarters", licences)
add("no next-quarter range (BASE on the latest quarter's growth)", src=src_with(('        fwd = list(g["yoy_pct"])\n', '        fwd = [latest["sales_pct"]] * 2\n')))
add("BASE at the low end of the next-quarter range", src=src_with(('        fwd = list(g["yoy_pct"])\n', '        fwd = [min(g["yoy_pct"])] * 2\n')))
add("BASE at the high end of the next-quarter range", src=src_with(('        fwd = list(g["yoy_pct"])\n', '        fwd = [max(g["yoy_pct"])] * 2\n')))
add("a three-year P/E window", src=src_with(('d > minus_years(as_of, 10) and d >= h["pe_window_start"]', 'd > minus_years(as_of, 3)')))
KEYS = ('float(LATEST["sales_pct"])', 'float(LATEST["gross_margin_bp"])', 'float(LATEST["opex_gap_pp"])',
        'None if LATEST["inventory_gap_pp"] is None else float(LATEST["inventory_gap_pp"])',
        'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])')
for lab, j in (("BEAR", 0), ("XBULL", 3)):
    i0, i1 = engine0.index("SIGNALS = ["), engine0.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = engine0[i0:i1]
    for key, t in zip(KEYS, B.ENGINE_THRESHOLDS.values()):
        assert blk.count(key) == 1, key
        blk = blk.replace(key, str(float(t[j])))
    add(f"every data signal at its {lab} value", engine=engine0[:i0] + blk + engine0[i1:])
old = '_CAGR_ALL if _CAGR_ALL is not None else -math.inf'
assert engine0.count(f'"BULL":  {old}') == 1
add("BULL at BASE's rate (no CAGR from the first years)", engine=engine0.replace(f'"BULL":  {old}', '"BULL":  -math.inf'))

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
            print("main:", {s: sum(x[0] == s for x in r.values()) for s in sorted({x[0] for x in r.values()})}, {s: sum(x[1] == s for x in r.values()) for s in sorted({x[1] for x in r.values()})})
            on_disk = {d: json.load(open(os.path.join(B.OUT, d, "analysis.json")))["classification"]["price_state"] for d in dates}
            assert all(on_disk[d] == r[d][0] for d in dates), "the main case differs from the committed analyses"
        else:
            print(f"{name}: {len(ch)} classes, {sum(base[d][1] != r[d][1] for d in dates)} tiers {mv or ''} {(ch[0], ch[-1]) if ch else ''}")
