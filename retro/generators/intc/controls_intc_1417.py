#!/usr/bin/env python3
"""Controls for INTC 2014-2017 (in memory; nothing on disk changes): controls_intc.py's controls (retro/tools/controls.py's on every
print, vintage, dividend, and one per guide) for the facts published 2014-2017, plus this range's new field: each fiscal-year guide
('fy_guides': its GAAP EPS midpoint +0.01, the range with it, and its operating income +$100M, the margin with it). Every model of
2008-2017 is rebuilt; no model dated before a fact's publication may change.

    python3 retro/generators/intc/controls_intc_1417.py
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


def fy_guide_controls(facts, start, end):
    out = []
    for i, g in enumerate(facts.get("fy_guides", [])):
        if not start <= g["published"] <= end:
            continue

        def eps(f, i=i):
            x = f["fy_guides"][i]
            x["eps_center"] = round(x["eps_center"] + 0.01, 4)
            c, pm, pmp = x["eps_center"], x.get("eps_pm"), x.get("eps_pm_pct")
            lo, hi = (c - pm, c + pm) if pm is not None else (c * (1 - pmp / 100), c * (1 + pmp / 100))
            x["eps_range"] = [round(lo, 4), round(hi, 4)]

        def oi(f, i=i):
            x = f["fy_guides"][i]
            x["op_income_m"] += 100
            x["op_margin"] = round(x["op_income_m"] / x["revenue_m"] * 100, 3)
        out.append((f"FY{g['fy']} guide of {g['published']}, its GAAP EPS", g["published"], eps))
        out.append((f"FY{g['fy']} guide of {g['published']}, its operating income", g["published"], oi))
    return out


def main():
    facts0 = json.load(open(B.FACTS, encoding="utf-8"))
    engine = open(B.ENGINE, encoding="utf-8").read()
    raw, spx = B.load_series("INTC"), B.load_series("^GSPC")
    dates = B.weekly_dates("2008-01-01", "2017-12-31", sorted(raw), facts0["prints"])
    tmp = tempfile.mkdtemp()

    def build_all(facts):
        out = os.path.join(tmp, "m")
        with contextlib.redirect_stdout(io.StringIO()):
            for d in dates:
                B.build(d, facts, raw, spx, engine, out)
        res = {d: open(os.path.join(out, d, "model.py"), encoding="utf-8").read() for d in dates}
        shutil.rmtree(out)
        return res

    cs = (C.controls(facts0, "2014-01-01", "2017-12-31", set()) + guide_controls(facts0, "2014-01-01", "2017-12-31")
          + fy_guide_controls(facts0, "2014-01-01", "2017-12-31"))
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
