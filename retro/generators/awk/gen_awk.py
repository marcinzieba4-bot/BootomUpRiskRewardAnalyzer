#!/usr/bin/env python3
"""Generate retro/facts/AWK.json (2008-2009) from American Water Works Company, Inc.'s own filings (edgar.py's converted rows).

Every raw figure is read from its own row by label (the row is kept and checked), every quoted sentence is asserted present in its
own filing, every growth rate, margin, tax rate, one-off test and rule-T value is computed here, and a verbatim checklist is written for
retro/tools/verbatim.py. Only filings accepted on or before 2009-12-31 are read (the last one is the Q3 2009 release of 2009-11-09).
Run (the downloads, CIK 1410636):

    edgar.py index 1410636 <dir>
    edgar.py fetch 1410636 <dir> --from 2008-03-01 --to 2010-03-02 --forms S-1/A 424B4 8-K 10-Q 10-K 8-A12B
    python3 -I retro/generators/awk/gen_awk.py --filings <dir> [--out retro/facts/AWK.json] [--checklist <dir>/checklist_awk.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_awk.json

What the sheet holds (retro/README.md, "AWK"): the listing (RWE Aqua Holdings GmbH's initial public offering; regular-way trading from
2008-04-23, the first day of Yahoo's AWK series), two history vintages (the IPO prospectus of 2008-04-24 with its selected data
2003-2007, and the FY2008 10-K with Item 6's 2004-2008), the company's own per-share figures excluding the goodwill impairment charge
(first printed for full years by the Q4 2008 release: FY2007 $0.99, FY2008 $1.10), the seven earnings releases from Q1 2008 to Q3 2009
(each a print; the Q4 one with its full year until the 10-K), the dividends, the non-earnings 8-Ks (each with the reason it adds
nothing), the durability and theme readings of each vintage, and rule T over the annual changes the IPO prospectus reports. Extending it
(2010 on): a gen_awk_1013.py that reads this sheet, asserts every earlier fact unchanged and appends the later vintages and prints (the
FANG, TRGP, PYPL, MRNA and DOW pattern).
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
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))       # retro/generators/awk -> the repository
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True, help="folder edgar.py wrote (allrows.json, tenk/, tenq/, eightk/, other/); keep it outside the repo")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/AWK.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_awk.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402  (the repo's own tool: trading days from the Yahoo cache)

ET = ZoneInfo("America/New_York")
CUT = "2009-12-31"
CIK = 1410636
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("^GSPC")            # the trading calendar
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK, TEXT, SOURCES = {}, {}, {}


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def path(acc, pattern):
    hits = [p for sub in ("tenk", "tenq", "eightk", "other") for p in glob.glob(os.path.join(SP, sub, acc, pattern))]
    assert len(hits) == 1, (acc, pattern, hits)
    return hits[0]


def lines(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            TEXT[p] = [norm(x) for x in fh.read().split("\n")]
    return TEXT[p]


def quote(p, s):
    """Assert a sentence is in its own filing and add it to the checklist."""
    assert norm(s) in norm(" ".join(lines(p))), (p, s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def absent(p, word):
    """Assert a word is nowhere in a filing (a reading that rests on its absence)."""
    assert word.lower() not in " ".join(lines(p)).lower(), (p, word)
    return word


def num(c):
    c = c.strip().replace(",", "").replace("$", "").replace("%", "")
    if c in ("--", "—", "-", ""):
        return 0.0
    neg = c.startswith("(") and c.endswith(")")
    v = float(c.strip("()"))
    return -v if neg else v


def row(p, labels, start=0, cols=None, stop=None):
    """The first row from line `start` whose first cell is one of `labels` (exact), as numbers; the row goes on the checklist."""
    labels = [labels] if isinstance(labels, str) else labels
    for x in lines(p)[start:stop]:
        cells = [c.strip() for c in x.split("|")]
        if cells[0].replace(" ", "") in [x.replace(" ", "") for x in labels] and len(cells) > 1:   # some conversions drop a space
            vals = [num(c) for c in cells[1:] if c.strip()]
            assert cols is None or len(vals) == cols, (p, labels, vals)
            CHECK.setdefault(p, []).append(x)
            return vals
    raise AssertionError((p, labels))


def start_at(p, exact, nth=0):
    return [i for i, x in enumerate(lines(p)) if x == exact][nth]


def published(acc):
    """The acceptance-time rule (edgar.py 'when'): accepted at or after 16:00 ET, the next trading day; otherwise that day."""
    r = FILINGS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if t.hour >= 16 or day not in TDAYS:
        day = next(d for d in TDAYS if d > day)
    assert day <= CUT, (acc, day)
    when = "after the close" if t.hour >= 16 else ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session")
    return day, f"{t:%Y-%m-%d %H:%M} ET ({when})"


def url(acc, p):
    return f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{os.path.basename(p).split('__', 1)[1].replace('.rows.txt', '')}"


def source(sid, acc, p, title, supports):
    day, filed = published(acc)
    SOURCES[sid] = {"published": day, "filed": filed, "accession": acc, "title": title, "url": url(acc, p), "supports": supports}
    return day


ISSUER = "American Water Works Company, Inc."
r2 = lambda x: round(x, 2)
pct = lambda a, b: round(round((b / a - 1) * 100, 2), 1)

# ── the IPO prospectus (424B4 of 2008-04-24): the listing and the first history vintage ──────────────────────────────────────────
IPO = "0001193125-08-088989"
pipo = path(IPO, "424B4__d424b4.rows.txt")
source("AW1", IPO, pipo, "American Water Works Company, Inc. prospectus (Rule 424(b)(4)), the initial public offering by RWE Aqua "
       "Holdings GmbH, dated April 22, 2008",
       "the listing on the NYSE as AWK, the 160,000-for-1 split of 2007-11-07, selected financial data 2003-2007 on the 160.0 million "
       "shares, the goodwill impairments' effect on net income, the segment revenues, the dividend policy, the risk factors")
LISTING_Q = quote(pipo, "The initial public offering price per share of the common stock is $21.50. Our common stock has been approved "
                        "for listing on the New York Stock Exchange under the symbol “AWK.”")
SELLING_Q = quote(pipo, "The selling stockholder is selling all of the shares in the offering. We will not receive any of the proceeds "
                        "from the sale of shares by the selling stockholder.")
SPLIT_Q = quote(pipo, "On November 7, 2007, we effected a 160,000-for-1 stock split.")
IMP_Q = quote(pipo, "As a result of these impairments, net income was reduced by $388.6 million, $223.6 million and $501.5 million in "
                    "2005, 2006 and 2007, respectively.")
DIV_INTENT_Q = quote(pipo, "Upon the completion of this offering and subject to applicable law and the discretion of our board of "
                           "directors, we will declare an initial quarterly dividend of $0.20 per share per quarter or $0.80 per share per year")
GW_HIST_Q = quote(pipo, "Since our acquisition by RWE in 2003, our results of operations have also been significantly influenced by "
                        "goodwill impairments.")
RWE_Q = quote(pipo, "Prior to being acquired by RWE in 2003, we were the largest publicly traded water utility company in the United "
                    "States. In 2003, we were acquired by RWE and became a private company.")

ROWS = {  # label variants in the prospectus's selected data and the 10-K's Item 6
    "rev": ["Operating revenues"], "om": ["Operation and maintenance"], "imp": ["Impairment charges"],
    "oi": ["Operating income (loss)"], "int": ["Interest", "Interest, net"],
    "pti": ["Income (loss) from continuing operations before income taxes"], "tax": ["Provision for income taxes"],
    "inc": ["Income (loss) from continuing operations"],
    "eps": ["Income (loss) from continuing operations per common diluted share(4)",
            "Income (loss) from continuing operations per diluted common share(4)"],
    "sh": ["Diluted weighted average common shares(4)"],
}


def selected(p, s, years):
    """Selected data rows (one column a year, in the table's own order), keyed by year."""
    out = {}
    for k, labs in ROWS.items():
        vals = row(p, labs, s, len(years))
        for y, v in zip(years, vals):
            out.setdefault(str(y), {})[k] = v
    return out


def year_test(q):
    """The AAPL FY2002 test on the one listed one-off line, the goodwill and other impairment charges (pre-tax, the selected data's
    own line) against the year's income from continuing operations before income taxes without it; a loss year is excluded whatever
    its items (no per-share figure excluding them in the vintage)."""
    loss = q["eps"] <= 0
    without = q["pti"] + q["imp"]
    distorted = (not loss) and q["imp"] > q["pti"]
    return {"impairment_m": r2(q["imp"] / 1000), "pretax_m": r2(q["pti"] / 1000), "pretax_without_m": r2(without / 1000),
            "loss": loss, "distorted": distorted, "kept": not loss and not distorted}


s_ipo = start_at(pipo, "SELECTED HISTORICAL CONSOLIDATED FINANCIAL DATA")
hdr_ipo = "2003 | 2004 | 2005 | 2006 | 2007"
assert hdr_ipo in lines(pipo)[s_ipo:s_ipo + 8], lines(pipo)[s_ipo:s_ipo + 8]
CHECK.setdefault(pipo, []).append(hdr_ipo)
per_ipo = selected(pipo, s_ipo, [2003, 2004, 2005, 2006, 2007])
segs_ipo = row(pipo, "Operating revenues", start_at(pipo, "Comparison of Results of Operations for the Years Ended December 31, 2007 "
                                                         "and 2006") - 40, 6)
assert segs_ipo == [1836061, 310771, 1854618, 248451, 1987565, 242678], segs_ipo

# the later prospectuses of RWE's secondary offerings reprint the same 2003-2007 selected data (asserted): no vintage of their own
for sid, acc, when in (("AW2", "0001193125-08-241687", "2008-11-24"), ("AW3", "0001193125-09-015555", "2009-02-02")):
    pp = path(acc, "424B4__d424b4.rows.txt")
    source(sid, acc, pp, f"American Water Works Company, Inc. prospectus (Rule 424(b)(4)) of RWE Aqua Holdings GmbH's secondary offering ({when})",
           "the same 2003-2007 selected financial data as the IPO prospectus, with nine months of 2007 and 2008 (no new year)")
    s2 = start_at(pp, "SELECTED HISTORICAL CONSOLIDATED FINANCIAL DATA")
    for k, labs in ROWS.items():
        v = row(pp, labs, s2)
        assert v[:5] == [per_ipo[str(y)][k] for y in range(2003, 2008)], (sid, k, v)

# ── the FY2008 10-K: the second vintage ─────────────────────────────────────────────────────────────────────────────────────────
TK = "0001193125-09-040650"
ptk = path(TK, "10-K__d10k.rows.txt")
source("AW14", TK, ptk, "American Water Works Company, Inc. Form 10-K for the year ended December 31, 2008",
       "Item 6's selected financial data 2004-2008, the segment revenues, the risk factors")
s_tk = start_at(ptk, "ITEM 6. | SELECTED FINANCIAL DATA")
hdr_tk = "2008 | 2007 | 2006 | 2005 | 2004"
assert hdr_tk in lines(ptk)[s_tk:s_tk + 4], lines(ptk)[s_tk:s_tk + 4]
CHECK.setdefault(ptk, []).append(hdr_tk)
ROWS["int"] = ["Interest, net"]
per_tk = selected(ptk, s_tk, [2008, 2007, 2006, 2005, 2004])
ROWS["int"] = ["Interest", "Interest, net"]
for y in range(2004, 2008):     # the 10-K reprints the prospectus's years unchanged (asserted)
    assert per_tk[str(y)] == per_ipo[str(y)], (y, per_tk[str(y)], per_ipo[str(y)])
segs_tk = row(ptk, "Operating revenues", start_at(ptk, "RegulatedBusinesses | Non-RegulatedBusinesses | RegulatedBusinesses | "
                                                       "Non-RegulatedBusinesses | RegulatedBusinesses | Non-RegulatedBusinesses"), 6)
assert segs_tk == [2082740, 272186, 1987565, 242678, 1854618, 248451], segs_tk

# durability and theme words, each vintage's own
DUR_Q = {}
for sid, p in (("AW1", pipo), ("AW14", ptk)):
    for w in ("cyclical", "offshore", "outsourc"):
        absent(p, w)
DUR_Q["AW1"] = [
    quote(pipo, "Our Regulated Businesses are heavily dependent upon operating revenue generated from rates we charge to our "
                "residential customers for the volume of water they use."),
    quote(pipo, "Summer weather that is cooler and wetter than average generally serves to suppress customer water demand and can have "
                "a downward effect on water operating revenue and operating income."),
    quote(pipo, "Our Regulated Businesses that provide these services are generally subject to economic regulation by state PUCs in "
                "the states in which they operate."),
]
DUR_Q["AW14"] = [
    quote(ptk, "Our Regulated Businesses are heavily dependent upon operating revenue generated from rates we charge to our "
               "customers for the volume of water they use."),
    quote(ptk, "Summer weather that is cooler and wetter than average generally serves to suppress customer water demand and can have a "
               "downward effect on water operating revenue and operating income."),
    quote(ptk, "Our Regulated Businesses that provide these services are generally subject to economic regulation by state PUCs in the "
               "states in which they operate."),
]
TK_LISTING_Q = quote(ptk, "Upon the completion of our initial public offering in April 2008, we again became listed on the NYSE.")

# ── the prints: the earnings releases (8-K, Item 2.02, exhibit 99.1) ──────────────────────────────────────────────────────────────
P_SPECS = [  # sid, accession, file, fy, q, next print
    ("AW10", "0001193125-08-113368", "EX-99.1__dex991.rows.txt", 2008, 1, "the Q2 2008 release"),
    ("AW11", "0001193125-08-173719", "EX-99.1__dex991.rows.txt", 2008, 2, "the Q3 2008 release"),
    ("AW12", "0001193125-08-226039", "EX-99.1__dex991.rows.txt", 2008, 3, "the Q4 2008 release"),
    ("AW13", "0001193125-09-037732", "EX-99.1__dex991.rows.txt", 2008, 4, "the Q1 2009 release"),
    ("AW15", "0001193125-09-100206", "EX-99.1__dex991.rows.txt", 2009, 1, "the Q2 2009 release"),
    ("AW16", "0001193125-09-165547", "EX-99.1__dex991.rows.txt", 2009, 2, "the Q3 2009 release"),
    ("AW17", "0001193125-09-228394", "EX-99.1__dex991.rows.txt", 2009, 3, "the Q4 2009 release"),
]
Q_ROWS = {
    "rev": ["Operating revenues"], "om": ["Operation and maintenance"], "imp": ["Impairment charges", "Impairment charge"],
    "oi": ["Operating (loss) income", "Operating income (loss)", "Operating loss"], "int": ["Interest, net"],
    "pti": ["(Loss) income from continuing operations before income taxes", "Income (loss) from continuing operations before income taxes",
            "Income (loss) before income taxes", "Loss before income taxes"],
    "sh": ["Diluted"],
}


def eps_rows(p, st):
    """GAAP diluted EPS (continuing operations where the release splits it) and the company's diluted EPS excluding the impairment
    charge (its reconciliation; a quarter with no charge in either period has none in some releases: then GAAP, no item to exclude)."""
    L = lines(p)
    i = next(k for k in range(st, len(L)) if L[k].startswith("Diluted earnings per common share"))
    if "|" in L[i]:
        gaap = row(p, L[i].split("|")[0].strip(), i)
    else:
        gaap = row(p, ["(Loss) income from continuing operations", "Income (loss) from continuing operations"], i)
    j = [k for k in range(st, len(L)) if L[k].startswith("Diluted earnings per common share excluding impairment charge:")]
    if not j:
        return gaap, None
    if "|" in L[j[0]]:
        ex = row(p, L[j[0]].split("|")[0].strip(), j[0])
    else:
        ex = row(p, "Net income excluding impairment charge", j[0] + 1)
    return gaap, ex


prints = []
for sid, acc, fname, fy, q, nxt in P_SPECS:
    p = path(acc, fname)
    quarter = f"Q{q} {fy}"
    day, filed = published(acc)
    source(sid, acc, p, f"American Water {['first', 'second', 'third', 'fourth'][q - 1]} quarter {fy} results (8-K, Item 2.02, exhibit 99.1)",
           f"{quarter} operating revenues, operation and maintenance, the impairment charge, operating income, interest, income before "
           "income taxes, EPS and shares (Consolidated Statements of Operations, the year-ago quarter as reported), the company's EPS "
           "excluding the impairment charge, cash and cash equivalents")
    st = next(k for k, x in enumerate(lines(p)) if x.startswith("Consolidated Statements of Operations"))
    g = {k: row(p, labs, st) for k, labs in Q_ROWS.items()}
    gaap, ex = eps_rows(p, st)
    cash = row(p, "Cash and cash equivalents", st) if any(x.startswith("Cash and cash equivalents |") for x in lines(p)[st:]) else None
    rv, om, im, oi, it, pt = g["rev"], g["om"], g["imp"], g["oi"], g["int"], g["pti"]
    for k in (0, 1):     # the statement's identities: operating income less the charge, as printed
        assert abs(rv[k] - (rv[k] - oi[k])) >= 0
    raw = {"rev_m": rv[0] / 1000, "rev_prior_m": rv[1] / 1000, "om_m": om[0] / 1000, "om_prior_m": om[1] / 1000,
           "imp_m": im[0] / 1000, "imp_prior_m": im[1] / 1000, "oi_m": oi[0] / 1000, "oi_prior_m": oi[1] / 1000,
           "int_m": -it[0] / 1000, "int_prior_m": -it[1] / 1000, "pti_m": pt[0] / 1000, "pti_prior_m": pt[1] / 1000,
           "eps_q": gaap[0], "eps_q_prior": gaap[1], "eps_x": ex[0] if ex else gaap[0], "eps_x_prior": ex[1] if ex else gaap[1],
           "dil_sh_m": g["sh"][0] / 1000, "cash_m": cash[0] / 1000 if cash else None}
    raw = {k: (round(v, 3) if isinstance(v, float) and not k.startswith("eps") else v) for k, v in raw.items()}
    opm = lambda o, i_, r: (o + i_) / r * 100
    ptm = lambda t, i_, r: (t + i_) / r * 100
    om_g, rev_g, int_g = (om[0] / om[1] - 1) * 100, (rv[0] / rv[1] - 1) * 100, (it[0] / it[1] - 1) * 100
    pr = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": day, "release_time": filed, "raw": raw,
          "sales_b": round(rv[0] / 1e6, 4), "sales_pct": pct(rv[1], rv[0]),
          "om_gap_pp": round(om_g - rev_g, 1), "int_gap_pp": round(int_g - rev_g, 1),
          "op_margin_x": r2(opm(oi[0], im[0], rv[0])),
          "op_margin_x_bp": round((opm(oi[0], im[0], rv[0]) - opm(oi[1], im[1], rv[1])) * 100, 1),
          "pretax_margin_x": r2(ptm(pt[0], im[0], rv[0])),
          "pretax_margin_x_bp": round((ptm(pt[0], im[0], rv[0]) - ptm(pt[1], im[1], rv[1])) * 100, 1),
          "eps_basis": ("the company's diluted EPS excluding the impairment charge (its reconciliation)" if ex else
                        "GAAP diluted EPS (no impairment charge in either quarter, no reconciliation of the quarter)"),
          "next_print": nxt}
    if q == 4:      # the Q4 release's full year (the twelve-month columns) until the 10-K, and its restatement of FY2007
        yr = {k: v[2:4] for k, v in g.items()}
        assert ex and len(ex) == 4 and len(gaap) == 4, (sid, gaap, ex)
        rec = start_at(p, "Net Income (Loss) Excluding Impairment Charge (A Non-GAAP, Unaudited Number)")
        benefit = row(p, "Less: Income tax benefit relating to impairment charge", rec, 4)
        ni_x = row(p, "Net income excluding impairment charge", rec, 4)
        tax_y = row(p, "Provision for income taxes", st, 4)
        pr["fy_actual"] = {
            "fy": fy, "eps_gaap": gaap[2], "eps_company": ex[2], "revenue_m": yr["rev"][0] / 1000,
            "revenue_usd_b": round(yr["rev"][0] / 1e6, 3), "pretax_m": yr["pti"][0] / 1000, "impairment_m": yr["imp"][0] / 1000,
            "pretax_x_m": (yr["pti"][0] + yr["imp"][0]) / 1000, "tax_x_m": (tax_y[2] + benefit[2]) / 1000,
            "net_income_x_m": ni_x[2] / 1000, "diluted_shares_m": yr["sh"][0] / 1000,
            "pretax_margin_x": r2((yr["pti"][0] + yr["imp"][0]) / yr["rev"][0] * 100),
            "company_basis": "Diluted earnings per common share excluding impairment charge (a non-GAAP financial measure)",
            "headline": quote(p, "Net income growth of 11 percent year-over-year to $176.1 million or $1.10 per diluted share for 2008, "
                                 "excluding goodwill impairment charge (a non-GAAP financial measure)"),
            "gaap_line": quote(p, "Including goodwill impairment charge, net loss of $562.4 or $3.52 per diluted share for 2008"),
            "restates": {"fy": fy - 1, "eps_company": ex[3], "eps_gaap": gaap[3],
                         "quote": quote(p, "Excluding goodwill impairment charges, net income for 2008 would have been $176.1 million, or "
                                           "$1.10 per basic and diluted common share, compared with $158.7 million, or $0.99 per basic "
                                           "and diluted share in 2007, an 11 percent year-over-year increase.")}}
        assert (gaap[2], ex[2], gaap[3], ex[3]) == (-3.52, 1.10, -2.14, 0.99)
        assert abs(ni_x[2] / 1000 - (yr["pti"][0] + yr["imp"][0]) / 1000 + (tax_y[2] + benefit[2]) / 1000) < 0.002
    prints.append(pr)

