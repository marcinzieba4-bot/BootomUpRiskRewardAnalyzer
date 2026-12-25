#!/usr/bin/env python3
"""How far each MET 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (into a scratch folder)
and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/met/sens_met.py <scratch-out>
"""
import contextlib
import copy
import io
import json
import multiprocessing
import os
import re
import runpy
import shutil
import sys
import types
from collections import Counter

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import build_met as B  # noqa: E402
import retro_tool as T  # noqa: E402

OUT = sys.argv[1]
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
# the two ranges the series was built in: it has 2008-12-31 and no 2009-01-02
dates = [d for r in (("2008-01-01", "2008-12-31"), ("2009-01-05", "2009-12-31")) for d in B.weekly_dates(*r, sorted(raw), facts0["prints"])]
assert len(dates) == 105
tax = T.load_taxonomy()


def variant(*pairs):
    """A copy of build_met with lines of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in pairs:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_met_variant")
    m.__file__ = B.__file__
    exec(compile(src, B.__file__, "exec"), m.__dict__)
    return m


def facts_with(fn):
    f = copy.deepcopy(facts0)
    fn(f)
    return f


def set_eps(f, m, first=None):
    for v in f["history_vintages"]:
        v["eps_normalized"].update({y: e for y, e in m.items() if y in v["eps_normalized"]})
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and str(a["fy"]) in m:
            a["eps_normalized"] = (first or {}).get(str(a["fy"]), m[str(a["fy"])])


def operating(f):
    """The company's operating earnings per share: 2002-2006 from its June 2007 presentation, 2007 and 2008 from the Q4 releases (2007 as
    recast from the split-off on), with the investor days' operating ranges as guides."""
    set_eps(f, {"2002": 2.59, "2003": 2.83, "2004": 3.36, "2005": 4.30, "2006": 5.21, "2007": 6.25, "2008": 3.67})
    for v in f["history_vintages"][3:]:
        v["eps_normalized"]["2007"] = 6.00
    rng = {("2007-12-03", 2007): (6.04, 6.09), ("2007-12-03", 2008): (5.90, 6.20), ("2008-12-08", 2008): (3.50, 3.75), ("2008-12-08", 2009): (3.60, 4.00),
           ("2009-12-07", 2009): (2.81, 2.86)}
    for g in f["guides"]:
        g["eps_lo"], g["eps_hi"] = rng.get((g["published"], g["fy"]), (None, None))
        g.pop("loss", None)


def from_year(f, y0, add=None):
    for v in f["history_vintages"]:
        v["pe_window_start"] = f"{y0}-01-01"
        for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "eps_sources", "shares_sources"):
            v[k] = {y: x for y, x in v[k].items() if int(y) >= y0}
        for k, x in (add or {}).items():
            v[k] = {str(y0): x, **v[k]}


def ex_aoci(f):
    for p in f["prints"]:
        row = next(r for r in p["rows"] if re.match("Book value per (diluted )?common share, excluding|Adjusted book value per common share", r))
        a, b = [float(x) for x in re.findall(r"\d+\.\d\d", row)][:2]
        p["raw"]["bvps"], p["raw"]["bvps_prior"] = a, b
        p["bvps_pct"] = B.derived(p["raw"])["bvps_pct"]


def no_range(f):
    f["guides"] = [g for g in f["guides"] if g["eps_lo"] is None]


def drop_recast(f):
    del f["history_vintages"][2]


def flat(f):
    for v in f["history_vintages"]:
        v["diluted_shares_m"] = {y: 750.0 for y in v["diluted_shares_m"]}
    for p in f["prints"]:
        if "fy_actual" in p:
            p["fy_actual"]["diluted_shares_m"] = 750.0


FWD = '    fwd = [latest["sales_pct"]] * 2\n'
WIN = '    window = [d for d in days if d > minus_years(as_of, 10) and'
KEYS = ("pfo_pct", "ben_bp", "nii_pct", "bvps_pct", "pretax_margin_bp")


def signals(vals):
    e = engine0
    for k, v in zip(KEYS, vals):
        if v is not None:
            assert e.count(f'_val("{k}")') == 1, k
            e = e.replace(f'_val("{k}")', v)
    return e


V = {
    "main": (facts0, engine0, B),
    "EPS and guides at the company's operating earnings": (facts_with(operating), engine0, B),
    "EPS at net income per share, discontinued operations in": (facts_with(lambda f: set_eps(f, {"2002": 2.20, "2003": 2.94, "2004": 3.65, "2005": 6.16, "2006": 7.99, "2007": 5.48, "2008": 4.14})), engine0, B),
    "FY2001 kept at $0.40, history and window from 2001": (facts_with(lambda f: from_year(f, 2001, {"eps_normalized": 0.40, "revenue_usd_b": 30.583, "diluted_shares_m": 767.017})), engine0, B),
    "history and window from 2003": (facts_with(lambda f: from_year(f, 2003)), engine0, B),
    "the FY2008 net income range unused (FY07 stands)": (facts_with(no_range), engine0, B),
    "the recast 8-K of 2008-11-13 unused": (facts_with(drop_recast), engine0, B),
    "BASE on premiums, fees and other revenues": (facts0, engine0, variant((FWD, '    fwd = [latest["pfo_pct"]] * 2\n'))),
    "the 2009 plan's 4-5% growth as the forward rate": (facts0, engine0, variant((FWD, '    fwd = [4.0, 5.0] if as_of >= "2008-12-08" else [latest["sales_pct"]] * 2\n'))),
    "a five-year P/E window": (facts0, engine0, variant((WIN, WIN.replace("10)", "5)")))),
    "a flat share history": (facts_with(flat), engine0, B),
    "book value without accumulated other comprehensive income": (facts_with(ex_aoci), engine0, B),
    "the benefit signal at BASE": (facts0, signals((None, "240.0", None, None, None)), B),
    "every data signal at its BEAR value": (facts0, signals(("-6.0", "630.0", "-15.0", "-4.0", "-680.0")), B),
    "every data signal at its XBULL value": (facts0, signals(("32.0", "-530.0", "21.0", "18.0", "300.0")), B),
}


def job(i):
    f, e, mod = list(V.values())[i]
    out, res = os.path.join(OUT, f"v{i}"), {}
    shutil.rmtree(out, ignore_errors=True)
    for d in dates:
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            mod.build(d, f, raw, spx, e, out)
            buf.seek(0), buf.truncate()
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    shutil.rmtree(out)
    return res


if __name__ == "__main__":
    with multiprocessing.get_context("fork").Pool(4) as pool:
        base, *rest = pool.map(job, range(len(V)), chunksize=1)
    print("main:", dict(Counter(x[0] for x in base.values())), dict(Counter(x[1] for x in base.values())))
    for name, r in zip(list(V)[1:], rest):
        ch = [d for d in dates if r[d][0] != base[d][0]]
        print(f"{name}: {len(ch)} classes, {sum(r[d][1] != base[d][1] for d in dates)} tiers {dict(Counter(f'{base[d][0]}->{r[d][0]}' for d in ch))} {(ch[0], ch[-1]) if ch else ''}")
