#!/usr/bin/env python3
"""How far each STT 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a scratch
folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/stt/sens_stt_2018.py <scratch-out> [first variant] [last variant]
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
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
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


def with_eps(new, revised=None):
    """The facts with some years' EPS replaced in every vintage and full year that holds them (from the Q1 2019 release on: `revised` where given)."""
    f = facts()
    for v in f["history_vintages"]:
        n = {**new, **(revised or {})} if v["published"] >= "2019-04-23" else new
        v["eps_normalized"].update({y: e for y, e in n.items() if y in v["eps_normalized"]})
    for p in f["prints"]:
        for x in [p] + p.get("restated", []):
            a = x.get("fy_actual")
            if a and str(a["fy"]) in new:
                a["eps_normalized"] = new[str(a["fy"])]
            for y, w in (a or {}).get("revised", {}).items():
                w["eps_normalized"] = {**new, **((revised or {}) if x["published"] >= "2019-04-23" else {})}.get(y, w["eps_normalized"])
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
    f["guides"] = [g for g in f["guides"] if g["published"] < "2017-10-01" or "rev_growth" not in g]
    for p in f["prints"]:
        if p["published"] >= "2017-10-01":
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


GAAP17 = {"2017": 5.24, "2018": 6.40, "2019": 5.38, "2020": 6.32}                # as first reported (FY2019: $5.75 until 2020-02-21, below)
GAAP_NOW = {"2017": 5.19, "2018": 6.39}                                          # after the change in accounting
OPER = {"2009": 3.32, "2010": 3.40, "2011": 3.73, "2012": 3.95, "2013": 4.54, "2014": 5.05, "2015": 4.89, "2016": 5.27}
KEPT = {"2017": 5.95, "2018": 6.57, "2019": 5.79, "2020": 6.33}                  # restructuring, repositioning and acquisition costs put back, by the releases' per-share figures
FYG = {p["fy"]: p["fy_actual"]["sales_growth"] for p in facts0["prints"] if p.get("fy_actual")}
last_year = lambda p: FYG[p["fy"] if p["q"] == 4 else p["fy"] - 1]


def gaap(more=None):
    f = with_eps({**GAAP17, **(more or {})}, GAAP_NOW)
    for p in f["prints"]:
        if p["quarter"] == "Q4 2019":
            p["fy_actual"]["eps_normalized"] = 5.75
    return f


def quarters(cut):
    """Some quarters' revenue without an amount: {quarter: $M}; growth and the expense gap follow."""
    f = facts()
    for p in f["prints"]:
        if p["quarter"] in cut:
            for x in [p] + p.get("restated", []):
                w = x["raw"]
                r_ = w["revenue_m"] - cut[p["quarter"]]
                x["sales_pct"] = round((r_ / w["revenue_m_prior"] - 1) * 100, 1)
                x["expense_gap_pp"] = round(x["expense_pct"] - x["sales_pct"], 1)
    return f


def targets():
    """The medium-term targets read as goals for each year: revenue +4.5%, EPS +12.5% on the last full year."""
    f = facts()
    for d_, y, b_ in (("2019-04-23", 2019, 7.22), ("2020-01-17", 2020, 6.17), ("2021-01-19", 2021, 6.70)):
        src = [p["source"] for p in f["prints"] if p["published"] == d_][0]
        g = [10.0, 15.0]
        e_ = [round(b_ * (1 + x / 100), 4) for x in g]
        f["guides"].append(dict(published=d_, source=src, fy=y, text="SENS", quotes=[], rev_growth=[4.0, 5.0], rev_mid=4.5, eps_growth=g, eps_base=b_, eps=e_, eps_mid=sum(e_) / 2))
    f["guides"].sort(key=lambda g: g["published"])
    return f


V = {}
V["FY2017-FY2020 at GAAP ($5.24 then $5.19, $6.40 then $6.39, $5.75 then $5.38, $6.32)"] = (gaap(), True, 10)
V["GAAP in every year"] = (gaap({"2008": 4.30, "2009": 3.46}), True, 10)
V["the company's own figure in every year, FY2010-FY2016 too"] = (with_eps(OPER), True, 10)
V["restructuring, repositioning and acquisition costs kept in, derived: $5.95, $6.57, $5.79, $6.33"] = (with_eps(KEPT), True, 10)
V["FY2017 kept at the operating basis's $6.41, not revised to $6.26"] = (with_eps({"2017": 6.41}), True, 10)
V["FY2009 at GAAP before the extraordinary loss ($3.46)"] = (with_eps({"2009": 3.46}), True, 10)
f = facts()
f["history_vintages"] = [v for v in f["history_vintages"] if not v.get("recast_note")]
V["the change in accounting only from the FY2019 10-K on"] = (f, True, 10)
f = facts()
for p in f["prints"]:
    if p["quarter"] == "Q4 2019":
        del p["restated"]
V["Q4 2019 not restated for the $140M legal accrual"] = (f, True, 10)
V["revenue without the software company bought in 2018 (Q4 2018 to Q3 2019: $121M, $95M, $86M, $81M)"] = (quarters({"Q4 2018": 121, "Q1 2019": 95, "Q2 2019": 86, "Q3 2019": 81}), False, 10)
V["revenue without the new revenue standard (2018: $65M, $70M, $70M, $67M; expenses unchanged)"] = (quarters({"Q1 2018": 65, "Q2 2018": 70, "Q3 2018": 70, "Q4 2018": 67}), False, 10)
V["the fee and net interest outlooks added up as revenue goals (2018 +8.4%, 2020 +0.2%, 2021 -2.1%)"] = (yearly([("2018-01-23", 2018, 8.4), ("2020-01-17", 2020, 0.2), ("2021-01-19", 2021, -2.1)]), True, 10)
V["the fee outlooks alone as revenue goals (+7.5%, +2%, +1%)"] = (yearly([("2018-01-23", 2018, 7.5), ("2020-01-17", 2020, 2.0), ("2021-01-19", 2021, 1.0)]), True, 10)
V["the medium-term targets as goals for each year from 2019-04-23 (revenue +4.5%, EPS +12.5%)"] = (targets(), True, 10)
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
