#!/usr/bin/env python3
"""How far each MA 2014-2017 judgement call moves the classes: rebuild the 208 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/ma/sens_ma_1417.py <scratch-out>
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
dates = weekly_dates("2014-01-06", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 208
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
json.dump(base, open(os.path.join(OUT, "main_ma_1417.json"), "w"), indent=0)
V = {}
# a year a variant takes out of the history ('eps_excluded'), as the 2010-2013 sensitivity did
EXCL = (('            assert a["eps_normalized"] is not None, (p["quarter"], "an excluded Q4 year needs its encoding decided first")\n',
         '            if a["eps_normalized"] is None:\n'
         '                h.update(eps_excluded={**h.get("eps_excluded", {}), y: "a GAAP loss"})\n'),
        ('                     eps_normalized={**h["eps_normalized"], **rs, y: a["eps_normalized"]},',
         '                     eps_normalized={**{k: v for k, v in {**h["eps_normalized"], **rs}.items() if v is not None}, '
         '**({y: a["eps_normalized"]} if a["eps_normalized"] is not None else {})},'))
# GAAP on each figure's own share basis: the pre-split sources' years before the split, the split basis from the Q4 2013 release
GAAP_PRE = {"2005": 1.98, "2007": 8.00, "2009": 11.16, "2011": 14.85}
GAAP_POST = {"2012": 2.19, "2013": 2.56, "2015": 3.35, "2016": 3.69}


def gaap_facts(years_pre, years_post, exclude_early):
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        if v["published"] < "2013-02-15":
            continue
        e = v["eps_normalized"]
        for y, x in years_pre.items():
            if y in e:
                e[y] = 7.96 if y == "2007" else x
        post = years_post if v["published"] >= "2014-01-01" else ({"2012": 21.94} if "2012" in years_post else {})
        for y, x in post.items():          # the FY2012 vintage (2014-01-10 to 2014-02-07) holds FY2012 on the pre-split basis
            if y in e:
                e[y] = x
        if exclude_early:
            v["eps_excluded"] = {}
            for y, why in (("2006", "GAAP $0.37, a distorted year (the AAPL FY2002 test)"), ("2008", "GAAP, a loss")):
                if y in e:
                    e.pop(y)
                    v["eps_excluded"][y] = why
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and a["fy"] >= 2013:
            a["eps_normalized"] = {2013: 2.56, 2014: 3.10, 2015: 3.35, 2016: 3.69}[a["fy"]] if str(a["fy"]) in years_post or a["fy"] == 2014 \
                else a["eps_normalized"]
            if a["fy"] == 2013 and "2012" in years_post:
                a["restates"] = {"2012": {"eps_normalized": 2.19, "note": "GAAP"}}
    return f


# 1. GAAP throughout (the special items read as recurring), the earlier years as the 2010-2013 sensitivity read them: FY2006 distorted
#    and FY2008 a loss, both excluded; FY2005 $1.98, FY2007 $7.96, FY2009 $11.16, FY2011 $14.85, FY2012 $2.19, FY2013 $2.56, FY2015
#    $3.35, FY2016 $3.69
V["GAAP EPS throughout (FY2006 distorted, FY2008 a loss, both excluded)"] = (gaap_facts(GAAP_PRE, GAAP_POST, True), engine0,
                                                                              variant_module(*EXCL))
# 2. the 2011-2016 litigation provisions and the 2015 pension termination read as recurring: FY2011-FY2013, FY2015, FY2016 at GAAP
V["FY2011-FY2016 at GAAP (the provisions and the pension termination read as recurring)"] = (
    gaap_facts({"2011": 14.85}, GAAP_POST, False), engine0, B)
# 3. FY2012 kept at the company's $22.04 before the split ($2.204 on the split basis), not the Q4 2013 release's rounded $2.20
f = copy.deepcopy(facts0)
s12 = next(k for k, s in f["sources"].items() if s["title"] == "MasterCard Incorporated 8-K: Q4 2012 results (exhibits 99.1 and 99.2)")
for v in f["history_vintages"]:
    if v["published"] >= "2014-01-01" and "2012" in v["eps_normalized"]:
        v["eps_normalized"]["2012"], v["eps_sources"]["2012"] = 22.04, s12
for p in f["prints"]:
    if (p.get("fy_actual") or {}).get("fy") == 2013:
        p["fy_actual"].pop("restates")
V["FY2012 at $2.204 (the pre-split $22.04 divided, not the release's $2.20)"] = (f, engine0, B)
# 4. the prepaid program management fees revision unused until the FY2015 10-K (no restates_revenue)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    p.pop("restates_revenue", None)
V["the Q1 2015 revenue revision unused"] = (f, engine0, B)
# 5. the special items left in the prints' operating margin and expense signal
f = copy.deepcopy(facts0)
for p in f["prints"]:
    p["raw"]["special_m"] = p["raw"]["special_prior_m"] = 0.0
    p.update(B.derived_nr(p["raw"]))
V["special items left in the margin and expense signals"] = (f, engine0, B)
# 6. Q4 2016's gross revenue from the FY2016 10-K read from the release's date (2 dates; not public then: a hindsight reading)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p.get("gross_later"):
        p["gross_later"]["published"] = p["published"]
        p["gross_later"]["source"] = p["source"]     # (the builder refuses a 10-K source before its date: the reading is hindsight)
V["Q4 2016's gross revenue read from the release date"] = (f, engine0, B)
# 7. the investment community meetings' objectives read as BASE's revenue range: 11-14% (the 2013-2015 objectives) for 2014-2015, and
#    from the 8-K of 2015-09-09 "low double-digits" read as 10-12% for 2016-2017
V["the multi-year objectives as BASE's revenue range"] = (facts0, engine0, variant_module(
    ('    fwd = [latest["sales_pct"]] * 2\n',
     '    fwd = ([10.0, 12.0] if cur_fy >= 2016 and as_of >= "2015-09-09" else [11.0, 14.0])\n')))
# 8. a five-year P/E window
V["a five-year P/E window"] = (facts0, engine0, variant_module(
    ('d > minus_years(as_of, 10) and (not h', 'd > minus_years(as_of, 5) and (not h'),
    ('    assert window[0] >= h["listing"], "the window never starts before the listing"\n', '')))
# 9-10. every signal at its BEAR value, or at its XBULL value (on the None-tolerant engine, which equals the main one where every signal
#       is reported; the builder's own n/r switch is turned off)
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
json.dump({k: list(v) for k, v in res.items()}, open(os.path.join(OUT, "sens_ma_1417.json"), "w"), indent=1)
