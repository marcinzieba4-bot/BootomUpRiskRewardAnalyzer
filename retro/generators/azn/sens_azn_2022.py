#!/usr/bin/env python3
"""How far each AZN 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/azn/sens_azn_2022.py <scratch-out> [k/n]     # k/n: every n-th variant from the k-th (run the shares side by side)
"""
import contextlib, copy, io, json, os, re, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
K, N = (int(x) for x in (sys.argv[2] if len(sys.argv) > 2 else "0/1").split("/"))
OUT = os.path.join(OUT, f"share{K}")
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_azn as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("AZN"), load_series("^GSPC")
dates = weekly_dates("2022-01-01", "2026-12-18", sorted(raw), facts0["prints"])
assert len(dates) == 259
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_azn with one passage of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_azn_variant")
    m.__file__ = B.__file__
    exec(compile(src.replace(old, new), B.__file__, "exec"), m.__dict__)
    return m


def classify_all(facts, engine, tag, mod=B):
    out = os.path.join(OUT, tag)
    shutil.rmtree(out, ignore_errors=True)
    res = {}
    for d in dates:
        with contextlib.redirect_stdout(io.StringIO()):
            mod.build(d, facts, raw, spx, engine, out)
        mp = os.path.join(out, d, "model.py")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(mp, run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    return res


def diff(a, b):
    mv = {}
    for d in dates:
        if a[d][0] != b[d][0]:
            k = f"{a[d][0]}->{b[d][0]}"
            mv[k] = mv.get(k, 0) + 1
    ch = [d for d in dates if a[d][0] != b[d][0]]
    return len(ch), sum(a[d][1] != b[d][1] for d in dates), mv, (ch[0], ch[-1]) if ch else None


base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers)
json.dump(base, open(os.path.join(OUT, "main_azn.json"), "w"), indent=0)
V = {}
SPLIT, SPLIT2 = (s["effective"] for s in facts0["splits"])
per = lambda x: 2 if SPLIT <= x["published"] < SPLIT2 else 1   # facts published between the ratio changes are stored per ADS


def with_eps(vals):
    """The facts with some years' EPS (per ordinary share) replaced in every vintage and Q4 print of the range that reports them; None: the
    year is excluded (the NKE FY2018 encoding)."""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        for y, e in vals.items():
            if y in v["eps_normalized"]:
                if e is None:
                    del v["eps_normalized"][y]
                    v.setdefault("eps_excluded", {})[y] = "variant"
                else:
                    v["eps_normalized"][y] = e / per(v)
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and str(a["fy"]) in vals:
            e = vals[str(a["fy"])]
            a.update(eps_normalized=None if e is None else e / per(p), excluded_note="variant")
    return f


NEW = "2022-01-01"


def kept(years):
    """The excluded years put back at their reported EPS, in every vintage and Q4 print."""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        for y in years:
            if y in v.get("eps_excluded", {}):
                v["eps_normalized"][y] = v["eps_statutory"][y]
                v["eps_normalized"] = dict(sorted(v["eps_normalized"].items()))
                del v["eps_excluded"][y]
    for p in f["prints"]:
        if p["quarter"] == "Q4 2021" and "2021" in years:
            p["fy_actual"]["eps_normalized"] = 0.04
    return f


def growth(vals):
    f = copy.deepcopy(facts0)
    for p in f["prints"]:
        p["lc_pct"] = vals.get(p["quarter"], p["lc_pct"])
    return f


# 1. 2021 kept at its $0.08; 2. 2022 excluded, the close call; 3. 2019 kept; 4. 2014 excluded as well
V["2021 kept at $0.08"] = (kept(["2021"]), engine0, B)
V["2022 excluded as well"] = (with_eps({"2022": None}), engine0, B)
NO22 = V["2022 excluded as well"][0]
V["2019 kept at $1.03"] = (kept(["2019"]), engine0, B)
V["2014 excluded as well"] = (with_eps({"2014": None}), engine0, B)
# 5. 2022 less its one-off deferred tax gain ($876M over 1,560M shares)
V["2022 at $1.55, less the one-off tax gain"] = (with_eps({"2022": 1.55}), engine0, B)
# 6. Core EPS throughout (the Q4 releases); 2019 and 2021 enter, as Core EPS leaves their one-offs out
CORE = {"2011": 7.28, "2012": 6.41, "2013": 5.05, "2014": 4.28, "2015": 4.26, "2016": 4.31, "2017": 4.28, "2018": 3.46, "2019": 3.50, "2020": 4.02, "2021": 5.29,
        "2022": 6.66, "2023": 7.26, "2024": 8.21, "2025": 9.16}
f = with_eps(CORE)
for v in f["history_vintages"]:
    for y in v.pop("eps_excluded", {}):
        v["eps_normalized"][y] = CORE[y] / per(v)
    v["eps_normalized"] = dict(sorted(v["eps_normalized"].items()))
