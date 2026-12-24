#!/usr/bin/env python3
"""Controls for the CSCO series (in memory; nothing on disk changes): retro/tools/controls.py's controls (each print's quarter EPS
+0.01, each Q4 print's full-year revenue, each vintage's latest EPS +0.01) plus one per next-quarter guide (its words planted) and one per fiscal-year guide (its GAAP EPS range +0.01). No model
dated before a fact's publication may change.

    python3 retro/generators/csco/controls_csco.py [--from 2007-01-01] [--to 2009-12-31] [--start 2008-01-01] [--end 2009-12-31]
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
import build_csco as B  # noqa: E402
import controls as C  # noqa: E402


def guide_controls(facts, start, end):
    out = []
    for i, g in enumerate(facts["guides"]):
        if not start <= g["published"] <= end:
            continue
        assert "words" in g, g["doc"]
        out.append((f"{g['quarter']} words of {g['published']}", g["published"], lambda f, i=i: f["guides"][i].update(words="CTRL")))
    for i, g in enumerate(facts.get("fy_guides", [])):
        if start <= g["published"] <= end:
            up = dict(eps_range=[round(x + 0.01, 4) for x in g["eps_range"]], eps_center=round(g["eps_center"] + 0.01, 4))
            out.append((f"FY{g['fy']} EPS guide of {g['published']}", g["published"], lambda f, i=i, up=up: f["fy_guides"][i].update(up)))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--from", dest="frm", default="2007-01-01")
    ap.add_argument("--to", default="2009-12-31")
    ap.add_argument("--start", default="2008-01-01")
    ap.add_argument("--end", default="2009-12-31")
    a = ap.parse_args()
    facts0 = json.load(open(B.FACTS, encoding="utf-8"))
    engine = open(B.ENGINE, encoding="utf-8").read()
    raw, spx = B.load_series("CSCO"), B.load_series("^GSPC")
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
    print(f"CSCO {len(dates)} dates, {len(cs)} controls: {live} change dates on or after their publication, {len(cs) - live} inert, "
          f"{bad} change an earlier date")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
