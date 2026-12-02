#!/usr/bin/env python3
"""Controls for the INTC series (in memory; nothing on disk changes): retro/tools/controls.py's controls (each print's quarter EPS +0.01,
each Q4 print's full-year revenue +0.5, each vintage's latest EPS +0.01, each dividend at $0.99 a quarter) plus one per guide, which
tools/controls.py cannot alter (its numeric fields are a level re-derived by the builder): a numeric guide's quoted text and its
year-ago base are planted consistently (the level and YoY re-derived), a words guide's words. No model dated before a fact's
publication may change.

    python3 retro/generators/intc/controls_intc.py [--from 2007-01-01] [--to 2009-12-31] [--start 2008-01-01] [--end 2009-12-31]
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
import build_intc as B  # noqa: E402
import controls as C  # noqa: E402


def guide_controls(facts, start, end):
    out = []
    for i, g in enumerate(facts["guides"]):
        if not start <= g["published"] <= end:
            continue
        if "words" in g:
            out.append((f"{g['quarter']} words of {g['published']}", g["published"],
                        lambda f, i=i: f["guides"][i].update(words="CTRL")))
        else:
            def plant(f, i=i):
                x = f["guides"][i]
                x["prior_sales_m"] = x["prior_sales_m"] * 2          # a planted year-ago base: the YoY growth halves and turns negative
                x["yoy_pct"] = [round((v / x["prior_sales_m"] - 1) * 100 + 0.0, 1) for v in x["level_m"]]
                x["quote"] = "CTRL"
            out.append((f"{g['quarter']} guide of {g['published']}", g["published"], plant))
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
    raw, spx = B.load_series("INTC"), B.load_series("^GSPC")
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
    print(f"INTC {len(dates)} dates, {len(cs)} controls: {live} change dates on or after their publication, {len(cs) - live} inert, "
          f"{bad} change an earlier date")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
