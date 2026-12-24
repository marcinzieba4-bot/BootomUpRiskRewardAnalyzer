#!/usr/bin/env python3
"""How far each KKR 2022-2026 judgement call moves the classes: rebuild the 2022-2026 dates (2022-01-07 to 2026-12-11) with one
encoding changed (in memory, into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/kkr/sens_kkr_2226.py <scratch-out>

From FY2021 the non-GAAP per-share measure is after-tax distributable earnings per adjusted share, then (from the Q4 2024 release)
adjusted net income per adjusted share, each from its own Q4 release: FY2021 $4.44 (KK85 'After-tax DE per Adjusted Share $ 0.62 $ 1.59
$ 2.06 $ 4.44'), FY2022 $3.90 (KK89), FY2023 $3.42 (KK93), FY2024 $4.70 (KK97 'ANI per Adjusted Share $ 1.00 $ 1.32 $ 3.42 $ 4.70'),
FY2025 $4.87 (KK101). The earlier years as sens_kkr_1821.py types them. It enters no model of the series.

The company's non-GAAP per-unit or per-share measure is typed here, for this sensitivity only, each year from its own Q4 release:
after-tax economic net income per adjusted unit FY2010-FY2016 as in sens_kkr_1417.py and FY2017 $2.38 (KK60 'After-tax Economic Net
Income (Loss) Per Adjusted Unit | 0.48 | 0.36 | 0.40 | 2.38 | 0.68'), then after-tax distributable earnings per adjusted share, the measure
that replaced it: FY2018 $1.93 (KK64 'Per Adjusted Share Eligible for Distribution | 0.55 | 0.60 | 0.45 | 1.93 | 1.66'), FY2019 $1.67 (KK68
'After-tax Distributable Earnings Per Adjusted Share | 0.44 | 0.46 | 0.55 | 1.67 | 1.93'), FY2020 $1.78 (KK72 '... | 0.49 | 0.48 | 0.44 |
1.78 | 1.67'). It enters no model of the series.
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
weeks = weekly_dates("2022-01-01", "2026-12-11", sorted(spx), facts0["prints"])
gate = lambda d, f: B.gate(d, f, {k: c for k, c in kkr.items() if k <= d})
dates = [d for d in weeks if not gate(d, facts0)]
assert len(dates) == 258, len(dates)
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
V["no net share change in BASE (the KKR Holdings exchange of 2022 not read as dilution)"] = (facts0, engine0.replace(old, "BUYBACK = 0.0"), None)

ENI = {2010: 2.83, 2011: 0.73, 2012: 2.90, 2013: 2.99, 2014: 1.84, 2015: 1.21, 2016: 0.68, 2017: 2.38, 2018: 1.93, 2019: 1.67, 2020: 1.78,
       2021: 4.44, 2022: 3.90, 2023: 3.42, 2024: 4.70, 2025: 4.87}
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for y, p in v["periods"].items():
        if p["eps_gaap"] is not None:
            p["eps_gaap"] = ENI[int(y)]
for p in f["prints"]:
    if p.get("fy_actual"):
        p["fy_actual"]["eps_gaap"] = ENI[p["fy_actual"]["fy"]]
V["the company's non-GAAP per-share measure as the EPS (after-tax DE to FY2023, ANI from FY2024; FY2022 then positive)"] = (f, engine0, None)

f = copy.deepcopy(facts0)
for d in f["dividends"]:
    k = f["dividends"].index(d)
    last4 = [x["per_unit_q"] for x in f["dividends"][max(0, k - 3):k + 1]]
    d["per_unit_q"] = round(sum(last4) / len(last4), 4)
V["the distribution as the trailing four declared (or as many as declared) instead of the latest times four"] = (f, engine0, None)

f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["published"] >= "2022-01-01":
        r = p["raw"]
        p["fees_pct"] = round(round((r["sfees_k"] / r["sfees_prior_k"] - 1) * 100, 2), 1)
V["BASE on the segment fees (like for like, each release's own year-ago column) instead of the GAAP fees and other"] = (f, engine0, "noprint")

LISTING = facts0["listing_date"]


def fy22_takes_years(orig):     # the MU FY2003 reading: a loss that is not the latest takes the years before it (and the window
    def compose(as_of, facts):  # starts after it: the listing date stands in for the window's start in this sensitivity only)
        h = orig(as_of, facts)
        facts["listing_date"] = LISTING
        if h and 2022 in h["excluded"] and max(h["years"]) > 2022:
            facts["listing_date"] = "2023-01-01"
            for y in [y for y in h["kept"] if y < 2022]:
                del h["kept"][y]
            h["years"] = [y for y in h["years"] if y > 2022]
            h["excluded"] = {y: w for y, w in h["excluded"].items() if y > 2022}
            h["cut"] = 2022
        return h
    return compose


V["FY2022 (a loss) takes the years before it once it is not the latest (instead of a gap)"] = (facts0, engine0, fy22_takes_years)
TY = B.TEN_YEARS_FROM
f = copy.deepcopy(facts0)
for k, v in enumerate(f["history_vintages"]):
    if v["published"] >= "2022-01-01":
        prev = f["history_vintages"][k - 1]
        for y, q in prev["periods"].items():
            if y not in v["periods"] and int(y) >= 2010:
                v["periods"][y] = dict(q, carried_from=q.get("carried_from", prev["source"]))
V["no ten-year cut (every year since 2010 kept, as the 2018-2021 vintages carried them)"] = (f, engine0, "noten")
orig, orig_check, orig_print = B.compose, B.check_rule_t_values, B.check_print
for name, (ff, e, patch) in V.items():
    if patch == "nocheck":       # rule T's own inputs are the prospectus's years, removed here: its self-check is skipped
        B.check_rule_t_values = lambda f: None
    elif patch == "noten":       # the 2018-2021 practice: no ten-year cut
        B.TEN_YEARS_FROM = "9999-12-31"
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
        B.TEN_YEARS_FROM = TY
        continue
    B.compose, B.check_rule_t_values, B.check_print = orig, orig_check, orig_print
    B.TEN_YEARS_FROM = TY
    print(f"{name}: {n} classes {mv}{f' ({span[0]} .. {span[1]})' if span else ''}, {nt} tiers", flush=True)
