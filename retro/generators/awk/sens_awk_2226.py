#!/usr/bin/env python3
"""How far each AWK 2022-2026 judgement call moves the classes: rebuild the 256 dates of 2022-01-07 to 2026-11-27 with one encoding
changed (in memory, into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/awk/sens_awk_2226.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_awk as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("AWK"), load_series("^GSPC")
dates = weekly_dates("2022-01-01", "2026-11-27", sorted(spx), facts0["prints"])
assert len(dates) == 256, len(dates)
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
    vals = {"sales_pct": (-10.0, 7.0), "om_gap_pp": (2.0, -4.0), "op_margin_x_bp": (-420.0, 180.0), "int_gap_pp": (11.0, -28.0),
            "pretax_margin_x_bp": (-630.0, 610.0)}
    e = engine
    for k, (bear, xbull) in vals.items():
        old = f'_f(LATEST["{k}"])'
        assert e.count(old) == 1, k
        e = e.replace(old, repr(bear if col == 2 else xbull))
    return e


base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers)
json.dump(base, open(os.path.join(OUT, "main_awk_2226.json"), "w"), indent=0)
V = {}
V["every signal at its BEAR value"] = (facts0, signals_at(engine0, 2))
V["every signal at its XBULL value"] = (facts0, signals_at(engine0, 5))
old = "BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0"
assert engine0.count(old) == 1
V["no net share change in BASE"] = (facts0, engine0.replace(old, "BUYBACK = 0.0"))

f = copy.deepcopy(facts0)                       # the rollover rule throughout 2022-2026: no EPS guide read
f["guides"] = [g for g in f["guides"] if g["published"] < "2022-01-01" or g["fy"] < 2022]
V["no EPS guide for 2022-2026 (the last full year's EPS stands)"] = (f, engine0)

f = copy.deepcopy(facts0)                       # FY2021 at GAAP $6.95 (the HOS gain in)
f["company_eps"] = [c for c in f["company_eps"] if c["fy"] != 2021]
V["FY2021 at GAAP $6.95 (the gain on the sale of HOS in)"] = (f, engine0)

f = copy.deepcopy(facts0)                       # FY2025 at GAAP $5.69 (the merger's transaction costs in)
f["company_eps"] = [c for c in f["company_eps"] if c["fy"] != 2025]
V["FY2025 at GAAP $5.69 (the merger's transaction costs in)"] = (f, engine0)

f = copy.deepcopy(facts0)                       # the 2026 adjusted ranges read as fields (the narrowed $6.07-6.12 from Q3 2026)
for g in f["guides"]:
    if g["kind"] == "eps_adjusted_only":
        g["kind"], g["field"] = "eps_range", True
V["the 2026 adjusted ranges as fields"] = (f, engine0)

f = copy.deepcopy(facts0)                       # no FY2026 field at all: FY25's $5.74 stands through 2026
f["guides"] = [g for g in f["guides"] if g["fy"] != 2026]
V["no FY2026 EPS guide (FY25's $5.74 stands)"] = (f, engine0)

f = copy.deepcopy(facts0)                       # the 2024-2025 ranges excluding the HOS note's incremental interest
for g in f["guides"]:
    if g.get("adjusted_range") and g["published"] >= "2022-01-01":
        g["lo"], g["hi"] = g["adjusted_range"]
V["the Q3 2024 and Q3 2025 ranges excluding the HOS note's interest"] = (f, engine0)


def adjust(f, quarter, d_pt=0.0, d_pt_prior=0.0):
    """Take a listed gain out of a print's pre-tax income ($ millions, below operating income); re-derive its pre-tax margin."""
    p = next(x for x in f["prints"] if x["quarter"] == quarter)
    r = p["raw"]
    r["pti_m"] -= d_pt; r["pti_prior_m"] -= d_pt_prior
    m = lambda x, i, rv: (x + i) / rv * 100
    p["pretax_margin_x"] = round(m(r["pti_m"], r["imp_m"], r["rev_m"]), 2)
    p["pretax_margin_x_bp"] = round((m(r["pti_m"], r["imp_m"], r["rev_m"]) - m(r["pti_prior_m"], r["imp_prior_m"], r["rev_prior_m"])) * 100, 1)


f = copy.deepcopy(facts0)                       # the prints without the gains on the sales of businesses (the statements' line)
adjust(f, "Q4 2021", d_pt=747.0)
adjust(f, "Q4 2022", d_pt=19.0, d_pt_prior=747.0)
adjust(f, "Q4 2023", d_pt_prior=19.0)
V["the Q4 2021-Q4 2023 prints without the gains on the sales of businesses"] = (f, engine0)

for name, (ff, e) in V.items():
    n, nt, mv, span = diff(base, classify_all(ff, e, "v"))
    print(f"{name}: {n} classes {mv}{f' ({span[0]} .. {span[1]})' if span else ''}, {nt} tiers", flush=True)
