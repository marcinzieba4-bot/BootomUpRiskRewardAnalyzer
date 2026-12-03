#!/usr/bin/env python3
"""How far each BMW 2018-2021 judgement call moves the classes: rebuild the 209 weekly dates of 2018-01-05 to 2021-12-30 with one
encoding changed (in memory, into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/bmw/sens_bmw_1821.py <scratch-out>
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
dates = B.weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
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


def outlooks(fn):
    f = copy.deepcopy(facts0)
    for p in f["prints"]:
        if p.get("outlook") and p["fy"] >= 2017:
            fn(p, p["outlook"])
    return f


def set_eps(year, eps):
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        if year in v["eps_normalized"]:
            v["eps_normalized"][year] = eps
    return f


def no_base(p, o):
    o.pop("auto_ebit_margin_base", None)
    o.pop("auto_ebit_margin_base_note", None)


def bound_as_point(p, o):
    if "auto_ebit_margin_bound" in o:
        o["auto_ebit_margin_range"] = [o["auto_ebit_margin_bound"]] * 2


def first_ranges(p, o):          # the 2021 revisions unused: the range the year's first outlook gave stands
    if o.get("auto_ebit_margin_was"):
        lo, hi = [float(x) for x in o["auto_ebit_margin_was"].split()[1::2]]
        o["auto_ebit_margin_range"] = [lo, hi]


def no_events():
    f = copy.deepcopy(facts0)
    for e in f["events"]:          # the variant reads the event's own words as not acknowledged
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
variants = [
    ("no margin step (every outlook range read as words)", facts0, "MARGIN_GUIDED = False\nFY_MARGIN_BASE = PREV_FY_MARGIN\n" + engine0),
    ("the 2018 step from FY17 as reported (8.88%), not the '2017 adjusted' 9.2%", outlooks(no_base), engine0),
    ("'at least 7' (Q3 2018) read as a point step to 7%", outlooks(bound_as_point), engine0),
    ("the 2021 revisions unused (6-8% stands)", outlooks(first_ranges), engine0),
    ("FY2017 without the US tax reform benefit (13.07 x 7,698/8,675 = 11.60, derived)", set_eps("2017", 11.60), engine0),
    ("FY2019 without the EU antitrust provision (7.47 x 6,422/5,022 = 9.55, derived)", set_eps("2019", 9.55), engine0),
    ("EV not on the watch list (no event)", no_events(), engine0),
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
