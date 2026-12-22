#!/usr/bin/env python3
"""How far each MMM 2022-2026 judgement call moves the classes: rebuild the 256 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/mmm/sens_mmm_2226.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_mmm as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
engine20 = open(B.ENGINE2, encoding="utf-8").read()
raw, spx = load_series("MMM"), load_series("^GSPC")
dates = weekly_dates("2022-01-01", "2026-11-27", sorted(raw), facts0["prints"])
assert len(dates) == 256
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_mmm with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_mmm_variant")
    m.__file__ = B.__file__
    exec(compile(src.replace(old, new), B.__file__, "exec"), m.__dict__)
    return m


def classify_all(facts, engines, tag, mod=B):
    out = os.path.join(OUT, tag)
    shutil.rmtree(out, ignore_errors=True)
    res = {}
    for d in dates:
        with contextlib.redirect_stdout(io.StringIO()):
            mod.build(d, facts, raw, spx, engines[0], out, engines[1])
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


def guides_where(f, doc, fy):
    gs = [g for g in f["guides"] if g["doc"] == doc and g["fy"] == fy]
    assert len(gs) == 1, (doc, fy)
    return gs[0]


E = (engine0, engine20)
base = classify_all(facts0, E, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers, flush=True)
for y in ("2022", "2023", "2024", "2025", "2026"):
    c = {}
    for d in dates:
        if d.startswith(y):
            c[base[d][0]] = c.get(base[d][0], 0) + 1
    print(f"  {y}: {c}")
json.dump(base, open(os.path.join(OUT, "main_mmm_2226.json"), "w"), indent=0)
V = {}
NEW = lambda x: x["published"] >= "2022-01-01"
# the company's adjusted EPS (each year's latest print of it: 2019-2021 on the updated basis of the 8-K of 2022-04-26, FY2022 $10.10, FY2023
# $9.24, FY2024 $7.30, FY2025 $8.06; no restatement of 2022-2023 to continuing operations is printed on that basis) and its EPS guides
ADJ = {"2019": 8.90, "2020": 9.29, "2021": 10.73, "2022": 10.10, "2023": 9.24, "2024": 7.30, "2025": 8.06}
ADJG = {("Q1 2022 release", 2022): [10.75, 11.25], ("Q2 2022 release", 2022): [10.30, 10.80], ("Q3 2022 release", 2022): [10.10, 10.35],
        ("Q4 2022 release", 2023): [8.50, 9.00], ("Q1 2023 release", 2023): [8.50, 9.00], ("Q2 2023 release", 2023): [8.60, 9.10],
        ("Q3 2023 release", 2023): [8.95, 9.15], ("Q4 2023 release", 2024): [9.35, 9.75], ("Q1 2024 release", 2024): [6.80, 7.30],
        ("Q2 2024 release", 2024): [7.00, 7.30], ("Q3 2024 release", 2024): [7.20, 7.30], ("Q4 2024 release", 2025): [7.60, 7.90],
        ("Q1 2025 release", 2025): [7.60, 7.90], ("Q2 2025 release", 2025): [7.75, 8.00], ("Q3 2025 release", 2025): [7.95, 8.05],
        ("Q4 2025 release", 2026): [8.50, 8.70], ("Q1 2026 release", 2026): [8.50, 8.70], ("Q2 2026 release", 2026): [8.80, 8.95],
        ("Q3 2026 release", 2026): [9.10, 9.15]}


def adj_guides(f):
    for (doc, fy), r in ADJG.items():
        guides_where(f, doc, fy)["eps_guide"] = r
        guides_where(f, doc, fy).setdefault("eps_guide_note", "adjusted (sensitivity)")


f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if NEW(v):
        for y, e in ADJ.items():
            if y in v["eps_normalized"] or y in v["eps_excluded"]:
                v["eps_normalized"][y] = e
                v["eps_excluded"].pop(y, None)
for p in f["prints"]:
    a_ = p.get("fy_actual")
    if NEW(p) and a_:
        a_["eps_normalized"] = ADJ[str(a_["fy"])]
        a_.pop("eps_excluded", None)
        if "prior_eps" in a_:
            a_["prior_eps"].update(eps=ADJ["2020"])
adj_guides(f)
V["the company's adjusted EPS (history and guides; prints as reported)"] = (f, E, B)
f = copy.deepcopy(facts0)
adj_guides(f)
V["the company's adjusted EPS guides only (history GAAP)"] = (f, E, B)
# FY2022 excluded on the continuing basis by the mirror test on its divestiture gain alone ($4.71 against $7.07 - $4.71)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if v["published"] >= "2025-01-01" and "2022" in v["eps_normalized"]:
        v["eps_excluded"]["2022"] = "FY22 excluded (sensitivity)"
        del v["eps_normalized"]["2022"]
V["FY2022 excluded from the FY2024 10-K (the Food Safety gain alone, mirror test)"] = (f, E, B)
# FY2022 kept with Health Care ($10.18) after the FY2024 10-K (no continuing-operations restatement)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if v["published"] >= "2025-01-01":
        v["eps_normalized"]["2022"] = 10.18
V["FY2022 kept at $10.18 with Health Care after the FY2024 10-K"] = (f, E, B)
# the continuing-operations figures from the spin date (FY2022 $7.07, revenue 2022-2023 without Health Care, from 2024-04-01)
f = copy.deepcopy(facts0)
v = copy.deepcopy([x for x in f["history_vintages"] if x["published"] == "2024-02-07"][0])
v["published"] = "2024-04-01"
v["eps_normalized"]["2022"] = 7.07
v["revenue_usd_b"].update({"2022": 26.161, "2023": 24.61})
f["history_vintages"].append(v)
f["history_vintages"].sort(key=lambda x: x["published"])
V["the continuing-operations restatement from the spin date (2024-04-01)"] = (f, E, B)
# no adjusted organic sales guide (FY2023 on: BASE on the latest quarter's local-currency sales)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g["fy"] >= 2023:
        g.pop("rev_guide_lc", None)
V["no adjusted organic sales guide (FY2023-FY2026)"] = (f, E, B)
# the Q2 2022 GAAP range ends with the Q3 2022 release's 'no GAAP measures' (FY21's $10.12 stands from 2022-10-25)
f = copy.deepcopy(facts0)
g3 = guides_where(f, "Q3 2022 release", 2022)
f["guides"].append({"fy": 2022, "published": g3["published"], "source": g3["source"], "doc": "sens", "quote": "sens",
                    "withdrawn": "sens"})
g3["published"] = g3["published"] + "~"
f["guides"].sort(key=lambda g: g["published"])
V["the Q2 2022 GAAP range ended by the Q3 2022 release"] = (f, E, B)
# the post-spin dividend from the 10-K only (no Q2 2024 10-Q: $1.51 a quarter to the FY2024 10-K)
f = copy.deepcopy(facts0)
f["dividends"] = [d for d in f["dividends"] if not NEW(d)]
V["no dividend from the Q2 2024 10-Q"] = (f, E, B)
# a five-year P/E window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]\n',
                     '    window = [d for d in days if d > minus_years(as_of, 5) and (not h["pe_window_start"] or d >= h["pe_window_start"])]\n')
V["a five-year P/E window"] = (facts0, E, mod)
# every data signal at its BEAR or XBULL value (both engines)
for lab, vals in (("BEAR", ("-7.0", "-24.0", "-14.0", "-300.0", "-3.0")), ("XBULL", ("11.0", "24.0", "12.0", "260.0", "1.0"))):
    es = []
    for e in (engine0, engine20):
        i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
        blk = e[i0:i1]
        for key, val in zip(('_f(LATEST["lc_pct"])', '_f(LATEST["eps_pct"])', '_f(LATEST["sales_pct"])',
                             'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else _f(LATEST["op_margin_bp"])',
                             '_f(LATEST["price_pct"])'), vals):
            assert key in blk, key
            blk = blk.replace(key, val)
        es.append(e[:i0] + blk + e[i1:])
    V[f"every data signal at its {lab} value"] = (facts0, tuple(es), B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
