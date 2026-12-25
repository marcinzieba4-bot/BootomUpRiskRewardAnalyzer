#!/usr/bin/env python3
"""How far each ALL 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/all/sens_all_2018.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_all as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("ALL"), load_series("^GSPC")
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
_chart = T.chart("ALL")
T.chart = lambda symbol: _chart if symbol == "ALL" else sys.exit(symbol)   # read once: the builder only reads it
tax = T.load_taxonomy()


def variant_module(*pairs):
    """A copy of build_all with lines of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in pairs:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_all_variant")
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
json.dump(base, open(os.path.join(OUT, "main_all.json"), "w"), indent=0)
V = {}


def history(eps=None, drop=()):
    """The fact sheet with years of the EPS history replaced (from the vintage or the Q4 release that reports them) or taken out."""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        last = int(v["fy_label"][2:]) + 2000
        for y, e in (eps or {}).items():
            if last - 10 < int(y) <= last:
                v["eps_normalized"][y] = e
                v["eps_excluded"].pop(y, None)
        v["eps_normalized"] = dict(sorted(v["eps_normalized"].items()))
        for y in drop:
            if y in v["eps_normalized"]:
                v["eps_normalized"].pop(y)
                v["eps_excluded"][y] = "sensitivity"
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and (eps or {}).get(str(a["fy"])) is not None:
            a["eps_normalized"] = eps[str(a["fy"])]
            a.pop("excluded_note", None)
        if a and str(a["fy"]) in drop:
            a.update(eps_normalized=None, excluded_note="sensitivity")
    return f


# operating income (from Q4 2017 "adjusted net income") per diluted share: each year's own Q4 release; 2008 the Q4 2009 release. 2018's is $8.07 before the pension change, $8.86 after it
OP = {"2003": 3.77, "2004": 4.41, "2005": 2.37, "2006": 7.67, "2007": 6.47, "2008": 3.21, "2009": 3.48, "2010": 2.84, "2011": 1.32, "2012": 4.36, "2013": 5.68, "2014": 5.40, "2015": 5.19, "2016": 4.87,
      "2017": 6.71, "2018": 8.07, "2019": 10.43, "2020": 14.73}
CATS = ("2009", "2010", "2011", "2012", "2016", "2017", "2018")
V["EPS on operating income per share, FY2008's $3.21 in"] = (history(OP), engine0, B)
V["operating income per share, FY2008 out"] = (history({y: e for y, e in OP.items() if y != "2008"}), engine0, B)
V["GAAP history, FY2008 in at the company's $3.21"] = (history({"2008": 3.21}), engine0, B)
V["FY2018 out (catastrophes as one-offs)"] = (history(drop=("2018",)), engine0, B)
V["FY2009 to FY2012, FY2016, FY2017 and FY2018 out (catastrophes above net income as first reported)"] = (history(drop=CATS), engine0, B)
V["FY2013 with its listed after-tax items added back ((2,263 + 872) / 470.3 = $6.67; no filing prints it)"] = (history({"2013": 6.67}), engine0, B)
V["FY2013 out"] = (history(drop=("2013",)), engine0, B)
f = history({"2017": 7.32})
for v in f["history_vintages"]:
    if v["published"] >= "2019-05-17" and "2017" in v["eps_normalized"]:
        v["eps_normalized"]["2017"] = 8.31
V["FY2017 without its $381M of net one-off benefits ($7.32, $8.31 once restated; no filing prints it)"] = (f, engine0, B)
f = copy.deepcopy(facts0)
rec = next(v for v in f["history_vintages"] if v["published"] == "2019-05-17")
f["history_vintages"].remove(rec)
next(v for v in f["history_vintages"] if v["published"] == "2019-02-15")["theme_reads"] = rec["theme_reads"]     # the same 10-K, read for EV too
V["the 2019 pension recast ignored until the FY2019 10-K"] = (f, engine0, B)
f = copy.deepcopy(facts0)
k = next(v for v in f["history_vintages"] if v["published"] == "2019-02-15")["eps_normalized"]
for v in f["history_vintages"]:
    if v["published"] >= "2019-05-17":
        v["eps_normalized"].update({y: k[y] for y in ("2014", "2015", "2016", "2017", "2018") if y in v["eps_normalized"]})
