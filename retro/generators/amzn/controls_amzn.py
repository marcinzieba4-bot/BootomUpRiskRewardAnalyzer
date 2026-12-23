#!/usr/bin/env python3
"""Controls for the AMZN series (in memory; nothing in the archive changes): alter one value of each dated fact, rebuild every weekly date of
the range, and require that no model dated before the fact's publication changes; report whether the first weekly date on or after it
changes (a fact that changes nothing is 'inert'). Four processes.

    python3 retro/generators/amzn/controls_amzn.py [--start 2008-01-01] [--end 2009-12-31]
    python3 retro/generators/amzn/controls_amzn.py --start 2010-01-04 --end 2013-12-31 --from 2010-01-01
    python3 retro/generators/amzn/controls_amzn.py --start 2014-01-06 --end 2017-12-31 --from 2014-01-01
    python3 retro/generators/amzn/controls_amzn.py --start 2018-01-01 --end 2021-12-31 --from 2018-01-01
    python3 retro/generators/amzn/controls_amzn.py --start 2022-01-03 --end 2026-12-18 --from 2022-01-01

Each print's net sales are raised 10% with every derived field re-derived, each Q4 print's full-year EPS by $0.10, each vintage's last-year
EPS by $0.01 and revenue by $0.5B, each quarter guide by 5% (its growth re-derived) and each full-year guide by 5%. A Q4 print whose year is
excluded has its operating margin raised by a point, an excluded year's note and a vintage's words on each live theme are
replaced, and a guide's stated currency effect is raised by 100bp. A split inside the range is
halved (its control counts from its effective date). The price data and the sheet on the new share basis are read once per control, and the unaltered
models must equal the archive's. --from and --end
bound the publication dates of the facts altered.
"""
import argparse
import contextlib
import copy
import io
import json
import multiprocessing
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
import build_amzn as B  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--start", default="2008-01-01")
ap.add_argument("--end", default="2009-12-31")
ap.add_argument("--from", dest="since", default="")
a = ap.parse_args()
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
dates = B.weekly_dates(a.start, a.end, sorted(raw), facts0["prints"])


_chart, _basis = B.retro_tool.chart(B.SYMBOL), B.on_basis
B.retro_tool.chart = lambda symbol: _chart          # one read of the price data for all builds of a process


def build_all(f):
    out, seen = tempfile.mkdtemp(), {}

    def once(facts, as_of):          # with every split in force, the whole sheet on that basis, computed once (build selects by date and never writes to it)
        if any(s["effective"] > as_of for s in facts["splits"]):
            return _basis(facts, as_of)
        if "all" not in seen:
            seen["all"] = _basis(facts, "9999-12-31")
        return seen["all"]
    B.on_basis = once
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            for d in dates:
                B.build(d, f, raw, spx, engine, out)
        return {d: open(os.path.join(out, d, "model.py"), encoding="utf-8").read() for d in dates}
    finally:
        shutil.rmtree(out, ignore_errors=True)


def bump_print(p):
    r = p["raw"]
    r["sales_m"] = round(r["sales_m"] * 1.1, 3)
    r1 = lambda x: round(x + 0.0, 1)
    pct = lambda k, k0: (r[k] / r[k0] - 1) * 100
    gm, gm0 = r["gross_profit_m"] / r["sales_m"] * 100, r["gross_profit_prior_m"] / r["sales_prior_m"] * 100
    om, om0 = r["op_income_m"] / r["sales_m"] * 100, r["op_income_prior_m"] / r["sales_prior_m"] * 100
    s = pct("sales_m", "sales_prior_m")
    p.update(sales_b=round(r["sales_m"] / 1000, 4), sales_pct=r1(s), seq_pct=r1(pct("sales_m", "sales_prev_q_m")), gross_margin=round(gm + 0.0, 2),
             gross_margin_bp=r1((gm - gm0) * 100), opex_gap_pp=r1(pct("opex_m", "opex_prior_m") - s),
             inventory_gap_pp=r1(pct("inventories_m", "inventories_prior_m") - s), op_margin=round(om + 0.0, 2), op_margin_bp=r1((om - om0) * 100))


def lc(g, step=0):      # a guide with a stated currency effect: its growth without it, re-derived
    if g.get("fx_bp") is not None:
        g["fx_bp"] += step
        g["yoy_lc_pct"] = [round((x / g["prior_sales_m"] - 1) * 100 - g["fx_bp"] / 100 + 0.0, 1) for x in g["level_m"]]


