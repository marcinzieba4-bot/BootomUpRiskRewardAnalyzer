#!/usr/bin/env python3
"""Controls for the INTU series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date
of the range, and require that no model dated before the fact's publication changes; report whether the first weekly date on or
after it changes (a fact that changes nothing is 'inert').

    python3 retro/generators/intu/controls_intu.py [--from 2007-08-01] [--to 2009-12-31] [--start 2008-01-01] [--end 2009-12-31] [--part 1/4]
      (--built: the weekly dates built in staging/retrospective/INTU between START and END, as the ranges chose them)

Each print's deferred revenue is raised (its raw figure, the derived fields re-derived) and its quarter EPS raised by $0.01, each Q4
print's full-year EPS by $0.10, each vintage's last-year EPS and revenue, each next-quarter revenue range by $50M (re-derived), each
fiscal-year GAAP EPS range by $0.10, operating margin row by 1 point, revenue range by $100M and operating income range by $10M. From
2010 also each announced quarterly dividend (+$0.05), each later restatement of a guide's year-ago quarter (+$50M) and each vintage's own
cloud words; a range whose growth the document states takes +5 points instead.

    python3 retro/generators/intu/controls_intu.py --from 2010-01-01 --to 2013-12-31 --start 2010-01-01 --end 2013-12-31 --built --part 1/4
    python3 retro/generators/intu/controls_intu.py --from 2014-01-01 --to 2017-12-31 --start 2014-01-01 --end 2017-12-31 --built --part 1/4

From 2014 also each vintage's words on the stores that sell its packaged software (ECOMMERCE, live from 2015-01-01).

    python3 retro/generators/intu/controls_intu.py --from 2018-01-01 --to 2021-12-31 --start 2018-01-01 --end 2021-12-31 --built --part 1/4

From 2018 also each vintage's words on payments (CRYPTO, live from 2020-10-21) and on climate change, the earlier year a Q4 release restates
(FY2017, +$0.10), the withdrawal of the fiscal 2020 guidance (removed) and the words of May 2021 about the year's ranges. A print whose
deferred revenue has no comparable year-ago balance takes the raised balance alone.

    python3 retro/generators/intu/controls_intu.py --from 2022-01-01 --to 2026-12-18 --start 2022-01-01 --end 2026-12-18 --built --part 1/8

From 2022 also each vintage's largest segment (+$0.5B; the vintages of the two 8-Ks that recast the segments included), the FY2022 10-K's AI
words, each 10-K's GENAI words, and each vintage's words on climate risk and on its own use of crypto technology.
"""
import argparse
import contextlib
import copy
import io
import json
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
RETRO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, RETRO)
import build_intu as B  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--from", dest="frm", default="2007-08-01")
ap.add_argument("--to", default="2009-12-31")
ap.add_argument("--start", default="2008-01-01")
ap.add_argument("--end", default="2009-12-31")
ap.add_argument("--built", action="store_true")
ap.add_argument("--part", default="1/1", help="run only the controls of part K of N (parts can run side by side)")
a = ap.parse_args()
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series("INTU"), B.load_series("^GSPC")
dates = (sorted(d for d in os.listdir(B.OUT) if a.start <= d <= a.end) if a.built
         else B.weekly_dates(a.start, a.end, sorted(raw), facts0["prints"]))
tmp = tempfile.mkdtemp()


def build_all(f):
    out = os.path.join(tmp, "m")
    with contextlib.redirect_stdout(io.StringIO()):
        for d in dates:
            B.build(d, f, raw, spx, engine, out)
    res = {d: open(os.path.join(out, d, "model.py"), encoding="utf-8").read() for d in dates}
    shutil.rmtree(out)
    return res


def bump_deferred(p):
    r = p["raw"]
    r["deferred_k"] += 50000.0
    p["deferred_b"] = round(r["deferred_k"] / 1e6, 4)
    if r["deferred_prior_k"] is not None:
        p["deferred_pct"] = round((r["deferred_k"] / r["deferred_prior_k"] - 1) * 100 + 0.0, 1)
    p["eps_q"] = round(p["eps_q"] + 0.01, 2)


def bump_range(g):
    if g.get("yoy_stated"):
        g["yoy_pct"] = [x + 5.0 for x in g["yoy_pct"]]
        g["yoy_stated"] = f"growth of {g['yoy_pct'][0]:.0f} to {g['yoy_pct'][1]:.0f} percent"
        return
    g["level_m"] = [x + 50.0 for x in g["level_m"]]
    g["yoy_pct"] = [round((x / g["prior_sales_m"] - 1) * 100 + 0.0, 1) for x in g["level_m"]]