V["2014 to 2018 on the old pension basis throughout"] = (f, engine0, B)
first = {(p["fy"], p["q"]): p["raw"] for p in facts0["prints"]}


def reprint(change):
    """The fact sheet with a print's raw figures changed and its rates derived again."""
    f = copy.deepcopy(facts0)
    for p in f["prints"]:
        if p["published"] >= "2018-01-01":
            change(p, p["raw"])
            p.update(B.derived(p["raw"]))
    return f


def unrecast(p, r):
    if p["fy"] == 2021:
        o = first[(2020, p["q"])]
        r.update(revenue_prior_m=o["revenue_m"], prem_prior_m=o["prem_m"], nii_prior_m=o["nii_m"], pretax_prior_m=o["pretax_m"])


V["2021 against the year-ago quarters as first printed (life and annuities still in them)"] = (reprint(unrecast), engine0, B)
# National General's premiums earned over the year-ago quarter's (10-Qs), and all of the growth of accident and health premiums and of other revenue
NG = {1: 1215 - 256 + 455 - 282 + 555 - 265, 2: 1263 - 253 + 447 - 263 + 494 - 257, 3: 1385 - 248 + 460 - 287 + 536 - 272}
f = copy.deepcopy(facts0)
for p in f["prints"]:
    p["sens_growth"] = round(((p["raw"]["revenue_m"] - (NG[p["q"]] if p["fy"] == 2021 else 0)) / p["raw"]["revenue_prior_m"] - 1) * 100, 1)
FWD = '    fwd = [latest["sales_pct"]] * 2\n'
V["National General out of the growth input (about %s%%)" % ", ".join(str(p["sens_growth"]) for p in f["prints"][-3:])] = (f, engine0, variant_module((FWD, '    fwd = [latest["sens_growth"]] * 2\n')))
f = copy.deepcopy(facts0)
v = copy.deepcopy(f["history_vintages"][-1])
v["published"] = "2021-05-03"
v["eps_normalized"].update({"2018": 4.77, "2019": 12.47, "2020": 16.84})
v["revenue_usd_b"].update({"2018": 37.064, "2019": 41.541, "2020": 41.909})
for d in ("eps_sources", "revenue_sources", "shares_sources"):
    assert max(facts0["sources"][s]["published"] for s in v[d].values()) <= v["published"]
f["history_vintages"].append(v)
V["2018 to 2020 at the pro forma statements' continuing figures from 2021-05-03 ($4.77, $12.47, $16.84)"] = (f, engine0, B)
KEEP = "if int(yy) > a[\"fy\"] - 10}"
V["eleven years between a Q4 release and its 10-K"] = (facts0, engine0, variant_module((KEEP, "}")))
V["BASE on premiums and contract charges"] = (facts0, engine0, variant_module((FWD, '    fwd = [latest["prem_pct"]] * 2\n')))
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["diluted_shares_m"] = {y: 700.0 for y in v["diluted_shares_m"]}
for p in f["prints"]:
    if "fy_actual" in p:
        p["fy_actual"]["diluted_shares_m"] = 700.0
V["a flat share history"] = (f, engine0, B)
W = "    window = [d for d in days if d > minus_years(as_of, 10)]"
for n in (5, 3):
    V[f"a {n}-year P/E window"] = (facts0, engine0, variant_module((W, W.replace("10)", f"{n})"))))
FY08 = '    window = [d for d in window if fy(d) not in excluded]\n'
V["FY2008's days kept in the window on FY07's EPS"] = (facts0, engine0, variant_module((FY08, "    eps.update({y: eps_now for y in excluded})\n")))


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


V["rule T without 2005 and 2006"] = thresholds(tuple(str(y) for y in range(1997, 2005)))
for lab, vals in (("BEAR", ("-2.0", "2000.0", "-3.0", "-15.0", "-1590.0")), ("XBULL", ("11.0", "-1880.0", "13.0", "21.0", "1420.0"))):
    e = engine0
    for key, val in zip(("prem_pct", "cr_bp", "nii_pct", "bvps_pct", "pretax_margin_bp"), vals):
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
