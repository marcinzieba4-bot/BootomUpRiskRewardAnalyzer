#!/usr/bin/env python3
"""How far each ORCL 2014-2017 judgement call moves the classes: rebuild the 209 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. The runner and its helpers are sens_orcl.py's own. No outcome is read.

    python3 retro/generators/orcl/sens_orcl_2014.py SCRATCH [PART/PARTS]        # e.g. 1/3: every third variant from the first; each part also runs 'main'

Growth of signal 1 in constant currency is not printed for the summed lines: it is their printed rates, weighted by the year-ago amounts.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "sens_orcl.py"), encoding="utf-8").read()
_part = lambda a, b: _src[_src.index(a):_src.index(b)]
_run = _part("import contextlib", "# fiscal 1998-2000 on today's share basis")
for _a, _b in (('"2008-01-01", "2009-12-31"', '"2014-01-01", "2017-12-31"'), ("len(dates) == 105", "len(dates) == 209"), ("OUT = sys.argv[1]", "OUT = os.path.join(sys.argv[1], sys.argv[2].replace('/', '_') if len(sys.argv) > 2 else 'all')")):
    assert _run.count(_a) == 1, _a
    _run = _run.replace(_a, _b)
exec(compile(_run, "sens_orcl.py (runner)", "exec"))

P = facts0["prints"]
Q = {"Q4 FY07": 0.31, **{p["quarter"]: p["eps_q"] for p in P}}
QS = [p["quarter"] for p in P]
TTM = {QS[i]: round(sum(Q[x] for x in QS[i - 3:i + 1]), 2) for i in range(3, len(QS))}
NG = {2013: 2.68, 2014: 2.87, 2015: 2.77, 2016: 2.61, 2017: 2.74}      # the releases' full-year non-GAAP EPS
BEN = {"Q1 FY13": 306, "Q2 FY13": 145, "Q4 FY13": 269}
SIG = ("lic_pct", "sup_pct", "sales_pct", "def_pct", "op_margin_bp")
sig = lambda v: [(f'float(LATEST["{k}"])', v) for k in SIG]
CC = [('"lic_pct", "sup_pct", "def_pct", "op_margin", "op_margin_bp",\n', '"lic_pct", "sup_pct", "def_pct", "op_margin", "op_margin_bp", "lic_cc_pct", "sup_cc_pct",\n')]
CCE = [('float(LATEST["lic_pct"])', 'float(LATEST["lic_cc_pct"])'), ('float(LATEST["sup_pct"])', 'float(LATEST["sup_cc_pct"])'), ('float(LATEST["sales_pct"])', 'float(LATEST["sales_cc_pct"])')]
EPSNOW = "    eps_now = eps_hist[last_fy]\n"
CHECKP = [("        check_print(p)\n", "        pass\n")]
FWD = 'fwd = [latest["sales_cc_pct"]] * 2'


def licenses(pick):        # signal 1 on other lines of the same releases
    def fn(f):
        for p in f["prints"]:
            if "lic_parts" in p:
                p["lic_pct"] = B.pct(*[sum(x[i] for x in pick(p)) for i in (2, 1)])
    return facts_with(fn)


alone = lambda p: p["lic_parts"][:1]
with_saas = lambda p: p["lic_parts"] if p["lic_scope"] == "cloud software" else p["lic_parts"][:1] + p["cloud_lines"][:1]
all_cloud = lambda p: p["lic_parts"] + (p["cloud_lines"] if p["lic_scope"] == "cloud software" else [])


def cc_sum(f):
    for p in f["prints"]:
        if "lic_parts" in p:
            p["lic_cc_pct"] = round(sum(x[2] * x[3] for x in p["lic_parts"]) / sum(x[2] for x in p["lic_parts"]), 1)


def margins(f):
    for p in f["prints"]:
        r, ago = p["raw"], f"{p['quarter'][:5]}{int(p['quarter'][-2:]) - 1:02d}"
        if ago in BEN:
            p["op_margin_bp"] = round((r["op_m"] / r["rev_m"] - (r["op_prior_m"] - BEN[ago]) / r["rev_prior_m"]) * 1e4 + 0.0, 1)


def fy13(f):       # fiscal 2013 without the $306M and $387M benefits, at the year's tax rate
    e = round(2.26 - (306 + 387) * (1 - 0.2139) / 4844, 2)
    for v in f["history_vintages"]:
        if "2013" in v["eps_normalized"]:
            v["eps_normalized"]["2013"] = e


V = [
    ("main", facts0, engine0, [], None),
    ("signal 1 on new software licenses alone, from the Q4 FY14 print", licenses(alone), engine0, CHECKP, None),
    ("signal 1 on licenses with SaaS, without platform services, from the Q4 FY17 print", licenses(with_saas), engine0, CHECKP, None),
    ("signal 1 on licenses with all cloud services from the Q4 FY14 print", licenses(all_cloud), engine0, CHECKP, None),
    ("BASE on revenue growth in US dollars", facts0, engine0, [(FWD, 'fwd = [latest["sales_pct"]] * 2')], None),
    ("the last four quarters' EPS as current-year EPS", facts0, engine0, [(EPSNOW, f"    eps_now = {TTM!r}[latest['quarter']]\n")], None),
    ("the last year's non-GAAP EPS as current-year EPS, GAAP history", facts0, engine0, [(EPSNOW, f"    eps_now = {NG!r}[last_fy]\n")], None),
    ("fiscal 2013 at $2.15, without the litigation and earn-out benefits", facts_with(fy13), engine0, [], None),
    ("the margin signal without those benefits", facts_with(margins), engine0, CHECKP, None),
    ("a five-year P/E window", facts0, engine0, [("d > minus_years(as_of, 10) and", "d > minus_years(as_of, 5) and")], None),
    ("no net buyback in BASE", facts0, sub(engine0, [("BUYBACK           = _cagr(SHARES_HIST[max(SHARES_HIST)], SHARES_HIST[min(SHARES_HIST)], max(SHARES_HIST) - min(SHARES_HIST))", "BUYBACK           = 0.0")]), [], None),
    ("license, support and revenue signals in constant currency", facts_with(cc_sum), sub(engine0, CCE), CC, None),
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
