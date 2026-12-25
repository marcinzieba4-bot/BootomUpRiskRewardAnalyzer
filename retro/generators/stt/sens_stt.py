#!/usr/bin/env python3
"""How far each STT 2008-2009 judgement call moves the classes: rebuild the dates with one encoding changed (in memory,
into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/stt/sens_stt.py <scratch-out>

The encodings tried are STT's own (retro/README.md, "STT"); copy the pattern, not the cases, for another ticker.
"""
import contextlib
import copy
import io
import json
import multiprocessing
import os
import runpy
import shutil
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_stt as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402

facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("STT"), load_series("^GSPC")
dates = weekly_dates("2008-01-01", "2008-12-31", sorted(raw), facts0["prints"]) + \
    weekly_dates("2009-01-05", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()
CHECK0 = B.check_print


def classify_all(facts, engine, tag, check=True):
    out = os.path.join(OUT, tag)
    shutil.rmtree(out, ignore_errors=True)
    B.check_print = CHECK0 if check else (lambda *a: None)
    res = {}
    for d in dates:
        with contextlib.redirect_stdout(io.StringIO()):
            B.build(d, facts, raw, spx, engine, out)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"], g["RESULT"]["adj_gap"], g["RESULT"]["ratio_b"])
    B.check_print = CHECK0
    return res


def diff(a, b):
    cls = sum(a[d][0] != b[d][0] for d in dates)
    tier = sum(a[d][1] != b[d][1] for d in dates)
    moves = {}
    for d in dates:
        if a[d][0] != b[d][0]:
            k = f"{a[d][0]}->{b[d][0]}"
            moves[k] = moves.get(k, 0) + 1
    # every class stands in this range, so the distance to the next one is shown too: dates whose gap or ratio B moves, and the smallest gap
    # (a class other than CHEAP starts below +0.20)
    return cls, tier, moves, sum(a[d][2:] != b[d][2:] for d in dates), min((b[d][2], d) for d in dates)


base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers, "smallest gap", min((base[d][2], d) for d in dates))
json.dump(base, open(os.path.join(OUT, "main.json"), "w"), indent=0)

def facts():
    return copy.deepcopy(facts0)


def each_print(f):
    """Every print and restatement of the sheet."""
    for p in f["prints"]:
        yield p
        yield from p.get("restated", [])


def with_eps(new, f=None):
    """The facts with some years' EPS replaced in every vintage and full year that holds them."""
    f = f or facts()
    for v in f["history_vintages"]:
        v["eps_normalized"].update({y: e for y, e in new.items() if y in v["eps_normalized"]})
    for p in each_print(f):
        a = p.get("fy_actual")
        if a and str(a["fy"]) in new:
            a["eps_normalized"] = new[str(a["fy"])] if new[str(a["fy"])] is not None else a["eps_gaap"]
    return f


def goals(f, eps=None, rev=None):
    """Replace each goal's EPS and revenue midpoints by a function of the goal."""
    for g in f["guides"]:
        if eps and "eps" in g:
            g["eps_mid"] = eps(g)
            g["eps"] = [g["eps_mid"]] * 2
            g.pop("eps_growth", None)
        if rev and "rev_growth" in g:
            g["rev_growth"] = [rev(g)] * 2
    return f


GAAP = {"1999": 1.89, "2001": 1.90, "2002": 3.10, "2003": 2.15, "2004": 2.35, "2006": 3.26, "2007": 3.45}
LAST = {2007: 3.46, 2008: 4.57}
last_op = lambda g: LAST.get(g["fy"]) or (5.21 if g["published"] < "2009-02-05" else 5.61)      # the last full year, no goal used
last_gaap = lambda g: {2007: 3.26, 2008: 3.45}.get(g["fy"]) or (3.89 if g["published"] < "2009-02-05" else 4.30)


def latest_growth(f):
    """The latest quarter's GAAP revenue growth in place of the year's goal (the UNP rule): one goal per print, on the print's date."""
    out = [{k: v for k, v in g.items() if k not in ("rev_growth", "rev_mid")} for g in f["guides"]]
    for p in f["prints"]:
        fy = p["fy"] + (1 if p["q"] == 4 else 0)
        out.append(dict(published=p["published"], source=p["source"], fy=fy, rev_growth=[p["sales_pct"]] * 2, text="SENS", quotes=[]))
    f["guides"] = sorted(out, key=lambda g: g["published"])
    return f


def gaap(f):
    f = with_eps({**GAAP, "2008": None}, f)
    for v in f["history_vintages"]:
        if "2008" in v["eps_normalized"]:
            v["eps_normalized"]["2008"] = 4.30
    return f


def op_quarters(f):
    """The releases' operating-basis revenue and expenses (fully taxable-equivalent) in the signals."""
    OP = {"Q3 2007": (2257, 1524, 1548, 1090), "Q4 2007": (2496, 1634, 1649, 1178), "Q1 2008": (2600, 1708, 1748, 1213), "Q2 2008": (2700, 1933, 1809, 1358),
          "Q3 2008": (2536, 2257, 1695, 1548), "Q4 2008": (2641, 2496, 1806, 1649), "Q1 2009": (2027, 2600, 1287, 1748), "Q2 2009": (2153, 2700, 1352, 1809),
          "Q3 2009": (2267, 2536, 1472, 1695)}
    for p in f["prints"]:
        if p["quarter"] in OP:
            for x in [p] + p.get("restated", []):
                r = x["raw"]
                r["revenue_m"], r["revenue_m_prior"], r["expense_m"], r["expense_m_prior"] = OP[p["quarter"]]
                if x is not p and p["quarter"] == "Q4 2008":
                    r["expense_m"] = 1528
                r["pretax_m"], r["pretax_m_prior"] = r["revenue_m"] - r["expense_m"] - r["provision_m"], r["revenue_m_prior"] - r["expense_m_prior"]
                x.update(B.derived(r))
    return f


