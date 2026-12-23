#!/usr/bin/env python3
"""How far each DVN 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read. Variants run in parallel processes.

    python3 retro/generators/dvn/sens_dvn_2010.py <scratch-out>
"""
import contextlib, copy, io, json, multiprocessing, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_dvn as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("DVN"), load_series("^GSPC")
dates = weekly_dates("2010-01-01", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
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
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    return res


V = {}


def keep(years, note=None):
    """The excluded years in `years` kept at the EPS given, from their Q4 print on"""
    f = copy.deepcopy(facts0)
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and str(a["fy"]) in years:
            a["eps"] = years[str(a["fy"])]
            a.pop("eps_excluded", None)
    for v in f["history_vintages"]:
        for y, e in years.items():
            if y in v["eps_excluded"]:
                v["eps_excluded"].pop(y)
                v["eps_normalized"][y] = e
            elif y in v["eps_normalized"]:
                v["eps_normalized"][y] = e
    return f


MONEY = ("    assert between in ([], [2008], [2008, 2009], [2012]), (as_of", "    assert True, (as_of")
V["FY2008, FY2009 and FY2012 at the company's $9.91, $4.03, $3.26"] = (keep({"2008": 9.91, "2009": 4.03, "2012": 3.26}), engine0, MONEY)
V["FY2009 alone at the company's $4.03"] = (keep({"2009": 4.03}), engine0, MONEY)
V["FY2012 alone at the company's $3.26"] = (keep({"2012": 3.26}), engine0, MONEY)
# derived without the write-downs only: (-3,039 + 6,656) / 447, (-2,753 + 4,085) / 446, -0.47 + 3.23 (FY2012 10-K, a share)
V["FY2008, FY2009 and FY2012 derived without their write-downs only ($8.09, $2.99, $2.76)"] = (
    keep({"2008": round((-3039 + 6656) / 447, 2), "2009": round((-2753 + 4085) / 446, 2), "2012": 2.76}), engine0, MONEY)
V["FY2011 without its $744M repatriation tax ($6.89)"] = (keep({"2011": round((2134 + 744) / 418, 2)}), engine0, None)
NET = {"2003": 4.00, "2004": 4.38, "2005": 6.26, "2006": 6.34, "2007": 8.00, "2010": 10.31, "2011": 11.25}   # diluted, Item 6 and the statements of operations
V["EPS on net earnings, discontinued operations in"] = (keep(NET), engine0, None)
f = copy.deepcopy(facts0)                       # the FY2008 10-K's $6.97 and $5.87, before the international operations were discontinued
for v in f["history_vintages"]:
    if v["published"] > "2010":
        v["eps_normalized"].update({y: e for y, e in {"2005": 6.19, "2006": 5.87, "2007": 6.97}.items() if y in v["eps_normalized"]})
V["2005-2007 as before the international operations were discontinued ($6.97 for 2007)"] = (f, engine0, None)
FWD = '    fwd = [latest["sales_pct"]] * 2\n'
V["BASE on the latest quarter's production growth"] = (facts0, engine0, (FWD, '    fwd = [latest["boe_pct"]] * 2\n'))
f = copy.deepcopy(facts0)
for p in f["prints"]:
    r = p["raw"]
    if "deriv_m" in r:
        r["rev_m"], r["rev_prior_m"] = r["rev_m"] - r["deriv_m"], r["rev_prior_m"] - r["deriv_prior_m"]
        m, m0 = r["pretax_m"] / r["rev_m"] * 100, r["pretax_prior_m"] / r["rev_prior_m"] * 100
        p.update(sales_b=round(r["rev_m"] / 1000, 3), sales_pct=round((r["rev_m"] / r["rev_prior_m"] - 1) * 100, 1) + 0.0,
                 pretax_margin=round(m + 0.0, 2), pretax_margin_prior=round(m0 + 0.0, 2), margin_bp=round((m - m0) * 100 + 0.0, 1))
V["revenue without the derivative line: " + ", ".join(f"{p['quarter']} {p['sales_pct']:+.1f}%" for p in f["prints"] if p["published"] > "2010")] = (f, engine0, None)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["pe_window_start"] = "2004-01-01"
    for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
        v[k].pop("2003", None)
V["the history and the P/E window from FY2004 (the Ocean Energy year out)"] = (f, engine0, None)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if v["fy_label"] != "FY12":
        v["pe_window_start"] = "2002-01-01"
        v["eps_normalized"]["2002"] = 0.16
        v["revenue_usd_b"]["2002"], v["diluted_shares_m"]["2002"] = 4.316, 313.0
V["FY2002 kept at GAAP $0.16, the window from 2002"] = (f, engine0, None)
V["a five-year P/E window"] = (facts0, engine0, ("if d > minus_years(as_of, 10) and", "if d > minus_years(as_of, 5) and"))
for lab, vals in (("BEAR", ("-34.0", "27.0", "-81.0", "-4.0", "-12430.0")), ("XBULL", ("49.0", "-14.0", "127.0", "42.0", "6360.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(['float(LATEST["boe_pct"])', 'float(LATEST["loe_pct"])', 'float(LATEST["sales_pct"])', 'float(LATEST["eps_pct"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["margin_bp"])'], vals):
        assert blk.count(key) == 1, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], None)


def one(i):
    if i < 0:
        return classify_all(facts0, engine0, "main")
    f, e, sub = V[list(V)[i]]
    try:
        return classify_all(f, e, f"v{i}", variant_module(*sub) if sub else B)
    except (AssertionError, KeyError, ValueError) as x:
        return repr(x)


if __name__ == "__main__":
    with multiprocessing.get_context("fork").Pool(4) as pool:
        base, *rest = pool.map(one, range(-1, len(V)), chunksize=1)
    cnt, tiers = {}, {}
    for d in dates:
        cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
        tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
    print("main:", cnt, tiers)
    for name, b in zip(V, rest):
        if isinstance(b, str):
            print(name, "FAILED", b)
            continue
        mv = {}
        ch = [d for d in dates if base[d][0] != b[d][0]]
        for d in ch:
            k = f"{base[d][0]}->{b[d][0]}"
            mv[k] = mv.get(k, 0) + 1
        print(f"{name}: {len(ch)} classes, {sum(base[d][1] != b[d][1] for d in dates)} tiers {mv} {(ch[0], ch[-1]) if ch else ''}")
