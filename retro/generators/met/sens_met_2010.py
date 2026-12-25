#!/usr/bin/env python3
"""How far each MET 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (into a scratch folder)
and classify offline with retro_tool's own classifier. No outcome is read. The helpers are those of sens_met.py.

    python3 retro/generators/met/sens_met_2010.py <scratch-out> [part/parts]     # e.g. 1/3: a third of the variants, to run side by side
"""
import contextlib
import copy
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
dates = B.weekly_dates("2010-01-04", "2013-12-31", sorted(S.raw), facts0["prints"])
assert len(dates) == 209


def keep(y, first, later):
    """A year left out of the history put back in at a given EPS (its release's, then its 10-K's)."""
    def fn(f):
        for v in f["history_vintages"]:
            if y in v["eps_excluded"]:
                v["eps_excluded"] = {k: x for k, x in v["eps_excluded"].items() if k != y}
                v["eps_normalized"] = dict(sorted({**v["eps_normalized"], y: later}.items()))
        for p in f["prints"]:
            if str(p.get("fy_actual", {}).get("fy")) == y:
                p["fy_actual"]["eps_normalized"] = first
    return fn


def recast(f, m):
    """EPS on the accounting of 2012, from the vintages that carry it."""
    for v in f["history_vintages"]:
        if v["published"] >= "2012-04-19":
            for y, e in m.items():
                if y in v["eps_normalized"]:
                    v["eps_normalized"][y] = e


def operating(f):
    keep("2009", 2.87, 2.87)(f), keep("2012", 5.28, 5.28)(f)
    set_eps(f, {"2002": 2.59, "2003": 2.83, "2004": 3.36, "2005": 4.30, "2006": 5.21, "2007": 6.00, "2008": 3.62, "2010": 4.38, "2011": 5.02})
    recast(f, {"2011": 4.38})
    rng = {("2009-12-07", 2010): (4.00, 4.40), ("2010-12-06", 2010): (4.26, 4.36), ("2010-12-06", 2011): (4.75, 5.15), ("2011-12-05", 2011): (4.83, 4.93),
           ("2011-12-05", 2012): (4.80, 5.20), ("2012-12-13", 2012): (5.15, 5.25), ("2012-12-13", 2013): (4.95, 5.35), ("2009-12-07", 2009): (2.81, 2.86)}
    for g in f["guides"]:
        g["eps_lo"], g["eps_hi"] = rng.get((g["published"], g["fy"]), (None, None))
        g.pop("loss", None)


def net_income(f):
    set_eps(f, {"2002": 2.20, "2003": 2.94, "2004": 3.65, "2005": 6.16, "2006": 7.99, "2007": 5.48, "2008": 4.14, "2010": 3.00, "2011": 6.29})
    recast(f, {"2007": 5.24, "2008": 4.06, "2010": 2.86, "2011": 5.76})


def no_vintage(*days):
    def fn(f):
        f["history_vintages"] = [v for v in f["history_vintages"] if v["published"] not in days]
        for v in f["history_vintages"]:               # the cloud reading of the FY2011 10-K stands without its revision
            if v["published"] == "2012-02-29":
                v["cloud_note"] = "the FY2011 10-K does not mention cloud computing"
    return fn


def early_q1(f):
    next(p for p in f["prints"] if p["quarter"] == "Q1 2012")["published"] = "2012-04-20"
    f["sources"]["ME59"]["published"] = "2012-04-20"


def reraw(changes):
    """One quarter's raw figures replaced; every rate follows."""
    def fn(f):
        for p in f["prints"]:
            for k, d in changes.get(p["quarter"], {}).items():
                p["raw"][k] += d
            p.update(B.derived(p["raw"]))
    return fn


def benefits_10q(f):
    """Benefits without policyholder dividends (the 10-Qs' lines, a week later than the print; Q4 2012: the year less nine months)."""
    div = {"Q2 2012": (352, 374), "Q3 2012": (355, 384), "Q4 2012": (1369 - 1050, 1446 - 1130), "Q1 2013": (313, 343), "Q2 2013": (329, 352), "Q3 2013": (312, 355)}
    reraw({q: {"benefits_m": -a, "benefits_prior_m": -b} for q, (a, b) in div.items()})(f)


WITHOUT = round((1154 + 1600 - 324) / 1076.8, 2)
V = {
    "main": (facts0, engine0, B),
    "FY2012 kept at GAAP ($1.07, then $1.08)": (facts_with(keep("2012", 1.07, 1.08)), engine0, B),
    f"FY2012 kept without the two listed one-offs (derived, ${WITHOUT})": (facts_with(keep("2012", WITHOUT, WITHOUT)), engine0, B),
    "EPS and guides at the company's operating earnings": (facts_with(operating), engine0, B),
    "FY2009 alone at the company's operating $2.87": (facts_with(keep("2009", 2.87, 2.87)), engine0, B),
    "EPS at net income per share, discontinued operations in": (facts_with(net_income), engine0, B),
    "the 2010 net income range unused (FY08 stands)": (facts_with(S.no_range), engine0, B),
    "the revised quarters of 2012-04-18 unused": (facts_with(no_vintage("2012-04-19")), engine0, B),
    "both 2012 recasts unused": (facts_with(no_vintage("2012-04-19", "2012-05-23")), engine0, B),
    "the preliminary first quarter of 2012-04-20 as the print (at the final figures)": (facts_with(early_q1), engine0, B),
    "BASE on premiums, fees and other revenues": (facts0, engine0, variant((S.FWD, '    fwd = [latest["pfo_pct"]] * 2\n'))),
    "history and window from 2003": (facts_with(lambda f: S.from_year(f, 2003)), engine0, B),
    "a five-year P/E window": (facts0, engine0, variant((S.WIN, S.WIN.replace("10)", "5)")))),
    "a flat share history": (facts_with(S.flat), engine0, B),
    "book value without accumulated other comprehensive income": (facts_with(S.ex_aoci), engine0, B),
    "benefits without policyholder dividends from Q2 2012 (the 10-Qs)": (facts_with(benefits_10q), engine0, B),
    "Q3 2012 (and its return as a year-ago quarter) without the goodwill charge": (facts_with(reraw({"Q3 2012": {"pretax_m": 1868}, "Q3 2013": {"pretax_prior_m": 1868}})), engine0, B),
    "the benefit signal at BASE": (facts0, S.signals((None, "240.0", None, None, None)), B),
    "every data signal at its BEAR value": (facts0, S.signals(("-6.0", "630.0", "-15.0", "-4.0", "-680.0")), B),
    "every data signal at its XBULL value": (facts0, S.signals(("32.0", "-530.0", "21.0", "18.0", "300.0")), B),
}


def job(i):
    f, e, mod = list(V.values())[i]
    out, res = os.path.join(OUT, f"w{part}_{i}"), {}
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