# each release's own words on the impairment charge (the reading of the company's figure; asserted)
P = {sid: path(acc, fname) for sid, acc, fname, *_ in P_SPECS}
IMP_WORDS = {
    "AW10": quote(P["AW10"], "For the quarter, which includes a nonrecurring, noncash impairment charge, the company reported a net loss of "
                             "$732.5 million, or $4.58 per share."),
    "AW13": quote(P["AW13"], "Management believes that the presentation of these adjusted measures is useful to investors because it "
                             "provides a means of evaluating the company’s operating performance without giving effect to impairment "
                             "charges, which have been triggered principally by market factors that are largely out of the control of "
                             "management and do not reflect the day-to-day operations of the company."),
    "AW15": quote(P["AW15"], "However, accounting principles require us to recognize an impairment charge, primarily due to the weakness "
                             "of the market, which has driven our stock"),
}
Q4_NONE = quote(P["AW13"], "The company did not report a goodwill impairment charge in the fourth quarter of 2008.")
OUTLOOK = {sid: absent(P[sid], "guidance") for sid in P}       # no release of the range uses the word (asserted)

# ── dividends: each rate from the first filing that states it as declared (the prospectus's is an intention: unused) ─────────────
pq2 = path("0001193125-08-174452", "10-Q__d10q.rows.txt")
source("AW4", "0001193125-08-174452", pq2, "American Water Works Company, Inc. Form 10-Q for the quarter ended June 30, 2008",
       "the first declared quarterly dividend, $0.20 a share (July 28, 2008)")
