#!/usr/bin/env python3
"""Controls for the MO models (retro/README.md, "MO"): alter one value of each dated fact, rebuild every built date into a scratch folder,
and require that no model dated before the fact's publication changes and that the first weekly date on or after it does.

    python3 retro/generators/mo/controls_mo.py [--from 2008-01-01] [--to 2026-12-18] [--since 2010-01-01] [--part K/N]

One control per fact: each print's cigarette volume, each print's net revenues (raw and derived), each Q4 print's full-year EPS and the
year it states on another basis, each annual record's last year of EPS and of revenues, each guide, each dividend, each spin-off's words,
each deal's words, each repurchase program's and theme reading's words, each revision of a quarter's EPS, each one-off in net revenues and
each one-off test from FY2013. "inert": no built date reads the fact, because a later fact replaces it before any (or it is on a basis no date trades
on); each is explained in the README. Nothing on disk changes: the fact sheet is altered in memory.
"""
import argparse
import contextlib
import copy
import io
import json
import multiprocessing as mp
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..")))
import build_mo as B  # noqa: E402
from build_acn import load_series  # noqa: E402


def models(facts):
    out = {}
    with tempfile.TemporaryDirectory() as d:
        for x in DATES:
            with contextlib.redirect_stdout(io.StringIO()):
                B.build(x, facts, RAW, SPX, ENGINE, d)
            out[x] = open(os.path.join(d, x, "model.py"), encoding="utf-8").read()
    return out


def controls(facts):
    c = []
    for i, p in enumerate(facts["prints"]):
        def vol(f, i=i):
            x = f["prints"][i]
            x["raw"]["vol_stated_pct"] = round(x["raw"]["vol_stated_pct"] + 3, 1)
            x.update(B.derived(x["raw"]))

        def rev(f, i=i):
            x = f["prints"][i]
            x["raw"]["nr_m"] += 500
            x.update(B.derived(x["raw"]))
        c += [(f"{p['quarter']} cigarette volume", p["published"], vol), (f"{p['quarter']} net revenues", p["published"], rev)]
        if "fy_actual" in p:
            c.append((f"{p['quarter']} full-year EPS", p["published"], lambda f, i=i: f["prints"][i]["fy_actual"].update(eps_normalized=f["prints"][i]["fy_actual"]["eps_normalized"] + 0.1)))
            if "other_basis" in p["fy_actual"]:
                c.append((f"{p['quarter']} full year without PMI", "2008-03-31", lambda f, i=i: f["prints"][i]["fy_actual"]["other_basis"]["eps_normalized"].update({"2007": 1.58})))
    for k, v in enumerate(facts["history_vintages"]):
        for key, add in (("eps_normalized", 0.1), ("revenue_usd_b", 0.5)):
            y = min(v[key], key=int) if v["basis"] == "with_kraft" else max(v[key], key=int)
            c.append((f"{v['source']} FY{y} {'EPS' if add < 0.5 else 'revenue'}", v["published"],
                      lambda f, k=k, key=key, y=y, add=add: f["history_vintages"][k][key].update({y: f["history_vintages"][k][key][y] + add})))
    for k, g in enumerate(facts["guides"]):
        eff = max(g["published"], "2008-03-31") if g["basis"] == "altria" else g["published"]
        if g.get("withdrawn"):                 # the withdrawal undone: the range before it stands again
            c.append((f"{g['doc']} FY{g['fy']} withdrawal", eff, lambda f, k=k: f["guides"].pop(k)))
            continue
        c.append((f"{g['doc']} FY{g['fy']} guide", eff, lambda f, k=k: f["guides"][k].update(eps_guide=[x + 0.1 for x in f["guides"][k]["eps_guide"]])))
    for k, d in enumerate(facts["dividends"]):
        eff = max(d["published"], "2008-03-31") if d["basis"] == "altria" else d["published"]
        c.append((f"dividend ${d['quarterly']} ({d['source']})", eff, lambda f, k=k: f["dividends"][k].update(quarterly=f["dividends"][k]["quarterly"] + 0.05)))
    for key, w in (("distributions", "name"), ("deals", "kind")):
        for k, d in enumerate(facts[key]):
            c.append((f"{key[:-1]} {d[w]}", d["published"], lambda f, key=key, k=k: f[key][k].update(quote="CONTROL")))
    for key, w in (("buyback_programs", "words"), ("theme_reads", "theme")):
        for k, d in enumerate(facts.get(key, [])):
            c.append((f"{key[:-1]} {d[w]} ({d['source']})", max(d["published"], B.retro_tool.load_taxonomy()["themes"][d["theme"]]["live_from"]) if key == "theme_reads" else d["published"],
                      lambda f, key=key, k=k: f[key][k].update({"words": "CONTROL"})))
    for k, t in enumerate(facts["one_off_tests"]):        # a distorted year kept, a year that passes left out (benefit: as the builder reads it)
        if t["published"] >= "2014":
            c.append((f"one-off test FY{t['fy']}", t["published"], lambda f, k=k: f["one_off_tests"][k].update(distorted=not f["one_off_tests"][k]["distorted"], benefit=True)))
    for i, p in enumerate(facts["prints"]):
        if "revised" in p:
            c.append((f"{p['quarter']} EPS revision", p["revised"]["published"], lambda f, i=i: f["prints"][i]["revised"].update(eps_q=9.99)))
        if p["raw"].get("one_off_m") or p["raw"].get("one_off_prior_m"):
            def one_off(f, i=i):
                x = f["prints"][i]
                x["raw"]["one_off_m"] = x["raw"].get("one_off_m", 0) - 200
                x.update(B.derived(x["raw"]))
            c.append((f"{p['quarter']} one-off in net revenues", p["published"], one_off))
    return [x for x in c if x[1] >= a.since]


def one(j):
    name, pub, fn = CTL[j]
    f = copy.deepcopy(FACTS)
    fn(f)
    m = models(f)
    ch = [d for d in DATES if m[d] != BASE[d]]
    return name, pub, ch


ap = argparse.ArgumentParser()
ap.add_argument("--from", dest="start", default="2008-01-01")
ap.add_argument("--to", dest="end", default=B.LAST_BUILT)
ap.add_argument("--since", default="", help="only the controls of facts public from this day on (every date before them is still rebuilt)")
ap.add_argument("--part", default="0/1", help="K/N: every Nth control from the Kth, so that parts can run at the same time")
a = ap.parse_args()
FACTS = json.load(open(B.FACTS, encoding="utf-8"))
ENGINE = open(B.ENGINE, encoding="utf-8").read()
RAW, SPX = load_series("MO"), load_series("^GSPC")
DATES = sorted(d for d in os.listdir(B.OUT) if d[:2] == "20" and a.start <= d <= a.end)      # every built date
BASE = models(FACTS)
CTL = controls(FACTS)[int(a.part.split("/")[0])::int(a.part.split("/")[1])]
if __name__ == "__main__":
    bad = inert_n = 0
    with mp.get_context("fork").Pool(4) as pool:
        for name, pub, ch in pool.imap(one, range(len(CTL))):
            early = [d for d in ch if d < pub]
            first = next((d for d in DATES if d >= pub), None)
            inert = first is not None and first not in ch
            bad += bool(early)
            inert_n += inert
            print(f"{'FAIL ' if early else 'inert' if inert else 'ok   '}  {name:<34} public {pub}: {len(ch)} dates change ({ch[0] if ch else '-'} .. {ch[-1] if ch else '-'}), {len(early)} before it")
    print(f"{len(CTL)} controls on {len(DATES)} dates; {bad} failed, {inert_n} inert")
    sys.exit(1 if bad else 0)
