#!/usr/bin/env python3
"""How far each MMM 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/mmm/sens_mmm_1821.py <scratch-out>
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
raw, spx = load_series("MMM"), load_series("^GSPC")
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_mmm with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_mmm_variant")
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


def guides_where(f, doc, fy):
    gs = [g for g in f["guides"] if g["doc"] == doc and g["fy"] == fy]
    assert len(gs) == 1, (doc, fy)
    return gs[0]


base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers)
json.dump(base, open(os.path.join(OUT, "main_mmm_1821.json"), "w"), indent=0)
V = {}
NEW = lambda x: x["published"] >= "2018-01-01"
GAAP = {"2008": 4.89, "2009": 4.52, "2010": 5.63, "2017": 7.93, "2018": 8.89, "2019": 7.81, "2020": 9.25}


def reprint(p, oi, eps):
    r = p["raw"]
    r["oi_m"], r["eps_q"] = oi, eps
    m, m0 = round(oi / r["rev_m"] * 100, 2), round(r["oi_prior_m"] / r["rev_prior_m"] * 100, 2)
    p.update(op_margin=m, op_margin_bp=round((m - m0) * 100, 1), eps_q=eps,
             eps_pct=round((eps / r["eps_q_prior"] - 1) * 100 + 0.0, 1))


# 1. GAAP EPS in the history (the company's figures of 2008-2010 and 2017-2020 replaced by Item 6's GAAP figures)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if NEW(v):
        for y, e in GAAP.items():
            if y in v["eps_normalized"]:
                v["eps_normalized"][y] = e
for p in f["prints"]:
    a_ = p.get("fy_actual")
    if NEW(p) and a_:
        a_["eps_normalized"] = GAAP[str(a_["fy"])]
        if "prior_eps" in a_:
            a_["prior_eps"].update(was=GAAP["2019"], eps=GAAP["2019"])
V["GAAP EPS in the history (2008-2010, 2017-2020)"] = (f, engine0, B)
# 2. the prints at GAAP (each quarter's GAAP operating income and EPS; the year-ago quarter as each release shows it)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if NEW(p):
        reprint(p, p["raw"]["oi_gaap_m"], p["raw"]["eps_gaap"])
V["the prints at GAAP"] = (f, engine0, B)
# 3. the 2018-2019 EPS guides at GAAP (the GAAP ranges each release states beside the adjusted one)
f = copy.deepcopy(facts0)
for doc, fy, rng in (("Q1 2018 release", 2018, [8.68, 9.03]), ("Q2 2018 release", 2018, [9.08, 9.38]),
                     ("Q3 2018 release", 2018, [8.78, 8.93]), ("Q1 2019 release", 2019, [8.53, 9.03]),
                     ("Q2 2019 release", 2019, [8.25, 8.75]), ("Q3 2019 release", 2019, [8.20, 8.30])):
    guides_where(f, doc, fy)["eps_guide"] = rng
V["the 2018-2019 EPS guides at GAAP"] = (f, engine0, B)
# 4. the 2020 basis not applied: FY2018 $10.46 and FY2019 $9.10 kept (no prior_eps, the FY2020 10-K's restated years unused)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if v["published"] >= "2021-01-01":
        v["eps_normalized"].update({"2018": 10.46, "2019": 9.10})
for p in f["prints"]:
    if p.get("fy_actual", {}).get("prior_eps"):
        del p["fy_actual"]["prior_eps"]
V["FY2018-FY2019 kept on the 2019 basis (divestiture gains in)"] = (f, engine0, B)
# 5. the pension accounting change of the 8-K of 2021-03-22 read as a vintage (2018 +$0.07, 2019 -$0.09, 2020 +$0.11)
f = copy.deepcopy(facts0)
v = copy.deepcopy(f["history_vintages"][-1])
assert v["published"] == "2021-02-04"
v["published"] = "2021-03-22"
for y, dx in (("2018", 0.07), ("2019", -0.09), ("2020", 0.11)):
    v["eps_normalized"][y] = round(v["eps_normalized"][y] + dx, 2)
f["history_vintages"].append(v)
V["the 8-K of 2021-03-22's pension restatement as a vintage"] = (f, engine0, B)
# 6. no next-quarter local-currency guide (the Q3 2019 release's FY2019 range for BASE)
f = copy.deepcopy(facts0)
guides_where(f, "Q3 2019 release", 2019).pop("q_rev_guide_lc")
V["no next-quarter local-currency guide (Q4 2019)"] = (f, engine0, B)
# 7. no withdrawal (the January 2020 guide stands through 2020)
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if "withdrawn" not in g]
V["no withdrawal (the FY2020 guide of January stands)"] = (f, engine0, B)
# 8. the Q2 2018 and Q3 2019 prints without the stated divestiture benefits ($389M and $0.48; $112M and $0.14)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["quarter"] == "Q2 2018":
        reprint(p, p["raw"]["oi_m"] - 389, round(p["raw"]["eps_q"] - 0.48, 2))
    if p["quarter"] == "Q3 2019":
        reprint(p, p["raw"]["oi_m"] - 112, round(p["raw"]["eps_q"] - 0.14, 2))
V["the Q2 2018 and Q3 2019 prints without the divestiture benefits"] = (f, engine0, B)
# 9. no FY guide reading at all for 2018-2021 revenue (BASE on the latest quarter's local-currency sales)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if NEW(g):
        g.pop("rev_guide_lc", None)
        g.pop("q_rev_guide_lc", None)
V["no local-currency sales guide (BASE on the latest quarter)"] = (f, engine0, B)
# 10. the local-currency sales signal (and fallback) on organic local-currency sales (acquisitions out: Acelity, Scott Safety)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if NEW(p):
        org = [r for r in p["rows"] if r.startswith("Organic local-currency sales |")]
        x = float(org[0].replace("​", "").split("|")[-1].strip().strip("%").replace("(", "-").replace(")", "").replace("—", "0"))
        p["lc_pct"] = p["raw"]["lc_pct"] = x
V["local-currency sales on the organic figure"] = (f, engine0, B)
# 11. the dividend of the Q4 2017 release ignored (the FY2016 recast's rate stands to the FY2017 10-K)
f = copy.deepcopy(facts0)
f["dividends"] = [d for d in f["dividends"] if not NEW(d)]
V["no dividend from the Q4 2017 release"] = (f, engine0, B)
# 12. a five-year P/E window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]\n',
                     '    window = [d for d in days if d > minus_years(as_of, 5) and (not h["pe_window_start"] or d >= h["pe_window_start"])]\n')
V["a five-year P/E window"] = (facts0, engine0, mod)
# 13./14. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-7.0", "-24.0", "-14.0", "-300.0", "-3.0")), ("XBULL", ("11.0", "24.0", "12.0", "260.0", "1.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["lc_pct"])', '_f(LATEST["eps_pct"])', '_f(LATEST["sales_pct"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else _f(LATEST["op_margin_bp"])',
                         '_f(LATEST["price_pct"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
