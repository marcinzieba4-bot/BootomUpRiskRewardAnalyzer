#!/usr/bin/env python3
"""MCD controls (retro/README.md, "MCD"): alter one value of each dated fact and check that no model dated before its publication changes, and whether the
first weekly date on or after it does. Two more: a print and a vintage planted on 2008-06-03 reach 2008-06-06 and not 2008-05-30, and a print whose
source is dated after AS_OF is refused. In memory; nothing in the repository changes.

    python3 retro/generators/mcd/controls_mcd.py [--from 2008-01-01] [--to 2009-12-31] [--facts-from 2007-01-01]
    python3 retro/generators/mcd/controls_mcd.py --from 2010-01-01 --to 2013-12-31 --facts-from 2010-01-01
    python3 retro/generators/mcd/controls_mcd.py --from 2014-01-06 --to 2017-12-31 --facts-from 2014-01-01
    python3 retro/generators/mcd/controls_mcd.py --from 2018-01-01 --to 2021-12-31 --facts-from 2018-01-01
    python3 retro/generators/mcd/controls_mcd.py --from 2022-01-01 --to 2026-12-18 --facts-from 2022-01-01
"""
import argparse
import contextlib
import copy
import functools
import io
import json
import os
import shutil
import sys
import tempfile
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
import build_mcd as B  # noqa: E402

B.retro_tool.chart = functools.lru_cache(None)(B.retro_tool.chart)
ap = argparse.ArgumentParser()
ap.add_argument("--from", dest="frm", default="2008-01-01")
ap.add_argument("--to", default="2009-12-31")
ap.add_argument("--facts-from", default="2007-01-01", help="alter only facts published from this date on")
a = ap.parse_args()
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series("MCD"), B.load_series("^GSPC")
dates = B.weekly_dates(a.frm, a.to, sorted(raw), facts0["prints"])


def build_all(facts, ds=dates):
    out = tempfile.mkdtemp()
    res = {}
    for d in ds:
        with contextlib.redirect_stdout(io.StringIO()):
            B.build(d, facts, raw, spx, engine, out)
        res[d] = open(os.path.join(out, d, "model.py"), encoding="utf-8").read()
    shutil.rmtree(out)
    return res


def expenses(p):                     # a print's restaurant expenses and the margin derived from them (check_print re-derives it)
    r = p["raw"]
    r["expenses_m"][0] = round(r["expenses_m"][0] + 50, 1)
    m = [1 - r["expenses_m"][i] / r["sales_m"][i] for i in (0, 1)]
    p.update(restaurant_margin=round(m[0] * 100, 2), restaurant_margin_bp=round((m[0] - m[1]) * 1e4, 1))


def latest_eps(v, by=0.1):
    y = max(v["eps_normalized"])
    v["eps_normalized"][y] = round(v["eps_normalized"][y] + by, 2)


KINDS = {"comps": ("prints", lambda x: f"{x['quarter']} comparable sales", lambda x: x.update(comps_pct=x["comps_pct"] + 1)),
         "margin": ("prints", lambda x: f"{x['quarter']} restaurant expenses", expenses),
         "fy": ("prints", lambda x: f"{x['quarter']} full-year EPS", lambda x: x["fy_actual"].update(eps_normalized=x["fy_actual"]["eps_normalized"] + 0.1)),
         "restates": ("prints", lambda x: f"{x['quarter']} restated {min(x['fy_actual']['restates'])} EPS", lambda x: min(x["fy_actual"]["restates"].items())[1].update(eps_normalized=2.0)),
         "vintage": ("history_vintages", lambda x: f"{x['fy_label']} 10-K, latest EPS", latest_eps),
         "outlook": ("guides", lambda x: f"{x['doc']} outlook", lambda x: x.update(words="CTRL", **({"standing": "CTRL"} if "standing" in x else {}))),
         "level": ("guides", lambda x: f"{x['doc']} margin level", lambda x: x.update(op_margin_guide_pct=[30.0, 30.0])),
         "theme": ("theme_events", lambda x: f"{x['doc']} GLP1 words", lambda x: x.update(risk_quote="CTRL")),
         "words": ("quarter_words", lambda x: f"{x['doc']} words", lambda x: x.update(words="CTRL")),
         "dividend": ("dividends", lambda x: f"dividend of {x['published']}", lambda x: x.update(quarterly=9.0))}
CS = [(k, i) for k, (key, _, _) in KINDS.items() for i, x in enumerate(facts0[key]) if a.facts_from <= x["published"] <= a.to
      and (k != "level" or "op_margin_guide_pct" in x) and (k != "fy" or "fy_actual" in x) and (k != "restates" or "restates" in x.get("fy_actual", {}))]


def control(c):
    if c == "main":
        return "main", "", build_all(facts0)
    key, name, fn = KINDS[c[0]]
    f = copy.deepcopy(facts0)
    fn(f[key][c[1]])
    return name(facts0[key][c[1]]), facts0[key][c[1]]["published"], build_all(f)


def planted():
    """The positive controls: a planted fact is seen from its date on, and a source dated after AS_OF is refused."""
    f = copy.deepcopy(facts0)
    p = copy.deepcopy(next(x for x in f["prints"] if x["quarter"] == "Q1 FY08"))
    p.update(quarter="Q2 2099", published="2008-06-03", next_print="PLANTED")
    v = copy.deepcopy(next(x for x in f["history_vintages"] if x["fy_label"] == "FY07"))
    v.update(published="2008-06-03", why="PLANTED WHY")
    f["prints"] = sorted(f["prints"] + [p], key=lambda x: x["published"])
    f["history_vintages"] = sorted(f["history_vintages"] + [v], key=lambda x: x["published"])
    r = build_all(f, ["2008-05-30", "2008-06-06"])
    ok = ["PLANTED" not in r["2008-05-30"], '"PLANTED"' in r["2008-06-06"] or "'PLANTED'" in r["2008-06-06"], "PLANTED WHY" in r["2008-06-06"]]
    f = copy.deepcopy(facts0)
    f["sources"]["MC18"]["published"] = "2008-12-01"
    try:
        build_all(f, ["2008-05-30"])
        ok.append(False)
    except AssertionError:
        ok.append(True)
    return ok


if __name__ == "__main__":
    bad = inert = 0
    with Pool(min(4, os.cpu_count() or 1)) as pool:
        it = pool.imap(control, ["main"] + CS)
        base = next(it)[2]
        for name, published, res in it:
            ch = [d for d in dates if res[d] != base[d]]
            early = [d for d in ch if d < published]
            bad += bool(early)
            inert += not ch
            print(f"{name:<36} {published}  changed {len(ch):>3}  {ch[0] + ' .. ' + ch[-1] if ch else 'inert'}{'  EARLIER DATES CHANGED: ' + str(early[:3]) if early else ''}")
    ok = planted()
    print(f"{len(CS)} controls: {bad} change an earlier date, {inert} inert; planted print and vintage, and a later source: {'as expected' if all(ok) else 'FAILED ' + str(ok)}")
    sys.exit(bool(bad) or not all(ok))
