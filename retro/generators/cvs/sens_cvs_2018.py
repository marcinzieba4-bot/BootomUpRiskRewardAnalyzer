"""How far each encoding choice of the CVS series moves its classes and tiers, 2018-2021 (retro/README.md, "CVS 2018-2021"). Point-in-time outputs
only: no outcome is read. The helpers and the first variants are sens_cvs.py's, run on the dates of this range.

    python3 retro/generators/cvs/sens_cvs_2018.py <scratch>
"""
import multiprocessing, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
_s = open(os.path.join(HERE, "sens_cvs.py"), encoding="utf-8").read()
_s = _s.split("# 1. the merger and Longs quarters")[0] + "\n\n" + _s[_s.index("def growth(fn):"):_s.index("MQ = (")]
for a, b in (('weekly_dates("2008-01-01", "2009-12-31"', 'weekly_dates("2018-01-01", "2021-12-31"'), ("assert len(dates) == 105", "assert len(dates) == 209"),
             ("base = classify_all(facts0, engine0, \"main\")", "base = classify_par(facts0, engine0)")):
    assert _s.count(a) == 1, a
    _s = _s.replace(a, b)


def classify_par(f, e):
    """the main case, one process for each quarter of the dates"""
    global _job
    all_dates = list(dates)

    def _job(k):
        dates[:] = all_dates[k::4]
        return classify_all(f, e, f"main{k}")
    with multiprocessing.get_context("fork").Pool(4) as pool:
        res = pool.map(_call, range(4))
    r = {d: v for part in res for d, v in part.items()}
    return {d: r[d] for d in all_dates}


def _call(k):
    return _job(k)


exec(compile(_s, os.path.join(HERE, "sens_cvs.py"), "exec"))

BB = "BUYBACK           = _cagr("
assert engine0.count(BB) == 1
V["no share-count term "] = (facts0, engine0.replace(BB, "BUYBACK           = 0 * _cagr("), None)
AETNA = ("Q4 FY18", "Q1 FY19", "Q2 FY19", "Q3 FY19", "Q4 FY19")          # the quarters that compare the insurer with a year without it (or with five weeks of it)
FROM = "2017-11-01"


def drop_rev(pubs, words=False):
    """the filed revenue guides of these days out"""
    def f_(f):
        for g_ in f["guides"]:
            if g_["published"] in pubs:
                for k in ("rev_guide", "rev_guide_usd_b", "rev_guide_note"):
                    g_.pop(k, None)
    return f_


def both(*fns):
    def f_(f):
        for fn in fns:
            fn(f)
    return f_


V["the five Aetna quarters' growth at same-store sales, the 2019 revenue guide out"] = (facts(both(growth(lambda p: p["comps_pct"] if p["quarter"] in AETNA else None), drop_rev(["2019-06-04"]))), engine0, None)
V["every quarter's growth at same-store sales, no revenue guide"] = (facts(both(growth(lambda p: p["comps_pct"] if p["published"] >= FROM else None), drop_rev(["2018-01-04", "2019-06-04"]))), engine0, None)
V["the 2018 revenue guide not used"] = (facts(drop_rev(["2018-01-04"])), engine0, None)
V["the 2019 dollar revenue guide not used"] = (facts(drop_rev(["2019-06-04"])), engine0, None)


def at_least(f):
    for g_ in f["guides"]:
        if g_["published"] == "2021-12-09" and g_["fy"] == 2021:
            g_.update(rev_guide_usd_b=[290.3, 290.3], rev_guide_note="test")


V["the 2021 bound of $290.3 billion read as a revenue guide"] = (facts(at_least), engine0, None)


def years(new):
    """year: EPS, in every vintage and Q4 print of the range; an excluded year given a figure returns"""
    def f_(f):
        for v in f["history_vintages"]:
            for y, x in new.items():
                if str(y) in v["eps_normalized"] or str(y) in v.get("eps_excluded", {}):
                    v["eps_normalized"][str(y)] = x
                    v.get("eps_excluded", {}).pop(str(y), None)
            v["eps_normalized"] = dict(sorted(v["eps_normalized"].items()))
        for p in f["prints"]:
            a = p.get("fy_actual")
            if a and a["fy"] in new:
                a["eps_normalized"] = new[a["fy"]]
    return f_


def guide_at(new):
    def f_(f):
        for g_ in f["guides"]:
            if (g_["published"], g_["fy"]) in new:
                g_["eps_guide"] = list(new[g_["published"], g_["fy"]])
                g_.setdefault("eps_guide_note", "test")
    return f_


