#!/usr/bin/env python3
"""How far each AWK 2014-2017 judgement call moves the classes: rebuild the 209 dates of 2014-01-03 to 2017-12-29 with one encoding
changed (in memory, into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/awk/sens_awk_1417.py <scratch-out>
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
dates = weekly_dates("2014-01-01", "2017-12-31", sorted(spx), facts0["prints"])
assert len(dates) == 209, len(dates)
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
json.dump(base, open(os.path.join(OUT, "main_awk_1417.json"), "w"), indent=0)
V = {}
V["every signal at its BEAR value"] = (facts0, signals_at(engine0, 2))
V["every signal at its XBULL value"] = (facts0, signals_at(engine0, 5))
old = "BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0"
assert engine0.count(old) == 1
V["no net share change in BASE"] = (facts0, engine0.replace(old, "BUYBACK = 0.0"))

f = copy.deepcopy(facts0)                       # the rollover rule throughout 2014-2017: no EPS guide read
f["guides"] = [g for g in f["guides"] if g["published"] < "2014-01-01" or g["fy"] < 2014]
V["no EPS guide in 2014-2017 (the last full year's EPS stands)"] = (f, engine0)

f = copy.deepcopy(facts0)                       # GAAP throughout: no company figure from 2014, the GAAP ranges where a filing gives both
f["company_eps"] = [c for c in f["company_eps"] if c["published"] < "2014-01-01"]
for g in f["guides"]:
    if g.get("gaap_range"):
        g["lo"], g["hi"] = g["gaap_range"]
V["GAAP EPS throughout (no company figure from 2014; the GAAP ranges where given)"] = (f, engine0)

f = copy.deepcopy(facts0)                       # the 2016 settlement only read as recurring (FY2016 GAAP $2.62, the GAAP 2016 ranges)
f["company_eps"] = [c for c in f["company_eps"] if c["fy"] != 2016]
for g in f["guides"]:
    if g.get("gaap_range") and g["fy"] == 2016:
        g["lo"], g["hi"] = g["gaap_range"]
V["the Freedom Industries settlement in (FY2016 GAAP $2.62, the 2016 GAAP ranges)"] = (f, engine0)

f = copy.deepcopy(facts0)                       # FY2013 at GAAP (the tender offer charge in)
f["company_eps"] = [c for c in f["company_eps"] if c["fy"] != 2013 or c["published"] < "2014-01-01"]
V["FY2013 at GAAP (the tender offer charge in)"] = (f, engine0)


def adjust(f, quarter, d_om=0.0, d_om_prior=0.0, d_other=0.0, d_other_prior=0.0):
    """Take a listed one-off out of a print's figures (pre-tax, $ millions) and re-derive its rates."""
    p = next(x for x in f["prints"] if x["quarter"] == quarter)
    r = p["raw"]
    r["om_m"] -= d_om; r["om_prior_m"] -= d_om_prior
    r["oi_m"] += d_om; r["oi_prior_m"] += d_om_prior
    r["pti_m"] += d_om + d_other; r["pti_prior_m"] += d_om_prior + d_other_prior
    g = lambda a, b: (b / a - 1) * 100
    m = lambda x, rv: x / rv * 100
    p["om_gap_pp"] = round(g(r["om_prior_m"], r["om_m"]) - g(r["rev_prior_m"], r["rev_m"]), 1)
    p["op_margin_x"] = round(m(r["oi_m"], r["rev_m"]), 2)
    p["op_margin_x_bp"] = round((m(r["oi_m"], r["rev_m"]) - m(r["oi_prior_m"], r["rev_prior_m"])) * 100, 1)
    p["pretax_margin_x"] = round(m(r["pti_m"], r["rev_m"]), 2)
    p["pretax_margin_x_bp"] = round((m(r["pti_m"], r["rev_m"]) - m(r["pti_prior_m"], r["rev_prior_m"])) * 100, 1)


f = copy.deepcopy(facts0)                       # the prints' margins and O&M without the listed one-offs (pre-tax, as the filings state)
adjust(f, "Q4 2013", d_other=40.583)                          # the loss on extinguishment of debt (the statement's own line)
adjust(f, "Q4 2014", d_other_prior=40.583)
adjust(f, "Q3 2016", d_om=65.0)                               # the settlement's $65 million in operation and maintenance
adjust(f, "Q3 2017", d_om=-22.0, d_om_prior=65.0, d_other=6.0)  # the insurance benefit (about $0.12 a share pre-tax) and the debt charge
V["the prints without the listed one-offs (tender offer, settlement, insurance, debt charge)"] = (f, engine0)

for name, (ff, e) in V.items():
    n, nt, mv, span = diff(base, classify_all(ff, e, "v"))
    print(f"{name}: {n} classes {mv}{f' ({span[0]} .. {span[1]})' if span else ''}, {nt} tiers", flush=True)
