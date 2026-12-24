#!/usr/bin/env python3
"""How far each DHR 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/dhr/sens_dhr_2226.py <scratch-out>

The adjusted figures the variants use are each release's own (retro/README.md, "DHR 2022-2026"; the fact sheet quotes them in the
guides' adj_row and the one-off tests).
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_dhr as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("DHR"), load_series("^GSPC")
dates = weekly_dates("2022-01-01", "2026-12-18", sorted(raw), facts0["prints"])
assert len(dates) == 259, len(dates)
tax = T.load_taxonomy()


def variant_module(*pairs, every=()):
    """A copy of build_dhr with lines of its source replaced (the module on disk is untouched); `every` replaces each occurrence."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in pairs:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    for old, new in every:
        assert old in src, old
        src = src.replace(old, new)
    m = types.ModuleType("build_dhr_variant")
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
json.dump(base, open(os.path.join(OUT, "main_dhr_2226.json"), "w"), indent=0)
V = {}
# 1. the adjusted-only EPS ranges (amortization out) as the guides
f = copy.deepcopy(facts0)
for g in f["adj_only_guides"]:
    f["guides"].append({"fy": g["fy"], "published": g["published"], "source": g["source"], "doc": g["doc"], "quote": g["quote"],
                        "eps_guide": g["adj_range"], "basis": "adjusted", "q_eps_note": "sensitivity", "note": "sensitivity"})
f["guides"].sort(key=lambda g: g["published"])
V["the adjusted-only ranges (amortization out) as the guides"] = (f, engine0, B)
# 2. those guides and the company's adjusted EPS in the history and the Q4 full years (each release's own figures: FY21 $10.05, FY22
# $10.95, then $9.71 without Veralto, FY23 $7.58, FY24 $7.48, FY25 $7.80; the earlier years stay GAAP)
f = copy.deepcopy(f)
ADJ = {"2021": 10.05, "2022": 10.95, "2023": 7.58, "2024": 7.48, "2025": 7.80}
for v in f["history_vintages"]:
    if v["published"] >= "2022-01-01":
        for y in ADJ:
            if y in v["eps_normalized"] and not (y == "2021" and v["published"] >= "2024-02-22"):
                v["eps_normalized"][y] = ADJ[y]
        if v["published"] >= "2024-02-22" and "2022" in v["eps_normalized"]:
            v["eps_normalized"]["2022"] = 9.71
for p in f["prints"]:
    a_ = p.get("fy_actual")
    if a_ and p["published"] >= "2022-01-01":
        a_["eps_normalized"] = ADJ[str(a_["fy"])]
        if a_["restates"]:
            a_["restates"] = {"2022": 9.71}
V["the adjusted EPS (amortization out) as history and guides from 2021"] = (f, engine0, B)
# 3. the Veralto distribution read as a split (per-share facts published before 2023-10-02 divided by 1.128)
f = copy.deepcopy(facts0)
f["distributions"] = [x for x in f["distributions"] if x["effective"] != "2023-10-02"]
f["splits"].append({"effective": "2023-10-02", "ratio": 1.128, "source": "DH120"})
V["the Veralto distribution read as a split"] = (f, engine0, B)
# 4. base business core growth (COVID-19 related revenue out) as the prints' core growth, Q4 2021 to Q4 2023 (each release's own row)
BB = {"Q4 2021": 10.0, "Q1 2022": 8.0, "Q2 2022": 8.0, "Q3 2022": 8.5, "Q4 2022": 7.5, "Q1 2023": 6.0, "Q2 2023": 2.0, "Q3 2023": -3.0,
      "Q4 2023": -4.5}
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["quarter"] in BB and p["published"] >= "2022-01-01":
        p["organic_pct"] = p["raw"]["core_stated"] = BB[p["quarter"]]
V["base business core growth as the prints' core growth (2021-2023)"] = (f, engine0, B)
# 5. no quarter core growth guide in 2022-2026
f = copy.deepcopy(facts0)
f["q_rev_guides"] = [g for g in f["q_rev_guides"] if g["published"] < "2022-01-01"]
V["no quarter core growth guide"] = (f, engine0, B)
# 6. no fiscal-year core growth guide for 2025-2026
f = copy.deepcopy(facts0)
f["rev_guides"] = [g for g in f["rev_guides"] if g["fy"] < 2025]
V["no FY2025 or FY2026 core growth guide"] = (f, engine0, B)
# 7. the Q3 2025 'low-single digits' read as ending the FY2025 point (BASE the latest quarter from 2025-10-21)
f = copy.deepcopy(facts0)
f["withdrawals"].append({"fy": 2025, "published": "2025-10-21", "source": "DH133", "quote": "low-single digits", "note": "sensitivity"})
V["the FY2025 core point ended by the Q3 2025 words"] = (f, engine0, B)
# 9. no net buyback term
e4 = engine0.replace("BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0",
                     "BUYBACK           = 0.0")
assert e4 != engine0
V["no net buyback term"] = (facts0, e4, B)
# 10. a five-year P/E window
mod5 = variant_module(('    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]\n',
                       '    window = [d for d in days if d > minus_years(as_of, 5) and (not h["pe_window_start"] or d >= h["pe_window_start"])]\n'))
V["a five-year P/E window"] = (facts0, engine0, mod5)
# 11. BASE on reported sales growth (the latest quarter's) where no guide is read
mod6 = variant_module(('    fwd = [latest["organic_pct"]] * 2\n', '    fwd = [latest["sales_pct"]] * 2\n'))
V["BASE on the latest quarter's reported sales growth"] = (facts0, engine0, mod6)
# 12./13. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-2.0", "-44.0", "-16.0", "-290.0", "-220.0")), ("XBULL", ("9.0", "39.0", "30.0", "210.0", "190.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["organic_pct"])', '_f(LATEST["eps_pct"])', '_f(LATEST["sales_pct"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else _f(LATEST["opm_bp"])',
                         '_f(LATEST["nm_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
