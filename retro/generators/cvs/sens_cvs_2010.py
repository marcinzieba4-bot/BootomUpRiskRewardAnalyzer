"""How far each encoding choice of the CVS series moves its classes and tiers, 2010-2013 (retro/README.md, "CVS 2010-2013"). Point-in-time outputs
only: no outcome is read. The helpers and the first variants are sens_cvs.py's, run on the dates of this range.

    python3 retro/generators/cvs/sens_cvs_2010.py <scratch>
"""
import multiprocessing, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
_s = open(os.path.join(HERE, "sens_cvs.py"), encoding="utf-8").read()
_s = _s.split("# 1. the merger and Longs quarters")[0] + "\n\n" + _s[_s.index("def growth(fn):"):_s.index("MQ = (")]
for a, b in (('weekly_dates("2008-01-01", "2009-12-31"', 'weekly_dates("2010-01-04", "2013-12-31"'), ("assert len(dates) == 105", "assert len(dates) == 209"),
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
UAM = ("Q2 FY11", "Q3 FY11", "Q4 FY11", "Q1 FY12")
V["every quarter's growth at same-store sales"] = (facts(growth(lambda p: p["comps_pct"] if p["published"] >= "2010-01-01" else None)), engine0, None)
V["the four Medicare Part D acquisition quarters' growth at same-store sales"] = (facts(growth(lambda p: p["comps_pct"] if p["quarter"] in UAM else None)), engine0, None)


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
V["2009 and 2010 without the tax benefits ($2.44, $2.47)"] = (facts(years({2009: 2.44, 2010: 2.47})), engine0, None)
V["2012 without the loss on early extinguishment of debt ($3.20)"] = (facts(years({2012: 3.20})), engine0, None)
ADJ = {"2010-05-04": (2.77, 2.84), "2010-11-03": (2.68, 2.70), "2011-02-03": (2.72, 2.82), "2011-05-05": (2.72, 2.82), "2011-08-04": (2.75, 2.81), "2011-11-03": (2.77, 2.81),
       "2012-02-08": (3.18, 3.28), "2012-05-02": (3.23, 3.33), "2012-08-07": (3.32, 3.38), "2012-11-06": (3.38, 3.41), "2013-02-06": (3.86, 4.00), "2013-05-01": (3.89, 4.00),
       "2013-08-06": (3.90, 3.96), "2013-11-05": (3.98, 4.01)}


def adj(f):
    years({2006: 1.72, 2007: 2.07, 2008: 2.44, 2009: 2.74, 2010: 2.69, 2011: 2.80, 2012: 3.27})(f)
    for g_ in f["guides"]:
        if g_["published"] in ADJ:
            g_["eps_guide"] = list(ADJ[g_["published"]])
        if g_["published"] == "2010-07-28":
            g_.update(eps_guide=[2.68, 2.73], eps_guide_note="test")
        if g_["published"] == "2009-08-04":
            g_["eps_guide"] = [2.59, 2.64]
        if g_["published"] == "2009-11-05":
            g_.update(eps_guide=[2.61, 2.64], eps_guide_note="test")


V["2006-2013 on the company's adjusted EPS, amortization added back"] = (facts(adj), engine0, None)


def q2fy10(f):                                   # the July 2010 release's own table: pre-tax income 5,673-5,865 less tax at 39.7-40.3%, plus 4, over 1,375-1,380 shares
    for g_ in f["guides"]:
        if g_["published"] == "2010-07-28":
            g_.update(eps_guide=[round((5673 * (1 - 2421 / 6098) + 4) / 1375, 2), round((5865 * (1 - 2539 / 6300) + 4) / 1380, 2)], eps_guide_note="test")


V["fiscal 2010 GAAP EPS worked out from the July 2010 table ($2.49-2.54)"] = (facts(q2fy10), engine0, None)


def noset(f):
    for g_ in f["guides"]:
        if g_["published"] == "2013-11-05":
            g_["eps_guide"] = [3.69, 3.72]


V["the fiscal 2013 guide without the legal settlement ($3.69-3.72)"] = (facts(noset), engine0, None)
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
