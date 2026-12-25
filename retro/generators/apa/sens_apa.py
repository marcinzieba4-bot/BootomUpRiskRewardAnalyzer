#!/usr/bin/env python3
"""How far each APA 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read. Variants run in parallel processes.

    python3 retro/generators/apa/sens_apa.py <scratch-out>
"""
import contextlib, copy, io, json, multiprocessing, os, re, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_apa as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("APA"), load_series("^GSPC")
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_apa with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_apa_variant")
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
json.dump(base, open(os.path.join(OUT, "main_apa.json"), "w"), indent=0)
V = {}
VINT, Q408 = "2009-03-03", "Q4 2008"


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


# 1.-3. FY2008 kept: the company's $11.22 of adjusted earnings; the year without its listed after-tax write-down only, which no filing
#       publishes: (706.274 + 3,647.745) / 337.191; and GAAP, which the one-off test excludes
V["FY2008 at the company's $11.22 (from the Q4 2008 release)"] = (fy08(11.22), engine0, None)
V["FY2008 derived without its full cost write-down ($12.91)"] = (fy08(round((706.274 + 3647.745) / 337.191, 2)), engine0, None)
V["FY2008 kept at GAAP $2.09"] = (fy08(2.09), engine0, None)
# 4. the company's adjusted earnings for 2006 and 2007 too ($6.91 and $8.65 in the Q4 2007 release, $8.66 in the Q4 2008 one), with $11.22
f = fy08(11.22)
for p in f["prints"]:
    if p["quarter"] == "Q4 2007":
        p["fy_actual"]["eps"] = 8.65
for v in f["history_vintages"]:
    if v["published"] >= "2008-02-07":
        v["eps_normalized"].update({"2006": 6.91, "2007": 8.65 if v["published"] < "2009-02-19" else 8.66})
V["the company's adjusted earnings from the Q4 2007 release on ($8.65, $11.22)"] = (f, engine0, None)
# 5. net of the accounting changes of 2000, 2003 and 2004
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["eps_normalized"].update({"2000": 2.46, "2003": 3.43, "2004": 5.03})
V["EPS net of the accounting changes ($2.46, $3.43, $5.03)"] = (f, engine0, None)
# 6. BASE on the latest quarter's production growth instead of revenue growth (the XOM test)
FWD = '    fwd = [latest["sales_pct"]] * 2\n'
V["BASE on the latest quarter's production growth"] = (facts0, engine0, (FWD, '    fwd = [latest["boe_pct"]] * 2\n'))
# 7. the first history year a year later: the P/E window and the history from FY2000
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["pe_window_start"] = "2000-01-01"
    for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
        v[k].pop("1999")
V["the history and the P/E window from FY2000 (1999's $0.74 out)"] = (f, engine0, None)
# 8. the signals of cost per Boe or production out, their weight on the other
for a, b, lab in (("[0.20, 0.20,", "[0.40, 0.00,", "the cost signal out, its weight on production"), ("[0.20, 0.20,", "[0.00, 0.40,", "production out, its weight on the cost signal")):
    assert engine0.count(a) == 1
    V[lab] = (facts0, engine0.replace(a, b), None)
# 9. five years of P/E
V["a five-year P/E window"] = (facts0, engine0, ("if d > minus_years(as_of, 10) and", "if d > minus_years(as_of, 5) and"))
# 10./11. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-14.0", "35.0", "-70.0", "-99.0", "-8960.0")), ("XBULL", ("32.0", "-11.0", "98.0", "236.0", "5470.0"))):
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
