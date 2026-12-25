#!/usr/bin/env python3
"""How far each TRV 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/trv/sens_trv_2022.py <scratch-out>
"""
import contextlib, copy, io, json, os, re, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_trv as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("TRV"), load_series("^GSPC")
dates = weekly_dates("2022-01-03", "2026-12-18", sorted(raw), facts0["prints"])
assert len(dates) == 259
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
json.dump(base, open(os.path.join(OUT, "main_trv_2022.json"), "w"), indent=0)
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
        v["eps_excluded"] = {y: t for y, t in (excluded or {}).items() if int(y) <= last}
        v["pe_window_start"] = start
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and str(a["fy"]) in eps:
            a["eps_normalized"] = eps[str(a["fy"])]
            a["excluded_note"] = "sensitivity"
    return f


# core (before 2017: operating) income per diluted share: the full-year columns of the Q4 releases' supplements
OP = {"2011": 3.28, "2012": 6.21, "2013": 9.46, "2014": 10.55, "2015": 10.87, "2016": 10.12, "2017": 7.28, "2018": 8.94, "2019": 9.60, "2020": 10.48}
for p in facts0["prints"]:
    if p["q"] == 4 and p["fy"] > 2020:
        OP[str(p["fy"])] = float(re.search(r"core income \$([\d.]+) a share", p["fy_actual"]["normalization_note"]).group(1))
print("core income per share:", OP)
V["FY2011 excluded (catastrophes read as one-offs)"] = (history({"2011": None}, None, None, {"2011": "sensitivity"}), engine0, B)
V["FY2017 without the Tax Act charge ($7.79 = $7.33 + $129M / 278.6M shares)"] = (history({"2017": 7.79}, None), engine0, B)
V["FY2017 excluded (catastrophes read as one-offs)"] = (history({"2017": None}, None, None, {"2017": "sensitivity"}), engine0, B)
V["FY2023 without the one-time tax benefit ($11.88 = $12.79 - $211M / 232.2M shares)"] = (history({"2023": 11.88}, None), engine0, B)
V["EPS on operating (core) income per share"] = (history(OP, None), engine0, B)
f = copy.deepcopy(facts0)                                               # the 8-K of 2023-01-17 read as the print (its figures are the release's)
for p in f["prints"]:
    if p["quarter"] == "Q4 2022":
        p["published"] = p["release"] = "2023-01-17"
        f["sources"][p["source"]] = {**f["sources"][p["source"]], "published": "2023-01-17"}
V["the Q4 2022 print from the preliminary 8-K of 2023-01-17"] = (f, engine0, B)
f = copy.deepcopy(facts0)                                               # 2026: the year-ago quarter without the sold Canadian business
for p in f["prints"]:
    cut = {"Q1 2026": 223, "Q2 2026": 273, "Q3 2026": 240}.get(p["quarter"])
    if cut:                                                             # its net written premiums stand in for its revenues and premiums
        for k in ("revenue_prior_m", "npe_prior_m"):
            p["raw"][k] -= cut
        p.update({k: v for k, v in B.derived(p["raw"]).items()})
V["2026 growth without the Canadian business in the year-ago quarter"] = (f, engine0, B)
f = copy.deepcopy(facts0)                                               # each Q4 release's year only from the 10-K
for p in f["prints"]:
    p.pop("fy_actual", None)
V["a new year only from the 10-K, not from the Q4 release"] = (f, engine0, B)
FWD = '    fwd = [latest["sales_pct"]] * 2\n'
V["BASE on net premiums earned growth"] = (facts0, engine0, variant_module((FWD, '    fwd = [latest["npe_pct"]] * 2\n')))
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["diluted_shares_m"] = {y: 600.0 for y in v["diluted_shares_m"]}
for p in f["prints"]:
    if "fy_actual" in p:
        p["fy_actual"]["diluted_shares_m"] = 600.0
V["no net buyback in BASE (a flat share history)"] = (f, engine0, B)
W = "    window = [d for d in days if d > minus_years(as_of, 10) and"
for n in (3, 5):
    V[f"a {n}-year P/E window"] = (facts0, engine0, variant_module((W, W.replace("10)", f"{n})"))))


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