V["fiscal 2017 without the $1.5 billion tax benefit ($4.98, worked out here)"] = (facts(years({2017: 4.98})), engine0, None)
IMP = {("2018-08-08", 2018): (5.25, 5.35), ("2018-11-06", 2018): (5.25, 5.35)}       # the range plus the $3.85 a share the release states
V["the 2018 guides of August and November without the goodwill impairment ($5.25-5.35, worked out here)"] = (facts(guide_at(IMP)), engine0, None)
S21 = {("2021-11-03", 2021): (6.46, 6.56), ("2021-11-18", 2021): (6.46, 6.56), ("2021-12-09", 2021): (6.50, 6.61)}      # plus $0.33 of goodwill and $0.67 of store impairments
V["the 2021 guides of November and December without the impairments (worked out here)"] = (facts(guide_at(S21)), engine0, None)
# the company's adjusted EPS (amortization added back, one-offs out) and its ranges, by the release that gives them
ADJ_Y = {2008: 2.44, 2009: 2.74, 2010: 2.69, 2011: 2.80, 2012: 3.43, 2013: 3.96, 2014: 4.49, 2015: 5.16, 2016: 5.84, 2017: 5.90, 2018: 7.08, 2019: 7.08, 2020: 7.50}
ADJ = {("2017-11-06", 2017): (5.87, 5.91), ("2018-05-02", 2018): (6.87, 7.08), ("2018-08-08", 2018): (6.98, 7.08), ("2018-11-06", 2018): (6.98, 7.08), ("2019-02-20", 2019): (6.68, 6.88),
       ("2019-05-01", 2019): (6.75, 6.90), ("2019-06-04", 2019): (6.75, 6.90), ("2019-08-07", 2019): (6.89, 7.00), ("2019-11-06", 2019): (6.97, 7.05), ("2020-02-12", 2020): (7.04, 7.17),
       ("2020-05-06", 2020): (7.04, 7.17), ("2020-08-05", 2020): (7.14, 7.27), ("2020-09-15", 2020): (7.14, 7.27), ("2020-11-06", 2020): (7.35, 7.45), ("2021-02-16", 2021): (7.39, 7.55),
       ("2021-05-04", 2021): (7.56, 7.68), ("2021-08-04", 2021): (7.70, 7.80), ("2021-11-03", 2021): (7.90, 8.00), ("2021-11-18", 2021): (7.90, 8.00), ("2021-12-09", 2021): (8.00, 8.00)}
# the amortization of each year after tax, a share (2018: $1,006M; 2019: $2,436M; 2020: $2,341M; 2021: $2,260M as guided, at the adjusted rates)
AMORT = {2012: 0.23, 2013: 0.25, 2014: 0.27, 2015: 0.33, 2016: 0.45, 2017: 0.49, 2018: 0.71, 2019: 1.38, 2020: 1.33, 2021: 1.27}


def adjusted(less, first):
    y_ = years({y: round(x - less.get(y, 0), 2) for y, x in ADJ_Y.items() if y >= first})
    return both(y_, guide_at({k: tuple(round(x - less.get(k[1], 0), 2) for x in v) for k, v in ADJ.items()}))


V["2008-2021 on the company's adjusted EPS, amortization added back, 2018 in at $7.08"] = (facts(adjusted({}, 2008)), engine0, None)
V["2012-2021 without the one-offs (adjusted EPS less the amortization after tax), 2018 in at $6.37"] = (facts(adjusted(AMORT, 2012)), engine0, None)
V["only 2018 in, at that $6.37"] = (facts(years({2018: 6.37})), engine0, None)


def unscored(keys, quarters):
    e = engine0
    for k in keys:
        x = f'float(LATEST["{k}"])'
        assert e.count(x) >= 1, k
        e = e.replace(x + ", True", f'(None if LATEST["quarter"] in {quarters!r} else {x}), True').replace(x + ", False", f'(None if LATEST["quarter"] in {quarters!r} else {x}), False')
    return e


ALLQ = AETNA + tuple(f"Q{q} FY{y}" for y in (20, 21) for q in (1, 2, 3, 4))
V["gross margin not scored while Aetna is new (five quarters, at BASE)"] = (facts0, unscored(["gross_margin_bp"], AETNA), None)
V["the four whole-company signals not scored while Aetna is new (five quarters, at BASE)"] = (facts0, unscored(["gross_margin_bp", "sales_pct", "inventory_gap_pp", "op_margin_bp"], AETNA), None)
V["gross margin not scored from the Q4 FY18 print on (at BASE)"] = (facts0, unscored(["gross_margin_bp"], ALLQ), None)
V["the segment recast of August 2019 not used"] = (facts(lambda f: f.update(history_vintages=[v for v in f["history_vintages"] if "base_published" not in v])), engine0, None)
V["no ECOMMERCE watch"] = (facts(lambda f: f.update(events=[])), engine0, ("assert h.get(\"why_theme_tail\")", "assert True or h.get(\"why_theme_tail\")"))
V["a five-year P/E window"] = (facts0, engine0, ("if d > minus_years(as_of, 10) and", "if d > minus_years(as_of, 5) and"))
FL = "EPP_MIN_PE = float(math.floor(_median([pe for _, pe, _ in YEARLY_MIN_PE])))"
assert engine0.count(FL) == 1
V["the EPP floor at the 10th-percentile P/E"] = (facts0, engine0.replace(FL, 'EPP_MIN_PE = float(math.floor(PE_PCTL["p10"]))'), None)
for lab, k in (("BEAR", 0), ("XBULL", 3)):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for sig, key in (("comps", 'LATEST["comps_pct"]'), ("gross_margin", 'float(LATEST["gross_margin_bp"])'), ("revenue", 'float(LATEST["sales_pct"])'),
                     ("inventory_gap", 'float(LATEST["inventory_gap_pp"])'), ("op_margin", 'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])')):
        assert blk.count(key) == 1, key
        blk = blk.replace(key, str(float(B.ENGINE_THRESHOLDS[sig][k])))
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], None)


def one(i):
    name = list(V)[i]
    f, e, sub = V[name]
    c, t, mv, span = diff(base, classify_all(f, e, f"v{i}", variant_module(*sub) if sub else B))
    return f"{name}: {c} classes, {t} tiers {mv} {span or ''}"


if __name__ == "__main__":
    with multiprocessing.get_context("fork").Pool(4) as pool:
        for line in pool.imap(one, range(len(V))):
            print(line, flush=True)
