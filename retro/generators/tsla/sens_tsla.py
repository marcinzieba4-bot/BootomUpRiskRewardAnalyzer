#!/usr/bin/env python3
"""How far each TSLA 2008-2021 judgement call moves the classes: rebuild the 49 built dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/tsla/sens_tsla.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_tsla as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("TSLA"), load_series("^GSPC")
tsla = B.trading_days("TSLA")
dates = [d for d in weekly_dates("2021-01-01", "2021-12-31", sorted(spx), facts0["prints"])
         if not B.gate(d, facts0, {k: c for k, c in tsla.items() if k <= d})]
assert len(dates) == 49, len(dates)
tax = T.load_taxonomy()


def classify_all(facts, engine, edit=None):
    """edit(date, model text) -> model text: a change of the constants a model prints."""
    out = os.path.join(OUT, "v")
    shutil.rmtree(out, ignore_errors=True)
    res = {}
    for d in dates:
        with contextlib.redirect_stdout(io.StringIO()):
            B.build(d, facts, raw, spx, engine, out)
        p = os.path.join(out, d, "model.py")
        if edit:
            with open(p, encoding="utf-8") as fh:
                s = fh.read()
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(edit(d, s))
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(p, run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    shutil.rmtree(out, ignore_errors=True)
    return res


def swap(old, new):
    def f(d, s):
        assert s.count(old) == 1, old
        return s.replace(old, new)
    return f


def signals_at(col):
    e = engine0
    for k, v in {"deliveries_pct": (20.0, 753.0), "auto_gm_bp": (-3790.0, 1910.0), "sales_pct": (-41.0, 387.0), "opex_gap_pp": (114.0, -365.0),
                 "op_margin_bp": (-2840.0, 9240.0)}.items():
        old = f'_f(LATEST["{k}"])'
        assert e.count(old) == 1, k
        e = e.replace(old, repr(v[col]))
    return e


def fwd50(d, s):          # the multi-year average growth of deliveries read as BASE's rate
    i = s.index("FWD_GUIDE       = ")
    j = s.index("\n", i)
    return s[:i] + "FWD_GUIDE       = (50.0, 50.0)" + s[j:]


def early_count(d, s):    # the delivery release's count in the signal before the update
    e = [x for x in facts0["deliveries"] if x["published"] <= d]
    p = [x for x in facts0["prints"] if x["published"] <= d][-1]
    if not e or (e[-1]["fy"], e[-1]["q"]) <= (p["fy"], p["q"]):
        return s
    ago = {"Q1 2021": 88496, "Q2 2021": 90891, "Q3 2021": 139593}[e[-1]["quarter"]]
    old = f"'deliveries_pct': {p['deliveries_pct']}"
    assert s.count(old) == 1
    return s.replace(old, f"'deliveries_pct': {round((e[-1]['deliveries'] / ago - 1) * 100, 1)}")


ng = copy.deepcopy(facts0)
for p in ng["prints"]:
    if p.get("fy_actual"):
        p["fy_actual"]["eps_gaap"] = p["fy_actual"]["eps_non_gaap"]
for v in ng["history_vintages"]:
    if v.get("eps_normalized"):
        v["eps_normalized"] = {"2020": 2.24}
rows = facts0["rule_t_years"]["pairs"]
rh = {2010: rows["2011"]["prior"]["revenue_m"], **{int(y): r["current"]["revenue_m"] for y, r in rows.items()}}


def long_rev(d, s):       # the revenue history of the ten years to FY2020 instead of FY2020 alone (the growth factor, the bridge's bull)
    i = s.index("REVENUE_HIST  = ")
    j = s.index("\n", i)
    return s[:i] + "REVENUE_HIST  = " + repr({y: round(v / 1000, 3) for y, v in rh.items() if y > 2010}) + s[j:]


V = {
    "every signal at its BEAR value": (facts0, signals_at(0), None),
    "every signal at its XBULL value": (facts0, signals_at(1), None),
    "the 50% multi-year delivery growth as BASE's rate": (facts0, engine0, fwd50),
    "BASE at zero revenue growth": (facts0, engine0, lambda d, s: fwd50(d, s).replace("(50.0, 50.0)", "(0.0, 0.0)")),
    "the delivery releases' early counts in the signal": (facts0, engine0, early_count),
    "the revenue history from FY2011": (facts0, engine0, long_rev),
    "the company's non-GAAP FY2020 EPS ($2.24)": (ng, engine0, None),
    "EV off the watch list, no factor pair": (facts0, engine0.replace("] + [tuple(f) for f in THEME_FACTORS]", "]"), None),
    "CYCLICAL instead of DURABLE": (facts0, engine0, swap('"kind": "DURABLE"', '"kind": "CYCLICAL"')),
}
names = [None] + list(V)
if len(sys.argv) > 2:     # one variant by number, so that several can run side by side: 0 is the main case
    names = [names[int(sys.argv[2])]]
main = {os.path.basename(p): json.load(open(os.path.join(p, "analysis.json"), encoding="utf-8")) for p in
        [os.path.join(B.OUT, d) for d in dates]}
base = {d: (a["classification"]["price_state"], a["legacy_signal_short"]) for d, a in main.items()}
for n in names:
    if n is None:
        r = classify_all(facts0, engine0)
        c, t = {}, {}
        for d in dates:
            c[r[d][0]] = c.get(r[d][0], 0) + 1
            t[r[d][1]] = t.get(r[d][1], 0) + 1
        print(f"main: {c} {t}; reproduces the run: {r == base}", flush=True)
        continue
    r = classify_all(*V[n])
    ch = [d for d in dates if r[d][0] != base[d][0]]
    mv = {}
    for d in ch:
        k = f"{base[d][0]}->{r[d][0]}"
        mv[k] = mv.get(k, 0) + 1
    print(f"{n}: {len(ch)} classes {mv}{f' ({ch[0]} .. {ch[-1]})' if ch else ''}, {sum(r[d][1] != base[d][1] for d in dates)} tiers", flush=True)
