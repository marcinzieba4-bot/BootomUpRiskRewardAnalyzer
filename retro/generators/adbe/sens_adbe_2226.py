#!/usr/bin/env python3
"""How far each ADBE 2022-2026 judgement call moves the classes: rebuild the 256 built dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/adbe/sens_adbe_2226.py <scratch-out>
"""
import contextlib, copy, io, json, os, re, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_adbe as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("ADBE"), load_series("^GSPC")
dates = sorted(d for d in os.listdir(B.OUT) if "2022-01-01" <= d <= "2026-11-27")
assert len(dates) == 256
tax = T.load_taxonomy()
SRC = open(B.__file__, encoding="utf-8").read()


def variant_module(*pairs):
    """A copy of build_adbe with passages of its source replaced (the module on disk is untouched)."""
    src = SRC
    for old, new in pairs:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_adbe_variant")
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
by_year = {}
for d in dates:
    by_year.setdefault(d[:4], {}).setdefault(base[d][0], 0)
    by_year[d[:4]][base[d][0]] += 1
print("by year:", by_year, flush=True)
json.dump(base, open(os.path.join(OUT, "main_adbe_2226.json"), "w"), indent=0)
NEW = lambda g: g["published"] >= "2022-01-01"
V = {}
# 1. the FY2024 targets of the Q4 FY23 release (given before the Figma termination fee) less the fee per share from the Q1 FY24 print, which
#    books it, to the Q2 FY24 update (a derived range no filing prints: $1,000M over the ~453M shares the Q2 FY24 targets assume)
f = copy.deepcopy(facts0)
fee = round(1000 / 453, 2)
g0 = next(g for g in f["guides"] if g["doc"] == "Q4 FY23 release")
gq = next(g for g in f["guides"] if g["doc"] == "Q1 FY24 release")
gq["eps_guide"] = [round(x - fee, 2) for x in g0["eps_guide"]]
gq.update(eps_quote=g0["eps_quote"], eps_guide_note="derived", eps_non_gaap=g0["eps_non_gaap"])
V[f"the FY2024 targets less the termination fee from the Q1 FY24 print (${gq['eps_guide'][0]:.2f}-{gq['eps_guide'][1]:.2f})"] = (f, engine0, B)
# 2. FY2024 at a figure without the $1,000M termination fee (net income $6,560M over 450M diluted shares, a derived figure)
f = copy.deepcopy(facts0)
x = round((5560 + 1000) / 450, 2)
for p in f["prints"]:
    if p.get("fy_actual", {}).get("fy") == 2024:
        p["fy_actual"]["eps_normalized"] = x
for v in f["history_vintages"]:
    if "2024" in v["eps_normalized"]:
        v["eps_normalized"]["2024"] = x
V[f"FY2024 without the termination fee (a derived ${x:.2f})"] = (f, engine0, B)
# 3. no guided margin step (the GAAP operating margins of the targets' reconciliations unused)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if NEW(g):
        g.pop("op_margin_guide_pct", None)
        g.pop("margin_row", None)
V["no guided margin step (the reconciliations' GAAP operating margins unused)"] = (f, engine0, B)
# 4. GENAI off the watch list (no company-acknowledged event)
f = copy.deepcopy(facts0)
f["events"] = []
aw = next(v["ai_words"] for v in f["history_vintages"] if v.get("ai_words") and v["fy_label"] == "FY22")
for v in f["history_vintages"]:      # the later vintages name AI competitors; with no event the "why" quotes the FY2022 10-K's AI words
    if NEW(v) and not v.get("ai_words"):
        v["ai_words"] = aw
V["GENAI off the watch list (no event)"] = (f, engine0, B)
# 5. every fiscal-year EPS target of the range unused: the last full year's EPS
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if NEW(g):
        g.pop("eps_guide", None)
V["no fiscal-year EPS target (the FY2022-FY2026 targets unused)"] = (f, engine0, B)
# 5b. the company's non-GAAP EPS targets as the fiscal-year EPS (the CRM rule says GAAP)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if NEW(g) and g.get("eps_non_gaap") and g.get("eps_guide"):
        ys = [float(v) for v in re.findall(r"\$(\d+\.\d+)", g["eps_non_gaap"])]
        g["eps_guide"] = [ys[0], ys[-1]]
V["the non-GAAP EPS targets as the fiscal-year EPS"] = (f, engine0, B)
# 6. no next-quarter revenue target (BASE on the latest quarter's revenue growth)
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if not (NEW(g) and g.get("level_stated"))]
V["no next-quarter revenue target (BASE on the latest quarter's growth)"] = (f, engine0, B)
# 7. a five-year P/E window
V["a five-year P/E window"] = (facts0, engine0, variant_module(
    ("    window = [d for d in days if d > minus_years(as_of, 10)]\n",
     "    window = [d for d in days if d > minus_years(as_of, 5)]\n")))
# 8./9. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-25.0", "-49.0", "-1240.0", "29.0", "-3440.0")), ("XBULL", ("31.0", "141.0", "410.0", "-12.0", "1160.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('float(LATEST["sales_pct"])', 'float(LATEST["deferred_pct"])', 'float(LATEST["gross_margin_bp"])',
                         'float(LATEST["opex_gap_pp"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
