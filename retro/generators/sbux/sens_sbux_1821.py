#!/usr/bin/env python3
"""How far each SBUX 2018-2021 judgement call moves the classes: rebuild the 209 built dates of 2018-2021 with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/sbux/sens_sbux_1821.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_sbux as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("SBUX"), load_series("^GSPC")
dates = sorted(d for d in os.listdir(B.OUT) if "2018-01-01" <= d <= "2021-12-31")
assert len(dates) == 209
tax = T.load_taxonomy()
SRC = open(B.__file__, encoding="utf-8").read()


def variant_module(*pairs):
    """A copy of build_sbux with passages of its source replaced (the module on disk is untouched)."""
    src = SRC
    for old, new in pairs:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_sbux_variant")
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


def guide_at(f, pub, fy):
    return next(g for g in f["guides"] if g["published"] == pub and g["fy"] == fy)


def gaap_prints(f, quarters):
    for p in f["prints"]:
        if p["quarter"] in quarters:
            r = p["raw"]
            r["op_income_k"], r["op_income_prior_k"], r["eps"], r["eps_prior"] = (r["op_income_gaap_k"], r["op_income_gaap_prior_k"],
                                                                                 r["eps_gaap"], r["eps_gaap_prior"])
            om, om0 = r["op_income_k"] / r["sales_k"] * 100, r["op_income_prior_k"] / r["sales_prior_k"] * 100
            p.update(op_margin=round(om + 0.0, 2), op_margin_prior=round(om0 + 0.0, 2), op_margin_bp=round((om - om0) * 100 + 0.0, 1),
                     eps_q=r["eps"], eps_q_prior=r["eps_prior"],
                     eps_pct=round((r["eps"] - r["eps_prior"]) / abs(r["eps_prior"]) * 100 + 0.0, 1))


base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers, flush=True)
json.dump(base, open(os.path.join(OUT, "main_sbux_1821.json"), "w"), indent=0)
V = {}
# 1. fiscal 2018 at the derived $2.25 (GAAP $3.24 less its listed items, Q4 FY18 release) in the history and the Q4 year, and the
#    fiscal 2018 GAAP ranges less the East China gain the 10-Qs state ($0.94, $0.98, $0.99)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if "2018" in v["eps_normalized"]:
        v["eps_normalized"]["2018"] = 2.25
for p in f["prints"]:
    if p.get("fy_actual") and p["fy_actual"]["fy"] == 2018:
        p["fy_actual"]["eps_normalized"] = 2.25
for g in f["guides"]:
    if g["fy"] == 2018 and g.get("eps_guide") and g["published"] >= "2018-01-01":
        gain = 0.94 if g["published"] < "2018-05-01" else 0.98 if g["published"] < "2018-07-27" else 0.99
        g["eps_guide"] = [round(x - gain, 2) for x in g["eps_guide"]]
V["FY2018 at a derived $2.25 (the FY2018 GAAP ranges less the East China gain)"] = (f, engine0, B)
# 2. the company's non-GAAP EPS from fiscal 2018 (history, Q4 years and the non-GAAP ranges), though it removes recurring amortization
NG_HIST = {"2018": 2.42, "2019": 2.83, "2020": 1.17, "2021": 3.24}
NG_GUIDE = {("2018-01-26", 2018): [2.48, 2.53], ("2018-02-01", 2018): [2.48, 2.53], ("2018-04-27", 2018): [2.48, 2.53],
            ("2018-05-02", 2018): [2.48, 2.53], ("2018-07-27", 2018): [2.40, 2.42], ("2018-08-01", 2018): [2.40, 2.42],
            ("2018-11-02", 2019): [2.61, 2.66], ("2019-01-25", 2019): [2.68, 2.73], ("2019-04-26", 2019): [2.75, 2.79],
            ("2019-07-26", 2019): [2.80, 2.82], ("2019-10-31", 2020): [3.00, 3.05], ("2020-06-10", 2020): [0.55, 0.95],
            ("2020-07-29", 2020): [0.83, 0.98], ("2020-10-30", 2021): [2.70, 2.90], ("2021-01-27", 2021): [2.70, 2.90],
            ("2021-04-28", 2021): [2.90, 3.00], ("2021-07-28", 2021): [3.20, 3.25]}
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for y, gv in NG_HIST.items():
        if y in v["eps_normalized"]:
            v["eps_normalized"][y] = gv
for p in f["prints"]:
    if p.get("fy_actual") and str(p["fy_actual"]["fy"]) in NG_HIST:
        p["fy_actual"]["eps_normalized"] = NG_HIST[str(p["fy_actual"]["fy"])]
for (pub, fy), rng in NG_GUIDE.items():
    guide_at(f, pub, fy)["eps_guide"] = rng
V["non-GAAP EPS from FY2018 (FY18 $2.42, FY19 $2.83, FY20 $1.17, FY21 $3.24; the non-GAAP ranges)"] = (f, engine0, B)
# 3. the 8-K of 2020-04-08's withdrawal unread (the Q4 FY19 ranges stand until the 8-K of 2020-06-10)
f = copy.deepcopy(facts0)
g = guide_at(f, "2020-04-09", 2020)
g.pop("withdrawn"), g.pop("withdrawn_quote")
V["the fiscal 2020 withdrawal unread"] = (f, engine0, B)
# 4. the 8-K of 2020-06-10's fiscal-year column unused (the withdrawal stands to the Q3 FY20 range)
f = copy.deepcopy(facts0)
guide_at(f, "2020-06-10", 2020).pop("eps_guide")
V["the 8-K of 2020-06-10's FY2020 range unused"] = (f, engine0, B)
# 5. the fiscal 2021 dollar ranges on a 52-week basis (less the stated $500 million of the 53rd week)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g.get("rev_guide_usd_b"):
        g["rev_guide_usd_b"] = [round(x - 0.5, 3) for x in g["rev_guide_usd_b"]]
V["the FY2021 revenue ranges on a 52-week basis (less $0.5B)"] = (f, engine0, B)
# 6. no guided step for fiscal 2021 (the GAAP operating margin ranges unused)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g["fy"] == 2021 and g.get("op_margin_guide_pct"):
        g.pop("op_margin_guide_pct"), g.pop("margin_quote")
V["no guided step for FY2021"] = (f, engine0, B)
# 7. the Q4 FY21 print's revenue growth on a 13-week basis (22%: the year-ago revenue and operating income scaled up)
f = copy.deepcopy(facts0)
p = next(p for p in f["prints"] if p["quarter"] == "Q4 FY21")
r = p["raw"]
k = r["sales_k"] / 1.22 / r["sales_prior_k"]
r["sales_prior_k"] *= k
r["op_income_prior_k"] *= k
p["sales_pct"] = round((r["sales_k"] / r["sales_prior_k"] - 1) * 100 + 0.0, 1)
om, om0 = r["op_income_k"] / r["sales_k"] * 100, r["op_income_prior_k"] / r["sales_prior_k"] * 100
p.update(op_margin_prior=round(om0 + 0.0, 2), op_margin_bp=round((om - om0) * 100 + 0.0, 1))
V["the Q4 FY21 revenue growth on a 13-week basis (22%)"] = (f, engine0, B)
# 8. no dividend increase in the range (the $0.30 rate of the Q4 FY17 release stands)
f = copy.deepcopy(facts0)
f["dividends"] = [d for d in f["dividends"] if d["published"] < "2018-01-01"]
V["no dividend increase from 2018"] = (f, engine0, B)
# 9. a five-year P/E window
V["a five-year P/E window"] = (facts0, engine0, variant_module(
    ("    window = [d for d in days if d > minus_years(as_of, 10)]\n",
     "    window = [d for d in days if d > minus_years(as_of, 5)]\n")))
# 10./11. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("17.0", "4.0", "13.0", "-46.0", "-250.0")), ("XBULL", ("34.0", "10.0", "40.0", "88.0", "110.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('float(LATEST["sales_pct"])', 'None if LATEST["comps_pct"] is None else float(LATEST["comps_pct"])',
                         'float(LATEST["stores_pct"])', 'float(LATEST["eps_pct"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
