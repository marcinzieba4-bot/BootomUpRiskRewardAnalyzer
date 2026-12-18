#!/usr/bin/env python3
"""
Extend retro/facts/MA.json from 2010-2013 to 2014-2017 with MasterCard Incorporated's own SEC filings (CIK 1141391).

    python3 -I retro/generators/ma/gen_ma.py --filings <dir>            # the 2008-2009 sheet first (byte for byte)
    python3 -I retro/generators/ma/gen_ma_1013.py --filings <dir>       # then 2010-2013 (byte for byte)
    python3 -I retro/generators/ma/gen_ma_1417.py --filings <dir>       # then this: appends, every earlier fact asserted unchanged

Download (www.sec.gov served edgar.py's generic client name on 2026-12-14), into the same <dir> as gen_ma.py's:

    python3 retro/tools/edgar.py fetch 1141391 <dir> --from 2009-12-01 --to 2018-03-31 --forms 8-K 10-Q 10-K 8-K/A 10-K/A

Every figure is read from its own labelled row (kept in the fact and checked against its filing) or from a quoted sentence asserted
present in its filing; every rate, share, margin and gap is computed here and again by retro/build_ma.py. The strings go to
<dir>/checklist_ma_1417.json for retro/tools/verbatim.py.

Rules (retro/README.md, "MA 2014-2017"), decided before any 2014-2017 model was built or scored:
  - The ten-for-one stock split (declared 2013-12-10, distributed 2014-01-21) is a `splits` record effective on Yahoo's split date,
    2014-01-22 (the first split-adjusted trading day; the V encoding): from it every per-share fact published before it is divided by
    10 and every share count multiplied by 10 (retro/build_ma.py on_basis), each history figure on the basis of its own filing; the
    Q4 2013 release (2014-01-31) and every later filing print the split basis.
  - EPS: diluted EPS at the company's figure excluding the special items it lists where a filing prints it, as decided in 2008 (the ACN
    rule): FY2013 $2.61 (the $95M U.S. merchant litigation accrual; GAAP $2.56), FY2015 $3.43 (the $61M U.K. merchant litigation
    settlement and the $79M termination of the U.S. employee pension plan; GAAP $3.35), FY2016 $3.77 (the $107M and $10M U.K. merchant
    litigation provisions; GAAP $3.69), each from its Q4 release in every vintage that holds the year; FY2014 GAAP $3.10 ("There were no
    Special Items recorded in 2014", the FY2015 10-K: its restructuring charge and tax benefit are not listed as special items). The Q4
    2013 release prints FY2012 on the split basis as $2.20 (the company's $22.04 before the split): `restates` on its full-year
    actuals, then every vintage (the V FY14 $2.27 reading). GAAP years from the latest 10-K that reports them (FY2010 $1.41, FY2014).
  - Each vintage holds the ten fiscal years to its latest one (EPS, revenue and diluted shares); a Q4 print's year keeps the history at
    ten (the HON, UPS, WM and TMO rule; retro/build_ma.py).
  - The Q1 2015 presentation's revision of prepaid program management fees restates 2013 and 2014 net revenues ($8,312M, $9,441M) from
    its date (`restates_revenue` on the print, the JPM encoding) until the FY2015 10-K, which reports them so.
  - No filing guides revenue, EPS or a margin in numbers: the presentations' "Thoughts for" slides list headings only (to Q1 2016), and
    from Q2 2016 no presentation is filed ("Presentation slides used on this call are also available on the website": `outlook_elsewhere`,
    no field); the investment community meetings' 2014 and 2015 financial outlooks are words ("at the lower end of 3-year range", "High
    single-digit growth") and the 2016-2018 objectives multi-year CAGRs: no field, as decided in 2008.
  - Special items leave the operating margin and the expense signal where the release reconciles them (the 2013-2017 litigation
    provisions and the 2015 pension termination, in each print and its year-ago quarter).
  - Gross revenues: each Q1-Q3 print from its 10-Q's revenue table (its own year-ago column); Q4 2013-Q4 2015 from the presentation's
    revenue chart (net revenue plus the rebates and incentives it prints); Q4 2016's release files no presentation and prints no gross
    revenues, so the net-to-gross signal is n/r (BASE) until the FY2016 10-K, whose year less the Q3 10-Q's nine months gives the
    quarter from its date (`gross_later`, the MNST encoding).
  - Mastercard Incorporated from the 8-K of 2016-09-29 (accepted after the close; 2016-09-30): `company_names`.
  - Dividends from the first filing that states each declared rate: $0.16 (FY2014 10-K), $0.19 (FY2015 10-K), $0.22 (FY2016 10-K).
  - Live themes (CLOUD, ECOMMERCE, STREAMING, ENERGY_TRANSITION) read on each vintage's 10-K words (`theme_words`, the AXP encoding).
"""
import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_ma as G  # noqa: E402

CIK = 1141391
URL = G.URL
r1, r2, pct, nums = G.r1, G.r2, G.pct, G.nums

