#!/usr/bin/env python3
"""How far each DTE 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/dte/sens_dte_1821.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_dte as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("DTE"), load_series("^GSPC")
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_dte with one passage of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_dte_variant")
    m.__file__ = B.__file__
    exec(compile(src.replace(old, new), B.__file__, "exec"), m.__dict__)
    return m


def classify_all(facts, engine, tag, mod=B):
    out = os.path.join(OUT, tag)
    shutil.rmtree(out, ignore_errors=True)
    res = {}
    for d in dates:
        with contextlib.redirect_stdout(io.StringIO()):
            mod.build(d, facts, raw, spx, engine, out)
        mp = os.path.join(out, d, "model.py")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(mp, run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    return res


def diff(a, b):
    mv = {}
    for d in dates:
        if a[d][0] != b[d][0]:
            k = f"{a[d][0]}->{b[d][0]}"
            mv[k] = mv.get(k, 0) + 1
    ch = [d for d in dates if a[d][0] != b[d][0]]
    return len(ch), sum(a[d][1] != b[d][1] for d in dates), mv, (ch[0], ch[-1]) if ch else None


NOCHECK = ("    for p in public:                               # a print public on AS_OF must match its raw figures\n"
           "        check_print(p)\n")
base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers, flush=True)
json.dump(base, open(os.path.join(OUT, "main.json"), "w"), indent=0)
V = {}
OP = {"2013": 4.09, "2014": 4.60, "2015": 4.82, "2016": 5.28, "2017": 5.59, "2018": 6.30, "2019": 6.30,
      "2020": 7.19}                                                    # the Q4 releases' operating EPS (asserted in the generators)
NEWBS = lambda b: b["published"] >= "2018-01-01"                       # noqa: E731
# 1. the mark-to-market adjustment read as a one-off: 2013-2020 at the company's operating EPS and every 2018-2021 range a field all year
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for y, e in OP.items():
        if y in v["eps_normalized"]:
            v["eps_normalized"][y] = e
f["basis_statements"] = [b for b in f["basis_statements"] if not NEWBS(b)]
V["the mark-to-market adjustment read as a one-off (operating EPS 2013-2020, every range a field)"] = (f, engine0, B)
# 2. every 2018-2021 operating range a field all year (the history GAAP from 2013)
f = copy.deepcopy(facts0)
f["basis_statements"] = [b for b in f["basis_statements"] if not NEWBS(b)]
V["every 2018-2021 operating range a field all year (no basis statement)"] = (f, engine0, B)
# 3. GAAP EPS for every history year (the operating 2008-2012 unused too)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for y in v["eps_normalized"]:
        v["eps_normalized"][y] = v["eps_gaap"][y]
V["GAAP EPS for every history year (the operating 2008-2012 unused too)"] = (f, engine0, B)
# 4. the DT Midstream spin-off read as a split (Yahoo's adjusted prices: the days before it divided by 1.175)
V["the DT Midstream spin-off read as a split"] = (facts0, engine0, variant_module(
    '        px = {d: (tuple(v * yahoo[x["effective"]] for v in hlc) if d < x["effective"] else hlc) for d, hlc in px.items()}\n',
    "        pass\n"))
# 5. the dividend from the vintage and the Q3 releases only (no Q1 10-Q rate)
f = copy.deepcopy(facts0)
f["dividends"] = [d for d in f["dividends"] if not (d["published"] >= "2018-01-01" and "10-Q" in d["note"])]
V["the dividend without the Q1 10-Qs' rates"] = (f, engine0, B)
# 6./7. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-98.0", "-2.0", "-8.0", "-72.0", "-860.0")), ("XBULL", ("85.0", "4.0", "28.0", "76.0", "330.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('float(LATEST["elec_pct"])', 'float(LATEST["gwh_pct"])', 'float(LATEST["sales_pct"])', 'float(LATEST["eps_pct"])'), vals):
        assert key in blk
        blk = blk.replace(key, val)
    k = 'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["margin_bp"])'
    assert k in blk
    blk = blk.replace(k, vals[4])
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
# 8. a five-year P/E window
V["a five-year P/E window"] = (facts0, engine0, variant_module(
    "    window = [d for d in days if d > minus_years(as_of, 10) and (not pe_start or d >= pe_start)]",
    "    window = [d for d in days if d > minus_years(as_of, 5) and (not pe_start or d >= pe_start)]"))
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
