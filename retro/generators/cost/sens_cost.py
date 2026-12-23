#!/usr/bin/env python3
"""How far each COST judgement call moves the classes: rebuild the dates with one encoding changed (in memory, into a scratch folder)
and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/cost/sens_cost.py <scratch-out> [START END]      # default 2008-01-01 2009-12-31
"""
import collections, contextlib, copy, io, json, multiprocessing, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_cost as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402

START, END = sys.argv[2:4] if len(sys.argv) > 3 else ("2008-01-01", "2009-12-31")
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("COST"), load_series("^GSPC")
dates = weekly_dates(START, END, sorted(raw), facts0["prints"])
tax = T.load_taxonomy()
SRC = open(B.__file__, encoding="utf-8").read()


def module(*pairs):
    """A copy of build_cost with passages of its source replaced (the module on disk is untouched)."""
    src = SRC
    for a, b in pairs:
        assert src.count(a) == 1, a
        src = src.replace(a, b)
    m = types.ModuleType("variant")
    m.__file__ = B.__file__
    exec(compile(src, B.__file__, "exec"), m.__dict__)
    return m


def eps(f, table):       # {year: EPS} in every vintage that holds the year, and in a Q4 release's year
    for v in f["history_vintages"]:
        for y, e in table.items():
            if y in v["eps_normalized"]:
                v["eps_normalized"][y] = e
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and str(a["fy"]) in table:
            a["eps_normalized"] = table[str(a["fy"])]


def reported(f):         # the quarters' growth and margins as reported, nothing taken out of the year-ago quarter
    for p in f["prints"]:
        r = p["raw"]
        zero = dict(ns=0, mf=0, cogs=0, op=0)
        gm = lambda s: (r["ns" + s] - r["cogs" + s]) / r["ns" + s] * 100
        om = lambda s: r["op" + s] / r["ns" + s] * 100
        r1, r2 = lambda x: round(x + 0.0, 1), lambda x: round(x + 0.0, 2)
        p.update(adjust=zero, adjust_prior=zero, adjust_note="", sales_pct=p["sales_pct_reported"], membership_pct=r1((r["mf"] / r["mf0"] - 1) * 100),
                 gross_margin=r2(gm("")), gross_margin_bp=r1((gm("") - gm("0")) * 100), op_margin=r2(om("")), op_margin_bp=r1((om("") - om("0")) * 100))


GAAP = {"1999": 1.11, "2005": 2.18, "2007": 2.37}
V = [("base", None, None, None)]
V.append(("EPS as reported in fiscal 1999, 2005 and 2007 ($1.11, $2.18, $2.37)", lambda f: eps(f, GAAP), None, None))
V.append(("fiscal 1999 alone as reported ($1.11)", lambda f: eps(f, {"1999": 1.11}), None, None))
V.append(("fiscal 2005 alone as reported ($2.18)", lambda f: eps(f, {"2005": 2.18}), None, None))
V.append(("fiscal 2007 alone as reported ($2.37)", lambda f: eps(f, {"2007": 2.37}), None, None))
V.append(("fiscal 2008 without its LIFO charge and settlement ($2.96)", lambda f: eps(f, {"2008": 2.96}), None, None))
V.append(("quarters as reported (nothing taken out of the year-ago quarter)", reported, None, None))
FX = {"Q1 FY09": 3, "Q2 FY09": 8, "Q3 FY09": 9, "Q1 FY10": 0}        # comparable sales without currency (and gasoline) less as reported
V.append(("BASE growth plus the comps' stated currency and gasoline effect", None,
          ('fwd = [latest["sales_pct"]] * 2', f'fwd = [round(latest["sales_pct"] + {FX!r}.get(latest["quarter"], 0), 1)] * 2'), None))
CX = {"Q1 FY09": 4, "Q2 FY09": 5, "Q3 FY09": 2, "Q1 FY10": 3}
V.append(("comparable sales without currency and gasoline from Q1 FY09 as the signal",
          lambda f: [p.update(comps_pct=CX[p["quarter"]]) for p in f["prints"] if p["quarter"] in CX], None, None))
V.append(("Q4 FY09 comparable sales at BEAR instead of n/r",
          lambda f: [p.update(comps_pct=-9, comps_us=-9, comps_intl=-9) for p in f["prints"] if p["quarter"] == "Q4 FY09"], None, None))
V.append(("BASE growth 3 points lower", None, ('fwd = [latest["sales_pct"]] * 2', 'fwd = [round(latest["sales_pct"] - 3, 1)] * 2'), None))
V.append(("BASE growth 3 points higher", None, ('fwd = [latest["sales_pct"]] * 2', 'fwd = [round(latest["sales_pct"] + 3, 1)] * 2'), None))
V.append(("a five-year P/E window", None, ("window = [d for d in days if d > minus_years(as_of, 10)]", "window = [d for d in days if d > minus_years(as_of, 5)]"), None))
SCORE = "def score_signal(val, base_f, bull_f, xbull_f, hib):\n"
for lab, n in (("BEAR", 1), ("XBULL", 4)):
    V.append((f"every data signal at {lab}", None, None, (SCORE, SCORE + f"    if xbull_f != 4.0:\n        return {n}\n")))


def one(k):
    name, ff, mm, ee = V[k]
    f = copy.deepcopy(facts0)
    if ff:
        ff(f)
    mod, eng = module(mm) if mm else B, engine0
    if ee:
        assert eng.count(ee[0]) == 1
        eng = eng.replace(*ee)
    out, res = os.path.join(OUT, f"v{k}"), {}
    shutil.rmtree(out, ignore_errors=True)
    for d in dates:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            mod.build(d, f, raw, spx, eng, out)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"], g["RESULT"]["adj_gap"])
    shutil.rmtree(out)
    return res


if __name__ == "__main__":
    with multiprocessing.get_context("fork").Pool(4) as pool:
        R = pool.map(one, range(len(V)), chunksize=1)
    b = R[0]
    print("base:", dict(collections.Counter(x[0] for x in b.values())), dict(collections.Counter(x[1] for x in b.values())))
    for (name, *_), r in list(zip(V, R))[1:]:
        ch = [d for d in dates if r[d][0] != b[d][0]]
        mv = dict(collections.Counter(f"{b[d][0]}->{r[d][0]}" for d in ch))
        print(f"{name}: {len(ch)} classes, {sum(r[d][1] != b[d][1] for d in dates)} tiers {mv}" + (f" {ch[0]}..{ch[-1]}" if ch else ""))