PRINTS = [  # quarter, release accession, published, filed, 10-Q accession, 10-Q published, 10-Q filed
    ("Q4 2013", "0001193125-14-029641", "2014-01-31", "accepted 2014-01-31 08:04 ET (before the open)", None, None, None),
    ("Q1 2014", "0001193125-14-174528", "2014-05-01", "accepted 2014-05-01 07:35 ET (before the open)",
     "0001141391-14-000017", "2014-05-01", "accepted 2014-05-01 10:57 ET (during the session)"),
    ("Q2 2014", "0001193125-14-288337", "2014-07-31", "accepted 2014-07-31 08:04 ET (before the open)",
     "0001141391-14-000022", "2014-07-31", "accepted 2014-07-31 10:38 ET (during the session)"),
    ("Q3 2014", "0001193125-14-388392", "2014-10-30", "accepted 2014-10-30 08:06 ET (before the open)",
     "0001141391-14-000030", "2014-10-30", "accepted 2014-10-30 10:25 ET (during the session)"),
    ("Q4 2014", "0001141391-15-000005", "2015-01-30", "accepted 2015-01-30 08:04 ET (before the open)", None, None, None),
    ("Q1 2015", "0001141391-15-000027", "2015-04-29", "accepted 2015-04-29 08:05 ET (before the open)",
     "0001141391-15-000030", "2015-04-29", "accepted 2015-04-29 10:58 ET (during the session)"),
    ("Q2 2015", "0001141391-15-000042", "2015-07-29", "accepted 2015-07-29 08:02 ET (before the open)",
     "0001141391-15-000044", "2015-07-29", "accepted 2015-07-29 10:34 ET (during the session)"),
    ("Q3 2015", "0001141391-15-000063", "2015-10-29", "accepted 2015-10-29 08:00 ET (before the open)",
     "0001141391-15-000065", "2015-10-29", "accepted 2015-10-29 10:29 ET (during the session)"),
    ("Q4 2015", "0001141391-16-000078", "2016-01-29", "accepted 2016-01-29 08:01 ET (before the open)", None, None, None),
    ("Q1 2016", "0001141391-16-000133", "2016-04-28", "accepted 2016-04-28 08:00 ET (before the open)",
     "0001141391-16-000135", "2016-04-28", "accepted 2016-04-28 10:23 ET (during the session)"),
    ("Q2 2016", "0001141391-16-000204", "2016-07-28", "accepted 2016-07-28 08:04 ET (before the open)",
     "0001141391-16-000207", "2016-07-28", "accepted 2016-07-28 10:32 ET (during the session)"),
    ("Q3 2016", "0001141391-16-000233", "2016-10-28", "accepted 2016-10-28 08:08 ET (before the open)",
     "0001141391-16-000235", "2016-10-28", "accepted 2016-10-28 10:27 ET (during the session)"),
    ("Q4 2016", "0001141391-17-000007", "2017-01-31", "accepted 2017-01-31 08:02 ET (before the open)", None, None, None),
    ("Q1 2017", "0001141391-17-000060", "2017-05-02", "accepted 2017-05-02 08:00 ET (before the open)",
     "0001141391-17-000063", "2017-05-02", "accepted 2017-05-02 10:22 ET (during the session)"),
    ("Q2 2017", "0001141391-17-000123", "2017-07-27", "accepted 2017-07-27 08:01 ET (before the open)",
     "0001141391-17-000125", "2017-07-27", "accepted 2017-07-27 10:23 ET (during the session)"),
    ("Q3 2017", "0001141391-17-000150", "2017-10-31", "accepted 2017-10-31 08:02 ET (before the open)",
     "0001141391-17-000152", "2017-10-31", "accepted 2017-10-31 10:23 ET (during the session)"),
]
TENK = [  # fiscal year, accession, published, filed
    (2013, "0001141391-14-000003", "2014-02-14", "accepted 2014-02-14 11:26 ET (during the session)"),
    (2014, "0001141391-15-000011", "2015-02-13", "accepted 2015-02-13 10:23 ET (during the session)"),
    (2015, "0001141391-16-000085", "2016-02-12", "accepted 2016-02-12 10:42 ET (during the session)"),
    (2016, "0001141391-17-000014", "2017-02-15", "accepted 2017-02-15 10:22 ET (during the session)"),
]
# the special items in operating expenses (quarter, year-ago quarter) and the company's diluted EPS excluding them (quarter, year-ago),
# each from a row of the release's reconciliation (asserted); quarters not listed reconcile no special item in either column
SPECIAL = {
    "Q4 2013": ((95.0, 0.0), r"^Total operating expenses \| 1,206 \| \(95\) \| 1,111 \| 996$",
                (0.57, 0.49), r"^Diluted Earnings per Share \| 0\.52 \| 0\.05 \| 0\.57 \| 0\.49$"),
    "Q4 2014": ((0.0, 95.0), r"^Total operating expenses \| 1,398 \| 1,206 \| \(95\) \| 1,111 \| ",
                (0.69, 0.57), r"^Diluted Earnings per Share \| 0\.69 \| 0\.52 \| 0\.05 \| 0\.57 \| "),
    "Q2 2015": ((61.0, 0.0), r"^Total operating expenses \| 1,139 \| \(61\) \| 1,078 \| 985 \| ",
                (0.85, 0.80), r"^Diluted Earnings per Share \| 0\.81 \| 0\.04 \| 0\.85 \| 0\.80 \| "),
    "Q3 2015": ((79.0, 0.0), r"^Total operating expenses \| 1,161 \| \(79\) \| 1,082 \| 1,070 \| ",
                (0.91, 0.87), r"^Diluted Earnings per Share \| 0\.86 \| 0\.04 \| 0\.91 \| 0\.87 \| "),
    "Q2 2016": ((107.0, 61.0), r"^Total operating expenses \| 1,314 \| \(107\) \| 1,207 \| 1,139 \| \(61\) \| 1,078 \| ",
                (0.96, 0.85), r"^Diluted Earnings per Share \| 0\.89 \| 0\.07 \| 0\.96 \| 0\.81 \| 0\.04 \| 0\.85 \| "),
    "Q3 2016": ((0.0, 79.0), r"^Total operating expenses \| 1,210 \| 1,161 \| \(79\) \| 1,082 \| ",
                (1.08, 0.91), r"^Diluted Earnings per Share \| 1\.08 \| 0\.86 \| 0\.04 \| 0\.91 \| "),
    "Q4 2016": ((10.0, 0.0), r"^Operating expenses \| 1,393 \| \(10\) \| 1,383 \| 1,410 \| ",
                (0.86, 0.79), r"^Diluted earnings per share \| 0\.86 \| — \| 0\.86 \| 0\.79 \| "),
    "Q1 2017": ((15.0, 0.0), r"^Special Item 1 \| \(15\) \| 0\.5% \| —% \| 10 \| 0\.01$",
                (1.01, 0.86), r"^Non-GAAP \| \$1,213 \| 55\.6% \| 26\.9% \| \$1,091 \| \$1\.01$"),
    "Q2 2017": ((0.0, 107.0), r"^Special Item 2 \| \(107\) \| 4\.0% \| \(0\.1\)% \| 78 \| 0\.07$",
                (1.10, 0.96), r"^Non-GAAP \| 1,207 \| 55\.2% \| 27\.9% \| 1,061 \| 0\.96$"),
}
# the presentation's "Thoughts for" slide: headings only, the figures given on the call (no field)
HEADINGS = {
    "Q4 2013": "Thoughts for 2014 Revenue Operating Expenses Tax Rate",
    "Q1 2014": "Thoughts for 2014 Impact from Acquisitions Revenue Operating Expenses Tax Rate FX Impact",
    "Q2 2014": "Thoughts for 2014 Revenue Expenses Impact from Acquisitions Tax Rate FX Impact",
    "Q3 2014": "Thoughts for 2014 Revenue Expenses Impact from Acquisitions Tax Rate FX Impact",
    "Q4 2014": "Thoughts for 2015 Long-Term Performance Objectives • Discussion on FX • Revenue • Expenses • Tax Rate",
    "Q1 2015": "Thoughts for 2015 Long-Term Performance Objectives • Discussion on FX • Revenue • Expenses • Tax Rate",
    "Q2 2015": "Thoughts for 2015 Long-Term Performance Objectives • Discussion on FX • Revenue • Expenses • Tax Rate",
    "Q3 2015": "Thoughts for 2015 Longer-Term Performance Objectives",
    "Q4 2015": "Long-Term Performance Objectives Thoughts for 2016",
    "Q1 2016": "Long-Term Performance Objectives Thoughts for 2016",
}
ELSEWHERE = {"Presentation slides used on this call are also available on the website.",
             "Presentation slides used on this call will also be available on the website."}
