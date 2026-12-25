#!/usr/bin/env python3
"""How far each AIG 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/aig/sens_aig.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_aig as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("AIG"), load_series("^GSPC")
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()


def variant_module(*pairs):
    """A copy of build_aig with lines of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in pairs:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_aig_variant")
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
json.dump(base, open(os.path.join(OUT, "main_aig.json"), "w"), indent=0)
V = {}

def without(years, start=None):
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        for y in years:
            if y in v["eps_normalized"]:
                del v["eps_normalized"][y]
                if start is None:
                    v["eps_excluded"] = {**v["eps_excluded"], y: "excluded for the sensitivity"}
                else:
                    v["revenue_usd_b"].pop(y), v["diluted_shares_m"].pop(y), v["shares_published"].pop(y), v["eps_sources"].pop(y)
        v["pe_window_start"] = start
    return f


def eps_of(m):
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        v["eps_normalized"].update({y: e for y, e in m.items() if y in v["eps_normalized"]})
    return f


# 1. FY2007 excluded as a distorted year (the credit default swap marks read as listed one-offs): FY06's $5.35 stands from 2008-02-29
V["FY2007 excluded as distorted (FY06's EPS stands)"] = (without(["2007"]), engine0, B)
# 2. FY2007 without the marks, a derived figure no filing publishes: ($6,200M + $7,460M after tax) / 2,598M shares
V["FY2007 at a derived $5.26 without the swap marks"] = (eps_of({"2007": 5.26}), engine0, B)
# 3. the company's adjusted net income per share for the two years the Q4 2007 release prints
V["FY06 and FY07 at the company's adjusted $5.88 and $3.58"] = (eps_of({"2006": 5.88, "2007": 3.58}), engine0, B)
# 4. the years no filing restated (1997-1999) out, history and window from 2000
V["1997-1999 (never restated) out, window from 2000"] = (without(["1997", "1998", "1999"], "2000-01-01"), engine0, B)
# 5./6. the quarter's revenue growth bounded: at -100%, and at +100%
FWD = '    fwd = [latest["ytd_sales_pct"] if ytd else latest["sales_pct"]] * 2\n'
V["BASE's revenue growth floored at -100%"] = (facts0, engine0, variant_module((FWD, FWD + '    fwd = [max(x, -100.0) for x in fwd]\n')))
V["BASE's revenue growth capped at +100%"] = (facts0, engine0, variant_module((FWD, FWD + '    fwd = [min(x, 100.0) for x in fwd]\n')))
# 7. BASE on the growth of premiums instead of total revenues
V["BASE on premium growth"] = (facts0, engine0, variant_module((FWD, '    fwd = [latest["npe_pct"]] * 2\n')))
# 8. a five-year P/E window
W = '    window = [d for d in days if d > minus_years(as_of, 10) and'
V["a five-year P/E window"] = (facts0, engine0, variant_module((W, W.replace("10)", "5)"))))
# 9. no net share issuance in BASE (a flat share history)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["diluted_shares_m"] = {y: 2600.0 for y in v["diluted_shares_m"]}
    v["shares_published"] = {y: v["published"] for y in v["shares_published"]}
V["a flat share history"] = (f, engine0, B)
# 10. the premium signal on General Insurance net premiums earned, the book value signal pro forma for the government's capital
e = engine0.replace('_val("npe_pct")', '_val("gi_npe_pct")')
m = variant_module(('"npe_pct", "npw_pct"', '"npe_pct", "gi_npe_pct", "npw_pct"'))
V["the premium signal on General Insurance premiums (thresholds unchanged)"] = (facts0, e, m)
# 11./12. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-1.0", "1490.0", "-10.0", "3.0", "-1240.0")), ("XBULL", ("24.0", "-1560.0", "24.0", "21.0", "520.0"))):
    e = engine0
    for key, val in zip(("npe_pct", "cr_bp", "nii_pct", "bvps_pct", "pretax_margin_bp"), vals):
        assert e.count(f'_val("{key}")') == 1, key
        e = e.replace(f'_val("{key}")', val)
    V[f"every data signal at its {lab} value"] = (facts0, e, B)
import multiprocessing  # noqa: E402


def job(i):
    name, (f, e, m) = list(V.items())[i]
    c, t, mv, span = diff(base, classify_all(f, e, f"v{i}", m))
    return f"{name}: {c} classes, {t} tiers {mv} {span or ''}"


with multiprocessing.get_context("fork").Pool(4) as pool:
    for line in pool.imap(job, range(len(V))):
        print(line, flush=True)
