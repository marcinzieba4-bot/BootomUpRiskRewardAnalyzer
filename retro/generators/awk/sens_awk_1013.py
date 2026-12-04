#!/usr/bin/env python3
"""How far each AWK 2010-2013 judgement call moves the classes: rebuild the 209 dates of 2010-01-08 to 2013-12-31 with one encoding
changed (in memory, into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/awk/sens_awk_1013.py <scratch-out>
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
dates = weekly_dates("2010-01-01", "2013-12-31", sorted(spx), facts0["prints"])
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
json.dump(base, open(os.path.join(OUT, "main_awk_1013.json"), "w"), indent=0)
V = {}
V["every signal at its BEAR value"] = (facts0, signals_at(engine0, 2))
V["every signal at its XBULL value"] = (facts0, signals_at(engine0, 5))
old = "BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0"
assert engine0.count(old) == 1
V["no net share change in BASE"] = (facts0, engine0.replace(old, "BUYBACK = 0.0"))

f = copy.deepcopy(facts0)                       # the rollover rule throughout: no EPS guide read
f["guides"] = [g for g in f["guides"] if g["published"] < "2010-01-01"]
V["no EPS guide (the last full year's EPS stands)"] = (f, engine0)

f = copy.deepcopy(facts0)                       # the 2011 guides (net income per share without the cessation benefit) unused
f["guides"] = [g for g in f["guides"] if g["fy"] != 2011]
V["the FY2011 guides unused (their basis is net income per share)"] = (f, engine0)

f = copy.deepcopy(facts0)                       # FY2013 at the GAAP range (the tender offer charge in) from the Q3 2013 release
for g in f["guides"]:
    if g["fy"] == 2013 and g["source"] in ("AW49", "AW50"):
        g.update(lo=2.03, hi=2.08)
V["FY2013 at the GAAP range $2.03-$2.08 (the tender charge in)"] = (f, engine0)

f = copy.deepcopy(facts0)                       # the preliminary FY2010 figure unused (the range stands)
f["guides"] = [g for g in f["guides"] if not (g["fy"] == 2010 and g["kind"] == "eps_point")]
V["the preliminary FY2010 $1.53 unused"] = (f, engine0)

f = copy.deepcopy(facts0)                       # the 2013 slide's continuing-operations FY2009 figure from its date
f["company_eps"].append({"fy": 2009, "eps": 1.20, "eps_gaap": -1.31, "published": "2013-09-30", "source": "AW48", "quote": "sensitivity"})
V["FY2009 at the slide's $1.20 from 2013-09-30"] = (f, engine0)

f = copy.deepcopy(facts0)                       # the company's 2007-2009 figures dropped once the FY2011 10-K restates the years
f["company_eps"] = [c for c in f["company_eps"]]
for c in list(f["company_eps"]):
    f["company_eps"].append({**c, "published": "2012-02-28", "eps": -9.99, "quote": "sensitivity"})
f["company_eps"].sort(key=lambda c: c["published"])
V["the 2007-2009 company figures dropped from the FY2011 10-K (GAAP losses, a cut)"] = (f, engine0)

for name, (ff, e) in V.items():
    n, nt, mv, span = diff(base, classify_all(ff, e, "v"))
    print(f"{name}: {n} classes {mv}{f' ({span[0]} .. {span[1]})' if span else ''}, {nt} tiers", flush=True)
