#!/usr/bin/env python3
"""How far each MA 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/ma/sens_ma_1821.py <scratch-out>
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
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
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
json.dump(base, open(os.path.join(OUT, "main_ma_1821.json"), "w"), indent=0)
V = {}


def set_years(f, vals, fy_vals, from_pub="2018-01-01", drop=()):
    """Every vintage published from `from_pub` and every Q4 print's full year take `vals` (on each figure's own share basis); the
    years in `drop` leave the vintages as excluded years."""
    for v in f["history_vintages"]:
        if v["published"] < from_pub:
            continue
        for y, x in vals.items():
            if y in v["eps_normalized"]:
                v["eps_normalized"][y] = x
        for y in drop:
            if y in v["eps_normalized"]:
                v["eps_normalized"].pop(y)
                v["eps_excluded"] = {**v.get("eps_excluded", {}), y: "GAAP, a loss"}
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and a["fy"] in fy_vals and p["published"] >= from_pub:
            a["eps_normalized"] = fy_vals[a["fy"]]
    return f


# 1. GAAP throughout (every special item read as recurring): FY2008 a loss, excluded; FY2009 $11.16 and FY2011 $14.85 (pre-split
#    sources), FY2012 $2.19, FY2013 $2.56, FY2015 $3.35, FY2016 $3.69, FY2017 $3.65, FY2018 $5.60
GAAP_ALL = {"2009": 11.16, "2011": 14.85, "2012": 2.19, "2013": 2.56, "2015": 3.35, "2016": 3.69, "2017": 3.65, "2018": 5.60}
V["GAAP EPS throughout (FY2008 a loss, excluded)"] = (set_years(copy.deepcopy(facts0), GAAP_ALL, {2017: 3.65, 2018: 5.60},
                                                               drop=("2008",)), engine0, B)
# 2. FY2017-FY2018 at GAAP (the Tax Act, the Venezuela charge, the EC fine and the 2018 litigation provisions read as recurring)
V["FY2017-FY2018 at GAAP"] = (set_years(copy.deepcopy(facts0), {"2017": 3.65, "2018": 5.60}, {2017: 3.65, 2018: 5.60}), engine0, B)
# 3. the company's non-GAAP figures from FY2019 (they also remove the equity-investment marks): FY2019 $7.77, FY2020 $6.43
V["FY2019-FY2020 at the company's non-GAAP (equity marks out)"] = (
    set_years(copy.deepcopy(facts0), {"2019": 7.77, "2020": 6.43}, {2019: 7.77, 2020: 6.43}), engine0, B)
# 4. FY2019-FY2020 derived without only their listed one-offs (GAAP less the per-share effects the releases list: FY2019 $7.94 less the
#    $0.06 of Tax Act benefits, FY2020 $6.37 plus the $0.07 of litigation provisions): figures no filing prints
V["FY2019-FY2020 derived without their listed one-offs"] = (
    set_years(copy.deepcopy(facts0), {"2019": 7.88, "2020": 6.44}, {2019: 7.88, 2020: 6.44}), engine0, B)
# 5. the special items left in the prints' operating margin and expense signal
f = copy.deepcopy(facts0)
for p in f["prints"]:
    p["raw"]["special_m"] = p["raw"]["special_prior_m"] = 0.0
    p.update(B.derived_nr(p["raw"]))
V["special items left in the margin and expense signals"] = (f, engine0, B)
# 6. the Q1 2020 guide of the 8-K of 2020-02-24 unused (no 'guides'), and kept through the Q1 2020 print (its words revision unread)
f = copy.deepcopy(facts0)
f["guides"] = []
V["the Q1 2020 guide unused"] = (f, engine0, B)
f = copy.deepcopy(facts0)
f["guides"] = f["guides"][:1]
V["the Q1 2020 9-10% kept to the print (the words revision unread)"] = (f, engine0, B)
# 7. each Q4 print's gross revenue read from the release date (not public then: a hindsight reading)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p.get("gross_later") and p["published"] >= "2018-01-01":
        p["gross_later"]["published"] = p["published"]
        p["gross_later"]["source"] = p["source"]
V["each Q4 print's gross revenue read from the release date"] = (f, engine0, B)
# 8. a five-year P/E window
V["a five-year P/E window"] = (facts0, engine0, variant_module(
    ('d > minus_years(as_of, 10) and (not h', 'd > minus_years(as_of, 5) and (not h'),
    ('    assert window[0] >= h["listing"], "the window never starts before the listing"\n', '')))
# 9-10. every signal at its BEAR value, or at its XBULL value (on the None-tolerant engine; the builder's own n/r switch turned off)
NOSWITCH = variant_module(('        engine = nr_engine(engine)     # the None-tolerant copy (ma2_engine.py.tmpl; sensitivity variants carry over)\n',
                           '        pass\n'))
for tag, idx in (("BEAR", 2), ("XBULL", 5)):
    e = B.nr_engine(engine0)
    for key in ("sales_pct", "opex_gap_pp", "receivables_gap_pp"):
        line = next(l for l in e.split("\n") if f'float(LATEST["{key}"])' in l)
        vals = line.split("(")[1].split(",")
        e = e.replace(f'float(LATEST["{key}"])', vals[idx].strip(), 1)
    e = e.replace('_f(LATEST["net_to_gross_bp"])', {"BEAR": "-660.0", "XBULL": "50.0"}[tag], 1)
    e = e.replace('float(LATEST["op_margin_bp"])', {"BEAR": "-1440.0", "XBULL": "700.0"}[tag], 1)
    V[f"every signal at its {tag} value"] = (facts0, e, NOSWITCH)
res = {}
for name, (f, e, mod) in V.items():
    r = classify_all(f, e, name.split()[0] + str(len(res)), mod)
    res[name] = diff(base, r)
    print(f"{name}: {res[name][0]} classes, {res[name][1]} tiers, {res[name][2]}, {res[name][3]}")
json.dump({k: list(v) for k, v in res.items()}, open(os.path.join(OUT, "sens_ma_1821.json"), "w"), indent=1)
