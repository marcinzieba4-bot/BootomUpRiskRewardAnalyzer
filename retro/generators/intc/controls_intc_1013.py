#!/usr/bin/env python3
"""Controls for INTC 2010-2013 (in memory; nothing on disk changes): controls_intc.py's controls (retro/tools/controls.py's on every
print, vintage, dividend, and one per guide) for the facts published 2010-2013, plus this range's two new fields: the Q4 2010 print's
restatement ('restated', a dict here: its quarter EPS +0.01) and the Q4 2009 print's 'prior_eps' (FY2008's EPS +0.01). Every model
of 2008-2013 is rebuilt; no model dated before a fact's publication may change.

    python3 retro/generators/intc/controls_intc_1013.py
"""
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
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, "retro"))
sys.path.insert(0, os.path.join(REPO, "retro", "tools"))
import build_intc as B  # noqa: E402
import controls as C  # noqa: E402
from controls_intc import guide_controls  # noqa: E402


def main():
    facts0 = json.load(open(B.FACTS, encoding="utf-8"))
    engine = open(B.ENGINE, encoding="utf-8").read()
    raw, spx = B.load_series("INTC"), B.load_series("^GSPC")
    dates = B.weekly_dates("2008-01-01", "2013-12-31", sorted(raw), facts0["prints"])
    tmp = tempfile.mkdtemp()

    def build_all(facts):
        out = os.path.join(tmp, "m")
        with contextlib.redirect_stdout(io.StringIO()):
            for d in dates:
                B.build(d, facts, raw, spx, engine, out)
        res = {d: open(os.path.join(out, d, "model.py"), encoding="utf-8").read() for d in dates}
        shutil.rmtree(out)
        return res

    cs = C.controls(facts0, "2010-01-01", "2013-12-31", set()) + guide_controls(facts0, "2010-01-01", "2013-12-31")
    for i, p in enumerate(facts0["prints"]):
        if isinstance(p.get("restated"), dict):
            cs.append((f"{p['quarter']} restatement of {p['restated']['published']}, its quarter EPS", p["restated"]["published"],
                       lambda f, i=i: f["prints"][i]["restated"].update(eps_q=f["prints"][i]["restated"]["eps_q"] + 0.01)))
        b = (p.get("fy_actual") or {}).get("prior_eps")
        if b:
            cs.append((f"{p['quarter']} prior_eps (FY{b['fy']})", p["published"],
                       lambda f, i=i: f["prints"][i]["fy_actual"]["prior_eps"].update(
                           eps=f["prints"][i]["fy_actual"]["prior_eps"]["eps"] + 0.01)))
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
    print(f"INTC {len(dates)} dates, {len(cs)} controls: {live} change dates on or after their publication, {len(cs) - live} inert, "
          f"{bad} change an earlier date")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
