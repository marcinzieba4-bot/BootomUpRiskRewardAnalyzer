#!/usr/bin/env python3
"""How far each DIS 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier (sens_dis.py's machinery). No outcome is read. Four processes.

    python3 retro/generators/dis/sens_dis_2010.py SCRATCH
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "sens_dis.py"), encoding="utf-8").read()
_src = _src[:_src.index("q = {p[")].replace('"2008-01-01", "2009-12-31"', '"2010-01-04", "2013-12-31"').replace("== 105", "== 209")
exec(compile(_src, os.path.join(HERE, "sens_dis.py"), "exec"))

P = {p["quarter"]: p for p in facts0["prints"]}
QS = [f"Q{q} FY{y:02d}" for y in range(8, 14) for q in (1, 2, 3, 4)]
EQ = {q: P[q]["eps_q"] for q in QS}
EQ["Q1 FY09"] = 0.41                             # without its gain, as the Q1 FY10 release prints it
TTM = {QS[i]: round(sum(EQ[x] for x in QS[i - 3:i + 1]), 2) for i in range(4, len(QS))}
RQ = {QS[i]: round((sum(P[x]["raw"]["rev_m"] for x in QS[i - 3:i + 1]) / sum(P[x]["raw"]["rev_prior_m"] for x in QS[i - 3:i + 1]) - 1) * 100, 1) for i in range(4, len(QS))}
WEEK = round((9742 / (9867 * 13 / 14) - 1) * 100, 1)


def q4_early(f):
    """The Q4 FY10 release from its own date line, 2010-11-11 after the close, not from its 8-K."""
    for p in f["prints"]:
        if p["quarter"] == "Q4 FY10":
            p["published"] = "2010-11-12"
            f["sources"][p["source"]]["published"] = "2010-11-12"


sig = lambda v: [(f'float(LATEST["{k}"])', v) for k in ("media_pct", "parks_pct", "sales_pct", "seg_margin_bp", "op_margin_bp")]
FWD = '    fwd = [latest["sales_pct"]] * 2\n'
FLOOR = [("EPP_MIN_PE = float(math.floor(_median([pe for _, pe, _ in YEARLY_MIN_PE])))", "EPP_MIN_PE = float(math.floor(PE_PCTL['p10']))")]
V = [
    ("main", facts0, engine0, [], None),
    ("fiscal 2001 excluded: the history and the window from fiscal 2002", facts_with(lambda f: start(f, 2002)), engine0, since("2001-10-01"), None),
    ("the history and the window from fiscal 2003, without ABC Radio throughout", facts_with(lambda f: start(f, 2003)), engine0, since("2002-10-01"), None),
    ("fiscal 2001 at the pro forma $0.72", facts_with(lambda f: set_eps(f, "2001", 0.72)), engine0, [], None),
    ("every year as reported, 2001 at $0.11", facts_with(reported), engine0, [], None),
    ("the last four quarters' EPS as current-year EPS", facts0, engine0, [("    eps_now = eps_hist[last_fy]\n", f"    eps_now = {TTM!r}[latest['quarter']] if latest['quarter'] != 'Q4 FY09' else eps_hist[last_fy]\n")], None),
    ("the last four quarters' revenue growth in BASE", facts0, engine0, [(FWD, f"    fwd = [{RQ!r}.get(latest['quarter'], latest['sales_pct'])] * 2\n")], None),
    ("Q4 FY10 growth on 13 of the year-ago 14 weeks", facts0, engine0, [(FWD, f'    fwd = [{WEEK} if latest["quarter"] == "Q4 FY10" else latest["sales_pct"]] * 2\n')], None),
    ("the Q4 FY10 release from its own date line", facts_with(q4_early), engine0, [], None),
    ("Yahoo's factor for the ABC Radio distribution kept", facts0, engine0, [("tuple(v * fx for v in hlc) if d < spin else hlc", "hlc")], None),
    ("a five-year P/E window", facts0, engine0, years(5), None),
    ("a three-year P/E window", facts0, engine0, years(3), None),
    ("no net buyback in BASE", facts0, sub(engine0, [("BUYBACK           = _cagr(SHARES_HIST[max(SHARES_HIST)], SHARES_HIST[min(SHARES_HIST)], max(SHARES_HIST) - min(SHARES_HIST))", "BUYBACK           = 0.0")]), [], None),
    ("EPP floor at the 10th-percentile P/E", facts0, sub(engine0, FLOOR), [], None),
    ("every data signal at BEAR", facts0, sub(engine0, sig("-9999.0")), [], None),
    ("every data signal at XBULL", facts0, sub(engine0, sig("9999.0")), [], None),
]
if __name__ == "__main__":
    print("last four quarters' EPS:", TTM)
    print("last four quarters' revenue growth:", RQ, "Q4 FY10 on equal weeks:", WEEK)
    with Pool(min(4, os.cpu_count() or 1)) as pool:
        R = dict(pool.map(run, V, chunksize=1))
    base = R["main"]
    print("main:", dict(Counter(x[0] for x in base.values())), dict(Counter(x[1] for x in base.values())))
    for name, *_ in V[1:]:
        r = R[name]
        ch = [d for d in dates if r[d][0] != base[d][0]]
        print(f"{name}: {len(ch)} classes {dict(Counter(f'{base[d][0]}->{r[d][0]}' for d in ch))} {ch[0] + '..' + ch[-1] if ch else ''}; "
              f"{sum(r[d][1] != base[d][1] for d in dates)} tiers")
