#!/usr/bin/env python3
"""How far each AWK 2008-2009 judgement call moves the classes: rebuild the built dates (2009-02-27 to 2009-12-31) with one encoding
changed (in memory, into a scratch folder) and classify offline with retro_tool's own classifier; for the calls that move the gate, count
the dates that pass it instead. No outcome is read.

    python3 retro/generators/awk/sens_awk.py <scratch-out>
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
awk = B.trading_days("AWK")
weeks = weekly_dates("2008-01-01", "2009-12-31", sorted(spx), facts0["prints"])
gate = lambda d, f: B.gate(d, f, {k: c for k, c in awk.items() if k <= d})
dates = [d for d in weeks if not gate(d, facts0)]
assert len(dates) == 45, len(dates)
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
json.dump(base, open(os.path.join(OUT, "main_awk.json"), "w"), indent=0)
V = {}
V["every signal at its BEAR value"] = (facts0, signals_at(engine0, 2))
V["every signal at its XBULL value"] = (facts0, signals_at(engine0, 5))
old = "BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0"
assert engine0.count(old) == 1
V["no net share change in BASE"] = (facts0, engine0.replace(old, "BUYBACK = 0.0"))

# the margin signals as reported (the impairment charges left in the quarters' margins)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    r = p["raw"]
    p["op_margin_x_bp"] = round((r["oi_m"] / r["rev_m"] - r["oi_prior_m"] / r["rev_prior_m"]) * 1e4, 1)
    p["pretax_margin_x_bp"] = round((r["pti_m"] / r["rev_m"] - r["pti_prior_m"] / r["rev_prior_m"]) * 1e4, 1)
chk = B.check_print
B.check_print = lambda p: None
V["the quarters' margins with the impairment charges in"] = (f, engine0)
for name, (ff, e) in V.items():
    if name.startswith("the quarters'"):
        B.check_print = lambda p: None
    n, nt, mv, span = diff(base, classify_all(ff, e, "v"))
    B.check_print = chk
    print(f"{name}: {n} classes {mv}{f' ({span[0]} .. {span[1]})' if span else ''}, {nt} tiers", flush=True)

# the calls that move the gate
f = copy.deepcopy(facts0)
f["company_eps"] = []
print(f"GAAP throughout (the impairment charge read as recurring): {sum(not gate(d, f) for d in weeks)} of {len(weeks)} dates pass")
f = copy.deepcopy(facts0)
f["company_eps"].insert(0, {"fy": 2007, "eps": round(158.7 / 160.0, 2), "eps_gaap": -2.14, "published": "2008-04-24", "source": "AW1",
                            "quote": "derived (sensitivity): the prospectus's $501.5 million effect over 160.0 million shares"})
print(f"FY2007 derived per share from the prospectus's dollar effect: {sum(not gate(d, f) for d in weeks)} of {len(weeks)} dates pass")
