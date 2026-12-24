#!/usr/bin/env python3
"""How far each QCOM 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a scratch
folder) and classify offline with retro_tool's own classifier. No outcome is read. Four processes.

    python3 retro/generators/qcom/sens_qcom.py <scratch-out>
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
dates = weekly_dates("2008-01-01", "2008-12-31", sorted(raw), facts0["prints"]) + weekly_dates("2009-01-05", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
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


FREE = ('        assert first == max(int(y) for y in v["eps_first_excluded"]) + 1 or', '        assert True or first == max(int(y) for y in v["eps_first_excluded"]) + 1 or')


def from_year(y0):
    def fn(f):
        for v in f["history_vintages"]:
            for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
                v[k] = {y: x for y, x in v[k].items() if int(y) >= y0}
            v["pe_window_start"] = B.fiscal_year_end(y0 - 1)
    return fn


def set_year(y, eps):
    def fn(f):
        for v in f["history_vintages"]:
            if y in v["eps_normalized"]:
                v["eps_normalized"][y] = eps
    return fn


def net_income(f):        # total diluted EPS, the discontinued Vesper operations included
    for v in f["history_vintages"]:
        v["eps_normalized"].update({"2002": 0.22, "2003": 0.51})


def pro_forma(f):         # the company's own pro forma figures where the releases print them (fiscal 2006-2009), GAAP before
    for v in f["history_vintages"]:
        for y, e in {"2006": 1.64, "2007": 2.01, "2008": 2.25, "2009": 1.31}.items():
            if y in v["eps_normalized"]:
                v["eps_normalized"][y] = e
    pf = {"Q4 FY07": [2.03, 2.09], "Q1 FY08": [2.01, 2.07], "Q2 FY08": [2.04, 2.09], "Q4 FY08": [2.00, 2.10], "Q4 FY09": [2.10, 2.30]}
    for g in f["guides"]:
        if g.get("eps_guide"):
            g["eps_guide"] = pf[g["doc"][:7]]


def keep_eps(f):          # the November 2008 EPS range stands after the company stops giving one
    for g in f["guides"]:
        g.pop("eps_suspended", None)


def derived_margin(as_words):
    """A margin step derived from the operating income range over the revenue range (the UNH and INTC 2014-2017 rule)."""
    return src_with(('    margin_guided, fy_margin_base = False, h["prev_fy_op_margin"]\n',
                     '    margin_guided = bool(go)\n'
                     '    fy_margin_base = round(sum(go["op_income_guide_m"]) / sum(go["rev_guide_m"]) * 100, 4) if go else h["prev_fy_op_margin"]\n'))


def q4_without_nokia(f):  # the July 2009 guide against a year-ago quarter without the $560M of revenues on the Nokia agreements
    for g in f["guides"]:
        if g.get("quarter") == "Q4 FY09":
            g["prior_sales_m"] = 2774.0
            g["yoy_pct"] = [round((x / 2774.0 - 1) * 100, 1) for x in g["level_m"]]


def no_charge(f):         # the litigation and fine charges out of the operating margin of Q2 and Q4 FY09
    for p, o in (("Q2 FY09", 748.0), ("Q4 FY09", 265.0)):
        x = next(x for x in f["prints"] if x["quarter"] == p)
        x["raw"]["op_income_m"] += o
        r = x["raw"]
        om, om0 = r["op_income_m"] / r["sales_m"] * 100, r["op_income_prior_m"] / r["sales_prior_m"] * 100
        x.update(op_margin=round(om, 2), op_margin_bp=round((om - om0) * 100, 1))


add("FY2009 at $1.45, without the settlement, the fine and the tax benefit (a derived figure)", set_year("2009", 1.45))
add("FY2002 left out too (the history and the window from FY2003)", from_year(2003), src=src_with(FREE))
add("FY2002 and FY2003 left out (from FY2004)", from_year(2004), src=src_with(FREE))
add("total GAAP EPS, discontinued operations included", net_income)
add("the company's pro forma EPS for FY2006-FY2009 and its pro forma guides", pro_forma)
add("the November 2008 EPS range kept after January 2009", keep_eps)
add("a guided margin step derived from the operating income and revenue ranges", src=derived_margin(True))
add("the July 2009 guide against a year-ago quarter without the Nokia revenue", q4_without_nokia)
add("the 2009 operating margins without the settlement and fine charges", no_charge)
add("no next-quarter range (BASE on the latest quarter's growth)", src=src_with(('        fwd = list(g["yoy_pct"])\n', '        fwd = [latest["sales_pct"]] * 2\n')))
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


def ex_2009():            # FY2009 out as a distorted latest year (the NKE FY2018 rule): its own days leave the window, FY2010's stay on the guide
    s = src_with(FREE, ('        assert len(v["eps_normalized"]) == max(int(y) for y in v["eps_normalized"]) - first + 1, "a gap in the history"\n', ''),
                 ('    first_fy = max(reported(h)) + 1\n', '    first_fy = max(reported(h)) + (2 if as_of >= "2009-11-05" else 1)\n'),
                 ('    cur_fy = max(eps_hist) + 1\n', '    cur_fy = max(eps_hist) + (2 if as_of >= "2009-11-05" else 1)\n'),
                 ('d >= h["pe_window_start"]]\n', 'd >= h["pe_window_start"] and not (as_of >= "2009-11-05" and fiscal_year(d) == 2009)]\n'),
                 ('        if a and a["fy"] > max(reported(h)):', '        if a and a["fy"] > max(reported(h)) and a["fy"] != 2009:'))
    return s


def drop_2009(f):
    for v in f["history_vintages"]:
        for k in ("eps_normalized",):
            v[k].pop("2009", None)


add("FY2009 excluded as a distorted latest year", drop_2009, src=ex_2009())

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