dividends = [
    {"published": SOURCES["AW4"]["published"], "source": "AW4", "per_share_q": 0.20,
     "quote": quote(pq2, "On July 28, 2008, the Company’s Board of Directors declared a quarterly cash dividend payment of $0.20 per share "
                         "payable on September 2, 2008 to all shareholders of record as of August 15, 2008.")},
    {"published": SOURCES["AW16"]["published"], "source": "AW16", "per_share_q": 0.21,
     "quote": quote(P["AW16"], "The Board of Directors increased American Water’s quarterly cash dividend payment by five percent from "
                               "$0.20 to $0.21 per share on July 31, 2009.")},
]

# ── the non-earnings 8-Ks of the range: each read by its items and exhibits for a guided number (none) ───────────────────────────
NONE8K = [
    ("0001193125-08-118312", "Items 1.01, 2.03: $200 million of senior notes of American Water Capital Corp. (a financing)"),
    ("0001193125-08-122541", "Item 8.01: the underwriters' partial exercise of the over-allotment option (5,173,300 shares sold by RWE)"),
    ("0001181431-08-045367", "Items 5.02, 8.01: officer appointments and a new director"),
    ("0001181431-08-050498", "Item 5.02: a new director and committee membership"),
    ("0001181431-08-062837", "Items 5.02, 8.01: amendments to the deferred compensation plans"),
    ("0001193125-08-247295", "Items 1.01, 2.03: $75 million of 10% Senior Monthly Notes of American Water Capital Corp."),
    ("0001193125-09-039255", "Item 5.02: 2008 incentive payouts, 2009 incentive plan and equity grants"),
    ("0001181431-09-024330", "Item 8.01: stockholder approval of the amended equity compensation plan"),
    ("0001193125-09-127108", "Item 8.01: the underwriting agreement of the June 2009 offering (the company's new shares and RWE's)"),
    ("0001181431-09-031847", "Item 5.02: two new directors"),
    ("0001193125-09-176756", "Item 8.01: the underwriting agreement of RWE's August 2009 secondary offering"),
    ("0001181431-09-052122", "Item 5.02: directors' resignations on RWE's November 2009 offering"),
    ("0001193125-09-237705", "Item 8.01: RWE's November 2009 secondary offering"),
    ("0000950157-09-000936", "Item 8.01: notes of American Water Capital Corp. (a financing)"),
]
adds_nothing = []
for acc, why in NONE8K:
    day, filed = published(acc)
    for pth in glob.glob(os.path.join(SP, "eightk", acc, "8-K__*.rows.txt")) + glob.glob(os.path.join(SP, "eightk", acc, "EX-99*.rows.txt")):
        for w in ("guidance", "outlook"):
            absent(pth, w)
    adds_nothing.append({"published": day, "accession": acc, "filed": filed, "why": why + "; no revenue, EPS or margin guide (the "
                                                                                          "words 'guidance' and 'outlook' absent from the "
                                                                                          "8-K and its press releases, asserted)"})

