"""How far each encoding choice of the CVS series moves its classes and tiers, 2022-2026 (retro/README.md, "CVS 2022-2026"). Point-in-time outputs
only: no outcome is read. The helpers are sens_cvs.py's and sens_cvs_2018.py's, run on the dates of this range.

    python3 retro/generators/cvs/sens_cvs_2022.py <scratch>
"""
import multiprocessing, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
_s = open(os.path.join(HERE, "sens_cvs_2018.py"), encoding="utf-8").read()
_h, _t = _s.index('AETNA = ("Q4 FY18"'), _s.index("def both(*fns):")
_y0, _y1 = _s.index("def years(new):"), _s.index('V["fiscal 2017 without the $1.5 billion')
_u0, _u1 = _s.index("def unscored(keys, quarters):"), _s.index("ALLQ = AETNA")
_w0 = _s.index('V["no ECOMMERCE watch"]')
_s = _s[:_h] + _s[_t:_s.index('V["the five Aetna quarters')] + _s[_y0:_y1] + _s[_u0:_u1] + _s[_w0:]
_s = _s.replace("""if __name__ == "__main__":""", "if False:")
for a, b in (("""'weekly_dates("2018-01-01", "2021-12-31"'""", """'weekly_dates("2022-01-03", "2026-12-18"'"""), ('"assert len(dates) == 209"', '"assert len(dates) == 259"')):
    assert _s.count(a) == 1, a
    _s = _s.replace(a, b)
exec(compile(_s, os.path.join(HERE, "sens_cvs_2018.py"), "exec"))
FROM = "2021-11-01"


def drop(*keys, pubs=None):
    """the fields of the range's guides out (every guide, or those of these days)"""
    def f_(f):
        for g_ in f["guides"]:
            if g_["published"] >= "2021-12-09" and (pubs is None or g_["published"] in pubs):
                for k in keys:
                    g_.pop(k, None)
    return f_


REV = ("rev_guide", "rev_guide_usd_b", "rev_guide_note")
V["every quarter's growth at same-store sales, no revenue guide"] = (facts(both(growth(lambda p: p["comps_pct"] if p["published"] >= FROM else None), drop(*REV))), engine0, None)
V["no revenue guide used (the latest quarter's growth on every date)"] = (facts(drop(*REV)), engine0, None)
ACQ = ("Q2 FY23", "Q3 FY23", "Q4 FY23", "Q1 FY24")
V["the four Signify Health and Oak Street Health quarters' growth at same-store sales, the December 2023 guide out"] = (facts(both(growth(lambda p: p["comps_pct"] if p["quarter"] in ACQ else None), drop(*REV, pubs=["2023-12-05"]))), engine0, None)


def bound(eps=(), rev=()):
    """'at least' figures read as point guides"""
    def f_(f):
        for g_ in f["guides"]:
            k = (g_["published"], g_["fy"])
            if k in dict(eps):
                g_.update(eps_guide=[dict(eps)[k]] * 2, eps_guide_note="test")
                g_.pop("fy_words", None)
            if k in dict(rev):
                g_.update(rev_guide_usd_b=[dict(rev)[k]] * 2, rev_guide_note="test")
    return f_


V["the 'at least' EPS figures of 2024 and November 2026 read as guides"] = (facts(bound(eps=((("2024-02-07", 2024), 7.06), (("2024-05-01", 2024), 5.64), (("2026-11-04", 2026), 6.98)))), engine0, None)
V["the 'at least' revenue figures read as guides"] = (facts(bound(rev=((("2023-12-05", 2024), 366.0), (("2025-12-09", 2025), 400.0), (("2025-12-09", 2026), 400.0), (("2026-05-06", 2026), 405.0), (("2026-08-05", 2026), 414.0),
                                                                    (("2026-11-04", 2026), 420.0)))), engine0, None)
V["the withdrawal of October 2024 not used ($4.95-5.20 standing)"] = (facts(lambda f: f.update(guides=[g_ for g_ in f["guides"] if g_["published"] != "2024-10-18"])), engine0, None)
V["the guided losses of October and December 2025 not used ($3.84-3.94 standing)"] = (facts(drop("eps_guide", "eps_guide_note", pubs=["2025-10-29"])), engine0, ("if ge and sum(ge[\"eps_guide\"]) <= 0 else None", "if False else None"))
_f = V["the guided losses of October and December 2025 not used ($3.84-3.94 standing)"][0]
for g_ in _f["guides"]:
    if g_["published"] == "2025-12-09" and g_["fy"] == 2025:
        g_.pop("eps_guide")
