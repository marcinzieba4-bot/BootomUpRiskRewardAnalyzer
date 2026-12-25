#!/usr/bin/env python3
"""Controls for MET: alter one value of each dated fact, rebuild every weekly date in memory, and require that no model dated before the
fact's publication changes (retro/tools/controls.py covers quarterly dividends only; MetLife declares one a year and has capital notes).

    python3 retro/generators/met/controls_met.py 2008-01-01 2008-12-31 2009-01-05 2009-12-31     # the ranges the series was built in
    python3 retro/generators/met/controls_met.py --since 2013-10-01 --part 1/2 2014-01-06 2017-12-31     # facts from a day on, in parts to run in turn or side by side
"""
import contextlib
import copy
import io
import json
import multiprocessing
import os
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import build_met as B  # noqa: E402

argv = sys.argv[1:]
opt = lambda k, x: (argv.pop(argv.index(k) + 1), argv.remove(k))[0] if k in argv else x
SINCE, (PART, PARTS) = opt("--since", ""), map(int, opt("--part", "1/1").split("/"))
RANGES = list(zip(argv[::2], argv[1::2]))
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
dates = [d for r in RANGES for d in B.weekly_dates(*r, sorted(raw), facts0["prints"])]


def build_all(facts):
    out = tempfile.mkdtemp()
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            for d in dates:
                B.build(d, facts, raw, spx, engine, out)
        return {d: open(os.path.join(out, d, "model.py"), encoding="utf-8").read() for d in dates}
    finally:
        shutil.rmtree(out)


def alter(kind, i):
    f = copy.deepcopy(facts0)
    if kind == "restated":                             # (2018-2021) the i-th restatement of a quarter by a later filing
        rs = [r for p in f["prints"] for r in p.get("restated", [])][i]
        rs["eps_q"] += 0.01
        return f
    x = f[kind][i]
    if kind == "prints":
        x["eps_q"] += 0.01
        if "fy_actual" in x:
            x["fy_actual"]["revenue_usd_b"] += 0.5
    elif kind == "history_vintages":
        y = max(x["eps_normalized"])
        x["eps_normalized"][y] += 0.01
    elif kind == "dividends":
        x["annual"] = 3.96
    elif kind == "guides" and x["eps_lo"] is not None:
        x["eps_lo"] += 0.02
    elif kind == "distributions":
        x["name"] += " CTRL"
    else:
        x["text"] += " CTRL"
    return f


jobs = [(k, i) for k in ("prints", "history_vintages", "guides", "dividends", "capital", "distributions") for i in range(len(facts0[k])) if facts0[k][i]["published"] >= SINCE]
RESTATED = [r for p in facts0["prints"] for r in p.get("restated", [])]
jobs = (jobs + [("restated", i) for i, r in enumerate(RESTATED) if r["published"] >= SINCE])[PART - 1::PARTS]


def job(j):
    return build_all(alter(*j) if j else facts0)


if __name__ == "__main__":
    bad = live = 0
    with multiprocessing.get_context("fork").Pool(4) as pool:
        base, *rest = pool.map(job, [None] + jobs, chunksize=1)
    for (k, i), r in zip(jobs, rest):
        pub = (RESTATED if k == "restated" else facts0[k])[i]["published"]
        ch = [d for d in dates if r[d] != base[d]]
        early = [d for d in ch if d < pub]
        first = min((d for d in dates if d >= pub), default=None)
        bad, live = bad + bool(early), live + bool(ch)
        print(f"{k}[{i}] published {pub}: {len(ch)} dates change ({ch[0] if ch else '-'} to {ch[-1] if ch else '-'}), {len(early)} before publication; "
              f"first weekly date on or after it {first} {'changes' if first in ch else 'unchanged'}")
    print(f"MET {len(dates)} dates, {len(jobs)} controls: {live} change dates on or after their publication, {len(jobs) - live} inert, {bad} change an earlier date")
    sys.exit(1 if bad else 0)
