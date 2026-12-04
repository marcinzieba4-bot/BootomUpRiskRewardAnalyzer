#!/usr/bin/env python3
"""How far each ETR 2022-2026 judgement call moves the classes: rebuild the 256 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/etr/sens_etr_2226.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_etr as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("ETR"), load_series("^GSPC")
dates = weekly_dates("2022-01-01", "2026-11-27", sorted(raw), facts0["prints"])
assert len(dates) == 256
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_etr with one passage of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_etr_variant")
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


NOCHECK = ("    for p in public:                               # a print public on AS_OF must match its raw figures\n"
           "        check_print(p)\n")
base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers, flush=True)
json.dump(base, open(os.path.join(OUT, "main.json"), "w"), indent=0)
V = {}
NEW = lambda x: x["published"] >= "2022-01-01"          # the facts of this batch
SPLIT = "2024-12-13"
# per-share figures on each fact's own basis (a fact published from the split day is post-split)
on_own = lambda x, pub: x / 2 if pub >= SPLIT else x


def set_year(f, y, val):
    """Year y's EPS at `val` (pre-split dollars) in every vintage and Q4 print of the batch, each on the basis of its own publication
    (the builder's on_basis halves what was published before the split)."""
    for v in f["history_vintages"]:
        if NEW(v) and y in v["eps_normalized"]:
            v["eps_normalized"][y] = on_own(val, v["eps_published"][y])
    for p in f["prints"]:
        if NEW(p) and p.get("fy_actual") and str(p["fy_actual"]["fy"]) == y:
            p["fy_actual"]["eps_normalized"] = on_own(val, p["published"])


# 1. the deciding call read the other way: 2021 and 2022 at the company's adjusted EPS ($6.02, $6.42: the EWC business out) and the 2022
#    adjusted guides as the year's field
f = copy.deepcopy(facts0)
set_year(f, "2021", 6.02)
set_year(f, "2022", 6.42)
for g in f["guides"]:
    if NEW(g):
        g.pop("unused", None)
V["2021-2022 at the adjusted EPS (the EWC business out) and the 2022 adjusted guides as fields"] = (f, engine0, B)
# 2. the other way from 2023: GAAP every year (2023 $11.10, 2024 $4.90 pre-split, 2025 $7.82 pre-split) and the adjusted guides unused
f = copy.deepcopy(facts0)
set_year(f, "2023", 11.10)
set_year(f, "2024", 4.90)   # $2.45 after the split
set_year(f, "2025", 7.82)   # $3.91 after the split
for g in f["guides"]:
    if NEW(g):
        g["unused"] = "sensitivity: the adjusted range read as unused"
V["GAAP from 2023 too (2023 $11.10, 2024 $2.45, 2025 $3.91) and every adjusted guide unused"] = (f, engine0, B)
# 3. no EPS guide (the last full year's EPS on every date)
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if not NEW(g)]
V["no EPS guide (the last full year's EPS on every date)"] = (f, engine0, B)
# 4. the 2023 prints at the adjusted EPS of both quarters (their year-ago quarters' EWC adjustment read as the year-ago one-off)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["quarter"].endswith("2023") and p["eps_basis"] == "as-reported":
        p["eps_q"], p["eps_q_prior"] = p["eps_op"], p["eps_op_prior"]
        p["eps_pct"] = round(round((p["eps_q"] / p["eps_q_prior"] - 1) * 100, 2), 1)
V["the 2023 prints at the adjusted EPS of both quarters"] = (f, engine0, variant_module(NOCHECK, ""))
# 5. the margin change at 0bp in the quarters with adjustments over $0.40 a share in either column
f = copy.deepcopy(facts0)
big = [p["quarter"] for p in f["prints"] if NEW(p) and any(abs(a) > 0.40 or abs(b) > 0.40 for _, a, b in p["special_items"])]
for p in f["prints"]:
    if NEW(p) and p["quarter"] in big:
        p["margin_bp"] = 0.0
V[f"the margin change at 0bp in the quarters with large items ({', '.join(big)})"] = (f, engine0, variant_module(NOCHECK, ""))
# 6./7. every data signal but the merchant price (n/r from Q3 2022, BASE) at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-15.0", "-55.0", "-67.0", "-1270.0")), ("XBULL", ("3.0", "33.0", "44.0", "240.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('float(LATEST["kwh_pct"])', 'float(LATEST["sales_pct"])', 'float(LATEST["eps_pct"])'), vals):
        assert key in blk
        blk = blk.replace(key, val)
    k = 'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["margin_bp"])'
    assert k in blk
    blk = blk.replace(k, vals[3])
    V[f"every data signal but the merchant price at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
# 8. a five-year P/E window
V["a five-year P/E window"] = (facts0, engine0, variant_module(
    "    window = [d for d in days if d > minus_years(as_of, 10) and (not pe_start or d >= pe_start)]",
    "    window = [d for d in days if d > minus_years(as_of, 5) and (not pe_start or d >= pe_start)]"))
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
