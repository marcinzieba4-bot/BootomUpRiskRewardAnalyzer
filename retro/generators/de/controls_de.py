#!/usr/bin/env python3
"""Controls for the DE series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date of the
range, and require that no model dated before the fact's publication changes; report how many dates on or after it change ('inert': none).

    python3 retro/generators/de/controls_de.py --start 2010-01-01 --end 2013-12-31 --from 2009-08-01 --to 2013-12-31      # the DE 2010-2013 range
    python3 retro/generators/de/controls_de.py [--start 2008-01-01] [--end 2009-12-31] [--from 2007-01-01] [--to 2009-12-31]

A print's control raises equipment, farm division and total sales by a tenth of equipment sales (the rates re-derived, as the builder checks them), its text control
changes the sentence on markets; an outlook's controls raise the next quarter's growth 5 points and the year's net income $100M; full-year actuals and each vintage's
last-year EPS rise $0.10; the dividend becomes $9.99; a note's quotation changes. Four processes, under a minute.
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
import build_de as B  # noqa: E402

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
    add = round(r["ns_m"] * 0.1)
    for k in ("ag_m", "ns_m", "rev_m"):
        if r[k] is not None:
            r[k] += add
    p.update(sales_b=round(r["ns_m"] / 1000, 4), sales_pct=B.pct(r["ns_prior_m"], r["ns_m"]))
    if r["ag_m"] is None:                                    # from fiscal 2021: the first of the two segments that replace the farm division
        x = p["ag_split"][0]
        x[1] += add
        x[3] = B.pct(x[2], x[1])
    else:
        p["ag_pct"] = B.pct(r["ag_prior_m"], r["ag_m"])
    for k, s in (("eop", "ns"), ("pt", "rev")):
        a_, b_ = r[k + "_m"] / r[s + "_m"] * 100, r[k + "_prior_m"] / r[s + "_prior_m"] * 100
        p.update({k + "_margin": round(a_, 2), k + "_margin_bp": round((a_ - b_) * 100 + 0.0, 1)})


def bump_ni(g):
    g["ni_m"] += 100
    if "ni_range" in g:
        g["ni_range"] = [x + 100 for x in g["ni_range"]]
    g["eps"] = round(g["ni_m"] / g["shares_m"], 3)


def bump_guide(g):
    if g.get("withdrawn"):
        g["quote"] = "CTRL"
        return
    if g["q_sales_pct"] is None:                             # the year's growth where none is given for a quarter; the sentences where there is none at all
        g.update(fy_sales_pct=g["fy_sales_pct"] + 5) if g["fy_sales_pct"] is not None else g.update(quotes=["CTRL"])
        return
    g.update(q_sales_pct=g["q_sales_pct"] + 5, q_sales_lc=g["q_sales_lc"] + 5)
    if "q_sales_range" in g:
        g["q_sales_range"] = [x + 5 for x in g["q_sales_range"]]


def bump_company(y):
    """The company's own figure of year y without one-offs, up $0.50 as printed, wherever the sheet holds it."""
    def fn(f):
        for d in [v["eps_detail"] for v in f["history_vintages"]]:
            if y in d and d[y]["basis"] != "GAAP":
                d[y]["printed"] += 0.5
        for v in f["history_vintages"]:
            v["eps_normalized"] = {k: round(d["printed"] / d["divided_by"], 4) for k, d in v["eps_detail"].items()}
        for p in f["prints"]:
            if p.get("fy_actual", {}).get("eps_source") and str(p["fy"]) == y:
                p["fy_actual"]["eps_normalized"] += 0.5
    return fn


def bump_vintage(v):
    y = max(v["eps_normalized"])
    v["eps_normalized"][y] = round(v["eps_normalized"][y] + 0.1, 4)
    v["eps_detail"][y]["printed"] = v["eps_normalized"][y] * v["eps_detail"][y]["divided_by"]
    v["revenue_usd_b"][y] += 0.5


KINDS = {"print": ("prints", lambda x: f"{x['quarter']} print, sales +10%", bump_print),
         "text": ("prints", lambda x: f"{x['quarter']} print, sentence on markets", lambda x: x.update(outlook="CTRL")),
         "guide": ("guides", lambda x: f"{x['doc']}, sales outlook +5 points (or its text)", bump_guide),
         "ni": ("guides", lambda x: f"{x['doc']}, net income outlook +$100M", bump_ni),
         "vintage": ("history_vintages", lambda x: f"{x['fy_label']} vintage, last year's EPS and revenue up", bump_vintage),
         "void": ("guides", lambda x: f"{x['doc']}, the withdrawal taken out", lambda x: x.update(fy=1900)),
         "dividend": ("dividends", lambda x: f"dividend of {x['published']}", lambda x: x.update(quarterly=9.99)),
         "fy": ("prints", lambda x: f"{x['quarter']} full-year EPS +0.10", lambda x: x["fy_actual"].update(eps_normalized=x["fy_actual"]["eps_normalized"] + 0.1)),
         "note": ("notes", lambda x: f"note of {x['published']}", lambda x: x.update(quote="CTRL"))}
CS = [(k, i) for k, (key, _, _) in KINDS.items() for i, x in enumerate(facts0.get(key, [])) if a.frm <= x["published"] <= a.to and (k != "fy" or "fy_actual" in x) and (k != "void" or x.get("withdrawn")) and (k != "ni" or x.get("ni_m"))]


CO = {y: facts0["sources"][d["source"]]["published"] for v in facts0["history_vintages"] for y, d in v["eps_detail"].items() if d["basis"] != "GAAP"}
CS += [("company", y) for y in sorted(CO)]


def control(c):
    if c[0] == "company":
        f = copy.deepcopy(facts0)
        bump_company(c[1])(f)
        return f"the company's {c[1]} EPS without one-offs +0.50", CO[c[1]], build_all(f)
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
