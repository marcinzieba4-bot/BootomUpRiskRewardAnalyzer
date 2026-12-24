#!/usr/bin/env python3
"""How far each INTU 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/intu/sens_intu.py <scratch-out>
"""
import contextlib, copy, io, json, multiprocessing, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_intu as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("INTU"), load_series("^GSPC")
dates = weekly_dates("2008-01-01", "2008-12-31", sorted(raw), facts0["prints"]) + \
    weekly_dates("2009-01-05", "2009-12-31", sorted(raw), facts0["prints"])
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


def fy2002(f):
    for v in f["history_vintages"]:
        v["eps_normalized"] = {"2002": 0.12, **v["eps_normalized"]}
        v["eps_published"]["2002"] = "2006-09-15"
        v["revenue_usd_b"] = {"2002": 1.310325, **v["revenue_usd_b"]}
        v["diluted_shares_m"] = {"2002": 217.897, **v["diluted_shares_m"]}
        v["shares_sources"]["2002"] = "IN8"
        v["eps_first_excluded"].pop("2002")
        v["pe_window_start"] = "2001-08-01"


def total_eps(f):
    for v in f["history_vintages"]:
        v["eps_normalized"] = dict(v["eps_total"])
    for p in f["prints"]:
        if p.get("fy_actual"):
            p["fy_actual"]["eps_normalized"] = p["fy_actual"]["eps_total"]


def no_gain(f):
    for g in f["guides"]:
        if g["fy"] == 2008:
            g["eps_guide"] = [round(x - 0.08, 2) for x in g["eps_guide"]]


def drop_margin(f, only=None):
    for g in f["guides"]:
        for k in ("op_margin_guide_pct", "margin_row"):
            g.pop(k, None)


def stale_margin(f):      # the FY2009 row of November 2008 dropped by the later tables: no step from 2009-02-20
    for g in f["guides"]:
        if g["published"] in ("2009-02-20", "2009-05-21"):
            g.update(op_margin_guide_pct=[21.19, 21.19], margin_row="(none)")


def dollar_margin(f):     # a margin derived from the two dollar ranges' midpoints, which method r2 does not do
    for g in f["guides"]:
        g.update(op_margin_guide_pct=[round(sum(g["op_income_guide_m"]) / sum(g["rev_guide_m"]) * 100, 2)] * 2, margin_row="(derived)")


def recast_deferred(f):   # the year-ago balances of Q1-Q3 FY08 cut by July 2006's IDMS share (282.9 against 293.1)
    for p in f["prints"]:
        if p["quarter"] in ("Q1 FY08", "Q2 FY08", "Q3 FY08"):
            p["raw"]["deferred_prior_k"] = round(p["raw"]["deferred_prior_k"] * 282943 / 293113, 0)
            p["deferred_pct"] = round((p["raw"]["deferred_k"] / p["raw"]["deferred_prior_k"] - 1) * 100 + 0.0, 1)


add("FY2002 kept at GAAP $0.12, the window from August 2001", fy2002,
    src=variant_source(('assert max(int(y) for y in v["eps_first_excluded"]) + 1 ==', 'assert True or max(int(y) for y in v["eps_first_excluded"]) + 1 ==')))
add("total GAAP EPS, discontinued operations included, in the history", total_eps)
add("the FY2008 ranges less $0.08 of discontinued operations (a derived figure)", no_gain)
add("no guided margin step", drop_margin)
add("no FY2009 margin step once the table drops the row", stale_margin)
add("a margin step derived from the dollar ranges", dollar_margin)
add("the year-ago deferred revenue of Q1-Q3 FY08 less an IDMS share", recast_deferred)
add("no next-quarter range (BASE on the latest quarter's growth)",
    src=variant_source(('    fwd = list(g["yoy_pct"])\n', '    fwd = [latest["sales_pct"]] * 2\n')))
add("a three-year P/E window", src=variant_source(('d > minus_years(as_of, 10) and d >= h["pe_window_start"]', 'd > minus_years(as_of, 3)')))
for lab, vals in (("BEAR", ("-18.0", "-9.0", "-840.0", "11.0", "-1540.0")), ("XBULL", ("36.0", "158.0", "300.0", "-16.0", "1690.0"))):
    i0, i1 = engine0.index("SIGNALS = ["), engine0.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = engine0[i0:i1]
    for key, val in zip(('float(LATEST["sales_pct"])', 'float(LATEST["deferred_pct"])', 'float(LATEST["gross_margin_bp"])', 'float(LATEST["opex_gap_pp"])',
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
