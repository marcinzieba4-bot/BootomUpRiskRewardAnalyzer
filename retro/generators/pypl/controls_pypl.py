#!/usr/bin/env python3
"""Controls for the PYPL models (retro/README.md, "PYPL"): alter one value of each dated fact, rebuild every built date into a scratch
folder, and require that no model dated before the fact's publication changes and that the first weekly date on or after it does.

    python3 retro/generators/pypl/controls_pypl.py [--from 2016-01-01] [--to 2017-12-29]
    python3 retro/generators/pypl/controls_pypl.py --from 2018-01-01 --to 2021-12-31 --facts-after 2017-12-29   # the 2018-2021 facts
    python3 retro/generators/pypl/controls_pypl.py --from 2022-01-01 --to 2026-11-27 --facts-after 2021-12-31   # the 2022-2026 facts

One control per fact: each print's TPV (raw and its growth re-derived), each print's GAAP EPS guide for the year (+0.10 on both ends),
each Q4 print's full-year GAAP EPS (+0.10, its one-off test kept), each vintage's last EPS (+0.10) and its last revenue (+0.5B); a
print whose guide withdraws the year (no EPS guide) takes its next-quarter spot revenue guide instead (+5 points on both ends), a print
whose year is guided in words with no numeric revenue guide its stated FX-neutral growth (+5 points), each declared dividend +$0.10, and
--facts-after limits the controls to the facts published after a date (a later batch's own facts).
Nothing on disk changes; the fact sheet is altered in memory only.
"""
import argparse
import contextlib
import copy
import io
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
RETRO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, RETRO)
import build_pypl as B  # noqa: E402
from build_acn import load_series  # noqa: E402


def models(facts, dates, raw, spx, engine):
    out = {}
    with tempfile.TemporaryDirectory() as d:
        for x in dates:
            with contextlib.redirect_stdout(io.StringIO()):
                B.build(x, facts, raw, spx, engine, d)
            out[x] = open(os.path.join(d, x, "model.py"), encoding="utf-8").read()
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--from", dest="start", default="2016-01-01")
    ap.add_argument("--to", dest="end", default="2017-12-29")
    ap.add_argument("--facts-after", default="0000-00-00")
    a = ap.parse_args()
    facts = json.load(open(B.FACTS, encoding="utf-8"))
    engine = open(B.ENGINE, encoding="utf-8").read()
    raw, spx = load_series("PYPL"), load_series("^GSPC")
    days = sorted(spx)
    pypl = B.trading_days("PYPL")
    weekly = B.earnings_weeks(a.start, a.end, days, facts["prints"])
    dates = [d for d in weekly if not B.gate(d, facts, {k: c for k, c in pypl.items() if k <= d})]
    base = models(facts, dates, raw, spx, engine)
    ctl = []
    for i, p in enumerate(facts["prints"]):
        def tpv(f, i=i):
            r = f["prints"][i]["raw"]
            r["tpv_m"] += 1000
            f["prints"][i]["tpv_pct"] = round(round((r["tpv_m"] / r["tpv_prior_m"] - 1) * 100, 2), 1)
        ctl.append((f"{p['quarter']} TPV", p["published"], tpv))
        if p["guide"]["eps_gaap"] is not None:
            ctl.append((f"{p['quarter']} GAAP EPS guide", p["published"],
                        lambda f, i=i: f["prints"][i]["guide"].update(eps_gaap=[x + 0.10 for x in f["prints"][i]["guide"]["eps_gaap"]],
                                                                       eps_gaap_growth=None, eps_gaap_base=None)))
        elif p["guide"]["q_guide"]["rev_spot"] is None:   # (2022-2026) a year guided in words with no numeric revenue guide: the
            # release's stated FX-neutral growth, which BASE then reads (+5 points)
            ctl.append((f"{p['quarter']} FX-neutral growth", p["published"],
                        lambda f, i=i: f["prints"][i].update(sales_fxn_pct=f["prints"][i]["sales_fxn_pct"] + 5)))
        else:
            ctl.append((f"{p['quarter']} next-quarter spot guide", p["published"],
                        lambda f, i=i: f["prints"][i]["guide"]["q_guide"].update(
                            rev_spot=[x + 5 for x in f["prints"][i]["guide"]["q_guide"]["rev_spot"]])))
        if "fy_actual" in p:
            def fye(f, i=i):
                a_ = f["prints"][i]["fy_actual"]
                a_["eps_gaap"] += 0.10
                a_["one_off_test"]["eps_gaap"] = a_["eps_gaap"]
            ctl.append((f"{p['quarter']} full-year EPS", p["published"], fye))
    for k, dv in enumerate(facts["dividends"]):   # (2022-2026) each declared rate (+$0.10 a year)
        ctl.append((f"dividend of {dv['published']}", dv["published"],
                    lambda f, k=k: f["dividends"][k].update(annual=f["dividends"][k]["annual"] + 0.10)))
    for k, v in enumerate(facts["history_vintages"]):
        if v["eps_normalized"]:
            y = max(v["eps_normalized"])
            ctl.append((f"{v['fy_label']} vintage FY{y} EPS", v["published"],
                        lambda f, k=k, y=y: f["history_vintages"][k]["eps_normalized"].update({y: f["history_vintages"][k]["eps_normalized"][y] + 0.10})))
        y = max(v["revenue_usd_b"])
        ctl.append((f"{v['fy_label']} vintage FY{y} revenue", v["published"],
                    lambda f, k=k, y=y: f["history_vintages"][k]["revenue_usd_b"].update({y: f["history_vintages"][k]["revenue_usd_b"][y] + 0.5})))
    ctl = [c for c in ctl if c[1] > a.facts_after]
    bad = 0
    for name, pub, fn in ctl:
        f = copy.deepcopy(facts)
        fn(f)
        m = models(f, dates, raw, spx, engine)
        changed = [d for d in dates if m[d] != base[d]]
        early = [d for d in changed if d < pub]
        first = next((d for d in dates if d >= pub), None)
        inert = first is not None and first not in changed
        ok = not early
        bad += not ok
        print(f"{('inert' if inert else 'ok   ') if ok else 'FAIL '}  {name:<38} published {pub}: {len(changed)} dates change "
              f"({changed[0] if changed else '-'} .. {changed[-1] if changed else '-'}), {len(early)} before it")
    print(f"{len(ctl)} controls on {len(dates)} dates; {bad} failed")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
