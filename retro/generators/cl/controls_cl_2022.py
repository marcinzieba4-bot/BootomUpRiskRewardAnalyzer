#!/usr/bin/env python3
"""Controls for CL 2022-2026 (in memory; nothing on disk changes): alter one value of each fact dated 2022-2026, rebuild the weekly dates
from ten weeks before its publication and every eighth earlier one (firewall.py rebuilds them all), and require that no model dated before the fact's publication
changes; report whether the first weekly date on or after it changes (a fact that changes nothing is 'inert').

    python3 retro/generators/cl/controls_cl_2022.py [--from 2022-01-01] [--to 2026-12-18] [--start 2008-01-01] [--end 2026-12-18] [--jobs 4]

The encodings of controls_cl_2018.py, with the GENAI and GLP1 readings and the two recast vintages. A year's EPS that a growth range is measured
on moves with the range's own base (2021's for the 2022 range, 2023's for the 2024 ones, 2025's for the 2026 one).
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
import build_cl as B  # noqa: E402

B.retro_tool.chart = functools.lru_cache(None)(B.retro_tool.chart)          # read once per process
B.retro_tool.load_taxonomy = functools.lru_cache(None)(B.retro_tool.load_taxonomy)

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--from", dest="frm", default="2022-01-01")
ap.add_argument("--to", default="2026-12-18")
ap.add_argument("--start", default="2008-01-01")
ap.add_argument("--end", default="2026-12-18")
ap.add_argument("--jobs", type=int, default=4)
a = ap.parse_args()
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
dates = B.weekly_dates(a.start, a.end, sorted(raw), facts0["prints"])
EIGHTH = set(dates[::8])


def near(pub):
    """The dates one control rebuilds."""
    lo = (B.dt.date.fromisoformat(pub) - B.dt.timedelta(days=70)).isoformat()
    return [d for d in dates if d >= lo or d in EIGHTH]


def build_all(f, dates):
    tmp = tempfile.mkdtemp()
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            for d in dates:
                B.build(d, f, raw, spx, engine, tmp)
        return {d: open(os.path.join(tmp, d, "model.py"), encoding="utf-8").read() for d in dates}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def bump_print(p):
    """Net sales and the quarter's EPS +10%, volume +1 point, every derived field re-derived as check_print does."""
    r = p["raw"]
    r["rev_m"], r["ex_rev_m"], r["eps_q"] = round(r["rev_m"] * 1.1, 6), round(r["ex_rev_m"] * 1.1, 6), round(r["eps_q"] * 1.1, 6)
    r["volume_pct"], r["organic_stated"] = r["volume_pct"] + 1, None
    if "organic_volume_pct" in r:
        r["organic_volume_pct"] = p["organic_volume_pct"] = r["organic_volume_pct"] + 1
    mg = lambda a_, b_: round(a_ / b_ * 100, 2)
    m, m0 = mg(r["ex_oi_m"], r["ex_rev_m"]), mg(r["ex_oi_prior_m"], r["ex_rev_prior_m"])
    g, g0 = mg(r["ex_rev_m"] - r["ex_cogs_m"], r["ex_rev_m"]), mg(r["ex_rev_prior_m"] - r["ex_cogs_prior_m"], r["ex_rev_prior_m"])
    pct = lambda a_, b: round((b / a_ - 1) * 100 + 0.0, 1)
    p.update(sales_b=round(r["rev_m"] / 1000, 4), sales_pct=pct(r["rev_prior_m"], r["rev_m"]), volume_pct=r["volume_pct"],
             organic_pct=round(r.get("organic_volume_pct", r["volume_pct"]) + r["price_pct"], 1), op_margin=m, op_margin_bp=round((m - m0) * 100 + 0.0, 1), gross_margin=g,
             gross_margin_bp=round((g - g0) * 100 + 0.0, 1), eps_q=r["eps_q"], eps_pct=pct(r["eps_q_prior"], r["eps_q"]))


def rebase(f, y):
    """The growth ranges measured on year y's EPS follow it: 2017's and 2019's, in the vintages altered below."""
    for g in f["guides"]:
        if "eps_growth" in g and g["fy"] == int(y) + 1:
            g["growth_base"] = round(g["growth_base"] + 0.01, 4)
            g["eps_guide"] = [round(g["growth_base"] * (1 + x / 100), 4) for x in g["eps_growth"]]


