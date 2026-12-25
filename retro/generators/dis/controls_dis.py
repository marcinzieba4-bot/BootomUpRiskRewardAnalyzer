#!/usr/bin/env python3
"""Controls for the DIS series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date of the
range, and require that no model dated before the fact's publication changes; report how many dates on or after it change ('inert': none).

    python3 retro/generators/dis/controls_dis.py [--start 2008-01-01] [--end 2009-12-31] [--from 2007-07-01] [--to 2009-12-31]

A print's control raises total and Media Networks revenue by a tenth of the total (the rates re-derived, as the builder checks them), its text
control changes the quoted sentence, another the sentence on subscribers; full-year actuals raise EPS $0.10; the restatement raises its year's EPS; each vintage's last-year EPS and
revenue are raised; each reading of STREAMING is replaced; each dividend becomes $9.99. Four processes, under a minute.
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
import build_dis as B  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--from", dest="frm", default="2007-07-01")
ap.add_argument("--to", default="2009-12-31")
ap.add_argument("--start", default="2008-01-01")
ap.add_argument("--end", default="2009-12-31")
ap.add_argument("--kinds", nargs="*", help="only these kinds of control (default: all)")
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
    r["media_m"] += add
    r["rev_m"] += add
    m = lambda x, y: x / y * 100
    p.update(sales_b=round(r["rev_m"] / 1000, 4), sales_pct=B.pct(r["rev_prior_m"], r["rev_m"]), media_pct=B.pct(r["media_prior_m"], r["media_m"]))
    for k, c in (("seg", 0), ("op", 1)):
        a_, b_ = m(r["seg_m"] - c * r["corp_m"], r["rev_m"]), m(r["seg_prior_m"] - c * r["corp_prior_m"], r["rev_prior_m"])
        p.update({k + "_margin": round(a_, 2), k + "_margin_bp": round((a_ - b_) * 100 + 0.0, 1)})


def bump_name(p):
    p["lines"] = {**p["lines"], "parks": "CTRL"}


def bump_excluded(p):
    p["fy_actual"]["excluded_note"] = "CTRL"


def bump_restated(p):
    p["restates"][max(p["restates"])]["eps_normalized"] += 0.5


def bump_fy(p):
    p["fy_actual"]["eps_normalized"] += 0.1
    if "basis_note" in p["fy_actual"]:               # a year as reported: the two are one figure
        p["fy_actual"]["eps_reported"] = p["fy_actual"]["eps_normalized"]


def bump_vintage(v):
    y = max(v["eps_normalized"])
    v["eps_normalized"][y] = round(v["eps_normalized"][y] + 0.1, 4)
    v["eps_detail"][y].update(printed=v["eps_normalized"][y], source="CTRL", basis="CTRL")
    v["revenue_usd_b"][y] += 0.5


KINDS = {"print": ("prints", lambda x: f"{x['quarter']} print, revenue +10%", bump_print),
         "text": ("prints", lambda x: f"{x['quarter']} print, quoted sentence", lambda x: x.update(outlook="CTRL")),
         "subs": ("prints", lambda x: f"{x['quarter']} print, sentence on subscribers", lambda x: x.update(subscribers_quote="CTRL")),
         "theme": ("history_vintages", lambda x: f"{x['fy_label']} vintage, STREAMING reading", lambda x: x["theme_readings"].update(STREAMING={"trend": "CTRL", "own": "CTRL"})),
         "vintage": ("history_vintages", lambda x: f"{x['fy_label']} vintage, last year's EPS and revenue up", bump_vintage),
         "restated": ("prints", lambda x: f"{x['quarter']} print, a restated year's figure up", bump_restated),
         "dividend": ("dividends", lambda x: f"dividend of {x['published']}", lambda x: x.update(annual=9.99)),
         "lines": ("prints", lambda x: f"{x['quarter']} print, the parks line's name", bump_name),
         "excluded": ("prints", lambda x: f"{x['quarter']} print, the excluded year's reason", bump_excluded),
         "fy": ("prints", lambda x: f"{x['quarter']} full-year EPS +0.10", bump_fy)}
CS = [(k, i) for k, (key, _, _) in KINDS.items() for i, x in enumerate(facts0.get(key, [])) if a.frm <= x["published"] <= a.to and (k != "fy" or x.get("fy_actual", {}).get("eps_normalized")) and (k != "lines" or "lines" in x) and (k != "excluded" or "excluded_note" in x.get("fy_actual", {})) and (k != "restated" or "restates" in x)
      and (k != "subs" or "subscribers_quote" in x) and (k != "theme" or "STREAMING" in x.get("theme_readings", {})) and (not a.kinds or k in a.kinds)]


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
