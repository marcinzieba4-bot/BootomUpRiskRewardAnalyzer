#!/usr/bin/env python3
"""COP 2010-2013 controls (retro/README.md, "COP 2010-2013"): alter one value of each fact published in the range and check that no
model dated before its publication changes, and whether the first weekly date on or after it does. In memory; nothing on disk changes.

    python3 retro/generators/cop/controls_cop_2010.py

A print's control alters its E&P production and re-derives the rate (build_cop.py's check_print re-derives every rate from the raw
figures; the NEM encoding), a Q4 print's also its full-year EPS and, where it restates one, the year before; a vintage's last-year EPS, an
outlook's quoted text, a dividend record's rate, a separation or disposal text ('deals'), the spin-off's business line and the year the Q2 2012
print restates are altered as they stand. The controls run in parallel processes.
"""
import contextlib, copy, io, json, multiprocessing, os, shutil, sys, tempfile
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_cop as B  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402

START, END = "2010-01-01", "2013-12-31"
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("COP"), load_series("^GSPC")
dates = weekly_dates("2009-07-01", END, sorted(raw), facts0["prints"])
tmp = tempfile.mkdtemp()


def build_all(facts):
    out = tempfile.mkdtemp(dir=tmp)
    with contextlib.redirect_stdout(io.StringIO()):
        for d in dates:
            B.build(d, facts, raw, spx, engine, out)
    res = {d: open(os.path.join(out, d, "model.py"), encoding="utf-8").read() for d in dates}
    shutil.rmtree(out)
    return res


def prod(f, i):
    p = f["prints"][i]
    p["raw"]["prod_mboed"] += 100.0
    p["prod_pct"] = round((p["raw"]["prod_mboed"] / p["raw"]["prod_prior_mboed"] - 1) * 100, 1) + 0.0


C = []
inside = lambda x: START <= x["published"] <= END   # noqa: E731
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        C.append((f"{p['quarter']} print, its E&P production", p["published"], lambda f, i=i: prod(f, i)))
        if p.get("fy_actual"):
            C.append((f"{p['quarter']} full-year EPS", p["published"],
                      lambda f, i=i: f["prints"][i]["fy_actual"].update(eps=f["prints"][i]["fy_actual"]["eps"] + 0.5)))
            for yy in p["fy_actual"].get("restates", {}):
                C.append((f"{p['quarter']} restatement of {yy}", p["published"],
                          lambda f, i=i, yy=yy: f["prints"][i]["fy_actual"]["restates"].update({yy: f["prints"][i]["fy_actual"]["restates"][yy] + 0.5})))
            for yy in p["fy_actual"].get("restates_revenue", {}):
                C.append((f"{p['quarter']} restated revenue of {yy}", p["published"],
                          lambda f, i=i, yy=yy: f["prints"][i]["fy_actual"]["restates_revenue"].update({yy: f["prints"][i]["fy_actual"]["restates_revenue"][yy] * 1.1})))
        if p.get("fy_restated"):
            C.append((f"{p['quarter']} restated FY{p['fy_restated']['fy']} EPS", p["published"],
                      lambda f, i=i: f["prints"][i]["fy_restated"].update(eps=f["prints"][i]["fy_restated"]["eps"] + 0.5)))
for i, x in enumerate(facts0["deals"]):
    if inside(x):
        C.append((f"{x['label']} text of {x['published']}", x["published"], lambda f, i=i: f["deals"][i].update(text=f["deals"][i]["text"] + " CTRL")))
for i, x in enumerate(facts0["distributions"]):
    C.append((f"the {x['kind']} of {x['of']}, its business line (effective {x['effective']})", max(x["published"], x["effective"]),
              lambda f, i=i: f["distributions"][i].update(business_line="CTRL")))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y = max(v["eps_normalized"])
        C.append((f"{v['fy_label']} vintage, its {y} EPS", v["published"],
                  lambda f, i=i, y=y: f["history_vintages"][i]["eps_normalized"].update({y: f["history_vintages"][i]["eps_normalized"][y] + 0.5})))
for i, g in enumerate(facts0["guides"]):
    if inside(g):
        C.append((f"FY{g['fy']} outlook of {g['published']} ({g['doc']})", g["published"],
                  lambda f, i=i: f["guides"][i].update(display=f["guides"][i]["display"] + " CTRL")))
for i, d in enumerate(facts0["dividends"]):
    if inside(d):
        C.append((f"dividend record of {d['published']} (${d['quarterly']} a quarter)", d["published"],
                  lambda f, i=i: f["dividends"][i].update(quarterly=f["dividends"][i]["quarterly"] + 0.01)))


def one(i):
    if i < 0:
        return build_all(facts0)
    f = copy.deepcopy(facts0)
    C[i][2](f)
    return build_all(f)


if __name__ == "__main__":
    bad = first_hit = inert = 0
    with multiprocessing.get_context("fork").Pool(min(4, os.cpu_count() or 1)) as pool:
        res = pool.imap(one, range(-1, len(C)))
        base = next(res)
        for (name, pub, _), r in zip(C, res):
            changed = [d for d in dates if r[d] != base[d]]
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
