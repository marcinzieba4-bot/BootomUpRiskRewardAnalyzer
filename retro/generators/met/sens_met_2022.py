#!/usr/bin/env python3
"""How far each MET 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (into a scratch folder)
and classify offline with retro_tool's own classifier. No outcome is read. The helpers are those of sens_met.py.

    python3 retro/generators/met/sens_met_2022.py <scratch-out> [part/parts]     # e.g. 1/3: a third of the variants, to run in turn
"""
import contextlib
import io
import multiprocessing
import os
import runpy
import shutil
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sens_met as S  # noqa: E402

B, T, facts0, engine0, facts_with, variant, set_eps = S.B, S.T, S.facts0, S.engine0, S.facts_with, S.variant, S.set_eps
OUT = sys.argv[1]
part, parts = map(int, (sys.argv[2] if len(sys.argv) > 2 else "1/1").split("/"))
dates = B.weekly_dates("2022-01-03", "2026-12-18", sorted(S.raw), facts0["prints"])
assert len(dates) == 259
RECAST, TENK23 = "2023-04-18", "2024-02-16"


def drop(y, text="left out"):
    """A year taken out of the history."""
    def fn(f):
        for v in f["history_vintages"]:
            if y in v["eps_normalized"]:
                del v["eps_normalized"][y]
                v["eps_excluded"] = {**v["eps_excluded"], y: text}
        for p in f["prints"]:
            a = p.get("fy_actual")
            if a and str(a["fy"]) == y:
                a.update(eps_normalized=None, excluded_note=text)
    return fn


def operating(f):
    """The company's adjusted ('operating' until 2017) earnings per share, each as its own year's release prints it; 2022 on the standard of 2023 once restated."""
    set_eps(f, {"2011": 4.38, "2012": 5.28, "2013": 5.63, "2014": 5.74, "2015": 4.86, "2016": 3.67, "2017": 3.93, "2018": 5.39, "2019": 6.11, "2020": 6.16, "2021": 9.15, "2022": 7.16,
                "2023": 7.25, "2024": 8.15, "2025": 8.83}, first={"2022": 6.85})
    for v in f["history_vintages"]:
        if v["published"] == "2023-02-24":
            v["eps_normalized"]["2022"] = 6.85


def net_income(f):
    """Net income per share as the 10-Ks print it, discontinued operations in (they differ to 2017 only)."""
    set_eps(f, {"2011": 5.76, "2012": 1.12, "2013": 2.91, "2014": 5.42, "2015": 4.62, "2016": 0.67, "2017": 3.62})


def no_supplement(f):
    f["history_vintages"] = [v for v in f["history_vintages"] if v["published"] != RECAST]


def old_standard(f):
    """No restated figure used: 2021 and 2022 at their first 10-Ks' $7.31 and $2.91."""
    no_supplement(f)
    set_eps({"history_vintages": [v for v in f["history_vintages"] if v["published"] >= TENK23], "prints": []}, {"2021": 7.31, "2022": 2.91})


def new_only(f):
    """From the FY2023 10-K on, only the years on the standard of 2023."""
    for v in f["history_vintages"]:
        if v["published"] >= TENK23:
            v["pe_window_start"] = "2021-01-01"
            for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "eps_sources", "shares_sources"):
                v[k] = {y: x for y, x in v[k].items() if int(y) >= 2021}


def q4_restated(f):
    """Q4 2022 as the supplement restates it, against the year-ago quarter on the older standard."""
    p = next(p for p in f["prints"] if p["quarter"] == "Q4 2022")
    r = dict(p["raw"], revenue_m=15608, revenue_prev_q_m=22283, premiums_m=9005, fees_m=1266, other_m=627, nii_m=4464, benefits_m=9115, pretax_m=2026, bvps=33.45)
    p["restated"] = [{"published": RECAST, "source": "ME175", "raw": r, **B.derived(r), "bvps_now": 33.45, "eps_q": 1.96, "op_eps_q": 1.59, "rows": []}]


REM = {"Q1 2023": (-9, -41), "Q2 2023": (-16, -1), "Q3 2023": (-17, 136), "Q4 2023": (-3, 20), "Q1 2024": (-22, -9), "Q2 2024": (-10, -16), "Q3 2024": (-132, -17), "Q4 2024": (-42, -3),
       "Q1 2025": (-31, -22), "Q2 2025": (5, -10), "Q3 2025": (-159, -132), "Q4 2025": (35, -42), "Q1 2026": (-13, -31), "Q2 2026": (18, 5), "Q3 2026": (138, -159)}


