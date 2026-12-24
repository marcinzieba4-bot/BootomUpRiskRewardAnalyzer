#!/usr/bin/env python3
"""How far each HLT 2022-2026 judgement call moves the classes: rebuild the 259 dates (2022-01-07 to 2026-12-18) with one encoding changed
(in memory, into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/hlt/sens_hlt_2226.py <scratch-out> [variant numbers, as 0,1,2]      # shares to run side by side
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
dates = B.earnings_weeks("2022-01-03", "2026-12-18", sorted(spx), facts0["prints"])
assert len(dates) == 259, len(dates)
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


new = lambda f: [v for v in f["history_vintages"] if v["published"] >= "2022"]
late = lambda f: [p for p in f["prints"] if p["published"] >= "2022"]
P = {p["quarter"]: p for p in facts0["prints"]}
# the company's adjusted figure of each year, as its Q4 releases print it (gen_hlt_2226.py's tables; FY2018 and FY2019 as redefined)
ADJ = {"2018": 3.42, "2019": 3.90, "2021": 2.08, "2022": 4.89, "2023": 6.21, "2024": 7.12, "2025": 8.11}


def guide_adjusted(f):
    for p in late(f):
        if p["guide"]:
            p["guide"]["eps"], p["guide"]["q_eps"] = p["guide"]["eps_adj"], p["guide"]["q_eps_adj"]


def history_adjusted(f):
    for v in [v for v in f["history_vintages"] if v["published"] >= "2021"]:
        v["eps_normalized"].update({y: e for y, e in ADJ.items() if y in v["eps_normalized"]})
        if "2017" in v["eps_normalized"]:
            v["eps_normalized"]["2017"] = 1.98


def out_of(years, since="2021"):
    def fn(f):
        for v in [v for v in f["history_vintages"] if v["published"] >= since]:
            for y in years:
                if v["eps_normalized"].pop(y, None) is not None:
                    v["eps_excluded"][y] = "variant"
                    v["one_off_tests"][y]["kept"] = False
    return fn


def year_out(y):
    """One year out of the history as if distorted: its days leave the P/E window; the year before stands while it is the latest."""
    def fn(f):
        out_of((y,))(f)
        for p in f["prints"]:
            a = p.get("fy_actual")
            if a and str(a["fy"]) == y:
                a.update(eps=None, excluded=True, excluded_note="variant", one_off_test={"kept": False})
    return fn


def fy20_in(f):
    for v in [v for v in f["history_vintages"] if v["published"] >= "2021"]:
        v["eps_normalized"]["2020"], v["eps_published"]["2020"] = 0.10, v["published"]
        v["eps_excluded"].pop("2020")
        v["one_off_tests"]["2020"]["kept"] = True


def quarter_guide(key):
    """BASE on another line of the next-quarter outlook: RevPAR (with the guided unit growth, or alone), Adjusted EBITDA against the year-ago quarter."""
    def fn(f):
        for p in late(f):
            g = p["guide"]
            if not g:
                continue
            if key == "ebitda":
                y, q = p["fy"] + (p["q"] == 4) - 1, p["q"] % 4 + 1
                r = [(x / P[f"Q{q} {y}"]["raw"]["aebitda_m"] - 1) * 100 for x in g["q_aebitda"]]
            else:
                rv = g["q_revpar"] or [0.0, 0.0]      # 'flat to modestly down' read as flat
                r = [a + b for a, b in zip(rv, g["units"])] if key == "units" else rv
            g.update(q_fees=r, fees=r, q_fees_quote="variant")
    return fn


def two_year(f):
    """The quarter's fee growth as the yearly rate against the same quarter two years before."""
    for p in f["prints"]:
        if p["published"] >= "2021-10" and p["quarter"] != "Q4 2017":
            now, old = p["raw"]["mf_fees_m"], P[f"Q{p['q']} {p['fy'] - 2}"]["raw"]["mf_fees_m"]
            p["raw"]["mf_fees_prior_m"] = now / (now / old) ** 0.5


def against_2019(f):
    for p in f["prints"]:
        if p["fy"] in (2021, 2022) and p["published"] >= "2021-10":
            now, old = p["raw"]["mf_fees_m"], P[f"Q{p['q']} 2019"]["raw"]["mf_fees_m"]
            p["raw"]["mf_fees_prior_m"] = now / (now / old) ** (1 / (p["fy"] - 2019))


def with_other(f):
    for p in f["prints"]:
        if "mf_fees_m" in p["raw"]:
            p["raw"]["mf_fees_m"], p["raw"]["mf_fees_prior_m"] = p["raw"]["fees_m"], p["raw"]["fees_prior_m"]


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
OLD = ("2011", "2012", "2013", "2014", "2015")
V = [("the company's adjusted EPS in the guides and the history", edit(guide_adjusted, history_adjusted), engine0),
     ("adjusted guides beside the GAAP history (the MAR reading)", edit(guide_adjusted), engine0),
     ("FY2021 out of the history (the recovery year)", edit(year_out("2021")), engine0),
     ("FY2020 in the history at the company's $0.10", edit(fy20_in), engine0),
     ("FY2012-FY2015 out (no year with the spun-off businesses)", edit(out_of(OLD)), engine0),
     ("FY2012-FY2016 out (no price with the spun-off businesses either)", edit(out_of((*OLD, "2016"))), engine0),
     ("Yahoo's whole factor of 2017-01-04 kept", facts0, engine0, cut_raw),
     ("BASE on the next quarter's RevPAR guide", edit(quarter_guide("revpar")), engine0),
     ("BASE on the next quarter's RevPAR guide and the guided unit growth", edit(quarter_guide("units")), engine0),
     ("BASE on the next quarter's Adjusted EBITDA guide against the year-ago quarter", edit(quarter_guide("ebitda")), engine0),
     ("fee growth of Q3 2021 to Q4 2022 at its yearly rate since 2019", edit(against_2019), engine0),
     ("fee growth at its two-year yearly rate throughout", edit(two_year), engine0),
     ("BASE on the latest quarter's fees with other revenues", edit(with_other), engine0),
     ("BASE on the latest quarter's total revenue growth", facts0, fwd_on("sales_pct")),
     ("FY2024 out (a $278 million tax benefit, under half its net income)", edit(year_out("2024")), engine0),
     ("every signal at its BEAR value", facts0, signals_at(0)),
     ("every signal at its XBULL value", facts0, signals_at(3)),
     ("BEAR held at the seam's rate after the FY2025 10-K drops 2015", facts0, engine0.replace('"BEAR":  min([0.0] + EPS_YOY),', '"BEAR":  1.16 / 2.44 - 1,'))]
assert V[-1][2] != engine0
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
