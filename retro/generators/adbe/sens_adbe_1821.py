#!/usr/bin/env python3
"""How far each ADBE 2018-2021 judgement call moves the classes: rebuild the 209 built dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/adbe/sens_adbe_1821.py <scratch-out>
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
dates = sorted(d for d in os.listdir(B.OUT) if "2018-01-01" <= d <= "2021-12-31")
assert len(dates) == 209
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
json.dump(base, open(os.path.join(OUT, "main_adbe_1821.json"), "w"), indent=0)
NEW = lambda g: g["published"] >= "2018-01-01"
V = {}
# 1. FY2020 at a figure without the intra-entity IP transfers' $1,360 million of tax benefits (net income $3,900M over 485M diluted shares:
#    a derived figure no filing prints), in the Q4 FY20 print's year and the FY2020 vintage
f = copy.deepcopy(facts0)
x = round((5260 - 1360) / 485, 2)
for p in f["prints"]:
    if p.get("fy_actual", {}).get("fy") == 2020:
        p["fy_actual"]["eps_normalized"] = x
for v in f["history_vintages"]:
    if "2020" in v["eps_normalized"]:
        v["eps_normalized"]["2020"] = x
V[f"FY2020 without the IP-transfer tax benefits (a derived ${x:.2f})"] = (f, engine0, B)
# 2. every fiscal-year EPS target of the range unused: the last full year's EPS
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if NEW(g):
        g.pop("eps_guide", None)
V["no fiscal-year EPS target (the FY2019-FY2022 points unused)"] = (f, engine0, B)
# 3. the company's non-GAAP EPS targets as the fiscal-year EPS (the CRM rule says GAAP)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if NEW(g) and g.get("eps_non_gaap"):
        y = float(re.search(r"\$(\d+\.\d+)", g["eps_non_gaap"]).group(1))
        g["eps_guide"] = [y, y]
V["the non-GAAP EPS targets as the fiscal-year EPS"] = (f, engine0, B)
# 4. the FY2020 withdrawal unread (FY2020's ~$7.40 standing to the Q4 FY20 print)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    g.pop("withdrawn", None)
V["the FY2020 withdrawal unread"] = (f, engine0, B)
# 5. no next-quarter revenue target (BASE on the latest quarter's revenue growth)
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if not (NEW(g) and g.get("level_stated"))]
V["no next-quarter revenue target (BASE on the latest quarter's growth)"] = (f, engine0, B)
# 6. the 2018 unfiled-target weeks at 0% BASE instead of the latest quarter's growth
V["the unfiled-target weeks at 0% BASE"] = (facts0, engine0, variant_module(
    ('        fwd = [latest["sales_pct"]] * 2\n',
     '        fwd = [0.0, 0.0] if [g for g in facts["guides"] if g["published"] <= as_of and g.get("quarter") == next_q\n'
     '                             and g.get("outlook_elsewhere")] else [latest["sales_pct"]] * 2\n')))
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
