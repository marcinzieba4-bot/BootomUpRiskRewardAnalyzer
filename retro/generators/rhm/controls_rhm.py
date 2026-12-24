#!/usr/bin/env python3
"""Controls for the RHM series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date of
the range, and require that no model dated before the fact's publication changes; report whether the first weekly date on or after it
does (a fact that changes nothing is 'inert').

    python3 retro/generators/rhm/controls_rhm.py [--from 2006-01-01] [--to 2009-12-31] [--start 2008-01-01] [--end 2009-12-31]

Each print's EBT and each sector's EBIT are raised EUR 100M and its Defence backlog EUR 500M (margins and growth re-derived); each vintage's last-year
EPS is raised 0.01 and its dividend set to 9.99; each outlook's words are replaced; the 2007 sales figure is raised EUR 5 billion; each event's text is
replaced. For 2010-2013: --from 2010-01-01 --to 2013-12-31 --start 2010-01-04 --end 2013-12-31; for 2014-2017: --from 2014-01-01 --to 2017-12-31
--start 2014-01-06 --end 2017-12-31; for 2018-2021: --from 2018-01-01 --to 2021-12-31 --start 2018-01-01 --end 2021-12-31; for 2022-2026:
--from 2022-01-01 --to 2026-12-18 --start 2022-01-03 --end 2026-12-18. PART=k/n runs every nth control.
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
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
import build_rhm as B  # noqa: E402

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
tmp = tempfile.mkdtemp()


def build_all(f):
    out = os.path.join(tmp, "m")
    with contextlib.redirect_stdout(io.StringIO()):
        for d in dates:
            B.build(d, f, raw, spx, engine, out)
    res = {d: open(os.path.join(out, d, "model.py"), encoding="utf-8").read() for d in dates}
    shutil.rmtree(out)
    return res


def rederive(p):
    r = p["raw"]
    g = lambda x: round(((x[0] / x[1] - 1) if x[1] > 0 else (x[0] - x[1]) / abs(x[1])) * 100 + 0.0, 1)
    m = lambda k: [r[k][i] / r["sales_m"][i] * 100 for i in (0, 1)]
    if r["ebt_m"] is None:                             # (2018-2021) a release without EBT or sector EBIT
        p.update(bl_pct=g(r["backlog_m"]))
        return
    e, t = m("ebit_m"), m("ebt_m")
    p.update(df_pct=g(r["df_ebit_m"]), au_pct=g(r["au_ebit_m"]) if r["au_ebit_m"] else None, bl_pct=g(r["backlog_m"]), ebit_margin=round(e[0], 2),
             ebit_margin_bp=round((e[0] - e[1]) * 100, 1), pretax_margin=round(t[0], 2), pretax_margin_bp=round((t[0] - t[1]) * 100, 1))


def bump(p, *keys):
    for k in keys:
        p["raw"][k][0] += 100.0
        p["raw"]["period"][k][0] += 100.0
    rederive(p)


def backlog(p):
    p["raw"]["backlog_m"][0] += 500.0
    rederive(p)


def sales_figure(g):
    v = [h for h in facts0["history_vintages"] if h["published"] <= g["published"]][-1]["revenue_eur_b"]
    b = g.get("sales_base_b", v[max(v)])                # (2018-2021) a pro forma base of the outlook's own
    g["sales_b"] += 5.0
    g["sales_growth"] = round((g["sales_b"] / b - 1) * 100, 1)
    if "sales_range_b" in g:
        g["sales_range_b"] = [x + 5.0 for x in g["sales_range_b"]]
        g["sales_growth_range"] = [round((x / b - 1) * 100, 1) for x in g["sales_range_b"]]
    if "sales_growth_stated" in g:                     # (2014-2017) an outlook stated as growth moves with the sales it implies
        g["sales_growth_stated"] = g.get("sales_growth_range") or [g["sales_growth"]] * 2


p_eps = lambda p: p["fy_actual"]["eps_normalized"] + 0.01
g_m = lambda g: g["op_margin"] + 2.0
inside = lambda x: a.frm <= x["published"] <= a.to
cs = []
for i, p in enumerate(facts0["prints"]):
    if inside(p) and "fy_actual" in p:                 # (2018-2021) a release before the annual report
        cs.append((f"{p['quarter']} release, its full-year EPS +0.01", p["published"], lambda f, i=i: f["prints"][i]["fy_actual"].update(eps_normalized=p_eps(f["prints"][i]))))
        cs.append((f"{p['quarter']} release, Defence backlog +500", p["published"], lambda f, i=i: backlog(f["prints"][i])))
    elif inside(p):
        for name, fn in (x for x in (("EBT +100", lambda p: bump(p, "ebt_m")), ("Defence and group EBIT +100", lambda p: bump(p, "df_ebit_m", "ebit_m")),
                         ("Automotive and group EBIT +100", lambda p: bump(p, "au_ebit_m", "ebit_m")), ("Defence backlog +500", backlog)) if p["raw"]["au_ebit_m"] or not x[0].startswith("Automotive")):      # (2022-2026) no Automotive figure
            cs.append((f"{p['quarter']} print, {name}", p["published"], lambda f, i=i, fn=fn: fn(f["prints"][i])))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y = max(v["eps_normalized"])
        cs.append((f"{v['fy_label']} vintage, its {y} EPS +0.01", v["published"], lambda f, i=i, y=y: f["history_vintages"][i][
            "eps_normalized"].update({y: f["history_vintages"][i]["eps_normalized"][y] + 0.01})))
        cs.append((f"{v['fy_label']} vintage, dividend 9.99", v["published"], lambda f, i=i: f["history_vintages"][i].update(dividend_annual=9.99)))
for i, g in enumerate(facts0["guides"]):
    if inside(g):
        cs.append((f"FY{g['fy']} outlook ({g['doc']}), words replaced", g["published"],
                   lambda f, i=i: f["guides"][i].update(words="CONTROL", doc="CONTROL")))
        if "sales_growth" in g:
            cs.append((f"FY{g['fy']} sales figure ({g['doc']}), +5 billion", g["published"], lambda f, i=i: sales_figure(f["guides"][i])))
        if "op_margin" in g:
            cs.append((f"FY{g['fy']} operating margin ({g['doc']}), +2 points", g["published"], lambda f, i=i: f["guides"][i].update(op_margin=g_m(f["guides"][i]))))
        if "withdrawn" in g:                           # (2018-2021)
            cs.append((f"FY{g['fy']} outlook ({g['doc']}), its withdrawal removed", g["published"], lambda f, i=i: f["guides"][i].pop("withdrawn")))
        if "op_margin_base" in g:
            cs.append((f"FY{g['fy']} pro forma margin ({g['doc']}), +1 point", g["published"], lambda f, i=i, b=g["op_margin_base"]: f["guides"][i].update(op_margin_base=round(b + 1.0, 1))))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v) and "ev_watch" in v:                  # (2018-2021)
        cs.append((f"{v['fy_label']} vintage, its EV words", v["published"], lambda f, i=i: f["history_vintages"][i]["ev_watch"].update(quote="CONTROL")))
    if inside(v) and "operating_margin" in v:
        cs.append((f"{v['fy_label']} vintage, every operating margin +1 point", v["published"], lambda f, i=i: f["history_vintages"][i]["operating_margin"].update(
            by_year={y: x + 1.0 for y, x in f["history_vintages"][i]["operating_margin"]["by_year"].items()})))
for i, x in enumerate(facts0["capital_events"]):
    if inside(x):
        cs.append((f"capital event of {x['published']}, text replaced", x["published"], lambda f, i=i: f["capital_events"][i].update(text="CONTROL")))
for i, x in enumerate(facts0.get("strategy_events", [])):
    if inside(x):
        cs.append((f"strategy event of {x['published']}, text replaced", x["published"], lambda f, i=i: f["strategy_events"][i].update(text="CONTROL")))
PART = [int(x) for x in os.environ.get("PART", "0/1").split("/")]
cs = cs[PART[0]::PART[1]]
try:
    base = build_all(facts0)
    # no control alters a price: the base build has checked the price basis of every date and read the chart, so the rebuilds skip both
    B.check_price_basis = lambda *a_: None
    chart = B.retro_tool.chart(B.SYMBOL)
    B.retro_tool.chart = lambda symbol: chart if symbol == B.SYMBOL else sys.exit(symbol)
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
print(f"RHM {len(dates)} dates, {len(cs)} controls: {live} change dates on or after their publication, {len(cs) - live} inert, "
      f"{bad} change an earlier date")
sys.exit(1 if bad else 0)
