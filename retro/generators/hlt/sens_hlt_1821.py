#!/usr/bin/env python3
"""How far each HLT 2018-2021 judgement call moves the classes: rebuild the 209 dates (2018-01-05 to 2021-12-31) with one encoding changed
(in memory, into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/hlt/sens_hlt_1821.py <scratch-out> [variant numbers, as 0,1,2]      # shares to run side by side
"""
import contextlib
import copy
import io
import json
import os
import runpy
import shutil
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_hlt as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series  # noqa: E402

with open(B.FACTS, encoding="utf-8") as fh:
    facts0 = json.load(fh)
with open(B.ENGINE, encoding="utf-8") as fh:
    engine0 = fh.read()
raw, spx = load_series("HLT"), load_series("^GSPC")
dates = B.earnings_weeks("2018-01-01", "2021-12-31", sorted(spx), facts0["prints"])
assert len(dates) == 209, len(dates)
tax = T.load_taxonomy()


def classify_all(facts, engine, tag, prices=raw):
    out, res = os.path.join(OUT, tag), {}
    shutil.rmtree(out, ignore_errors=True)
    for d in dates:
        with contextlib.redirect_stdout(io.StringIO()):
            B.build(d, facts, prices, spx, engine, out)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    shutil.rmtree(out, ignore_errors=True)
    return res


def edit(*fns):
    f = copy.deepcopy(facts0)
    for fn in fns:
        fn(f)
    return f


new = lambda f: [v for v in f["history_vintages"] if v["published"] >= "2018"]
late = lambda f: [p for p in f["prints"] if p["published"] >= "2018"]
P = {p["quarter"]: p for p in facts0["prints"]}
ADJ = {2018: P["Q4 2018"], 2019: P["Q4 2019"]}


def guide_adjusted(f):
    for p in late(f):
        if p["guide"]:
            p["guide"]["eps"], p["guide"]["q_eps"] = p["guide"]["eps_adj"], p["guide"]["q_eps_adj"]


def history_adjusted(f):
    """The company's adjusted figures as last printed by the vintage's date: FY18 $2.79, then $3.42 redefined; FY19 $3.90 (the Q4 releases)."""
    for v in new(f):
        n = v["eps_normalized"]
        if "2018" in n:
            n["2018"], n["2017"] = (2.79 if v["check_year"] == 2018 else 3.42), 1.98
        if "2019" in n:
            n["2019"] = 3.90


def fy20_in(f):
    v = new(f)[-1]
    v["eps_normalized"]["2020"], v["eps_published"]["2020"] = 0.10, v["published"]
    v["eps_excluded"].pop("2020")
    v["one_off_tests"]["2020"]["kept"] = True


def fy17(value):
    def fn(f):
        for v in new(f)[1:]:
            if value is None:
                v["eps_normalized"].pop("2017")
                v["eps_excluded"]["2017"] = "variant"
                v["one_off_tests"]["2017"]["kept"] = False
            else:
                v["eps_normalized"]["2017"] = value
    return fn


def fy16_kept(f):
    for v in new(f):
        v["eps_normalized"]["2016"], v["eps_published"]["2016"] = 2.68, "2017-02-15"


def out_of(years):
    def fn(f):
        for v in new(f):
            for y in years:
                if v["eps_normalized"].pop(y, None) is not None:
                    v["eps_excluded"][y] = "variant"
                    v["one_off_tests"][y]["kept"] = False
    return fn


def fy14_gaap(f):
    for v in new(f):
        v["eps_normalized"]["2014"], v["eps_published"]["2014"] = v["eps_gaap"]["2014"], v["gaap_published"]["2014"]


def year_guide(f):
    for p in late(f):
        if p["guide"]:
            p["guide"]["q_fees"] = p["guide"]["fees"]


def against_2019(f):
    for p in f["prints"]:
        if p["fy"] == 2021:
            p["raw"]["mf_fees_prior_m"] = P[f"Q{p['q']} 2019"]["raw"]["mf_fees_m"]


def with_other(f):
    for p in late(f):
        p["raw"]["mf_fees_m"], p["raw"]["mf_fees_prior_m"] = p["raw"]["fees_m"], p["raw"]["fees_prior_m"]


