#!/usr/bin/env python3
"""How far each DIS 2014-2017 judgement call moves the classes: rebuild the 208 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier (sens_dis.py's machinery). No outcome is read. Four processes, a few minutes.

    python3 retro/generators/dis/sens_dis_2014.py SCRATCH
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "sens_dis.py"), encoding="utf-8").read()
_src = _src[:_src.index("q = {p[")].replace('"2008-01-01", "2009-12-31"', '"2014-01-06", "2017-12-31"').replace("== 105", "== 208")
exec(compile(_src, os.path.join(HERE, "sens_dis.py"), "exec"))

P = {p["quarter"]: p for p in facts0["prints"]}
QS = [f"Q{q} FY{y:02d}" for y in range(12, 18) for q in (1, 2, 3, 4)]
TTM = {QS[i]: round(sum(P[x]["eps_q"] for x in QS[i - 3:i + 1]), 2) for i in range(4, len(QS))}
RQ = {QS[i]: round((sum(P[x]["raw"]["rev_m"] for x in QS[i - 3:i + 1]) / sum(P[x]["raw"]["rev_prior_m"] for x in QS[i - 3:i + 1]) - 1) * 100, 1) for i in range(4, len(QS))}
r15, r16 = P["Q4 FY15"]["raw"], P["Q4 FY16"]["raw"]
WEEK = {"Q4 FY15": round((r15["rev_m"] * 13 / 14 / r15["rev_prior_m"] - 1) * 100, 1), "Q4 FY16": round((r16["rev_m"] / (r16["rev_prior_m"] * 13 / 14) - 1) * 100, 1)}


def one_half(f):
    """The dividend of one half-year as the rate for a year."""
    for d in f["dividends"]:
        if "twice" in d["note"]:
            d["annual"] = round(d["annual"] / 2, 2)


sig = lambda v: [(f'float(LATEST["{k}"])', v) for k in ("media_pct", "parks_pct", "sales_pct", "seg_margin_bp", "op_margin_bp")]
FWD = '    fwd = [latest["sales_pct"]] * 2\n'
REFILE = 'discounted, weak = pe_now_pctl <= 30, latest["media_pct"] < floor'
FLOOR = [("EPP_MIN_PE = float(math.floor(_median([pe for _, pe, _ in YEARLY_MIN_PE])))", "EPP_MIN_PE = float(math.floor(PE_PCTL['p10']))")]
V = [
    ("main", facts0, engine0, [], None),
    ("every year as reported", facts_with(reported), engine0, [], None),
    ("fiscal 2015 at the reported $4.90", facts_with(lambda f: set_eps(f, "2015", 4.90)), engine0, [], None),
    ("fiscal 2015 without the $0.13 of its extra week", facts_with(lambda f: set_eps(f, "2015", 5.02)), engine0, [], None),
    ("the last four quarters' EPS as current-year EPS", facts0, engine0, [("    eps_now = eps_hist[last_fy]\n", f"    eps_now = {TTM!r}[latest['quarter']]\n")], None),
    ("the last four quarters' revenue growth in BASE", facts0, engine0, [(FWD, f"    fwd = [{RQ!r}[latest['quarter']]] * 2\n")], None),
    ("Q4 FY15 and Q4 FY16 growth on equal weeks", facts0, engine0, [(FWD, f'    fwd = [{WEEK!r}.get(latest["quarter"], latest["sales_pct"])] * 2\n')], None),
    ("Yahoo's factor for the ABC Radio distribution kept", facts0, engine0, [("tuple(v * fx for v in hlc) if d < spin else hlc", "hlc")], None),
    ("one half-year's dividend as the year's rate", facts_with(one_half), engine0, [], None),
    ("STREAMING never re-filed", facts0, engine0, [(REFILE, "discounted, weak = False, False")], None),
    ("STREAMING re-filed from its live date", facts0, engine0, [(REFILE, "discounted, weak = False, True")], None),
    ("a five-year P/E window", facts0, engine0, years(5), None),
    ("a three-year P/E window", facts0, engine0, years(3), None),
    ("no net buyback in BASE", facts0, sub(engine0, [("BUYBACK           = _cagr(SHARES_HIST[max(SHARES_HIST)], SHARES_HIST[min(SHARES_HIST)], max(SHARES_HIST) - min(SHARES_HIST))", "BUYBACK           = 0.0")]), [], None),
    ("EPP floor at the 10th-percentile P/E", facts0, sub(engine0, FLOOR), [], None),
    ("every data signal at BEAR", facts0, sub(engine0, sig("-9999.0")), [], None),
    ("every data signal at XBULL", facts0, sub(engine0, sig("9999.0")), [], None),
]
if __name__ == "__main__":
    print("last four quarters' EPS:", TTM)
    print("last four quarters' revenue growth:", RQ, "on equal weeks:", WEEK)
    with Pool(min(4, os.cpu_count() or 1)) as pool:
        R = dict(pool.map(run, V, chunksize=1))
    base = R["main"]
    print("main:", dict(Counter(x[0] for x in base.values())), dict(Counter(x[1] for x in base.values())))
    for name, *_ in V[1:]:
        r = R[name]
        ch = [d for d in dates if r[d][0] != base[d][0]]
        print(f"{name}: {len(ch)} classes {dict(Counter(f'{base[d][0]}->{r[d][0]}' for d in ch))} {ch[0] + '..' + ch[-1] if ch else ''}; "
              f"{sum(r[d][1] != base[d][1] for d in dates)} tiers")
