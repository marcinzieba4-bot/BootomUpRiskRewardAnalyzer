#!/usr/bin/env python3
"""Controls for the HPQ series (in memory; nothing on disk changes): retro/tools/controls.py's controls (each print's quarter EPS
+0.01, each Q4 print's full-year revenue, each vintage's latest EPS +0.01) plus one per next-quarter
guide (its growth +5 points), one per fiscal-year guide (its GAAP EPS range, bound or loss range +0.01; a withdrawal is
taken out, a non-GAAP range changes its text), one per note and print
revision, one per 10-K's cloud words and AI words, one per separation text, one for the company's new name and one for the distribution's factor. No model dated before a fact's publication may change.

    python3 retro/generators/hpq/controls_hpq.py [--from 2007-01-01] [--to 2009-12-31] [--start 2008-01-01] [--end 2009-12-31] [--part i/n]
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
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(REPO, "retro"))
sys.path.insert(0, os.path.join(REPO, "retro", "tools"))
import build_hpq as B  # noqa: E402
import controls as C  # noqa: E402


def guide_controls(facts, start, end):
    """One control for each quarter guide (its growth and the figures behind it), fiscal-year guide (EPS and revenue) and note."""
    out = []

    def quarter(f, i):
        g = f["guides"][i]
        g["reported_pct"] = [round(x + 5, 1) for x in g["reported_pct"]]
        if g["kind"] != "stated":          # keep it re-derivable: a year-ago base that gives the new growth
            g["kind"] = "stated"
        if "lc_stated_pct" in g:
            g["lc_stated_pct"] += 5
        g["yoy_pct"] = [round(x + 5, 1) for x in g["yoy_pct"]]

    def year(f, i):
        g = f["fy_guides"][i]
        if "withdrawn" in g:           # the withdrawal taken out: the last range would stand
            f["fy_guides"].pop(i)
        elif "nongaap_only" in g:      # shown only: its text
            g["eps_quote"] = "CTRL"
        elif "eps_bound" in g:
            g["eps_bound"] = round(g["eps_bound"] + 0.01, 4)
        else:
            k = "eps_range" if "eps_range" in g else "eps_loss_range"
            g[k] = [round(x + 0.01, 4) for x in g[k]]

    for i, g in enumerate(facts["guides"]):
        if start <= g["published"] <= end:
            out.append((f"{g['quarter']} guide of {g['published']}", g["published"], lambda f, i=i: quarter(f, i)))
    for i, g in enumerate(facts["fy_guides"]):
        if start <= g["published"] <= end:
            out.append((f"FY{g['fy']} EPS guide of {g['published']}", g["published"], lambda f, i=i: year(f, i)))
    for i, n in enumerate(facts["notes"]):
        if start <= n["published"] <= end:
            out.append((f"note {i} of {n['published']}", n["published"], lambda f, i=i: f["notes"][i].update(text="CTRL")))
    for i, x in enumerate(facts.get("print_revisions", [])):
        if start <= x["published"] <= end:
            out.append((f"revision of {x['published']}", x["published"], lambda f, i=i: f["print_revisions"][i].update(eps_q=0.01)))
    for i, x in enumerate(facts["history_vintages"]):
        if start <= x["published"] <= end and "cloud" in x:
            out.append((f"cloud words of {x['published']}", x["published"], lambda f, i=i: f["history_vintages"][i]["cloud"].update(risk="CTRL")))
    for i, x in enumerate(facts["history_vintages"]):
        if start <= x["published"] <= end and "genai" in x:
            out.append((f"AI words of {x['published']}", x["published"], lambda f, i=i: f["history_vintages"][i].update(genai="CTRL")))
    for i, x in enumerate(facts.get("separation_updates", [])):
        if start <= x["published"] <= end:
            out.append((f"separation text of {x['published']}", x["published"], lambda f, i=i: f["separation_updates"][i].update(text="CTRL")))
    for i, x in enumerate(facts.get("company_names", [])):
        if start <= x["published"] <= end:
            out.append((f"company name of {x['published']}", x["published"], lambda f, i=i: f["company_names"][i].update(name="CTRL")))
    for i, x in enumerate(facts.get("distributions", [])):
        if start <= x["published"] <= end:
            out.append((f"distribution of {x['effective']}, its factor", x["published"], lambda f, i=i: f["distributions"][i].update(yahoo_factor=[3000.0, 1000.0])))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--from", dest="frm", default="2007-01-01")
    ap.add_argument("--to", default="2009-12-31")
    ap.add_argument("--start", default="2008-01-01")
    ap.add_argument("--end", default="2009-12-31")
    ap.add_argument("--part", default="0/1", help="i/n: every n-th control from the i-th, so parts can run side by side")
    a = ap.parse_args()
    facts0 = json.load(open(B.FACTS, encoding="utf-8"))
    engine = open(B.ENGINE, encoding="utf-8").read()
    raw, spx = B.load_series("HPQ"), B.load_series("^GSPC")
    dates = B.weekly_dates(a.start, a.end, sorted(raw), facts0["prints"])
    tmp = tempfile.mkdtemp()

    def build_all(facts):
        out = os.path.join(tmp, "m")
        with contextlib.redirect_stdout(io.StringIO()):
            for d in dates:
                B.build(d, facts, raw, spx, engine, out)
        res = {d: open(os.path.join(out, d, "model.py"), encoding="utf-8").read() for d in dates}
        shutil.rmtree(out)
        return res

    try:
        base = build_all(facts0)
        cs = C.controls(facts0, a.frm, a.to, set()) + guide_controls(facts0, a.frm, a.to)
        i_, n_ = map(int, a.part.split("/"))
        cs = cs[i_::n_]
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
    print(f"HPQ {len(dates)} dates, {len(cs)} controls: {live} change dates on or after their publication, {len(cs) - live} inert, "
          f"{bad} change an earlier date")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
