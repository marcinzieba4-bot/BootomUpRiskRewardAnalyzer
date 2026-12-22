#!/usr/bin/env python3
"""Controls for the GILD series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date
of the range, and require that no model dated before the fact's publication changes; report whether the first weekly date on or
after it changes (a fact that changes nothing is 'inert').

    python3 retro/generators/gild/controls_gild.py [--from 2007-01-01] [--to 2009-12-31] [--start 2008-01-01] [--end 2009-12-31]

Each print's total revenues are raised by $10M (with every field derived from them) and its quarter EPS by $0.01; its U.S. antiviral
sales by $10M; each Q4 print's full-year EPS by $0.10; each vintage's last year's EPS and revenue, and its first year's EPS; from 2010
each product sales guide's ends by $100M and each restated year's EPS by $0.10; from 2014 each quarterly dividend rate by $0.10; from 2018
each GAAP EPS range's ends by $0.10 and each excluded full year put back at GAAP (its EPS alone changes nothing while it is out).
--part K/N runs every N-th control from the K-th (0-based), so that parts can run side by side.
"""
import argparse, contextlib, copy, io, json, os, shutil, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
RETRO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, RETRO)
import build_gild as B  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--from", dest="frm", default="2007-01-01")
ap.add_argument("--to", default="2009-12-31")
ap.add_argument("--start", default="2008-01-01")
ap.add_argument("--end", default="2009-12-31")
ap.add_argument("--part", default="0/1")
a = ap.parse_args()
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series("GILD"), B.load_series("^GSPC")
dates = B.weekly_dates(a.start, a.end, sorted(raw), facts0["prints"])
g = lambda x, y: round((x / y - 1) * 100, 1)


def revenue(p):
    r = p["raw"]
    r["rev_m"] = round(r["rev_m"] + 10, 3)
    m, m0 = r["pretax_m"] / r["rev_m"] * 100, r["pretax_prior_m"] / r["rev_prior_m"] * 100
    p.update(sales_b=round(r["rev_m"] / 1000, 3), sales_pct=g(r["rev_m"], r["rev_prior_m"]), lc_pct=g(r["rev_m"] - (r["fx_m"] or 0), r["rev_prior_m"]),
             pretax_margin=round(m, 2), pretax_margin_bp=round((m - m0) * 100, 1), eps_q=round(p["eps_q"] + 0.01, 2))


def us(p):
    p["raw"]["us_m"] = round(p["raw"]["us_m"] + 10, 3)
    p["us_pct"] = g(p["raw"]["us_m"], p["raw"]["us_prior_m"])


def bump(d, k, x):
    d[k] = round(d[k] + x, 6)


CS = [("base", "", lambda f: None)]
for i, p in enumerate(facts0["prints"]):
    if a.frm <= p["published"] <= a.to:
        CS.append((f"{p['quarter']} print, revenue +$10M and quarter EPS +$0.01", p["published"], lambda f, i=i: revenue(f["prints"][i])))
        CS.append((f"{p['quarter']} print, U.S. antiviral sales +$10M", p["published"], lambda f, i=i: us(f["prints"][i])))
        if "fy_actual" in p:
            CS.append((f"{p['quarter']} print, full-year EPS +$0.10", p["published"],
                       lambda f, i=i: bump(f["prints"][i]["fy_actual"], "eps_normalized", 0.10)))
for i, v in enumerate(facts0["history_vintages"]):
    if a.frm <= v["published"] <= a.to:
        y0, y1 = min(v["eps_normalized"], key=int), max(v["eps_normalized"], key=int)
        for what, k, y, x in ((f"{y1} EPS +$0.01", "eps_normalized", y1, 0.01), (f"{y1} revenue +$0.5B", "revenue_usd_b", y1, 0.5),
                              (f"{y0} EPS +$0.01", "eps_normalized", y0, 0.01)):
            CS.append((f"{v['fy_label']} vintage, {what}", v["published"], lambda f, i=i, k=k, y=y, x=x: bump(f["history_vintages"][i][k], y, x)))

for i, gd in enumerate(facts0["guides"]):              # (GILD 2010-2013) the product sales guides and a Q4 print's restated year
    if a.frm <= gd["published"] <= a.to:
        CS.append((f"FY{gd['fy'] % 100:02d} product sales guide of the {gd['doc']}, both ends +$100M", gd["published"],
                   lambda f, i=i: f["guides"][i].update(product_sales_guide_m=[x + 100 for x in f["guides"][i]["product_sales_guide_m"]])))
for i, p in enumerate(facts0["prints"]):
    for y in p.get("fy_actual", {}).get("restates", {}):
        if a.frm <= p["published"] <= a.to:
            CS.append((f"{p['quarter']} print, restated {y} EPS +$0.10", p["published"],
                       lambda f, i=i, y=y: bump(f["prints"][i]["fy_actual"]["restates"][y], "eps", 0.10)))

for i, d in enumerate(facts0["dividends"]):            # (GILD 2014-2017) the dividend rates
    if a.frm <= d["published"] <= a.to:
        CS.append((f"${d['quarterly']:.2f} quarterly dividend, +$0.10", d["published"], lambda f, i=i: bump(f["dividends"][i], "quarterly", 0.10)))
for i, gd in enumerate(facts0["guides"]):              # (GILD 2018-2021) the GAAP EPS ranges and the excluded full years
    if a.frm <= gd["published"] <= a.to and "eps_guide" in gd:
        CS.append((f"FY{gd['fy'] % 100:02d} GAAP EPS range of the {gd['doc']}, both ends +$0.10", gd["published"],
                   lambda f, i=i: f["guides"][i].update(eps_guide=[round(x + 0.1, 2) for x in f["guides"][i]["eps_guide"]])))
for i, p in enumerate(facts0["prints"]):
    if a.frm <= p["published"] <= a.to and p.get("fy_actual", {}).get("excluded"):
        CS.append((f"{p['quarter']} print, FY{p['fy'] % 100:02d} put back at GAAP", p["published"], lambda f, i=i: f["prints"][i]["fy_actual"].pop("excluded")))
_k, _n = map(int, a.part.split("/"))
CS = CS[:1] + CS[1:][_k::_n]


def build_all(n):
    f, out = copy.deepcopy(facts0), tempfile.mkdtemp()
    CS[n][2](f)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            for d in dates:
                B.build(d, f, raw, spx, engine, out)
        return {d: open(os.path.join(out, d, "model.py"), encoding="utf-8").read() for d in dates}
    finally:
        shutil.rmtree(out, ignore_errors=True)


if __name__ == "__main__":
    bad = live = 0
    with ProcessPoolExecutor(min(4, os.cpu_count() or 1)) as ex:
        for n, r in enumerate(ex.map(build_all, range(len(CS)))):
            if n == 0:
                base = r
                continue
            name, pub, _ = CS[n]
            ch = [d for d in dates if r[d] != base[d]]
            early = [d for d in ch if d < pub]
            first = min((d for d in dates if d >= pub), default=None)
            bad += bool(early)
            live += bool(ch)
            print(f"{name} (published {pub}): {len(ch)} dates change, first {ch[0] if ch else '-'}, last {ch[-1] if ch else '-'}; before "
                  f"publication {len(early)}; first weekly date on/after it {first} {'changes' if first in ch else 'unchanged'}", flush=True)
    print(f"GILD {len(dates)} dates, {len(CS) - 1} controls: {live} change dates on or after their publication, {len(CS) - 1 - live} inert, "
          f"{bad} change an earlier date")
    sys.exit(1 if bad else 0)