# the Q4 presentations' revenue chart: rebates and incentives, year-ago quarter first, and the stated growth of the rebates
Q4_REBATES = {"Q4 2013": ("-$1,000 ($753) ($925)", "As-reported +9% +22% +15% +22% +23% +12%", 23),
              "Q4 2014": ("($925) $2,126 $1,018 $774 $1,063 $495 ($934) $2,416", "5% 6% 12% 24% 1% 14% As-reported", 1),
              "Q4 2015": ("($939) $2,411 $1,067 $844 $1,148 $598 ($1,140) $2,517", "5% 9% 8% 21% 21% 4%As‐reported", 21)}
FY_SPECIAL = {2013: 95.0, 2014: 0.0, 2015: 140.0, 2016: 117.0}     # special items in operating expenses, full year
COMPANY_EPS = {2013: 2.61, 2015: 3.43, 2016: 3.77}                   # the company's figure excluding special items
GAAP_EPS = {2013: 2.56, 2014: 3.10, 2015: 3.35, 2016: 3.69}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--filings", required=True)
    ap.add_argument("--sheet", default=os.path.join(os.path.dirname(__file__), "..", "..", "facts", "MA.json"))
    a = ap.parse_args()
    R = a.filings
    F = lambda acc, pat="*": G.Filing(R, acc, pat)
    facts = json.load(open(a.sheet, encoding="utf-8"))
    before = json.dumps(facts, sort_keys=True)
    assert len(facts["prints"]) == 26 and len(facts["history_vintages"]) == 7, "start from the 2008-2013 sheet (gen_ma_1013.py)"
    assert facts["prints"][-1]["quarter"] == "Q3 2013" and not facts["splits"] and not facts["company_names"]
    old_prints = {p["quarter"]: p for p in facts["prints"]}
    src_of = {s["url"]: k for k, s in facts["sources"].items()}
    split_src = src_of[URL.format(cik=CIK, nodash="000119312513468488", acc="0001193125-13-468488")]

    # ── sources, numbered after the 2008-2013 sheet's in publication order ──
    pending = []

    def src(key, acc, published, filed, title, supports):
        pending.append((published, acc, key, {"published": published, "filed": filed, "title": title,
                                              "url": URL.format(cik=CIK, nodash=acc.replace("-", ""), acc=acc), "supports": supports}))
    for q, acc, pub, filed, qacc, qpub, qfiled in PRINTS:
        r = F(acc, "EX-99.1*")
        call = re.search(r"At (\d+:\d\d [ap]\.m\. ET) today, the company will host a conference call", r.flat)
        assert call, (q, "no call time")
        r.quote(call.group(0))
        has_pres = bool([f for f in G.glob.glob(os.path.join(R, "eightk", acc, "EX-99.2*.rows.txt"))])
        src("r" + q, acc, pub, f"{filed}; the call at {call.group(1)}",
            f"MasterCard Incorporated 8-K: {q} results (exhibit 99.1" + (" and 99.2)" if has_pres else "; no presentation filed)"),
            f"{q} statements of operations, balance sheet, any reconciliation of special items" + (" and the presentation" if has_pres else ""))
        if qacc:
            src("q" + q, qacc, qpub, qfiled, f"MasterCard Incorporated Form 10-Q for {q}",
                f"{q} gross revenues against the year-ago quarter (the revenue analysis table)")
    for fy, acc, pub, filed in TENK:
        src(f"k{fy % 100:02d}", acc, pub, filed, f"MasterCard Incorporated Form 10-K for {fy}" if fy < 2016 else
            f"Mastercard Incorporated Form 10-K for {fy}",
            f"the {fy} history vintage: selected financial data, statements of operations, the revenue analysis table, cash flows, the "
            f"non-GAAP tables, the business and risk-factor sentences quoted; the dividend declared after the year")
    src("n16", "0001141391-16-000220", "2016-09-30", "accepted 2016-09-29 16:12 ET (after the 16:00 ET close)",
        "Mastercard Incorporated 8-K: corporate name change (Item 5.03)", "the name Mastercard Incorporated from 2016-09-29")
    n0 = max(int(k[2:]) for k in facts["sources"])
    assert n0 == 62, n0
    last_old = max(s["published"] for s in facts["sources"].values())
    S = {}
    for j, (pub, acc, key, rec) in enumerate(sorted(pending, key=lambda x: (x[0], x[1])), n0 + 1):
        assert pub > last_old
        S[key] = f"MA{j}"
        facts["sources"][f"MA{j}"] = rec

    # ── the split ──
    d13 = F("0001193125-13-468488", "EX-99.1*")
    facts["splits"] = [{
        "effective": "2014-01-22", "ratio": 10, "published": facts["sources"][split_src]["published"], "source": split_src,
        "note": ("the 10-for-1 stock split, declared 2013-12-10 (record date 2014-01-09, distribution 2014-01-21), effective on Yahoo's "
                 "split date 2014-01-22, the first split-adjusted trading day (the V encoding): per-share facts published before it are "
                 "divided by 10 and share counts multiplied by 10 (retro/build_ma.py on_basis); prices as traded"),
        "quote": d13.quote("The record date for the 10-for-1 stock split is the close of business on January 9, 2014, with share "
                           "distribution scheduled for January 21, 2014.")}]

    # ── the company's name ──
    n16 = F("0001141391-16-000220", "8-K*")
    facts["company_names"] = [{"published": "2016-09-30", "name": "Mastercard Incorporated", "source": S["n16"],
                               "quote": n16.quote("Effective September 29, 2016, MasterCard Incorporated (the “Company”) amended its "
                                                  "Amended and Restated Certificate of Incorporation (the “Amendment”) to change its name "
                                                  "to “Mastercard Incorporated”.")}]

    # ── the company's full-year figures excluding special items (each Q4 release) and the FY2012 figure on the split basis ──
    rq4 = {q: F(acc, "EX-99.1*") for q, acc, *_ in PRINTS if q.startswith("Q4")}
    e13_ln, e13 = rq4["Q4 2013"].row(r"^Diluted Earnings per Share \| 2\.56 \| 0\.05 \| 2\.61 \| 2\.19 \| 0\.01 \| 2\.20$")
    e13_q = rq4["Q4 2013"].quote("Including the 2013 special item, full-year 2013 net income was $3.1 billion and earnings per diluted "
                                 "share was $2.56.")
    e13_s = rq4["Q4 2013"].quote("Diluted EPS figures adjusted for the company’s ten-for-one stock split")
    e14_q = F(TENK[2][1], "10-K*").quote("There were no Special Items recorded in 2014.")
    e15_ln, e15 = rq4["Q4 2015"].row(r"^Diluted Earnings per Share \| 3\.35 \| 0\.08 \| 3\.43 \| 3\.10 \| ")
    e16_ln, e16 = rq4["Q4 2016"].row(r"^Diluted earnings per share \| 3\.69 \| 0\.08 \| 3\.77 \| 3\.35 \| 0\.08 \| 3\.43 \| ")
    assert (e13[2], e13[5], e15[2], e16[2]) == (2.61, 2.20, 3.43, 3.77)
    COMPANY = {2013: (2.61, S["rQ4 2013"]), 2015: (3.43, S["rQ4 2015"]), 2016: (3.77, S["rQ4 2016"]), 2012: (2.20, S["rQ4 2013"])}
    # each Q4 release's full-year pre-tax income and tax excluding special items: the reconciliation's rows, or (FY2015, FY2016, whose
    # reconciliations print no pre-tax row) the statement's income before income taxes plus the special item in operating expenses
    FY_RECON = {
        2013: dict(pre=r"^Income before income taxes \| 4,500 \| 95 \| 4,595 \| 3,933 \| 20 \| 3,953$", pi=2,
                   tax=r"^Income tax expense \| 1,384 \| 34 \| 1,418 \| 1,174 \| 7 \| 1,181$", ti=2, add=0.0),
        2014: dict(pre=r"^Income before income taxes \| 1,007 \| 911 \| 5,079 \| 4,500$", pi=2,
                   tax=r"^Income tax expense \| 206 \| 288 \| 1,462 \| 1,384$", ti=2, add=0.0),
        2015: dict(pre=r"^Income before income taxes \| [\d,]+ \| [\d,]+ \| [\d,]+ \| 5,079$", pi=2,
                   tax=r"^Income tax expense \| 1,150 \| 45 \| 1,195 \| 1,462 \| ", ti=2, add=140.0),
        2016: dict(pre=r"^Income before income taxes \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+$", pi=2,
                   tax=r"^Income tax expense \| 1,587 \| 32 \| 1,619 \| 1,150 \| 45 \| 1,195 \| ", ti=2, add=117.0)}
    fy_recon, pre_txt = {}, {}
    for fy, d in FY_RECON.items():
        f = rq4[f"Q4 {fy}"]
        pl, pv = f.row(d["pre"])
        tl, tv = f.row(d["tax"])
        fy_recon[fy] = (pv[d["pi"]] + d["add"], tv[d["ti"]], [pl, tl])
        # how the pre-tax figure is stated in notes: as printed, or as the statement's figure plus the special items (no computed sum)
        pre_txt[fy] = (f"${pv[d['pi']]:,.0f}M" if not d["add"] else
                       f"${pv[d['pi']]:,.0f}M plus the ${d['add']:,.0f}M of special items in operating expenses")

    # ── the 10-K vintages ──
    old12 = facts["history_vintages"][-1]
    # the special items named are those listed by the vintage's own date (the 2015 pension plan termination from the FY2015 10-K)
    eps_rule = lambda fy: ("diluted EPS (on the shares as reclassified at the 2006 IPO, and from 2014-01-22 on the ten-for-one split's "
                           "basis), each year from the latest filing that reports it, at the company's figure excluding the special items "
                           "it lists where a filing prints it (the ACN rule: litigation settlements and provisions, the 2006 stock "
                           "donation to the MasterCard Foundation, the 2005 incentive-plan catch-up" + (
                               ", the 2007-2008 World Cup and customer-agreement settlements and the termination of the U.S. employee "
                               "pension plan" if fy >= 2015 else " and the 2007-2008 World Cup and customer-agreement settlements")
                           + ", which the releases call special items), GAAP otherwise; the ten fiscal years to the latest one")
    vintages = []
    prev = old12
    for fy, acc, pub, filed in TENK:
        k = F(acc, "10-K*")
        key = f"k{fy % 100:02d}"
        sel_ln, sel = k.row(r"^Net revenue \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+$")
        years = [fy - i for i in range(5)]
        rev = dict(zip(years, sel))
        de_ln, dev = k.row(r"^Diluted earnings per share1? \| [\d.]+ \| [\d.]+ \| [\d.]+ \| [\d.]+ \| [\d.]+$")
        gaap5 = dict(zip(years, dev))
        assert gaap5[fy] == GAAP_EPS[fy], (fy, de_ln)
        sh_ln, shv = k.row(r"^Diluted Weighted-Average Shares Outstanding \| [\d,]+ \| [\d,]+ \| [\d,]+$")
        shy = dict(zip([fy, fy - 1, fy - 2], shv))
        op_ln, opv = k.row(r"^Operating income \| [\d,]+ \| [\d,]+ \| [\d,]+$")
        sp_rx = {2013: r"^Provision for litigation settlement \| 95 \| 20 \| 770$",
                 2014: r"^Provision for litigation settlement \| — \| 95 \| 20$",
                 2015: r"^Operating income \| 5,078 \| 140 \| 5,218 \| 5,106 \| ",
                 2016: r"^Operating income \| 5,761 \| 117 \| 5,878 \| 5,078 \| 140 \| 5,218 \| "}[fy]
        sp_ln, _ = k.row(sp_rx)
        sp0 = FY_SPECIAL[fy]
        assert (f"| {int(sp0)} |" in sp_ln) if sp0 else ("| — |" in sp_ln), (fy, sp_ln)
        rev_m = rev[fy]
        ocf_ln, ocf = k.row(r"^Net cash provided by operating activities \| [\d,]+ \| [\d,]+ \| [\d,]+$")
        ppe_ln, ppe = k.row(r"^Purchases of property,? plant and equipment \| \(")
        sw_ln, sw = k.row(r"^Capitalized software \| \(")
        cash_ln, cash = k.row(r"^Cash and cash equivalents \| [\d,]+ \| [\d,]+$")
        # the revenue analysis table ($M)
        grp_rows, gv, labels = [], {}, []
        for lbl in ("Domestic assessments", "Cross-border volume( fees)?", "Transaction processing( fees)?", "Other revenues",
                    "Gross revenue", r"Rebates and incentives \(contra-revenue\)", "Net revenue"):
            ln, v = k.row(rf"^{lbl} \| \(?[\d,]+\)? \| \(?[\d,]+\)? \| \(?[\d,]+\)? \| ")
            grp_rows.append(ln)
            name = ln.split(" |")[0]
            gv[name.split(" (")[0]] = v
            labels.append(name.split(" (")[0])
        g, b, n = gv["Gross revenue"], gv["Rebates and incentives"], gv["Net revenue"]
        assert all(abs(g[i] + b[i] - n[i]) < 1.5 for i in range(3)), (fy, g, b, n)
        assert abs(n[0] - rev_m) < 0.6, (fy, n[0], rev_m)
        groups = [[lbl, round(gv[lbl][0] / 1000, 3), r1(pct(gv[lbl][1], gv[lbl][0]))] for lbl in labels[:4]]
        groups.append(["Rebates and incentives", round(b[0] / 1000, 3), r1(pct(-b[1], -b[0]))])
        quotes = [k.quote(re.search(r"Master[Cc]ard is a technology company[^.]*\.", k.flat).group(0)),
                  k.quote("The global payments industry depends heavily upon the overall level of consumer, business and government spending."),
                  k.quote("Within the global general purpose payments industry, we face substantial and increasingly intense competition "
                          "worldwide from systems such as Visa, American Express, Discover, UnionPay, JCB and PayPal among others.")]
        low = k.flat.lower()
        assert "cyclical" not in low and "cloud" not in low and "streaming" not in low, fy
        assert "climate" not in low and "greenhouse" not in low and "oil and gas" not in low, fy
        ecom = k.quote("We also compete against new entrants that have developed alternative payments systems, e-commerce payments "
                       "systems and payments systems for mobile devices, as well as physical store locations.")
        theme_words = {
            "CLOUD": f"the FY{fy} 10-K names no cloud",
            "ECOMMERCE": (f"the FY{fy} 10-K's e-commerce is a payments field in which MasterCard's own payment programs compete ('{ecom}'), "
                          "not a retailer's"),
            "STREAMING": f"the FY{fy} 10-K names no streaming",
            "ENERGY_TRANSITION": f"the FY{fy} 10-K names no climate change, greenhouse gas, oil or gas"}
        # EPS: the ten fiscal years to the latest one
        eps = {y: v for y, v in prev["eps_normalized"].items()}
        eps_src = dict(prev["eps_sources"])
        for y, (v, s_) in COMPANY.items():
            if y <= fy:
                eps[str(y)], eps_src[str(y)] = v, s_
        for y in years:                  # GAAP years: the latest 10-K that reports them
            if y not in COMPANY and str(y) not in ("2005", "2006", "2007", "2008", "2009", "2011"):
                eps[str(y)], eps_src[str(y)] = gaap5[y], S[key]
        revenue = {**prev["revenue_usd_b"], **{str(y): round(rev[y] / 1000, 6) for y in years}}
        revenue_src = {**prev["revenue_sources"], **{str(y): S[key] for y in years}}
        shares = {**prev["diluted_shares_m"], **{str(y): v for y, v in shy.items()}}
        shares_src = {**prev["shares_sources"], **{str(y): S[key] for y in shy}}
        keep = lambda d: {y: d[y] for y in sorted(d) if int(y) > fy - 10}
        eps, eps_src, revenue, revenue_src, shares, shares_src = map(keep, (eps, eps_src, revenue, revenue_src, shares, shares_src))
        assert sorted(eps) == sorted(revenue) == sorted(shares) == [str(y) for y in range(fy - 9, fy + 1)], fy
        carried = {y: s for y, s in revenue_src.items() if s != S[key]}
        pre, tax, recon_rows = fy_recon[fy]
        op_adj = opv[0] + sp0
        comp = {y: v for y, v in COMPANY.items() if y <= fy}
        v = {**prev, "published": pub, "fy_label": f"FY{fy % 100:02d}",
             "sources": [S[key]] + [x for x in dict.fromkeys([eps_src[y] for y in sorted(eps_src)] + list(carried.values())
                                                              + [shares_src[y] for y in sorted(shares_src)]) if x != S[key]],
             "why": " ".join(f"'{q}'" for q in quotes) + prev["why"][prev["why"].index("; no 10-K calls"):],
             "eps_normalized": eps, "eps_sources": eps_src, "eps_excluded": {}, "eps_first_excluded": {},
             "revenue_usd_b": revenue, "revenue_sources": revenue_src, "diluted_shares_m": shares, "shares_sources": shares_src,
             "carried_from": {"revenue": {y: s for y, s in sorted(carried.items())},
                              "diluted_shares": {y: s for y, s in sorted(shares_src.items()) if s != S[key]}},
             "normalization": (eps_rule(fy) + "; " + ", ".join(f"FY{y} ${x[0]:.2f}" for y, x in sorted(comp.items()) if y != 2012)
                               + " are the company's figures (the Q4 releases; GAAP "
                               + ", ".join(f"${GAAP_EPS[y]:.2f}" for y in sorted(comp) if y != 2012)
                               + "); FY2012 is $2.20 as the Q4 2013 release prints it on the split basis (the company's $22.04 before "
                               "the split), and the earlier years' company figures are as first published, each on its own filing's "
                               "share basis" + ("; FY2014 is GAAP $3.10 (no special item)" if fy >= 2014 else "")
                               + "; GAAP years from the latest 10-K that reports them"
                               + (f" (FY2010 ${gaap5[2010]:.2f})" if 2010 in gaap5 else "")),
             "theme_words": theme_words,
             "prev_fy_op_margin_note": (f"FY{fy % 100:02d} operating income ${opv[0]:,.1f}M" + (f" plus the ${sp0:,.1f}M of special items in "
                                        "operating expenses" if sp0 else "") + f" over net revenue ${rev_m:,.1f}M"),
             "prev_fy_pretax_margin_note": (f"FY{fy % 100:02d} income before income taxes excluding special items: {pre_txt[fy]}, over "
                                            f"net revenue ${rev_m:,.0f}M (the Q4 {fy} release)"),
             "rows": [sel_ln, de_ln, sh_ln, op_ln, sp_ln, ocf_ln, ppe_ln, sw_ln, cash_ln] + grp_rows + recon_rows
             + {2013: [e13_ln, e13_q, e13_s], 2014: [], 2015: [e15_ln, e14_q], 2016: [e16_ln]}[fy]}
        if fy == 2016:
            v["company"] = "Mastercard Incorporated"
        ocf_v, capex_v = ocf[0], ppe[0] + sw[0]
        v.update({"prev_fy_op_margin": r2(op_adj / rev_m * 100), "prev_fy_pretax_margin": r2(pre / rev_m * 100),
                  "tax_rate": round(tax / pre, 4),
                  "tax_note": f"FY{fy % 100:02d} tax on income excluding special items: ${tax:,.0f}M over {pre_txt[fy]} (the Q4 {fy} release)",
                  "fcf_b": round((ocf_v + capex_v) / 1e3, 3), "fcf_label": f"FY{fy % 100:02d}",
                  "fcf_note": (f"net cash provided by operating activities ${ocf_v:,.0f}M less purchases of property, plant and equipment and "
                               f"capitalized software ${-capex_v:,.0f}M"),
                  "cash_b": round(cash[0] / 1e3, 3), "groups": groups,
                  "groups_basis": (f"FY{fy % 100:02d} gross revenue by type ({', '.join(x.lower() for x in labels[:4])}), less rebates and "
                                   f"incentives (FY{fy} 10-K's revenue analysis; growth on FY{(fy - 1) % 100:02d})"),
                  "prev_fy_net_to_gross": r2(n[0] / g[0] * 100), "prev_fy_sales_growth": r1(pct(rev[fy - 1], rev[fy]))})
        vintages.append(v)
        prev = v
    assert vintages[0]["eps_normalized"]["2012"] == 2.20 and vintages[-1]["eps_normalized"]["2016"] == 3.77

    # ── the quarterly prints ──
    prints, prior = [], {}
    q313 = F("0001141391-13-000014", "10-Q*")
    g9_ln, g9v = q313.row(r"^Gross revenue \| 2,924 \| 2,570 \| 14% \| 8,237 \| 7,360 \| 12%$")
    gross_check = {2013: (g9v[2], g9v[3], g9_ln)}
    q3_src = {2013: next(k for k, s in facts["sources"].items() if s["title"] == "MasterCard Incorporated Form 10-Q for Q3 2013")}
    for q, acc, pub, filed, qacc, qpub, qfiled in PRINTS:
        r = F(acc, "EX-99.1*")
        qn, yr = int(q[1]), int(q[3:])
        rv_ln, rv = r.row(r"^Net Revenue \| [\d,]+ \| [\d,]+")
        ox_ln, ox = r.row(r"^Total operating expenses \| [\d,]+ \| [\d,]+")
        op_ln, op = r.row(r"^Operating income \| [\d,]+ \| [\d,]+")
        eg_ln, eg = r.row(r"^Diluted Earnings per Share \| [\d.]+ \| [\d.]+")
        sh_ln, sh = r.row(r"^Diluted Weighted-Average Shares Outstanding \| [\d,]+ \| [\d,]+")
        ar_ln, ar = r.row(r"^Accounts receivable \| [\d,]+ \| [\d,]+$")
        cash_ln, cash = r.row(r"^Cash and cash equivalents \| [\d,]+ \| [\d,]+$")
        ltd = [ln for ln in r.lines if re.match(r"^Long-term debt \| (—|[\d,]+) \| (—|[\d,]+)$", ln)]
        if ltd:
            G.record(r.files, ltd[0])
        ltd_v = [0.0 if c.strip() == "—" else float(c.strip().replace(",", "")) for c in ltd[0].split("|")[1:3]] if ltd else None
        sp, sp_ln, adj_ln = [0.0, 0.0], None, None
        eq, eq0 = eg[0], eg[1]
        if q in SPECIAL:
            (s0, s1), srx, (eq, eq0), erx = SPECIAL[q]
            sp_ln, _ = r.row(srx)
            adj_ln, _ = r.row(erx)
            sp = [s0, s1]
            for x in (s0, s1):
                assert not x or f"({int(x)})" in sp_ln, (q, sp_ln)
            # Q1 2017 reconciles the quarter only (the year-ago quarter had no special item: its GAAP figure), Q2 2017 the year-ago
            # quarter only (the quarter had none: its GAAP figure)
            assert f"{eq:.2f}" in adj_ln or (q == "Q2 2017" and eq == eg[0]), (q, adj_ln)
            assert f"{eq0:.2f}" in adj_ln or (q == "Q1 2017" and eq0 == eg[1]), (q, adj_ln)
        if q == "Q2 2017":      # the current quarter has no special item: the release's GAAP figure; the year-ago figure reconciled
            eq = eg[0]
        # the release's statement shows the special item as a provision row (2013-2017) except the 2015 pension termination, inside G&A
        g_note, gross_later = None, None
        if qacc:
            t = F(qacc, "10-Q*")
            g_ln, gv = t.row(r"^Gross revenue \| [\d,]+ \| [\d,]+ \| ")
            gross_m, gross_prior_m = gv[0], gv[1]
            g_rows = [g_ln]
            g_txt = f"gross revenue ${gv[0]:,.0f}M vs ${gv[1]:,.0f}M (the 10-Q's revenue table, its own year-ago column)"
            gross_src, gross_pub = S["q" + q], qpub
            if qn == 3:
                gross_check[yr] = (gv[3], gv[4], g_ln) if len(gv) >= 6 else (gv[2], gv[3], g_ln)
                q3_src[yr] = S["q" + q]
        elif q in Q4_REBATES:
            sl = F(acc, "EX-99.2*")
            s, s2, stated = Q4_REBATES[q]
            sl.quote(s)
            sl.quote(s2)
            b0, b1 = [float(x.replace(",", "")) for x in re.findall(r"\(\$([\d,]+)\)", s)]
            gross_m, gross_prior_m = rv[0] + b1, rv[1] + b0
            assert round(pct(b0, b1)) == stated, (q, b0, b1, stated)
            g_rows = [s, s2]
            g_txt = (f"gross revenue: net revenue ${rv[0]:,.0f}M plus rebates and incentives ${b1:,.0f}M (the presentation's revenue "
                     f"chart), against ${rv[1]:,.0f}M plus ${b0:,.0f}M a year earlier")
            gross_src, gross_pub = S["r" + q], pub
        else:                   # Q4 2016: no presentation filed, no gross revenue in the release; the FY2016 10-K's year less 9 months
            assert q == "Q4 2016" and not G.glob.glob(os.path.join(R, "eightk", acc, "EX-99.2*"))
            assert "gross revenue" not in r.flat.lower(), q
            gross_m = gross_prior_m = None
            g_rows = []
            g_txt = "gross revenue not reported (the release prints none and no presentation is filed: the net-to-gross signal is n/r)"
            gross_src, gross_pub = None, pub
            k16 = F(TENK[3][1], "10-K*")
            ky_ln, ky = k16.row(r"^Gross revenue \| 15,553 \| 13,647 \| 12,744 \| ")
            g9, g90, g9row = gross_check[2016]
            gross_later = {"published": TENK[3][2], "source": S["k16"], "gross_m": ky[0] - g9, "gross_prior_m": ky[1] - g90,
                           "rows": [ky_ln, g9row],
                           "note": (f"gross revenue ${ky[0] - g9:,.0f}M vs ${ky[1] - g90:,.0f}M: the FY2016 10-K's year (${ky[0]:,.0f}M vs "
                                    f"${ky[1]:,.0f}M) less the Q3 2016 10-Q's nine months (${g9:,.0f}M vs ${g90:,.0f}M), from the 10-K's "
                                    "date (the MNST gross_later encoding)")}
            assert gross_later["gross_prior_m"] == old_or_new_gross(prints, "Q4 2015"), (q, "year-ago gross")
        # the year-ago receivables: the year-ago release's balance sheet (Q4: this release's own December 31 column)
        pq = f"Q{qn} {yr - 1}"
        if qn == 4:
            ar_prior_m, ar0_ln, ar_prior_src, day = ar[1], ar_ln, S["r" + q], f"{yr - 1}-12-31"
        else:
            src_p = prior.get(pq) or {"ar_ln": old_prints[pq]["rows"]["ar"], "ar_m": old_prints[pq]["raw"]["receivables_m"],
                                       "src": old_prints[pq]["source"], "period_end": old_prints[pq]["period_end"]}
            ar0_ln, ar_prior_m, ar_prior_src, day = src_p["ar_ln"], src_p["ar_m"], src_p["src"], src_p["period_end"]
        pp = prints[-1] if prints else old_prints["Q3 2013"]
        prev_q_m, pr_ln = pp["raw"]["sales_m"], pp["rows"]["rev"]
        period_end = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}[qn]
        raw = {"sales_m": rv[0], "sales_prior_m": rv[1], "sales_prev_q_m": prev_q_m,
               "gross_m": gross_m, "gross_prior_m": gross_prior_m,
               "opex_m": ox[0], "opex_prior_m": ox[1], "special_m": sp[0], "special_prior_m": sp[1],
               "op_income_m": op[0], "op_income_prior_m": op[1], "receivables_m": ar[0], "receivables_prior_m": ar_prior_m}
        rows = {"rev": rv_ln, "opex": ox_ln, "op": op_ln, "eps": eg_ln, "sh": sh_ln, "ar": ar_ln, "cash": cash_ln,
                "ar_prior": ar0_ln, "prev_q_revenue": pr_ln}
        if ltd:
            rows["ltd"] = ltd[0]
        if sp_ln:
            rows["special"] = sp_ln
        if adj_ln:
            rows["eps_adj"] = adj_ln
        for j, gr in enumerate(g_rows):
            rows[f"gross{j + 1}"] = gr
        der = derived_nr(raw)
        fmt = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
        has_pres = bool(G.glob.glob(os.path.join(R, "eightk", acc, "EX-99.2*.rows.txt")))
        if q in HEADINGS:
            heads, elsewhere = F(acc, "EX-99.2*").quote(HEADINGS[q]), None
        else:
            assert not has_pres, q
            heads = None
            elsewhere = r.quote(next(x for x in ELSEWHERE if G.norm(x) in r.flat))
        p = {"quarter": q, "fy": yr, "q": qn, "published": pub, "source": S["r" + q], "release": G.rel_day(pub, filed),
             "release_time": filed, "period_end": f"{yr}-{period_end}", "raw": raw, "rows": rows,
             "extra_sources": [x for x in dict.fromkeys(([gross_src] if gross_src and gross_src != S["r" + q] else []) + [ar_prior_src])
                               if x != S["r" + q]],
             "gross_published": gross_pub, **der,
             "sales_b": round(raw["sales_m"] / 1000, 3), "eps_q": eq, "eps_q_prior": eq0, "diluted_shares_m": sh[0],
             "receivables_b": round(raw["receivables_m"] / 1000, 3), "cash_b": round(cash[0] / 1000, 3),
             "sales_note": (f"net revenue ${raw['sales_m']:,.1f}M vs ${raw['sales_prior_m']:,.1f}M a year earlier, ${prev_q_m:,.1f}M the "
                            f"quarter before; {g_txt}"),
             "receivables_note": f"accounts receivable ${raw['receivables_m']:,.1f}M ({yr}-{period_end}) vs ${ar_prior_m:,.1f}M a year earlier ({day})",
             "eps_note": (f"diluted EPS excluding special items ${eq:.2f} vs ${eq0:.2f} (the release's reconciliation; GAAP "
                          f"{fmt(eg[0])} vs {fmt(eg[1])})" if (eq, eq0) != (eg[0], eg[1])
                          else f"diluted EPS ${eq:.2f} vs ${eq0:.2f}" + (" (the release's reconciliation; the special item is under a "
                                                                          "cent)" if q in SPECIAL else
                                                                          " (the release reconciles no special item in either quarter)")),
             "shares_note": f"diluted weighted average shares {sh[0]:.0f}M (the release rounds to millions)",
             "debt_note": (f"long-term debt ${ltd_v[0]:,.1f}M" if ltd_v and ltd_v[0] else "no long-term debt"),
             "special_note": ((f"special items in operating expenses ${sp[0]:,.1f}M vs ${sp[1]:,.1f}M a year earlier (the release's "
                               "reconciliation: litigation provisions" + (", the U.S. pension plan termination" if "Q3" in q and yr in (2015, 2016)
                                                                          else "") + "), left out of the operating margin and the "
                               "expense signal as the reconciliation does") if any(sp) else
                              "no special item in either quarter's operating expenses (the release reconciles none)"),
             "next_print": f"Q{qn % 4 + 1} {yr + (1 if qn == 4 else 0)} print",
             "outlook_words": None, "outlook_fy": yr + 1 if qn == 4 else yr, "outlook_headings": heads,
             "note": g_note}
        if elsewhere:
            p["outlook_elsewhere"] = elsewhere
        if gross_later:
            p["gross_later"] = gross_later
        if q == "Q1 2015":
            sl = F(acc, "EX-99.2*")
            t1 = sl.quote("P&L Impact of Revision of Prepaid Program Mgmt Fees")
            t2 = sl.quote("Net revenue 1,901 2,086 2,208 2,117 8,312 2,172 2,368 2,490 2,411 9,441")
            p["restates_revenue"] = {"2013": 8.312, "2014": 9.441}
            p["restates_revenue_note"] = ("FY13 $8.312B and FY14 $9.441B net revenue as the presentation's revision of prepaid program "
                                          "management fees restates them (was $8.346B and $9.473B)")
            p["rows"]["restates1"], p["rows"]["restates2"] = t1, t2
        prior[q] = {"ar_ln": ar_ln, "ar_m": ar[0], "src": S["r" + q], "period_end": f"{yr}-{period_end}"}
        if qn == 4:
            pre, tax, recon_rows = fy_recon[yr]
            ys_ln, ys = r.row(r"^Net Revenue \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+$")
            os_ln, osv = r.row(r"^Operating income \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+$")
            shy_ln, shy = r.row(r"^Diluted Weighted-Average Shares Outstanding \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+$")
            fsp = FY_SPECIAL[yr]
            fe = COMPANY_EPS.get(yr, GAAP_EPS[yr])
            frev, fop, fsh = ys[2], osv[2], shy[2]
            a_ = {"fy": yr, "fy_label": f"FY{yr % 100:02d}", "eps_normalized": fe, "revenue_usd_b": round(frev / 1000, 6),
                  "diluted_shares_m": fsh,
                  "normalization_note": (f"FY{yr % 100:02d} ${fe:.2f}" + (", the company's figure excluding special items (GAAP "
                                         f"{fmt(GAAP_EPS[yr])})" if fe != GAAP_EPS[yr] else " (GAAP; no special item)")
                                         + f", from the Q4 {yr} release until the FY{yr} 10-K"),
                  "op_margin": r2((fop + fsp) / frev * 100),
                  "op_margin_note": (f"FY{yr % 100:02d} operating income ${fop:,.1f}M" + (f" plus the ${fsp:,.1f}M of special items" if fsp else "")
                                     + f" over net revenue ${frev:,.1f}M (the Q4 release)"),
                  "pretax_margin": r2(pre / frev * 100),
                  "pretax_margin_note": (f"FY{yr % 100:02d} income before income taxes excluding special items, {pre_txt[yr]}, over net "
                                         "revenue (the Q4 release's statement and reconciliation)"),
                  "sales_growth": r1(pct(ys[3], ys[2])), "tax_rate": round(tax / pre, 4),
                  "tax_note": f"FY{yr % 100:02d} tax on income excluding special items",
                  "rows": [ys_ln, os_ln, shy_ln] + recon_rows}
            if gross_m is not None:
                g9, g90, g9row = gross_check[yr]
                gy, gy0 = g9 + gross_m, g90 + gross_prior_m
                k = F(TENK[yr - 2013][1], "10-K*")       # a check only: the 10-K (published later) prints the same year
                kg = k.row(r"^Gross revenue \| [\d,]+ \| [\d,]+ \| [\d,]+ \| ")[1]
                assert abs(kg[0] - gy) < 1.5, (q, kg, gy)
                a_.update({"net_to_gross": r2(frev / gy * 100),
                           "groups": [["Gross revenue", round(gy / 1000, 3), r1(pct(gy0, gy))],
                                      ["Rebates and incentives", round(-(gy - frev) / 1000, 3), r1(pct(gy0 - ys[3], gy - frev))]],
                           "groups_basis": (f"FY{yr % 100:02d} gross revenue (the Q3 10-Q's nine months plus the Q4 quarter above), less "
                                            "rebates and incentives (gross less net revenue); growth on the year before")})
                a_["rows"].append(g9row)
            else:
                a_.update({"net_to_gross": None,
                           "groups": [["Net revenue", round(frev / 1000, 3), r1(pct(ys[3], ys[2]))]],
                           "groups_basis": (f"FY{yr % 100:02d} net revenue (the Q4 release prints no gross revenue, so no split into gross "
                                            "revenue and rebates); growth on the year before")})
            if yr == 2013:
                a_["restates"] = {"2012": {"eps_normalized": 2.20, "note": "FY12 $2.20, the company's figure on the ten-for-one split's "
                                           "basis as the Q4 2013 release prints it (was $22.04 before the split)"}}
                a_["rows"] += [e13_ln, e13_s]
            p["fy_actual"] = a_
            if q3_src.get(yr):
                p["extra_sources"] = p["extra_sources"] + [q3_src[yr]]
        prints.append(p)
    # the year-ago quarter in each print against the year-ago print's own quarter (each print uses its own column)
    allp = {**old_prints, **{p["quarter"]: p for p in prints}}
    revised = []
    for p in prints:
        y = allp[f"Q{p['q']} {p['fy'] - 1}"]
        if abs(y["raw"]["sales_m"] - p["raw"]["sales_prior_m"]) > 0.6:
            revised.append((p["quarter"], "sales", y["raw"]["sales_m"], p["raw"]["sales_prior_m"]))
        if p["raw"]["gross_m"] is not None and y["raw"]["gross_m"] is not None and abs(y["raw"]["gross_m"] - p["raw"]["gross_prior_m"]) > 0.6:
            revised.append((p["quarter"], "gross", y["raw"]["gross_m"], p["raw"]["gross_prior_m"]))
    print("year-ago columns that differ from the year-ago print (each print uses its own):", revised)

    dividends = list(facts["dividends"])
    for fy, rate, decl in ((2014, 0.16, "On December 2, 2014"), (2015, 0.19, "On December 8, 2015"), (2016, 0.22, "On December 6, 2016")):
        k = F(TENK[fy - 2013][1], "10-K*")
        rx = re.search(re.escape(decl) + r", our Board of Directors declared a quarterly cash dividend of \$" + f"{rate:.2f}" + r" per share[^.]*\.", k.flat)
        assert rx, (fy, decl)
        dividends.append({"published": TENK[fy - 2013][2], "quarterly": rate, "source": S[f"k{fy % 100:02d}"],
                          "note": f"${rate:.2f} a quarter, declared {decl[3:]} (the FY{fy} 10-K, the first filing that states it)",
                          "quote": k.quote(rx.group(0))})
    # the $0.11 rate (the 8-K of 2013-12-10's $1.10 before the split) is repeated by every declaration of 2014
    F(TENK[0][1], "10-K*").quote("On February 4, 2014, our Board of Directors declared a quarterly cash dividend of $0.11 per share")

    facts["history_vintages"] = facts["history_vintages"] + vintages
    facts["prints"] = facts["prints"] + prints
    facts["dividends"] = dividends
    facts["sources"] = dict(sorted(facts["sources"].items(), key=lambda kv: int(kv[0][2:])))
    # every 2008-2013 fact unchanged
    old = json.loads(before)
    assert facts["prints"][:26] == old["prints"] and facts["history_vintages"][:7] == old["history_vintages"]
    assert all(facts["sources"][k] == v for k, v in old["sources"].items()) and facts["dividends"][:4] == old["dividends"]
    assert facts["rule_t"] == old["rule_t"]
    with open(a.sheet, "w", encoding="utf-8") as fh:
        json.dump(facts, fh, indent=1, ensure_ascii=False)
        fh.write("\n")
    with open(os.path.join(R, "checklist_ma_1417.json"), "w", encoding="utf-8") as fh:
        json.dump(G.CHECK, fh, indent=1, ensure_ascii=False)
    print(f"wrote {a.sheet}: {len(facts['prints'])} prints, {len(facts['history_vintages'])} vintages, "
          f"{sum(len(v) for v in G.CHECK.values())} new checked strings")
    for p in prints:
        print(p["quarter"], p["published"], p["sales_pct"], p["net_to_gross_bp"], p["opex_gap_pp"], p["receivables_gap_pp"],
              p["op_margin_bp"], p["eps_q"], p["eps_q_prior"])


def old_or_new_gross(prints, q):
    return next(p["raw"]["gross_m"] for p in prints if p["quarter"] == q)


def derived_nr(raw):
    """gen_ma.derived, with the net-to-gross share None where a print reports no gross revenue (Q4 2016 until the 10-K)."""
    if raw["gross_m"] is not None:
        return G.derived(raw)
    d = G.derived({**raw, "gross_m": 1.0, "gross_prior_m": 1.0})
    d.update(net_to_gross=None, net_to_gross_bp=None)
    return d


if __name__ == "__main__":
    main()
