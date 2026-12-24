#!/usr/bin/env python3
"""How far each EMR 2014-2017 judgement call moves the classes: rebuild the 208 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read. The helpers and the shared variants are sens_emr.py's and
sens_emr_2010.py's own, from their source. Two or three parts (I/N) keep each run to a few minutes.

    python3 retro/generators/emr/sens_emr_2014.py SCRATCH [I/N]        # I/N: only every N-th variant from the I-th (1/2, 2/2)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_s = open(os.path.join(HERE, "sens_emr.py"), encoding="utf-8").read()
_s = _s[_s.index("import contextlib"):_s.index("q = {p[")].replace('"2008-01-01", "2009-12-31"', '"2014-01-06", "2017-12-31"').replace("== 105", "== 208")
exec(compile(_s, os.path.join(HERE, "sens_emr.py"), "exec"))
_t = open(os.path.join(HERE, "sens_emr_2010.py"), encoding="utf-8").read()
exec(compile(_t[_t.index("base_set = set_eps"):_t.index("Z = dict(")], os.path.join(HERE, "sens_emr_2010.py"), "exec"))
exec(compile(_t[_t.index("BB = "):_t.index("V = [")], os.path.join(HERE, "sens_emr_2010.py"), "exec"))
import functools  # noqa: E402

B.retro_tool.chart, B.minus_years = functools.lru_cache(None)(B.retro_tool.chart), functools.lru_cache(None)(B.minus_years)      # pure reads, once a process
R0 = dict(items=0, items_prior=0)
I0 = dict(impairment=0, impairment_prior=0)
RQ = {"Q3 FY14": dict(eps=1.03, eps_prior=0.27, **I0), "Q4 FY14": dict(eps=0.58, eps_prior=1.10, **I0), "Q2 FY15": dict(eps=1.42, eps_prior=0.77, **R0), "Q4 FY15": dict(eps=0.98, eps_prior=0.58, **R0),
      "Q1 FY16": dict(eps=0.53, eps_prior=0.75, **R0), "Q2 FY16": dict(eps=0.57, eps_prior=1.42, **R0), "Q3 FY16": dict(eps=0.74, eps_prior=0.84, **R0), "Q4 FY17": dict(eps=0.77, eps_prior=0.74)}
F15 = ["Q1 FY15 release", "Q2 FY15 release", "Q3 FY15 release"]


def less_gain(f):
    for doc, lo, hi in (("Q1 FY15 release", 3.75, 3.85), ("Q2 FY15 release", 3.40, 3.55), ("Q3 FY15 release", 3.20, 3.30)):
        set_guides(f, [doc], eps_guide=[lo, hi])


def no_eps15(f):
    for g in f["guides"]:
        if g["fy"] == 2015:
            g.pop("eps_guide", None), g.pop("eps_note", None)


def old_basis(v12, v13):
    """2012 and 2013 at other figures in the vintages without the discontinued businesses."""
    def fn(f):
        for h in f["history_vintages"]:
            if h["published"] >= "2016-11":
                for y, v in (("2012", v12), ("2013", v13)):
                    if y in h["eps_normalized"]:
                        h["eps_normalized"][y] = v
                        h["eps_detail"][y]["printed"] = v
    return fn


def reported16(f):
    set_guides(f, ["Q4 FY15 release", "FY2015 10-K"], eps_guide=[2.50, 2.85])
    set_guides(f, ["Q1 FY16 release"], eps_guide=[2.55, 2.90])
    set_guides(f, ["Q2 FY16 release"], eps_guide=[2.61, 2.88])
    set_guides(f, ["Q3 FY16 release"], eps_guide=[2.37, 2.55])


def reported17(f):
    set_eps(f, "2017")
    set_guides(f, ["Q3 FY17 release"], eps_guide=[2.48, 2.52])
    set_guides(f, ["8-K of 2017-10-23"], eps_guide=[2.54, 2.54])
    set_guides(f, ["Q4 FY17 release", "FY2017 10-K"], eps_guide=[2.66, 2.86])


def eps15_recast(f):
    x = next(x for x in f["recasts"] if x["source"] == "EM68")
    x["eps_normalized"] = 3.71


V = [
    ("main", facts0, engine0, [], None),
    ("the FY2015 ranges less the stated gain ($3.75-3.85, $3.40-3.55, $3.20-3.30)", facts_with(less_gain), engine0, [], None),
    ("the FY2015 ranges not used: FY14's $3.75 stands", facts_with(no_eps15), engine0, [], None),
    ("2012 and 2013 at $1.96 and $2.08 (continuing, with the charges) from the FY2016 10-K", facts_with(old_basis(1.96, 2.08)), engine0, [], None),
    ("2012 and 2013 at $2.54 and $2.86 (continuing, the charges added back)", facts_with(old_basis(2.54, 2.86)), engine0, [], None),
    ("2012 to 2015 EPS as reported", facts_with(lambda f: set_eps(f, "2012", "2013", "2014", "2015")), engine0, [], None),
    ("2015 EPS as reported ($3.99, then $3.71)", facts_with(lambda f: set_eps(f, "2015")), engine0, [], None),
    ("2015 at $3.71 between the Q4 FY16 release and the 10-K", facts_with(eps15_recast), engine0, [], None),
    ("the reported EPS ranges for FY2016", facts_with(reported16), engine0, [], None),
    ("FY2017 and FY2018 as reported ($2.54 and the reported ranges)", facts_with(reported17), engine0, [], None),
    ("the quarters as reported (EPS and pre-tax margin)", facts_with(lambda f: set_prints(f, RQ)), engine0, [], None),
    ("Q4 FY16 against the year-ago quarter without the gain ($0.82)", facts_with(lambda f: set_prints(f, {"Q4 FY16": dict(eps_prior=0.82, items=0, items_prior=-107)})), engine0, [], None),
    ("no next-quarter sales ranges: the year's", facts_with(lambda f: drop(f, "q_underlying")), engine0, [], None),
    ("the 8-K of 2015-06-22 read as -4 percent for Q3 FY15", facts_with(lambda f: add_guide(f, "2015-06-22", fy=2015, source="EMO80", doc="8-K", q_underlying={"quarter": "Q3 FY15", "pct": [-4, -4]})), engine0, [], None),
    ("no guided margin step", facts_with(lambda f: drop(f, "op_margin", "op_margin_base")), engine0, [], None),
    ("the preliminary FY2017 EPS not used", facts_with(lambda f: f.update(guides=[g for g in f["guides"] if g["doc"] != "8-K of 2017-10-23"])), engine0, [], None),
    ("no FY2015 sales recast before the FY2016 10-K", facts_with(lambda f: f.update(recasts=[x for x in f["recasts"] if x["source"] != "EM68"])), engine0, [], None),
    ("BASE on the reported sales ranges", facts0, engine0, REP, None),
    ("BASE on the latest quarter's underlying growth", facts0, engine0, LASTQ, None),
    ("BASE on the latest monthly orders (midpoint)", facts0, engine0, GO, None),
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
