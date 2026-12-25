"""How far each encoding choice of the CVS series moves its classes and tiers, 2014-2017 (retro/README.md, "CVS 2014-2017"). Point-in-time outputs
only: no outcome is read. The helpers and the first variants are sens_cvs.py's, run on the dates of this range.

    python3 retro/generators/cvs/sens_cvs_2014.py <scratch>
"""
import multiprocessing, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
_s = open(os.path.join(HERE, "sens_cvs.py"), encoding="utf-8").read()
_s = _s.split("# 1. the merger and Longs quarters")[0] + "\n\n" + _s[_s.index("def growth(fn):"):_s.index("MQ = (")]
for a, b in (('weekly_dates("2008-01-01", "2009-12-31"', 'weekly_dates("2014-01-06", "2017-12-31"'), ("assert len(dates) == 105", "assert len(dates) == 208"),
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
V["no share-count term (the shares of the 2007 merger not read as dilution)"] = (facts0, engine0.replace(BB, "BUYBACK           = 0 * _cagr("), None)
CORAM = ("Q1 FY14", "Q2 FY14", "Q3 FY14", "Q4 FY14")
DEALS = ("Q3 FY15", "Q4 FY15", "Q1 FY16", "Q2 FY16", "Q3 FY16", "Q4 FY16")
V["every quarter's growth at same-store sales"] = (facts(growth(lambda p: p["comps_pct"] if p["published"] >= "2013-11-01" else None)), engine0, None)
V["the four Coram quarters' growth at same-store sales"] = (facts(growth(lambda p: p["comps_pct"] if p["quarter"] in CORAM else None)), engine0, None)
V["the six Omnicare and Target quarters' growth at same-store sales"] = (facts(growth(lambda p: p["comps_pct"] if p["quarter"] in DEALS else None)), engine0, None)


def years(new):
    """year: EPS, in every vintage and Q4 print of the range"""
    def f_(f):
        for v in f["history_vintages"]:
            for y, x in new.items():
                if str(y) in v["eps_normalized"]:
                    v["eps_normalized"][str(y)] = x
        for p in f["prints"]:
            a = p.get("fy_actual")
            if a and a["fy"] in new:
                a["eps_normalized"] = new[a["fy"]]
    return f_


def gaap(f):
    for v in f["history_vintages"]:
        v["eps_normalized"] = dict(v["eps_gaap"])


V["every year at reported EPS (2001 $1.00 before the split)"] = (facts(gaap), engine0, None)
# the company's adjusted EPS (amortization added back; one-offs out from its fourth quarter 2014 basis) and its ranges, by the release that gives them
ADJ_Y = {2006: 1.72, 2007: 2.07, 2008: 2.44, 2009: 2.74, 2010: 2.69, 2011: 2.80, 2012: 3.43, 2013: 3.96, 2014: 4.49, 2015: 5.16, 2016: 5.84}
ADJ = {("2013-02-06", 2013): (3.86, 4.00), ("2013-05-01", 2013): (3.89, 4.00), ("2013-08-06", 2013): (3.90, 3.96), ("2013-11-05", 2013): (3.94, 3.97),
       ("2014-02-11", 2014): (4.36, 4.50), ("2014-05-02", 2014): (4.36, 4.50), ("2014-08-05", 2014): (4.43, 4.51), ("2014-11-04", 2014): (4.47, 4.50),
       ("2015-02-10", 2015): (5.05, 5.19), ("2015-05-01", 2015): (5.08, 5.19), ("2015-08-04", 2015): (5.11, 5.18), ("2015-10-30", 2015): (5.14, 5.18),
       ("2016-02-09", 2016): (5.73, 5.88), ("2016-05-03", 2016): (5.73, 5.88), ("2016-08-02", 2016): (5.81, 5.89), ("2016-11-08", 2016): (5.77, 5.83), ("2016-12-15", 2016): (5.77, 5.83),
       ("2017-02-09", 2017): (5.77, 5.93), ("2017-05-02", 2017): (5.77, 5.93), ("2017-08-08", 2017): (5.83, 5.93), ("2017-11-06", 2017): (5.87, 5.91)}
# the amortization of each year after tax, a share: $486M, $494M, $518M, $611M and $795M at the adjusted rates; 2017 at the 2016 amount on fewer shares
AMORT = {2012: 0.23, 2013: 0.25, 2014: 0.27, 2015: 0.33, 2016: 0.45, 2017: 0.48}


def adjusted(less, first):
    """every year from `first` and every range of 2013-2017 on the adjusted figure less `less`"""
    def f_(f):
        years({y: round(x - less.get(y, 0), 2) for y, x in ADJ_Y.items() if y >= first})(f)
        for g_ in f["guides"]:
            if (g_["published"], g_["fy"]) in ADJ:
                g_["eps_guide"] = [round(x - less.get(g_["fy"], 0), 2) for x in ADJ[g_["published"], g_["fy"]]]
    return f_


V["2006-2017 on the company's adjusted EPS, amortization added back"] = (facts(adjusted({}, 2006)), engine0, None)
V["2012-2017 without the one-offs (adjusted EPS less the amortization after tax)"] = (facts(adjusted(AMORT, 2012)), engine0, None)


def recast_inv(f):                               # the year-end 2012 inventory moved from 10,759 to 11,032 when prescriptions came to count at pick-up
    for p in f["prints"]:
        if p["quarter"] in ("Q1 FY14", "Q2 FY14", "Q3 FY14"):
            p["raw"]["inv_prior_m"] += 11032 - 10759
            p["inventory_pct"] = round((p["raw"]["inv_m"] / p["raw"]["inv_prior_m"] - 1) * 100, 1)
            p["inventory_gap_pp"] = round(p["inventory_pct"] - p["sales_pct"], 1)


V["the year-ago inventories of Q1 to Q3 FY14 raised by the recast of year-end 2012"] = (facts(recast_inv), engine0, None)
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
