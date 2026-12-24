#!/usr/bin/env python3
"""How far each MRVL 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read. The machinery is sens_mrvl.py's.

    python3 retro/generators/mrvl/sens_mrvl_2010.py SCRATCH
"""
import os
import sys
from collections import Counter
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sens_mrvl as M  # noqa: E402

B, facts0, engine0, facts_with, sub = M.B, M.facts0, M.engine0, M.facts_with, M.sub
M.dates = dates = B.weekly_dates("2010-01-04", "2013-12-31", sorted(M.raw), facts0["prints"])
assert len(dates) == 209
NON_GAAP = {2007: 0.56, 2008: 0.44, 2009: 0.76, 2010: 0.99, 2011: 1.64, 2012: 1.27, 2013: 0.86}      # as the Q4 releases print them


def eps_years(f, new):
    """EPS of the given years in every vintage and Q4 print that reports them; None makes the year an excluded loss."""
    for y, e in new.items():
        for h in f["history_vintages"]:
            if str(y) in h["eps_normalized"] or str(y) in h["eps_excluded"]:
                h["eps_excluded"].pop(str(y), None)
                h["eps_normalized"].pop(str(y), None)
                if e is None:
                    h["eps_excluded"][str(y)] = "a loss in this variant"
                else:
                    h["eps_normalized"] = dict(sorted({**h["eps_normalized"], str(y): e}.items()))
        for p in f["prints"]:
            a = p.get("fy_actual")
            if a and a["fy"] == y:
                a["eps_normalized"] = e
                a.pop("excluded_note", None)
                if e is None:
                    a["excluded_note"] = "a loss in this variant"


def rederive(p):
    """A print's rates from its raw figures (as the generator's fill())."""
    r, pct, r1 = p["raw"], (lambda a, b: (b / a - 1) * 100), (lambda x: round(x + 0.0, 1))
    g, m = pct(r["sales_prior_k"], r["sales_k"]), (lambda x, s: r[x] / r[s] * 100)
    gm, om = m("gross_profit_k", "sales_k"), m("op_income_k", "sales_k")
    ox = pct(r["rd_prior_k"] + r["sga_prior_k"], r["rd_k"] + r["sga_k"])
    p.update(sales_pct=r1(g), seq_pct=r1(pct(r["sales_prev_q_k"], r["sales_k"])), gross_margin=round(gm + 0.0, 2), gross_margin_bp=r1((gm - m("gross_profit_prior_k", "sales_prior_k")) * 100),
             op_margin=round(om + 0.0, 2), op_margin_bp=r1((om - m("op_income_prior_k", "sales_prior_k")) * 100), opex_pct=r1(ox), opex_gap_pp=r1(ox - g),
             inventory_gap_pp=r1(pct(r["inventory_prior_k"], r["inventory_k"]) - g))


def first_printed(f):
    """The three year-ago quarters whose cost lines a later release recast, as first printed."""
    by = {p["quarter"]: p for p in f["prints"]}
    rev = {x["quarter"]: x for x in f["print_revisions"]}
    for q, a in (("Q4 FY10", "Q4 FY09"), ("Q1 FY11", "Q1 FY10"), ("Q2 FY11", "Q2 FY10")):
        old = rev.get(a, by[a])["raw"]
        assert by[q]["raw"]["rd_prior_k"] != old["rd_k"]
        by[q]["raw"].update(rd_prior_k=old["rd_k"], sga_prior_k=old["sga_k"])
        rederive(by[q])


def week14(f):
    """The 14-week Q4 FY13 at 13/14 of its flows."""
    p = next(p for p in f["prints"] if p["quarter"] == "Q4 FY13")
    for x in ("sales_k", "gross_profit_k", "op_income_k", "rd_k", "sga_k"):
        p["raw"][x] = round(p["raw"][x] * 13 / 14)
    rederive(p)


def digits(f):
    """'high single digits sequentially' for Q3 FY12 read as +7% to +9% on Q2 FY12."""
    g = next(g for g in f["guides"] if g["quarter"] == "Q3 FY12")
    s = {p["quarter"]: p["raw"]["sales_k"] for p in f["prints"]}
    lv = [round(s["Q2 FY12"] * x) for x in (1.07, 1.09)]
    g.update(level_stated=True, level_k=lv, prior_label="Q3 FY11", prior_sales_k=s["Q3 FY11"], prior_source="MV39", yoy_pct=[round((x / s["Q3 FY11"] - 1) * 100, 1) for x in lv], quote=g.pop("words"), display="x")


