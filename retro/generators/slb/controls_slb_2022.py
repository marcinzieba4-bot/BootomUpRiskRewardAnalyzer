#!/usr/bin/env python3
"""Controls for SLB 2022-2026 (in memory; nothing on disk changes): alter one value of each fact dated from --start to --end (2022-01-01 to 2026-12-18
unless given), rebuild every weekly date from half a year before --start to --end, and require that no model dated before the fact's publication changes and that the first weekly date on or after it
does. 'late': the first change comes later ('inert': none), listed for reading.

    python3 retro/generators/slb/controls_slb_2022.py [--start 2024-01-01] [--end 2024-12-31]

The kinds of controls_slb_2018.py, the change of name and the bounds shown as setting nothing. A print's control raises total and
Oilfield Services revenue 10%, the rates re-derived as the builder checks them.
"""
import argparse
import contextlib
import datetime as dt
import copy
import io
import json
import os
import shutil
import sys
import tempfile
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
import build_slb as B  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--start", default="2022-01-01")
ap.add_argument("--end", default="2026-12-18")
a_ = ap.parse_args()
FRM, TO = a_.start, a_.end
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
dates = B.weekly_dates((dt.date.fromisoformat(FRM) - dt.timedelta(days=184)).isoformat(), TO, sorted(raw), facts0["prints"])


def build_all(f, ds=dates):
    out = tempfile.mkdtemp()
    with contextlib.redirect_stdout(io.StringIO()):
        for d in ds:
            B.build(d, f, raw, spx, engine, out)
    res = {d: open(os.path.join(out, d, "model.py"), encoding="utf-8").read() for d in ds}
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
    ago = r["intl_prior_m"] if "intl_prior_m" in r else r["ofs_prior_m"] - r["na_m"] / (1 + r["na_yoy_pct"] / 100)
    p.update(sales_b=round(r["rev_m"] / 1000, 4), sales_pct=B.pct(r["rev_prior_m"], r["rev_m"]), intl_pct=B.whole(((r["ofs_m"] - r["na_m"]) / ago - 1) * 100),
             gross_margin=round(gm("_m") * 100, 2), gross_margin_bp=round((gm("_m") - gm("_prior_m")) * 1e4 + 0.0, 1),
             ofs_margin=round(m("ofs_inc", "ofs", "_m") * 100, 2), ofs_margin_bp=d("ofs_inc", "ofs"),
             pretax_margin=round(m("ptx", "rev", "_m") * 100, 2), pretax_margin_bp=d("ptx", "rev"))


def bump_vintage(v):
    y = max(v["eps_normalized"])
    v["eps_normalized"][y] = round(v["eps_normalized"][y] + 0.1, 4)
    v["eps_detail"][y]["printed"] = v["eps_normalized"][y] * v["eps_detail"][y]["divided_by"]
    v["revenue_usd_b"][y] += 0.5


when = lambda x: x["published"]
P = lambda t: (lambda x: f"{x['quarter']} {t}")
KINDS = {"print": ("prints", P("print, revenue +10%"), bump_print, when, None),
         "text": ("prints", P("print, outlook sentence"), lambda x: x.update(outlook="CTRL"), when, None),
         "fy": ("prints", P("full-year EPS +0.10"), lambda x: x["fy_actual"].update(eps_normalized=x["fy_actual"]["eps_normalized"] + 0.1), when, "fy_actual"),
         "vintage": ("history_vintages", lambda x: f"{x['fy_label']} vintage, last year's EPS and revenue up", bump_vintage, when, None),
         "words": ("guides", lambda x: f"statement in words of {x['published']}", lambda x: x.update(display="CTRL"), when, None),
         "bound": ("prints", P("print, words on the bound"), lambda x: x.update(bound_note="CTRL"), when, "bound_note"),
         "name": ("company_names", lambda x: f"change of name of {x['published']}", lambda x: x.update(name="CTRL"), when, None),
         "dividend": ("dividends", lambda x: f"dividend of {x['published']}", lambda x: x.update(quarterly=9.99), when, None)}
CS = [(k, i) for k, (key, _, _, w, has) in KINDS.items() for i, x in enumerate(facts0[key])
      if FRM <= x["published"] <= TO and (has is None or has in x or has in x.get("fy_actual", {}))]


def control(c):
    if c is None:
        return build_all(facts0)
    key, name, fn, w, _ = KINDS[c[0]]
    f = copy.deepcopy(facts0)
    fn(f[key][c[1]])
    return name(facts0[key][c[1]]), w(facts0[key][c[1]]), build_all(f)


if __name__ == "__main__":
    bad = late = 0
    with Pool(os.cpu_count() or 1) as pool:
        jobs = pool.imap(control, [None] + CS)
        base = next(jobs)
        for name, published, res in jobs:
            ch = [d for d in dates if res[d] != base[d]]
            early, first = [d for d in ch if d < published], next(d for d in dates if d >= published)
            bad += bool(early)
            late += not ch or ch[0] != first
            print(f"{name:<52} {published}  changed {len(ch):>3}  {ch[0] + ' .. ' + ch[-1] if ch else 'inert'}{'  EARLIER DATES CHANGED: ' + str(early[:3]) if early else ''}"
                  f"{'' if ch and ch[0] == first else '  LATE'}")
    print(f"{len(CS)} controls: {bad} change an earlier date, {late} late or inert")
    sys.exit(bool(bad))
