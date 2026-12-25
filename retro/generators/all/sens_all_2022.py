#!/usr/bin/env python3
"""How far each ALL 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/all/sens_all_2022.py <scratch-out>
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
dates = weekly_dates("2022-01-03", "2026-12-18", sorted(raw), facts0["prints"])
assert len(dates) == 259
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


# adjusted net income (operating income until Q3 2017) per diluted share: each year's own Q4 release (2020's recast to $14.29 without the
# life and annuity businesses is not used); 2022 is a loss on it too
OP = {"2011": 1.32, "2012": 4.36, "2013": 5.68, "2014": 5.40, "2015": 5.19, "2016": 4.87, "2017": 6.71, "2018": 8.07, "2019": 10.43, "2020": 14.73, "2021": 13.48, "2023": 0.95, "2024": 18.32, "2025": 34.83}
V["EPS on adjusted net income per share, FY2022 out"] = (history(OP), engine0, B)
V["adjusted net income per share, FY2022 and FY2023 out"] = (history({y: e for y, e in OP.items() if y != "2023"}), engine0, B)
V["GAAP history, FY2023 in at the company's $0.95"] = (history({"2023": 0.95}), engine0, B)
V["FY2021 at the total of $4.96 (the life and annuity loss in)"] = (history({"2021": 4.96}), engine0, B)
V["FY2021 out (FY2020 stands until February 2025)"] = (history(drop=("2021",)), engine0, B)
V["FY2019 and FY2020 as first reported ($14.03, $17.31)"] = (history({"2019": 14.03, "2020": 17.31}), engine0, B)
V["FY2024 out alone (its catastrophes as one-offs)"] = (history(drop=("2024",)), engine0, B)
V["FY2011, FY2012, FY2016, FY2018 and FY2024 out (catastrophes above net income)"] = (history(drop=("2011", "2012", "2016", "2018", "2024")), engine0, B)
V["FY2025 without its $1,616M of gains on disposition (after 21% tax, $33.28; computed)"] = (history({"2025": round((10165 - 0.79 * 1616) / 267.1, 2)}), engine0, B)
V["FY2017 without its net one-off benefits ($8.31; computed)"] = (history({"2017": 8.31}), engine0, B)
V["FY2013 with its listed items added back ($6.67; computed)"] = (history({"2013": 6.67}), engine0, B)
f = history({"2021": 16.98})
for v in f["history_vintages"]:
    if "2021" in v["revenue_usd_b"]:
        v["revenue_usd_b"]["2021"] = 50.588
V["the 2023 long-duration recast ignored throughout"] = (f, engine0, B)
FWD = '    fwd = [latest["sales_pct"]] * 2\n'
import re  # noqa: E402


def health(p):
    m = re.search(r"accident and health premiums and contract charges \$([\d,]+)M vs \$([\d,]+)M", p["prem_note"])
    return [float(x.replace(",", "")) for x in m.groups()]


f = copy.deepcopy(facts0)
for p in f["prints"]:
    r = p["raw"]
    p["sens_growth"] = p["sales_pct"]
    if p["published"] >= "2025-07-01":
        a, b = health(p)
        p["sens_growth"] = round(((r["revenue_m"] - a) / (r["revenue_prior_m"] - b) - 1) * 100, 1)
V["accident and health premiums out of the growth input from Q2 2025, for the two sales (%s%%)" % ", ".join(str(p["sens_growth"]) for p in f["prints"][-6:])] = (f, engine0, variant_module((FWD, '    fwd = [latest["sens_growth"]] * 2\n')))
f = copy.deepcopy(facts0)
for p in f["prints"]:
    # National General's premiums written over the year-ago quarter's, and all of the growth of accident and health premiums and of other revenue (Q4 2021 release)
    p["sens_growth"] = round(((13011 - (1417 - 227 + 459 - 262 + 587 - 271)) / 10962 - 1) * 100, 1) if p["quarter"] == "Q4 2021" else p["sales_pct"]
V["National General out of the growth input of Q4 2021 (about +3.2%; computed, an upper estimate of its share)"] = (f, engine0, variant_module((FWD, '    fwd = [latest["sens_growth"]] * 2\n')))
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
V["FY2022's and FY2023's days kept in the window on the EPS in force"] = (facts0, engine0, variant_module((FY08, "    eps.update({y: eps_now for y in excluded})\n")))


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
