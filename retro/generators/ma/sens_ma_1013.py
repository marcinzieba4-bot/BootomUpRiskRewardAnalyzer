#!/usr/bin/env python3
"""How far each MA 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/ma/sens_ma_1013.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_ma as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("MA"), load_series("^GSPC")
dates = weekly_dates("2010-01-01", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(*pairs):
    """A copy of build_ma with lines of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in pairs:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_ma_variant")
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
print("main:", cnt, tiers)
by_year = {}
for d in dates:
    by_year.setdefault(d[:4], {}).setdefault(base[d][0], 0)
    by_year[d[:4]][base[d][0]] += 1
print("by year:", by_year)
json.dump(base, open(os.path.join(OUT, "main_ma_1013.json"), "w"), indent=0)
V = {}
EXCL = (('            assert a["eps_normalized"] is not None, (p["quarter"], "an excluded Q4 year needs its encoding decided first")\n',
         '            if a["eps_normalized"] is None:\n'
         '                h.update(eps_excluded={**h.get("eps_excluded", {}), y: "a GAAP loss"})\n'),
        ('                     eps_normalized={**h["eps_normalized"], **rs, y: a["eps_normalized"]},',
         '                     eps_normalized={**{k: v for k, v in {**h["eps_normalized"], **rs}.items() if v is not None}, '
         '**({y: a["eps_normalized"]} if a["eps_normalized"] is not None else {})},'))
GAAP = {"2005": 1.98, "2007": 8.00, "2009": 11.16, "2011": 14.85, "2012": 21.94}
# 1. GAAP throughout (the special items read as recurring): FY2005 $1.98 and FY2007 GAAP kept ($8.00, then $7.96 as the FY2009 10-K
#    restates it), FY2006's $0.37 distorted by the AAPL FY2002 test and FY2008's $(1.94) a loss, both excluded; FY2009 $11.16, FY2011
#    $14.85 (its $495M after-tax provision under half its net income), FY2012 $21.94
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    e = v["eps_normalized"]
    for y, x in GAAP.items():
        if y in e:
            e[y] = x
    if "2007" in e and v["published"] >= "2010-02-18":
        e["2007"] = 7.96
    e.pop("2006", None)
    v["eps_excluded"] = {"2006": "GAAP $0.37, a distorted year (the AAPL FY2002 test)"}
    if "2008" in e:
        e.pop("2008")
        v["eps_excluded"]["2008"] = "GAAP, a loss"
for p in f["prints"]:
    a = p.get("fy_actual")
    if a:
        a["eps_normalized"] = {2007: 8.00, 2008: None, 2009: 11.16, 2010: 14.05, 2011: 14.85, 2012: 21.94}[a["fy"]]
        a.pop("restates", None)
V["GAAP EPS throughout (FY2006 distorted, FY2008 a loss, both excluded)"] = (f, engine0, variant_module(*EXCL))
# 2. the 2011-2012 provisions for the U.S. merchant litigations read as recurring: FY2011 $14.85 and FY2012 $21.94 (GAAP)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for y in ("2011", "2012"):
        if y in v["eps_normalized"]:
            v["eps_normalized"][y] = GAAP[y]
for p in f["prints"]:
    a = p.get("fy_actual")
    if a and a["fy"] in (2011, 2012):
        a["eps_normalized"] = GAAP[str(a["fy"])]
V["FY2011-FY2012 at GAAP (the provisions read as recurring)"] = (f, engine0, B)
# 3. FY2008 kept at the first-published $9.45 (no participating-securities restatement)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if "2008" in v["eps_normalized"]:
        v["eps_normalized"]["2008"] = 9.45
for p in f["prints"]:
    (p.get("fy_actual") or {}).pop("restates", None)
V["FY2008 at $9.45 (not restated)"] = (f, engine0, B)
# 4. the special items left in the prints' operating margin and expense signal
f = copy.deepcopy(facts0)
for p in f["prints"]:
    p["raw"]["special_m"] = p["raw"]["special_prior_m"] = 0.0
    p.update(B.derived(p["raw"]))
V["special items left in the margin and expense signals"] = (f, engine0, B)
# 5. the cross-border pricing change read on the Q4 2010 presentation's adjusted year-ago quarters (Q4 2010 to Q3 2011)
f = copy.deepcopy(facts0)
adj = {"Q4 2010": 1816.0, "Q1 2011": 1683.0, "Q2 2011": 1766.0, "Q3 2011": 1881.0}
for p in f["prints"]:
    if p["quarter"] in adj:
        p["raw"]["gross_prior_m"] = adj[p["quarter"]]
        p.update(B.derived(p["raw"]))
V["the cross-border seam read on the adjusted year-ago gross revenues"] = (f, engine0, B)
# 6. the longer-term objectives read as BASE's revenue range: 12-15% (8-K of 2008-05-29) for 2010, 12-14% (8-K of 2010-09-15, the
#    2011-2013 objectives, restated for 2012-2013 on 2012-02-02) for 2011-2012, and from the 8-K of 2012-09-20 11-14% for 2013
V["the longer-term objectives as BASE's revenue range"] = (facts0, engine0, variant_module(
    ('    fwd = [latest["sales_pct"]] * 2\n',
     '    fwd = ([12.0, 15.0] if cur_fy <= 2010 else [11.0, 14.0] if (cur_fy >= 2013 and as_of >= "2012-09-20") else [12.0, 14.0])\n')))
# 7. a five-year P/E window (the window from the listing reaches five years on 2011-05-25)
V["a five-year P/E window"] = (facts0, engine0, variant_module(
    ('d > minus_years(as_of, 10) and (not h', 'd > minus_years(as_of, 5) and (not h'),
    ('    assert window[0] >= h["listing"], "the window never starts before the listing"\n', '')))
# 8-9. every signal at its BEAR value, or at its XBULL value
for tag, idx in (("BEAR", 2), ("XBULL", 5)):
    e = engine0
    for key in ("sales_pct", "net_to_gross_bp", "opex_gap_pp", "receivables_gap_pp"):
        line = next(l for l in e.split("\n") if f'float(LATEST["{key}"])' in l)
        vals = line.split("(")[1].split(",")
        e = e.replace(f'float(LATEST["{key}"])', vals[idx].strip(), 1)
    e = e.replace('float(LATEST["op_margin_bp"])', {"BEAR": "-1440.0", "XBULL": "700.0"}[tag], 1)
    V[f"every signal at its {tag} value"] = (facts0, e, B)
res = {}
for name, (f, e, mod) in V.items():
    r = classify_all(f, e, name.split()[0] + str(len(res)), mod)
    res[name] = diff(base, r)
    print(f"{name}: {res[name][0]} classes, {res[name][1]} tiers, {res[name][2]}, {res[name][3]}")
json.dump({k: list(v) for k, v in res.items()}, open(os.path.join(OUT, "sens_ma_1013.json"), "w"), indent=1)
