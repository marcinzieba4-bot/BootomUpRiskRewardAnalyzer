#!/usr/bin/env python3
"""How far each UPS 2022-2026 judgement call moves the classes: rebuild the 2022-2026 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/ups/sens_ups_2226.py <scratch-out>
"""
import contextlib, copy, io, json, os, re, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_ups as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("UPS"), load_series("^GSPC")
dates = weekly_dates("2022-01-01", "2026-11-27", sorted(raw), facts0["prints"])
tax = T.load_taxonomy()


def variant_module(old, new, n=1):
    """A copy of build_ups with `n` occurrences of one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == n, (old, src.count(old))
    m = types.ModuleType("build_ups_variant")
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


def as_reported(p):
    """A print on the release's reported rows (no 'As adjusted income data'), every derived field re-derived."""
    rows, r = p["rows"], p["raw"]
    if "operating_profit_adjusted" not in rows:
        return
    n = lambda t: [float(c.strip().replace(",", "").replace("(", "-").replace(")", "")) for c in t.split("|")[1:3]]
    r["oi_m"], r["oi_prior_m"] = n(rows["operating_profit"])
    r["pti_m"], r["pti_prior_m"] = n(rows["pretax"])
    r["intl_m"], r["intl_prior_m"] = n(rows["intl"])
    r["eps_q"], r["eps_q_prior"] = n(rows["eps"])
    g = lambda x, y: round((y / x - 1) * 100 + 0.0, 1) if x > 0 else round((y - x) / abs(x) * 100 + 0.0, 1)
    mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)
    p.update(intl_pct=g(r["intl_prior_m"], r["intl_m"]), opm=mg(r["oi_m"], r["rev_m"]),
             opm_bp=round((mg(r["oi_m"], r["rev_m"]) - mg(r["oi_prior_m"], r["rev_prior_m"])) * 100, 1), ptm=mg(r["pti_m"], r["rev_m"]),
             ptm_bp=round((mg(r["pti_m"], r["rev_m"]) - mg(r["pti_prior_m"], r["rev_prior_m"])) * 100, 1),
             eps_q=r["eps_q"], eps_q_prior=r["eps_q_prior"])
    p.pop("restated", None)


base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers)
json.dump(base, open(os.path.join(OUT, "main_ups_2226.json"), "w"), indent=0)
by_year = {}
for d in dates:
    by_year.setdefault(d[:4], {}).setdefault(base[d][0], 0)
    by_year[d[:4]][base[d][0]] += 1
print("by year:", by_year)
V = {}


def set_eps(f, vals, after="2022-01-01"):
    """Each vintage public from `after` and each Q4 print's full year take `vals` ({year: EPS}) for the years they hold."""
    for v in f["history_vintages"]:
        if v["published"] >= after:
            v["eps_normalized"].update({k: x for k, x in vals.items() if k in v["eps_normalized"]})
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and p["published"] >= after and str(a["fy"]) in vals:
            a["eps"] = vals[str(a["fy"])]


# 1. the transformation strategy costs read as recurring: each year at the company's figure less their after-tax per-share effect as
#    the Q4 releases' reconciliations print it (2018 $0.31, 2019 $0.23, 2020 $0.31 as in 2018-2021; 2021 $0.28 and 2022 $0.15 of
#    'transformation & other', 2023 $0.39, 2024 $0.29, 2025 $0.53 of 'transformation strategy costs')
TR = {"2018": 7.24 - 0.31, "2019": 7.53 - 0.23, "2020": 8.23 - 0.31, "2021": 12.13 - 0.28, "2022": 12.94 - 0.15, "2023": 8.78 - 0.39,
      "2024": 7.72 - 0.29, "2025": 7.16 - 0.53}
f = copy.deepcopy(facts0)
set_eps(f, {k: round(x, 2) for k, x in TR.items()})
V["transformation costs read as recurring (2018-2025 less them)"] = (f, engine0, B)
# 2. 2021-2025 at GAAP (14.68, 13.20, 7.80, 6.75, 6.56: the mark-to-market gains and losses and every listed item read as recurring)
f = copy.deepcopy(facts0)
set_eps(f, {"2021": 14.68, "2022": 13.20, "2023": 7.80, "2024": 6.75, "2025": 6.56})
V["2021-2025 at GAAP"] = (f, engine0, B)
# 3. the Q2 2025 statement not read as a withdrawal (the Q4 2024 revenue and margin guides stand through 2025)
f = copy.deepcopy(facts0)
f["eps_guides"] = [g for g in f["eps_guides"] if not ("withdrawn" in g and g["fy"] == 2025)]
V["the Q2 2025 statement not read as a withdrawal"] = (f, engine0, B)
# 4. no margin step from 2022 (the margin guides unused)
f = copy.deepcopy(facts0)
f["margin_guides"] = [g for g in f["margin_guides"] if g["fy"] < 2022]
V["no margin step (the 2022-2026 margin guides unused)"] = (f, engine0, B)
# 5. no revenue guide from 2022 (BASE on the latest quarter's revenue growth)
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if "rev_guide_usd_b" not in g]
V["no revenue guide (BASE on the latest quarter)"] = (f, engine0, B)
# 6. no EPS guide (the FY2026 points unused: FY25's $7.16 stands)
f = copy.deepcopy(facts0)
f["eps_guides"] = [g for g in f["eps_guides"] if not ("point" in g and g["fy"] == 2026)]
V["the FY2026 EPS points unused"] = (f, engine0, B)
# 7. the margin step from the last full year's GAAP operating margin (FY21 13.17%, FY22 13.05%, FY23 10.05%, FY24 9.30%, FY25 8.87%)
GM = {2021: 13.17, 2022: 13.05, 2023: 10.05, 2024: 9.30, 2025: 8.87}
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if v["published"] >= "2022-01-01":
        v["prev_fy_op_margin"] = GM[int(v["fy_label"][2:]) + 2000]
for p in f["prints"]:
    if p.get("fy_actual") and p["fy_actual"]["fy"] in GM:
        p["fy_actual"]["margin"] = GM[p["fy_actual"]["fy"]]
V["margin step from the GAAP margin"] = (f, engine0, B)
# 8. CYCLICAL kept for the FY2023-FY2025 vintages (the 2008-2022 reading)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["kind"] = "CYCLICAL"
V["CYCLICAL kept from FY2023"] = (f, engine0, B)
# 9. the prints on the releases' reported rows instead of the adjusted rows (signals and quarter EPS)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["published"] >= "2022-01-01" and "shares_note" not in p:
        as_reported(p)
V["prints as reported (no adjusted rows)"] = (f, engine0, B)
# 10. BASE on the latest quarter's U.S. domestic volume growth where no revenue guide stands
mod = variant_module('    fwd = [latest["sales_pct"]] * 2\n', '    fwd = [latest["adv_pct"]] * 2\n', 2)
V["BASE on U.S. domestic volume growth where no revenue guide"] = (facts0, engine0, mod)
# 11. a five-year P/E window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]\n',
                     '    window = [d for d in days if d > minus_years(as_of, 5) and d >= h["pe_window_start"]]\n')
V["a five-year P/E window"] = (facts0, engine0, mod)
# 12./13. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-7.0", "-171.0", "-8.0", "-470.0", "-800.0")), ("XBULL", ("5.0", "667.0", "16.0", "480.0", "860.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["adv_pct"])', '_f(LATEST["intl_pct"])', '_f(LATEST["sales_pct"])', '_f(LATEST["opm_bp"])',
                         '_f(LATEST["ptm_bp"])'), vals):
        assert key in blk
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