def as_reported(f):
    p = next(p for p in f["prints"] if p["quarter"] == "Q4 2017")
    p["raw"].update(p["raw"]["as_reported"])
    p.update(B.derived(p["raw"]))


def signals_at(col):
    """Every signal (the theme slot aside) at its BEAR (0) or XBULL (3) value."""
    e = engine0
    for k, key in (("revpar", "revpar_pct"), ("fees", "fees_pct"), ("revenue", "sales_pct"), ("occupancy", "occupancy_bp"), ("ebitda_margin", "ebitda_margin_bp")):
        old = f'float(LATEST["{key}"])'
        assert e.count(old) == 1, key
        v = B.ENGINE_THRESHOLDS[k][col]
        e = e.replace(old, repr(float(min(v, B.ENGINE_THRESHOLDS[k][1] - 1) if col == 0 else v)))
    return e


FWD = "FWD_MID           = sum(FWD_GUIDE) / 2 / 100"
assert engine0.count(FWD) == 1
fwd_on = lambda key: engine0.replace(FWD, f'FWD_MID           = LATEST["{key}"] / 100')
cut_raw = {d: (tuple(v / (3000 / 2052) for v in c) if d < "2017-01-04" else c) for d, c in raw.items()}
V = [("the company's adjusted EPS in the guides and the history", edit(guide_adjusted, history_adjusted), engine0),
     ("adjusted guides beside the GAAP history (the MAR reading)", edit(guide_adjusted), engine0),
     ("FY2020 in the history at the company's $0.10", edit(fy20_in), engine0),
     ("adjusted EPS throughout, FY2020's $0.10 included", edit(guide_adjusted, history_adjusted, fy20_in), engine0),
     ("FY2017 at the new standard's GAAP $3.32 from the FY2018 10-K", edit(fy17(3.32)), engine0),
     ("FY2017 out of the history from the FY2018 10-K", edit(fy17(None)), engine0),
     ("FY2016 kept at $2.68, with the spun-off businesses", edit(fy16_kept), engine0),
     ("FY2011-FY2015 out (no year with the spun-off businesses)", edit(out_of(("2011", "2012", "2013", "2014", "2015"))), engine0),
     ("GAAP EPS of continuing operations for FY2012-FY2015 (losses and FY2015's tax benefit out)", edit(out_of(("2012", "2013", "2015")), fy14_gaap), engine0),
     ("Yahoo's whole factor of 2017-01-04 kept", facts0, engine0, cut_raw),
     ("BASE on the year's fee guide", edit(year_guide), engine0),
     ("BASE on the latest quarter's fees and other revenues", facts0, fwd_on("fees_pct")),
     ("BASE on the latest quarter's total revenue growth", facts0, fwd_on("sales_pct")),
     ("the withdrawal ignored: the February 2020 outlook stands while no other is given",
      edit(lambda f: f["guides"].clear(), lambda f: [p.update(guide=P["Q4 2019"]["guide"] | {"quarter": f"Q{p['q'] % 4 + 1} 2020"}) for p in f["prints"] if p["fy"] == 2020 and p["q"] < 4]), engine0),
     ("2021's fee growth against the same quarter of 2019", edit(against_2019), engine0),
     ("the no-guide BASE on fees with other revenues", edit(with_other), engine0),
     ("the Q4 2017 quarter against 2016 as reported, not pro forma", edit(as_reported), engine0),
     ("every signal at its BEAR value", facts0, signals_at(0)),
     ("every signal at its XBULL value", facts0, signals_at(3))]
PICK = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else range(len(V))
base = classify_all(facts0, engine0, f"main{PICK[0]}")
if 0 in PICK:
    for n in (0, 1):
        c = {}
        for d in dates:
            c[base[d][n]] = c.get(base[d][n], 0) + 1
        print("main:", c, flush=True)
for k in PICK:
    name, f, e, *r = V[k]
    b = classify_all(f, e, f"v{k}", *r)
    ch, mv = [d for d in dates if base[d][0] != b[d][0]], {}
    for d in ch:
        mv[f"{base[d][0]}->{b[d][0]}"] = mv.get(f"{base[d][0]}->{b[d][0]}", 0) + 1
    print(f"[{k}] {name}: {len(ch)} classes, {sum(base[d][1] != b[d][1] for d in dates)} tiers {mv} {(ch[0], ch[-1]) if ch else ''}", flush=True)
