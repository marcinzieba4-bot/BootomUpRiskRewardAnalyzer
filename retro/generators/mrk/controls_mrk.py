#!/usr/bin/env python3
"""Controls for the MRK series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date
of the range, and require that no model dated before the fact's publication changes; report whether the first weekly date on or
after it changes (a fact that changes nothing is 'inert').

    python3 retro/generators/mrk/controls_mrk.py [--from 2007-01-01] [--to 2009-12-31] [--start 2008-01-01] [--end 2009-12-31]

Each print's sales growth ex-exchange is lowered by 3 points (with the raw figure it is derived from: the exchange points, or the
release's own figure where it states one) and its quarter EPS raised by $0.01; each print's U.S. growth is lowered by 5 points (with its raw
stated figure); each Q4 print's full-year EPS is raised by $0.10; each vintage's last kept year's EPS and revenue are raised; each
fiscal-year GAAP EPS guide by $0.10; each dividend rate set to $0.99 a quarter.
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
import build_mrk as B  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--from", dest="frm", default="2007-01-01")
ap.add_argument("--to", default="2009-12-31")
ap.add_argument("--start", default="2008-01-01")
ap.add_argument("--end", default="2009-12-31")
a = ap.parse_args()
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series("MRK"), B.load_series("^GSPC")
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


def lower_lc(p):
    r = p["raw"]
    if r["lc_stated_pct"] is not None:
        r["lc_stated_pct"] = round(r["lc_stated_pct"] - 3, 1)
    else:
        r["fx_points"] = round((r["fx_points"] or 0.0) + 3, 1)
    p["lc_pct"] = round(p["lc_pct"] - 3, 1)
    p["eps_q"] = round(p["eps_q"] + 0.01, 2)


def lower_us(p):
    r = p["raw"]
    if "us_stated_pct" in r:
        r["us_stated_pct"] = round(r["us_stated_pct"] - 5, 1)
        p["us_pct"] = round(p["us_pct"] - 5, 1)
        return
    # (MRK 2010-2013) a derived split (the 2010 quarters) or the later one (Q4 2009's geo_later): $100M moved from U.S. to international
    g = r if "us_prior_m" in r else p["geo_later"]
    g["us_m"], g["intl_m"] = g["us_m"] - 100, g["intl_m"] + 100
    us = round((g["us_m"] / g["us_prior_m"] - 1) * 100, 1)
    intl = round((g["intl_m"] / g["intl_prior_m"] - 1) * 100, 1)
    if g is r:
        p["us_pct"], p["intl_pct"] = us, intl
    else:
        g["us_pct"], g["intl_pct"] = us, intl


inside = lambda x: a.frm <= x["published"] <= a.to
cs = []
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        cs.append((f"{p['quarter']} print, growth ex-exchange -3 points and quarter EPS +$0.01", p["published"],
                   lambda f, i=i: lower_lc(f["prints"][i])))
        cs.append((f"{p['quarter']} print, U.S. growth -5 points", p["published"], lambda f, i=i: lower_us(f["prints"][i])))
        if p.get("fy_actual"):
            cs.append((f"{p['quarter']} print, full-year EPS +$0.10", p["published"],
                       lambda f, i=i: f["prints"][i]["fy_actual"].update(
                           eps_normalized=round(f["prints"][i]["fy_actual"]["eps_normalized"] + 0.10, 2))))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y = max(v["eps_normalized"], key=int)
        cs.append((f"{v['fy_label']} vintage, its {y} EPS +0.01 and revenue +0.5", v["published"],
                   lambda f, i=i, y=y: (f["history_vintages"][i]["eps_normalized"].update({y: f["history_vintages"][i]["eps_normalized"][y] + 0.01}),
                                        f["history_vintages"][i]["revenue_usd_b"].update({y: f["history_vintages"][i]["revenue_usd_b"][y] + 0.5}))))
for i, g in enumerate(facts0["guides"]):
    if inside(g) and g.get("eps_guide") is not None:
        cs.append((f"FY{g['fy']} GAAP EPS guide of {g['published']} ({g['doc']}), +$0.10", g["published"],
                   lambda f, i=i: f["guides"][i].update(eps_guide=[round(x + 0.10, 2) for x in f["guides"][i]["eps_guide"]])))
for i, g in enumerate(facts0["guides"]):   # (MRK 2010-2013) the revenue outlooks
    if inside(g) and g.get("rev_guide_usd_b"):
        cs.append((f"FY{g['fy']} revenue guide of {g['published']} ({g['doc']}), +$1.0B", g["published"],
                   lambda f, i=i: f["guides"][i].update(rev_guide_usd_b=[round(x + 1.0, 1) for x in f["guides"][i]["rev_guide_usd_b"]])))
    if inside(g) and g.get("rev_growth_lc"):
        cs.append((f"FY{g['fy']} sales outlook of {g['published']} ({g['doc']}), -1 point", g["published"],
                   lambda f, i=i: f["guides"][i].update(rev_growth_lc=[round(x - 1.0, 2) for x in f["guides"][i]["rev_growth_lc"]])))
for i, g in enumerate(facts0["guides"]):   # (MRK 2018-2021) the year's sales growth as stated
    if inside(g) and g.get("rev_growth_stated"):
        cs.append((f"FY{g['fy']} stated sales growth of {g['published']} ({g['doc']}), -1 point", g["published"],
                   lambda f, i=i: f["guides"][i].update(rev_growth_stated=[round(x - 1.0, 2) for x in f["guides"][i]["rev_growth_stated"]])))
for i, x in enumerate(facts0.get("distributions", [])):   # (MRK 2018-2021) the Organon distribution's text and its later note
    if a.frm <= x["effective"] <= a.to:
        cs.append((f"distribution of {x['effective']}, completion text replaced", x["effective"],
                   lambda f, i=i: f["distributions"][i].update(completed_note="CONTROL")))
        for j, n in enumerate(x.get("later_notes", [])):
            cs.append((f"distribution of {x['effective']}, its later note of {n['published']} replaced", n["published"],
                       lambda f, i=i, j=j: f["distributions"][i]["later_notes"][j].update(note="CONTROL")))
for i, p in enumerate(facts0["prints"]):   # (MRK 2010-2013) the revision of a print and a Q4 release's restated year
    for j, r in enumerate(p.get("restated", [])):
        if inside(r):
            cs.append((f"{p['quarter']} revision of {r['published']}, quarter EPS +$0.01 and the year's EPS +$0.10", r["published"],
                       lambda f, i=i, j=j: (f["prints"][i]["restated"][j].update(eps_q=round(f["prints"][i]["restated"][j]["eps_q"] + 0.01, 2)),
                                            f["prints"][i]["restated"][j].get("fy_actual", {}).update(   # (MRK 2018-2021) none in Q4 2017's
                                                eps_normalized=round(f["prints"][i]["restated"][j].get("fy_actual", {}).get(
                                                    "eps_normalized", 0) + 0.1, 2)) if f["prints"][i]["restated"][j].get("fy_actual") else None)))
    if inside(p) and p.get("fy_actual", {}).get("restates"):
        cs.append((f"{p['quarter']} print, its restated earlier year +$0.01", p["published"],
                   lambda f, i=i: [v.update(eps=round(v["eps"] + 0.01, 2)) for v in f["prints"][i]["fy_actual"]["restates"].values()]))
for i, p in enumerate(facts0["prints"]):   # (MRK 2022-2026) a restated year read as distorted, kept instead
    if inside(p) and any(v.get("excluded") for v in p.get("fy_actual", {}).get("restates", {}).values()):
        cs.append((f"{p['quarter']} print, its restated earlier year kept (not distorted)", p["published"],
                   lambda f, i=i: [v.pop("excluded") for v in f["prints"][i]["fy_actual"]["restates"].values()]))
for i, g in enumerate(facts0["guides"]):   # (MRK 2022-2026) the non-GAAP-only outlooks (display only)
    if inside(g) and g.get("adj_only"):
        cs.append((f"FY{g['fy']} non-GAAP-only guide of {g['published']} ({g['doc']}), +$0.10", g["published"],
                   lambda f, i=i: f["guides"][i].update(eps_adj=[round(x + 0.10, 2) for x in f["guides"][i]["eps_adj"]])))
for i, g in enumerate(facts0["guides"]):
    if inside(g) and g.get("withdrawn"):
        cs.append((f"FY{g['fy']} withdrawal of {g['published']} ({g['doc']}), removed", g["published"],
                   lambda f, i=i: f["guides"][i].update(doc="(control)", withdrawn=None) or f["guides"][i].pop("withdrawn")))
for i, d in enumerate(facts0.get("pending_deals", [])):
    if inside(d):
        cs.append((f"pending deal of {d['published']}, quote replaced", d["published"],
                   lambda f, i=i: f["pending_deals"][i].update(quote="CONTROL")))
for i, x in enumerate(facts0.get("successor_issuers", [])):
    if inside(x):
        cs.append((f"successor registrant of {x['published']}, reading replaced", x["published"],
                   lambda f, i=i: f["successor_issuers"][i].update(reading="CONTROL")))
for i, d in enumerate(facts0["dividends"]):
    if inside(d):
        cs.append((f"dividend of {d['published']}, $0.99 a quarter", d["published"],
                   lambda f, i=i: f["dividends"][i].update(quarterly=0.99)))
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
print(f"MRK {len(dates)} dates, {len(cs)} controls: {live} change dates on or after their publication, {len(cs) - live} inert, "
      f"{bad} change an earlier date")
sys.exit(1 if bad else 0)
