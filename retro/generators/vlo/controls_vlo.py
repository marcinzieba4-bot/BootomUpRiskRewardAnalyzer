#!/usr/bin/env python3
"""Controls for the VLO series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date
of the range, and require that no model dated before the fact's publication changes; report whether the first weekly date on or
after it changes (a fact that changes nothing there is 'inert').

    python3 retro/generators/vlo/controls_vlo.py [--from 2007-01-01] [--to 2009-12-31] [--start 2008-01-01] [--end 2009-12-31] [--part 1/4]
    python3 retro/generators/vlo/controls_vlo.py --from 2010-01-01 --to 2013-12-31 --start 2009-10-01 --end 2013-12-31 --quick     # 2010-2013
    python3 retro/generators/vlo/controls_vlo.py --from 2014-01-01 --to 2017-12-31 --start 2013-10-01 --end 2017-12-31 --quick     # 2014-2017
    python3 retro/generators/vlo/controls_vlo.py --from 2018-01-01 --to 2021-12-31 --start 2017-10-01 --end 2021-12-31 --quick     # 2018-2021
    python3 retro/generators/vlo/controls_vlo.py --from 2022-01-01 --to 2026-12-18 --start 2021-10-01 --end 2026-12-18 --quick     # 2022-2026

Each print's revenue is raised by $1,000M (with the figures derived from it) and its throughput by 10 thousand barrels a day; each Q4
print's full-year EPS by $0.10 and an earlier year it restates by $0.10; the figure a 10-Q changed by $100M; each vintage's latest and
earliest EPS by $0.01; the words of each interim update and company matter are replaced; each dividend is set to $0.99 a quarter.
From 2010: the words on the excluded year and the business line after the distribution of the retail business are replaced too.
From 2014: a vintage's words on climate rules, which count from its publication or ENERGY_TRANSITION's live date, whichever is later, and its business line.
From 2018: a vintage's words on investors, on cloud, on electric vehicles and on its outlets (these two from EV's live date).
From 2022: a vintage's words on lenders to fossil fuel companies.
--part K/N runs every Nth control only; --quick rebuilds each control up to the first weekly date on or after its publication only: every
earlier date is still checked, only the count of later dates that change is left out."""
import argparse
import contextlib
import copy
import io
import json
import multiprocessing
import os
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import build_vlo as B  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--from", dest="frm", default="2007-01-01")
ap.add_argument("--to", default="2009-12-31")
ap.add_argument("--start", default="2008-01-01")
ap.add_argument("--end", default="2009-12-31")
ap.add_argument("--part", default="1/1")
ap.add_argument("--quick", action="store_true")
a = ap.parse_args()
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series("VLO"), B.load_series("^GSPC")
dates = B.weekly_dates(a.start, a.end, sorted(raw), facts0["prints"])


def build_all(f, last=None):
    out = tempfile.mkdtemp()
    ds = [d for d in dates if last is None or d <= last]
    with contextlib.redirect_stdout(io.StringIO()):
        for d in ds:
            B.build(d, f, raw, spx, engine, out)
    res = {d: open(os.path.join(out, d, "model.py"), encoding="utf-8").read() for d in ds}
    shutil.rmtree(out)
    return res


def raise_print(p):
    r = p["raw"]
    r["rev_m"] += 1000
    r["thr_kbd"] += 10
    m, m0 = r["pretax_m"] / r["rev_m"] * 100, r["pretax_prior_m"] / r["rev_prior_m"] * 100
    if p.get("restated"):                 # the 10-Q's margin follows the raised revenue
        rs = p["restated"]
        x = rs["raw"]["pretax_m"] / r["rev_m"] * 100
        rs.update(pretax_margin=round(x, 2), pretax_margin_bp=round((x - m0) * 100, 1))
    p.update(sales_b=r["rev_m"] / 1000, sales_pct=round((r["rev_m"] / r["rev_prior_m"] - 1) * 100, 1), pretax_margin=round(m, 2),
             pretax_margin_bp=round((m - m0) * 100, 1), throughput_pct=round((r["thr_kbd"] / r["thr_prior_kbd"] - 1) * 100, 1))


