#!/usr/bin/env python3
"""Controls for the ADS series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date of
the range, and require that no model dated before the fact's publication changes; report whether the first weekly date on or after it
does (a fact that changes nothing is 'inert').

    python3 retro/generators/ads/controls_ads.py [--from 2006-01-01] [--to 2009-12-31] [--start 2008-01-01] [--end 2009-12-31]
    python3 retro/generators/ads/controls_ads.py --from 2010-01-01 --to 2013-12-31 --start 2008-01-01 --end 2013-12-31      # the facts of 2010-2013
    python3 retro/generators/ads/controls_ads.py --from 2014-01-01 --to 2017-12-31 --start 2013-11-08 --end 2017-12-31      # the facts of 2014-2017
    python3 retro/generators/ads/controls_ads.py --from 2018-01-01 --to 2021-12-31 --start 2017-11-10 --end 2021-12-31      # the facts of 2018-2021
    python3 retro/generators/ads/controls_ads.py --from 2022-01-01 --to 2026-12-31 --start 2021-11-11 --end 2026-12-18      # the facts of 2022-2026

Each print's gross profit is raised EUR 100M (its margin re-derived), its currency-neutral growth lowered 5 points and its order backlogs 9; a named
operating margin is raised one point; an earnings range is raised 0.50 and an operating margin outlook one point; a net income outlook is raised EUR 100M and a sales outlook two points; each vintage's last-year EPS is raised 0.01; each outlook's words and each dated note are replaced; each
dividend is set to 9.99. The last part also asserts that every weekly date behind a print that was not reached is refused.
PART=k/n runs every nth control (independent parts, so they can run side by side).
"""
import argparse
import contextlib
import copy
import io
import json
import os
import pickle
import shutil
import sys
import tempfile
import types

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
import build_ads as B  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--from", dest="frm", default="2006-01-01")
ap.add_argument("--to", default="2009-12-31")
ap.add_argument("--start", default="2008-01-01")
ap.add_argument("--end", default="2009-12-31")
a = ap.parse_args()
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
_chart = B.retro_tool.chart(B.SYMBOL)      # read once: nothing here changes a price
B.retro_tool.chart = lambda *a, **k: _chart
B.copy = types.SimpleNamespace(deepcopy=lambda x: pickle.loads(pickle.dumps(x, -1)))      # the same copy, faster (plain JSON data)
dates = B.weekly_dates(a.start, a.end, sorted(raw), facts0["prints"])
tmp = tempfile.mkdtemp()


def build_all(f):
    out = os.path.join(tmp, "m")
    with contextlib.redirect_stdout(io.StringIO()):
        for d in dates:
            B.build(d, f, raw, spx, engine, out)
    res = {d: open(os.path.join(out, d, "model.py"), encoding="utf-8").read() for d in dates}
    shutil.rmtree(out)
    return res


def gross(p):
    r = p["raw"]
    r["gross"] = [r["gross"][0] + 100.0, r["gross"][1]]
    m, m0 = (r["gross"][i] / r["sales"][i] * 100 for i in (0, 1))
    p.update(gross_margin=round(m, 2), gross_margin_bp=round((m - m0) * 100, 1))


def forward(p):
    p["cn_pct"] = round(p["cn_pct"] - 5, 1)


def backlog(p):
    p["backlog_pct"] = round(p["backlog_pct"] - 9, 1)


def margin(p):
    p["margin_guide"] = p["margin_guide"] + 1.0


def net_income(g):
    g["ni_m"] = [x + 100 for x in g["ni_m"]]
    g["eps"] = [round(x / g["ni_shares_m"], 2) for x in g["ni_m"]]


inside = lambda x: a.frm <= x["published"] <= a.to
cs = []
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        for what, fn in (("gross profit +100", gross), ("currency-neutral growth -5 points", forward), ("order backlogs -9 points", backlog)) + (
                (("named operating margin +1 point", margin),) if p["margin_guide"] is not None else ()):
            if fn is backlog and p["backlog_pct"] is None:
                continue
            cs.append((f"{p['quarter']} print of {p['published']}, {what}", p["published"], lambda f, i=i, fn=fn: fn(f["prints"][i])))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y = max(v["eps_normalized"])
        cs.append((f"{v['fy_label']} vintage, its {y} EPS +0.01", v["published"], lambda f, i=i, y=y: f["history_vintages"][i][
            "eps_normalized"].update({y: f["history_vintages"][i]["eps_normalized"][y] + 0.01})))
