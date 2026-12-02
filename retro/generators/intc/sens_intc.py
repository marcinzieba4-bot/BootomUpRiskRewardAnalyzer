#!/usr/bin/env python3
"""How far each INTC 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/intc/sens_intc.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_intc as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("INTC"), load_series("^GSPC")
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()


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


base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers)
json.dump(base, open(os.path.join(OUT, "main_intc.json"), "w"), indent=0)
V = {}
# 1. FY2001 excluded as distorted (its goodwill and acquisition-related amortization and purchased in-process R&D read as one-offs:
#    $2,536M against $1,291M of net income); not the latest year, so it takes the years before it: history and window from FY2002
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
        v[k] = {y: x for y, x in v[k].items() if int(y) >= 2002}
    v["pe_window_start"] = "2001-12-30"
V["FY2001 excluded (acquisition items as one-offs): history and window from FY2002"] = (f, engine0, B)
# 2. the internal revenue plans of the Q4 2008 and Q1 2009 releases read as guides ('in the vicinity of $7 billion'; 'approximately
#    flat to the first quarter', i.e. Q1 2009's $7,145M), each against its year-ago quarter
f = copy.deepcopy(facts0)
q108 = next(p for p in f["prints"] if p["quarter"] == "Q1 2008")["raw"]["sales_m"]
q208 = next(p for p in f["prints"] if p["quarter"] == "Q2 2008")["raw"]["sales_m"]
q109 = next(p for p in f["prints"] if p["quarter"] == "Q1 2009")["raw"]["sales_m"]
for g in f["guides"]:
    if "words" in g:
        lv, prior, lab = (7000.0, q108, "Q1 2008") if g["quarter"] == "Q1 2009" else (q109, q208, "Q2 2008")
        w = g.pop("words")
        g.update(level_stated=True, level_m=[lv, lv], prior_label=lab, prior_sales_m=prior, prior_source=g["source"],
                 yoy_pct=[round((lv / prior - 1) * 100 + 0.0, 1)] * 2, quote=w, display="none")
V["the internal revenue plans read as guides (Q1 2009 $7.0B, Q2 2009 flat on Q1)"] = (f, engine0, B)
# 3. no revenue guide used: the latest quarter's revenue growth on every date
f = copy.deepcopy(facts0)
f["guides"] = []
V["no revenue guide: the latest quarter's revenue growth throughout"] = (f, engine0, B)
# 4. the 8-K updates unused (the releases' own ranges stand: 2008-11-12, 2009-01-07, 2009-08-28)
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if not g["doc"].startswith("8-K")]
V["the 8-K outlook updates and the preliminary Q4 2008 revenue unused"] = (f, engine0, B)
# 5. Q2 2009 at GAAP (the EC fine in): operating income $(12)M, EPS $(0.07)
f = copy.deepcopy(facts0)
p = next(p for p in f["prints"] if p["quarter"] == "Q2 2009")
p["raw"]["op_income_m"] = -12.0
om, om0 = -12.0 / p["raw"]["sales_m"] * 100, p["raw"]["op_income_prior_m"] / p["raw"]["sales_prior_m"] * 100
p.update(op_margin=round(om + 0.0, 2), op_margin_bp=round((om - om0) * 100 + 0.0, 1), eps_q=-0.07)
V["Q2 2009 at GAAP (the EC fine in the operating margin and EPS)"] = (f, engine0, B)
# 6./7. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-55.0", "-2790.0", "35.0", "91.0", "-4610.0")), ("XBULL", ("20.0", "700.0", "-9.0", "-18.0", "860.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('float(LATEST["sales_pct"])', 'float(LATEST["gross_margin_bp"])', 'float(LATEST["opex_gap_pp"])',
                         'float(LATEST["inventory_gap_pp"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])'), vals):
        assert blk.count(key) == 1, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
# 8. a five-year P/E window
src = open(B.__file__, encoding="utf-8").read()
old = "window = [d for d in days if d > minus_years(as_of, 10) and"
assert src.count(old) == 1
m = types.ModuleType("build_intc_variant")
m.__file__ = B.__file__
exec(compile(src.replace(old, "window = [d for d in days if d > minus_years(as_of, 5) and"), B.__file__, "exec"), m.__dict__)
V["a five-year P/E window"] = (facts0, engine0, m)
for name, (f, e, mod) in V.items():
    r = classify_all(f, e, "v", mod)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
