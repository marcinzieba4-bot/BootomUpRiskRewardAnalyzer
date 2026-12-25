#!/usr/bin/env python3
"""How far each DIS 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/dis/sens_dis.py SCRATCH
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
import build_dis as B  # noqa: E402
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
        mod = types.ModuleType("build_dis_variant")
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


def set_eps(f, y, v):
    """The year at another figure, in every vintage and on the Q4 print that reports it."""
    for h in f["history_vintages"]:
        if y in h["eps_normalized"]:
            h["eps_normalized"][y] = v
            h["eps_detail"][y].update(printed=v, source="SENS", basis="SENS")
    for p in f["prints"]:
        if str(p.get("fy_actual", {}).get("fy")) == y:
            p["fy_actual"]["eps_normalized"] = v


def reported(f):
    """Every year as reported, no company figure."""
    for h in f["history_vintages"]:
        for y, d in h["eps_detail"].items():
            h["eps_normalized"][y] = d["gaap"]
            d.update(printed=d["gaap"], source=d["gaap_source"], basis="GAAP")
    for p in f["prints"]:
        if "fy_actual" in p:
            p["fy_actual"]["eps_normalized"] = p["fy_actual"]["eps_reported"]


def start(f, y0):
    """The history from y0 (the exclusion of the years before it); the window follows in the builder."""
    for h in f["history_vintages"]:
        for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "eps_detail", "shares_detail"):
            h[k] = {y: v for y, v in h[k].items() if int(y) >= y0}


WIN = "window = [d for d in days if d > minus_years(as_of, 10)]"
since = lambda day: [(WIN, WIN[:-1] + f" and d >= '{day}']")]
years = lambda n: [(WIN, WIN.replace("10", str(n)))]
q = {p["quarter"]: p["eps_q"] for p in facts0["prints"]}
q.update({"Q4 FY06": 0.36, "Q1 FY07": 0.49, "Q2 FY07": 0.43, "Q3 FY08": 0.62})      # the year-ago columns of later releases, for this test only
QS = [f"Q{i} FY{y:02d}" for y in (6, 7, 8, 9) for i in (1, 2, 3, 4)][3:]
TTM = {QS[i]: round(sum(q[x] for x in QS[i - 3:i + 1]), 2) for i in range(3, len(QS))}
sig = lambda v: [(f'float(LATEST["{k}"])', v) for k in ("media_pct", "parks_pct", "sales_pct", "seg_margin_bp", "op_margin_bp")]
WEEK = round(((9867 * 13 / 14) / 9445 - 1) * 100, 1)
FLOOR = [("EPP_MIN_PE = float(math.floor(_median([pe for _, pe, _ in YEARLY_MIN_PE])))", "EPP_MIN_PE = float(math.floor(PE_PCTL['p10']))")]
V = [
    ("main", facts0, engine0, [], None),
    ("fiscal 2001 excluded: the history and the window from fiscal 2002", facts_with(lambda f: start(f, 2002)), engine0, since("2001-10-01"), None),
    ("the history and the window from fiscal 2003, without ABC Radio throughout", facts_with(lambda f: start(f, 2003)), engine0, since("2002-10-01"), None),
    ("fiscal 2001 at the pro forma $0.72", facts_with(lambda f: set_eps(f, "2001", 0.72)), engine0, [], None),
    ("fiscal 1999 at $0.66, without restructuring and Infoseek", facts_with(lambda f: set_eps(f, "1999", 0.66)), engine0, [], None),
    ("fiscal 2002 at the reported $0.60", facts_with(lambda f: set_eps(f, "2002", 0.60)), engine0, [], None),
    ("fiscal 2007 at the reported $2.24", facts_with(lambda f: set_eps(f, "2007", 2.24)), engine0, [], None),
    ("every year as reported, 2001 at $0.11", facts_with(reported), engine0, [], None),
    ("the last four quarters' EPS as current-year EPS", facts0, engine0, [("    eps_now = eps_hist[last_fy]\n", f"    eps_now = {TTM!r}[latest['quarter']]\n")], None),
    ("Yahoo's factor for the ABC Radio distribution kept", facts0, engine0, [("tuple(v * fx for v in hlc) if d < spin else hlc", "hlc")], None),
    ("a five-year P/E window", facts0, engine0, years(5), None),
    ("a three-year P/E window", facts0, engine0, years(3), None),
    ("Q4 FY09 growth on 13 of its 14 weeks", facts0, engine0, [('    fwd = [latest["sales_pct"]] * 2\n', f'    fwd = [{WEEK} if latest["quarter"] == "Q4 FY09" else latest["sales_pct"]] * 2\n')], None),
    ("no net buyback in BASE", facts0, sub(engine0, [("BUYBACK           = _cagr(SHARES_HIST[max(SHARES_HIST)], SHARES_HIST[min(SHARES_HIST)], max(SHARES_HIST) - min(SHARES_HIST))", "BUYBACK           = 0.0")]), [], None),
    ("EPP floor at the 10th-percentile P/E", facts0, sub(engine0, FLOOR), [], None),
    ("every data signal at BEAR", facts0, sub(engine0, sig("-9999.0")), [], None),
    ("every data signal at XBULL", facts0, sub(engine0, sig("9999.0")), [], None),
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
