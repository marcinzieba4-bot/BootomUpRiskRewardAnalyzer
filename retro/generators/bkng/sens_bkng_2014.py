#!/usr/bin/env python3
"""How far each BKNG 2014-2017 judgement call moves the classes: rebuild the 208 dates with one encoding changed (into a scratch folder)
and classify offline with retro_tool's own classifier (the machinery of sens_bkng_2010.py). No outcome is read.

    python3 retro/generators/bkng/sens_bkng_2014.py <scratch-out> [i/n]      # i/n: every n-th variant, so that parts can run side by side

The figures the variants restore are the filings' own: FY2003-FY2005 from the FY2005 and FY2006 10-Ks, the non-GAAP EPS from the Q4 releases (2016
on the methodology that release introduces). $61.44 for 2016 is derived ($42.65 plus the $18.79 the Q4 2016 release gives; no filing prints it).
"""
import contextlib, copy, io, json, os, runpy, shutil, sys  # noqa: E401
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
k, n = map(int, (sys.argv[2] if len(sys.argv) > 2 else "1/1").split("/"))
OUT = os.path.join(sys.argv[1], f"part{k}")
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_bkng as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("BKNG"), load_series("^GSPC")
dates = weekly_dates("2014-01-06", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 208
tax = T.load_taxonomy()
EARLY = {"eps_normalized": {"2003": 0.27, "2004": 0.76, "2005": 4.21},
         "revenue_usd_b": {"2003": 0.863661, "2004": 0.914372, "2005": 0.96266},
         "diluted_shares_m": {"2003": 39.009, "2004": 42.327, "2005": 46.436}}


def classify_all(facts, engine, tag):
    out = os.path.join(OUT, tag)
    shutil.rmtree(out, ignore_errors=True)
    res = {}
    for d in dates:
        buf = io.StringIO()
        with contextlib.redirect_stdout(io.StringIO()):
            B.build(d, facts, raw, spx, engine, out)
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    return res


def diff(a, b):
    mv = {}
    for d in dates:
        if a[d][0] != b[d][0]:
            key = f"{a[d][0]}->{b[d][0]}"
            mv[key] = mv.get(key, 0) + 1
    ch = [d for d in dates if a[d][0] != b[d][0]]
    return len(ch), sum(a[d][1] != b[d][1] for d in dates), mv, (ch[0], ch[-1]) if ch else None


def fresh():
    return copy.deepcopy(facts0)


def eps(f, y, value):
    """One year's EPS set (None: the year left out, a gap) in every vintage and Q4 print that holds it."""
    for v in f["history_vintages"]:
        if y in v["eps_normalized"]:
            if value is None:
                del v["eps_normalized"][y]
                v["eps_excluded"] = {**v.get("eps_excluded", {}), y: "variant"}
            else:
                v["eps_normalized"][y] = value
    return f


def early(gap):
    """FY2003-FY2005 back in every vintage whose ten years reach them (FY2005 a gap, or kept), each vintage's ten years kept."""
    f = fresh()
    for v in f["history_vintages"]:
        y1 = max(map(int, v["eps_normalized"]))
        for key, add in EARLY.items():
            v[key] = {y: x for y, x in {**add, **v[key]}.items() if int(y) >= y1 - 9 and not (gap and key == "eps_normalized" and y == "2005")}
        if gap and y1 - 9 <= 2005:
            v["eps_excluded"] = {"2005": "a gap"}
        v["pe_window_start"] = f"{max(2003, y1 - 9)}-01-01"
    return f


V = {}
_basis = B.check_basis
# (the variants that open the window before the 2003 reverse split use per-share figures of 10-Ks published after it)
B.check_basis = lambda f, d: None if f["history_vintages"][0]["pe_window_start"] == "2003-01-01" else _basis(f, d)
V["FY2005 kept at GAAP $4.21: history and window from FY2003 while the ten years reach it"] = (early(False), engine0)
V["FY2005 a gap only: FY2003-FY2004 kept while the ten years reach them"] = (early(True), engine0)
V["FY2016 without the goodwill impairment, $61.44 (derived)"] = (eps(fresh(), "2016", 61.44), engine0)
V["FY2016 left out (a gap): FY2015's $49.45 stands in 2017"] = (eps(fresh(), "2016", None), engine0)
V["FY2009 without the $183.3M tax benefit, $6.18 (derived)"] = (eps(fresh(), "2009", 6.18), engine0)
V["FY2009 left out (a gap)"] = (eps(fresh(), "2009", None), engine0)
f = fresh()
for v in f["history_vintages"]:
    if v["published"] >= "2010-01-01":
        for key in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
            v[key] = {y: x for y, x in v[key].items() if int(y) >= 2008}
        v["pe_window_start"] = "2008-01-01"
V["FY2007 left out on the FY2009 10-K's restated income (it takes FY2006 with it): history and window from FY2008"] = (f, engine0)
f = fresh()
PF = {"2006": 2.03, "2007": 4.04, "2008": 5.96, "2009": 8.52, "2010": 13.49, "2011": 23.45, "2012": 31.28, "2013": 41.72, "2014": 53.31, "2015": 58.33,
      "2016": 65.63}
for v in f["history_vintages"]:
    v["eps_normalized"] = {y: PF[y] for y in v["eps_normalized"]}
    if "2016" in v["eps_normalized"]:
        v["eps_normalized"]["2015"] = 51.92           # the Q4 2016 release's year-ago column, on the same methodology as its $65.63
V["the company's pro forma (non-GAAP) EPS instead of GAAP"] = (f, engine0)
f = fresh()
q = [p["eps_q"] for p in f["prints"]]
for i, p in enumerate(f["prints"]):
    if p["published"] >= "2009-11-01" and p["q"] != 4:
        ttm = round(sum(q[i - 3:i + 1]), 2)
        f["guides"].append({"fy": p["fy"], "published": p["published"], "source": p["source"], "doc": f"{p['quarter']} release",
                            "eps_guide": [ttm, ttm], "eps_guide_note": "variant", "eps_quote": "variant"})
f["guides"].sort(key=lambda g: g["published"])
V["the last four quarters' GAAP EPS instead of the last full year's"] = (f, engine0)
f = fresh()
f["guides"] = [g for g in f["guides"] if not g.get("quarter")]
V["BASE on the latest quarter's revenue growth on every date (no next-quarter guide)"] = (f, engine0)
f = fresh()
for g in f["guides"]:
    if g.get("quarter") and not g.get("growth_stated"):
        g.update(growth_stated=True, yoy_pct=[float(x.strip().rstrip("%")) for x in g["quote"].split("|")[1:]])
V["BASE on the gross profit guide from the Q3 2016 release"] = (f, engine0)
f = fresh()
for p in f["prints"]:         # the $940.7M impairment out of Q3 2016's operating income, there and in the year-ago column of Q3 2017
    key = {"Q3 2016": "op_income_k", "Q3 2017": "op_income_prior_k"}.get(p["quarter"])
    if key:
        r = p["raw"]
        r[key] += 940700.0
        om, om0 = r["op_income_k"] / r["sales_k"] * 100, r["op_income_prior_k"] / r["sales_prior_k"] * 100
        p.update(op_margin=round(om, 2), op_margin_bp=round((om - om0) * 100, 1))
V["the operating margin signal without the goodwill impairment"] = (f, engine0)
KEYS = ["bookings_pct", "nights_pct", "gross_margin_bp", "adv_gap", "op_margin_bp"]
for lab, vals in (("BEAR", (-52.0, 22.0, -550.0, 18.0, -510.0)), ("XBULL", (52.0, 240.0, 1560.0, -167.0, 19410.0))):
    e = engine0
    for key, val in zip(KEYS, vals):
        old = f'float(LATEST["{key}"])'
        assert e.count(old) == 1, old
        e = e.replace(old, str(val))
    V[f"every data signal at its {lab} value"] = (facts0, e)
base = classify_all(facts0, engine0, "main")
if k == 1:
    print("main:", {x: sum(b[0] == x for b in base.values()) for x in ("RICH", "FAIR", "CHEAP")})
for i, (name, (f, e)) in enumerate(V.items()):
    if i % n == k - 1:
        c, t, mv, span = diff(base, classify_all(f, e, f"v{i}"))
        print(f"{name}: {c} classes {mv}, {t} tiers" + (f", {span[0]} to {span[1]}" if span else ""), flush=True)
shutil.rmtree(OUT, ignore_errors=True)