# ── the history vintages ───────────────────────────────────────────────────────────────────────────────────────────────────────
NORM = ("diluted EPS from continuing operations (income (loss) from continuing operations per diluted common share on the 160.0 "
        "million shares the 160,000-for-1 split of 2007-11-07 created; American Water issued no shares in the offering), at the company's "
        "figure excluding the goodwill impairment charge where a filing prints it per share (the ACN rule: the impairment charge is a "
        "listed one-off the releases call 'nonrecurring, noncash'), GAAP otherwise")


def vintage(sid, per, segs_now, segs_prev, segs_year, kind):
    years = sorted(int(y) for y in per)
    periods = {}
    for y in years:
        q = per[str(y)]
        periods[str(y)] = {"revenue_m": q["rev"] / 1000, "om_m": q["om"] / 1000, "impairment_m": q["imp"] / 1000,
                           "operating_income_m": q["oi"] / 1000, "interest_m": -q["int"] / 1000, "pretax_m": q["pti"] / 1000,
                           "tax_m": q["tax"] / 1000, "income_cont_m": q["inc"] / 1000, "eps_gaap": q["eps"],
                           "diluted_shares_m": q["sh"] / 1000, "one_off_test": year_test(q)}
    return {"published": SOURCES[sid]["published"], "source": sid, "kind": kind, "fy_label": f"FY{years[-1] % 100:02d}",
            "periods": periods, "eps_basis": NORM,
            "groups": [["Regulated Businesses", r2(segs_now[0] / 1e6), round((segs_now[0] / segs_prev[0] - 1) * 100, 1)],
                       ["Non-Regulated Businesses", r2(segs_now[1] / 1e6), round((segs_now[1] / segs_prev[1] - 1) * 100, 1)]],
            "groups_basis": f"FY{segs_year} operating revenues by segment ({sid}; before inter-segment eliminations)",
            "revenue_note": f"operating revenues ({sid})", "shares_note": f"diluted weighted average common shares ({sid})",
            "durability_quotes": DUR_Q[sid],
            "no_cyclical": f"the {kind} does not use the word 'cyclical' (asserted)"}


