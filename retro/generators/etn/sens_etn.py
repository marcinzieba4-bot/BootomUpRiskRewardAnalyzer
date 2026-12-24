#!/usr/bin/env python3
"""How far each ETN 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/etn/sens_etn.py SCRATCH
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
import build_etn as B  # noqa: E402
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
        mod = types.ModuleType("build_etn_variant")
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


def drop(f, *keys):
    for g in f["guides"]:
        for k in keys:
            g.pop(k, None)


# per share after tax, on the fact sheet's share basis: what the company's operating earnings leave out (FY2001-FY2008 10-Ks and the Q4 2002 to
# Q4 2008 figures beside net income; figures printed before the 2004 split are halved); 1999 is a net gain
OPS = {"1997": 0.0, "1998": 0.115, "1999": -1.205, "2000": 0.14, "2001": 0.455, "2002": 0.24, "2003": 0.27, "2004": 0.17, "2005": 0.15, "2006": 0.17, "2007": 0.28, "2008": 0.31}


def operating(f, years=OPS, guides=True):
    """EPS before the unusual items the company leaves out, for the years given; with its guides on the same basis."""
    for rec in f["history_vintages"]:
        for y in rec["eps_normalized"]:
            rec["eps_normalized"][y] = round(rec["eps_normalized"][y] + (OPS[y] if y in years else 0), 4)
    for x in [p["fy_actual"] for p in f["prints"] if "fy_actual" in p] + f["recasts"]:
        x["eps_normalized"] = round(x["eps_normalized"] + (OPS[str(x["fy"])] if str(x["fy"]) in years else 0), 4)
    for g in f["guides"]:
        if guides and "op_eps_guide" in g:
            g["eps_guide"] = g["op_eps_guide"]


def without_discontinued(f):
    """FY2007's guide less the $.20 a share of discontinued operations booked in its first nine months (Q3 2007 release)."""
    for g in f["guides"]:
        if g["fy"] == 2007 and "eps_guide" in g:
            g["eps_guide"] = [round(x - 0.20, 2) for x in g["eps_guide"]]


HEAD = "    if gq:\n        fwd, fwd_period"
NOW = lambda expr, cond="True": [(HEAD, f"    if {cond}:\n        fwd = {expr}\n        fwd_period, fwd_short, fwd_label, fwd_note = 'v', 'v', 'v', 'v'\n    elif gq:\n        fwd, fwd_period")]
SPIN = [("for x in dists if d < x[\"effective\"])\n    px", "for x in [])\n    px")]
q = {p["quarter"]: p["eps_q"] for p in facts0["prints"]}
q.update({"Q4 FY06": 1.56, "Q1 FY07": 1.53})                 # the year-ago columns of the Q4 FY07 and Q1 FY08 releases
QS = ["Q4 FY06", "Q1 FY07", "Q2 FY07", "Q3 FY07", "Q4 FY07", "Q1 FY08", "Q2 FY08", "Q3 FY08", "Q4 FY08", "Q1 FY09", "Q2 FY09", "Q3 FY09"]
TTM = {QS[i]: round(sum(q[x] for x in QS[i - 3:i + 1]), 2) for i in range(3, len(QS))}
sig = lambda v: [(f'float(LATEST["{k}"])', v) for k in ("organic_pct", "eps_pct", "sales_pct", "pt_margin_bp")] + \
    [('round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])', v)]
V = [
    ("main", facts0, engine0, [], None),
    ("the company's operating EPS throughout, history and guides", facts_with(operating), engine0, [], None),
    ("1999 without its gains on businesses sold", facts_with(lambda f: operating(f, ("1999",), False)), engine0, [], None),
    ("2001 before its unusual items", facts_with(lambda f: operating(f, ("2001",), False)), engine0, [], None),
    ("FY2007's guide without discontinued operations", facts_with(without_discontinued), engine0, [], None),
    ("prices before 2001 without the Axcelis shares", facts0, engine0, SPIN, None),
    ("BASE on the end-market outlook alone", facts_with(lambda f: drop(f, "outgrow_m", "outgrow_base_m")), engine0, [], None),
    ("BASE on the year's outlook, never the next quarter's", facts_with(lambda f: drop(f, "q_markets")), engine0, [], None),
    ("BASE on the Q2 2009 sales assumption ($3.0-3.1B against $4,279M)", facts0, engine0, NOW("[-29.9, -27.6]", "latest['quarter'] == 'Q1 FY09'"), None),
    ("BASE on the net sales outlook, deals and currency in", facts0, engine0, NOW("gr['reported']", "gr"), None),
    ("BASE on the latest quarter's organic growth", facts0, engine0, NOW("[latest['organic_pct']] * 2"), None),
    ("no EPS guide: the last full year's EPS", facts_with(lambda f: drop(f, "eps_guide", "eps_note")), engine0, [], None),
    ("the last four quarters' EPS as current-year EPS", facts0, engine0, [(HEAD, f"    eps_now = {TTM!r}[latest['quarter']]\n" + HEAD)], None),
    ("a five-year P/E window", facts0, engine0, [("d > minus_years(as_of, 10) and", "d > minus_years(as_of, 5) and")], None),
    ("no net buyback in BASE", facts0, sub(engine0, [("BUYBACK           = _cagr(SHARES_HIST[max(SHARES_HIST)], SHARES_HIST[min(SHARES_HIST)], max(SHARES_HIST) - min(SHARES_HIST))", "BUYBACK           = 0.0")]), [], None),
    ("no FY2006 recast before the FY2007 10-K", facts_with(lambda f: f.update(recasts=[])), engine0, [], None),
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
