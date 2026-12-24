#!/usr/bin/env python3
"""How far each INTU 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/intu/sens_intu_2018.py <scratch-out> [--part 1/2]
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
    facts0[k] = [x for x in facts0[k] if x["published"] <= "2021-12-31"]
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("INTU"), load_series("^GSPC")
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


RANGE = "2018-01-01"
OLD_Q = {"Q1 FY18": 886.0, "Q2 FY18": 1165.0, "Q3 FY18": 2925.0, "Q4 FY18": 988.0}      # as first reported, on the earlier revenue standard


def eps_nongaap(f):   # the guide's own non-GAAP range as current-FY EPS against the GAAP history (a mixed basis; for the size of the choice only)
    for g in f["guides"]:
        if g["published"] >= RANGE and g.get("eps_guide"):
            g["eps_guide"] = [float(x) for x in g["eps_non_gaap"].replace("non-GAAP ", "").split(" to ")]


def no_fy2015(f):     # FY2015 out of the growth measures: its EPS put on the line between FY2014 and FY2016
    for v in f["history_vintages"]:
        e = v["eps_normalized"]
        if "2015" in e and "2016" in e:
            e["2015"] = round((e["2014"] + e["2016"]) / 2, 2)


def asc605(f):        # fiscal 2017 and 2018 stay on the earlier revenue standard until the FY2019 10-K's own statements restate them
    for p in f["prints"]:
        if p["quarter"] == "Q4 FY18":
            p["fy_actual"].pop("restates")
            p["fy_actual"].update(eps_normalized=4.64, revenue_usd_b=5.964)
    for v in f["history_vintages"]:
        if v["fy_label"] == "FY18":
            v["eps_normalized"].update({"2017": 3.72, "2018": 4.64})
            v["revenue_usd_b"].update({"2017": 5.177, "2018": 5.964})


def old_prior(f):     # the fiscal 2019 ranges (new standard) against the year-ago quarters as first reported (the earlier one)
    for g in f["guides"]:
        if g["fy"] == 2019:
            x = OLD_Q[g["prior_label"]]
            g.pop("growth_quote", None)
            g.update(prior_sales_m=x, yoy_pct=[round((y / x - 1) * 100 + 0.0, 1) for y in g["level_m"]])


def deferred_seam(f): # Q1-Q3 FY19's deferred revenue against the year-ago release's own balance on the earlier standard
    own = {p["quarter"]: p["raw"]["deferred_k"] for p in f["prints"]}
    for p in f["prints"]:
        if p.get("deferred_not_comparable"):
            p.pop("deferred_not_comparable")
            r = p["raw"]
            r["deferred_prior_k"] = own[p["quarter"][:2] + " FY18"]
            p["deferred_pct"] = round((r["deferred_k"] / r["deferred_prior_k"] - 1) * 100 + 0.0, 1)


def kept_guide(f):    # the fiscal 2020 ranges of February 2020 kept after the withdrawal, to the Q4 FY20 print
    for g in f["guides"]:
        g.pop("withdrawn", None), g.pop("withdrawn_quote", None)


def high_end(f):      # May 11, 2021: "expects to exceed the high end" read as the range's high end
    for g in f["guides"]:
        if g.pop("fy_words", None):
            g.update(eps_guide=[5.50, 5.50], eps_quote="(high end)", eps_guide_note="(high end)", eps_non_gaap="non-GAAP 8.40 to 8.40", eps_adjustments="-")


def no_8k(f):
    f["guides"] = [g for g in f["guides"] if not (g["doc"].startswith("8-K") and g["published"] >= RANGE)]


def dollar_margin(f):
    for g in f["guides"]:
        if g.get("op_income_guide_m"):
            g.update(op_margin_guide_pct=[round(sum(g["op_income_guide_m"]) / sum(g["rev_guide_m"]) * 100, 2)] * 2, margin_row="(derived)")


def no_div(f):
    f["dividends"] = []
    for v in f["history_vintages"]:
        v["dividend_annual"] = 0.0


add("the non-GAAP ranges as current-FY EPS", eps_nongaap)
add("FY2015's EPS on the line between its neighbours (no fall, no rebound)", no_fy2015)
add("fiscal 2017-2018 on the earlier revenue standard until the FY2019 10-K", asc605)
add("the fiscal 2019 ranges against the year-ago quarters as first reported", old_prior)
add("Q1-Q3 FY19 deferred revenue against the earlier standard's balance", deferred_seam)
add("the withdrawn fiscal 2020 ranges kept to the Q4 FY20 print", kept_guide)
add("BASE on the last full year's growth where no range stands (May to November 2020)",
    src=variant_source(('        fwd = [latest["sales_pct"]] * 2\n', '        fwd = [round(h["prev_fy_sales_growth"], 1)] * 2\n')))
add("May 2021: the range's high end instead of the range", high_end)
add("the six 8-Ks between releases left out", no_8k)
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
    add(f"every data signal at its {lab} value", engine=engine0[:i0] + blk + engine0[i1:],
        src=variant_source(("                ('float(LATEST[\"deferred_pct\"]), True,', 'LATEST[\"deferred_pct\"], True,'),\n", "")))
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
