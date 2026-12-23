#!/usr/bin/env python3
"""How far each SLB 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/slb/sens_slb.py SCRATCH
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
import build_slb as B  # noqa: E402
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
        mod = types.ModuleType("build_slb_variant")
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
    for h in f["history_vintages"]:
        if y in h["eps_normalized"]:
            h["eps_normalized"][y] = v
            h["eps_detail"][y]["printed"] = v * h["eps_detail"][y]["divided_by"]
    for p in f["prints"]:
        if str(p.get("fy_actual", {}).get("fy")) == y:
            p["fy_actual"]["eps_normalized"] = v


def gaap(f):
    d = {y: x["gaap"] for h in facts0["history_vintages"] for y, x in h["eps_detail"].items()}
    for y, v in d.items():
        set_eps(f, y, v)


def from_2000(f):
    for h in f["history_vintages"]:
        h["pe_window_start"] = "2000-01-01"
        for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "eps_detail", "shares_detail"):
            h[k] = {y: v for y, v in h[k].items() if y >= "2000"}


q = {p["quarter"]: p["eps_q"] for p in facts0["prints"]}
q.update({"Q1 2007": 0.96, "Q4 2006": 0.92})                 # the year-ago columns and the previous quarters named in the releases
QS = ["Q4 2006", "Q1 2007", "Q2 2007", "Q3 2007", "Q4 2007", "Q1 2008", "Q2 2008", "Q3 2008", "Q4 2008", "Q1 2009", "Q2 2009", "Q3 2009"]
TTM = {QS[i]: round(sum(q[x] for x in QS[i - 3:i + 1]), 2) for i in range(3, len(QS))}
g = facts0["gross_margin_not_used"]["thresholds"]
GM_ENGINE = [('("Oilfield Services margin change", "bp YoY", -1500.0, -620.0, 260.0, 530.0, float(LATEST["ofs_margin_bp"])',
              f'("Gross margin change", "bp YoY", {g["BEAR"]}.0, {g["BASE"]}.0, {g["BULL"]}.0, {g["XBULL"]}.0, float(LATEST["gross_margin_bp"])')]
GM_BUILD = [('("quarter", "release", "sales_b", "sales_pct", "na_pct", "intl_pct", "ofs_margin", "ofs_margin_bp",',
             '("quarter", "release", "sales_b", "sales_pct", "na_pct", "intl_pct", "ofs_margin", "ofs_margin_bp", "gross_margin_bp",')]
sig = lambda v: [(f'float(LATEST["{k}"])', v) for k in ("na_pct", "intl_pct", "sales_pct", "ofs_margin_bp", "pretax_margin_bp")]
SPIN = 72.287 / 81.5                                         # the FY1999 10-K's Q1 1998 high after the spin-off over the FY1998 10-K's before it
V = [
    ("main", facts0, engine0, [], None),
    ("GAAP diluted EPS from continuing operations in every year", facts_with(gaap), engine0, [], None),
    ("2002 at the company's $1.20 (0.60 after the split) on the basis that still held SchlumbergerSema", facts_with(lambda f: set_eps(f, "2002", 0.60)), engine0, [], None),
    ("the last four quarters' EPS as current-year EPS", facts0, engine0, [("    eps_now = eps_hist[last_fy]\n", f"    eps_now = {TTM!r}[latest['quarter']]\n")], None),
    ("prices before 2000 without the offshore drilling business (times 0.887)", facts0, engine0, [], {d: tuple(x * SPIN for x in v) if d < "1999-12-31" else v for d, v in raw.items()}),
    ("the history and the window from 2000", facts_with(from_2000), engine0, [], None),
    ("a five-year P/E window", facts0, engine0, [("d > minus_years(as_of, 10) and", "d > minus_years(as_of, 5) and")], None),
    ("the gross margin (with charges) as a signal instead of the Oilfield Services margin", facts0, sub(engine0, GM_ENGINE), GM_BUILD, None),
    ("no net buyback in BASE", facts0, sub(engine0, [("BUYBACK           = _cagr(SHARES_HIST[max(SHARES_HIST)], SHARES_HIST[min(SHARES_HIST)], max(SHARES_HIST) - min(SHARES_HIST))", "BUYBACK           = 0.0")]), [], None),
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
