#!/usr/bin/env python3
"""How far each GD 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/gd/sens_gd_2018.py SCRATCH [1,2,3]
"""
import contextlib
import copy
import io
import json
import os
import runpy
import shutil
import sys
import types
from collections import Counter
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
import build_gd as B  # noqa: E402
import retro_tool as T  # noqa: E402

OUT = sys.argv[1]
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
dates = B.weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def sub(text, pairs):
    for old, new in pairs:
        assert text.count(old) == 1, (text.count(old), old)
        text = text.replace(old, new)
    return text


def run(v):
    name, facts, eng, pairs = v
    out = os.path.join(OUT, "".join(c if c.isalnum() else "_" for c in name)[:60])
    shutil.rmtree(out, ignore_errors=True)
    mod = B
    if pairs:
        mod = types.ModuleType("build_gd_variant")
        mod.__file__ = B.__file__
        exec(compile(sub(open(B.__file__, encoding="utf-8").read(), pairs), B.__file__, "exec"), mod.__dict__)
    res = {}
    for d in dates:
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            mod.build(d, facts, raw, spx, eng, out)
            buf.seek(0), buf.truncate()
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    shutil.rmtree(out)
    return name, res


def facts_with(fn):
    f = copy.deepcopy(facts0)
    fn(f)
    return f


def set_year(f, eps, frm="2018-01-01"):
    """another figure for a year's EPS in every vintage and Q4 print published from a day on"""
    for h in f["history_vintages"]:
        for y, v in eps.items():
            if y in h["eps_normalized"] and h["published"] >= frm:
                h["eps_detail"][y].update(printed=v, divided_by=1)
                h["eps_normalized"][y] = h["eps_detail"][y]["figure"] = v
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and str(a["fy"]) in eps and p["published"] >= frm:
            a["eps_normalized"] = eps[str(a["fy"])]


def tax_reported(f, year=True, quarters=True):
    """2017 with the charge from tax reform: $9.56 ($9.77 in the FY2020 10-K); the quarter at $2.10"""
    if year:
        set_year(f, {"2017": 9.56})
        set_year(f, {"2017": 9.77}, "2021-02-09")
    if quarters:
        for q, k in (("Q4 2017", "eps_q"), ("Q4 2018", "eps_q_prior")):
            p = next(p for p in f["prints"] if p["quarter"] == q)
            p[k] = 2.10
            p["eps_pct"] = round((p["eps_q"] / p["eps_q_prior"] - 1) * 100, 1)


def csra_eps(f, year=False):
    """the second quarter of 2018 without the $0.20 of charges the release names; the year with the same $0.20"""
    p = next(p for p in f["prints"] if p["quarter"] == "Q2 2018")
    p["eps_q"] = 2.82
    p["eps_pct"] = round((2.82 / p["eps_q_prior"] - 1) * 100, 1)
    if year:
        set_year(f, {"2018": 11.42})


# net sales as if CSRA had been owned from 2017-01-01, by the pro forma notes: Q2 and Q3 2018 10-Qs, the FY2018 10-K less the nine months, the Q1 2019 print against the first half of 2018 less its second quarter
PF = {"Q2 2018": (9186, 8853), "Q3 2018": (9094, 8799), "Q4 2018": (37534 - 27156, 35828 - 26296), "Q1 2019": (9261, 18023 - 9186)}
PFG = {q: round((a / b - 1) * 100, 1) for q, (a, b) in PF.items()}


def csra_sales(f):
    for p in f["prints"]:
        if p["quarter"] in PF:
            p["sales_pct"], p["raw"]["rev_prior_m"] = PFG[p["quarter"]], round(p["raw"]["rev_m"] / (1 + PFG[p["quarter"]] / 100), 6)
            r = p["raw"]                  # the margin keeps the year-ago quarter as reported
            r["margin_rev_prior_m"] = MARGIN0[p["quarter"]]
            r["op_prior_reported_m"], p["eps_prior_reported"] = r["op_prior_m"], p["eps_q_prior"]
            p.setdefault("note", "sensitivity")


MARGIN0 = {p["quarter"]: p["raw"]["rev_prior_m"] for p in facts0["prints"]}
# the sales the 10-Ks and 10-Qs expect by segment, in $bn or as a rate (words between: a range at its middle), against the last full year
SUM = {"Q3 2017 10-Q": 2.0, "FY2017 10-K, without CSRA": 4.0, "FY2017 10-K, and the Q1 2018 10-Q on CSRA": 4.0 + 3.6 / 30.973 * 100}
LEVEL = {"Q2 2018 10-Q": (8.6 + 6.325 + 8.35 + 4.85 + 8.5, 30.973), "Q3 2018 10-Q": (8.5 + 6.2 + 8.2 + 4.85 + 8.5, 30.973), "FY2018 10-K": (9.7 + 6.55 + 8.3 + 4.85 + 9.0, 36.193), "Q2 2019 10-Q": (9.95 + 6.8 + 8.5 + 5.0 + 9.0, 36.193),
         "FY2019 10-K": (10 + 7.3 + 8.45 + 5.05 + 9.8, 39.35), "Q1 2020 10-Q for Aerospace, the others unchanged from the FY2019 10-K": (8.5 + 7.3 + 8.45 + 5.05 + 9.8, 39.35), "Q2 2020 10-Q": (8.4 + 7.3 + 8.1 + 4.9 + 9.6, 39.35),
         "FY2020 10-K": (8 + 10.3 + 7.3 + 13.2, 37.925), "Q2 2021 10-Q": (8.2 + 10.6 + 7.4 + 13.0, 37.925)}
