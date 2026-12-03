#!/usr/bin/env python3
"""
BMW's print controls (retro/tools/controls.py covers the vintages; BMW's prints keep their quarter EPS inside 'raw', and every rate
is re-derived from the raw figures, so a control must move a raw figure and its rates together). For each print published from
START to END: its Group revenues +€100M (sales_b, sales_pct and the pre-tax margins re-derived), and for a print with an outlook its
Automotive EBIT margin range's top +0.5pt. Every weekly date is rebuilt in memory; no date before the fact's publication may change.

    python3 retro/generators/bmw/controls_bmw.py 2016-03-14 2017-12-31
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
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import build_bmw as B  # noqa: E402


def bump_revenue(p):
    r = p["raw"]
    r["rev_m"] += 100.0
    pct = lambda a, b: round(round((b / a - 1) * 100, 2), 1)
    m = lambda x, rev: x / rev * 100
    p.update(sales_b=round(r["rev_m"] / 1000, 4), sales_pct=pct(r["rev_prior_m"], r["rev_m"]),
             pretax_margin=round(m(r["pti_m"], r["rev_m"]), 2),
             pretax_margin_bp=round((m(r["pti_m"], r["rev_m"]) - m(r["pti_prior_m"], r["rev_prior_m"])) * 100, 1))


def main():
    start, end = sys.argv[1:3]
    facts0 = json.load(open(B.FACTS, encoding="utf-8"))
    engine = open(B.ENGINE, encoding="utf-8").read()
    raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
    dates = B.weekly_dates(start, end, sorted(raw), facts0["prints"])
    tmp = tempfile.mkdtemp()

    def build_all(facts):
        out = os.path.join(tmp, "m")
        with contextlib.redirect_stdout(io.StringIO()):
            for d in dates:
                B.build(d, facts, raw, spx, engine, out)
        res = {d: open(os.path.join(out, d, "model.py"), encoding="utf-8").read() for d in dates}
        shutil.rmtree(out)
        return res

    cs = []
    for i, p in enumerate(facts0["prints"]):
        if not start <= p["published"] <= end:
            continue
        cs.append((f"{p['quarter']} Group revenues", p["published"], lambda f, i=i: bump_revenue(f["prints"][i])))
        if p.get("outlook"):
            cs.append((f"{p['quarter']} outlook's EBIT margin range", p["published"],
                       lambda f, i=i: f["prints"][i]["outlook"]["auto_ebit_margin_range"].__setitem__(1, 10.5)))
    bad = live = 0
    try:
        base = build_all(facts0)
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
    print(f"BMW {len(dates)} dates, {len(cs)} print controls: {live} change dates on or after their publication, {len(cs) - live} inert, "
          f"{bad} change an earlier date")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
