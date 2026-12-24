#!/usr/bin/env python3
"""Controls for the TXN series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date of the
range, and require that no model dated before the fact's publication changes; report how many dates on or after it change ('inert': none).

    python3 retro/generators/txn/controls_txn.py [--start 2008-01-01] [--end 2009-12-31] [--from 2006-01-01] [--to 2009-12-31]

A print's control raises its revenue by a tenth (the rates re-derived, as the builder checks them), its text control changes the sentence on sales;
full-year actuals raise EPS $0.10; each vintage's last-year EPS and revenue are raised; a guide's range is moved up, each note's text is changed and a
dividend rate is raised by $0.10; the exchange of a move of the listing is changed. Four processes, about a minute for each hundred dates.
For 2010-2013: --start 2010-01-01 --end 2013-12-31 --from 2010-01-01 --to 2013-12-31.
For 2014-2017: --start 2014-01-06 --end 2017-12-31 --from 2014-01-01 --to 2017-12-31.
For 2018-2021: --start 2018-01-01 --end 2021-12-31 --from 2018-01-01 --to 2021-12-31.
For 2022-2026: --start 2022-01-03 --end 2026-12-18 --from 2022-01-01 --to 2026-12-18.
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
import build_txn as B  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--from", dest="frm", default="2006-01-01")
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
    r["sales_m"] = round(r["sales_m"] * 1.1)
    pct = lambda x, y: (y / x - 1) * 100
    r1 = lambda x: round(x + 0.0, 1)
    g = pct(r["sales_prior_m"], r["sales_m"])
    m = lambda x, y: x / y * 100
    gm, om = m(r["gross_profit_m"], r["sales_m"]), m(r["op_adj_m"], r["sales_m"])
    p.update(sales_b=round(r["sales_m"] / 1e3, 4), sales_pct=r1(g), seq_pct=r1(pct(r["sales_prev_q_m"], r["sales_m"])), gross_margin=round(gm + 0.0, 2), op_margin=round(om + 0.0, 2),
             opex_gap_pp=r1(pct(r["rd_prior_m"] + r["sga_prior_m"], r["rd_m"] + r["sga_m"]) - g), inventory_gap_pp=r1(pct(r["inventory_prior_m"], r["inventory_m"]) - g),
             gross_margin_bp=r1((gm - m(r["gross_profit_prior_m"], r["sales_prior_m"])) * 100), op_margin_bp=r1((om - m(r["op_adj_prior_m"], r["sales_prior_m"])) * 100))


def bump_fy(p):
    p["fy_actual"]["eps_normalized"] += 0.1


def bump_vintage(v):
    y = max(v["eps_normalized"])
    v["eps_normalized"][y] = round(v["eps_normalized"][y] + 0.1, 4)
    v["revenue_usd_b"][y] += 0.5


def bump_guide(g):
    g["level_m"] = [x + 500 for x in g["level_m"]]
    g["yoy_pct"] = [round((x / g["prior_sales_m"] - 1) * 100 + 0.0, 1) for x in g["level_m"]]


KINDS = {"print": ("prints", lambda x: f"{x['quarter']} print, revenue +10%", bump_print),
         "text": ("prints", lambda x: f"{x['quarter']} print, sentence on sales", lambda x: x.update(sales_note="CTRL")),
         "vintage": ("history_vintages", lambda x: f"{x['fy_label']} vintage, last year's EPS and revenue up", bump_vintage),
         "guide": ("guides", lambda x: f"guide for {x['quarter']} ({x['doc']})", bump_guide),
         "fy": ("prints", lambda x: f"{x['quarter']} full-year EPS +0.10", bump_fy),
         "note": ("notes", lambda x: f"note of {x['published']} ({x['topic']})", lambda x: x.update(text="CTRL")),
         "dividend": ("dividends", lambda x: f"dividend rate of {x['published']}", lambda x: x.update(quarterly=round(x["quarterly"] + 0.1, 4))),
         "exchange": ("exchanges", lambda x: f"move of the listing, effective {x['effective']}", lambda x: x.update(exchange="CTRL"))}
CS = [(k, i) for k, (key, _, _) in KINDS.items() for i, x in enumerate(facts0.get(key, [])) if a.frm <= x["published"] <= a.to and (k != "fy" or "fy_actual" in x)]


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
