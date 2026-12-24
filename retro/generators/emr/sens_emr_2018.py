#!/usr/bin/env python3
"""How far each EMR 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read. The helpers and the shared variants are sens_emr.py's and
sens_emr_2010.py's own, from their source.

    python3 retro/generators/emr/sens_emr_2018.py SCRATCH [I/N]        # I/N: only every N-th variant from the I-th
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_s = open(os.path.join(HERE, "sens_emr.py"), encoding="utf-8").read()
_s = _s[_s.index("import contextlib"):_s.index("q = {p[")].replace('"2008-01-01", "2009-12-31"', '"2018-01-01", "2021-12-31"').replace("== 105", "== 209")
exec(compile(_s, os.path.join(HERE, "sens_emr.py"), "exec"))
_t = open(os.path.join(HERE, "sens_emr_2010.py"), encoding="utf-8").read()
exec(compile(_t[_t.index("base_set = set_eps"):_t.index("Z = dict(")], os.path.join(HERE, "sens_emr_2010.py"), "exec"))
exec(compile(_t[_t.index("BB = "):_t.index("V = [")], os.path.join(HERE, "sens_emr_2010.py"), "exec"))
import functools  # noqa: E402

B.retro_tool.chart, B.minus_years = functools.lru_cache(None)(B.retro_tool.chart), functools.lru_cache(None)(B.minus_years)      # pure reads, once a process
R0 = dict(items=0, items_prior=0)
TAXQ = {"Q3 FY18": dict(eps=1.12), "Q4 FY18": dict(eps=0.97), "Q3 FY19": dict(eps=0.97, eps_prior=1.12), "Q4 FY19": dict(eps=1.16, eps_prior=0.97)}
RSTQ = {"Q1 FY20": dict(eps=0.53, eps_prior=0.74, **R0), "Q4 FY20": dict(eps=1.20, eps_prior=1.16, **R0), "Q1 FY21": dict(eps=0.74, eps_prior=0.53, **R0),
        "Q2 FY21": dict(eps=0.93, eps_prior=0.84, **R0), "Q3 FY21": dict(eps=1.04, eps_prior=0.67, **R0), "Q4 FY21": dict(eps=1.11, eps_prior=1.20, **R0)}
F18 = ["Q1 FY18 release", "Q1 FY18 10-Q", "Q2 FY18 release", "Q3 FY18 release"]


def reported_guides(f):
    """The reported ranges of fiscal 2020 and 2021; none is printed for the first outlook of fiscal 2020, so the last full year's EPS stands there."""
    for g in f["guides"]:
        if g["doc"] == "Q4 FY19 release":
            g.pop("eps_guide"), g.pop("eps_note")
    for doc, lo, hi in (("Q1 FY20 release", 3.27, 3.52), ("Q2 FY20 release", 2.62, 2.82), ("Q3 FY20 release", 2.80, 2.95), ("Q4 FY20 release", 3.06, 3.16), ("FY2020 10-K", 3.06, 3.16),
                        ("Q1 FY21 release", 3.29, 3.49), ("Q2 FY21 release", 3.55, 3.65), ("Q3 FY21 release", 3.78, 3.80), ("8-K of 2021-10-12", 3.78, 3.80)):
        set_guides(f, [doc], eps_guide=[lo, hi])


def all_reported(f):
    reported_guides(f)
    set_eps(f, "2019", "2020", "2021")
    set_prints(f, RSTQ)


def year(y, v):
    """One year's EPS at another figure, in every vintage and Q4 release."""
    def fn(f):
        for h in f["history_vintages"]:
            if h["published"] >= "2018" and y in h["eps_normalized"]:
                h["eps_normalized"][y] = v
                h["eps_detail"][y]["printed"] = v
        for p in f["prints"]:
            if str(p.get("fy_actual", {}).get("fy")) == y:
                p["fy_actual"]["eps_normalized"] = v
    return fn


def old_basis(f):
    year("2012", 1.96)(f), year("2013", 2.08)(f)


def adj21(f):
    year("2021", 4.51)(f)
    set_guides(f, ["Q4 FY21 release", "8-K of 2021-11-15"], eps_guide=[4.82, 4.97])


def half20(f):
    set_prints(f, {"Q2 FY20": dict(eps=0.89, items=31, items_prior=10), "Q3 FY20": dict(eps=0.80, items=88, items_prior=20)})


def pretax_guide(f):
    for doc, v in (("Q2 FY21 release", 15.5), ("Q3 FY21 release", 16)):
        set_guides(f, [doc], op_margin=[v, v], op_margin_base=[13.91, "x"], margin_name="Pre-tax margin")


V = [
    ("main", facts0, engine0, [], None),
    ("fiscal 2019 to 2021 as reported throughout (years, ranges, quarters), restructuring in", facts_with(all_reported), engine0, [], None),
    ("the reported EPS ranges for FY2020 and FY2021 alone", facts_with(reported_guides), engine0, [], None),
    ("2019, 2020 and 2021 EPS alone as reported", facts_with(lambda f: set_eps(f, "2019", "2020", "2021")), engine0, [], None),
    ("the quarters of FY2020 and FY2021 alone as reported", facts_with(lambda f: set_prints(f, RSTQ)), engine0, [], None),
    ("the quarters with tax items as reported", facts_with(lambda f: set_prints(f, TAXQ)), engine0, [], None),
    ("Q2 and Q3 FY20 at $0.89 and $0.80 against the reported year-ago quarters", facts_with(half20), engine0, [], None),
    ("Q1 FY18 at $0.58 against $0.49", facts_with(lambda f: set_prints(f, {"Q1 FY18": dict(eps=0.58, eps_prior=0.49)})), engine0, [], None),
    ("Q4 FY18 against the company's $0.83", facts_with(lambda f: set_prints(f, {"Q4 FY18": dict(eps_prior=0.83)})), engine0, [], None),
    ("2018 EPS as reported ($3.46)", facts_with(lambda f: set_eps(f, "2018")), engine0, [], None),
    ("2018 EPS also without the $0.30 of the tax law ($3.08)", facts_with(year("2018", 3.08)), engine0, [], None),
    ("the August 2018 range less the stated $0.24", facts_with(lambda f: set_guides(f, ["Q3 FY18 release"], eps_guide=[3.06, 3.16])), engine0, [], None),
    ("the FY2018 ranges of 2018 not used: $2.75-2.95 stands", facts_with(lambda f: [g.pop("eps_guide") for g in f["guides"] if g["doc"] in F18]), engine0, [], None),
    ("FY2022's adjusted range, without amortization ($4.82-4.97), and 2021 at $4.51", facts_with(adj21), engine0, [], None),
    ("FY2022's reported range with the $0.58 gain", facts_with(lambda f: set_guides(f, ["8-K of 2021-11-15"], eps_guide=[4.79, 4.94])), engine0, [], None),
    ("2012 and 2013 at $1.96 and $2.08 (continuing, with the charges)", facts_with(old_basis), engine0, [], None),
    ("no next-quarter sales ranges: the year's", facts_with(lambda f: drop(f, "q_underlying")), engine0, [], None),
    ("no guided margin step", facts_with(lambda f: drop(f, "op_margin", "op_margin_base", "margin_name")), engine0, [], None),
    ("FY2021's pre-tax margin guide as the step", facts_with(pretax_guide), engine0, [], None),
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
