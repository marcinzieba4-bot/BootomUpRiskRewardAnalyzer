#!/usr/bin/env python3
"""How far each FISV 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/fisv/sens_fisv_1821.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_fisv as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("FISV"), load_series("^GSPC")
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_fisv with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_fisv_variant")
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


base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers)
json.dump(base, open(os.path.join(OUT, "main_fisv_1821.json"), "w"), indent=0)
V = {}
# 1. the adjusted EPS ranges used as guides (their midpoints), against the GAAP history (the 2008 decision)
f = copy.deepcopy(facts0)
for g in f["adj_eps_guides"]:
    f["eps_guides"].append({"fy": g["fy"], "published": g["published"], "source": g["source"], "doc": g["doc"], "kind": "range",
                            "eps_guide": g["eps_adj"], "quote": g["quote"].replace("$", ""), "basis": g["adj_why"]})
f["eps_guides"].sort(key=lambda g: g["published"])
f["guide_words"] = [w for w in f["guide_words"] if w["about"] != "eps"]
V["the adjusted EPS ranges used as guides"] = (f, engine0, B)
# 2. FY2017 without the Tax Act's discrete benefits ($1.28 before the split, $0.64 after), a derived figure no filing publishes
f = copy.deepcopy(facts0)
pub = lambda s: f["sources"][s]["published"]
for v in f["history_vintages"]:
    if "2017" in v["eps_normalized"]:
        d = 1.28 if pub(v["eps_sources"]["2017"]) < "2018-03-20" else 0.64
        v["eps_normalized"]["2017"] = v["eps_gaap"]["2017"] = round(v["eps_normalized"]["2017"] - d, 4)
for p in f["prints"]:
    if p["quarter"] == "Q4 2017":
        p["fy_actual"]["eps"] = round(p["fy_actual"]["eps"] - 1.28, 4)
for r in f["restatements"]:
    if "2017" in r["eps"]:
        r["eps"]["2017"] = round(r["eps"]["2017"] - (1.28 if r["published"] < "2018-03-20" else 0.64), 4)
V["FY2017 without the Tax Act benefits (derived)"] = (f, engine0, B)
# 3. the preliminary 8-K's GAAP range for 2018 (the year just ended) unused: FY17's EPS stands to the Q4 2018 print
f = copy.deepcopy(facts0)
f["eps_guides"] = [g for g in f["eps_guides"] if g["fy"] != 2018]
V["the 2018 preliminary GAAP range unused"] = (f, engine0, B)
# 4. the Q1 2020 withdrawal unread: the 6-8% FY2020 guide stands through 2020
f = copy.deepcopy(facts0)
f["withdrawals"] = []
V["the 2020 withdrawal unread"] = (f, engine0, B)
# 5. FY2018's 'at least 4.5 percent' read as a 4.5% point guide
f = copy.deepcopy(facts0)
for w in [w for w in f["guide_words"] if w["fy"] == 2018 and w["about"] == "revenue"]:
    f["rev_guides"].append({"fy": 2018, "published": w["published"], "source": w["source"], "doc": "bound", "kind": "fy", "quarter": None,
                            "rev_growth": [4.5, 4.5], "quote": w["quote"], "basis": "the bound as a point"})
f["rev_guides"].sort(key=lambda g: g["published"])
f["guide_words"] = [w for w in f["guide_words"] if not (w["fy"] == 2018 and w["about"] == "revenue")]
V["the FY2018 bound read as a 4.5% point"] = (f, engine0, B)
# 6. OFFSHORE not acknowledged (the Infosys words unread): no factor pair
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["offshore"].pop("infosys", None)
V["OFFSHORE not acknowledged"] = (f, engine0, B)
# 7. the FY2019 guide without First Data dropped after the 2019-07-29 closing (the latest quarter's internal growth until Q3 2019)
f = copy.deepcopy(facts0)
f["withdrawals"].append({"fy": 2019, "published": "2019-07-29", "doc": "closing",
                         "source": next(p["source"] for p in f["prints"] if p["quarter"] == "Q2 2019"),
                         "quote": "First Data closed"})
V["the pre-closing FY2019 guide void from the closing"] = (f, engine0, B)
# 8. no internal growth guide: BASE the latest quarter's internal growth as stated
f = copy.deepcopy(facts0)
f["rev_guides"] = []
V["no internal growth guide (the latest quarter's internal growth)"] = (f, engine0, B)
# 9. BASE on the latest quarter's total revenue growth as reported, no guide (First Data in from Q3 2019)
f = copy.deepcopy(facts0)
f["rev_guides"] = []
mod = variant_module('        fwd = [latest["internal_pct"]] * 2\n', '        fwd = [latest["sales_pct"]] * 2\n')
V["BASE on reported revenue growth (no guide)"] = (f, engine0, mod)
# 10. no buyback term (the First Data merger shares not read as dilution)
e = engine0.replace("BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0",
                    "BUYBACK           = 0.0")
assert e != engine0
V["no buyback term"] = (facts0, e, B)
# 11. a five-year P/E window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"] and fiscal_year(d) >= min(eps_hist)]\n',
                     '    window = [d for d in days if d > minus_years(as_of, 5) and d >= h["pe_window_start"] and fiscal_year(d) >= min(eps_hist)]\n')
V["a five-year P/E window"] = (facts0, engine0, mod)
# 12./13. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-7.0", "-38.0", "2.0", "-390.0", "-940.0")), ("XBULL", ("23.0", "51.0", "28.0", "130.0", "300.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["ps_pct"])', '_f(LATEST["eps_pct"])', '_f(LATEST["sales_pct"])', '_f(LATEST["opm_bp"])',
                         '_f(LATEST["ptm_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
