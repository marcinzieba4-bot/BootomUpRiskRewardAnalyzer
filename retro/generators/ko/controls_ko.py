#!/usr/bin/env python3
"""KO controls, 2008-2009 or the range given (retro/README.md, "KO"): alter one value of each fact published in the range and check that no
model dated before its publication changes, and whether the first weekly date on or after it does. In memory; nothing on disk changes.

    python3 retro/generators/ko/controls_ko.py                              # 2008-2009
    python3 retro/generators/ko/controls_ko.py 2010-01-01 2013-12-31

A print's control alters its net operating revenues and re-derives its rates (build_ko.py's check_print re-derives them from the raw
figures), a Q4 print's also its full-year EPS; a vintage's last-year EPS, an outlook sentence, a deal's text and a dividend record's rate
a split's label and a theme event's quotation are altered as they stand.
"""
import contextlib, copy, io, json, multiprocessing, os, shutil, sys, tempfile
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_ko as B  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402

START, END = sys.argv[1:3] if len(sys.argv) > 2 else ("2007-01-01", "2009-12-31")
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("KO"), load_series("^GSPC")
dates = weekly_dates(max(START, "2008-01-01"), END, sorted(raw), facts0["prints"])
tmp = tempfile.mkdtemp()


def build_all(facts):
    out = tempfile.mkdtemp(dir=tmp)
    with contextlib.redirect_stdout(io.StringIO()):
        for d in dates:
            B.build(d, facts, raw, spx, engine, out)
    res = {d: open(os.path.join(out, d, "model.py"), encoding="utf-8").read() for d in dates}
    shutil.rmtree(out)
    return res


def sales(f, i):
    p = f["prints"][i]
    r = p["raw"]
    r["rev_m"] += 100.0
    gm, gm0 = (1 - r["cogs_m"] / r["rev_m"]) * 100, (1 - r["cogs_prior_m"] / r["rev_prior_m"]) * 100
    m, m0 = r["oi_m"] / r["rev_m"] * 100, r["oi_prior_m"] / r.get("oi_rev_prior_m", r["rev_prior_m"]) * 100
    p.update(sales_b=round(r["rev_m"] / 1000, 3), sales_pct=round((r["rev_m"] / r["rev_prior_m"] - 1) * 100, 1) + 0.0, gross_margin=round(gm, 2),
             gross_bp=round((gm - gm0) * 100 + 0.0, 1), sga_gap=round((r["sga_m"] / r["sga_prior_m"] - r["rev_m"] / r["rev_prior_m"]) * 100 + 0.0, 1),
             op_margin=round(m, 2), margin_bp=round((m - m0) * 100 + 0.0, 1))


C = []
inside = lambda x: START <= x["published"] <= END   # noqa: E731
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        C.append((f"{p['quarter']} print, its net revenue", p["published"], lambda f, i=i: sales(f, i)))
        if p.get("fy_actual"):
            if p["fy_actual"].get("excluded"):          # (2018-2021) a year left out of the EPS history: its reason
                C.append((f"{p['quarter']} reason for leaving the year out", p["published"],
                          lambda f, i=i: f["prints"][i]["fy_actual"].update(excluded=f["prints"][i]["fy_actual"]["excluded"] + " CTRL")))
                continue
            C.append((f"{p['quarter']} full-year EPS", p["published"],
                      lambda f, i=i: f["prints"][i]["fy_actual"].update(eps=round(f["prints"][i]["fy_actual"]["eps"] + 0.1, 2))))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y = max(v["eps_normalized"])
        C.append((f"{v['fy_label']} vintage, its {y} EPS", v["published"],
                  lambda f, i=i, y=y: f["history_vintages"][i]["eps_normalized"].update({y: round(f["history_vintages"][i]["eps_normalized"][y] + 0.1, 2)})))
for i, g in enumerate(facts0["guides"]):
    if inside(g):
        C.append((f"FY{g['fy']} outlook of {g['published']} ({g['doc']})", g["published"],
                  lambda f, i=i: f["guides"][i].update(display=f["guides"][i]["display"] + " CTRL")))
for i, d in enumerate(facts0["dividends"]):
    if inside(d):
        C.append((f"dividend record of {d['published']} (${d['quarterly']} a quarter)", d["published"],
                  lambda f, i=i: f["dividends"][i].update(quarterly=f["dividends"][i]["quarterly"] + 0.01, capital=f["dividends"][i]["capital"].replace(
                      f"${f['dividends'][i]['quarterly']:.2f} a quarter", f"${f['dividends'][i]['quarterly'] + 0.01:.2f} a quarter"))))
for i, x in enumerate(facts0.get("deals", [])):
    if inside(x):
        C.append((f"deal record of {x['published']} ({x['status']})", x["published"],
                  lambda f, i=i: f["deals"][i].update(text=f["deals"][i]["text"] + " CTRL")))
for i, x in enumerate(facts0.get("splits", [])):
    if inside(x):
        C.append((f"split record of {x['published']}, effective {x['effective']}", x["published"],
                  lambda f, i=i: f["splits"][i].update(label=f["splits"][i]["label"] + " CTRL")))
for i, x in enumerate(facts0.get("events", [])):      # (2022-2026) a theme's company evidence
    if inside(x):
        C.append((f"{x['theme']} event of {x['published']} ({x['doc']})", x["published"],
                  lambda f, i=i: f["events"][i].update(risk_quote=f["events"][i]["risk_quote"] + " CTRL")))
base = build_all(facts0)


def changed_dates(k):
    f = copy.deepcopy(facts0)
    C[k][2](f)
    r = build_all(f)
    return [d for d in dates if r[d] != base[d]]


with multiprocessing.get_context("fork").Pool(min(8, os.cpu_count())) as pool:
    CHANGED = pool.map(changed_dates, range(len(C)))
bad = 0
first_hit = inert = 0
for (name, pub, fn), changed in zip(C, CHANGED):
    early = [d for d in changed if d < pub]
    first = min((d for d in dates if d >= pub), default=None)
    bad += bool(early)
    if changed and changed[0] == first:
        first_hit += 1
    elif not changed:
        inert += 1
    print(f"{'FAIL' if early else 'ok  '} {name}: {len(changed)} dates changed"
          + (f", {changed[0]} .. {changed[-1]}" if changed else " (inert)") + (f"; EARLY {early}" if early else "")
          + ("" if not changed or changed[0] == first else f"; first change {changed[0]}, first date on or after {first}"))
print(f"{len(C)} controls: {len(C) - bad} change no earlier model; {first_hit} change the first weekly date on or after "
      f"publication, {inert} inert")
shutil.rmtree(tmp)
sys.exit(1 if bad else 0)
