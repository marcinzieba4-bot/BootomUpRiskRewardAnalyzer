#!/usr/bin/env python3
"""How far each EMR 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read. The helpers and the shared variants are sens_emr.py's own, from its source.

    python3 retro/generators/emr/sens_emr_2010.py SCRATCH [I/N]        # I/N: only every N-th variant from the I-th (1/2, 2/2)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_s = open(os.path.join(HERE, "sens_emr.py"), encoding="utf-8").read()
_s = _s[_s.index("import contextlib"):_s.index("q = {p[")].replace('"2008-01-01", "2009-12-31"', '"2010-01-04", "2013-12-31"').replace("== 105", "== 209")
exec(compile(_s, os.path.join(HERE, "sens_emr.py"), "exec"))
base_set = set_eps


def set_eps(f, *ys):
    """The years' EPS set to their reported figures, in each vintage and each Q4 release."""
    for y in ys:
        base_set(f, y)
        for p in f["prints"]:
            a = p.get("fy_actual", {})
            if str(a.get("fy")) == y and "eps_gaap" in a:
                a["eps_normalized"] = a["eps_gaap"]


def set_prints(f, new):
    for p in f["prints"]:
        if p["quarter"] in new:
            p["raw"].update(new[p["quarter"]])
            p.update(B.derived(p["raw"]))


def set_guides(f, doc, **k):
    n = 0
    for g in f["guides"]:
        if g["doc"] in doc:
            g.update(k)
            n += 1
    assert n == len(doc), doc


def add_guide(f, published, **k):
    f["guides"].append({"published": published, "quote": "", **k})
    f["guides"].sort(key=lambda g: g["published"])


QS = [p["quarter"] for p in facts0["prints"]]
q = {p["quarter"]: p["eps_q"] for p in facts0["prints"]}
TTM = {QS[i]: round(sum(q[x] for x in QS[i - 3:i + 1]), 2) for i in range(3, len(QS))}
sig = lambda v: [(f'float(LATEST["{k}"])', v) for k in ("underlying_pct", "eps_pct", "sales_pct", "pt_margin_bp")] + \
    [('round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])', v)]
Z = dict(impairment=0, impairment_prior=0)
RQ = {"Q4 FY12": dict(eps=0.39, eps_prior=1.01, **Z), "Q3 FY13": dict(eps=0.27, eps_prior=1.04, **Z), "Q4 FY13": dict(eps=1.10, eps_prior=0.39, **Z)}
G12 = ["Q4 FY11 release", "FY2011 10-K", "8-K of 2011-12-21"]
EB = ["Q2 FY13 release", "Q3 FY13 release"]
src10 = next(g for g in facts0["guides"] if g["doc"] == "Q3 FY10 release")["source"]


def nostep(f):
    for g in f["guides"]:
        if g["fy"] == 2013:
            for k in ("op_margin", "op_margin_base", "margin_name"):
                g.pop(k, None)


