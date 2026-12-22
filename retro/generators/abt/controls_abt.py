#!/usr/bin/env python3
"""Controls for the ABT series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date
of the range, and require that no model dated before the fact's publication changes; report whether the first weekly date on or
after it changes (a fact that changes nothing is 'inert').

    python3 retro/generators/abt/controls_abt.py [--from 2007-01-01] [--to 2009-12-31] [--start 2008-01-01] [--end 2009-12-31]

Each print's sales growth ex-exchange is lowered by 3 points (with the raw figure it is derived from: the exchange points to 2008, the
stated operational growth in 2009) and its quarter EPS raised by $0.01; each print's U.S. growth is lowered by 5 points (with its raw
stated figure); each Q4 print's full-year EPS is raised by $0.10; each vintage's last kept year's EPS and revenue are raised; each
fiscal-year GAAP EPS guide by $0.10; each dividend rate set to $0.99 a quarter; (2010-2013) the AbbVie distribution's business
line after it. For 2010-2013: --from 2010-01-01 --to 2013-12-31 --start 2008-01-01 --end 2013-12-31. For 2014-2017 (a 2017
print's reported growth is checked against its statement, so only its EPS moves; each Q4 print's restated prior year is raised, or
kept at an absurd EPS where it is excluded): --from 2014-01-01 --to 2017-12-31 --start 2013-10-01 --end 2017-12-31. For 2018-2021
(each organic sales guide lowered by a point, the 2020 suspension dropped, each 'at least' bound's text replaced): --from 2018-01-01
--to 2021-12-31 --start 2017-10-01 --end 2021-12-31. For 2022-2026 (also each adjusted-only guide's, sales guide's and margin
outlook's text, the comparable basis's end dropped, each deal's and GLP-1 quote's text): --from 2022-01-01 --to 2026-12-18 --start
2021-10-01 --end 2026-12-18.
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
import build_abt as B  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--from", dest="frm", default="2007-01-01")
ap.add_argument("--to", default="2009-12-31")
ap.add_argument("--start", default="2008-01-01")
ap.add_argument("--end", default="2009-12-31")
a = ap.parse_args()
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series("ABT"), B.load_series("^GSPC")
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
    elif r["fx_points"] is not None:
        r["fx_points"] = round(r["fx_points"] + 3, 1)
    else:       # (ABT 2014-2017) a 2017 print: the reported growth is checked against the statement, so only its EPS moves
        p["eps_q"] = round(p["eps_q"] + 0.01, 2)
        return
    p["lc_pct"] = round(p["lc_pct"] - 3, 1)
    p["eps_q"] = round(p["eps_q"] + 0.01, 2)


def lower_us(p):
    p["raw"]["us_stated_pct"] = round(p["raw"]["us_stated_pct"] - 5, 1)
    p["us_pct"] = round(p["us_pct"] - 5, 1)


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
        for ry, rv in (p.get("fy_actual") or {}).get("restates", {}).items():   # (ABT 2014-2017) a restated prior year
            if "excluded" in rv:
                cs.append((f"{p['quarter']} print, restated {ry} kept at EPS $9.99", p["published"],
                           lambda f, i=i, ry=ry: (f["prints"][i]["fy_actual"]["restates"][ry].pop("excluded"),
                                                  f["prints"][i]["fy_actual"]["restates"][ry].update(eps_normalized=9.99))))
            else:
                cs.append((f"{p['quarter']} print, restated {ry} EPS +$0.10", p["published"],
                           lambda f, i=i, ry=ry: f["prints"][i]["fy_actual"]["restates"][ry].update(
                               eps_normalized=round(f["prints"][i]["fy_actual"]["restates"][ry]["eps_normalized"] + 0.10, 2))))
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
for i, g in enumerate(facts0["guides"]):          # (ABT 2018-2021) organic sales guides, the 2020 suspension, 'at least' bounds
    if inside(g) and g.get("rev_guide") is not None:
        cs.append((f"FY{g['fy']} organic sales growth guide of {g['published']} ({g['doc']}), -1 point", g["published"],
                   lambda f, i=i: f["guides"][i].update(rev_guide=[round(x - 1, 1) for x in f["guides"][i]["rev_guide"]])))
    if inside(g) and g.get("withdrawn"):
        cs.append((f"FY{g['fy']} guide suspension of {g['published']} ({g['doc']}), not read", g["published"],
                   lambda f, i=i: f["guides"][i].pop("withdrawn")))
    if inside(g) and g.get("eps_bound"):
        cs.append((f"FY{g['fy']} GAAP EPS bound of {g['published']} ({g['doc']}), text CONTROL", g["published"],
                   lambda f, i=i: f["guides"][i].update(eps_bound="CONTROL")))
for i, g in enumerate(facts0["guides"]):          # (ABT 2022-2026) adjusted-only guides, sales-guide texts, the comparable basis
    for k in ("eps_adj_only", "rev_text", "margin_text"):
        if inside(g) and g.get(k):
            cs.append((f"FY{g['fy']} guide of {g['published']} ({g['doc']}), {k} text CONTROL", g["published"],
                       lambda f, i=i, k=k: f["guides"][i].update({k: "CONTROL"})))
    if inside(g) and g.get("rev_basis_end"):
        cs.append((f"FY{g['fy']} comparable sales guide of {g['published']} ({g['doc']}), its basis end not read", g["published"],
                   lambda f, i=i: f["guides"][i].pop("rev_basis_end")))
for key in ("deals", "theme_quotes"):             # (ABT 2022-2026) deal and GLP-1 texts
    for i, x in enumerate(facts0.get(key, [])):
        if inside(x):
            cs.append((f"{key} of {x['published']}, quote CONTROL", x["published"],
                       lambda f, i=i, key=key: f[key][i].update(quote="CONTROL")))
for i, d in enumerate(facts0["dividends"]):
    if inside(d):
        cs.append((f"dividend of {d['published']}, $0.99 a quarter", d["published"],
                   lambda f, i=i: f["dividends"][i].update(quarterly=0.99)))
for i, x in enumerate(facts0["distributions"]):     # (ABT 2010-2013) the AbbVie separation: its stated business line after it
    if x.get("business_line_after") and a.frm <= x["effective"] <= a.to:
        cs.append((f"distribution of {x['effective']}, business line after it", x["effective"],
                   lambda f, i=i: f["distributions"][i].update(business_line_after="CONTROL")))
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
print(f"ABT {len(dates)} dates, {len(cs)} controls: {live} change dates on or after their publication, {len(cs) - live} inert, "
      f"{bad} change an earlier date")
sys.exit(1 if bad else 0)
