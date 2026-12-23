#!/usr/bin/env python3
"""How far each COP 2014-2017 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read. Variants run in parallel processes.

    python3 retro/generators/cop/sens_cop_2014.py <scratch-out>
"""
import contextlib, copy, functools, io, json, multiprocessing, os, re, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_cop as B  # noqa: E402
import retro_tool as T  # noqa: E402
T.chart = functools.lru_cache(None)(T.chart)      # the price file is read once, not once a date
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("COP"), load_series("^GSPC")
dates = weekly_dates("2014-01-01", "2017-12-31", sorted(raw), facts0["prints"])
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
json.dump(base, open(os.path.join(OUT, "main_cop_2014.json"), "w"), indent=0)
V = {}
EFF = "2012-05-01"


def edit(fn):
    f = copy.deepcopy(facts0)
    fn(f)
    return f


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
    g = {"2011": 5.14, "2012": 5.91, "2013": 6.43, "2014": 4.60}
    for v in f["history_vintages"]:
        if v["published"] >= "2013-01-01":
            v["eps_normalized"].update({y: g[y] for y in g if y in v["eps_normalized"]})
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and str(a["fy"]) in g:
            a["eps"] = g[str(a["fy"])]
            if a["fy"] == 2012:
                a["restates"] = {"2011": 5.14}


V["GAAP EPS from continuing operations throughout"] = (edit(gaap), engine0, None)


def keep08(f):
    w = next(v for v in f["history_vintages"] if v["fy_label"] == "FY11")
    for v in f["history_vintages"]:
        if v["published"] >= "2012-12-01":
            lo = int(v["fy_label"][2:]) + 2000 - 9
            for k in ("eps_normalized", "eps_sources", "revenue_usd_b", "revenue_sources", "diluted_shares_m", "shares_sources"):
                v[k] = {**{y: x for y, x in w[k].items() if lo <= int(y) < 2009}, **v[k]}
            v["pe_window_start"] = None


V["2008 kept at the company's $10.66 (with refining) and the ten-year window"] = (edit(keep08), engine0, None)
V["the loss years' days kept in the P/E window, priced on FY2014's $5.30"] = (
    facts0, engine0, ([("    window = [d for d in window if fy(d) not in excluded]\n", "    eps.update({y: eps_now for y in excluded})\n"),
                      ("    pe = {d: px[d][2] / eps[fy(d)] for d in window}\n", "    gone = []\n    pe = {d: px[d][2] / eps[fy(d)] for d in window}\n")], None))
MID = "    eps_now = eps_hist[last_fy]\n"
V["mid-cycle current EPS in place of FY2014's once a loss year is excluded (the mean of the years in the history)"] = (
    facts0, engine0, (MID, "    eps_now = sum(eps_hist.values()) / len(eps_hist) if excluded else eps_hist[last_fy]\n"))
V["DURABLE kept after the FY2016 10-K"] = (edit(lambda f: [v.update(kind="DURABLE") for v in f["history_vintages"]]), engine0, None)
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
