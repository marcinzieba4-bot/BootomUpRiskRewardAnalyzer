#!/usr/bin/env python3
"""How far each ORCL 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. The runner and its helpers are sens_orcl.py's own. No outcome is read.

    for k in 1 2 3 4; do python3 retro/generators/orcl/sens_orcl_2022.py SCRATCH $k/4 & done; wait        # each part also runs 'main'

The EPS of fiscal 2021, 2022 and 2026 without their one-off items are this file's own arithmetic: net income with the item taken out, over the diluted shares (the
$4.7 billion charge and the $2.7 billion gain before tax, so by at most that much).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "sens_orcl.py"), encoding="utf-8").read()
_part = lambda a, b: _src[_src.index(a):_src.index(b)]
_run = _part("import contextlib", "# fiscal 1998-2000 on today's share basis")
for _a, _b in (('"2008-01-01", "2009-12-31"', '"2022-01-01", "2026-12-18"'), ("len(dates) == 105", "len(dates) == 259"), ("OUT = sys.argv[1]", "OUT = os.path.join(sys.argv[1], sys.argv[2].replace('/', '_') if len(sys.argv) > 2 else 'all')")):
    assert _run.count(_a) == 1, _a
    _run = _run.replace(_a, _b)
exec(compile(_run, "sens_orcl.py (runner)", "exec"))

P = facts0["prints"]
QS = [p["quarter"] for p in P]
Q = {p["quarter"]: p["eps_q"] for p in P}
TTM = {QS[i]: round(sum(Q[x] for x in QS[i - 3:i + 1]), 2) for i in range(3, len(QS))}
NG = {2021: 4.67, 2022: 4.90, 2023: 5.12, 2024: 5.56, 2025: 6.03, 2026: 7.63}      # the releases' full-year non-GAAP EPS
SIG = ("lic_pct", "sup_pct", "sales_pct", "def_pct", "op_margin_bp")
sig = lambda v: [(f'float(LATEST["{k}"])', v) for k in SIG]
CC = [('"lic_pct", "sup_pct", "def_pct", "op_margin", "op_margin_bp",\n', '"lic_pct", "sup_pct", "def_pct", "op_margin", "op_margin_bp", "lic_cc_pct", "sup_cc_pct",\n')]
CCE = [('float(LATEST["lic_pct"])', 'float(LATEST["lic_cc_pct"])'), ('float(LATEST["sup_pct"])', 'float(LATEST["sup_cc_pct"])'), ('float(LATEST["sales_pct"])', 'float(LATEST["sales_cc_pct"])')]
EPSNOW = "    eps_now = eps_hist[last_fy]\n"
CHECKP = [("        check_print(p)\n", "        pass\n")]
FWD = 'fwd = [latest["sales_cc_pct"]] * 2'


def eps_at(y, e):          # one year's EPS at e in every vintage and in its Q4 print; None leaves the year out
    def fn(f):
        for v in f["history_vintages"]:
            if str(y) in v["eps_normalized"]:
                if e is None:
                    del v["eps_normalized"][str(y)]
                    v["eps_excluded"][str(y)] = {**v["eps_excluded"]["2018"], "note": "SENS"}
                else:
                    v["eps_normalized"][str(y)] = e
        for p in f["prints"]:
            if p["quarter"] == f"Q4 FY{y % 100}":
                p["fy_actual"]["eps_normalized"] = e
                if e is None:
                    p["fy_actual"]["eps_excluded"] = {"source": p["source"], "note": "SENS"}
    return facts_with(fn)


def no_guides(q, fy):
    def fn(f):
        for p in f["prints"]:
            if q:
                p.pop("q_guide", None)
            if fy:
                p.pop("fy_guides", None)
    return facts_with(fn)


def one_line(f):           # licenses, cloud and support as one line, for both signals
    for p in f["prints"]:
        r = p["raw"]
        if p.get("lic_scope") in ("licenses", "software license"):
            p["lic_pct"] = p["sup_pct"] = B.pct(r["lic_prior_m"] + r["sup_prior_m"], r["lic_m"] + r["sup_m"])


def statement(f):          # from Q1 FY26, the lines the statement prints: software for signal 1, cloud for signal 2
    for p in f["prints"]:
        if "sup_parts" in p:
            r, (c, s_) = p["raw"], p["sup_parts"]
            p["lic_pct"], p["sup_pct"] = B.pct(r["lic_prior_m"] + s_[2], r["lic_m"] + s_[1]), B.pct(c[2], c[1])


def support(f):            # from Q1 FY26, software support alone for signal 2, the nearer heir of updates and support
    for p in f["prints"]:
        if "sup_parts" in p:
            p["sup_pct"] = B.pct(p["sup_parts"][1][2], p["sup_parts"][1][1])


def margin(f):             # the margin signals of Q2 FY22 and Q2 FY23 without the litigation charge
    b = {p["quarter"]: p for p in f["prints"]}
    a, p = b["Q2 FY22"]["raw"], b["Q2 FY23"]["raw"]
    b["Q2 FY22"]["op_margin_bp"] = round(((a["op_m"] + 4700) / a["rev_m"] - a["op_prior_m"] / a["rev_prior_m"]) * 1e4, 1)
    b["Q2 FY23"]["op_margin_bp"] = round((p["op_m"] / p["rev_m"] - (p["op_prior_m"] + 4700) / p["rev_prior_m"]) * 1e4, 1)


def cc_sum(f):
    for p in f["prints"]:
        if "sup_parts" in p:
            p["sup_cc_pct"] = round(sum(x[2] * x[3] for x in p["sup_parts"]) / sum(x[2] for x in p["sup_parts"]), 1)


FYBASE = [("        fwd = [qg[\"lo\"], qg[\"hi\"]] if qg else [fg[\"pct\"]] * 2\n", "        fwd = [fy_growth] * 2\n")]
V = [
    ("main", facts0, engine0, [], None),
    ("fiscal 2022 left out", eps_at(2022, None), engine0, [], None),
    ("fiscal 2022 at $4.10, without the $4.7 billion charge", eps_at(2022, round((6717 + 4700) / 2786, 2)), engine0, [], None),
    ("fiscal 2021 at $3.79, without the $2.3 billion tax benefit", eps_at(2021, round((13746 - 2300) / 3022, 2)), engine0, [], None),
    ("fiscal 2026 at $4.90, without the $2.7 billion gain", eps_at(2026, round((16984 - 2700) / 2914, 2)), engine0, [], None),
    ("the last four quarters' EPS as current-year EPS", facts0, engine0, [(EPSNOW, f"    eps_now = {TTM!r}[latest['quarter']]\n")], None),
    ("the last year's non-GAAP EPS as current-year EPS, GAAP history", facts0, engine0, [(EPSNOW, f"    eps_now = {NG!r}[cur_fy - 1]\n")], None),
    ("no guide used: the latest quarter's growth in constant currency", no_guides(True, True), engine0, [], None),
    ("the full-year guide before the next-quarter guide", facts0, engine0, FYBASE, None),
    ("the 15% guide for fiscal 2026 not used", facts_with(lambda f: [p.pop("fy_guides") for p in f["prints"] if p["quarter"] == "Q3 FY25"]), engine0, [], None),
    ("signals 1 and 2 both on licenses, cloud and support as one line", facts_with(one_line), engine0, CHECKP, None),
    ("from Q1 FY26 signal 1 on software and signal 2 on cloud, the statement's lines", facts_with(statement), engine0, CHECKP, None),
    ("from Q1 FY26 signal 2 on software support alone", facts_with(support), engine0, CHECKP, None),
    ("the margin signals of Q2 FY22 and Q2 FY23 without the litigation charge", facts_with(margin), engine0, CHECKP, None),
    ("BASE on revenue growth in US dollars where no guide is", facts0, engine0, [(FWD, 'fwd = [latest["sales_pct"]] * 2')], None),
    ("a five-year P/E window", facts0, engine0, [("d > minus_years(as_of, 10) and", "d > minus_years(as_of, 5) and")], None),
    ("no net buyback in BASE", facts0, sub(engine0, [("BUYBACK           = _cagr(SHARES_HIST[max(SHARES_HIST)], SHARES_HIST[min(SHARES_HIST)], max(SHARES_HIST) - min(SHARES_HIST))", "BUYBACK           = 0.0")]), [], None),
    ("license, support and revenue signals in constant currency", facts_with(cc_sum), sub(engine0, CCE), CC, None),
    ("every data signal at BEAR", facts0, sub(engine0, sig("-9999.0")), [], None),
    ("every data signal at XBULL", facts0, sub(engine0, sig("9999.0")), [], None),
]
exec(compile(open(os.path.join(HERE, "sens_orcl_2014.py"), encoding="utf-8").read().split('if __name__ == "__main__":\n')[1].replace("\n    ", "\n").strip(), "sens_orcl_2014.py (report)", "exec")) if __name__ == "__main__" else None
