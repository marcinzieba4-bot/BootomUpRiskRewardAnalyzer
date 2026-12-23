#!/usr/bin/env python3
"""Controls for the HLT models (retro/README.md, "HLT"): alter one value of each dated fact, rebuild every built date into a scratch
folder, and require that no model dated before the fact's publication changes and that the first weekly date on or after it does.

    python3 retro/generators/hlt/controls_hlt.py [--from 2014-02-24] [--to 2017-12-31] [--part 1/4]        (2018-2021: --from 2017-10-01 --to 2021-12-31;
                                                                                                      2022-2026: --from 2021-10-01 --to 2026-12-18)

One control per fact: each print's RevPAR growth, fee line, revenues, occupancy and Adjusted EBITDA, its adjusted quarter EPS, its comparison
note, the fee lines and the withdrawal that stand where no guide does, the EPS and fee ranges it guides for the year and the fee range for the next quarter; each dividend, the repurchase program, each deal,
the reverse split's source and the distributions' name (from their effective date), each theme reading (from its theme's live date), the listing's exchange (from its
effective date), and each
vintage's last EPS and last revenue. A later fact can stand in front of a changed one (reported as inert). Nothing on disk changes.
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
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..")))
import build_hlt as B  # noqa: E402
from build_acn import load_series  # noqa: E402


def models(facts, dates, raw, spx, engine):
    out = {}
    with tempfile.TemporaryDirectory() as d:
        for x in dates:
            with contextlib.redirect_stdout(io.StringIO()):
                B.build(x, facts, raw, spx, engine, d)
            with open(os.path.join(d, x, "model.py"), encoding="utf-8") as fh:
                out[x] = fh.read()
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--from", dest="start", default="2014-02-24")
    ap.add_argument("--to", dest="end", default="2017-12-31")
    ap.add_argument("--part", default="1/1", help="run the k-th of n shares of the controls, so that n processes can share the work")
    ap.add_argument("--match", default="", help="only the controls whose name holds this text")
    a = ap.parse_args()
    part, parts = (int(x) for x in a.part.split("/"))
    with open(B.FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(B.ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    raw, spx = load_series("HLT"), load_series("^GSPC")
    hlt = B.trading_days("HLT")
    dates = [d for d in B.earnings_weeks(max(a.start, "2014-02-24"), a.end, sorted(spx), facts["prints"])
             if not B.gate(d, facts, {k: c for k, c in hlt.items() if k <= d})]
    base = models(facts, dates, raw, spx, engine)
    ctl = []

    def bump(p, key, by):
        p["raw"][key] += by
        p.update(B.derived(p["raw"]))

    for i, p in enumerate(facts["prints"]):
        for name, key, by in (("RevPAR", "revpar_pct", 1), ("fees and other", "fees_m", 20), ("revenues", "rev_m", 100), ("occupancy change", "occupancy_pts", 1),
                              ("Adjusted EBITDA", "aebitda_m", 20), ("adjusted quarter EPS", "eps_adj", 1)):
            ctl.append((f"{p['quarter']} {name}", p["published"], lambda f, i=i, k=key, b=by: bump(f["prints"][i], k, b)))
        if p["guide"] is None or "q_fees" not in p["guide"]:       # no fee guide: BASE reads the quarter's own management and franchise fees
            ctl.append((f"{p['quarter']} management and franchise fees", p["published"], lambda f, i=i: bump(f["prints"][i], "mf_fees_m", 20)))
        for name, key, v in () if p["guide"] is None else (("year's EPS guide", "eps", [8.0, 9.0]), ("year's fee guide", "fees", [50.0, 60.0]), ("quarter's fee guide", "q_fees", [50.0, 60.0]),
                             ("quarter's RevPAR guide", "q_revpar", [50.0, 60.0]), ("quarter's Adjusted EBITDA guide", "q_aebitda", [1.0, 2.0])):
            if key not in p["guide"]:
                continue
            if p["guide"][key] is None:      # a RevPAR guide in words
                key, v = "q_revpar_words", "CONTROL"
            ctl.append((f"{p['quarter']} {name}", p["published"], lambda f, i=i, k=key, v=v: f["prints"][i]["guide"].update({k: v})))
        if p.get("comparison_note"):
            ctl.append((f"{p['quarter']} comparison note", p["published"], lambda f, i=i: f["prints"][i].update(comparison_note="CONTROL")))
        if p.get("no_guide_note"):
            ctl.append((f"{p['quarter']} words beside no guide", p["published"], lambda f, i=i: f["prints"][i].update(no_guide_note="CONTROL")))
        if (p["guide"] or {}).get("caveat"):
            ctl.append((f"{p['quarter']} outlook's caveat", p["published"], lambda f, i=i: f["prints"][i]["guide"].update(caveat="CONTROL")))
        if p.get("fy_actual"):   # superseded on every built date by the 10-K, which came on the release's day or the day after
            ctl.append((f"{p['quarter']} full year's EPS", p["published"], lambda f, i=i: f["prints"][i]["fy_actual"].update(note="CONTROL")))
    for k, x in enumerate(facts["guides"]):      # a withdrawal removed: the outlook it voids stands again
        ctl.append((f"withdrawal of {x['published']}", x["published"], lambda f, k=k: f["guides"].pop(k)))
    for k, dv in enumerate(facts["dividends"]):
        ctl.append((f"dividend of {dv['published']}", dv["published"], lambda f, k=k: f["dividends"][k].update(annual=9.0)))
    for k, b in enumerate(facts["buyback_programs"]):
        ctl.append((f"repurchase program of {b['published']}", b["published"], lambda f, k=k: f["buyback_programs"][k].update(text="CONTROL")))
    for k, d in enumerate(facts["deals"]):
        ctl.append((f"{d['deal'][:28]} {d['status']}", d["published"], lambda f, k=k: f["deals"][k].update(quote="CONTROL")))
    for k, v in enumerate(facts["history_vintages"]):
        if not v["eps_normalized"]:
            continue   # the S-1 and the prospectus: no EPS (their dates are refused by the gate)
        y = max(v["eps_normalized"], key=int)
        for z in v["eps_excluded"]:
            ctl.append((f"{v['source']} vintage FY{z} exclusion note", v["published"], lambda f, k=k, z=z: f["history_vintages"][k]["eps_excluded"].update({z: "CONTROL"})))
        ctl.append((f"{v['source']} vintage FY{y} EPS", v["published"],
                    lambda f, k=k, y=y: f["history_vintages"][k]["eps_normalized"].update({y: f["history_vintages"][k]["eps_normalized"][y] + 0.10})))
        ctl.append((f"{v['source']} vintage FY{y} revenue", v["published"],
                    lambda f, k=k, y=y: f["history_vintages"][k]["revenue_usd_b"].update({y: f["history_vintages"][k]["revenue_usd_b"][y] + 0.5})))
    for k, x in enumerate(facts["splits"]):       # shown from its effective date (the vintage's basis note and the sources)
        ctl.append((f"split effective {x['effective']}: its source", x["effective"], lambda f, k=k: f["splits"][k].update(source="HLT1")))
    for k, x in enumerate(facts["distributions"]):
        ctl.append((f"distributions effective {x['effective']}", x["effective"], lambda f, k=k: f["distributions"][k].update(name="CONTROL")))
    for k, x in enumerate(facts.get("listings", [])):
        ctl.append((f"listing effective {x['effective']}", x["effective"], lambda f, k=k: f["listings"][k].update(exchange="CONTROL")))
    live = {k: t["live_from"] for k, t in B.retro_tool.load_taxonomy()["themes"].items()}
    for k, r in enumerate(facts["theme_reads"]):
        ctl.append((f"{r['theme']} reading of {r['published']}", max(r["published"], live[r["theme"]]),
                    lambda f, k=k: f["theme_reads"][k].update(reading="CONTROL")))
    ctl = [c for c in ctl if a.match in c[0] and (dates[0] <= c[1] <= dates[-1] or a.start <= c[1] <= a.end)][part - 1::parts]
    bad = inert = 0
    for name, pub, fn in ctl:
        f = copy.deepcopy(facts)
        fn(f)
        m = models(f, dates, raw, spx, engine)
        changed = [d for d in dates if m[d] != base[d]]
        early = [d for d in changed if d < pub]
        first = next((d for d in dates if d >= pub), None)
        still = first is not None and first not in changed
        bad += bool(early)
        inert += still
        print(f"{'FAIL ' if early else 'inert' if still else 'ok   '}  {name:<40} published {pub}: {len(changed)} dates change "
              f"({changed[0] if changed else '-'} .. {changed[-1] if changed else '-'}), {len(early)} before it")
    print(f"{len(ctl)} controls on {len(dates)} dates; {bad} failed, {inert} inert")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