def remeasured(f):
    """Benefits with the policyholder liability remeasurement line in, which the older statement had inside them."""
    for p in f["prints"]:
        if p["quarter"] in REM:
            p["raw"]["benefits_m"] += REM[p["quarter"]][0]
            p["raw"]["benefits_prior_m"] += REM[p["quarter"]][1]
            p.update(B.derived(p["raw"]))


def no_transfer(f):
    """Q3 2022 without the $8.5B of pension transfer premiums, Q3 2023 without its $1.5B and the year-ago $8.5B (release of 2023-11-01); benefits by the same amounts."""
    for q, a, b in (("Q3 2022", 8500, 0), ("Q3 2023", 1500, 8500)):
        p = next(p for p in f["prints"] if p["quarter"] == q)
        for k in ("premiums", "benefits", "revenue"):
            p["raw"][f"{k}_m"] -= a
            p["raw"][f"{k}_prior_m"] -= b
        p.update(B.derived(p["raw"]))


UNDO = '    undo = lambda d: math.prod(x["yahoo_factor"][0] / x["yahoo_factor"][1] for x in dists if d < x["effective"])\n'
WINL = '(not h["pe_window_start"] or d >= h["pe_window_start"])]\n'
V = {
    "main": (facts0, engine0, B),
    "EPS at the company's adjusted (operating) earnings": (facts_with(operating), engine0, B),
    "EPS at net income per share, discontinued operations in": (facts_with(net_income), engine0, B),
    "2023 left out for the losses on the reinsured assets (2022 stands to the Q4 2024 release)": (facts_with(drop("2023")), engine0, B),
    "2023 at $3.10, without those losses (derived)": (facts_with(lambda f: set_eps(f, {"2023": 3.10})), engine0, B),
    "the supplement of 2023-04-17 unused (2022 at $2.91 to the Q4 2023 release)": (facts_with(no_supplement), engine0, B),
    "no figure restated for the standard of 2023 used": (facts_with(old_standard), engine0, B),
    "only the years on the standard of 2023, from the FY2023 10-K on": (facts_with(new_only), engine0, B),
    "Q4 2022 as restated, against the older standard's year-ago quarter": (facts_with(q4_restated), engine0, B),
    "2012 left out": (facts_with(drop("2012")), engine0, B),
    "the distribution read as a split (Yahoo's factor kept)": (facts0, engine0, variant((UNDO, "    undo = lambda d: 1.0\n"))),
    "the P/E window from the distribution on": (facts0, engine0, variant((WINL, WINL + '    window = [d for d in window if not dists or d >= dists[-1]["effective"]]\n'))),
    "a five-year P/E window": (facts0, engine0, variant((S.WIN, S.WIN.replace("10)", "5)")))),
    "BASE on premiums, fees and other revenues": (facts0, engine0, variant((S.FWD, '    fwd = [latest["pfo_pct"]] * 2\n'))),
    "Q3 2022 and Q3 2023 without the pension transfers": (facts_with(no_transfer), engine0, B),
    "a flat share history": (facts_with(S.flat), engine0, B),
    "book value without accumulated other comprehensive income": (facts_with(S.ex_aoci), engine0, B),
    "benefits with the liability remeasurement line in": (facts_with(remeasured), engine0, B),
    "the benefit signal at BASE": (facts0, S.signals((None, "240.0", None, None, None)), B),
    "every data signal at its BEAR value": (facts0, S.signals(("-6.0", "630.0", "-15.0", "-4.0", "-680.0")), B),
    "every data signal at its XBULL value": (facts0, S.signals(("32.0", "-530.0", "21.0", "18.0", "300.0")), B),
}


def job(i):
    f, e, mod = list(V.values())[i]
    out, res = os.path.join(OUT, f"x{part}_{i}"), {}
    shutil.rmtree(out, ignore_errors=True)
    for d in dates:
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            mod.build(d, f, S.raw, S.spx, e, out)
            buf.seek(0), buf.truncate()
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], S.tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    shutil.rmtree(out)
    return res


if __name__ == "__main__":
    todo = [i for i in range(1, len(V)) if i % parts == part - 1]
    with multiprocessing.get_context("fork").Pool(4) as pool:
        base, *rest = pool.map(job, [0] + todo, chunksize=1)
    print("main:", dict(Counter(x[0] for x in base.values())), dict(Counter(x[1] for x in base.values())), flush=True)
    for i, r in zip(todo, rest):
        ch = [d for d in dates if r[d][0] != base[d][0]]
        print(f"{list(V)[i]}: {len(ch)} classes, {sum(r[d][1] != base[d][1] for d in dates)} tiers {dict(Counter(f'{base[d][0]}->{r[d][0]}' for d in ch))} {(ch[0], ch[-1]) if ch else ''}")
