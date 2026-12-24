#!/usr/bin/env python3
"""How far each ETN 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read. PART/PARTS runs a share of the variants, for parallel calls.

    python3 retro/generators/etn/sens_etn_2010.py SCRATCH [PART PARTS]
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
dates = B.weekly_dates("2010-01-04", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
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


# per share after tax, as published: what the company's operating earnings leave out (the 10-Ks and Q4 releases of 2001-2012; before the 2004 split halved).
# A vintage on the basis of the 2011 split has the years to 2010 halved
OPS = {"2000": 0.14, "2001": 0.455, "2002": 0.24, "2003": 0.27, "2004": 0.17, "2005": 0.15, "2006": 0.17, "2007": 0.28, "2008": 0.31, "2009": 0.32, "2010": 0.16, "2011": 0.03, "2012": 0.48}


def operating(f, years=OPS, guides=True):
    """EPS before the items the company leaves out, for the years given; with its guides on the same basis."""
    for rec in f["history_vintages"]:
        k = 2 if rec["published"] >= "2011-02-25" else 1
        for y in rec["eps_normalized"]:
            if y in years and y in OPS:
                rec["eps_normalized"][y] = round(rec["eps_normalized"][y] + OPS[y] / (k if int(y) <= 2010 else 1), 4)
    for p in f["prints"]:
        x = p.get("fy_actual")
        if x and str(x["fy"]) in years:
            x["eps_normalized"] = round(x["eps_normalized"] + OPS[str(x["fy"])], 4)
    for g in f["guides"]:
        if guides and "op_eps_guide" in g:
            g["eps_guide"] = g["op_eps_guide"]


def g13(fn):
    """A change to the guides for 2013 only."""
    return facts_with(lambda f: [fn(g) for g in f["guides"] if g["fy"] == 2013])


def later_guides(f):
    """The $.05 (after the split) by which the company says in April 2011 and April 2012 that it had raised its guides at the end of February."""
    for sid, day, k in (("ET33", "2011-03-01", 2), ("ET38", "2012-03-01", 1)):
        g = next(g for g in f["guides"] if g["source"] == sid)
        i = f["guides"].index(g) + 2
        f["guides"].insert(i, {"fy": g["fy"], "published": day, "source": sid, "doc": g["doc"], "quote": "", "eps_guide": [round(x / k + 0.05, 4) for x in g["eps_guide"]], "eps_note": "v"})


def original_history(f):
    """The FY2010 10-K's years 2001-2009 as the FY2009 10-K prints them, halved."""
    a, b = (next(v for v in f["history_vintages"] if v["fy_label"] == x) for x in ("FY09", "FY10"))
    for y in b["eps_normalized"]:
        if y in a["eps_normalized"]:
            b["eps_normalized"][y] = a["eps_normalized"][y] / 2


HEAD = "    if gq:\n        fwd, fwd_period"
NOW = lambda expr, cond="True": [(HEAD, f"    if {cond}:\n        fwd = {expr}\n        fwd_period, fwd_short, fwd_label, fwd_note = 'v', 'v', 'v', 'v'\n    elif gq:\n        fwd, fwd_period")]
AXC = [("for x in dists if d < x[\"effective\"])\n    px", "for x in [])\n    px")]
q = {p["quarter"]: p["eps_q"] / (2 if p["published"] < "2011-03-01" else 1) for p in facts0["prints"]}
QS = [p["quarter"] for p in facts0["prints"]]
TTM = {QS[i]: round(sum(q[x] for x in QS[i - 3:i + 1]), 4) for i in range(3, len(QS))}
TT = f"    eps_now = {TTM!r}[latest['quarter']] * (1 if as_of >= '2011-03-01' else 2)\n"
sig = lambda v: [(f'float(LATEST["{k}"])', v) for k in ("organic_pct", "eps_pct", "sales_pct", "pt_margin_bp")] + \
    [('round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])', v)]