def alter(kind, i):
    f = copy.deepcopy(facts0)
    if kind == "print":
        bump_print(f["prints"][i])
    elif kind == "fy":
        x = f["prints"][i]["fy_actual"]
        x.update({"eps_normalized": x["eps_normalized"] + 0.10} if x["eps_normalized"] is not None else {"op_margin": x["op_margin"] + 1})
    elif kind == "excluded":
        v = f["history_vintages"][i]
        v["eps_excluded"] = {y: "CONTROL" for y in v["eps_excluded"]}
    elif kind.endswith(("_quote", "_note")):
        f["history_vintages"][i][kind] = "CONTROL"
    elif kind == "split":
        f["splits"][i]["ratio"] /= 2
    elif kind == "fx":
        lc(f["guides"][i], 100)
    elif kind == "vintage":
        v = f["history_vintages"][i]
        y = max(v["eps_normalized"])
        v["eps_normalized"][y] += 0.01
        v["revenue_usd_b"][y] += 0.5
    elif kind == "guide":
        g = f["guides"][i]
        if g.get("level_stated"):
            g["level_m"] = [round(x * 1.05, 3) for x in g["level_m"]]
            g["yoy_pct"] = [round((x / g["prior_sales_m"] - 1) * 100 + 0.0, 1) for x in g["level_m"]]
            lc(g)
        else:
            g["rev_guide_usd_b"] = [round(x * 1.05, 4) for x in g["rev_guide_usd_b"]]
    return f


CS = [("none", 0, "", "")]
for i, p in enumerate(facts0["prints"]):
    CS.append(("print", i, f"{p['quarter']} print, net sales +10%", p["published"]))
    if p.get("fy_actual"):
        CS.append(("fy", i, f"{p['quarter']} print, full-year EPS +$0.10", p["published"]))
for i, v in enumerate(facts0["history_vintages"]):
    CS.append(("vintage", i, f"{v['fy_label']} vintage, last-year EPS and revenue", v["published"]))
for i, g in enumerate(facts0["guides"]):
    CS.append(("guide", i, f"{g.get('quarter') or 'FY' + str(g['fy'])} guide ({g['doc']}), +5%", g["published"]))
for i, v in enumerate(facts0["history_vintages"]):
    if v["eps_excluded"]:
        CS.append(("excluded", i, f"{v['fy_label']} vintage, the excluded year's note", v["published"]))
    for q, th in (("cloud_quote", "CLOUD"), ("ecommerce_quote", "ECOMMERCE"), ("streaming_quote", "STREAMING"), ("energy_quote", "ENERGY_TRANSITION"),
                  ("ev_note", "EV"), ("crypto_quote", "CRYPTO"), ("stores_note", "ECOMMERCE"),
                  ("energy_note", "ENERGY_TRANSITION"), ("genai_note", "GENAI"), ("glp1_note", "GLP1")):
        if v.get(q):
            CS.append((q, i, f"{v['fy_label']} vintage, {th} words ({q})", max(v["published"], B.TAXO["themes"][th]["live_from"])))
for i, g in enumerate(facts0["guides"]):
    if g.get("fx_bp") is not None:
        CS.append(("fx", i, f"{g['quarter']} guide ({g['doc']}), currency effect +100bp", g["published"]))
for i, x in enumerate(facts0["splits"]):
    CS.append(("split", i, f"{x['label']} split, ratio halved", x["effective"]))
CS = [c for c in CS if not c[3] or a.since <= c[3] <= a.end]


def run(c):
    return build_all(alter(c[0], c[1]))


if __name__ == "__main__":
    with multiprocessing.Pool(4) as pool:
        res = pool.map(run, CS, chunksize=1)
    base, bad, live = res[0], 0, 0
    for d in dates:
        assert open(os.path.join(B.OUT, d, "model.py"), encoding="utf-8").read() == base[d], (d, "the unaltered model differs from the archive's")
    for (_, _, name, pub), r in zip(CS[1:], res[1:]):
        ch = [d for d in dates if r[d] != base[d]]
        early = [d for d in ch if d < pub]
        first = min((d for d in dates if d >= pub), default=None)
        bad += bool(early)
        live += bool(ch)
        print(f"{name} (published {pub}): {len(ch)} dates change, {ch[0] if ch else '-'} .. {ch[-1] if ch else '-'}; before publication {len(early)}; "
              f"first weekly date on/after it {first} {'changes' if first in ch else 'unchanged'}")
    n = len(CS) - 1
    print(f"AMZN {len(dates)} dates, {n} controls: {live} change dates on or after their publication, {n - live} inert, {bad} change an earlier date")
    sys.exit(1 if bad else 0)
