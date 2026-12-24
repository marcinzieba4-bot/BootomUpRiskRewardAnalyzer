#!/usr/bin/env python3
"""How far each EMR 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/emr/sens_emr.py SCRATCH
"""
import contextlib
import copy
import io
import json
import os
import runpy
import shutil
import sys
import types
from collections import Counter
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
import build_emr as B  # noqa: E402
import retro_tool as T  # noqa: E402

OUT = sys.argv[1]
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
dates = B.weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()


def sub(text, pairs):
    for old, new in pairs:
        assert text.count(old) == 1, old
        text = text.replace(old, new)
    return text


def run(v):
    name, facts, eng, pairs, prices = v
    out = os.path.join(OUT, "".join(c if c.isalnum() else "_" for c in name)[:60])
    shutil.rmtree(out, ignore_errors=True)
    mod = B
    if pairs:
        mod = types.ModuleType("build_emr_variant")
        mod.__file__ = B.__file__
        exec(compile(sub(open(B.__file__, encoding="utf-8").read(), pairs), B.__file__, "exec"), mod.__dict__)
    res = {}
    for d in dates:
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            mod.build(d, facts, prices or raw, spx, eng, out)
            buf.seek(0), buf.truncate()
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    shutil.rmtree(out)
    return name, res


def facts_with(fn):
    f = copy.deepcopy(facts0)
    fn(f)
    return f


def set_eps(f, y):
    """The year's EPS set to its reported figure in each vintage."""
    for h in f["history_vintages"]:
        if y in h["eps_normalized"]:
            d = h["eps_detail"][y]
            h["eps_normalized"][y] = d["gaap"]
            d.update(printed=d["gaap"] * d["divided_by"], basis="GAAP")


def drop(f, *keys):
    for g in f["guides"]:
        for k in keys:
            g.pop(k, None)


def orders_mid(n):
    import re
    v = [float(x) for x in re.findall(r"[-+]?\d+", n["total"])]
    return round(sum(v) / len(v), 2)


ORD = [(n["published"], orders_mid(n)) for n in facts0["notes"] if n["topic"] == "orders"]
GO = [("    if gq:\n        fwd, fwd_period", f"    if True:\n        fwd = [[v for d, v in {ORD!r} if d <= as_of][-1]] * 2\n        fwd_period, fwd_short, fwd_label, fwd_note = 'orders', 'orders', 'orders', 'orders'\n    elif gq:\n        fwd, fwd_period")]
REP = [("    if gq:\n        fwd, fwd_period", "    if gr:\n        fwd = gr['reported']\n        fwd_period, fwd_short, fwd_label, fwd_note = fy_now, 'reported', 'reported', 'reported'\n    elif gq:\n        fwd, fwd_period")]
STALE = [('ge, gu, gr, gm, gw = (stated(k) for k in ("eps_guide", "underlying", "reported", "op_margin", "margin_words"))',
          'ge, gu, gr, gm, gw = (stated(k) for k in ("eps_guide", "underlying", "reported", "op_margin", "margin_words"))\n    gm = gm if guides and gm and gm["published"] >= [g for g in guides if "eps_guide" in g][-1]["published"] else None')]
LASTQ = [("    if gq:\n        fwd, fwd_period", "    if True:\n        fwd = [latest['underlying_pct']] * 2\n        fwd_period, fwd_short, fwd_label, fwd_note = 'q', 'q', 'q', 'q'\n    elif gq:\n        fwd, fwd_period")]
q = {p["quarter"]: p["eps_q"] for p in facts0["prints"]}
q.update({"Q1 FY07": 0.55, "Q2 FY07": 0.61})                 # the year-ago columns of the Q1 and Q2 FY08 releases
QS = ["Q1 FY07", "Q2 FY07", "Q3 FY07", "Q4 FY07", "Q1 FY08", "Q2 FY08", "Q3 FY08", "Q4 FY08", "Q1 FY09", "Q2 FY09", "Q3 FY09", "Q4 FY09"]
TTM = {QS[i]: round(sum(q[x] for x in QS[i - 3:i + 1]), 2) for i in range(3, len(QS))}
sig = lambda v: [(f'float(LATEST["{k}"])', v) for k in ("underlying_pct", "eps_pct", "sales_pct", "pt_margin_bp")] + \
    [('round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])', v)]
V = [
    ("main", facts0, engine0, [], None),
    ("2001 and 2005 EPS as reported", facts_with(lambda f: [set_eps(f, y) for y in ("2001", "2005")]), engine0, [], None),
    ("2001 EPS as reported ($1.22)", facts_with(lambda f: set_eps(f, "2001")), engine0, [], None),
    ("2005 EPS as reported ($1.70, then $1.69)", facts_with(lambda f: set_eps(f, "2005")), engine0, [], None),
    ("BASE on the FY2010 range, not the next quarter's", facts_with(lambda f: drop(f, "q_underlying")), engine0, [], None),
    ("BASE on the reported sales ranges", facts0, engine0, REP, None),
    ("BASE on the latest quarter's underlying growth", facts0, engine0, LASTQ, None),
    ("BASE on the latest monthly orders (midpoint)", facts0, engine0, GO, None),
    ("no guided margin step", facts_with(lambda f: drop(f, "op_margin", "op_margin_base")), engine0, [], None),
    ("no margin range once a later EPS range comes without one", facts0, engine0, STALE, None),
    ("no EPS guide: the last full year's EPS", facts_with(lambda f: drop(f, "eps_guide", "eps_note")), engine0, [], None),
    ("the last four quarters' EPS as current-year EPS", facts0, engine0, [("    if gq:\n        fwd, fwd_period", f"    eps_now = {TTM!r}[latest['quarter']]\n    if gq:\n        fwd, fwd_period")], None),
    ("a five-year P/E window", facts0, engine0, [("d > minus_years(as_of, 10) and", "d > minus_years(as_of, 5) and")], None),
    ("no net buyback in BASE", facts0, sub(engine0, [("BUYBACK           = _cagr(SHARES_HIST[max(SHARES_HIST)], SHARES_HIST[min(SHARES_HIST)], max(SHARES_HIST) - min(SHARES_HIST))", "BUYBACK           = 0.0")]), [], None),
    ("no FY2007 recast before the FY2008 10-K", facts_with(lambda f: f.update(recasts=[])), engine0, [], None),
    ("every data signal at BEAR", facts0, sub(engine0, sig("-99999.0")), [], None),
    ("every data signal at XBULL", facts0, sub(engine0, sig("99999.0")), [], None),
]
if __name__ == "__main__":
    print("last four quarters' EPS:", TTM)
    with Pool(min(4, os.cpu_count() or 1)) as pool:
        R = dict(pool.map(run, V, chunksize=1))
    base = R["main"]
    print("main:", dict(Counter(x[0] for x in base.values())), dict(Counter(x[1] for x in base.values())))
    for name, *_ in V[1:]:
        r = R[name]
        ch = [d for d in dates if r[d][0] != base[d][0]]
        print(f"{name}: {len(ch)} classes {dict(Counter(f'{base[d][0]}->{r[d][0]}' for d in ch))} {ch[0] + '..' + ch[-1] if ch else ''}; "
              f"{sum(r[d][1] != base[d][1] for d in dates)} tiers")