V = [
    ("main", facts0, engine0, [], None),
    ("the company's operating EPS throughout, history and guides", facts_with(operating), engine0, [], None),
    ("2012 before Cooper's transaction costs and the integration charges", facts_with(lambda f: operating(f, ("2012",), False)), engine0, [], None),
    ("2001 before its unusual items", facts_with(lambda f: operating(f, ("2001",), False)), engine0, [], None),
    ("prices before 2001 without the Axcelis shares", facts0, engine0, AXC, None),
    ("2013's guide as operating EPS, no charges deducted", g13(lambda g: g.update(eps_guide=g["op_eps_guide"]) if "eps_guide" in g else 0), engine0, [], None),
    ("2013's first guide over the release's own 384.4M shares ($.28)", g13(lambda g: g.update(eps_guide=[3.77, 4.17]) if g["source"] == "ET46" else 0), engine0, [], None),
    ("the February 2011 and 2012 raises, stated in April", facts_with(later_guides), engine0, [], None),
    ("the FY2010 10-K's years as first printed, halved", facts_with(original_history), engine0, [], None),
    ("BASE on the end-market outlook alone", facts_with(lambda f: drop(f, "outgrow_m", "outgrow_base_m")), engine0, [], None),
    ("BASE in 2013 without the derived outgrowth", g13(lambda g: [g.pop(k, None) for k in ("outgrow_m", "outgrow_base_m", "outgrow_note")]), engine0, [], None),
    ("BASE in February 2013 on Q4 2012's organic growth", facts_with(lambda f: drop(f, "core_m", "core_base_m", "core_note")), engine0, [], None),
    ("BASE on the net sales outlook, deals and currency in", facts0, engine0, NOW("gr['reported']", "gr"), None),
    ("BASE on the latest quarter's organic growth", facts0, engine0, NOW("[latest['organic_pct']] * 2"), None),
    ("no EPS guide: the last full year's EPS", facts_with(lambda f: drop(f, "eps_guide", "eps_note")), engine0, [], None),
    ("the last four quarters' EPS as current-year EPS", facts0, engine0, [(HEAD, TT + HEAD)], None),
    ("a five-year P/E window", facts0, engine0, [("d > minus_years(as_of, 10) and", "d > minus_years(as_of, 5) and")], None),
    ("no net buyback in BASE", facts0, sub(engine0, [("BUYBACK           = _cagr(SHARES_HIST[max(SHARES_HIST)], SHARES_HIST[min(SHARES_HIST)], max(SHARES_HIST) - min(SHARES_HIST))", "BUYBACK           = 0.0")]), [], None),
    ("Q1 2010's EPS growth on a year-ago loss at BASE", facts_with(lambda f: [p["raw"].update(eps_prior=p["raw"]["eps"]) or p.update(eps_pct=0.0, eps_q_prior=p["eps_q"]) for p in f["prints"] if p["quarter"] == "Q1 FY10"]), engine0, [], None),
    ("the 2009 recession year outside the BEAR and XBULL growth rules", facts0, sub(engine0, [("for y in _FY[1:] if y - 1 in EPS_NORM]", "for y in _FY[1:] if y - 1 in EPS_NORM and y != 2009]"),
        ("for y in _FY[2:] if y - 2 in EPS_NORM)", "for y in _FY[2:] if y - 2 in EPS_NORM and y - 2 != 2009)")]), [], None),
    ("every data signal at BEAR", facts0, sub(engine0, sig("-99999.0")), [], None),
    ("every data signal at XBULL", facts0, sub(engine0, sig("99999.0")), [], None),
]
if __name__ == "__main__":
    part, parts = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, 1)
    todo = [V[0]] + V[1:][part::parts]
    R = dict(map(run, todo)) if parts > 1 else dict(Pool(4).map(run, todo, chunksize=1))
    base = R["main"]
    if not part:
        print("last four quarters' EPS:", TTM)
        print("main:", dict(Counter(x[0] for x in base.values())), dict(Counter(x[1] for x in base.values())))
    for name, *_ in todo[1:]:
        r = R[name]
        ch = [d for d in dates if r[d][0] != base[d][0]]
        print(f"{name}: {len(ch)} classes {dict(Counter(f'{base[d][0]}->{r[d][0]}' for d in ch))} {ch[0] + '..' + ch[-1] if ch else ''}; "
              f"{sum(r[d][1] != base[d][1] for d in dates)} tiers")
