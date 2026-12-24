#!/usr/bin/env python3
"""How far each INTU 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/intu/sens_intu_2022.py <scratch-out> [--part 1/2]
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
for k in ("history_vintages", "prints", "guides", "dividends", "events"):
    facts0[k] = [x for x in facts0[k] if x["published"] <= "2026-12-18"]
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("INTU"), load_series("^GSPC")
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


RANGE = "2022-01-01"


def eps_nongaap(f):   # the guide's own non-GAAP range as current-FY EPS against the GAAP history (a mixed basis; for the size of the choice only)
    for g in f["guides"]:
        if g["published"] >= RANGE and g.get("eps_guide"):
            g["eps_guide"] = [float(x) for x in g["eps_non_gaap"].replace("non-GAAP ", "").split(" to ")]


def no_fy2015(f):     # FY2015 out of the growth measures: its EPS put on the line between FY2014 and FY2016
    for v in f["history_vintages"]:
        e = v["eps_normalized"]
        if "2015" in e and "2016" in e:      # (FY2014 as the FY2015 10-K restates it where the ten years no longer hold it)
            e["2015"] = round((e.get("2014", 2.94) + e["2016"]) / 2, 2)


def no_8k(f):
    f["guides"] = [g for g in f["guides"] if not (g["doc"].startswith("8-K") and g["published"] >= RANGE)]


def shift_eps(f, docs, x):      # an EPS range without a charge whose size the filing gives (after 24% tax, the company's own long-term rate)
    for g in f["guides"]:
        if g["doc"] in docs:
            g["eps_guide"] = [round(y + x, 2) for y in g["eps_guide"]]


def no_charges(f):    # the settlement ($141M) and the restructuring ($300M) out of the two ranges that hold them, over the release's diluted shares
    shift_eps(f, ("Q3 FY22 release",), 141 * 0.76 / 286)
    shift_eps(f, ("Q3 FY26 release",), 300 * 0.76 / 276)


def fy_no_charges(f): # the restructuring charges of FY2024 ($0.79) and FY2026 ($1.06) and FY2022's settlement ($0.50) out of the history, less 24% tax
    for y, x in (("2022", 0.50), ("2024", 0.79), ("2026", 1.06)):
        for v in f["history_vintages"]:
            if y in v["eps_normalized"]:
                v["eps_normalized"][y] = round(v["eps_normalized"][y] + x * 0.76, 2)
        for p in f["prints"]:
            a = p.get("fy_actual")
            if a and str(a["fy"]) == y:
                a["eps_normalized"] = round(a["eps_normalized"] + x * 0.76, 2)


def keep_2014(f):     # each vintage's history also keeps the year before its ten (FY2014's EPS beside FY2015's, and so on)
    vs = f["history_vintages"]
    for i, v in enumerate(vs):
        if v["published"] >= "2021-01-01" and i:
            y = str(min(int(k) for k in v["eps_normalized"]) - 1)
            u = next((w for w in reversed(facts0["history_vintages"][:i]) if y in w["eps_normalized"]), None)
            for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "eps_published", "eps_sources", "shares_sources", "revenue_sources", "eps_total"):
                v[k] = {y: u[k][y], **v[k]}


def mailchimp(f):     # the three ranges that hold a full quarter of Mailchimp against a year-ago quarter without it, less Mailchimp's revenue in the quarter
    for g in f["guides"]:      # just reported, as the release of the range's own day gives it ($240M, $257M, $265M; a derived range)
        x = {"Q3 FY22": 240.0, "Q4 FY22": 257.0, "Q1 FY23": 265.0}.get(g.get("quarter"))
        if x and g["published"] >= RANGE:
            g["level_m"] = [y - x for y in g["level_m"]]
            g["yoy_pct"] = [round((y / g["prior_sales_m"] - 1) * 100 + 0.0, 1) for y in g["level_m"]]


def no_genai(f):
    f["events"] = []
    for v in f["history_vintages"]:
        v.setdefault("ai_words", "-")


def no_recast(f):     # the two segment recasts left out (display only)
    f["history_vintages"] = [v for v in f["history_vintages"] if not v.get("tenk_published")]


def dollar_margin(f):
    for g in f["guides"]:
        if g.get("op_income_guide_m") and g.get("rev_guide_m"):
            g.update(op_margin_guide_pct=[round(sum(g["op_income_guide_m"]) / sum(g["rev_guide_m"]) * 100, 2)] * 2, margin_row="(derived)")


def no_div(f):
    f["dividends"] = []
    for v in f["history_vintages"]:
        v["dividend_annual"] = 0.0


add("the non-GAAP ranges as current-FY EPS", eps_nongaap)
add("FY2015's EPS on the line between its neighbours (no fall, no rebound)", no_fy2015)
add("FY2015's fall kept in BEAR for one more year (the window's first year measured against the year before it)", keep_2014,
    src=variant_source(("    keep = sorted(reported(h))[-HISTORY_YEARS:]\n", "    keep = sorted(reported(h))[-HISTORY_YEARS - 1:]\n"),
                       ('len(v["eps_normalized"]) == HISTORY_YEARS, ', 'len(v["eps_normalized"]) >= HISTORY_YEARS, ')))
add("the ranges to October 2022 less Mailchimp's latest quarter (derived)", mailchimp)
add("the May 2022 and May 2026 ranges without the charges in them (derived)", no_charges)
add("fiscal 2022, 2024 and 2026 without the settlement and the restructuring (derived, less 24% tax)", fy_no_charges)
add("the two 8-Ks between releases left out", no_8k)
add("GENAI off the watch list", no_genai)
add("the two segment recasts left out", no_recast)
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
