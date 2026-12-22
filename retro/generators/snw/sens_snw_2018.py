#!/usr/bin/env python3
"""How far each SNW 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    PART=k/n python3 retro/generators/snw/sens_snw_2018.py <scratch-out>        # every nth variant; the parts are independent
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
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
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
ADJ = {"2007": 5.17, "2008": 5.49, "2009": 6.61, "2010": 7.06, "2011": 6.65, "2012": 6.20, "2013": 5.05, "2014": 5.20, "2015": 5.64, "2016": 5.68,
       "2017": 5.54, "2018": 5.47, "2019": 5.99, "2020": 5.86}
RATE = """    n_ = [8] if ga and "high single" in ga["adj_growth"] else [int(x) for x in __import__("re").findall(r"([+-]?\\d+)%", ga["adj_growth"])] if ga else []
    n_ = ([0] if ga and "stable" in ga["adj_growth"] else []) + n_      # 'stable' is 0%; 'stable to -3%' its midpoint
    eps_now = round(eps_hist[last_fy] * (1 + sum(n_) / len(n_) / 100), 3) if n_ else eps_hist[last_fy]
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


def growths(table):
    """other stated growth rates for some prints: {quarter: (total, U.S., Europe, reported total or None)}"""
    def fn(f):
        for p in f["prints"]:
            if p["quarter"] in table:
                t, u, e, rep = table[p["quarter"]]
                p["raw"].update(total_stated_pct=t, us_stated_pct=u, eu_stated_pct=e)
                p.update(lc_pct=t, us_pct=u, eu_pct=e)
                if rep is not None:             # the reported growth too, on the same quarter's sales
                    k = p["raw"]["rev_m"] / (1 + rep / 100) / p["raw"]["rev_prior_m"]
                    for x in ("rev", "gp", "pretax"):
                        p["raw"][f"{x}_prior_m"] *= k
                    p["sales_pct"] = round((p["raw"]["rev_m"] / p["raw"]["rev_prior_m"] - 1) * 100 + 0.0, 1)
    return fn


# at constant exchange rates and constant structure (the releases' and the FY2017 table's own second figure; without a regional split)
STRUCTURE = {"Q4 2017": (-1.6, -7.7, 3.7, None)}
drop = lambda *ys: edit(lambda f: f.update(drop=list(ys)))
TOTAL = {"2017": 6.64, "2018": 3.43, "2019": 2.23}


def next_day(f):
    """the four Friday releases, from the next trading day instead"""
    days = sorted(raw)
    for k in ("prints", "guides"):
        for x in f[k]:
            if x["published"] in ("2018-04-27", "2019-04-26", "2020-04-24", "2021-02-05"):
                x["published"] = next(d for d in days if d > x["published"])


no_shares = engine0.replace('"BASE":  FWD_MID + MARGIN_CONTRIB + BUYBACK,', '"BASE":  FWD_MID + MARGIN_CONTRIB,')
assert no_shares != engine0
V = [("FY2020 read as distorted (the Regeneron gain, read gross)", drop("2020"), engine0, gaps),
     ("FY2019 read as distorted (the impairments)", drop("2019"), engine0, gaps),
     ("FY2019 and FY2020 both read as distorted", drop("2019", "2020"), engine0, gaps),
     ("FY2017 read as distorted, a gap", drop("2017"), engine0, gaps),
     ("total IFRS EPS from FY2017, with the Animal Health gain", edit(set_eps(TOTAL)), engine0, B),
     ("EPS without Animal Health for 2013-2016 too", edit(set_eps({"2013": 2.72, "2014": 3.21, "2015": 3.34, "2016": 3.39})), engine0, B),
     ("the company's business EPS throughout, its outlooks as points", edit(set_eps(ADJ)), engine0, guided),
     ("the outlooks' growth applied to IFRS EPS", facts0, engine0, guided),
     ("basic instead of diluted EPS", edit(basic), engine0, B),
     ("no net share change in BASE", facts0, no_shares, B),
     ("BASE on reported sales growth", facts0, engine0, variant_module('    g_now = latest["lc_pct"]\n', '    g_now = latest["sales_pct"]\n')),
     ("a three-year P/E window", facts0, engine0, variant_module("if d > minus_years(as_of, 10)", "if d > minus_years(as_of, 3)")),
     ("a five-year P/E window", facts0, engine0, variant_module("if d > minus_years(as_of, 10)", "if d > minus_years(as_of, 5)")),
     ("Q4 2017's sales growth at constant structure", edit(growths(STRUCTURE)), engine0, B),
     ("the four Friday releases, from the next trading day instead", edit(next_day), engine0, B)]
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
