#!/usr/bin/env python3
"""How far each STT 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a scratch
folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/stt/sens_stt_2010.py <scratch-out>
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
dates = weekly_dates("2010-01-04", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()
tax["anachronisms"] = {**tax["anachronisms"], "terms": []}      # the scan is the validator's work, not the classifier's
CHECK0, YEARS0 = B.check_print, B.minus_years


def classify_all(facts, engine, tag, check=True, window=10):
    out = os.path.join(OUT, tag)
    shutil.rmtree(out, ignore_errors=True)
    B.check_print = CHECK0 if check else (lambda *a: None)
    B.minus_years = lambda d, n: YEARS0(d, window if n == 10 else n)
    res = {}
    for d in dates:
        with contextlib.redirect_stdout(io.StringIO()):
            B.build(d, facts, raw, spx, engine, out)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"], g["RESULT"]["adj_gap"], g["RESULT"]["ratio_b"])
    B.check_print, B.minus_years = CHECK0, YEARS0
    return res


def facts():
    return copy.deepcopy(facts0)


def with_eps(new, gaap_words=False):
    """The facts with some years' EPS replaced in every vintage and full year that holds them."""
    f = facts()
    for v in f["history_vintages"]:
        v["eps_normalized"].update({y: e for y, e in new.items() if y in v["eps_normalized"]})
    for p in f["prints"]:
        for x in [p] + p.get("restated", []):
            a = x.get("fy_actual")
            if a and str(a["fy"]) in new:
                a["eps_normalized"] = new[str(a["fy"])]
    return f


def goals(eps=None, rev=None, years=(2010,)):
    """A yearly goal added on the day of the Q4 release before it (both measures, as the builder asks)."""
    f = facts()
    for y in years:
        p = [p for p in f["prints"] if p["quarter"] == f"Q4 {y - 1}"][0]
        f["guides"].append(dict(published=p["published"], source=p["source"], fy=y, text="SENS", quotes=[], eps=[eps[y]] * 2, eps_mid=eps[y], rev_growth=[rev[y]] * 2, rev_mid=rev[y]))
    f["guides"].sort(key=lambda g: g["published"])
    return f


def signals(where):
    f = facts()
    for p in f["prints"]:
        for x in [p] + p.get("restated", []):
            x.update({"BEAR": dict(sales_pct=x["sales_pct"], custody_pct=-60.0, expense_gap_pp=60.0, fee_pct=-60.0, pretax_margin_bp=-9000.0),
                      "XBULL": dict(sales_pct=x["sales_pct"], custody_pct=60.0, expense_gap_pp=-60.0, fee_pct=60.0, pretax_margin_bp=9000.0)}[where])
    return f


def forward(fn):
    """The forward growth replaced by a function of the print: one early 'quarter' guide per print."""
    f = facts()
    f["guides"] = [g for g in f["guides"] if g["published"] < "2010-01-01" or "rev_growth" not in g]
    for p in f["prints"]:
        if p["published"] >= "2010-01-01":
            fy, q = p["fy"] + (1 if p["q"] == 4 else 0), p["q"] % 4 + 1
            f["guides"].append(dict(published=p["published"], source=p["source"], fy=fy, text="SENS", quotes=[], quarter=f"Q{q} {fy}", rev_growth=[fn(p)] * 2))
    f["guides"].sort(key=lambda g: g["published"])
    return f


GAAP = {"2001": 1.90, "2002": 3.10, "2003": 2.15, "2004": 2.35, "2006": 3.26, "2007": 3.45, "2008": 4.30, "2009": 3.46}
FYG = {p["fy"]: p["fy_actual"]["sales_growth"] for p in facts0["prints"] if p.get("fy_actual")}
last_year = lambda p: FYG[p["fy"] if p["q"] == 4 else p["fy"] - 1]
V = {}
V["FY2009 at GAAP before the extraordinary loss ($3.46)"] = (with_eps({"2009": 3.46}), True, 10)
V["FY2009 on the new operating basis, without the accretion ($3.32)"] = (with_eps({"2009": 3.32}), True, 10)
V["GAAP in every year"] = (with_eps(GAAP), True, 10)
V["the company's operating basis throughout: $3.32, $3.40, $3.73, $3.95 for FY2009-FY2012"] = (with_eps({"2009": 3.32, "2010": 3.40, "2011": 3.73, "2012": 3.95}), True, 10)
V["one-offs out and the accretion in, derived from per-share effects: $4.26, $4.00, $4.22 for FY2010-FY2012"] = (with_eps({"2010": 4.26, "2011": 4.00, "2012": 4.22}), True, 10)
V["2010: 'modestly below the lower end' read as +10% on $4.11, revenue flat"] = (goals({2010: 4.52}, {2010: 0.0}), True, 10)
V["2010: 'slightly above' $3.32 read as a goal, revenue flat"] = (goals({2010: 3.32}, {2010: 0.0}), True, 10)
f = facts()
f["guides"] = [g for g in f["guides"] if "quarter" not in g]
V["the early Q2 2010 revenue figure unused"] = (f, True, 10)
V["forward growth: the last full year's instead of the latest quarter's"] = (forward(last_year), True, 10)
V["forward growth: zero"] = (forward(lambda p: 0.0), True, 10)
f = facts()
for v in f["history_vintages"]:
    v["diluted_shares_m"] = {y: 1000.0 for y in v["diluted_shares_m"]}
for p in f["prints"]:
    for x in [p] + p.get("restated", []):
        if x.get("fy_actual"):
            x["fy_actual"]["diluted_shares_m"] = 1000.0
V["no share-count term"] = (f, True, 10)
V["a five-year P/E window"] = (facts(), True, 5)
V["a three-year P/E window"] = (facts(), True, 3)
V["custody, expense, fee and margin signals at BEAR"] = (signals("BEAR"), False, 10)
V["custody, expense, fee and margin signals at XBULL"] = (signals("XBULL"), False, 10)


def one(item):
    i, (name, (f_, check, window)) = item
    return name, classify_all(f_, engine0, f"v{i}", check, window)


def tally(r, j):
    c = {}
    for d in dates:
        c[r[d][j]] = c.get(r[d][j], 0) + 1
    return c


if __name__ == "__main__":
    base = classify_all(facts0, engine0, "main")
    print("main:", tally(base, 0), tally(base, 1), flush=True)
    with multiprocessing.Pool(4) as pool:
        for name, r in pool.imap(one, enumerate(V.items())):
            moves = {}
            for d in dates:
                if base[d][0] != r[d][0]:
                    k = f"{base[d][0]}->{r[d][0]}"
                    moves[k] = moves.get(k, 0) + 1
            n, t = sum(moves.values()), sum(base[d][1] != r[d][1] for d in dates)
            print(f"{name}: {n} classes {moves}, {t} tiers; {sum(base[d] != r[d] for d in dates)} dates move; {tally(r, 0)}", flush=True)
