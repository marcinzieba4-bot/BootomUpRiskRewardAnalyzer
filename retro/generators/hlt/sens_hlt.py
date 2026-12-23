#!/usr/bin/env python3
"""How far each HLT 2014-2017 judgement call moves the classes: rebuild the 201 built dates (2014-02-28 to 2017-12-29) with one encoding
changed (in memory, into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/hlt/sens_hlt.py <scratch-out> [variant numbers, as 0,1,2]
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
hlt = B.trading_days("HLT")
upto = lambda d: {k: c for k, c in hlt.items() if k <= d}
weekly = B.earnings_weeks("2014-02-24", "2017-12-31", sorted(spx), facts0["prints"])
dates = [d for d in weekly if not B.gate(d, facts0, upto(d))]
assert len(dates) == 201 and dates[0] == "2014-02-28", (len(dates), dates[0])
tax = T.load_taxonomy()


def classify_all(facts, engine, tag, late_raw=None):
    out, res = os.path.join(OUT, tag), {}
    shutil.rmtree(out, ignore_errors=True)
    for d in dates:
        with contextlib.redirect_stdout(io.StringIO()):
            B.build(d, facts, late_raw if late_raw and d >= "2017-01-04" else raw, spx, engine, out)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    shutil.rmtree(out, ignore_errors=True)
    return res


def diff(a, b):
    mv, ch = {}, [d for d in a if a[d][0] != b[d][0]]
    for d in ch:
        mv[f"{a[d][0]}->{b[d][0]}"] = mv.get(f"{a[d][0]}->{b[d][0]}", 0) + 1
    return len(ch), sum(a[d][1] != b[d][1] for d in a), mv, (ch[0], ch[-1]) if ch else ""


def signals_at(col):
    """Every signal (the theme slot aside) at its BEAR (0) or XBULL (3) value."""
    e = engine0
    for k, key in (("revpar", "revpar_pct"), ("fees", "fees_pct"), ("revenue", "sales_pct"), ("occupancy", "occupancy_bp"),
                   ("ebitda_margin", "ebitda_margin_bp")):
        old = f'float(LATEST["{key}"])'
        assert e.count(old) == 1, key
        v = B.ENGINE_THRESHOLDS[k][col]
        e = e.replace(old, repr(float(min(v, B.ENGINE_THRESHOLDS[k][1] - 1) if col == 0 else v)))
    return e


def edit(fn):
    f = copy.deepcopy(facts0)
    fn(f)
    return f


def vints(f):
    return [v for v in f["history_vintages"] if v["eps_normalized"]]


def gaap(f):
    """GAAP EPS in every year but 2015 and 2016, whose GAAP figures one tax item each decides (the company's figure stays there)."""
    for v in vints(f):
        for y in v["eps_normalized"]:
            if y < "2015" and v["source"] != "HLT26":
                v["eps_normalized"][y] = v["eps_gaap"][y]
                v["eps_published"][y] = v["gaap_published"].get(y, v["published"])


def no_2011(f):
    """2011 out of the history, its revenues and share count too (the mirror test read on its benefits alone)."""
    for v in vints(f):
        for k in ("eps_normalized", "eps_gaap", "one_off_tests", "revenue_usd_b", "diluted_shares_m"):
            v[k].pop("2011", None)


def recast_gaap(f):
    """The recast vintage on its GAAP figures of continuing operations, by the DHR reading: 2012, 2013 and 2016 are losses and 2015 fails the mirror
    test (a tax benefit of $640 million), so 2011 (with the two businesses) and 2014 stay."""
    v = f["history_vintages"][-1]
    for y in ("2012", "2013", "2015", "2016"):
        v["eps_normalized"].pop(y)
        v["eps_excluded"][y] = "variant"
        v["one_off_tests"][y]["kept"] = False
    v["eps_normalized"]["2014"], v["eps_published"]["2014"] = v["eps_gaap"]["2014"], v["published"]


def no_seam(f):
    """The recast vintage's revenues from 2012 only (without 2011's, which hold the two businesses)."""
    f["history_vintages"][-1]["revenue_usd_b"].pop("2011")


def ipo_shares(f):
    """The share counts from 2014, the first full year after the offering (none two years apart before the FY2015 10-K: no buyback)."""
    for v in vints(f):
        n = {y: c for y, c in v["diluted_shares_m"].items() if y >= "2014"}
        last = max(v["diluted_shares_m"])
        v["diluted_shares_m"] = n if len(n) > 1 else {last: v["diluted_shares_m"][last]}


def as_reported(f):
    """The 2017 quarters against the year-ago figures as reported (without the fees Park now pays), not pro forma."""
    for p in f["prints"]:
        if p["raw"].get("as_reported"):
            p["raw"].update(p["raw"]["as_reported"])
            p.update(B.derived(p["raw"]))


def year_guide(f):
    """BASE on the year's fee guide, not the next quarter's."""
    for p in f["prints"]:
        p["guide"]["q_fees"] = p["guide"]["fees"]


# Yahoo's whole factor kept: the prices before 2017-01-04 without the value of the spun-off businesses, on the dates from that day
cut_raw = {d: (tuple(v / (3000 / 2052) for v in c) if d < "2017-01-04" else c) for d, c in raw.items()}


base = classify_all(facts0, engine0, "main" + (sys.argv[2][0] if len(sys.argv) > 2 else ""))
for n in (0, 1):
    c = {}
    for d in dates:
        c[base[d][n]] = c.get(base[d][n], 0) + 1
    print("main:", c)
FWD = "FWD_MID           = sum(FWD_GUIDE) / 2 / 100"
assert engine0.count(FWD) == 1
V = {"GAAP EPS to 2014 instead of the company's figures": (edit(gaap), engine0),
     "2011 left out of the history": (edit(no_2011), engine0),
     "the recast 8-K's GAAP figures of continuing operations from 2017-05-25": (edit(recast_gaap), engine0),
     "the recast 8-K's revenues without the 2011 seam": (edit(no_seam), engine0),
     "the share counts from 2014 only": (edit(ipo_shares), engine0),
     "the 2017 quarters against 2016 as reported, not pro forma": (edit(as_reported), engine0),
     "BASE on the year's fee guide": (edit(year_guide), engine0),
     "BASE on the latest quarter's fee growth": (facts0, engine0.replace(FWD, 'FWD_MID           = LATEST["fees_pct"] / 100')),
     "BASE on the latest quarter's total revenue growth": (facts0, engine0.replace(FWD, 'FWD_MID           = LATEST["sales_pct"] / 100')),
     "Yahoo's whole factor of 2017-01-04 kept": (facts0, engine0, cut_raw),
     "every signal at its BEAR value": (facts0, signals_at(0)), "every signal at its XBULL value": (facts0, signals_at(3))}
PICK = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else range(len(V))    # a share of the variants, to run side by side
V = {n: V[n] for k, n in enumerate(V) if k in PICK}
for name, (f, e, *r) in V.items():
    n, nt, mv, span = diff(base, classify_all(f, e, f"v{PICK[0]}", *r))
    print(f"{name}: {n} classes, {nt} tiers {mv} {span}", flush=True)
if 0 in PICK:   # the gate: the prospectus's pro forma 2012 EPS counted as a year
    def pro_forma(f):
        for v in f["history_vintages"][:2]:
            v["periods"]["2012"]["eps_diluted"] = v["periods"]["2012"]["eps_pro_forma"]
    f = edit(pro_forma)
    wk = B.weekly_dates("2013-12-12", B.PRE_PRINT_END, sorted(spx))
    gain = [d for d in wk if B.gate(d, facts0, upto(d)) and not B.gate(d, f, upto(d))]
    print(f"the pro forma 2012 EPS counted: {len(gain)} more dates pass the gate ({gain[0]} .. {gain[-1]})")
