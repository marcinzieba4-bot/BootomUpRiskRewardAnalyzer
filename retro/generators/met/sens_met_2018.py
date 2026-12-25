#!/usr/bin/env python3
"""How far each MET 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (into a scratch folder)
and classify offline with retro_tool's own classifier. No outcome is read. The helpers are those of sens_met.py.

    python3 retro/generators/met/sens_met_2018.py <scratch-out> [part/parts]     # e.g. 1/3: a third of the variants, to run in turn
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
dates = B.weekly_dates("2018-01-01", "2021-12-31", sorted(S.raw), facts0["prints"])
assert len(dates) == 209
RELEASE, TENK = "2018-02-14", "2018-03-02"


def keep(y, e):
    """A year left out of the history put back in at a given EPS."""
    def fn(f):
        for v in f["history_vintages"]:
            if y in v["eps_excluded"]:
                v["eps_excluded"] = {k: x for k, x in v["eps_excluded"].items() if k != y}
                v["eps_normalized"] = dict(sorted({**v["eps_normalized"], y: e}.items()))
    return fn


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
    """The company's operating (from 2018 'adjusted') earnings per share, each as its own year's release prints it; 2016 without the separated business."""
    keep("2009", 2.87)(f)
    set_eps(f, {"2003": 2.83, "2004": 3.36, "2005": 4.30, "2006": 5.21, "2007": 6.00, "2008": 3.62, "2010": 4.38, "2011": 4.38, "2012": 5.28, "2013": 5.63, "2014": 5.74, "2015": 4.86,
                "2016": 3.67, "2017": 3.93, "2018": 5.39, "2019": 6.11, "2020": 6.16})


def net_income(f):
    """Net income per share as the latest 10-K prints it (from 2013 as revised), discontinued operations in."""
    set_eps(f, {"2007": 5.24, "2008": 4.06, "2010": 2.86, "2011": 5.76, "2012": 1.12, "2013": 2.91, "2014": 5.42, "2015": 4.62, "2016": 0.67, "2017": 3.62, "2018": 4.91, "2019": 6.06, "2020": 5.68}, first={"2017": 3.38})


def q4_range(f):
    """The fourth quarter range of 2018-01-29 ($1.91 to $1.96 on about 1,062M shares) plus the nine months' $1,571M of net income, over the year's 1,078.5M shares."""
    g = next(g for g in f["guides"] if g["published"] == "2018-01-30")
    g["eps_lo"], g["eps_hi"] = 3.34, 3.39


def no_vintage(*days):
    def fn(f):
        f["history_vintages"] = [v for v in f["history_vintages"] if v["published"] not in days]
    return fn


def no_restatement(f):
    for p in f["prints"]:
        p.pop("restated", None)


def neither(f):
    """The FY2017 10-K's revisions unused: 2017 at the release's $4.29, 2013-2016 as before them, the quarter as released."""
    no_restatement(f)
    set_eps({"history_vintages": [v for v in f["history_vintages"] if v["published"] >= TENK], "prints": []}, {"2013": 2.55, "2014": 4.20, "2015": 3.40, "2016": 3.03, "2017": 4.29})


def bvps_as_printed(f):
    for q, x in (("Q4 2017", 59.35), ("Q1 2018", 61.14), ("Q2 2018", 63.63)):
        p = next(p for p in f["prints"] if p["quarter"] == q)
        for z in [p] + p.get("restated", []):
            z["raw"]["bvps_prior"] = x
            z.update(B.derived(z["raw"]))


def no_transfer(f):
    """Q2 2018 and the year-ago column of Q2 2019 without the $5,952M of pension transfer premiums the Q2 2018 release prints, the year before without its $809M; benefits by the same amounts."""
    for q, a, b in (("Q2 2018", 5952, 809), ("Q2 2019", 0, 5952)):
        r = next(p for p in f["prints"] if p["quarter"] == q)
        for k in ("premiums", "benefits", "revenue"):
            r["raw"][f"{k}_m"] -= a
            r["raw"][f"{k}_prior_m"] -= b
        r.update(B.derived(r["raw"]))


def no_seam(f):
    for v in f["history_vintages"]:
        if v["published"] >= RELEASE or v["published"] == "2017-11-20":
            v["pe_window_start"] = "2012-01-01"
            for k in ("eps_normalized", "eps_excluded", "revenue_usd_b", "diluted_shares_m", "eps_sources", "shares_sources"):
                v[k] = {y: x for y, x in v[k].items() if int(y) >= 2012}


def ex_aoci(f):
    S.ex_aoci(f)
    for p in f["prints"]:
        for z in p.get("restated", []):
            z["raw"]["bvps"], z["raw"]["bvps_prior"] = p["raw"]["bvps"], p["raw"]["bvps_prior"]
            z["bvps_pct"] = B.derived(z["raw"])["bvps_pct"]


def gains_out(f):
    """2021's sale gain out of Q2 2021: the 10-Q's expected gain after tax is about $1 billion; before tax the line's $1,605M less the year-ago $231M bounds it, so $1,374M is taken."""
    p = next(p for p in f["prints"] if p["quarter"] == "Q2 2021")
    for k in ("revenue", "pretax"):
        p["raw"][f"{k}_m"] -= 1374
    p.update(B.derived(p["raw"]))


