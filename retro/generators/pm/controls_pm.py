#!/usr/bin/env python3
"""Controls for the PM models (retro/README.md, "PM"): alter one value of each dated fact, rebuild every built date into a scratch
folder, and require that no model dated before the fact's publication changes and that the first weekly date on or after it does.

    python3 retro/generators/pm/controls_pm.py [--from 2008-01-01] [--to 2013-12-31] [--facts-after DATE]

One control per fact (PM 2022-2026 adds each guide's adjusted operating income margin step (+50 bp on both ends) and each print's
volume note, a display text; PM 2018-2021 adds each guide's net revenue growth range or point (+1 point on both ends) and, where a guide
gives no EPS field, its bound's or withdrawal's words; PM 2014-2017 adds each Q1-Q3 2017 print's cigarettes-and-heated-tobacco volume, a display figure, and each
forecast's revenue words; PM 2010-2013 adds each 8-K guide revision, each repurchase program's text and each theme reading, the latter
effective from the theme's live date): each print's cigarette volume (raw and its growth re-derived), each print's fiscal-year EPS guide (+0.10 on both
ends; the first print's growth guide on its base), the Q2 2008 revision's volume, each restatement's EPS (+0.10), each Q4 print's
full-year EPS (+0.10, its one-off test kept), each guide in words (its quote), each declared dividend (+$0.10 a year), each vintage's
last EPS (+0.10) and its last revenue (+0.5B). Nothing on disk changes; the fact sheet is altered in memory only.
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
import build_pm as B  # noqa: E402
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
    ap.add_argument("--from", dest="start", default="2008-01-01")
    ap.add_argument("--to", dest="end", default="2026-11-27")
    ap.add_argument("--facts-after", default="0000-00-00")
    a = ap.parse_args()
    facts = json.load(open(B.FACTS, encoding="utf-8"))
    engine = open(B.ENGINE, encoding="utf-8").read()
    raw, spx = load_series("PM"), load_series("^GSPC")
    days = sorted(spx)
    pm = B.trading_days("PM")
    weekly = B.earnings_weeks(max(a.start, "2008-03-31"), a.end, days, facts["prints"])
    dates = [d for d in weekly if not B.gate(d, facts, {k: c for k, c in pm.items() if k <= d})]
    base = models(facts, dates, raw, spx, engine)
    ctl = []

    def bump_vol(x):
        x["raw"]["vol_m"] += 10000
        x.update(B.derived(x["raw"]))

    for i, p in enumerate(facts["prints"]):
        ctl.append((f"{p['quarter']} cigarette volume", p["published"], lambda f, i=i: bump_vol(f["prints"][i])))
        if "vol_cig_htu_m" in p["raw"]:
            ctl.append((f"{p['quarter']} cigarettes and HTU", p["published"],
                        lambda f, i=i: f["prints"][i]["raw"].update(vol_cig_htu_m=f["prints"][i]["raw"]["vol_cig_htu_m"] + 1000)))
        if p["guide"].get("revenue_words"):
            ctl.append((f"{p['quarter']} revenue words", p["published"],
                        lambda f, i=i: f["prints"][i]["guide"].update(revenue_words="CONTROL")))
        if p["guide"].get("eps_growth"):
            def gg(f, i=i):
                g = f["prints"][i]["guide"]
                g["eps_base"][1] += 0.10
                g["eps"] = [round(g["eps_base"][1] * (1 + x / 100), 4) for x in g["eps_growth"]]
            ctl.append((f"{p['quarter']} EPS growth guide's base", p["published"], gg))
        elif p["guide"]["eps"] is None:   # (PM 2018-2021) a bound or a withdrawal: its words
            key = "eps_bound" if p["guide"].get("eps_bound") else "withdrawn"
            ctl.append((f"{p['quarter']} EPS {key.replace('eps_', '')} words", p["published"],
                        lambda f, i=i, key=key: f["prints"][i]["guide"].update({key: "CONTROL"})))
        else:
            ctl.append((f"{p['quarter']} EPS guide", p["published"],
                        lambda f, i=i: f["prints"][i]["guide"].update(eps=[x + 0.10 for x in f["prints"][i]["guide"]["eps"]])))
        if p["guide"].get("margin_step_bp"):   # (PM 2022-2026) the guided margin step
            ctl.append((f"{p['quarter']} margin step guide", p["published"],
                        lambda f, i=i: f["prints"][i]["guide"].update(margin_step_bp=[x + 50 for x in f["prints"][i]["guide"]["margin_step_bp"]])))
        if p.get("vol_note"):
            ctl.append((f"{p['quarter']} volume note", p["published"], lambda f, i=i: f["prints"][i].update(vol_note="CONTROL")))
        if p["guide"].get("rev_growth"):
            ctl.append((f"{p['quarter']} revenue growth guide", p["published"],
                        lambda f, i=i: f["prints"][i]["guide"].update(rev_growth=[x + 1 for x in f["prints"][i]["guide"]["rev_growth"]])))
        for k, r in enumerate(p.get("restated", [])):
            ctl.append((f"{p['quarter']} revision volume", r["published"], lambda f, i=i, k=k: bump_vol(f["prints"][i]["restated"][k])))
        for k, w in enumerate(p.get("guide_words", [])):
            ctl.append((f"{p['quarter']} guide words", w["published"],
                        lambda f, i=i, k=k: f["prints"][i]["guide_words"][k].update(quote="CONTROL")))
        if "fy_actual" in p:
            def fye(f, i=i):
                a_ = f["prints"][i]["fy_actual"]
                a_["eps_gaap"] += 0.10
                a_["one_off_test"]["eps_gaap"] = a_["eps_gaap"]
            ctl.append((f"{p['quarter']} full-year EPS", p["published"], fye))
    for k, r in enumerate(facts["restatements"]):
        ctl.append((f"restatement of FY{r['fy']} ({r['source']})", r["published"],
                    lambda f, k=k: f["restatements"][k].update(eps_diluted=f["restatements"][k]["eps_diluted"] + 0.10)))
    for k, w in enumerate(facts["guide_words"]):
        ctl.append((f"guide words of {w['published']}", w["published"], lambda f, k=k: f["guide_words"][k].update(quote="CONTROL")))
    for k, dv in enumerate(facts["dividends"]):
        ctl.append((f"dividend of {dv['published']}", dv["published"],
                    lambda f, k=k: f["dividends"][k].update(annual=f["dividends"][k]["annual"] + 0.10)))
    for k, v in enumerate(facts["history_vintages"]):
        y = max(v["eps_normalized"], key=int)
        ctl.append((f"{v['source']} vintage FY{y} EPS", v["published"],
                    lambda f, k=k, y=y: f["history_vintages"][k]["eps_normalized"].update({y: f["history_vintages"][k]["eps_normalized"][y] + 0.10})))
        y = max(v["revenue_usd_b"], key=int)
        ctl.append((f"{v['source']} vintage FY{y} revenue", v["published"],
                    lambda f, k=k, y=y: f["history_vintages"][k]["revenue_usd_b"].update({y: f["history_vintages"][k]["revenue_usd_b"][y] + 0.5})))
    for k, g in enumerate(facts.get("guides", [])):   # PM 2010-2013: the numeric 8-K revisions of the year's range
        if g["eps"] is None:   # (PM 2018-2021) a bound: its words
            ctl.append((f"8-K bound of {g['published']}", g["published"], lambda f, k=k: f["guides"][k].update(eps_bound="CONTROL")))
        else:
            ctl.append((f"8-K guide of {g['published']}", g["published"],
                        lambda f, k=k: f["guides"][k].update(eps=[x + 0.10 for x in f["guides"][k]["eps"]])))
        if g.get("rev_growth"):
            ctl.append((f"8-K revenue guide of {g['published']}", g["published"],
                        lambda f, k=k: f["guides"][k].update(rev_growth=[x + 1 for x in f["guides"][k]["rev_growth"]])))
    for k, b in enumerate(facts.get("buyback_programs", [])):
        ctl.append((f"repurchase program of {b['published']}", b["published"],
                    lambda f, k=k: f["buyback_programs"][k].update(text="CONTROL")))
    live = {k: t["live_from"] for k, t in B.retro_tool.load_taxonomy()["themes"].items()}
    for k, r in enumerate(facts.get("theme_reads", [])):   # effective from the theme's live date (PM 2014-2017: each theme's own)
        ctl.append((f"{r['theme']} reading of {r['published']}", max(r["published"], live[r["theme"]]),
                    lambda f, k=k: f["theme_reads"][k].update(reading="CONTROL")))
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
        print(f"{('inert' if inert else 'ok   ') if ok else 'FAIL '}  {name:<40} published {pub}: {len(changed)} dates change "
              f"({changed[0] if changed else '-'} .. {changed[-1] if changed else '-'}), {len(early)} before it")
    print(f"{len(ctl)} controls on {len(dates)} dates; {bad} failed")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
