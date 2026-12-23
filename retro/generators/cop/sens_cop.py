#!/usr/bin/env python3
"""How far each COP 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read. Variants run in parallel processes.

    python3 retro/generators/cop/sens_cop.py <scratch-out>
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
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_cop with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_cop_variant")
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
json.dump(base, open(os.path.join(OUT, "main_cop.json"), "w"), indent=0)
V = {}
GAAP = {"2001": 5.43, "2002": 1.44}                     # from continuing operations, the FY2004 10-K, before the 2005 split


def history(own, loss=False, y07=None):
    """every vintage and Q4 print with `own` EPS by year; loss: FY2008 excluded as a loss, its own days out of the window"""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        for y, e in own.items():
            if y in v["eps_normalized"]:
                v["eps_normalized"][y] = e
        if loss and "2008" in v["eps_normalized"]:
            del v["eps_normalized"]["2008"]
            v["eps_excluded"] = {"2008": "a loss: GAAP $(11.16)"}
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a:
            if str(a["fy"]) in own:
                a["eps"] = own[str(a["fy"])]
            for y in list(a.get("restates", {})):
                a["restates"][y] = own.get(y, a["restates"][y])
            if loss and a["fy"] == 2008:
                a.update(eps=-11.16, eps_excluded="a loss: GAAP $(11.16)")
    return f


LOSS = ('    assert between == [], (as_of, "an excluded year needs its reason in the label")\n', "")
V["FY2008 excluded as a loss, 2007 at $9.97 throughout (the FCX reading of the adjusted figure)"] = (history({"2007": 9.97}, True), engine0, LOSS)
V["GAAP EPS throughout, FY2008 excluded as a loss"] = (history({**GAAP, "2007": 7.22}, True), engine0, LOSS)
V["2007 kept at $9.97 beside 2008's $10.66 (not restated to $9.21)"] = (history({"2007": 9.97}), engine0, None)
V["2001 and 2002 at GAAP"] = (history(GAAP), engine0, None)
f = history({})
for v in f["history_vintages"]:
    for y in [y for y in v["eps_normalized"] if y < "2003"]:
        del v["eps_normalized"][y]
    v["pe_window_start"] = "2003-01-01"
V["the history and the window from 2003, the first full year of the merged company"] = (f, engine0, None)
FWD = '    fwd = [latest["sales_pct"]] * 2\n'
V["BASE on the latest quarter's E&P production growth"] = (facts0, engine0, (FWD, '    fwd = [latest["prod_pct"]] * 2\n'))
R_BB = "_cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0"
assert engine0.count(R_BB) == 1
V["no net share term (the mergers' new shares left out)"] = (facts0, engine0.replace(R_BB, "0.0"), None)
# a five-year P/E window
V["a five-year P/E window"] = (facts0, engine0, ("if d > minus_years(as_of, 10) and", "if d > minus_years(as_of, 5) and"))
# every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-15.0", "-8.0", "-63.0", "-218.0", "-2090.0")), ("XBULL", ("49.0", "129.0", "128.0", "204.0", "890.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    keys = ['float(LATEST["prod_pct"])', 'float(LATEST["pps_pct"])', 'float(LATEST["sales_pct"])', 'float(LATEST["eps_pct"])',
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
