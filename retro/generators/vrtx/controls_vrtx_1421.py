#!/usr/bin/env python3
"""VRTX controls for 2014-2021 (retro/README.md, "VRTX 2014-2021"), in memory and a temporary folder (2008-2013: controls_vrtx.py).

Gate: on the refused dates of 2014-01-03 to 2018-01-26, each vintage's and Q4 release's latest year made a clean $9.99 lets through exactly
the dates from its publication to the next 10-K; 2011's and 2012's continuing-operations tests undone let through exactly the dates from
theirs; a changed interim changes only the refusals that name it. Models: one value of each print, vintage, guide, event and one-off test
is altered; no model dated before its publication may change.

    python3 retro/generators/vrtx/controls_vrtx_1421.py
"""
import contextlib
import copy
import io
import json
import os
import shutil
import sys
import tempfile
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import build_vrtx as B  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402

F0 = json.load(open(B.FACTS, encoding="utf-8"))
ENGINE = open(B.ENGINE, encoding="utf-8").read()
RAW, SPX, PX = load_series("VRTX"), load_series("^GSPC"), B.trading_days("VRTX")
REFUSED = B.weekly_dates("2014-01-01", "2018-01-26", SPX)
DATES = [d for d in weekly_dates("2018-01-01", "2021-12-31", sorted(SPX), F0["prints"]) if not B.gate(d, F0, PX)]


def gate_controls():
    base = {d: B.gate(d, F0, PX) for d in REFUSED}
    assert all(base.values())
    V, out = F0["history_vintages"], []

    def report(name, f, want, passes):
        ch = [d for d in REFUSED if B.gate(d, f, PX) != base[d]]
        ok = ch == want and all((not B.gate(d, f, PX)) == passes for d in ch)
        out.append(ok)
        print(f"{'ok ' if ok else 'BAD'} {name}: {len(ch)} refusals change, {len(want)} expected, {'passing' if passes else 'still refused'}")

    clean = lambda fy, day: {"published": day, "source": "CONTROL", "fy": fy, "income_m": 9.99, "eps_diluted": 9.99, "lines": [],
                             "one_off_adjustment_m": 0, "income_without_m": 9.99, "distorted": False, "figure_without_published": None}
    for i, v in enumerate(V):
        if not "2014" <= v["published"] <= REFUSED[-1]:
            continue
        f, y = copy.deepcopy(F0), max(v["periods"])
        f["history_vintages"][i]["periods"][y]["eps_diluted"] = 9.99
        f["one_off_tests"].append(clean(int(y), v["published"]))
        nxt = min(w["published"] for w in V if w["published"] > v["published"])
        report(f"{v['fy_label']} vintage ({v['published']}), {y} at $9.99", f, [d for d in REFUSED if v["published"] <= d < nxt], True)
    for i, a in enumerate(F0["q4_actuals"]):
        if not "2014" <= a["published"] <= REFUSED[-1]:
            continue
        f = copy.deepcopy(F0)
        f["q4_actuals"][i]["period"]["eps_diluted"] = 9.99
        f["one_off_tests"].append(clean(a["fy"], a["published"]))
        end = min(v["published"] for v in V if str(a["fy"]) in v["periods"])
        report(f"Q4 {a['fy']} release ({a['published']})", f, [d for d in REFUSED if a["published"] <= d < end], True)
    for i, t in enumerate(F0["one_off_tests"]):
        if not "2014" <= t["published"] <= REFUSED[-1]:
            continue
        f = copy.deepcopy(F0)
        u = f["one_off_tests"][i]
        for x in u["lines"]:
            x["adjustment_m"] = 0
        u.update(one_off_adjustment_m=0, income_without_m=u["income_m"], distorted=False)
        report(f"{t['fy']}'s test ({t['published']}), every line at zero", f, [d for d in REFUSED if d >= t["published"]], True)
    for i, it in enumerate(F0["interims"]):
        if it["published"] < "2014":
            continue
        f = copy.deepcopy(F0)
        f["interims"][i]["ytd_eps_diluted"] = 99.99
        report(f"interim, {it['months']} months of {it['fy']} ({it['published']})", f,
               [d for d in REFUSED if any(f"({it['source']}, {it['published']})" in w and "latest interim" in w for w in base[d])], False)
    return out


def build_all(facts):
    out = tempfile.mkdtemp()
    res = {}
    with contextlib.redirect_stdout(io.StringIO()):
        for d in DATES:
            B.build(d, facts, RAW, SPX, ENGINE, out)
            res[d] = open(os.path.join(out, d, "model.py"), encoding="utf-8").read()
    shutil.rmtree(out)
    return res


def alter(f, key, i, what):
    x = f[key][i]
    if key == "prints":
        r = x["raw"]
        r["rd_m"] += 10.0
        x["rd_pct"] = round(round((r["rd_m"] / r["rd_prior_m"] - 1) * 100, 2), 1)
        x["opex_gap_pp"] = round(round(((r["rd_m"] + r["sga_m"]) / (r["rd_prior_m"] + r["sga_prior_m"]) - 1) * 100
                                       - (r["rev_m"] / r["rev_prior_m"] - 1) * 100, 2), 1)
        if x.get("fy_actual"):
            x["fy_actual"]["diluted_shares_m"] += 1.0
    elif key == "history_vintages":
        if what == "EPS":
            x["eps_normalized"][max(x["eps_normalized"])] += 0.01
        elif what == "revenue":
            x["revenue_usd_b"][max(x["revenue_usd_b"])] += 0.05
        else:
            x["no_dividend_quote"] += " CTRL"
    elif key == "guides" and x["field"]:
        x["usd_b"] = [round(v + 0.1, 3) for v in x["usd_b"]]
    else:
        x["quote"] += " CTRL"


def one(c):
    key, i, what = c
    f = copy.deepcopy(F0)
    alter(f, key, i, what)
    r = build_all(f)
    return c, [d for d in DATES if r[d] != BASE[d]]


BASE = build_all(F0)
if __name__ == "__main__":
    g = gate_controls()
    print(f"gate: {sum(g)} of {len(g)} controls behave")
    C = [("prints", i, "its R&D") for i in range(len(F0["prints"]))]
    C += [("history_vintages", i, w) for i, v in enumerate(F0["history_vintages"]) if "eps_normalized" in v for w in ("EPS", "revenue", "no-dividend words")]
    C += [("guides", i, "its range" if x["field"] else "its words") for i, x in enumerate(F0["guides"])] + [("events", i, "its words") for i in range(len(F0["events"]))]
    C = [c for c in C if F0[c[0]][c[1]]["published"] <= "2021-12-31"        # the later facts have controls_vrtx_2226.py
         and F0[c[0]][c[1]]["published"] >= "2014-01-01"]                     # the earlier ones controls_vrtx_models.py
    bad = first = inert = 0
    with Pool(4) as pool:
        for (key, i, what), ch in pool.imap(one, C):
            x = F0[key][i]
            early = [d for d in ch if d < x["published"]]
            nxt = min((d for d in DATES if d >= x["published"]))
            bad += bool(early)
            first += nxt in ch
            inert += not ch
            print(f"{'FAIL' if early else 'ok  '} {key} {x.get('quarter') or x.get('fy_label') or x['source']} ({x['published']}), {what}: {len(ch)} models change"
                  + (f" from {ch[0]}" if ch else ""))
    print(f"models: {len(C) - bad} of {len(C)} controls change no earlier model; {first} change the first date on or after publication, {inert} change none")
    sys.exit(1 if bad or not all(g) else 0)
