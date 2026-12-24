#!/usr/bin/env python3
"""How far each EMR 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read. The helpers and the shared variants are sens_emr.py's and
sens_emr_2010.py's own, from their source.

    python3 retro/generators/emr/sens_emr_2022.py SCRATCH [I/N]        # I/N: only every N-th variant from the I-th
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_s = open(os.path.join(HERE, "sens_emr.py"), encoding="utf-8").read()
_s = _s[_s.index("import contextlib"):_s.index("q = {p[")].replace('"2008-01-01", "2009-12-31"', '"2022-01-03", "2026-12-18"').replace("== 105", "== 259")
exec(compile(_s, os.path.join(HERE, "sens_emr.py"), "exec"))
_t = open(os.path.join(HERE, "sens_emr_2010.py"), encoding="utf-8").read()
exec(compile(_t[_t.index("base_set = set_eps"):_t.index("Z = dict(")], os.path.join(HERE, "sens_emr_2010.py"), "exec"))
exec(compile(_t[_t.index("BB = "):_t.index("V = [")], os.path.join(HERE, "sens_emr_2010.py"), "exec"))
import functools  # noqa: E402
import re  # noqa: E402

B.retro_tool.chart, B.minus_years = functools.lru_cache(None)(B.retro_tool.chart), functools.lru_cache(None)(B.minus_years)      # pure reads, once a process
G22 = ["Q1 FY22 release", "Q2 FY22 release", "Q3 FY22 release"]


def year(y, v, since="2022"):
    """One year's EPS at another figure, in every vintage, recast and Q4 release from a date on."""
    def fn(f):
        for h in f["history_vintages"]:
            if h["published"] >= since and y in h["eps_normalized"]:
                h["eps_normalized"][y] = v
                h["eps_detail"][y]["printed"] = v
        for p in f["prints"]:
            if p["published"] >= since and str(p.get("fy_actual", {}).get("fy")) == y:
                p["fy_actual"]["eps_normalized"] = v
        for x in f["recasts"]:
            if x["published"] >= since and str(x["fy"]) == y and "eps_normalized" in x:
                x["eps_normalized"] = v
    return fn


def cont21(f):
    """2021 at the continuing $2.35 from the 8-K that first prints it."""
    next(x for x in f["recasts"] if x["published"] == "2022-11-29" and x["fy"] == 2021)["eps_normalized"] = 2.35
    year("2021", 2.35, "2022-11-29")(f)


def less_gain(f):
    for doc, lo, hi in zip(G22, (4.11, 4.17, 3.93), (4.26, 4.32, 4.03)):
        set_guides(f, [doc], eps_guide=[lo, hi])


ADJG = {"Q1 FY22 release": (4.90, 5.05), "Q2 FY22 release": (4.95, 5.10), "Q3 FY22 release": (5.05, 5.15), "Q4 FY22 release": (4.00, 4.15), "FY2022 10-K": (4.00, 4.15), "Q1 FY23 release": (4.00, 4.15),
        "Q2 FY23 release": (4.15, 4.25), "Q3 FY23 release": (4.40, 4.45), "Q4 FY23 release": (5.15, 5.35), "FY2023 10-K": (5.15, 5.35), "Q1 FY24 release": (5.30, 5.45), "Q2 FY24 release": (5.40, 5.50),
        "Q3 FY24 release": (5.45, 5.50), "Q4 FY24 release": (5.85, 6.05), "FY2024 10-K": (5.85, 6.05), "Q1 FY25 release": (5.85, 6.05), "Q2 FY25 release": (5.90, 6.05), "Q3 FY25 release": (6.00, 6.00),
        "Q4 FY25 release": (6.35, 6.55), "FY2025 10-K": (6.35, 6.55), "Q1 FY26 release": (6.40, 6.55), "Q2 FY26 release": (6.45, 6.55), "Q3 FY26 release": (6.55, 6.55), "Q4 FY26 release": (7.25, 7.25), "FY2026 10-K": (7.25, 7.25)}