BB = "BUYBACK           = _cagr(SHARES_HIST[max(SHARES_HIST)], SHARES_HIST[min(SHARES_HIST)], max(SHARES_HIST) - min(SHARES_HIST))"
FW = "    if gq:\n        fwd, fwd_period"
V = [
    ("main", facts0, engine0, [], None),
    ("2012 and 2013 EPS as reported ($2.67, $2.76)", facts_with(lambda f: set_eps(f, "2012", "2013")), engine0, [], None),
    ("the three charged quarters as reported (EPS and pre-tax margin)", facts_with(lambda f: set_prints(f, RQ)), engine0, [], None),
    ("2001 and 2005 EPS as reported", facts_with(lambda f: set_eps(f, "2001", "2005")), engine0, [], None),
    ("Q4 FY12 EPS against the year-ago quarter's continuing $0.98", facts_with(lambda f: set_prints(f, {"Q4 FY12": dict(eps_prior=0.98)})), engine0, [], None),
    ("FY12's 8 to 12 percent on the $3.27 net EPS", facts_with(lambda f: set_guides(f, G12, eps_guide=[round(3.27 * 1.08, 4), round(3.27 * 1.12, 4)])), engine0, [], None),
    ("the reported-EPS range of 2010-09-09 ($2.70-2.85) used", facts_with(lambda f: add_guide(f, "2010-09-09", fy=2010, source=src10, doc="8-K", eps_guide=[2.70, 2.85], eps_note="reported")), engine0, [], None),
    ("the 2011-12-21 range for Q1 FY12 (-5 to -3 percent, reported) as next-quarter guide", facts_with(lambda f: set_guides(f, G12[2:], q_underlying={"quarter": "Q1 FY12", "pct": [-5, -3]})), engine0, [], None),
    ("FY13's 'mid-to-high single digits' read as 5 to 9 percent", facts_with(lambda f: set_guides(f, ["Q4 FY12 release", "FY2012 10-K"], eps_guide=[round(3.39 * 1.05, 4), round(3.39 * 1.09, 4)], eps_note="read")), engine0, [], None),
    ("the 2012-09-25 sales figure (2.5 percent) not used", facts_with(lambda f: f.update(guides=[g for g in f["guides"] if g["doc"] != "8-K of 2012-09-25"])), engine0, [], None),
    ("no EBIT margin step for FY2013", facts_with(nostep), engine0, [], None),
    ("'approximately equal to the prior year' read as words (the 10-20bp stand)", facts_with(lambda f: set_guides(f, EB, op_margin=[16.2, 16.3])), engine0, [], None),
    ("no FY2009 recast before the FY2010 10-K", facts_with(lambda f: f.update(recasts=[x for x in f["recasts"] if x["fy"] != 2009])), engine0, [], None),
    ("January 2010 on the FY2010 range, not Q1's", facts_with(lambda f: drop(f, "q_underlying")), engine0, [], None),
    ("BASE on the reported sales ranges", facts0, engine0, REP, None),
    ("BASE on the latest quarter's underlying growth", facts0, engine0, LASTQ, None),
    ("BASE on the latest monthly orders (midpoint)", facts0, engine0, GO, None),
    ("no guided margin step", facts_with(lambda f: drop(f, "op_margin", "op_margin_base")), engine0, [], None),
    ("no EPS guide: the last full year's EPS", facts_with(lambda f: drop(f, "eps_guide", "eps_note")), engine0, [], None),
    ("the last four quarters' EPS as current-year EPS", facts0, engine0, [(FW, f"    eps_now = {TTM!r}[latest['quarter']]\n{FW}")], None),
    ("a five-year P/E window", facts0, engine0, [("d > minus_years(as_of, 10) and", "d > minus_years(as_of, 5) and")], None),
    ("no net buyback in BASE", facts0, sub(engine0, [(BB, "BUYBACK           = 0.0")]), [], None),
    ("every data signal at BEAR", facts0, sub(engine0, sig("-99999.0")), [], None),
    ("every data signal at XBULL", facts0, sub(engine0, sig("99999.0")), [], None),
]
if __name__ == "__main__":
    i, n = map(int, (sys.argv[2] if len(sys.argv) > 2 else "1/1").split("/"))
    V = V[:1] + V[1:][i - 1::n]
    with Pool(min(4, os.cpu_count() or 1)) as pool:
        R = dict(pool.map(run, V, chunksize=1))
    base = R["main"]
    print("main:", dict(Counter(x[0] for x in base.values())), dict(Counter(x[1] for x in base.values())))
    for name, *_ in V[1:]:
        r = R[name]
        ch = [d for d in dates if r[d][0] != base[d][0]]
        print(f"{name}: {len(ch)} classes {dict(Counter(f'{base[d][0]}->{r[d][0]}' for d in ch))} {ch[0] + '..' + ch[-1] if ch else ''}; "
              f"{sum(r[d][1] != base[d][1] for d in dates)} tiers", flush=True)
