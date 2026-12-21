#!/usr/bin/env python3
"""Generate retro/facts/ABBV.json (AbbVie Inc., CIK 1551152, NYSE: ABBV) for 2008-2013 from the filings.

The discipline of gen_pm.py (retro/README.md, "ABBV"): each figure from its own row by label under an anchored heading, each quoted
sentence asserted present in its own filing, every derived figure (growth rate, margin, one-off test, rule-T value) computed here,
never typed, and a verbatim checklist written. AbbVie Inc. became an independent company on 2013-01-01, when Abbott Laboratories
distributed all of its shares, and its common stock began "regular-way" trading on the NYSE on 2013-01-02, so the sheet holds no fact
before its Form 10: the Form 10/A No. 6 information statement and the final information statement filed with the 8-K of 2013-01-02 (no
historical earnings per share: "N/A" beside each historical period, pro forma figures only, unused), the FY2012 10-K (the first filing
that prints AbbVie's earnings per share for whole years, 2008-2012 on the 1,577 million shares distributed), the Q1-Q3 2013 earnings
releases with their GAAP and adjusted guidance, the 10-Qs' dividend and repurchase sentences, the filings' own words for the durability
call, and the rule-T values of the filings public on the first buildable date (2013-03-15: the Form 10's and the 10-K's statements).
Run:

    python3 retro/tools/edgar.py index 1551152 <dir>
    python3 retro/tools/edgar.py fetch 1551152 <dir> --from 2012-06-01 --to 2013-12-31 --forms 10-12B 10-12B/A 8-K 8-K/A 10-K 10-K/A 10-Q S-1 S-1/A
    python3 -I retro/generators/abbv/gen_abbv.py --filings <dir> [--out retro/facts/ABBV.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_abbv.json

Later ranges (2014-2017 on) append with their own gen_abbv_<range>.py, asserting this sheet's facts unchanged (the PM, PYPL and TRGP
pattern): the sheet's lists are ordered by date and every key a later batch needs is already present (empty where unused).
"""
import argparse
import datetime as dt
import glob
import json
import math
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True, help="folder edgar.py wrote (allrows.json, tenk/, tenq/, eightk/, other/); outside the repo")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/ABBV.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_abbv.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
CUT = "2013-12-31"
CIK = 1551152
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("^GSPC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK, TEXT = {}, {}


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def path(acc, pattern):
    hits = [p for sub in ("tenk", "eightk", "tenq", "other") for p in glob.glob(os.path.join(SP, sub, acc, pattern))]
    assert len(hits) == 1, (acc, pattern, hits)
    return hits[0]


def lines(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            TEXT[p] = [norm(x) for x in fh.read().split("\n")]
    return TEXT[p]


def quote(p, s):
    assert norm(s) in norm(" ".join(lines(p))), (p, s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def num(c):
    c = c.strip().replace(",", "").replace("$", "").replace(" ", "")
    if c in ("--", "—", "-", "―", "–"):
        return 0.0
    neg = c.startswith("(") and c.endswith(")")
    return -float(c.strip("()")) if neg else float(c.strip("()"))


def cells(x):
    """The numeric cells of a row (the label left out); percentages and the ')%' tails of split negatives are not numbers here."""
    out = []
    parts = x.split("|")[1:]
    for k, c in enumerate(parts):
        c = c.strip()
        nxt = parts[k + 1].strip() if k + 1 < len(parts) else ""
        if not c or c.endswith("%") or c.startswith(")") or nxt.startswith(")"):
            continue
        try:
            out.append(num(c))
        except ValueError:
            continue
    return out


def pcells(x):
    """The percentage cells of a row, as numbers ('(0.4%)' is -0.4; '--' is 0)."""
    out = []
    for c in x.split("|")[1:]:
        c = c.strip()
        m = re.fullmatch(r"(\()?(-?[\d.]+)%(\))?", c)
        if m:
            out.append(-float(m.group(2)) if m.group(1) else float(m.group(2)))
        elif c == "--":
            out.append(0.0)
    return out


def anchor(ls, after):
    if not after:
        return 0
    return next(i for i, x in enumerate(ls) if after.lower() in x.lower())


def rowline(p, labels, after=None, start=None):
    labels = (labels,) if isinstance(labels, str) else labels
    ls = lines(p)
    i0 = start if start is not None else anchor(ls, after)
    for i in range(i0, len(ls)):
        if ls[i].split("|")[0].strip() in labels:
            CHECK.setdefault(p, []).append(ls[i])
            return ls[i]
    raise AssertionError((p, labels, after))


def row(p, labels, after=None, n=None, start=None):
    v = cells(rowline(p, labels, after, start))
    assert n is None or len(v) >= n, (p, labels, v)
    return v


def published(acc):
    """The acceptance-time rule: accepted at or after 16:00 ET, the next trading day; otherwise that day."""
    r = FILINGS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if t.hour >= 16 or day not in TDAYS:
        day = next(d for d in TDAYS if d > day)
    assert r[0] <= CUT, acc
    when = "after the close" if t.hour >= 16 else ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session")
    return day, f"{t:%Y-%m-%d %H:%M} ET ({when})"


pct = lambda a, b: round(round((b / a - 1) * 100, 2), 1)
SOURCES = {}


def source(sid, acc, doc, title):
    day, filed = published(acc)
    SOURCES[sid] = {"published": day, "filed": filed, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/"
                           f"{os.path.basename(doc).split('__', 1)[1].replace('.rows.txt', '.htm')}"}
    return day


def one_off(fy, ni_m, eps, items, src):
    """The AAPL FY2002 test and its mirror on the items the filings list for the year (pre-tax as the filings state them, which
    overstates them): distorted when the listed charges exceed its net earnings (reported EPS under half the EPS without them) or the
    listed benefits exceed the earnings without them."""
    charges = sum(v for v in items.values() if v > 0)
    benefits = -sum(v for v in items.values() if v < 0)
    loss = eps <= 0
    distorted = (not loss) and (charges > ni_m if charges >= benefits else benefits > ni_m - benefits)
    return {"fy": fy, "net_income_m": ni_m, "listed_charges_m": charges, "listed_benefits_m": benefits, "items_m": items,
            "eps_gaap": eps, "loss": loss, "distorted": distorted, "kept": not loss and not distorted, "source": src}


# ── the information statements: the Form 10/A No. 6 and the final one filed with the 8-K of 2013-01-02 ─────────────────────────
F10_ACC = "0001047469-12-010903"
F10 = path(F10_ACC, "EX-99.1__*.rows.txt")
f10_day = source("ABBV1", F10_ACC, F10, "AbbVie Inc. Form 10, Amendment No. 6, exhibit 99.1 (information statement)")
quote(path(F10_ACC, "10-12B_A__*.rows.txt"), "Amendment No. 6 to")
IS_ACC = "0001047469-13-000017"
IS = path(IS_ACC, "EX-99.1__*.rows.txt")
is_day = source("ABBV2", IS_ACC, IS, "AbbVie Inc. 8-K of 2013-01-02 (Items 1.01, 5.02, 5.03, 5.05, 8.01), exhibit 99.1 (the final "
                                     "information statement)")


def info_vintage(p, sid, day, kind):
    SUM = "SUMMARY HISTORICAL AND UNAUDITED PRO FORMA"
    ns = row(p, "Net Sales", SUM, 7)
    ni = row(p, "Net earnings", SUM, 7)
    i_eps = next(i for i in range(anchor(lines(p), SUM), len(lines(p))) if lines(p)[i] == "Earnings per common share:")
    dil = rowline(p, "Diluted", start=i_eps)
    assert dil == "Diluted | 2.31 | N/A | N/A | 2.03 | N/A | N/A | N/A", dil
    # columns: pro forma nine months 2012, nine months 2012, nine months 2011, pro forma 2011, 2011, 2010, 2009
    assert ns == [13325, 13174, 12580, 17639, 17444, 15638, 14214] and ni == [3727, 3735, 2276, 3243, 3433, 4178, 4636], (ns, ni)
    periods = {str(y): {"issuer": "Abbott Laboratories' research-based pharmaceuticals business (combined statements)",
                        "start": f"{y}-01-01", "end": f"{y}-12-31", "months": 12, "revenue_m": ns[k], "net_income_m": ni[k],
                        "eps_diluted": None, "eps_basis": "no historical earnings per share ('N/A' in the information statement)",
                        "eps_pro_forma": 2.03 if y == 2011 else None}
               for y, k in ((2011, 4), (2010, 5), (2009, 6))}
    periods["2012-09"] = {"issuer": "Abbott Laboratories' research-based pharmaceuticals business (combined statements)",
                          "start": "2012-01-01", "end": "2012-09-30", "months": 9, "revenue_m": ns[1], "net_income_m": ni[1],
                          "eps_diluted": None, "eps_basis": "no historical earnings per share ('N/A'); nine months, not a year",
                          "eps_pro_forma": 2.31}
    return {"published": day, "source": sid, "kind": kind, "fy_label": "Form 10" if sid == "ABBV1" else "information statement",
            "periods": dict(sorted(periods.items())),
            "eps_note": quote(p, "The number of shares used to compute diluted earnings per share is based on the number of basic shares "
                                 "of AbbVie common stock as described in Note E above, plus incremental shares assuming exercise of "
                                 "dilutive outstanding options and restricted stock awards."),
            "eps_row": dil, "eps_normalized": {}, "eps_excluded": {}}


v_f10 = info_vintage(F10, "ABBV1", f10_day, "Form 10")
v_is = info_vintage(IS, "ABBV2", is_day, "information statement")
div_intent = quote(F10, "AbbVie expects that it will pay a regular cash dividend at an annual rate of $1.60 per share, starting with "
                        "the quarterly dividend to be paid in February 2013.")

# ── the FY2012 10-K (accepted 2013-03-15 15:05 ET, during the session): the first vintage with AbbVie's own EPS ───────────────
K_ACC = "0001047469-13-002827"
K = path(K_ACC, "10-K__*.rows.txt")
k_day = source("ABBV3", K_ACC, K, "AbbVie Inc. Form 10-K for fiscal 2012 (Item 6 Selected Financial Data, Item 7 MD&A, Item 8 statements)")
assert k_day == "2013-03-15"
SEL = "ITEM 6. SELECTED FINANCIAL DATA"
Y5 = [2012, 2011, 2010, 2009, 2008]
sel = {k: dict(zip(Y5, row(K, lab, SEL, 5))) for k, lab in (("ns", "Net sales"), ("ni", "Net earnings"),
                                                            ("eps", "Basic and diluted earnings per common share"),
                                                            ("sh", "Basic and diluted average shares outstanding(a)"))}
assert sel["eps"] == {2012: 3.35, 2011: 2.18, 2010: 2.65, 2009: 2.94, 2008: 2.57}
assert set(sel["sh"].values()) == {1577.0}
dist_q = quote(K, "On January 1, 2013, Abbott Laboratories distributed 1,577 million shares of AbbVie common stock. The computation of "
                  "basic and diluted shares for all periods through December 31, 2012 is calculated using the shares distributed on "
                  "January 1, 2013.")
ST = "Combined Statements of Earnings"
i_st = next(i for i, x in enumerate(lines(K)) if x == ST)
st = {k: dict(zip([2012, 2011, 2010], row(K, lab, None, 3, start=i_st)))
      for k, lab in (("ns", "Net sales"), ("cos", "Cost of products sold"), ("sga", "Selling, general and administrative"),
                     ("oi", "Operating earnings"), ("pti", "Earnings before income tax"), ("tax", "Income tax expense"),
                     ("ni", "Net earnings"))}
assert all(st["ns"][y] == sel["ns"][y] and st["ni"][y] == sel["ni"][y] for y in (2012, 2011, 2010))
# the Form 10's statement of earnings, in thousands: 2009 (the year before the 10-K's three)
i_f10st = next(i for i, x in enumerate(lines(F10)) if x == "Combined Statement of Earnings" and "(dollars in thousands)" in lines(F10)[i + 1])
f10st = {k: dict(zip([2011, 2010, 2009], [v / 1000 for v in row(F10, lab, None, 3, start=i_f10st)]))
         for k, lab in (("ns", "Net Sales"), ("cos", "Cost of products sold"), ("oi", "Operating Earnings"), ("pti", "Earnings Before Taxes"),
                        ("ni", "Net Earnings"))}
assert round(f10st["ns"][2009]) == 14214 and round(f10st["oi"][2010]) == st["oi"][2010]
# the 10-K's MD&A: U.S. and international net sales, with growth at constant currency rates (2011 and 2012)
i_ns = next(i for i, x in enumerate(lines(K)) if x == "Net Sales" and lines(K)[i + 1] == "Percent change")
us_row = rowline(K, "United States", start=i_ns)
in_row = rowline(K, "International", start=i_ns)
tot_row = rowline(K, "Net sales", start=i_ns)
us = dict(zip([2012, 2011, 2010], cells(us_row)))
intl = dict(zip([2012, 2011, 2010], cells(in_row)))
in_p = pcells(in_row)        # actual 2012, 2011; constant currency 2012, 2011
tot_p = pcells(tot_row)
assert in_p == [3.0, 16.0, 8.0, 12.0] and tot_p == [5.0, 12.0, 8.0, 9.0], (in_p, tot_p)
cc_q = quote(K, "The comparisons presented at constant currency rates reflect comparative local currency sales at the prior year's foreign "
                "exchange rates.")
# the Form 10's sales by country: 2009 U.S. net sales (Note 7)
i_geo = next(i for i, x in enumerate(lines(F10)) if x == "Net Sales to External Customers(a)")
us_f10 = dict(zip([2011, 2010, 2009], row(F10, "United States", None, 3, start=i_geo)))
assert us_f10[2011] == us[2011] and us_f10[2010] == us[2010]
us_q = quote(F10, "U.S. net sales increased 8.2 percent in 2011 and 10.7 percent in 2010.")
# items the filings list, for the one-off tests (pre-tax, as stated)
q_sga = quote(K, "SG&A expenses in 2012 and 2011 included litigation charges of $100 million and $1.5 billion, respectively, related to "
                 "the Depakote investigation.")
q_sep = quote(K, "Selling, general and administrative (SG&A) expenses in 2012 included $213 million of costs associated with the "
                 "separation of AbbVie from Abbott.")
q_rd = quote(K, "R&D expenses also included restructuring charges of $169 million in 2012 and $69 million in 2011.")
q_sol = quote(K, "SG&A expenses in 2011 and 2010 included $11 million and $56 million, respectively, related to restructuring and "
                 "integration projects associated with the 2010 acquisition of Solvay.")
q_tax = quote(K, "Income taxes in 2012 and 2011 included the recognition of tax benefits totaling approximately $195 million and $410 "
                 "million, respectively, as a result of favorable resolutions of various tax positions pertaining to prior years.")
q_tap = quote(F10, "Other (income) expense, net, for 2009 includes the derecognition of a contingent liability of $797 million associated "
                   "with the conclusion of the TAP Pharmaceutical Products Inc. joint venture in 2008.")
items = {2012: {"separation costs (SG&A)": 213, "Depakote litigation charge": 100, "restructuring charges (R&D)": 169,
                "tax benefits on prior-year positions": -195},
         2011: {"Depakote litigation charge": 1500, "restructuring charges (R&D)": 69, "Solvay restructuring and integration (SG&A)": 11,
                "tax benefits on prior-year positions": -410},
         2010: {"Solvay restructuring and integration (SG&A)": 56},
         2009: {"derecognition of the TAP contingent liability": -797},
         2008: {}}
tests = {str(y): one_off(y, sel["ni"][y], sel["eps"][y], items[y], "ABBV3" if y >= 2010 else "ABBV1" if y == 2009 else "ABBV3")
         for y in Y5}
assert all(t["kept"] for t in tests.values())
ocf = dict(zip([2012, 2011, 2010], row(K, "Operating activities", "FINANCIAL POSITION, LIQUIDITY AND CAPITAL RESOURCES", 3)))
capex = dict(zip([2012, 2011, 2010], row(K, "Acquisitions of property and equipment", None, 3)))
listing_q = quote(K, "AbbVie's Registration Statement on Form 10 was declared effective by the U.S. Securities and Exchange Commission on "
                     "December 7, 2012. AbbVie's common stock began trading \"regular-way\" under the ticker symbol \"ABBV\" on the New "
                     "York Stock Exchange on January 2, 2013.")
dist_q2 = quote(K, "On January 1, 2013, AbbVie became an independent company as a result of the distribution by Abbott Laboratories "
                   "(Abbott) of 100 percent of the outstanding common stock of AbbVie to Abbott's shareholders.")
business_q = quote(K, "AbbVie is a global, research-based biopharmaceutical company.")
humira_q = quote(K, "HUMIRA generates approximately 50 percent of AbbVie's sales.")
patent_q = quote(K, "The expiration or loss of patent protection and licenses may adversely affect AbbVie's future revenues and operating "
                    "income.")
biosim_q = quote(K, "AbbVie's biologic products may become subject to competition from biosimilars.")
lipid_q = quote(K, "Generic competition began in November 2012 for TriCor and is expected to begin in the second half of 2013 for Niaspan "
                   "and in the second half of 2013 or early 2014 for TRILIPIX.")
assert "cyclical" not in " ".join(lines(K)).lower() and "cloud" not in " ".join(lines(K)).lower()
nsy = sel["ns"]
v_k = {"published": k_day, "source": "ABBV3", "kind": "10-K", "fy_label": "FY12",
       "periods": {str(y): {"issuer": "AbbVie Inc. (before 2013 the combined statements of Abbott's research-based pharmaceuticals business)",
                            "start": f"{y}-01-01", "end": f"{y}-12-31", "months": 12, "revenue_m": nsy[y], "net_income_m": sel["ni"][y],
                            "eps_diluted": sel["eps"][y], "eps_basis": "basic and diluted EPS on the 1,577 million shares distributed",
                            "eps_pro_forma": None} for y in sorted(Y5)},
       "eps_basis": dist_q,
       "eps_normalized": {str(y): sel["eps"][y] for y in sorted(Y5)}, "eps_excluded": {},
       "one_off_tests": dict(sorted(tests.items())),
       "revenue_usd_b": {str(y): round(nsy[y] / 1000, 4) for y in sorted(Y5)},
       "diluted_shares_m": {},
       "distributed_shares_m": {str(y): sel["sh"][y] for y in sorted(Y5)},
       "op_margin": {str(y): round(st["oi"][y] / st["ns"][y] * 100, 2) for y in (2010, 2011, 2012)},
       "prev_fy_op_margin": round(st["oi"][2012] / st["ns"][2012] * 100, 2),
       "check_pretax_margin": round(st["pti"][2012] / st["ns"][2012] * 100, 2), "check_year": 2012,
       "tax_rate": round(st["tax"][2012] / st["pti"][2012], 4), "prev_fy_sales_growth": pct(nsy[2011], nsy[2012]),
       "fcf_b": round((ocf[2012] - abs(capex[2012])) / 1000, 3), "fcf_label": "FY12",
       "groups": [["United States", us[2012], pct(us[2011], us[2012])], ["International", intl[2012], pct(intl[2011], intl[2012])]],
       "groups_basis": "2012 net sales by region (the FY2012 10-K's MD&A)",
       "normalization": ("GAAP basic and diluted EPS on the 1,577 million shares Abbott distributed on 2013-01-01, as the FY2012 10-K "
                         "prints it for 2008-2012 (the PYPL and PM reading of a company's own pre-separation years on its distributed "
                         "shares); every year kept by the one-off tests on the items the filings list; no filing publishes a year "
                         "excluding only one-offs"),
       "revenue_note": "net sales, the FY2012 10-K's selected data (2008-2012)",
       "shares_note": ("the 10-K computes every year to 2012 on the 1,577 million shares distributed on 2013-01-01: not a count, so no "
                       "net buyback until AbbVie's own diluted share counts span two years (the PM and PYPL reading)"),
       "business_quote": business_q, "humira_quote": humira_q, "patent_quote": patent_q, "biosimilar_quote": biosim_q,
       "lipid_quote": lipid_q, "one_off_quotes": [q_sep, q_sga, q_rd, q_sol, q_tax, q_tap]}

# ── the prints: the 10-K's FY2012 (no earnings release was filed for Q4 2012), then the Q1-Q3 2013 releases ───────────────────
ADJ_WHY = "the adjusted figure excludes intangible asset amortization, which recurs every quarter: unused (the AVGO, PFE, V, LLY and AMGN rule)"
ADJ_WHY_IPRD = ("the adjusted figure excludes intangible asset amortization, which recurs every quarter, and acquired IPR&D, which "
                "recurs too: unused (the AVGO, PFE, V, LLY and AMGN rule)")


def derived(r):
    """A print's signal values from its raw figures (build_abbv.derived is the same function)."""
    gm = lambda n, c: (n - c) / n * 100
    om = lambda o, n: o / n * 100
    return {"sales_b": round(r["ns_m"] / 1000, 4), "sales_pct": pct(r["ns_prior_m"], r["ns_m"]),
            "gross_margin": round(gm(r["ns_m"], r["cos_m"]), 2),
            "gross_margin_bp": round((gm(r["ns_m"], r["cos_m"]) - gm(r["ns_prior_m"], r["cos_prior_m"])) * 100, 1),
            "op_margin": round(om(r["oi_m"], r["ns_m"]), 2),
            "op_margin_bp": round((om(r["oi_m"], r["ns_m"]) - om(r["oi_prior_m"], r["ns_prior_m"])) * 100, 1)}


prints = []
rfy = {"ns_m": st["ns"][2012], "ns_prior_m": st["ns"][2011], "cos_m": st["cos"][2012], "cos_prior_m": st["cos"][2011],
       "oi_m": st["oi"][2012], "oi_prior_m": st["oi"][2011], "pti_m": st["pti"][2012], "pti_prior_m": st["pti"][2011],
       "ni_m": st["ni"][2012], "eps_q": sel["eps"][2012], "eps_q_prior": sel["eps"][2011], "dil_sh_m": 1577.0,
       "us_m": us[2012], "us_prior_m": us[2011], "intl_m": intl[2012], "intl_prior_m": intl[2011]}
prints.append({"quarter": "FY2012", "fy": 2012, "q": 4, "published": k_day, "source": "ABBV3", "release": k_day,
               "release_time": SOURCES["ABBV3"]["filed"] + " (the 10-K: no Q4 2012 earnings release was filed)",
               "period_note": ("AbbVie filed no earnings release for Q4 2012 or the year: the latest reported period public is the "
                               "10-K's 2012, each signal the year against 2011"),
               "raw": rfy, **derived(rfy),
               "us_pct": pct(us[2011], us[2012]), "intl_pct": pct(intl[2011], intl[2012]), "intl_xc_pct": in_p[2],
               "sales_xc_pct": tot_p[2],
               "xc_note": ("at constant currency rates as the 10-K's MD&A states them, whole percents (net sales +8%, international +8%; "
                           f"reported {tot_p[0]:+g}% and {in_p[0]:+g}%): '{cc_q}'"),
               "shares_note": "the 1,577 million shares distributed on 2013-01-01 (display only)",
               "next_print": "Q1 2013 results (the release date was not yet public)",
               "guide": {"fy": 2013, "eps": None, "basis": "diluted", "none_given": (
                   "the 10-K gives no 2013 earnings per share guide: 'AbbVie expects that its effective income tax rate in 2013 will be "
                   "approximately 22 percent, excluding any discrete items.' and 'AbbVie expects to incur approximately $300 million of "
                   "net interest expense in 2013.' (components)"),
                   "quotes": [quote(K, "AbbVie expects that its effective income tax rate in 2013 will be approximately 22 percent, "
                                       "excluding any discrete items."),
                              quote(K, "AbbVie expects to incur approximately $300 million of net interest expense in 2013.")]}})
assert prints[0]["sales_pct"] == 5.4 and prints[0]["us_pct"] == 7.4

RELEASES = [("ABBV4", "0001104659-13-033255", "Q1 2013", 1, "Quarter Ended March 31, 2013"),
            ("ABBV5", "0001104659-13-056851", "Q2 2013", 2, "Quarter Ended June 30, 2013"),
            ("ABBV6", "0001104659-13-077819", "Q3 2013", 3, "Quarter Ended September 30, 2013")]
GUIDES = {
    "Q1 2013": ([2.66, 2.76], [3.03, 3.13],
                "AbbVie is confirming its diluted earnings-per-share guidance for the full-year 2013 of $2.66 to $2.76 on a GAAP basis, "
                "or $3.03 to $3.13 on an adjusted basis.",
                "The company’s 2013 adjusted diluted earnings-per-share guidance excludes $0.37 per share of intangible asset amortization "
                "expense and other specified items, primarily associated with certain separation-related costs and previously announced "
                "ongoing restructuring activities."),
    "Q2 2013": ([2.66, 2.72], [3.07, 3.13],
                "AbbVie is raising its diluted earnings-per-share guidance for the full-year 2013 to $3.07 to $3.13 (from $3.03 to $3.13) "
                "on an adjusted basis, or $2.66 to $2.72 on a GAAP basis.",
                "The company’s 2013 adjusted diluted earnings-per-share guidance excludes $0.41 per share of intangible asset amortization "
                "expense, acquired in-process research and development, and other specified items primarily associated with certain "
                "separation-related costs and ongoing restructuring activities."),
    "Q3 2013": ([2.54, 2.56], [3.11, 3.13],
                "AbbVie is raising its diluted earnings-per-share guidance for the full-year 2013 to $3.11 to $3.13 (from $3.07 to $3.13) "
                "on an adjusted basis, or $2.54 to $2.56 on a GAAP basis.",
                "The company’s 2013 adjusted diluted earnings-per-share guidance excludes $0.57 per share of intangible asset amortization "
                "expense, acquired in-process research and development, and other specified items primarily associated with certain "
                "separation-related costs and ongoing restructuring activities."),
}
for sid, acc, quarter, qn, qhead in RELEASES:
    p = path(acc, "EX-99.1__*.rows.txt")
    day = source(sid, acc, p, f"AbbVie Inc. 8-K (Items 2.02, 9.01), exhibit 99.1: {quarter} results press release")
    t = dt.datetime.fromisoformat(FILINGS[acc][1].replace("Z", "+00:00")).astimezone(ET)
    assert (t.hour, t.minute) < (9, 30), (acc, "every 2013 release was filed before the open")
    call = quote(p, f"AbbVie will host an investor conference call today at 8:00 a.m. Central time to discuss our "
                    f"{['first', 'second', 'third'][qn - 1]}-quarter performance.")
    i_q = next(i for i, x in enumerate(lines(p)) if x == qhead)
    ts = rowline(p, "TOTAL SALES", start=i_q)
    tv, tp = cells(ts), pcells(ts)
    # TOTAL SALES | U.S. $ | Int'l $ | Total $ | U.S. % | Int'l operational % | Int'l reported % | total operational % | total reported %
    assert len(tv) == 3 and len(tp) == 5 and abs(tv[0] + tv[1] - tv[2]) < 0.5, (quarter, tv, tp)
    i_st = next(i for i, x in enumerate(lines(p)) if x.startswith("Consolidated Statements of Earnings"))
    g = lambda lab: row(p, lab, None, 2, start=i_st)[:2]
    ns, cos, oi, pti, ni = (g(x) for x in ("Net sales", "Cost of products sold", "Operating earnings", "Earnings before income tax",
                                            "Net earnings"))
    eps = g("Diluted earnings per share")
    sh = g("Average diluted shares outstanding")
    assert ns[0] == tv[2], (quarter, ns, tv)
    r = {"ns_m": ns[0], "ns_prior_m": ns[1], "cos_m": cos[0], "cos_prior_m": cos[1], "oi_m": oi[0], "oi_prior_m": oi[1],
         "pti_m": pti[0], "pti_prior_m": pti[1], "ni_m": ni[0], "eps_q": eps[0], "eps_q_prior": eps[1], "dil_sh_m": sh[0],
         "us_m": tv[0], "us_prior_m": None, "intl_m": tv[1], "intl_prior_m": None}
    d = derived(r)
    assert abs(d["sales_pct"] - tp[4]) <= 0.1, (quarter, d["sales_pct"], tp)
    gaap, adj, gq, aq = GUIDES[quarter]
    i_ad = next(i for i, x in enumerate(lines(p)) if x.startswith("As adjusted (non-GAAP)"))
    adj_eps = cells(lines(p)[i_ad])[-1]
    CHECK.setdefault(p, []).append(lines(p)[i_ad])
    i_rep = next(i for i, x in enumerate(lines(p)) if x.startswith("As reported (GAAP)"))
    assert cells(lines(p)[i_rep])[-1] == eps[0], (quarter, "the reconciliation's GAAP EPS is the statement's")
    amort = quote(p, "Intangible asset amortization reflects costs recognized as a result of licensing and acquisition activities.")
    pr = {"quarter": quarter, "fy": 2013, "q": qn, "published": day, "source": sid, "release": day,
          "release_time": SOURCES[sid]["filed"] + f"; '{call}'",
          "raw": r, **d, "us_pct": tp[0], "intl_pct": tp[2], "intl_xc_pct": tp[1], "sales_xc_pct": tp[3],
          "xc_note": f"operational (excluding exchange rate fluctuations) as the release states it ({tp[3]:+.1f}%; reported {tp[4]:+.1f}%)",
          "shares_note": "average diluted shares outstanding (the year-ago quarter on the shares distributed)",
          "eps_adjusted": adj_eps, "eps_adjusted_why": (ADJ_WHY if qn == 1 else ADJ_WHY_IPRD) + f": '{amort}'",
          "next_print": f"Q{qn + 1} 2013 results (the release date was not yet public)" if qn < 3 else
                        "Q4 2013 results (the release date was not yet public)",
          "guide": {"fy": 2013, "eps": gaap, "basis": "diluted", "eps_adjusted": adj, "quotes": [quote(p, gq)],
                    "adj_quote": quote(p, aq), "adj_why": ADJ_WHY if qn == 1 else ADJ_WHY_IPRD}}
    prints.append(pr)
assert [p["us_pct"] for p in prints] == [7.4, -0.4, 2.3, -1.8], [p["us_pct"] for p in prints]
assert [p["intl_xc_pct"] for p in prints] == [8.0, 10.7, 8.9, 11.6], [p["intl_xc_pct"] for p in prints]
assert [p["sales_xc_pct"] for p in prints] == [8.0, 5.1, 5.1, 3.6]

# ── dividends: each rate from the first filing that states it as declared (the information statements' rate is an intention) ──
dividends = [{"published": k_day, "source": "ABBV3", "quarterly": 0.40, "annual": 1.60,
              "quote": quote(K, "The board of directors declared a quarterly cash dividend of $0.40 per share for stockholders of record "
                                "on April 15, 2013"),
              "note": "the first declaration a filing states (the FY2012 10-K); the rate stays $0.40 in every 2013 release and 10-Q"}]
for acc in ("0001104659-13-038917", "0001104659-13-062262", "0001104659-13-083686"):
    quote(path(acc, "10-Q__*.rows.txt"), "the board of directors declared a quarterly cash dividend of $0.40 per share")
no_dividend = [{"published": f10_day, "source": "ABBV1", "quote": div_intent, "note": "an intention: no dividend had been declared"}]
buyback_programs = [{"published": k_day, "source": "ABBV3",
                     "text": "a $1.5 billion stock repurchase program announced on 2013-02-15 (no repurchase in the first quarter of 2013)",
                     "quote": quote(K, "On February 15, 2013, the company announced a $1.5 billion stock repurchase program, which was "
                                       "effective immediately.")}]
theme_reads = [{"theme": "CLOUD", "published": k_day, "source": "ABBV3",
                "reading": ("out of scope: its scope names on-premise hardware, storage, databases and data-center outsourcing, and the "
                            "FY2012 10-K contains no word 'cloud'")}]

# ── filings that add nothing (read by item text and exhibits) ─────────────────────────────────────────────────────────────
adds_nothing = []
for acc, why in [("0001047469-12-006434", "the Form 10 as first filed: superseded by its amendments (the information statement prints "
                                          "no historical earnings per share)"),
                 ("0001047469-12-007892", "Form 10/A No. 1"), ("0001047469-12-008659", "Form 10/A No. 2"),
                 ("0001047469-12-009104", "Form 10/A No. 3"), ("0001047469-12-009682", "Form 10/A No. 4"),
                 ("0001047469-12-010673", "Form 10/A No. 5"),
                 ("0001047469-12-011130", "the S-1 registering senior notes issued to Abbott: the same summary financial data ('N/A' "
                                          "historical earnings per share, pro forma figures unused)"),
                 ("0001047469-12-011329", "the S-1/A: the same summary financial data"),
                 ("0001104659-12-085571", "the change of auditor (Item 4.01)"),
                 ("0001104659-13-022032", "the change of auditor, amended (Item 4.01)"),
                 ("0001047469-13-004011", "the 10-K/A: 'amends and restates only the Report of Independent Registered Public "
                                          "Accounting Firm in Item 8': no figure changes, so no vintage"),
                 ("0001104659-13-040315", "the annual meeting's votes and an officer (Items 5.02, 5.07)"),
                 ("0001104659-13-038917", "the Q1 2013 10-Q: read for the dividend and repurchase sentences (the release is the print)"),
                 ("0001104659-13-062262", "the Q2 2013 10-Q: read for the dividend and repurchase sentences"),
                 ("0001104659-13-083686", "the Q3 2013 10-Q: read for the dividend and repurchase sentences")]:
    day, filed = published(acc)
    adds_nothing.append({"accession": acc, "form": FILINGS[acc][2], "published": day, "filed": filed, "why": why})
quote(path("0001047469-13-004011", "10-K_A__*.rows.txt"), "However, this Form 10-K/A amends and restates only the Report of Independent "
                                                          "Registered Public Accounting Firm in Item 8 of the 2012 Form 10-K")

# ── rule T: the annual values of the filings public on the first buildable date (the Form 10's 2009 and the 10-K's 2010-2012) ──
gr = lambda a, b: round((b / a - 1) * 100, 2)
bp = lambda a, b: round((b - a) * 100, 1)
ns4 = {2009: f10st["ns"][2009], **{y: st["ns"][y] for y in (2010, 2011, 2012)}}
cos4 = {2009: f10st["cos"][2009], **{y: st["cos"][y] for y in (2010, 2011, 2012)}}
oi4 = {2009: f10st["oi"][2009], **{y: st["oi"][y] for y in (2010, 2011, 2012)}}
gm_y = {y: (ns4[y] - cos4[y]) / ns4[y] * 100 for y in ns4}
om_y = {y: oi4[y] / ns4[y] * 100 for y in ns4}
us4 = {2009: us_f10[2009], 2010: us[2010], 2011: us[2011], 2012: us[2012]}
chg = lambda d, f: {str(y): f(d[y - 1], d[y]) for y in sorted(d) if y - 1 in d}
RT = {"us_sales": (chg(us4, gr), 1, False, "U.S. net sales growth (2009 from the Form 10's sales by country, 2010-2012 from the FY2012 "
                                            "10-K's MD&A)"),
      "intl_sales": ({"2011": in_p[3], "2012": in_p[2]}, 1, False,
                     "international net sales growth at constant currency rates (the FY2012 10-K's MD&A, whole percents; no filing "
                     "states 2010's)"),
      "revenue": (chg({y: nsy[y] for y in sorted(Y5)}, gr), 1, False, "net sales growth (the FY2012 10-K's selected data, 2008-2012)"),
      "gross_margin": (chg(gm_y, bp), 10, False, "gross margin on net sales (the Form 10's 2009 and the 10-K's 2010-2012 statements)"),
      "op_margin": (chg(om_y, bp), 10, False, "operating earnings on net sales (the Form 10's 2009 and the 10-K's 2010-2012 statements)")}
rule_t = {}
for k, (vals, unit, lower, basis) in RT.items():
    v = sorted(vals.values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
    r_ = lambda x: math.floor(x / unit + 0.5) * unit
    rule_t[k] = {"values": vals, "unit": unit, "lower_is_better": lower, "basis": basis,
                 "thresholds": dict(zip(("BEAR", "BASE", "BULL", "XBULL"), (r_(worst + (worst - med)), r_(worst), r_(med), r_(best))))}
rule_t["us_sales"]["stated_quote"] = us_q

facts = {
    "_doc": ("AbbVie Inc. (NYSE: ABBV, CIK 1551152): the dated fact sheet for 2008-2013, generated by retro/generators/abbv/gen_abbv.py "
             "from the filings (retro/README.md, \"ABBV\"). Every value cites a source with its 'published' date (EDGAR acceptance, after "
             "16:00 ET the next trading day). Nothing before the Form 10 exists: AbbVie was Abbott Laboratories' research-based "
             "pharmaceuticals business, and Abbott's history and prices are never substituted."),
    "ticker": "ABBV", "company": "AbbVie Inc.",
    "price_basis": "Yahoo's ABBV close as traded (no split or distribution recorded to the last date); the series starts with "
                   "regular-way trading on 2013-01-02 (no when-issued days in it)",
    "series_start": "2013-01-02",
    "listing": {"first_trading_day": "2013-01-02", "exchange": "NYSE", "symbol": "ABBV", "source": "ABBV3", "published": k_day,
                "quote": listing_q, "distribution_quote": dist_q2, "when_issued_from": None},
    "sources": dict(sorted(SOURCES.items(), key=lambda kv: (kv[1]["published"], kv[0]))),
    "history_vintages": [v_f10, v_is, v_k],
    "restatements": [],
    "prints": prints,
    "guide_words": [], "guides": [],
    "dividends": dividends, "no_dividend": no_dividend, "buyback_programs": buyback_programs,
    "events": [], "splits": [], "distributions": [], "company_names": [],
    "theme_reads": theme_reads,
    "adds_nothing": adds_nothing,
    "rule_t": rule_t,
}
out = A.out or os.path.join(REPO, "retro", "facts", "ABBV.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_abbv.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
print(f"{out}: {len(prints)} prints, {len(SOURCES)} sources; {ck}: {sum(len(v) for v in CHECK.values())} strings")
for k, v in rule_t.items():
    print(k, v["values"], v["thresholds"])
for p in prints:
    print(p["quarter"], p["published"], {k: p[k] for k in ("sales_pct", "sales_xc_pct", "us_pct", "intl_xc_pct", "gross_margin_bp",
                                                           "op_margin_bp")}, p["guide"]["eps"])