ADJY = {"2021": 4.51, "2022": 3.64, "2023": 4.44, "2024": 5.49, "2025": 6.00, "2026": 6.59}
ADJQ = {p["quarter"]: tuple(float(v) for v in re.search(r"adjusted \$([\d.]+) \(year ago \$([\d.]+)\)", p["items_note"]).groups()) for p in facts0["prints"] if p["published"] >= "2022"}


def adj_quarters(f):
    set_prints(f, {k: dict(eps=a, eps_prior=b) for k, (a, b) in ADJQ.items()})


def adj_guides(f):
    for doc, (lo, hi) in ADJG.items():
        set_guides(f, [doc], eps_guide=[lo, hi])


def adj_all(f):
    adj_guides(f), adj_quarters(f)
    set_guides(f, ["Q4 FY21 release", "8-K of 2021-11-15"], eps_guide=[4.82, 4.97])
    for y, v in ADJY.items():
        year(y, v, "2021-11")(f)


def whole22(f):
    """Fiscal 2022 at the whole company's $5.41 and $19.629B until the 8-K of 2022-11-29."""
    for h in f["history_vintages"]:
        if h["fy_label"] == "FY22":
            h["eps_normalized"]["2022"], h["eps_detail"]["2022"]["printed"], h["revenue_usd_b"]["2022"] = 5.41, 5.41, 19.629
    for p in f["prints"]:
        if p["quarter"] == "Q4 FY22":
            p["fy_actual"].update(eps_normalized=5.41, revenue_usd_b=19.629)
    x = next(x for x in f["recasts"] if x["published"] == "2022-11-29" and x["fy"] == 2022)
    x.update(eps_normalized=3.16, revenue_usd_b=13.804)


def no_recast(day):
    def fn(f):
        f["recasts"] = [x for x in f["recasts"] if x["published"] != day]
    return fn


V = [
    ("main", facts0, engine0, [], None),
    ("the FY2022 ranges less the stated gains ($0.60, then $1.32)", facts_with(less_gain), engine0, [], None),
    ("the FY2022 ranges with gains not used: $4.21-4.36 stands", facts_with(lambda f: [g.pop("eps_guide") for g in f["guides"] if g["doc"] in G22]), engine0, [], None),
    ("the company's adjusted EPS from FY2021 on: years, ranges and quarters", facts_with(adj_all), engine0, [], None),
    ("the adjusted ranges alone", facts_with(adj_guides), engine0, [], None),
    ("the adjusted quarters alone", facts_with(adj_quarters), engine0, [], None),
    ("2021 at the continuing $2.35 from 2022-11-29", facts_with(cont21), engine0, [], None),
    ("2021 at the reported $3.82, then $2.35", facts_with(lambda f: (year("2021", 3.82, "2021-11")(f), cont21(f))), engine0, [], None),
    ("2013 at the continuing $2.08", facts_with(year("2013", 2.08, "2021-11")), engine0, [], None),
    ("2019 to 2021 EPS as reported ($3.71, $3.24, $3.82)", facts_with(lambda f: set_eps(f, "2019", "2020") or year("2021", 3.82, "2021-11")(f)), engine0, [], None),
    ("fiscal 2022 on the whole company until 2022-11-29", facts_with(whole22), engine0, [], None),
    ("no FY2023 recast in November 2024 before the 10-K", facts_with(no_recast("2024-11-05")), engine0, [], None),
    ("no pension recast before the FY2026 10-K", facts_with(no_recast("2026-10-13")), engine0, [], None),
    ("the FY2024 range without the National Instruments amortization not used", facts_with(lambda f: [g.pop("eps_guide") for g in f["guides"] if g["doc"] in ("Q4 FY23 release", "FY2023 10-K")]), engine0, [], None),
    ("no next-quarter sales ranges: the year's", facts_with(lambda f: drop(f, "q_underlying")), engine0, [], None),
    ("BASE on the reported sales ranges", facts0, engine0, REP, None),
    ("BASE on the latest quarter's underlying growth", facts0, engine0, LASTQ, None),
    ("BASE on the latest underlying orders", facts0, engine0, GO, None),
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
