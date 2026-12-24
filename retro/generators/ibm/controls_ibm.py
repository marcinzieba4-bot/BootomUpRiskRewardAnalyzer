#!/usr/bin/env python3
"""Controls for the IBM series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date
of the range, and require that no model dated before the fact's publication changes; report whether the first weekly date on or
after it changes (a fact that changes nothing is 'inert').

    python3 retro/generators/ibm/controls_ibm.py [--from 2007-06-01] [--to 2009-12-31] [--start 2008-01-01] [--end 2009-12-31]

The generic retro/tools/controls.py alters a print's eps_q alone, which build_ibm.py's check that every print matches its raw
figures refuses; here each print's revenues are raised 10% with every derived field re-derived (and a Q4 print's full-year EPS
+0.01), each vintage's last-year EPS and revenue are raised, each restatement's EPS +0.01, each EPS range and each 'at least' bound
raised by $0.10 (a growth range by one point, converted again), and each dividend set to $0.99 a quarter. (IBM 2018-2021) Each
withdrawal's and each revenue-words fact's quote gains a marker; the Kyndryl distribution is checked by the firewall's planted one.
(IBM 2022-2026) A Q4 print's excluded year gains a marker in its note; each revenue or margin guide ('guides') gains a marker in its
quote, a revenue growth range one point, a next-quarter range $0.1 billion and a margin step 100bp.
"""
import argparse
import contextlib
import copy
import io
import json
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
RETRO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, RETRO)
import build_ibm as B  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--from", dest="frm", default="2007-06-01")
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


def bump_print(p):
    if "fy_actual" in p:
        p["fy_actual"]["eps"] = round(p["fy_actual"]["eps"] + 0.01, 4)
        if "excluded_note" in p["fy_actual"]:      # (IBM 2022-2026) the excluded year's EPS is not in the history: its note
            p["fy_actual"]["excluded_note"] += " CONTROL"
    r = p["raw"]
    r["rev_m"] = round(r["rev_m"] * 1.1, 6)
    nd = 0 if float(r["rev_pct_stated"]).is_integer() else 1      # (IBM 2018-2021) a tenth of a percent from Q1 2019
    r["rev_pct_stated"] = round(r["rev_m"] / r["rev_prior_m"] * 100 - 100, nd) if nd else round(r["rev_m"] / r["rev_prior_m"] * 100 - 100)
    if p.get("cc_basis") == "reported":     # (IBM 2022-2026, Q2 2026) the growth as reported is the stated figure: it moves too
        r["rev_cc_pct"] = r["rev_pct_stated"]
        p["sales_cc_pct"] = float(r["rev_pct_stated"])
        p["rev_sentence"] = re.sub(r"^Year/Year \| -?\d+%", f"Year/Year | {r['rev_pct_stated']:g}%", p["rev_sentence"])
    g = lambda x, y: round((y / x - 1) * 100 + 0.0, 1)
    mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)
    p.update(sales_b=round(r["rev_m"] / 1000, 3), sales_pct=g(r["rev_prior_m"], r["rev_m"]), gm=mg(r["gp_m"], r["rev_m"]),
             gm_bp=round((mg(r["gp_m"], r["rev_m"]) - mg(r["gp_prior_m"], r["rev_prior_m"])) * 100, 1), ptm=mg(r["pti_m"], r["rev_m"]),
             ptm_bp=round((mg(r["pti_m"], r["rev_m"]) - mg(r["pti_prior_m"], r["rev_prior_m"])) * 100, 1))


def bump_guide(g):
    if g["kind"] == "growth":
        g["growth_pct"] = [x + 1 for x in g["growth_pct"]]
        g["eps_guide"] = [round(g["base_eps"] * (1 + x / 100), 4) for x in g["growth_pct"]]
    else:
        g["eps_guide"] = [round(x + 0.10, 4) for x in g["eps_guide"]]


def bump_bound(g):
    """+$0.10; a '$X+' bound's quote states the figure itself, so the quote moves with it (IBM 2014-2017)."""
    new = round(g["bound"] + 0.10, 2)
    g["quote"] = g["quote"].replace(f"${g['bound']:.2f}+", f"${new:.2f}+")
    g["bound"] = new


inside = lambda x: a.frm <= x["published"] <= a.to
cs = []
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        cs.append((f"{p['quarter']} print, revenues +10%", p["published"], lambda f, i=i: bump_print(f["prints"][i])))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y = max(v["eps_normalized"])
        cs.append((f"{v['fy_label']} vintage, its {y} EPS +0.01 and revenue +0.5", v["published"],
                   lambda f, i=i, y=y: (f["history_vintages"][i]["eps_normalized"].update({y: f["history_vintages"][i]["eps_normalized"][y] + 0.01}),
                                        f["history_vintages"][i]["revenue_usd_b"].update({y: f["history_vintages"][i]["revenue_usd_b"][y] + 0.5}))))
for i, g in enumerate(facts0["eps_guides"]):
    if inside(g):
        cs.append((f"FY{g['fy']} EPS guide of {g['published']} ({g['doc']}), +$0.10", g["published"],
                   lambda f, i=i: bump_guide(f["eps_guides"][i])))
for i, g in enumerate(facts0["bound_guides"]):
    if inside(g):
        cs.append((f"FY{g['fy']} bound of {g['published']} ({g['doc']}), +$0.10", g["published"],
                   lambda f, i=i: bump_bound(f["bound_guides"][i])))
for i, r in enumerate(facts0["restatements"]):
    if inside(r):
        cs.append((f"restatement of {r['published']}, its EPS +0.01", r["published"],
                   lambda f, i=i: f["restatements"][i]["eps"].update({y: e + 0.01 for y, e in f["restatements"][i]["eps"].items()})))
for key in ("bound_withdrawals", "revenue_words"):     # (IBM 2018-2021)
    for i, w in enumerate(facts0.get(key, [])):
        if inside(w):
            cs.append((f"{key} of {w['published']} ({w['doc']}), its quote marked", w["published"],
                       lambda f, i=i, key=key: f[key][i].update(quote=f[key][i]["quote"] + " CONTROL")))


def bump_rev_guide(g):
    """(IBM 2022-2026) a revenue or margin guide: its quote marked and its number moved."""
    g["quote"] += " CONTROL"
    if g["kind"] == "rev_growth":
        g["rev_growth_pct"] = [x + 1 for x in g["rev_growth_pct"]]
    elif g["kind"] == "q_rev_level":
        g["rev_usd_b"] = [round(x + 0.1, 2) for x in g["rev_usd_b"]]
        g["growth_pct"] = [round((x * 1000 / g["base_rev_m"] - 1) * 100, 1) for x in g["rev_usd_b"]]
    elif g["kind"] == "margin_step":
        g["step_bp"] += 100


for i, g in enumerate(facts0["guides"]):
    if inside(g):
        cs.append((f"FY{g['fy']} {g['kind']} of {g['published']} ({g['doc']})", g["published"],
                   lambda f, i=i: bump_rev_guide(f["guides"][i])))
for i, d in enumerate(facts0["dividends"]):
    if inside(d):
        cs.append((f"dividend of {d['published']}, $0.99 a quarter", d["published"], lambda f, i=i: f["dividends"][i].update(quarterly=0.99)))
try:
    base = build_all(facts0)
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
print(f"IBM {len(dates)} dates, {len(cs)} controls: {live} change dates on or after their publication, {len(cs) - live} inert, "
      f"{bad} change an earlier date")
sys.exit(1 if bad else 0)
