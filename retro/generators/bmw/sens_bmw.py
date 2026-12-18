#!/usr/bin/env python3
"""How far each BMW 2016-2017 judgement call moves the classes: rebuild the 94 built dates (2016-03-18 to 2017-12-29) with one encoding
changed (in memory, into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/bmw/sens_bmw.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_bmw as B  # noqa: E402
import retro_tool as T  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
dates = [d for d in B.weekly_dates("2008-01-01", "2017-12-31", sorted(raw), facts0["prints"]) if d >= "2016-03-18"]
assert len(dates) == 94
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
    """Every scored signal at one of its thresholds (BEAR or XBULL), from the engine's own SIGNALS table."""
    vals = {"deliveries_pct": (-29.0, 14.0), "fs_pbt_pct": (-31.0, 15.0), "sales_pct": (-22.0, 19.0), "pretax_margin_bp": (-1270.0, 720.0)}
    e = engine
    for k, (bear, xbull) in vals.items():
        old = f'_f(LATEST["{k}"])'
        assert e.count(old) == 1, k
        e = e.replace(old, repr(bear if col == 2 else xbull))
    old = 'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else _f(LATEST["auto_ebit_margin_bp"])'
    assert e.count(old) == 1
    return e.replace(old, repr(-210.0 if col == 2 else 20.0))


def set_eps(facts, year, eps):
    f = copy.deepcopy(facts)
    for v in f["history_vintages"]:
        if year in v["eps_normalized"]:
            v["eps_normalized"][year] = eps
    return f


base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print(f"main: {cnt}; legacy tiers {tiers}")
by_year = {}
for d in dates:
    by_year.setdefault(d[:4], {}).setdefault(base[d][0], 0)
    by_year[d[:4]][base[d][0]] += 1
print("  by year:", by_year)
variants = [
    ("no margin step (the 8-10% range read as words)", facts0, "MARGIN_GUIDED = False\nFY_MARGIN_BASE = PREV_FY_MARGIN\n" + engine0),
    ("the margin step at the range's low end (8%)", facts0, "FY_MARGIN_BASE = 8.0\n" + engine0),
    ("the margin step at the range's high end (10%)", facts0, "FY_MARGIN_BASE = 10.0\n" + engine0),
    ("2012 EPS at the BMW stock table's 7.77 (not the in-figures 7.75)", set_eps(facts0, "2012", 7.77), engine0),
    ("signals at BEAR", facts0, signals_at(engine0, 2)),
    ("signals at XBULL", facts0, signals_at(engine0, 5)),
]
for name, f, e in variants:
    n, nt, mv, span = diff(base, classify_all(f, e, "v"))
    print(f"{name}: {n} classes move {mv} {span or ''}; {nt} legacy tiers move", flush=True)
