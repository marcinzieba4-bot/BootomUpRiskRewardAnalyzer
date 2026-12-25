#!/usr/bin/env python3
"""How far each MET 2014-2017 judgement call moves the classes: rebuild the 208 dates with one encoding changed (into a scratch folder)
and classify offline with retro_tool's own classifier. No outcome is read. The helpers are those of sens_met.py.

    python3 retro/generators/met/sens_met_2014.py <scratch-out> [part/parts]     # e.g. 1/3: a third of the variants, to run in turn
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
dates = B.weekly_dates("2014-01-06", "2017-12-31", sorted(S.raw), facts0["prints"])
assert len(dates) == 208
SUPP, RECAST = "2017-11-02", "2017-11-20"
new = lambda f: [v for v in f["history_vintages"] if v["published"] >= "2014-01-01"]


def keep(y, e, since="", until="9999"):
    """A year left out of the history put back in at a given EPS."""
    def fn(f):
        for v in f["history_vintages"]:
            if y in v["eps_excluded"] and since <= v["published"] < until:
                v["eps_excluded"] = {k: x for k, x in v["eps_excluded"].items() if k != y}
                v["eps_normalized"] = dict(sorted({**v["eps_normalized"], y: e}.items()))
    return fn


def drop(y, since="", until="9999", text="left out"):
    """A year taken out of the history."""
    def fn(f):
        for v in f["history_vintages"]:
            if y in v["eps_normalized"] and since <= v["published"] < until:
                del v["eps_normalized"][y]
                v["eps_excluded"] = {**v["eps_excluded"], y: text}
        for p in f["prints"]:
            a = p.get("fy_actual")
            if a and str(a["fy"]) == y and since <= p["published"] < until:
                a.update(eps_normalized=None, excluded_note=text)
    return fn


def operating(f):
    keep("2009", 2.87)(f), keep("2012", 5.28)(f)
    set_eps(f, {"2003": 2.83, "2004": 3.36, "2005": 4.30, "2006": 5.21, "2007": 6.00, "2008": 3.62, "2010": 4.38, "2011": 4.38, "2012": 5.28, "2013": 5.63, "2014": 5.74, "2015": 4.86, "2016": 4.59})
    for v in f["history_vintages"]:
        if v["published"] >= SUPP:
            v["eps_normalized"]["2016"] = 3.67            # the supplement's four quarters without the separated business
    rng = {("2012-12-13", 2013): (4.95, 5.35)}
    for g in f["guides"]:
        g["eps_lo"], g["eps_hi"] = rng.get((g["published"], g["fy"]), (None, None))


def net_income(f):
    set_eps(f, {"2003": 2.94, "2004": 3.65, "2005": 6.16, "2006": 7.99, "2007": 5.24, "2008": 4.06, "2010": 2.86, "2011": 5.76, "2013": 2.91, "2014": 5.42, "2015": 4.57, "2016": 0.63})
    drop("2012")(f)


def no_vintage(*days):
    def fn(f):
        f["history_vintages"] = [v for v in f["history_vintages"] if v["published"] not in days]
    return fn


def pro_forma(f):
    """The pro forma 2014-2016 EPS of the 8-K of 2017-08-09, on a vintage of its own day."""
    import copy
    v = copy.deepcopy(next(v for v in f["history_vintages"] if v["published"] == "2017-03-01"))
    v.update(published="2017-08-10", without="Brighthouse Financial")
    v["eps_normalized"].update({"2014": 3.85, "2015": 3.05, "2016": 2.60})
    f["history_vintages"] = sorted(f["history_vintages"] + [v], key=lambda x: x["published"])


def benefits_10q(f):
    """Benefits without policyholder dividends to Q1 2016 (the 10-Qs' lines, a few days later than the print; Q4: the year less nine months)."""
    div = {"Q4 2013": (305, 319), "Q1 2014": (303, 313), "Q2 2014": (397, 329), "Q3 2014": (347, 312), "Q4 2014": (329, 305), "Q1 2015": (339, 303), "Q2 2015": (331, 397),
           "Q3 2015": (354, 347), "Q4 2015": (364, 329), "Q1 2016": (315, 339)}
    for p in f["prints"]:
        if p["quarter"] in div:
            p["raw"]["benefits_m"] -= div[p["quarter"]][0]
            p["raw"]["benefits_prior_m"] -= div[p["quarter"]][1]
            p.update(B.derived(p["raw"]))


def bvps_as_printed(f):
    p = next(p for p in f["prints"] if p["quarter"] == "Q3 2017")
    p["raw"]["bvps_prior"] = 69.35
    p.update(B.derived(p["raw"]))


def no_seam(f):
    for v in f["history_vintages"]:
        if v["published"] == RECAST:
            v["pe_window_start"] = "2012-01-01"
            for k in ("eps_normalized", "eps_excluded", "revenue_usd_b", "diluted_shares_m", "eps_sources", "shares_sources"):
                v[k] = {y: x for y, x in v[k].items() if int(y) >= 2012}


UNDO = '    undo = lambda d: math.prod(x["yahoo_factor"][0] / x["yahoo_factor"][1] for x in dists if d < x["effective"])\n'
WINL = '(not h["pe_window_start"] or d >= h["pe_window_start"])]\n'
PEL = "    pe = {d: px[d][2] / eps[fy(d)] for d in window}\n"
V = {
    "main": (facts0, engine0, B),
    "2016 left out as distorted, from its Q4 release to the restatement (FY15's $4.57 stands)": (facts_with(drop("2016", "2017-01-01", SUPP)), engine0, B),
    "2016 at $1.20, without the three listed one-offs (derived)": (facts_with(lambda f: [set_eps({"history_vintages": [v for v in f["history_vintages"] if v["published"] < SUPP], "prints": f["prints"]}, {"2016": 1.20})]), engine0, B),
    "2012 kept at GAAP ($1.08)": (facts_with(keep("2012", 1.08, until=RECAST)), engine0, B),
    "2012 still left out after the restatement": (facts_with(drop("2012", RECAST)), engine0, B),
    "2009 alone at the company's operating $2.87": (facts_with(keep("2009", 2.87)), engine0, B),
    "EPS and guides at the company's operating earnings": (facts_with(operating), engine0, B),
    "EPS at net income per share, the distributed business in": (facts_with(net_income), engine0, B),
    "the distribution read as a split (Yahoo's factor kept)": (facts0, engine0, variant((UNDO, "    undo = lambda d: 1.0\n"))),
    "the P/E window from the distribution on": (facts0, engine0, variant((WINL, WINL + '    window = [d for d in window if not dists or d >= dists[-1]["effective"]]\n'))),
    "one footing: window days of the restated years priced without the distributed business": (facts0, engine0, variant((PEL,
        '    pe = {d: px[d][2] / eps[fy(d)] / (undo(d) if h.get("without") and h["eps_sources"].get(str(fy(d)), "ME118") in ("ME118", "ME120") else 1) for d in window}\n'))),
    "the supplement unused (2016 restated on 2017-11-20)": (facts_with(no_vintage(SUPP)), engine0, B),
    "neither restatement used": (facts_with(no_vintage(SUPP, RECAST)), engine0, B),
    "the pro forma EPS of 2017-08-09 as a restatement": (facts_with(pro_forma), engine0, B),
    "history and window from 2012 once restated (no seam)": (facts_with(no_seam), engine0, B),
    "BASE on premiums, fees and other revenues": (facts0, engine0, variant((S.FWD, '    fwd = [latest["pfo_pct"]] * 2\n'))),
    "a five-year P/E window": (facts0, engine0, variant((S.WIN, S.WIN.replace("10)", "5)")))),
    "a flat share history": (facts_with(S.flat), engine0, B),
    "book value without accumulated other comprehensive income": (facts_with(S.ex_aoci), engine0, B),
    "Q3 2017's book value against the year-ago figure as printed (-25%)": (facts_with(bvps_as_printed), engine0, B),
    "benefits without policyholder dividends to Q1 2016 (the 10-Qs)": (facts_with(benefits_10q), engine0, B),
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