V["the November 2022 range without the charges ($7.23-7.43 standing)"] = (facts(guide_at({("2022-11-02", 2022): (7.23, 7.43)})), engine0, None)
V["2022 kept at GAAP ($3.14, then $3.26)"] = (facts(years({2022: 3.26})), engine0, None)
V["2025 kept at GAAP ($1.39)"] = (facts(years({2025: 1.39})), engine0, None)
V["2022 and 2025 both kept at GAAP"] = (facts(years({2022: 3.26, 2025: 1.39})), engine0, None)
V["2022 in at the test's own $8.00 and 2025 at $5.28 without their one-offs (worked out here)"] = (facts(years({2022: 8.00, 2025: 5.28})), engine0, None)
# the company's adjusted EPS (amortization added back, one-offs out) and its ranges, by the release that gives them
ADJ_Y = {2012: 3.43, 2013: 3.96, 2014: 4.49, 2015: 5.16, 2016: 5.84, 2017: 5.90, 2018: 7.08, 2019: 7.08, 2020: 7.50, 2021: 8.40, 2022: 8.69, 2023: 8.74, 2024: 5.42, 2025: 6.75}
ADJ = {("2021-11-03", 2021): (7.90, 8.00), ("2021-11-18", 2021): (7.90, 8.00), ("2021-12-09", 2021): (8.00, 8.00), ("2021-12-09", 2022): (8.10, 8.30), ("2022-01-11", 2021): (8.33, 8.38), ("2022-02-09", 2022): (8.10, 8.30),
       ("2022-05-04", 2022): (8.20, 8.40), ("2022-08-03", 2022): (8.40, 8.60), ("2022-11-02", 2022): (8.55, 8.65), ("2023-02-08", 2023): (8.70, 8.90), ("2023-05-03", 2023): (8.50, 8.70), ("2023-08-02", 2023): (8.50, 8.70),
       ("2023-11-01", 2023): (8.50, 8.70), ("2023-12-05", 2023): (8.50, 8.70), ("2024-08-07", 2024): (6.40, 6.65), ("2025-02-12", 2025): (5.75, 6.00), ("2025-05-01", 2025): (6.00, 6.20), ("2025-07-31", 2025): (6.30, 6.40),
       ("2025-10-29", 2025): (6.55, 6.65), ("2025-12-09", 2025): (6.60, 6.70), ("2025-12-09", 2026): (7.00, 7.20), ("2026-02-10", 2026): (7.00, 7.20), ("2026-05-06", 2026): (7.30, 7.50), ("2026-08-05", 2026): (7.90, 8.10)}
# the amortization of each year after tax, a share (2021-2025 at the adjusted rates, 2026 the gap between the two ranges)
AMORT = {2012: 0.23, 2013: 0.25, 2014: 0.27, 2015: 0.33, 2016: 0.45, 2017: 0.49, 2018: 0.71, 2019: 1.38, 2020: 1.33, 2021: 1.27, 2022: 1.03, 2023: 1.14, 2024: 1.20, 2025: 1.17, 2026: 1.06}


def adjusted(less):
    return both(years({y: round(x - less.get(y, 0), 2) for y, x in ADJ_Y.items()}), guide_at({k: tuple(round(x - less.get(k[1], 0), 2) for x in v) for k, v in ADJ.items()}))


V["every year on the company's adjusted EPS, amortization added back, 2018, 2022 and 2025 in"] = (facts(adjusted({})), engine0, None)
V["every year without the one-offs (adjusted EPS less the amortization after tax), 2018, 2022 and 2025 in"] = (facts(adjusted(AMORT)), engine0, None)
ALL = tuple(f"Q{q} FY{y}" for y in range(21, 27) for q in (1, 2, 3, 4))
V["gross margin not scored (at BASE)"] = (facts0, unscored(["gross_margin_bp"], ALL), None)
V["operating margin not scored in the quarters of the charges and a year after (Q3 FY22, Q3 FY23, Q3 FY25, Q3 FY26, at BASE)"] = (facts0, unscored(["op_margin_bp"], ("Q3 FY22", "Q3 FY23", "Q3 FY25", "Q3 FY26")), None)
V["the recast of May 2023 not used"] = (facts(lambda f: f.update(history_vintages=[v for v in f["history_vintages"] if v["published"] != "2023-05-25"])), engine0, None)

if __name__ == "__main__":
    with multiprocessing.get_context("fork").Pool(4) as pool:
        for line in pool.imap(one, range(len(V))):
            print(line, flush=True)