eps_q = {p["quarter"]: p["eps_q"] for p in facts0["prints"]}
eps_q["Q1 FY10"] = -0.18
QS = list(eps_q)
TTM = {q: round(sum(eps_q[x] for x in QS[i - 3:i + 1]), 2) for i, q in enumerate(QS) if i >= 3 and q >= "Q" and QS.index(q) >= QS.index("Q3 FY10")}
TTM_PAIR = [("    eps_now = eps_hist[last_fy]\n", f"    eps_now = {TTM!r}[latest['quarter']]\n")]
drop = lambda ids: (lambda f: f.update(guides=[g for g in f["guides"] if g["source"] not in ids or "words" in g]))
XB = [("max(_RUNS) if _RUNS else -math.inf,", "-math.inf,")]
V = [
    ("main", facts0, engine0, [], None),
    ("FY2007 at a derived $0.09", facts_with(lambda f: eps_years(f, {2007: 0.09})), engine0, [], None),
    ("the company's non-GAAP EPS for FY2007-FY2013", facts_with(lambda f: eps_years(f, NON_GAAP)), engine0, [], None),
    ("FY2010 at a derived $0.60, without the settlement and the two tax benefits", facts_with(lambda f: eps_years(f, {2010: 0.60})), engine0, [], None),
    ("the $1.17 billion verdict charged to FY2013: a loss, $0.99 stands", facts_with(lambda f: eps_years(f, {2013: None})), engine0, [], None),
    ("the last four quarters' EPS as current-year EPS", facts0, engine0, TTM_PAIR, None),
    ("FY2005 out of the history and the window", facts_with(lambda f: M.start(f, 2006)), engine0, [], None),
    ("a three-year P/E window", facts0, engine0, [("d > minus_years(as_of, 10) and", "d > minus_years(as_of, 3) and")], None),
    ("no numeric guide on any date", facts_with(M.no_numbers), engine0, [], None),
    ("the numeric guides of 10-Ks and 10-Qs left out", facts_with(drop({"MV42", "MV53", "MV56", "MV58", "MV61"})), engine0, [], None),
    ("the change on the quarter before in the FY2012 10-K left out", facts_with(drop({"MV53"})), engine0, [], None),
    ("'high single digits sequentially' read as +7% to +9%", facts_with(digits), engine0, [], None),
    ("the three recast year-ago quarters as first printed", facts_with(first_printed), engine0, [], None),
    ("the 14-week Q4 FY13 at 13 weeks", facts_with(week14), engine0, [], None),
    ("no net buyback in BASE", facts0, sub(engine0, M.BB), [], None),
    ("BULL and XBULL growth at BASE's rate", facts0, sub(engine0, M.LOW), [], None),
    ("XBULL growth at BULL's rate", facts0, sub(engine0, XB), [], None),
    ("rule T from FY2001", *M.RT0[:3], None),
    ("rule T from FY2002", *M.RT1[:3], None),
    ("every data signal at BEAR", facts0, sub(engine0, M.sig(-999999.0)), [], None),
    ("every data signal at XBULL", facts0, sub(engine0, M.sig(999999.0)), [], None),
]
if __name__ == "__main__":
    print("last four quarters' EPS:", TTM)
    with Pool(min(4, os.cpu_count() or 1)) as pool:
        R = dict(pool.imap_unordered(M.run, V, chunksize=1))
    base = R["main"]
    print("main:", dict(Counter(x[0] for x in base.values())), dict(Counter(x[1] for x in base.values())))
    for name, *_ in V[1:]:
        r = R[name]
        ch = [d for d in dates if r[d][0] != base[d][0]]
        print(f"{name}: {len(ch)} classes {dict(Counter(f'{base[d][0]}->{r[d][0]}' for d in ch))} {ch[0] + '..' + ch[-1] if ch else ''}; {sum(r[d][1] != base[d][1] for d in dates)} tiers")
