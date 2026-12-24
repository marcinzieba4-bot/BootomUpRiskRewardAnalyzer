#!/usr/bin/env python3
"""Controls for the SLB series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date of the
range, and require that no model dated before the fact's publication changes; report how many dates on or after it change ('inert': none).

    python3 retro/generators/slb/controls_slb.py [--start 2008-01-01] [--end 2009-12-31] [--from 2007-01-01] [--to 2009-12-31]

A print's control raises total and Oilfield Services revenue 10% (the rates re-derived, as the builder checks them), its text control changes the
outlook sentence; full-year actuals raise EPS $0.10; each vintage's last-year EPS and revenue are raised; each dividend becomes $9.99; each
statement in words becomes CTRL. Four processes, under a minute.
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
import build_slb as B  # noqa: E402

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
    add = round(r["ofs_m"] * 0.1, 1)
    r["ofs_m"] += add
    r["rev_m"] += add
    m = lambda x, y, s: r[x + s] / r[y + s]
    d = lambda x, y: round((m(x, y, "_m") - m(x, y, "_prior_m")) * 1e4 + 0.0, 1)
    gm = lambda s: 1 - m("cogs", "rev", s)
    intl = ((r["ofs_m"] - r["na_m"]) / (r["ofs_prior_m"] - r["na_m"] / (1 + r["na_yoy_pct"] / 100)) - 1) * 100
    p.update(sales_b=round(r["rev_m"] / 1000, 4), sales_pct=B.pct(r["rev_prior_m"], r["rev_m"]), intl_pct=float(math.floor(intl + 0.5)),
             gross_margin=round(gm("_m") * 100, 2), gross_margin_bp=round((gm("_m") - gm("_prior_m")) * 1e4 + 0.0, 1),
             ofs_margin=round(m("ofs_inc", "ofs", "_m") * 100, 2), ofs_margin_bp=d("ofs_inc", "ofs"),
             pretax_margin=round(m("ptx", "rev", "_m") * 100, 2), pretax_margin_bp=d("ptx", "rev"))


def bump_vintage(v):
    y = max(v["eps_normalized"])
    v["eps_normalized"][y] = round(v["eps_normalized"][y] + 0.1, 4)
    v["eps_detail"][y]["printed"] = v["eps_normalized"][y] * v["eps_detail"][y]["divided_by"]
    v["revenue_usd_b"][y] += 0.5


KINDS = {"print": ("prints", lambda x: f"{x['quarter']} print, revenue +10%", bump_print),
         "text": ("prints", lambda x: f"{x['quarter']} print, outlook sentence", lambda x: x.update(outlook="CTRL")),
         "vintage": ("history_vintages", lambda x: f"{x['fy_label']} vintage, last year's EPS and revenue up", bump_vintage),
         "words": ("guides", lambda x: f"statement in words of {x['published']}", lambda x: x.update(display="CTRL")),
         "dividend": ("dividends", lambda x: f"dividend of {x['published']}", lambda x: x.update(quarterly=9.99)),
         "fy": ("prints", lambda x: f"{x['quarter']} full-year EPS +0.10", lambda x: x["fy_actual"].update(eps_normalized=x["fy_actual"]["eps_normalized"] + 0.1))}
CS = [(k, i) for k, (key, _, _) in KINDS.items() for i, x in enumerate(facts0[key]) if a.frm <= x["published"] <= a.to and (k != "fy" or "fy_actual" in x)]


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