inside = lambda x: a.frm <= x["published"] <= a.to
cs = []
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        cs.append((f"{p['quarter']} print, net sales and EPS +10%, volume +1 point", p["published"], lambda f, i=i: bump_print(f["prints"][i])))
        if "fy_actual" in p:
            fa = lambda f, i=i: f["prints"][i]["fy_actual"]
            cs.append((f"{p['quarter']} print, full-year EPS +0.01", p["published"], lambda f, fa=fa: fa(f).update(eps_normalized=fa(f)["eps_normalized"] + 0.01)))
            if "prior_eps" in p["fy_actual"]:
                cs.append((f"{p['quarter']} print, the restated year's EPS +0.01", p["published"],
                           lambda f, fa=fa: fa(f)["prior_eps"].update(eps=fa(f)["prior_eps"]["eps"] + 0.01)))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y = max(v["eps_normalized"])

        def bump_vintage(f, i=i, y=y):
            w = f["history_vintages"][i]
            w["eps_normalized"][y] = round(w["eps_normalized"][y] + 0.01, 4)
            w["revenue_usd_b"][y] += 0.5
            for q in f["prints"]:                    # a Q4 print's restatement names the figure it replaces
                pe = q.get("fy_actual", {}).get("prior_eps")
                if pe and str(pe["fy"]) == y:
                    pe["was"] = w["eps_normalized"][y]
            for r in f["history_vintages"]:          # a recast of the same 10-K carries the same EPS and sales
                if r.get("annual_published") == w["published"]:
                    r["eps_normalized"][y], r["revenue_usd_b"][y] = w["eps_normalized"][y], w["revenue_usd_b"][y]
            rebase(f, y)                             # the range of the vintage's own guided year is measured on this EPS
        if "annual_published" not in v:
            cs.append((f"{v['fy_label']} vintage of {v['published']}, its {y} EPS +0.01 and revenue +0.5", v["published"], bump_vintage))
        cs.append((f"{v['fy_label']} vintage of {v['published']}, its first segment +1.0", v["published"],
                   lambda f, i=i: f["history_vintages"][i]["groups"][0].__setitem__(1, f["history_vintages"][i]["groups"][0][1] + 1.0)))
        if "annual_published" not in v and "theme_reads" in v:
            cs.append((f"{v['fy_label']} vintage of {v['published']}, its ECOMMERCE reading", v["published"],
                       lambda f, i=i: f["history_vintages"][i]["theme_reads"].update(ECOMMERCE="ALTERED")))
            cs.append((f"{v['fy_label']} vintage of {v['published']}, its EV and CRYPTO readings (live from 2020)", v["published"],
                       lambda f, i=i: f["history_vintages"][i]["theme_reads"].update(EV="ALTERED", CRYPTO="ALTERED")))
            cs.append((f"{v['fy_label']} vintage of {v['published']}, its GENAI and GLP1 readings (live from 2022-11-30 and 2023-08-08)", v["published"],
                       lambda f, i=i: f["history_vintages"][i]["theme_reads"].update(GENAI="ALTERED", GLP1="ALTERED")))
for i, g in enumerate(facts0["guides"]):
    if inside(g):
        k = "eps_words" if "eps_words" in g else "gm_words"
        cs.append((f"FY{g['fy']} words of {g['published']} ({g['doc']})", g["published"], lambda f, i=i, k=k: f["guides"][i].update({k: "ALTERED"})))
        if "eps_growth" in g:
            cs.append((f"FY{g['fy']} EPS growth range of {g['published']} ({g['doc']}) +1 point", g["published"],
                       lambda f, i=i: f["guides"][i].update(eps_growth=[x + 1 for x in f["guides"][i]["eps_growth"]],
                                                            eps_guide=[round(f["guides"][i]["growth_base"] * (1 + (x + 1) / 100), 4)
                                                                       for x in f["guides"][i]["eps_growth"]])))
        for key in ("organic_guide", "sales_guide"):
            if key in g:
                cs.append((f"FY{g['fy']} {key} of {g['published']} ({g['doc']}) +1 point", g["published"],
                           lambda f, i=i, key=key: f["guides"][i].update({key: [x + 1 for x in f["guides"][i][key]]})))
        if g.get("withdrawn"):
            cs.append((f"FY{g['fy']} withdrawal of {g['published']} ({g['doc']}) removed", g["published"], lambda f, i=i: f["guides"][i].pop("withdrawn")))
for i, d_ in enumerate(facts0["dividends"]):
    if inside(d_):
        cs.append((f"dividend of {d_['published']} +$0.10 a quarter", d_["published"],
                   lambda f, i=i: f["dividends"][i].update(quarterly=f["dividends"][i]["quarterly"] + 0.1)))


def one(k):
    """Control k (or the unchanged base for None): the dates whose model differs from the base."""
    f = copy.deepcopy(facts0)
    if k is None:
        return build_all(f, dates)
    cs[k][2](f)
    ds = near(cs[k][1])
    r = build_all(f, ds)
    return [d for d in ds if r[d] != BASE[d]]


def init(b):
    global BASE
    BASE = b


base = one(None)
bad = live = 0
with Pool(a.jobs, initializer=init, initargs=(base,)) as pool:
    for (name, pub, _), ch in zip(cs, pool.imap(one, range(len(cs)))):
        early = [d for d in ch if d < pub]
        first = min((d for d in dates if d >= pub), default=None)
        bad += bool(early)
        live += bool(ch)
        print(f"{name} (published {pub}): {len(ch)} dates change, first {ch[0] if ch else '-'}, last {ch[-1] if ch else '-'}; "
              f"before publication {len(early)}; first weekly date on/after it {first} {'changes' if first in ch else 'unchanged'}", flush=True)
print(f"CL {len(dates)} dates (each control from ten weeks before its fact, and every eighth earlier one), {len(cs)} controls: {live} change dates on or after their publication, {len(cs) - live} inert, "
      f"{bad} change an earlier date")
sys.exit(1 if bad else 0)
