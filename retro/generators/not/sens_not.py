#!/usr/bin/env python3
"""How far each NOT 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/not/sens_not.py <scratch-out> [k/n]     # k/n: every n-th variant from the k-th (run the shares side by side)
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
K, N = (int(x) for x in (sys.argv[2] if len(sys.argv) > 2 else "0/1").split("/"))
OUT = os.path.join(OUT, f"share{K}")
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_not as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series(B.SYMBOL), load_series("^GSPC")
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_not with one passage of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_not_variant")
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


base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers)
json.dump(base, open(os.path.join(OUT, "main_not.json"), "w"), indent=0)
V = {}
def with_eps(vals):
    """The facts with some years' EPS replaced in every vintage and Q4 print that reports them: {year: value}."""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        v["eps_normalized"].update({y: e for y, e in vals.items() if y in v["eps_normalized"]})
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and str(a["fy"]) in vals:
            a["eps_normalized"] = vals[str(a["fy"])]
    return f


SENS = facts0["sensitivity"]
stat = facts0["history_vintages"][-1]["eps_statutory"]
# 1. 1999 and 2000 with the Agribusiness Division (the Group's total EPS)
V["1999 and 2000 at the Group's total EPS, Agribusiness in"] = (with_eps({y: stat[y] for y in ("1999", "2000")}), engine0, B)


def total(f):
    """The Group's total diluted EPS in every vintage and Q4 print, the 2007 disposal gains included."""
    for v in f["history_vintages"]:
        v["eps_normalized"] = dict(v["eps_statutory"])
    for p in f["prints"]:
        p.pop("restates", None)
        if "fy_actual" in p:
            p["fy_actual"]["eps_normalized"] = stat[str(p["fy"])]
    return f


# 2. the Group's total EPS throughout
V["the Group's total EPS in every year (2007 $5.13, the disposal gains in)"] = (total(copy.deepcopy(facts0)), engine0, B)
# 3. the company's adjusted (basic) EPS from 2006
adj = {"2006": SENS["adjusted_basic_eps_2006"], **SENS["adjusted_basic_eps"]}
f = with_eps(adj)
for p in f["prints"]:
    if p.get("restates"):
        p["restates"]["2006"]["eps_normalized"] = adj["2006"]
V["the company's adjusted basic EPS for 2006-2008"] = (f, engine0, B)
# 4. the year the Q4 2007 release restates, kept as first published until the 20-F
f = copy.deepcopy(facts0)
for p in f["prints"]:
    p.pop("restates", None)
V["2006 kept at $2.96 until the FY2007 20-F restates it"] = (f, engine0, B)


def from_year(y0):
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
            v[k] = {y: x for y, x in v[k].items() if int(y) >= y0}
        v["pe_window_start"] = f"{y0}-01-01"
    return f


# 5. the history and the window from 2001, the first year without the Agribusiness Division in prices or accounts
V["history and window from 2001, after the Agribusiness spin-off"] = (from_year(2001), engine0, B)
# 6. 1998 added at the FY2001 20-F's average rate of the year (CHF 2.28 at 1.45 to the dollar)
f = copy.deepcopy(facts0)
for v in f["history_vintages"][:2]:
    v["eps_normalized"] = {"1998": round(2.28 / 1.45, 2), **v["eps_normalized"]}
    v["pe_window_start"] = "1998-01-01"
V["1998 added at $1.57, its francs at the year's average rate"] = (f, engine0, B)
# 7. a five-year P/E window
WIN = "    window = [d for d in days if d > minus_years(as_of, 10)"
V["a five-year P/E window"] = (facts0, engine0, variant_module(WIN, WIN.replace("10)", "5)")))
# 8. the outlook's words read as figures: mid-single-digit 5%, high-single-digit 8%
LC = 'fwd = [latest["lc_pct"]] * 2'
V["the outlook's words as 5% (mid-single-digit) and 8% (high-single-digit)"] = (
    facts0, engine0, variant_module(LC, 'fwd = [8.0 if "high-single-digit" in said["words"] else 5.0] * 2'))
# 9. BASE on the quarter's growth as reported in dollars
V["BASE on reported growth in dollars"] = (facts0, engine0, variant_module(LC, 'fwd = [latest["sales_pct"]] * 2'))
# 10. the diluted share counts of 1999-2002 as first published under IFRS (the employee foundation's shares in)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["diluted_shares_m"].update({y: n for y, n in SENS["diluted_shares_ifrs_as_first_published_m"].items() if y in v["diluted_shares_m"]})
V["diluted shares of 1999-2002 as first published (the foundation's shares in)"] = (f, engine0, B)
# 12./13. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("7.0", "7.0", "8.0", "-410.0", "-550.0")), ("XBULL", ("19.0", "22.0", "19.0", "140.0", "230.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["us_pct"])', '_f(LATEST["intl_pct"])', 'float(LATEST["sales_pct"])', 'float(LATEST["gross_margin_bp"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["pretax_margin_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
# 14. the lowest-multiple reading: a five-year window with every data signal at BEAR
V["a five-year window and every data signal at BEAR together"] = (facts0, V["every data signal at its BEAR value"][1], V["a five-year P/E window"][2])
for i, (name, (f, e, m)) in enumerate(V.items()):
    if i % N != K:
        continue
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