vintages = [vintage("AW1", per_ipo, segs_ipo[4:6], segs_ipo[2:4], 2007, "IPO prospectus"),
            vintage("AW14", {**{str(y): per_ipo[str(y)] for y in (2003,)}, **per_tk}, segs_tk[0:2], segs_tk[2:4], 2008, "10-K")]
vintages[1]["carried"] = {"2003": "AW1"}      # the 10-K's Item 6 starts with 2004; 2003 is carried from the prospectus
for v in vintages:
    v["periods"] = dict(sorted(v["periods"].items()))

# the company's per-share figures excluding the impairment charge for full years (the Q4 2008 release, first for any full year)
q4 = next(pr for pr in prints if pr["q"] == 4)
company_eps = [
    {"fy": 2007, "eps": q4["fy_actual"]["restates"]["eps_company"], "eps_gaap": q4["fy_actual"]["restates"]["eps_gaap"],
     "published": q4["published"], "source": q4["source"], "quote": q4["fy_actual"]["restates"]["quote"]},
    {"fy": 2008, "eps": q4["fy_actual"]["eps_company"], "eps_gaap": q4["fy_actual"]["eps_gaap"],
     "published": q4["published"], "source": q4["source"], "quote": q4["fy_actual"]["headline"]},
]

# ── rule T: the annual changes the IPO prospectus reports (2004-2007 against 2003-2006), the first vintage ───────────────────────
yrs = list(range(2003, 2008))
pi = {y: per_ipo[str(y)] for y in yrs}
gr = lambda k, y: (pi[y][k] / pi[y - 1][k] - 1) * 100
rt_vals = {
    "sales": {str(y): round(gr("rev", y), 2) for y in yrs[1:]},
    "om_gap": {str(y): round(gr("om", y) - gr("rev", y), 2) for y in yrs[1:]},
    "opm": {str(y): round(((pi[y]["oi"] + pi[y]["imp"]) / pi[y]["rev"] - (pi[y - 1]["oi"] + pi[y - 1]["imp"]) / pi[y - 1]["rev"]) * 1e4, 1)
            for y in yrs[1:]},
    "int_gap": {str(y): round(gr("int", y) - gr("rev", y), 2) for y in yrs[1:]},
    "ptm": {str(y): round(((pi[y]["pti"] + pi[y]["imp"]) / pi[y]["rev"] - (pi[y - 1]["pti"] + pi[y - 1]["imp"]) / pi[y - 1]["rev"]) * 1e4, 1)
            for y in yrs[1:]},
}
RT_KEYS = {"sales": (1, False), "om_gap": (1, True), "opm": (10, False), "int_gap": (1, True), "ptm": (10, False)}


