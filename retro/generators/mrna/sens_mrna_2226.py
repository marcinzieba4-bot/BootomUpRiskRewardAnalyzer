#!/usr/bin/env python3
"""How far each MRNA 2022-2026 judgement call moves the classes: rebuild the built dates (2022-02-25 to 2026-11-27) with one encoding
changed (in memory, into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/mrna/sens_mrna_2226.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_mrna as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("MRNA"), load_series("^GSPC")
mrna = B.trading_days("MRNA")
dates = [d for d in weekly_dates("2022-01-01", "2026-11-27", sorted(spx), facts0["prints"])
         if not B.gate(d, facts0, {k: c for k, c in mrna.items() if k <= d})]
assert len(dates) == 249, len(dates)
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
    vals = {"sales_pct": (-201.0, 2200.0), "other_pct": (-143.0, 905.0), "rd_pct": (307.0, 9.0), "opex_gap_pp": (179.0, -2136.0),
            "pretax_margin_bp": (-122160.0, 76570.0)}
    e = engine
    for k, (bear, xbull) in vals.items():
        old = f'_f(LATEST["{k}"])'
        assert e.count(old) == 1, k
        e = e.replace(old, repr(bear if col == 2 else xbull))
    return e


def guides(update):
    f = copy.deepcopy(facts0)
    for g in f["guides"]:
        update(g)
    return f


base = classify_all(facts0, engine0, "main")
cnt, tiers, by_year = {}, {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
    by_year.setdefault(d[:4], {}).setdefault(base[d][0], 0)
    by_year[d[:4]][base[d][0]] += 1
print("main:", cnt, tiers)
print("by year:", by_year)
json.dump(base, open(os.path.join(OUT, "main_mrna_2226.json"), "w"), indent=0)
V = {}
V["every signal at its BEAR value"] = (facts0, signals_at(engine0, 2))
V["every signal at its XBULL value"] = (facts0, signals_at(engine0, 5))
old = "BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0"
assert engine0.count(old) == 1
V["no net share change in BASE"] = (facts0, engine0.replace(old, "BUYBACK = 0.0"))
off = lambda g: g.update(field=False, why=g.get("why", "unused in this sensitivity"))
V["no guide used (BASE the latest quarter's revenue growth)"] = (guides(off), engine0)
V["the pre-announcement points unused"] = (guides(lambda g: off(g) if "pre-announcement" in g.get("note", "") else None), engine0)


def apa(g):   # the contract totals and floors read as point guides on product sales
    q = g["quote"]
    pts = {"approximately $18.5 billion": 18.5, "approximately $19 billion and": 19.0, "are approximately $21 billion": 21.0,
           "$4.5-$5.5 billion": 5.0, "approximately $5.0 billion": 5.0, "approximately $5 billion currently contracted": 5.0}
    for k, v in pts.items():
        if k in q and not g["field"]:
            g.update(field=True, kind="fy", basis="product_sales", usd_b=[v, v])


V["the APA and contracted totals as point guides"] = (guides(apa), engine0)


def bounds(g):   # the one-sided bounds read as fields: 'at least $6 billion' a point, 'up to 10%' a 0-10% range
    if g["field"]:
        return
    if "at least $6 billion" in g["quote"]:
        g.update(field=True, kind="fy", basis="product_sales", usd_b=[6.0, 6.0])
    elif "up to 10%" in g["quote"]:
        g.update(field=True, kind="fy", basis="revenue", growth_pct=[0.0, 10.0])


V["the one-sided bounds as fields"] = (guides(bounds), engine0)
# the revenue history from 2016 (the start-up years in the revenue history, as in rule T): growth factor and the bridge's bull
f = copy.deepcopy(facts0)
early = {y: round(v["revenue_m"] / 1000, 3) for y, v in facts0["rule_t_years"]["years"].items() if int(y) < 2021}
for v in f["history_vintages"]:
    if "eps_normalized" in v:
        v["revenue_usd_b"] = {**early, **v["revenue_usd_b"]}
V["revenue history from 2016"] = (f, engine0)
for name, (f, e) in V.items():
    n, nt, mv, span = diff(base, classify_all(f, e, "v"))
    print(f"{name}: {n} classes {mv}{f' ({span[0]} .. {span[1]})' if span else ''}, {nt} tiers", flush=True)
