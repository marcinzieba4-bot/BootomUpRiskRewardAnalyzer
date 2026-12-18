#!/usr/bin/env python3
"""How far each PYPL 2018-2021 judgement call moves the classes: rebuild the 209 built dates (2018-01-05 to 2021-12-31) with one encoding
changed (in memory, into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/pypl/sens_pypl_1821.py <scratch-out>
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
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(spx), facts0["prints"])
assert len(dates) == 209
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
json.dump(base, open(os.path.join(OUT, "main_pypl_1821.json"), "w"), indent=0)
V = {}
V["every signal at its BEAR value"] = (facts0, signals_at(engine0, 2))
V["every signal at its XBULL value"] = (facts0, signals_at(engine0, 5))
# the company's non-GAAP EPS guide as current-FY EPS where a release states it in dollars (a range or a point), read from the release's
# own quoted guide sentence; the 2020 guides state non-GAAP growth only and keep their GAAP figure (the history stays GAAP)
f = copy.deepcopy(facts0)
n_ng = 0
for p in f["prints"]:
    if p["published"] < "2018-01-01" or p["guide"]["eps_gaap"] is None:
        continue
    t = " ".join(p["guide"]["quotes"])   # the fiscal-year sentence comes first in a match: rows list it first, slides word it "non-GAAP EPS"
    m = (re.search(r"non-GAAP earnings per diluted share in the range of \$(\d+\.\d+) - \$(\d+\.\d+)", t)
         or re.search(r"non-GAAP EPS to grow ~\d+%,? to ~\$(\d+\.\d+)", t))
    if m:
        p["guide"].update(eps_gaap=[float(m.group(1)), float(m.group(m.lastindex))], eps_gaap_growth=None, eps_gaap_base=None)
        n_ng += 1
print("non-GAAP guides read:", n_ng)
V["current-FY EPS on the non-GAAP guide (history GAAP)"] = (f, engine0)
# BASE on the spot-rate next-quarter guide instead of the FX-neutral one
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if "q_guide" in p["guide"]:
        p["guide"]["q_guide"]["rev_fxn"] = p["guide"]["q_guide"]["rev_spot"]
V["BASE on the spot-rate quarter guide"] = (f, engine0)
# FY2020 without its net gains on strategic investments: the Q4 2020 release states 'In 2020, GAAP earnings per diluted share included
# approximately $1.24 of net gains on strategic investments', so $3.54 - $1.24 = $2.30 (derived; no filing prints it)
q4_20 = next(p for p in facts0["prints"] if p["quarter"] == "Q4 2020")
assert "$1.24 of net gains on strategic investments" in q4_20["fy_actual"]["strategic_quote"]
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["quarter"] == "Q4 2020":
        p["fy_actual"]["eps_gaap"] = p["fy_actual"]["one_off_test"]["eps_gaap"] = round(3.54 - 1.24, 2)
for v in f["history_vintages"]:
    if "2020" in v["eps_normalized"]:
        v["eps_normalized"]["2020"] = round(3.54 - 1.24, 2)
V["FY2020 without its strategic investment gains ($2.30)"] = (f, engine0)
# the Q1 2020 withdrawal not read: the Q4 2019 release's FY2020 GAAP range stands until the Q2 2020 guide
f = copy.deepcopy(facts0)
q4_19 = next(p for p in f["prints"] if p["quarter"] == "Q4 2019")
for p in f["prints"]:
    if p["quarter"] == "Q1 2020":
        p["guide"].pop("withdrawn")
        for k in ("eps_gaap", "fy_rev_spot", "fy_rev_fxn", "fy_rev_usd_b"):
            p["guide"][k] = list(q4_19["guide"][k])
V["the 2020 withdrawal not read (FY2020 $1.84-1.95 stands)"] = (f, engine0)
for name, (f, e) in V.items():
    n, nt, mv, span = diff(base, classify_all(f, e, "v"))
    print(f"{name}: {n} classes {mv}{f' ({span[0]} .. {span[1]})' if span else ''}, {nt} tiers", flush=True)