inside = lambda x: a.frm <= x["published"] <= a.to
cs = []
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        cs.append((f"{p['quarter']} print, deferred revenue +$50M and quarter EPS +$0.01", p["published"],
                   lambda f, i=i: bump_deferred(f["prints"][i])))
        if p.get("fy_actual"):
            cs.append((f"{p['quarter']} print, full-year EPS +$0.10", p["published"],
                       lambda f, i=i: f["prints"][i]["fy_actual"].update(
                           eps_normalized=round(f["prints"][i]["fy_actual"]["eps_normalized"] + 0.10, 2))))
        for y in p.get("fy_actual", {}).get("restates", {}):
            cs.append((f"{p['quarter']} print, FY{y} as it restates it, EPS +$0.10", p["published"],
                       lambda f, i=i, y=y: f["prints"][i]["fy_actual"]["restates"][y].update(
                           eps_normalized=round(f["prints"][i]["fy_actual"]["restates"][y]["eps_normalized"] + 0.10, 2))))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y = max(v["eps_normalized"])
        cs.append((f"{v['fy_label']} vintage, its {y} EPS +0.01 and revenue +0.5", v["published"],
                   lambda f, i=i, y=y: (f["history_vintages"][i]["eps_normalized"].update({y: f["history_vintages"][i]["eps_normalized"][y] + 0.01}),
                                        f["history_vintages"][i]["revenue_usd_b"].update({y: f["history_vintages"][i]["revenue_usd_b"][y] + 0.5}))))
    if inside(v) and v.get("cloud_quote"):
        cs.append((f"{v['fy_label']} vintage, its cloud words", v["published"], lambda f, i=i: f["history_vintages"][i].update(cloud_quote="CONTROL")))
    if inside(v) and v["published"] >= "2022-01-01":
        cs.append((f"{v['fy_label']} vintage of {v['published']}, its largest segment +$0.5B", v["published"],
                   lambda f, i=i: f["history_vintages"][i]["groups"][0].__setitem__(1, f["history_vintages"][i]["groups"][0][1] + 0.5)))
    if inside(v) and v.get("ai_words"):
        cs.append((f"{v['fy_label']} vintage, its AI words", v["published"], lambda f, i=i: f["history_vintages"][i].update(ai_words="CONTROL")))
    if inside(v) and v.get("theme_words"):
        cs.append((f"{v['fy_label']} vintage, its words on the stores that sell its software", v["published"],
                   lambda f, i=i: f["history_vintages"][i]["theme_words"].update(ECOMMERCE="CONTROL")))
        for th in [x for x in v["theme_words"] if x != "ECOMMERCE"]:
            cs.append((f"{v['fy_label']} vintage, its words for {th}", v["published"],
                       lambda f, i=i, th=th: f["history_vintages"][i]["theme_words"].update({th: "CONTROL"})))
for i, e in enumerate(facts0["events"]):
    if inside(e):
        cs.append((f"GENAI words of the {e['doc']}", e["published"], lambda f, i=i: f["events"][i].update(risk_quote="CONTROL")))
for i, d in enumerate(facts0["dividends"]):
    if inside(d):
        cs.append((f"dividend of ${d['quarterly']:.2f} announced {d['published']}, +$0.05", d["published"],
                   lambda f, i=i: f["dividends"][i].update(quarterly=f["dividends"][i]["quarterly"] + 0.05)))
for i, g in enumerate(facts0["guides"]):
    for j, u in enumerate(g.get("prior_updates", [])):
        if inside(u):
            cs.append((f"{g['prior_label']} as {u['source']} restates it ({g['doc']}), +$50M", u["published"],
                       lambda f, i=i, j=j: f["guides"][i]["prior_updates"][j].update(prior_sales_m=f["guides"][i]["prior_updates"][j]["prior_sales_m"] + 50.0)))
    if not inside(g):
        continue
    if g.get("level_m"):     # a guide with 'outlook_elsewhere' has no range (no field)
        cs.append((f"{g['quarter']} revenue range of {g['published']} ({g['doc']}), +$50M", g["published"],
                   lambda f, i=i: bump_range(f["guides"][i])))
    if g.get("withdrawn"):
        cs.append((f"FY{g['fy']} guidance withdrawn {g['published']} ({g['doc']}): the withdrawal removed", g["published"],
                   lambda f, i=i: (f["guides"][i].pop("withdrawn"), f["guides"][i].pop("withdrawn_quote"))))
    if g.get("fy_words"):
        cs.append((f"FY{g['fy']} words of {g['published']} ({g['doc']})", g["published"], lambda f, i=i: f["guides"][i].update(fy_words="CONTROL")))
    if g.get("eps_guide") is not None:
        cs.append((f"FY{g['fy']} GAAP EPS range of {g['published']} ({g['doc']}), +$0.10", g["published"],
                   lambda f, i=i: f["guides"][i].update(eps_guide=[round(x + 0.10, 2) for x in f["guides"][i]["eps_guide"]])))
    if g.get("op_margin_guide_pct") is not None:
        cs.append((f"FY{g['fy']} GAAP operating margin row of {g['published']} ({g['doc']}), +1 point", g["published"],
                   lambda f, i=i: f["guides"][i].update(op_margin_guide_pct=[x + 1 for x in f["guides"][i]["op_margin_guide_pct"]])))
    if g.get("rev_guide_m") is not None:
        cs.append((f"FY{g['fy']} revenue range of {g['published']} ({g['doc']}), +$100M", g["published"],
                   lambda f, i=i: f["guides"][i].update(rev_guide_m=[x + 100.0 for x in f["guides"][i]["rev_guide_m"]])))
    if g.get("op_income_guide_m") is not None:
        cs.append((f"FY{g['fy']} operating income range of {g['published']} ({g['doc']}), +$10M (display)", g["published"],
                   lambda f, i=i: f["guides"][i].update(op_income_guide_m=[x + 10.0 for x in f["guides"][i]["op_income_guide_m"]])))
k_, n_ = map(int, a.part.split("/"))
cs = cs[k_ - 1::n_]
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
print(f"INTU {len(dates)} dates, {len(cs)} controls: {live} change dates on or after their publication, {len(cs) - live} inert, "
      f"{bad} change an earlier date")
sys.exit(1 if bad else 0)
