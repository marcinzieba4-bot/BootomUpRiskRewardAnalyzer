#!/usr/bin/env python3
"""How far each ORCL 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. The runner and its helpers are sens_orcl.py's own. No outcome is read.

    for k in 1 2 3 4; do python3 retro/generators/orcl/sens_orcl_2018.py SCRATCH $k/4 & done; wait        # each part also runs 'main'

The EPS of fiscal 2018 and 2021 without their tax items are this file's own arithmetic: net income with the item taken out, over the diluted shares.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "sens_orcl.py"), encoding="utf-8").read()
_part = lambda a, b: _src[_src.index(a):_src.index(b)]
_run = _part("import contextlib", "# fiscal 1998-2000 on today's share basis")
for _a, _b in (('"2008-01-01", "2009-12-31"', '"2018-01-01", "2021-12-31"'), ("len(dates) == 105", "len(dates) == 209"), ("OUT = sys.argv[1]", "OUT = os.path.join(sys.argv[1], sys.argv[2].replace('/', '_') if len(sys.argv) > 2 else 'all')")):
    assert _run.count(_a) == 1, _a
    _run = _run.replace(_a, _b)
exec(compile(_run, "sens_orcl.py (runner)", "exec"))

P = facts0["prints"]
QS = [p["quarter"] for p in P]
Q = {p["quarter"]: p["eps_q"] for p in P}
TTM = {QS[i]: round(sum(Q[x] for x in QS[i - 3:i + 1]), 2) for i in range(3, len(QS))}
NG = {2017: 2.74, 2018: 3.12, 2019: 3.52, 2020: 3.85, 2021: 4.67}      # the releases' full-year non-GAAP EPS
SIG = ("lic_pct", "sup_pct", "sales_pct", "def_pct", "op_margin_bp")
sig = lambda v: [(f'float(LATEST["{k}"])', v) for k in SIG]
CC = [('"lic_pct", "sup_pct", "def_pct", "op_margin", "op_margin_bp",\n', '"lic_pct", "sup_pct", "def_pct", "op_margin", "op_margin_bp", "lic_cc_pct", "sup_cc_pct",\n')]
CCE = [('float(LATEST["lic_pct"])', 'float(LATEST["lic_cc_pct"])'), ('float(LATEST["sup_pct"])', 'float(LATEST["sup_cc_pct"])'), ('float(LATEST["sales_pct"])', 'float(LATEST["sales_cc_pct"])')]
EPSNOW = "    eps_now = eps_hist[last_fy]\n"
CHECKP = [("        check_print(p)\n", "        pass\n")]
FWD = 'fwd = [latest["sales_cc_pct"]] * 2'


def fy18(kept):            # fiscal 2018 back in the history: at GAAP, or without the $7.0 billion charge
    def fn(f):
        for v in f["history_vintages"]:
            x = v.pop("eps_excluded", {}).get("2018")
            if x:
                v["eps_normalized"]["2018"] = x["eps_printed"] if kept else round(x["eps_printed"] + 7000 / 4238, 2)
        for p in f["prints"]:
            x = p.get("fy_actual", {}).pop("eps_excluded", None)
            if x:
                p["fy_actual"]["eps_normalized"] = x["eps_printed"] if kept else round(x["eps_printed"] + 7000 / 4238, 2)
    return facts_with(fn)


def fy21(f):
    e = round((13746 - 2300) / 3022, 2)
    for v in f["history_vintages"]:
        if "2021" in v["eps_normalized"]:
            v["eps_normalized"]["2021"] = e
    for p in f["prints"]:
        if p["quarter"] == "Q4 FY21":
            p["fy_actual"]["eps_normalized"] = e


def one_line(f):           # licenses, cloud services and support as one line, for both signals
    for p in f["prints"]:
        r = p["raw"]
        if p.get("lic_scope") in ("licenses", "cloud services"):
            p["lic_pct"] = p["sup_pct"] = B.pct(r["lic_prior_m"] + r["sup_prior_m"], r["lic_m"] + r["sup_m"])


def margin22(f):
    p = f["prints"][-1]
    r = p["raw"]
    assert p["quarter"] == "Q2 FY22"
    p["op_margin_bp"] = round(((r["op_m"] + 4700) / r["rev_m"] - r["op_prior_m"] / r["rev_prior_m"]) * 1e4, 1)


def own_ago(f):            # the FY19 prints against the year-ago quarters as first published
    b = {p["quarter"]: p for p in f["prints"]}
    for q in ("Q1", "Q2", "Q3", "Q4"):
        p, a = b[f"{q} FY19"], b[f"{q} FY18"]
        lic, sup = (a["raw"]["lic_m"], a["raw"]["sup_m"]) if q == "Q4" else (a["lic_parts"][0][1], a["raw"]["sup_m"] + a["lic_parts"][1][1])
        p.update(lic_pct=B.pct(lic, p["raw"]["lic_m"]), sup_pct=B.pct(sup, p["raw"]["sup_m"]), sales_pct=B.pct(a["raw"]["rev_m"], p["raw"]["rev_m"]),
                 op_margin_bp=round((p["raw"]["op_m"] / p["raw"]["rev_m"] - a["raw"]["op_m"] / a["raw"]["rev_m"]) * 1e4, 1))


def cc_sum(f):
    for p in f["prints"]:
        if "lic_parts" in p:
            p["lic_cc_pct"] = round(sum(x[2] * x[3] for x in p["lic_parts"]) / sum(x[2] for x in p["lic_parts"]), 1)


V = [
    ("main", facts0, engine0, [], None),
    ("fiscal 2018 kept at GAAP, $0.90 and later $0.85", fy18(True), engine0, [], None),
    ("fiscal 2018 without the charge, $2.55 and later $2.50", fy18(False), engine0, [], None),
    ("fiscal 2021 at $3.79, without the $2.3 billion tax benefit", facts_with(fy21), engine0, [], None),
    ("the last four quarters' EPS as current-year EPS", facts0, engine0, [(EPSNOW, f"    eps_now = {TTM!r}[latest['quarter']]\n")], None),
    ("the last year's non-GAAP EPS as current-year EPS, GAAP history", facts0, engine0, [(EPSNOW, f"    eps_now = {NG!r}[cur_fy - 1]\n")], None),
    ("signals 1 and 2 both on licenses, cloud services and support as one line", facts_with(one_line), engine0, CHECKP, None),
    ("the FY19 prints against the year-ago quarters as first published", facts_with(own_ago), engine0, CHECKP, None),
    ("the margin signal of Q2 FY22 without the litigation charge", facts_with(margin22), engine0, CHECKP, None),
    ("BASE on revenue growth in US dollars", facts0, engine0, [(FWD, 'fwd = [latest["sales_pct"]] * 2')], None),
    ("a five-year P/E window", facts0, engine0, [("d > minus_years(as_of, 10) and", "d > minus_years(as_of, 5) and")], None),
    ("no net buyback in BASE", facts0, sub(engine0, [("BUYBACK           = _cagr(SHARES_HIST[max(SHARES_HIST)], SHARES_HIST[min(SHARES_HIST)], max(SHARES_HIST) - min(SHARES_HIST))", "BUYBACK           = 0.0")]), [], None),
    ("license, support and revenue signals in constant currency", facts_with(cc_sum), sub(engine0, CCE), CC, None),
    ("every data signal at BEAR", facts0, sub(engine0, sig("-9999.0")), [], None),
    ("every data signal at XBULL", facts0, sub(engine0, sig("9999.0")), [], None),
]
exec(compile(open(os.path.join(HERE, "sens_orcl_2014.py"), encoding="utf-8").read().split('if __name__ == "__main__":\n')[1].replace("\n    ", "\n").strip(), "sens_orcl_2014.py (report)", "exec")) if __name__ == "__main__" else None
