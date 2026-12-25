#!/usr/bin/env python3
"""Controls for the GE series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date of the
range, and require that no model dated before the fact's publication changes; report how many dates on or after it change ('inert': none).

    python3 retro/generators/ge/controls_ge.py --start 2010-01-04 --end 2013-12-31 --from 2010-01-01 --to 2013-12-31     # the second range
    python3 retro/generators/ge/controls_ge.py --start 2014-01-06 --end 2017-12-31 --from 2014-01-01 --to 2017-12-31     # the third
    python3 retro/generators/ge/controls_ge.py --start 2018-01-01 --end 2021-12-31 --from 2018-01-01 --to 2021-12-31     # the fourth
    python3 retro/generators/ge/controls_ge.py --start 2022-01-03 --end 2026-12-18 --from 2022-01-01 --to 2026-12-18     # the fifth
    python3 retro/generators/ge/controls_ge.py [--start 2008-01-01] [--end 2009-12-31] [--from 2007-06-01] [--to 2009-12-31]

A print's control raises its revenues by a tenth (the rates re-derived, as the builder checks them), and another replaces its sentence on
orders; full-year actuals and each vintage's last year raise EPS $0.01; each guide's EPS moves $0.10 and each guide in words has its note replaced; the
dividend becomes $0.99; from 2010 also each segment recast, the header after a sale, the margin words and each restated year, and from 2014 each
EPS range on its own basis, the theme words and the reason a year is excluded, from 2018 a withdrawal undone and an excluded year's revenues, and from 2022 the company's name. Four processes,
about two minutes for four years.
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
RETRO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, RETRO)
import build_ge as B  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--from", dest="frm", default="2007-06-01")
ap.add_argument("--to", default="2009-12-31")
ap.add_argument("--start", default="2008-01-01")
ap.add_argument("--end", default="2009-12-31")
a = ap.parse_args()
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
B.retro_tool.chart = functools.lru_cache(maxsize=None)(B.retro_tool.chart)      # the cached response is parsed once, not per date
dates = B.weekly_dates(a.start, a.end, sorted(raw), facts0["prints"])


def build_all(f):
    out = tempfile.mkdtemp()
    with contextlib.redirect_stdout(io.StringIO()):
        for d in dates:
            B.build(d, f, raw, spx, engine, out)
    res = {d: open(os.path.join(out, d, "model.py"), encoding="utf-8").read() for d in dates}
    shutil.rmtree(out)
    return res


def bump_print(p):
    r = p["raw"]
    r["rev_m"] = round(r["rev_m"] * 1.1, 6)
    g = lambda x, y: round((y / x - 1) * 100 + 0.0, 1) if x > 0 else round((y - x) / abs(x) * 100 + 0.0, 1)
    mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)
    bp = lambda k: round((mg(r[k + "_m"], r["rev_m"]) - mg(r[k + "_prior_m"], r["rev_prior_m"])) * 100 + 0.0, 1)
    p.update(sales_b=round(r["rev_m"] / 1000, 3), sales_pct=g(r["rev_prior_m"], r["rev_m"]), segm=mg(r["sp_m"], r["rev_m"]), segm_bp=bp("sp"),
             ptm=mg(r["pti_m"], r["rev_m"]), ptm_bp=bp("pti"))


inside = lambda x: a.frm <= x["published"] <= a.to
cs = []
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        cs.append((f"{p['quarter']} print, revenues +10%", p["published"], lambda f, i=i: bump_print(f["prints"][i])))
        if p.get("fy_actual") and p["fy_actual"]["eps_normalized"] is None:
            cs.append((f"{p['quarter']} print, the reason its year is excluded", p["published"], lambda f, i=i: f["prints"][i]["fy_actual"].update(excluded_note="CONTROL")))
        elif p.get("fy_actual"):
            cs.append((f"{p['quarter']} print, full-year EPS +0.01", p["published"],
                       lambda f, i=i: f["prints"][i]["fy_actual"].update(eps_normalized=f["prints"][i]["fy_actual"]["eps_normalized"] + 0.01)))
        cs.append((f"{p['quarter']} print, its sentence on orders", p["published"], lambda f, i=i: f["prints"][i].update(orders_note="CONTROL")))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y = max(v["eps_normalized"])
        cs.append((f"{v['fy_label']} vintage, its {y} EPS +0.01 and revenue +0.5", v["published"],
                   lambda f, i=i, y=y: (f["history_vintages"][i]["eps_normalized"].update({y: f["history_vintages"][i]["eps_normalized"][y] + 0.01}),
                                        f["history_vintages"][i]["eps_detail"][y].update(printed=f["history_vintages"][i]["eps_detail"][y]["printed"] + 0.01 * f["history_vintages"][i]["eps_detail"][y]["divided_by"]),
                                        f["history_vintages"][i]["revenue_usd_b"].update({y: f["history_vintages"][i]["revenue_usd_b"][y] + 0.5}))))
for i, g in enumerate(facts0["guides"]):
    if inside(g) and g["eps_guide"]:
        cs.append((f"FY{g['fy']} EPS guide of {g['published']} ({g['doc']}), +$0.10", g["published"],
                   lambda f, i=i: f["guides"][i].update(eps_guide=[x + 0.10 for x in f["guides"][i]["eps_guide"]])))
    if inside(g) and g["note"]:
        cs.append((f"FY{g['fy']} words of {g['published']} ({g['doc']}), replaced", g["published"], lambda f, i=i: f["guides"][i].update(note="CONTROL")))
for i, d in enumerate(facts0["dividends"]):
    if inside(d):
        cs.append((f"dividend of {d['published']}, $0.99 a quarter", d["published"], lambda f, i=i: f["dividends"][i].update(quarterly=0.99)))

for i, r in enumerate(facts0.get("segment_recasts", [])):
    if inside(r):
        cs.append((f"segment recast of {r['published']} ({r['source']}), its first line doubled", r["published"],
                   lambda f, i=i: f["segment_recasts"][i]["groups"][0].__setitem__(1, f["segment_recasts"][i]["groups"][0][1] * 2)))
for i, b in enumerate(facts0.get("business_lines", [])):
    if inside(b):
        cs.append((f"header line of {b['published']}, replaced", b["published"], lambda f, i=i: f["business_lines"][i].update(business_line="CONTROL")))
for i, g in enumerate(facts0["guides"]):
    if inside(g) and g.get("margin_words"):
        cs.append((f"FY{g['fy']} margin words of {g['published']}, replaced", g["published"], lambda f, i=i: f["guides"][i].update(margin_words="CONTROL")))
for i, g in enumerate(facts0["guides"]):
    if inside(g) and g.get("eps_other"):
        cs.append((f"FY{g['fy']} EPS range on its own basis of {g['published']}, replaced", g["published"], lambda f, i=i: f["guides"][i].update(eps_other="CONTROL")))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v) and v.get("theme_words"):
        cs.append((f"theme words of {v['published']} ({v['doc']}), replaced", v["published"],
                   lambda f, i=i: f["history_vintages"][i].update(theme_words={k: "CONTROL" for k in f["history_vintages"][i]["theme_words"]})))
    if inside(v) and v["eps_excluded"]:
        cs.append((f"excluded year of {v['published']} ({v['doc']}), its reason", v["published"],
                   lambda f, i=i: f["history_vintages"][i].update(eps_excluded={k: "CONTROL" for k in f["history_vintages"][i]["eps_excluded"]}, normalization="CONTROL")))
for i, p in enumerate(facts0["prints"]):
    if inside(p) and p.get("fy_actual", {}).get("restates"):
        y = max(p["fy_actual"]["restates"])
        if p["fy_actual"]["restates"][y]["eps_normalized"] is None:
            cs.append((f"{p['quarter']} print, FY{y} (excluded) as it restates it, revenues +10", p["published"],
                       lambda f, i=i, y=y: f["prints"][i]["fy_actual"]["restates"][y].update(revenue_usd_b=f["prints"][i]["fy_actual"]["restates"][y]["revenue_usd_b"] + 10)))
            continue
        cs.append((f"{p['quarter']} print, FY{y} as it restates it, EPS 9.99", p["published"],
                   lambda f, i=i, y=y: f["prints"][i]["fy_actual"]["restates"][y].update(eps_normalized=9.99)))

for i, g in enumerate(facts0["guides"]):
    if inside(g) and g.get("withdrawn"):
        cs.append((f"FY{g['fy']} withdrawal of {g['published']}, undone", g["published"], lambda f, i=i: f["guides"][i].pop("withdrawn")))

for i, n in enumerate(facts0.get("company_names", [])):
    if inside(n):
        cs.append((f"company name of {n['published']}, replaced", n["published"], lambda f, i=i: f["company_names"][i].update(name="CONTROL")))


def one(k):
    f = copy.deepcopy(facts0)
    if k >= 0:
        cs[k][2](f)
    return build_all(f)


if __name__ == "__main__":
    with Pool(min(4, os.cpu_count() or 1)) as pool:
        base, *res = pool.map(one, range(-1, len(cs)), chunksize=1)
    bad = live = 0
    for (name, pub, _), r in zip(cs, res):
        ch = [d for d in dates if r[d] != base[d]]
        early = [d for d in ch if d < pub]
        first = min((d for d in dates if d >= pub), default=None)
        bad += bool(early)
        live += bool(ch)
        print(f"{name} (published {pub}): {len(ch)} dates change, first {ch[0] if ch else '-'}, last {ch[-1] if ch else '-'}; "
              f"before publication {len(early)}; first weekly date on/after it {first} {'changes' if first in ch else 'unchanged'}")
    print(f"GE {len(dates)} dates, {len(cs)} controls: {live} change dates on or after their publication, {len(cs) - live} inert, "
          f"{bad} change an earlier date")
    sys.exit(1 if bad else 0)
