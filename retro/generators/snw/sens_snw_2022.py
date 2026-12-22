#!/usr/bin/env python3
"""How far each SNW 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    PART=k/n python3 retro/generators/snw/sens_snw_2022.py <scratch-out>        # every nth variant (k/21: one variant); the parts are independent
"""
import contextlib, copy, io, json, os, re, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT, PART = sys.argv[1], [int(x) for x in os.environ.get("PART", "0/1").split("/")]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_snw as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("SAN.PA"), load_series("^GSPC")
dates = weekly_dates("2022-01-01", "2026-12-18", sorted(raw), facts0["prints"])
assert len(dates) == 259
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_snw with one passage of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_snw_variant")
    m.__file__ = B.__file__
    exec(compile(src.replace(old, new), B.__file__, "exec"), m.__dict__)
    return m


def classify_all(facts, engine, mod):
    out, res = os.path.join(OUT, f"v{PART[0]}"), {}
    shutil.rmtree(out, ignore_errors=True)
    for d in dates:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            mod.build(d, facts, raw, spx, engine, out)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    shutil.rmtree(out)
    return res


def edit(fn):
    f = copy.deepcopy(facts0)
    fn(f)
    return f


# the company's business EPS (each year's own Q4 release)
ADJ = {"2011": 6.65, "2012": 6.20, "2013": 5.05, "2014": 5.20, "2015": 5.64, "2016": 5.68, "2017": 5.54, "2018": 5.47, "2019": 5.99, "2020": 5.86,
       "2021": 6.56, "2022": 8.26, "2023": 8.11, "2024": 7.12, "2025": 7.83}
# the outlooks' growth as points: words read as their usual midpoints (low 2, mid 5, high 8; low double digit 11; mid-teens 15; 'slightly faster
# than sales' 9, 11 once sales are guided at around 10%)
RATE = """    w_ = ga["adj_growth"] if ga else ""
    pts_ = next((v for k, v in (("low double", 11), ("mid-teens", 15), ("+15%", 15), ("+16%", 16), ("low single-digit decrease", -2), ("least low single", 2),
                                ("low single", 2), ("mid single", 5), ("high single", 8), ("stable", 0), ("+12%", 12), ("+14%", 14),
                                ("faster than sales, before", 9), ("faster than sales", 11)) if k in w_), None)
    assert pts_ is not None or not ga, w_
    eps_now = round(eps_hist[last_fy] * (1 + pts_ / 100), 3) if ga else eps_hist[last_fy]
"""
guided = variant_module("    eps_now = eps_hist[last_fy]\n", RATE)
# a year read as distorted is a gap: out of the EPS history, its own days out of the P/E window (method r2, the NKE FY2018 and PFE 2023 encoding)
DROP = """    gone_ = {int(y) for y in facts.get("drop", []) if y in h["eps_normalized"]}
    top_ = max(int(y) for y in h["eps_normalized"])
    h["eps_normalized"] = {y: v for y, v in h["eps_normalized"].items() if int(y) not in gone_}
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {top_}
    latest = prints[-1]
"""
gaps = variant_module("    latest = prints[-1]\n", DROP)
_src = open(B.__file__, encoding="utf-8").read()
for old, new in (("    latest = prints[-1]\n", DROP),
                 ('    assert all(fy(d) in eps for d in window)', '    window = [d for d in window if fy(d) not in gone_]\n    assert all(fy(d) in eps for d in window)'),
                 ("    ref = min(yr,", "    ref = min(yr,")):
    assert _src.count(old) == 1, old
    _src = _src.replace(old, new)
gaps = types.ModuleType("build_snw_gaps")
gaps.__file__ = B.__file__
exec(compile(_src, B.__file__, "exec"), gaps.__dict__)


def set_eps(table, frm=None):
    """replace the years of `table` in every vintage (from fiscal year `frm` on) and Q4 print"""
    def fn(f):
        for v in f["history_vintages"]:
            if frm is None or int(v["fy_label"][2:]) + 2000 >= frm:
                v["eps_normalized"] = {y: table.get(y, x) for y, x in v["eps_normalized"].items()}
        for p in f["prints"]:
            if "fy_actual" in p and (frm is None or p["fy"] >= frm):
                p["fy_actual"]["eps_normalized"] = table.get(str(p["fy"]), p["fy_actual"]["eps_normalized"])
    return fn


def basic(f):
    for v in f["history_vintages"]:
        v["eps_normalized"] = dict(v["eps_basic"])


drop = lambda *ys: edit(lambda f: f.update(drop=list(ys)))
TOTAL = {"2017": 6.64, "2018": 3.43, "2019": 2.19, "2025": 6.37}
CONT = {"2022": 6.35, "2023": 4.05, "2024": 4.39}          # without Opella for 2022-2024 too


def next_day(f):
    """the four Friday releases that rest on a page's time stamp, from the next trading day instead"""
    days = sorted(raw)
    for k in ("prints", "guides", "dividends"):
        for x in f[k]:
            if x["published"] in ("2023-02-03", "2023-07-28", "2023-10-27", "2024-10-25"):
                x["published"] = next(d for d in days if d > x["published"])


