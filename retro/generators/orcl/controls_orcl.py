#!/usr/bin/env python3
"""Controls for the ORCL series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date of the
range, and require that no model dated before the fact's publication changes; report how many dates on or after it change ('inert': none).

    python3 retro/generators/orcl/controls_orcl.py [--start 2008-01-01] [--end 2009-12-31] [--from 2007-01-01] [--to 2009-12-31]

A print's control raises total and new license revenue by a tenth of the total and the constant-currency growth by ten points (the rates re-derived, as the
builder checks them), its text control changes the quoted sentence; full-year actuals raise EPS $0.10; each vintage's last-year EPS and revenue are raised;
a dividend becomes $9.99 a quarter; a note's quotation, a 10-K's words on cloud software and a listing's exchange change. Four processes, under a minute.
A split license line's first part moves with the total; from 2014 the vintages' readings of the later themes change too.
    2010-2013: --start 2010-01-01 --end 2013-12-31 --from 2009-06-01 --to 2013-12-31
    2014-2017: --start 2014-01-01 --end 2017-12-31 --from 2013-06-01 --to 2017-12-31
    2018-2021: --start 2018-01-01 --end 2021-12-31 --from 2017-06-01 --to 2021-12-31 (the control of an excluded year moves its revenue)
    2022-2026: --start 2022-01-01 --end 2026-12-18 --from 2021-06-01 --to 2026-12-18 (also each guide in numbers and in words, the RPO words and the 10-Ks' words on rivals' AI)
"""
import argparse
import contextlib
import copy
import io
import json
import math
import os
import shutil
import sys
import tempfile
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
import build_orcl as B  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--from", dest="frm", default="2007-01-01")
ap.add_argument("--to", default="2009-12-31")
ap.add_argument("--start", default="2008-01-01")
ap.add_argument("--end", default="2009-12-31")
a = ap.parse_args()
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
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
    add = round(r["rev_m"] * 0.1, 1)
    r["lic_m"] += add
    r["rev_m"] += add
    if "lic_parts" in p:
        p["lic_parts"][0][1] += add
    m = lambda x, y: x / y * 100
    p.update(sales_b=round(r["rev_m"] / 1000, 4), sales_pct=B.pct(r["rev_prior_m"], r["rev_m"]), lic_pct=B.pct(r["lic_prior_m"], r["lic_m"]), sales_cc_pct=p["sales_cc_pct"] + 10,
             op_margin=round(m(r["op_m"], r["rev_m"]), 2), op_margin_bp=round((m(r["op_m"], r["rev_m"]) - m(r["op_prior_m"], r["rev_prior_m"])) * 100 + 0.0, 1))


def bump_vintage(v):
    y = max(v["eps_normalized"])
    v["eps_normalized"][y] = round(v["eps_normalized"][y] + 0.1, 4)
    v["revenue_usd_b"][y] += 0.5


def bump_fy(p):
    if p["fy_actual"]["eps_normalized"] is None:      # an excluded year has no EPS in the history: its revenue moves
        p["fy_actual"]["revenue_usd_b"] += 0.5
        return
    p["fy_actual"]["eps_normalized"] = round(p["fy_actual"]["eps_normalized"] + 0.1, 4)


KINDS = {"print": ("prints", lambda x: f"{x['quarter']} print, revenue +10%", bump_print),
         "text": ("prints", lambda x: f"{x['quarter']} print, quoted sentence", lambda x: x.update(outlook="CTRL")),
         "vintage": ("history_vintages", lambda x: f"{x['fy_label']} vintage, last year's EPS and revenue up", bump_vintage),
         "dividend": ("dividends", lambda x: f"dividend of {x['published']}", lambda x: x.update(quarterly=9.99)),
         "fy": ("prints", lambda x: f"{x['quarter']} full-year EPS +0.10", bump_fy),
         "note": ("notes", lambda x: f"note of {x['published']} ({x['topic']})", lambda x: x.update(quote="CTRL")),
         "cloud": ("history_vintages", lambda x: f"{x['fy_label']} vintage, its words on cloud software", lambda v: v["cloud"].update(risk_quote="CTRL")),
         "theme": ("history_vintages", lambda x: f"{x['fy_label']} vintage, its readings of the later themes", lambda v: v.update(theme_reads={k: "CTRL" for k in v["theme_reads"]})),
         "excluded": ("history_vintages", lambda x: f"{x['fy_label']} vintage, the source of its excluded year", lambda v: [x.update(source="OC1") for x in v["eps_excluded"].values()]),
         "q_guide": ("prints", lambda x: f"{x['quarter']} print, next-quarter guide +5 points", lambda x: x["q_guide"].update(lo=x["q_guide"]["lo"] + 5, hi=x["q_guide"]["hi"] + 5)),
         "fy_guides": ("prints", lambda x: f"{x['quarter']} print, full-year guides up", lambda x: [g.update({k: g[k] + 5}) for g in x["fy_guides"] for k in ("pct", "usd_b") if g[k] is not None]),
         "eps_guide": ("prints", lambda x: f"{x['quarter']} print, non-GAAP EPS guide", lambda x: x.update(eps_guide="CTRL")),
         "guide_words": ("prints", lambda x: f"{x['quarter']} print, growth in words", lambda x: x.update(guide_words="CTRL")),
         "rpo_quote": ("prints", lambda x: f"{x['quarter']} print, its RPO words", lambda x: x.update(rpo_quote="CTRL")),
         "genai": ("history_vintages", lambda x: f"{x['fy_label']} vintage, its words on rivals' AI", lambda v: v["genai"].update(risk_quote="CTRL")),
         "listing": ("listings", lambda x: f"listing on the {x['exchange']} from {x['effective']}", lambda x: x.update(exchange="CTRL"))}
CS = [(k, i) for k, (key, _, _) in KINDS.items() for i, x in enumerate(facts0.get(key, [])) if a.frm <= x["published"] <= a.to and (k != "fy" or "fy_actual" in x) and (k != "cloud" or "cloud" in x) and (k != "theme" or "theme_reads" in x) and (k != "excluded" or "eps_excluded" in x)
      and (k not in ("q_guide", "fy_guides", "eps_guide", "guide_words", "rpo_quote", "genai") or k in x)]


def control(c):
    key, name, fn = KINDS[c[0]]
    f = copy.deepcopy(facts0)
    fn(f[key][c[1]])
    return name(facts0[key][c[1]]), facts0[key][c[1]]["published"], build_all(f)


if __name__ == "__main__":
    base = build_all(facts0)
    bad = inert = 0
    with Pool(min(4, os.cpu_count() or 1)) as pool:
        for name, published, res in pool.imap(control, CS):
            ch = [d for d in dates if res[d] != base[d]]
            early = [d for d in ch if d < published]
            bad += bool(early)
            inert += not ch
            print(f"{name:<52} {published}  changed {len(ch):>3}  {ch[0] + ' .. ' + ch[-1] if ch else 'inert'}{'  EARLIER DATES CHANGED: ' + str(early[:3]) if early else ''}")
    print(f"{len(CS)} controls: {bad} change an earlier date, {inert} inert")
    sys.exit(bool(bad))
