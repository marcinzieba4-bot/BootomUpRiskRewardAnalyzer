#!/usr/bin/env python3
"""OXY controls, 2008-2009 or the range given (retro/README.md, "OXY"): alter one value of each fact published in the range and check that no
model dated before its publication changes, and whether the first weekly date on or after it does. In memory; nothing on disk changes.

    python3 retro/generators/oxy/controls_oxy.py                           # 2008-2009
    python3 retro/generators/oxy/controls_oxy.py 2010-01-01 2010-12-31     # 2010-2026 a year at a time: the models from six months before

A print's control alters its production and re-derives the rate (build_oxy.py's check_print re-derives every rate from the raw
figures; the NEM encoding), a Q4 print's also its full-year EPS and, where it restates one, the year before; a vintage's last-year EPS, an
outlook's or deal's quoted text and a dividend record's rate are altered as they stand. From 2014 also a year excluded as a loss (its reason),
a restated revenue, a distribution (what it was of) and each 10-K's theme readings; in 2026 the year a print recasts. The controls run in parallel processes.
"""
import contextlib, copy, io, json, multiprocessing, os, shutil, sys, tempfile
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_oxy as B  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402

START, END = sys.argv[1:3] if len(sys.argv) > 2 else ("2007-01-01", "2009-12-31")
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("OXY"), load_series("^GSPC")
FROM = "2008-01-01" if START < "2010" else f"{int(START[:4]) - 1}-07-01"
dates = weekly_dates(FROM, END, sorted(raw), facts0["prints"])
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
        C.append((f"{p['quarter']} print, its production", p["published"], lambda f, i=i: prod(f, i)))
        for yy in p.get("recast", {}).get("eps", {}):
            C.append((f"{p['quarter']} recast of {yy}", p["published"],
                      lambda f, i=i, yy=yy: f["prints"][i]["recast"]["eps"].update({yy: f["prints"][i]["recast"]["eps"][yy] + 0.5})))
        if p.get("fy_actual"):
            if p["fy_actual"]["eps"] > 0:
                C.append((f"{p['quarter']} full-year EPS", p["published"],
                          lambda f, i=i: f["prints"][i]["fy_actual"].update(eps=f["prints"][i]["fy_actual"]["eps"] + 0.5)))
            else:
                C.append((f"{p['quarter']} full-year loss, its reason", p["published"],
                          lambda f, i=i: f["prints"][i]["fy_actual"].update(eps_excluded=f["prints"][i]["fy_actual"]["eps_excluded"] + " CTRL")))
            for yy in p["fy_actual"].get("restates_revenue", {}):
                C.append((f"{p['quarter']} restated revenue of {yy}", p["published"],
                          lambda f, i=i, yy=yy: f["prints"][i]["fy_actual"]["restates_revenue"].update({yy: f["prints"][i]["fy_actual"]["restates_revenue"][yy] + 0.5})))
            for yy in p["fy_actual"].get("restates", {}):
                C.append((f"{p['quarter']} restatement of {yy}", p["published"],
                          lambda f, i=i, yy=yy: f["prints"][i]["fy_actual"]["restates"].update({yy: f["prints"][i]["fy_actual"]["restates"][yy] + 0.5})))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y = max(v["eps_normalized"])
        C.append((f"{v['fy_label']} vintage, its {y} EPS", v["published"],
                  lambda f, i=i, y=y: f["history_vintages"][i]["eps_normalized"].update({y: f["history_vintages"][i]["eps_normalized"][y] + 0.5})))
        for k in v.get("theme_reads", {}):
            C.append((f"{v['fy_label']} vintage, its reading of {k}", v["published"],
                      lambda f, i=i, k=k: f["history_vintages"][i]["theme_reads"].update({k: f["history_vintages"][i]["theme_reads"][k] + " CTRL"})))
        if v.get("transition_quote"):
            C.append((f"{v['fy_label']} vintage, its climate quotation", v["published"],
                      lambda f, i=i: f["history_vintages"][i].update(transition_quote=f["history_vintages"][i]["transition_quote"] + " CTRL")))
for i, x in enumerate(facts0["distributions"]):
    if inside(x):
        C.append((f"distribution effective {x['effective']}", x["published"], lambda f, i=i: f["distributions"][i].update(of=f["distributions"][i]["of"] + " CTRL")))
for i, g in enumerate(facts0["guides"]):
    if inside(g):
        C.append((f"FY{g['fy']}{' Q' + str(g['q']) if g['q'] else ''} {g['kind']} outlook of {g['published']} ({g['doc']})", g["published"],
                  lambda f, i=i: f["guides"][i].update(display=f["guides"][i]["display"] + " CTRL")))
for i, d in enumerate(facts0["dividends"]):
    if inside(d):
        C.append((f"dividend record of {d['published']} (${d['quarterly']} a quarter)", d["published"],
                  lambda f, i=i: f["dividends"][i].update(quarterly=f["dividends"][i]["quarterly"] + 0.01)))
for i, x in enumerate(facts0.get("deals", [])):
    if inside(x):
        C.append((f"sale or purchase text of {x['published']}", x["published"], lambda f, i=i: f["deals"][i].update(text=f["deals"][i]["text"] + " CTRL")))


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
