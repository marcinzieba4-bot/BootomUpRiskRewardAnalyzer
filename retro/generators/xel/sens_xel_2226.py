#!/usr/bin/env python3
"""How far each XEL 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier, the variants in four processes. No outcome is read.

    python3 retro/generators/xel/sens_xel_2226.py <scratch-out> [only the variants whose name holds this text]
"""
import contextlib, copy, io, json, multiprocessing, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_xel as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("XEL"), load_series("^GSPC")
dates = weekly_dates("2022-01-03", "2026-12-18", sorted(raw), facts0["prints"])
assert len(dates) == 259
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_xel with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_xel_variant")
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


V = {}
NEW = "2022-01-01"
FWD = "    fwd = [sales_pct] * 2\n"
GAAP = {2023: 3.21, 2024: 3.44, 2025: 3.42}


def gaap_years(years):
    """The history at GAAP for these years (the vintages and the Q4 prints' full years); prints and ranges unchanged."""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        v["eps_normalized"].update({str(y): GAAP[y] for y in years if str(y) in v["eps_normalized"]})
    for p in f["prints"]:
        if p.get("fy_actual", {}).get("fy") in years:
            p["fy_actual"]["eps_normalized"] = GAAP[p["fy_actual"]["fy"]]
    return f


# 1. no EPS guide used: the last full year's EPS on every date
f = copy.deepcopy(facts0)
f["eps_guides"] = []
V["no EPS guide used: the last full year's EPS"] = (f, engine0, B)
# 2. GAAP instead of the ongoing figure, year by year and together
for ys in ((2023,), (2024,), (2025,), (2023, 2024, 2025)):
    V[f"GAAP for {', '.join(map(str, ys))}"] = (gaap_years(ys), engine0, B)
# 3. the nine reconciled prints' quarterly EPS at GAAP
GQ = {"Q3 2023": (1.19, 1.18), "Q4 2023": (0.74, 0.69), "Q3 2024": (1.21, 1.19), "Q4 2024": (0.81, 0.74), "Q3 2025": (0.88, 1.21),
      "Q4 2025": (0.95, 0.81), "Q1 2026": (0.89, 0.84), "Q2 2026": (0.93, 0.75), "Q3 2026": (1.52, 0.88)}
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["quarter"] in GQ and p["published"] >= NEW:
        assert f"GAAP ${GQ[p['quarter']][0]:.2f} vs ${GQ[p['quarter']][1]:.2f}" in p["eps_note"], p["quarter"]
        p["raw"].update(zip(("eps_q", "eps_q_prior"), GQ[p["quarter"]]))
        p.update(B.derived(p["raw"]))
V["the nine reconciled prints' EPS at GAAP"] = (f, engine0, B)
# 4. the narrowed ranges unused (each year's first range stands all year)
f = copy.deepcopy(facts0)
first = {}
f["eps_guides"] = [g for g in f["eps_guides"] if g["eps_guide"] == first.setdefault(g["fy"], g["eps_guide"])]
V["the narrowed ranges unused (the first range stands)"] = (f, engine0, B)
# 5. each new dividend rate from the 10-K that announces its increase
f = copy.deepcopy(facts0)
for v, q in zip([v for v in f["history_vintages"] if v["published"] >= NEW], (0.4875, 0.52, 0.5475, 0.57, 0.5925)):
    f["dividends"].append({"published": v["published"], "quarterly": q, "source": v["sources"][0], "note": "the 10-K's announced increase"})
f["dividends"].sort(key=lambda d: d["published"])
V["each new dividend rate from its 10-K"] = (f, engine0, B)
# 6. BASE at 0% instead of the latest quarter's revenue growth (the fuel and gas costs passed through): rises, falls, all
for lab, expr in (("where revenue rose more than 10%", "0.0 if sales_pct > 10 else sales_pct"),
                  ("where revenue fell", "max(sales_pct, 0.0)"), ("on every print", "0.0")):
    V[f"BASE's revenue growth at 0% {lab}"] = (facts0, engine0, variant_module(FWD, f"    fwd = [{expr}] * 2\n"))
