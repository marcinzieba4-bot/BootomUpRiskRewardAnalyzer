#!/usr/bin/env python3
"""How far each TRV 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/trv/sens_trv.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_trv as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("TRV"), load_series("^GSPC")
dates = [d for r in (("2008-01-01", "2008-12-31"), ("2009-01-05", "2009-12-31")) for d in weekly_dates(*r, sorted(raw), facts0["prints"])]
assert len(dates) == 105
tax = T.load_taxonomy()


def variant_module(*pairs):
    """A copy of build_trv with lines of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in pairs:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_trv_variant")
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
json.dump(base, open(os.path.join(OUT, "main_trv.json"), "w"), indent=0)
V = {}


def history(eps, start, add=None, excluded=None, op=False):
    """The fact sheet with years of the EPS history replaced (None: dropped), the window's start moved and years added."""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        last = int(v["fy_label"][2:]) + 2000
        for y, e in (add or {}).items():             # (EPS, revenue $B, diluted shares), from the FY2006 and FY2007 10-Ks
            if not (last - int(y) >= 10):
                v["eps_normalized"][y], v["revenue_usd_b"][y], v["diluted_shares_m"][y] = e
        for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
            v[k] = dict(sorted(v[k].items()))
        for y, e in eps.items():
            if y in v["eps_normalized"]:
                if e is None:
                    for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
                        v[k].pop(y)
                else:
                    v["eps_normalized"][y] = e
        v["eps_excluded"] = dict(excluded or {})
        v["pe_window_start"] = start
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and eps.get(str(a["fy"])) is not None:
            a["eps_normalized"] = eps[str(a["fy"])]
    return f


OP = {"2005": 2.90, "2006": 5.90, "2007": 6.71, "2008": 5.27}      # operating income per diluted share: the Q4 2005-Q4 2008 releases
START = "2005-01-01"
EPSNOW = "    eps_now = eps_hist[last_fy]\n"
GUIDED = variant_module((EPSNOW, '    eps_now = round(sum(go["eps_guide_operating"]) / 2, 4) if go else eps_hist[last_fy]\n'))
Y04, Y03 = (1.40, 22.544, 628.3), (3.80, 15.139, 453.3)
V["EPS and the guides' midpoints on operating income per share"] = (history(OP, START), engine0, GUIDED)
V["operating income per share for the history only, no guide"] = (history(OP, START), engine0, B)
V["GAAP history, the operating guide's midpoint as the current year"] = (facts0, engine0, GUIDED)
V["FY2004 kept at $1.40, window from the merger (2004-04-01)"] = (history({}, "2004-04-01", {"2004": Y04}), engine0, B)
V["only FY2004 itself out, FY2003's $3.80 in the EPS history, window from 2005"] = (history({}, START, {"2003": Y03}, {"2004": "sensitivity"}), engine0, B)
V["the same with the window from 2003 (St. Paul's price on Travelers Property Casualty's EPS)"] = (history({}, "2003-01-01", {"2003": Y03}, {"2004": "sensitivity"}), engine0, B)
V["FY2005 excluded too (catastrophes and asbestos as one-offs), window from 2006"] = (history({"2005": None}, "2006-01-01"), engine0, B)
V["FY2005 at net income, $2.33"] = (history({"2005": 2.33}, START), engine0, B)
FWD = '    fwd = [latest["sales_pct"]] * 2\n'
V["BASE on net premiums earned growth"] = (facts0, engine0, variant_module((FWD, '    fwd = [latest["npe_pct"]] * 2\n')))
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["diluted_shares_m"] = {y: 700.0 for y in v["diluted_shares_m"]}
for p in f["prints"]:
    if "fy_actual" in p:
        p["fy_actual"]["diluted_shares_m"] = 700.0
V["no net buyback in BASE (a flat share history)"] = (f, engine0, B)
W = "    window = [d for d in days if d > minus_years(as_of, 10) and"
V["a three-year P/E window"] = (facts0, engine0, variant_module((W, W.replace("10)", "3)"))))
f = copy.deepcopy(facts0)
f["dividends"].insert(1, {"published": "2008-05-07", "quarterly": 0.30, "source": "TV12", "note": "sensitivity"})
V["the $0.30 dividend from May 2008"] = (f, engine0, B)


def thresholds(years):
    """The engine and builder with rule T measured over some of the years only."""
    f, e, new = copy.deepcopy(facts0), engine0, {}
    for k, r in f["rule_t"].items():
        for part in ("raw", "values", "sources"):
            r[part] = {y: x for y, x in r[part].items() if y in years}
        old = B.ENGINE_THRESHOLDS[k]
        v = sorted(r["values"].values())
        n, u, lo = len(v), r["unit"], r["lower_is_better"]
        med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        worst, best = (v[-1], v[0]) if lo else (v[0], v[-1])
        q = lambda x: __import__("math").floor(x / u + 0.5) * u
        new[k] = (q(2 * worst - med), q(worst), q(med), q(best))
        r["thresholds"] = dict(zip(("BEAR", "BASE", "BULL", "XBULL"), new[k]))
        a, b = (", ".join(f"{float(x)}" for x in t) for t in (old, new[k]))
        assert e.count(a) == 1, (k, a)
        e = e.replace(a, b)
    m = variant_module()
    m.ENGINE_THRESHOLDS = new
    return f, e, m


V["rule T without the merger's years (2004 and 2005)"] = thresholds(("2001", "2002", "2003", "2006"))
V["rule T over the merged company's full years only (2005 and 2006)"] = thresholds(("2005", "2006"))
for lab, vals in (("BEAR", ("-8.0", "2200.0", "-20.0", "-69.0", "-2700.0")), ("XBULL", ("52.0", "-2030.0", "42.0", "18.0", "1650.0"))):
    e = engine0
    for key, val in zip(("npe_pct", "cr_bp", "nii_pct", "bvps_pct", "pretax_margin_bp"), vals):
        assert e.count(f'float(LATEST["{key}"])') == 1, key
        e = e.replace(f'float(LATEST["{key}"])', val)
    V[f"every data signal at its {lab} value"] = (facts0, e, B)
import multiprocessing  # noqa: E402


def job(i):
    name, (f, e, m) = list(V.items())[i]
    c, t, mv, span = diff(base, classify_all(f, e, f"v{i}", m))
    return f"{name}: {c} classes, {t} tiers {mv} {span or ''}"


with multiprocessing.get_context("fork").Pool(4) as pool:
    for line in pool.imap(job, range(len(V))):
        print(line, flush=True)