inside = lambda x: a.frm <= x["published"] <= a.to
cs = []
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        cs.append((f"{p['quarter']} print, revenue +$1,000M and throughput +10", p["published"], lambda f, i=i: raise_print(f["prints"][i])))
        if p.get("fy_actual"):
            if p["fy_actual"]["eps_normalized"] is None:
                cs.append((f"{p['quarter']} print, the words on its excluded year", p["published"], lambda f, i=i: f["prints"][i]["fy_actual"].update(excluded_note="CONTROL")))
            else:
                cs.append((f"{p['quarter']} print, full-year EPS +$0.10", p["published"], lambda f, i=i: f["prints"][i]["fy_actual"].update(
                    eps_normalized=round(f["prints"][i]["fy_actual"]["eps_normalized"] + 0.10, 2))))
            for y in p["fy_actual"].get("restates", {}):
                cs.append((f"{p['quarter']} print, restated {y} EPS +$0.10", p["published"], lambda f, i=i, y=y: f["prints"][i]["fy_actual"]["restates"].update(
                    {y: round(f["prints"][i]["fy_actual"]["restates"][y] + 0.10, 2)})))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        for y in (max(v["eps_normalized"]), min(v["eps_normalized"])):
            cs.append((f"{v['fy_label']} vintage, its {y} EPS +$0.01", v["published"], lambda f, i=i, y=y: f["history_vintages"][i]["eps_normalized"].update(
                {y: round(f["history_vintages"][i]["eps_normalized"][y] + 0.01, 2)})))
        if v.get("transition_quote"):
            live = B.retro_tool.load_taxonomy()["themes"]["ENERGY_TRANSITION"]["live_from"]
            cs.append((f"{v['fy_label']} vintage, its words on climate rules replaced", max(v["published"], live), lambda f, i=i: f["history_vintages"][i].update(
                transition_quote="CONTROL")))
        for key, what in (("sentiment_quote", "on investors"), ("lenders_quote", "on lenders to fossil fuel companies"), ("outlet_quote", "on its outlets"), ("ev_quote", "on alternative fuel vehicles")):
            if v.get(key):
                live = "2015-12-12" if key in ("sentiment_quote", "lenders_quote") else B.retro_tool.load_taxonomy()["themes"]["EV"]["live_from"]
                cs.append((f"{v['fy_label']} vintage, its words {what} replaced", max(v["published"], live), lambda f, i=i, key=key: f["history_vintages"][i].update({key: "CONTROL"})))
        if v.get("theme_mentions"):
            cs.append((f"{v['fy_label']} vintage, its mention of cloud replaced", v["published"], lambda f, i=i: f["history_vintages"][i]["theme_mentions"].update(CLOUD="CONTROL")))
        if v.get("why_theme_tail"):
            cs.append((f"{v['fy_label']} vintage, its business line replaced", v["published"], lambda f, i=i: f["history_vintages"][i].update(business_line="CONTROL")))


def raise_restated(p):
    r, rs = p["raw"], p["restated"]
    rs["raw"]["pretax_m"] += 100
    m, m0 = rs["raw"]["pretax_m"] / r["rev_m"] * 100, r["pretax_prior_m"] / r["rev_prior_m"] * 100
    rs.update(pretax_margin=round(m, 2), pretax_margin_bp=round((m - m0) * 100, 1))


for i, p in enumerate(facts0["prints"]):
    if p.get("restated"):
        cs.append((f"{p['quarter']} 10-Q, pre-tax income +$100M", p["restated"]["published"], lambda f, i=i: raise_restated(f["prints"][i])))
for i, u in enumerate(facts0["interim_updates"]):
    if inside(u):
        cs.append((f"interim update for {u['quarter']} replaced", u["published"], lambda f, i=i: f["interim_updates"][i].update(quote="CONTROL")))
for i, d in enumerate(facts0["dividends"]):
    if inside(d):
        cs.append((f"dividend of {d['published']} at $0.99", d["published"], lambda f, i=i: f["dividends"][i].update(quarterly=0.99)))
for i, m in enumerate(facts0.get("company_matters", [])):
    if inside(m):
        cs.append((f"company matter {m['key']} ({m['doc']}) replaced", m["published"], lambda f, i=i: f["company_matters"][i].update(quote="CONTROL")))
for i, x in enumerate(facts0.get("distributions", [])):
    if inside(x):
        cs.append((f"distribution of {x['of']}, its business line replaced", x["effective"], lambda f, i=i: f["distributions"][i].update(business_line="CONTROL")))
_k, _n = map(int, a.part.split("/"))
cs = cs[_k - 1::_n]
base = build_all(facts0)


def one(i):
    f = copy.deepcopy(facts0)
    cs[i][2](f)
    m = build_all(f, next((d for d in dates if d >= cs[i][1]), None) if a.quick else None)
    return [d for d in m if m[d] != base[d]]


if __name__ == "__main__":
    bad = inert = 0
    with multiprocessing.get_context("fork").Pool(4) as pool:
        for (name, pub, _), ch in zip(cs, pool.imap(one, range(len(cs)))):
            early = [d for d in ch if d < pub]
            first = next((d for d in dates if d >= pub), None)
            ok = first in ch
            bad += bool(early)
            inert += not ok
            print(f"{'LEAK ' if early else 'ok   ' if ok else 'inert'} {name}: public {pub}, {len(ch)} dates change" + (f" ({ch[0]} to {ch[-1]})" if ch else ""))
    print(f"{len(cs)} controls, {bad} change an earlier date, {len(cs) - inert} change the first weekly date on or after publication, {inert} inert")
    sys.exit(1 if bad else 0)