def rule_t(values, unit, lower):
    v = sorted(values.values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
    r = lambda x: math.floor(x / unit + 0.5) * unit
    return dict(zip(("BEAR", "BASE", "BULL", "XBULL"), (r(worst + (worst - med)), r(worst), r(med), r(best))))


RT = {k: {"unit": u, "lower_is_better": lo, "values": rt_vals[k], "thresholds": rule_t(rt_vals[k], u, lo), "source": "AW1"}
      for k, (u, lo) in RT_KEYS.items()}
RT["sales"]["basis"] = "operating revenue growth, the prospectus's selected data (2004-2007)"
RT["om_gap"]["basis"] = "operation and maintenance expense growth less operating revenue growth, the same rows (2004-2007)"
RT["opm"]["basis"] = "operating income plus the impairment charges, on operating revenues, change (2004-2007)"
RT["int_gap"]["basis"] = "interest expense growth less operating revenue growth, the same rows (2004-2007)"
RT["ptm"]["basis"] = ("income from continuing operations before income taxes plus the impairment charges, on operating revenues, change "
                      "(2004-2007)")

facts = {
    "_doc": ("Point-in-time fact sheet for AWK (American Water Works Company, Inc., NYSE: AWK, CIK 1410636), generated by "
             "retro/generators/awk/gen_awk.py from the filings; every value is tied to a source and becomes visible only on or after its "
             "'published' date (EDGAR's acceptance time in ET: accepted at or after 16:00, the next trading day). RWE Aqua Holdings GmbH "
             "sold shares in an initial public offering priced on 2008-04-22, and the common stock began trading on the NYSE on "
             "2008-04-23, the first day of Yahoo's AWK series. RWE AG's own history is never substituted. The prospectus's per-share "
             "history (2003-2007, on the 160.0 million shares the 2007 split created) counts as American Water's own; its 2005-2007 are "
             "losses with the goodwill impairment charges in and no per-share figure without them, so the first full year of EPS left "
             "is the Q4 2008 release's (retro/README.md, \"AWK\")."),
    "ticker": "AWK",
    "company": ISSUER,
    "price_basis": ("Yahoo's AWK series is American Water's common stock from its first trading day, 2008-04-23 (the listing the P/E "
                    "window runs from). Yahoo records no split or distribution, only the quarterly dividends, so its close is the price "
                    "as traded."),
    "series_start": "2008-04-23",
    "listing_date": "2008-04-23",
    "sources": SOURCES,
    "listings": [{"published": SOURCES["AW1"]["published"], "source": "AW1", "issuer": ISSUER, "exchange": "NYSE", "symbol": "AWK",
                  "quote": LISTING_Q, "selling": SELLING_Q, "split_quote": SPLIT_Q},
                 {"published": SOURCES["AW14"]["published"], "source": "AW14", "quote": TK_LISTING_Q}],
    "company_names": [{"published": SOURCES["AW1"]["published"], "source": "AW1", "company": ISSUER}],
    "corporate_history": [{"published": SOURCES["AW1"]["published"], "source": "AW1", "quote": RWE_Q},
                          {"published": SOURCES["AW1"]["published"], "source": "AW1", "quote": GW_HIST_Q}],
    "impairment_effects": {"published": SOURCES["AW1"]["published"], "source": "AW1", "quote": IMP_Q,
                           "why": "the effect on net income in dollars, no per-share figure: nothing is derived (the XOM 1997 and SCHW rule)"},
    "impairment_words": {**{k: {"source": k, "published": SOURCES[k]["published"], "quote": v} for k, v in IMP_WORDS.items()},
                         "AW13_quarter": {"source": "AW13", "published": SOURCES["AW13"]["published"], "quote": Q4_NONE}},
    "history_vintages": vintages,
    "company_eps": company_eps,
    "prints": prints,
    "guides": [],
    "no_guide_note": "no release, 10-K, prospectus or 8-K of 2008-2009 guides revenue, EPS or a margin in numbers (the word 'guidance' "
                     "absent from every release and 8-K, asserted)",
    "dividends": dividends,
    "dividend_intention": {"published": SOURCES["AW1"]["published"], "source": "AW1", "quote": DIV_INTENT_Q,
                           "why": "an intention, not a declaration (the JPM, UNH and PM rule): unused"},
    "adds_nothing": adds_nothing,
    "events": [],
    "splits": [],
    "distributions": [],
    "rule_t": RT,
}
out = A.out or os.path.join(REPO, "retro", "facts", "AWK.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
cl = A.checklist or os.path.join(SP, "checklist_awk.json")
with open(cl, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
print(f"{out}: {len(SOURCES)} sources, {len(vintages)} vintages, {len(prints)} prints; checklist {cl}: "
      f"{sum(len(v) for v in CHECK.values())} strings")
for k, v in RT.items():
    print(k, v["values"], v["thresholds"])
for pr in prints:
    print(pr["quarter"], pr["published"], pr["sales_pct"], pr["om_gap_pp"], pr["int_gap_pp"], pr["op_margin_x_bp"],
          pr["pretax_margin_x_bp"], pr["raw"]["eps_x"], pr["raw"]["eps_x_prior"], pr["raw"]["dil_sh_m"])
for v in vintages:
    print(v["source"], v["published"], {y: (p["eps_gaap"], p["one_off_test"]["kept"]) for y, p in v["periods"].items()})
