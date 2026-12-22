#!/usr/bin/env python3
"""How far each SNW 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    PART=k/n python3 retro/generators/snw/sens_snw_2010.py <scratch-out>        # every nth variant; the parts are independent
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
dates = weekly_dates("2010-01-01", "2013-12-31", sorted(raw), facts0["prints"])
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


def start_with(y0):
    def fn(f):
        for v in f["history_vintages"]:
            for k in ("eps_normalized", "revenue_eur_b", "diluted_shares_m"):
                v[k] = {y: x for y, x in v[k].items() if int(y) >= y0}
            v["pe_window_start"] = f"{y0}-01-01"
    return fn


# the company's adjusted EPS excluding selected items to 2008, its business EPS from 2009 (each year's own Q4 release)
ADJ = {"2004": 3.88, "2005": 4.61, "2006": 4.88, "2007": 5.17, "2008": 5.49, "2009": 6.61, "2010": 7.06, "2011": 6.65, "2012": 6.20}
RATE = """    n_ = [int(x) for x in __import__("re").findall(r"([+-]?\\d+)%", ga["adj_growth"])] if ga else []
    eps_now = round(eps_hist[last_fy] * (1 + sum(n_) / len(n_) / 100), 3) if n_ else eps_hist[last_fy]
"""
guided = variant_module("    eps_now = eps_hist[last_fy]\n", RATE)


def adjusted(f):
    for v in f["history_vintages"]:
        v["eps_normalized"] = {y: ADJ[y] for y in v["eps_normalized"]}
    for p in f["prints"]:
        if "fy_actual" in p:
            p["fy_actual"]["eps_normalized"] = ADJ[str(p["fy_actual"]["fy"])]


def basic(f):
    for v in f["history_vintages"]:
        v["eps_normalized"] = dict(v["eps_basic"])


def whole_europe(f):
    """Western Europe with Eastern Europe, Russia and Turkey, each growth rate weighted by its base (sales less growth)"""
    for p in f["prints"]:
        r = p["raw"]
        if p.get("eu_label") == "Western Europe":
            w, e = r["eu_m"] / (1 + r["eu_stated_pct"] / 100), r["east_m"] / (1 + r["east_stated_pct"] / 100)
            r["eu_stated_pct"] = p["eu_pct"] = round((w * r["eu_stated_pct"] + e * r["east_stated_pct"]) / (w + e), 1)


def before_merial(f):
    for v in f["history_vintages"]:
        if "2011" in v["revenue_eur_b"]:
            v["revenue_eur_b"].update({"2009": 29.306, "2010": 30.384})


def first_published(f):
    """2013's year-ago margins as 2012 first published them, before IAS 19R"""
    P = {p["quarter"]: p for p in f["prints"]}
    for q in (1, 2, 3):
        p, o = P[f"Q{q} 2013"], P[f"Q{q} 2012"]["raw"]
        r = p["raw"]
        r.update(rev_prior_m=o["rev_m"], gp_prior_m=o["gp_m"], pretax_prior_m=o["pretax_m"])
        p.update(gross_margin_bp=round((r["gp_m"] / r["rev_m"] - o["gp_m"] / o["rev_m"]) * 10000, 1),
                 pretax_margin_bp=round((r["pretax_m"] / r["rev_m"] - o["pretax_m"] / o["rev_m"]) * 10000, 1))


no_shares = engine0.replace('"BASE":  FWD_MID + MARGIN_CONTRIB + BUYBACK,', '"BASE":  FWD_MID + MARGIN_CONTRIB,')
assert no_shares != engine0
V = [("the company's adjusted, then business, EPS throughout, its outlooks as points", edit(adjusted), engine0, guided),
     ("the outlooks' growth applied to IFRS EPS", facts0, engine0, guided),
     ("2004 out: history and window from 2005", edit(start_with(2005)), engine0, B),
     ("2005 read as distorted: history and window from 2006", edit(start_with(2006)), engine0, B),
     ("basic instead of diluted EPS", edit(basic), engine0, B),
     ("no net share change in BASE", facts0, no_shares, B),
     ("BASE on reported sales growth", facts0, engine0, variant_module('    g_now = latest["lc_pct"]\n', '    g_now = latest["sales_pct"]\n')),
     ("a three-year P/E window", facts0, engine0, variant_module("if d > minus_years(as_of, 10)", "if d > minus_years(as_of, 3)")),
     ("a five-year P/E window", facts0, engine0, variant_module("if d > minus_years(as_of, 10)", "if d > minus_years(as_of, 5)")),
     ("the European signal on Western and Eastern Europe together", edit(whole_europe), engine0, B),
     ("2009 and 2010 sales kept without Merial", edit(before_merial), engine0, B),
     ("2013's year-ago margins as first published", edit(first_published), engine0, B)]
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
