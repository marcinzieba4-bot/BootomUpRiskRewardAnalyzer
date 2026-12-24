#!/usr/bin/env python3
"""How far each DE 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/de/sens_de.py SCRATCH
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
import build_de as B  # noqa: E402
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
        mod = types.ModuleType("build_de_variant")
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


def start(f, y0):
    """The history from fiscal y0 (the exclusion of the years before it); the window is cut in the builder."""
    for h in f["history_vintages"]:
        for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "eps_detail", "shares_detail"):
            h[k] = {y: v for y, v in h[k].items() if int(y) >= y0}


def guides(f, fn):
    for g in f["guides"]:
        fn(g)
        if g["ni_m"] is not None:
            g["eps"] = round(g["ni_m"] / g["shares_m"], 3)
        g["q_sales_lc"] = g["q_sales_pct"] - (g["q_currency_pp"] or 0)


def turf(f):
    """The farm division with commercial and consumer equipment in every quarter (equipment net sales less construction and forestry)."""
    for p in f["prints"]:
        r = p["raw"]
        r["ag_m"], r["ag_prior_m"] = r["ns_m"] - r["cf_m"], r["ns_prior_m"] - r["cf_prior_m"]
        p["ag_pct"] = B.pct(r["ag_prior_m"], r["ag_m"])


def q3fy08(g):
    if g["doc"] == "Q3 FY08 release":
        g["ni_m"] = 1708 + 425                               # nine months as printed plus the outlook for the fourth quarter


def goodwill(f):
    """From the 8-K of 2009-09-30 the FY2009 outlook less the $300M charge the company says it leaves out."""
    g = copy.deepcopy(next(g for g in f["guides"] if g["doc"] == "Q3 FY09 release"))
    g.update(published="2009-09-30", ni_m=800, eps=round(800 / g["shares_m"], 3))
    f["guides"].insert(len(f["guides"]) - 1, g)               # in date order: before the Q4 FY09 release


for _k in ("prints", "guides", "history_vintages", "dividends", "notes"):      # the facts of this range only
    facts0[_k] = [x for x in facts0[_k] if x["published"] <= "2009-12-31"]
SH = {2007: 455.0, 2008: 436.3, 2009: 424.4}                 # the last full year's diluted shares
q = {p["quarter"]: p["eps_q"] for p in facts0["prints"]}
q.update({"Q4 FY06": 0.60, "Q1 FY07": 0.52, "Q2 FY07": 1.36})      # the year-ago columns of the Q4 FY07, Q1 and Q2 FY08 releases
QS = ["Q4 FY06", "Q1 FY07", "Q2 FY07", "Q3 FY07", "Q4 FY07", "Q1 FY08", "Q2 FY08", "Q3 FY08", "Q4 FY08", "Q1 FY09", "Q2 FY09", "Q3 FY09", "Q4 FY09"]
TTM = {QS[i]: round(sum(q[x] for x in QS[i - 3:i + 1]), 3) for i in range(3, len(QS))}
sig = lambda v: [(f'float(LATEST["{k}"])', v) for k in ("ag_pct", "cf_pct", "sales_pct", "eop_margin_bp", "pt_margin_bp")]
WIN = "d > minus_years(as_of, 10)]"
LAST = "    eps_hist = {int(k): v for k, v in h[\"eps_normalized\"].items()}\n"
ASSERT_LATEST = 'assert g_["published"] == latest["published"] and g_["next_q"]'
V = [
    ("main", facts0, engine0, [], None),
    ("(a) the net income outlook display only, the last full year's EPS standing", facts0, engine0, [("NI_GUIDE_AS_EPS = True ", "NI_GUIDE_AS_EPS = False ")], None),
    ("the net income outlook over the last full year's diluted shares", facts_with(lambda f: guides(f, lambda g: g.update(shares_m=SH[g["fy"] - 1]) if g["fy"] > 2007 else None)), engine0, [], None),
    ("FY2008 at nine months plus the fourth-quarter outlook ($2,133M) from the Q3 FY08 release", facts_with(lambda f: guides(f, q3fy08)), engine0, [], None),
    ("the FY2009 outlook less the $300M goodwill charge from 2009-09-30", facts_with(goodwill), engine0, [(ASSERT_LATEST, 'assert g_["next_q"]')], None),
    ("the last four quarters' EPS as current-year EPS", facts0, engine0, [('        eps_now = n_["eps"]\n', f"        eps_now = {TTM!r}[latest['quarter']]\n")], None),
    ("2001 excluded: the history and the window from fiscal 2002", facts_with(lambda f: start(f, 2002)), engine0, [(WIN, "d > max(minus_years(as_of, 10), '2001-10-31')]")], None),
    ("2002 at GAAP ($0.61)", facts_with(lambda f: set_eps(f, "2002", 0.61)), engine0, [], None),
    ("2001 and 2002 less the health care business ($0.28 and $0.705, derived)", facts_with(lambda f: (set_eps(f, "2001", 0.28), set_eps(f, "2002", 0.705))), engine0, [], None),
    ("2006 and 2009 at GAAP ($3.08, $2.06), as first built", facts_with(lambda f: (set_eps(f, "2006", 3.08), set_eps(f, "2009", 2.06))), engine0, [], None),
    ("BASE on the outlook as reported, currency in", facts_with(lambda f: guides(f, lambda g: g.update(q_currency_pp=None))), engine0, [], None),
    ("BASE on the full-year sales outlook without currency", facts0, engine0, [('    fwd = [x - (g_["q_currency_pp"] or 0) for x in g_.get("q_sales_range", [g_["q_sales_pct"]] * 2)]\n', '    fwd = [g_["fy_sales_pct"] - (g_["fy_currency_pp"] or 0)] * 2\n')], None),
    ("BASE on the latest quarter's equipment sales growth, no outlook", facts0, engine0, [('    fwd = [x - (g_["q_currency_pp"] or 0) for x in g_.get("q_sales_range", [g_["q_sales_pct"]] * 2)]\n', '    fwd = [latest["sales_pct"]] * 2\n')], None),
    ("a five-year P/E window", facts0, engine0, [(WIN, "d > minus_years(as_of, 5)]")], None),
    ("a three-year P/E window", facts0, engine0, [(WIN, "d > minus_years(as_of, 3)]")], None),
    ("no net buyback in BASE", facts0, sub(engine0, [("BUYBACK           = _cagr(SHARES_HIST[max(SHARES_HIST)], SHARES_HIST[min(SHARES_HIST)], max(SHARES_HIST) - min(SHARES_HIST))", "BUYBACK           = 0.0")]), [], None),
    ("the farm signal with lawn and turf equipment in every quarter", facts_with(turf), engine0, [], None),
    ("net sales and revenues, credit included, in place of equipment net sales", facts0, sub(engine0, [('float(LATEST["sales_pct"])', 'float(LATEST["rev_pct"])')]), [], None),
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
