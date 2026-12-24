#!/usr/bin/env python3
"""How far each ORCL 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. The runner and its helpers are sens_orcl.py's own. No outcome is read.

    python3 retro/generators/orcl/sens_orcl_2010.py SCRATCH [PART/PARTS]        # e.g. 1/3: every third variant from the first; each part also runs 'main'

The software revenue growth in constant currency is each release's own row "Software Revenues" (the Q3 FY10 to Q2 FY14 releases); it leaves Sun's
hardware systems lines out, but not its software. The litigation and earn-out benefits are the amounts the releases name (retro/facts/ORCL.json, items_note).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "sens_orcl.py"), encoding="utf-8").read()
_part = lambda a, b: _src[_src.index(a):_src.index(b)]
_run = _part("import contextlib", "# fiscal 1998-2000 on today's share basis")
for _a, _b in (('"2008-01-01", "2009-12-31"', '"2010-01-01", "2013-12-31"'), ("len(dates) == 105", "len(dates) == 209"), ("OUT = sys.argv[1]", "OUT = os.path.join(sys.argv[1], sys.argv[2].replace('/', '_') if len(sys.argv) > 2 else 'all')")):
    assert _run.count(_a) == 1, _a
    _run = _run.replace(_a, _b)
exec(compile(_run, "sens_orcl.py (runner)", "exec"))

P = facts0["prints"]
Q = {"Q4 FY07": 0.31, **{p["quarter"]: p["eps_q"] for p in P}}
QS = [p["quarter"] for p in P]
TTM = {QS[i]: round(sum(Q[x] for x in QS[i - 3:i + 1]), 2) for i in range(3, len(QS))}
NG = {2009: 1.44, 2010: 1.67, 2011: 2.22, 2012: 2.46, 2013: 2.68}      # the releases' full-year non-GAAP EPS
SW = {"Q3 FY10": 8, "Q4 FY10": 13, "Q1 FY11": 15, "Q2 FY11": 17, "Q3 FY11": 17, "Q4 FY11": 11, "Q1 FY12": 11, "Q2 FY12": 7, "Q3 FY12": 9, "Q4 FY12": 10, "Q1 FY13": 9, "Q2 FY13": 11,
      "Q3 FY13": 5, "Q4 FY13": 5, "Q1 FY14": 8, "Q2 FY14": 5}
SUN = ("Q3 FY10", "Q4 FY10", "Q1 FY11", "Q2 FY11", "Q3 FY11")          # the quarters whose year-ago quarter holds no Sun, or a month of it
BEN = {"Q1 FY13": 306, "Q2 FY13": 145, "Q4 FY13": 269}
SIG = ("lic_pct", "sup_pct", "sales_pct", "def_pct", "op_margin_bp")
sig = lambda v: [(f'float(LATEST["{k}"])', v) for k in SIG]
CC = [('"lic_pct", "sup_pct", "def_pct", "op_margin", "op_margin_bp",\n', '"lic_pct", "sup_pct", "def_pct", "op_margin", "op_margin_bp", "lic_cc_pct", "sup_cc_pct",\n')]
CCE = [('float(LATEST["lic_pct"])', 'float(LATEST["lic_cc_pct"])'), ('float(LATEST["sup_pct"])', 'float(LATEST["sup_cc_pct"])'), ('float(LATEST["sales_pct"])', 'float(LATEST["sales_cc_pct"])')]
EPSNOW = "    eps_now = eps_hist[last_fy]\n"
CHECKP = [("        check_print(p)\n", "        pass\n")]
FWD = 'fwd = [latest["sales_cc_pct"]] * 2'


def no_hw(f):
    for p in f["prints"]:
        if "hw_m" in p:
            p["sales_pct"] = B.pct(p["raw"]["rev_prior_m"] - p["hw_prior_m"], p["raw"]["rev_m"] - p["hw_m"])


def margins(f):
    for p in f["prints"]:
        r, ago = p["raw"], f"{p['quarter'][:5]}{int(p['quarter'][-2:]) - 1:02d}"
        if p["quarter"] in BEN or ago in BEN:
            m, m0 = (r["op_m"] - BEN.get(p["quarter"], 0)) / r["rev_m"], (r["op_prior_m"] - BEN.get(ago, 0)) / r["rev_prior_m"]
            p["op_margin_bp"] = round((m - m0) * 1e4 + 0.0, 1)


def fy13(f):       # fiscal 2013 without the $306M and $387M benefits, at the year's tax rate
    e = round(2.26 - (306 + 387) * (1 - 0.2139) / 4844, 2)
    for v in f["history_vintages"]:
        if "2013" in v["eps_normalized"]:
            v["eps_normalized"]["2013"] = e
    for p in f["prints"]:
        if p["quarter"] == "Q4 FY13":
            p["fy_actual"]["eps_normalized"] = e


V = [
    ("main", facts0, engine0, [], None),
    ("BASE on software revenue in constant currency (Sun's hardware out)", facts0, engine0, [(FWD, f"fwd = [{SW!r}.get(latest['quarter'], latest['sales_cc_pct'])] * 2")], None),
    ("the same, only while the year-ago quarter lacks Sun", facts0, engine0, [(FWD, f"fwd = [{ {k: SW[k] for k in SUN}!r}.get(latest['quarter'], latest['sales_cc_pct'])] * 2")], None),
    ("BASE on revenue growth in US dollars", facts0, engine0, [(FWD, 'fwd = [latest["sales_pct"]] * 2')], None),
    ("the last four quarters' EPS as current-year EPS", facts0, engine0, [(EPSNOW, f"    eps_now = {TTM!r}[latest['quarter']]\n")], None),
    ("the last year's non-GAAP EPS as current-year EPS, GAAP history", facts0, engine0, [(EPSNOW, f"    eps_now = {NG!r}[last_fy]\n")], None),
    ("fiscal 2013 at $2.15, without the litigation and earn-out benefits", facts_with(fy13), engine0, [], None),
    ("the margin signal without those benefits", facts_with(margins), engine0, CHECKP, None),
    ("the revenue signal without hardware systems", facts_with(no_hw), engine0, CHECKP, None),
    ("history and window from fiscal 2002", facts_with(lambda f: window(f, 2002)), engine0, [], None),
    ("history and window from fiscal 2003", facts_with(lambda f: window(f, 2003)), engine0, [], None),
    ("a five-year P/E window", facts0, engine0, [("d > minus_years(as_of, 10) and", "d > minus_years(as_of, 5) and")], None),
    ("no net buyback in BASE", facts0, sub(engine0, [("BUYBACK           = _cagr(SHARES_HIST[max(SHARES_HIST)], SHARES_HIST[min(SHARES_HIST)], max(SHARES_HIST) - min(SHARES_HIST))", "BUYBACK           = 0.0")]), [], None),
    ("license, support and revenue signals in constant currency", facts0, sub(engine0, CCE), CC, None),
    ("every data signal at BEAR", facts0, sub(engine0, sig("-9999.0")), [], None),
    ("every data signal at XBULL", facts0, sub(engine0, sig("9999.0")), [], None),
]
if __name__ == "__main__":
    part, parts = map(int, (sys.argv[2] if len(sys.argv) > 2 else "1/1").split("/"))
    todo = [V[0]] + [v for i, v in enumerate(V[1:]) if i % parts == part - 1]
    with Pool(min(4, os.cpu_count() or 1)) as pool:
        R = dict(pool.map(run, todo, chunksize=1))
    base = R["main"]
    print("main:", dict(Counter(x[0] for x in base.values())), dict(Counter(x[1] for x in base.values())))
    for name, *_ in todo[1:]:
        r = R[name]
        ch = [d for d in dates if r[d][0] != base[d][0]]
        print(f"{name}: {len(ch)} classes {dict(Counter(f'{base[d][0]}->{r[d][0]}' for d in ch))} {ch[0] + '..' + ch[-1] if ch else ''}; "
              f"{sum(r[d][1] != base[d][1] for d in dates)} tiers")
