#!/usr/bin/env python3
"""VRTX controls for 2022-2026 (retro/README.md, "VRTX 2022-2026"), in memory and a temporary folder: one value of each print, vintage, guide,
event and one-off test that gen_vrtx_2226.py added is altered; no model dated before its publication may change.

    python3 retro/generators/vrtx/controls_vrtx_2226.py [PART/PARTS]     # 1/4 .. 4/4 in parallel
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
DATES = [d for d in weekly_dates("2021-07-01", "2026-12-18", sorted(SPX), F0["prints"]) if not B.gate(d, F0, PX)]    # with half a year before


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
    elif key == "one_off_tests":        # the test undone into a distorted year: a benefit larger than the rest of the year
        x["lines"].append({"key": "CTRL", "label": "CTRL", "adjustment_m": -x["income_m"], "recurring": False})
        x["one_off_adjustment_m"] = round(sum(y["adjustment_m"] for y in x["lines"] if not y["recurring"]), 3)
        x["income_without_m"] = round(x["income_m"] + x["one_off_adjustment_m"], 3)
        x["distorted"] = True
        for p in f["prints"]:
            if p.get("fy_actual", {}).get("fy") == x["fy"]:
                p["fy_actual"].update(distorted=True, excluded_note="CTRL")
    elif key == "events" and x["kind"] == "credit_end":
        x["ends"] = []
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
    n, m = (int(x) for x in sys.argv[1].split("/")) if len(sys.argv) > 1 else (1, 1)
    new = lambda key: [i for i, x in enumerate(F0[key]) if x["published"] >= "2022-01-01"]
    C = [("prints", i, "its R&D") for i in new("prints")]
    C += [("history_vintages", i, w) for i in new("history_vintages") for w in ("EPS", "revenue", "no-dividend words")]
    C += [("guides", i, "its range") for i in new("guides")] + [("events", i, "its words, or its effect") for i in new("events")]
    C += [("one_off_tests", i, "distorted") for i in new("one_off_tests")]
    C = C[n - 1::m]
    bad = first = inert = 0
    with Pool(max(1, 4 // m)) as pool:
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
    sys.exit(1 if bad else 0)
