#!/usr/bin/env python3
"""How far each MDLZ 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (in memory, into a scratch folder)
and classify offline with retro_tool's own classifier. No outcome is read. The method of sens_mdlz_2018.py.

    python3 retro/generators/mdlz/sens_mdlz_2022.py <scratch-out> [k/n]
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
SHARD = sys.argv[2] if len(sys.argv) > 2 else "0/1"
OUT = os.path.join(sys.argv[1], SHARD.replace("/", "_"))
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_mdlz as B  # noqa: E402
import retro_tool as T  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series("MDLZ"), B.load_series("^GSPC")
dates = [d for d in B.weekly_dates("2022-01-03", "2026-12-18", sorted(raw), facts0["prints"]) if not B.gate(d, facts0)]
assert len(dates) == 259
tax = T.load_taxonomy()


def variant(*pairs):
    """A copy of build_mdlz with some lines of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in pairs:
        assert src.count(old) == 1, (src.count(old), old)
        src = src.replace(old, new)
    m = types.ModuleType("build_mdlz_variant")
    m.__file__ = B.__file__
    exec(compile(src, B.__file__, "exec"), m.__dict__)
    return m


def classify_all(facts, engine, mod=B):
    shutil.rmtree(OUT, ignore_errors=True)
    res = {}
    for d in dates:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            mod.build(d, facts, raw, spx, engine, OUT)
            g = runpy.run_path(os.path.join(OUT, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    return res


V = {}
F = lambda: copy.deepcopy(facts0)
WIN = 'eps_of = lambda d: k_eps[min(fiscal_year(d), max(k_eps))] if d < since else own[fy(d)]'
WLINE = '    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]\n'
GONE = '        window = [d for d in window if d < since or fy(d) not in gone]\n'
MARGIN = '    fy_margin_base, margin_guided = prev_margin, False\n'
MIXWIN = (WIN, 'eps_of = lambda d: own[fy(d)] if fy(d) in own else k_eps[fy(d)]')
V["the seam: P/E window on mixed bases (2022 alone)"] = (facts0, engine0, variant(MIXWIN))
V["the window from the spin-off only (2022 alone)"] = (facts0, engine0, variant((WLINE, WLINE + '    window = [d for d in window if d >= dist["effective"]]\n')))
V["a five-year P/E window"] = (facts0, engine0, variant((WLINE, WLINE.replace("as_of, 10", "as_of, 5"))))


def keep(f, vals):
    """Excluded years put back into the EPS history at the given figures."""
    for v in f["history_vintages"]:
        for y, x in vals.items():
            if v.get("basis") == "snacks" and y in v["eps_excluded"]:
                v["eps_excluded"].pop(y)
                v["eps_normalized"][y], v["eps_sources"][y] = x, v["sources"][0]
    for p in f["prints"]:
        a = p.get("fy_actual", {})
        if "excluded" in a and str(a["fy"]) in vals:
            a.pop("excluded")
            a["eps"] = vals[str(a["fy"])]
    return f


V["FY2015 kept at $4.44"] = (keep(F(), {"2015": 4.44}), engine0, B)
V["FY2015 at $0.39, without the gain on the coffee business"] = (keep(F(), {"2015": 0.39}), engine0, B)
V["FY2015 out of the history, its days in the window at FY2014's EPS"] = (facts0, engine0, variant(
    (GONE, "        own.update({int(y): own[last_fy] for y in excluded if int(y) == 2015})\n        gone = []\n")))


# Adjusted EPS for the whole history, each year as the latest filing public on the date prints it
OLD = {"2011": 1.38, "2012": 1.41, "2013": 1.54, "2014": 1.75, "2015": 1.53, "2016": 1.84, "2017": 2.12, "2018": 2.36}
SEX = {"FY20": {**OLD, "2019": 2.46, "2020": 2.59}, "FY21": {**OLD, "2019": 2.46, "2020": 2.56, "2021": 2.87},
       "FY22": {**OLD, "2019": 2.46, "2020": 2.56, "2021": 2.85, "2022": 2.95}, "FY23": {**OLD, "2019": 2.46, "2020": 2.56, "2021": 2.85, "2022": 2.79, "2023": 3.19},
       "FY24": {**OLD, "2019": 2.46, "2020": 2.56, "2021": 2.85, "2022": 2.79, "2023": 3.08, "2024": 3.36},
       "FY25": {**OLD, "2019": 2.46, "2020": 2.56, "2021": 2.85, "2022": 2.79, "2023": 3.08, "2024": 3.35, "2025": 2.92}}
KEX = {"2004": 1.82, "2005": 1.88, "2006": 1.94, "2007": 1.67, "2008": 1.81, "2009": 1.93, "2010": 2.02, "2011": 2.29}
f = F()
for v in f["history_vintages"]:
    if v.get("basis") == "snacks" and v["fy_label"] in SEX:
        v["eps_normalized"], v["eps_excluded"] = dict(SEX[v["fy_label"]]), {}
        v["eps_normalized"].setdefault("2009", 1.0)          # the link year (it scales no year of these vintages' ten)
        v["eps_sources"] = {y: v["sources"][0] for y in v["eps_normalized"]}
    elif v.get("basis") == "with_grocery":
        v["eps_normalized"].update({y: e for y, e in KEX.items() if y in v["eps_normalized"]})
ADJ = {2021: 2.87, 2022: 2.95, 2023: 3.19, 2024: 3.36, 2025: 2.92}
for p in f["prints"]:
    if "fy_actual" in p and p["fy"] in ADJ:
        p["fy_actual"]["eps"] = ADJ[p["fy"]]
V["Adjusted EPS for the history"] = (f, engine0, B)


def less(f, cut):
    """The named years' GAAP EPS, in every record of the range, less the given after-tax items (a negative item is a cost put back)."""
    for x in [v["eps_normalized"] for v in f["history_vintages"] if v["published"] >= "2021"]:
        x.update({y: round(x[y] - c, 2) for y, c in cut.items() if y in x})
    for p in f["prints"]:
        if "fy_actual" in p and p["published"] >= "2021":
            p["fy_actual"]["eps"] = round(p["fy_actual"]["eps"] - cut.get(str(p["fy"]), 0), 2)
    return f


MTM = {"2021": 0.17, "2022": -0.19, "2023": 0.12, "2024": 0.32, "2025": -0.83}
V["FY2021-FY2025 without the mark-to-market items"] = (less(F(), MTM), engine0, B)
V["FY2025 alone without its mark-to-market loss ($2.72)"] = (less(F(), {"2025": -0.83}), engine0, B)
V["FY2018-FY2024 without the stakes' gains and losses, marketable securities and the Swiss benefit"] = (
    less(F(), {"2018": 0.39, "2019": 0.53, "2020": 0.55, "2021": 0.39, "2022": -0.02, "2023": 0.59, "2024": -0.24}), engine0, B)
f = F()
for g in f["guides"]:
    if g["kind"] == "org_bound" and g["published"] >= "2022":
        g.update(kind="fy_org", org_pct=[g["level"]] * 2)
        g.pop("why"), g.pop("level")
V["the organic bounds as points"] = (f, engine0, B)
f = F()
for g in f["guides"]:
    if g["kind"] == "fy_org" and "upper end of 3 to 5" in g["quote"]:
        g["org_pct"] = [5, 5]
V["the upper end of 3 to 5 percent as 5%"] = (f, engine0, B)
f = F()
f["guides"] = [g for g in f["guides"] if g["kind"] not in ("fy_org", "org_bound")]
V["no organic guide (the latest quarter's organic growth)"] = (f, engine0, B)
f = F()                                              # the mark-to-market items out of gross profit and operating income, in the quarter and the year-ago one
Q = {"Q4 FY20": -58, "Q1 FY21": -118, "Q2 FY21": -20, "Q3 FY21": -132, "Q4 FY21": -9, "Q1 FY22": -27, "Q2 FY22": 109, "Q3 FY22": 186, "Q4 FY22": 58, "Q1 FY23": -49,
     "Q2 FY23": -171, "Q3 FY23": -19, "Q4 FY23": 50, "Q1 FY24": -1124, "Q2 FY24": 571, "Q3 FY24": 710, "Q4 FY24": -700, "Q1 FY25": 669, "Q2 FY25": 93, "Q3 FY25": 348,
     "Q4 FY25": 231, "Q1 FY26": 273, "Q2 FY26": -827, "Q3 FY26": -543}
m = lambda x, y: round(x / y * 100 + 0.0, 2)
for p in f["prints"]:
    ago = f"{p['quarter'][:3]}FY{int(p['quarter'][5:]) - 1:02d}"
    if p["published"] >= "2022":
        r = p["raw"]
        for k in ("gm", "oi"):
            r[k + "_m"], r[k + "_prior_m"] = r[k + "_m"] + Q[p["quarter"]], r[k + "_prior_m"] + Q[ago]
        for k, a_ in (("gm", "gm"), ("opm", "oi")):
            p[k] = m(r[a_ + "_m"], r["sales_m"])
            p[k + "_bp"] = round((p[k] - m(r[a_ + "_prior_m"], r["sales_prior_m"])) * 100, 1)
V["the two margin changes without the mark-to-market items"] = (f, engine0, B)
for lab, vals in (("BEAR", ("0.0", "-1.0", "-8.0", "-510.0", "-930.0")), ("XBULL", ("5.0", "3.0", "26.0", "220.0", "400.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["org_pct"])', '_f(LATEST["vol_pct"])', '_f(LATEST["sales_pct"])', '_f(LATEST["gm_bp"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else _f(LATEST["opm_bp"])'), vals):
        assert key in blk
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)

cnt = lambda r, i: {k: sum(x[i] == k for x in r.values()) for k in sorted({x[i] for x in r.values()})}
base = classify_all(facts0, engine0)
if SHARD.startswith("0/"):
    print("main:", cnt(base, 0), cnt(base, 1), flush=True)
k_, n_ = map(int, SHARD.split("/"))
for name, (f, e, m) in list(V.items())[k_::n_]:
    r = classify_all(f, e, m)
    ch = [d for d in dates if r[d][0] != base[d][0]]
    print(f"{name}: {len(ch)} classes, {sum(r[d][1] != base[d][1] for d in dates)} tiers {cnt(r, 0)} {(ch[0], ch[-1]) if ch else ''}", flush=True)
shutil.rmtree(OUT, ignore_errors=True)
