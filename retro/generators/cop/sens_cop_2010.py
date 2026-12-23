#!/usr/bin/env python3
"""How far each COP 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read. Variants run in parallel processes.

    python3 retro/generators/cop/sens_cop_2010.py <scratch-out>
"""
import contextlib, copy, io, json, multiprocessing, os, re, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_cop as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("COP"), load_series("^GSPC")
dates = weekly_dates("2010-01-01", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_cop with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    for a, b in [(old, new)] if isinstance(old, str) else old:
        assert src.count(a) == 1, a
        src = src.replace(a, b)
    m = types.ModuleType("build_cop_variant")
    m.__file__ = B.__file__
    exec(compile(src, B.__file__, "exec"), m.__dict__)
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
json.dump(base, open(os.path.join(OUT, "main_cop_2010.json"), "w"), indent=0)
V = {}
EFF = "2012-05-01"


def edit(fn):
    f = copy.deepcopy(facts0)
    fn(f)
    return f


def after(f):
    """the vintages and Q4 prints on continuing operations without Phillips 66"""
    return [v for v in f["history_vintages"] if v["published"] >= EFF], [p for p in f["prints"] if p["published"] >= EFF and p.get("fy_actual")]


# the spin-off's footing: window days of a year whose EPS excludes Phillips 66 priced without it too (Yahoo's adjusted close)
PE = "    pe = {d: px[d][2] / eps[fy(d)] for d in window}\n"
ONE = ("    _eff = dists[-1]['effective'] if dists else None\n"
       "    _new = {int(y) for y, s in h['eps_sources'].items() if _eff and facts['sources'][s]['published'] >= _eff and int(y) in eps}\n"
       "    _new |= {y for y in eps if _eff and y >= last_fy and h.get('year_source', h['published']) >= _eff}\n"
       "    pe = {d: px[d][2] / (dists[-1]['yahoo_factor'] if _eff and d < _eff and fy(d) in _new else 1) / eps[fy(d)] for d in window}\n")
V["window days of the restated years priced without Phillips 66 as well (one footing)"] = (facts0, engine0, (PE, ONE))
V["the spin-off read as a split (Yahoo's adjusted prices for every day before it)"] = (
    facts0, engine0, ("        px = {d: (tuple(v * x[\"yahoo_factor\"] for v in hlc) if d < x[\"effective\"] else hlc) for d, hlc in px.items()}\n", "        pass\n"))


def gaap(f):
    g = {"2001": 5.43, "2002": 1.44, "2010": 7.62}
    for v in f["history_vintages"]:
        k = v["fy_label"], v["published"] >= EFF
        own = {**g, "2007": 7.22 if v["fy_label"] in ("FY08", "FY09") else 6.96, "2009": 3.24 if v["fy_label"] == "FY09" else 2.94, "2011": 8.97}
        if k[1]:
            own = {"2011": 5.33} if k[0] == "FY11" else {"2011": 5.14, "2012": 5.91}
        for y in own:
            if y in v["eps_normalized"]:
                v["eps_normalized"][y] = own[y]
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and a["fy"] >= 2009:
            a["eps"] = {2009: 3.24, 2010: 7.62, 2011: 8.97, 2012: 5.91}[a["fy"]]
            a.update({"restates": {"2009": 2.94}} if a["fy"] == 2010 else {"restates": {"2011": 5.14}} if a["fy"] == 2012 else {})


V["GAAP EPS from continuing operations throughout, 2008 at the company's $10.66"] = (edit(gaap), engine0, None)


def loss08(f):
    for v in f["history_vintages"]:
        if v["fy_label"] in ("FY09", "FY10", "FY11") and v["published"] < EFF:
            for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
                v[k] = {y: x for y, x in v[k].items() if y >= "2009"}
            v["pe_window_start"] = "2009-01-01"


V["2008 excluded as a loss from the FY2009 10-K on, with the years before it"] = (edit(loss08), engine0, None)


def keep08(f):
    w = next(v for v in f["history_vintages"] if v["fy_label"] == "FY11")
    for v in after(f)[0]:
        lo = int(v["fy_label"][2:]) + 2000 - 9
        for k in ("eps_normalized", "eps_sources", "revenue_usd_b", "revenue_sources", "diluted_shares_m", "shares_sources"):
            v[k] = {**{y: x for y, x in w[k].items() if lo <= int(y) < 2009}, **v[k]}
        v["pe_window_start"] = None


V["2008 kept at the company's $10.66 (with refining) and the ten-year window after the restatements"] = (edit(keep08), engine0, None)


def q2(eps):
    def fn(f):
        p = next(p for p in f["prints"] if p.get("fy_restated"))
        if eps:
            p["fy_restated"]["eps"] = eps
        else:
            del p["fy_restated"]
        if eps and eps > 5.5:
            next(v for v in after(f)[0] if v["fy_label"] == "FY11")["eps_normalized"]["2011"] = eps
    return fn


V["2011 without Phillips 66 at a derived adjusted $5.95 ($8,249M / 1,387.1M shares) from the Q2 2012 release"] = (edit(q2(5.95)), engine0, None)
V["2011 not restated until the 8-K of 2012-12-03 (the $8.76 with refining kept)"] = (edit(q2(None)), engine0, None)


def proforma(f):
    r = copy.deepcopy(next(p for p in f["prints"] if p.get("fy_restated"))["fy_restated"])
    p = next(p for p in f["prints"] if p["quarter"] == "Q1 2012")
    q = copy.deepcopy(p)
    r["eps"] = 5.34
    q.update(published="2012-05-03", fy_restated=r, pps_pct=None)
    q["raw"].update(pps_mbd=None, pps_prior_mbd=None)
    f["prints"].insert(f["prints"].index(p) + 1, q)


V["the 8-K of 2012-05-02's pro forma 2011 ($5.34) used from 2012-05-03"] = (edit(proforma), engine0, None)
V["petroleum products sales at BEAR instead of BASE while not reported"] = (
    facts0, engine0, ("('float(LATEST[\"pps_pct\"]), True,\\n     \"Run cuts, disposals and weak demand\"),', 'None, True,", "('float(LATEST[\"pps_pct\"]), True,\\n     \"Run cuts, disposals and weak demand\"),', '-8.0, True,"))
FWD = '    fwd = [latest["sales_pct"]] * 2\n'
V["BASE on the latest quarter's E&P production growth"] = (facts0, engine0, (FWD, '    fwd = [latest["prod_pct"]] * 2\n'))
R_BB = "_cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0"
assert engine0.count(R_BB) == 1
V["no net share term (the mergers' new shares left out)"] = (facts0, engine0.replace(R_BB, "0.0"), None)
# a five-year P/E window
V["a five-year P/E window"] = (facts0, engine0, ("if d > minus_years(as_of, 10) and", "if d > minus_years(as_of, 5) and"))
# every data signal at its BEAR or XBULL value (a signal not reported stays n/r)
for lab, vals in (("BEAR", (-15.0, -8.0, -63.0, -218.0, -2090.0)), ("XBULL", (49.0, 129.0, 128.0, 204.0, 890.0))):
    assert engine0.count("\nWEIGHTS = [") == 1
    V[f"every data signal at its {lab} value"] = (facts0, engine0.replace(
        "\nWEIGHTS = [", f"\n_V = {vals}\nSIGNALS = [(*s[:6], _V[i] if i < 5 and s[6] is not None else s[6], *s[7:]) for i, s in enumerate(SIGNALS)]\nWEIGHTS = ["), None)


def one(i):
    name = list(V)[i]
    f, e, sub = V[name]
    c, t, mv, span = diff(base, classify_all(f, e, f"v{i}", variant_module(*sub) if sub else B))
    return f"{name}: {c} classes, {t} tiers {mv} {span or ''}"


if __name__ == "__main__":
    with multiprocessing.get_context("fork").Pool(4) as pool:
        for line in pool.imap(one, range(len(V))):
            print(line)
