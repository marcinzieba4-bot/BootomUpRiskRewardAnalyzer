#!/usr/bin/env python3
"""How far each STT 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (in memory, into a scratch
folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/stt/sens_stt_2022.py <scratch-out> [first variant] [last variant]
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
START, END = "2022-01-03", "2026-12-18"
dates = weekly_dates(START, END, sorted(raw), facts0["prints"])
assert len(dates) == 259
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
    shutil.rmtree(out, ignore_errors=True)
    B.check_print, B.minus_years = CHECK0, YEARS0
    return res


def facts():
    return copy.deepcopy(facts0)


LAST_RECAST = "2019-04-23"                                                       # FY2017 and FY2018 are revised from here on


def with_eps(new):
    """The facts with some years' EPS replaced in every vintage and full year that holds them."""
    f = facts()
    for v in f["history_vintages"]:
        if v["published"] >= LAST_RECAST:
            v["eps_normalized"].update({y: e for y, e in new.items() if y in v["eps_normalized"]})
    for p in f["prints"]:
        for x in [p] + p.get("restated", []):
            a = x.get("fy_actual")
            if a and str(a["fy"]) in new:
                a["eps_normalized"] = new[str(a["fy"])]
            for y, w in (a or {}).get("revised", {}).items():
                w["eps_normalized"] = new.get(y, w["eps_normalized"])
    return f


def signals(where):
    f = facts()
    for p in f["prints"]:
        for x in [p] + p.get("restated", []):
            x.update({"BEAR": dict(custody_pct=-60.0, expense_gap_pp=60.0, fee_pct=-60.0, pretax_margin_bp=-9000.0),
                      "XBULL": dict(custody_pct=60.0, expense_gap_pp=-60.0, fee_pct=60.0, pretax_margin_bp=9000.0)}[where])
    return f


def forward(fn):
    """The forward growth replaced by a function of the print: one early 'quarter' guide per print."""
    f = facts()
    for p in f["prints"]:
        if p["published"] >= "2021-10-01":
            fy, q = p["fy"] + (1 if p["q"] == 4 else 0), p["q"] % 4 + 1
            f["guides"].append(dict(published=p["published"], source=p["source"], fy=fy, text="SENS", quotes=[], quarter=f"Q{q} {fy}", rev_growth=[fn(p)] * 2))
    f["guides"].sort(key=lambda g: g["published"])
    return f


def yearly(rows):
    """Revenue goals for a whole year put in the outlooks' place: (published, year, growth)."""
    f = facts()
    for d_, y, g in rows:
        src = [p["source"] for p in f["prints"] if p["published"] == d_][0]
        f["guides"].append(dict(published=d_, source=src, fy=y, text="SENS", quotes=[], rev_growth=[g, g], rev_mid=g))
    f["guides"].sort(key=lambda g: g["published"])
    return f


def targets():
    """The medium-term targets of 2022 (revenue +4.5%, EPS +12.5% a year) read as goals for 2022 and 2023."""
    f = facts()
    for d_, y, b_ in (("2022-01-19", 2022, 7.44), ("2023-01-20", 2023, 7.41)):
        src = [p["source"] for p in f["prints"] if p["published"] == d_][0]
        g = [10.0, 15.0]
        e_ = [round(b_ * (1 + x / 100), 4) for x in g]
        f["guides"].append(dict(published=d_, source=src, fy=y, text="SENS", quotes=[], rev_growth=[4.0, 5.0], rev_mid=4.5, eps_growth=g, eps_base=b_, eps=e_, eps_mid=sum(e_) / 2))
    f["guides"].sort(key=lambda g: g["published"])
    return f


def trailing():
    """The anchor as the sum of the last four quarters' EPS excluding notable items instead of the last full year's (an EPS goal with the print's own growth)."""
    f = facts()
    X = {p["quarter"]: x for p, x in ((p, EXN.get(p["quarter"])) for p in f["prints"]) if x is not None}
    back = lambda q, n: (lambda k: f"Q{k % 4 + 1} {k // 4}")(int(q[3:]) * 4 + int(q[1]) - 1 - n)
    for p in f["prints"]:
        if p["published"] >= "2021-10-01":
            fy, e = p["fy"] + (1 if p["q"] == 4 else 0), round(sum(X[back(p["quarter"], n)] for n in range(4)), 2)
            f["guides"].append(dict(published=p["published"], source=p["source"], fy=fy, text="SENS", quotes=[], rev_growth=[p["sales_pct"]] * 2, rev_mid=p["sales_pct"], eps=[e, e], eps_mid=e))
    f["guides"].sort(key=lambda g: g["published"])
    return f


def exnotable_growth(cut):
    """Some quarters' revenue growth without the notable items the releases name: {quarter: growth}; the expense gap follows."""
    f = facts()
    for p in f["prints"]:
        if p["quarter"] in cut:
            for x in [p] + p.get("restated", []):
                x["sales_pct"] = cut[p["quarter"]]
                x["expense_gap_pp"] = round(x["expense_pct"] - x["sales_pct"], 1)
    return f