for i, g in enumerate(facts0["guides"]):
    if inside(g):
        cs.append((f"FY{g['fy']} outlook ({g['doc']}), words replaced", g["published"],
                   lambda f, i=i: f["guides"][i].update(words="CONTROL", doc="CONTROL")))
        if "ni_m" in g:      # the EPS follows the net income outlook over the stored share count
            cs.append((f"FY{g['fy']} outlook ({g['doc']}), net income +EUR 100M", g["published"], lambda f, i=i: net_income(f["guides"][i])))
        if g.get("withdrawn"):      # the outlook of before stands again
            cs.append((f"FY{g['fy']} outlook ({g['doc']}), not withdrawn", g["published"], lambda f, i=i: f["guides"][i].pop("withdrawn")))
        for k, x in (("eps", 0.5), ("op_margin", 1.0), ("sales_cn", 2.0)):
            if k in g and not (k == "eps" and "ni_m" in g):
                cs.append((f"FY{g['fy']} outlook ({g['doc']}), {k} +{x}", g["published"], lambda f, i=i, k=k, x=x: f["guides"][i].update({k: [v + x for v in f["guides"][i][k]]})))
for i, x in enumerate(facts0["notes"]):
    if inside(x):
        cs.append((f"{x['kind']} note of {x['published']}, text replaced", x["published"], lambda f, i=i: f["notes"][i].update(text="CONTROL")))
for i, d in enumerate(facts0["dividends"]):
    if inside(d):
        cs.append((f"dividend of {d['published']}, 9.99", d["published"], lambda f, i=i: f["dividends"][i].update(annual=9.99)))
for i, t in enumerate(facts0.get("theme_reads", [])):
    if inside(t):
        cs.append((f"{t['theme']} reading of {t['published']}, text replaced", t["published"], lambda f, i=i: f["theme_reads"][i].update(text="CONTROL")))
for i, t in enumerate(facts0.get("report_texts", [])):
    if inside(t):
        cs.append((f"words of the annual report of {t['published']}, text replaced", t["published"], lambda f, i=i: f["report_texts"][i].update(why="CONTROL")))
for i, n in enumerate(facts0["company_names"]):
    if inside(n):
        cs.append((f"company name of {n['published']}", n["published"], lambda f, i=i: f["company_names"][i].update(name="CONTROL")))
every = B._weekly_dates(a.start, a.end, sorted(raw), facts0["prints"] + facts0["unreached_prints"])
for d in [d for d in every if d not in dates]:
    try:
        B.build(d, facts0, raw, spx, engine, os.path.join(tmp, "refused"))
    except SystemExit as e:
        assert "data reachability" in str(e), e
    else:
        sys.exit(f"{d} was built, not refused")
print(f"{len(every) - len(dates)} weekly dates refused by the gate, as they must be")
PART = [int(x) for x in os.environ.get("PART", "0/1").split("/")]
cs = cs[PART[0]::PART[1]]
try:
    base = build_all(facts0)
    bad = live = 0
    for name, pub, fn in cs:
        f = copy.deepcopy(facts0)
        fn(f)
        r = build_all(f)
        ch = [d for d in dates if r[d] != base[d]]
        early = [d for d in ch if d < pub]
        first = min((d for d in dates if d >= pub), default=None)
        bad += bool(early)
        live += bool(ch)
        print(f"{name} (published {pub}): {len(ch)} dates change, first {ch[0] if ch else '-'}, last {ch[-1] if ch else '-'}; "
              f"before publication {len(early)}; first weekly date on/after it {first} {'changes' if first in ch else 'unchanged'}",
              flush=True)
finally:
    shutil.rmtree(tmp, ignore_errors=True)
print(f"ADS {len(dates)} dates, {len(cs)} controls: {live} change dates on or after their publication, {len(cs) - live} inert, "
      f"{bad} change an earlier date")
sys.exit(1 if bad else 0)
