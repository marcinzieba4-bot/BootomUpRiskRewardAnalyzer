#!/usr/bin/env python3
"""How far each BKNG 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (into a scratch folder)
and classify offline with retro_tool's own classifier (the machinery of sens_bkng_2018.py). No outcome is read.

    python3 retro/generators/bkng/sens_bkng_2022.py <scratch-out> [i/n]      # i/n: every n-th variant, so that parts can run side by side

The figures the variants restore are the filings' own: the non-GAAP (adjusted) EPS, constant-currency growth, Adjusted Revenue and charges of the
releases, the reported-dollar guides of the same tables. Derived, printed by no filing: $73.80 for 2017 and $61.44 for 2016 (as in 2018-2021), and
the operating income without the named charges.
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
dates = weekly_dates("2022-01-03", "2026-12-18", sorted(raw), facts0["prints"])
assert len(dates) == 259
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
SPLIT = "2026-04-06"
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
V["FY2021 left out too (a gap)"] = (eps(fresh(), "2021", None), engine0)
V["FY2016 and FY2017 without the impairment and the Tax Act (derived)"] = (eps(eps(fresh(), "2016", 61.44), "2017", 73.80), engine0)
f = fresh()
PF = {"2012": 31.28, "2013": 41.72, "2014": 53.31, "2015": 51.92, "2016": 65.63, "2017": 77.03, "2018": 92.59, "2019": 102.57, "2020": 4.71, "2021": 45.77,
      "2022": 99.83, "2023": 152.22, "2024": 187.10, "2025": 228.06}
for v in f["history_vintages"]:
    if v["published"] >= "2021-01-01":
        v["eps_normalized"] = {y: PF.get(y, x) for y, x in v["eps_normalized"].items()}
V["the company's non-GAAP (adjusted) EPS instead of GAAP (FY2020 excluded)"] = (f, engine0)
f = fresh()
P0 = f["prints"]
for i, p in enumerate(P0):
    if p["published"] >= "2021-04-01" and p["q"] != 4:
        ttm = sum(x["eps_q"] / (25 if x["published"] < SPLIT <= p["published"] else 1) for x in P0[i - 3:i + 1])
        f["guides"].append({"fy": p["fy"], "published": p["published"], "source": p["source"], "doc": f"{p['quarter']} release",
                            "eps_guide": [round(ttm, 4)] * 2, "eps_guide_note": "variant", "eps_quote": "variant"})
f["guides"].sort(key=lambda g: g["published"])
V["the last four quarters' GAAP EPS where positive, instead of the last full year's"] = (f, engine0)
f = fresh()
for g in f["guides"]:
    if g.get("basis") and g["published"] >= "2022-01-01":
        m = re.match(r"(?:Adjusted )?Revenue Growth ([\d.]+)% to ([\d.]+)% as reported", g["display"])
        g["yoy_pct"] = [float(m.group(1)), float(m.group(2))]
V["BASE on the revenue guides in reported dollars"] = (f, engine0)
f = fresh()
f["guides"] = [g for g in f["guides"] if not g.get("quarter")]
V["BASE on the latest quarter's revenue growth on every date (no next-quarter guide)"] = (f, engine0)
f = fresh()
LC = {"Q4 2021": 146, "Q1 2022": 146, "Q2 2022": 116, "Q3 2022": 47, "Q4 2022": 49, "Q1 2023": 47, "Q2 2023": 28, "Q3 2023": 18, "Q4 2023": 17, "Q1 2024": 17,
      "Q2 2024": 9, "Q3 2024": 9, "Q4 2024": 15, "Q1 2025": 10}
for p in f["prints"]:
    if p["quarter"] in LC:
        y = p["fy"] + (p["q"] == 4)
        f["guides"].append({"fy": y, "published": p["published"], "source": p["source"], "doc": f"{p['quarter']} release", "quarter": f"Q{p['q'] % 4 + 1} {y}",
                            "growth_stated": True, "basis": "constant currency", "yoy_pct": [LC[p["quarter"]]] * 2, "quote": "variant", "display": "variant"})
f["guides"].sort(key=lambda g: g["published"])
V["BASE on the latest quarter's constant-currency growth where no guide is given"] = (f, engine0)
f = fresh()
p = next(p for p in f["prints"] if p["quarter"] == "Q3 2026")
p["raw"]["sales_k"] += 900000
p["sales_b"] = round(p["raw"]["sales_k"] / 1e6, 4)
p["seq_pct"] = round((p["raw"]["sales_k"] / p["raw"]["sales_prev_q_k"] - 1) * 100 + 0.0, 1)
rederive(p)
V["Q3 2026 on the release's Adjusted Revenue, operating income as reported"] = (f, engine0)
f = copy.deepcopy(f)
p = next(p for p in f["prints"] if p["quarter"] == "Q3 2026")
p["raw"]["op_income_k"] += 1000000
rederive(p)
V["Q3 2026 without the FTC matter in revenue and operating income (derived)"] = (f, engine0)
f = fresh()
CH = {"Q4 2023": (806000, -194000), "Q4 2024": (0, 806000), "Q3 2025": (457000, 0), "Q3 2026": (1000000, 457000)}
for p in f["prints"]:
    if p["quarter"] in CH:
        p["raw"]["op_income_k"] += CH[p["quarter"]][0]
        p["raw"]["op_income_prior_k"] += CH[p["quarter"]][1]
        rederive(p)
V["the operating margin signal without the pension and Spanish accruals, the KAYAK impairment and the FTC matter (derived)"] = (f, engine0)
f = fresh()
f["dividends"] = [dict(d, quarterly=0.0) for d in f["dividends"]]
V["no dividend"] = (f, engine0)
for lab, val in (("BEAR", -550.0), ("XBULL", 1560.0)):
    V[f"the missing gross margin signal at its {lab} value instead of BASE"] = (fresh(), engine0.replace('float(LATEST["gross_margin_bp"])',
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
