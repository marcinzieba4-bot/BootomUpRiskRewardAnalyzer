#!/usr/bin/env python3
"""How far each PCG 2022-2026 judgement call moves the classes: rebuild the 258 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/pcg/sens_pcg_2226.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_pcg as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("PCG"), load_series("^GSPC")
dates = weekly_dates("2022-01-03", "2026-12-11", sorted(raw), facts0["prints"])
assert len(dates) == 258
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_pcg with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_pcg_variant")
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
json.dump(base, open(os.path.join(OUT, "main_pcg_2226.json"), "w"), indent=0)
V = {}

# the year's non-GAAP core EPS from each Q4 print's reconciliation row (the year's diluted column)
cells = lambda r: [c.strip() for c in r.split("|")]
CORE = {}
for p in facts0["prints"]:
    if p["q"] == 4 and p["fy"] >= 2020 and p.get("eps_basis") == "GAAP":
        CORE[str(p["fy"])] = float(cells(p["rows"]["eps_from_operations"])[7])
print("core EPS by year:", CORE)
# 1. the Wildfire Fund amortization read as a one-off: core EPS for 2020-2025 (none a loss, so none excluded), the core ranges as guides
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if v["published"] < "2021-02-25":
        continue
    for y in list(v["eps_gaap"]):
        if y in CORE:
            v.get("eps_excluded", {}).pop(y, None)
            v["eps_normalized"][y] = CORE[y]
            v["eps_basis"][y] = "CORE"
            v["eps_sources"][y] = v["sources"][-1]
            v["eps_rows"][y] = "SENSITIVITY"
f["eps_guides"] = f["eps_guides"] + [{k: g[k] for k in ("fy", "published", "source", "doc", "eps_guide", "quote")} for g in f["core_guides"]]
f["eps_guides"].sort(key=lambda g: g["published"])
f["gaap_guides"], f["core_guides"] = [], []
V["the Wildfire Fund amortization as a one-off: core EPS 2020-2025, core ranges as guides"] = (f, engine0, B)
# 2. the GAAP ranges unused: the last full kept year's GAAP EPS on every date
f = copy.deepcopy(facts0)
f["gaap_guides"] = [g for g in f["gaap_guides"] if g["published"] < "2022-01-01"]
V["the GAAP ranges unused (the last full year's EPS stands)"] = (f, engine0, B)
# 3. the Q3 2025 release's 'unable to provide GAAP guidance' read as withdrawing the Q2 2025 GAAP range (FY24's $1.15 stands to the
#    FY2025 10-K): a loss-midpoint stand-in range from that release gives no field
f = copy.deepcopy(facts0)
q3 = next(p for p in f["prints"] if p["quarter"] == "Q3 2025")
f["gaap_guides"].append({"fy": 2025, "published": q3["published"], "source": q3["source"], "doc": "SENSITIVITY", "eps_guide": [-1.0, 0.0],
                         "quote": "SENSITIVITY", "why": "SENSITIVITY"})
f["gaap_guides"].sort(key=lambda g: g["published"])
V["the Q3 2025 words as a withdrawal of the 2025 GAAP range"] = (f, engine0, B)
# 4. the investor presentation of 2023-11-28 unread (the Q3 2023 release's 2023 GAAP range stands to the FY2023 10-K)
f = copy.deepcopy(facts0)
f["gaap_guides"] = [g for g in f["gaap_guides"] if not g["doc"].startswith("investor presentation")]
f["core_guides"] = [g for g in f["core_guides"] if not g["doc"].startswith("investor presentation")]
V["the 2023-11-28 presentation unread"] = (f, engine0, B)
# 5. FY2021 kept at GAAP: a loss has no P/E, so instead the earlier years' per-share basis: 2012-2019 (per share of the pre-2020 count)
#    out of the history and window, as if the 2020 share issuance began a new per-share series (the history from FY2022)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if v["published"] < "2023-02-23":
        continue
    for y in [y for y in list(v["eps_normalized"]) if int(y) < 2022]:
        for k in ("eps_normalized", "eps_basis", "eps_sources", "eps_rows"):
            v[k].pop(y)
    v["eps_excluded"] = {}
    v["eps_first_excluded"] = {"2021": "SENSITIVITY"}
    v["pe_window_start"] = "2022-01-01"
V["the pre-2022 per-share years out of history and window (from the FY2022 10-K)"] = (f, engine0, B)
# 6./7. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-1123.0", "-17.0", "-16.0", "-14390.0", "-125.0")), ("XBULL", ("340.0", "12.0", "59.0", "7780.0", "60.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["util_pct"])', '_f(LATEST["elec_pct"])', '_f(LATEST["sales_pct"])', '_f(LATEST["opm_bp"])',
                         '_f(LATEST["eps_pct"])'), vals):
        assert key in blk
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
# 8. the Utility's earnings at their BEAR value where not reported (every date of the range), instead of BASE
e = engine0
assert e.count('_f(LATEST["util_pct"])') == 1
e = e.replace('_f(LATEST["util_pct"])', '(_f(LATEST["util_pct"]) if LATEST["util_pct"] is not None else -1123.0)')
V["the Utility's earnings at BEAR where n/r"] = (facts0, e, B)
# 9. a five-year P/E window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]\n',
                     '    window = [d for d in days if d > minus_years(as_of, 5) and d >= h["pe_window_start"]]\n')
V["a five-year P/E window"] = (facts0, engine0, mod)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