CORES = f
V["Core EPS throughout, history and standing EPS"] = (CORES, engine0, B)
# 7. product sales as the revenue line throughout
PS = {"2011": 33.591, "2012": 27.973, "2013": 25.711, "2014": 26.095, "2015": 23.641, "2016": 21.319, "2017": 20.152, "2018": 21.049, "2019": 23.565, "2020": 25.890,
      "2021": 36.541, "2022": 42.998, "2023": 43.789, "2024": 50.938, "2025": 55.573}
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["revenue_usd_b"].update({y: x for y, x in PS.items() if y in v["revenue_usd_b"]})
for p in f["prints"]:
    w = p["raw"]
    if w["rev_m"] != w["ps_m"]:
        w.update(rev_m=w["ps_m"], rev_prior_m=w["ps_prior_m"])
        t, t0 = w["pretax_m"] / w["rev_m"] * 100, w["pretax_prior_m"] / w["rev_prior_m"] * 100
        p.update(sales_b=round(w["rev_m"] / 1000, 3), sales_pct=round((w["rev_m"] / w["rev_prior_m"] - 1) * 100, 1), pretax_margin=round(t, 2),
                 pretax_margin_bp=round((t - t0) * 100, 1), lc_pct=float(re.search(r"product sales alone ([+-]\d+)%", p["lc_note"]).group(1)))
        if p.get("fy_actual"):
            p["fy_actual"]["revenue_usd_b"] = PS[str(p["fy"])]
V["product sales as the revenue line throughout"] = (f, engine0, B)
# 8. every guide's words read as a range at constant exchange rates
WORDS = {"a high teens": [17, 19], "a low twenties": [21, 24], "a low-to-mid single-digit": [1, 6], "a mid single-digit": [4, 6], "a low double-digit to low teens": [10, 13],
         "a mid teens": [14, 16], "a high single-digit": [7, 9], "a mid-to-high single-digit": [4, 9]}
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g["published"] >= NEW:
        w = re.search(r"'Total Revenue is expected to increase by (.*?) percentage'", g["note"]).group(1)
        g.update(rev_lc_pct=[float(x) for x in WORDS[w]], rev_label="sales growth at constant exchange rates", rev_quote="words")
V["the sales guides' words read as ranges"] = (f, engine0, B)
WORDF = f
# 9. the quarters with Alexion against a base without it: its revenue out ($1,760M, $1,688M, $1,776M), the release's currency gap kept
NOALX = growth({"Q3 2021": 28.0, "Q4 2021": 39.0, "Q1 2022": 37.0, "Q2 2022": 15.0})
V["BASE without Alexion while the base lacks it"] = (NOALX, engine0, B)
# 10. the quarters in which the COVID-19 medicines ran off: growth without them, as the releases give it at constant exchange rates
NOCOV = growth({"Q4 2022": 17.0, "Q1 2023": 15.0, "Q2 2023": 17.0, "Q3 2023": 13.0, "Q4 2023": 16.0})
V["BASE without the COVID-19 medicines, Q4 2022 to Q4 2023"] = (NOCOV, engine0, B)
# 11. BASE on the quarter's growth as reported in dollars; 12. on the last full year's growth of total revenue
V["BASE on reported growth in dollars"] = (facts0, engine0, variant_module('fwd = [latest["lc_pct"]] * 2', 'fwd = [latest["sales_pct"]] * 2'))
V["BASE on the last full year's growth in dollars"] = (facts0, engine0, variant_module('fwd = [latest["lc_pct"]] * 2', 'fwd = [h["prev_fy_sales_growth"]] * 2'))
YEAR = V["BASE on the last full year's growth in dollars"][2]
# 13. a five-year P/E window
WIN = "    window = [d for d in days if d > minus_years(as_of, 10)"
V["a five-year P/E window"] = (facts0, engine0, variant_module(WIN, WIN.replace("10)", "5)")))
# 14./15. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-23.0", "1.0", "1.0", "-250.0", "-600.0")), ("XBULL", ("16.0", "19.0", "14.0", "190.0", "520.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["us_pct"])', '_f(LATEST["intl_pct"])', 'float(LATEST["sales_pct"])', 'float(LATEST["gross_margin_bp"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["pretax_margin_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
XB = V["every data signal at its XBULL value"][1]
BE = V["every data signal at its BEAR value"][1]
FIVE = V["a five-year P/E window"][2]
V["2022 excluded and every data signal at XBULL together"] = (NO22, XB, B)
V["Core EPS throughout and a five-year window together"] = (CORES, engine0, FIVE)
V["without the COVID-19 medicines and every data signal at XBULL together"] = (NOCOV, XB, B)
V["the last full year's growth and every data signal at BEAR together"] = (facts0, BE, YEAR)
V["a five-year window and every data signal at BEAR together"] = (facts0, BE, FIVE)
for i, (name, (f, e, m)) in enumerate(V.items()):
    if i % N != K:
        continue
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
