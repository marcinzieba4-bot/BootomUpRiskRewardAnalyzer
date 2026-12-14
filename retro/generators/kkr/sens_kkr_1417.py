#!/usr/bin/env python3
"""How far each KKR 2014-2017 judgement call moves the classes: rebuild the 2014-2017 dates (2014-01-03 to 2017-12-29) with one
encoding changed (in memory, into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/kkr/sens_kkr_1417.py <scratch-out>

The company's after-tax economic net income per adjusted unit is typed here, for this sensitivity only, each year from its own Q4 release:
FY2010 $2.83, FY2011 $0.73 and FY2012 $2.90 as in sens_kkr.py; FY2013 $2.99 (KK40 'Economic Net Income (Loss), After Taxes per Adjusted
Unit (b) | 1.08 | 0.84 | 0.48 | 2.99 | 2.90'), FY2014 $1.84 (KK44 'Economic Net Income (Loss), After Taxes Per Adjusted Unit | 0.05 | 0.50 |
1.04 | 1.84 | 2.82'), FY2015 $1.21 (KK48 'After-tax Economic Net Income (Loss) Per Adjusted Unit | 0.08 | (0.37) | 0.05 | 1.21 | 1.84'),
FY2016 $0.68 (KK52 '... | 0.40 | 0.71 | 0.08 | 0.68 | 1.21'). It enters no model of the series.
"""
import contextlib, copy, io, json, os, runpy, shutil, sys
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_kkr as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("KKR"), load_series("^GSPC")
kkr = B.trading_days("KKR")
weeks = weekly_dates("2014-01-01", "2017-12-31", sorted(spx), facts0["prints"])
gate = lambda d, f: B.gate(d, f, {k: c for k, c in kkr.items() if k <= d})
dates = [d for d in weeks if not gate(d, facts0)]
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
    vals = {"fees_pct": (-204.0, 110.0), "aum_pct": (-17.0, 8.0), "fre_pct": (-107.0, 39.0), "fpaum_pct": (-7.0, 9.0),
            "fre_margin_bp": (-3530.0, 830.0)}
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
print("main:", cnt, tiers, flush=True)
json.dump(base, open(os.path.join(OUT, "main_kkr.json"), "w"), indent=0)
V = {}
V["every signal at its BEAR value"] = (facts0, signals_at(engine0, 2), None)
V["every signal at its XBULL value"] = (facts0, signals_at(engine0, 5), None)
old = "BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0"
assert engine0.count(old) == 1
V["no net unit change in BASE"] = (facts0, engine0.replace(old, "BUYBACK = 0.0"), None)

ENI = {2010: 2.83, 2011: 0.73, 2012: 2.90, 2013: 2.99, 2014: 1.84, 2015: 1.21, 2016: 0.68}
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for y, p in v["periods"].items():
        if p["eps_gaap"] is not None:
            p["eps_gaap"] = ENI[int(y)]
for p in f["prints"]:
    if p.get("fy_actual"):
        p["fy_actual"]["eps_gaap"] = ENI[p["fy_actual"]["fy"]]
V["after-tax ENI per adjusted unit as the EPS (the company's non-GAAP measure)"] = (f, engine0, None)

f = copy.deepcopy(facts0)
for d in f["dividends"]:
    k = f["dividends"].index(d)
    last4 = [x["per_unit_q"] for x in f["dividends"][max(0, k - 3):k + 1]]
    d["per_unit_q"] = round(sum(last4) / len(last4), 4)
V["the distribution as the trailing four declared (or as many as declared) instead of the latest times four"] = (f, engine0, None)

f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["periods"] = {y: p for y, p in v["periods"].items() if int(y) >= 2010}
V["fees history from 2010 only (no pre-listing years)"] = (f, engine0, "nocheck")

f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["published"] >= "2014-01-01":
        r = p["raw"]
        p["fees_pct"] = round(round((r["sfees_k"] / r["sfees_prior_k"] - 1) * 100, 2), 1)
V["BASE on the segment fees (management, monitoring and transaction fees, net, like for like) instead of the GAAP fees"] = (f, engine0, "noprint")

f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["published"] >= "2016-04-25":     # the prints after the 2016-01-01 deconsolidation: the year-ago quarter was consolidated
        r = p["raw"]
        p["fees_pct"] = round(round((r["sfees_k"] / r["sfees_prior_k"] - 1) * 100, 2), 1)
V["BASE on the segment fees only for the 2016-2017 prints (the deconsolidation seam)"] = (f, engine0, "noprint")


def ex2011(orig):
    def compose(as_of, facts):
        h = orig(as_of, facts)
        if h and 2011 in h["kept"] and len(h["kept"]) > 1:
            del h["kept"][2011]
            h["excluded"][2011] = "distorted (sensitivity)"
        return h
    return compose


V["FY2011 ($0.01) excluded as distorted, its own days out of the window (no rule allows it: no item is listed)"] = (facts0, engine0, ex2011)
orig, orig_check, orig_print = B.compose, B.check_rule_t_values, B.check_print
for name, (ff, e, patch) in V.items():
    if patch == "nocheck":       # rule T's own inputs are the prospectus's years, removed here: its self-check is skipped
        B.check_rule_t_values = lambda f: None
    elif patch == "noprint":     # the print's fees growth is replaced here: its re-derivation is skipped
        B.check_print = lambda p: None
    elif patch:
        B.compose = patch(orig)
    try:
        res = classify_all(ff, e, "v")
        json.dump(res, open(os.path.join(OUT, f"variant_{list(V).index(name)}.json"), "w"), indent=0)   # for the hindsight tables only
        n, nt, mv, span = diff(base, res)
    except AssertionError as ex:
        print(f"{name}: not buildable ({ex})", flush=True)
        B.compose, B.check_rule_t_values, B.check_print = orig, orig_check, orig_print
        continue
    B.compose, B.check_rule_t_values, B.check_print = orig, orig_check, orig_print
    print(f"{name}: {n} classes {mv}{f' ({span[0]} .. {span[1]})' if span else ''}, {nt} tiers", flush=True)