UNDO = '    undo = lambda d: math.prod(x["yahoo_factor"][0] / x["yahoo_factor"][1] for x in dists if d < x["effective"])\n'
WINL = '(not h["pe_window_start"] or d >= h["pe_window_start"])]\n'
V = {
    "main": (facts0, engine0, B),
    "EPS at the company's adjusted (operating) earnings": (facts_with(operating), engine0, B),
    "EPS at net income per share, discontinued operations in": (facts_with(net_income), engine0, B),
    "2009 alone at the company's operating $2.87": (facts_with(keep("2009", 2.87)), engine0, B),
    "2012 still left out after its return": (facts_with(drop("2012")), engine0, B),
    "2017 left out for its tax benefits (2016 stands to the Q4 2018 release)": (facts_with(drop("2017")), engine0, B),
    "2017 at $2.95, without the listed tax benefits and charge (derived)": (facts_with(lambda f: set_eps(f, {"2017": 2.95})), engine0, B),
    "the preliminary Q4 2017 range read as a range of the year (about $3.34-3.39)": (facts_with(q4_range), engine0, B),
    "the release's revision of 2016 unused": (facts_with(no_vintage(RELEASE)), engine0, B),
    "the quarter Q4 2017 as released (no restatement)": (facts_with(no_restatement), engine0, B),
    "no figure of the FY2017 10-K's revisions used": (facts_with(neither), engine0, B),
    "history and window from 2012 (no seam)": (facts_with(no_seam), engine0, B),
    "the distribution read as a split (Yahoo's factor kept)": (facts0, engine0, variant((UNDO, "    undo = lambda d: 1.0\n"))),
    "the P/E window from the distribution on": (facts0, engine0, variant((WINL, WINL + '    window = [d for d in window if not dists or d >= dists[-1]["effective"]]\n'))),
    "a five-year P/E window": (facts0, engine0, variant((S.WIN, S.WIN.replace("10)", "5)")))),
    "BASE on premiums, fees and other revenues": (facts0, engine0, variant((S.FWD, '    fwd = [latest["pfo_pct"]] * 2\n'))),
    "Q2 2018 and Q2 2019 without the pension transfers": (facts_with(no_transfer), engine0, B),
    "Q2 2021 without the gain on the property and casualty sale (about $1.4B)": (facts_with(gains_out), engine0, B),
    "a flat share history": (facts_with(S.flat), engine0, B),
    "book value without accumulated other comprehensive income": (facts_with(ex_aoci), engine0, B),
    "book value to Q2 2018 against the year-ago figure as printed": (facts_with(bvps_as_printed), engine0, B),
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