# 7. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-1.0", "-44.0", "-2180.0", "-410.0", "-54.0")), ("XBULL", ("6.0", "19.0", "1000.0", "240.0", "75.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["rse_pct"])', '_f(LATEST["sales_pct"])', '_f(LATEST["opm_bp"])', '_f(LATEST["nm_bp"])',
                         '_f(LATEST["eps_pct"])'), vals):
        assert key in blk
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
# 8. a five-year P/E window
V["a five-year P/E window"] = (facts0, engine0, variant_module(
    '    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]\n',
    '    window = [d for d in days if d > minus_years(as_of, 5) and d >= h["pe_window_start"]]\n'))
# 9. the Q4 prints' full years unused before the 10-Ks (the vintages only)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["published"] >= NEW:
        p.pop("fy_actual", None)
V["the Q4 prints' full years unused (the 10-Ks only)"] = (f, engine0, variant_module(
    '        assert p["q"] != 4 or p["fy"] in reported(h), (as_of, p["quarter"], "a Q4 print ahead of its 10-K needs full-year actuals")\n',
    '        pass\n'))
# 10. the Q3 2023 release (after Thursday's close) counted from the Monday after its Friday
f = copy.deepcopy(facts0)
s = next(p["source"] for p in f["prints"] if p["quarter"] == "Q3 2023")
f["sources"][s]["published"] = "2023-10-30"
for x in f["prints"] + f["eps_guides"] + f["dividends"]:
    if x["source"] == s:
        x["published"] = "2023-10-30"
V["the Q3 2023 release not yet read on 2023-10-27"] = (f, engine0, B)

# 11. weather-normalized instead of actual retail electric sales growth (the same releases' second table, Xcel Energy column)
WN = {"Q4 2021": 1.3, "Q1 2022": 3.9, "Q2 2022": 2.3, "Q3 2022": 0.5, "Q4 2022": 0.9, "Q1 2023": 0.6, "Q2 2023": 0.6, "Q3 2023": 1.9,
      "Q4 2023": 0.8, "Q1 2024": 0.9, "Q2 2024": -0.5, "Q3 2024": 1.3, "Q4 2024": 3.3, "Q1 2025": 0.7, "Q2 2025": 3.5, "Q3 2025": 2.2,
      "Q4 2025": 1.4, "Q1 2026": 2.8, "Q2 2026": 1.5, "Q3 2026": 3.0}
f = copy.deepcopy(facts0)
for p in f["prints"]:
    p["rse_pct"] = WN.get(p["quarter"], p["rse_pct"])
V["weather-normalized retail electric sales"] = (f, engine0, B)
# 12. the margin signals on the ongoing basis: the items taken out of operating income (pre-tax) and the releases' ongoing earnings, $M
#     (quarter: operating income items now and a year ago, ongoing earnings now and a year ago)
OM = {"Q3 2023": (34, 0, 682, 649), "Q4 2023": (73, 0, 463, 379), "Q3 2024": (35, 34, 707, 682), "Q4 2024": (1, 73, 464, 463),
      "Q3 2025": (287, 35, 737, 707), "Q4 2025": (9, 1, 576, 464), "Q1 2026": (15, 0, 567, 483), "Q2 2026": (4, 0, 589, 444),
      "Q3 2026": (1, 287, 961, 737)}
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["quarter"] in OM:
        a, b, c, d = (x * 1000.0 for x in OM[p["quarter"]])
        p["raw"].update(oi_k=p["raw"]["oi_k"] + a, oi_prior_k=p["raw"]["oi_prior_k"] + b, ic_k=c, ic_prior_k=d)
        p.update(B.derived(p["raw"]))
V["the margin signals without the reconciling items"] = (f, engine0, B)


def one(i):
    name = list(V)[i]
    f, e, m = V[name]
    return classify_all(f, e, f"v{i}", m)


if __name__ == "__main__":
    base = classify_all(facts0, engine0, "main")
    cnt, tiers, by_year = {}, {}, {}
    for d in dates:
        cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
        tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
        by_year.setdefault(d[:4], {}).setdefault(base[d][0], 0)
        by_year[d[:4]][base[d][0]] += 1
    print("main:", cnt, tiers)
    print("by year:", by_year)
    json.dump(base, open(os.path.join(OUT, "main_xel_2226.json"), "w"), indent=0)
    V = {k: v for k, v in V.items() if len(sys.argv) < 3 or sys.argv[2] in k}
    with multiprocessing.get_context("fork").Pool(4) as pool:
        for name, r in zip(V, pool.imap(one, range(len(V)))):
            c, t, mv, span = diff(base, r)
            print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}; {dates[-1]} {'/'.join(r[dates[-1]])}", flush=True)