def signals(f, where):
    """Every data signal at one end of its thresholds."""
    for p in each_print(f):
        p.update({"BEAR": dict(sales_pct=-60.0, custody_pct=-60.0, expense_gap_pp=60.0, fee_pct=-60.0, pretax_margin_bp=-9000.0),
                  "XBULL": dict(sales_pct=60.0, custody_pct=60.0, expense_gap_pp=-60.0, fee_pct=60.0, pretax_margin_bp=9000.0)}[where])
    return f


variants = {}
variants["GAAP in every year, the operating-basis goals as text (the last full year stands, the latest quarter's growth)"] = (latest_growth(goals(gaap(facts()), eps=last_gaap)), True)
variants["GAAP in the history only, the goals kept"] = (gaap(facts()), True)
variants["no goal used for EPS: the last operating-basis year stands"] = (goals(facts(), eps=last_op), True)
variants["no goal used at all (EPS and revenue)"] = (latest_growth(goals(facts(), eps=last_op)), True)
variants["the revenue goals unused: the latest quarter's growth"] = (latest_growth(facts()), True)
variants["words read as the end they name (2008 low end, middle, high end; 2009 the weaker end)"] = (None, True)
variants["2007 revenue at the bound of 30% (2 dates)"] = (goals(facts(), rev=lambda g: 30.0 if g["fy"] == 2007 else sum(g["rev_growth"]) / 2), True)
variants["the goals' 2009 'approximately flat' as words (5.21 and the latest quarter's growth, 2 dates)"] = (goals(facts(), rev=lambda g: 7.8 if g["published"] == "2009-01-20" else sum(g["rev_growth"]) / 2), True)
variants["the October 2009 goal unused: February's ranges stand"] = (None, True)
variants["2002 at $2.16 and 2003 at $2.29, without the businesses sold"] = (with_eps({"2002": 2.16, "2003": 2.29}), True)
variants["Q4 2008 and FY2008 not updated on 2009-02-05 ($5.21 to the end)"] = (None, True)
variants["Q3 2009 not restated by its 10-Q"] = (None, True)
variants["operating-basis revenue and expenses in the signals"] = (op_quarters(facts()), True)
variants["no share-count term"] = (None, True)
variants["every data signal at BEAR"] = (signals(facts(), "BEAR"), False)
variants["every data signal at XBULL"] = (signals(facts(), "XBULL"), False)

f = facts()
add = []
for g in f["guides"]:
    j = {"2008-01-15": 0.0, "2008-02-05": .5, "2008-04-15": .5, "2008-06-03": .5, "2008-07-15": 1.0, "2008-10-15": 1.0, "2009-04-21": 0.0}.get(g["published"])
    if j is None:
        continue
    lo, hi, r = ((5.027, 5.2555), (14.0, 17.0), 1.0 if g["published"] == "2008-06-03" else j) if g["fy"] == 2008 else ((4.7124, 4.9368), (-12.0, -8.0), j)[0:3]
    a, b = (lo, hi) if g["fy"] == 2008 else (lo, hi)
    g["eps_mid"] = round(a[0] + (a[1] - a[0]) * j, 4)
    g["eps"], g["rev_growth"] = [g["eps_mid"]] * 2, [b[0] + (b[1] - b[0]) * r] * 2
    g.pop("eps_growth", None)
variants["words read as the end they name (2008 low end, middle, high end; 2009 the weaker end)"] = (f, True)
f = facts()
f["guides"] = [g for g in f["guides"] if g["published"] != "2009-10-20"]
variants["the October 2009 goal unused: February's ranges stand"] = (f, True)
f = facts()
for p in f["prints"]:
    if p["quarter"] == "Q4 2008":
        p.pop("restated")
f["history_vintages"][2]["eps_normalized"]["2008"] = 5.21
variants["Q4 2008 and FY2008 not updated on 2009-02-05 ($5.21 to the end)"] = (f, True)
f = facts()
f["prints"][-1].pop("restated")
variants["Q3 2009 not restated by its 10-Q"] = (f, True)
f = facts()
for v in f["history_vintages"]:
    v["diluted_shares_m"] = {y: 1000.0 for y in v["diluted_shares_m"]}
for p in each_print(f):
    if p.get("fy_actual"):
        p["fy_actual"]["diluted_shares_m"] = 1000.0
variants["no share-count term"] = (f, True)


def one(item):
    i, (name, (f, check)) = item
    r = classify_all(f, engine0, f"v{i}", check)
    return name, diff(base, r)


if __name__ == "__main__":
    with multiprocessing.Pool(4) as pool:
        for name, (cls, tier, moves, n, low) in pool.imap(one, enumerate(variants.items())):
            print(f"{name}: {cls} classes {moves}, {tier} tiers; {n} dates move, smallest gap {low[0]:+.2f} ({low[1]})", flush=True)
