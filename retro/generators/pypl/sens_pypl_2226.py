#!/usr/bin/env python3
"""How far each PYPL 2022-2026 judgement call moves the classes: rebuild the 256 built dates (2022-01-07 to 2026-11-27) with one encoding
changed (in memory, into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/pypl/sens_pypl_2226.py <scratch-out>
"""
import contextlib, copy, io, json, os, re, runpy, shutil, sys
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_pypl as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("PYPL"), load_series("^GSPC")
dates = weekly_dates("2022-01-01", "2026-11-27", sorted(spx), facts0["prints"])
assert len(dates) == 256
tax = T.load_taxonomy()


def classify_all(facts, engine, tag):
    out = os.path.join(OUT, tag)
    shutil.rmtree(out, ignore_errors=True)
    res = {}
    for d in dates:
        with contextlib.redirect_stdout(io.StringIO()):
            B.build(d, facts, raw, spx, engine, out)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    shutil.rmtree(out, ignore_errors=True)
    return res


def diff(a, b):
    mv = {}
    ch = [d for d in dates if a[d][0] != b[d][0]]
    for d in ch:
        k = f"{a[d][0]}->{b[d][0]}"
        mv[k] = mv.get(k, 0) + 1
    return len(ch), sum(a[d][1] != b[d][1] for d in dates), mv, (ch[0], ch[-1]) if ch else None


def signals_at(engine, col):
    vals = {"tpv_pct": (22.0, 26.0), "accounts_pct": (8.0, 16.0), "sales_pct": (11.0, 28.0), "txn_margin_bp": (-230.0, -30.0),
            "op_margin_bp": (-150.0, 320.0)}
    e = engine
    for k, (bear, xbull) in vals.items():
        old = f'_f(LATEST["{k}"])'
        assert e.count(old) == 1, k
        e = e.replace(old, repr(bear if col == 2 else xbull))
    return e


base = classify_all(facts0, engine0, "main")
cnt, tiers, by_year = {}, {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
    by_year.setdefault(d[:4], {}).setdefault(base[d][0], 0)
    by_year[d[:4]][base[d][0]] += 1
print("main:", cnt, tiers)
print("by year:", by_year)
json.dump(base, open(os.path.join(OUT, "main_pypl_2226.json"), "w"), indent=0)
P = lambda f, q: next(p for p in f["prints"] if p["quarter"] == q)
V = {}
V["every signal at its BEAR value"] = (facts0, signals_at(engine0, 2))
V["every signal at its XBULL value"] = (facts0, signals_at(engine0, 5))
# the company's non-GAAP EPS guide as current-FY EPS where a release states it in dollars (a range or a point), from each release's guide
# (the same bullet or table as the GAAP guide; read for this sensitivity only, never a model input); words keep the GAAP reading
NG = {"Q4 2021": [4.60, 4.75], "Q1 2022": [3.81, 3.93], "Q2 2022": [3.87, 3.97], "Q3 2022": [4.07, 4.09], "Q4 2022": [4.87, 4.87],
      "Q1 2023": [4.95, 4.95], "Q2 2023": [4.95, 4.95], "Q3 2023": [4.98, 4.98], "Q4 2024": [4.95, 5.10], "Q1 2025": [4.95, 5.10],
      "Q2 2025": [5.15, 5.30], "Q3 2025": [5.35, 5.39], "Q2 2026": [5.38, 5.38], "Q3 2026": [5.60, 5.60]}
f = copy.deepcopy(facts0)
for q, v in NG.items():
    g = P(f, q)["guide"]
    g["eps_gaap"] = v
    g.pop("eps_words", None)
V["current-FY EPS on the non-GAAP guide (history GAAP)"] = (f, engine0)
# FY2026's 'Mid-single digit decline' read as -5% on FY2025's $5.41 ($5.14) until the Q3 2026 point
f = copy.deepcopy(facts0)
for q in ("Q4 2025", "Q1 2026", "Q2 2026"):
    g = P(f, q)["guide"]
    g["eps_gaap"] = [round(5.41 * 0.95, 4)] * 2
    g.pop("eps_words")
V["FY2026 words read as -5% ($5.14)"] = (f, engine0)
# BASE on spot rates: the next-quarter spot guide, and the reported growth where the release gives no numeric guide
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["published"] < "2022-01-01":
        continue
    p["guide"]["q_guide"]["rev_fxn"] = p["guide"]["q_guide"]["rev_spot"]
    if "sales_fxn_pct" in p:
        p["sales_fxn_pct"] = p["sales_pct"]
V["BASE at spot (guide and reported growth)"] = (f, engine0)
# the revenue guides in words read as numbers: 'Mid-single-digit' 5%, 'Low single-digit growth' 2% (Q3 and Q4 2024 only)
f = copy.deepcopy(facts0)
for q, x in (("Q2 2024", 5.0), ("Q3 2024", 2.0)):
    qg = P(f, q)["guide"]["q_guide"]
    qg["rev_spot"] = qg["rev_fxn"] = [x, x]
    qg.pop("rev_words")
V["revenue words as numbers (5%, 2%)"] = (f, engine0)
# every year without its stated strategic investment impact (each Q4 or next-year guide's footnote: FY21 +$0.06, FY22 -$0.20,
# FY23 +$0.14, FY24 -$0.23, FY25 +$0.14, the last with crypto assets held for investment; derived, no filing prints these EPS)
ADJ = {"2021": -0.06, "2022": 0.20, "2023": -0.14, "2024": 0.23, "2025": -0.14}
f = copy.deepcopy(facts0)
for p in f["prints"]:
    a = p.get("fy_actual")
    if a and str(a["fy"]) in ADJ:
        a["eps_gaap"] = a["one_off_test"]["eps_gaap"] = round(a["eps_gaap"] + ADJ[str(a["fy"])], 2)
for v in f["history_vintages"]:
    for y, d_ in ADJ.items():
        if y in v["eps_normalized"]:
            v["eps_normalized"][y] = round(v["eps_normalized"][y] + d_, 2)
V["each year without its stated strategic investment impact"] = (f, engine0)
# no dividend read (the 2025 initiation left out)
f = copy.deepcopy(facts0)
f["dividends"] = []
V["no dividend"] = (f, engine0)
for name, (f, e) in V.items():
    n, nt, mv, span = diff(base, classify_all(f, e, "v"))
    print(f"{name}: {n} classes {mv}{f' ({span[0]} .. {span[1]})' if span else ''}, {nt} tiers", flush=True)
# a five-year P/E window instead of method r2's ten years (the builder's own minus_years, patched in memory for the window only)
_my = B.minus_years
B.minus_years = lambda d, n: _my(d, 5 if n == 10 else n)
n, nt, mv, span = diff(base, classify_all(facts0, engine0, "v"))
B.minus_years = _my
print(f"a five-year P/E window: {n} classes {mv}{f' ({span[0]} .. {span[1]})' if span else ''}, {nt} tiers", flush=True)