def no_figure(f):
    for g in f["guides"]:
        if g.pop("sales_growth", None):
            g["sales_words"] = g.pop("sales_quote")


def keeps(f):
    for g in f["guides"]:
        g.pop("sales_withdrawn", None)


def words(f):
    """the sales guides in words as points: mid-to-high single digit 6.5, high single digit 8, low teens 12"""
    for g in f["guides"]:
        if "sales_words" in g:
            w = g.pop("sales_words")
            g.pop("sales_withdrawn", None)
            v = 6.5 if "mid-to-high" in w else 8.0 if "high single" in w else 12.0
            g.update(sales_growth=[v, v], sales_quote=w)


def year_end(f):
    """FY2022 and FY2024 stay at the Q4 releases' figures (the later events that the 20-Fs book left out)"""
    for v in f["history_vintages"]:
        for y, e in (("2022", 5.37), ("2024", 4.59)):
            if y in v["eps_normalized"]:
                v["eps_normalized"][y] = e


no_shares = engine0.replace('"BASE":  FWD_MID + MARGIN_CONTRIB + BUYBACK,', '"BASE":  FWD_MID + MARGIN_CONTRIB,')
assert no_shares != engine0
V = [("FY2020 read as distorted (the Regeneron gain, read gross)", drop("2020"), engine0, gaps),
     ("FY2019 read as distorted (the impairments)", drop("2019"), engine0, gaps),
     ("FY2019 and FY2020 both read as distorted", drop("2019", "2020"), engine0, gaps),
     ("total IFRS EPS from FY2017, with the gains of 2017 and 2025", edit(set_eps(TOTAL)), engine0, B),
     ("total IFRS EPS for 2025 only, with the gain on Opella", edit(set_eps({"2025": 6.37})), engine0, B),
     ("EPS without Opella for 2022-2024 too", edit(set_eps(CONT, 2024)), engine0, B),
     ("FY2022 and FY2024 at the Q4 releases' figures", edit(year_end), engine0, B),
     ("the company's business EPS throughout, its outlooks as points", edit(set_eps(ADJ)), engine0, guided),
     ("the outlooks' growth applied to IFRS EPS", facts0, engine0, guided),
     ("basic instead of diluted EPS", edit(basic), engine0, B),
     ("no net share change in BASE", facts0, no_shares, B),
     ("BASE on reported sales growth", facts0, engine0, variant_module('    g_now = latest["lc_pct"]\n', '    g_now = latest["sales_pct"]\n')),
     ("a three-year P/E window", facts0, engine0, variant_module("if d > minus_years(as_of, 10)", "if d > minus_years(as_of, 3)")),
     ("a five-year P/E window", facts0, engine0, variant_module("if d > minus_years(as_of, 10)", "if d > minus_years(as_of, 5)")),
     ("Yahoo's EUROAPI factor kept (earlier closes scaled down)", facts0, engine0, variant_module(
         "    check_price_basis_2010(facts, px, as_of)\n    facts = copy", "    check_price_basis_2010(facts, px, as_of)\n    px = "
         "{d: (tuple(v / 1.005463 for v in hlc) if d < '2022-05-06' <= as_of else hlc) for d, hlc in px.items()}\n    facts = copy")),
     ("the 2026 sales figure not used (each latest quarter's growth)", edit(no_figure), engine0, B),
     ("the 2026 sales figure kept after the Q3 2026 release", edit(keeps), engine0, B),
     ("the sales guides in words as points", edit(words), engine0, B),
     ("the four Friday releases on page stamps, a day later", edit(next_day), engine0, B)]
for lab, vals in (("BEAR", ("-8.0", "-6.0", "-4.0", "-1520.0", "-1230.0")), ("XBULL", ("33.0", "12.0", "87.0", "490.0", "710.0"))):
    i0, i1 = engine0.index("SIGNALS = ["), engine0.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = engine0[i0:i1]
    for key, val in zip(('_f(LATEST["us_pct"])', '_f(LATEST["eu_pct"])', 'float(LATEST["sales_pct"])', 'float(LATEST["gross_margin_bp"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["pretax_margin_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V.append((f"every data signal at its {lab} value", facts0, engine0[:i0] + blk + engine0[i1:], B))

base = classify_all(facts0, engine0, B)
count = lambda i: {k: sum(v[i] == k for v in base.values()) for k in sorted({v[i] for v in base.values()})}
print("main:", count(0), count(1), flush=True)
for name, f, e, m in V[PART[0]::PART[1]]:
    r = classify_all(f, e, m)
    ch = [d for d in dates if r[d][0] != base[d][0]]
    mv = {}
    for d in ch:
        k = f"{base[d][0]}->{r[d][0]}"
        mv[k] = mv.get(k, 0) + 1
    print(f"{name}: {len(ch)} classes, {sum(r[d][1] != base[d][1] for d in dates)} tiers {mv} {(ch[0], ch[-1]) if ch else ''}", flush=True)
