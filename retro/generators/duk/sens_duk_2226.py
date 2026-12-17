#!/usr/bin/env python3
"""How far each DUK 2022-2026 judgement call moves the classes: rebuild the 258 dates of 2022-2026 with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/duk/sens_duk_2226.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_duk as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = (open(B.ENGINE, encoding="utf-8").read(), open(B.ENGINE2, encoding="utf-8").read())
raw, spx = load_series("DUK"), load_series("^GSPC")
dates = weekly_dates("2022-01-03", "2026-12-11", sorted(raw), facts0["prints"])
assert len(dates) == 258
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_duk with one passage of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_duk_variant")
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



NOCHECK = ("    for p in [p for p in facts[\"prints\"] if p[\"published\"] <= as_of]:      # each print as published must match its raw figures\n"
           "        check_print(p)\n")
base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers, flush=True)
json.dump(base, open(os.path.join(OUT, "main.json"), "w"), indent=0)
V = {}
V["a five-year P/E window"] = (facts0, engine0, variant_module(
    '    window = [d for d in days if d > minus_years(as_of, 10) and (not pe_start or d >= pe_start)]',
    '    window = [d for d in days if d > minus_years(as_of, 5) and (not pe_start or d >= pe_start)]'))
# the 10-Ks' GAAP continuing EPS by vintage (each statement's three years; 2017-2018 the earlier 10-Ks'), and each Q4 release's continuing
# EPS for its year (reported less discontinued operations, from its year table)
GAAP_V = {"2022-02-24": {"2017": 4.37, "2018": 3.73, "2019": 5.07, "2020": 1.71, "2021": 4.93},
          "2023-02-27": {"2017": 4.37, "2018": 3.73, "2019": 5.07, "2020": 1.33, "2021": 4.68, "2022": 4.74},
          "2024-02-23": {"2017": 4.37, "2018": 3.73, "2019": 5.07, "2020": 1.33, "2021": 4.68, "2022": 4.74, "2023": 5.35},
          "2025-02-27": {"2017": 4.37, "2018": 3.73, "2019": 5.07, "2020": 1.33, "2021": 4.68, "2022": 4.74, "2023": 5.35, "2024": 5.70},
          "2026-02-26": {"2017": 4.37, "2018": 3.73, "2019": 5.07, "2020": 1.33, "2021": 4.68, "2022": 4.74, "2023": 5.35, "2024": 5.70,
                         "2025": 6.31}}
GAAP_Q4 = {2021: (4.93, {}), 2022: (4.90, {"2021": 4.68}), 2023: (5.35, {}), 2024: (5.70, {}), 2025: (6.31, {})}


def gaap_history(f):
    for v in f["history_vintages"]:
        if v["published"] in GAAP_V:
            for y, x in GAAP_V[v["published"]].items():
                if y in v["eps_normalized"]:
                    v["eps_normalized"][y] = x
    for p in f["prints"]:
        if p.get("fy_actual") and p["fy"] in GAAP_Q4 and p["published"] >= "2022-01-01":
            p["fy_actual"]["eps_normalized"], rs = GAAP_Q4[p["fy"]]
            p["fy_actual"]["restates"] = {"eps": rs} if rs else {}


def reported_prints(f):
    for p in f["prints"]:
        if p["published"] >= "2022-01-01" and p.get("op_measure") == "special items":
            p["eps_q"], p["eps_q_prior"] = p["eps_gaap"], p["eps_gaap_prior"]
            p["eps_pct"] = B.eps_growth(p["eps_q_prior"], p["eps_q"])


def guides_display(f):
    seen = set()
    for g in f["guides"]:
        if g["published"] >= "2022-01-01":
            g.pop("measure_note", None)
            if g["fy"] not in seen:
                seen.add(g["fy"])
                f["basis_statements"].append({"fy": g["fy"], "published": g["published"], "source": g["source"], "quote": "",
                                              "note": "sensitivity: display only"})


f = copy.deepcopy(facts0); gaap_history(f); reported_prints(f); guides_display(f)
V["GAAP throughout (history from 2021, Q4 years, prints; every guide display only; FY2020 kept at GAAP)"] = (f, engine0, variant_module(NOCHECK, ""))
f = copy.deepcopy(facts0); gaap_history(f)
V["GAAP history from 2021 only (prints adjusted, guides used)"] = (f, engine0, variant_module(NOCHECK, ""))
f = copy.deepcopy(facts0); reported_prints(f)
V["the prints at reported EPS (history adjusted, guides used)"] = (f, engine0, variant_module(NOCHECK, ""))
f = copy.deepcopy(facts0); guides_display(f)
V["every 2022-2026 guide display only (history adjusted)"] = (f, engine0, B)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p.get("fy_actual") and p["fy_actual"].get("restates") and p["published"] >= "2022-01-01":
        p["fy_actual"]["restates"] = {}
for v in f["history_vintages"]:
    if v["published"] >= "2023-01-01" and "2021" in v["eps_normalized"]:
        v["eps_normalized"]["2021"] = 5.24
V["FY2021 kept at the Q4 2021 release's $5.24 (no Commercial Renewables restatement)"] = (f, engine0, B)
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if not (g["fy"] == 2022 and g["published"] == "2022-11-04")]
V["the Q3 2022 release's FY2022 range without Commercial Renewables unused (the $5.30-5.60 range stands)"] = (f, engine0, B)
for lab, vals in (("BEAR", ("-8.0", "-6.0", "-14.0", "-24.0", "-920.0")), ("XBULL", ("21.0", "3.0", "55.0", "44.0", "560.0"))):
    es = []
    for e in engine0:
        i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
        blk = e[i0:i1]
        for key, val in zip(('float(LATEST["usfeg_pct"])', 'float(LATEST["gwh_pct"])', 'float(LATEST["sales_pct"])', 'float(LATEST["eps_pct"])'), vals):
            assert key in blk
            blk = blk.replace(key, val)
        k = 'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["margin_bp"])'
        assert k in blk
        blk = blk.replace(k, vals[4])
        es.append(e[:i0] + blk + e[i1:])
    V[f"every data signal at its {lab} value"] = (facts0, tuple(es), B)
for name, (f, e, m) in list(V.items())[int(os.environ.get("SENS_SKIP", "0")):]:
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
