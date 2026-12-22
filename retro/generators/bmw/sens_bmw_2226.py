#!/usr/bin/env python3
"""How far each BMW 2022-2026 judgement call moves the classes: rebuild the 256 weekly dates of 2022-01-07 to 2026-11-27 with one
encoding changed (in memory, into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/bmw/sens_bmw_2226.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_bmw as B  # noqa: E402
import retro_tool as T  # noqa: E402
from sens_bmw_lib import diff, signals_at  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
dates = B.weekly_dates("2022-01-01", "2026-11-27", sorted(raw), facts0["prints"])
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


def keep_fy22():                  # FY2022 kept at its IFRS EUR 27.31, the remeasurement gain in
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        for y, e in list(v["eps_excluded"].items()):
            v["eps_normalized"][y] = e["eps"]
            v["eps_normalized"] = dict(sorted(v["eps_normalized"].items()))
        v["eps_excluded"] = {}
    return f


def q3_2026_keeps_q2():          # the Q3 2026 range (midpoint 0) read as leaving Q2 2026's 1-3% standing
    f = copy.deepcopy(facts0)
    for p in f["prints"]:
        if p["quarter"] == "Q3 2026":
            p["outlook"]["auto_ebit_margin_range"] = [1.0, 3.0]
    return f


def no_events_from_2022():
    f = copy.deepcopy(facts0)
    for e in f["events"]:          # every report's words read as not acknowledged (the Report 2020's included: it is in force to 2022-03-16)
        v = [v for v in f["history_vintages"] if v["source"] == e["source"]][0]
        v["ev_quote"], v["ev_reading"] = e["risk_quote"], "read here as not naming a shift of demand (variant)"
    f["events"] = []
    return f


base = classify_all(facts0, engine0, "main")
cnt, tiers, by_year = {}, {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
    by_year.setdefault(d[:4], {}).setdefault(base[d][0], 0)
    by_year[d[:4]][base[d][0]] += 1
print(f"main: {cnt}; legacy tiers {tiers}")
print("  by year:", by_year)
bb_line = [l for l in engine0.splitlines() if l.startswith("BUYBACK           = ")]
assert len(bb_line) == 1
variants = [
    ("no margin step (every outlook range read as words)", facts0, "MARGIN_GUIDED = False\nFY_MARGIN_BASE = PREV_FY_MARGIN\n" + engine0),
    ("FY2022 kept at IFRS 27.31 (the remeasurement gain in)", keep_fy22(), engine0),
    ("the Q3 2026 range (-0.5% to 0.5%) leaves Q2 2026's 1-3% standing", q3_2026_keeps_q2(), engine0),
    ("no buyback term (BASE without the net share change)", facts0, engine0.replace(bb_line[0], "BUYBACK           = 0.0")),
    ("EV not on the watch list (no event)", no_events_from_2022(), engine0),
    ("signals at BEAR", facts0, signals_at(engine0, 2)),
    ("signals at XBULL", facts0, signals_at(engine0, 5)),
]
for name, f, e in variants:
    n, nt, mv, span = diff(dates, base, classify_all(f, e, "v"))
    print(f"{name}: {n} classes move {mv} {span or ''}; {nt} legacy tiers move", flush=True)
orig = B.minus_years
B.minus_years = lambda d, n: orig(d, 5 if n == 10 else n)
n, nt, mv, span = diff(dates, base, classify_all(facts0, engine0, "v"))
B.minus_years = orig
print(f"a five-year P/E window: {n} classes move {mv} {span or ''}; {nt} legacy tiers move", flush=True)
