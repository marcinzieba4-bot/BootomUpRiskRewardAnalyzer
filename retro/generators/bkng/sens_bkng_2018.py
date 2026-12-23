#!/usr/bin/env python3
"""How far each BKNG 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (into a scratch folder)
and classify offline with retro_tool's own classifier (the machinery of sens_bkng_2014.py). No outcome is read.

    python3 retro/generators/bkng/sens_bkng_2018.py <scratch-out> [i/n]      # i/n: every n-th variant, so that parts can run side by side

The figures the variants restore are the filings' own: the non-GAAP EPS from the Q4 releases, the reported-dollar revenue guides from the same
tables. Derived, printed by no filing: $73.80 for 2017 ($46.86 plus the $26.94 the FY2018 10-K gives) and $61.44 for 2016 ($42.65 plus $18.79).
"""
import contextlib, copy, io, json, os, re, runpy, shutil, sys  # noqa: E401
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
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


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


def rederive(p):
    """A print's fields after a change of its raw figures (build_bkng.check_print re-checks them)."""
    r = p["raw"]
    om, om0 = r["op_income_k"] / r["sales_k"] * 100, r["op_income_prior_k"] / r["sales_prior_k"] * 100
    p.update(op_margin=round(om + 0.0, 2), op_margin_bp=round((om - om0) * 100 + 0.0, 1), sales_pct=round((r["sales_k"] / r["sales_prior_k"] - 1) * 100 + 0.0, 1))
    if r["gross_profit_k"] is None:
        p["adv_gap"] = round((r["advertising_k"] / r["advertising_prior_k"] - r["sales_k"] / r["sales_prior_k"]) * 100 + 0.0, 1)


V = {}
f = fresh()
for v in f["history_vintages"]:
    if v.get("eps_excluded"):
        v["eps_normalized"]["2020"] = 1.44
        del v["eps_excluded"]
V["FY2020 kept at GAAP $1.44"] = (f, engine0)
f = copy.deepcopy(f)
for v in f["history_vintages"]:
    if "2020" in v["eps_normalized"]:
        v["eps_normalized"]["2020"] = 4.71
V["FY2020 at the company's non-GAAP $4.71"] = (f, engine0)
V["FY2017 without the Tax Act expense, $73.80 (derived)"] = (eps(fresh(), "2017", 73.80), engine0)
V["FY2016 without the goodwill impairment, $61.44 (derived)"] = (eps(fresh(), "2016", 61.44), engine0)
V["FY2016 and FY2017 without their items (derived)"] = (eps(eps(fresh(), "2016", 61.44), "2017", 73.80), engine0)
f = fresh()
PF = {"2007": 4.04, "2008": 5.96, "2009": 8.52, "2010": 13.49, "2011": 23.45, "2012": 31.28, "2013": 41.72, "2014": 53.31, "2015": 51.92, "2016": 65.63,
      "2017": 77.03, "2018": 92.59, "2019": 102.57, "2020": 4.71}
for v in f["history_vintages"]:
    if v["published"] >= "2017-01-01":
        v["eps_normalized"] = {y: PF[y] for y in v["eps_normalized"]}
V["the company's non-GAAP EPS instead of GAAP (FY2020 excluded)"] = (f, engine0)
f = fresh()
q = [p["eps_q"] for p in f["prints"]]
for i, p in enumerate(f["prints"]):
    if p["published"] >= "2017-04-01" and p["q"] != 4:
        ttm = round(sum(q[i - 3:i + 1]), 2)
        f["guides"].append({"fy": p["fy"], "published": p["published"], "source": p["source"], "doc": f"{p['quarter']} release",
                            "eps_guide": [ttm, ttm], "eps_guide_note": "variant", "eps_quote": "variant"})
f["guides"].sort(key=lambda g: g["published"])
V["the last four quarters' GAAP EPS where positive, instead of the last full year's"] = (f, engine0)
f = fresh()
for g in f["guides"]:
    if g.get("basis"):
        m = re.match(r"Year[ -]over[ -]year (?:growth|decline) - Revenues? (-?[\d.]+)% to (-?[\d.]+)%", g["display"])
        g["yoy_pct"] = [float(m.group(1)), float(m.group(2))]
V["BASE on the revenue guides in reported dollars"] = (f, engine0)
f = fresh()
f["guides"] = [g for g in f["guides"] if not g.get("quarter")]
V["BASE on the latest quarter's revenue growth on every date (no next-quarter guide)"] = (f, engine0)
f = fresh()
f["guides"] = [g for g in f["guides"] if not g.get("withdrawn")]
V["the withdrawn Q1 2020 guide kept to the Q1 2020 print"] = (f, engine0)
f = fresh()
for p in f["prints"]:
    if p["fy"] == 2018:        # 2017's total revenues instead of its gross profit
        p["raw"]["sales_prior_k"] = next(x["raw"]["sales_k"] for x in f["prints"] if x["quarter"] == f"Q{p['q']} 2017")
        rederive(p)
V["2018 compared with 2017's total revenues instead of its gross profit"] = (f, engine0)
f = fresh()
for p in f["prints"]:         # the goodwill impairments out of the operating income, in each quarter and in its later year-ago column
    x = {"Q3 2017": (0, 940700), "Q1 2020": (489000, 0), "Q3 2020": (573000, 0), "Q1 2021": (0, 489000), "Q3 2021": (0, 573000)}.get(p["quarter"])
    if x:
        p["raw"]["op_income_k"] += x[0]
        p["raw"]["op_income_prior_k"] += x[1]
        rederive(p)
V["the operating margin signal without the goodwill impairments"] = (f, engine0)
for lab, val in (("BEAR", -550.0), ("XBULL", 1560.0)):
    f = fresh()
    V[f"the missing gross margin signal at its {lab} value instead of BASE"] = (f, engine0.replace('float(LATEST["gross_margin_bp"])',
        f'({val} if LATEST["gross_margin_bp"] is None else LATEST["gross_margin_bp"])'))
KEYS = ["bookings_pct", "nights_pct", "adv_gap", "op_margin_bp"]
for lab, vals in (("BEAR", (-52.0, 22.0, 18.0, -510.0)), ("XBULL", (52.0, 240.0, -167.0, 19410.0))):
    e = engine0
    for key, val in zip(KEYS, vals):
        old = f'float(LATEST["{key}"])'
        assert e.count(old) == 1, old
        e = e.replace(old, str(val))
    V[f"every published data signal at its {lab} value (the gross margin as it is)"] = (facts0, e)
base = classify_all(facts0, engine0, "main")
if k == 1:
    print("main:", {x: sum(b[0] == x for b in base.values()) for x in ("RICH", "FAIR", "CHEAP")})
for i, (name, (f, e)) in enumerate(V.items()):
    if i % n == k - 1:
        c, t, mv, span = diff(base, classify_all(f, e, f"v{i}"))
        print(f"{name}: {c} classes {mv}, {t} tiers" + (f", {span[0]} to {span[1]}" if span else ""), flush=True)
shutil.rmtree(OUT, ignore_errors=True)
