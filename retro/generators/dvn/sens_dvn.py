#!/usr/bin/env python3
"""How far each DVN 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read. Variants run in parallel processes.

    python3 retro/generators/dvn/sens_dvn.py <scratch-out>
"""
import contextlib, copy, io, json, multiprocessing, os, re, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_dvn as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("DVN"), load_series("^GSPC")
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_dvn with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_dvn_variant")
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
json.dump(base, open(os.path.join(OUT, "main_dvn.json"), "w"), indent=0)
V = {}
VINT, Q408 = "2009-02-27", "Q4 2008"


def fy08(eps):
    """FY2008 kept at `eps` from the Q4 2008 print"""
    f = copy.deepcopy(facts0)
    a = next(p for p in f["prints"] if p["quarter"] == Q408)["fy_actual"]
    a["eps"] = eps
    a.pop("eps_excluded")
    for v in f["history_vintages"]:
        if v["published"] >= VINT:
            v["eps_normalized"]["2008"] = eps
            v["eps_excluded"] = {}
    return f


# 1./2. FY2008 kept: the company's $9.91 (net earnings without the items it says analysts exclude, discontinued operations in), and the
#       loss with the listed after-tax write-down added back: (-3,079 + 7,115 - 5) / 447
V["FY2008 at the company's $9.91 (from the Q4 2008 release)"] = (fy08(9.91), engine0, None)
V["FY2008 derived without its full cost write-down ($9.02)"] = (fy08(round((-3079 + 7115 - 5) / 447, 2)), engine0, None)
# 3. EPS on net earnings, discontinued operations in ($8.00 and so on), as the headlines give it
f = copy.deepcopy(facts0)
NET = {"2003": 4.00, "2004": 4.38, "2005": 6.26, "2006": 6.34, "2007": 8.00}       # diluted, before the 2003 cumulative effect (10-Ks, Item 6)
for v in f["history_vintages"]:
    v["eps_normalized"].update({y: e for y, e in NET.items() if y in v["eps_normalized"]})
next(p for p in f["prints"] if p["quarter"] == "Q4 2007")["fy_actual"]["eps"] = 8.00
V["EPS on net earnings, discontinued operations in"] = (f, engine0, None)
# 4. BASE on the latest quarter's production growth instead of revenue growth (the XOM test)
FWD = '    fwd = [latest["sales_pct"]] * 2\n'
V["BASE on the latest quarter's production growth"] = (facts0, engine0, (FWD, '    fwd = [latest["boe_pct"]] * 2\n'))
# 5. revenue without the derivative line, in BASE and in the revenue signal (the releases from Q1 2008 print it for both quarters)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    r = p["raw"]
    if "deriv_m" in r:
        r["rev_m"], r["rev_prior_m"] = r["rev_m"] - r["deriv_m"], r["rev_prior_m"] - r["deriv_prior_m"]
        m, m0 = r["pretax_m"] / r["rev_m"] * 100, r["pretax_prior_m"] / r["rev_prior_m"] * 100
        p.update(sales_b=round(r["rev_m"] / 1000, 3), sales_pct=round((r["rev_m"] / r["rev_prior_m"] - 1) * 100, 1) + 0.0,
                 pretax_margin=round(m + 0.0, 2), pretax_margin_prior=round(m0 + 0.0, 2), margin_bp=round((m - m0) * 100 + 0.0, 1))
V["revenue without the derivative line: " + ", ".join(f"{p['quarter']} {p['sales_pct']:+.1f}%" for p in f["prints"][3:])] = (f, engine0, None)
# 6. the first history year a year later: the P/E window and the history from FY2004
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["pe_window_start"] = "2004-01-01"
    for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
        v[k].pop("2003")
V["the history and the P/E window from FY2004 (the Ocean Energy year out)"] = (f, engine0, None)
# 7. FY2002 kept at its GAAP $0.16 (a year the AAPL FY2002 test excludes)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["pe_window_start"] = "2002-01-01"
    v["eps_normalized"]["2002"] = 0.16
    v["revenue_usd_b"]["2002"], v["diluted_shares_m"]["2002"] = 4.316, 313.0
V["FY2002 kept at GAAP $0.16, the window from 2002"] = (f, engine0, None)
# 8. five years of P/E
V["a five-year P/E window"] = (facts0, engine0, ("if d > minus_years(as_of, 10) and", "if d > minus_years(as_of, 5) and"))
# 9./10. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-34.0", "27.0", "-81.0", "-4.0", "-12430.0")), ("XBULL", ("49.0", "-14.0", "127.0", "42.0", "6360.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    keys = ['float(LATEST["boe_pct"])', 'float(LATEST["loe_pct"])', 'float(LATEST["sales_pct"])', 'float(LATEST["eps_pct"])',
            'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["margin_bp"])']
    for key, val in zip(keys, vals):
        assert blk.count(key) == 1, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], None)


def one(i):
    name = list(V)[i]
    f, e, sub = V[name]
    c, t, mv, span = diff(base, classify_all(f, e, f"v{i}", variant_module(*sub) if sub else B))
    return f"{name}: {c} classes, {t} tiers {mv} {span or ''}"


if __name__ == "__main__":
    with multiprocessing.get_context("fork").Pool(4) as pool:
        for line in pool.imap(one, range(len(V))):
            print(line)
