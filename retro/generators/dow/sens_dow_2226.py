#!/usr/bin/env python3
"""How far each DOW 2022-2026 judgement call moves the classes: rebuild the 256 dates of 2022-01-07 to 2026-11-27 with one encoding
changed (in memory, into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/dow/sens_dow_2226.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_dow as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("DOW"), load_series("^GSPC")
dow = B.trading_days("DOW")
dates = [d for d in weekly_dates(B.MODEL_FROM, "2026-11-27", sorted(spx), facts0["prints"]) if d >= "2022-01-01"
         and not B.gate(d, facts0, {k: c for k, c in dow.items() if k <= d})]
assert len(dates) == 256, len(dates)
tax = T.load_taxonomy()
MINUS = B.minus_years


def classify_all(facts, engine, tag, window=10):
    out = os.path.join(OUT, tag)
    shutil.rmtree(out, ignore_errors=True)
    res = {}
    B.minus_years = (lambda d, n: MINUS(d, window if n == 10 else n))
    try:
        for d in dates:
            with contextlib.redirect_stdout(io.StringIO()):
                B.build(d, facts, raw, spx, engine, out)
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
            q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
            res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    finally:
        B.minus_years = MINUS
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
    vals = {"sales_pct": (-42.0, 21.0), "price_pct": (-20.0, 9.0), "volume_pct": (4.0, 6.0), "gross_margin_bp": (-50.0, 30.0),
            "pretax_margin_bp": (-3860.0, 1340.0)}
    e = engine
    for k, (bear, xbull) in vals.items():
        old = f'_f(LATEST["{k}"])'
        assert e.count(old) == 1, k
        e = e.replace(old, repr(bear if col == 2 else xbull))
    return e


def keep_year(f, y, eps):
    """A year kept at `eps` from its Q4 print and in every vintage that holds it."""
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and a["fy"] == y:
            a["eps_gaap"] = eps
            a["one_off_test"].update(loss=False, distorted=False, kept=True, eps_gaap=eps, net_after_tax_m=0.0,
                                     listed_charges_after_tax_m=0.0, listed_benefits_after_tax_m=0.0)
    for v in f["history_vintages"]:
        ys = str(y)
        if ys in v["eps_excluded"] or ys in v["eps_normalized"]:
            v["eps_excluded"].pop(ys, None)
            v["eps_normalized"][ys] = eps
            v["eps_normalized"] = dict(sorted(v["eps_normalized"].items()))
            if int(ys) > v["check_year"] and ys in v["periods"]:
                q = v["periods"][ys]
                v["check_year"] = y
                v["check_pretax_margin"] = round(q["pretax_m"] / q["net_sales_m"] * 100, 2)
                v["tax_rate"] = round(q["tax_m"] / q["pretax_m"], 4)


base = classify_all(facts0, engine0, "main")
cnt, tiers, by_year = {}, {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
    by_year.setdefault(d[:4], {}).setdefault(base[d][0], 0)
    by_year[d[:4]][base[d][0]] += 1
print("main:", cnt, tiers)
print("by year:", by_year)
json.dump(base, open(os.path.join(OUT, "main_dow_2226.json"), "w"), indent=0)
V = {}

# FY2023 kept at GAAP $0.82 (the statement-line test of the earlier vintages: restructuring $528M against $656M of pre-tax income)
f = copy.deepcopy(facts0)
keep_year(f, 2023, 0.82)
V["FY2023 kept at GAAP $0.82 (the statement-line test)"] = (f, engine0, 10)

# Operating EPS for 2021-2024 (the Q4 releases' figures excluding significant items; FY2025's $(0.94) is a loss either way)
f = copy.deepcopy(facts0)
for y, e in ((2021, 8.98), (2022, 6.25), (2023, 2.24), (2024, 1.71)):
    keep_year(f, y, e)
V["FY2021-FY2024 at Operating EPS"] = (f, engine0, 10)

# the Q3 2024 revenue level unused (BASE the latest quarter's net sales growth on its dates)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g["field"]:
        g["field"] = False
V["the Q3 2024 revenue guide unused"] = (f, engine0, 10)

V["every signal at its BEAR value"] = (facts0, signals_at(engine0, 2), 10)
V["every signal at its XBULL value"] = (facts0, signals_at(engine0, 5), 10)
old = "BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0"
assert engine0.count(old) == 1
V["no net share change in BASE"] = (facts0, engine0.replace(old, "BUYBACK = 0.0"), 10)
V["a five-year P/E window"] = (facts0, engine0, 5)
for name, (f, e, w) in V.items():
    n, nt, mv, span = diff(base, classify_all(f, e, "v", window=w))
    print(f"{name}: {n} classes {mv}{f' ({span[0]} .. {span[1]})' if span else ''}, {nt} tiers", flush=True)
