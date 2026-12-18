#!/usr/bin/env python3
"""How far each IBE 2022-2026 judgement call moves the classes: rebuild the 258 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/ibe/sens_ibe_2226.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_ibe as B  # noqa: E402
import retro_tool as T  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
dates = B.weekly_dates("2022-01-03", "2026-12-11", sorted(B.trading_days(B.SYMBOL)), facts0["prints"])
assert len(dates) == 258
tax = T.load_taxonomy()


def variant_module(pairs):
    """A copy of build_ibe with lines of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in pairs:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_ibe_variant")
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
print("main:", cnt, tiers, flush=True)
V = []


def np_guide(f, fy, sid, kind, shares_src, **kw):
    """A control guide in the fact sheet's own kinds, over the share count of a Q4 print's year-end shares (or the 9M 2024 report's)."""
    g = {"fy": fy, "published": f["sources"][sid]["published"], "source": sid, "doc": "control", "kind": kind, "quote": "control",
         "note": "control", **kw}
    f["eps_guides"].append(g)
    f["eps_guides"].sort(key=lambda g: g["published"])


# (1) the 2023 range excluding the Spanish levy (8%-10%) as a field: its midpoint on FY2022's net profit over the Q4 2022 report's shares
f = copy.deepcopy(facts0)
f["eps_guides"] = [g for g in f["eps_guides"] if g["source"] != "IB132"]
np_guide(f, 2023, "IB132", "np_growth_range", "IB131", low_pct=8.0, high_pct=10.0, base_np_m=4338.6, base_source="IB131",
         shares_m=6362.094, shares_source="IB131")
V.append(("the 2023 range excluding the levy (8-10%) as a field", f, engine0, B))
# (2) the 2024 words do not end the 5-7% range (it stands to the 9M 2024 presentation)
f = copy.deepcopy(facts0)
f["eps_guides"] = [g for g in f["eps_guides"] if g["source"] not in ("IB143", "IB145")]
V.append(("the 2024 words keep the 5-7% range", f, engine0, B))
# (3) asset-rotation gains read as one-offs: the 9M 2024 '~5.500 M Eur' excluding them is a net profit point over the 9M 2024 report's
#     shares (the 2025-2026 adjusted guides still remove the UK capital allowances and are bounds: no field either way)
f = copy.deepcopy(facts0)
f["eps_guides"] = [g for g in f["eps_guides"] if g["source"] != "IB147"]
np_guide(f, 2024, "IB147", "np_point", "IB146", np_m=5500.0, shares_m=6364.251, shares_source="IB146")
V.append(("the asset-rotation gains as one-offs (the 9M 2024 ~5.500 a point)", f, engine0, B))
# (4) the words read as growth points on the last full year's reported net profit over the Q4 report's shares: 2023 mid single-digit 5%,
#     high single digit 8%, doble dígito 10%; 2024 high single digit 8%, doble dígito 10%
f = copy.deepcopy(facts0)
W = [(2023, "IB132", 5.0, 4338.6, "IB131", 6362.094), (2023, "IB136", 8.0, 4338.6, "IB131", 6362.094), (2023, "IB138", 10.0, 4338.6, "IB131", 6362.094),
     (2024, "IB143", 8.0, 4802.8, "IB139", 6350.278), (2024, "IB145", 10.0, 4802.8, "IB139", 6350.278)]
f["eps_guides"] = [g for g in f["eps_guides"] if g["source"] not in {w[1] for w in W}]
for fy, sid, pct, base_np, bsrc, sh in W:
    np_guide(f, fy, sid, "np_growth_point", bsrc, growth_pct=pct, base_np_m=base_np, base_source=bsrc, shares_m=sh, shares_source=bsrc)
V.append(("the 2023-2024 words as growth points (5/8/10%, 8/10%)", f, engine0, B))
f = copy.deepcopy(facts0)                       # (5) the 2022 range unused
f["eps_guides"] = [g for g in f["eps_guides"] if g["source"] != "IB126"]
V.append(("the 2022 net profit range unused", f, engine0, B))
f = copy.deepcopy(facts0)                       # (6) the Q4 reports' full years unused (the year waits for the accounts)
for p in f["prints"]:
    if p["fy"] >= 2021 and p.get("fy_actual"):
        del p["fy_actual"]
        p["fy_eps_later"] = "control: the year waits for the accounts"
V.append(("the Q4 reports' years unused until the accounts", f, engine0, B))
f = copy.deepcopy(facts0)                       # (7) FY2024 kept at the FY2024 accounts' 0.840 in the FY2025 vintage (Mexico in)
for v in f["history_vintages"]:
    if v["source"] == "IB158":
        v["eps_normalized"]["2024"] = 0.84
V.append(("FY2024 at 0.840 after the Mexico restatement", f, engine0, B))
f = copy.deepcopy(facts0)                       # (8) the 2026 prints' net profit from continuing operations (Mexico out)
CONT = {"1T26": (1727.7, 1926.7), "1S26": (3406.9, 3726.4), "9M26": (4927.7, 5438.7)}
src_of = {"IB159": "1T26", "IB161": "1S26", "IB163": "9M26"}
for p in f["prints"]:
    if p["source"] in src_of:
        p["ytd"]["np"] = list(CONT[src_of[p["source"]]])
        if "ytd_prev" in p and p["ytd_prev"]["source"] in src_of:
            p["ytd_prev"]["np"] = list(CONT[src_of[p["ytd_prev"]["source"]]])
        r = p["raw"]
        prev = p["ytd_prev"]["np"] if "ytd_prev" in p else [0, 0]
        r["np_m"], r["np_prior_m"] = round(p["ytd"]["np"][0] - prev[0], 1), round(p["ytd"]["np"][1] - prev[1], 1)
        p["np_pct"] = B.g1(r["np_prior_m"], r["np_m"])
V.append(("the 2026 prints' net profit from continuing operations", f, engine0, B))
eng = engine0.replace("BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0",
                      "BUYBACK           = 0.0")
assert eng != engine0
V.append(("no net share change in BASE", facts0, eng, B))
V.append(("a five-year P/E window", facts0, engine0,
          variant_module([("window = [d for d in days if d > minus_years(as_of, 10) and d >= first_day]",
                           "window = [d for d in days if d > minus_years(as_of, 5) and d >= first_day]")])))
for lab, vals in (("BEAR", ("-26.0", "7.0", "-770.0", "-720.0", "13.0")), ("XBULL", ("35.0", "17.0", "480.0", "500.0", "20.0"))):
    e = engine0                                  # every data signal at its BEAR or XBULL value
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["sales_pct"])', '_f(LATEST["gm_pct"])', '_f(LATEST["opm_bp"])', '_f(LATEST["ptm_bp"])',
                         '_f(LATEST["np_pct"])'), vals):
        assert key in blk
        blk = blk.replace(key, val)
    V.append((f"every data signal at its {lab} value", facts0, e[:i0] + blk + e[i1:], B))
for name, f, eng, mod in V:
    n, t, mv, span = diff(base, classify_all(f, eng, name[:20].replace(" ", "_").replace("'", "").replace("(", ""), mod))
    print(f"{name}: {n} classes, {t} tiers move {mv} {span or ''}", flush=True)