SUM.update({k: round((a / b - 1) * 100, 1) for k, (a, b) in LEVEL.items()})
FWD = "        fwd = [latest[\"sales_pct\"]] * 2\n"
SUMMED = [(FWD, FWD + "        if ggs:\n            fwd = [" + repr(SUM) + "[ggs[-1][\"doc\"]]] * 2\n")]
YEAR = [(FWD, "        fwd = [h[\"prev_fy_sales_growth\"]] * 2\n")]
PFBASE = [(FWD, "        fwd = [" + repr(PFG) + ".get(latest[\"quarter\"], latest[\"sales_pct\"])] * 2\n")]
# 2012 left out as a loss: its EPS leaves the history, its days leave the P/E window (the XOM FY2020 and NKE FY2018 rule)
LEAVE = lambda y: [("    reported = lambda h: {int(k) for k in h[\"eps_normalized\"]}\n", "    reported = lambda h: {int(k) for k in h[\"revenue_usd_b\"]}\n"),
                 ("    eps_hist = {int(k): v for k, v in h[\"eps_normalized\"].items()}\n", "    eps_hist = {int(k): v for k, v in h[\"eps_normalized\"].items() if k != \"" + y + "\"}\n"),
                 ("    assert all(fy(d) in eps for d in window), (as_of, \"P/E window needs EPS for every fiscal year\")\n", "    window = [d for d in window if fy(d) in eps]\n")]
# the last four reported quarters' EPS as current-year EPS (company figures where the prints hold them)
TTM = [("        eps_now = eps_hist[last_fy]\n", "        eps_now = round(sum(p[\"eps_q\"] for p in public[-4:]), 2)\n")]
sig = lambda v: [(f'float(LATEST["{k}"])', v) for k in ("backlog_pct", "sales_pct", "op_pct", "eps_pct", "op_margin_bp")]
yrs = lambda n: [("d > minus_years(as_of, 10) and", f"d > minus_years(as_of, {n}) and")]
V = [
    ("main", facts0, engine0, []),
    ("BASE without the purchase of CSRA (pro forma growth of net sales, four prints; the signal as reported)", facts0, engine0, PFBASE),
    ("the same for BASE and for the net sales signal", facts_with(csra_sales), engine0, []),
    ("2017 and its fourth quarter as reported, with the charge from tax reform", facts_with(tax_reported), engine0, []),
    ("only the two fourth quarters' EPS as reported", facts_with(lambda f: tax_reported(f, year=False)), engine0, []),
    ("Q2 2018 EPS at $2.82, without CSRA's one-time charges", facts_with(csra_eps), engine0, []),
    ("the same, and 2018 at $11.42 (derived)", facts_with(lambda f: csra_eps(f, True)), engine0, []),
    ("2012 left out of the history as a loss", facts0, engine0, LEAVE("2012")),
    ("2015 and 2016 on the old revenue standard ($9.08, $9.87)", facts_with(lambda f: set_year(f, {"2015": 9.08, "2016": 9.87})), engine0, []),
    ("the last four quarters' EPS as current-year EPS", facts0, engine0, TTM),
    ("the sales expected by segment summed for BASE", facts0, engine0, SUMMED),
    ("the last full year's sales growth for BASE instead of the latest quarter's", facts0, engine0, YEAR),
    ("a five-year P/E window", facts0, engine0, yrs(5)),
    ("a three-year P/E window", facts0, engine0, yrs(3)),
    ("no net buyback in BASE", facts0, sub(engine0, [("BUYBACK           = _cagr(SHARES_HIST[max(SHARES_HIST)], SHARES_HIST[min(SHARES_HIST)], max(SHARES_HIST) - min(SHARES_HIST))", "BUYBACK           = 0.0")]), []),
    ("every data signal at BEAR", facts0, sub(engine0, sig("-9999.0")), []),
    ("every data signal at XBULL", facts0, sub(engine0, sig("9999.0")), []),
]
if __name__ == "__main__":
    pick = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else range(1, len(V))      # variants to run, for a run in parts
    V = [V[0]] + [V[i] for i in pick]
    with Pool(min(4, os.cpu_count() or 1)) as pool:
        R = dict(pool.map(run, V, chunksize=1))
    base = R["main"]
    print("main:", dict(Counter(x[0] for x in base.values())), dict(Counter(x[1] for x in base.values())))
    for name, *_ in V[1:]:
        r = R[name]
        ch = [d for d in dates if r[d][0] != base[d][0]]
        print(f"{name}: {len(ch)} classes {dict(Counter(f'{base[d][0]}->{r[d][0]}' for d in ch))} {ch[0] + '..' + ch[-1] if ch else ''} {dict(Counter(d[:4] for d in ch))}; "
              f"{sum(r[d][1] != base[d][1] for d in dates)} tiers")