# the company's quarterly EPS excluding notable items, as the releases' addenda print them
EXN = {"Q4 2020": 1.69, "Q1 2021": 1.47, "Q2 2021": 1.97, "Q3 2021": 2.00, "Q4 2021": 2.00, "Q1 2022": 1.59, "Q2 2022": 1.94, "Q3 2022": 1.82, "Q4 2022": 2.07, "Q1 2023": 1.52, "Q2 2023": 2.17,
       "Q3 2023": 1.93, "Q4 2023": 2.04, "Q1 2024": 1.69, "Q2 2024": 2.15, "Q3 2024": 2.26, "Q4 2024": 2.60, "Q1 2025": 2.04, "Q2 2025": 2.53, "Q3 2025": 2.78, "Q4 2025": 2.97, "Q1 2026": 2.84, "Q2 2026": 3.65,
       "Q3 2026": 3.69}
GAAP5 = {"2021": 7.19, "2022": 7.19, "2023": 5.58, "2024": 8.21, "2025": 9.40}
GAAPE = {"2017": 5.19, "2018": 6.39, "2019": 5.38, "2020": 6.32}
OPER = {"2012": 3.95, "2013": 4.54, "2014": 5.05, "2015": 4.89, "2016": 5.27}                 # the operating basis of the releases, which left out the accretion
KEPT = {"2017": 5.95, "2018": 6.57, "2019": 5.79, "2020": 6.33, "2021": 7.31, "2022": 7.14, "2023": 7.22, "2024": 8.67, "2025": 9.45}       # repositioning, restructuring and acquisition costs put back
PAY = {"2021": 7.14, "2024": 8.48}                                               # the two amendments of deferred pay put back ($0.30, $0.19)
BOTH = {"2021": 7.01, "2022": 7.14, "2023": 7.22, "2024": 8.48, "2025": 9.45, "2017": 5.95, "2018": 6.57, "2019": 5.79, "2020": 6.33}
FYG = {p["fy"]: p["fy_actual"]["sales_growth"] for p in facts0["prints"] if p.get("fy_actual")}
last_year = lambda p: FYG[p["fy"] if p["q"] == 4 else p["fy"] - 1]

V = {}
V["FY2021-FY2025 at GAAP ($7.19, $7.19, $5.58, $8.21, $9.40)"] = (with_eps(GAAP5), True, 10)
V["GAAP in every year"] = (with_eps({**GAAPE, **GAAP5}), True, 10)
V["the company's own figure in every year, FY2012-FY2016 too"] = (with_eps(OPER), True, 10)
V["repositioning, restructuring and acquisition costs kept in, derived: $7.31, $7.14, $7.22, $8.67, $9.45 (and FY2017-FY2020)"] = (with_eps(KEPT), True, 10)
V["deferred pay brought forward kept in, derived: $7.14 for FY2021, $8.48 for FY2024"] = (with_eps(PAY), True, 10)
V["both kept in"] = (with_eps(BOTH), True, 10)
f = facts()
f["history_vintages"] = [v for v in f["history_vintages"] if v["published"] != "2022-03-09"]
for p in f["prints"]:
    if p["quarter"] == "Q4 2021":
        del p["restated"]
V["the fee lines not presented again on 2022-03-09"] = (f, True, 10)
COMB = [("2022-01-19", 2022, 3.7), ("2023-01-20", 2023, 4.6), ("2024-01-19", 2024, 2.9), ("2025-01-17", 2025, 3.7), ("2026-01-16", 2026, 4.3), ("2026-07-16", 2026, 12.9), ("2026-10-14", 2026, 13.9)]
V["the fee and net interest outlooks added up as revenue goals (+3.7%, +4.6%, +2.9%, +3.7%, +4.3%, then +12.9% and +13.9%)"] = (yearly(COMB), True, 10)
FEES = [("2022-01-19", 2022, 3.5), ("2023-01-20", 2023, 0.5), ("2024-01-19", 2024, 3.5), ("2025-01-17", 2025, 4.0), ("2026-01-16", 2026, 5.0), ("2026-07-16", 2026, 12.5), ("2026-10-14", 2026, 13.5)]
V["the fee outlooks alone as revenue goals (+3.5%, +0.5%, +3.5%, +4%, +5%, then +12.5% and +13.5%)"] = (yearly(FEES), True, 10)
V["the medium-term targets as goals for 2022 and 2023 (revenue +4.5%, EPS +12.5%)"] = (targets(), True, 10)
V["revenue growth without the notable items (Q3 2023 +0.9%, Q4 2023 -2.8%, Q3 2024 +9.2%)"] = (exnotable_growth({"Q3 2023": 0.9, "Q4 2023": -2.8, "Q3 2024": 9.2}), False, 10)
V["the anchor: the last four quarters' EPS excluding notable items instead of the last full year's"] = (trailing(), True, 10)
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
    base = classify_all(facts0, engine0, "main" + "_".join(sys.argv[2:]))
    print("main:", tally(base, 0), tally(base, 1), flush=True)
    with multiprocessing.Pool(4) as pool:
        a, b = (int(x) for x in sys.argv[2:4]) if len(sys.argv) > 3 else (0, len(V))
        for name, r in pool.imap(one, list(enumerate(V.items()))[a:b]):
            moves = {}
            for d in dates:
                if base[d][0] != r[d][0]:
                    k = f"{base[d][0]}->{r[d][0]}"
                    moves[k] = moves.get(k, 0) + 1
            n, t = sum(moves.values()), sum(base[d][1] != r[d][1] for d in dates)
            print(f"{name}: {n} classes {moves}, {t} tiers; {sum(base[d] != r[d] for d in dates)} dates move; {tally(r, 0)}", flush=True)
